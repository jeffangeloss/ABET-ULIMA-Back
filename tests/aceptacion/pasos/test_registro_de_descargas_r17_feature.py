"""Pasos de registro_de_descargas_r17.feature (US-335 de la spec 025, T735), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta y con la tabla abet.descarga de la base desechable del escenario,
y los esperados van escritos a mano desde el .feature. Los pasos compartidos viven en pasos_descargas_025.py.
"""

from __future__ import annotations

from pytest_bdd import scenario

from .pasos_descargas_025 import *  # noqa: F403  (los pasos compartidos se registran por este import)

FEATURE = "specs/025-mi-siguiente-paso/aceptacion/registro_de_descargas_r17.feature"


@scenario(FEATURE, "Una descarga entregada del R-17 deja una fila con la declaración vigente")
def test_una_descarga_entregada_del_r_17_deja_una_fila_con_la_declaracion_vigente() -> None:
    """US-335, escenario 1."""


@scenario(FEATURE, "Una descarga por SO deja el SO en la fila")
def test_una_descarga_por_so_deja_el_so_en_la_fila() -> None:
    """US-335, escenario 2."""


@scenario(FEATURE, "Una descarga rechazada no deja fila")
def test_una_descarga_rechazada_no_deja_fila() -> None:
    """US-335, esquema del escenario con tres ejemplos."""


@scenario(FEATURE, "Si la fila no se puede escribir la descarga responde 500 sin archivo")
def test_si_la_fila_no_se_puede_escribir_la_descarga_responde_500_sin_archivo() -> None:
    """US-335, escenario 3."""


@scenario(FEATURE, "El registro no guarda datos de estudiantes ni el archivo")
def test_el_registro_no_guarda_datos_de_estudiantes_ni_el_archivo() -> None:
    """US-335, escenario 4."""


@scenario(FEATURE, "El rol de la aplicación solo inserta y lee descargas")
def test_el_rol_de_la_aplicacion_solo_inserta_y_lee_descargas() -> None:
    """US-335, escenario 5."""
