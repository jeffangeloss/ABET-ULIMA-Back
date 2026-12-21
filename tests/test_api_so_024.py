"""Las rutas 7, 17, 19 y 22 con `so` (T530 a T533 de la spec 024, US-311, US-313, US-315 y US-317, FR-225 a FR-252).

Cada prueba pide la ruta con una sesión de example.invalid y lee la respuesta con zipfile y openpyxl. Los esperados están escritos a mano
desde los .feature, y las cifras de comparación salen de pedir la misma ruta sin `so`. La base es la copia desechable de
tests/api_de_prueba.py con 450010 de dos SO y 999001 con los PI 4.1, 4.2, 5.1 y 5.2.
"""

from __future__ import annotations

import importlib.util
import io
import logging
import re
import sys
import zipfile
from dataclasses import replace
from pathlib import Path
from types import ModuleType
from typing import Any
from urllib.parse import unquote

import openpyxl
import pytest

from abet_carga import r17
from app import permisos
from app.rutas import resumen_curso


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")
api, base, plantilla = A.api, A.base, A.plantilla
ZIP, R18 = "/api/resumen-curso/r17.zip", "/api/resumen-curso/r18.xlsx"
SO_MAL = {"detail": "El SO debe ser un número entero de 1 a 20."}
CORREO = re.compile(r"[^@\s]+@[^@\s]+")
OCHO = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
CARPETA_R18 = "Reporte de Nivel de Cumplimiento del SO (R18)"
ENCUESTA = "Encuesta de Percepción del SO de la Asignatura/LEAME.txt"
PLAN = "Plan de Mejora (si se requiere)/LEAME.txt"


@pytest.fixture(autouse=True)
def _registro(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO, logger="abet.api")


@pytest.fixture
def curso(api: Any) -> dict[str, Any]:
    """999001 con los PI 4.1, 4.2, 5.1 y 5.2, sus tres secciones con R-17 completo y el análisis sin declarar."""
    return C.mundo_999001_024(api.dueno)


@pytest.fixture
def declarado(api: Any, curso: dict[str, Any]) -> dict[str, Any]:
    C.declarar_curso_024(api.dueno, curso)
    return curso


def _pedir(api: Any, correo: str, ruta: str, **parametros: Any) -> Any:
    return api.sesion(correo).get(ruta, params={"periodo": "2026-2", "asignatura": "999001", **parametros})


def _zip(respuesta: Any) -> zipfile.ZipFile:
    assert respuesta.status_code == 200, respuesta.text
    return zipfile.ZipFile(io.BytesIO(respuesta.content))


def _valores(contenido: bytes) -> dict[str, list[list[Any]]]:
    libro = openpyxl.load_workbook(io.BytesIO(contenido))
    return {h.title: [[c.value for c in fila] for fila in h.iter_rows()] for h in libro.worksheets}


def _sin_so(monkeypatch: pytest.MonkeyPatch, so_ausente: int, *cargas: int) -> None:
    """Hace que r17.generar() diga SoNoMedido para esas cargas cuando se pide un SO.

    Una carga solo pierde un SO si su carrera no lo tiene en el plan (la vista sale de abet.plan_medicion), y eso pide una segunda
    carrera en el curso. El armado de esa situación real lo prueba tests/test_so_024.py con la unión entre carreras, y aquí se
    prueba lo que la ruta hace con la razón: omitir la sección y anotarla (FR-241).
    """
    real = r17.generar

    def generar(conexion: Any, carga_id: int, carpeta: Path, *args: Any, **kwargs: Any) -> Path:
        if kwargs.get("so") == so_ausente and carga_id in cargas:
            raise r17.SoNoMedido(kwargs["so"])
        return real(conexion, carga_id, carpeta, *args, **kwargs)

    monkeypatch.setattr(r17, "generar", generar)


def _plan_de_industrial(api: Any, sos: tuple[int, ...], pis: tuple[str, ...]) -> None:
    """Suma a 999001 el plan de Industrial en 2026-2 con esos SO y PI, sin cargas de esa carrera (como la unión entre carreras)."""
    asignatura = int(api.uno("SELECT asignatura_id FROM abet.asignatura WHERE codigo = '999001'"))
    api.dueno.execute(
        "INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
        " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
        " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' ON CONFLICT DO NOTHING")
    api.dueno.execute(
        "INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
        " SELECT cv.catalogo_version_id, %s, 5 FROM abet.catalogo_version cv WHERE cv.codigo = 'IND-2026'", (asignatura,))
    api.dueno.execute(
        "INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
        " SELECT cv.catalogo_version_id, %s, s.so_id FROM abet.catalogo_version cv"
        " JOIN abet.so s USING (catalogo_version_id) WHERE cv.codigo = 'IND-2026' AND s.numero = ANY(%s)",
        (asignatura, list(sos)))
    api.dueno.execute(
        "INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
        " SELECT pe.periodo_id, %s, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
        " FROM abet.periodo pe, abet.catalogo_version cv JOIN abet.pi p USING (catalogo_version_id)"
        " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' AND p.codigo = ANY(%s)", (asignatura, list(pis)))


