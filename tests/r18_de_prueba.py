"""Mundo de datos inventados de los .feature del R-18 oficial (spec 022, T341 a T343 y T335), sin pruebas propias.

Los pasos de tests/aceptacion/pasos/ describen el curso con Dado, y este módulo lo materializa de una vez en el primer Cuando: la
base desechable, el plan, las cargas PUBLICADA, las declaraciones de los R-17 y el análisis del curso. Los esperados de cada paso
están escritos a mano desde el .feature y no se calculan con abet_carga/r18.py. Los datos son inventados: cursos 999001 y 999002,
estudiantes desde 99200000, cuentas de example.invalid y periodo 2026-2.
"""

from __future__ import annotations

import io
import sys
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from typing import Any

import openpyxl
from psycopg.conninfo import make_conninfo

C = sys.modules["cargas_de_prueba"]
PERIODO = "2026-2"
CURSO = "999001"
UNA = "999002"
COORD = "coordinacion.curso@example.invalid"
RUTA = "/api/resumen-curso/r18.xlsx"
# Cifras por omisión de los .feature, como (no llegan, llegan) por PI y sección. 5.1 da 58 de 80 y 5.2 da 68 de 80.
POR_OMISION = {
    "5.1": {"901": (4, 16), "902": (6, 14), "903": (12, 28)},
    "5.2": {"901": (2, 18), "902": (4, 16), "903": (6, 34)},
}
SIN_CIFRA = (4, 16)


@dataclass(frozen=True)
class Conjunto:
    """Reglas de una carga. El nombre sale del estado y de los valores, y el de siempre es R-PRUEBA-APROBADO."""

    estado: str = "APROBADO"
    completo: bool = True
    meta: float = 0.80
    nivel: int = 3

    @property
    def version(self) -> str:
        if self == Conjunto():
            return "R-PRUEBA-APROBADO"
        return f"R-PRUEBA-{self.estado}-{'C' if self.completo else 'P'}-{round(self.meta * 100)}-{self.nivel}"


@dataclass
class Seccion:
    numero: str
    cifras: dict[str, tuple[int, int, int, int, int]] = field(default_factory=dict)
    conjunto: Conjunto = field(default_factory=Conjunto)
    carrera: str = "AMB"
    pis: list[str] | None = None
    declara: bool = True
    textos: dict[str, tuple[str, str]] = field(default_factory=dict)
    categorias: dict[str, tuple[list[str], list[str]]] = field(default_factory=dict)
    profesores: list[tuple[str, str | None]] = field(default_factory=list)
    fechas_r17: list[datetime] = field(default_factory=list)
    declaracion_antigua: bool = False
    extra_r17: list[dict[str, tuple[str, str]]] = field(default_factory=list)


@dataclass
class Curso:
    codigo: str
    nombre: str
    pis: list[str]
    secciones: list[Seccion] = field(default_factory=list)
    analisis: dict[str, tuple[str, str]] = field(default_factory=dict)
    # Enmienda del 2026-12-11 (K5). Las categorías de la causa y de la acción del análisis del curso por PI, vacías por omisión.
    categorias_analisis: dict[str, tuple[list[str], list[str]]] = field(default_factory=dict)
    declara_analisis: bool = True
    declarado_por: str = COORD
    declarado_en: datetime | None = None
    plan_pi: dict[str, tuple[str | None, str | None, str | None]] = field(default_factory=dict)
    plan_pis: list[str] | None = None
    orden_de_subida: list[str] | None = None
    periodo: str = PERIODO
    conjunto: Conjunto = field(default_factory=Conjunto)


def lima_a_utc(texto: str) -> datetime:
    """«2026-12-10 15:00» en hora de Lima (UTC menos 5) como un instante UTC."""
    return datetime.strptime(texto, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) + timedelta(hours=5)


def niveles(bajos: int, altos: int, sin: int = 0) -> tuple[int, int, int, int, int]:
    """Los que no llegan al nivel 3 van al 2 y los que llegan al 3, más los SIN_EVIDENCIA."""
    return (0, bajos, altos, 0, sin)


def estado(ctx: Any) -> dict[str, Any]:
    """Descripción del escenario, que se crea con el primer paso que la pide."""
    if "r18" not in ctx.extras:
        ctx.extras["r18"] = {"cursos": {}, "cuentas": {}, "carrera": None, "nombres": {}, "secuencias": {}, "primer_estudiante": None, "despues": [],
                             "listo": False, "mundo": None, "utc": False}
    return ctx.extras["r18"]


