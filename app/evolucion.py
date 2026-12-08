"""Filtro docente de las rutas 23 a 25 (FR-010 de la spec 011)."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any
from unicodedata import category, is_normalized

from psycopg import Connection

SOLO_LECTURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
PROFESOR_MAL_FORMADO = "El nombre del profesor no es válido."
# Los intervalos de formato y los separadores de línea de V1_16.
_PROHIBIDOS = re.compile(
    r"[@,0-9\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff"
    r"\u061c\u180e\u2028\u2029\u2066-\u2069\ufff9-\ufffb\U000e0001\U000e0020-\U000e007f]"
)
_PROFESORES = """
SELECT DISTINCT d.seccion_id, u.nombre
FROM acceso.docente_seccion d
JOIN acceso.usuario_autorizado u USING (usuario_id)
WHERE d.seccion_id = ANY(CAST(%s AS int[])) AND u.nombre <> ''
"""


def profesor_valido(nombre: str | None) -> bool:
    """Valida el nombre exacto con las restricciones de ck_usuario_autorizado_nombre."""
    return nombre is None or (
        0 < len(nombre) <= 120
        and nombre == nombre.strip(" ")
        and "  " not in nombre
        and not _PROHIBIDOS.search(nombre)
        and not any(category(caracter) == "Cc" for caracter in nombre)
        and is_normalized("NFC", nombre)
    )


def profesores_por_seccion(abierta: Connection[Any], secciones: Iterable[int]) -> dict[int, list[str]]:
    nombres: dict[int, list[str]] = {}
    ids = sorted(set(secciones))
    if not ids:
        return nombres
    for seccion_id, nombre in abierta.execute(_PROFESORES, (ids,)):
        nombres.setdefault(seccion_id, []).append(nombre)
    return {seccion_id: sorted(lista) for seccion_id, lista in nombres.items()}


def opciones_de_profesor(nombres: dict[int, list[str]]) -> list[str]:
    return sorted({nombre for lista in nombres.values() for nombre in lista})
