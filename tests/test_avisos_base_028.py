"""Pruebas de V1_25, las tres tablas de los avisos, y de su consulta de control Q29 (spec 028, T964, FR-354, FR-365, SC-183 y US-391).

Comprueban las columnas exactas de abet.recordatorio, abet.recordatorio_destinatario y abet.fecha_limite_carrera, sus claves, el índice
único por sección y día de Lima, los permisos de cada rol y los tres casos que Q29 vigila. La base nueva y la que viene de V1_24 dan lo
mismo. Las bases son copias desechables del clúster de tests/cluster_desechable.py, nunca localhost:5432. Los esperados van escritos a mano.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from psycopg import errors

RAIZ = Path(__file__).resolve().parent.parent
MIGRACION = RAIZ / "db" / "migration" / "V1_25__avisos.sql"
CALLBACK = RAIZ / "db" / "callbacks" / "afterMigrate__permisos_lectura.sql"
CREAR_ROL = RAIZ / "db" / "plataforma" / "neon" / "crear_rol_app.sql"
ROLES_LECTURA = RAIZ / "db" / "plataforma" / "neon" / "crear_roles_lectura.sql"
CONTROLES_NEON = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"
DATOS = [RAIZ / "db" / "pruebas" / "datos_sinteticos.sql", RAIZ / "db" / "datos" / "periodo_2026_2_inventado.sql"]
HORA = "timestamp with time zone"
COLUMNAS = {
    "recordatorio": [("recordatorio_id", "integer", "NO"), ("seccion_id", "integer", "NO"), ("enviado_por", "integer", "NO"),
                     ("enviado_en", HORA, "NO")],
    "recordatorio_destinatario": [("recordatorio_id", "integer", "NO"), ("usuario_id", "integer", "NO"), ("leido_en", HORA, "YES")],
    "fecha_limite_carrera": [("periodo_id", "smallint", "NO"), ("carrera_id", "smallint", "NO"), ("fecha", "date", "YES"),
                             ("fijada_por", "integer", "NO"), ("fijada_en", HORA, "NO")],
}
INSERTA = {"recordatorio": ["seccion_id", "enviado_por"], "recordatorio_destinatario": ["recordatorio_id", "usuario_id"],
           "fecha_limite_carrera": ["periodo_id", "carrera_id", "fecha", "fijada_por"]}
ACTUALIZA = {"recordatorio": [], "recordatorio_destinatario": ["leido_en"],
             "fecha_limite_carrera": ["fecha", "fijada_por", "fijada_en"]}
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


def _uno(conexion: psycopg.Connection, consulta: str, *parametros: object) -> Any:
    fila = conexion.execute(consulta, parametros or None).fetchone()
    assert fila is not None, consulta
    return fila[0]


def _cuenta(conexion: psycopg.Connection, correo: str) -> int:
    """El usuario_id de una cuenta inventada, que se crea si la base no la trae."""
    conexion.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR') ON CONFLICT DO NOTHING", (correo,))
    return int(_uno(conexion, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", correo))


def _coordinacion(conexion: psycopg.Connection) -> int:
    return _cuenta(conexion, "coordinacion.curso@example.invalid")


def _docente(conexion: psycopg.Connection) -> int:
    return int(_uno(conexion, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = 'docente410@example.invalid'"))


def _seccion(conexion: psycopg.Connection) -> int:
    return int(_uno(conexion, "SELECT s.seccion_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                              " JOIN abet.periodo p USING (periodo_id)"
                              " WHERE a.codigo = '450002' AND s.numero = '410' AND p.codigo = '2026-2'"))


def _recordatorio(conexion: psycopg.Connection, enviado_en: str = "2026-12-10 10:00-05") -> int:
    return int(_uno(conexion, "INSERT INTO abet.recordatorio (seccion_id, enviado_por, enviado_en) VALUES (%s, %s, %s)"
                              " RETURNING recordatorio_id", _seccion(conexion), _coordinacion(conexion), enviado_en))


def _destinatario(conexion: psycopg.Connection, recordatorio: int, usuario: int, leido_en: str | None = None) -> None:
    conexion.execute("INSERT INTO abet.recordatorio_destinatario (recordatorio_id, usuario_id, leido_en) VALUES (%s, %s, %s)",
                     (recordatorio, usuario, leido_en))


def _q29() -> str:
    """El texto de Q29 entre sus $q$ en pruebas.sql."""
    coincidencia = re.search(r"\('Q29', '[^']*', \$q\$(.*?)\$q\$\)", PRUEBAS_SQL.read_text(encoding="utf-8"), re.S)
    assert coincidencia is not None, "pruebas.sql no trae Q29 en control_cero"
    return coincidencia.group(1)


# Tablas, claves e índices


@pytest.mark.parametrize("tabla", COLUMNAS)
def test_cada_tabla_trae_solo_las_columnas_del_diseno_y_ningun_texto(dueno: psycopg.Connection, tabla: str) -> None:
    columnas = dueno.execute("SELECT column_name, data_type, is_nullable FROM information_schema.columns"
                             " WHERE table_schema = 'abet' AND table_name = %s ORDER BY ordinal_position", (tabla,)).fetchall()
    assert columnas == COLUMNAS[tabla]
    # Lo que no debe pasar: un comentario que falta, o una fila que la migración siembra.
    assert dueno.execute("SELECT attname FROM pg_attribute WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped"
                         " AND col_description(attrelid, attnum) IS NULL", (f"abet.{tabla}",)).fetchall() == []
    assert "spec 028" in _uno(dueno, "SELECT obj_description(%s::regclass, 'pg_class')", f"abet.{tabla}")
    assert _uno(dueno, f"SELECT count(*) FROM abet.{tabla}") == 0


def test_las_claves_foraneas_y_los_indices_son_los_del_diseno(dueno: psycopg.Connection) -> None:
    foraneas = dueno.execute(
        "SELECT conrelid::regclass::text, confrelid::regclass::text FROM pg_constraint WHERE contype = 'f'"
        " AND conrelid = ANY(ARRAY['abet.recordatorio', 'abet.recordatorio_destinatario', 'abet.fecha_limite_carrera']::regclass[])"
        " ORDER BY 1, 2").fetchall()
    assert foraneas == [
        ("abet.fecha_limite_carrera", "abet.carrera"), ("abet.fecha_limite_carrera", "abet.periodo"),
        ("abet.fecha_limite_carrera", "acceso.usuario_autorizado"),
        ("abet.recordatorio", "abet.seccion"), ("abet.recordatorio", "acceso.usuario_autorizado"),
        ("abet.recordatorio_destinatario", "abet.recordatorio"), ("abet.recordatorio_destinatario", "acceso.usuario_autorizado")]
    indices = dict(dueno.execute("SELECT indexname, indexdef FROM pg_indexes WHERE schemaname = 'abet' AND tablename = ANY(%s)",
                                 (list(COLUMNAS),)).fetchall())
    assert sorted(indices) == ["ix_recordatorio_destinatario_usuario", "pk_fecha_limite_carrera", "pk_recordatorio",
                               "pk_recordatorio_destinatario", "uq_recordatorio_seccion_dia"]
    assert indices["uq_recordatorio_seccion_dia"].startswith("CREATE UNIQUE INDEX")
    assert "America/Lima" in indices["uq_recordatorio_seccion_dia"]


def test_una_seccion_admite_un_recordatorio_por_dia_de_lima(dueno: psycopg.Connection) -> None:
    # 23:59 y 00:01 de Lima son dos días en Lima y el mismo día en UTC, así que entran los dos.
    _recordatorio(dueno, "2026-12-10 23:59-05")
    _recordatorio(dueno, "2026-12-11 00:01-05")
    # 18:00 y 20:00 de Lima son un solo día en Lima y dos en UTC, así que el segundo no entra.
    _recordatorio(dueno, "2026-12-14 18:00-05")
    with pytest.raises(errors.UniqueViolation) as falla:
        _recordatorio(dueno, "2026-12-14 20:00-05")
    assert falla.value.diag.constraint_name == "uq_recordatorio_seccion_dia"


def test_el_dia_del_indice_no_depende_de_la_zona_de_la_sesion(dueno: psycopg.Connection) -> None:
    dueno.execute("SET LOCAL TimeZone = 'Asia/Tokyo'")
    _recordatorio(dueno, "2026-12-14 18:00-05")
    dueno.execute("SET LOCAL TimeZone = 'UTC'")
    with pytest.raises(errors.UniqueViolation):
        _recordatorio(dueno, "2026-12-14 20:00-05")


def test_la_fecha_admite_nulo_y_hay_una_por_carrera_y_periodo(dueno: psycopg.Connection) -> None:
    fijar = ("INSERT INTO abet.fecha_limite_carrera (periodo_id, carrera_id, fecha, fijada_por)"
             " SELECT p.periodo_id, c.carrera_id, %s, %s FROM abet.periodo p, abet.carrera c WHERE p.codigo = '2026-2' AND c.codigo = 'AMB'")
    dueno.execute(fijar, (None, _coordinacion(dueno)))
    assert _uno(dueno, "SELECT fecha IS NULL AND fijada_en = now() FROM abet.fecha_limite_carrera")
    with pytest.raises(errors.UniqueViolation):
        dueno.execute(fijar, ("2026-12-18", _coordinacion(dueno)))


def test_la_migracion_es_solo_ddl(dueno: psycopg.Connection) -> None:
    texto = MIGRACION.read_text(encoding="utf-8")
    cuerpo = re.sub(r"'[^']*'", "''", "\n".join(linea for linea in texto.splitlines() if not linea.lstrip().startswith("--"))).upper()
    assert not re.search(r"\b(INSERT|UPDATE|DELETE|TRUNCATE|DROP|GRANT)\b", cuerpo)
    assert texto.startswith("-- V1_25") and "spec 028" in texto.splitlines()[0]


# Permisos


@pytest.mark.parametrize("tabla", COLUMNAS)
def test_los_permisos_de_la_aplicacion_son_los_de_la_lista_exacta(dueno: psycopg.Connection, base: Any, tabla: str) -> None:
    completa = f"abet.{tabla}"
    assert _uno(dueno, "SELECT has_table_privilege(%s, %s, 'SELECT')", base.rol_app, completa)
    for permiso in ("INSERT", "UPDATE", "DELETE", "TRUNCATE", "REFERENCES", "TRIGGER"):
        assert not _uno(dueno, "SELECT has_table_privilege(%s, %s, %s)", base.rol_app, completa, permiso), permiso
    for permiso, esperadas in (("INSERT", INSERTA[tabla]), ("UPDATE", ACTUALIZA[tabla])):
        columnas = dueno.execute("SELECT attname FROM pg_attribute WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped"
                                 " AND has_column_privilege(%s, attrelid, attnum, %s) ORDER BY attnum",
                                 (completa, base.rol_app, permiso)).fetchall()
        assert [c for (c,) in columnas] == esperadas, permiso


def _exigir_lectura(base_desechable: ModuleType, base: Any) -> None:
    with psycopg.connect(base.conexion) as dueno:
        for tabla in COLUMNAS:
            assert [_uno(dueno, "SELECT has_any_column_privilege(%s, %s, 'SELECT')", rol, f"abet.{tabla}")
                    for rol in ("abet_lectura", "powerbi_lectura", "abet_respaldo")] == [False, False, True], tabla
            for permiso in ("INSERT", "UPDATE"):
                assert not _uno(dueno, "SELECT has_any_column_privilege('abet_respaldo', %s, %s)", f"abet.{tabla}", permiso)


def test_una_base_que_viene_de_v1_24_queda_igual_que_una_nueva(base_desechable: ModuleType, base: Any) -> None:
    columnas_e_indices = (
        "SELECT table_name, column_name, data_type, column_default, is_nullable FROM information_schema.columns"
        " WHERE table_schema = 'abet' AND table_name = ANY(%s) ORDER BY 1, ordinal_position",
        "SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname = 'abet' AND tablename = ANY(%s) ORDER BY 1, 2")
    with base_desechable.abierta(hasta=(1, 24)) as anterior:
        # Antes de V1_25, la base corre sus controles sin Q29 y el rol de la aplicación no pide las tablas que faltan.
        lineas = base_desechable._psql(anterior.nombre, "-f", str(CONTROLES_NEON)).splitlines()
        assert RESULTADO.format("Q28") in lineas
        assert "Q29 espera a V1_25 (spec 028), que esta base todavía no tiene." in lineas
        assert not any(linea.startswith("Q29.") for linea in lineas)
        base_desechable._psql(anterior.nombre, "-f", str(ROLES_LECTURA))
        # El orden del despliegue, que es la migración con su callback y después los permisos de la aplicación.
        base_desechable._psql(anterior.nombre, "-1", "-f", str(MIGRACION))
        base_desechable._psql(anterior.nombre, "-f", str(CALLBACK))
        _exigir_lectura(base_desechable, anterior)
        base_desechable._psql(anterior.nombre, "-v", f"rol_app={anterior.rol_app}", "-f", str(CREAR_ROL))
        assert RESULTADO.format("Q29") in base_desechable._psql(anterior.nombre, "-f", str(CONTROLES_NEON)).splitlines()
        with psycopg.connect(anterior.conexion) as una, psycopg.connect(base.conexion) as otra:
            for consulta in columnas_e_indices:
                assert una.execute(consulta, (list(COLUMNAS),)).fetchall() == otra.execute(consulta, (list(COLUMNAS),)).fetchall()


@pytest.mark.parametrize("permiso", ["DELETE ON abet.recordatorio", "UPDATE (seccion_id) ON abet.recordatorio",
                                     "INSERT (enviado_en) ON abet.recordatorio",
                                     "INSERT (leido_en) ON abet.recordatorio_destinatario"])
def test_repetir_crear_rol_app_quita_un_permiso_de_mas(base_desechable: ModuleType, base: Any, permiso: str) -> None:
    orden, tabla = permiso.split(" ON ")
    tipo, columna = (re.match(r"(\w+)(?: \((\w+)\))?$", orden) or pytest.fail(orden)).groups()
    mirar = ("SELECT has_column_privilege(%s, %s, %s, %s)", base.rol_app, tabla, columna, tipo) if columna else (
        "SELECT has_table_privilege(%s, %s, %s)", base.rol_app, tabla, tipo)
    with psycopg.connect(base.conexion, autocommit=True) as dueno:
        dueno.execute(f"GRANT {permiso} TO {base.rol_app}")
        assert _uno(dueno, *mirar)
        base_desechable._psql(base.nombre, "-v", f"rol_app={base.rol_app}", "-f", str(CREAR_ROL))
        assert not _uno(dueno, *mirar)


# Q29


def test_q29_esta_en_pruebas_sql_y_igual_en_controles_neon() -> None:
    texto = CONTROLES_NEON.read_text(encoding="utf-8")
    neon = re.search(r"\\echo 'Q29\.[^\n]*\n(.*?)\n\\set q29 :ROW_COUNT\n", texto, re.S)
    assert neon is not None, "controles_neon.sql no trae Q29 entre su \\echo y su \\set"
    assert re.sub(r"\s+", " ", neon.group(1)).strip() == re.sub(r"\s+", " ", _q29()).strip() + ";"


def test_q29_da_0_filas_con_recordatorios_sanos_y_tras_un_relevo(dueno: psycopg.Connection) -> None:
    assert dueno.execute(_q29()).fetchall() == []
    docente = _docente(dueno)
    _destinatario(dueno, _recordatorio(dueno), docente)
    # Leído en el mismo instante del envío o después.
    _destinatario(dueno, _recordatorio(dueno, "2026-12-11 10:00-05"), docente, "2026-12-11 10:00-05")
    _destinatario(dueno, _recordatorio(dueno, "2026-12-14 10:00-05"), docente, "2026-12-15 08:00-05")
    assert dueno.execute(_q29()).fetchall() == []
    # El profesor deja la sección y la coordinación pierde su alcance, y los avisos ya enviados siguen siendo válidos.
    dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id = %s", (docente,))
    dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (_coordinacion(dueno),))
    dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id = %s", (docente,))
    assert dueno.execute(_q29()).fetchall() == []


def test_q29_da_una_fila_por_cada_siembra_a_proposito_sin_datos_de_personas(dueno: psycopg.Connection) -> None:
    docente, coordinacion = _docente(dueno), _coordinacion(dueno)
    sano, vacio, propio, adelantado = (_recordatorio(dueno, f"2026-12-{dia} 10:00-05") for dia in (10, 11, 14, 15))
    _destinatario(dueno, sano, docente, "2026-12-10 11:00-05")
    _destinatario(dueno, propio, docente)
    _destinatario(dueno, propio, coordinacion)
    _destinatario(dueno, adelantado, docente, "2026-12-15 09:59-05")
    assert sorted(dueno.execute(_q29()).fetchall()) == sorted([
        ("recordatorio", vacio, "RECORDATORIO_SIN_DESTINATARIO"),
        ("recordatorio_destinatario", propio, "RECORDATORIO_A_QUIEN_LO_ENVIA"),
        ("recordatorio_destinatario", adelantado, "LEIDO_ANTES_DEL_ENVIO")])
