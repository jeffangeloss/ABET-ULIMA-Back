"""US-107, escenario 7 de datos_de_demostracion.feature, sobre la ruta 28 GET /api/tablero (spec 011).

El escenario «El oráculo escrito a mano coincide con las tablas maestras y con la ruta 28» compara la tabla «Cuenta por
sección y PI» de tests/datos_inventados/oraculo_011.md con las tablas maestras inventadas y con las filas de la ruta 28 en
la base desechable de la spec 011, cargada con el flujo normal (escenarios_011.oraculo). Los valores esperados están
escritos aquí a mano, uno por fila del oráculo, y ninguno sale de una función de la aplicación. El Front suma las filas por
periodo y por celda de competencia, así que esta prueba no mira esas sumas ni el conteo de secciones.
"""

from __future__ import annotations

import csv
import json
from collections import Counter

import pytest

from .escenarios_011 import (  # noqa: F401
    COORDINACION, MAESTRAS, QUIMICA, RAIZ, api_011, base, oraculo, plantilla_011,
)

pytestmark = pytest.mark.base

# (periodo, asignatura, sección, PI) -> (estudiantes_por_nivel, logrados, calificados, sin_evidencia), de la tabla
# «Cuenta por sección y PI» del oráculo, copiada a mano fila por fila.
DE_QUIMICA = {
    ("2025-1", "5643", "701", "6.1"): ([0, 1, 2, 2], 4, 5, 0),
    ("2025-1", "5643", "702", "6.1"): ([1, 2, 2, 0], 2, 5, 0),
    ("2025-2", "5643", "701", "6.1"): ([0, 1, 2, 1], 3, 4, 0),
    ("2025-2", "5643", "702", "6.1"): ([0, 1, 3, 1], 4, 5, 0),
    ("2025-2", "5643", "703", "6.1"): ([1, 1, 1, 0], 1, 3, 1),
    ("2026-1", "5643", "701", "6.1"): ([0, 0, 3, 2], 5, 5, 0),
    ("2026-1", "5643", "702", "6.1"): ([0, 1, 2, 2], 4, 5, 0),
    ("2026-1", "5643", "703", "6.1"): ([1, 1, 2, 1], 3, 5, 0),
}
DE_AMBIENTAL = {
    ("2024-2", "450002", "413", "5.1"): ([0, 2, 2, 1], 3, 5, 0),
    ("2024-2", "450002", "413", "5.2"): ([1, 1, 2, 1], 3, 5, 0),
    ("2024-2", "450002", "413", "5.3"): ([0, 2, 2, 1], 3, 5, 0),
    ("2026-2", "450002", "413", "5.1"): ([1, 0, 2, 2], 4, 5, 0),
    ("2026-2", "450002", "413", "5.2"): ([0, 1, 2, 2], 4, 5, 0),
    ("2026-2", "450002", "413", "5.3"): ([0, 1, 3, 1], 4, 5, 0),
    ("2026-2", "6511", "401", "3.1"): ([1, 2, 1, 1], 2, 5, 0),
    ("2026-2", "6511", "401", "5.1"): ([0, 2, 2, 1], 3, 5, 0),
    ("2026-2", "5674", "401", "5.1"): ([0, 0, 3, 2], 5, 5, 0),
    ("2026-2", "5674", "401", "5.2"): ([0, 1, 2, 2], 4, 5, 0),
}
ORACULO = DE_QUIMICA | DE_AMBIENTAL
CARGAS = (("2025-1", "5643"), ("2025-2", "5643"), ("2026-1", "5643"), ("2024-2", "450002"), ("2026-2", "450002"),
          ("2026-2", "6511"), ("2026-2", "5674"))


def filas_de_la_ruta(api, correo):
    datos = api.sesion(correo).get("/api/tablero").json()
    return {(datos["secciones"][f["seccion"]]["periodo"], datos["secciones"][f["seccion"]]["asignatura"],
             datos["secciones"][f["seccion"]]["numero"], f["pi"]):
            (f["estudiantes_por_nivel"], f["logrados"], f["calificados"], f["sin_evidencia"]) for f in datos["filas"]}


def test_el_oraculo_escrito_a_mano_coincide_con_las_tablas_maestras_y_con_la_ruta_28(api_011):
    """El oráculo escrito a mano coincide con las tablas maestras y con la ruta 28."""
    assert len(ORACULO) == 18 and not DE_QUIMICA.keys() & DE_AMBIENTAL.keys()

    # La tabla del oráculo dice lo mismo que los valores escritos aquí.
    de_la_tabla = {}
    for linea in (RAIZ / "tests" / "datos_inventados" / "oraculo_011.md").read_text(encoding="utf-8").splitlines():
        if linea.startswith("| 20") and "[" in linea:
            periodo, asignatura, seccion, pi, niveles, sin_evidencia, total, logrados, *_ = (
                celda.strip() for celda in linea.strip("|").split("|"))
            niveles = json.loads(niveles)
            # «n1 + n2 + n3 + n4 + sin evidencia = total»: los sumandos repiten el vector y los sin evidencia, y la suma
            # de los cuatro niveles es la cifra de calificados, que se lee de aquí y no se deduce del vector.
            sumandos, suma = total.split("=")
            sumandos = [int(n) for n in sumandos.split("+")]
            assert sumandos == [*niveles, int(sin_evidencia)] and int(suma) == sum(sumandos)
            de_la_tabla[periodo, asignatura, seccion, pi] = (
                niveles, int(logrados.split("=")[-1]), int(suma) - int(sin_evidencia), int(sin_evidencia))
    assert de_la_tabla == ORACULO

    # Las tablas maestras inventadas cuentan lo mismo, por sección y PI.
    de_las_maestras = {}
    for periodo, asignatura in CARGAS:
        with (MAESTRAS / f"{periodo}_{asignatura}.csv").open(encoding="utf-8", newline="") as archivo:
            for fila in csv.DictReader(archivo):
                clave = (periodo, asignatura, fila["SECCIÓN"], fila["PI"])
                de_las_maestras.setdefault(clave, Counter())[fila["NIVEL"]] += 1
    assert {clave: ([c[str(n)] for n in (1, 2, 3, 4)], c["3"] + c["4"], sum(c[str(n)] for n in (1, 2, 3, 4)),
                    c["SIN_EVIDENCIA"]) for clave, c in de_las_maestras.items()} == ORACULO

    # La ruta 28 devuelve esas filas, ni una más ni una menos, a cada coordinación en su alcance.
    for periodo, asignatura in CARGAS:
        oraculo(api_011, periodo, asignatura)
    assert filas_de_la_ruta(api_011, QUIMICA) == DE_QUIMICA
    assert filas_de_la_ruta(api_011, COORDINACION) == DE_AMBIENTAL
