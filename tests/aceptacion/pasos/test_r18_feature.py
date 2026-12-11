"""Pasos de r18_descarga.feature (spec 016, US-129): los escenarios del 403 y de los 422 de la ruta 22 GET /api/resumen-curso/r18.xlsx.

El .feature manda. Cada escenario trabaja en una copia de la base desechable de la spec 016 (variante «doble_rol» de conftest.py), en el
clúster desechable de tests/cluster_desechable.py y nunca en localhost:5432.

Cambio del 2026-12-10 (spec 022, T346). La ruta 22 entrega el R-18 oficial, y los otros seis escenarios de r18_descarga.feature, los
catorce de r18_hojas.feature y los cinco de r18_acciones_con_categorias.feature (spec 017) se retiraron con su .feature. Sus pasos, que
armaban el libro propuesto de seis hojas, salieron de este módulo, y el libro oficial lo prueban los módulos de la spec 022
(test_r18_descarga_oficial_feature.py, test_r18_hojas_oficiales_feature.py, test_r18_marcas_y_constancia_feature.py y
test_r18_resumen_por_categorias_feature.py). Aquí quedan los dos escenarios que no cambian: el profesor recibe 403 antes de que la API lea
una sección, y un pedido mal formado de la coordinación recibe 422 después del 403.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import pytest
from pytest_bdd import parsers, scenario, then, when

from app import permisos
from app.configuracion import ASIGNATURA_MAL_FORMADA, PERIODO_MAL_FORMADO

Escenario = Any
C = sys.modules["cargas_de_prueba"]
DESCARGA = "specs/016-r18-y-doble-rol/aceptacion/r18_descarga.feature"
RUTA = "/api/resumen-curso/r18.xlsx"
PERIODO = "2026-2"


@pytest.fixture(autouse=True)
def _base_r18(ctx: Escenario, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    """La base y la API de cada escenario, el espía de secciones_visibles y la captura del registro abet.api."""
    ctx.crear_base("doble_rol")
    ctx.configurar_api(PERIODO, C.BORRADOR, "0")
    ctx.extras["secciones_visibles"] = 0
    real = permisos.secciones_visibles

    def espia(*argumentos: Any, **opciones: Any) -> Any:
        ctx.extras["secciones_visibles"] += 1
        return real(*argumentos, **opciones)

    monkeypatch.setattr(permisos, "secciones_visibles", espia)
    caplog.set_level(logging.INFO, logger="abet.api")
    ctx.extras["caplog"] = caplog


@scenario(DESCARGA, "Un PROFESOR pide el R-18 y recibe 403 sin que la API lea ninguna sección")
def test_un_profesor_pide_el_r18_y_recibe_403() -> None:
    """T033."""


@scenario(DESCARGA, "Un pedido mal formado de la coordinación responde 422 después del 403")
def test_un_pedido_mal_formado_responde_422_despues_del_403() -> None:
    """T033."""


@when(parsers.re(r'pide GET /api/resumen-curso/r18\.xlsx con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def _pide_el_r18(ctx: Escenario, periodo: str, asignatura: str) -> None:
    # Una asignatura vacía se envía vacía, como lo dice el último caso del esquema.
    parametros = {"periodo": periodo, "asignatura": asignatura}
    ctx.respuesta = ctx.sesion(ctx.extras["con_sesion"]).get(RUTA, params=parametros)


@then(parsers.re(r'la respuesta es 403 con el código SOLO_COORDINACION y el detail «(?P<detail>[^»]+)»'))
def _es_403(ctx: Escenario, detail: str) -> None:
    assert ctx.respuesta.status_code == 403 and ctx.respuesta.json() == {"detail": detail}
    assert detail == permisos.SOLO_COORDINACION
    assert ctx.respuesta.headers["cache-control"] == "no-store" and "content-disposition" not in ctx.respuesta.headers


@then(parsers.re(r'la API no llama a permisos\.secciones_visibles'))
def _no_llama_a_secciones_visibles(ctx: Escenario) -> None:
    assert ctx.extras["secciones_visibles"] == 0
    assert "evento=descarga_r18" not in ctx.extras["caplog"].text


@then(parsers.re(r'la respuesta es 422 con el código (?P<codigo>PERIODO_MAL_FORMADO|ASIGNATURA_MAL_FORMADA)'))
def _es_422(ctx: Escenario, codigo: str) -> None:
    esperado = {"PERIODO_MAL_FORMADO": PERIODO_MAL_FORMADO, "ASIGNATURA_MAL_FORMADA": ASIGNATURA_MAL_FORMADA}[codigo]
    assert ctx.respuesta.status_code == 422 and ctx.respuesta.json() == {"detail": esperado}
