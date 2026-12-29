"""Alcance de cada usuario sobre las secciones, único dueño de BR-ACCESO-07 y BR-ACCESO-08 (parte de T037).

Las reglas de negocio (business rules, BR) viven en specs/features/acceso/acceso.spec.md. El
profesor ve, sube, reemplaza y lee solo en las secciones que acceso.docente_seccion le asigna. El
coordinador lee todas las secciones de la carrera sin filas propias en acceso.docente_seccion, no sube
una carga nueva (salvo en la sección que dicta, abajo) y, desde el corte 2, reemplaza la carga publicada de cualquiera de ellas (valor
provisional de D-11, BR-CARGA-19). Un usuario inactivo, o que no existe, no ve ni alcanza ninguna sección.

Desde la spec 008 (BR-ACCESO-13, T030), el alcance del coordinador sale de sus filas de
acceso.coordinacion_alcance (V1_14), y una cuenta COORDINADOR sin filas no ve nada. Una fila de carrera da las
secciones del periodo cuya asignatura está en el plan de estudios del catálogo vigente de esa carrera en ese
periodo (valor provisional de J-50 para un curso compartido), y una fila de asignatura, las secciones de esa
asignatura en el periodo de la fila. _ALCANCE une las filas de la cuenta. El
coordinador no sube una carga nueva, salvo en la sección que dicta, y puede_reemplazar() sigue el alcance de la lectura (D-52).
alcance_de() resume el alcance para GET /api/sesion y periodos_visibles() da los periodos de la ruta 18.
puede_declarar() deja escribir el análisis por indicador de las rutas 15 y 16 de la spec 005 al profesor asignado
(BR-MEJORA-05).

Desde la spec 016 (J-51 ligera, BR-ACCESO-17), puede_subir() y puede_declarar() admiten también a una cuenta COORDINADOR en
la sección donde tiene fila en acceso.docente_seccion y que está en su alcance de coordinación (parámetro docente_alcanza
de _ALCANCE). La lectura, el reemplazo, la lista de secciones visibles y los periodos no cambian, y una fila de
docente_seccion fuera del alcance no da escritura ni lectura. secciones_donde_sube() da el campo puede_subir de la ruta 4.
puede_ver_avance() deja leer la ruta 17 solo a una cuenta activa con rol COORDINADOR (BR-ACCESO-12) y no da secciones
nuevas, porque las del avance son las de secciones_visibles() (BR-AVANCE-02).

Desde la spec 026 (AD-436), puede_ver_tablero() deja leer la ruta 28 a una cuenta activa PROFESOR o COORDINADOR y la usa solo
app/rutas/tablero.py. El PROFESOR recibe lo que alcanza _ALCANCE, sus secciones de acceso.docente_seccion, y puede_ver_avance() no
cambia, así que las rutas 17, 19 a 22 y 29 siguen en 403 para él.

Desde la spec 027 (AD-455), puede_ver_evaluados() deja ver los códigos de los evaluados de las rutas 32 y 33 con el alcance de
puede_subir(), y la coordinación sin fila en la sección sigue en 403.

Desde la spec 025 (BR-ACCESO-29, AD-417), cursos_que_coordina() da los cursos cuyo R-18 escribe la cuenta en un periodo, con
la condición de puede_analizar_curso(), para el campo coordina_en_periodo_vigente de las rutas 1, 2 y 27.

Desde la spec 028 (BR-AVISOS-01), secciones_que_dicta() da a la ruta 34 las secciones de las que una cuenta recibe avisos, y
puede_fijar_fecha() deja la fecha límite de una carrera a su propia coordinación (ruta 38). En su entrega 2 (BR-MENSAJES-01),
parte_de_la_conversacion() dice de qué lado está una cuenta en una conversación (rutas 40 a 42) y PAREJAS da las de una cuenta a las
rutas 34 y 39, con la misma condición.

Las rutas de secciones, cargas, constancia y R-17 y el comando python -m abet_carga preguntan aquí
antes de leer o de escribir, y responden SIN_ALCANCE, el detail del 403 del contrato, cuando la
respuesta es no. Una sección que no existe da el mismo no que una ajena, así que conocer un
identificador ajeno no revela nada.

Cada función lee dentro de conexion.transaction(), que deja la conexión en el estado en que llegó.
Así una conexión sin transacción abierta sigue sin ella y puede pasar después a cargar(), que lo
exige. Las consultas leen solo acceso.usuario_autorizado, acceso.docente_seccion,
acceso.coordinacion_alcance y las tablas de organización y catálogo que db/plataforma/neon/crear_rol_app.sql deja leer al rol de la aplicación.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from psycopg import Connection
from psycopg.rows import class_row

SIN_ALCANCE = "La sección no está a su cargo."
# El 403 de la ruta 17 para quien no es la coordinación (BR-ACCESO-12 y BR-AVANCE-01, propuesta).
SOLO_COORDINACION = "Esta página es de la Coordinación."
# El 403 de las rutas 30 y 31 de la spec 022 para una cuenta de la coordinación que no escribe el análisis del curso (AD-343, propuesta).
SIN_ALCANCE_DEL_CURSO = "El curso no está a su cargo."
# El 403 de la ruta 38 de la spec 028, también para una carrera que no existe.
SIN_ALCANCE_DE_LA_CARRERA = "La carrera no está a su cargo."
# El 403 de las rutas 40 a 42 de la spec 028, también para un docente que no existe.
CONVERSACION_AJENA = "La conversación no está a su cargo."


@dataclass(frozen=True)
class SeccionVisible:
    """Sección que el usuario alcanza, con su asignatura y su número, sin datos de sus cargas."""

    seccion_id: int
    periodo: str
    asignatura: str
    asignatura_nombre: str
    numero: str


# Una sola condición de alcance para todas las funciones. %(usuario)s, %(coordinador_alcanza)s y %(docente_alcanza)s son
# parámetros de psycopg. La coordinación lee y reemplaza en su alcance (coordinador_alcanza). Con docente_alcanza, una cuenta
# COORDINADOR cuenta como profesor solo en la sección donde tiene fila en acceso.docente_seccion y que además está en su
# alcance, así que una fila fuera de su alcance no da nada (J-51 ligera, spec 016, BR-ACCESO-17 y BR-ACCESO-18).
_EN_EL_ALCANCE = """EXISTS (SELECT 1 FROM acceso.coordinacion_alcance ca
                   WHERE ca.usuario_id = u.usuario_id
                     AND ((ca.asignatura_id = s.asignatura_id AND ca.periodo_id = s.periodo_id)
                          OR EXISTS (SELECT 1 FROM abet.catalogo_vigencia v
                                     JOIN abet.plan_estudios pl ON pl.catalogo_version_id = v.catalogo_version_id
                                     WHERE v.carrera_id = ca.carrera_id AND v.periodo_id = s.periodo_id
                                       AND pl.asignatura_id = s.asignatura_id)))"""
_ASIGNADA = """EXISTS (SELECT 1 FROM acceso.docente_seccion d
                   WHERE d.usuario_id = u.usuario_id AND d.seccion_id = s.seccion_id)"""
_ALCANCE = f"""
FROM abet.seccion s
JOIN abet.periodo pe     ON pe.periodo_id = s.periodo_id
JOIN abet.asignatura a   ON a.asignatura_id = s.asignatura_id
JOIN acceso.usuario_autorizado u ON u.usuario_id = %(usuario)s AND u.activo
WHERE ((u.rol = 'PROFESOR'
       AND {_ASIGNADA})
   OR (u.rol = 'COORDINADOR' AND %(coordinador_alcanza)s
       AND {_EN_EL_ALCANCE})
   OR (u.rol = 'COORDINADOR' AND %(docente_alcanza)s
       AND {_ASIGNADA}
       AND {_EN_EL_ALCANCE}))
