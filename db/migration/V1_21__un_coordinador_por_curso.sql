-- V1_21  Un curso tiene una sola coordinación en cada periodo (solo DDL, enmienda J-192 de la spec 022, AD-384, FR-224 y
-- BR-ACCESO-13).
--
-- Desde J-191 escribe el análisis del curso y firma el R-18 solo la cuenta con la fila de asignatura del curso en el periodo.
-- J-192 (2026-12-15) fija que esa cuenta es una sola, porque Jefferson pidió que «la base debe impedir que sean dos
-- coordinadores en un curso». uq_coordinacion_alcance (V1_14) solo impide que una misma cuenta repita una fila, así que dos
-- cuentas distintas podían tener el mismo curso en el mismo periodo. El índice único parcial uq_coordinacion_alcance_curso
-- cuenta todas las filas de asignatura, de cuentas activas o dadas de baja, y no toca las filas de carrera, que siguen sin
-- límite. Cambiar la coordinación de un curso es quitar antes la fila de la cuenta anterior.
--
-- La migración no inserta, actualiza ni borra datos. Si la base ya tiene un curso con dos coordinaciones en un periodo, se
-- detiene antes de crear el índice y nombra el asignatura_id y el periodo_id, sin correos, para que se quite la fila que sobra
-- y se vuelva a migrar.

DO $$
DECLARE
    v_cursos text;
BEGIN
    SELECT string_agg(format('asignatura_id %s en periodo_id %s', asignatura_id, periodo_id), '; '
                      ORDER BY asignatura_id, periodo_id)
    INTO v_cursos
    FROM (SELECT asignatura_id, periodo_id FROM acceso.coordinacion_alcance
          WHERE asignatura_id IS NOT NULL
          GROUP BY asignatura_id, periodo_id HAVING count(*) > 1) AS repetidos;
    IF v_cursos IS NOT NULL THEN
        RAISE EXCEPTION 'V1_21: un curso tiene más de una coordinación en el periodo (%). Quite la fila que sobra en acceso.coordinacion_alcance y vuelva a migrar.', v_cursos;
    END IF;
END $$;

CREATE UNIQUE INDEX uq_coordinacion_alcance_curso ON acceso.coordinacion_alcance (asignatura_id, periodo_id)
    WHERE asignatura_id IS NOT NULL;
COMMENT ON INDEX acceso.uq_coordinacion_alcance_curso IS 'Un curso tiene una sola coordinación en cada periodo (J-192, BR-ACCESO-13): una sola fila de asignatura por asignatura y periodo, de una cuenta activa o dada de baja. Las filas de carrera no entran en el índice. Cambiar la coordinación de un curso es quitar antes la fila de la cuenta anterior.';
