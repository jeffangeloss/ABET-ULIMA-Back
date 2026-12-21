"""Escritor de celdas común del R-17 (abet_carga/r17.py) y del R-18 propuesto (abet_carga/r18.py).

Las reglas viven en specs/features/r18/r18.spec.md (BR-R18-05) y en specs/features/r17/r17.spec.md (BR-R17-04). Este módulo no
conoce FastAPI ni la base.

1. escribir() guarda un texto siempre como texto, nunca como fórmula. openpyxl toma como fórmula un texto que empieza por
   «=», así que el tipo de la celda vuelve a texto, y si el texto empieza por «=», «+», «-» o «@», que son los primeros
   caracteres con que Excel empieza una fórmula si alguien edita la celda, la celda lleva el prefijo de comilla.
2. Todo carácter que XML 1.0 no admite, que son los controles salvo \\t, \\n y \\r, los sustitutos sueltos, U+FFFE y U+FFFF,
   pasa a U+FFFD, el carácter de reemplazo. El patrón de openpyxl (ILLEGAL_CHARACTERS_RE) cubre solo los controles, y un
   U+FFFF crudo deja el libro sin abrir.
3. Un valor que no es texto se guarda como viene, con el formato de número dado.
"""

from __future__ import annotations

import re
from copy import copy

from openpyxl.worksheet.worksheet import Worksheet

# Primeros caracteres con que Excel empieza una fórmula si alguien edita la celda.
PREFIJOS_DE_FORMULA = ("=", "+", "-", "@")
# Lo que XML 1.0 no admite: los controles salvo \t, \n y \r, los sustitutos sueltos, U+FFFE y U+FFFF.
NO_ADMITE_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff￾￿]")


def escribir(hoja: Worksheet, referencia: str, valor: object, formato: str | None = None) -> None:
    """Escribe un valor, nunca una fórmula, en la celda."""
    celda = hoja[referencia]
    if isinstance(valor, str):
        celda.value = NO_ADMITE_XML.sub("�", valor)
        # openpyxl toma como fórmula un texto que empieza por «=», así que el tipo vuelve a texto.
        celda.data_type = "s"
        if valor.startswith(PREFIJOS_DE_FORMULA):
            celda.quotePrefix = True
    else:
        celda.value = valor
    if formato is not None:
        celda.number_format = formato


def centrar_tabla(hoja: Worksheet, rango: str) -> None:
    """Centra las celdas con contenido y conserva sus demás opciones de alineación."""
    for fila in hoja[rango]:
        for celda in fila:
            if celda.value is not None:
                alineacion = copy(celda.alignment)
                alineacion.horizontal = "center"
                alineacion.vertical = "center"
                celda.alignment = alineacion
