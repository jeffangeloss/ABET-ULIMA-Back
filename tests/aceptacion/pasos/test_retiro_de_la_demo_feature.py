"""Pasos de retiro_de_la_demo.feature (US-113 de la spec 013), con pytest-bdd en español (T020).

El .feature manda. db/datos/retirar_demo_2026_2.sql corre con psql 18 como proceso aparte, con -X -v ON_ERROR_STOP=1
y las variables de libpq de la copia desechable del escenario, en el clúster de tests/cluster_desechable.py y nunca
en localhost:5432 ni en Neon. La demo se arma con los ayudantes de tests/cargas_de_prueba.py, con datos inventados:
una carga PUBLICADA que reemplaza a otra en la 410, una PUBLICADA en la 411, el borrador y la declaración de la 410, la
siembra de Química con su plan y una carga PUBLICADA en la 701, y una coordinación inventada que ve la carrera AMB.

El guion deja en una línea los conteos que retiraría, «esperado=tabla:n,...», y con aplicar=1 exige esa misma cadena en
-v esperado. Los conteos de «informa por tabla» se comparan con los que arma esta prueba a mano, así que el guion no se
califica con su propia cuenta.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from psycopg import sql
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
CP = sys.modules["cargas_de_prueba"]
C = CP
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/013-prueba-ambiental-2026-2/aceptacion/retiro_de_la_demo.feature"
RETIRO = RAIZ / "db" / "datos" / "retirar_demo_2026_2.sql"
MARCAR = RAIZ / "db" / "plataforma" / "neon" / "marcar_entorno.sql"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
COORDINACION_ANTERIOR = "coordinacion.anterior@example.invalid"
COORDINACION_DE_SEGUIMIENTO = "coordinacion@example.invalid"
# Lo que el guion debe contar en la demo que arma armar_la_demo(), a mano y en el orden de FR-002.
CONTEOS_DE_LA_DEMO = {
    "mejora_declaracion_pi": 3, "mejora_declaracion": 1, "mejora_borrador_pi": 3, "mejora_borrador": 1,
    "medicion": 39, "rechazo_fila": 1, "carga_fila": 13, "carga_columna": 9, "carga": 3, "archivo_origen": 3,
    "estudiante": 9, "docente_seccion": 2, "seccion": 2, "usuario_baja": 2, "coordinacion_baja": 1,
}
LINEA_ESPERADO = re.compile(r"^esperado=(?P<cadena>[a-z_]+:[0-9]+(?:,[a-z_]+:[0-9]+)*)$", re.MULTILINE)


@scenario(FEATURE, "En seco el retiro informa y no cambia nada")
def test_en_seco_el_retiro_informa_y_no_cambia_nada() -> None:
    """US-113, escenario 1, T020."""


@scenario(FEATURE, "El retiro quita la demo y deja Química igual")
def test_el_retiro_quita_la_demo_y_deja_quimica_igual() -> None:
    """US-113, escenario 2, T020."""


@scenario(FEATURE, "Una sección de 2026-2 que no es de la demo no se toca")
def test_una_seccion_que_no_es_de_la_demo_no_se_toca() -> None:
    """US-113, escenario 3, T020."""


@scenario(FEATURE, "Fuera de develop el retiro no escribe")
def test_fuera_de_develop_el_retiro_no_escribe() -> None:
    """US-113, escenario 4, T020."""


@scenario(FEATURE, "Un conteo inesperado deshace todo")
def test_un_conteo_inesperado_deshace_todo() -> None:
    """US-113, escenario 5, T020."""


# Ayudas

def psql(ctx: Escenario, archivo: Path, *variables: str) -> subprocess.CompletedProcess[str]:
    """Guion de db/ con psql sobre la copia del escenario, con sus -v, siempre por el entorno del clúster desechable."""
    orden = ["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1",
             *[parte for variable in variables for parte in ("-v", variable)], "-f", str(archivo)]
    return subprocess.run(orden, env=CP.entorno_de_programacion(ctx.api.base.nombre), capture_output=True, text=True,
                          encoding="utf-8", check=False, timeout=120)


def poner_marca(ctx: Escenario, marca: str) -> None:
    """Marca la base como develop (preview), como la rama principal (production) o la deja sin marca."""
    if marca == "ninguna":
        ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS NULL").format(sql.Identifier(ctx.api.base.nombre)))
    else:
        entorno = "production" if marca == "principal" else "preview"
        corrida = psql(ctx, MARCAR, f"entorno={entorno}")
        assert corrida.returncode == 0, corrida.stderr
    ctx.extras["marca"] = marca


def instantanea(ctx: Escenario) -> dict[str, tuple[int, str]]:
    """Número de filas y huella del contenido de cada tabla de abet y acceso, para comparar antes y después."""
    tablas = ctx.filas("SELECT table_schema, table_name FROM information_schema.tables"
                       " WHERE table_schema IN ('abet', 'acceso') AND table_type = 'BASE TABLE'"
                       " ORDER BY table_schema, table_name")
    consulta = sql.SQL("SELECT count(*), md5(coalesce(string_agg(x::text, ',' ORDER BY x::text), '')) FROM {}.{} x")
    return {f"{esquema}.{tabla}": tuple(ctx.api.dueno.execute(
        consulta.format(sql.Identifier(esquema), sql.Identifier(tabla))).fetchone()) for esquema, tabla in tablas}


def de_quimica(ctx: Escenario) -> list[Any]:
    """Todo lo que la siembra de Química de 2026-1 deja en la base: secciones, asignaciones, cuentas, alcance, plan y
    cargas con sus filas, mediciones y estudiantes."""
    consultas = (
        "SELECT s.* FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id) WHERE pe.codigo = '2026-1' ORDER BY 1",
        ("SELECT d.* FROM acceso.docente_seccion d JOIN abet.seccion s USING (seccion_id)"
         " JOIN abet.periodo pe USING (periodo_id) WHERE pe.codigo = '2026-1' ORDER BY 1, 2"),
        "SELECT u.* FROM acceso.usuario_autorizado u WHERE u.correo ~ '^(docente70|coordinador\\.quimica)' ORDER BY 1",
        "SELECT ca.* FROM acceso.coordinacion_alcance ca JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '5643'",
        "SELECT pm.* FROM abet.plan_medicion pm JOIN abet.periodo pe USING (periodo_id) WHERE pe.codigo = '2026-1' ORDER BY 1",
        ("SELECT c.* FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.periodo pe USING (periodo_id)"
         " WHERE pe.codigo = '2026-1' ORDER BY 1"),
        ("SELECT m.* FROM abet.medicion m JOIN abet.carga c USING (carga_id) JOIN abet.seccion s USING (seccion_id)"
         " JOIN abet.periodo pe USING (periodo_id) WHERE pe.codigo = '2026-1' ORDER BY 1"),
        "SELECT e.* FROM abet.estudiante e WHERE e.codigo >= '99200000' ORDER BY 1",
    )
    return [ctx.filas(consulta) for consulta in consultas]


def armar_la_demo(ctx: Escenario) -> None:
    """La demo de 2026-2 de develop, con sus cargas, sus borradores y sus declaraciones, y la carga de la 701."""
    conexion = ctx.api.dueno
    pis = ("5.1", "5.2", "5.3")
    primera = C.publicar(conexion, asignatura="450002", numero="410", pis=pis, nombre_archivo="retiro_410_primera.xlsx",
                         filas=C.filas_inventadas(5, desde=99000001, niveles=(3, 4, 2)))
    segunda = C.reemplazar(conexion, primera, nombre_archivo="retiro_410_segunda.xlsx", sin_fila=3,
                           rechazo=(3, "5.2", "NIVEL_FUERA_DE_ESCALA"))
    C.declarar(conexion, segunda)
    C.publicar(conexion, asignatura="450002", numero="411", pis=pis, nombre_archivo="retiro_411.xlsx",
               subida_por="docente411@example.invalid",
               filas=C.filas_inventadas(4, desde=99000006, niveles=(3, 3, 4)))
    ctx.publicar_seccion_de_quimica("701", (1, 1, 2, 1))
    # Una coordinación inventada anterior, con la carrera AMB, que el retiro da de baja. La de seguimiento (J-86) queda.
    conexion.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR')",
                     (COORDINACION_ANTERIOR,))
    conexion.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)"
                     " SELECT u.usuario_id, c.carrera_id FROM acceso.usuario_autorizado u, abet.carrera c"
                     " WHERE u.correo = %s AND c.codigo = 'AMB'", (COORDINACION_ANTERIOR,))
    ctx.extras["quimica_antes"] = de_quimica(ctx)


def esperado_de_la_demo(ctx: Escenario) -> str:
    """Cadena que el guion imprime en seco, tomada con la marca preview y con la marca del escenario restaurada."""
    marca = ctx.extras["marca"]
    poner_marca(ctx, "preview")
    corrida = psql(ctx, RETIRO)
    poner_marca(ctx, marca)
    assert corrida.returncode == 0, corrida.stderr
    return conteos_impresos(corrida)[0]


def conteos_impresos(corrida: subprocess.CompletedProcess[str]) -> tuple[str, dict[str, int]]:
    """Cadena de la línea «esperado=...» de la salida y sus conteos por tabla."""
    encontradas = LINEA_ESPERADO.findall(corrida.stdout)
    assert len(encontradas) == 1, corrida.stdout
    return encontradas[0], {tabla: int(n) for tabla, n in (par.split(":") for par in encontradas[0].split(","))}


def retirar(ctx: Escenario, *, aplicar: bool) -> None:
    ctx.extras["antes"] = instantanea(ctx)
    variables = []
    if aplicar:
        esperado = ctx.extras.get("esperado_guardado") or esperado_de_la_demo(ctx)
        variables = ["aplicar=1", f"esperado={esperado}"]
    ctx.extras["corrida"] = psql(ctx, RETIRO, *variables)


# Antecedentes

@given("una base desechable con la demo de 2026-2 y la siembra de Química")
def _base_con_la_demo(ctx: Escenario) -> None:
    ctx.crear_base("quimica_plan")
    armar_la_demo(ctx)
    assert ctx.cuenta("seccion", "curso_blackboard LIKE 'SINTETICO!_2026%' ESCAPE '!'") == 6, "la demo y Química"


@given(parsers.re(r"la marca de entorno (?P<marca>preview|principal|ninguna)"))
def _marca(ctx: Escenario, marca: str) -> None:
    poner_marca(ctx, marca)


@given(parsers.re(r'la 304 de 450001 en 2026-2 con el curso de Blackboard (?P<curso>[0-9]{5}_450001_304)'))
def _seccion_304(ctx: Escenario, curso: str) -> None:
    """La 304 con su profesor y una carga que comparte un estudiante con la demo, que el retiro debe dejar."""
    conexion = ctx.api.dueno
    conexion.execute("INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)"
                     " SELECT pe.periodo_id, a.asignatura_id, '304', %s FROM abet.periodo pe, abet.asignatura a"
                     " WHERE pe.codigo = '2026-2' AND a.codigo = '450001'", (curso,))
    conexion.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, nombre)"
                     " VALUES ('docente304@example.invalid', 'PROFESOR', 'Profesor Inventado Trescientos Cuatro')")
    conexion.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)"
                     " SELECT u.usuario_id, s.seccion_id FROM acceso.usuario_autorizado u, abet.seccion s"
                     " WHERE u.correo = 'docente304@example.invalid' AND s.curso_blackboard = %s", (curso,))
    C.plan(conexion, "450001", ("2.1",))
    C.publicar(conexion, asignatura="450001", numero="304", pis=("2.1",), nombre_archivo="retiro_304.xlsx",
               subida_por="docente304@example.invalid", filas=C.filas_inventadas(2, desde=99000001, niveles=(3,)))
    ctx.extras["de_la_304"] = {"cargas": 1, "estudiantes": ctx.cuenta("estudiante", "codigo IN ('99000001', '99000002')")}


@given("una medición más en la 410 que la esperada por el guion")
def _medicion_de_mas(ctx: Escenario) -> None:
    ctx.extras["esperado_guardado"] = esperado_de_la_demo(ctx)
    conexion = ctx.api.dueno
    carga_id = int(ctx.uno("SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s USING (seccion_id)"
                           " WHERE s.numero = '410' AND c.estado = 'PUBLICADA' AND s.curso_blackboard LIKE 'SINTETICO%'"))
    conexion.execute("INSERT INTO abet.estudiante (codigo) VALUES ('99000010')")
    conexion.execute("INSERT INTO abet.carga_fila (carga_id, fila_origen, estudiante_id)"
                     " SELECT %s, 7, estudiante_id FROM abet.estudiante WHERE codigo = '99000010'", (carga_id,))
    conexion.execute("INSERT INTO abet.medicion (carga_id, carga_columna_id, pi_id, estudiante_id, estado_evidencia,"
                     " nivel_original, fila_origen) SELECT cc.carga_id, cc.carga_columna_id, cc.pi_id, e.estudiante_id,"
                     " 'CALIFICADO', 3, 7 FROM abet.carga_columna cc, abet.estudiante e"
                     " WHERE cc.carga_id = %s AND cc.pi_codigo = '5.1' AND e.codigo = '99000010'", (carga_id,))


# Cuando

@when("corre el retiro sin aplicar")
def _sin_aplicar(ctx: Escenario) -> None:
    retirar(ctx, aplicar=False)


@when("corre el retiro con aplicar")
def _con_aplicar(ctx: Escenario) -> None:
    retirar(ctx, aplicar=True)


# Entonces

@then("informa por tabla cuántas filas retiraría")
def _informa_por_tabla(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr
    cadena, conteos = conteos_impresos(corrida)
    assert conteos == CONTEOS_DE_LA_DEMO, cadena
    # El orden de la cadena es el de FR-002, de los hijos a los padres.
    assert list(conteos) == list(CONTEOS_DE_LA_DEMO)
    for tabla, n in CONTEOS_DE_LA_DEMO.items():
        assert re.search(rf"^{tabla}: {n}$", corrida.stdout, re.MULTILINE), corrida.stdout
    assert "en seco" in corrida.stdout.lower(), corrida.stdout


@then("la base no cambia")
def _la_base_no_cambia(ctx: Escenario) -> None:
    assert instantanea(ctx) == ctx.extras["antes"]


@then("2026-2 no tiene secciones con curso de Blackboard SINTETICO_")
def _sin_secciones_sinteticas(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id)"
                   " WHERE pe.codigo = '2026-2' AND s.curso_blackboard LIKE 'SINTETICO!_%' ESCAPE '!'") == 0


@then("no quedan cargas, mediciones, borradores ni declaraciones de esas secciones")
def _sin_cargas(ctx: Escenario) -> None:
    for tabla in ("carga", "carga_fila", "carga_columna", "medicion", "rechazo_fila", "mejora_borrador",
                  "mejora_borrador_pi", "mejora_declaracion", "mejora_declaracion_pi"):
        assert ctx.cuenta(tabla, "carga_id IN (SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s USING (seccion_id)"
                                 " JOIN abet.periodo pe USING (periodo_id) WHERE pe.codigo = '2026-2')" if tabla != "carga"
                          else "seccion_id IN (SELECT s.seccion_id FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id)"
                               " WHERE pe.codigo = '2026-2')") == 0, tabla
    # Sus archivos y sus estudiantes quedaron sin cargas y se retiraron, y los de Química siguen.
    assert ctx.cuenta("archivo_origen") == 1
    assert ctx.cuenta("estudiante") == 5
    assert ctx.cuenta("carga") == 1


@then(parsers.parse("{uno}@example.invalid y {otro}@example.invalid quedan inactivas y sin borrar"))
def _cuentas_inactivas(ctx: Escenario, uno: str, otro: str) -> None:
    for correo in (f"{uno}@example.invalid", f"{otro}@example.invalid"):
        assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("PROFESOR", False)]
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE usuario_id IN"
                   " (SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo LIKE 'docente41%')") == 0
    # La coordinación anterior sale de Ambiental sin perder su fila, y la de seguimiento (J-86) sigue con su alcance.
    # Quitarle el alcance a una cuenta COORDINADOR activa rompería Q20, así que pasa a inactiva y conserva sus filas.
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s",
                     COORDINACION_ANTERIOR) == [("COORDINADOR", False)]
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s",
                     COORDINACION_DE_SEGUIMIENTO) == [("COORDINADOR", True)]
    assert ctx.uno("SELECT count(*) FROM acceso.coordinacion_alcance ca JOIN acceso.usuario_autorizado u USING (usuario_id)"
                   " WHERE u.correo = %s", COORDINACION_DE_SEGUIMIENTO) == 1


@then("Química de 2026-1 queda igual")
def _quimica_igual(ctx: Escenario) -> None:
    assert de_quimica(ctx) == ctx.extras["quimica_antes"]
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id)"
                   " WHERE pe.codigo = '2026-1'") == 4


@then("los controles Q01 a Q21 dan 0")
def _controles_en_cero(ctx: Escenario) -> None:
    corrida = psql(ctx, CONTROLES)
    assert corrida.returncode == 0, corrida.stderr
    # Desde V1_18 (spec 018, T023) la línea final nombra también Q22, Q23 y Q24.
    assert "RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q30 devuelven 0 filas." in corrida.stdout, corrida.stdout


@then("la 304 de 450001 sigue con su profesor")
def _la_304_sigue(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr
    assert ctx.filas("SELECT u.correo, u.activo FROM acceso.docente_seccion d JOIN acceso.usuario_autorizado u USING (usuario_id)"
                     " JOIN abet.seccion s USING (seccion_id) WHERE s.numero = '304'"
                     " AND s.curso_blackboard = '20262_450001_304'") == [("docente304@example.invalid", True)]
    # Su carga sigue, y los dos estudiantes que comparte con la demo también, aunque la demo ya no los usa.
    assert ctx.cuenta("carga", "seccion_id IN (SELECT seccion_id FROM abet.seccion WHERE numero = '304')") == 1
    assert ctx.cuenta("estudiante", "codigo IN ('99000001', '99000002')") == 2
    assert ctx.cuenta("estudiante", "codigo ~ '^9900000[3-9]$'") == 0
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id)"
                   " WHERE pe.codigo = '2026-2'") == 1


@then("termina con error sin escribir")
def _error_sin_escribir(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "abet.entorno=preview" in corrida.stderr, corrida.stderr
    assert instantanea(ctx) == ctx.extras["antes"]


@then("termina con error y la base queda como antes")
def _error_y_base_igual(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "esperado" in corrida.stderr, corrida.stderr
    assert instantanea(ctx) == ctx.extras["antes"]
