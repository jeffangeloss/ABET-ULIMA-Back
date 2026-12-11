"""Pruebas de la plantilla del R-18 oficial y de la forma de identificación (T340 y T344, US-269 y US-273).

La plantilla es plantillas/R018_oficial.xlsx, las hojas I_y_II y III_y_IV del adjunto de la Coordinación vaciadas, y su
logotipo es el mismo plantillas/R017_logotipo.png, que abet_carga/r18.py vuelve a insertar. La forma «Código:
SIG-01-3-FI-R-18» vive en plantillas/R018_forma.xml, y abet_carga/forma_r18.py la reinyecta. Como tests/test_plantilla_r17.py,
cada revisión devuelve la lista de problemas que encuentra, con la hoja y la celda y sin copiar el contenido hallado, y corre
dos veces, sobre la plantilla versionada (lo que debe pasar) y sobre una copia alterada en tmp_path (lo que no debe pasar).
Los esperados están escritos a mano desde r18_plantilla.feature y plantillas/README.md.

La copia que nombra la variable ABET_COPIA_DE_PLANTILLA_R18 la revisa test_la_copia_indicada_no_trae_datos_en_las_celdas, que
se omite sin la variable. Así r18_plantilla.feature corre esta misma prueba sobre una copia alterada.
"""

from __future__ import annotations

import hashlib
import io
import os
import re
import zipfile
from collections import Counter
from collections.abc import Callable
from pathlib import Path

import openpyxl
import pytest
from defusedxml.ElementTree import fromstring
from openpyxl.comments import Comment
from openpyxl.drawing.image import Image as Imagen
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, TwoCellAnchor
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.worksheet import Worksheet

from abet_carga import forma_r18

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLA = RAIZ / "plantillas" / "R018_oficial.xlsx"
FRAGMENTO = RAIZ / "plantillas" / "R018_forma.xml"
LOGOTIPO = RAIZ / "plantillas" / "R017_logotipo.png"
HOJAS = ["I_y_II", "III_y_IV"]
AUTOR = "ABET_SIS_MED"
FECHA_FIJA = "2026-12-10T00:00:00Z"
FECHA_DEL_ZIP = (1980, 1, 1, 0, 0, 0)
VARIABLE_DE_LA_COPIA = "ABET_COPIA_DE_PLANTILLA_R18"
XDR = "{http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing}"
DRAWING_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

# Lista cerrada de cadenas de la plantilla, cada una en su celda, tal como las trae el adjunto (con el doble espacio de B1 de
# III_y_IV y con «Período» con tilde).
ROTULOS: dict[str, dict[str, str]] = {
    "I_y_II": {
        "B6": "Facultad de Ingeniería",
        "B9": "REPORTE DE MEDICIÓN DE LOS INDICADORES DE DESEMPEÑO (PI) DE LA ASIGNATURA",
        "B11": "Código:",
        "B12": "Asignatura:",
        "B13": "Coordinador:",
        "B14": "Fecha:",
        "G14": "Período:",
        "B16": "I. CONTENIDOS DE EVALUACIÓN Y HERRAMIENTAS DE MEDICIÓN (ASSESSMENT)",
        "B18": "Indicadores de desempeño",
        "E18": "Instrumento de medición",
        "G18": "Justificación/ Descripción",
        "B22": "II. RESUMEN DE LA MEDICIÓN DEL LOGRO DE LOS INDICADORES DE DESEMPEÑO (PI) POR SECCIÓN",
        "B24": "PI medido →",
        "B25": "SECCIÓN",
        "F25": "Número de alumnos que obtuvieron 1 y 2",
        "G25": "Número de alumnos que obtuvieron 3 y 4",
        "H25": "Cantidad de alumnos en la sección",
        "I25": "Porcentaje de cumplimiento del PI por sección",
        "B70": "Porcentaje de cumplimiento del indicador de desempeño (PI)",
        "B73": "PI medido →",
        "B74": "SECCIÓN",
        "F74": "Número de alumnos que obtuvieron 1 y 2",
        "G74": "Número de alumnos que obtuvieron 3 y 4",
        "H74": "Cantidad de alumnos en la sección",
        "I74": "Porcentaje de cumplimiento del PI por sección",
        "B119": "Porcentaje de cumplimiento del indicador de desempeño (PI)",
    },
    "III_y_IV": {
        "B1": "III.  NIVEL DE LOGRO ALCANZADO POR INDICADOR DE DESEMPEÑO (PI) E IDENTIFICACIÓN DE OPORTUNIDADES DE MEJORA:",
        "B4": "Indicador de Desempeño (PI)",
        "D4": "Instrumento de medición",
        "E4": "Descripción del instrumento de medición",
        "F4": "Porcentaje de alumnos que cumplen con el PI",
        "G4": "Meta",
        "H4": "Plan de acción",
        "B10": "Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; de superarse, llene solo el segundo (B).",
        "B12": "A. Identifique las causas principales que pudieron influir en no alcanzar el indicador "
               "(por ejemplo: planificación, participación, recursos, tiempos, entre otros).",
        "B15": "B. Proponga acciones concretas que permitan superar las causas identificadas y/o mejorar "
               "el resultado del indicador",
        "F19": "Firma del Coordinador de Asignatura",
    },
}

# Celdas que llena el generador y quedan vacías (r18_plantilla.feature, tercer escenario).
FILAS_DE_SECCION = (*range(26, 70), *range(75, 119))
DATOS: dict[str, list[str]] = {
    "I_y_II": ["E3", "F4", "G6", "B7", "D11", "D12", "D13", "D14", "H14",
               "B19", "C19", "E19", "G19", "B20", "C20", "E20", "G20", "F24", "F70", "F73", "F119"]
              + [f"{letra}{fila}" for fila in FILAS_DE_SECCION for letra in "BFGHI"],
    "III_y_IV": [f"{letra}{fila}" for fila in (7, 8) for letra in "BCDEFGH"] + ["B13", "B16"],
}

