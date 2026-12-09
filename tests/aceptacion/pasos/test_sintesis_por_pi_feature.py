"""Pasos de r18_sintesis_bloque.feature y r18_sintesis_conteos.feature, la hoja «Síntesis por PI» del R-18 propuesto (spec 017, T037 a T039).

El .feature manda. Cada escenario trabaja en una copia de la base desechable «doble_rol» de conftest.py (los datos de 2026-2,
direccion.amb con alcance de la carrera AMB), en el clúster desechable de tests/cluster_desechable.py y nunca en localhost:5432.
Las cargas PUBLICADA y las declaraciones se arman con C.publicar() y C.declarar() (que ya recibe categorías), y la descarga es
GET /api/resumen-curso/r18.xlsx de la coordinación. La hoja se lee con openpyxl por sus rótulos, no por coordenadas: cada bloque
empieza en la fila «SO n · PI x.y» de la columna A y sus campos se buscan por el texto de esa columna.

Los datos son inventados (códigos de estudiante desde 99 000 001, correos @example.invalid). Con el conjunto R-2026-BORRADOR, que
trae meta 0,80 y nivel esperado 3, las secciones de 11 alumnos de LOGRADOS dan, en 450002, 5.1 en 72,7 % (16 de 22), 5.2 en
59,1 % (13 de 22) y 5.3 en 81,8 % (18 de 22), como dice el vocabulario del .feature, y _cifras_de_la_base() lo recalcula desde
abet.v_r17_por_pi en cada mundo en que lo usa. Los totales esperados salen de las filas de abet.mejora_declaracion_pi y de un
conteo escrito aquí, nunca del código que se prueba.
"""

from __future__ import annotations

import io
import logging
import re
import sys
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

import pytest
from openpyxl import load_workbook
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import categorias, r17, r18

Escenario = Any
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
BLOQUE = "specs/017-clasificacion-y-sintesis/aceptacion/r18_sintesis_bloque.feature"
CONTEOS = "specs/017-clasificacion-y-sintesis/aceptacion/r18_sintesis_conteos.feature"
RUTA = "/api/resumen-curso/r18.xlsx"
RUTA_20 = "/api/resumen-curso"
PERIODO = "2026-2"
HOJA = "Síntesis por PI"
HOJAS_DEL_LIBRO = ["Curso", "Indicadores del curso", "Por sección", "Acciones de mejora", HOJA, "Constancia"]
MARCA = "PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera."
PIS = ("5.1", "5.2", "5.3")
PIS_6 = ("4.1", "4.2", "4.3", "5.1", "5.2", "5.3")
DESDE = 99_000_001
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
CORREO = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
SIN_CLASIFICAR = "Sin clasificar"
COLUMNAS = [c.nombre for c in categorias.CATALOGO] + [SIN_CLASIFICAR, "Textos"]
FILAS = ["Oportunidad de mejora · Causas", "Oportunidad de mejora · Acciones", "Buena práctica · Causas", "Buena práctica · Acciones"]
LOGRADO = "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."
NO_LOGRADO = ("El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar, inicie el proceso de "
              "mejora.")
INSTRUCCION = "Llene ambos cuadros (A y B) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo (B)"
METAS_DISTINTAS = "Metas distintas entre secciones"
SIN_CARGAS = "Sin cargas publicadas que midan este indicador"
SIN_CALIFICADOS = "Sin calificados o con niveles esperados distintos"
SIN_CIFRA = "Sin cifra del curso para decidir el plan de acción."
SIN_INSTRUMENTO = "Sin instrumento registrado"
ETIQUETAS = ("Instrumento", "Descripción del PI", "Porcentaje que cumple (%)", "Meta (%)", "Aviso", "Plan de acción",
             "Cuadros por llenar", "Nota", "Instrucción", "Secciones con carga publicada", "Secciones con declaración vigente",
             "Secciones pendientes", "Secciones sin calificados en este indicador")
INICIO_DE_BLOQUE = re.compile(r"SO (\d+) · PI (\d+\.\d+)")


@pytest.fixture(autouse=True)
def _base_sintesis(ctx: Escenario, caplog: pytest.LogCaptureFixture) -> None:
    """La base y la API de cada escenario, con la captura del registro abet.api."""
    ctx.crear_base("doble_rol")
    ctx.configurar_api(PERIODO, C.BORRADOR, "0")
    caplog.set_level(logging.INFO, logger="abet.api")
    ctx.extras["caplog"] = caplog
    ctx.extras["asignatura"] = "450002"


# Escenarios de r18_sintesis_bloque.feature (US-152)

@scenario(BLOQUE, "La hoja nueva existe, sigue a «Acciones de mejora» y precede a «Constancia»")
def test_la_hoja_nueva_existe_y_esta_entre_acciones_y_constancia() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Cada PI del plan tiene su bloque en el orden de SO y PI")
def test_cada_pi_del_plan_tiene_su_bloque() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "El porcentaje y la meta de cada bloque son los de la ruta 20")
def test_el_porcentaje_y_la_meta_son_los_de_la_ruta_20() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Un PI debajo de la meta trae el texto de mejora y uno en la meta trae la felicitación")
def test_un_pi_debajo_de_la_meta_trae_el_texto_de_mejora() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "El R-18 usa sus propias constantes y el R-17 conserva las suyas")
def test_el_r18_usa_sus_propias_constantes() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Un PI con instrumento sin registrar lo dice y no deja la celda en blanco")
def test_un_pi_con_instrumento_sin_registrar_lo_dice() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "El bloque indica qué cuadros llenar según el resultado del curso")
def test_el_bloque_indica_que_cuadros_llenar() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Un PI sin cifra de curso pide llenar los dos cuadros")
def test_un_pi_sin_cifra_de_curso_pide_llenar_los_dos_cuadros() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Un PI que ninguna carga publicada mide lo dice y no afirma metas distintas")
def test_un_pi_que_ninguna_carga_mide_lo_dice() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Un PI con meta definida y sin porcentaje dice por qué")
def test_un_pi_con_meta_y_sin_porcentaje_dice_por_que() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Un conjunto de reglas provisional marca la hoja")
def test_un_conjunto_provisional_marca_la_hoja() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Cada PI trae sus dos cuadros vacíos con la instrucción oficial")
def test_cada_pi_trae_sus_dos_cuadros_vacios() -> None:
    """T037, US-152."""


@scenario(BLOQUE, "Ninguna celda de los cuadros lleva fórmula ni texto de los profesores")
def test_ninguna_celda_de_los_cuadros_lleva_formula_ni_texto() -> None:
    """T037, US-152."""


# Escenarios de r18_sintesis_conteos.feature (US-153 y US-154)

@scenario(CONTEOS, "El conteo separa oportunidades y buenas prácticas, causas y acciones")
def test_el_conteo_separa_oportunidades_y_buenas_practicas() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Un texto con varias categorías cuenta una vez en cada una y «Textos» lo cuenta una vez")
def test_un_texto_con_varias_categorias_cuenta_una_vez_en_cada_una() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Una declaración sin clasificar cuenta en «Sin clasificar» de su tipo y campo")
def test_una_declaracion_sin_clasificar_cuenta_en_sin_clasificar() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Las columnas de categorías siguen el orden del catálogo")
def test_las_columnas_siguen_el_orden_del_catalogo() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Cada bloque dice cuántas secciones tienen carga y cuántas declararon")
def test_cada_bloque_dice_cuantas_secciones_tienen_carga_y_declararon() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Un PI sin calificados en una sección no cuenta como pendiente")
def test_un_pi_sin_calificados_no_cuenta_como_pendiente() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Las secciones con carga se reparten en declaradas, pendientes y sin calificados")
def test_las_secciones_con_carga_se_reparten() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Los totales del curso suman los cuadros de los bloques")
def test_los_totales_del_curso_suman_los_cuadros() -> None:
    """T038, US-153."""


@scenario(CONTEOS, "Los textos aparecen una fila por texto con su sección y sus categorías")
def test_los_textos_aparecen_una_fila_por_texto() -> None:
    """T039, US-154."""


@scenario(CONTEOS, "Un texto con dos categorías aparece una sola vez")
def test_un_texto_con_dos_categorias_aparece_una_sola_vez() -> None:
    """T039, US-154."""


@scenario(CONTEOS, "Un texto sin clasificar dice «Sin clasificar» y un texto con signo de fórmula sale como texto")
def test_un_texto_sin_clasificar_y_con_signo_de_formula() -> None:
    """T039, US-154."""


@scenario(CONTEOS, "Los textos van ordenados por tipo, campo y sección")
def test_los_textos_van_ordenados_por_tipo_campo_y_seccion() -> None:
    """T039, US-154."""


@scenario(CONTEOS, "La hoja no lleva nombres, correos ni códigos de estudiante")
def test_la_hoja_no_lleva_nombres_correos_ni_codigos() -> None:
    """T039, US-154."""


