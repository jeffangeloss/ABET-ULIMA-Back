"""Pasos de coordinacion.feature (spec 020, US-230), ejecutables con pytest-bdd en español.

El .feature manda. Los dos escenarios sin @delegado_a_vitest corren aquí contra la ruta 22 de la API real y una base desechable propia
del clúster de tests/cluster_desechable.py. Los demás los prueba Vitest en el Front.

Cambio del 2026-12-10 (spec 022, T346). La ruta 22 entrega el R-18 oficial y ya no se arma con las ayudas de test_r18_feature.py.
- El 409 de varias carreras es el de la base «doble_rol» de la spec 016, con el texto sin «propuesto» y sin código.
- La Constancia se lee del libro oficial del curso 999001 de la spec 022, que materializa tests/r18_de_prueba.py en el primer «Cuando»
  y cuyos pasos de «Dado» y de «Cuando» vienen de pasos_r18_oficial.py.
"""

from __future__ import annotations

import sys
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from app.rutas import analisis_curso as ruta_29

from .pasos_r18_oficial import *  # noqa: F403  (los pasos compartidos se registran por este import)
from .pasos_r18_oficial import R

Escenario = Any
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
FEATURE = "specs/020-textos-sin-ia/aceptacion/coordinacion.feature"
PERIODO = "2026-2"
RUTA_22 = "/api/resumen-curso/r18.xlsx"
# Escrito a mano desde el .feature: el texto del 409 sin la palabra «propuesto».
DETAIL_409 = "El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18."
ORIGEN = "R-17 de la carga publicada de cada sección"
RETIRADAS = ("abet.v_r17_por_pi", "SIN_CARGA_PUBLICADA", "DECLARACION_PENDIENTE")
DE_VARIAS_CARRERAS = "test_el_r18_de_varias_carreras_responde_409_con_el_sistema_como_sujeto"


@scenario(FEATURE, "El R-18 propuesto de un curso de varias carreras responde 409 con el sistema como sujeto")
def test_el_r18_de_varias_carreras_responde_409_con_el_sistema_como_sujeto() -> None:
    """US-230, G4-015."""


