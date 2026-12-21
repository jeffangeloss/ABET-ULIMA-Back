"""Pasos de so_en_el_avance.feature (US-317 de la spec 024), con pytest-bdd en español.

El .feature manda. La ruta 17 (GET /api/avance) suma a cada sección el campo `so`, la lista ascendente de los SO del plan de su
asignatura en el periodo. Cada «Entonces» se comprueba con la respuesta de la API, con las rutas 19 y 22 y con consultas a la base
desechable del escenario, y los esperados están escritos a mano desde el .feature. Los pasos compartidos viven en pasos_so_024.py.
"""

from __future__ import annotations

import json
import re
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import r17

from .pasos_so_024 import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_so_024 import (C, CORREO, COORD, OCHO_CIFRAS, Escenario, cuerpo_del_avance, pedir, plan_de, seccion_del_avance)

FEATURE = "specs/024-entregables-por-so/aceptacion/so_en_el_avance.feature"
COORDINACION = "coordinacion@example.invalid"
CLAVES_DE_SECCION = {"seccion_id", "asignatura", "numero", "etapa", "carga_id", "r17", "so", "trabajos"}


@scenario(FEATURE, "Cada sección trae los SO del plan de su asignatura en orden ascendente")
def test_cada_seccion_trae_los_so_del_plan_de_su_asignatura_en_orden_ascendente() -> None:
    """US-317."""


@scenario(FEATURE, "Una sección sin carga trae los SO de su asignatura")
def test_una_seccion_sin_carga_trae_los_so_de_su_asignatura() -> None:
    """US-317."""


@scenario(FEATURE, "Una asignatura sin plan trae una lista vacía")
def test_una_asignatura_sin_plan_trae_una_lista_vacia() -> None:
    """US-317."""


@scenario(FEATURE, "La lista sale en orden ascendente aunque el plan se haya cargado en desorden")
def test_la_lista_sale_en_orden_ascendente_aunque_el_plan_se_haya_cargado_en_desorden() -> None:
    """US-317."""


@scenario(FEATURE, "La lista une los SO de todas las carreras del plan")
def test_la_lista_une_los_so_de_todas_las_carreras_del_plan() -> None:
    """US-317."""


@scenario(FEATURE, "La lista coincide con los SO que las rutas 19 y 22 aceptan")
def test_la_lista_coincide_con_los_so_que_las_rutas_19_y_22_aceptan() -> None:
    """US-317."""


@scenario(FEATURE, "Las claves de cada sección son las de hoy más so")
def test_las_claves_de_cada_seccion_son_las_de_hoy_mas_so() -> None:
    """US-317."""


@scenario(FEATURE, "La ruta 17 sigue sin armar libros ni escribir archivos")
def test_la_ruta_17_sigue_sin_armar_libros_ni_escribir_archivos() -> None:
    """US-317."""


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given("el plan de 2026-2 de 450002, 450010 y 450020 con las secciones del periodo inventado")
def dado_el_plan_del_periodo(ctx: Escenario) -> None:
    ctx.crear_base("varias")
    assert plan_de(ctx, "450002") == ["5.1", "5.2", "5.3"]
    assert plan_de(ctx, "450010") == ["2.1", "2.2", "5.1"]
    assert plan_de(ctx, "450020") == []
    secciones = ctx.filas("SELECT a.codigo, s.numero FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo"
                          " pe ON pe.periodo_id = s.periodo_id WHERE pe.codigo = '2026-2' ORDER BY 1, 2")
    assert [("450002", n) for n in ("410", "411", "412")] + [("450010", n) for n in ("410", "412")] == [
        s for s in secciones if s[0] in ("450002", "450010")]


@given("la 412 de 450010 sin carga")
def dado_la_412_sin_carga(ctx: Escenario) -> None:
    assert ctx.cuenta("carga", "seccion_id = %s", ctx.seccion_id("412", "450010")) == 0


@given("una sección de 450020 en 2026-2")
def dado_una_seccion_de_450020(ctx: Escenario) -> None:
    antes = ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '450020'")
    assert antes == 0
    C.seccion(ctx.api.dueno, "450020", "900")
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '450020'") == 1


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(rf"(?P<correo>{CORREO}) pide GET /api/avance\?periodo=2026-2"))
def cuando_pide_la_ruta_17(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str) -> None:
    pedir(ctx, monkeypatch, correo, "/api/avance?periodo=2026-2")


@when(parsers.re(rf"(?P<correo>{CORREO}) pide el avance de 2026-2"))
def cuando_pide_el_avance(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str) -> None:
    pedir(ctx, monkeypatch, correo, "/api/avance?periodo=2026-2")


@when(parsers.re(rf"(?P<correo>{CORREO}) pide el avance de 2026-2 y GET (?P<ruta>/api/resumen-curso/\S+)"))
def cuando_pide_el_avance_y_la_ruta(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str, ruta: str) -> None:
    pedir(ctx, monkeypatch, correo, "/api/avance?periodo=2026-2")
    ctx.extras["avance"] = ctx.respuesta
    pedir(ctx, monkeypatch, correo, ruta)


# ---------------------------------------------------------------------------------------------------------------------
# Entonces
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"la sección (?P<numero>[0-9]{3}) de (?P<asignatura>[0-9]+) trae so (?P<so>\[[0-9, ]*\])"))
def entonces_la_seccion_trae_so(ctx: Escenario, numero: str, asignatura: str, so: str) -> None:
    assert seccion_del_avance(ctx, asignatura, numero)["so"] == json.loads(so)


