"""R-18 oficial de un curso en un periodo, un libro de cuatro hojas armado sobre la plantilla de la carrera (spec 022, T341 a T343).

Las reglas viven en specs/features/r18/r18.spec.md (BR-R18-01 a BR-R18-16) y el diseño en specs/022-r18-oficial/plan.md (AD-345 a
AD-351). Este módulo no conoce FastAPI. armar() lee con la conexión y la transacción que recibe, sin escribir ni confirmar, y
devuelve el libro en bytes junto con el nombre del archivo y los números de las secciones, para la línea de registro de la ruta 22
GET /api/resumen-curso/r18.xlsx. La ruta decide antes, con abet_carga/analisis_curso.py, si el curso está listo y su análisis
vigente, así que armar() nunca produce un libro con una parte sin llenar.

1. El libro sale de plantillas/R018_oficial.xlsx, las hojas I_y_II y III_y_IV del formato SIG-01-3-FI-R-18 vaciadas, y suma
   «Resumen por categorías» y «Constancia», en ese orden. Solo escribe valores y nunca fórmulas (BR-R17-04): cada texto pasa por
   abet_carga/celdas.py, que lo guarda como texto con el prefijo de comilla si empieza por «=», «+», «-» o «@». Las cifras salen de
   resultados.cifras_del_curso() y del estado del curso, las mismas de la ruta 20 y de la ruta 29, y una cifra nula queda como celda
   vacía y nunca como 0 (D-73).
2. La plantilla trae dos PI. Con uno se ocultan la fila 20 de I_y_II, sus filas 73 a 119 y la fila 8 de III_y_IV. Con n mayores
   que 2 se abren n - 2 filas en la sección I de I_y_II, y cada bloque de 49 filas de la sección II se copia hasta el sexto. Los
   cuadros A y B de III_y_IV llevan un renglón combinado de B a J por cada PI con calificados (AD-348), y las áreas de impresión se
   recalculan. Con más de seis PI o de 44 secciones no hay libro: la ruta responde 422 antes de llamar a armar().
3. El alto de cada renglón de los cuadros A y B es de 15 puntos por línea, contando la línea del rótulo del PI, entre 15 y 409. El de
   cada fila de la sección I toma el mayor número de líneas de las tres celdas de texto. No se usa alto_de_fila_final(), que descuenta
   los 30 puntos de los recuadros de tres filas del R-17.
4. D13 y D14 siguen AD-350. En un curso de una sección, D13 lleva los profesores de esa sección con nombre, como D10 del R-17, y D14 el
   día, en hora de Lima, de su declaración vigente del R-17. En un curso de varias secciones, D13 lleva el nombre de la cuenta que
   declaró el análisis del curso, o queda vacía si no tiene nombre, y D14 el día de esa declaración. El correo nunca sale, y el nombre
   de una persona sale solo en D13 (BR-R18-05, enmendada).
5. El libro es PROVISIONAL, con la franja en B8:I8, el título «R-18 … PROVISIONAL» y el sufijo del nombre del archivo, si alguna cifra
   del curso viene de un conjunto de reglas que no está aprobado o no define NIVEL_ESPERADO, META_LOGRO y TRATO_SIN_EVIDENCIA
   (resultados.py, bool_or de la vista del R-17). La forma «Código: SIG-01-3-FI-R-18» se reinyecta al final, una sola vez, con
   abet_carga/forma_r18.py, porque openpyxl no conserva las formas al guardar (AD-349).
6. «Resumen por categorías» cuenta, por PI, las causas y las acciones que declaró cada sección en su R-17 vigente según las cuatro
   categorías de Claudia, y lista cada texto con su sección (BR-R18-12 y BR-R18-14). Desde la enmienda del 2026-12-11 (J-173, K5) el
   análisis del curso, que ya se clasifica, va en dos filas «Curso» al final de cada bloque de un curso de varias secciones, después de
   las filas de las secciones y sin entrar en los conteos, que sintetiza ese mismo análisis y los contaría dos veces. Un curso de una
   sección no las lleva, porque su análisis es el R-17 de esa sección. La hoja no lleva nombres ni totales del curso, que mezclarían
   indicadores distintos. «Constancia» dice de dónde sale cada cifra, qué R-17 y qué análisis cubre
   el libro y el nivel esperado de los PI que no usan el 3.
"""

from __future__ import annotations

import io
from collections.abc import Sequence
from copy import copy
from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

import openpyxl
import psycopg
from openpyxl.drawing.image import Image
from openpyxl.cell.cell import MergedCell
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, TwoCellAnchor
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.cell_range import CellRange
from openpyxl.worksheet.merge import MergedCellRange
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.worksheet.worksheet import Worksheet
from psycopg.rows import dict_row

import abet_carga
from abet_carga import analisis_curso, categorias, celdas, forma_r18, r17, resultados
from abet_carga.analisis_curso import AnalisisVigente, EstadoDelCurso
from abet_carga.constancia import HORA_DE_LIMA

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLA = RAIZ / "plantillas" / "R018_oficial.xlsx"
LOGOTIPO = r17.LOGOTIPO
AUTOR = r17.AUTOR
FUENTE = r17.FUENTE
HOJA_I = "I_y_II"
HOJA_III = "III_y_IV"
HOJA_RESUMEN = "Resumen por categorías"
HOJA_CONSTANCIA = "Constancia"
HOJAS = (HOJA_I, HOJA_III, HOJA_RESUMEN, HOJA_CONSTANCIA)
TOPE_DE_PI = r17.TOPE_DE_PI
TOPE_DE_SECCIONES = analisis_curso.TOPE_DE_SECCIONES
SECCIONES_POR_BLOQUE = TOPE_DE_SECCIONES

