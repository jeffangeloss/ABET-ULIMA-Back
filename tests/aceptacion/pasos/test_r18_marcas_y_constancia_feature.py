"""Pasos de r18_marcas_y_constancia.feature (US-274, US-276, US-277 y US-278 de la spec 022, T342 y T343), con pytest-bdd en español.

El .feature manda. Cada «Entonces» lee el libro que descarga la ruta 22 con openpyxl o con su zip, y los esperados están escritos a mano
desde el .feature, nunca calculados con abet_carga/r18.py. Los pasos que repiten los cuatro .feature del libro viven en
tests/aceptacion/pasos/pasos_r18_oficial.py, y el mundo de datos inventados lo materializa tests/r18_de_prueba.py en el primer «Cuando».
Los números de carga y de declaración de la Constancia (9001, 501, 31...) son los del .feature: la base desechable reparte esos
identificadores con las secuencias de PostgreSQL, que el mundo reinicia en ellos.
"""

from __future__ import annotations

import io
import re
import sys
import zipfile
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import fromstring

from pytest_bdd import given, parsers, scenario, then

from .pasos_r18_oficial import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_r18_oficial import (
    HOJA_CONSTANCIA,
    HOJA_I,
    HOJA_III,
    HOJA_RESUMEN,
    R,
    comparar,
    hoja,
    manejador,
    numeros,
    sin_valor,
    texto_de,
)

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/r18_marcas_y_constancia.feature"
RAIZ = Path(__file__).resolve().parents[3]
OCHO_DIGITOS = re.compile(r"(?<!\d)\d{8}(?!\d)")
CORREO = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
ATRIBUTOS_DE_TEXTO = frozenset({"name", "displayName", "descr", "title", "tooltip", "display", "prompt", "promptTitle", "error",
                                "errorTitle", "comment", "userName", "userId", "author", "codeName", "totalsRowLabel"})


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "Un curso con reglas aprobadas da el R-18 sin franja, con nombre y título definitivos")
def test_un_curso_con_reglas_aprobadas_da_el_r_18_sin_franja_con_nombre_y_titulo_definiti() -> None:
    """US-274."""


@scenario(FEATURE, "Una sección con reglas sin aprobar marca todo el R-18 como provisional")
def test_una_seccion_con_reglas_sin_aprobar_marca_todo_el_r_18_como_provisional() -> None:
    """US-274."""


@scenario(FEATURE, "Un conjunto aprobado que no define todos los parámetros también es provisional, con su propio texto")
def test_un_conjunto_aprobado_que_no_define_todos_los_parametros_tambien_es_provisional_c() -> None:
    """US-274."""


@scenario(FEATURE, "El nombre del archivo lleva solo el código, el periodo y la marca, sin personas ni la palabra propuesta")
def test_el_nombre_del_archivo_lleva_solo_el_codigo_el_periodo_y_la_marca_sin_personas_ni() -> None:
    """US-274."""


@scenario(FEATURE, "Un curso de tres secciones nombra cada R-17 que cubre y el análisis del curso")
def test_un_curso_de_tres_secciones_nombra_cada_r_17_que_cubre_y_el_analisis_del_curso() -> None:
    """US-276."""


@scenario(FEATURE, "Un curso de una sección dice que el análisis es la declaración de su R-17 y no nombra ninguna del R-18")
def test_un_curso_de_una_seccion_dice_que_el_analisis_es_la_declaracion_de_su_r_17_y_no_n() -> None:
    """US-276."""


@scenario(FEATURE, "Un PI con nivel esperado distinto de 3 queda anotado en la Constancia")
def test_un_pi_con_nivel_esperado_distinto_de_3_queda_anotado_en_la_constancia() -> None:
    """US-276."""


@scenario(FEATURE, "Con nivel esperado 3 la Constancia no agrega la nota de los niveles")
def test_con_nivel_esperado_3_la_constancia_no_agrega_la_nota_de_los_niveles() -> None:
    """US-276."""


@scenario(FEATURE, "La Constancia se imprime en una página A4 de ancho para que los rótulos y sus valores no se separen")
def test_la_constancia_se_imprime_en_una_pagina_a4_de_ancho_para_que_los_rotulos_y_sus_va() -> None:
    """US-276, corrección del PR 129 (D2)."""


@scenario(FEATURE, "La Constancia repite el carácter del R-18 que dicen la franja y el nombre del archivo")
def test_la_constancia_repite_el_caracter_del_r_18_que_dicen_la_franja_y_el_nombre_del_ar() -> None:
    """US-276."""


@scenario(FEATURE, "La Constancia nombra a quien declaró solo como la coordinación del curso")
def test_la_constancia_nombra_a_quien_declaro_solo_como_la_coordinacion_del_curso() -> None:
    """US-276."""


@scenario(FEATURE, "En un curso de una sección van los profesores y el día de la declaración vigente del R-17")
def test_en_un_curso_de_una_seccion_van_los_profesores_y_el_dia_de_la_declaracion_vigente() -> None:
    """US-277."""


@scenario(FEATURE, "En un curso de varias secciones D14 es el día de la declaración del curso en hora de Lima y D13 el nombre de la cuenta")
def test_en_un_curso_de_varias_secciones_d14_es_el_dia_de_la_declaracion_del_curso_en_hor() -> None:
    """US-277."""


