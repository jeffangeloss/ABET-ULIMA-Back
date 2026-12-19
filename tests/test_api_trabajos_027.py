"""Pruebas de las rutas 32 y 33 y del campo `trabajos` de la ruta 17 (spec 027, T867, T868 y T870, FR-326, FR-327 y AD-455 a AD-460).

La base es la copia desechable de tests/api_de_prueba.py con los datos de 2026-2, los de varias secciones y las semillas de la spec 027
de tests/cargas_de_prueba.py: la 410 de 450002 con 13 filas de datos y 11 evaluados, la 412 con tres alumnos y dos evaluados y la coordinación
que dicta la 410. La API se conecta con el rol de la aplicación y las comprobaciones leen con la conexión del dueño. Los códigos son inventados.
"""

from __future__ import annotations

import importlib.util
import json
import logging
import os
import re
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

from abet_carga import trabajos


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
base, api = A.base, A.api
SIN_ALCANCE = {"detail": "La sección no está a su cargo."}
FORMA = {"detail": "La petición no tiene la forma esperada."}
CLAVES_32 = ["seccion_id", "periodo", "asignatura", "numero", "carga_id", "pi", "evaluados", "plantilla", "revision"]
CLAVES_REVISION = ["revision_id", "carga_id", "plantilla_id", "evaluados", "ligados", "trabajos", "completa", "guardada_en", "piezas"]
CLAVES_PI = ["so", "pi", "descripcion", "instrumento", "descripcion_instrumento", "estadio", "descriptores"]
CLAVES_PIEZA = ["orden", "pieza", "rotulo", "tipos", "obligatoria", "modo", "tope_bytes"]
CODIGO_DE_8_CIFRAS = re.compile(r"\d{8}")
CONTRATO = "docs/03-api/contrato.md"


@pytest.fixture(scope="module")
def plantilla(base_desechable: Any) -> Iterator[Any]:
    """La base de api_de_prueba.plantilla con las semillas de la spec 027, que cada prueba copia."""
    with base_desechable.abierta(despues=(A.VARIAS,)) as sembrada:
        with psycopg.connect(sembrada.conexion) as conexion:
            C.sembrar_trabajos_027(conexion)
            C.plantilla_de_prueba_027(conexion)
            conexion.commit()
        yield sembrada


# --- Ayudas ---

def _url(seccion_id: int) -> str:
    return f"/api/secciones/{seccion_id}/trabajos"


def _carga_publicada(api: Any, seccion_id: int) -> int:
    return int(api.uno("SELECT carga_id FROM abet.carga WHERE seccion_id = %s AND estado = 'PUBLICADA'", seccion_id))


def _general(api: Any) -> int:
    return int(api.uno("SELECT plantilla_id FROM abet.plantilla_trabajos WHERE asignatura_id IS NULL AND periodo_id IS NULL"))


def _prueba(api: Any) -> int:
    """La plantilla de prueba de 450002 en 2026-2, versión 1, con «Trabajo» y «Bitácora», que es la vigente de la 410."""
    return int(api.uno("SELECT p.plantilla_id FROM abet.plantilla_trabajos p JOIN abet.asignatura a USING (asignatura_id)"
                       " WHERE a.codigo = '450002' AND p.version = 1"))


def _cuerpo(api: Any, seccion_id: int, **cambios: Any) -> dict[str, Any]:
    """Cuerpo válido de la 410: 11 de 11 ligados en 3 trabajos, con la pieza obligatoria cubriendo a los 11 y la otra a 4."""
    cuerpo: dict[str, Any] = {"carga_id": _carga_publicada(api, seccion_id), "plantilla_id": _prueba(api), "ligados": 11,
                              "trabajos": 3, "piezas": [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 4}]}
    cuerpo.update(cambios)
    return cuerpo


def _revisiones(api: Any) -> int:
    return int(api.uno("SELECT count(*) FROM abet.revision_trabajos"))


def _forma(valor: Any) -> Any:
    """Claves de un objeto, con la forma de sus objetos anidados y de los de sus listas, sin los valores."""
    if isinstance(valor, dict):
        return {clave: _forma(hijo) for clave, hijo in valor.items()}
    if isinstance(valor, list) and valor and isinstance(valor[0], dict):
        return [_forma(valor[0])]
    return None


def _ejemplo_del_contrato(seccion: str, bloque: int = 0) -> Any:
    """Un bloque ```jsonc de una subsección de la sección 25 del contrato del Front, o None sin ABET_FRONT_RAIZ."""
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    contrato = Path(raiz) / CONTRATO if raiz else None
    if contrato is None or not contrato.is_file():
        return None
    texto = contrato.read_text(encoding="utf-8").split(f"### {seccion}", 1)[1].split("\n### ", 1)[0]
    codigo = texto.split("```jsonc", bloque + 1)[bloque + 1].split("```", 1)[0]
    return json.loads("\n".join(linea for linea in codigo.splitlines() if not linea.lstrip().startswith("//")))


