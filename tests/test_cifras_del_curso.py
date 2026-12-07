"""Pruebas de resultados.cifras_del_curso() (spec 016, T031, BR-R18-03) y de resumen_del_curso() armada sobre ella.

La función da, en la misma instantánea, las filas crudas del plan, de cada sección y del curso, con Decimal y los niveles 1
a 4 de cada sección, y la comparten la ruta 20 y el R-18 propuesto (AD-177). Los datos son inventados y la base es la copia
desechable de tests/api_de_prueba.py, en el clúster desechable y nunca en localhost:5432.
"""

from __future__ import annotations

import importlib.util
import sys
from decimal import Decimal
from pathlib import Path
from types import ModuleType
from typing import Any

from abet_carga import resultados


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
plantilla, base, api = A.plantilla, A.base, A.api
PIS = ("5.1", "5.2", "5.3")


def _publicar(api: Any, numero: str, conteos: tuple[int, int, int, int], desde: int) -> int:
    filas = [C.Fila(2 + i, str(desde + i), (nivel,) * 3)
             for i, nivel in enumerate(n for n, cantidad in enumerate(conteos, start=1) for _ in range(cantidad))]
    return C.publicar(api.dueno, asignatura="450002", numero=numero, pis=PIS, filas=filas,
                      nombre_archivo=f"cifras_{numero}.xlsx")


def _secciones(api: Any, *numeros: str) -> list[tuple[int, str]]:
    return [(api.seccion(numero), numero) for numero in numeros]


def test_br_r18_03_trae_el_plan_las_filas_de_cada_seccion_y_las_del_curso_con_decimal(api: Any) -> None:
    _publicar(api, "410", (1, 2, 4, 4), 99000501)
    _publicar(api, "411", (2, 2, 1, 1), 99000601)
    secciones = _secciones(api, "410", "411")
    cifras = resultados.cifras_del_curso(api.dueno, secciones)
    assert [(p["so"], p["pi"]) for p in cifras.plan] == [(5, "5.1"), (5, "5.2"), (5, "5.3")]
    de_la_410 = cifras.por_seccion[(secciones[0][0], 5, "5.1")]
    assert [de_la_410[f"n_nivel_{n}"] for n in (1, 2, 3, 4)] == [1, 2, 4, 4]
    assert isinstance(de_la_410["pct_logro_sobre_calificados"], Decimal) and de_la_410["pct_logro_sobre_calificados"] == Decimal("72.7")
    assert {"nivel_esperado", "meta_logro_pct", "provisional", "n_sin_evidencia", "n_total"} <= set(de_la_410)
    curso = cifras.del_curso[(5, "5.1")]
    assert [int(curso[f"n_nivel_{n}"]) for n in (1, 2, 3, 4)] == [3, 4, 5, 5]
    assert isinstance(curso["pct_sobre_calificados"], Decimal)


def test_br_r18_03_una_seccion_sin_carga_no_trae_fila_y_el_curso_sigue_con_las_publicadas(api: Any) -> None:
    _publicar(api, "410", (1, 2, 4, 4), 99000501)
    secciones = _secciones(api, "410", "411")
    cifras = resultados.cifras_del_curso(api.dueno, secciones)
    assert (secciones[1][0], 5, "5.1") not in cifras.por_seccion and (secciones[0][0], 5, "5.1") in cifras.por_seccion
    assert int(cifras.del_curso[(5, "5.1")]["total"]) == 11


def test_br_r18_03_sin_secciones_no_trae_plan_ni_cifras(api: Any) -> None:
    cifras = resultados.cifras_del_curso(api.dueno, [])
    assert cifras.plan == [] and cifras.por_seccion == {} and cifras.del_curso == {}


def test_br_resultados_13_resumen_del_curso_se_arma_sobre_cifras_del_curso_con_las_mismas_claves(api: Any) -> None:
    _publicar(api, "410", (1, 2, 4, 4), 99000501)
    _publicar(api, "411", (2, 2, 1, 1), 99000601)
    secciones = _secciones(api, "410", "411")
    resumen = resultados.resumen_del_curso(api.dueno, secciones)
    [primero, *_] = resumen
    assert list(primero) == ["so", "pi", "nivel_esperado", "meta_pct", "provisional", "curso", "conteo_secciones", "secciones"]
    assert primero["curso"]["estudiantes_por_nivel"] == [3, 4, 5, 5]
    assert primero["curso"]["logrados"] == 10 and primero["curso"]["calificados"] == 17
    assert list(primero["secciones"][0]) == ["seccion_id", "numero", "estado", "carga_id", "logrados", "calificados",
                                             "sin_evidencia", "pct_sobre_calificados", "promedio_nivel", "en_meta"]
