"""El R-18 de un SO (T522 de la spec 024, US-314, FR-243 a FR-246, BR-R18-37).

Los libros se abren con openpyxl y las filas de cada PI se comparan contra el R-18 del mismo curso sin `so`. La base es la copia
desechable de tests/api_de_prueba.py con 999001 de mundo_022() y los PI 4.1, 4.2, 5.1 y 5.2.
"""

from __future__ import annotations

import importlib.util
import io
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import openpyxl
import pytest

from abet_carga import analisis_curso, r18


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
api, base, plantilla = A.api, A.base, A.plantilla


@pytest.fixture
def curso(api: Any) -> tuple[Any, Any]:
    mundo = C.mundo_999001_024(api.dueno)
    C.declarar_curso_024(api.dueno, mundo)
    estado = C.estado_de_999001_024(api.dueno, mundo)
    analisis = analisis_curso.analisis_vigente(api.dueno, estado)
    assert analisis is not None and not analisis.desactualizada and estado.listo
    return estado, analisis


def _textos(contenido: bytes, hoja: str) -> list[str]:
    libro = openpyxl.load_workbook(io.BytesIO(contenido))
    return [str(c.value) for fila in libro[hoja].iter_rows() for c in fila if c.value is not None]


def _filas(contenido: bytes, hoja: str, codigo: str) -> list[list[Any]]:
    """Las filas de la hoja con el código del PI en la columna B, como valores."""
    libro = openpyxl.load_workbook(io.BytesIO(contenido))
    return [[c.value for c in fila] for fila in libro[hoja].iter_rows() if fila[1].value == codigo]


def test_fr_243_del_so_deja_solo_los_pi_del_so_sin_tocar_el_original(curso: tuple[Any, Any]) -> None:
    estado, analisis = curso
    del_estado, del_analisis = analisis_curso.del_so(estado, analisis, 4)
    assert [(i.so, i.pi) for i in del_estado.indicadores] == [(4, "4.1"), (4, "4.2")]
    assert [(e["so"], e["pi"]) for e in del_estado.cifras.plan] == [(4, "4.1"), (4, "4.2")]
    assert sorted({clave[1:] for clave in del_estado.cifras.por_seccion}) == [(4, "4.1"), (4, "4.2")]
    assert sorted(del_estado.cifras.del_curso) == [(4, "4.1"), (4, "4.2")]
    assert [(i.so, i.pi) for i in del_analisis.indicadores] == [(4, "4.1"), (4, "4.2")]
    # Lo demás es del curso entero: secciones, bloqueo, vigencia y declaración.
    assert (del_estado.secciones, del_estado.bloqueo, del_analisis.declaracion_id, del_analisis.desactualizada) == (
        estado.secciones, estado.bloqueo, analisis.declaracion_id, analisis.desactualizada)
    assert [i.pi for i in estado.indicadores] == ["4.1", "4.2", "5.1", "5.2"]
    assert len(analisis.indicadores) == 4


def test_fr_243_un_so_sin_pi_deja_listas_vacias(curso: tuple[Any, Any]) -> None:
    estado, analisis = curso
    del_estado, del_analisis = analisis_curso.del_so(estado, analisis, 6)
    assert (del_estado.indicadores, del_estado.cifras.plan, del_estado.cifras.por_seccion, del_estado.cifras.del_curso,
            del_analisis.indicadores) == ((), [], {}, {}, ())


@pytest.mark.parametrize(("provisional", "so", "esperado"), [
    (False, None, "R018_999001_2026-2.xlsx"), (True, None, "R018_999001_2026-2_PROVISIONAL.xlsx"),
    (False, 4, "R018_999001_2026-2_SO4.xlsx"), (True, 5, "R018_999001_2026-2_SO5_PROVISIONAL.xlsx")])
def test_fr_246_el_nombre_lleva_so_antes_de_provisional(provisional: bool, so: int | None, esperado: str) -> None:
    assert r18.nombre_del_archivo("999001", "2026-2", provisional, so) == esperado