@scenario(FEATURE, "Una cuenta sin nombre deja D13 vacía y nunca escribe su correo")
def test_una_cuenta_sin_nombre_deja_d13_vacia_y_nunca_escribe_su_correo() -> None:
    """US-277."""


@scenario(FEATURE, "D13 de un curso de una sección une los nombres de sus profesores en orden alfabético")
def test_d13_de_un_curso_de_una_seccion_une_los_nombres_de_sus_profesores_en_orden_alfabe() -> None:
    """US-277."""


@scenario(FEATURE, "D13 de un curso de una sección con varios profesores ajusta el texto y alza la fila")
def test_d13_de_un_curso_de_una_seccion_con_varios_profesores_ajusta_el_texto_y_alza_la_fila() -> None:
    """US-277, revisión del 2026-12-10."""


@scenario(FEATURE, "Un nombre que empieza por un signo de fórmula sale como texto en D13")
def test_un_nombre_que_empieza_por_un_signo_de_formula_sale_como_texto_en_d13() -> None:
    """US-277."""


@scenario(FEATURE, "Los profesores de las secciones no salen en D13 de un curso de varias secciones")
def test_los_profesores_de_las_secciones_no_salen_en_d13_de_un_curso_de_varias_secciones() -> None:
    """US-277."""


@scenario(FEATURE, "Una cuenta de coordinación que dicta la única sección del curso aparece en D13 con su nombre")
def test_una_cuenta_de_coordinacion_que_dicta_la_unica_seccion_del_curso_aparece_en_d13_c() -> None:
    """US-277."""


@scenario(FEATURE, "Ninguna parte del libro trae un código de estudiante ni un correo")
def test_ninguna_parte_del_libro_trae_un_codigo_de_estudiante_ni_un_correo() -> None:
    """US-278."""


@scenario(FEATURE, "Las propiedades del libro entregado no llevan personas ni rastros del archivo")
def test_las_propiedades_del_libro_entregado_no_llevan_personas_ni_rastros_del_archivo() -> None:
    """US-278."""


@scenario(FEATURE, "El único nombre de persona del libro está en D13 de I_y_II")
def test_el_unico_nombre_de_persona_del_libro_esta_en_d13_de_i_y_ii() -> None:
    """US-278."""




# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

def tres_secciones(ctx: Escenario) -> Any:
    """999001 con las secciones 901, 902 y 903 si todavía no las tiene, y su análisis declarado."""
    c = R.curso(ctx, R.CURSO)
    if not c.secciones:
        c.secciones = [R.Seccion(n, conjunto=c.conjunto) for n in ("901", "902", "903")]
    return c


def con_reglas(c: Any, texto: str) -> Any:
    """El conjunto de reglas que un Ejemplo del .feature nombra: «APROBADO con sus tres parámetros» o «en BORRADOR»."""
    if texto.startswith("APROBADO con sus tres parámetros") or texto == "APROBADO con sus tres parámetros DEFINIDOS":
        return R.Conjunto()
    if texto == "en BORRADOR":
        return R.Conjunto(estado="BORRADOR")
    raise AssertionError(f"el arnés no conoce las reglas «{texto}»")


@given(parsers.re(r"que las secciones (?P<lista>[0-9]{3}(?:, [0-9]{3})*(?: y [0-9]{3})?) de 999001 tienen el conjunto de reglas APROBADO "
                  r"con sus tres parámetros DEFINIDOS"))
def dado_secciones_con_reglas_aprobadas(ctx: Escenario, lista: str) -> None:
    c = tres_secciones(ctx)
    for numero in numeros(lista):
        R.seccion(c, numero).conjunto = R.Conjunto()


@given("que la sección 902 tiene un conjunto de reglas en BORRADOR")
def dado_902_en_borrador(ctx: Escenario) -> None:
    R.seccion(tres_secciones(ctx), "902").conjunto = R.Conjunto(estado="BORRADOR")


@given(parsers.re(r"que las tres secciones de 999001 tienen el conjunto de reglas APROBADO y la meta, el nivel esperado o el trato de la "
                  r"falta de evidencia en estado PENDIENTE"))
def dado_reglas_pendientes(ctx: Escenario) -> None:
    c = tres_secciones(ctx)
    R.con_conjunto(c, completo=False)


@given(parsers.re(r"que las secciones de 999001 tienen el conjunto de reglas (?P<reglas>APROBADO con sus tres parámetros|en BORRADOR)"))
def dado_reglas_del_ejemplo(ctx: Escenario, reglas: str) -> None:
    c = tres_secciones(ctx)
    conjunto = con_reglas(c, reglas)
    R.con_conjunto(c, estado=conjunto.estado, completo=conjunto.completo)


@given(parsers.re(r"que la asignatura (?P<codigo>[0-9]+) tiene en (?P<periodo>[0-9]{4}-[12]) su R-17 completo en todas sus secciones y "
                  r"reglas (?P<reglas>APROBADO con sus tres parámetros|en BORRADOR)"))
