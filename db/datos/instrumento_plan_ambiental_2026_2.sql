-- Instrumento del plan de Ambiental en 2026-2 según el sílabo (script de datos, no migración; spec 013, US-114, FR-013 y
-- D-67). Claudia León nombró el 2026-12-14 la evaluación con la que cada curso mide sus PI, y la tabla de evaluación del
-- sílabo 2026-2 de cada curso la trae con ese nombre: Proyecto 3 en 450001, Trabajo de investigación en 450003, Trabajo
-- de experimentación en 450004 y Proyecto en 450046, escritos como el sílabo. El guion cambia solo
-- abet.plan_medicion.instrumento_id de las filas de 2026-2 de esos cursos, que es lo que leen el R-17 (columna E del
-- bloque I), el R-18 y P6, y agrega a la lista cerrada de AMB-2026 (abet.instrumento) los nombres que le falten. El
-- catálogo de la carrera (abet.asignatura_so, que sale de la tabla maestra) no cambia, así que el plan de otro periodo
-- vuelve a tomar el instrumento del catálogo.
--
-- 450002 no está. Su plan ya tiene cargas, y una fila con cargas no cambia (FR-005), porque cambiaría el instrumento que
-- la evidencia ya declaró. Si una fila de un curso declarado tiene cargas y su instrumento cambiaría, el guion se detiene
-- nombrando el curso sin escribir. Un curso declarado sin plan en 2026-2 también lo detiene.
--
-- Marca de entorno (spec 016, US-138, FR-020), como en plan_ambiental_2026_2.sql. Con la marca abet.entorno=preview corre
-- como siempre. Con la marca abet.entorno=production de la rama principal corre solo con -v principal=1, y con
-- -v aplicar=1 exige además -v esperado con la huella que informa la corrida en seco (la línea «esperado=»), la recalcula
-- dentro de la transacción y la deshace entera si difiere. La huella resume cuántos instrumentos faltan en AMB-2026,
-- cuántas filas del plan cambian de instrumento y cuántas quedan iguales, con un resumen md5 de cada curso, PI, estado e
-- instrumento. Cualquier otra marca, o ninguna, termina con error sin escribir.
--
-- Corre en seco salvo con -v aplicar=1. En seco hace lo mismo en una transacción que se deshace al final. Repetirlo no
-- cambia filas, y la segunda corrida informa 0 instrumentos nuevos y 0 filas cambiadas. Se corre con el usuario dueño de
-- la base y la conexión directa. En Neon lo corre Jefferson desde el Windows con en_windows.py, primero en seco, nunca
-- desde la Mac.
--
--   psql "host=$NEON_HOST dbname=$NEON_DB user=$NEON_DB_USER sslmode=verify-full sslrootcert=system" \
--        -X -v ON_ERROR_STOP=1 -v aplicar=1 -f db/datos/instrumento_plan_ambiental_2026_2.sql
--   En la rama principal: -v principal=1 y, para escribir, -v aplicar=1 -v esperado=HUELLA_DE_LA_CORRIDA_EN_SECO.

\set ON_ERROR_STOP 1
\set QUIET on
\pset format unaligned
\pset tuples_only on
\if :{?aplicar}
\else
    \set aplicar 0
\endif
\if :{?principal}
\else
    \set principal 0
\endif

BEGIN;

-- Marca de entorno. La marca preview de develop basta. La marca production de la rama principal exige -v principal=1, y
-- cualquier otra marca, o ninguna, termina con error sin escribir nada.
SELECT coalesce((SELECT shobj_description(d.oid, 'pg_database') FROM pg_database d
                 WHERE d.datname = current_database()), 'ninguna') AS marca \gset
SELECT (:'marca' = 'abet.entorno=production') AS es_principal,
       (:'marca' = 'abet.entorno=preview' OR (:'marca' = 'abet.entorno=production' AND :'principal' = '1')) AS marca_admitida \gset
