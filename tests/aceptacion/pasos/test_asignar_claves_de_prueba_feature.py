"""Pasos de asignar_claves_de_prueba.feature (spec 018, T034, US-171, SC-049), con pytest-bdd en español.

El .feature manda. db/herramientas/asignar_claves.py corre en este proceso, en su modo local (--local), contra la copia del
escenario del clúster desechable de tests/cluster_desechable.py, o por el camino del Windows con un doble de subprocess.run
que rechaza todo programa distinto de ssh. Nunca toca localhost:5432, Neon ni el Windows de Jefferson. La clave sale de un
getpass simulado y se comprueba que no aparece en la salida. Los datos son inventados.
"""

from __future__ import annotations

import getpass
import importlib.util
import re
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
FEATURE = "specs/018-activacion-por-enlace/aceptacion/asignar_claves_de_prueba.feature"
REAL = "profesor.real@ejemplo.test"
HASH_DEL_ARCHIVO = re.compile(r"\$argon2id\$")


@scenario(FEATURE, "Un correo de persona real se rechaza con cualquier marca de entorno")
def test_un_correo_de_persona_real_se_rechaza_con_cualquier_marca() -> None:
    """US-171, SC-049, con tres marcas."""


@scenario(FEATURE, "Una lista con una persona real y una cuenta de prueba no escribe ninguna")
def test_una_lista_con_una_persona_real_no_escribe_ninguna() -> None:
    """US-171, SC-049."""


@scenario(FEATURE, "Una cuenta de prueba sigue funcionando con --archivo-claves")
def test_una_cuenta_de_prueba_sigue_funcionando_con_archivo_claves() -> None:
    """US-171, SC-049."""


@scenario(FEATURE, "La bandera retirada ya no existe")
def test_la_bandera_retirada_ya_no_existe() -> None:
    """US-171, SC-049."""


@scenario(FEATURE, "Con --rama principal se sigue exigiendo --confirmo-principal")
def test_con_rama_principal_se_sigue_exigiendo_confirmo_principal() -> None:
    """US-171, SC-049."""


@scenario(FEATURE, "El camino por el Windows sigue llevando las claves por la entrada estándar")
def test_el_camino_por_el_windows_sigue_llevando_las_claves_por_la_entrada_estandar() -> None:
    """US-171, SC-049."""


@scenario(FEATURE, "Los textos de la spec 013 y 016 que citaban la bandera quedan alineados")
def test_los_textos_que_citaban_la_bandera_quedan_alineados() -> None:
    """US-171, SC-049."""


E.instalar_pasos_comunes()


# Dado

@given(parsers.re(r'la base con la marca "(?P<marca>[^"]+)"'))
def _marca(ctx: Escenario, marca: str) -> None:
    E.marcar(ctx, E.marca_de_la_frase(marca))


@given(parsers.re(r'el archivo de claves "claves_de_humo" con modo 600 y la línea "(?P<linea>[^"]+)"'))
def _archivo_de_claves(ctx: Escenario, tmp_path: Path, linea: str) -> None:
    archivo = tmp_path / "claves_de_humo"
    archivo.write_text(linea + "\n", encoding="utf-8")
    archivo.chmod(0o600)
    ctx.extras["archivo_de_claves"] = archivo
    ctx.extras["linea_del_archivo"] = linea


# Cuando

@when(parsers.re(r'se prueba "asignar_claves\.py --rama develop --correos (?P<correo>[^ ]+)" con el doble de subprocess\.run, '
                 r'que solo admite el programa ssh'))
def _por_el_windows(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str],
                    monkeypatch: pytest.MonkeyPatch, correo: str) -> None:
    modulo = E.herramienta("asignar_claves")
    ctx.extras["modulo_asignar_claves"] = modulo
    monkeypatch.setattr(modulo, "ENV_NEON", E.archivo_de_neon(tmp_path))
    ctx.extras["doble_ssh"] = E.DobleDeWindows()
    monkeypatch.setattr(getpass, "getpass", lambda *_: E.CLAVE)
    E.correr(ctx, "asignar_claves", ["--rama", "develop", "--correos", correo], capfd, monkeypatch)


@when(parsers.re(r'Jefferson corre "asignar_claves\.py --rama principal --correos (?P<correo>[^ ]+)"'))
def _principal_sin_confirmar(ctx: Escenario, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
                             correo: str) -> None:
    monkeypatch.setattr(getpass, "getpass", lambda *_: pytest.fail("no debe pedir ninguna clave"))
    E.correr(ctx, "asignar_claves", ["--rama", "principal", "--correos", correo], capfd, monkeypatch)


@when("se lee asignar_claves.py y asignar_claves.sql")
def _lee_los_archivos(ctx: Escenario) -> None:
    carpeta = RAIZ / "db" / "herramientas"
    ctx.extras["texto_de_la_herramienta"] = {nombre: (carpeta / nombre).read_text(encoding="utf-8")
                                             for nombre in ("asignar_claves.py", "asignar_claves.sql")}


# Entonces

@then("acceso.credencial no gana ninguna fila de esa cuenta")
def _sin_credencial_de_la_cuenta(ctx: Escenario) -> None:
    assert E.tiene_credencial(ctx, REAL) is False
    assert ctx.conteos() == ctx.extras["antes_018"]