def dado_asignatura_del_ejemplo(ctx: Escenario, codigo: str, periodo: str, reglas: str) -> None:
    c = R.curso(ctx, codigo)
    c.periodo = periodo
    c.pis = ["5.1"]
    c.secciones = ([R.Seccion(n, conjunto=c.conjunto) for n in ("901", "902", "903")] if codigo == R.CURSO
                   else [R.Seccion("901", conjunto=c.conjunto)])
    conjunto = con_reglas(c, reglas)
    R.con_conjunto(c, estado=conjunto.estado, completo=conjunto.completo)
    # La cuenta del Antecedente trae fila de 999001 y 999002, y el ejemplo de cuatro cifras pide la suya, con el mismo rol.
    cuenta = R.estado(ctx)["cuentas"][R.COORD]
    if codigo not in cuenta["asignaturas"]:
        cuenta["asignaturas"].append(codigo)


@given("que la sección 901 de 999001 tiene la carga 9001 con la declaración del R-17 número 501")
def dado_901_con_carga_9001(ctx: Escenario) -> None:
    c = tres_secciones(ctx)
    assert [s.numero for s in c.secciones][0] == "901"
    R.estado(ctx)["secuencias"].update({"carga": 9001, "r17": 501})


@given("que la sección 902 tiene la carga 9002 con la declaración número 502 y la 903 la carga 9003 con la declaración número 503")
def dado_902_y_903(ctx: Escenario) -> None:
    c = tres_secciones(ctx)
    assert [s.numero for s in c.secciones] == ["901", "902", "903"] and R.estado(ctx)["secuencias"] == {"carga": 9001, "r17": 501}


@given('que las tres cargas usan el conjunto de reglas "R-PRUEBA-APROBADO", APROBADO, de la carrera AMB')
def dado_tres_cargas_con_el_conjunto(ctx: Escenario) -> None:
    assert {s.conjunto.version for s in tres_secciones(ctx).secciones} == {"R-PRUEBA-APROBADO"}


def utc_de(texto: str) -> datetime:
    return datetime.strptime(texto, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)


@given(parsers.re(r'que el análisis del curso es la declaración del R-18 número 31, declarada por "(?P<correo>[^"]+)" el '
                  r"(?P<cuando>[0-9-]+) a las (?P<hora>[0-9:]+) hora de Lima"))
def dado_analisis_numero_31(ctx: Escenario, correo: str, cuando: str, hora: str) -> None:
    c = tres_secciones(ctx)
    R.estado(ctx)["secuencias"]["r18"] = 31
    c.declarado_por, c.declarado_en = correo, R.lima_a_utc(f"{cuando} {hora}")


@given(parsers.re(r'que 999002 tiene solo la sección 901, con la carga 9101 y la declaración del R-17 número 601, declarada el '
                  r"(?P<cuando>[0-9-]+) a las (?P<hora>[0-9:]+) hora de Lima"))
def dado_una_seccion_con_ids(ctx: Escenario, cuando: str, hora: str) -> None:
    c = R.curso(ctx, R.UNA)
    c.pis = ["5.1"]
    c.secciones = [R.Seccion("901", conjunto=c.conjunto, fechas_r17=[R.lima_a_utc(f"{cuando} {hora}")])]
    R.estado(ctx)["secuencias"].update({"carga": 9101, "r17": 601})


@given(parsers.re(r"que 999002 tiene solo la sección 901, con su R-17 completo, y mide el PI 5\.1 con el nivel esperado (?P<n>[0-9])"))
def dado_una_seccion_con_su_nivel(ctx: Escenario, n: str) -> None:
    c = R.curso(ctx, R.UNA)
    c.pis = ["5.1"]
    c.secciones = [R.Seccion("901", conjunto=c.conjunto)]
    R.con_conjunto(c, nivel=int(n))


@given("que 999001 tiene las secciones 901, 902 y 903 completas")
def dado_999001_completo(ctx: Escenario) -> None:
    tres_secciones(ctx)


@given(parsers.re(r'que "(?P<correo>[^"]+)", con nombre "(?P<nombre>[^"]+)", declara el análisis del curso'
                  r"(?: el (?P<lima>[0-9-]+ [0-9:]+) hora de Lima, que son las (?P<utc>[0-9-]+ [0-9:]+) UTC)?"))
def dado_declara_con_nombre(ctx: Escenario, correo: str, nombre: str, lima: str | None, utc: str | None) -> None:
    c = tres_secciones(ctx)
    assert R.estado(ctx)["cuentas"][correo]["nombre"] == nombre
    c.declarado_por = correo
    if lima is not None:
        # La conversión de Lima a UTC, que el .feature dice a mano, es la del 5 de diferencia que aplica la prueba.
        assert R.lima_a_utc(lima) == utc_de(utc), (lima, utc)
        c.declarado_en = R.lima_a_utc(lima)


@given('que "coord.sinnombre@example.invalid", sin nombre registrado, declara el análisis del curso')
def dado_declara_sin_nombre(ctx: Escenario) -> None:
    R.estado(ctx)["cuentas"]["coord.sinnombre@example.invalid"] = {"carrera": "AMB", "nombre": None, "asignaturas": []}
    tres_secciones(ctx).declarado_por = "coord.sinnombre@example.invalid"


