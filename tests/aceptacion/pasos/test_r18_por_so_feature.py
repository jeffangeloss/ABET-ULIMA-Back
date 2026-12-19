"""Pasos de r18_por_so.feature (US-314 de la spec 024), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta 22 (GET /api/resumen-curso/r18.xlsx), con el libro que
entrega (openpyxl), con el registro de abet.api o con la base desechable del escenario, y los esperados están escritos a mano desde el
.feature (las cifras de cada sección y los textos del análisis, nunca calculados con abet_carga/r18.py). Los Antecedentes dejan el
mundo de 999001 y anotan el análisis, que se declara al primer «Cuando» (ver pasos_entregables_r18_024.py).
"""

from __future__ import annotations

import re
from typing import Any

import pytest
from pytest_bdd import parsers, scenario, then

from .pasos_entregables_r18_024 import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_entregables_r18_024 import (
    HOJA_CONSTANCIA,
    HOJA_I,
    HOJA_III,
    HOJA_RESUMEN,
    TITULO_DE_CONTEO,
    bloques_de_i,
    celdas_de_los_pi_en_i,
    celdas_de_los_pi_en_iii,
    cifras_de_la_seccion,
    comprobar_los_bloques,
    constancia,
    cuadro_de_conteo,
    libro_de,
    libro_de_la_respuesta,
    pedir_el_r18,
    pis_de,
    secciones_de_la_constancia,
    textos_de,
    titulos_de_conteo,
)

Escenario = Any
FEATURE = "specs/024-entregables-por-so/aceptacion/r18_por_so.feature"
TODOS_LOS_PI = ["4.1", "4.2", "5.1", "5.2"]


@scenario(FEATURE, "El R-18 del SO 4 trae solo los PI 4.1 y 4.2 con las cifras y el análisis del R-18 completo")
def test_el_r_18_del_so_4_trae_solo_los_pi_4_1_y_4_2_con_las_cifras_y_el_analisis_del_r_18_completo() -> None:
    """US-314."""


@scenario(FEATURE, "El R-18 de cada SO trae solo los PI de su SO")
def test_el_r_18_de_cada_so_trae_solo_los_pi_de_su_so() -> None:
    """US-314."""


@scenario(FEATURE, "La hoja «Resumen por categorías» cuenta solo los PI del SO")
def test_la_hoja_resumen_por_categorias_cuenta_solo_los_pi_del_so() -> None:
    """US-314."""


@scenario(FEATURE, "Un cambio en el SO 5 deja desactualizado también el R-18 del SO 4")
def test_un_cambio_en_el_so_5_deja_desactualizado_tambien_el_r_18_del_so_4() -> None:
    """US-314."""


@scenario(FEATURE, "La ruta 22 con so responde el mismo 409 que sin so cuando el curso no está listo")
def test_la_ruta_22_con_so_responde_el_mismo_409_que_sin_so_cuando_el_curso_no_esta_listo() -> None:
    """US-314."""


@scenario(FEATURE, "El nombre del R-18 lleva _SO{n} antes de _PROVISIONAL")
def test_el_nombre_del_r_18_lleva_so_n_antes_de_provisional() -> None:
    """US-314."""


@scenario(FEATURE, "La Constancia del R-18 dice el SO y lista los niveles esperados solo de sus PI")
def test_la_constancia_del_r_18_dice_el_so_y_lista_los_niveles_esperados_solo_de_sus_pi() -> None:
    """US-314."""


@scenario(FEATURE, "La descarga con so deja una línea de registro con el SO y sin textos ni personas")
def test_la_descarga_con_so_deja_una_linea_de_registro_con_el_so_y_sin_textos_ni_personas() -> None:
    """US-314."""


@scenario(FEATURE, "La descarga sin so deja la línea de registro de hoy, sin la clave so")
def test_la_descarga_sin_so_deja_la_linea_de_registro_de_hoy_sin_la_clave_so() -> None:
    """US-314."""


