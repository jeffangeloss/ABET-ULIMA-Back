"""Datos y ayudas de las pruebas de los mensajes (spec 028, entrega 2, T984 a T987), sin pruebas propias.

El mundo es el de tests/avisos_de_prueba.py, que ya trae el curso 999001 de 2026-2 con sus tres docentes y su coordinación. Los mensajes
sembrados los inserta la conexión del dueño, sin pasar por la ruta 41. Todo es inventado.
"""

from __future__ import annotations

import importlib.util
import sys
import time
import uuid
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


V = _modulo("avisos_de_prueba")
A, C = V.A, V.C
P901, P902, P903 = (V.PROFESOR[numero] for numero in ("901", "902", "903"))
COORD = V.COORD_CURSO
DOS = ("Primer mensaje inventado", "Segundo mensaje inventado")
AJENA = {"detail": "La conversación no está a su cargo."}
FORMA = {"detail": "La petición no tiene la forma esperada."}
NOMBRES = {P902: "Persona Inventada Dos", COORD: "Persona Inventada Coordinadora"}


def conversar(dueno: psycopg.Connection[Any], mundo: dict[str, Any], docente: str, mensajes: Sequence[tuple[str, str]], *,
              curso: str = V.CURSO, periodo: str = C.PERIODO, enviado_en: str | datetime | None = None) -> list[int]:
    """Siembra los mensajes (autor, texto) en la conversación del docente, que crea si falta, y da sus identificadores en orden."""
    profesor = mundo["usuario"][docente]
    dueno.execute("INSERT INTO acceso.conversacion (periodo_id, asignatura_id, profesor_id)"
                  " SELECT p.periodo_id, a.asignatura_id, %s FROM abet.periodo p, abet.asignatura a WHERE p.codigo = %s AND a.codigo = %s"
                  " ON CONFLICT DO NOTHING", (profesor, periodo, curso))
    conversacion = C.uno(dueno, "SELECT c.conversacion_id FROM acceso.conversacion c JOIN abet.periodo p USING (periodo_id)"
                                " JOIN abet.asignatura a USING (asignatura_id)"
                                " WHERE c.profesor_id = %s AND p.codigo = %s AND a.codigo = %s", (profesor, periodo, curso))
    return [int(C.uno(dueno, "INSERT INTO acceso.mensaje (conversacion_id, autor_id, lado, texto, clave_envio, enviado_en)"
                             " VALUES (%s, %s, %s, %s, %s, coalesce(%s::timestamptz, clock_timestamp())) RETURNING mensaje_id",
                      (conversacion, mundo["usuario"][autor], "PROFESOR" if autor == docente else "COORDINACION", texto,
                       uuid.uuid4(), enviado_en)))
            for autor, texto in mensajes]


def coordinar(dueno: psycopg.Connection[Any], mundo: dict[str, Any], correo: str, curso: str = V.CURSO) -> None:
    """Pasa la coordinación del curso a la cuenta, con la hora de ahora. La base admite una sola (uq_coordinacion_alcance_curso)."""
    dueno.execute("DELETE FROM acceso.coordinacion_alcance ca USING abet.asignatura a WHERE a.asignatura_id = ca.asignatura_id"
                  " AND a.codigo = %s", (curso,))
    dueno.execute("UPDATE acceso.usuario_autorizado SET rol = 'COORDINADOR' WHERE correo = %s", (correo,))
    dueno.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id, asignado_en)"
                  " SELECT %s, a.asignatura_id, p.periodo_id, clock_timestamp() FROM abet.asignatura a, abet.periodo p"
                  " WHERE a.codigo = %s AND p.codigo = %s", (mundo["usuario"][correo], curso, C.PERIODO))


def quitar_coordinacion(dueno: psycopg.Connection[Any], mundo: dict[str, Any], correo: str = COORD) -> None:
    dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s AND asignatura_id IS NOT NULL",
                  (mundo["usuario"][correo],))


def nombrar(dueno: psycopg.Connection[Any]) -> None:
    """Un nombre inventado para la 902 y la coordinación. Los demás docentes quedan sin nombre."""
    dueno.execute("UPDATE acceso.usuario_autorizado SET nombre = NULL")
    for correo, nombre in NOMBRES.items():
        dueno.execute("UPDATE acceso.usuario_autorizado SET nombre = %s WHERE correo = %s", (nombre, correo))


