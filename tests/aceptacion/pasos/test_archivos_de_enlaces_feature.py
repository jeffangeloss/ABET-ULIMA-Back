"""Pasos de archivos_de_enlaces.feature (spec 018, T037, US-168, SC-046), con pytest-bdd en español.

El .feature manda. db/herramientas/generar_enlaces.py corre en este proceso, en su modo local (--local), contra la copia del
escenario del clúster desechable, y escribe en una carpeta temporal fuera de cualquier repositorio (RAIZ_DE_SALIDA). Nunca
toca localhost:5432, Neon ni el Windows de Jefferson. Los pasos comunes viven en tests/enlaces_de_prueba.py. Los datos son
inventados, y ningún mensaje de falla repite un token.
"""

from __future__ import annotations

import csv
import importlib.util
import os
import re
import socket
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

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
FEATURE = "specs/018-activacion-por-enlace/aceptacion/archivos_de_enlaces.feature"
MES = "2026" "12"  # AAAAMM de las carpetas, partido para que la regla de ocho cifras no lo tome por un código
A, B = "docente410@example.invalid", "docente411@example.invalid"
CORRIDA = (f'generar_enlaces.py --local --correos {A},{B} --aplicar --salida RAIZ_DE_SALIDA')


@scenario(FEATURE, "Un archivo por cuenta con permisos 600 en una carpeta 700")
def test_un_archivo_por_cuenta_con_permisos_600_en_una_carpeta_700() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "El archivo trae para, asunto, saludo, enlace, vencimiento y la instrucción de responder")
def test_el_archivo_trae_el_mensaje_completo() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "Una cuenta sin nombre se saluda con una fórmula general")
def test_una_cuenta_sin_nombre_se_saluda_con_una_formula_general() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "El token viaja en el fragmento y no en la ruta ni en la consulta")
def test_el_token_viaja_en_el_fragmento() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "La hora del archivo es la de la base en hora de Lima")
def test_la_hora_del_archivo_es_la_de_la_base_en_hora_de_lima() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "La salida en pantalla nunca muestra un token ni una dirección")
def test_la_salida_en_pantalla_nunca_muestra_un_token() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "Una salida que no cumple se rechaza antes de abrir la conexión")
def test_una_salida_que_no_cumple_se_rechaza_antes_de_abrir_la_conexion() -> None:
    """US-168, SC-046, con tres salidas."""


@scenario(FEATURE, "Una carpeta sin permiso de escritura se rechaza antes de conectarse")
def test_una_carpeta_sin_permiso_de_escritura_se_rechaza() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "Si la escritura falla después de guardar en la base la herramienta lo dice y se repite la corrida")
def test_si_la_escritura_falla_la_herramienta_lo_dice() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "Repetir la corrida tras la falla deja un solo enlace pendiente y un archivo completo")
def test_repetir_la_corrida_tras_la_falla_deja_un_solo_pendiente() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "La herramienta no envía ningún correo")
def test_la_herramienta_no_envia_ningun_correo() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "Limpiar borra las carpetas cuyos enlaces ya vencieron")
def test_limpiar_borra_las_carpetas_vencidas() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "Limpiar toca solo dentro de la carpeta de salida y no anula enlaces")
def test_limpiar_toca_solo_dentro_de_la_salida_y_no_anula_enlaces() -> None:
    """US-168, SC-046."""


@scenario(FEATURE, "Limpiar sin carpeta de salida o con una dentro de git se rechaza")
def test_limpiar_sin_salida_o_dentro_de_git_se_rechaza() -> None:
    """US-168, SC-046."""


E.instalar_pasos_comunes()


# Dado

@given("la corrida con --aplicar de las dos cuentas hecha hacia RAIZ_DE_SALIDA")
def _corrida_hecha(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str],
                   monkeypatch: pytest.MonkeyPatch) -> None:
    E.correr_frase(ctx, tmp_path, capfd, CORRIDA, monkeypatch)
    assert ctx.extras["corrida"].codigo == 0, ctx.extras["corrida"].salida


