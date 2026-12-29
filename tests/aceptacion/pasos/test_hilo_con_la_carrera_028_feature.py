"""Escenarios del hilo con la carrera de la spec 028."""

from __future__ import annotations

import runpy
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

RAIZ = Path(__file__).resolve().parents[3]
_modulo = runpy.run_path(str(RAIZ / "tests" / "avisos_de_prueba.py"))["_modulo"]
M = _modulo("mensajes_de_prueba")
V, C = M.V, M.C
api, base, mundo, plantilla, sembrada = V.A.api, V.A.base, V.mundo, V.plantilla, V.sembrada
DIR = "specs/028-avisos-y-mensajes/aceptacion/"
HILO = DIR + "hilo_con_la_carrera.feature"
CURSO, OTRO, TERCERO = V.CURSO, V.OTRO_CURSO, "999003"
COORD, DIRECCION, DOCENTE = M.COORD, V.DIRECCION, M.P902
MENSAJES = "/api/conversaciones/mensajes"
LECTURA = "/api/conversaciones/lectura"
LISTA = "/api/conversaciones"
pytestmark = pytest.mark.base
CUENTAS = {"coordinacion.curso": COORD, "direccion.amb": DIRECCION, "profesor.902": DOCENTE,
           "nadie con sesión": None, "la coordinación de 999002": V.COORD_OTRO_CURSO,
           "una cuenta COORDINADOR sin filas": V.SIN_FILAS, "la coordinación de otra carrera": V.DIRECCION_IND,
           "una cuenta de la carrera dada de baja": "direccion.baja@example.invalid"}


def _cliente(api: Any, cuenta: str | None) -> Any:
    return api.cliente() if cuenta is None else api.sesion(cuenta)


def _consulta(curso: str = CURSO, carrera: str = "AMB", **otros: Any) -> dict[str, Any]:
    return {"periodo": C.PERIODO, "asignatura": curso, "carrera": carrera, **otros}


def _hilos(api: Any, cuenta: str) -> list[dict[str, Any]]:
    respuesta = api.sesion(cuenta).get(LISTA)
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store"
    assert set(respuesta.json()) == {"conversaciones", "con_la_carrera"}
    return respuesta.json()["con_la_carrera"]


def _sembrar(api: Any, mundo: dict[str, Any], curso: str = CURSO, carrera: str = "AMB", coordinacion: str = COORD) -> list[int]:
    hilo = C.uno(api.dueno, """INSERT INTO acceso.conversacion (periodo_id, asignatura_id, carrera_id)
                             SELECT p.periodo_id, a.asignatura_id, c.carrera_id
                             FROM abet.periodo p, abet.asignatura a, abet.carrera c
                             WHERE p.codigo = %s AND a.codigo = %s AND c.codigo = %s RETURNING conversacion_id""",
                 (C.PERIODO, curso, carrera))
    return [
        C.uno(api.dueno, """INSERT INTO acceso.mensaje (conversacion_id, autor_id, lado, texto, clave_envio)
                          VALUES (%s, %s, %s, %s, gen_random_uuid()) RETURNING mensaje_id""",
              (hilo, mundo["usuario"][autor], lado, texto))
        for autor, lado, texto in zip((coordinacion, DIRECCION), ("COORDINACION", "CARRERA"), M.DOS, strict=True)
    ]


def _poner_en_plan(api: Any, curso: str, carrera: str = "AMB") -> None:
    api.dueno.execute("""INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)
                         SELECT v.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version v, abet.asignatura a
                         WHERE v.codigo = %s AND a.codigo = %s ON CONFLICT DO NOTHING""", (f"{carrera}-2026", curso))


def _quitar_plan(api: Any, curso: str, carrera: str = "AMB") -> None:
    api.dueno.execute("""DELETE FROM abet.plan_estudios pl USING abet.asignatura a, abet.catalogo_version v
                         WHERE pl.asignatura_id = a.asignatura_id AND pl.catalogo_version_id = v.catalogo_version_id
                           AND a.codigo = %s AND v.codigo = %s""", (curso, f"{carrera}-2026"))


