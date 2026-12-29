"""Datos y ayudas de las pruebas de los avisos (spec 028, entrega 1, T965 a T969), sin pruebas propias.

El mundo es el de los Antecedentes de specs/028-avisos-y-mensajes/aceptacion: el curso 999001 de 2026-2 con la 901 y su R-17
declarado, la 902 sin carga y la 903 con una carga publicada sin declarar, más el curso 999002 con su coordinación. Todo es inventado.
La hora de los avisos sale de abet_carga.avisos.ahora(), que una prueba sustituye con fijar_ahora(). La hora de un envío la pone la
base, así que los recordatorios de otro momento los siembra la conexión del dueño.
"""

from __future__ import annotations

import copy
import importlib.util
import subprocess
import sys
from collections.abc import Iterator, Sequence
from datetime import date, datetime
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")

FRASE_INVENTADA = "frase inventada de la prueba"
CURSO = "999001"
OTRO_CURSO = "999002"
COORD_CURSO = C.COORD_CURSO_022
COORD_OTRO_CURSO = "coordinacion.999002@example.invalid"
COORD_999003 = C.COORD_OTRA_022
DIRECCION = C.DIRECCION
DIRECCION_IND = C.DIRECCION_IND_022
SIN_FILAS = "coordinacion.sinfilas@example.invalid"
PROFESOR = {numero: C.PROFESORES_022[(CURSO, numero)] for numero in ("901", "902", "903")}
PROFESOR_999002 = C.PROFESORES_022[(OTRO_CURSO, "901")]


def sembrar(dueno: psycopg.Connection[Any]) -> dict[str, Any]:
    """El curso de los Antecedentes, con las cuentas de los escenarios."""
    mundo: dict[str, Any] = C.mundo_022(dueno, sin_publicar=[(CURSO, "902")])
    C.quitar_declaracion_r17_022(dueno, mundo, 703)
    C.cuenta_coordinador(dueno, COORD_OTRO_CURSO, asignatura=OTRO_CURSO)
    C.cuenta_coordinador(dueno, SIN_FILAS)
    for correo in (COORD_OTRO_CURSO, SIN_FILAS):
        mundo["usuario"][correo] = C.usuario(dueno, correo)
    return mundo


@pytest.fixture(scope="module")
def sembrada(base_desechable: Any) -> Iterator[tuple[Any, dict[str, Any]]]:
    with base_desechable.abierta(despues=(A.VARIAS,)) as base:
        with psycopg.connect(base.conexion, autocommit=True) as dueno:
            mundo = sembrar(dueno)
        yield base, mundo


@pytest.fixture(scope="module")
def plantilla(sembrada: tuple[Any, dict[str, Any]]) -> Any:
    """La plantilla que copia la fixture base de tests/api_de_prueba.py, ya con el mundo de los avisos."""
    return sembrada[0]


@pytest.fixture
def mundo(sembrada: tuple[Any, dict[str, Any]]) -> dict[str, Any]:
    return copy.deepcopy(sembrada[1])


def fijar_ahora(monkeypatch: pytest.MonkeyPatch, momento: str) -> None:
    """La hora con que los avisos calculan el día de Lima, en ISO 8601 con desfase."""
    from abet_carga import avisos

    hora = datetime.fromisoformat(momento)
    assert hora.tzinfo is not None, momento
    monkeypatch.setattr(avisos, "ahora", lambda conexion: hora)


def recordar(dueno: psycopg.Connection[Any], mundo: dict[str, Any], numero: str, *, correos: Sequence[str] | None = None,
             enviado_en: str | datetime | None = None, leido_en: str | datetime | None = None, curso: str = CURSO) -> int:
    """Un recordatorio sembrado por el dueño, a la cuenta docente de la sección o a las dadas. Sin hora, el envío es de ahora."""
    correos = [C.PROFESORES_022[(curso, numero)]] if correos is None else correos
    recordatorio = int(C.uno(
        dueno, "INSERT INTO abet.recordatorio (seccion_id, enviado_por, enviado_en)"
               " VALUES (%s, %s, coalesce(%s::timestamptz, now())) RETURNING recordatorio_id",
        (mundo["seccion"][(curso, numero)], mundo["usuario"][COORD_CURSO], enviado_en)))
    for correo in correos:
        dueno.execute("INSERT INTO abet.recordatorio_destinatario (recordatorio_id, usuario_id, leido_en) VALUES (%s, %s, %s)",
                      (recordatorio, mundo["usuario"][correo], leido_en))
    return recordatorio


