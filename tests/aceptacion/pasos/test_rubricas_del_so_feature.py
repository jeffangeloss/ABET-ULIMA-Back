"""Pasos de rubricas_del_so.feature (US-316 de la spec 024, T524 y T534), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta 19 (GET /api/resumen-curso/r17.zip con so), con las
entradas que lee zipfile del cuerpo, con los libros que abre openpyxl y con consultas a la base desechable del escenario, y los
esperados (las seis filas por PI, el aviso del LEAME, los nombres) están escritos a mano desde el .feature, nunca calculados con
abet_carga/rubrica.py. Los descriptores y las descripciones de los PI se leen de abet.rubrica_nivel y abet.pi con una consulta aparte.
El mundo es el de tests/cargas_de_prueba.mundo_999001_024() sobre la base «varias» del conftest, y el de Química es la variante
«quimica_plan» con las cargas de publicar_seccion_de_quimica(), como en test_descarga_del_zip_feature.py. Todo corre en el clúster
desechable de tests/cluster_desechable.py y nunca en localhost:5432. El .zip no se escribe en el disco.
"""

from __future__ import annotations

import io
import re
import sys
import unicodedata
import zipfile
from typing import Any

import openpyxl
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import r17_zip

Escenario = Any
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/024-entregables-por-so/aceptacion/rubricas_del_so.feature"
NIVELES = (-1, 1, 2, 3, 4, 5)
ENCABEZADO = ["SO", "PI", "Descripción del PI", "Nivel", "Descriptor"]
LEAME = "Las rúbricas de este SO todavía no están en el sistema. Suba aquí la rúbrica general y las específicas del curso."
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
CORREO = re.compile(r"[^@\s]+@[^@\s]+")


@scenario(FEATURE, "Ambiental trae el libro con los seis niveles de cada PI del SO")
def test_ambiental_trae_el_libro_con_los_seis_niveles_de_cada_pi_del_so() -> None:
    """US-316, FR-249, una vez por fila de Ejemplos."""


@scenario(FEATURE, "Un PI del SO sin filas en la rúbrica lleva «Sin rúbrica en el sistema»")
def test_un_pi_del_so_sin_filas_en_la_rubrica_lleva_sin_rubrica_en_el_sistema() -> None:
    """US-316, FR-250."""


@scenario(FEATURE, "Si ningún PI del SO tiene filas la carpeta trae un LEAME.txt y no un libro")
def test_si_ningun_pi_del_so_tiene_filas_la_carpeta_trae_un_leame_y_no_un_libro() -> None:
    """US-316, FR-250, D-119."""


@scenario(FEATURE, "El libro de la rúbrica no trae nombres, correos ni códigos")
def test_el_libro_de_la_rubrica_no_trae_nombres_correos_ni_codigos() -> None:
    """US-316, SC-152."""


@scenario(FEATURE, "El nombre del libro de la rúbrica lleva el SO y la entrada está en NFC")
def test_el_nombre_del_libro_de_la_rubrica_lleva_el_so_y_la_entrada_esta_en_nfc() -> None:
    """US-316, FR-249."""


# Ayudas

def _zip(ctx: Escenario) -> zipfile.ZipFile:
    assert ctx.respuesta is not None, "el escenario todavía no pidió nada"
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    return zipfile.ZipFile(io.BytesIO(ctx.respuesta.content))


def _libro(ctx: Escenario, ruta: str) -> openpyxl.Workbook:
    ctx.extras["entrada"] = ruta
    return openpyxl.load_workbook(io.BytesIO(_zip(ctx).read(ruta)))


def _filas(ctx: Escenario) -> list[list[Any]]:
    """Las filas de datos del último libro nombrado, sin el encabezado."""
    hoja = _libro(ctx, ctx.extras["entrada"])["Rúbrica general"]
    return [[c.value for c in fila] for fila in hoja.iter_rows(min_row=2)]


