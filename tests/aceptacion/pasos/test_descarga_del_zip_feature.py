"""Pasos de descarga_del_zip.feature, la ruta 19 GET /api/resumen-curso/r17.zip (US-109 de la spec 012, T023).

El .feature manda. Los Antecedentes arman la siembra de Química en 2026-1 con el plan de 5643 (variante «quimica_plan» de
conftest.py), y cada sección nace en su paso Dado con las cargas de publicar_seccion_de_quimica() y, si lleva su R-17
listo, con la declaración vigente de tests/cargas_de_prueba.declarar(). Cada «Entonces» se comprueba con la respuesta de
la API, con las entradas que lee zipfile del cuerpo y con la base desechable del escenario, sin dobles del sistema bajo
prueba, en el clúster desechable de tests/cluster_desechable.py y nunca en localhost:5432. El .zip no se escribe en el
disco.

Los espías de la ruta (permisos.secciones_visibles, avance.etapas y r17.generar) llaman a la función real y solo anotan
que la ruta la usó y con qué transacción. «La ruta no abrió ninguna consulta a la base» se comprueba con ellos, porque el
guardián de la coordinación sí lee el rol de la cuenta antes de responder 403 o 422, y lo que ningún 401, 403 ni 422 debe
leer son las secciones, las etapas ni las cargas. El escenario del 500 simula la falla con un error real de PostgreSQL
(una división por cero) dentro de la transacción de la ruta, y no con una excepción de Python.

Este archivo trae también los dos escenarios de carpetas_del_zip.feature (US-110) que piden la ruta 19 con la base. Los
demás de ese archivo corren sin base en test_carpetas_del_zip_feature.py.
"""

from __future__ import annotations

import io
import logging
import re
import sys
import zipfile
from typing import Any
from urllib.parse import unquote

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import avance, r17
from app import permisos
from app.configuracion import ERROR_INTERNO
from app.rutas import resumen_curso

Escenario = Any
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/012-zip-r17-coordinacion/aceptacion/descarga_del_zip.feature"
FEATURE_DE_CARPETAS = "specs/012-zip-r17-coordinacion/aceptacion/carpetas_del_zip.feature"
COORDINACION = "coordinador.quimica@example.invalid"
CORREO = r"[a-z0-9.]+@example\.invalid"
PERIODO = "2026-1"
RUTA = "/api/resumen-curso/r17.zip"
NIVELES = (1, 2, 4, 3)
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
SECCION_DE_LA_ENTRADA = re.compile(r"^(?P<numero>[0-9]+)/[^/]+\.xlsx$")


@scenario(FEATURE, "El .zip trae un R-17 por cada sección con su R-17 listo")
def test_el_zip_trae_un_r17_por_cada_seccion_con_su_r17_listo() -> None:
    """US-109, T023."""


@scenario(FEATURE, "Cada entrada es el mismo R-17 que entrega la ruta 7")
def test_cada_entrada_es_el_mismo_r17_que_entrega_la_ruta_7() -> None:
    """US-109, T023."""


@scenario(FEATURE, "Una sección sin R-17 listo se omite sin fallar el .zip")
def test_una_seccion_sin_r17_listo_se_omite_sin_fallar_el_zip() -> None:
    """US-109, T023."""


@scenario(FEATURE, "Sin ninguna sección en el .zip la respuesta es el mismo 409")
def test_sin_ninguna_seccion_en_el_zip_la_respuesta_es_el_mismo_409() -> None:
    """US-109, T023, FR-003."""


@scenario(FEATURE, "Una coordinación sin alcance sobre el curso no recibe sus R-17 listos")
def test_una_coordinacion_sin_alcance_sobre_el_curso_no_recibe_sus_r17_listos() -> None:
    """US-109, T023, FR-002, FR-003 y FR-008."""


@scenario(FEATURE, "Sin periodo la ruta usa el periodo vigente")
def test_sin_periodo_la_ruta_usa_el_periodo_vigente() -> None:
    """US-109, T023."""


@scenario(FEATURE, "La ruta responde 401, 403 y 422 antes de leer la base")
def test_la_ruta_responde_401_403_y_422_antes_de_leer_la_base() -> None:
    """US-109, T023, FR-001."""


