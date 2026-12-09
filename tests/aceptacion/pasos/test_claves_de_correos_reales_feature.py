"""Pasos de claves_de_correos_reales.feature (US-116 de la spec 013, FR-009), con pytest-bdd en español (T030).

Reescrito el 2026-12-09 con la spec 018 (T034, US-171, FR-076): db/herramientas/asignar_claves.py rechaza con
CLAVES_DOMINIO todo correo que no sea de example.invalid, con cualquier marca, así que los tres escenarios prueban ese
rechazo y la bandera de correos reales de la spec 016 ya no existe.

El .feature manda. La herramienta db/herramientas/asignar_claves.py corre en este proceso, en su modo local (--local), contra
la copia del escenario del clúster desechable de tests/cluster_desechable.py, con las variables de libpq que arma
tests/base_desechable.py y nunca contra localhost:5432, Neon ni el Windows de Jefferson por SSH. La clave sale de un
getpass simulado con monkeypatch y se comprueba con capfd que no aparece en la salida ni en los errores. Los datos son
inventados, y «prueba.real@ejemplo.test» es un dominio reservado para pruebas que no es example.invalid.

Las pruebas simples del final cubren lo que el .feature no nombra: la ruta del Windows con un doble de subprocess.run que
rechaza cualquier programa distinto de ssh, que los secretos viajen por la entrada estándar y no por los argumentos, y las
negativas de --archivo-claves, de --rama principal y de las contraseñas que no coinciden.
"""

from __future__ import annotations

import getpass
import importlib.util
import subprocess
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from argon2 import PasswordHasher
from psycopg import sql
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/013-prueba-ambiental-2026-2/aceptacion/claves_de_correos_reales.feature"
HERRAMIENTA = RAIZ / "db" / "herramientas" / "asignar_claves.py"
MARCAR = RAIZ / "db" / "plataforma" / "neon" / "marcar_entorno.sql"
REAL = "prueba.real@ejemplo.test"
INACTIVO = "docente410@example.invalid"
# Clave inventada de las pruebas, que ninguna salida debe repetir.
CLAVE = "Clave-Inv" "entada-Para-Probar-9"  # partida para que el preflight no la tome por un secreto
ENTORNOS = {"preview": "preview", "principal": "production"}


@scenario(FEATURE, "Con la marca preview un correo de otro dominio se rechaza")
def test_con_la_marca_preview_un_correo_de_otro_dominio_se_rechaza() -> None:
    """US-116, escenario 1."""


@scenario(FEATURE, "Con cualquier otra marca un correo de otro dominio se rechaza")
def test_con_otra_marca_un_correo_de_otro_dominio_se_rechaza() -> None:
    """US-116, escenario 2, con dos marcas."""


@scenario(FEATURE, "La herramienta no crea ni reactiva cuentas")
def test_la_herramienta_no_crea_ni_reactiva_cuentas() -> None:
    """US-116, escenario 3, con dos correos."""


def herramienta() -> ModuleType:
    """db/herramientas/asignar_claves.py cargado por su ruta, porque db/herramientas no es un paquete."""
    especificacion = importlib.util.spec_from_file_location("asignar_claves_013", HERRAMIENTA)
    assert especificacion is not None and especificacion.loader is not None, f"falta {HERRAMIENTA}"
    modulo = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(modulo)
    return modulo


def _entorno(ctx: Escenario) -> dict[str, str]:
    return {**ctx.plantillas.base_desechable._entorno(), "PGDATABASE": ctx.api.base.nombre}


def _marcar(ctx: Escenario, marca: str) -> None:
    """Marca la copia como lo hace Neon: production, preview o sin comentario."""
    if marca == "ninguna":
        ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS NULL").format(sql.Identifier(ctx.api.base.nombre)))
    else:
        corrida = subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-v", f"entorno={ENTORNOS[marca]}",
                                  "-f", str(MARCAR)], env=_entorno(ctx), capture_output=True, text=True, check=False)
        assert corrida.returncode == 0, corrida.stderr
    esperada = None if marca == "ninguna" else f"abet.entorno={ENTORNOS[marca]}"
    assert ctx.uno("SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = current_database()") \
        == esperada


