"""Pasos de siembra_ordenada.feature (US-115 de la spec 013), con pytest-bdd en español (T023).

El .feature manda. La secuencia de la siembra, retiro, plan y programación, corre aquí en ese orden y como procesos
aparte: db/datos/retirar_demo_2026_2.sql y db/datos/plan_ambiental_2026_2.sql con psql 18, y db/herramientas/cargar_programacion.py
con python -I y sin cambios, siempre contra una copia desechable del clúster de tests/cluster_desechable.py y nunca en
localhost:5432 ni en Neon. Cada paso se corre primero en seco, como en develop, y después con aplicar, y la secuencia se
detiene en el primer paso que termina con error, así que la prueba comprueba que los siguientes no corrieron.

El CSV de la programación y el de las descripciones se arman en tmp_path, fuera de todo repositorio, con correos de
example.invalid y nombres «Profesor Inventado» seguidos de palabras con solo letras. La huella de Ambiental, que
db/plataforma/neon/huella_ambiental.sql da por partes, se compara parte por parte, y la de Química se vigila con
db/plataforma/neon/alcance_capacitacion.sql y los controles Q01 a Q21 de controles_neon.sql.
"""

from __future__ import annotations

import csv
import io
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
CP = sys.modules["cargas_de_prueba"]
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/013-prueba-ambiental-2026-2/aceptacion/siembra_ordenada.feature"
RETIRO = RAIZ / "db" / "datos" / "retirar_demo_2026_2.sql"
PLAN = RAIZ / "db" / "datos" / "plan_ambiental_2026_2.sql"
PROGRAMACION = RAIZ / "db" / "herramientas" / "cargar_programacion.py"
MARCAR = RAIZ / "db" / "plataforma" / "neon" / "marcar_entorno.sql"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
HUELLA = RAIZ / "db" / "plataforma" / "neon" / "huella_ambiental.sql"
ALCANCE = RAIZ / "db" / "plataforma" / "neon" / "alcance_capacitacion.sql"
PLAN_DE_D_66 = {"450001": ("2.1", "7.1"), "450002": ("5.1", "5.2", "5.3"), "450003": ("1.3",), "450004": ("6.2",),
                "450046": ("1.2",)}
# La programación de la prueba: sección, correo y nombre inventado de cada curso con sílabo (D-70 deja fuera a 450046).
PROGRAMACION_DE_LA_PRUEBA = (
    ("450001", "304", "profesor.sistemas@example.invalid", "Profesor Inventado Sistemas Geograficos"),
    ("450002", "410", "profesor.sostenible@example.invalid", "Profesor Inventado Ingenieria Sostenible"),
    ("450003", "410", "profesor.biologia@example.invalid", "Profesor Inventado Biologia Ambiental"),
    ("450004", "410", "profesor.quimica@example.invalid", "Profesor Inventado Quimica Ambiental"),
)
# Las partes de la huella de Ambiental que la siembra no debe cambiar (FR-008): 1 a 7 y 9.
PARTES_QUE_NO_CAMBIAN = ("catálogo", "SO y PI", "rúbricas", "plan de estudios", "asignatura y SO", "competencias",
                         "vigencias", "reglas")
LINEA_ESPERADO = re.compile(r"^esperado=(?P<cadena>[a-z_]+:[0-9]+(?:,[a-z_]+:[0-9]+)*)$", re.MULTILINE)


@scenario(FEATURE, "La programación crea cada sección con su profesor")
def test_la_programacion_crea_cada_seccion_con_su_profesor() -> None:
    """US-115, escenario 1, T023."""


@scenario(FEATURE, "La siembra deja iguales las partes que no le tocan")
def test_la_siembra_deja_iguales_las_partes_que_no_le_tocan() -> None:
    """US-115, escenario 2, T023."""


@scenario(FEATURE, "Un paso que falla detiene los siguientes")
def test_un_paso_que_falla_detiene_los_siguientes() -> None:
    """US-115, escenario 3, T023."""


# Ayudas

def psql(ctx: Escenario, archivo: Path, *variables: str, plano: bool = False) -> subprocess.CompletedProcess[str]:
    """Guion de db/ con psql sobre la copia del escenario. Con plano, la salida va sin alinear y sin encabezados."""
    orden = ["psql", "-X", "-q", *(["-A", "-t"] if plano else []), "-v", "ON_ERROR_STOP=1",
             *[parte for variable in variables for parte in ("-v", variable)], "-f", str(archivo)]
    return subprocess.run(orden, env=CP.entorno_de_programacion(ctx.api.base.nombre), capture_output=True, text=True,
                          encoding="utf-8", check=False, timeout=120)


