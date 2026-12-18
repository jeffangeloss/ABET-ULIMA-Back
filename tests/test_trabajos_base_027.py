"""Pruebas de V1_23, las cuatro tablas de «Trabajos de los alumnos» (spec 027, T863, FR-324, AD-457 y US-364).

Comprueban lo que la migración debe dejar y lo que ninguna fila ni el rol de la aplicación pueden hacer: la plantilla general
sembrada, cada CHECK de las cuatro tablas, que el rol abet_app lee las cuatro, inserta solo las dos de revisión por columnas y
nunca actualiza, borra ni vacía, y que ninguna tabla trae una columna de alumno, de grupo ni de texto libre. La base es una copia
desechable del clúster de tests/cluster_desechable.py, nunca localhost:5432.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from psycopg import errors, sql

RAIZ = Path(__file__).resolve().parent.parent
# La base de las pruebas con la 410 de 450002 publicada (11 evaluados), como la de test_r17.py.
DATOS = [RAIZ / "db" / "pruebas" / "datos_sinteticos.sql", RAIZ / "db" / "datos" / "periodo_2026_2_inventado.sql"]
TABLAS = ("plantilla_trabajos", "pieza_plantilla", "revision_trabajos", "revision_trabajos_pieza")
DE_REVISION = ("revision_trabajos", "revision_trabajos_pieza")
CODIGO = "99000001"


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


@pytest.fixture
def aplicacion(base: Any) -> Iterator[psycopg.Connection]:
    with psycopg.connect(base.conexion_app) as conexion:
        yield conexion
        conexion.rollback()


def _uno(conexion: psycopg.Connection, consulta: str, *parametros: object) -> Any:
    fila = conexion.execute(consulta, parametros or None).fetchone()
    assert fila is not None, consulta
    return fila[0]


def _general(dueno: psycopg.Connection) -> int:
    return int(_uno(dueno, "SELECT plantilla_id FROM abet.plantilla_trabajos WHERE asignatura_id IS NULL AND periodo_id IS NULL"))


def _plantilla(dueno: psycopg.Connection, *, asignatura: str | None = "450002", periodo: str | None = "2026-2",
               version: int = 1) -> int:
    return int(_uno(
        dueno,
        "INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)"
        " VALUES ((SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s),"
        " (SELECT periodo_id FROM abet.periodo WHERE codigo = %s), %s) RETURNING plantilla_id",
        asignatura, periodo, version))


def _pieza(dueno: psycopg.Connection, plantilla_id: int, **valores: Any) -> None:
    fila = {"orden": 1, "pieza": "Informe", "rotulo": "Informe final", "tipos": ["pdf"], "obligatoria": True,
            "modo": "ALUMNO", "tope_bytes": None, **valores}
    dueno.execute(
        "INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo, tope_bytes)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (plantilla_id, fila["orden"], fila["pieza"], fila["rotulo"], fila["tipos"], fila["obligatoria"], fila["modo"],
         fila["tope_bytes"]))


def _carga_410(dueno: psycopg.Connection) -> int:
    return int(_uno(
        dueno,
        "SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s ON s.seccion_id = c.seccion_id"
        " JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id WHERE a.codigo = '450002' AND s.numero = '410'"
        " AND c.estado = 'PUBLICADA'"))


def _usuario(dueno: psycopg.Connection) -> int:
    return int(_uno(dueno, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = 'docente410@example.invalid'"))


def _revision(dueno: psycopg.Connection, plantilla_id: int, **valores: Any) -> int:
    fila = {"evaluados": 11, "ligados": 11, "trabajos": 3, "completa": True, **valores}
    return int(_uno(
        dueno,
        "INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_por)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING revision_id",
        _carga_410(dueno), plantilla_id, fila["evaluados"], fila["ligados"], fila["trabajos"], fila["completa"],
        _usuario(dueno)))


def test_la_migracion_siembra_la_plantilla_general_version_1_con_la_unica_pieza_trabajo(dueno: psycopg.Connection) -> None:
    plantillas = dueno.execute("SELECT plantilla_id, asignatura_id, periodo_id, version FROM abet.plantilla_trabajos").fetchall()
    assert [(a, p, v) for _, a, p, v in plantillas] == [(None, None, 1)]
    piezas = dueno.execute(
        "SELECT orden, pieza, rotulo, tipos, obligatoria, modo, tope_bytes FROM abet.pieza_plantilla"
        " WHERE plantilla_id = %s ORDER BY orden", (plantillas[0][0],)).fetchall()
    assert piezas == [
        (1, "Trabajo", "Trabajo", ["pdf", "doc", "docx"], True, "LIBRE", None),
    ]
    # Lo que no debe pasar: ninguna otra plantilla ni revisión viene sembrada.
    assert _uno(dueno, "SELECT count(*) FROM abet.revision_trabajos") == 0
    assert _uno(dueno, "SELECT count(*) FROM abet.revision_trabajos_pieza") == 0


@pytest.mark.parametrize(("valores", "restriccion"), [
    ({"tipos": ["pdf", "exe"]}, "ck_pieza_plantilla_tipos"),
    ({"tipos": []}, "ck_pieza_plantilla_tipos"),
    ({"tipos": ["PDF"]}, "ck_pieza_plantilla_tipos"),
    ({"modo": "EQUIPO"}, "ck_pieza_plantilla_modo"),
    ({"orden": 0}, "ck_pieza_plantilla_orden"),
    ({"orden": 21}, "ck_pieza_plantilla_orden"),
    ({"pieza": "Informe99000001"}, "ck_pieza_plantilla_pieza"),
    ({"pieza": "informe"}, "ck_pieza_plantilla_pieza"),
    ({"pieza": "Rúbrica"}, "ck_pieza_plantilla_pieza"),
    ({"pieza": "Rubrica"}, "ck_pieza_plantilla_pieza"),
    ({"pieza": "RubricaDeMedicion"}, "ck_pieza_plantilla_pieza"),
    ({"pieza": "Rubrica_general"}, "ck_pieza_plantilla_pieza"),
    ({"pieza": "Con espacio"}, "ck_pieza_plantilla_pieza"),
    ({"rotulo": "Informe 99000001"}, "ck_pieza_plantilla_rotulo"),
    ({"rotulo": "   "}, "ck_pieza_plantilla_rotulo"),
    ({"tope_bytes": 0}, "ck_pieza_plantilla_tope"),
])
def test_cada_check_de_pieza_plantilla_rechaza_su_fila(dueno: psycopg.Connection, valores: dict[str, Any],
                                                       restriccion: str) -> None:
    plantilla_id = _plantilla(dueno)
    with pytest.raises(errors.CheckViolation) as falla:
        _pieza(dueno, plantilla_id, **valores)
    assert falla.value.diag.constraint_name == restriccion


def test_una_pieza_valida_con_un_numero_corto_en_el_rotulo_si_entra(dueno: psycopg.Connection) -> None:
    # Lo que debe pasar: siete cifras seguidas no son un código, y el rótulo lleva tildes y espacios.
    plantilla_id = _plantilla(dueno)
    _pieza(dueno, plantilla_id, pieza="PINS2", rotulo="Informe de 1234567 páginas", tipos=["pdf", "docx", "zip"],
           modo="GRUPO", tope_bytes=104857600)
    assert _uno(dueno, "SELECT count(*) FROM abet.pieza_plantilla WHERE plantilla_id = %s", plantilla_id) == 1


def test_una_pieza_no_repite_su_orden_ni_su_nombre_en_la_misma_plantilla(dueno: psycopg.Connection) -> None:
    plantilla_id = _plantilla(dueno)
    _pieza(dueno, plantilla_id)
    with pytest.raises(errors.UniqueViolation):
        _pieza(dueno, plantilla_id, pieza="Otra")
    dueno.rollback()
    plantilla_id = _plantilla(dueno)
    _pieza(dueno, plantilla_id)
    with pytest.raises(errors.UniqueViolation):
        _pieza(dueno, plantilla_id, orden=2)


def test_la_plantilla_de_un_periodo_exige_su_asignatura_y_no_repite_su_version(dueno: psycopg.Connection) -> None:
    with pytest.raises(errors.CheckViolation) as falla:
        _plantilla(dueno, asignatura=None, periodo="2026-2")
    assert falla.value.diag.constraint_name == "ck_plantilla_trabajos_periodo"
    dueno.rollback()
    with pytest.raises(errors.CheckViolation) as falla:
        _plantilla(dueno, version=0)
    assert falla.value.diag.constraint_name == "ck_plantilla_trabajos_version"
    dueno.rollback()
    # Dos plantillas generales de la misma versión chocan aunque sus claves sean NULL, y la versión 2 entra.
    with pytest.raises(errors.UniqueViolation):
        _plantilla(dueno, asignatura=None, periodo=None, version=1)
    dueno.rollback()
    _plantilla(dueno, asignatura="450002", periodo=None, version=1)
    _plantilla(dueno, asignatura="450002", periodo="2026-2", version=1)
    _plantilla(dueno, asignatura="450002", periodo="2026-2", version=2)
    with pytest.raises(errors.UniqueViolation):
        _plantilla(dueno, asignatura="450002", periodo="2026-2", version=2)


@pytest.mark.parametrize(("valores", "restriccion"), [
    ({"evaluados": 0, "ligados": 0, "trabajos": 0, "completa": False}, "ck_revision_trabajos_evaluados"),
    ({"evaluados": 5001, "ligados": 0, "trabajos": 0, "completa": False}, "ck_revision_trabajos_evaluados"),
    ({"ligados": 12, "completa": False}, "ck_revision_trabajos_ligados"),
    ({"ligados": -1, "trabajos": 0, "completa": False}, "ck_revision_trabajos_ligados"),
    ({"trabajos": 12}, "ck_revision_trabajos_trabajos"),
    ({"ligados": 2, "trabajos": 3, "completa": False}, "ck_revision_trabajos_trabajos"),
    ({"ligados": 5, "trabajos": 0, "completa": False}, "ck_revision_trabajos_trabajos"),
    ({"ligados": 0, "trabajos": 1, "completa": False}, "ck_revision_trabajos_trabajos"),
    ({"ligados": 10, "completa": True}, "ck_revision_trabajos_completa"),
])
def test_cada_check_de_revision_trabajos_rechaza_su_fila(dueno: psycopg.Connection, valores: dict[str, Any],
                                                         restriccion: str) -> None:
    with pytest.raises(errors.CheckViolation) as falla:
        _revision(dueno, _general(dueno), **valores)
    assert falla.value.diag.constraint_name == restriccion


def test_una_revision_valida_entra_con_sus_cuentas_por_pieza(dueno: psycopg.Connection) -> None:
    general = _general(dueno)
    # Lo que debe pasar: el avance de cero ligados, el incompleto y el completo.
    _revision(dueno, general, ligados=0, trabajos=0, completa=False)
    _revision(dueno, general, ligados=8, trabajos=2, completa=False)
    revision_id = _revision(dueno, general)
    for orden, cuenta in ((1, 11),):
        dueno.execute("INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta) VALUES (%s, %s, %s, %s)",
                      (revision_id, general, orden, cuenta))
    assert _uno(dueno, "SELECT count(*) FROM abet.revision_trabajos_pieza WHERE revision_id = %s", revision_id) == 1
    assert _uno(dueno, "SELECT guardada_en IS NOT NULL FROM abet.revision_trabajos WHERE revision_id = %s", revision_id)


def test_la_cuenta_de_una_pieza_va_de_0_a_5000_y_la_pieza_es_de_la_plantilla_de_la_revision(dueno: psycopg.Connection) -> None:
    general = _general(dueno)
    revision_id = _revision(dueno, general)
    insertar = ("INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta)"
                " VALUES (%s, %s, %s, %s)")
    for cuenta in (-1, 5001):
        with pytest.raises(errors.CheckViolation) as falla:
            dueno.execute(insertar, (revision_id, general, 1, cuenta))
        assert falla.value.diag.constraint_name == "ck_revision_trabajos_pieza_cuenta"
        dueno.rollback()
    revision_id = _revision(dueno, general)
    # Una pieza que la plantilla no tiene, y una plantilla distinta de la de la revisión.
    with pytest.raises(errors.ForeignKeyViolation):
        dueno.execute(insertar, (revision_id, general, 3, 1))
    dueno.rollback()
    otra = _plantilla(dueno)
    _pieza(dueno, otra)
    revision_id = _revision(dueno, general)
    with pytest.raises(errors.ForeignKeyViolation):
        dueno.execute(insertar, (revision_id, otra, 1, 1))
    dueno.rollback()
    revision_id = _revision(dueno, general)
    dueno.execute(insertar, (revision_id, general, 1, 1))
    with pytest.raises(errors.UniqueViolation):
        dueno.execute(insertar, (revision_id, general, 1, 2))


def test_la_revision_apunta_a_una_carga_a_una_plantilla_y_a_una_cuenta_que_existen(dueno: psycopg.Connection) -> None:
    general = _general(dueno)
    insertar = ("INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_por)"
                " VALUES (%s, %s, 11, 11, 3, true, %s)")
    for argumentos in ((2_000_000, general, _usuario(dueno)), (_carga_410(dueno), 2_000_000, _usuario(dueno)),
                       (_carga_410(dueno), general, 2_000_000)):
        with pytest.raises(errors.ForeignKeyViolation):
            dueno.execute(insertar, argumentos)
        dueno.rollback()


def test_ninguna_columna_de_las_cuatro_tablas_es_de_alumno_de_grupo_ni_de_texto_libre(dueno: psycopg.Connection) -> None:
    columnas = dueno.execute(
        "SELECT table_name, column_name, data_type, character_maximum_length FROM information_schema.columns"
        " WHERE table_schema = 'abet' AND table_name = ANY(%s)", (list(TABLAS),)).fetchall()
    assert {tabla for tabla, *_ in columnas} == set(TABLAS)
    nombres = [nombre for _, nombre, *_ in columnas]
    assert not [n for n in nombres if any(p in n for p in ("estudiante", "codigo", "grupo", "nombre", "correo"))]
    # El único texto libre es el rótulo y la pieza, de 40 y 24 caracteres, sin ocho cifras seguidas (CHECK de arriba).
    textos = {(tabla, nombre): largo for tabla, nombre, tipo, largo in columnas if tipo in ("character varying", "text")}
    assert textos == {("pieza_plantilla", "pieza"): 24, ("pieza_plantilla", "rotulo"): 40, ("pieza_plantilla", "modo"): 6}


def test_el_rol_de_la_aplicacion_lee_las_cuatro_tablas(aplicacion: psycopg.Connection) -> None:
    for tabla in TABLAS:
        aplicacion.execute(sql.SQL("SELECT count(*) FROM abet.{}").format(sql.Identifier(tabla))).fetchone()
    assert _uno(aplicacion, "SELECT count(*) FROM abet.pieza_plantilla") == 1


def test_el_rol_de_la_aplicacion_inserta_una_revision_por_columnas_y_no_escribe_plantillas(
    crear_base_demo: Callable[..., Any],
) -> None:
    # Base propia, porque la prueba confirma sus filas y las demás parten de la base sembrada.
    base_demo = crear_base_demo(datos_2026_2=False, despues=DATOS)
    with psycopg.connect(base_demo.conexion, autocommit=True) as dueno:
        general, carga, usuario = _general(dueno), _carga_410(dueno), _usuario(dueno)
    with psycopg.connect(base_demo.conexion_app, autocommit=True) as aplicacion:
        revision_id = _uno(
            aplicacion,
            "INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_por)"
            " VALUES (%s, %s, 11, 11, 3, true, %s) RETURNING revision_id", carga, general, usuario)
        aplicacion.execute("INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta)"
                           " VALUES (%s, %s, 1, 11)", (revision_id, general))
        # Lo que no debe pasar: ni plantillas ni piezas, ni fijar la fecha de la revisión a mano.
        with pytest.raises(errors.InsufficientPrivilege):
            aplicacion.execute("INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version) VALUES (NULL, NULL, 2)")
        with pytest.raises(errors.InsufficientPrivilege):
            aplicacion.execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                               " VALUES (%s, 3, 'Otra', 'Otra', ARRAY['pdf'], false, 'LIBRE')", (general,))
        with pytest.raises(errors.InsufficientPrivilege):
            aplicacion.execute("INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos,"
                               " completa, guardada_por, guardada_en) VALUES (%s, %s, 11, 11, 3, true, %s, now())",
                               (carga, general, usuario))
        assert _uno(aplicacion, "SELECT count(*) FROM abet.revision_trabajos") == 1


@pytest.mark.parametrize("tabla", TABLAS)
def test_el_rol_de_la_aplicacion_no_actualiza_no_borra_ni_vacia_ninguna_tabla(aplicacion: psycopg.Connection, tabla: str) -> None:
    objeto = sql.Identifier(tabla)
    ordenes = (sql.SQL("UPDATE abet.{} SET creada_en = now()" if tabla == "plantilla_trabajos" else
                       "UPDATE abet.{} SET orden = orden" if tabla in ("pieza_plantilla", "revision_trabajos_pieza") else
                       "UPDATE abet.{} SET evaluados = evaluados").format(objeto),
               sql.SQL("DELETE FROM abet.{}").format(objeto), sql.SQL("TRUNCATE abet.{}").format(objeto))
    for orden in ordenes:
        with pytest.raises(errors.InsufficientPrivilege):
            aplicacion.execute(orden)
        aplicacion.rollback()


def test_los_permisos_del_rol_son_los_de_las_listas_exactas_de_crear_rol_app(dueno: psycopg.Connection, base: Any) -> None:
    rol = base.rol_app
    for tabla in TABLAS:
        assert _uno(dueno, "SELECT has_table_privilege(%s, %s, 'SELECT')", rol, f"abet.{tabla}")
        for permiso in ("UPDATE", "DELETE", "TRUNCATE", "INSERT"):
            assert not _uno(dueno, "SELECT has_table_privilege(%s, %s, %s)", rol, f"abet.{tabla}", permiso), (tabla, permiso)
    columnas = {(tabla, columna) for tabla, columna in dueno.execute(
        "SELECT c.relname, a.attname FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid"
        " JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'abet' AND c.relname = ANY(%s)"
        " AND a.attnum > 0 AND NOT a.attisdropped AND has_column_privilege(%s, c.oid, a.attnum, 'INSERT')",
        (list(DE_REVISION), rol)).fetchall()}
    assert columnas == {
        ("revision_trabajos", "carga_id"), ("revision_trabajos", "plantilla_id"), ("revision_trabajos", "evaluados"),
        ("revision_trabajos", "ligados"), ("revision_trabajos", "trabajos"), ("revision_trabajos", "completa"),
        ("revision_trabajos", "guardada_por"),
        ("revision_trabajos_pieza", "revision_id"), ("revision_trabajos_pieza", "plantilla_id"),
        ("revision_trabajos_pieza", "orden"), ("revision_trabajos_pieza", "cuenta"),
    }
    # Ninguna columna de ninguna de las cuatro tablas se actualiza.
    assert not _uno(dueno, "SELECT count(*) > 0 FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid"
                           " WHERE c.relname = ANY(%s) AND a.attnum > 0 AND has_column_privilege(%s, c.oid, a.attnum, 'UPDATE')",
                    list(TABLAS), rol)
