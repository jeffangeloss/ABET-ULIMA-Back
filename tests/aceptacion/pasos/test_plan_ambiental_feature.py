"""Pasos de plan_ambiental.feature (US-114 de la spec 013), con pytest-bdd en español (T021).

El .feature manda. db/datos/plan_ambiental_2026_2.sql corre con psql 18 como proceso aparte, con -X -v ON_ERROR_STOP=1 y
las variables de libpq de la copia desechable del escenario, en el clúster de tests/cluster_desechable.py y nunca en
localhost:5432 ni en Neon. El CSV de descripciones se arma en tmp_path, en una carpeta con un espacio en su nombre y fuera
de todo repositorio, con textos inventados, y el escenario del repositorio lo deja dentro de un repositorio de git creado
en tmp_path. El PI ajeno de «Un PI ajeno a los SO del curso detiene todo» se declara en una copia del guion con el par
de 450004 cambiado, porque los PI van en el VALUES del guion (J-83). El último escenario sube un export inventado de cada
curso por la API, declara su análisis y descarga su R-17 con el flujo de siempre. Los escenarios de FR-014 corren los dos
guiones con -v con_cargas, el permiso explícito de los cursos cuyas filas con cargas pueden cambiar.
"""

from __future__ import annotations

import csv
import io
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import psycopg
import pytest
from openpyxl import load_workbook
from psycopg import sql
from pytest_bdd import given, scenario, then, when

Escenario = Any
CP = sys.modules["cargas_de_prueba"]
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/013-prueba-ambiental-2026-2/aceptacion/plan_ambiental.feature"
PLAN = RAIZ / "db" / "datos" / "plan_ambiental_2026_2.sql"
ARCHIVO_CSV = "descripciones_plan_2026_2.csv"
TEXTO_DE_PRUEBA = "Texto de prueba."
# El plan de D-66 para 2026-2, por curso, y la sección inventada de cada uno para el R-17.
# D-66 la resolvió Stefanny el 2026-12-07: cada curso mide todos los PI de cada SO que tributa.
PLAN_DE_D_66 = {"450001": ("2.1", "2.2", "7.1", "7.2"), "450002": ("4.1", "4.2", "4.3", "5.1", "5.2", "5.3"),
                "450003": ("1.1", "1.2", "1.3"), "450004": ("6.1", "6.2"), "450046": ("1.1", "1.2", "1.3")}
# Pares nuevos de la corrida: los 18 de D-66 menos los 3 que ya trae 450002 en la base.
FILAS_NUEVAS = 15
SECCIONES = {"450001": "304", "450002": "410", "450003": "410", "450004": "410", "450046": "410"}
FILA_NUEVA = re.compile(r"(?P<n>[0-9]+) filas? nuevas?")
FILA_CAMBIADA = re.compile(r"(?P<n>[0-9]+) descripci(?:ón|ones) cambiadas?")
# FR-013 y D-67. El guion del instrumento y la evaluación de la tabla de evaluación del sílabo 2026-2 de cada curso,
# copiada a mano del sílabo y no del guion. La de 450002 es la de la página 4 del sílabo de PIS (FR-014).
INSTRUMENTO = RAIZ / "db" / "datos" / "instrumento_plan_ambiental_2026_2.sql"
DEL_SILABO = {"450001": "Proyecto 3", "450002": "Proyecto", "450003": "Trabajo de investigación",
              "450004": "Trabajo de experimentación", "450046": "Proyecto"}
# El instrumento de abet.asignatura_so de AMB-2026 (V1_03, la tabla maestra), que el plan toma al registrarse.
DEL_CATALOGO = {"450001": "Trabajo Integrador", "450002": "Trabajo Integrador", "450003": "Trabajo Integrador",
                "450004": "Portafolio", "450046": "Trabajo Integrador"}
# Proyecto 3, Trabajo de investigación y Trabajo de experimentación faltan en AMB-2026, que ya trae Proyecto.
INSTRUMENTOS_NUEVOS = 3
# Las filas de D-66 de los cinco cursos: 4 + 6 + 3 + 2 + 3.
FILAS_DEL_SILABO = 18
INSTRUMENTO_NUEVO = re.compile(r"(?P<n>[0-9]+) instrumentos? nuevos?")
FILA_DE_INSTRUMENTO = re.compile(r"(?P<n>[0-9]+) filas? cambiadas?")
HUELLA = re.compile(r"^esperado=(?P<h>\S+)$", re.MULTILINE)
# FR-014. La línea con las filas con cargas que cambiaron con el permiso de su curso.
CON_PERMISO = re.compile(r"^Filas con cargas que cambian con el permiso de su curso \(curso y PI\): (?P<filas>.+)$",
                         re.MULTILINE)


@scenario(FEATURE, "En seco informa y con aplicar registra sin duplicar")
def test_en_seco_informa_y_con_aplicar_registra_sin_duplicar() -> None:
    """US-114, escenario 1, T021."""


@scenario(FEATURE, "Una descripción distinta se actualiza y se informa")
def test_una_descripcion_distinta_se_actualiza_y_se_informa() -> None:
    """US-114, escenario 2, T021."""


@scenario(FEATURE, "Un PI ajeno a los SO del curso detiene todo")
def test_un_pi_ajeno_a_los_so_del_curso_detiene_todo() -> None:
    """US-114, escenario 3, T021."""


@scenario(FEATURE, "Una fila con cargas no cambia")
def test_una_fila_con_cargas_no_cambia() -> None:
    """US-114, escenario 4, T021."""


@scenario(FEATURE, "El CSV dentro de un repositorio no se lee")
def test_el_csv_dentro_de_un_repositorio_no_se_lee() -> None:
    """US-114, escenario 5, T021."""


