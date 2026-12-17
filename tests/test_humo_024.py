"""Pruebas del modo --humo-024 de scripts/api_local.sh (T550 de la spec 024), sin armar la API ni un clúster.

La siembra misma la prueba el humo (scripts/sembrar_humo_024.py sobre un clúster desechable) y las rutas las prueban
tests/test_api_so_024.py y los .feature de la 024. Aquí se prueban la exclusión con los otros modos, el modo seco y que el guion
nombre su siembra. Cada prueba cubre lo que debe pasar y lo que no debe pasar (AGENTS.md, regla 8).
"""

from __future__ import annotations

import os
import signal
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
API_LOCAL = RAIZ / "scripts" / "api_local.sh"
CUENTAS_024 = ["docente410@example.invalid", "docente.varias@example.invalid", "coordinacion@example.invalid",
               "profesor.901@example.invalid", "profesor.902@example.invalid", "profesor.903@example.invalid",
               "coordinacion.curso@example.invalid", "direccion.amb@example.invalid"]


def _correr(*argumentos: str, seco: bool = False) -> tuple[int, str, str]:
    entorno = {**os.environ, **({"ABET_API_LOCAL_SECO": "1"} if seco else {})}
    proceso = subprocess.Popen(["bash", str(API_LOCAL), *argumentos], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               cwd=RAIZ, env=entorno, start_new_session=True)
    try:
        salida, error = proceso.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        os.killpg(proceso.pid, signal.SIGTERM)
        proceso.communicate()
        pytest.fail("api_local.sh no salió: armó un clúster")
    return proceso.returncode, salida, error


@pytest.mark.parametrize("otro", ["--quimica", "--humo-022", "--humo-025"])
def test_humo_024_se_excluye_con_los_otros_modos_con_salida_2_y_sin_armar_nada(otro: str) -> None:
    for orden in ((otro, "--humo-024"), ("--humo-024", otro)):
        codigo, salida, error = _correr(*orden)
        assert codigo == 2 and "--humo-024" in error and "excluyen" in error
        assert "API en http" not in salida and "ok migraciones" not in salida


def test_el_modo_seco_de_humo_024_da_el_conjunto_aprobado_y_las_cuentas_del_curso_de_dos_so() -> None:
    codigo, salida, _ = _correr("--humo-024", "--sin-https", "--puerto", "8011", seco=True)
    assert codigo == 0
    impreso = dict(linea.split("=", 1) for linea in salida.splitlines() if linea.startswith(("CONJUNTO=", "USUARIOS=")))
    assert impreso["CONJUNTO"] == "R-PRUEBA-022" and impreso["USUARIOS"].split() == CUENTAS_024
    assert "ok migraciones" not in salida


@pytest.mark.parametrize("argumentos", [(), ("--quimica",), ("--humo-022",), ("--humo-025",)])
def test_sin_humo_024_el_modo_seco_no_trae_las_cuentas_ni_el_conjunto_del_humo_024(argumentos: tuple[str, ...]) -> None:
    codigo, salida, _ = _correr(*argumentos, seco=True)
    assert codigo == 0 and "CONJUNTO=R-PRUEBA-022" not in salida and "profesor.903@example.invalid" not in salida


def test_con_humo_024_el_guion_corre_su_siembra_y_la_opcion_desconocida_nombra_el_modo() -> None:
    assert "sembrar_humo_024.py" in API_LOCAL.read_text(encoding="utf-8")
    codigo, _, error = _correr("--humo-026")
    assert codigo == 2 and "Opción desconocida --humo-026" in error and "[--humo-024]" in error