\if :marca_admitida
\else
    DO $$ BEGIN RAISE EXCEPTION 'La base debe estar marcada con abet.entorno=preview (marcar_entorno.sql) o, con la marca abet.entorno=production de la rama principal, correr con -v principal=1. No se escribió nada.'; END $$;
\endif

-- La evaluación de cada curso, con el nombre de la tabla de evaluación de su sílabo 2026-2 (D-67, Claudia León, 2026-12-14).
CREATE TEMP TABLE _instrumento_declarado (asignatura text PRIMARY KEY, instrumento text NOT NULL) ON COMMIT DROP;
INSERT INTO _instrumento_declarado (asignatura, instrumento)
VALUES
    ('450001', 'Proyecto 3'),
    ('450003', 'Trabajo de investigación'),
    ('450004', 'Trabajo de experimentación'),
    ('450046', 'Proyecto');

-- Bloquea las filas del plan de 2026-2 de los cursos declarados antes de mirar sus cargas. FOR UPDATE choca con el FOR KEY
-- SHARE que toma la clave foránea de abet.carga_columna al registrar una carga, así que una carga que se publica durante la
-- corrida espera a que el guion termine, y una que ya estaba en curso hace esperar al guion, que después la ve y se niega
-- (FR-005). El UPDATE solo tomaría FOR NO KEY UPDATE, que no choca con esa clave foránea.
DO $$
BEGIN
    PERFORM 1 FROM abet.plan_medicion pm
    JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2'
    JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id
    WHERE a.codigo IN (SELECT asignatura FROM _instrumento_declarado)
    FOR UPDATE OF pm;
END
$$;

-- Cada fila del plan de 2026-2 de los cursos declarados, con su instrumento de hoy. Un curso sin plan queda con una fila
-- sin plan_medicion_id.
CREATE TEMP TABLE _fila ON COMMIT DROP AS
SELECT d.asignatura AS curso, p.codigo AS pi_codigo, d.instrumento, pm.plan_medicion_id, pm.catalogo_version_id,
       ia.nombre AS instrumento_actual,
       EXISTS (SELECT 1 FROM abet.carga_columna cc WHERE cc.plan_medicion_id = pm.plan_medicion_id) AS con_cargas
FROM _instrumento_declarado d
LEFT JOIN abet.asignatura a ON a.codigo = d.asignatura
LEFT JOIN (abet.plan_medicion pm
           JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2'
           JOIN abet.catalogo_version cv ON cv.catalogo_version_id = pm.catalogo_version_id AND cv.codigo = 'AMB-2026')
       ON pm.asignatura_id = a.asignatura_id
LEFT JOIN abet.pi p ON p.pi_id = pm.pi_id
LEFT JOIN abet.instrumento ia ON ia.instrumento_id = pm.instrumento_id;

-- Comprobaciones previas. Ninguna escribe, y la primera que falla detiene todo.
DO $$
DECLARE
    v_texto text;
BEGIN
    SELECT string_agg(x.curso, ', ' ORDER BY x.curso) INTO v_texto FROM _fila x WHERE x.plan_medicion_id IS NULL;
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'Sin plan de 2026-2 con AMB-2026 (curso): %. No se escribió nada.', v_texto;
    END IF;
    SELECT string_agg(DISTINCT x.curso, ', ' ORDER BY x.curso) INTO v_texto FROM _fila x
    WHERE x.con_cargas AND x.instrumento_actual IS DISTINCT FROM x.instrumento;
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'El plan de % ya tiene cargas y su instrumento cambiaría. No se escribió nada.', v_texto;
    END IF;
END
$$;

-- Huella de la corrida en seco: instrumentos que faltan en AMB-2026, filas que cambian, filas iguales y un md5 de los nombres
-- que faltan y de curso, PI, estado, instrumento de hoy e instrumento nuevo de cada fila. En seco, el INSERT deshecho gasta
-- igual valores de la identidad de abet.instrumento, que no cambian ningún nombre ni ninguna fila.
SELECT coalesce(string_agg(DISTINCT x.instrumento, '|' ORDER BY x.instrumento), '') AS faltan
FROM _fila x
WHERE NOT EXISTS (SELECT 1 FROM abet.instrumento i
                  WHERE i.catalogo_version_id = x.catalogo_version_id AND i.nombre = x.instrumento) \gset
