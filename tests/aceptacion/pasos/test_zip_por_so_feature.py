"""Pasos de zip_por_so.feature, el .zip por SO de la ruta 19 (US-313 de la spec 024, FR-236 a FR-242 y FR-251), con pytest-bdd en español.

El .feature manda. Los escenarios de las funciones puras (nombre_del_zip, armar_zip, las constantes de carpeta) corren sin base,
sin clúster y sin API, y no piden la fixture ctx: guardan lo que arman en la fixture `estado`. Los demás piden la ruta 19 con la
base desechable de la copia del escenario, con el curso 999001 de tests/cargas_de_prueba.mundo_999001_024(), con 450010 de
mundo_450010_024() o con la siembra de Química de 2026-1 (variante «quimica_plan»), y leen la respuesta con zipfile y openpyxl. Los
esperados salen del texto de cada paso, que es el del .feature, y no de una función del código bajo prueba. El .zip no se escribe en
el disco y la suite nunca toca localhost:5432.

Un paso que repite uno del conftest o de test_descarga_del_zip_feature.py lo reemplaza solo para este módulo, con el mismo patrón.
"""

from __future__ import annotations

import io
import logging
import re
import sys
import unicodedata
import zipfile
from dataclasses import dataclass
from typing import Any
from urllib.parse import unquote

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import r17
from abet_carga import r17_zip
from app.rutas import resumen_curso

Escenario = Any
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/024-entregables-por-so/aceptacion/zip_por_so.feature"
CORREO = r"[a-z0-9.]+@example\.invalid"
RUTA = "/api/resumen-curso/r17.zip"
NIVELES = (1, 2, 4, 3)
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
UN_CORREO = re.compile(r"[^@\s]+@[^@\s]+")
NOMBRES_INVENTADOS = ("Profesor Inventado",)
# Las filas del bloque I de la hoja «Cursos de Carrera» del R-17 (una por PI, hasta tres) y su columna B.
FILAS_DEL_BLOQUE_I = (17, 18, 19)
LEAME = "LEAME.txt"


@dataclass
class Estado:
    """Lo que un escenario sin base arma en el «Dado» y usa en el «Cuando» y el «Entonces»."""

    codigo: str = "9999"
    nombre: str = ""
    resultado: str = ""
    entradas_dadas: tuple[tuple[str, bytes], ...] = ()
    zip: bytes | None = None
    error: Exception | None = None
    constante: str = ""
    valor: str = ""


@pytest.fixture
def estado() -> Estado:
    return Estado()


@pytest.fixture(autouse=True)
def _registro_de_la_api(caplog: pytest.LogCaptureFixture) -> None:
    """El registro abet.api se captura desde el comienzo, también sus líneas de nivel INFO."""
    caplog.set_level(logging.INFO, logger="abet.api")


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "El .zip del SO trae sus secciones y se llama con el SO")
def test_el_zip_del_so_trae_sus_secciones_y_se_llama_con_el_so() -> None:
    """US-313, FR-236 y FR-237."""


@scenario(FEATURE, "El .zip de cada SO de 450010 trae la 410 y la 412 con los PI de su SO")
def test_el_zip_de_cada_so_de_450010_trae_la_410_y_la_412() -> None:
    """US-313, FR-237."""


@scenario(FEATURE, "La encuesta y el plan de mejora traen un LEAME.txt breve con BOM")
def test_la_encuesta_y_el_plan_de_mejora_traen_un_leame_breve_con_bom() -> None:
    """US-313, FR-240."""


@scenario(FEATURE, "Ninguna carpeta del .zip queda sin un archivo")
def test_ninguna_carpeta_del_zip_queda_sin_un_archivo() -> None:
    """US-313, FR-240."""


@scenario(FEATURE, "Con la lista CARPETAS_CON_AVISO vacía el .zip sale sin esas dos carpetas y el resto igual")
def test_con_la_lista_carpetas_con_aviso_vacia() -> None:
    """US-313, FR-240."""


@scenario(FEATURE, "Un curso de un solo SO tiene la misma forma con so y lleva el SO en el nombre")
def test_un_curso_de_un_solo_so_tiene_la_misma_forma() -> None:
    """US-313, J-194 y J-197."""


@scenario(FEATURE, "Con cargas de dos carreras el .zip del SO no sale y la cabecera dice VARIAS_CARRERAS")
def test_con_cargas_de_dos_carreras_el_zip_del_so_no_sale() -> None:
    """US-313, FR-241 y FR-263."""


@scenario(FEATURE, "Sin ninguna sección en el .zip la respuesta es el 409 de hoy")
def test_sin_ninguna_seccion_en_el_zip_la_respuesta_es_el_409() -> None:
    """US-313, FR-241."""


@scenario(FEATURE, "Un nombre largo se corta sin perder el código ni « (SO N)»")
def test_un_nombre_largo_se_corta_sin_perder_el_codigo_ni_el_so() -> None:
    """US-313, FR-236."""


@scenario(FEATURE, "El corte que cae en un espacio lo quita antes de sumar el SO")
def test_el_corte_que_cae_en_un_espacio_lo_quita() -> None:
    """US-313, FR-236."""


@scenario(FEATURE, "El nombre con so se limpia como el de hoy")
def test_el_nombre_con_so_se_limpia_como_el_de_hoy() -> None:
    """US-313, FR-236."""


