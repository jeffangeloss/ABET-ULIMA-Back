"""Pasos de base_enlace.feature (spec 018, T020 y T021, US-157, US-158 y US-159).

El .feature manda. Los 29 escenarios corren aquí con pytest-bdd, cada uno en una base desechable propia del clúster de
tests/cluster_desechable.py, nunca en localhost:5432 ni en Neon. La tabla acceso.enlace_activacion y las funciones
acceso.consultar_enlace y acceso.activar_cuenta las escribe el dueño de la base con la conexión directa, como lo hará
db/herramientas/generar_enlaces.sql, y cada «Entonces» se comprueba con una consulta a la base, sin dobles. Los dos escenarios
de uso simultáneo usan dos conexiones de psycopg y un hilo (AD-234). Los tokens, los hashes SHA-256 (H1...) y los hashes
Argon2id (HC1...) los arma tests/activacion_de_prueba.py y no se escriben en ningún archivo.
"""

from __future__ import annotations

import hashlib
import re
import threading
import time
from datetime import timedelta
from typing import Any

import psycopg
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
E = __import__("sys").modules["activacion_de_prueba"]
CARPETA = "specs/018-activacion-por-enlace/aceptacion"
BASE = f"{CARPETA}/base_enlace.feature"
D410, D411 = "docente410@example.invalid", "docente411@example.invalid"


# Escenarios

@scenario(BASE, "Un enlace con hash de 64 caracteres hexadecimales entra con vigencia de 7 días por omisión")
def test_hash_valido_con_vigencia_por_omision() -> None:
    """US-157, SC-035."""


@scenario(BASE, "Un token en claro no entra como hash")
def test_un_token_en_claro_no_entra() -> None:
    """US-157, SC-035."""


@scenario(BASE, "Un hash que no tiene 64 minúsculas hexadecimales no entra")
def test_hash_mal_formado() -> None:
    """US-157, SC-035, con sus cinco Ejemplos."""


@scenario(BASE, "El mismo hash no se repite ni entre cuentas distintas")
def test_hash_unico() -> None:
    """US-157, SC-035."""


@scenario(BASE, "Una cuenta no tiene dos enlaces pendientes")
def test_un_solo_pendiente() -> None:
    """US-157, SC-035."""


@scenario(BASE, "Un enlace usado o anulado deja lugar a uno nuevo")
def test_usado_o_anulado_deja_lugar() -> None:
    """US-157, SC-035."""


@scenario(BASE, "La vigencia tiene un tope de 14 días y no se invierte")
def test_tope_de_vigencia() -> None:
    """US-157, SC-035, con sus cuatro Ejemplos."""


@scenario(BASE, "Un enlace no se marca como usado fuera de su vigencia")
def test_uso_dentro_de_la_vigencia() -> None:
    """US-157, SC-035, con sus tres Ejemplos."""


@scenario(BASE, "Un enlace no se marca como usado y anulado a la vez")
def test_no_usado_y_anulado() -> None:
    """US-157, SC-035."""


@scenario(BASE, "Un enlace no se anula antes de crearse")
def test_no_anulado_antes_de_crearse() -> None:
    """US-157, SC-035."""


@scenario(BASE, "Un enlace de una cuenta que no existe no entra")
def test_cuenta_inexistente() -> None:
    """US-157, SC-035."""


@scenario(BASE, "La tabla no tiene columna de token ni de contacto y sus comentarios lo dicen")
def test_columnas_y_comentarios() -> None:
    """US-157, SC-035."""


@scenario(BASE, "El SHA-256 de Python y el de PostgreSQL coinciden")
def test_sha256_coincide() -> None:
    """US-157, SC-035, AD-206."""


@scenario(BASE, "Un enlace vigente devuelve el correo de su cuenta")
def test_consulta_vigente() -> None:
    """US-158, SC-036."""


@scenario(BASE, "Abrir el enlace no lo gasta")
def test_consultar_no_gasta() -> None:
    """US-158, SC-036."""


@scenario(BASE, "Un enlace que no sirve devuelve NULL sin revelar por qué")
def test_consulta_que_no_sirve() -> None:
    """US-158, SC-036, con sus cinco Ejemplos."""


@scenario(BASE, "Un token fuera de 1 a 128 caracteres devuelve NULL")
def test_consulta_fuera_de_largo() -> None:
    """US-158, SC-036, con sus tres Ejemplos."""


