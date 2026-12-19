"""Registro de descargas del R-17 y del R-18 (spec 025, entrega 2, FR-302 a FR-304, FR-351 y AD-425).

abet.descarga (V1_24) es una tabla de solo INSERT: una fila por cada R-17 o R-18 que el servidor entregó a una cuenta, con la declaración
vigente que usó el archivo y el SO si la descarga fue por SO. Este módulo es lo único del Back que la escribe y la lee.

1. registrar() inserta la fila con la conexión y la transacción de quien llama, sin confirmar ni deshacer. Las rutas 7 y 22 lo llaman en
   la misma transacción en que armaron el archivo y antes de responder 200, así que si el INSERT falla la excepción llega al 500 de la
   casa y el archivo no sale. Nunca lo llaman generar() ni armar(), porque la ruta 19 (.zip) arma los mismos archivos y no escribe.
2. «Descargado» es verdadero solo si la cuenta de la sesión tiene una fila del documento con la declaración vigente, que es la de mayor
   declaracion_id: de la carga para el R-17 (la misma que usa r17.generar) y del curso en el periodo para el R-18. Una descarga con o sin
   SO cuenta, la de otra cuenta no, y declarar otra vez crea una declaración nueva y lo apaga sin borrar nada.
3. Las lecturas son una sola consulta para todas las cargas, sin una consulta por sección, y corren dentro de la transacción de quien llama.
"""

from __future__ import annotations

from typing import Any

import psycopg

# La declaración del R-17 sale del mismo INSERT, como el mayor declaracion_id de la carga en la instantánea de la transacción, que es la
# que usó r17.generar() para armar el libro. Sin declaración el SELECT trae NULL y el CHECK de la tabla rechaza la fila.
_INSERTAR_R17 = ("INSERT INTO abet.descarga (usuario_id, documento, declaracion_r17_id, declaracion_r18_id, so) "
                 "SELECT %s, 'R17', max(declaracion_id), NULL, %s FROM abet.mejora_declaracion WHERE carga_id = %s")
_INSERTAR_R18 = ("INSERT INTO abet.descarga (usuario_id, documento, declaracion_r17_id, declaracion_r18_id, so) "
                 "VALUES (%s, 'R18', NULL, %s, %s)")

# Por cada carga: si tiene al menos una declaración del R-17 y si la cuenta descargó la vigente (la de mayor declaracion_id).
_DEL_R17 = """
SELECT c.carga_id,
       v.declaracion_id IS NOT NULL AS declarada,
       v.declaracion_id IS NOT NULL AND EXISTS (SELECT 1 FROM abet.descarga d
                                                WHERE d.usuario_id = %(usuario)s AND d.documento = 'R17'
                                                  AND d.declaracion_r17_id = v.declaracion_id) AS descargado
FROM unnest(%(cargas)s::integer[]) AS c (carga_id)
LEFT JOIN LATERAL (SELECT max(m.declaracion_id) AS declaracion_id
                   FROM abet.mejora_declaracion m WHERE m.carga_id = c.carga_id) v ON true
"""

_DEL_R18 = """
SELECT EXISTS (SELECT 1 FROM abet.descarga
               WHERE usuario_id = %s AND documento = 'R18' AND declaracion_r18_id = %s)
"""


def registrar_r17(conexion: psycopg.Connection[Any], usuario_id: int, carga_id: int, so: int | None) -> None:
    """Anota que la cuenta descargó el R-17 de la carga con su declaración vigente, en la transacción de quien llama."""
    conexion.execute(_INSERTAR_R17, (usuario_id, so, carga_id))


def registrar_r18(conexion: psycopg.Connection[Any], usuario_id: int, declaracion_id: int, so: int | None) -> None:
    """Anota que la cuenta descargó el R-18 con esa declaración del análisis del curso, en la transacción de quien llama."""
    conexion.execute(_INSERTAR_R18, (usuario_id, declaracion_id, so))


def del_r17(conexion: psycopg.Connection[Any], usuario_id: int, cargas: list[int]) -> dict[int, tuple[bool, bool]]:
    """(declarada, descargado) de cada carga dada, por carga_id, con una sola consulta (FR-304 y FR-351).

    declarada: la carga tiene al menos una fila en abet.mejora_declaracion. descargado: la cuenta tiene una fila R17 con la declaración de
    mayor declaracion_id de la carga. Una carga sin declaración no está declarada ni descargada.
    """
    if not cargas:
        return {}
    filas = conexion.execute(_DEL_R17, {"usuario": usuario_id, "cargas": sorted(set(cargas))}).fetchall()
    return {carga_id: (bool(declarada), bool(descargado)) for carga_id, declarada, descargado in filas}


def r18_descargado(conexion: psycopg.Connection[Any], usuario_id: int, declaracion_id: int | None) -> bool:
    """Si la cuenta descargó el R-18 con la declaración vigente del curso (FR-304). Sin declaración no hay qué haber descargado."""
    if declaracion_id is None:
        return False
    [descargado] = conexion.execute(_DEL_R18, (usuario_id, declaracion_id)).fetchone() or [False]
    return bool(descargado)
