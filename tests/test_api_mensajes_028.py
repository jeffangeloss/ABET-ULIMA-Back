"""Pruebas de las rutas 39 a 42 de los mensajes (spec 028, entrega 2, T984 y T985), con el rol de la aplicación y datos inventados.

Los escenarios de los .feature viven en tests/aceptacion/pasos. Aquí van los bordes que un .feature no nombra. Los esperados van escritos
a mano.
"""

from __future__ import annotations

import json
import logging
import os
import re
import runpy
import socket
import subprocess
import sys
import time
import unicodedata
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx
import psycopg
import pytest

from app import configuracion, permisos
from app.rutas import mejora, mensajes

RAIZ = Path(__file__).resolve().parent.parent
M = runpy.run_path(str(Path(__file__).with_name("avisos_de_prueba.py")))["_modulo"]("mensajes_de_prueba")
V, A, C = M.V, M.A, M.C
sembrada, plantilla, mundo, base, api = V.sembrada, V.plantilla, V.mundo, A.base, A.api
pytestmark = pytest.mark.base
P901, P902, P903, COORD = M.P901, M.P902, M.P903, M.COORD
CAMPOS = {"asignatura", "lado", "secciones", "sin_leer", "ultimo_en", "puede_escribir"}


# parte_de_la_conversacion()


def test_parte_da_un_solo_papel_por_cuenta_y_curso(api: Any, mundo: dict[str, Any]) -> None:
    ids = mundo["usuario"]

    def lado(cuenta: str, profesor: str | None = None) -> str | None:
        parte = permisos.parte_de_la_conversacion(api.dueno, ids[cuenta], C.PERIODO, V.CURSO, ids[profesor] if profesor else None)
        return parte.lado if parte else None

    assert lado(P902) == "PROFESOR" and lado(COORD, P902) == "COORDINACION"
    # Con profesor la cuenta actúa como coordinación y sin él como docente.
    assert lado(P902, P902) is None and lado(COORD) is None and lado(P901, P902) is None
    assert lado(V.DIRECCION) is None and lado(V.DIRECCION, P902) is None and lado(V.COORD_OTRO_CURSO, P902) is None
    # Quien dicta y coordina es la coordinación, y no conversa consigo mismo.
    V.dictar(api.dueno, mundo, COORD, "902")
    assert lado(COORD) is None and lado(COORD, COORD) is None and lado(COORD, P902) == "COORDINACION"
    # El Director que dicta entra como docente, y una fila docente fuera del alcance no da nada.
    V.dictar(api.dueno, mundo, V.DIRECCION, "903")
    V.dictar(api.dueno, mundo, V.COORD_OTRO_CURSO, "902")
    assert lado(V.DIRECCION) == "PROFESOR" and lado(COORD, V.DIRECCION) == "COORDINACION"
    assert lado(V.COORD_OTRO_CURSO) is None and lado(COORD, V.COORD_OTRO_CURSO) is None


def test_una_conversacion_sin_mensajes_no_da_acceso_a_quien_dejo_el_curso(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, P902, [])
    V.dejar_de_dictar(api.dueno, mundo, P902, "902")
    assert M.leer(api, mundo, COORD).status_code == 403
    assert P902 not in str(M.lista(api, COORD)) and len(M.lista(api, COORD)) == 2


# Ruta 39


def test_la_39_trae_los_campos_y_el_orden_del_contrato(api: Any, mundo: dict[str, Any]) -> None:
    M.nombrar(api.dueno)
    M.conversar(api.dueno, mundo, P902, [(P902, "Mensaje inventado")], enviado_en="2026-12-20 15:00:00.5+00")
    V.dictar(api.dueno, mundo, P903, "901")
    ids = mundo["usuario"]
    primero, segundo = sorted((ids[P901], ids[P903]))
    secciones = {ids[P901]: ["901"], ids[P903]: ["901", "903"]}
    api.dueno.execute("UPDATE acceso.coordinacion_alcance SET asignado_en = '2026-12-01 00:00+00'")
    vacia = {"asignatura": V.CURSO, "lado": "COORDINACION", "sin_leer": 0, "ultimo_en": None, "puede_escribir": True, "docente": None}
    assert M.lista(api, COORD) == [
        {**vacia, "secciones": secciones[primero], "profesor": primero},
        {**vacia, "secciones": secciones[segundo], "profesor": segundo},
        {**vacia, "secciones": ["902"], "profesor": ids[P902], "docente": M.NOMBRES[P902], "sin_leer": 1,
         "ultimo_en": "2026-12-20T10:00:00-05:00"}]
    [suya] = M.lista(api, P902)
    assert set(suya) == CAMPOS
    assert suya == {"asignatura": V.CURSO, "lado": "PROFESOR", "secciones": ["902"], "sin_leer": 0,
                    "ultimo_en": "2026-12-20T10:00:00-05:00", "puede_escribir": True}


def test_la_39_deja_al_final_del_curso_a_quien_lo_dejo(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, P901, [(P901, "Mensaje inventado")])
    V.dejar_de_dictar(api.dueno, mundo, P901, "901")
    assert [(c["secciones"], c["puede_escribir"]) for c in M.lista(api, COORD)] == [(["902"], True), (["903"], True), ([], False)]


