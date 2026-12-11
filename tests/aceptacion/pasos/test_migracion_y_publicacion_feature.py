"""Pasos de migracion_y_publicacion.feature (spec 018, T033, US-173).

El .feature manda. Los 5 escenarios sin etiqueta corren aquí con pytest-bdd. Los cuatro @manual_windows son una verificación manual desde el
Windows con herramientas_neon/migrar_018.sh, fuera de git, y el de @delegado_a_vitest lo cubre el Front. Ninguna prueba toca Neon: Flyway
y psql corren contra el clúster desechable de tests/cluster_desechable.py.
"""

from __future__ import annotations

import re
import secrets
import subprocess
from dataclasses import replace
from pathlib import Path
from typing import Any

import psycopg
from psycopg.conninfo import make_conninfo

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
E = __import__("sys").modules["activacion_de_prueba"]
CARPETA = "specs/018-activacion-por-enlace/aceptacion"
FEATURE = f"{CARPETA}/migracion_y_publicacion.feature"
RAIZ = Path(__file__).resolve().parents[3]
V1_18 = RAIZ / "db" / "migration" / "V1_18__enlace_de_activacion.sql"
ROL_APP = RAIZ / "db" / "plataforma" / "neon" / "crear_rol_app.sql"
PLAN = RAIZ / "specs" / "018-activacion-por-enlace" / "plan.md"
CONSULTAR, ACTIVAR = "acceso.consultar_enlace(text)", "acceso.activar_cuenta(text,text)"


# Escenarios

@scenario(FEATURE, "El clúster desechable aplica V1_18 y las pruebas pasan")
def test_el_cluster_desechable_aplica_v1_18_y_las_pruebas_pasan() -> None:
    """US-173, SC-051."""


@scenario(FEATURE, "V1_18 no cambia ninguna fila existente")
def test_v1_18_no_cambia_ninguna_fila_existente() -> None:
    """US-173, SC-051."""


@scenario(FEATURE, "V1_18 migra una base sin el rol de la aplicación y le da EXECUTE si el rol existe")
def test_v1_18_migra_una_base_sin_el_rol_de_la_aplicacion_y_le_da_execute_si_el() -> None:
    """US-173, SC-051."""


@scenario(FEATURE, "V1_18 revoca el EXECUTE de PUBLIC y Flyway valida las migraciones anteriores")
def test_v1_18_revoca_el_execute_de_public_y_flyway_valida_las_migraciones_ante() -> None:
    """US-173, SC-051."""


@scenario(FEATURE, "El plan fija el orden de publicación")
def test_el_plan_fija_el_orden_de_publicacion() -> None:
    """US-173, SC-051."""


# Pasos propios

def _psql(ctx: Escenario, base: Any, archivo: Path, *variables: str) -> subprocess.CompletedProcess[str]:
    entorno = ctx.plantillas.base_desechable._entorno()
    argumentos = [parte for variable in variables for parte in ("-v", variable)]
    return subprocess.run([entorno.get("PSQL", "psql"), "-X", "-q", "-v", "ON_ERROR_STOP=1", *argumentos, "-d", base.nombre,
                           "-f", str(archivo)], env=entorno, capture_output=True, text=True, check=False, timeout=300)


def _aplicar_v1_18(ctx: Escenario) -> None:
    ctx.extras["migracion"] = _psql(ctx, ctx.api.base, V1_18)


# Escenario 1

