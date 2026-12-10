"""Pasos de nivel_en_p3_y_constancia.feature (spec 020, US-224), ejecutables con pytest-bdd en español.

El .feature manda. El único escenario sin @delegado_a_vitest, el del aviso de puntaje, corre aquí contra la API real y una
base desechable propia del clúster de tests/cluster_desechable.py: el profesor sube una copia del export de la 410 con otro
encabezado en el PI 5.3 y la constancia de la respuesta trae el aviso con el texto nuevo. Los dos de la pantalla P3 y de
P4 los prueba Vitest en el Front.
"""

from __future__ import annotations

import re
import sys
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
A = sys.modules["api_de_prueba"]
FEATURE = "specs/020-textos-sin-ia/aceptacion/nivel_en_p3_y_constancia.feature"
BASE = "sintetico_20262_450002_410.xlsx"
CAMBIO = re.compile(r'una copia de "(?P<base>[^"]+)" cuya columna del PI (?P<pi>[0-9]\.[0-9]) declara "(?P<encabezado>[^"]+)"')


@scenario(FEATURE, "El aviso de puntaje llama niveles a los valores de 1 a 4")
def test_el_aviso_de_puntaje_llama_niveles_a_los_valores_de_1_a_4() -> None:
    """US-224, G4-065, con sus tres Ejemplos."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_020(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "0")
    ctx.api.cliente()


def copia_con_encabezado(ctx: Escenario, base: str, pi: str, encabezado: str) -> tuple[bytes, str]:
    """Copia del export con el encabezado de la columna del PI cambiado, sin tocar ninguna otra celda."""
    export = ctx.generador.leer_export(ctx.de_inventados(base))
    posiciones = [i for i, texto in enumerate(export.encabezado) if texto.startswith(f"{pi} [")]
    assert len(posiciones) == 1, (pi, export.encabezado)
    nuevo = tuple(encabezado.replace("\\|", "|") if i == posiciones[0] else texto
                  for i, texto in enumerate(export.encabezado))
    return bytes(ctx.generador.a_bytes(type(export)(**{**export.__dict__, "encabezado": nuevo}))), base


@given(parsers.re(r'(?P<que>una copia de "[^"]+" cuya columna del PI [0-9]\.[0-9] declara "[^"]+")'))
def _copia_con_otro_encabezado(ctx: Escenario, que: str) -> None:
    partes = CAMBIO.fullmatch(que)
    assert partes is not None, que
    ctx.archivo = copia_con_encabezado(ctx, partes["base"], partes["pi"], partes["encabezado"])


@when(parsers.re(r'el docente410@example\.invalid la sube a la 410 de 450002'))
def _sube_la_copia(ctx: Escenario) -> None:
    assert ctx.archivo is not None
    contenido, nombre = ctx.archivo
    respuesta = ctx.subir(A.DOCENTE_410, contenido, nombre, "410")
    assert respuesta.status_code == 201, respuesta.text
    assert ctx.cuerpo()["estado"] == "PUBLICADA", ctx.cuerpo()


@then(parsers.re(r'la constancia trae el aviso PUNTAJE_MAXIMO_DISTINTO del PI 5\.3 con el mensaje «(?P<mensaje>[^»]+)»'))
def _el_aviso(ctx: Escenario, mensaje: str) -> None:
    [aviso] = [a for a in ctx.cuerpo()["avisos"] if a["motivo"] == "PUNTAJE_MAXIMO_DISTINTO" and a["pi"] == "5.3"]
    assert aviso["mensaje"] == mensaje
    # Lo que no debe pasar: «notas», «la base» ni «1 puntos» en el aviso.
    assert "sus notas" not in aviso["mensaje"] and "la base" not in aviso["mensaje"] and "1 puntos" not in aviso["mensaje"]
