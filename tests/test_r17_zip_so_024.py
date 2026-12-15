"""El nombre y el armado del .zip por SO (T523 de la spec 024, US-313, FR-236 a FR-240).

Funciones puras, sin base ni disco. Los esperados están escritos a mano desde zip_por_so.feature.
"""

from __future__ import annotations

import random
import unicodedata
import zipfile
from io import BytesIO
from pathlib import Path

import pytest

from abet_carga import r17_zip
from abet_carga.r17_zip import (
    CARPETA_ENCUESTA,
    CARPETA_PLAN,
    CARPETA_R18,
    CARPETA_RUBRICAS,
    armar_zip,
    nombre_del_zip,
)


@pytest.mark.parametrize(("constante", "valor"), [
    (CARPETA_R18, "Reporte de Nivel de Cumplimiento del SO (R18)"), (CARPETA_RUBRICAS, "Rúbricas"),
    (CARPETA_ENCUESTA, "Encuesta de Percepción del SO de la Asignatura"), (CARPETA_PLAN, "Plan de Mejora (si se requiere)")])
def test_fr_239_las_cuatro_carpetas_son_constantes_en_nfc_y_pasan_por_parte_segura(constante: str, valor: str) -> None:
    assert constante == valor and unicodedata.is_normalized("NFC", constante)
    assert r17_zip._parte_segura("carpeta", constante) == valor


def test_fr_240_las_carpetas_con_aviso_son_la_encuesta_y_el_plan_en_ese_orden() -> None:
    assert [carpeta for carpeta, _ in r17_zip.CARPETAS_CON_AVISO] == [CARPETA_ENCUESTA, CARPETA_PLAN]


def test_fr_240_cada_aviso_dice_su_uso_y_va_en_utf8_con_bom() -> None:
    avisos = dict(r17_zip.avisos())
    assert list(avisos) == [f"{CARPETA_ENCUESTA}/LEAME.txt", f"{CARPETA_PLAN}/LEAME.txt"]
    esperados = {
        f"{CARPETA_ENCUESTA}/LEAME.txt": "Esta carpeta es para la encuesta de percepción del SO de la asignatura. "
                                         "Blackboard no crea carpetas vacías, por eso viene con este archivo. Puede borrarlo.",
        f"{CARPETA_PLAN}/LEAME.txt": "Esta carpeta es para el plan de mejora, si se requiere. "
                                    "Blackboard no crea carpetas vacías, por eso viene con este archivo. Puede borrarlo."}
    for ruta, contenido in avisos.items():
        assert contenido.startswith(b"\xef\xbb\xbf") and contenido.decode("utf-8-sig") == esperados[ruta]
        assert contenido.count(b"\xef\xbb\xbf") == 1


def test_fr_240_con_la_lista_vacia_no_hay_avisos(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r17_zip, "CARPETAS_CON_AVISO", ())
    assert r17_zip.avisos() == []


def test_fr_250_el_leame_de_rubricas_dice_que_todavia_no_estan_en_el_sistema() -> None:
    ruta, contenido = r17_zip.leame_de_rubricas()
    assert ruta == "Rúbricas/LEAME.txt"
    assert contenido.decode("utf-8-sig") == ("Las rúbricas de este SO todavía no están en el sistema. "
                                            "Suba aquí la rúbrica general y las específicas del curso.")
    assert contenido.startswith(b"\xef\xbb\xbf")


@pytest.mark.parametrize("so", [4, 12, 20])
def test_fr_236_un_nombre_largo_se_corta_sin_perder_el_codigo_ni_el_so(so: int) -> None:
    nombre = nombre_del_zip("9999", "ß" * 150, so)
    base = nombre.removesuffix(".zip")
    assert len(base) == 100 and base.startswith("9999 SS") and base.endswith(f" (SO {so})")
    # El corte se hace después de pasar a mayúsculas: la base de «ß» llena el resto con «SS», sin media «S» antes del sufijo.
    assert set(base[5:-len(f" (SO {so})")]) == {"S"}


def test_fr_236_el_corte_que_cae_en_un_espacio_lo_quita_antes_de_sumar_el_so() -> None:
    nombre = nombre_del_zip("9999", "X" * 87 + " " + "Y" * 50, 4)
    base = nombre.removesuffix(".zip")
    assert len(base) == 99 and base.startswith("9999 XXX") and base.endswith("X (SO 4)")
    assert not base.removesuffix(" (SO 4)").endswith((" ", "."))


@pytest.mark.parametrize(("nombre", "esperado"), [
    ("Física / Química", "9999 FÍSICA QUÍMICA (SO 4).zip"), ("Curso con punto final.", "9999 CURSO CON PUNTO FINAL (SO 4).zip"),
    ("../../salir", "9999 .. .. SALIR (SO 4).zip")])
