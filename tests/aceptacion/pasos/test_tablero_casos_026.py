"""Casos de la ruta 28 GET /api/tablero de la spec 026 que los escenarios de los .feature no cubren (T782 a T785).

Corren contra la API real y la base desechable de la spec 011, con el mundo de tests/cargas_de_prueba.mundo_026(). Cada prueba dice lo
que debe pasar y lo que no debe pasar (AGENTS.md, regla 8). Todo es inventado, con cuentas de example.invalid.
"""

from __future__ import annotations

import ast
import logging
import sys
from pathlib import Path

import pytest

from app import permisos
from app.rutas import tablero

from .escenarios_011 import api_011, base, plantilla_011  # noqa: F401  (fixtures)

pytestmark = pytest.mark.base
C = sys.modules["cargas_de_prueba"]
RUTA = "/api/tablero"
RAIZ = Path(__file__).resolve().parents[3]
UNO, DOS = "profesor.701@example.invalid", "profesor.702@example.invalid"
CURSOS = "coordinacion.cursos@example.invalid"


@pytest.fixture
def mundo(api_011):  # noqa: F811
    api_011.mundo = C.mundo_026(api_011.dueno)
    C.coordinar_en_026(api_011.dueno, CURSOS, "999101", "999103")
    return api_011


def pedir(api, correo, **parametros):
    return api.sesion(correo).get(RUTA, params=parametros)


def test_el_profesor_que_comparte_la_702_la_ve_sin_el_nombre_del_otro_y_sin_las_demas(mundo) -> None:
    respuesta = pedir(mundo, DOS)
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert [(s["periodo"], s["numero"], s["profesores"]) for s in datos["secciones"]] == [("2026-1", "702", [])]
    assert {f["seccion"] for f in datos["filas"]} == {0} and len(datos["filas"]) == 2
    assert "Profesor Inventado" not in respuesta.text


def test_la_carrera_pedida_por_el_profesor_solo_filtra_la_carrera_de_sus_cargas(mundo) -> None:
    sin_filtro = pedir(mundo, UNO).json()
    assert pedir(mundo, UNO, carrera="AMB").json() == sin_filtro
    de_otra = pedir(mundo, UNO, carrera="IND")
    assert de_otra.status_code == 200
    datos = de_otra.json()
    assert datos["secciones"] == [] and datos["filas"] == [] and datos["indicadores"] == []
    # lo que no debe pasar: no revela si la carrera existe, y le deja las carreras de sus cargas
    assert [c["codigo"] for c in datos["carreras"]] == ["AMB"] and datos["carrera"] == {"codigo": None, "nombre": None}
    assert pedir(mundo, UNO, carrera="ZZ").json() == datos


def test_la_carrera_mal_formada_responde_422_al_profesor_activo(mundo) -> None:
    respuesta = pedir(mundo, UNO, carrera="amb")
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": tablero._CARRERA_MAL_FORMADA})


@pytest.mark.parametrize("ruta", ["/api/avance", "/api/resumen-curso", "/api/resumen-curso/cursos",
                                  "/api/resumen-curso/r17.zip", "/api/resumen-curso/r18.xlsx", "/api/r18"])
def test_las_rutas_de_la_coordinacion_siguen_en_403_para_el_profesor(mundo, ruta) -> None:
    respuesta = mundo.sesion(UNO).get(ruta)
    assert (respuesta.status_code, respuesta.json()) == (403, {"detail": permisos.SOLO_COORDINACION})
    # lo que no debe pasar: la coordinación sigue sin ese 403 en la misma ruta
    assert mundo.sesion(CURSOS).get(ruta).status_code != 403


@pytest.mark.parametrize("metodo, ruta", [("PUT", "/api/r18/borrador"), ("POST", "/api/r18/declaracion")])
def test_las_rutas_30_y_31_siguen_en_403_para_el_profesor(mundo, metodo, ruta) -> None:
    respuesta = mundo.sesion(UNO).request(metodo, ruta, json={})
    assert respuesta.status_code in (403, 422) and respuesta.status_code != 200


def test_puede_ver_tablero_solo_se_usa_en_la_ruta_28() -> None:
    usos = [str(p.relative_to(RAIZ)) for p in (RAIZ / "app").rglob("*.py") if "puede_ver_tablero" in p.read_text(encoding="utf-8")
            and p.name not in ("permisos.py",)]
    assert usos == [str(Path("app") / "rutas" / "tablero.py")]
    arbol = ast.parse((RAIZ / "app" / "rutas" / "tablero.py").read_text(encoding="utf-8"))
    llamadas = [n for n in ast.walk(arbol) if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "puede_ver_tablero"]
    assert len(llamadas) == 1 and llamadas[0].lineno > 50