@scenario(CONTEOS, "La descarga sigue dejando una línea de registro sin textos ni categorías")
def test_la_descarga_deja_una_linea_de_registro_sin_textos() -> None:
    """T039, US-153."""


# Armado de la base de cada escenario

def cat(*codigos: str) -> list[str]:
    """Las categorías en el orden del catálogo, que es el que exige el CHECK de V1_17."""
    return sorted(codigos, key=categorias.CODIGOS.index)


# Logrados de cada sección de 11 alumnos en cada PI, con nivel esperado 3. En 450002 dan 16, 13 y 18 de 22 en 4.1 a 4.3 y en 5.1 a 5.3.
LOGRADOS = {
    "410": {"4.1": 7, "4.2": 6, "4.3": 8, "5.1": 7, "5.2": 6, "5.3": 8},
    "411": {pi: 6 for pi in PIS_6},
    "412": {"4.1": 9, "4.2": 7, "4.3": 10, "5.1": 9, "5.2": 7, "5.3": 10},
    "413": {pi: 7 for pi in PIS_6},
}
# Categorías (causa, acción) de cada declaración. Las de 5.1 son las del vocabulario de los .feature. Hay textos con varias
# categorías, con una y sin ninguna (la base exige las dos listas llenas o las dos vacías).
CATS = {
    "410": {"4.1": (cat("ALUMNOS"), cat("METODOLOGIA")), "4.2": (cat("CONTENIDO"), cat("CONTENIDO", "METODOLOGIA")),
            "4.3": (cat("ALUMNOS", "ARTICULACION_CURRICULAR"), cat("ARTICULACION_CURRICULAR")),
            "5.1": (cat("ALUMNOS"), cat("METODOLOGIA")), "5.2": ([], []), "5.3": (cat("METODOLOGIA"), cat("CONTENIDO"))},
    "411": {pi: (cat("ALUMNOS"), cat("METODOLOGIA")) for pi in PIS_6},
    "412": {"4.1": (cat("ALUMNOS", "CONTENIDO"), cat("METODOLOGIA")), "4.2": (cat("ALUMNOS"), cat("ALUMNOS")),
            "4.3": (cat("METODOLOGIA"), cat("METODOLOGIA", "ALUMNOS")),
            "5.1": (cat("ALUMNOS", "CONTENIDO"), cat("METODOLOGIA")), "5.2": (cat("CONTENIDO"), cat("ALUMNOS")),
            "5.3": (cat("ALUMNOS"), cat("CONTENIDO", "METODOLOGIA"))},
    "413": {pi: (cat("CONTENIDO"), cat("CONTENIDO")) for pi in PIS_6},
}


def textos_de(seccion: str, pis: tuple[str, ...]) -> dict[str, tuple[str, str]]:
    """Causa y acción inventadas de cada PI. Los de 5.1 a 5.3 de la 410 y la 412 son los de REGISTROS_DE_PRUEBA."""
    registros = C.REGISTROS_DE_PRUEBA.get(seccion, {})
    return {pi: registros.get(pi, (f"Causa inventada del PI {pi} de la sección {seccion}.",
                                   f"Acción inventada del PI {pi} de la sección {seccion}.")) for pi in pis}


def _niveles(logrados: int, total: int = 11) -> tuple[int, int, int, int]:
    """Conteos de los niveles 1 a 4 con exactamente `logrados` alumnos en los niveles 3 y 4, que son los del nivel esperado 3."""
    resto = total - logrados
    return resto // 2, resto - resto // 2, logrados - logrados // 2, logrados // 2


def publicar(ctx: Escenario, numero: str, logrados: dict[str, int | None], *, asignatura: str = "450002",
             conjunto: str = C.BORRADOR, total: int = 11) -> int:
    """Carga PUBLICADA de la sección con 11 alumnos. logrados da por PI cuántos alcanzan el nivel 3, y None deja el PI sin evidencia."""
    pis = tuple(logrados)
    por_pi = [[nivel for nivel, n in enumerate(_niveles(logrados[pi], total), start=1) for _ in range(n)]
              if logrados[pi] is not None else [] for pi in pis]
    filas = [C.Fila(2 + i, str(DESDE + i), tuple(niveles[i] if i < len(niveles) else None for niveles in por_pi))
             for i in range(total)]
    carga = C.publicar(ctx.api.dueno, asignatura=asignatura, numero=numero, pis=pis, filas=filas, conjunto=conjunto,
                       nombre_archivo=f"sintesis_{asignatura}_{numero}.xlsx", subida_por=None)
    ctx.extras.setdefault("cargas", {})[numero] = carga
    return carga


def declarar(ctx: Escenario, numero: str, *, cats: dict[str, tuple[list[str], list[str]]] | None = None,
             textos: dict[str, tuple[str, str]] | None = None) -> int:
    """Declara la carga de la sección con las categorías de CATS (o las dadas) y los textos de textos_de()."""
    carga = ctx.extras["cargas"][numero]
    medidos = tuple(pi for (pi,) in ctx.filas("SELECT pi_codigo FROM abet.carga_columna WHERE carga_id = %s", carga))
    cats = CATS[numero] if cats is None else cats
    return C.declarar(ctx.api.dueno, carga, {**textos_de(numero, medidos), **(textos or {})}, correo=A.DOCENTE_410,
                      categorias={pi: par for pi, par in cats.items() if pi in medidos})


def solo_borrador(ctx: Escenario, numero: str) -> None:
    """Un borrador guardado de la carga, con texto reservado, que no es una declaración."""
    carga = ctx.extras["cargas"][numero]
    autor = C.usuario(ctx.api.dueno, "docente411@example.invalid")
    ctx.api.dueno.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)", (carga, autor))
    ctx.api.dueno.execute(
        "INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion, categorias_causa, categorias_accion)"
        " SELECT %s, pi_id, 'Texto reservado del borrador de prueba.', 'Acción reservada del borrador de prueba.',"
        " ARRAY['ALUMNOS'], ARRAY['METODOLOGIA'] FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = '5.1'", (carga, carga))
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", carga) == 0


def mundo(ctx: Escenario, secciones: tuple[str, ...] = ("410", "412"), *, pis: tuple[str, ...] = PIS_6, declaradas: tuple[str, ...] | None = None,
          sin: dict[str, tuple[str, ...]] | None = None, plan: tuple[str, ...] = PIS_6) -> None:
    """450002 con las secciones dadas publicadas en los PI dados y, de ellas, las declaradas con sus categorías.

    sin lista, por sección, los PI que quedan sin ningún calificado. plan es el plan de medición de 450002 en 2026-2.
    """
    C.plan(ctx.api.dueno, "450002", plan)
    for numero in secciones:
        publicar(ctx, numero, {pi: (None if pi in (sin or {}).get(numero, ()) else LOGRADOS[numero][pi]) for pi in pis})
    for numero in secciones if declaradas is None else declaradas:
        declarar(ctx, numero)


def _cuenta(ctx: Escenario, correo: str = C.DIRECCION) -> None:
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


def descargar(ctx: Escenario, asignatura: str | None = None) -> Workbook:
    """GET de la ruta 22 con la coordinación, y el libro abierto con openpyxl."""
    _cuenta(ctx)
    asignatura = asignatura or ctx.extras["asignatura"]
    ctx.respuesta = ctx.sesion(C.DIRECCION).get(RUTA, params={"periodo": PERIODO, "asignatura": asignatura})
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    ctx.extras["libro"] = load_workbook(io.BytesIO(ctx.respuesta.content))
    ctx.extras["bloques"] = None
    return ctx.extras["libro"]


def libro(ctx: Escenario) -> Workbook:
    assert ctx.extras.get("libro") is not None, "todavía no se descargó el libro"
    return ctx.extras["libro"]


# Lectura de la hoja «Síntesis por PI»

@dataclass
class Bloque:
    """Un bloque de la hoja leído por sus rótulos, con los números de fila para mirar celdas sueltas."""

    fila: int
    so: int
    pi: str
    campos: dict[str, list[Any]] = field(default_factory=dict)
    etiquetas: list[str] = field(default_factory=list)
    filas_de: dict[str, int] = field(default_factory=dict)
    cabecera: list[Any] = field(default_factory=list)
    conteo: dict[str, list[Any]] = field(default_factory=dict)
    fila_de_la_nota: int | None = None
    nota: str | None = None
    textos: list[dict[str, Any]] = field(default_factory=list)
    sin_textos: bool = False
    cuadros: dict[str, tuple[int, tuple[int, int, int, int] | None]] = field(default_factory=dict)

    def valor(self, etiqueta: str) -> Any:
        return self.campos[etiqueta][1]


