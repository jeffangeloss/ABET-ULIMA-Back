"""Pruebas de los datos de Ambiental de US-106 y de la ejecución de la semilla (FR-012)."""

from __future__ import annotations

import importlib.util
import sys
from contextlib import ExitStack
from pathlib import Path
from types import ModuleType

import psycopg
import pytest
from psycopg import sql

DATOS = Path(__file__).resolve().parents[1] / "db" / "datos"
SEMILLA = DATOS / "competencias_ambiental_inventado.sql"
VARIAS = DATOS / "varias_secciones_2026_2_inventado.sql"


def _api_de_prueba() -> ModuleType:
    nombre = "api_de_prueba"
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


def _filas_sembradas(conexion: psycopg.Connection) -> dict:
    tablas = {"abet": ("periodo", "catalogo_vigencia", "plan_medicion", "seccion"),
              "acceso": ("usuario_autorizado", "docente_seccion", "coordinacion_alcance")}
    return {
        (esquema, tabla): conexion.execute(sql.SQL("SELECT to_jsonb(t) FROM {} AS t ORDER BY 1").format(
            sql.Identifier(esquema, tabla),
        )).fetchall()
        for esquema, nombres in tablas.items() for tabla in nombres
    }


def test_la_semilla_declara_la_ficcion_del_catalogo_de_ambiental() -> None:
    """La vigencia de AMB-2026 en 2024-2 queda declarada como ficción del catálogo (J-75)."""
    cabecera, _, _ = SEMILLA.read_text(encoding="utf-8").partition("\\set")
    assert all(texto in cabecera for texto in ("ficción del catálogo", "AMB-2026", "2024-2", "J-75"))


@pytest.mark.base
def test_la_semilla_de_ambiental_respeta_el_so_de_cada_asignatura(base_desechable: ModuleType) -> None:
    """La semilla de Ambiental respeta el SO de cada asignatura"""
    with base_desechable.abierta(despues=(VARIAS,)) as base, psycopg.connect(base.conexion, autocommit=True) as conexion:
        antes = _filas_sembradas(conexion)
        for opciones in ((), ("-v", "aplicar=true")):
            informe = base_desechable._psql(base.nombre, *opciones, "-f", str(SEMILLA))
            assert "en seco" in informe and "20 filas nuevas" in informe
            assert _filas_sembradas(conexion) == antes

        base_desechable._psql(base.nombre, "-v", "aplicar=1", "-f", str(SEMILLA))
        assert conexion.execute("""
            SELECT cv.codigo FROM abet.catalogo_vigencia v
            JOIN abet.periodo pe USING (periodo_id)
            JOIN abet.catalogo_version cv USING (catalogo_version_id, carrera_id)
            WHERE pe.codigo = '2024-2'
        """).fetchall() == [("AMB-2026",)]
        assert conexion.execute("""
            SELECT pe.codigo, a.codigo, array_agg(pi.codigo ORDER BY pi.codigo)
            FROM abet.plan_medicion pm
            JOIN abet.periodo pe USING (periodo_id)
            JOIN abet.asignatura a USING (asignatura_id)
            JOIN abet.pi pi USING (pi_id)
            WHERE a.codigo IN ('6511', '450002', '5674')
            GROUP BY pe.codigo, a.codigo
            ORDER BY pe.codigo, a.codigo
        """).fetchall() == [
            ("2024-2", "450002", ["5.1", "5.2", "5.3"]),
            ("2026-2", "450002", ["5.1", "5.2", "5.3"]),
            ("2026-2", "5674", ["5.1", "5.2"]),
            ("2026-2", "6511", ["3.1", "5.1"]),
        ]
        assert conexion.execute("""
            SELECT count(*) FROM abet.plan_medicion pm
            LEFT JOIN abet.asignatura_so aso USING (catalogo_version_id, asignatura_id, so_id)
            WHERE aso.asignatura_id IS NULL
        """).fetchone() == (0,)
        despues = _filas_sembradas(conexion)
        informe = base_desechable._psql(base.nombre, "-v", "aplicar=1", "-f", str(SEMILLA))
        assert "0 filas nuevas" in informe
        assert _filas_sembradas(conexion) == despues


