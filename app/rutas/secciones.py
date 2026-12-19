"""GET /api/secciones?periodo=2026-2 (T037, BR-ACCESO-07, BR-PERIODO-01 y BR-PERIODO-04).

Las secciones que el usuario ve salen solo de app/permisos.secciones_visibles(), el único dueño de
la regla de visibilidad. Esta ruta suma a cada una los indicadores de desempeño (performance
indicators, PI) de su plan de medición, en el orden del resultado del estudiante y del número del
PI, y el estado de su carga. estado vale PUBLICADA, con carga_id, filas_leidas y filas_aceptadas,
cuando la sección tiene una carga en ese estado, y SIN_CARGA en otro caso, con esos tres campos en
null, también si sus cargas están todas RECHAZADA o REEMPLAZADA (propuesta). tiene_plan es falso, y
pi viene vacío, cuando abet.plan_medicion no tiene filas de la asignatura en el periodo.

puede_subir (spec 016, BR-ACCESO-17, campo aditivo) dice si permisos.puede_subir() deja a la cuenta subir un export en la
sección: verdadero para el profesor en cada sección suya y, para una cuenta COORDINADOR, solo en la sección que dicta dentro
de su alcance.

Desde la spec 025 (BR-PERIODO-09, FR-273 a FR-275, AD-416), cada sección suma r17, con la forma y el valor del campo r17 de la
ruta 17, y cambios_sin_declarar, verdadero cuando su carga PUBLICADA tiene un borrador sin declarar o con una versión mayor que
la de su declaración vigente, la regla de borrador_pendiente de la ruta 14. Los dos valen null en las secciones donde la cuenta
no sube, para no delatar un borrador que BR-MEJORA-05 oculta, y la ruta lee en una sola transacción REPEATABLE READ y READ ONLY.

Sin periodo, la ruta usa PERIODO_VIGENTE. Un periodo con otra forma que AAAA-C responde 422 con «El
periodo no tiene la forma AAAA-C.» (propuesta), y uno bien formado sin secciones da una lista vacía.
"""

from __future__ import annotations

from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from psycopg.rows import dict_row

from abet_carga import avance
from app import permisos, sesion
from app.configuracion import PERIODO, PERIODO_MAL_FORMADO, ajustes_de, conexion, error

# BR-ACCESO-10. El router exige la sesión, así que ninguna ruta suya responde sin ella aunque la olvide.
router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

_DETALLE = """
SELECT s.seccion_id,
       coalesce(array_agg(p.codigo ORDER BY p.so_numero, p.numero) FILTER (WHERE p.codigo IS NOT NULL), '{}') AS pi,
       c.carga_id, c.filas_leidas, c.filas_aceptadas
FROM abet.seccion s
LEFT JOIN abet.plan_medicion pm ON pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id
LEFT JOIN abet.pi p             ON p.pi_id = pm.pi_id
LEFT JOIN abet.carga c          ON c.seccion_id = s.seccion_id AND c.estado = 'PUBLICADA'
WHERE s.seccion_id = ANY(%s)
GROUP BY s.seccion_id, c.carga_id, c.filas_leidas, c.filas_aceptadas
"""
# Las secciones dadas cuya carga PUBLICADA tiene un borrador sin declaración o con una versión mayor que la de su declaración
# vigente, la regla de borrador_pendiente de la ruta 14 en una sola consulta (FR-274). Sin carga PUBLICADA no sale.
_CON_CAMBIOS_SIN_DECLARAR = """
SELECT c.seccion_id
FROM abet.carga c
JOIN abet.mejora_borrador b ON b.carga_id = c.carga_id
LEFT JOIN LATERAL (SELECT d.version_borrador FROM abet.mejora_declaracion d WHERE d.carga_id = c.carga_id
                   ORDER BY d.declaracion_id DESC LIMIT 1) vigente ON true
WHERE c.estado = 'PUBLICADA' AND c.seccion_id = ANY(%s)
  AND (vigente.version_borrador IS NULL OR b.version > vigente.version_borrador)
"""
_SOLO_LECTURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"


@router.get("/secciones")
def listar(
    request: Request,
    periodo: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    periodo = ajustes_de(request).periodo_vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    # Una sola instantánea de solo lectura, como la ruta 17, para que el r17 y los cambios digan lo mismo que la lista (AD-416).
    with abierta.transaction():
        abierta.execute(_SOLO_LECTURA)
        visibles = permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
        with abierta.cursor(row_factory=dict_row) as cursor:
            filas = cursor.execute(_DETALLE, ([s.seccion_id for s in visibles],)).fetchall()
        detalle = {fila["seccion_id"]: fila for fila in filas}
        # puede_subir sale de la misma regla que la ruta 5 (BR-ACCESO-17), con una sola consulta para todas las secciones.
        suben = permisos.secciones_donde_sube(abierta, usuario.usuario_id, [s.seccion_id for s in visibles])
        r17 = avance.r17_de_las_secciones(abierta, sorted(suben), usuario.usuario_id)
        con_cambios = {fila[0] for fila in abierta.execute(_CON_CAMBIOS_SIN_DECLARAR, (sorted(suben),)).fetchall()}
    return JSONResponse([_seccion(visible, detalle[visible.seccion_id], visible.seccion_id in suben,
                                  r17.get(visible.seccion_id), visible.seccion_id in con_cambios)
                         for visible in visibles])


def _seccion(visible: permisos.SeccionVisible, detalle: dict[str, Any], puede_subir: bool, r17: dict[str, Any] | None,
             con_cambios: bool) -> dict[str, Any]:
    publicada = detalle["carga_id"] is not None
    return {
        "seccion_id": visible.seccion_id,
        "asignatura": {"codigo": visible.asignatura, "nombre": visible.asignatura_nombre},
        "numero": visible.numero,
        "periodo": visible.periodo,
        "pi": list(detalle["pi"]),
        "tiene_plan": bool(detalle["pi"]),
        "estado": "PUBLICADA" if publicada else "SIN_CARGA",
        "carga_id": detalle["carga_id"],
        "filas_leidas": detalle["filas_leidas"],
        "filas_aceptadas": detalle["filas_aceptadas"],
        "puede_subir": puede_subir,
        # null donde la cuenta no sube (FR-273 y FR-274).
        "r17": r17 if puede_subir else None,
        "cambios_sin_declarar": con_cambios if puede_subir else None,
    }
