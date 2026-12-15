"""Pruebas de la ruta 20 GET /api/resumen-curso fuera de los .feature (T021 de la spec 009, US-91).

Cada prueba nombra la regla de negocio (business rule, BR) de specs/features/resultados/resultados.spec.md o de
specs/features/acceso/acceso.spec.md que comprueba, con lo que debe pasar y lo que no debe pasar. La base es la copia
desechable de tests/api_de_prueba.py, con los datos de 2026-2, en el clúster desechable y nunca en localhost:5432. Los
escenarios de resumen_del_curso.feature, con las cifras de Química General, viven en
tests/aceptacion/pasos/test_resumen_del_curso_feature.py.

Desde T023 de la spec 012 trae también las pruebas de la ruta 19 GET /api/resumen-curso/r17.zip que los escenarios de
descarga_del_zip.feature no cubren con la base de Ambiental, como el tope exacto del .zip, el curso con la misma sección en
otro código y la línea del registro. Los escenarios de esa ruta, con la siembra de Química, viven en
tests/aceptacion/pasos/test_descarga_del_zip_feature.py.
"""

from __future__ import annotations

import importlib.util
import io
import logging
import re
import sys
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from abet_carga import avance, r17, r17_zip, resultados
from app import permisos
from app.rutas import resumen_curso


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")
R = _modulo("rutas_registradas")
plantilla, base, api = A.plantilla, A.base, A.api
RUTA = "/api/resumen-curso"
CURSOS = "/api/resumen-curso/cursos"
SOLO_COORDINACION = {"detail": "Esta página es de la Coordinación."}
PERIODO_MAL = {"detail": "El periodo no tiene la forma AAAA-C."}
ASIGNATURA_MAL = {"detail": "La asignatura no tiene la forma de un código de 4 o 6 cifras."}


def _pedir(cliente: Any, **parametros: str) -> Any:
    return cliente.get(RUTA, params=parametros)


# Las rutas registradas y el 401

def test_br_acceso_10_la_ruta_20_figura_en_las_rutas_registradas_y_sin_cookie_responde_401(api: Any) -> None:
    cliente = api.cliente()
    assert ("GET", RUTA) in R.operaciones(cliente)
    assert ("GET", RUTA) not in R.PUBLICAS
    respuestas = R.sin_cookie(cliente, {"seccion": api.seccion("410"), "carga": 1})
    assert respuestas[("GET", RUTA)].status_code == 401
    assert respuestas[("GET", RUTA)].json() == R.VENCIDA
    assert respuestas[("GET", RUTA)].headers["cache-control"] == "no-store"
    # Con parámetros válidos también, porque la sesión se exige antes de leerlos.
    sin_sesion = _pedir(cliente, periodo=A.PERIODO, asignatura="450002")
    assert (sin_sesion.status_code, sin_sesion.json()) == (401, R.VENCIDA)
    # Y la ruta no recibe identificadores de sección ni de carga, así que la prueba del 403 único no la recorre.
    assert ("GET", RUTA) not in R.con_identificador_ajeno(api.sesion(A.DOCENTE_411), {"seccion": 1, "carga": 1})


def test_br_acceso_12_el_profesor_recibe_403_antes_del_422_y_con_cualquier_parametro(api: Any) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    for parametros in ({"periodo": A.PERIODO, "asignatura": "450002"}, {"periodo": "2026", "asignatura": "450002"},
                       {"periodo": A.PERIODO, "asignatura": "Q43"}, {"periodo": "2026", "asignatura": "Q43"}, {}):
        respuesta = _pedir(cliente, **parametros)
        assert (respuesta.status_code, respuesta.json()) == (403, SOLO_COORDINACION), parametros
        assert respuesta.headers["cache-control"] == "no-store"
        assert "indicadores" not in respuesta.text


