"""Pasos de parametro_so.feature (US-311 de la spec 024), con pytest-bdd en español.

El .feature manda. Los pasos viven en pasos_so_024.py y aquí quedan los escenarios y los pasos propios de este archivo. Cada
«Entonces» se comprueba con la respuesta de las rutas 7, 19 y 22, con las entradas del .zip o las celdas del libro y con la base
desechable del escenario, y los esperados están escritos a mano desde el .feature.
"""

from __future__ import annotations

import io
import re
import zipfile
from typing import Any

import pytest
from pytest_bdd import parsers, scenario, then, when

from .pasos_so_024 import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_so_024 import (CORREO, ERROR_INTERNO, LECTURAS_DEL_LIBRO, Escenario, el_zip, libro, mundo_450010, nombre_en_filename,
                          nombre_en_filename_estrella, pedir, pis_de, valores)

FEATURE = "specs/024-entregables-por-so/aceptacion/parametro_so.feature"


@scenario(FEATURE, "Un so con otra forma responde 422 sin leer la base")
def test_un_so_con_otra_forma_responde_422_sin_leer_la_base() -> None:
    """US-311."""


@scenario(FEATURE, "Un profesor con un so mal formado recibe 403 en la ruta 19")
def test_un_profesor_con_un_so_mal_formado_recibe_403_en_la_ruta_19() -> None:
    """US-311."""


@scenario(FEATURE, "El so mal formado se evalúa después de la sesión, el rol, el periodo y la asignatura")
def test_el_so_mal_formado_se_evalua_despues_de_la_sesion_el_rol_el_periodo_y_la_asignatura() -> None:
    """US-311."""


@scenario(FEATURE, "Un SO que el curso no mide responde 422 en las rutas 19 y 22 sin armar ningún libro")
def test_un_so_que_el_curso_no_mide_responde_422_en_las_rutas_19_y_22() -> None:
    """US-311."""


@scenario(FEATURE, "Un curso fuera del alcance responde el 409 de hoy con cualquier so")
def test_un_curso_fuera_del_alcance_responde_el_409_de_hoy_con_cualquier_so() -> None:
    """US-311."""


@scenario(FEATURE, "La ruta 7 con un so mal formado responde 422 en una sección propia")
def test_la_ruta_7_con_un_so_mal_formado_responde_422_en_una_seccion_propia() -> None:
    """US-311."""


@scenario(FEATURE, "La ruta 7 con una sección ajena responde el 403 de hoy con cualquier so")
def test_la_ruta_7_con_una_seccion_ajena_responde_el_403_de_hoy_con_cualquier_so() -> None:
    """US-311."""


@scenario(FEATURE, "La ruta 7 con un SO que la carga no mide responde 422 sin armar el libro")
def test_la_ruta_7_con_un_so_que_la_carga_no_mide_responde_422_sin_armar_el_libro() -> None:
    """US-311."""


@scenario(FEATURE, "Sin so la ruta 19 entrega el .zip de la 0.17.0, sin carpetas nuevas ni cabecera del R-18")
def test_sin_so_la_ruta_19_entrega_el_zip_de_la_0_17_0() -> None:
    """US-311."""


@scenario(FEATURE, "Sin so la ruta 22 entrega el R-18 de la 0.17.0 con todos los PI del curso")
def test_sin_so_la_ruta_22_entrega_el_r18_de_la_0_17_0() -> None:
    """US-311."""


@scenario(FEATURE, "Sin so la ruta 7 entrega el R-17 de la 0.17.0 con los tres PI de la carga")
def test_sin_so_la_ruta_7_entrega_el_r17_de_la_0_17_0() -> None:
    """US-311."""


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(rf'(?P<correo>{CORREO}) pide GET /api/cargas/\{{carga de la 410(?: de 450010)?\}}/r17\.xlsx(?P<consulta>\?\S*)?'))
def cuando_pide_la_ruta_7(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str, consulta: str | None) -> None:
    carga = mundo_450010(ctx)["carga"][410]
    pedir(ctx, monkeypatch, correo, f"/api/cargas/{carga}/r17.xlsx{consulta or ''}")