@scenario(FEATURE, "La ruta 22 con so no cambia el análisis del curso")
def test_la_ruta_22_con_so_no_cambia_el_analisis_del_curso() -> None:
    """US-314."""


def _del_so(presentes: list[str]) -> str:
    return presentes[0].split(".")[0]


@then(parsers.re(r"la hoja «I_y_II» trae los bloques de los PI (?P<presentes>[0-9.]+ y [0-9.]+) y ningún bloque de los PI (?P<ausentes>[0-9.]+ (?:ni|y) [0-9.]+)"))
def entonces_bloques(ctx: Escenario, presentes: str, ausentes: str) -> None:
    comprobar_los_bloques(libro_de_la_respuesta(ctx), pis_de(presentes), pis_de(ausentes))


@then(parsers.re(r"en cada bloque la 901 dice (?P<texto>.+)"))
def entonces_cifras_por_seccion(ctx: Escenario, texto: str) -> None:
    # «5 en F, 15 en G, 20 en H y 0.75 en I, la 902 dice 4, 6, 10 y 0.6, y la 903 dice 1, 9, 10 y 0.9» (a mano desde el .feature).
    partes = re.findall(r"(?:^|la )(?:(?P<n>[0-9]{3}) dice )?(?P<cifras>[0-9., y]*(?: en [FGHI][^l]*)?)", "901 dice " + texto)
    segmentos = re.split(r"la (?=[0-9]{3} dice)", "la 901 dice " + texto)[1:]
    esperadas = {}
    for segmento in segmentos:
        numero = re.match(r"([0-9]{3}) dice ", segmento)[1]
        esperadas[numero] = [float(x) if "." in x else int(x) for x in re.findall(r"[0-9]+(?:\.[0-9]+)?", segmento[len(numero) + 6:])]
    assert partes and esperadas == {"901": [5, 15, 20, 0.75], "902": [4, 6, 10, 0.6], "903": [1, 9, 10, 0.9]}
    hoja = libro_de_la_respuesta(ctx)[HOJA_I]
    for pi, (inicio, fin) in bloques_de_i(hoja).items():
        for numero, cifras in esperadas.items():
            assert cifras_de_la_seccion(hoja, inicio, fin, numero) == pytest.approx(cifras), (pi, numero)


@then(parsers.re(r"el total de cada bloque guarda (?P<valor>[0-9.]+) con formato «0\.00%», porque 30 de los 40 calificados logran"))
def entonces_total_del_bloque(ctx: Escenario, valor: str) -> None:
    hoja = libro_de_la_respuesta(ctx)[HOJA_I]
    for pi, (_, total) in bloques_de_i(hoja).items():
        celda = hoja[f"F{total}"]
        assert celda.value == pytest.approx(float(valor)) and celda.number_format == "0.00%", pi
        assert celda.data_type != "f"


@then(parsers.re(r"la hoja «III_y_IV» trae (?P<texto>la causa «.+» del PI [0-9.]+)"))
def entonces_causas_y_acciones(ctx: Escenario, texto: str) -> None:
    hoja = libro_de_la_respuesta(ctx)[HOJA_III]
    celdas = [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None]
    pares = re.findall(r"la causa «([^»]+)» y la acción «([^»]+)» del PI ([0-9.]+)", texto)
    assert [p[2] for p in pares] == ["4.1", "4.2"]
    for causa, accion, pi in pares:
        # Cada texto va en el renglón de su PI («PI 4.1 · <tipo>» y el texto en la línea siguiente).
        assert [c for c in celdas if c.startswith(f"PI {pi} · ") and c.endswith(f"\n{causa}")], (pi, causa)
        assert [c for c in celdas if c.startswith(f"PI {pi} · ") and c.endswith(f"\n{accion}")], (pi, accion)


