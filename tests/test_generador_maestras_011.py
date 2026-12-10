"""Pruebas de US-107 del generador, las huellas y las cifras del oráculo."""

from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

import psycopg
import pytest

from abet_carga import carga, lector

RAIZ = Path(__file__).resolve().parents[1]
MAESTRAS = RAIZ / "tests" / "datos_inventados" / "maestras_011"
GENERADOR = RAIZ / "scripts" / "generar_exports_desde_maestra.py"
FECHA = "2026-07-15-00-00-00"
GRUPOS = {
    ("2024-2", "450002"): (("413",), ("5.1", "5.2", "5.3")),
    ("2025-1", "5643"): (("701", "702"), ("6.1",)),
    ("2025-2", "5643"): (("701", "702", "703"), ("6.1",)),
    ("2026-1", "5643"): (("701", "702", "703"), ("6.1",)),
    ("2026-2", "450002"): (("413",), ("5.1", "5.2", "5.3")),
    ("2026-2", "5674"): (("401",), ("5.1", "5.2")),
    ("2026-2", "6511"): (("401",), ("3.1", "5.1")),
}


def _maestra(periodo: str, asignatura: str) -> Path:
    return MAESTRAS / f"{periodo}_{asignatura}.csv"


def _correr(salida: Path, periodo: str, asignatura: str, *opciones: str,
            maestra: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(GENERADOR), "--maestra", str(maestra or _maestra(periodo, asignatura)),
         "--programacion", str(MAESTRAS / "programacion.csv"), "--salida", str(salida),
         "--periodo", periodo, "--asignatura", asignatura, "--fecha", FECHA, *opciones],
        capture_output=True, text=True, encoding="utf-8", check=False,
    )


def _exportar(salida: Path, periodo: str, asignatura: str) -> list[Path]:
    secciones, pis = GRUPOS[periodo, asignatura]
    corrida = _correr(salida, periodo, asignatura, *(opcion for pi in pis for opcion in ("--pi", pi)))
    assert corrida.returncode == 0, corrida.stdout + corrida.stderr
    archivos = sorted(salida.glob("*.xlsx"))
    assert [archivo.name for archivo in archivos] == [
        f"gc_SINTETICO_{periodo.replace('-', '')}_{asignatura}_{seccion}_fullgc_{FECHA}.xlsx"
        for seccion in secciones
    ]
    return archivos


@pytest.mark.parametrize("opciones", [("--pi", "5.1", "--pi", "5.2", "--pi", "5.3"), ("--pi", "5.1", "5.2", "5.3")])
def test_el_generador_arma_un_export_por_seccion_con_todos_sus_pi(tmp_path: Path, opciones: tuple[str, ...]) -> None:
    """US-107, escenario «El generador arma un export por sección con todos sus PI»."""
    corrida = _correr(tmp_path, "2026-2", "450002", *opciones)
    assert corrida.returncode == 0, corrida.stdout + corrida.stderr
    [archivo] = tmp_path.glob("*.xlsx")
    libro = lector.leer(archivo.read_bytes(), nombre_archivo=archivo.name)
    assert libro.hoja == "gc_SINTETICO_20262_450002_413_f"
    assert [columna.pi_codigo for columna in libro.columnas_pi] == ["5.1", "5.2", "5.3"]
    assert [(fila.codigo, fila.valores_pi) for fila in libro.filas] == [
        ("99500043", (1, 2, 4)), ("99500044", (3, 3, 3)), ("99500045", (3, 3, 3)),
        ("99500046", (4, 4, 3)), ("99500047", (4, 4, 2)),
    ]
    manifiesto = json.loads((tmp_path / "manifiesto.json").read_text(encoding="utf-8"))
    assert manifiesto["pi"] == ["5.1", "5.2", "5.3"]
    assert manifiesto["exports"] == [{
        "seccion": "413", "archivo": archivo.name, "sha256": hashlib.sha256(archivo.read_bytes()).hexdigest(),
        "filas": 5, "niveles": {
            "5.1": {"1": 1, "2": 0, "3": 2, "4": 2},
            "5.2": {"1": 0, "2": 1, "3": 2, "4": 2},
            "5.3": {"1": 0, "2": 1, "3": 3, "4": 1},
        },
    }]