# --- Ruta 32 ---

def test_la_ruta_32_sin_sesion_responde_401(api: Any) -> None:
    respuesta = api.cliente().get(_url(api.seccion("410")))
    assert respuesta.status_code == 401


@pytest.mark.parametrize("correo", [A.COORDINACION, A.DOCENTE_411, "ninguno"])
def test_la_ruta_32_no_deja_pasar_a_quien_no_dicta_la_seccion(api: Any, correo: str) -> None:
    """La coordinación sin fila en la sección (la ruta 17 sí se la muestra) y el profesor de otra sección reciben 403 (AD-455)."""
    if correo == "ninguno":
        respuesta = api.sesion(A.DOCENTE_410).get(_url(2_000_000_000))
    else:
        respuesta = api.sesion(correo).get(_url(api.seccion("410")))
    assert (respuesta.status_code, respuesta.json()) == (403, SIN_ALCANCE)
    assert not CODIGO_DE_8_CIFRAS.search(respuesta.text)


def test_la_ruta_32_sin_carga_publicada_responde_409_con_su_codigo(api: Any) -> None:
    respuesta = api.sesion(A.DOCENTE_411).get(_url(api.seccion("411")))
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "La sección todavía no tiene un export publicado.", "codigo": "SIN_CARGA_PUBLICADA"}


def test_la_ruta_32_entrega_los_11_evaluados_de_la_410_con_su_nivel_por_pi_y_la_plantilla_del_curso(api: Any) -> None:
    respuesta = api.sesion(A.DOCENTE_410).get(_url(api.seccion("410")))
    assert respuesta.status_code == 200 and respuesta.headers["cache-control"] == "no-store"
    cuerpo = respuesta.json()
    assert list(cuerpo) == CLAVES_32
    assert cuerpo["periodo"] == A.PERIODO and cuerpo["numero"] == "410"
    assert cuerpo["asignatura"] == {"codigo": "450002", "nombre": api.uno(
        "SELECT nombre FROM abet.asignatura WHERE codigo = '450002'")}
    assert cuerpo["carga_id"] == _carga_publicada(api, api.seccion("410"))
    assert [(p["so"], p["pi"]) for p in cuerpo["pi"]] == [(5, "5.1"), (5, "5.2"), (5, "5.3")]
    assert all(list(p) == CLAVES_PI and all(list(d) == ["nivel", "descriptor"] for d in p["descriptores"]) for p in cuerpo["pi"])
    # El esperado sale de las semillas y no de la ruta: 99000001 a 99000011 con los niveles de la fila, sin los 2 rechazados.
    assert cuerpo["evaluados"] == [{"codigo": codigo, "niveles": list(C.niveles_027(i))}
                                   for i, codigo in enumerate(C.codigos_410_027())]
    assert len(cuerpo["evaluados"]) == 11
    plantilla = cuerpo["plantilla"]
    assert list(plantilla) == ["plantilla_id", "version", "piezas"] and plantilla["version"] == 1
    assert plantilla["plantilla_id"] == _prueba(api)
    assert [list(pieza) for pieza in plantilla["piezas"]] == [CLAVES_PIEZA, CLAVES_PIEZA]
    assert [(p["orden"], p["pieza"], p["rotulo"], p["tipos"], p["obligatoria"], p["modo"], p["tope_bytes"])
            for p in plantilla["piezas"]] == [
        (1, "Trabajo", "Trabajo", ["pdf", "doc", "docx"], True, "LIBRE", None),
        (2, "Bitacora", "Bitácora", ["pdf"], False, "LIBRE", None)]
    assert cuerpo["revision"] is None


