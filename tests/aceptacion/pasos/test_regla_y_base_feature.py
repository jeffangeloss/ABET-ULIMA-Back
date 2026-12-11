"""Pasos de regla_y_base.feature (spec 023, T410 a T413, US-294, US-296 y US-297).

El .feature manda. Los 8 escenarios corren aquí con pytest-bdd, con 22 casos en el módulo, contadas las pruebas de pytest de la rama principal y de las guardas. Ninguna prueba toca Neon: la base es una copia
desechable del clúster de tests/cluster_desechable.py, y V1_20 y db/datos/regla_3_notas_completas.sql corren con psql como
procesos aparte, con las variables de libpq de la copia. flyway_schema_history, que la copia no trae porque las migraciones se
aplican con psql, se arma como un doble con las versiones de db/migration que la base tiene, para que el guion compruebe V1_20.
"""

from __future__ import annotations

import io
import re
import subprocess
from pathlib import Path
from typing import Any

import psycopg
import pytest
from openpyxl import load_workbook
from psycopg import errors, sql
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/023-notas-completas/aceptacion/regla_y_base.feature"
V1_20 = RAIZ / "db" / "migration" / "V1_20__notas_completas.sql"
GUION = RAIZ / "db" / "datos" / "regla_3_notas_completas.sql"
EXPORT_410 = "sintetico_20262_450002_410.xlsx"
PROFESOR_410 = "docente410@example.invalid"
SECCION_ASIGNATURA = "450002"
HOJA = "Cursos de Carrera"
CONSTANCIA = "Constancia"


# Escenarios

@scenario(FEATURE, "Con la regla 3 definida y el conjunto en borrador el R-17 sigue provisional")
def test_con_la_regla_3_definida_y_el_conjunto_en_borrador_el_r17_sigue_provisional() -> None:
    """US-294."""


@scenario(FEATURE, "Las rutas de resultados dejan de listar la regla 3 entre los parámetros pendientes")
def test_las_rutas_de_resultados_dejan_de_listar_la_regla_3() -> None:
    """US-294."""


@scenario(FEATURE, "La base V1_20 admite el motivo y el valor nuevos")
def test_la_base_v1_20_admite_el_motivo_y_el_valor_nuevos() -> None:
    """US-296."""


@scenario(FEATURE, "La base V1_20 sigue rechazando lo que no está en sus listas")
def test_la_base_v1_20_sigue_rechazando_lo_que_no_esta_en_sus_listas() -> None:
    """US-296."""


@scenario(FEATURE, "V1_20 no reescribe las cargas publicadas")
def test_v1_20_no_reescribe_las_cargas_publicadas() -> None:
    """US-296, T413."""


@scenario(FEATURE, "El guion en seco informa y no escribe")
def test_el_guion_en_seco_informa_y_no_escribe() -> None:
    """US-297."""


@scenario(FEATURE, "El guion aplicado define la regla 3 en los dos conjuntos y repetirlo no cambia nada")
def test_el_guion_aplicado_define_la_regla_3_en_los_dos_conjuntos() -> None:
    """US-297."""


@scenario(FEATURE, "El guion se detiene sin escribir cuando la base no está lista")
def test_el_guion_se_detiene_sin_escribir_cuando_la_base_no_esta_lista() -> None:
    """US-297."""


# Ayudas

def _libro(ctx: Escenario) -> dict[str, dict[str, Any]]:
    """Celdas con valor de cada hoja del libro de la respuesta."""
    if "libro" not in ctx.extras:
        assert ctx.respuesta is not None and ctx.respuesta.status_code == 200, "el escenario todavía no descargó el libro"
        libro = load_workbook(io.BytesIO(ctx.respuesta.content), read_only=True, data_only=True)
        ctx.extras["libro"] = {hoja.title: {c.coordinate: c.value for fila in hoja.iter_rows() for c in fila
                                            if getattr(c, "value", None) is not None} for hoja in libro.worksheets}
        libro.close()
    return ctx.extras["libro"]