@then("acceso.credencial no gana ninguna fila")
def _sin_credenciales(ctx: Escenario) -> None:
    assert ctx.conteos() == ctx.extras["antes_018"]
    assert not E.tiene_credencial(ctx, "docente410@example.invalid")


@then(parsers.re(r'acceso.credencial tiene 1 fila de "(?P<correo>[^"]+)" con hash_clave que empieza por "(?P<inicio>[^"]+)"'))
def _credencial_argon2id(ctx: Escenario, correo: str, inicio: str) -> None:
    filas = ctx.filas("SELECT c.hash_clave FROM acceso.credencial c JOIN acceso.usuario_autorizado u USING (usuario_id)"
                      " WHERE u.correo = %s", correo)
    assert len(filas) == 1 and filas[0][0].startswith(inicio)
    assert E.CLAVE not in filas[0][0] and E.CLAVE not in ctx.extras["corrida"].salida
    archivo = ctx.extras["archivo_de_claves"]
    assert archivo.read_text(encoding="utf-8") == f"{correo} {E.CLAVE}\n" and E.modo(archivo) == 0o600


@then(parsers.re(r'el error contiene "(?P<texto>[^"]+)"'))
def _error_contiene(ctx: Escenario, texto: str) -> None:
    assert texto in ctx.extras["corrida"].err


@then("no se pide ninguna contraseña por getpass")
def _no_se_pidio(ctx: Escenario) -> None:
    # La bandera retirada se rechaza al analizar los argumentos, antes de cualquier getpass: la salida es 2 y no hay base.
    assert ctx.extras["corrida"].codigo == 2 and ctx.extras["corrida"].conexiones == 0


@then("ningún argumento del proceso hijo contiene la contraseña ni una clave de Neon")
def _argumentos_limpios(ctx: Escenario) -> None:
    [llamada] = ctx.extras["doble_ssh"].llamadas
    argumentos = " ".join(llamada["orden"])
    for secreto in (E.CLAVE, "Clave-De-Base-Inventada-7", "$argon2id$"):
        assert secreto not in argumentos, "un secreto viaja por los argumentos"


@then("la entrada estándar de ssh las lleva")
def _entrada_estandar(ctx: Escenario) -> None:
    [llamada] = ctx.extras["doble_ssh"].llamadas
    entrada = llamada["input"].decode("utf-8")
    assert E.CLAVE not in entrada, "la clave viaja al Windows"
    assert "Clave-De-Base-Inventada-7" in entrada and "$argon2id$" in entrada
    assert "getenv hash ABET_HASH_CLAVE" in entrada
    salida = ctx.extras["corrida"].salida
    assert E.CLAVE not in salida and "$argon2id$" not in salida and "Clave-De-Base-Inventada-7" not in salida


@then("ninguno de los dos archivos define ni nombra la bandera retirada ni el parámetro \"produccion\"")
def _sin_la_bandera(ctx: Escenario) -> None:
    for nombre, texto in ctx.extras["texto_de_la_herramienta"].items():
        assert "produccion" not in texto.lower(), f"{nombre} todavía nombra la bandera retirada"


@then("BR-ACCESO-16 y BR-ACCESO-19 de specs/features/acceso/acceso.spec.md traen su cambio fechado del 2026-12-09")
def _reglas_con_su_cambio(ctx: Escenario) -> None:
    texto = (RAIZ / "specs" / "features" / "acceso" / "acceso.spec.md").read_text(encoding="utf-8")
    for regla in ("BR-ACCESO-16", "BR-ACCESO-19"):
        cuerpo = texto.split(f"### {regla}:", 1)[1].split("\n### ", 1)[0]
        assert re.search(r"\*\*Cambio del 2026-12-09 \(spec 018, US-171", cuerpo), f"{regla} no trae su cambio fechado"


# Pruebas simples. Lo que el .feature no nombra

def test_el_rechazo_de_dominio_no_pide_clave_ni_abre_conexion(
        ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    """La lista se rechaza entera antes de cualquier getpass y de cualquier psql, así que ninguna clave se pide en vano."""
    E.activacion().preparar(ctx)
    monkeypatch.setattr(getpass, "getpass", lambda *_: pytest.fail("no debe pedir ninguna clave"))
    corrida = E.correr(ctx, "asignar_claves", ["--local", "--correos", f"docente410@example.invalid,{REAL}"], capfd,
                       monkeypatch)
    assert corrida.codigo == 1 and corrida.err.startswith("CLAVES_DOMINIO") and corrida.conexiones == 0
    assert REAL not in corrida.salida


def test_el_sql_tambien_rechaza_un_dominio_ajeno_si_se_corre_solo(ctx: Escenario) -> None:
    """Si alguien corre asignar_claves.sql sin la herramienta, la base rechaza igual con CLAVES_DOMINIO."""
    E.activacion().preparar(ctx)
    E.activacion().cuenta(ctx, REAL)
    E.marcar(ctx, "preview")
    corrida = E.REAL_RUN(["psql", "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1", "-v", f"correo={REAL}", "-f",
                          str(RAIZ / "db" / "herramientas" / "asignar_claves.sql")],
                         env={**E.entorno_de(ctx), "ABET_HASH_CLAVE": E.activacion().hc(ctx)}, capture_output=True, text=True,
                         check=False)
    assert corrida.returncode != 0 and "CLAVES_DOMINIO" in corrida.stderr
    assert not E.tiene_credencial(ctx, REAL)
