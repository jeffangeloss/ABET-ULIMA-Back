"""Pruebas de V1_25, las tres tablas de los avisos, y de su consulta de control Q29 (spec 028, T964, FR-354, FR-365, SC-183 y US-391).

Comprueban las columnas exactas de abet.recordatorio, abet.recordatorio_destinatario y abet.fecha_limite_carrera, sus claves, el índice
único por sección y día de Lima, los permisos de cada rol y los tres casos que Q29 vigila. La base nueva y la que viene de V1_24 dan lo
mismo. Las bases son copias desechables del clúster de tests/cluster_desechable.py, nunca localhost:5432. Los esperados van escritos a mano.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from psycopg import errors


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


B = _modulo("base_028_de_prueba")
base, dueno, uno = B.base, B.dueno, B.uno
MIGRACION = B.RAIZ / "db" / "migration" / "V1_25__avisos.sql"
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


def _cuenta(conexion: psycopg.Connection, correo: str) -> int:
    """El usuario_id de una cuenta inventada, que se crea si la base no la trae."""
    conexion.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR') ON CONFLICT DO NOTHING", (correo,))
    return int(uno(conexion, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", correo))


def _coordinacion(conexion: psycopg.Connection) -> int:
    return _cuenta(conexion, "coordinacion.curso@example.invalid")


def _docente(conexion: psycopg.Connection) -> int:
    return int(uno(conexion, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = 'docente410@example.invalid'"))


def _seccion(conexion: psycopg.Connection) -> int:
    return int(uno(conexion, "SELECT s.seccion_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                             " JOIN abet.periodo p USING (periodo_id)"
                             " WHERE a.codigo = '450002' AND s.numero = '410' AND p.codigo = '2026-2'"))


def _recordatorio(conexion: psycopg.Connection, enviado_en: str = "2026-12-10 10:00-05") -> int:
    return int(uno(conexion, "INSERT INTO abet.recordatorio (seccion_id, enviado_por, enviado_en) VALUES (%s, %s, %s)"
                             " RETURNING recordatorio_id", _seccion(conexion), _coordinacion(conexion), enviado_en))


def _destinatario(conexion: psycopg.Connection, recordatorio: int, usuario: int, leido_en: str | None = None) -> None:
    conexion.execute("INSERT INTO abet.recordatorio_destinatario (recordatorio_id, usuario_id, leido_en) VALUES (%s, %s, %s)",
                     (recordatorio, usuario, leido_en))


# Tablas, claves e índices


@pytest.mark.parametrize("tabla", COLUMNAS)
def test_cada_tabla_trae_solo_las_columnas_del_diseno_y_ningun_texto(dueno: psycopg.Connection, tabla: str) -> None:
    B.exigir_columnas(dueno, f"abet.{tabla}", COLUMNAS[tabla])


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
    assert uno(dueno, "SELECT fecha IS NULL AND fijada_en = now() FROM abet.fecha_limite_carrera")
    with pytest.raises(errors.UniqueViolation):
        dueno.execute(fijar, ("2026-12-18", _coordinacion(dueno)))


def test_la_migracion_es_solo_ddl() -> None:
    B.exigir_solo_ddl(MIGRACION, "V1_25")


# Permisos


@pytest.mark.parametrize("tabla", COLUMNAS)
def test_los_permisos_de_la_aplicacion_son_los_de_la_lista_exacta(dueno: psycopg.Connection, base: Any, tabla: str) -> None:
    B.exigir_permisos_de_la_aplicacion(dueno, base.rol_app, f"abet.{tabla}", INSERTA[tabla], ACTUALIZA[tabla])


def test_una_base_que_viene_de_v1_24_queda_igual_que_una_nueva(base_desechable: ModuleType, base: Any) -> None:
    columnas_e_indices = (
        "SELECT table_name, column_name, data_type, column_default, is_nullable FROM information_schema.columns"
        " WHERE table_schema = 'abet' AND table_name = ANY(%s) ORDER BY 1, ordinal_position",
        "SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname = 'abet' AND tablename = ANY(%s) ORDER BY 1, 2")
    with base_desechable.abierta(hasta=(1, 24)) as anterior:
        # Antes de V1_25, la base corre sus controles sin Q29 y el rol de la aplicación no pide las tablas que faltan.
        lineas = base_desechable._psql(anterior.nombre, "-f", str(B.CONTROLES_NEON)).splitlines()
        assert B.RESULTADO.format("Q28") in lineas
        assert "Q29 espera a V1_25 (spec 028), que esta base todavía no tiene." in lineas
        assert not any(linea.startswith("Q29.") for linea in lineas)
        base_desechable._psql(anterior.nombre, "-f", str(B.ROLES_LECTURA))
        # El orden del despliegue, que es la migración con su callback y después los permisos de la aplicación.
        base_desechable._psql(anterior.nombre, "-1", "-f", str(MIGRACION))
        base_desechable._psql(anterior.nombre, "-f", str(B.CALLBACK))
        B.exigir_lectura(anterior, [f"abet.{tabla}" for tabla in COLUMNAS])
        base_desechable._psql(anterior.nombre, "-v", f"rol_app={anterior.rol_app}", "-f", str(B.CREAR_ROL))
        assert B.RESULTADO.format("Q29") in base_desechable._psql(anterior.nombre, "-f", str(B.CONTROLES_NEON)).splitlines()
        with psycopg.connect(anterior.conexion) as una, psycopg.connect(base.conexion) as otra:
            for consulta in columnas_e_indices:
                assert una.execute(consulta, (list(COLUMNAS),)).fetchall() == otra.execute(consulta, (list(COLUMNAS),)).fetchall()


@pytest.mark.parametrize("permiso", ["DELETE ON abet.recordatorio", "UPDATE (seccion_id) ON abet.recordatorio",
                                     "INSERT (enviado_en) ON abet.recordatorio",
                                     "INSERT (leido_en) ON abet.recordatorio_destinatario"])
def test_repetir_crear_rol_app_quita_un_permiso_de_mas(base_desechable: ModuleType, base: Any, permiso: str) -> None:
    B.exigir_que_se_quita(base_desechable, base, permiso)


# Q29


def test_q29_esta_en_pruebas_sql_y_igual_en_controles_neon() -> None:
    B.exigir_copia_en_neon("29")


def test_q29_da_0_filas_con_recordatorios_sanos_y_tras_un_relevo(dueno: psycopg.Connection) -> None:
    assert dueno.execute(B.consulta_de_control("29")).fetchall() == []
    docente = _docente(dueno)
    _destinatario(dueno, _recordatorio(dueno), docente)
    # Leído en el mismo instante del envío o después.
    _destinatario(dueno, _recordatorio(dueno, "2026-12-11 10:00-05"), docente, "2026-12-11 10:00-05")
    _destinatario(dueno, _recordatorio(dueno, "2026-12-14 10:00-05"), docente, "2026-12-15 08:00-05")
    assert dueno.execute(B.consulta_de_control("29")).fetchall() == []
    # El profesor deja la sección y la coordinación pierde su alcance, y los avisos ya enviados siguen siendo válidos.
    dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id = %s", (docente,))
    dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (_coordinacion(dueno),))
    dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id = %s", (docente,))
    assert dueno.execute(B.consulta_de_control("29")).fetchall() == []


def test_q29_da_una_fila_por_cada_siembra_a_proposito_sin_datos_de_personas(dueno: psycopg.Connection) -> None:
    docente, coordinacion = _docente(dueno), _coordinacion(dueno)
    sano, vacio, propio, adelantado = (_recordatorio(dueno, f"2026-12-{dia} 10:00-05") for dia in (10, 11, 14, 15))
    _destinatario(dueno, sano, docente, "2026-12-10 11:00-05")
    _destinatario(dueno, propio, docente)
    _destinatario(dueno, propio, coordinacion)
    _destinatario(dueno, adelantado, docente, "2026-12-15 09:59-05")
    assert sorted(dueno.execute(B.consulta_de_control("29")).fetchall()) == sorted([
        ("recordatorio", vacio, "RECORDATORIO_SIN_DESTINATARIO"),
        ("recordatorio_destinatario", propio, "RECORDATORIO_A_QUIEN_LO_ENVIA"),
        ("recordatorio_destinatario", adelantado, "LEIDO_ANTES_DEL_ENVIO")])
