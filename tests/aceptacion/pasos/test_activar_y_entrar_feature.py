"""Pasos de activar_y_entrar.feature (spec 018, T032, US-163).

El .feature manda. Los 17 escenarios sin @delegado_a_vitest corren aquí con pytest-bdd contra la API real y una base desechable propia
del clúster de tests/cluster_desechable.py. Los seis de la pantalla P11 los cubre Vitest en el Front. La sesión, la credencial y el
enlace se leen de la base con la conexión del dueño, y el contador de PasswordHasher.hash es la subclase de
tests/activacion_de_prueba.py, que calcula el hash de verdad.
"""

from __future__ import annotations

import re
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
E = __import__("sys").modules["activacion_de_prueba"]
CARPETA = "specs/018-activacion-por-enlace/aceptacion"
FEATURE = f"{CARPETA}/activar_y_entrar.feature"


# Escenarios

@scenario(FEATURE, "La activación correcta guarda la credencial, gasta el enlace y abre la sesión")
def test_la_activacion_correcta_guarda_la_credencial_gasta_el_enlace_y_abre_la() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "La contraseña no queda en claro en ningún lugar")
def test_la_contrasena_no_queda_en_claro_en_ningun_lugar() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Una contraseña de largo inválido se rechaza sin gastar el enlace")
def test_una_contrasena_de_largo_invalido_se_rechaza_sin_gastar_el_enlace() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Una contraseña de más de 1024 caracteres no entra a la ruta")
def test_una_contrasena_de_mas_de_1024_caracteres_no_entra_a_la_ruta() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Una contraseña de 15 o de 128 caracteres se acepta")
def test_una_contrasena_de_15_o_de_128_caracteres_se_acepta() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Una contraseña igual al correo se rechaza sin distinguir mayúsculas ni espacios de los bordes")
def test_una_contrasena_igual_al_correo_se_rechaza_sin_distinguir_mayusculas_ni() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Tras un rechazo por las reglas el mismo enlace activa con una contraseña válida")
def test_tras_un_rechazo_por_las_reglas_el_mismo_enlace_activa_con_una_contrase() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Un enlace que no sirve se responde antes de validar la contraseña")
def test_un_enlace_que_no_sirve_se_responde_antes_de_validar_la_contrasena() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Doble envío con el mismo enlace, gana uno")
def test_doble_envio_con_el_mismo_enlace_gana_uno() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "La sesión que el navegador traía se cierra y queda la de la cuenta del enlace")
def test_la_sesion_que_el_navegador_traia_se_cierra_y_queda_la_de_la_cuenta_del() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Una cookie de sesión inválida no impide activar")
def test_una_cookie_de_sesion_invalida_no_impide_activar() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "La credencial, el uso del enlace y la sesión van en una sola transacción")
def test_la_credencial_el_uso_del_enlace_y_la_sesion_van_en_una_sola_transaccio() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "La cuenta COORDINADOR activa y recibe su rol")
def test_la_cuenta_coordinador_activa_y_recibe_su_rol() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Después de activar, la contraseña nueva ingresa")
def test_despues_de_activar_la_contrasena_nueva_ingresa() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Una contraseña equivocada recibe el 401 único del ingreso")
def test_una_contrasena_equivocada_recibe_el_401_unico_del_ingreso() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "Cinco fallos del ingreso dan el 429 como siempre")
def test_cinco_fallos_del_ingreso_dan_el_429_como_siempre() -> None:
    """US-163, SC-041."""


@scenario(FEATURE, "La sesión que abre la activación reinicia la serie de fallos del ingreso")
def test_la_sesion_que_abre_la_activacion_reinicia_la_serie_de_fallos_del_ingre() -> None:
    """US-163, SC-041."""


# Pasos propios

@then(parsers.re(r'ninguna columna de ninguna tabla de acceso contiene la contraseña de prueba ni T1'))
def _nada_en_claro(ctx: Escenario) -> None:
    tablas = [f[0] for f in ctx.filas("SELECT table_name FROM information_schema.tables WHERE table_schema = 'acceso'"
                                     " AND table_type = 'BASE TABLE'")]
    assert "enlace_activacion" in tablas and "credencial" in tablas
    for tabla in tablas:
        for (fila,) in ctx.filas(f"SELECT t::text FROM acceso.{tabla} t"):
            assert E.CLAVE not in fila and E.token(ctx, "T1") not in fila, tabla


@then(parsers.re(r'existe 1 fila nueva en acceso\.sesion con hash_token de 64 caracteres hexadecimales'))
def _sesion_nueva_con_hash(ctx: Escenario) -> None:
    assert E.contar(ctx, "acceso.sesion") == E.estado(ctx)["conteos_antes"]["acceso.sesion"] + 1
    assert re.fullmatch(r"[0-9a-f]{64}", ctx.uno("SELECT hash_token FROM acceso.sesion ORDER BY sesion_id DESC LIMIT 1"))


@then(parsers.re(r"exactamente uno responde 200 y el otro responde 410"))
def _uno_gana(ctx: Escenario) -> None:
    assert sorted(r.status_code for r in E.estado(ctx)["respuestas"]) == [200, 410]


@then(parsers.re(r'la sesión de "(?P<correo>[^"]+)" queda con expira_en menor o igual que la hora de la base'))
def _sesion_ajena_vencida(ctx: Escenario, correo: str) -> None:
    assert E.vencidas(ctx, correo) == 1 and E.vigentes(ctx, correo) == 0


@then(parsers.re(r'la respuesta fija una cookie "abet_sesion" distinta de la anterior'))
def _cookie_distinta(ctx: Escenario) -> None:
    [nueva] = [c for c in ctx.respuesta.headers.get_list("set-cookie") if c.startswith("abet_sesion=")]
    assert nueva.split(";")[0].split("=", 1)[1] != E.cookie_del_navegador(ctx)


@then(parsers.re(r'la sesión nueva pertenece a "(?P<correo>[^"]+)"'))
def _sesion_nueva_de(ctx: Escenario, correo: str) -> None:
    assert ctx.uno("SELECT usuario_id FROM acceso.sesion ORDER BY sesion_id DESC LIMIT 1") == E.usuario_id(ctx, correo)
    assert E.vigentes(ctx, correo) == 1


@then(parsers.re(r"acceso\.intento_fallido gana 1 fila con hash_cuenta de 64 caracteres hexadecimales"))
def _un_fallo(ctx: Escenario) -> None:
    assert E.contar(ctx, "acceso.intento_fallido") == 1
    assert re.fullmatch(r"[0-9a-f]{64}", ctx.uno("SELECT hash_cuenta FROM acceso.intento_fallido"))


@then(parsers.re(r"acceso\.intento_fallido no gana otra fila"))
def _ningun_fallo_mas(ctx: Escenario) -> None:
    assert E.contar(ctx, "acceso.intento_fallido") == E.estado(ctx)["fallos_antes_de_la_sexta"] == 5


@then(parsers.re(r"la sesión que abrió la activación tiene creada_en posterior a los 5 fallos"))
def _sesion_posterior_a_los_fallos(ctx: Escenario) -> None:
    e = E.estado(ctx)
    assert E.contar(ctx, "acceso.intento_fallido") == 5
    assert ctx.uno("SELECT min(creada_en) > %s FROM acceso.sesion WHERE usuario_id = %s",
                   e["ultimo_fallo"], E.usuario_id(ctx, e["cuenta"]))