@scenario(FEATURE, "Cada curso da su R-17 de Ambiental con sus PI")
def test_cada_curso_da_su_r17_de_ambiental_con_sus_pi() -> None:
    """US-114, escenario 6, T021."""


@scenario(FEATURE, "El instrumento del sílabo reemplaza al del catálogo en el plan de los cinco cursos")
def test_el_instrumento_del_silabo_reemplaza_al_del_catalogo() -> None:
    """US-114, FR-013, escenario 7, T074."""


@scenario(FEATURE, "Un curso declarado con cargas detiene el instrumento del sílabo")
def test_un_curso_declarado_con_cargas_detiene_el_instrumento() -> None:
    """US-114, FR-013, escenario 8, T074."""


@scenario(FEATURE, "En la rama principal el instrumento se escribe solo con la huella de la corrida en seco")
def test_en_la_principal_el_instrumento_exige_la_huella() -> None:
    """US-114, FR-013, escenario 9, T074."""


@scenario(FEATURE, "El R-17 nombra la evaluación del sílabo")
def test_el_r17_nombra_la_evaluacion_del_silabo() -> None:
    """US-114, FR-013, escenario 10, T074."""


@scenario(FEATURE, "Una descripción con cargas cambia solo con el permiso explícito de su curso")
def test_una_descripcion_con_cargas_cambia_solo_con_permiso() -> None:
    """US-114, FR-014, escenario 11, T076."""


@scenario(FEATURE, "El instrumento de un curso con cargas cambia solo con el permiso explícito de su curso")
def test_el_instrumento_con_cargas_cambia_solo_con_permiso() -> None:
    """US-114, FR-014, escenario 12, T076."""


# Ayudas

def descripcion(curso: str, pi: str) -> str:
    """Descripción inventada de un curso y un PI, con tilde, coma y comillas para probar el CSV."""
    return f'Descripción inventada de {curso} PI {pi}: «Trabajo Integrador», semana 15, con "comillas", y una coma.'


def escribir_csv(carpeta: Path, descripciones: dict[tuple[str, str], str | None]) -> Path:
    """CSV de UTF-8 con encabezado asignatura,pi,descripcion en la carpeta, que se crea si no existe."""
    carpeta.mkdir(parents=True, exist_ok=True)
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, lineterminator="\n")
    escritor.writerow(["asignatura", "pi", "descripcion"])
    for (curso, pi), texto in descripciones.items():
        escritor.writerow([curso, pi, texto or ""])
    ruta = carpeta / ARCHIVO_CSV
    ruta.write_bytes(salida.getvalue().encode("utf-8"))
    return ruta


def descripciones_base() -> dict[tuple[str, str], str | None]:
    """Una descripción por curso y PI de D-66. 450002 trae «Texto de prueba.», la que ya tiene la base."""
    return {(curso, pi): TEXTO_DE_PRUEBA if curso == "450002" else descripcion(curso, pi)
            for curso, pis in PLAN_DE_D_66.items() for pi in pis}


def psql(ctx: Escenario, *variables: str, guion: Path = PLAN) -> subprocess.CompletedProcess[str]:
    orden = ["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1",
             *[parte for variable in variables for parte in ("-v", variable)], "-f", str(guion)]
    return subprocess.run(orden, env=CP.entorno_de_programacion(ctx.api.base.nombre), capture_output=True, text=True,
                          encoding="utf-8", check=False, timeout=120)


def correr(ctx: Escenario, *extra: str, aplicar: bool, carpeta: Path | None = None, guion: Path = PLAN) -> None:
    ctx.extras["antes"] = instantanea(ctx)
    variables = [f"carpeta={carpeta or ctx.extras['carpeta']}", *(["aplicar=1"] if aplicar else []), *extra]
    ctx.extras["corrida"] = psql(ctx, *variables, guion=guion)


def instantanea(ctx: Escenario) -> dict[str, Any]:
    """Filas del plan, con su descripción, y número de filas de las tablas que el guion podría tocar."""
    plan = ctx.filas("SELECT a.codigo, p.codigo, pm.instrumento_id, pm.descripcion_instrumento FROM abet.plan_medicion pm"
                     " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.pi p USING (pi_id) ORDER BY 1, 2")
    otras = {tabla: ctx.cuenta(tabla) for tabla in ("seccion", "carga", "carga_columna", "catalogo_vigencia", "instrumento")}
    return {"plan": plan, **otras}


def plan_de_la_base(ctx: Escenario) -> dict[str, tuple[str, ...]]:
    filas = ctx.filas("SELECT a.codigo, p.codigo FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                      " JOIN abet.periodo pe USING (periodo_id) JOIN abet.pi p USING (pi_id)"
                      " WHERE pe.codigo = '2026-2' ORDER BY 1, 2")
    plan: dict[str, list[str]] = {}
    for curso, pi in filas:
        plan.setdefault(curso, []).append(pi)
    return {curso: tuple(pis) for curso, pis in plan.items()}


def informe(ctx: Escenario, patron: re.Pattern[str]) -> int:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr
    coincidencia = patron.search(corrida.stdout)
    assert coincidencia, corrida.stdout
    return int(coincidencia["n"])


def correr_instrumento(ctx: Escenario, *variables: str) -> None:
    ctx.extras["antes"] = instantanea(ctx)
    ctx.extras["corrida"] = psql(ctx, *variables, guion=INSTRUMENTO)


