"""Estado del curso, foto de la declaración y vigencia del análisis del curso para el R-18 oficial (spec 022, T331).

Es la consulta que comparten la ruta 29 (GET /api/r18), las rutas 30 y 31 (el borrador y la declaración) y la ruta 22 (el libro
del R-18), así que las cuatro leen el mismo estado y ninguna repite su SQL ni su regla (AD-341). Este módulo no conoce FastAPI. Las
funciones de lectura corren dentro de la transacción que les da la ruta, en REPEATABLE READ y READ ONLY, y la única que escribe,
guardar_declaracion(), corre dentro de la transacción de la ruta 31, que ya bloqueó el borrador.

1. estado_del_curso() arma el estado de las secciones que ve la cuenta. Cada sección trae su carga PUBLICADA, su carrera y la
   declaración vigente de su R-17, que es la de mayor declaracion_id (abet_carga/r17.py), y su motivo, que es el de
   r17.disponibilidad(): un R-17 completo es el «listo» de esa función y sus tres motivos son SIN_CARGA_PUBLICADA, SUPERA_PLANTILLA
   y DECLARACION_PENDIENTE. El curso está listo cuando ninguna sección tiene motivo y no hay bloqueo.
2. El bloqueo es CURSO_DE_VARIAS_CARRERAS si las cargas publicadas son de más de una carrera, REGLAS_DISTINTAS si algún PI con
   calificados llega al curso sin meta o sin logro, que es lo que dejan nulos cifras_del_curso() cuando las cargas no coinciden en la
   meta o en el nivel esperado (AD-344), y MAS_DE_44_SECCIONES si el curso tiene más secciones de las que admite el libro (AD-351).
   Si hay varios, manda el primero de esa lista, que es el orden de los 409 de la ruta 22.
3. El tipo de cada PI sale de resultados.en_meta() sobre el logro y la meta del curso, sin el corte rojo, que cifras_del_curso() no
   trae: llegar a la meta es BUENA_PRACTICA con semáforo VERDE y no llegar es OPORTUNIDAD_MEJORA con semáforo ROJO (AD-344). Un PI
   sin calificados en el curso no lleva fila. Con CURSO_DE_VARIAS_CARRERAS no hay cifras del curso, así que no hay indicadores.
4. esta_desactualizada() es la única función de vigencia (AD-341). El análisis queda desactualizado si cambia, frente a la foto de
   la declaración, el conjunto de secciones, la carga o la declaración vigente del R-17 de alguna, el conjunto de PI con calificados
   o el logro, la meta o el semáforo de algún PI. Un borrador del R-17 sin declarar no cambia nada, porque la vigente es la
   declaración.
5. analisis_vigente() da el análisis que el libro y la pantalla muestran. En un curso de varias secciones es la declaración vigente
   del curso, con su vigencia. En un curso de una sección es la declaración vigente del R-17 de esa sección, que nunca queda
   desactualizada (J-172). declarado_por_seccion() da lo que declaró cada sección en su R-17, para la ayuda de P12 (AD-352), y
   quien_declaro() el nombre de la cuenta que firmó, que solo el libro muestra (AD-350).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

import psycopg
from psycopg.rows import dict_row

from abet_carga import r17, resultados

TOPE_DE_SECCIONES = 44
BUENA_PRACTICA = "BUENA_PRACTICA"
OPORTUNIDAD_MEJORA = "OPORTUNIDAD_MEJORA"
CURSO_DE_VARIAS_CARRERAS = "CURSO_DE_VARIAS_CARRERAS"
REGLAS_DISTINTAS = "REGLAS_DISTINTAS"
MAS_DE_44_SECCIONES = "MAS_DE_44_SECCIONES"
ORIGEN_CURSO = "CURSO"
ORIGEN_SECCION = "SECCION"
_UN_DECIMAL = Decimal("0.1")

_PERIODO_Y_ASIGNATURA = """
SELECT pe.periodo_id, a.asignatura_id FROM abet.periodo pe, abet.asignatura a WHERE pe.codigo = %s AND a.codigo = %s
"""
# La carga PUBLICADA de cada sección, su carrera y la declaración vigente de su R-17, que es la de mayor declaracion_id.
_SECCIONES = """
SELECT s.seccion_id, s.numero, c.carga_id, c.carrera_id,
       (SELECT max(d.declaracion_id) FROM abet.mejora_declaracion d WHERE d.carga_id = c.carga_id) AS declaracion_r17