def test_la_ruta_32_trae_en_cada_pi_su_descripcion_su_instrumento_y_los_descriptores_de_la_rubrica_general_de_esa_carga(api: Any) -> None:
    """Esperado escrito a mano: el catálogo de Ambiental se deja con descriptores solo en el PI 5.1, y uno homónimo de Industrial no aporta."""
    d = api.dueno
    d.execute("DELETE FROM abet.rubrica_nivel WHERE pi_id IN (SELECT pi_id FROM abet.pi WHERE codigo IN ('5.1', '5.2', '5.3'))")
    for nivel in (3, 1, 4, 2):
        d.execute("INSERT INTO abet.rubrica_nivel (pi_id, nivel, descriptor) SELECT p.pi_id, %s, %s FROM abet.pi p"
                  " JOIN abet.catalogo_version c USING (catalogo_version_id) WHERE c.codigo = 'AMB-2026' AND p.codigo = '5.1'",
                  (nivel, f"Descriptor inventado del nivel {nivel}"))
    industrial = d.execute("INSERT INTO abet.rubrica_nivel (pi_id, nivel, descriptor) SELECT p.pi_id, 2, 'Descriptor inventado de Industrial'"
                           " FROM abet.pi p JOIN abet.catalogo_version c USING (catalogo_version_id)"
                           " WHERE c.codigo = 'IND-2026' AND p.codigo = '5.2' RETURNING pi_id").fetchall()
    assert len(industrial) == 1, "Industrial tiene un PI 5.2, homónimo del de Ambiental"
    d.execute("UPDATE abet.plan_medicion pm SET descripcion_instrumento = CASE p.codigo WHEN '5.3' THEN NULL ELSE 'Instrumento inventado de ' || p.codigo END"
              " FROM abet.pi p, abet.asignatura a WHERE p.pi_id = pm.pi_id AND a.asignatura_id = pm.asignatura_id AND a.codigo = '450002'"
              " AND p.codigo IN ('5.1', '5.2', '5.3')")
    cuerpo = api.sesion(A.DOCENTE_410).get(_url(api.seccion("410"))).json()
    por_pi = {p["pi"]: p for p in cuerpo["pi"]}
    assert list(por_pi) == ["5.1", "5.2", "5.3"] and all(list(p) == CLAVES_PI for p in cuerpo["pi"])
    # El R-17 de la misma carga dice lo mismo: su bloque I sale de la misma consulta del plan de la carga.
    plan = {codigo: (descripcion, instrumento, texto) for codigo, descripcion, instrumento, texto in api.dueno.execute(
        "SELECT p.codigo, p.descripcion, i.nombre, pm.descripcion_instrumento FROM abet.plan_medicion pm"
        " JOIN abet.pi p ON p.pi_id = pm.pi_id JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id AND a.codigo = '450002'"
        " JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2'"
        " LEFT JOIN abet.instrumento i ON i.instrumento_id = pm.instrumento_id").fetchall()}
    for codigo, pi in por_pi.items():
        assert (pi["descripcion"], pi["instrumento"], pi["descripcion_instrumento"]) == plan[codigo]
    assert por_pi["5.1"]["descripcion_instrumento"] == "Instrumento inventado de 5.1"
    # La malla de Ambiental da a 450002 la competencia G4 del SO 5 en REFUERZO (la G8 es del SO 4), así que los tres PI del SO 5 dicen REFUERZO.
    assert [p["estadio"] for p in cuerpo["pi"]] == ["REFUERZO", "REFUERZO", "REFUERZO"]
    assert por_pi["5.3"]["descripcion_instrumento"] is None and por_pi["5.3"]["descripcion"]
    # El PI 5.1 trae sus 4 descriptores en orden de nivel; el 5.2 y el 5.3 traen la lista vacía, y el de Industrial no aparece.
    assert por_pi["5.1"]["descriptores"] == [{"nivel": nivel, "descriptor": f"Descriptor inventado del nivel {nivel}"} for nivel in (1, 2, 3, 4)]
    assert por_pi["5.2"]["descriptores"] == [] and por_pi["5.3"]["descriptores"] == []
    assert "Industrial" not in json.dumps(cuerpo) and not CODIGO_DE_8_CIFRAS.search(json.dumps(cuerpo["pi"]))


