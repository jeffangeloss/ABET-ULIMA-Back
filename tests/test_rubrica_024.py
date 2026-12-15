"""La rúbrica general de un SO (T524 de la spec 024, US-316, FR-249 y FR-250).

La base es la copia desechable de tests/api_de_prueba.py con 999001 y los PI 4.1, 4.2, 5.1 y 5.2 de AMB-2026, que trae su
rúbrica de V1_03, y con 5643 de IND-2026 solo en la prueba de la carrera sin rúbrica. Los esperados salen de abet.rubrica_nivel
con una consulta aparte y no de la función bajo prueba.
"""

from __future__ import annotations

import importlib.util
import io
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import openpyxl
import pytest

from abet_carga import r17, rubrica


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")
api, base, plantilla = A.api, A.base, A.plantilla


@pytest.fixture
def mundo(api: Any) -> dict[str, Any]:
    return C.mundo_999001_024(api.dueno)


def _libro(contenido: bytes) -> openpyxl.Workbook:
    return openpyxl.load_workbook(io.BytesIO(contenido))


def _esperadas(api: Any, pi: str) -> list[tuple[int, str, str]]:
    """(nivel, descriptor, descripción del PI) de abet.rubrica_nivel de un PI de AMB-2026, ordenadas por nivel."""
    return [(int(n), d, p) for n, d, p in api.dueno.execute(
        "SELECT r.nivel, r.descriptor, p.descripcion FROM abet.rubrica_nivel r JOIN abet.pi p USING (pi_id)"
        " JOIN abet.catalogo_version cv USING (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo = %s"
        " ORDER BY r.nivel", (pi,)).fetchall()]


def test_fr_249_el_nombre_lleva_asignatura_periodo_y_so() -> None:
    assert rubrica.nombre_del_archivo("999001", "2026-2", 4) == "RUBRICA_999001_2026-2_SO4.xlsx"


@pytest.mark.parametrize(("so", "pis", "ajenos"), [(4, ("4.1", "4.2"), ("5.1", "5.2")), (5, ("5.1", "5.2"), ("4.1", "4.2"))])
def test_fr_249_el_libro_trae_los_seis_niveles_de_cada_pi_del_so_y_ninguno_de_otro(
        api: Any, mundo: dict[str, Any], so: int, pis: tuple[str, ...], ajenos: tuple[str, ...]) -> None:
    contenido = rubrica.armar(api.dueno, "2026-2", "999001", so)
    assert contenido is not None
    libro = _libro(contenido)
    assert libro.sheetnames == ["Rúbrica general"]
    hoja = libro["Rúbrica general"]
    filas = [[c.value for c in fila] for fila in hoja.iter_rows()]
    assert filas[0] == ["SO", "PI", "Descripción del PI", "Nivel", "Descriptor"]
    esperado = [[so, pi, descripcion, nivel, descriptor] for pi in pis for nivel, descriptor, descripcion in _esperadas(api, pi)]
    assert [n for _, _, _, n, _ in esperado] == [-1, 1, 2, 3, 4, 5] * 2 and len(esperado) == 12
    assert filas[1:] == esperado
    assert not any(fila[1] in ajenos for fila in filas[1:])
    assert all(c.data_type != "f" for fila in hoja.iter_rows() for c in fila)


def test_fr_250_un_pi_sin_filas_lleva_la_fila_de_aviso_y_no_se_omite(api: Any, mundo: dict[str, Any]) -> None:
    api.dueno.execute("DELETE FROM abet.rubrica_nivel WHERE pi_id = (SELECT p.pi_id FROM abet.pi p JOIN abet.catalogo_version cv"
                      " USING (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo = '4.2')")
    contenido = rubrica.armar(api.dueno, "2026-2", "999001", 4)
    assert contenido is not None
    filas = [[c.value for c in fila] for fila in _libro(contenido)["Rúbrica general"].iter_rows(min_row=2)]
    assert len(filas) == 7 and [f[1] for f in filas] == ["4.1"] * 6 + ["4.2"]
    assert filas[-1][3] is None and filas[-1][4] == "Sin rúbrica en el sistema" and filas[-1][0] == 4


