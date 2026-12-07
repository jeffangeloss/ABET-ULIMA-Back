-- Retiro de la demo de 2026-2 en la rama develop de Neon (script de datos, no migración; spec 013, US-113, FR-001 a
-- FR-003). Quita las secciones inventadas de 2026-2 con sus cargas, sus mediciones, sus borradores y declaraciones de la
-- mejora y sus asignaciones, para que la 410 real de 450002 no herede cargas, profesores ni descripciones de la demo.
-- La demo es toda sección del periodo 2026-2 cuyo curso de Blackboard empieza con SINTETICO_, y nunca se identifica por
-- el número de sección. El periodo 2026-1 no se toca, ni siquiera las secciones SINTETICO_ de Química.
-- Orden de las claves foráneas (FR-002), de los hijos a los padres: mejora_declaracion_pi, mejora_declaracion,
-- mejora_borrador_pi, mejora_borrador, medicion, rechazo_fila, carga_fila, carga_columna, las cargas (primero la que
-- reemplaza y al final la reemplazada), los archivo_origen y los estudiante que quedan sin ninguna carga en todo el
-- esquema, docente_seccion y seccion. Después da de baja (activo = false, sin borrar ninguna cuenta) a las cuentas
-- example.invalid asignadas a esas secciones y a las cuentas example.invalid COORDINADOR que ven la carrera AMB, salvo
-- coordinacion@example.invalid, la cuenta de seguimiento de J-86. A estas últimas no se les quita el alcance, porque una
-- cuenta COORDINADOR activa sin alcance rompe el control Q20 de controles_neon.sql. La baja de coordinacion@example.invalid
-- no se hace aquí. La hace db/herramientas/baja_coordinacion_de_prueba.py (spec 016, US-140), que exige antes la cuenta real
-- de la carrera y cierra sus sesiones, y este guion, que corre solo en develop, nunca la da de baja.
--
-- Condiciones. Corre solo si el comentario de la base es «abet.entorno=preview» (marcar_entorno.sql), así que la rama
-- principal y una base sin marca terminan con error antes de escribir. También se niega, sin escribir, si una sección
-- de la demo tiene asignada una cuenta que no es de example.invalid, o si una cuenta example.invalid de la demo dicta
-- otra sección que no es de la demo.
--
-- Por omisión corre en seco: hace todo dentro de una transacción y la deshace al final, e imprime una tabla de filas por
-- tabla y una línea «esperado=tabla:n,...» con los mismos conteos en una sola línea. Con -v aplicar=1 exige -v esperado
-- con esa misma cadena, recalcula los conteos dentro de la transacción y, si difieren, se detiene y deshace todo. Además
-- cada DELETE y cada UPDATE debe afectar exactamente las filas contadas. El informe da solo conteos, nunca un correo,
-- un nombre ni un código de estudiante.
--
-- Se corre con el usuario dueño de la base y la conexión directa, porque abet_app no tiene DELETE. En Neon lo corre
-- Jefferson desde el Windows con en_windows.py, con respaldo cifrado previo, primero en seco, nunca desde la Mac.
--
--   psql "host=$NEON_HOST dbname=$NEON_DB user=$NEON_DB_USER sslmode=verify-full sslrootcert=system" \
--        -X -v ON_ERROR_STOP=1 -f db/datos/retirar_demo_2026_2.sql
--   psql ... -X -v ON_ERROR_STOP=1 -v aplicar=1 -v esperado=CADENA -f db/datos/retirar_demo_2026_2.sql

\set ON_ERROR_STOP 1
\set QUIET on
\pset format unaligned
\pset tuples_only on
\if :{?aplicar}
\else
    \set aplicar 0
\endif

BEGIN;

-- Marca de entorno. Sin ella, o con la de la rama principal, no se escribe nada.
DO $$
DECLARE
    v_marca text := coalesce((SELECT shobj_description(d.oid, 'pg_database') FROM pg_database d
                              WHERE d.datname = current_database()), 'ninguna');
BEGIN
    IF v_marca <> 'abet.entorno=preview' THEN
        RAISE EXCEPTION 'La base debe estar marcada con abet.entorno=preview (marcar_entorno.sql) y tiene «%». No se escribió nada.',
            v_marca;
    END IF;
END
$$;

-- Lo que se retira, calculado una sola vez antes de borrar nada.
CREATE TEMP TABLE _demo_seccion ON COMMIT DROP AS
SELECT s.seccion_id
FROM abet.seccion s
JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id AND pe.codigo = '2026-2'
WHERE s.curso_blackboard LIKE 'SINTETICO\_%' ESCAPE '\';