def leer(hoja: Worksheet) -> tuple[dict[str, list[Any]], list[Any], list[str], list[Bloque]]:
    """(totales por fila, cabecera de los totales, notas de arriba, bloques en el orden de la hoja)."""
    filas = [(n, [c.value for c in fila]) for n, fila in enumerate(hoja.iter_rows(min_col=1, max_col=8), start=1)]
    por_numero = dict(filas)
    arranques = [n for n, v in filas if isinstance(v[0], str) and INICIO_DE_BLOQUE.fullmatch(v[0])]
    primero = arranques[0] if arranques else len(filas) + 1
    [apertura] = [n for n, v in filas[:primero] if v[0] == "Totales del curso"]
    cabecera = por_numero[apertura + 1]
    assert cabecera[0] == "Tipo y campo", cabecera
    totales = {por_numero[n][0]: por_numero[n][1:7] for n in range(apertura + 2, apertura + 6)}
    notas = [str(v[0]) for n, v in filas[apertura + 5:primero - 1] if v[0]]
    bloques = []
    for k, inicio in enumerate(arranques):
        fin = arranques[k + 1] if k + 1 < len(arranques) else len(filas) + 1
        so, pi = INICIO_DE_BLOQUE.fullmatch(por_numero[inicio][0]).groups()  # type: ignore[union-attr]
        b = Bloque(inicio, int(so), pi)
        n = inicio + 1
        while n < fin:
            valores = por_numero[n]
            rotulo = valores[0]
            if rotulo in ETIQUETAS:
                b.campos[rotulo] = valores
                b.etiquetas.append(rotulo)
                b.filas_de[rotulo] = n
            elif isinstance(rotulo, str) and rotulo.startswith("Conteo por categoría del PI "):
                assert rotulo == f"Conteo por categoría del PI {pi}", rotulo
                b.cabecera = valores[1:7]
                for fila_de_conteo in range(n + 1, n + 5):
                    b.conteo[por_numero[fila_de_conteo][0]] = por_numero[fila_de_conteo][1:7]
                b.fila_de_la_nota = n + 5
                b.nota = por_numero[n + 5][0]
                n += 4
            elif rotulo == "Textos declarados":
                n += 1
                if por_numero[n][0] == "Sin textos declarados en este indicador.":
                    b.sin_textos = True
                else:
                    assert por_numero[n][0] == "Sección" and por_numero[n][1:4] == ["Tipo", "Campo", "Categorías"], por_numero[n]
                    assert por_numero[n][5] == "Texto"
                    n += 1
                    while n < fin and por_numero[n][0] is not None and not str(por_numero[n][0]).startswith("A. Identifique"):
                        v = por_numero[n]
                        b.textos.append({"fila": n, "seccion": v[0], "tipo": v[1], "campo": v[2], "categorias": v[3], "texto": v[5]})
                        n += 1
                    n -= 1
            elif isinstance(rotulo, str) and rotulo[:2] in ("A.", "B.") and rotulo[2] == " ":
                rango = [r for r in hoja.merged_cells.ranges if r.min_row == n + 1 and r.min_col == 1]
                b.cuadros[rotulo[0]] = (n, (rango[0].min_row, rango[0].min_col, rango[0].max_row, rango[0].max_col) if rango else None)
                b.cuadros[rotulo[0] + "_texto"] = (rotulo, None)  # type: ignore[assignment]
            n += 1
        bloques.append(b)
    return totales, cabecera, notas, bloques


def hoja(ctx: Escenario) -> Worksheet:
    return libro(ctx)[HOJA]


def bloques(ctx: Escenario) -> list[Bloque]:
    if ctx.extras.get("bloques") is None:
        ctx.extras["bloques"] = leer(hoja(ctx))
    return ctx.extras["bloques"][3]


def bloque(ctx: Escenario, pi: str) -> Bloque:
    [b] = [b for b in bloques(ctx) if b.pi == pi]
    ctx.extras["ultimo_bloque"] = b
    return b


def totales(ctx: Escenario) -> dict[str, list[Any]]:
    if ctx.extras.get("bloques") is None:
        ctx.extras["bloques"] = leer(hoja(ctx))
    return ctx.extras["bloques"][0]


# Cifras de la base, como la ruta 20 y no como el código que se prueba

def _cifras_de_la_base(ctx: Escenario, asignatura: str = "450002") -> dict[str, Decimal]:
    """Logro del curso por PI, calculado aquí sobre abet.v_r17_por_pi con la mitad hacia arriba."""
    filas = ctx.filas(
        "SELECT v.pi, SUM(v.n_esperado_o_superior), SUM(v.n_total - v.n_sin_evidencia) FROM abet.v_r17_por_pi v"
        " JOIN abet.carga c ON c.carga_id = v.carga_id JOIN abet.seccion s ON s.seccion_id = c.seccion_id"
        " JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id"
        " WHERE a.codigo = %s AND c.estado = 'PUBLICADA' GROUP BY v.pi", asignatura)
    return {pi: (Decimal(100) * logrados / calificados).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            for pi, logrados, calificados in filas if calificados}


def _tipos(ctx: Escenario) -> dict[tuple[str, str], str]:
    """Tipo de registro de cada fila de la declaración vigente, por (sección, PI)."""
    return {(numero, pi): tipo for numero, pi, tipo in ctx.filas(
        "SELECT s.numero, p.codigo, d.tipo FROM abet.mejora_declaracion_pi d JOIN abet.carga c ON c.carga_id = d.carga_id"
        " JOIN abet.seccion s ON s.seccion_id = c.seccion_id JOIN abet.pi p ON p.pi_id = d.pi_id")}


# Dados de r18_sintesis_bloque.feature

@given(parsers.re(r'que 450002 tiene secciones con carga PUBLICADA'))
def _secciones_publicadas(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), pis=PIS, plan=PIS)


@given(parsers.re(r'que 450002 tiene en 2026-2 la 410 con carga PUBLICADA y sus seis PI, del 4\.1 al 5\.3'))
def _la_410_con_seis_pi(ctx: Escenario) -> None:
    mundo(ctx, ("410",))
    # Instrumento y descripción distintos en cada PI, para que el bloque no pueda copiar el de otro PI.
    ctx.api.dueno.execute("UPDATE abet.plan_medicion pm SET descripcion_instrumento = 'Descripción inventada del instrumento de ' || p.codigo"
                          " FROM abet.pi p WHERE p.pi_id = pm.pi_id")
    assert ctx.cuenta("plan_medicion", "descripcion_instrumento IS NOT NULL") >= 6


@given(parsers.re(r'que 450002 tiene la 410 y la 412 con carga PUBLICADA'))
def _la_410_y_la_412(ctx: Escenario) -> None:
    # Una meta que no es 80, para que «la meta del sistema» no se confunda con el 80 por omisión del libro oficial.
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-M65", nivel_esperado=3, meta_logro=0.65, corte_rojo=0.50)
    C.plan(ctx.api.dueno, "450002", PIS)
    for numero in ("410", "412"):
        publicar(ctx, numero, {pi: LOGRADOS[numero][pi] for pi in PIS}, conjunto="R-PRUEBA-M65")
        declarar(ctx, numero)
    assert {pi: str(v) for pi, v in _cifras_de_la_base(ctx).items()} == {"5.1": "72.7", "5.2": "59.1", "5.3": "81.8"}


@given(parsers.re(r'que 5\.1 queda en 72,7 % con la meta de 80 % y 5\.3 queda en 81,8 %'))
def _5_1_en_72_7(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), pis=PIS, plan=PIS, declaradas=())
    assert {pi: str(v) for pi, v in _cifras_de_la_base(ctx).items()} == {"5.1": "72.7", "5.2": "59.1", "5.3": "81.8"}
    assert ctx.filas("SELECT DISTINCT meta_logro_pct FROM abet.v_r17_por_pi") == [(Decimal("80.0"),)]


@given(parsers.re(r'que abet_carga/r18\.py define R18_LOGRADO y R18_NO_LOGRADO'))
def _r18_define_sus_constantes(ctx: Escenario) -> None:
    assert isinstance(r18.R18_LOGRADO, str) and isinstance(r18.R18_NO_LOGRADO, str)


@given(parsers.re(r'que el PI 6\.2 de un curso inventado tiene descripcion_instrumento nula en abet\.plan_medicion'))
def _instrumento_sin_registrar(ctx: Escenario) -> None:
    ctx.extras["asignatura"] = "450004"
    publicar(ctx, "410", {"6.2": 8}, asignatura="450004")
    ctx.api.dueno.execute("UPDATE abet.plan_medicion pm SET descripcion_instrumento = NULL FROM abet.asignatura a, abet.pi p"
                          " WHERE a.asignatura_id = pm.asignatura_id AND p.pi_id = pm.pi_id AND a.codigo = '450004' AND p.codigo = '6.2'")
    assert ctx.filas("SELECT pm.descripcion_instrumento FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                     " WHERE a.codigo = '450004'") == [(None,)]


@given(parsers.re(r'que 450002 tiene la 410 y la 412 publicadas con R-2026-BORRADOR y meta 0,80'))
def _410_y_412_con_borrador(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), pis=PIS, plan=PIS)
    assert ctx.filas("SELECT DISTINCT conjunto, meta_logro_pct FROM (SELECT cr.version AS conjunto, v.meta_logro_pct FROM abet.v_r17_por_pi v"
                     " JOIN abet.carga c USING (carga_id) JOIN abet.conjunto_reglas cr USING (conjunto_reglas_id)) t"
                     ) == [(C.BORRADOR, Decimal("80.0"))]
    # 5.3 llega a la meta en el curso y la 410 la declara como oportunidad de mejora.
    assert _tipos(ctx)[("410", "5.3")] == "OPORTUNIDAD_MEJORA" and _tipos(ctx)[("412", "5.3")] == "BUENA_PRACTICA"