"""


def orden_de_seccion(numero: str) -> str:
    """El orden de una sección en SQL: primero las de solo cifras, por su número, y después el resto, por su texto.

    numero es varchar(5). Las cifras se rellenan con ceros en vez de convertirse a entero, así que ninguna sección puede dar error.
    """
    return f"CASE WHEN {numero} ~ '^[0-9]+$' THEN '0' || lpad({numero}, 5, '0') ELSE '1' || {numero} END"


_VISIBLES = (
    "SELECT s.seccion_id, pe.codigo AS periodo, a.codigo AS asignatura, a.nombre AS asignatura_nombre, s.numero"
    + _ALCANCE
    + " AND pe.codigo = %(periodo)s ORDER BY a.codigo, s.numero"
)
# Las secciones de varios periodos en una sola consulta, con el mismo alcance de _ALCANCE y sin la condición de un solo
# periodo de _VISIBLES (AD-250). Salen en orden de periodo, de asignatura y de número.
_VISIBLES_EN_PERIODOS = (
    "SELECT s.seccion_id, pe.codigo AS periodo, a.codigo AS asignatura, a.nombre AS asignatura_nombre, s.numero"
    + _ALCANCE
    + " AND pe.codigo = ANY(CAST(%(periodos)s AS text[])) ORDER BY pe.anio, pe.ciclo, a.codigo, s.numero"
)
_DICTA_EN_PERIODO = "SELECT 1" + _ALCANCE + " AND pe.codigo = %(periodo)s LIMIT 1"
_UNA = "SELECT 1" + _ALCANCE + " AND s.seccion_id = %(seccion)s"
_ALGUNAS = "SELECT s.seccion_id" + _ALCANCE + " AND s.seccion_id = ANY(CAST(%(secciones)s AS int[]))"
_PERIODOS = ("SELECT pe.codigo" + _ALCANCE
             + " GROUP BY pe.codigo, pe.anio, pe.ciclo ORDER BY pe.anio DESC, pe.ciclo DESC")
# Las carreras y las asignaturas de las filas de alcance de una cuenta COORDINADOR, sin repetidos y en orden.
_ALCANCE_DE_LA_CUENTA = """
SELECT u.rol,
       coalesce(array_agg(DISTINCT c.codigo ORDER BY c.codigo) FILTER (WHERE c.codigo IS NOT NULL), '{}') AS carreras,
       coalesce(array_agg(DISTINCT a.codigo ORDER BY a.codigo) FILTER (WHERE a.codigo IS NOT NULL), '{}') AS asignaturas
