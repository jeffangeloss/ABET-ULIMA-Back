"""Pasos compartidos de registro_de_descargas_r17.feature, registro_de_descargas_r18.feature y lo_descargado.feature (spec 025, entrega 2,
T735, US-335, US-336 y US-337), con pytest-bdd en español.

Los .feature mandan. El mundo es el de tests/cargas_de_prueba.mundo_022(), con datos inventados (cursos 999001 y 999002, estudiantes desde
99200000 y cuentas de example.invalid), en una base del clúster desechable. Los esperados van escritos a mano desde los .feature: la fila
que debe quedar en abet.descarga se compara con la cuenta, el documento y la declaración que el escenario conoce, y lo «descargado» que
un escenario da por hecho se inserta con la conexión del dueño, nunca con el código de abet_carga/descargas.py que se prueba.
Los pasos llevan nombres sin guion bajo inicial para que «import *» los registre en los módulos test_*.py que los usan.
"""

from __future__ import annotations

import sys
from typing import Any

from pytest_bdd import given, parsers, then, when

Escenario = Any
C = sys.modules["cargas_de_prueba"]
DOMINIO = "@example.invalid"
PERIODO = "2026-2"
CURSO = "999001"
SIETE_PI = ("1.1", "1.2", "1.3", "2.1", "2.2", "3.1", "3.2")
VALOR = {"verdadero": True, "falso": False}
ERROR_INTERNO = "Ocurrió un error interno. Intente de nuevo."
# Las columnas que debe tener la tabla, en su orden, y las únicas que admiten texto: lo escribe el diseño de FR-302, no el código.
COLUMNAS = ["descarga_id", "usuario_id", "documento", "declaracion_r17_id", "declaracion_r18_id", "so", "descargada_en"]
R17_XLSX = "/api/cargas/{carga}/r17.xlsx"
R18_XLSX = "/api/resumen-curso/r18.xlsx"
ZIP = "/api/resumen-curso/r17.zip"


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def filas_de_descarga(ctx: Escenario) -> list[tuple[Any, ...]]:
    """Todas las filas del registro, con las columnas que el escenario conoce, en el orden en que se escribieron."""
    return ctx.filas("SELECT usuario_id, documento, declaracion_r17_id, declaracion_r18_id, so FROM abet.descarga ORDER BY descarga_id")


def usuario_de(ctx: Escenario, cuenta: str) -> int:
    return ctx.usuario_id(cuenta + DOMINIO)


def anotar_las_filas_de_antes(ctx: Escenario) -> None:
    ctx.extras["descargas_antes"] = filas_de_descarga(ctx)


def descargar_r17(ctx: Escenario, cuenta: str, rotulo: str, so: str | None = None) -> Any:
    mundo = C.mundo_de(ctx)
    anotar_las_filas_de_antes(ctx)
    parametros = {} if so is None else {"so": so}
    ctx.respuesta = ctx.sesion(cuenta + DOMINIO).get(R17_XLSX.format(carga=mundo["carga"][int(rotulo)]), params=parametros)
    return ctx.respuesta


def insertar_descarga(ctx: Escenario, cuenta: str, documento: str, declaracion: int, so: int | None = None) -> None:
    """Una descarga ya hecha, que el escenario da por sentada, escrita con la conexión del dueño."""
    columna = "declaracion_r17_id" if documento == "R17" else "declaracion_r18_id"
    ctx.api.dueno.execute(f"INSERT INTO abet.descarga (usuario_id, documento, {columna}, so) VALUES (%s, %s, %s, %s)",
                          (usuario_de(ctx, cuenta), documento, declaracion, so))


def seccion_de(ctx: Escenario, clave: str, cuerpo: Any) -> dict[str, Any]:
    asignatura, numero = clave.split("/")
    [seccion] = [s for s in cuerpo if (s["asignatura"]["codigo"], s["numero"]) == (asignatura, numero)]
    return seccion


def declarar_el_curso(ctx: Escenario) -> int:
    """Declara el análisis del curso 999001 con la foto de hoy y devuelve su identificador."""
    C.mundo_de(ctx)
    declaracion = C.declarar_curso(ctx.api.dueno, PERIODO, CURSO, C.COORD_CURSO_022)
    ctx.extras["declaracion_r18"] = declaracion
    return declaracion