def test_la_ruta_32_trae_estadio_null_con_dos_competencias_del_mismo_so_en_estadios_distintos(api: Any) -> None:
    """La G8 pasa también al SO 5 y a INICIAL, mientras la G4 sigue en REFUERZO: el SO no tiene un estadío claro y «estadio» vale null."""
    d = api.dueno
    d.execute("INSERT INTO abet.competencia_so (competencia_id, so_id, catalogo_version_id)"
              " SELECT co.competencia_id, s.so_id, co.catalogo_version_id FROM abet.competencia co"
              " JOIN abet.catalogo_version cv ON cv.catalogo_version_id = co.catalogo_version_id AND cv.codigo = 'AMB-2026'"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero = 5 WHERE co.codigo = 'G8'")
    d.execute("UPDATE abet.asignatura_competencia ac SET estadio = 'INICIAL' FROM abet.competencia co, abet.asignatura a"
              " WHERE co.competencia_id = ac.competencia_id AND co.catalogo_version_id = ac.catalogo_version_id AND co.codigo = 'G8'"
              " AND a.asignatura_id = ac.asignatura_id AND a.codigo = '450002'")
    cuerpo = api.sesion(A.DOCENTE_410).get(_url(api.seccion("410"))).json()
    assert [(p["pi"], p["estadio"]) for p in cuerpo["pi"]] == [("5.1", None), ("5.2", None), ("5.3", None)]


def test_la_ruta_32_de_un_curso_sin_plantilla_propia_usa_la_general_de_una_sola_pieza(api: Any) -> None:
    propia = _prueba(api)
    api.dueno.execute("DELETE FROM abet.pieza_plantilla WHERE plantilla_id = %s", (propia,))
    api.dueno.execute("DELETE FROM abet.plantilla_trabajos WHERE plantilla_id = %s", (propia,))
    cuerpo = api.sesion(A.DOCENTE_410).get(_url(api.seccion("410"))).json()
    assert cuerpo["plantilla"]["plantilla_id"] == _general(api) and cuerpo["plantilla"]["version"] == 1
    # La rúbrica de medición la arma el sistema, así que la plantilla general no pide ninguna pieza «Rubrica» (AD-471).
    assert [(p["orden"], p["pieza"], p["obligatoria"]) for p in cuerpo["plantilla"]["piezas"]] == [(1, "Trabajo", True)]


def test_la_ruta_32_de_una_carga_anterior_a_la_regla_3_trae_null_donde_no_hay_calificado_y_no_a_quien_no_tiene_ninguno(api: Any) -> None:
    cuerpo = api.sesion(A.VARIAS_CORREO).get(_url(api.seccion("412"))).json()
    assert cuerpo["evaluados"] == [{"codigo": "99000005", "niveles": [2, 3, 4]}, {"codigo": "99000006", "niveles": [3, 4, None]}]
    assert 0 not in [nivel for fila in cuerpo["evaluados"] for nivel in fila["niveles"]]


def test_la_ruta_32_la_coordinacion_que_dicta_la_seccion_recibe_lo_mismo_que_el_profesor(api: Any) -> None:
    del_profesor = api.sesion(A.DOCENTE_410).get(_url(api.seccion("410")))
    de_la_coordinacion = api.sesion(C.COORDINACION_QUE_DICTA_027).get(_url(api.seccion("410")))
    assert de_la_coordinacion.status_code == 200 and de_la_coordinacion.json() == del_profesor.json()


def test_la_ruta_32_trae_las_claves_del_contrato(api: Any) -> None:
    cuerpo = api.sesion(A.DOCENTE_410).get(_url(api.seccion("410"))).json()
    ejemplo = _ejemplo_del_contrato("25.2")
    if ejemplo is None:
        pytest.skip("sin ABET_FRONT_RAIZ no se lee el contrato del Front")
    cuerpo["revision"] = ejemplo["revision"]
    assert _forma(cuerpo) == _forma(ejemplo)


def test_la_ruta_32_lee_en_una_transaccion_de_solo_lectura_y_no_escribe(api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    vistos: list[str] = []
    original = trabajos.evaluados

    def espiar(abierta: Any, *argumentos: Any, **opciones: Any) -> Any:
        vistos.append(abierta.execute("SHOW transaction_read_only").fetchone()[0])
        vistos.append(abierta.execute("SHOW transaction_isolation").fetchone()[0])
        return original(abierta, *argumentos, **opciones)

    monkeypatch.setattr(trabajos, "evaluados", espiar)
    antes = api.conteos()
    assert api.sesion(A.DOCENTE_410).get(_url(api.seccion("410"))).status_code == 200
    assert vistos == ["on", "repeatable read"] and api.conteos() == antes and _revisiones(api) == 0


def test_la_ruta_32_deja_una_linea_de_registro_sin_codigos(api: Any, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    cliente = api.sesion(A.DOCENTE_410)
    caplog.clear()
    assert cliente.get(_url(api.seccion("410"))).status_code == 200
    lineas = [r.getMessage() for r in caplog.records if "evento=lectura_evaluados" in r.getMessage()]
    usuario = api.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", A.DOCENTE_410)
    assert lineas == [f"evento=lectura_evaluados usuario_id={usuario} seccion_id={api.seccion('410')} "
                      f"carga_id={_carga_publicada(api, api.seccion('410'))} evaluados=11"]
    assert not any(CODIGO_DE_8_CIFRAS.search(r.getMessage()) for r in caplog.records)


def test_la_ruta_32_trae_la_ultima_revision_de_la_carga_y_no_la_de_una_carga_anterior(api: Any) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    seccion_id = api.seccion("410")
    assert cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id)).status_code == 201
    segunda = cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, ligados=9, trabajos=2,
                                                                         piezas=[{"orden": 1, "cuenta": 9}, {"orden": 2, "cuenta": 0}]))
    assert segunda.status_code == 201
    revision = cliente.get(_url(seccion_id)).json()["revision"]
    assert revision == segunda.json() and revision["ligados"] == 9 and revision["completa"] is False
    # Una carga nueva reemplaza a la anterior: la revisión de la anterior ya no vale para el export de hoy (AD-458).
    C.publicar(api.dueno, asignatura="450002", numero="410", pis=C.PIS_027, nombre_archivo="trabajos_027_410_nueva.xlsx",
               filas=[C.Fila(2, "99000001", (3, 3, 3))], reemplaza=_carga_publicada(api, seccion_id))
    assert cliente.get(_url(seccion_id)).json()["revision"] is None


