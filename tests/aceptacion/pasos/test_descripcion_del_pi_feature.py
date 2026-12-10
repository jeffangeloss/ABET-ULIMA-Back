"""Pasos de US-241 en descripcion_del_pi.feature (spec 021, BR-MEJORA-26), ejecutables con pytest-bdd en español.

El .feature manda. Este módulo enlaza con @scenario los cuatro escenarios del Back; los de @delegado_a_vitest y
@playwright los prueba el Front. Cada «Entonces» se compara con la respuesta de las rutas 12 y 13 y con abet.pi en
PostgreSQL, sin dobles del sistema bajo prueba.

El archivo no trae Antecedentes (spec 021, SIN_ANTECEDENTES de test_lectura_gherkin_es.py). Los escenarios de la 412 piden
la fixture _base_varias, que arma una base desechable con los datos de varias secciones de 2026-2 y la API con
PERIODO_VIGENTE «2026-2» y R-2026-BORRADOR, como la spec 015. El escenario de la 701 arma su propia base con el paso de la
spec 008 de conftest.py. Cada escenario trabaja en una copia propia del clúster de tests/cluster_desechable.py.

La lista cerrada de claves de la ruta 13 se compara con la que este módulo escribe a mano y, cuando ABET_FRONT_RAIZ lo
señala, con el ejemplo de la sección 13.2 de docs/03-api/contrato.md del Front.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then

Escenario = Any
FEATURE = "specs/021-p4-tabla-y-pestanas/aceptacion/descripcion_del_pi.feature"
CLAVES_RUTA_12 = ["so", "pi", "instrumento", "nivel_esperado", "estudiantes_por_nivel", "logrados", "calificados",
                  "sin_evidencia", "total", "pct_sobre_calificados", "pct_sobre_total", "meta_pct", "en_meta",
                  "alumnos_para_la_meta", "faltan_para_la_meta", "pasa_la_meta_por"]
CLAVES_RUTA_13 = [*CLAVES_RUTA_12, "semaforo", "hallazgo", "tipo_registro", "descripcion_pi"]
# Niveles de la 701 con 34 alumnos, todos con evidencia, como el export de carga_quimica.feature de la spec 008.
NIVELES_DE_LA_701 = (4, 8, 12, 10)
OCHO_CIFRAS = re.compile(r"(?<![0-9A-Za-z])[0-9]{8}(?![0-9A-Za-z])")
CORREO = re.compile(r"[^\s@]+@[^\s@]+")


@pytest.fixture
def _base_varias(ctx: Escenario) -> None:
    ctx.crear_base("varias")
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "0")
    ctx.api.cliente()


@scenario(FEATURE, "La ruta 13 trae la descripción de cada PI de su catálogo")
def test_la_ruta_13_trae_la_descripcion_de_cada_pi(_base_varias: None) -> None:
    """US-241, BR-MEJORA-26."""


@scenario(FEATURE, "La 701 de 5643 trae la descripción de Industrial y no la de Ambiental")
def test_la_701_trae_la_descripcion_de_industrial() -> None:
    """US-241, BR-MEJORA-26, con el código 6.1 en dos catálogos."""


@scenario(FEATURE, "La ruta 12 no suma la descripción del PI")
def test_la_ruta_12_no_suma_la_descripcion(_base_varias: None) -> None:
    """US-241, BR-RESULTADOS-09."""


@scenario(FEATURE, "La ruta 13 trae solo su lista cerrada de claves con la descripción del PI")
def test_la_ruta_13_trae_su_lista_cerrada(_base_varias: None) -> None:
    """US-241, BR-MEJORA-26."""


# Ayudas

def _indicadores_13(ctx: Escenario) -> list[dict[str, Any]]:
    assert ctx.respuesta is not None and ctx.respuesta.status_code == 200, ctx.respuesta.text
    indicadores = ctx.respuesta.json()["indicadores"]
    assert indicadores, "la ruta 13 no trae indicadores"
    return indicadores


def _descripciones(ctx: Escenario, catalogo: str) -> dict[str, str]:
    """Código y descripción de cada PI de una versión del catálogo, leídos de abet.pi."""
    return dict(ctx.filas(
        "SELECT p.codigo, p.descripcion FROM abet.pi p JOIN abet.catalogo_version cv USING (catalogo_version_id)"
        " WHERE cv.codigo = %s", catalogo))


def _ejemplo_del_contrato(seccion: str) -> dict[str, Any] | None:
    """Respuesta de ejemplo de una sección del contrato del Front, o None sin ABET_FRONT_RAIZ, como en la spec 015.

    Con la variable definida el contrato tiene que existir, para que una copia del Front sin él no deje pasar el paso
    (hallazgo de la revisión de codex del 2026-12-10, T242).
    """
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    if not raiz:
        return None
    contrato = Path(raiz) / "docs" / "03-api" / "contrato.md"
    assert contrato.is_file(), f"ABET_FRONT_RAIZ no tiene {contrato}"
    texto = contrato.read_text(encoding="utf-8")
    bloque = texto.split(f"### {seccion}", 1)[1].split("```jsonc", 1)[1].split("```", 1)[0]
    return json.loads("\n".join(linea for linea in bloque.splitlines() if not linea.lstrip().startswith("//")))


# Dado

@given("el export de 34 filas de la 701 de 5643 publicado")
def _701_publicada(ctx: Escenario) -> None:
    # La carga PUBLICADA se arma con la misma ayuda de las specs 009 y 015, sin pasar por el lector, porque el escenario
    # prueba qué descripción lee la ruta 13 del plan de la carga y no la lectura del export (revisión de codex, T242).
    assert sum(NIVELES_DE_LA_701) == 34
    ctx.carga_id = ctx.publicar_seccion_de_quimica("701", NIVELES_DE_LA_701)


# Entonces

@then(parsers.re(r"cada indicador trae descripcion_pi igual a abet\.pi\.descripcion de su PI en (?P<catalogo>[A-Z]+-[0-9]{4})"))
def _descripcion_del_catalogo(ctx: Escenario, catalogo: str) -> None:
    catalogo_pi = _descripciones(ctx, catalogo)
    indicadores = _indicadores_13(ctx)
    assert [(i["pi"], i["descripcion_pi"]) for i in indicadores] == [(i["pi"], catalogo_pi[i["pi"]]) for i in indicadores]


@then(parsers.re(r'el indicador (?P<pi>[0-9]+\.[0-9]+) trae descripcion_pi "(?P<texto>[^"]+)"'))
def _descripcion_de_un_pi(ctx: Escenario, pi: str, texto: str) -> None:
    [indicador] = [i for i in _indicadores_13(ctx) if i["pi"] == pi]
    assert indicador["descripcion_pi"] == texto


@then(parsers.re(r'no trae "(?P<texto>[^"]+)", que es el texto de (?P<pi>[0-9]+\.[0-9]+) en (?P<catalogo>[A-Z]+-[0-9]{4})'))
def _sin_el_texto_de_otro_catalogo(ctx: Escenario, texto: str, pi: str, catalogo: str) -> None:
    assert _descripciones(ctx, catalogo)[pi] == texto, f"«{texto}» no es el texto de {pi} en {catalogo}"
    assert all(i["descripcion_pi"] != texto for i in _indicadores_13(ctx))


@then("ningún indicador de la ruta 12 trae descripcion_pi")
def _ruta_12_sin_descripcion(ctx: Escenario) -> None:
    assert ctx.respuesta is not None and ctx.respuesta.status_code == 200, ctx.respuesta.text
    indicadores = [i for s in ctx.respuesta.json()["secciones"] for i in s["indicadores"]]
    assert indicadores, "la ruta 12 no trae indicadores"
    assert all("descripcion_pi" not in i for i in indicadores)
    ctx.extras["indicadores_12"] = indicadores


@then("cada indicador de la ruta 12 conserva su lista cerrada de claves")
def _ruta_12_lista_cerrada(ctx: Escenario) -> None:
    indicadores = ctx.extras["indicadores_12"]
    assert all(set(i) == set(CLAVES_RUTA_12) and len(i) == 16 for i in indicadores), [list(i) for i in indicadores]


@then("cada indicador trae 20 claves, las 19 anteriores más descripcion_pi")
def _ruta_13_veinte_claves(ctx: Escenario) -> None:
    indicadores = _indicadores_13(ctx)
    assert all(set(i) == set(CLAVES_RUTA_13) and len(i) == 20 for i in indicadores), [list(i) for i in indicadores]


@then("descripcion_pi es un texto del catálogo y no un nombre, un código ni un correo de estudiante")
def _descripcion_sin_datos_de_estudiantes(ctx: Escenario) -> None:
    # abet.estudiante guarda solo el código de 8 cifras (V1_08) y la base no tiene nombres de estudiantes (AGENTS.md,
    # regla 6), así que basta con que el texto sea una descripción de abet.pi sin códigos ni correos.
    catalogo = {texto for (texto,) in ctx.filas("SELECT descripcion FROM abet.pi")}
    codigos = {codigo for (codigo,) in ctx.filas("SELECT codigo FROM abet.estudiante")}
    assert codigos, "la base no tiene estudiantes con los que comparar"
    for indicador in _indicadores_13(ctx):
        texto = indicador["descripcion_pi"]
        assert isinstance(texto, str) and texto in catalogo, (indicador["pi"], texto)
        assert not OCHO_CIFRAS.search(texto) and not CORREO.search(texto), (indicador["pi"], texto)
        assert not any(codigo in texto for codigo in codigos), indicador["pi"]


@then("con ABET_FRONT_RAIZ, el ejemplo 13.2 de docs/03-api/contrato.md del Front trae las mismas 20 claves")
def _contrato_del_front(ctx: Escenario) -> None:
    ejemplo = _ejemplo_del_contrato("13.2")
    if ejemplo is None:
        ctx.request.node.user_properties.append(("criterio_relajado", "sin ABET_FRONT_RAIZ no se compara con el contrato"))
    else:
        assert len(ejemplo["indicadores"]) == 3, "el ejemplo 13.2 trae 5.1, 5.2 y 5.3"
        for indicador in ejemplo["indicadores"]:
            assert set(indicador) == set(CLAVES_RUTA_13), (indicador.get("pi"), "las claves no son las de la sección 13.2")