def _de_la_base(ctx: Escenario, pi: str) -> list[tuple[int, str, str]]:
    """(nivel, descriptor, descripción del PI) de AMB-2026 con una consulta aparte, ordenadas por nivel."""
    return [(int(n), d, p) for n, d, p in ctx.filas(
        "SELECT r.nivel, r.descriptor, p.descripcion FROM abet.rubrica_nivel r JOIN abet.pi p ON p.pi_id = r.pi_id"
        " JOIN abet.catalogo_version cv ON cv.catalogo_version_id = p.catalogo_version_id"
        " WHERE cv.codigo = 'AMB-2026' AND p.codigo = %s ORDER BY r.nivel", pi)]


def _pis(texto: str) -> list[str]:
    return re.findall(r"[0-9]\.[0-9]", texto)


# Dado

@given("que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2")
def _999001_mide(ctx: Escenario) -> None:
    ctx.crear_base("varias")
    ctx.extras["mundo"] = C.mundo_999001_024(ctx.api.dueno)
    assert ctx.filas(
        "SELECT p.codigo FROM abet.carga_columna cc JOIN abet.pi p ON p.pi_id = cc.pi_id JOIN abet.carga c ON c.carga_id = cc.carga_id"
        " JOIN abet.seccion s ON s.seccion_id = c.seccion_id JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id"
        " WHERE a.codigo = '999001' AND s.numero = '901' ORDER BY p.so_numero, p.numero") == [("4.1",), ("4.2",), ("5.1",), ("5.2",)]
    # La rúbrica de AMB-2026 trae sus seis niveles en cada PI que el .feature usa (V1_03).
    for pi in ("4.1", "4.2", "5.1", "5.2"):
        assert [n for n, _, _ in _de_la_base(ctx, pi)] == list(NIVELES), pi


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2")
def _tres_completas(ctx: Escenario) -> None:
    for numero in ("901", "902", "903"):
        carga = int(ctx.uno(
            "SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.asignatura a USING (asignatura_id)"
            " WHERE a.codigo = '999001' AND s.numero = %s AND c.estado = 'PUBLICADA'", numero))
        assert ctx.cuenta("mejora_declaracion", "carga_id = %s", carga) == 1, numero


@given("que el PI 4.2 de AMB-2026 no tiene filas en abet.rubrica_nivel en la base de prueba")
def _sin_rubrica_en_el_4_2(ctx: Escenario) -> None:
    ctx.api.dueno.execute(
        "DELETE FROM abet.rubrica_nivel WHERE pi_id = (SELECT p.pi_id FROM abet.pi p JOIN abet.catalogo_version cv"
        " ON cv.catalogo_version_id = p.catalogo_version_id WHERE cv.codigo = 'AMB-2026' AND p.codigo = '4.2')")
    assert _de_la_base(ctx, "4.2") == []
    assert len(_de_la_base(ctx, "4.1")) == 6


@given("una base desechable con la siembra de Química de 2026-1")
def _base_de_quimica(ctx: Escenario) -> None:
    ctx.crear_base("quimica_plan")
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"
    assert ctx.cuenta("carga") == 0, "la siembra de Química no trae cargas"
    # El PI 6.1 de IND-2026 no tiene filas en abet.rubrica_nivel (V1_12).
    assert ctx.uno("SELECT count(*) FROM abet.rubrica_nivel r JOIN abet.pi p ON p.pi_id = r.pi_id JOIN abet.catalogo_version cv"
                   " ON cv.catalogo_version_id = p.catalogo_version_id WHERE cv.codigo = 'IND-2026' AND p.codigo = '6.1'") == 0


@given("las secciones 701 a 704 de 5643 en 2026-1 con su R-17 listo")
def _701_a_704_listas(ctx: Escenario) -> None:
    for numero in ("701", "702", "703", "704"):
        carga = ctx.publicar_seccion_de_quimica(numero, (1, 2, 4, 3))
        C.declarar(ctx.api.dueno, carga)
        assert ctx.cuenta("mejora_declaracion", "carga_id = %s", carga) == 1


