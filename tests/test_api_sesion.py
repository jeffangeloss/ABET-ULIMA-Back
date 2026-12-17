"""Pruebas de la sesión de la API, del arranque y de scripts/asignar_clave.py (T036).

Cada prueba nombra la regla de negocio (business rule, BR) de specs/features/acceso/acceso.spec.md
que comprueba, con lo que debe pasar y lo que no debe pasar, y sigue los escenarios de US-05 de
acceso.feature. Las contraseñas y el secreto de la sesión se generan al azar en cada prueba.
"""

from __future__ import annotations

import hashlib
import importlib.util
import logging
import os
import re
import secrets
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from types import ModuleType

import pytest
from psycopg import sql

from app import permisos
from app import sesion as modulo_sesion
from app.main import Ajustes, ConfiguracionDeLaApi, crear_app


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
TestClient = A.TestClient
plantilla, base, api = A.plantilla, A.base, A.api
RAIZ = Path(__file__).resolve().parent.parent
ASIGNAR = RAIZ / "scripts" / "asignar_clave.py"
INCORRECTOS = {"detail": "Correo o contraseña incorrectos."}
DEMASIADOS = {"detail": "Demasiados intentos. Espere 15 minutos."}
VENCIDA = {"detail": "La sesión venció. Ingrese otra vez."}


def _ingresar(cliente: TestClient, correo: str, clave: str) -> object:
    return cliente.post("/api/sesion", json={"correo": correo, "contrasena": clave})


def _sesiones(api: object, correo: str) -> int:
    return int(api.uno("SELECT count(*) FROM acceso.sesion s JOIN acceso.usuario_autorizado u USING (usuario_id)"
                       " WHERE u.correo = %s", correo))


def _cookie(respuesta: object, nombre: str = "abet_sesion") -> str:
    (cabecera,) = [c for c in respuesta.headers.get_list("set-cookie") if c.startswith(f"{nombre}=")]
    return cabecera


def _atributos(cookie: str) -> set[str]:
    return {parte.strip().lower() for parte in cookie.split(";")[1:]}


# BR-ACCESO-03: ingreso y cookie abet_sesion

