"""Rutas 26 y 27 de la activación por enlace (T030 a T033 de la spec 018, BR-ACCESO-21 a BR-ACCESO-26).

POST /api/activacion/consulta y POST /api/activacion son públicas, reciben el token solo en el cuerpo JSON y no dejan
rastro de él. Las pruebas corren la API real contra una copia de la base desechable del clúster de tests/cluster_desechable.py,
con el rol de la aplicación, y revisan lo escrito con la conexión del dueño. Los correos son de @example.invalid y los
tokens, las contraseñas y los hashes se generan al azar en cada prueba, así que no hay ningún valor real ni escrito en un
archivo. Los escenarios con Gherkin de la spec están en tests/aceptacion/pasos/test_rutas_publicas_feature.py,
test_activar_y_entrar_feature.py, test_enlace_que_no_sirve_feature.py y test_reemplazo_feature.py.
"""

from __future__ import annotations

import importlib.util
import logging
import secrets
import sys
import threading
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from argon2 import PasswordHasher

from app.main import crear_app


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")
R = _modulo("rutas_registradas")
plantilla, base, api = A.plantilla, A.base, A.api

CONSULTA = "/api/activacion/consulta"
ACTIVACION = "/api/activacion"
NO_SIRVE = ("Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo con el "
            "enlace para pedir uno nuevo.")
LARGO = "La contraseña debe tener entre 15 y 128 caracteres."
ES_EL_CORREO = "La contraseña no puede ser su correo."
FORMA = {"detail": "La petición no tiene la forma esperada."}
INTERNO = {"detail": "Ocurrió un error interno. Intente de nuevo."}
CLAVE = secrets.token_urlsafe(20)


def _hash(token: str) -> str:
    return _modulo("activacion_de_prueba").hash_de(token)


def _enlace(api: Any, correo: str = A.DOCENTE_410, *, estado: str = "") -> str:
    """Enlace pendiente de la cuenta, o en el estado dado, y su token, que no se escribe en ningún archivo."""
    token = secrets.token_urlsafe(32)
    columnas = {"": "", "usado": ", creado_en, usado_en", "anulado": ", creado_en, anulado_en",
                "vencido": ", creado_en, expira_en"}[estado]
    valores = {"": "", "usado": ", now() - interval '2 days', now() - interval '1 day'",
               "anulado": ", now() - interval '2 hours', now() - interval '1 hour'",
               "vencido": ", now() - interval '8 days', now() - interval '1 day'"}[estado]
    api.dueno.execute(
        f"INSERT INTO acceso.enlace_activacion (usuario_id, hash_token{columnas})"
        f" SELECT usuario_id, %s{valores} FROM acceso.usuario_autorizado WHERE correo = %s", (_hash(token), correo))
    return token


def _usado(api: Any, token: str) -> bool:
    return api.uno("SELECT usado_en IS NOT NULL FROM acceso.enlace_activacion WHERE hash_token = %s", _hash(token))


def _credenciales(api: Any, correo: str = A.DOCENTE_410) -> int:
    return api.uno("SELECT count(*) FROM acceso.credencial c JOIN acceso.usuario_autorizado u USING (usuario_id)"
                   " WHERE u.correo = %s", correo)


def _sesiones(api: Any) -> int:
    return api.uno("SELECT count(*) FROM acceso.sesion")