def test_la_39_ordena_las_secciones_por_su_numero(api: Any, mundo: dict[str, Any]) -> None:
    # Hoy ck_seccion_numero solo admite cifras. Se quita para comprobar que una sección con letras no da error.
    api.dueno.execute("ALTER TABLE abet.seccion DROP CONSTRAINT ck_seccion_numero")
    nuevas = {(V.CURSO, numero): C.seccion(api.dueno, V.CURSO, numero) for numero in ("851", "1002", "10A", "A1")}
    ampliado = {**mundo, "seccion": {**mundo["seccion"], **nuevas}}
    for docente, numeros in ((P901, ("1002", "10A", "851")), (P902, ("1002",)), (P903, ("A1", "10A"))):
        for numero in numeros:
            V.dictar(api.dueno, ampliado, docente, numero)
    V.dejar_de_dictar(api.dueno, mundo, P902, "902")
    V.dejar_de_dictar(api.dueno, mundo, P903, "903")
    assert [c["secciones"] for c in M.lista(api, COORD)] == [["851", "901", "1002", "10A"], ["1002"], ["10A", "A1"]]
    assert M.leer(api, mundo, COORD, P903).status_code == 200


def test_la_39_usa_el_periodo_vigente_y_rechaza_uno_mal_formado(api: Any, mundo: dict[str, Any]) -> None:
    assert M.lista(api, P902) == M.lista(api, P902, periodo=C.PERIODO)
    assert M.lista(api, P902, periodo="2031-1") == [] and M.lista(api, V.DIRECCION) == [] and M.lista(api, V.SIN_FILAS) == []
    malo = api.sesion(P902).get("/api/conversaciones", params={"periodo": "2026"})
    assert (malo.status_code, malo.json()) == (422, {"detail": "El periodo no tiene la forma AAAA-C."})


def test_un_docente_sin_coordinacion_ni_mensajes_lee_vacio_y_no_sale_en_su_lista(api: Any, mundo: dict[str, Any]) -> None:
    V.dar_de_baja(api.dueno, COORD)
    assert M.lista(api, P901) == []
    assert M.leer(api, mundo, P901, P901).json() == {"mensajes": [], "hay_mas": False, "puede_escribir": False}


def test_quien_coordino_y_dejo_de_hacerlo_queda_como_un_docente_retirado(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, P902, [(P902, "Mensaje inventado")])
    M.coordinar(api.dueno, mundo, P902)
    assert mundo["usuario"][P902] not in [c["profesor"] for c in M.lista(api, P902)] and M.lista(api, COORD) == []
    # La cuenta sigue con su fila de la 902, que está fuera de su alcance de coordinación, así que ya no es docente del curso.
    M.coordinar(api.dueno, mundo, COORD)
    [hilo] = [c for c in M.lista(api, COORD) if c["profesor"] == mundo["usuario"][P902]]
    assert (hilo["secciones"], hilo["puede_escribir"]) == ([], False) and M.lista(api, P902) == []


# Ruta 40


def test_la_40_trae_los_campos_del_contrato(api: Any, mundo: dict[str, Any]) -> None:
    [uno] = M.conversar(api.dueno, mundo, P902, [(COORD, "Línea\ny otra")], enviado_en="2026-12-20 15:00:00+00")
    respuesta = M.leer(api, mundo, P902)
    assert respuesta.headers["cache-control"] == "no-store"
    assert respuesta.json() == {"hay_mas": False, "puede_escribir": True, "mensajes": [
        {"mensaje_id": uno, "lado": "COORDINACION", "texto": "Línea\ny otra", "enviado_en": "2026-12-20T10:00:00-05:00"}]}


@pytest.mark.parametrize("cambios", [
    {"desde": "0"}, {"desde": "-1"}, {"desde": "x"}, {"desde": ""}, {"desde": "1.0"}, {"desde": "١"}, {"antes": "0"}, {"antes": "+1"},
    {"desde": "1", "antes": "2"}, {"profesor": "0"}, {"profesor": "x"}, {"profesor": ""}, {"profesor": "-3"}])
def test_un_entero_mal_formado_de_la_consulta_da_el_422_generico(api: Any, mundo: dict[str, Any], cambios: dict[str, str]) -> None:
    respuesta = M.leer(api, mundo, P902, **cambios)
    assert (respuesta.status_code, respuesta.json()) == (422, M.FORMA)


@pytest.mark.parametrize("ruta", ["leer", "marcar"])
def test_el_periodo_y_el_curso_son_obligatorios_y_van_antes_que_el_permiso(api: Any, mundo: dict[str, Any], ruta: str) -> None:
    pedir = (lambda **c: M.leer(api, mundo, P901, **c)) if ruta == "leer" else (lambda **c: M.marcar(api, mundo, P901, 1, **c))
    sin_periodo, sin_curso = pedir(periodo=None), pedir(asignatura=None)
    assert (sin_periodo.status_code, sin_periodo.json()) == (422, {"detail": "El periodo no tiene la forma AAAA-C."})
    assert sin_curso.status_code == 422
    assert (pedir().status_code, pedir().json()) == (403, M.AJENA)