def armar_la_demo(ctx: Escenario) -> None:
    """La demo de 2026-2 con sus cargas, su borrador y su declaración, y la carga de la 701 de Química."""
    conexion = ctx.api.dueno
    pis = ("5.1", "5.2", "5.3")
    primera = CP.publicar(conexion, asignatura="450002", numero="410", pis=pis, nombre_archivo="siembra_410_primera.xlsx",
                          filas=CP.filas_inventadas(5, desde=99000001, niveles=(3, 4, 2)))
    segunda = CP.reemplazar(conexion, primera, nombre_archivo="siembra_410_segunda.xlsx", sin_fila=3,
                            rechazo=(3, "5.2", "NIVEL_FUERA_DE_ESCALA"))
    CP.declarar(conexion, segunda)
    CP.publicar(conexion, asignatura="450002", numero="411", pis=pis, nombre_archivo="siembra_411.xlsx",
                subida_por="docente411@example.invalid", filas=CP.filas_inventadas(4, desde=99000006, niveles=(3, 3, 4)))
    ctx.publicar_seccion_de_quimica("701", (1, 1, 2, 1))


def escribir_descripciones(carpeta: Path) -> None:
    """descripciones_plan_2026_2.csv con una descripción inventada por curso y PI, en una carpeta fuera de todo repositorio."""
    carpeta.mkdir(parents=True, exist_ok=True)
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, lineterminator="\n")
    escritor.writerow(["asignatura", "pi", "descripcion"])
    for curso, pis in PLAN_DE_D_66.items():
        for pi in pis:
            escritor.writerow([curso, pi, f"Descripción inventada de {curso} PI {pi}."])
    (carpeta / "descripciones_plan_2026_2.csv").write_bytes(salida.getvalue().encode("utf-8"))


def escribir_programacion(carpeta: Path) -> Path:
    carpeta.mkdir(parents=True, exist_ok=True)
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, lineterminator="\n")
    escritor.writerow(["periodo", "asignatura", "seccion", "correo", "curso_blackboard", "nombre"])
    for asignatura, seccion, correo, nombre in PROGRAMACION_DE_LA_PRUEBA:
        escritor.writerow(["2026-2", asignatura, seccion, correo, f"20262_{asignatura}_{seccion}", nombre])
    ruta = carpeta / "programacion_2026_2.csv"
    ruta.write_bytes(salida.getvalue().encode("utf-8"))
    return ruta


def correr_la_siembra(ctx: Escenario, plan: Path = PLAN) -> list[tuple[str, int]]:
    """Retiro, plan y programación en ese orden, cada uno en seco y después con aplicar. Se detiene en el primer error.

    Devuelve los pasos que corrieron con su código de salida, así que un paso que falta es un paso que no corrió.
    """
    tmp: Path = ctx.extras["tmp"]
    escribir_descripciones(tmp / "descripciones reales")
    archivo = escribir_programacion(tmp / "programacion real")
    entorno = CP.entorno_de_programacion(ctx.api.base.nombre)
    corridas: list[tuple[str, int]] = []
    ctx.extras["salidas"] = {}

    def retiro() -> int:
        seco = psql(ctx, RETIRO)
        ctx.extras["salidas"]["retiro"] = seco
        if seco.returncode != 0:
            return seco.returncode
        esperado = LINEA_ESPERADO.search(seco.stdout)["cadena"]
        aplicado = psql(ctx, RETIRO, "aplicar=1", f"esperado={esperado}")
        ctx.extras["salidas"]["retiro"] = aplicado
        return aplicado.returncode

    def plan_() -> int:
        carpeta = f"carpeta={tmp / 'descripciones reales'}"
        seco = psql(ctx, plan, carpeta)
        ctx.extras["salidas"]["plan"] = seco
        if seco.returncode != 0:
            return seco.returncode
        aplicado = psql(ctx, plan, carpeta, "aplicar=1")
        ctx.extras["salidas"]["plan"] = aplicado
        return aplicado.returncode

    def programacion() -> int:
        argumentos = ["--periodo", "2026-2", "--archivo", str(archivo)]
        seca = CP.correr_programacion(entorno, *argumentos, guion=PROGRAMACION)
        ctx.extras["salidas"]["programacion"] = seca
        if seca.returncode != 0:
            return seca.returncode
        aplicada = CP.correr_programacion(entorno, *argumentos, "--aplicar", guion=PROGRAMACION)
        ctx.extras["salidas"]["programacion"] = aplicada
        return aplicada.returncode

    for nombre, paso in (("retiro", retiro), ("plan", plan_), ("programación", programacion)):
        codigo = paso()
        corridas.append((nombre, codigo))
        if codigo != 0:
            break
    ctx.extras["corridas"] = corridas
    return corridas


