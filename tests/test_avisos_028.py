"""Pruebas de abet_carga/avisos.py (spec 028, T965, FR-355, FR-361, FR-363 y AD-496), con el rol de la aplicación.

Una sola función dice de cada sección si está pendiente, quién la recibiría y si se recordó hoy, y otra resuelve la fecha de cada curso.
Los esperados van escritos a mano.
"""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator
from datetime import date, datetime
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

from abet_carga import avisos


def _modulo(nombre: str) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


V = _modulo("avisos_de_prueba")
A, C = V.A, V.C
sembrada, plantilla, mundo, base, api = V.sembrada, V.plantilla, V.mundo, A.base, A.api


@pytest.fixture
def app(api: Any) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(api.ajustes.database_url, autocommit=True) as conexion:
        yield conexion


def _leer(app: Any, mundo: dict[str, Any], *numeros: str, cuenta: str = V.COORD_CURSO, curso: str = V.CURSO) -> dict[str, Any]:
    ids = [mundo["seccion"][(curso, numero)] for numero in numeros]
    return {s.numero: s for s in avisos.secciones(app, ids, mundo["usuario"][cuenta])}


# Lo pendiente (AD-496)


def test_esta_pendiente_la_seccion_sin_carga_y_la_publicada_sin_declarar(app: Any, mundo: dict[str, Any]) -> None:
    secciones = _leer(app, mundo, "903", "901", "902")
    assert list(secciones) == ["901", "902", "903"]
    assert {numero: s.pendiente for numero, s in secciones.items()} == {"901": False, "902": True, "903": True}
    assert secciones["902"] == avisos.Seccion(mundo["seccion"][(V.CURSO, "902")], "902", True,
                                              (mundo["usuario"][V.PROFESOR["902"]],), False)
    assert avisos.secciones(app, [], mundo["usuario"][V.COORD_CURSO]) == []


