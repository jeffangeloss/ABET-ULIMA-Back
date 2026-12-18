"""El paso de los vectores de redondeo de la ruta 28 (spec 026, T786, FR-312 y AD-442), sin el archivo del Front.

Los vectores de esta prueba son los cinco de la tabla de 17.5 del contrato más uno sin meta, con el esperado escrito a mano. Prueban
que el Back corre `faltan_para_la_meta` contra alumnos_para_la_meta(), que no suma los faltantes de cada sección, que no exige las claves
`promedio` ni `porcentaje_de_secciones`, que las corre si el archivo las trae y que un esperado errado falla.
"""

from __future__ import annotations

import pytest

from .escenarios_011 import api_011, base, plantilla_011  # noqa: F401  (fixtures)
from .test_tablero_de_la_coordinacion_feature import (
    CLAVES_EXIGIDAS, CLAVES_OPCIONALES, calcular_vectores, comparar_vectores, faltan_del_back,
)

pytestmark = pytest.mark.base

FALTAN = [
    {"logrados": 18, "calificados": 25, "meta": "80.0", "esperado": 2},
    {"logrados": 15, "calificados": 20, "meta": "80.0", "esperado": 1},
    {"logrados": 1599, "calificados": 2000, "meta": "80.0", "esperado": 0},
    {"logrados": 12, "calificados": 16, "meta": "81.3", "esperado": 1},
    {"logrados": 0, "calificados": 0, "meta": "80.0", "esperado": None},
    {"logrados": 4, "calificados": 5, "meta": None, "esperado": None},
]
SIN_LAS_VIEJAS = {"porcentaje": [{"logrados": 18, "calificados": 25, "esperado": "72.0"}],
                  "en_meta": [{"porcentaje": "80.0", "meta": "80.0", "esperado": True}],
                  "faltan_para_la_meta": FALTAN}


def test_el_archivo_sin_promedio_ni_porcentaje_de_secciones_se_corre_y_coincide(api_011) -> None:
    assert CLAVES_EXIGIDAS == {"porcentaje", "en_meta", "faltan_para_la_meta"}
    assert not CLAVES_EXIGIDAS & set(CLAVES_OPCIONALES) and set(CLAVES_OPCIONALES) == {"promedio", "porcentaje_de_secciones"}
    calculado = calcular_vectores(api_011.dueno, SIN_LAS_VIEJAS)
    assert set(calculado) == {"porcentaje", "en_meta", "faltan_para_la_meta"}
    comparar_vectores(SIN_LAS_VIEJAS, calculado, ("promedio", "porcentaje", "porcentaje_de_secciones", "en_meta", "faltan_para_la_meta"))
    assert calculado["faltan_para_la_meta"] == [2, 1, 0, 1, None, None]


def test_las_claves_viejas_se_siguen_corriendo_si_el_archivo_las_trae(api_011) -> None:
    con_ellas = {**SIN_LAS_VIEJAS,
                 "promedio": [{"estudiantes_por_nivel": [0, 0, 3, 2], "esperado": "3.40"}],
                 "porcentaje_de_secciones": [{"aprobadas": 1, "con_veredicto": 3, "esperado": "33.33"}]}
    calculado = calcular_vectores(api_011.dueno, con_ellas)
    assert calculado["promedio"] == ["3.40"] and calculado["porcentaje_de_secciones"] == ["33.33"]
    comparar_vectores(con_ellas, calculado, ("promedio", "porcentaje_de_secciones"))
    # lo que no debe pasar: un esperado errado de una clave vieja también falla
    con_ellas["promedio"][0]["esperado"] = "3.41"
    with pytest.raises(AssertionError, match="promedio"):
        comparar_vectores(con_ellas, calculado, ("promedio",))


@pytest.mark.parametrize("vector, errado", [
    (FALTAN[1], 2),   # la suma de los faltantes de dos secciones de 6 de 10 y 9 de 10 daría 2
    (FALTAN[2], 1),   # un techo ingenuo de 0,8 por 2000 menos 1599 daría 1, y 79,95 % se redondea a 80,0 % y llega
    (FALTAN[0], 3),
    (FALTAN[4], 0),   # sin calificados no hay faltantes, y 0 no es null
])
def test_un_esperado_errado_del_archivo_falla(api_011, vector, errado) -> None:
    vectores = {"faltan_para_la_meta": [{**vector, "esperado": errado}]}
    calculado = {"faltan_para_la_meta": [faltan_del_back(vector)]}
    with pytest.raises(AssertionError, match="faltan_para_la_meta"):
        comparar_vectores(vectores, calculado, ("faltan_para_la_meta",))


def test_faltan_del_back_no_suma_los_faltantes_de_cada_seccion() -> None:
    # 6 de 10 y 9 de 10 sumados son 15 de 20, y el PI pide 16 alumnos: falta 1. Por sección faltarían 2 y 0.
    assert faltan_del_back({"logrados": 15, "calificados": 20, "meta": "80.0"}) == 1
    assert faltan_del_back({"logrados": 6, "calificados": 10, "meta": "80.0"}) + faltan_del_back(
        {"logrados": 9, "calificados": 10, "meta": "80.0"}) == 2
    # nunca negativo cuando ya llega, y nulo sin calificados o sin meta
    assert faltan_del_back({"logrados": 20, "calificados": 20, "meta": "80.0"}) == 0
    assert faltan_del_back({"logrados": 0, "calificados": 0, "meta": "80.0"}) is None
    assert faltan_del_back({"logrados": 4, "calificados": 5, "meta": None}) is None
