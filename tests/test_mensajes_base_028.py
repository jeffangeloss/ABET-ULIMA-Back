"""Pruebas de V1_26, las tres tablas de los mensajes, y de su consulta de control Q30 (spec 028, T983, FR-372, FR-377, FR-380, SC-183,
US-392, US-393 y US-398).

Comprueban las columnas exactas de acceso.conversacion, acceso.mensaje y acceso.conversacion_lectura, sus claves e índices, la tabla de
casos del texto de plan.md, los permisos de cada rol y los dos casos que Q30 vigila. La base nueva y la que viene de V1_25 dan lo mismo.
Las bases son copias desechables del clúster de tests/cluster_desechable.py, nunca localhost:5432. Los esperados van escritos a mano.
"""

from __future__ import annotations

import runpy
import sys
import unicodedata
import uuid
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import psycopg
import pytest
from psycopg import errors

B = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("base_028_de_prueba.py"))))
base, dueno, uno = B.base, B.dueno, B.uno
MIGRACION = B.RAIZ / "db" / "migration" / "V1_26__mensajes.sql"
MIGRACION_CARRERA = B.RAIZ / "db" / "migration" / "V1_27__hilo_con_la_carrera.sql"
HORA = "timestamp with time zone"
COLUMNAS = {
    "conversacion": [("conversacion_id", "integer", "NO"), ("periodo_id", "smallint", "NO"), ("asignatura_id", "integer", "NO"),
                     ("profesor_id", "integer", "YES"), ("creada_en", HORA, "NO"), ("carrera_id", "smallint", "YES")],
    "mensaje": [("mensaje_id", "integer", "NO"), ("conversacion_id", "integer", "NO"), ("autor_id", "integer", "NO"),
                ("lado", "character varying", "NO"), ("texto", "text", "NO"), ("clave_envio", "uuid", "NO"), ("enviado_en", HORA, "NO")],
    "conversacion_lectura": [("conversacion_id", "integer", "NO"), ("usuario_id", "integer", "NO"), ("hasta_mensaje_id", "integer", "NO")],
}
INSERTA = {"conversacion": ["periodo_id", "asignatura_id", "profesor_id", "carrera_id"],
           "mensaje": ["conversacion_id", "autor_id", "lado", "texto", "clave_envio"],
           "conversacion_lectura": ["conversacion_id", "usuario_id", "hasta_mensaje_id"]}
ACTUALIZA = {"conversacion": [], "mensaje": [], "conversacion_lectura": ["hasta_mensaje_id"]}
CODIGO = "99000001"