def fijar_fecha(dueno: psycopg.Connection[Any], mundo: dict[str, Any], carrera: str, fecha: str | date | None,
                periodo: str = C.PERIODO) -> None:
    """La fecha límite de la carrera, escrita por el dueño, que no tiene el rango de la ruta 38."""
    dueno.execute(
        "INSERT INTO abet.fecha_limite_carrera (periodo_id, carrera_id, fecha, fijada_por)"
        " SELECT p.periodo_id, c.carrera_id, %s, %s FROM abet.periodo p, abet.carrera c WHERE p.codigo = %s AND c.codigo = %s"
        " ON CONFLICT (periodo_id, carrera_id) DO UPDATE SET fecha = EXCLUDED.fecha",
        (fecha, mundo["usuario"][DIRECCION], periodo, carrera))


def dictar(dueno: psycopg.Connection[Any], mundo: dict[str, Any], correo: str, numero: str, curso: str = CURSO) -> None:
    dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                  (mundo["usuario"][correo], mundo["seccion"][(curso, numero)]))


def dejar_de_dictar(dueno: psycopg.Connection[Any], mundo: dict[str, Any], correo: str, numero: str) -> None:
    dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id = %s AND seccion_id = %s",
                  (mundo["usuario"][correo], mundo["seccion"][(CURSO, numero)]))


def dar_de_baja(dueno: psycopg.Connection[Any], correo: str) -> None:
    dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (correo,))


def respaldar(api: Any, base_desechable: ModuleType, carpeta: Path, migraciones: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """respaldar_neon.sh sobre la base de la prueba, con una clave inventada. El historial de Flyway que exige se siembra aquí, porque la
    base desechable se arma con psql y no lo trae."""
    api.dueno.execute("CREATE TABLE abet.flyway_schema_history (script text NOT NULL)")
    api.dueno.execute("INSERT INTO abet.flyway_schema_history SELECT unnest(%s::text[]) || '.sql'", (list(migraciones),))
    entorno = base_desechable._entorno()
    entorno.update({"NEON_HOST": entorno["PGHOST"], "NEON_DB": api.base.nombre, "NEON_DB_USER": entorno.get("PGUSER", "postgres"),
                    "NEON_DB_PASSWORD": "sin-clave-en-el-cluster-desechable", "RESPALDO_CLAVE": FRASE_INVENTADA,
                    "PGSSLMODE": "disable", "PGSSLROOTCERT": "/dev/null"})
    guion = Path(__file__).resolve().parent.parent / "db" / "herramientas" / "respaldar_neon.sh"
    return subprocess.run(["bash", str(guion), str(carpeta)], env=entorno, capture_output=True, text=True, check=False, timeout=600)


def fallar_al_guardar_destinatarios(dueno: psycopg.Connection[Any], mundo: dict[str, Any], numero: str) -> None:
    """Un disparador de prueba que detiene el envío al guardar los destinatarios de esa sección."""
    dueno.execute(
        "CREATE FUNCTION abet.falla_de_prueba() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER AS $$ BEGIN"
        " IF (SELECT seccion_id FROM abet.recordatorio WHERE recordatorio_id = NEW.recordatorio_id) = TG_ARGV[0]::integer"
        " THEN RAISE EXCEPTION 'falla de prueba'; END IF; RETURN NEW; END $$")
    dueno.execute(f"CREATE TRIGGER falla_de_prueba BEFORE INSERT ON abet.recordatorio_destinatario"
                  f" FOR EACH ROW EXECUTE FUNCTION abet.falla_de_prueba('{int(mundo['seccion'][(CURSO, numero)])}')")