@pytest.mark.parametrize("enorme", ["2147483648", "9" * 18, "9" * 40, "9" * 5000])
def test_un_numero_enorme_no_da_un_500(api: Any, mundo: dict[str, Any], enorme: str) -> None:
    M.conversar(api.dueno, mundo, P902, [(P902, "Mensaje inventado")])
    assert M.leer(api, mundo, P902, desde=enorme).json()["mensajes"] == []
    assert len(M.leer(api, mundo, P902, antes=enorme).json()["mensajes"]) == 1
    assert M.leer(api, mundo, COORD, profesor=enorme).status_code == 403


def test_desde_y_antes_no_muestran_nada_de_otra_conversacion(api: Any, mundo: dict[str, Any]) -> None:
    [ajeno] = M.conversar(api.dueno, mundo, P901, [(P901, "Mensaje de otra conversación")])
    [propio] = M.conversar(api.dueno, mundo, P902, [(P902, "Mensaje propio")])
    assert [m["mensaje_id"] for m in M.leer(api, mundo, P902, desde=str(ajeno)).json()["mensajes"]] == [propio]
    assert M.leer(api, mundo, P902, antes=str(propio)).json() == {"mensajes": [], "hay_mas": False, "puede_escribir": True}


@pytest.mark.parametrize("total, hay_mas", [(50, False), (51, True)])
def test_hay_mas_solo_si_queda_alguno(api: Any, mundo: dict[str, Any], total: int, hay_mas: bool) -> None:
    [primero, *resto] = M.conversar(api.dueno, mundo, P902, [(P902, f"Mensaje {n}") for n in range(total + 1)])
    nuevos = M.leer(api, mundo, P902, desde=str(primero)).json()
    assert [m["mensaje_id"] for m in nuevos["mensajes"]] == resto[:50] and nuevos["hay_mas"] is hay_mas


# Ruta 42


@pytest.mark.parametrize("cuerpo", [{}, [], {"hasta": None}, {"hasta": "1"}, {"hasta": True}, {"hasta": 1.0}, {"hasta": 0}, {"hasta": -1},
                                    {"hasta": 2**31}, {"hasta": 10**30}, {"hasta": 1, "otro": 1}])
def test_la_42_rechaza_un_cuerpo_de_otra_forma(api: Any, mundo: dict[str, Any], cuerpo: Any) -> None:
    M.conversar(api.dueno, mundo, P902, [(COORD, "Mensaje inventado")])
    respuesta = api.sesion(P902).post("/api/conversaciones/lectura", params=M.consulta(mundo, P902, P902), json=cuerpo)
    assert (respuesta.status_code, respuesta.json()) == (422, M.FORMA)
    assert api.uno("SELECT count(*) FROM acceso.conversacion_lectura") == 0


def test_la_42_da_el_403_antes_que_el_422_del_cuerpo(api: Any, mundo: dict[str, Any]) -> None:
    assert (M.marcar(api, mundo, P901, "x").status_code, M.marcar(api, mundo, P902, "x").status_code) == (403, 422)


def test_la_42_anota_en_el_registro_el_curso_y_los_que_quedan(api: Any, mundo: dict[str, Any], caplog: pytest.LogCaptureFixture) -> None:
    primero, _ = M.conversar(api.dueno, mundo, P902, [(COORD, texto) for texto in M.DOS])
    with caplog.at_level(logging.WARNING):
        assert M.marcar(api, mundo, P902, primero).status_code == 204
    assert M.lineas(caplog, "conversacion_leida") == [
        f"evento=conversacion_leida usuario_id={mundo['usuario'][P902]} periodo={C.PERIODO} asignatura={V.CURSO} sin_leer=1"]


# Ruta 41

UN_ENVIO = "3f2b8c1e-9a47-4d6b-8e21-5c0d7f9a1b2c"
LARGO = {"detail": "Escriba un mensaje de 1 a 1000 caracteres."}
CON_CONTROL = {"detail": "El texto trae caracteres que no se pueden guardar."}
CON_CODIGOS = {"detail": "El mensaje no puede llevar códigos ni correos. Escríbalo sin datos de estudiantes."}
CLAVE_USADA = {"detail": "Ese envío ya se usó con otro mensaje. Escriba el mensaje otra vez."}
CERRADO = {"detail": "La conversación es de un periodo anterior y solo se puede leer."}
SIN_DOCENTE = {"detail": "El docente ya no dicta este curso en el periodo."}
SIN_COORDINACION = {"detail": "El curso no tiene coordinación en este periodo."}


def _es(respuesta: Any, estado: int, cuerpo: dict[str, str]) -> bool:
    return (respuesta.status_code, respuesta.json(), respuesta.headers["cache-control"]) == (estado, cuerpo, "no-store")