def test_br_acceso_03_un_usuario_autorizado_entra_con_su_contrasena(api: object, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    clave = api.asignar(A.DOCENTE_410)
    cliente = api.cliente()
    respuesta = _ingresar(cliente, A.DOCENTE_410, clave)
    assert respuesta.status_code == 200
    assert respuesta.json() == {"correo": A.DOCENTE_410, "rol": "PROFESOR", "dicta_en_periodo_vigente": True,
                                "coordina_en_periodo_vigente": []}
    cookie = _cookie(respuesta)
    token = re.match(r"abet_sesion=([^;]+)", cookie).group(1)
    atributos = _atributos(cookie)
    assert {"httponly", "secure", "samesite=lax", "max-age=43200", "path=/"} <= atributos
    assert not any(atributo.startswith("domain") for atributo in atributos)
    fila = api.dueno.execute(
        "SELECT hash_token, expira_en - creada_en FROM acceso.sesion s JOIN acceso.usuario_autorizado u"
        " USING (usuario_id) WHERE u.correo = %s", (A.DOCENTE_410,)).fetchall()
    assert len(fila) == 1
    assert fila[0][0] == hashlib.sha256(token.encode()).hexdigest() != token
    assert fila[0][1].total_seconds() == 12 * 3600
    actual = cliente.get("/api/sesion")
    # Desde la spec 008 la sesión suma el campo aditivo alcance (BR-ACCESO-13), SECCIONES para el profesor.
    assert actual.status_code == 200 and actual.json() == {
        "correo": A.DOCENTE_410, "rol": "PROFESOR", "dicta_en_periodo_vigente": True, "coordina_en_periodo_vigente": [],
        "alcance": {"tipo": "SECCIONES", "carreras": [], "asignaturas": []}}
    assert token not in respuesta.text and clave not in respuesta.text
    assert clave not in caplog.text and token not in caplog.text


@pytest.mark.parametrize(("carrera", "dicta", "esperado"), [
    (None, ("450010", "410"), True),
    ("AMB", ("450004", "410"), True),
    ("AMB", None, False),
    (None, ("450004", "410"), False),
])
def test_j46_la_sesion_indica_si_la_coordinacion_dicta_en_su_alcance(
    api: object, carrera: str | None, dicta: tuple[str, str] | None, esperado: bool,
) -> None:
    C.sembrar_450004(api.dueno)
    correo = "llegada.coordinacion@example.invalid"
    C.cuenta_coordinador(api.dueno, correo, carrera=carrera, asignatura="450010", dicta=dicta)
    cliente = api.cliente()
    ingreso = _ingresar(cliente, correo, api.asignar(correo))
    assert ingreso.status_code == 200 and ingreso.json()["dicta_en_periodo_vigente"] is esperado
    actual = cliente.get("/api/sesion")
    assert actual.status_code == 200 and actual.json()["dicta_en_periodo_vigente"] is esperado
    assert any(s["puede_subir"] for s in cliente.get("/api/secciones").json()) is esperado


def test_br_acceso_03_el_correo_se_compara_sin_espacios_ni_mayusculas(api: object) -> None:
    clave = api.asignar(A.DOCENTE_410)
    respuesta = _ingresar(api.cliente(), " Docente410@EXAMPLE.invalid ", clave)
    assert respuesta.status_code == 200 and respuesta.json()["correo"] == A.DOCENTE_410


def test_br_acceso_03_sin_https_local_la_cookie_va_sin_secure(api: object) -> None:
    clave = api.asignar(A.DOCENTE_410)
    cliente = api.cliente(replace(api.ajustes, cookie_segura=False))
    cookie = _cookie(_ingresar(cliente, A.DOCENTE_410, clave)).lower()
    assert "httponly" in cookie and "secure" not in cookie


@pytest.mark.parametrize("segura", [True, False])
def test_br_acceso_03_el_ingreso_fija_la_cookie_companera_legible_y_sin_datos(api: object, segura: bool) -> None:
    clave = api.asignar(A.DOCENTE_410)
    cliente = api.cliente(replace(api.ajustes, cookie_segura=segura))
    aviso = _cookie(_ingresar(cliente, A.DOCENTE_410, clave), "abet_hay_sesion")
    assert aviso.split(";")[0] == "abet_hay_sesion=1"
    esperados = {"max-age=43200", "path=/", "samesite=lax"} | ({"secure"} if segura else set())
    assert _atributos(aviso) == esperados


# BR-ACCESO-04: un solo 401 para todo intento fallido

@pytest.mark.parametrize("caso", ["desconocido", "contrasena_errada", "sin_contrasena", "inactivo"])
def test_br_acceso_04_un_intento_fallido_no_revela_si_el_correo_esta_autorizado(api: object, caso: str) -> None:
    clave = api.asignar(A.DOCENTE_410)
    correo, intento = {
        "desconocido": ("desconocido@example.invalid", secrets.token_urlsafe(12)),
        "contrasena_errada": (A.DOCENTE_410, clave[:-1] + ("a" if clave[-1] != "a" else "b")),
        "sin_contrasena": (A.DOCENTE_411, secrets.token_urlsafe(12)),
        "inactivo": (A.DOCENTE_410, clave),
    }[caso]
    if caso == "inactivo":
        api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (A.DOCENTE_410,))
    respuesta = _ingresar(api.cliente(), correo, intento)
    assert respuesta.status_code == 401 and respuesta.json() == INCORRECTOS
    assert "set-cookie" not in respuesta.headers
    assert api.uno("SELECT count(*) FROM acceso.sesion") == 0
    assert api.uno("SELECT count(*) FROM acceso.intento_fallido") == 1


def test_br_acceso_04_un_cuerpo_mal_formado_responde_422_con_un_texto(api: object) -> None:
    respuesta = api.cliente().post("/api/sesion", json={"correo": A.DOCENTE_410})
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La petición no tiene la forma esperada."}


