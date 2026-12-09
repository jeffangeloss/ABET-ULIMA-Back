"""Pasos de reemplazo.feature (spec 018, T033, US-165).

El .feature manda. Los 7 escenarios sin @delegado_a_vitest corren aquí con pytest-bdd contra la API real y una base desechable propia
del clúster de tests/cluster_desechable.py. El de la pantalla P11 lo cubre Vitest en el Front.
"""

from __future__ import annotations

import re
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
E = __import__("sys").modules["activacion_de_prueba"]
CARPETA = "specs/018-activacion-por-enlace/aceptacion"
FEATURE = f"{CARPETA}/reemplazo.feature"


# Escenarios

@scenario(FEATURE, "El enlace reemplaza la contraseña y cierra las sesiones anteriores")
def test_el_enlace_reemplaza_la_contrasena_y_cierra_las_sesiones_anteriores() -> None:
    """US-165, SC-043."""


@scenario(FEATURE, "La contraseña vieja deja de servir y la nueva sirve")
def test_la_contrasena_vieja_deja_de_servir_y_la_nueva_sirve() -> None:
    """US-165, SC-043."""


@scenario(FEATURE, "Mientras nadie use el enlace la contraseña vieja sigue sirviendo")
def test_mientras_nadie_use_el_enlace_la_contrasena_vieja_sigue_sirviendo() -> None:
    """US-165, SC-043."""


@scenario(FEATURE, "Un enlace vencido no cambia la contraseña vieja")
def test_un_enlace_vencido_no_cambia_la_contrasena_vieja() -> None:
    """US-165, SC-043."""


@scenario(FEATURE, "Un enlace no toca la contraseña ni las sesiones de otra cuenta")
def test_un_enlace_no_toca_la_contrasena_ni_las_sesiones_de_otra_cuenta() -> None:
    """US-165, SC-043."""


@scenario(FEATURE, "La respuesta no revela si la cuenta ya tenía contraseña")
def test_la_respuesta_no_revela_si_la_cuenta_ya_tenia_contrasena() -> None:
    """US-165, SC-043."""


@scenario(FEATURE, "La cuenta COORDINADOR con contraseña asignada también la reemplaza")
def test_la_cuenta_coordinador_con_contrasena_asignada_tambien_la_reemplaza() -> None:
    """US-165, SC-043."""


# Pasos propios

@given(parsers.re(r'la contraseña "(?P<clave>[^"]+)" de esa cuenta'))
def _clave_de_esa_cuenta(ctx: Escenario, clave: str) -> None:
    # HC0 es el hash Argon2id de la contraseña asignada. El actualizado_en de la credencial no cambia.
    e = E.estado(ctx)
    hash_clave = E.PasswordHasher().hash(clave)
    e["hc"]["HC0"] = hash_clave
    ctx.api.dueno.execute("UPDATE acceso.credencial SET hash_clave = %s WHERE usuario_id = %s",
                          (hash_clave, E.usuario_id(ctx, e["cuenta"])))


@given(parsers.re(r"una sesión vigente de esa cuenta abierta hace 1 hora"))
def _sesion_de_esa_cuenta(ctx: Escenario) -> None:
    # ck_sesion_vigencia limita la vida de una sesión a 12 horas, así que los Antecedentes la abren hace 1 hora
    # (cambio del 2026-12-09 en reemplazo.feature).
    e = E.estado(ctx)
    token = E.secrets.token_urlsafe(32)
    ctx.api.dueno.execute(
        "INSERT INTO acceso.sesion (usuario_id, hash_token, creada_en, expira_en)"
        " VALUES (%s, %s, now() - interval '1 hour', now() + interval '11 hours')",
        (E.usuario_id(ctx, e["cuenta"]), E.hash_de(token)))
    e["sesiones"].setdefault(e["cuenta"], []).append(token)


@given(parsers.re(r"el reemplazo anterior terminado y la sesión cerrada con DELETE /api/sesion"))
def _reemplazo_terminado(ctx: Escenario) -> None:
    respuesta = E.enviar(ctx, E.ACTIVACION, {"token": E.token(ctx, "T1"), "contrasena": E.CLAVE})
    assert respuesta.status_code == 200, respuesta.text
    assert E.cerrar_sesion(ctx).status_code == 204


