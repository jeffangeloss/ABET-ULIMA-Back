"""POST, GET y DELETE /api/sesion (T036, BR-ACCESO-03 a BR-ACCESO-06).

POST valida el correo y la contraseña con app/sesion.py y fija la cookie abet_sesion, junto con su compañera
abet_hay_sesion, que el Front lee para saber sin pedir nada si hay sesión. DELETE borra las dos y el 401 de GET borra
la compañera. Un fallo
responde 401 con «Correo o contraseña incorrectos.» sin la cabecera Set-Cookie, y el sexto intento
de una serie de fallos responde 429. GET devuelve el correo y el rol de la sesión vigente, o 401, y desde la
spec 008 el campo aditivo alcance, con tipo SECCIONES, CARRERA o CURSO y los códigos de carrera y de asignatura de
las filas de acceso.coordinacion_alcance, que da app/permisos.alcance_de() (BR-ACCESO-13, T031). POST y GET
incluyen dicta_en_periodo_vigente (J-46, spec 007) y, desde la spec 025, coordina_en_periodo_vigente, los cursos cuyo R-18
escribe la cuenta en el periodo vigente (BR-ACCESO-29, AD-417).
DELETE vence la sesión y devuelve la cookie con Max-Age 0, y responde 204 también sin sesión
(propuesta). El cuerpo IngresoEntrada limita el correo a 254 caracteres, el ancho de la columna, y
la contraseña a 1024, para que un cuerpo enorme no cueste un hash Argon2id (propuesta).
"""

from __future__ import annotations

from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app import permisos, sesion
from app.configuracion import ajustes_de, conexion, error

router = APIRouter()


class IngresoEntrada(BaseModel):
    """Cuerpo de POST /api/sesion (propuesta)."""

    correo: str = Field(max_length=254)
    contrasena: str = Field(max_length=1024)


class UsuarioSalida(BaseModel):
    """Correo, rol, asignación y cursos que coordina en el periodo vigente del usuario de la sesión."""

    correo: str
    rol: str
    dicta_en_periodo_vigente: bool
    coordina_en_periodo_vigente: list[str]


class AlcanceSalida(BaseModel):
    """Alcance de la cuenta, sin datos de personas (contrato, sección 15.3)."""

    tipo: str
    carreras: list[str]
    asignaturas: list[str]


class SesionSalida(UsuarioSalida):
    """Usuario de la sesión vigente con su alcance, la respuesta de GET /api/sesion."""

    alcance: AlcanceSalida


@router.post("/sesion", response_model=UsuarioSalida)
def iniciar(entrada: IngresoEntrada, request: Request, abierta: psycopg.Connection[Any] = Depends(conexion)) -> Response:
    ajustes = ajustes_de(request)
    try:
        usuario, token = sesion.ingresar(abierta, entrada.correo, entrada.contrasena, ajustes.sesion_secreto)
    except sesion.DemasiadosIntentos:
        return error(429, sesion.DEMASIADOS)
    except sesion.IngresoFallido:
        return error(401, sesion.INCORRECTOS)
    dicta = permisos.dicta_en_periodo(abierta, usuario.usuario_id, ajustes.periodo_vigente)
    coordina = permisos.cursos_que_coordina(abierta, usuario.usuario_id, ajustes.periodo_vigente)
    respuesta = JSONResponse({"correo": usuario.correo, "rol": usuario.rol, "dicta_en_periodo_vigente": dicta,
                              "coordina_en_periodo_vigente": coordina})
    respuesta.headers["Cache-Control"] = "no-store"
    sesion.fijar_cookie(request, respuesta, token)
    return respuesta


@router.get("/sesion", response_model=SesionSalida)
def actual(request: Request, abierta: psycopg.Connection[Any] = Depends(conexion)) -> SesionSalida | Response:
    usuario = sesion.usuario_del_token(abierta, request.cookies.get(sesion.COOKIE))
    if usuario is None:
        respuesta = error(401, sesion.VENCIDA)
        sesion.fijar_aviso(request, respuesta, vigencia=0)
        return respuesta
    alcance = permisos.alcance_de(abierta, usuario.usuario_id)
    periodo = ajustes_de(request).periodo_vigente
    dicta = permisos.dicta_en_periodo(abierta, usuario.usuario_id, periodo)
    return SesionSalida(correo=usuario.correo, rol=usuario.rol, dicta_en_periodo_vigente=dicta,
                        coordina_en_periodo_vigente=permisos.cursos_que_coordina(abierta, usuario.usuario_id, periodo),
                        alcance=AlcanceSalida(tipo=alcance.tipo, carreras=list(alcance.carreras),
                                              asignaturas=list(alcance.asignaturas)))


@router.delete("/sesion", status_code=204, response_class=Response)
def cerrar(request: Request, abierta: psycopg.Connection[Any] = Depends(conexion)) -> Response:
    sesion.cerrar(abierta, request.cookies.get(sesion.COOKIE))
    respuesta = Response(status_code=204)
    sesion.fijar_cookie(request, respuesta, "", vigencia=0)
    return respuesta