# BR-ACCESO-05: límite de intentos de ingreso

def test_br_acceso_05_cinco_fallos_bloquean_el_correo_autorizado_y_no_a_otro(api: object) -> None:
    clave_410, clave_411 = api.asignar(A.DOCENTE_410), api.asignar(A.DOCENTE_411)
    cliente = api.cliente()
    for _ in range(5):
        assert _ingresar(cliente, A.DOCENTE_410, secrets.token_urlsafe(12)).status_code == 401
    sexta = _ingresar(cliente, A.DOCENTE_410, clave_410)
    assert sexta.status_code == 429 and sexta.json() == DEMASIADOS
    assert "set-cookie" not in sexta.headers
    assert _sesiones(api, A.DOCENTE_410) == 0
    assert _ingresar(cliente, A.DOCENTE_411, clave_411).status_code == 200


def test_br_acceso_05_un_correo_desconocido_recibe_el_mismo_429(api: object) -> None:
    cliente = api.cliente()
    for _ in range(5):
        assert _ingresar(cliente, "desconocido@example.invalid", secrets.token_urlsafe(12)).status_code == 401
    sexta = _ingresar(cliente, " DESCONOCIDO@example.invalid", secrets.token_urlsafe(12))
    assert sexta.status_code == 429 and sexta.json() == DEMASIADOS


def test_br_acceso_05_la_tabla_guarda_el_hmac_del_correo_y_nunca_el_correo(api: object) -> None:
    cliente = api.cliente()
    _ingresar(cliente, A.DOCENTE_410, secrets.token_urlsafe(12))
    guardado = api.uno("SELECT hash_cuenta FROM acceso.intento_fallido")
    esperado = modulo_sesion.hash_cuenta(api.ajustes.sesion_secreto, A.DOCENTE_410)
    assert guardado == esperado
    assert esperado != hashlib.sha256(A.DOCENTE_410.encode()).hexdigest()
    assert esperado != modulo_sesion.hash_cuenta(secrets.token_hex(32), A.DOCENTE_410)


def test_br_acceso_05_los_fallos_de_hace_mas_de_15_minutos_no_cuentan(api: object) -> None:
    clave = api.asignar(A.DOCENTE_410)
    cuenta = modulo_sesion.hash_cuenta(api.ajustes.sesion_secreto, A.DOCENTE_410)
    api.dueno.execute("INSERT INTO acceso.intento_fallido (hash_cuenta, intentado_en)"
                      " SELECT %s, now() - interval '16 minutes' FROM generate_series(1, 5)", (cuenta,))
    assert _ingresar(api.cliente(), A.DOCENTE_410, clave).status_code == 200


def test_br_acceso_05_un_ingreso_correcto_reinicia_la_serie_sin_borrar_filas(api: object) -> None:
    clave = api.asignar(A.DOCENTE_410)
    cliente = api.cliente()
    for _ in range(4):
        _ingresar(cliente, A.DOCENTE_410, secrets.token_urlsafe(12))
    assert _ingresar(cliente, A.DOCENTE_410, clave).status_code == 200
    for _ in range(4):
        _ingresar(cliente, A.DOCENTE_410, secrets.token_urlsafe(12))
    assert _ingresar(cliente, A.DOCENTE_410, clave).status_code == 200
    assert api.uno("SELECT count(*) FROM acceso.intento_fallido") == 8



def _rafaga(api: object, correo: str, intentos: int) -> list[int]:
    """Códigos de intentos fallidos simultáneos, cada uno con su cliente, soltados a la vez por una barrera."""
    clientes = [api.cliente() for _ in range(intentos)]
    barrera = threading.Barrier(intentos)

    def intentar(cliente: TestClient) -> int:
        barrera.wait()
        return _ingresar(cliente, correo, secrets.token_urlsafe(12)).status_code

    with ThreadPoolExecutor(max_workers=intentos) as hilos:
        return list(hilos.map(intentar, clientes))