def _psql(ctx: Escenario, archivo: Path, *variables: str, una_transaccion: bool = False) -> subprocess.CompletedProcess[str]:
    """Archivo corrido con psql sobre la copia del escenario, en el clúster desechable y nunca en localhost:5432 ni en Neon."""
    entorno = ctx.plantillas.base_desechable._entorno()
    argumentos = [parte for variable in variables for parte in ("-v", variable)]
    return subprocess.run([entorno.get("PSQL", "psql"), "-X", "-q", "-v", "ON_ERROR_STOP=1", *(["-1"] if una_transaccion else []),
                           *argumentos, "-d", ctx.api.base.nombre, "-f", str(archivo)],
                          env=entorno, capture_output=True, text=True, check=False, timeout=300)


def _marcar(ctx: Escenario, marca: str) -> None:
    comentario = sql.Literal(f"abet.entorno={marca}")
    ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS {}").format(sql.Identifier(ctx.api.base.nombre), comentario))


def _historial_de_flyway(ctx: Escenario, hasta: tuple[int, ...]) -> None:
    """Doble de abet.flyway_schema_history con las versiones de db/migration hasta la que tiene la base."""
    versiones = sorted(tuple(int(p) for p in ruta.name[1:].split("__", 1)[0].split("_"))
                       for ruta in (RAIZ / "db" / "migration").glob("V*__*.sql"))
    ctx.api.dueno.execute("CREATE TABLE abet.flyway_schema_history (installed_rank serial PRIMARY KEY, version text NOT NULL,"
                          " success boolean NOT NULL)")
    for version in (v for v in versiones if v <= hasta):
        ctx.api.dueno.execute("INSERT INTO abet.flyway_schema_history (version, success) VALUES (%s, true)",
                              (f"{version[0]}.{version[1]:02d}",))


def _estado_del_trato(ctx: Escenario) -> list[tuple[Any, ...]]:
    return ctx.filas("SELECT c.codigo, pv.estado, pv.valor_texto FROM abet.parametro_valor pv"
                     " JOIN abet.conjunto_reglas cr USING (conjunto_reglas_id) JOIN abet.carrera c USING (carrera_id)"
                     " WHERE cr.version = 'R-2026-BORRADOR' AND pv.clave = 'TRATO_SIN_EVIDENCIA' ORDER BY c.codigo")


def _parametros(ctx: Escenario) -> list[tuple[Any, ...]]:
    return ctx.filas("SELECT conjunto_reglas_id, clave, estado, valor_numero, valor_texto FROM abet.parametro_valor"
                     " ORDER BY conjunto_reglas_id, clave")


def _subir_la_410(ctx: Escenario) -> None:
    """La 410 publicada con el export inventado, por la API, con la sesión de su profesor."""
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "1")
    ctx.api.cliente()
    respuesta = ctx.subir(PROFESOR_410, ctx.de_inventados(EXPORT_410), EXPORT_410, "410")
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text


# US-294

@when("el profesor descarga el R-17 de esa carga")
def _descarga_el_r17(ctx: Escenario) -> None:
    assert ctx.profesor is not None and ctx.carga_id is not None
    ctx.extras.pop("libro", None)
    # El R-17 pide el análisis declarado (FR-017 de la spec 005), así que la carga se declara antes de descargarlo.
    ctx.declarada_antes_del_r17(ctx.carga_id)
    ctx.respuesta = ctx.sesion(ctx.profesor).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text[:300]


@then(parsers.re(r'la hoja "Cursos de Carrera" muestra bajo el título una franja que contiene "(?P<a>[^"]+)" y "(?P<b>[^"]+)"'))
def _franja(ctx: Escenario, a: str, b: str) -> None:
    celdas = _libro(ctx)[HOJA]
    assert "E6" in celdas, "el título de la hoja no está en E6"
    assert a in str(celdas["B7"]) and b in str(celdas["B7"]), celdas["B7"]


@then(parsers.re(r'abet\.v_r17_por_pi devuelve 3 filas de ese carga_id con provisional verdadero y trato_sin_evidencia '
                 r'"(?P<trato>[A-Z_]+)"'))
