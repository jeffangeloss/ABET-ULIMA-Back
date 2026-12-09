"""Pasos de ingreso_orienta.feature (spec 018, T062 y T071, US-166).

El .feature manda. Los cuatro escenarios sin @delegado_a_vitest corren aquí con pytest-bdd contra la API real y una base
desechable propia del clúster de tests/cluster_desechable.py. Comprueban que la ruta del ingreso sigue sin distinguir una
cuenta sin contraseña de una desconocida (BR-ACCESO-04), que un token de enlace no sirve como contraseña y que el límite de
intentos no cambia (BR-ACCESO-05). Los dos escenarios del texto de P1 los cubre Vitest en el Front.

Tres pasos de este archivo dicen más que el paso compartido del conftest que también los reconoce, y pytest-bdd usa el del
archivo de la prueba antes que el del conftest: la cuenta sin contraseña con su enlace pendiente, el enlace usado de una
cuenta con su credencial y las dos respuestas con su cuerpo.
"""

from __future__ import annotations

import json
import secrets
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

from app import sesion

Escenario = Any
E = __import__("sys").modules["activacion_de_prueba"]
FEATURE = "specs/018-activacion-por-enlace/aceptacion/ingreso_orienta.feature"
CUENTA = "docente410@example.invalid"
PENDIENTE = "creado hace 1 hora, que vence en 7 días"


# Escenarios

@scenario(FEATURE, "Una cuenta sin contraseña no se distingue de una desconocida")
def test_una_cuenta_sin_contrasena_no_se_distingue_de_una_desconocida() -> None:
    """US-166, SC-044."""


@scenario(FEATURE, "Un enlace pendiente no abre sesión ni cambia el mensaje")
def test_un_enlace_pendiente_no_abre_sesion_ni_cambia_el_mensaje() -> None:
    """US-166, SC-044."""


@scenario(FEATURE, "Un token ya usado tampoco entra por el ingreso")
def test_un_token_ya_usado_tampoco_entra_por_el_ingreso() -> None:
    """US-166, SC-044."""


@scenario(FEATURE, "El límite de cinco fallos del ingreso no cambia")
def test_el_limite_de_cinco_fallos_del_ingreso_no_cambia() -> None:
    """US-166, SC-044."""


# Ayudas

def _fallos(ctx: Escenario, correo: str) -> int:
    """Filas de acceso.intento_fallido de ese correo, por el mismo HMAC que calcula la ruta del ingreso."""
    cuenta = sesion.hash_cuenta(ctx.api.ajustes.sesion_secreto, correo)
    return int(ctx.uno("SELECT count(*) FROM acceso.intento_fallido WHERE hash_cuenta = %s", cuenta))


def _ingresar(ctx: Escenario, correo: str, contrasena: str) -> None:
    """POST /api/sesion, con las filas de acceso.intento_fallido que ganó ese correo."""
    e = E.estado(ctx)
    antes = _fallos(ctx, correo)
    E.ingresar(ctx, correo, contrasena)
    e.setdefault("fallos_ganados", []).append(_fallos(ctx, correo) - antes)
    e["correo_del_ingreso"] = correo


# Dado

@given(parsers.re(r'la cuenta activa "(?P<correo>[^"]+)" sin fila en acceso\.credencial y con un enlace pendiente'
                  r"(?: de token (?P<nombre>T[0-9]))?"))
def _cuenta_sin_clave_con_enlace(ctx: Escenario, correo: str, nombre: str | None) -> None:
    E.armar_cuenta(ctx, correo, " con rol PROFESOR sin fila en acceso.credencial")
    E.enlace(ctx, correo, nombre or "T1", PENDIENTE)


@given(parsers.re(r"el enlace de (?P<nombre>T[0-9]) (?P<horas>usado hace .+, creado hace .+), de una cuenta con su credencial"))
def _enlace_usado_de_una_cuenta(ctx: Escenario, nombre: str, horas: str) -> None:
    E.armar_cuenta(ctx, CUENTA, " con rol PROFESOR y con credencial")
    E.enlace(ctx, CUENTA, nombre, horas)


# Cuando

@when(parsers.re(r"envía POST /api/sesion con ese correo y cualquier contraseña"))
def _con_ese_correo(ctx: Escenario) -> None:
    e = E.estado(ctx)
    e["cualquiera"] = f"Cualquiera-{secrets.token_urlsafe(12)}"
    _ingresar(ctx, e["cuenta"], e["cualquiera"])


@when(parsers.re(r'envía POST /api/sesion con "(?P<correo>[^"]+)" y la misma contraseña'))
def _con_otro_correo(ctx: Escenario, correo: str) -> None:
    _ingresar(ctx, correo, E.estado(ctx)["cualquiera"])


@when(parsers.re(r"envía POST /api/sesion con (?:ese correo|el correo de esa cuenta) y (?P<nombre>T[0-9]) como contraseña"))
def _token_como_contrasena(ctx: Escenario, nombre: str) -> None:
    _ingresar(ctx, E.estado(ctx)["cuenta"], E.token(ctx, nombre))


@when(parsers.re(r'se envía POST /api/sesion con "(?P<correo>[^"]+)" y una contraseña equivocada'))
def _contrasena_equivocada(ctx: Escenario, correo: str) -> None:
    _ingresar(ctx, correo, f"Equivocada-{secrets.token_urlsafe(12)}")


# Entonces

@then(parsers.re(r"las dos respuestas son (?P<codigo>[0-9]+) con (?P<cuerpo>\{.+\})"))
def _dos_responden_con_cuerpo(ctx: Escenario, codigo: str, cuerpo: str) -> None:
    respuestas = E.estado(ctx)["respuestas"][-2:]
    assert [r.status_code for r in respuestas] == [int(codigo)] * 2, [r.text for r in respuestas]
    assert all(r.json() == json.loads(cuerpo) for r in respuestas), [r.text for r in respuestas]


@then(parsers.re(r"las dos son idénticas en cuerpo y en cabeceras"))
def _identicas(ctx: Escenario) -> None:
    primera, segunda = E.estado(ctx)["respuestas"][-2:]
    assert primera.content == segunda.content
    assert sorted(primera.headers.multi_items()) == sorted(segunda.headers.multi_items())


@then(parsers.re(r"acceso\.intento_fallido gana 1 fila por cada una"))
def _gana_una_fila(ctx: Escenario) -> None:
    assert E.estado(ctx)["fallos_ganados"][-2:] == [1, 1]


@then(parsers.re(r"acceso\.intento_fallido sigue con (?P<n>[0-9]+) filas de esa cuenta"))
def _sigue_con_filas(ctx: Escenario, n: str) -> None:
    assert _fallos(ctx, E.estado(ctx)["correo_del_ingreso"]) == int(n)
