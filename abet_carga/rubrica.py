"""La rúbrica general de los PI de un SO, en un libro de Excel para la carpeta «Rúbricas» del .zip (spec 024, US-316).

La ruta 19 con `so` suma al .zip el libro RUBRICA_{asignatura}_{periodo}_SO{n}.xlsx con la hoja «Rúbrica general» y las columnas
SO, PI, Descripción del PI, Nivel y Descriptor, una fila por PI del SO y por nivel de abet.rubrica_nivel, en orden de PI y de
nivel (FR-249, AD-398). Un PI del SO sin filas lleva una sola fila con el nivel vacío y «Sin rúbrica en el sistema», y si ningún
PI del SO tiene filas no hay libro y la ruta pone el LEAME.txt de r17_zip.leame_de_rubricas() (FR-250, D-119).

Vive aparte de abet_carga/r17.py porque el R-17 no lee abet.rubrica_nivel, y una prueba de las specs 008 y 012 lo vigila. La
base no guarda rótulos de nivel y el libro no los inventa. Los PI salen del plan de medición del periodo y la asignatura, unidos
entre carreras, y el libro no trae nombres, correos ni códigos de personas. Lee con la conexión y la transacción de quien llama y
no escribe.
"""

from __future__ import annotations

import io
from typing import Any

import psycopg
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from abet_carga import celdas
from abet_carga.r17 import AUTOR

HOJA = "Rúbrica general"
ENCABEZADOS = ("SO", "PI", "Descripción del PI", "Nivel", "Descriptor")
SIN_RUBRICA = "Sin rúbrica en el sistema"
ANCHOS = (6, 8, 60, 8, 90)

_FILAS = """
SELECT p.so_numero, p.codigo AS pi, p.descripcion, r.nivel, r.descriptor, p.pi_id
FROM (SELECT DISTINCT pm.pi_id
      FROM abet.plan_medicion pm
      JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = %(periodo)s
      JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id AND a.codigo = %(asignatura)s) plan
JOIN abet.pi p ON p.pi_id = plan.pi_id AND p.so_numero = %(so)s
LEFT JOIN abet.rubrica_nivel r ON r.pi_id = p.pi_id
ORDER BY p.numero, p.codigo, p.pi_id, r.nivel
"""


def nombre_del_archivo(asignatura: str, periodo: str, so: int) -> str:
    """RUBRICA_{asignatura}_{periodo}_SO{n}.xlsx. ck_asignatura_codigo y ck_periodo_codigo dejan solo cifras y guiones."""
    return f"RUBRICA_{asignatura}_{periodo}_SO{so}.xlsx"


def armar(conexion: psycopg.Connection[Any], periodo: str, asignatura: str, so: int) -> bytes | None:
    """El libro de la rúbrica del SO, o None si el curso no mide el SO o ninguno de sus PI tiene filas en abet.rubrica_nivel."""
    filas = conexion.execute(_FILAS, {"periodo": periodo, "asignatura": asignatura, "so": so}).fetchall()
    if not any(fila[3] is not None for fila in filas):
        return None
    libro = Workbook()
    hoja = libro.active
    assert hoja is not None
    hoja.title = HOJA
    for columna, (texto, ancho) in enumerate(zip(ENCABEZADOS, ANCHOS, strict=True), start=1):
        letra = "ABCDE"[columna - 1]
        celdas.escribir(hoja, f"{letra}1", texto)
        hoja[f"{letra}1"].font = Font(bold=True)
        hoja.column_dimensions[letra].width = ancho
    fila = 1
    # Por pi_id y no por código: Ambiental e Industrial pueden tener cada una su 5.1, y la rúbrica de una no cubre a la otra.
    pis_con_filas = {fila[5] for fila in filas if fila[3] is not None}
    vistos: set[int] = set()
    for numero_so, pi, descripcion, nivel, descriptor, pi_id in filas:
        if nivel is None and pi_id in pis_con_filas:
            continue
        if nivel is None:
            if pi_id in vistos:
                continue
            descriptor = SIN_RUBRICA
        vistos.add(pi_id)
        fila += 1
        for letra, valor in zip("ABCDE", (numero_so, pi, descripcion, nivel, descriptor), strict=True):
            celdas.escribir(hoja, f"{letra}{fila}", valor)
            hoja[f"{letra}{fila}"].alignment = Alignment(vertical="top", wrap_text=letra in "CE")
    libro.properties.creator = AUTOR
    libro.properties.lastModifiedBy = AUTOR
    libro.properties.title = f"Rúbrica general del SO {so}"
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()
