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

from datetime import datetime
from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from abet_carga import avisos
from abet_carga.constancia import HORA_DE_LIMA
from app import permisos, sesion
from app.configuracion import FORMA_INESPERADA, REGISTRO, ajustes_de, conexion
from app.rutas.mejora import SOLO_LECTURA, Rechazo, _cuerpo_json

router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

AVISO_AJENO = "El aviso no está a su cargo."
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


def _hora(valor: datetime) -> str:
    return valor.astimezone(HORA_DE_LIMA).isoformat(timespec="seconds")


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
    return JSONResponse({
        "periodo": periodo,
        "sin_leer": sum(not leido for *_, leido in filas),
        "fechas_limite": [{"asignatura": codigo, **(avisos.fecha_con_estado(fecha, dia) or {})}
                          for codigo, fecha in sorted(fechas.items())],
        "recordatorios": [{"recordatorio_id": recordatorio_id, "seccion_id": seccion_id, "enviado_en": _hora(enviado_en),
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
