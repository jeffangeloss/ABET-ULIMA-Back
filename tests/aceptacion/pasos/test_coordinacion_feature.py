"""Pasos de coordinacion.feature (spec 020, US-230), ejecutables con pytest-bdd en español.

El .feature manda. Los dos escenarios sin @delegado_a_vitest corren aquí contra la ruta 22 de la API real y una base
desechable propia del clúster de tests/cluster_desechable.py. Los demás los prueba Vitest en el Front.

Las ayudas para sembrar cargas y pedir el libro son las de test_r18_feature.py (spec 016), que este módulo carga por su
ruta, porque tests/ no es un paquete, sin enlazar ninguno de sus escenarios.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from app.rutas import resumen_curso

Escenario = Any
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/020-textos-sin-ia/aceptacion/coordinacion.feature"
PERIODO = "2026-2"
DETAIL_409 = "El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18 propuesto."


def _r18() -> ModuleType:
    """test_r18_feature.py cargado por su ruta, para reutilizar publicar(), pedir() y las lecturas de la Constancia."""
    if "pasos_r18_de_la_spec_016" not in sys.modules:
        ruta = Path(__file__).with_name("test_r18_feature.py")
        especificacion = importlib.util.spec_from_file_location("pasos_r18_de_la_spec_016", ruta)
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["pasos_r18_de_la_spec_016"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["pasos_r18_de_la_spec_016"]


@scenario(FEATURE, "El R-18 propuesto de un curso de varias carreras responde 409 con el sistema como sujeto")
def test_el_r18_de_varias_carreras_responde_409_con_el_sistema_como_sujeto() -> None:
    """US-230, G4-015."""


@scenario(FEATURE, "La hoja Constancia del R-18 dice el origen y los motivos con palabras")
def test_la_constancia_del_r18_dice_el_origen_y_los_motivos_con_palabras() -> None:
    """US-230, G4-177, G4-224 y G4-225."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_020(ctx: Escenario) -> None:
    ctx.crear_base("doble_rol")
    ctx.configurar_api(PERIODO, C.BORRADOR, "0")
    ctx.extras["secciones_visibles"] = 0


# Dado

@given(parsers.re(r'que 450002 tiene en 2026-2 una carga PUBLICADA de AMB y otra de una segunda carrera inventada'))
def _dos_carreras(ctx: Escenario) -> None:
    _r18()._dos_carreras(ctx)


@given(parsers.re(r'que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y declaración, la 411 sin carga y la 412 '
                  r'con carga PUBLICADA sin declaración'))
def _con_omisiones(ctx: Escenario) -> None:
    _r18()._con_omisiones(ctx)


# Cuando

@when(parsers.re(r'pide GET /api/resumen-curso/r18\.xlsx con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def _pide_el_r18(ctx: Escenario, periodo: str, asignatura: str) -> None:
    _r18().pedir(ctx, periodo, asignatura)


@when(parsers.re(r'la coordinación descarga el R-18 de 450002'))
def _descarga(ctx: Escenario) -> None:
    modulo = _r18()
    modulo._cuenta(ctx, modulo.DIRECCION)
    assert modulo.pedir(ctx, PERIODO, "450002").status_code == 200, ctx.respuesta.text


# Entonces

@then(parsers.re(r'la respuesta es 409 con el código CURSO_DE_VARIAS_CARRERAS y el detail «(?P<detail>[^»]+)»'))
def _es_409(ctx: Escenario, detail: str) -> None:
    assert ctx.respuesta.status_code == 409, ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": detail} and resumen_curso.CURSO_DE_VARIAS_CARRERAS == detail == DETAIL_409
    # Lo que no debe pasar: la frase retirada, con el documento como sujeto, ni un archivo adjunto.
    assert "el R-18 propuesto no las mezcla" not in ctx.respuesta.text
    assert "content-disposition" not in ctx.respuesta.headers


def _pares_de_la_constancia(ctx: Escenario) -> dict[str, Any]:
    hoja = _r18().libro(ctx)["Constancia"]
    return {fila[0]: fila[1] for fila in hoja.iter_rows(values_only=True) if fila[0] is not None}


@then(parsers.re(r'la fila «Origen de las cifras» de «Constancia» dice «(?P<texto>[^»]+)»'))
def _origen(ctx: Escenario, texto: str) -> None:
    assert _pares_de_la_constancia(ctx)["Origen de las cifras"] == texto


@then(parsers.re(r'«Constancia» anota la 411 con «(?P<uno>[^»]+)» y la 412 con «(?P<otro>[^»]+)»'))
def _motivos(ctx: Escenario, uno: str, otro: str) -> None:
    filas = {f["Sección"]: f for f in _r18().filas_de_constancia(_r18().libro(ctx))}
    assert filas["411"]["Motivo"] == uno and filas["411"]["Carga"] is None
    assert filas["412"]["Motivo"] == otro and filas["412"]["Carga"] == ctx.extras["cargas"]["412"]


@then(parsers.re(r'la fila de la 410 sigue con su carga_id, la carrera de la carga y el código de su conjunto de reglas'))
def _fila_de_la_410(ctx: Escenario) -> None:
    fila = {f["Sección"]: f for f in _r18().filas_de_constancia(_r18().libro(ctx))}["410"]
    assert fila["Carga"] == ctx.extras["cargas"]["410"]
    assert fila["Carrera"] == "AMB" and fila["Conjunto de reglas"] == C.BORRADOR and fila["Motivo"] is None


@then(parsers.re(r'ninguna celda de «Constancia» dice abet\.v_r17_por_pi, SIN_CARGA_PUBLICADA ni DECLARACION_PENDIENTE'))
def _sin_claves_internas(ctx: Escenario) -> None:
    textos = [str(v) for h, v in _r18().valores(_r18().libro(ctx)) if h == "Constancia"]
    for retirada in ("abet.v_r17_por_pi", "SIN_CARGA_PUBLICADA", "DECLARACION_PENDIENTE"):
        assert not [t for t in textos if retirada in t], retirada
