"""Pruebas de las rutas 39 a 42 de los mensajes (spec 028, entrega 2, T984 y T985), con el rol de la aplicación y datos inventados.

Los escenarios de los .feature viven en tests/aceptacion/pasos. Aquí van los bordes que un .feature no nombra. Los esperados van escritos
a mano.
"""

from __future__ import annotations

import logging
import runpy
from pathlib import Path
from typing import Any

import pytest

from app import permisos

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


# Cuántas consultas manda cada lectura


def _muchas_conversaciones(api: Any, mundo: dict[str, Any], cuantas: int) -> None:
    """Más docentes de la 902 con un mensaje cada uno, para que la coordinación tenga una conversación con cada cual."""
    for numero in range(cuantas):
        correo = f"docente.masivo{numero}@example.invalid"
        mundo["usuario"][correo] = C.uno(api.dueno, "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'PROFESOR')"
                                                    " RETURNING usuario_id", (correo,))
        V.dictar(api.dueno, mundo, correo, "902")
        M.conversar(api.dueno, mundo, correo, [(correo, "Mensaje inventado")])


@pytest.mark.parametrize("ruta, esperadas", [("/api/conversaciones", 2), ("/api/conversaciones/mensajes", 4)])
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