@given("un clúster desechable con las migraciones hasta V1_17")
def _cluster_hasta_v1_17(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_18")
    assert ctx.uno("SELECT to_regclass('acceso.enlace_activacion') IS NULL") is True


@when('se corre "db/pruebas/correr_pruebas.sh"')
def _corre_correr_pruebas(ctx: Escenario) -> None:
    # El guion arranca su propio clúster desechable, sin TCP, y nunca toca localhost:5432 ni Neon.
    ctx.extras["corrida"] = subprocess.run(["bash", "db/pruebas/correr_pruebas.sh"], cwd=RAIZ, capture_output=True, text=True,
                                           check=False, timeout=900)


@then('Flyway aplica "V1_18" sin error')
def _aplica_v1_18(ctx: Escenario) -> None:
    # correr_pruebas.sh aplica las V en orden de versión con psql, no con Flyway, que no llega al clúster sin TCP. Lo que se
    # comprueba es que V1_18 corre sin error en las bases de la corrida, y su validación está en el escenario de flyway validate.
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stdout[-2000:] + corrida.stderr[-2000:]
    aplicadas = re.findall(r"^ok (abet_prueba_\w+)\s+V1_18__enlace_de_activacion\.sql$", corrida.stdout, flags=re.M)
    assert len(aplicadas) >= 2 and len(set(aplicadas)) == len(aplicadas), aplicadas


@then(parsers.re(r'acceso\.enlace_activacion existe con "(?P<indice>[a-z_]+)"'))
def _tabla_con_indice(ctx: Escenario, indice: str) -> None:
    base = ctx.plantillas.copia("periodo", ctx.pila)
    with psycopg.connect(base.conexion, autocommit=True) as conexion:
        assert conexion.execute("SELECT to_regclass('acceso.enlace_activacion') IS NOT NULL").fetchone()[0]
        assert conexion.execute("SELECT count(*) FROM pg_indexes WHERE schemaname = 'acceso' AND indexname = %s",
                                (indice,)).fetchone()[0] == 1
        assert conexion.execute("SELECT indexdef FROM pg_indexes WHERE indexname = %s", (indice,)).fetchone()[0] \
            .startswith("CREATE UNIQUE INDEX")


@then(parsers.re(r'las funciones "(?P<primera>[^"]+)" y "(?P<segunda>[^"]+)" existen'))
def _funciones_existen(ctx: Escenario, primera: str, segunda: str) -> None:
    assert {primera, segunda} == {CONSULTAR, ACTIVAR}
    base = ctx.plantillas.copia("periodo", ctx.pila)
    with psycopg.connect(base.conexion, autocommit=True) as conexion:
        for firma in (primera, segunda):
            assert conexion.execute("SELECT to_regprocedure(%s) IS NOT NULL", (firma,)).fetchone()[0], firma


@then('"pruebas.sql" y "probar_rol_app.sql" terminan con el código 0')
def _pruebas_en_cero(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0
    salida = corrida.stdout
    assert "== Aserciones (pruebas/pruebas.sql)" in salida and "== Rol de la aplicación (pruebas/probar_rol_app.sql)" in salida
    assert re.search(r"^\s+ok N12 ", salida, flags=re.M) and re.search(r"^\s+ok N13 ", salida, flags=re.M)
    assert salida.rstrip().splitlines()[-1] == "RESULTADO: todo pasó"


# Escenario 2

@given("una base en V1_17 con una credencial, una sesión y un intento fallido")
def _base_con_filas(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_18")
    correo = "docente410@example.invalid"
    E.cuenta(ctx, correo)
    E.credencial(ctx, correo, E.hc(ctx, "HC1"))
    E.sesiones(ctx, correo)
    ctx.api.dueno.execute("INSERT INTO acceso.intento_fallido (hash_cuenta) VALUES (%s)", (E.hash_de("cuenta de prueba"),))
    ctx.extras["filas"] = _filas_de_acceso(ctx)
    assert all(ctx.extras["filas"].values())


def _filas_de_acceso(ctx: Escenario) -> dict[str, list[tuple[Any, ...]]]:
    return {tabla: ctx.filas(f"SELECT t::text FROM acceso.{tabla} t ORDER BY 1")
            for tabla in ("credencial", "sesion", "intento_fallido")}


@when("se aplica V1_18")
def _se_aplica_v1_18(ctx: Escenario) -> None:
    _aplicar_v1_18(ctx)


@then("las filas de acceso.credencial, acceso.sesion y acceso.intento_fallido son las mismas")
def _filas_iguales(ctx: Escenario) -> None:
    assert ctx.extras["migracion"].returncode == 0, ctx.extras["migracion"].stderr
    assert _filas_de_acceso(ctx) == ctx.extras["filas"]


@then("acceso.enlace_activacion queda con 0 filas")
def _enlaces_en_cero(ctx: Escenario) -> None:
    assert E.contar(ctx, "acceso.enlace_activacion") == 0


# Escenario 3

@given(parsers.re(r'una base en V1_17 sin el rol "abet_app"'))
def _base_sin_rol(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_18_sin_rol")
    assert ctx.uno("SELECT count(*) FROM pg_roles WHERE rolname = 'abet_app'") == 0
    assert ctx.api.base.rol_app is None


@then("la migración termina sin error")
def _migracion_sin_error(ctx: Escenario) -> None:
    corrida = ctx.extras["migracion"]
    assert corrida.returncode == 0, corrida.stderr
    assert ctx.uno("SELECT to_regclass('acceso.enlace_activacion') IS NOT NULL")


@then(parsers.re(r'si el rol "abet_app" se crea después y se corre crear_rol_app\.sql el rol ejecuta las dos funciones nuevas'))
def _rol_creado_despues(ctx: Escenario) -> None:
    # El clúster desechable no crea un rol llamado abet_app, que podría chocar con otras bases en paralelo. crear_rol_app.sql
    # trae el nombre del rol como variable, y con un rol desechable da el mismo EXECUTE que V1_18 da a abet_app.
    rol = f"abet_demo_app_{secrets.token_hex(4)}"
    ctx.pila.callback(ctx.plantillas.base_desechable.borrar, replace(ctx.api.base, rol_app=rol))
    corrida = _psql(ctx, ctx.api.base, ROL_APP, f"rol_app={rol}")
    assert corrida.returncode == 0, corrida.stderr
    with psycopg.connect(make_conninfo(ctx.api.base.conexion, user=rol), autocommit=True) as conexion:
        for firma in (CONSULTAR, ACTIVAR):
            assert conexion.execute("SELECT has_function_privilege(current_user, %s, 'EXECUTE')",
                                    (firma,)).fetchone()[0], firma


# Escenario 4

@when('se aplica V1_18 y se corre "flyway validate"')
def _aplica_y_valida(ctx: Escenario) -> None:
    # Flyway no llega al clúster desechable, que escucha solo en un socket de Unix. Su validación falla cuando cambia el
    # contenido de una migración ya aplicada, así que se comprueba lo mismo contra git: ninguna migración de db/migration
    # difiere de la rama de la que sale este trabajo, y V1_18 es la única nueva.
    ctx.crear_base("antes_de_v1_18")
    _aplicar_v1_18(ctx)
    base = next(ref for ref in ("origin/develop", "develop") if subprocess.run(
        ["git", "rev-parse", "--verify", "-q", ref], cwd=RAIZ, capture_output=True).returncode == 0)
    fusion = subprocess.run(["git", "merge-base", "HEAD", base], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
    ctx.extras["cambios"] = subprocess.run(["git", "diff", "--name-status", fusion, "--", "db/migration"], cwd=RAIZ,
                                           capture_output=True, text=True, check=True).stdout.splitlines()


@then("PUBLIC no ejecuta ninguna de las dos funciones")
def _public_sin_execute(ctx: Escenario) -> None:
    assert ctx.extras["migracion"].returncode == 0, ctx.extras["migracion"].stderr
    for firma in (CONSULTAR, ACTIVAR):
        assert ctx.uno("SELECT has_function_privilege('public', %s, 'EXECUTE')", firma) is False, firma


@then("la validación no encuentra un cambio en una migración ya aplicada")
def _sin_cambios_en_migraciones(ctx: Escenario) -> None:
    # Una migración repetible (R__) no figura en la validación de Flyway: se vuelve a aplicar cuando cambia su contenido
    # (la vista del R-17 cambia con la spec 023, T411). Una versionada modificada sí rompe la validación.
    modificadas = [linea for linea in ctx.extras["cambios"]
                   if not linea.startswith("A\t") and not linea.split("\t")[-1].rsplit("/", 1)[-1].startswith("R__")]
    assert modificadas == [], modificadas


# Escenario 5

def _seccion_del_plan() -> list[str]:
    texto = PLAN.read_text(encoding="utf-8")
    coincidencia = re.search(r"^## Orden de publicación\n(.*?)(?=^## )", texto, flags=re.M | re.S)
    assert coincidencia is not None, "plan.md no trae la sección «Orden de publicación»"
    return coincidencia.group(1).splitlines()


@when('se lee la sección "Orden de publicación" de specs/018-activacion-por-enlace/plan.md')
def _lee_el_orden(ctx: Escenario) -> None:
    ctx.extras["seccion"] = _seccion_del_plan()


@then(parsers.re(r"lista en este orden V1_18 en develop, Back en develop, Front en develop, humo local, V1_18 en la rama "
                 r"principal, Back en Production, Front en Production y generar_enlaces\.py en la rama principal"))
def _lista_en_orden(ctx: Escenario) -> None:
    pasos = [re.sub(r"^\d+\.\s+", "", linea) for linea in ctx.extras["seccion"] if re.match(r"\d+\.\s", linea)]
    esperados = [r"^V1_18 .*en develop", r"^El Back en develop", r"^El Front en develop", r"^El humo local",
                 r"^V1_18 .*en la rama principal", r"^El Back en Production", r"^El Front en Production",
                 r"generar_enlaces\.py.*--rama principal"]
    posiciones = []
    for patron in esperados:
        coincidencias = [i for i, paso in enumerate(pasos) if re.search(patron, paso)]
        assert coincidencias, f"el plan no trae el paso {patron}"
        posiciones.append(coincidencias[0])
    assert posiciones == sorted(posiciones) and len(set(posiciones)) == len(posiciones), posiciones


@then("dice que el Front no sale a Production antes que el Back")
def _front_despues_del_back(ctx: Escenario) -> None:
    assert "El Front no sale a Production antes que el Back." in "\n".join(ctx.extras["seccion"])