# ---------------------------------------------------------------------------------------------------------------------
# Dado: el R-17
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA de la (?P<clave>\d{6}/\d{3}) con la declaración vigente (?P<r17>\d+)"
                  r"(?: y los indicadores (?P<pis>[\d.]+ y [\d.]+))?$"))
def dado_carga_publicada_con_declaracion(ctx: Escenario, rotulo: str, clave: str, r17: str, pis: str | None) -> None:
    mundo = C.mundo_de(ctx)
    assert mundo["carga"][int(rotulo)] and int(rotulo) == C.CARGAS_022[tuple(clave.split("/"))]
    assert mundo["r17"][int(r17)] == mundo["r17"][C.R17_022[int(rotulo)]]
    if pis:
        assert pis.split(" y ") == ["1.1", "2.1"]


@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA de la (?P<clave>\d{6}/\d{3}) sin declaración$"))
def dado_carga_publicada_sin_declaracion_de_la_seccion(ctx: Escenario, rotulo: str, clave: str) -> None:
    mundo = C.mundo_de(ctx)
    C.quitar_declaracion_r17_022(ctx.api.dueno, mundo, C.R17_022[int(rotulo)])
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", mundo["carga"][int(rotulo)]) == 0


@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA sin declaración$"))
def dado_carga_publicada_sin_declaracion(ctx: Escenario, rotulo: str) -> None:
    mundo = C.mundo_de(ctx)
    C.quitar_declaracion_r17_022(ctx.api.dueno, mundo, C.R17_022[int(rotulo)])
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", mundo["carga"][int(rotulo)]) == 0


@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA de la (?P<clave>\d{6}/\d{3}) con siete PI y (?P<estado>la declaración vigente 701|sin declaración)$"))
def dado_carga_con_siete_pi(ctx: Escenario, rotulo: str, clave: str, estado: str) -> None:
    asignatura, numero = clave.split("/")
    mundo = C.mundo_de(ctx, sin_publicar=((asignatura, numero),))
    C.plan(ctx.api.dueno, asignatura, SIETE_PI)
    declarada = estado.startswith("la declaración")
    C.publicar_seccion_022(ctx.api.dueno, mundo, asignatura, numero, int(rotulo), 701 if declarada else None,
                           {pi: (10, 12) for pi in SIETE_PI})
    assert ctx.uno("SELECT count(*) FROM abet.carga_columna WHERE carga_id = %s", mundo["carga"][int(rotulo)]) == 7
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", mundo["carga"][int(rotulo)]) == int(declarada)


@given(parsers.re(r"la carga (?P<rotulo>\d+) declarada con la declaración vigente (?P<r17>\d+)$"))
def dado_carga_declarada(ctx: Escenario, rotulo: str, r17: str) -> None:
    mundo = C.mundo_de(ctx)
    assert mundo["carga"][int(rotulo)] and mundo["r17"][int(r17)]


@given("el INSERT en el registro de descargas falla")
def dado_el_insert_falla(ctx: Escenario) -> None:
    """La base del escenario le quita al rol de la aplicación el INSERT de la tabla, como si una migración no lo hubiera dado."""
    C.mundo_de(ctx)
    rol = ctx.api.base.rol_app
    ctx.api.dueno.execute(f'REVOKE INSERT (usuario_id, documento, declaracion_r17_id, declaracion_r18_id, so) ON abet.descarga FROM "{rol}"')
    assert not ctx.uno("SELECT has_any_column_privilege(%s, 'abet.descarga', 'INSERT')", rol)


# ---------------------------------------------------------------------------------------------------------------------
# Dado: lo descargado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descargó el R-17 de la carga (?P<rotulo>\d+) con so (?P<so>\d+)$"))
def dado_descargo_con_so(ctx: Escenario, cuenta: str, rotulo: str, so: str) -> None:
    mundo = C.mundo_de(ctx)
    assert int(rotulo) in mundo["carga"]
    insertar_descarga(ctx, cuenta, "R17", mundo["r17"][C.R17_022[int(rotulo)]], int(so))


