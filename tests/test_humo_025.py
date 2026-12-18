"""Pruebas del humo y de la medición de la spec 025 (T633 de specs/025-mi-siguiente-paso/tasks.md, FR-298, SC-158 y SC-159).

scripts/api_local.sh --humo-025 corre db/datos/humo_022_inventado.sql y después db/datos/humo_025_inventado.sql, que deja las
cuentas de los cinco perfiles de la medición de la maqueta V7. Aquí se prueban la siembra sobre el clúster desechable de
tests/conftest.py, con las mismas funciones de app/permisos.py que usan las rutas 2 y 4, y el modo de api_local.sh, sin
levantar la API. Cada prueba cubre lo que debe pasar y lo que no debe pasar (AGENTS.md, regla 8). Lo esperado está escrito a
mano desde la cabecera de la siembra y la convención de spec.md, y no sale de la siembra.
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

from app import permisos

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "db" / "datos"
VARIAS = DATOS / "varias_secciones_2026_2_inventado.sql"
HUMO_022 = DATOS / "humo_022_inventado.sql"
SEMILLA = DATOS / "humo_025_inventado.sql"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
API_LOCAL = RAIZ / "scripts" / "api_local.sh"
PERIODO = "2026-2"

# Los cinco perfiles de prototipos_navegacion/comun/datos.js y persona_director.js, con su cuenta del humo. Cada cuenta lleva
# (rol, tipo de alcance, carreras, asignaturas del alcance, cursos que coordina en 2026-2, secciones que dicta).
PERFILES = {
    "profesor": ("profesor.901@example.invalid", "PROFESOR", "SECCIONES", (), (), [],
                 [("999001", "901"), ("999003", "901")]),
    "prof_coord": ("coordinacion.curso@example.invalid", "COORDINADOR", "CURSO", (), ("999001", "999002"),
                   ["999001", "999002"], [("999001", "902")]),
    "coord_curso": ("coordinacion.otra@example.invalid", "COORDINADOR", "CURSO", (), ("999003",), ["999003"], []),
    "coord_carrera": ("direccion.amb@example.invalid", "COORDINADOR", "CARRERA", ("AMB",), (), [], []),
    "dir_doble": ("direccion.doble@example.invalid", "COORDINADOR", "CARRERA", ("AMB",), ("999004",), ["999004"],
                  [("999004", "901")]),
}
CUENTAS_NUEVAS = ["coordinacion.otra@example.invalid", "direccion.doble@example.invalid"]
USUARIOS_DEL_HUMO_025 = ["docente410@example.invalid", "docente.varias@example.invalid", "coordinacion@example.invalid",
                         "profesor.901@example.invalid", "profesor.902@example.invalid", "profesor.999002@example.invalid",
                         "coordinacion.curso@example.invalid", "direccion.amb@example.invalid", *CUENTAS_NUEVAS]


@pytest.fixture(scope="module")
def base(base_desechable: ModuleType) -> Iterator[Any]:
    """Base desechable con la guardia, los datos de 2026-2, los del profesor con varias secciones y las siembras 022 y 025."""
    with base_desechable.abierta(guardia=True, despues=[VARIAS, HUMO_022, SEMILLA]) as abierta:
        yield abierta


def _consulta(base: Any, texto: str, *parametros: object) -> list[tuple[Any, ...]]:
    with psycopg.connect(base.conexion, autocommit=True) as conexion:
        return conexion.execute(texto, parametros).fetchall()


def _dicta(base: Any, correo: str) -> list[tuple[str, str]]:
    return [tuple(fila) for fila in _consulta(  # type: ignore[misc]
        base, "SELECT a.codigo, s.numero FROM acceso.docente_seccion d JOIN acceso.usuario_autorizado u USING (usuario_id)"
              " JOIN abet.seccion s USING (seccion_id) JOIN abet.asignatura a USING (asignatura_id)"
              " JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id WHERE u.correo = %s AND pe.codigo = %s ORDER BY 1, 2",
        correo, PERIODO)]


# La siembra sobre el clúster desechable

@pytest.mark.parametrize("perfil", sorted(PERFILES))
def test_cada_perfil_de_la_medicion_tiene_su_rol_su_alcance_sus_cursos_y_sus_secciones(base: Any, perfil: str) -> None:
    correo, rol, tipo, carreras, asignaturas, coordina, dicta = PERFILES[perfil]
    [(usuario_id, rol_real, activo)] = _consulta(base, "SELECT usuario_id, rol, activo FROM acceso.usuario_autorizado"
                                                       " WHERE correo = %s", correo)
    assert (rol_real, activo) == (rol, True), perfil
    with psycopg.connect(base.conexion) as conexion:
        assert permisos.alcance_de(conexion, usuario_id) == permisos.Alcance(tipo, carreras, asignaturas), perfil
        assert permisos.cursos_que_coordina(conexion, usuario_id, PERIODO) == coordina, perfil
        # La lista de la ruta 2 es la de los cursos donde la coordinación analiza, y en ningún otro.
        for curso in ("999001", "999002", "999003", "999004"):
            assert permisos.puede_analizar_curso(conexion, usuario_id, PERIODO, curso) is (curso in coordina), (perfil, curso)
    assert _dicta(base, correo) == dicta, perfil


def test_la_coordinacion_dicta_la_902_en_lugar_de_profesor_902_y_ninguna_seccion_queda_con_dos_profesores(base: Any) -> None:
    assert _dicta(base, "profesor.902@example.invalid") == []
    filas = _consulta(base, "SELECT a.codigo, s.numero, count(*) FROM acceso.docente_seccion d JOIN abet.seccion s USING (seccion_id)"
                            " JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo IN ('999001', '999002', '999003', '999004')"
                            " GROUP BY 1, 2 ORDER BY 1, 2")
    assert filas == [("999001", "901", 1), ("999001", "902", 1), ("999002", "901", 1), ("999003", "901", 1), ("999004", "901", 1)]


def test_cada_curso_tiene_una_sola_coordinacion_y_los_cursos_nuevos_miden_el_pi_5_1_sin_cargas(base: Any) -> None:
    coordinaciones = _consulta(base, "SELECT a.codigo, count(*) FROM acceso.coordinacion_alcance ca JOIN abet.asignatura a"
                                     " USING (asignatura_id) WHERE a.codigo IN ('999001', '999002', '999003', '999004')"
                                     " GROUP BY 1 ORDER BY 1")
    assert coordinaciones == [("999001", 1), ("999002", 1), ("999003", 1), ("999004", 1)]
    plan = _consulta(base, "SELECT a.codigo, c.codigo, p.codigo FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                           " JOIN abet.carrera c USING (carrera_id) JOIN abet.pi p USING (pi_id) WHERE a.codigo IN ('999003', '999004')"
                           " ORDER BY 1")
    assert plan == [("999003", "AMB", "5.1"), ("999004", "AMB", "5.1")]
    secciones = _consulta(base, "SELECT a.codigo, s.numero, s.curso_blackboard FROM abet.seccion s JOIN abet.asignatura a"
                                " USING (asignatura_id) WHERE a.codigo IN ('999003', '999004') ORDER BY 1, 2")
    assert secciones == [("999003", "901", "SINTETICO_20262_999003_901"), ("999004", "901", "SINTETICO_20262_999004_901")]
    assert _consulta(base, "SELECT count(*) FROM abet.carga") == [(0,)]


def test_las_cuentas_nuevas_no_traen_nombre_y_son_de_example_invalid(base: Any) -> None:
    filas = _consulta(base, "SELECT correo, nombre FROM acceso.usuario_autorizado WHERE correo = ANY(%s) ORDER BY 1", CUENTAS_NUEVAS)
    assert filas == [(correo, None) for correo in CUENTAS_NUEVAS]
    texto = SEMILLA.read_text(encoding="utf-8")
    assert set(re.findall(r"[\w.]+@[\w.]+", texto)) <= {f"{c}" for c in USUARIOS_DEL_HUMO_025}
    assert all(correo.endswith("@example.invalid") for correo in re.findall(r"[\w.]+@[\w.]+", texto))
    # Sin la columna nombre, la siembra queda fuera de la revisión de nombres de tests/test_humo_022.py y de la spec 010.
    assert "INSERT INTO acceso.usuario_autorizado (correo, rol, nombre)" not in texto


def test_las_consultas_de_control_siguen_en_cero_con_la_siembra(base_desechable: ModuleType, base: Any) -> None:
    salida = base_desechable._psql(base.nombre, "-f", str(CONTROLES))
    assert "RESULTADO: Q01 a Q14, Q16 a Q24, Q26 y Q27 devuelven 0 filas." in salida.splitlines()


def test_la_siembra_se_puede_repetir_sin_duplicar_nada(base_desechable: ModuleType, base: Any) -> None:
    conteo = ("SELECT (SELECT count(*) FROM abet.seccion), (SELECT count(*) FROM acceso.usuario_autorizado),"
              " (SELECT count(*) FROM abet.plan_medicion), (SELECT count(*) FROM acceso.docente_seccion),"
              " (SELECT count(*) FROM acceso.coordinacion_alcance)")
    antes = _consulta(base, conteo)
    base_desechable._psql(base.nombre, "-f", str(SEMILLA))
    assert _consulta(base, conteo) == antes


@pytest.mark.parametrize(("cambio", "mensaje"), [
    ("UPDATE abet.asignatura SET nombre = 'Otro nombre' WHERE codigo = '999004'", "asignaturas"),
    ("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = 'direccion.doble@example.invalid'", "cuentas nuevas"),
    ("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) SELECT u.usuario_id, s.seccion_id"
     " FROM acceso.usuario_autorizado u, abet.seccion s WHERE u.correo = 'profesor.902@example.invalid'"
     " AND s.curso_blackboard = 'SINTETICO_20262_999003_901'", "profesores"),
    ("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id) SELECT u.usuario_id, c.carrera_id"
     " FROM acceso.usuario_autorizado u, abet.carrera c WHERE u.correo = 'coordinacion.otra@example.invalid'"
     " AND c.codigo = 'AMB'", "alcance"),
    # Una carga rechazada también cuenta: las dos secciones nuevas nacen sin ninguna, en ningún estado.
    ("WITH a AS (INSERT INTO abet.archivo_origen (sha256, nombre_archivo, filas_de_datos) VALUES (repeat('a', 64), 'humo.xls', 1)"
     " RETURNING archivo_id, filas_de_datos)"
     " INSERT INTO abet.carga (seccion_id, archivo_id, filas_de_datos, carrera_id, conjunto_reglas_id, estado, programa_version,"
     " filas_leidas, filas_rechazadas, terminada_en)"
     " SELECT s.seccion_id, a.archivo_id, a.filas_de_datos, c.carrera_id, cr.conjunto_reglas_id, 'RECHAZADA', 'prueba', 1, 1, now()"
     " FROM a, abet.seccion s, abet.carrera c JOIN abet.conjunto_reglas cr ON cr.carrera_id = c.carrera_id"
     " AND cr.version = 'R-HUMO-022' WHERE s.curso_blackboard = 'SINTETICO_20262_999004_901' AND c.codigo = 'AMB'",
     "ya tienen cargas"),
])
def test_la_comprobacion_final_detiene_la_siembra_si_una_fila_no_es_la_que_espera(
        base_desechable: ModuleType, crear_base_demo: Any, cambio: str, mensaje: str) -> None:
    otra = crear_base_demo(guardia=True, despues=[VARIAS, HUMO_022, SEMILLA])
    base_desechable._psql(otra.nombre, "-c", cambio)
    with pytest.raises(base_desechable.ErrorDeBase, match=mensaje):
        base_desechable._psql(otra.nombre, "-f", str(SEMILLA))


def test_la_siembra_exige_la_del_humo_022_y_esa_ya_no_se_repite_despues(
        base_desechable: ModuleType, crear_base_demo: Any) -> None:
    sin_humo_022 = crear_base_demo(guardia=True, despues=[VARIAS])
    with pytest.raises(base_desechable.ErrorDeBase, match="humo_022_inventado"):
        base_desechable._psql(sin_humo_022.nombre, "-f", str(SEMILLA))
    con_las_dos = crear_base_demo(guardia=True, despues=[VARIAS, HUMO_022, SEMILLA])
    with pytest.raises(base_desechable.ErrorDeBase, match="profesores de las secciones"):
        base_desechable._psql(con_las_dos.nombre, "-f", str(HUMO_022))


def test_las_cuentas_y_el_curso_de_la_coordinacion_que_no_dicta_son_los_de_mundo_022() -> None:
    texto = (RAIZ / "tests" / "cargas_de_prueba.py").read_text(encoding="utf-8")
    assert 'COORD_OTRA_022 = "coordinacion.otra@example.invalid"' in texto
    assert '("999003", "Otro curso de prueba")' in texto
    assert 'cuenta_coordinador(d, COORD_OTRA_022, asignatura="999003")' in texto


# api_local.sh

def _correr(*argumentos: str, seco: bool = False) -> tuple[int, str, str]:
    entorno = {**os.environ, **({"ABET_API_LOCAL_SECO": "1"} if seco else {})}
    # Grupo propio: si el modo seco faltara, el guion armaría un clúster y una API, y el grupo entero se mata al vencer el plazo.
    proceso = subprocess.Popen(["bash", str(API_LOCAL), *argumentos], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               cwd=RAIZ, env=entorno, start_new_session=True)
    try:
        salida, error = proceso.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        os.killpg(proceso.pid, signal.SIGTERM)
        proceso.communicate()
        pytest.fail("api_local.sh no salió: armó un clúster")
    return proceso.returncode, salida, error


def _impreso(salida: str) -> dict[str, str]:
    return dict(linea.split("=", 1) for linea in salida.splitlines() if linea.startswith(("CONJUNTO=", "USUARIOS=")))


@pytest.mark.parametrize("argumentos", [("--humo-025",), ("--humo-025", "--sin-https", "--puerto", "8011")])
def test_el_modo_seco_de_humo_025_da_el_conjunto_del_humo_y_las_cuentas_de_los_cinco_perfiles(argumentos: tuple[str, ...]) -> None:
    codigo, salida, error = _correr(*argumentos, seco=True)
    assert codigo == 0, error
    impreso = _impreso(salida)
    assert impreso["CONJUNTO"] == "R-HUMO-022" and impreso["USUARIOS"].split() == USUARIOS_DEL_HUMO_025
    assert {correo for correo, *_ in PERFILES.values()} <= set(impreso["USUARIOS"].split())
    assert "ok migraciones" not in salida


@pytest.mark.parametrize("argumentos", [(), ("--quimica",), ("--humo-022",), ("--humo-024",)])
def test_sin_humo_025_el_modo_seco_no_trae_las_cuentas_nuevas(argumentos: tuple[str, ...]) -> None:
    codigo, salida, _ = _correr(*argumentos, seco=True)
    assert codigo == 0
    assert not set(CUENTAS_NUEVAS) & set(_impreso(salida)["USUARIOS"].split())


@pytest.mark.parametrize("otro", ["--quimica", "--humo-022", "--humo-024"])
def test_humo_025_se_excluye_con_los_otros_modos_con_salida_2_y_sin_armar_nada(otro: str) -> None:
    for orden in ((otro, "--humo-025"), ("--humo-025", otro)):
        codigo, salida, error = _correr(*orden)
        assert codigo == 2 and "--humo-025" in error and "excluyen" in error
        assert "API en http" not in salida and "ok migraciones" not in salida


@pytest.mark.parametrize(("argumentos", "siembras"), [
    (("--humo-025",), ["humo_022_inventado.sql", "humo_025_inventado.sql"]),
    (("--humo-022",), ["humo_022_inventado.sql"]),
    ((), []), (("--quimica",), []), (("--humo-024",), []),
])
def test_el_modo_seco_imprime_las_siembras_en_el_orden_en_que_corren(argumentos: tuple[str, ...], siembras: list[str]) -> None:
    codigo, salida, error = _correr(*argumentos, seco=True)
    assert codigo == 0, error
    impresas = [linea.split("=", 1)[1].split() for linea in salida.splitlines() if linea.startswith("SIEMBRAS=")]
    assert impresas == [siembras]


def test_con_humo_025_el_guion_siembra_solo_desde_el_arreglo_y_el_uso_nombra_el_modo() -> None:
    texto = API_LOCAL.read_text(encoding="utf-8")
    # Las dos siembras pasan por el arreglo que imprime el modo seco, y ninguna línea las corre por su nombre.
    assert 'for siembra in "${SIEMBRAS[@]}"; do' in texto and 'psql_bd -f "$RAIZ/db/datos/$siembra"' in texto
    assert 'db/datos/humo_022_inventado.sql"' not in texto and 'db/datos/humo_025_inventado.sql"' not in texto
    codigo, _, error = _correr("--humo-026")
    assert codigo == 2 and "Opción desconocida --humo-026" in error and "[--humo-025]" in error