@given(parsers.re(r'que dos secciones de un curso inventado tienen metas distintas en 5\.1'))
def _metas_distintas(ctx: Escenario) -> None:
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-M70", nivel_esperado=3, meta_logro=0.70)
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-M90", nivel_esperado=3, meta_logro=0.90)
    C.plan(ctx.api.dueno, "450002", PIS)
    publicar(ctx, "410", {pi: LOGRADOS["410"][pi] for pi in PIS}, conjunto="R-PRUEBA-M70")
    publicar(ctx, "411", {pi: LOGRADOS["411"][pi] for pi in PIS}, conjunto="R-PRUEBA-M90")
    assert ctx.filas("SELECT DISTINCT meta_logro_pct FROM abet.v_r17_por_pi ORDER BY 1") == [(Decimal("70.0"),), (Decimal("90.0"),)]


@given(parsers.re(r'que ninguna carga publicada de un curso inventado mide el PI 6\.2'))
def _nadie_mide_el_6_2(ctx: Escenario) -> None:
    ctx.extras["asignatura"] = "450004"
    # La vista v_r17_por_pi trae una fila por cada PI del plan aunque la carga no lo mida, así que la meta del curso solo queda
    # nula, que es cuando el bloque dice «Sin cargas publicadas...», con un conjunto de reglas sin META_LOGRO.
    C.conjunto_sin_meta(ctx.api.dueno)
    C.plan(ctx.api.dueno, "450004", ("6.1", "6.2"))
    publicar(ctx, "410", {"6.1": 8}, asignatura="450004", conjunto=C.SIN_META)
    assert ctx.cuenta("carga_columna", "pi_codigo = '6.2'") == 0
    assert ctx.filas("SELECT DISTINCT meta_logro_pct FROM abet.v_r17_por_pi") == [(None,)]


@given(parsers.re(r'que el PI 5\.2 de un curso inventado tiene la meta 0,80 y ningún calificado, o niveles esperados distintos entre sus secciones'))
def _meta_sin_porcentaje(ctx: Escenario) -> None:
    # La 410 usa un conjunto con nivel esperado 3 y la 411 uno con nivel esperado 2, los dos con meta 0,80: 5.1 y 5.3 quedan
    # con niveles esperados distintos. En 5.2 ninguna de las dos tiene calificados.
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-N3", nivel_esperado=3, meta_logro=0.80)
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-N2", nivel_esperado=2, meta_logro=0.80)
    C.plan(ctx.api.dueno, "450002", PIS)
    publicar(ctx, "410", {"5.1": 7, "5.2": None, "5.3": 8}, conjunto="R-PRUEBA-N3")
    publicar(ctx, "411", {"5.1": 6, "5.2": None, "5.3": 6}, conjunto="R-PRUEBA-N2")
    assert {pi: meta for pi, meta in ctx.filas("SELECT DISTINCT pi, meta_logro_pct FROM abet.v_r17_por_pi")} == {pi: Decimal("80.0") for pi in PIS}


@given(parsers.re(r'que el conjunto de reglas de la 410 es provisional'))
def _conjunto_provisional(ctx: Escenario) -> None:
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-NO-APROBADO", aprobado=False, nivel_esperado=3, meta_logro=0.80)
    C.plan(ctx.api.dueno, "450002", PIS)
    publicar(ctx, "410", {pi: LOGRADOS["410"][pi] for pi in PIS}, conjunto="R-PRUEBA-NO-APROBADO")
    assert ctx.filas("SELECT DISTINCT provisional FROM abet.v_r17_por_pi") == [(True,)]


@given(parsers.re(r'que la hoja «Síntesis por PI» tiene un bloque para 5\.1'))
def _hay_un_bloque_para_5_1(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), pis=PIS, plan=PIS)


# Cuando de las dos .feature

@when(parsers.re(r'la coordinación descarga el R-18 de 450002'))
def _descarga(ctx: Escenario) -> None:
    descargar(ctx, "450002")


@when(parsers.re(r'la coordinación descarga el R-18 de ese curso'))
def _descarga_de_ese_curso(ctx: Escenario) -> None:
    descargar(ctx)


@when(parsers.re(r'la coordinación descarga el R-18 y pide GET /api/resumen-curso de 450002 en el mismo periodo'))
def _descarga_y_ruta_20(ctx: Escenario) -> None:
    descargar(ctx, "450002")
    ruta_20 = ctx.sesion(C.DIRECCION).get(RUTA_20, params={"periodo": PERIODO, "asignatura": "450002"})
    assert ruta_20.status_code == 200
    ctx.extras["ruta_20"] = ruta_20.json()


@when(parsers.re(r'la prueba las compara con las de abet_carga/r17\.py'))
def _compara_con_r17(ctx: Escenario) -> None:
    ctx.extras["comparadas"] = (r18.R18_LOGRADO, r18.R18_NO_LOGRADO, r17.LOGRADO, r17.NO_LOGRADO)


@when(parsers.re(r'la coordinación abre el bloque'))
def _abre_el_bloque(ctx: Escenario) -> None:
    descargar(ctx, "450002")
    bloque(ctx, "5.1")


@when(parsers.re(r'la prueba lee las celdas de los cuadros A y B con openpyxl'))
def _lee_los_cuadros(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), pis=PIS, plan=PIS)
    descargar(ctx, "450002")
    assert [b.pi for b in bloques(ctx)] == list(PIS)


# Entonces de r18_sintesis_bloque.feature

@then(parsers.re(r'el libro trae seis hojas, «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora», «Síntesis por PI» y «Constancia», en ese orden'))
def _seis_hojas(ctx: Escenario) -> None:
    assert libro(ctx).sheetnames == HOJAS_DEL_LIBRO


@then(parsers.re(r'la celda A1 de «Síntesis por PI» dice «PROPUESTA\. Este formato no es la plantilla oficial del R-18 de la carrera\.»'))
def _a1_de_la_sintesis(ctx: Escenario) -> None:
    assert hoja(ctx)["A1"].value == MARCA
    assert hoja(ctx)["A1"].font.b


@then(parsers.re(r'«Síntesis por PI» trae seis bloques, uno por PI, en el orden de SO y PI'))
def _seis_bloques(ctx: Escenario) -> None:
    esperado = [(int(pi[0]), pi) for pi in PIS_6]
    assert [(b.so, b.pi) for b in bloques(ctx)] == esperado
    # La hoja abre con los totales del curso, antes del primer bloque, y A1 conserva la marca.
    assert hoja(ctx)["A2"].value == "Totales del curso" and bloques(ctx)[0].fila > 2


@then(parsers.re(r'cada bloque trae el instrumento, la descripción del PI, el porcentaje que cumple, la meta y el «Plan de acción»'))
def _cada_bloque_trae_sus_campos(ctx: Escenario) -> None:
    filas = {pi: (nombre, descripcion_pi, descripcion_instrumento) for pi, nombre, descripcion_pi, descripcion_instrumento in ctx.filas(
        "SELECT p.codigo, i.nombre, p.descripcion, pm.descripcion_instrumento FROM abet.plan_medicion pm JOIN abet.pi p ON p.pi_id = pm.pi_id"
        " LEFT JOIN abet.instrumento i ON i.instrumento_id = pm.instrumento_id JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id"
        " WHERE a.codigo = '450002'")}
    # R-2026-BORRADOR es provisional, así que cada bloque trae su aviso justo después de la meta.
    assert ctx.filas("SELECT DISTINCT provisional FROM abet.v_r17_por_pi") == [(True,)]
    for b in bloques(ctx):
        assert b.etiquetas[:7] == ["Instrumento", "Descripción del PI", "Porcentaje que cumple (%)", "Meta (%)", "Aviso", "Plan de acción",
                                   "Cuadros por llenar"], (b.pi, b.etiquetas)
        nombre, descripcion_pi, descripcion = filas[b.pi]
        assert b.valor("Descripción del PI") == descripcion_pi and descripcion_pi
        assert b.valor("Instrumento") == (f"{nombre}. {descripcion}" if nombre else descripcion), b.pi
        assert b.valor("Instrumento").endswith(f"Descripción inventada del instrumento de {b.pi}")
        assert b.valor("Porcentaje que cumple (%)") is not None and b.valor("Meta (%)") == 80.0
        assert b.valor("Plan de acción") in (r18.R18_LOGRADO, r18.R18_NO_LOGRADO)