FROM acceso.usuario_autorizado u
LEFT JOIN acceso.coordinacion_alcance ca ON ca.usuario_id = u.usuario_id AND u.rol = 'COORDINADOR'
LEFT JOIN abet.carrera c    ON c.carrera_id = ca.carrera_id
LEFT JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
WHERE u.usuario_id = %s
GROUP BY u.rol
"""
# Solo una cuenta COORDINADOR activa con una fila de asignatura del curso y el periodo escribe el análisis del curso (AD-343,
# enmendada por J-191 el 2026-12-15). Una fila de carrera, también la de la carrera de las cargas, solo lo lee.
_ESCRIBE_EL_CURSO = """
SELECT 1
FROM acceso.usuario_autorizado u
JOIN acceso.coordinacion_alcance ca ON ca.usuario_id = u.usuario_id
JOIN abet.periodo pe                ON pe.codigo = %(periodo)s
JOIN abet.asignatura a              ON a.codigo = %(asignatura)s
WHERE u.usuario_id = %(usuario)s AND u.activo AND u.rol = 'COORDINADOR'
  AND ca.asignatura_id = a.asignatura_id AND ca.periodo_id = pe.periodo_id
"""
# Spec 025 (FR-276, AD-417 y BR-ACCESO-29). Los cursos cuyo R-18 escribe la cuenta en el periodo, con la misma condición de
# _ESCRIBE_EL_CURSO: una cuenta COORDINADOR activa con una fila de asignatura de ese periodo. Una fila de carrera no cuenta.
_CURSOS_QUE_COORDINA = """
SELECT DISTINCT a.codigo
FROM acceso.usuario_autorizado u
JOIN acceso.coordinacion_alcance ca ON ca.usuario_id = u.usuario_id
JOIN abet.periodo pe                ON pe.periodo_id = ca.periodo_id
JOIN abet.asignatura a              ON a.asignatura_id = ca.asignatura_id
WHERE u.usuario_id = %(usuario)s AND u.activo AND u.rol = 'COORDINADOR' AND pe.codigo = %(periodo)s
ORDER BY a.codigo
"""
# Spec 028 (FR-362). La fecha límite de una carrera la fija solo una cuenta COORDINADOR activa con la fila de esa carrera.
_COORDINA_LA_CARRERA = """
SELECT 1
FROM acceso.usuario_autorizado u
JOIN acceso.coordinacion_alcance ca ON ca.usuario_id = u.usuario_id
JOIN abet.carrera c                 ON c.carrera_id = ca.carrera_id
WHERE u.usuario_id = %s AND u.activo AND u.rol = 'COORDINADOR' AND c.codigo = %s
"""
# Spec 028 (AD-505 y FR-373). Las conversaciones de una cuenta en un periodo, una fila por curso y docente, con su lado. coordinacion usa
# la condición de _ESCRIBE_EL_CURSO y docente la de puede_subir(). Quien cumple las dos es solo coordinación. A la coordinación le quedan
# las conversaciones con mensajes de quien ya no es docente del curso, sin secciones. Una conversación sin mensajes no cuenta, porque
# la ruta 41 la crea antes de comprobar el permiso. asignatura es nula para todos los cursos.
PAREJAS = f"""
WITH curso AS MATERIALIZED (
    SELECT pe.periodo_id, a.asignatura_id, a.codigo
    FROM abet.periodo pe, abet.asignatura a
    WHERE pe.codigo = %(periodo)s AND (%(asignatura)s::text IS NULL OR a.codigo = %(asignatura)s)
), coordinacion AS MATERIALIZED (
    SELECT ca.usuario_id, c.periodo_id, c.asignatura_id, ca.asignado_en
    FROM curso c
    JOIN acceso.coordinacion_alcance ca ON ca.asignatura_id = c.asignatura_id AND ca.periodo_id = c.periodo_id
    JOIN acceso.usuario_autorizado u    ON u.usuario_id = ca.usuario_id
    WHERE u.activo AND u.rol = 'COORDINADOR'
), docente AS MATERIALIZED (
    SELECT s.periodo_id, s.asignatura_id, u.usuario_id, array_agg(s.numero::text ORDER BY {orden_de_seccion("s.numero")}) AS secciones
    FROM curso c
    JOIN abet.seccion s              ON s.periodo_id = c.periodo_id AND s.asignatura_id = c.asignatura_id
    JOIN acceso.docente_seccion ds   ON ds.seccion_id = s.seccion_id
    JOIN acceso.usuario_autorizado u ON u.usuario_id = ds.usuario_id
    WHERE u.activo AND (u.rol = 'PROFESOR' OR (u.rol = 'COORDINADOR' AND {_EN_EL_ALCANCE}))
      AND NOT EXISTS (SELECT 1 FROM coordinacion k WHERE k.usuario_id = u.usuario_id AND k.asignatura_id = s.asignatura_id)
    GROUP BY s.periodo_id, s.asignatura_id, u.usuario_id
), pareja AS (
    SELECT periodo_id, asignatura_id, usuario_id AS profesor_id, secciones FROM docente
    UNION ALL
    SELECT v.periodo_id, v.asignatura_id, v.profesor_id, '{{}}'::text[]
    FROM curso c
    JOIN acceso.conversacion v ON v.periodo_id = c.periodo_id AND v.asignatura_id = c.asignatura_id
    WHERE v.carrera_id IS NULL
      AND EXISTS (SELECT 1 FROM acceso.mensaje m WHERE m.conversacion_id = v.conversacion_id)
      AND NOT EXISTS (SELECT 1 FROM docente d WHERE d.usuario_id = v.profesor_id AND d.asignatura_id = v.asignatura_id)
)
SELECT p.periodo_id, p.asignatura_id, c.codigo AS asignatura, p.profesor_id, p.secciones, v.conversacion_id,
       CASE WHEN yo.usuario_id IS NULL THEN 'PROFESOR' ELSE 'COORDINACION' END AS lado, yo.asignado_en,
       EXISTS (SELECT 1 FROM coordinacion k WHERE k.asignatura_id = p.asignatura_id) AS con_coordinacion