def _linea(caplog: pytest.LogCaptureFixture, evento: str) -> str:
    [linea] = [r.getMessage() for r in caplog.records if f"evento={evento}" in r.getMessage()]
    return linea


# --- La forma del parámetro y el orden de los errores (FR-225, FR-226) ---

@pytest.mark.parametrize("ruta", [ZIP, R18])
@pytest.mark.parametrize("so", ["abc", "4.5", "0", "21", "04", "", " 4", "-1"])
def test_fr_226_un_so_mal_formado_responde_422_sin_leer_secciones(api: Any, curso: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
                                                                ruta: str, so: str) -> None:
    cliente = api.sesion(C.COORD_CURSO_022)

    def no_debe_leer(*_: Any, **__: Any) -> Any:
        raise AssertionError("la ruta leyó las secciones con un so mal formado")

    monkeypatch.setattr(permisos, "secciones_visibles", no_debe_leer)
    respuesta = cliente.get(ruta, params={"periodo": "2026-2", "asignatura": "999001", "so": so})
    assert (respuesta.status_code, respuesta.json()) == (422, SO_MAL)
    assert "content-disposition" not in respuesta.headers


@pytest.mark.parametrize("ruta", [ZIP, R18])
def test_fr_226_el_profesor_recibe_403_antes_del_422_del_so(api: Any, curso: dict[str, Any], ruta: str) -> None:
    respuesta = _pedir(api, "profesor.901@example.invalid", ruta, so="abc")
    assert (respuesta.status_code, respuesta.json()) == (403, {"detail": "Esta página es de la Coordinación."})


@pytest.mark.parametrize(("parametros", "detalle"), [
    ({"periodo": "2026", "so": "abc"}, "El periodo no tiene la forma AAAA-C."),
    ({"asignatura": "99900", "so": "abc"}, "La asignatura no tiene la forma de un código de 4 o 6 cifras.")])
@pytest.mark.parametrize("ruta", [ZIP, R18])
def test_fr_226_el_periodo_y_la_asignatura_se_dicen_antes_que_el_so(api: Any, curso: dict[str, Any], ruta: str,
                                                                  parametros: dict[str, str], detalle: str) -> None:
    respuesta = _pedir(api, C.COORD_CURSO_022, ruta, **parametros)
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": detalle})


def test_fr_226_sin_sesion_responde_401_con_so_mal_formado(api: Any, curso: dict[str, Any]) -> None:
    for ruta in (ZIP, R18):
        assert api.cliente().get(ruta, params={"periodo": "2026-2", "asignatura": "999001", "so": "abc"}).status_code == 401


# --- Un SO que el curso no mide (FR-228) ---

@pytest.mark.parametrize("ruta", [ZIP, R18])
@pytest.mark.parametrize("so", ["1", "6", "20"])
def test_fr_228_un_so_que_el_curso_no_mide_responde_422_sin_armar_nada(api: Any, declarado: dict[str, Any], ruta: str, so: str) -> None:
    respuesta = _pedir(api, C.COORD_CURSO_022, ruta, so=so)
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": f"El curso no mide el SO {so} en el periodo."})
    assert "content-disposition" not in respuesta.headers


@pytest.mark.parametrize(("ruta", "detalle"), [
    (ZIP, "Ninguna sección del curso tiene R-17 listo en el periodo."),
    (R18, "Ninguna sección del curso está a su cargo en el periodo.")])
@pytest.mark.parametrize("so", ["4", "6"])
def test_fr_228_un_curso_fuera_del_alcance_responde_el_409_de_hoy_con_cualquier_so(
        api: Any, declarado: dict[str, Any], ruta: str, detalle: str, so: str) -> None:
    respuesta = _pedir(api, C.COORD_OTRA_022, ruta, so=so)
    assert (respuesta.status_code, respuesta.json()) == (409, {"detail": detalle})
    sin_so = _pedir(api, C.COORD_OTRA_022, ruta)
    assert (sin_so.status_code, sin_so.json()) == (409, {"detail": detalle})


# --- La ruta 19 (FR-236 a FR-248, FR-251) ---