def test_fr_236_el_nombre_con_so_se_limpia_como_el_de_hoy(nombre: str, esperado: str) -> None:
    assert nombre_del_zip("9999", nombre, 4) == esperado


def test_fr_236_sin_so_el_nombre_es_el_de_hoy() -> None:
    assert nombre_del_zip("5643", "Química General") == "5643 QUÍMICA GENERAL.zip"
    assert nombre_del_zip("5643", "Química General", None) == "5643 QUÍMICA GENERAL.zip"
    assert nombre_del_zip("5643", "Química General", 6) == "5643 QUÍMICA GENERAL (SO 6).zip"


def _entradas() -> list[tuple[str, bytes]]:
    return [("1001/R017_9999_1001_2026-1_SO4.xlsx", b"c"), ("9/R017_9999_9_2026-1_SO4.xlsx", b"a"),
            ("701/R017_9999_701_2026-1_SO4.xlsx", b"b"),
            (f"{CARPETA_PLAN}/LEAME.txt", b"p"), (f"{CARPETA_ENCUESTA}/LEAME.txt", b"e"),
            (f"{CARPETA_RUBRICAS}/RUBRICA_9999_2026-1_SO4.xlsx", b"r"),
            (f"{CARPETA_R18}/R018_9999_2026-1_SO4.xlsx", b"x")]


def test_fr_238_las_secciones_van_primero_en_orden_de_numero_y_despues_el_r18_la_rubrica_y_los_avisos() -> None:
    esperado = ["9/R017_9999_9_2026-1_SO4.xlsx", "701/R017_9999_701_2026-1_SO4.xlsx", "1001/R017_9999_1001_2026-1_SO4.xlsx",
                "Reporte de Nivel de Cumplimiento del SO (R18)/R018_9999_2026-1_SO4.xlsx",
                "Rúbricas/RUBRICA_9999_2026-1_SO4.xlsx", "Encuesta de Percepción del SO de la Asignatura/LEAME.txt",
                "Plan de Mejora (si se requiere)/LEAME.txt"]
    entradas = _entradas()
    for _ in range(10):
        random.shuffle(entradas)
        with zipfile.ZipFile(BytesIO(armar_zip(entradas))) as zf:
            assert zf.namelist() == esperado
            assert not any(n.endswith("/") for n in zf.namelist()) and zf.testzip() is None


def test_fr_238_el_contenido_de_cada_entrada_se_conserva() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip(_entradas()))) as zf:
        assert [zf.read(n) for n in zf.namelist()] == [b"a", b"b", b"c", b"x", b"r", b"e", b"p"]


def test_fr_238_una_ruta_repetida_rechaza_el_armado() -> None:
    with pytest.raises(ValueError, match="repetida"):
        armar_zip([("701/R017_9999_701_2026-1_SO4.xlsx", b"a"), ("701/R017_9999_701_2026-1_SO4.xlsx", b"b")])


@pytest.mark.parametrize("ruta", ["", "../x.xlsx", "701/../x.xlsx", "/701/x.xlsx", "701//x.xlsx", "701/x.xlsx/", "701\\x.xlsx",
                                  "701/ x.xlsx", "701/x.", "solo.xlsx", "a/b/c.xlsx"])
def test_fr_238_una_ruta_que_no_es_carpeta_y_archivo_seguros_rechaza_el_armado(ruta: str) -> None:
    with pytest.raises(ValueError):
        armar_zip([(ruta, b"x")])


def test_fr_238_sin_entradas_no_hay_zip() -> None:
    with pytest.raises(ValueError, match="ning"):
        armar_zip([])


def test_fr_238_el_armado_acepta_tambien_los_r17_de_la_012_y_no_toca_el_disco(tmp_path: Path,
                                                                             monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    r17 = r17_zip.R17DeSeccion("2026-1", "5643", "Química General", "701", "R017_5643_701_2026-1.xlsx", b"x")
    with zipfile.ZipFile(BytesIO(armar_zip([r17]))) as zf:
        assert zf.namelist() == ["701/R017_5643_701_2026-1.xlsx"]
    assert list(tmp_path.iterdir()) == []


def test_fr_238_un_nombre_con_tilde_marca_utf8_y_uno_ascii_no() -> None:
    with zipfile.ZipFile(BytesIO(armar_zip([(f"{CARPETA_RUBRICAS}/LEAME.txt", b"x"), ("701/a.xlsx", b"y")]))) as zf:
        banderas = {i.filename: bool(i.flag_bits & 0x800) for i in zf.infolist()}
    assert banderas == {"701/a.xlsx": False, f"{CARPETA_RUBRICAS}/LEAME.txt": True}
