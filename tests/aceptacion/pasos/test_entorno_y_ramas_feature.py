"""Pasos de entorno_y_ramas.feature (spec 018, T038, US-169, SC-047), con pytest-bdd en español.

El .feature manda. El camino por el Windows corre con un doble de subprocess.run que solo admite ssh: «simula la base»
sacando del guion que viaja por la entrada estándar el .sql y sus variables, y corriéndolo con el psql local contra la copia
del escenario del clúster desechable, que lleva la marca de entorno del escenario. Con --local corre contra esa misma copia
con DATABASE_URL. Nunca toca localhost:5432, Neon ni el Windows de Jefferson. Los pasos comunes viven en
tests/enlaces_de_prueba.py. Los datos son inventados: «profesor.real@ejemplo.test» es un dominio reservado para pruebas.
"""

from __future__ import annotations

import importlib.util
import re
import shlex
import sys
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

RAIZ = Path(__file__).resolve().parents[3]


def _ayudas() -> Any:
    """tests/enlaces_de_prueba.py cargado por su ruta, porque tests/ no es un paquete."""
    if "enlaces_de_prueba" not in sys.modules:
        especificacion = importlib.util.spec_from_file_location("enlaces_de_prueba", RAIZ / "tests" / "enlaces_de_prueba.py")
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["enlaces_de_prueba"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["enlaces_de_prueba"]


E = _ayudas()
Escenario = Any
FEATURE = "specs/018-activacion-por-enlace/aceptacion/entorno_y_ramas.feature"
REAL = "profesor.real@ejemplo.test"
DEVELOP = "https://abet-ulima-front-git-develop-jeffangeloss-projects.vercel.app"
PRINCIPAL = "https://abet-ulima-front.vercel.app"
CLAVE_DE_NEON = "Clave-De-" "Base-Inventada-7"


@scenario(FEATURE, "develop usa la dirección de la vista previa")
def test_develop_usa_la_direccion_de_la_vista_previa() -> None:
    """US-169, SC-047."""


@scenario(FEATURE, "La rama principal usa la dirección de Production")
def test_la_rama_principal_usa_la_direccion_de_production() -> None:
    """US-169, SC-047."""


@scenario(FEATURE, "Con --local la dirección es la del Vite local salvo que se pase --url-front")
def test_con_local_la_direccion_es_la_del_vite_local() -> None:
    """US-169, SC-047."""


@scenario(FEATURE, "--url-front solo acepta https o un servidor local y solo con --local")
def test_url_front_solo_acepta_https_o_un_servidor_local_y_solo_con_local() -> None:
    """US-169, SC-047, con cuatro argumentos."""


@scenario(FEATURE, "La rama principal exige --confirmo-principal")
def test_la_rama_principal_exige_confirmo_principal() -> None:
    """US-169, SC-047."""


@scenario(FEATURE, "La marca de la base debe corresponder a la rama")
def test_la_marca_de_la_base_debe_corresponder_a_la_rama() -> None:
    """US-169, SC-047, con cuatro combinaciones."""


@scenario(FEATURE, "Un correo de persona real corre en la rama principal con la marca production sin más banderas")
def test_un_correo_de_persona_real_corre_en_la_rama_principal() -> None:
    """US-169, SC-047."""


@scenario(FEATURE, "El camino por el Windows lleva las claves por la entrada estándar y nunca el token")
def test_el_camino_por_el_windows_lleva_las_claves_por_la_entrada_estandar() -> None:
    """US-169, SC-047."""


@scenario(FEATURE, "Con --local la herramienta usa DATABASE_URL o --base y no pasa por el Windows")
def test_con_local_usa_database_url_y_no_pasa_por_el_windows() -> None:
    """US-169, SC-047."""


@scenario(FEATURE, "Ninguna rama se elige por omisión")
def test_ninguna_rama_se_elige_por_omision() -> None:
    """US-169, SC-047."""


E.instalar_pasos_comunes()


# Dado

@given(parsers.re(r'la marca "(?P<marca>[^"]+)" en la base'))
@given(parsers.re(r'la base con la marca "(?P<marca>[^"]+)"'))
def _marca(ctx: Escenario, marca: str) -> None:
    E.marcar(ctx, E.marca_de_la_frase(marca))
    ctx.extras["marca"] = marca


# Cuando

def _por_el_windows(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
                    argumentos: list[str], simula: bool = True) -> None:
    """Corre la herramienta con --rama y el doble de ssh, que con simula corre el .sql en la copia del escenario."""
    modulo = E.herramienta("generar_enlaces")
    ctx.extras["modulo_generar_enlaces"] = modulo
    monkeypatch.setattr(modulo, "ENV_NEON", E.archivo_de_neon(tmp_path))
    ctx.extras["doble_ssh"] = E.DobleDeWindows(ctx if simula else None)
    if "--correos" not in argumentos:
        argumentos = [*argumentos, "--correos", REAL]
    if "--aplicar" not in argumentos:
        argumentos = [*argumentos, "--aplicar"]
    argumentos = [*argumentos, "--salida", str(E.raiz_de_salida(ctx, tmp_path))]
    E.correr(ctx, "generar_enlaces", argumentos, capfd, monkeypatch, ahora=E.reloj(ctx))


@when(parsers.re(r'se prueba la herramienta con "?(?P<argumentos>--rama [^"]*?)"? y el doble de subprocess\.run'
                 r'(?P<cola>(?:,|\s).*)'))
def _se_prueba(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
               argumentos: str, cola: str) -> None:
    _por_el_windows(ctx, tmp_path, capfd, monkeypatch, shlex.split(argumentos))


# Entonces

@then(parsers.re(r'la dirección del archivo empieza con "(?P<inicio>[^"]+)"'))
def _direccion(ctx: Escenario, inicio: str) -> None:
    direccion = E.enlace_del_texto(E.archivos_de_la_corrida(ctx)[REAL])
    assert direccion.startswith(inicio), direccion.split("#/activar/")[0]


@then(parsers.re(r'con "--url-front (?P<url>[^"]+)" empieza con "(?P<inicio>[^"]+)"'))
def _con_url_front(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
                   url: str, inicio: str) -> None:
    E.correr_frase(ctx, tmp_path, capfd, f"generar_enlaces.py --local --correos {REAL} --aplicar --salida RAIZ_DE_SALIDA "
                   f"--url-front {url}", monkeypatch)
    assert ctx.extras["corrida"].codigo == 0, ctx.extras["corrida"].salida
    assert E.enlace_del_texto(E.archivos_de_la_corrida(ctx)[REAL]).startswith(inicio)


@then("acceso.enlace_activacion de esa base sigue sin filas nuevas")
def _sin_filas_nuevas(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM acceso.enlace_activacion") == 0


@then("la base recibe una fila nueva de acceso.enlace_activacion de esa cuenta")
def _fila_nueva(ctx: Escenario) -> None:
    assert len(E.filas_de_enlace(ctx, REAL)) == 1 and E.pendientes(ctx, REAL) == 1


@then("ningún argumento ni variable de entorno del proceso hijo contiene una clave de Neon")
def _sin_claves_en_argumentos(ctx: Escenario) -> None:
    [llamada] = ctx.extras["doble_ssh"].llamadas
    visible = " ".join(llamada["orden"]) + " " + " ".join(f"{k}={v}" for k, v in (llamada.get("env") or {}).items())
    assert CLAVE_DE_NEON not in visible and "host-develop-inventado" not in visible


@then("la entrada estándar que recibe ssh lleva los correos y los SHA-256 en hexadecimal")
def _entrada(ctx: Escenario) -> None:
    [llamada] = ctx.extras["doble_ssh"].llamadas
    entrada = llamada["input"].decode("utf-8")
    assert REAL in entrada and CLAVE_DE_NEON in entrada
    [exportacion] = re.findall(r"^export HASHES=(\S+)$", entrada, re.MULTILINE)
    assert all(re.fullmatch(r"[0-9a-f]{64}", h) for h in exportacion.split(","))
    assert "getenv hashes ABET_ENLACES_HASHES" in entrada


@then("ni los argumentos ni la entrada estándar contienen el token de ningún enlace")
def _sin_token(ctx: Escenario) -> None:
    [llamada] = ctx.extras["doble_ssh"].llamadas
    visible = " ".join(llamada["orden"]) + llamada["input"].decode("utf-8")
    for texto in E.archivos_de_la_corrida(ctx).values():
        assert E.token_del_texto(texto) not in visible


@then("la salida de la herramienta no repite ninguna clave")
def _salida_sin_claves(ctx: Escenario) -> None:
    salida = ctx.extras["corrida"].salida
    assert CLAVE_DE_NEON not in salida and "host-develop-inventado" not in salida


@then("el doble de subprocess.run no registra ninguna llamada a ssh")
def _sin_ssh(ctx: Escenario) -> None:
    assert "ssh" not in ctx.extras["corrida"].programas and ctx.extras["corrida"].programas == ["psql"]