@pytest.mark.parametrize("so", [4, 5])
def test_fr_237_el_zip_del_so_trae_secciones_r18_rubrica_y_avisos_en_orden_y_se_llama_con_el_so(
        api: Any, declarado: dict[str, Any], so: int) -> None:
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=so)
    zf = _zip(respuesta)
    assert zf.namelist() == [f"90{n}/R017_999001_90{n}_2026-2_SO{so}.xlsx" for n in (1, 2, 3)] + [
        f"{CARPETA_R18}/R018_999001_2026-2_SO{so}.xlsx", f"Rúbricas/RUBRICA_999001_2026-2_SO{so}.xlsx", ENCUESTA, PLAN]
    assert not any(n.endswith("/") for n in zf.namelist())
    disposicion = respuesta.headers["content-disposition"]
    assert disposicion == (f'attachment; filename="R017_999001_2026-2_SO{so}.zip"; '
                           f"filename*=UTF-8''999001%20CURSO%20DE%20PRUEBA%20R-18%20%28SO%20{so}%29.zip")
    assert unquote(disposicion.split("UTF-8''")[1]) == f"999001 CURSO DE PRUEBA R-18 (SO {so}).zip"
    assert respuesta.headers["x-abet-r18"] == "INCLUIDO"
    assert respuesta.headers["cache-control"] == "no-store" and respuesta.headers["x-content-type-options"] == "nosniff"
    # Cada R-17 trae solo los PI del SO y el R-18 es el mismo libro de la ruta 22 con so.
    pis = {4: ["4.1", "4.2"], 5: ["5.1", "5.2"]}[so]
    for n in (1, 2, 3):
        hoja = _valores(zf.read(f"90{n}/R017_999001_90{n}_2026-2_SO{so}.xlsx"))["Cursos de Carrera"]
        assert hoja[14][1] == f"Student Outcome (SO) {so}" and [hoja[r][1] for r in (16, 17)] == pis
    r18_aparte = _pedir(api, C.COORD_CURSO_022, R18, so=so)
    assert r18_aparte.status_code == 200
    # El libro lleva la hora de su armado, así que se comparan las hojas de datos y no los bytes.
    de_la_ruta_19 = _valores(zf.read(f"{CARPETA_R18}/R018_999001_2026-2_SO{so}.xlsx"))
    de_la_ruta_22 = _valores(r18_aparte.content)
    assert de_la_ruta_19 == de_la_ruta_22


def test_fr_240_los_avisos_traen_su_texto_en_utf8_con_bom(api: Any, declarado: dict[str, Any]) -> None:
    zf = _zip(_pedir(api, C.COORD_CURSO_022, ZIP, so=4))
    for ruta, uso in ((ENCUESTA, "la encuesta de percepción del SO de la asignatura"), (PLAN, "el plan de mejora, si se requiere")):
        contenido = zf.read(ruta)
        assert contenido[:3] == b"\xef\xbb\xbf"
        assert contenido.decode("utf-8") == (f"﻿Esta carpeta es para {uso}. Blackboard no crea carpetas vacías, "
                                             "por eso viene con este archivo. Puede borrarlo.")


def test_fr_230_sin_so_el_zip_es_el_de_la_0_17_0_sin_carpetas_nuevas_ni_cabecera(api: Any, declarado: dict[str, Any]) -> None:
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP)
    zf = _zip(respuesta)
    assert zf.namelist() == [f"90{n}/R017_999001_90{n}_2026-2.xlsx" for n in (1, 2, 3)]
    assert "x-abet-r18" not in respuesta.headers
    assert respuesta.headers["content-disposition"] == ('attachment; filename="R017_999001_2026-2.zip"; '
                                                        "filename*=UTF-8''999001%20CURSO%20DE%20PRUEBA%20R-18.zip")


# Enmienda del 2026-12-15 (J-196 enmendada, FR-263). El .zip del SO sale solo con su R-18. Sin R-18 posible, la ruta 19 responde el
# rechazo de la ruta 22 con el prefijo del .zip y el código en X-ABET-R18, sin .zip parcial. Los textos se escriben a mano.
NECESITA_EL_R18 = "El .zip del SO 4 necesita el R-18 del curso. "


def _desactualizar(api: Any, curso: dict[str, Any]) -> None:
    """Declara el análisis y después cambia un nivel del PI 5.1 en la carga 502, así que la declaración queda vieja."""
    C.declarar_curso_024(api.dueno, curso)
    api.dueno.execute(
        "UPDATE abet.medicion SET nivel_original = 1 WHERE carga_id = %s AND pi_id = (SELECT p.pi_id FROM abet.pi p JOIN"
        " abet.catalogo_version cv USING (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo = '5.1')",
        (curso["carga"][502],))


@pytest.mark.parametrize(("situacion", "codigo", "motivo"), [
    ("pendiente", "R17_PENDIENTES",
     "Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos."),
    ("sin_declarar", "SIN_DECLARAR", "Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar."),
    ("desactualizado", "DESACTUALIZADO", "El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.")])