# --- Ruta 33 ---

def test_la_ruta_33_sin_sesion_responde_401(api: Any) -> None:
    respuesta = api.cliente().post(f"{_url(api.seccion('410'))}/revision", json={})
    assert respuesta.status_code == 401


@pytest.mark.parametrize("correo", [A.COORDINACION, A.DOCENTE_411])
def test_la_ruta_33_da_403_antes_de_leer_el_cuerpo(api: Any, correo: str) -> None:
    cliente = api.sesion(correo)
    seccion_id = api.seccion("410")
    for opciones in ({"json": _cuerpo(api, seccion_id)}, {"content": b"no es json"}):
        respuesta = cliente.post(f"{_url(seccion_id)}/revision", **opciones)
        assert (respuesta.status_code, respuesta.json()) == (403, SIN_ALCANCE)
    assert _revisiones(api) == 0


def test_la_ruta_33_guarda_la_revision_y_responde_201_con_las_cuentas(api: Any) -> None:
    seccion_id = api.seccion("410")
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id))
    assert respuesta.status_code == 201 and respuesta.headers["cache-control"] == "no-store"
    cuerpo = respuesta.json()
    assert list(cuerpo) == CLAVES_REVISION
    assert (cuerpo["carga_id"], cuerpo["plantilla_id"], cuerpo["evaluados"], cuerpo["ligados"], cuerpo["trabajos"], cuerpo["completa"]) == (
        _carga_publicada(api, seccion_id), _prueba(api), 11, 11, 3, True)
    assert cuerpo["piezas"] == [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 4}]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}-05:00", cuerpo["guardada_en"])
    fila = api.dueno.execute("SELECT evaluados, ligados, trabajos, completa, guardada_por FROM abet.revision_trabajos").fetchall()
    assert fila == [(11, 11, 3, True, api.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", A.DOCENTE_410))]
    assert api.dueno.execute("SELECT orden, cuenta FROM abet.revision_trabajos_pieza ORDER BY orden").fetchall() == [(1, 11), (2, 4)]


def test_la_ruta_33_la_coordinacion_que_dicta_la_seccion_tambien_guarda(api: Any) -> None:
    seccion_id = api.seccion("410")
    assert api.sesion(C.COORDINACION_QUE_DICTA_027).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id)).status_code == 201


@pytest.mark.parametrize(("cambios", "completa"), [
    ({}, True),
    ({"piezas": [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 0}]}, True),
    ({"piezas": [{"orden": 1, "cuenta": 10}, {"orden": 2, "cuenta": 4}]}, False),
    ({"ligados": 10, "piezas": [{"orden": 1, "cuenta": 10}, {"orden": 2, "cuenta": 4}]}, False),
    ({"ligados": 0, "trabajos": 0, "piezas": [{"orden": 1, "cuenta": 0}, {"orden": 2, "cuenta": 0}]}, False),
])
def test_la_ruta_33_completa_es_verdadera_solo_si_cada_pieza_obligatoria_cubre_a_todos_los_evaluados(
    api: Any, cambios: dict[str, Any], completa: bool,
) -> None:
    seccion_id = api.seccion("410")
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, **cambios))
    assert respuesta.status_code == 201 and respuesta.json()["completa"] is completa
    assert api.uno("SELECT completa FROM abet.revision_trabajos") is completa


PIEZAS = [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 4}]


@pytest.mark.parametrize("cambios", [
    {"extra": 1},
    {"carga_id": None}, {"plantilla_id": "1"}, {"ligados": True}, {"ligados": 11.0}, {"ligados": "11"}, {"ligados": -1},
    {"ligados": 5001, "trabajos": 3}, {"trabajos": 12}, {"trabajos": 0}, {"ligados": 0, "trabajos": 1},
    {"piezas": "no"}, {"piezas": [{"orden": 1, "cuenta": 11}, {"orden": 1, "cuenta": 4}]},
    {"piezas": [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 12}]},
    {"piezas": [{"orden": 1, "cuenta": 5001}, {"orden": 2, "cuenta": 4}]},
    {"piezas": [{"orden": 1, "cuenta": -1}, {"orden": 2, "cuenta": 4}]},
    {"piezas": [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 4, "codigo": "99000001"}]},
    {"piezas": [{"orden": 1, "cuenta": 11}, {"orden": 2}]},
    {"piezas": [{"orden": 0, "cuenta": 11}, {"orden": 2, "cuenta": 4}]},
    {"piezas": [{"orden": True, "cuenta": 11}, {"orden": 2, "cuenta": 4}]},
])
def test_la_ruta_33_rechaza_con_422_un_cuerpo_que_no_es_el_cerrado_de_la_spec(api: Any, cambios: dict[str, Any]) -> None:
    seccion_id = api.seccion("410")
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, **cambios))
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA)
    assert _revisiones(api) == 0