def test_la_41_responde_el_mensaje_normalizado_y_el_reintento_el_mismo(api: Any, mundo: dict[str, Any]) -> None:
    nuevo = M.enviar(api, mundo, P902, "Revisio\u0301n\r\nlista", clave=UN_ENVIO)
    assert nuevo.status_code == 201 and nuevo.headers["cache-control"] == "no-store"
    cuerpo = nuevo.json()
    assert set(cuerpo) == {"mensaje_id", "lado", "texto", "enviado_en"} and cuerpo["enviado_en"].endswith("-05:00")
    assert (cuerpo["lado"], cuerpo["texto"]) == ("PROFESOR", "Revisi\u00f3n\nlista")
    # El reintento puede llegar con otra escritura del mismo texto.
    otra_vez = M.enviar(api, mundo, P902, "Revisi\u00f3n\nlista", clave=UN_ENVIO)
    assert (otra_vez.status_code, otra_vez.json()) == (200, cuerpo)
    assert M.leer(api, mundo, COORD).json()["mensajes"] == [cuerpo]


@pytest.mark.parametrize("cuerpo", [
    {}, [], None, {"texto": "Hola"}, {"clave_envio": UN_ENVIO}, {"texto": None, "clave_envio": UN_ENVIO}, {"texto": 5, "clave_envio": UN_ENVIO},
    {"texto": "Hola", "clave_envio": None}, {"texto": "Hola", "clave_envio": UN_ENVIO.upper()},
    {"texto": "Hola", "clave_envio": UN_ENVIO.replace("-", "")}, {"texto": "Hola", "clave_envio": "{" + UN_ENVIO + "}"},
    {"texto": "Hola", "clave_envio": UN_ENVIO + "\n"}, {"texto": "Hola", "clave_envio": UN_ENVIO, "lado": "COORDINACION"}])
def test_la_41_rechaza_un_cuerpo_de_otra_forma(api: Any, mundo: dict[str, Any], cuerpo: Any) -> None:
    respuesta = api.sesion(P902).post("/api/conversaciones/mensajes", params=M.consulta(mundo, P902, P902), json=cuerpo)
    assert _es(respuesta, 422, M.FORMA) and M.conteos(api) == (0, 0)


@pytest.mark.parametrize("texto, rechazo", [
    ("", LARGO), ("\n\t ", LARGO), ("\u00a0\u2003", LARGO), ("a" * 1001, LARGO), ("99000001 " + "a" * 1000, LARGO), ("a\x00b", CON_CONTROL),
    ("a\rb", CON_CONTROL), ("a\x85b", CON_CONTROL), ("a\x07 99000001", CON_CONTROL), ("a\ud800b", CON_CONTROL),
    ("\udfff" + "a" * 1001, CON_CONTROL), ("a99000001b", CON_CODIGOS), ("persona@example.invalid", CON_CODIGOS)])
def test_la_41_rechaza_el_texto_con_su_mensaje(api: Any, mundo: dict[str, Any], texto: str, rechazo: dict[str, str]) -> None:
    # httpx no codifica un carácter suelto, así que el cuerpo va con sus escapes de JSON.
    respuesta = api.sesion(P902).post("/api/conversaciones/mensajes", params=M.consulta(mundo, P902, P902),
                                      content=json.dumps({"texto": texto, "clave_envio": UN_ENVIO}).encode("ascii"))
    assert _es(respuesta, 422, rechazo) and M.conteos(api) == (0, 0)


@pytest.mark.parametrize("texto", [
    "\u200b", "\u200b" * 3, "\ufeff", "\u2060", "\u3164", "\u115f\u1160", "\uffa0", "\u00ad", "\u200d\ufe0f", "\u2800", "\u180e",
    " \u200b\n\u2800\t", "\U000e0041", "\u200b" * 1001], ids=lambda texto: ascii(texto[:4]))
def test_un_mensaje_sin_nada_visible_no_se_guarda(api: Any, mundo: dict[str, Any], texto: str) -> None:
    assert _es(M.enviar(api, mundo, P902, texto), 422, LARGO) and M.conteos(api) == (0, 0)


@pytest.mark.parametrize("texto", [
    "\U0001f469\u200d\U0001f469\u200d\U0001f467", "\u2764\ufe0f", "\u200bHola\u2060", "a\u00adb", "\u2800.\u2800"], ids=ascii)
def test_un_texto_con_algo_visible_se_guarda_sin_tocarlo(api: Any, mundo: dict[str, Any], texto: str) -> None:
    respuesta = M.enviar(api, mundo, P902, texto)
    assert (respuesta.status_code, respuesta.json()["texto"]) == (201, texto)
    assert api.uno("SELECT texto FROM acceso.mensaje") == texto


# Default_Ignorable_Code_Point de Unicode 17 (DerivedCoreProperties.txt), escrito a mano porque unicodedata no trae esa propiedad.
IGNORABLES = [(0xAD, 0xAD), (0x34F, 0x34F), (0x61C, 0x61C), (0x115F, 0x1160), (0x17B4, 0x17B5), (0x180B, 0x180F), (0x200B, 0x200F),
              (0x202A, 0x202E), (0x2060, 0x206F), (0x3164, 0x3164), (0xFE00, 0xFE0F), (0xFEFF, 0xFEFF), (0xFFA0, 0xFFA0),
              (0xFFF0, 0xFFF8), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A), (0xE0000, 0xE0FFF)]