CREATE TEMP TABLE _demo_carga ON COMMIT DROP AS
SELECT c.carga_id, c.archivo_id FROM abet.carga c WHERE c.seccion_id IN (SELECT seccion_id FROM _demo_seccion);

-- Archivos y estudiantes que quedan sin ninguna carga fuera de la demo, en todo el esquema.
CREATE TEMP TABLE _demo_archivo ON COMMIT DROP AS
SELECT DISTINCT d.archivo_id FROM _demo_carga d
WHERE NOT EXISTS (SELECT 1 FROM abet.carga c WHERE c.archivo_id = d.archivo_id
                  AND c.carga_id NOT IN (SELECT carga_id FROM _demo_carga));

CREATE TEMP TABLE _demo_estudiante ON COMMIT DROP AS
SELECT DISTINCT f.estudiante_id FROM abet.carga_fila f
WHERE f.carga_id IN (SELECT carga_id FROM _demo_carga)
  AND NOT EXISTS (SELECT 1 FROM abet.carga_fila o WHERE o.estudiante_id = f.estudiante_id
                  AND o.carga_id NOT IN (SELECT carga_id FROM _demo_carga))
  AND NOT EXISTS (SELECT 1 FROM abet.medicion m WHERE m.estudiante_id = f.estudiante_id
                  AND m.carga_id NOT IN (SELECT carga_id FROM _demo_carga));

-- Cuentas de baja: las example.invalid asignadas a la demo y las COORDINADOR example.invalid con la carrera AMB.
CREATE TEMP TABLE _demo_usuario ON COMMIT DROP AS
SELECT DISTINCT u.usuario_id FROM acceso.docente_seccion d
JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id
WHERE d.seccion_id IN (SELECT seccion_id FROM _demo_seccion) AND u.correo LIKE '%@example.invalid' AND u.activo;

CREATE TEMP TABLE _demo_coordinacion ON COMMIT DROP AS
SELECT DISTINCT u.usuario_id FROM acceso.usuario_autorizado u
JOIN acceso.coordinacion_alcance ca ON ca.usuario_id = u.usuario_id
JOIN abet.carrera c ON c.carrera_id = ca.carrera_id AND c.codigo = 'AMB'
WHERE u.rol = 'COORDINADOR' AND u.activo AND u.correo LIKE '%@example.invalid'
  AND u.correo <> 'coordinacion@example.invalid';

-- Conteos por tabla, en el orden de FR-002.
CREATE TEMP TABLE _conteo (orden integer PRIMARY KEY, tabla text NOT NULL, n bigint NOT NULL) ON COMMIT DROP;
INSERT INTO _conteo (orden, tabla, n)
SELECT 1, 'mejora_declaracion_pi', count(*) FROM abet.mejora_declaracion_pi WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 2, 'mejora_declaracion', count(*) FROM abet.mejora_declaracion WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 3, 'mejora_borrador_pi', count(*) FROM abet.mejora_borrador_pi WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 4, 'mejora_borrador', count(*) FROM abet.mejora_borrador WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 5, 'medicion', count(*) FROM abet.medicion WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 6, 'rechazo_fila', count(*) FROM abet.rechazo_fila WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 7, 'carga_fila', count(*) FROM abet.carga_fila WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 8, 'carga_columna', count(*) FROM abet.carga_columna WHERE carga_id IN (SELECT carga_id FROM _demo_carga)
UNION ALL SELECT 9, 'carga', count(*) FROM _demo_carga
UNION ALL SELECT 10, 'archivo_origen', count(*) FROM _demo_archivo
UNION ALL SELECT 11, 'estudiante', count(*) FROM _demo_estudiante
UNION ALL SELECT 12, 'docente_seccion', count(*) FROM acceso.docente_seccion WHERE seccion_id IN (SELECT seccion_id FROM _demo_seccion)
UNION ALL SELECT 13, 'seccion', count(*) FROM _demo_seccion
UNION ALL SELECT 14, 'usuario_baja', count(*) FROM _demo_usuario
UNION ALL SELECT 15, 'coordinacion_baja', count(*) FROM _demo_coordinacion;