def curso(ctx: Any, codigo: str) -> Curso:
    cursos = estado(ctx)["cursos"]
    if codigo not in cursos:
        nombre = estado(ctx)["nombres"].get(codigo) or (
            "Curso de prueba de varias secciones" if codigo == CURSO else "Curso de prueba de una sección")
        cursos[codigo] = Curso(codigo, nombre, ["5.1"])
    return cursos[codigo]


def con_secciones(ctx: Any, codigo: str, numeros: list[str], pis: list[str]) -> Curso:
    """Curso que mide solo esos PI con esas secciones, cada una con sus cifras por omisión."""
    c = curso(ctx, codigo)
    c.pis = list(pis)
    c.secciones = [Seccion(n, conjunto=c.conjunto) for n in numeros]
    return c


def con_conjunto(c: Curso, **cambios: Any) -> None:
    """Cambia las reglas del curso y de todas sus secciones, con los valores que no se nombran sin cambio."""
    c.conjunto = replace(c.conjunto, **cambios)
    for s in c.secciones:
        s.conjunto = replace(s.conjunto, **cambios)


def seccion_de(c: Curso, numero: str) -> Seccion:
    """La sección del curso, creada con las reglas del curso si todavía no existe."""
    for s in c.secciones:
        if s.numero == numero:
            return s
    s = Seccion(numero, conjunto=c.conjunto)
    c.secciones.append(s)
    return s


def seccion(c: Curso, numero: str) -> Seccion:
    return next(s for s in c.secciones if s.numero == numero)


def cifras_de(c: Curso, s: Seccion, pi: str) -> tuple[int, int, int, int, int]:
    if pi in s.cifras:
        return s.cifras[pi]
    bajos, altos = POR_OMISION.get(pi, {}).get(s.numero, SIN_CIFRA)
    return niveles(bajos, altos)


# ---------------------------------------------------------------------------------------------------------------------
# Materialización
# ---------------------------------------------------------------------------------------------------------------------

def _plan(d: Any, c: Curso, mundo: dict[str, Any]) -> None:
    d.execute("INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
              " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
              " WHERE pe.codigo = %s AND cv.codigo = 'AMB-2026' ON CONFLICT DO NOTHING", (c.periodo,))
    d.execute("INSERT INTO abet.asignatura (codigo, nombre) VALUES (%s, %s)", (c.codigo, c.nombre))
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
              " WHERE cv.codigo = 'AMB-2026' AND a.codigo = %s", (c.codigo,))
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero BETWEEN 1 AND 7,"
              " abet.asignatura a WHERE cv.codigo = 'AMB-2026' AND a.codigo = %s", (c.codigo,))
    for pi in (c.plan_pis or c.pis):
        descripcion, instrumento, de_instrumento = c.plan_pi.get(pi, (None, "Informe de laboratorio", None))
        d.execute("INSERT INTO abet.instrumento (catalogo_version_id, nombre) SELECT catalogo_version_id, %s"
                  " FROM abet.catalogo_version WHERE codigo = 'AMB-2026' ON CONFLICT DO NOTHING", (instrumento or "Informe de laboratorio",))
        d.execute(
            "INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id,"
            " instrumento_id, descripcion_instrumento)"
            " SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id, i.instrumento_id, %s"
            " FROM abet.periodo pe JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'"
            " JOIN abet.asignatura a ON a.codigo = %s"
            " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = %s"
            " LEFT JOIN abet.instrumento i ON i.catalogo_version_id = cv.catalogo_version_id AND i.nombre = %s"
            " WHERE pe.codigo = %s", (de_instrumento, c.codigo, pi, instrumento, c.periodo))
        if descripcion is not None:
            d.execute("UPDATE abet.pi SET descripcion = %s WHERE codigo = %s AND catalogo_version_id ="
                      " (SELECT catalogo_version_id FROM abet.catalogo_version WHERE codigo = 'AMB-2026')", (descripcion, pi))


def _filas(c: Curso, s: Seccion, mundo: dict[str, Any], pis: list[str]) -> list[Any]:
    columnas = []
    for pi in pis:
        n1, n2, n3, n4, sin = cifras_de(c, s, pi)
        columnas.append([1] * n1 + [2] * n2 + [3] * n3 + [4] * n4 + [None] * sin)
    alumnos = max(len(columna) for columna in columnas)
    desde = mundo["siguiente_estudiante"]
    mundo["siguiente_estudiante"] += alumnos
    return [C.Fila(2 + i, str(desde + i), tuple(col[i] if i < len(col) else None for col in columnas)) for i in range(alumnos)]