@scenario(FEATURE, "La hoja Constancia del R-18 dice el origen y los motivos con palabras")
def test_la_constancia_del_r18_dice_el_origen_y_los_motivos_con_palabras() -> None:
    """US-230, G4-177, G4-224 y G4-225."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_020(request: pytest.FixtureRequest, ctx: Escenario) -> None:
    """El escenario del 409 trabaja en la base «doble_rol» de la spec 016. El de la Constancia crea la suya en el primer «Cuando»."""
    if request.node.name == DE_VARIAS_CARRERAS:
        ctx.crear_base("doble_rol")
        ctx.configurar_api(PERIODO, C.BORRADOR, "0")


# Dado

@given(parsers.re(r'que 450002 tiene en 2026-2 una carga PUBLICADA de AMB y otra de una segunda carrera inventada'))
def _dos_carreras(ctx: Escenario) -> None:
    # La 410 de AMB trae sus tres PI con la declaración vigente del profesor de la 410. Los códigos son del rango 99 de la 016.
    filas = [C.Fila(2 + i, str(99410000 + i), ("1", "2", "3")) for i in range(4)]
    carga = C.publicar(ctx.api.dueno, asignatura="450002", numero="410", pis=("5.1", "5.2", "5.3"), filas=filas, conjunto=C.BORRADOR,
                       carrera="AMB", nombre_archivo="coordinacion_450002_410.xlsx", subida_por=None)
    C.declarar(ctx.api.dueno, carga, correo=A.DOCENTE_410)
    # La segunda carrera es Ingeniería Industrial, con una carga de la 411 sin columnas, porque el plan de 450002 existe solo para
    # AMB. Pasa a PUBLICADA con una fila aceptada, que es lo único que el 409 mira.
    otra = C.publicar(ctx.api.dueno, asignatura="450002", numero="411", pis=(), filas=[], carrera="IND", estado="RECHAZADA",
                      rechazos_de_fila=[(2, None, "NIVEL_FUERA_DE_ESCALA")], nombre_archivo="coordinacion_450002_411_ind.xlsx",
                      subida_por=None)
    ctx.api.dueno.execute("UPDATE abet.carga SET estado = 'PUBLICADA', filas_aceptadas = 1, filas_rechazadas = 0"
                          " WHERE carga_id = %s", (otra,))
    assert ctx.filas("SELECT c.codigo FROM abet.carga g JOIN abet.carrera c USING (carrera_id) WHERE g.carga_id = %s", otra) == [("IND",)]


# Cuando

@when(parsers.re(r'pide GET /api/resumen-curso/r18\.xlsx con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def _pide_el_r18(ctx: Escenario, periodo: str, asignatura: str) -> None:
    ctx.respuesta = ctx.sesion(ctx.extras["con_sesion"]).get(RUTA_22, params={"periodo": periodo, "asignatura": asignatura})


# Entonces. El 409 de varias carreras

@then(parsers.re(r'la respuesta es 409 con el detail «(?P<detail>[^»]+)»'))
def _es_409(ctx: Escenario, detail: str) -> None:
    assert ctx.respuesta.status_code == 409, ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": detail} and detail == DETAIL_409 == ruta_29.VARIAS_CARRERAS
    # Lo que no debe pasar: la palabra retirada, el código del propuesto y un archivo adjunto.
    assert "propuesto" not in ctx.respuesta.text and "CURSO_DE_VARIAS_CARRERAS" not in ctx.respuesta.text
    assert "content-disposition" not in ctx.respuesta.headers


# Entonces. La Constancia del libro oficial

def _pares_de_la_constancia(ctx: Escenario) -> dict[str, Any]:
    hoja = R.libro(ctx)["Constancia"]
    return {fila[0]: fila[1] for fila in hoja.iter_rows(values_only=True) if fila[0] is not None}


def _filas_de_seccion(ctx: Escenario) -> list[list[Any]]:
    """Las filas bajo el encabezado de las secciones de la Constancia, hasta la primera vacía."""
    filas = [list(fila[:5]) for fila in R.libro(ctx)["Constancia"].iter_rows(values_only=True)]
    inicio = next(i for i, f in enumerate(filas) if f == ["Sección", "Carga", "Carrera", "Conjunto de reglas", "Declaración del R-17"])
    cuerpo: list[list[Any]] = []
    for fila in filas[inicio + 1:]:
        if fila[0] is None:
            break
        cuerpo.append(fila)
    return cuerpo


@then(parsers.re(r'la fila «Origen» de «Constancia» dice «(?P<texto>[^»]+)»'))
def _origen(ctx: Escenario, texto: str) -> None:
    pares = _pares_de_la_constancia(ctx)
    assert texto == ORIGEN and pares["Origen"] == texto
    # La fila con el nombre de la vista de la base, que dijo el libro propuesto, ya no existe.
    assert "Origen de las cifras" not in pares


@then(parsers.re(r'«Constancia» trae tres filas de sección y ninguna dice «(?P<uno>[^»]+)» ni «(?P<otro>[^»]+)»'))
def _tres_filas_sin_motivos(ctx: Escenario, uno: str, otro: str) -> None:
    filas = _filas_de_seccion(ctx)
    assert [str(f[0]) for f in filas] == ["901", "902", "903"]
    assert not [celda for fila in R.libro(ctx)["Constancia"].iter_rows(values_only=True) for celda in fila if celda in (uno, otro)]


@then(parsers.re(r'la fila de la 901 sigue con su carga, la carrera de la carga, el código de su conjunto de reglas y la declaración de su R-17'))
def _fila_de_la_901(ctx: Escenario) -> None:
    mundo = R.estado(ctx)["mundo"]
    fila = {str(f[0]): f for f in _filas_de_seccion(ctx)}["901"]
    # Carga y declaración son los identificadores de la base de la 901, y el conjunto lleva su estado entre paréntesis.
    assert fila[1] == mundo["carga"][("999001", "901")] and fila[2] == "AMB"
    assert fila[3] == "R-PRUEBA-APROBADO (APROBADO)" and isinstance(fila[4], int) and fila[4] > 0


@then(parsers.re(r'ninguna celda de «Constancia» dice abet\.v_r17_por_pi, SIN_CARGA_PUBLICADA ni DECLARACION_PENDIENTE'))
def _sin_claves_internas(ctx: Escenario) -> None:
    textos = [str(celda) for fila in R.libro(ctx)["Constancia"].iter_rows(values_only=True) for celda in fila if celda is not None]
    for retirada in RETIRADAS:
        assert not [t for t in textos if retirada in t], retirada
