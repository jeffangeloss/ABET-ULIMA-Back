"""Escenarios del hilo con la carrera de la spec 028."""

from __future__ import annotations

import runpy
import subprocess
import uuid
from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path
from typing import Any

import psycopg
import pytest
from psycopg import sql
from pytest_bdd import given, parsers, scenario, scenarios, then, when

RAIZ = Path(__file__).resolve().parents[3]
_modulo = runpy.run_path(str(RAIZ / "tests" / "avisos_de_prueba.py"))["_modulo"]
M, B = _modulo("mensajes_de_prueba"), _modulo("base_028_de_prueba")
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
def _periodo_anterior(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    api.dueno.execute("""INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)
                         SELECT p.periodo_id, v.carrera_id, v.catalogo_version_id FROM abet.periodo p, abet.catalogo_version v
                         WHERE p.codigo = '2026-1' AND v.codigo = 'AMB-2026' ON CONFLICT DO NOTHING""")
    api.dueno.execute("""INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
                         SELECT %s, %s, periodo_id FROM abet.periodo WHERE codigo = '2026-1'""",
                      (mundo["usuario"][COORD], mundo["asignatura"][CURSO]))
    _sembrar(api, mundo, periodo="2026-1")
    estado["periodo"] = "2026-1"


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


SIN_LEER = DIR + "sin_leer_del_hilo_con_la_carrera.feature"
RESERVA = DIR + "reserva_del_hilo_con_la_carrera.feature"
RELEVO = DIR + "relevo_en_el_hilo_con_la_carrera.feature"
AVISOS = "/api/avisos"
OTRA_DIRECCION = "direccion.nueva@example.invalid"
CUENTA_NUEVA = "coordinacion.nueva@example.invalid"
CONTEO = "sin_leer_con_la_carrera"


@scenario(SIN_LEER, "La ruta 34 cuenta el hilo con la carrera en su propia clave")
def test_la_ruta_34_cuenta_el_hilo_con_la_carrera_en_su_propia_clave() -> None:
    pass


@scenario(SIN_LEER, "El mensaje de otra cuenta del mismo lado no cuenta como sin leer")
def test_el_mensaje_de_otra_cuenta_del_mismo_lado_no_cuenta_como_sin_leer() -> None:
    pass


@scenario(SIN_LEER, "Cada cuenta de la carrera guarda su propia lectura")
def test_cada_cuenta_de_la_carrera_guarda_su_propia_lectura() -> None:
    pass


@scenario(RESERVA, "El docente recibe lo mismo con el hilo con la carrera y sin él")
def test_el_docente_recibe_lo_mismo_con_el_hilo_con_la_carrera_y_sin_el() -> None:
    pass


@scenario(RESERVA, "Las claves nuevas valen cero y vacío para todo docente")
def test_las_claves_nuevas_valen_cero_y_vacio_para_todo_docente() -> None:
    pass


@scenario(RELEVO, "Quien recibe la asignación hereda el hilo con la carrera como leído")
def test_quien_recibe_la_asignacion_hereda_el_hilo_con_la_carrera_como_leido() -> None:
    pass


def _avisos(api: Any, cuenta: str) -> Any:
    respuesta = api.sesion(cuenta).get(AVISOS)
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store"
    return respuesta.json()


def _otra_direccion(api: Any, mundo: dict[str, Any]) -> None:
    mundo["usuario"][OTRA_DIRECCION] = C.cuenta_coordinador(api.dueno, OTRA_DIRECCION, carrera="AMB")


@given("dos mensajes de direccion.amb y uno de profesor.902 que coordinacion.curso no leyó")
def _dos_del_otro_lado(api: Any, mundo: dict[str, Any]) -> None:
    assert _enviar(api, mundo, DIRECCION).status_code == 201
    M.conversar(api.dueno, mundo, DOCENTE, [(DOCENTE, "Mensaje al curso")])


@when("coordinacion.curso pide la ruta 34")
def _pedir_campana(api: Any, estado: dict[str, Any]) -> None:
    estado["avisos"] = _avisos(api, COORD)


@then("sin_leer_con_la_carrera vale 1 y conversaciones_sin_leer vale 1")
def _conteo_aparte(estado: dict[str, Any]) -> None:
    assert estado["avisos"][CONTEO] == estado["avisos"]["conversaciones_sin_leer"] == 1


@then("sin_leer vale 1, porque no suma el hilo con la carrera")
def _conteo_anterior(estado: dict[str, Any]) -> None:
    assert estado["avisos"]["sin_leer"] == 1


@given("otra cuenta activa con la fila de la carrera AMB")
def _agregar_otra_cuenta(api: Any, mundo: dict[str, Any]) -> None:
    _otra_direccion(api, mundo)


@when("esa cuenta envía un mensaje al hilo")
def _envia_del_mismo_lado(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    lectura = api.sesion(DIRECCION).post(LECTURA, params=_consulta(), json={"hasta": estado["mensajes"][0]})
    assert lectura.status_code == 204 and _avisos(api, DIRECCION)[CONTEO] == 0
    assert _enviar(api, mundo, OTRA_DIRECCION).status_code == 201
    estado["avisos"] = {cuenta: _avisos(api, cuenta) for cuenta in (DIRECCION, COORD)}


@then("sin_leer_con_la_carrera no sube para direccion.amb y sube a 1 para coordinacion.curso")
def _conteo_del_otro_lado(estado: dict[str, Any]) -> None:
    assert estado["avisos"][DIRECCION][CONTEO] == 0
    assert estado["avisos"][COORD][CONTEO] == 1


@given("un mensaje de coordinacion.curso sin leer y otra cuenta activa con la fila de la carrera AMB")
def _sin_leer_para_dos(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    _otra_direccion(api, mundo)
    respuesta = _enviar(api, mundo, COORD)
    assert respuesta.status_code == 201
    estado["hasta"] = respuesta.json()["mensaje_id"]


@when("direccion.amb lo marca leído con la ruta 42")
def _leer_una_sola_cuenta(api: Any, estado: dict[str, Any]) -> None:
    respuesta = api.sesion(DIRECCION).post(LECTURA, params=_consulta(), json={"hasta": estado["hasta"]})
    assert respuesta.status_code == 204


@then("la otra cuenta de la carrera lo conserva sin leer")
def _lecturas_por_cuenta(api: Any) -> None:
    assert _avisos(api, DIRECCION)[CONTEO] == 0
    assert _avisos(api, OTRA_DIRECCION)[CONTEO] == 1


@then("ninguna respuesta dice a coordinacion.curso si se leyó")
def _sin_confirmacion_ajena(api: Any) -> None:
    [hilo] = _hilos(api, COORD)
    assert set(hilo) == {"asignatura", "carrera", "carrera_nombre", "lado", "sin_leer", "ultimo_en", "puede_escribir"}
    assert set(api.sesion(COORD).get(MENSAJES, params=_consulta()).json()) == {"mensajes", "puede_escribir", "hay_mas"}


def _pedido_docente(cliente: Any, peticion: str, hasta: int) -> Any:
    propia = {"periodo": C.PERIODO, "asignatura": CURSO}
    pedidos = {
        "la ruta 34": ("GET", AVISOS, {}, None),
        "la ruta 39": ("GET", LISTA, {}, None),
        "la ruta 40 de su conversación": ("GET", MENSAJES, propia, None),
        "la ruta 40 con carrera AMB": ("GET", MENSAJES, _consulta(), None),
        "la ruta 41 con carrera AMB": ("POST", MENSAJES, _consulta(), {"texto": "Mensaje inventado", "clave_envio": str(uuid.uuid4())}),
        "la ruta 42 con carrera AMB hasta un mensaje del hilo": ("POST", LECTURA, _consulta(), {"hasta": hasta}),
        "la ruta 42 de su conversación hasta un mensaje del hilo": ("POST", LECTURA, propia, {"hasta": hasta}),
        "la ruta 40 con una carrera que no existe": ("GET", MENSAJES, _consulta(carrera="ZZZ"), None),
    }
    metodo, ruta, consulta, cuerpo = pedidos[peticion]
    return cliente.request(metodo, ruta, params=consulta, json=cuerpo)


@given("las respuestas de profesor.902 en un mundo igual donde el curso y la carrera nunca conversan")
def _dos_mundos(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, DOCENTE, [(COORD, "Mensaje inventado al docente")])
    estado["cliente"] = api.sesion(DOCENTE)


@when(parsers.re(r"profesor\.902 pide (?P<peticion>la ruta .+)"))
def _comparar_mundos(api: Any, estado: dict[str, Any], peticion: str, monkeypatch: pytest.MonkeyPatch) -> None:
    cliente, hasta = estado["cliente"], estado["mensajes"][-1]
    consultas = M.contar_consultas(monkeypatch)
    estado["con_hilo"] = _pedido_docente(cliente, peticion, hasta)
    sql_con_hilo = list(consultas)
    consultas.clear()
    api.dueno.execute("DELETE FROM acceso.mensaje WHERE conversacion_id IN (SELECT conversacion_id FROM acceso.conversacion WHERE carrera_id IS NOT NULL)")
    api.dueno.execute("DELETE FROM acceso.conversacion WHERE carrera_id IS NOT NULL")
    consultas.clear()
    estado["sin_hilo"] = _pedido_docente(cliente, peticion, hasta)
    assert consultas == sql_con_hilo
    assert all("con_otra_parte" not in orden for orden in consultas)
    assert api.uno("SELECT count(*) FROM acceso.conversacion_lectura") == 0


@then("el estado, las claves y los valores son los mismos en los dos mundos")
@then("solo puede cambiar el número de mensaje_id, que es una serie de todo el sistema")
def _respuestas_indistinguibles(estado: dict[str, Any]) -> None:
    con_hilo, sin_hilo = estado["con_hilo"], estado["sin_hilo"]
    assert (con_hilo.status_code, con_hilo.json(), con_hilo.headers) == (sin_hilo.status_code, sin_hilo.json(), sin_hilo.headers)


@when("profesor.902 pide las rutas 34 y 39")
def _rutas_del_docente(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, DOCENTE, [(COORD, "Mensaje inventado al docente")])
    estado["avisos"] = _avisos(api, DOCENTE)
    estado["lista"] = api.sesion(DOCENTE).get(LISTA).json()


@then("sin_leer_con_la_carrera vale 0 y con_la_carrera sale vacía")
def _claves_del_docente(estado: dict[str, Any]) -> None:
    assert estado["avisos"][CONTEO] == 0 and estado["lista"]["con_la_carrera"] == []


@then("conversaciones trae solo su conversación, con las claves de antes")
def _solo_la_conversacion_del_docente(estado: dict[str, Any]) -> None:
    [propia] = estado["lista"]["conversaciones"]
    assert propia["asignatura"] == CURSO and propia["lado"] == "PROFESOR"
    assert set(propia) == {"asignatura", "lado", "secciones", "sin_leer", "ultimo_en", "puede_escribir"}


@given(parsers.parse("otra cuenta que recibe la fila {fila} en lugar de {anterior}"))
def _relevo(api: Any, mundo: dict[str, Any], fila: str, anterior: str) -> None:
    viejo = CUENTAS[anterior]
    api.dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (mundo["usuario"][viejo],))
    asignacion = {"carrera": "AMB"} if fila == "de la carrera AMB" else {"asignatura": CURSO}
    C.cuenta_coordinador(api.dueno, CUENTA_NUEVA, **asignacion)


@when(parsers.parse("la cuenta nueva pide las rutas 34 y 40 y {anterior} pide la ruta 40"))
def _consultas_despues_del_relevo(api: Any, estado: dict[str, Any], anterior: str) -> None:
    estado["avisos"] = _avisos(api, CUENTA_NUEVA)
    estado["lectura"] = api.sesion(CUENTA_NUEVA).get(MENSAJES, params=_consulta())
    estado["anterior"] = api.sesion(CUENTAS[anterior]).get(MENSAJES, params=_consulta())


@then("la cuenta nueva lee los dos mensajes con sin_leer_con_la_carrera en 0")
def _hereda_como_leido(estado: dict[str, Any]) -> None:
    assert estado["lectura"].status_code == 200 and len(estado["lectura"].json()["mensajes"]) == 2
    assert estado["avisos"][CONTEO] == 0


@then(parsers.parse("{anterior} recibe 403"))
def _la_cuenta_relevada_pierde_acceso(estado: dict[str, Any]) -> None:
    assert (estado["anterior"].status_code, estado["anterior"].json()) == (403, M.AJENA)


@scenario(SIN_LEER, "Nadie más marca leído el hilo con la carrera")
def test_nadie_mas_marca_leido_el_hilo_con_la_carrera() -> None:
    pass


@scenario(SIN_LEER, "Un mensaje de un docente no sirve para marcar leído el hilo con la carrera")
def test_un_mensaje_ajeno_no_cambia_las_lecturas() -> None:
    pass


@when(parsers.parse("{cuenta} pide la ruta 42 del curso 999001 con carrera AMB"))
def _pide_lectura_ajena(api: Any, cuenta: str, estado: dict[str, Any]) -> None:
    if cuenta == "la coordinación de otra carrera":
        C.cuenta_coordinador(api.dueno, V.DIRECCION_IND, carrera="IND")
    estado["respuesta"] = _cliente(api, CUENTAS[cuenta]).post(LECTURA, params=_consulta(), json={"hasta": estado["mensajes"][-1]})


@then(parsers.parse("la ruta 42 responde {codigo:d} y ninguna lectura cambia"))
def _excluir_lectura_ajena(api: Any, estado: dict[str, Any], codigo: int) -> None:
    assert estado["respuesta"].status_code == codigo
    assert api.uno("SELECT count(*) FROM acceso.conversacion_lectura") == 0


@given("un mensaje de profesor.902 a coordinacion.curso")
def _sembrar_mensaje_del_docente(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    [estado["ajeno"]] = M.conversar(api.dueno, mundo, DOCENTE, [(DOCENTE, "Mensaje al curso")])


@when("coordinacion.curso pide la ruta 42 con carrera AMB hasta ese mensaje")
def _intenta_marcar_mensaje_de_otro_hilo(api: Any, estado: dict[str, Any]) -> None:
    estado["antes"] = _hilos(api, COORD)
    estado["respuesta"] = api.sesion(COORD).post(LECTURA, params=_consulta(), json={"hasta": estado["ajeno"]})


@then("la ruta 42 responde 422 y sus sin leer no cambian")
def _lectura_invalida(api: Any, estado: dict[str, Any]) -> None:
    assert (estado["respuesta"].status_code, estado["respuesta"].json()) == (422, M.FORMA)
    assert _hilos(api, COORD) == estado["antes"]


@when("esa cuenta lee el hilo y envía un mensaje")
def _lee_y_envia_otra_direccion(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["lectura"] = api.sesion(OTRA_DIRECCION).get(MENSAJES, params=_consulta())
    estado["respuesta"] = _enviar(api, mundo, OTRA_DIRECCION)


@then("la ruta 40 le responde los dos mensajes anteriores y la ruta 41 responde 201")
def _comparten_historial(estado: dict[str, Any]) -> None:
    assert estado["lectura"].status_code == 200
    assert [m["mensaje_id"] for m in estado["lectura"].json()["mensajes"]] == estado["mensajes"]
    assert estado["respuesta"].status_code == 201


@then("direccion.amb y coordinacion.curso leen los tres mensajes en el mismo hilo")
def _comparten_hilo(api: Any, estado: dict[str, Any]) -> None:
    esperado = [*estado["mensajes"], estado["respuesta"].json()["mensaje_id"]]
    for cuenta in (COORD, DIRECCION):
        respuesta = api.sesion(cuenta).get(MENSAJES, params=_consulta())
        assert [m["mensaje_id"] for m in respuesta.json()["mensajes"]] == esperado
    assert M.conteos(api) == (1, 3)


@given("el curso 999001 también en el plan vigente de otra carrera inventada, con su propia coordinación")
def _dos_carreras(api: Any, mundo: dict[str, Any]) -> None:
    C.alcanzar_con_industrial_022(api.dueno, mundo)


@when("coordinacion.curso pide la ruta 39")
def _pide_lista(api: Any, estado: dict[str, Any]) -> None:
    estado["lista"] = _hilos(api, COORD)


@then("con_la_carrera trae un hilo del curso por cada carrera")
def _dos_hilos_por_carrera(estado: dict[str, Any]) -> None:
    assert [(h["asignatura"], h["carrera"]) for h in estado["lista"]] == [(CURSO, "AMB"), (CURSO, "IND")]


@then("la coordinación de cada carrera recibe solo el suyo, y 403 al pedir el de la otra")
def _solo_su_carrera(api: Any) -> None:
    for cuenta, propia, ajena in [(DIRECCION, "AMB", "IND"), (V.DIRECCION_IND, "IND", "AMB")]:
        assert {h["carrera"] for h in _hilos(api, cuenta)} == {propia}
        respuesta = api.sesion(cuenta).get(MENSAJES, params=_consulta(carrera=ajena))
        assert (respuesta.status_code, respuesta.json()) == (403, M.AJENA)


@given("el curso 999002 de 2026-2 fuera del plan vigente de la carrera AMB")
def _curso_fuera_del_plan(estado: dict[str, Any]) -> None:
    estado["fuera_del_plan"] = TERCERO


@when("su coordinación y direccion.amb piden las rutas 39 y 40 de ese curso con carrera AMB")
def _fuera_de_la_lista(api: Any, estado: dict[str, Any]) -> None:
    # 999003 tiene una coordinación activa y carece de fila en el plan sembrado.
    estado["rutas"] = [
        (_hilos(api, cuenta), api.sesion(cuenta).get(MENSAJES, params=_consulta(estado["fuera_del_plan"])))
        for cuenta in (V.COORD_999003, DIRECCION)
    ]


@then("con_la_carrera no trae ese curso y la ruta 40 les responde 403")
def _fuera_del_plan_para_ambos(estado: dict[str, Any]) -> None:
    for lista, respuesta in estado["rutas"]:
        assert all(h["asignatura"] != estado["fuera_del_plan"] for h in lista)
        assert (respuesta.status_code, respuesta.json()) == (403, M.AJENA)


@given("coordinacion.curso y direccion.amb con un nombre inventado cada una")
def _nombrar_coordinaciones(api: Any) -> None:
    nombres = [(COORD, "Cuenta inventada del curso"), (DIRECCION, "Cuenta inventada de la carrera")]
    for cuenta, nombre in nombres:
        api.dueno.execute("UPDATE acceso.usuario_autorizado SET nombre = %s WHERE correo = %s", (nombre, cuenta))


@when("las dos piden la ruta 39")
def _piden_las_dos_listas(api: Any, estado: dict[str, Any]) -> None:
    estado["listas"] = [_hilos(api, cuenta) for cuenta in (COORD, DIRECCION)]


@then("cada hilo trae el código del curso y el código y el nombre de la carrera")
def _solo_codigos_y_nombre_de_carrera(api: Any, estado: dict[str, Any]) -> None:
    nombre = api.uno("SELECT nombre FROM abet.carrera WHERE codigo = 'AMB'")
    for lista in estado["listas"]:
        [hilo] = [h for h in lista if h["asignatura"] == CURSO]
        assert (hilo["carrera"], hilo["carrera_nombre"]) == ("AMB", nombre)


@then("ninguna respuesta de las rutas 39 a 41 trae el nombre, el correo ni el identificador de cuenta de quien escribe")
def _sin_datos_de_coordinaciones(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    enviados = _enviar(api, mundo, DIRECCION)
    assert enviados.status_code == 201
    mensajes = api.sesion(COORD).get(MENSAJES, params=_consulta()).json()["mensajes"]
    for mensaje in [enviados.json(), *mensajes]:
        assert set(mensaje) == {"mensaje_id", "lado", "texto", "enviado_en"}
    texto = str([estado["listas"], mensajes, enviados.json()])
    assert all(valor not in texto for valor in (COORD, DIRECCION, "Cuenta inventada del curso", "Cuenta inventada de la carrera"))


@given("una conversación de profesor.902 con la coordinación del curso 999001")
def _conversacion_docente(api: Any, mundo: dict[str, Any]) -> None:
    M.conversar(api.dueno, mundo, DOCENTE, [(COORD, "Mensaje al docente")])


@when("direccion.amb pide la ruta 40 de esa conversación con profesor.902")
def _direccion_pide_conversacion_ajena(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["respuesta"] = M.leer(api, mundo, DIRECCION, DOCENTE)


@then("la lista conversaciones de su ruta 39 sale vacía")
def _direccion_no_ve_docentes(api: Any) -> None:
    assert M.lista(api, DIRECCION) == []


@given("coordinacion.curso también con la fila de la carrera AMB")
def _coordina_curso_y_carrera(api: Any) -> None:
    C.cuenta_coordinador(api.dueno, COORD, carrera="AMB")


@when("envía un mensaje al hilo del curso 999001 con carrera AMB")
def _envia_en_su_curso(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["respuesta"] = _enviar(api, mundo, COORD)


@then(parsers.parse("la ruta 41 responde 201 con el lado {lado}"))
def _lado_del_envio(estado: dict[str, Any], lado: str) -> None:
    assert estado["respuesta"].status_code == 201 and estado["respuesta"].json()["lado"] == lado


@then("la ruta 39 le trae ese hilo una sola vez")
def _solo_un_lado(api: Any) -> None:
    assert [(h["asignatura"], h["lado"]) for h in _hilos(api, COORD) if h["asignatura"] == CURSO] == [(CURSO, "COORDINACION")]


@given("el curso 999002 en el plan vigente de la carrera AMB con su propia coordinación")
def _segundo_curso(api: Any) -> None:
    _poner_en_plan(api, OTRO)


@when("coordinacion.curso envía un mensaje al hilo del curso 999002 con carrera AMB")
def _envia_como_carrera(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["respuesta"] = _enviar(api, mundo, COORD, asignatura=OTRO)


def _dejar_sin_contraparte(api: Any, mundo: dict[str, Any], situacion: str) -> None:
    if situacion == "el curso sin una cuenta de coordinación activa":
        M.quitar_coordinacion(api.dueno, mundo)
        return
    api.dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE carrera_id = %s AND usuario_id NOT IN (%s, %s)",
                      (mundo["carrera"]["AMB"], mundo["usuario"][COORD], mundo["usuario"][DIRECCION]))
    if situacion == "coordinacion.curso como única cuenta con la fila de la carrera":
        C.cuenta_coordinador(api.dueno, COORD, carrera="AMB")
        api.dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s AND carrera_id IS NOT NULL",
                          (mundo["usuario"][DIRECCION],))
    else:
        assert situacion == "direccion.amb dada de baja"
        V.dar_de_baja(api.dueno, DIRECCION)


@given(parsers.parse("el curso 999001 sin mensajes con la carrera y {situacion}"))
def _sin_contraparte_ni_historial(api: Any, mundo: dict[str, Any], situacion: str) -> None:
    api.dueno.execute("DELETE FROM acceso.mensaje")
    _dejar_sin_contraparte(api, mundo, situacion)


@when(parsers.parse("{cuenta} pide las rutas 39, 40, 41 y 42 de ese hilo"))
def _pide_todas_las_rutas(api: Any, mundo: dict[str, Any], estado: dict[str, Any], cuenta: str) -> None:
    cliente = api.sesion(CUENTAS[cuenta])
    estado["lista"] = _hilos(api, CUENTAS[cuenta])
    estado["rutas"] = [cliente.get(MENSAJES, params=_consulta()), _enviar(api, mundo, CUENTAS[cuenta]),
                       cliente.post(LECTURA, params=_consulta(), json={"hasta": estado["mensajes"][-1]})]


@then("con_la_carrera no lo trae y las otras tres responden 403")
def _no_conversan_consigo_mismas(estado: dict[str, Any]) -> None:
    assert all(h["asignatura"] != CURSO for h in estado["lista"])
    assert [(r.status_code, r.json()) for r in estado["rutas"]] == [(403, M.AJENA)] * 3


@given(parsers.parse("el hilo con sus dos mensajes y {situacion}"))
def _sin_contraparte_con_historial(api: Any, mundo: dict[str, Any], situacion: str) -> None:
    _dejar_sin_contraparte(api, mundo, situacion)


@when(parsers.parse("{cuenta} lo lee y después envía un mensaje"))
def _trata_de_enviar_sin_contraparte(api: Any, mundo: dict[str, Any], estado: dict[str, Any], cuenta: str) -> None:
    periodo = estado.get("periodo", C.PERIODO)
    estado["lectura"] = api.sesion(CUENTAS[cuenta]).get(MENSAJES, params=_consulta(periodo=periodo))
    estado["respuesta"] = _enviar(api, mundo, CUENTAS[cuenta], periodo=periodo)


@then(parsers.parse("la ruta 40 responde 200 con puede_escribir falso y la ruta 41 responde 409 con «{detalle}»"))
def _solo_queda_leer(estado: dict[str, Any], detalle: str) -> None:
    _solo_lectura(estado)
    _detalle_del_conflicto(estado, detalle)


@given("el curso 999001 que deja de estar en el plan vigente de la carrera AMB")
def _cambio_de_plan(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    # Usa un curso sin planes de medición que impidan retirar su fila curricular.
    api.dueno.execute("DELETE FROM acceso.mensaje")
    _poner_en_plan(api, TERCERO)
    estado["mensajes"] = _sembrar(api, mundo, curso=TERCERO, coordinacion=V.COORD_999003)
    _quitar_plan(api, TERCERO)


@when("coordinacion.curso y direccion.amb piden la ruta 40 de su hilo")
def _piden_hilo_fuera_del_plan(api: Any, estado: dict[str, Any]) -> None:
    estado["rutas"] = [api.sesion(cuenta).get(MENSAJES, params=_consulta(TERCERO)) for cuenta in (V.COORD_999003, DIRECCION)]


@then("las dos reciben 403 y la base conserva los dos mensajes")
def _el_plan_cierra_pero_conserva(api: Any, estado: dict[str, Any]) -> None:
    assert [(r.status_code, r.json()) for r in estado["rutas"]] == [(403, M.AJENA)] * 2
    assert api.uno("SELECT count(*) FROM acceso.mensaje") == 2


@given("profesor.902 sin ninguna sección del curso 999001")
def _deja_el_curso(api: Any, mundo: dict[str, Any]) -> None:
    V.dejar_de_dictar(api.dueno, mundo, DOCENTE, "902")


@when("pide las rutas 39 y 40 del curso, sin carrera y con carrera AMB")
def _docente_que_dejo_curso_pide_rutas(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    estado["lista"] = M.lista(api, DOCENTE)
    estado["rutas"] = [M.leer(api, mundo, DOCENTE, **consulta) for consulta in ({}, {"carrera": "AMB"})]


@then("la lista no trae el curso y la ruta 40 responde 403 en los dos casos")
def _docente_solo_ve_sus_cursos(estado: dict[str, Any]) -> None:
    assert all(h["asignatura"] != CURSO for h in estado["lista"])
    assert [(r.status_code, r.json()) for r in estado["rutas"]] == [(403, M.AJENA)] * 2


@pytest.fixture
def api_v26(base_desechable: Any) -> Iterator[tuple[Any, dict[str, Any]]]:
    with base_desechable.abierta(hasta=(1, 26), despues=(V.A.VARIAS,)) as anterior, ExitStack() as pila:
        with psycopg.connect(anterior.conexion, autocommit=True) as dueno:
            datos = V.sembrar(dueno)
            yield V.A.Api(anterior, dueno, V.A.ajustes_de(anterior), pila), datos


def _filas_de_v26(api: Any) -> list[Any]:
    return [
        api.dueno.execute("SELECT conversacion_id, periodo_id, asignatura_id, profesor_id, creada_en FROM acceso.conversacion"
                          " ORDER BY conversacion_id").fetchall(),
        api.dueno.execute("SELECT * FROM acceso.mensaje ORDER BY mensaje_id").fetchall(),
        api.dueno.execute("SELECT * FROM acceso.conversacion_lectura ORDER BY conversacion_id, usuario_id").fetchall(),
    ]


@given("una base en V1_26 con una conversación de profesor.902, dos mensajes y una lectura")
def _datos_anteriores(api_v26: tuple[Any, dict[str, Any]], estado: dict[str, Any]) -> None:
    api, mundo = api_v26
    estado["anteriores"] = M.conversar(api.dueno, mundo, DOCENTE, [(DOCENTE, M.DOS[0]), (COORD, M.DOS[1])])
    api.dueno.execute("INSERT INTO acceso.conversacion_lectura SELECT conversacion_id, %s, %s FROM acceso.conversacion",
                      (mundo["usuario"][DOCENTE], estado["anteriores"][-1]))
    estado["v26"] = _filas_de_v26(api)


@when("corre la migración del hilo con la carrera")
def _migrar_base_con_datos(base_desechable: Any, api_v26: tuple[Any, dict[str, Any]]) -> None:
    api, _ = api_v26
    ruta = RAIZ / "db/migration/V1_27__hilo_con_la_carrera.sql"
    base_desechable._psql(api.base.nombre, "-1", "-f", str(ruta))
    base_desechable._psql(api.base.nombre, "-v", f"rol_app={api.base.rol_app}", "-f", str(B.CREAR_ROL))


@then("la conversación, los mensajes y la lectura conservan todos sus valores")
def _filas_intactas(api_v26: tuple[Any, dict[str, Any]], estado: dict[str, Any]) -> None:
    assert _filas_de_v26(api_v26[0]) == estado["v26"]


@then("las rutas 39 a 42 responden a sus dos partes lo mismo que antes, salvo la clave con_la_carrera vacía")
def _compatibilidad_docente(api_v26: tuple[Any, dict[str, Any]], estado: dict[str, Any]) -> None:
    api, mundo = api_v26
    api.dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE carrera_id IS NOT NULL")
    for cuenta, sin_leer in [(DOCENTE, 0), (COORD, 1)]:
        respuesta = api.sesion(cuenta).get(LISTA)
        assert respuesta.status_code == 200 and respuesta.json()["con_la_carrera"] == []
        [propia] = [c for c in respuesta.json()["conversaciones"] if c["asignatura"] == CURSO and c["ultimo_en"]]
        assert propia["sin_leer"] == sin_leer and propia["puede_escribir"] is True
        respuesta = M.leer(api, mundo, cuenta)
        assert respuesta.status_code == 200
        assert [m["mensaje_id"] for m in respuesta.json()["mensajes"]] == estado["anteriores"]
    for cuenta in (DOCENTE, COORD):
        assert M.enviar(api, mundo, cuenta, "Mensaje posterior a la migración").status_code == 201
        assert M.marcar(api, mundo, cuenta, estado["anteriores"][-1]).status_code == 204


@when(parsers.parse("el dueño de la base inserta una conversación con {contraparte}"))
def _contrapartes_invalidas(api: Any, mundo: dict[str, Any], estado: dict[str, Any], contraparte: str) -> None:
    lados = (mundo["usuario"][DOCENTE], mundo["carrera"]["AMB"]) if contraparte == "un docente y una carrera" else (None, None)
    with pytest.raises(psycopg.Error) as falla:
        api.dueno.execute("""INSERT INTO acceso.conversacion (periodo_id, asignatura_id, profesor_id, carrera_id)
                             VALUES (%s, %s, %s, %s)""", (mundo["periodo"], mundo["asignatura"][CURSO], *lados))
    estado["sqlstate"] = falla.value.sqlstate


@then("la base responde el SQLSTATE 23514")
def _una_sola_contraparte(estado: dict[str, Any]) -> None:
    assert estado["sqlstate"] == "23514"


@given(parsers.parse("un mensaje sembrado a propósito con el lado {lado} en {hilo}"))
def _sembrar_lado_ajeno(api: Any, mundo: dict[str, Any], estado: dict[str, Any], lado: str, hilo: str) -> None:
    if hilo == "el hilo con la carrera":
        mensaje = estado["mensajes"][0]
    else:
        [mensaje] = M.conversar(api.dueno, mundo, DOCENTE, [(DOCENTE, "Mensaje al curso")])
    estado["original"] = api.uno("SELECT lado FROM acceso.mensaje WHERE mensaje_id = %s", mensaje)
    estado["mal_lado"] = mensaje
    api.dueno.execute("UPDATE acceso.mensaje SET lado = %s WHERE mensaje_id = %s", (lado, mensaje))


@when("corre la consulta de control de los mensajes")
def _correr_q30(api: Any, estado: dict[str, Any]) -> None:
    estado["control"] = api.dueno.execute(B.consulta_de_control("30")).fetchall()


@then("devuelve su identificador sin el texto")
def _q30_solo_identificador(estado: dict[str, Any]) -> None:
    assert estado["control"] == [("mensaje", estado["mal_lado"], "LADO_NO_ES_DE_LA_CONVERSACION")]


@then("sin esa siembra devuelve 0 filas, también después de cambiar las dos coordinaciones")
def _q30_no_depende_del_relevo(api: Any, mundo: dict[str, Any], estado: dict[str, Any]) -> None:
    api.dueno.execute("UPDATE acceso.mensaje SET lado = %s WHERE mensaje_id = %s", (estado["original"], estado["mal_lado"]))
    assert api.dueno.execute(B.consulta_de_control("30")).fetchall() == []
    _relevo(api, mundo, "del curso 999001", "coordinacion.curso")
    _relevo(api, mundo, "de la carrera AMB", "direccion.amb")
    assert api.dueno.execute(B.consulta_de_control("30")).fetchall() == []


@when("corre el respaldo, los roles de los reportes consultan los mensajes y direccion.amb envía un mensaje")
def _respaldo_y_reportes(api: Any, mundo: dict[str, Any], estado: dict[str, Any], base_desechable: Any, tmp_path: Path) -> None:
    salida = V.respaldar(api, base_desechable, tmp_path, ("V1_18__enlace_de_activacion", "V1_26__mensajes", "V1_27__hilo_con_la_carrera"))
    assert salida.returncode == 0, salida.stderr
    [cifrado] = tmp_path.glob("*.dump.gpg")
    volcado = tmp_path / "abierto.dump"
    entorno = base_desechable._entorno()
    subprocess.run(["gpg", "--batch", "--yes", "--quiet", "--pinentry-mode", "loopback", "--passphrase-fd", "0",
                    "--no-symkey-cache", "--decrypt", "--output", str(volcado), str(cifrado)],
                   input=V.FRASE_INVENTADA + "\n", env=entorno, capture_output=True, text=True, check=True)
    estado["indice"] = subprocess.run(["pg_restore", "--list", str(volcado)], capture_output=True, text=True, check=True, env=entorno).stdout
    base_desechable._psql(api.base.nombre, "-f", str(B.ROLES_LECTURA))
    with psycopg.connect(api.base.conexion, autocommit=True) as conexion:
        for rol in ("abet_lectura", "powerbi_lectura"):
            conexion.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(rol)))
            with pytest.raises(psycopg.errors.InsufficientPrivilege) as falla:
                conexion.execute("SELECT texto FROM acceso.mensaje")
            assert falla.value.sqlstate == "42501"
    assert _enviar(api, mundo, DIRECCION).status_code == 201


@then("el archivo no trae ninguna fila de mensajes y los roles reciben el SQLSTATE 42501")
def _el_respaldo_omite_los_datos(estado: dict[str, Any]) -> None:
    for tabla in ("conversacion", "conversacion_lectura", "mensaje"):
        assert f" TABLE acceso {tabla} " in estado["indice"]
        assert f" TABLE DATA acceso {tabla} " not in estado["indice"]


@then("la línea del registro trae la cuenta, el curso y la carrera, sin el texto")
def _registro_sin_textos(mundo: dict[str, Any], caplog: pytest.LogCaptureFixture) -> None:
    [linea] = M.lineas(caplog, "mensaje_enviado")
    assert f'usuario_id={mundo["usuario"][DIRECCION]}' in linea and "asignatura=999001 carrera=AMB" in linea
    assert all(texto not in linea for texto in (*M.DOS, "Mensaje inventado", DIRECCION))


scenarios(HILO, RELEVO, RESERVA)