def partes_de_la_huella(ctx: Escenario) -> dict[str, tuple[str, str]]:
    """Filas y huella corta de cada parte de huella_ambiental.sql, por nombre de parte, sin la fila final."""
    corrida = psql(ctx, HUELLA, plano=True)
    assert corrida.returncode == 0, corrida.stderr
    partes = {}
    for linea in corrida.stdout.splitlines():
        if linea.startswith("SET"):
            continue
        parte, filas, huella = linea.split("|")
        partes[parte] = (filas, huella)
    assert len(partes) == 14, partes
    return partes


def alcance_de_quimica(ctx: Escenario) -> str:
    corrida = psql(ctx, ALCANCE, "asignatura=5643", "periodo=2026-1", plano=True)
    assert corrida.returncode == 0, corrida.stderr
    return corrida.stdout


def controles(ctx: Escenario) -> None:
    corrida = psql(ctx, CONTROLES)
    assert corrida.returncode == 0, corrida.stderr
    # Desde V1_18 (spec 018, T023) la línea final nombra también Q22, Q23 y Q24.
    assert "RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q28 devuelven 0 filas." in corrida.stdout, corrida.stdout


# Antecedentes

@given("una base desechable con la demo de 2026-2 y la siembra de Química")
def _base_con_la_demo(ctx: Escenario, tmp_path: Path) -> None:
    ctx.crear_base("quimica_plan")
    armar_la_demo(ctx)
    ctx.extras["tmp"] = tmp_path
    assert not any((padre / ".git").exists() for padre in tmp_path.resolve().parents), "tmp_path está en un repositorio"


@given("la marca de entorno preview")
def _marca_preview(ctx: Escenario) -> None:
    corrida = psql(ctx, MARCAR, "entorno=preview")
    assert corrida.returncode == 0, corrida.stderr


@given("el retiro y el plan aplicados")
def _retiro_y_plan_aplicados(ctx: Escenario) -> None:
    pasos = []
    tmp: Path = ctx.extras["tmp"]
    escribir_descripciones(tmp / "descripciones reales")
    seco = psql(ctx, RETIRO)
    assert seco.returncode == 0, seco.stderr
    esperado = LINEA_ESPERADO.search(seco.stdout)["cadena"]
    pasos.append(psql(ctx, RETIRO, "aplicar=1", f"esperado={esperado}"))
    pasos.append(psql(ctx, PLAN, f"carpeta={tmp / 'descripciones reales'}", "aplicar=1"))
    assert [p.returncode for p in pasos] == [0, 0], [p.stderr for p in pasos]


@given("la huella de Ambiental por partes, alcance_capacitacion.sql y los controles antes de empezar")
def _lo_de_antes(ctx: Escenario) -> None:
    controles(ctx)
    ctx.extras["huella_antes"] = partes_de_la_huella(ctx)
    ctx.extras["alcance_antes"] = alcance_de_quimica(ctx)


@given("el plan con un PI ajeno a los SO de un curso")
def _plan_con_pi_ajeno(ctx: Escenario) -> None:
    texto = PLAN.read_text(encoding="utf-8")
    par = "('450004', '6.2')"
    assert texto.count(par) == 1, "el VALUES del guion ya no declara el par de 450004 con esa forma"
    copia = ctx.extras["tmp"] / "plan_con_pi_ajeno.sql"
    copia.write_text(texto.replace(par, "('450004', '1.1')"), encoding="utf-8")
    ctx.extras["plan_con_error"] = copia


# Cuando