FROM abet.seccion s
LEFT JOIN abet.carga c ON c.seccion_id = s.seccion_id AND c.estado = 'PUBLICADA'
WHERE s.seccion_id = ANY(CAST(%s AS int[]))
"""
# El pi_id de cada PI del plan del curso en la carrera de sus cargas, que es el de la foto (FK a uq_plan_medicion).
_PI_DEL_PLAN = """
SELECT p.so_numero AS so, p.codigo AS pi, p.pi_id
FROM abet.plan_medicion pm JOIN abet.pi p ON p.pi_id = pm.pi_id
WHERE pm.periodo_id = %s AND pm.asignatura_id = %s AND pm.carrera_id = %s
"""
_VIGENTE = """
SELECT declaracion_id, version_borrador, declarada_en, declarada_por
FROM abet.r18_declaracion WHERE periodo_id = %s AND asignatura_id = %s ORDER BY declaracion_id DESC LIMIT 1
"""
_PI_DE_LA_DECLARACION = """
SELECT p.so_numero AS so, p.codigo AS pi, d.pi_id, d.tipo, d.causa, d.accion, d.logro_pct, d.meta_pct, d.semaforo,
       d.categorias_causa, d.categorias_accion
FROM abet.r18_declaracion_pi d JOIN abet.pi p ON p.pi_id = d.pi_id
WHERE d.declaracion_id = %s
ORDER BY p.so_numero, p.numero
"""
_SECCIONES_DE_LA_DECLARACION = """
SELECT seccion_id, carga_id, mejora_declaracion_id FROM abet.r18_declaracion_seccion WHERE declaracion_id = %s
"""
_DECLARAR = """
INSERT INTO abet.r18_declaracion (periodo_id, asignatura_id, version_borrador, declarada_por) VALUES (%s, %s, %s, %s)
RETURNING declaracion_id, declarada_en
"""
_DECLARAR_SECCION = """
INSERT INTO abet.r18_declaracion_seccion (declaracion_id, periodo_id, asignatura_id, seccion_id, carga_id, carrera_id,
                                          mejora_declaracion_id)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""
_DECLARAR_PI = """
INSERT INTO abet.r18_declaracion_pi (declaracion_id, pi_id, periodo_id, asignatura_id, tipo, causa, accion, logro_pct, meta_pct,
                                     semaforo, categorias_causa, categorias_accion)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CAST(%s AS text[]), CAST(%s AS text[]))
"""
# La declaración vigente del R-17 de una sección, que el curso de una sección toma como su análisis (J-172).
_R17_DE_LA_SECCION = "SELECT declaracion_id, declarada_en FROM abet.mejora_declaracion WHERE declaracion_id = %s"
_PI_DEL_R17 = """
SELECT p.so_numero AS so, p.codigo AS pi, d.tipo, d.causa, d.accion, d.categorias_causa, d.categorias_accion
FROM abet.mejora_declaracion_pi d JOIN abet.pi p ON p.pi_id = d.pi_id
WHERE d.declaracion_id = %s
ORDER BY p.so_numero, p.numero
"""
# Lo que cada sección declaró en su R-17 vigente, con las categorías de la spec 017, para la ayuda de P12.
_DECLARADO_POR_SECCION = """
SELECT c.seccion_id, p.so_numero AS so, p.codigo AS pi, d.tipo, d.causa, d.accion, d.categorias_causa, d.categorias_accion
FROM abet.mejora_declaracion_pi d
JOIN abet.pi p       ON p.pi_id = d.pi_id
JOIN abet.carga c    ON c.carga_id = d.carga_id
WHERE d.declaracion_id = ANY(CAST(%s AS int[]))
"""
_NOMBRE = "SELECT nombre FROM acceso.usuario_autorizado WHERE usuario_id = %s"


