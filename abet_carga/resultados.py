"""Meta, cifras, semáforo y hallazgo por indicador (specs 004 y 005) y resumen del curso (spec 009).

Las reglas de la meta y de las cifras viven en specs/features/resultados/resultados.spec.md. Este módulo no conoce
FastAPI. Sus funciones, salvo resumen_del_curso() (punto 5), son puras y las usan la ruta GET /api/resultados
(app/rutas/resultados.py) y el plan de acción del bloque II del R-17 (_plan_de_accion de abet_carga/r17.py), así que la
pantalla P6 y el R-17 de una carga deciden la meta con la misma regla.

1. en_meta() dice si el logro de un indicador de desempeño (performance indicator, PI) llega a la meta. Es verdadero
   cuando el porcentaje sobre los calificados es mayor o igual que la meta, falso cuando es menor y None cuando falta
   alguno de los dos, como en un PI sin calificaciones o en un conjunto de reglas sin META_LOGRO definida.
2. cifra() convierte un Decimal de abet.v_r17_por_pi, que la vista ya redondea a un decimal con ROUND(…, 1), en el
   número de JavaScript Object Notation (JSON) que viaja por la API, y deja None como None, nunca como 0.
3. semaforo() usa en_meta() y el corte rojo. Por debajo de la meta, solo hay AMBAR si el corte está definido
   y el logro lo alcanza. tipo_de_registro() asigna el tipo de registro a cada color.
4. redactar_hallazgo() expresa el logro y la meta con un decimal y nombra el nivel esperado según la escala
   de la celda B40 del R-17. Si las reglas están incompletas, ese aviso tiene prioridad sobre la falta de calificaciones.
   Las reglas del semáforo, del registro y del hallazgo están en specs/features/mejora/mejora.spec.md.
5. resumen_del_curso() es la consulta de la ruta 20 GET /api/resumen-curso (spec 009, US-91, BR-RESULTADOS-12 a
   BR-RESULTADOS-14). Lee en la transacción que le da la ruta, sin escribir, y arma un elemento por PI del plan con la
   suma de los conteos de abet.v_r17_por_pi de las cargas PUBLICADA, nunca el promedio de los porcentajes. El porcentaje
   sale de logrados entre calificados con ROUND(numeric, 1) y el promedio de calificación de la suma de cada nivel por su
   conteo entre la suma de los conteos con ROUND(numeric, 2), los dos en PostgreSQL. en_meta() decide la meta del curso y de
   cada sección sobre el porcentaje ya redondeado. Si las cargas del PI traen metas distintas, o niveles esperados
   distintos, la meta, el nivel esperado y lo que depende de ellos del curso quedan en None.
   cifras_del_curso() (spec 016, BR-R18-03) es la parte que lee: da el plan y las filas crudas, con Decimal y los niveles 1 a 4 de
   cada sección, y resumen_del_curso() se arma sobre ella sin cambiar la lista cerrada de claves de la ruta 20. El R-18
   propuesto de abet_carga/r18.py usa la misma función y no repite su SQL.
6. cursos_con_plan() es la consulta de la ruta 21 GET /api/resumen-curso/cursos (spec 009, US-93). Da el código y el nombre
   de cada curso de las secciones dadas que tiene plan de medición en el periodo de la sección, en orden de código.
7. alumnos_para_la_meta() y cifras_de_la_meta() son las tres cifras de la meta de las rutas 12 y 13 (spec 015, US-124,
   BR-RESULTADOS-20). alumnos_para_la_meta() da el menor número de alumnos n, entre 0 y los calificados, cuyo
   ROUND(100 × n / calificados, 1) llega a la meta, con Decimal y la mitad hacia arriba, que es el redondeo de numeric de
   PostgreSQL en abet.v_r17_por_pi. La meta entra como el Decimal de la vista y nunca como el float de cifra(), porque 13 de
   16 da 81,25, que numeric sube a 81,3 y un float deja en 81,2. cifras_de_la_meta() devuelve, en este orden,
   alumnos_para_la_meta, faltan_para_la_meta (el mayor entre 0 y lo que pide la meta menos los logrados) y pasa_la_meta_por
   (el mayor entre 0 y los logrados menos lo que pide la meta), y las tres son None si y solo si en_meta() es None.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from psycopg import Connection
from psycopg.rows import dict_row

ESCALA = {1: "No satisfactorio", 2: "En proceso", 3: "Satisfactorio", 4: "Sobresaliente"}


def en_meta(logro: Decimal | None, meta: Decimal | None) -> bool | None:
    """Si el logro llega a la meta o la supera, o None si falta el logro o la meta (BR-RESULTADOS-06)."""
    if logro is None or meta is None:
        return None
    return logro >= meta


def alumnos_para_la_meta(calificados: int, meta: Decimal) -> int:
    """Menor n entre 0 y calificados con ROUND(100 × n / calificados, 1) mayor o igual que la meta (BR-RESULTADOS-20).

    meta es el Decimal meta_logro_pct de la vista, en porcentaje. Con calificados mayores que 0 y una meta de hasta 100,
    como las deja ck_parametro_valor_meta_logro, n = calificados siempre llega, así que la búsqueda termina.
    """
    n = 0
    while (Decimal(100) * n / calificados).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) < meta:
        n += 1
    return n


def cifras_de_la_meta(logrados: int | None, calificados: int, logro: Decimal | None,
                      meta: Decimal | None) -> tuple[int | None, int | None, int | None]:
    """(alumnos_para_la_meta, faltan_para_la_meta, pasa_la_meta_por), nulas si y solo si en_meta() es None."""
    if en_meta(logro, meta) is None or logrados is None or meta is None:
        return None, None, None
    pide = alumnos_para_la_meta(calificados, meta)
    return pide, max(0, pide - logrados), max(0, logrados - pide)


def cifra(valor: Decimal | None) -> float | None:
    """Porcentaje o meta de la vista como número JSON, 63,6 como 63.6, y el nulo como None (BR-RESULTADOS-05)."""
    return float(valor) if valor is not None else None


def semaforo(logro: Decimal | None, meta: Decimal | None, corte: Decimal | None) -> str:
    """VERDE, AMBAR, ROJO o SIN_DATO del indicador; corte None (CORTE_ROJO PENDIENTE) nunca da AMBAR (BR-MEJORA-02)."""
    if logro is None or meta is None:
        return "SIN_DATO"
    if en_meta(logro, meta):
        return "VERDE"
    if corte is not None and logro >= corte:
        return "AMBAR"
    return "ROJO"


def tipo_de_registro(semaforo: str) -> str | None:
    """BUENA_PRACTICA para VERDE, OPORTUNIDAD_MEJORA para AMBAR y ROJO, None para SIN_DATO (BR-MEJORA-03)."""
    if semaforo == "VERDE":
        return "BUENA_PRACTICA"
    if semaforo in ("AMBAR", "ROJO"):
        return "OPORTUNIDAD_MEJORA"
    return None


def redactar_hallazgo(pi: str, logro: Decimal | None, meta: Decimal | None, nivel_esperado: int | None) -> str:
    """Texto del hallazgo de un PI con coma decimal y un decimal; sin punto final solo en el caso con cifras."""
    if meta is None or nivel_esperado is None:
        return f"{pi}: el conjunto de reglas no define la meta o el nivel esperado."
    if logro is None:
        return f"{pi}: sin calificaciones en esta carga."
    logro_pct = f"{logro:.1f}".replace(".", ",")
    meta_pct = f"{meta:.1f}".replace(".", ",")
    return f"{pi}: {logro_pct} % en {ESCALA[nivel_esperado]} o más, meta {meta_pct} %"


# Resumen del curso, ruta 20 (spec 009, US-91)

# Los PI del plan de las secciones dadas, uno por SO y PI aunque dos carreras repitan el código, en orden de SO y de PI.
_PI_DEL_CURSO = """
SELECT DISTINCT p.so_numero AS so, p.numero, p.codigo AS pi
FROM abet.seccion s
JOIN abet.plan_medicion pm ON pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id
JOIN abet.pi p             ON p.pi_id = pm.pi_id
WHERE s.seccion_id = ANY(CAST(%(secciones)s AS int[]))
ORDER BY p.so_numero, p.numero
"""

# Las cifras de cada carga PUBLICADA de las secciones dadas y su promedio, de la vista del R-17. El promedio es la suma de
# cada nivel por su conteo entre la suma de los conteos, con numeric, y queda nulo sin calificados.
_CIFRAS_POR_SECCION = """
SELECT c.seccion_id, c.carga_id, v.so, v.pi, v.n_nivel_1, v.n_nivel_2, v.n_nivel_3, v.n_nivel_4,
       v.n_esperado_o_superior, v.n_sin_evidencia, v.n_total, v.pct_logro_sobre_calificados,
       ROUND(CAST(v.n_nivel_1 + 2 * v.n_nivel_2 + 3 * v.n_nivel_3 + 4 * v.n_nivel_4 AS numeric)
             / NULLIF(v.n_nivel_1 + v.n_nivel_2 + v.n_nivel_3 + v.n_nivel_4, 0), 2) AS promedio_nivel,
       v.meta_logro_pct, v.nivel_esperado, v.provisional
