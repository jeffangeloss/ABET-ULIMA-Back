"""Pasos de US-126 en alumnos_que_no_cuentan.feature (spec 015, BR-MEJORA-15), ejecutables con pytest-bdd en español.

El .feature manda. Ningún paso cambia una cifra ni un texto para que el escenario pase, y cada «Entonces» se comprueba
contra la respuesta de la ruta 13, GET /api/cargas/{carga_id}/indicadores, y contra abet.rechazo_fila de la base, sin
dobles del sistema bajo prueba. Este módulo enlaza con @scenario los cuatro escenarios del archivo que van a pytest-bdd.
Los seis con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas, y aquí no se enlazan.

El archivo no trae Antecedentes (spec 015, SIN_ANTECEDENTES de test_lectura_gherkin_es.py), así que la fixture autouse de
este módulo arma la base desechable de 2026-2 con los datos de varias secciones y la API con PERIODO_VIGENTE «2026-2» y
R-2026-BORRADOR, en una copia propia del clúster de tests/cluster_desechable.py que se borra al terminar.

Las subidas van por la API, así que los carga_id salen de sus respuestas. Las copias de un export salen de REGLAS_DE_COPIA
de conftest.py, y la subida de partida y la petición a la ruta 13 son los pasos compartidos de ese archivo. La lista
cerrada de la cabecera se compara con el ejemplo de la sección 13.2 de docs/03-api/contrato.md del Front cuando
ABET_FRONT_RAIZ lo señala, y siempre con la lista que este módulo escribe a mano.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/015-alumnos-para-la-meta/aceptacion/alumnos_que_no_cuentan.feature"
DOCENTE_410 = "docente410@example.invalid"
NOTA = ("NIVEL_FUERA_DE_ESCALA", "NIVEL_NO_NUMERICO")
CODIGO = ("CODIGO_VACIO", "CODIGO_INVALIDO", "CODIGO_DUPLICADO")
CABECERA = ["carga_id", "estado", "provisional", "conjunto_reglas", "conjunto_reglas_estado", "parametros_pendientes",
            "meta_pct", "corte_rojo_pct", "alumnos_rechazados_por_nota", "filas_rechazadas_por_codigo", "indicadores"]
OCHO_CIFRAS = re.compile(r"(?<![0-9A-Za-z])[0-9]{8}(?![0-9A-Za-z])")


@scenario(FEATURE, "La cabecera de la ruta 13 cuenta los alumnos rechazados por la nota y las filas rechazadas por el código")
def test_la_cabecera_cuenta_los_rechazos() -> None:
    """US-126, FR-004, con sus cuatro Ejemplos."""


@scenario(FEATURE, "El duplicado de un alumno rechazado por la nota cuenta un alumno y una fila")
def test_el_duplicado_de_un_rechazado_por_la_nota_cuenta_uno_y_uno() -> None:
    """US-126, J-95."""


@scenario(FEATURE, "La cabecera de la ruta 13 trae solo su lista cerrada de claves con las dos nuevas")
def test_la_cabecera_trae_su_lista_cerrada() -> None:
    """US-126, FR-005."""


@scenario(FEATURE, "La carga que reemplaza a la del error ya no trae alumnos rechazados")
def test_la_carga_que_reemplaza_a_la_del_error_ya_no_trae_rechazados() -> None:
    """US-126, el reemplazo de la carga A por la B (T026)."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_015(ctx: Escenario) -> None:
    ctx.crear_base("varias")
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "0")
    ctx.api.cliente()


# Ayudas

def _cuerpo(ctx: Escenario) -> dict[str, Any]:
    assert ctx.respuesta is not None and ctx.respuesta.status_code == 200, ctx.respuesta.text
    return ctx.respuesta.json()


def _cabecera_de(ctx: Escenario, carga_id: int) -> dict[str, Any]:
    respuesta = ctx.sesion(DOCENTE_410).get(f"/api/cargas/{carga_id}/indicadores")
    ctx.respuesta = respuesta
    return _cuerpo(ctx)


def _ejemplo_del_contrato() -> dict[str, Any] | None:
    """Respuesta de ejemplo de la sección 13.2 del contrato del Front, o None sin ABET_FRONT_RAIZ."""
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    contrato = Path(raiz) / "docs" / "03-api" / "contrato.md" if raiz else None
    if contrato is None or not contrato.is_file():
        return None
    texto = contrato.read_text(encoding="utf-8")
    bloque = texto.split("### 13.2", 1)[1].split("```jsonc", 1)[1].split("```", 1)[0]
    return json.loads("\n".join(linea for linea in bloque.splitlines() if not linea.lstrip().startswith("//")))