def profesores_de(ctx: Escenario, texto: str) -> list[tuple[str, str | None]]:
    """Los profesores de una enumeración del .feature, cada uno con una cuenta inventada de example.invalid."""
    contador = ctx.extras.setdefault("profesores_contador", [0])
    encontrados: list[str | None] = []
    for m in re.finditer(r'"([^"]+)"|un profesor sin nombre registrado|(dos) profesores sin nombre registrado', texto):
        encontrados += [m[1]] if m[1] else [None, None] if m[2] else [None]
    profesores = []
    for nombre in encontrados:
        contador[0] += 1
        profesores.append((f"profesor.{9000 + contador[0]}@example.invalid", nombre))
    return profesores


def una_seccion(ctx: Escenario, **cambios: Any) -> Any:
    c = R.curso(ctx, R.UNA)
    c.pis = ["5.1"]
    c.secciones = [R.Seccion("901", conjunto=c.conjunto, **cambios)]
    return c.secciones[0]


@given(parsers.re(r'que 999002 tiene solo la sección 901, dictada por "(?P<correo>[^"]+@[^"]+)" con nombre "(?P<nombre>[^"]+)"'))
def dado_dictada_por_una_cuenta(ctx: Escenario, correo: str, nombre: str) -> None:
    una_seccion(ctx, profesores=[(correo, nombre)])


@given(parsers.re(r"que 999002 tiene solo la sección 901, dictada por (?P<lista>(?!\").*|\"[^\"@]+\".*|un profesor.*|dos profesores.*)"))
def dado_dictada_por(ctx: Escenario, lista: str) -> None:
    una_seccion(ctx, profesores=profesores_de(ctx, lista))


@given(parsers.re(r'que 999002 tiene solo la sección 901, dictada por un profesor con nombre "(?P<nombre>[^"]+)"'))
def dado_dictada_por_un_nombre(ctx: Escenario, nombre: str) -> None:
    una_seccion(ctx, profesores=[(f"profesor.9000@example.invalid", nombre)])
    ctx.extras["texto_con_signo"] = nombre


@given(parsers.re(r"que la sección declaró su R-17 el (?P<uno>[0-9-]+) a las (?P<h1>[0-9:]+) UTC y otra vez el (?P<otro>[0-9-]+) a las (?P<h2>[0-9:]+) UTC"))
def dado_dos_declaraciones(ctx: Escenario, uno: str, h1: str, otro: str, h2: str) -> None:
    s = R.curso(ctx, R.UNA).secciones[0]
    s.extra_r17 = [{}]
    s.fechas_r17 = [utc_de(f"{uno} {h1}"), utc_de(f"{otro} {h2}")]


@given(parsers.re(r"que las secciones 901, 902 y 903 de 999001 las dictan (?P<lista>.+)"))
def dado_tres_profesores(ctx: Escenario, lista: str) -> None:
    c = tres_secciones(ctx)
    for s, profesor in zip(c.secciones, profesores_de(ctx, lista), strict=True):
        s.profesores = [profesor]


@given(parsers.re(r'que 999002 tiene solo la sección 901, y la dicta "(?P<correo>[^"]+)", con nombre "(?P<nombre>[^"]+)" y fila en '
                  r"acceso\.docente_seccion"))
def dado_la_dicta_la_coordinacion(ctx: Escenario, correo: str, nombre: str) -> None:
    assert R.estado(ctx)["cuentas"][correo]["nombre"] == nombre
    una_seccion(ctx, profesores=[(correo, nombre)])


@given(parsers.re(r"que las secciones 901, 902 y 903 de 999001 tienen 80 estudiantes, del 99000001 al 99000080"))
def dado_ochenta_estudiantes(ctx: Escenario) -> None:
    c = tres_secciones(ctx)
    assert sum(sum(R.cifras_de(c, s, "5.1")[:4]) for s in c.secciones) == 80
    R.estado(ctx)["primer_estudiante"] = 99000001


@given(parsers.re(r"que el curso (?P<curso>[0-9]+) (?P<situacion>tiene solo la sección 901, dictada por \"[^\"]+\"|tiene tres secciones "
                  r"y su análisis lo declara \"[^\"]+\")"))
def dado_el_curso_del_ejemplo(ctx: Escenario, curso: str, situacion: str) -> None:
    nombre = re.search(r'"([^"]+)"', situacion)[1]
    if curso == R.UNA:
        una_seccion(ctx, profesores=[(f"profesor.9000@example.invalid", nombre)])
    else:
        c = tres_secciones(ctx)
        assert R.estado(ctx)["cuentas"][R.COORD]["nombre"] == nombre
        c.declarado_por = R.COORD


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: el nombre del archivo, el título y la franja
# ---------------------------------------------------------------------------------------------------------------------

def nombre_del_archivo(ctx: Escenario) -> str:
    disposicion = ctx.respuesta.headers["content-disposition"]
    return re.fullmatch(r'attachment; filename="([^"]+)"', disposicion)[1]


