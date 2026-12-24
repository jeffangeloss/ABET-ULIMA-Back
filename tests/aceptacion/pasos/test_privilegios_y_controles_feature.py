"""Pasos de privilegios_y_controles.feature (spec 018, T022 y T023, US-160 y US-172, SC-038 y SC-050).

Los 24 casos corren con pytest-bdd sobre bases desechables del clúster de tests/cluster_desechable.py, nunca
localhost:5432 ni Neon. El rol de la aplicación es el que crea tests/base_desechable.py con crear_rol_app.sql, y sus
sentencias corren por una conexión propia con ese rol. La comprobación final de crear_rol_app.sql y la de
crear_roles_lectura.sql se vuelven a correr con el dueño de la base después de cada concesión de más. Q24 y Q25 se leen de
controles_neon.sql y se comparan con las de db/pruebas/pruebas.sql. Los datos son inventados y ningún mensaje repite un
correo.
"""

from __future__ import annotations

import os
import re
import secrets
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import psycopg
import pytest
from psycopg.conninfo import make_conninfo
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/018-activacion-por-enlace/aceptacion/privilegios_y_controles.feature"
ROL_APP = RAIZ / "db" / "plataforma" / "neon" / "crear_rol_app.sql"
ROLES_DE_LECTURA = RAIZ / "db" / "plataforma" / "neon" / "crear_roles_lectura.sql"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"
RESPALDO = RAIZ / "db" / "herramientas" / "respaldar_neon.sh"
E = sys.modules["activacion_de_prueba"]
CONSULTAR = "acceso.consultar_enlace(text)"
ACTIVAR = "acceso.activar_cuenta(text,text)"
D410, D411 = "docente410@example.invalid", "docente411@example.invalid"
# Se genera al importar el módulo, para que ninguna constante del archivo calce con los patrones de scripts/preflight.sh.
CLAVE_DE_PRUEBA = secrets.token_urlsafe(24)
SIN_ENLACE = "Q24 espera a V1_18 (spec 018), que esta base todavía no tiene."


# US-160

@scenario(FEATURE, "Los privilegios del rol son los de la lista y nada más")
def test_privilegios_del_rol() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "El rol no lee la tabla de enlaces")
def test_el_rol_no_lee_los_enlaces() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "El rol no reescribe la credencial ni el enlace por su cuenta")
def test_el_rol_no_reescribe() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "Las funciones tienen la definición que las hace seguras")
def test_definicion_de_las_funciones() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "Un objeto temporal con el nombre de una tabla no desvía la función")
def test_tabla_temporal() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "El rol activa con la función y la activación cambia la credencial y cierra las sesiones")
def test_el_rol_activa() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "La comprobación de crear_rol_app.sql detecta una concesión de más")
def test_comprobacion_detecta_concesion() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "La comprobación exige el EXECUTE que la aplicación necesita")
def test_comprobacion_exige_execute() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "PUBLIC no ejecuta ninguna función SECURITY DEFINER de abet ni de acceso")
def test_public_no_ejecuta() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "Los roles de lectura no ejecutan funciones SECURITY DEFINER")
def test_roles_de_lectura() -> None:
    """US-160, SC-038."""


@scenario(FEATURE, "Una base anterior a V1_18 sigue sirviendo al script")
def test_base_anterior_sirve_al_script() -> None:
    """US-160, SC-038."""


# US-172

@scenario(FEATURE, "Con la base sana Q24 devuelve 0 filas")
def test_q24_base_sana() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Un enlace pendiente y vigente de una cuenta dada de baja aparece sin mostrar el correo")
def test_q24_pendiente_de_baja() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Un enlace vencido o anulado de una cuenta dada de baja no es falla de Q24")
def test_q24_vencido_o_anulado_de_baja() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Un enlace usado sin credencial aparece")
def test_q24_usado_sin_credencial() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Un segundo enlace pendiente no llega a Q24 porque la base lo impide")
def test_q24_segundo_pendiente() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "controles_neon.sql suma Q24 y el mensaje final nombra Q01 a Q14 y Q16 a Q24")
def test_controles_suman_q24() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Con un enlace de una cuenta dada de baja controles_neon.sql termina con error")
def test_controles_con_error() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "En una base anterior a V1_18 Q24 se omite sin error")
def test_q24_se_omite_sin_v1_18() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "pruebas.sql avisa que Q24 y Q25 pasaron")
def test_pruebas_sql_avisa() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Q25 cuenta las contraseñas de personas reales que ningún enlace reemplazó")
def test_q25_cuenta() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Después de activar con un enlace, la cuenta real deja de contar en Q25")
def test_q25_baja_tras_activar() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "Q25 no cuenta cuentas de prueba, dadas de baja ni sin contraseña")
def test_q25_no_cuenta() -> None:
    """US-172, SC-050."""


@scenario(FEATURE, "El respaldo de Neon no lleva los hashes de los enlaces")
def test_respaldo_sin_hashes() -> None:
    """US-172, SC-050."""


# Ayudas

def _rol(ctx: Escenario) -> str:
    return ctx.api.base.rol_app


def _conexion_del_rol(ctx: Escenario) -> psycopg.Connection[Any]:
    """Conexión con el rol de la aplicación, abierta una vez por base, que la pila cierra al terminar el escenario."""
    if ctx.directa is None or ctx.directa.info.dbname != ctx.api.base.nombre:
        conexion = make_conninfo(ctx.api.base.conexion, user=_rol(ctx))
        ctx.directa = ctx.pila.enter_context(psycopg.connect(conexion, autocommit=True))
        assert ctx.directa.execute("SELECT current_user").fetchone()[0] == _rol(ctx)
    return ctx.directa


def _estado(ctx: Escenario) -> dict[str, Any]:
    return E.estado(ctx)


def _bloque_de_comprobacion() -> str:
    """El bloque DO que cierra crear_rol_app.sql, tal como está en el archivo."""
    texto = ROL_APP.read_text(encoding="utf-8")
    coincidencia = re.search(r"-- Comprobación final\.[^\n]*\n(?:--[^\n]*\n)*(DO \$\$\n.*?\n\$\$);", texto, flags=re.S)
    assert coincidencia is not None, "crear_rol_app.sql no trae su bloque DO de comprobación"
    return coincidencia.group(1)


def _correr_bloque(ctx: Escenario) -> None:
    """Corre de nuevo la comprobación de crear_rol_app.sql con el dueño y anota su error, si lo hay."""
    ctx.api.dueno.execute("SELECT set_config('abet.rol_app', %s, false)", (_rol(ctx),))
    E.intentar(ctx, _bloque_de_comprobacion())