def _vista(ctx: Escenario, trato: str) -> None:
    assert ctx.filas("SELECT provisional, trato_sin_evidencia FROM abet.v_r17_por_pi WHERE carga_id = %s", ctx.carga_id) == [
        (True, trato)] * 3


@then(parsers.re(r'la hoja "Constancia" no nombra (?P<clave>[A-Z_0-9]+) entre los parámetros pendientes'))
def _constancia_sin_la_clave(ctx: Escenario, clave: str) -> None:
    celdas = _libro(ctx)[CONSTANCIA]
    filas = [(celdas.get(f"A{n}"), celdas.get(f"B{n}")) for n in range(1, max(int(re.sub(r"[A-Z]+", "", r)) for r in celdas) + 1)]
    pendientes = [valor for rotulo, valor in filas if rotulo == "Parámetros pendientes"]
    assert len(pendientes) == 1, filas
    assert clave not in str(pendientes[0]) and "CORTE_ROJO" in str(pendientes[0]), pendientes[0]
    assert clave not in " ".join(str(v) for v in celdas.values() if isinstance(v, str) and "pendiente" in v.lower()), pendientes


@then(parsers.re(r'la sección (?P<numero>[0-9]+) de "(?P<asignatura>[0-9]+)" trae provisional verdadero, '
                 r'conjunto_reglas_estado "(?P<estado>[A-Z]+)" y parametros_pendientes con (?P<lista>.+)'))
def _seccion_de_resultados(ctx: Escenario, numero: str, asignatura: str, estado: str, lista: str) -> None:
    secciones = [s for s in ctx.respuesta.json()["secciones"] if (s["asignatura"]["codigo"], s["numero"]) == (asignatura, numero)]
    assert len(secciones) == 1, ctx.respuesta.text[:300]
    seccion = secciones[0]
    assert seccion["provisional"] is True and seccion["conjunto_reglas_estado"] == estado, seccion
    esperados = set(re.findall(r"[A-Z][A-Z_0-9]+", lista))
    assert set(seccion["parametros_pendientes"]) == esperados, seccion["parametros_pendientes"]
    assert "TRATO_SIN_EVIDENCIA" not in seccion["parametros_pendientes"]
    assert "NO_SE_ADMITE" not in ctx.respuesta.text, "ningún texto muestra el valor de la regla (AD-367)"


# US-296

