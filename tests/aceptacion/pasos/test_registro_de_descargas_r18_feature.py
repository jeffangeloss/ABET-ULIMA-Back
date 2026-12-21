"""Pasos de registro_de_descargas_r18.feature (US-336 de la spec 025, T735), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta y con la tabla abet.descarga de la base desechable del escenario,
y los esperados van escritos a mano desde el .feature. Los pasos compartidos viven en pasos_descargas_025.py.
"""

from __future__ import annotations

from pytest_bdd import scenario

from .pasos_descargas_025 import *  # noqa: F403  (los pasos compartidos se registran por este import)

FEATURE = "specs/025-mi-siguiente-paso/aceptacion/registro_de_descargas_r18.feature"


@scenario(FEATURE, "Una descarga entregada del R-18 deja una fila con la declaración vigente del análisis")
def test_una_descarga_entregada_del_r_18_deja_una_fila_con_la_declaracion_vigente_del_ana() -> None:
    """US-336, escenario 1."""


@scenario(FEATURE, "Un R-18 rechazado no deja fila")
def test_un_r_18_rechazado_no_deja_fila() -> None:
    """US-336, escenario 2."""


@scenario(FEATURE, "El .zip de la ruta 19 no deja fila")
def test_el_zip_de_la_ruta_19_no_deja_fila() -> None:
    """US-336, escenario 3."""