BLANCOS = {n for n in range(sys.maxunicode + 1) if chr(n).isspace()}
INVISIBLES = BLANCOS | {0x2800} | {n for primero, ultimo in IGNORABLES for n in range(primero, ultimo + 1)}


def test_la_api_y_la_base_juzgan_igual_cada_caracter_invisible_y_sus_vecinos(api: Any) -> None:
    assert len(BLANCOS) == 29
    vecinos = {n + paso for n in INVISIBLES for paso in (-1, 1)} - INVISIBLES
    puntos = [chr(n) for n in sorted(INVISIBLES | vecinos)]
    controles = {c for c in puntos if unicodedata.category(c) == "Cc"}

    def rechazo_de_la_api(texto: str) -> str | None:
        try:
            mensajes._texto_y_clave({"texto": texto, "clave_envio": UN_ENVIO})
        except mejora.Rechazo as rechazo:
            return rechazo.mensaje
        return None

    # La condición sale de la base ya migrada, y recibe el texto normalizado como lo recibe de la ruta.
    condicion = api.uno("SELECT pg_get_expr(conbin, conrelid) FROM pg_constraint WHERE conname = 'ck_mensaje_texto'")
    en_la_base = dict(zip(puntos, (acepta for (acepta,) in api.dueno.execute(
        f"SELECT {condicion} FROM unnest(%s::text[]) WITH ORDINALITY AS t(texto, orden) ORDER BY orden",
        ([unicodedata.normalize("NFC", c) for c in puntos],))), strict=True))
    en_la_api = {c: rechazo_de_la_api(c) for c in puntos}
    assert [ascii(c) for c in puntos if en_la_api[c] != (
        LARGO["detail"] if ord(c) in INVISIBLES else CON_CONTROL["detail"] if c in controles else None)] == []
    assert [ascii(c) for c in puntos if en_la_base[c] != (en_la_api[c] is None)] == []


def test_la_lista_de_invisibles_es_una_sola(api: Any) -> None:
    lista = re.compile(f"[{mensajes.INVISIBLES}]")
    assert {n for n in range(sys.maxunicode + 1) if lista.match(chr(n))} == INVISIBLES
    assert f"[^{mensajes.INVISIBLES}]" in api.uno("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conname = 'ck_mensaje_texto'")


def test_la_41_mide_el_texto_ya_normalizado(api: Any, mundo: dict[str, Any]) -> None:
    assert M.enviar(api, mundo, P902, "o\u0301" * 1000).status_code == 201
    assert M.enviar(api, mundo, P902, "a\r\n" * 500).status_code == 201


def test_la_41_mira_los_errores_en_el_orden_del_contrato(api: Any, mundo: dict[str, Any]) -> None:
    ajena = "/api/conversaciones/mensajes"
    assert api.sesion(P901).post(ajena, params=M.consulta(mundo, P901, P902, periodo="x"), content=b"{").status_code == 422
    assert _es(api.sesion(P901).post(ajena, params=M.consulta(mundo, P901, P902), content=b"{"), 403, M.AJENA)
    [_] = [M.enviar(api, mundo, COORD, "Mensaje inventado", clave=UN_ENVIO)]
    M.conversar(api.dueno, mundo, P902, [(COORD, f"Mensaje {n}") for n in range(9)])
    # Con el cupo agotado y el docente retirado salen, por orden, el 422 del texto, la clave ya usada y el docente.
    V.dejar_de_dictar(api.dueno, mundo, P902, "902")
    assert _es(M.enviar(api, mundo, COORD, "99000001"), 422, CON_CODIGOS)
    assert _es(M.enviar(api, mundo, COORD, "Otro texto", clave=UN_ENVIO), 409, CLAVE_USADA)
    assert M.enviar(api, mundo, COORD, "Mensaje inventado", clave=UN_ENVIO).status_code == 200
    assert _es(M.enviar(api, mundo, COORD, "Otro texto"), 409, SIN_DOCENTE)
    # El periodo va antes que el docente y que la coordinación.
    M.conversar(api.dueno, mundo, P901, [(P901, "Mensaje inventado")])
    cerrado = A.ajustes_de(api.base, periodo_vigente="2026-1")
    V.dejar_de_dictar(api.dueno, mundo, P901, "901")
    cliente = api.cliente(cerrado)
    assert cliente.post("/api/sesion", json={"correo": COORD, "contrasena": api.claves[COORD]}).status_code == 200
    respuesta = cliente.post(ajena, params=M.consulta(mundo, COORD, P901), json={"texto": "Hola", "clave_envio": str(uuid.uuid4())})
    assert _es(respuesta, 409, CERRADO)