def _rechazos_de_fila(ctx: Escenario, carga_id: int) -> dict[int, set[str]]:
    """Motivos RECHAZA_FILA de la carga por fila, leídos de abet.rechazo_fila con la conexión del dueño de la copia."""
    filas = ctx.filas("SELECT fila_origen, motivo FROM abet.rechazo_fila WHERE carga_id = %s AND efecto = 'RECHAZA_FILA'",
                      carga_id)
    por_fila: dict[int, set[str]] = {}
    for fila, motivo in filas:
        por_fila.setdefault(fila, set()).add(motivo)
    return por_fila


# Dado

@given(parsers.re(r'una carga PUBLICADA de la sección 410 con la fila 3 rechazada por NIVEL_NO_NUMERICO y la fila 12 '
                  r'rechazada por CODIGO_DUPLICADO del mismo código de la fila 3'))
def _carga_con_el_duplicado_de_un_rechazado(ctx: Escenario) -> None:
    # La copia de la 410 con «Needs Grading» en el PI 5.2 de la fila 3 y, en la fila 12, el código de la fila 3, que la subida
    # rechaza por NIVEL_NO_NUMERICO y por CODIGO_DUPLICADO.
    nombre = "sintetico_20262_450002_410.xlsx"
    export = ctx.generador.leer_export(ctx.de_inventados(nombre))
    codigo_de_la_fila_3 = export.filas[1][export.encabezado.index("Username")]
    export = ctx.generador.con_celda(export, 3, "5.2", "Needs Grading")
    export = ctx.generador.con_celda(export, 12, "Username", codigo_de_la_fila_3)
    respuesta = ctx.subir(DOCENTE_410, bytes(ctx.generador.a_bytes(export)), nombre, "410")
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    ctx.extras["con_sesion"] = DOCENTE_410
    assert _rechazos_de_fila(ctx, ctx.carga_id) == {3: {"NIVEL_NO_NUMERICO"}, 12: {"CODIGO_DUPLICADO"}}


@given(parsers.re(r'la carga A PUBLICADA de "(?P<nombre>[^"]+)" en la sección 410'))
def _carga_a(ctx: Escenario, nombre: str) -> None:
    respuesta = ctx.subir(DOCENTE_410, ctx.de_inventados(nombre), nombre, "410")
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    ctx.extras["cargas"] = {"A": ctx.carga_id}


# Cuando

@when("se lee la cabecera de su ruta 13")
def _lee_la_cabecera(ctx: Escenario) -> None:
    ctx.pedir(f"/api/cargas/{ctx.carga_id}/indicadores")


@when(parsers.re(r'la reemplaza la carga B de "(?P<nombre>[^"]+)"'))
def _reemplaza_la_carga_b(ctx: Escenario, nombre: str) -> None:
    anterior = ctx.extras["cargas"]["A"]
    respuesta = ctx.subir(DOCENTE_410, ctx.de_inventados(nombre), nombre, "410", params={"reemplaza": str(anterior)})
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    ctx.extras["cargas"]["B"] = ctx.carga_id
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", anterior) == "REEMPLAZADA"


# Entonces

def _comprobar_conteos(cuerpo: dict[str, Any], por_nota: str, por_codigo: str) -> None:
    assert (cuerpo["alumnos_rechazados_por_nota"], cuerpo["filas_rechazadas_por_codigo"]) == (int(por_nota), int(por_codigo))
    assert type(cuerpo["alumnos_rechazados_por_nota"]) is int and type(cuerpo["filas_rechazadas_por_codigo"]) is int


@then(parsers.re(r'la respuesta trae alumnos_rechazados_por_nota (?P<por_nota>[0-9]+) y filas_rechazadas_por_codigo '
                 r'(?P<por_codigo>[0-9]+) como enteros'))
def _trae_los_dos_conteos(ctx: Escenario, por_nota: str, por_codigo: str) -> None:
    cuerpo = _cuerpo(ctx)
    _comprobar_conteos(cuerpo, por_nota, por_codigo)
    # Los conteos son las filas distintas de abet.rechazo_fila de la carga, por motivo, que la base confirma aparte.
    por_fila = _rechazos_de_fila(ctx, ctx.carga_id)
    assert cuerpo["alumnos_rechazados_por_nota"] == sum(1 for m in por_fila.values() if m & set(NOTA))
    assert cuerpo["filas_rechazadas_por_codigo"] == sum(1 for m in por_fila.values() if m & set(CODIGO))