def test_la_linea_del_registro_del_profesor_no_lleva_nombres_ni_correos(mundo, caplog) -> None:
    assert logging.getLogger("abet.api").getEffectiveLevel() == logging.WARNING
    assert pedir(mundo, UNO).status_code == 200
    lineas = [r.getMessage() for r in caplog.records if r.name == "abet.api" and "evento=consulta_tablero" in r.getMessage()]
    usuario = mundo.mundo["usuario"][UNO]
    assert lineas == [f"evento=consulta_tablero usuario_id={usuario} carrera=- filas=5"]
    assert "@" not in lineas[0] and "Profesor" not in lineas[0]


def test_la_respuesta_del_profesor_no_lee_los_nombres_de_nadie(mundo, monkeypatch) -> None:
    # AD-437. Para el PROFESOR los nombres ni se leen: vaciarlos después dejaría el dato viajando por la ruta.
    def no_leer(*args, **kwargs):
        pytest.fail("El profesor no debe provocar la lectura de los nombres de los profesores")

    monkeypatch.setattr(tablero.evolucion, "profesores_por_seccion", no_leer)
    assert pedir(mundo, UNO).status_code == 200


def test_los_indicadores_salen_en_orden_estable_y_las_filas_los_nombran_igual_en_dos_pedidos(mundo) -> None:
    primero, segundo = pedir(mundo, CURSOS).json(), pedir(mundo, CURSOS).json()
    assert primero == segundo
    claves = [(i["carrera"], i["so"], tuple(int(n) for n in i["pi"].split("."))) for i in primero["indicadores"]]
    assert claves == sorted(claves) and len(claves) == len(set(claves)) == 3
    # el profesor ve solo los de sus filas, con su propia posición
    del_profesor = pedir(mundo, UNO).json()
    assert [(i["carrera"], i["pi"]) for i in del_profesor["indicadores"]] == [("AMB", "4.1"), ("AMB", "4.2")]
    assert {f["indicador"] for f in del_profesor["filas"]} == {0, 1}


def test_un_pi_sin_descripcion_viaja_con_null_y_conserva_su_entrada(mundo) -> None:
    # abet.pi.descripcion es NOT NULL en la base real. El contrato admite null, y la prueba lo fuerza en la base desechable.
    mundo.dueno.execute("ALTER TABLE abet.pi ALTER COLUMN descripcion DROP NOT NULL")
    mundo.dueno.execute("UPDATE abet.pi SET descripcion = NULL WHERE codigo = '4.2'"
                        " AND catalogo_version_id = (SELECT catalogo_version_id FROM abet.catalogo_version WHERE codigo = 'AMB-2026')")
    datos = pedir(mundo, CURSOS).json()
    por_pi = {(i["carrera"], i["pi"]): i for i in datos["indicadores"]}
    assert por_pi[("AMB", "4.2")]["pi_descripcion"] is None and por_pi[("AMB", "4.2")]["so_descripcion"]
    assert por_pi[("AMB", "4.1")]["pi_descripcion"] and por_pi[("IND", "4.1")]["pi_descripcion"]
    assert len(datos["indicadores"]) == 3


def test_la_respuesta_que_pasa_del_tope_no_deja_la_linea_de_consulta_y_la_justa_si(mundo, caplog, monkeypatch) -> None:
    caplog.set_level(logging.DEBUG, logger="abet.api")
    tamano = len(pedir(mundo, CURSOS).content)
    caplog.clear()
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", tamano - 1)
    assert pedir(mundo, CURSOS).status_code == 413
    assert not [r for r in caplog.records if "consulta_tablero" in r.getMessage()]
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", tamano)
    assert pedir(mundo, CURSOS).status_code == 200
    assert len([r for r in caplog.records if "consulta_tablero" in r.getMessage()]) == 1


def test_el_tope_es_de_4_000_000_bytes_del_cuerpo_y_no_de_filas() -> None:
    assert tablero.TOPE_DE_BYTES == 4_000_000
    assert not hasattr(tablero, "TOPE_DE_FILAS")


def test_el_cuerpo_se_mide_en_bytes_y_no_en_caracteres(mundo, monkeypatch) -> None:
    # Las descripciones y los nombres llevan tildes, que en UTF-8 pesan dos bytes. Un tope por caracteres dejaría pasar de más.
    respuesta = pedir(mundo, CURSOS)
    caracteres, tamano = len(respuesta.text), len(respuesta.content)
    assert tamano > caracteres
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", caracteres)
    assert pedir(mundo, CURSOS).status_code == 413