def test_fr_263_sin_r18_posible_la_ruta_19_con_so_rechaza_el_zip_con_el_motivo_y_el_codigo(
        api: Any, curso: dict[str, Any], caplog: pytest.LogCaptureFixture, situacion: str, codigo: str, motivo: str) -> None:
    if situacion == "pendiente":
        C.quitar_declaracion_r17_022(api.dueno, curso, 703)
    elif situacion == "desactualizado":
        _desactualizar(api, curso)
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert (respuesta.status_code, respuesta.json()) == (409, {"detail": NECESITA_EL_R18 + motivo})
    assert respuesta.headers["x-abet-r18"] == codigo
    assert "content-disposition" not in respuesta.headers and respuesta.content[:2] != b"PK"
    # FR-266. Un rechazo no deja la línea de una descarga, como un rechazo de la ruta 22.
    assert not [r for r in caplog.records if "evento=descarga_r17" in r.getMessage()]
    # La ruta 22 con el mismo SO responde el mismo motivo sin el prefijo, así que las dos rutas no se contradicen.
    assert _pedir(api, C.COORD_CURSO_022, R18, so=4).json() == {"detail": motivo}


def test_fr_263_un_borrador_guardado_sin_declarar_sigue_rechazando_el_zip(api: Any, curso: dict[str, Any]) -> None:
    # Un borrador con causa y acción en cada PI, sin la fila de abet.r18_declaracion, no es un análisis declarado (ruta 31).
    asignatura_id, periodo_id = curso["asignatura"][C.CURSO_022], curso["periodo"]
    api.dueno.execute("INSERT INTO abet.r18_borrador (periodo_id, asignatura_id, version, actualizado_por) VALUES (%s, %s, 1, %s)",
                      (periodo_id, asignatura_id, curso["usuario"][C.COORD_CURSO_022]))
    api.dueno.execute("INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, causa, accion) SELECT periodo_id,"
                      " asignatura_id, pi_id, 'Causa escrita.', 'Acción escrita.' FROM abet.plan_medicion"
                      " WHERE periodo_id = %s AND asignatura_id = %s", (periodo_id, asignatura_id))
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert respuesta.status_code == 409 and respuesta.headers["x-abet-r18"] == "SIN_DECLARAR"


def test_fr_268_con_el_zip_rechazado_el_r17_de_cada_seccion_sigue_en_la_ruta_7(api: Any, curso: dict[str, Any]) -> None:
    # El rechazo es del paquete del SO y no de los R-17: la ruta 7 entrega el R-17 de una sección con el mismo SO (C-30).
    assert _pedir(api, C.COORD_CURSO_022, ZIP, so=4).status_code == 409
    respuesta = api.sesion(C.COORD_CURSO_022).get(f"/api/cargas/{curso['carga'][501]}/r17.xlsx", params={"so": 4})
    assert respuesta.status_code == 200 and respuesta.content[:2] == b"PK"


def test_fr_263_reglas_distintas_tambien_rechaza_el_zip(api: Any, curso: dict[str, Any]) -> None:
    C.conjunto_con_022(api.dueno, "R-PRUEBA-022-DISTINTO", meta=0.75, nivel=3)
    api.dueno.execute("UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas"
                      " WHERE version = 'R-PRUEBA-022-DISTINTO') WHERE carga_id = %s", (curso["carga"][502],))
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert (respuesta.status_code, respuesta.json()) == (409, {"detail": NECESITA_EL_R18 + (
        "Las secciones del curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas.")})
    assert respuesta.headers["x-abet-r18"] == "REGLAS_DISTINTAS"


def test_fr_263_con_dos_motivos_manda_el_primero_del_orden_de_la_ruta_22(api: Any, curso: dict[str, Any]) -> None:
    # Reglas distintas en la 502 y la 903 sin declaración vigente: REGLAS_DISTINTAS va antes que R17_PENDIENTES, como en la ruta 22.
    C.conjunto_con_022(api.dueno, "R-PRUEBA-022-DISTINTO", meta=0.75, nivel=3)
    api.dueno.execute("UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas"
                      " WHERE version = 'R-PRUEBA-022-DISTINTO') WHERE carga_id = %s", (curso["carga"][502],))
    C.quitar_declaracion_r17_022(api.dueno, curso, 703)
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert respuesta.status_code == 409 and respuesta.headers["x-abet-r18"] == "REGLAS_DISTINTAS"
    assert _pedir(api, C.COORD_CURSO_022, R18, so=4).json()["detail"].startswith("Las secciones del curso usan reglas distintas")


@pytest.mark.parametrize(("codigo", "estado", "motivo"), [
    ("MAS_DE_44", 422, "El curso tiene 45 secciones y el R-18 admite hasta 44."),
    ("MAS_DE_SEIS_PI", 422, "El curso mide 7 PI y el R-18 admite hasta 6."),
    ("VARIAS_CARRERAS", 409, "El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.")])
def test_fr_263_cada_codigo_rechaza_con_el_estado_de_la_ruta_22(api: Any, declarado: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
                                                                codigo: str, estado: int, motivo: str) -> None:
    # Las tres situaciones piden una base que la prueba no arma (45 secciones, 7 PI o dos carreras con cargas), así que se simula solo
    # el rechazo de _codigo_de_rechazo(), la misma función que usa la ruta 22, y se prueba lo que la ruta 19 hace con él.
    monkeypatch.setattr(resumen_curso, "_codigo_de_rechazo", lambda _estado: (codigo, estado, motivo))
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert (respuesta.status_code, respuesta.json()) == (estado, {"detail": NECESITA_EL_R18 + motivo})
    assert respuesta.headers["x-abet-r18"] == codigo and "content-disposition" not in respuesta.headers