def consulta(mundo: dict[str, Any], cuenta: str | None, docente: str, **cambios: Any) -> dict[str, Any]:
    """Los parámetros con que la cuenta nombra la conversación con el docente, que es quien no manda profesor."""
    pedido: dict[str, Any] = {"periodo": C.PERIODO, "asignatura": V.CURSO}
    if cuenta != docente:
        pedido["profesor"] = mundo["usuario"][docente]
    return {clave: valor for clave, valor in {**pedido, **cambios}.items() if valor is not None}


def lista(api: Any, cuenta: str, **pedido: Any) -> list[dict[str, Any]]:
    respuesta = api.sesion(cuenta).get("/api/conversaciones", params=pedido)
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store", respuesta.text
    cuerpo = respuesta.json()
    assert set(cuerpo) == {"conversaciones", "con_la_carrera"}
    return cuerpo["conversaciones"]  # type: ignore[no-any-return]


def leer(api: Any, mundo: dict[str, Any], cuenta: str | None, docente: str = P902, **cambios: Any) -> Any:
    cliente = api.cliente() if cuenta is None else api.sesion(cuenta)
    return cliente.get("/api/conversaciones/mensajes", params=consulta(mundo, cuenta, docente, **cambios))


def marcar(api: Any, mundo: dict[str, Any], cuenta: str | None, hasta: Any, docente: str = P902, **cambios: Any) -> Any:
    cliente = api.cliente() if cuenta is None else api.sesion(cuenta)
    return cliente.post("/api/conversaciones/lectura", params=consulta(mundo, cuenta, docente, **cambios), json={"hasta": hasta})


def preparar(api: Any, mundo: dict[str, Any], cuenta: str | None, texto: Any, docente: str = P902, *, clave: Any = None,
             **cambios: Any) -> Callable[[], Any]:
    """Un envío por la ruta 41 con la sesión ya abierta, para mandarlo desde otro hilo. Sin clave dada, lleva una nueva."""
    cliente = api.cliente() if cuenta is None else api.sesion(cuenta)
    cuerpo = {"texto": texto, "clave_envio": clave or str(uuid.uuid4())}
    return lambda: cliente.post("/api/conversaciones/mensajes", params=consulta(mundo, cuenta, docente, **cambios), json=cuerpo)


def enviar(*pedido: Any, **cambios: Any) -> Any:
    return preparar(*pedido, **cambios)()


def conteos(api: Any) -> tuple[int, int]:
    """Cuántas conversaciones y cuántos mensajes guarda la base."""
    return api.uno("SELECT count(*) FROM acceso.conversacion"), api.uno("SELECT count(*) FROM acceso.mensaje")


def esperar_bloqueadas(dueno: psycopg.Connection[Any], cuantas: int) -> None:
    """Vuelve cuando esas sesiones de la base esperan un bloqueo, que es el orden que fuerzan las pruebas de envíos a la vez."""
    limite = time.monotonic() + 20
    while (esperan := C.uno(dueno, "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()"
                                   " AND wait_event_type = 'Lock'")) != cuantas:
        assert time.monotonic() < limite, f"esperan {esperan} sesiones y no {cuantas}"
        time.sleep(0.02)


def enviar_a_la_vez(api: Any, envios: Sequence[Callable[[], Any]]) -> list[Any]:
    """Manda los envíos en paralelo con la tabla de mensajes cerrada a escrituras, y la abre cuando todos esperan.

    Mientras está cerrada, cada envío llega hasta donde lo dejan sus propios bloqueos. Sin ellos, todos habrían mirado ya la clave y el
    cupo antes de que el primero guarde, y la prueba falla siempre y no a veces.
    """
    with ThreadPoolExecutor(len(envios)) as hilos, psycopg.connect(api.base.conexion) as control:
        control.execute("LOCK TABLE acceso.mensaje IN EXCLUSIVE MODE")
        corridas = [hilos.submit(envio) for envio in envios]
        esperar_bloqueadas(api.dueno, len(envios))
        control.commit()
        return [corrida.result(timeout=30) for corrida in corridas]


def sin_leer(api: Any, cuenta: str) -> int:
    return sum(conversacion["sin_leer"] for conversacion in lista(api, cuenta))


def lineas(caplog: pytest.LogCaptureFixture, evento: str) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.getMessage().startswith(f"evento={evento} ")]


def contar_consultas(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """La lista donde queda cada consulta que la API manda a la base, sin BEGIN ni COMMIT."""
    enviadas: list[str] = []
    original = psycopg.Cursor.execute

    def anotada(cursor: Any, orden: Any, *argumentos: Any, **opciones: Any) -> Any:
        enviadas.append(str(orden))
        return original(cursor, orden, *argumentos, **opciones)

    monkeypatch.setattr(psycopg.Cursor, "execute", anotada)
    return enviadas