@pytest.mark.parametrize("quitar", ["carga_id", "plantilla_id", "ligados", "trabajos", "piezas"])
def test_la_ruta_33_rechaza_con_422_un_cuerpo_al_que_le_falta_una_clave(api: Any, quitar: str) -> None:
    seccion_id = api.seccion("410")
    cuerpo = _cuerpo(api, seccion_id)
    del cuerpo[quitar]
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=cuerpo)
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA) and _revisiones(api) == 0


@pytest.mark.parametrize("contenido", [b"no es json", b"[]", b"null", b"\xff\xfe"])
def test_la_ruta_33_rechaza_con_422_un_cuerpo_que_no_es_un_objeto_json(api: Any, contenido: bytes) -> None:
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(api.seccion('410'))}/revision", content=contenido)
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA) and _revisiones(api) == 0


@pytest.mark.parametrize("cambios", [
    {"ligados": 12, "trabajos": 3},
    {"piezas": [{"orden": 1, "cuenta": 11}]},
    {"piezas": [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 4}, {"orden": 3, "cuenta": 1}]},
    {"piezas": [{"orden": 1, "cuenta": 11}, {"orden": 3, "cuenta": 4}]},
])
def test_la_ruta_33_rechaza_con_422_lo_que_el_servidor_no_puede_cuadrar_con_sus_evaluados_y_su_plantilla(api: Any, cambios: dict[str, Any]) -> None:
    seccion_id = api.seccion("410")
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, **cambios))
    assert (respuesta.status_code, respuesta.json()) == (422, FORMA) and _revisiones(api) == 0


def test_la_ruta_33_cuenta_los_evaluados_en_el_servidor_y_no_los_recibe(api: Any) -> None:
    """Con 11 evaluados, 11 ligados caben y 12 no; la 412 tiene 2 evaluados y 3 ligados no caben, aunque el cuerpo es el mismo."""
    seccion_id = api.seccion("412")
    cliente = api.sesion(A.VARIAS_CORREO)
    pedido = {"carga_id": _carga_publicada(api, seccion_id), "plantilla_id": _prueba(api), "ligados": 3, "trabajos": 1,
              "piezas": [{"orden": 1, "cuenta": 3}, {"orden": 2, "cuenta": 0}]}
    assert cliente.post(f"{_url(seccion_id)}/revision", json=pedido).status_code == 422
    pedido.update(ligados=2, piezas=[{"orden": 1, "cuenta": 2}, {"orden": 2, "cuenta": 0}])
    respuesta = cliente.post(f"{_url(seccion_id)}/revision", json=pedido)
    assert respuesta.status_code == 201 and (respuesta.json()["evaluados"], respuesta.json()["completa"]) == (2, True)


def test_la_ruta_33_con_una_carga_que_ya_no_es_la_publicada_responde_409_con_la_nueva(api: Any) -> None:
    seccion_id = api.seccion("410")
    vieja = _carga_publicada(api, seccion_id)
    nueva = C.publicar(api.dueno, asignatura="450002", numero="410", pis=C.PIS_027, nombre_archivo="trabajos_027_410_nueva.xlsx",
                       filas=[C.Fila(2, "99000001", (3, 3, 3))], reemplaza=vieja)
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, carga_id=vieja))
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "El export de la sección cambió. Vuelva a abrir la pantalla.",
                                "codigo": "CARGA_REEMPLAZADA", "reemplazada_por": nueva}
    assert _revisiones(api) == 0


def test_la_ruta_33_con_la_carga_de_otra_seccion_da_el_mismo_409_sin_revelar_nada(api: Any) -> None:
    seccion_id = api.seccion("410")
    ajena = _carga_publicada(api, api.seccion("412"))
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, carga_id=ajena))
    assert respuesta.status_code == 409 and respuesta.json()["codigo"] == "CARGA_REEMPLAZADA"
    assert respuesta.json()["reemplazada_por"] == _carga_publicada(api, seccion_id) and _revisiones(api) == 0