def test_fr_264_ninguna_seccion_lista_sigue_con_el_409_de_hoy_antes_del_r18(api: Any, curso: dict[str, Any]) -> None:
    for rotulo in (701, 702, 703):
        C.quitar_declaracion_r17_022(api.dueno, curso, rotulo)
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert (respuesta.status_code, respuesta.json()) == (409, {"detail": "Ninguna sección del curso tiene R-17 listo en el periodo."})
    assert "x-abet-r18" not in respuesta.headers


def test_fr_264_el_413_se_mide_despues_del_rechazo_del_r18(api: Any, curso: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    # Sin declarar y con un tope mínimo, la respuesta es el rechazo del R-18 y no el 413, porque el .zip nunca se arma sin su R-18.
    monkeypatch.setattr(resumen_curso, "TOPE_DEL_ZIP", 1)
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert respuesta.status_code == 409 and respuesta.headers["x-abet-r18"] == "SIN_DECLARAR"


def test_fr_267_sin_so_el_zip_sale_aunque_el_analisis_no_este_declarado(api: Any, curso: dict[str, Any]) -> None:
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP)
    assert _zip(respuesta).namelist() == [f"90{n}/R017_999001_90{n}_2026-2.xlsx" for n in (1, 2, 3)]
    assert "x-abet-r18" not in respuesta.headers


