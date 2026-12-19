"""Pasos de lo_descargado.feature (US-337 de la spec 025, T735), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta y con la tabla abet.descarga de la base desechable del escenario,
y los esperados van escritos a mano desde el .feature. Los pasos compartidos viven en pasos_descargas_025.py.
"""

from __future__ import annotations

from pytest_bdd import scenario

from .pasos_descargas_025 import *  # noqa: F403  (los pasos compartidos se registran por este import)

FEATURE = "specs/025-mi-siguiente-paso/aceptacion/lo_descargado.feature"


@scenario(FEATURE, "Descargar la declaración vigente enciende descargado")
def test_descargar_la_declaracion_vigente_enciende_descargado() -> None:
    """US-337, escenario 1."""


@scenario(FEATURE, "Declarar otra vez apaga descargado")
def test_declarar_otra_vez_apaga_descargado() -> None:
    """US-337, escenario 2."""


@scenario(FEATURE, "La descarga de otra cuenta no cuenta")
def test_la_descarga_de_otra_cuenta_no_cuenta() -> None:
    """US-337, escenario 3."""


@scenario(FEATURE, "La ruta 29 dice si la cuenta descargó el R-18 vigente")
def test_la_ruta_29_dice_si_la_cuenta_descargo_el_r_18_vigente() -> None:
    """US-337, escenario 4."""


@scenario(FEATURE, "Un R-17 sin declarar no está descargado")
def test_un_r_17_sin_declarar_no_esta_descargado() -> None:
    """US-337, escenario 5."""


@scenario(FEATURE, "La ruta 4 dice si una carga con más PI que la plantilla está declarada")
def test_la_ruta_4_dice_si_una_carga_con_mas_pi_que_la_plantilla_esta_declarada() -> None:
    """US-337, escenario 6."""


@scenario(FEATURE, "Una carga con más PI que la plantilla y sin declarar trae declarada falso")
def test_una_carga_con_mas_pi_que_la_plantilla_y_sin_declarar_trae_declarada_falso() -> None:
    """US-337, escenario 7."""


@scenario(FEATURE, "La ruta 17 dice lo descargado por la cuenta de la sesión")
def test_la_ruta_17_dice_lo_descargado_por_la_cuenta_de_la_sesion() -> None:
    """US-337, escenario 8."""
