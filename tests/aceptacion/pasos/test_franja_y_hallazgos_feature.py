"""Pasos de franja_y_hallazgos.feature (spec 020, US-220), ejecutables con pytest-bdd en español.

El .feature manda. Los cinco escenarios sin @delegado_a_vitest corren aquí contra el R-17 que genera abet_carga/r17.py,
la ruta 13 y la declaración de la ruta 16, con una base desechable propia del clúster de tests/cluster_desechable.py.
Los de la pantalla y de la ruta 28 los prueba Vitest en el Front.

Las cargas salen de publicar() de tests/cargas_de_prueba.py con los repartos de la 410 de los datos sintéticos, que dan
63,6 %, 63,6 % y 72,7 % en 5.1, 5.2 y 5.3. Los conjuntos R-PRUEBA-INCOMPLETO, R-PRUEBA-SIN-META, R-PRUEBA-SIN-META_LOGRO y
R-PRUEBA-SIN-NIVEL_ESPERADO existen solo en la base de cada escenario.
"""

from __future__ import annotations

import io
import re
import sys
from typing import Any

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
FEATURE = "specs/020-textos-sin-ia/aceptacion/franja_y_hallazgos.feature"
HOJA = "Cursos de Carrera"
REPARTOS = {"5.1": (1, 3, 4, 3), "5.2": (1, 3, 4, 3), "5.3": (1, 2, 5, 3)}
PARAMETROS = {"META_LOGRO": {"meta_logro": None}, "NIVEL_ESPERADO": {"nivel_esperado": None}}


@scenario(FEATURE, "Con las reglas en borrador, la franja del R-17 dice lo mismo que la pantalla y la Constancia conserva "
                   "el código")
def test_la_franja_del_r17_con_reglas_en_borrador() -> None:
    """US-220, G4-134 y J-153."""


@scenario(FEATURE, "Con un conjunto aprobado al que le falta un parámetro, la franja del R-17 lo dice sin el código")
def test_la_franja_del_r17_con_un_parametro_que_falta() -> None:
    """US-220, G4-133."""


@scenario(FEATURE, "La declaración con reglas sin meta responde 409 con las reglas de la carrera")
def test_la_declaracion_sin_meta_responde_409() -> None:
    """US-220, G4-027."""


@scenario(FEATURE, "El hallazgo de un PI con un parámetro sin definir habla de las reglas de la carrera")
def test_el_hallazgo_sin_parametro_habla_de_las_reglas() -> None:
    """US-220, G4-086, con sus dos Ejemplos."""


