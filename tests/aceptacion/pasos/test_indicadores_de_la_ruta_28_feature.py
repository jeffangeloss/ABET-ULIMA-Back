"""Pasos de indicadores_de_la_ruta_28.feature (US-344 de la spec 026, T784, T785 y T787), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba contra la respuesta de la API real, con la base desechable de la spec 011 y el mundo de
tests/cargas_de_prueba.mundo_026(). Las descripciones esperadas se leen del catálogo con una consulta propia de la prueba y no de la
función que se prueba. Todo es inventado, con cuentas de example.invalid.
"""

from __future__ import annotations

import sys

import pytest
from pytest_bdd import given, scenario, then, when

from app.rutas import tablero

from .escenarios_011 import api_011, base, plantilla_011  # noqa: F401  (fixtures)

pytestmark = pytest.mark.base
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/026-tablero-por-rol/aceptacion/indicadores_de_la_ruta_28.feature"
RUTA = "/api/tablero"
CORREO = "coordinacion.cursos@example.invalid"
MENSAJE_413 = "El tablero supera el tamaño que el servidor puede entregar."
CLAVES_DE_UN_INDICADOR = {"carrera", "so", "pi", "so_descripcion", "pi_descripcion"}


@scenario(FEATURE, "Cada indicador trae su descripción una sola vez")
def test_cada_indicador_trae_su_descripcion_una_sola_vez() -> None:
    """US-344, escenario 1."""


@scenario(FEATURE, "El mismo código de PI en dos carreras trae dos descripciones")
def test_el_mismo_codigo_de_pi_en_dos_carreras_trae_dos_descripciones() -> None:
    """US-344, escenario 2."""


@scenario(FEATURE, "Cada fila nombra su indicador por posición")
def test_cada_fila_nombra_su_indicador_por_posicion() -> None:
    """US-344, escenario 3."""


@scenario(FEATURE, "Una respuesta por encima del tope de tamaño responde 413")
def test_una_respuesta_por_encima_del_tope_de_tamano_responde_413() -> None:
    """US-344, escenario 4."""


@scenario(FEATURE, "Las entradas de indicadores traen solo las claves de su lista cerrada")
def test_las_entradas_traen_solo_las_claves_de_su_lista_cerrada() -> None:
    """US-344, escenario 5."""


@pytest.fixture
def caso(api_011):  # noqa: F811
    return {"api": api_011, "mundo": None, "respuesta": None, "cliente": None}


def cuerpo(caso):
    assert caso["respuesta"].status_code == 200, caso["respuesta"].text
    return caso["respuesta"].json()


def descripciones(caso, version, pi):
    """so_descripcion y pi_descripcion del catálogo para el PI, leídas de abet.so y abet.pi por la propia prueba."""
    return caso["api"].dueno.execute(
        "SELECT s.descripcion, p.descripcion FROM abet.pi p JOIN abet.catalogo_version cv USING (catalogo_version_id)"
        " JOIN abet.so s ON s.so_id = p.so_id WHERE cv.codigo = %s AND p.codigo = %s", (version, pi)).fetchone()


def entrada(caso, carrera, pi):
    version = {"AMB": "AMB-2026", "IND": "IND-2026"}[carrera]
    so_descripcion, pi_descripcion = descripciones(caso, version, pi)
    return {"carrera": carrera, "so": 4, "pi": pi, "so_descripcion": so_descripcion, "pi_descripcion": pi_descripcion}


# Antecedentes

@given("la sección 701 de 999101 «Química General» de Ambiental y la 801 de 999103 «Física I» de Industrial, ambas de 2026-1 con carga PUBLICADA")
def las_dos_secciones(caso):
    caso["mundo"] = C.mundo_026(caso["api"].dueno)
    cargas = {(c, n, e) for c, n, e in caso["api"].dueno.execute(
        "SELECT a.codigo, s.numero, c.estado FROM abet.carga c JOIN abet.seccion s USING (seccion_id)"
        " JOIN abet.periodo pe USING (periodo_id) JOIN abet.asignatura a USING (asignatura_id)"
        " WHERE pe.codigo = '2026-1' AND a.codigo IN ('999101', '999103') AND s.numero IN ('701', '801')")}
    assert cargas == {("999101", "701", "PUBLICADA"), ("999103", "801", "PUBLICADA")}


@given("las dos miden el PI 4.1 del SO 4, cada una con la descripción de su catálogo")
def miden_el_pi_41(caso):
    medidos = {(a, c, so, pi) for a, c, so, pi in caso["api"].dueno.execute(
        "SELECT a.codigo, cv.codigo, s.numero, p.codigo FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
        " JOIN abet.periodo pe USING (periodo_id) JOIN abet.catalogo_version cv USING (catalogo_version_id)"
        " JOIN abet.so s USING (so_id) JOIN abet.pi p USING (pi_id)"
        " WHERE pe.codigo = '2026-1' AND a.codigo IN ('999101', '999103') AND p.codigo = '4.1'")}
    assert medidos == {("999101", "AMB-2026", 4, "4.1"), ("999103", "IND-2026", 4, "4.1")}
    # lo que cada catálogo dice del PI 4.1 es distinto, así que una descripción compartida no pasaría por la de la otra carrera
    assert descripciones(caso, "AMB-2026", "4.1")[1] != descripciones(caso, "IND-2026", "4.1")[1]


