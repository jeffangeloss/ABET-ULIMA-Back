"""Pasos de rutas_publicas.feature (spec 018, T032, US-161).

El .feature manda. Los 11 escenarios corren aquí con pytest-bdd, cada uno en una base desechable propia del clúster de
tests/cluster_desechable.py, nunca en localhost:5432 ni en Neon. Las rutas 26 y 27 se prueban con POST reales a la API con el rol
abet_app, y la lista PUBLICAS es la de tests/rutas_registradas.py. Los tokens y las contraseñas los arma tests/activacion_de_prueba.py y
no se escriben en ningún archivo.
"""

from __future__ import annotations

import re
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
E = __import__("sys").modules["activacion_de_prueba"]
CARPETA = "specs/018-activacion-por-enlace/aceptacion"
FEATURE = f"{CARPETA}/rutas_publicas.feature"


# Escenarios

@scenario(FEATURE, "La lista pública tiene exactamente seis rutas")
def test_la_lista_publica_tiene_exactamente_seis_rutas() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Las rutas públicas de activación no piden sesión")
def test_las_rutas_publicas_de_activacion_no_piden_sesion() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Una ruta fuera de la lista exige sesión")
def test_una_ruta_fuera_de_la_lista_exige_sesion() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Una ruta de activación que no está en la lista y no pide sesión hace fallar la prueba")
def test_una_ruta_de_activacion_que_no_esta_en_la_lista_y_no_pide_sesion_hace_f() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Ninguna ruta de activación declara parámetros de camino ni de consulta")
def test_ninguna_ruta_de_activacion_declara_parametros_de_camino_ni_de_consulta() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Un token en la consulta de la dirección no se lee")
def test_un_token_en_la_consulta_de_la_direccion_no_se_lee() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Un campo de más en el cuerpo se rechaza sin repetirlo")
def test_un_campo_de_mas_en_el_cuerpo_se_rechaza_sin_repetirlo() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "La consulta tampoco acepta un correo ni campos de más")
def test_la_consulta_tampoco_acepta_un_correo_ni_campos_de_mas() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Toda respuesta de las rutas 26 y 27 lleva Cache-Control no-store")
def test_toda_respuesta_de_las_rutas_26_y_27_lleva_cache_control_no_store() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "Ante un token desconocido ninguna ruta fija una cookie")
def test_ante_un_token_desconocido_ninguna_ruta_fija_una_cookie() -> None:
    """US-161, SC-039."""


@scenario(FEATURE, "El registro de la aplicación no guarda el token, el hash ni la contraseña")
def test_el_registro_de_la_aplicacion_no_guarda_el_token_el_hash_ni_la_contrase() -> None:
    """US-161, SC-039."""


# Pasos propios

@when("se lee PUBLICAS en tests/rutas_registradas.py")
def _lee_publicas(ctx: Escenario) -> None:
    E.preparar(ctx)
    ctx.extras["publicas"] = sorted(f"{metodo} {camino}" for metodo, camino in _rutas().PUBLICAS)