def test_un_rechazo_no_deja_creada_la_conversacion(api: Any, mundo: dict[str, Any]) -> None:
    assert M.enviar(api, mundo, COORD, "Mensaje inventado", clave=UN_ENVIO).status_code == 201
    # 409 por la clave, 422 por el texto, 429 por el cupo y 403 por la cuenta, siempre hacia la conversación nueva de la 901.
    assert _es(M.enviar(api, mundo, COORD, "Mensaje inventado", P901, clave=UN_ENVIO), 409, CLAVE_USADA)
    assert M.enviar(api, mundo, COORD, "99000001", P901).status_code == 422
    M.conversar(api.dueno, mundo, P902, [(COORD, f"Mensaje {n}") for n in range(9)])
    assert M.enviar(api, mundo, COORD, "Mensaje inventado", P901).status_code == 429
    assert M.enviar(api, mundo, P903, "Mensaje inventado", P901).status_code == 403
    V.dar_de_baja(api.dueno, COORD)
    assert _es(M.enviar(api, mundo, P901, "Mensaje inventado", P901), 409, SIN_COORDINACION)
    assert M.conteos(api) == (1, 10)


def test_el_cupo_es_de_diez_por_minuto_entre_todas_las_conversaciones(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, P901, [(COORD, f"Mensaje {n}") for n in range(5)])
    M.conversar(api.dueno, mundo, P903, [(COORD, f"Mensaje {n}") for n in range(4)])
    # Los ajenos y los de hace más de un minuto no cuentan.
    M.conversar(api.dueno, mundo, P902, [(P902, f"Mensaje {n}") for n in range(9)])
    api.dueno.execute("UPDATE acceso.mensaje SET enviado_en = clock_timestamp() - interval '61 seconds' WHERE lado = 'PROFESOR'")
    assert M.enviar(api, mundo, COORD, "El décimo").status_code == 201
    assert _es(M.enviar(api, mundo, COORD, "El undécimo"), 429, {"detail": "Envió muchos mensajes seguidos. Espere un minuto."})
    assert M.enviar(api, mundo, P902, "De la otra parte").status_code == 201


# Envíos a la vez, con el orden forzado


def test_la_misma_clave_a_la_vez_guarda_un_solo_mensaje(api: Any, mundo: dict[str, Any]) -> None:
    respuestas = M.enviar_a_la_vez(api, [M.preparar(api, mundo, P902, "Mensaje inventado", clave=UN_ENVIO) for _ in range(2)])
    assert sorted(r.status_code for r in respuestas) == [200, 201] and respuestas[0].json() == respuestas[1].json()
    assert M.conteos(api) == (1, 1)


def test_la_misma_clave_a_la_vez_hacia_dos_docentes_guarda_un_solo_mensaje(api: Any, mundo: dict[str, Any]) -> None:
    respuestas = M.enviar_a_la_vez(api, [M.preparar(api, mundo, COORD, "Mensaje inventado", docente, clave=UN_ENVIO)
                                         for docente in (P901, P903)])
    assert sorted(r.status_code for r in respuestas) == [201, 409] and M.conteos(api) == (1, 1)


def test_dos_envios_a_la_vez_no_pasan_del_cupo(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, P902, [(COORD, f"Mensaje {n}") for n in range(9)])
    respuestas = M.enviar_a_la_vez(api, [M.preparar(api, mundo, COORD, "Mensaje inventado", docente) for docente in (P901, P903)])
    assert sorted(r.status_code for r in respuestas) == [201, 429]
    # Quien recibe el 429 no deja creada su conversación.
    assert M.conteos(api) == (2, 10)


def test_dos_primeros_mensajes_a_la_vez_abren_una_sola_conversacion(api: Any, mundo: dict[str, Any]) -> None:
    respuestas = M.enviar_a_la_vez(api, [M.preparar(api, mundo, cuenta, "Mensaje inventado", P901) for cuenta in (P901, COORD)])
    assert [r.status_code for r in respuestas] == [201, 201] and M.conteos(api) == (1, 2)


def test_el_permiso_se_mira_despues_de_esperar_los_bloqueos(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, P902, [(P902, "Mensaje inventado")])
    pedido = (mundo["usuario"][COORD], C.PERIODO, V.CURSO)
    siguiente = M.preparar(api, mundo, COORD, "Segundo", P901)
    with ThreadPoolExecutor(1) as hilo, configuracion.conectar(A.ajustes_de(api.base)) as otra:
        with otra.transaction():
            # Un envío anterior de la misma cuenta sigue abierto, y el siguiente espera su bloqueo de autor.
            mensajes._enviar(otra, *pedido, mundo["usuario"][P902], "Primero", str(uuid.uuid4()), C.PERIODO)
            segundo = hilo.submit(siguiente)
            M.esperar_bloqueadas(api.dueno, 1)
            M.quitar_coordinacion(api.dueno, mundo)
        assert _es(segundo.result(timeout=30), 403, M.AJENA)
    assert M.conteos(api) == (1, 2)


def test_un_envio_abierto_detiene_al_siguiente_de_su_conversacion(api: Any, mundo: dict[str, Any]) -> None:
    [visto] = M.conversar(api.dueno, mundo, P902, [(P902, "Mensaje inventado")])
    siguiente = M.preparar(api, mundo, COORD, "Segundo")
    with ThreadPoolExecutor(1) as hilo, configuracion.conectar(A.ajustes_de(api.base)) as otra:
        with otra.transaction():
            _, primero = mensajes._enviar(otra, mundo["usuario"][P902], C.PERIODO, V.CURSO, None, "Primero", str(uuid.uuid4()), C.PERIODO)
            segundo = hilo.submit(siguiente)
            M.esperar_bloqueadas(api.dueno, 1)
            assert M.leer(api, mundo, P902, desde=str(visto)).json()["mensajes"] == []
            # Las demás conversaciones no esperan.
            assert M.enviar(api, mundo, P901, "De otra conversación", P901).status_code == 201
        assert segundo.result(timeout=30).status_code == 201
    assert [m["texto"] for m in M.leer(api, mundo, P902, desde=str(visto)).json()["mensajes"]] == ["Primero", "Segundo"]
    assert primero["mensaje_id"] < segundo.result().json()["mensaje_id"]


