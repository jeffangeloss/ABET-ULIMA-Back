"""Rutas 39, 40 y 42 de la spec 028, la conversación entre la coordinación de un curso y cada uno de sus docentes (T984).

Las reglas BR-MENSAJES-01 a BR-MENSAJES-08 viven en specs/features/mensajes/mensajes.spec.md y la forma de cada respuesta en la sección
27 de docs/03-api/contrato.md del Front.

1. Quién es parte sale solo de app/permisos.py, en cada petición. Toda cuenta que no lo es recibe el mismo 403.
2. El orden de los errores es 401, 422 de la consulta, 403, 422 del cuerpo, 409 y 429.
3. El nombre y el identificador del docente van solo a la coordinación, y nada de la coordinación va al docente.
4. El texto de un mensaje sale solo en las respuestas correctas. Las líneas del registro llevan el usuario_id de la sesión, el curso y
   conteos o motivos.
"""

from __future__ import annotations

import re
from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response
from psycopg.rows import dict_row

from app import permisos, sesion
from app.configuracion import FORMA_INESPERADA, PERIODO, PERIODO_MAL_FORMADO, REGISTRO, ajustes_de, conexion, error
from app.rutas.analisis_curso import _consulta
from app.rutas.avisos import _hora
from app.rutas.mejora import SOLO_LECTURA, Rechazo, _cuerpo_json

router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

MENSAJES_POR_PAGINA = 50
_POSITIVO = re.compile(r"0*([1-9][0-9]*)")
_MAYOR_IDENTIFICADOR = 2**31 - 1

# Los sin leer de una conversación: los del otro lado, después del último leído y, para la coordinación, desde su asignación (FR-379).
_SIN_LEER = """
SELECT count(*) FROM acceso.mensaje m
WHERE m.conversacion_id = p.conversacion_id AND m.lado <> p.lado AND (p.asignado_en IS NULL OR m.enviado_en >= p.asignado_en)
  AND m.mensaje_id > coalesce((SELECT l.hasta_mensaje_id FROM acceso.conversacion_lectura l
                               WHERE l.conversacion_id = p.conversacion_id AND l.usuario_id = %(usuario)s), 0)
"""
# Un docente sin coordinación conserva solo la conversación que ya existe.
_LISTA = f"""
SELECT * FROM (
    SELECT p.*, u.nombre AS docente, ({_SIN_LEER}) AS sin_leer,
           (SELECT m.enviado_en FROM acceso.mensaje m WHERE m.conversacion_id = p.conversacion_id
            ORDER BY m.mensaje_id DESC LIMIT 1) AS ultimo_en
    FROM ({permisos.PAREJAS}) p
    JOIN acceso.usuario_autorizado u ON u.usuario_id = p.profesor_id) l
WHERE l.con_coordinacion OR l.ultimo_en IS NOT NULL
ORDER BY l.asignatura, l.secciones[1] NULLS LAST, l.profesor_id
"""
_QUEDAN = f"""
SELECT ({_SIN_LEER}) FROM (SELECT %(conversacion)s::integer AS conversacion_id, %(lado)s::text AS lado,
                                  %(asignado_en)s::timestamptz AS asignado_en) p
"""
_HILO = "SELECT mensaje_id, lado, texto, enviado_en FROM acceso.mensaje WHERE conversacion_id = %(conversacion)s"
_ULTIMOS = _HILO + " AND mensaje_id < %(antes)s::bigint ORDER BY mensaje_id DESC LIMIT %(tope)s"
_SIGUIENTES = _HILO + " AND mensaje_id > %(desde)s::bigint ORDER BY mensaje_id LIMIT %(tope)s"
# Una sola orden, así que de dos lecturas a la vez queda la más avanzada. Sin fila, el mensaje no es de esa conversación.
_MARCAR = """
INSERT INTO acceso.conversacion_lectura AS l (conversacion_id, usuario_id, hasta_mensaje_id)
SELECT m.conversacion_id, %s, m.mensaje_id FROM acceso.mensaje m WHERE m.conversacion_id = %s AND m.mensaje_id = %s
ON CONFLICT (conversacion_id, usuario_id)
DO UPDATE SET hasta_mensaje_id = greatest(l.hasta_mensaje_id, EXCLUDED.hasta_mensaje_id)
"""


def _positivo(valor: str | None) -> int | None:
    """El entero positivo de un parámetro de la consulta, o None si no viene. Uno más largo que un bigint se recorta a 18 cifras,
    que ya pasa de todo identificador."""
    if valor is None:
        return None
    if (cifras := _POSITIVO.fullmatch(valor)) is None:
        raise Rechazo(422, FORMA_INESPERADA)
    return int(cifras[1][:18])