FROM abet.carga c
JOIN abet.v_r17_por_pi v ON v.carga_id = c.carga_id
WHERE c.seccion_id = ANY(CAST(%(secciones)s AS int[])) AND c.estado = 'PUBLICADA'
"""

# La suma de los conteos de esas cargas por PI. Los logrados, el nivel esperado y la meta quedan nulos si las cargas no
# coinciden, porque dos escalas o dos metas no se suman ni se comparan.
_CIFRAS_DEL_CURSO = """
SELECT v.so, v.pi,
       SUM(v.n_nivel_1) AS n_nivel_1, SUM(v.n_nivel_2) AS n_nivel_2, SUM(v.n_nivel_3) AS n_nivel_3,
       SUM(v.n_nivel_4) AS n_nivel_4,
       CASE WHEN COUNT(v.n_esperado_o_superior) = COUNT(*) AND COUNT(DISTINCT v.nivel_esperado) = 1
            THEN SUM(v.n_esperado_o_superior) END AS logrados,
       SUM(v.n_sin_evidencia) AS sin_evidencia, SUM(v.n_total) AS total,
       SUM(v.n_total - v.n_sin_evidencia) AS calificados,
       CASE WHEN COUNT(v.n_esperado_o_superior) = COUNT(*) AND COUNT(DISTINCT v.nivel_esperado) = 1
            THEN ROUND(100.0 * SUM(v.n_esperado_o_superior) / NULLIF(SUM(v.n_total - v.n_sin_evidencia), 0), 1)
       END AS pct_sobre_calificados,
       ROUND(CAST(SUM(v.n_nivel_1 + 2 * v.n_nivel_2 + 3 * v.n_nivel_3 + 4 * v.n_nivel_4) AS numeric)
             / NULLIF(SUM(v.n_nivel_1 + v.n_nivel_2 + v.n_nivel_3 + v.n_nivel_4), 0), 2) AS promedio_nivel,
       bool_or(v.provisional) AS provisional,
       CASE WHEN COUNT(v.nivel_esperado) = COUNT(*) AND COUNT(DISTINCT v.nivel_esperado) = 1
            THEN MAX(v.nivel_esperado) END AS nivel_esperado,
       CASE WHEN COUNT(v.meta_logro_pct) = COUNT(*) AND COUNT(DISTINCT v.meta_logro_pct) = 1
            THEN MAX(v.meta_logro_pct) END AS meta_logro_pct