@scenario(FEATURE, "Las secciones van primero en orden de número y después el R-18, la rúbrica y los avisos")
def test_las_secciones_van_primero_y_despues_los_avisos() -> None:
    """US-313, FR-238."""


@scenario(FEATURE, "Una ruta repetida rechaza el armado")
def test_una_ruta_repetida_rechaza_el_armado() -> None:
    """US-313, FR-238."""


@scenario(FEATURE, "Los nombres de las carpetas son constantes y pasan por _parte_segura")
def test_los_nombres_de_las_carpetas_son_constantes() -> None:
    """US-313, FR-239."""


@scenario(FEATURE, "Un .zip más grande que el tope responde 413 con un texto que nombra el SO")
def test_un_zip_mas_grande_que_el_tope_responde_413() -> None:
    """US-313, FR-242."""


@scenario(FEATURE, "El tope se mide con la rúbrica y los avisos dentro y no se quitan para caber")
def test_el_tope_se_mide_con_la_rubrica_y_los_avisos_dentro() -> None:
    """US-313, FR-242."""


@scenario(FEATURE, "Ningún nombre ni aviso trae datos de personas")
def test_ningun_nombre_ni_aviso_trae_datos_de_personas() -> None:
    """US-313, FR-251."""


@scenario(FEATURE, "La descarga es de solo lectura y el registro lleva el SO sin datos de personas")
def test_la_descarga_es_de_solo_lectura_y_el_registro_lleva_el_so() -> None:
    """US-313, FR-251."""


@scenario(FEATURE, "Dos descargas del mismo SO traen las mismas entradas en el mismo orden")
def test_dos_descargas_del_mismo_so_traen_las_mismas_entradas() -> None:
    """US-313, SC-152."""


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def _base(ctx: Escenario, variante: str = "varias") -> None:
    if ctx.api is None:
        ctx.crear_base(variante)
        assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"


def _el_zip(ctx: Escenario, respuesta: Any = None) -> zipfile.ZipFile:
    respuesta = respuesta if respuesta is not None else ctx.respuesta
    assert respuesta is not None, "el escenario todavía no pidió nada"
    assert respuesta.status_code == 200, respuesta.text
    return zipfile.ZipFile(io.BytesIO(respuesta.content))


def _zip_de(estado: Estado, ctx: Any = None) -> zipfile.ZipFile:
    """El .zip del escenario: el que armó «se arma el .zip» o el cuerpo de la respuesta de la API."""
    if estado.zip is not None:
        return zipfile.ZipFile(io.BytesIO(estado.zip))
    return _el_zip(ctx)


def _valores(contenido: bytes) -> dict[str, list[list[Any]]]:
    """Los valores de todas las celdas de cada hoja, sin las propiedades del libro, que escriben la hora."""
    libro = load_workbook(io.BytesIO(contenido))
    return {hoja.title: [[celda.value for celda in fila] for fila in hoja.iter_rows()] for hoja in libro.worksheets}


def _citadas(texto: str) -> list[str]:
    """Los textos entre «» de un paso, en el orden en que están escritos."""
    return re.findall(r"«([^»]+)»", texto)


def _nombres_de_personas(ctx: Escenario) -> list[str]:
    """Los nombres de las cuentas de la base desechable más «Profesor Inventado», que ningún aviso ni nombre de entrada debe traer."""
    de_la_base = [fila[0] for fila in ctx.filas("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    return [*NOMBRES_INVENTADOS, *de_la_base]


def _sin_datos_de_personas(ctx: Escenario, texto: str) -> None:
    assert UN_CORREO.search(texto) is None, "trae un correo"
    assert OCHO_CIFRAS.search(texto) is None, "trae un número de ocho cifras"
    for nombre in _nombres_de_personas(ctx):
        assert nombre not in texto, "trae un nombre de persona"


def _espiar_la_transaccion(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    """Un espía que llama a r17.generar() de verdad y anota con qué transacción lo llama la ruta."""
    transaccion: dict[str, str] = {}
    ctx.extras["transaccion"] = transaccion
    generar = r17.generar

    def espia(conexion: Any, carga_id: int, *args: Any, **kwargs: Any) -> Any:
        transaccion["solo_lectura"] = conexion.execute("SHOW transaction_read_only").fetchone()[0]
        transaccion["aislamiento"] = conexion.execute("SHOW transaction_isolation").fetchone()[0]
        return generar(conexion, carga_id, *args, **kwargs)

    monkeypatch.setattr(r17, "generar", espia)


def _filas_que_escribiria(ctx: Escenario) -> int:
    """Filas de las tablas que una descarga no debe cambiar: cargas, mediciones, declaraciones del R-17 y del análisis del curso."""
    return int(ctx.uno(
        "SELECT (SELECT count(*) FROM abet.carga) + (SELECT count(*) FROM abet.medicion)"
        " + (SELECT count(*) FROM abet.mejora_declaracion) + (SELECT count(*) FROM abet.r18_declaracion)"
        " + (SELECT count(*) FROM abet.r18_declaracion_pi) + (SELECT count(*) FROM abet.r18_borrador)"))


def _pedir(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, estado: Estado, correo: str, ruta: str) -> Any:
    _espiar_la_transaccion(ctx, monkeypatch)
    cliente = ctx.sesion(correo)
    ctx.extras["conteos_antes"] = (ctx.conteos(), _filas_que_escribiria(ctx))  # después de iniciar la sesión, que sí escribe
    ctx.respuesta = cliente.get(ruta)
    if ctx.respuesta.status_code == 200:
        estado.zip = ctx.respuesta.content
    return ctx.respuesta


def _plan_de_industrial_con_solo_el_so_5(ctx: Escenario) -> None:
    """Industrial mide 450010 solo en el SO 5 (PI 5.1) en 2026-2, además del plan de Ambiental con los SO 2 y 5.

    Una carga solo pierde un SO cuando el plan de su carrera no lo trae, porque abet.v_r17_por_pi sale del plan de medición de la
    carrera de la carga. Con la carrera de la 412 en Industrial, el SO 2 del curso (unión entre carreras) no está en su carga.
    """
    d = ctx.api.dueno
    asignatura = int(ctx.uno("SELECT asignatura_id FROM abet.asignatura WHERE codigo = '450010'"))
    d.execute("INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
              " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
              " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' ON CONFLICT DO NOTHING")
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, %s, 5 FROM abet.catalogo_version cv WHERE cv.codigo = 'IND-2026'"
              " ON CONFLICT DO NOTHING", (asignatura,))
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, %s, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s USING (catalogo_version_id) WHERE cv.codigo = 'IND-2026' AND s.numero = 5"
              " ON CONFLICT DO NOTHING", (asignatura,))
    d.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
              " SELECT pe.periodo_id, %s, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
              " FROM abet.periodo pe, abet.catalogo_version cv JOIN abet.pi p USING (catalogo_version_id)"
              " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' AND p.codigo = '5.1' ON CONFLICT DO NOTHING", (asignatura,))