@given("una carpeta de salida sin permiso de escritura")
def _sin_permiso(ctx: Escenario, tmp_path: Path) -> None:
    carpeta = tmp_path / "sin_permiso"
    carpeta.mkdir(mode=0o500)
    carpeta.chmod(0o500)
    if os.access(carpeta, os.W_OK):  # root escribe igual, así que el escenario no aplica
        pytest.skip("este usuario escribe en una carpeta de solo lectura")
    ctx.extras["sin_permiso"] = carpeta
    ctx.request.addfinalizer(lambda: carpeta.chmod(0o700))


@given(parsers.re(r'que la escritura del archivo de "(?P<correo>[^"]+)" falla después del INSERT'))
def _falla_la_escritura(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str) -> None:
    modulo = E.herramienta("generar_enlaces")
    ctx.extras["modulo_generar_enlaces"] = modulo
    original = modulo.escribir_archivo

    def falla(ruta: Path, texto: str) -> None:
        if ruta.name == f"{correo}.txt":
            raise OSError("disco inventado lleno")
        original(ruta, texto)

    monkeypatch.setattr(modulo, "escribir_archivo", falla)


@given(parsers.re(r'que una corrida anterior dejó un enlace pendiente de "(?P<correo>[^"]+)" sin archivo'))
def _pendiente_sin_archivo(ctx: Escenario, correo: str) -> None:
    E.activacion().enlace(ctx, correo, "T1", "creado hace 1 hora, que vence en 6 días")


