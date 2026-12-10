"""Nombres de los profesores de cada sección para la ruta 28 (spec 011, AD-251)."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from psycopg import Connection

_PROFESORES = """
SELECT DISTINCT d.seccion_id, u.nombre
FROM acceso.docente_seccion d
JOIN acceso.usuario_autorizado u USING (usuario_id)
WHERE d.seccion_id = ANY(CAST(%s AS int[])) AND u.nombre <> ''
"""


def profesores_por_seccion(abierta: Connection[Any], secciones: Iterable[int]) -> dict[int, list[str]]:
    nombres: dict[int, list[str]] = {}
    ids = sorted(set(secciones))
    if not ids:
        return nombres
    for seccion_id, nombre in abierta.execute(_PROFESORES, (ids,)):
        nombres.setdefault(seccion_id, []).append(nombre)
    return {seccion_id: sorted(lista) for seccion_id, lista in nombres.items()}