def _mundo_de_450010(ctx: Escenario, *, declarar: bool = True, solo_5_1: tuple[str, ...] = ()) -> None:
    """La 410 y la 412 de 450010 en 2026-2 con su carga PUBLICADA y, por omisión, su R-17 declarado, y coord.450010 con su curso.

    solo_5_1 son las secciones cuya carga mide solo el PI 5.1: su carga es de Industrial, que mide 450010 solo en el SO 5.
    """
    _base(ctx)
    mundo: dict[str, Any] = {"seccion": {}, "carga": {}, "r17": {}, "usuario": {}, "siguiente_estudiante": 99000001}
    if solo_5_1:
        _plan_de_industrial_con_solo_el_so_5(ctx)
    for numero in ("410", "412"):
        cifras = C.CIFRAS_450010_024[numero]
        carrera = "AMB"
        if numero in solo_5_1:
            cifras, carrera = {"5.1": cifras["5.1"]}, "IND"
        rotulo = int(numero)
        C.publicar_seccion_022(ctx.api.dueno, mundo, "450010", numero, rotulo, rotulo + 1000 if declarar else None, cifras,
                               conjunto=C.BORRADOR, carrera=carrera, correo_docente=C.DOCENTE_VARIAS,
                               textos={pi: t for pi, t in C.TEXTOS_410_024.items() if pi in cifras} if numero == "410" else None)
    C.cuenta_coordinador(ctx.api.dueno, C.COORD_450010, asignatura="450010")
    ctx.extras["mundo_450010"] = mundo
    assert ctx.cuenta("carga", "estado = 'PUBLICADA'") == 2


def _publicar_de_quimica(ctx: Escenario, numero: str, *, declarada: bool) -> int:
    _base(ctx, "quimica_plan")
    carga = ctx.publicar_seccion_de_quimica(numero, NIVELES)
    if declarada:
        C.declarar(ctx.api.dueno, carga)
    return carga


def _entradas_de_r17(nombres: list[str]) -> list[str]:
    """Las entradas cuya carpeta es solo un número de sección."""
    return [n for n in nombres if re.fullmatch(r"[0-9]+/[^/]+", n)]


def _nombre_en_filename_estrella(ctx: Escenario) -> str:
    cabecera = ctx.respuesta.headers["content-disposition"]
    coincidencia = re.fullmatch(r'attachment; filename="[^"]+"; filename\*=UTF-8\'\'(?P<n>[A-Za-z0-9%._-]+)', cabecera)
    assert coincidencia is not None, cabecera
    return unquote(coincidencia["n"], errors="strict")


# ---------------------------------------------------------------------------------------------------------------------
# Dado, con base
# ---------------------------------------------------------------------------------------------------------------------

@given("que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2")
def _999001_mide_cuatro_pi(ctx: Escenario) -> None:
    _base(ctx)
    ctx.extras["mundo_999001"] = C.mundo_999001_024(ctx.api.dueno)
    carga = ctx.extras["mundo_999001"]["carga"][501]
    pis = ctx.filas("SELECT DISTINCT p.codigo FROM abet.medicion m JOIN abet.pi p USING (pi_id) WHERE m.carga_id = %s ORDER BY 1",
                    carga)
    assert [fila[0] for fila in pis] == ["4.1", "4.2", "5.1", "5.2"]


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2")
def _tres_secciones_con_r17(ctx: Escenario) -> None:
    mundo = ctx.extras["mundo_999001"]
    for numero, carga in ((901, 501), (902, 502), (903, 503)):
        assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", mundo["carga"][carga]) == "PUBLICADA"
        assert ctx.cuenta("mejora_declaracion", "carga_id = %s", mundo["carga"][carga]) == 1, numero
    assert ctx.cuenta("r18_declaracion") == 0, "el análisis del curso debe estar sin declarar"