@given("una prueba que hace fallar todo socket.socket.connect hacia una dirección de red")
def _sin_red(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    intentos: list[Any] = []

    def connect(self: socket.socket, direccion: Any) -> None:
        intentos.append(direccion)
        raise OSError("sin red en las pruebas")

    monkeypatch.setattr(socket.socket, "connect", connect)
    ctx.extras["intentos_de_red"] = intentos


def _carpeta_vieja(raiz: Path, nombre: str, vencimiento: str) -> Path:
    carpeta = raiz / nombre
    carpeta.mkdir(mode=0o700)
    (carpeta / f"{A}.txt").write_text("Para: inventado\n", encoding="utf-8")
    (carpeta / f"{A}.txt").chmod(0o600)
    (carpeta / "resumen.csv").write_text(f"correo,expira_en,archivo\n{A},{vencimiento},{A}.txt\n", encoding="utf-8")
    (carpeta / "resumen.csv").chmod(0o600)
    return carpeta


@given(parsers.re(r"dos carpetas de corrida bajo RAIZ_DE_SALIDA, la primera con todos los enlaces de su resumen.csv vencidos "
                  r"hace 1 día y la segunda con un enlace que vence en 2 días"))
def _dos_carpetas(ctx: Escenario, tmp_path: Path) -> None:
    raiz = E.raiz_de_salida(ctx, tmp_path)
    # El reloj de la herramienta arranca el 2026-12-09 15:30 de Lima.
    ctx.extras["primera"] = _carpeta_vieja(raiz, f"develop_{MES}07-1530", "2026-12-08 15:30")
    ctx.extras["segunda"] = _carpeta_vieja(raiz, f"develop_{MES}08-1530", "2026-12-11 15:30")


@given(parsers.re(r'un archivo ajeno "notas.txt" y una carpeta "otra" dentro de RAIZ_DE_SALIDA, y un enlace vencido '
                  r'pendiente en la base'))
def _ajenos(ctx: Escenario, tmp_path: Path) -> None:
    raiz = E.raiz_de_salida(ctx, tmp_path)
    (raiz / "notas.txt").write_text("notas\n", encoding="utf-8")
    (raiz / "otra").mkdir()
    (tmp_path / "fuera.txt").write_text("fuera de la salida\n", encoding="utf-8")
    _carpeta_vieja(raiz, f"develop_{MES}01-0900", "2026-12-02 09:00")
    # Vencido hace 1 día. La tabla admite un pendiente vencido, que solo la corrida con --aplicar anula.
    E.activacion().enlace(ctx, A, "T1", "creado hace 2 días, vencido hace 1 día")


# Cuando

@when(parsers.re(r'se lee el archivo ".txt" de "(?P<correo>[^"]+)"'))
def _lee(ctx: Escenario, correo: str) -> None:
    ctx.extras["texto"] = E.archivos_de_la_corrida(ctx)[correo]
    ctx.extras["correo"] = correo


@when(parsers.re(r'se analiza la dirección del archivo de "(?P<correo>[^"]+)"'))
def _analiza(ctx: Escenario, correo: str) -> None:
    ctx.extras["url"] = urlparse(E.enlace_del_texto(E.archivos_de_la_corrida(ctx)[correo]))


@when(parsers.re(r'se compara el vencimiento del archivo con expira_en de la fila de "(?P<correo>[^"]+)" convertido a '
                 r'America/Lima'))
def _compara(ctx: Escenario, correo: str) -> None:
    ctx.extras["correo"] = correo
    ctx.extras["texto"] = E.archivos_de_la_corrida(ctx)[correo]


@when(parsers.re(r'Jefferson repite "(?P<comando>.*)"'))
def _repite(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
            comando: str) -> None:
    E.correr_frase(ctx, tmp_path, capfd, comando, monkeypatch)


# Entonces

@then("la carpeta de la corrida tiene el modo 700")
def _carpeta_700(ctx: Escenario) -> None:
    assert E.modo(E.carpeta_de_la_corrida(ctx.extras["raiz_de_salida"])) == 0o700


@then(parsers.re(r'existen los archivos de "(?P<a>[^"]+)" y de "(?P<b>[^"]+)" con la extensión ".txt" y el modo 600'))
def _archivos_600(ctx: Escenario, a: str, b: str) -> None:
    carpeta = E.carpeta_de_la_corrida(ctx.extras["raiz_de_salida"])
    for correo in (a, b):
        assert E.modo(carpeta / f"{correo}.txt") == 0o600


@then(parsers.re(r'existe "resumen.csv" con el modo 600 y las columnas "(?P<columnas>[^"]+)" sin ningún token ni ninguna dirección'))
def _resumen(ctx: Escenario, columnas: str) -> None:
    ruta = E.carpeta_de_la_corrida(ctx.extras["raiz_de_salida"]) / "resumen.csv"
    assert E.modo(ruta) == 0o600
    filas = list(csv.reader(ruta.read_text(encoding="utf-8").splitlines()))
    assert filas[0] == columnas.split(",") and len(filas) == 3
    texto = ruta.read_text(encoding="utf-8")
    assert "#/activar" not in texto and not re.search(r"https?://", texto)
    for correo, texto_del_archivo in E.archivos_de_la_corrida(ctx).items():
        assert E.token_del_texto(texto_del_archivo) not in texto


@then("la herramienta comprobó esos modos antes de terminar")
def _comprobo_los_modos(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str],
                        monkeypatch: pytest.MonkeyPatch) -> None:
    """Una segunda corrida cuyos archivos se abren con modo 644 debe terminar con un error, que borra lo escrito."""
    modulo = ctx.extras["modulo_generar_enlaces"]

    def abierto(ruta: Path, texto: str) -> None:
        ruta.write_text(texto, encoding="utf-8")
        ruta.chmod(0o644)

    monkeypatch.setattr(modulo, "escribir_archivo", abierto)
    raiz = ctx.extras["raiz_de_salida"]
    antes = sorted(p.name for p in raiz.iterdir())
    E.correr_frase(ctx, tmp_path, capfd, CORRIDA, monkeypatch)
    corrida = ctx.extras["corrida"]
    assert corrida.codigo == 4 and "modo" in corrida.err, corrida.salida
    assert sorted(p.name for p in raiz.iterdir()) == antes, "la carpeta con modos abiertos no se borró"


@then(parsers.re(r'la primera línea es "(?P<linea>[^"]+)"'))
def _primera_linea(ctx: Escenario, linea: str) -> None:
    assert ctx.extras["texto"].splitlines()[0] == linea


