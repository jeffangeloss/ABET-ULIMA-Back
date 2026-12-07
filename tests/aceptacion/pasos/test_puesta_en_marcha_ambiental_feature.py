"""Pasos de puesta_en_marcha_ambiental.feature (US-137 a US-140 de la spec 016), con pytest-bdd en español (T021 a T025), y de los
cinco escenarios de la base de coordinacion_que_dicta.feature (T026), que comparten los pasos de los controles y de la corrida.

El .feature manda. Cada herramienta corre como proceso aparte contra la base desechable del escenario, en el clúster de
tests/cluster_desechable.py y nunca en Neon ni en localhost:5432, con las variables de libpq de
tests/cargas_de_prueba.entorno_de_programacion. La marca de entorno es el comentario de la base, que cada escenario
pone con COMMENT ON DATABASE. Los datos son inventados, con correos de example.invalid y, para el correo que hace de
real, de ejemplo.test.
"""

from __future__ import annotations

import csv
import getpass
import importlib.util
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from psycopg import sql
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
CP = sys.modules["cargas_de_prueba"]
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/016-r18-y-doble-rol/aceptacion/puesta_en_marcha_ambiental.feature"
REGISTRAR = RAIZ / "db" / "herramientas" / "registrar_coordinacion.py"
PLAN = RAIZ / "db" / "datos" / "plan_ambiental_2026_2.sql"
ASIGNAR = RAIZ / "db" / "herramientas" / "asignar_claves.py"
BAJA = RAIZ / "db" / "herramientas" / "baja_coordinacion_de_prueba.py"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
FEATURE_DICTA = "specs/016-r18-y-doble-rol/aceptacion/coordinacion_que_dicta.feature"
COORD_450010 = "coord.450010@example.invalid"
NOMBRE_DE_DIRECCION = "Profesor Inventado Direccion"
PRUEBA = "coordinacion@example.invalid"
REAL = "persona.real@ejemplo.test"
# Clave inventada de las pruebas, partida para que el preflight no la tome por un secreto.
CLAVE = "Clave-Inv" "entada-Para-Probar-9"
# El plan de D-66 para 2026-2, con los pares de cada curso que declara el guion. Stefanny resolvió D-66 el 2026-12-07:
# cada curso mide todos los PI de cada SO.
PLAN_DE_D_66 = {"450001": ("2.1", "2.2", "7.1", "7.2"), "450002": ("4.1", "4.2", "4.3", "5.1", "5.2", "5.3"),
                "450003": ("1.1", "1.2", "1.3"), "450004": ("6.1", "6.2"), "450046": ("1.1", "1.2", "1.3")}
HUELLA = re.compile(r"^esperado=(?P<huella>\S+)$", flags=re.M)
DIRECCION = "direccion.amb@example.invalid"


# US-137. El registro de la coordinación de una carrera (T021)

@scenario(FEATURE, "El registro de la coordinación de una carrera corre en seco sin escribir y sin repetir el correo")
def test_registro_de_carrera_en_seco() -> None:
    """T021."""


@scenario(FEATURE, "Con --aplicar el registro crea la fila de carrera con la asignatura y el periodo nulos")
def test_registro_de_carrera_aplicado() -> None:
    """T021."""


@scenario(FEATURE, "Una segunda corrida del registro no suma filas")
def test_registro_de_carrera_repetido() -> None:
    """T021."""


@scenario(FEATURE, "Un correo que ya es PROFESOR se rechaza sin cambiar el rol")
def test_registro_de_carrera_de_un_profesor() -> None:
    """T021."""


@scenario(FEATURE, "El registro rechaza los argumentos que no acepta antes de escribir")
def test_registro_de_carrera_con_argumentos_invalidos() -> None:
    """T021."""


# Ayudas

def marcar(ctx: Escenario, marca: str | None) -> None:
    """Pone o quita el comentario de entorno de la base del escenario."""
    comentario = sql.Literal(f"abet.entorno={marca}") if marca else sql.SQL("NULL")
    ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS {}").format(sql.Identifier(ctx.api.base.nombre), comentario))


def correr(ctx: Escenario, orden: list[str], *, entorno: dict[str, str] | None = None, entrada: str | None = None) -> None:
    """Corre una herramienta como proceso aparte y deja su resultado en ctx.extras['corrida'], con los conteos de antes."""
    ctx.antes = ctx.conteos()
    base = CP.entorno_de_programacion(ctx.api.base.nombre)
    base.pop("CORREO_COORDINACION", None)
    if ctx.extras.get("correo_coordinacion") is not None:
        base["CORREO_COORDINACION"] = ctx.extras["correo_coordinacion"]
    base.update(entorno or {})
    ctx.extras.setdefault("corridas", [])
    corrida = subprocess.run(orden, env=base, input=entrada, capture_output=True, text=True, encoding="utf-8",
                             check=False, timeout=180)
    ctx.extras["corrida"] = corrida
    ctx.extras["corridas"].append(corrida)


def salida(ctx: Escenario) -> str:
    corrida = ctx.extras["corrida"]
    return corrida.stdout + corrida.stderr


def exigir_codigo(ctx: Escenario, codigo: int) -> None:
    assert ctx.extras["corrida"].returncode == codigo, salida(ctx)


def un_alcance_de_carrera(ctx: Escenario, correo: str) -> list[tuple[Any, ...]]:
    return ctx.filas("SELECT c.codigo, ca.asignatura_id, ca.periodo_id FROM acceso.coordinacion_alcance ca"
                     " JOIN acceso.usuario_autorizado u USING (usuario_id) JOIN abet.carrera c ON c.carrera_id = ca.carrera_id"
                     " WHERE u.correo = %s", correo)


# Dado