# Geometría de la plantilla, en filas de las dos hojas (plan.md, «Mapa de celdas del libro»).
PRIMERA_FILA_DE_PI = 19
FILA_DEL_PRIMER_BLOQUE = 24
FILAS_DEL_BLOQUE = 49
SECCIONES_DEL_BLOQUE = 44
FILA_DE_LA_FRANJA = 8
FILA_DE_LOS_PI_DE_III = 7
FILA_DEL_CUADRO_A = 13
# Ancho, en caracteres, de las celdas donde el texto envuelve: C:D, E:F y G:I de la sección I, y B a J de III_y_IV (plan.md, AD-348).
ANCHOS_DE_LA_SECCION_I = (28.8, 27.0, 34.0)
ANCHOS_DE_III = {"C": 26.2, "D": 14.2, "E": 25.9, "H": 49.0}
ANCHO_DE_LOS_CUADROS = 147.5
# D13:I13 de I_y_II, la suma de las columnas D a I de la plantilla (13,0 + 15,2 + 11,8 + 13,0 + 8,8 + 12,2).
ANCHO_DE_D13_I13 = 74.0
ALTO_DE_LINEA = r17.ALTO_DE_LINEA
TOPE_DE_ALTO = r17.TOPE_DE_ALTO
ENVUELTO = Alignment(horizontal="left", vertical="top", wrap_text=True)

# Textos que ve la persona, literales de los .feature (r18_hojas_oficiales, r18_marcas_y_constancia y r18_resumen_por_categorias).
LOGRADO = r17.LOGRADO
NO_LOGRADO = ("El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar, inicie el proceso de mejora: "
              "Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura")
FRANJA_SIN_APROBAR = "R-18 PROVISIONAL. Las reglas de la carrera aún no están aprobadas."
FRANJA_SIN_DEFINIR = ("R-18 PROVISIONAL. Las reglas de la carrera están aprobadas, pero no definen todos los parámetros que usa el "
                      "R-18.")
DOCUMENTO = "Constancia del R-18"
ORIGEN = "R-17 de la carga publicada de cada sección"
DECLARADO_POR = "Coordinación del curso"
FRASE_FINAL = "Los números de este R-18 los calcula el sistema desde las cargas registradas, no desde fórmulas."
NOTA_DEL_NIVEL = "F cuenta los calificados que no llegan al nivel esperado y G los que llegan, y no los niveles 1 y 2 ni 3 y 4."
ENCABEZADOS_DE_LA_CONSTANCIA = ("Sección", "Carga", "Carrera", "Conjunto de reglas", "Declaración del R-17")
SIN_TEXTOS = "Sin textos declarados en este indicador."
SIN_CLASIFICAR = "Sin clasificar"
# Enmienda del 2026-12-11 (K5). El valor de la columna Sección de las dos filas del análisis del curso en «Resumen por categorías».
CURSO = "Curso"
TIPOS = {analisis_curso.OPORTUNIDAD_MEJORA: "Oportunidad de mejora", analisis_curso.BUENA_PRACTICA: "Buena práctica"}
NOTA_CONTEO = ("Un texto con varias categorías cuenta una vez en cada una de ellas y una sola vez en «Textos», así que la suma "
               "por categoría puede superar el número de textos.")
FILAS_DE_CONTEO = ((analisis_curso.OPORTUNIDAD_MEJORA, "causa"), (analisis_curso.OPORTUNIDAD_MEJORA, "accion"),
                   (analisis_curso.BUENA_PRACTICA, "causa"), (analisis_curso.BUENA_PRACTICA, "accion"))