def test_la_ruta_33_en_una_seccion_sin_carga_publicada_da_409_con_reemplazada_por_null(api: Any) -> None:
    respuesta = api.sesion(A.DOCENTE_411).post(f"{_url(api.seccion('411'))}/revision", json={
        "carga_id": 1, "plantilla_id": _prueba(api), "ligados": 0, "trabajos": 0, "piezas": [{"orden": 1, "cuenta": 0}, {"orden": 2, "cuenta": 0}]})
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "El export de la sección cambió. Vuelva a abrir la pantalla.",
                                "codigo": "CARGA_REEMPLAZADA", "reemplazada_por": None}


def test_la_ruta_33_el_422_de_la_forma_va_antes_que_el_409_de_la_carga(api: Any) -> None:
    seccion_id = api.seccion("410")
    respuesta = api.sesion(A.DOCENTE_410).post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, carga_id=1, extra=1))
    assert respuesta.status_code == 422


def test_la_ruta_33_con_una_plantilla_que_ya_no_es_la_vigente_responde_409_y_con_la_nueva_guarda(api: Any) -> None:
    seccion_id = api.seccion("410")
    vieja = _prueba(api)
    nueva = int(api.uno(
        "INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)"
        " SELECT a.asignatura_id, p.periodo_id, 2 FROM abet.asignatura a, abet.periodo p"
        " WHERE a.codigo = '450002' AND p.codigo = '2026-2' RETURNING plantilla_id"))
    api.dueno.execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                      " VALUES (%s, 1, 'Informe', 'Informe', ARRAY['pdf'], true, 'GRUPO')", (nueva,))
    cliente = api.sesion(A.DOCENTE_410)
    rechazada = cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, plantilla_id=vieja))
    assert rechazada.status_code == 409
    assert rechazada.json() == {"detail": "La plantilla del curso cambió. Vuelva a abrir la pantalla.", "codigo": "PLANTILLA_CAMBIADA"}
    assert _revisiones(api) == 0
    nueva_pedido = _cuerpo(api, seccion_id, plantilla_id=nueva, piezas=[{"orden": 1, "cuenta": 11}], trabajos=2)
    guardada = cliente.post(f"{_url(seccion_id)}/revision", json=nueva_pedido)
    assert guardada.status_code == 201 and guardada.json()["plantilla_id"] == nueva
    assert cliente.get(_url(seccion_id)).json()["plantilla"]["plantilla_id"] == nueva


def test_la_ruta_33_en_una_carga_sin_evaluados_responde_409_sin_evaluados(api: Any) -> None:
    carga_id = C.publicar(api.dueno, asignatura="450002", numero="411", pis=C.PIS_027, nombre_archivo="trabajos_027_411_vacia.xlsx",
                          filas=[C.Fila(2, "99000021", (None, None, None))], subida_por=A.DOCENTE_411)
    seccion_id = api.seccion("411")
    cliente = api.sesion(A.DOCENTE_411)
    respuesta = cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, carga_id=carga_id, ligados=0, trabajos=0,
                                                                            piezas=[{"orden": 1, "cuenta": 0}, {"orden": 2, "cuenta": 0}]))
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "La sección no tiene alumnos evaluados.", "codigo": "SIN_EVALUADOS"}
    assert _revisiones(api) == 0
    assert cliente.get(_url(seccion_id)).json()["evaluados"] == []


def test_la_ruta_33_deja_una_linea_de_registro_sin_codigos_y_ni_el_error_repite_el_cuerpo(api: Any, caplog: pytest.LogCaptureFixture) -> None:
    seccion_id = api.seccion("410")
    cliente = api.sesion(A.DOCENTE_410)
    caplog.set_level(logging.DEBUG)
    caplog.clear()
    respuesta = cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id))
    assert respuesta.status_code == 201
    usuario = api.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", A.DOCENTE_410)
    lineas = [r.getMessage() for r in caplog.records if "evento=revision_trabajos" in r.getMessage()]
    assert lineas == [f"evento=revision_trabajos usuario_id={usuario} seccion_id={seccion_id} carga_id={respuesta.json()['carga_id']} "
                      f"revision_id={respuesta.json()['revision_id']} evaluados=11 ligados=11 trabajos=3 completa=true"]
    assert not any(CODIGO_DE_8_CIFRAS.search(r.getMessage()) for r in caplog.records)
    rechazada = cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, extra="99000001"))
    assert "99000001" not in rechazada.text


def test_la_ruta_33_trae_las_claves_del_contrato(api: Any) -> None:
    seccion_id = api.seccion("410")
    cliente = api.sesion(A.DOCENTE_410)
    respuesta = cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id))
    peticion, ejemplo = _ejemplo_del_contrato("25.3", 0), _ejemplo_del_contrato("25.3", 1)
    if ejemplo is None:
        pytest.skip("sin ABET_FRONT_RAIZ no se lee el contrato del Front")
    assert _forma(respuesta.json()) == _forma(ejemplo) and _forma(_cuerpo(api, seccion_id)) == _forma(peticion)


