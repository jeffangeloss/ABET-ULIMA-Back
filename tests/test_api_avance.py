"""Pruebas de la ruta 17 GET /api/avance fuera de los .feature (T038 de la spec 008, T033 y T035 de la spec 007).

Cada prueba nombra la regla de negocio (business rule, BR) de specs/features/avance/avance.spec.md o de
specs/features/acceso/acceso.spec.md que comprueba, con lo que debe pasar y lo que no debe pasar. La base es la copia
desechable de tests/api_de_prueba.py, con los datos de 2026-2 y los de varias secciones, en el clúster desechable y
nunca en localhost:5432. Los escenarios de avance_del_registro.feature y avance_del_curso.feature viven en
tests/aceptacion/pasos/test_avance_feature.py.
"""

from __future__ import annotations

import importlib.util
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from abet_carga import avance, r17
from app import permisos
from app.rutas import avance as ruta_avance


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
SIN_ALCANCE = "coordinacion.sin.alcance@example.invalid"
SOLO_COORDINACION = {"detail": "Esta página es de la Coordinación."}
# Spec 025 (FR-304 y FR-351): r17 suma declarada (la carga tiene al menos una declaración) y descargado (la cuenta descargó la vigente).
SIN_CARGA = {"listo": False, "motivo": "SIN_CARGA_PUBLICADA", "provisional": None, "declarada": False, "descargado": False}
VACIO = {"secciones": 0, "PUBLICADA": 0, "CON_RECHAZO": 0, "SIN_CARGA": 0, "SIN_PROFESOR": 0, "SIN_PLAN": 0}


def _avance(cliente: Any, **parametros: str) -> dict[str, Any]:
    respuesta = cliente.get("/api/avance", params=parametros or {"periodo": A.PERIODO})
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.headers["cache-control"] == "no-store"
    return respuesta.json()


def test_br_avance_04_el_conteo_trae_cada_etapa_aunque_valga_0() -> None:
    assert avance.conteo([]) == VACIO
    assert list(avance.conteo(["SIN_PLAN"])) == ["secciones", *avance.ETAPAS]
    assert avance.conteo(["PUBLICADA", "SIN_PLAN", "PUBLICADA"]) == {**VACIO, "secciones": 3, "PUBLICADA": 2,
                                                                      "SIN_PLAN": 1}


@pytest.mark.parametrize(("listo", "marcadas", "esperado"), [
    (True, {31}, True),
    (True, {32}, False),
    (False, set(), None),
])
def test_fr012_la_respuesta_solo_marca_r17_listos(
    listo: bool, marcadas: set[int], esperado: bool | None,
) -> None:
    visible = permisos.SeccionVisible(21, "2026-2", "450002", "Curso de prueba", "410")
    seccion = ruta_avance._seccion(
        visible, avance.Etapa("PUBLICADA", 31),
        r17.Disponibilidad(listo, None if listo else "DECLARACION_PENDIENTE"), marcadas,
    )
    assert seccion["r17"]["provisional"] is esperado


def test_br_acceso_13_una_coordinacion_sin_alcance_no_ve_ninguna_seccion(api: Any) -> None:
    api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR')", (SIN_ALCANCE,))
    cliente = api.sesion(SIN_ALCANCE)
    for periodo in ("2026-2", "2026-1"):
        assert _avance(cliente, periodo=periodo) == {"periodo": periodo, "conteo": VACIO, "secciones": []}
    # La coordinación con la carrera AMB, en la misma base, sí ve las cinco secciones de 2026-2.
    assert _avance(api.sesion(A.COORDINACION))["conteo"]["secciones"] == 5


def test_br_acceso_12_el_profesor_recibe_403_antes_del_422_y_sin_secciones(api: Any) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    # El profesor sí ve su sección en la ruta 4, así que el 403 no sale de una lista vacía.
    assert [s["numero"] for s in cliente.get("/api/secciones").json()] == ["410"]
    for parametros in ({"periodo": "2026-2"}, {"periodo": "2026"}, {"periodo": "26-1"}, {}):
        respuesta = cliente.get("/api/avance", params=parametros)
        assert respuesta.status_code == 403, (parametros, respuesta.text)
        assert respuesta.json() == SOLO_COORDINACION
        assert respuesta.headers["cache-control"] == "no-store"


