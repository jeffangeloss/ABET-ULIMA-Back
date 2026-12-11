"""Pasos de r18_resumen_por_categorias.feature (US-275 de la spec 022, T342), con pytest-bdd en español.

El .feature manda. Cada «Entonces» lee la hoja «Resumen por categorías» del libro que descarga la ruta 22, y los esperados están escritos a
mano desde el .feature, nunca calculados con abet_carga/r18.py. Los pasos compartidos y el vocabulario de lo que declaró cada sección
(VOCABULARIO_5_1) viven en tests/aceptacion/pasos/pasos_r18_oficial.py, y el mundo de datos inventados lo materializa
tests/r18_de_prueba.py en el primer «Cuando».
"""

from __future__ import annotations

import re
from typing import Any

from pytest_bdd import given, parsers, scenario, then

from .pasos_r18_oficial import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_r18_oficial import HOJA_RESUMEN, R, VOCABULARIO_5_1, declarar_vocabulario, hoja

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/r18_resumen_por_categorias.feature"
COLUMNAS = ["Contenido", "Metodología", "Alumnos", "Articulación curricular", "Sin clasificar", "Textos"]
FILAS = ["Oportunidad de mejora · Causas", "Oportunidad de mejora · Acciones", "Buena práctica · Causas", "Buena práctica · Acciones"]
NOTA = ("Un texto con varias categorías cuenta una vez en cada una de ellas y una sola vez en «Textos», así que la suma por categoría "
        "puede superar el número de textos.")
SIN_TEXTOS = "Sin textos declarados en este indicador."
CATEGORIAS = {"CONTENIDO": "Contenido", "METODOLOGIA": "Metodología", "ALUMNOS": "Alumnos"}


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "La hoja va tercera, después de las dos hojas oficiales, y el libro no trae las hojas del R-18 propuesto")
def test_la_hoja_va_tercera_despues_de_las_dos_hojas_oficiales_y_el_libro_no_trae_las_hoj() -> None:
    """US-275."""


@scenario(FEATURE, "El conteo separa oportunidades y buenas prácticas, causas y acciones")
def test_el_conteo_separa_oportunidades_y_buenas_practicas_causas_y_acciones() -> None:
    """US-275."""


@scenario(FEATURE, "Un texto con varias categorías cuenta una vez en cada una y una vez en «Textos»")
def test_un_texto_con_varias_categorias_cuenta_una_vez_en_cada_una_y_una_vez_en_textos() -> None:
    """US-275."""


@scenario(FEATURE, "Las columnas de categorías siguen el orden del catálogo")
def test_las_columnas_de_categorias_siguen_el_orden_del_catalogo() -> None:
    """US-275."""


@scenario(FEATURE, "Cada texto ocupa una fila con su sección, su tipo, su campo y sus categorías")
def test_cada_texto_ocupa_una_fila_con_su_seccion_su_tipo_su_campo_y_sus_categorias() -> None:
    """US-275."""


@scenario(FEATURE, "Los textos van ordenados por tipo, campo y sección")
def test_los_textos_van_ordenados_por_tipo_campo_y_seccion() -> None:
    """US-275."""


@scenario(FEATURE, "Un texto de muchas líneas ocupa filas seguidas de 27 líneas o menos y no pierde ninguna")
def test_un_texto_de_muchas_lineas_ocupa_filas_seguidas_de_27_lineas_o_menos_y_no_pierde() -> None:
    """US-275, corrección del PR 129 (D4)."""


@scenario(FEATURE, "Un párrafo largo no se parte por la mitad y pasa entero a la fila siguiente")
def test_un_parrafo_largo_no_se_parte_por_la_mitad_y_pasa_entero_a_la_fila_siguiente() -> None:
    """US-275, corrección del PR 129 (D4)."""


@scenario(FEATURE, "Una declaración anterior a V1_17 cuenta en «Sin clasificar» de su tipo y de sus dos campos")
def test_una_declaracion_anterior_a_v1_17_cuenta_en_sin_clasificar_de_su_tipo_y_de_sus_do() -> None:
    """US-275."""


