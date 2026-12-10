"""Pasos de cifras_con_su_unidad.feature (spec 020, US-223), ejecutables con pytest-bdd en español.

El .feature manda. El escenario de la tabla ampliada del R-17 corre aquí contra la API real y una base desechable propia del
clúster de tests/cluster_desechable.py, con la 410 de los datos sintéticos subida por su profesor y declarada. Los demás
escenarios, los de las pantallas P4 y P6, los prueba Vitest en el Front.

Las cifras «de antes del cambio» (SC-082) son las de la 410, que dan 7 de 11, 7 de 11 y 8 de 11 con 63,6 %, 63,6 % y 72,7 %
sobre el total, y salen de los niveles de db/pruebas/datos_sinteticos.sql contados a mano, sin la función del R-17.
"""

from __future__ import annotations

import io
import sys
from typing import Any

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
A = sys.modules["api_de_prueba"]
FEATURE = "specs/020-textos-sin-ia/aceptacion/cifras_con_su_unidad.feature"
HOJA = "Cursos de Carrera"
NOMBRE = "sintetico_20262_450002_410.xlsx"
# PI, niveles 1 a 4, logran de calificados y porcentaje sobre el total, de K29:Q31 antes del cambio.
CIFRAS_ANTES = [("5.1", 1, 3, 4, 3, "7 de 11", 0.636), ("5.2", 1, 3, 4, 3, "7 de 11", 0.636),
                ("5.3", 1, 2, 5, 3, "8 de 11", 0.727)]


@scenario(FEATURE, "La tabla ampliada del R-17 lleva los encabezados nuevos sin ensanchar sus columnas")
def test_la_tabla_ampliada_lleva_los_encabezados_nuevos_sin_ensanchar_sus_columnas() -> None:
    """US-223, G4-131, G4-132, FR-108 y SC-082."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_020(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "0")
    ctx.api.cliente()


@given(parsers.re(r'la 410 de 450002 publicada desde "(?P<nombre>[^"]+)" con su declaración completa'))
def _publicada_y_declarada(ctx: Escenario, nombre: str) -> None:
    respuesta = ctx.subir(A.DOCENTE_410, ctx.de_inventados(nombre), nombre, "410")
    assert respuesta.status_code == 201 and ctx.cuerpo()["estado"] == "PUBLICADA", respuesta.text
    ctx.declarada_antes_del_r17(ctx.carga_id)


@when(parsers.re(r'se genera su R-17'))
def _genera_el_r17(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(A.DOCENTE_410).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    ctx.extras["hoja"] = load_workbook(io.BytesIO(ctx.respuesta.content))[HOJA]


@then(parsers.re(r'la tabla ampliada lleva en P el encabezado «(?P<p>[^»]+)» y en Q «(?P<q>[^»]+)»'))
def _encabezados(ctx: Escenario, p: str, q: str) -> None:
    hoja = ctx.extras["hoja"]
    assert (hoja["P28"].value, hoja["Q28"].value) == (p, q)
    assert "Logran / calificados" not in [c.value for fila in hoja["K28:Q28"] for c in fila]


@then(parsers.re(r'las columnas M a O miden (?P<corto>[0-9]+) caracteres de ancho, P mide (?P<p>[0-9]+) y Q mide (?P<q>[0-9]+)'))
def _anchos(ctx: Escenario, corto: str, p: str, q: str) -> None:
    hoja = ctx.extras["hoja"]
    assert [hoja.column_dimensions[c].width for c in "MNOPQ"] == [int(corto)] * 3 + [int(p), int(q)]


@then(parsers.re(r'los encabezados de M a Q se ajustan en varias líneas y su fila tiene el alto para mostrarlos enteros'))
def _ajuste_y_alto(ctx: Escenario) -> None:
    hoja = ctx.extras["hoja"]
    assert all(hoja[f"{c}28"].alignment.wrap_text for c in "MNOPQ")
    # El encabezado de P mide 66 caracteres en una columna de 23, y el de Q mide 27 en una de 19, así que la fila necesita
    # al menos tres líneas de 15 puntos, y la dimensión ya no queda en su valor por omisión.
    assert hoja.row_dimensions[28].height is not None and hoja.row_dimensions[28].height >= 3 * 15


@then(parsers.re(r'las cifras de la tabla son las mismas que antes del cambio, celda por celda'))
def _mismas_cifras(ctx: Escenario) -> None:
    hoja = ctx.extras["hoja"]
    obtenidas = [tuple(hoja.cell(fila, columna).value for columna in range(11, 18)) for fila in (29, 30, 31)]
    for obtenida, esperada in zip(obtenidas, CIFRAS_ANTES, strict=True):
        assert obtenida[:6] == esperada[:6]
        assert obtenida[6] == pytest.approx(esperada[6], abs=0.0005)
