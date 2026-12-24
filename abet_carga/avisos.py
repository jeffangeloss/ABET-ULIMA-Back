"""Avisos de la spec 028, entrega 1: lo pendiente de cada sección, sus docentes, lo recordado hoy y la fecha límite de cada curso.

Las reglas BR-AVISOS-02, BR-AVISOS-06 y BR-AVISOS-07 viven en specs/features/avisos/avisos.spec.md. Este módulo no conoce FastAPI ni
decide el alcance de una cuenta, que es asunto de app/permisos.py.

1. secciones() es la única función que dice si una sección está pendiente, quién recibiría su recordatorio y si se recordó hoy
   (FR-355), y la usan las rutas 34, 36 y 37. Toma la etapa de abet_carga.avance como subconsulta, así que la etapa, la declaración,
   los docentes y el recordatorio salen de la misma instantánea.
2. Está pendiente la sección SIN_CARGA o CON_RECHAZO, y la PUBLICADA cuya carga no tiene declaración (AD-496). SIN_PLAN y
   SIN_PROFESOR no lo están, y un borrador posterior a la declaración tampoco.
3. fechas_de_los_cursos() es la única función que resuelve la fecha de un curso, para las rutas 34 y 36: la menor entre las
   carreras cuyo plan de estudios vigente en el periodo lo trae, aunque ya esté vencida (FR-361).
4. El día es siempre el de Lima (FR-363). ahora() es el único reloj del módulo.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from psycopg import Connection

from abet_carga import avance
from abet_carga.constancia import HORA_DE_LIMA

DIAS_DE_CERCA = 3

# La zona de recordatorio.enviado_en es la del índice uq_recordatorio_seccion_dia de V1_25.
_SECCIONES = f"""
SELECT s.seccion_id, s.numero,
       e.etapa IN ('SIN_CARGA', 'CON_RECHAZO')
         OR (e.etapa = 'PUBLICADA'
             AND NOT EXISTS (SELECT 1 FROM abet.mejora_declaracion m WHERE m.carga_id = e.carga_id)) AS pendiente,
       ARRAY(SELECT d.usuario_id FROM acceso.docente_seccion d
             JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id
             WHERE d.seccion_id = s.seccion_id AND u.activo AND u.usuario_id <> %(cuenta)s AND {avance._DICTA}
             ORDER BY d.usuario_id) AS docentes,
       EXISTS (SELECT 1 FROM abet.recordatorio r
               WHERE r.seccion_id = s.seccion_id
                 AND (r.enviado_en AT TIME ZONE 'America/Lima')::date = %(hoy)s) AS recordada_hoy
FROM ({avance._ETAPAS}) e
JOIN abet.seccion s ON s.seccion_id = e.seccion_id
ORDER BY s.numero, s.seccion_id
"""
_FECHAS = """
SELECT a.codigo, min(f.fecha)
FROM abet.fecha_limite_carrera f
JOIN abet.periodo pe            ON pe.periodo_id = f.periodo_id
JOIN abet.catalogo_vigencia v   ON v.periodo_id = f.periodo_id AND v.carrera_id = f.carrera_id
JOIN abet.plan_estudios pl      ON pl.catalogo_version_id = v.catalogo_version_id
JOIN abet.asignatura a          ON a.asignatura_id = pl.asignatura_id
WHERE pe.codigo = %s AND a.codigo = ANY(%s) AND f.fecha IS NOT NULL
GROUP BY a.codigo
"""


@dataclass(frozen=True)
class Seccion:
    """Lo que un recordatorio necesita saber de una sección. docentes son usuario_id, que ninguna ruta responde."""

    seccion_id: int
    numero: str
    pendiente: bool
    docentes: tuple[int, ...]
    recordada_hoy: bool


def ahora(conexion: Connection[Any]) -> datetime:
    """La hora de la base, que dentro de una transacción es la de su comienzo, como en recordatorio.enviado_en."""
    fila = conexion.execute("SELECT now()").fetchone()
    assert fila is not None
    return fila[0]  # type: ignore[no-any-return]


def dia_de_lima(momento: datetime) -> date:
    return momento.astimezone(HORA_DE_LIMA).date()


def hora(valor: datetime) -> str:
    """El instante como lo dan las rutas de los avisos y los mensajes, en hora de Lima y sin fracciones de segundo."""
    return valor.astimezone(HORA_DE_LIMA).isoformat(timespec="seconds")


def hoy(conexion: Connection[Any]) -> date:
    return dia_de_lima(ahora(conexion))


def secciones(conexion: Connection[Any], seccion_ids: Sequence[int], cuenta: int) -> list[Seccion]:
    """Las secciones dadas, por número, con sus docentes activos sin contar a la cuenta que pregunta (FR-355)."""
    filas = conexion.execute(_SECCIONES, {"secciones": list(seccion_ids), "cuenta": cuenta, "hoy": hoy(conexion)}).fetchall()
    return [Seccion(seccion_id, numero, pendiente, tuple(docentes), recordada)
            for seccion_id, numero, pendiente, docentes, recordada in filas]


def fechas_de_los_cursos(conexion: Connection[Any], periodo: str, asignaturas: Sequence[str]) -> dict[str, date]:
    """La fecha límite de cada curso en el periodo, por código. Un curso sin fecha no sale (FR-361)."""
    return dict(conexion.execute(_FECHAS, (periodo, list(asignaturas))).fetchall())


def fecha_con_estado(fecha: date | None, dia: date) -> dict[str, Any] | None:
    """La fecha con su estado y los días que faltan desde dia, negativos si venció, o None sin fecha (FR-363)."""
    if fecha is None:
        return None
    dias = (fecha - dia).days
    estado = "VENCIDA" if dias < 0 else "CERCA" if dias <= DIAS_DE_CERCA else "EN_PLAZO"
    return {"fecha": fecha.isoformat(), "estado": estado, "dias": dias}