@then(parsers.re(r'el porcentaje que cumple de cada PI es el logro sobre calificados de la ruta 20'))
def _porcentaje_como_la_ruta_20(ctx: Escenario) -> None:
    indicadores = ctx.extras["ruta_20"]["indicadores"]
    assert [(b.so, b.pi) for b in bloques(ctx)] == [(i["so"], i["pi"]) for i in indicadores]
    assert [b.valor("Porcentaje que cumple (%)") for b in bloques(ctx)] == [i["curso"]["pct_sobre_calificados"] for i in indicadores]
    assert [b.valor("Porcentaje que cumple (%)") for b in bloques(ctx)] == [72.7, 59.1, 81.8]
    # Los bloques también concuerdan con el cálculo de la prueba sobre la vista.
    assert {b.pi: Decimal(str(b.valor("Porcentaje que cumple (%)"))) for b in bloques(ctx)} == _cifras_de_la_base(ctx)


@then(parsers.re(r'la meta de cada PI es la del conjunto de reglas del sistema y no 80 por omisión'))
def _meta_del_sistema(ctx: Escenario) -> None:
    indicadores = ctx.extras["ruta_20"]["indicadores"]
    assert [b.valor("Meta (%)") for b in bloques(ctx)] == [i["meta_pct"] for i in indicadores] == [65.0] * 3
    # La instrucción nombra esa meta y no el 80 % del libro oficial.
    for b in bloques(ctx):
        assert b.valor("Instrucción") == INSTRUCCION.replace("la meta", "65 %")
        # R-PRUEBA-M65 está APROBADO y completo, así que ningún bloque dice «Indicador provisional».
        assert "Aviso" not in b.campos, b.pi


@then(parsers.re(r'el «Plan de acción» de 5\.1 es R18_NO_LOGRADO, sin la lista de talleres'))
def _plan_de_5_1(ctx: Escenario) -> None:
    plan = bloque(ctx, "5.1").valor("Plan de acción")
    assert plan == r18.R18_NO_LOGRADO == NO_LOGRADO and "taller" not in plan.lower()
    assert bloque(ctx, "5.1").valor("Porcentaje que cumple (%)") == 72.7 and bloque(ctx, "5.1").valor("Meta (%)") == 80.0


@then(parsers.re(r'el «Plan de acción» de 5\.3 es R18_LOGRADO'))
def _plan_de_5_3(ctx: Escenario) -> None:
    assert bloque(ctx, "5.3").valor("Plan de acción") == r18.R18_LOGRADO == LOGRADO
    assert bloque(ctx, "5.3").valor("Porcentaje que cumple (%)") == 81.8


@then(parsers.re(r'R18_NO_LOGRADO empieza por NO_LOGRADO y agrega «, inicie el proceso de mejora\.»'))
def _no_logrado_del_r18(ctx: Escenario) -> None:
    logrado, no_logrado, logrado_r17, no_logrado_r17 = ctx.extras["comparadas"]
    assert no_logrado.startswith(no_logrado_r17) and no_logrado == no_logrado_r17 + ", inicie el proceso de mejora."
    assert no_logrado == NO_LOGRADO and logrado == LOGRADO == logrado_r17


@then(parsers.re(r'NO_LOGRADO del R-17 no cambia'))
def _no_logrado_del_r17(ctx: Escenario) -> None:
    assert ctx.extras["comparadas"][3] == "El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar"
    assert not ctx.extras["comparadas"][3].endswith(".")


@then(parsers.re(r'el bloque de 6\.2 dice «Sin instrumento registrado» en el instrumento'))
def _sin_instrumento(ctx: Escenario) -> None:
    assert [b.pi for b in bloques(ctx)] == ["6.2"]
    assert bloque(ctx, "6.2").valor("Instrumento") == SIN_INSTRUMENTO