CAMPOS = {"causa": "Causas", "accion": "Acciones"}
CAMPO_UNO = {"causa": "Causa", "accion": "Acción"}
COLUMNAS_DE_CONTEO = [c.nombre for c in categorias.CATALOGO] + [SIN_CLASIFICAR, "Textos"]
NEGRITA = Font(name=FUENTE, bold=True)
NORMAL = Font(name=FUENTE)
GRIS = PatternFill("solid", fgColor="D9D9D9")
LINEA = Side(style="thin", color="808080")
BORDE = Border(left=LINEA, right=LINEA, top=LINEA, bottom=LINEA)
ENVOLVER = Alignment(wrap_text=True, vertical="top")
ANCHO_DE_LOS_TEXTOS = 70
ANCHO_DE_LAS_CATEGORIAS = 28
# Las líneas que caben en una fila sin pasar de los 409 puntos de Excel, 27 a 15 puntos.
LINEAS_POR_FILA = int(r17.TOPE_DE_ALTO // r17.ALTO_DE_LINEA)

_CARGAS = """
SELECT c.carga_id, c.carrera_id, ca.codigo AS carrera, ca.nombre AS carrera_nombre, cr.version AS conjunto,
       cr.estado AS conjunto_estado
FROM abet.carga c
JOIN abet.carrera ca         ON ca.carrera_id = c.carrera_id
JOIN abet.conjunto_reglas cr ON cr.conjunto_reglas_id = c.conjunto_reglas_id
WHERE c.carga_id = ANY(CAST(%s AS bigint[]))
"""
_ASIGNATURA = "SELECT nombre FROM abet.asignatura WHERE asignatura_id = %s"
# El instrumento y la descripción de cada PI del plan del curso, unidos como en r17._PLAN: por el periodo y la asignatura y la
# carrera de las cargas.
_PLAN = """
SELECT DISTINCT p.so_numero AS so, p.codigo AS pi, p.descripcion, i.nombre AS instrumento, pm.descripcion_instrumento
FROM abet.plan_medicion pm
JOIN abet.pi p             ON p.pi_id = pm.pi_id
LEFT JOIN abet.instrumento i ON i.instrumento_id = pm.instrumento_id
WHERE pm.periodo_id = %s AND pm.asignatura_id = %s AND pm.carrera_id = %s
"""


@dataclass(frozen=True)
class R18:
    """El libro ya guardado en bytes, el nombre del archivo y los números de las secciones que cubre.

    analisis dice de dónde sale el análisis de los cuadros, CURSO si es la declaración del curso y SECCION si es la del R-17 de su
    única sección, y la ruta lo escribe en la línea de registro (AD-345). omitidas queda vacía, porque el libro solo sale con todas
    las secciones, y existe para que la línea conserve las claves de BR-R18-01.
    """

    contenido: bytes
    nombre: str
    incluidas: list[str]
    omitidas: list[str]
    analisis: str
    provisional: bool


def nombre_del_archivo(asignatura: str, periodo: str, provisional: bool) -> str:
    """R018_{codigo}_{periodo}[_PROVISIONAL].xlsx. ck_asignatura_codigo y ck_periodo_codigo dejan solo cifras y guiones."""
    return f"R018_{asignatura}_{periodo}{'_PROVISIONAL' if provisional else ''}.xlsx"


def armar(conexion: psycopg.Connection, estado: EstadoDelCurso, analisis: AnalisisVigente, ahora: datetime | None = None) -> R18:
    """Arma el R-18 oficial del curso del estado dado, ya listo, sin bloqueo y con su análisis vigente.

    Se llama dentro de la transacción READ ONLY y REPEATABLE READ de la ruta, así que el estado, el plan, las cargas y el nombre de
    quien declaró salen de la misma instantánea, y no escribe. estado.indicadores y analisis traen un PI por cada PI con calificados.
    """
    assert estado.listo and not estado.bloqueo and not analisis.desactualizada, "el R-18 solo se arma con el curso listo y vigente"
    pis = estado.cifras.plan
    assert 1 <= len(pis) <= TOPE_DE_PI and estado.total <= TOPE_DE_SECCIONES
    ahora = ahora or datetime.now(HORA_DE_LIMA)
    cargas = _cargas(conexion, estado)
    carrera = next(iter(cargas.values()))
    plan = _plan(conexion, estado, carrera["carrera_id"])
    provisional = any(fila["provisional"] for fila in estado.cifras.del_curso.values())
    secciones = sorted(estado.secciones, key=lambda s: _numero_de_seccion(s.numero))
    libro = openpyxl.load_workbook(PLANTILLA)
    asignatura = _asignatura(conexion, estado)
    _hoja_i_y_ii(libro[HOJA_I], conexion, estado, analisis, secciones, plan, carrera["carrera_nombre"], asignatura, provisional,
                 [c["conjunto_estado"] for c in cargas.values()])
    _hoja_iii_y_iv(libro[HOJA_III], estado, analisis, plan)
    _ajustar_la_impresion(libro[HOJA_I], libro[HOJA_III])
    _hoja_resumen(libro.create_sheet(HOJA_RESUMEN), conexion, estado, analisis)
    _hoja_constancia(libro.create_sheet(HOJA_CONSTANCIA), estado, analisis, secciones, cargas, asignatura, provisional, ahora)
    _propiedades(libro, estado, provisional, ahora)
    _logotipo(libro[HOJA_I])
    salida = io.BytesIO()
    libro.save(salida)
    contenido = forma_r18.reinyectar_forma(salida.getvalue())
    return R18(contenido, nombre_del_archivo(estado.asignatura, estado.periodo, provisional), [s.numero for s in secciones], [],
               "curso" if analisis.origen == analisis_curso.ORIGEN_CURSO else "seccion", provisional)


# Lectura

def _numero_de_seccion(numero: str) -> tuple[int, str]:
    return (int(numero), numero) if numero.isdigit() else (10 ** 9, numero)


def _cargas(conexion: psycopg.Connection, estado: EstadoDelCurso) -> dict[int, dict[str, Any]]:
    """La carrera y el conjunto de reglas de cada carga PUBLICADA del curso, por carga_id."""
    with conexion.cursor(row_factory=dict_row) as cursor:
        filas = cursor.execute(_CARGAS, ([s.carga_id for s in estado.secciones if s.carga_id is not None],)).fetchall()
    return {fila["carga_id"]: fila for fila in filas}


def _asignatura(conexion: psycopg.Connection, estado: EstadoDelCurso) -> str:
    with conexion.cursor(row_factory=dict_row) as cursor:
        fila = cursor.execute(_ASIGNATURA, (estado.asignatura_id,)).fetchone()
    assert fila is not None
    return str(fila["nombre"])


def _plan(conexion: psycopg.Connection, estado: EstadoDelCurso, carrera_id: int) -> dict[tuple[int, str], dict[str, Any]]:
    with conexion.cursor(row_factory=dict_row) as cursor:
        filas = cursor.execute(_PLAN, (estado.periodo_id, estado.asignatura_id, carrera_id)).fetchall()
    return {(fila["so"], fila["pi"]): fila for fila in filas}


# Geometría de las hojas oficiales

def _clonar_fila(hoja: Worksheet, origen: int, destino: int) -> None:
    """Copia a la fila destino el formato, los valores, el alto y las combinaciones de una sola fila de la fila origen."""
    for celda in hoja[origen]:
        nueva = hoja.cell(row=destino, column=celda.column)
        if celda.has_style:
            nueva._style = copy(celda._style)
        if celda.value is not None:
            nueva.value = celda.value
    dimension = hoja.row_dimensions[origen]
    hoja.row_dimensions[destino].height = dimension.height
    for rango in list(hoja.merged_cells.ranges):
        if rango.min_row == rango.max_row == origen:
            hoja.merge_cells(start_row=destino, start_column=rango.min_col, end_row=destino, end_column=rango.max_col)


def _insertar_filas(hoja: Worksheet, despues: int, cantidad: int, modelo: int) -> None:
    """Abre cantidad filas después de la fila dada, con el formato de la fila modelo, y baja todo lo que estaba debajo.

    openpyxl no mueve las combinaciones ni los altos al mover celdas, así que se guardan y se vuelven a poner. La fila modelo
    debe estar en la fila dada o arriba, para que no se mueva.
    """
    if cantidad <= 0:
        return
    ultima, columnas = hoja.max_row, hoja.max_column
    debajo = [CellRange(rango.coord) for rango in hoja.merged_cells.ranges if rango.min_row > despues]
    for rango in list(hoja.merged_cells.ranges):
        if rango.min_row > despues:
            hoja.merged_cells.remove(rango)
    alturas = {fila: (dim.height, dim.hidden) for fila, dim in hoja.row_dimensions.items() if fila > despues}
    if ultima > despues:
        hoja.move_range(f"A{despues + 1}:{get_column_letter(columnas)}{ultima}", rows=cantidad)
    for rango in debajo:
        rango.shift(row_shift=cantidad)
        hoja.merged_cells.add(MergedCellRange(hoja, rango.coord))
    for fila in alturas:
        hoja.row_dimensions[fila].height = None
        hoja.row_dimensions[fila].hidden = False
    for fila, (alto, oculta) in alturas.items():
        hoja.row_dimensions[fila + cantidad].height = alto
        hoja.row_dimensions[fila + cantidad].hidden = oculta
    for desplazamiento in range(1, cantidad + 1):
        _clonar_fila(hoja, modelo, despues + desplazamiento)


def _lineas_maximas(textos: Sequence[tuple[str | None, float]]) -> int:
    """El mayor número de líneas que ocupa un texto de cada par (texto, ancho), de una línea si no hay texto."""
    return max([1] + [r17.lineas_del_recuadro(texto, ancho) for texto, ancho in textos if texto])


def lineas_del_renglon(texto: str) -> int:
    """Las líneas que ocupa el texto de un renglón combinado de B a J de los cuadros A y B, con la del rótulo del PI (AD-348).

    Cada salto de línea ocupa un renglón y cada renglón se parte a ANCHO_DE_LOS_CUADROS caracteres. La usan el libro, para el alto
    de la fila, y la ruta 31, para rechazar el análisis que no cabe (corrección D3 del PR 129), así que las dos miden igual.
    """
    return r17.lineas_del_recuadro(texto, ANCHO_DE_LOS_CUADROS)


def cabe_en_el_renglon(texto: str) -> bool:
    """Si el renglón muestra entero su texto, esto es, si sus líneas a 15 puntos no pasan de los 409 del tope de Excel.

    27 líneas miden 405 puntos y caben. 28 miden 420 y Excel cortaría el final sin avisar.
    """
    return ALTO_DE_LINEA * lineas_del_renglon(texto) <= TOPE_DE_ALTO


def _partes_del_texto(texto: str, ancho: float) -> list[str]:
    """El texto partido solo en sus saltos de línea, en partes de LINEAS_POR_FILA líneas o menos al ancho dado (D4 del PR 129).

    Un renglón nunca se parte por la mitad. Unidas por «\\n», las partes dan el texto completo.
    """
    partes: list[list[str]] = [[]]
    ocupadas = 0
    for renglon in texto.split("\n"):
        lineas = r17.lineas_del_recuadro(renglon, ancho)
        if partes[-1] and ocupadas + lineas > LINEAS_POR_FILA:
            partes.append([])
            ocupadas = 0
        partes[-1].append(renglon)
        ocupadas += lineas
    return ["\n".join(parte) for parte in partes]


def _alto(lineas: int, minimo: float = ALTO_DE_LINEA) -> float:
    """15 puntos por línea, entre el mínimo y los 409 puntos del tope de Excel (AD-348)."""
    return min(TOPE_DE_ALTO, max(minimo, ALTO_DE_LINEA * lineas))


def _fraccion(porcentaje: Decimal | None) -> float | None:
    """Porcentaje de la base, como 72,5, en la fracción que muestra el formato de Excel, 0,725, o None si no hay cifra."""
    return None if porcentaje is None else float(porcentaje / 100)


def _dia_de_lima(momento: datetime) -> date:
    return momento.astimezone(HORA_DE_LIMA).date()


# I_y_II

def _hoja_i_y_ii(hoja: Worksheet, conexion: psycopg.Connection, estado: EstadoDelCurso, analisis: AnalisisVigente,
                 secciones: Sequence[analisis_curso.SeccionDelCurso], plan: dict[tuple[int, str], dict[str, Any]], carrera: str,
                 asignatura: str, provisional: bool, estados_de_reglas: Sequence[str]) -> None:
    pis = estado.cifras.plan
    cantidad = len(pis)
    extra = max(cantidad - 2, 0)
    primera = FILA_DEL_PRIMER_BLOQUE + extra
    _insertar_filas(hoja, 20, extra, 20)
    for k in range(2, cantidad):
        for desplazamiento in range(FILAS_DEL_BLOQUE):
            origen = primera + FILAS_DEL_BLOQUE + desplazamiento
            _clonar_fila(hoja, origen, primera + FILAS_DEL_BLOQUE * k + desplazamiento)
    celdas.escribir(hoja, "B7", f"Carrera de {carrera}")
    celdas.escribir(hoja, "D11", estado.asignatura)
    celdas.escribir(hoja, "D12", asignatura)
    _d13(hoja, _coordinador(conexion, estado, analisis))
    celdas.escribir(hoja, "D14", _dia_de_lima(analisis.declarada_en), "dd/mm/yyyy")
    celdas.escribir(hoja, "H14", estado.periodo)
    if provisional:
        _franja(hoja, FRANJA_SIN_APROBAR if any(e != "APROBADO" for e in estados_de_reglas) else FRANJA_SIN_DEFINIR)
    for indice, elemento in enumerate(pis):
        detalle = plan.get((elemento["so"], elemento["pi"]), {})
        fila = PRIMERA_FILA_DE_PI + indice
        descripcion, instrumento, de_instrumento = detalle.get("descripcion"), detalle.get("instrumento"), detalle.get(
            "descripcion_instrumento")
        celdas.escribir(hoja, f"B{fila}", elemento["pi"])
        celdas.escribir(hoja, f"C{fila}", descripcion)
        celdas.escribir(hoja, f"E{fila}", instrumento)
        celdas.escribir(hoja, f"G{fila}", de_instrumento)
        hoja.row_dimensions[fila].height = _alto(_lineas_maximas(list(zip((descripcion, instrumento, de_instrumento),
                                                                           ANCHOS_DE_LA_SECCION_I, strict=True))))
        _bloque_de_la_seccion_ii(hoja, primera + FILAS_DEL_BLOQUE * indice, estado, secciones, elemento)
    if cantidad == 1:
        # La plantilla trae dos PI, así que con uno se ocultan la segunda fila de la sección I y el segundo bloque entero.
        for fila in [20, *range(primera + FILAS_DEL_BLOQUE, primera + FILAS_DEL_BLOQUE + 47)]:
            _ocultar(hoja, fila)
    ultimo = primera + FILAS_DEL_BLOQUE * (cantidad - 1) + 46 if cantidad > 1 else primera + 46
    hoja.print_area = f"A1:J{ultimo}"


def _ajustar_la_impresion(*hojas: Worksheet) -> None:
    """Ajusta cada hoja al ancho de una página y deja el alto libre, y la abre en A1.

    El adjunto trae «ajustar a una página» sin fitToHeight, que Excel toma como 1, y con seis PI el área llega a 319 filas y se
    encogía a una sola hoja A4. La vista de I_y_II venía guardada en B64, en medio del primer bloque.
    """
    for hoja in hojas:
        hoja.page_setup.fitToWidth = 1
        hoja.page_setup.fitToHeight = 0
        hoja.sheet_view.topLeftCell = "A1"


def _d13(hoja: Worksheet, texto: str | None) -> None:
    """D13:I13 con ajuste de texto y la fila 13 tan alta como pide el texto, como D10 del R-17 (r17._profesores_en_d10).

    Con tres profesores de nombre largo el texto pasa de una línea y se cortaba, porque la fila de la plantilla es de 19,5 puntos.
    """
    celdas.escribir(hoja, "D13", texto)
    if not texto:
        return
    hoja["D13"].alignment = ENVUELTO
    lineas = r17.lineas_del_recuadro(texto, ANCHO_DE_D13_I13)
    if lineas > 1:
        hoja.row_dimensions[13].height = _alto(lineas)


def _ocultar(hoja: Worksheet, fila: int) -> None:
    """Oculta una fila y la deja sin valores, con el formato de la plantilla, como las filas de PI sin uso del R-17."""
    for celda in hoja[fila]:
        if not isinstance(celda, MergedCell):
            celda.value = None
    hoja.row_dimensions[fila].hidden = True


def _coordinador(conexion: psycopg.Connection, estado: EstadoDelCurso, analisis: AnalisisVigente) -> str | None:
    """D13 de AD-350. Los profesores de la única sección o el nombre de la cuenta que declaró el análisis del curso."""
    if estado.una_seccion:
        carga_id = estado.secciones[0].carga_id
        assert carga_id is not None
        return r17._profesores(conexion, carga_id)
    return analisis_curso.quien_declaro(conexion, analisis.declarada_por)


def _franja(hoja: Worksheet, texto: str) -> None:
    """La franja PROVISIONAL de B8:I8, con el estilo de la del R-17: letra roja en negrita sobre relleno amarillo y alto 30."""
    hoja.merge_cells(f"B{FILA_DE_LA_FRANJA}:I{FILA_DE_LA_FRANJA}")
    celdas.escribir(hoja, f"B{FILA_DE_LA_FRANJA}", texto)
    celda = hoja[f"B{FILA_DE_LA_FRANJA}"]
    celda.font = Font(name=FUENTE, size=11, bold=True, color="FFC00000")
    celda.fill = PatternFill(fill_type="solid", start_color="FFFFF2CC", end_color="FFFFF2CC")
    celda.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    hoja.row_dimensions[FILA_DE_LA_FRANJA].height = 30


def _bloque_de_la_seccion_ii(hoja: Worksheet, inicio: int, estado: EstadoDelCurso,
                             secciones: Sequence[analisis_curso.SeccionDelCurso], elemento: dict[str, Any]) -> None:
    """El bloque de un PI: su código, una fila por sección y el porcentaje del curso al final (AD-347)."""
    so, pi = elemento["so"], elemento["pi"]
    celdas.escribir(hoja, f"F{inicio}", pi)
    for indice, seccion in enumerate(secciones):
        fila = inicio + 2 + indice
        celdas.escribir(hoja, f"B{fila}", seccion.numero)
        cifras = estado.cifras.por_seccion.get((seccion.seccion_id, so, pi))
        if cifras is None:
            continue
        calificados = int(cifras["n_total"]) - int(cifras["n_sin_evidencia"])
        if cifras["n_esperado_o_superior"] is not None:
            # Sin nivel esperado definido no hay con qué comparar y F, G e I quedan vacías, nunca en 0 (D-73).
            logrados = int(cifras["n_esperado_o_superior"])
            celdas.escribir(hoja, f"F{fila}", calificados - logrados)
            celdas.escribir(hoja, f"G{fila}", logrados)
        if calificados:
            celdas.escribir(hoja, f"H{fila}", calificados)
            celdas.escribir(hoja, f"I{fila}", _fraccion(cifras["pct_logro_sobre_calificados"]), "0.0%")
    del_curso = estado.cifras.del_curso.get((so, pi))
    if del_curso is not None and int(del_curso["calificados"]):
        celdas.escribir(hoja, f"F{inicio + 46}", _fraccion(del_curso["pct_sobre_calificados"]), "0.00%")


# III_y_IV

def _hoja_iii_y_iv(hoja: Worksheet, estado: EstadoDelCurso, analisis: AnalisisVigente,
                   plan: dict[tuple[int, str], dict[str, Any]]) -> None:
    pis = estado.cifras.plan
    cantidad = len(pis)
    con_calificados = {(i.so, i.pi): i for i in estado.indicadores}
    declarados = {(i.so, i.pi): i for i in analisis.indicadores}
    renglones = [(i.so, i.pi) for i in estado.indicadores] or [(pis[0]["so"], pis[0]["pi"])]
    extra_de_pi = max(cantidad - 2, 0)
    por_cuadro = len(renglones)
    _insertar_filas(hoja, 8, extra_de_pi, 8)
    fila_a = FILA_DEL_CUADRO_A + extra_de_pi
    _insertar_filas(hoja, fila_a, por_cuadro - 1, fila_a)
    fila_rotulo_b = fila_a + por_cuadro + 1
    fila_b = fila_rotulo_b + 1
    _insertar_filas(hoja, fila_b, por_cuadro - 1, fila_b)
    for indice, elemento in enumerate(pis):
        fila = FILA_DE_LOS_PI_DE_III + indice
        detalle = plan.get((elemento["so"], elemento["pi"]), {})
        celdas.escribir(hoja, f"B{fila}", elemento["pi"])
        celdas.escribir(hoja, f"C{fila}", detalle.get("descripcion"))
        celdas.escribir(hoja, f"D{fila}", detalle.get("instrumento"))
        celdas.escribir(hoja, f"E{fila}", detalle.get("descripcion_instrumento"))
        fila_del_curso = estado.cifras.del_curso.get((elemento["so"], elemento["pi"]))
        meta = fila_del_curso["meta_logro_pct"] if fila_del_curso else None
        # «0%» redondea una meta como 72,5 % a 73 %, junto a un logro de 72,5 % y a «Logró alcanzar», así que solo la meta entera lo usa.
        celdas.escribir(hoja, f"G{fila}", _fraccion(meta), "0%" if meta is None or meta == int(meta) else "0.0%")
        indicador = con_calificados.get((elemento["so"], elemento["pi"]))
        plan_de_accion = None
        if indicador is not None:
            celdas.escribir(hoja, f"F{fila}", _fraccion(indicador.logro), "0.0%")
            llega = resultados.en_meta(indicador.logro, indicador.meta)
            plan_de_accion = None if llega is None else (LOGRADO if llega else NO_LOGRADO)
        celdas.escribir(hoja, f"H{fila}", plan_de_accion)
        textos = [detalle.get("descripcion"), detalle.get("instrumento"), detalle.get("descripcion_instrumento"), plan_de_accion]
        anchos = [ANCHOS_DE_III["C"], ANCHOS_DE_III["D"], ANCHOS_DE_III["E"], ANCHOS_DE_III["H"]]
        hoja.row_dimensions[fila].height = _alto(_lineas_maximas(list(zip(textos, anchos, strict=True))), 30)
    for indice, clave in enumerate(renglones):
        elemento = declarados.get(clave)
        indicador = con_calificados.get(clave)
        if indicador is None or elemento is None:
            continue
        causa, accion = r17.componer_recuadros([(clave[1], indicador.tipo or elemento.tipo, elemento.causa, elemento.accion)])
        _renglon(hoja, fila_a + indice, causa)
        _renglon(hoja, fila_b + indice, accion)
    if cantidad == 1:
        _ocultar(hoja, FILA_DE_LOS_PI_DE_III + 1)
    firma = fila_b + por_cuadro + 2
    hoja.print_area = f"B1:J{firma + 1}"


def _renglon(hoja: Worksheet, fila: int, texto: str) -> None:
    """Un renglón combinado de B a J de un cuadro, con ajuste de texto, alineación arriba y el alto de AD-348."""
    celdas.escribir(hoja, f"B{fila}", texto)
    hoja[f"B{fila}"].alignment = ENVUELTO
    hoja.row_dimensions[fila].height = _alto(lineas_del_renglon(texto))


# Resumen por categorías

def _nombres(codigos: Sequence[str] | None) -> str:
    """Los nombres de las categorías, unidos por «; » y en el orden del catálogo, o «Sin clasificar» si no hay ninguna."""
    ordenados = [c.nombre for c in categorias.CATALOGO if c.codigo in (codigos or ())]
    return "; ".join(ordenados) if ordenados else SIN_CLASIFICAR


def _texto(hoja: Worksheet, fila: int, columna: int, valor: object, negrita: bool = False, relleno: PatternFill | None = None,
           borde: bool = False, envolver: bool = False) -> None:
    referencia = f"{get_column_letter(columna)}{fila}"
    celdas.escribir(hoja, referencia, valor)
    celda = hoja[referencia]
    celda.font = NEGRITA if negrita else NORMAL
    if relleno is not None:
        celda.fill = relleno
    if borde:
        celda.border = BORDE
    celda.alignment = ENVOLVER if envolver else Alignment(vertical="top")


def _tabla_de_conteo(hoja: Worksheet, fila: int, titulo: str, filas: dict[tuple[str, str], list[int]]) -> int:
    """Cabecera con el título y las columnas de categorías en la misma fila y cuatro filas de conteo. Devuelve la fila siguiente."""
    _texto(hoja, fila, 1, titulo, negrita=True, relleno=GRIS, borde=True)
    for k, nombre in enumerate(COLUMNAS_DE_CONTEO, start=2):
        _texto(hoja, fila, k, nombre, negrita=True, relleno=GRIS, borde=True, envolver=True)
    for numero, clave in enumerate(FILAS_DE_CONTEO, start=fila + 1):
        _texto(hoja, numero, 1, f"{TIPOS[clave[0]]} · {CAMPOS[clave[1]]}", borde=True)
        for k, valor in enumerate(filas[clave], start=2):
            _texto(hoja, numero, k, valor, borde=True)
    return fila + 1 + len(FILAS_DE_CONTEO)


def _hoja_resumen(hoja: Worksheet, conexion: psycopg.Connection, estado: EstadoDelCurso, analisis: AnalisisVigente) -> None:
    """Un bloque por PI del plan, con su conteo por categoría y los textos que declararon las secciones en su R-17 vigente y, en un
    curso de varias secciones, dos filas «Curso» con el análisis del curso, que no entran en el conteo (K5)."""
    declarado = analisis_curso.declarado_por_seccion(conexion, estado)
    del_curso = ({(i.so, i.pi): i for i in analisis.indicadores} if analisis.origen == analisis_curso.ORIGEN_CURSO else {})
    fila = 1
    for elemento in estado.cifras.plan:
        entradas = declarado.get((elemento["so"], elemento["pi"]), [])
        conteo = {clave: [0] * len(COLUMNAS_DE_CONTEO) for clave in FILAS_DE_CONTEO}
        textos = []
        for entrada in entradas:
            for campo in ("causa", "accion"):
                codigos = entrada[f"categorias_{campo}"] or []
                textos.append({"seccion": entrada["numero"], "tipo": entrada["tipo"], "campo": campo,
                               "categorias": _nombres(codigos), "texto": entrada[campo]})
                cuenta = conteo[(entrada["tipo"], campo)]
                for k, categoria in enumerate(categorias.CATALOGO):
                    cuenta[k] += categoria.codigo in codigos
                cuenta[len(categorias.CATALOGO)] += not any(c in codigos for c in categorias.CODIGOS)
                cuenta[-1] += 1
        textos.sort(key=lambda t: (t["tipo"] != analisis_curso.OPORTUNIDAD_MEJORA, t["campo"] != "causa",
                                   _numero_de_seccion(t["seccion"])))
        # Las filas «Curso» van después de las de las secciones, la causa y luego la acción, y no suman al conteo.
        if (indicador := del_curso.get((elemento["so"], elemento["pi"]))) is not None:
            for campo in ("causa", "accion"):
                textos.append({"seccion": CURSO, "tipo": indicador.tipo, "campo": campo,
                               "categorias": _nombres(getattr(indicador, f"categorias_{campo}")), "texto": getattr(indicador, campo)})
        fila = _tabla_de_conteo(hoja, fila, f"Conteo por categoría del PI {elemento['pi']}", conteo)
        _texto(hoja, fila, 1, NOTA_CONTEO)
        fila += 2
        if not textos:
            _texto(hoja, fila, 1, SIN_TEXTOS)
            fila += 2
            continue
        for k, nombre in ((1, "Sección"), (2, "Tipo"), (3, "Campo"), (4, "Categorías"), (6, "Texto")):
            _texto(hoja, fila, k, nombre, negrita=True, relleno=GRIS, borde=True)
        hoja.merge_cells(start_row=fila, start_column=4, end_row=fila, end_column=5)
        hoja.merge_cells(start_row=fila, start_column=6, end_row=fila, end_column=8)
        fila += 1
        for t in textos:
            # Un texto de un R-17 ya declarado puede pasar de los 409 puntos de una fila a este ancho, y no se rechaza. Sigue en filas
            # seguidas, partido en sus saltos de línea, y las de continuación repiten la sección, el tipo, el campo y las categorías.
            for parte in _partes_del_texto(t["texto"], ANCHO_DE_LOS_TEXTOS):
                for k, valor in {1: t["seccion"], 2: TIPOS[t["tipo"]], 3: CAMPO_UNO[t["campo"]], 4: t["categorias"], 6: parte}.items():
                    _texto(hoja, fila, k, valor, borde=True, envolver=True)
                hoja.merge_cells(start_row=fila, start_column=4, end_row=fila, end_column=5)
                hoja.merge_cells(start_row=fila, start_column=6, end_row=fila, end_column=8)
                lineas = max(r17.lineas_del_recuadro(parte, ANCHO_DE_LOS_TEXTOS),
                             r17.lineas_del_recuadro(t["categorias"], ANCHO_DE_LAS_CATEGORIAS), 2)
                hoja.row_dimensions[fila].height = _alto(lineas)
                fila += 1
        fila += 1
    for columna, ancho in zip("ABCDEFGH", (40, 20, 14, 16, 16, 16, 16, 26), strict=True):
        hoja.column_dimensions[columna].width = ancho
    hoja.page_setup.orientation = "landscape"
    hoja.page_setup.fitToWidth = 1
    hoja.page_setup.fitToHeight = 0
    hoja.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


# Constancia

def _hoja_constancia(hoja: Worksheet, estado: EstadoDelCurso, analisis: AnalisisVigente,
                     secciones: Sequence[analisis_curso.SeccionDelCurso], cargas: dict[int, dict[str, Any]], asignatura: str,
                     provisional: bool, ahora: datetime) -> None:
    del ahora
    de_curso = analisis.origen == analisis_curso.ORIGEN_CURSO
    declaracion = (f"Declaración {analisis.declaracion_id} del R-18" if de_curso
                   else f"Declaración {analisis.declaracion_id} del R-17 de la sección {estado.secciones[0].numero}")
    datos: list[tuple[str, object]] = [
        ("Documento", DOCUMENTO), ("Periodo", estado.periodo), ("Asignatura", f"{estado.asignatura} {asignatura}"),
        ("Origen", ORIGEN), ("Versión de la API", abet_carga.__version__), ("Análisis del curso", declaracion)]
    if de_curso:
        datos.append(("Declarado por", DECLARADO_POR))
    datos.append(("Declarado el (hora de Lima)", analisis.declarada_en.astimezone(HORA_DE_LIMA).strftime("%Y-%m-%d %H:%M")))
    datos.append(("Carácter del R-18", "PROVISIONAL" if provisional else "OFICIAL"))
    niveles = [(e["pi"], estado.cifras.del_curso[(e["so"], e["pi"])]["nivel_esperado"]) for e in estado.cifras.plan
               if (e["so"], e["pi"]) in estado.cifras.del_curso]
    distintos = [(pi, nivel) for pi, nivel in niveles if nivel is not None and nivel != 3]
    datos += [(f"Nivel esperado del PI {pi}", str(nivel)) for pi, nivel in distintos]
    fila = 1
    for rotulo, valor in datos:
        celdas.escribir(hoja, f"A{fila}", rotulo)
        celdas.escribir(hoja, f"B{fila}", valor)
        fila += 1
    if distintos:
        celdas.escribir(hoja, f"A{fila}", NOTA_DEL_NIVEL)
        fila += 1
    fila += 1
    _encabezado(hoja, fila, ENCABEZADOS_DE_LA_CONSTANCIA)
    for seccion in secciones:
        fila += 1
        carga = cargas.get(seccion.carga_id) if seccion.carga_id is not None else None
        assert carga is not None
        for columna, valor in zip("ABCDE", (seccion.numero, seccion.carga_id, carga["carrera"],
                                            f"{carga['conjunto']} ({carga['conjunto_estado']})", seccion.declaracion_r17),
                                  strict=True):
            celdas.escribir(hoja, f"{columna}{fila}", valor)
            hoja[f"{columna}{fila}"].alignment = Alignment(horizontal="left", vertical="top")
    fila += 2
    celdas.escribir(hoja, f"A{fila}", FRASE_FINAL)
    for columna, ancho in zip("ABCDE", (34, 60, 12, 30, 22), strict=True):
        hoja.column_dimensions[columna].width = ancho
    # Una página A4 de ancho y tantas de alto como haga falta, para que rótulos y valores no se separen (como _hoja_constancia() del R-17).
    hoja.page_setup.paperSize = hoja.PAPERSIZE_A4
    hoja.page_setup.fitToWidth = 1
    hoja.page_setup.fitToHeight = 0
    hoja.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


def _encabezado(hoja: Worksheet, fila: int, nombres: Sequence[str]) -> None:
    for columna, nombre in enumerate(nombres, start=1):
        celdas.escribir(hoja, f"{get_column_letter(columna)}{fila}", nombre)
        hoja.cell(row=fila, column=columna).font = NEGRITA
        hoja.cell(row=fila, column=columna).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)


# Libro entero

def _logotipo(hoja: Worksheet) -> None:
    """El logotipo del R-17 con el ancla del adjunto, de B1 a C5, y solo en I_y_II (r18_plantilla.feature)."""
    imagen = Image(str(LOGOTIPO))
    imagen.anchor = TwoCellAnchor(editAs="oneCell", _from=AnchorMarker(col=1, colOff=137583, row=0, rowOff=52916),
                                  to=AnchorMarker(col=2, colOff=338667, row=4, rowOff=31724))
    hoja.add_image(imagen)


def _propiedades(libro: openpyxl.Workbook, estado: EstadoDelCurso, provisional: bool, ahora: datetime) -> None:
    titulo = f"R-18 {estado.asignatura} {estado.periodo}"
    libro.properties.title = f"{titulo} PROVISIONAL" if provisional else titulo
    libro.properties.creator = AUTOR
    libro.properties.lastModifiedBy = AUTOR
    # openpyxl guarda las fechas de las propiedades en hora universal y sin huso.
    libro.properties.created = ahora.astimezone(timezone.utc).replace(tzinfo=None)