def _rutas() -> Any:
    """tests/rutas_registradas.py, cargado por su ruta si ninguna prueba anterior lo cargó, porque tests/ no es un paquete.
    Sin esta carga el archivo fallaba con KeyError al correr solo (corrida aislada de la spec 018, 2026-12-09)."""
    import importlib.util
    import sys
    from pathlib import Path

    if "rutas_registradas" not in sys.modules:
        ruta = Path(__file__).resolve().parents[2] / "rutas_registradas.py"
        especificacion = importlib.util.spec_from_file_location("rutas_registradas", ruta)
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["rutas_registradas"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["rutas_registradas"]


@then(parsers.re(r'contiene (?P<lista>"[^"]+"(?:, "[^"]+")* y "[^"]+")'))
def _contiene_publicas(ctx: Escenario, lista: str) -> None:
    esperadas = re.findall(r'"([^"]+)"', lista)
    assert len(esperadas) == 6
    assert set(esperadas) <= set(ctx.extras["publicas"])


@then(parsers.re(r"no contiene ninguna otra ruta"))
def _no_contiene_otras(ctx: Escenario) -> None:
    assert len(ctx.extras["publicas"]) == 6, ctx.extras["publicas"]


@when(parsers.re(r"se envía cada ruta pública de activación sin cookie y con un cuerpo vacío"))
def _envia_vacio(ctx: Escenario) -> None:
    R = _rutas()
    rutas = sorted(c for m, c in R.PUBLICAS if c.startswith("/api/activacion"))
    assert rutas == [E.ACTIVACION, E.CONSULTA]
    for ruta in rutas:
        E.enviar(ctx, ruta, {}, con=ctx.api.cliente())


@then(parsers.re(r"ninguna responde 401"))
def _ninguna_401(ctx: Escenario) -> None:
    assert all(r.status_code != 401 for r in E.estado(ctx)["respuestas"])


@then(parsers.re(r'las dos responden 422 con (?P<cuerpo>\{.+\})'))
def _las_dos_422(ctx: Escenario, cuerpo: str) -> None:
    respuestas = E.estado(ctx)["respuestas"]
    assert len(respuestas) == 2
    assert [(r.status_code, r.json()) for r in respuestas] == [(422, __import__("json").loads(cuerpo))] * 2


def _agregar_ruta(ctx: Escenario, metodo: str, camino: str, *, con_sesion: bool) -> None:
    from fastapi import Depends

    from app import sesion

    E.preparar(ctx)
    web = ctx.api.cliente()
    dependencias = [Depends(sesion.usuario_actual)] if con_sesion else []
    web.app.add_api_route(camino, lambda: {}, methods=[metodo], dependencies=dependencias)
    ctx.extras["web_con_ruta"] = (web, metodo, camino)


@given(parsers.re(r'una ruta registrada "(?P<metodo>[A-Z]+) (?P<camino>/api/activacion/pendientes)" que no está en PUBLICAS'))
def _ruta_protegida(ctx: Escenario, metodo: str, camino: str) -> None:
    assert (metodo, camino) not in _rutas().PUBLICAS
    _agregar_ruta(ctx, metodo, camino, con_sesion=True)


@given(parsers.re(r'una ruta registrada "(?P<metodo>[A-Z]+) (?P<camino>/api/activacion/reenviar)" que no está en PUBLICAS '
                  r'y que no exige sesión'))
def _ruta_sin_sesion(ctx: Escenario, metodo: str, camino: str) -> None:
    assert (metodo, camino) not in _rutas().PUBLICAS
    _agregar_ruta(ctx, metodo, camino, con_sesion=False)


@when(parsers.re(r"se envía sin la cookie abet_sesion"))
def _envia_sin_cookie(ctx: Escenario) -> None:
    web, metodo, camino = ctx.extras["web_con_ruta"]
    ctx.respuesta = web.request(metodo, camino)


@then(parsers.re(r'responde 401 con (?P<cuerpo>\{.+\}) y "Cache-Control" igual a "no-store"'))
def _responde_401_sin_cache(ctx: Escenario, cuerpo: str) -> None:
    assert ctx.respuesta.status_code == 401
    assert ctx.respuesta.json() == __import__("json").loads(cuerpo)
    assert ctx.respuesta.headers["cache-control"] == "no-store"


@when(parsers.re(r"corre la prueba que recorre las rutas registradas sin cookie"))
def _recorre_sin_cookie(ctx: Escenario) -> None:
    R = _rutas()
    web, _, _ = ctx.extras["web_con_ruta"]
    respuestas = R.sin_cookie(web, {"seccion": 1, "carga": 1})
    try:
        R.exigir_401(respuestas)
        ctx.extras["fallo_del_recorrido"] = None
    except AssertionError as falla:
        ctx.extras["fallo_del_recorrido"] = str(falla)


@then(parsers.re(r'la prueba falla con la ruta "(?P<ruta>[^"]+)" y su código distinto de 401'))
def _la_prueba_falla(ctx: Escenario, ruta: str) -> None:
    mensaje = ctx.extras["fallo_del_recorrido"]
    assert mensaje is not None, "el recorrido no falló con una ruta sin sesión fuera de PUBLICAS"
    assert mensaje.startswith(f"{ruta} responde ") and "401" not in mensaje.split("responde ")[1].split()[0], mensaje


@when(parsers.re(r'se recorren las operaciones de /api/openapi\.json cuyo camino empieza con "(?P<raiz>[^"]+)"'))
def _recorre_openapi(ctx: Escenario, raiz: str) -> None:
    E.preparar(ctx)
    esquema = ctx.api.cliente().get("/api/openapi.json").json()
    ctx.extras["esquema"] = esquema
    ctx.extras["operaciones"] = [(camino, metodo, operacion) for camino, operaciones in esquema["paths"].items()
                                 if camino.startswith(raiz) for metodo, operacion in operaciones.items()]
    assert len(ctx.extras["operaciones"]) == 2


@then(parsers.re(r"ninguna operación declara un parámetro de camino ni de consulta"))
def _sin_parametros(ctx: Escenario) -> None:
    for camino, _, operacion in ctx.extras["operaciones"]:
        assert not operacion.get("parameters"), camino
        assert "{" not in camino


@then(parsers.re(r'cada operación declara un cuerpo JSON con el campo "token" de a lo sumo 128 caracteres'))
def _cuerpo_con_token(ctx: Escenario) -> None:
    for camino, _, operacion in ctx.extras["operaciones"]:
        referencia = operacion["requestBody"]["content"]["application/json"]["schema"]["$ref"].rsplit("/", 1)[1]
        assert ctx.extras["esquema"]["components"]["schemas"][referencia]["properties"]["token"]["maxLength"] == 128, camino


@then(parsers.re(r"el cuerpo de la respuesta no contiene T1, la contraseña ni el correo"))
def _cuerpo_sin_secretos(ctx: Escenario) -> None:
    texto = ctx.respuesta.text
    assert E.token(ctx, "T1") not in texto and E.CLAVE not in texto and "docente410@example.invalid" not in texto


@then(parsers.re(r'las cinco respuestas, con códigos 200, 410, 200, 410 y 422, llevan la cabecera "Cache-Control" igual a '
                 r'"no-store"'))
def _cinco_con_no_store(ctx: Escenario) -> None:
    respuestas = E.estado(ctx)["respuestas"]
    assert [r.status_code for r in respuestas] == [200, 410, 200, 410, 422]
    assert all(r.headers["cache-control"] == "no-store" for r in respuestas)


@then(parsers.re(r'ninguna respuesta trae la cabecera "Set-Cookie"'))
def _ninguna_cookie(ctx: Escenario) -> None:
    respuestas = E.estado(ctx)["respuestas"]
    assert len(respuestas) == 2 and not any(r.headers.get_list("set-cookie") for r in respuestas)


@when(parsers.re(r"se envían POST /api/activacion con éxito, con un enlace usado y con un cuerpo mal formado, todos con T1 y la "
                 r"contraseña de prueba"))
def _envia_tres(ctx: Escenario) -> None:
    for cuerpo in ({"token": E.token(ctx, "T1"), "contrasena": E.CLAVE}, {"token": E.token(ctx, "T1"), "contrasena": E.CLAVE},
                   {"token": E.token(ctx, "T1")}):
        E.enviar(ctx, E.ACTIVACION, cuerpo)
    assert [r.status_code for r in E.estado(ctx)["respuestas"]] == [200, 410, 422]


@when(parsers.re(r'se fuerza una falla de la base con SQLSTATE 23514 y la restricción "(?P<restriccion>[^"]+)" en la ruta 27'))
def _fuerza_falla(ctx: Escenario, restriccion: str) -> None:
    e = E.estado(ctx)
    e["hash_de_la_activacion"] = ctx.uno("SELECT hash_clave FROM acceso.credencial WHERE usuario_id = %s",
                                          E.usuario_id(ctx, "docente410@example.invalid"))
    E.cuenta(ctx, "docente411@example.invalid")
    E.enlace(ctx, "docente411@example.invalid", "T2", "creado hace 1 hora, que vence en 7 días")
    E.forzar_falla(ctx, "acceso.credencial", "23514", restriccion)
    E.enviar(ctx, E.ACTIVACION, {"token": E.token(ctx, "T2"), "contrasena": E.CLAVE})


@then(parsers.re(r'la respuesta de la falla es 500 con (?P<cuerpo>\{.+\})'))
def _falla_500(ctx: Escenario, cuerpo: str) -> None:
    assert ctx.respuesta.status_code == 500
    assert ctx.respuesta.json() == __import__("json").loads(cuerpo)


@then(parsers.re(r"ningún mensaje del registro contiene T1, su SHA-256, la contraseña, el hash HC1 ni el correo"))
def _registro_limpio(ctx: Escenario) -> None:
    e = E.estado(ctx)
    secretos = [E.token(ctx, "T1"), E.hash_de(E.token(ctx, "T1")), E.CLAVE, e["hash_de_la_activacion"],
                E.token(ctx, "T2"), E.hash_de(E.token(ctx, "T2")), "docente410@example.invalid", "docente411@example.invalid"]
    mensajes = [r.getMessage() for r in E.registro(ctx).records]
    assert mensajes
    for secreto in secretos:
        assert not [m for m in mensajes if secreto in m], secreto[:6]


@then(parsers.re(r'el mensaje de la falla es "(?P<mensaje>[^"]+)" o su equivalente sin valores'))
def _mensaje_de_la_falla(ctx: Escenario, mensaje: str) -> None:
    assert mensaje in [r.getMessage() for r in E.registro(ctx).records]
