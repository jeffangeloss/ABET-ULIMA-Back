"""El R-17 de un SO (T521 de la spec 024, US-312, FR-231 a FR-235, BR-R17-18).

Cada prueba abre los libros con openpyxl y compara celdas contra el R-17 de la misma carga sin `so`, sin llamar a la función
bajo prueba para calcular el esperado. La base es la copia desechable de tests/api_de_prueba.py con 450010 de dos SO.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from openpyxl import load_workbook

from abet_carga import r17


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
HOJA = "Cursos de Carrera"


def _generar(api: Any, carga: int, tmp_path: Path, so: int | None = None) -> Path:
    carpeta = tmp_path / f"so_{so}"
    carpeta.mkdir(exist_ok=True)
    return r17.generar(api.dueno, carga, carpeta, so=so)


def _hoja(ruta: Path, nombre: str = HOJA) -> Any:
    return load_workbook(ruta)[nombre]


def _celdas(hoja: Any, rango: str) -> list[list[Any]]:
    return [[celda.value for celda in fila] for fila in hoja[rango]]


@pytest.fixture
def mundo(api: Any) -> dict[str, Any]:
    return C.mundo_450010_024(api.dueno)


@pytest.mark.parametrize(("seccion", "so", "nombre"), [
    ("410", 2, "R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx"), ("410", 5, "R017_450010_410_2026-2_SO5_PROVISIONAL.xlsx"),
    ("412", 2, "R017_450010_412_2026-2_SO2_PROVISIONAL.xlsx"), ("412", 5, "R017_450010_412_2026-2_SO5_PROVISIONAL.xlsx"),
    ("410", None, "R017_450010_410_2026-2_PROVISIONAL.xlsx")])
def test_fr_235_el_nombre_lleva_so_antes_de_provisional(api: Any, mundo: dict[str, Any], tmp_path: Path, seccion: str,
                                                        so: int | None, nombre: str) -> None:
    assert _generar(api, mundo["carga"][int(seccion)], tmp_path, so).name == nombre


def test_fr_233_el_r17_del_so_2_trae_solo_2_1_y_2_2_con_las_cifras_del_completo(api: Any, mundo: dict[str, Any],
                                                                                 tmp_path: Path) -> None:
    completo = _hoja(_generar(api, mundo["carga"][410], tmp_path))
    hoja = _hoja(_generar(api, mundo["carga"][410], tmp_path, 2))
    assert hoja["B15"].value == "Student Outcome (SO) 2"
    assert completo["B15"].value == "Student Outcome (SO) 2 y 5"
    assert [hoja[c].value for c in ("B17", "B18", "B24", "B25")] == ["2.1", "2.2", "2.1", "2.2"]
    assert hoja.row_dimensions[19].hidden is True
    assert hoja.row_dimensions[17].hidden is not True and hoja.row_dimensions[18].hidden is not True
    assert (hoja["E24"].value, hoja["E25"].value) == (0.8, 0.6)
    assert hoja["E24"].number_format == "0.0%"
    # Las mismas cifras celda por celda que el R-17 sin so, en las filas de 2.1 y 2.2 (17, 18, 24, 25, 29 y 30).
    # M24 a M26 son el conteo de los PI del libro y se recalculan: 2 + 4 bajos, 8 + 6 altos y 14 de 20 (0,7).
    for fila in (17, 18, 24, 25):
        assert _celdas(hoja, f"B{fila}:L{fila}") == _celdas(completo, f"B{fila}:L{fila}"), fila
        assert _celdas(hoja, f"N{fila}:Q{fila}") == _celdas(completo, f"N{fila}:Q{fila}"), fila
    for fila in (29, 30):  # las frecuencias de K a Q; B29:I31 es el recuadro A, que se compara aparte
        assert _celdas(hoja, f"K{fila}:Q{fila}") == _celdas(completo, f"K{fila}:Q{fila}"), fila
    assert [hoja[f"M{fila}"].value for fila in (24, 25, 26)] == [6, 14, 0.7]
    assert [completo[f"M{fila}"].value for fila in (24, 25, 26)] == [9, 21, 0.7]
    fila_de_encabezado = int(hoja.tables["Tabla26"].ref.split(":")[0][1:])
    encabezados = [hoja.cell(fila_de_encabezado, columna).value for columna in range(2, 6)]
    assert encabezados == ["CÓDIGO DEL ESTUDIANTE", "PI 2.1", "PI 2.2", None]


def test_fr_233_el_r17_del_so_5_trae_solo_5_1_y_oculta_las_filas_sobrantes(api: Any, mundo: dict[str, Any],
                                                                            tmp_path: Path) -> None:
    completo = _hoja(_generar(api, mundo["carga"][410], tmp_path))
    hoja = _hoja(_generar(api, mundo["carga"][410], tmp_path, 5))
    assert hoja["B15"].value == "Student Outcome (SO) 5"
    assert (hoja["B17"].value, hoja["B24"].value) == ("5.1", "5.1")
    assert hoja.row_dimensions[18].hidden is True and hoja.row_dimensions[19].hidden is True
    assert hoja["E24"].value == 0.7
    assert hoja["B25"].value is None and hoja["B26"].value is None
    assert hoja.row_dimensions[25].hidden is not True and hoja.row_dimensions[26].hidden is not True
    assert _celdas(hoja, "K29:Q29") == _celdas(completo, "K31:Q31")


@pytest.mark.parametrize(("so", "presentes", "ausentes"), [(2, ("2.1", "2.2"), ("5.1",)), (5, ("5.1",), ("2.1", "2.2"))])
def test_fr_233_los_recuadros_a_y_b_nombran_solo_los_pi_del_so(api: Any, mundo: dict[str, Any], tmp_path: Path, so: int,
                                                               presentes: tuple[str, ...], ausentes: tuple[str, ...]) -> None:
    hoja = _hoja(_generar(api, mundo["carga"][410], tmp_path, so))
    texto = "\n".join(str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None)
    for pi in presentes:
        causa, accion = C.TEXTOS_410_024[pi]
        assert f"PI {pi}" in texto and causa in texto and accion in texto
    for pi in ausentes:
        causa, accion = C.TEXTOS_410_024[pi]
        assert f"PI {pi} ·" not in texto and causa not in texto and accion not in texto


def test_fr_233_un_estudiante_sin_mediciones_del_so_no_suma_fila_a_la_matriz(api: Any, tmp_path: Path) -> None:
    mundo = C.mundo_450010_024(api.dueno, solo_5_1=("99000010",))
    carga = mundo["carga"][410]

    def estudiantes(so: int | None) -> list[str]:
        hoja = _hoja(_generar(api, carga, tmp_path, so))
        encabezado = int(hoja.tables["Tabla26"].ref.split(":")[0][1:])
        codigos = [hoja.cell(f, 2).value for f in range(encabezado + 1, encabezado + 12)]
        return [str(c) for c in codigos if c is not None]

    assert estudiantes(2) == [str(99000001 + i) for i in range(9)]
    assert estudiantes(5) == [str(99000001 + i) for i in range(10)]
    assert estudiantes(None) == [str(99000001 + i) for i in range(10)]


def test_fr_234_la_constancia_del_so_describe_la_carga_entera_y_lo_dice_primero(api: Any, mundo: dict[str, Any],
                                                                                tmp_path: Path) -> None:
    completa = _hoja(_generar(api, mundo["carga"][410], tmp_path), "Constancia")
    del_so = _hoja(_generar(api, mundo["carga"][410], tmp_path, 2), "Constancia")
    linea = "Este R-17 muestra solo los PI del SO 2. La constancia describe la carga completa."
    assert del_so["A1"].value == linea
    filas_del_so = [[c.value for c in fila] for fila in del_so.iter_rows(min_row=2)]
    assert filas_del_so == [[c.value for c in fila] for fila in completa.iter_rows()]
    assert all("Este R-17 muestra solo" not in str(c.value) for fila in completa.iter_rows() for c in fila)


def test_fr_229_una_carga_sin_pi_del_so_pedido_lanza_la_razon_y_no_un_index_error(api: Any, mundo: dict[str, Any],
                                                                                   tmp_path: Path) -> None:
    with pytest.raises(r17.SoNoMedido) as error:
        _generar(api, mundo["carga"][410], tmp_path, 6)
    assert (error.value.codigo_http, str(error.value)) == (422, "La carga no mide el SO 6.")


@pytest.mark.parametrize("so", [1, 20])
def test_fr_229_un_so_bien_formado_que_la_carga_no_mide_lanza_422(api: Any, mundo: dict[str, Any], tmp_path: Path,
                                                                  so: int) -> None:
    with pytest.raises(r17.SoNoMedido) as error:
        _generar(api, mundo["carga"][412], tmp_path, so)
    assert error.value.mensaje.format(so=so) == f"La carga no mide el SO {so}."


def test_fr_232_la_disponibilidad_es_de_la_carga_y_no_del_so(api: Any, mundo: dict[str, Any], tmp_path: Path,
                                                            monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r17, "TOPE_DE_PI", 2)
    with pytest.raises(r17.SeccionSuperaPlantilla):
        _generar(api, mundo["carga"][410], tmp_path, 2)
    assert r17.disponibilidad(api.dueno, mundo["carga"][410]).motivo == "SUPERA_PLANTILLA"


def test_fr_232_sin_declaracion_vigente_el_so_tampoco_sale(api: Any, tmp_path: Path) -> None:
    mundo = C.mundo_450010_024(api.dueno, declarar_r17=False)
    with pytest.raises(r17.DeclaracionPendiente):
        _generar(api, mundo["carga"][410], tmp_path, 2)