FROM abet.carga c
JOIN abet.v_r17_por_pi v ON v.carga_id = c.carga_id
WHERE c.seccion_id = ANY(CAST(%(secciones)s AS int[])) AND c.estado = 'PUBLICADA'
GROUP BY v.so, v.pi
"""


def _entero(valor: Any) -> int | None:
    """Conteo de PostgreSQL, que SUM entrega como numeric, como int, y el nulo como None."""
    return int(valor) if valor is not None else None


def _seccion_del_resumen(seccion_id: int, numero: str, fila: dict[str, Any] | None) -> dict[str, Any]:
    """Una sección del resumen, con la lista cerrada de claves de la ruta 20 y nulos sin carga publicada."""
    if fila is None:
        return {"seccion_id": seccion_id, "numero": numero, "estado": "SIN_CARGA", "carga_id": None, "logrados": None,
                "calificados": None, "sin_evidencia": None, "pct_sobre_calificados": None, "promedio_nivel": None,
                "en_meta": None}
    logro = fila["pct_logro_sobre_calificados"]
    return {"seccion_id": seccion_id, "numero": numero, "estado": "PUBLICADA", "carga_id": fila["carga_id"],
            "logrados": fila["n_esperado_o_superior"], "calificados": fila["n_total"] - fila["n_sin_evidencia"],
            "sin_evidencia": fila["n_sin_evidencia"], "pct_sobre_calificados": cifra(logro),
            "promedio_nivel": cifra(fila["promedio_nivel"]), "en_meta": en_meta(logro, fila["meta_logro_pct"])}


def _conteo_de_secciones(secciones: list[dict[str, Any]]) -> dict[str, int]:
    """Secciones en la meta y debajo de ella solo entre las publicadas, y sin_dato con las que no dan un veredicto."""
    publicadas = [s for s in secciones if s["estado"] == "PUBLICADA"]
    en = sum(1 for s in publicadas if s["en_meta"] is True)
    debajo = sum(1 for s in publicadas if s["en_meta"] is False)
    return {"total": len(secciones), "publicadas": len(publicadas), "en_meta": en, "debajo_de_la_meta": debajo,
            "sin_dato": len(secciones) - en - debajo}


def _curso_del_resumen(fila: dict[str, Any] | None) -> dict[str, Any]:
    """Cifras del curso en un PI. Sin cargas publicadas, los conteos valen 0 y el porcentaje, el promedio y en_meta, None."""
    if fila is None:
        return {"estudiantes_por_nivel": [0, 0, 0, 0], "logrados": 0, "calificados": 0, "sin_evidencia": 0, "total": 0,
                "pct_sobre_calificados": None, "promedio_nivel": None, "en_meta": None}
    logro = fila["pct_sobre_calificados"]
    return {"estudiantes_por_nivel": [int(fila[f"n_nivel_{n}"]) for n in (1, 2, 3, 4)],
            "logrados": _entero(fila["logrados"]), "calificados": int(fila["calificados"]),
            "sin_evidencia": int(fila["sin_evidencia"]), "total": int(fila["total"]),
            "pct_sobre_calificados": cifra(logro), "promedio_nivel": cifra(fila["promedio_nivel"]),
            "en_meta": en_meta(logro, fila["meta_logro_pct"])}


@dataclass(frozen=True)
class CifrasDelCurso:
    """Filas crudas de un curso en una instantánea, con Decimal tal como las da PostgreSQL (spec 016, AD-177).

    plan trae un elemento por PI del plan con so, numero y pi, en orden de SO y PI. por_seccion trae la fila de la vista de cada
    carga PUBLICADA, con los niveles 1 a 4, y su clave es (seccion_id, so, pi), sin fila para una sección sin carga publicada.
    del_curso trae la suma del curso en cada PI, con clave (so, pi), sin fila si ninguna carga publicada lo mide.
    """

    plan: list[dict[str, Any]]
    por_seccion: dict[tuple[int, int, str], dict[str, Any]]
    del_curso: dict[tuple[int, str], dict[str, Any]]


def cifras_del_curso(conexion: Connection[Any], secciones: Sequence[tuple[int, str]]) -> CifrasDelCurso:
    """Plan, cifras de cada sección y cifras del curso de las secciones dadas, sin redondear ni convertir nada.

    Es la consulta que comparten resumen_del_curso(), de la ruta 20, y el R-18 propuesto de abet_carga/r18.py (spec 016,
    BR-R18-03), así que las dos sacan sus cifras de las mismas filas. Se llama dentro de la transacción READ ONLY y
    REPEATABLE READ de la ruta, y no escribe. Sin secciones, o sin plan, el resultado viene vacío.
    """
    ids = [seccion_id for seccion_id, _ in secciones]
    with conexion.cursor(row_factory=dict_row) as cursor:
        plan = cursor.execute(_PI_DEL_CURSO, {"secciones": ids}).fetchall()
        por_seccion = {(f["seccion_id"], f["so"], f["pi"]): f
                       for f in cursor.execute(_CIFRAS_POR_SECCION, {"secciones": ids}).fetchall()}
        del_curso = {(f["so"], f["pi"]): f for f in cursor.execute(_CIFRAS_DEL_CURSO, {"secciones": ids}).fetchall()}
    return CifrasDelCurso(plan, por_seccion, del_curso)


def resumen_del_curso(conexion: Connection[Any], secciones: Sequence[tuple[int, str]]) -> list[dict[str, Any]]:
    """Indicadores de la ruta 20 de las secciones dadas, que son las que la cuenta ve de un curso en un periodo.

    secciones trae el seccion_id y el número de cada una, en el orden en que salen en la respuesta. Se llama dentro de la
    transacción READ ONLY y REPEATABLE READ de la ruta, así que el plan, las cifras de cada sección y las del curso salen de
    la misma instantánea (BR-RESULTADOS-13). Trae un elemento por PI del plan en orden de SO y PI, también sin cargas
    publicadas, y una lista vacía si las secciones no tienen plan. Se arma sobre cifras_del_curso().
    """
    return resumen_sobre(cifras_del_curso(conexion, secciones), secciones)


def resumen_sobre(cifras: CifrasDelCurso, secciones: Sequence[tuple[int, str]]) -> list[dict[str, Any]]:
    """Los indicadores de la ruta 20 armados sobre unas cifras ya leídas, sin tocar la base (spec 016, BR-R18-03).

    Los usa resumen_del_curso() y el R-18 propuesto, que lee una sola vez y saca de las mismas filas los conteos de
    secciones, los porcentajes y la meta de cada PI.
    """
    indicadores = []
    for pi in cifras.plan:
        curso = cifras.del_curso.get((pi["so"], pi["pi"]))
        del_pi = [_seccion_del_resumen(seccion_id, numero, cifras.por_seccion.get((seccion_id, pi["so"], pi["pi"])))
                  for seccion_id, numero in secciones]
        meta = curso["meta_logro_pct"] if curso is not None else None
        indicadores.append({
            "so": pi["so"], "pi": pi["pi"],
            "nivel_esperado": curso["nivel_esperado"] if curso is not None else None,
            "meta_pct": cifra(meta), "provisional": bool(curso["provisional"]) if curso is not None else False,
            "curso": _curso_del_resumen(curso), "conteo_secciones": _conteo_de_secciones(del_pi), "secciones": del_pi})
    return indicadores


# Cursos del alcance con plan de medición, ruta 21 (spec 009, US-93)

_CURSOS_CON_PLAN = """
SELECT a.codigo, a.nombre
FROM abet.asignatura a
WHERE a.asignatura_id IN (
    SELECT s.asignatura_id
    FROM abet.seccion s
    WHERE s.seccion_id = ANY(CAST(%(secciones)s AS int[]))
      AND EXISTS (SELECT 1 FROM abet.plan_medicion pm
                  WHERE pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id))
