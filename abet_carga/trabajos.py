"""Evaluados, plantilla de piezas y revisión de los trabajos de los alumnos (spec 027, FR-325, AD-456, AD-458 y AD-465).

Este módulo no conoce FastAPI ni decide quién ve una sección, que es asunto de app/permisos.puede_ver_evaluados(). Lee con la
conexión y la transacción de quien llama y no escribe nada. Las reglas viven en specs/features/trabajos/trabajos.spec.md.

1. Un evaluado es un alumno aceptado de la carga con al menos una medición CALIFICADO, y con el filtro de SO, con al menos una en
   los PI de ese SO (AD-456). evaluados() es la única consulta que arma la lista: lee las mediciones de la carga en el orden del
   R-17 (abet_carga/r17._MEDICIONES, por SO, por PI y por fila de origen), así que los PI salen en el orden de sus columnas y los
   evaluados en el de sus filas, con el nivel de cada celda y None donde el alumno no tiene CALIFICADO. contar_evaluados() cuenta lo
   mismo en una sola consulta para varias cargas, y la consulta de control Q27 de db/pruebas/pruebas.sql lo repite en SQL.
2. plantilla_vigente() es la de mayor versión de (asignatura, periodo), si no de (asignatura, sin periodo), si no la general
   (AD-457). ultima_revision() es la de mayor revision_id de la carga.
3. estado_de_trabajos() da el campo trabajos de la ruta 17 de cada sección (AD-465), solo con cuentas y sin códigos.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from psycopg import Connection
from psycopg.rows import dict_row

# La misma consulta y el mismo orden de abet_carga/r17._MEDICIONES, con el estado de la evidencia para saber quién tiene CALIFICADO.
_MEDICIONES = """
SELECT p.so_numero AS so, p.codigo AS pi, e.codigo AS estudiante, m.nivel_original AS nivel,
       m.estado_evidencia = 'CALIFICADO' AS calificado
FROM abet.medicion m
JOIN abet.pi p         ON p.pi_id = m.pi_id
JOIN abet.estudiante e ON e.estudiante_id = m.estudiante_id
WHERE m.carga_id = %(carga)s AND (%(so)s::smallint IS NULL OR p.so_numero = %(so)s)
ORDER BY p.so_numero, p.numero, m.fila_origen
"""
_CUENTA = """
SELECT c.carga_id, count(DISTINCT m.estudiante_id) FILTER (WHERE m.estado_evidencia = 'CALIFICADO') AS evaluados
FROM unnest(CAST(%s AS int[])) AS c (carga_id)
LEFT JOIN abet.medicion m ON m.carga_id = c.carga_id
GROUP BY c.carga_id
"""
# Del par más específico al más general, y dentro de cada par la versión más alta. false va antes que true.
_ORDEN_DE_LA_PLANTILLA = "(p.asignatura_id IS NULL), (p.periodo_id IS NULL), p.version DESC"
_PLANTILLA = f"""
SELECT p.plantilla_id, p.version
FROM abet.plantilla_trabajos p
WHERE (p.asignatura_id IS NULL AND p.periodo_id IS NULL)
   OR (p.asignatura_id = %(asignatura)s AND (p.periodo_id IS NULL OR p.periodo_id = %(periodo)s))
ORDER BY {_ORDEN_DE_LA_PLANTILLA}
LIMIT 1
"""
_PLANTILLAS_DE_LAS_SECCIONES = f"""
SELECT DISTINCT ON (s.seccion_id) s.seccion_id, p.plantilla_id
FROM abet.seccion s
JOIN abet.plantilla_trabajos p ON (p.asignatura_id IS NULL AND p.periodo_id IS NULL)
                               OR (p.asignatura_id = s.asignatura_id AND (p.periodo_id IS NULL OR p.periodo_id = s.periodo_id))
