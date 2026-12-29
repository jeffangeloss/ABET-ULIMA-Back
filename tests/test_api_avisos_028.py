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
from app import permisos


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
        "periodo": "2026-2", "sin_leer": 1, "conversaciones_sin_leer": 0, "sin_leer_con_la_carrera": 0,
        "fechas_limite": [{"asignatura": "999001", "fecha": "2026-12-30", "estado": "CERCA", "dias": 3}],
        "recordatorios": [{"recordatorio_id": recordatorio, "seccion_id": mundo["seccion"][(V.CURSO, "902")],
                           "enviado_en": "2026-12-27T08:00:00-05:00", "leido": False}]}


@pytest.mark.parametrize("correo", [V.DIRECCION, V.COORD_CURSO, V.SIN_FILAS])
def test_la_34_de_una_cuenta_que_no_dicta_trae_listas_vacias(api: Any, mundo: dict[str, Any], correo: str) -> None:
    V.recordar(api.dueno, mundo, "902")
    V.fijar_fecha(api.dueno, mundo, "AMB", "2026-12-30")
    assert _avisos(api.sesion(correo)) == {
        "periodo": "2026-2", "sin_leer": 0, "conversaciones_sin_leer": 0, "sin_leer_con_la_carrera": 0, "fechas_limite": [], "recordatorios": []}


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


def test_la_35_anota_la_hora_del_reloj_y_no_la_del_comienzo_de_su_transaccion(api: Any, mundo: dict[str, Any]) -> None:
    """La transacción de la lectura empieza antes que el envío. Con now(), la lectura quedaría antes del envío y Q29 la señalaría."""
    cliente = api.sesion(V.PROFESOR["902"])
    with ThreadPoolExecutor(1) as hilo, psycopg.connect(api.base.conexion) as otra:
        recordatorio = V.recordar(otra, mundo, "902")
        # La lectura abre su transacción y espera aquí en su primera consulta, que ve el recordatorio cuando se confirma.
        otra.execute("LOCK TABLE abet.recordatorio_destinatario IN ACCESS EXCLUSIVE MODE")
        espera = hilo.submit(cliente.post, "/api/avisos/lectura", json={"recordatorios": [recordatorio]})
        with pytest.raises(TimeoutError):
            espera.result(timeout=1)
        otra.execute("UPDATE abet.recordatorio SET enviado_en = clock_timestamp() WHERE recordatorio_id = %s", (recordatorio,))
        otra.commit()
        assert espera.result(timeout=20).status_code == 204
    enviado_en = api.uno("SELECT enviado_en FROM abet.recordatorio WHERE recordatorio_id = %s", recordatorio)
    assert _leido_en(api, recordatorio) >= enviado_en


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


# Rutas 36 y 37

CONSULTA = {"periodo": "2026-2", "asignatura": "999001"}
ROL = {"detail": "Esta página es de la Coordinación."}
CURSO_AJENO = {"detail": "El curso no está a su cargo."}
SECCION_AJENA = {"detail": "La sección no está a su cargo."}
SIN_PENDIENTE = {"detail": "La sección no tiene pasos pendientes que recordar."}
SIN_DESTINATARIO = {"detail": "La sección no tiene otro docente a quien recordar."}
RECIENTE = {"detail": "Ya envió un recordatorio a esta sección hoy. Puede enviar otro mañana."}


def _ids(mundo: dict[str, Any], *numeros: str) -> list[int]:
    return [mundo["seccion"][(V.CURSO, numero)] for numero in numeros]


def _enviar(cliente: Any, secciones: Any, **consulta: str) -> Any:
    return cliente.post("/api/recordatorios", params={**CONSULTA, **consulta}, json={"secciones": secciones})


def _guardados(api: Any) -> tuple[int, int]:
    return (api.uno("SELECT count(*) FROM abet.recordatorio"), api.uno("SELECT count(*) FROM abet.recordatorio_destinatario"))


def _seccion_nueva(api: Any, mundo: dict[str, Any], numero: str) -> int:
    """Una sección sin carga con profesor.903, creada después de las del mundo, así que su seccion_id es el mayor."""
    mundo["seccion"][(V.CURSO, numero)] = C.seccion(api.dueno, V.CURSO, numero)
    V.dictar(api.dueno, mundo, V.PROFESOR["903"], numero)
    return int(mundo["seccion"][(V.CURSO, numero)])