ORDER BY a.codigo
"""


def cursos_con_plan(conexion: Connection[Any], secciones: Sequence[int]) -> list[dict[str, str]]:
    """Cursos de las secciones dadas con plan de medición en su periodo, en orden de código (BR-RESULTADOS-12).

    secciones son las que la cuenta ve en el periodo, de app/permisos.secciones_visibles(), así que la lista no trae un
    curso fuera de su alcance. Se llama dentro de la transacción READ ONLY de la ruta.
    """
    with conexion.cursor(row_factory=dict_row) as cursor:
        return [{"codigo": f["codigo"], "nombre": f["nombre"]}
                for f in cursor.execute(_CURSOS_CON_PLAN, {"secciones": list(secciones)}).fetchall()]


# Matriz de competencias de la carrera (BR-RESULTADOS-17, spec 011).

_COMPETENCIAS_VIGENTES = """
SELECT ca.codigo, ca.nombre, co.codigo AS competencia, co.nombre AS nombre_competencia,
       ARRAY(SELECT s.numero FROM abet.competencia_so cs JOIN abet.so s USING (so_id)
             WHERE cs.competencia_id = co.competencia_id ORDER BY s.numero) AS resultados,
       EXISTS (SELECT 1 FROM abet.seccion s
               JOIN abet.plan_estudios pe ON pe.asignatura_id = s.asignatura_id
               WHERE s.periodo_id = v.periodo_id AND pe.catalogo_version_id = v.catalogo_version_id
                 AND s.seccion_id = ANY(CAST(%(secciones)s AS int[]))) AS tiene_secciones