@given("que la base V1_20 tiene una carga PUBLICADA de la 410 con su columna del PI 5.2")
def _base_v1_20_con_la_410(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    assert "NO_SE_ADMITE" in ctx.uno("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conname = 'ck_parametro_valor_trato'")
    _subir_la_410(ctx)
    assert ctx.uno("SELECT count(*) FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = '5.2'", ctx.carga_id) == 1


def _campos(texto: str) -> dict[str, str]:
    campos = dict(re.findall(r"\b(motivo|efecto|fila_origen|clave|estado|valor_texto) ([A-Za-z_0-9]+)", texto))
    columna = re.search(r"la columna del PI (?P<pi>[0-9]\.[0-9])", texto)
    if columna:
        campos["columna"] = columna["pi"]
    return campos


@when(parsers.re(r'un INSERT en (?P<tabla>abet\.rechazo_fila|abet\.parametro_valor) trae (?P<campos>.+)'))
def _insert(ctx: Escenario, tabla: str, campos: str) -> None:
    datos = _campos(campos)
    ctx.extras["error"] = None
    try:
        if tabla == "abet.rechazo_fila":
            columna = ctx.columna_id(ctx.carga_id, datos["columna"]) if "columna" in datos else None
            ctx.api.dueno.execute("INSERT INTO abet.rechazo_fila (carga_id, fila_origen, carga_columna_id, motivo, efecto)"
                                  " VALUES (%s, %s, %s, %s, %s)",
                                  (ctx.carga_id, int(datos["fila_origen"]), columna, datos["motivo"], datos["efecto"]))
        else:
            # Un conjunto nuevo, porque el R-2026-BORRADOR ya trae su fila de la clave y la llave primaria chocaría.
            ctx.api.dueno.execute("INSERT INTO abet.conjunto_reglas (carrera_id, version)"
                                  " SELECT carrera_id, 'R-PRUEBA-V1-20' FROM abet.carrera WHERE codigo = 'AMB'")
            ctx.api.dueno.execute("INSERT INTO abet.parametro_valor (conjunto_reglas_id, clave, estado, valor_texto)"
                                  " SELECT conjunto_reglas_id, %s, %s, %s FROM abet.conjunto_reglas WHERE version = 'R-PRUEBA-V1-20'",
                                  (datos["clave"], datos["estado"], datos["valor_texto"]))
    except psycopg.Error as error:
        ctx.extras["error"] = error


@then("la base acepta la fila")
def _acepta(ctx: Escenario) -> None:
    assert ctx.extras["error"] is None, ctx.extras["error"]


@then(parsers.re(r'la base responde con la violación de (?P<restriccion>ck_[a-z_0-9]+)'))
def _viola(ctx: Escenario, restriccion: str) -> None:
    error = ctx.extras["error"]
    assert isinstance(error, errors.CheckViolation), error
    assert error.diag.constraint_name == restriccion, error.diag.constraint_name


@given('una base PostgreSQL 18 desechable en V1_18 con la carga PUBLICADA de "sintetico_20262_450002_410.xlsx" en la sección 410 '
       'y sus 33 mediciones CALIFICADO')
def _base_v1_18_con_la_410(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_20")
    assert ctx.uno("SELECT count(*) FROM pg_constraint WHERE conname = 'ck_parametro_valor_trato'"
                   " AND pg_get_constraintdef(oid) LIKE '%NO_SE_ADMITE%'") == 0, "la base de partida ya trae V1_20"
    _subir_la_410(ctx)
    ctx.extras["antes_carga"] = ctx.filas("SELECT conjunto_reglas_id, estado FROM abet.carga WHERE carga_id = %s", ctx.carga_id)
    assert ctx.extras["antes_carga"][0][1] == "PUBLICADA"
    assert ctx.filas("SELECT estado_evidencia, count(*) FROM abet.medicion WHERE carga_id = %s GROUP BY 1", ctx.carga_id) == [
        ("CALIFICADO", 33)]
    ctx.extras["antes_mediciones"] = ctx.filas("SELECT medicion_id, pi_id, estudiante_id, nivel_original FROM abet.medicion"
                                               " WHERE carga_id = %s ORDER BY medicion_id", ctx.carga_id)


@when("se aplican las migraciones pendientes hasta V1_20")
def _aplica_v1_20(ctx: Escenario) -> None:
    # Como correr_pruebas.sh y Flyway, en orden y cada migración en su transacción: las posteriores a V1_18 hasta V1_20. V1_19
    # es de la spec 022 y entra aquí cuando su archivo esté en db/migration.
    pendientes = sorted((tuple(int(p) for p in ruta.name[1:].split("__", 1)[0].split("_")), ruta)
                        for ruta in (RAIZ / "db" / "migration").glob("V*__*.sql"))
    pendientes = [ruta for version, ruta in pendientes if (1, 18) < version <= (1, 20)]
    assert V1_20 in pendientes
    for ruta in pendientes:
        corrida = _psql(ctx, ruta, una_transaccion=True)
        assert corrida.returncode == 0, f"{ruta.name}: {corrida.stderr}"


@then(parsers.re(r'abet\.medicion conserva (?P<n>[0-9]+) filas de esa carga, todas con estado_evidencia "(?P<estado>[A-Z_]+)"'))
def _conserva_mediciones(ctx: Escenario, n: str, estado: str) -> None:
    assert ctx.filas("SELECT estado_evidencia, count(*) FROM abet.medicion WHERE carga_id = %s GROUP BY 1", ctx.carga_id) == [
        (estado, int(n))]
    assert ctx.filas("SELECT medicion_id, pi_id, estudiante_id, nivel_original FROM abet.medicion WHERE carga_id = %s"
                     " ORDER BY medicion_id", ctx.carga_id) == ctx.extras["antes_mediciones"]


@then('la carga conserva su conjunto_reglas_id y su estado "PUBLICADA"')
def _conserva_la_carga(ctx: Escenario) -> None:
    assert ctx.filas("SELECT conjunto_reglas_id, estado FROM abet.carga WHERE carga_id = %s", ctx.carga_id) == ctx.extras["antes_carga"]
    assert ctx.extras["antes_carga"][0][1] == "PUBLICADA"


@then("el comentario de abet.rechazo_fila.motivo nombra NIVEL_VACIO entre los motivos con RECHAZA_FILA")
def _comentario(ctx: Escenario) -> None:
    comentario = ctx.uno("SELECT col_description('abet.rechazo_fila'::regclass, (SELECT attnum FROM pg_attribute"
                         " WHERE attrelid = 'abet.rechazo_fila'::regclass AND attname = 'motivo'))")
    con_fila = re.search(r"RECHAZA_FILA con (?P<lista>[^;]+);", comentario)
    assert con_fila is not None and "NIVEL_VACIO" in con_fila["lista"], comentario
    assert "NIVEL_VACIO" not in comentario.split("RECHAZA_CARGA", 1)[1], comentario


# US-297

@given(parsers.re(r'una base PostgreSQL 18 desechable (?P<estado>en V1_(?:18|20) con la marca abet\.entorno "(?P<marca>[a-z]+)"'
                  r'(?P<resto>.*))'))
def _base_del_guion(ctx: Escenario, estado: str, marca: str, resto: str) -> None:
    v1_18 = estado.startswith("en V1_18")
    ctx.crear_base("antes_de_v1_20" if v1_18 else "periodo")
    _historial_de_flyway(ctx, (1, 18) if v1_18 else (1, 20))
    _marcar(ctx, marca)
    if "el R-2026-BORRADOR de AMB en estado APROBADO" in resto:
        ctx.api.dueno.execute("UPDATE abet.conjunto_reglas SET estado = 'APROBADO', aprobado_por = 'Comité de prueba',"
                              " aprobado_en = DATE '2026-10-01' WHERE version = 'R-2026-BORRADOR'"
                              " AND carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = 'AMB')")
    # Sin los otros parámetros que no debe tocar el guion, y con la regla 3 como la dejan V1_06 y V1_13.
    assert _estado_del_trato(ctx) == [("AMB", "PENDIENTE", None), ("IND", "PENDIENTE", None)]
    ctx.extras["antes_parametros"] = _parametros(ctx)


@when(parsers.re(r'se corre db/datos/regla_3_notas_completas\.sql(?P<como>.*)'))
def _corre_el_guion(ctx: Escenario, como: str) -> None:
    # «sin -v aplicar=1» es la corrida en seco, y «con -v aplicar=1», la que escribe.
    variables = ["aplicar=1"] if re.search(r"(?<!sin )-v aplicar=1", como) else []
    veces = 2 if "dos veces" in como else 1
    ctx.extras["corridas"] = [_psql(ctx, GUION, *variables) for _ in range(veces)]


@then(parsers.re(r'el guion termina sin error y avisa «(?P<a>[^»]+)» y «(?P<b>[^»]+)»'))
def _termina_bien(ctx: Escenario, a: str, b: str) -> None:
    [corrida] = ctx.extras["corridas"]
    assert corrida.returncode == 0, corrida.stderr
    assert a in corrida.stdout and b in corrida.stdout, corrida.stdout


@then(parsers.re(r'el guion termina con error y el aviso «(?P<aviso>[^»]+)»'))
def _termina_mal(ctx: Escenario, aviso: str) -> None:
    [corrida] = ctx.extras["corridas"]
    assert corrida.returncode == 3, (corrida.returncode, corrida.stderr)
    assert aviso in corrida.stderr, corrida.stderr


@then("TRATO_SIN_EVIDENCIA sigue en PENDIENTE en los dos R-2026-BORRADOR")
def _sigue_pendiente(ctx: Escenario) -> None:
    assert _estado_del_trato(ctx) == [("AMB", "PENDIENTE", None), ("IND", "PENDIENTE", None)]
    assert _parametros(ctx) == ctx.extras["antes_parametros"]


@then(parsers.re(r'TRATO_SIN_EVIDENCIA queda DEFINIDO con valor_texto "NO_SE_ADMITE" en el R-2026-BORRADOR de AMB y en el de IND'))
def _queda_definido(ctx: Escenario) -> None:
    assert all(c.returncode == 0 for c in ctx.extras["corridas"]), [c.stderr for c in ctx.extras["corridas"]]
    assert _estado_del_trato(ctx) == [("AMB", "DEFINIDO", "NO_SE_ADMITE"), ("IND", "DEFINIDO", "NO_SE_ADMITE")]


@then("NIVEL_ESPERADO, META_LOGRO, CORTE_ROJO y CONVERSION_NIVEL_0_1 de los dos conjuntos no cambian")
def _los_demas_no_cambian(ctx: Escenario) -> None:
    de_los_otros = [f for f in _parametros(ctx) if f[1] != "TRATO_SIN_EVIDENCIA"]
    assert de_los_otros == [f for f in ctx.extras["antes_parametros"] if f[1] != "TRATO_SIN_EVIDENCIA"]
    assert {f[1] for f in de_los_otros} >= {"NIVEL_ESPERADO", "META_LOGRO", "CORTE_ROJO", "CONVERSION_NIVEL_0_1"}


@then(parsers.re(r'la segunda corrida avisa «(?P<aviso>[^»]+)» y abet\.parametro_valor no gana ninguna fila'))
def _segunda_corrida(ctx: Escenario, aviso: str) -> None:
    primera, segunda = ctx.extras["corridas"]
    assert "Conjuntos que cambian: 2." in primera.stdout, primera.stdout
    assert aviso in segunda.stdout, segunda.stdout
    assert len(_parametros(ctx)) == len(ctx.extras["antes_parametros"])


@then("abet.parametro_valor queda igual que antes de la corrida")
def _queda_igual(ctx: Escenario) -> None:
    assert _parametros(ctx) == ctx.extras["antes_parametros"]


# US-297, FR-204. La rama principal pide -v principal=1 y, para escribir, -v esperado con la huella de la corrida en seco. El
# Esquema del escenario solo cubre production sin principal=1, así que estos casos cubren el resto sin tocar el .feature.

def _base_de_production(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    _historial_de_flyway(ctx, (1, 20))
    _marcar(ctx, "production")
    assert _estado_del_trato(ctx) == [("AMB", "PENDIENTE", None), ("IND", "PENDIENTE", None)]
    ctx.extras["antes_parametros"] = _parametros(ctx)


def _huella_en_seco(ctx: Escenario) -> str:
    seco = _psql(ctx, GUION, "principal=1")
    assert seco.returncode == 0, seco.stderr
    huella = re.search(r"^esperado=(\S+)$", seco.stdout, re.MULTILINE)
    assert huella is not None, seco.stdout
    assert _parametros(ctx) == ctx.extras["antes_parametros"], "la corrida en seco escribió"
    return huella[1]


@pytest.mark.parametrize(("esperado", "aviso"), [
    (None, "Falta -v esperado"),
    ("cambian:0,iguales:0,md5:000000000000", "La huella de hoy no coincide con -v esperado"),
], ids=["sin_esperado", "huella_distinta"])
def test_la_rama_principal_no_escribe_sin_la_huella_correcta(ctx: Escenario, esperado: str | None, aviso: str) -> None:
    """US-297, FR-204. Con la marca production, principal=1 y aplicar=1, sin la huella o con otra el guion sale con 3."""
    _base_de_production(ctx)
    variables = ["principal=1", "aplicar=1", *([f"esperado={esperado}"] if esperado else [])]
    corrida = _psql(ctx, GUION, *variables)
    assert corrida.returncode == 3, (corrida.returncode, corrida.stderr)
    assert aviso in corrida.stderr, corrida.stderr
    assert _estado_del_trato(ctx) == [("AMB", "PENDIENTE", None), ("IND", "PENDIENTE", None)]
    assert _parametros(ctx) == ctx.extras["antes_parametros"]


_AMB = "(SELECT carrera_id FROM abet.carrera WHERE codigo = 'AMB')"
_IND = "(SELECT carrera_id FROM abet.carrera WHERE codigo = 'IND')"
_GUARDAS = [
    ("staging", None, "La base debe estar marcada con abet.entorno=preview"),
    (None, None, "La base debe estar marcada con abet.entorno=preview"),
    ("preview", "UPDATE abet.parametro_valor pv SET estado = 'DEFINIDO', valor_texto = 'CUENTA_COMO_NO_LOGRADO'"
                " FROM abet.conjunto_reglas cr WHERE cr.conjunto_reglas_id = pv.conjunto_reglas_id"
                f" AND cr.version = 'R-2026-BORRADOR' AND cr.carrera_id = {_AMB} AND pv.clave = 'TRATO_SIN_EVIDENCIA'",
     "ya está definido con otro valor"),
    ("preview", f"UPDATE abet.conjunto_reglas SET version = 'R-2026-OTRO' WHERE version = 'R-2026-BORRADOR' AND carrera_id = {_AMB}",
     "no existe"),
    ("preview", "UPDATE abet.conjunto_reglas SET estado = 'APROBADO', aprobado_por = 'Comité de prueba',"
                f" aprobado_en = DATE '2026-10-01' WHERE version = 'R-2026-BORRADOR' AND carrera_id = {_IND}",
     "no está en BORRADOR"),
    ("preview", "DELETE FROM abet.parametro_valor pv USING abet.conjunto_reglas cr"
                " WHERE cr.conjunto_reglas_id = pv.conjunto_reglas_id AND cr.version = 'R-2026-BORRADOR'"
                f" AND cr.carrera_id = {_AMB} AND pv.clave = 'TRATO_SIN_EVIDENCIA'",
     "no tiene TRATO_SIN_EVIDENCIA"),
]


@pytest.mark.parametrize(("marca", "cambio", "aviso"), _GUARDAS,
                         ids=["marca_staging", "sin_marca", "trato_con_otro_valor", "conjunto_inexistente",
                              "ind_aprobado", "sin_la_fila_del_trato"])
def test_el_guion_aplicado_se_detiene_en_cada_comprobacion_previa(
    ctx: Escenario, marca: str | None, cambio: str | None, aviso: str
) -> None:
    """US-297. Cada guarda de las comprobaciones previas sale con 3, con su aviso y sin escribir nada, también con aplicar=1."""
    ctx.crear_base("periodo")
    _historial_de_flyway(ctx, (1, 20))
    if marca is not None:
        _marcar(ctx, marca)
    if cambio is not None:
        ctx.api.dueno.execute(cambio)
    antes = _parametros(ctx)
    corrida = _psql(ctx, GUION, "aplicar=1")
    assert corrida.returncode == 3, (corrida.returncode, corrida.stderr)
    assert aviso in corrida.stderr, corrida.stderr
    assert _parametros(ctx) == antes
    assert [f for f in _estado_del_trato(ctx) if f[1] == "DEFINIDO" and f[2] == "NO_SE_ADMITE"] == []


def test_la_rama_principal_escribe_con_la_huella_de_la_corrida_en_seco(ctx: Escenario) -> None:
    """US-297, FR-204. Con la huella de la línea esperado= de la corrida en seco, los dos conjuntos quedan en NO_SE_ADMITE."""
    _base_de_production(ctx)
    huella = _huella_en_seco(ctx)
    assert huella.startswith("cambian:2,iguales:0,md5:"), huella
    corrida = _psql(ctx, GUION, "principal=1", "aplicar=1", f"esperado={huella}")
    assert corrida.returncode == 0, corrida.stderr
    assert _estado_del_trato(ctx) == [("AMB", "DEFINIDO", "NO_SE_ADMITE"), ("IND", "DEFINIDO", "NO_SE_ADMITE")]
    assert [f for f in _parametros(ctx) if f[1] != "TRATO_SIN_EVIDENCIA"] == [
        f for f in ctx.extras["antes_parametros"] if f[1] != "TRATO_SIN_EVIDENCIA"]