def test_la_ruta_33_bloquea_la_carga_y_un_reemplazo_que_confirma_despues_la_deja_en_409(api: Any) -> None:
    """Mientras otra transacción reemplaza la carga sin confirmar, la ruta espera el bloqueo y, al confirmar, responde 409 (AD-460).

    Sin el SELECT … FOR SHARE la ruta no espera, inserta la revisión atada a la carga que se reemplaza y responde 201.
    """
    seccion_id = api.seccion("410")
    vieja = _carga_publicada(api, seccion_id)
    cliente = api.sesion(A.DOCENTE_410)
    pedido = _cuerpo(api, seccion_id)
    resultado: dict[str, Any] = {}
    with psycopg.connect(api.base.conexion) as otra:
        nueva = C.publicar(otra, asignatura="450002", numero="410", pis=C.PIS_027, nombre_archivo="trabajos_027_410_carrera.xlsx",
                           filas=[C.Fila(2, "99000001", (3, 3, 3))], reemplaza=vieja)
        hilo = threading.Thread(target=lambda: resultado.update(respuesta=cliente.post(f"{_url(seccion_id)}/revision", json=pedido)))
        hilo.start()
        esperando = False
        limite = time.monotonic() + 15
        while time.monotonic() < limite and hilo.is_alive() and not esperando:
            esperando = int(api.uno("SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()"
                                    " AND wait_event_type = 'Lock'")) > 0
            time.sleep(0.05)
        otra.commit()
        hilo.join(30)
    assert esperando, f"la ruta no esperó el bloqueo de la carga: {resultado.get('respuesta') and resultado['respuesta'].text}"
    respuesta = resultado["respuesta"]
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "CARGA_REEMPLAZADA" and respuesta.json()["reemplazada_por"] == nueva
    assert _revisiones(api) == 0


# --- Ruta 17, el campo trabajos (T870, AD-465) ---

def _trabajos_del_avance(api: Any) -> dict[str, Any]:
    respuesta = api.sesion(A.COORDINACION).get("/api/avance", params={"periodo": A.PERIODO})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert not CODIGO_DE_8_CIFRAS.search(respuesta.text)
    return {f"{s['asignatura']['codigo']}-{s['numero']}": s["trabajos"] for s in cuerpo["secciones"]}


def test_la_ruta_17_cada_seccion_trae_trabajos_y_vale_null_sin_carga_publicada(api: Any) -> None:
    cuerpo = api.sesion(A.COORDINACION).get("/api/avance", params={"periodo": A.PERIODO}).json()
    assert all(list(s)[-1] == "trabajos" for s in cuerpo["secciones"])
    estados = _trabajos_del_avance(api)
    assert estados["450002-410"] == {"estado": "SIN_REVISAR", "evaluados": 11, "ligados": None}
    assert estados["450002-412"] == {"estado": "SIN_REVISAR", "evaluados": 2, "ligados": None}
    assert estados["450002-411"] is None


def test_la_ruta_17_el_estado_sigue_a_la_revision_a_la_plantilla_y_al_reemplazo_de_la_carga(api: Any) -> None:
    seccion_id = api.seccion("410")
    cliente = api.sesion(A.DOCENTE_410)
    cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id))
    assert _trabajos_del_avance(api)["450002-410"] == {"estado": "COMPLETO", "evaluados": 11, "ligados": 11}
    cliente.post(f"{_url(seccion_id)}/revision", json=_cuerpo(api, seccion_id, ligados=7, trabajos=2,
                                                               piezas=[{"orden": 1, "cuenta": 7}, {"orden": 2, "cuenta": 0}]))
    assert _trabajos_del_avance(api)["450002-410"] == {"estado": "INCOMPLETO", "evaluados": 11, "ligados": 7}
    C.publicar(api.dueno, asignatura="450002", numero="410", pis=C.PIS_027, nombre_archivo="trabajos_027_410_otra.xlsx",
               filas=[C.Fila(2, "99000001", (3, 3, 3)), C.Fila(3, "99000002", (2, 2, 2))], reemplaza=_carga_publicada(api, seccion_id))
    assert _trabajos_del_avance(api)["450002-410"] == {"estado": "REVISAR_DE_NUEVO", "evaluados": 2, "ligados": None}


def test_la_ruta_17_trabajos_sale_de_las_mismas_cuentas_que_la_ruta_32(api: Any) -> None:
    for numero, correo in (("410", A.DOCENTE_410), ("412", A.VARIAS_CORREO)):
        evaluados = len(api.sesion(correo).get(_url(api.seccion(numero))).json()["evaluados"])
        assert _trabajos_del_avance(api)[f"450002-{numero}"]["evaluados"] == evaluados