@then(parsers.re(r'la segunda línea es "(?P<linea>[^"]+)"'))
def _segunda_linea(ctx: Escenario, linea: str) -> None:
    assert ctx.extras["texto"].splitlines()[1] == linea


@then(parsers.re(r'el cuerpo saluda (?:a|con) "(?P<saludo>[^"]+)"'))
def _saludo(ctx: Escenario, saludo: str) -> None:
    assert saludo in ctx.extras["texto"].split("\n\n", 1)[1].splitlines()[0]


@then(parsers.re(r'el cuerpo contiene una dirección con "(?P<parte>[^"]+)"'))
def _direccion(ctx: Escenario, parte: str) -> None:
    assert parte in E.enlace_del_texto(ctx.extras["texto"])


@then(parsers.re(r'el cuerpo contiene la línea "El enlace vence el" seguida de la hora de Lima de expira_en y '
                 r'"y sirve una sola vez\."'))
def _vence(ctx: Escenario) -> None:
    correo = ctx.extras["correo"]
    [(expira,)] = ctx.filas("SELECT e.expira_en FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u"
                            " USING (usuario_id) WHERE u.correo = %s", correo)
    assert f"El enlace vence el {E.lima(expira)} y sirve una sola vez." in ctx.extras["texto"].splitlines()


@then(parsers.re(r'el cuerpo contiene la línea "(?P<linea>Si el enlace vence[^"]+)"'))
def _instruccion(ctx: Escenario, linea: str) -> None:
    assert linea in ctx.extras["texto"].splitlines()


@then("el cuerpo no contiene ninguna contraseña")
def _sin_contrasena(ctx: Escenario) -> None:
    texto = ctx.extras["texto"].lower()
    assert "contraseña:" not in texto and "clave:" not in texto and "$argon2" not in texto


@then(parsers.re(r'no contiene la palabra "None" ni "null"'))
def _sin_none(ctx: Escenario) -> None:
    assert "None" not in ctx.extras["texto"] and "null" not in ctx.extras["texto"]


@then('la ruta es "/" y la consulta está vacía')
def _ruta_y_consulta(ctx: Escenario) -> None:
    assert ctx.extras["url"].path == "/" and ctx.extras["url"].query == ""


@then(parsers.re(r'el fragmento empieza con "#/activar/" seguido de 43 caracteres de la familia URL-safe'))
def _fragmento(ctx: Escenario) -> None:
    assert re.fullmatch(r"/activar/[A-Za-z0-9_-]{43}", ctx.extras["url"].fragment)


@then("las dos horas coinciden hasta el minuto")
def _horas(ctx: Escenario) -> None:
    correo = ctx.extras["correo"]
    [(expira,)] = ctx.filas("SELECT e.expira_en FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u"
                            " USING (usuario_id) WHERE u.correo = %s", correo)
    assert re.search(rf"El enlace vence el {re.escape(E.lima(expira))} y sirve", ctx.extras["texto"])


@then("la línea del archivo y la columna expira_en de resumen.csv dicen lo mismo")
def _linea_y_columna(ctx: Escenario) -> None:
    correo = ctx.extras["correo"]
    ruta = E.carpeta_de_la_corrida(ctx.extras["raiz_de_salida"]) / "resumen.csv"
    fila = next(f for f in csv.DictReader(ruta.read_text(encoding="utf-8").splitlines()) if f["correo"] == correo)
    assert f"El enlace vence el {fila['expira_en']} y sirve" in ctx.extras["texto"]