def materializar(ctx: Any) -> dict[str, Any]:
    """Crea la base y todo lo que los Dado describieron. Corre una sola vez por escenario."""
    w = estado(ctx)
    if w["listo"]:
        return w["mundo"]
    ctx.crear_base("periodo")
    if w["utc"]:
        # El clúster desechable hereda la zona del equipo, America/Lima en la Mac de Jefferson, y entrega cada fecha ya en hora de Lima.
        # Neon y la integración continua leen en UTC, así que un generador que no convierte la hora solo falla allá.
        ctx.reiniciar_api(database_url=make_conninfo(ctx.api.ajustes.database_url, options="-c timezone=UTC"))
    d = ctx.api.dueno
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NOT NULL") is True
    mundo: dict[str, Any] = {"siguiente_estudiante": w["primer_estudiante"] or 99200000, "seccion": {}, "carga": {}, "r17": {}, "usuario": {}, "declaracion": {}}
    if w["carrera"] is not None:
        d.execute("UPDATE abet.carrera SET nombre = %s WHERE codigo = 'AMB'", (w["carrera"],))
    # Los números de carga y de declaración de algunos .feature son de ejemplo (9001, 501, 31...), y la base desechable los reparte así.
    for clave, (tabla, columna) in {"carga": ("abet.carga", "carga_id"), "r17": ("abet.mejora_declaracion", "declaracion_id"),
                                    "r18": ("abet.r18_declaracion", "declaracion_id")}.items():
        if clave in w["secuencias"]:
            d.execute(f"SELECT setval(pg_get_serial_sequence('{tabla}', '{columna}'), %s, false)", (w["secuencias"][clave],))
    cursos = list(w["cursos"].values())
    if COORD not in w["cuentas"]:
        # Un .feature sin Antecedentes (r18_plantilla.feature) descarga con la coordinación de siempre, con fila de cada curso que describió.
        w["cuentas"][COORD] = {"carrera": None, "nombre": None, "asignaturas": [c.codigo for c in cursos]}
    for c in cursos:
        _plan(d, c, mundo)
    conjuntos = {s.conjunto for c in cursos for s in c.secciones} | {Conjunto()}
    for conjunto in sorted(conjuntos, key=lambda k: k.version):
        C.conjunto_aprobado(d, conjunto.version, completo=conjunto.completo, aprobado=conjunto.estado == "APROBADO",
                            meta_logro=conjunto.meta, nivel_esperado=conjunto.nivel, corte_rojo=0.50)
    for correo, datos in w["cuentas"].items():
        C.cuenta_coordinador(d, correo, carrera=datos.get("carrera"), asignatura=None, nombre=datos.get("nombre"))
        for codigo in datos.get("asignaturas", ()):
            periodo = w["cursos"][codigo].periodo if codigo in w["cursos"] else PERIODO
            d.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
                      " SELECT u.usuario_id, a.asignatura_id, p.periodo_id FROM acceso.usuario_autorizado u, abet.asignatura a,"
                      " abet.periodo p WHERE u.correo = %s AND a.codigo = %s AND p.codigo = %s"
                      # Con destino, para que el curso que ya coordina otra cuenta falle con 23505 (J-192).
                      " ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING",
                      (correo, codigo, periodo))
        mundo["usuario"][correo] = C.usuario(d, correo)
    for c in cursos:
        for s in c.secciones:
            for correo, nombre in s.profesores:
                if correo not in mundo["usuario"]:
                    d.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, nombre) VALUES (%s, 'PROFESOR', %s)"
                              " ON CONFLICT (correo) DO UPDATE SET nombre = EXCLUDED.nombre", (correo, nombre))
                    mundo["usuario"][correo] = C.usuario(d, correo)
                elif nombre is not None:
                    d.execute("UPDATE acceso.usuario_autorizado SET nombre = %s WHERE correo = %s", (nombre, correo))
    for c in cursos:
        _secciones(ctx, d, c, mundo)
        _analisis(d, c, mundo)
    for despues in w["despues"]:
        despues(d, mundo)
    w["listo"], w["mundo"] = True, mundo
    return mundo