@given("la 410 y la 412 de 450010 en 2026-2 con su R-17 listo")
def _410_y_412_listas(ctx: Escenario) -> None:
    _mundo_de_450010(ctx)


@given("la 410 de 450010 en 2026-2 con su R-17 listo y la 412 con su R-17 listo y una carga que mide solo el PI 5.1")
def _410_lista_y_412_solo_5_1(ctx: Escenario) -> None:
    _mundo_de_450010(ctx, solo_5_1=("412",))
    pis = ctx.filas("SELECT DISTINCT p.codigo FROM abet.medicion m JOIN abet.pi p USING (pi_id) WHERE m.carga_id = %s ORDER BY 1",
                    ctx.extras["mundo_450010"]["carga"][412])
    assert [fila[0] for fila in pis] == ["5.1"]


@given("la 410 y la 412 de 450010 con carga PUBLICADA y sin declaración vigente")
def _410_y_412_sin_declaracion(ctx: Escenario) -> None:
    _mundo_de_450010(ctx, declarar=False)
    assert ctx.cuenta("mejora_declaracion") == 0


@given("la 410 y la 412 de 450010 con su R-17 listo y cargas que miden solo el PI 5.1")
def _410_y_412_solo_5_1(ctx: Escenario) -> None:
    _mundo_de_450010(ctx, solo_5_1=("410", "412"))
    pis = ctx.filas("SELECT DISTINCT p.codigo FROM abet.medicion m JOIN abet.pi p USING (pi_id) ORDER BY 1")
    assert [fila[0] for fila in pis] == ["5.1"]


@given("una base desechable con la siembra de Química de 2026-1")
def _base_de_quimica(ctx: Escenario) -> None:
    _base(ctx, "quimica_plan")
    assert [fila[0] for fila in ctx.filas(
        "SELECT s.numero FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe"
        " ON pe.periodo_id = s.periodo_id WHERE a.codigo = '5643' AND pe.codigo = '2026-1' ORDER BY s.numero")] == [
        "701", "702", "703", "704"]
    assert ctx.cuenta("carga") == 0, "la siembra de Química no trae cargas"


@given("la 701 y la 702 de 5643 en 2026-1 con su R-17 listo")
def _701_y_702_listas(ctx: Escenario) -> None:
    _publicar_de_quimica(ctx, "701", declarada=True)
    _publicar_de_quimica(ctx, "702", declarada=True)


@given(parsers.re(r'que "(?P<correo>[^"]+)" declaró el análisis de (?P<asignatura>[0-9]+) en (?P<periodo>[0-9]{4}-[0-9])'))
def _declaro_el_analisis(ctx: Escenario, correo: str, asignatura: str, periodo: str) -> None:
    """La precondición de la enmienda del 2026-12-15 (FR-263): el análisis del curso vigente con la foto de hoy."""
    C.declarar_curso(ctx.api.dueno, periodo, asignatura, correo)
    assert ctx.cuenta("r18_declaracion") == 1


@given("las secciones 701 a 704 de 5643 en 2026-1 con su R-17 listo")
def _701_a_704_listas(ctx: Escenario) -> None:
    for numero in ("701", "702", "703", "704"):
        _publicar_de_quimica(ctx, numero, declarada=True)


@given("la lista CARPETAS_CON_AVISO vacía en la prueba")
def _lista_vacia(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r17_zip, "CARPETAS_CON_AVISO", ())
    assert r17_zip.avisos() == []


@given("el tope del .zip de 999001 bajado en la prueba, de modo que el .zip entero supera 4 000 000 bytes")
def _tope_bajado(monkeypatch: pytest.MonkeyPatch) -> None:
    # El tope de la spec es de 4 000 000 bytes. La prueba lo baja a menos de lo que pesa un solo libro, en lugar de armar 130
    # secciones, y comprueba que la constante real sigue siendo la de FR-242.
    assert resumen_curso.TOPE_DEL_ZIP == 4_000_000
    monkeypatch.setattr(resumen_curso, "TOPE_DEL_ZIP", 1000)


@given("el tope del .zip de 999001 bajado a la suma de los bytes de los tres R-17 del SO 4, de modo que solo los R-17 caben")
def _tope_a_los_tres_r17(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    """Pide el .zip completo del SO 4, toma sus tres R-17 y fija el tope en lo que pesa un .zip con solo ellos."""
    assert resumen_curso.TOPE_DEL_ZIP == 4_000_000
    completo = ctx.sesion(C.COORD_CURSO_022).get(RUTA, params={"periodo": "2026-2", "asignatura": "999001", "so": 4})
    assert completo.status_code == 200, completo.text
    zf = _el_zip(ctx, completo)
    r17s = [(n, zf.read(n)) for n in zf.namelist() if re.fullmatch(r"90[123]/[^/]+", n)]
    assert len(r17s) == 3
    solo_r17 = len(r17_zip.armar_zip(r17s))
    assert solo_r17 < len(completo.content), "con la rúbrica y los avisos el .zip debe pesar más que con solo los R-17"
    monkeypatch.setattr(resumen_curso, "TOPE_DEL_ZIP", solo_r17)


# ---------------------------------------------------------------------------------------------------------------------
# Cuando, con base
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(rf"(?P<correo>{CORREO}) pide GET (?P<ruta>/api/resumen-curso/r17\.zip\S*?)"))
def _pide_la_ruta_19(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, estado: Estado, correo: str, ruta: str) -> None:
    ctx.extras["con_sesion"] = correo
    _pedir(ctx, monkeypatch, estado, correo, ruta)


