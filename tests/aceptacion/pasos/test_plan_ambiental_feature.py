"""Pasos de plan_ambiental.feature (US-114 de la spec 013), con pytest-bdd en español (T021).

El .feature manda. db/datos/plan_ambiental_2026_2.sql corre con psql 18 como proceso aparte, con -X -v ON_ERROR_STOP=1 y
las variables de libpq de la copia desechable del escenario, en el clúster de tests/cluster_desechable.py y nunca en
localhost:5432 ni en Neon. El CSV de descripciones se arma en tmp_path, en una carpeta con un espacio en su nombre y fuera
de todo repositorio, con textos inventados, y el escenario del repositorio lo deja dentro de un repositorio de git creado
en tmp_path. El PI ajeno de «Un PI ajeno a los SO del curso detiene todo» se declara en una copia del guion con el par
de 450004 cambiado, porque los PI van en el VALUES del guion (J-83). El último escenario sube un export inventado de cada
curso por la API, declara su análisis y descarga su R-17 con el flujo de siempre.
"""

from __future__ import annotations

import csv
import io
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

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


def correr(ctx: Escenario, *, aplicar: bool, carpeta: Path | None = None, guion: Path = PLAN) -> None:
    ctx.extras["antes"] = instantanea(ctx)
    variables = [f"carpeta={carpeta or ctx.extras['carpeta']}", *(["aplicar=1"] if aplicar else [])]
    ctx.extras["corrida"] = psql(ctx, *variables, guion=guion)


def instantanea(ctx: Escenario) -> dict[str, Any]:
    """Filas del plan, con su descripción, y número de filas de las tablas que el guion podría tocar."""
    plan = ctx.filas("SELECT a.codigo, p.codigo, pm.instrumento_id, pm.descripcion_instrumento FROM abet.plan_medicion pm"
                     " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.pi p USING (pi_id) ORDER BY 1, 2")
    otras = {tabla: ctx.cuenta(tabla) for tabla in ("seccion", "carga", "carga_columna", "catalogo_vigencia")}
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