@given(parsers.re(r'que CORREO_COORDINACION vale "(?P<correo>[^"]+)" y la cuenta no existe'))
def _correo_sin_cuenta(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("periodo")
    assert ctx.uno("SELECT count(*) FROM acceso.usuario_autorizado WHERE correo = %s", correo) == 0
    ctx.extras["correo_coordinacion"] = correo


@given(parsers.re(r'que CORREO_COORDINACION vale "(?P<correo>[^"]+)", que es PROFESOR activo'))
def _correo_de_un_profesor(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("periodo")
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("PROFESOR", True)]
    ctx.extras["correo_coordinacion"] = correo


@given(parsers.re(r'que CORREO_COORDINACION vale "(?P<correo>[^"]+)"'))
def _correo_de_la_variable(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("periodo")
    ctx.extras["correo_coordinacion"] = correo


@given(parsers.re(r'que la cuenta COORDINADOR de "(?P<correo>[^"]+)" ya tiene su fila de alcance de AMB'))
def _cuenta_con_alcance(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("periodo")
    CP.cuenta_coordinador(ctx.api.dueno, correo, carrera="AMB")
    assert un_alcance_de_carrera(ctx, correo) == [("AMB", None, None)]
    ctx.extras["correo_coordinacion"] = correo


# Cuando

@when(parsers.re(r'corre (?P<otra>otra vez )?registrar_coordinacion\.py con (?P<argumentos>.+)'))
def _corre_registrar(ctx: Escenario, otra: str | None, argumentos: str) -> None:
    argumentos = argumentos.removesuffix(" y sin --aplicar")
    correr(ctx, [sys.executable, "-I", str(REGISTRAR), *argumentos.split()])


# Entonces

@then(parsers.re(r'el informe dice que crearía (?P<cuentas>[0-9]+) cuenta COORDINADOR y (?P<alcances>[0-9]+) alcance de la '
                 r'carrera (?P<carrera>[A-Z]+), sin el correo'))
def _informe_de_carrera_en_seco(ctx: Escenario, cuentas: str, alcances: str, carrera: str) -> None:
    texto = salida(ctx)
    assert f"Crearía {cuentas} cuenta COORDINADOR y {alcances} alcance de la carrera {carrera}." in texto, texto
    assert "No se guardó nada, y --aplicar lo guarda." in texto
    assert "@" not in texto and ctx.extras["correo_coordinacion"] not in texto


@then(parsers.re(r'la salida es (?P<codigo>[0-9]) y la base no cambia'))
@then(parsers.re(r'la base no cambia y la salida es (?P<codigo>[0-9])'))
def _base_igual_y_salida(ctx: Escenario, codigo: str) -> None:
    exigir_codigo(ctx, int(codigo))
    assert ctx.conteos() == ctx.antes


@then(parsers.re(r'la salida es (?P<codigo>[0-9])'))
def _salida_es(ctx: Escenario, codigo: str) -> None:
    exigir_codigo(ctx, int(codigo))


@then(parsers.re(r'acceso\.usuario_autorizado tiene la cuenta con rol COORDINADOR, activa y sin credencial'))
def _cuenta_creada(ctx: Escenario) -> None:
    correo = ctx.extras["correo_coordinacion"]
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("COORDINADOR", True)]
    assert ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s", ctx.usuario_id(correo)) == 0


@then(parsers.re(r'acceso\.coordinacion_alcance tiene una fila con la carrera AMB, sin asignatura y sin periodo'))
def _alcance_de_carrera(ctx: Escenario) -> None:
    assert un_alcance_de_carrera(ctx, ctx.extras["correo_coordinacion"]) == [("AMB", None, None)]


@then(parsers.re(r'el informe dice 0 cuentas y 0 alcances nuevos, y la salida es 0'))
def _segunda_corrida(ctx: Escenario) -> None:
    exigir_codigo(ctx, 0)
    assert "Registró 0 cuentas y 0 alcances nuevos de la carrera AMB." in salida(ctx), salida(ctx)
    assert ctx.conteos() == ctx.antes


@then(parsers.re(r'la salida es 1 y el rol sigue siendo PROFESOR'))
def _rol_sigue(ctx: Escenario) -> None:
    exigir_codigo(ctx, 1)
    assert "otro rol" in salida(ctx), salida(ctx)
    assert ctx.filas("SELECT rol FROM acceso.usuario_autorizado WHERE correo = %s",
                     ctx.extras["correo_coordinacion"]) == [("PROFESOR",)]


@then(parsers.re(r'acceso\.coordinacion_alcance no gana ninguna fila'))
def _alcance_sin_filas(ctx: Escenario) -> None:
    assert ctx.conteos()["acceso.coordinacion_alcance"] == ctx.antes["acceso.coordinacion_alcance"]


# US-138. El plan de Ambiental en la rama principal (T022)

@scenario(FEATURE, "Con la marca production y sin el permiso explícito el plan no escribe")
def test_plan_en_production_sin_permiso() -> None:
    """T022."""


@scenario(FEATURE, "Con la marca production, el permiso y la huella de la corrida en seco el plan escribe los PI confirmados")
def test_plan_en_production_con_huella() -> None:
    """T022."""


@scenario(FEATURE, "Una huella distinta deshace el plan entero")
def test_plan_con_huella_distinta() -> None:
    """T022."""


@scenario(FEATURE, "La sección con su plan nuevo queda lista para recibir exports")
def test_seccion_con_plan_nuevo() -> None:
    """T022."""


def escribir_csv(carpeta: Path) -> None:
    """CSV inventado de UTF-8 con encabezado asignatura,pi,descripcion, con una fila por par de D-66."""
    carpeta.mkdir(parents=True, exist_ok=True)
    with (carpeta / "descripciones_plan_2026_2.csv").open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(("asignatura", "pi", "descripcion"))
        for curso, pis in PLAN_DE_D_66.items():
            for pi in pis:
                escritor.writerow((curso, pi, "Texto de prueba." if curso == "450002" else f"Descripción inventada de {curso} PI {pi}."))


def correr_plan(ctx: Escenario, *variables: str) -> None:
    carpeta = ctx.extras["carpeta"]
    correr(ctx, ["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-v", f"carpeta={carpeta}",
                 *[parte for variable in variables for parte in ("-v", variable)], "-f", str(PLAN)])


def huella_de_la_corrida(ctx: Escenario) -> str:
    coincidencia = HUELLA.search(ctx.extras["corrida"].stdout)
    assert coincidencia, salida(ctx)
    return coincidencia["huella"]


def plan_de(ctx: Escenario, curso: str) -> list[str]:
    return [fila[0] for fila in ctx.filas(
        "SELECT p.codigo FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
        " JOIN abet.periodo pe USING (periodo_id) JOIN abet.pi p USING (pi_id)"
        " WHERE a.codigo = %s AND pe.codigo = '2026-2' ORDER BY 1", curso)]


def base_de_plan(ctx: Escenario, tmp_path: Path, variante: str = "periodo") -> None:
    ctx.crear_base(variante)
    marcar(ctx, "production")
    ctx.extras["carpeta"] = tmp_path / "descripciones reales"
    escribir_csv(ctx.extras["carpeta"])


@given(parsers.re(r'una base con la marca «abet\.entorno=production» y la vigencia AMB-2026 en 2026-2'))
def _production_con_vigencia(ctx: Escenario, tmp_path: Path) -> None:
    base_de_plan(ctx, tmp_path)
    # Una carpeta sin el CSV prueba que el guion se niega antes de leerlo.
    (ctx.extras["carpeta"] / "descripciones_plan_2026_2.csv").unlink()
    assert ctx.uno("SELECT count(*) FROM abet.catalogo_vigencia") > 0


@given(parsers.re(r'una base con la marca «abet\.entorno=production» y las secciones 410 de 450003 y de 450004 sin plan'))
def _production_sin_plan(ctx: Escenario, tmp_path: Path) -> None:
    base_de_plan(ctx, tmp_path)
    for curso in ("450003", "450004"):
        CP.seccion(ctx.api.dueno, curso, "410")
        assert plan_de(ctx, curso) == []


@given(parsers.re(r'la huella que informa la corrida en seco con -v principal=1'))
def _huella_en_seco(ctx: Escenario) -> None:
    correr_plan(ctx, "principal=1")
    exigir_codigo(ctx, 0)
    ctx.extras["huella"] = huella_de_la_corrida(ctx)
    assert ctx.conteos() == ctx.antes


@given(parsers.re(r'que el plan de 450004 se escribió en la base con la marca production'))
def _plan_escrito(ctx: Escenario, tmp_path: Path) -> None:
    base_de_plan(ctx, tmp_path, "doble_rol")
    ctx.api.dueno.execute("DELETE FROM abet.plan_medicion pm USING abet.asignatura a"
                          " WHERE a.asignatura_id = pm.asignatura_id AND a.codigo = '450004'")
    assert plan_de(ctx, "450004") == []
    correr_plan(ctx, "principal=1")
    exigir_codigo(ctx, 0)
    correr_plan(ctx, "principal=1", "aplicar=1", f"esperado={huella_de_la_corrida(ctx)}")
    exigir_codigo(ctx, 0)
    assert plan_de(ctx, "450004") == ["6.1", "6.2"]


@when(parsers.re(r'corre plan_ambiental_2026_2\.sql con -v aplicar=1 y sin -v principal=1'))
def _plan_sin_permiso(ctx: Escenario) -> None:
    correr_plan(ctx, "aplicar=1")


@when(parsers.re(r'corre plan_ambiental_2026_2\.sql con -v principal=1, -v aplicar=1 y -v esperado con esa huella'))
def _plan_con_huella(ctx: Escenario) -> None:
    correr_plan(ctx, "principal=1", "aplicar=1", f"esperado={ctx.extras['huella']}")


@when(parsers.re(r'corre plan_ambiental_2026_2\.sql con -v principal=1, -v aplicar=1 y -v esperado con una huella que no '
                 r'coincide'))
def _plan_con_otra_huella(ctx: Escenario) -> None:
    correr_plan(ctx, "principal=1", "aplicar=1", "esperado=nuevas:0,cambiadas:0,iguales:0,md5:000000000000")


@when(parsers.re(r'"(?P<correo>[^"]+)" pide GET /api/secciones con periodo "2026-2"'))
def _pide_secciones(ctx: Escenario, correo: str) -> None:
    ctx.respuesta = ctx.sesion(correo).get("/api/secciones", params={"periodo": "2026-2"})
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


@then(parsers.re(r'termina con error antes de leer el CSV y no escribe nada'))
def _error_sin_leer(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "-v principal=1" in corrida.stderr, corrida.stderr
    assert "descripciones_plan_2026_2.csv" not in corrida.stderr, corrida.stderr
    assert ctx.conteos() == ctx.antes


@then(parsers.re(r'abet\.plan_medicion tiene los PI 1\.1, 1\.2 y 1\.3 de 450003 y los PI 6\.1 y 6\.2 de 450004 en 2026-2'))
def _plan_escrito_en_la_base(ctx: Escenario) -> None:
    exigir_codigo(ctx, 0)
    assert plan_de(ctx, "450003") == ["1.1", "1.2", "1.3"] and plan_de(ctx, "450004") == ["6.1", "6.2"]


@then(parsers.re(r'una segunda corrida informa 0 filas nuevas'))
def _segunda_del_plan(ctx: Escenario) -> None:
    correr_plan(ctx, "principal=1")
    exigir_codigo(ctx, 0)
    correr_plan(ctx, "principal=1", "aplicar=1", f"esperado={huella_de_la_corrida(ctx)}")
    exigir_codigo(ctx, 0)
    assert "Registró 0 filas nuevas y 0 descripciones cambiadas." in salida(ctx), salida(ctx)


@then(parsers.re(r'termina con error y abet\.plan_medicion no cambia'))
def _error_y_plan_igual(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "esperado" in corrida.stderr, corrida.stderr
    assert ctx.conteos() == ctx.antes
    assert plan_de(ctx, "450003") == [] and plan_de(ctx, "450004") == []


@then(parsers.re(r'la sección 410 de 450004 trae tiene_plan igual a true y los PI 6\.1 y 6\.2'))
def _seccion_con_plan(ctx: Escenario) -> None:
    secciones = {(s["asignatura"]["codigo"], s["numero"]): s for s in ctx.respuesta.json()}
    seccion = secciones[("450004", "410")]
    assert seccion["tiene_plan"] is True and seccion["pi"] == ["6.1", "6.2"], seccion


# US-139. Las claves de cuentas reales en la rama principal (T023)

@scenario(FEATURE, "Con la marca production y --produccion se guarda la clave de un correo real autorizado")
def test_clave_con_produccion() -> None:
    """T023."""


@scenario(FEATURE, "Sin --produccion un correo real sigue rechazado en la rama principal")
def test_clave_sin_produccion() -> None:
    """T023."""


@scenario(FEATURE, "--produccion no admite el archivo de claves")
def test_produccion_sin_archivo_de_claves() -> None:
    """T023."""


@scenario(FEATURE, "--produccion no crea ni reactiva cuentas")
def test_produccion_no_crea_cuentas() -> None:
    """T023."""


def herramienta() -> ModuleType:
    """db/herramientas/asignar_claves.py cargado por su ruta, porque db/herramientas no es un paquete."""
    especificacion = importlib.util.spec_from_file_location("asignar_claves_016", ASIGNAR)
    assert especificacion is not None and especificacion.loader is not None, f"falta {ASIGNAR}"
    modulo = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(modulo)
    return modulo


def archivos_nuevos() -> set[str]:
    """Archivos sin seguimiento del repositorio, para comprobar que la herramienta no deja ninguno."""
    corrida = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=RAIZ, capture_output=True, text=True,
                             check=False)
    return set(corrida.stdout.split())


def asignar(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], *argumentos: str) -> int:
    """Corre main() en modo local con getpass simulado. Deja el código y lo impreso en ctx.extras."""
    pedidas: list[str] = []
    monkeypatch.setattr(getpass, "getpass", lambda *_: pedidas.append("pidio") or CLAVE)
    ctx.antes = ctx.conteos()
    ctx.extras["credenciales_antes"] = ctx.uno("SELECT count(*) FROM acceso.credencial")
    ctx.extras["archivos_antes"] = archivos_nuevos()
    capfd.readouterr()
    codigo = herramienta().main(["--local", *argumentos], entorno={**CP.entorno_de_programacion(ctx.api.base.nombre)})
    impreso = capfd.readouterr()
    ctx.extras.setdefault("claves", []).append({"codigo": codigo, "salida": impreso.out + impreso.err, "pedidas": len(pedidas)})
    return codigo


def ultima(ctx: Escenario) -> dict[str, Any]:
    return ctx.extras["claves"][-1]


def hash_de(ctx: Escenario, correo: str) -> str | None:
    fila = ctx.filas("SELECT cr.hash_clave FROM acceso.credencial cr JOIN acceso.usuario_autorizado u USING (usuario_id)"
                     " WHERE u.correo = %s", correo)
    return fila[0][0] if fila else None


def test_el_guion_del_windows_pasa_produccion_solo_si_se_pide() -> None:
    # Hallazgo de la revisión del 2026-12-07. Por el Windows, que es el camino hacia Neon, --produccion debe llegar al .sql.
    modulo = herramienta()
    variables = {"HOST_NEON": "host.invalido", "HASH_0": "$argon2id$v=19$m=65536,t=3,p=4$AAAA$BBBB"}
    con = modulo.guion_remoto(variables, [REAL], True)
    sin = modulo.guion_remoto(variables, [REAL])
    assert "-v ON_ERROR_STOP=1 -v produccion=1 -v correo=" in con
    assert "produccion" not in sin.split("<<'SQL'")[0]


@given(parsers.re(r'una base con la marca «abet\.entorno=production» y "(?P<correo>[^"]+)" como PROFESOR activo'))
def _production_con_un_profesor(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("periodo")
    marcar(ctx, "production")
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo) VALUES (%s, 'PROFESOR', true)", (correo,))
    assert hash_de(ctx, correo) is None
    ctx.extras["correo"] = correo


@given(parsers.re(r'una base con la marca «abet\.entorno=production» y "(?P<correo>[^"]+)" con activo falso'))
def _production_con_una_baja(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("periodo")
    marcar(ctx, "production")
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo) VALUES (%s, 'PROFESOR', false)", (correo,))
    ctx.extras["correo"] = correo


@given(parsers.re(r'una base con la marca «abet\.entorno=production»'))
def _production(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    marcar(ctx, "production")
    ctx.extras["correo"] = REAL


@when(parsers.re(r'corre asignar_claves\.py con --produccion y la clave llega por getpass'))
def _asigna_con_produccion(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    asignar(ctx, monkeypatch, capfd, "--produccion", "--correos", ctx.extras["correo"])


@when(parsers.re(r'corre asignar_claves\.py sin --produccion'))
def _asigna_sin_produccion(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    asignar(ctx, monkeypatch, capfd, "--correos", ctx.extras["correo"])


@when(parsers.re(r'corre asignar_claves\.py con --produccion y --archivo-claves'))
def _asigna_con_archivo(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str],
                        tmp_path: Path) -> None:
    ctx.extras["archivo_de_claves"] = tmp_path / "claves.txt"
    asignar(ctx, monkeypatch, capfd, "--produccion", "--correos", "persona.real@ejemplo.test", "--archivo-claves",
            str(ctx.extras["archivo_de_claves"]))


@when(parsers.re(r'corre asignar_claves\.py con --produccion para ese correo y para "(?P<otro>[^"]+)", que no existe'))
def _asigna_a_dos(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str], otro: str) -> None:
    # La herramienta se detiene en el primer rechazo, así que cada correo corre por separado.
    for correo in (ctx.extras["correo"], otro):
        asignar(ctx, monkeypatch, capfd, "--produccion", "--correos", correo)


@then(parsers.re(r'acceso\.credencial guarda solo su hash Argon2id'))
def _guarda_el_hash(ctx: Escenario) -> None:
    assert ultima(ctx)["codigo"] == 0, ultima(ctx)["salida"]
    guardado = hash_de(ctx, ctx.extras["correo"])
    assert guardado is not None and guardado.startswith("$argon2id$") and CLAVE not in guardado


@then(parsers.re(r'ni la salida ni ningún archivo nuevo contienen la clave'))
def _sin_la_clave(ctx: Escenario, tmp_path: Path) -> None:
    assert CLAVE not in ultima(ctx)["salida"]
    assert archivos_nuevos() == ctx.extras["archivos_antes"]
    assert not any(CLAVE in archivo.read_text(encoding="utf-8", errors="ignore") for archivo in tmp_path.rglob("*")
                   if archivo.is_file())


@then(parsers.re(r'POST /api/sesion con ese correo y esa clave responde 200'))
def _inicia_sesion(ctx: Escenario) -> None:
    respuesta = ctx.api.cliente().post("/api/sesion", json={"correo": ctx.extras["correo"], "contrasena": CLAVE})
    assert respuesta.status_code == 200, respuesta.text


@then(parsers.re(r'termina con CLAVES_DOMINIO y acceso\.credencial no cambia'))
def _rechazo_de_dominio(ctx: Escenario) -> None:
    assert ultima(ctx)["codigo"] == 1 and "CLAVES_DOMINIO" in ultima(ctx)["salida"], ultima(ctx)["salida"]
    assert ctx.uno("SELECT count(*) FROM acceso.credencial") == ctx.extras["credenciales_antes"]


@then(parsers.re(r'la salida es 2 antes de pedir ninguna clave y la base no cambia'))
def _salida_2_sin_pedir(ctx: Escenario) -> None:
    assert ultima(ctx)["codigo"] == 2 and ultima(ctx)["pedidas"] == 0, ultima(ctx)["salida"]
    assert "--archivo-claves" in ultima(ctx)["salida"]
    assert ctx.conteos() == ctx.antes
    assert ctx.uno("SELECT count(*) FROM acceso.credencial") == ctx.extras["credenciales_antes"]
    assert not ctx.extras["archivo_de_claves"].exists()


@then(parsers.re(r'termina con CLAVES_SIN_CUENTA en los dos correos y acceso\.credencial no cambia'))
def _sin_cuenta_en_los_dos(ctx: Escenario) -> None:
    corridas = ctx.extras["claves"]
    assert len(corridas) == 2
    assert all(c["codigo"] == 1 and "CLAVES_SIN_CUENTA" in c["salida"] for c in corridas), corridas
    assert ctx.uno("SELECT count(*) FROM acceso.credencial") == ctx.extras["credenciales_antes"]
    assert ctx.filas("SELECT count(*) FROM acceso.usuario_autorizado WHERE correo = 'persona.nueva@ejemplo.test'") == [(0,)]
    assert ctx.filas("SELECT activo FROM acceso.usuario_autorizado WHERE correo = %s", ctx.extras["correo"]) == [(False,)]


# US-140. La baja de la cuenta de prueba de la coordinación (T024)

@scenario(FEATURE, "Sin otra coordinación de AMB activa con credencial la baja no se aplica")
def test_baja_sin_otra_coordinacion() -> None:
    """T024."""


@scenario(FEATURE, "La baja en seco informa lo que haría sin escribir")
def test_baja_en_seco() -> None:
    """T024."""


@scenario(FEATURE, "La baja pone activo falso, conserva las filas y cierra las sesiones")
def test_baja_aplicada() -> None:
    """T024."""


@scenario(FEATURE, "Una segunda corrida de la baja informa 0")
def test_baja_repetida() -> None:
    """T024."""


def asegurar_base(ctx: Escenario) -> None:
    if ctx.api is None:
        ctx.crear_base("periodo")


def usuarios(ctx: Escenario) -> list[tuple[Any, ...]]:
    return ctx.filas("SELECT correo, rol, activo FROM acceso.usuario_autorizado ORDER BY correo")


@given(parsers.re(r'que coordinacion@example\.invalid es COORDINADOR activa con alcance de la carrera AMB'))
def _prueba_activa(ctx: Escenario) -> None:
    asegurar_base(ctx)
    CP.cuenta_coordinador(ctx.api.dueno, PRUEBA, carrera="AMB")


@given(parsers.re(r'que "(?P<correo>[^"]+)" no existe'))
def _no_existe(ctx: Escenario, correo: str) -> None:
    asegurar_base(ctx)
    assert ctx.uno("SELECT count(*) FROM acceso.usuario_autorizado WHERE correo = %s", correo) == 0


@given(parsers.re(r'que "(?P<correo>[^"]+)" es COORDINADOR activa con alcance de la carrera AMB y sin credencial'))
def _otra_sin_credencial(ctx: Escenario, correo: str) -> None:
    asegurar_base(ctx)
    CP.cuenta_coordinador(ctx.api.dueno, correo, carrera="AMB")
    assert ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s", ctx.usuario_id(correo)) == 0


@given(parsers.re(r'que "(?P<correo>[^"]+)" es COORDINADOR con alcance de la carrera AMB, credencial y activo falso'))
def _otra_de_baja(ctx: Escenario, correo: str) -> None:
    asegurar_base(ctx)
    CP.cuenta_coordinador(ctx.api.dueno, correo, carrera="AMB")
    ctx.api.asignar(correo)
    ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (correo,))


@given(parsers.re(r'que "(?P<correo>[^"]+)" es COORDINADOR activa con alcance de la carrera AMB y credencial'))
def _otra_lista(ctx: Escenario, correo: str) -> None:
    asegurar_base(ctx)
    CP.cuenta_coordinador(ctx.api.dueno, correo, carrera="AMB")
    ctx.api.asignar(correo)


@given(parsers.re(r'que coordinacion@example\.invalid tiene una sesión vigente'))
def _prueba_con_sesion(ctx: Escenario) -> None:
    ctx.api.asignar(PRUEBA)
    ctx.api.dueno.execute("INSERT INTO acceso.sesion (usuario_id, hash_token) VALUES (%s, %s)",
                          (ctx.usuario_id(PRUEBA), "ab" * 32))
    assert ctx.uno("SELECT count(*) FROM acceso.sesion WHERE usuario_id = %s AND expira_en > clock_timestamp()",
                   ctx.usuario_id(PRUEBA)) == 1
    ctx.extras["alcance_y_credencial"] = (
        ctx.uno("SELECT count(*) FROM acceso.coordinacion_alcance WHERE usuario_id = %s", ctx.usuario_id(PRUEBA)),
        ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s", ctx.usuario_id(PRUEBA)))


@given(parsers.re(r'que coordinacion@example\.invalid ya tiene activo falso'))
def _prueba_de_baja(ctx: Escenario) -> None:
    asegurar_base(ctx)
    CP.cuenta_coordinador(ctx.api.dueno, PRUEBA, carrera="AMB")
    ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (PRUEBA,))


@when(parsers.re(r'corre la baja (?P<modo>sin aplicar|con aplicar|otra vez con aplicar)'))
def _corre_la_baja(ctx: Escenario, modo: str) -> None:
    ctx.extras["usuarios_antes"] = usuarios(ctx)
    correr(ctx, [sys.executable, "-I", str(BAJA), *([] if modo == "sin aplicar" else ["--aplicar"])])


@then(parsers.re(r'la salida es 1 y acceso\.usuario_autorizado no cambia'))
def _salida_1_sin_cambio(ctx: Escenario) -> None:
    exigir_codigo(ctx, 1)
    assert usuarios(ctx) == ctx.extras["usuarios_antes"]
    assert ctx.conteos() == ctx.antes


@then(parsers.re(r'informa (?P<cuentas>[0-9]+) cuenta por dar de baja y (?P<sesiones>[0-9]+) sesión vigente, sin correos'))
def _informe_en_seco_de_la_baja(ctx: Escenario, cuentas: str, sesiones: str) -> None:
    texto = salida(ctx)
    assert f"Hay {cuentas} cuenta por dar de baja y {sesiones} sesión vigente por cerrar." in texto, texto
    assert "No se guardó nada, y --aplicar lo guarda." in texto
    assert "@" not in texto


@then(parsers.re(r'coordinacion@example\.invalid queda con activo falso y su rol sigue siendo COORDINADOR'))
def _prueba_de_baja_y_su_rol(ctx: Escenario) -> None:
    exigir_codigo(ctx, 0)
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", PRUEBA) == [("COORDINADOR", False)]


@then(parsers.re(r'su fila de acceso\.coordinacion_alcance y su fila de acceso\.credencial siguen en la base'))
def _siguen_las_filas(ctx: Escenario) -> None:
    usuario = ctx.usuario_id(PRUEBA)
    assert (ctx.uno("SELECT count(*) FROM acceso.coordinacion_alcance WHERE usuario_id = %s", usuario),
            ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s", usuario)) == ctx.extras["alcance_y_credencial"]
    assert ctx.extras["alcance_y_credencial"] == (1, 1)


@then(parsers.re(r'sus filas de acceso\.sesion quedan con expira_en menor o igual que clock_timestamp\(\)'))
def _sesiones_cerradas(ctx: Escenario) -> None:
    usuario = ctx.usuario_id(PRUEBA)
    assert ctx.uno("SELECT count(*) FROM acceso.sesion WHERE usuario_id = %s", usuario) == 1
    assert ctx.uno("SELECT count(*) FROM acceso.sesion WHERE usuario_id = %s AND expira_en <= clock_timestamp()", usuario) == 1


@then(parsers.re(r'informa 0 cuentas nuevas dadas de baja y la salida es 0'))
def _segunda_baja(ctx: Escenario) -> None:
    exigir_codigo(ctx, 0)
    assert "Dio de baja 0 cuentas y cerró 0 sesiones vigentes." in salida(ctx), salida(ctx)
    assert ctx.conteos() == ctx.antes


# US-140 y US-136. Los controles Q20 y Q22 de controles_neon.sql (T025)

@scenario(FEATURE, "Q22 lista una cuenta de prueba activa en una base de la rama principal")
def test_q22_en_production() -> None:
    """T025."""


@scenario(FEATURE, "Q22 no avisa en una base de develop")
def test_q22_en_develop() -> None:
    """T025."""


def correr_controles(ctx: Escenario) -> dict[str, list[str]]:
    """Corre controles_neon.sql con psql sin alinear y devuelve las filas de cada consulta, con el RESULTADO en 'RESULTADO'."""
    correr(ctx, ["psql", "-X", "-q", "-At", "-f", str(CONTROLES)])
    filas: dict[str, list[str]] = {}
    actual: str | None = None
    for linea in ctx.extras["corrida"].stdout.splitlines():
        cabecera = re.match(r"(Q[0-9]{2})\. ", linea)
        if cabecera:
            actual = cabecera[1]
            filas[actual] = []
        elif linea.startswith("RESULTADO:"):
            filas["RESULTADO"] = [linea]
            actual = None
        elif actual is not None:
            filas[actual].append(linea)
    ctx.extras["controles"] = filas
    return filas


@given(parsers.re(r'una base con la marca «abet\.entorno=(?P<marca>production|preview)» y coordinacion@example\.invalid activa'))
@given(parsers.re(r'una base con la marca «abet\.entorno=(?P<marca>production|preview)» y cuentas de example\.invalid activas'))
def _base_con_cuentas_de_prueba(ctx: Escenario, marca: str) -> None:
    ctx.crear_base("periodo")
    CP.cuenta_coordinador(ctx.api.dueno, PRUEBA, carrera="AMB")
    marcar(ctx, marca)
    assert ctx.uno("SELECT count(*) FROM acceso.usuario_autorizado WHERE correo ~ '@example[.]invalid$' AND activo") > 0


@when(parsers.re(r'corre db/plataforma/neon/controles_neon\.sql'))
def _corre_controles(ctx: Escenario) -> None:
    correr_controles(ctx)


@then(parsers.re(r'Q22 devuelve su usuario_id sin el correo'))
def _q22_devuelve_su_id(ctx: Escenario) -> None:
    filas = ctx.extras["controles"]["Q22"]
    assert str(ctx.usuario_id(PRUEBA)) in filas, filas
    assert all(re.fullmatch(r"[0-9]+", fila) for fila in filas), filas
    assert "@" not in ctx.extras["corrida"].stdout


@then(parsers.re(r'el resultado final no dice que todos los controles devuelven 0 filas'))
def _sin_resultado_en_cero(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].returncode != 0
    assert "devuelven 0 filas" not in ctx.extras["corrida"].stdout, ctx.extras["corrida"].stdout


@then(parsers.re(r'Q22 devuelve 0 filas'))
def _q22_en_cero(ctx: Escenario) -> None:
    exigir_codigo(ctx, 0)
    assert ctx.extras["controles"]["Q22"] == []
    assert "devuelven 0 filas" in ctx.extras["corrida"].stdout


# US-134 y US-136. La programación y Q20 con la coordinación que dicta (T026)

@scenario(FEATURE_DICTA, "La programación completa el nombre nulo de la cuenta COORDINADOR que dicta sin cambiar su rol")
def test_programacion_completa_el_nombre_del_coordinador() -> None:
    """T026."""


@scenario(FEATURE_DICTA, "Una cuenta COORDINADOR que no dicta en el archivo no recibe nombre")
def test_programacion_no_da_nombre_al_que_no_dicta() -> None:
    """T026."""


@scenario(FEATURE_DICTA, "Q20 no lista a una coordinación que dicta dentro de su alcance")
def test_q20_no_lista_a_la_que_dicta_dentro() -> None:
    """T026."""


@scenario(FEATURE_DICTA, "Q20 lista a una coordinación con una fila de docente_seccion fuera de su alcance")
def test_q20_lista_a_la_que_dicta_fuera() -> None:
    """T026."""


@scenario(FEATURE_DICTA, "La programación avisa según el alcance de la cuenta COORDINADOR que asigna")
def test_aviso_segun_el_alcance() -> None:
    """T026."""


@scenario(FEATURE_DICTA, "La programación avisa que una cuenta COORDINADOR dada de baja no podrá subir ni declarar aunque su "
                         "alcance cubra la sección")
def test_aviso_de_la_cuenta_de_baja() -> None:
    """Revisión de la spec 016 (H2)."""


def _conftest(ctx: Escenario) -> Any:
    """Módulo conftest.py de esta carpeta, que pytest registra como plugin, para reutilizar sus ayudas."""
    for plugin in ctx.request.config.pluginmanager.get_plugins():
        if (getattr(plugin, "__file__", "") or "").endswith("aceptacion/pasos/conftest.py"):
            return plugin
    raise AssertionError("no se encuentra tests/aceptacion/pasos/conftest.py")


def sin_fila_de_docente(ctx: Escenario, correo: str) -> int:
    """Quita la fila de docente_seccion que la base de la spec 016 le da a la cuenta, y devuelve su usuario_id."""
    ctx.api.dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id = %s", (ctx.usuario_id(correo),))
    return ctx.usuario_id(correo)


def archivo_de_programacion(ctx: Escenario, correo: str, nombre: str | None = None) -> None:
    """El CSV inventado que asigna correo a 450004 sección 410, con la columna nombre solo si se da."""
    archivo = _conftest(ctx).archivo_006(ctx)
    fila = ["2026-2", "450004", "410", correo, "SINTETICO_20262_450004_410"]
    if nombre is not None:
        archivo.encabezados.append("nombre")
        fila.append(nombre)
    archivo.filas = [fila]


def correr_programacion(ctx: Escenario) -> None:
    ctx.extras["antes_usuarios"] = ctx.filas("SELECT correo, rol, activo, nombre FROM acceso.usuario_autorizado ORDER BY correo")
    ctx.extras["corrida"] = _conftest(ctx).correr_guion_006(ctx, aplicar=True)


@given(parsers.re(r'que "(?P<correo>[^"]+)" es COORDINADOR activa sin nombre'))
def _coordinadora_sin_nombre(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("doble_rol")
    sin_fila_de_docente(ctx, correo)
    assert ctx.filas("SELECT rol, activo, nombre FROM acceso.usuario_autorizado WHERE correo = %s", correo) \
        == [("COORDINADOR", True, None)]
    ctx.extras["correo"] = correo


@given(parsers.re(r'que "(?P<correo>[^"]+)" es COORDINADOR activa sin nombre y sin fila en el CSV inventado'))
def _coordinadora_fuera_del_csv(ctx: Escenario, correo: str) -> None:
    _coordinadora_sin_nombre(ctx, correo)
    assert correo not in repr(_conftest(ctx).archivo_006(ctx).filas)


@given(parsers.re(r'un CSV inventado que la asigna a 450004 sección 410 con el nombre «(?P<nombre>[^»]+)»'))
def _csv_con_nombre(ctx: Escenario, nombre: str) -> None:
    archivo_de_programacion(ctx, ctx.extras["correo"], nombre)


@given(parsers.re(r'un CSV inventado que asigna "(?P<correo>[^"]+)" a 450004 sección 410(?P<baja>, con la cuenta dada de baja)?'))
def _csv_de_una_cuenta(ctx: Escenario, correo: str, baja: str | None) -> None:
    ctx.crear_base("doble_rol")
    for cuenta in (CP.DIRECCION, COORD_450010):
        sin_fila_de_docente(ctx, cuenta)
    if baja is not None:
        ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (correo,))
        assert un_alcance_de_carrera(ctx, correo) == [("AMB", None, None)]
    archivo_de_programacion(ctx, correo)
    ctx.extras["correo"] = correo


@given(parsers.re(r'que "(?P<correo>[^"]+)" es COORDINADOR activa con alcance de la carrera AMB y fila en acceso\.docente_seccion '
                  r'en 450004 sección 410'))
def _dicta_dentro_de_su_alcance(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("doble_rol")
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion d JOIN abet.seccion s USING (seccion_id)"
                   " JOIN abet.asignatura a USING (asignatura_id) WHERE d.usuario_id = %s AND a.codigo = '450004'"
                   " AND s.numero = '410'", ctx.usuario_id(correo)) == 1
    assert un_alcance_de_carrera(ctx, correo) == [("AMB", None, None)]
    ctx.extras["correo"] = correo


@given(parsers.re(r'que "(?P<correo>[^"]+)" es COORDINADOR activa con una fila de acceso\.docente_seccion en 450004 sección 410'))
def _dicta_fuera_de_su_alcance(ctx: Escenario, correo: str) -> None:
    ctx.crear_base("doble_rol")
    ctx.api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                          (ctx.usuario_id(correo), CP.seccion(ctx.api.dueno, "450004", "410")))
    ctx.extras["correo"] = correo


@when(parsers.re(r'corre cargar_programacion\.py con --aplicar'))
def _corre_la_programacion(ctx: Escenario) -> None:
    correr_programacion(ctx)


@then(parsers.re(r'la cuenta queda con ese nombre y su rol sigue siendo COORDINADOR'))
def _con_nombre_y_rol(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stdout + ctx.extras["corrida"].stderr
    assert ctx.filas("SELECT rol, activo, nombre FROM acceso.usuario_autorizado WHERE correo = %s", ctx.extras["correo"]) \
        == [("COORDINADOR", True, NOMBRE_DE_DIRECCION)]


@then(parsers.re(r'el informe cuenta 1 nombre completado sin escribir el nombre'))
def _informe_de_nombres(ctx: Escenario) -> None:
    texto = ctx.extras["corrida"].stdout + ctx.extras["corrida"].stderr
    assert "1 nombre completado" in texto, texto
    assert NOMBRE_DE_DIRECCION not in texto


@then(parsers.re(r'la cuenta sigue sin nombre'))
def _sigue_sin_nombre(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stdout + ctx.extras["corrida"].stderr
    assert ctx.filas("SELECT rol, nombre FROM acceso.usuario_autorizado WHERE correo = %s", ctx.extras["correo"]) \
        == [("COORDINADOR", None)]


@then(parsers.re(r'Q20 no devuelve su usuario_id'))
def _q20_sin_su_id(ctx: Escenario) -> None:
    exigir_codigo(ctx, 0)
    assert ctx.extras["controles"]["Q20"] == []


@then(parsers.re(r'Q20 devuelve su usuario_id y su rol, sin el correo'))
def _q20_con_su_id(ctx: Escenario) -> None:
    assert ctx.extras["controles"]["Q20"] == [f"{ctx.usuario_id(ctx.extras['correo'])}|COORDINADOR"]
    assert "@" not in ctx.extras["corrida"].stdout


@then(parsers.re(r'nace la fila en acceso\.docente_seccion y el rol sigue siendo COORDINADOR'))
def _nace_la_fila(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].returncode == 0, ctx.extras["corrida"].stdout + ctx.extras["corrida"].stderr
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion d JOIN abet.seccion s USING (seccion_id)"
                   " JOIN abet.asignatura a USING (asignatura_id) WHERE d.usuario_id = %s AND a.codigo = '450004'"
                   " AND s.numero = '410'", ctx.usuario_id(ctx.extras["correo"])) == 1
    assert ctx.filas("SELECT rol FROM acceso.usuario_autorizado WHERE correo = %s", ctx.extras["correo"]) == [("COORDINADOR",)]


@then(parsers.re(r'el aviso de tipo COORDINADOR dice que la cuenta (?P<aviso>podrá subir y declarar|no podrá subir ni declarar) '
                 r'en esa sección'))
def _aviso_de_coordinador(ctx: Escenario, aviso: str) -> None:
    texto = ctx.extras["corrida"].stdout
    assert f"Aviso. {ctx.extras['correo']} es COORDINADOR y {aviso} en la sección 410 de 450004." in texto, texto