def test_la_36_da_cada_seccion_con_su_ultimo_recordatorio_y_la_fecha(api: Any, mundo: dict[str, Any],
                                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    dos = [V.PROFESOR["903"], V.PROFESOR["902"]]
    V.dictar(api.dueno, mundo, V.PROFESOR["902"], "903")
    V.recordar(api.dueno, mundo, "903", enviado_en="2026-12-20 09:00-05", correos=dos, leido_en="2026-12-20 10:00-05")
    ultimo = V.recordar(api.dueno, mundo, "903", enviado_en="2026-12-26 09:00-05", correos=dos)
    api.dueno.execute("UPDATE abet.recordatorio_destinatario SET leido_en = '2026-12-26 11:00-05' WHERE recordatorio_id = %s"
                      " AND usuario_id = %s", (ultimo, mundo["usuario"][V.PROFESOR["903"]]))
    V.recordar(api.dueno, mundo, "902", enviado_en="2026-12-27 08:00-05")
    V.fijar_fecha(api.dueno, mundo, "AMB", "2026-12-30")
    V.fijar_ahora(monkeypatch, "2026-12-27T09:00:00-05:00")
    respuesta = api.sesion(V.COORD_CURSO).get("/api/recordatorios", params=CONSULTA)
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store"
    a, b, c = _ids(mundo, "901", "902", "903")
    assert respuesta.json() == {
        "fecha_limite": {"fecha": "2026-12-30", "estado": "CERCA", "dias": 3},
        "secciones": [
            {"seccion_id": a, "numero": "901", "pendiente": False, "docentes": 1, "recordada_hoy": False, "ultimo": None},
            {"seccion_id": b, "numero": "902", "pendiente": True, "docentes": 1, "recordada_hoy": True,
             "ultimo": {"enviado_en": "2026-12-27T08:00:00-05:00", "destinatarios": 1, "leidos": 0}},
            {"seccion_id": c, "numero": "903", "pendiente": True, "docentes": 2, "recordada_hoy": False,
             "ultimo": {"enviado_en": "2026-12-26T09:00:00-05:00", "destinatarios": 2, "leidos": 1}}]}


def test_las_cifras_de_ultimo_son_las_del_envio_y_no_las_de_hoy(api: Any, mundo: dict[str, Any]) -> None:
    V.recordar(api.dueno, mundo, "902", correos=[V.PROFESOR["902"], V.PROFESOR["903"]])
    V.dejar_de_dictar(api.dueno, mundo, V.PROFESOR["902"], "902")
    V.dictar(api.dueno, mundo, V.PROFESOR["901"], "902")
    seccion = api.sesion(V.COORD_CURSO).get("/api/recordatorios", params=CONSULTA).json()["secciones"][1]
    assert (seccion["docentes"], seccion["ultimo"]["destinatarios"], seccion["ultimo"]["leidos"]) == (1, 2, 0)


@pytest.mark.parametrize("metodo", ["GET", "POST"])
def test_el_orden_de_los_errores_de_la_36_y_la_37(api: Any, mundo: dict[str, Any], metodo: str) -> None:
    def pedir(correo: str, consulta: dict[str, str]) -> tuple[int, Any]:
        # El cuerpo es malo a propósito: nada de lo que va antes lo mira.
        respuesta = api.sesion(correo).request(metodo, "/api/recordatorios", params=consulta, content=b"{")
        return respuesta.status_code, respuesta.json()

    assert pedir(V.PROFESOR["902"], {}) == (403, ROL)
    assert pedir(V.DIRECCION, {}) == (422, {"detail": "El periodo no tiene la forma AAAA-C."})
    assert pedir(V.DIRECCION, {"periodo": "2026-2"}) == (
        422, {"detail": "La asignatura no tiene la forma de un código de 4 o 6 cifras."})
    assert pedir(V.DIRECCION, CONSULTA) == (403, CURSO_AJENO)
    if metodo == "POST":
        assert pedir(V.COORD_CURSO, CONSULTA) == (422, FORMA)


@pytest.mark.parametrize("cuerpo", [{}, [], {"secciones": 1}, {"secciones": ["1"]}, {"secciones": [True]}, {"secciones": [1], "nota": "x"}])
def test_la_37_rechaza_un_cuerpo_de_otra_forma(api: Any, cuerpo: Any) -> None:
    respuesta = api.sesion(V.COORD_CURSO).post("/api/recordatorios", params=CONSULTA, json=cuerpo)
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA)