def instrumento_del_plan(ctx: Escenario) -> dict[str, set[str]]:
    """Nombre del instrumento de las filas del plan de 2026-2, por curso."""
    filas = ctx.filas("SELECT a.codigo, i.nombre FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                      " JOIN abet.periodo pe USING (periodo_id) LEFT JOIN abet.instrumento i USING (instrumento_id)"
                      " WHERE pe.codigo = '2026-2'")
    plan: dict[str, set[str]] = {}
    for curso, nombre in filas:
        plan.setdefault(curso, set()).add(nombre)
    return plan


def instrumento_del_catalogo(ctx: Escenario) -> dict[str, set[str]]:
    filas = ctx.filas("SELECT a.codigo, i.nombre FROM abet.asignatura_so aso JOIN abet.asignatura a USING (asignatura_id)"
                      " JOIN abet.catalogo_version cv ON cv.catalogo_version_id = aso.catalogo_version_id"
                      " LEFT JOIN abet.instrumento i ON i.instrumento_id = aso.instrumento_id"
                      " WHERE cv.codigo = 'AMB-2026' AND a.codigo IN ('450001', '450002', '450003', '450004', '450046')")
    catalogo: dict[str, set[str]] = {}
    for curso, nombre in filas:
        catalogo.setdefault(curso, set()).add(nombre)
    return catalogo


def lleva_el_del_silabo(ctx: Escenario) -> None:
    plan = instrumento_del_plan(ctx)
    assert plan == {curso: {nombre} for curso, nombre in DEL_SILABO.items()}


def error_sin_cambios(ctx: Escenario, mensaje: str) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert mensaje in corrida.stderr, corrida.stderr
    assert instantanea(ctx) == ctx.extras["antes"]


# Antecedentes

@given("una base desechable con la vigencia AMB-2026 en 2026-2 y el plan de 450002 con «Texto de prueba.»")
def _base_con_el_plan_de_450002(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    ctx.api.dueno.execute("UPDATE abet.plan_medicion pm SET descripcion_instrumento = %s FROM abet.asignatura a, abet.periodo pe"
                          " WHERE a.asignatura_id = pm.asignatura_id AND pe.periodo_id = pm.periodo_id"
                          " AND a.codigo = '450002' AND pe.codigo = '2026-2'", (TEXTO_DE_PRUEBA,))
    assert plan_de_la_base(ctx) == {"450002": ("5.1", "5.2", "5.3")}
    assert ctx.cuenta("plan_medicion", "descripcion_instrumento = 'Texto de prueba.'") == 3


@given("la marca de entorno preview")
def _marca_preview(ctx: Escenario) -> None:
    ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS 'abet.entorno=preview'")
                          .format(sql.Identifier(ctx.api.base.nombre)))


@given("un CSV inventado de descripciones en una carpeta temporal fuera del repositorio")
def _csv_inventado(ctx: Escenario, tmp_path: Path) -> None:
    carpeta = tmp_path / "descripciones reales"
    escribir_csv(carpeta, descripciones_base())
    assert not any((padre / ".git").exists() for padre in carpeta.resolve().parents), "tmp_path está en un repositorio"
    ctx.extras.update(carpeta=carpeta, tmp=tmp_path)


@given("el CSV con otra descripción para 450002")
def _otra_descripcion(ctx: Escenario) -> None:
    ctx.extras["nuevas_450002"] = {pi: descripcion("450002", pi) for pi in PLAN_DE_D_66["450002"]}
    escribir_csv(ctx.extras["carpeta"], {**descripciones_base(), **{("450002", pi): texto
                                                                    for pi, texto in ctx.extras["nuevas_450002"].items()}})


@given("el PI 1.1 declarado para 450004, que solo tributa al SO 6")
def _pi_ajeno(ctx: Escenario) -> None:
    # La precondición va en la base: 450004 solo tributa al SO 6 y el PI 1.1 existe en AMB-2026, de otro SO.
    assert ctx.filas("SELECT s.numero FROM abet.asignatura_so aso JOIN abet.asignatura a USING (asignatura_id)"
                     " JOIN abet.so s USING (so_id) JOIN abet.catalogo_version cv ON cv.catalogo_version_id = aso.catalogo_version_id"
                     " WHERE a.codigo = '450004' AND cv.codigo = 'AMB-2026'") == [(6,)]
    assert ctx.cuenta("pi", "codigo = '1.1' AND catalogo_version_id = (SELECT catalogo_version_id FROM abet.catalogo_version"
                            " WHERE codigo = 'AMB-2026')") == 1
    texto = PLAN.read_text(encoding="utf-8")
    par = "('450004', '6.2')"
    assert texto.count(par) == 1, "el VALUES del guion ya no declara el par de 450004 con esa forma"
    copia = ctx.extras["tmp"] / "plan_con_pi_ajeno.sql"
    copia.write_text(texto.replace(par, "('450004', '1.1')"), encoding="utf-8")
    ctx.extras["guion"] = copia


@given("una carga PUBLICADA de 450002 sobre el PI 5.1")
def _carga_sobre_5_1(ctx: Escenario) -> None:
    CP.publicar(ctx.api.dueno, asignatura="450002", numero="410", pis=("5.1",), nombre_archivo="plan_410.xlsx",
                filas=CP.filas_inventadas(3, desde=99000001, niveles=(3,)))
    assert ctx.cuenta("carga_columna", "pi_codigo = '5.1'") == 1


@given("el CSV de descripciones dentro de un repositorio de git")
def _csv_en_un_repositorio(ctx: Escenario) -> None:
    repositorio = ctx.extras["tmp"] / "repositorio"
    repositorio.mkdir()
    subprocess.run(["git", "init", "-q", str(repositorio)], check=True, capture_output=True)
    # Un archivo que COPY no podría leer, así que un error de lectura no se confunde con la negativa.
    (repositorio / ARCHIVO_CSV).write_text("no es el CSV de descripciones\n", encoding="utf-8")
    ctx.extras["carpeta"] = repositorio


