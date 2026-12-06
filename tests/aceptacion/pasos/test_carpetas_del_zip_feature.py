"""Pasos de los escenarios de US-110 de carpetas_del_zip.feature (spec 012), con pytest-bdd en español (T022).

El .feature manda. Los escenarios de la función pura corren en el Back sin base, sin clúster y sin API, como el esquema
del lector de la spec 007. Llaman a abet_carga/r17_zip.py, que arma la ruta de cada entrada del .zip, y a
abet_carga/r17._nombre() sin modificarlo, que da el nombre del archivo igual al de la ruta 7. Ningún paso pide la fixture
ctx de conftest.py, así que la prueba no lleva el marcador base.

Los escenarios «Dos descargas traen los mismos nombres en el mismo orden» y «Ninguna carpeta ni archivo trae datos de
personas» piden la ruta 19 con la base, y sus pasos viven con los de US-109 en test_descarga_del_zip_feature.py (T023). El
orden y los nombres estables que prometen se comprueban además sin base en tests/test_r17_zip.py.

El escenario «Un R-17 definitivo lleva el nombre sin sufijo» crea un conjunto de reglas aprobado en la base y pide la ruta
19, así que su paso vive con los de US-109 en test_descarga_del_zip_feature.py.
"""

from __future__ import annotations

import unicodedata
import zipfile
from dataclasses import dataclass
from io import BytesIO

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import r17_zip

FEATURE = "specs/012-zip-r17-coordinacion/aceptacion/carpetas_del_zip.feature"
# La siembra de Química (spec 008) nombra así al curso 5643, y el escenario del R-17 definitivo no repite el nombre.
NOMBRE_DE_5643 = "Química General"


@dataclass
class Entrada:
    """Lo que el «Dado» arma y el «Cuando» usa."""

    periodo: str = "2026-1"
    codigo: str = "5643"
    nombre: str = NOMBRE_DE_5643
    seccion: str = "701"
    archivo: str = ""
    resultado: str = ""


@pytest.fixture
def entrada() -> Entrada:
    return Entrada()


@scenario(FEATURE, "La entrada lleva el periodo, el curso y la sección, y el nombre del R-17 de la ruta 7")
def test_la_entrada_lleva_periodo_curso_seccion_y_nombre() -> None:
    """US-110, T022."""


@scenario(FEATURE, "El nombre de la asignatura se limpia para que sea una carpeta válida")
def test_el_nombre_de_la_asignatura_se_limpia() -> None:
    """US-110, T022."""


@scenario(FEATURE, "Un nombre largo se corta sin perder el código")
def test_un_nombre_largo_se_corta_sin_perder_el_codigo() -> None:
    """US-110, T022."""


@given(parsers.re(r"el periodo (?P<periodo>[0-9]{4}-[0-9]), la asignatura (?P<codigo>[0-9]+) «(?P<nombre>[^»]*)», "
                  r"la sección (?P<seccion>[0-9]+) y el R-17 (?P<archivo>\S+\.xlsx)"))
def _datos_de_la_entrada(entrada: Entrada, periodo: str, codigo: str, nombre: str, seccion: str, archivo: str) -> None:
    entrada.periodo, entrada.codigo, entrada.nombre, entrada.seccion, entrada.archivo = (
        periodo, codigo, nombre, seccion, archivo)


@given(parsers.re(r"la asignatura (?P<codigo>[0-9]+) con un nombre inventado de (?P<letras>[0-9]+) letras"))
def _nombre_largo(entrada: Entrada, codigo: str, letras: str) -> None:
    entrada.codigo = codigo
    # Una sola palabra, sin espacios ni signos, para que el corte caiga en el carácter 100 de la carpeta.
    entrada.nombre = ("Ab" * int(letras))[: int(letras)]
    assert len(entrada.nombre) == int(letras) and entrada.nombre.isalpha()


@when("se arma la entrada")
def _arma_la_entrada(entrada: Entrada) -> None:
    entrada.resultado = r17_zip.ruta_de_entrada(entrada.periodo, entrada.codigo, entrada.nombre, entrada.seccion,
                                                entrada.archivo)


@when(parsers.re(r"se arma la entrada de la sección (?P<seccion>[0-9]+) en (?P<periodo>[0-9]{4}-[0-9])"))
def _arma_la_entrada_de_la_seccion(entrada: Entrada, seccion: str, periodo: str) -> None:
    entrada.seccion, entrada.periodo = seccion, periodo
    entrada.archivo = f"R017_{entrada.codigo}_{seccion}_{periodo}.xlsx"
    entrada.resultado = r17_zip.ruta_de_entrada(entrada.periodo, entrada.codigo, entrada.nombre, entrada.seccion,
                                                entrada.archivo)


@then(parsers.re(r"la entrada es «(?P<ruta>[^»]+)»"))
def _la_entrada_es(entrada: Entrada, ruta: str) -> None:
    assert entrada.resultado == ruta, entrada.resultado


@then("el nombre se guarda en NFC y zipfile lo marca como UTF-8 por la tilde")
def _nfc_y_utf8(entrada: Entrada) -> None:
    assert unicodedata.is_normalized("NFC", entrada.resultado)
    contenido = r17_zip.armar_zip([r17_zip.R17DeSeccion(
        entrada.periodo, entrada.codigo, entrada.nombre, entrada.seccion, entrada.archivo, b"inventado")])
    with zipfile.ZipFile(BytesIO(contenido)) as zf:
        [info] = zf.infolist()
    assert info.filename == entrada.resultado
    assert not entrada.resultado.isascii()
    assert info.flag_bits & 0x800, "zipfile no marcó el nombre como UTF-8"


@then(parsers.re(r"la carpeta del curso es «(?P<carpeta>[^»]+)»"))
def _la_carpeta_es(entrada: Entrada, carpeta: str) -> None:
    periodo, curso, seccion, archivo = entrada.resultado.split("/")
    assert (periodo, seccion, archivo) == (entrada.periodo, f"Sección {entrada.seccion}", entrada.archivo)
    assert curso == carpeta, curso


@then("la entrada no empieza con «/», no trae «\\» y ninguna de sus partes entre «/» es «..»")
def _entrada_segura(entrada: Entrada) -> None:
    ruta = entrada.resultado
    assert not ruta.startswith("/") and "\\" not in ruta
    assert all(parte not in ("", ".", "..") for parte in ruta.split("/")), ruta
    assert all(not parte.endswith((".", " ")) for parte in ruta.split("/")[:-1]), ruta


@then(parsers.re(r"la carpeta del curso tiene (?P<largo>[0-9]+) caracteres \(propuesta\) y empieza con «(?P<inicio>[^»]+)»"))
def _carpeta_larga(entrada: Entrada, largo: str, inicio: str) -> None:
    curso = entrada.resultado.split("/")[1]
    assert len(curso) == int(largo), len(curso)
    assert curso.startswith(inicio)
