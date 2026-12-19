"""Pruebas de la consulta de control Q28 del registro de descargas (spec 025, T720, FR-302, SC-182 y US-335).

Q28 vive en db/pruebas/pruebas.sql, copiada literal en db/plataforma/neon/controles_neon.sql. Aquí se lee la consulta de ese archivo y se
corre sobre una base desechable: da 0 filas con descargas sanas y una fila, con su motivo, por cada descarga cuyo documento no apunta a
una sola declaración de su tipo. Como el CHECK de V1_24 impide esas filas, la prueba lo quita dentro de una transacción que se deshace.
Los esperados van escritos a mano.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

RAIZ = Path(__file__).resolve().parent.parent
PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"
CONTROLES_NEON = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
DATOS = [RAIZ / "db" / "pruebas" / "datos_sinteticos.sql", RAIZ / "db" / "datos" / "periodo_2026_2_inventado.sql"]


def _q28() -> str:
    """El texto de Q28 entre sus $q$ en pruebas.sql."""
    coincidencia = re.search(r"\('Q28', '[^']*', \$q\$(.*?)\$q\$\)", PRUEBAS_SQL.read_text(encoding="utf-8"), re.S)
    assert coincidencia is not None, "pruebas.sql no trae Q28 en control_cero"
    return coincidencia.group(1)


@pytest.fixture(scope="module")
def base(base_desechable: ModuleType) -> Iterator[Any]:
    with base_desechable.abierta(datos_2026_2=False, despues=DATOS) as base:
        yield base


@pytest.fixture
def dueno(base: Any) -> Iterator[psycopg.Connection]:
    with psycopg.connect(base.conexion) as abierta:
        yield abierta
        abierta.rollback()


def _correr(dueno: psycopg.Connection) -> list[tuple[Any, ...]]:
    return dueno.execute(_q28()).fetchall()


def _declaraciones(dueno: psycopg.Connection) -> tuple[int, int, int]:
    """(usuario, declaración del R-17, declaración del R-18), con datos inventados."""
    usuario = int(dueno.execute("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = 'docente410@example.invalid'").fetchone()[0])
    carga = int(dueno.execute(
        "SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s ON s.seccion_id = c.seccion_id"
        " JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id WHERE a.codigo = '450002' AND s.numero = '410'"
        " AND c.estado = 'PUBLICADA'").fetchone()[0])
    dueno.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)", (carga, usuario))
    r17 = int(dueno.execute("INSERT INTO abet.mejora_declaracion (carga_id, version_borrador, declarada_por) VALUES (%s, 1, %s)"
                            " RETURNING declaracion_id", (carga, usuario)).fetchone()[0])
    r18 = int(dueno.execute(
        "INSERT INTO abet.r18_declaracion (periodo_id, asignatura_id, version_borrador, declarada_por)"
        " SELECT pe.periodo_id, a.asignatura_id, 1, %s FROM abet.periodo pe, abet.asignatura a"
        " WHERE pe.codigo = '2026-2' AND a.codigo = '450002' RETURNING declaracion_id", (usuario,)).fetchone()[0])
    return usuario, r17, r18


def _sin_el_check(dueno: psycopg.Connection) -> None:
    dueno.execute("ALTER TABLE abet.descarga DROP CONSTRAINT ck_descarga_una_declaracion")
    dueno.execute("ALTER TABLE abet.descarga DROP CONSTRAINT ck_descarga_documento")


def _insertar(dueno: psycopg.Connection, usuario: int, documento: str, r17: int | None, r18: int | None) -> int:
    return int(dueno.execute(
        "INSERT INTO abet.descarga (usuario_id, documento, declaracion_r17_id, declaracion_r18_id) VALUES (%s, %s, %s, %s)"
        " RETURNING descarga_id", (usuario, documento, r17, r18)).fetchone()[0])


def test_q28_esta_en_pruebas_sql_y_igual_en_controles_neon() -> None:
    q28 = re.sub(r"\s+", " ", _q28()).strip()
    texto = CONTROLES_NEON.read_text(encoding="utf-8")
    neon = re.search(r"\\echo 'Q28\.[^\n]*\n(.*?)\n\\set q28 :ROW_COUNT\n", texto, re.S)
    assert neon is not None, "controles_neon.sql no trae Q28 entre su \\echo y su \\set"
    assert re.sub(r"\s+", " ", neon.group(1)).strip() == q28 + ";"
    assert "to_regclass('abet.descarga')" in texto
    assert "Q28 espera a V1_24" in texto
    # Lo que no debe pasar: la línea de RESULTADO de V1_24 no reemplaza a las de las bases anteriores.
    lineas = [linea.strip() for linea in texto.splitlines() if "RESULTADO:" in linea]
    assert "\\echo 'RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q28 devuelven 0 filas.'" in lineas
    assert "\\echo 'RESULTADO: Q01 a Q14, Q16 a Q24, Q26 y Q27 devuelven 0 filas.'" in lineas
    assert "\\echo 'RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 devuelven 0 filas.'" in lineas


def test_q28_da_0_filas_con_la_base_sembrada_y_con_descargas_sanas(dueno: psycopg.Connection) -> None:
    assert _correr(dueno) == []
    usuario, r17, r18 = _declaraciones(dueno)
    _insertar(dueno, usuario, "R17", r17, None)
    _insertar(dueno, usuario, "R18", None, r18)
    assert _correr(dueno) == []


def test_q28_ve_cada_descarga_cuyo_documento_no_apunta_a_una_sola_declaracion_de_su_tipo(dueno: psycopg.Connection) -> None:
    usuario, r17, r18 = _declaraciones(dueno)
    _sin_el_check(dueno)
    sana = _insertar(dueno, usuario, "R17", r17, None)
    rotas = [_insertar(dueno, usuario, "R17", None, r18),      # un R17 que apunta a una declaración del R-18
             _insertar(dueno, usuario, "R17", r17, r18),       # un R17 con las dos
             _insertar(dueno, usuario, "R17", None, None),     # un R17 sin declaración
             _insertar(dueno, usuario, "R18", r17, None),      # un R18 que apunta a una declaración del R-17
             _insertar(dueno, usuario, "R18", r17, r18),       # un R18 con las dos
             _insertar(dueno, usuario, "R18", None, None),     # un R18 sin declaración
             _insertar(dueno, usuario, "R19", r17, None)]      # un documento que no existe
    filas = _correr(dueno)
    assert sorted((tabla, identificador, motivo) for tabla, identificador, motivo in filas) == sorted(
        ("descarga", d, "DESCARGA_SIN_SU_DECLARACION") for d in rotas)
    assert sana not in [identificador for _, identificador, _ in filas]
    # Lo que no debe devolver: ningún código, correo ni nombre, solo la tabla, el identificador y el motivo.
    assert all(len(fila) == 3 and not any(isinstance(valor, str) and "@" in valor for valor in fila) for fila in filas)