def _error(ctx: Escenario) -> psycopg.Error:
    assert ctx.error_directo is not None, "la sentencia terminó sin error"
    return ctx.error_directo


def _psql(ctx: Escenario, base: Any, archivo: Path, *variables: str) -> subprocess.CompletedProcess[str]:
    """Guion de db/plataforma corrido con psql en el clúster desechable, con su código de salida, su salida y sus avisos."""
    entorno = ctx.plantillas.base_desechable._entorno()
    argumentos = [parte for variable in variables for parte in ("-v", variable)]
    return subprocess.run([entorno.get("PSQL", "psql"), "-X", "-q", *argumentos, "-d", base.nombre, "-f", str(archivo)],
                          env=entorno, capture_output=True, text=True, check=False, timeout=300)


def _consulta_de_control(nombre: str) -> str:
    """Consulta Q24 o Q25 de controles_neon.sql, que debe ser la misma de pruebas.sql."""
    texto = CONTROLES.read_text(encoding="utf-8")
    patron = (r"\\echo '" + nombre + r"\.[^\n]*\n(.*?);\n\\set q24 :ROW_COUNT" if nombre == "Q24"
              else r"\\echo '" + nombre + r"\.[^\n]*\n(.*?);\n\\else")
    coincidencia = re.search(patron, texto, flags=re.S)
    assert coincidencia is not None, f"controles_neon.sql no trae {nombre}"
    return coincidencia.group(1).strip()


def _correr_control(ctx: Escenario, nombre: str) -> None:
    cursor = ctx.api.dueno.execute(_consulta_de_control(nombre))
    _estado(ctx)["columnas"] = [columna.name for columna in cursor.description]
    _estado(ctx)["filas"] = cursor.fetchall()


def _filas_de_la_salida(salida: str, nombre: str) -> int:
    """Filas que psql imprime bajo el \\echo de la consulta, con su pie «(N row)», «(N rows)» o «(N filas)» según el idioma de psql."""
    lineas = salida.splitlines()
    indices = [i for i, linea in enumerate(lineas) if linea.startswith(f"{nombre}.")]
    assert indices, f"la salida no lista {nombre}"
    for linea in lineas[indices[0] + 1:]:
        coincidencia = re.fullmatch(r"\(([0-9]+) (?:rows?|filas?)\)", linea)
        if coincidencia:
            return int(coincidencia.group(1))
    raise AssertionError(f"la salida de {nombre} no trae su pie de filas")


# Antecedentes

@given("la base de ensayo con V1_18 aplicada y crear_rol_app.sql corrido con un rol desechable")
def _base_de_ensayo(ctx: Escenario) -> None:
    E.preparar(ctx)
    assert ctx.uno("SELECT has_function_privilege(%s, 'acceso.activar_cuenta(text, text)', 'EXECUTE')", _rol(ctx)) is True


# Escenario 1

@when("se consultan los privilegios del rol desechable")
def _consulta_privilegios(ctx: Escenario) -> None:
    rol = _rol(ctx)
    e = _estado(ctx)
    e["ejecuta"] = {
        funcion: ctx.uno("SELECT has_function_privilege(%s, %s, 'EXECUTE')", rol, funcion.replace(",", ", "))
        for funcion in (CONSULTAR, ACTIVAR)}
    e["funciones_de_acceso"] = sorted(fila[0] for fila in ctx.filas(
        "SELECT p.oid::regprocedure::text FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
        " WHERE n.nspname = 'acceso' AND has_function_privilege(%s, p.oid, 'EXECUTE')", rol))
    e["de_public"] = {
        funcion: ctx.uno("SELECT p.proacl IS NULL OR EXISTS (SELECT 1 FROM aclexplode(p.proacl) a"
                         " WHERE a.grantee = 0 AND a.privilege_type = 'EXECUTE') FROM pg_proc p WHERE p.oid = %s::regprocedure",
                         funcion.replace(",", ", "))
        for funcion in (CONSULTAR, ACTIVAR)}
    e["enlace"] = {permiso: ctx.uno("SELECT has_any_column_privilege(%s, 'acceso.enlace_activacion', %s)", rol, permiso)
                   for permiso in ("SELECT", "INSERT", "UPDATE")}
    e["credencial"] = {permiso: ctx.uno("SELECT has_table_privilege(%s, 'acceso.credencial', %s)"
                                        " OR (%s <> 'DELETE' AND has_any_column_privilege(%s, 'acceso.credencial', %s))",
                                        rol, permiso, permiso, rol, permiso)
                       for permiso in ("INSERT", "UPDATE", "DELETE")}


@then(parsers.re(r'el rol ejecuta "(?P<primera>[^"]+)" y "(?P<segunda>[^"]+)"'))
def _rol_ejecuta(ctx: Escenario, primera: str, segunda: str) -> None:
    assert {primera, segunda} == {CONSULTAR, ACTIVAR}
    assert _estado(ctx)["ejecuta"] == {CONSULTAR: True, ACTIVAR: True}


@then("el conjunto de funciones del esquema acceso que el rol ejecuta es exactamente esas dos")
def _solo_esas_dos(ctx: Escenario) -> None:
    assert _estado(ctx)["funciones_de_acceso"] == [ACTIVAR, CONSULTAR]


@then("PUBLIC no ejecuta ninguna de las dos")
def _public_no_ejecuta(ctx: Escenario) -> None:
    assert _estado(ctx)["de_public"] == {CONSULTAR: False, ACTIVAR: False}


@then(parsers.re(r'el rol no tiene SELECT, INSERT ni UPDATE sobre ninguna columna de "acceso\.enlace_activacion"'))
def _sin_permisos_sobre_enlaces(ctx: Escenario) -> None:
    assert _estado(ctx)["enlace"] == {"SELECT": False, "INSERT": False, "UPDATE": False}


@then(parsers.re(r'el rol no tiene INSERT, UPDATE ni DELETE sobre "acceso\.credencial"'))
def _sin_permisos_sobre_credencial(ctx: Escenario) -> None:
    assert _estado(ctx)["credencial"] == {"INSERT": False, "UPDATE": False, "DELETE": False}


# Escenarios 2 y 3

@when(parsers.re(r'el rol ejecuta "(?P<orden>[^"]+)"'))
def _rol_ejecuta_orden(ctx: Escenario, orden: str) -> None:
    E.intentar(ctx, orden, conexion=_conexion_del_rol(ctx))