def test_la_hora_del_envio_es_la_de_guardarlo_y_no_la_de_empezar_a_esperar(api: Any, mundo: dict[str, Any]) -> None:
    espera = M.preparar(api, mundo, COORD, "El que espera")
    with ThreadPoolExecutor(1) as hilo, psycopg.connect(api.base.conexion) as control:
        # El bloqueo de autor de la coordinación queda tomado, así que su envío empieza antes y guarda después que el del docente.
        control.execute(mensajes._BLOQUEO, (f"mensaje-autor:{mundo['usuario'][COORD]}",))
        corrida = hilo.submit(espera)
        M.esperar_bloqueadas(api.dueno, 1)
        primero = M.enviar(api, mundo, P902, "El que confirma antes")
        confirmado = api.uno("SELECT clock_timestamp()")
        control.commit()
        segundo = corrida.result(timeout=30)
    assert (primero.status_code, segundo.status_code) == (201, 201)
    filas = api.dueno.execute("SELECT mensaje_id, enviado_en FROM acceso.mensaje ORDER BY mensaje_id").fetchall()
    assert [m for m, _ in filas] == [primero.json()["mensaje_id"], segundo.json()["mensaje_id"]]
    assert filas[0][1] <= confirmado <= filas[1][1]
    assert api.uno("SELECT col_description('acceso.mensaje'::regclass, attnum) FROM pg_attribute WHERE attrelid = 'acceso.mensaje'::regclass"
                   " AND attname = 'enviado_en'") == "La hora en que se guarda el mensaje, que toma clock_timestamp()."


# El registro de la 41


def test_la_41_anota_cada_respuesta_con_su_estado_y_su_motivo(api: Any, mundo: dict[str, Any], caplog: pytest.LogCaptureFixture) -> None:
    curso = f"periodo={C.PERIODO} asignatura={V.CURSO}"
    with caplog.at_level(logging.INFO):
        M.enviar(api, mundo, P902, "Texto secreto", clave=UN_ENVIO)
        M.enviar(api, mundo, P902, "Texto secreto", clave=UN_ENVIO)
        M.enviar(api, mundo, P902, "Otro secreto", clave=UN_ENVIO)
        M.enviar(api, mundo, P902, "Un secreto con 99000001")
        M.enviar(api, mundo, P901, "Texto secreto")
        # Ni el 401 ni el 422 de la consulta dejan línea.
        M.enviar(api, mundo, None, "Texto secreto")
        M.enviar(api, mundo, P902, "Texto secreto", periodo="mal")
        M.enviar(api, mundo, P902, "Texto secreto", profesor="mal")
    docente, otra = mundo["usuario"][P902], mundo["usuario"][P901]
    assert M.lineas(caplog, "mensaje_enviado") == [f"evento=mensaje_enviado usuario_id={docente} {curso} estado={e}" for e in (201, 200)]
    assert M.lineas(caplog, "mensaje_rechazado") == [
        f"evento=mensaje_rechazado usuario_id={docente} {curso} estado=409 motivo=CLAVE_USADA",
        f"evento=mensaje_rechazado usuario_id={docente} {curso} estado=422 motivo=CODIGO_O_CORREO",
        f"evento=mensaje_rechazado usuario_id={otra} {curso} estado=403 motivo=SIN_ACCESO"]
    assert "secreto" not in caplog.text and UN_ENVIO not in caplog.text