@then(parsers.re(r'el bloque de 5\.1 dice «Llene los cuadros A y B»'))
def _5_1_llene_ab(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    assert b.valor("Cuadros por llenar") == "Llene los cuadros A y B" and "Nota" not in b.campos


@then(parsers.re(r'el bloque de 5\.3 dice «Llene solo el cuadro B»'))
def _5_3_llene_b(ctx: Escenario) -> None:
    assert bloque(ctx, "5.3").valor("Cuadros por llenar") == "Llene solo el cuadro B"


@then(parsers.re(r'el bloque de 5\.3 trae la nota «Hay secciones con oportunidad de mejora en este indicador»'))
def _5_3_nota(ctx: Escenario) -> None:
    assert bloque(ctx, "5.3").valor("Nota") == "Hay secciones con oportunidad de mejora en este indicador"


@then(parsers.re(r'el bloque de 5\.1 dice «Metas distintas entre secciones» en lugar de la meta'))
def _metas_distintas_en_5_1(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    assert b.valor("Meta (%)") == METAS_DISTINTAS
    assert isinstance(b.valor("Porcentaje que cumple (%)"), float)


@then(parsers.re(r'dice «Llene los cuadros A y B»'))
def _dice_llene_ab(ctx: Escenario) -> None:
    assert ctx.extras["ultimo_bloque"].valor("Cuadros por llenar") == "Llene los cuadros A y B"


@then(parsers.re(r'el «Plan de acción» queda con «Sin cifra del curso para decidir el plan de acción\.»'))
def _sin_cifra_para_el_plan(ctx: Escenario) -> None:
    assert ctx.extras["ultimo_bloque"].valor("Plan de acción") == SIN_CIFRA


@then(parsers.re(r'el bloque de 6\.2 dice «Sin cargas publicadas que midan este indicador» y no dice «Metas distintas entre secciones»'))
def _nadie_mide_6_2(ctx: Escenario) -> None:
    b = bloque(ctx, "6.2")
    assert b.valor("Meta (%)") == SIN_CARGAS
    assert METAS_DISTINTAS not in [valor for fila in b.campos.values() for valor in fila]
    assert b.valor("Porcentaje que cumple (%)") == SIN_CARGAS and b.valor("Plan de acción") == SIN_CIFRA


@then(parsers.re(r'la instrucción de los cuadros queda sin meta numérica, con el texto «(?P<texto>Llene ambos cuadros[^»]+)»'))
def _instruccion_sin_meta(ctx: Escenario, texto: str) -> None:
    assert texto == INSTRUCCION
    assert ctx.extras["ultimo_bloque"].valor("Instrucción") == texto


@then(parsers.re(r'el bloque de 5\.2 dice la meta del sistema y «Sin calificados o con niveles esperados distintos» en el lugar del porcentaje'))
def _meta_sin_porcentaje_5_2(ctx: Escenario) -> None:
    b = bloque(ctx, "5.2")
    assert b.valor("Meta (%)") == 80.0 and b.valor("Porcentaje que cumple (%)") == SIN_CALIFICADOS
    # Con niveles esperados distintos, 5.1 dice lo mismo, porque su meta también es única.
    otro = bloque(ctx, "5.1")
    assert otro.valor("Meta (%)") == 80.0 and otro.valor("Porcentaje que cumple (%)") == SIN_CALIFICADOS
    ctx.extras["ultimo_bloque"] = b


@then(parsers.re(r'no dice «Metas distintas entre secciones»'))
def _no_dice_metas_distintas(ctx: Escenario) -> None:
    for b in bloques(ctx):
        assert METAS_DISTINTAS not in [valor for fila in b.campos.values() for valor in fila], b.pi


@then(parsers.re(r'cada bloque dice «Indicador provisional» y la hoja «Curso» sigue diciendo Sí en indicadores provisionales'))
def _bloques_provisionales(ctx: Escenario) -> None:
    assert [b.pi for b in bloques(ctx)] == list(PIS)
    for b in bloques(ctx):
        assert b.campos["Aviso"][1] == "Indicador provisional" and b.campos["Aviso"][0] == "Aviso", b.pi
        # La fila de aviso va justo después de la meta, y su rótulo va en negrita.
        assert b.etiquetas[b.etiquetas.index("Meta (%)") + 1] == "Aviso"
        assert hoja(ctx).cell(row=b.filas_de["Aviso"], column=1).font.b
    curso = {fila[0]: fila[1] for fila in libro(ctx)["Curso"].iter_rows(min_row=3, max_col=2, values_only=True)}
    assert curso["Indicadores provisionales"] == "Sí"


@then(parsers.re(r'el cuadro A y el cuadro B existen como rangos combinados con borde y su celda superior izquierda está vacía'))
def _cuadros_existen(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    for letra in ("A", "B"):
        titulo_fila, rango = b.cuadros[letra]
        assert rango is not None, f"el cuadro {letra} no es un rango combinado"
        primera, columna, ultima, ultima_columna = rango
        assert primera == titulo_fila + 1 and columna == 1 and ultima > primera and ultima_columna > 1
        assert hoja(ctx).cell(row=primera, column=1).value is None
        borde = hoja(ctx).cell(row=primera, column=1).border
        assert all(lado is not None and lado.style for lado in (borde.left, borde.right, borde.top, borde.bottom)), letra
    # B va después de A, y los títulos son los de la sección III del R-18 oficial, completos.
    assert b.cuadros["B"][0] > b.cuadros["A"][1][2]  # type: ignore[index]
    assert b.cuadros["A_texto"][0].startswith("A. Identifique las causas principales que pudieron influir en no alcanzar el indicador")
    assert b.cuadros["A_texto"][0].endswith("(por ejemplo: planificación, participación, recursos, tiempos, entre otros).")
    assert b.cuadros["B_texto"][0] == ("B. Proponga acciones concretas que permitan superar las causas identificadas y/o mejorar el "
                                       "resultado del indicador")


@then(parsers.re(r'la instrucción dice «Llene ambos cuadros \(A y B\) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo \(B\)» con la meta del sistema'))
def _instruccion_con_meta(ctx: Escenario) -> None:
    assert bloque(ctx, "5.1").valor("Instrucción") == INSTRUCCION.replace("la meta", "80 %")


@then(parsers.re(r'su valor es nulo y su tipo de dato no es fórmula'))
def _cuadros_nulos(ctx: Escenario) -> None:
    for b in bloques(ctx):
        for letra in ("A", "B"):
            _, (primera, columna, ultima, ultima_columna) = b.cuadros[letra]  # type: ignore[misc]
            for fila in range(primera, ultima + 1):
                for col in range(columna, ultima_columna + 1):
                    celda = hoja(ctx).cell(row=fila, column=col)
                    assert celda.value is None and celda.data_type != "f", (b.pi, letra, celda.coordinate)
            ctx.extras.setdefault("cuadros_leidos", []).append((b.pi, letra))
    assert len(ctx.extras["cuadros_leidos"]) == 6


@then(parsers.re(r'la hoja no copia en ellos ninguna causa ni acción declarada'))
def _cuadros_sin_textos(ctx: Escenario) -> None:
    declarados = [t for par in ctx.filas("SELECT causa, accion FROM abet.mejora_declaracion_pi") for t in par]
    assert len(declarados) == 12
    for b in bloques(ctx):
        # Los textos declarados sí están en la lista de textos del bloque, y en ningún cuadro.
        assert {t["texto"] for t in b.textos} <= set(declarados) and b.textos
        for letra in ("A", "B"):
            _, (primera, columna, ultima, ultima_columna) = b.cuadros[letra]  # type: ignore[misc]
            celdas_ = [str(hoja(ctx).cell(row=f, column=c).value) for f in range(primera, ultima + 1) for c in range(columna, ultima_columna + 1)]
            assert not any(t in celda for t in declarados for celda in celdas_)


# Dados de r18_sintesis_conteos.feature

@given(parsers.re(r'que 5\.1 tiene dos secciones declaradas, la 410 como OPORTUNIDAD_MEJORA y la 412 como BUENA_PRACTICA, con las categorías de los pasos'))
def _dos_declaradas_en_5_1(ctx: Escenario) -> None:
    mundo(ctx)
    assert CATS["410"]["5.1"] == (["ALUMNOS"], ["METODOLOGIA"]) and CATS["412"]["5.1"] == (["CONTENIDO", "ALUMNOS"], ["METODOLOGIA"])
    assert (_tipos(ctx)[("410", "5.1")], _tipos(ctx)[("412", "5.1")]) == ("OPORTUNIDAD_MEJORA", "BUENA_PRACTICA")


@given(parsers.re(r'que la causa de la 412 en 5\.1 trae las categorías ALUMNOS y CONTENIDO'))
def _causa_de_la_412(ctx: Escenario) -> None:
    mundo(ctx)
    [(causa,)] = ctx.filas("SELECT d.categorias_causa FROM abet.mejora_declaracion_pi d JOIN abet.carga c USING (carga_id)"
                           " JOIN abet.seccion s USING (seccion_id) JOIN abet.pi p USING (pi_id) WHERE s.numero = '412' AND p.codigo = '5.1'")
    assert sorted(causa) == ["ALUMNOS", "CONTENIDO"]


@given(parsers.re(r'que la 411 declara 5\.1 antes de V1_17 como OPORTUNIDAD_MEJORA'))
def _411_sin_clasificar(ctx: Escenario) -> None:
    mundo(ctx, ("410",))
    publicar(ctx, "411", {pi: LOGRADOS["411"][pi] for pi in PIS_6})
    # Antes de V1_17 no había listas, y las filas que migra V1_17 quedan con las dos listas vacías.
    declarar(ctx, "411", cats={})
    assert _tipos(ctx)[("411", "5.1")] == "OPORTUNIDAD_MEJORA"
    ctx.extras["constancia_antes"] = None


@given(parsers.re(r'que la hoja «Síntesis por PI» tiene un cuadro de conteos'))
def _hay_un_cuadro_de_conteos(ctx: Escenario) -> None:
    mundo(ctx)
    descargar(ctx, "450002")


@given(parsers.re(r'que 450002 tiene la 410 y la 412 con carga PUBLICADA, la 410 con declaración vigente y la 412 solo con borrador'))
def _410_declarada_y_412_con_borrador(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), declaradas=("410",))
    solo_borrador(ctx, "412")


@given(parsers.re(r'que la 412 tiene el PI 4\.3 sin ningún calificado y una declaración vigente en los demás PI'))
def _412_sin_calificados_en_4_3(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), sin={"412": ("4.3",)})
    assert ctx.cuenta("mejora_declaracion_pi", "carga_id = %s", ctx.extras["cargas"]["412"]) == 5


@given(parsers.re(r'que 450002 tiene la 410 con declaración vigente, la 411 con carga PUBLICADA y solo borrador, la 412 con el PI 4\.3 sin ningún calificado y la 413 con carga PUBLICADA que no mide 4\.3'))
def _cuatro_secciones(ctx: Escenario) -> None:
    # La 412 no tiene declaración alguna, así que como sección está pendiente, pero en 4.3 no tiene calificados y no cuenta como tal.
    mundo(ctx, ("410", "411", "412"), declaradas=("410",), sin={"412": ("4.3",)})
    solo_borrador(ctx, "411")
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", ctx.extras["cargas"]["412"]) == 0
    publicar(ctx, "413", {pi: LOGRADOS["413"][pi] for pi in PIS})
    declarar(ctx, "413")
    assert ctx.cuenta("carga_columna", "carga_id = %s AND pi_codigo = '4.3'", ctx.extras["cargas"]["413"]) == 0


@given(parsers.re(r'que 450002 tiene declaraciones clasificadas en los seis PI de la 410 y de la 412'))
def _seis_pi_clasificados(ctx: Escenario) -> None:
    mundo(ctx)
    assert ctx.cuenta("mejora_declaracion_pi") == 12


@given(parsers.re(r'que la causa de la 410 en 5\.1 es «La entrega coincidió con la semana de parciales\.» con la categoría ALUMNOS'))
def _causa_de_la_410(ctx: Escenario) -> None:
    mundo(ctx)
    assert textos_de("410", ("5.1",))["5.1"][0] == "La entrega coincidió con la semana de parciales." and CATS["410"]["5.1"][0] == ["ALUMNOS"]


@given(parsers.re(r'que la acción de la 412 en 5\.1 trae las categorías CONTENIDO y METODOLOGIA'))
def _accion_de_la_412(ctx: Escenario) -> None:
    mundo(ctx, ("410", "412"), declaradas=("410",))
    declarar(ctx, "412", cats={**CATS["412"], "5.1": (cat("ALUMNOS", "CONTENIDO"), cat("CONTENIDO", "METODOLOGIA"))})


@given(parsers.re(r'que la 411 declara antes de V1_17 una acción que empieza por «=»'))
def _411_con_signo(ctx: Escenario) -> None:
    mundo(ctx, ("410",))
    publicar(ctx, "411", {pi: LOGRADOS["411"][pi] for pi in PIS_6})
    ctx.extras["accion"] = "=SUMA(A1:A9) revisar la rúbrica"
    declarar(ctx, "411", cats={}, textos={"5.1": ("Causa inventada con signo de fórmula.", ctx.extras["accion"])})


@given(parsers.re(r'que 5\.1 tiene textos declarados en la 410 y en la 412'))
def _textos_en_la_410_y_la_412(ctx: Escenario) -> None:
    # La 411 también declara 5.1 como oportunidad, para que el orden por sección dentro de un tipo y un campo tenga qué ordenar.
    mundo(ctx, ("410", "411", "412"))
    assert [_tipos(ctx)[(n, "5.1")] for n in ("410", "411", "412")] == ["OPORTUNIDAD_MEJORA", "OPORTUNIDAD_MEJORA", "BUENA_PRACTICA"]


@given(parsers.re(r'que las declaraciones inventadas de 450002 no traen datos de personas'))
def _declaraciones_sin_personas(ctx: Escenario) -> None:
    mundo(ctx, ("410", "411", "412"))
    # Hay cuentas con nombre en la base, y ninguna sale en la hoja.
    assert ctx.filas("SELECT count(*) FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")[0][0] >= 1


@given(parsers.re(r'que la coordinación descarga el R-18 de 450002 con declaraciones clasificadas'))
def _descarga_con_declaraciones_clasificadas(ctx: Escenario) -> None:
    mundo(ctx)
    ctx.extras["caplog"].clear()
    descargar(ctx, "450002")


# Cuando de r18_sintesis_conteos.feature

@when(parsers.re(r'la prueba lee su cabecera'))
def _lee_la_cabecera(ctx: Escenario) -> None:
    ctx.extras["cabeceras"] = [("Totales del curso", totales_cabecera(ctx))] + [(b.pi, b.cabecera) for b in bloques(ctx)]


def totales_cabecera(ctx: Escenario) -> list[Any]:
    totales(ctx)
    return ctx.extras["bloques"][1][1:7]


@when(parsers.re(r'la prueba lee la línea evento=descarga_r18 de abet\.api'))
def _lee_la_linea(ctx: Escenario) -> None:
    registros = [r for r in ctx.extras["caplog"].records if "evento=descarga_r18" in r.getMessage()]
    assert len(registros) == 1 and registros[0].levelno == logging.WARNING and registros[0].name == "abet.api"
    ctx.extras["linea"] = registros[0].getMessage()


# Entonces de r18_sintesis_conteos.feature

def fila_de(b: Bloque, rotulo: str) -> dict[str, Any]:
    return dict(zip(COLUMNAS, b.conteo[rotulo], strict=True))


def cuenta(b: Bloque, rotulo: str, **esperado: int) -> None:
    """La fila del cuadro trae los conteos dados, y cero en las columnas que no se nombran."""
    completo = {nombre: 0 for nombre in COLUMNAS} | {nombre.replace("_", " "): valor for nombre, valor in esperado.items()}
    assert fila_de(b, rotulo) == completo, (b.pi, rotulo, fila_de(b, rotulo))


@then(parsers.re(r'el cuadro de 5\.1 trae Alumnos 1 en «Oportunidad de mejora · Causas» y Alumnos 1 y Contenido 1 en «Buena práctica · Causas»'))
def _causas_de_5_1(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    assert list(b.conteo) == FILAS and b.cabecera == COLUMNAS
    cuenta(b, "Oportunidad de mejora · Causas", Alumnos=1, Textos=1)
    cuenta(b, "Buena práctica · Causas", Alumnos=1, Contenido=1, Textos=1)


@then(parsers.re(r'Metodología 1 en «Oportunidad de mejora · Acciones» y Metodología 1 en «Buena práctica · Acciones»'))
def _acciones_de_5_1(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    cuenta(b, "Oportunidad de mejora · Acciones", Metodología=1, Textos=1)
    cuenta(b, "Buena práctica · Acciones", Metodología=1, Textos=1)


@then(parsers.re(r'la fila «Buena práctica · Causas» de 5\.1 trae Alumnos 1, Contenido 1 y Textos 1'))
def _fila_con_dos_categorias(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    assert fila_de(b, "Buena práctica · Causas") == {"Contenido": 1, "Metodología": 0, "Alumnos": 1, "Articulación curricular": 0,
                                                     SIN_CLASIFICAR: 0, "Textos": 1}
    # Un solo texto cuenta en dos categorías: la suma por categoría supera a «Textos».
    fila = b.conteo["Buena práctica · Causas"]
    assert sum(fila[:5]) == 2 and fila[5] == 1


@then(parsers.re(r'la nota junto al cuadro dice que un texto con varias categorías cuenta una vez en cada una'))
def _nota_del_cuadro(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    assert hoja(ctx).cell(row=b.fila_de_la_nota, column=1).value == b.nota
    assert b.nota is not None and "texto con varias categorías cuenta una vez en cada una" in b.nota
    assert "una sola vez en «Textos»" in b.nota and "puede superar el número de textos" in b.nota


@then(parsers.re(r'el cuadro de 5\.1 trae 1 en «Sin clasificar» de «Oportunidad de mejora · Causas» y de «Oportunidad de mejora · Acciones»'))
def _sin_clasificar_de_5_1(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    cuenta(b, "Oportunidad de mejora · Causas", Alumnos=1, **{"Sin clasificar": 1}, Textos=2)
    cuenta(b, "Oportunidad de mejora · Acciones", Metodología=1, **{"Sin clasificar": 1}, Textos=2)
    # Un tipo sin textos en 5.1 queda en ceros.
    cuenta(b, "Buena práctica · Causas")
    ctx.extras["constancia_antes"] = _constancia(ctx)


def _constancia(ctx: Escenario) -> list[tuple[Any, ...]]:
    return [tuple(c.value for c in fila) for fila in libro(ctx)["Constancia"].iter_rows()]


@then(parsers.re(r'la hoja «Constancia» no cambia'))
def _constancia_no_cambia(ctx: Escenario) -> None:
    # La misma 411, declarada otra vez con categorías, es la declaración vigente y deja una Constancia igual.
    declarar(ctx, "411", cats=CATS["411"])
    descargar(ctx, "450002")
    assert _constancia(ctx) == ctx.extras["constancia_antes"]


@then(parsers.re(r'las columnas son Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos», en ese orden'))
def _columnas_en_orden(ctx: Escenario) -> None:
    assert COLUMNAS == ["Contenido", "Metodología", "Alumnos", "Articulación curricular", "Sin clasificar", "Textos"]
    assert [nombre for nombre, _ in ctx.extras["cabeceras"]] == ["Totales del curso", *PIS_6]
    for nombre, cabecera in ctx.extras["cabeceras"]:
        assert cabecera == COLUMNAS, nombre


@then(parsers.re(r'cada bloque dice «Secciones con carga publicada 2», «Secciones con declaración vigente 1» y «Secciones pendientes 1»'))
def _cobertura_de_dos(ctx: Escenario) -> None:
    for b in bloques(ctx):
        assert (b.campos["Secciones con carga publicada"][1:3], b.campos["Secciones con declaración vigente"][1:3],
                b.campos["Secciones pendientes"][1:3]) == ([2, "410, 412"], [1, "410"], [1, "412"]), b.pi
        assert b.campos["Secciones sin calificados en este indicador"][1:3] == [0, None], b.pi


@then(parsers.re(r'nombra las secciones por su número y no por su profesor'))
def _secciones_por_numero(ctx: Escenario) -> None:
    nombres = [n for (n,) in ctx.filas("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    for b in bloques(ctx):
        for etiqueta in ("Secciones con carga publicada", "Secciones con declaración vigente", "Secciones pendientes"):
            lista = b.campos[etiqueta][2]
            assert re.fullmatch(r"\d+(, \d+)*", lista), (b.pi, etiqueta)
            assert not any(n in lista for n in nombres)


@then(parsers.re(r'el bloque de 4\.3 cuenta la 412 como sin calificados y no como pendiente \(D-40\)'))
def _412_sin_calificados(ctx: Escenario) -> None:
    b = bloque(ctx, "4.3")
    assert [b.campos[e][1:3] for e in ("Secciones con carga publicada", "Secciones con declaración vigente", "Secciones pendientes",
                                       "Secciones sin calificados en este indicador")] == [[2, "410, 412"], [1, "410"], [0, None], [1, "412"]]
    # En los demás PI la 412 sí es una sección declarada.
    otro = bloque(ctx, "4.1")
    assert otro.campos["Secciones con declaración vigente"][1:3] == [2, "410, 412"] and otro.campos["Secciones pendientes"][1] == 0


@then(parsers.re(r'el bloque de 4\.3 dice «Secciones con carga publicada 3», «Secciones con declaración vigente 1», «Secciones pendientes 1» y «Secciones sin calificados en este indicador 1», con la 412 nombrada'))
def _reparto_de_4_3(ctx: Escenario) -> None:
    b = bloque(ctx, "4.3")
    assert [b.campos[e][1:3] for e in ("Secciones con carga publicada", "Secciones con declaración vigente", "Secciones pendientes",
                                       "Secciones sin calificados en este indicador")] == [[3, "410, 411, 412"], [1, "410"], [1, "411"], [1, "412"]]


@then(parsers.re(r'la 413 no cuenta en «Secciones con carga publicada» de ese bloque'))
def _413_no_cuenta(ctx: Escenario) -> None:
    b = bloque(ctx, "4.3")
    assert "413" not in b.campos["Secciones con carga publicada"][2]
    # En 5.1, que la 413 sí mide, cuenta con las demás.
    assert bloque(ctx, "5.1").campos["Secciones con carga publicada"][1:3] == [4, "410, 411, 412, 413"]
    ctx.extras["ultimo_bloque"] = b


@then(parsers.re(r'la carga publicada es igual a declaradas más pendientes más sin calificados'))
def _identidad_de_la_cobertura(ctx: Escenario) -> None:
    for b in bloques(ctx):
        carga, declaradas, pendientes, sin = (b.campos[e][1] for e in (
            "Secciones con carga publicada", "Secciones con declaración vigente", "Secciones pendientes",
            "Secciones sin calificados en este indicador"))
        assert carga == declaradas + pendientes + sin, b.pi


def _esperado_de_la_base(ctx: Escenario) -> dict[tuple[str, str], list[int]]:
    """Conteo por (tipo, campo) sobre las filas de la declaración vigente, sumando 1 por categoría, por «Sin clasificar» y por texto."""
    esperado = {(tipo, campo): [0] * 6 for tipo in ("OPORTUNIDAD_MEJORA", "BUENA_PRACTICA") for campo in ("causa", "accion")}
    for tipo, causa, accion in ctx.filas("SELECT tipo, categorias_causa, categorias_accion FROM abet.mejora_declaracion_pi"):
        for campo, lista in (("causa", causa), ("accion", accion)):
            fila = esperado[(tipo, campo)]
            for k, codigo in enumerate(categorias.CODIGOS):
                fila[k] += codigo in lista
            fila[4] += not lista
            fila[5] += 1
    return esperado


ROTULOS = {("OPORTUNIDAD_MEJORA", "causa"): FILAS[0], ("OPORTUNIDAD_MEJORA", "accion"): FILAS[1],
           ("BUENA_PRACTICA", "causa"): FILAS[2], ("BUENA_PRACTICA", "accion"): FILAS[3]}


@then(parsers.re(r'la hoja abre con «Totales del curso» y la fila de cada tipo y campo es la suma de los cuadros de los seis bloques, columna por columna'))
def _totales_suman_los_bloques(ctx: Escenario) -> None:
    assert [b.pi for b in bloques(ctx)] == list(PIS_6) and hoja(ctx)["A2"].value == "Totales del curso"
    suma = {rotulo: [sum(b.conteo[rotulo][k] for b in bloques(ctx)) for k in range(6)] for rotulo in FILAS}
    assert {rotulo: list(fila) for rotulo, fila in totales(ctx).items()} == suma
    # Y coinciden con el conteo de la prueba sobre las doce declaraciones, que no es el del código.
    assert suma == {ROTULOS[clave]: fila for clave, fila in _esperado_de_la_base(ctx).items()}
    assert sum(fila[5] for fila in suma.values()) == 24 and any(sum(f[:5]) > f[5] for f in suma.values())


@then(parsers.re(r'la nota explica que la suma por categoría puede superar el número de textos'))
def _nota_de_los_totales(ctx: Escenario) -> None:
    notas = ctx.extras["bloques"][2]
    assert any("puede superar el número de textos" in n for n in notas), notas
    assert any("Los cuadros A y B salen vacíos" in n and "no se guarda en la app" in n and "D-" not in n for n in notas), notas


@then(parsers.re(r'el bloque de 5\.1 trae una fila con Sección 410, Tipo «Oportunidad de mejora», Campo «Causa», Categorías «Alumnos» y ese texto'))
def _fila_del_texto(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    fila = {"seccion": "410", "tipo": "Oportunidad de mejora", "campo": "Causa", "categorias": "Alumnos",
            "texto": "La entrega coincidió con la semana de parciales."}
    assert fila in [{k: v for k, v in t.items() if k != "fila"} for t in b.textos]
    assert len(b.textos) == 4 and len({t["texto"] for t in b.textos}) == 4


@then(parsers.re(r'el bloque de 5\.1 trae una sola fila con ese texto y «Contenido; Metodología» en Categorías'))
def _una_sola_fila(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    texto = textos_de("412", ("5.1",))["5.1"][1]
    filas = [t for t in b.textos if t["texto"] == texto]
    assert len(filas) == 1 and filas[0]["categorias"] == "Contenido; Metodología"
    assert (filas[0]["seccion"], filas[0]["tipo"], filas[0]["campo"]) == ("412", "Buena práctica", "Acción")
    assert len(b.textos) == 4


@then(parsers.re(r'la fila de esa acción dice «Sin clasificar» en Categorías'))
def _accion_sin_clasificar(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    [fila] = [t for t in b.textos if t["texto"] == ctx.extras["accion"]]
    assert fila["categorias"] == SIN_CLASIFICAR and (fila["seccion"], fila["campo"]) == ("411", "Acción")
    ctx.extras["fila_del_texto"] = fila["fila"]


@then(parsers.re(r'la celda del texto se guarda como texto con prefijo de comilla'))
def _celda_con_comilla(ctx: Escenario) -> None:
    celda = hoja(ctx).cell(row=ctx.extras["fila_del_texto"], column=6)
    assert celda.value == ctx.extras["accion"] and celda.data_type == "s" and celda.quotePrefix
    for fila in hoja(ctx).iter_rows():
        for c in fila:
            assert c.data_type != "f", c.coordinate


@then(parsers.re(r'las filas del bloque van con oportunidad de mejora antes de buena práctica, causa antes de acción y sección de menor a mayor'))
def _orden_de_los_textos(ctx: Escenario) -> None:
    b = bloque(ctx, "5.1")
    assert [(t["seccion"], t["tipo"], t["campo"]) for t in b.textos] == [
        ("410", "Oportunidad de mejora", "Causa"), ("411", "Oportunidad de mejora", "Causa"),
        ("410", "Oportunidad de mejora", "Acción"), ("411", "Oportunidad de mejora", "Acción"),
        ("412", "Buena práctica", "Causa"), ("412", "Buena práctica", "Acción")]


@then(parsers.re(r'ninguna celda de «Síntesis por PI» contiene los nombres ni los correos inventados de la semilla'))
def _sin_nombres_ni_correos(ctx: Escenario) -> None:
    nombres = [n for (n,) in ctx.filas("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    correos = [c for (c,) in ctx.filas("SELECT correo FROM acceso.usuario_autorizado")]
    assert nombres and correos
    celdas_ = [str(c.value) for fila in hoja(ctx).iter_rows() for c in fila if c.value is not None]
    assert len(celdas_) > 100
    for texto in celdas_:
        assert not any(n in texto for n in nombres) and not any(c in texto for c in correos)
        assert "Profesor Inventado" not in texto and "example.invalid" not in texto


@then(parsers.re(r'ninguna celda coincide con el patrón de un código de 8 dígitos ni con el de un correo'))
def _sin_codigos_ni_correos(ctx: Escenario) -> None:
    for fila in hoja(ctx).iter_rows():
        for c in fila:
            if c.value is not None:
                assert not OCHO_CIFRAS.search(str(c.value)) and not CORREO.search(str(c.value)), c.coordinate


@then(parsers.re(r'la hoja no trae declarada_por ni el nombre de un profesor'))
def _sin_declarada_por(ctx: Escenario) -> None:
    for fila in hoja(ctx).iter_rows():
        for c in fila:
            if c.value is not None:
                assert "declarada_por" not in str(c.value) and "Profesor" not in str(c.value), c.coordinate
    assert not any(str(b.campos.get("Instrumento", [None, ""])[1]).startswith("Profesor") for b in bloques(ctx))


@then(parsers.re(r'la línea trae las mismas claves de la spec 016 y no trae causas, acciones ni categorías'))
def _linea_sin_textos(ctx: Escenario) -> None:
    linea = ctx.extras["linea"]
    claves = re.findall(r"(\w+)=", linea)
    assert claves == ["evento", "hora", "usuario_id", "periodo", "asignatura", "incluidas", "omitidas"], linea
    assert "incluidas=410,412" in linea and "omitidas=411" in linea  # la 411 es una sección de la base sin carga
    textos = [t for par in ctx.filas("SELECT causa, accion FROM abet.mejora_declaracion_pi") for t in par]
    assert textos and not any(t in linea for t in textos)
    nombres = [c.nombre for c in categorias.CATALOGO] + list(categorias.CODIGOS)
    assert not any(n.lower() in linea.lower() for n in nombres) and "categor" not in linea.lower()


def test_los_nombres_de_las_categorias_salen_en_el_orden_del_catalogo() -> None:
    """La base ya exige las listas en el orden del catálogo, así que el orden de la hoja se prueba sobre el escritor de nombres."""
    assert r18._nombres(["ARTICULACION_CURRICULAR", "METODOLOGIA", "CONTENIDO", "ALUMNOS"]) == (
        "Contenido; Metodología; Alumnos; Articulación curricular")
    assert r18._nombres(["METODOLOGIA", "CONTENIDO"]) == "Contenido; Metodología"
    assert r18._nombres([]) == r18._nombres(None) == SIN_CLASIFICAR


def test_la_meta_con_decimales_sale_con_coma_en_la_instruccion() -> None:
    """Las metas de los escenarios son enteras, así que la fraccionaria se prueba sobre el escritor del texto (revisión del
    2026-12-09, OpenCode). La meta llega como float por resultados.cifra."""
    assert r18._meta_texto(72.5) == "72,5 %"
    assert r18._meta_texto(65.0) == "65 %"
    assert r18._meta_texto(80.0) == "80 %"
