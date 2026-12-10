"""Pasos de constancia_y_enlaces.feature (spec 020, US-227 y US-229), ejecutables con pytest-bdd en español.

El .feature manda. Los tres escenarios sin @delegado_a_vitest corren aquí contra la API real y una base desechable propia
del clúster de tests/cluster_desechable.py: la hoja Constancia del R-17, la fila «Columnas de PI» con sus cuatro Ejemplos y
las respuestas 410 de las rutas de activación. Los demás los prueba Vitest en el Front.

La copia del export con otro encabezado usa copia_con_encabezado() de test_nivel_en_p3_y_constancia_feature.py, que este
módulo carga por su ruta, porque tests/ no es un paquete. Los pasos de la spec 018 (la cuenta, el enlace, el envío y la
respuesta 410) viven en el conftest.py de esta carpeta.
"""

from __future__ import annotations

import importlib.util
import io
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
A = sys.modules["api_de_prueba"]
FEATURE = "specs/020-textos-sin-ia/aceptacion/constancia_y_enlaces.feature"
NOMBRE = "sintetico_20262_450002_410.xlsx"
# El patrón de _archivo_descrito del conftest.py, repetido para que este módulo lo sustituya con el mismo nombre de paso.
DESCRITO = (r'(?P<que>una copia de "[^"]+" .+|un PDF inventado de una página con el nombre "[^"]+"'
            r'|el mismo PDF con el nombre "[^"]+"|un \.xlsx inventado de .+'
            r'|un contenedor OLE inventado sin cifrado con el nombre "[^"]+"'
            r'|un zip inventado que no es un libro con el nombre "[^"]+"|un archivo vacío con el nombre "[^"]+")')
CAMBIO = re.compile(r'una copia de "(?P<base>[^"]+)" cuya columna del PI (?P<pi>[0-9]\.[0-9]) declara "(?P<encabezado>[^"]+)"')


def _nivel() -> ModuleType:
    if "pasos_nivel_de_la_spec_020" not in sys.modules:
        ruta = Path(__file__).with_name("test_nivel_en_p3_y_constancia_feature.py")
        especificacion = importlib.util.spec_from_file_location("pasos_nivel_de_la_spec_020", ruta)
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["pasos_nivel_de_la_spec_020"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["pasos_nivel_de_la_spec_020"]


@scenario(FEATURE, "La hoja Constancia del R-17 dice la huella del archivo y el origen de sus números sin la base")
def test_la_hoja_constancia_dice_la_huella_del_archivo_y_el_origen_sin_la_base() -> None:
    """US-227, G4-152 y G4-123."""


@scenario(FEATURE, "La fila «Columnas de PI» dice el puntaje máximo de cada columna con su unidad")
def test_la_fila_columnas_de_pi_dice_el_puntaje_maximo_con_su_unidad() -> None:
    """US-227, G4-161, con sus cuatro Ejemplos."""


@scenario(FEATURE, "Las rutas de activación responden 410 con la acción en su orden")
def test_las_rutas_de_activacion_responden_410_con_la_accion_en_su_orden() -> None:
    """US-229, G4-017, con sus dos Ejemplos."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_020(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "0")
    ctx.api.cliente()


# Dado

@given(parsers.re(DESCRITO), target_fixture=None)
def _archivo_descrito(ctx: Escenario, que: str) -> None:
    partes = CAMBIO.fullmatch(que)
    ctx.archivo = (_nivel().copia_con_encabezado(ctx, partes["base"], partes["pi"], partes["encabezado"])
                   if partes else ctx.copia_de(que))


@given(parsers.re(r'la 410 de 450002 publicada desde "(?P<nombre>[^"]+)" con su declaración completa'))
def _publicada_y_declarada(ctx: Escenario, nombre: str) -> None:
    respuesta = ctx.subir(A.DOCENTE_410, ctx.de_inventados(nombre), nombre, "410")
    assert respuesta.status_code == 201 and ctx.cuerpo()["estado"] == "PUBLICADA", respuesta.text
    ctx.declarada_antes_del_r17(ctx.carga_id)


# Cuando

def _libro_del_r17(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(A.DOCENTE_410).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    ctx.extras["constancia"] = load_workbook(io.BytesIO(ctx.respuesta.content))["Constancia"]


@when(parsers.re(r'se genera su R-17'))
def _genera_el_r17(ctx: Escenario) -> None:
    _libro_del_r17(ctx)


@when(parsers.re(r'el docente410@example\.invalid la sube a la 410 de 450002 y se genera el R-17 de esa carga'))
def _sube_y_genera(ctx: Escenario) -> None:
    contenido, nombre = ctx.archivo
    respuesta = ctx.subir(A.DOCENTE_410, contenido, nombre, "410")
    assert respuesta.status_code == 201 and ctx.cuerpo()["estado"] == "PUBLICADA", respuesta.text
    ctx.declarada_antes_del_r17(ctx.carga_id)
    _libro_del_r17(ctx)


# Entonces

def _pares(ctx: Escenario) -> dict[Any, Any]:
    hoja = ctx.extras["constancia"]
    return {a.value: b.value for a, b in hoja.iter_rows(min_col=1, max_col=2) if a.value is not None}


def _textos(ctx: Escenario) -> list[str]:
    return [str(c.value) for fila in ctx.extras["constancia"].iter_rows() for c in fila if c.value is not None]


@then(parsers.re(r'la hoja Constancia tiene la fila «Huella del archivo \(SHA-256\)» con la huella completa del archivo'))
def _la_huella(ctx: Escenario) -> None:
    assert _pares(ctx)["Huella del archivo (SHA-256)"] == ctx.huella(ctx.de_inventados(NOMBRE))


@then(parsers.re(r'su última fila dice «(?P<texto>[^»]+)»'))
def _ultima_fila(ctx: Escenario, texto: str) -> None:
    assert _textos(ctx)[-1] == texto


@then(parsers.re(r'ninguna celda de la hoja dice «(?P<uno>[^»]+)», «(?P<dos>[^»]+)» ni «(?P<tres>[^»]+)»'))
def _sin_retiradas(ctx: Escenario, uno: str, dos: str, tres: str) -> None:
    for retirada in (uno, dos, tres):
        assert not [t for t in _textos(ctx) if retirada in t], retirada


@then(parsers.re(r'la fila «Columnas de PI» de la hoja Constancia dice «(?P<columna>[^»]+)» para el PI 5\.1'))
def _columnas_de_pi(ctx: Escenario, columna: str) -> None:
    [propia] = re.findall(r"5\.1 \([^)]*\)", _pares(ctx)["Columnas de PI"])
    assert propia == columna
    assert "Total Pts" not in _pares(ctx)["Columnas de PI"] and "en la base" not in _pares(ctx)["Columnas de PI"]


@then(parsers.re(r'el cuerpo no dice «(?P<retirada>[^»]+)»'))
def _el_cuerpo_no_dice(ctx: Escenario, retirada: str) -> None:
    assert retirada not in ctx.respuesta.text