FROM abet.carrera ca
LEFT JOIN abet.periodo p ON p.codigo = %(periodo)s
LEFT JOIN abet.catalogo_vigencia v ON v.carrera_id = ca.carrera_id AND v.periodo_id = p.periodo_id
LEFT JOIN abet.competencia co ON co.catalogo_version_id = v.catalogo_version_id
 AND EXISTS (SELECT 1 FROM abet.asignatura_competencia ac WHERE ac.catalogo_version_id = v.catalogo_version_id)
WHERE ca.codigo = %(carrera)s
ORDER BY co.tipo = 'ESPECIFICA', CAST(substring(co.codigo FROM 2) AS int)
"""

_PLAN_DE_COMPETENCIAS = """
SELECT co.codigo AS competencia, ac.estadio, s.seccion_id, s.numero, a.codigo AS asignatura, a.nombre,
       pi.codigo AS pi, pm.carrera_id
FROM abet.periodo p
JOIN abet.seccion s USING (periodo_id)
JOIN abet.asignatura a USING (asignatura_id)
JOIN abet.plan_medicion pm ON pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id
JOIN abet.carrera ca ON ca.carrera_id = pm.carrera_id
JOIN abet.catalogo_vigencia v ON v.periodo_id = p.periodo_id AND v.carrera_id = pm.carrera_id
                            AND v.catalogo_version_id = pm.catalogo_version_id