# Estructura del adjunto que la plantilla conserva.
COMBINADAS_FIJAS = {
    "B6:D6", "B7:D7", "B9:I9", "B11:C11", "D11:I11", "B12:C12", "D12:I12", "B13:C13", "D13:I13", "B14:C14",
    "B16:I16", "B18:D18", "E18:F18", "G18:I18", "C19:D19", "E19:F19", "G19:I19", "C20:D20", "E20:F20", "G20:I20",
    "B22:I22", "B24:E24", "F24:I24", "B25:E25", "B70:E70", "F70:I70", "B73:E73", "F73:I73", "B74:E74", "B119:E119",
    "F119:I119",
}
COMBINADAS = {
    "I_y_II": COMBINADAS_FIJAS | {f"B{fila}:E{fila}" for fila in FILAS_DE_SECCION},
    "III_y_IV": {"B1:I2", "B4:C6", "D4:D6", "E4:E6", "F4:F6", "G4:G6", "H4:I6", "H7:I7", "H8:I8", "B10:G10",
                 "B13:J13", "B15:H15", "B16:J16", "F19:I19"},
}
ANCHOS = {
    "I_y_II": {"A": 1.2188, "B": 7.7773, "C": 15.7773, "D": 15.7773, "E": 15.2188, "F": 11.7773,
               "G": 11.7773, "H": 8.7773, "I": 12.2188, "J": 1.4414, "K": 31.4414},
    "III_y_IV": {"A": 1.2188, "B": 8.0, "C": 26.2188, "D": 14.2188, "E": 25.8867, "F": 8.7773, "G": 13.0,
                 "H": 8.2188, "I": 40.7773, "J": 2.4414},
}
ALTOS = {
    "I_y_II": {1: 21.0, 2: 7.5, 5: 8.25, 18: 36.0, 19: 144.45, 20: 36.75, 25: 55.5, 74: 30.6},
    "III_y_IV": {1: 15.0, 7: 207.0, 8: 41.25, 13: 50.25, 16: 53.25},
}
FORMATOS = {
    "I_y_II": {"D14": "dd/mm/yyyy", "I26": "0.0%", "I69": "0.0%", "I75": "0.0%", "I118": "0.0%",
               "F70": "0.00%", "F119": "0.00%"},
    "III_y_IV": {"F7": "0.0%", "F8": "0.0%", "G7": "0%", "G8": "0%"},
}
VISTAS = {"I_y_II": (80, 90), "III_y_IV": (70, 86)}  # zoom y escala de impresión
# El adjunto cortaba el área de I_y_II en la fila 59 y dejaba fuera el total del primer bloque y todo el segundo.
AREAS = {"I_y_II": "'I_y_II'!$A$1:$J$119", "III_y_IV": "'III_y_IV'!$B$1:$J$20"}
AREAS_DE_IMPRESION = set(AREAS.values())

PARTES_NECESARIAS = {"xl/workbook.xml", "xl/styles.xml", "docProps/core.xml", "docProps/app.xml"}
# Partes que la plantilla no puede traer, por subcadena del nombre en minúsculas. El logotipo no va en la plantilla, porque
# r18.py lo inserta desde plantillas/R017_logotipo.png, y la forma tampoco, porque reinyectar_forma() la agrega al dibujo.
PARTES_PROHIBIDAS = ("comment", "person", "externallink", "customxml", "docprops/custom.xml", "printersettings",
                     "vbaproject", "drawings/", "media/", "calcchain", "embeddings/", "activex/", "ctrlprops/", "tables/")
# Lista cerrada de partes del zip: 10 partes, sin cadenas compartidas porque openpyxl escribe las cadenas en línea.
PARTES_PERMITIDAS = frozenset({
    "[Content_Types].xml", "_rels/.rels", "docProps/app.xml", "docProps/core.xml", "xl/workbook.xml",
    "xl/_rels/workbook.xml.rels", "xl/styles.xml", "xl/theme/theme1.xml", "xl/worksheets/sheet1.xml",
    "xl/worksheets/sheet2.xml",
})
ATRIBUTOS_DE_TEXTO = frozenset({
    "name", "displayName", "descr", "title", "tooltip", "display", "prompt", "promptTitle", "error",
    "errorTitle", "comment", "userName", "userId", "author", "codeName", "totalsRowLabel",
})
# Textos que el libro admite fuera de los rótulos, en la lista cerrada de todas sus partes. Son las propiedades fijas, el
# nombre y la versión de openpyxl, los nombres de las dos hojas, el nombre y las dos áreas de impresión, los nombres de dos
# estilos de celda y los del tema de Office.
TEXTOS_DE_ESTRUCTURA = frozenset({
    AUTOR, FECHA_FIJA, "Microsoft Excel Compatible / Openpyxl 3.1.5", "3.1", *HOJAS, "_xlnm.Print_Area",
    *AREAS_DE_IMPRESION, "Normal", "Porcentaje", "Tema de Office", "Office", "Office Theme",
})
OCHO_DIGITOS = re.compile(r"(?<!\d)\d{8}(?!\d)")
CORREO = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")

# La forma de identificación (r18_plantilla.feature, US-273). Tres renglones y el ancla de F2 a J6, con la fecha y la versión
# 3 del formato en el sistema nuevo (J-185 del 2026-12-11).
RENGLONES_DE_LA_FORMA = ["Código: SIG-01-3-FI-R-18", "Fecha: 11/12/2026", "Versión: N° 3"]
FRAGMENTO_R17 = RAIZ / "plantillas" / "R017_forma.xml"
RENGLONES_DE_LA_FORMA_R17 = ["Código: SIG-01-3-FI-R-17", "Fecha: 11/12/2026", "Versión: N° 3"]
# R-17 (r17_recuadro_sig.feature, US-301). La forma va de H1 a I4 de «Cursos de Carrera», de cero: H es la columna 7.
ANCLA_DE_LA_FORMA_R17 = ((7, 0), (8, 3))
# Cálculo de los EMU del ancla, en píxeles de 9525 EMU, con el ancho en px igual al ancho en caracteres por 7 y filas de 15 pt,
# que miden 20 px. Con los anchos de tests/test_plantilla_r17.py, de A a I miden 71, 134, 134, 234, 240, 178, 176, 176 y 188 px.
# A a G suman 1167 px y el colOff de inicio, 1247775 EMU, son 131 px, así que la forma empieza en x = 1298 px. A a H suman
# 1343 px y el colOff final, 1809750 EMU, son 190 px, así que termina en 1533 px y mide 235 px de ancho. En vertical empieza en
# el rowOff de 95250 EMU, 10 px, y termina en 3 filas más 152400 EMU, 60 + 16 = 76 px, así que mide 66 px de alto.
PX = 9525
EMU_DEL_R17 = {"off": (1298 * PX, 10 * PX), "ext": (235 * PX, 66 * PX)}
ANCLA_DE_LA_FORMA = ((5, 1), (9, 5))  # (columna, fila) de inicio y de fin, de cero: F2 hasta J6


# Lectura de la plantilla

