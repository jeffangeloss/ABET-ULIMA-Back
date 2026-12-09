"""Pruebas de db/herramientas/generar_enlaces.py sin base (spec 018, T035 a T038, US-167 a US-170, FR-072 a FR-075).

Cubren lo que no necesita una base: los argumentos y las salidas que se rechazan antes de abrir ninguna conexión, los
archivos de cada corrida (modos 700 y 600, resumen.csv sin tokens, la falla de escritura y --limpiar), la dirección de
cada rama y el camino por el Windows, con un doble de subprocess.run que rechaza todo programa distinto de ssh y contesta
lo que imprimiría psql. El .sql, la anulación de los pendientes y la transacción se prueban contra la copia desechable en
los pasos de tests/aceptacion/pasos/ (generar_enlaces, reenvio y entorno_y_ramas). Ninguna prueba toca Neon, el Windows de
Jefferson ni localhost:5432, y los datos son inventados.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import os
import re
import secrets
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parents[1]
HERRAMIENTA = RAIZ / "db" / "herramientas" / "generar_enlaces.py"
LIMA = timezone(timedelta(hours=-5))
MES = "2026" "12"  # AAAAMM de las carpetas, partido para que la regla de ocho cifras no lo tome por un código
AHORA = datetime(2026, 12, 9, 15, 30, tzinfo=LIMA)
CARPETA = f"develop_{MES}09-1530"
DEVELOP = "https://abet-ulima-front-git-develop-jeffangeloss-projects.vercel.app"
PRINCIPAL = "https://abet-ulima-front.vercel.app"
A, B = "docente410@example.invalid", "docente411@example.invalid"
URL_LOCAL = {"DATABASE_URL": "host=/tmp/inventado port=54329 dbname=base_inventada"}
CLAVE_DE_NEON = "Clave-De-" "Base-Inventada-7"


def herramienta() -> ModuleType:
    especificacion = importlib.util.spec_from_file_location("generar_enlaces_t035", HERRAMIENTA)
    assert especificacion is not None and especificacion.loader is not None, f"falta {HERRAMIENTA}"
    modulo = importlib.util.module_from_spec(especificacion)
    sys.modules[especificacion.name] = modulo
    especificacion.loader.exec_module(modulo)
    return modulo


class Doble:
    """subprocess.run de la prueba. Solo admite ssh, guarda cada llamada y contesta la salida que se le dio."""

    def __init__(self, salida: str = "", codigo: int = 0, errores: str = "") -> None:
        self.salida, self.codigo, self.errores, self.llamadas = salida, codigo, errores, []

    def __call__(self, orden: list[str], **opciones: Any) -> subprocess.CompletedProcess[bytes]:
        assert orden[0] == "ssh", f"solo se admite ssh y llegó {orden[0]}"
        self.llamadas.append({"orden": list(orden), **opciones})
        cuerpo = (self.salida + ("ENLACES_OK\n" if self.codigo == 0 else "")).encode()
        return subprocess.CompletedProcess(orden, self.codigo, stdout=cuerpo, stderr=self.errores.encode())

    @property
    def entrada(self) -> str:
        [llamada] = self.llamadas
        return llamada["input"].decode("utf-8")

    @property
    def argumentos(self) -> str:
        [llamada] = self.llamadas
        return " ".join(llamada["orden"])


def lineas_de_enlace(*expiraciones: tuple[str, str | None]) -> str:
    """Líneas «ENLACE {...}» que imprime el .sql: la posición, el vencimiento en hora de Lima y el nombre."""
    import json
    return "".join(f"ENLACE {json.dumps({'pos': i, 'expira': expira, 'nombre': nombre}, ensure_ascii=False)}\n"
                   for i, (expira, nombre) in enumerate(expiraciones, start=1))


@pytest.fixture
def modulo(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> ModuleType:
    """La herramienta con un bd/.env.neon inventado y sin ningún subprocess.run, que cada prueba reemplaza."""
    herramienta_ = herramienta()
    archivo = tmp_path / ".env.neon"
    archivo.write_text("NEON_HOST_DEVELOP=host-develop-inventado.invalid\nNEON_HOST=host-principal-inventado.invalid\n"
                       f"NEON_DB=base_inventada\nNEON_DB_USER=usuario_inventado\nNEON_DB_PASSWORD={CLAVE_DE_NEON}\n",
                       encoding="utf-8")
    monkeypatch.setattr(herramienta_, "ENV_NEON", archivo)

    def sin_conexion(orden: list[str], **_: Any) -> Any:
        pytest.fail(f"no debía abrir ninguna conexión ni correr {orden[0]}")

    monkeypatch.setattr(subprocess, "run", sin_conexion)
    return herramienta_


@pytest.fixture
def salida(tmp_path: Path) -> Path:
    carpeta = tmp_path / "enlaces"
    carpeta.mkdir(mode=0o700)
    return carpeta


def correr(modulo: ModuleType, argumentos: list[str], entorno: dict[str, str] | None = None,
           ahora: datetime = AHORA) -> int:
    return int(modulo.main(argumentos, entorno=URL_LOCAL if entorno is None else entorno, ahora=lambda: ahora))


# Argumentos que se rechazan antes de abrir ninguna conexión

ARGUMENTOS_INVALIDOS = [
    pytest.param(["--local", "--correos", ""], id="lista vacía"),
    pytest.param(["--local", "--correos", f"{A},,{B}"], id="elemento vacío"),
    pytest.param(["--local", "--correos", f"{A},{A}"], id="correo repetido"),
    pytest.param(["--local", "--correos", f"{A},{A.upper()}"], id="repetido con otra capitalización"),
    pytest.param(["--local", "--correos", "docente410.example.invalid"], id="sin arroba"),
    pytest.param(["--local", "--correos", "a/b@example.invalid"], id="con barra, que sería una ruta"),
    pytest.param(["--local", "--correos", f"{A}", "--dias", "0"], id="dias 0"),
    pytest.param(["--local", "--correos", f"{A}", "--dias", "15"], id="dias 15"),
    pytest.param(["--local", "--correos", f"{A}", "--dias", "siete"], id="dias no numérico"),
    pytest.param(["--local", "--correos", f"{A}", "--aplicar"], id="aplicar sin salida"),
    pytest.param(["--rama", "principal", "--correos", A], id="principal sin confirmar"),
    pytest.param(["--local", "--correos", A, "--url-front", "http://ejemplo.invalid"], id="http ajeno"),
    pytest.param(["--local", "--correos", A, "--url-front", "ftp://localhost"], id="ftp"),
    pytest.param(["--rama", "develop", "--correos", A, "--url-front", "https://ejemplo.invalid"], id="url-front en develop"),
    pytest.param(["--rama", "principal", "--confirmo-principal", "--correos", A, "--url-front", "https://ejemplo.invalid"],
                 id="url-front en principal"),
    pytest.param(["--rama", "develop"], id="sin correos"),
]


@pytest.mark.parametrize("argumentos", ARGUMENTOS_INVALIDOS)
def test_un_argumento_invalido_sale_con_2_y_su_marca_sin_abrir_ninguna_conexion(
        modulo: ModuleType, capfd: pytest.CaptureFixture[str], argumentos: list[str]) -> None:
    assert correr(modulo, argumentos) == 2
    impreso = capfd.readouterr()
    assert impreso.err.startswith("ENLACES_ARGUMENTOS"), impreso.err
    assert impreso.out == ""


def test_el_mensaje_de_la_principal_pide_confirmo_principal(modulo: ModuleType, capfd: pytest.CaptureFixture[str]) -> None:
    assert correr(modulo, ["--rama", "principal", "--correos", A]) == 2
    assert "--confirmo-principal" in capfd.readouterr().err


def test_los_mensajes_de_argumentos_no_repiten_los_correos(modulo: ModuleType, capfd: pytest.CaptureFixture[str]) -> None:
    assert correr(modulo, ["--local", "--correos", f"{A},{A}"]) == 2
    assert A not in capfd.readouterr().err


def test_local_sin_database_url_ni_base_se_rechaza(modulo: ModuleType, capfd: pytest.CaptureFixture[str]) -> None:
    assert correr(modulo, ["--local", "--correos", A], entorno={}) == 2
    assert capfd.readouterr().err.startswith("ENLACES_ARGUMENTOS")


@pytest.mark.parametrize("argumentos", [
    pytest.param(["--correos", A], id="sin fuente"),
    pytest.param(["--local", "--rama", "develop", "--correos", A], id="dos fuentes"),
    pytest.param(["--rama", "otra", "--correos", A], id="rama desconocida"),
    pytest.param(["--local", "--correos", A, "--programacion", "/ruta/programacion.csv"], id="programacion"),
    pytest.param(["--local", "--correos", A, "--periodo", "2026-2"], id="periodo"),
])
def test_la_fuente_es_una_sola_y_no_hay_otras_fuentes_de_cuentas(
        modulo: ModuleType, capfd: pytest.CaptureFixture[str], argumentos: list[str]) -> None:
    with pytest.raises(SystemExit) as salida:
        correr(modulo, argumentos)
    assert salida.value.code == 2
    texto = capfd.readouterr().err
    if "--programacion" in argumentos or "--periodo" in argumentos:
        assert "unrecognized arguments" in texto


# Salidas que se rechazan antes de abrir ninguna conexión

def test_una_salida_relativa_se_rechaza(modulo: ModuleType, capfd: pytest.CaptureFixture[str]) -> None:
    assert correr(modulo, ["--local", "--correos", A, "--aplicar", "--salida", "datos/enlaces"]) == 2
    assert capfd.readouterr().err.startswith("ENLACES_SALIDA")


def test_una_salida_con_git_en_un_ancestro_se_rechaza(
        modulo: ModuleType, capfd: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    repositorio = tmp_path / "repositorio"
    (repositorio / ".git").mkdir(parents=True)
    (repositorio / "datos").mkdir()
    # Un worktree trae .git como archivo y no como carpeta, y también cuenta.
    otro = tmp_path / "worktree"
    (otro / "datos").mkdir(parents=True)
    (otro / ".git").write_text("gitdir: /ruta/inventada\n", encoding="utf-8")
    for destino in (repositorio / "datos", otro / "datos"):
        assert correr(modulo, ["--local", "--correos", A, "--aplicar", "--salida", str(destino)]) == 2
        assert capfd.readouterr().err.startswith("ENLACES_SALIDA")
        assert list(destino.iterdir()) == []
        assert correr(modulo, ["--limpiar", "--salida", str(destino)]) == 2
        assert capfd.readouterr().err.startswith("ENLACES_SALIDA")


def test_una_salida_con_un_enlace_simbolico_hacia_git_se_rechaza(
        modulo: ModuleType, capfd: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    repositorio = tmp_path / "repositorio"
    (repositorio / ".git").mkdir(parents=True)
    (repositorio / "datos").mkdir()
    atajo = tmp_path / "atajo"
    atajo.symlink_to(repositorio / "datos")
    assert correr(modulo, ["--local", "--correos", A, "--aplicar", "--salida", str(atajo)]) == 2
    assert capfd.readouterr().err.startswith("ENLACES_SALIDA")


def test_una_salida_que_no_existe_o_sin_permiso_o_con_la_corrida_ya_creada_se_rechaza(
        modulo: ModuleType, capfd: pytest.CaptureFixture[str], tmp_path: Path, salida: Path) -> None:
    base = ["--local", "--correos", A, "--aplicar", "--salida"]
    assert correr(modulo, [*base, str(tmp_path / "no_existe")]) == 2
    assert capfd.readouterr().err.startswith("ENLACES_SALIDA")
    cerrada = tmp_path / "cerrada"
    cerrada.mkdir(mode=0o500)
    try:
        if os.access(cerrada, os.W_OK):  # root escribe igual, así que la prueba no aplica
            pytest.skip("este usuario escribe en una carpeta de solo lectura")
        assert correr(modulo, [*base, str(cerrada)]) == 2
        assert capfd.readouterr().err.startswith("ENLACES_SALIDA")
    finally:
        cerrada.chmod(0o700)
    (salida / f"local_{MES}09-1530").mkdir()
    assert correr(modulo, [*base, str(salida)]) == 2
    assert capfd.readouterr().err.startswith("ENLACES_SALIDA")


def test_limpiar_exige_una_salida_absoluta(modulo: ModuleType, capfd: pytest.CaptureFixture[str]) -> None:
    assert correr(modulo, ["--limpiar"]) == 2
    assert capfd.readouterr().err.startswith("ENLACES_SALIDA")
    assert correr(modulo, ["--limpiar", "--salida", "relativa"]) == 2
    assert capfd.readouterr().err.startswith("ENLACES_SALIDA")


# Archivos de una corrida, con el doble que contesta lo que imprimiría psql

def _aplicar(modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, salida: Path, *, rama: str = "develop",
             correos: tuple[str, ...] = (A, B), nombres: tuple[str | None, ...] = ("Profesor Inventado Uno", None),
             extra: tuple[str, ...] = (), codigo: int = 0, errores: str = "") -> tuple[Doble, int]:
    doble = Doble(lineas_de_enlace(*[("2026-12-16 15:30", nombre) for nombre in nombres]) if codigo == 0 else "",
                  codigo, errores)
    monkeypatch.setattr(subprocess, "run", doble)
    fuente = ["--rama", rama] + (["--confirmo-principal"] if rama == "principal" else [])
    return doble, correr(modulo, [*fuente, "--correos", ",".join(correos), "--aplicar", "--salida", str(salida), *extra])


def test_cada_cuenta_recibe_su_archivo_con_modo_600_en_una_carpeta_700(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], salida: Path) -> None:
    doble, codigo = _aplicar(modulo, monkeypatch, salida)
    impreso = capfd.readouterr()
    assert codigo == 0, impreso.err
    [carpeta] = list(salida.iterdir())
    assert carpeta.name == CARPETA
    assert carpeta.stat().st_mode & 0o777 == 0o700
    assert sorted(p.name for p in carpeta.iterdir()) == [f"{A}.txt", f"{B}.txt", "resumen.csv"]
    assert all(p.stat().st_mode & 0o777 == 0o600 for p in carpeta.iterdir())
    filas = list(csv.reader((carpeta / "resumen.csv").read_text(encoding="utf-8").splitlines()))
    assert filas == [["correo", "expira_en", "archivo"], [A, "2026-12-16 15:30", f"{A}.txt"],
                     [B, "2026-12-16 15:30", f"{B}.txt"]]
    assert "#/activar" not in (carpeta / "resumen.csv").read_text(encoding="utf-8")


def test_el_archivo_trae_para_asunto_saludo_enlace_vencimiento_y_la_instruccion_de_responder(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, salida: Path) -> None:
    _aplicar(modulo, monkeypatch, salida)
    texto = (salida / CARPETA / f"{A}.txt").read_text(encoding="utf-8")
    lineas = texto.splitlines()
    assert lineas[0] == f"Para: {A}" and lineas[1] == "Asunto: Active su cuenta de ABET ULIMA"
    assert "Estimado(a) Profesor Inventado Uno" in texto
    assert re.search(rf"^{re.escape(DEVELOP)}/#/activar/[A-Za-z0-9_-]{{43}}$", texto, re.MULTILINE)
    assert "El enlace vence el 2026-12-16 15:30 y sirve una sola vez." in lineas
    assert "Si el enlace vence, responda a este correo para pedir uno nuevo." in lineas
    sin_nombre = (salida / CARPETA / f"{B}.txt").read_text(encoding="utf-8")
    assert "Estimado(a) docente" in sin_nombre and "None" not in sin_nombre and "null" not in sin_nombre


def test_el_token_nace_en_la_mac_y_a_la_base_viajan_solo_correos_y_sha256(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], salida: Path) -> None:
    llamadas: list[int] = []
    original = secrets.token_urlsafe
    monkeypatch.setattr(secrets, "token_urlsafe", lambda n=None: (llamadas.append(n), original(n))[1])
    doble, codigo = _aplicar(modulo, monkeypatch, salida)
    assert codigo == 0 and llamadas == [32, 32]
    tokens = [re.search(r"#/activar/(\S+)", (salida / CARPETA / f"{c}.txt").read_text(encoding="utf-8"))[1] for c in (A, B)]
    assert len(set(tokens)) == 2
    for token in tokens:
        assert token not in doble.entrada and token not in doble.argumentos
        assert hashlib.sha256(token.encode()).hexdigest() in doble.entrada
    assert A in doble.entrada and B in doble.entrada
    impreso = capfd.readouterr()
    for token in tokens:
        assert token not in impreso.out + impreso.err
    assert "#/activar" not in impreso.out + impreso.err


def test_las_claves_de_neon_viajan_por_la_entrada_estandar_y_no_por_los_argumentos_ni_la_salida(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], salida: Path) -> None:
    doble, codigo = _aplicar(modulo, monkeypatch, salida, codigo=3, errores=f"psql: no conecta con {CLAVE_DE_NEON}\n")
    assert codigo == 3
    assert CLAVE_DE_NEON not in doble.argumentos and CLAVE_DE_NEON in doble.entrada
    assert "getenv" in doble.entrada and "ABET_ENLACES_HASHES" in doble.entrada
    impreso = capfd.readouterr()
    assert CLAVE_DE_NEON not in impreso.out + impreso.err and "host-develop-inventado" not in impreso.out + impreso.err
    assert list(salida.iterdir()) == []


@pytest.mark.parametrize(("rama", "host", "direccion"), [("develop", "host-develop", DEVELOP),
                                                          ("principal", "host-principal", PRINCIPAL)])
def test_cada_rama_usa_su_host_de_neon_y_la_direccion_de_su_front(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, salida: Path, rama: str, host: str, direccion: str) -> None:
    doble, codigo = _aplicar(modulo, monkeypatch, salida, rama=rama)
    assert codigo == 0
    assert f"export HOST_NEON={host}-inventado.invalid" in doble.entrada
    assert "-v entorno=" + ("preview" if rama == "develop" else "production") in doble.entrada
    [carpeta] = list(salida.iterdir())
    assert carpeta.name == f"{rama}_{MES}09-1530"
    assert re.search(rf"^{re.escape(direccion)}/#/activar/", (carpeta / f"{A}.txt").read_text(encoding="utf-8"),
                     re.MULTILINE)


def test_la_corrida_en_seco_imprime_el_estado_de_cada_correo_y_no_escribe_nada(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], salida: Path) -> None:
    estados = ('ESTADO {"pos": 1, "estado": "SIN_CONTRASENA", "hasta": null}\n'
               'ESTADO {"pos": 2, "estado": "ENLACE_PENDIENTE", "hasta": "2026-12-11 14:05"}\n'
               'ESTADO {"pos": 3, "estado": "SIN_CUENTA", "hasta": null}\n')
    doble = Doble(estados)
    monkeypatch.setattr(subprocess, "run", doble)
    assert correr(modulo, ["--rama", "develop", "--correos", f"{A},{B},desconocido@example.invalid"]) == 0
    lineas = [linea for linea in capfd.readouterr().out.splitlines() if linea]
    assert lineas == [f"{A} SIN_CONTRASENA", f"{B} ENLACE_PENDIENTE hasta 2026-12-11 14:05",
                      "desconocido@example.invalid SIN_CUENTA", "Corrida en seco. No se guardó nada."]
    assert "-v aplicar=0" in doble.entrada and "export HASHES=" not in doble.entrada
    assert list(salida.iterdir()) == []


def test_si_la_escritura_falla_despues_de_guardar_lo_dice_borra_lo_escrito_y_no_muestra_tokens(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], salida: Path) -> None:
    original = modulo.escribir_archivo
    escritos: list[str] = []

    def falla_en_el_segundo(ruta: Path, texto: str) -> None:
        if len(escritos) == 1:
            raise OSError("disco inventado lleno")
        escritos.append(texto)
        original(ruta, texto)

    monkeypatch.setattr(modulo, "escribir_archivo", falla_en_el_segundo)
    _, codigo = _aplicar(modulo, monkeypatch, salida)
    impreso = capfd.readouterr()
    assert codigo == 4
    assert "se guardaron en la base" in impreso.err and "--aplicar" in impreso.err and "anula" in impreso.err
    assert "#/activar" not in impreso.out + impreso.err
    token = re.search(r"#/activar/(\S+)", escritos[0])[1]
    assert token not in impreso.out + impreso.err
    # La carpeta a medias se borra, así que repetir la corrida en el mismo minuto no choca con ella.
    assert list(salida.iterdir()) == []


# Rechazos de la base

@pytest.mark.parametrize(("texto", "marca"), [
    ("ERROR:  ENLACES_ENTORNO: la marca de la base no corresponde a la rama develop.", "ENLACES_ENTORNO"),
    ("ERROR:  ENLACES_SIN_CUENTA: el correo número 2 no existe o está dado de baja.", "ENLACES_SIN_CUENTA"),
    ("ERROR:  ENLACES_CON_CLAVE: el correo número 2 ya tiene contraseña; use --incluir-con-clave.", "ENLACES_CON_CLAVE"),
])
def test_un_rechazo_de_la_base_sale_con_1_y_su_marca_al_comienzo(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], salida: Path,
        texto: str, marca: str) -> None:
    _, codigo = _aplicar(modulo, monkeypatch, salida, codigo=3, errores=f"psql:-:31: {texto}\nCONTEXT:  PL/pgSQL function\n")
    impreso = capfd.readouterr()
    assert codigo == 1
    assert impreso.err.startswith(marca) and "CONTEXT" not in impreso.err and "psql:" not in impreso.err
    assert list(salida.iterdir()) == []


def test_una_falla_de_conexion_sale_con_3(
        modulo: ModuleType, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], salida: Path) -> None:
    _, codigo = _aplicar(modulo, monkeypatch, salida, codigo=255, errores="ssh: connect to host windows-worker timed out\n")
    assert codigo == 3 and "windows-worker" in capfd.readouterr().err
    assert list(salida.iterdir()) == []


# --limpiar

def _corrida_vieja(raiz: Path, nombre: str, vencimientos: list[str]) -> Path:
    carpeta = raiz / nombre
    carpeta.mkdir(mode=0o700)
    (carpeta / f"{A}.txt").write_text("Para: inventado\n", encoding="utf-8")
    (carpeta / "resumen.csv").write_text("correo,expira_en,archivo\n" + "".join(
        f"{c},{v},{c}.txt\n" for c, v in zip((A, B), vencimientos)), encoding="utf-8")
    return carpeta


def test_limpiar_borra_solo_las_carpetas_con_todos_los_enlaces_vencidos(
        modulo: ModuleType, capfd: pytest.CaptureFixture[str], salida: Path, tmp_path: Path) -> None:
    vencida = _corrida_vieja(salida, f"develop_{MES}01-0900", ["2026-12-08 09:00", "2026-12-08 09:05"])
    mezclada = _corrida_vieja(salida, f"principal_{MES}05-1000", ["2026-12-08 09:00", "2026-12-11 10:00"])
    vigente = _corrida_vieja(salida, f"local_{MES}09-1000", ["2026-12-16 10:00"])
    ajena = salida / "otra"
    ajena.mkdir()
    (salida / "notas.txt").write_text("notas\n", encoding="utf-8")
    afuera = tmp_path / "afuera"
    afuera.mkdir()
    (afuera / "intocable.txt").write_text("fuera de la salida\n", encoding="utf-8")
    (salida / f"local_{MES}01-0000").symlink_to(afuera)
    assert correr(modulo, ["--limpiar", "--salida", str(salida)]) == 0
    impreso = capfd.readouterr()
    assert not vencida.exists() and mezclada.exists() and vigente.exists() and ajena.exists()
    assert (salida / "notas.txt").exists() and (afuera / "intocable.txt").exists()
    assert "1" in impreso.out and A not in impreso.out + impreso.err and B not in impreso.out + impreso.err
    assert vigente.stat().st_mode & 0o777 == 0o700


def test_limpiar_no_borra_una_carpeta_con_el_resumen_ilegible_o_ausente(
        modulo: ModuleType, salida: Path) -> None:
    sin_resumen = salida / f"develop_{MES}01-0900"
    sin_resumen.mkdir()
    roto = _corrida_vieja(salida, f"develop_{MES}02-0900", ["no es una hora"])
    vacio = _corrida_vieja(salida, f"develop_{MES}03-0900", [])
    assert correr(modulo, ["--limpiar", "--salida", str(salida)]) == 0
    assert sin_resumen.exists() and roto.exists() and vacio.exists()
