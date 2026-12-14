"""Salida 3 de db/herramientas/conciliar_tabla_maestra.py cuando la base no responde (spec 008, US-83, FR-018).

El conciliador lee la tabla maestra antes de conectarse, así que una tabla válida en tmp_path llega hasta la conexión.
La prueba corre el guion como proceso aparte con python -I y con PGHOST en una carpeta que no existe, así la conexión
no llega nunca a un PostgreSQL de la Mac. La corrida completa, en el clúster desechable, vive en
tests/aceptacion/pasos/test_ensayo_y_conciliacion_feature.py.

Todo es inventado y vive en tmp_path. La prueba nombra lo que debe pasar y lo que no debe pasar (AGENTS.md, regla 8).
"""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from openpyxl import Workbook

RAIZ = Path(__file__).resolve().parent.parent
CONCILIADOR = RAIZ / "db" / "herramientas" / "conciliar_tabla_maestra.py"
COLUMNAS = ("AÑO", "CICLO", "CÓDIGO DEL CURSO", "CURSO", "CICLO DEL CURSO", "SO", "PI", "PROFESOR",
            "CÓDIGO DEL ESTUDIANTE", "SECCIÓN", "CALIFICACIÓN", "ARCHIVO")
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
SIN_RESPUESTA = "La base no responde. Revise las variables de conexión de libpq."


def _maestra(carpeta: Path) -> Path:
    """Tabla maestra inventada con las secciones 701 y 702 y códigos del rango 99."""
    libro = Workbook()
    hoja = libro.active
    hoja.append(list(COLUMNAS))
    for seccion in ("701", "702"):
        for n, nivel in enumerate((3, 4, 2), start=1):
            hoja.append([2026, 1, "5643", "QUÍMICA GENERAL", 1, "6", "6.1", "Docente Inventado", f"99{seccion}{n:03d}",
                         seccion, nivel, "R017_inventado.xlsx"])
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "tabla_maestra_inventada.xlsx"
    libro.save(ruta)
    return ruta


def test_una_base_que_no_responde_termina_con_3(tmp_path: Path) -> None:
    """Con la tabla maestra válida y fuera de un repositorio, debe terminar con 3 y solo el aviso de la conexión. No
    debe mostrar las variables de conexión, un código de ocho cifras ni una línea de conciliación."""
    entorno = {"PATH": os.environ["PATH"], "PGHOST": "/nonexistent/abet_sin_servidor", "PGPORT": "1",
               "PGDATABASE": "abet_demo_no_existe", "PGUSER": "abet_respaldo", "PGCONNECT_TIMEOUT": "2"}
    corrida = subprocess.run([sys.executable, "-I", str(CONCILIADOR), "--maestra", str(_maestra(tmp_path / "entrada")),
                              "--periodo", "2026-1", "--asignatura", "5643", "--pi", "6.1"],
                             env=entorno, capture_output=True, text=True, encoding="utf-8", check=False, cwd=tmp_path)
    salida = corrida.stdout + corrida.stderr
    assert corrida.returncode == 3, salida
    assert corrida.stdout.splitlines() == [SIN_RESPUESTA], salida
    assert "nonexistent" not in salida and "abet_demo_no_existe" not in salida
    assert not OCHO_CIFRAS.findall(salida)


# Lectura de la tabla del R-17 como matriz (2026-12-14, db/herramientas/conciliar_tabla_maestra.py, opción --r17).

def _conciliador() -> Any:
    especificacion = importlib.util.spec_from_file_location("conciliar_tabla_maestra_de_prueba", CONCILIADOR)
    assert especificacion is not None and especificacion.loader is not None
    modulo = importlib.util.module_from_spec(especificacion)
    sys.modules[especificacion.name] = modulo  # el dataclass R17 busca su módulo en sys.modules
    especificacion.loader.exec_module(modulo)
    return modulo


