"""Pasos de pantallas_del_tablero.feature de la spec 011 (US-180 a US-185 y las pantallas de US-188).

Los 18 escenarios son de P8, P9 y P10, que prueban Vitest (@delegado_a_vitest) y Playwright (@playwright) en el Front.
Cambio del 2026-12-18 (spec 026, T805). Los títulos son los de las pruebas del PR 3 del Front, que en Vitest pueden empezar
en minúscula, y quedan retirados los cuatro escenarios cuyas piezas salieron de P8 y P9 (la tabla, el gráfico de columnas, el
color de una sección sin meta y el texto de competencia de US-186). Antes eran 22.
Este módulo no repite sus pasos. Cada escenario comprueba, con ABET_FRONT_RAIZ, que el Front tiene una prueba con su
título exacto, de Vitest en tests/ o de Playwright en e2e/ según su etiqueta, y que no es un it.todo ni un skip. Si el
título no existe, el escenario falla con el título que falta, y la propiedad de la prueba nombra el archivo del Front que
lo comprueba, como test_alcance_resultados_feature.py. Sin ABET_FRONT_RAIZ los escenarios terminan en skip con su
razón, y la CI del Back clona el Front y pasa la variable.

La búsqueda usa pruebas_del_front() de scripts/matriz_cumplimiento.py, la misma que arma la matriz de cumplimiento.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from pytest_bdd.scenario import scenario_wrapper_template_registry

RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature"
TIPOS = {"delegado_a_vitest": "Vitest", "playwright": "Playwright"}

scenarios(FEATURE)


def _generador() -> Any:
    if "matriz_cumplimiento" not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(
            "matriz_cumplimiento", RAIZ / "scripts" / "matriz_cumplimiento.py")
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["matriz_cumplimiento"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["matriz_cumplimiento"]


@pytest.fixture(scope="module")
def pruebas_del_front() -> list[Any]:
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    if not raiz:
        pytest.skip("Sin ABET_FRONT_RAIZ no se busca la prueba de pantalla en el Front; la CI del Back la pasa.")
    assert Path(raiz).is_dir(), f"ABET_FRONT_RAIZ no es una carpeta: {raiz}"
    return _generador().pruebas_del_front(Path(raiz))


@pytest.fixture(autouse=True)
def pantalla_delegada(request: pytest.FixtureRequest, pruebas_del_front: list[Any]) -> None:
    """Exige la prueba del Front con el título exacto y deja su archivo en la propiedad del escenario."""
    if request.node.function not in scenario_wrapper_template_registry:
        return  # una prueba propia de este módulo, que no es un escenario
    plantilla = scenario_wrapper_template_registry[request.node.function]
    etiquetas = set(plantilla.tags)
    delegadas = sorted(etiquetas & TIPOS.keys())
    assert len(delegadas) == 1, f"«{plantilla.name}» debe llevar @delegado_a_vitest o @playwright, y solo una"
    etiqueta = delegadas[0]
    del_tipo = [p for p in pruebas_del_front if p.tipo == TIPOS[etiqueta] and p.titulo == plantilla.name]
    assert del_tipo, f"el Front no tiene una prueba de {TIPOS[etiqueta]} con el título exacto «{plantilla.name}»"
    vivas = [p for p in del_tipo if not p.pendiente]
    assert vivas, f"la prueba del Front «{plantilla.name}» es un it.todo o un skip ({', '.join(p.archivo for p in del_tipo)})"
    carpeta = "tests/" if etiqueta == "delegado_a_vitest" else "e2e/"
    ajenas = [p.archivo for p in vivas if not p.archivo.startswith(carpeta)]
    assert not ajenas, f"«{plantilla.name}» está en {', '.join(ajenas)} y debería estar en {carpeta}"
    propiedad = "delegado_a_vitest" if etiqueta == "delegado_a_vitest" else "delegado_a_playwright"
    archivos = "; ".join(sorted({f"{p.archivo} › {p.titulo}" for p in vivas}))
    request.node.user_properties.append((propiedad, f"{plantilla.name} → {archivos}"))


@given(parsers.re(r"(?P<texto>.+)"))
def _dado(texto: str) -> None:
    """El paso lo comprueba el Front. Aquí solo cuenta la prueba que lo liga."""


@when(parsers.re(r"(?P<texto>.+)"))
def _cuando(texto: str) -> None:
    """El paso lo comprueba el Front."""


@then(parsers.re(r"(?P<texto>.+)"))
def _entonces(texto: str) -> None:
    """El paso lo comprueba el Front."""


RETIRADOS = (
    "La tabla de P8 ordena por profesor descendente y colorea el porcentaje con la meta",
    "El gráfico de columnas ordena a los profesores por su promedio",
    "Una sección sin meta definida va sin color",
    "El texto filtra por la competencia que contiene lo escrito",
)


def test_los_cuatro_escenarios_retirados_por_la_spec_026_no_vuelven() -> None:
    """Lo que no debe pasar. US-186 y las piezas que salieron (AD-443, J-209) no tienen escenario en este archivo."""
    texto = (RAIZ / FEATURE).read_text(encoding="utf-8")
    titulos = [linea.split("Escenario:", 1)[1].strip() for linea in texto.splitlines() if "Escenario:" in linea]
    assert len(titulos) == 18 and len(set(titulos)) == 18
    seguido = " ".join(texto.replace("\n#", " ").split())
    for retirado in RETIRADOS:
        assert retirado not in titulos
        assert f"«{retirado}»" in seguido, f"el encabezado debe decir por qué se retiró «{retirado}»"
    assert "@US-186" not in texto
