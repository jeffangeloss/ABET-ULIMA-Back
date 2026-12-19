"""Pruebas de V1_24, la tabla abet.descarga del registro de descargas (spec 025, T720, FR-302, AD-425, US-335 y US-336).

Comprueban lo que la migración debe dejar y lo que ninguna fila ni el rol de la aplicación pueden hacer: sus columnas exactas, cada CHECK
(el documento R17 o R18, la declaración de su tipo y el SO de 1 a 20), cada clave foránea, los índices de la lectura por cuenta y
declaración, los comentarios, que el rol abet_app lee e inserta por columnas y nunca actualiza, borra ni vacía, y que la tabla no
guarda estudiantes ni el archivo. La base es una copia desechable del clúster de tests/cluster_desechable.py, nunca localhost:5432.
Los esperados van escritos a mano.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from psycopg import errors

RAIZ = Path(__file__).resolve().parent.parent
MIGRACION = RAIZ / "db" / "migration" / "V1_24__registro_de_descargas.sql"
# La base de las pruebas con la 410 de 450002 publicada, como la de test_trabajos_base_027.py.
DATOS = [RAIZ / "db" / "pruebas" / "datos_sinteticos.sql", RAIZ / "db" / "datos" / "periodo_2026_2_inventado.sql"]
COLUMNAS = [
    ("descarga_id", "integer", "NO"), ("usuario_id", "integer", "NO"), ("documento", "text", "NO"),
    ("declaracion_r17_id", "integer", "YES"), ("declaracion_r18_id", "integer", "YES"), ("so", "smallint", "YES"),
    ("descargada_en", "timestamp with time zone", "NO"),
]
DE_LA_APLICACION = ("usuario_id", "documento", "declaracion_r17_id", "declaracion_r18_id", "so")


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


def _usuario(dueno: psycopg.Connection) -> int:
    return int(_uno(dueno, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = 'docente410@example.invalid'"))


def _declaracion_r17(dueno: psycopg.Connection) -> int:
    """Una declaración del R-17 de la 410 de 450002, con el borrador que la FK de la tabla pide."""
    carga = int(_uno(
        dueno,
        "SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s ON s.seccion_id = c.seccion_id"
        " JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id WHERE a.codigo = '450002' AND s.numero = '410'"
        " AND c.estado = 'PUBLICADA'"))
    dueno.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)",
                  (carga, _usuario(dueno)))
    return int(_uno(dueno, "INSERT INTO abet.mejora_declaracion (carga_id, version_borrador, declarada_por)"
                           " VALUES (%s, 1, %s) RETURNING declaracion_id", carga, _usuario(dueno)))


def _declaracion_r18(dueno: psycopg.Connection) -> int:
    return int(_uno(
        dueno,
        "INSERT INTO abet.r18_declaracion (periodo_id, asignatura_id, version_borrador, declarada_por)"
        " SELECT pe.periodo_id, a.asignatura_id, 1, %s FROM abet.periodo pe, abet.asignatura a"
        " WHERE pe.codigo = '2026-2' AND a.codigo = '450002' RETURNING declaracion_id", _usuario(dueno)))


def _descarga(dueno: psycopg.Connection, **valores: Any) -> int:
    fila = {"usuario_id": _usuario(dueno), "documento": "R17", "declaracion_r17_id": None, "declaracion_r18_id": None,
            "so": None, **valores}
    return int(_uno(
        dueno,
        "INSERT INTO abet.descarga (usuario_id, documento, declaracion_r17_id, declaracion_r18_id, so)"
        " VALUES (%s, %s, %s, %s, %s) RETURNING descarga_id",
        fila["usuario_id"], fila["documento"], fila["declaracion_r17_id"], fila["declaracion_r18_id"], fila["so"]))


def test_la_tabla_trae_solo_las_columnas_del_diseno_y_ninguna_de_estudiante_ni_de_archivo(dueno: psycopg.Connection) -> None:
    columnas = dueno.execute(
        "SELECT column_name, data_type, is_nullable FROM information_schema.columns"
        " WHERE table_schema = 'abet' AND table_name = 'descarga' ORDER BY ordinal_position").fetchall()
    assert columnas == COLUMNAS
    # Lo que no debe pasar: ningún dato de estudiantes, nombre, correo, código ni el archivo, ni un texto libre cualquiera.
    nombres = [nombre for nombre, *_ in columnas]
    assert not [n for n in nombres if any(p in n for p in ("estudiante", "alumno", "codigo", "grupo", "nombre", "correo", "archivo", "nota"))]
    assert [n for n, tipo, _ in columnas if tipo in ("text", "character varying", "bytea")] == ["documento"]
    assert _uno(dueno, "SELECT is_identity = 'YES' AND identity_generation = 'ALWAYS' FROM information_schema.columns"
                       " WHERE table_schema = 'abet' AND table_name = 'descarga' AND column_name = 'descarga_id'")


def test_una_descarga_valida_del_r17_entra_con_o_sin_so_y_una_del_r18_tambien(dueno: psycopg.Connection) -> None:
    r17, r18 = _declaracion_r17(dueno), _declaracion_r18(dueno)
    primera = _descarga(dueno, declaracion_r17_id=r17)
    segunda = _descarga(dueno, declaracion_r17_id=r17, so=2)
    tercera = _descarga(dueno, documento="R18", declaracion_r18_id=r18)
    cuarta = _descarga(dueno, documento="R18", declaracion_r18_id=r18, so=20)
    assert len({primera, segunda, tercera, cuarta}) == 4
    filas = dueno.execute("SELECT documento, declaracion_r17_id, declaracion_r18_id, so FROM abet.descarga"
                          " ORDER BY descarga_id").fetchall()
    assert filas == [("R17", r17, None, None), ("R17", r17, None, 2), ("R18", None, r18, None), ("R18", None, r18, 20)]
    # La hora la pone la base y es de hoy.
    assert _uno(dueno, "SELECT min(descargada_en) > now() - interval '1 minute' AND max(descargada_en) <= now() FROM abet.descarga")


@pytest.mark.parametrize(("valores", "restriccion"), [
    ({"documento": "R19", "usar": "r17"}, "ck_descarga_documento"),
    ({"documento": "r17", "usar": "r17"}, "ck_descarga_documento"),
    ({"documento": "R17", "usar": "ninguna"}, "ck_descarga_una_declaracion"),
    ({"documento": "R17", "usar": "r18"}, "ck_descarga_una_declaracion"),
    ({"documento": "R17", "usar": "las dos"}, "ck_descarga_una_declaracion"),
    ({"documento": "R18", "usar": "ninguna"}, "ck_descarga_una_declaracion"),
    ({"documento": "R18", "usar": "r17"}, "ck_descarga_una_declaracion"),
    ({"documento": "R18", "usar": "las dos"}, "ck_descarga_una_declaracion"),
    ({"documento": "R17", "usar": "r17", "so": 0}, "ck_descarga_so"),
    ({"documento": "R17", "usar": "r17", "so": 21}, "ck_descarga_so"),
    ({"documento": "R18", "usar": "r18", "so": -1}, "ck_descarga_so"),
])
def test_cada_check_de_descarga_rechaza_su_fila(dueno: psycopg.Connection, valores: dict[str, Any], restriccion: str) -> None:
    r17, r18 = _declaracion_r17(dueno), _declaracion_r18(dueno)
    por_uso = {"r17": {"declaracion_r17_id": r17}, "r18": {"declaracion_r18_id": r18}, "ninguna": {},
               "las dos": {"declaracion_r17_id": r17, "declaracion_r18_id": r18}}
    pedido = {k: v for k, v in valores.items() if k != "usar"} | por_uso[valores["usar"]]
    with pytest.raises(errors.CheckViolation) as falla:
        _descarga(dueno, **pedido)
    assert falla.value.diag.constraint_name == restriccion


def test_la_descarga_apunta_a_una_cuenta_y_a_una_declaracion_que_existen(dueno: psycopg.Connection) -> None:
    r17, r18 = _declaracion_r17(dueno), _declaracion_r18(dueno)
    for pedido in ({"usuario_id": 2_000_000, "declaracion_r17_id": r17}, {"declaracion_r17_id": 2_000_000},
                   {"documento": "R18", "declaracion_r18_id": 2_000_000},
                   # Una declaración del R-18 no vale como del R-17, aunque el identificador exista en la otra tabla.
                   {"declaracion_r17_id": r18 + 1_000_000}):
        with pytest.raises(errors.ForeignKeyViolation):
            _descarga(dueno, **pedido)
        dueno.rollback()
        r17, r18 = _declaracion_r17(dueno), _declaracion_r18(dueno)


def test_los_indices_sirven_a_la_lectura_por_cuenta_y_declaracion_y_las_claves_foraneas(dueno: psycopg.Connection) -> None:
    indices = dict(dueno.execute("SELECT indexname, indexdef FROM pg_indexes WHERE schemaname = 'abet' AND tablename = 'descarga'").fetchall())
    assert sorted(indices) == ["ix_descarga_r17", "ix_descarga_r18", "pk_descarga"]
    assert re.search(r"\(usuario_id, declaracion_r17_id\) WHERE \(documento = 'R17'", indices["ix_descarga_r17"])
    assert re.search(r"\(usuario_id, declaracion_r18_id\) WHERE \(documento = 'R18'", indices["ix_descarga_r18"])
    claves = dueno.execute(
        "SELECT conname FROM pg_constraint WHERE conrelid = 'abet.descarga'::regclass AND contype = 'f' ORDER BY conname").fetchall()
    assert [c for (c,) in claves] == ["fk_descarga_r17", "fk_descarga_r18", "fk_descarga_usuario"]


def test_la_tabla_y_cada_columna_traen_su_comentario(dueno: psycopg.Connection) -> None:
    assert _uno(dueno, "SELECT obj_description('abet.descarga'::regclass, 'pg_class') ~ 'spec 025'")
    sin_comentario = dueno.execute(
        "SELECT a.attname FROM pg_attribute a WHERE a.attrelid = 'abet.descarga'::regclass AND a.attnum > 0 AND NOT a.attisdropped"
        " AND col_description(a.attrelid, a.attnum) IS NULL").fetchall()
    assert sin_comentario == []


def test_la_migracion_es_solo_ddl_y_su_cabecera_nombra_la_spec(dueno: psycopg.Connection) -> None:
    texto = MIGRACION.read_text(encoding="utf-8")
    sentencias = [linea for linea in texto.splitlines() if not linea.lstrip().startswith("--")]
    # Sin los textos entre comillas, que son los comentarios de la tabla y no sentencias.
    cuerpo = re.sub(r"'[^']*'", "''", "\n".join(sentencias)).upper()
    assert not re.search(r"\b(INSERT|UPDATE|DELETE|TRUNCATE|DROP)\b", cuerpo)
    assert texto.startswith("-- V1_24") and "spec 025" in texto.splitlines()[0] + texto.splitlines()[1]
    # Lo que debe pasar: la base no trae ninguna descarga al migrar.
    assert _uno(dueno, "SELECT count(*) FROM abet.descarga") == 0


def test_el_rol_de_la_aplicacion_lee_e_inserta_por_columnas_y_no_fija_la_hora_ni_el_identificador(
    crear_base_demo: Callable[..., Any],
) -> None:
    # Base propia, porque la prueba confirma sus filas y las demás parten de la base sembrada.
    base_demo = crear_base_demo(datos_2026_2=False, despues=DATOS)
    with psycopg.connect(base_demo.conexion, autocommit=True) as dueno:
        usuario = _usuario(dueno)
        r17 = _declaracion_r17(dueno)
    with psycopg.connect(base_demo.conexion_app, autocommit=True) as aplicacion:
        identificador = _uno(
            aplicacion,
            "INSERT INTO abet.descarga (usuario_id, documento, declaracion_r17_id, declaracion_r18_id, so)"
            " VALUES (%s, 'R17', %s, NULL, 3) RETURNING descarga_id", usuario, r17)
        assert _uno(aplicacion, "SELECT count(*) FROM abet.descarga WHERE descarga_id = %s", identificador) == 1
        # Lo que no debe pasar: fijar a mano la hora ni el identificador, y rehacer, borrar o vaciar lo que ya está.
        with pytest.raises(errors.InsufficientPrivilege):
            aplicacion.execute("INSERT INTO abet.descarga (usuario_id, documento, declaracion_r17_id, descargada_en)"
                               " VALUES (%s, 'R17', %s, now())", (usuario, r17))
        with pytest.raises(errors.InsufficientPrivilege):
            aplicacion.execute("INSERT INTO abet.descarga (descarga_id, usuario_id, documento, declaracion_r17_id)"
                               " OVERRIDING SYSTEM VALUE VALUES (900, %s, 'R17', %s)", (usuario, r17))
        for orden in ("UPDATE abet.descarga SET so = 4", "DELETE FROM abet.descarga", "TRUNCATE abet.descarga"):
            with pytest.raises(errors.InsufficientPrivilege):
                aplicacion.execute(orden)
        assert _uno(aplicacion, "SELECT count(*) FROM abet.descarga") == 1


def test_los_permisos_del_rol_son_los_de_la_lista_exacta_de_crear_rol_app(dueno: psycopg.Connection, base: Any) -> None:
    rol = base.rol_app
    # has_table_privilege no ve un permiso por columna: SELECT sí es de tabla, y INSERT se mide con has_any_column_privilege.
    assert _uno(dueno, "SELECT has_table_privilege(%s, 'abet.descarga', 'SELECT')", rol)
    for permiso in ("UPDATE", "DELETE", "TRUNCATE", "INSERT", "REFERENCES", "TRIGGER"):
        assert not _uno(dueno, "SELECT has_table_privilege(%s, 'abet.descarga', %s)", rol, permiso), permiso
    assert _uno(dueno, "SELECT has_any_column_privilege(%s, 'abet.descarga', 'INSERT')", rol)
    assert not _uno(dueno, "SELECT has_any_column_privilege(%s, 'abet.descarga', 'UPDATE')", rol)
    assert not _uno(dueno, "SELECT has_any_column_privilege(%s, 'abet.descarga', 'REFERENCES')", rol)
    con_insert = [nombre for (nombre,) in dueno.execute(
        "SELECT a.attname FROM pg_attribute a WHERE a.attrelid = 'abet.descarga'::regclass AND a.attnum > 0 AND NOT a.attisdropped"
        " AND has_column_privilege(%s, a.attrelid, a.attnum, 'INSERT') ORDER BY a.attnum", (rol,)).fetchall()]
    assert con_insert == list(DE_LA_APLICACION)