def test_una_carga_rechazada_deja_la_seccion_pendiente(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    C.retirar_carga_022(api.dueno, mundo, 501)
    assert _leer(app, mundo, "901")["901"].pendiente is True


def test_sin_plan_y_sin_profesor_no_estan_pendientes(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    V.dar_de_baja(api.dueno, V.PROFESOR["902"])
    assert _leer(app, mundo, "902")["902"] == avisos.Seccion(mundo["seccion"][(V.CURSO, "902")], "902", False, (), False)
    # 999009 no tiene plan de medición, y su sección tiene docente activo y ninguna carga.
    mundo["seccion"][("999009", "901")] = C.seccion(api.dueno, "999009", "901")
    V.dictar(api.dueno, mundo, V.PROFESOR["903"], "901", curso="999009")
    sin_plan = _leer(app, mundo, "901", curso="999009")["901"]
    assert (sin_plan.pendiente, sin_plan.docentes) == (False, (mundo["usuario"][V.PROFESOR["903"]],))


def test_un_borrador_posterior_a_la_declaracion_no_la_deja_pendiente(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    antes = _leer(app, mundo, "901")
    api.dueno.execute("UPDATE abet.mejora_borrador SET version = version + 1, actualizado_en = now() WHERE carga_id = %s",
                      (mundo["carga"][501],))
    assert api.uno("SELECT count(*) FROM abet.mejora_borrador WHERE carga_id = %s", mundo["carga"][501]) == 1
    assert _leer(app, mundo, "901") == antes


# Los docentes que lo recibirían


def test_los_docentes_son_las_cuentas_activas_que_dictan(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    baja = V.PROFESOR["901"]
    V.dictar(api.dueno, mundo, V.PROFESOR["903"], "902")
    V.dictar(api.dueno, mundo, baja, "902")
    V.dar_de_baja(api.dueno, baja)
    assert _leer(app, mundo, "902")["902"].docentes == tuple(sorted(
        mundo["usuario"][V.PROFESOR[numero]] for numero in ("902", "903")))


def test_la_cuenta_que_pregunta_no_cuenta_entre_los_docentes(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    V.dictar(api.dueno, mundo, V.COORD_CURSO, "902")
    assert _leer(app, mundo, "902")["902"].docentes == (mundo["usuario"][V.PROFESOR["902"]],)
    # Otra cuenta sí la cuenta, porque la fila está dentro de su alcance.
    assert mundo["usuario"][V.COORD_CURSO] in _leer(app, mundo, "902", cuenta=V.DIRECCION)["902"].docentes


def test_una_fila_docente_fuera_del_alcance_de_la_coordinacion_no_cuenta(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    V.dictar(api.dueno, mundo, V.COORD_999003, "902")
    assert _leer(app, mundo, "902")["902"].docentes == (mundo["usuario"][V.PROFESOR["902"]],)


def test_una_carga_publicada_sin_docente_activo_esta_pendiente_y_sin_docentes(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    V.dar_de_baja(api.dueno, V.PROFESOR["903"])
    seccion = _leer(app, mundo, "903")["903"]
    assert (seccion.pendiente, seccion.docentes) == (True, ())


# Lo recordado hoy, con el día de Lima


@pytest.mark.parametrize(("ahora", "recordada"), [
    ("2026-12-10T23:59:59-05:00", True), ("2026-12-11T00:00:00-05:00", False), ("2026-12-11T04:59:59+00:00", True),
    ("2026-12-10T04:59:59+00:00", False)])
def test_recordada_hoy_usa_el_dia_de_lima(app: Any, api: Any, mundo: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
                                         ahora: str, recordada: bool) -> None:
    V.recordar(api.dueno, mundo, "902", enviado_en="2026-12-10 20:00-05")
    V.fijar_ahora(monkeypatch, ahora)
    secciones = _leer(app, mundo, "902", "903")
    assert (secciones["902"].recordada_hoy, secciones["903"].recordada_hoy) == (recordada, False)


def test_la_hora_por_omision_es_la_de_la_base_y_el_dia_el_de_lima(app: Any) -> None:
    ahora = avisos.ahora(app)
    assert isinstance(ahora, datetime) and ahora.tzinfo is not None
    assert abs((datetime.now(ahora.tzinfo) - ahora).total_seconds()) < 60
    assert avisos.dia_de_lima(datetime.fromisoformat("2026-12-24T02:00:00+00:00")) == date(2026, 12, 23)


# La fecha de cada curso


@pytest.mark.parametrize(("amb", "ind", "resuelta"), [
    ("2026-12-30", "2027-01-05", date(2026, 12, 30)), ("2027-01-05", "2026-12-30", date(2026, 12, 30)),
    ("2026-12-30", None, date(2026, 12, 30)), (None, "2027-01-05", date(2027, 1, 5)),
    ("2026-12-20", "2027-01-05", date(2026, 12, 20)), (None, None, None)])
def test_un_curso_de_dos_carreras_toma_la_fecha_menor(app: Any, api: Any, mundo: dict[str, Any], amb: str | None, ind: str | None,
                                                      resuelta: date | None) -> None:
    C.alcanzar_con_industrial_022(api.dueno, mundo)
    V.fijar_fecha(api.dueno, mundo, "AMB", amb)
    V.fijar_fecha(api.dueno, mundo, "IND", ind)
    assert avisos.fechas_de_los_cursos(app, "2026-2", [V.CURSO]) == ({} if resuelta is None else {V.CURSO: resuelta})


def test_la_fecha_vale_solo_en_su_periodo_y_en_los_cursos_del_plan_vigente(app: Any, api: Any, mundo: dict[str, Any]) -> None:
    V.fijar_fecha(api.dueno, mundo, "AMB", "2026-12-30")
    # IND no tiene el curso en su plan, así que su fecha, que es menor, no cuenta.
    V.fijar_fecha(api.dueno, mundo, "IND", "2026-12-25")
    dia = date(2026, 12, 30)
    assert avisos.fechas_de_los_cursos(app, "2026-2", [V.CURSO, V.OTRO_CURSO, "999003"]) == {V.CURSO: dia, V.OTRO_CURSO: dia}
    assert avisos.fechas_de_los_cursos(app, "2026-1", [V.CURSO]) == {}
    assert avisos.fechas_de_los_cursos(app, "2026-2", []) == {}


@pytest.mark.parametrize(("hoy", "estado", "dias"), [
    ("2026-12-23", "EN_PLAZO", 7), ("2026-12-26", "EN_PLAZO", 4), ("2026-12-27", "CERCA", 3), ("2026-12-30", "CERCA", 0),
    ("2026-12-31", "VENCIDA", -1)])
def test_el_estado_de_la_fecha(hoy: str, estado: str, dias: int) -> None:
    assert avisos.fecha_con_estado(date(2026, 12, 30), date.fromisoformat(hoy)) == {
        "fecha": "2026-12-30", "estado": estado, "dias": dias}


def test_sin_fecha_no_hay_estado() -> None:
    assert avisos.fecha_con_estado(None, date(2026, 12, 23)) is None