def test_br_acceso_06_una_coordinacion_dada_de_baja_no_lee_el_resumen(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    assert _pedir(cliente, periodo=A.PERIODO, asignatura="450002").status_code == 200
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (A.COORDINACION,))
    respuesta = _pedir(cliente, periodo=A.PERIODO, asignatura="450002")
    assert respuesta.status_code in (401, 403), respuesta.text
    assert "indicadores" not in respuesta.json()


# El 422 sin leer secciones ni cifras

@pytest.mark.parametrize("periodo", ["2026", "26-1", "2026-3", "2026-12", "2026-", "20261", "abcd-1", "2026-1 "])
def test_br_resultados_12_un_periodo_mal_formado_responde_422_con_su_mensaje(api: Any, periodo: str) -> None:
    respuesta = _pedir(api.sesion(A.COORDINACION), periodo=periodo, asignatura="450002")
    assert (respuesta.status_code, respuesta.json()) == (422, PERIODO_MAL)
    assert respuesta.headers["cache-control"] == "no-store"


@pytest.mark.parametrize("asignatura", ["Q43", "123", "12345", "1234567", "45000A", "4500 2", "-45002", ""])
def test_br_resultados_12_una_asignatura_mal_formada_responde_422_con_su_mensaje(api: Any, asignatura: str) -> None:
    respuesta = _pedir(api.sesion(A.COORDINACION), periodo=A.PERIODO, asignatura=asignatura)
    assert (respuesta.status_code, respuesta.json()) == (422, ASIGNATURA_MAL)