@scenario(BASE, "Un token de 128 caracteres sí se consulta")
def test_consulta_de_128() -> None:
    """US-158, SC-036."""


@scenario(BASE, "La consulta no deja leer la tabla")
def test_consulta_devuelve_un_texto() -> None:
    """US-158, SC-036."""


@scenario(BASE, "El primer uso escribe la credencial, gasta el enlace y devuelve la cuenta")
def test_primer_uso() -> None:
    """US-159, SC-037."""


@scenario(BASE, "La credencial, el uso y el cierre de sesiones llevan la misma hora")
def test_una_sola_hora() -> None:
    """US-159, SC-037."""


@scenario(BASE, "El segundo uso del mismo enlace no hace nada")
def test_segundo_uso() -> None:
    """US-159, SC-037."""


@scenario(BASE, "Dos usos simultáneos, gana uno")
def test_dos_usos_simultaneos() -> None:
    """US-159, SC-037, AD-234."""


@scenario(BASE, "El segundo uso espera el bloqueo de la fila y no se adelanta")
def test_el_segundo_espera_el_bloqueo() -> None:
    """US-159, SC-037, AD-234."""


@scenario(BASE, "Un enlace que vence mientras el segundo uso espera no sirve")
def test_vence_mientras_espera() -> None:
    """US-159, SC-037."""


@scenario(BASE, "Un enlace que no sirve no cambia nada")
def test_activar_con_enlace_que_no_sirve() -> None:
    """US-159, SC-037, con sus cuatro Ejemplos."""


@scenario(BASE, "Un token fuera de 1 a 128 caracteres no activa nada")
def test_activar_fuera_de_largo() -> None:
    """US-159, SC-037."""


@scenario(BASE, "Un hash que no es Argon2id deshace todo")
def test_hash_que_no_es_argon2id() -> None:
    """US-159, SC-037."""


@scenario(BASE, "La activación cierra las sesiones de la cuenta y no las de otra")
def test_cierra_solo_las_sesiones_de_la_cuenta() -> None:
    """US-159, SC-037."""


# Ayudas

def _e(ctx: Escenario) -> dict[str, Any]:
    return E.estado(ctx)


def _hash(ctx: Escenario, n: str) -> str:
    return E.hash_de(E.token(ctx, f"T{n}"))


def _fila(ctx: Escenario, nombre: str = "T1") -> tuple[Any, ...]:
    return E.fila_del_enlace(ctx, nombre)


def _credencial(ctx: Escenario, correo: str) -> tuple[Any, ...] | None:
    filas = ctx.filas("SELECT hash_clave, actualizado_en FROM acceso.credencial c JOIN acceso.usuario_autorizado u"
                      " USING (usuario_id) WHERE u.correo = %s", correo)
    return filas[0] if filas else None


def _insertar(ctx: Escenario, correo: str, hash_token: str, **columnas: str) -> None:
    ctx.intentar_orden = None
    nombres = {"creado": "creado_en", "expira": "expira_en"}
    lista = "".join(f", {nombres[c]}" for c in columnas)
    valores = "".join(f", {v}" for v in columnas.values())
    E.intentar(ctx, f"INSERT INTO acceso.enlace_activacion (usuario_id, hash_token{lista})"
                    f" SELECT usuario_id, %s{valores} FROM acceso.usuario_autorizado WHERE correo = %s", (hash_token, correo))


def _resultado(ctx: Escenario) -> Any:
    return _e(ctx)["resultados"][-1]


# Antecedentes

@given("la base de ensayo con las migraciones hasta V1_18")
def _base_de_ensayo(ctx: Escenario) -> None:
    E.preparar(ctx)


