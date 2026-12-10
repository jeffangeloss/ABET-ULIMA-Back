-- Datos inventados de la demostración de Ambiental (spec 011, US-106, FR-012).
-- AMB-2026 en 2024-2 es una ficción del catálogo (J-75) que solo vale en el clúster desechable y en demo-011.
-- El periodo 2024-2 tiene la 413 de 450002. En 2026-2 se suman la 413 de 450002 y las 401 de 6511 y 5674.
-- Cada sección nueva lleva un profesor inventado. La coordinación de Ambiental conserva su cuenta y su alcance.
-- Requiere la vigencia de AMB-2026 en 2026-2, que en el clúster desechable deja periodo_2026_2_inventado.sql.
-- Corre en seco salvo con -v aplicar=1. Si algún dato existente impide la siembra, se deshace la transacción.
--
--   psql -X -v ON_ERROR_STOP=1 -d <base desechable> -f db/datos/competencias_ambiental_inventado.sql

\set ON_ERROR_STOP 1
\set QUIET on
\if :{?aplicar}
\else
    \set aplicar 0
\endif
SELECT :'aplicar' = '1' AS guardar \gset

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM abet.catalogo_vigencia v
                   JOIN abet.periodo pe USING (periodo_id)
                   JOIN abet.catalogo_version cv USING (catalogo_version_id, carrera_id)
                   WHERE pe.codigo = '2026-2' AND cv.codigo = 'AMB-2026') THEN
        RAISE EXCEPTION 'Falta la vigencia de AMB-2026 en 2026-2.';
    END IF;
END
$$;

WITH nuevas AS (
    INSERT INTO abet.periodo (anio, ciclo, codigo)
    VALUES (2024, 2, '2024-2')
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS periodos_nuevos FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)
    SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id
    FROM abet.periodo pe
    JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'
    WHERE pe.codigo = '2024-2'
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS vigencias_nuevas FROM nuevas \gset

CREATE TEMP TABLE semilla_ambiental_plan ON COMMIT DROP AS
SELECT * FROM (VALUES ('2024-2', '450002', ARRAY['5.1', '5.2', '5.3']),
                      ('2026-2', '450002', ARRAY['5.1', '5.2', '5.3']),
                      ('2026-2', '5674', ARRAY['5.1', '5.2']),
                      ('2026-2', '6511', ARRAY['3.1', '5.1'])) AS v (periodo, asignatura, pis);

WITH nuevas AS (
    INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id,
                                   instrumento_id)
    SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, pi.so_id, pi.pi_id,
           aso.instrumento_id
    FROM semilla_ambiental_plan v
    JOIN abet.periodo pe ON pe.codigo = v.periodo
    JOIN abet.asignatura a ON a.codigo = v.asignatura
    JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'
    JOIN abet.pi pi ON pi.catalogo_version_id = cv.catalogo_version_id AND pi.codigo = ANY (v.pis)
    JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id
                              AND aso.asignatura_id = a.asignatura_id AND aso.so_id = pi.so_id
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS planes_nuevos FROM nuevas \gset

CREATE TEMP TABLE semilla_ambiental_seccion ON COMMIT DROP AS
SELECT * FROM (VALUES
    ('2024-2', '450002', '413', 'SINTETICO_20242_450002_413',
     'docente413@example.invalid', 'Profesor Inventado Cuatrocientos Trece'),
    ('2026-2', '450002', '413', 'SINTETICO_20262_450002_413',
     'docente413@example.invalid', 'Profesor Inventado Cuatrocientos Trece'),
    ('2026-2', '5674', '401', 'SINTETICO_20262_5674_401',
     'docente.proyectos401@example.invalid', 'Profesor Inventado Proyectos Cuatrocientos Uno'),
    ('2026-2', '6511', '401', 'SINTETICO_20262_6511_401',
     'docente.lenguaje401@example.invalid', 'Profesor Inventado Lenguaje Cuatrocientos Uno')
) AS v (periodo, asignatura, numero, curso_blackboard, correo, nombre);

WITH nuevas AS (
    INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)
    SELECT pe.periodo_id, a.asignatura_id, v.numero, v.curso_blackboard
    FROM semilla_ambiental_seccion v
    JOIN abet.periodo pe ON pe.codigo = v.periodo
    JOIN abet.asignatura a ON a.codigo = v.asignatura
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS secciones_nuevas FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO acceso.usuario_autorizado (correo, rol, nombre)
    SELECT DISTINCT correo, 'PROFESOR', nombre FROM semilla_ambiental_seccion
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS cuentas_nuevas FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)
    SELECT u.usuario_id, s.seccion_id
    FROM semilla_ambiental_seccion v
    JOIN abet.periodo pe ON pe.codigo = v.periodo
    JOIN abet.asignatura a ON a.codigo = v.asignatura
    JOIN abet.seccion s ON s.periodo_id = pe.periodo_id AND s.asignatura_id = a.asignatura_id
                       AND s.numero = v.numero AND s.curso_blackboard = v.curso_blackboard
    JOIN acceso.usuario_autorizado u ON u.correo = v.correo AND u.rol = 'PROFESOR' AND u.activo
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS asignaciones_nuevas FROM nuevas \gset

-- Comprueba también las filas que ya existían y que ON CONFLICT deja intactas.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM semilla_ambiental_plan v
        WHERE v.pis IS DISTINCT FROM (
            SELECT array_agg(pi.codigo::text ORDER BY pi.codigo COLLATE "C")
            FROM abet.plan_medicion pm
            JOIN abet.periodo pe USING (periodo_id)
            JOIN abet.asignatura a USING (asignatura_id)
            JOIN abet.catalogo_version cv USING (catalogo_version_id)
            JOIN abet.pi pi USING (pi_id)
            WHERE pe.codigo = v.periodo AND a.codigo = v.asignatura AND cv.codigo = 'AMB-2026'
        )
    ) THEN
        RAISE EXCEPTION 'Los planes de medición de Ambiental no coinciden con los de la demostración.';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM semilla_ambiental_seccion v
        WHERE NOT EXISTS (
            SELECT 1
            FROM abet.seccion s
            JOIN abet.periodo pe USING (periodo_id)
            JOIN abet.asignatura a USING (asignatura_id)
            JOIN acceso.docente_seccion d USING (seccion_id)
            JOIN acceso.usuario_autorizado u USING (usuario_id)
            WHERE pe.codigo = v.periodo AND a.codigo = v.asignatura AND s.numero = v.numero
              AND s.curso_blackboard = v.curso_blackboard
            GROUP BY s.seccion_id
            HAVING count(*) = 1 AND bool_and(u.correo = v.correo AND u.nombre = v.nombre
                                             AND u.rol = 'PROFESOR' AND u.activo) IS TRUE
        )
    ) THEN
        RAISE EXCEPTION 'Alguna sección de la demostración carece del curso de Blackboard o del único profesor previsto.';
    END IF;
END
$$;

SELECT :periodos_nuevos + :vigencias_nuevas + :planes_nuevos + :secciones_nuevas + :cuentas_nuevas
       + :asignaciones_nuevas AS filas_nuevas \gset

\if :guardar
    COMMIT;
    \echo 'Semilla de Ambiental guardada.' :filas_nuevas 'filas nuevas.'
\else
    ROLLBACK;
    \echo 'Semilla de Ambiental en seco. Registraría' :filas_nuevas 'filas nuevas. Para guardar, usa -v aplicar=1.'
\endif
