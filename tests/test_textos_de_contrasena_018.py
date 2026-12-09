"""Los textos que dicen cómo obtiene su contraseña una persona real (spec 018, US-171).

Cambio del 2026-12-09: asignar_claves.py solo admite cuentas de example.invalid, así que ninguna herramienta que registra
personas reales manda a asignarles la contraseña con ella. Cada persona la escribe con el enlace de activación que Jefferson
genera con generar_enlaces.py (en la vista previa, --rama develop), y ningún texto menciona un código por correo.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
HERRAMIENTAS = ("cargar_programacion", "registrar_coordinacion", "sembrar_quimica")


@pytest.mark.parametrize("nombre", HERRAMIENTAS)
def test_us171_la_herramienta_no_manda_a_asignar_la_contrasena_de_una_persona_real(nombre: str) -> None:
    texto = (RAIZ / "db" / "herramientas" / f"{nombre}.py").read_text(encoding="utf-8")
    assert "asignar_claves" not in texto
    assert not re.search(r"código por correo", texto)


@pytest.mark.parametrize("nombre", HERRAMIENTAS)
def test_us171_la_herramienta_manda_al_enlace_de_activacion(nombre: str) -> None:
    texto = (RAIZ / "db" / "herramientas" / f"{nombre}.py").read_text(encoding="utf-8")
    assert "generar_enlaces.py" in texto and "--rama develop" in texto