@given("la tabla acceso.enlace_activacion vacía")
def _tabla_vacia(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM acceso.enlace_activacion") == 0


# US-157. Inserciones y restricciones

@when(parsers.re(r'el dueño inserta (?:un|otro) enlace de "(?P<correo>[^"]+)" con hash_token H(?P<n>[0-9])'
                 r'(?: y sin fijar creado_en ni expira_en)?'))
def _inserta_con_hash(ctx: Escenario, correo: str, n: str) -> None:
    _insertar(ctx, correo, _hash(ctx, n))


@when(parsers.re(r'el dueño inserta un enlace con hash_token igual al token T1 de 43 caracteres'))
def _inserta_el_token(ctx: Escenario) -> None:
    assert len(E.token(ctx, "T1")) == 43
    _insertar(ctx, D410, E.token(ctx, "T1"))


_VARIANTES = {
    "H1 en mayúsculas": lambda h: h.upper(),
    "H1 sin su último carácter": lambda h: h[:-1],
    "H1 con un carácter más": lambda h: h + "a",
    "H1 con la letra g en lugar de un dígito": lambda h: "g" + h[1:],
    "cadena vacía": lambda h: "",
}


@when(parsers.re(r'el dueño inserta un enlace con hash_token "(?P<variante>[^"]+)"'))
def _inserta_variante(ctx: Escenario, variante: str) -> None:
    _insertar(ctx, D410, _VARIANTES[variante](_hash(ctx, "1")))


@when(parsers.re(r'el dueño inserta un enlace con usuario_id 999999 y hash_token H1'))
def _inserta_sin_cuenta(ctx: Escenario) -> None:
    E.intentar(ctx, "INSERT INTO acceso.enlace_activacion (usuario_id, hash_token) VALUES (999999, %s)", (_hash(ctx, "1"),))


@when(parsers.re(r'el dueño inserta un enlace con creado_en hace 1 día y expira_en "(?P<expira>[^"]+)"'))
def _inserta_con_vigencia(ctx: Escenario, expira: str) -> None:
    desfase = {"exactamente 14 días después de creado_en": "14 days", "14 días y 1 segundo después de creado_en":
               "14 days 1 second", "un segundo antes de creado_en": "-1 second", "igual a creado_en": "0 seconds"}[expira]
    # now() vale lo mismo en toda la sentencia, así que creado_en y expira_en parten de la misma hora.
    _insertar(ctx, D410, _hash(ctx, "1"), creado="now() - interval '1 day'",
              expira=f"now() - interval '1 day' + interval '{desfase}'")


@then("la inserción termina sin error")
def _termina_sin_error(ctx: Escenario) -> None:
    assert ctx.error_directo is None, ctx.error_directo.sqlstate


@then("las dos inserciones terminan sin error")
def _las_dos_sin_error(ctx: Escenario) -> None:
    errores = _e(ctx)["errores"]
    assert len(errores) == 2 and errores == [None, None]


@then(parsers.re(r'la (?:inserción|actualización) falla con SQLSTATE (?P<codigo>[0-9]+) y la restricción "(?P<nombre>[a-z_]+)"'))
def _falla_con_restriccion(ctx: Escenario, codigo: str, nombre: str) -> None:
    assert E.sqlstate_y_restriccion(ctx.error_directo) == (codigo, nombre)


@then(parsers.re(r'"la (?P<que>inserción|actualización) (?P<resultado>.+)"'))
def _resultado_del_ejemplo(ctx: Escenario, que: str, resultado: str) -> None:
    if resultado == "termina sin error":
        assert ctx.error_directo is None, ctx.error_directo.sqlstate
        return
    coincidencia = re.fullmatch(r'falla con SQLSTATE ([0-9]+) y la restricción "([a-z_]+)"', resultado)
    assert coincidencia, resultado
    assert E.sqlstate_y_restriccion(ctx.error_directo) == (coincidencia[1], coincidencia[2])


@then("la tabla acceso.enlace_activacion tiene 1 fila con usado_en nulo y anulado_en nulo")
def _una_fila_pendiente(ctx: Escenario) -> None:
    assert ctx.filas("SELECT usado_en IS NULL, anulado_en IS NULL FROM acceso.enlace_activacion") == [(True, True)]


@then("expira_en de esa fila es creado_en más 7 días")
def _siete_dias(ctx: Escenario) -> None:
    assert ctx.uno("SELECT expira_en - creado_en FROM acceso.enlace_activacion") == timedelta(days=7)


@then("la tabla acceso.enlace_activacion sigue con 0 filas")
def _sigue_vacia(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM acceso.enlace_activacion") == 0


@then("cada cuenta tiene 1 enlace pendiente")
def _cada_cuenta_un_pendiente(ctx: Escenario) -> None:
    assert ctx.filas("SELECT count(*) FROM acceso.enlace_activacion WHERE usado_en IS NULL AND anulado_en IS NULL"
                     " GROUP BY usuario_id ORDER BY 1") == [(1,), (1,)]


@when(parsers.re(r'el dueño actualiza usado_en a "(?P<cuando>[^"]+)"'))
def _actualiza_usado(ctx: Escenario, cuando: str) -> None:
    expresion = {"un instante dentro de la vigencia": "creado_en + interval '1 day'",
                 "un segundo después de expira_en": "expira_en + interval '1 second'",
                 "un segundo antes de creado_en": "creado_en - interval '1 second'"}[cuando]
    E.intentar(ctx, f"UPDATE acceso.enlace_activacion SET usado_en = {expresion} WHERE hash_token = %s", (_hash(ctx, "1"),))


@when("el dueño actualiza usado_en y anulado_en en la misma fila")
def _actualiza_las_dos(ctx: Escenario) -> None:
    E.intentar(ctx, "UPDATE acceso.enlace_activacion SET usado_en = creado_en + interval '1 hour',"
                    " anulado_en = creado_en + interval '1 hour' WHERE hash_token = %s", (_hash(ctx, "1"),))


@when("el dueño actualiza anulado_en a un segundo antes de creado_en")
def _anula_antes_de_crear(ctx: Escenario) -> None:
    E.intentar(ctx, "UPDATE acceso.enlace_activacion SET anulado_en = creado_en - interval '1 second' WHERE hash_token = %s",
               (_hash(ctx, "1"),))


# US-157. Columnas, comentarios y SHA-256

@when("se consultan las columnas de acceso.enlace_activacion en information_schema.columns")
def _consulta_columnas(ctx: Escenario) -> None:
    _e(ctx)["columnas"] = [f[0] for f in ctx.filas(
        "SELECT column_name FROM information_schema.columns WHERE table_schema = 'acceso'"
        " AND table_name = 'enlace_activacion' ORDER BY ordinal_position")]


@then(parsers.re(r'el conjunto de nombres es exactamente "(?P<lista>[^"]+)"'))
def _conjunto_de_nombres(ctx: Escenario, lista: str) -> None:
    assert set(_e(ctx)["columnas"]) == set(lista.split(", ")) and len(_e(ctx)["columnas"]) == len(lista.split(", "))


@then("ninguna columna se llama token, enlace, url, correo ni clave")
def _sin_columnas_de_contacto(ctx: Escenario) -> None:
    assert not {"token", "enlace", "url", "correo", "clave"} & set(_e(ctx)["columnas"])


@then(parsers.re(r'el comentario de la tabla y el de la columna hash_token contienen "(?P<texto>[^"]+)"'))
def _comentarios(ctx: Escenario, texto: str) -> None:
    tabla = ctx.uno("SELECT obj_description('acceso.enlace_activacion'::regclass, 'pg_class')")
    columna = ctx.uno("SELECT col_description('acceso.enlace_activacion'::regclass, a.attnum) FROM pg_attribute a"
                      " WHERE a.attrelid = 'acceso.enlace_activacion'::regclass AND a.attname = 'hash_token'")
    assert texto in tabla and texto in columna


@given(parsers.re(r'un token T1 generado con secrets\.token_urlsafe\(32\) que contiene los caracteres "-" y "_"'))
def _token_con_guiones(ctx: Escenario) -> None:
    token = E.token(ctx, "T1", con_guiones=True)
    assert "-" in token and "_" in token


@when(parsers.re(r"se calcula hashlib\.sha256 de T1 en UTF-8 y encode\(sha256\(convert_to\(T1, 'UTF8'\)\), 'hex'\) en la base"))
def _calcula_los_dos(ctx: Escenario) -> None:
    token = E.token(ctx, "T1")
    _e(ctx)["sha"] = (hashlib.sha256(token.encode("utf-8")).hexdigest(),
                      ctx.uno("SELECT encode(pg_catalog.sha256(pg_catalog.convert_to(%s, 'UTF8')), 'hex')", token))


@then("los dos resultados son iguales y tienen 64 caracteres hexadecimales en minúscula")
def _iguales(ctx: Escenario) -> None:
    python, base = _e(ctx)["sha"]
    assert python == base and re.fullmatch(r"[0-9a-f]{64}", python)


@then("un enlace insertado con el hash de Python se encuentra con acceso.consultar_enlace(T1)")
def _se_encuentra(ctx: Escenario) -> None:
    E.cuenta(ctx, D410)
    E.insertar_enlace(ctx, D410, _e(ctx)["sha"][0], E.tiempos("creado hace 1 hora, que vence en 7 días"))
    assert E.consultar(ctx.api.dueno, E.token(ctx, "T1")) == D410


# US-158. acceso.consultar_enlace

@when(parsers.re(r'se ejecuta acceso\.consultar_enlace con T1(?P<veces> tres veces seguidas)?'))
def _consulta_t1(ctx: Escenario, veces: str | None) -> None:
    for _ in range(3 if veces else 1):
        _e(ctx)["resultados"].append(E.consultar(ctx.api.dueno, E.token(ctx, "T1")))


@when("se ejecuta acceso.consultar_enlace con el token de ese enlace")
def _consulta_el_token_del_enlace(ctx: Escenario) -> None:
    e = _e(ctx)
    e["antes_fila"] = ctx.filas("SELECT * FROM acceso.enlace_activacion ORDER BY enlace_id")
    e["resultados"].append(E.consultar(ctx.api.dueno, e["ultimo_token"]))


@when(parsers.re(r'se ejecuta acceso\.consultar_enlace con un token de "(?P<largo>[0-9]+)" caracteres'))
def _consulta_de_largo(ctx: Escenario, largo: str) -> None:
    _e(ctx)["resultados"].append(E.consultar(ctx.api.dueno, "a" * int(largo)))


@when("se ejecuta acceso.consultar_enlace con ese token")
def _consulta_ese_token(ctx: Escenario) -> None:
    _e(ctx)["resultados"].append(E.consultar(ctx.api.dueno, _e(ctx)["tokens"]["T128"]))


@then(parsers.re(r'devuelve "(?P<correo>[^"]+)"'))
def _devuelve_correo(ctx: Escenario, correo: str) -> None:
    assert _resultado(ctx) == correo


@then(parsers.re(r'las tres veces devuelve "(?P<correo>[^"]+)"'))
def _tres_veces(ctx: Escenario, correo: str) -> None:
    assert _e(ctx)["resultados"][-3:] == [correo] * 3


@then("devuelve NULL")
def _devuelve_null(ctx: Escenario) -> None:
    assert _resultado(ctx) is None


@then("la fila del enlace conserva usado_en nulo, anulado_en nulo y el mismo expira_en")
def _fila_conservada(ctx: Escenario) -> None:
    creado, expira, usado, anulado = _fila(ctx)
    assert usado is None and anulado is None
    assert abs(expira - creado - timedelta(days=7, hours=1)) < timedelta(seconds=1)


@then(parsers.re(r'acceso\.credencial sigue sin fila de "(?P<correo>[^"]+)"'))
def _sin_credencial(ctx: Escenario, correo: str) -> None:
    assert _credencial(ctx, correo) is None


@then("después un uso de acceso.activar_cuenta con T1 y HC1 devuelve el usuario_id de esa cuenta")
def _despues_activa(ctx: Escenario) -> None:
    assert E.activar(ctx.api.dueno, E.token(ctx, "T1"), E.hc(ctx, "HC1")) == E.usuario_id(ctx, D410)


@then("la fila del enlace no cambia")
def _fila_igual(ctx: Escenario) -> None:
    # Sin la foto previa el paso no compararía nada, así que su falta es una falla (revisión de OpenCode del 2026-12-09).
    e = _e(ctx)
    assert "antes_fila" in e, "el escenario no guardó la fila del enlace antes del uso"
    assert ctx.filas("SELECT * FROM acceso.enlace_activacion ORDER BY enlace_id") == e["antes_fila"]


@when("se consulta pg_proc para acceso.consultar_enlace(text)")
def _consulta_pg_proc(ctx: Escenario) -> None:
    _e(ctx)["proc"] = ctx.filas(
        "SELECT prorettype::regtype::text, proretset, proargmodes, pronargs FROM pg_proc"
        " WHERE oid = 'acceso.consultar_enlace(text)'::regprocedure")[0]


@then("la función devuelve un solo valor de tipo text")
def _devuelve_text(ctx: Escenario) -> None:
    tipo, conjunto, _, _ = _e(ctx)["proc"]
    assert tipo == "text" and conjunto is False


@then("no tiene ningún parámetro de salida ni devuelve filas de la tabla")
def _sin_parametros_de_salida(ctx: Escenario) -> None:
    _, _, modos, argumentos = _e(ctx)["proc"]
    assert modos is None and argumentos == 1


# US-159. acceso.activar_cuenta

@given("que acceso.activar_cuenta ya se ejecutó con T1 y HC1")
def _ya_se_ejecuto(ctx: Escenario) -> None:
    E.preparar(ctx)
    E.enlace(ctx, D410, "T1", "creado hace 1 hora, que vence en 7 días")
    assert E.activar(ctx.api.dueno, E.token(ctx, "T1"), E.hc(ctx, "HC1")) == E.usuario_id(ctx, D410)
    _e(ctx)["cred_antes"] = _credencial(ctx, D410)
    _e(ctx)["fila_antes"] = _fila(ctx)


@when(parsers.re(r'se ejecuta acceso\.activar_cuenta con T1 y (?P<hash>HC1|otro hash Argon2id HC2|el texto "(?P<texto>[^"]+)")'))
def _activa_con_t1(ctx: Escenario, hash: str, texto: str | None) -> None:
    e = _e(ctx)
    e["sesiones_antes"] = {c: E.expira_de_las_sesiones(ctx, c) for c in (D410, D411)}
    valor = texto if texto else E.hc(ctx, "HC1" if hash == "HC1" else "HC2")
    e["errores"].append(None)
    try:
        e["resultados"].append(E.activar(ctx.api.dueno, E.token(ctx, "T1"), valor))
    except psycopg.Error as falla:
        e["errores"][-1] = falla
        ctx.error_directo = falla


@when("se ejecuta acceso.activar_cuenta con el token de ese enlace y HC1")
def _activa_con_el_token_del_enlace(ctx: Escenario) -> None:
    e = _e(ctx)
    e["antes_fila"] = ctx.filas("SELECT * FROM acceso.enlace_activacion ORDER BY enlace_id")
    e["resultados"].append(E.activar(ctx.api.dueno, e["ultimo_token"], E.hc(ctx, "HC1")))


@when(parsers.re(r'se ejecuta acceso\.activar_cuenta con (?:un token de 129 caracteres|un token vacío) y HC1'))
def _activa_con_token_fuera_de_largo(ctx: Escenario) -> None:
    _e(ctx)["antes_fila"] = ctx.filas("SELECT * FROM acceso.enlace_activacion ORDER BY enlace_id")
    for valor in ("a" * 129, ""):
        _e(ctx)["resultados"].append(E.activar(ctx.api.dueno, valor, E.hc(ctx, "HC1")))


@then(parsers.re(r'devuelve el usuario_id de (?:"(?P<correo>[^"]+)"|esa cuenta)'))
def _devuelve_usuario_id(ctx: Escenario, correo: str | None) -> None:
    assert _resultado(ctx) == E.usuario_id(ctx, correo or _e(ctx)["cuenta"])


@then("las dos ejecuciones devuelven NULL")
def _las_dos_null(ctx: Escenario) -> None:
    assert _e(ctx)["resultados"][-2:] == [None, None]


@then("acceso.credencial tiene 1 fila de ese usuario con hash_clave igual a HC1")
def _credencial_hc1(ctx: Escenario) -> None:
    fila = _credencial(ctx, _e(ctx)["cuenta"])
    assert fila is not None and fila[0] == E.hc(ctx, "HC1")


@then("el enlace tiene usado_en distinto de nulo")
def _usado(ctx: Escenario) -> None:
    assert _fila(ctx)[2] is not None


@then("usado_en del enlace es igual a actualizado_en de la credencial")
def _misma_hora_de_uso(ctx: Escenario) -> None:
    assert _fila(ctx)[2] == _credencial(ctx, D410)[1]


@then("la sesión anterior tiene expira_en igual a esa hora")
def _sesion_con_esa_hora(ctx: Escenario) -> None:
    assert E.expira_de_las_sesiones(ctx, D410) == [_fila(ctx)[2]]


@then("acceso.credencial sigue con hash_clave igual a HC1 y el mismo actualizado_en")
def _credencial_igual(ctx: Escenario) -> None:
    assert _credencial(ctx, D410) == _e(ctx)["cred_antes"] and _credencial(ctx, D410)[0] == E.hc(ctx, "HC1")


@then("usado_en del enlace no cambia")
def _uso_igual(ctx: Escenario) -> None:
    assert _fila(ctx) == _e(ctx)["fila_antes"]


# US-159. Conexiones simultáneas

@given("dos conexiones A y B de la misma base")
def _dos_conexiones(ctx: Escenario) -> None:
    e = _e(ctx)
    for nombre in ("A", "B"):
        e[nombre] = ctx.pila.enter_context(psycopg.connect(ctx.api.base.conexion, autocommit=True))


@when("A y B ejecutan a la vez acceso.activar_cuenta con T1, A con HC1 y B con HC2")
def _a_la_vez(ctx: Escenario) -> None:
    e = _e(ctx)
    barrera, salidas = threading.Barrier(2), {}

    def correr(nombre: str, hash_clave: str) -> None:
        barrera.wait(timeout=10)
        salidas[nombre] = E.activar(e[nombre], E.token(ctx, "T1"), hash_clave)

    hilos = [threading.Thread(target=correr, args=("A", E.hc(ctx, "HC1"))),
             threading.Thread(target=correr, args=("B", E.hc(ctx, "HC2")))]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(timeout=30)
    e["salidas"] = salidas


@then("exactamente una de las dos devuelve el usuario_id y la otra devuelve NULL")
def _gana_una(ctx: Escenario) -> None:
    salidas = _e(ctx)["salidas"]
    assert sorted(salidas.values(), key=lambda v: v is None) == [E.usuario_id(ctx, D410), None]


@then("acceso.credencial tiene 1 fila con el hash de la conexión que ganó")
def _credencial_del_ganador(ctx: Escenario) -> None:
    salidas = _e(ctx)["salidas"]
    ganador = "A" if salidas["A"] is not None else "B"
    assert ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s", E.usuario_id(ctx, D410)) == 1
    assert _credencial(ctx, D410)[0] == E.hc(ctx, "HC1" if ganador == "A" else "HC2")


@then("el enlace tiene un solo valor de usado_en")
def _un_solo_usado(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(usado_en) FROM acceso.enlace_activacion") == 1


@given("la conexión A con la transacción abierta después de ejecutar acceso.activar_cuenta con T1 y HC1, sin confirmar")
def _a_sin_confirmar(ctx: Escenario) -> None:
    e = _e(ctx)
    e["A"] = ctx.pila.enter_context(psycopg.connect(ctx.api.base.conexion, autocommit=False))
    assert E.activar(e["A"], E.token(ctx, "T1"), E.hc(ctx, "HC1")) == E.usuario_id(ctx, D410)


def _en_un_hilo(ctx: Escenario, hash_clave: str) -> None:
    e = _e(ctx)
    e["B"] = ctx.pila.enter_context(psycopg.connect(ctx.api.base.conexion, autocommit=True))

    def correr() -> None:
        e["salida_b"] = E.activar(e["B"], E.token(ctx, "T1"), hash_clave)

    e["hilo"] = threading.Thread(target=correr)
    e["hilo"].start()


@when("la conexión B ejecuta acceso.activar_cuenta con T1 y HC2 en un hilo")
def _b_en_un_hilo(ctx: Escenario) -> None:
    _en_un_hilo(ctx, E.hc(ctx, "HC2"))


@then("B queda esperando hasta que A confirma")
def _b_espera(ctx: Escenario) -> None:
    e = _e(ctx)
    e["hilo"].join(timeout=1.0)
    assert e["hilo"].is_alive(), "B no esperó el bloqueo de la fila"
    assert "salida_b" not in e


@then("al confirmar A, B devuelve NULL y acceso.credencial conserva HC1")
def _b_recibe_null(ctx: Escenario) -> None:
    e = _e(ctx)
    e["A"].commit()
    e["hilo"].join(timeout=30)
    assert not e["hilo"].is_alive() and e["salida_b"] is None
    assert _credencial(ctx, D410)[0] == E.hc(ctx, "HC1")


@given("la conexión A que retiene el bloqueo de esa fila durante 3 segundos sin gastar el enlace")
def _a_retiene_el_bloqueo(ctx: Escenario) -> None:
    e = _e(ctx)
    e["A"] = ctx.pila.enter_context(psycopg.connect(ctx.api.base.conexion, autocommit=False))
    e["A"].execute("SELECT 1 FROM acceso.enlace_activacion WHERE hash_token = %s FOR UPDATE", (_hash(ctx, "1"),))
    e["bloqueo_desde"] = time.monotonic()


@when("la conexión B ejecuta acceso.activar_cuenta con T1 y HC1 en un hilo")
def _b_con_hc1_en_un_hilo(ctx: Escenario) -> None:
    _en_un_hilo(ctx, E.hc(ctx, "HC1"))


@then("B devuelve NULL después de que A suelta el bloqueo")
def _b_null_tras_el_bloqueo(ctx: Escenario) -> None:
    """B tiene que empezar antes del vencimiento y esperar el bloqueo de A hasta después de él. Si no, el escenario
    probaría un enlace que ya estaba vencido y no uno que vence mientras B espera (revisión de OpenCode del 2026-12-09)."""
    e = _e(ctx)
    consulta = ("SELECT a.xact_start < l.expira_en FROM pg_stat_activity a, acceso.enlace_activacion l"
                " WHERE a.datname = current_database() AND a.wait_event_type = 'Lock' AND l.hash_token = %s")
    espera: list[tuple[Any, ...]] = []
    try:
        limite = time.monotonic() + 2.5
        while not espera and e["hilo"].is_alive() and time.monotonic() < limite:
            espera = ctx.filas(consulta, _hash(ctx, "1"))
            if not espera:
                time.sleep(0.02)
        time.sleep(max(0.0, 3.0 - (time.monotonic() - e["bloqueo_desde"])))
        siguio_esperando = e["hilo"].is_alive()
        vencio = ctx.uno("SELECT clock_timestamp() >= expira_en FROM acceso.enlace_activacion WHERE hash_token = %s",
                         _hash(ctx, "1"))
    finally:
        # A suelta el bloqueo antes de cualquier aserción. Si no, una falla dejaría a B esperando para siempre.
        e["A"].rollback()
        e["hilo"].join(timeout=30)
    assert espera == [(True,)], f"B no esperó el bloqueo de A desde antes del vencimiento: {espera}"
    assert siguio_esperando, "B dejó de esperar antes de que A soltara el bloqueo"
    assert vencio, "el enlace no venció mientras B esperaba"
    assert not e["hilo"].is_alive() and e["salida_b"] is None


@then(parsers.re(r'acceso\.credencial no tiene fila de "(?P<correo>[^"]+)"'))
def _no_hay_credencial(ctx: Escenario, correo: str) -> None:
    assert _credencial(ctx, correo) is None


@then("usado_en del enlace sigue nulo")
def _usado_nulo(ctx: Escenario) -> None:
    assert _fila(ctx)[2] is None


# US-159. Hash inválido y sesiones

@then(parsers.re(r'falla con SQLSTATE (?P<codigo>[0-9]+) y la restricción "(?P<nombre>[a-z_]+)"'))
def _activar_falla(ctx: Escenario, codigo: str, nombre: str) -> None:
    assert E.sqlstate_y_restriccion(ctx.error_directo) == (codigo, nombre)


@then(parsers.re(r'acceso\.credencial de "(?P<correo>[^"]+)" sigue siendo HC0'))
def _credencial_sigue_hc0(ctx: Escenario, correo: str) -> None:
    assert _credencial(ctx, correo)[0] == E.hc(ctx, "HC0")


@then("el enlace sigue con usado_en nulo")
def _enlace_sin_usar(ctx: Escenario) -> None:
    assert _fila(ctx)[2] is None


@then(parsers.re(r'las (?P<n>[0-9]+) sesiones siguen vigentes'))
def _sesiones_vigentes(ctx: Escenario, n: str) -> None:
    assert E.vigentes(ctx, D410) == int(n)


@then(parsers.re(r'las (?P<n>[0-9]+) sesiones de "(?P<correo>[^"]+)" tienen expira_en menor o igual que la hora de la base'))
def _sesiones_vencidas(ctx: Escenario, n: str, correo: str) -> None:
    assert E.vencidas(ctx, correo) == int(n)


@then(parsers.re(r'la sesión de "(?P<correo>[^"]+)" conserva su expira_en'))
def _sesion_igual(ctx: Escenario, correo: str) -> None:
    assert E.expira_de_las_sesiones(ctx, correo) == _e(ctx)["sesiones_antes"][correo]