@then(parsers.re(r"ninguna celda del libro dice (?P<texto>«[^»]+» ni «[^»]+»)"))
def entonces_ninguna_celda_dice(ctx: Escenario, texto: str) -> None:
    libro = libro_de_la_respuesta(ctx)
    prohibidos = re.findall(r"«([^»]+)»", texto)
    for hoja in libro.worksheets:
        celdas = textos_de(hoja)
        assert not [c for c in celdas if any(p in c for p in prohibidos)], hoja.title


@then("las filas de los PI 4.1 y 4.2 son iguales celda por celda a las del R-18 sin so, en «I_y_II» y en «III_y_IV»")
def entonces_filas_iguales(ctx: Escenario) -> None:
    con_so = libro_de_la_respuesta(ctx)
    sin_so = libro_de(pedir_el_r18(ctx, None))
    for pi in ("4.1", "4.2"):
        assert celdas_de_los_pi_en_i(con_so[HOJA_I], pi) == celdas_de_los_pi_en_i(sin_so[HOJA_I], pi), pi
        assert celdas_de_los_pi_en_iii(con_so[HOJA_III], pi) == celdas_de_los_pi_en_iii(sin_so[HOJA_III], pi), pi


@then("la causa y la acción de cada PI del libro son las de abet.r18_declaracion_pi de la declaración vigente")
def entonces_textos_de_la_declaracion(ctx: Escenario) -> None:
    filas = ctx.filas("SELECT p.codigo, d.causa, d.accion FROM abet.r18_declaracion_pi d JOIN abet.pi p USING (pi_id)"
                      " WHERE d.declaracion_id = (SELECT max(declaracion_id) FROM abet.r18_declaracion) ORDER BY p.codigo")
    assert {f[0]: (f[1], f[2]) for f in filas} == {
        "4.1": ("La rúbrica llegó tarde.", "Publicar la rúbrica en la primera semana."),
        "4.2": ("Faltó práctica guiada.", "Agregar dos sesiones de práctica."),
        "5.1": ("El muestreo se vio tarde.", "Adelantar el muestreo dos semanas."),
        "5.2": ("El informe no tenía formato.", "Entregar una plantilla de informe.")}
    hoja = libro_de_la_respuesta(ctx)[HOJA_III]
    celdas = [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None]
    for pi in ("4.1", "4.2"):
        _, causa, accion = next(f for f in filas if f[0] == pi)
        assert [c for c in celdas if c.startswith(f"PI {pi} · ") and c.endswith(f"\n{causa}")]
        assert [c for c in celdas if c.startswith(f"PI {pi} · ") and c.endswith(f"\n{accion}")]


@then(parsers.re(r"el libro trae (?P<n>[0-9]+) cuadros de conteo, uno por PI del SO, y ninguno de los PI (?P<ausentes>[0-9.]+ y [0-9.]+)"))
def entonces_cuadros_de_conteo(ctx: Escenario, n: str, ausentes: str) -> None:
    titulos = titulos_de_conteo(libro_de_la_respuesta(ctx))
    assert len(titulos) == int(n), titulos
    for pi in pis_de(ausentes):
        assert f"{TITULO_DE_CONTEO}{pi}" not in titulos
    # Los cuadros son los de los PI del SO pedido, que es el de los PI que no están ausentes.
    assert sorted(t.removeprefix(TITULO_DE_CONTEO) for t in titulos) == sorted(p for p in TODOS_LOS_PI if p not in pis_de(ausentes))


@then('las hojas son "I_y_II", "III_y_IV", "Resumen por categorías" y "Constancia", en ese orden')
def entonces_hojas_en_orden(ctx: Escenario) -> None:
    assert libro_de_la_respuesta(ctx).sheetnames == ["I_y_II", "III_y_IV", "Resumen por categorías", "Constancia"]