@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descargó el R-17 de la carga (?P<rotulo>\d+) con la declaración (?P<r17>\d+)$"))
def dado_descargo_con_la_declaracion(ctx: Escenario, cuenta: str, rotulo: str, r17: str) -> None:
    mundo = C.mundo_de(ctx)
    ctx.extras["declaracion_descargada"] = mundo["r17"][int(r17)]
    insertar_descarga(ctx, cuenta, "R17", mundo["r17"][int(r17)])


@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descargó el R-17 de la carga (?P<rotulo>\d+) con la declaración vigente$"))
def dado_descargo_con_la_vigente(ctx: Escenario, cuenta: str, rotulo: str) -> None:
    mundo = C.mundo_de(ctx)
    insertar_descarga(ctx, cuenta, "R17", mundo["r17"][C.R17_022[int(rotulo)]])


@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) declara de nuevo la carga (?P<rotulo>\d+)$"))
def dado_declara_de_nuevo(ctx: Escenario, cuenta: str, rotulo: str) -> None:
    mundo = C.mundo_de(ctx)
    antes = mundo["r17"][C.R17_022[int(rotulo)]]
    nueva = C.declarar_r17_de_nuevo_022(ctx.api.dueno, mundo, int(rotulo), C.R17_022[int(rotulo)], cuenta + DOMINIO)
    assert nueva > antes
    ctx.extras["declaracion_nueva"] = nueva


@given("el R-18 de 999001 sin declarar")
def dado_r18_sin_declarar(ctx: Escenario) -> None:
    C.mundo_de(ctx)
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 0


@given("el R-18 de 999001 del periodo 2026-2 declarado")
def dado_r18_declarado(ctx: Escenario) -> None:
    declarar_el_curso(ctx)


@given(parsers.re(r"el R-18 de 999001 declarado y descargado por (?P<cuenta>[a-z0-9.]+)$"))
def dado_r18_declarado_y_descargado(ctx: Escenario, cuenta: str) -> None:
    insertar_descarga(ctx, cuenta, "R18", declarar_el_curso(ctx))


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descarga el R-17 de la carga (?P<rotulo>\d+) con respuesta 200$"))
def cuando_descarga_el_r17(ctx: Escenario, cuenta: str, rotulo: str) -> None:
    assert descargar_r17(ctx, cuenta, rotulo).status_code == 200, ctx.respuesta.text


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descarga el R-17 de la carga (?P<rotulo>\d+) con so (?P<so>\d+) y respuesta 200$"))
def cuando_descarga_el_r17_por_so(ctx: Escenario, cuenta: str, rotulo: str, so: str) -> None:
    assert descargar_r17(ctx, cuenta, rotulo, so).status_code == 200, ctx.respuesta.text


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descarga el R-17 de la carga (?P<rotulo>\d+)$"))
def cuando_descarga_el_r17_sin_decir_la_respuesta(ctx: Escenario, cuenta: str, rotulo: str) -> None:
    descargar_r17(ctx, cuenta, rotulo)


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide el R-17 de la carga (?P<rotulo>\d+) (?P<pedido>sin so|con so \d+) y la respuesta es (?P<codigo>\d+)$"))
def cuando_pide_el_r17_y_es_rechazado(ctx: Escenario, cuenta: str, rotulo: str, pedido: str, codigo: str) -> None:
    so = None if pedido == "sin so" else pedido.removeprefix("con so ")
    assert descargar_r17(ctx, cuenta, rotulo, so).status_code == int(codigo), ctx.respuesta.text


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descarga el R-18 de (?P<curso>\d{6}) con respuesta 200$"))
def cuando_descarga_el_r18(ctx: Escenario, cuenta: str, curso: str) -> None:
    anotar_las_filas_de_antes(ctx)
    ctx.respuesta = ctx.sesion(cuenta + DOMINIO).get(R18_XLSX, params={"periodo": PERIODO, "asignatura": curso})
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide el R-18 de (?P<curso>\d{6}) y la respuesta es (?P<codigo>\d+)$"))
def cuando_pide_el_r18_y_es_rechazado(ctx: Escenario, cuenta: str, curso: str, codigo: str) -> None:
    anotar_las_filas_de_antes(ctx)
    ctx.respuesta = ctx.sesion(cuenta + DOMINIO).get(R18_XLSX, params={"periodo": PERIODO, "asignatura": curso})
    assert ctx.respuesta.status_code == int(codigo), ctx.respuesta.text


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) descarga el \.zip del curso (?P<curso>\d{6}) con respuesta 200$"))
def cuando_descarga_el_zip(ctx: Escenario, cuenta: str, curso: str) -> None:
    anotar_las_filas_de_antes(ctx)
    ctx.respuesta = ctx.sesion(cuenta + DOMINIO).get(ZIP, params={"periodo": PERIODO, "asignatura": curso})
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"].startswith("application/zip")


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide la ruta 4 del periodo (?P<periodo>\d{4}-\d)$"))
def cuando_pide_la_ruta_4(ctx: Escenario, cuenta: str, periodo: str) -> None:
    ctx.extras["ruta_4"] = ctx.sesion(cuenta + DOMINIO).get("/api/secciones", params={"periodo": periodo})
    assert ctx.extras["ruta_4"].status_code == 200, ctx.extras["ruta_4"].text
    ctx.extras["secciones"] = ctx.extras["ruta_4"].json()


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide la ruta 17 del periodo (?P<periodo>\d{4}-\d)$"))
def cuando_pide_la_ruta_17(ctx: Escenario, cuenta: str, periodo: str) -> None:
    ctx.extras["ruta_17"] = ctx.sesion(cuenta + DOMINIO).get("/api/avance", params={"periodo": periodo})
    assert ctx.extras["ruta_17"].status_code == 200, ctx.extras["ruta_17"].text
    ctx.extras["secciones"] = ctx.extras["ruta_17"].json()["secciones"]


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide la ruta 29 de (?P<curso>\d{6}) del periodo (?P<periodo>\d{4}-\d)$"))
def cuando_pide_la_ruta_29(ctx: Escenario, cuenta: str, curso: str, periodo: str) -> None:
    C.pedir_29(ctx, cuenta + DOMINIO, periodo, curso)
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