-- Condiciones que detienen el retiro sin escribir.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM acceso.docente_seccion d JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id
               WHERE d.seccion_id IN (SELECT seccion_id FROM _demo_seccion) AND u.correo NOT LIKE '%@example.invalid') THEN
        RAISE EXCEPTION 'Una sección de la demo tiene asignada una cuenta que no es de example.invalid. No se escribió nada.';
    END IF;
    IF EXISTS (SELECT 1 FROM acceso.docente_seccion d WHERE d.usuario_id IN (SELECT usuario_id FROM _demo_usuario)
               AND d.seccion_id NOT IN (SELECT seccion_id FROM _demo_seccion)) THEN
        RAISE EXCEPTION 'Una cuenta de la demo dicta también una sección que no es de la demo. No se escribió nada.';
    END IF;
END
$$;

SELECT string_agg(tabla || ':' || n, ',' ORDER BY orden) AS huella FROM _conteo \gset
SELECT tabla || ': ' || n FROM _conteo ORDER BY orden;
\echo 'esperado=':huella

\if :aplicar
    \if :{?esperado}
    \else
        DO $$ BEGIN RAISE EXCEPTION 'Falta -v esperado, con la cadena de la línea esperado= de la corrida en seco. No se escribió nada.'; END $$;
    \endif
    SELECT (:'esperado' = :'huella') AS coincide \gset
    \if :coincide
    \else
        DO $$ BEGIN RAISE EXCEPTION 'Los conteos de hoy no coinciden con -v esperado. Repita la corrida en seco. No se escribió nada.'; END $$;
    \endif
\endif

-- Borrado en el orden de FR-002. Cada paso compara las filas que afectó con las que contó, y una diferencia detiene el
-- guion y deshace toda la transacción.
CREATE FUNCTION pg_temp.verificar(p_orden integer, p_afectadas bigint) RETURNS void
LANGUAGE plpgsql AS $f$
DECLARE
    v_tabla  text;
    v_contada bigint;
BEGIN
    SELECT tabla, n INTO v_tabla, v_contada FROM _conteo WHERE orden = p_orden;
    IF p_afectadas <> v_contada THEN
        RAISE EXCEPTION 'El paso de % afectó % filas y el conteo esperado era %. Se deshizo todo.',
            v_tabla, p_afectadas, v_contada;
    END IF;
END
$f$;

DO $$
DECLARE
    v_n     bigint;
    v_total bigint := 0;
BEGIN
    DELETE FROM abet.mejora_declaracion_pi WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(1, v_n);
    DELETE FROM abet.mejora_declaracion WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(2, v_n);
    DELETE FROM abet.mejora_borrador_pi WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(3, v_n);
    DELETE FROM abet.mejora_borrador WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(4, v_n);
    DELETE FROM abet.medicion WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(5, v_n);
    DELETE FROM abet.rechazo_fila WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(6, v_n);
    DELETE FROM abet.carga_fila WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(7, v_n);
    DELETE FROM abet.carga_columna WHERE carga_id IN (SELECT carga_id FROM _demo_carga);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(8, v_n);
    -- Una carga que reemplaza a otra sale antes que la reemplazada, ronda por ronda, empezando por las que ninguna
    -- otra reemplaza.
    LOOP
        DELETE FROM abet.carga c WHERE c.carga_id IN (SELECT carga_id FROM _demo_carga)
          AND NOT EXISTS (SELECT 1 FROM abet.carga r WHERE r.reemplaza_carga_id = c.carga_id);
        GET DIAGNOSTICS v_n = ROW_COUNT;
        EXIT WHEN v_n = 0;
        v_total := v_total + v_n;
    END LOOP;
    PERFORM pg_temp.verificar(9, v_total);
    DELETE FROM abet.archivo_origen WHERE archivo_id IN (SELECT archivo_id FROM _demo_archivo);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(10, v_n);
    DELETE FROM abet.estudiante WHERE estudiante_id IN (SELECT estudiante_id FROM _demo_estudiante);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(11, v_n);
    DELETE FROM acceso.docente_seccion WHERE seccion_id IN (SELECT seccion_id FROM _demo_seccion);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(12, v_n);
    DELETE FROM abet.seccion WHERE seccion_id IN (SELECT seccion_id FROM _demo_seccion);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(13, v_n);
    UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id IN (SELECT usuario_id FROM _demo_usuario);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(14, v_n);
    UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id IN (SELECT usuario_id FROM _demo_coordinacion);
    GET DIAGNOSTICS v_n = ROW_COUNT;
    PERFORM pg_temp.verificar(15, v_n);
END
$$;

\if :aplicar
    COMMIT;
    \echo 'Retiro de la demo de 2026-2 guardado.'
\else
    ROLLBACK;
    \echo 'Retiro de la demo de 2026-2 en seco. No se guardó nada, y -v aplicar=1 con -v esperado lo guarda.'
\endif
