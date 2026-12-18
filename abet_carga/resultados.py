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
8. filas_del_tablero() es la consulta de la ruta 28 GET /api/tablero (spec 011, US-187 y US-189, BR-RESULTADOS-16 a
   BR-RESULTADOS-18). Da una fila por carga PUBLICADA y PI de las secciones dadas, con los conteos de abet.v_r17_por_pi y la
   competencia y el estadío de la carrera de la carga, y no suma ni redondea nada: P8, P9 y P10 suman en el navegador con los
   redondeos de PostgreSQL que prueban los vectores compartidos del Front (AD-241). carreras_por_codigo() y
   carreras_de_las_cargas() dan el código y el nombre de las carreras del selector. armar_indicadores() (spec 026, AD-438) arma las
   entradas de `indicadores` de la ruta, con la descripción de cada SO y de cada PI una sola vez, y da a cada fila su posición.
"""

from __future__ import annotations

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
    """Texto del hallazgo de un PI con coma decimal y un decimal, y la meta en su propia oración."""
    if meta is None or nivel_esperado is None:
        return f"{pi}: las reglas de la carrera aún no definen la meta o el nivel esperado."
    if logro is None:
        return f"{pi}: sin calificaciones en esta carga."
    logro_pct = f"{logro:.1f}".replace(".", ",")
    meta_pct = f"{meta:.1f}".replace(".", ",")
    return f"{pi}: {logro_pct} % de alumnos en nivel {ESCALA[nivel_esperado]} o más. Meta {meta_pct} %."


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


# Filas del tablero, ruta 28 (spec 011, US-187 y US-189, BR-RESULTADOS-16 a BR-RESULTADOS-18)

# La unión de un PI con las competencias de su SO que la asignatura de la sección tiene en abet.asignatura_competencia, en el catálogo vigente
# de la carrera de la carga. La comparten el tablero (ruta 28) y los estadíos de la ruta 32 (spec 027, AD-469), que esperan en el FROM los alias
# vig (catalogo_vigencia), p (pi de esa versión) y s (seccion), y exponen cs, co y ac.
_COMPETENCIAS_DEL_PI = """                 JOIN abet.competencia_so cs ON cs.so_id = p.so_id
                 JOIN abet.competencia co ON co.competencia_id = cs.competencia_id
                                         AND co.catalogo_version_id = vig.catalogo_version_id
                 JOIN abet.asignatura_competencia ac ON ac.competencia_id = co.competencia_id
                                                    AND ac.catalogo_version_id = vig.catalogo_version_id
                                                    AND ac.asignatura_id = s.asignatura_id
"""

# Una fila por carga PUBLICADA y PI de las secciones dadas, de la vista del R-17, con la competencia y el estadío de la
# carrera de la carga. Las competencias de la fila son las del catálogo vigente de esa carrera en el periodo de la sección
# cuyo SO incluye el del PI y que la asignatura tiene en abet.asignatura_competencia, en orden de código, y la lista queda
# vacía si la carrera no tiene ese mapeo, como IND-2026 (D-60). La meta y el nivel esperado son los de la vista, que solo
# toma los parámetros DEFINIDO del conjunto de reglas de la carga, como las consultas de la ruta 20.
# Cambio del 2026-12-17 (spec 026, T784 y AD-438). Cada fila suma la versión del catálogo vigente de la carrera de su carga en el periodo
# de su sección y la descripción de su PI en esa versión, que armar_indicadores() lleva a `indicadores` y quita de la fila. so_descripcion
# y pi_descripcion salen de los mismos LEFT JOIN, que dan a lo más una fila (clave de vigencia por periodo y carrera, y únicos de so y pi
# por versión), y quedan en None si la carrera no tiene vigencia ese periodo.
# Cambio del 2026-12-18 (spec 026, T805 y AD-447). so_descripcion también sale de la fila y queda solo en `indicadores`.
# Cambio del 2026-12-10 (spec 011, US-235). Cada competencia suma su nombre y los números de todos los SO a los que aporta en
# abet.competencia_so de esa versión de catálogo, ascendentes, y cada fila suma la descripción del SO de la fila en la misma
# versión. Una competencia sin fila en competencia_so no entra a la lista, porque el filtro por el SO del PI la excluye, así
# que `so` nunca sale vacío con esta consulta, y el COALESCE solo guarda el contrato si el filtro cambia.
_FILAS_DEL_TABLERO = f"""
SELECT c.seccion_id, ca.codigo AS carrera, v.so, v.pi, v.n_nivel_1, v.n_nivel_2, v.n_nivel_3, v.n_nivel_4,
       v.n_esperado_o_superior, v.n_sin_evidencia, v.n_total, v.meta_logro_pct, v.nivel_esperado, v.provisional,
       COALESCE((SELECT json_agg(json_build_object(
                              'codigo', co.codigo, 'estadio', ac.estadio, 'nombre', co.nombre,
                              'so', COALESCE((SELECT json_agg(so_c.numero ORDER BY so_c.numero)
                                              FROM abet.competencia_so cs_c
                                              JOIN abet.so so_c ON so_c.so_id = cs_c.so_id
                                                               AND so_c.catalogo_version_id = vig.catalogo_version_id
                                              WHERE cs_c.competencia_id = co.competencia_id
                                                AND cs_c.catalogo_version_id = vig.catalogo_version_id), '[]'::json))
                              ORDER BY co.codigo)
                 FROM abet.catalogo_vigencia vig
                 JOIN abet.pi p ON p.catalogo_version_id = vig.catalogo_version_id AND p.codigo = v.pi
{_COMPETENCIAS_DEL_PI}                 WHERE vig.periodo_id = s.periodo_id AND vig.carrera_id = c.carrera_id), '[]'::json) AS competencias,
       vf.catalogo_version_id, sf.descripcion AS so_descripcion, pf.descripcion AS pi_descripcion
