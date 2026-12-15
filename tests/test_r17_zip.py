"""US-110 (spec 012, T022). La función pura de las entradas del .zip y su armado en memoria, sin base.

Cubre lo que el .zip debe traer (rutas, orden, UTF-8, contenido) y lo que no debe traer (rutas absolutas, «..», caracteres
que una carpeta no admite, nombres repetidos, nombres de personas). Los escenarios en Gherkin viven en
tests/aceptacion/pasos/test_carpetas_del_zip_feature.py. Todos los datos son inventados.
"""

from __future__ import annotations

import random
import unicodedata
import zipfile
from io import BytesIO
from pathlib import Path

import pytest

from abet_carga.r17_zip import R17DeSeccion, armar_zip, nombre_del_zip, ruta_de_entrada

ARCHIVO = "R017_5643_701_2026-1_PROVISIONAL.xlsx"


def entrada(nombre: str = "Química General", seccion: str = "701", archivo: str = ARCHIVO, codigo: str = "5643",
            periodo: str = "2026-1") -> str:
    # El nombre de la asignatura ya no entra a la ruta, y los tests comprueban que no la cambia.
    return ruta_de_entrada(periodo, codigo, seccion, archivo)


def r17(seccion: str, contenido: bytes = b"x", nombre: str = "Química General") -> R17DeSeccion:
    return R17DeSeccion("2026-1", "5643", nombre, seccion, f"R017_5643_{seccion}_2026-1_PROVISIONAL.xlsx", contenido)


def test_la_ruta_lleva_solo_la_seccion_y_el_archivo() -> None:
    assert entrada() == f"701/{ARCHIVO}"
    ruta = entrada()
    assert not ruta.startswith(("2026-1/", "5643 ")) and ruta.count("/") == 1


def test_el_nombre_de_la_asignatura_ya_no_entra_a_la_ruta() -> None:
    assert entrada(nombre="Física / Química") == entrada(nombre="Otro curso") == f"701/{ARCHIVO}"


def test_el_nombre_del_zip_es_el_del_curso_en_mayusculas() -> None:
    assert nombre_del_zip("5643", "Química General") == "5643 QUÍMICA GENERAL.zip"
    assert nombre_del_zip("450002", "Principios de Ingeniería Sostenible") == "450002 PRINCIPIOS DE INGENIERÍA SOSTENIBLE.zip"


def test_el_nombre_del_zip_pasa_a_nfc() -> None:
    descompuesto = unicodedata.normalize("NFD", "Química General")
    assert descompuesto != "Química General"
    nombre = nombre_del_zip("5643", descompuesto)
    assert nombre == "5643 QUÍMICA GENERAL.zip" and unicodedata.is_normalized("NFC", nombre)


@pytest.mark.parametrize("nombre, esperado", [
    ("Física / Química", "9999 FÍSICA QUÍMICA.zip"),
    ("Ética: teoría y práctica", "9999 ÉTICA TEORÍA Y PRÁCTICA.zip"),
    ("¿Qué es *esto*?", "9999 ¿QUÉ ES ESTO.zip"),
    ("Curso con punto final.", "9999 CURSO CON PUNTO FINAL.zip"),
    ("../../salir", "9999 .. .. SALIR.zip"),
    ("Ingeniería de la Straße", "9999 INGENIERÍA DE LA STRASSE.zip"),
])
def test_el_nombre_del_zip_se_limpia_y_pasa_a_mayusculas(nombre: str, esperado: str) -> None:
    resultado = nombre_del_zip("9999", nombre)
    assert resultado == esperado
    assert "/" not in resultado and "\\" not in resultado and not resultado.startswith(".")
    assert not resultado.removesuffix(".zip").endswith((".", " "))


@pytest.mark.parametrize("caracter", list('/\\:*?"<>|') + ["\x00", "\x07", "\t", "\n", "\x7f"])
def test_cada_caracter_prohibido_se_cambia_por_un_espacio(caracter: str) -> None:
    assert nombre_del_zip("5643", f"Física{caracter}Química") == "5643 FÍSICA QUÍMICA.zip"


def test_los_espacios_repetidos_quedan_en_uno_y_los_de_los_bordes_se_quitan() -> None:
    assert nombre_del_zip("5643", "  Física   \t  Química  ") == "5643 FÍSICA QUÍMICA.zip"


@pytest.mark.parametrize("nombre, esperado", [
    ("Curso con puntos...", "5643 CURSO CON PUNTOS.zip"),
    ("Curso con espacio y punto . . ", "5643 CURSO CON ESPACIO Y PUNTO.zip"),
    ("..", "5643.zip"),
    ("", "5643.zip"),
    ("   ", "5643.zip"),
])
def test_el_nombre_del_zip_no_termina_en_punto_o_espacio_ni_queda_sin_codigo(nombre: str, esperado: str) -> None:
    assert nombre_del_zip("5643", nombre) == esperado


def test_el_nombre_largo_se_corta_a_100_caracteres_sin_cortar_el_codigo() -> None:
    nombre = nombre_del_zip("5643", "Ab" * 75)
    assert len(nombre.removesuffix(".zip")) == 100 and nombre.startswith("5643 AB")


def test_el_corte_se_hace_despues_de_pasar_a_mayusculas() -> None:
    nombre = nombre_del_zip("9999", "ß" * 150).removesuffix(".zip")
    assert len(nombre) == 100 and nombre.startswith("9999 SS") and set(nombre[5:]) == {"S"}