def test_br_acceso_06_una_coordinacion_dada_de_baja_no_lee_el_avance(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    assert _avance(cliente)["conteo"]["secciones"] == 5
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (A.COORDINACION,))
    respuesta = cliente.get("/api/avance", params={"periodo": A.PERIODO})
    assert respuesta.status_code in (401, 403), respuesta.text
    assert "secciones" not in respuesta.json()


def test_br_avance_01_la_ruta_17_figura_en_las_rutas_registradas_y_sin_cookie_responde_401(api: Any) -> None:
    cliente = api.cliente()
    assert ("GET", "/api/avance") in R.operaciones(cliente)
    assert ("GET", "/api/avance") not in R.PUBLICAS
    respuesta = R.sin_cookie(cliente, {"seccion": api.seccion("410"), "carga": 1})[("GET", "/api/avance")]
    assert respuesta.status_code == 401
    assert respuesta.json() == R.VENCIDA
    assert respuesta.headers["cache-control"] == "no-store"


def test_br_avance_03_la_lectura_no_escribe_en_ninguna_tabla(api: Any) -> None:
    antes = api.conteos()
    sesiones = api.uno("SELECT count(*) FROM acceso.sesion")
    cliente = api.sesion(A.COORDINACION)
    _avance(cliente)
    _avance(cliente, periodo="2026-1")
    assert api.conteos() == antes
    # Solo el ingreso de la coordinación suma una sesión, y la lectura no suma otra.
    assert api.uno("SELECT count(*) FROM acceso.sesion") == sesiones + 1


def test_sc_005_la_ruta_17_responde_60_secciones_en_menos_de_1_s(api: Any) -> None:
    api.dueno.execute(
        "INSERT INTO abet.seccion (periodo_id, asignatura_id, numero) SELECT pe.periodo_id, a.asignatura_id, n::text"
        " FROM abet.periodo pe, abet.asignatura a, generate_series(500, 554) AS n"
        " WHERE pe.codigo = %s AND a.codigo = '450002'", (A.PERIODO,))
    cliente = api.sesion(A.COORDINACION)
    assert _avance(cliente)["conteo"]["secciones"] == 60
    duraciones = []
    for _ in range(3):
        inicio = time.perf_counter()
        cuerpo = _avance(cliente)
        duraciones.append(time.perf_counter() - inicio)
    assert cuerpo["conteo"] == {**VACIO, "secciones": 60, "SIN_CARGA": 5, "SIN_PROFESOR": 55}
    assert sorted(duraciones)[1] < 1.0, duraciones