@scenario(FEATURE, "Un .zip más grande que el tope responde 413")
def test_un_zip_mas_grande_que_el_tope_responde_413() -> None:
    """US-109, T023, FR-006."""


@scenario(FEATURE, "La descarga es de solo lectura y deja una línea en el registro sin datos de personas")
def test_la_descarga_es_de_solo_lectura_y_deja_una_linea_en_el_registro() -> None:
    """US-109, T023, FR-002 y FR-007."""


@scenario(FEATURE, "Un error de la base aborta toda la descarga")
def test_un_error_de_la_base_aborta_toda_la_descarga() -> None:
    """US-109, T023, FR-002."""


@scenario(FEATURE_DE_CARPETAS, "Dos descargas traen los mismos nombres en el mismo orden")
def test_dos_descargas_traen_los_mismos_nombres_en_el_mismo_orden() -> None:
    """US-110, T023."""


@scenario(FEATURE_DE_CARPETAS, "Un R-17 definitivo lleva el nombre sin sufijo")
def test_un_r17_definitivo_lleva_el_nombre_sin_sufijo() -> None:
    """US-110, T022, BR-R17-15."""


@scenario(FEATURE_DE_CARPETAS, "Ninguna carpeta ni archivo trae datos de personas")
def test_ninguna_carpeta_ni_archivo_trae_datos_de_personas() -> None:
    """US-110, T023, FR-008."""


@pytest.fixture(autouse=True)
def _registro_de_la_api(caplog: pytest.LogCaptureFixture) -> None:
    """El registro abet.api se captura desde el comienzo, también sus líneas de nivel INFO."""
    caplog.set_level(logging.INFO, logger="abet.api")


# Ayudas

def _publicar(ctx: Escenario, numero: str, *, declarada: bool) -> int:
    if ctx.api is None:
        # Los escenarios de carpetas_del_zip.feature no traen Antecedentes, y su primer «Dado» ya pide la siembra.
        _base_de_quimica(ctx)
    carga = ctx.publicar_seccion_de_quimica(numero, NIVELES)
    if declarada:
        C.declarar(ctx.api.dueno, carga)
    return carga


def _el_zip(ctx: Escenario, respuesta: Any = None) -> zipfile.ZipFile:
    respuesta = respuesta if respuesta is not None else ctx.respuesta
    assert respuesta is not None, "el escenario todavía no pidió nada"
    assert respuesta.status_code == 200, respuesta.text
    return zipfile.ZipFile(io.BytesIO(respuesta.content))


def _numeros(entradas: list[str]) -> list[str]:
    numeros = []
    for entrada in entradas:
        coincidencia = SECCION_DE_LA_ENTRADA.match(entrada)
        assert coincidencia is not None, f"la entrada «{entrada}» no tiene la forma NNN/R-17.xlsx"
        numeros.append(coincidencia["numero"])
    return numeros


