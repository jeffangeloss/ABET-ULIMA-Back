"""Pasos de r17_recuadro_sig.feature (spec 022, US-301, enmienda J-185), ejecutables con pytest-bdd en español.

El .feature manda. Ningún paso cambia un texto ni un ancla para que el escenario pase, y los esperados están escritos a mano
en tests/test_plantilla_r18.py, que este módulo carga por su ruta, porque tests/ no es un paquete.

- El primer escenario descarga el R-17 de la sección 901 de 999002 por la ruta 7 con la sesión de su profesor, sobre la carga 601
  y la declaración 801 que siembra tests/cargas_de_prueba.py (mundo_022).
- El segundo descarga el .zip de la ruta 19 con la cuenta COORDINADOR de 999001, que tiene sus secciones 901 y 902 con su R-17
  listo, armadas con tests/r18_de_prueba.py como las de los .feature del R-18 oficial.
- El tercero es @manual_local, lo hace Jefferson con Microsoft Excel de la Mac, y se enlaza como el de r18_plantilla.feature.
"""

from __future__ import annotations

import importlib.util
import io
import sys
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Any

import openpyxl
import pytest
from pytest_bdd import given, parsers, scenario, then, when

from .pasos_r18_oficial import *  # noqa: F403  (R, COORD y los pasos compartidos de los .feature del R-18 oficial)
from .pasos_r18_oficial import R, _secciones_completas, numeros

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/r17_recuadro_sig.feature"
RAIZ = Path(__file__).resolve().parents[3]
C = sys.modules["cargas_de_prueba"]
SIN_EXCEL = "manual_local: lo hace Jefferson con Microsoft Excel de la Mac"
HOJA_R17 = "Cursos de Carrera"
PROFESOR_999002 = "profesor.999002@example.invalid"
RENGLONES = ["Código: SIG-01-3-FI-R-17", "Fecha: 11/12/2026", "Versión: N° 3"]
ANCLA = ((7, 0), (8, 3))  # H1 hasta I4, de cero


