"""Pruebas de las rutas 34 a 38 de los avisos (spec 028, entrega 1, T966 a T968), con el rol de la aplicación y datos inventados.

Los escenarios de los .feature viven en tests/aceptacion/pasos. Aquí van los bordes que tasks.md pide aparte y los que un .feature
no nombra. Los esperados van escritos a mano.
"""

from __future__ import annotations

import importlib.util
import logging
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

from abet_carga import avisos


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


V = _modulo("avisos_de_prueba")
A, C = V.A, V.C
sembrada, plantilla, mundo, base, api = V.sembrada, V.plantilla, V.mundo, A.base, A.api
AJENO = {"detail": "El aviso no está a su cargo."}
FORMA = {"detail": "La petición no tiene la forma esperada."}


def _lineas(caplog: pytest.LogCaptureFixture, evento: str) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.getMessage().startswith(f"evento={evento} ")]


# Ruta 34


def _avisos(cliente: Any) -> dict[str, Any]:
    respuesta = cliente.get("/api/avisos")
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store", respuesta.text
    return respuesta.json()  # type: ignore[no-any-return]


def test_la_34_trae_la_fecha_del_curso_y_el_recordatorio_con_la_hora_de_lima(api: Any, mundo: dict[str, Any],
                                                                            monkeypatch: pytest.MonkeyPatch) -> None:
    recordatorio = V.recordar(api.dueno, mundo, "902", enviado_en="2026-12-27 13:00:00.123456+00")
    V.fijar_fecha(api.dueno, mundo, "AMB", "2026-12-30")
    V.fijar_ahora(monkeypatch, "2026-12-27T09:00:00-05:00")
    assert _avisos(api.sesion(V.PROFESOR["902"])) == {
        "periodo": "2026-2", "sin_leer": 1,
        "fechas_limite": [{"asignatura": "999001", "fecha": "2026-12-30", "estado": "CERCA", "dias": 3}],
        "recordatorios": [{"recordatorio_id": recordatorio, "seccion_id": mundo["seccion"][(V.CURSO, "902")],
                           "enviado_en": "2026-12-27T08:00:00-05:00", "leido": False}]}


@pytest.mark.parametrize("correo", [V.DIRECCION, V.COORD_CURSO, V.SIN_FILAS])
def test_la_34_de_una_cuenta_que_no_dicta_trae_listas_vacias(api: Any, mundo: dict[str, Any], correo: str) -> None:
    V.recordar(api.dueno, mundo, "902")
    V.fijar_fecha(api.dueno, mundo, "AMB", "2026-12-30")
    assert _avisos(api.sesion(correo)) == {"periodo": "2026-2", "sin_leer": 0, "fechas_limite": [], "recordatorios": []}


def test_la_34_trae_solo_el_ultimo_recordatorio_de_cada_seccion(api: Any, mundo: dict[str, Any]) -> None:
    ultimo = V.recordar(api.dueno, mundo, "902", enviado_en="2026-12-12 09:00-05", leido_en="2026-12-12 10:00-05")
    V.recordar(api.dueno, mundo, "902", enviado_en="2026-12-10 09:00-05")
    cuerpo = _avisos(api.sesion(V.PROFESOR["902"]))
    # El anterior queda sin leer en la base y no cuenta en sin_leer.
    assert [(r["recordatorio_id"], r["leido"]) for r in cuerpo["recordatorios"]] == [(ultimo, True)]
    assert cuerpo["sin_leer"] == 0


def test_la_34_no_trae_un_recordatorio_de_otro_periodo(api: Any, mundo: dict[str, Any]) -> None:
    mundo["seccion"][(V.CURSO, "902")] = C.seccion(api.dueno, V.CURSO, "902", "2026-1")
    V.dictar(api.dueno, mundo, V.PROFESOR["902"], "902")
    V.recordar(api.dueno, mundo, "902")
    assert _avisos(api.sesion(V.PROFESOR["902"]))["recordatorios"] == []


# Ruta 35