@when(parsers.re(rf"(?P<correo>{CORREO}) pide el \.zip del SO (?P<so>[0-9]+) de (?P<asignatura>[0-9]+) en "
                 r"(?P<periodo>[0-9]{4}-[0-9]) dos veces"))
def _pide_dos_veces(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, estado: Estado, correo: str, so: str, asignatura: str,
                    periodo: str) -> None:
    ruta = f"{RUTA}?periodo={periodo}&asignatura={asignatura}&so={so}"
    ctx.extras["descargas"] = [_pedir(ctx, monkeypatch, estado, correo, ruta) for _ in range(2)]


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, la respuesta
# ---------------------------------------------------------------------------------------------------------------------

@then("la respuesta es 200 con el tipo application/zip")
def _200_zip(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"] == "application/zip"
    assert zipfile.is_zipfile(io.BytesIO(ctx.respuesta.content))


@then(parsers.re(r"la cabecera Content-Disposition trae attachment, filename (?P<respaldo>\S+) y filename\* con «(?P<nombre>[^»]+)» en UTF-8"))
def _content_disposition(ctx: Escenario, respaldo: str, nombre: str) -> None:
    assert respaldo.isascii(), "el respaldo del .zip es solo ASCII"
    cabecera = ctx.respuesta.headers["content-disposition"]
    assert cabecera.startswith(f'attachment; filename="{respaldo}"; filename*=UTF-8\'\''), cabecera
    assert _nombre_en_filename_estrella(ctx) == nombre
    assert cabecera.isascii()


@then("las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff")
def _cabeceras(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store"
    assert ctx.respuesta.headers["x-content-type-options"] == "nosniff"


@then("el nombre del .zip está en NFC")
def _nombre_del_zip_en_nfc(ctx: Escenario) -> None:
    assert unicodedata.is_normalized("NFC", _nombre_en_filename_estrella(ctx))


@then(parsers.re(r"la respuesta es (?P<codigo>[0-9]{3}) con «(?P<detalle>[^»]+)»"))
def _codigo_y_detalle(ctx: Escenario, codigo: str, detalle: str) -> None:
    assert ctx.respuesta.status_code == int(codigo), ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": detalle}
    assert ctx.respuesta.headers["cache-control"] == "no-store"


@then(parsers.re(r"la cabecera X-ABET-R18 es (?P<codigo>[A-Z_]+)"))
def _cabecera_r18(ctx: Escenario, codigo: str) -> None:
    assert ctx.respuesta.headers["x-abet-r18"] == codigo


@then("el registro abet.api no trae ninguna línea con evento=descarga_r17")
def _sin_linea_en_el_registro(caplog: pytest.LogCaptureFixture) -> None:
    assert not [r for r in caplog.records if r.name == "abet.api" and "evento=descarga_r17" in r.getMessage()], caplog.text


@then("la respuesta no trae cuerpo .zip")
def _sin_zip(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["content-type"].startswith("application/json")
    assert not zipfile.is_zipfile(io.BytesIO(ctx.respuesta.content))
    assert "content-disposition" not in ctx.respuesta.headers


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, las entradas
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"las entradas del \.zip son, en este orden, (?P<lista>«.+»)"))
def _entradas_en_este_orden(ctx: Escenario, estado: Estado, lista: str) -> None:
    esperadas = _citadas(lista)
    assert len(esperadas) >= 2
    assert _zip_de(estado, ctx).namelist() == esperadas


@then(parsers.re(r"las entradas de R-17 del \.zip son (?P<lista>«.+»)(?:, en ese orden)?"))
def _entradas_de_r17_son(ctx: Escenario, estado: Estado, lista: str) -> None:
    esperadas = _citadas(lista)
    nombres = _zip_de(estado, ctx).namelist()
    assert _entradas_de_r17(nombres) == esperadas, nombres


@then("ninguna entrada del .zip termina en «/»")
def _ninguna_termina_en_barra(estado: Estado, ctx: Escenario) -> None:
    zf = _zip_de(estado, ctx)
    assert zf.namelist() and not any(n.endswith("/") for n in zf.namelist())


@then("el .zip no trae entradas de directorio")
def _sin_entradas_de_directorio(estado: Estado, request: pytest.FixtureRequest) -> None:
    if estado.zip is not None:
        zf = zipfile.ZipFile(io.BytesIO(estado.zip))
    else:
        zf = _el_zip(request.getfixturevalue("ctx"))
    assert zf.namelist() and not any(i.is_dir() or i.filename.endswith("/") for i in zf.infolist())


@then(parsers.re(r"cada R-17 del \.zip trae en B15 «(?P<b15>[^»]+)» y en la columna B del bloque I solo los PI (?P<pis>[0-9. y]+)"))
def _cada_r17_trae_los_pi_del_so(ctx: Escenario, estado: Estado, b15: str, pis: str) -> None:
    zf = _zip_de(estado, ctx)
    nombres = _entradas_de_r17(zf.namelist())
    assert len(nombres) >= 2, nombres
    esperados = re.findall(r"[0-9]+\.[0-9]+", pis)
    for nombre in nombres:
        hoja = _valores(zf.read(nombre))["Cursos de Carrera"]
        assert hoja[14][1] == b15, (nombre, hoja[14][1])
        de_la_columna_b = [hoja[fila - 1][1] for fila in FILAS_DEL_BLOQUE_I if hoja[fila - 1][1] not in (None, "")]
        assert de_la_columna_b == esperados, (nombre, de_la_columna_b)


@then(parsers.re(r"la entrada «(?P<ruta>[^»]+)» dice «(?P<texto>[^»]+)»"))
def _la_entrada_dice(estado: Estado, ctx: Escenario, ruta: str, texto: str) -> None:
    assert _zip_de(estado, ctx).read(ruta).decode("utf-8-sig") == texto


@then(parsers.re(r"la entrada «(?P<ruta>[^»]+)» empieza con los bytes EF BB BF y se decodifica como UTF-8"))
def _la_entrada_con_bom(estado: Estado, ctx: Escenario, ruta: str) -> None:
    contenido = _zip_de(estado, ctx).read(ruta)
    assert contenido[:3] == bytes([0xEF, 0xBB, 0xBF])
    assert contenido.count(bytes([0xEF, 0xBB, 0xBF])) == 1
    contenido.decode("utf-8")  # no lanza


@then(parsers.re(r"la entrada «(?P<ruta>[^»]+)» no trae un correo, un número de ocho cifras ni un nombre de persona"))
def _la_entrada_sin_personas(estado: Estado, ctx: Escenario, ruta: str) -> None:
    _sin_datos_de_personas(ctx, _zip_de(estado, ctx).read(ruta).decode("utf-8-sig"))


@then(parsers.re(r"la entrada «(?P<ruta>[^»]+)» no trae en ninguna celda un correo, un número de ocho cifras ni «Profesor Inventado»"))
def _la_rubrica_sin_personas(estado: Estado, ctx: Escenario, ruta: str) -> None:
    celdas = [str(valor) for hoja in _valores(_zip_de(estado, ctx).read(ruta)).values() for fila in hoja for valor in fila
              if valor is not None]
    assert celdas, "el libro no trae celdas, la comprobación no diría nada"
    for celda in celdas:
        _sin_datos_de_personas(ctx, celda)


@then("cada carpeta que nombran las entradas del .zip, cada prefijo de ruta antes de una «/», contiene al menos un archivo")
def _cada_carpeta_con_un_archivo(estado: Estado, ctx: Escenario) -> None:
    nombres = _zip_de(estado, ctx).namelist()
    carpetas = {n.partition("/")[0] for n in nombres if "/" in n}
    assert carpetas
    for carpeta in carpetas:
        archivos = [n.partition("/")[2] for n in nombres if n.partition("/")[0] == carpeta]
        assert any(a and "/" not in a for a in archivos), carpeta
    # Ninguna entrada es una carpeta suelta, sin archivo.
    assert all("/" in n and n.partition("/")[2] for n in nombres), nombres


@then(parsers.re(r"las carpetas del \.zip son (?P<lista>«.+»)"))
def _las_carpetas_son(estado: Estado, ctx: Escenario, lista: str) -> None:
    vistas: list[str] = []
    for nombre in _zip_de(estado, ctx).namelist():
        carpeta = nombre.partition("/")[0]
        if carpeta not in vistas:
            vistas.append(carpeta)
    assert vistas == _citadas(lista)


@then(parsers.re(r"el \.zip trae la entrada «(?P<ruta>[^»]+)»"))
def _con_la_entrada(estado: Estado, ctx: Escenario, ruta: str) -> None:
    nombres = _zip_de(estado, ctx).namelist()
    assert ruta in nombres, nombres


@then(parsers.re(r"el \.zip no trae la carpeta «(?P<carpeta>[^»]+)»"))
def _sin_la_carpeta(estado: Estado, ctx: Escenario, carpeta: str) -> None:
    nombres = _zip_de(estado, ctx).namelist()
    assert nombres and not any(n.startswith(f"{carpeta}/") for n in nombres), nombres


@then("las dos traen las mismas entradas en el mismo orden")
def _mismas_entradas(ctx: Escenario) -> None:
    primera, segunda = (_el_zip(ctx, descarga).namelist() for descarga in ctx.extras["descargas"])
    assert primera == segunda and len(primera) > 3, (primera, segunda)


@then("la prueba no compara los bytes, porque openpyxl escribe la hora en cada libro")
def _sin_comparar_bytes(ctx: Escenario) -> None:
    # La propiedad «creado» de cada libro es la hora de su armado. Se comparan los nombres y, de paso, las celdas de cada libro.
    primera, segunda = (_el_zip(ctx, descarga) for descarga in ctx.extras["descargas"])
    for nombre in primera.namelist():
        if nombre.endswith(".xlsx"):
            assert _valores(primera.read(nombre)) == _valores(segunda.read(nombre)), nombre


@then("ningún nombre de entrada ni el nombre del .zip traen un correo, «Profesor Inventado» ni un número de ocho cifras")
def _entradas_sin_datos_de_personas(ctx: Escenario) -> None:
    entradas = _el_zip(ctx).namelist()
    assert entradas, "el .zip no trae entradas, la prueba no revisaría nada"
    cabecera = ctx.respuesta.headers["content-disposition"]
    for texto in [*entradas, _nombre_en_filename_estrella(ctx), cabecera]:
        assert "@" not in texto and "Profesor Inventado" not in texto and not OCHO_CIFRAS.search(texto), texto


@then("cada LEAME.txt del .zip no trae un correo, un número de ocho cifras ni un nombre de la lista inventada")
def _cada_leame_sin_personas(estado: Estado, ctx: Escenario) -> None:
    zf = _zip_de(estado, ctx)
    leames = [n for n in zf.namelist() if n.endswith(f"/{LEAME}")]
    assert len(leames) == 2, leames
    for nombre in leames:
        _sin_datos_de_personas(ctx, zf.read(nombre).decode("utf-8-sig"))


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, la transacción y el registro
# ---------------------------------------------------------------------------------------------------------------------

@then("la transacción de la ruta es READ ONLY con REPEATABLE READ y la base no gana ninguna fila")
def _solo_lectura(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.extras["transaccion"] == {"solo_lectura": "on", "aislamiento": "repeatable read"}
    assert (ctx.conteos(), _filas_que_escribiria(ctx)) == ctx.extras["conteos_antes"], "la descarga escribió en la base"


@then(parsers.re(r"el registro abet\.api trae una línea con evento=descarga_r17, periodo (?P<periodo>[0-9]{4}-[0-9]), "
                 r"asignatura (?P<asignatura>[0-9]+), so (?P<so>[0-9]+), incluidas (?P<incluidas>.+?) y omitidas (?P<omitidas>.+)"))
def _linea_del_registro(ctx: Escenario, caplog: pytest.LogCaptureFixture, periodo: str, asignatura: str, so: str, incluidas: str,
                        omitidas: str) -> None:
    lineas = [r.getMessage() for r in caplog.records if r.name == "abet.api" and "evento=descarga_r17" in r.getMessage()]
    assert len(lineas) == 1, caplog.text
    ctx.extras["linea"] = lineas[0]
    en_la_linea = ",".join(re.findall(r"[0-9]+", incluidas)) or "-"
    de_las_omitidas = "-" if omitidas.strip() == "ninguna" else ",".join(re.findall(r"[0-9]+", omitidas))
    for esperado in (f"periodo={periodo}", f"asignatura={asignatura}", f"so={so}", f"incluidas={en_la_linea}",
                     f"omitidas={de_las_omitidas}"):
        assert re.search(rf"(?:^| ){re.escape(esperado)}(?: |$)", lineas[0]), (esperado, lineas[0])
    assert re.search(r" usuario_id=[0-9]+(?: |$)", lineas[0]), lineas[0]


@then("esa línea no trae correos, nombres de personas ni números de ocho cifras")
def _linea_sin_datos_de_personas(ctx: Escenario) -> None:
    linea = ctx.extras["linea"].replace("usuario_id", "")
    assert UN_CORREO.search(linea) is None and not OCHO_CIFRAS.search(linea)
    for nombre in (*_nombres_de_personas(ctx), "Profesor", "Inventado"):
        assert nombre not in linea, linea


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios sin base: el nombre y el armado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r"la asignatura (?P<codigo>[0-9]+) con un nombre inventado de (?P<letras>[0-9]+) letras «(?P<letra>[^»])»"))
def _nombre_largo(estado: Estado, codigo: str, letras: str, letra: str) -> None:
    estado.codigo, estado.nombre = codigo, letra * int(letras)
    assert len(estado.nombre) == int(letras)


