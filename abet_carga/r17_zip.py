"""Entradas, nombre y armado del .zip con los R-17 listos de un curso (spec 012, US-110, FR-005 y FR-004).

La ruta 19 (GET /api/resumen-curso/r17.zip) genera cada R-17 con abet_carga/r17.py, sin modificarlo, y entrega aquí los
bytes de cada libro con los datos de su sección. Este módulo no lee la base ni el disco. Decide tres cosas, la ruta de
cada entrada, el nombre del .zip y el .zip en memoria, para que «Cargar paquete ZIP» de la Colección de Blackboard cree
siempre la misma rama de carpetas y una nueva subida reemplace solo los archivos de igual nombre.

La ruta de una entrada es NNN/R017_….xlsx (D-62, cerrada el 2026-12-15 con la captura 4 de Claudia León). El .zip se
sube estando dentro de la carpeta del curso, así que no lleva la carpeta del periodo ni la del curso, y cada sección va
en una carpeta con solo su número. Ninguna ruta lleva el nombre de una persona, un correo ni un código de estudiante
(FR-008). El nombre del archivo es el que da r17._nombre() y no se cambia, porque es el de la ruta 7.

El .zip se llama como la carpeta del curso, «CODIGO NOMBRE.zip» en mayúsculas. El nombre de la asignatura sale de
abet.asignatura.nombre, que no tiene restricción de caracteres, y por eso se limpia (FR-005) antes de pasar a mayúsculas
y de cortarse a 100 caracteres. El periodo, el código, la sección y el archivo salen de columnas con CHECK
(ck_periodo_codigo, ck_asignatura_codigo y ck_seccion_numero) o de r17._nombre(), y aquí no se corrigen, se rechazan si
no son una sola parte de ruta segura, porque un cambio silencioso movería el R-17 a otra carpeta de la Colección.

Las pruebas no comparan los bytes de dos .zip, porque openpyxl escribe la hora en cada libro. Comparan los nombres y su
orden (US-110, AD-127).
"""

from __future__ import annotations

import re
import unicodedata
import zipfile
from collections.abc import Iterable
from dataclasses import dataclass
from io import BytesIO

LARGO_DE_LA_CARPETA_DEL_CURSO = 100  # (propuesta, FR-005)
# Los caracteres que una carpeta de Windows o de la Colección no admite, de FR-005. Los de control se buscan aparte.
_PROHIBIDOS = frozenset('/\\:*?"<>|')
_ESPACIOS = re.compile(r" {2,}")
_NUMEROS = re.compile(r"[0-9]+")


@dataclass(frozen=True)
class R17DeSeccion:
    """Un R-17 listo y los datos de su sección, tal como la ruta 19 los lee y los entrega a este módulo."""

    periodo: str
    codigo_asignatura: str
    nombre_asignatura: str
    seccion: str
    archivo: str  # el nombre que da r17._nombre(), igual al de la ruta 7
    contenido: bytes


def _es_de_control(caracter: str) -> bool:
    return unicodedata.category(caracter) == "Cc"


def _limpiar(texto: str) -> str:
    """NFC, un espacio por cada carácter de control o prohibido, espacios repetidos en uno y sin bordes."""
    texto = unicodedata.normalize("NFC", texto)
    texto = "".join(" " if c in _PROHIBIDOS or _es_de_control(c) else c for c in texto)
    return _ESPACIOS.sub(" ", texto).strip(" ")


def _sin_final_de_punto_o_espacio(texto: str) -> str:
    return texto.rstrip(" .")


def _parte_segura(campo: str, valor: str) -> str:
    """El valor tal cual, o ValueError si no es una sola parte de ruta que cualquier carpeta admita."""
    sucio = (not valor or valor in (".", "..") or valor != valor.strip() or valor.endswith(".")
             or any(c in _PROHIBIDOS or _es_de_control(c) for c in valor)
             or not unicodedata.is_normalized("NFC", valor))
    if sucio:
        raise ValueError(f"El {campo} del R-17 no es una parte segura de la ruta del .zip.")
    return valor


def nombre_del_zip(codigo_asignatura: str, nombre_asignatura: str) -> str:
    """CODIGO NOMBRE.zip, limpio, en mayúsculas, de 100 caracteres como máximo antes de «.zip» y sin cortar el código.

    El orden importa. Se limpia (NFC, prohibidos y de control a espacio), se pasa a mayúsculas, se vuelve a NFC y recién
    entonces se corta, porque upper() alarga textos como «ß» a «SS». El código va entero al comienzo, y el corte, si hace
    falta, cae en el nombre. Un nombre no termina en punto ni en espacio, así que se recorta hasta que ninguno quede al
    final. Un nombre vacío o de puros signos deja solo el código.
    """
    codigo = _parte_segura("código de la asignatura", codigo_asignatura)
    base = unicodedata.normalize("NFC", _limpiar(f"{codigo} {nombre_asignatura}").upper())
    base = _sin_final_de_punto_o_espacio(base[:LARGO_DE_LA_CARPETA_DEL_CURSO])
    if not base.startswith(codigo.upper()):
        raise ValueError("El código de la asignatura no cabe en el nombre del .zip.")
    return f"{base}.zip"


def ruta_de_entrada(periodo: str, codigo_asignatura: str, seccion: str, archivo: str) -> str:
    """NNN/archivo, la ruta de un R-17 dentro del .zip (FR-005, D-62 cerrada).

    Es una función pura, sin base ni disco. Lanza ValueError si el periodo, el código, la sección o el archivo no son una
    sola parte de ruta segura. El periodo y el código se validan aunque no entren a la ruta, porque identifican el R-17.
    """
    _parte_segura("periodo", periodo)
    _parte_segura("código de la asignatura", codigo_asignatura)
    return f"{_parte_segura('número de la sección', seccion)}/{_parte_segura('nombre del archivo', archivo)}"


def _orden_de_seccion(seccion: str) -> tuple[tuple[int, ...], str]:
    """Orden por número de sección, con 9 antes que 701 y con el texto como desempate (FR-004)."""
    return tuple(int(n) for n in _NUMEROS.findall(seccion)), seccion


def armar_zip(r17_listos: Iterable[R17DeSeccion]) -> bytes:
    """El .zip en memoria, con una entrada por R-17 y en orden de periodo, código de asignatura y número de sección.

    No escribe en el disco. zipfile marca como UTF-8 solo el nombre que trae caracteres fuera de ASCII, y las entradas
    de un R-17 normal son ASCII. Lanza ValueError si no llega ningún R-17, porque la ruta responde 409 y nunca entrega un .zip vacío (FR-003),
    y si dos R-17 comparten la misma ruta, porque zipfile guardaría las dos y Blackboard dejaría una sola.
    """
    ordenados = sorted(r17_listos, key=lambda r: (r.periodo, r.codigo_asignatura, _orden_de_seccion(r.seccion), r.archivo))
    if not ordenados:
        raise ValueError("El .zip no tiene ningún R-17.")
    rutas = [ruta_de_entrada(r.periodo, r.codigo_asignatura, r.seccion, r.archivo) for r in ordenados]
    if len(set(rutas)) != len(rutas):
        raise ValueError("Ruta repetida en el .zip, dos R-17 no pueden tener la misma entrada.")
    salida = BytesIO()
    with zipfile.ZipFile(salida, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for ruta, r in zip(rutas, ordenados, strict=True):
            zf.writestr(ruta, r.contenido)
    return salida.getvalue()
