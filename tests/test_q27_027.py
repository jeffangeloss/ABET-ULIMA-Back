"""Pruebas de la consulta de control Q27 de «Trabajos de los alumnos» (spec 027, T866, SC-172 y US-363).

Q27 vive en db/pruebas/pruebas.sql, copiada literal en db/plataforma/neon/controles_neon.sql. Aquí se lee la consulta de ese archivo y se
corre sobre una base desechable con las semillas de tests/cargas_de_prueba.py: da 0 filas con revisiones sanas y una fila, con su
motivo, por cada caso imposible que se siembra a propósito. Su cuenta SQL de evaluados se compara con la función de
abet_carga/trabajos.py (US-363, «la cuenta de la función es la de Q27»). Los códigos son inventados.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

from abet_carga import trabajos

RAIZ = Path(__file__).resolve().parent.parent
PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"
CONTROLES_NEON = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
VARIAS = RAIZ / "db" / "datos" / "varias_secciones_2026_2_inventado.sql"


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


C = _modulo("cargas_de_prueba")


def _q27() -> str:
    """El texto de Q27 entre sus $q$ en pruebas.sql."""
    coincidencia = re.search(r"\('Q27', '[^']*', \$q\$(.*?)\$q\$\)", PRUEBAS_SQL.read_text(encoding="utf-8"), re.S)
    assert coincidencia is not None, "pruebas.sql no trae Q27 en control_cero"
    return coincidencia.group(1)


@pytest.fixture(scope="module")
def base(base_desechable: ModuleType) -> Iterator[tuple[Any, dict[str, int]]]:
    with base_desechable.abierta(datos_2026_2=False, despues=[C.SINTETICOS, base_desechable.DATOS_2026_2, VARIAS]) as base:
        with psycopg.connect(base.conexion) as conexion:
            ids = C.sembrar_trabajos_027(conexion)
            conexion.commit()
        yield base, ids


@pytest.fixture
def dueno(base: tuple[Any, dict[str, int]]) -> Iterator[psycopg.Connection]:
    with psycopg.connect(base[0].conexion) as abierta:
        yield abierta
        abierta.rollback()


def _correr(dueno: psycopg.Connection) -> list[tuple[Any, ...]]:
    return dueno.execute(_q27()).fetchall()


def _revisar(dueno: psycopg.Connection, carga_id: int, *, evaluados: int, cuentas: tuple[int, ...] = (1,),
             plantilla: int | None = None) -> int:
    plantilla_id = plantilla or int(dueno.execute(
        "SELECT plantilla_id FROM abet.plantilla_trabajos WHERE asignatura_id IS NULL AND periodo_id IS NULL").fetchone()[0])
    revision_id = int(dueno.execute(
        "INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_por)"
        " VALUES (%s, %s, %s, 0, 0, false, (SELECT usuario_id FROM acceso.usuario_autorizado"
        " WHERE correo = 'docente410@example.invalid')) RETURNING revision_id", (carga_id, plantilla_id, evaluados)).fetchone()[0])
    for orden in cuentas:
        dueno.execute("INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta) VALUES (%s, %s, %s, 0)",
                      (revision_id, plantilla_id, orden))
    return revision_id


def test_q27_esta_en_pruebas_sql_y_igual_en_controles_neon() -> None:
    q27 = re.sub(r"\s+", " ", _q27()).strip()
    neon = re.search(r"\\echo 'Q27\.[^\n]*\n(.*?)\n\\set q27 :ROW_COUNT\n", CONTROLES_NEON.read_text(encoding="utf-8"), re.S)
    assert neon is not None, "controles_neon.sql no trae Q27 entre su \\echo y su \\set"
    assert re.sub(r"\s+", " ", neon.group(1)).strip() == q27 + ";"
    assert "to_regclass('abet.revision_trabajos')" in CONTROLES_NEON.read_text(encoding="utf-8")


def test_q27_da_0_filas_con_la_base_sembrada_y_con_revisiones_sanas(dueno: psycopg.Connection, base: tuple[Any, dict[str, int]]) -> None:
    assert _correr(dueno) == []
    _revisar(dueno, base[1]["410"], evaluados=11)
    _revisar(dueno, base[1]["412"], evaluados=2)
    assert _correr(dueno) == []


def test_q27_ve_una_revision_cuyos_evaluados_no_son_los_de_su_carga(dueno: psycopg.Connection, base: tuple[Any, dict[str, int]]) -> None:
    for malo in (10, 12, 13):
        _revisar(dueno, base[1]["410"], evaluados=malo)
    filas = _correr(dueno)
    assert [(tabla, motivo) for tabla, _, motivo in filas] == [("revision_trabajos", "REVISION_EVALUADOS_DISTINTOS")] * 3


def test_la_cuenta_de_q27_es_la_de_la_funcion_de_python_en_cada_carga_sembrada(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    """La revisión con exactamente los evaluados de la función no da fila, y con uno más o uno menos sí (US-363)."""
    for carga_id in (base[1]["410"], base[1]["412"]):
        cuenta = len(trabajos.evaluados(dueno, carga_id).filas)
        assert cuenta == trabajos.contar_evaluados(dueno, [carga_id])[carga_id]
        dueno.rollback()
        _revisar(dueno, carga_id, evaluados=cuenta)
        assert _correr(dueno) == [], carga_id
        for otra in (cuenta - 1, cuenta + 1):
            if otra < 1:
                continue
            _revisar(dueno, carga_id, evaluados=otra)
            assert len(_correr(dueno)) == 1, (carga_id, otra)
            dueno.rollback()


def test_q27_no_cuenta_como_evaluado_a_quien_tiene_sin_evidencia_en_todos_sus_pi(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    # La 412 trae tres alumnos aceptados y solo dos son evaluados: con 3 la revisión es imposible, con 2 no.
    _revisar(dueno, base[1]["412"], evaluados=3)
    assert [motivo for _, _, motivo in _correr(dueno)] == ["REVISION_EVALUADOS_DISTINTOS"]


def test_q27_ve_la_revision_de_una_carga_que_no_esta_publicada_ni_reemplazada(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    carga_id = C.publicar(dueno, asignatura="450002", numero="411", pis=C.PIS_027, nombre_archivo="q27_en_curso.xlsx",
                          filas=[C.Fila(2, "99000021", (3, 3, 3))], estado="EN_CURSO", subida_por="docente411@example.invalid")
    _revisar(dueno, carga_id, evaluados=1)
    assert [motivo for _, _, motivo in _correr(dueno)] == ["REVISION_DE_CARGA_NO_PUBLICADA"]
    # Lo que debe pasar: la revisión de una carga REEMPLAZADA es legítima (AD-458) y no da fila.
    dueno.rollback()
    nueva = C.publicar(dueno, asignatura="450002", numero="410", pis=C.PIS_027, nombre_archivo="q27_nueva.xlsx",
                       filas=[C.Fila(2, "99000001", (3, 3, 3))], reemplaza=base[1]["410"])
    assert nueva != base[1]["410"]
    _revisar(dueno, base[1]["410"], evaluados=11)
    assert _correr(dueno) == []


def test_q27_ve_una_pieza_de_la_plantilla_sin_su_cuenta_en_la_revision(dueno: psycopg.Connection, base: tuple[Any, dict[str, int]]) -> None:
    _revisar(dueno, base[1]["410"], evaluados=11, cuentas=())
    assert [motivo for _, _, motivo in _correr(dueno)] == ["REVISION_SIN_CUENTA_DE_PIEZA"]


def test_q27_ve_una_columna_de_alumno_de_grupo_de_nombre_o_de_correo_en_las_cuatro_tablas(dueno: psycopg.Connection) -> None:
    for tabla, columna in (("plantilla_trabajos", "codigo_estudiante"), ("pieza_plantilla", "grupo"),
                           ("revision_trabajos", "nombre_alumno"), ("revision_trabajos_pieza", "correo")):
        dueno.execute(f"ALTER TABLE abet.{tabla} ADD COLUMN {columna} text")
        filas = _correr(dueno)
        assert [(t, m) for t, _, m in filas] == [(tabla, "COLUMNA_DE_ALUMNO")], (tabla, columna)
        dueno.rollback()
    # Las palabras que suma la corrección de la revisión: alumno, archivo y huella, también en las cuatro tablas.
    for tabla, columna in (("plantilla_trabajos", "alumno"), ("pieza_plantilla", "archivo"),
                           ("revision_trabajos", "huella"), ("revision_trabajos_pieza", "huella_archivo")):
        dueno.execute(f"ALTER TABLE abet.{tabla} ADD COLUMN {columna} text")
        filas = _correr(dueno)
        assert [(t, m) for t, _, m in filas] == [(tabla, "COLUMNA_DE_ALUMNO")], (tabla, columna)
        dueno.rollback()
    # Lo que debe pasar: una columna con otro nombre no es de alumno.
    dueno.execute("ALTER TABLE abet.revision_trabajos ADD COLUMN observaciones_internas text")
    assert _correr(dueno) == []