def _espiar(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    """Espías que llaman a la función real y anotan que la ruta la usó, y con qué transacción."""
    lecturas: list[str] = []
    transaccion: dict[str, str] = {}
    ctx.extras["lecturas"], ctx.extras["transaccion"] = lecturas, transaccion
    secciones, etapas, generar = permisos.secciones_visibles, avance.etapas, r17.generar

    def espia_de_secciones(*args: Any, **kwargs: Any) -> Any:
        lecturas.append("secciones_visibles")
        return secciones(*args, **kwargs)

    def espia_de_etapas(*args: Any, **kwargs: Any) -> Any:
        lecturas.append("etapas")
        return etapas(*args, **kwargs)

    def espia_de_generar(conexion: Any, carga_id: int, *args: Any, **kwargs: Any) -> Any:
        lecturas.append(f"generar {carga_id}")
        transaccion["solo_lectura"] = conexion.execute("SHOW transaction_read_only").fetchone()[0]
        transaccion["aislamiento"] = conexion.execute("SHOW transaction_isolation").fetchone()[0]
        if ctx.extras.get("falla_en") == carga_id:
            conexion.execute("SELECT 1 / 0")  # un error real de PostgreSQL, que deja la transacción abortada
        return generar(conexion, carga_id, *args, **kwargs)

    monkeypatch.setattr(permisos, "secciones_visibles", espia_de_secciones)
    monkeypatch.setattr(avance, "etapas", espia_de_etapas)
    monkeypatch.setattr(r17, "generar", espia_de_generar)


def _pedir(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str | None, ruta: str) -> Any:
    _espiar(ctx, monkeypatch)
    ctx.extras["ruta"] = ruta
    cliente = ctx.sesion(correo) if correo is not None else ctx.api.cliente()
    ctx.extras["conteos_antes"] = ctx.conteos()  # después de iniciar la sesión, que sí escribe en acceso.sesion
    ctx.respuesta = cliente.get(ruta)
    return ctx.respuesta


def _ruta_del_zip(asignatura: str, periodo: str) -> str:
    return f"{RUTA}?periodo={periodo}&asignatura={asignatura}"


def _valores(contenido: bytes) -> dict[str, list[list[Any]]]:
    """Los valores de todas las celdas de cada hoja, sin las propiedades del libro, que escriben la hora."""
    libro = load_workbook(io.BytesIO(contenido))
    return {hoja.title: [[celda.value for celda in fila] for fila in hoja.iter_rows()] for hoja in libro.worksheets}


# Dado

@given("una base desechable con la siembra de Química de 2026-1")
def _base_de_quimica(ctx: Escenario) -> None:
    ctx.crear_base("quimica_plan")
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"
    assert [fila[0] for fila in ctx.filas(
        "SELECT s.numero FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe"
        " ON pe.periodo_id = s.periodo_id WHERE a.codigo = '5643' AND pe.codigo = %s ORDER BY s.numero",
        PERIODO)] == ["701", "702", "703", "704"]
    assert ctx.cuenta("carga") == 0, "la siembra de Química no trae cargas"


@given("la 701 de 5643 en 2026-1 con su R-17 listo")
def _701_lista(ctx: Escenario) -> None:
    _publicar(ctx, "701", declarada=True)


@given("la 701 y la 702 de 5643 en 2026-1 con su R-17 listo")
def _701_y_702_listas(ctx: Escenario) -> None:
    _publicar(ctx, "701", declarada=True)
    _publicar(ctx, "702", declarada=True)


@given("la 701 y la 702 de 5643 en 2026-1 con su R-17 listo y la 703 sin declaración vigente")
def _701_y_702_listas_703_sin_declaracion(ctx: Escenario) -> None:
    _701_y_702_listas(ctx)
    _703_sin_declaracion(ctx)


@given("la 703 con carga PUBLICADA y sin declaración vigente")
def _703_sin_declaracion(ctx: Escenario) -> None:
    carga = _publicar(ctx, "703", declarada=False)
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", carga) == 0


@given("la 704 sin carga")
def _704_sin_carga(ctx: Escenario) -> None:
    assert ctx.cuenta("carga", "seccion_id = %s", ctx.seccion_de("704")) == 0


@given("la 701 a la 703 publicadas sin declaración vigente")
def _701_a_703_sin_declaracion(ctx: Escenario) -> None:
    for numero in ("701", "702", "703"):
        carga = _publicar(ctx, numero, declarada=False)
        assert ctx.cuenta("mejora_declaracion", "carga_id = %s", carga) == 0


@given("ninguna carga publicada de 5643 en 2026-1")
def _ninguna_carga_publicada(ctx: Escenario) -> None:
    assert ctx.cuenta("carga", "estado = 'PUBLICADA'") == 0


@given(parsers.re(rf"(?P<correo>{CORREO}) con alcance solo del curso (?P<asignatura>[0-9]+) en (?P<periodo>[0-9]{{4}}-[0-9])"))
def _coordinacion_de_otro_curso(ctx: Escenario, correo: str, asignatura: str, periodo: str) -> None:
    """Una cuenta COORDINADOR con una sola fila de alcance, de un curso que no es el que tiene R-17 listo (FR-002, FR-008)."""
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR')", (correo,))
    ctx.api.dueno.execute(
        "INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
        " SELECT u.usuario_id, a.asignatura_id, pe.periodo_id FROM acceso.usuario_autorizado u, abet.asignatura a, abet.periodo pe"
        " WHERE u.correo = %s AND a.codigo = %s AND pe.codigo = %s", (correo, asignatura, periodo))
    assert ctx.uno("SELECT count(*) FROM acceso.coordinacion_alcance ca JOIN acceso.usuario_autorizado u USING (usuario_id)"
                   " WHERE u.correo = %s", correo) == 1, "la cuenta debe tener una sola fila de alcance"
    assert asignatura != "5643" and ctx.cuenta("carga", "estado = 'PUBLICADA'") > 0, \
        "el curso de la cuenta no debe ser el que tiene R-17 listo"
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given("la 701 con su R-17 listo y un periodo sin secciones")
def _701_lista_y_un_periodo_sin_secciones(ctx: Escenario) -> None:
    _701_lista(ctx)
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id"
                   " WHERE pe.codigo = '2025-2'") == 0