JOIN abet.plan_estudios pe ON pe.catalogo_version_id = v.catalogo_version_id AND pe.asignatura_id = a.asignatura_id
JOIN abet.asignatura_competencia ac ON ac.catalogo_version_id = pe.catalogo_version_id
                                  AND ac.asignatura_id = pe.asignatura_id
JOIN abet.competencia co ON co.competencia_id = ac.competencia_id
JOIN abet.competencia_so cs ON cs.competencia_id = co.competencia_id AND cs.so_id = pm.so_id
JOIN abet.pi pi ON pi.pi_id = pm.pi_id
WHERE p.codigo = %(periodo)s AND ca.codigo = %(carrera)s
  AND s.seccion_id = ANY(CAST(%(secciones)s AS int[]))
  AND (CAST(%(competencia)s AS text) IS NULL OR co.codigo = %(competencia)s)
"""

_CIFRAS_DE_COMPETENCIAS = """
WITH plan AS (
""" + _PLAN_DE_COMPETENCIAS + """
), conteos AS (
    SELECT plan.competencia, plan.estadio, plan.seccion_id, plan.pi,
           SUM(v.n_nivel_1) AS n1, SUM(v.n_nivel_2) AS n2, SUM(v.n_nivel_3) AS n3, SUM(v.n_nivel_4) AS n4,
           SUM(v.n_total - v.n_sin_evidencia) AS calificados, SUM(v.n_sin_evidencia) AS sin_evidencia,
           CASE WHEN COUNT(v.nivel_esperado) = COUNT(*) AND COUNT(DISTINCT v.nivel_esperado) = 1
                THEN MAX(v.nivel_esperado) END AS nivel_esperado,
           CASE WHEN COUNT(v.n_esperado_o_superior) = COUNT(*) AND COUNT(DISTINCT v.nivel_esperado) = 1
                THEN SUM(v.n_esperado_o_superior) END AS logrados,
           CASE WHEN COUNT(objetivo.valor_numero) = COUNT(*) AND COUNT(DISTINCT objetivo.valor_numero) = 1
                THEN MAX(v.meta_logro_pct) END AS meta_pct,
           bool_or(v.provisional) AS provisional
    FROM plan
    JOIN abet.carga c ON c.seccion_id = plan.seccion_id AND c.carrera_id = plan.carrera_id AND c.estado = 'PUBLICADA'
    JOIN abet.v_r17_por_pi v ON v.carga_id = c.carga_id AND v.pi = plan.pi
    LEFT JOIN abet.parametro_valor objetivo ON objetivo.conjunto_reglas_id = c.conjunto_reglas_id
                                          AND objetivo.clave = 'META_LOGRO' AND objetivo.estado = 'DEFINIDO'
    GROUP BY plan.competencia, plan.estadio, GROUPING SETS ((), (plan.seccion_id), (plan.pi))
)
SELECT *, ROUND(100.0 * logrados / NULLIF(calificados, 0), 1) AS pct_sobre_calificados,
          ROUND((n1 + 2*n2 + 3*n3 + 4*n4) / NULLIF(n1 + n2 + n3 + n4, 0), 2) AS promedio_nivel