@when(parsers.re(r'"(?P<correo>[^"]+)" pide la ruta 22 con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def cuando_pide_la_ruta_22(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str, periodo: str, asignatura: str) -> None:
    pedir(ctx, monkeypatch, correo, f"/api/resumen-curso/r18.xlsx?periodo={periodo}&asignatura={asignatura}")


# ---------------------------------------------------------------------------------------------------------------------
# Entonces
# ---------------------------------------------------------------------------------------------------------------------

@then("la ruta no arma ningún libro, ni siquiera con una fila «Pendiente»")
def entonces_ningun_libro(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 422, ctx.respuesta.text
    assert ctx.respuesta.content[:2] != b"PK" and not ctx.respuesta.headers["content-type"].startswith("application/vnd.openxml")
    assert "Pendiente" not in ctx.respuesta.text and set(ctx.respuesta.json()) == {"detail"}
    assert not any(lectura in LECTURAS_DEL_LIBRO for lectura in ctx.extras["lecturas"]), ctx.extras["lecturas"]


@then("la respuesta no trae IndexError ni un error interno")
def entonces_sin_error_interno(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code != 500
    assert "IndexError" not in ctx.respuesta.text and ERROR_INTERNO not in ctx.respuesta.text


@then(parsers.re(r"la cabecera Content-Disposition trae attachment, filename (?P<respaldo>\S+) y filename\* con «(?P<nombre>[^»]+)» en UTF-8"))
def entonces_content_disposition_del_zip(ctx: Escenario, respaldo: str, nombre: str) -> None:
    assert respaldo.isascii()
    cabecera = ctx.respuesta.headers["content-disposition"]
    assert cabecera.startswith(f'attachment; filename="{respaldo}"; filename*=UTF-8\'\''), cabecera
    assert nombre_en_filename_estrella(ctx) == nombre
    assert cabecera.isascii()


@then(parsers.re(r"las entradas de R-17 del \.zip son (?P<lista>«[^»]+»(?:, «[^»]+»)* y «[^»]+»), en ese orden"))
def entonces_entradas_de_r17(ctx: Escenario, lista: str) -> None:
    esperadas = re.findall(r"«([^»]+)»", lista)
    assert len(esperadas) == 3
    assert el_zip(ctx).namelist() == esperadas


@then("el .zip trae 3 entradas y ninguna carpeta del Portafolio")
def entonces_tres_entradas_sin_portafolio(ctx: Escenario) -> None:
    entradas = el_zip(ctx).namelist()
    assert len(entradas) == 3, entradas
    for carpeta in ("Reporte de Nivel de Cumplimiento", "Encuesta de Percepción", "Plan de Mejora", "Rúbricas"):
        assert not [e for e in entradas if carpeta in e], (carpeta, entradas)
    assert all(re.fullmatch(r"90[123]/[^/]+\.xlsx", e) for e in entradas), entradas


@then("la respuesta no trae la cabecera X-ABET-R18")
def entonces_sin_cabecera_r18(ctx: Escenario) -> None:
    assert "x-abet-r18" not in {k.lower() for k in ctx.respuesta.headers}


@then(parsers.re(r"la hoja «I_y_II» trae los bloques de los PI (?P<pis>[0-9.]+(?:, [0-9.]+)* y [0-9.]+)"))
def entonces_bloques_de_los_pi(ctx: Escenario, pis: str) -> None:
    esperados = pis_de(pis)
    assert esperados == ["4.1", "4.2", "5.1", "5.2"]
    # Cada bloque de un PI abre con una fila «PI medido →» y el código del PI en la celda siguiente.
    filas = [[c for c in fila if c is not None] for fila in valores(ctx.respuesta.content)["I_y_II"]]
    medidos = [str(fila[fila.index("PI medido →") + 1]) for fila in filas if "PI medido →" in fila]
    assert medidos == esperados, medidos


@then("el nombre del archivo no termina en _PROPUESTA")
def entonces_sin_propuesta(ctx: Escenario) -> None:
    assert not nombre_en_filename(ctx).removesuffix(".xlsx").endswith("_PROPUESTA")


@then(parsers.re(r"(?P<celda>B1[5-9]) de «Cursos de Carrera» dice «(?P<texto>[^»]+)»"))
def entonces_celda(ctx: Escenario, celda: str, texto: str) -> None:
    assert libro(ctx.respuesta.content)["Cursos de Carrera"][celda].value == texto


@then(parsers.re(r"las celdas B17, B18 y B19 de «Cursos de Carrera» dicen (?P<pis>[0-9.]+, [0-9.]+ y [0-9.]+)"))
def entonces_celdas_de_los_pi(ctx: Escenario, pis: str) -> None:
    assert pis == "2.1, 2.2 y 5.1"
    hoja = libro(ctx.respuesta.content)["Cursos de Carrera"]
    assert [hoja[c].value for c in ("B17", "B18", "B19")] == ["2.1", "2.2", "5.1"]