@when(parsers.re(r"cargar_programacion\.py corre con aplicar y las secciones 304 de 450001 y 410 de 450002, 450003 y 450004"))
def _corre_la_programacion(ctx: Escenario) -> None:
    archivo = escribir_programacion(ctx.extras["tmp"] / "programacion real")
    entorno = CP.entorno_de_programacion(ctx.api.base.nombre)
    ctx.extras["programacion"] = CP.correr_programacion(
        entorno, "--periodo", "2026-2", "--archivo", str(archivo), "--aplicar", guion=PROGRAMACION)


@when("corren el retiro, el plan y la programación con aplicar")
def _corre_la_secuencia(ctx: Escenario) -> None:
    corridas = correr_la_siembra(ctx)
    assert corridas == [("retiro", 0), ("plan", 0), ("programación", 0)], (
        corridas, {k: v.stderr or v.stdout for k, v in ctx.extras["salidas"].items()})


@when("corre la siembra")
def _corre_la_siembra(ctx: Escenario) -> None:
    correr_la_siembra(ctx, plan=ctx.extras["plan_con_error"])


# Entonces

@then("cada sección existe en 2026-2 con un profesor activo con nombre")
def _cada_seccion_con_su_profesor(ctx: Escenario) -> None:
    programacion = ctx.extras["programacion"]
    assert programacion.returncode == 0, programacion.stdout
    filas = ctx.filas(
        "SELECT a.codigo, s.numero, s.curso_blackboard, u.correo, u.rol, u.activo, u.nombre"
        " FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe USING (periodo_id)"
        " JOIN acceso.docente_seccion d USING (seccion_id) JOIN acceso.usuario_autorizado u USING (usuario_id)"
        " WHERE pe.codigo = '2026-2' ORDER BY a.codigo")
    assert filas == [(asignatura, seccion, f"20262_{asignatura}_{seccion}", correo, "PROFESOR", True, nombre)
                     for asignatura, seccion, correo, nombre in PROGRAMACION_DE_LA_PRUEBA]
    # Ya sin la demo, la 410 de 450002 nace con su curso real y ninguna carga.
    assert ctx.cuenta("carga", "seccion_id IN (SELECT s.seccion_id FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id)"
                               " WHERE pe.codigo = '2026-2')") == 0


@then("las partes 1 a 7 y 9 de la huella no cambian")
def _partes_iguales(ctx: Escenario) -> None:
    antes, despues = ctx.extras["huella_antes"], partes_de_la_huella(ctx)
    for parte in PARTES_QUE_NO_CAMBIAN:
        assert despues[parte] == antes[parte], parte
    # La comparación no es vacía: la demo salió y las secciones, las cargas y las mediciones sí cambiaron.
    for parte in ("secciones", "cargas", "mediciones"):
        assert despues[parte] != antes[parte], parte


@then("alcance_capacitacion.sql da lo mismo para 5643 en 2026-1")
def _alcance_igual(ctx: Escenario) -> None:
    assert alcance_de_quimica(ctx) == ctx.extras["alcance_antes"]


@then("los controles Q01 a Q21 dan 0")
def _controles_en_cero(ctx: Escenario) -> None:
    controles(ctx)


@then("el plan termina con error")
def _el_plan_falla(ctx: Escenario) -> None:
    (paso_uno, codigo_uno), (paso_dos, codigo_dos) = ctx.extras["corridas"][:2]
    assert (paso_uno, codigo_uno, paso_dos) == ("retiro", 0, "plan")
    assert codigo_dos != 0
    assert "450004 PI 1.1" in ctx.extras["salidas"]["plan"].stderr, ctx.extras["salidas"]["plan"].stderr
    # El plan fallido no escribió nada, y el retiro, que ya había terminado, sigue aplicado.
    assert ctx.cuenta("plan_medicion", "pi_id IN (SELECT pi_id FROM abet.pi WHERE codigo IN ('2.1', '7.1', '1.3', '6.2', '1.2'))") == 0
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id)"
                   " WHERE pe.codigo = '2026-2'") == 0


@then("la programación no corre")
def _la_programacion_no_corrio(ctx: Escenario) -> None:
    assert [nombre for nombre, _ in ctx.extras["corridas"]] == ["retiro", "plan"]
    assert "programacion" not in ctx.extras["salidas"]
    assert ctx.uno("SELECT count(*) FROM acceso.usuario_autorizado WHERE correo LIKE 'profesor.%@example.invalid'") == 0