@scenario(FEATURE, "Cada PI con calificados tiene su bloque, en el orden de SO y PI")
def test_cada_pi_con_calificados_tiene_su_bloque_en_el_orden_de_so_y_pi() -> None:
    """US-275."""


@scenario(FEATURE, "Un PI que ninguna sección califica no trae textos declarados")
def test_un_pi_que_ninguna_seccion_califica_no_trae_textos_declarados() -> None:
    """US-275."""


@scenario(FEATURE, "Entra solo la declaración vigente de cada sección")
def test_entra_solo_la_declaracion_vigente_de_cada_seccion() -> None:
    """US-275."""


@scenario(FEATURE, "Un borrador sin declarar no entra en la hoja")
def test_un_borrador_sin_declarar_no_entra_en_la_hoja() -> None:
    """US-275."""


@scenario(FEATURE, "El análisis del curso no entra en los conteos de las secciones")
def test_el_analisis_del_curso_no_entra_en_los_conteos() -> None:
    """US-275, enmienda del 2026-12-11 (K5)."""


@scenario(FEATURE, "El análisis del curso va en dos filas «Curso» después de las filas de las secciones, con su tipo y sus categorías")
def test_el_analisis_del_curso_va_en_dos_filas_curso() -> None:
    """US-275, enmienda del 2026-12-11 (K5)."""


@scenario(FEATURE, "Un análisis del curso sin categorías sale como «Sin clasificar» en sus filas «Curso»")
def test_un_analisis_del_curso_sin_categorias_sale_sin_clasificar() -> None:
    """US-275, enmienda del 2026-12-11 (K5)."""


@scenario(FEATURE, "Un curso de una sección no trae filas «Curso»")
def test_un_curso_de_una_seccion_no_trae_filas_curso() -> None:
    """US-275, enmienda del 2026-12-11 (K5)."""


@scenario(FEATURE, "Un curso de una sección cuenta lo que declaró esa sección")
def test_un_curso_de_una_seccion_cuenta_lo_que_declaro_esa_seccion() -> None:
    """US-275."""


@scenario(FEATURE, "Un texto que empieza por un signo de fórmula sale como texto")
def test_un_texto_que_empieza_por_un_signo_de_formula_sale_como_texto() -> None:
    """US-275."""


@scenario(FEATURE, "La hoja nombra a cada sección por su número, sin su profesor, sin quien declaró y sin datos de estudiantes")
def test_la_hoja_nombra_a_cada_seccion_por_su_numero_sin_su_profesor_sin_quien_declaro_y() -> None:
    """US-275."""




# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given("que las declaraciones vigentes de los R-17 de las tres secciones son las del vocabulario")
def dado_vocabulario(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    assert [s.numero for s in c.secciones] == ["901", "902", "903"]
    declarar_vocabulario(c, "5.1", VOCABULARIO_5_1)
    # Con la meta en 80, la 901 logra 80,0 % y declara «Buena práctica», y la 902 y la 903 logran 70,0 % y declaran «Oportunidad de mejora».
    assert [R.cifras_de(c, s, "5.1")[2] for s in c.secciones] == [16, 14, 28]


@given("que la 902 declaró el PI 5.1 antes de V1_17, con las dos listas de categorías vacías")
def dado_902_antes_de_v1_17(ctx: Escenario) -> None:
    R.seccion(R.curso(ctx, R.CURSO), "902").declaracion_antigua = True


@given(parsers.re(r'que la 901 declaró dos veces el PI 5\.1 y la segunda declaración cambia su causa a "(?P<causa>[^"]+)" con la categoría '
                  r"(?P<categoria>[A-Z_]+)"))
def dado_901_declaro_dos_veces(ctx: Escenario, causa: str, categoria: str) -> None:
    s = R.seccion(R.curso(ctx, R.CURSO), "901")
    (primera, _), (accion, de_accion) = VOCABULARIO_5_1["901"]
    s.extra_r17 = [{"5.1": (primera, accion)}]
    s.textos["5.1"] = (causa, accion)
    s.categorias["5.1"] = ([categoria], list(de_accion))


def _declarar_la_causa_de_la_902(ctx: Escenario, causa: str) -> None:
    """La causa de la 902 en el PI 5.1 pasa a ser el texto largo, con la acción y las categorías del vocabulario."""
    s = R.seccion(R.curso(ctx, R.CURSO), "902")
    s.textos["5.1"] = (causa, s.textos["5.1"][1])
    ctx.extras["texto_largo"] = causa


@given(parsers.re(r"que la 902 declaró en el PI 5\.1 una causa de (?P<n>[0-9]+) viñetas de una línea cada una, «- Punto 01», «- Punto 02» "
                  r"y así hasta la última"))
def dado_causa_de_n_vinetas(ctx: Escenario, n: str) -> None:
    _declarar_la_causa_de_la_902(ctx, "\n".join(f"- Punto {k:02d}" for k in range(1, int(n) + 1)))


@given(parsers.re(r"que la 902 declaró en el PI 5\.1 una causa de (?P<n>[0-9]+) viñetas de una línea cada una y, debajo, un párrafo de "
                  r"(?P<largo>[0-9]+) caracteres sin saltos de línea"))
def dado_causa_con_un_parrafo(ctx: Escenario, n: str, largo: str) -> None:
    parrafo = " ".join(["práctica"] * 60)
    assert len(parrafo) == int(largo), len(parrafo)
    _declarar_la_causa_de_la_902(ctx, "\n".join([*(f"- Punto {k:02d}" for k in range(1, int(n) + 1)), parrafo]))


@given(parsers.re(r'que la profesora de la 902 guarda un borrador nuevo del PI 5\.1 con la causa "(?P<causa>[^"]+)"'))
def dado_borrador_nuevo(ctx: Escenario, causa: str) -> None:
    def guardar(d: Any, mundo: dict[str, Any]) -> None:
        carga = mundo["carga"][(R.CURSO, "902")]
        filas = d.execute("UPDATE abet.mejora_borrador_pi SET causa = %s WHERE carga_id = %s AND pi_id ="
                          " (SELECT pi_id FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = '5.1') RETURNING 1",
                          (causa, carga, carga)).fetchall()
        assert len(filas) == 1, "el borrador de la 902 en el PI 5.1 no existe"

    R.estado(ctx)["despues"].append(guardar)


@given(parsers.re(r'que 999002 tiene en 2026-2 solo la sección 901, con su R-17 completo y META_LOGRO (?P<m>[0-9]+)'))
def dado_999002_con_meta(ctx: Escenario, m: str) -> None:
    c = R.curso(ctx, R.UNA)
    c.pis = ["5.1"]
    c.secciones = [R.Seccion("901", conjunto=c.conjunto)]
    R.con_conjunto(c, meta=int(m) / 100)


@given(parsers.re(r'que su declaración vigente del PI 5\.1 es "Oportunidad de mejora" con la causa "(?P<causa>[^"]+)" \[(?P<de_causa>[A-Z_]+)\] '
                  r'y la acción "(?P<accion>[^"]+)" \[(?P<de_accion>[A-Z_]+)\]'))
def dado_su_declaracion_vigente(ctx: Escenario, causa: str, de_causa: str, accion: str, de_accion: str) -> None:
    c = R.curso(ctx, R.UNA)
    s = c.secciones[0]
    # El tipo sale del semáforo de la carga: 14 de 20 es 70,0 %, debajo de la meta de 80.
    s.cifras["5.1"] = R.niveles(6, 14)
    s.textos["5.1"] = (causa, accion)
    s.categorias["5.1"] = ([de_causa], [de_accion])


@given(parsers.re(r'que la 902 declara en el PI 5\.1 la acción "(?P<accion>[^"]+)"'))
def dado_902_declara_la_accion(ctx: Escenario, accion: str) -> None:
    s = R.seccion(R.curso(ctx, R.CURSO), "902")
    s.textos["5.1"] = (s.textos["5.1"][0], accion)
    ctx.extras["texto_con_signo"] = accion


@given(parsers.re(r'que la 901 la dicta "(?P<correo>[^"]+)" con nombre "(?P<nombre>[^"]+)" y declaró la cuenta "(?P=correo)"'))
def dado_901_la_dicta(ctx: Escenario, correo: str, nombre: str) -> None:
    R.seccion(R.curso(ctx, R.CURSO), "901").profesores = [(correo, nombre)]


@given("que los estudiantes de las tres secciones tienen códigos del 99000001 al 99000080")
def dado_codigos_de_estudiante(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    assert sum(sum(R.cifras_de(c, s, "5.1")[:5]) for s in c.secciones) == 80
    R.estado(ctx)["primer_estudiante"] = 99000001


# ---------------------------------------------------------------------------------------------------------------------
# Lectura de la hoja
# ---------------------------------------------------------------------------------------------------------------------

def filas_de(ctx: Escenario) -> list[list[Any]]:
    return [[celda.value for celda in fila] for fila in hoja(ctx, HOJA_RESUMEN).iter_rows()]


def titulo(pi: str) -> str:
    return f"Conteo por categoría del PI {pi}"


def fila_del_cuadro(ctx: Escenario, pi: str) -> int:
    """Número de fila (desde 1) de la cabecera del cuadro de conteos del PI."""
    encontradas = [n for n, fila in enumerate(filas_de(ctx), start=1) if fila[0] == titulo(pi)]
    assert len(encontradas) == 1, f"la hoja trae {len(encontradas)} cuadros del PI {pi}"
    return encontradas[0]


def pi_actual(ctx: Escenario, pi: str | None = None) -> str:
    if pi is not None:
        ctx.extras["pi_resumen"] = pi
    return ctx.extras.get("pi_resumen", "5.1")


def conteo(ctx: Escenario, pi: str, fila: str) -> list[Any]:
    inicio = fila_del_cuadro(ctx, pi)
    hoja_ = filas_de(ctx)
    assert fila in FILAS, fila
    cuadro = {f[0]: f[1:7] for f in hoja_[inicio:inicio + 4]}
    return cuadro[fila]


def bloque_de_textos(ctx: Escenario, pi: str) -> list[list[Any]]:
    """Las filas de texto de las secciones del bloque del PI, sin la cabecera y sin las filas «Curso» (enmienda del 2026-12-11)."""
    return [fila for fila in bloque_con_el_curso(ctx, pi) if str(fila[0]) != "Curso"]


def bloque_con_el_curso(ctx: Escenario, pi: str) -> list[list[Any]]:
    """Todas las filas de texto del bloque del PI, las de las secciones y después las del análisis del curso."""
    filas = filas_de(ctx)
    inicio = fila_del_cuadro(ctx, pi)
    siguiente = next((n for n in range(inicio, len(filas)) if filas[n][0] and str(filas[n][0]).startswith("Conteo por categoría del PI")),
                     len(filas))
    cuerpo = filas[inicio:siguiente]
    cabecera = [n for n, f in enumerate(cuerpo) if f[0] == "Sección"]
    if not cabecera:
        return []
    resultado = []
    for fila in cuerpo[cabecera[0] + 1:]:
        if fila[0] is None:
            break
        resultado.append(fila)
    return resultado


def cifras_de_la_frase(texto: str) -> list[int]:
    return [int(n) for n in re.findall(r"[0-9]+", texto)]


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: hojas del libro
# ---------------------------------------------------------------------------------------------------------------------

@then('las hojas son "I_y_II", "III_y_IV", "Resumen por categorías" y "Constancia", en ese orden')
def entonces_las_hojas(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert R.libro(ctx).sheetnames == ["I_y_II", "III_y_IV", "Resumen por categorías", "Constancia"]


@then(parsers.re(r'el libro no trae (?P<nombres>"[^"]+"(?:, "[^"]+")* ni "[^"]+")'))
def entonces_sin_las_hojas_propuestas(ctx: Escenario, nombres: str) -> None:
    sobran = [n for n in re.findall(r'"([^"]+)"', nombres) if n in R.libro(ctx).sheetnames]
    assert not sobran, sobran


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: conteos
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r'el cuadro "Conteo por categoría del PI (?P<pi>[0-9.]+)" de "Resumen por categorías" trae, en las columnas Contenido, '
                 r"Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos»"))
def entonces_el_cuadro_trae(ctx: Escenario, pi: str) -> None:
    pi_actual(ctx, pi)
    fila = filas_de(ctx)[fila_del_cuadro(ctx, pi) - 1]
    assert fila[0] == titulo(pi) and fila[1:7] == COLUMNAS, fila[:8]
    assert [f[0] for f in filas_de(ctx)[fila_del_cuadro(ctx, pi):][:4]] == FILAS


@then(parsers.re(r"la fila «(?P<fila>[^»]+)» (?:del PI (?P<pi>[0-9.]+) )?dice (?P<cifras>[0-9]+(?:, [0-9]+)* y [0-9]+)"))
def entonces_la_fila_dice(ctx: Escenario, fila: str, pi: str | None, cifras: str) -> None:
    pi = pi_actual(ctx, pi)
    esperadas = cifras_de_la_frase(cifras)
    obtenidas = conteo(ctx, pi, fila)
    assert obtenidas == esperadas, f"{fila} del PI {pi} dice {obtenidas} y se esperaba {esperadas}"
    assert all(isinstance(v, int) and not isinstance(v, bool) for v in obtenidas)


@then(parsers.re(r"en la fila «(?P<fila>[^»]+)» del PI (?P<pi>[0-9.]+), la suma de Contenido, Metodología, Alumnos y Articulación curricular "
                 r"es (?P<suma>[0-9]+) y «Textos» es (?P<textos>[0-9]+)"))
def entonces_suma_y_textos(ctx: Escenario, fila: str, pi: str, suma: str, textos: str) -> None:
    pi_actual(ctx, pi)
    obtenidas = conteo(ctx, pi, fila)
    assert sum(obtenidas[:4]) == int(suma) and obtenidas[5] == int(textos), obtenidas


@then(parsers.re(r'la nota junto al cuadro dice "(?P<nota>[^"]+)"'))
def entonces_la_nota(ctx: Escenario, nota: str) -> None:
    assert nota == NOTA, "el .feature y el arnés dicen distinto"
    pi = pi_actual(ctx)
    # La nota va justo debajo de las cuatro filas del cuadro, en la columna A.
    assert filas_de(ctx)[fila_del_cuadro(ctx, pi) + 4][0] == nota


@then(parsers.re(r"la cabecera del cuadro de conteos del PI (?P<pi>[0-9.]+) trae en este orden Contenido, Metodología, Alumnos, "
                 r"Articulación curricular, «Sin clasificar» y «Textos»"))
def entonces_la_cabecera(ctx: Escenario, pi: str) -> None:
    assert filas_de(ctx)[fila_del_cuadro(ctx, pi) - 1][1:7] == COLUMNAS


@then(parsers.re(r"la hoja trae el cuadro \"Conteo por categoría del PI (?P<antes>[0-9.]+)\" antes que el de "
                 r"\"Conteo por categoría del PI (?P<despues>[0-9.]+)\""))
def entonces_orden_de_cuadros(ctx: Escenario, antes: str, despues: str) -> None:
    assert fila_del_cuadro(ctx, antes) < fila_del_cuadro(ctx, despues)


@then(parsers.re(r"las dos filas de «Buena práctica» del PI (?P<pi>[0-9.]+) dicen 0, 0, 0, 0, 0 y 0"))
def entonces_buena_practica_en_ceros(ctx: Escenario, pi: str) -> None:
    for fila in FILAS[2:]:
        assert conteo(ctx, pi, fila) == [0] * 6, fila


@then(parsers.re(r'el bloque del PI (?P<pi>[0-9.]+) dice "Sin textos declarados en este indicador\."'))
def entonces_sin_textos(ctx: Escenario, pi: str) -> None:
    pi_actual(ctx, pi)
    filas = filas_de(ctx)
    inicio = fila_del_cuadro(ctx, pi)
    assert SIN_TEXTOS in [f[0] for f in filas[inicio:inicio + 8]]
    assert bloque_de_textos(ctx, pi) == []


@then("su cuadro de conteos trae ceros en las seis columnas de sus cuatro filas")
def entonces_ceros(ctx: Escenario) -> None:
    for fila in FILAS:
        assert conteo(ctx, pi_actual(ctx), fila) == [0] * 6, fila


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: textos
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"el bloque del PI (?P<pi>[0-9.]+) trae 6 filas de texto de las secciones, tres causas y tres acciones"))
def entonces_seis_filas(ctx: Escenario, pi: str) -> None:
    pi_actual(ctx, pi)
    filas = bloque_de_textos(ctx, pi)
    assert len(filas) == 6 and [f[2] for f in filas].count("Causa") == 3 and [f[2] for f in filas].count("Acción") == 3, filas