@pytest.mark.parametrize("correo", [A.DOCENTE_410, "desconocido@example.invalid"])
def test_br_acceso_05_una_rafaga_simultanea_evalua_a_lo_sumo_cinco_contrasenas(api: object, correo: str) -> None:
    api.asignar(A.DOCENTE_410)
    codigos = _rafaga(api, correo, 12)
    assert sorted(codigos) == [401] * 5 + [429] * 7
    assert api.uno("SELECT count(*) FROM acceso.intento_fallido") == 5


def test_br_acceso_05_en_serie_el_sexto_intento_recibe_429(api: object) -> None:
    cliente = api.cliente()
    codigos = [_ingresar(cliente, A.DOCENTE_410, secrets.token_urlsafe(12)).status_code for _ in range(6)]
    assert codigos == [401] * 5 + [429]

# BR-ACCESO-06: sesión vigente leída de la base en cada petición

def test_br_acceso_06_cerrar_la_sesion_vence_la_cookie_y_la_fila(api: object) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    token = cliente.cookies.get("abet_sesion")
    cierre = cliente.delete("/api/sesion")
    assert cierre.status_code == 204 and cierre.content == b""
    assert "max-age=0" in _atributos(_cookie(cierre))
    assert {"max-age=0", "path=/", "samesite=lax"} <= _atributos(_cookie(cierre, "abet_hay_sesion"))
    assert "httponly" not in _atributos(_cookie(cierre, "abet_hay_sesion"))
    fila = api.dueno.execute("SELECT expira_en <= clock_timestamp() FROM acceso.sesion WHERE hash_token = %s",
                             (hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
    assert fila == (True,)
    respuesta = api.cliente().get("/api/sesion", headers={"cookie": f"abet_sesion={token}"})
    assert respuesta.status_code == 401 and respuesta.json() == VENCIDA


def test_br_acceso_06_cerrar_sin_sesion_o_con_una_vencida_responde_204(api: object) -> None:
    assert api.cliente().delete("/api/sesion").status_code == 204
    cliente = api.sesion(A.DOCENTE_410)
    api.dueno.execute("UPDATE acceso.sesion SET creada_en = now() - interval '13 hours',"
                      " expira_en = now() - interval '1 hour'")
    assert cliente.delete("/api/sesion").status_code == 204


def test_br_acceso_06_una_sesion_vencida_no_da_acceso(api: object) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    api.dueno.execute("UPDATE acceso.sesion SET creada_en = now() - interval '2 hours',"
                      " expira_en = now() - interval '1 minute'")
    respuesta = cliente.get("/api/secciones", params={"periodo": A.PERIODO})
    assert respuesta.status_code == 401 and respuesta.json() == VENCIDA


def test_br_acceso_06_un_usuario_dado_de_baja_deja_de_entrar(api: object) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (A.DOCENTE_410,))
    assert cliente.get("/api/sesion").status_code == 401
    assert cliente.get("/api/secciones", params={"periodo": A.PERIODO}).status_code == 401
    otra = _ingresar(api.cliente(), A.DOCENTE_410, api.claves[A.DOCENTE_410])
    assert otra.status_code == 401 and otra.json() == INCORRECTOS


@pytest.mark.parametrize("cabeceras", [{}, {"cookie": "abet_sesion=inventada; abet_hay_sesion=1"}])
def test_br_acceso_06_el_401_de_la_sesion_borra_solo_la_cookie_companera(api: object, cabeceras: dict) -> None:
    respuesta = api.cliente().get("/api/sesion", headers=cabeceras)
    assert respuesta.status_code == 401 and respuesta.json() == VENCIDA
    assert respuesta.headers["cache-control"] == "no-store"
    (aviso,) = respuesta.headers.get_list("set-cookie")
    assert aviso.startswith("abet_hay_sesion=")
    assert {"max-age=0", "path=/", "samesite=lax", "secure"} <= _atributos(aviso)
    assert "httponly" not in _atributos(aviso)


def test_br_acceso_06_las_demas_rutas_y_el_get_con_sesion_no_tocan_la_cookie_companera(api: object) -> None:
    assert "set-cookie" not in api.cliente().get("/api/secciones").headers
    assert "set-cookie" not in api.sesion(A.DOCENTE_410).get("/api/sesion").headers


@pytest.mark.parametrize("ruta", ["/api/sesion", "/api/secciones", "/api/cargas/1", "/api/cargas/1/r17.xlsx"])
def test_br_acceso_06_sin_sesion_ninguna_ruta_de_datos_responde(api: object, ruta: str) -> None:
    respuesta = api.cliente().get(ruta)
    assert respuesta.status_code == 401 and respuesta.json() == VENCIDA


def test_br_acceso_06_una_cookie_inventada_no_da_acceso(api: object) -> None:
    cabecera = {"cookie": f"abet_sesion={secrets.token_urlsafe(32)}"}
    assert api.cliente().get("/api/sesion", headers=cabecera).status_code == 401


# Arranque y configuración (sección 1 del contrato)

def _entorno(**valores: str) -> dict[str, str]:
    entorno = {"DATABASE_URL": "host=/tmp/abet dbname=abet user=abet_app", "SESION_SECRETO": secrets.token_hex(32),
               "PERIODO_VIGENTE": "2026-2", "CONJUNTO_REGLAS": "R-2026-BORRADOR"}
    entorno.update(valores)
    return {clave: valor for clave, valor in entorno.items() if valor != ""}



def test_la_representacion_de_los_ajustes_no_muestra_el_secreto_ni_la_base() -> None:
    secreto, clave_base = secrets.token_hex(32), secrets.token_hex(12)
    ajustes = Ajustes.desde_entorno(_entorno(SESION_SECRETO=secreto,
                                             DATABASE_URL=f"host=/tmp/abet dbname=abet user=abet_app password={clave_base}"))
    assert secreto not in repr(ajustes) and clave_base not in repr(ajustes)
    assert "periodo_vigente='2026-2'" in repr(ajustes)


def test_la_representacion_de_la_api_de_prueba_no_muestra_las_contrasenas(api: object) -> None:
    clave = api.asignar(A.DOCENTE_410)
    assert clave not in repr(api) and api.ajustes.sesion_secreto not in repr(api)

def test_la_configuracion_sale_del_entorno_con_la_guardia_encendida_si_falta() -> None:
    ajustes = Ajustes.desde_entorno(_entorno())
    assert ajustes.periodo_vigente == "2026-2" and ajustes.carga.conjunto_reglas == "R-2026-BORRADOR"
    assert ajustes.carga.guardia_datos_inventados is True and ajustes.cookie_segura is True
    assert Ajustes.desde_entorno(_entorno(GUARDIA_DATOS_INVENTADOS="no")).carga.guardia_datos_inventados is True
    assert Ajustes.desde_entorno(_entorno(GUARDIA_DATOS_INVENTADOS="0")).carga.guardia_datos_inventados is False


@pytest.mark.parametrize(("valor", "esperado"), [(None, False), ("", False), ("   ", False), ("0", False),
                                                  (" 1 ", True), ("1", True)])
def test_us146_exigir_clasificacion_vale_0_si_falta_o_esta_en_blanco_y_1_si_dice_1(
        valor: str | None, esperado: bool) -> None:
    # T033 de la spec 017 (FR-041). Ajustes.desde_entorno() la lee una sola vez, y el valor vacío equivale a 0.
    entorno = _entorno() if valor is None else {**_entorno(), "EXIGIR_CLASIFICACION": valor}
    assert Ajustes.desde_entorno(entorno).exigir_clasificacion is esperado


@pytest.mark.parametrize("valor", ["si", "2", "true", "-1", "01", "0.0"])
def test_us146_un_valor_ajeno_de_exigir_clasificacion_impide_el_arranque(valor: str) -> None:
    with pytest.raises(ConfiguracionDeLaApi, match=r"EXIGIR_CLASIFICACION.*0.*1") as falla:
        Ajustes.desde_entorno({**_entorno(), "EXIGIR_CLASIFICACION": valor})
    assert valor not in str(falla.value)


@pytest.mark.parametrize("variable", ["DATABASE_URL", "SESION_SECRETO", "PERIODO_VIGENTE", "CONJUNTO_REGLAS"])
def test_sin_una_variable_obligatoria_la_api_no_arranca(variable: str) -> None:
    with pytest.raises(ConfiguracionDeLaApi, match=variable):
        Ajustes.desde_entorno(_entorno(**{variable: ""}))


def test_un_secreto_corto_no_arranca() -> None:
    with pytest.raises(ConfiguracionDeLaApi, match="SESION_SECRETO"):
        Ajustes.desde_entorno(_entorno(SESION_SECRETO=secrets.token_hex(8)))


def test_la_cookie_sin_secure_solo_se_admite_con_una_base_local_fuera_de_vercel() -> None:
    assert Ajustes.desde_entorno(_entorno(ABET_COOKIE_SIN_SECURE="1")).cookie_segura is False
    with pytest.raises(ConfiguracionDeLaApi, match="ABET_COOKIE_SIN_SECURE"):
        Ajustes.desde_entorno(_entorno(ABET_COOKIE_SIN_SECURE="1", VERCEL="1"))
    with pytest.raises(ConfiguracionDeLaApi, match="ABET_COOKIE_SIN_SECURE"):
        Ajustes.desde_entorno(_entorno(ABET_COOKIE_SIN_SECURE="1",
                                       DATABASE_URL="host=ep-ejemplo.neon.tech dbname=abet user=abet_app"))


@pytest.mark.parametrize(("cambio", "mensaje"), [
    ({"periodo_vigente": "2027-1"}, "PERIODO_VIGENTE 2027-1 no existe en abet.periodo"),
    # Desde la spec 008 el mensaje nombra la carrera con plan que no tiene el conjunto (BR-PERIODO-06).
    ({"carga": A.Configuracion(conjunto_reglas="R-NO-EXISTE")}, "CONJUNTO_REGLAS R-NO-EXISTE no existe para la carrera AMB."),
])
def test_la_api_se_detiene_si_la_base_no_tiene_el_periodo_o_las_reglas(api: object, cambio: dict, mensaje: str) -> None:
    with pytest.raises(ConfiguracionDeLaApi, match=mensaje), TestClient(crear_app(replace(api.ajustes, **cambio))):
        pass


def test_la_api_no_arranca_con_un_rol_de_administracion(api: object) -> None:
    ajustes = replace(api.ajustes, database_url=api.base.conexion)
    with pytest.raises(ConfiguracionDeLaApi, match="rol de la aplicación"), TestClient(crear_app(ajustes)):
        pass


def test_vercel_env_dice_de_que_entorno_es_el_despliegue() -> None:
    assert Ajustes.desde_entorno(_entorno()).entorno_vercel is None
    assert Ajustes.desde_entorno(_entorno(VERCEL="1", VERCEL_ENV="preview")).entorno_vercel == "preview"
    with pytest.raises(ConfiguracionDeLaApi, match="VERCEL_ENV"):
        Ajustes.desde_entorno(_entorno(VERCEL="1"))
    with pytest.raises(ConfiguracionDeLaApi, match="VERCEL_ENV"):
        Ajustes.desde_entorno(_entorno(VERCEL_ENV="staging"))


def _comentar(api: object, comentario: str | None) -> None:
    """Deja el comentario de la base de la prueba, donde db/plataforma/neon/marcar_entorno.sql guarda la marca."""
    valor = sql.NULL if comentario is None else sql.Literal(comentario)
    api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS {}").format(sql.Identifier(api.dueno.info.dbname), valor))


@pytest.mark.parametrize(("comentario", "entorno"), [
    ("abet.entorno=preview", "preview"), ("abet.entorno=production", "production"), (None, "development"),
    (None, None)])
def test_la_api_arranca_si_la_base_esta_marcada_para_su_entorno_de_vercel(
        api: object, comentario: str | None, entorno: str | None) -> None:
    _comentar(api, comentario)
    with TestClient(crear_app(replace(api.ajustes, entorno_vercel=entorno))) as cliente:
        assert cliente.get("/api/sesion").status_code == 401


@pytest.mark.parametrize(("comentario", "entorno"), [
    ("abet.entorno=production", "preview"), ("abet.entorno=preview", "production"), (None, "preview"),
    (None, "production"), ("Base del piloto", "production"), ("abet.entorno=preview ", "preview")])
def test_la_api_no_arranca_contra_la_base_de_otro_entorno_de_vercel(
        api: object, comentario: str | None, entorno: str) -> None:
    _comentar(api, comentario)
    with pytest.raises(ConfiguracionDeLaApi, match=f"el despliegue es de {entorno}"), \
            TestClient(crear_app(replace(api.ajustes, entorno_vercel=entorno))):
        pass


def test_una_ruta_que_no_existe_responde_con_un_texto_en_espanol(api: object) -> None:
    respuesta = api.cliente().get("/api/no-existe")
    assert respuesta.status_code == 404 and respuesta.json() == {"detail": "La ruta no existe."}


# BR-ACCESO-02: contraseña asignada con hash Argon2id

def test_br_acceso_02_el_comando_guarda_solo_el_hash_argon2id(api: object) -> None:
    clave = secrets.token_urlsafe(18)
    entorno = {**os.environ, "DATABASE_URL": api.base.conexion}
    corrida = subprocess.run([sys.executable, str(ASIGNAR), "--correo", A.DOCENTE_410], input=clave + "\n",
                             env=entorno, capture_output=True, text=True, check=False)
    assert corrida.returncode == 0, corrida.stderr
    assert clave not in corrida.stdout + corrida.stderr
    hash_clave = api.uno("SELECT hash_clave FROM acceso.credencial c JOIN acceso.usuario_autorizado u"
                         " USING (usuario_id) WHERE u.correo = %s", A.DOCENTE_410)
    assert hash_clave.startswith("$argon2id$")
    volcado = api.dueno.execute(
        "SELECT string_agg(t::text, ' ') FROM (SELECT row_to_json(x)::text AS t FROM acceso.credencial x"
        " UNION ALL SELECT row_to_json(x)::text FROM acceso.usuario_autorizado x) filas").fetchone()[0]
    assert clave not in volcado
    assert _ingresar(api.cliente(), A.DOCENTE_410, clave).status_code == 200


def test_br_acceso_02_el_comando_no_asigna_a_un_correo_desconocido(api: object) -> None:
    entorno = {**os.environ, "DATABASE_URL": api.base.conexion}
    corrida = subprocess.run([sys.executable, str(ASIGNAR), "--correo", "desconocido@example.invalid"],
                             input=secrets.token_urlsafe(18) + "\n", env=entorno, capture_output=True, text=True,
                             check=False)
    assert corrida.returncode == 1
    assert api.uno("SELECT count(*) FROM acceso.credencial") == 0


def test_br_acceso_02_el_comando_rechaza_una_contrasena_vacia(api: object) -> None:
    entorno = {**os.environ, "DATABASE_URL": api.base.conexion}
    corrida = subprocess.run([sys.executable, str(ASIGNAR), "--correo", A.DOCENTE_410], input="\n", env=entorno,
                             capture_output=True, text=True, check=False)
    assert corrida.returncode == 2
    assert api.uno("SELECT count(*) FROM acceso.credencial") == 0


# Spec 025 (T630 y T631, US-321, FR-276, AD-417 y BR-ACCESO-29). coordina_en_periodo_vigente son los cursos cuyo R-18 escribe la
# cuenta en el periodo vigente, con la condición de puede_analizar_curso(), en orden y sin repetidos.

COORDINA = "coordina.025@example.invalid"


def _fila_de_asignatura(api: object, correo: str, asignatura: str, periodo: str) -> None:
    api.dueno.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
                      " SELECT u.usuario_id, a.asignatura_id, p.periodo_id FROM acceso.usuario_autorizado u,"
                      " abet.asignatura a, abet.periodo p WHERE u.correo = %s AND a.codigo = %s AND p.codigo = %s",
                      (correo, asignatura, periodo))