@scenario(HILO, "Cada coordinación lee los mismos mensajes del hilo con la carrera")
def test_cada_coordinacion_lee_los_mismos_mensajes_del_hilo_con_la_carrera() -> None:
    pass


@scenario(HILO, "Nadie más lee el hilo con la carrera")
def test_nadie_mas_lee_el_hilo_con_la_carrera() -> None:
    pass


@scenario(HILO, "Una petición mal dirigida al hilo con la carrera se rechaza")
def test_una_peticion_mal_dirigida_al_hilo_con_la_carrera_se_rechaza() -> None:
    pass


@pytest.fixture
def estado() -> dict[str, Any]:
    return {}




@given("el curso inventado 999001 de 2026-2 en el plan vigente de la carrera AMB, con su coordinación coordinacion.curso")
def _curso(api: Any, mundo: dict[str, Any]) -> None:
    assert C.uno(api.dueno, "SELECT count(*) FROM abet.catalogo_vigencia v JOIN abet.plan_estudios pl USING (catalogo_version_id)"
                           " WHERE v.periodo_id = %s AND pl.asignatura_id = %s", (mundo["periodo"], mundo["asignatura"][CURSO])) > 0


@given("direccion.amb con la fila de la carrera AMB y un hilo del curso con la carrera que tiene dos mensajes inventados")
def _dos_mensajes(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["mensajes"] = _sembrar(api, mundo)


@when(parsers.parse("{cuenta} pide la ruta 40 del curso 999001 con carrera AMB"))
def _pedir_40(api: Any, cuenta: str, estado: dict[str, Any]) -> None:
    if cuenta == "la coordinación de otra carrera":
        C.cuenta_coordinador(api.dueno, V.DIRECCION_IND, carrera="IND")
    if cuenta == "una cuenta de la carrera dada de baja":
        C.cuenta_coordinador(api.dueno, CUENTAS[cuenta], carrera="AMB")
        estado["cliente"] = api.sesion(CUENTAS[cuenta])
        V.dar_de_baja(api.dueno, CUENTAS[cuenta])
    else:
        estado["cliente"] = _cliente(api, CUENTAS[cuenta])
    estado["respuesta"] = estado["cliente"].get(MENSAJES, params=_consulta())


@then("la respuesta trae los dos mensajes en orden, con COORDINACION o CARRERA en el lado de cada uno")
def _respuesta_dos(estado: dict[str, Any]) -> None:
    respuesta = estado["respuesta"]
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store"
    assert [(m["mensaje_id"], m["lado"], m["texto"]) for m in respuesta.json()["mensajes"]] == list(
        zip(estado["mensajes"], ("COORDINACION", "CARRERA"), M.DOS, strict=True))


@then(parsers.parse("la ruta 40 responde {codigo:d}"))
def _codigo_40(estado: dict[str, Any], codigo: int) -> None:
    assert estado["respuesta"].status_code == codigo
    if codigo == 403:
        assert estado["respuesta"].json() == M.AJENA


@then("la respuesta es la misma si el hilo no tiene ningún mensaje")
def _sin_mensajes(api: Any, estado: dict[str, Any]) -> None:
    api.dueno.execute("DELETE FROM acceso.mensaje")
    respuesta = estado["cliente"].get(MENSAJES, params=_consulta())
    assert (respuesta.status_code, respuesta.json()) == (estado["respuesta"].status_code, estado["respuesta"].json())


@when(parsers.parse("coordinacion.curso pide la ruta 40 del curso 999001 con {consulta}"))
def _consulta_mal_dirigida(api: Any, mundo: dict[str, Any], estado: dict[str, Any], consulta: str) -> None:
    pedidos = {"carrera y profesor a la vez": _consulta(profesor=mundo["usuario"][DOCENTE]),
               "una carrera mal formada": _consulta(carrera="amb"),
               "una carrera que no existe": _consulta(carrera="ZZZ")}
    estado["respuesta"] = api.sesion(COORD).get(MENSAJES, params=pedidos[consulta])


def test_un_curso_en_el_plan_de_dos_carreras_tiene_dos_hilos_separados(api: Any, mundo: dict[str, Any]) -> None:
    C.alcanzar_con_industrial_022(api.dueno, mundo)
    _sembrar(api, mundo)
    assert [(h["asignatura"], h["carrera"]) for h in _hilos(api, COORD)] == [(CURSO, "AMB"), (CURSO, "IND")]
    for cuenta, propia, ajena in [(DIRECCION, "AMB", "IND"), (V.DIRECCION_IND, "IND", "AMB")]:
        assert {h["carrera"] for h in _hilos(api, cuenta)} == {propia}
        assert api.sesion(cuenta).get(MENSAJES, params=_consulta(carrera=ajena)).json() == M.AJENA


def test_un_curso_que_sale_del_plan_vigente_cierra_su_hilo_con_la_carrera(api: Any, mundo: dict[str, Any]) -> None:
    _poner_en_plan(api, TERCERO)
    ids = _sembrar(api, mundo, curso=TERCERO, coordinacion=V.COORD_999003)
    for cuenta in (V.COORD_999003, DIRECCION):
        assert api.sesion(cuenta).get(MENSAJES, params=_consulta(TERCERO)).status_code == 200
    _quitar_plan(api, TERCERO)
    for cuenta in (V.COORD_999003, DIRECCION):
        assert all(h["asignatura"] != TERCERO for h in _hilos(api, cuenta))
        assert api.sesion(cuenta).get(MENSAJES, params=_consulta(TERCERO)).json() == M.AJENA
        assert api.sesion(cuenta).post(LECTURA, params=_consulta(TERCERO), json={"hasta": ids[-1]}).status_code == 403
    assert api.uno("SELECT count(*) FROM acceso.mensaje") == 2
    _poner_en_plan(api, TERCERO)
    assert len(api.sesion(DIRECCION).get(MENSAJES, params=_consulta(TERCERO)).json()["mensajes"]) == 2


def test_quien_coordina_un_curso_y_la_carrera_escribe_del_lado_de_la_carrera_en_los_demas(api: Any) -> None:
    for cuenta in (COORD, V.COORD_OTRO_CURSO):
        C.cuenta_coordinador(api.dueno, cuenta, carrera="AMB")
    V.dar_de_baja(api.dueno, DIRECCION)
    _poner_en_plan(api, TERCERO)
    esperado = {
        COORD: [(CURSO, "COORDINACION"), (OTRO, "CARRERA"), (TERCERO, "CARRERA")],
        V.COORD_OTRO_CURSO: [(CURSO, "CARRERA"), (OTRO, "COORDINACION"), (TERCERO, "CARRERA")],
        V.COORD_999003: [(TERCERO, "COORDINACION")],
    }
    for cuenta, cursos in esperado.items():
        assert [(h["asignatura"], h["lado"]) for h in _hilos(api, cuenta)] == cursos


def test_un_mensaje_de_un_docente_no_sirve_para_marcar_leido_el_hilo_con_la_carrera(api: Any, mundo: dict[str, Any]) -> None:
    ids = _sembrar(api, mundo)
    [ajeno] = M.conversar(api.dueno, mundo, DOCENTE, [(DOCENTE, "Mensaje inventado del docente")])
    cliente = api.sesion(COORD)
    assert cliente.post(LECTURA, params=_consulta(), json={"hasta": ajeno}).status_code == 422
    assert cliente.post(LECTURA, params=_consulta(), json={"hasta": ids[-1]}).status_code == 204
    assert api.uno("SELECT hasta_mensaje_id FROM acceso.conversacion_lectura") == ids[-1]