def fila_de_texto(ctx: Escenario, numero: str, campo: str) -> list[Any]:
    campo = {"causa": "Causa", "acción": "Acción"}[campo]
    encontradas = [f for f in bloque_de_textos(ctx, pi_actual(ctx)) if str(f[0]) == numero and f[2] == campo]
    assert len(encontradas) == 1, f"el bloque trae {len(encontradas)} filas de {campo} de la {numero}"
    return encontradas[0]


@then(parsers.re(r"la (?P<campo>causa|acción) de la (?P<numero>[0-9]{3}) dice Sección (?P=numero), Tipo «(?P<tipo>[^»]+)», Campo «(?P<nombre>[^»]+)», "
                 r"Categorías «(?P<categorias>[^»]+)» y el texto «(?P<texto>[^»]+)»"))
def entonces_la_fila_de_texto(ctx: Escenario, campo: str, numero: str, tipo: str, nombre: str, categorias: str, texto: str) -> None:
    fila = fila_de_texto(ctx, numero, campo)
    assert (str(fila[0]), fila[1], fila[2], fila[3], fila[5]) == (numero, tipo, nombre, categorias, texto), fila


@then("un texto con dos categorías aparece en una sola fila")
def entonces_una_sola_fila(ctx: Escenario) -> None:
    filas = [f for f in bloque_de_textos(ctx, pi_actual(ctx)) if f[5] == VOCABULARIO_5_1["903"][0][0]]
    assert len(filas) == 1