def _leido_en(api: Any, recordatorio: int) -> datetime | None:
    return api.uno("SELECT leido_en FROM abet.recordatorio_destinatario WHERE recordatorio_id = %s", recordatorio)  # type: ignore[no-any-return]


def test_la_35_responde_204_sin_cuerpo_y_con_no_store_y_conserva_la_primera_hora(api: Any, mundo: dict[str, Any],
                                                                               caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    recordatorio = V.recordar(api.dueno, mundo, "902")
    cliente = api.sesion(V.PROFESOR["902"])
    horas = []
    for _ in range(2):
        respuesta = cliente.post("/api/avisos/lectura", json={"recordatorios": [recordatorio]})
        assert (respuesta.status_code, respuesta.content, respuesta.headers["cache-control"]) == (204, b"", "no-store")
        horas.append(_leido_en(api, recordatorio))
    assert horas[0] is not None and horas[0] == horas[1]
    assert _avisos(cliente)["sin_leer"] == 0
    cuenta = mundo["usuario"][V.PROFESOR["902"]]
    assert _lineas(caplog, "aviso_leido") == [
        f"evento=aviso_leido usuario_id={cuenta} asignaturas=999001 recordatorios=1 nuevos=1",
        f"evento=aviso_leido usuario_id={cuenta} asignaturas=999001 recordatorios=1 nuevos=0"]


def test_la_35_anota_solo_la_fila_de_la_cuenta_y_admite_uno_viejo(api: Any, mundo: dict[str, Any]) -> None:
    V.dictar(api.dueno, mundo, V.PROFESOR["903"], "902")
    viejo = V.recordar(api.dueno, mundo, "902", correos=[V.PROFESOR["902"], V.PROFESOR["903"]], enviado_en="2026-12-10 09:00-05")
    V.recordar(api.dueno, mundo, "902", enviado_en="2026-12-12 09:00-05")
    respuesta = api.sesion(V.PROFESOR["902"]).post("/api/avisos/lectura", json={"recordatorios": [viejo]})
    assert respuesta.status_code == 204
    leidas = dict(api.dueno.execute("SELECT usuario_id, leido_en IS NOT NULL FROM abet.recordatorio_destinatario"
                                    " WHERE recordatorio_id = %s", (viejo,)).fetchall())
    assert leidas == {mundo["usuario"][V.PROFESOR["902"]]: True, mundo["usuario"][V.PROFESOR["903"]]: False}


@pytest.mark.parametrize("cuerpo", [
    b"no es json", b"[]", b"{}", b'{"recordatorios": null}', b'{"recordatorios": [true]}', b'{"recordatorios": [1.0]}',
    b'{"recordatorios": [1], "otra": 1}'])
def test_la_35_rechaza_un_cuerpo_de_otra_forma(api: Any, cuerpo: bytes) -> None:
    respuesta = api.sesion(V.PROFESOR["902"]).post("/api/avisos/lectura", content=cuerpo)
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA)


@pytest.mark.parametrize("ajeno", [0, -1, 2**31, 2**63, 10**30])
def test_la_35_da_403_y_no_500_con_un_entero_fuera_de_la_base(api: Any, mundo: dict[str, Any], ajeno: int) -> None:
    propio = V.recordar(api.dueno, mundo, "902")
    respuesta = api.sesion(V.PROFESOR["902"]).post("/api/avisos/lectura", json={"recordatorios": [propio, ajeno]})
    assert (respuesta.status_code, respuesta.json()) == (403, AJENO)
    assert _leido_en(api, propio) is None


def test_la_35_admite_50_y_no_51(api: Any, mundo: dict[str, Any]) -> None:
    dias = [V.recordar(api.dueno, mundo, "902", enviado_en=datetime.fromisoformat("2026-10-01T12:00:00-05:00") + timedelta(days=n))
            for n in range(51)]
    cliente = api.sesion(V.PROFESOR["902"])
    assert cliente.post("/api/avisos/lectura", json={"recordatorios": dias}).status_code == 422
    assert cliente.post("/api/avisos/lectura", json={"recordatorios": dias[:50]}).status_code == 204