@then(parsers.re(r'el archivo se llama "(?P<nombre>[^"]+)"'))
def entonces_el_archivo_se_llama(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert nombre_del_archivo(ctx) == nombre


@then(parsers.re(r'el nombre del archivo (?P<no>no )?lleva "_PROVISIONAL"'))
def entonces_el_nombre_lleva_provisional(ctx: Escenario, no: str | None) -> None:
    assert ("_PROVISIONAL" in nombre_del_archivo(ctx)) is (no is None)


@then(parsers.re(r'el nombre solo contiene cifras, guiones, guiones bajos, "R018", "_PROVISIONAL" y "\.xlsx"'))
def entonces_el_nombre_solo_contiene(ctx: Escenario) -> None:
    assert re.fullmatch(r"R018_[0-9]{4,6}_[0-9]{4}-[12](?:_PROVISIONAL)?\.xlsx", nombre_del_archivo(ctx)), nombre_del_archivo(ctx)


@then(parsers.re(r'el nombre no contiene "PROPUESTA", "@" ni el nombre de una persona'))
def entonces_el_nombre_sin_personas(ctx: Escenario) -> None:
    nombre = nombre_del_archivo(ctx)
    base = nombre.removesuffix(".xlsx").removesuffix("_PROVISIONAL")
    assert "PROPUESTA" not in nombre.upper() and "@" not in nombre and re.fullmatch(r"R018_[0-9]+_[0-9]{4}-[12]", base), nombre


@then(parsers.re(r'la fila 8 de "I_y_II" está vacía y sin combinar'))
def entonces_fila_8_vacia(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert all(celda.value in (None, "") for celda in hoja_[8])
    assert not [r.coord for r in hoja_.merged_cells.ranges if r.min_row <= 8 <= r.max_row]


@then(parsers.re(r'el título del libro es "(?P<titulo>[^"]+)"'))
def entonces_titulo(ctx: Escenario, titulo: str) -> None:
    assert R.libro(ctx).properties.title == titulo


@then(parsers.re(r'la respuesta lleva Cache-Control "no-store" y X-Content-Type-Options "nosniff"'))
def entonces_cabeceras(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store" and ctx.respuesta.headers["x-content-type-options"] == "nosniff"


@manejador(r'B8:I8 de "I_y_II" (?:está combinada y )?dice "(?P<texto>[^"]+)"(?: \(propuesta\))?')
def manejador_franja(ctx: Escenario, texto: str) -> None:
    hoja_ = hoja(ctx, HOJA_I)
    assert "B8:I8" in {r.coord for r in hoja_.merged_cells.ranges}
    celda = hoja_["B8"]
    assert celda.value == texto
    # El estilo de la franja del R-17: letra roja en negrita sobre relleno amarillo y alto 30 (abet_carga/r17.py:639-650).
    assert celda.font.b is True and celda.font.color.rgb == "FFC00000", (celda.font.b, celda.font.color)
    assert celda.fill.fill_type == "solid" and celda.fill.start_color.rgb == "FFFFF2CC"
    assert hoja_.row_dimensions[8].height == 30


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: la Constancia
# ---------------------------------------------------------------------------------------------------------------------

def campo(ctx: Escenario, rotulo: str) -> Any:
    """El valor de B en la fila de la Constancia cuyo rótulo de A es el dado."""
    hoja_ = hoja(ctx, HOJA_CONSTANCIA)
    filas = [fila for fila in hoja_.iter_rows() if fila[0].value == rotulo]
    assert len(filas) == 1, f"la Constancia trae {len(filas)} filas con el rótulo {rotulo!r}"
    return filas[0][1].value


def filas_de_seccion(ctx: Escenario) -> list[list[Any]]:
    """Las filas bajo el encabezado «Sección, Carga, Carrera, Conjunto de reglas, Declaración del R-17» hasta la primera vacía."""
    hoja_ = hoja(ctx, HOJA_CONSTANCIA)
    filas = [[c.value for c in fila[:5]] for fila in hoja_.iter_rows()]
    inicio = next(i for i, f in enumerate(filas) if f == ["Sección", "Carga", "Carrera", "Conjunto de reglas", "Declaración del R-17"])
    cuerpo = []
    for fila in filas[inicio + 1:]:
        if fila[0] is None:
            break
        cuerpo.append(fila)
    return cuerpo


@given("que la API lee la base con la zona horaria UTC, como Neon y la integración continua")
def dado_la_api_lee_en_utc(ctx: Escenario) -> None:
    """D11. El mundo reinicia la API con la zona UTC al materializarse, antes de la primera petición."""
    R.estado(ctx)["utc"] = True


@then('"Constancia" se ajusta a una página A4 de ancho y a las de alto que hagan falta')
def entonces_constancia_a4_de_ancho(ctx: Escenario) -> None:
    """D2. Papel A4 (código 9), una página de ancho y las de alto que hagan falta, como la Constancia del R-17."""
    hoja_ = R.libro(ctx)[HOJA_CONSTANCIA]
    assert hoja_.page_setup.paperSize == 9, hoja_.page_setup.paperSize
    assert hoja_.sheet_properties.pageSetUpPr.fitToPage is True
    assert hoja_.page_setup.fitToWidth == 1 and hoja_.page_setup.fitToHeight == 0, (hoja_.page_setup.fitToWidth, hoja_.page_setup.fitToHeight)


@then(parsers.re(r'la última hoja es "Constancia", y su primer campo dice "Documento" con el valor "Constancia del R-18"'))
def entonces_ultima_hoja(ctx: Escenario) -> None:
    assert R.libro(ctx).sheetnames[-1] == "Constancia"
    hoja_ = hoja(ctx, HOJA_CONSTANCIA)
    assert hoja_["A1"].value == "Documento" and hoja_["B1"].value == "Constancia del R-18"


@then(parsers.re(r'dice el periodo "(?P<periodo>[^"]+)", la asignatura "(?P<asignatura>[^"]+)" y el origen "(?P<origen>[^"]+)"'))
def entonces_periodo_asignatura_origen(ctx: Escenario, periodo: str, asignatura: str, origen: str) -> None:
    assert (campo(ctx, "Periodo"), campo(ctx, "Asignatura"), campo(ctx, "Origen")) == (periodo, asignatura, origen)


@then("dice la versión de la API igual al contenido del archivo VERSION")
def entonces_version(ctx: Escenario) -> None:
    assert campo(ctx, "Versión de la API") == (RAIZ / "VERSION").read_text(encoding="utf-8").strip()


@then(parsers.re(r'(?:"Constancia" )?dice (?P<pares>"[^"]+" con "[^"]+"(?:(?:, | y )"[^"]+" con "[^"]+")*)(?: \(propuesta\))?'))
def entonces_campos_de_la_constancia(ctx: Escenario, pares: str) -> None:
    hoja(ctx, HOJA_CONSTANCIA)
    encontrados = re.findall(r'"([^"]+)" con "([^"]+)"', pares)
    assert encontrados
    for rotulo, valor in encontrados:
        assert str(campo(ctx, rotulo)) == valor, f"{rotulo} dice {campo(ctx, rotulo)!r} y se esperaba {valor!r}"


@then(parsers.re(r"tiene 3 filas de sección con las columnas Sección, Carga, Carrera, Conjunto de reglas y Declaración del R-17(?: \(propuesta\))?"))
def entonces_tres_filas(ctx: Escenario) -> None:
    assert len(filas_de_seccion(ctx)) == 3


@then(parsers.re(r'la fila de la 901 dice 901, 9001, AMB, "R-PRUEBA-APROBADO \(APROBADO\)" y 501, la de la 902 dice 902, 9002, AMB, el mismo '
                 r"conjunto y 502, y la de la 903 dice 903, 9003, AMB, el mismo conjunto y 503(?: \(propuesta\))?"))
def entonces_filas_de_las_secciones(ctx: Escenario) -> None:
    conjunto = "R-PRUEBA-APROBADO (APROBADO)"
    esperado = [["901", 9001, "AMB", conjunto, 501], ["902", 9002, "AMB", conjunto, 502], ["903", 9003, "AMB", conjunto, 503]]
    assert [[str(f[0]), *f[1:]] for f in filas_de_seccion(ctx)] == esperado


@then('ninguna fila dice "Sin carga publicada." ni "Declaración pendiente."')
def entonces_sin_motivos(ctx: Escenario) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_CONSTANCIA)):
        assert str(celda.value) not in ("Sin carga publicada.", "Declaración pendiente.")


@then(parsers.re(r'termina con la frase "(?P<frase>[^"]+)"(?: \(propuesta\))?'))
def entonces_termina_con_la_frase(ctx: Escenario, frase: str) -> None:
    hoja_ = hoja(ctx, HOJA_CONSTANCIA)
    celdas = R.todas_las_celdas(hoja_)
    assert celdas[-1].value == frase, celdas[-1].value


@then(parsers.re(r'"Constancia" trae 1 fila de sección, con 901, 9101, AMB, su conjunto de reglas y 601'))
def entonces_una_fila(ctx: Escenario) -> None:
    filas = filas_de_seccion(ctx)
    assert len(filas) == 1
    assert [str(filas[0][0]), *filas[0][1:3], filas[0][4]] == ["901", 9101, "AMB", 601] and "R-PRUEBA-APROBADO" in filas[0][3]


@then('"Constancia" no nombra ninguna declaración del R-18 ni trae el campo "Declarado por"')
def entonces_sin_declaracion_del_r18(ctx: Escenario) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_CONSTANCIA)):
        assert "del R-18" not in str(celda.value) or celda.value in ("Constancia del R-18", "Carácter del R-18"), celda.value
        assert celda.value != "Declarado por"
    assert "R-17 de la sección 901" in campo(ctx, "Análisis del curso")