@given("la 701 de 5643 en 2026-1 con su R-17 listo y PERIODO_VIGENTE en 2026-1")
def _701_lista_con_periodo_vigente(ctx: Escenario) -> None:
    _701_lista(ctx)
    assert ctx.api.ajustes.periodo_vigente != PERIODO, "la base de prueba ya vigente en 2026-1 no probaría el paso"
    ctx.reiniciar_api(periodo_vigente=PERIODO)
    assert ctx.api.ajustes.periodo_vigente == PERIODO


@given("la 701 de 5643 en 2026-1 publicada con un conjunto de reglas de Industrial aprobado, creado en la prueba, y con su declaración vigente")
def _701_con_reglas_aprobadas(ctx: Escenario) -> None:
    """Crea de verdad el conjunto APROBADO y completo de IND y publica la 701 con él, para que el nombre sin sufijo salga de r17.generar()."""
    if ctx.api is None:
        _base_de_quimica(ctx)
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-IND-APROBADO", carrera="IND")
    assert ctx.uno("SELECT cr.estado FROM abet.conjunto_reglas cr JOIN abet.carrera c USING (carrera_id)"
                   " WHERE c.codigo = 'IND' AND cr.version = 'R-PRUEBA-IND-APROBADO'") == "APROBADO"
    carga = ctx.publicar_seccion_de_quimica("701", NIVELES, conjunto="R-PRUEBA-IND-APROBADO")
    C.declarar(ctx.api.dueno, carga)
    assert ctx.uno("SELECT cr.version FROM abet.carga ca JOIN abet.conjunto_reglas cr USING (conjunto_reglas_id)"
                   " WHERE ca.carga_id = %s", carga) == "R-PRUEBA-IND-APROBADO"


@given(parsers.re(rf"(?P<correo>{CORREO}) con sesión"))
def _con_sesion(ctx: Escenario, correo: str) -> None:
    assert ctx.filas("SELECT activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [(True,)]
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given(parsers.re(rf"(?P<correo>{CORREO})"))
def _la_coordinacion_con_sesion(ctx: Escenario, correo: str) -> None:
    _con_sesion(ctx, correo)


@given("una petición sin sesión")
def _sin_sesion(ctx: Escenario) -> None:
    ctx.extras["con_sesion"] = None


@given("5643 en 2026-1 con R-17 listos cuyo .zip suma más de 4 000 000 bytes, con el tope bajado en la prueba")
def _con_el_tope_bajado(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    _701_y_702_listas(ctx)
    # El tope de la spec es de 4 000 000 bytes. La prueba lo baja a menos de lo que pesan dos libros, que son unos
    # 60 000 bytes, en lugar de armar 130 secciones, y comprueba que la constante real sigue siendo la de FR-006.
    assert resumen_curso.TOPE_DEL_ZIP == 4_000_000
    monkeypatch.setattr(resumen_curso, "TOPE_DEL_ZIP", 1000)


@given("una falla de la base simulada al generar el R-17 de la 702")
def _falla_en_la_702(ctx: Escenario) -> None:
    ctx.extras["falla_en"] = ctx.extras["cargas"]["702"]


@given("la 701 y la 702 de 5643 en 2026-1 con su R-17 listo y dos profesores en la 701")
def _701_con_dos_profesores(ctx: Escenario) -> None:
    _701_y_702_listas(ctx)
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, nombre) VALUES"
                          " ('docente701.dos@example.invalid', 'PROFESOR', 'Profesor Inventado Setecientos Uno Dos')")
    ctx.api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)"
                          " SELECT usuario_id, %s FROM acceso.usuario_autorizado WHERE correo = %s",
                          (ctx.seccion_de("701"), "docente701.dos@example.invalid"))
    assert ctx.cuenta("carga", "estado = 'PUBLICADA'") == 2
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE seccion_id = %s", ctx.seccion_de("701")) == 2