def _r17_de(cuerpo: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """El r17 de cada sección por asignatura y número, porque la 410 es de 450002 y de 450010."""
    return {f"{seccion['asignatura']['codigo']}-{seccion['numero']}": seccion["r17"] for seccion in cuerpo["secciones"]}


def test_br_avance_06_cada_seccion_trae_r17_con_listo_motivo_y_provisional(api: Any) -> None:
    cuerpo = _avance(api.sesion(A.COORDINACION))
    assert len(cuerpo["secciones"]) == 5
    for seccion in cuerpo["secciones"]:
        # Spec 024 (FR-252, BR-AVANCE-07) suma `so` y la spec 027 (AD-465) suma `trabajos`, las dos al final de la lista cerrada.
        assert list(seccion) == ["seccion_id", "asignatura", "numero", "etapa", "carga_id", "r17", "so", "trabajos"]
        # Spec 025 (FR-304 y FR-351) suma declarada y descargado al final de r17.
        assert list(seccion["r17"]) == ["listo", "motivo", "provisional", "declarada", "descargado"]
    # Ninguna sección tiene carga PUBLICADA, y ninguna trae un R-17 listo.
    assert all(seccion["r17"] == SIN_CARGA for seccion in cuerpo["secciones"])


@pytest.mark.parametrize("provisional", [True, False])
def test_br_avance_06_la_seccion_publicada_pasa_de_declaracion_pendiente_a_lista_al_declarar(
    api: Any, provisional: bool,
) -> None:
    cliente = api.sesion(A.COORDINACION)
    if not provisional:
        C.conjunto_aprobado(api.dueno)
    carga = C.publicar(api.dueno, asignatura="450002", numero="410", pis=("5.1", "5.2", "5.3"),
                       conjunto=C.BORRADOR if provisional else C.APROBADO,
                       filas=C.filas_inventadas(3, desde=99000301, niveles=(3, 3, 3)),
                       nombre_archivo="avance_r17_410.xlsx")
    antes = _avance(cliente)
    # La etapa sigue en PUBLICADA (BR-AVANCE-03), aunque su R-17 todavía no salga.
    assert {f"{s['asignatura']['codigo']}-{s['numero']}": s["etapa"] for s in antes["secciones"]}["450002-410"] == "PUBLICADA"
    assert _r17_de(antes)["450002-410"] == {"listo": False, "motivo": "DECLARACION_PENDIENTE", "provisional": None, "declarada": False, "descargado": False}
    assert [r for numero, r in _r17_de(antes).items() if numero != "450002-410"] == [SIN_CARGA] * 4
    C.declarar(api.dueno, carga)
    despues = _avance(cliente)
    assert _r17_de(despues)["450002-410"] == {"listo": True, "motivo": None, "provisional": provisional, "declarada": True, "descargado": False}
    assert [r for numero, r in _r17_de(despues).items() if numero != "450002-410"] == [SIN_CARGA] * 4
    # El conteo y las demás claves no cambian por el campo nuevo.
    assert despues["conteo"] == antes["conteo"]


def test_br_avance_06_una_carga_rechazada_o_reemplazada_no_deja_el_r17_listo(api: Any) -> None:
    cliente = api.sesion(A.COORDINACION)
    anterior = C.publicar(api.dueno, asignatura="450002", numero="410", pis=("5.1", "5.2", "5.3"),
                          filas=C.filas_inventadas(3, desde=99000301, niveles=(3, 3, 3)),
                          nombre_archivo="avance_r17_410.xlsx")
    C.declarar(api.dueno, anterior)
    assert _r17_de(_avance(cliente))["450002-410"] == {"listo": True, "motivo": None, "provisional": True,
                                                         "declarada": True, "descargado": False}
    # La sucesora PUBLICADA, todavía sin declaración, deja la sección en DECLARACION_PENDIENTE: lo declarado de la
    # carga REEMPLAZADA no cuenta para ella.
    C.reemplazar(api.dueno, anterior)
    assert _r17_de(_avance(cliente))["450002-410"] == {"listo": False, "motivo": "DECLARACION_PENDIENTE", "provisional": None, "declarada": False, "descargado": False}
    # Una sección con solo una carga RECHAZADA no trae R-17 listo.
    C.rechazar(api.dueno, motivo="SECCION_NO_COINCIDE", asignatura="450002", numero="411",
               nombre_archivo="avance_r17_rechazada_411.xlsx")
    assert _r17_de(_avance(cliente))["450002-411"] == SIN_CARGA


def test_br_avance_06_la_ruta_17_dice_lo_mismo_que_la_ruta_7(api: Any) -> None:
    """Para cada carga PUBLICADA, el motivo de r17 es el 409 o el 422 que la ruta 7 responde, con su mensaje."""
    from abet_carga import r17

    cliente = api.sesion(A.COORDINACION)
    lista = C.publicar(api.dueno, asignatura="450002", numero="410", pis=("5.1", "5.2", "5.3"),
                       filas=C.filas_inventadas(3, desde=99000301, niveles=(3, 3, 3)),
                       nombre_archivo="avance_r17_410.xlsx")
    C.declarar(api.dueno, lista)
    pendiente = C.publicar(api.dueno, asignatura="450002", numero="411", pis=("5.1", "5.2", "5.3"),
                           filas=C.filas_inventadas(3, desde=99000311, niveles=(3, 3, 3)),
                           nombre_archivo="avance_r17_411.xlsx")
    r17_de = _r17_de(_avance(cliente))
    assert cliente.get(f"/api/cargas/{lista}/r17.xlsx").status_code == 200 and r17_de["450002-410"]["listo"] is True
    respuesta = cliente.get(f"/api/cargas/{pendiente}/r17.xlsx")
    razon = r17.RAZONES[r17_de["450002-411"]["motivo"]]
    assert (respuesta.status_code, respuesta.json()) == (razon.codigo_http, {"detail": razon.mensaje})
    assert r17_de["450002-411"] == {"listo": False, "motivo": "DECLARACION_PENDIENTE", "provisional": None, "declarada": False, "descargado": False}


def test_br_avance_06_la_lectura_con_r17_no_escribe_y_el_profesor_sigue_sin_leerla(api: Any) -> None:
    carga = C.publicar(api.dueno, asignatura="450002", numero="410", pis=("5.1", "5.2", "5.3"),
                       filas=C.filas_inventadas(3, desde=99000301, niveles=(3, 3, 3)),
                       nombre_archivo="avance_r17_410.xlsx")
    C.declarar(api.dueno, carga)
    antes = api.conteos()
    _avance(api.sesion(A.COORDINACION))
    assert api.conteos() == antes
    respuesta = api.sesion(A.DOCENTE_410).get("/api/avance", params={"periodo": A.PERIODO})
    assert respuesta.status_code == 403 and "r17" not in respuesta.text


def _etapas_de(cuerpo: dict[str, Any]) -> dict[str, str]:
    """La etapa de cada sección por asignatura y número."""
    return {f"{seccion['asignatura']['codigo']}-{seccion['numero']}": seccion["etapa"] for seccion in cuerpo["secciones"]}


# BR-AVANCE-03, cambio del 2026-12-07 (spec 016, J-51 ligera): la coordinación que dicta cuenta como docente de la sección.

def test_br_avance_03_la_coordinacion_que_dicta_su_seccion_da_sin_carga_y_luego_con_rechazo(api: Any) -> None:
    C.base_de_direccion(api.dueno)
    cliente = api.sesion(C.DIRECCION)
    # Es el único docente de 450004 sección 410, y puede subir, así que la sección no está «sin profesor».
    assert _etapas_de(_avance(cliente))["450004-410"] == "SIN_CARGA"
    # Una subida suya rechazada no queda tapada por SIN_PROFESOR.
    C.rechazar(api.dueno, motivo="SECCION_NO_COINCIDE", asignatura="450004", numero="410",
               nombre_archivo="avance_direccion_rechazada_410.xlsx")
    assert _etapas_de(_avance(cliente))["450004-410"] == "CON_RECHAZO"


def test_br_avance_03_la_coordinacion_con_su_fila_fuera_del_alcance_o_de_baja_sigue_dando_sin_profesor(api: Any) -> None:
    C.base_de_direccion(api.dueno)
    # coord.450010 tiene alcance solo de 450010 y su fila de docente cae en 450004 410, fuera de su alcance.
    C.cuenta_coordinador(api.dueno, C.COORD_450010, dicta=("450004", "410"))
    C.cuenta_coordinador(api.dueno, C.DIRECCION)
    api.dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id = %s", (C.usuario(api.dueno, C.DIRECCION),))
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (C.COORD_450010,))
    assert _etapas_de(_avance(api.sesion(A.COORDINACION)))["450004-410"] == "SIN_PROFESOR"
    # Con la cuenta activa pero su fila fuera de alcance, la etapa es la misma.
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = true WHERE correo = %s", (C.COORD_450010,))
    assert _etapas_de(_avance(api.sesion(A.COORDINACION)))["450004-410"] == "SIN_PROFESOR"