@then(parsers.re(r"dice que F cuenta los calificados que no llegan al nivel esperado y G los que llegan, y no los niveles 1 y 2 ni 3 y 4"
                 r"(?: \(propuesta\))?"))
def entonces_nota_del_nivel(ctx: Escenario) -> None:
    textos = [str(c.value) for c in R.todas_las_celdas(hoja(ctx, HOJA_CONSTANCIA))]
    assert any("F cuenta los calificados que no llegan al nivel esperado y G los que llegan" in t and "no los niveles 1 y 2 ni 3 y 4" in t
               for t in textos), textos


@then("ninguna celda dice que F y G no son los niveles 1 y 2 ni 3 y 4")
def entonces_sin_nota_del_nivel(ctx: Escenario) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_CONSTANCIA)):
        assert "no los niveles 1 y 2 ni 3 y 4" not in str(celda.value)


@then(parsers.re(r'ninguna celda de "Constancia" dice "(?P<uno>[^"]+)" ni "(?P<otro>[^"]+)"'))
def entonces_constancia_sin_dos_textos(ctx: Escenario, uno: str, otro: str) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_CONSTANCIA)):
        assert uno not in str(celda.value) and otro not in str(celda.value), (celda.coordinate, celda.value)


@then('ninguna celda de "Constancia" contiene "@" ni un número de 8 dígitos seguidos')
def entonces_constancia_sin_arroba(ctx: Escenario) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_CONSTANCIA)):
        assert "@" not in str(celda.value) and not OCHO_DIGITOS.search(str(celda.value)), (celda.coordinate, celda.value)


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: D13 y D14
# ---------------------------------------------------------------------------------------------------------------------