@dataclass(frozen=True)
class SeccionDelCurso:
    """Una sección del curso con lo que la vigencia y el R-17 miran de ella (AD-341).

    motivo es None cuando su R-17 está completo, y si no el motivo de r17.disponibilidad(). carga_id, carrera_id y
    declaracion_r17 son None en una sección sin carga PUBLICADA o sin declaración vigente del R-17.
    """

    seccion_id: int
    numero: str
    carga_id: int | None
    carrera_id: int | None
    declaracion_r17: int | None
    motivo: str | None


@dataclass(frozen=True)
class IndicadorDelCurso:
    """Un PI con calificados en el curso, con sus cifras sumadas y el tipo que fija la meta (AD-344).

    logro y meta son Decimal con un decimal, o None si las cargas no coinciden. tipo y semaforo son None si falta alguno.
    pi_id es el del plan de la carrera de las cargas, y None si el curso no tiene una sola carrera.
    """

    so: int
    pi: str
    pi_id: int | None
    calificados: int
    logrados: int | None
    logro: Decimal | None
    meta: Decimal | None
    tipo: str | None
    semaforo: str | None


@dataclass(frozen=True)
class EstadoDelCurso:
    """Lo que el sistema sabe hoy de un curso en un periodo, de una sola instantánea (ruta 29, AD-341)."""

    periodo: str
    asignatura: str
    periodo_id: int
    asignatura_id: int
    secciones: tuple[SeccionDelCurso, ...]
    indicadores: tuple[IndicadorDelCurso, ...]
    bloqueo: str | None
    cifras: resultados.CifrasDelCurso

    @property
    def total(self) -> int:
        return len(self.secciones)

    @property
    def faltan(self) -> int:
        return sum(1 for s in self.secciones if s.motivo is not None)

    @property
    def una_seccion(self) -> bool:
        return self.total == 1

    @property
    def listo(self) -> bool:
        return self.faltan == 0 and self.bloqueo is None


@dataclass(frozen=True)
class IndicadorDeclarado:
    """Un PI de una declaración, con su texto y la foto de lo que la coordinación vio al declarar."""

    so: int
    pi: str
    pi_id: int | None
    tipo: str
    causa: str
    accion: str
    logro: Decimal | None
    meta: Decimal | None
    semaforo: str | None
    # Enmienda del 2026-12-11 (K4). Las categorías del análisis, en el orden del catálogo, y vacías si no se clasificó.
    categorias_causa: tuple[str, ...] = ()
    categorias_accion: tuple[str, ...] = ()


@dataclass(frozen=True)
class DeclaracionDelCurso:
    """La declaración vigente del análisis de un curso con su foto de secciones y de PI (abet.r18_declaracion y sus hijas)."""

    declaracion_id: int
    version_borrador: int
    declarada_en: datetime
    declarada_por: int
    secciones: frozenset[tuple[int, int, int]]
    indicadores: tuple[IndicadorDeclarado, ...]


@dataclass(frozen=True)
class AnalisisVigente:
    """El análisis que se muestra o se escribe en el libro, de la declaración del curso o del R-17 de su única sección.

    desactualizada es siempre falso en un curso de una sección. declaracion_id es el de abet.r18_declaracion o, para una
    sección, el de abet.mejora_declaracion, y declarada_por es None en el segundo caso, que el libro resuelve con los profesores.
    """

    origen: str
    declaracion_id: int
    declarada_en: datetime
    declarada_por: int | None
    indicadores: tuple[IndicadorDeclarado, ...]
    desactualizada: bool


def _un_decimal(valor: Decimal | None) -> Decimal | None:
    """El valor con un decimal, como lo guardan logro_pct y meta_pct, o None."""
    return None if valor is None else valor.quantize(_UN_DECIMAL, rounding=ROUND_HALF_UP)


def _filas(conexion: psycopg.Connection[Any], consulta: str, *parametros: object) -> list[dict[str, Any]]:
    with conexion.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(consulta, parametros).fetchall()