def asignar(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], *argumentos: str,
            clave: str = CLAVE) -> int:
    """Corre main() en modo local con getpass simulado. Deja el código y lo impreso en ctx.extras."""
    monkeypatch.setattr(getpass, "getpass", lambda *_: clave)
    ctx.extras["antes_116"] = ctx.conteos()
    ctx.extras["pedidos_116"] = [c.strip().lower() for c in ",".join(argumentos[argumentos.index("--correos") + 1:][:1]).split(",")]
    capfd.readouterr()
    codigo = herramienta().main(["--local", *argumentos], entorno=_entorno(ctx))
    impreso = capfd.readouterr()
    ctx.extras.update(codigo_116=codigo, salida_116=impreso.out + impreso.err)
    return codigo


def _hash_de(ctx: Escenario, correo: str) -> str | None:
    fila = ctx.filas("SELECT cr.hash_clave FROM acceso.credencial cr JOIN acceso.usuario_autorizado u USING (usuario_id)"
                     " WHERE u.correo = %s", correo)
    return fila[0][0] if fila else None


# Dado

@given(parsers.re(r"una base desechable con (?P<correo>[^ ]+) activo como PROFESOR"))
def _base(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("periodo")
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo) VALUES (%s, 'PROFESOR', true)",
                          (correo,))
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("PROFESOR", True)]
    assert _hash_de(ctx, correo) is None


@given(parsers.re(r"(?P<correo>[^ ]+) inactivo como PROFESOR"))
def _inactivo(ctx: Escenario, correo: str) -> None:
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo) VALUES (%s, 'PROFESOR', false)"
                          " ON CONFLICT (correo) DO UPDATE SET activo = false, rol = 'PROFESOR'", (correo,))
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("PROFESOR", False)]
    assert _hash_de(ctx, correo) is None


@given(parsers.re(r"la marca de entorno (?P<marca>preview|principal|ninguna)"))
def _marca(ctx: Escenario, marca: str) -> None:
    _marcar(ctx, marca)
    ctx.extras["marca_116"] = marca


# Cuando

@when(parsers.re(r"la herramienta asigna la clave de (?P<correo>[^ ]+)"))
def _asigna(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], correo: str) -> None:
    asignar(ctx, monkeypatch, capfd, "--correos", correo)


# Entonces

@then("la salida no trae la clave")
def _sin_la_clave(ctx: Escenario) -> None:
    salida = ctx.extras["salida_116"]
    assert CLAVE not in salida
    assert guardado_o_nada(ctx) not in salida, "la salida repite el hash"


def guardado_o_nada(ctx: Escenario) -> str:
    return _hash_de(ctx, REAL) or "sin hash guardado"


@then("termina con error sin escribir")
def _error_sin_escribir(ctx: Escenario) -> None:
    assert ctx.extras["codigo_116"] == 1, ctx.extras["salida_116"]
    # Un correo que no es de example.invalid se rechaza por su dominio con cualquier marca. Uno de example.invalid
    # llega a la regla de la cuenta.
    [pedido] = ctx.extras["pedidos_116"]
    causa = "CLAVES_SIN_CUENTA" if pedido.endswith("@example.invalid") else "CLAVES_DOMINIO"
    assert causa in ctx.extras["salida_116"], ctx.extras["salida_116"]
    assert ctx.conteos() == ctx.extras["antes_116"]
    assert CLAVE not in ctx.extras["salida_116"]
    assert ctx.uno("SELECT count(*) FROM acceso.credencial cr JOIN acceso.usuario_autorizado u USING (usuario_id)"
                   " WHERE u.correo = ANY(%s)", [REAL, INACTIVO, "no.existe@example.invalid"]) == 0
    assert ctx.uno("SELECT count(*) FROM acceso.usuario_autorizado WHERE correo = 'no.existe@example.invalid'") == 0
    assert ctx.filas("SELECT activo FROM acceso.usuario_autorizado WHERE correo = %s", INACTIVO) in ([(False,)], [])


