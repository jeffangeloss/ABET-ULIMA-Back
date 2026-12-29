"""Rutas 34 a 38 de la spec 028, los avisos y los recordatorios (T966 a T968, FR-356 a FR-364).

Las reglas BR-AVISOS-01 a BR-AVISOS-08 viven en specs/features/avisos/avisos.spec.md y la forma de cada respuesta en la sección 26 de
docs/03-api/contrato.md del Front.

1. El alcance sale solo de app/permisos.py y lo que falta en cada sección, de abet_carga/avisos.py. Ninguna respuesta trae nombres,
   correos ni usuario_id, y las líneas del registro llevan solo el usuario_id de la sesión, el curso o la carrera y conteos.
2. El orden de los errores es 401, 403 de rol, 422 de la consulta, 403 del curso o de la carrera, 422 del cuerpo, 403 de la sección y
   409. La ruta 35 no tiene consulta y da el 422 del cuerpo antes del 403.
3. Toda escritura repite el permiso dentro de su transacción (AD-507). Las lecturas usan una sola instantánea.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from abet_carga import avisos
from app import permisos, sesion
from app.configuracion import (
    FORMA_INESPERADA,
    PERIODO,
    PERIODO_MAL_FORMADO,
    REGISTRO,
    ajustes_de,
    conexion,
    error,
)
from app.rutas import mensajes
from app.rutas.analisis_curso import _consulta
from app.rutas.mejora import SOLO_LECTURA, Rechazo, _cuerpo_json
from app.rutas.tablero import _CARRERA, _CARRERA_MAL_FORMADA

router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

AVISO_AJENO = "El aviso no está a su cargo."
PERIODO_NO_VIGENTE = "Solo se envían recordatorios del periodo vigente."
MOTIVOS = {"SIN_PENDIENTE": "La sección no tiene pasos pendientes que recordar.",
           "SIN_DESTINATARIO": "La sección no tiene otro docente a quien recordar.",
           "RECIENTE": "Ya envió un recordatorio a esta sección hoy. Puede enviar otro mañana."}
TOPE_DE_SECCIONES = 100
FECHA_FUERA_DE_RANGO = "Elija una fecha desde hoy hasta dentro de 180 días."
FECHA_DE_OTRO_PERIODO = "Solo se fija la fecha del periodo vigente."
DIAS_DE_PLAZO = 180
_FECHA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
TOPE_DE_LECTURAS = 50

_RECORDATORIOS_DE_LA_CUENTA = """
SELECT DISTINCT ON (r.seccion_id) r.recordatorio_id, r.seccion_id, r.enviado_en, d.leido_en IS NOT NULL
FROM abet.recordatorio_destinatario d
JOIN abet.recordatorio r ON r.recordatorio_id = d.recordatorio_id
WHERE d.usuario_id = %s AND r.seccion_id = ANY(%s)
ORDER BY r.seccion_id, r.enviado_en DESC
"""
_SECCION_DE_CADA_AVISO = """
SELECT r.recordatorio_id, r.seccion_id, a.codigo
FROM abet.recordatorio_destinatario d
JOIN abet.recordatorio r ON r.recordatorio_id = d.recordatorio_id
JOIN abet.seccion s      ON s.seccion_id = r.seccion_id
JOIN abet.asignatura a   ON a.asignatura_id = s.asignatura_id
WHERE d.usuario_id = %s AND r.recordatorio_id = ANY(%s)
"""
# clock_timestamp() y no now(), porque la transacción puede empezar antes que la del envío y Q29 busca una lectura anterior a él.
_ANOTAR_LECTURA = """
UPDATE abet.recordatorio_destinatario SET leido_en = clock_timestamp()
WHERE usuario_id = %s AND recordatorio_id = ANY(%s) AND leido_en IS NULL
"""
_SECCIONES_DEL_CURSO = """
SELECT s.seccion_id
FROM abet.seccion s
JOIN abet.periodo pe   ON pe.periodo_id = s.periodo_id
JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id
WHERE pe.codigo = %s AND a.codigo = %s
"""
_ULTIMO_DE_CADA_SECCION = """
SELECT u.seccion_id, u.enviado_en, count(d.usuario_id), count(d.leido_en)
FROM (SELECT DISTINCT ON (r.seccion_id) r.seccion_id, r.recordatorio_id, r.enviado_en
      FROM abet.recordatorio r WHERE r.seccion_id = ANY(%s) ORDER BY r.seccion_id, r.enviado_en DESC) u
