"""Etapa del registro de cada sección, para la ruta 17 GET /api/avance (spec 007, US-64, J-48; spec 008, US-79).

Las reglas de negocio (business rules, BR) BR-AVANCE-01 a BR-AVANCE-05 viven en specs/features/avance/avance.spec.md.
Este módulo no conoce FastAPI ni decide qué secciones ve una cuenta, que es asunto de app/permisos.secciones_visibles().
Recibe los seccion_id ya visibles y deriva la etapa de cada una en una sola consulta, sin guardarla en ninguna tabla
(BR-AVANCE-03), con la precedencia de J-48 de la spec 007, valor provisional.

1. SIN_PLAN, cuando abet.plan_medicion no tiene filas de su asignatura en el periodo, la condición de tiene_plan de la
   ruta 4.
2. PUBLICADA, con una carga PUBLICADA, aunque su profesor ya no esté activo. Una carga REEMPLAZADA con su sucesora
   PUBLICADA deja la sección en PUBLICADA.
3. SIN_PROFESOR, sin una cuenta activa que dicte la sección en acceso.docente_seccion, la condición de
   secciones_sin_docente.sql de la spec 006. Dicta una cuenta PROFESOR, o una cuenta COORDINADOR con la sección dentro de su
   alcance (J-51 ligera, spec 016, BR-AVANCE-03 del 2026-12-07). Una COORDINADOR con su fila fuera de su alcance no cuenta.
4. CON_RECHAZO, con al menos una carga RECHAZADA.
5. SIN_CARGA en otro caso, también con una carga EN_CURSO.

carga_id es el de la carga PUBLICADA de la sección, o None sin ella. La consulta de las etapas no lee mediciones,
estudiantes ni credenciales, así que nada de lo que devuelve trae cifras del R-17 ni datos de personas (BR-AVANCE-04).

El campo r17 de cada sección (BR-AVANCE-06, spec 012) sale de r17.disponibilidad() sobre ese carga_id, la misma función que
usa la generación del R-17, así que la ruta 17, la ruta 7 y la ruta 19 dicen lo mismo. La función cuenta mediciones y
lee la declaración de la carga para decidir. La marca provisional de las cargas listas sale de abet.v_r17_por_pi.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from psycopg import Connection

from abet_carga import descargas, r17

# Las etapas en el orden del conteo de la respuesta (contrato del Front, sección 14.2).
ETAPAS = ("PUBLICADA", "CON_RECHAZO", "SIN_CARGA", "SIN_PROFESOR", "SIN_PLAN")

# Quién dicta la sección: una cuenta PROFESOR, o una COORDINADOR con la sección dentro de su alcance. La condición de alcance
# se copia en línea de app/permisos._EN_EL_ALCANCE (J-51 ligera, BR-ACCESO-17 y BR-ACCESO-18), con los alias u y s de _ETAPAS,
# porque este módulo no importa app.
_DICTA = """(u.rol = 'PROFESOR'
   OR (u.rol = 'COORDINADOR'
       AND EXISTS (SELECT 1 FROM acceso.coordinacion_alcance ca
                   WHERE ca.usuario_id = u.usuario_id
                     AND ((ca.asignatura_id = s.asignatura_id AND ca.periodo_id = s.periodo_id)
                          OR EXISTS (SELECT 1 FROM abet.catalogo_vigencia v
                                     JOIN abet.plan_estudios pl ON pl.catalogo_version_id = v.catalogo_version_id
                                     WHERE v.carrera_id = ca.carrera_id AND v.periodo_id = s.periodo_id
                                       AND pl.asignatura_id = s.asignatura_id)))))"""

_ETAPAS = f"""
SELECT s.seccion_id,
       CASE
         WHEN NOT EXISTS (SELECT 1 FROM abet.plan_medicion pm
                          WHERE pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id) THEN 'SIN_PLAN'
         WHEN publicada.carga_id IS NOT NULL THEN 'PUBLICADA'
         WHEN NOT EXISTS (SELECT 1 FROM acceso.docente_seccion d
                          JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id
                          WHERE d.seccion_id = s.seccion_id AND u.activo AND {_DICTA}) THEN 'SIN_PROFESOR'
         WHEN EXISTS (SELECT 1 FROM abet.carga c
                      WHERE c.seccion_id = s.seccion_id AND c.estado = 'RECHAZADA') THEN 'CON_RECHAZO'
         ELSE 'SIN_CARGA'
       END AS etapa,
       publicada.carga_id
