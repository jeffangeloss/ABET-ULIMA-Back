"""Escenarios del hilo con la carrera de la spec 028."""

from __future__ import annotations

import runpy
from pathlib import Path
from typing import Any

import psycopg
import pytest
from psycopg import sql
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


def _sembrar(api: Any, mundo: dict[str, Any], curso: str = CURSO, carrera: str = "AMB", coordinacion: str = COORD,
             periodo: str = C.PERIODO) -> list[int]:
    hilo = C.uno(api.dueno, """INSERT INTO acceso.conversacion (periodo_id, asignatura_id, carrera_id)
                             SELECT p.periodo_id, a.asignatura_id, c.carrera_id
                             FROM abet.periodo p, abet.asignatura a, abet.carrera c
                             WHERE p.codigo = %s AND a.codigo = %s AND c.codigo = %s RETURNING conversacion_id""",
                 (periodo, curso, carrera))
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


ENVIO = DIR + "escribir_en_el_hilo_con_la_carrera.feature"


@scenario(ENVIO, "El primer mensaje de cualquiera de los dos lados abre el hilo con la carrera")
def test_el_primer_mensaje_de_cualquiera_de_los_dos_lados_abre_el_hilo_con_la_carrera() -> None:
    pass


@scenario(ENVIO, "Nadie más escribe en el hilo con la carrera")
def test_nadie_mas_escribe_en_el_hilo_con_la_carrera() -> None:
    pass


@scenario(ENVIO, "El hilo con la carrera aplica las mismas reglas de texto")
def test_el_hilo_con_la_carrera_aplica_las_mismas_reglas_de_texto() -> None:
    pass


@scenario(ENVIO, "El cupo por minuto suma las conversaciones y los hilos con la carrera")
def test_el_cupo_por_minuto_suma_las_conversaciones_y_los_hilos_con_la_carrera() -> None:
    pass


@scenario(ENVIO, "Un reintento en el hilo con la carrera no duplica el mensaje")
def test_un_reintento_en_el_hilo_con_la_carrera_no_duplica_el_mensaje() -> None:
    pass


@scenario(ENVIO, "Una clave usada con un docente no sirve para el hilo con la carrera")
def test_una_clave_usada_con_un_docente_no_sirve_para_el_hilo_con_la_carrera() -> None:
    pass


@scenario(ENVIO, "Dos primeros mensajes a la vez abren un solo hilo con la carrera")
def test_dos_primeros_mensajes_a_la_vez_abren_un_solo_hilo_con_la_carrera() -> None:
    pass


@scenario(ENVIO, "El hilo con la carrera de un periodo cerrado se lee y no se escribe")
def test_el_hilo_con_la_carrera_de_un_periodo_cerrado_se_lee_y_no_se_escribe() -> None:
    pass


@scenario(ENVIO, "Un mensaje del hilo con la carrera no se edita ni se borra")
def test_un_mensaje_del_hilo_con_la_carrera_no_se_edita_ni_se_borra() -> None:
    pass


def _enviar(api: Any, mundo: dict[str, Any], cuenta: str | None, texto: str = "Mensaje inventado", **cambios: Any) -> Any:
    return M.enviar(api, mundo, cuenta, texto, profesor=None, carrera="AMB", **cambios)


@given("direccion.amb con la fila de la carrera AMB, sin ningún mensaje entre las dos")
def _hilo_posible(api: Any) -> None:
    assert M.conteos(api) == (0, 0)


@when(parsers.parse("{cuenta} envía un mensaje al hilo del curso 999001 con carrera AMB"))
def _primer_envio(api: Any, mundo: dict[str, Any], cuenta: str, estado: dict[str, Any]) -> None:
    if cuenta == "la coordinación de otra carrera":
        C.cuenta_coordinador(api.dueno, V.DIRECCION_IND, carrera="IND")
    estado["respuesta"] = _enviar(api, mundo, CUENTAS[cuenta])


@then(parsers.parse("la ruta 41 responde 201 con el lado {lado} y la base guarda un solo hilo del curso con esa carrera"))
def _primer_guardado(api: Any, estado: dict[str, Any], lado: str, caplog: pytest.LogCaptureFixture) -> None:
    respuesta = estado["respuesta"]
    assert respuesta.status_code == 201
    assert respuesta.headers["cache-control"] == "no-store"
    assert set(respuesta.json()) == {"mensaje_id", "enviado_en", "texto", "lado"}
    assert respuesta.json()["lado"] == lado
    assert api.uno("SELECT count(*) FROM acceso.conversacion WHERE carrera_id IS NOT NULL AND profesor_id IS NULL") == 1
    [registro] = M.lineas(caplog, "mensaje_enviado")
    assert "asignatura=999001 carrera=AMB" in registro and "Mensaje inventado" not in registro


@then(parsers.parse("la ruta 41 responde {codigo:d} y la base no cambia"))
def _sin_escritura(api: Any, estado: dict[str, Any], codigo: int) -> None:
    assert estado["respuesta"].status_code == codigo
    assert M.conteos(api) == (0, 0)


@when(parsers.parse("direccion.amb envía {rotulo} al hilo"))
def _texto_invalido(api: Any, mundo: dict[str, Any], estado: dict[str, Any], rotulo: str) -> None:
    estado["texto"] = {"un texto vacío": "", "un texto de 1001 caracteres": "a" * 1001,
                       "el código inventado 99000001": "99000001", "un correo inventado": "una.cuenta@example.invalid"}[rotulo]
    estado["respuesta"] = _enviar(api, mundo, DIRECCION, estado["texto"])


@then("la ruta 41 responde 422 sin repetir el valor y la base no guarda nada")
def _texto_rechazado(api: Any, estado: dict[str, Any]) -> None:
    assert estado["respuesta"].status_code == 422
    assert not estado["texto"] or estado["texto"] not in estado["respuesta"].text
    assert M.conteos(api) == (0, 0)