def test_el_corte_no_deja_un_espacio_ni_un_punto_al_final() -> None:
    assert nombre_del_zip("5643", "A" * 94 + " Zeta") == "5643 " + "A" * 94 + ".zip"
    assert nombre_del_zip("5643", "A" * 94 + "..B") == "5643 " + "A" * 94 + ".zip"


def test_un_nombre_con_marcas_combinadas_se_normaliza_antes_de_cortar() -> None:
    nombre = nombre_del_zip("5643", unicodedata.normalize("NFD", "é" * 150))
    assert len(nombre.removesuffix(".zip")) == 100 and unicodedata.is_normalized("NFC", nombre)


def test_el_nombre_del_zip_empieza_siempre_por_el_codigo() -> None:
    for nombre in ("ß" * 300, "Ab" * 200, "../../..", "\x00" * 5, ""):
        assert nombre_del_zip("450002", nombre).startswith("450002")


@pytest.mark.parametrize("codigo", ["56/43", "..", "", "5643 ", "56\x0043"])
def test_el_nombre_del_zip_rechaza_un_codigo_que_no_es_una_parte_segura(codigo: str) -> None:
    with pytest.raises(ValueError):
        nombre_del_zip(codigo, "Química General")


@pytest.mark.parametrize("campo, valor", [
    ("periodo", "../2026-1"), ("periodo", "2026/1"), ("periodo", ""),
    ("codigo", "56/43"), ("codigo", ".."), ("codigo", ""),
    ("seccion", "70/1"), ("seccion", "..\\"), ("seccion", ""),
    ("archivo", "../R017.xlsx"), ("archivo", "a/R017.xlsx"), ("archivo", "a\\R017.xlsx"), ("archivo", ""),
    ("archivo", ".."), ("archivo", "R017.xlsx\x00"),
])
def test_un_componente_que_no_es_una_sola_parte_segura_se_rechaza(campo: str, valor: str) -> None:
    datos = {"periodo": "2026-1", "codigo": "5643", "seccion": "701", "archivo": ARCHIVO}
    datos[campo] = valor
    with pytest.raises(ValueError):
        ruta_de_entrada(datos["periodo"], datos["codigo"], datos["seccion"], datos["archivo"])


def test_la_ruta_no_trae_correos_nombres_de_personas_ni_codigos_de_estudiantes() -> None:
    ruta = entrada()
    assert "@" not in ruta and "Profesor" not in ruta
    assert not any(parte.isdigit() and len(parte) == 8 for parte in ruta.replace("/", " ").split())
    assert "@" not in nombre_del_zip("5643", "Química General")


def test_el_zip_trae_las_entradas_en_orden_de_numero_de_seccion_sin_importar_el_orden_de_llegada() -> None:
    secciones = ["710", "702", "701", "1001", "9"]
    esperado = ["9", "701", "702", "710", "1001"]
    for _ in range(5):
        random.shuffle(secciones)
        with zipfile.ZipFile(BytesIO(armar_zip([r17(s) for s in secciones]))) as zf:
            assert [i.filename.split("/")[0] for i in zf.infolist()] == esperado


def test_dos_armados_traen_los_mismos_nombres_en_el_mismo_orden() -> None:
    primero, segundo = ([r17(s, b"a") for s in ("702", "701")], [r17(s, b"b") for s in ("701", "702")])
    with zipfile.ZipFile(BytesIO(armar_zip(primero))) as a, zipfile.ZipFile(BytesIO(armar_zip(segundo))) as b:
        assert a.namelist() == b.namelist()


def test_el_zip_conserva_el_contenido_de_cada_archivo_y_pasa_la_prueba_de_integridad() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip([r17("701", b"uno"), r17("702", b"dos" * 1000)]))) as zf:
        assert zf.testzip() is None
        assert zf.read(zf.namelist()[0]) == b"uno" and zf.read(zf.namelist()[1]) == b"dos" * 1000


def test_el_zip_marca_utf8_solo_si_una_entrada_trae_caracteres_fuera_de_ascii() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip([r17("701")]))) as zf:
        [info] = zf.infolist()
    assert info.filename.isascii() and not info.flag_bits & 0x800
    with zipfile.ZipFile(BytesIO(armar_zip([R17DeSeccion("2026-1", "5643", "Química", "701", "R017_Ñ.xlsx", b"x")]))) as zf:
        [info] = zf.infolist()
    assert info.filename == "701/R017_Ñ.xlsx" and info.flag_bits & 0x800


def test_el_zip_no_trae_carpeta_de_periodo_ni_de_curso() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip([r17("701"), r17("702")]))) as zf:
        assert all(n.count("/") == 1 and n.split("/")[0] in ("701", "702") for n in zf.namelist())


def test_el_zip_no_trae_entradas_de_directorio_ni_rutas_absolutas() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip([r17("701"), r17("702")]))) as zf:
        assert all(not n.endswith("/") and not n.startswith("/") and ".." not in n.split("/") for n in zf.namelist())


def test_dos_archivos_con_la_misma_ruta_se_rechazan() -> None:
    with pytest.raises(ValueError, match="repetida"):
        armar_zip([r17("701"), r17("701", b"otro")])


def test_un_zip_sin_archivos_se_rechaza_porque_la_ruta_responde_409_y_nunca_un_zip_vacio() -> None:
    with pytest.raises(ValueError, match="ning"):
        armar_zip([])


def test_el_armado_no_toca_el_disco(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    armar_zip([r17("701")])
    assert list(tmp_path.iterdir()) == []