def test_fr_247_el_r18_se_arma_con_todas_las_secciones_aunque_una_quede_omitida_del_zip(
        api: Any, curso: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    # La 903 no tiene PI del SO 4 en su carga: sale omitida del .zip, y el curso sigue completo para el R-18.
    _sin_so(monkeypatch, 4, curso["carga"][503])
    C.declarar_curso_024(api.dueno, curso)
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    zf = _zip(respuesta)
    assert [n for n in zf.namelist() if n[:3].isdigit()] == ["901/R017_999001_901_2026-2_SO4.xlsx", "902/R017_999001_902_2026-2_SO4.xlsx"]
    assert respuesta.headers["x-abet-r18"] == "INCLUIDO"
    constancia = _valores(zf.read(f"{CARPETA_R18}/R018_999001_2026-2_SO4.xlsx"))["Constancia"]
    secciones = [fila[0] for fila in constancia if fila[0] in ("901", "902", "903")]
    assert secciones == ["901", "902", "903"]


def test_fr_241_una_seccion_cuya_carga_no_trae_el_so_queda_omitida_y_se_anota(
        api: Any, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    mundo = C.mundo_450010_024(api.dueno)
    C.cuenta_coordinador(api.dueno, C.COORD_450010, asignatura="450010")
    _sin_so(monkeypatch, 2, mundo["carga"][412])
    # El curso 450010 de este mundo no tiene análisis declarado, y desde la enmienda del 2026-12-15 eso rechaza el .zip (FR-263, que
    # tiene sus propias pruebas). Aquí se aísla la omisión del R-17 (FR-241) con el R-18 del SO dado por entregado.
    monkeypatch.setattr(resumen_curso, "_entregables_del_so", lambda *_args: ([], None))
    respuesta = api.sesion(C.COORD_450010).get(ZIP, params={"periodo": "2026-2", "asignatura": "450010", "so": 2})
    zf = _zip(respuesta)
    assert [n for n in zf.namelist() if n[:3].isdigit()] == ["410/R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx"]
    linea = _linea(caplog, "descarga_r17")
    assert " so=2 " in linea and "incluidas=410 " in linea and "omitidas=412" in linea
    # Con el SO 5 entran las dos.
    otra = api.sesion(C.COORD_450010).get(ZIP, params={"periodo": "2026-2", "asignatura": "450010", "so": 5})
    assert [n for n in _zip(otra).namelist() if n[:3].isdigit()] == [
        "410/R017_450010_410_2026-2_SO5_PROVISIONAL.xlsx", "412/R017_450010_412_2026-2_SO5_PROVISIONAL.xlsx"]


def test_fr_228_si_todas_las_secciones_se_omiten_por_el_so_responde_el_409_de_hoy(api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    mundo = C.mundo_450010_024(api.dueno)
    C.cuenta_coordinador(api.dueno, C.COORD_450010, asignatura="450010")
    _sin_so(monkeypatch, 2, mundo["carga"][410], mundo["carga"][412])
    respuesta = api.sesion(C.COORD_450010).get(ZIP, params={"periodo": "2026-2", "asignatura": "450010", "so": 2})
    assert (respuesta.status_code, respuesta.json()) == (409, {"detail": "Ninguna sección del curso tiene R-17 listo en el periodo."})


def test_fr_242_el_413_nombra_el_so_y_el_tope_se_mide_con_todo_dentro(api: Any, declarado: dict[str, Any],
                                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    cliente = api.sesion(C.COORD_CURSO_022)
    parametros = {"periodo": "2026-2", "asignatura": "999001"}
    completo = len(cliente.get(ZIP, params={**parametros, "so": 4}).content)
    monkeypatch.setattr(resumen_curso, "TOPE_DEL_ZIP", completo // 2)
    cola = " supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas."
    for so, texto in (("4", "El .zip del SO 4"), ("5", "El .zip del SO 5"), (None, "El .zip del curso")):
        pedido = {**parametros, **({} if so is None else {"so": so})}
        respuesta = cliente.get(ZIP, params=pedido)
        assert (respuesta.status_code, respuesta.json()) == (413, {"detail": texto + cola}), so
        assert "content-disposition" not in respuesta.headers


def test_fr_251_el_registro_lleva_so_y_r18_sin_personas_y_sin_so_queda_como_hoy(
        api: Any, declarado: dict[str, Any], caplog: pytest.LogCaptureFixture) -> None:
    _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    linea = _linea(caplog, "descarga_r17")
    assert re.search(r"periodo=2026-2 asignatura=999001 so=4 incluidas=901,902,903 omitidas=- r18=INCLUIDO$", linea), linea
    assert not CORREO.search(linea.replace("usuario_id", "")) and not OCHO.search(linea)
    caplog.clear()
    _pedir(api, C.COORD_CURSO_022, ZIP)
    linea = _linea(caplog, "descarga_r17")
    assert " so=" not in linea and "r18=" not in linea and linea.endswith("incluidas=901,902,903 omitidas=-")


def test_fr_266_un_zip_rechazado_no_deja_linea_y_el_entregado_dice_r18_incluido(
        api: Any, curso: dict[str, Any], caplog: pytest.LogCaptureFixture) -> None:
    # Enmienda del 2026-12-15. Antes el .zip sin R-18 dejaba r18=SIN_DECLARAR; ahora ese .zip no existe.
    assert _pedir(api, C.COORD_CURSO_022, ZIP, so=4).status_code == 409
    assert not [r for r in caplog.records if "evento=descarga_r17" in r.getMessage()]
    C.declarar_curso_024(api.dueno, curso)
    assert _pedir(api, C.COORD_CURSO_022, ZIP, so=4).status_code == 200
    assert _linea(caplog, "descarga_r17").endswith("r18=INCLUIDO")


def test_ad_405_el_zip_con_so_se_arma_en_una_transaccion_de_solo_lectura_y_no_escribe(
        api: Any, declarado: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    antes = api.uno("SELECT (SELECT count(*) FROM abet.r18_declaracion) + (SELECT count(*) FROM abet.mejora_declaracion)"
                    " + (SELECT count(*) FROM abet.carga)")
    vistas: dict[str, str] = {}
    real = resumen_curso.rubrica.armar

    def espia(conexion: Any, *args: Any) -> Any:
        vistas["solo_lectura"] = conexion.execute("SHOW transaction_read_only").fetchone()[0]
        vistas["aislamiento"] = conexion.execute("SHOW transaction_isolation").fetchone()[0]
        return real(conexion, *args)

    monkeypatch.setattr(resumen_curso.rubrica, "armar", espia)
    assert _pedir(api, C.COORD_CURSO_022, ZIP, so=4).status_code == 200
    assert vistas == {"solo_lectura": "on", "aislamiento": "repeatable read"}
    assert api.uno("SELECT (SELECT count(*) FROM abet.r18_declaracion) + (SELECT count(*) FROM abet.mejora_declaracion)"
                   " + (SELECT count(*) FROM abet.carga)") == antes


# --- La ruta 22 (FR-243 a FR-246) ---

@pytest.mark.parametrize(("so", "pis", "ausentes"), [(4, ("4.1", "4.2"), ("5.1", "5.2")), (5, ("5.1", "5.2"), ("4.1", "4.2"))])
def test_fr_245_la_ruta_22_con_so_entrega_solo_los_pi_del_so_con_su_nombre(
        api: Any, declarado: dict[str, Any], so: int, pis: tuple[str, ...], ausentes: tuple[str, ...]) -> None:
    respuesta = _pedir(api, C.COORD_CURSO_022, R18, so=so)
    assert respuesta.status_code == 200
    assert respuesta.headers["content-disposition"] == f'attachment; filename="R018_999001_2026-2_SO{so}.xlsx"'
    texto = "\n".join(str(c) for hoja in _valores(respuesta.content).values() for fila in hoja for c in fila if c is not None)
    assert all(f"PI {pi}" in texto or pi in texto for pi in pis) and not any(f"Conteo por categoría del PI {pi}" in texto for pi in ausentes)
    sin = _pedir(api, C.COORD_CURSO_022, R18)
    assert sin.headers["content-disposition"] == 'attachment; filename="R018_999001_2026-2.xlsx"'


@pytest.mark.parametrize("so", [None, 4, 5])
def test_fr_244_un_cambio_en_otro_so_deja_desactualizado_el_r18_de_cualquier_so(api: Any, declarado: dict[str, Any], so: int | None) -> None:
    api.dueno.execute(
        "UPDATE abet.medicion SET nivel_original = 1 WHERE carga_id = %s AND pi_id = (SELECT p.pi_id FROM abet.pi p JOIN"
        " abet.catalogo_version cv USING (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo = '5.1')",
        (declarado["carga"][502],))
    parametros = {} if so is None else {"so": so}
    respuesta = _pedir(api, C.COORD_CURSO_022, R18, **parametros)
    assert (respuesta.status_code, respuesta.json()) == (409, {
        "detail": "El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18."})


@pytest.mark.parametrize("so", [None, 4, 5])
def test_fr_244_sin_declarar_responde_el_mismo_409_con_cualquier_so(api: Any, curso: dict[str, Any], so: int | None) -> None:
    respuesta = _pedir(api, C.COORD_CURSO_022, R18, **({} if so is None else {"so": so}))
    assert (respuesta.status_code, respuesta.json()) == (409, {
        "detail": "Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar."})


def test_fr_251_el_registro_de_la_ruta_22_lleva_so_y_sin_so_no_trae_la_clave(
        api: Any, declarado: dict[str, Any], caplog: pytest.LogCaptureFixture) -> None:
    _pedir(api, C.COORD_CURSO_022, R18, so=4)
    linea = _linea(caplog, "descarga_r18")
    assert re.search(r"periodo=2026-2 asignatura=999001 so=4 incluidas=901,902,903 omitidas=- analisis=curso$", linea), linea
    caplog.clear()
    _pedir(api, C.COORD_CURSO_022, R18)
    assert " so=" not in _linea(caplog, "descarga_r18")


# --- La ruta 7 (FR-226, FR-229, FR-235) ---

def _r17_de_450010(api: Any, correo: str, carga: int, **parametros: Any) -> Any:
    return api.sesion(correo).get(f"/api/cargas/{carga}/r17.xlsx", params=parametros)


@pytest.mark.parametrize("so", ["abc", "4.5", "0", "21", ""])
def test_fr_226_la_ruta_7_con_so_mal_formado_responde_422_en_una_seccion_propia(api: Any, so: str) -> None:
    mundo = C.mundo_450010_024(api.dueno)
    respuesta = _r17_de_450010(api, C.DOCENTE_VARIAS, mundo["carga"][410], so=so)
    assert (respuesta.status_code, respuesta.json()) == (422, SO_MAL)
    assert "content-disposition" not in respuesta.headers


@pytest.mark.parametrize("so", ["abc", "2", "6"])
def test_fr_226_la_ruta_7_con_una_seccion_ajena_responde_el_403_de_hoy_con_cualquier_so(api: Any, so: str) -> None:
    mundo = C.mundo_450010_024(api.dueno)
    respuesta = _r17_de_450010(api, "docente410@example.invalid", mundo["carga"][410], so=so)
    assert respuesta.status_code == 403 and "content-disposition" not in respuesta.headers
    assert respuesta.json() == _r17_de_450010(api, "docente410@example.invalid", mundo["carga"][410]).json()


@pytest.mark.parametrize("so", ["1", "6", "20"])
def test_fr_229_la_ruta_7_con_un_so_que_la_carga_no_mide_responde_422_sin_error_interno(api: Any, so: str) -> None:
    mundo = C.mundo_450010_024(api.dueno)
    respuesta = _r17_de_450010(api, C.DOCENTE_VARIAS, mundo["carga"][410], so=so)
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": f"La carga no mide el SO {so}."})


def test_fr_235_la_ruta_7_con_so_entrega_el_libro_del_so_con_su_nombre_y_sin_so_el_de_hoy(api: Any) -> None:
    mundo = C.mundo_450010_024(api.dueno)
    con = _r17_de_450010(api, C.DOCENTE_VARIAS, mundo["carga"][410], so="2")
    assert con.status_code == 200
    assert con.headers["content-disposition"] == 'attachment; filename="R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx"'
    assert _valores(con.content)["Cursos de Carrera"][14][1] == "Student Outcome (SO) 2"
    sin = _r17_de_450010(api, C.DOCENTE_VARIAS, mundo["carga"][410])
    assert sin.headers["content-disposition"] == 'attachment; filename="R017_450010_410_2026-2_PROVISIONAL.xlsx"'
    assert _valores(sin.content)["Cursos de Carrera"][14][1] == "Student Outcome (SO) 2 y 5"


def test_fr_232_la_disponibilidad_con_so_es_la_misma_que_sin_so(api: Any) -> None:
    mundo = C.mundo_450010_024(api.dueno, declarar_r17=False)
    sin = _r17_de_450010(api, C.DOCENTE_VARIAS, mundo["carga"][410])
    con = _r17_de_450010(api, C.DOCENTE_VARIAS, mundo["carga"][410], so="2")
    assert sin.status_code == con.status_code == 409 and sin.json() == con.json()


# --- La ruta 17 (FR-227, FR-252) ---

def test_fr_252_cada_seccion_de_la_ruta_17_trae_los_so_de_su_asignatura_y_las_claves_de_hoy_mas_so(api: Any, curso: dict[str, Any]) -> None:
    C.mundo_450010_024(api.dueno)
    C.cuenta_coordinador(api.dueno, "coordinacion.todo@example.invalid", carrera="AMB")
    cuerpo = api.sesion("coordinacion.todo@example.invalid").get("/api/avance", params={"periodo": "2026-2"}).json()
    por_curso = {(s["asignatura"]["codigo"], s["numero"]): s for s in cuerpo["secciones"]}
    assert por_curso[("999001", "901")]["so"] == [4, 5] and por_curso[("450010", "410")]["so"] == [2, 5]
    assert por_curso[("450002", "410")]["so"] == [5] and por_curso[("450010", "412")]["so"] == [2, 5]
    for seccion in cuerpo["secciones"]:
        assert sorted(seccion) == ["asignatura", "carga_id", "etapa", "numero", "r17", "seccion_id", "so", "trabajos"]
        assert all(isinstance(n, int) and not isinstance(n, bool) for n in seccion["so"])
        # Spec 025 (FR-304 y FR-351) suma declarada y descargado a r17.
        assert sorted(seccion["r17"]) == sorted(["listo", "motivo", "provisional", "declarada", "descargado"])


def test_fr_227_la_lista_de_la_ruta_17_coincide_con_los_so_que_las_rutas_19_y_22_aceptan(api: Any, declarado: dict[str, Any]) -> None:
    cliente = api.sesion(C.COORD_CURSO_022)
    lista = cliente.get("/api/avance", params={"periodo": "2026-2"}).json()["secciones"][0]["so"]
    assert lista == [4, 5]
    for so in range(1, 21):
        for ruta in (ZIP, R18):
            codigo = cliente.get(ruta, params={"periodo": "2026-2", "asignatura": "999001", "so": so}).status_code
            assert (codigo == 200) == (so in lista), (ruta, so, codigo)


# --- Un SO que solo trae otra carrera del plan (revisión de Codex, 2026-12-15) ---

def test_la_ruta_22_con_un_so_que_solo_trae_otra_carrera_responde_422_y_no_500(api: Any, declarado: dict[str, Any]) -> None:
    _plan_de_industrial(api, (1,), ("1.1",))
    assert api.sesion(C.COORD_CURSO_022).get("/api/avance", params={"periodo": "2026-2"}).json()["secciones"][0]["so"] == [1, 4, 5]
    respuesta = _pedir(api, C.COORD_CURSO_022, R18, so=1)
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": "El curso no mide el SO 1 en el periodo."})
    assert "content-disposition" not in respuesta.headers
    assert _pedir(api, C.COORD_CURSO_022, R18, so=4).status_code == 200


def test_la_ruta_19_con_un_so_que_solo_trae_otra_carrera_responde_el_409_de_hoy_y_no_500(api: Any, declarado: dict[str, Any]) -> None:
    # Ninguna carga de Ambiental trae PI del SO 1, así que ninguna sección entra al .zip y no hay R-18 que armar.
    _plan_de_industrial(api, (1,), ("1.1",))
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=1)
    assert (respuesta.status_code, respuesta.json()) == (409, {"detail": "Ninguna sección del curso tiene R-17 listo en el periodo."})


def test_fr_265_la_ruta_19_con_el_r18_del_so_vacio_responde_el_422_del_so_no_medido_como_la_ruta_22(
        api: Any, declarado: dict[str, Any], caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    # Si una sección entra con el SO y aun así el estado del curso no trae PI de ese SO, el R-18 quedaría vacío. Desde la enmienda del
    # 2026-12-15 el .zip no sale sin R-18: el mismo 422 de la ruta 22 (resumen_curso.py, «SO_NO_MEDIDO»), sin cabecera y nunca un 500.
    real = resumen_curso.analisis_curso.del_so

    def vacio(estado: Any, analisis: Any, so: int) -> Any:
        del_estado, del_analisis = real(estado, analisis, so)
        return replace(del_estado, indicadores=(), cifras=replace(del_estado.cifras, plan=[])), del_analisis

    monkeypatch.setattr(resumen_curso.analisis_curso, "del_so", vacio)
    respuesta = _pedir(api, C.COORD_CURSO_022, ZIP, so=4)
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": "El curso no mide el SO 4 en el periodo."})
    assert "x-abet-r18" not in respuesta.headers and "content-disposition" not in respuesta.headers
    assert not [r for r in caplog.records if "evento=descarga_r17" in r.getMessage()]