def test_fr_250_si_ningun_pi_del_so_tiene_filas_no_hay_libro(api: Any, mundo: dict[str, Any]) -> None:
    api.dueno.execute("DELETE FROM abet.rubrica_nivel WHERE pi_id IN (SELECT p.pi_id FROM abet.pi p JOIN abet.catalogo_version cv"
                      " USING (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo IN ('4.1', '4.2'))")
    assert rubrica.armar(api.dueno, "2026-2", "999001", 4) is None
    assert rubrica.armar(api.dueno, "2026-2", "999001", 5) is not None


def test_fr_250_un_so_que_el_curso_no_mide_no_trae_libro(api: Any, mundo: dict[str, Any]) -> None:
    assert rubrica.armar(api.dueno, "2026-2", "999001", 6) is None


def test_fr_249_el_libro_no_trae_personas_y_lleva_el_sistema_como_autor(api: Any, mundo: dict[str, Any]) -> None:
    contenido = rubrica.armar(api.dueno, "2026-2", "999001", 4)
    assert contenido is not None
    libro = _libro(contenido)
    texto = "\n".join(str(c.value) for fila in libro.active.iter_rows() for c in fila if c.value is not None)
    assert "@" not in texto and "Profesor" not in texto and "901" not in texto
    assert libro.properties.creator == r17.AUTOR == "ABET_SIS_MED"


def test_ad_398_r17_sigue_sin_leer_la_rubrica() -> None:
    assert "rubrica_nivel" not in Path(r17.__file__).read_text(encoding="utf-8")


def test_fr_250_dos_carreras_con_el_mismo_codigo_de_pi_no_se_tapan_la_rubrica(api: Any, mundo: dict[str, Any]) -> None:
    # Revisión de Codex del 2026-12-15. Industrial suma su propio PI 5.1 al plan de 999001, sin rúbrica en el sistema
    # (db/migration/V1_12), y la rúbrica del 5.1 de Ambiental no lo cubre: el libro lleva su fila «Sin rúbrica en el sistema».
    asignatura = int(api.uno("SELECT asignatura_id FROM abet.asignatura WHERE codigo = '999001'"))
    api.dueno.execute(
        "INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
        " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
        " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' ON CONFLICT DO NOTHING")
    api.dueno.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
                      " SELECT cv.catalogo_version_id, %s, 5 FROM abet.catalogo_version cv WHERE cv.codigo = 'IND-2026'",
                      (asignatura,))
    api.dueno.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
                      " SELECT cv.catalogo_version_id, %s, s.so_id FROM abet.catalogo_version cv"
                      " JOIN abet.so s USING (catalogo_version_id) WHERE cv.codigo = 'IND-2026' AND s.numero = 5", (asignatura,))
    api.dueno.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
                      " SELECT pe.periodo_id, %s, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
                      " FROM abet.periodo pe, abet.catalogo_version cv JOIN abet.pi p USING (catalogo_version_id)"
                      " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' AND p.codigo = '5.1'", (asignatura,))
    assert api.uno("SELECT count(*) FROM abet.rubrica_nivel r JOIN abet.pi p USING (pi_id) JOIN abet.catalogo_version cv"
                   " USING (catalogo_version_id) WHERE cv.codigo = 'IND-2026' AND p.codigo = '5.1'") == 0
    contenido = rubrica.armar(api.dueno, "2026-2", "999001", 5)
    assert contenido is not None
    filas = [[c.value for c in fila] for fila in _libro(contenido)["Rúbrica general"].iter_rows(min_row=2)]
    assert [f[1] for f in filas] == ["5.1"] * 7 + ["5.2"] * 6
    sin_rubrica = [f for f in filas if f[4] == "Sin rúbrica en el sistema"]
    assert len(sin_rubrica) == 1 and sin_rubrica[0][:2] == [5, "5.1"] and sin_rubrica[0][3] is None
    assert [f[3] for f in filas if f[1] == "5.1" and f[4] != "Sin rúbrica en el sistema"] == [-1, 1, 2, 3, 4, 5]
