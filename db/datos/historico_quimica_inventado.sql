-- Semilla de demostración de Química General en 2025-1 y 2025-2 (spec 011, US-105 y FR-012).
-- La vigencia de IND-2026 en 2025 es una ficción del catálogo (H26 y J-75) para la rama de la demostración
-- y el clúster desechable. Los periodos ya existen desde V1_03. El plan de 5643 mide el PI 6.1.
-- Se corre después de las migraciones, en seco salvo con -v aplicar=1.
--
--   psql -X -v aplicar=1 -f db/datos/historico_quimica_inventado.sql

\set ON_ERROR_STOP 1
\set QUIET on
\if :{?aplicar}
\else
    \set aplicar 0
\endif
SELECT :'aplicar' = '1' AS historico_aplicar \gset

BEGIN;

CREATE TEMP TABLE secciones_historicas_quimica ON COMMIT DROP AS
SELECT periodo, numero, curso_blackboard, 'docente' || numero || '@example.invalid' AS correo
FROM (VALUES ('2025-1', '701', 'SINTETICO_20251_5643_701'),
             ('2025-1', '702', 'SINTETICO_20251_5643_702'),
             ('2025-2', '701', 'SINTETICO_20252_5643_701'),
             ('2025-2', '702', 'SINTETICO_20252_5643_702'),
             ('2025-2', '703', 'SINTETICO_20252_5643_703')) AS v (periodo, numero, curso_blackboard);

WITH nuevas AS (
    INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)
    SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id
    FROM abet.periodo pe
    JOIN abet.catalogo_version cv ON cv.codigo = 'IND-2026'
    JOIN abet.carrera c ON c.carrera_id = cv.carrera_id AND c.codigo = 'IND'
    WHERE pe.codigo IN ('2025-1', '2025-2')
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS historico_vigencias FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id,
                                    so_id, pi_id, instrumento_id, descripcion_instrumento)
    SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id,
           aso.instrumento_id, 'Portafolio inventado de Química General.'
    FROM abet.periodo pe
    JOIN abet.catalogo_version cv ON cv.codigo = 'IND-2026'
    JOIN abet.asignatura a ON a.codigo = '5643'
    JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = '6.1'
    JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id
                               AND aso.asignatura_id = a.asignatura_id AND aso.so_id = p.so_id
    WHERE pe.codigo IN ('2025-1', '2025-2')
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS historico_planes FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)
    SELECT pe.periodo_id, a.asignatura_id, v.numero, v.curso_blackboard
    FROM secciones_historicas_quimica v
    JOIN abet.periodo pe ON pe.codigo = v.periodo
    JOIN abet.asignatura a ON a.codigo = '5643'
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS historico_secciones FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO acceso.usuario_autorizado (correo, rol, nombre)
    VALUES ('docente701@example.invalid', 'PROFESOR', 'Profesor Inventado Setecientos Uno'),
           ('docente702@example.invalid', 'PROFESOR', 'Profesor Inventado Setecientos Dos'),
           ('docente703@example.invalid', 'PROFESOR', 'Profesor Inventado Setecientos Tres'),
           ('coordinador.quimica@example.invalid', 'COORDINADOR', NULL)
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS historico_cuentas FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)
    SELECT u.usuario_id, s.seccion_id
    FROM secciones_historicas_quimica v
    JOIN abet.seccion s ON s.curso_blackboard = v.curso_blackboard
    JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id AND pe.codigo = v.periodo
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id AND a.codigo = '5643'
    JOIN acceso.usuario_autorizado u ON u.correo = v.correo AND u.activo AND u.rol = 'PROFESOR'
    WHERE s.numero = v.numero
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS historico_asignaciones FROM nuevas \gset

WITH nuevas AS (
    INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
    SELECT u.usuario_id, a.asignatura_id, pe.periodo_id
    FROM acceso.usuario_autorizado u
    JOIN abet.asignatura a ON a.codigo = '5643'
    JOIN abet.periodo pe ON pe.codigo IN ('2025-1', '2025-2')
    WHERE u.correo = 'coordinador.quimica@example.invalid' AND u.activo AND u.rol = 'COORDINADOR'
    ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING
    RETURNING 1
)
SELECT count(*) AS historico_alcances FROM nuevas \gset

DO $$
BEGIN
    IF (SELECT count(*)
        FROM abet.plan_medicion pm
        JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id
        JOIN abet.catalogo_version cv ON cv.catalogo_version_id = pm.catalogo_version_id
        JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id
        JOIN abet.pi p ON p.pi_id = pm.pi_id
        WHERE pe.codigo IN ('2025-1', '2025-2') AND a.codigo = '5643'
          AND cv.codigo = 'IND-2026' AND p.codigo = '6.1') <> 2 THEN
        RAISE EXCEPTION 'Falta el plan de 5643 con IND-2026 y PI 6.1 en 2025-1 o 2025-2.';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM secciones_historicas_quimica v
        WHERE NOT EXISTS (
            SELECT 1
            FROM abet.seccion s
            JOIN abet.periodo pe USING (periodo_id)
            JOIN abet.asignatura a USING (asignatura_id)
            JOIN acceso.docente_seccion d USING (seccion_id)
            JOIN acceso.usuario_autorizado u USING (usuario_id)
            WHERE pe.codigo = v.periodo AND a.codigo = '5643' AND s.numero = v.numero
              AND s.curso_blackboard = v.curso_blackboard
            GROUP BY s.seccion_id
            HAVING count(*) = 1 AND bool_and(u.correo = v.correo AND u.activo AND u.rol = 'PROFESOR')
        )
    ) THEN
        RAISE EXCEPTION 'Las secciones históricas de 5643 no tienen el curso de Blackboard o el único profesor previsto.';
    END IF;

    IF (SELECT count(*)
        FROM acceso.coordinacion_alcance ca
        JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
        JOIN abet.periodo pe ON pe.periodo_id = ca.periodo_id
        JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
        WHERE u.correo = 'coordinador.quimica@example.invalid' AND u.activo AND u.rol = 'COORDINADOR'
          AND pe.codigo IN ('2025-1', '2025-2') AND a.codigo = '5643') <> 2 THEN
        RAISE EXCEPTION 'Falta el alcance de 5643 para la coordinación de Química en 2025-1 o 2025-2.';
    END IF;
END
$$;

SELECT format('%s filas nuevas (%s vigencias, %s planes, %s secciones, %s cuentas, %s asignaciones y %s alcances).',
              :historico_vigencias + :historico_planes + :historico_secciones + :historico_cuentas
              + :historico_asignaciones + :historico_alcances,
              :historico_vigencias, :historico_planes, :historico_secciones, :historico_cuentas,
              :historico_asignaciones, :historico_alcances) AS historico_resumen \gset
\if :historico_aplicar
    COMMIT;
    \echo 'Histórico de Química en 2025-1 y 2025-2 guardado.' :historico_resumen
\else
    ROLLBACK;
    \echo 'Histórico de Química en 2025-1 y 2025-2 en seco. Escribiría' :historico_resumen
    \echo 'No se guardó nada. Use -v aplicar=1 para guardar.'
\endif