def _secciones(ctx: Any, d: Any, c: Curso, mundo: dict[str, Any]) -> None:
    orden = c.orden_de_subida or [s.numero for s in c.secciones]
    for numero in orden:
        s = seccion(c, numero)
        pis = s.pis or c.pis
        autor = s.profesores[0][0] if s.profesores else None
        carga = C.publicar(d, asignatura=c.codigo, numero=s.numero, pis=pis, filas=_filas(c, s, mundo, pis),
                           nombre_archivo=f"r18_oficial_{c.codigo}_{s.numero}.xlsx", conjunto=s.conjunto.version, carrera=s.carrera,
                           subida_por=autor, periodo=c.periodo)
        mundo["carga"][(c.codigo, s.numero)] = carga
        mundo["seccion"][(c.codigo, s.numero)] = C.seccion(d, c.codigo, s.numero, c.periodo)
        for correo, _ in s.profesores:
            d.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                      (mundo["usuario"][correo], mundo["seccion"][(c.codigo, s.numero)]))
        if not s.declara:
            continue
        categorias = {pi: (tuple(a), tuple(b)) for pi, (a, b) in s.categorias.items()}
        for textos in [*s.extra_r17, s.textos]:
            mundo["r17"][(c.codigo, s.numero)] = C.declarar(d, carga, textos or None, correo=autor,
                                                            categorias=None if textos is not s.textos else categorias or None)
        if s.declaracion_antigua:
            d.execute("UPDATE abet.mejora_declaracion_pi SET categorias_causa = '{}', categorias_accion = '{}' WHERE declaracion_id = %s",
                      (mundo["r17"][(c.codigo, s.numero)],))
        if s.fechas_r17:
            ids = [r[0] for r in d.execute("SELECT declaracion_id FROM abet.mejora_declaracion WHERE carga_id = %s ORDER BY declaracion_id",
                                           (carga,)).fetchall()]
            for declaracion, fecha in zip(ids, s.fechas_r17, strict=False):
                d.execute("UPDATE abet.mejora_declaracion SET declarada_en = %s WHERE declaracion_id = %s", (fecha, declaracion))


def _analisis(d: Any, c: Curso, mundo: dict[str, Any]) -> None:
    from abet_carga import analisis_curso

    if not c.declara_analisis or not c.secciones or any(not s.declara for s in c.secciones):
        return
    visibles = [(mundo["seccion"][(c.codigo, s.numero)], s.numero) for s in c.secciones]
    estado_del_curso = analisis_curso.estado_del_curso(d, c.periodo, c.codigo, visibles)
    textos = {i.pi: c.analisis.get(i.pi, (f"Causa del curso en el PI {i.pi}.", f"Acción del curso en el PI {i.pi}."))
              for i in estado_del_curso.indicadores}
    if c.declarado_por not in mundo["usuario"]:
        return
    d.execute("INSERT INTO abet.r18_borrador (periodo_id, asignatura_id, version, actualizado_por)"
              " SELECT p.periodo_id, a.asignatura_id, 1, %s FROM abet.periodo p, abet.asignatura a WHERE p.codigo = %s AND a.codigo = %s"
              " ON CONFLICT DO NOTHING", (mundo["usuario"][c.declarado_por], c.periodo, c.codigo))
    declaracion, _ = analisis_curso.guardar_declaracion(d, estado_del_curso, mundo["usuario"][c.declarado_por], 1, textos,
                                                        categorias=c.categorias_analisis or None)
    mundo["declaracion"][c.codigo] = declaracion
    if c.declarado_en is not None:
        d.execute("UPDATE abet.r18_declaracion SET declarada_en = %s WHERE declaracion_id = %s", (c.declarado_en, declaracion))


# ---------------------------------------------------------------------------------------------------------------------
# Descarga y lectura del libro
# ---------------------------------------------------------------------------------------------------------------------

def descargar(ctx: Any, codigo: str, correo: str = COORD) -> Any:
    """GET de la ruta 22. Guarda la respuesta y, si es 200, el libro abierto con openpyxl."""
    materializar(ctx)
    ctx.extras["con_sesion"] = correo
    periodo = estado(ctx)["cursos"][codigo].periodo if codigo in estado(ctx)["cursos"] else PERIODO
    respuesta = ctx.sesion(correo).get(RUTA, params={"periodo": periodo, "asignatura": codigo})
    ctx.respuesta = respuesta
    ctx.extras["curso_descargado"] = codigo
    if respuesta.status_code == 200:
        ctx.extras["libro"] = openpyxl.load_workbook(io.BytesIO(respuesta.content))
    return respuesta


def libro(ctx: Any) -> openpyxl.Workbook:
    assert ctx.respuesta is not None and ctx.respuesta.status_code == 200, getattr(ctx.respuesta, "text", "sin respuesta")
    return ctx.extras["libro"]


def r17_de(ctx: Any, codigo: str, numero: str) -> openpyxl.Workbook:
    """El R-17 de la carga de la sección, descargado con la ruta 7."""
    mundo = materializar(ctx)
    respuesta = ctx.sesion(COORD).get(f"/api/cargas/{mundo['carga'][(codigo, numero)]}/r17.xlsx")
    assert respuesta.status_code == 200, respuesta.text
    return openpyxl.load_workbook(io.BytesIO(respuesta.content))


def todas_las_celdas(hoja: Any) -> list[Any]:
    return [c for fila in hoja.iter_rows() for c in fila if c.value is not None]