def _parte(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str, profesor: int | None) -> permisos.Parte:
    parte = permisos.parte_de_la_conversacion(abierta, usuario_id, periodo, asignatura, profesor)
    if parte is None:
        raise Rechazo(403, permisos.CONVERSACION_AJENA)
    return parte


def _mensaje(fila: dict[str, Any]) -> dict[str, Any]:
    return {**fila, "enviado_en": _hora(fila["enviado_en"])}


def conversaciones(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str) -> list[dict[str, Any]]:
    """Las conversaciones de la cuenta en el periodo, en una sola consulta y con el orden del contrato."""
    with abierta.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(_LISTA, {"usuario": usuario_id, "periodo": periodo, "asignatura": None}).fetchall()


# Ruta 39

@router.get("/conversaciones")
def listar(
    request: Request,
    periodo: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    vigente = ajustes_de(request).periodo_vigente
    periodo = vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    respuesta = []
    for fila in conversaciones(abierta, usuario.usuario_id, periodo):
        conversacion = {
            "asignatura": fila["asignatura"], "lado": fila["lado"], "secciones": fila["secciones"], "sin_leer": fila["sin_leer"],
            "ultimo_en": _hora(fila["ultimo_en"]) if fila["ultimo_en"] else None,
            "puede_escribir": periodo == vigente and bool(fila["secciones"]) and fila["con_coordinacion"]}
        if fila["lado"] == "COORDINACION":
            conversacion |= {"profesor": fila["profesor_id"], "docente": fila["docente"]}
        respuesta.append(conversacion)
    return JSONResponse({"conversaciones": respuesta})


# Ruta 40

@router.get("/conversaciones/mensajes")
def leer(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    profesor: str | None = None,
    desde: str | None = None,
    antes: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    try:
        docente, primero, ultimo = _positivo(profesor), _positivo(desde), _positivo(antes)
        if primero is not None and ultimo is not None:
            raise Rechazo(422, FORMA_INESPERADA)
        with abierta.transaction(), abierta.cursor(row_factory=dict_row) as cursor:
            abierta.execute(SOLO_LECTURA)
            parte = _parte(abierta, usuario.usuario_id, periodo, asignatura, docente)
            filas = cursor.execute(_ULTIMOS if primero is None else _SIGUIENTES, {
                "conversacion": parte.conversacion_id, "desde": primero, "antes": ultimo or 2**62,
                "tope": MENSAJES_POR_PAGINA + 1}).fetchall()
    except Rechazo as ajena:
        return ajena.respuesta()
    pagina = filas[:MENSAJES_POR_PAGINA]
    if primero is None:
        pagina.reverse()
    return JSONResponse({
        "mensajes": [_mensaje(fila) for fila in pagina], "hay_mas": len(filas) > MENSAJES_POR_PAGINA,
        "puede_escribir": periodo == ajustes_de(request).periodo_vigente and bool(parte.secciones) and parte.con_coordinacion})


# Ruta 42

@router.post("/conversaciones/lectura", status_code=204)
async def marcar_leida(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    profesor: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    try:
        docente = _positivo(profesor)
        await run_in_threadpool(_parte, abierta, usuario.usuario_id, periodo, asignatura, docente)
        cuerpo = await _cuerpo_json(request)
        if not isinstance(cuerpo, dict) or set(cuerpo) != {"hasta"} or type(cuerpo["hasta"]) is not int:
            raise Rechazo(422, FORMA_INESPERADA)
        return await run_in_threadpool(_marcar, abierta, usuario.usuario_id, periodo, asignatura, docente, cuerpo["hasta"])
    except Rechazo as rechazo_de_la_lectura:
        return rechazo_de_la_lectura.respuesta()


def _marcar(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str, profesor: int | None,
            hasta: int) -> Response:
    with abierta.transaction():
        parte = _parte(abierta, usuario_id, periodo, asignatura, profesor)
        if not 0 < hasta <= _MAYOR_IDENTIFICADOR or not abierta.execute(_MARCAR, (usuario_id, parte.conversacion_id, hasta)).rowcount:
            raise Rechazo(422, FORMA_INESPERADA)
        quedan = abierta.execute(_QUEDAN, {"usuario": usuario_id, "conversacion": parte.conversacion_id, "lado": parte.lado,
                                           "asignado_en": parte.asignado_en}).fetchone()
        assert quedan is not None
    REGISTRO.warning(f"evento=conversacion_leida usuario_id={usuario_id} periodo={periodo} asignatura={asignatura} sin_leer={quedan[0]}")
    return Response(status_code=204)
