"""Pasos de cursos_listos.feature (US-117 de la spec 013, FR-010), con pytest-bdd en español (T022).

El .feature manda. La consulta db/plataforma/neon/cursos_listos_prueba.sql corre con psql 18 del clúster desechable, con
-X -v ON_ERROR_STOP=1 y la salida sin alinear, por el dueño de la copia del escenario o, en el escenario de solo
lectura, por abet_respaldo con default_transaction_read_only, nunca en localhost:5432 ni en Neon. Los Antecedentes y los
pasos de esta historia viven en este módulo, y los datos son inventados: los correos terminan en @example.invalid, los
nombres no llevan cifras y el hash de la contraseña es una cadena Argon2id de forma válida, sin clave detrás.

Las pruebas simples del final cubren los faltantes que el .feature no nombra (SIN_PROFESOR, SIN_NOMBRE y
SIN_DESCRIPCION), el orden de los faltantes y las cuentas que no cuentan como profesor.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/013-prueba-ambiental-2026-2/aceptacion/cursos_listos.feature"
CONSULTA = RAIZ / "db" / "plataforma" / "neon" / "cursos_listos_prueba.sql"
ROLES_DE_LECTURA = RAIZ / "db" / "plataforma" / "neon" / "crear_roles_lectura.sql"
FILA = re.compile(r"(?P<asignatura>[0-9]{6})\|(?P<seccion>[0-9]*)\|(?P<estado>[A-Z_]+)")
HASH_INVENTADO = "$argon2id$v=19$m=65536,t=3,p=4$c2FsdEludmVudGFkYQ$aGFzaEludmVudGFkb1NpbkNsYXZl"
DESCRIPCION = "Texto de prueba del instrumento"
CUATRO_CURSOS = ("450001", "450003", "450004", "450046")
NOMBRES = {"450001": "Profesor Inventado Alfa", "450003": "Profesor Inventado Beta", "450004": "Profesor Inventado Gamma",
           "450005": "Profesor Inventado Delta"}


@scenario(FEATURE, "Cada curso trae LISTO o su primer faltante")
def test_cada_curso_trae_listo_o_su_primer_faltante() -> None:
    """US-117, escenario 1."""


@scenario(FEATURE, "La salida no trae datos de personas")
def test_la_salida_no_trae_datos_de_personas() -> None:
    """US-117, escenario 2."""


@scenario(FEATURE, "La consulta corre en solo lectura")
def test_la_consulta_corre_en_solo_lectura() -> None:
    """US-117, escenario 3."""


# Siembra de un curso con la conexión del dueño de la copia

def _numero(asignatura: str) -> str:
    """Número de sección inventado de un curso: 450001 es la 401, 450003 la 403 y así."""
    return f"4{asignatura[-2:]}"


def _correo(asignatura: str, sufijo: str = "") -> str:
    return f"profesor{asignatura}{sufijo}@example.invalid"


def sembrar_curso(ctx: Escenario, asignatura: str, *, seccion: bool = True, profesor: str = "activo", nombre: bool = True,
                  clave: bool = True, plan: bool = True, descripcion: bool = True) -> None:
    """Curso de 2026-2 con lo que pide cada argumento. profesor es «activo», «inactivo», «coordinador», «coordinador_con_alcance» o «ninguno». Un «coordinador» dicta la sección
    sin alcance sobre ella, y uno «coordinador_con_alcance» la dicta con el alcance de esa asignatura en 2026-2 (J-51 ligera,
    spec 016)."""
    dueno = ctx.api.dueno
    if seccion:
        dueno.execute("INSERT INTO abet.seccion (periodo_id, asignatura_id, numero) SELECT pe.periodo_id,"
                      " a.asignatura_id, %s FROM abet.periodo pe, abet.asignatura a WHERE pe.codigo = '2026-2'"
                      " AND a.codigo = %s", (_numero(asignatura), asignatura))
    if plan:
        # Una sola fila de plan, con el primer PI de un SO que la asignatura tributa, y con su descripción o sin ella.
        dueno.execute(
            "INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id,"
            " instrumento_id, descripcion_instrumento) SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id,"
            " cv.catalogo_version_id, p.so_id, p.pi_id, aso.instrumento_id, %s FROM abet.periodo pe"
            " JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026' JOIN abet.asignatura a ON a.codigo = %s"
            " JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id"
            " AND aso.asignatura_id = a.asignatura_id JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id"
            " AND p.so_id = aso.so_id WHERE pe.codigo = '2026-2' ORDER BY p.codigo LIMIT 1",
            (DESCRIPCION if descripcion else None, asignatura))
        assert ctx.uno("SELECT count(*) FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                       " WHERE a.codigo = %s", asignatura) == 1, f"el catálogo no admite un plan para {asignatura}"
    if profesor == "ninguno" or not seccion:
        return
    coordinador = profesor in ("coordinador", "coordinador_con_alcance")
    rol, activo = ("COORDINADOR", True) if coordinador else ("PROFESOR", profesor != "inactivo")
    dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo, nombre) VALUES (%s, %s, %s, %s)",
                  (_correo(asignatura), rol, activo, NOMBRES[asignatura] if nombre else None))
    dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) SELECT u.usuario_id, s.seccion_id"
                  " FROM acceso.usuario_autorizado u, abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                  " WHERE u.correo = %s AND a.codigo = %s AND s.numero = %s",
                  (_correo(asignatura), asignatura, _numero(asignatura)))
    if profesor == "coordinador_con_alcance":
        dueno.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
                      " SELECT u.usuario_id, a.asignatura_id, pe.periodo_id FROM acceso.usuario_autorizado u,"
                      " abet.asignatura a, abet.periodo pe WHERE u.correo = %s AND a.codigo = %s AND pe.codigo = '2026-2'",
                      (_correo(asignatura), asignatura))
    if clave:
        dueno.execute("INSERT INTO acceso.credencial (usuario_id, hash_clave) SELECT usuario_id, %s"
                      " FROM acceso.usuario_autorizado WHERE correo = %s", (HASH_INVENTADO, _correo(asignatura)))


def sembrar_los_cuatro(ctx: Escenario) -> None:
    sembrar_curso(ctx, "450001")
    sembrar_curso(ctx, "450003", plan=False)
    sembrar_curso(ctx, "450004", clave=False)
    sembrar_curso(ctx, "450046", seccion=False, plan=False)


# Corrida de la consulta

def _entorno(ctx: Escenario, **cambios: str) -> dict[str, str]:
    return {**ctx.plantillas.base_desechable._entorno(), "PGDATABASE": ctx.api.base.nombre, **cambios}


def correr(ctx: Escenario, periodo: str = "2026-2", cursos: tuple[str, ...] = CUATRO_CURSOS,
           **entorno: str) -> subprocess.CompletedProcess[str]:
    """La consulta con psql sin alinear, como en el Windows de Jefferson, y su salida guardada en el escenario."""
    orden = ["psql", "-X", "-A", "-t", "-F", "|", "-v", "ON_ERROR_STOP=1", "-v", f"periodo={periodo}",
             "-v", f"asignaturas={','.join(cursos)}", "-f", str(CONSULTA)]
    ctx.extras["conteos_117"] = ctx.conteos()
    corrida = subprocess.run(orden, env=_entorno(ctx, **entorno), capture_output=True, text=True, encoding="utf-8",
                             check=False, timeout=60)
    ctx.extras["consulta_117"] = corrida
    return corrida


def estados(corrida: subprocess.CompletedProcess[str]) -> list[tuple[str, str, str]]:
    assert corrida.returncode == 0, corrida.stderr
    return [(m["asignatura"], m["seccion"], m["estado"]) for linea in corrida.stdout.splitlines()
            if (m := FILA.fullmatch(linea))]


def _estado_de(ctx: Escenario, asignatura: str) -> str:
    [(_, _, estado)] = [fila for fila in estados(ctx.extras["consulta_117"]) if fila[0] == asignatura]
    return estado


def crear_roles_de_lectura(ctx: Escenario) -> None:
    """Rol abet_respaldo con crear_roles_lectura.sql en la copia del escenario, como en las pruebas del conciliador."""
    corrida = subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", str(ROLES_DE_LECTURA)],
                             env=_entorno(ctx), capture_output=True, text=True, check=False)
    assert corrida.returncode == 0, corrida.stderr


# Dado

@given(parsers.re(r"una base desechable con la vigencia AMB-2026 en 2026-2"))
def _base(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    assert ctx.filas("SELECT cv.codigo FROM abet.catalogo_vigencia v JOIN abet.catalogo_version cv"
                     " USING (catalogo_version_id) JOIN abet.periodo pe ON pe.periodo_id = v.periodo_id"
                     " WHERE pe.codigo = '2026-2'") == [("AMB-2026",)]


@given(parsers.re(r"(?P<asignatura>[0-9]{6}) con sección, profesor con nombre y contraseña, y plan con descripción"))
def _completo(ctx: Escenario, asignatura: str) -> None:
    sembrar_curso(ctx, asignatura)


@given(parsers.re(r"(?P<asignatura>[0-9]{6}) con sección y profesor con contraseña y sin plan"))
def _sin_plan(ctx: Escenario, asignatura: str) -> None:
    sembrar_curso(ctx, asignatura, plan=False)


@given(parsers.re(r"(?P<asignatura>[0-9]{6}) con sección, plan y profesor sin contraseña"))
def _sin_contrasena(ctx: Escenario, asignatura: str) -> None:
    sembrar_curso(ctx, asignatura, clave=False)


@given(parsers.re(r"(?P<asignatura>[0-9]{6}) sin sección en 2026-2"))
def _sin_seccion(ctx: Escenario, asignatura: str) -> None:
    sembrar_curso(ctx, asignatura, seccion=False, plan=False)
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                   " WHERE a.codigo = %s", asignatura) == 0


@given("los cursos del escenario anterior")
def _los_cursos_anteriores(ctx: Escenario) -> None:
    sembrar_los_cuatro(ctx)


# Cuando

@when("corre la consulta con el periodo 2026-2 y esos cuatro cursos")
def _corre_con_los_cuatro(ctx: Escenario) -> None:
    correr(ctx)


@when("corre la consulta")
def _corre(ctx: Escenario) -> None:
    correr(ctx)


@when("corre la consulta en una sesión con default_transaction_read_only")
def _corre_en_solo_lectura(ctx: Escenario) -> None:
    # abet_respaldo, el rol de lectura del respaldo, entra además con la sesión en solo lectura desde el cliente.
    sembrar_los_cuatro(ctx)
    crear_roles_de_lectura(ctx)
    correr(ctx, PGUSER="abet_respaldo", PGOPTIONS="-c default_transaction_read_only=on")


# Entonces

@then(parsers.re(r"(?P<asignatura>[0-9]{6}) da (?P<estado>[A-Z_]+)"))
def _da(ctx: Escenario, asignatura: str, estado: str) -> None:
    assert _estado_de(ctx, asignatura) == estado, ctx.extras["consulta_117"].stdout


@then("la salida no trae correos, nombres ni números de ocho cifras")
def _sin_datos_de_personas(ctx: Escenario) -> None:
    corrida = ctx.extras["consulta_117"]
    assert corrida.returncode == 0, corrida.stderr
    salida = corrida.stdout + corrida.stderr
    assert len(estados(corrida)) == 4, corrida.stdout
    assert "@" not in salida and "example.invalid" not in salida
    assert not re.search(r"[0-9]{8}", salida)
    assert not any(nombre.split()[-1] in salida for nombre in NOMBRES.values()), "la salida repite un nombre"
    assert HASH_INVENTADO not in salida and "argon2" not in salida


@then("termina sin error")
def _termina_sin_error(ctx: Escenario) -> None:
    corrida = ctx.extras["consulta_117"]
    assert corrida.returncode == 0, corrida.stderr
    assert [(a, e) for a, _, e in estados(corrida)] == [("450001", "LISTO"), ("450003", "SIN_PLAN"),
                                                         ("450004", "SIN_CONTRASENA"), ("450046", "SIN_SECCION")]
    # Una consulta de solo lectura no cambia ninguna tabla.
    assert ctx.conteos() == ctx.extras["conteos_117"]


# Pruebas simples. Lo que el .feature no nombra

@pytest.mark.parametrize(("opciones", "esperado"), [
    pytest.param({"seccion": False, "plan": False}, "SIN_SECCION", id="sin_seccion"),
    pytest.param({"profesor": "ninguno"}, "SIN_PROFESOR", id="sin_profesor"),
    pytest.param({"profesor": "inactivo"}, "SIN_PROFESOR", id="profesor_inactivo_no_cuenta"),
    # J-51 ligera (spec 016): la coordinación que dicta cuenta como docente solo con la sección dentro de su alcance.
    pytest.param({"profesor": "coordinador_con_alcance"}, "LISTO", id="coordinador_dentro_del_alcance_es_docente"),
    pytest.param({"profesor": "coordinador"}, "SIN_PROFESOR", id="coordinador_fuera_del_alcance_no_es_docente"),
    pytest.param({"profesor": "coordinador_con_alcance", "nombre": False}, "SIN_NOMBRE", id="coordinador_dentro_sin_nombre"),
    pytest.param({"nombre": False}, "SIN_NOMBRE", id="sin_nombre"),
    pytest.param({"clave": False}, "SIN_CONTRASENA", id="sin_contrasena"),
    pytest.param({"plan": False}, "SIN_PLAN", id="sin_plan"),
    pytest.param({"descripcion": False}, "SIN_DESCRIPCION", id="sin_descripcion"),
    # El primer faltante manda, en el orden de US-117.
    pytest.param({"profesor": "ninguno", "plan": False}, "SIN_PROFESOR", id="orden_profesor_antes_que_plan"),
    pytest.param({"nombre": False, "clave": False}, "SIN_NOMBRE", id="orden_nombre_antes_que_contrasena"),
    pytest.param({"clave": False, "plan": False}, "SIN_CONTRASENA", id="orden_contrasena_antes_que_plan"),
    pytest.param({}, "LISTO", id="completo"),
])
def test_un_curso_da_su_primer_faltante(ctx: Escenario, opciones: dict[str, Any], esperado: str) -> None:
    ctx.crear_base("periodo")
    sembrar_curso(ctx, "450001", **opciones)
    corrida = correr(ctx, cursos=("450001",))
    assert estados(corrida) == [("450001", "" if esperado == "SIN_SECCION" else "401", esperado)], corrida.stdout


def test_un_curso_con_dos_secciones_da_una_fila_por_seccion(ctx: Escenario) -> None:
    """La sección 405 de 450005 está completa y la 402 queda sin profesor, así que cada una trae su propio estado."""
    ctx.crear_base("periodo")
    sembrar_curso(ctx, "450005")
    ctx.api.dueno.execute("INSERT INTO abet.seccion (periodo_id, asignatura_id, numero) SELECT pe.periodo_id,"
                          " a.asignatura_id, '402' FROM abet.periodo pe, abet.asignatura a"
                          " WHERE pe.codigo = '2026-2' AND a.codigo = '450005'")
    estados_de_la_corrida = estados(correr(ctx, cursos=("450005",)))
    assert estados_de_la_corrida == [("450005", "402", "SIN_PROFESOR"), ("450005", "405", "LISTO")]


def test_sin_las_variables_la_consulta_se_detiene_antes_de_consultar(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    for faltantes in (["-v", "asignaturas=450001"], ["-v", "periodo=2026-2"], []):
        corrida = subprocess.run(["psql", "-X", "-A", "-t", "-v", "ON_ERROR_STOP=1", *faltantes, "-f", str(CONSULTA)],
                                 env=_entorno(ctx), capture_output=True, text=True, check=False, timeout=60)
        assert corrida.returncode != 0
        assert not FILA.search(corrida.stdout)


def test_la_consulta_no_nombra_sentencias_que_escriben() -> None:
    """Las pruebas de sql_lectura rechazan un archivo que nombra una sentencia de escritura, ni en comentarios."""
    texto = CONSULTA.read_text(encoding="utf-8").upper()
    for palabra in ("INSERT", "UPDATE", "DELETE", "TRUNCATE", "DROP", "ALTER", "CREATE", "GRANT", "COPY"):
        assert not re.search(rf"\b{palabra}\b", texto), palabra
    assert "SET DEFAULT_TRANSACTION_READ_ONLY = ON;" in texto
    assert texto.index("SET DEFAULT_TRANSACTION_READ_ONLY") < texto.index("\nSELECT")


def test_un_periodo_que_no_existe_detiene_la_consulta(ctx: Escenario) -> None:
    # Revisión de la spec 013. Sin esta parada, un periodo mal escrito daría SIN_SECCION en todos los cursos.
    ctx.crear_base("periodo")
    corrida = correr(ctx, periodo="2099-9")
    assert corrida.returncode != 0
    assert "El periodo no existe" in corrida.stdout + corrida.stderr
    assert not FILA.search(corrida.stdout)