@pytest.mark.parametrize("ajena", [0, 2**31, 10**30])
def test_la_37_da_403_con_una_seccion_que_no_existe(api: Any, mundo: dict[str, Any], ajena: int) -> None:
    respuesta = _enviar(api.sesion(V.COORD_CURSO), [*_ids(mundo, "902"), ajena])
    assert (respuesta.status_code, respuesta.json()) == (403, SECCION_AJENA)
    assert _guardados(api) == (0, 0)


def test_la_37_responde_por_numero_de_seccion_y_cuenta_los_destinatarios(api: Any, mundo: dict[str, Any],
                                                                        caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    nueva, otra = _seccion_nueva(api, mundo, "800"), _seccion_nueva(api, mundo, "700")
    V.dictar(api.dueno, mundo, V.PROFESOR["902"], "903")
    V.recordar(api.dueno, mundo, "700", correos=[V.PROFESOR["903"]])
    b, c = _ids(mundo, "902", "903")
    respuesta = _enviar(api.sesion(V.COORD_CURSO), [c, *_ids(mundo, "901"), nueva, b, otra])
    assert respuesta.status_code == 201 and respuesta.headers["cache-control"] == "no-store"
    assert respuesta.json() == {
        "enviados": [{"seccion_id": nueva, "destinatarios": 1}, {"seccion_id": b, "destinatarios": 1},
                     {"seccion_id": c, "destinatarios": 2}],
        "omitidas": [{"seccion_id": otra, "motivo": "RECIENTE"}, {"seccion_id": _ids(mundo, "901")[0], "motivo": "SIN_PENDIENTE"}]}
    assert _guardados(api) == (4, 5)
    assert _lineas(caplog, "recordatorio_enviado") == [
        f"evento=recordatorio_enviado usuario_id={mundo['usuario'][V.COORD_CURSO]} periodo=2026-2 asignatura=999001"
        " enviados=3 omitidas=2 destinatarios=4"]


def test_sin_ninguna_enviada_el_409_dice_el_motivo_de_la_seccion_de_menor_numero(api: Any, mundo: dict[str, Any]) -> None:
    V.recordar(api.dueno, mundo, "902")
    V.dar_de_baja(api.dueno, V.PROFESOR["903"])
    cliente = api.sesion(V.COORD_CURSO)
    for numeros, detalle in ((("903", "902", "901"), SIN_PENDIENTE), (("903", "902"), RECIENTE), (("903",), SIN_DESTINATARIO)):
        respuesta = _enviar(cliente, _ids(mundo, *numeros))
        assert (respuesta.status_code, respuesta.json()) == (409, detalle), numeros
    assert _guardados(api) == (1, 1)


def test_el_motivo_es_el_primero_que_se_cumple(api: Any, mundo: dict[str, Any]) -> None:
    # La 901 ya está declarada, sin docente y recordada hoy. La 903 está pendiente, sin docente y recordada hoy.
    for numero in ("901", "903"):
        V.recordar(api.dueno, mundo, numero)
        V.dar_de_baja(api.dueno, V.PROFESOR[numero])
    respuesta = _enviar(api.sesion(V.COORD_CURSO), _ids(mundo, "901", "902", "903"))
    assert respuesta.status_code == 201
    assert [omitida["motivo"] for omitida in respuesta.json()["omitidas"]] == ["SIN_PENDIENTE", "SIN_DESTINATARIO"]


def test_lo_que_cambia_entre_la_36_y_la_37_se_omite(api: Any, mundo: dict[str, Any]) -> None:
    cliente = api.sesion(V.COORD_CURSO)
    enviables = [s["seccion_id"] for s in cliente.get("/api/recordatorios", params=CONSULTA).json()["secciones"]
                 if s["pendiente"] and s["docentes"] and not s["recordada_hoy"]]
    assert enviables == _ids(mundo, "902", "903")
    V.dejar_de_dictar(api.dueno, mundo, V.PROFESOR["903"], "903")
    respuesta = _enviar(cliente, enviables)
    assert respuesta.json() == {"enviados": [{"seccion_id": enviables[0], "destinatarios": 1}],
                                "omitidas": [{"seccion_id": enviables[1], "motivo": "SIN_DESTINATARIO"}]}


@pytest.mark.parametrize(("hora", "dias", "estado"), [("23:59:59", 1, 201), ("00:00:00", 0, 409)])
def test_el_limite_cambia_con_el_dia_de_lima(api: Any, mundo: dict[str, Any], hora: str, dias: int, estado: int) -> None:
    dia = avisos.hoy(api.dueno) - timedelta(days=dias)
    V.recordar(api.dueno, mundo, "902", enviado_en=f"{dia} {hora}-05")
    assert _enviar(api.sesion(V.COORD_CURSO), _ids(mundo, "902")).status_code == estado


def test_un_envio_espera_al_que_todavia_no_confirma_y_responde_reciente(api: Any, mundo: dict[str, Any]) -> None:
    cliente = api.sesion(V.COORD_CURSO)
    with ThreadPoolExecutor(1) as hilo, psycopg.connect(api.base.conexion) as otra:
        V.recordar(otra, mundo, "902")
        espera = hilo.submit(_enviar, cliente, _ids(mundo, "902"))
        with pytest.raises(TimeoutError):
            espera.result(timeout=1)
        otra.commit()
        respuesta = espera.result(timeout=20)
    assert (respuesta.status_code, respuesta.json()) == (409, RECIENTE)
    assert _guardados(api) == (1, 1)


def test_dos_envios_a_la_vez_de_las_mismas_secciones_en_otro_orden_no_se_bloquean(api: Any, mundo: dict[str, Any]) -> None:
    clientes = [api.sesion(V.COORD_CURSO), api.sesion(V.COORD_CURSO)]
    salida = threading.Barrier(2)

    def enviar(cliente: Any, ids: list[int]) -> Any:
        salida.wait()
        return _enviar(cliente, ids)

    with ThreadPoolExecutor(2) as hilos:
        respuestas = list(hilos.map(enviar, clientes, [_ids(mundo, "902", "903"), _ids(mundo, "903", "902")]))
    assert sorted(r.status_code for r in respuestas) == [201, 409]
    assert _guardados(api) == (2, 2)


def test_una_falla_a_mitad_no_deja_nada(api: Any, mundo: dict[str, Any]) -> None:
    V.fallar_al_guardar_destinatarios(api.dueno, mundo, "903")
    respuesta = _enviar(api.sesion(V.COORD_CURSO), _ids(mundo, "902", "903"))
    assert (respuesta.status_code, respuesta.json()) == (500, {"detail": "Ocurrió un error interno. Intente de nuevo."})
    assert _guardados(api) == (0, 0)


def test_la_37_repite_el_permiso_dentro_de_su_transaccion(api: Any, mundo: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    """La coordinación cambia después del primer permiso y antes de escribir (AD-507)."""
    cliente = api.sesion(V.COORD_CURSO)
    original = permisos.puede_analizar_curso

    def puede(*argumentos: Any) -> bool:
        antes = original(*argumentos)
        api.dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (mundo["usuario"][V.COORD_CURSO],))
        return antes

    monkeypatch.setattr(permisos, "puede_analizar_curso", puede)
    respuesta = _enviar(cliente, _ids(mundo, "902"))
    assert (respuesta.status_code, respuesta.json()) == (403, CURSO_AJENO)
    assert _guardados(api) == (0, 0)


# Ruta 38 y puede_fijar_fecha()

CARRERA = {"periodo": "2026-2", "carrera": "AMB"}
CARRERA_AJENA = {"detail": "La carrera no está a su cargo."}
CARRERA_MALA = {"detail": "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."}
FECHA_MALA = {"detail": "Elija una fecha desde hoy hasta dentro de 180 días."}


def _fijar(cliente: Any, fecha: Any, **consulta: str) -> Any:
    return cliente.put("/api/fecha-limite", params={**CARRERA, **consulta}, json={"fecha": fecha})


def _fechas_guardadas(api: Any) -> list[tuple[str, Any]]:
    return api.dueno.execute("SELECT c.codigo, f.fecha::text FROM abet.fecha_limite_carrera f JOIN abet.carrera c USING (carrera_id)"  # type: ignore[no-any-return]
                             " ORDER BY 1").fetchall()


def test_puede_fijar_fecha_pide_la_fila_de_la_carrera(api: Any, mundo: dict[str, Any]) -> None:
    C.alcanzar_con_industrial_022(api.dueno, mundo)
    C.cuenta_coordinador(api.dueno, "dos.carreras@example.invalid", carrera="AMB")
    C.cuenta_coordinador(api.dueno, "dos.carreras@example.invalid", carrera="IND")
    mundo["usuario"]["dos.carreras@example.invalid"] = C.usuario(api.dueno, "dos.carreras@example.invalid")
    esperado = {V.DIRECCION: ["AMB"], V.DIRECCION_IND: ["IND"], "dos.carreras@example.invalid": ["AMB", "IND"],
                V.COORD_CURSO: [], V.SIN_FILAS: [], V.PROFESOR["902"]: []}
    with psycopg.connect(api.ajustes.database_url, autocommit=True) as app:
        def puede(correo: str) -> list[str]:
            return [c for c in ("AMB", "IND", "NOEXISTE") if permisos.puede_fijar_fecha(app, mundo["usuario"][correo], c)]

        assert {correo: puede(correo) for correo in esperado} == esperado
        V.dar_de_baja(api.dueno, V.DIRECCION)
        assert puede(V.DIRECCION) == []


@pytest.mark.parametrize("metodo", ["GET", "PUT"])
def test_el_orden_de_los_errores_de_la_38(api: Any, metodo: str) -> None:
    def pedir(correo: str, consulta: dict[str, str]) -> tuple[int, Any]:
        respuesta = api.sesion(correo).request(metodo, "/api/fecha-limite", params=consulta, content=b"{")
        return respuesta.status_code, respuesta.json()

    assert pedir(V.PROFESOR["902"], {}) == (403, ROL)
    assert pedir(V.COORD_CURSO, {}) == (422, {"detail": "El periodo no tiene la forma AAAA-C."})
    assert pedir(V.COORD_CURSO, {"periodo": "2026-2"}) == (422, CARRERA_MALA)
    assert pedir(V.COORD_CURSO, CARRERA) == (403, CARRERA_AJENA)
    assert pedir(V.SIN_FILAS, CARRERA) == (403, CARRERA_AJENA)
    if metodo == "PUT":
        assert pedir(V.DIRECCION, CARRERA) == (422, FORMA)


def test_la_38_fija_y_lee_con_el_estado_y_deja_su_linea(api: Any, mundo: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
                                                       caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    V.fijar_ahora(monkeypatch, "2026-12-27T10:00:00-05:00")
    cliente = api.sesion(V.DIRECCION)
    sin_fecha = cliente.get("/api/fecha-limite", params=CARRERA)
    assert (sin_fecha.status_code, sin_fecha.json(), sin_fecha.headers["cache-control"]) == (200, {"fecha_limite": None}, "no-store")
    for respuesta in (_fijar(cliente, "2026-12-30"), cliente.get("/api/fecha-limite", params=CARRERA)):
        assert (respuesta.status_code, respuesta.headers["cache-control"]) == (200, "no-store")
        assert respuesta.json() == {"fecha_limite": {"fecha": "2026-12-30", "estado": "CERCA", "dias": 3}}
    assert _fijar(cliente, None).json() == {"fecha_limite": None}
    assert _fechas_guardadas(api) == [("AMB", None)]
    cuenta = mundo["usuario"][V.DIRECCION]
    assert _lineas(caplog, "fecha_limite_fijada") == [
        f"evento=fecha_limite_fijada usuario_id={cuenta} periodo=2026-2 carrera=AMB con_fecha={con}" for con in ("true", "false")]


@pytest.mark.parametrize("cuerpo", [{}, [], {"fecha": "2026-12-30", "nota": "x"}])
def test_la_38_rechaza_un_cuerpo_de_otra_forma(api: Any, cuerpo: Any) -> None:
    respuesta = api.sesion(V.DIRECCION).put("/api/fecha-limite", params=CARRERA, json=cuerpo)
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA)


@pytest.mark.parametrize("fecha", ["2026-12-30".replace("-", ""), "2026-W53-3", "2026-12-30T00:00", "", 2026, True, ["2026-12-30"]])
def test_la_38_admite_solo_una_fecha_aaaa_mm_dd(api: Any, monkeypatch: pytest.MonkeyPatch, fecha: Any) -> None:
    V.fijar_ahora(monkeypatch, "2026-12-23T10:00:00-05:00")
    respuesta = _fijar(api.sesion(V.DIRECCION), fecha)
    assert (respuesta.status_code, respuesta.json()) == (422, FECHA_MALA)
    assert _fechas_guardadas(api) == []


def test_quitar_la_fecha_de_otro_periodo_tambien_da_409(api: Any) -> None:
    respuesta = _fijar(api.sesion(V.DIRECCION), None, periodo="2026-1")
    assert (respuesta.status_code, respuesta.json()) == (409, {"detail": "Solo se fija la fecha del periodo vigente."})
    assert _fechas_guardadas(api) == []


def test_las_rutas_34_y_36_dan_la_fecha_del_ultimo_cambio_confirmado(api: Any, mundo: dict[str, Any],
                                                                    monkeypatch: pytest.MonkeyPatch) -> None:
    """Dos transacciones en orden conocido: la de la ruta empieza después, espera y confirma la última."""
    V.fijar_ahora(monkeypatch, "2026-12-23T10:00:00-05:00")
    direccion, profesor, curso = (api.sesion(c) for c in (V.DIRECCION, V.PROFESOR["902"], V.COORD_CURSO))

    def vistas() -> tuple[Any, Any]:
        return (profesor.get("/api/avisos").json()["fechas_limite"][0]["fecha"],
                curso.get("/api/recordatorios", params=CONSULTA).json()["fecha_limite"]["fecha"])

    assert _fijar(direccion, "2026-12-28").status_code == 200
    with ThreadPoolExecutor(1) as hilo, psycopg.connect(api.base.conexion) as otra:
        V.fijar_fecha(otra, mundo, "AMB", "2026-12-30")
        espera = hilo.submit(_fijar, direccion, "2027-01-05")
        with pytest.raises(TimeoutError):
            espera.result(timeout=1)
        # Mientras nadie confirma, vale la anterior.
        assert vistas() == ("2026-12-28", "2026-12-28")
        otra.commit()
        assert espera.result(timeout=20).status_code == 200
    assert vistas() == ("2027-01-05", "2027-01-05")
    assert _fechas_guardadas(api) == [("AMB", "2027-01-05")]


def test_la_38_repite_el_permiso_dentro_de_su_transaccion(api: Any, mundo: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    cliente = api.sesion(V.DIRECCION)
    original = permisos.puede_fijar_fecha

    def puede(*argumentos: Any) -> bool:
        antes = original(*argumentos)
        api.dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (mundo["usuario"][V.DIRECCION],))
        return antes

    monkeypatch.setattr(permisos, "puede_fijar_fecha", puede)
    respuesta = _fijar(cliente, None)
    assert (respuesta.status_code, respuesta.json()) == (403, CARRERA_AJENA)
    assert _fechas_guardadas(api) == []


def test_el_get_de_la_38_lee_tambien_un_periodo_que_no_es_el_vigente(api: Any, mundo: dict[str, Any],
                                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    V.fijar_ahora(monkeypatch, "2026-12-23T10:00:00-05:00")
    V.fijar_fecha(api.dueno, mundo, "AMB", "2026-07-10", periodo="2026-1")
    respuesta = api.sesion(V.DIRECCION).get("/api/fecha-limite", params={**CARRERA, "periodo": "2026-1"})
    assert (respuesta.status_code, respuesta.json()) == (
        200, {"fecha_limite": {"fecha": "2026-07-10", "estado": "VENCIDA", "dias": -166}})


def test_el_get_de_la_38_lee_la_fecha_y_el_dia_en_una_sola_instantanea(api: Any, mundo: dict[str, Any],
                                                                      monkeypatch: pytest.MonkeyPatch) -> None:
    """La fecha y el día salen de una transacción REPEATABLE READ de solo lectura, como en las rutas 34 y 36 (AD-507)."""
    V.fijar_fecha(api.dueno, mundo, "AMB", "2026-12-30")
    cliente = api.sesion(V.DIRECCION)
    original, vistas = avisos.hoy, []

    def hoy(conexion: psycopg.Connection[Any]) -> Any:
        # Otra sesión cambia la fecha entre las dos lecturas, y la transacción sigue viendo la de su comienzo.
        V.fijar_fecha(api.dueno, mundo, "AMB", "2026-12-31")
        vistas.append(conexion.execute(
            "SELECT current_setting('transaction_isolation'), current_setting('transaction_read_only'),"
            " (SELECT fecha::text FROM abet.fecha_limite_carrera)").fetchone())
        return original(conexion)

    monkeypatch.setattr(avisos, "hoy", hoy)
    respuesta = cliente.get("/api/fecha-limite", params=CARRERA)
    assert (respuesta.status_code, respuesta.json()["fecha_limite"]["fecha"]) == (200, "2026-12-30")
    assert vistas == [("repeatable read", "on", "2026-12-30")]