@given("coordinacion.cursos@example.invalid coordina los cursos 999101 y 999103 en 2026-1, así que recibe las filas de las dos carreras")
def coordinacion_de_los_dos_cursos(caso):
    C.coordinar_en_026(caso["api"].dueno, CORREO, "999101", "999103")
    caso["cliente"] = caso["api"].sesion(CORREO)
    previa = caso["cliente"].get(RUTA)
    assert previa.status_code == 200
    assert {f["carrera"] for f in previa.json()["filas"]} == {"AMB", "IND"}


@given("el tope del cuerpo serializado bajado en la prueba a la mitad del tamaño de esta misma respuesta")
def tope_bajado(caso, monkeypatch):
    tamano = len(caso["cliente"].get(RUTA).content)
    assert 0 < tamano < tablero.TOPE_DE_BYTES  # la respuesta cabe en el tope real, y el tope bajado la deja afuera
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", tamano // 2)


# Cuando

@when("coordinacion.cursos@example.invalid pide GET /api/tablero")
def pide_el_tablero(caso):
    caso["respuesta"] = caso["cliente"].get(RUTA)


# Entonces

@then("«indicadores» trae una entrada por combinación de carrera de la carga, versión de catálogo, SO y PI")
def una_entrada_por_combinacion(caso):
    # Cada catálogo de este mundo tiene una sola versión vigente en 2026-1, así que la combinación se ve como carrera, SO y PI.
    # Hay tres: AMB 4.1 y 4.2 de 999101 e IND 4.1 de 999103, en ese orden estable (carrera, SO y PI).
    assert cuerpo(caso)["indicadores"] == [entrada(caso, "AMB", "4.1"), entrada(caso, "AMB", "4.2"), entrada(caso, "IND", "4.1")]


@then("cada entrada trae «so_descripcion» y «pi_descripcion» una sola vez aunque el PI 4.1 aparezca en varias filas")
def descripcion_una_sola_vez(caso):
    datos = cuerpo(caso)
    en_filas = [f for f in datos["filas"] if (f["carrera"], f["pi"]) == ("AMB", "4.1")]
    assert len(en_filas) == 3  # la 701, la 702 y la 703 miden el PI 4.1 de Ambiental
    assert len({f["indicador"] for f in en_filas}) == 1
    assert len([i for i in datos["indicadores"] if (i["carrera"], i["pi"]) == ("AMB", "4.1")]) == 1
    claves = [(i["carrera"], i["so"], i["pi"]) for i in datos["indicadores"]]
    assert len(claves) == len(set(claves))
    assert all(i["so_descripcion"] and i["pi_descripcion"] for i in datos["indicadores"])


@then("«indicadores» trae dos entradas del PI 4.1, una de Ambiental y otra de Industrial")
def dos_entradas_del_pi_41(caso):
    del_41 = [i for i in cuerpo(caso)["indicadores"] if i["pi"] == "4.1"]
    assert [i["carrera"] for i in del_41] == ["AMB", "IND"]


@then("la «pi_descripcion» de cada una es la de su catálogo y no la de la otra")
def descripcion_de_su_catalogo(caso):
    por_carrera = {i["carrera"]: i for i in cuerpo(caso)["indicadores"] if i["pi"] == "4.1"}
    amb, ind = descripciones(caso, "AMB-2026", "4.1")[1], descripciones(caso, "IND-2026", "4.1")[1]
    assert (por_carrera["AMB"]["pi_descripcion"], por_carrera["IND"]["pi_descripcion"]) == (amb, ind)
    assert por_carrera["AMB"]["pi_descripcion"] != ind and por_carrera["IND"]["pi_descripcion"] != amb
    assert por_carrera["AMB"]["so_descripcion"] == descripciones(caso, "AMB-2026", "4.1")[0]
    assert por_carrera["IND"]["so_descripcion"] == descripciones(caso, "IND-2026", "4.1")[0]


@then("el campo «indicador» de cada fila es la posición de su entrada en «indicadores»")
def indicador_por_posicion(caso):
    datos = cuerpo(caso)
    assert len(datos["filas"]) == 7  # 3 secciones de Ambiental con 2 PI y la 801 de Industrial con 1
    for fila in datos["filas"]:
        assert isinstance(fila["indicador"], int) and not isinstance(fila["indicador"], bool)
        assert 0 <= fila["indicador"] < len(datos["indicadores"])
    assert sorted({f["indicador"] for f in datos["filas"]}) == [0, 1, 2]


@then("la entrada de esa posición tiene la carrera, el SO y el PI de la fila")
def entrada_de_la_fila(caso):
    datos = cuerpo(caso)
    for fila in datos["filas"]:
        i = datos["indicadores"][fila["indicador"]]
        assert (i["carrera"], i["so"], i["pi"]) == (fila["carrera"], fila["so"], fila["pi"])


@then("la respuesta es 413")
def respuesta_413(caso):
    assert caso["respuesta"].status_code == 413


@then("el mensaje es «El tablero supera el tamaño que el servidor puede entregar.»")
def mensaje_413(caso):
    assert caso["respuesta"].json() == {"detail": MENSAJE_413}
    assert "indicadores" not in caso["respuesta"].text and "filas" not in caso["respuesta"].text


@then("cada entrada de «indicadores» trae solo carrera, so, pi, so_descripcion y pi_descripcion")
def claves_cerradas(caso):
    indicadores = cuerpo(caso)["indicadores"]
    assert indicadores
    for i in indicadores:
        assert i.keys() == CLAVES_DE_UN_INDICADOR


@then("la respuesta no se guarda en la caché")
def sin_cache(caso):
    assert caso["respuesta"].status_code == 200
    assert caso["respuesta"].headers["Cache-Control"] == "no-store"