FROM abet.carga c
JOIN abet.seccion s    ON s.seccion_id = c.seccion_id
JOIN abet.carrera ca   ON ca.carrera_id = c.carrera_id
JOIN abet.v_r17_por_pi v ON v.carga_id = c.carga_id
LEFT JOIN abet.catalogo_vigencia vf ON vf.periodo_id = s.periodo_id AND vf.carrera_id = c.carrera_id
LEFT JOIN abet.so sf ON sf.catalogo_version_id = vf.catalogo_version_id AND sf.numero = v.so
LEFT JOIN abet.pi pf ON pf.catalogo_version_id = vf.catalogo_version_id AND pf.codigo = v.pi
WHERE c.seccion_id = ANY(CAST(%(secciones)s AS int[])) AND c.estado = 'PUBLICADA'
  AND (CAST(%(carrera)s AS text) IS NULL OR ca.codigo = %(carrera)s)
LIMIT %(limite)s
"""
# Los estadíos distintos de cada PI de la carga (spec 027, AD-469). Mismo catálogo vigente y misma unión que el tablero.
_ESTADIOS_DE_LA_CARGA = f"""
SELECT p.codigo AS pi, array_agg(DISTINCT ac.estadio ORDER BY ac.estadio) AS estadios
FROM abet.carga c
JOIN abet.seccion s ON s.seccion_id = c.seccion_id
JOIN abet.catalogo_vigencia vig ON vig.periodo_id = s.periodo_id AND vig.carrera_id = c.carrera_id
JOIN abet.pi p ON p.catalogo_version_id = vig.catalogo_version_id
{_COMPETENCIAS_DEL_PI}WHERE c.carga_id = %s
GROUP BY p.codigo
"""
_CARRERAS_POR_CODIGO = """
SELECT codigo, nombre FROM abet.carrera WHERE codigo = ANY(CAST(%(codigos)s AS text[])) ORDER BY codigo
"""
_CARRERAS_DE_LAS_CARGAS = """
SELECT DISTINCT ca.codigo, ca.nombre
FROM abet.carga c JOIN abet.carrera ca ON ca.carrera_id = c.carrera_id
WHERE c.seccion_id = ANY(CAST(%(secciones)s AS int[])) AND c.estado = 'PUBLICADA'
ORDER BY ca.codigo
"""


def filas_del_tablero(conexion: Connection[Any], secciones: Sequence[int], carrera: str | None,
                      limite: int) -> list[dict[str, Any]]:
    """Filas de la ruta 28 de las secciones dadas, a lo más limite, con la lista cerrada de claves de la sección 17.2.

    Cada fila trae el seccion_id de la sección, que la ruta cambia por su posición en la lista de secciones, y no trae
    ningún otro identificador. Una carga que no está PUBLICADA no da fila. carrera, si viene, deja solo las cargas de esa
    carrera. Cada competencia trae codigo, estadio, nombre y so, la lista ascendente de los SO a los que aporta. Cada fila trae
    so_descripcion, la descripción de su SO en el catálogo vigente de su carrera (spec 011, US-235), además de catalogo_version_id y
    pi_descripcion (spec 026), y la ruta pasa las tres por armar_indicadores() antes de responder: ninguna llega a la respuesta como
    clave de la fila (spec 026, T805 y AD-447, que retiran filas[].so_descripcion).
    logrados es n_esperado_o_superior de la vista y queda en None sin nivel esperado, calificados es n_total menos
    n_sin_evidencia, y meta_pct sale con un decimal o en None si la meta no está DEFINIDO. El orden de las filas es de la
    ruta. Se llama dentro de la transacción READ ONLY y REPEATABLE READ de la ruta, sin escribir.
    """
    if not secciones:
        return []
    parametros = {"secciones": list(secciones), "carrera": carrera, "limite": limite}
    with conexion.cursor(row_factory=dict_row) as cursor:
        filas = cursor.execute(_FILAS_DEL_TABLERO, parametros).fetchall()
    return [{
        "seccion_id": f["seccion_id"], "carrera": f["carrera"], "so": f["so"], "pi": f["pi"],
        "estudiantes_por_nivel": [f["n_nivel_1"], f["n_nivel_2"], f["n_nivel_3"], f["n_nivel_4"]],
        "logrados": f["n_esperado_o_superior"], "calificados": f["n_total"] - f["n_sin_evidencia"],
        "sin_evidencia": f["n_sin_evidencia"], "nivel_esperado": f["nivel_esperado"],
        "meta_pct": cifra(f["meta_logro_pct"]), "provisional": bool(f["provisional"]),
        "competencias": f["competencias"], "so_descripcion": f["so_descripcion"],
        "catalogo_version_id": f["catalogo_version_id"], "pi_descripcion": f["pi_descripcion"],
    } for f in filas]


def armar_indicadores(filas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Las entradas de `indicadores` de la ruta 28 y la posición de cada fila en ellas (spec 026, T784, AD-438 y FR-310).

    Hay una entrada por combinación de carrera de la carga, versión de catálogo, SO y PI de las filas, con la lista cerrada carrera, so,
    pi, so_descripcion y pi_descripcion, en orden estable de carrera, SO y PI numérico y, a igual código, de versión (la más antigua
    primero y la sin vigencia al final). Cambia cada fila en su lugar: le pone `indicador`, la posición de su entrada desde 0, y le quita
    catalogo_version_id, so_descripcion y pi_descripcion, que no son claves de la fila (so_descripcion salió el 2026-12-18, cuarto PR de AD-447).
    """
    entradas: dict[tuple[str, int | None, int, str], dict[str, Any]] = {}
    claves = []
    for fila in filas:
        clave = (fila["carrera"], fila.pop("catalogo_version_id"), fila["so"], fila["pi"])
        descripcion_del_pi = fila.pop("pi_descripcion")
        descripcion_del_so = fila.pop("so_descripcion")
        claves.append(clave)
        entradas.setdefault(clave, {"carrera": fila["carrera"], "so": fila["so"], "pi": fila["pi"],
                                    "so_descripcion": descripcion_del_so, "pi_descripcion": descripcion_del_pi})
    orden = sorted(entradas, key=lambda k: (k[0], k[2], orden_de_pi(k[3]), k[1] is None, k[1] or 0))
    posicion = {clave: i for i, clave in enumerate(orden)}
    for fila, clave in zip(filas, claves, strict=True):
        fila["indicador"] = posicion[clave]
    return [entradas[clave] for clave in orden]