SELECT format('instrumentos_nuevos:%s,cambiadas:%s,iguales:%s,md5:%s',
              CASE WHEN :'faltan' = '' THEN 0 ELSE cardinality(string_to_array(:'faltan', '|')) END,
              count(*) FILTER (WHERE estado = 'cambia'), count(*) FILTER (WHERE estado = 'igual'),
              left(md5(:'faltan' || E'\n' || string_agg(curso || '|' || pi_codigo || '|' || estado || '|'
                                                        || coalesce(instrumento_actual, '') || '|' || instrumento,
                                                        E'\n' ORDER BY curso, pi_codigo)), 12)) AS huella
FROM (SELECT x.curso, x.pi_codigo, x.instrumento, x.instrumento_actual,
             CASE WHEN x.instrumento_actual IS DISTINCT FROM x.instrumento THEN 'cambia' ELSE 'igual' END AS estado
      FROM _fila x) estados \gset
\echo 'esperado=':huella

-- En la rama principal, escribir exige la huella de la corrida en seco. Una diferencia deshace la transacción entera.
\if :aplicar
    \if :es_principal
        \if :{?esperado}
        \else
            DO $$ BEGIN RAISE EXCEPTION 'Falta -v esperado, con la huella de la línea esperado= de la corrida en seco. No se escribió nada.'; END $$;
        \endif
        SELECT (:'esperado' = :'huella') AS coincide \gset
        \if :coincide
        \else
            DO $$ BEGIN RAISE EXCEPTION 'La huella de hoy no coincide con -v esperado. Repita la corrida en seco. No se escribió nada.'; END $$;
        \endif
    \endif
\endif

WITH nuevos AS (
    INSERT INTO abet.instrumento (catalogo_version_id, nombre)
    SELECT DISTINCT x.catalogo_version_id, x.instrumento FROM _fila x
    ON CONFLICT (catalogo_version_id, nombre) DO NOTHING
    RETURNING 1
)
SELECT count(*) AS instrumentos_nuevos FROM nuevos \gset

WITH cambiadas AS (
    UPDATE abet.plan_medicion pm SET instrumento_id = i.instrumento_id
    FROM _fila x
    JOIN abet.instrumento i ON i.catalogo_version_id = x.catalogo_version_id AND i.nombre = x.instrumento
    WHERE pm.plan_medicion_id = x.plan_medicion_id AND pm.instrumento_id IS DISTINCT FROM i.instrumento_id
    RETURNING 1
)
SELECT count(*) AS filas_cambiadas FROM cambiadas \gset

SELECT string_agg(format('%s %s (%s PI)', curso, instrumento, n), ', ' ORDER BY curso) AS por_curso
FROM (SELECT x.curso, x.instrumento, count(*) AS n FROM _fila x GROUP BY 1, 2) c \gset
SELECT format('%s %s en AMB-2026 y %s %s.', :instrumentos_nuevos,
              CASE WHEN :instrumentos_nuevos = 1 THEN 'instrumento nuevo' ELSE 'instrumentos nuevos' END,
              :filas_cambiadas, CASE WHEN :filas_cambiadas = 1 THEN 'fila cambiada' ELSE 'filas cambiadas' END)
       AS resumen \gset

\if :aplicar
    COMMIT;
    \echo 'Instrumento del plan de Ambiental en 2026-2 guardado. Registró' :resumen
\else
    ROLLBACK;
    \echo 'Instrumento del plan de Ambiental en 2026-2 en seco. Registraría' :resumen 'No se guardó nada, y -v aplicar=1 lo guarda.'
\endif
\echo 'Instrumento por curso:' :por_curso