FROM pareja p
JOIN curso c               ON c.periodo_id = p.periodo_id AND c.asignatura_id = p.asignatura_id
LEFT JOIN coordinacion yo  ON yo.asignatura_id = p.asignatura_id AND yo.usuario_id = %(usuario)s
LEFT JOIN acceso.conversacion v ON v.periodo_id = p.periodo_id AND v.asignatura_id = p.asignatura_id AND v.profesor_id = p.profesor_id
    AND v.carrera_id IS NULL
WHERE (yo.usuario_id IS NOT NULL AND p.profesor_id <> %(usuario)s)
   OR (yo.usuario_id IS NULL AND p.profesor_id = %(usuario)s AND p.secciones <> '{{}}')
"""
_UNA_PAREJA = f"SELECT * FROM ({PAREJAS}) p WHERE p.lado = %(lado)s AND p.profesor_id = %(profesor)s"
# FR-392 y FR-393. Solo la fila del curso o la de la carrera del plan vigente dan acceso.
# Si la misma cuenta tiene las dos filas, prevalece la del curso y se exige otra cuenta de carrera.
HILOS_CON_LA_CARRERA = """
WITH alcances AS MATERIALIZED (
    SELECT ca.*
    FROM acceso.coordinacion_alcance ca
    JOIN acceso.usuario_autorizado u USING (usuario_id)
    WHERE u.activo AND u.rol = 'COORDINADOR'
), partes AS (
    SELECT v.periodo_id, pl.asignatura_id, a.codigo AS asignatura, v.carrera_id, c.codigo AS carrera,
           c.nombre AS carrera_nombre, h.conversacion_id,
           CASE WHEN curso.usuario_id = %(usuario)s THEN 'COORDINACION' ELSE 'CARRERA' END AS lado,
           CASE WHEN curso.usuario_id = %(usuario)s THEN curso.asignado_en ELSE direccion.asignado_en END AS asignado_en,
           CASE WHEN curso.usuario_id = %(usuario)s THEN EXISTS (
               SELECT 1 FROM alcances otra WHERE otra.carrera_id = v.carrera_id AND otra.usuario_id <> %(usuario)s
           ) ELSE curso.usuario_id IS NOT NULL END AS con_otra_parte
    FROM abet.catalogo_vigencia v
    JOIN abet.plan_estudios pl USING (catalogo_version_id)
    JOIN abet.periodo pe USING (periodo_id)
    JOIN abet.asignatura a USING (asignatura_id)
    JOIN abet.carrera c ON c.carrera_id = v.carrera_id
    LEFT JOIN alcances curso ON curso.asignatura_id = pl.asignatura_id AND curso.periodo_id = v.periodo_id
    LEFT JOIN alcances direccion ON direccion.carrera_id = v.carrera_id AND direccion.usuario_id = %(usuario)s
    LEFT JOIN acceso.conversacion h ON h.periodo_id = v.periodo_id AND h.asignatura_id = pl.asignatura_id
                                    AND h.carrera_id = v.carrera_id
    WHERE pe.codigo = %(periodo)s
      AND (%(asignatura)s::text IS NULL OR a.codigo = %(asignatura)s)
      AND (%(carrera)s::text IS NULL OR c.codigo = %(carrera)s)
      AND (curso.usuario_id = %(usuario)s OR direccion.usuario_id IS NOT NULL)
)
SELECT p.* FROM partes p
WHERE p.con_otra_parte OR EXISTS (SELECT 1 FROM acceso.mensaje m WHERE m.conversacion_id = p.conversacion_id)
"""
_COORDINACION_ACTIVA = ("SELECT 1 FROM acceso.usuario_autorizado"
                        " WHERE usuario_id = %s AND activo AND rol = 'COORDINADOR'")
# Spec 026 (AD-436). El guardián de la ruta 28 deja pasar también al PROFESOR activo.
_TABLERO_ACTIVO = ("SELECT 1 FROM acceso.usuario_autorizado"
                   " WHERE usuario_id = %s AND activo AND rol IN ('PROFESOR', 'COORDINADOR')")


@dataclass(frozen=True)
class Alcance:
    """Alcance de una cuenta para GET /api/sesion (BR-ACCESO-13), sin datos de personas.

    tipo es SECCIONES para el PROFESOR, CARRERA para una cuenta COORDINADOR con al menos una fila de carrera o sin
    filas, y CURSO para una cuenta COORDINADOR con solo filas de asignatura.
    """

    tipo: str
    carreras: tuple[str, ...]
    asignaturas: tuple[str, ...]


@dataclass(frozen=True)
class Parte:
    """El lado de una cuenta en una conversación, con lo que se sabe de la otra parte (spec 028, FR-373).

    secciones son las que dicta el docente, vacía si ya no dicta el curso. conversacion_id es None si la conversación todavía no existe.
    asignado_en es la hora en que la cuenta recibió la coordinación, y es None del lado del docente.
    """

    periodo_id: int
    asignatura_id: int
    asignatura: str
    profesor_id: int
    secciones: list[str]
    conversacion_id: int | None
    lado: str
    asignado_en: datetime | None
    con_coordinacion: bool


    @property
    def puede_escribir(self) -> bool:
        return bool(self.secciones) and self.con_coordinacion


@dataclass(frozen=True)
class ParteDelHilo:
    periodo_id: int
    asignatura_id: int
    asignatura: str
    carrera_id: int
    carrera: str
    carrera_nombre: str
    conversacion_id: int | None
    lado: str
    asignado_en: datetime
    con_otra_parte: bool

    @property
    def puede_escribir(self) -> bool:
        return self.con_otra_parte


def secciones_visibles(conexion: Connection[Any], usuario_id: int, periodo: str) -> list[SeccionVisible]:
    """Secciones del periodo que el usuario ve, por asignatura y número (BR-ACCESO-07)."""
    parametros = {"usuario": usuario_id, "periodo": periodo, "coordinador_alcanza": True, "docente_alcanza": False}
    with conexion.transaction(), conexion.cursor(row_factory=class_row(SeccionVisible)) as cursor:
        return cursor.execute(_VISIBLES, parametros).fetchall()


def secciones_visibles_en_periodos(
    conexion: Connection[Any], usuario_id: int, periodos: Sequence[str],
) -> list[SeccionVisible]:
    """Secciones de los periodos dados que el usuario ve, por periodo, asignatura y número (AD-250, ruta 28).

    Es secciones_visibles() sin repetir la consulta por periodo: usa la misma condición de alcance, así que el tablero y las
    demás rutas no discrepan. Con periodos vacíos, o con un usuario inactivo o que no existe, la lista sale vacía.
    """
    parametros = {"usuario": usuario_id, "periodos": list(periodos), "coordinador_alcanza": True,
                  "docente_alcanza": False}
    with conexion.transaction(), conexion.cursor(row_factory=class_row(SeccionVisible)) as cursor:
        return cursor.execute(_VISIBLES_EN_PERIODOS, parametros).fetchall()


def periodos_visibles(conexion: Connection[Any], usuario_id: int) -> list[str]:
    """Periodos con al menos una sección que el usuario ve, del más reciente al más antiguo (BR-PERIODO-05)."""
    parametros = {"usuario": usuario_id, "coordinador_alcanza": True, "docente_alcanza": False}
    with conexion.transaction():
        return [fila[0] for fila in conexion.execute(_PERIODOS, parametros).fetchall()]


def alcance_de(conexion: Connection[Any], usuario_id: int) -> Alcance:
    """Tipo de alcance de la cuenta y los códigos de carrera y de asignatura de sus filas (BR-ACCESO-13)."""
    with conexion.transaction():
        fila = conexion.execute(_ALCANCE_DE_LA_CUENTA, (usuario_id,)).fetchone()
    if fila is None or fila[0] != "COORDINADOR":
        return Alcance("SECCIONES", (), ())
    carreras, asignaturas = tuple(fila[1]), tuple(fila[2])
    return Alcance("CURSO" if asignaturas and not carreras else "CARRERA", carreras, asignaturas)


def puede_ver_avance(conexion: Connection[Any], usuario_id: int) -> bool:
    """Si el usuario lee el avance de la ruta 17, solo una cuenta activa con rol COORDINADOR (BR-ACCESO-12)."""
    with conexion.transaction():
        return conexion.execute(_COORDINACION_ACTIVA, (usuario_id,)).fetchone() is not None


def puede_ver_tablero(conexion: Connection[Any], usuario_id: int) -> bool:
    """Si el usuario lee la ruta 28, una cuenta activa con rol PROFESOR o COORDINADOR (spec 026, AD-436 y FR-308).

    La usa solo app/rutas/tablero.py. No amplía puede_ver_avance(), que sigue cerrado al PROFESOR en las rutas 17, 19 a 22 y 29, y no
    da secciones: las del tablero son las de secciones_visibles_en_periodos(), que para el PROFESOR son las suyas.
    """
    with conexion.transaction():
        return conexion.execute(_TABLERO_ACTIVO, (usuario_id,)).fetchone() is not None


def puede_subir(conexion: Connection[Any], usuario_id: int, seccion_id: int) -> bool:
    """Si el usuario sube un export en la sección (BR-ACCESO-08 y BR-ACCESO-17).

    Sube el profesor asignado y, desde la spec 016 (J-51 ligera), una cuenta COORDINADOR con fila en
    acceso.docente_seccion en una sección que está también en su alcance de coordinación. La coordinación sin esa fila sigue
    sin subir una carga nueva.
    """
    return _alcanza(conexion, usuario_id, seccion_id, coordinador_alcanza=False, docente_alcanza=True)


def secciones_donde_sube(conexion: Connection[Any], usuario_id: int, secciones: list[int]) -> set[int]:
    """Las secciones dadas donde puede_subir() es verdadero para el usuario, en una sola consulta (BR-ACCESO-17).

    Usa la misma condición de _ALCANCE que puede_subir(), así que el campo puede_subir de la ruta 4 y la ruta 5 nunca
    discrepan.
    """
    parametros = {"usuario": usuario_id, "secciones": secciones, "coordinador_alcanza": False, "docente_alcanza": True}
    with conexion.transaction():
        return {fila[0] for fila in conexion.execute(_ALGUNAS, parametros).fetchall()}


def secciones_que_dicta(conexion: Connection[Any], usuario_id: int, periodo: str) -> list[SeccionVisible]:
    """Secciones del periodo que la cuenta dicta, por asignatura y número, con el alcance docente de puede_subir() (spec 028, FR-356)."""
    parametros = {"usuario": usuario_id, "periodo": periodo, "coordinador_alcanza": False, "docente_alcanza": True}
    with conexion.transaction(), conexion.cursor(row_factory=class_row(SeccionVisible)) as cursor:
        return cursor.execute(_VISIBLES, parametros).fetchall()


def dicta_en_periodo(conexion: Connection[Any], usuario_id: int, periodo: str) -> bool:
    """Aplica el alcance docente de puede_subir a las secciones del periodo (J-46, spec 007)."""
    parametros = {"usuario": usuario_id, "periodo": periodo, "coordinador_alcanza": False, "docente_alcanza": True}
    with conexion.transaction():
        return conexion.execute(_DICTA_EN_PERIODO, parametros).fetchone() is not None


def puede_reemplazar(conexion: Connection[Any], usuario_id: int, seccion_id: int) -> bool:
    """Si el usuario reemplaza la carga publicada de la sección (corte 2, BR-ACCESO-08, BR-CARGA-19 y D-11).

    El profesor reemplaza en sus secciones y el coordinador en cualquiera de su alcance, también la coordinación de un
    curso en su curso (valor provisional de D-52), así que el alcance es el de la lectura. Vive aparte de puede_leer() porque D-11 sigue abierta y puede fijar otro alcance o un plazo.
    """
    return _alcanza(conexion, usuario_id, seccion_id, coordinador_alcanza=True)


def puede_leer(conexion: Connection[Any], usuario_id: int, seccion_id: int) -> bool:
    """Si el usuario lee la sección, sus cargas, su constancia y su R-17 (BR-ACCESO-07 y BR-ACCESO-08)."""
    return _alcanza(conexion, usuario_id, seccion_id, coordinador_alcanza=True)


def puede_declarar(conexion: Connection[Any], usuario_id: int, seccion_id: int) -> bool:
    """Si el usuario escribe el borrador y la declaración del análisis por indicador de la sección (BR-MEJORA-05).

    Escribe el profesor asignado en acceso.docente_seccion y, desde la spec 016 (J-51 ligera, BR-ACCESO-17), una cuenta
    COORDINADOR en la sección donde tiene esa fila dentro de su alcance. El resto de la coordinación lee con puede_leer() sin
    escribir (J-33 y AD-09). Vive aparte de puede_subir(), aunque hoy tenga su mismo alcance, porque la escritura del
    coordinador de curso o de área queda para el R-18 (D-42).
    """
    return _alcanza(conexion, usuario_id, seccion_id, coordinador_alcanza=False, docente_alcanza=True)


def puede_ver_evaluados(conexion: Connection[Any], usuario_id: int, seccion_id: int) -> bool:
    """Si el usuario ve los códigos de los evaluados de la sección y guarda la revisión de sus trabajos (spec 027, AD-455).

    Tiene el alcance de puede_subir(): el profesor asignado y una cuenta COORDINADOR con fila en acceso.docente_seccion dentro de
    su alcance. La coordinación sin esa fila lee la sección con puede_leer() y recibe solo cuentas en la ruta 17, nunca los códigos.
    Vive aparte de puede_subir() para que cambiar quién sube no cambie quién ve códigos de estudiantes.
    """
    return _alcanza(conexion, usuario_id, seccion_id, coordinador_alcanza=False, docente_alcanza=True)


def puede_analizar_curso(conexion: Connection[Any], usuario_id: int, periodo: str, asignatura: str) -> bool:
    """Si el usuario escribe el borrador y la declaración del análisis del curso en el periodo (spec 022, AD-343 y J-191).

    Escribe solo una cuenta COORDINADOR activa con una fila de asignatura del curso y del periodo: cada coordinación de curso hace
    su R-18 con todas sus secciones (J-191, 2026-12-15). Una fila de carrera, también la de la carrera de las cargas, lo lee con
    puede_leer() y no lo firma, y el profesor nunca escribe, aunque dicte una sección del curso. periodo y asignatura son los
    códigos que la ruta ya validó.
    """
    parametros = {"usuario": usuario_id, "periodo": periodo, "asignatura": asignatura}
    with conexion.transaction():
        return conexion.execute(_ESCRIBE_EL_CURSO, parametros).fetchone() is not None


def puede_fijar_fecha(conexion: Connection[Any], usuario_id: int, carrera: str) -> bool:
    """Si el usuario lee y fija la fecha límite de la carrera, con la fila de esa carrera en su alcance (spec 028, FR-362).

    No se apoya en alcance_de(), que da CARRERA también a una cuenta COORDINADOR sin filas. La coordinación de un curso no la fija.
    """
    with conexion.transaction():
        return conexion.execute(_COORDINA_LA_CARRERA, (usuario_id, carrera)).fetchone() is not None


def parte_de_la_conversacion(conexion: Connection[Any], usuario_id: int, periodo: str, asignatura: str,
                             profesor: int | None) -> Parte | None:
    """El lado de la cuenta en la conversación, o None si no es parte (spec 028, FR-373, AD-505).

    Sin profesor la cuenta pregunta como docente por la suya, y con él como coordinación por la de ese docente. Una conversación ajena,
    una de un docente que no existe y una de quien dejó el curso sin mensajes dan el mismo None.
    """
    parametros = {"usuario": usuario_id, "periodo": periodo, "asignatura": asignatura,
                  "profesor": usuario_id if profesor is None else profesor, "lado": "PROFESOR" if profesor is None else "COORDINACION"}
    with conexion.transaction(), conexion.cursor(row_factory=class_row(Parte)) as cursor:
        return cursor.execute(_UNA_PAREJA, parametros).fetchone()


def parte_del_hilo_con_la_carrera(conexion: Connection[Any], usuario_id: int, periodo: str, asignatura: str,
                                 carrera: str) -> ParteDelHilo | None:
    """El lado de la cuenta en el hilo del curso y la carrera, según las asignaciones vigentes."""
    parametros = {"usuario": usuario_id, "periodo": periodo, "asignatura": asignatura, "carrera": carrera}
    with conexion.transaction(), conexion.cursor(row_factory=class_row(ParteDelHilo)) as cursor:
        return cursor.execute(HILOS_CON_LA_CARRERA, parametros).fetchone()


def cursos_que_coordina(conexion: Connection[Any], usuario_id: int, periodo: str) -> list[str]:
    """Los códigos de asignatura donde puede_analizar_curso() es verdadero en el periodo, ordenados y sin repetidos (FR-276).

    Es el campo coordina_en_periodo_vigente de las rutas 1, 2 y 27, en una sola consulta. Un PROFESOR, una cuenta inactiva o una
    COORDINADOR sin filas de asignatura del periodo reciben una lista vacía, también con filas de carrera (BR-ACCESO-29).
    """
    with conexion.transaction():
        return [codigo for (codigo,) in conexion.execute(_CURSOS_QUE_COORDINA, {"usuario": usuario_id, "periodo": periodo})]


def _alcanza(conexion: Connection[Any], usuario_id: int, seccion_id: int, *, coordinador_alcanza: bool,
             docente_alcanza: bool = False) -> bool:
    parametros = {"usuario": usuario_id, "seccion": seccion_id, "coordinador_alcanza": coordinador_alcanza,
                  "docente_alcanza": docente_alcanza}
    with conexion.transaction():
        return conexion.execute(_UNA, parametros).fetchone() is not None