@manejador(r'D13 de "I_y_II" tiene el tipo de dato texto y dice "(?P<texto>[^"]+)"')
def manejador_d13_texto(ctx: Escenario, texto: str) -> None:
    celda = hoja(ctx, HOJA_I)["D13"]
    ctx.extras["ultima_celda"] = (HOJA_I, "D13")
    assert celda.value == texto and celda.data_type == "s", (celda.value, celda.data_type)


@manejador(r'D13 de "I_y_II" dice los tres nombres en orden alfabético, con ajuste de texto y alineación arriba')
def manejador_d13_tres_nombres(ctx: Escenario) -> None:
    celda = hoja(ctx, HOJA_I)["D13"]
    assert celda.value == "Alejandra Beatriz Prueba Quispe, Bernardo Camilo Prueba Salazar, Carolina Daniela Prueba Valdivia", celda.value
    assert celda.alignment.wrap_text is True and celda.alignment.vertical == "top", celda.alignment


@then('la fila 13 de "I_y_II" mide 30 puntos')
def entonces_la_fila_13_mide_30(ctx: Escenario) -> None:
    assert hoja(ctx, HOJA_I).row_dimensions[13].height == 30


@manejador(r'D13 de "I_y_II" está vacía')
def manejador_d13_vacia(ctx: Escenario) -> None:
    sin_valor(ctx, "D13", HOJA_I)


@manejador(r'D13 no dice (?P<nombres>"[^"]+"(?:, "[^"]+")* ni "[^"]+")')
def manejador_d13_sin_nombres(ctx: Escenario, nombres: str) -> None:
    valor = texto_de(hoja(ctx, HOJA_I)["D13"])
    for nombre in re.findall(r'"([^"]+)"', nombres):
        assert nombre not in valor, valor


@manejador(r'D14 guarda la fecha (?P<fecha>[0-9]{4}-[0-9]{2}-[0-9]{2}) con el formato "dd/mm/yyyy"')
def manejador_d14_fecha(ctx: Escenario, fecha: str) -> None:
    celda = hoja(ctx, HOJA_I)["D14"]
    assert isinstance(celda.value, datetime) and celda.value.date().isoformat() == fecha, celda.value
    assert celda.number_format == "dd/mm/yyyy", celda.number_format


@manejador(r"D14 no es el 2026-12-10, el día en UTC, ni el 2026-12-05 de la primera declaración")
def manejador_d14_no_es(ctx: Escenario) -> None:
    assert hoja(ctx, HOJA_I)["D14"].value.date().isoformat() not in ("2026-12-10", "2026-12-05")


@manejador(r"D14 guarda el día de esa declaración")
def manejador_d14_dia_de_la_declaracion(ctx: Escenario) -> None:
    declarada, = ctx.api.dueno.execute("SELECT declarada_en AT TIME ZONE 'America/Lima' FROM abet.r18_declaracion"
                                       " ORDER BY declaracion_id DESC LIMIT 1").fetchone()
    celda = hoja(ctx, HOJA_I)["D14"]
    assert celda.value.date() == declarada.date() and celda.number_format == "dd/mm/yyyy", (celda.value, declarada)


@then('ninguna celda del libro contiene "coord.sinnombre@example.invalid"')
def entonces_libro_sin_el_correo(ctx: Escenario) -> None:
    for hoja_ in R.libro(ctx).worksheets:
        for celda in R.todas_las_celdas(hoja_):
            assert "coord.sinnombre@example.invalid" not in str(celda.value), (hoja_.title, celda.coordinate)
    for nombre, datos in partes_del_zip(ctx).items():
        assert b"coord.sinnombre@example.invalid" not in datos, nombre


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: privacidad y propiedades
# ---------------------------------------------------------------------------------------------------------------------

def partes_del_zip(ctx: Escenario) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(ctx.respuesta.content)) as libro:
        return {nombre: libro.read(nombre) for nombre in libro.namelist()}


def textos_de_un_xml(datos: bytes) -> list[str]:
    textos: list[str] = []
    for elemento in fromstring(datos).iter():
        textos += [t for t in (elemento.text, elemento.tail) if t and t.strip()]
        textos += [v for k, v in elemento.attrib.items() if k.rsplit("}", 1)[-1] in ATRIBUTOS_DE_TEXTO]
    return textos


@then("ningún nodo de texto ni atributo de texto libre de ninguna parte XML del zip contiene un número de 8 dígitos seguidos")
def entonces_sin_ocho_digitos(ctx: Escenario) -> None:
    for nombre, datos in partes_del_zip(ctx).items():
        if nombre.endswith((".xml", ".rels", ".vml")):
            for texto in textos_de_un_xml(datos):
                assert not OCHO_DIGITOS.search(texto), f"{nombre} trae un número de 8 dígitos en {texto[:40]!r}"


@then("ninguna parte del zip contiene algo con forma de correo")
def entonces_sin_correos(ctx: Escenario) -> None:
    for nombre, datos in partes_del_zip(ctx).items():
        assert not CORREO.search(datos.decode("utf-8", errors="ignore")), f"{nombre} trae un correo"