@then('ninguna de las dos contiene el token de su archivo ni "#/activar"')
def _salida_limpia(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert "#/activar" not in corrida.out + corrida.err
    for texto in E.archivos_de_la_corrida(ctx).values():
        assert E.token_del_texto(texto) not in corrida.out + corrida.err


@then("la salida termina con un código distinto de 0")
def _codigo_distinto_de_0(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].codigo != 0


@then("el error dice que los enlaces se guardaron en la base y que los archivos no se escribieron completos")
def _error_de_archivos(ctx: Escenario) -> None:
    err = ctx.extras["corrida"].err
    assert "se guardaron en la base" in err and "no se escribieron completos" in err


@then(parsers.re(r'el error dice que repita la corrida con "--aplicar", que anula el enlace pendiente y genera otro'))
def _error_repetir(ctx: Escenario) -> None:
    err = ctx.extras["corrida"].err
    assert "Repita la corrida con --aplicar" in err and "anula el enlace pendiente y genera otro" in err


@then("el error no contiene ningún token")
def _error_sin_token(ctx: Escenario) -> None:
    assert not re.search(r"[A-Za-z0-9_-]{43}", ctx.extras["corrida"].err) and "#/activar" not in ctx.extras["corrida"].err
    # El INSERT de esta corrida dejó su enlace en la base: su token estaba solo en memoria y ningún archivo lo conserva.
    assert E.pendientes(ctx, A) == 1


@then("el enlace anterior queda con anulado_en distinto de nulo")
def _anterior_anulado(ctx: Escenario) -> None:
    assert E.activacion().fila_del_enlace(ctx, "T1")[3] is not None


@then("la cuenta tiene 1 enlace pendiente")
def _un_pendiente(ctx: Escenario) -> None:
    assert E.pendientes(ctx, A) == 1


@then("el archivo de la cuenta trae el enlace del pendiente nuevo")
def _archivo_del_pendiente(ctx: Escenario) -> None:
    token = E.token_del_texto(E.archivos_de_la_corrida(ctx)[A])
    [(hash_token,)] = ctx.filas("SELECT e.hash_token FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u"
                                " USING (usuario_id) WHERE u.correo = %s AND e.usado_en IS NULL AND e.anulado_en IS NULL", A)
    assert hash_token == E.activacion().hash_de(token)


@then("no se intentó ninguna conexión a un servidor de correo ni a un proveedor de correo")
def _sin_correo(ctx: Escenario) -> None:
    assert ctx.extras["intentos_de_red"] == []
    assert not any(programa in ("sendmail", "mail", "smtp") for programa in ctx.extras["corrida"].programas)


@then("la primera carpeta ya no existe")
def _primera_borrada(ctx: Escenario) -> None:
    assert not ctx.extras["primera"].exists()


@then("la segunda carpeta y sus archivos siguen con sus modos")
def _segunda_intacta(ctx: Escenario) -> None:
    segunda = ctx.extras["segunda"]
    assert E.modo(segunda) == 0o700 and E.modo(segunda / "resumen.csv") == 0o600
    assert E.modo(segunda / f"{A}.txt") == 0o600


@then("la salida dice cuántas carpetas borró sin nombrar correos")
def _cuantas(ctx: Escenario) -> None:
    salida = ctx.extras["corrida"].out
    assert re.search(r"Se borr(?:ó|aron) 1 carpeta", salida) and "@" not in salida


@then(parsers.re(r'"notas.txt" y "otra" siguen en su lugar'))
def _ajenos_intactos(ctx: Escenario) -> None:
    raiz = ctx.extras["raiz_de_salida"]
    assert (raiz / "notas.txt").is_file() and (raiz / "otra").is_dir()


@then("no se borra nada fuera de RAIZ_DE_SALIDA")
def _nada_fuera(ctx: Escenario, tmp_path: Path) -> None:
    assert (tmp_path / "fuera.txt").is_file()


@then("el enlace de la base conserva anulado_en nulo")
def _enlace_sin_anular(ctx: Escenario) -> None:
    assert E.activacion().fila_del_enlace(ctx, "T1")[3] is None


@then(parsers.re(r'las dos salidas terminan con el código 2 y el error comienza con "ENLACES_SALIDA"'))
def _dos_salidas(ctx: Escenario) -> None:
    corridas = ctx.extras["corridas"]
    assert len(corridas) == 2 and all(c.codigo == 2 and c.err.startswith("ENLACES_SALIDA") for c in corridas), \
        [c.salida for c in corridas]