def _cuenta(conexion: psycopg.Connection, nombre: str, rol: str = "COORDINADOR") -> int:
    """El usuario_id de una cuenta inventada, que se crea si la base no la trae."""
    correo = f"{nombre}@example.invalid"
    conexion.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, %s) ON CONFLICT DO NOTHING", (correo, rol))
    return int(uno(conexion, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", correo))


def _conversacion(conexion: psycopg.Connection, docente: str = "docente410") -> int:
    return int(uno(conexion, "INSERT INTO acceso.conversacion (periodo_id, asignatura_id, profesor_id)"
                             " SELECT p.periodo_id, a.asignatura_id, %s FROM abet.periodo p, abet.asignatura a"
                             " WHERE p.codigo = '2026-2' AND a.codigo = '450002' RETURNING conversacion_id",
                   _cuenta(conexion, docente, "PROFESOR")))


def _mensaje(conexion: psycopg.Connection, conversacion: int, texto: str = "¿Puede revisar la sección?", *, autor: str = "docente410",
             lado: str = "PROFESOR", clave: str | None = None) -> int:
    return int(uno(conexion, "INSERT INTO acceso.mensaje (conversacion_id, autor_id, lado, texto, clave_envio)"
                             " VALUES (%s, %s, %s, %s, %s) RETURNING mensaje_id",
                   conversacion, _cuenta(conexion, autor), lado, texto, clave or str(uuid.uuid4())))


def _restriccion_que_rechaza(conexion: psycopg.Connection, conversacion: int, texto: str) -> str | None:
    """El CHECK que rechaza el texto, o None si la base lo acepta. Cada intento va en su propio punto de guardado."""
    try:
        with conexion.transaction():
            _mensaje(conexion, conversacion, texto)
    except errors.CheckViolation as falla:
        return falla.diag.constraint_name
    return None


# Tablas, claves e índices


@pytest.mark.parametrize("tabla", COLUMNAS)
def test_cada_tabla_trae_solo_las_columnas_del_diseno(dueno: psycopg.Connection, tabla: str) -> None:
    B.exigir_columnas(dueno, f"acceso.{tabla}", COLUMNAS[tabla])


def test_las_claves_y_los_indices_son_los_del_diseno(dueno: psycopg.Connection) -> None:
    claves = dueno.execute(
        "SELECT conrelid::regclass::text, pg_get_constraintdef(oid) FROM pg_constraint WHERE contype IN ('p', 'u', 'f')"
        " AND conrelid = ANY(ARRAY['acceso.conversacion', 'acceso.mensaje', 'acceso.conversacion_lectura']::regclass[])").fetchall()
    assert sorted(claves) == sorted([
        ("acceso.conversacion", "PRIMARY KEY (conversacion_id)"),
        ("acceso.conversacion", "UNIQUE (periodo_id, asignatura_id, profesor_id)"),
        ("acceso.conversacion", "FOREIGN KEY (periodo_id) REFERENCES abet.periodo(periodo_id)"),
        ("acceso.conversacion", "FOREIGN KEY (asignatura_id) REFERENCES abet.asignatura(asignatura_id)"),
        ("acceso.conversacion", "FOREIGN KEY (profesor_id) REFERENCES acceso.usuario_autorizado(usuario_id)"),
        ("acceso.conversacion", "FOREIGN KEY (carrera_id) REFERENCES abet.carrera(carrera_id)"),
        ("acceso.mensaje", "PRIMARY KEY (mensaje_id)"),
        ("acceso.mensaje", "UNIQUE (conversacion_id, mensaje_id)"),
        ("acceso.mensaje", "UNIQUE (autor_id, clave_envio)"),
        ("acceso.mensaje", "FOREIGN KEY (conversacion_id) REFERENCES acceso.conversacion(conversacion_id)"),
        ("acceso.mensaje", "FOREIGN KEY (autor_id) REFERENCES acceso.usuario_autorizado(usuario_id)"),
        ("acceso.conversacion_lectura", "PRIMARY KEY (conversacion_id, usuario_id)"),
        ("acceso.conversacion_lectura", "FOREIGN KEY (usuario_id) REFERENCES acceso.usuario_autorizado(usuario_id)"),
        ("acceso.conversacion_lectura",
         "FOREIGN KEY (conversacion_id, hasta_mensaje_id) REFERENCES acceso.mensaje(conversacion_id, mensaje_id)")])
    indice = uno(dueno, "SELECT indexdef FROM pg_indexes WHERE schemaname = 'acceso' AND indexname = 'ix_mensaje_autor_enviado'")
    assert indice.endswith("(autor_id, enviado_en)")


def test_una_pareja_tiene_una_sola_conversacion_por_periodo(dueno: psycopg.Connection) -> None:
    _conversacion(dueno)
    _conversacion(dueno, "docente411")
    with pytest.raises(errors.UniqueViolation) as falla:
        _conversacion(dueno)
    assert falla.value.diag.constraint_name == "uq_conversacion_pareja"


def test_la_clave_de_envio_es_un_uuid_que_no_se_repite_para_un_autor(dueno: psycopg.Connection) -> None:
    conversacion, otra, clave = _conversacion(dueno), _conversacion(dueno, "docente411"), str(uuid.uuid4())
    _mensaje(dueno, conversacion, clave=clave)
    # Otro autor puede coincidir en la clave.
    _mensaje(dueno, conversacion, autor="coordinacion.curso", lado="COORDINACION", clave=clave)
    # El mismo autor no la repite, tampoco en mayúsculas ni en otra conversación.
    for hilo, repetida in ((conversacion, clave), (conversacion, clave.upper()), (otra, clave)):
        with pytest.raises(errors.UniqueViolation) as falla, dueno.transaction():
            _mensaje(dueno, hilo, clave=repetida)
        assert falla.value.diag.constraint_name == "uq_mensaje_autor_clave"
    for libre in ("", "envio-1", clave[:-1]):
        with pytest.raises(errors.InvalidTextRepresentation), dueno.transaction():
            dueno.execute("INSERT INTO acceso.mensaje (conversacion_id, autor_id, lado, texto, clave_envio) VALUES (%s, %s, 'PROFESOR', 'a', %s)",
                          (conversacion, _cuenta(dueno, "docente410"), libre))


def test_la_lectura_no_apunta_a_un_mensaje_de_otra_conversacion(dueno: psycopg.Connection) -> None:
    propia, ajena, docente = _conversacion(dueno), _conversacion(dueno, "docente411"), _cuenta(dueno, "docente410")
    propio, de_otra = _mensaje(dueno, propia), _mensaje(dueno, ajena, autor="docente411")
    leer = "INSERT INTO acceso.conversacion_lectura (conversacion_id, usuario_id, hasta_mensaje_id) VALUES (%s, %s, %s)"
    for imposible in (de_otra, de_otra + 1000):
        with pytest.raises(errors.ForeignKeyViolation), dueno.transaction():
            dueno.execute(leer, (propia, docente, imposible))
    dueno.execute(leer, (propia, docente, propio))
    with pytest.raises(errors.UniqueViolation):
        dueno.execute(leer, (propia, docente, propio))


def test_el_lado_admite_tres_valores(dueno: psycopg.Connection) -> None:
    hilo = _hilo_con_carrera(dueno)
    _mensaje(dueno, hilo, lado="CARRERA")
    with pytest.raises(errors.CheckViolation) as falla:
        _mensaje(dueno, hilo, lado="OTRO")
    assert falla.value.diag.constraint_name == "ck_mensaje_lado"


def test_la_migracion_es_solo_ddl() -> None:
    B.exigir_solo_ddl(MIGRACION, "V1_26")


# Qué texto se acepta, con la tabla de casos de plan.md


@pytest.mark.parametrize("texto", [
    "a", "a" * 1000, "ñ" * 1000, "sección", "uno\ndos\ttres", "Faltan 11 de 12 en la sección 902", "La reunión es el 30/12/2026",
    "El PI 5.2 quedó en 78,0 %", "clave 990000", "clave 9900000", "teléfono 990000012", "código 9900 0001",
    "９９０００００１", "Persona Inventada", "arroba suelta @ aquí"],
    ids=lambda texto: ascii(texto[:24]))
def test_la_base_acepta(dueno: psycopg.Connection, texto: str) -> None:
    assert _restriccion_que_rechaza(dueno, _conversacion(dueno), texto) is None


@pytest.mark.parametrize(("texto", "restriccion"), [
    ("", "ck_mensaje_texto"), ("a" * 1001, "ck_mensaje_texto"), ("a" * 1000 + " ", "ck_mensaje_texto"), ("   ", "ck_mensaje_texto"),
    (" \n\t ", "ck_mensaje_texto"), ("dos\r\nlíneas", "ck_mensaje_texto"),
    (CODIGO, "ck_mensaje_sin_codigos"), (f"El código {CODIGO}.", "ck_mensaje_sin_codigos"), (f"x{CODIGO}y", "ck_mensaje_sin_codigos"),
    (f"ABC{CODIGO}", "ck_mensaje_sin_codigos"), ("teléfono fijo 10000004", "ck_mensaje_sin_codigos"),
    ("escriba a persona.inventada@example.invalid", "ck_mensaje_sin_codigos")],
    ids=lambda valor: ascii(valor[:24]))
def test_la_base_rechaza(dueno: psycopg.Connection, texto: str, restriccion: str) -> None:
    assert _restriccion_que_rechaza(dueno, _conversacion(dueno), texto) == restriccion


def test_la_base_juzga_los_blancos_y_los_controles_como_python(dueno: psycopg.Connection) -> None:
    # Los 29 blancos de str.isspace() y los controles de la categoría Cc, que son los que mira normalizar() de app/rutas/mejora.py.
    # U+0000 queda fuera, porque PostgreSQL no lo guarda en ningún texto.
    todos = [chr(n) for n in range(1, sys.maxunicode + 1)]
    blancos = [c for c in todos if c.isspace()]
    controles = [c for c in todos if unicodedata.category(c) == "Cc" and c not in "\n\t"]
    assert len(blancos) == 29 and len(controles) == 62
    conversacion = _conversacion(dueno)
    assert [ascii(c) for c in blancos if _restriccion_que_rechaza(dueno, conversacion, c * 3) != "ck_mensaje_texto"] == []
    assert [ascii(c) for c in controles if _restriccion_que_rechaza(dueno, conversacion, f"a{c}b") != "ck_mensaje_texto"] == []
    # Un blanco entre letras no se rechaza, salvo los que también son controles.
    assert [ascii(c) for c in blancos if c not in controles and _restriccion_que_rechaza(dueno, conversacion, f"a{c}b")] == []


# Permisos


@pytest.mark.parametrize("tabla", COLUMNAS)
def test_los_permisos_de_la_aplicacion_son_los_de_la_lista_exacta(dueno: psycopg.Connection, base: Any, tabla: str) -> None:
    B.exigir_permisos_de_la_aplicacion(dueno, base.rol_app, f"acceso.{tabla}", INSERTA[tabla], ACTUALIZA[tabla])


def test_una_base_que_viene_de_v1_25_queda_igual_que_una_nueva(base_desechable: ModuleType, base: Any) -> None:
    diseno = (
        "SELECT table_name, column_name, data_type, column_default, is_nullable FROM information_schema.columns"
        " WHERE table_schema = 'acceso' AND table_name = ANY(%s) ORDER BY 1, ordinal_position",
        "SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname = 'acceso' AND tablename = ANY(%s) ORDER BY 1, 2",
        "SELECT conname, pg_get_constraintdef(o.oid) FROM pg_constraint o JOIN pg_class c ON c.oid = o.conrelid"
        " WHERE c.relnamespace = 'acceso'::regnamespace AND c.relname = ANY(%s) ORDER BY 1")
    with base_desechable.abierta(hasta=(1, 25)) as anterior:
        # Antes de V1_26, la base corre sus controles sin Q30 y el rol de la aplicación no pide las tablas que faltan.
        lineas = base_desechable._psql(anterior.nombre, "-f", str(B.CONTROLES_NEON)).splitlines()
        assert B.RESULTADO.format("Q29") in lineas
        assert "Q30 espera a V1_26 (spec 028), que esta base todavía no tiene." in lineas
        assert not any(linea.startswith("Q30.") for linea in lineas)
        base_desechable._psql(anterior.nombre, "-f", str(B.ROLES_LECTURA))
        # El orden del despliegue, que es la migración con su callback y después los permisos de la aplicación.
        base_desechable._psql(anterior.nombre, "-1", "-f", str(MIGRACION))
        base_desechable._psql(anterior.nombre, "-f", str(B.CALLBACK))
        B.exigir_lectura(anterior, [f"acceso.{tabla}" for tabla in COLUMNAS])
        base_desechable._psql(anterior.nombre, "-v", f"rol_app={anterior.rol_app}", "-f", str(B.CREAR_ROL))
        assert B.RESULTADO.format("Q30") in base_desechable._psql(anterior.nombre, "-f", str(B.CONTROLES_NEON)).splitlines()
        base_desechable._psql(anterior.nombre, "-1", "-f", str(MIGRACION_CARRERA))
        with psycopg.connect(anterior.conexion) as una, psycopg.connect(base.conexion) as otra:
            for consulta in diseno:
                filas = una.execute(consulta, (list(COLUMNAS),)).fetchall()
                assert filas and filas == otra.execute(consulta, (list(COLUMNAS),)).fetchall()


@pytest.mark.parametrize("permiso", ["DELETE ON acceso.mensaje", "UPDATE (texto) ON acceso.mensaje", "INSERT (enviado_en) ON acceso.mensaje",
                                     "UPDATE (profesor_id) ON acceso.conversacion", "UPDATE (usuario_id) ON acceso.conversacion_lectura"])
def test_repetir_crear_rol_app_quita_un_permiso_de_mas(base_desechable: ModuleType, base: Any, permiso: str) -> None:
    B.exigir_que_se_quita(base_desechable, base, permiso)


# Q30


def test_q30_esta_en_pruebas_sql_y_igual_en_controles_neon() -> None:
    B.exigir_copia_en_neon("30")


def test_q30_da_0_filas_con_mensajes_sanos_y_tras_un_relevo(dueno: psycopg.Connection) -> None:
    assert dueno.execute(B.consulta_de_control("30")).fetchall() == []
    conversacion, docente = _conversacion(dueno), _cuenta(dueno, "docente410")
    _mensaje(dueno, conversacion)
    _mensaje(dueno, conversacion, "Faltan 11 de 12, llame al 990000012.", autor="coordinacion.curso", lado="COORDINACION")
    # La coordinación nueva escribe en el mismo hilo que la anterior.
    _mensaje(dueno, conversacion, autor="coordinacion.nueva", lado="COORDINACION")
    assert dueno.execute(B.consulta_de_control("30")).fetchall() == []
    # El docente deja la sección y pasa a coordinar, la coordinación anterior pierde su alcance y el docente queda de baja.
    dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id = %s", (docente,))
    dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (_cuenta(dueno, "coordinacion.curso"),))
    dueno.execute("UPDATE acceso.usuario_autorizado SET rol = 'COORDINADOR' WHERE usuario_id = %s", (docente,))
    # El docente relevado escribe ahora como coordinación en la conversación de otro.
    _mensaje(dueno, _conversacion(dueno, "docente411"), lado="COORDINACION")
    dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id = %s", (docente,))
    assert dueno.execute(B.consulta_de_control("30")).fetchall() == []


def test_q30_da_una_fila_por_cada_siembra_a_proposito_sin_el_texto(dueno: psycopg.Connection) -> None:
    conversacion = _conversacion(dueno)
    _mensaje(dueno, conversacion)
    dueno.execute("ALTER TABLE acceso.mensaje DROP CONSTRAINT ck_mensaje_sin_codigos")
    codigo = _mensaje(dueno, conversacion, f"El código {CODIGO}")
    correo = _mensaje(dueno, conversacion, "escriba a persona.inventada@example.invalid")
    ajeno = _mensaje(dueno, conversacion, autor="coordinacion.curso", lado="PROFESOR")
    consigo = _mensaje(dueno, conversacion, lado="COORDINACION")
    assert sorted(dueno.execute(B.consulta_de_control("30")).fetchall()) == sorted([
        ("mensaje", codigo, "MENSAJE_CON_CODIGO_O_CORREO"), ("mensaje", correo, "MENSAJE_CON_CODIGO_O_CORREO"),
        ("mensaje", ajeno, "LADO_CONTRADICE_AL_AUTOR"), ("mensaje", consigo, "LADO_CONTRADICE_AL_AUTOR")])

def _insertar_contrapartes(dueno: psycopg.Connection, profesor: int | None, carrera: int | None) -> int:
    return uno(dueno, """INSERT INTO acceso.conversacion (periodo_id, asignatura_id, profesor_id, carrera_id)
                         SELECT p.periodo_id, a.asignatura_id, %s, %s FROM abet.periodo p, abet.asignatura a
                         WHERE p.codigo = '2026-2' AND a.codigo = '450002' RETURNING conversacion_id""", profesor, carrera)


def _hilo_con_carrera(dueno: psycopg.Connection) -> int:
    return _insertar_contrapartes(dueno, None, uno(dueno, "SELECT min(carrera_id) FROM abet.carrera"))


@pytest.mark.parametrize("con_dos", [True, False], ids=["un docente y una carrera", "ningún docente ni carrera"])
def test_la_base_rechaza_una_conversacion_con_dos_contrapartes_o_con_ninguna(dueno: psycopg.Connection, con_dos: bool) -> None:
    parametros = (_cuenta(dueno, "docente410"), uno(dueno, "SELECT min(carrera_id) FROM abet.carrera")) if con_dos else (None, None)
    with pytest.raises(errors.CheckViolation) as falla, dueno.transaction():
        _insertar_contrapartes(dueno, *parametros)
    assert falla.value.sqlstate == "23514"
    _hilo_con_carrera(dueno)
    with pytest.raises(errors.UniqueViolation), dueno.transaction():
        _hilo_con_carrera(dueno)


@pytest.mark.parametrize("lado", ["PROFESOR", "CARRERA"])
def test_la_consulta_de_control_encuentra_un_lado_que_no_es_del_hilo(dueno: psycopg.Connection, lado: str) -> None:
    consulta = B.consulta_de_control("30")
    hilo = _hilo_con_carrera(dueno) if lado == "PROFESOR" else _conversacion(dueno)
    _mensaje(dueno, hilo, lado="CARRERA" if lado == "PROFESOR" else "PROFESOR")
    assert dueno.execute(consulta).fetchall() == []
    with dueno.transaction(force_rollback=True):
        mensaje = _mensaje(dueno, hilo, lado=lado)
        assert dueno.execute(consulta).fetchall() == [("mensaje", mensaje, "LADO_NO_ES_DE_LA_CONVERSACION")]
    dueno.execute("DELETE FROM acceso.coordinacion_alcance")
    assert dueno.execute(consulta).fetchall() == []


def test_la_migracion_conserva_las_conversaciones_con_los_docentes(base_desechable: ModuleType) -> None:
    tablas = {"conversacion": "conversacion_id, periodo_id, asignatura_id, profesor_id, creada_en",
              "mensaje": "*", "conversacion_lectura": "*"}
    with base_desechable.abierta(hasta=(1, 26)) as anterior, psycopg.connect(anterior.conexion) as conexion:
        conversacion = _conversacion(conexion)
        leido = _mensaje(conexion, conversacion)
        _mensaje(conexion, conversacion, autor="coordinacion.curso", lado="COORDINACION")
        conexion.execute("INSERT INTO acceso.conversacion_lectura VALUES (%s, %s, %s)",
                         (conversacion, _cuenta(conexion, "docente410"), leido))
        antes = [conexion.execute(f"SELECT {columnas} FROM acceso.{tabla} ORDER BY 1, 2").fetchall()
                 for tabla, columnas in tablas.items()]
        conexion.commit()
        base_desechable._psql(anterior.nombre, "-1", "-f", str(MIGRACION_CARRERA))
        despues = [conexion.execute(f"SELECT {columnas} FROM acceso.{tabla} ORDER BY 1, 2").fetchall()
                   for tabla, columnas in tablas.items()]
        assert despues == antes
        with conexion.transaction(force_rollback=True):
            _mensaje(conexion, _hilo_con_carrera(conexion), lado="CARRERA")
            _mensaje(conexion, _conversacion(conexion, "docente.nuevo"), autor="docente.nuevo")
            assert conexion.execute(B.consulta_de_control("30")).fetchall() == []