def _indicadores(cifras: resultados.CifrasDelCurso, pis: dict[tuple[int, str], int]) -> tuple[IndicadorDelCurso, ...]:
    """Los PI con calificados del curso, en el orden del plan, con el tipo y el semáforo que fija la meta (AD-344)."""
    filas = []
    for elemento in cifras.plan:
        fila = cifras.del_curso.get((elemento["so"], elemento["pi"]))
        if fila is None or int(fila["calificados"]) == 0:
            continue
        logro, meta = _un_decimal(fila["pct_sobre_calificados"]), _un_decimal(fila["meta_logro_pct"])
        llega = resultados.en_meta(logro, meta)
        filas.append(IndicadorDelCurso(
            so=elemento["so"], pi=elemento["pi"], pi_id=pis.get((elemento["so"], elemento["pi"])),
            calificados=int(fila["calificados"]), logrados=None if fila["logrados"] is None else int(fila["logrados"]), logro=logro, meta=meta,
            tipo=None if llega is None else (BUENA_PRACTICA if llega else OPORTUNIDAD_MEJORA),
            semaforo=None if llega is None else ("VERDE" if llega else "ROJO")))
    return tuple(filas)


def estado_del_curso(conexion: psycopg.Connection[Any], periodo: str, asignatura: str,
                     secciones: Sequence[tuple[int, str]]) -> EstadoDelCurso:
    """Estado del curso de las secciones dadas, que son las que la cuenta ve en el periodo, de una sola instantánea.

    secciones trae el seccion_id y el número de cada una, en el orden en que salen en la respuesta, y no puede ser vacía. Corre
    dentro de la transacción READ ONLY y REPEATABLE READ de la ruta y no escribe. periodo y asignatura son los códigos, que la
    ruta ya validó.
    """
    [ids] = _filas(conexion, _PERIODO_Y_ASIGNATURA, periodo, asignatura)
    filas = {f["seccion_id"]: f for f in _filas(conexion, _SECCIONES, [seccion_id for seccion_id, _ in secciones])}
    del_curso = tuple(
        SeccionDelCurso(seccion_id, numero, filas[seccion_id]["carga_id"], filas[seccion_id]["carrera_id"],
                        filas[seccion_id]["declaracion_r17"],
                        r17.disponibilidad(conexion, filas[seccion_id]["carga_id"]).motivo)
        for seccion_id, numero in secciones)
    cifras = resultados.cifras_del_curso(conexion, secciones)
    carreras = {s.carrera_id for s in del_curso if s.carga_id is not None}
    pis = ({(f["so"], f["pi"]): f["pi_id"]
            for f in _filas(conexion, _PI_DEL_PLAN, ids["periodo_id"], ids["asignatura_id"], next(iter(carreras)))}
           if len(carreras) == 1 else {})
    if pis:
        # El plan de medición es por carrera. Con las cargas de una sola, el curso mide los PI de su plan y no los de otra carrera
        # que comparta asignatura y periodo, que saldrían en el libro con el código solo (revisión del 2026-12-10).
        cifras = replace(cifras, plan=[e for e in cifras.plan if (e["so"], e["pi"]) in pis])
    indicadores = _indicadores(cifras, pis) if len(carreras) <= 1 else ()
    if len(carreras) > 1:
        bloqueo: str | None = CURSO_DE_VARIAS_CARRERAS
    elif any(i.meta is None or i.logro is None for i in indicadores):
        bloqueo = REGLAS_DISTINTAS
    elif len(del_curso) > TOPE_DE_SECCIONES:
        bloqueo = MAS_DE_44_SECCIONES
    else:
        bloqueo = None
    return EstadoDelCurso(periodo, asignatura, ids["periodo_id"], ids["asignatura_id"], del_curso, indicadores, bloqueo, cifras)