def partes_del_zip(ruta: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(ruta) as libro:
        return {nombre: libro.read(nombre) for nombre in libro.namelist()}


def nombre_local(etiqueta: str) -> str:
    return etiqueta.rsplit("}", 1)[-1]


def ancho(hoja: Worksheet, letra: str) -> float | None:
    """Ancho de una columna, también cuando openpyxl la agrupa con sus vecinas (min y max)."""
    indice = openpyxl.utils.column_index_from_string(letra)
    for dimension in hoja.column_dimensions.values():
        if dimension.min and dimension.max and dimension.min <= indice <= dimension.max:
            return dimension.width
    return None


def textos_de_un_xml(datos: bytes) -> list[str]:
    """Textos de los nodos y de los atributos de texto libre de un XML (Extensible Markup Language)."""
    textos: list[str] = []
    for elemento in fromstring(datos).iter():
        textos += [t for t in (elemento.text, elemento.tail) if t and t.strip()]
        textos += [v for k, v in elemento.attrib.items() if nombre_local(k) in ATRIBUTOS_DE_TEXTO]
    return textos


# Revisiones. Cada una devuelve la lista de problemas, vacía si la plantilla cumple.

def problemas_de_las_hojas(ruta: Path) -> list[str]:
    libro = openpyxl.load_workbook(ruta)
    problemas = [] if libro.sheetnames == HOJAS else [f"las hojas son {libro.sheetnames}"]
    for hoja in libro.worksheets:
        if hoja.sheet_state != "visible":
            problemas.append(f"{hoja.title} está {hoja.sheet_state}")
        if hoja.tables:
            problemas.append(f"{hoja.title} trae tablas")
        if hoja.data_validations.dataValidation:
            problemas.append(f"{hoja.title} trae validaciones de datos")
        if hoja.conditional_formatting:
            problemas.append(f"{hoja.title} trae formatos condicionales")
    return problemas


def problemas_de_las_celdas(ruta: Path) -> list[str]:
    """Celdas de dato con valor o con fórmula, y cadenas fuera de la lista cerrada de rótulos."""
    problemas: list[str] = []
    libro = openpyxl.load_workbook(ruta)
    for hoja in libro.worksheets:
        for fila in hoja.iter_rows():
            for celda in fila:
                if celda.data_type == "f":
                    problemas.append(f"{hoja.title}!{celda.coordinate} trae una fórmula")
                elif celda.value is not None and ROTULOS.get(hoja.title, {}).get(celda.coordinate) != celda.value:
                    problemas.append(f"{hoja.title}!{celda.coordinate} trae un valor fuera de la lista de rótulos")
    return problemas


def problemas_de_los_rotulos(ruta: Path) -> list[str]:
    libro = openpyxl.load_workbook(ruta)
    return [f"{hoja}!{ref} no trae su rótulo" for hoja, rotulos in ROTULOS.items() for ref, rotulo in rotulos.items()
            if hoja in libro.sheetnames and libro[hoja][ref].value != rotulo]


def problemas_de_formulas_y_ref(ruta: Path) -> list[str]:
    return [f"{nombre} trae #REF!" for nombre, datos in partes_del_zip(ruta).items() if b"#REF!" in datos]


def problemas_de_estructura(ruta: Path) -> list[str]:
    libro = openpyxl.load_workbook(ruta)
    problemas: list[str] = []
    for nombre in HOJAS:
        if nombre not in libro.sheetnames:
            problemas.append(f"falta la hoja {nombre}")
            continue
        hoja = libro[nombre]
        combinadas = {str(rango) for rango in hoja.merged_cells.ranges}
        if combinadas != COMBINADAS[nombre]:
            problemas.append(f"{nombre}: celdas combinadas que difieren del adjunto ({len(combinadas ^ COMBINADAS[nombre])})")
        problemas += [f"{nombre}: ancho de la columna {letra}" for letra, valor in ANCHOS[nombre].items()
                      if abs(ancho(hoja, letra) - valor) > 1e-4]
        problemas += [f"{nombre}: alto de la fila {fila}" for fila, valor in ALTOS[nombre].items()
                      if hoja.row_dimensions[fila].height != valor]
        problemas += [f"{nombre}: formato numérico de {ref}" for ref, formato in FORMATOS[nombre].items()
                      if hoja[ref].number_format != formato]
        zoom, escala = VISTAS[nombre]
        if hoja.sheet_view.showGridLines is not False or hoja.sheet_view.zoomScale != zoom:
            problemas.append(f"{nombre}: vista de la hoja")
        if hoja.print_area != AREAS[nombre]:
            problemas.append(f"{nombre}: área de impresión")
        if (hoja.page_setup.paperSize not in (9, "9") or hoja.page_setup.orientation != "portrait"
                or hoja.page_setup.scale != escala or not hoja.sheet_properties.pageSetUpPr.fitToPage):
            problemas.append(f"{nombre}: página A4 vertical ajustada")
    return problemas


def problemas_de_nombres_definidos(ruta: Path) -> list[str]:
    """Los únicos nombres definidos son las dos áreas de impresión, y ninguno apunta a un libro ajeno."""
    nombres = [n for n in fromstring(partes_del_zip(ruta)["xl/workbook.xml"]).iter() if nombre_local(n.tag) == "definedName"]
    problemas = [f"nombre definido {n.attrib.get('name', '')[:30]} que no es un área de impresión" for n in nombres
                 if n.attrib.get("name") != "_xlnm.Print_Area"]
    textos = {(n.text or "") for n in nombres}
    if textos != AREAS_DE_IMPRESION:
        problemas.append("las áreas de impresión no son las dos del README")
    return problemas


def partes_prohibidas(ruta: Path) -> list[str]:
    partes = partes_del_zip(ruta)
    problemas = [f"parte prohibida {nombre}" for nombre in partes
                 if any(marca in nombre.lower() for marca in PARTES_PROHIBIDAS)]
    problemas += [f"{nombre} trae un vínculo externo" for nombre, datos in partes.items()
                  if nombre.endswith(".rels") and b'TargetMode="External"' in datos]
    problemas += [f"{nombre} trae absPath o revisionPtr" for nombre, datos in partes.items()
                  if nombre == "xl/workbook.xml" and (b"absPath" in datos or b"revisionPtr" in datos)]
    problemas += [f"falta la parte {nombre}" for nombre in sorted(PARTES_NECESARIAS - set(partes))]
    return problemas


def partes_fuera_de_la_lista(ruta: Path) -> list[str]:
    nombres = set(partes_del_zip(ruta))
    return ([f"parte fuera de la lista cerrada {nombre}" for nombre in sorted(nombres - PARTES_PERMITIDAS)]
            + [f"falta la parte {nombre}" for nombre in sorted(PARTES_PERMITIDAS - nombres)])


def textos_fuera_de_la_lista(ruta: Path) -> list[str]:
    """Partes con textos que no son rótulos ni textos de estructura, con cuántos trae cada una."""
    permitidos = {texto.strip() for texto in (*(t for hoja in ROTULOS.values() for t in hoja.values()),
                                              *TEXTOS_DE_ESTRUCTURA)}
    fuera = Counter(nombre for nombre, datos in partes_del_zip(ruta).items() if nombre.endswith((".xml", ".rels"))
                    for texto in textos_de_un_xml(datos) if texto.strip() not in permitidos)
    return [f"{nombre} trae textos fuera de la lista cerrada ({cantidad})" for nombre, cantidad in sorted(fuera.items())]


def propiedades_con_personas(ruta: Path) -> list[str]:
    partes = partes_del_zip(ruta)
    nucleo = {nombre_local(e.tag): (e.text or "").strip() for e in fromstring(partes["docProps/core.xml"])}
    esperado = {"creator": AUTOR, "lastModifiedBy": AUTOR, "created": FECHA_FIJA, "modified": FECHA_FIJA}
    problemas = [f"core.xml {clave}" for clave in sorted(set(nucleo) | set(esperado))
                 if nucleo.get(clave, "") != esperado.get(clave, "")]
    extendidas = {nombre_local(e.tag) for e in fromstring(partes["docProps/app.xml"]).iter() if (e.text or "").strip()}
    problemas += [f"app.xml {clave}" for clave in sorted(extendidas - {"Application", "AppVersion"})]
    with zipfile.ZipFile(ruta) as libro:
        if any(info.date_time != FECHA_DEL_ZIP for info in libro.infolist()):
            problemas.append("partes del zip con fecha distinta de la fija")
    return problemas


def codigos_reales_en_xml(datos: bytes) -> int:
    """Números de exactamente 8 dígitos que no empiezan con 99, en los nodos y en los atributos de texto libre."""
    return sum(1 for texto in textos_de_un_xml(datos) for numero in OCHO_DIGITOS.findall(texto)
               if not numero.startswith("99"))


def codigos_y_correos(ruta: Path) -> list[str]:
    problemas = []
    for nombre, datos in partes_del_zip(ruta).items():
        if CORREO.search(datos.decode("utf-8", errors="ignore")):
            problemas.append(f"{nombre} trae un correo")
        if nombre.endswith((".xml", ".rels", ".vml")) and codigos_reales_en_xml(datos):
            problemas.append(f"{nombre} trae números de 8 dígitos que no empiezan con 99")
    return problemas


# Copias alteradas para lo que no debe pasar

def copia_con_cambio(tmp_path: Path, cambio: Callable[[openpyxl.Workbook], None]) -> Path:
    libro = openpyxl.load_workbook(PLANTILLA)
    cambio(libro)
    destino = tmp_path / "copia.xlsx"
    libro.save(destino)
    return destino


def copia_con_parte(tmp_path: Path, parte: str, contenido: bytes | None) -> Path:
    """Copia byte a byte de la plantilla con una parte reemplazada, agregada o, con None, quitada."""
    destino = tmp_path / "copia_parte.xlsx"
    with zipfile.ZipFile(PLANTILLA) as origen, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as copia:
        for nombre in origen.namelist():
            if nombre != parte:
                copia.writestr(origen.getinfo(nombre), origen.read(nombre))
        if contenido is not None:
            copia.writestr(zipfile.ZipInfo(parte, FECHA_DEL_ZIP), contenido)
    return destino


def parte_de_la_plantilla(parte: str) -> bytes:
    return partes_del_zip(PLANTILLA)[parte]


# La forma y su reinyección

def libro_con_logotipo(con_logotipo: bool = True) -> bytes:
    """Libro de la plantilla guardado por openpyxl, con el logotipo anclado como en el adjunto, de B1 a C5."""
    libro = openpyxl.load_workbook(PLANTILLA)
    if con_logotipo:
        logotipo = Imagen(str(LOGOTIPO))
        logotipo.anchor = TwoCellAnchor(editAs="oneCell", _from=AnchorMarker(col=1, colOff=137583, row=0, rowOff=52916),
                                        to=AnchorMarker(col=2, colOff=338667, row=4, rowOff=31724))
        libro["I_y_II"].add_image(logotipo)
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


def renglones_de_las_formas(dibujo: bytes) -> list[list[str]]:
    """Textos de cada xdr:sp de un dibujo, un renglón por párrafo con texto."""
    formas = []
    for forma in fromstring(dibujo).iter(f"{XDR}sp"):
        formas.append([t.text or "" for t in forma.iter(f"{DRAWING_A}t")])
    return formas


def ancla_de_la_forma(dibujo: bytes) -> tuple[tuple[int, int], tuple[int, int]]:
    for ancla in fromstring(dibujo).iter(f"{XDR}twoCellAnchor"):
        if ancla.find(f"{XDR}sp") is not None:
            punto = [(int(ancla.find(f"{XDR}{lado}/{XDR}col").text or -1), int(ancla.find(f"{XDR}{lado}/{XDR}row").text or -1))
                     for lado in ("from", "to")]
            return punto[0], punto[1]
    raise AssertionError("el dibujo no trae ninguna forma")


# Pruebas de la plantilla

def test_us_269_la_plantilla_trae_solo_las_dos_hojas_oficiales_visibles_sin_tablas_ni_validaciones() -> None:
    assert PLANTILLA.is_file(), "falta plantillas/R018_oficial.xlsx"
    assert openpyxl.load_workbook(PLANTILLA).sheetnames == HOJAS
    solo_lectura = openpyxl.load_workbook(PLANTILLA, read_only=True, data_only=True)
    assert solo_lectura.sheetnames == HOJAS
    solo_lectura.close()
    assert problemas_de_las_hojas(PLANTILLA) == []


def test_us_269_una_hoja_ajena_oculta_o_con_tabla_se_detecta(tmp_path: Path) -> None:
    def alterar(libro: openpyxl.Workbook) -> None:
        libro.create_sheet("Indicadores por curso").sheet_state = "hidden"
        validacion = DataValidation(type="list", formula1='"1,2"')
        validacion.add("B7")
        libro["III_y_IV"].add_data_validation(validacion)

    problemas = problemas_de_las_hojas(copia_con_cambio(tmp_path, alterar))
    assert problemas == ["las hojas son ['I_y_II', 'III_y_IV', 'Indicadores por curso']",
                         "III_y_IV trae validaciones de datos", "Indicadores por curso está hidden"]
    assert problemas_de_las_hojas(copia_con_cambio(tmp_path, lambda libro: libro.move_sheet("III_y_IV", -1))) == [
        "las hojas son ['III_y_IV', 'I_y_II']"]


def test_us_269_ningun_nombre_definido_salvo_las_dos_areas_de_impresion() -> None:
    assert problemas_de_nombres_definidos(PLANTILLA) == []
    libro = openpyxl.load_workbook(PLANTILLA)
    assert not list(libro.defined_names)
    assert [h.print_area for h in libro.worksheets] == [AREAS["I_y_II"], AREAS["III_y_IV"]]


def test_us_269_un_nombre_definido_hacia_un_libro_ajeno_o_un_area_distinta_se_detectan(tmp_path: Path) -> None:
    nombre = parte_de_la_plantilla("xl/workbook.xml").replace(
        b"</definedNames>", b'<definedName name="Asignatura">[1]!Tabla[[#All],[Asignatura]]</definedName></definedNames>')
    assert problemas_de_nombres_definidos(copia_con_parte(tmp_path, "xl/workbook.xml", nombre)) == [
        "nombre definido Asignatura que no es un área de impresión",
        "las áreas de impresión no son las dos del README"]
    corta = parte_de_la_plantilla("xl/workbook.xml").replace(b"$A$1:$J$119", b"$A$1:$J$59")
    assert problemas_de_nombres_definidos(copia_con_parte(tmp_path, "xl/workbook.xml", corta)) == [
        "las áreas de impresión no son las dos del README"]


def test_us_269_cada_rotulo_esta_en_su_celda_y_la_estructura_se_conserva() -> None:
    assert problemas_de_los_rotulos(PLANTILLA) == []
    assert problemas_de_estructura(PLANTILLA) == []
    hoja = openpyxl.load_workbook(PLANTILLA)["I_y_II"]
    # La instrucción de B10 de III_y_IV, literal (D-112), y la firma de F19.
    libro = openpyxl.load_workbook(PLANTILLA)
    assert libro["III_y_IV"]["B10"].value == ("Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; "
                                              "de superarse, llene solo el segundo (B).")
    assert libro["III_y_IV"]["F19"].value == "Firma del Coordinador de Asignatura"
    assert hoja["B13"].value == "Coordinador:"


def test_us_269_un_rotulo_borrado_o_la_estructura_alterada_se_detectan(tmp_path: Path) -> None:
    def alterar(libro: openpyxl.Workbook) -> None:
        libro["I_y_II"]["B13"] = None
        libro["I_y_II"].unmerge_cells("B26:E26")
        libro["I_y_II"].column_dimensions["F"].width = 10
        libro["III_y_IV"].row_dimensions[7].height = 100
        libro["III_y_IV"]["F8"].number_format = "0%"
        libro["I_y_II"].print_area = "A1:J59"

    copia = copia_con_cambio(tmp_path, alterar)
    assert problemas_de_los_rotulos(copia) == ["I_y_II!B13 no trae su rótulo"]
    assert problemas_de_estructura(copia) == [
        "I_y_II: celdas combinadas que difieren del adjunto (1)", "I_y_II: ancho de la columna F",
        "I_y_II: ancho de la columna G", "I_y_II: área de impresión", "III_y_IV: alto de la fila 7", "III_y_IV: formato numérico de F8"]


def test_us_269_la_plantilla_no_trae_formatos_condicionales_porque_el_vaciado_quita_los_ocho_de_f7_f8() -> None:
    """AD-346. Los umbrales de 0,75, 0,8 y 0,87 del adjunto se pisaban y no seguían una meta distinta de 0,80."""
    libro = openpyxl.load_workbook(PLANTILLA)
    assert [(h.title, len(h.conditional_formatting)) for h in libro.worksheets] == [("I_y_II", 0), ("III_y_IV", 0)]
    # Tampoco quedan los estilos diferenciales (dxf) de esos formatos.
    assert all(b"conditionalFormatting" not in datos and b"<dxf" not in datos
               for nombre, datos in partes_del_zip(PLANTILLA).items() if nombre.startswith("xl/"))


def test_us_269_un_formato_condicional_en_f7_f8_se_detecta(tmp_path: Path) -> None:
    def alterar(libro: openpyxl.Workbook) -> None:
        libro["III_y_IV"].conditional_formatting.add("F7:F8", CellIsRule(operator="lessThan", formula=["0.8"]))

    copia = copia_con_cambio(tmp_path, alterar)
    assert problemas_de_las_hojas(copia) == ["III_y_IV trae formatos condicionales"]
    assert any(b"conditionalFormatting" in datos for datos in partes_del_zip(copia).values())


def test_us_269_las_celdas_de_dato_estan_vacias_y_combinadas_como_el_adjunto() -> None:
    libro = openpyxl.load_workbook(PLANTILLA)
    for hoja, referencias in DATOS.items():
        assert all(libro[hoja][ref].value is None for ref in referencias), hoja
    assert problemas_de_las_celdas(PLANTILLA) == []
    # Los espacios sueltos del adjunto en E3, F4 y G6 ya no están.
    assert [libro["I_y_II"][ref].value for ref in ("E3", "F4", "G6")] == [None, None, None]
    # B26:E26, F24:I24, F70:I70 y F119:I119 siguen combinadas, y la fila 20 conserva la rejilla de la 19.
    combinadas = {str(r) for r in libro["I_y_II"].merged_cells.ranges}
    assert {"B26:E26", "F24:I24", "F70:I70", "F119:I119", "C19:D19", "E19:F19", "G19:I19"} <= combinadas
    assert {"B13:J13", "B16:J16"} <= {str(r) for r in libro["III_y_IV"].merged_cells.ranges}


@pytest.mark.parametrize(("hoja", "celda", "valor"), [
    ("I_y_II", "D13", "Persona Inventada"),
    ("I_y_II", "B26", 901),
    ("I_y_II", "F70", "=SUM(G26:G69)"),
    ("III_y_IV", "B13", "Una causa inventada"),
    ("III_y_IV", "G7", 0.8),
])
def test_us_269_un_dato_o_una_formula_en_una_celda_del_mapa_se_detecta_y_se_nombra(
        tmp_path: Path, hoja: str, celda: str, valor: object) -> None:
    def llenar(libro: openpyxl.Workbook) -> None:
        libro[hoja][celda] = valor

    esperado = (f"{hoja}!{celda} trae una fórmula" if isinstance(valor, str) and valor.startswith("=")
                else f"{hoja}!{celda} trae un valor fuera de la lista de rótulos")
    assert problemas_de_las_celdas(copia_con_cambio(tmp_path, llenar)) == [esperado]


def test_us_269_la_copia_indicada_no_trae_datos_en_las_celdas() -> None:
    """La corre r18_plantilla.feature con una copia alterada y la variable ABET_COPIA_DE_PLANTILLA_R18. Sin ella se omite."""
    copia = os.environ.get(VARIABLE_DE_LA_COPIA)
    if not copia:
        pytest.skip(f"sin {VARIABLE_DE_LA_COPIA}")
    assert problemas_de_las_celdas(Path(copia)) == []


def test_us_269_la_plantilla_no_trae_formulas_ni_ref() -> None:
    assert problemas_de_formulas_y_ref(PLANTILLA) == []
    assert all(celda.data_type != "f" for hoja in openpyxl.load_workbook(PLANTILLA).worksheets
               for fila in hoja.iter_rows() for celda in fila)


def test_us_269_un_ref_se_detecta_en_las_partes_del_zip(tmp_path: Path) -> None:
    nombre = parte_de_la_plantilla("xl/workbook.xml").replace(
        b"</definedNames>", b'<definedName name="Lista_inventada">#REF!</definedName></definedNames>')
    assert problemas_de_formulas_y_ref(copia_con_parte(tmp_path, "xl/workbook.xml", nombre)) == ["xl/workbook.xml trae #REF!"]


def test_us_269_la_plantilla_no_trae_dibujos_ni_imagenes_porque_el_generador_los_inserta() -> None:
    assert not [n for n in partes_del_zip(PLANTILLA) if "drawing" in n or "media" in n]
    assert all(not hoja._images for hoja in openpyxl.load_workbook(PLANTILLA).worksheets)


def test_us_269_sin_comentarios_vinculos_externos_rastros_ni_partes_ajenas() -> None:
    assert partes_prohibidas(PLANTILLA) == []
    assert partes_fuera_de_la_lista(PLANTILLA) == []


def test_us_269_un_comentario_un_vinculo_externo_un_rastro_o_una_parte_ajena_se_detectan(tmp_path: Path) -> None:
    def comentar(libro: openpyxl.Workbook) -> None:
        libro["I_y_II"]["B6"].comment = Comment("Texto inventado", "Persona Inventada")

    assert [p for p in partes_prohibidas(copia_con_cambio(tmp_path, comentar)) if "comment" in p]
    vinculo = parte_de_la_plantilla("xl/_rels/workbook.xml.rels").replace(
        b"</Relationships>",
        b'<Relationship Id="rId99" Target="file:///C:/carpeta/libro.xlsx" TargetMode="External"'
        b' Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/externalLinkPath"/>'
        b"</Relationships>")
    assert partes_prohibidas(copia_con_parte(tmp_path, "xl/_rels/workbook.xml.rels", vinculo)) == [
        "xl/_rels/workbook.xml.rels trae un vínculo externo"]
    ruta = parte_de_la_plantilla("xl/workbook.xml").replace(b"<workbookPr />", b'<workbookPr absPath="C:/usuario/x"/>')
    assert partes_prohibidas(copia_con_parte(tmp_path, "xl/workbook.xml", ruta)) == ["xl/workbook.xml trae absPath o revisionPtr"]
    for parte in ("xl/externalLinks/externalLink1.xml", "xl/persons/person.xml", "xl/printerSettings/printerSettings1.bin",
                  "xl/calcChain.xml", "xl/drawings/vmlDrawing1.vml", "xl/media/image1.png"):
        assert partes_prohibidas(copia_con_parte(tmp_path, parte, b"<inventado/>")) == [f"parte prohibida {parte}"]
        assert partes_fuera_de_la_lista(copia_con_parte(tmp_path, parte, b"<inventado/>")) == [
            f"parte fuera de la lista cerrada {parte}"]
    assert partes_prohibidas(copia_con_parte(tmp_path, "docProps/app.xml", None)) == ["falta la parte docProps/app.xml"]
    for parte in ("xl/pivotCache/pivotCacheRecords1.xml", "xl/revisions/revisionHeaders.xml", "docMetadata/LabelInfo.xml"):
        assert partes_fuera_de_la_lista(copia_con_parte(tmp_path, parte, b"<inventado/>")) == [
            f"parte fuera de la lista cerrada {parte}"]


def test_us_269_propiedades_sin_personas_con_fechas_fijas_y_partes_con_la_fecha_del_zip() -> None:
    assert propiedades_con_personas(PLANTILLA) == []
    with zipfile.ZipFile(PLANTILLA) as libro:
        assert sorted(libro.namelist()) == sorted(PARTES_PERMITIDAS)
        assert {info.date_time for info in libro.infolist()} == {(1980, 1, 1, 0, 0, 0)}
    assert b"lastPrinted" not in parte_de_la_plantilla("docProps/core.xml")
    assert b"Company" not in parte_de_la_plantilla("docProps/app.xml")


def test_us_269_un_autor_una_empresa_o_una_fecha_en_las_propiedades_se_detectan(tmp_path: Path) -> None:
    nucleo = parte_de_la_plantilla("docProps/core.xml").replace(
        f"<dc:creator>{AUTOR}</dc:creator>".encode(), "<dc:creator>Persona Inventada</dc:creator>".encode())
    assert propiedades_con_personas(copia_con_parte(tmp_path, "docProps/core.xml", nucleo)) == ["core.xml creator"]
    impresion = parte_de_la_plantilla("docProps/core.xml").replace(
        b"</cp:coreProperties>", b"<cp:lastPrinted>2026-01-01T00:00:00Z</cp:lastPrinted></cp:coreProperties>")
    assert propiedades_con_personas(copia_con_parte(tmp_path, "docProps/core.xml", impresion)) == ["core.xml lastPrinted"]
    extendidas = parte_de_la_plantilla("docProps/app.xml").replace(
        b"</Properties>", b"<Company>Empresa Inventada</Company></Properties>")
    assert propiedades_con_personas(copia_con_parte(tmp_path, "docProps/app.xml", extendidas)) == ["app.xml Company"]
    fecha = parte_de_la_plantilla("docProps/core.xml").replace(FECHA_FIJA.encode(), b"2025-01-01T08:00:00Z", 1)
    assert propiedades_con_personas(copia_con_parte(tmp_path, "docProps/core.xml", fecha)) == ["core.xml created"]
    # openpyxl guarda con la hora actual en la fecha de modificación y en cada parte del zip.
    assert propiedades_con_personas(copia_con_cambio(tmp_path, lambda libro: None)) == [
        "core.xml modified", "partes del zip con fecha distinta de la fija"]


def test_us_269_cada_texto_de_cada_parte_esta_en_la_lista_cerrada() -> None:
    assert textos_fuera_de_la_lista(PLANTILLA) == []


def test_us_269_un_texto_fuera_de_la_lista_cerrada_en_cualquier_parte_se_detecta(tmp_path: Path) -> None:
    def alterar(libro: openpyxl.Workbook) -> None:
        libro["I_y_II"].oddHeader.center.text = "Persona Inventada"
        libro["III_y_IV"].title = "Hoja Inventada"

    # openpyxl pone al guardar la hora actual como fecha de modificación, que tampoco es la fecha fija.
    assert textos_fuera_de_la_lista(copia_con_cambio(tmp_path, alterar)) == [
        "docProps/core.xml trae textos fuera de la lista cerrada (1)",
        "xl/workbook.xml trae textos fuera de la lista cerrada (2)",
        "xl/worksheets/sheet1.xml trae textos fuera de la lista cerrada (1)",
    ]
    huerfana = (b'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="1" uniqueCount="1">'
                b"<si><t>Persona Inventada</t></si></sst>")
    assert textos_fuera_de_la_lista(copia_con_parte(tmp_path, "xl/sharedStrings.xml", huerfana)) == [
        "xl/sharedStrings.xml trae textos fuera de la lista cerrada (1)"]
    titulo = parte_de_la_plantilla("docProps/core.xml").replace(
        b"</cp:coreProperties>", b"<dc:title>Persona Inventada</dc:title></cp:coreProperties>")
    assert textos_fuera_de_la_lista(copia_con_parte(tmp_path, "docProps/core.xml", titulo)) == [
        "docProps/core.xml trae textos fuera de la lista cerrada (1)"]


def test_regla_2_la_plantilla_y_la_forma_no_traen_codigos_reales_ni_correos() -> None:
    assert codigos_y_correos(PLANTILLA) == []
    forma = FRAGMENTO.read_bytes()
    assert codigos_reales_en_xml(forma) == 0 and not CORREO.search(forma.decode("utf-8"))
    del_r17 = FRAGMENTO_R17.read_bytes()
    assert codigos_reales_en_xml(del_r17) == 0 and not CORREO.search(del_r17.decode("utf-8"))


def test_regla_2_un_codigo_real_o_un_correo_en_la_plantilla_se_detectan(tmp_path: Path) -> None:
    def con_datos(libro: openpyxl.Workbook) -> None:
        libro["I_y_II"]["D11"] = "10000004"
        libro["I_y_II"]["D12"] = "alguien@example.invalid"

    assert codigos_y_correos(copia_con_cambio(tmp_path, con_datos)) == [
        "xl/worksheets/sheet1.xml trae un correo",
        "xl/worksheets/sheet1.xml trae números de 8 dígitos que no empiezan con 99",
    ]
    nucleo = parte_de_la_plantilla("docProps/core.xml").replace(
        f"<dc:creator>{AUTOR}</dc:creator>".encode(), b"<dc:creator>10000004</dc:creator>")
    assert codigos_y_correos(copia_con_parte(tmp_path, "docProps/core.xml", nucleo)) == [
        "docProps/core.xml trae números de 8 dígitos que no empiezan con 99"]
    assert codigos_reales_en_xml(b"<a><t>99000001</t></a>") == 0 and codigos_reales_en_xml(b"<a><t>10000004</t></a>") == 1


def test_us_269_el_readme_anota_la_huella_de_la_plantilla_y_de_la_forma_y_no_cambia_sin_el_vaciado() -> None:
    texto = (RAIZ / "plantillas" / "README.md").read_text(encoding="utf-8")
    for archivo, rotulo in ((PLANTILLA, "`R018_oficial.xlsx`"), (FRAGMENTO, "`R018_forma.xml`"),
                            (FRAGMENTO_R17, "`R017_forma.xml`")):
        anotada = re.search(rf"huella SHA-256 de {re.escape(rotulo)} es `([0-9a-f]{{64}})`", texto)
        assert anotada, rotulo
        assert hashlib.sha256(archivo.read_bytes()).hexdigest() == anotada.group(1), f"{archivo.name} cambió sin su huella"
    assert "huella SHA-256 de la copia del adjunto es `" in texto and FECHA_FIJA in texto


# Pruebas de la forma de identificación

def test_us_273_el_fragmento_trae_una_sola_forma_con_sus_tres_renglones_de_la_version_3() -> None:
    dibujo = FRAGMENTO.read_bytes()
    assert [t for forma in renglones_de_las_formas(dibujo) for t in forma] == RENGLONES_DE_LA_FORMA
    texto = FRAGMENTO.read_text(encoding="utf-8")
    assert texto.count("<xdr:sp ") == 1 and "<xdr:pic" not in texto
    assert "<a:t>Fecha: 11/12/2026</a:t>" in texto
    for prohibido in ("10/062025", "10/06/2025", "Versión: N° 2"):
        assert prohibido not in texto
    assert ancla_de_la_forma(dibujo) == ANCLA_DE_LA_FORMA


def test_us_273_el_fragmento_declara_sus_espacios_de_nombres_y_no_trae_guid_de_creacion() -> None:
    raiz = fromstring(FRAGMENTO.read_bytes())
    assert raiz.tag == f"{XDR}twoCellAnchor"
    texto = FRAGMENTO.read_text(encoding="utf-8")
    assert 'xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing"' in texto
    assert "creationId" not in texto


def test_us_301_el_fragmento_del_r17_trae_una_sola_forma_con_sus_tres_renglones_y_su_ancla() -> None:
    dibujo = FRAGMENTO_R17.read_bytes()
    assert [t for forma in renglones_de_las_formas(dibujo) for t in forma] == RENGLONES_DE_LA_FORMA_R17
    texto = FRAGMENTO_R17.read_text(encoding="utf-8")
    assert texto.count("<xdr:sp ") == 1 and "<xdr:pic" not in texto
    assert ancla_de_la_forma(dibujo) == ANCLA_DE_LA_FORMA_R17
    raiz = fromstring(dibujo)
    desde, hasta = raiz.find(f"{XDR}from"), raiz.find(f"{XDR}to")
    assert desde is not None and hasta is not None
    assert [int(desde.find(f"{XDR}{n}").text or -1) for n in ("col", "colOff", "row", "rowOff")] == [7, 1247775, 0, 95250]
    assert [int(hasta.find(f"{XDR}{n}").text or -1) for n in ("col", "colOff", "row", "rowOff")] == [8, 1809750, 3, 152400]
    transformacion = raiz.find(f".//{DRAWING_A}xfrm")
    assert transformacion is not None
    desplazamiento, extension = transformacion.find(f"{DRAWING_A}off"), transformacion.find(f"{DRAWING_A}ext")
    assert desplazamiento is not None and extension is not None
    assert (int(desplazamiento.attrib["x"]), int(desplazamiento.attrib["y"])) == EMU_DEL_R17["off"]
    assert (int(extension.attrib["cx"]), int(extension.attrib["cy"])) == EMU_DEL_R17["ext"]


def test_us_301_el_fragmento_del_r17_declara_sus_espacios_de_nombres_y_no_trae_guid_de_creacion() -> None:
    raiz = fromstring(FRAGMENTO_R17.read_bytes())
    assert raiz.tag == f"{XDR}twoCellAnchor"
    texto = FRAGMENTO_R17.read_text(encoding="utf-8")
    assert 'xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing"' in texto
    assert 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"' in texto
    assert "creationId" not in texto


def test_us_301_los_fragmentos_del_r17_y_del_r18_dicen_la_misma_fecha_y_version() -> None:
    del_r17 = [t for forma in renglones_de_las_formas(FRAGMENTO_R17.read_bytes()) for t in forma]
    del_r18 = [t for forma in renglones_de_las_formas(FRAGMENTO.read_bytes()) for t in forma]
    assert len(del_r17) == len(del_r18) == 3
    assert del_r17[1:] == del_r18[1:] == ["Fecha: 11/12/2026", "Versión: N° 3"]
    assert (del_r17[0], del_r18[0]) == ("Código: SIG-01-3-FI-R-17", "Código: SIG-01-3-FI-R-18")
    assert del_r17[0].replace("R-17", "R-18") == del_r18[0]


def test_us_301_reinyectar_con_otra_hoja_y_otro_fragmento_nombra_la_hoja_recibida(tmp_path: Path) -> None:
    libro = openpyxl.Workbook()
    libro.active.title = "Cursos de Carrera"
    salida = io.BytesIO()
    libro.save(salida)
    with pytest.raises(ValueError, match="tiene 0 dibujos"):
        forma_r18.reinyectar_forma(salida.getvalue(), fragmento=FRAGMENTO_R17, hoja="Cursos de Carrera")
    with pytest.raises(ValueError, match="no tiene la hoja Otra"):
        forma_r18.reinyectar_forma(salida.getvalue(), fragmento=FRAGMENTO_R17, hoja="Otra")
    assert forma_r18.FRAGMENTO_R17 == FRAGMENTO_R17 and forma_r18.HOJA_R17 == "Cursos de Carrera"


def reinyectado(**opciones: bool) -> tuple[bytes, bytes]:
    original = libro_con_logotipo(**opciones)
    return original, forma_r18.reinyectar_forma(original)


def test_us_273_reinyectar_agrega_la_forma_al_dibujo_de_i_y_ii_y_openpyxl_reabre_el_libro_con_el_logotipo() -> None:
    original, nuevo = reinyectado()
    with zipfile.ZipFile(io.BytesIO(nuevo)) as libro:
        dibujo = libro.read("xl/drawings/drawing1.xml")
    assert dibujo.count(b"<xdr:sp ") == 1 and dibujo.count(b"<pic>") == 1
    assert [t for forma in renglones_de_las_formas(dibujo) for t in forma] == RENGLONES_DE_LA_FORMA
    assert ancla_de_la_forma(dibujo) == ANCLA_DE_LA_FORMA
    reabierto = openpyxl.load_workbook(io.BytesIO(nuevo))
    assert len(reabierto["I_y_II"]._images) == 1 and not reabierto["III_y_IV"]._images
    assert reabierto.sheetnames == HOJAS
    assert len(original) != len(nuevo)


def test_us_273_reinyectar_no_toca_ninguna_otra_parte_del_zip() -> None:
    original, nuevo = reinyectado()
    with zipfile.ZipFile(io.BytesIO(original)) as antes, zipfile.ZipFile(io.BytesIO(nuevo)) as despues:
        assert despues.namelist() == antes.namelist()
        assert len(set(despues.namelist())) == len(despues.namelist())
        cambiadas = [n for n in antes.namelist() if antes.read(n) != despues.read(n)]
        assert cambiadas == ["xl/drawings/drawing1.xml"]
        assert [(i.filename, i.date_time, i.compress_type) for i in despues.infolist()] == [
            (i.filename, i.date_time, i.compress_type) for i in antes.infolist()]
        assert despues.read("[Content_Types].xml").count(b"/xl/drawings/drawing1.xml") == 1


def test_us_273_la_forma_nunca_comparte_id_con_otro_objeto_del_dibujo() -> None:
    dibujo = zipfile.ZipFile(io.BytesIO(reinyectado()[1])).read("xl/drawings/drawing1.xml").decode("utf-8")
    # El logotipo de openpyxl lleva el id 1 y la forma conserva el 3 del adjunto.
    assert sorted(re.findall(r'cNvPr id="(\d+)"', dibujo)) == ["1", "3"]
    # Con un dibujo que ya usa el id 3 en el logotipo, la forma recibe el siguiente libre.
    con_tres = zipfile.ZipFile(io.BytesIO(libro_con_logotipo()))
    partes = {n: con_tres.read(n) for n in con_tres.namelist()}
    partes["xl/drawings/drawing1.xml"] = partes["xl/drawings/drawing1.xml"].replace(b'cNvPr id="1"', b'cNvPr id="3"')
    destino = io.BytesIO()
    with zipfile.ZipFile(destino, "w") as z:
        for nombre, datos in partes.items():
            z.writestr(nombre, datos)
    ids = re.findall(r'cNvPr id="(\d+)"', zipfile.ZipFile(io.BytesIO(forma_r18.reinyectar_forma(destino.getvalue())))
                     .read("xl/drawings/drawing1.xml").decode("utf-8"))
    assert sorted(ids) == ["3", "4"]


def test_us_273_reinyectar_dos_veces_falla_con_un_mensaje_claro_y_no_duplica_la_forma() -> None:
    _, nuevo = reinyectado()
    with pytest.raises(ValueError, match=r"xl/drawings/drawing1\.xml ya trae una forma"):
        forma_r18.reinyectar_forma(nuevo)
    dibujo = zipfile.ZipFile(io.BytesIO(nuevo)).read("xl/drawings/drawing1.xml")
    assert dibujo.count(b"<xdr:sp ") == 1


def test_us_273_reinyectar_falla_sin_dibujo_sin_la_hoja_o_sin_un_libro() -> None:
    with pytest.raises(ValueError, match="tiene 0 dibujos"):
        forma_r18.reinyectar_forma(libro_con_logotipo(con_logotipo=False))
    with pytest.raises(ValueError, match="no es un libro"):
        forma_r18.reinyectar_forma(b"no es un zip")
    libro = openpyxl.load_workbook(PLANTILLA)
    libro["I_y_II"].title = "Otra"
    salida = io.BytesIO()
    libro.save(salida)
    with pytest.raises(ValueError, match="no tiene la hoja I_y_II"):
        forma_r18.reinyectar_forma(salida.getvalue())


def test_us_273_la_forma_solo_sale_en_la_hoja_i_y_ii() -> None:
    nuevo = reinyectado()[1]
    with zipfile.ZipFile(io.BytesIO(nuevo)) as libro:
        dibujos = [n for n in libro.namelist() if n.startswith("xl/drawings/") and n.endswith(".xml")]
        asociados = [n for n in libro.namelist() if n.startswith("xl/worksheets/_rels/")
                     and b"/drawing" in libro.read(n)]
    assert dibujos == ["xl/drawings/drawing1.xml"]
    assert asociados == ["xl/worksheets/_rels/sheet1.xml.rels"]