def test_dos_corridas_del_generador_dan_los_mismos_bytes(tmp_path: Path) -> None:
    """US-107, escenario «Dos corridas del generador dan los mismos bytes»."""
    for periodo, asignatura in GRUPOS:
        primera = tmp_path / "primera" / f"{periodo}_{asignatura}"
        segunda = tmp_path / "segunda" / f"{periodo}_{asignatura}"
        _exportar(primera, periodo, asignatura)
        _exportar(segunda, periodo, asignatura)
        assert {p.name: p.read_bytes() for p in primera.iterdir()} == {
            p.name: p.read_bytes() for p in segunda.iterdir()
        }


def test_ningun_export_de_la_demostracion_repite_la_huella_de_otro(tmp_path: Path) -> None:
    """US-107, escenario «Ningún export de la demostración repite la huella de otro»."""
    huellas = []
    for periodo, asignatura in GRUPOS:
        salida = tmp_path / f"{periodo}_{asignatura}"
        archivos = _exportar(salida, periodo, asignatura)
        manifiesto = json.loads((salida / "manifiesto.json").read_text(encoding="utf-8"))
        calculadas = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in archivos}
        assert {entrada["archivo"]: entrada["sha256"] for entrada in manifiesto["exports"]} == calculadas
        huellas.extend(calculadas.values())
    assert len(huellas) == len(set(huellas)) == 12


def test_sin_evidencia_sale_como_celda_vacia(tmp_path: Path) -> None:
    _, _, archivo = _exportar(tmp_path, "2025-2", "5643")
    libro = lector.leer(archivo.read_bytes(), nombre_archivo=archivo.name)
    assert [(fila.codigo, fila.valores_pi) for fila in libro.filas] == [
        ("99500019", (1,)), ("99500020", (2,)), ("99500021", (3,)), ("99500022", (None,)),
    ]
    manifiesto = json.loads((tmp_path / "manifiesto.json").read_text(encoding="utf-8"))
    entrada = manifiesto["exports"][-1]
    assert manifiesto["pi"] == "6.1"
    assert entrada["filas"] == 4
    assert entrada["niveles"] == {"1": 1, "2": 1, "3": 1, "4": 0}


@pytest.mark.parametrize(("opciones", "codigo", "mensaje"), [
    (("--pi", "5.1", "--pi", "5.1"), 2, "Argumentos inválidos."),
    (("--pi", "5.1", "--pi", "5.4"), 1, "Ninguna fila es del PI 5.4."),
])
def test_un_pi_repetido_o_ausente_detiene_la_generacion(tmp_path: Path, opciones: tuple[str, ...],
                                                       codigo: int, mensaje: str) -> None:
    salida = tmp_path / "salida"
    corrida = _correr(salida, "2026-2", "450002", *opciones)
    assert corrida.returncode == codigo, corrida.stdout + corrida.stderr
    assert mensaje in corrida.stdout
    assert not salida.exists()


@pytest.mark.parametrize(("seccion", "pi", "mensaje"), [
    ("413", "5.1", "El estudiante aparece dos veces en la sección."),
    ("412", "5.2", "El estudiante aparece en dos secciones del curso."),
])
def test_una_fila_repetida_o_en_otra_seccion_detiene_la_generacion(
    tmp_path: Path, seccion: str, pi: str, mensaje: str,
) -> None:
    maestra = tmp_path / "maestra.csv"
    texto = _maestra("2026-2", "450002").read_text(encoding="utf-8")
    codigo = "99500043"
    maestra.write_text(texto + f"2026,2,450002,{pi},{codigo},{seccion},1\n", encoding="utf-8")
    salida = tmp_path / "salida"
    corrida = _correr(salida, "2026-2", "450002", "--pi", "5.1", "5.2", "5.3", maestra=maestra)
    assert corrida.returncode == 1, corrida.stdout + corrida.stderr
    assert mensaje in corrida.stdout
    assert codigo not in corrida.stdout + corrida.stderr
    assert not salida.exists()