def declaracion_vigente(conexion: psycopg.Connection[Any], periodo_id: int, asignatura_id: int) -> DeclaracionDelCurso | None:
    """La declaración del análisis del curso de mayor declaracion_id con su foto, o None si el curso no tiene ninguna."""
    [vigente] = _filas(conexion, _VIGENTE, periodo_id, asignatura_id) or [None]
    if vigente is None:
        return None
    indicadores = tuple(
        IndicadorDeclarado(f["so"], f["pi"], f["pi_id"], f["tipo"], f["causa"], f["accion"], f["logro_pct"], f["meta_pct"],
                           f["semaforo"],
                           tuple(f["categorias_causa"]), tuple(f["categorias_accion"]))
        for f in _filas(conexion, _PI_DE_LA_DECLARACION, vigente["declaracion_id"]))
    fotos = frozenset((f["seccion_id"], f["carga_id"], f["mejora_declaracion_id"])
                      for f in _filas(conexion, _SECCIONES_DE_LA_DECLARACION, vigente["declaracion_id"]))
    return DeclaracionDelCurso(vigente["declaracion_id"], vigente["version_borrador"], vigente["declarada_en"],
                               vigente["declarada_por"], fotos, indicadores)


def esta_desactualizada(estado: EstadoDelCurso, declaracion: DeclaracionDelCurso | None) -> bool:
    """Si el análisis declarado ya no corresponde a lo que el curso tiene hoy (AD-341). Sin declaración no hay qué desactualizar.

    Compara la foto de la declaración con el estado, en cuatro cosas: las secciones con su carga y la declaración vigente de su
    R-17, el conjunto de PI con calificados y, de cada PI, el logro, la meta y el semáforo del curso. Es la única función de
    vigencia, y la usan la ruta 29 y la ruta 22.
    """
    if declaracion is None:
        return False
    hoy = frozenset((s.seccion_id, s.carga_id, s.declaracion_r17) for s in estado.secciones)
    if hoy != declaracion.secciones:
        return True
    actuales = {(i.so, i.pi): (i.logro, i.meta, i.semaforo) for i in estado.indicadores}
    foto = {(i.so, i.pi): (_un_decimal(i.logro), _un_decimal(i.meta), i.semaforo) for i in declaracion.indicadores}
    return actuales != foto


def _declarado_del_r17(conexion: psycopg.Connection[Any], declaracion_r17: int) -> tuple[IndicadorDeclarado, ...]:
    """Los PI de la declaración vigente del R-17 de una sección, sin foto, para el curso de una sección."""
    return tuple(IndicadorDeclarado(f["so"], f["pi"], None, f["tipo"], f["causa"], f["accion"], None, None, None,
                                 tuple(f["categorias_causa"]), tuple(f["categorias_accion"]))
                 for f in _filas(conexion, _PI_DEL_R17, declaracion_r17))


def analisis_vigente(conexion: psycopg.Connection[Any], estado: EstadoDelCurso) -> AnalisisVigente | None:
    """El análisis del curso que se muestra, o None si el curso no tiene (todavía) un análisis declarado.

    Con varias secciones es la declaración vigente del curso y su vigencia es la de esta_desactualizada(). Con una sola sección
    es la declaración vigente del R-17 de esa sección, que no puede quedar desactualizada (J-172, BR-R18-02).
    """
    if estado.una_seccion:
        declaracion_r17 = estado.secciones[0].declaracion_r17
        if declaracion_r17 is None:
            return None
        [r17_declarado] = _filas(conexion, _R17_DE_LA_SECCION, declaracion_r17)
        return AnalisisVigente(ORIGEN_SECCION, declaracion_r17, r17_declarado["declarada_en"], None,
                               _declarado_del_r17(conexion, declaracion_r17), False)
    declaracion = declaracion_vigente(conexion, estado.periodo_id, estado.asignatura_id)
    if declaracion is None:
        return None
    return AnalisisVigente(ORIGEN_CURSO, declaracion.declaracion_id, declaracion.declarada_en, declaracion.declarada_por,
                           declaracion.indicadores, esta_desactualizada(estado, declaracion))


def quien_declaro(conexion: psycopg.Connection[Any], usuario_id: int | None) -> str | None:
    """El nombre de la cuenta que declaró, o None si no tiene nombre o no hay cuenta.

    Solo lo escribe el libro en D13 (AD-350, BR-ACCESO-15 enmendada). Ninguna respuesta de la API lo trae, y nunca devuelve el correo.
    """
    if usuario_id is None:
        return None
    [fila] = _filas(conexion, _NOMBRE, usuario_id) or [None]
    return None if fila is None else fila["nombre"]