def test_br_resultados_12_sin_asignatura_responde_422_y_el_periodo_mal_formado_se_dice_primero(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    assert (lambda r: (r.status_code, r.json()))(_pedir(cliente, periodo=A.PERIODO)) == (422, ASIGNATURA_MAL)
    assert (lambda r: (r.status_code, r.json()))(_pedir(cliente, periodo="2026", asignatura="Q43")) == (422, PERIODO_MAL)


@pytest.mark.parametrize("asignatura", ["4500", "450002", "5643"])
def test_br_resultados_12_una_asignatura_de_cuatro_o_seis_cifras_pasa_la_validacion(api: Any, asignatura: str) -> None:
    assert _pedir(api.sesion(A.COORDINACION), periodo=A.PERIODO, asignatura=asignatura).status_code == 200


def test_br_resultados_12_el_422_no_lee_secciones_ni_cifras(api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    cliente = api.sesion(A.COORDINACION)

    def no_debe_leer(*_: object, **__: object) -> None:
        raise AssertionError("la ruta leyó secciones o cifras con una petición mal formada")

    monkeypatch.setattr(permisos, "secciones_visibles", no_debe_leer)
    monkeypatch.setattr(resultados, "resumen_del_curso", no_debe_leer)
    for parametros in ({"periodo": "2026", "asignatura": "450002"}, {"periodo": A.PERIODO, "asignatura": "Q43"},
                       {"periodo": A.PERIODO}):
        assert _pedir(cliente, **parametros).status_code == 422, parametros
    # Con una petición bien formada, en cambio, sí las lee, así que la prueba no pasa por no mirar nada.
    assert _pedir(cliente, periodo=A.PERIODO, asignatura="450002").status_code == 500


# Lo que lee y cómo lo lee

def test_br_resultados_13_la_ruta_lee_en_una_transaccion_de_solo_lectura_con_repeatable_read(
        api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    visto: dict[str, str] = {}
    real = resultados.resumen_del_curso

    def espia(conexion: Any, secciones: Any) -> Any:
        visto["solo_lectura"] = conexion.execute("SHOW transaction_read_only").fetchone()[0]
        visto["aislamiento"] = conexion.execute("SHOW transaction_isolation").fetchone()[0]
        return real(conexion, secciones)

    monkeypatch.setattr(resultados, "resumen_del_curso", espia)
    assert _pedir(api.sesion(A.COORDINACION), periodo=A.PERIODO, asignatura="450002").status_code == 200
    assert visto == {"solo_lectura": "on", "aislamiento": "repeatable read"}


def test_br_resultados_12_la_coordinacion_recibe_el_curso_con_su_plan_y_sus_secciones_sin_cargas(api: Any) -> None:
    respuesta = _pedir(api.sesion(A.COORDINACION), periodo=A.PERIODO, asignatura="450002")
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store"
    cuerpo = respuesta.json()
    assert list(cuerpo) == ["periodo", "asignatura", "indicadores"]
    assert cuerpo["periodo"] == A.PERIODO
    assert cuerpo["asignatura"]["codigo"] == "450002" and cuerpo["asignatura"]["nombre"]
    assert [(i["so"], i["pi"]) for i in cuerpo["indicadores"]] == [(5, "5.1"), (5, "5.2"), (5, "5.3")]
    numeros = [s["numero"] for s in cuerpo["indicadores"][0]["secciones"]]
    assert numeros == sorted(numeros) and "410" in numeros
    # Ninguna sección de 450002 tiene carga publicada en la base de partida, así que ningún porcentaje es 0.
    for indicador in cuerpo["indicadores"]:
        assert indicador["curso"]["pct_sobre_calificados"] is None and indicador["curso"]["calificados"] == 0
        assert indicador["conteo_secciones"]["publicadas"] == 0


def test_br_resultados_12_con_una_carga_publicada_la_ruta_trae_las_cifras_de_su_pi(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    carga = A.subir(api.sesion(A.DOCENTE_410), api.seccion("410"), A.archivo(A.CORRECTO), A.CORRECTO)
    assert carga.status_code == 201, carga.text
    cuerpo = _pedir(cliente, periodo=A.PERIODO, asignatura="450002").json()
    for indicador in cuerpo["indicadores"]:
        [de_la_410] = [s for s in indicador["secciones"] if s["numero"] == "410"]
        assert de_la_410["estado"] == "PUBLICADA" and de_la_410["carga_id"] == carga.json()["carga_id"]
        assert de_la_410["calificados"] > 0 and de_la_410["pct_sobre_calificados"] is not None
        assert indicador["conteo_secciones"]["publicadas"] == 1
        # Con una sola sección publicada, el curso es esa sección.
        assert indicador["curso"]["pct_sobre_calificados"] == de_la_410["pct_sobre_calificados"]
        assert indicador["curso"]["calificados"] == de_la_410["calificados"]


def test_br_resultados_12_otro_periodo_u_otro_curso_no_trae_indicadores_y_no_dice_si_existe(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    for parametros in ({"periodo": "2026-1", "asignatura": "450002"}, {"periodo": A.PERIODO, "asignatura": "5643"},
                       {"periodo": A.PERIODO, "asignatura": "999999"}):
        respuesta = _pedir(cliente, **parametros)
        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json() == {"periodo": parametros["periodo"],
                                    "asignatura": {"codigo": parametros["asignatura"], "nombre": None},
                                    "indicadores": []}


def test_br_resultados_12_otros_parametros_de_la_consulta_no_cambian_la_respuesta(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    sola = _pedir(cliente, periodo=A.PERIODO, asignatura="450002").json()
    assert _pedir(cliente, periodo=A.PERIODO, asignatura="450002", seccion_id=str(api.seccion("410"))).json() == sola
    assert _pedir(cliente, periodo=A.PERIODO, asignatura="450002", profesor="docente410@example.invalid").json() == sola


def test_br_resultados_12_sin_periodo_la_ruta_usa_el_periodo_vigente(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    sin_periodo = _pedir(cliente, asignatura="450002")
    assert sin_periodo.status_code == 200 and sin_periodo.json()["periodo"] == api.ajustes.periodo_vigente == A.PERIODO
    assert sin_periodo.json() == _pedir(cliente, periodo=A.PERIODO, asignatura="450002").json()


def test_br_resultados_13_la_lectura_no_escribe_en_ninguna_tabla(api: Any) -> None:
    antes = api.conteos()
    sesiones = api.uno("SELECT count(*) FROM acceso.sesion")
    cliente = api.sesion(A.COORDINACION)
    for asignatura in ("450002", "450010", "5643"):
        assert _pedir(cliente, periodo=A.PERIODO, asignatura=asignatura).status_code == 200
    assert api.conteos() == antes
    assert api.uno("SELECT count(*) FROM acceso.sesion") == sesiones + 1


# La ruta 21, los cursos del alcance (US-93)

def test_br_acceso_10_la_ruta_21_figura_en_las_rutas_registradas_y_sin_cookie_responde_401(api: Any) -> None:
    cliente = api.cliente()
    assert ("GET", CURSOS) in R.operaciones(cliente) and ("GET", CURSOS) not in R.PUBLICAS
    respuesta = R.sin_cookie(cliente, {"seccion": api.seccion("410"), "carga": 1})[("GET", CURSOS)]
    assert (respuesta.status_code, respuesta.json()) == (401, R.VENCIDA)
    assert respuesta.headers["cache-control"] == "no-store"


def test_br_acceso_12_el_profesor_recibe_403_en_la_ruta_21_antes_del_422(api: Any) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    for parametros in ({"periodo": A.PERIODO}, {"periodo": "2026"}, {}):
        respuesta = cliente.get(CURSOS, params=parametros)
        assert (respuesta.status_code, respuesta.json()) == (403, SOLO_COORDINACION), parametros
        assert "cursos" not in respuesta.text


@pytest.mark.parametrize("periodo", ["2026", "26-1", "2026-3", "2026-12", "abcd-1"])
def test_br_resultados_12_un_periodo_mal_formado_responde_422_en_la_ruta_21(api: Any, periodo: str) -> None:
    respuesta = api.sesion(A.COORDINACION).get(CURSOS, params={"periodo": periodo})
    assert (respuesta.status_code, respuesta.json()) == (422, PERIODO_MAL)


def test_br_resultados_12_la_ruta_21_da_los_cursos_con_plan_del_alcance_en_orden_de_codigo(api: Any) -> None:
    respuesta = api.sesion(A.COORDINACION).get(CURSOS, params={"periodo": A.PERIODO})
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store"
    cuerpo = respuesta.json()
    assert list(cuerpo) == ["periodo", "cursos"] and cuerpo["periodo"] == A.PERIODO
    codigos = [curso["codigo"] for curso in cuerpo["cursos"]]
    assert codigos == sorted(codigos) and "450002" in codigos
    assert all(list(curso) == ["codigo", "nombre"] and curso["nombre"] for curso in cuerpo["cursos"])


def test_br_resultados_12_un_curso_con_secciones_y_sin_plan_no_sale_en_la_lista(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    antes = [c["codigo"] for c in cliente.get(CURSOS, params={"periodo": A.PERIODO}).json()["cursos"]]
    # La 450020 de Ambiental no tiene plan de medición en 2026-2. Con una sección suya, la coordinación la alcanza.
    C = sys.modules["cargas_de_prueba"]
    C.seccion(api.dueno, "450020", "900")
    assert [s["asignatura"]["codigo"] for s in cliente.get("/api/avance", params={"periodo": A.PERIODO}).json()["secciones"]
            ].count("450020") == 1
    despues = [c["codigo"] for c in cliente.get(CURSOS, params={"periodo": A.PERIODO}).json()["cursos"]]
    assert despues == antes and "450020" not in despues


def test_br_resultados_12_otro_periodo_o_sin_secciones_da_la_lista_vacia_y_no_otra_cosa(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    assert cliente.get(CURSOS, params={"periodo": "2026-1"}).json() == {"periodo": "2026-1", "cursos": []}


def test_br_resultados_12_sin_periodo_la_ruta_21_usa_el_periodo_vigente(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    sin_periodo = cliente.get(CURSOS)
    assert sin_periodo.status_code == 200 and sin_periodo.json()["periodo"] == A.PERIODO
    assert sin_periodo.json() == cliente.get(CURSOS, params={"periodo": A.PERIODO}).json()


def test_br_resultados_12_la_coordinacion_sin_alcance_recibe_la_lista_vacia(api: Any) -> None:
    correo = "coordinacion.sin.alcance@example.invalid"
    api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR')", (correo,))
    assert api.sesion(correo).get(CURSOS, params={"periodo": A.PERIODO}).json() == {"periodo": A.PERIODO, "cursos": []}


def test_br_resultados_12_la_ruta_21_lee_en_solo_lectura_y_no_escribe(api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    visto: dict[str, str] = {}
    real = resultados.cursos_con_plan

    def espia(conexion: Any, secciones: Any) -> Any:
        visto["solo_lectura"] = conexion.execute("SHOW transaction_read_only").fetchone()[0]
        visto["aislamiento"] = conexion.execute("SHOW transaction_isolation").fetchone()[0]
        return real(conexion, secciones)

    monkeypatch.setattr(resultados, "cursos_con_plan", espia)
    antes = api.conteos()
    assert api.sesion(A.COORDINACION).get(CURSOS, params={"periodo": A.PERIODO}).status_code == 200
    assert visto == {"solo_lectura": "on", "aislamiento": "repeatable read"}
    assert api.conteos() == antes


def test_br_resultados_12_el_422_de_la_ruta_21_no_lee_secciones(api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_debe_leer(*_: object, **__: object) -> None:
        raise AssertionError("la ruta leyó secciones con un periodo mal formado")

    monkeypatch.setattr(permisos, "secciones_visibles", no_debe_leer)
    assert api.sesion(A.COORDINACION).get(CURSOS, params={"periodo": "2026"}).status_code == 422


# La ruta 19, los R-17 listos del curso en un .zip (spec 012, US-109, T023)

ZIP = "/api/resumen-curso/r17.zip"
SIN_R17_LISTO = {"detail": "Ninguna sección del curso tiene R-17 listo en el periodo."}
ZIP_GRANDE = {"detail": "El .zip del curso supera el tamaño que el servidor puede entregar. "
                        "Descargue los R-17 de cada sección en Cargas."}


PLANES = {"450002": ("5.1", "5.2", "5.3"), "450010": ("2.1", "2.2", "5.1")}


def _publicar_y_declarar(api: Any, asignatura: str, numero: str, desde: int, *, declarar: bool = True) -> int:
    carga = C.publicar(api.dueno, asignatura=asignatura, numero=numero, pis=PLANES[asignatura],
                       filas=C.filas_inventadas(3, desde=desde, niveles=(3, 3, 3)),
                       nombre_archivo=f"zip_{asignatura}_{numero}.xlsx")
    if declarar:
        C.declarar(api.dueno, carga)
    return carga


def _entradas(respuesta: Any) -> list[str]:
    assert respuesta.status_code == 200, respuesta.text
    return zipfile.ZipFile(io.BytesIO(respuesta.content)).namelist()


def test_br_acceso_10_la_ruta_19_figura_en_las_rutas_registradas_y_sin_cookie_responde_401(api: Any) -> None:
    cliente = api.cliente()
    assert ("GET", ZIP) in R.operaciones(cliente) and ("GET", ZIP) not in R.PUBLICAS
    for consulta in ({"periodo": A.PERIODO, "asignatura": "450002"}, {}, {"periodo": "2026", "asignatura": "Q43"}):
        sin_sesion = cliente.get(ZIP, params=consulta)
        assert (sin_sesion.status_code, sin_sesion.json()) == (401, R.VENCIDA), consulta
        assert sin_sesion.headers["cache-control"] == "no-store"
    assert ("GET", ZIP) not in R.con_identificador_ajeno(api.sesion(A.DOCENTE_411), {"seccion": 1, "carga": 1})


def test_br_acceso_12_el_profesor_recibe_403_en_la_ruta_19_antes_del_422_y_sin_zip(api: Any) -> None:
    _publicar_y_declarar(api, "450002", "410", 99000301)
    cliente = api.sesion(A.DOCENTE_410)
    for parametros in ({"periodo": A.PERIODO, "asignatura": "450002"}, {"periodo": "2026", "asignatura": "450002"},
                       {"periodo": A.PERIODO, "asignatura": "Q43"}, {}):
        respuesta = cliente.get(ZIP, params=parametros)
        assert (respuesta.status_code, respuesta.json()) == (403, SOLO_COORDINACION), parametros
        assert respuesta.headers["cache-control"] == "no-store" and "content-disposition" not in respuesta.headers


def test_br_acceso_06_una_coordinacion_dada_de_baja_no_descarga_el_zip(api: Any) -> None:
    _publicar_y_declarar(api, "450002", "410", 99000301)
    cliente = api.sesion(A.COORDINACION)
    assert cliente.get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"}).status_code == 200
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (A.COORDINACION,))
    respuesta = cliente.get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"})
    assert respuesta.status_code in (401, 403), respuesta.text
    assert respuesta.headers["content-type"].startswith("application/json")


@pytest.mark.parametrize("periodo", ["2026", "26-1", "2026-3", "2026-12", "2026-", "20261", "abcd-1", "2026-1 "])
def test_fr_001_un_periodo_mal_formado_responde_422_en_la_ruta_19_sin_leer_la_base(
        api: Any, monkeypatch: pytest.MonkeyPatch, periodo: str) -> None:
    def no_debe_leer(*_: object, **__: object) -> None:
        raise AssertionError("la ruta 19 leyó secciones, etapas o cargas con una petición mal formada")

    monkeypatch.setattr(permisos, "secciones_visibles", no_debe_leer)
    monkeypatch.setattr(avance, "etapas", no_debe_leer)
    monkeypatch.setattr(r17, "generar", no_debe_leer)
    cliente = api.sesion(A.COORDINACION)
    respuesta = cliente.get(ZIP, params={"periodo": periodo, "asignatura": "Q43"})
    # El periodo se dice primero, y la asignatura mal formada no lo tapa.
    assert (respuesta.status_code, respuesta.json()) == (422, PERIODO_MAL)
    assert cliente.get(ZIP, params={"periodo": periodo, "asignatura": "450002"}).json() == PERIODO_MAL


@pytest.mark.parametrize("asignatura", ["Q43", "123", "12345", "1234567", "45000A", "4500 2", "-45002", ""])
def test_fr_001_una_asignatura_mal_formada_responde_422_en_la_ruta_19_sin_leer_la_base(
        api: Any, monkeypatch: pytest.MonkeyPatch, asignatura: str) -> None:
    def no_debe_leer(*_: object, **__: object) -> None:
        raise AssertionError("la ruta 19 leyó secciones, etapas o cargas con una petición mal formada")

    monkeypatch.setattr(permisos, "secciones_visibles", no_debe_leer)
    monkeypatch.setattr(avance, "etapas", no_debe_leer)
    monkeypatch.setattr(r17, "generar", no_debe_leer)
    cliente = api.sesion(A.COORDINACION)
    respuesta = cliente.get(ZIP, params={"periodo": A.PERIODO, "asignatura": asignatura})
    assert (respuesta.status_code, respuesta.json()) == (422, ASIGNATURA_MAL)
    # Sin el parámetro, la respuesta es la misma.
    assert cliente.get(ZIP, params={"periodo": A.PERIODO}).json() == ASIGNATURA_MAL


def test_fr_003_un_curso_sin_r17_listo_o_fuera_del_alcance_responde_el_mismo_409_y_ningun_zip(api: Any) -> None:
    # La 410 de 450002 está publicada, pero sin declaración, así que su R-17 no está listo.
    _publicar_y_declarar(api, "450002", "410", 99000301, declarar=False)
    cliente = api.sesion(A.COORDINACION)
    casos = [("450002", A.PERIODO), ("450010", A.PERIODO), ("5643", A.PERIODO), ("450002", "2025-2"), ("999999", A.PERIODO)]
    for asignatura, periodo in casos:
        respuesta = cliente.get(ZIP, params={"periodo": periodo, "asignatura": asignatura})
        assert (respuesta.status_code, respuesta.json()) == (409, SIN_R17_LISTO), (asignatura, periodo)
        assert respuesta.headers["content-type"].startswith("application/json")
        assert respuesta.headers["cache-control"] == "no-store" and "content-disposition" not in respuesta.headers


def test_fr_002_el_zip_trae_solo_las_secciones_del_curso_pedido_con_su_r17_listo(api: Any) -> None:
    # La 410 existe en 450002 y en 450010. Solo la de 450002 entra al .zip de 450002.
    _publicar_y_declarar(api, "450002", "410", 99000301)
    _publicar_y_declarar(api, "450010", "410", 99000401)
    _publicar_y_declarar(api, "450002", "411", 99000311, declarar=False)
    assert api.uno("SELECT nombre FROM abet.asignatura WHERE codigo = '450002'") == "Principios de Ingeniería Sostenible"
    respuesta = api.sesion(A.COORDINACION).get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"})
    assert _entradas(respuesta) == [f"410/R017_450002_410_{A.PERIODO}_PROVISIONAL.xlsx"]
    assert respuesta.headers["content-type"] == "application/zip"
    # Esperado escrito a mano, sin nombre_del_zip(): «450002 PRINCIPIOS DE INGENIERÍA SOSTENIBLE.zip» con la Í en UTF-8.
    assert respuesta.headers["content-disposition"] == (
        f"attachment; filename=\"R017_450002_{A.PERIODO}.zip\"; "
        "filename*=UTF-8''450002%20PRINCIPIOS%20DE%20INGENIER%C3%8DA%20SOSTENIBLE.zip")
    assert (respuesta.headers["cache-control"], respuesta.headers["x-content-type-options"]) == ("no-store", "nosniff")


def test_fr_002_la_ruta_19_trae_exactamente_las_secciones_con_listo_verdadero_de_la_ruta_17(api: Any) -> None:
    _publicar_y_declarar(api, "450002", "410", 99000301)
    _publicar_y_declarar(api, "450002", "411", 99000311, declarar=False)
    cliente = api.sesion(A.COORDINACION)
    secciones = cliente.get("/api/avance", params={"periodo": A.PERIODO}).json()["secciones"]
    listas = [s["numero"] for s in secciones if s["asignatura"]["codigo"] == "450002" and s["r17"]["listo"]]
    entradas = _entradas(cliente.get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"}))
    assert listas == ["410"] and [e.split("/")[0] for e in entradas] == ["410"]


def test_fr_004_una_letra_fuera_de_latin_1_en_el_nombre_de_la_asignatura_da_200_con_filename_codificado(api: Any) -> None:
    # Antes el nombre iba en filename y Starlette, que escribe las cabeceras en latin-1, respondía 500 con «Ő».
    _publicar_y_declarar(api, "450002", "410", 99000301)
    api.dueno.execute("UPDATE abet.asignatura SET nombre = %s WHERE codigo = '450002'", ("Curso Inventado Őrnagy",))
    respuesta = api.sesion(A.COORDINACION).get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"})
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.headers["content-disposition"] == (
        f"attachment; filename=\"R017_450002_{A.PERIODO}.zip\"; "
        "filename*=UTF-8''450002%20CURSO%20INVENTADO%20%C5%90RNAGY.zip")
    assert _entradas(respuesta) == [f"410/R017_450002_410_{A.PERIODO}_PROVISIONAL.xlsx"]


def test_fr_006_un_zip_del_tamano_del_tope_se_entrega_y_uno_de_un_byte_mas_responde_413(
        api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    _publicar_y_declarar(api, "450002", "410", 99000301)
    # El libro lleva la hora de su armado, y esa hora cambia por unos bytes lo que comprime el .zip (28 347 contra
    # 28 351 en la CI del 2026-12-05), así que cada pedido arma su .zip de verdad y entrega los bytes del primero.
    real = r17_zip.armar_zip
    primero: list[bytes] = []

    def armar_igual(r17_listos: Any) -> bytes:
        contenido = real(r17_listos)
        if not primero:
            primero.append(contenido)
        return primero[0]

    monkeypatch.setattr(r17_zip, "armar_zip", armar_igual)
    cliente = api.sesion(A.COORDINACION)
    parametros = {"periodo": A.PERIODO, "asignatura": "450002"}
    assert resumen_curso.TOPE_DEL_ZIP == 4_000_000
    tamano = len(cliente.get(ZIP, params=parametros).content)
    assert 0 < tamano < 4_000_000
    monkeypatch.setattr(resumen_curso, "TOPE_DEL_ZIP", tamano)
    en_el_tope = cliente.get(ZIP, params=parametros)
    assert en_el_tope.status_code == 200 and en_el_tope.headers["content-type"] == "application/zip"
    assert len(en_el_tope.content) == tamano
    monkeypatch.setattr(resumen_curso, "TOPE_DEL_ZIP", tamano - 1)
    respuesta = cliente.get(ZIP, params=parametros)
    assert (respuesta.status_code, respuesta.json()) == (413, ZIP_GRANDE)
    assert respuesta.headers["content-type"].startswith("application/json") and "content-disposition" not in respuesta.headers


def test_fr_002_la_ruta_19_lee_en_solo_lectura_y_no_escribe(api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    _publicar_y_declarar(api, "450002", "410", 99000301)
    visto: dict[str, str] = {}
    real = r17.generar

    def espia(conexion: Any, carga_id: int, *args: Any, **kwargs: Any) -> Any:
        visto["solo_lectura"] = conexion.execute("SHOW transaction_read_only").fetchone()[0]
        visto["aislamiento"] = conexion.execute("SHOW transaction_isolation").fetchone()[0]
        return real(conexion, carga_id, *args, **kwargs)

    monkeypatch.setattr(r17, "generar", espia)
    cliente = api.sesion(A.COORDINACION)
    antes = api.conteos()
    assert cliente.get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"}).status_code == 200
    assert visto == {"solo_lectura": "on", "aislamiento": "repeatable read"}
    assert api.conteos() == antes


def test_fr_001_sin_periodo_la_ruta_19_usa_el_periodo_vigente(api: Any) -> None:
    _publicar_y_declarar(api, "450002", "410", 99000301)
    cliente = api.sesion(A.COORDINACION)
    sin_periodo = cliente.get(ZIP, params={"asignatura": "450002"})
    assert api.ajustes.periodo_vigente == A.PERIODO
    assert sin_periodo.headers["content-disposition"] == cliente.get(
        ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"}).headers["content-disposition"]
    assert sin_periodo.headers["content-disposition"].startswith(f'attachment; filename="R017_450002_{A.PERIODO}.zip"; ')
    assert _entradas(sin_periodo) == _entradas(cliente.get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"}))


def test_fr_007_la_descarga_deja_una_linea_con_evento_y_sin_datos_de_personas(
        api: Any, caplog: pytest.LogCaptureFixture) -> None:
    _publicar_y_declarar(api, "450002", "410", 99000301)
    _publicar_y_declarar(api, "450002", "411", 99000311, declarar=False)
    caplog.set_level(logging.INFO, logger="abet.api")
    assert api.sesion(A.COORDINACION).get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450002"}).status_code == 200
    [linea] = [r.getMessage() for r in caplog.records if "evento=descarga_r17" in r.getMessage()]
    for esperado in ("periodo=2026-2", "asignatura=450002", "incluidas=410", "omitidas=411,412"):
        assert esperado in linea.split(), (esperado, linea)
    assert "@" not in linea and not re.search(r"(?<![0-9])[0-9]{8}(?![0-9])", linea), linea
    # Un 409 no entrega ningún .zip, y no deja la línea de una descarga.
    caplog.clear()
    assert api.sesion(A.COORDINACION).get(ZIP, params={"periodo": A.PERIODO, "asignatura": "450010"}).status_code == 409
    assert "evento=descarga_r17" not in caplog.text
