"""Escritor de celdas común de abet_carga/r17.py y abet_carga/r18.py (spec 016, T032, BR-R18-05).

Guarda todo texto como texto, con prefijo de comilla si empieza por «=», «+», «-» o «@», y cambia por U+FFFD lo que XML 1.0
no admite. Los datos son inventados.
"""

from __future__ import annotations

import io

import pytest
from openpyxl import Workbook, load_workbook

from abet_carga import celdas, r17


@pytest.mark.parametrize("signo", ["=", "+", "-", "@"])
def test_un_texto_con_signo_de_formula_sale_como_texto_con_prefijo_de_comilla(signo: str) -> None:
    hoja = Workbook().active
    celdas.escribir(hoja, "A1", f"{signo}SUMA(A1:A9) revisar")
    celda = hoja["A1"]
    assert celda.value == f"{signo}SUMA(A1:A9) revisar" and celda.data_type == "s" and celda.quotePrefix is True


def test_un_texto_sin_signo_no_lleva_prefijo_y_un_numero_queda_numero() -> None:
    hoja = Workbook().active
    celdas.escribir(hoja, "A1", "Acción normal")
    celdas.escribir(hoja, "A2", 3, "0.0")
    celdas.escribir(hoja, "A3", None)
    assert hoja["A1"].quotePrefix is False and hoja["A1"].data_type == "s"
    assert hoja["A2"].value == 3 and hoja["A2"].number_format == "0.0"
    assert hoja["A3"].value is None


def test_lo_que_xml_no_admite_pasa_a_ufffd_y_el_libro_se_abre() -> None:
    hoja = Workbook().active
    celdas.escribir(hoja, "A1", "a\x00b\x0cc\ud800d￿e￾")
    assert hoja["A1"].value == "a�b�c�d�e�"
    salida = io.BytesIO()
    hoja.parent.save(salida)
    assert load_workbook(io.BytesIO(salida.getvalue()))["Sheet"]["A1"].value == hoja["A1"].value


def test_el_r17_usa_el_mismo_escritor() -> None:
    assert r17._escribir is celdas.escribir