@when("se leen las columnas de la tabla de descargas")
def cuando_se_leen_las_columnas(ctx: Escenario) -> None:
    C.mundo_de(ctx)
    ctx.extras["columnas"] = ctx.filas(
        "SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = 'abet' AND table_name = 'descarga'"
        " ORDER BY ordinal_position")


@when("se leen los permisos del rol de la aplicación sobre la tabla de descargas")
def cuando_se_leen_los_permisos(ctx: Escenario) -> None:
    C.mundo_de(ctx)
    rol = ctx.api.base.rol_app
    permisos = {
        "SELECT": ctx.uno("SELECT has_table_privilege(%s, 'abet.descarga', 'SELECT')", rol),
        "INSERT": ctx.uno("SELECT has_any_column_privilege(%s, 'abet.descarga', 'INSERT')", rol),
        "UPDATE": ctx.uno("SELECT has_table_privilege(%s, 'abet.descarga', 'UPDATE') OR has_any_column_privilege(%s, 'abet.descarga', 'UPDATE')", rol, rol),
        "DELETE": ctx.uno("SELECT has_table_privilege(%s, 'abet.descarga', 'DELETE')", rol),
        "TRUNCATE": ctx.uno("SELECT has_table_privilege(%s, 'abet.descarga', 'TRUNCATE')", rol),
    }
    ctx.extras["permisos"] = permisos


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: el registro
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"el registro de descargas suma una fila con su cuenta, el documento R17 y la declaración (?P<r17>\d+)$"))
def entonces_suma_una_fila_del_r17(ctx: Escenario, r17: str) -> None:
    mundo = C.mundo_de(ctx)
    nuevas = filas_de_descarga(ctx)[len(ctx.extras["descargas_antes"]):]
    assert ctx.extras["descargas_antes"] == []
    assert nuevas == [(usuario_de(ctx, "profesor.901"), "R17", mundo["r17"][int(r17)], None, None)], nuevas