def carreras_por_codigo(conexion: Connection[Any], codigos: Sequence[str]) -> list[dict[str, str]]:
    """Código y nombre de las carreras dadas, en orden de código, para el selector de la ruta 28."""
    with conexion.cursor(row_factory=dict_row) as cursor:
        return [{"codigo": f["codigo"], "nombre": f["nombre"]}
                for f in cursor.execute(_CARRERAS_POR_CODIGO, {"codigos": list(codigos)}).fetchall()]


def carreras_de_las_cargas(conexion: Connection[Any], secciones: Sequence[int]) -> list[dict[str, str]]:
    """Carreras de las cargas PUBLICADA de las secciones dadas, en orden de código, para la coordinación de cursos."""
    if not secciones:
        return []
    with conexion.cursor(row_factory=dict_row) as cursor:
        return [{"codigo": f["codigo"], "nombre": f["nombre"]}
                for f in cursor.execute(_CARRERAS_DE_LAS_CARGAS, {"secciones": list(secciones)}).fetchall()]


def orden_de_pi(codigo: str) -> tuple[int, int]:
    so, numero = codigo.split(".")
    return int(so), int(numero)


def estadios_de_la_carga(conexion: Connection[Any], carga_id: int) -> dict[str, str]:
    """El estadío de cada PI de la carga en la malla, con la misma unión del tablero, y solo para el PI que tiene uno claro.

    Un PI sale con INICIAL, REFUERZO o LOGRADO cuando todas las competencias de su SO que la asignatura de la sección tiene en
    abet.asignatura_competencia, en el catálogo vigente de la carrera de la carga en el periodo, coinciden en un estadío. Un PI sin
    ninguna fila (la carrera sin mapeo, como IND-2026, D-60) o con más de un estadío distinto no sale en el resultado, y quien llama
    lo lee como None. Se llama dentro de la transacción de la ruta 32 y no escribe.
    """
    with conexion.cursor(row_factory=dict_row) as cursor:
        filas = cursor.execute(_ESTADIOS_DE_LA_CARGA, (carga_id,)).fetchall()
    return {str(f["pi"]): str(f["estadios"][0]) for f in filas if len(f["estadios"]) == 1}
