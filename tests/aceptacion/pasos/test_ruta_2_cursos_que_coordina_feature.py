"""Pasos de ruta_2_cursos_que_coordina.feature (US-321 de la spec 025, T631 y T635), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de POST o GET /api/sesion o de POST /api/activacion, con los
esperados escritos a mano desde el .feature. El mundo es el de tests/cargas_de_prueba.mundo_022(), con datos inventados y cuentas
de example.invalid, en una base del clúster desechable. El enlace de activación se escribe con su hash y su token no se guarda.
"""

from __future__ import annotations

import hashlib
import secrets
import sys
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/025-mi-siguiente-paso/aceptacion/ruta_2_cursos_que_coordina.feature"
C = sys.modules["cargas_de_prueba"]
DOMINIO = "@example.invalid"


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "La coordinación del curso trae su curso del periodo vigente al ingresar y al pedir la sesión")
def test_la_coordinacion_del_curso_trae_su_curso_al_ingresar_y_al_pedir_la_sesion() -> None:
    """US-321, escenario 1."""


@scenario(FEATURE, "Una fila de asignatura de otro periodo no cuenta como curso que coordina")
def test_una_fila_de_otro_periodo_no_cuenta() -> None:
    """US-321, escenario 2."""


@scenario(FEATURE, "Una fila de carrera no cuenta como curso que coordina")
def test_una_fila_de_carrera_no_cuenta() -> None:
    """US-321, escenario 3."""


@scenario(FEATURE, "El profesor trae una lista vacía de cursos que coordina")
def test_el_profesor_trae_una_lista_vacia() -> None:
    """US-321, escenario 4."""


@scenario(FEATURE, "Los cursos que coordina salen ordenados y sin repetidos")
def test_los_cursos_que_coordina_salen_ordenados_y_sin_repetidos() -> None:
    """US-321, escenario 5."""


@scenario(FEATURE, "La activación de la cuenta trae los cursos que coordina")
def test_la_activacion_de_la_cuenta_trae_los_cursos_que_coordina() -> None:
    """US-321, escenario 6."""


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def _fila_de_asignatura(ctx: Escenario, correo: str, asignatura: str, periodo: str) -> None:
    C.mundo_de(ctx)
    ctx.api.dueno.execute(
        "INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
        " SELECT u.usuario_id, a.asignatura_id, p.periodo_id FROM acceso.usuario_autorizado u, abet.asignatura a, abet.periodo p"
        " WHERE u.correo = %s AND a.codigo = %s AND p.codigo = %s"
        " ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING", (correo, asignatura, periodo))


def _ingresar(ctx: Escenario, correo: str) -> Any:
    cliente = ctx.api.cliente()
    respuesta = cliente.post("/api/sesion", json={"correo": correo, "contrasena": ctx.api.asignar(correo)})
    assert respuesta.status_code == 200, respuesta.text
    ctx.extras["cliente"] = cliente
    return respuesta


def _lista(ctx: Escenario) -> list[str]:
    return ctx.respuesta.json()["coordina_en_periodo_vigente"]


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) con la fila de asignatura (?P<curso>\d{6}) en el periodo (?P<periodo>\d{4}-\d)"
                  r"(?P<enlace> y un enlace de activación vigente)?$"))
def _con_la_fila(ctx: Escenario, cuenta: str, curso: str, periodo: str, enlace: str | None) -> None:
    _fila_de_asignatura(ctx, cuenta + DOMINIO, curso, periodo)
    if enlace:
        token = secrets.token_urlsafe(32)
        ctx.api.dueno.execute("INSERT INTO acceso.enlace_activacion (usuario_id, hash_token)"
                              " SELECT usuario_id, %s FROM acceso.usuario_autorizado WHERE correo = %s",
                              (hashlib.sha256(token.encode()).hexdigest(), cuenta + DOMINIO))
        ctx.extras["token"] = token


@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) con las filas de asignatura (?P<uno>\d{6}) y (?P<dos>\d{6}) en el periodo "
                  r"(?P<periodo>\d{4}-\d)"))
def _con_dos_filas(ctx: Escenario, cuenta: str, uno: str, dos: str, periodo: str) -> None:
    for curso in (uno, dos):
        _fila_de_asignatura(ctx, cuenta + DOMINIO, curso, periodo)


@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) con la fila de carrera (?P<carrera>[A-Z]{3})"))
def _con_la_fila_de_carrera(ctx: Escenario, cuenta: str, carrera: str) -> None:
    C.mundo_de(ctx)
    assert ctx.uno("SELECT count(*) FROM acceso.coordinacion_alcance ca JOIN acceso.usuario_autorizado u USING (usuario_id)"
                   " JOIN abet.carrera c USING (carrera_id) WHERE u.correo = %s AND c.codigo = %s", cuenta + DOMINIO, carrera) == 1


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) ingresa con POST /api/sesion"))
def _ingresa(ctx: Escenario, cuenta: str) -> None:
    C.mundo_de(ctx)
    ctx.respuesta = _ingresar(ctx, cuenta + DOMINIO)


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide GET /api/sesion"))
def _pide_la_sesion(ctx: Escenario, cuenta: str) -> None:
    ctx.respuesta = ctx.sesion(cuenta + DOMINIO).get("/api/sesion")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) activa su cuenta con POST /api/activacion"))
def _activa(ctx: Escenario, cuenta: str) -> None:
    ctx.respuesta = ctx.api.cliente().post("/api/activacion",
                                           json={"token": ctx.extras["token"], "contrasena": secrets.token_urlsafe(18)})
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


# ---------------------------------------------------------------------------------------------------------------------
# Entonces
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"la respuesta trae coordina_en_periodo_vigente con «(?P<curso>\d{6})»"))
def _trae_el_curso(ctx: Escenario, curso: str) -> None:
    assert _lista(ctx) == [curso]


@then(parsers.re(r"GET /api/sesion trae coordina_en_periodo_vigente con «(?P<curso>\d{6})»"))
def _get_trae_el_curso(ctx: Escenario, curso: str) -> None:
    actual = ctx.extras["cliente"].get("/api/sesion")
    assert actual.status_code == 200 and actual.json()["coordina_en_periodo_vigente"] == [curso]


@then(parsers.re(r"coordina_en_periodo_vigente trae solo «(?P<curso>\d{6})»"))
def _trae_solo(ctx: Escenario, curso: str) -> None:
    assert _lista(ctx) == [curso]


@then("coordina_en_periodo_vigente es una lista vacía")
def _es_vacia(ctx: Escenario) -> None:
    assert _lista(ctx) == []


@then(parsers.re(r"alcance\.carreras trae «(?P<carrera>[A-Z]{3})» como hoy"))
def _carreras_como_hoy(ctx: Escenario, carrera: str) -> None:
    assert ctx.respuesta.json()["alcance"] == {"tipo": "CARRERA", "carreras": [carrera], "asignaturas": []}


@then("la respuesta trae coordina_en_periodo_vigente como una lista vacía")
def _trae_vacia(ctx: Escenario) -> None:
    assert _lista(ctx) == [] and ctx.respuesta.json()["rol"] == "PROFESOR"


@then(parsers.re(r"coordina_en_periodo_vigente trae «(?P<uno>\d{6})» y «(?P<dos>\d{6})», en ese orden"))
def _trae_en_orden(ctx: Escenario, uno: str, dos: str) -> None:
    assert _lista(ctx) == [uno, dos]