FROM conteos
"""

_ESTADIOS = ("INICIAL", "REFUERZO", "LOGRADO")


@dataclass(frozen=True)
class PlanDeCompetencias:
    carrera: dict[str, str | None]
    competencias: list[dict[str, Any]]
    filas: list[dict[str, Any]]
    tiene_secciones: bool


def plan_de_competencias(
    conexion: Connection[Any], periodo: str, carrera: str, visibles: Sequence[int], competencia: str | None = None,
) -> PlanDeCompetencias:
    """Plan de las secciones visibles y metadatos de la versión vigente, antes del filtro docente."""
    parametros = {"periodo": periodo, "carrera": carrera, "secciones": list(visibles), "competencia": competencia}
    with conexion.cursor(row_factory=dict_row) as cursor:
        catalogo = cursor.execute(_COMPETENCIAS_VIGENTES, parametros).fetchall()
        competencias = [r for r in catalogo if r["competencia"] is not None
                        and (competencia is None or r["competencia"] == competencia)]
        filas = cursor.execute(_PLAN_DE_COMPETENCIAS, parametros).fetchall() if competencias and visibles else []
    metadatos = catalogo[0] if catalogo else {}
    return PlanDeCompetencias({"codigo": carrera, "nombre": metadatos.get("nombre")}, competencias, filas,
                              bool(metadatos.get("tiene_secciones")))


def resumen_de_competencias(
    conexion: Connection[Any], periodo: str, plan: PlanDeCompetencias, nombres: dict[int, list[str]],
    profesor: str | None, competencia: str | None = None,
) -> list[dict[str, Any]]:
    """Calcula la matriz y su detalle con las secciones que cumplen el filtro de profesor."""
    por_estadio: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for fila in plan.filas:
        if profesor is None or profesor in nombres.get(fila["seccion_id"], ()):
            por_estadio[fila["competencia"], fila["estadio"]].append(fila)
    secciones = sorted({r["seccion_id"] for filas in por_estadio.values() for r in filas})
    cifras = {}
    if secciones:
        with conexion.cursor(row_factory=dict_row) as cursor:
            filas = cursor.execute(_CIFRAS_DE_COMPETENCIAS, {
                "periodo": periodo, "carrera": plan.carrera["codigo"], "secciones": secciones, "competencia": competencia,
            })
            cifras = {(r["competencia"], r["estadio"], r["seccion_id"], r["pi"]): r for r in filas}

    matriz = []
    for fila in plan.competencias:
        codigo = fila["competencia"]
        resultados = fila["resultados"]
        estadios = [_estadio(codigo, e, por_estadio[codigo, e], cifras, nombres) for e in _ESTADIOS] if resultados else []
        matriz.append({
            "codigo": codigo, "nombre": fila["nombre_competencia"], "so": resultados[0] if len(resultados) == 1 else None,
            "pis": sorted({pi["pi"] for e in estadios for pi in e["pis"]}, key=orden_de_pi), "estadios": estadios,
        })
    return matriz


def _estadio(
    codigo: str, estadio: str, plan: list[dict[str, Any]],
    cifras: dict[tuple[str, str, int | None, str | None], dict[str, Any]], nombres: dict[int, list[str]],
) -> dict[str, Any]:
    agregadas = cifras.get((codigo, estadio, None, None))
    secciones_por_asignatura: dict[str, dict[str, Any]] = {}
    for seccion in {fila["seccion_id"]: fila for fila in plan}.values():
        asignatura = secciones_por_asignatura.setdefault(seccion["asignatura"], {
            "codigo": seccion["asignatura"], "nombre": seccion["nombre"], "secciones": [],
        })
        identificador = seccion["seccion_id"]
        fila = cifras.get((codigo, estadio, identificador, None))
        asignatura["secciones"].append({
            "numero": seccion["numero"], "estado": "PUBLICADA" if fila is not None else "SIN_CARGA",
            "profesores": nombres.get(identificador, []), **_cifras_de_seccion(fila),
        })

    asignaturas = [secciones_por_asignatura[codigo] for codigo in sorted(secciones_por_asignatura)]
    for asignatura in asignaturas:
        asignatura["secciones"].sort(key=lambda s: (
            por_porcentaje(s["pct_sobre_calificados"]), int(s["numero"]),
        ))
    pis = []
    for pi in sorted({fila["pi"] for fila in plan}, key=orden_de_pi):
        fila = cifras.get((codigo, estadio, None, pi))
        pis.append({"pi": pi, "logrados": _entero(fila["logrados"]) if fila else 0,
                    "calificados": int(fila["calificados"]) if fila else 0,
                    "pct_sobre_calificados": cifra(fila["pct_sobre_calificados"]) if fila else None})

    datos = _cifras_de_seccion(agregadas)
    if agregadas is None:
        datos.update(logrados=0, calificados=0)
    return {
        "estadio": estadio, "nivel_esperado": agregadas["nivel_esperado"] if agregadas else None,
        "meta_pct": cifra(agregadas["meta_pct"]) if agregadas else None,
        "provisional": agregadas["provisional"] if agregadas else False,
        "mediciones_por_nivel": [int(agregadas[f"n{n}"]) for n in range(1, 5)] if agregadas else [0] * 4,
        **datos, "desaprobados": desaprobados(datos["calificados"], datos["logrados"]),
        "sin_evidencia": int(agregadas["sin_evidencia"]) if agregadas else 0,
        "conteo_secciones": _conteo_de_secciones([s for a in asignaturas for s in a["secciones"]]),
        "pis": pis, "asignaturas": asignaturas,
    }


def _cifras_de_seccion(fila: dict[str, Any] | None) -> dict[str, Any]:
    if fila is None:
        return dict.fromkeys(("logrados", "calificados", "promedio_nivel", "pct_sobre_calificados", "en_meta"))
    logro = fila["pct_sobre_calificados"]
    return {
        "logrados": _entero(fila["logrados"]), "calificados": int(fila["calificados"]),
        "promedio_nivel": cifra(fila["promedio_nivel"]), "pct_sobre_calificados": cifra(logro),
        "en_meta": en_meta(logro, fila["meta_pct"]),
    }


def desaprobados(calificados: int, logrados: int | None) -> int | None:
    return None if logrados is None else calificados - logrados


def por_porcentaje(porcentaje: float | None) -> tuple[bool, float]:
    return porcentaje is None, -(porcentaje or 0)



def orden_de_pi(codigo: str) -> tuple[int, int]:
    so, numero = codigo.split(".")
    return int(so), int(numero)