@then(parsers.re(r"la fila nueva trae el SO (?P<so>\d+)$"))
def entonces_la_fila_trae_el_so(ctx: Escenario, so: str) -> None:
    mundo = C.mundo_de(ctx)
    nuevas = filas_de_descarga(ctx)[len(ctx.extras["descargas_antes"]):]
    assert nuevas == [(usuario_de(ctx, "profesor.901"), "R17", mundo["r17"][701], None, int(so))], nuevas


@then("el registro de descargas no suma filas")
def entonces_no_suma_filas(ctx: Escenario) -> None:
    assert filas_de_descarga(ctx) == ctx.extras["descargas_antes"] == []
    assert ctx.uno("SELECT count(*) FROM abet.descarga") == 0


@then("el registro de descargas suma una fila con su cuenta, el documento R18 y esa declaración")
def entonces_suma_una_fila_del_r18(ctx: Escenario) -> None:
    assert ctx.extras["descargas_antes"] == []
    nuevas = filas_de_descarga(ctx)
    assert nuevas == [(usuario_de(ctx, "coordinacion.curso"), "R18", None, ctx.extras["declaracion_r18"], None)], nuevas


@then("la respuesta es 500 sin archivo")
def entonces_500_sin_archivo(ctx: Escenario) -> None:
    respuesta = ctx.respuesta
    assert respuesta.status_code == 500, (respuesta.status_code, respuesta.headers.get("content-type"))
    assert respuesta.headers["content-type"].startswith("application/json")
    assert respuesta.json() == {"detail": ERROR_INTERNO}
    assert "content-disposition" not in respuesta.headers
    assert not respuesta.content.startswith(b"PK"), "la respuesta trae un archivo de Excel"
    assert ctx.uno("SELECT count(*) FROM abet.descarga") == 0


@then("ninguna columna guarda el archivo, un código, un nombre ni una nota de estudiante")
def entonces_ninguna_columna_de_estudiante(ctx: Escenario) -> None:
    columnas = ctx.extras["columnas"]
    assert [nombre for nombre, _ in columnas] == COLUMNAS
    assert {nombre: tipo for nombre, tipo in columnas if tipo not in ("integer", "smallint", "timestamp with time zone")} == {"documento": "text"}
    assert not [n for n, _ in columnas if any(p in n for p in ("archivo", "codigo", "nombre", "nota", "estudiante", "alumno", "correo"))]


@then("el rol tiene INSERT y SELECT")
def entonces_el_rol_inserta_y_lee(ctx: Escenario) -> None:
    assert ctx.extras["permisos"]["INSERT"] is True and ctx.extras["permisos"]["SELECT"] is True, ctx.extras["permisos"]


@then("el rol no tiene UPDATE, DELETE ni TRUNCATE")
def entonces_el_rol_no_actualiza_ni_borra(ctx: Escenario) -> None:
    assert [p for p in ("UPDATE", "DELETE", "TRUNCATE") if ctx.extras["permisos"][p]] == [], ctx.extras["permisos"]


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: lo descargado
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"la (?P<clave>\d{6}/\d{3}) trae r17\.descargado (?P<valor>verdadero|falso)$"))
def entonces_trae_descargado_en_la_ruta_4(ctx: Escenario, clave: str, valor: str) -> None:
    seccion = seccion_de(ctx, clave, ctx.extras["secciones"])
    assert seccion["r17"]["descargado"] is VALOR[valor], seccion["r17"]


@then(parsers.re(r"la (?P<clave>\d{6}/\d{3}) trae r17\.motivo (?P<motivo>[A-Z_]+) y r17\.declarada (?P<valor>verdadero|falso)$"))
def entonces_trae_declarada(ctx: Escenario, clave: str, motivo: str, valor: str) -> None:
    r17 = seccion_de(ctx, clave, ctx.extras["secciones"])["r17"]
    assert (r17["motivo"], r17["declarada"]) == (motivo, VALOR[valor]), r17


@then(parsers.re(r"la respuesta trae descargado (?P<valor>verdadero|falso)$"))
def entonces_la_ruta_29_trae_descargado(ctx: Escenario, valor: str) -> None:
    cuerpo = ctx.respuesta.json()
    assert cuerpo["descargado"] is VALOR[valor], {k: v for k, v in cuerpo.items() if k in ("descargado", "declaracion")}
