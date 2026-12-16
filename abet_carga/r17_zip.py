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

Spec 024 (US-313, AD-397). Con el parámetro so, armar_zip() recibe pares (ruta, bytes) y suma, después de las secciones, las
carpetas del Portafolio (R-18, rúbricas, encuesta y plan de mejora) con sus nombres como constantes de este módulo. Las carpetas
que no tienen contenido propio llevan un LEAME.txt en UTF-8 con BOM, porque Blackboard no crea carpetas vacías.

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
from typing import Any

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


def nombre_del_zip(codigo_asignatura: str, nombre_asignatura: str, so: int | None = None) -> str:
    """CODIGO NOMBRE[ (SO N)].zip, limpio, en mayúsculas, de 100 caracteres como máximo antes de «.zip» y sin cortar el código.

    El orden importa. Se limpia (NFC, prohibidos y de control a espacio), se pasa a mayúsculas, se vuelve a NFC y recién
    entonces se corta, porque upper() alarga textos como «ß» a «SS». El código va entero al comienzo, y el corte, si hace
    falta, cae en el nombre. Un nombre no termina en punto ni en espacio, así que se recorta hasta que ninguno quede al
    final. Un nombre vacío o de puros signos deja solo el código.

    Con so (spec 024, FR-236, J-194) la base se corta a 100 menos lo que ocupa « (SO N)», se recorta igual y recién después
    se le suma el sufijo, así que el nombre entero sigue en 100 caracteres como máximo, el tope de J-193.
    """
    codigo = _parte_segura("código de la asignatura", codigo_asignatura)
    sufijo = "" if so is None else f" (SO {so})"
    base = unicodedata.normalize("NFC", _limpiar(f"{codigo} {nombre_asignatura}").upper())
    base = _sin_final_de_punto_o_espacio(base[:LARGO_DE_LA_CARPETA_DEL_CURSO - len(sufijo)])
    if not base.startswith(codigo.upper()):
        raise ValueError("El código de la asignatura no cabe en el nombre del .zip.")
    return f"{base}{sufijo}.zip"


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


# Spec 024 (FR-238 a FR-240, AD-397, AD-401). Las cuatro carpetas del Portafolio dentro de la carpeta del curso. Los nombres son
# los de la lista nueva, que Jefferson fijó el 2026-12-15 al cerrar D-118, y cambian solo aquí.
CARPETA_R18 = "Reporte de Nivel de Cumplimiento del SO (R18)"
CARPETA_RUBRICAS = "Rúbricas"
CARPETA_ENCUESTA = "Encuesta de Percepción del SO de la Asignatura"
CARPETA_PLAN = "Plan de Mejora (si se requiere)"
# El orden fijo de lo que va después de las secciones (FR-238): R-18, rúbrica, encuesta y plan de mejora.
ORDEN_DE_CARPETAS = (CARPETA_R18, CARPETA_RUBRICAS, CARPETA_ENCUESTA, CARPETA_PLAN)
# Las carpetas que no tienen contenido propio y llevan un LEAME.txt, porque Blackboard no crea una carpeta vacía al descomprimir
# (prueba del 2026-12-15 en Staging, D-120). Si Blackboard cambia, esta lista se vacía sin tocar el resto del armado.
CARPETAS_CON_AVISO: tuple[tuple[str, str], ...] = (
    (CARPETA_ENCUESTA, "la encuesta de percepción del SO de la asignatura"),
    (CARPETA_PLAN, "el plan de mejora, si se requiere"),
)
LEAME = "LEAME.txt"
AVISO_DE_LA_CARPETA = "Esta carpeta es para {uso}. Blackboard no crea carpetas vacías, por eso viene con este archivo. Puede borrarlo."
RUBRICAS_SIN_SISTEMA = ("Las rúbricas de este SO todavía no están en el sistema. "
                        "Suba aquí la rúbrica general y las específicas del curso.")