@given("el plan registrado con aplicar")
def _plan_registrado(ctx: Escenario) -> None:
    correr(ctx, aplicar=True)
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    assert plan_de_la_base(ctx) == PLAN_DE_D_66


@given("una sección inventada de cada curso con su profesor de example.invalid")
def _secciones_inventadas(ctx: Escenario) -> None:
    conexion = ctx.api.dueno
    profesores = {}
    for curso, numero in SECCIONES.items():
        if curso == "450002":
            profesores[curso] = "docente410@example.invalid"
            continue
        correo = f"profesor.{curso}@example.invalid"
        profesores[curso] = correo
        conexion.execute("INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)"
                         " SELECT pe.periodo_id, a.asignatura_id, %s, %s FROM abet.periodo pe, abet.asignatura a"
                         " WHERE pe.codigo = '2026-2' AND a.codigo = %s", (numero, f"SINTETICO_20262_{curso}_{numero}", curso))
        conexion.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, nombre) VALUES (%s, 'PROFESOR', %s)",
                         (correo, f"Profesor Inventado Curso {'Abcde'[list(SECCIONES).index(curso)]}"))
        conexion.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) SELECT u.usuario_id, s.seccion_id"
                         " FROM acceso.usuario_autorizado u, abet.seccion s WHERE u.correo = %s"
                         " AND s.curso_blackboard = %s", (correo, f"SINTETICO_20262_{curso}_{numero}"))
    ctx.extras["profesores"] = profesores


@given("el instrumento del sílabo registrado con aplicar")
def _instrumento_registrado(ctx: Escenario) -> None:
    correr_instrumento(ctx, "aplicar=1")
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    lleva_el_del_silabo(ctx)


@given("una carga PUBLICADA de 450004 sobre el PI 6.1")
def _carga_sobre_6_1(ctx: Escenario) -> None:
    CP.publicar(ctx.api.dueno, asignatura="450004", numero="410", pis=("6.1",), nombre_archivo="plan_450004.xlsx",
                filas=CP.filas_inventadas(3, desde=99000001, niveles=(3,)),
                subida_por=ctx.extras["profesores"]["450004"])
    assert ctx.cuenta("carga_columna", "pi_codigo = '6.1'") == 1


@given("la marca de entorno production")
def _marca_production(ctx: Escenario) -> None:
    ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS 'abet.entorno=production'")
                          .format(sql.Identifier(ctx.api.base.nombre)))


# Cuando

@when("corre el plan sin aplicar")
def _sin_aplicar(ctx: Escenario) -> None:
    correr(ctx, aplicar=False)


@when("corre el plan con aplicar")
def _con_aplicar(ctx: Escenario) -> None:
    correr(ctx, aplicar=True, guion=ctx.extras.get("guion", PLAN))


@when("corre el plan")
def _corre(ctx: Escenario) -> None:
    correr(ctx, aplicar=False)


@when("corre el plan con aplicar y el permiso de 450004")
def _con_aplicar_y_permiso_ajeno(ctx: Escenario) -> None:
    correr(ctx, "con_cargas=450004", aplicar=True)


@when("cada profesor sube un export inventado con las columnas de sus PI y declara su análisis")
def _suben_y_declaran(ctx: Escenario) -> None:
    g = ctx.generador
    for posicion, (curso, pis) in enumerate(PLAN_DE_D_66.items()):
        numero = SECCIONES[curso]
        cabeza = [f"ABET SO{pi} [Total Pts: 4 Score] |90000{i}{posicion}" for i, pi in enumerate(pis)]
        filas = tuple((f"Inventado {n:02d}", "Estudiante", 99300000 + posicion * 100 + n,
                       *[1 + (n + i) % 4 for i, _ in enumerate(pis)]) for n in range(1, 5))
        curso_bb = f"SINTETICO_20262_{curso}_{numero}"
        export = g.Export(f"gc_{curso_bb}_f", ("Last Name", "First Name", "Username", *cabeza), filas)
        contenido = bytes(g.a_bytes(export))
        correo = ctx.extras["profesores"][curso]
        respuesta = ctx.subir(correo, contenido, f"gc_{curso_bb}_fullgc_2026-07-15-00-00-00.xlsx", seccion=numero,
                              asignatura=curso)
        assert respuesta.status_code == 201, (curso, respuesta.status_code, respuesta.text[:200])
        ctx.declarada_antes_del_r17(ctx.carga_id)
        libro = ctx.sesion(correo).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
        assert libro.status_code == 200, (curso, libro.status_code)
        ctx.extras.setdefault("r17", {})[curso] = libro


@when("corre el instrumento del sílabo sin aplicar")
def _instrumento_sin_aplicar(ctx: Escenario) -> None:
    correr_instrumento(ctx)


@when("corre el instrumento del sílabo con aplicar")
def _instrumento_con_aplicar(ctx: Escenario) -> None:
    correr_instrumento(ctx, "aplicar=1")


# Entonces

@then("informa una fila nueva por curso y PI de D-66 y la base no cambia")
def _informa_las_filas_nuevas(ctx: Escenario) -> None:
    # 18 pares de D-66 y 3 que ya trae 450002 en la base.
    assert informe(ctx, FILA_NUEVA) == FILAS_NUEVAS
    assert "en seco" in ctx.extras["corrida"].stdout
    assert instantanea(ctx) == ctx.extras["antes"]