LEFT JOIN abet.recordatorio_destinatario d ON d.recordatorio_id = u.recordatorio_id
GROUP BY u.seccion_id, u.enviado_en
"""
# Sin fila devuelta, la sección ya tiene un recordatorio de este día de Lima (uq_recordatorio_seccion_dia).
_INSERTAR_RECORDATORIO = """
INSERT INTO abet.recordatorio (seccion_id, enviado_por) VALUES (%s, %s) ON CONFLICT DO NOTHING RETURNING recordatorio_id
"""
_INSERTAR_DESTINATARIOS = """
INSERT INTO abet.recordatorio_destinatario (recordatorio_id, usuario_id) SELECT %s, unnest(%s::integer[])
"""
_FECHA_DE_LA_CARRERA = """
SELECT f.fecha
FROM abet.fecha_limite_carrera f
JOIN abet.periodo pe ON pe.periodo_id = f.periodo_id
JOIN abet.carrera c  ON c.carrera_id = f.carrera_id
WHERE pe.codigo = %s AND c.codigo = %s
"""
# Una sola sentencia, así que de dos cambios a la vez el segundo espera al primero y queda el último confirmado (FR-361).
_GUARDAR_FECHA = """
INSERT INTO abet.fecha_limite_carrera (periodo_id, carrera_id, fecha, fijada_por)
SELECT pe.periodo_id, c.carrera_id, %s::date, %s FROM abet.periodo pe, abet.carrera c WHERE pe.codigo = %s AND c.codigo = %s
ON CONFLICT (periodo_id, carrera_id)
DO UPDATE SET fecha = EXCLUDED.fecha, fijada_por = EXCLUDED.fijada_por, fijada_en = clock_timestamp()
"""


def _lista_de_ids(cuerpo: Any, clave: str, tope: int) -> list[int]:
    """La lista de enteros de un cuerpo con esa única clave, de 1 a tope y sin repetidos, todavía sin mirar la base."""
    if not isinstance(cuerpo, dict) or set(cuerpo) != {clave} or not isinstance(cuerpo[clave], list):
        raise Rechazo(422, FORMA_INESPERADA)
    ids = cuerpo[clave]
    if not 1 <= len(ids) <= tope or any(not isinstance(i, int) or isinstance(i, bool) for i in ids) or len(set(ids)) != len(ids):
        raise Rechazo(422, FORMA_INESPERADA)
    return ids


# Rutas 34 y 35, lo de la cuenta de la sesión

@router.get("/avisos")
def leer(
    request: Request,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    periodo = ajustes_de(request).periodo_vigente
    with abierta.transaction():
        abierta.execute(SOLO_LECTURA)
        dictadas = permisos.secciones_que_dicta(abierta, usuario.usuario_id, periodo)
        fechas = avisos.fechas_de_los_cursos(abierta, periodo, sorted({s.asignatura for s in dictadas}))
        dia = avisos.hoy(abierta)
        pendientes = [s.seccion_id for s in avisos.secciones(abierta, [s.seccion_id for s in dictadas], usuario.usuario_id)
                      if s.pendiente]
        filas = abierta.execute(_RECORDATORIOS_DE_LA_CUENTA, (usuario.usuario_id, pendientes)).fetchall()
        # Suma conversaciones y no mensajes, para que muchos mensajes de una persona no escondan un recordatorio (FR-379).
        por_leer = sum(c["sin_leer"] > 0 for c in mensajes.conversaciones(abierta, usuario.usuario_id, periodo))
        hilos_por_leer = mensajes.contar_hilos_sin_leer(abierta, usuario, periodo)
    return JSONResponse({
        "periodo": periodo,
        "sin_leer": por_leer + sum(not leido for *_, leido in filas),
        "conversaciones_sin_leer": por_leer,
        "sin_leer_con_la_carrera": hilos_por_leer,
        "fechas_limite": [{"asignatura": codigo, **(avisos.fecha_con_estado(fecha, dia) or {})}
                          for codigo, fecha in sorted(fechas.items())],
        "recordatorios": [{"recordatorio_id": recordatorio_id, "seccion_id": seccion_id, "enviado_en": avisos.hora(enviado_en),
                           "leido": leido} for recordatorio_id, seccion_id, enviado_en, leido in filas]})


@router.post("/avisos/lectura", status_code=204)
async def anotar_lectura(
    request: Request,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    try:
        ids = _lista_de_ids(await _cuerpo_json(request), "recordatorios", TOPE_DE_LECTURAS)
        return await run_in_threadpool(_anotar, abierta, usuario.usuario_id, ids)
    except Rechazo as rechazo:
        return rechazo.respuesta()


def _anotar(abierta: psycopg.Connection[Any], usuario_id: int, ids: list[int]) -> Response:
    with abierta.transaction():
        filas = abierta.execute(_SECCION_DE_CADA_AVISO, (usuario_id, ids)).fetchall()
        dictadas = permisos.secciones_donde_sube(abierta, usuario_id, [seccion_id for _, seccion_id, _ in filas])
        if len(filas) != len(ids) or any(seccion_id not in dictadas for _, seccion_id, _ in filas):
            raise Rechazo(403, AVISO_AJENO)
        nuevos = abierta.execute(_ANOTAR_LECTURA, (usuario_id, ids)).rowcount
    REGISTRO.warning(f"evento=aviso_leido usuario_id={usuario_id} asignaturas={','.join(sorted({codigo for *_, codigo in filas}))}"
                     f" recordatorios={len(ids)} nuevos={nuevos}")
    return Response(status_code=204)


# Rutas 36 y 37, de la coordinación del curso

@router.get("/recordatorios")
def leer_recordatorios(
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    with abierta.transaction():
        abierta.execute(SOLO_LECTURA)
        if not permisos.puede_analizar_curso(abierta, usuario.usuario_id, periodo, asignatura):
            return error(403, permisos.SIN_ALCANCE_DEL_CURSO)
        ids = _secciones_del_curso(abierta, periodo, asignatura)
        secciones = avisos.secciones(abierta, ids, usuario.usuario_id)
        ultimos = {seccion_id: {"enviado_en": avisos.hora(enviado_en), "destinatarios": destinatarios, "leidos": leidos}
                   for seccion_id, enviado_en, destinatarios, leidos in abierta.execute(_ULTIMO_DE_CADA_SECCION, (ids,))}
        fecha = avisos.fechas_de_los_cursos(abierta, periodo, [asignatura]).get(asignatura)
        dia = avisos.hoy(abierta)
    return JSONResponse({
        "fecha_limite": avisos.fecha_con_estado(fecha, dia),
        "secciones": [{"seccion_id": s.seccion_id, "numero": s.numero, "pendiente": s.pendiente, "docentes": len(s.docentes),
                       "recordada_hoy": s.recordada_hoy, "ultimo": ultimos.get(s.seccion_id)} for s in secciones]})


@router.post("/recordatorios", status_code=201)
async def enviar(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if not await run_in_threadpool(permisos.puede_ver_avance, abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    if not await run_in_threadpool(permisos.puede_analizar_curso, abierta, usuario.usuario_id, periodo, asignatura):
        return error(403, permisos.SIN_ALCANCE_DEL_CURSO)
    try:
        ids = _lista_de_ids(await _cuerpo_json(request), "secciones", TOPE_DE_SECCIONES)
        return await run_in_threadpool(_enviar, abierta, usuario.usuario_id, periodo, asignatura, ids,
                                       ajustes_de(request).periodo_vigente)
    except Rechazo as rechazo_del_envio:
        return rechazo_del_envio.respuesta()


def _enviar(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str, ids: list[int],
            vigente: str) -> Response:
    """Todo el envío en una transacción READ COMMITTED, donde el índice único decide entre dos envíos del mismo día (FR-360)."""
    with abierta.transaction():
        if not permisos.puede_analizar_curso(abierta, usuario_id, periodo, asignatura):
            raise Rechazo(403, permisos.SIN_ALCANCE_DEL_CURSO)
        if not set(ids) <= set(_secciones_del_curso(abierta, periodo, asignatura)):
            raise Rechazo(403, permisos.SIN_ALCANCE)
        if periodo != vigente:
            raise Rechazo(409, PERIODO_NO_VIGENTE)
        secciones = avisos.secciones(abierta, ids, usuario_id)
        motivos: dict[int, str] = {}
        # Por seccion_id, para que dos envíos a la vez esperen en el mismo orden y no se bloqueen entre sí.
        for seccion in sorted(secciones, key=lambda s: s.seccion_id):
            if not seccion.pendiente:
                motivos[seccion.seccion_id] = "SIN_PENDIENTE"
            elif not seccion.docentes:
                motivos[seccion.seccion_id] = "SIN_DESTINATARIO"
            elif (fila := abierta.execute(_INSERTAR_RECORDATORIO, (seccion.seccion_id, usuario_id)).fetchone()) is None:
                motivos[seccion.seccion_id] = "RECIENTE"
            else:
                abierta.execute(_INSERTAR_DESTINATARIOS, (fila[0], list(seccion.docentes)))
        if len(motivos) == len(secciones):
            raise Rechazo(409, MOTIVOS[motivos[secciones[0].seccion_id]])
    enviados = [{"seccion_id": s.seccion_id, "destinatarios": len(s.docentes)} for s in secciones if s.seccion_id not in motivos]
    omitidas = [{"seccion_id": s.seccion_id, "motivo": motivos[s.seccion_id]} for s in secciones if s.seccion_id in motivos]
    REGISTRO.warning(f"evento=recordatorio_enviado usuario_id={usuario_id} periodo={periodo} asignatura={asignatura}"
                     f" enviados={len(enviados)} omitidas={len(omitidas)}"
                     f" destinatarios={sum(len(s.docentes) for s in secciones if s.seccion_id not in motivos)}")
    return JSONResponse({"enviados": enviados, "omitidas": omitidas}, status_code=201)


def _secciones_del_curso(abierta: psycopg.Connection[Any], periodo: str, asignatura: str) -> list[int]:
    return [seccion_id for (seccion_id,) in abierta.execute(_SECCIONES_DEL_CURSO, (periodo, asignatura))]


# Ruta 38, de la coordinación de la carrera

@router.get("/fecha-limite")
def leer_fecha(
    periodo: str | None = None,
    carrera: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if (rechazo := _rechazo_de_la_carrera(abierta, usuario.usuario_id, periodo, carrera)) is not None:
        return rechazo
    with abierta.transaction():
        abierta.execute(SOLO_LECTURA)
        fila = abierta.execute(_FECHA_DE_LA_CARRERA, (periodo, carrera)).fetchone()
        dia = avisos.hoy(abierta)
    return JSONResponse({"fecha_limite": avisos.fecha_con_estado(fila[0] if fila else None, dia)})


@router.put("/fecha-limite")
async def fijar_fecha(
    request: Request,
    periodo: str | None = None,
    carrera: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if (rechazo := await run_in_threadpool(_rechazo_de_la_carrera, abierta, usuario.usuario_id, periodo, carrera)) is not None:
        return rechazo
    assert periodo is not None and carrera is not None
    try:
        fecha = _fecha_pedida(await _cuerpo_json(request))
        return await run_in_threadpool(_fijar, abierta, usuario.usuario_id, periodo, carrera, fecha,
                                       ajustes_de(request).periodo_vigente)
    except Rechazo as rechazo_del_cambio:
        return rechazo_del_cambio.respuesta()


def _rechazo_de_la_carrera(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str | None,
                           carrera: str | None) -> JSONResponse | None:
    """El 403 de rol, el 422 de la consulta o el 403 de la carrera, en ese orden, o None si la cuenta la coordina."""
    if not permisos.puede_ver_avance(abierta, usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if periodo is None or not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if carrera is None or not _CARRERA.fullmatch(carrera):
        return error(422, _CARRERA_MAL_FORMADA)
    if not permisos.puede_fijar_fecha(abierta, usuario_id, carrera):
        return error(403, permisos.SIN_ALCANCE_DE_LA_CARRERA)
    return None


def _fecha_pedida(cuerpo: Any) -> date | None:
    """La fecha del cuerpo, o None para quitarla, todavía sin mirar si cae en el rango."""
    if not isinstance(cuerpo, dict) or set(cuerpo) != {"fecha"}:
        raise Rechazo(422, FORMA_INESPERADA)
    texto = cuerpo["fecha"]
    if texto is None:
        return None
    # date.fromisoformat() admite también AAAAMMDD y la semana ISO, que el contrato no trae.
    if not isinstance(texto, str) or not _FECHA.fullmatch(texto):
        raise Rechazo(422, FECHA_FUERA_DE_RANGO)
    try:
        return date.fromisoformat(texto)
    except ValueError:
        raise Rechazo(422, FECHA_FUERA_DE_RANGO) from None


def _fijar(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, carrera: str, fecha: date | None,
           vigente: str) -> Response:
    with abierta.transaction():
        if not permisos.puede_fijar_fecha(abierta, usuario_id, carrera):
            raise Rechazo(403, permisos.SIN_ALCANCE_DE_LA_CARRERA)
        dia = avisos.hoy(abierta)
        if fecha is not None and not dia <= fecha <= dia + timedelta(days=DIAS_DE_PLAZO):
            raise Rechazo(422, FECHA_FUERA_DE_RANGO)
        if periodo != vigente:
            raise Rechazo(409, FECHA_DE_OTRO_PERIODO)
        guardadas = abierta.execute(_GUARDAR_FECHA, (fecha, usuario_id, periodo, carrera)).rowcount
        assert guardadas == 1, "el periodo vigente y la carrera existen"
    REGISTRO.warning(f"evento=fecha_limite_fijada usuario_id={usuario_id} periodo={periodo} carrera={carrera}"
                     f" con_fecha={str(fecha is not None).lower()}")
    return JSONResponse({"fecha_limite": avisos.fecha_con_estado(fecha, dia)})