# Cuando

@when(parsers.re(rf"(?P<correo>{CORREO}) pide GET (?P<ruta>/api/resumen-curso/r17\.zip\S*?)(?: \(propuesta\))?"))
def _pide_la_ruta_19(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str, ruta: str) -> None:
    ctx.extras["con_sesion"] = correo
    _pedir(ctx, monkeypatch, correo, ruta)


@when(parsers.re(rf"(?P<correo>{CORREO}) pide el \.zip de (?P<asignatura>[0-9]+) en (?P<periodo>[0-9]{{4}}-[0-9])"))
def _pide_el_zip(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str, asignatura: str, periodo: str) -> None:
    ctx.extras["con_sesion"] = correo
    _pedir(ctx, monkeypatch, correo, _ruta_del_zip(asignatura, periodo))


@when(parsers.re(rf"(?P<correo>{CORREO}) pide el \.zip de (?P<asignatura>[0-9]+) en (?P<periodo>[0-9]{{4}}-[0-9]) dos veces"))
def _pide_el_zip_dos_veces(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str, asignatura: str,
                           periodo: str) -> None:
    ctx.extras["con_sesion"] = correo
    ctx.extras["descargas"] = [_pedir(ctx, monkeypatch, correo, _ruta_del_zip(asignatura, periodo)) for _ in range(2)]


@when(parsers.re(r"pide GET (?P<ruta>/api/resumen-curso/r17\.zip\S*)"))
def _pide_con_la_cuenta_del_dado(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, ruta: str) -> None:
    assert "con_sesion" in ctx.extras, "el escenario no dijo quién pide"
    _pedir(ctx, monkeypatch, ctx.extras["con_sesion"], ruta)


# Entonces, la respuesta

