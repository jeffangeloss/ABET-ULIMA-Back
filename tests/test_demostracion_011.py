"""Escenarios de US-105 y US-107 de la spec 011 sobre la base desechable de la demostración."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from openpyxl import load_workbook

from abet_carga import resultados

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "db" / "datos"
HISTORICA = DATOS / "historico_quimica_inventado.sql"
AMBIENTAL = DATOS / "competencias_ambiental_inventado.sql"
HUELLA = RAIZ / "db" / "plataforma" / "neon" / "huella_ambiental.sql"
COORDINACION = "coordinador.quimica@example.invalid"
SECCIONES = [("2025-1", "701"), ("2025-1", "702"), ("2025-2", "701"), ("2025-2", "702"), ("2025-2", "703")]


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        spec = importlib.util.spec_from_file_location(nombre, RAIZ / "tests" / f"{nombre}.py")
        assert spec is not None and spec.loader is not None
        modulo = importlib.util.module_from_spec(spec)
        sys.modules[nombre] = modulo
        spec.loader.exec_module(modulo)
    return sys.modules[nombre]


@pytest.fixture
def base_historica(base_desechable: ModuleType, monkeypatch: pytest.MonkeyPatch) -> Iterator[Any]:
    semillas = _modulo("semillas_inventadas")
    with base_desechable.abierta(despues=(DATOS / "varias_secciones_2026_2_inventado.sql",)) as base:
        semillas.correr_semilla(base, DATOS / "quimica_2026_1_inventado.sql")
        monkeypatch.setenv("DESCRIPCION_INSTRUMENTO", "Portafolio inventado de Química General.")
        _correr(base_desechable, base, DATOS / "plan_quimica_2026_1.sql", "1")
        yield base


def _correr(modulo: ModuleType, base: Any, semilla: Path, aplicar: str | None = None) -> str:
    opciones = ["-v", f"aplicar={aplicar}"] if aplicar is not None else []
    return modulo._psql(base.nombre, "-At", *opciones, "-f", str(semilla))


def _filas_de_la_siembra(base: Any) -> list[str]:
    semillas = _modulo("semillas_inventadas")
    tablas = ("abet.periodo", "abet.catalogo_vigencia", "abet.plan_medicion", "abet.seccion", "abet.carga",
              "acceso.usuario_autorizado", "acceso.docente_seccion", "acceso.coordinacion_alcance")
    return [semillas.correr_sql(base, f"SELECT to_jsonb(t) FROM {tabla} t ORDER BY to_jsonb(t)") for tabla in tablas]


@pytest.mark.base
def test_la_semilla_historica_corre_en_seco_salvo_con_aplicar(base_desechable: ModuleType, base_historica: Any) -> None:
    """La semilla histórica corre en seco salvo con aplicar."""
    antes = _filas_de_la_siembra(base_historica)
    for aplicar in (None, "0", "on"):
        informe = _correr(base_desechable, base_historica, HISTORICA, aplicar)
        assert "2025-1" in informe and "2025-2" in informe
        assert "5 secciones" in informe and "en seco" in informe
        assert _filas_de_la_siembra(base_historica) == antes
    with psycopg.connect(base_historica.conexion) as conexion:
        assert conexion.execute(
            "SELECT DISTINCT p.codigo FROM abet.seccion s JOIN abet.periodo p USING (periodo_id)"
            " JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '5643'"
        ).fetchall() == [("2026-1",)]


@pytest.mark.base
def test_con_aplicar_5643_queda_con_plan_secciones_profesores_y_alcance(
    base_desechable: ModuleType, base_historica: Any,
) -> None:
    """Con aplicar 5643 queda con plan, secciones, profesores y alcance en 2025-1 y 2025-2."""
    informe = _correr(base_desechable, base_historica, HISTORICA, "1")
    assert "ficción del catálogo" in HISTORICA.read_text(encoding="utf-8")
    assert "guardado" in informe
    with psycopg.connect(base_historica.conexion) as conexion:
        assert conexion.execute(
            "SELECT p.codigo FROM abet.catalogo_vigencia v JOIN abet.periodo p USING (periodo_id)"
            " JOIN abet.catalogo_version c USING (catalogo_version_id) WHERE c.codigo = 'IND-2026' ORDER BY 1"
        ).fetchall() == [("2025-1",), ("2025-2",), ("2026-1",)]
        assert conexion.execute(
            "SELECT p.codigo, i.codigo FROM abet.plan_medicion m JOIN abet.periodo p USING (periodo_id)"
            " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.pi i USING (pi_id)"
            " WHERE a.codigo = '5643' ORDER BY 1, 2"
        ).fetchall() == [("2025-1", "6.1"), ("2025-2", "6.1"), ("2026-1", "6.1")]
        assert conexion.execute(
            "SELECT p.codigo, s.numero, s.curso_blackboard, u.correo, u.rol, u.activo"
            " FROM abet.seccion s JOIN abet.periodo p USING (periodo_id) JOIN abet.asignatura a USING (asignatura_id)"
            " LEFT JOIN acceso.docente_seccion d USING (seccion_id)"
            " LEFT JOIN acceso.usuario_autorizado u USING (usuario_id)"
            " WHERE a.codigo = '5643' AND p.anio = 2025 ORDER BY 1, 2"
        ).fetchall() == [
            (p, n, f"SINTETICO_{p.replace('-', '')}_5643_{n}", f"docente{n}@example.invalid", "PROFESOR", True)
            for p, n in SECCIONES
        ]
        assert conexion.execute(
            "SELECT p.codigo, a.codigo FROM acceso.coordinacion_alcance c"
            " JOIN acceso.usuario_autorizado u USING (usuario_id)"
            " LEFT JOIN abet.periodo p USING (periodo_id) LEFT JOIN abet.asignatura a USING (asignatura_id)"
            " WHERE u.correo = %s ORDER BY 1, 2", (COORDINACION,)
        ).fetchall() == [("2025-1", "5643"), ("2025-2", "5643"), ("2026-1", "5643")]


@pytest.mark.base
def test_la_ruta_18_ofrece_los_tres_periodos_a_la_coordinacion_del_curso(
    base_desechable: ModuleType, base_historica: Any,
) -> None:
    """La ruta 18 ofrece los tres periodos a la coordinación del curso."""
    _correr(base_desechable, base_historica, HISTORICA, "1")
    api_prueba = _modulo("api_de_prueba")
    with ExitStack() as pila, psycopg.connect(base_historica.conexion, autocommit=True) as dueno:
        api = api_prueba.Api(base_historica, dueno, api_prueba.ajustes_de(base_historica), pila)
        respuesta = api.sesion(COORDINACION).get("/api/periodos")
        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["periodos"] == ["2026-1", "2025-2", "2025-1"]


@pytest.mark.base
def test_las_semillas_de_la_demostracion_no_cambian_el_catalogo(
    base_desechable: ModuleType, base_historica: Any,
) -> None:
    """Las semillas de la demostración no cambian el catálogo."""
    semillas = _modulo("semillas_inventadas")
    antes = _correr(base_desechable, base_historica, HUELLA).splitlines()[:6]
    assert len(antes) == 6
    assert [fila.split("|", 1)[0] for fila in antes] == [
        "catálogo", "SO y PI", "rúbricas", "plan de estudios", "asignatura y SO", "competencias",
    ]
    assert {HISTORICA, AMBIENTAL} <= set(semillas.SEMILLAS)
    problemas, _ = semillas.cargar_y_revisar(base_historica, [HISTORICA, AMBIENTAL])
    assert problemas == []
    assert _correr(base_desechable, base_historica, HUELLA).splitlines()[:6] == antes
    with psycopg.connect(base_historica.conexion) as conexion:
        for tabla in ("competencia", "asignatura_competencia"):
            assert conexion.execute(
                f"SELECT count(*) FROM abet.{tabla} t JOIN abet.catalogo_version c USING (catalogo_version_id)"
                " WHERE c.codigo = 'IND-2026'"
            ).fetchone() == (0,)
        assert conexion.execute(
            "SELECT count(*) FROM abet.rubrica_nivel JOIN abet.pi USING (pi_id)"
            " JOIN abet.catalogo_version c USING (catalogo_version_id) WHERE c.codigo = 'IND-2026'"
        ).fetchone() == (0,)


@pytest.mark.base
def test_una_segunda_corrida_de_las_semillas_no_duplica_filas(
    base_desechable: ModuleType, base_historica: Any,
) -> None:
    """Una segunda corrida de las semillas no duplica filas."""
    for semilla in (HISTORICA, AMBIENTAL):
        _correr(base_desechable, base_historica, semilla, "1")
    antes = _filas_de_la_siembra(base_historica)
    for semilla in (HISTORICA, AMBIENTAL):
        assert "0 filas nuevas" in _correr(base_desechable, base_historica, semilla, "1")
    assert _filas_de_la_siembra(base_historica) == antes


MAESTRAS = RAIZ / "tests" / "datos_inventados" / "maestras_011"
ENSAYO = RAIZ / "db" / "herramientas" / "ensayar_capacitacion.py"
GENERADOR = RAIZ / "scripts" / "generar_exports_desde_maestra.py"


@pytest.fixture
def demostracion(base_desechable: ModuleType, base_historica: Any) -> Any:
    _correr(base_desechable, base_historica, HISTORICA, "1")
    return base_historica


def _preparar(carpeta: Path, periodo: str, asignatura: str = "5643", pis: tuple[str, ...] = ("6.1",)) -> Path:
    carpeta.mkdir()
    maestra = carpeta / "maestra.csv"
    maestra.write_bytes((MAESTRAS / f"{periodo}_{asignatura}.csv").read_bytes())
    corrida = subprocess.run(
        [sys.executable, "-I", str(GENERADOR), "--maestra", str(maestra), "--salida", str(carpeta / "exports"),
         "--programacion", str(MAESTRAS / "programacion.csv"), "--periodo", periodo, "--asignatura", asignatura,
         "--fecha", "2026-07-15-00-00-00", *(opcion for pi in pis for opcion in ("--pi", pi))],
        capture_output=True, text=True, encoding="utf-8", check=False,
    )
    assert corrida.returncode == 0, corrida.stdout + corrida.stderr
    return carpeta


def _ensayar(modulo: ModuleType, base: Any, carpeta: Path, salida: str = "r17") -> subprocess.CompletedProcess[str]:
    entorno = {**modulo._entorno(), "PGDATABASE": base.nombre}
    with psycopg.connect(base.conexion) as conexion:
        rol = conexion.info.user
        base_del_ensayo = f"{conexion.info.host}/{base.nombre}"
    return subprocess.run(
        [sys.executable, "-I", str(ENSAYO), "--maestra", str(carpeta / "maestra.csv"),
         "--exports", str(carpeta / "exports"), "--r17", str(carpeta / salida),
         "--base-del-ensayo", base_del_ensayo, "--reglas", "R-2026-BORRADOR", "--rol-lectura", rol],
        env=entorno, capture_output=True, text=True, encoding="utf-8", check=False,
    )


@pytest.mark.base
def test_un_mismo_estudiante_inventado_aparece_en_dos_periodos_con_un_solo_registro(
    base_desechable: ModuleType, demostracion: Any, tmp_path: Path,
) -> None:
    """Un mismo estudiante inventado aparece en dos periodos con un solo registro."""
    for periodo in ("2025-1", "2025-2"):
        carpeta = _preparar(tmp_path / periodo, periodo)
        corrida = _ensayar(base_desechable, demostracion, carpeta)
        assert corrida.returncode == 0, corrida.stdout + corrida.stderr
        assert "rango" not in (corrida.stdout + corrida.stderr).casefold()
    with psycopg.connect(demostracion.conexion) as conexion:
        assert conexion.execute("SELECT count(*) FROM abet.estudiante WHERE codigo = '99500010'").fetchone() == (1,)
        assert conexion.execute(
            "SELECT p.codigo, s.numero, c.estado FROM abet.medicion m"
            " JOIN abet.estudiante e USING (estudiante_id) JOIN abet.carga c USING (carga_id)"
            " JOIN abet.seccion s USING (seccion_id) JOIN abet.periodo p USING (periodo_id)"
            " WHERE e.codigo = '99500010' ORDER BY 1"
        ).fetchall() == [("2025-1", "702", "PUBLICADA"), ("2025-2", "702", "PUBLICADA")]
        assert conexion.execute(
            "SELECT n_esperado_o_superior, n_total - n_sin_evidencia, n_sin_evidencia"
            " FROM abet.v_r17_por_pi WHERE periodo = '2025-2' AND codigo_asignatura = '5643' AND seccion = '703'"
        ).fetchone() == (1, 3, 1)


@pytest.mark.base
def test_cada_export_sube_por_el_flujo_normal_y_queda_publicado_con_su_r17(
    base_desechable: ModuleType, demostracion: Any, tmp_path: Path,
) -> None:
    """Cada export sube por el flujo normal y queda publicado con su R-17."""
    _correr(base_desechable, demostracion, AMBIENTAL, "1")
    for periodo, asignatura, pis, secciones in (
        ("2025-1", "5643", ("6.1",), ("701", "702")),
        ("2026-2", "450002", ("5.1", "5.2", "5.3"), ("413",)),
    ):
        carpeta = _preparar(tmp_path / periodo, periodo, asignatura, pis)
        corrida = _ensayar(base_desechable, demostracion, carpeta)
        assert corrida.returncode == 0, corrida.stdout + corrida.stderr
        assert corrida.stdout.splitlines()[-1].startswith("Ensayo sin diferencias.")
        assert [linea for linea in corrida.stdout.splitlines() if linea.startswith("Conciliación de ")] == [
            f"Conciliación de {asignatura} en {periodo}, PI {pi}." for pi in pis
        ]
        with psycopg.connect(demostracion.conexion) as conexion:
            assert conexion.execute(
                "SELECT s.numero, c.estado, u.correo, o.tipo_fuente FROM abet.carga c"
                " JOIN abet.archivo_origen o USING (archivo_id) JOIN abet.seccion s USING (seccion_id)"
                " JOIN abet.periodo p USING (periodo_id) JOIN abet.asignatura a USING (asignatura_id)"
                " JOIN acceso.usuario_autorizado u ON u.usuario_id = c.subida_por"
                " WHERE p.codigo = %s AND a.codigo = %s ORDER BY 1", (periodo, asignatura)
            ).fetchall() == [(n, "PUBLICADA", f"docente{n}@example.invalid", "BLACKBOARD_EXPORT") for n in secciones]
        cabeceras = []
        for ruta in (carpeta / "r17").glob("*.xlsx"):
            libro = load_workbook(ruta, read_only=True, data_only=True)
            try:
                hoja = libro["Cursos de Carrera"]
                cabeceras.append(tuple(str(hoja[celda].value) for celda in ("D8", "D11", "I11")))
            finally:
                libro.close()
        assert sorted(cabeceras) == [(asignatura, n, periodo) for n in secciones]


@pytest.mark.base
def test_una_segunda_corrida_del_ensayo_no_sube_nada(
    base_desechable: ModuleType, demostracion: Any, tmp_path: Path,
) -> None:
    """Una segunda corrida del ensayo no sube nada."""
    carpeta = _preparar(tmp_path / "2025-1", "2025-1")
    inicial = _ensayar(base_desechable, demostracion, carpeta)
    assert inicial.returncode == 0, inicial.stdout + inicial.stderr
    antes = _filas_de_la_siembra(demostracion)
    repetida = _ensayar(base_desechable, demostracion, carpeta, "r17_segunda_corrida")
    assert repetida.returncode == 1, repetida.stdout + repetida.stderr
    assert repetida.stdout.splitlines() == [
        "La base ya tiene cargas de 5643 en 2025-1. El ensayo corre en una base aparte, sin cargas del curso (J-52).",
        "Ensayo detenido antes de subir. No se cargó ningún archivo.",
    ]
    assert not (carpeta / "r17_segunda_corrida").exists()
    assert _filas_de_la_siembra(demostracion) == antes
    with psycopg.connect(demostracion.conexion) as conexion:
        secciones = conexion.execute(
            "SELECT s.seccion_id, s.numero FROM abet.seccion s JOIN abet.periodo p USING (periodo_id)"
            " JOIN abet.asignatura a USING (asignatura_id) WHERE p.codigo = '2025-1' AND a.codigo = '5643' ORDER BY 2"
        ).fetchall()
        [indicador] = resultados.resumen_del_curso(conexion, secciones)
        assert (indicador["curso"]["logrados"], indicador["curso"]["calificados"]) == (6, 10)