def test_br_acceso_29_cursos_que_coordina_da_solo_las_filas_de_asignatura_del_periodo_en_orden(api: object) -> None:
    C.sembrar_450004(api.dueno)
    usuario_id = C.cuenta_coordinador(api.dueno, COORDINA, carrera="AMB", asignatura="450010")
    _fila_de_asignatura(api, COORDINA, "450002", A.PERIODO)
    _fila_de_asignatura(api, COORDINA, "450004", "2026-1")
    # Dos filas del mismo curso, en 2026-2 y en 2026-1: cada periodo lo cuenta una vez y solo el suyo (V1_21 impide otra cuenta).
    _fila_de_asignatura(api, COORDINA, "450002", "2026-1")
    assert permisos.cursos_que_coordina(api.dueno, usuario_id, A.PERIODO) == ["450002", "450010"]
    assert permisos.cursos_que_coordina(api.dueno, usuario_id, "2026-1") == ["450002", "450004"]
    assert permisos.cursos_que_coordina(api.dueno, usuario_id, "2025-2") == []
    # La misma condición que la escritura del R-18: cada curso de la lista lo escribe y ninguno fuera de ella.
    for curso in ("450002", "450004", "450010"):
        esperado = curso in ("450002", "450010")
        assert permisos.puede_analizar_curso(api.dueno, usuario_id, A.PERIODO, curso) is esperado, curso