@then("la respuesta es 200 con el tipo application/zip")
def _200_zip(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"] == "application/zip"
    assert zipfile.is_zipfile(io.BytesIO(ctx.respuesta.content))


@then("la respuesta es 200")
def _200(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


def _nombre_en_filename_estrella(ctx: Escenario) -> str:
    """El nombre que la cabecera entrega en filename*, decodificado de UTF-8 según RFC 5987."""
    cabecera = ctx.respuesta.headers["content-disposition"]
    coincidencia = re.fullmatch(r'attachment; filename="[^"]+"; filename\*=UTF-8\'\'(?P<n>[A-Za-z0-9%._-]+)', cabecera)
    assert coincidencia is not None, cabecera
    return unquote(coincidencia["n"], errors="strict")


@then(parsers.re(r"la respuesta es 200 y su nombre es «(?P<nombre>[^»]+)»"))
def _200_y_su_nombre(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert _nombre_en_filename_estrella(ctx) == nombre


@then(parsers.re(r"la cabecera Content-Disposition trae attachment, filename (?P<respaldo>\S+) y filename\* con «(?P<nombre>[^»]+)» en UTF-8"))
def _content_disposition(ctx: Escenario, respaldo: str, nombre: str) -> None:
    assert respaldo.isascii(), "el respaldo del .zip es solo ASCII (FR-004)"
    cabecera = ctx.respuesta.headers["content-disposition"]
    assert cabecera.startswith(f'attachment; filename="{respaldo}"; filename*=UTF-8\'\''), cabecera
    assert _nombre_en_filename_estrella(ctx) == nombre
    assert cabecera.isascii()


@then("las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff")
def _cabeceras(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store"
    assert ctx.respuesta.headers["x-content-type-options"] == "nosniff"


@then(parsers.re(r"la respuesta es (?P<codigo>[0-9]{3}) con «(?P<detalle>[^»]+)»(?: \(propuesta\))?"))
def _codigo_y_detalle(ctx: Escenario, codigo: str, detalle: str) -> None:
    assert ctx.respuesta.status_code == int(codigo), ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": detalle}
    assert ctx.respuesta.headers["cache-control"] == "no-store"
    if codigo == "409":
        # Un solo mensaje para los tres casos, para no revelar si el curso existe (FR-003).
        assert detalle == "Ninguna sección del curso tiene R-17 listo en el periodo."


@then("la respuesta no trae cuerpo .zip")
def _sin_zip(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["content-type"].startswith("application/json")
    assert not zipfile.is_zipfile(io.BytesIO(ctx.respuesta.content))
    assert "content-disposition" not in ctx.respuesta.headers


@then("la respuesta no trae un .zip parcial")
def _sin_zip_parcial(ctx: Escenario) -> None:
    _sin_zip(ctx)
    assert ctx.respuesta.json() == {"detail": ERROR_INTERNO}


@then("la ruta no abrió ninguna consulta a la base")
def _sin_consultas(ctx: Escenario) -> None:
    # El guardián lee el rol de la cuenta, y ninguna lectura de secciones, etapas ni cargas se hizo.
    assert ctx.extras["lecturas"] == [], ctx.extras["lecturas"]
    assert ctx.extras["transaccion"] == {}


# Entonces, las entradas

@then(parsers.re(r"las entradas del \.zip son 2, la de la 701 y la de la 702 en ese orden"))
def _dos_entradas_en_orden(ctx: Escenario) -> None:
    entradas = _el_zip(ctx).namelist()
    assert _numeros(entradas) == ["701", "702"], entradas


@then(parsers.re(rf"(?P<correo>{CORREO}) recibe el \.zip de (?P<asignatura>[0-9]+) en (?P<periodo>[0-9]{{4}}-[0-9]) con la 701 y la 702"))
def _otra_cuenta_si_lo_recibe(ctx: Escenario, correo: str, asignatura: str, periodo: str) -> None:
    """El contraste del 409 por alcance: la cuenta con alcance sobre el curso recibe esos mismos R-17."""
    respuesta = ctx.sesion(correo).get(_ruta_del_zip(asignatura, periodo))
    assert respuesta.status_code == 200, respuesta.text
    assert _numeros(_el_zip(ctx, respuesta).namelist()) == ["701", "702"]


@then(parsers.re(r"las entradas del \.zip son «(?P<entrada>[^»]+)»"))
def _las_entradas_son(ctx: Escenario, entrada: str) -> None:
    assert _el_zip(ctx).namelist() == [entrada]


@then(parsers.re(r"la hoja «Constancia» de esa entrada dice «(?P<caracter>[A-Z]+)» en el carácter del R-17"))
def _constancia_dice(ctx: Escenario, caracter: str) -> None:
    zip_ = _el_zip(ctx)
    [entrada] = zip_.namelist()
    filas = _valores(zip_.read(entrada))["Constancia"]
    assert [fila[1] for fila in filas if fila[0] == "Carácter del R-17"] == [caracter], filas


@then("las entradas del .zip son solo la de la 701")
def _solo_la_701(ctx: Escenario) -> None:
    assert _numeros(_el_zip(ctx).namelist()) == ["701"]


@then("la entrada de la 701 abre con openpyxl y trae en sus celdas los mismos valores que el R-17 de la ruta 7 de esa carga")
def _misma_entrada_que_la_ruta_7(ctx: Escenario) -> None:
    zip_ = _el_zip(ctx)
    [entrada] = zip_.namelist()
    ruta_7 = ctx.sesion(COORDINACION).get(f"/api/cargas/{ctx.extras['cargas']['701']}/r17.xlsx")
    assert ruta_7.status_code == 200, ruta_7.text
    ctx.extras["ruta_7"] = ruta_7
    del_zip = _valores(zip_.read(entrada))
    assert del_zip == _valores(ruta_7.content)
    assert any(valores for valores in del_zip.values()), "el libro no trae celdas, la comparación no diría nada"


@then("su nombre de archivo es el mismo que da la ruta 7")
def _mismo_nombre_que_la_ruta_7(ctx: Escenario) -> None:
    [entrada] = _el_zip(ctx).namelist()
    nombre_de_la_ruta_7 = re.fullmatch(r'attachment; filename="(?P<n>[^"]+)"',
                                       ctx.extras["ruta_7"].headers["content-disposition"])["n"]
    assert entrada.rsplit("/", 1)[1] == nombre_de_la_ruta_7 == "R017_5643_701_2026-1_PROVISIONAL.xlsx"


@then("las dos traen las mismas entradas en el mismo orden")
def _mismas_entradas(ctx: Escenario) -> None:
    primera, segunda = (_el_zip(ctx, descarga).namelist() for descarga in ctx.extras["descargas"])
    assert primera == segunda and len(primera) == 2, (primera, segunda)
    assert _numeros(primera) == ["701", "702"]


@then("la prueba no compara los bytes, porque openpyxl escribe la hora en cada libro")
def _sin_comparar_bytes(ctx: Escenario) -> None:
    # La propiedad «creado» de cada libro es la hora de su armado, así que dos libros de la misma carga pueden diferir
    # en bytes aunque sus celdas coincidan. La prueba compara solo los nombres y, de paso, los valores de las celdas.
    primera, segunda = (_el_zip(ctx, descarga) for descarga in ctx.extras["descargas"])
    for nombre in primera.namelist():
        assert _valores(primera.read(nombre)) == _valores(segunda.read(nombre)), nombre


@then("ningún nombre de entrada ni el nombre del .zip traen un correo, «Profesor Inventado» ni un número de ocho cifras")
def _entradas_sin_datos_de_personas(ctx: Escenario) -> None:
    entradas = _el_zip(ctx).namelist()
    assert entradas, "el .zip no trae entradas, la prueba no revisaría nada"
    nombre_del_zip = unquote(re.search(r"filename\*=UTF-8''(?P<n>\S+)$", ctx.respuesta.headers["content-disposition"])["n"])
    for entrada in [*entradas, nombre_del_zip, ctx.respuesta.headers["content-disposition"]]:
        assert "@" not in entrada and "Profesor Inventado" not in entrada and not OCHO_CIFRAS.search(entrada), entrada
    # Los nombres de los profesores siguen solo en D10 de cada libro (BR-R17-14), y la ruta 7 ya los entrega.
    zip_ = _el_zip(ctx)
    d10 = _valores(zip_.read(entradas[0]))
    assert any("Profesor Inventado" in str(valor) for hoja in d10.values() for fila in hoja for valor in fila)


@then(parsers.re(r"la 701 lleva una sola carpeta «(?P<carpeta>[^»]+)»"))
def _una_sola_carpeta(ctx: Escenario, carpeta: str) -> None:
    entradas = _el_zip(ctx).namelist()
    de_la_701 = [e for e in entradas if e.startswith(f"{carpeta}/")]
    assert len(de_la_701) == 1, de_la_701
    assert [e.split("/")[0] for e in entradas].count(carpeta) == 1


# Entonces, la transacción y el registro

@then("la transacción de la ruta es READ ONLY con REPEATABLE READ y la base no gana ninguna fila")
def _solo_lectura(ctx: Escenario) -> None:
    assert ctx.extras["transaccion"] == {"solo_lectura": "on", "aislamiento": "repeatable read"}
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.conteos() == ctx.extras["conteos_antes"], "la descarga escribió en la base"


@then(parsers.re(r"el registro abet\.api trae una línea con evento=descarga_r17, periodo (?P<periodo>[0-9]{4}-[0-9]), "
                 r"asignatura (?P<asignatura>[0-9]+), incluidas 701 y 702 y omitidas 703 y 704"))
def _linea_del_registro(ctx: Escenario, caplog: pytest.LogCaptureFixture, periodo: str, asignatura: str) -> None:
    lineas = [r.getMessage() for r in caplog.records if r.name == "abet.api" and "evento=descarga_r17" in r.getMessage()]
    assert len(lineas) == 1, caplog.text
    ctx.extras["linea"] = lineas[0]
    for esperado in (f"periodo={periodo}", f"asignatura={asignatura}", "incluidas=701,702", "omitidas=703,704"):
        assert re.search(rf"(?:^| ){re.escape(esperado)}(?: |$)", lineas[0]), (esperado, lineas[0])
    assert re.search(r" usuario_id=[0-9]+(?: |$)", lineas[0]), lineas[0]


@then("esa línea no trae correos, nombres de personas ni números de ocho cifras")
def _linea_sin_datos_de_personas(ctx: Escenario) -> None:
    linea = ctx.extras["linea"]
    assert "@" not in linea and not OCHO_CIFRAS.search(linea) and "Profesor" not in linea and "Inventado" not in linea, linea