@given(parsers.re(r"la asignatura (?P<codigo>[0-9]+) con un nombre inventado de (?P<xs>[0-9]+) letras «X», un espacio y "
                  r"(?P<ys>[0-9]+) letras «Y»"))
def _nombre_con_espacio(estado: Estado, codigo: str, xs: str, ys: str) -> None:
    estado.codigo, estado.nombre = codigo, "X" * int(xs) + " " + "Y" * int(ys)


@given(parsers.re(r"la asignatura (?P<codigo>[0-9]+) «(?P<nombre>[^»]*)»"))
def _asignatura(estado: Estado, codigo: str, nombre: str) -> None:
    estado.codigo, estado.nombre = codigo, nombre


@when(parsers.re(r"se arma el nombre del \.zip con so (?P<so>[0-9]+)"))
def _arma_el_nombre(estado: Estado, so: str) -> None:
    estado.resultado = r17_zip.nombre_del_zip(estado.codigo, estado.nombre, int(so))


@then(parsers.re(r"el nombre tiene (?P<largo>[0-9]+) caracteres antes de «\.zip» y empieza con «(?P<inicio>[^»]+)»"))
def _nombre_con_largo(estado: Estado, largo: str, inicio: str) -> None:
    base = estado.resultado.removesuffix(".zip")
    assert estado.resultado.endswith(".zip") and len(base) == int(largo), len(base)
    assert base.startswith(inicio)


