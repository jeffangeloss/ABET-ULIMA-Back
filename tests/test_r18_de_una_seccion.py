"""La lectura, vigencia y descarga del R-18 de una sección sin depender de PostgreSQL."""

import json
from contextlib import nullcontext
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock

import openpyxl
import pytest

from abet_carga import analisis_curso as curso
from abet_carga import r18
from abet_carga.resultados import CifrasDelCurso
from app.rutas import analisis_curso as ruta
from app.rutas import resumen_curso
from app.sesion import Usuario


@pytest.fixture
def estado():
    seccion = curso.SeccionDelCurso(1, "901", 601, 1, 801, None)
    return curso.EstadoDelCurso("2026-2", "999002", 1, 2, (seccion,), (), None, CifrasDelCurso([], {}, {}))


@pytest.fixture
def conexion(monkeypatch, estado):
    abierta = Mock()
    abierta.transaction.side_effect = nullcontext
    monkeypatch.setattr(ruta.permisos, "puede_ver_avance", lambda *_: True)
    monkeypatch.setattr(ruta.permisos, "puede_analizar_curso", lambda *_: True)
    visible = SimpleNamespace(seccion_id=1, numero="901", asignatura="999002")
    monkeypatch.setattr(ruta.permisos, "secciones_visibles", lambda *_: [visible])
    monkeypatch.setattr(curso, "estado_del_curso", lambda *_: estado)
    return abierta


COORDINACION = Usuario(1, "coordinacion@example.invalid", "COORDINADOR")


def test_r17_listo_permite_escribir_pero_no_declara_el_curso(monkeypatch, estado, conexion):
    monkeypatch.setattr(curso, "declarado_por_seccion", lambda *_: {})
    monkeypatch.setattr(curso, "declaracion_vigente", lambda *_: None)
    monkeypatch.setattr(ruta, "_borrador", lambda *_: None)

    assert ruta._estado_para_escribir(conexion, 1, "2026-2", "999002") is estado
    respuesta = ruta.leer_r18("2026-2", "999002", COORDINACION, conexion)
    cuerpo = json.loads(respuesta.body)
    assert respuesta.status_code == 200
    assert cuerpo["total"] == 1 and cuerpo["una_seccion"] is True and cuerpo["puede_editar"] is True
    assert cuerpo["declaracion"] is None and cuerpo["desactualizada"] is False


def test_sin_declaracion_del_curso_la_descarga_devuelve_409(monkeypatch, conexion):
    monkeypatch.setattr(curso, "declaracion_vigente", lambda *_: None)
    armar = Mock()
    monkeypatch.setattr(resumen_curso.r18, "armar", armar)

    respuesta = resumen_curso.r18_del_curso(None, "2026-2", "999002", COORDINACION, conexion)

    assert respuesta.status_code == 409
    assert json.loads(respuesta.body) == {"detail": resumen_curso.SIN_DECLARAR}
    assert "Content-Disposition" not in respuesta.headers
    armar.assert_not_called()


def test_redeclarar_el_unico_r17_desactualiza_la_declaracion_del_curso(monkeypatch, estado, conexion):
    declaracion = curso.DeclaracionDelCurso(
        12, 1, datetime(2026, 12, 14, tzinfo=timezone.utc), COORDINACION.usuario_id,
        frozenset({(1, 601, 801)}), (),
    )
    monkeypatch.setattr(curso, "declaracion_vigente", lambda *_: declaracion)
    vigente = curso.analisis_vigente(conexion, estado)
    actualizado = replace(estado, secciones=(replace(estado.secciones[0], declaracion_r17=802),))
    anterior = curso.analisis_vigente(conexion, actualizado)

    assert vigente.declaracion_id == anterior.declaracion_id == 12
    assert vigente.desactualizada is False
    assert anterior.desactualizada is True


def test_libro_usa_los_textos_de_la_coordinacion(monkeypatch, estado, conexion):
    logro, meta = Decimal("83.3"), Decimal("70.0")
    indicador = curso.IndicadorDelCurso(5, "5.1", 1, 12, 10, logro, meta, "BUENA_PRACTICA", "VERDE")
    declaracion_pi = curso.IndicadorDeclarado(
        5, "5.1", 1, "BUENA_PRACTICA", "Causa de todo el curso.", "Acción de todo el curso.", logro, meta, "VERDE",
    )
    declaracion = curso.DeclaracionDelCurso(
        12, 1, datetime(2026, 12, 14, tzinfo=timezone.utc), COORDINACION.usuario_id,
        frozenset({(1, 601, 801)}), (declaracion_pi,),
    )
    cifras = CifrasDelCurso(
        [{"so": 5, "pi": "5.1"}], {},
        {(5, "5.1"): {"meta_logro_pct": meta, "calificados": 12, "pct_sobre_calificados": logro,
                     "provisional": False, "nivel_esperado": 3}},
    )
    estado = replace(estado, indicadores=(indicador,), cifras=cifras)
    monkeypatch.setattr(curso, "declaracion_vigente", lambda *_: declaracion)
    monkeypatch.setattr(curso, "quien_declaro", lambda *_: "Coordinación Prueba")
    monkeypatch.setattr(curso, "declarado_por_seccion", lambda *_: {
        (5, "5.1"): [{"numero": "901", "tipo": "BUENA_PRACTICA",
                     "causa": "Causa de la sección.", "accion": "Acción de la sección.",
                     "categorias_causa": [], "categorias_accion": []}],
    })
    monkeypatch.setattr(r18, "_cargas", lambda *_: {
        601: {"carrera_id": 1, "carrera_nombre": "Ingeniería Ambiental", "carrera": "AMB",
              "conjunto": "R-PRUEBA", "conjunto_estado": "APROBADO"},
    })
    monkeypatch.setattr(r18, "_plan", lambda *_: {})
    monkeypatch.setattr(r18, "_asignatura", lambda *_: "Curso de prueba")
    analisis = curso.analisis_vigente(conexion, estado)

    archivo = r18.armar(conexion, estado, analisis)
    libro = openpyxl.load_workbook(BytesIO(archivo.contenido))

    assert libro["I_y_II"]["D13"].value == "Coordinación Prueba"
    assert libro["III_y_IV"]["B13"].value.endswith("Causa de todo el curso.")
    assert libro["III_y_IV"]["B16"].value.endswith("Acción de todo el curso.")
    assert any(fila[:2] == ("Análisis del curso", "Declaración 12 del R-18") for fila in libro["Constancia"].values)
    resumen = list(libro["Resumen por categorías"].values)
    assert [fila[0] for fila in resumen if fila[0] in {"901", "Curso"}] == ["901", "901", "Curso", "Curso"]