WHERE s.seccion_id = ANY(CAST(%s AS int[]))
ORDER BY s.seccion_id, {_ORDEN_DE_LA_PLANTILLA}
"""
_PIEZAS = """
SELECT orden, pieza, rotulo, tipos, obligatoria, modo, tope_bytes
FROM abet.pieza_plantilla WHERE plantilla_id = %s ORDER BY orden
"""
_ULTIMA_REVISION = """
SELECT revision_id, carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_en
FROM abet.revision_trabajos WHERE carga_id = %s ORDER BY revision_id DESC LIMIT 1
"""
_CUENTAS_DE_LA_REVISION = "SELECT orden, cuenta FROM abet.revision_trabajos_pieza WHERE revision_id = %s ORDER BY orden"
# La última revisión de cada sección entre todas sus cargas, para distinguir «nadie empezó» de «hay que rehacerlo» (AD-465).
_ULTIMAS_DE_LAS_SECCIONES = """
SELECT DISTINCT ON (c.seccion_id) c.seccion_id, r.carga_id, r.plantilla_id, r.ligados, r.completa
FROM abet.revision_trabajos r JOIN abet.carga c ON c.carga_id = r.carga_id
WHERE c.seccion_id = ANY(CAST(%s AS int[]))
ORDER BY c.seccion_id, r.revision_id DESC
"""
_SECCION = """
SELECT s.seccion_id, pe.codigo AS periodo, pe.periodo_id, a.asignatura_id, a.codigo AS asignatura,
       a.nombre AS asignatura_nombre, s.numero,
       (SELECT c.carga_id FROM abet.carga c WHERE c.seccion_id = s.seccion_id AND c.estado = 'PUBLICADA') AS carga_id