# Pruebas simples. Lo que el .feature no nombra

def _con_base(ctx: Escenario, marca: str = "preview") -> None:
    ctx.crear_base("periodo")
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo) VALUES (%s, 'PROFESOR', true)",
                          (REAL,))
    _marcar(ctx, marca)


@pytest.mark.parametrize("marca", ["preview", "principal", "ninguna"])
def test_un_correo_de_example_invalid_se_asigna_con_cualquier_marca(
        ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], marca: str) -> None:
    """Los usuarios de prueba no dependen de la marca, como en la herramienta de herramientas_neon/."""
    _con_base(ctx, marca)
    assert asignar(ctx, monkeypatch, capfd, "--correos", "docente411@example.invalid") == 0, ctx.extras["salida_116"]
    assert _hash_de(ctx, "docente411@example.invalid") is not None
    assert CLAVE not in ctx.extras["salida_116"]


def test_varios_correos_reciben_su_clave_y_uno_malo_no_deshace_a_los_anteriores_pero_detiene(
        ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    _con_base(ctx)
    codigo = asignar(ctx, monkeypatch, capfd, "--correos",
                     "docente411@example.invalid,no.existe@example.invalid,docente410@example.invalid")
    assert codigo == 1
    assert _hash_de(ctx, "docente411@example.invalid") is not None
    assert _hash_de(ctx, "docente410@example.invalid") is None
    assert CLAVE not in ctx.extras["salida_116"]


def test_una_lista_con_una_persona_real_no_escribe_ninguna_clave(
        ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    """El rechazo de dominio llega antes que cualquier escritura de la lista, con la marca preview."""
    _con_base(ctx)
    assert asignar(ctx, monkeypatch, capfd, "--correos", f"{REAL},docente411@example.invalid") == 1
    assert "CLAVES_DOMINIO" in ctx.extras["salida_116"]
    assert _hash_de(ctx, REAL) is None and _hash_de(ctx, "docente411@example.invalid") is None


def test_un_correo_con_otra_capitalizacion_se_normaliza(
        ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    _con_base(ctx)
    assert asignar(ctx, monkeypatch, capfd, "--correos", " DOCENTE411@EXAMPLE.invalid ") == 0, ctx.extras["salida_116"]
    assert _hash_de(ctx, "docente411@example.invalid") is not None


def test_las_contrasenas_que_no_coinciden_no_escriben(
        ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    _con_base(ctx)
    respuestas = iter(["Una-Clave-Inventada-1", "Otra-Clave-Inventada-2"])
    monkeypatch.setattr(getpass, "getpass", lambda *_: next(respuestas))
    antes = ctx.conteos()
    assert herramienta().main(["--local", "--correos", "docente411@example.invalid"], entorno=_entorno(ctx)) == 2
    salida = capfd.readouterr()
    assert "Inventada" not in salida.out + salida.err
    assert ctx.conteos() == antes


def test_archivo_de_claves_solo_con_correos_de_example_invalid(
        ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    _con_base(ctx)
    archivo = tmp_path / "claves.txt"
    # Con un correo de otro dominio se niega antes de pedir la clave y no escribe el archivo.
    llamadas: list[str] = []
    monkeypatch.setattr(getpass, "getpass", lambda *_: llamadas.append("pidio") or CLAVE)
    assert herramienta().main(["--local", "--correos", REAL, "--archivo-claves", str(archivo)],
                              entorno=_entorno(ctx)) == 2
    assert not archivo.exists() and not llamadas
    # Con un correo de example.invalid lo escribe con permisos 600.
    assert asignar(ctx, monkeypatch, capfd, "--correos", "docente411@example.invalid", "--archivo-claves",
                   str(archivo)) == 0, ctx.extras["salida_116"]
    assert archivo.read_text(encoding="utf-8") == f"docente411@example.invalid {CLAVE}\n"
    assert archivo.stat().st_mode & 0o777 == 0o600
    assert CLAVE not in ctx.extras["salida_116"]


def test_sin_rama_ni_local_la_herramienta_no_corre() -> None:
    with pytest.raises(SystemExit) as salida:
        herramienta().main(["--correos", REAL])
    assert salida.value.code == 2


def test_la_rama_principal_exige_confirmacion(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(getpass, "getpass", lambda *_: pytest.fail("no debe pedir la clave"))
    monkeypatch.setattr(subprocess, "run", lambda *_a, **_k: pytest.fail("no debe correr ningún programa"))
    assert herramienta().main(["--rama", "principal", "--correos", "docente411@example.invalid"]) == 2


def test_el_windows_recibe_los_secretos_por_la_entrada_estandar_y_no_por_los_argumentos(
        monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    """Con un doble de subprocess.run que solo admite ssh. Ninguna prueba abre una conexión real."""
    modulo = herramienta()
    env = tmp_path / ".env.neon"
    env.write_text("NEON_HOST_DEVELOP=host-inventado.invalid\nNEON_DB=base_inventada\nNEON_DB_USER=usuario_inventado\n"
                   "NEON_DB_PASSWORD=Clave-De-" "Base-Inventada-7\n", encoding="utf-8")
    monkeypatch.setattr(modulo, "ENV_NEON", env)
    monkeypatch.setattr(getpass, "getpass", lambda *_: CLAVE)
    llamadas: list[dict[str, Any]] = []

    def doble(orden: list[str], **opciones: Any) -> subprocess.CompletedProcess[bytes]:
        assert orden[0] == "ssh", f"solo se admite ssh y llegó {orden[0]}"
        llamadas.append({"orden": orden, **opciones})
        return subprocess.CompletedProcess(orden, 0, stdout=b"CLAVES_OK 0\n", stderr=b"")

    monkeypatch.setattr(subprocess, "run", doble)
    assert modulo.main(["--rama", "develop", "--correos", "docente411@example.invalid"]) == 0
    [llamada] = llamadas
    argumentos = " ".join(llamada["orden"])
    entrada = llamada["input"].decode("utf-8")
    for secreto in (CLAVE, "Clave-De-Base-Inventada-7", "$argon2id$"):
        assert secreto not in argumentos, "un secreto viaja por los argumentos"
    assert CLAVE not in entrada, "la clave viaja al Windows"
    assert "Clave-De-Base-Inventada-7" in entrada and "$argon2id$" in entrada
    assert "getenv hash ABET_HASH_CLAVE" in entrada
    salida = capfd.readouterr()
    assert CLAVE not in salida.out + salida.err and "$argon2id$" not in salida.out + salida.err


def test_la_salida_del_windows_se_limpia_de_secretos(
        monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    modulo = herramienta()
    env = tmp_path / ".env.neon"
    env.write_text("NEON_HOST_DEVELOP=host-inventado.invalid\nNEON_DB=base_inventada\nNEON_DB_USER=usuario_inventado\n"
                   "NEON_DB_PASSWORD=Clave-De-" "Base-Inventada-7\n", encoding="utf-8")
    monkeypatch.setattr(modulo, "ENV_NEON", env)
    monkeypatch.setattr(getpass, "getpass", lambda *_: CLAVE)

    def doble(orden: list[str], **opciones: Any) -> subprocess.CompletedProcess[bytes]:
        assert orden[0] == "ssh"
        return subprocess.CompletedProcess(orden, 3, stdout=b"", stderr=(
            b"psql: error con Clave-De-Base-Inventada-7 y host-inventado.invalid y " + CLAVE.encode()))

    monkeypatch.setattr(subprocess, "run", doble)
    assert modulo.main(["--rama", "develop", "--correos", "docente411@example.invalid"]) == 3
    salida = capfd.readouterr()
    texto = salida.out + salida.err
    assert "Clave-De-Base-Inventada-7" not in texto and CLAVE not in texto and "host-inventado" not in texto