@then(parsers.re(r'trae alumnos_rechazados_por_nota (?P<por_nota>[0-9]+) y filas_rechazadas_por_codigo (?P<por_codigo>[0-9]+)$'))
def _trae_los_dos_conteos_de_la_cabecera(ctx: Escenario, por_nota: str, por_codigo: str) -> None:
    _comprobar_conteos(_cuerpo(ctx), por_nota, por_codigo)


@then("la respuesta trae solo carga_id, estado, provisional, conjunto_reglas, conjunto_reglas_estado, parametros_pendientes, "
      "meta_pct, corte_rojo_pct, alumnos_rechazados_por_nota, filas_rechazadas_por_codigo e indicadores")
def _lista_cerrada_de_la_cabecera(ctx: Escenario) -> None:
    cuerpo = _cuerpo(ctx)
    assert set(cuerpo) == set(CABECERA) and len(cuerpo) == 11, sorted(cuerpo)
    ejemplo = _ejemplo_del_contrato()
    if ejemplo is None:
        ctx.request.node.user_properties.append(("criterio_relajado", "sin ABET_FRONT_RAIZ no se compara con el contrato"))
    else:
        assert set(ejemplo) == set(cuerpo), "las claves de la cabecera no son las de la sección 13.2 del contrato"


@then("ningún valor de la respuesta trae un número de fila, un código, un nombre o un correo de estudiante")
def _sin_datos_de_estudiantes(ctx: Escenario) -> None:
    texto = ctx.respuesta.text
    assert ctx.cuenta("estudiante") > 0, "la base no tiene estudiantes, así que la prueba no revisaría nada"
    assert not OCHO_CIFRAS.search(texto) and "@" not in texto and "example.invalid" not in texto
    for [codigo] in ctx.filas("SELECT codigo FROM abet.estudiante"):
        assert str(codigo) not in texto
    claves = set(_cuerpo(ctx)) | {c for i in _cuerpo(ctx)["indicadores"] for c in i}
    assert not {c for c in claves if "fila" in c} - {"filas_rechazadas_por_codigo"}, claves
    assert not {c for c in claves if c in ("codigo", "nombre", "correo", "username", "fila_origen")}, claves


@then(parsers.re(r'la ruta 13 de la carga B trae alumnos_rechazados_por_nota (?P<por_nota>[0-9]+) y '
                 r'filas_rechazadas_por_codigo (?P<por_codigo>[0-9]+)'))
def _la_carga_b_sin_rechazados(ctx: Escenario, por_nota: str, por_codigo: str) -> None:
    carga_b = ctx.extras["cargas"]["B"]
    cuerpo = _cabecera_de(ctx, carga_b)
    assert cuerpo["carga_id"] == carga_b
    _comprobar_conteos(cuerpo, por_nota, por_codigo)
    ctx.extras["cuerpo_b"] = cuerpo


@then(parsers.re(r'sus indicadores 5\.1, 5\.2 y 5\.3 traen (?P<a>[0-9]+), (?P<b>[0-9]+) y (?P<c>[0-9]+) de (?P<calificados>[0-9]+), '
                 r'con faltan_para_la_meta (?P<f1>[0-9]+), (?P<f2>[0-9]+) y (?P<f3>[0-9]+)'))
def _indicadores_de_la_carga_b(ctx: Escenario, a: str, b: str, c: str, calificados: str, f1: str, f2: str, f3: str) -> None:
    indicadores = ctx.extras["cuerpo_b"]["indicadores"]
    assert [i["pi"] for i in indicadores] == ["5.1", "5.2", "5.3"]
    assert [(i["logrados"], i["calificados"], i["faltan_para_la_meta"]) for i in indicadores] == [
        (int(a), int(calificados), int(f1)), (int(b), int(calificados), int(f2)), (int(c), int(calificados), int(f3))]


@then("la ruta 13 de la carga A responde 409, porque ya no está publicada")
def _la_carga_a_responde_409(ctx: Escenario) -> None:
    respuesta = ctx.sesion(DOCENTE_410).get(f"/api/cargas/{ctx.extras['cargas']['A']}/indicadores")
    assert respuesta.status_code == 409, respuesta.text
    assert respuesta.headers["cache-control"] == "no-store"