def _r17_matriz(carpeta: Path, filas: list[tuple[object, ...]], pis: tuple[str, ...], *, encabezado: int = 42,
                nombre: str = "R017_inventado.xlsx") -> None:
    """R-17 inventado con solo lo que lee el conciliador: la cabecera, M24 a M26 y la matriz de estudiantes."""
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Cursos de Carrera"
    hoja["D8"], hoja["D11"], hoja["I11"] = "5643", "701", "2026-1"
    extra = (encabezado - 42) // 2
    hoja[f"M{24 + extra}"], hoja[f"M{25 + extra}"], hoja[f"M{26 + extra}"] = 1, 2, 2 / 3
    hoja.cell(encabezado, 2).value = "CÓDIGO DEL ESTUDIANTE"
    for columna, pi in enumerate(pis, start=3):
        hoja.cell(encabezado, columna).value = f"PI {pi}"
    for numero, fila in enumerate(filas, start=encabezado + 1):
        for columna, valor in enumerate(fila, start=2):
            hoja.cell(numero, columna).value = valor
    carpeta.mkdir(parents=True, exist_ok=True)
    libro.save(carpeta / nombre)


def test_el_conciliador_lee_la_matriz_del_r17_con_los_pi_de_sus_encabezados(tmp_path: Path) -> None:
    """Lee los PI de los encabezados «PI x.y», un código por fila hasta el primer vacío y el nivel de cada celda, vacía
    como None. No debe contar un repetido donde no lo hay, seguir leyendo después del primer código vacío ni tomar una
    columna sin encabezado «PI» como un PI."""
    modulo = _conciliador()
    _r17_matriz(tmp_path, [("99701001", 3, 4), ("99701002", None, 2), ("99701003", 4, 1), (None, 1, 1), ("99701009", 2, 2)],
                ("6.1", "6.2"))
    por_seccion, ilegible = modulo.leer_r17(tmp_path, "2026-1", "5643")
    assert not ilegible
    [r17] = por_seccion["701"]
    assert r17.tabla == {"6.1": {"99701001": 3, "99701002": None, "99701003": 4},
                         "6.2": {"99701001": 4, "99701002": 2, "99701003": 1}}
    assert r17.repetidos == 0 and (r17.bajos, r17.altos) == (1, 2)


def test_el_conciliador_cuenta_el_codigo_repetido_en_la_columna_b_y_sigue_la_fila_del_encabezado(tmp_path: Path) -> None:
    """Con cuatro PI el encabezado baja a la fila 44 y M24 a M26 bajan una fila. Un código repetido cuenta una vez por
    repetición."""
    modulo = _conciliador()
    pis = ("2.1", "2.2", "7.1", "7.2")
    _r17_matriz(tmp_path, [("99701001", 1, 2, 3, 4), ("99701002", 4, 3, 2, 1), ("99701001", 1, 1, 1, 1)], pis, encabezado=44)
    [r17] = modulo.leer_r17(tmp_path, "2026-1", "5643")[0]["701"]
    assert list(r17.tabla) == list(pis) and r17.repetidos == 1
    assert r17.tabla["7.2"] == {"99701001": 1, "99701002": 1}
    assert (r17.bajos, r17.altos, r17.cociente) == (1, 2, 2 / 3)


def test_el_conciliador_no_reconoce_la_tabla_larga_de_antes_como_una_matriz(tmp_path: Path) -> None:
    """Un R-17 con las columnas SO, PI, PROFESOR de antes no trae encabezados «PI x.y»: la tabla queda vacía."""
    modulo = _conciliador()
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Cursos de Carrera"
    hoja["D8"], hoja["D11"], hoja["I11"] = "5643", "701", "2026-1"
    for columna, texto in enumerate(("SO", "PI", "PROFESOR", "CÓDIGO DEL ESTUDIANTE", "CALIFICACIÓN"), start=2):
        hoja.cell(42, columna).value = texto
    for columna, valor in enumerate((6, "6.1", None, "99701001", 3), start=2):
        hoja.cell(43, columna).value = valor
    libro.save(tmp_path / "R017_largo.xlsx")
    [r17] = modulo.leer_r17(tmp_path, "2026-1", "5643")[0]["701"]
    assert r17.tabla == {} and r17.repetidos == 0