@pytest.mark.parametrize(("so", "presentes", "ausentes"), [(4, ("4.1", "4.2"), ("5.1", "5.2")), (5, ("5.1", "5.2"), ("4.1", "4.2"))])
def test_fr_245_el_r18_del_so_trae_solo_sus_pi_con_las_filas_del_completo(
        api: Any, curso: tuple[Any, Any], so: int, presentes: tuple[str, ...], ausentes: tuple[str, ...]) -> None:
    estado, analisis = curso
    completo = r18.armar(api.dueno, estado, analisis)
    del_estado, del_analisis = analisis_curso.del_so(estado, analisis, so)
    libro = r18.armar(api.dueno, del_estado, del_analisis, so=so)
    assert libro.nombre == f"R018_999001_2026-2_SO{so}.xlsx" and completo.nombre == "R018_999001_2026-2.xlsx"
    assert libro.incluidas == ["901", "902", "903"] and libro.omitidas == []
    for hoja in ("I_y_II", "III_y_IV", "Resumen por categorías"):
        texto = "\n".join(_textos(libro.contenido, hoja))
        for pi in ausentes:
            assert pi not in texto, (hoja, pi)
        for pi in presentes:
            assert pi in texto, (hoja, pi)
    # Las filas de la hoja III_y_IV (PI, instrumento, logro, meta y plan de acción) son las del R-18 sin so.
    for pi in presentes:
        assert _filas(libro.contenido, "III_y_IV", pi) == _filas(completo.contenido, "III_y_IV", pi)
    causas = "\n".join(_textos(libro.contenido, "III_y_IV"))
    for pi in presentes:
        assert C.TEXTOS_999001_024[pi][0] in causas and C.TEXTOS_999001_024[pi][1] in causas
    for pi in ausentes:
        assert C.TEXTOS_999001_024[pi][0] not in causas and C.TEXTOS_999001_024[pi][1] not in causas
    cuadros = [t for t in _textos(libro.contenido, "Resumen por categorías") if t.startswith("Conteo por categoría del PI")]
    assert cuadros == [f"Conteo por categoría del PI {pi}" for pi in presentes]


def test_fr_245_las_cifras_por_seccion_de_cada_pi_son_las_del_curso_completo(api: Any, curso: tuple[Any, Any]) -> None:
    estado, analisis = curso
    del_estado, del_analisis = analisis_curso.del_so(estado, analisis, 4)
    hoja = openpyxl.load_workbook(io.BytesIO(r18.armar(api.dueno, del_estado, del_analisis, so=4).contenido))["I_y_II"]
    # El primer bloque de la hoja es el del PI 4.1, y cada sección trae sus cifras en F a I.
    primeras = [f for f in hoja.iter_rows() if f[1].value in ("901", "902", "903")][:3]
    por_seccion = {f[1].value: [c.value for c in f[5:9]] for f in primeras}
    # 901: 5 no llegan, 15 llegan, 20 y 0,75; 902: 4, 6, 10 y 0,6; 903: 1, 9, 10 y 0,9, a mano desde r18_por_so.feature.
    assert por_seccion == {"901": [5, 15, 20, 0.75], "902": [4, 6, 10, 0.6], "903": [1, 9, 10, 0.9]}


def test_fr_246_la_constancia_dice_el_so_solo_con_so(api: Any, curso: tuple[Any, Any]) -> None:
    estado, analisis = curso
    del_estado, del_analisis = analisis_curso.del_so(estado, analisis, 4)
    con = openpyxl.load_workbook(io.BytesIO(r18.armar(api.dueno, del_estado, del_analisis, so=4).contenido))["Constancia"]
    sin = openpyxl.load_workbook(io.BytesIO(r18.armar(api.dueno, estado, analisis).contenido))["Constancia"]
    filas_con = {f[0].value: f[1].value for f in con.iter_rows() if f[0].value}
    filas_sin = {f[0].value: f[1].value for f in sin.iter_rows() if f[0].value}
    assert filas_con["Student Outcome (SO)"] == 4
    assert "Student Outcome (SO)" not in filas_sin
    sin_la_fila = {k: v for k, v in filas_con.items() if k != "Student Outcome (SO)"}
    assert sin_la_fila == filas_sin


def test_fr_244_un_cambio_en_otro_so_deja_desactualizado_tambien_este(api: Any, curso: tuple[Any, Any]) -> None:
    """La vigencia es del curso: se evalúa antes de del_so(), y del_so() no la cambia."""
    estado, analisis = curso
    api.dueno.execute("UPDATE abet.medicion SET nivel_original = 2 WHERE pi_id = (SELECT pi_id FROM abet.pi p JOIN"
                      " abet.catalogo_version cv USING (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo = '5.1')"
                      " AND nivel_original = 3")
    nuevo = C.estado_de_999001_024(api.dueno, {"seccion": {("999001", n): s.seccion_id for n, s in
                                                           zip(("901", "902", "903"), estado.secciones, strict=True)}})
    nuevo_analisis = analisis_curso.analisis_vigente(api.dueno, nuevo)
    assert nuevo_analisis is not None and nuevo_analisis.desactualizada is True
    assert analisis_curso.del_so(nuevo, nuevo_analisis, 4)[1].desactualizada is True