@then(parsers.re(r"las filas del bloque del PI (?P<pi>[0-9.]+) van en este orden, Oportunidad de mejora · Causa de la 902, la 903, "
                 r"Oportunidad de mejora · Acción de la 902, la 903, Buena práctica · Causa de la 901 y Buena práctica · Acción de la 901"))
def entonces_orden_de_filas(ctx: Escenario, pi: str) -> None:
    obtenido = [(f[1], f[2], str(f[0])) for f in bloque_de_textos(ctx, pi)]
    assert obtenido == [("Oportunidad de mejora", "Causa", "902"), ("Oportunidad de mejora", "Causa", "903"),
                        ("Oportunidad de mejora", "Acción", "902"), ("Oportunidad de mejora", "Acción", "903"),
                        ("Buena práctica", "Causa", "901"), ("Buena práctica", "Acción", "901")], obtenido


@then("la causa y la acción de la 902 dicen «Sin clasificar» en la columna Categorías")
def entonces_902_sin_clasificar(ctx: Escenario) -> None:
    for campo in ("causa", "acción"):
        assert fila_de_texto(ctx, "902", campo)[3] == "Sin clasificar"


@then(parsers.re(r'el bloque del PI (?P<pi>[0-9.]+) trae para la 901 la causa "(?P<causa>[^"]+)" con la categoría «(?P<categoria>[^»]+)»'))
def entonces_901_con_la_causa_nueva(ctx: Escenario, pi: str, causa: str, categoria: str) -> None:
    pi_actual(ctx, pi)
    fila = fila_de_texto(ctx, "901", "causa")
    assert (fila[3], fila[5]) == (categoria, causa), fila


