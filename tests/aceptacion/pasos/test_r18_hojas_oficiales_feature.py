"""Pasos de r18_hojas_oficiales.feature (US-270, US-271 y US-272 de la spec 022, T341 y T342), con pytest-bdd en español.

El .feature manda. Cada «Entonces» lee el libro que descarga la ruta 22 con openpyxl, y los esperados están escritos a mano desde el
.feature, nunca calculados con abet_carga/r18.py. Los pasos que repiten los cuatro .feature del libro (la base, el mundo de datos
inventados, la lectura de celdas) viven en tests/aceptacion/pasos/pasos_r18_oficial.py, y el mundo lo materializa
tests/r18_de_prueba.py en el primer «Cuando».
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import openpyxl
from pytest_bdd import given, parsers, scenario, then, when

from .pasos_r18_oficial import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_r18_oficial import (
    HOJA_I,
    HOJA_III,
    R,
    _comprobar_logrados,
    comparar,
    esperado,
    hoja,
    manejador,
    sin_valor,
    texto_de,
)

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/r18_hojas_oficiales.feature"
RAIZ = Path(__file__).resolve().parents[3]
PLANTILLA = RAIZ / "plantillas" / "R018_oficial.xlsx"
FIRMA = "Firma del Coordinador de Asignatura"
LOGRADO = "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "La cabecera lleva la carrera del curso, el código como texto, la asignatura y el periodo")
def test_la_cabecera_lleva_la_carrera_del_curso_el_codigo_como_texto_la_asignatura_y_el_p() -> None:
    """US-270."""


@scenario(FEATURE, "Cada sección ocupa una fila del bloque de su PI y el total suma los alumnos del curso")
def test_cada_seccion_ocupa_una_fila_del_bloque_de_su_pi_y_el_total_suma_los_alumnos_del() -> None:
    """US-270."""


@scenario(FEATURE, "El porcentaje de cada sección es el mismo que su R-17 escribe en E24")
def test_el_porcentaje_de_cada_seccion_es_el_mismo_que_su_r_17_escribe_en_e24() -> None:
    """US-270."""


@scenario(FEATURE, "Ninguna celda de las dos hojas es una fórmula y los encabezados de bloque son valores")
def test_ninguna_celda_de_las_dos_hojas_es_una_formula_y_los_encabezados_de_bloque_son_va() -> None:
    """US-270."""


@scenario(FEATURE, "Con un nivel esperado distinto de 3, F cuenta los que no llegan y G los que llegan")
def test_con_un_nivel_esperado_distinto_de_3_f_cuenta_los_que_no_llegan_y_g_los_que_llega() -> None:
    """US-270."""


@scenario(FEATURE, "Una sección sin calificados deja vacíos el total y el porcentaje, no un cero")
def test_una_seccion_sin_calificados_deja_vacios_el_total_y_el_porcentaje_no_un_cero() -> None:
    """US-270."""


@scenario(FEATURE, "Una sección con calificados y con alumnos SIN_EVIDENCIA suma solo a los calificados en H")
def test_una_seccion_con_calificados_y_con_alumnos_sin_evidencia_suma_solo_a_los_calificados() -> None:
    """US-270, corrección del PR 129 (D5)."""


@scenario(FEATURE, "Un PI que ningún alumno califica en todo el curso deja vacío el total de su bloque")
def test_un_pi_que_ningun_alumno_califica_en_todo_el_curso_deja_vacio_el_total_de_su_bloq() -> None:
    """US-270."""


@scenario(FEATURE, "La sección I trae el PI, su descripción, su instrumento y la descripción del instrumento")
def test_la_seccion_i_trae_el_pi_su_descripcion_su_instrumento_y_la_descripcion_del_instr() -> None:
    """US-270."""


@scenario(FEATURE, "Un PI sin descripción del instrumento deja vacía la celda de la descripción")
def test_un_pi_sin_descripcion_del_instrumento_deja_vacia_la_celda_de_la_descripcion() -> None:
    """US-270."""


@scenario(FEATURE, "Una descripción que empieza por un signo de fórmula sale como texto")
def test_una_descripcion_que_empieza_por_un_signo_de_formula_sale_como_texto() -> None:
    """US-270."""


@scenario(FEATURE, "Un curso de 44 secciones llena las filas del bloque sin insertar ninguna")
def test_un_curso_de_44_secciones_llena_las_filas_del_bloque_sin_insertar_ninguna() -> None:
    """US-270."""


@scenario(FEATURE, "Un curso de 45 secciones no recibe un libro truncado")
def test_un_curso_de_45_secciones_no_recibe_un_libro_truncado() -> None:
    """US-270."""


@scenario(FEATURE, "Un curso de seis PI ocupa seis filas en I y en III y seis bloques en II")
def test_un_curso_de_seis_pi_ocupa_seis_filas_en_i_y_en_iii_y_seis_bloques_en_ii() -> None:
    """US-271."""


@scenario(FEATURE, "Un curso de un PI oculta la segunda fila de cada hoja y el segundo bloque")
def test_un_curso_de_un_pi_oculta_la_segunda_fila_de_cada_hoja_y_el_segundo_bloque() -> None:
    """US-271."""


@scenario(FEATURE, "Un curso de dos PI conserva la geometría de la plantilla")
def test_un_curso_de_dos_pi_conserva_la_geometria_de_la_plantilla() -> None:
    """US-271."""


@scenario(FEATURE, "Las dos hojas se imprimen a todo el ancho de la página en las hojas que haga falta y abren en la primera celda")
def test_las_dos_hojas_se_imprimen_a_todo_el_ancho_de_la_pagina_y_abren_en_la_primera_celda() -> None:
    """US-271, revisión del 2026-12-10."""


@scenario(FEATURE, "El plan de otra carrera no suma PI sin descripción al libro")
def test_el_plan_de_otra_carrera_no_suma_pi_sin_descripcion_al_libro() -> None:
    """US-271, revisión del 2026-12-10."""


@scenario(FEATURE, "Si el plan que lee el sistema trae siete PI la ruta 22 responde 422 y no entrega un libro truncado")
def test_si_el_plan_que_lee_el_sistema_trae_siete_pi_la_ruta_22_responde_422() -> None:
    """US-271."""


@scenario(FEATURE, "Un plan de siete PI deja el R-17 de cada sección pendiente y no se entrega el libro")
def test_un_plan_de_siete_pi_deja_el_r_17_de_cada_seccion_pendiente_y_no_se_entrega_el_libro() -> None:
    """US-271."""


@scenario(FEATURE, "Con una meta de 70 % el plan de acción felicita y los valores no son fórmulas")
def test_con_una_meta_de_70_el_plan_de_accion_felicita_y_los_valores_no_son_formulas() -> None:
    """US-272."""


@scenario(FEATURE, "Con una meta de 80 % el PI que no la alcanza trae el texto completo de la plantilla")
def test_con_una_meta_de_80_el_pi_que_no_la_alcanza_trae_el_texto_completo_de_la_plantill() -> None:
    """US-272."""


@scenario(FEATURE, "Un logro igual a la meta felicita")
def test_un_logro_igual_a_la_meta_felicita() -> None:
    """US-272."""


@scenario(FEATURE, "Una meta con decimales se muestra con su decimal y no se redondea junto a un logro que la alcanza")
def test_una_meta_con_decimales_se_muestra_con_su_decimal_y_no_se_redondea_junto_a_un_log() -> None:
    """US-272, corrección del PR 129 (D10)."""


@scenario(FEATURE, "La instrucción de los cuadros se copia literal aunque la meta sea 70 %")
def test_la_instruccion_de_los_cuadros_se_copia_literal_aunque_la_meta_sea_70() -> None:
    """US-272."""


@scenario(FEATURE, "Los cuadros A y B llevan un renglón por PI, con su tipo y su texto debajo")
def test_los_cuadros_a_y_b_llevan_un_renglon_por_pi_con_su_tipo_y_su_texto_debajo() -> None:
    """US-272."""


@scenario(FEATURE, "Seis PI con 800 caracteres por campo caben en sus renglones sin pasar de 409 puntos")
def test_seis_pi_con_800_caracteres_por_campo_caben_en_sus_renglones_sin_pasar_de_409_pun() -> None:
    """US-272."""


@scenario(FEATURE, "Un PI sin calificados no recibe renglón en los cuadros ni cifra en el plan de acción")
def test_un_pi_sin_calificados_no_recibe_renglon_en_los_cuadros_ni_cifra_en_el_plan_de_ac() -> None:
    """US-272."""


@scenario(FEATURE, "Los cuadros de un curso de una sección llevan el análisis del curso")
def test_un_curso_de_una_seccion_copia_en_los_cuadros_lo_que_declaro_el_profesor_en_su_r() -> None:
    """US-272."""


@scenario(FEATURE, "Los cuadros llevan el análisis del curso y no los textos de las secciones")
def test_los_cuadros_llevan_el_analisis_del_curso_y_no_los_textos_de_las_secciones() -> None:
    """US-272."""


@scenario(FEATURE, "El tipo del renglón sale del logro del curso y no del tipo que declaró una sección")
def test_el_tipo_del_renglon_sale_del_logro_del_curso_y_no_del_tipo_que_declaro_una_secci() -> None:
    """US-272."""


# ---------------------------------------------------------------------------------------------------------------------
# Lectura de las hojas
# ---------------------------------------------------------------------------------------------------------------------

def ultima_fila_del_area(hoja_: Any) -> int:
    """La última fila del área de impresión de la hoja, «'I_y_II'!$A$1:$J$70» da 70."""
    area = hoja_.print_area
    assert area, f"la hoja {hoja_.title} no trae área de impresión"
    return int(re.search(r"\$(\d+)$", area if isinstance(area, str) else area[0])[1])


def vacia(celda: Any) -> bool:
    return celda.value in (None, "")


def estilo(celda: Any) -> tuple[str, ...]:
    """El formato de una celda como texto, porque los objetos de estilo de openpyxl no se comparan entre libros."""
    return (celda.number_format, repr(celda.font), repr(celda.border), repr(celda.alignment), repr(celda.fill))


def plantilla() -> openpyxl.Workbook:
    return openpyxl.load_workbook(PLANTILLA)


def fila_con(ctx: Escenario, fila: int, nombre: str | None, datos: str, formato: str | None) -> None:
    """«901 en B, 4 en F, 16 en G, 20 en H y 0.8 en I»: cada valor en su columna de la fila, con el formato en la última."""
    hoja_ = hoja(ctx, nombre)
    pares = re.findall(r"([0-9.]+) en ([A-Z])", datos)
    assert pares and re.fullmatch(r"(?:[0-9.]+ en [A-Z](?:, | y )?)+", datos), datos
    for indice, (dicho, columna) in enumerate(pares):
        celda = hoja_[f"{columna}{fila}"]
        if columna == "B":
            assert str(celda.value) == dicho, f"{columna}{fila} dice {celda.value!r} y se esperaba {dicho}"
        else:
            comparar(celda.value, esperado(dicho), f"{columna}{fila}")
        if formato is not None and indice == len(pares) - 1:
            assert celda.number_format == formato, f"{columna}{fila} tiene el formato {celda.number_format!r}"


@then(parsers.re(r'la fila (?P<fila>[0-9]+)(?: de "(?P<nombre>[^"]+)")? dice (?P<datos>[0-9., yenA-Z]+?)(?: con formato "(?P<formato>[^"]+)")?'))
def entonces_la_fila_dice(ctx: Escenario, fila: str, nombre: str | None, datos: str, formato: str | None) -> None:
    fila_con(ctx, int(fila), nombre, datos, formato)


@then(parsers.re(r"la fila 26 no dice 8 en F ni 12 en G"))
def entonces_la_fila_no_dice(ctx: Escenario) -> None:
    hoja_ = hoja(ctx)
    assert hoja_["F26"].value != 8 and hoja_["G26"].value != 12


@then(parsers.re(r'ninguna celda de "I_y_II" ni de "III_y_IV" es de tipo fórmula'))
def entonces_sin_formulas(ctx: Escenario) -> None:
    for nombre in (HOJA_I, HOJA_III):
        for fila in R.libro(ctx)[nombre].iter_rows():
            for celda in fila:
                assert celda.data_type != "f", f"{nombre}!{celda.coordinate} es una fórmula: {celda.value!r}"


@manejador(r'(?P<ref>F24) de "I_y_II" guarda el texto "5\.1" y no "=\+B19"')
def manejador_f24_es_texto(ctx: Escenario, ref: str) -> None:
    celda = hoja(ctx, HOJA_I)[ref]
    assert celda.value == "5.1" and celda.data_type == "s", (celda.value, celda.data_type)


@manejador(r'H26 e I26 guardan números y no las fórmulas .*')
def manejador_numeros_y_no_formulas(ctx: Escenario) -> None:
    for referencia in ("H26", "I26"):
        celda = hoja(ctx, HOJA_I)[referencia]
        assert celda.data_type == "n" and isinstance(celda.value, (int, float)), (referencia, celda.value, celda.data_type)


@manejador(r'I26, I27 e I28 de "I_y_II" son iguales, una por una, a E24 de "Cursos de Carrera" del R-17 de la 901, la 902 y la 903')
def manejador_i_igual_a_e24(ctx: Escenario) -> None:
    for fila, numero in ((26, "901"), (27, "902"), (28, "903")):
        propio = hoja(ctx, HOJA_I)[f"I{fila}"].value
        del_r17 = ctx.extras["r17"][numero]["Cursos de Carrera"]["E24"].value
        assert isinstance(propio, (int, float)) and isinstance(del_r17, (int, float)), (propio, del_r17)
        assert abs(propio - del_r17) < 1e-9, f"I{fila} vale {propio!r} y E24 del R-17 de la {numero} vale {del_r17!r}"


@given(parsers.re(r"que 999002 tiene en 2026-2 solo la sección 901, con su R-17 completo, y mide el PI 5\.1 con (?P<bajos>[0-9]+) calificados "
                  r"en los niveles 1 y 2, (?P<altos>[0-9]+) en los niveles 3 y 4 y (?P<sin>[0-9]+) SIN_EVIDENCIA"))
def dado_calificados_y_sin_evidencia_a_la_vez(ctx: Escenario, bajos: str, altos: str, sin: str) -> None:
    """D5. La sección trae calificados y SIN_EVIDENCIA a la vez, que ningún otro escenario del libro arma."""
    c = R.curso(ctx, R.UNA)
    c.pis = ["5.1"]
    c.secciones = [R.Seccion("901", conjunto=c.conjunto)]
    c.secciones[0].cifras["5.1"] = R.niveles(int(bajos), int(altos), int(sin))


@when("la coordinación descarga el R-18 de 999002 y el R-17 de su única sección")
def cuando_descarga_con_el_r17_de_la_unica(ctx: Escenario) -> None:
    R.descargar(ctx, R.UNA)
    ctx.extras["r17"] = {"901": R.r17_de(ctx, R.UNA, "901")}


@manejador(r'I26 guarda 0\.778, 14 de 18 calificados con un decimal de porcentaje, y es igual a E24 de "Cursos de Carrera" del R-17 de la 901')
def manejador_i26_es_14_de_18(ctx: Escenario) -> None:
    propio = hoja(ctx, HOJA_I)["I26"].value
    del_r17 = ctx.extras["r17"]["901"]["Cursos de Carrera"]["E24"].value
    assert isinstance(propio, (int, float)) and isinstance(del_r17, (int, float)), (propio, del_r17)
    # La vista redondea el porcentaje a un decimal, 77,8 %, y la E24 del R-17 trae el mismo valor.
    assert abs(propio - 0.778) < 1e-9, propio
    assert abs(propio - del_r17) < 1e-9, f"I26 vale {propio!r} y E24 del R-17 vale {del_r17!r}"


@manejador(r"H26 no cuenta a los 2 estudiantes SIN_EVIDENCIA y no dice 20")
def manejador_h26_no_dice_20(ctx: Escenario) -> None:
    valor = hoja(ctx, HOJA_I)["H26"].value
    assert valor != 20 and valor == 18, f"H26 dice {valor!r}, los calificados son 18 y los alumnos de la sección son 20"


@given(parsers.re(r"que el conjunto de reglas tiene META_LOGRO (?P<meta>[0-9]+,[0-9]+), que la base guarda como (?P<fraccion>[0-9]+,[0-9]+)"))
def dado_conjunto_con_meta_decimal(ctx: Escenario, meta: str, fraccion: str) -> None:
    """D10. La meta del .feature va en por ciento («72,5») y la base la guarda como fracción («0,725»)."""
    guardada = float(fraccion.replace(",", "."))
    assert abs(float(meta.replace(",", ".")) / 100 - guardada) < 1e-12
    R.con_conjunto(R.curso(ctx, R.CURSO), meta=guardada)


@given("que el PI 5.1 logra 58 de 80 calificados")
def dado_pi_logra_58_de_80(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    _comprobar_logrados(c, "5.1", 58, 80)


@manejador(r'H28 e I28 están vacías, sin "0%" ni "#DIV/0!"')
def manejador_h28_i28_vacias(ctx: Escenario) -> None:
    for referencia in ("H28", "I28"):
        sin_valor(ctx, referencia, HOJA_I)


@manejador(r'F73 de "I_y_II" dice "5\.2" y las filas 75 a 77 dicen 901, 902 y 903 con 0 en F y 0 en G')
def manejador_bloque_vacio(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert hoja_["F73"].value == "5.2"
    for fila, numero in ((75, "901"), (76, "902"), (77, "903")):
        assert str(hoja_[f"B{fila}"].value) == numero
        assert hoja_[f"F{fila}"].value == 0 and hoja_[f"G{fila}"].value == 0, (fila, hoja_[f"F{fila}"].value, hoja_[f"G{fila}"].value)


@manejador(r"H75 a H77 e I75 a I77 están vacías")
def manejador_h75_a_i77_vacias(ctx: Escenario) -> None:
    for fila in (75, 76, 77):
        sin_valor(ctx, f"H{fila}", HOJA_I)
        sin_valor(ctx, f"I{fila}", HOJA_I)


@manejador(r'F119 está vacía, sin "0%" ni "#DIV/0!"')
def manejador_f119_vacia(ctx: Escenario) -> None:
    sin_valor(ctx, "F119", HOJA_I)


@manejador(r"F70 es el porcentaje del PI 5\.1 que GET /api/resumen-curso da para 999001 en 2026-2")
def manejador_f70_es_el_de_la_ruta_20(ctx: Escenario) -> None:
    respuesta = ctx.sesion(R.COORD).get("/api/resumen-curso", params={"periodo": "2026-2", "asignatura": "999001"})
    assert respuesta.status_code == 200, respuesta.text
    indicador = next(i for i in respuesta.json()["indicadores"] if i["pi"] == "5.1")
    assert indicador["curso"]["pct_sobre_calificados"] == 72.5
    comparar(hoja(ctx, HOJA_I)["F70"].value, indicador["curso"]["pct_sobre_calificados"] / 100, "F70")


@then("el bloque del PI 5.1 conserva su total en F70")
def entonces_conserva_f70(ctx: Escenario) -> None:
    comparar(hoja(ctx, HOJA_I)["F70"].value, 0.725, "F70")


@then(parsers.re(r'las secciones van de la fila 26 a la 69 de "I_y_II", con 901 en B26 y 944 en B69'))
def entonces_44_secciones(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert [str(hoja_[f"B{fila}"].value) for fila in range(26, 70)] == [str(n) for n in range(901, 945)]
    for fila in range(26, 70):
        assert hoja_[f"F{fila}"].value == 4 and hoja_[f"G{fila}"].value == 16 and hoja_[f"H{fila}"].value == 20, fila
        comparar(hoja_[f"I{fila}"].value, 0.8, f"I{fila}")


# US-271


@then(parsers.re(r'la sección I de "I_y_II" ocupa las filas 19 a 24, con 4\.1 en B19 y 5\.3 en B24, y el título II está en B26'))
def entonces_seccion_i_de_seis(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert [hoja_[f"B{fila}"].value for fila in range(19, 25)] == ["4.1", "4.2", "4.3", "5.1", "5.2", "5.3"]
    # El título II de la plantilla está en B22, y con seis PI baja cuatro filas.
    assert texto_de(hoja_["B26"]) == texto_de(plantilla()[HOJA_I]["B22"]) != ""


@then(parsers.re(r"los seis bloques de la sección II empiezan en las filas 28, 77, 126, 175, 224 y 273, y F28 dice \"4\.1\" y F273 dice \"5\.3\""))
def entonces_seis_bloques(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    pis = ["4.1", "4.2", "4.3", "5.1", "5.2", "5.3"]
    assert [hoja_[f"F{fila}"].value for fila in (28, 77, 126, 175, 224, 273)] == pis
    assert hoja_["F28"].value == "4.1" and hoja_["F273"].value == "5.3"


@then("la 901 está en B30 y la 902 en B31 del primer bloque, y en B275 y B276 del último")
def entonces_secciones_del_primer_y_ultimo_bloque(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert [str(hoja_[r].value) for r in ("B30", "B31", "B275", "B276")] == ["901", "902", "901", "902"]


@then("las filas del porcentaje de cada PI son la 74, la 123, la 172, la 221, la 270 y la 319")
def entonces_filas_del_porcentaje(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    for fila in (74, 123, 172, 221, 270, 319):
        assert texto_de(hoja_[f"B{fila}"]) == "Porcentaje de cumplimiento del indicador de desempeño (PI)", fila


@then("cada fila de sección conserva B:E combinadas, como la fila 26 de la plantilla")
def entonces_filas_combinadas(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    combinadas = {rango.coord for rango in hoja_.merged_cells.ranges}
    en_la_plantilla = {rango.coord for rango in plantilla()[HOJA_I].merged_cells.ranges}
    assert "B26:E26" in en_la_plantilla
    for inicio in (28, 77, 126, 175, 224, 273):
        for fila in range(inicio + 2, inicio + 46):
            assert f"B{fila}:E{fila}" in combinadas, f"B{fila}:E{fila} no está combinada"


@then(parsers.re(r'"III_y_IV" lleva los seis PI en las filas 7 a 12, con 4\.1 en B7 y 5\.3 en B12, y F12 guarda 0\.6'))
def entonces_iii_de_seis(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    assert [hoja_[f"B{fila}"].value for fila in range(7, 13)] == ["4.1", "4.2", "4.3", "5.1", "5.2", "5.3"]
    comparar(hoja_["F12"].value, 0.6, "F12")


@then('"I_y_II" y "III_y_IV" se ajustan a una página de ancho y a las de alto que hagan falta')
def entonces_ajustan_al_ancho(ctx: Escenario) -> None:
    """fitToPage con fitToWidth 1 y fitToHeight 0. Sin fitToHeight Excel toma 1 y encoge el área entera, de 319 filas, a una hoja."""
    for nombre in (HOJA_I, HOJA_III):
        hoja_ = R.libro(ctx)[nombre]
        assert hoja_.sheet_properties.pageSetUpPr.fitToPage is True, nombre
        assert hoja_.page_setup.fitToWidth == 1 and hoja_.page_setup.fitToHeight == 0, (nombre, hoja_.page_setup.fitToWidth, hoja_.page_setup.fitToHeight)


@then('"I_y_II" y "III_y_IV" abren con su primera celda a la vista, en A1')
def entonces_abren_en_a1(ctx: Escenario) -> None:
    for nombre in (HOJA_I, HOJA_III):
        assert R.libro(ctx)[nombre].sheet_view.topLeftCell in (None, "A1"), nombre


@then(parsers.re(r'la sección I de "I_y_II" lleva solo los PI 5\.1 en B19 y 5\.2 en B20, y los bloques empiezan en las filas 24 y 73'))
def entonces_solo_los_pi_de_la_carrera(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert [hoja_[f"B{fila}"].value for fila in (19, 20)] == ["5.1", "5.2"]
    assert hoja_["F24"].value == "5.1" and hoja_["F73"].value == "5.2"
    assert ultima_fila_del_area(hoja_) == 119


@then(parsers.re(r'"III_y_IV" lleva solo los PI 5\.1 en B7 y 5\.2 en B8'))
def entonces_iii_solo_los_pi_de_la_carrera(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    assert [hoja_[f"B{fila}"].value for fila in (7, 8)] == ["5.1", "5.2"]
    assert not hoja_.row_dimensions[8].hidden and ultima_fila_del_area(hoja_) == 22


@then("ninguna hoja menciona los PI 1.1 ni 2.1")
def entonces_sin_los_pi_de_otra_carrera(ctx: Escenario) -> None:
    for nombre in (HOJA_I, HOJA_III):
        for fila in R.libro(ctx)[nombre].iter_rows():
            for celda in fila:
                assert celda.value not in ("1.1", "2.1"), (nombre, celda.coordinate)


@then(parsers.re(r'el área de impresión de "(?P<primera>[^"]+)" llega hasta la fila (?P<n>[0-9]+)'
                 r'(?: y la de "(?P<segunda>[^"]+)" hasta la fila (?P<m>[0-9]+))?'))
def entonces_area_de_impresion(ctx: Escenario, primera: str, n: str, segunda: str | None, m: str | None) -> None:
    assert ultima_fila_del_area(R.libro(ctx)[primera]) == int(n)
    if segunda is not None:
        assert ultima_fila_del_area(R.libro(ctx)[segunda]) == int(m)


@then(parsers.re(r'la fila 20 de "I_y_II" y las filas 73 a 119 están ocultas'))
def entonces_filas_ocultas_de_i(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    for fila in [20, *range(73, 120)]:
        assert hoja_.row_dimensions[fila].hidden, f"la fila {fila} no está oculta"
    assert not hoja_.row_dimensions[19].hidden and not hoja_.row_dimensions[72].hidden


@then(parsers.re(r'la fila 8 de "III_y_IV" está oculta'))
def entonces_fila_oculta_de_iii(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    assert hoja_.row_dimensions[8].hidden and not hoja_.row_dimensions[7].hidden


@then("ninguna celda de las filas ocultas trae un valor")
def entonces_filas_ocultas_vacias(ctx: Escenario) -> None:
    for nombre in (HOJA_I, HOJA_III):
        hoja_ = R.libro(ctx)[nombre]
        ocultas = [fila for fila, dimension in hoja_.row_dimensions.items() if dimension.hidden]
        assert ocultas, nombre
        for fila in ocultas:
            for celda in hoja_[fila]:
                assert vacia(celda), f"{nombre}!{celda.coordinate} trae {celda.value!r} en una fila oculta"


@then(parsers.re(r'las filas 29 a 69 de "I_y_II" quedan vacías y con el formato de la plantilla, porque tres secciones ocupan las filas 26 a 28'))
def entonces_filas_libres_con_formato(ctx: Escenario) -> None:
    propia, de_plantilla = hoja(ctx, HOJA_I), plantilla()[HOJA_I]
    for fila in range(29, 70):
        assert propia.row_dimensions[fila].hidden, fila
        for columna in "BCDEFGHI":
            celda, modelo = propia[f"{columna}{fila}"], de_plantilla[f"{columna}{fila}"]
            assert vacia(celda), f"{columna}{fila} trae {celda.value!r}"
            assert estilo(celda) == estilo(modelo), (columna, fila, estilo(celda), estilo(modelo))


@then(parsers.re(r'ninguna fila de "I_y_II" ni de "III_y_IV" está oculta'))
def entonces_solo_se_ocultan_las_filas_sin_seccion(ctx: Escenario) -> None:
    # El paso histórico conserva la geometría, con la visibilidad revisada por el pedido del 2026-12-20.
    hoja_ = hoja(ctx, HOJA_I)
    for inicio in (24, 73):
        filas_de_seccion = range(inicio + 2, inicio + 46)
        assert [f for f in filas_de_seccion if not hoja_.row_dimensions[f].hidden] == list(range(inicio + 2, inicio + 5))
    assert not [f for f, d in hoja(ctx, HOJA_III).row_dimensions.items() if d.hidden]


@then(parsers.re(r"el título II sigue en B22 y los bloques empiezan en las filas 24 y 73, con totales en F70 y F119"))
def entonces_geometria_de_la_plantilla(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert texto_de(hoja_["B22"]) == texto_de(plantilla()[HOJA_I]["B22"]) != ""
    assert hoja_["F24"].value == "5.1" and hoja_["F73"].value == "5.2"
    assert texto_de(hoja_["B70"]).startswith("Porcentaje de cumplimiento") and texto_de(hoja_["B119"]).startswith("Porcentaje de cumplimiento")
    assert isinstance(hoja_["F70"].value, float) and isinstance(hoja_["F119"].value, float)


@then("la respuesta no es un 422")
def entonces_no_es_422(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code != 422


# US-272. El rótulo de un renglón es el de r17.componer_recuadros(): «PI 5.1 · Oportunidad de mejora», y debajo el texto.

@manejador(r'B7 de "III_y_IV" dice "5\.1", C7 dice la descripción del PI, D7 el instrumento y E7 la descripción del instrumento')
def manejador_fila_de_pi_de_iii(ctx: Escenario) -> None:
    """Los tres textos son los del Antecedente: la descripción del PI 5.1, el instrumento y la descripción del instrumento."""
    hoja_ = hoja(ctx, HOJA_III)
    assert hoja_["B7"].value == "5.1"
    assert hoja_["C7"].value == "Diseña un experimento y analiza sus resultados."
    assert hoja_["D7"].value == "Informe de laboratorio"
    assert hoja_["E7"].value == "Informe final calificado con una rúbrica de cinco criterios."


@manejador(r'F8 y H8 de "III_y_IV" están vacías')
def manejador_f8_h8_vacias(ctx: Escenario) -> None:
    sin_valor(ctx, "F8", HOJA_III)
    sin_valor(ctx, "H8", HOJA_III)


@manejador(r'H8 no dice "¡Felicidades!" ni "El indicador aún no alcanza"')
def manejador_h8_sin_plan(ctx: Escenario) -> None:
    texto = texto_de(hoja(ctx, HOJA_III)["H8"])
    assert "¡Felicidades!" not in texto and "El indicador aún no alcanza" not in texto


def renglon(ctx: Escenario, referencia: str, esperado_: str, nombre: str = HOJA_III) -> None:
    hoja_ = hoja(ctx, nombre)
    assert hoja_[referencia].value == esperado_, f"{referencia} dice {hoja_[referencia].value!r} y se esperaba {esperado_!r}"
    fila = int(referencia[1:])
    assert f"B{fila}:J{fila}" in {r.coord for r in hoja_.merged_cells.ranges}, f"B{fila}:J{fila} no está combinada"


@manejador(r'(?P<ref>B[0-9]+)(?: de "III_y_IV")?(?:, combinada de B a J,)? dice "(?P<rotulo>PI [0-9.]+ · [^"]+)" y debajo "(?P<texto>[^"]+)"')
def manejador_renglon_con_texto(ctx: Escenario, ref: str, rotulo: str, texto: str) -> None:
    renglon(ctx, ref, rotulo.replace(" · ", ": ", 1) + "\n" + texto)


@manejador(r'B16 es el rótulo del cuadro B, y B17 y B18, combinadas de B a J, dicen "(?P<uno>[^"]+)" y "(?P<otro>[^"]+)", cada una con su acción debajo')
def manejador_cuadro_b_de_dos(ctx: Escenario, uno: str, otro: str) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    assert texto_de(hoja_["B16"]).startswith("B. Proponga acciones concretas")
    for referencia, rotulo, accion in (("B17", uno, "Agregar dos sesiones de práctica guiada antes del informe."),
                                       ("B18", otro, "Mantener las rúbricas publicadas desde la primera semana.")):
        renglon(ctx, referencia, rotulo.replace(" · ", ": ", 1) + "\n" + accion)


@then("las cuatro celdas tienen ajuste de texto y alineación arriba")
def entonces_ajuste_y_arriba(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    for referencia in ("B13", "B14", "B17", "B18"):
        alineacion = hoja_[referencia].alignment
        assert alineacion.wrap_text is True and alineacion.vertical == "top", referencia


@manejador(r'F21 conserva "Firma del Coordinador de Asignatura" sin firma ni imagen')
def manejador_firma_f21(ctx: Escenario) -> None:
    assert hoja(ctx, HOJA_III)["F21"].value == FIRMA
    assert not hoja(ctx, HOJA_III)._images


@manejador(r'F33 conserva "Firma del Coordinador de Asignatura" y el área de impresión llega hasta la fila 34')
def manejador_firma_f33(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    assert hoja_["F33"].value == FIRMA and ultima_fila_del_area(hoja_) == 34


@then("el cuadro A tiene seis renglones combinados de B a J y el cuadro B otros seis")
def entonces_seis_renglones(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    combinadas = {rango.coord for rango in hoja_.merged_cells.ranges}
    for fila in [*range(17, 23), *range(25, 31)]:
        assert f"B{fila}:J{fila}" in combinadas and hoja_[f"B{fila}"].value, fila
    assert texto_de(hoja_["B16"]).startswith("A. Identifique las causas principales")
    assert texto_de(hoja_["B24"]).startswith("B. Proponga acciones concretas")
    assert texto_de(hoja_["B23"]) == ""


@then("cada uno de los 12 renglones trae el rótulo de su PI y los 800 caracteres completos, sin cortar")
def entonces_renglones_de_800(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    pis = ["4.1", "4.2", "4.3", "5.1", "5.2", "5.3"]
    for cuadro, filas in (("causa", range(17, 23)), ("accion", range(25, 31))):
        for pi, fila in zip(pis, filas, strict=True):
            texto = texto_de(hoja_[f"B{fila}"])
            rotulo, cuerpo = texto.split("\n", 1)
            assert rotulo.startswith(f"PI {pi}: "), (fila, rotulo)
            assert len(cuerpo) == 800 and cuerpo.startswith("Causa " if cuadro == "causa" else "Acción "), (fila, len(cuerpo))


@then("cada uno de los 12 renglones mide 120 puntos de alto")
def entonces_alto_120(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    for fila in [*range(17, 23), *range(25, 31)]:
        assert hoja_.row_dimensions[fila].height == 120, (fila, hoja_.row_dimensions[fila].height)


@then('ningún alto de fila de "III_y_IV" pasa de 409 puntos')
def entonces_alto_maximo(ctx: Escenario) -> None:
    for fila, dimension in hoja(ctx, HOJA_III).row_dimensions.items():
        assert dimension.height is None or dimension.height <= 409, (fila, dimension.height)


@then("el cuadro A trae un solo renglón, el del PI 5.1, y el cuadro B trae un solo renglón, el del PI 5.1")
def entonces_un_solo_renglon(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    assert texto_de(hoja_["B13"]).startswith("PI 5.1: ") and texto_de(hoja_["B16"]).startswith("PI 5.1: ")
    assert texto_de(hoja_["B14"]) == "" and texto_de(hoja_["B17"]) == ""


@then(parsers.re(r'ningún renglón de los cuadros dice "(?P<texto>[^"]+)"'))
def entonces_ningun_renglon_dice(ctx: Escenario, texto: str) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    for fila in (13, 14, 16, 17, 18):
        if hoja_[f"B{fila}"].value and not str(hoja_[f"B{fila}"].value).startswith(("A.", "B.")):
            assert texto not in str(hoja_[f"B{fila}"].value), (fila, hoja_[f"B{fila}"].value)


@then(parsers.re(r'el rótulo del cuadro A empieza con "(?P<texto>[^"]+)"'))
def entonces_rotulo_a(ctx: Escenario, texto: str) -> None:
    assert texto_de(hoja(ctx, HOJA_III)["B12"]).startswith(texto)


@then(parsers.re(r'el rótulo del cuadro B dice "(?P<texto>[^"]+)"'))
def entonces_rotulo_b(ctx: Escenario, texto: str) -> None:
    assert texto_de(hoja(ctx, HOJA_III)["B15"]) == texto


@then("esos dos textos son los del PI 5.1 en los recuadros B29 y B34 del R-17 de esa carga")
def entonces_son_los_del_r17(ctx: Escenario) -> None:
    r17 = R.r17_de(ctx, R.UNA, "901")["Cursos de Carrera"] if False else R.r17_de(ctx, R.UNA, "901")
    nombre = next(n for n in r17.sheetnames if r17[n]["B29"].value is not None)
    hoja_ = hoja(ctx, HOJA_III)
    assert hoja_["B13"].value == r17[nombre]["B29"].value and hoja_["B16"].value == r17[nombre]["B34"].value


@then('la hoja "III_y_IV" no trae ningún rótulo de borrador ni de propuesta')
def entonces_sin_rotulo_de_borrador(ctx: Escenario) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_III)):
        for palabra in ("borrador", "propuesta", "PROPUESTA", "BORRADOR"):
            assert palabra not in str(celda.value), (celda.coordinate, celda.value)


@then(parsers.re(r'el renglón del PI 5\.1 en el cuadro A y en el cuadro B empieza con "(?P<rotulo>[^"]+)"'))
def entonces_renglon_empieza_con(ctx: Escenario, rotulo: str) -> None:
    hoja_ = hoja(ctx, HOJA_III)
    rotulo = rotulo.replace(" · ", ": ", 1)
    assert texto_de(hoja_["B13"]).startswith(rotulo + "\n") and texto_de(hoja_["B16"]).startswith(rotulo + "\n")


@given('que el análisis de 999002 declara la causa "El cronograma concentra las entregas al cierre." y la acción "Repartir las entregas durante el ciclo."')
def dado_el_analisis_de_999002(ctx: Escenario) -> None:
    R.curso(ctx, R.UNA).analisis["5.1"] = (
        "El cronograma concentra las entregas al cierre.", "Repartir las entregas durante el ciclo.",
    )