FROM abet.seccion s
LEFT JOIN abet.carga publicada ON publicada.seccion_id = s.seccion_id AND publicada.estado = 'PUBLICADA'
WHERE s.seccion_id = ANY(CAST(%(secciones)s AS int[]))
"""


@dataclass(frozen=True)
class Etapa:
    """Etapa de una sección y el carga_id de su carga PUBLICADA, o None."""

    etapa: str
    carga_id: int | None


def etapas(conexion: Connection[Any], secciones: list[int]) -> dict[int, Etapa]:
    """Etapa de cada sección dada, por seccion_id, en una sola consulta y sin escribir nada (BR-AVANCE-03)."""
    filas = conexion.execute(_ETAPAS, {"secciones": secciones}).fetchall()
    return {int(seccion_id): Etapa(etapa, carga_id) for seccion_id, etapa, carga_id in filas}


# Spec 024 (FR-227, AD-400). Los SO del plan de medición de una asignatura en un periodo, unidos entre carreras, sin mirar las cargas.
_SOS = """
SELECT DISTINCT p.so_numero
FROM abet.plan_medicion pm
JOIN abet.pi p ON p.pi_id = pm.pi_id
WHERE pm.periodo_id = %s AND pm.asignatura_id = %s
ORDER BY p.so_numero
"""
_SOS_POR_CODIGO = """
SELECT a.codigo, p.so_numero
FROM abet.plan_medicion pm
JOIN abet.pi p ON p.pi_id = pm.pi_id
JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id
JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id
WHERE pe.codigo = %s AND a.codigo = ANY(%s)
GROUP BY a.codigo, p.so_numero
ORDER BY a.codigo, p.so_numero
"""


def sos_del_curso(conexion: Connection[Any], periodo_id: int, asignatura_id: int) -> list[int]:
    """Los SO del plan de la asignatura en el periodo, en orden ascendente y unidos entre carreras (FR-227).

    Es la única fuente de los SO de un curso: la ruta 17 la usa para el campo `so` y las rutas 19 y 22 para el 422 de un SO
    que el curso no mide, así que un botón nunca pide un SO que la ruta rechaza (AD-400). Una asignatura sin plan da [].
    """
    return [int(so) for (so,) in conexion.execute(_SOS, (periodo_id, asignatura_id)).fetchall()]


def sos_por_asignatura(conexion: Connection[Any], periodo: str, asignaturas: list[str]) -> dict[str, list[int]]:
    """Lo mismo que sos_del_curso() para varias asignaturas a la vez, por código, con [] para la que no tiene plan."""
    sos: dict[str, list[int]] = {codigo: [] for codigo in asignaturas}
    for codigo, so in conexion.execute(_SOS_POR_CODIGO, (periodo, list(set(asignaturas)))).fetchall():
        sos[codigo].append(int(so))
    return sos


def disponibilidades(conexion: Connection[Any], etapas_de_las_secciones: dict[int, Etapa]) -> dict[int, r17.Disponibilidad]:
    """Si el R-17 de cada sección está listo, por seccion_id, con la función de BR-R17-16 y la transacción de quien llama.

    Una sección sin carga PUBLICADA no consulta la base y dice SIN_CARGA_PUBLICADA, y una con carga PUBLICADA, aunque su
    etapa sea otra, dice lo mismo que la ruta 7 diría de esa carga.
    """
    return {seccion_id: r17.disponibilidad(conexion, etapa.carga_id)  # type: ignore[arg-type]
            for seccion_id, etapa in etapas_de_las_secciones.items()}


def cargas_provisionales(conexion: Connection[Any], cargas_listas: list[int]) -> set[int]:
    """Identifica los R-17 listos cuyo nombre lleva el sufijo _PROVISIONAL (FR-012 de la spec 012)."""
    if not cargas_listas:
        return set()
    filas = conexion.execute(
        "SELECT DISTINCT carga_id FROM abet.v_r17_por_pi WHERE carga_id = ANY(%s) AND provisional",
        (cargas_listas,),
    ).fetchall()
    return {carga_id for (carga_id,) in filas}


def descargas_del_r17(conexion: Connection[Any], usuario_id: int,
                      etapas_de_las_secciones: dict[int, Etapa]) -> dict[int, tuple[bool, bool]]:
    """(declarada, descargado) de la carga PUBLICADA de cada sección, por carga_id, con una sola consulta (FR-304 y FR-351 de la spec 025).

    Una sección sin carga PUBLICADA no trae carga_id y campo_r17() la deja en falso, falso. Lee con la transacción de quien llama.
    """
    return descargas.del_r17(conexion, usuario_id, [etapa.carga_id for etapa in etapas_de_las_secciones.values()
                                                    if etapa.carga_id is not None])


def campo_r17(etapa: Etapa, disponible: r17.Disponibilidad, provisionales: set[int],
              de_la_carga: tuple[bool, bool] = (False, False)) -> dict[str, Any]:
    """El campo r17 de una sección: listo, motivo, la marca provisional de un R-17 listo y, desde la spec 025, declarada y descargado.

    declarada es verdadera si la carga tiene al menos una declaración del R-17 (FR-351), y descargado si la cuenta de la sesión descargó la
    vigente (FR-304). de_la_carga es el par (declarada, descargado) de abet_carga.descargas.del_r17() para la carga de la sección.
    Lo arman la ruta 17 y, desde la spec 025, la ruta 4 en las secciones donde la cuenta sube (FR-273), así que las dos dicen lo mismo de
    la misma sección.
    """
    declarada, descargado = de_la_carga
    return {"listo": disponible.listo, "motivo": disponible.motivo,
            "provisional": etapa.carga_id in provisionales if disponible.listo else None,
            "declarada": declarada, "descargado": descargado}


def r17_de_las_secciones(conexion: Connection[Any], secciones: list[int], usuario_id: int) -> dict[int, dict[str, Any]]:
    """El campo r17 de cada sección dada, por seccion_id, con la transacción de quien llama (FR-273 de la spec 025).

    usuario_id es la cuenta de la sesión, de quien sale descargado (FR-304).
    """
    etapas_de_las_secciones = etapas(conexion, secciones)
    disponibles = disponibilidades(conexion, etapas_de_las_secciones)
    listas = [etapa.carga_id for seccion_id, etapa in etapas_de_las_secciones.items()
              if etapa.carga_id is not None and disponibles[seccion_id].listo]
    provisionales = cargas_provisionales(conexion, listas)
    de_las_cargas = descargas_del_r17(conexion, usuario_id, etapas_de_las_secciones)
    return {seccion_id: campo_r17(etapa, disponibles[seccion_id], provisionales, de_las_cargas.get(etapa.carga_id, (False, False)))
            for seccion_id, etapa in etapas_de_las_secciones.items()}


def conteo(etapas_de_las_secciones: list[str]) -> dict[str, int]:
    """Conteo de la respuesta, con el total de secciones y una cifra por etapa, también las que valen 0."""
    return {"secciones": len(etapas_de_las_secciones),
            **{etapa: etapas_de_las_secciones.count(etapa) for etapa in ETAPAS}}
