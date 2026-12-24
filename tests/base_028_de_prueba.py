"""Lo que comparten las pruebas de base de la spec 028, test_avisos_base_028.py (V1_25 y Q29) y test_mensajes_base_028.py (V1_26 y Q30).

Las bases son copias desechables del clúster de tests/cluster_desechable.py, nunca localhost:5432. Los esperados de cada migración
quedan escritos a mano en su archivo.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

RAIZ = Path(__file__).resolve().parent.parent
CALLBACK = RAIZ / "db" / "callbacks" / "afterMigrate__permisos_lectura.sql"
CREAR_ROL = RAIZ / "db" / "plataforma" / "neon" / "crear_rol_app.sql"
ROLES_LECTURA = RAIZ / "db" / "plataforma" / "neon" / "crear_roles_lectura.sql"
CONTROLES_NEON = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"
DATOS = [RAIZ / "db" / "pruebas" / "datos_sinteticos.sql", RAIZ / "db" / "datos" / "periodo_2026_2_inventado.sql"]
RESULTADO = "RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a {} devuelven 0 filas."


@pytest.fixture(scope="module")
def base(base_desechable: ModuleType) -> Iterator[Any]:
    with base_desechable.abierta(datos_2026_2=False, despues=DATOS) as base:
        yield base


@pytest.fixture
def dueno(base: Any) -> Iterator[psycopg.Connection]:
    """Conexión del dueño dentro de una transacción que se deshace, para que cada prueba parta de la base sembrada."""
    with psycopg.connect(base.conexion) as conexion:
        yield conexion
        conexion.rollback()


def uno(conexion: psycopg.Connection, consulta: str, *parametros: object) -> Any:
    fila = conexion.execute(consulta, parametros or None).fetchone()
    assert fila is not None, consulta
    return fila[0]


def exigir_solo_ddl(migracion: Path, version: str) -> None:
    texto = migracion.read_text(encoding="utf-8")
    cuerpo = re.sub(r"'[^']*'", "''", "\n".join(linea for linea in texto.splitlines() if not linea.lstrip().startswith("--"))).upper()
    assert not re.search(r"\b(INSERT|UPDATE|DELETE|TRUNCATE|DROP|GRANT)\b", cuerpo)
    assert texto.startswith(f"-- {version}") and "spec 028" in texto.splitlines()[0]


def exigir_columnas(dueno: psycopg.Connection, tabla: str, esperadas: list[tuple[str, str, str]]) -> None:
    """Las columnas exactas de `esquema.tabla`, todas comentadas, y ninguna fila sembrada por la migración."""
    columnas = dueno.execute("SELECT column_name, data_type, is_nullable FROM information_schema.columns"
                             " WHERE table_schema = %s AND table_name = %s ORDER BY ordinal_position", tabla.split(".")).fetchall()
    assert columnas == esperadas
    assert dueno.execute("SELECT attname FROM pg_attribute WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped"
                         " AND col_description(attrelid, attnum) IS NULL", (tabla,)).fetchall() == []
    assert "spec 028" in uno(dueno, "SELECT obj_description(%s::regclass, 'pg_class')", tabla)
    assert uno(dueno, f"SELECT count(*) FROM {tabla}") == 0


def exigir_permisos_de_la_aplicacion(dueno: psycopg.Connection, rol: str, tabla: str, inserta: list[str], actualiza: list[str]) -> None:
    assert uno(dueno, "SELECT has_table_privilege(%s, %s, 'SELECT')", rol, tabla)
    for permiso in ("INSERT", "UPDATE", "DELETE", "TRUNCATE", "REFERENCES", "TRIGGER"):
        assert not uno(dueno, "SELECT has_table_privilege(%s, %s, %s)", rol, tabla, permiso), permiso
    for permiso, esperadas in (("INSERT", inserta), ("UPDATE", actualiza)):
        columnas = dueno.execute("SELECT attname FROM pg_attribute WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped"
                                 " AND has_column_privilege(%s, attrelid, attnum, %s) ORDER BY attnum", (tabla, rol, permiso)).fetchall()
        assert [c for (c,) in columnas] == esperadas, permiso


def exigir_lectura(base: Any, tablas: Iterable[str]) -> None:
    """Los roles de los reportes no leen las tablas, y el del respaldo las lee sin escribir en ellas."""
    with psycopg.connect(base.conexion) as dueno:
        for tabla in tablas:
            assert [uno(dueno, "SELECT has_any_column_privilege(%s, %s, 'SELECT')", rol, tabla)
                    for rol in ("abet_lectura", "powerbi_lectura", "abet_respaldo")] == [False, False, True], tabla
            for permiso in ("INSERT", "UPDATE"):
                assert not uno(dueno, "SELECT has_any_column_privilege('abet_respaldo', %s, %s)", tabla, permiso)


def exigir_que_se_quita(base_desechable: ModuleType, base: Any, permiso: str) -> None:
    """Un permiso de más, dado a mano, desaparece al repetir crear_rol_app.sql."""
    orden, tabla = permiso.split(" ON ")
    tipo, columna = (re.match(r"(\w+)(?: \((\w+)\))?$", orden) or pytest.fail(orden)).groups()
    mirar = ("SELECT has_column_privilege(%s, %s, %s, %s)", base.rol_app, tabla, columna, tipo) if columna else (
        "SELECT has_table_privilege(%s, %s, %s)", base.rol_app, tabla, tipo)
    with psycopg.connect(base.conexion, autocommit=True) as dueno:
        dueno.execute(f"GRANT {permiso} TO {base.rol_app}")
        assert uno(dueno, *mirar)
        base_desechable._psql(base.nombre, "-v", f"rol_app={base.rol_app}", "-f", str(CREAR_ROL))
        assert not uno(dueno, *mirar)


def consulta_de_control(numero: str) -> str:
    """El texto de una consulta de control entre sus $q$ en pruebas.sql."""
    coincidencia = re.search(rf"\('Q{numero}', '[^']*', \$q\$(.*?)\$q\$\)", PRUEBAS_SQL.read_text(encoding="utf-8"), re.S)
    assert coincidencia is not None, f"pruebas.sql no trae Q{numero} en control_cero"
    return coincidencia.group(1)


def exigir_copia_en_neon(numero: str) -> None:
    texto = CONTROLES_NEON.read_text(encoding="utf-8")
    neon = re.search(rf"\\echo 'Q{numero}\.[^\n]*\n(.*?)\n\\set q{numero} :ROW_COUNT\n", texto, re.S)
    assert neon is not None, f"controles_neon.sql no trae Q{numero} entre su \\echo y su \\set"
    assert re.sub(r"\s+", " ", neon.group(1)).strip() == re.sub(r"\s+", " ", consulta_de_control(numero)).strip() + ";"