@then(parsers.re(r"el nombre termina en «(?P<fin>[^»]+)» antes de «\.zip»"))
def _nombre_termina_en(estado: Estado, fin: str) -> None:
    assert estado.resultado.removesuffix(".zip").endswith(fin), estado.resultado


@then("el corte se hace después de pasar a mayúsculas")
def _corte_despues_de_mayusculas(estado: Estado) -> None:
    # 150 «ß» dan 300 «S» al pasar a mayúsculas, y el corte deja solo «S» entre «9999 » y « (SO N)», hasta llegar a 100. Si el corte
    # fuera antes de pasar a mayúsculas, quedarían «ß» que dan el doble de «S», y el nombre pasaría de 100 caracteres.
    base = estado.resultado.removesuffix(".zip")
    sufijo = re.search(r" \(SO [0-9]+\)$", base)
    assert sufijo is not None and len(base) == 100
    assert set(base[len("9999 "):sufijo.start()]) == {"S"}


@then("el nombre no trae un punto ni un espacio antes de « (SO 4)»")
def _sin_punto_ni_espacio_antes_del_so(estado: Estado) -> None:
    antes = estado.resultado.removesuffix(".zip").removesuffix(" (SO 4)")
    assert antes and not antes.endswith((".", " "))


@then(parsers.re(r"el nombre es «(?P<nombre>[^»]+)»"))
def _el_nombre_es(estado: Estado, nombre: str) -> None:
    assert estado.resultado == nombre, estado.resultado


