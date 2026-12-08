"""Competencias por estadío para la coordinación (spec 011, BR-RESULTADOS-17 y BR-RESULTADOS-18)."""

from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from psycopg import Connection

from abet_carga import resultados
from app import evolucion, permisos, sesion
from app.configuracion import PERIODO, PERIODO_MAL_FORMADO, ajustes_de, conexion, error

router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

_CARRERA = re.compile(r"[A-Z]{2,10}")
_CARRERA_MAL_FORMADA = "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."
_COMPETENCIA = re.compile(r"[GE][1-9][0-9]?")
_COMPETENCIA_MAL_FORMADA = "La competencia no tiene la forma de una letra G o E seguida de su número."


def _carrera_en_alcance(abierta: Connection[Any], usuario_id: int, carrera: str | None) -> str | None:
    alcance = permisos.alcance_de(abierta, usuario_id)
    if alcance.tipo != "CARRERA" or not alcance.carreras:
        return None
    if carrera is None:
        return alcance.carreras[0]
    return carrera if carrera in alcance.carreras else None


def _leer_competencias(
    abierta: Connection[Any], usuario_id: int, periodo: str, carrera: str, profesor: str | None,
    competencia: str | None = None,
) -> tuple[resultados.PlanDeCompetencias, list[str], list[dict[str, Any]]]:
    secciones = permisos.secciones_visibles(abierta, usuario_id, periodo)
    plan = resultados.plan_de_competencias(abierta, periodo, carrera, [s.seccion_id for s in secciones], competencia)
    nombres = evolucion.profesores_por_seccion(abierta, (s["seccion_id"] for s in plan.filas))
    matriz = resultados.resumen_de_competencias(abierta, periodo, plan, nombres, profesor, competencia)
    return plan, evolucion.opciones_de_profesor(nombres), matriz


@router.get("/resumen-carrera/competencias")
def competencias(
    request: Request,
    periodo: str | None = None,
    carrera: str | None = None,
    profesor: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if periodo is not None and not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if carrera is not None and not _CARRERA.fullmatch(carrera):
        return error(422, _CARRERA_MAL_FORMADA)
    if not evolucion.profesor_valido(profesor):
        return error(422, evolucion.PROFESOR_MAL_FORMADO)
    if periodo is None:
        periodo = ajustes_de(request).periodo_vigente

    with abierta.transaction():
        abierta.execute(evolucion.SOLO_LECTURA)
        elegida = _carrera_en_alcance(abierta, usuario.usuario_id, carrera)
        if elegida is None:
            return JSONResponse({"periodo": periodo, "carrera": {"codigo": None, "nombre": None},
                                 "profesores": [], "competencias": []})
        plan, profesores, matriz = _leer_competencias(abierta, usuario.usuario_id, periodo, elegida, profesor)
    return JSONResponse({"periodo": periodo, "carrera": plan.carrera, "profesores": profesores, "competencias": matriz})


@router.get("/resumen-carrera/competencias/evolucion")
def evolucion_de_competencia(
    competencia: str | None = None,
    carrera: str | None = None,
    profesor: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if competencia is None or not _COMPETENCIA.fullmatch(competencia):
        return error(422, _COMPETENCIA_MAL_FORMADA)
    if carrera is not None and not _CARRERA.fullmatch(carrera):
        return error(422, _CARRERA_MAL_FORMADA)
    if not evolucion.profesor_valido(profesor):
        return error(422, evolucion.PROFESOR_MAL_FORMADO)

    metadatos: dict[str, Any] = {"codigo": competencia, "nombre": None, "so": None}
    periodos = []
    opciones: set[str] = set()
    with abierta.transaction():
        abierta.execute(evolucion.SOLO_LECTURA)
        elegida = _carrera_en_alcance(abierta, usuario.usuario_id, carrera)
        datos_carrera = {"codigo": elegida, "nombre": None}
        if elegida is not None:
            for periodo in reversed(permisos.periodos_visibles(abierta, usuario.usuario_id)):
                plan, profesores, matriz = _leer_competencias(
                    abierta, usuario.usuario_id, periodo, elegida, profesor, competencia,
                )
                datos_carrera = plan.carrera
                if not matriz or not plan.tiene_secciones:
                    continue
                [actual] = matriz
                if actual["estadios"] or not periodos:
                    metadatos = {k: actual[k] for k in ("codigo", "nombre", "so")}
                if actual["estadios"]:
                    estadios = [{k: v for k, v in e.items() if k != "asignaturas"} for e in actual["estadios"]]
                    periodos.append({"periodo": periodo, "estadios": estadios})
                    opciones.update(profesores)
    return JSONResponse({"carrera": datos_carrera, "profesores": sorted(opciones),
                         "competencia": metadatos, "periodos": periodos})
