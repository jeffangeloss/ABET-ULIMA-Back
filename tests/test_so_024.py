"""Pruebas de la spec 024 fuera de los .feature: el patrón SO y sos_del_curso() (T520, FR-225 y FR-227).

El arnés es el de la 022 con los PI 4.1, 4.2, 5.1 y 5.2 en 999001. mundo_022() siembra por omisión solo los SO 1 a 4 en
abet.asignatura_so y plan() une con esa tabla, así que el arnés de la 024 pide también el SO 5 (AD-402), y una prueba falla si el
plan de 999001 no trae los cuatro PI.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from abet_carga import avance
from app.configuracion import SO


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")
api = A.api
base = A.base
plantilla = A.plantilla
PIS_024 = ("4.1", "4.2", "5.1", "5.2")
SOS_024 = (1, 2, 3, 4, 5)


@pytest.mark.parametrize("valor", [str(n) for n in range(1, 21)])
def test_fr_225_el_patron_so_acepta_de_1_a_20(valor: str) -> None:
    assert SO.fullmatch(valor)


@pytest.mark.parametrize("valor", ["", "0", "21", "04", "4.5", "abc", " 4", "4 ", "-1", "100", "٤", "4\n"])
def test_fr_225_el_patron_so_rechaza_lo_que_no_es_un_entero_de_1_a_20(valor: str) -> None:
    assert SO.fullmatch(valor) is None


def _ids(api: Any, asignatura: str) -> tuple[int, int]:
    periodo = api.uno("SELECT periodo_id FROM abet.periodo WHERE codigo = '2026-2'")
    return int(periodo), int(api.uno("SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s", asignatura))


def test_ad_402_el_plan_de_999001_trae_los_cuatro_pi_con_el_so_5_sembrado(api: Any) -> None:
    C.mundo_022(api.dueno, pis=PIS_024, sos=SOS_024)
    pis = [f[0] for f in api.dueno.execute(
        "SELECT p.codigo FROM abet.plan_medicion pm JOIN abet.pi p ON p.pi_id = pm.pi_id"
        " JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id WHERE a.codigo = '999001' ORDER BY p.codigo")]
    assert pis == ["4.1", "4.2", "5.1", "5.2"]


def test_ad_402_sin_el_so_5_el_arnes_se_niega_a_perder_los_pi_en_silencio(api: Any) -> None:
    with pytest.raises(AssertionError, match="no admite el plan"):
        C.mundo_022(api.dueno, pis=PIS_024)


def test_fr_227_sos_del_curso_da_los_so_del_plan_en_orden_ascendente(api: Any) -> None:
    C.mundo_022(api.dueno, pis=("5.2", "4.1", "5.1", "4.2"), sos=SOS_024)
    assert avance.sos_del_curso(api.dueno, *_ids(api, "999001")) == [4, 5]
    assert avance.sos_del_curso(api.dueno, *_ids(api, "450010")) == [2, 5]
    assert avance.sos_del_curso(api.dueno, *_ids(api, "450002")) == [5]


def test_fr_227_una_asignatura_sin_plan_da_la_lista_vacia(api: Any) -> None:
    assert avance.sos_del_curso(api.dueno, *_ids(api, "450020")) == []


def test_fr_227_la_union_es_entre_carreras(api: Any) -> None:
    C.mundo_022(api.dueno, pis=PIS_024, sos=SOS_024)
    asignatura = int(api.uno("SELECT asignatura_id FROM abet.asignatura WHERE codigo = '999001'"))
    api.dueno.execute(
        "INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
        " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
        " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026'")
    api.dueno.execute(
        "INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
        " SELECT cv.catalogo_version_id, %s, 5 FROM abet.catalogo_version cv WHERE cv.codigo = 'IND-2026'", (asignatura,))
    api.dueno.execute(
        "INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
        " SELECT cv.catalogo_version_id, %s, s.so_id FROM abet.catalogo_version cv"
        " JOIN abet.so s USING (catalogo_version_id) WHERE cv.codigo = 'IND-2026' AND s.numero IN (1, 2)", (asignatura,))
    api.dueno.execute(
        "INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
        " SELECT pe.periodo_id, %s, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
        " FROM abet.periodo pe, abet.catalogo_version cv JOIN abet.pi p USING (catalogo_version_id)"
        " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' AND p.codigo IN ('1.1', '2.1')", (asignatura,))
    assert avance.sos_del_curso(api.dueno, *_ids(api, "999001")) == [1, 2, 4, 5]


def test_fr_227_por_codigo_da_lo_mismo_que_por_identificador(api: Any) -> None:
    C.mundo_022(api.dueno, pis=PIS_024, sos=SOS_024)
    por_codigo = avance.sos_por_asignatura(api.dueno, "2026-2", ["999001", "450010", "450020", "000000"])
    assert por_codigo == {"999001": [4, 5], "450010": [2, 5], "450020": [], "000000": []}