@then(parsers.re(r"la sección (?P<numero>[0-9]{3}) de (?P<asignatura>[0-9]+) trae etapa (?P<etapa>[A-Z_]+) y so (?P<so>\[[0-9, ]*\])"))
def entonces_la_seccion_trae_etapa_y_so(ctx: Escenario, numero: str, asignatura: str, etapa: str, so: str) -> None:
    seccion = seccion_del_avance(ctx, asignatura, numero)
    assert (seccion["etapa"], seccion["carga_id"], seccion["so"]) == (etapa, None, json.loads(so))


@then(parsers.re(r"la sección de (?P<asignatura>450020) trae so (?P<so>\[\])"))
def entonces_la_seccion_sin_plan(ctx: Escenario, asignatura: str, so: str) -> None:
    secciones = [s for s in cuerpo_del_avance(ctx)["secciones"] if s["asignatura"]["codigo"] == asignatura]
    assert len(secciones) == 1, secciones
    assert secciones[0]["so"] == [] and isinstance(secciones[0]["so"], list)


@then(parsers.re(r"las secciones (?P<lista>901, 902 y 903) de 999001 traen so (?P<so>\[[0-9, ]*\])"))
def entonces_las_secciones_traen_so(ctx: Escenario, lista: str, so: str) -> None:
    esperado = json.loads(so)
    assert [s["numero"] for s in cuerpo_del_avance(ctx)["secciones"] if s["asignatura"]["codigo"] == "999001"] == ["901", "902", "903"]
    for numero in re.findall(r"[0-9]{3}", lista):
        assert seccion_del_avance(ctx, "999001", numero)["so"] == esperado, numero


@then(parsers.re(r"la lista so de la 901 (?P<modo>incluye|no incluye) (?P<so>[0-9]+) y la respuesta es (?P<resto>200|422 con «[^»]+»)"))
def entonces_la_lista_y_la_ruta(ctx: Escenario, modo: str, so: str, resto: str) -> None:
    del_avance = ctx.extras["avance"]
    assert del_avance.status_code == 200, del_avance.text
    [novecientos_uno] = [s for s in del_avance.json()["secciones"] if s["asignatura"]["codigo"] == "999001" and s["numero"] == "901"]
    lista = novecientos_uno["so"]
    assert (int(so) in lista) == (modo == "incluye"), lista
    if resto == "200":
        assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    else:
        detalle = re.fullmatch(r"422 con «([^»]+)»", resto)[1]
        assert (ctx.respuesta.status_code, ctx.respuesta.json()) == (422, {"detail": detalle})
        assert "content-disposition" not in {k.lower() for k in ctx.respuesta.headers}


@then("cada sección trae solo las claves seccion_id, asignatura, numero, etapa, carga_id, r17 y so, y r17 trae solo listo, motivo, provisional, declarada y descargado")
def entonces_claves_cerradas(ctx: Escenario) -> None:
    cuerpo = cuerpo_del_avance(ctx)
    assert len(cuerpo["secciones"]) == 3
    for seccion in cuerpo["secciones"]:
        assert set(seccion) == CLAVES_DE_SECCION, sorted(seccion)
        # Spec 025 (FR-304 y FR-351) suma declarada y descargado al final de r17.
        assert list(seccion["r17"]) == ["listo", "motivo", "provisional", "declarada", "descargado"]
        assert isinstance(seccion["r17"]["listo"], bool)
    assert set(cuerpo) == {"periodo", "conteo", "secciones"}


@then("so es una lista de números enteros y no de textos")
def entonces_so_son_enteros(ctx: Escenario) -> None:
    for seccion in cuerpo_del_avance(ctx)["secciones"]:
        assert isinstance(seccion["so"], list) and seccion["so"] == [4, 5]
        assert all(isinstance(n, int) and not isinstance(n, bool) for n in seccion["so"])


@then("la respuesta no trae porcentajes, niveles, correos, nombres de personas ni números de ocho cifras")
def entonces_sin_datos_de_personas(ctx: Escenario) -> None:
    cuerpo_del_avance(ctx)
    assert ctx.cuenta("medicion") > 0, "la base no tiene mediciones, así que la prueba no revisaría nada"
    texto = ctx.respuesta.text
    assert not OCHO_CIFRAS.search(texto), "la respuesta trae un número de ocho cifras"
    for prohibido in ("pct", "porcentaje", "nivel", "logro", "@", "hash", "clave", "estudiante", "nombre_archivo", "subida_por",
                      "profesores", "docente", "profesor inventado", "correo", "n_total", "declaracion"):
        assert prohibido not in texto.lower(), f"la respuesta trae «{prohibido}»"


@then("la ruta no carga la plantilla del R-17 ni escribe ningún archivo")
def entonces_sin_libros(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    from openpyxl import Workbook

    def prohibido(*_: Any, **__: Any) -> None:
        raise AssertionError("la ruta 17 no arma libros, no abre la plantilla ni escribe archivos")

    for nombre in ("_libro", "load_workbook", "Workbook"):
        monkeypatch.setattr(r17, nombre, prohibido)
    monkeypatch.setattr(Workbook, "save", prohibido)
    monkeypatch.setattr(r17, "PLANTILLA", tmp_path / "no_existe.xlsx")
    antes = ctx.conteos()
    pedir(ctx, monkeypatch, COORD, "/api/avance?periodo=2026-2")
    assert [seccion_del_avance(ctx, "999001", n)["r17"]["listo"] for n in ("901", "902", "903")] == [True] * 3
    assert ctx.conteos() == antes, "la lectura escribió en la base"
    assert list(tmp_path.iterdir()) == []
    assert not any(lectura in ("generar", "armar", "rubrica") for lectura in ctx.extras["lecturas"]), ctx.extras["lecturas"]
