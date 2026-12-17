"""POST /api/activacion/consulta y POST /api/activacion (spec 018, T031, BR-ACCESO-21 a BR-ACCESO-26).

Las dos rutas son públicas, las únicas nuevas sin sesión (US-161). El token viaja solo en el cuerpo JSON, con a lo más 128
caracteres, así que no hay parámetros de camino ni de consulta, y un campo de más hace que el cuerpo se rechace con el 422
genérico de app/main.py, que no repite nada de lo enviado. La consulta devuelve solo el correo del dueño del enlace y no lo
gasta. La activación valida la contraseña, que no pasa de 1024 caracteres para que un cuerpo enorme no cueste un hash
Argon2id, guarda la credencial, gasta el enlace, cierra la sesión de la cookie que traiga la petición y abre la sesión
nueva con las cookies de POST /api/sesion. Un enlace que no sirve, sea cual sea la causa, responde 410 con el mismo mensaje y
sin cookies. Las dos rutas llevan Cache-Control: no-store por el middleware de app/main.py y ninguna suma intentos fallidos.
"""

from __future__ import annotations

from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app import activacion, permisos, sesion
from app.configuracion import ajustes_de, conexion, error

router = APIRouter()


class ConsultaEntrada(BaseModel):
    """Cuerpo de POST /api/activacion/consulta. Sin más campos que el token."""

    model_config = ConfigDict(extra="forbid")

    token: str = Field(max_length=sesion.LARGO_MAXIMO_DEL_TOKEN)


class ActivacionEntrada(ConsultaEntrada):
    """Cuerpo de POST /api/activacion. Sin más campos que el token y la contraseña."""

    contrasena: str = Field(max_length=1024)


class CorreoSalida(BaseModel):
    """Correo del dueño del enlace, y nada más."""

    correo: str


class UsuarioSalida(CorreoSalida):
    """Correo, rol, asignación y cursos que coordina en el periodo vigente de la cuenta activada (spec 025, AD-417)."""

    rol: str
    dicta_en_periodo_vigente: bool
    coordina_en_periodo_vigente: list[str]


@router.post("/activacion/consulta", response_model=CorreoSalida)
def consultar(entrada: ConsultaEntrada, abierta: psycopg.Connection[Any] = Depends(conexion)) -> Response:
    correo = activacion.consultar(abierta, entrada.token)
    if correo is None:
        return error(410, activacion.ENLACE_NO_SIRVE)
    return JSONResponse({"correo": correo})


@router.post("/activacion", response_model=UsuarioSalida)
def activar(entrada: ActivacionEntrada, request: Request, abierta: psycopg.Connection[Any] = Depends(conexion)) -> Response:
    try:
        with abierta.transaction():
            usuario, token = activacion.activar(
                abierta, entrada.token, entrada.contrasena, request.cookies.get(sesion.COOKIE),
            )
            periodo = ajustes_de(request).periodo_vigente
            dicta = permisos.dicta_en_periodo(abierta, usuario.usuario_id, periodo)
            coordina = permisos.cursos_que_coordina(abierta, usuario.usuario_id, periodo)
    except activacion.EnlaceNoSirve:
        return error(410, activacion.ENLACE_NO_SIRVE)
    except activacion.ContrasenaInvalida as invalida:
        return error(422, invalida.detalle)
    respuesta = JSONResponse({"correo": usuario.correo, "rol": usuario.rol, "dicta_en_periodo_vigente": dicta,
                              "coordina_en_periodo_vigente": coordina})
    sesion.fijar_cookie(request, respuesta, token)
    return respuesta