def test_br_acceso_29_el_profesor_la_carrera_sola_y_la_cuenta_inactiva_no_coordinan_cursos(api: object) -> None:
    solo_carrera = C.cuenta_coordinador(api.dueno, "solo.carrera.025@example.invalid", carrera="AMB")
    inactiva = C.cuenta_coordinador(api.dueno, COORDINA, asignatura="450010")
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id = %s", (inactiva,))
    profesor = C.usuario(api.dueno, A.DOCENTE_410)
    for usuario_id in (solo_carrera, inactiva, profesor):
        assert permisos.cursos_que_coordina(api.dueno, usuario_id, A.PERIODO) == [], usuario_id


def test_br_acceso_29_post_y_get_de_la_sesion_traen_los_cursos_que_coordina(api: object) -> None:
    C.cuenta_coordinador(api.dueno, COORDINA, asignatura="450010")
    _fila_de_asignatura(api, COORDINA, "450002", "2026-1")
    cliente = api.cliente()
    ingreso = _ingresar(cliente, COORDINA, api.asignar(COORDINA))
    assert ingreso.status_code == 200
    assert ingreso.json() == {"correo": COORDINA, "rol": "COORDINADOR", "dicta_en_periodo_vigente": False,
                              "coordina_en_periodo_vigente": ["450010"]}
    actual = cliente.get("/api/sesion").json()
    assert actual["coordina_en_periodo_vigente"] == ["450010"]
    assert actual["alcance"] == {"tipo": "CURSO", "carreras": [], "asignaturas": ["450002", "450010"]}


def test_br_acceso_29_el_profesor_trae_una_lista_vacia_y_el_esquema_la_declara(api: object) -> None:
    cliente = api.cliente()
    ingreso = _ingresar(cliente, A.DOCENTE_410, api.asignar(A.DOCENTE_410))
    assert ingreso.json()["coordina_en_periodo_vigente"] == []
    assert cliente.get("/api/sesion").json()["coordina_en_periodo_vigente"] == []
    esquema = crear_app().openapi()
    for metodo in ("post", "get"):
        respuesta = esquema["paths"]["/api/sesion"][metodo]["responses"]["200"]["content"]["application/json"]
        nombre = respuesta["schema"]["$ref"].rsplit("/", 1)[1]
        propiedades = esquema["components"]["schemas"][nombre]
        assert "coordina_en_periodo_vigente" in propiedades["required"], metodo
        assert propiedades["properties"]["coordina_en_periodo_vigente"]["items"]["type"] == "string", metodo
