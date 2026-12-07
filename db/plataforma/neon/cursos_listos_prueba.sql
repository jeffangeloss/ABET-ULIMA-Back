-- Cursos listos para la prueba de Ambiental, de solo lectura (spec 013, US-117, FR-010 y T022). Da una fila por curso y
-- sección del periodo con LISTO o con el primer faltante, en este orden:
--   SIN_SECCION      el curso no tiene sección en el periodo (o la asignatura no existe), y su fila trae la sección vacía.
--   SIN_PROFESOR     la sección no tiene ninguna cuenta activa que la dicte en acceso.docente_seccion. Dicta una cuenta
--                    PROFESOR, o una cuenta COORDINADOR con la sección dentro de su alcance, la misma condición de
--                    app/permisos._EN_EL_ALCANCE (J-51 ligera, spec 016). Una cuenta dada de baja, o una COORDINADOR con su
--                    fila fuera de su alcance, no cuenta.
--   SIN_NOMBRE       algún docente activo de la sección tiene el nombre nulo (V1_16).
--   SIN_CONTRASENA   algún docente activo de la sección no tiene fila en acceso.credencial. La tabla se lee solo
--                    con EXISTS, así que el hash nunca sale en una columna.
--   SIN_PLAN         el curso no tiene plan de medición en el periodo.
--   SIN_DESCRIPCION  algún PI del plan del curso en el periodo tiene la descripción del instrumento nula.
-- Cada cuenta de la sección cuenta, no solo una, porque cada profesor debe poder ingresar y salir en el R-17.
--
--   psql -X -A -t -F '|' -v ON_ERROR_STOP=1 -v periodo=2026-2 -v asignaturas=450001,450002,450003,450004,450046 \
--        -f db/plataforma/neon/cursos_listos_prueba.sql
--
-- La conexión llega por las variables de libpq, como en db/README.md, y en el Windows de Jefferson la corre
-- abet_respaldo, que lee abet y acceso, o el usuario dueño de la base. La salida es una línea
-- «asignatura|sección|estado» por sección, sin correos, nombres, hashes ni códigos de estudiante, así que puede pasar
-- por un agente sin datos personales. La sesión pasa a solo lectura antes de la primera consulta, así que no cambia nada
-- aunque la corra el dueño. Sin una de las dos variables, el script se detiene antes de consultar. Este archivo no nombra
-- sentencias que escriben ni en los comentarios, porque las pruebas de sql_lectura las rechazan.

\set ON_ERROR_STOP 1
\if :{?periodo}
\else
    \echo 'Falta el periodo, por ejemplo -v periodo=2026-2.'
    SELECT CAST('falta el periodo' AS integer);
\endif
\if :{?asignaturas}
\else
    \echo 'Faltan las asignaturas, por ejemplo -v asignaturas=450001,450002.'
    SELECT CAST('faltan las asignaturas' AS integer);
\endif
SET default_transaction_read_only = on;

-- Un periodo que la base no conoce daría SIN_SECCION en todos los cursos, así que la consulta se detiene.
SELECT count(*) = 1 AS periodo_existe FROM abet.periodo WHERE codigo = :'periodo' \gset
\if :periodo_existe
\else
    \echo 'El periodo no existe en abet.periodo.'
    SELECT CAST('periodo inexistente' AS integer);
\endif

WITH pedidas AS (
    SELECT DISTINCT btrim(x) AS codigo
    FROM unnest(string_to_array(:'asignaturas', ',')) AS x
    WHERE btrim(x) <> ''
),
periodo AS (
    SELECT periodo_id FROM abet.periodo WHERE codigo = :'periodo'
),
curso AS (
    SELECT p.codigo, a.asignatura_id
    FROM pedidas p
    LEFT JOIN abet.asignatura a ON a.codigo = p.codigo
),
filas AS (
    SELECT c.codigo, c.asignatura_id, s.seccion_id, s.numero
    FROM curso c
    LEFT JOIN abet.seccion s ON s.asignatura_id = c.asignatura_id AND s.periodo_id = (SELECT periodo_id FROM periodo)
),
profesor AS (
    SELECT f.codigo, f.seccion_id, u.usuario_id, u.nombre,
           EXISTS (SELECT 1 FROM acceso.credencial cr WHERE cr.usuario_id = u.usuario_id) AS con_clave
    FROM filas f
    JOIN acceso.docente_seccion d ON d.seccion_id = f.seccion_id
    JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id AND u.activo
                                      AND (u.rol = 'PROFESOR'
                                         OR (u.rol = 'COORDINADOR'
                                             AND EXISTS (SELECT 1 FROM acceso.coordinacion_alcance ca
                                                         WHERE ca.usuario_id = u.usuario_id
                                                           AND ((ca.asignatura_id = f.asignatura_id AND ca.periodo_id = (SELECT periodo_id FROM periodo))
                                                                OR EXISTS (SELECT 1 FROM abet.catalogo_vigencia v
                                                                           JOIN abet.plan_estudios pl ON pl.catalogo_version_id = v.catalogo_version_id
                                                                           WHERE v.carrera_id = ca.carrera_id AND v.periodo_id = (SELECT periodo_id FROM periodo)
                                                                             AND pl.asignatura_id = f.asignatura_id)))))
),
plan AS (
    SELECT c.codigo, count(pm.plan_medicion_id) AS pi_del_plan,
           count(pm.plan_medicion_id) FILTER (WHERE pm.descripcion_instrumento IS NULL) AS pi_sin_descripcion
    FROM curso c
    LEFT JOIN abet.plan_medicion pm ON pm.asignatura_id = c.asignatura_id
                                   AND pm.periodo_id = (SELECT periodo_id FROM periodo)
    GROUP BY c.codigo
)
SELECT f.codigo AS asignatura, coalesce(f.numero, '') AS seccion,
       CASE
           WHEN f.seccion_id IS NULL THEN 'SIN_SECCION'
           WHEN NOT EXISTS (SELECT 1 FROM profesor p WHERE p.seccion_id = f.seccion_id) THEN 'SIN_PROFESOR'
           WHEN EXISTS (SELECT 1 FROM profesor p WHERE p.seccion_id = f.seccion_id AND p.nombre IS NULL) THEN 'SIN_NOMBRE'
           WHEN EXISTS (SELECT 1 FROM profesor p WHERE p.seccion_id = f.seccion_id AND NOT p.con_clave) THEN 'SIN_CONTRASENA'
           WHEN pl.pi_del_plan = 0 THEN 'SIN_PLAN'
           WHEN pl.pi_sin_descripcion > 0 THEN 'SIN_DESCRIPCION'
           ELSE 'LISTO'
       END AS estado
FROM filas f
JOIN plan pl ON pl.codigo = f.codigo
ORDER BY f.codigo, lpad(coalesce(f.numero, ''), 5, '0');
