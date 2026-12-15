"""Pasos de los escenarios de US-110 de carpetas_del_zip.feature (spec 012), con pytest-bdd en español (T022).

El .feature manda. Los escenarios de la función pura corren en el Back sin base, sin clúster y sin API, como el esquema
del lector de la spec 007. Llaman a abet_carga/r17_zip.py, que arma la ruta de cada entrada y el nombre del .zip, y a
abet_carga/r17._nombre() sin modificarlo, que da el nombre del archivo igual al de la ruta 7. Ningún paso pide la fixture
ctx de conftest.py, así que la prueba no lleva el marcador base.

Los escenarios «Dos descargas traen los mismos nombres en el mismo orden» y «Ninguna carpeta ni archivo trae datos de
personas» piden la ruta 19 con la base, y sus pasos viven con los de US-109 en test_descarga_del_zip_feature.py (T023). El
orden y los nombres estables que prometen se comprueban además sin base en tests/test_r17_zip.py.

El escenario «Un R-17 definitivo lleva el nombre sin sufijo» crea un conjunto de reglas aprobado en la base y pide la ruta
19, así que su paso vive con los de US-109 en test_descarga_del_zip_feature.py.
"""

from __future__ import annotations

import re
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
    secciones: tuple[str, ...] = ()
    entradas: tuple[str, ...] = ()


@pytest.fixture
def entrada() -> Entrada:
    return Entrada()


@scenario(FEATURE, "La entrada lleva solo la sección y el nombre del R-17 de la ruta 7")
def test_la_entrada_lleva_solo_la_seccion_y_el_nombre() -> None:
    """US-110, T022."""


@scenario(FEATURE, "El .zip se llama como la carpeta del curso, en mayúsculas")
def test_el_zip_se_llama_como_la_carpeta_del_curso() -> None:
    """US-110, T022."""


@scenario(FEATURE, "Las secciones van en la raíz del .zip en orden de número")
def test_las_secciones_van_en_la_raiz_en_orden_de_numero() -> None:
    """US-110, T022."""


@scenario(FEATURE, "El nombre de la asignatura se limpia para que sea un nombre de archivo válido")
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


@given(parsers.re(r"la asignatura (?P<codigo>[0-9]+) «(?P<nombre>[^»]*)»"))
def _asignatura(entrada: Entrada, codigo: str, nombre: str) -> None:
    entrada.codigo, entrada.nombre = codigo, nombre


@given(parsers.re(r"la asignatura (?P<codigo>[0-9]+) con un nombre inventado de (?P<letras>[0-9]+) letras «(?P<letra>[^»])»"))
def _nombre_largo(entrada: Entrada, codigo: str, letras: str, letra: str) -> None:
    entrada.codigo = codigo
    entrada.nombre = letra * int(letras)
    assert len(entrada.nombre) == int(letras)


@given(parsers.re(r"los R-17 de las secciones (?P<lista>[0-9, y]+) de (?P<codigo>[0-9]+) en (?P<periodo>[0-9]{4}-[0-9])"))
def _secciones(entrada: Entrada, lista: str, codigo: str, periodo: str) -> None:
    entrada.codigo, entrada.periodo = codigo, periodo
    entrada.secciones = tuple(re.findall(r"[0-9]+", lista))


@when("se arma la entrada")
def _arma_la_entrada(entrada: Entrada) -> None:
    entrada.resultado = r17_zip.ruta_de_entrada(entrada.periodo, entrada.codigo, entrada.seccion, entrada.archivo)


@when("se arma el nombre del .zip")
def _arma_el_nombre(entrada: Entrada) -> None:
    entrada.resultado = r17_zip.nombre_del_zip(entrada.codigo, entrada.nombre)


@when("se arma el .zip")
def _arma_el_zip(entrada: Entrada) -> None:
    # Llegan en el orden del «Dado», que no es el de número, para que el orden lo ponga armar_zip().
    r17s = [r17_zip.R17DeSeccion(entrada.periodo, entrada.codigo, entrada.nombre, numero,
                                 f"R017_{entrada.codigo}_{numero}_{entrada.periodo}.xlsx", b"inventado")
            for numero in entrada.secciones]
    with zipfile.ZipFile(BytesIO(r17_zip.armar_zip(r17s))) as zf:
        entrada.entradas = tuple(zf.namelist())


@then(parsers.re(r"la entrada es «(?P<ruta>[^»]+)»"))
def _la_entrada_es(entrada: Entrada, ruta: str) -> None:
    assert entrada.resultado == ruta, entrada.resultado


@then(parsers.re(r"la entrada no empieza con «(?P<uno>[^»]+)» ni con «(?P<otro>[^»]+)»"))
def _la_entrada_no_empieza(entrada: Entrada, uno: str, otro: str) -> None:
    assert not entrada.resultado.startswith((uno, otro)), entrada.resultado


@then(parsers.re(r"el nombre es «(?P<nombre>[^»]+)»"))
def _el_nombre_es(entrada: Entrada, nombre: str) -> None:
    assert entrada.resultado == nombre, entrada.resultado


@then("el nombre está en NFC")
def _nombre_en_nfc(entrada: Entrada) -> None:
    assert unicodedata.is_normalized("NFC", entrada.resultado)


@then("el nombre no trae «/» ni «\\», no empieza con «.» y no tiene un punto ni un espacio antes de «.zip»")
def _nombre_seguro(entrada: Entrada) -> None:
    nombre = entrada.resultado
    assert "/" not in nombre and "\\" not in nombre and not nombre.startswith(".")
    assert nombre.endswith(".zip") and not nombre.removesuffix(".zip").endswith((".", " "))


@then(parsers.re(r"el nombre tiene (?P<largo>[0-9]+) caracteres \(propuesta\) antes de «\.zip» y empieza con «(?P<inicio>[^»]+)»"))
def _nombre_largo_cortado(entrada: Entrada, largo: str, inicio: str) -> None:
    base = entrada.resultado.removesuffix(".zip")
    assert len(base) == int(largo), len(base)
    assert base.startswith(inicio)


@then("el corte se hace después de pasar a mayúsculas")
def _corte_despues_de_mayusculas(entrada: Entrada) -> None:
    # 150 «ß» dan 300 «S» al pasar a mayúsculas, y el corte deja 95 después del código y el espacio. Si el corte fuera
    # antes, quedarían 95 «ß» que dan 190 «S», y el nombre pasaría de 100 caracteres.
    base = entrada.resultado.removesuffix(".zip")
    assert set(base.removeprefix(f"{entrada.codigo} ")) == {"S"} and len(base) == 100


@then(parsers.re(r"las entradas son «(?P<a>[^»]+)», «(?P<b>[^»]+)» y «(?P<c>[^»]+)», en ese orden"))
def _entradas_en_orden(entrada: Entrada, a: str, b: str, c: str) -> None:
    assert entrada.entradas == (a, b, c), entrada.entradas