def test_ninguna_salida_del_servidor_lleva_el_texto_ni_en_un_500(api: Any, mundo: dict[str, Any], tmp_path: Path) -> None:
    """El servidor de verdad, con el registro en su nivel más detallado y toda su salida a un archivo (US-398, FR-377)."""
    api.dueno.execute("ALTER TABLE acceso.mensaje ADD CONSTRAINT ck_de_prueba CHECK (texto !~ 'zafiro')")
    with pytest.raises(psycopg.errors.CheckViolation) as falla:
        M.conversar(api.dueno, mundo, P902, [(P902, "zafiro sembrado")])
    assert "zafiro sembrado" in str(falla.value), "el mensaje de PostgreSQL trae la fila entera, y por eso esta prueba hace falta"
    ajustes = api.ajustes
    entorno = {k: v for k, v in os.environ.items() if not k.startswith("VERCEL")} | {
        "DATABASE_URL": ajustes.database_url, "SESION_SECRETO": ajustes.sesion_secreto, "PERIODO_VIGENTE": ajustes.periodo_vigente,
        "CONJUNTO_REGLAS": ajustes.carga.conjunto_reglas, "ABET_COOKIE_SIN_SECURE": "1", "PYTHONUNBUFFERED": "1"}
    with socket.socket() as libre:
        libre.bind(("127.0.0.1", 0))
        puerto = libre.getsockname()[1]
    api.asignar(P902)
    salida = tmp_path / "salida.txt"
    with salida.open("wb") as archivo:
        servidor = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(puerto),
                                     "--log-level", "trace"], env=entorno, stdout=archivo, stderr=subprocess.STDOUT, cwd=RAIZ)
        try:
            with httpx.Client(base_url=f"http://127.0.0.1:{puerto}", timeout=30) as cliente:
                limite = time.monotonic() + 30
                while "Uvicorn running" not in salida.read_text(encoding="utf-8"):
                    assert servidor.poll() is None and time.monotonic() < limite, salida.read_text(encoding="utf-8")
                    time.sleep(0.05)
                assert cliente.post("/api/sesion", json={"correo": P902, "contrasena": api.claves[P902]}).status_code == 200
                respuestas = [cliente.post("/api/conversaciones/mensajes", params=M.consulta(mundo, P902, P902),
                                           json={"texto": texto, "clave_envio": UN_ENVIO})
                              for texto in ("zafiro enviado", "topacio con 99000001", "topacio enviado", "topacio distinto")]
        finally:
            servidor.terminate()
            servidor.wait(timeout=30)
    assert [r.status_code for r in respuestas] == [500, 422, 201, 409]
    assert respuestas[0].json() == {"detail": "Ocurrió un error interno. Intente de nuevo."}
    todo = salida.read_text(encoding="utf-8")
    linea = f"usuario_id={mundo['usuario'][P902]} periodo={C.PERIODO} asignatura={V.CURSO} estado"
    assert f"evento=mensaje_rechazado {linea}=500 motivo=ERROR_INTERNO" in todo and f"evento=mensaje_enviado {linea}=201" in todo
    assert "evento=error_interno tipo=CheckViolation sqlstate=23514 restriccion=ck_de_prueba" in todo
    for prohibido in ("zafiro", "topacio", "99000001", UN_ENVIO, P902, "Failing row", "Traceback"):
        assert prohibido not in todo, prohibido
    assert not any(palabra in r.text for r in (respuestas[0], respuestas[1], respuestas[3]) for palabra in ("zafiro", "topacio"))


# Los sin leer en la ruta 34


def test_la_34_cuenta_lo_mismo_que_la_39(api: Any, mundo: dict[str, Any]) -> None:
    def la_34(cuenta: str) -> tuple[int, int]:
        cuerpo = api.sesion(cuenta).get("/api/avisos").json()
        return cuerpo["conversaciones_sin_leer"], cuerpo["sin_leer"]

    M.conversar(api.dueno, mundo, P901, [(P901, "Mensaje inventado")])
    M.conversar(api.dueno, mundo, P902, [(P902, "Uno"), (P902, "Dos"), (COORD, "Tres")])
    assert [la_34(cuenta) for cuenta in (COORD, P901, P902, P903, V.DIRECCION)] == [(2, 2), (0, 0), (1, 1), (0, 0), (0, 0)]
    assert sum(c["sin_leer"] > 0 for c in M.lista(api, COORD)) == 2
    # Una conversación sin leer de quien dejó el curso sigue contando para la coordinación.
    V.dejar_de_dictar(api.dueno, mundo, P902, "902")
    assert la_34(COORD) == (2, 2) and la_34(P902) == (0, 0)


# Cuántas consultas manda cada lectura


def _muchas_conversaciones(api: Any, mundo: dict[str, Any], cuantas: int) -> None:
    """Más docentes de la 902 con un mensaje cada uno, para que la coordinación tenga una conversación con cada cual."""
    for numero in range(cuantas):
        correo = f"docente.masivo{numero}@example.invalid"
        mundo["usuario"][correo] = C.uno(api.dueno, "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'PROFESOR')"
                                                    " RETURNING usuario_id", (correo,))
        V.dictar(api.dueno, mundo, correo, "902")
        M.conversar(api.dueno, mundo, correo, [(correo, "Mensaje inventado")])


@pytest.mark.parametrize("ruta, esperadas", [("/api/avisos", 10), ("/api/conversaciones", 3), ("/api/conversaciones/mensajes", 4)])
def test_las_consultas_no_crecen_con_las_conversaciones(api: Any, mundo: dict[str, Any], monkeypatch: pytest.MonkeyPatch, ruta: str,
                                                        esperadas: int) -> None:
    M.conversar(api.dueno, mundo, P902, [(P902, "Mensaje inventado")])
    cliente = api.sesion(COORD)
    pedido = M.consulta(mundo, COORD, P902) if ruta.endswith("mensajes") else {}
    cuentas = []
    for _ in range(2):
        with monkeypatch.context() as parche:
            enviadas = M.contar_consultas(parche)
            assert cliente.get(ruta, params=pedido).status_code == 200
            cuentas.append(len(enviadas))
        _muchas_conversaciones(api, mundo, 25) if len(cuentas) == 1 else None
    assert len(M.lista(api, COORD)) == 28
    assert cuentas == [esperadas, esperadas]