@scenario(FEATURE, "El hallazgo de un PI con cifras dice el porcentaje de alumnos con el nombre del nivel y la meta aparte")
def test_el_hallazgo_con_cifras_dice_alumnos_y_nivel() -> None:
    """US-220, G4-088."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_020(ctx: Escenario) -> None:
    ctx.crear_base("varias")
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "0")
    ctx.api.cliente()


# Ayudas

def _filas() -> list[Any]:
    columnas = [[nivel for nivel, cantidad in enumerate(reparto, start=1) for _ in range(cantidad)]
                for reparto in REPARTOS.values()]
    return [C.Fila(2 + i, str(99000001 + i), tuple(columna[i] for columna in columnas)) for i in range(11)]


def _profesor(numero: str) -> str:
    return A.DOCENTE_411 if numero == "411" else A.DOCENTE_410


def _publicar(ctx: Escenario, numero: str, nombre: str, conjunto: str) -> int:
    carga = C.publicar(ctx.api.dueno, asignatura="450002", numero=numero, pis=list(REPARTOS), filas=_filas(),
                       nombre_archivo=nombre, conjunto=conjunto, subida_por=_profesor(numero))
    ctx.extras["carga"] = carga
    ctx.extras["profesor"] = _profesor(numero)
    return carga


def _crear_conjunto(ctx: Escenario, conjunto: str, sin: str | None) -> None:
    """Crea el conjunto APROBADO de prueba que el escenario nombra, con la meta o el nivel que falta."""
    if conjunto == C.BORRADOR:
        return
    cambios: dict[str, Any] = {"meta_logro": 0.80, "nivel_esperado": 3, "corte_rojo": 0.75}
    if sin is not None:
        cambios.update(PARAMETROS[sin])
    C.conjunto_aprobado(ctx.api.dueno, conjunto, completo=conjunto != "R-PRUEBA-INCOMPLETO", **cambios)


# Dado

@given(parsers.re(r'la (?P<numero>41[0-9]) de 450002 publicada(?: desde "(?P<nombre>[^"]+)")? con "?(?P<conjunto>R-[A-Z0-9_-]+)"?'
                  r'(?: en (?P<estado>[A-Z]+))?(?:, sin (?P<sin>META_LOGRO|NIVEL_ESPERADO))?'
                  r'(?P<declaracion> y su declaración completa)?'))
def _publicada(ctx: Escenario, numero: str, nombre: str | None, conjunto: str, estado: str | None, sin: str | None,
               declaracion: str | None) -> None:
    if conjunto == "R-PRUEBA-SIN-META":
        sin = "META_LOGRO"
    _crear_conjunto(ctx, conjunto, sin)
    estado_real = ctx.uno("SELECT estado FROM abet.conjunto_reglas WHERE version = %s", conjunto)
    assert estado_real == (estado or "BORRADOR"), (conjunto, estado_real)
    carga = _publicar(ctx, numero, nombre or f"inventado_450002_{numero}.xlsx", conjunto)
    if declaracion:
        C.declarar(ctx.api.dueno, carga)


@given(parsers.re(r'la 410 de 450002 publicada con R-PRUEBA-SIN-META en APROBADO, sin META_LOGRO'))
def _publicada_sin_meta(ctx: Escenario) -> None:
    _crear_conjunto(ctx, "R-PRUEBA-SIN-META", "META_LOGRO")
    _publicar(ctx, "410", "inventado_450002_410.xlsx", "R-PRUEBA-SIN-META")


# Cuando

@when(parsers.re(r'se genera su R-17'))
def _genera_el_r17(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(ctx.extras["profesor"]).get(f"/api/cargas/{ctx.extras['carga']}/r17.xlsx")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    ctx.extras["nombre"] = re.search(r'filename="([^"]+)"', ctx.respuesta.headers["content-disposition"])[1]
    ctx.extras["libro"] = load_workbook(io.BytesIO(ctx.respuesta.content))


@when(parsers.re(r'el docente410@example\.invalid declara el análisis de esa carga'))
def _declara(ctx: Escenario) -> None:
    ctx.antes = ctx.conteos()
    ctx.respuesta = ctx.sesion(A.DOCENTE_410).post(f"/api/cargas/{ctx.extras['carga']}/mejora/declaracion",
                                                   json={"version": 0})


@when(parsers.re(r'el docente410@example\.invalid pide la ruta 13 de esa carga'))
def _pide_la_ruta_13(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(A.DOCENTE_410).get(f"/api/cargas/{ctx.extras['carga']}/indicadores")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


# Entonces

def _hoja(ctx: Escenario, nombre: str) -> Any:
    return ctx.extras["libro"][nombre]


@then(parsers.re(r'B7 de la hoja "Cursos de Carrera" dice «(?P<texto>[^»]+)»'))
def _b7_dice(ctx: Escenario, texto: str) -> None:
    assert _hoja(ctx, HOJA)["B7"].value == texto


@then(parsers.re(r'B7 no contiene «(?P<uno>[^»]+)» ni «(?P<otro>[^»]+)»'))
def _b7_no_contiene(ctx: Escenario, uno: str, otro: str) -> None:
    franja = _hoja(ctx, HOJA)["B7"].value
    assert uno not in franja and otro not in franja, franja


@then(parsers.re(r'B7 no contiene «(?P<uno>[^»]+)»$'))
def _b7_no_contiene_uno(ctx: Escenario, uno: str) -> None:
    assert uno not in _hoja(ctx, HOJA)["B7"].value


@then(parsers.re(r'la fila «Conjunto de reglas» de la hoja «Constancia» dice «(?P<texto>[^»]+)»'))
def _fila_del_conjunto(ctx: Escenario, texto: str) -> None:
    pares = {a.value: b.value for a, b in _hoja(ctx, "Constancia").iter_rows(min_col=1, max_col=2) if a.value is not None}
    assert pares["Conjunto de reglas"] == texto


@then(parsers.re(r'el nombre del archivo termina en "(?P<sufijo>[^"]+)"'))
def _el_nombre_termina_en(ctx: Escenario, sufijo: str) -> None:
    assert ctx.extras["nombre"].endswith(sufijo)


@then(parsers.re(r'el archivo se llama "(?P<nombre>[^"]+)"'))
def _el_archivo_se_llama(ctx: Escenario, nombre: str) -> None:
    assert ctx.extras["nombre"] == nombre


@then(parsers.re(r'la API responde 409 con (?P<cuerpo>\{"detail": ".+"\})'))
def _responde_409(ctx: Escenario, cuerpo: str) -> None:
    import json
    assert ctx.respuesta.status_code == 409, ctx.respuesta.text
    assert ctx.respuesta.json() == json.loads(cuerpo)


@then(parsers.re(r'abet\.mejora_declaracion no tiene filas de esa carga'))
def _sin_declaracion(ctx: Escenario) -> None:
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", ctx.extras["carga"]) == 0


def _hallazgo(ctx: Escenario, pi: str) -> str:
    [indicador] = [i for i in ctx.respuesta.json()["indicadores"] if i["pi"] == pi]
    return indicador["hallazgo"]


@then(parsers.re(r'(?:el hallazgo de|el de) (?P<pi>5\.[0-9]) dice «(?P<texto>[^»]+)»'))
def _el_hallazgo_dice(ctx: Escenario, pi: str, texto: str) -> None:
    assert _hallazgo(ctx, pi) == texto
    # Lo que no debe pasar: la frase retirada del conjunto de reglas ni la cifra pegada a la meta con una coma.
    assert "conjunto de reglas" not in texto and ", meta" not in texto


@then(parsers.re(r'los de 5\.2 y 5\.3 dicen lo mismo con su PI'))
def _los_demas_dicen_lo_mismo(ctx: Escenario) -> None:
    for pi in ("5.2", "5.3"):
        assert _hallazgo(ctx, pi) == f"{pi}: las reglas de la carrera aún no definen la meta o el nivel esperado."
    assert not re.search(r"conjunto de reglas", " ".join(_hallazgo(ctx, pi) for pi in ("5.1", "5.2", "5.3")))