FROM abet.seccion s
JOIN abet.periodo pe   ON pe.periodo_id = s.periodo_id
JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id
WHERE s.seccion_id = %s
"""


@dataclass(frozen=True)
class Evaluados:
    """PI de la carga como (so, código) y cada evaluado como (código del alumno, un nivel por PI o None), en el orden del R-17."""

    pi: list[tuple[int, str]]
    filas: list[tuple[str, list[int | None]]]


@dataclass(frozen=True)
class Pieza:
    """Pieza de una plantilla, con los textos y las reglas que la pantalla y la ruta 33 leen."""

    orden: int
    pieza: str
    rotulo: str
    tipos: list[str]
    obligatoria: bool
    modo: str
    tope_bytes: int | None


@dataclass(frozen=True)
class Plantilla:
    """Plantilla vigente de una sección con sus piezas en orden."""

    plantilla_id: int
    version: int
    piezas: list[Pieza]


@dataclass(frozen=True)
class Revision:
    """Revisión guardada, con la cuenta de cada pieza como (orden, cuenta). Nunca trae códigos ni quién la guardó."""

    revision_id: int
    carga_id: int
    plantilla_id: int
    evaluados: int
    ligados: int
    trabajos: int
    completa: bool
    guardada_en: datetime
    piezas: list[tuple[int, int]]


@dataclass(frozen=True)
class SeccionDeTrabajos:
    """Sección con los datos que la ruta 32 repite y el carga_id de su carga PUBLICADA, o None."""

    seccion_id: int
    periodo: str
    periodo_id: int
    asignatura_id: int
    asignatura: str
    asignatura_nombre: str
    numero: str
    carga_id: int | None


def evaluados(conexion: Connection[Any], carga_id: int, so: int | None = None) -> Evaluados:
    """Los evaluados de la carga con su nivel por PI, en el orden de las columnas y de las filas del R-17 de la misma carga (AD-456).

    Con so, solo los PI de ese SO, y un evaluado lo es por esos PI. Una carga sin mediciones, o sin PI de ese SO, da listas vacías.
    """
    with conexion.cursor(row_factory=dict_row) as cursor:
        mediciones = cursor.execute(_MEDICIONES, {"carga": carga_id, "so": so}).fetchall()
    pis = list(dict.fromkeys((int(m["so"]), str(m["pi"])) for m in mediciones))
    posicion = {pi: i for i, pi in enumerate(pis)}
    niveles: dict[str, list[int | None]] = {}
    for m in mediciones:
        fila = niveles.setdefault(str(m["estudiante"]), [None] * len(pis))
        if m["calificado"]:
            fila[posicion[(int(m["so"]), str(m["pi"]))]] = int(m["nivel"])
    return Evaluados(pis, [(codigo, fila) for codigo, fila in niveles.items() if any(n is not None for n in fila)])


def contar_evaluados(conexion: Connection[Any], cargas: list[int]) -> dict[int, int]:
    """Cuántos evaluados tiene cada carga, en una sola consulta y con 0 para la que no tiene mediciones o no existe."""
    if not cargas:
        return {}
    return {int(carga): int(cuenta) for carga, cuenta in conexion.execute(_CUENTA, (list(cargas),)).fetchall()}


def seccion(conexion: Connection[Any], seccion_id: int) -> SeccionDeTrabajos | None:
    """La sección con su asignatura, su periodo y su carga PUBLICADA, o None si no existe."""
    with conexion.cursor(row_factory=dict_row) as cursor:
        fila = cursor.execute(_SECCION, (seccion_id,)).fetchone()
    return None if fila is None else SeccionDeTrabajos(**fila)


def plantilla_vigente(conexion: Connection[Any], asignatura_id: int, periodo_id: int) -> Plantilla:
    """La plantilla de la asignatura en el periodo: la de ese par, si no la de la asignatura sin periodo, si no la general (AD-457)."""
    fila = conexion.execute(_PLANTILLA, {"asignatura": asignatura_id, "periodo": periodo_id}).fetchone()
    assert fila is not None, "V1_23 siembra la plantilla general, así que toda sección tiene una vigente"
    plantilla_id, version = int(fila[0]), int(fila[1])
    with conexion.cursor(row_factory=dict_row) as cursor:
        piezas = [Pieza(**pieza) for pieza in cursor.execute(_PIEZAS, (plantilla_id,)).fetchall()]
    return Plantilla(plantilla_id, version, piezas)


def ultima_revision(conexion: Connection[Any], carga_id: int) -> Revision | None:
    """La revisión de mayor revision_id de la carga con sus cuentas por pieza, o None si nadie guardó."""
    with conexion.cursor(row_factory=dict_row) as cursor:
        fila = cursor.execute(_ULTIMA_REVISION, (carga_id,)).fetchone()
    if fila is None:
        return None
    cuentas = [(int(orden), int(cuenta))
               for orden, cuenta in conexion.execute(_CUENTAS_DE_LA_REVISION, (fila["revision_id"],)).fetchall()]
    return Revision(piezas=cuentas, **fila)


def estado_de_trabajos(conexion: Connection[Any], cargas: dict[int, int | None]) -> dict[int, dict[str, Any] | None]:
    """El campo trabajos de la ruta 17 de cada sección dada, por seccion_id (AD-465).

    cargas lleva por sección el carga_id de su carga PUBLICADA o None, como Etapa.carga_id de abet_carga/avance.py. Sin carga el campo
    es None. Con ella y sin ninguna revisión de ninguna carga de la sección es SIN_REVISAR, y con la última revisión sobre esa carga
    y la plantilla vigente es COMPLETO o INCOMPLETO según su completa. Con revisiones solo de cargas anteriores o de otra plantilla es
    REVISAR_DE_NUEVO. ligados vale None salvo en COMPLETO e INCOMPLETO, y evaluados es siempre el de la carga PUBLICADA.
    """
    con_carga = {seccion_id: carga for seccion_id, carga in cargas.items() if carga is not None}
    if not con_carga:
        return {seccion_id: None for seccion_id in cargas}
    secciones = list(con_carga)
    evaluados_de = contar_evaluados(conexion, list(con_carga.values()))
    vigentes = {int(s): int(p) for s, p in conexion.execute(_PLANTILLAS_DE_LAS_SECCIONES, (secciones,)).fetchall()}
    ultimas = {int(s): (int(carga), int(plantilla), int(ligados), bool(completa))
               for s, carga, plantilla, ligados, completa in conexion.execute(_ULTIMAS_DE_LAS_SECCIONES, (secciones,)).fetchall()}
    estados: dict[int, dict[str, Any] | None] = {}
    for seccion_id, carga_id in cargas.items():
        if carga_id is None:
            estados[seccion_id] = None
            continue
        cuenta = evaluados_de[carga_id]
        ultima = ultimas.get(seccion_id)
        if ultima is None:
            estados[seccion_id] = {"estado": "SIN_REVISAR", "evaluados": cuenta, "ligados": None}
        elif ultima[0] != carga_id or ultima[1] != vigentes[seccion_id]:
            estados[seccion_id] = {"estado": "REVISAR_DE_NUEVO", "evaluados": cuenta, "ligados": None}
        else:
            estados[seccion_id] = {"estado": "COMPLETO" if ultima[3] else "INCOMPLETO", "evaluados": cuenta, "ligados": ultima[2]}
    return estados