@then(parsers.re(r'ninguna celda dice "(?P<uno>[0-9]+)" ni "(?P<otro>[0-9]+)"'))
def entonces_ninguna_celda_dice_dos_codigos(ctx: Escenario, uno: str, otro: str) -> None:
    for hoja_ in R.libro(ctx).worksheets:
        for celda in R.todas_las_celdas(hoja_):
            assert uno not in str(celda.value) and otro not in str(celda.value), (hoja_.title, celda.coordinate)


def parte_xml(ctx: Escenario, nombre: str) -> Any:
    return fromstring(partes_del_zip(ctx)[nombre])


@then(parsers.re(r'docProps/core\.xml dice "ABET_SIS_MED" como creador y como último autor'))
def entonces_core_xml(ctx: Escenario) -> None:
    core = {e.tag.rsplit("}", 1)[-1]: e.text for e in parte_xml(ctx, "docProps/core.xml")}
    assert core["creator"] == "ABET_SIS_MED" and core["lastModifiedBy"] == "ABET_SIS_MED", core


@then("la fecha de creación es la hora en que se generó el libro y no la fecha fija de la plantilla")
def entonces_fecha_de_creacion(ctx: Escenario) -> None:
    creada = R.libro(ctx).properties.created
    ahora = datetime.now(timezone.utc).replace(tzinfo=None)
    assert abs((ahora - creada).total_seconds()) < 300, (creada, ahora)
    plantilla = __import__("openpyxl").load_workbook(RAIZ / "plantillas" / "R018_oficial.xlsx").properties.created
    assert creada != plantilla


@then("docProps/app.xml no trae Company")
def entonces_app_xml(ctx: Escenario) -> None:
    assert not [e for e in parte_xml(ctx, "docProps/app.xml").iter() if e.tag.rsplit("}", 1)[-1] == "Company"]


@then("xl/workbook.xml no trae absPath ni revisionPtr")
def entonces_workbook_xml(ctx: Escenario) -> None:
    datos = partes_del_zip(ctx)["xl/workbook.xml"].decode("utf-8")
    assert "absPath" not in datos and "revisionPtr" not in datos


@then(parsers.re(r'ninguna relación del zip tiene TargetMode "External", y el libro no trae el nombre definido "Asignatura" ni hojas '
                 r"ocultas ni comentarios"))
def entonces_sin_vinculos_ni_ocultas(ctx: Escenario) -> None:
    partes = partes_del_zip(ctx)
    for nombre, datos in partes.items():
        if nombre.endswith(".rels"):
            assert b'TargetMode="External"' not in datos, nombre
        assert "comments" not in nombre.lower(), nombre
    libro = R.libro(ctx)
    assert all(hoja_.sheet_state == "visible" for hoja_ in libro.worksheets)
    assert "Asignatura" not in libro.defined_names
    assert b'name="Asignatura"' not in partes["xl/workbook.xml"]


@then(parsers.re(r'"(?P<nombre>[^"]+)" aparece solo en D13 de "I_y_II"'))
def entonces_nombre_solo_en_d13(ctx: Escenario, nombre: str) -> None:
    ctx.extras["nombre_de_persona"] = nombre
    donde = [(h.title, c.coordinate) for h in R.libro(ctx).worksheets for c in R.todas_las_celdas(h) if nombre in str(c.value)]
    assert donde == [(HOJA_I, "D13")], donde


@then('no aparece en "III_y_IV", en "Resumen por categorías", en "Constancia", en las propiedades del libro ni en el nombre del archivo')
def entonces_nombre_en_ningun_otro_lado(ctx: Escenario) -> None:
    nombre = ctx.extras["nombre_de_persona"]
    for hoja_ in (HOJA_III, HOJA_RESUMEN, HOJA_CONSTANCIA):
        for celda in R.todas_las_celdas(R.libro(ctx)[hoja_]):
            assert nombre not in str(celda.value), (hoja_, celda.coordinate)
    partes = partes_del_zip(ctx)
    assert nombre.encode() not in partes["docProps/core.xml"] and nombre.encode() not in partes["docProps/app.xml"]
    assert nombre not in nombre_del_archivo(ctx)


# ---------------------------------------------------------------------------------------------------------------------
# Complemento de US-277 sin base: el día de D14 no depende de la zona horaria de la conexión
# ---------------------------------------------------------------------------------------------------------------------

def test_el_dia_de_d14_es_el_de_lima_aunque_la_conexion_entregue_utc() -> None:
    """La base entrega la fecha en la zona de la sesión, que puede ser UTC. 2026-12-11 04:30 UTC es el 2026-12-10 23:30 en Lima, y
    2026-12-10 20:00 UTC es el mismo 2026-12-10 a las 15:00. Los esperados salen de restar cinco horas a mano, no de r18.py."""
    from datetime import date

    from abet_carga import r18

    assert r18._dia_de_lima(datetime(2026, 12, 11, 4, 30, tzinfo=timezone.utc)) == date(2026, 12, 10)
    assert r18._dia_de_lima(datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)) == date(2026, 12, 10)
    assert r18._dia_de_lima(datetime(2026, 12, 11, 5, 10, tzinfo=timezone.utc)) == date(2026, 12, 11)