def _unidad() -> ModuleType:
    """tests/test_plantilla_r18.py cargado por su ruta, sin enlazar ninguna de sus pruebas."""
    if "plantilla_r18_de_la_unidad" not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(
            "plantilla_r18_de_la_unidad", RAIZ / "tests" / "test_plantilla_r18.py")
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["plantilla_r18_de_la_unidad"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["plantilla_r18_de_la_unidad"]


# Escenarios

@scenario(FEATURE, "El R-17 de la sección 901 de 999002 trae el recuadro de la versión 3 junto a la cabecera")
def test_el_r17_de_la_seccion_901_de_999002_trae_el_recuadro_de_la_version_3() -> None:
    """US-301."""


@scenario(FEATURE, "Cada R-17 del .zip del curso trae el recuadro de la versión 3")
def test_cada_r17_del_zip_del_curso_trae_el_recuadro_de_la_version_3() -> None:
    """US-301."""


@scenario(FEATURE, "Microsoft Excel de la Mac abre el R-17 sin pedir reparación y muestra el recuadro sin tapar la cabecera")
def test_excel_de_la_mac_abre_el_r17_sin_pedir_reparacion() -> None:
    """US-301, @manual_local."""


# Dado

@given(parsers.re(r"que la sección 901 de 999002 tiene la carga 601 PUBLICADA y su declaración vigente 801"))
def _dado_la_seccion_901_de_999002(ctx: Escenario) -> None:
    mundo = C.mundo_de(ctx)
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", mundo["carga"][601]) == "PUBLICADA"
    assert ctx.uno("SELECT max(declaracion_id) FROM abet.mejora_declaracion WHERE carga_id = %s",
                   mundo["carga"][601]) == mundo["r17"][801]


@given(parsers.re(r"que 999001 tiene en 2026-2 las secciones (?P<lista>901 y 902) con su R-17 listo"))
def _dado_999001_con_su_r17_listo(ctx: Escenario, lista: str) -> None:
    curso = R.curso(ctx, R.CURSO)
    curso.pis = ["1.1", "2.1"]
    _secciones_completas(ctx, curso, lista)


# Cuando

@when(parsers.re(r"el profesor de esa sección descarga su R-17 por la ruta 7"))
def _cuando_el_profesor_descarga(ctx: Escenario) -> None:
    mundo = C.mundo_de(ctx)
    respuesta = ctx.sesion(PROFESOR_999002).get(f"/api/cargas/{mundo['carga'][601]}/r17.xlsx")
    assert respuesta.status_code == 200, respuesta.text
    ctx.respuesta = respuesta


@when(parsers.re(r"la prueba relee el zip del R-17"))
def _cuando_relee_el_zip(ctx: Escenario) -> None:
    ctx.extras["zip"] = zipfile.ZipFile(io.BytesIO(ctx.respuesta.content))


@when(parsers.re(r"la coordinación descarga el \.zip de los R-17 de 999001 por la ruta 19"))
def _cuando_descarga_el_zip(ctx: Escenario) -> None:
    R.materializar(ctx)
    respuesta = ctx.sesion(R.COORD).get("/api/resumen-curso/r17.zip", params={"periodo": R.PERIODO, "asignatura": R.CURSO})
    assert respuesta.status_code == 200, respuesta.text
    ctx.respuesta = respuesta
    ctx.extras["zip_del_curso"] = zipfile.ZipFile(io.BytesIO(respuesta.content))


# Entonces. Primer escenario, sobre el zip del R-17 de la ruta 7.

def _dibujo(libro: zipfile.ZipFile) -> bytes:
    return libro.read("xl/drawings/drawing1.xml")


@then(parsers.re(r'el dibujo de la hoja "Cursos de Carrera" trae el logotipo y exactamente un xdr:sp'))
def _logotipo_y_una_forma(ctx: Escenario) -> None:
    libro = ctx.extras["zip"]
    dibujo = _dibujo(libro)
    assert dibujo.count(b"<xdr:sp ") == 1 and dibujo.count(b"<pic>") == 1
    asociados = [n for n in libro.namelist() if n.startswith("xl/worksheets/_rels/") and b"drawing1.xml" in libro.read(n)]
    assert asociados == ["xl/worksheets/_rels/sheet1.xml.rels"]
    assert len(openpyxl.load_workbook(io.BytesIO(ctx.respuesta.content))[HOJA_R17]._images) == 1


@then(parsers.re(r'esa forma del R-17 dice, en tres renglones, "(?P<uno>[^"]+)", "(?P<dos>[^"]+)" y "(?P<tres>[^"]+)"'))
def _tres_renglones(ctx: Escenario, uno: str, dos: str, tres: str) -> None:
    assert [uno, dos, tres] == RENGLONES
    assert [t for forma in _unidad().renglones_de_las_formas(_dibujo(ctx.extras["zip"])) for t in forma] == [uno, dos, tres]


@then(parsers.re(r'su ancla va de la columna H, fila 1, a la columna I, fila 4, de la hoja "Cursos de Carrera"'))
def _ancla(ctx: Escenario) -> None:
    assert _unidad().ancla_de_la_forma(_dibujo(ctx.extras["zip"])) == ANCLA


@then(parsers.re(r'la hoja "Constancia" no tiene dibujo asociado'))
def _constancia_sin_dibujo(ctx: Escenario) -> None:
    libro = openpyxl.load_workbook(io.BytesIO(ctx.respuesta.content))
    assert "Constancia" in libro.sheetnames
    assert libro["Constancia"]._images == [] and libro["Constancia"]._charts == []
    partes = ctx.extras["zip"]
    # La hoja de la constancia es sheet2.xml y no tiene archivo de relaciones con un dibujo.
    assert not any(n == "xl/worksheets/_rels/sheet2.xml.rels" and b"drawing" in partes.read(n) for n in partes.namelist())


@then(parsers.re(r'openpyxl vuelve a abrir el R-17, conserva el logotipo y el zip no repite ningún nombre de parte'))
def _reabre(ctx: Escenario) -> None:
    assert len(openpyxl.load_workbook(io.BytesIO(ctx.respuesta.content))[HOJA_R17]._images) == 1
    nombres = ctx.extras["zip"].namelist()
    assert len(nombres) == len(set(nombres))


# Entonces. Segundo escenario, sobre el .zip del curso.

def _r17_del_zip(ctx: Escenario) -> dict[str, zipfile.ZipFile]:
    contenedor = ctx.extras["zip_del_curso"]
    libros = [n for n in contenedor.namelist() if n.endswith(".xlsx")]
    return {n: zipfile.ZipFile(io.BytesIO(contenedor.read(n))) for n in libros}


@then(parsers.re(r"el \.zip trae un R-17 por cada una de las secciones (?P<lista>901 y 902)"))
def _un_r17_por_seccion(ctx: Escenario, lista: str) -> None:
    libros = _r17_del_zip(ctx)
    assert len(libros) == len(numeros(lista)) == 2
    for numero in numeros(lista):
        assert sum(f"{numero}" in n for n in libros) >= 1, (numero, list(libros))


@then(parsers.re(r'cada R-17 del \.zip trae exactamente una forma, con "(?P<uno>[^"]+)", "(?P<dos>[^"]+)" y "(?P<tres>[^"]+)"'))
def _cada_r17_con_su_forma(ctx: Escenario, uno: str, dos: str, tres: str) -> None:
    libros = _r17_del_zip(ctx)
    assert libros
    for nombre, libro in libros.items():
        dibujo = _dibujo(libro)
        assert dibujo.count(b"<xdr:sp ") == 1, nombre
        assert [t for forma in _unidad().renglones_de_las_formas(dibujo) for t in forma] == [uno, dos, tres], nombre
        assert _unidad().ancla_de_la_forma(dibujo) == ANCLA, nombre


# El @manual_local lo hace Jefferson con Microsoft Excel de la Mac, así que sus pasos se omiten.

@given(parsers.re(r"un R-17 de un PI, uno de seis PI y uno con la franja PROVISIONAL, generados en la base local"))
def _dado_tres_r17_locales(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)


@when(parsers.re(r"cada uno se abre en Microsoft Excel de la Mac"))
def _cuando_se_abren_en_excel(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)


@then(parsers.re(r"ninguno ofrece reparar el libro"))
def _ninguno_pide_reparar(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)


@then(parsers.re(r"el recuadro se ve en H1:I4 junto al logotipo, sin tapar el título, la franja ni la tabla"))
def _se_ve_el_recuadro(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)