@given(parsers.re(r'que "(?P<correo>[^"]+)" declaró el análisis de (?P<asignatura>[0-9]+) en (?P<periodo>[0-9]{4}-[0-9])'))
def _declaro_el_analisis(ctx: Escenario, correo: str, asignatura: str, periodo: str) -> None:
    """La precondición de la enmienda del 2026-12-15 (FR-263): el análisis del curso vigente con la foto de hoy."""
    C.declarar_curso(ctx.api.dueno, periodo, asignatura, correo)
    assert ctx.cuenta("r18_declaracion") == 1


# Cuando

@when(parsers.re(r"(?P<correo>[a-z0-9.]+@example\.invalid) pide GET (?P<ruta>/api/resumen-curso/r17\.zip\?\S+)"))
def _pide_el_zip(ctx: Escenario, correo: str, ruta: str) -> None:
    ctx.respuesta = ctx.sesion(correo).get(ruta)


# Entonces: el libro

@then(parsers.re(r"la entrada «(?P<ruta>Rúbricas/RUBRICA_[^»]+\.xlsx)» abre con openpyxl y trae la hoja «Rúbrica general»"))
def _abre_el_libro(ctx: Escenario, ruta: str) -> None:
    assert "Rúbrica general" in _libro(ctx, ruta).sheetnames


@then("su fila 1 dice «SO», «PI», «Descripción del PI», «Nivel» y «Descriptor» en las columnas A a E")
def _encabezado(ctx: Escenario) -> None:
    hoja = _libro(ctx, ctx.extras["entrada"])["Rúbrica general"]
    assert [hoja.cell(1, c).value for c in range(1, 6)] == ENCABEZADO
    assert hoja.max_column == 5


@then(parsers.re(r"trae 12 filas de datos, una por PI (?P<pis>[0-9. y]+) y por nivel -1, 1, 2, 3, 4 y 5, en ese orden, con la columna A en (?P<so>[0-9])"))
def _doce_filas(ctx: Escenario, pis: str, so: str) -> None:
    filas = _filas(ctx)
    assert [(f[1], f[3]) for f in filas] == [(pi, n) for pi in _pis(pis) for n in NIVELES]
    assert len(filas) == 12 and all(f[0] == int(so) for f in filas)


@then("el descriptor de cada fila es el de abet.rubrica_nivel del PI y el nivel, y la descripción del PI es la de abet.pi")
def _descriptores(ctx: Escenario) -> None:
    filas = _filas(ctx)
    for pi in sorted({f[1] for f in filas}):
        esperado = _de_la_base(ctx, pi)
        assert len(esperado) == 6
        assert [(f[3], f[4], f[2]) for f in filas if f[1] == pi] == esperado, pi


@then(parsers.re(r"ninguna fila trae un PI (?P<ausentes>[0-9]\.[0-9] o [0-9]\.[0-9])"))
def _sin_pi_ajenos(ctx: Escenario, ausentes: str) -> None:
    assert not {f[1] for f in _filas(ctx)} & set(_pis(ausentes))


@then("ninguna celda del libro es una fórmula")
def _sin_formulas(ctx: Escenario) -> None:
    libro = _libro(ctx, ctx.extras["entrada"])
    assert all(c.data_type != "f" for hoja in libro.worksheets for fila in hoja.iter_rows() for c in fila)


# Entonces: un PI sin filas

@then(parsers.re(r"la entrada «(?P<ruta>Rúbricas/RUBRICA_[^»]+\.xlsx)» trae 7 filas de datos: 6 del PI 4\.1, una por nivel, y 1 del PI 4\.2"))
def _siete_filas(ctx: Escenario, ruta: str) -> None:
    ctx.extras["entrada"] = ruta
    filas = _filas(ctx)
    assert [(f[1], f[3]) for f in filas] == [("4.1", n) for n in NIVELES] + [("4.2", None)]


@then("la fila del PI 4.2 trae la columna Nivel vacía y la columna Descriptor con «Sin rúbrica en el sistema»")
def _fila_de_aviso(ctx: Escenario) -> None:
    [fila] = [f for f in _filas(ctx) if f[1] == "4.2"]
    assert fila[0] == 4 and fila[3] is None and fila[4] == "Sin rúbrica en el sistema"


