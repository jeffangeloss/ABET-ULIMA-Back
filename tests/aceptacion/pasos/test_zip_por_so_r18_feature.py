"""Pasos de zip_por_so_r18.feature (US-315 de la spec 024), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta 19 (GET /api/resumen-curso/r17.zip), con las entradas que
lee zipfile del cuerpo, con el libro del R-18 que abre openpyxl, con el registro de abet.api o con la base desechable del escenario, y
los esperados están escritos a mano desde el .feature. Los pasos y las ayudas compartidos con r18_por_so.feature viven en
pasos_entregables_r18_024.py.
"""

from __future__ import annotations

from typing import Any

from pytest_bdd import parsers, scenario, then

from .pasos_entregables_r18_024 import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_entregables_r18_024 import (
    CARPETA_R18,
    HOJA_CONSTANCIA,
    HOJA_I,
    comprobar_los_bloques,
    entradas_de,
    la_entrada_del_r18,
    libro_de,
    pedir_el_r18,
    pis_de,
    secciones_de_la_constancia,
    valores,
    zip_de_la_respuesta,
)

Escenario = Any
FEATURE = "specs/024-entregables-por-so/aceptacion/zip_por_so_r18.feature"
TODOS_LOS_PI = ["4.1", "4.2", "5.1", "5.2"]


@scenario(FEATURE, "Con el análisis vigente el .zip del SO trae el R-18 del SO")
def test_con_el_analisis_vigente_el_zip_del_so_trae_el_r_18_del_so() -> None:
    """US-315."""


@scenario(FEATURE, "Sin R-18 posible el .zip sale con los R-17 y la cabecera dice el motivo")
def test_sin_r_18_posible_el_zip_sale_con_los_r_17_y_la_cabecera_dice_el_motivo() -> None:
    """US-315."""


@scenario(FEATURE, "El R-18 se arma con todas las secciones del curso aunque una quede omitida del .zip")
def test_el_r_18_se_arma_con_todas_las_secciones_del_curso_aunque_una_quede_omitida_del_zip() -> None:
    """US-315."""


@scenario(FEATURE, "Una sección omitida por su R-17 pendiente impide el R-18 aunque las incluidas estén completas")
def test_una_seccion_omitida_por_su_r_17_pendiente_impide_el_r_18_aunque_las_incluidas_esten_completas() -> None:
    """US-315."""


@scenario(FEATURE, "El registro del .zip dice r18= con INCLUIDO o con el código")
def test_el_registro_del_zip_dice_r18_con_incluido_o_con_el_codigo() -> None:
    """US-315."""


@scenario(FEATURE, "El .zip con R-18 se arma en una sola transacción de solo lectura")
def test_el_zip_con_r_18_se_arma_en_una_sola_transaccion_de_solo_lectura() -> None:
    """US-315."""


@then(parsers.re(r"la cabecera X-ABET-R18 es (?P<codigo>[A-Z0-9_]+)"))
def entonces_cabecera_r18(ctx: Escenario, codigo: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["x-abet-r18"] == codigo


@then(parsers.re(r"las entradas del \.zip son, en este orden, (?P<texto>«.+»)"))
def entonces_entradas_en_orden(ctx: Escenario, texto: str) -> None:
    nombres = zip_de_la_respuesta(ctx).namelist()
    esperadas = entradas_de(texto)
    assert len(esperadas) == 7
    assert nombres == esperadas, nombres


@then(parsers.re(r"las entradas de R-17 del \.zip son (?P<texto>«.+»), en ese orden"))
def entonces_entradas_de_r17(ctx: Escenario, texto: str) -> None:
    nombres = [n for n in zip_de_la_respuesta(ctx).namelist() if n[:3].isdigit()]
    assert nombres == entradas_de(texto), nombres


@then(parsers.re(r"la entrada del R-18 abre con openpyxl y trae en sus celdas los mismos valores que el R-18 de la ruta 22 con so=(?P<so>[0-9]+) del mismo curso"))
def entonces_entrada_igual_a_la_ruta_22(ctx: Escenario, so: str) -> None:
    de_la_entrada = valores(libro_de(la_entrada_del_r18(ctx)))
    de_la_ruta_22 = valores(libro_de(pedir_el_r18(ctx, so)))
    assert list(de_la_entrada) == ["I_y_II", "III_y_IV", "Resumen por categorías", "Constancia"]
    assert de_la_entrada == de_la_ruta_22


@then(parsers.re(r"la hoja «I_y_II» de esa entrada trae solo los bloques de los PI (?P<pis>[0-9.]+ y [0-9.]+)"))
def entonces_bloques_de_la_entrada(ctx: Escenario, pis: str) -> None:
    presentes = pis_de(pis)
    comprobar_los_bloques(libro_de(la_entrada_del_r18(ctx)), presentes, [pi for pi in TODOS_LOS_PI if pi not in presentes])
    assert HOJA_I in libro_de(la_entrada_del_r18(ctx)).sheetnames


@then(parsers.re(r"el \.zip no trae entradas que empiecen con «(?P<prefijo>[^»]+)»"))
def entonces_sin_entradas_con_prefijo(ctx: Escenario, prefijo: str) -> None:
    assert prefijo == f"{CARPETA_R18}/"
    nombres = zip_de_la_respuesta(ctx).namelist()
    assert not [n for n in nombres if n.startswith(prefijo)], nombres


@then(parsers.re(r"el \.zip trae (?P<texto>«[^»]+», «[^»]+» y «[^»]+»)"))
def entonces_zip_trae(ctx: Escenario, texto: str) -> None:
    nombres = zip_de_la_respuesta(ctx).namelist()
    esperadas = entradas_de(texto)
    assert len(esperadas) == 3 and set(esperadas) <= set(nombres), nombres


@then("la hoja «Constancia» de la entrada del R-18 lista las secciones 901, 902 y 903")
def entonces_constancia_de_la_entrada(ctx: Escenario) -> None:
    libro = libro_de(la_entrada_del_r18(ctx))
    assert HOJA_CONSTANCIA in libro.sheetnames
    assert secciones_de_la_constancia(libro) == ["901", "902", "903"]
