"""Reinyección de la forma «Código / Fecha / Versión» del formato en el R-18 oficial y en el R-17 (US-273 y US-301).

El adjunto de la Coordinación trae, en el dibujo de la hoja I_y_II, una forma redondeada de tres renglones («Código:»,
«Fecha:» y «Versión:») junto al logotipo. openpyxl pierde las formas al guardar, y el libro que arma abet_carga/r18.py queda
con el logotipo y sin ella. reinyectar_forma() la vuelve a poner en el .xlsx ya guardado, desde un fragmento versionado de
plantillas, que trae solo los tres textos fijos del formato del sistema de gestión, sin datos de personas. El R-18 usa
plantillas/R018_forma.xml y la hoja I_y_II, y el R-17 usa plantillas/R017_forma.xml y la hoja «Cursos de Carrera».
La fecha del recuadro es la de la versión del formato en el sistema nuevo (J-185 del 2026-12-11), no la del reporte.

Este módulo solo lee y escribe bytes. No toca otra parte del zip que el dibujo de la hoja pedida, que openpyxl escribe con el
espacio de nombres de spreadsheetDrawing por omisión y sin el prefijo xdr, así que el fragmento declara su propio xmlns:xdr
(y xmlns:a) y se agrega antes de cerrar el dibujo.
"""

from __future__ import annotations

import io
import posixpath
import re
import zipfile
from pathlib import Path

from defusedxml.ElementTree import fromstring

RAIZ = Path(__file__).resolve().parent.parent
FRAGMENTO = RAIZ / "plantillas" / "R018_forma.xml"
HOJA = "I_y_II"
FRAGMENTO_R17 = RAIZ / "plantillas" / "R017_forma.xml"
HOJA_R17 = "Cursos de Carrera"

_NS_LIBRO = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_NS_RELACIONES = "{http://schemas.openxmlformats.org/package/2006/relationships}"
_NS_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_TIPO_DIBUJO = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing"
_CIERRE = re.compile(r"</(?:\w+:)?wsDr\s*>\s*$")
_ID_DE_FORMA = re.compile(r'(<xdr:cNvPr\s+id=")(\d+)(")')
_ID_USADO = re.compile(r'<(?:\w+:)?cNvPr\s[^>]*?\bid="(\d+)"')


def _destino(carpeta: str, objetivo: str) -> str:
    """Ruta de una parte del zip a partir de la carpeta de la relación y de su Target, absoluto o relativo."""
    if objetivo.startswith("/"):
        return objetivo.lstrip("/")
    return posixpath.normpath(posixpath.join(carpeta, objetivo))


def _relaciones(partes: zipfile.ZipFile, ruta: str) -> dict[str, tuple[str, str]]:
    """Id → (tipo, destino) de las relaciones de la parte de una ruta, vacío si no tiene archivo de relaciones."""
    carpeta, nombre = posixpath.split(ruta)
    archivo = posixpath.join(carpeta, "_rels", f"{nombre}.rels")
    if archivo not in partes.namelist():
        return {}
    return {r.attrib["Id"]: (r.attrib["Type"], _destino(carpeta, r.attrib["Target"]))
            for r in fromstring(partes.read(archivo)).iter(f"{_NS_RELACIONES}Relationship")}


def _dibujo_de_la_hoja(partes: zipfile.ZipFile, hoja_pedida: str = HOJA) -> str:
    """Ruta de la parte del dibujo de la hoja pedida, o ValueError si el libro no tiene esa hoja o ella no tiene dibujo."""
    hojas = {h.attrib["name"]: h.attrib[_NS_ID]
             for h in fromstring(partes.read("xl/workbook.xml")).iter(f"{_NS_LIBRO}sheet")}
    if hoja_pedida not in hojas:
        raise ValueError(f"el libro no tiene la hoja {hoja_pedida}")
    hoja = _relaciones(partes, "xl/workbook.xml").get(hojas[hoja_pedida])
    if hoja is None:
        raise ValueError(f"la hoja {hoja_pedida} no tiene su parte en el zip")
    dibujos = [destino for tipo, destino in _relaciones(partes, hoja[1]).values() if tipo == _TIPO_DIBUJO]
    if len(dibujos) != 1:
        raise ValueError(f"la hoja {hoja_pedida} tiene {len(dibujos)} dibujos y se esperaba 1, el del logotipo")
    return dibujos[0]


def forma(fragmento: Path = FRAGMENTO) -> str:
    """El xdr:twoCellAnchor de la forma, tal como lo guarda el fragmento (por omisión plantillas/R018_forma.xml)."""
    return fragmento.read_text(encoding="utf-8").strip()


def reinyectar_forma(contenido: bytes, *, fragmento: Path = FRAGMENTO, hoja: str = HOJA) -> bytes:
    """Devuelve el mismo libro con la forma de identificación agregada al dibujo de la hoja pedida.

    Recibe los bytes de un .xlsx que openpyxl acaba de guardar, con el logotipo en esa hoja (por omisión I_y_II del R-18).
    Agrega el fragmento antes de cerrar el dibujo, conserva el id de la forma salvo que el dibujo ya lo use, y entonces le
    da uno nuevo, y copia las demás partes del zip tal como están, con sus bytes y su información. Es ValueError, sin tocar
    nada, si el libro no es un zip, no trae la hoja pedida o su dibujo, el dibujo ya trae una forma, porque agregar la
    segunda duplicaría el recuadro, o el fragmento no trae xdr:cNvPr con su id.
    """
    try:
        origen = zipfile.ZipFile(io.BytesIO(contenido))
    except zipfile.BadZipFile as error:
        raise ValueError("el contenido no es un libro .xlsx") from error
    with origen:
        ruta = _dibujo_de_la_hoja(origen, hoja)
        dibujo = origen.read(ruta).decode("utf-8")
        if re.search(r"<(?:\w+:)?sp[\s>]", dibujo):
            raise ValueError(f"{ruta} ya trae una forma")
        if not _CIERRE.search(dibujo):
            raise ValueError(f"{ruta} no termina con wsDr")
        usados = [int(i) for i in _ID_USADO.findall(dibujo)]
        ancla = forma(fragmento)
        propio = _ID_DE_FORMA.search(ancla)
        if propio is None:
            raise ValueError("el fragmento de la forma no trae xdr:cNvPr con su id")
        if int(propio.group(2)) in usados:
            ancla = _ID_DE_FORMA.sub(rf"\g<1>{max(usados) + 1}\g<3>", ancla, count=1)
        nuevo = _CIERRE.sub(lambda cierre: ancla + cierre.group(0), dibujo, count=1)
        salida = io.BytesIO()
        with zipfile.ZipFile(salida, "w") as destino:
            for info in origen.infolist():
                datos = nuevo.encode("utf-8") if info.filename == ruta else origen.read(info.filename)
                destino.writestr(info, datos)
    return salida.getvalue()