@then("el .zip no trae «Rúbricas/LEAME.txt»")
def _sin_leame(ctx: Escenario) -> None:
    assert "Rúbricas/LEAME.txt" not in _zip(ctx).namelist()


# Entonces: el LEAME

@then("la carpeta «Rúbricas» del .zip trae solo «Rúbricas/LEAME.txt»")
def _solo_el_leame(ctx: Escenario) -> None:
    assert [n for n in _zip(ctx).namelist() if n.startswith("Rúbricas/")] == ["Rúbricas/LEAME.txt"]


@then(parsers.re(r"la entrada «Rúbricas/LEAME\.txt» dice «(?P<texto>[^»]+)»"))
def _leame_dice(ctx: Escenario, texto: str) -> None:
    assert texto == LEAME
    assert _zip(ctx).read("Rúbricas/LEAME.txt").decode("utf-8-sig") == LEAME


@then("la entrada «Rúbricas/LEAME.txt» empieza con los bytes EF BB BF y se decodifica como UTF-8")
def _leame_con_bom(ctx: Escenario) -> None:
    contenido = _zip(ctx).read("Rúbricas/LEAME.txt")
    assert contenido[:3] == bytes.fromhex("EFBBBF")
    assert contenido.decode("utf-8").startswith("﻿")


@then("el .zip no trae ninguna entrada que empiece con «Rúbricas/RUBRICA_»")
def _sin_libro_de_rubrica(ctx: Escenario) -> None:
    assert not [n for n in _zip(ctx).namelist() if n.startswith("Rúbricas/RUBRICA_")]


# Entonces: sin personas

@then(parsers.re(r"la entrada «(?P<ruta>Rúbricas/RUBRICA_[^»]+\.xlsx)» no trae en ninguna celda un correo, un número de ocho cifras ni «Profesor Inventado»"))
def _sin_datos_de_personas(ctx: Escenario, ruta: str) -> None:
    libro = _libro(ctx, ruta)
    celdas = [str(c.value) for hoja in libro.worksheets for fila in hoja.iter_rows() for c in fila if c.value is not None]
    assert celdas
    for texto in celdas:
        assert not CORREO.search(texto) and not OCHO_CIFRAS.search(texto) and "Profesor Inventado" not in texto, texto


@then("el libro no trae ninguna hoja distinta de «Rúbrica general» ni ninguna celda con el nombre de una sección o de una cuenta")
def _sin_secciones_ni_cuentas(ctx: Escenario) -> None:
    libro = _libro(ctx, ctx.extras["entrada"])
    assert libro.sheetnames == ["Rúbrica general"]
    cuentas = [f[0] for f in ctx.filas("SELECT correo FROM acceso.usuario_autorizado")]
    for fila in libro["Rúbrica general"].iter_rows():
        for c in fila:
            texto = str(c.value or "")
            assert not re.search(r"[Ss]ecci[oó]n\s+9[0-9]{2}\b", texto) and not any(correo in texto for correo in cuentas), texto


@then("el libro lleva en sus propiedades el nombre del sistema como autor y no el de una persona")
def _autor(ctx: Escenario) -> None:
    propiedades = _libro(ctx, ctx.extras["entrada"]).properties
    assert propiedades.creator == "ABET_SIS_MED" and propiedades.lastModifiedBy == "ABET_SIS_MED"


# Entonces: el nombre

@then(parsers.re(r"el nombre de la entrada de la rúbrica es «(?P<ruta>Rúbricas/RUBRICA_[^»]+\.xlsx)» y está en NFC"))
def _nombre_nfc(ctx: Escenario, ruta: str) -> None:
    rubricas = [n for n in _zip(ctx).namelist() if n.startswith("Rúbricas/")]
    assert rubricas == [ruta]
    assert unicodedata.is_normalized("NFC", rubricas[0])


@then("el nombre de la carpeta pasa por _parte_segura sin ser rechazado")
def _carpeta_segura(ctx: Escenario) -> None:
    assert r17_zip._parte_segura("carpeta", "Rúbricas") == "Rúbricas"
    assert r17_zip.ruta_en_carpeta("Rúbricas", "RUBRICA_999001_2026-2_SO4.xlsx") == "Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx"
