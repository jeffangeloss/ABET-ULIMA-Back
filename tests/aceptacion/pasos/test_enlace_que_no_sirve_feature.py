"""Pasos de enlace_que_no_sirve.feature (spec 018, T033, US-164).

El .feature manda. Los 9 escenarios sin @delegado_a_vitest corren aquí con pytest-bdd contra la API real y una base desechable propia
del clúster de tests/cluster_desechable.py. Los tres de la pantalla P11 los cubre Vitest en el Front.
"""

from __future__ import annotations

import re
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
E = __import__("sys").modules["activacion_de_prueba"]
CARPETA = "specs/018-activacion-por-enlace/aceptacion"
FEATURE = f"{CARPETA}/enlace_que_no_sirve.feature"


# Escenarios

@scenario(FEATURE, "Cada ruta responde 410 con el mismo mensaje ante un enlace que no sirve")
def test_cada_ruta_responde_410_con_el_mismo_mensaje_ante_un_enlace_que_no_sirv() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "Las respuestas de los cinco estados son idénticas byte a byte")
def test_las_respuestas_de_los_cinco_estados_son_identicas_byte_a_byte() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "La consulta de un enlace vigente solo devuelve el correo de su dueño")
def test_la_consulta_de_un_enlace_vigente_solo_devuelve_el_correo_de_su_dueno() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "Un token de más de 128 caracteres es un cuerpo mal formado y no un enlace desconocido")
def test_un_token_de_mas_de_128_caracteres_es_un_cuerpo_mal_formado_y_no_un_enl() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "El Argon2id no se calcula con un enlace que no sirve")
def test_el_argon2id_no_se_calcula_con_un_enlace_que_no_sirve() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "Con un enlace vigente el Argon2id se calcula una sola vez")
def test_con_un_enlace_vigente_el_argon2id_se_calcula_una_sola_vez() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "Ni la consulta ni la activación suman intentos fallidos")
def test_ni_la_consulta_ni_la_activacion_suman_intentos_fallidos() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "Las rutas de activación no aceptan un correo y no sirven de oráculo de cuentas")
def test_las_rutas_de_activacion_no_aceptan_un_correo_y_no_sirven_de_oraculo_de() -> None:
    """US-164, SC-042."""


@scenario(FEATURE, "Una cuenta dada de baja no activa y su enlace queda pendiente para Q24")
def test_una_cuenta_dada_de_baja_no_activa_y_su_enlace_queda_pendiente_para_q24() -> None:
    """US-164, SC-042."""


# Pasos propios

@given(parsers.re(r"un enlace vencido, uno usado, uno anulado, uno de una cuenta dada de baja y el token T3 que no existe"))
def _cinco_estados(ctx: Escenario) -> None:
    E.preparar(ctx)
    estados = [("docente412@example.invalid", "TV", "creado hace 8 días, vencido hace 1 día"),
               ("docente413@example.invalid", "TU", "creado hace 2 días, usado hace 1 día"),
               ("docente414@example.invalid", "TA", "anulado hace 1 hora"),
               ("docente415@example.invalid", "TB", "creado hace 1 hora, que vence en 7 días")]
    for correo, nombre, texto in estados:
        E.cuenta(ctx, correo)
        E.enlace(ctx, correo, nombre, texto)
    E.poner_activo(ctx, "docente415@example.invalid", False)
    E.token(ctx, "T3")
    E.estado(ctx)["cinco"] = ["TV", "TU", "TA", "TB", "T3"]


@then(parsers.re(r"las cabeceras de las cinco respuestas son las mismas, sin Set-Cookie"))
def _cabeceras_iguales(ctx: Escenario) -> None:
    respuestas = E.estado(ctx)["respuestas"][-5:]
    assert len(respuestas) == 5
    assert len({tuple(sorted(r.headers.items())) for r in respuestas}) == 1, [dict(r.headers) for r in respuestas]
    assert not any(r.headers.get_list("set-cookie") for r in respuestas)


@then(parsers.re(r"la respuesta no contiene ningún dato de otra cuenta, ni el rol, ni el nombre, ni fechas"))
def _solo_el_correo(ctx: Escenario) -> None:
    # El cuerpo entero es el correo de la cuenta, así que no cabe el nombre, y ninguna fecha ni hora aparece con ningún
    # formato, no solo las que empiezan con «202» (revisión de OpenCode del 2026-12-09).
    assert ctx.respuesta.json() == {"correo": "docente410@example.invalid"}
    texto = ctx.respuesta.text
    assert "docente411" not in texto and "PROFESOR" not in texto
    assert re.search(r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|\d{1,2}:\d{2}", texto) is None, texto


@then(parsers.re(r"no se escribe ninguna fila en acceso\.credencial, acceso\.sesion ni acceso\.intento_fallido"))
def _sin_filas_nuevas(ctx: Escenario) -> None:
    antes = E.estado(ctx)["conteos_antes"]
    ahora = ctx.conteos()
    for tabla in ("acceso.credencial", "acceso.sesion", "acceso.intento_fallido"):
        assert ahora[tabla] == antes[tabla], tabla


@then(parsers.re(r"el cuerpo no contiene ningún correo"))
def _sin_correos(ctx: Escenario) -> None:
    assert "@" not in ctx.respuesta.text