@then("el nombre no trae «/» ni «\\», no empieza con «.» y no tiene un punto ni un espacio antes de «.zip»")
def _nombre_seguro(estado: Estado) -> None:
    nombre = estado.resultado
    assert "/" not in nombre and "\\" not in nombre and not nombre.startswith(".")
    assert nombre.endswith(".zip") and not nombre.removesuffix(".zip").endswith((".", " "))


@given(parsers.re(r"los R-17 de las secciones (?P<lista>[0-9, y]+) de (?P<codigo>[0-9]+) en (?P<periodo>[0-9]{4}-[0-9]) con so "
                  r"(?P<so>[0-9]+), el R-18, la rúbrica y los dos avisos"))
def _entradas_de_las_secciones(estado: Estado, lista: str, codigo: str, periodo: str, so: str) -> None:
    secciones = re.findall(r"[0-9]+", lista)
    assert secciones == ["1001", "9", "701"]  # llegan desordenadas, para que el orden lo ponga armar_zip()
    pares = [(f"{n}/R017_{codigo}_{n}_{periodo}_SO{so}.xlsx", b"r17 " + n.encode()) for n in secciones]
    pares.append((f"{r17_zip.CARPETA_R18}/R018_{codigo}_{periodo}_SO{so}.xlsx", b"r18"))
    pares.append((f"{r17_zip.CARPETA_RUBRICAS}/RUBRICA_{codigo}_{periodo}_SO{so}.xlsx", b"rubrica"))
    pares.extend(reversed(r17_zip.avisos()))
    estado.entradas_dadas = tuple(pares)


@given(parsers.re(r"dos entradas con la ruta «(?P<ruta>[^»]+)»"))
def _dos_entradas_con_la_misma_ruta(estado: Estado, ruta: str) -> None:
    estado.entradas_dadas = ((ruta, b"primera"), (ruta, b"segunda"))


@when("se arma el .zip")
def _arma_el_zip(estado: Estado) -> None:
    try:
        estado.zip = r17_zip.armar_zip(list(estado.entradas_dadas))
    except ValueError as error:
        estado.error = error
        estado.zip = None


@then(parsers.re(r"las entradas son (?P<lista>«.+»), en ese orden"))
def _entradas_son_en_ese_orden(estado: Estado, lista: str) -> None:
    esperadas = _citadas(lista)
    assert estado.error is None and estado.zip is not None
    with zipfile.ZipFile(io.BytesIO(estado.zip)) as zf:
        assert zf.namelist() == esperadas
        assert zf.testzip() is None


@then("el armado falla con un ValueError y no entrega ningún .zip")
def _el_armado_falla(estado: Estado) -> None:
    assert isinstance(estado.error, ValueError) and "repetida" in str(estado.error)
    assert estado.zip is None


@given(parsers.re(r"la constante (?P<constante>CARPETA_[A-Z0-9]+) de abet_carga/r17_zip\.py"))
def _la_constante(estado: Estado, constante: str) -> None:
    estado.constante = constante
    assert hasattr(r17_zip, constante), constante


@when("se pasa su valor por _parte_segura")
def _pasa_por_parte_segura(estado: Estado) -> None:
    try:
        estado.valor = r17_zip._parte_segura("carpeta", getattr(r17_zip, estado.constante))
    except ValueError as error:
        estado.error = error


@then(parsers.re(r"el valor es «(?P<carpeta>[^»]+)» y _parte_segura no lo rechaza"))
def _el_valor_es(estado: Estado, carpeta: str) -> None:
    assert estado.error is None
    assert estado.valor == carpeta == getattr(r17_zip, estado.constante)
    assert unicodedata.is_normalized("NFC", estado.valor)