def test_las_maestras_coinciden_con_los_niveles_del_oraculo() -> None:
    esperados = {}
    oraculo = (MAESTRAS.parent / "oraculo_011.md").read_text(encoding="utf-8")
    for linea in oraculo.splitlines():
        if linea.startswith("| 20"):
            periodo, asignatura, seccion, pi, niveles, sin_evidencia, *_ = (
                celda.strip() for celda in linea.strip("|").split("|")
            )
            esperados[periodo, asignatura, seccion, pi] = (*json.loads(niveles), int(sin_evidencia))

    niveles_por_pi = {}
    apariciones = {}
    for (periodo, asignatura), (_, pis) in GRUPOS.items():
        with _maestra(periodo, asignatura).open(encoding="utf-8", newline="") as archivo:
            for fila in csv.DictReader(archivo):
                assert f"{fila['AÑO']}-{fila['CICLO']}" == periodo
                assert fila["CÓDIGO DEL CURSO"] == asignatura
                assert fila["PI"] in pis
                codigo = fila["CÓDIGO INVENTADO"]
                assert "99500000" <= codigo <= "99599999" and len(codigo) == 8 and codigo.isascii() and codigo.isdigit()
                clave = periodo, asignatura, fila["SECCIÓN"], fila["PI"]
                niveles = niveles_por_pi.setdefault(clave, {})
                assert codigo not in niveles
                niveles[codigo] = fila["NIVEL"]
                apariciones.setdefault(codigo, set()).add(clave[:3])

    assert {codigo: casos for codigo, casos in apariciones.items() if len(casos) > 1} == {
        "99500010": {("2025-1", "5643", "702"), ("2025-2", "5643", "702")},
    }
    conteos = {clave: Counter(niveles.values()) for clave, niveles in niveles_por_pi.items()}
    assert {clave: tuple(conteo[nivel] for nivel in ("1", "2", "3", "4", "SIN_EVIDENCIA"))
            for clave, conteo in conteos.items()} == esperados


def test_la_carga_del_export_de_la_413_crea_tres_filas_en_carga_columna(
    tmp_path: Path, crear_base_demo: Callable[..., Any],
) -> None:
    """Comprueba el paso de PostgreSQL del primer escenario de US-107 con la sección del ejemplo."""
    [archivo] = _exportar(tmp_path, "2026-2", "450002")
    base = crear_base_demo()
    with psycopg.connect(base.conexion, autocommit=True) as conexion:
        seccion_id, = conexion.execute(
            "INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)"
            " SELECT p.periodo_id, a.asignatura_id, '413', 'SINTETICO_20262_450002_413'"
            " FROM abet.periodo p CROSS JOIN abet.asignatura a"
            " WHERE p.codigo = '2026-2' AND a.codigo = '450002' RETURNING seccion_id"
        ).fetchone()
        usuario_id, = conexion.execute(
            "INSERT INTO acceso.usuario_autorizado (correo, rol)"
            " VALUES ('docente413@example.invalid', 'PROFESOR') RETURNING usuario_id"
        ).fetchone()
        conexion.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                         (usuario_id, seccion_id))
        resultado = carga.cargar(
            conexion, archivo.read_bytes(), nombre_archivo=archivo.name, seccion_id=seccion_id, usuario_id=usuario_id,
            configuracion=carga.Configuracion(conjunto_reglas="R-2026-BORRADOR"),
        )
        assert resultado.resultado is carga.Resultado.PUBLICADA, resultado
        assert conexion.execute(
            "SELECT pi_codigo FROM abet.carga_columna WHERE carga_id = %s ORDER BY posicion", (resultado.carga_id,)
        ).fetchall() == [("5.1",), ("5.2",), ("5.3",)]