@then(parsers.re(r'la 902 sigue con su causa declarada "(?P<causa>[^"]+)"'))
def entonces_902_sigue(ctx: Escenario, causa: str) -> None:
    assert fila_de_texto(ctx, "902", "causa")[5] == causa


@given("que el análisis del curso se declaró sin categorías")
def dado_el_analisis_sin_categorias(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    assert c.categorias_analisis == {} and c.declara_analisis


def filas_del_curso(ctx: Escenario, pi: str) -> list[list[Any]]:
    return [fila for fila in bloque_con_el_curso(ctx, pi) if str(fila[0]) == "Curso"]


@then(parsers.re(r"el bloque del PI (?P<pi>[0-9.]+) trae, después de las 6 filas de las secciones, dos filas con Sección «Curso», la causa y "
                 r"luego la acción"))
def entonces_dos_filas_curso(ctx: Escenario, pi: str) -> None:
    pi_actual(ctx, pi)
    todas = bloque_con_el_curso(ctx, pi)
    assert len(todas) == 8, todas
    assert all(str(f[0]) != "Curso" for f in todas[:6]), todas
    assert [(str(f[0]), f[2]) for f in todas[6:]] == [("Curso", "Causa"), ("Curso", "Acción")], todas


@then(parsers.re(r"la (?P<campo>causa|acción) del curso dice Tipo «(?P<tipo>[^»]+)», Campo «(?P<nombre>[^»]+)», Categorías «(?P<categorias>[^»]+)» "
                 r"y el texto «(?P<texto>[^»]+)»"))
def entonces_la_fila_del_curso(ctx: Escenario, campo: str, tipo: str, nombre: str, categorias: str, texto: str) -> None:
    filas = [f for f in filas_del_curso(ctx, pi_actual(ctx)) if f[2] == nombre]
    assert len(filas) == 1, filas
    assert (filas[0][1], filas[0][3], filas[0][5]) == (tipo, categorias, texto), filas[0]


@then(parsers.re(r"la causa y la acción del curso del PI (?P<pi>[0-9.]+) dicen «Sin clasificar» en la columna Categorías"))
def entonces_el_curso_sin_clasificar(ctx: Escenario, pi: str) -> None:
    filas = filas_del_curso(ctx, pi)
    assert [(f[2], f[3]) for f in filas] == [("Causa", "Sin clasificar"), ("Acción", "Sin clasificar")], filas


@then(parsers.re(r"ninguna fila del bloque del PI (?P<pi>[0-9.]+) trae «Curso» en la columna Sección"))
def entonces_sin_filas_curso(ctx: Escenario, pi: str) -> None:
    assert filas_del_curso(ctx, pi) == [] and len(bloque_con_el_curso(ctx, pi)) == 2


@then("los conteos del PI 5.1 siguen contando 6 textos, los de las tres secciones")
def entonces_seis_textos(ctx: Escenario) -> None:
    assert sum(conteo(ctx, "5.1", fila)[5] for fila in FILAS) == 6
    assert len(bloque_de_textos(ctx, "5.1")) == 6


@then("el bloque trae dos filas de texto, las dos con Sección 901")
def entonces_dos_filas(ctx: Escenario) -> None:
    filas = bloque_de_textos(ctx, "5.1")
    assert len(filas) == 2 and {str(f[0]) for f in filas} == {"901"} and {f[2] for f in filas} == {"Causa", "Acción"}, filas


@then("la celda de esa acción en \"Resumen por categorías\" tiene el tipo de dato texto y el mismo texto")
def entonces_la_celda_de_la_accion(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_RESUMEN)
    filas = [n for n, f in enumerate(filas_de(ctx), start=1) if str(f[0]) == "902" and f[2] == "Acción"]
    assert len(filas) == 1
    celda = hoja_[f"F{filas[0]}"]
    ctx.extras["ultima_celda"] = (HOJA_RESUMEN, celda.coordinate)
    assert celda.value == ctx.extras["texto_con_signo"] and celda.data_type == "s", (celda.value, celda.data_type)


@then(parsers.re(r'ninguna celda de "Resumen por categorías" dice "Ana Prueba", "profesor\.901@example\.invalid" ni un código de estudiante'))
def entonces_sin_personas(ctx: Escenario) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_RESUMEN)):
        texto = str(celda.value)
        assert "Ana Prueba" not in texto and "profesor.901@example.invalid" not in texto, celda.coordinate
        assert not re.search(r"(?<!\d)\d{8}(?!\d)", texto), celda.coordinate