@then("«Resumen por categorías» trae los cuadros «Conteo por categoría del PI 4.1» y «Conteo por categoría del PI 4.2», y ningún cuadro de los PI 5.1 ni 5.2")
def entonces_cuadros_del_resumen(ctx: Escenario) -> None:
    hoja = libro_de_la_respuesta(ctx)[HOJA_RESUMEN]
    titulos = [c.value for c in hoja["A"] if isinstance(c.value, str) and c.value.startswith(TITULO_DE_CONTEO)]
    assert titulos == ["Conteo por categoría del PI 4.1", "Conteo por categoría del PI 4.2"]


@then("el conteo de cada PI del libro es igual, fila por fila y columna por columna, al conteo del mismo PI en el R-18 sin so")
def entonces_conteo_igual(ctx: Escenario) -> None:
    con_so = libro_de_la_respuesta(ctx)[HOJA_RESUMEN]
    sin_so = libro_de(pedir_el_r18(ctx, None))[HOJA_RESUMEN]
    for pi in ("4.1", "4.2"):
        # Las cinco primeras filas del cuadro: el título con sus columnas y las cuatro filas de conteo.
        assert cuadro_de_conteo(con_so, pi)[:5] == cuadro_de_conteo(sin_so, pi)[:5], pi


@then("la lista de textos de cada bloque trae solo las secciones y las filas «Curso» de su PI, igual que el R-18 sin so")
def entonces_lista_de_textos(ctx: Escenario) -> None:
    con_so = libro_de_la_respuesta(ctx)[HOJA_RESUMEN]
    sin_so = libro_de(pedir_el_r18(ctx, None))[HOJA_RESUMEN]
    textos_a_mano = {"4.1": ("La rúbrica llegó tarde.", "Publicar la rúbrica en la primera semana."),
                     "4.2": ("Faltó práctica guiada.", "Agregar dos sesiones de práctica.")}
    for pi, (causa, accion) in textos_a_mano.items():
        cuadro = cuadro_de_conteo(con_so, pi)
        assert cuadro == cuadro_de_conteo(sin_so, pi), pi
        del_curso = [fila for fila in cuadro if fila[0] == "Curso"]
        assert [fila[5] for fila in del_curso] == [causa, accion], (pi, del_curso)
        secciones = {fila[0] for fila in cuadro if fila[0] in ("901", "902", "903")}
        assert secciones == {"901", "902", "903"}
        propios = {fila[0] for fila in cuadro if isinstance(fila[0], str) and re.fullmatch(r"[0-9]{3}|Curso", fila[0])}
        assert propios == {"901", "902", "903", "Curso"}
        # Nada de otro PI: el texto de cada fila de la lista es de este PI o de sus R-17.
        otros = {"5.1": "El muestreo se vio tarde.", "5.2": "El informe no tenía formato."}
        assert not [f for f in cuadro for celda in f if celda in otros.values()]


@then("la hoja «Constancia» trae la fila «Student Outcome (SO)» con el valor 4")
def entonces_constancia_con_so(ctx: Escenario) -> None:
    datos = constancia(libro_de_la_respuesta(ctx))
    assert datos["Student Outcome (SO)"] == 4


@then("la hoja «Constancia» lista las secciones 901, 902 y 903 y ningún «Nivel esperado del PI», porque el nivel esperado de los PI 4.1 y 4.2 es 3, y no nombra los PI 5.1 ni 5.2")
def entonces_constancia_de_las_secciones(ctx: Escenario) -> None:
    libro = libro_de_la_respuesta(ctx)
    assert HOJA_CONSTANCIA in libro.sheetnames
    assert secciones_de_la_constancia(libro) == ["901", "902", "903"]
    datos = constancia(libro)
    assert not [k for k in datos if str(k).startswith("Nivel esperado del PI")], datos
    assert not [t for t in textos_de(libro[HOJA_CONSTANCIA]) if "PI 5.1" in t or "PI 5.2" in t]


@then("la hoja «Constancia» del R-18 sin so no trae la fila «Student Outcome (SO)»")
def entonces_constancia_sin_so(ctx: Escenario) -> None:
    assert "Student Outcome (SO)" not in constancia(libro_de(pedir_el_r18(ctx, None)))