@then(parsers.re(r'falla con SQLSTATE (?P<codigo>[0-9A-Z]+) y el nombre "(?P<nombre>[a-z_]+)"'))
def _falla_con_nombre(ctx: Escenario, codigo: str, nombre: str) -> None:
    error = _error(ctx)
    assert error.sqlstate == codigo, error.sqlstate
    assert nombre in str(error), "el mensaje no nombra la tabla"


@when(parsers.re(r'el rol ejecuta un UPDATE de acceso\.credencial con hash_clave HC1 para "(?P<correo>[^"]+)"'))
def _rol_actualiza_credencial(ctx: Escenario, correo: str) -> None:
    E.intentar(ctx, "UPDATE acceso.credencial SET hash_clave = %s WHERE usuario_id = %s",
               (E.hc(ctx, "HC1"), E.usuario_id(ctx, correo)), _conexion_del_rol(ctx))


@when("el rol ejecuta un INSERT en acceso.credencial para una cuenta COORDINADOR sin credencial")
def _rol_inserta_credencial(ctx: Escenario) -> None:
    coordinacion = int(ctx.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE rol = 'COORDINADOR' ORDER BY usuario_id LIMIT 1"))
    ctx.api.dueno.execute("DELETE FROM acceso.credencial WHERE usuario_id = %s", (coordinacion,))
    E.intentar(ctx, "INSERT INTO acceso.credencial (usuario_id, hash_clave) VALUES (%s, %s)",
               (coordinacion, E.hc(ctx, "HC1")), _conexion_del_rol(ctx))


@when("el rol ejecuta un UPDATE de acceso.enlace_activacion que pone expira_en un año después")
def _rol_actualiza_enlace(ctx: Escenario) -> None:
    E.intentar(ctx, "UPDATE acceso.enlace_activacion SET expira_en = expira_en + interval '1 year'", (), _conexion_del_rol(ctx))


@then(parsers.re(r"las tres sentencias fallan con SQLSTATE (?P<codigo>[0-9A-Z]+)"))
def _tres_fallan(ctx: Escenario, codigo: str) -> None:
    errores = _estado(ctx)["errores"]
    assert len(errores) == 3 and all(error is not None and error.sqlstate == codigo for error in errores), \
        [None if error is None else error.sqlstate for error in errores]


@then(parsers.re(r'la credencial de "(?P<correo>[^"]+)" sigue siendo (?P<nombre>HC[0-9])'))
def _credencial_sigue(ctx: Escenario, correo: str, nombre: str) -> None:
    assert ctx.uno("SELECT hash_clave FROM acceso.credencial WHERE usuario_id = %s", E.usuario_id(ctx, correo)) \
        == E.hc(ctx, nombre)


# Escenario 4

@when(parsers.re(r"se consulta pg_proc para acceso\.consultar_enlace\(text\) y acceso\.activar_cuenta\(text,text\)"))
def _consulta_pg_proc(ctx: Escenario) -> None:
    _estado(ctx)["funciones"] = {fila[0]: fila[1:] for fila in ctx.filas(
        "SELECT p.oid::regprocedure::text, p.prosecdef, p.proconfig, pg_get_userbyid(p.proowner), p.provolatile,"
        " pg_get_userbyid(c.relowner) FROM pg_proc p, pg_class c"
        " WHERE p.oid = ANY (ARRAY['acceso.consultar_enlace(text)'::regprocedure, 'acceso.activar_cuenta(text,text)'::regprocedure])"
        " AND c.oid = 'acceso.credencial'::regclass")}
    assert sorted(_estado(ctx)["funciones"]) == [ACTIVAR, CONSULTAR]


@then("las dos son SECURITY DEFINER")
def _son_security_definer(ctx: Escenario) -> None:
    assert [datos[0] for datos in _estado(ctx)["funciones"].values()] == [True, True]


@then(parsers.re(r'proconfig de cada una contiene "(?P<valor>[^"]+)"'))
def _proconfig(ctx: Escenario, valor: str) -> None:
    assert all(valor in datos[1] for datos in _estado(ctx)["funciones"].values())


@then("el dueño de cada una es el dueño de acceso.credencial y no es el rol de la aplicación")
def _duenos(ctx: Escenario) -> None:
    for dueno_de_la_funcion, dueno_de_la_tabla in ((datos[2], datos[4]) for datos in _estado(ctx)["funciones"].values()):
        assert dueno_de_la_funcion == dueno_de_la_tabla and dueno_de_la_funcion != _rol(ctx)


@then("acceso.activar_cuenta es VOLATILE")
def _volatil(ctx: Escenario) -> None:
    assert _estado(ctx)["funciones"][ACTIVAR][3] == "v"


# Escenario 5

@given(parsers.re(r'que el rol crea una tabla temporal "(?P<nombre>[a-z_]+)" con las mismas columnas'))
def _tabla_temporal(ctx: Escenario, nombre: str) -> None:
    _conexion_del_rol(ctx).execute(f"CREATE TEMP TABLE {nombre} (LIKE acceso.credencial)")


@when(parsers.re(r"el rol ejecuta acceso\.activar_cuenta con (?P<token>T[0-9]) y (?P<hash>HC[0-9])"))
def _rol_activa(ctx: Escenario, token: str, hash: str) -> None:
    e = _estado(ctx)
    e["antes"] = {
        "credencial": ctx.filas("SELECT usuario_id, hash_clave, actualizado_en FROM acceso.credencial ORDER BY usuario_id"),
        "sesion_411": ctx.filas("SELECT sesion_id, expira_en FROM acceso.sesion WHERE usuario_id = %s ORDER BY sesion_id",
                                E.usuario_id(ctx, D411))}
    e["resultados"].append(E.activar(_conexion_del_rol(ctx), E.token(ctx, token), E.hc(ctx, hash)))


@then(parsers.re(r'devuelve el usuario_id de "(?P<correo>[^"]+)"'))
def _devuelve_usuario(ctx: Escenario, correo: str) -> None:
    assert _estado(ctx)["resultados"][-1] == E.usuario_id(ctx, correo)


@then(parsers.re(r"acceso\.credencial de ese usuario tiene hash_clave igual a (?P<hash>HC[0-9])"))
def _credencial_igual(ctx: Escenario, hash: str) -> None:
    usuario = _estado(ctx)["resultados"][-1]
    assert ctx.uno("SELECT hash_clave FROM acceso.credencial WHERE usuario_id = %s", usuario) == E.hc(ctx, hash)


@then(parsers.re(r'la tabla temporal "(?P<nombre>[a-z_]+)" tiene 0 filas'))
def _temporal_vacia(ctx: Escenario, nombre: str) -> None:
    assert _conexion_del_rol(ctx).execute(f"SELECT count(*) FROM pg_temp.{nombre}").fetchone()[0] == 0


# Escenario 6

@then(parsers.re(r'acceso\.credencial de "(?P<correo>[^"]+)" cambia de HC0 a HC1 y su actualizado_en avanza'))
def _credencial_cambia(ctx: Escenario, correo: str) -> None:
    usuario = E.usuario_id(ctx, correo)
    antes = {fila[0]: fila for fila in _estado(ctx)["antes"]["credencial"]}[usuario]
    ahora = ctx.filas("SELECT hash_clave, actualizado_en FROM acceso.credencial WHERE usuario_id = %s", usuario)[0]
    assert antes[1] == E.hc(ctx, "HC0") and ahora[0] == E.hc(ctx, "HC1") and ahora[1] > antes[2]


@then("el enlace tiene usado_en distinto de nulo")
def _enlace_usado(ctx: Escenario) -> None:
    assert E.fila_del_enlace(ctx, "T1")[2] is not None


@then(parsers.re(r'las (?P<n>[0-9]+) sesiones de "(?P<correo>[^"]+)" tienen expira_en menor o igual que la hora de la base'))
def _sesiones_vencidas(ctx: Escenario, n: str, correo: str) -> None:
    assert E.vencidas(ctx, correo) == int(n) == len(E.expira_de_las_sesiones(ctx, correo))


@then(parsers.re(r'la sesión de "(?P<correo>[^"]+)" conserva su expira_en'))
def _sesion_conserva(ctx: Escenario, correo: str) -> None:
    assert ctx.filas("SELECT sesion_id, expira_en FROM acceso.sesion WHERE usuario_id = %s ORDER BY sesion_id",
                     E.usuario_id(ctx, correo)) == _estado(ctx)["antes"]["sesion_411"]


# Escenarios 7, 8 y 9

_CONCESION = re.compile(r"(?P<permiso>SELECT|INSERT|UPDATE(?: \([a-z_]+\))?) sobre (?P<tabla>acceso\.[a-z_]+)")


@given(parsers.re(r'que el dueño concede "(?P<concesion>[^"]+)" al rol desechable'))
def _concede(ctx: Escenario, concesion: str) -> None:
    rol = _rol(ctx)
    if concesion == "EXECUTE de otra función del esquema acceso":
        ctx.api.dueno.execute("CREATE FUNCTION acceso.otra_funcion_de_prueba() RETURNS integer LANGUAGE sql AS 'SELECT 1'")
        ctx.api.dueno.execute(f'GRANT EXECUTE ON FUNCTION acceso.otra_funcion_de_prueba() TO "{rol}"')
        return
    coincidencia = _CONCESION.fullmatch(concesion)
    assert coincidencia is not None, concesion
    ctx.api.dueno.execute(f'GRANT {coincidencia["permiso"]} ON {coincidencia["tabla"]} TO "{rol}"')


@given(parsers.re(r'que el dueño revoca EXECUTE de "(?P<funcion>[^"]+)" al rol desechable'))
def _revoca(ctx: Escenario, funcion: str) -> None:
    ctx.api.dueno.execute(f'REVOKE EXECUTE ON FUNCTION {funcion.replace(",", ", ")} FROM "{_rol(ctx)}"')


@given(parsers.re(r'que el dueño concede EXECUTE de "(?P<funcion>[^"]+)" a PUBLIC'))
def _concede_a_public(ctx: Escenario, funcion: str) -> None:
    ctx.api.dueno.execute(f"GRANT EXECUTE ON FUNCTION {funcion.replace(',', ', ')} TO PUBLIC")


@when(parsers.re(r"se (?:vuelve a correr|corre) el bloque DO de comprobación de crear_rol_app\.sql"))
def _corre_el_bloque(ctx: Escenario) -> None:
    _correr_bloque(ctx)


@then("falla con SQLSTATE P0001 y un mensaje que nombra el rol")
def _falla_p0001_con_rol(ctx: Escenario) -> None:
    error = _error(ctx)
    assert error.sqlstate == "P0001" and _rol(ctx) in str(error), str(error)


@then("falla con SQLSTATE P0001 porque el rol no ejecuta la función de activación")
def _falla_sin_execute(ctx: Escenario) -> None:
    error = _error(ctx)
    assert error.sqlstate == "P0001" and "no ejecuta alguna de ellas" in str(error), str(error)


@then("falla con SQLSTATE P0001 porque PUBLIC ejecuta una función SECURITY DEFINER")
def _falla_por_public(ctx: Escenario) -> None:
    error = _error(ctx)
    assert error.sqlstate == "P0001" and "PUBLIC ejecuta funciones SECURITY DEFINER" in str(error), str(error)


# Escenario 10

_SECDEF = ("SELECT p.oid::regprocedure::text FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
           " WHERE n.nspname IN ('abet', 'acceso') AND p.prosecdef AND has_function_privilege(%s, p.oid, 'EXECUTE')")


@when(parsers.re(r'se corre crear_roles_lectura\.sql y se consulta qué funciones SECURITY DEFINER de abet y de acceso ejecuta "(?P<rol>[a-z_]+)"'))
def _corre_roles_de_lectura(ctx: Escenario, rol: str) -> None:
    corrida = _psql(ctx, ctx.api.base, ROLES_DE_LECTURA)
    assert corrida.returncode == 0, corrida.stderr.strip() or corrida.stdout.strip()
    _estado(ctx)["secdef"] = [fila[0] for fila in ctx.filas(_SECDEF, rol)]


@then("no ejecuta ninguna")
def _no_ejecuta_ninguna(ctx: Escenario) -> None:
    assert _estado(ctx)["secdef"] == []


@then(parsers.re(r'si el dueño concede EXECUTE de "(?P<funcion>[^"]+)" a "(?P<rol>[a-z_]+)" la comprobación de crear_roles_lectura\.sql falla'))
def _comprobacion_de_lectura_falla(ctx: Escenario, funcion: str, rol: str) -> None:
    ctx.api.dueno.execute(f"GRANT EXECUTE ON FUNCTION {funcion} TO {rol}")
    corrida = _psql(ctx, ctx.api.base, ROLES_DE_LECTURA)
    assert corrida.returncode != 0 and "ejecuta una función SECURITY DEFINER" in corrida.stderr, corrida.stderr


# Escenario 11

@given("una base de V1_17 sin las funciones ni la tabla")
def _base_de_v1_17(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_18")
    assert ctx.uno("SELECT to_regclass('acceso.enlace_activacion') IS NULL") is True
    assert ctx.uno("SELECT to_regprocedure('acceso.activar_cuenta(text, text)') IS NULL") is True


@when("se corre crear_rol_app.sql con un rol desechable")
def _corre_crear_rol_app(ctx: Escenario) -> None:
    ctx.extras["corrida"] = _psql(ctx, ctx.api.base, ROL_APP, f"rol_app={_rol(ctx)}")


@then(parsers.re(r"termina sin error con el aviso \"Rol … listo, sin atributos de administración y con los permisos de la aplicación\""))
def _termina_con_aviso(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr
    assert f"Rol {_rol(ctx)} listo, sin atributos de administración y con los permisos de la aplicación" in corrida.stderr


@then("el rol no recibe ningún EXECUTE de acceso")
def _sin_execute_de_acceso(ctx: Escenario) -> None:
    assert ctx.filas("SELECT p.oid::regprocedure::text FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
                     " WHERE n.nspname = 'acceso' AND has_function_privilege(%s, p.oid, 'EXECUTE')", _rol(ctx)) == []


# Q24 y Q25

@when("se corre Q24")
def _corre_q24(ctx: Escenario) -> None:
    _correr_control(ctx, "Q24")


@when("se corre Q25")
def _corre_q25(ctx: Escenario) -> None:
    _correr_control(ctx, "Q25")


@when(parsers.re(r'el dueño pone activo igual a false a "(?P<correo>[^"]+)" y se corre Q24'))
def _baja_y_q24(ctx: Escenario, correo: str) -> None:
    E.poner_activo(ctx, correo, False)
    _estado(ctx)["de_baja"] = correo
    _correr_control(ctx, "Q24")


@given(parsers.re(r'el enlace de "(?P<correo>[^"]+)" (?P<resto>creado hace .*, sin ninguna fila en acceso\.credencial de esa cuenta)'))
def _enlace_usado_sin_credencial(ctx: Escenario, correo: str, resto: str) -> None:
    E.enlace_de_estado(ctx, correo, resto.split(", sin ninguna fila")[0])
    E.sin_credencial(ctx, correo)


@given("un enlace pendiente y vigente de una cuenta dada de baja")
def _pendiente_de_baja(ctx: Escenario) -> None:
    E.preparar(ctx)
    E.poner_activo(ctx, D410, False)


@then(parsers.re(r"devuelve (?:0 filas|el número 0)"))
def _devuelve_cero(ctx: Escenario) -> None:
    filas = _estado(ctx)["filas"]
    assert filas == [] or filas == [(0,)], filas


@then(parsers.re(r'devuelve 1 fila con (?P<de_esa>el usuario_id de esa cuenta y )?el motivo "(?P<motivo>[A-Z_]+)"'))
def _devuelve_una_fila(ctx: Escenario, de_esa: str | None, motivo: str) -> None:
    e = _estado(ctx)
    assert e["columnas"] == ["usuario_id", "motivo"], e["columnas"]
    assert len(e["filas"]) == 1 and e["filas"][0][1] == motivo, e["filas"]
    if de_esa:
        assert e["filas"][0][0] == E.usuario_id(ctx, e["de_baja"])


@then("ninguna columna de la fila es un correo")
def _sin_correo(ctx: Escenario) -> None:
    assert not any("@" in str(valor) for fila in _estado(ctx)["filas"] for valor in fila)


@when(parsers.re(r'el dueño inserta otro enlace pendiente de "(?P<correo>[^"]+)"'))
def _inserta_otro_pendiente(ctx: Escenario, correo: str) -> None:
    E.intentar(ctx, "INSERT INTO acceso.enlace_activacion (usuario_id, hash_token) VALUES (%s, %s)",
               (E.usuario_id(ctx, correo), E.hash_de("otro token de prueba")))


@then(parsers.re(r'la inserción falla con SQLSTATE (?P<codigo>[0-9]+) y la restricción "(?P<nombre>[a-z_]+)"'))
def _insercion_falla(ctx: Escenario, codigo: str, nombre: str) -> None:
    assert E.sqlstate_y_restriccion(ctx.error_directo) == (codigo, nombre)


@then("Q24 sigue devolviendo 0 filas")
def _q24_sigue_en_cero(ctx: Escenario) -> None:
    _correr_control(ctx, "Q24")
    assert _estado(ctx)["filas"] == []


@then(parsers.re(r"devuelve una sola fila con un solo número, (?P<numero>[0-9]+)"))
def _una_fila_un_numero(ctx: Escenario, numero: str) -> None:
    e = _estado(ctx)
    assert len(e["columnas"]) == 1 and e["filas"] == [(int(numero),)], (e["columnas"], e["filas"])


@then("la salida no contiene ningún correo")
def _salida_sin_correo(ctx: Escenario) -> None:
    assert not any("@" in str(valor) for fila in _estado(ctx)["filas"] for valor in fila)
    assert not any("@" in nombre for nombre in _estado(ctx)["columnas"])


@when(parsers.re(r"se ejecuta acceso\.activar_cuenta con el token de ese enlace y (?P<hash>HC[0-9]) y se corre Q25"))
def _activa_y_q25(ctx: Escenario, hash: str) -> None:
    e = _estado(ctx)
    e["resultados"].append(E.activar(_conexion_del_rol(ctx), E.token(ctx, e["ultimo_nombre"]), E.hc(ctx, hash)))
    assert e["resultados"][-1] is not None
    _correr_control(ctx, "Q25")


# controles_neon.sql

@when(parsers.re(r"se corre controles_neon\.sql(?: sobre la base sana)?"))
def _corre_controles(ctx: Escenario) -> None:
    ctx.extras["corrida"] = _psql(ctx, ctx.api.base, CONTROLES, "ON_ERROR_STOP=1")


@then(parsers.re(r'la salida lista "(?P<nombre>Q[0-9]{2})" con (?P<filas>[0-9]+) filas?'))
def _salida_lista(ctx: Escenario, nombre: str, filas: str) -> None:
    corrida = ctx.extras["corrida"]
    assert _filas_de_la_salida(corrida.stdout, nombre) == int(filas), corrida.stdout[-1500:]


@then(parsers.re(r'el mensaje final es "(?P<mensaje>RESULTADO: [^"]+)"'))
def _mensaje_final(ctx: Escenario, mensaje: str) -> None:
    corrida = ctx.extras["corrida"]
    lineas = corrida.stdout.splitlines()
    resultados = [linea for linea in lineas if linea.startswith("RESULTADO:")]
    # Desde V1_19 (spec 022, T323) una base que la trae corre también Q26 y su cierre nombra «Q01 a Q14, Q16 a Q24 y Q26».
    if any(linea.startswith("Q26.") for linea in lineas):
        mensaje = mensaje.replace("Q01 a Q14 y Q16 a Q24", "Q01 a Q14, Q16 a Q24 y Q26")
    # Desde V1_23 (spec 027, T866) una base que la trae corre también Q27 y su cierre la nombra después de Q26.
    if any(linea.startswith("Q27.") for linea in lineas):
        mensaje = mensaje.replace("Q16 a Q24 y Q26", "Q16 a Q24, Q26 y Q27")
    # Desde V1_24 (spec 025, T720) una base que la trae corre también Q28 y su cierre nombra «Q26 a Q28».
    if any(linea.startswith("Q28.") for linea in lineas):
        mensaje = mensaje.replace("Q16 a Q24, Q26 y Q27", "Q16 a Q24 y Q26 a Q28")
    # Desde V1_25 (spec 028, T964) una base que la trae corre también Q29 y su cierre nombra «Q26 a Q29».
    if any(linea.startswith("Q29.") for linea in lineas):
        mensaje = mensaje.replace("Q26 a Q28", "Q26 a Q29")
    # Desde V1_26 (spec 028, T983) una base que la trae corre también Q30 y su cierre nombra «Q26 a Q30».
    if any(linea.startswith("Q30.") for linea in lineas):
        mensaje = mensaje.replace("Q26 a Q29", "Q26 a Q30")
    assert resultados == [mensaje], (resultados, corrida.stderr[-500:])


@then("el script termina con error")
def _termina_con_error(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].returncode != 0


@given("una base de V1_17 sin la tabla acceso.enlace_activacion")
def _base_de_v1_17_sin_tabla(ctx: Escenario) -> None:
    _base_de_v1_17(ctx)


@then(parsers.re(r'la salida dice "(?P<texto>Q24 espera a V1_18[^"]+)"'))
def _salida_dice(ctx: Escenario, texto: str) -> None:
    assert texto == SIN_ENLACE
    assert texto in ctx.extras["corrida"].stdout.splitlines()


@then(parsers.re(r'el mensaje final nombra "(?P<nombre>Q01 a Q14 y Q16 a Q23)"'))
def _mensaje_nombra(ctx: Escenario, nombre: str) -> None:
    assert f"RESULTADO: {nombre} devuelven 0 filas." in ctx.extras["corrida"].stdout.splitlines()


@then("la salida termina sin error de SQL")
def _sin_error_de_sql(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0 and "ERROR" not in corrida.stderr, corrida.stderr


# pruebas.sql

@when("db/pruebas/correr_pruebas.sh corre pruebas.sql sobre la base sembrada")
def _lee_pruebas_sql(ctx: Escenario) -> None:
    # correr_pruebas.sh corre pruebas.sql entero sobre su base de ensayo, y esa corrida es la de test_base_neon_feature.py y la
    # del cierre de T023. Aquí se comprueba lo que la corrida exige de este archivo: los dos avisos, la lista de ceros y que
    # controles_neon.sql traiga las mismas consultas.
    ctx.extras["pruebas"] = PRUEBAS_SQL.read_text(encoding="utf-8")
    ctx.extras["controles"] = CONTROLES.read_text(encoding="utf-8")


@then(parsers.re(r'la salida contiene los avisos "ok Q24" y "ok Q25"'))
def _avisos_de_q24_y_q25(ctx: Escenario) -> None:
    pruebas = ctx.extras["pruebas"]
    assert re.search(r"RAISE NOTICE 'ok Q24 ", pruebas) and re.search(r"RAISE NOTICE 'ok Q25 ", pruebas)


@then("la comparación de controles de pruebas.sql incluye a Q24 en su lista de ceros y no incluye a Q25")
def _lista_de_ceros(ctx: Escenario) -> None:
    pruebas = ctx.extras["pruebas"]
    lista = pruebas.split("CREATE TEMP TABLE control_cero", 1)[1].split("CREATE TEMP TABLE control_informativo", 1)[0]
    nombres = re.findall(r"^\('(Q[0-9]{2})', '", lista, flags=re.M)
    assert "Q24" in nombres and "Q25" not in nombres, nombres
    assert nombres == [f"Q{n:02d}" for n in (*range(1, 15), *range(16, 25), 26, 27, 28, 29, 30)], nombres
    controles = ctx.extras["controles"]
    assert re.sub(r"\s+", " ", _consulta_de_control("Q24")) in re.sub(r"\s+", " ", pruebas)
    assert "\\set q24 :ROW_COUNT" in controles and "\\set q25" not in controles


# Respaldo

@when("se lee db/herramientas/respaldar_neon.sh")
def _lee_el_respaldo(ctx: Escenario) -> None:
    ctx.extras["respaldo"] = RESPALDO.read_text(encoding="utf-8")


@then(parsers.re(r'la lista ACCESO_SIN_DATOS contiene "(?P<tabla>[a-z_]+)"'))
def _lista_sin_datos(ctx: Escenario, tabla: str) -> None:
    lista = re.search(r"^ACCESO_SIN_DATOS=\(([^)]*)\)", ctx.extras["respaldo"], flags=re.M)
    assert lista is not None and tabla in lista.group(1).split(), lista


def _historial_de_flyway(ctx: Escenario, hasta: str) -> None:
    """Historial de Flyway en abet, como lo deja Flyway en Neon, con la migración más alta que la base tiene. La base desechable
    se arma con psql y no trae esa tabla, que el respaldo exige."""
    ctx.api.dueno.execute(
        "CREATE TABLE abet.flyway_schema_history (installed_rank integer PRIMARY KEY, version text, description text NOT NULL,"
        " type text NOT NULL, script text NOT NULL, checksum integer, installed_by text NOT NULL,"
        " installed_on timestamptz NOT NULL DEFAULT now(), execution_time integer NOT NULL, success boolean NOT NULL)")
    scripts = [("1.17", "clasificacion de causas y acciones", "V1_17__clasificacion_de_causas_y_acciones.sql")]
    if hasta in ("1.18", "1.26"):
        scripts.append(("1.18", "enlace de activacion", "V1_18__enlace_de_activacion.sql"))
    if hasta == "1.26":
        scripts.append(("1.26", "mensajes", "V1_26__mensajes.sql"))
    for rango, (version, descripcion, guion) in enumerate(scripts, start=1):
        ctx.api.dueno.execute("INSERT INTO abet.flyway_schema_history (installed_rank, version, description, type, script,"
                              " installed_by, execution_time, success) VALUES (%s, %s, %s, 'SQL', %s, 'prueba', 1, true)",
                              (rango, version, descripcion, guion))


def _respaldar(ctx: Escenario, carpeta: Path) -> subprocess.CompletedProcess[str]:
    """respaldar_neon.sh sobre la base del escenario, que vive en el clúster desechable, con una clave de cifrado inventada."""
    entorno = ctx.plantillas.base_desechable._entorno()
    mayor = str(ctx.uno("SHOW server_version_num"))[:2]
    entorno_del_respaldo = {**entorno, "NEON_HOST": entorno["PGHOST"], "NEON_DB": ctx.api.base.nombre,
                            "NEON_DB_USER": entorno.get("PGUSER", "postgres"), "NEON_DB_PASSWORD": "sin-clave-en-el-cluster-desechable",
                            "RESPALDO_CLAVE": CLAVE_DE_PRUEBA, "PGSSLMODE": "disable", "PGSSLROOTCERT": "/dev/null",
                            "PG_MAYOR": mayor}
    return subprocess.run(["bash", str(RESPALDO), str(carpeta)], env=entorno_del_respaldo, capture_output=True, text=True,
                          check=False, timeout=600)


@contextmanager
def _restaurada(ctx: Escenario, carpeta: Path) -> Iterator[psycopg.Connection[Any]]:
    """La base que sale de restaurar el único respaldo de la carpeta, con la orden de db/README.md, que se borra al terminar."""
    base = ctx.api.base
    entorno = ctx.plantillas.base_desechable._entorno()
    cifrado = next(carpeta.glob("*.dump.gpg"))
    volcado = carpeta.parent / "respaldo.dump"
    descifrado = subprocess.run(["gpg", "--batch", "--yes", "--quiet", "--pinentry-mode", "loopback", "--passphrase-fd", "0",
                                 "--no-symkey-cache", "--decrypt", "--output", str(volcado), str(cifrado)],
                                input=CLAVE_DE_PRUEBA + "\n", env=entorno, capture_output=True, text=True, check=False,
                                timeout=300)
    assert descifrado.returncode == 0, descifrado.stderr
    destino = f"{base.nombre}_restaurada"
    servidor = make_conninfo(base.conexion, dbname="postgres")
    with psycopg.connect(servidor, autocommit=True) as conexion:
        conexion.execute(f'CREATE DATABASE "{destino}"')
    try:
        restaura = subprocess.run(["pg_restore", "--no-owner", "--no-privileges", "--exit-on-error", "--single-transaction",
                                   f"--dbname={destino}", str(volcado)],
                                  env=entorno, capture_output=True, text=True, check=False, timeout=300)
        assert restaura.returncode == 0, restaura.stderr[-1500:]
        with psycopg.connect(make_conninfo(base.conexion, dbname=destino), autocommit=True) as restaurada:
            yield restaurada
    finally:
        with psycopg.connect(servidor, autocommit=True) as conexion:
            conexion.execute(f'DROP DATABASE IF EXISTS "{destino}" WITH (FORCE)')


@then("un respaldo de la base de ensayo con un enlace pendiente restaura la tabla acceso.enlace_activacion con 0 filas")
def _respaldo_restaura_sin_filas(ctx: Escenario) -> None:
    carpeta = ctx.request.getfixturevalue("tmp_path") / "respaldos"
    assert ctx.uno("SELECT count(*) FROM acceso.enlace_activacion WHERE usado_en IS NULL AND anulado_en IS NULL") >= 1
    _historial_de_flyway(ctx, "1.18")
    corrida = _respaldar(ctx, carpeta)
    assert corrida.returncode == 0, corrida.stderr[-1500:] + corrida.stdout[-1500:]
    assert "ok acceso.enlace_activacion llega con su definición y sin datos" in corrida.stdout.splitlines()
    with _restaurada(ctx, carpeta) as restaurada:
        assert restaurada.execute("SELECT count(*) FROM acceso.enlace_activacion").fetchone()[0] == 0
        assert restaurada.execute("SELECT count(*) FROM acceso.usuario_autorizado").fetchone()[0] > 0


# Pruebas de respaldar_neon.sh que el .feature no nombra: la corrida que migrar_018.sh hace antes de V1_18 no falla por la
# tabla que todavía no existe, y una tabla que desaparece después de V1_18 sí detiene el respaldo.

def test_el_respaldo_anterior_a_v1_18_no_exige_la_tabla(ctx: Escenario, tmp_path: Path) -> None:
    ctx.crear_base("antes_de_v1_18")
    _historial_de_flyway(ctx, "1.17")
    corrida = _respaldar(ctx, tmp_path / "respaldos")
    assert corrida.returncode == 0, corrida.stderr[-1500:] + corrida.stdout[-1500:]
    assert "ok acceso.enlace_activacion es de V1_18 y esta base todavía no la tiene, así que el respaldo no la exige" \
        in corrida.stdout.splitlines()
    assert "ok acceso.credencial llega con su definición y sin datos" in corrida.stdout.splitlines()


def test_el_respaldo_con_v1_18_sin_la_tabla_se_detiene(ctx: Escenario, tmp_path: Path) -> None:
    E.preparar(ctx)
    _historial_de_flyway(ctx, "1.18")
    ctx.api.dueno.execute("ALTER TABLE acceso.enlace_activacion RENAME TO enlace_activacion_renombrada")
    corrida = _respaldar(ctx, tmp_path / "respaldos")
    assert corrida.returncode == 1 and "El respaldo no trae la tabla acceso.enlace_activacion" in corrida.stderr
    assert list((tmp_path / "respaldos").glob("*.gpg")) == []


# Spec 028 (T978, FR-384 y US-391). El respaldo que excluye las tres tablas de mensajes se publica con la entrega 1, antes de que V1_26
# las cree. Las pruebas usan las tablas de V1_26 y las borran donde la base debe ser anterior o estar incompleta.
MENSAJES = ("conversacion", "mensaje", "conversacion_lectura")


TEXTOS_DE_MENSAJES = ("primer texto inventado", "segundo texto inventado")


def _una_conversacion_leida(ctx: Escenario) -> None:
    ctx.api.dueno.execute("""
        WITH u AS (INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES ('docente.respaldo@example.invalid', 'PROFESOR')
                   RETURNING usuario_id)
        INSERT INTO acceso.conversacion (periodo_id, asignatura_id, profesor_id)
        SELECT (SELECT min(periodo_id) FROM abet.periodo), (SELECT min(asignatura_id) FROM abet.asignatura), usuario_id FROM u""")
    ctx.api.dueno.execute("""
        INSERT INTO acceso.mensaje (conversacion_id, autor_id, lado, texto, clave_envio)
        SELECT conversacion_id, profesor_id, 'PROFESOR', unnest(%s::text[]), gen_random_uuid() FROM acceso.conversacion""",
                          (list(TEXTOS_DE_MENSAJES),))
    ctx.api.dueno.execute("""
        INSERT INTO acceso.conversacion_lectura
        SELECT conversacion_id, autor_id, max(mensaje_id) FROM acceso.mensaje GROUP BY conversacion_id, autor_id""")
    assert [ctx.api.uno(f"SELECT count(*) FROM acceso.{tabla}") for tabla in MENSAJES] == [1, 2, 1]


def test_el_respaldo_anterior_a_v1_26_nombra_las_tres_tablas_que_no_exige(ctx: Escenario, tmp_path: Path) -> None:
    E.preparar(ctx)
    ctx.api.dueno.execute("DROP TABLE acceso.conversacion_lectura, acceso.mensaje, acceso.conversacion")
    _historial_de_flyway(ctx, "1.18")
    corrida = _respaldar(ctx, tmp_path / "respaldos")
    assert corrida.returncode == 0, corrida.stderr[-1500:] + corrida.stdout[-1500:]
    lineas = corrida.stdout.splitlines()
    for tabla in MENSAJES:
        assert f"ok acceso.{tabla} es de V1_26 y esta base todavía no la tiene, así que el respaldo no la exige" in lineas
    assert "ok acceso.enlace_activacion llega con su definición y sin datos" in lineas


def test_el_respaldo_con_v1_26_lleva_la_definicion_de_los_mensajes_sin_sus_datos(ctx: Escenario, tmp_path: Path) -> None:
    E.preparar(ctx)
    _historial_de_flyway(ctx, "1.26")
    _una_conversacion_leida(ctx)
    corrida = _respaldar(ctx, tmp_path / "respaldos")
    assert corrida.returncode == 0, corrida.stderr[-1500:] + corrida.stdout[-1500:]
    for tabla in MENSAJES:
        assert f"ok acceso.{tabla} llega con su definición y sin datos" in corrida.stdout.splitlines()


def test_restaurar_devuelve_las_tablas_de_mensajes_vacias_y_sin_permisos(ctx: Escenario, tmp_path: Path) -> None:
    """La guía «Restaurar un respaldo» de db/README.md, con dos mensajes en el origen (T986, US-398)."""
    E.preparar(ctx)
    _historial_de_flyway(ctx, "1.26")
    _una_conversacion_leida(ctx)
    corrida = _respaldar(ctx, tmp_path / "respaldos")
    assert corrida.returncode == 0, corrida.stderr[-1500:] + corrida.stdout[-1500:]
    with _restaurada(ctx, tmp_path / "respaldos") as restaurada:
        volcado = (tmp_path / "respaldo.dump").read_bytes()
        assert not any(texto.encode() in volcado for texto in TEXTOS_DE_MENSAJES)
        assert [restaurada.execute(f"SELECT count(*) FROM acceso.{tabla}").fetchone()[0] for tabla in MENSAJES] == [0, 0, 0]
        # La definición llega entera, con el rechazo de códigos de la base.
        assert restaurada.execute("SELECT count(*) FROM pg_constraint WHERE conname = 'ck_mensaje_sin_codigos'").fetchone()[0] == 1

        def lee_la_aplicacion() -> bool:
            [(puede,)] = restaurada.execute("SELECT has_table_privilege(%s, 'acceso.mensaje', 'SELECT')", (ctx.api.base.rol_app,))
            return puede

        assert not lee_la_aplicacion()

        def reponer_permisos() -> subprocess.CompletedProcess[str]:
            return subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-v", f"rol_app={ctx.api.base.rol_app}",
                                   "-d", restaurada.info.dbname, "-f", str(ROL_APP)],
                                  env=ctx.plantillas.base_desechable._entorno(), capture_output=True, text=True, check=False, timeout=120)

        # Sin el retiro que pide la guía, el guion se detiene, porque el respaldo pierde el REVOKE de V1_18.
        detenida = reponer_permisos()
        assert detenida.returncode != 0 and "PUBLIC ejecuta funciones SECURITY DEFINER" in detenida.stderr
        [retiro] = re.findall(r"^REVOKE ALL ON FUNCTION .* FROM PUBLIC;$", (RAIZ / "db" / "README.md").read_text(encoding="utf-8"), re.M)
        restaurada.execute(retiro)
        repuesta = reponer_permisos()
        assert repuesta.returncode == 0, repuesta.stderr[-1500:]
        assert lee_la_aplicacion()
        lectores = restaurada.execute("SELECT count(*) FROM pg_roles WHERE rolname IN ('abet_lectura', 'powerbi_lectura')"
                                      " AND has_table_privilege(oid, 'acceso.mensaje', 'SELECT')").fetchone()
        assert lectores == (0,)


@pytest.mark.parametrize("ausente", MENSAJES)
def test_el_respaldo_con_v1_26_sin_una_de_sus_tablas_se_detiene(ctx: Escenario, tmp_path: Path, ausente: str) -> None:
    E.preparar(ctx)
    _historial_de_flyway(ctx, "1.26")
    ctx.api.dueno.execute(f"DROP TABLE acceso.{ausente} CASCADE")
    corrida = _respaldar(ctx, tmp_path / "respaldos")
    assert corrida.returncode == 1 and f"El respaldo no trae la tabla acceso.{ausente};" in corrida.stderr
    assert list((tmp_path / "respaldos").glob("*.gpg")) == []