@given("coordinacion.curso con 9 mensajes a docentes y 1 a la carrera en el último minuto")
def _cupo(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, DOCENTE, [(COORD, "Mensaje al docente")] * 9)
    assert _enviar(api, mundo, COORD).status_code == 201


@when("envía otro mensaje al hilo con la carrera")
def _otro_envio(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["respuesta"] = _enviar(api, mundo, COORD, "Otro mensaje inventado")


@then("la ruta 41 responde 429")
def _excede_cupo(api: Any, estado: dict[str, Any]) -> None:
    assert estado["respuesta"].status_code == 429
    assert M.conteos(api) == (2, 10)


@when("direccion.amb envía dos veces el mismo texto con la misma clave")
def _reintentar(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    envio = M.preparar(api, mundo, DIRECCION, "Mensaje inventado", profesor=None, carrera="AMB")
    estado["envios"] = envio(), envio()


@then("la primera respuesta es 201, la segunda es 200 con el mismo mensaje y la base guarda uno")
def _reintento_no_duplica(api: Any, estado: dict[str, Any]) -> None:
    primero, despues = estado["envios"]
    assert (primero.status_code, despues.status_code) == (201, 200)
    assert primero.json() == despues.json()
    assert M.conteos(api) == (1, 1)


@given("un mensaje de coordinacion.curso a profesor.902 con una clave de envío")
def _clave_usada(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    [mensaje] = M.conversar(api.dueno, mundo, DOCENTE, [(COORD, "Mensaje inventado")])
    estado["clave"] = str(api.uno("SELECT clave_envio FROM acceso.mensaje WHERE mensaje_id = %s", mensaje))


@when("envía el mismo texto con esa clave al hilo con la carrera")
def _reusar_clave(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["respuesta"] = _enviar(api, mundo, COORD, clave=estado["clave"])


@then("la ruta 41 responde 409 sin ningún mensaje")
def _clave_conflictiva(api: Any, estado: dict[str, Any]) -> None:
    assert estado["respuesta"].status_code == 409
    assert set(estado["respuesta"].json()) == {"detail"}
    assert M.conteos(api) == (1, 1)


@when("coordinacion.curso y direccion.amb envían a la vez el primer mensaje")
def _dos_primeros(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    envios = [M.preparar(api, mundo, cuenta, texto, profesor=None, carrera="AMB")
              for cuenta, texto in zip((COORD, DIRECCION), M.DOS, strict=True)]
    estado["envios"] = M.enviar_a_la_vez(api, envios)


@then("las dos respuestas son 201 y la base guarda un hilo con los dos mensajes")
def _hilo_compartido(api: Any, estado: dict[str, Any]) -> None:
    assert [envio.status_code for envio in estado["envios"]] == [201, 201]
    assert M.conteos(api) == (1, 2)
    assert {envio.json()["lado"] for envio in estado["envios"]} == {"COORDINACION", "CARRERA"}


@given("un hilo del curso con la carrera en 2026-1, con mensajes y con sus filas de ese periodo")
def _periodo_anterior(api: Any, mundo: dict[str, Any]) -> None:
    api.dueno.execute("""INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)
                         SELECT p.periodo_id, v.carrera_id, v.catalogo_version_id FROM abet.periodo p, abet.catalogo_version v
                         WHERE p.codigo = '2026-1' AND v.codigo = 'AMB-2026' ON CONFLICT DO NOTHING""")
    api.dueno.execute("""INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
                         SELECT %s, %s, periodo_id FROM abet.periodo WHERE codigo = '2026-1'""",
                      (mundo["usuario"][COORD], mundo["asignatura"][CURSO]))
    _sembrar(api, mundo, periodo="2026-1")


@when("direccion.amb lo lee y después envía un mensaje")
def _lee_y_envia_antiguo(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["lectura"] = api.sesion(DIRECCION).get(MENSAJES, params=_consulta(periodo="2026-1"))
    estado["respuesta"] = _enviar(api, mundo, DIRECCION, periodo="2026-1")


@then("la ruta 40 responde 200 con puede_escribir falso")
def _solo_lectura(estado: dict[str, Any]) -> None:
    assert estado["lectura"].status_code == 200
    assert estado["lectura"].json()["puede_escribir"] is False


@then(parsers.parse("la ruta 41 responde 409 con «{detalle}»"))
def _detalle_del_conflicto(estado: dict[str, Any], detalle: str) -> None:
    assert (estado["respuesta"].status_code, estado["respuesta"].json()) == (409, {"detail": detalle})


@given("un mensaje de direccion.amb en el hilo")
def _mensaje_de_direccion(api: Any, mundo: dict[str, Any]) -> None:
    assert _enviar(api, mundo, DIRECCION).status_code == 201


@when("el rol abet_app intenta cambiar su texto o borrarlo")
def _cambiar_o_borrar(api: Any, estado: dict[str, Any]) -> None:
    codigos = []
    with psycopg.connect(api.base.conexion, autocommit=True) as conexion:
        conexion.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(api.base.rol_app)))
        for orden in ("UPDATE acceso.mensaje SET texto = 'Texto diferente'", "DELETE FROM acceso.mensaje"):
            with pytest.raises(psycopg.errors.InsufficientPrivilege) as falla:
                conexion.execute(orden)
            codigos.append(falla.value.sqlstate)
    estado["codigos"] = codigos


@then("la base responde el SQLSTATE 42501")
def _solo_insertar(api: Any, estado: dict[str, Any]) -> None:
    assert estado["codigos"] == ["42501", "42501"]
    assert api.uno("SELECT texto FROM acceso.mensaje") == "Mensaje inventado"