@then("con aplicar registra esas filas")
def _registra(ctx: Escenario) -> None:
    correr(ctx, aplicar=True)
    assert informe(ctx, FILA_NUEVA) == FILAS_NUEVAS
    assert plan_de_la_base(ctx) == PLAN_DE_D_66
    descripciones = {(c, p): d for c, p, d in ctx.filas(
        "SELECT a.codigo, p.codigo, pm.descripcion_instrumento FROM abet.plan_medicion pm"
        " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.pi p USING (pi_id)")}
    assert descripciones == descripciones_base()
    # Cada fila lleva el instrumento del par asignatura y SO, que el catálogo da a las cinco asignaturas.
    assert ctx.cuenta("plan_medicion", "instrumento_id IS NULL") == 0


@then("una segunda corrida con aplicar informa 0 filas nuevas")
def _segunda_corrida(ctx: Escenario) -> None:
    correr(ctx, aplicar=True)
    assert informe(ctx, FILA_NUEVA) == 0
    assert informe(ctx, FILA_CAMBIADA) == 0
    assert instantanea(ctx) == ctx.extras["antes"]


@then("el plan de 450002 deja «Texto de prueba.» y lleva la descripción del CSV")
def _450002_con_la_del_csv(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    descripciones = {pi: d for pi, d in ctx.filas(
        "SELECT p.codigo, pm.descripcion_instrumento FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
        " JOIN abet.pi p USING (pi_id) WHERE a.codigo = '450002'")}
    assert descripciones == ctx.extras["nuevas_450002"]
    assert TEXTO_DE_PRUEBA not in descripciones.values()


@then("el informe dice cuántas descripciones cambió")
def _informe_de_cambiadas(ctx: Escenario) -> None:
    assert informe(ctx, FILA_CAMBIADA) == 3
    assert informe(ctx, FILA_NUEVA) == FILAS_NUEVAS


@then("termina con error y nombra 450004 y 1.1")
def _error_nombra_el_curso_y_el_pi(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "450004 PI 1.1" in corrida.stderr, corrida.stderr


@then("la base no cambia")
def _la_base_no_cambia(ctx: Escenario) -> None:
    assert instantanea(ctx) == ctx.extras["antes"]


@then("termina con error, nombra 450002 y la base no cambia")
def _error_con_cargas(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "El plan de 450002 ya tiene cargas" in corrida.stderr, corrida.stderr
    assert instantanea(ctx) == ctx.extras["antes"]


@then("termina con error sin leerlo")
def _error_sin_leerlo(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "fuera de todo repositorio" in corrida.stderr, corrida.stderr
    # Si hubiera leído el archivo, COPY habría fallado por su encabezado.
    assert "COPY" not in corrida.stderr and "header" not in corrida.stderr.lower(), corrida.stderr
    assert instantanea(ctx) == ctx.extras["antes"]


@then("cada curso da un R-17 PROVISIONAL con «Carrera de Ingeniería Ambiental» y sus PI")
def _r17_de_cada_curso(ctx: Escenario) -> None:
    descripciones = descripciones_base()
    for curso, pis in PLAN_DE_D_66.items():
        libro = ctx.extras["r17"][curso]
        disposicion = libro.headers["content-disposition"]
        assert f"R017_{curso}_{SECCIONES[curso]}_2026-2_PROVISIONAL.xlsx" in disposicion, disposicion
        hoja = load_workbook(io.BytesIO(libro.content))["Cursos de Carrera"]
        assert hoja["B6"].value == "Carrera de Ingeniería Ambiental"
        assert hoja["D8"].value == curso
        assert "PROVISIONAL" in str(hoja["B7"].value)
        # Los PI van en el bloque II y la descripción del instrumento de cada uno en el bloque I, ordenados por SO y PI.
        # Con más de tres PI, el bloque II baja una fila por cada PI de más (BR-R17-08).
        inicio = 24 + max(0, len(pis) - 3)
        assert tuple(hoja[f"B{fila}"].value for fila in range(inicio, inicio + len(pis))) == pis
        assert tuple(hoja[f"G{fila}"].value for fila in range(17, 17 + len(pis))) == tuple(
            descripciones[(curso, pi)] for pi in pis)


@then("informa los instrumentos y las filas que cambiaría y la base no cambia")
def _informa_el_instrumento(ctx: Escenario) -> None:
    assert informe(ctx, INSTRUMENTO_NUEVO) == INSTRUMENTOS_NUEVOS
    assert informe(ctx, FILA_DE_INSTRUMENTO) == FILAS_DEL_SILABO
    assert "en seco" in ctx.extras["corrida"].stdout
    assert instantanea(ctx) == ctx.extras["antes"]
    assert instrumento_del_plan(ctx) == {curso: {nombre} for curso, nombre in DEL_CATALOGO.items()}


@then("con aplicar cada curso declarado lleva el instrumento de su sílabo")
def _registra_el_instrumento(ctx: Escenario) -> None:
    correr_instrumento(ctx, "aplicar=1")
    assert informe(ctx, INSTRUMENTO_NUEVO) == INSTRUMENTOS_NUEVOS
    assert informe(ctx, FILA_DE_INSTRUMENTO) == FILAS_DEL_SILABO
    lleva_el_del_silabo(ctx)
    # Solo cambia el instrumento: las descripciones y las filas del plan siguen como las dejó el plan.
    antes, despues = ctx.extras["antes"], instantanea(ctx)
    assert [(c, p, d) for c, p, _, d in despues["plan"]] == [(c, p, d) for c, p, _, d in antes["plan"]]
    assert despues["instrumento"] == antes["instrumento"] + INSTRUMENTOS_NUEVOS


@then("el catálogo de la carrera conserva su instrumento")
def _conserva_su_instrumento(ctx: Escenario) -> None:
    assert instrumento_del_catalogo(ctx) == {curso: {nombre} for curso, nombre in DEL_CATALOGO.items()}


@then("una segunda corrida con aplicar informa 0 filas cambiadas")
def _segunda_corrida_del_instrumento(ctx: Escenario) -> None:
    correr_instrumento(ctx, "aplicar=1")
    assert informe(ctx, INSTRUMENTO_NUEVO) == 0
    assert informe(ctx, FILA_DE_INSTRUMENTO) == 0
    assert instantanea(ctx) == ctx.extras["antes"]


@then("termina con error, nombra 450004 y la base no cambia")
def _error_con_cargas_de_450004(ctx: Escenario) -> None:
    error_sin_cambios(ctx, "El plan de 450004 ya tiene cargas")
    assert instrumento_del_plan(ctx)["450004"] == {"Portafolio"}


@then("termina con error porque falta -v principal y la base no cambia")
def _error_sin_principal(ctx: Escenario) -> None:
    error_sin_cambios(ctx, "correr con -v principal=1")


@then("con -v principal y aplicar, sin la huella o con otra, termina con error y la base no cambia")
def _error_sin_la_huella(ctx: Escenario) -> None:
    correr_instrumento(ctx, "principal=1", "aplicar=1")
    error_sin_cambios(ctx, "Falta -v esperado")
    correr_instrumento(ctx, "principal=1", "aplicar=1", "esperado=instrumentos_nuevos:0,cambiadas:0,iguales:0,md5:0")
    error_sin_cambios(ctx, "no coincide con -v esperado")


@then("con -v principal, aplicar y la huella de la corrida en seco cada curso declarado lleva el instrumento de su sílabo")
def _con_la_huella(ctx: Escenario) -> None:
    correr_instrumento(ctx, "principal=1")
    assert informe(ctx, FILA_DE_INSTRUMENTO) == FILAS_DEL_SILABO
    assert instantanea(ctx) == ctx.extras["antes"]
    huella = HUELLA.search(ctx.extras["corrida"].stdout)
    assert huella, ctx.extras["corrida"].stdout
    correr_instrumento(ctx, "principal=1", "aplicar=1", f"esperado={huella['h']}")
    assert informe(ctx, FILA_DE_INSTRUMENTO) == FILAS_DEL_SILABO
    lleva_el_del_silabo(ctx)


@then("el R-17 de cada curso nombra la evaluación de su sílabo")
def _r17_con_el_instrumento_del_silabo(ctx: Escenario) -> None:
    for curso, pis in PLAN_DE_D_66.items():
        hoja = load_workbook(io.BytesIO(ctx.extras["r17"][curso].content))["Cursos de Carrera"]
        # El instrumento de cada PI va en la columna E del bloque I, desde la fila 17 (BR-R17-08).
        assert tuple(hoja[f"E{fila}"].value for fila in range(17, 17 + len(pis))) == (DEL_SILABO[curso],) * len(pis), curso


@then("con aplicar y el permiso de 450002 el plan de 450002 lleva la descripción del CSV")
def _descripcion_con_permiso(ctx: Escenario) -> None:
    # En seco, la huella cuenta la única fila con cargas que cambia, la de 5.1.
    correr(ctx, "con_cargas=450002", aplicar=False)
    huella = HUELLA.search(ctx.extras["corrida"].stdout)
    assert huella and ",cambiadas:3,con_cargas:1," in huella["h"], ctx.extras["corrida"].stdout
    assert instantanea(ctx) == ctx.extras["antes"]
    correr(ctx, "con_cargas=450002", aplicar=True)
    assert informe(ctx, FILA_CAMBIADA) == 3
    _450002_con_la_del_csv(ctx)
    # Solo cambian las descripciones de 450002: la carga y su columna siguen donde estaban.
    antes, despues = ctx.extras["antes"], instantanea(ctx)
    assert {k: v for k, v in despues.items() if k != "plan"} == {k: v for k, v in antes.items() if k != "plan"}


@then("con aplicar y el permiso de 450002 cada curso declarado lleva el instrumento de su sílabo")
def _instrumento_con_permiso(ctx: Escenario) -> None:
    correr_instrumento(ctx, "aplicar=1", "con_cargas=450002")
    assert informe(ctx, FILA_DE_INSTRUMENTO) == FILAS_DEL_SILABO
    lleva_el_del_silabo(ctx)
    assert ctx.cuenta("carga_columna", "pi_codigo = '5.1'") == 1


@then("el informe nombra 450002 entre los cursos con cargas que cambiaron")
def _informe_con_permiso(ctx: Escenario) -> None:
    linea = CON_PERMISO.search(ctx.extras["corrida"].stdout)
    assert linea, ctx.extras["corrida"].stdout
    # Solo la fila de 5.1 tiene cargas, así que es la única que nombra.
    assert linea["filas"] == "450002 PI 5.1", linea["filas"]


# Lo que no debe pasar y el .feature no nombra. Cada prueba arma su base y su CSV con los mismos ayudantes.

def _base_y_csv(ctx: Escenario, tmp_path: Path, descripciones: dict[tuple[str, str], str | None]) -> None:
    _base_con_el_plan_de_450002(ctx)
    _marca_preview(ctx)
    ctx.extras.update(carpeta=tmp_path / "descripciones reales", tmp=tmp_path)
    escribir_csv(ctx.extras["carpeta"], descripciones)


def test_un_par_del_csv_que_el_plan_no_declara_detiene_todo(ctx: Escenario, tmp_path: Path) -> None:
    """Un PI mal escrito en el CSV no deja una descripción nula sin aviso, sino que detiene el guion sin escribir."""
    _base_y_csv(ctx, tmp_path, {**descripciones_base(), ("450003", "7.1"): "Texto inventado de otro PI."})
    correr(ctx, aplicar=True)
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "450003 PI 7.1" in corrida.stderr, corrida.stderr
    assert instantanea(ctx) == ctx.extras["antes"]


def test_una_fila_sin_descripcion_queda_nula_y_se_informa(ctx: Escenario, tmp_path: Path) -> None:
    """450003 sin descripción en el CSV se registra con descripción nula y el informe la nombra."""
    _base_y_csv(ctx, tmp_path, {par: texto for par, texto in descripciones_base().items() if par[0] != "450003"})
    correr(ctx, aplicar=True)
    assert informe(ctx, FILA_NUEVA) == FILAS_NUEVAS
    assert "450003 PI 1.3" in ctx.extras["corrida"].stdout, ctx.extras["corrida"].stdout
    assert ctx.filas("SELECT pm.descripcion_instrumento FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                     " WHERE a.codigo = '450003'") == [(None,)] * 3


def test_una_fila_de_la_base_que_el_guion_no_declara_se_informa_y_no_se_borra(ctx: Escenario, tmp_path: Path) -> None:
    """Una fila de 450003 con el PI 2.1, que D-66 no declara, sigue en la base y el informe la nombra."""
    _base_y_csv(ctx, tmp_path, descripciones_base())
    # Con D-66 resuelta, el plan declara todos los PI de cada SO del curso. Para tener uno de más, el catálogo de esta base
    # desechable le suma a 450003 el SO 2, que el de Ambiental no le da.
    ctx.api.dueno.execute(
        "INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id, instrumento_id)"
        " SELECT o.catalogo_version_id, d.asignatura_id, o.so_id, o.instrumento_id FROM abet.asignatura_so o"
        " JOIN abet.asignatura x ON x.asignatura_id = o.asignatura_id AND x.codigo = '450026'"
        " JOIN abet.so s ON s.so_id = o.so_id AND s.numero = 2, abet.asignatura d WHERE d.codigo = '450003'"
        " ON CONFLICT DO NOTHING")
    CP.plan(ctx.api.dueno, "450003", ("2.1",))
    correr(ctx, aplicar=True)
    assert "450003 PI 2.1" in ctx.extras["corrida"].stdout, ctx.extras["corrida"].stdout
    assert plan_de_la_base(ctx)["450003"] == ("1.1", "1.2", "1.3", "2.1")


@pytest.mark.parametrize("marca", ["production", None], ids=["principal", "ninguna"])
def test_fuera_de_develop_el_plan_no_escribe(ctx: Escenario, tmp_path: Path, marca: str | None) -> None:
    # BR-PERIODO-08 y J-82. Con la marca de la rama principal o sin marca, el plan termina con error sin escribir.
    _base_y_csv(ctx, tmp_path, descripciones_base())
    comentario = sql.Literal(f"abet.entorno={marca}") if marca else sql.SQL("NULL")
    ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS {}").format(sql.Identifier(ctx.api.base.nombre), comentario))
    correr(ctx, aplicar=True)
    assert ctx.extras["corrida"].returncode != 0
    assert "abet.entorno=preview" in ctx.extras["corrida"].stderr
    assert instantanea(ctx) == ctx.extras["antes"]


def test_el_instrumento_se_niega_si_un_curso_declarado_no_tiene_plan(ctx: Escenario) -> None:
    """FR-013. Con solo el plan de 450002, el guion del instrumento nombra los cuatro cursos sin plan y no escribe."""
    _base_con_el_plan_de_450002(ctx)
    _marca_preview(ctx)
    correr_instrumento(ctx, "aplicar=1")
    error_sin_cambios(ctx, "Sin plan de 2026-2 con AMB-2026 (curso): 450001, 450003, 450004, 450046.")


def test_sin_marca_el_instrumento_no_escribe(ctx: Escenario, tmp_path: Path) -> None:
    """FR-013 y BR-PERIODO-08. Sin marca de entorno, el guion del instrumento termina con error sin escribir."""
    _base_y_csv(ctx, tmp_path, descripciones_base())
    correr(ctx, aplicar=True)
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS NULL").format(sql.Identifier(ctx.api.base.nombre)))
    correr_instrumento(ctx, "aplicar=1")
    error_sin_cambios(ctx, "abet.entorno=preview")


def test_el_instrumento_espera_a_una_carga_en_curso(ctx: Escenario, tmp_path: Path) -> None:
    """FR-005 y FR-013. Una carga de 450004 que se está registrando, cuya clave foránea tiene FOR KEY SHARE sobre la fila del
    plan, hace esperar al guion, que con lock_timeout termina con error sin escribir. Sin su FOR UPDATE, el UPDATE no
    esperaría y cambiaría el instrumento de una fila que queda con cargas. Al soltarse la carga, el guion escribe."""
    _base_y_csv(ctx, tmp_path, descripciones_base())
    correr(ctx, aplicar=True)
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    entorno = CP.entorno_de_programacion(ctx.api.base.nombre)
    claves = (("host", "PGHOST"), ("port", "PGPORT"), ("user", "PGUSER"), ("dbname", "PGDATABASE"), ("password", "PGPASSWORD"))
    with psycopg.connect(**{clave: entorno[variable] for clave, variable in claves if variable in entorno}) as carga_en_curso:
        carga_en_curso.execute("SELECT 1 FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                               " WHERE a.codigo = '450004' FOR KEY SHARE OF pm")
        ctx.extras["antes"] = instantanea(ctx)
        corrida = subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=verbose", "-v", "aplicar=1",
                                  "-f", str(INSTRUMENTO)], env={**entorno, "PGOPTIONS": "-c lock_timeout=1500"},
                                 capture_output=True, text=True, encoding="utf-8", check=False, timeout=120)
        assert corrida.returncode != 0
        assert "55P03" in corrida.stderr, corrida.stderr
        assert instantanea(ctx) == ctx.extras["antes"]
        carga_en_curso.rollback()
    correr_instrumento(ctx, "aplicar=1")
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    lleva_el_del_silabo(ctx)


@pytest.mark.parametrize("guion", ["plan", "instrumento"])
def test_el_permiso_de_un_curso_que_el_guion_no_declara_se_niega(ctx: Escenario, tmp_path: Path, guion: str) -> None:
    """FR-014. Un permiso con un curso mal escrito no queda sin uso en silencio: el guion termina con error sin escribir."""
    _base_y_csv(ctx, tmp_path, descripciones_base())
    if guion == "plan":
        correr(ctx, "con_cargas=450002, 450099", aplicar=True)
    else:
        correr(ctx, aplicar=True)
        assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
        correr_instrumento(ctx, "aplicar=1", "con_cargas=450002, 450099")
    error_sin_cambios(ctx, "El permiso con_cargas nombra un curso que el guion no declara: 450099.")


def test_sin_cargas_el_permiso_no_cambia_nada(ctx: Escenario, tmp_path: Path) -> None:
    """FR-014. El permiso de un curso sin cargas no cambia lo que escribe el guion ni su huella."""
    _base_y_csv(ctx, tmp_path, descripciones_base())
    correr(ctx, aplicar=False)
    sin_permiso = HUELLA.search(ctx.extras["corrida"].stdout)
    correr(ctx, "con_cargas=450002", aplicar=False)
    con_permiso = HUELLA.search(ctx.extras["corrida"].stdout)
    assert sin_permiso and con_permiso, ctx.extras["corrida"].stdout
    assert sin_permiso["h"] == con_permiso["h"]
    assert ",con_cargas:0," in con_permiso["h"], con_permiso["h"]
    assert not CON_PERMISO.search(ctx.extras["corrida"].stdout)


def test_en_la_principal_la_huella_cuenta_las_filas_con_cargas(ctx: Escenario, tmp_path: Path) -> None:
    """FR-014 en la rama principal. La huella de la corrida en seco con el permiso cuenta la fila con cargas que cambia, y
    la escritura exige ese mismo permiso además de la huella."""
    _base_y_csv(ctx, tmp_path, descripciones_base())
    correr(ctx, aplicar=True)
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    _carga_sobre_5_1(ctx)
    _marca_production(ctx)
    correr_instrumento(ctx, "principal=1", "con_cargas=450002")
    assert instantanea(ctx) == ctx.extras["antes"]
    huella = HUELLA.search(ctx.extras["corrida"].stdout)
    assert huella, ctx.extras["corrida"].stdout
    assert ",cambiadas:18,con_cargas:1," in huella["h"], huella["h"]
    correr_instrumento(ctx, "principal=1", "aplicar=1", f"esperado={huella['h']}")
    error_sin_cambios(ctx, "El plan de 450002 ya tiene cargas")
    correr_instrumento(ctx, "principal=1", "aplicar=1", "con_cargas=450002", f"esperado={huella['h']}")
    assert informe(ctx, FILA_DE_INSTRUMENTO) == FILAS_DEL_SILABO
    lleva_el_del_silabo(ctx)


def test_el_plan_espera_a_una_carga_en_curso(ctx: Escenario, tmp_path: Path) -> None:
    """FR-005 y FR-014. Como en el guion del instrumento, una carga de 450004 que se está registrando, con FOR KEY SHARE
    sobre la fila del plan, hace esperar al guion del plan, que con lock_timeout termina con error sin escribir. Sin su
    FOR UPDATE, el UPDATE no esperaría y cambiaría la descripción de una fila que queda con cargas."""
    _base_y_csv(ctx, tmp_path, descripciones_base())
    correr(ctx, aplicar=True)
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stderr
    otra = {("450004", pi): f"Otra descripción inventada de 450004 PI {pi}." for pi in PLAN_DE_D_66["450004"]}
    escribir_csv(ctx.extras["carpeta"], {**descripciones_base(), **otra})
    entorno = CP.entorno_de_programacion(ctx.api.base.nombre)
    claves = (("host", "PGHOST"), ("port", "PGPORT"), ("user", "PGUSER"), ("dbname", "PGDATABASE"), ("password", "PGPASSWORD"))
    with psycopg.connect(**{clave: entorno[variable] for clave, variable in claves if variable in entorno}) as carga_en_curso:
        carga_en_curso.execute("SELECT 1 FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                               " WHERE a.codigo = '450004' FOR KEY SHARE OF pm")
        ctx.extras["antes"] = instantanea(ctx)
        corrida = subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=verbose", "-v", "aplicar=1",
                                  "-v", f"carpeta={ctx.extras['carpeta']}", "-f", str(PLAN)],
                                 env={**entorno, "PGOPTIONS": "-c lock_timeout=1500"},
                                 capture_output=True, text=True, encoding="utf-8", check=False, timeout=120)
        assert corrida.returncode != 0
        assert "55P03" in corrida.stderr, corrida.stderr
        assert instantanea(ctx) == ctx.extras["antes"]
        carga_en_curso.rollback()
    correr(ctx, aplicar=True)
    assert informe(ctx, FILA_CAMBIADA) == 2