@then(parsers.re(r'la hoja no trae las columnas "Declarada por", "declarada_por", "Responsable" ni "Plazo"'))
def entonces_sin_columnas(ctx: Escenario) -> None:
    textos = {str(c.value) for c in R.todas_las_celdas(hoja(ctx, HOJA_RESUMEN))}
    assert not textos & {"Declarada por", "declarada_por", "Responsable", "Plazo"}


@then(parsers.re(r'ninguna celda de la hoja dice "(?P<texto>[^"]+)"'))
def entonces_ninguna_celda_de_la_hoja(ctx: Escenario, texto: str) -> None:
    for celda in R.todas_las_celdas(hoja(ctx, HOJA_RESUMEN)):
        assert texto not in str(celda.value), f"{celda.coordinate} dice {celda.value!r}"


# D4. Un texto largo del R-17 ocupa filas seguidas, partido en sus saltos de línea. Las líneas se cuentan a mano, a 63 caracteres por
# línea (la columna Texto mide 70 de ancho y se usa el 90 %), y cada fila mide 15 puntos por línea, con 30 como mínimo.

CARACTERES_POR_LINEA = 63
ALTO_POR_LINEA = 15


def lineas_a_mano(texto: str) -> int:
    return sum(max(1, -(-len(renglon) // CARACTERES_POR_LINEA)) for renglon in texto.split("\n"))


def filas_de_la_causa_de_la_902(ctx: Escenario) -> list[tuple[int, list[Any]]]:
    """Las filas de texto de la causa de la 902 en el bloque del PI 5.1, con su número de fila en la hoja, que deben ser seguidas."""
    todas = [(n, f) for n, f in enumerate(filas_de(ctx), start=1) if str(f[0]) == "902" and f[2] == "Causa"]
    assert todas, "el bloque no trae filas de la causa de la 902"
    assert [n for n, _ in todas] == list(range(todas[0][0], todas[0][0] + len(todas))), [n for n, _ in todas]
    return todas


@then(parsers.re(r"la causa de la 902 ocupa filas seguidas del bloque del PI 5\.1 con (?P<reparto>[0-9]+(?:, [0-9]+)*(?: y [0-9]+)?) líneas"))
def entonces_filas_seguidas_con_su_reparto(ctx: Escenario, reparto: str) -> None:
    esperado = [int(n) for n in re.findall(r"[0-9]+", reparto)]
    obtenido = [lineas_a_mano(str(f[5])) for _, f in filas_de_la_causa_de_la_902(ctx)]
    assert obtenido == esperado, f"las filas de la causa de la 902 miden {obtenido} líneas y se esperaba {esperado}"
    assert all(n <= 27 for n in obtenido)


@then('ninguna fila de texto de "Resumen por categorías" mide más de 409 puntos y cada una mide 15 puntos por línea, con 30 como mínimo')
def entonces_alto_de_las_filas_de_texto(ctx: Escenario) -> None:
    hoja_ = hoja(ctx, HOJA_RESUMEN)
    for fila, dimension in hoja_.row_dimensions.items():
        assert dimension.height is None or dimension.height <= 409, (fila, dimension.height)
    for numero, f in filas_de_la_causa_de_la_902(ctx):
        esperado = ALTO_POR_LINEA * max(lineas_a_mano(str(f[5])), 2)
        assert hoja_.row_dimensions[numero].height == esperado, (numero, hoja_.row_dimensions[numero].height, esperado)


@then('las filas de la causa de la 902 repiten Sección 902, Tipo «Oportunidad de mejora», Campo «Causa» y Categorías «Alumnos»')
def entonces_las_filas_repiten_el_encabezado(ctx: Escenario) -> None:
    for _, f in filas_de_la_causa_de_la_902(ctx):
        assert (str(f[0]), f[1], f[2], f[3]) == ("902", "Oportunidad de mejora", "Causa", "Alumnos"), f


@then("las filas de la causa de la 902, unidas por saltos de línea, dicen el texto completo de la causa")
def entonces_el_texto_completo(ctx: Escenario) -> None:
    unido = "\n".join(str(f[5]) for _, f in filas_de_la_causa_de_la_902(ctx))
    assert unido == ctx.extras["texto_largo"]


@then("«Textos» del PI 5.1 suma 6, uno por texto y no uno por fila")
def entonces_textos_suman_seis(ctx: Escenario) -> None:
    assert sum(conteo(ctx, "5.1", fila)[5] for fila in FILAS) == 6