@pytest.mark.base
def test_la_semilla_crea_2024_2_sin_abrir_quimica_a_ambiental(
    base_desechable: ModuleType, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """La semilla crea 2024-2 sin abrir Química a la coordinación de Ambiental"""
    A = _api_de_prueba()
    with base_desechable.abierta(despues=(VARIAS,)) as base, ExitStack() as pila:
        base_desechable._psql(base.nombre, "-v", "aplicar=1", "-f", str(DATOS / "alcance_coordinacion_ambiental.sql"))
        base_desechable._psql(base.nombre, "-f", str(DATOS / "quimica_2026_1_inventado.sql"))
        with monkeypatch.context() as entorno:
            entorno.setenv("DESCRIPCION_INSTRUMENTO", "Instrumento inventado de Química General")
            base_desechable._psql(base.nombre, "-v", "aplicar=1", "-f", str(DATOS / "plan_quimica_2026_1.sql"))
        base_desechable._psql(base.nombre, "-v", "aplicar=1", "-f", str(DATOS / "historico_quimica_inventado.sql"))
        base_desechable._psql(base.nombre, "-v", "aplicar=1", "-f", str(SEMILLA))

        conexion = pila.enter_context(psycopg.connect(base.conexion, autocommit=True))
        api = A.Api(base=base, dueno=conexion, ajustes=A.ajustes_de(base), pila=pila)
        cliente = api.sesion(A.COORDINACION)
        respuesta = cliente.get("/api/periodos")
        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json() == {"vigente": "2026-2", "periodos": ["2026-2", "2024-2"]}
        esperadas = {
            "2026-2": {("450002", "410"), ("450002", "411"), ("450002", "412"), ("450002", "413"),
                       ("450010", "410"), ("450010", "412"), ("5674", "401"), ("6511", "401")},
            "2024-2": {("450002", "413")},
            "2025-1": set(), "2025-2": set(), "2026-1": set(),
        }
        for periodo, secciones in esperadas.items():
            respuesta = cliente.get("/api/secciones", params={"periodo": periodo})
            assert respuesta.status_code == 200, respuesta.text
            filas = respuesta.json()
            assert len(filas) == len(secciones)
            assert {(fila["asignatura"]["codigo"], fila["numero"]) for fila in filas} == secciones
            if periodo == "2024-2":
                assert api.uno("SELECT curso_blackboard FROM abet.seccion WHERE seccion_id = %s",
                               filas[0]["seccion_id"]) == "SINTETICO_20242_450002_413"


@pytest.mark.base
def test_cada_seccion_nueva_de_ambiental_tiene_un_profesor_inventado(base_desechable: ModuleType) -> None:
    """Cada sección nueva de Ambiental tiene un profesor inventado"""
    with base_desechable.abierta(despues=(VARIAS,)) as base, psycopg.connect(base.conexion) as conexion:
        consulta = "SELECT correo FROM acceso.usuario_autorizado WHERE rol = 'COORDINADOR' ORDER BY correo"
        assert conexion.execute(consulta).fetchall() == [("coordinacion@example.invalid",)]
        base_desechable._psql(base.nombre, "-v", "aplicar=1", "-f", str(SEMILLA))
        assert conexion.execute(consulta).fetchall() == [("coordinacion@example.invalid",)]
        assert conexion.execute("""
            SELECT s.curso_blackboard, u.correo, u.nombre, u.rol, u.activo
            FROM abet.seccion s
            JOIN abet.periodo pe USING (periodo_id)
            JOIN abet.asignatura a USING (asignatura_id)
            LEFT JOIN acceso.docente_seccion d USING (seccion_id)
            LEFT JOIN acceso.usuario_autorizado u USING (usuario_id)
            WHERE pe.codigo IN ('2024-2', '2026-2')
                AND (a.codigo, s.numero) IN (('450002', '413'), ('5674', '401'), ('6511', '401'))
            ORDER BY s.curso_blackboard, u.correo
        """).fetchall() == [
            ("SINTETICO_20242_450002_413", "docente413@example.invalid", "Profesor Inventado Cuatrocientos Trece",
             "PROFESOR", True),
            ("SINTETICO_20262_450002_413", "docente413@example.invalid", "Profesor Inventado Cuatrocientos Trece",
             "PROFESOR", True),
            ("SINTETICO_20262_5674_401", "docente.proyectos401@example.invalid",
             "Profesor Inventado Proyectos Cuatrocientos Uno", "PROFESOR", True),
            ("SINTETICO_20262_6511_401", "docente.lenguaje401@example.invalid",
             "Profesor Inventado Lenguaje Cuatrocientos Uno", "PROFESOR", True),
        ]