def _leame(texto: str) -> bytes:
    """El texto en UTF-8 con BOM (AD-401), que abre bien en el Bloc de notas y en la Colección sin adivinar la codificación."""
    return texto.encode("utf-8-sig")


def ruta_en_carpeta(carpeta: str, archivo: str) -> str:
    """carpeta/archivo, con las dos partes seguras. Lanza ValueError si alguna no lo es."""
    return f"{_parte_segura('carpeta', carpeta)}/{_parte_segura('nombre del archivo', archivo)}"


def avisos() -> list[tuple[str, bytes]]:
    """Un LEAME.txt por cada carpeta de CARPETAS_CON_AVISO, como pares (ruta, bytes), leyendo la lista al llamar."""
    return [(ruta_en_carpeta(carpeta, LEAME), _leame(AVISO_DE_LA_CARPETA.format(uso=uso)))
            for carpeta, uso in CARPETAS_CON_AVISO]


def leame_de_rubricas() -> tuple[str, bytes]:
    """El LEAME.txt de «Rúbricas» para una carrera sin rúbrica en el sistema (FR-250, D-119)."""
    return ruta_en_carpeta(CARPETA_RUBRICAS, LEAME), _leame(RUBRICAS_SIN_SISTEMA)


def entrada_de(r17: R17DeSeccion) -> tuple[str, bytes]:
    """El par (ruta, bytes) de un R-17 de sección, con la ruta NNN/archivo de ruta_de_entrada()."""
    return ruta_de_entrada(r17.periodo, r17.codigo_asignatura, r17.seccion, r17.archivo), r17.contenido


def _clave_de_orden(ruta: str) -> tuple[int, tuple[Any, ...], str]:
    """Las secciones primero y por número, después las carpetas de ORDEN_DE_CARPETAS en su orden y al final cualquier otra."""
    carpeta, _, archivo = ruta.partition("/")
    if carpeta in ORDEN_DE_CARPETAS:
        return 1, (ORDEN_DE_CARPETAS.index(carpeta),), archivo
    if _NUMEROS.fullmatch(carpeta):
        return 0, _orden_de_seccion(carpeta), archivo
    return 2, (carpeta,), archivo


def armar_zip(entradas: Iterable[tuple[str, bytes] | R17DeSeccion]) -> bytes:
    """El .zip en memoria con las entradas dadas, como pares (ruta, bytes), en el orden de FR-238 y sin entradas de directorio.

    Primero van los R-17 por número de sección, que son las entradas cuya carpeta es solo cifras, y después el R-18, la rúbrica y
    los avisos en el orden de ORDEN_DE_CARPETAS. Cada ruta es carpeta/archivo con las dos partes seguras (_parte_segura), y
    un R17DeSeccion de la spec 012 se acepta y pasa por entrada_de(). No escribe en el disco. zipfile marca como UTF-8 solo el
    nombre que trae caracteres fuera de ASCII. Lanza ValueError si no llega ninguna entrada, porque la ruta responde 409 y
    nunca entrega un .zip vacío (FR-003), y si dos entradas comparten la misma ruta, porque zipfile guardaría las dos y
    Blackboard dejaría una sola.
    """
    pares = [entrada_de(e) if isinstance(e, R17DeSeccion) else e for e in entradas]
    if not pares:
        raise ValueError("El .zip no tiene ninguna entrada.")
    for ruta, _ in pares:
        carpeta, separador, archivo = ruta.partition("/")
        if not separador:
            raise ValueError("Una entrada del .zip debe ser carpeta/archivo.")
        ruta_en_carpeta(carpeta, archivo)
    ordenados = sorted(pares, key=lambda par: _clave_de_orden(par[0]))
    rutas = [ruta for ruta, _ in ordenados]
    if len(set(rutas)) != len(rutas):
        raise ValueError("Ruta repetida en el .zip, dos entradas no pueden tener la misma ruta.")
    salida = BytesIO()
    with zipfile.ZipFile(salida, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for ruta, contenido in ordenados:
            zf.writestr(ruta, contenido)
    return salida.getvalue()