@pytest.fixture
def hashes(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Una marca por cada llamada a PasswordHasher.hash que hace app.activacion."""
    llamadas: list[int] = []

    class Contador(PasswordHasher):
        def hash(self, *argumentos: Any, **opciones: Any) -> str:  # type: ignore[override]
            llamadas.append(1)
            return super().hash(*argumentos, **opciones)

    monkeypatch.setattr("app.activacion.PasswordHasher", Contador)
    return llamadas


def _sin_cookies(respuesta: Any) -> bool:
    return not respuesta.headers.get_list("set-cookie")


# Ruta 26

def test_br_acceso_21_la_consulta_de_un_enlace_vigente_devuelve_solo_el_correo_y_no_lo_gasta(api: Any) -> None:
    token = _enlace(api)
    respuesta = api.cliente().post(CONSULTA, json={"token": token})
    assert respuesta.status_code == 200
    assert respuesta.json() == {"correo": A.DOCENTE_410}
    assert respuesta.headers["cache-control"] == "no-store"
    assert not _usado(api, token)


@pytest.mark.parametrize("estado", ["usado", "anulado", "vencido"])
def test_br_acceso_22_la_consulta_de_un_enlace_que_no_sirve_o_desconocido_responde_410_sin_cookie(api: Any, estado: str) -> None:
    for token in (_enlace(api, estado=estado), secrets.token_urlsafe(32)):
        respuesta = api.cliente().post(CONSULTA, json={"token": token})
        assert (respuesta.status_code, respuesta.json()) == (410, {"detail": NO_SIRVE})
        assert _sin_cookies(respuesta)


def test_br_acceso_22_la_consulta_de_una_cuenta_dada_de_baja_responde_410(api: Any) -> None:
    token = _enlace(api)
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (A.DOCENTE_410,))
    respuesta = api.cliente().post(CONSULTA, json={"token": token})
    assert (respuesta.status_code, respuesta.json()) == (410, {"detail": NO_SIRVE})


# Ruta 27

def test_br_acceso_23_la_activacion_guarda_la_credencial_gasta_el_enlace_y_abre_la_sesion(api: Any) -> None:
    token = _enlace(api)
    sesiones = _sesiones(api)
    cliente = api.cliente()
    respuesta = cliente.post(ACTIVACION, json={"token": token, "contrasena": CLAVE})
    assert respuesta.status_code == 200
    assert respuesta.json() == {"correo": A.DOCENTE_410, "rol": "PROFESOR", "dicta_en_periodo_vigente": True,
                                "coordina_en_periodo_vigente": []}
    assert respuesta.headers["cache-control"] == "no-store"
    cookies = respuesta.headers.get_list("set-cookie")
    sesion = next(c for c in cookies if c.startswith("abet_sesion="))
    for atributo in ("HttpOnly", "Secure", "SameSite=lax", "Path=/", "Max-Age=43200"):
        assert atributo.lower() in sesion.lower(), (atributo, "sin valor")
    assert any(c.startswith("abet_hay_sesion=1") for c in cookies)
    assert api.uno("SELECT left(hash_clave, 10) FROM acceso.credencial c JOIN acceso.usuario_autorizado u USING (usuario_id)"
                   " WHERE u.correo = %s", A.DOCENTE_410) == "$argon2id$"
    assert _usado(api, token)
    assert _sesiones(api) == sesiones + 1
    # La sesión que abrió sirve para la ruta GET /api/sesion y la contraseña nueva ingresa.
    assert cliente.get("/api/sesion").json()["correo"] == A.DOCENTE_410
    assert api.cliente().post("/api/sesion", json={"correo": A.DOCENTE_410, "contrasena": CLAVE}).status_code == 200


@pytest.mark.parametrize(("dicta", "esperado"), [(("450010", "410"), True), (None, False)])
def test_j46_la_activacion_indica_si_la_coordinacion_dicta_en_el_periodo(
    api: Any, dicta: tuple[str, str] | None, esperado: bool,
) -> None:
    correo = "activacion.coordinacion@example.invalid"
    C.cuenta_coordinador(api.dueno, correo, carrera=None, asignatura="450010", dicta=dicta)
    cliente = api.cliente()
    respuesta = cliente.post(ACTIVACION, json={"token": _enlace(api, correo), "contrasena": CLAVE})
    assert respuesta.status_code == 200
    # Spec 025 (FR-276, AD-417): la activación también trae los cursos del R-18 del periodo vigente.
    assert respuesta.json() == {"correo": correo, "rol": "COORDINADOR", "dicta_en_periodo_vigente": esperado,
                                "coordina_en_periodo_vigente": ["450010"]}
    assert cliente.get("/api/sesion").json()["dicta_en_periodo_vigente"] is esperado


def test_j46_el_esquema_de_activacion_declara_la_asignacion_docente() -> None:
    esquema = crear_app().openapi()
    respuesta = esquema["paths"][ACTIVACION]["post"]["responses"]["200"]["content"]["application/json"]
    nombre = respuesta["schema"]["$ref"].rsplit("/", 1)[1]
    usuario = esquema["components"]["schemas"][nombre]
    assert set(usuario["required"]) == {"correo", "rol", "dicta_en_periodo_vigente", "coordina_en_periodo_vigente"}
    assert usuario["properties"]["dicta_en_periodo_vigente"]["type"] == "boolean"
    assert usuario["properties"]["coordina_en_periodo_vigente"]["items"]["type"] == "string"


@pytest.mark.parametrize("largo", [14, 129, 1024])
def test_br_acceso_23_una_contrasena_de_largo_invalido_se_rechaza_sin_gastar_el_enlace_ni_calcular_el_hash(
        api: Any, hashes: list[int], largo: int) -> None:
    token = _enlace(api)
    sesiones = _sesiones(api)
    respuesta = api.cliente().post(ACTIVACION, json={"token": token, "contrasena": "a" * largo})
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": LARGO})
    assert _sin_cookies(respuesta) and hashes == []
    assert not _usado(api, token) and _credenciales(api) == 0 and _sesiones(api) == sesiones


@pytest.mark.parametrize("largo", [15, 128])
def test_br_acceso_23_una_contrasena_de_15_o_de_128_caracteres_se_acepta_con_un_solo_hash(
        api: Any, hashes: list[int], largo: int) -> None:
    respuesta = api.cliente().post(ACTIVACION, json={"token": _enlace(api), "contrasena": "a" * largo})
    assert respuesta.status_code == 200 and hashes == [1]


def test_br_acceso_23_una_contrasena_de_mas_de_1024_caracteres_es_un_cuerpo_mal_formado(api: Any) -> None:
    token = _enlace(api)
    respuesta = api.cliente().post(ACTIVACION, json={"token": token, "contrasena": "a" * 1025})
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA)
    assert not _usado(api, token)


@pytest.mark.parametrize("contrasena", ["docente410@example.invalid", "DOCENTE410@Example.Invalid",
                                        "  docente410@example.invalid  "])
def test_br_acceso_23_una_contrasena_igual_al_correo_se_rechaza(api: Any, hashes: list[int], contrasena: str) -> None:
    token = _enlace(api)
    respuesta = api.cliente().post(ACTIVACION, json={"token": token, "contrasena": contrasena})
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": ES_EL_CORREO})
    assert hashes == [] and not _usado(api, token)


def test_br_acceso_23_un_enlace_rechazado_por_las_reglas_sirve_despues_con_una_contrasena_valida(api: Any) -> None:
    token = _enlace(api)
    cliente = api.cliente()
    assert cliente.post(ACTIVACION, json={"token": token, "contrasena": "a" * 14}).status_code == 422
    assert cliente.post(ACTIVACION, json={"token": token, "contrasena": CLAVE}).status_code == 200


@pytest.mark.parametrize("estado", ["usado", "anulado", "vencido"])
def test_br_acceso_22_un_enlace_que_no_sirve_se_responde_antes_de_validar_la_contrasena(
        api: Any, hashes: list[int], estado: str) -> None:
    respuesta = api.cliente().post(ACTIVACION, json={"token": _enlace(api, estado=estado), "contrasena": "abc"})
    assert (respuesta.status_code, respuesta.json()) == (410, {"detail": NO_SIRVE})
    assert hashes == [] and _sin_cookies(respuesta)


def test_br_acceso_22_un_token_desconocido_y_uno_de_una_cuenta_dada_de_baja_no_calculan_el_hash(
        api: Any, hashes: list[int]) -> None:
    de_baja = _enlace(api, A.DOCENTE_411)
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (A.DOCENTE_411,))
    for token in (secrets.token_urlsafe(32), de_baja, secrets.token_urlsafe(96)[:128]):
        respuesta = api.cliente().post(ACTIVACION, json={"token": token, "contrasena": CLAVE})
        assert (respuesta.status_code, respuesta.json()) == (410, {"detail": NO_SIRVE})
    assert hashes == []
    assert _credenciales(api, A.DOCENTE_411) == 0 and not _usado(api, de_baja)


def test_br_acceso_23_la_cookie_de_otra_sesion_se_cierra_y_queda_la_de_la_cuenta_del_enlace(api: Any) -> None:
    anterior = api.sesion(A.DOCENTE_411)
    cookie = anterior.cookies.get("abet_sesion")
    token = _enlace(api)
    cliente = api.cliente()
    cliente.cookies.set("abet_sesion", cookie)
    respuesta = cliente.post(ACTIVACION, json={"token": token, "contrasena": CLAVE})
    assert respuesta.status_code == 200
    assert api.uno("SELECT count(*) FROM acceso.sesion s JOIN acceso.usuario_autorizado u USING (usuario_id)"
                   " WHERE u.correo = %s AND s.expira_en > clock_timestamp()", A.DOCENTE_411) == 0
    nueva = next(c for c in respuesta.headers.get_list("set-cookie") if c.startswith("abet_sesion="))
    assert cookie not in nueva
    assert cliente.get("/api/sesion").json()["correo"] == A.DOCENTE_410
    assert anterior.get("/api/sesion").status_code == 401


def test_br_acceso_23_una_cookie_de_sesion_invalida_no_impide_activar(api: Any) -> None:
    cliente = api.cliente()
    cliente.cookies.set("abet_sesion", "no-es-una-sesion")
    assert cliente.post(ACTIVACION, json={"token": _enlace(api), "contrasena": CLAVE}).status_code == 200


def test_br_acceso_23_la_credencial_el_uso_y_la_sesion_van_en_una_sola_transaccion(api: Any) -> None:
    token = _enlace(api)
    api.dueno.execute("""
        CREATE FUNCTION acceso.falla_de_prueba() RETURNS trigger LANGUAGE plpgsql AS
        $$ BEGIN RAISE EXCEPTION 'prueba' USING ERRCODE = '23514'; END $$;
        CREATE TRIGGER falla_de_prueba BEFORE INSERT ON acceso.sesion
            FOR EACH ROW EXECUTE FUNCTION acceso.falla_de_prueba()""")
    respuesta = api.cliente().post(ACTIVACION, json={"token": token, "contrasena": CLAVE})
    assert (respuesta.status_code, respuesta.json()) == (500, INTERNO)
    assert _credenciales(api) == 0 and not _usado(api, token)


def test_br_acceso_23_dos_usos_simultaneos_del_mismo_enlace_dan_un_200_y_un_410(api: Any) -> None:
    token = _enlace(api)
    sesiones = _sesiones(api)
    clientes = [api.cliente(), api.cliente()]
    codigos: list[int] = []
    parada = threading.Barrier(2)

    def enviar(cliente: Any) -> None:
        parada.wait()
        codigos.append(cliente.post(ACTIVACION, json={"token": token, "contrasena": CLAVE}).status_code)

    hilos = [threading.Thread(target=enviar, args=(c,)) for c in clientes]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    assert sorted(codigos) == [200, 410]
    assert _credenciales(api) == 1 and _sesiones(api) == sesiones + 1


# Forma del cuerpo y de la ruta

def test_br_acceso_24_un_token_en_la_consulta_de_la_direccion_no_se_lee(api: Any) -> None:
    token = _enlace(api)
    respuesta = api.cliente().post(f"{ACTIVACION}?token={token}", json={"contrasena": CLAVE})
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA)
    assert not _usado(api, token) and _credenciales(api) == 0


@pytest.mark.parametrize("ruta,cuerpo", [
    (ACTIVACION, {"token": "T", "contrasena": CLAVE, "correo": A.DOCENTE_410}),
    (CONSULTA, {"token": "T", "correo": A.DOCENTE_410}),
    (ACTIVACION, {"contrasena": CLAVE}),
    (ACTIVACION, {}),
    (CONSULTA, {"token": "a" * 129}),
    (ACTIVACION, {"token": "a" * 129, "contrasena": CLAVE}),
])
def test_br_acceso_24_un_cuerpo_con_campos_de_mas_o_de_menos_responde_422_sin_repetir_nada(
        api: Any, ruta: str, cuerpo: dict[str, str]) -> None:
    token = _enlace(api)
    cuerpo = {llave: (token if valor == "T" else valor) for llave, valor in cuerpo.items()}
    respuesta = api.cliente().post(ruta, json=cuerpo)
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA)
    assert token not in respuesta.text and CLAVE not in respuesta.text and A.DOCENTE_410 not in respuesta.text
    assert respuesta.headers["cache-control"] == "no-store" and _sin_cookies(respuesta)


def test_br_acceso_24_ninguna_ruta_de_activacion_declara_parametros_y_todas_piden_el_token_de_hasta_128_caracteres(
        api: Any) -> None:
    esquema = api.cliente().get("/api/openapi.json").json()
    rutas = {camino: operaciones for camino, operaciones in esquema["paths"].items() if camino.startswith("/api/activacion")}
    assert set(rutas) == {CONSULTA, ACTIVACION}
    for camino, operaciones in rutas.items():
        for metodo, operacion in operaciones.items():
            assert metodo == "post" and not operacion.get("parameters"), camino
            nombre = operacion["requestBody"]["content"]["application/json"]["schema"]["$ref"].rsplit("/", 1)[1]
            assert esquema["components"]["schemas"][nombre]["properties"]["token"]["maxLength"] == 128, camino


def test_br_acceso_24_las_dos_rutas_son_publicas_y_no_piden_sesion(api: Any) -> None:
    cliente = api.cliente()
    registradas = set(R.operaciones(cliente))
    assert {("POST", ACTIVACION), ("POST", CONSULTA)} <= registradas
    assert {("POST", ACTIVACION), ("POST", CONSULTA)} <= R.PUBLICAS
    assert len(R.PUBLICAS) == 6
    for ruta in (ACTIVACION, CONSULTA):
        respuesta = cliente.post(ruta, json={})
        assert (respuesta.status_code, respuesta.json()) == (422, FORMA), ruta


def test_br_acceso_25_ni_la_consulta_ni_la_activacion_suman_intentos_fallidos(api: Any) -> None:
    cliente = api.cliente()
    cliente.post(CONSULTA, json={"token": secrets.token_urlsafe(32)})
    cliente.post(ACTIVACION, json={"token": secrets.token_urlsafe(32), "contrasena": CLAVE})
    cliente.post(ACTIVACION, json={})
    cliente.post(ACTIVACION, json={"token": _enlace(api), "contrasena": "abc"})
    assert api.uno("SELECT count(*) FROM acceso.intento_fallido") == 0


def test_br_acceso_26_el_registro_no_guarda_el_token_el_hash_ni_la_contrasena(api: Any, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    token = _enlace(api)
    cliente = api.cliente()
    assert cliente.post(ACTIVACION, json={"token": token, "contrasena": CLAVE}).status_code == 200
    assert cliente.post(ACTIVACION, json={"token": token, "contrasena": CLAVE}).status_code == 410
    assert cliente.post(ACTIVACION, json={"token": token}).status_code == 422
    # Una falla de la base en la ruta 27, con SQLSTATE 23514 y la restricción ck_credencial_hash.
    otro = _enlace(api, A.DOCENTE_411)
    api.dueno.execute("""
        CREATE FUNCTION acceso.falla_de_prueba() RETURNS trigger LANGUAGE plpgsql AS
        $$ BEGIN RAISE EXCEPTION 'prueba' USING ERRCODE = '23514', CONSTRAINT = 'ck_credencial_hash'; END $$;
        CREATE TRIGGER falla_de_prueba BEFORE INSERT ON acceso.credencial
            FOR EACH ROW EXECUTE FUNCTION acceso.falla_de_prueba()""")
    falla = cliente.post(ACTIVACION, json={"token": otro, "contrasena": CLAVE})
    assert (falla.status_code, falla.json()) == (500, INTERNO)
    hash_guardado = api.uno("SELECT hash_clave FROM acceso.credencial c JOIN acceso.usuario_autorizado u USING (usuario_id)"
                            " WHERE u.correo = %s", A.DOCENTE_410)
    mensajes = [registro.getMessage() for registro in caplog.records]
    for secreto in (token, _hash(token), otro, _hash(otro), CLAVE, hash_guardado, A.DOCENTE_410, A.DOCENTE_411):
        assert not [m for m in mensajes if secreto in m], secreto[:6]
    assert "evento=error_interno tipo=CheckViolation sqlstate=23514 restriccion=ck_credencial_hash" in mensajes


def test_br_acceso_29_la_activacion_de_una_carrera_sola_trae_una_lista_vacia(api: Any) -> None:
    # Spec 025 (FR-276): una fila de carrera no escribe ningún R-18, así que no cuenta como curso que coordina.
    correo = "activacion.carrera@example.invalid"
    C.cuenta_coordinador(api.dueno, correo, carrera="AMB")
    respuesta = api.cliente().post(ACTIVACION, json={"token": _enlace(api, correo), "contrasena": CLAVE})
    assert respuesta.status_code == 200
    assert respuesta.json()["coordina_en_periodo_vigente"] == []