@when(parsers.re(r'envía POST /api/sesion con "(?P<correo>[^"]+)" y "(?P<clave>[^"]+)"'))
def _ingresa_con(ctx: Escenario, correo: str, clave: str) -> None:
    E.ingresar(ctx, correo, clave)


@then(parsers.re(r'con la contraseña nueva responde 200 con (?P<cuerpo>\{.+\})'))
def _con_la_nueva_responde(ctx: Escenario, cuerpo: str) -> None:
    respuesta = E.ingresar(ctx, E.estado(ctx)["cuenta"], E.CLAVE)
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == __import__("json").loads(cuerpo)


@when(parsers.re(r"se activa con T1 y con T2, las dos con la contraseña nueva"))
def _activa_las_dos(ctx: Escenario) -> None:
    for nombre in ("T1", "T2"):
        E.enviar(ctx, E.ACTIVACION, {"token": E.token(ctx, nombre), "contrasena": E.CLAVE}, con=ctx.api.cliente())


@then(parsers.re(r"las dos fijan las mismas cookies con los mismos atributos"))
def _mismas_cookies(ctx: Escenario) -> None:
    primera, segunda = (E.atributos_de_las_cookies(r) for r in E.estado(ctx)["respuestas"][-2:])
    assert set(primera) == {"abet_sesion", "abet_hay_sesion"}
    assert primera == segunda


@then(parsers.re(r"acceso\.credencial tiene 1 fila de ese usuario con un hash_clave distinto de HC0 y actualizado_en de hace "
                 r"menos de un minuto"))
def _credencial_reemplazada(ctx: Escenario) -> None:
    filas = ctx.filas("SELECT hash_clave, clock_timestamp() - actualizado_en < interval '1 minute'"
                      " FROM acceso.credencial WHERE usuario_id = %s", E.usuario_id(ctx, E.estado(ctx)["cuenta"]))
    assert len(filas) == 1
    assert filas[0][0] != E.estado(ctx)["hc"]["HC0"] and filas[0][0].startswith("$argon2id$") and filas[0][1]


@then(parsers.re(r"la sesión anterior (?:de esa cuenta )?queda (?:con expira_en menor o igual que la hora de la base|vencida)"))
def _sesion_anterior_vencida(ctx: Escenario) -> None:
    assert E.vencidas(ctx, E.estado(ctx)["cuenta"]) == 1


@then(parsers.re(r"existe 1 sesión nueva vigente de ese usuario"))
def _una_sesion_vigente(ctx: Escenario) -> None:
    assert E.vigentes(ctx, E.estado(ctx)["cuenta"]) == 1


@then(parsers.re(r"la sesión vigente sigue abierta"))
def _sesion_sigue_abierta(ctx: Escenario) -> None:
    assert E.vigentes(ctx, E.estado(ctx)["cuenta"]) == 1 and E.vencidas(ctx, E.estado(ctx)["cuenta"]) == 0


@then(parsers.re(r"la credencial conserva HC0"))
def _conserva_hc0(ctx: Escenario) -> None:
    assert ctx.uno("SELECT hash_clave FROM acceso.credencial WHERE usuario_id = %s",
                   E.usuario_id(ctx, E.estado(ctx)["cuenta"])) == E.estado(ctx)["hc"]["HC0"]


@then(parsers.re(r'la credencial de "(?P<correo>[^"]+)" sigue siendo HC9'))
def _sigue_siendo_hc9(ctx: Escenario, correo: str) -> None:
    assert ctx.uno("SELECT hash_clave FROM acceso.credencial WHERE usuario_id = %s",
                   E.usuario_id(ctx, correo)) == E.estado(ctx)["hc"]["HC9"]


@then(parsers.re(r'la sesión de "(?P<correo>[^"]+)" sigue vigente'))
def _otra_sesion_sigue_vigente(ctx: Escenario, correo: str) -> None:
    assert E.vigentes(ctx, correo) == 1 and E.vencidas(ctx, correo) == 0