def declarado_por_seccion(conexion: psycopg.Connection[Any], estado: EstadoDelCurso) -> dict[tuple[int, str], list[dict[str, Any]]]:
    """Lo que cada sección declaró en su R-17 vigente, por PI, para la ayuda de P12 (AD-352 y J-173).

    La clave es (SO, código de PI) y cada elemento trae el número de la sección, su logro en ese PI, el tipo, la causa, la acción y las
    dos listas de categorías, en el orden de las secciones. Una sección sin declaración vigente no aparece. Un PI sin calificados
    en el curso tampoco lleva elemento, aunque la sección lo haya declarado.
    """
    vigentes = {s.declaracion_r17: s for s in estado.secciones if s.declaracion_r17 is not None}
    declarado: dict[tuple[int, str], dict[int, dict[str, Any]]] = {}
    for fila in _filas(conexion, _DECLARADO_POR_SECCION, list(vigentes)):
        seccion = next(s for s in estado.secciones if s.seccion_id == fila["seccion_id"])
        cifra = estado.cifras.por_seccion.get((seccion.seccion_id, fila["so"], fila["pi"]))
        declarado.setdefault((fila["so"], fila["pi"]), {})[seccion.seccion_id] = {
            "numero": seccion.numero, "logro_pct": resultados.cifra(cifra["pct_logro_sobre_calificados"]) if cifra else None,
            "tipo": fila["tipo"], "causa": fila["causa"], "accion": fila["accion"],
            "categorias_causa": list(fila["categorias_causa"]), "categorias_accion": list(fila["categorias_accion"])}
    con_calificados = {(i.so, i.pi) for i in estado.indicadores}
    orden = {s.seccion_id: posicion for posicion, s in enumerate(estado.secciones)}
    return {clave: [por_seccion[seccion_id] for seccion_id in sorted(por_seccion, key=orden.__getitem__)]
            for clave, por_seccion in declarado.items() if clave in con_calificados}


def guardar_declaracion(conexion: psycopg.Connection[Any], estado: EstadoDelCurso, usuario_id: int, version: int,
                        textos: dict[str, tuple[str, str]],
                        categorias: dict[str, tuple[list[str], list[str]]] | None = None) -> tuple[int, datetime]:
    """Escribe la declaración del curso con la foto de lo que el estado tiene delante, y devuelve su id y su hora.

    textos da (causa, acción) por código de PI y debe traer todos los PI con calificados del curso. categorias da, por código de PI,
    las listas (categorías de la causa, categorías de la acción) del borrador, y un PI que no trae las deja vacías. Corre dentro de la transacción de
    la ruta 31, en REPEATABLE READ y con el borrador ya bloqueado, y toma el estado de esa misma instantánea (AD-342), así que la
    foto es la de los R-17 vigentes al declarar y no la del último borrador. La declaración es solo INSERT: la anterior queda.
    """
    declaracion_id, declarada_en = conexion.execute(
        _DECLARAR, (estado.periodo_id, estado.asignatura_id, version, usuario_id)).fetchone()  # type: ignore[misc]
    for seccion in estado.secciones:
        conexion.execute(_DECLARAR_SECCION, (declaracion_id, estado.periodo_id, estado.asignatura_id, seccion.seccion_id,
                                             seccion.carga_id, seccion.carrera_id, seccion.declaracion_r17))
    for indicador in estado.indicadores:
        causa, accion = textos[indicador.pi]
        de_causa, de_accion = (categorias or {}).get(indicador.pi, ([], []))
        conexion.execute(_DECLARAR_PI, (declaracion_id, indicador.pi_id, estado.periodo_id, estado.asignatura_id, indicador.tipo,
                                        causa, accion, indicador.logro, indicador.meta, indicador.semaforo, list(de_causa),
                                        list(de_accion)))
    return declaracion_id, declarada_en
