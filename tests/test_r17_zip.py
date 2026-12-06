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

from abet_carga.r17_zip import R17DeSeccion, armar_zip, ruta_de_entrada

ARCHIVO = "R017_5643_701_2026-1_PROVISIONAL.xlsx"


def entrada(nombre: str = "Química General", seccion: str = "701", archivo: str = ARCHIVO, codigo: str = "5643",
            periodo: str = "2026-1") -> str:
    return ruta_de_entrada(periodo, codigo, nombre, seccion, archivo)


def r17(seccion: str, contenido: bytes = b"x", nombre: str = "Química General") -> R17DeSeccion:
    return R17DeSeccion("2026-1", "5643", nombre, seccion, f"R017_5643_{seccion}_2026-1_PROVISIONAL.xlsx", contenido)


def test_la_ruta_lleva_periodo_curso_seccion_y_archivo() -> None:
    assert entrada() == f"2026-1/5643 Química General/Sección 701/{ARCHIVO}"


def test_el_nombre_de_la_asignatura_pasa_a_nfc() -> None:
    descompuesto = unicodedata.normalize("NFD", "Química General")
    assert descompuesto != "Química General"
    ruta = entrada(nombre=descompuesto)
    assert ruta == f"2026-1/5643 Química General/Sección 701/{ARCHIVO}"
    assert unicodedata.is_normalized("NFC", ruta)


@pytest.mark.parametrize("caracter", list('/\\:*?"<>|') + ["\x00", "\x07", "\t", "\n", "\x7f"])
def test_cada_caracter_prohibido_se_cambia_por_un_espacio(caracter: str) -> None:
    ruta = entrada(nombre=f"Física{caracter}Química")
    assert ruta.split("/")[1] == "5643 Física Química"
    assert len(ruta.split("/")) == 4 and "\\" not in ruta


def test_los_espacios_repetidos_quedan_en_uno_y_los_de_los_bordes_se_quitan() -> None:
    assert entrada(nombre="  Física   \t  Química  ").split("/")[1] == "5643 Física Química"


@pytest.mark.parametrize("nombre, carpeta", [
    ("Curso con punto final.", "5643 Curso con punto final"),
    ("Curso con puntos...", "5643 Curso con puntos"),
    ("Curso con espacio y punto . . ", "5643 Curso con espacio y punto"),
    ("../../salir", "5643 .. .. salir"),
    ("..", "5643"),
    ("", "5643"),
    ("   ", "5643"),
])
def test_ninguna_carpeta_termina_en_punto_o_espacio_ni_queda_vacia(nombre: str, carpeta: str) -> None:
    ruta = entrada(nombre=nombre)
    assert ruta.split("/")[1] == carpeta
    assert all(parte not in ("", ".", "..") and not parte.endswith((".", " ")) for parte in ruta.split("/")[:-1])


def test_el_nombre_largo_se_corta_a_100_caracteres_sin_cortar_el_codigo() -> None:
    carpeta = entrada(nombre="Ab" * 75).split("/")[1]
    assert len(carpeta) == 100 and carpeta.startswith("5643 Ab")


def test_el_corte_no_deja_un_espacio_ni_un_punto_al_final() -> None:
    # El carácter 100 de la carpeta cae justo en el espacio que sigue a una palabra.
    nombre = "A" * 94 + " Zeta"
    carpeta = entrada(nombre=nombre).split("/")[1]
    assert carpeta == "5643 " + "A" * 94
    punto = entrada(nombre="A" * 94 + "..B").split("/")[1]
    assert punto == "5643 " + "A" * 94, punto  # el corte deja el primer punto al final y se quita


def test_un_nombre_con_marcas_combinadas_se_normaliza_antes_de_cortar() -> None:
    carpeta = entrada(nombre=unicodedata.normalize("NFD", "é" * 150)).split("/")[1]
    assert len(carpeta) == 100 and unicodedata.is_normalized("NFC", carpeta)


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
        ruta_de_entrada(datos["periodo"], datos["codigo"], "Química General", datos["seccion"], datos["archivo"])


def test_la_ruta_no_trae_correos_nombres_de_personas_ni_codigos_de_estudiantes() -> None:
    ruta = entrada()
    assert "@" not in ruta and "Profesor" not in ruta
    assert not any(parte.isdigit() and len(parte) == 8 for parte in ruta.replace("/", " ").split())


def test_el_zip_trae_las_entradas_en_orden_de_numero_de_seccion_sin_importar_el_orden_de_llegada() -> None:
    secciones = ["710", "702", "701", "1001", "9"]
    esperado = ["9", "701", "702", "710", "1001"]
    for _ in range(5):
        random.shuffle(secciones)
        with zipfile.ZipFile(BytesIO(armar_zip([r17(s) for s in secciones]))) as zf:
            assert [i.filename.split("/")[2] for i in zf.infolist()] == [f"Sección {s}" for s in esperado]


def test_dos_armados_traen_los_mismos_nombres_en_el_mismo_orden() -> None:
    primero, segundo = ([r17(s, b"a") for s in ("702", "701")], [r17(s, b"b") for s in ("701", "702")])
    with zipfile.ZipFile(BytesIO(armar_zip(primero))) as a, zipfile.ZipFile(BytesIO(armar_zip(segundo))) as b:
        assert a.namelist() == b.namelist()


def test_el_zip_conserva_el_contenido_de_cada_archivo_y_pasa_la_prueba_de_integridad() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip([r17("701", b"uno"), r17("702", b"dos" * 1000)]))) as zf:
        assert zf.testzip() is None
        assert zf.read(zf.namelist()[0]) == b"uno" and zf.read(zf.namelist()[1]) == b"dos" * 1000


def test_zipfile_marca_utf8_en_los_nombres_con_tilde() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip([r17("701")]))) as zf:
        [info] = zf.infolist()
    assert info.flag_bits & 0x800 and info.filename.startswith("2026-1/5643 Química General/Sección 701/")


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
