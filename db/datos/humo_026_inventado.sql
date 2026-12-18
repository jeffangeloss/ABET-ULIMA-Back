-- Siembra del humo del tablero por rol de la spec 026 con datos inventados (script de datos, no migración; T815 de
-- specs/026-tablero-por-rol/tasks.md). Se corre al final de scripts/api_local.sh --humo-026, sobre la base del humo del tablero de
-- hoy (e2e/humo_tablero.spec.ts del Front): la demostración de la spec 011, Química General (5643) en 2026-1 con sus cargas
-- PUBLICADA de las secciones 701 a 703 y los datos de 2026-2 con las cargas de 450002/413, 5674/401 y 6511/401. No agrega cursos,
-- secciones ni cargas: suma cuentas sobre esas filas y deja las cuatro vistas del tablero.
--   profesor           profesor.tablero026@example.invalid, PROFESOR que dicta la 701 y la 702 de 5643 en 2026-1. Las dos las comparte con otro
--                      profesor (docente701@example.invalid y docente702@example.invalid), y la 703 de docente703@example.invalid no es suya. Ve 2 secciones, de 1 curso, y
--                      ningún nombre de profesor.
--   curso de varios    coordinador.quimica@example.invalid, que ya existe (quimica_2026_1_inventado.sql) con el alcance de 5643 en 2026-1, 2025-1 y
--                      2025-2, porque uq_coordinacion_alcance_curso (V1_21) deja una sola coordinación por curso y periodo. Este
--                      archivo no lo toca. Ve las secciones con carga de 5643, dictadas por docente701@example.invalid, docente702@example.invalid y docente703@example.invalid.
--   curso de uno       coordinacion.uno026@example.invalid, COORDINADOR con el alcance de 6511 en 2026-2, que dicta solo docente.lenguaje401@example.invalid en su
--                      sección 401. Ve 1 sección, 1 profesor.
--   carrera            coordinacion.carrera026@example.invalid, COORDINADOR con el alcance de la carrera AMB, como coordinacion@example.invalid y direccion.amb@example.invalid.
--                      Ve las secciones con carga de 450002, 5674 y 6511 de Ambiental, de 3 cursos y 3 profesores.
-- Todo es inventado. Los correos terminan en @example.invalid y el archivo no trae nombres de personas ni códigos de estudiante.
-- Las tres cuentas nuevas quedan sin nombre, así que el archivo no entra en la revisión de nombres de tests/semillas_inventadas.py.
-- No asigna contraseñas, que scripts/api_local.sh guarda aparte como hash.
-- Se corre con el usuario dueño de la base y se puede repetir. Cada INSERT usa ON CONFLICT DO NOTHING. La comprobación final
-- detiene el script, y deshace todo, si una fila no es la que describe esta cabecera.
--
--   psql -X -v ON_ERROR_STOP=1 -d <base desechable> -f db/datos/humo_026_inventado.sql

\set ON_ERROR_STOP 1

BEGIN;

-- Condición previa. La demostración de la spec 011 y los datos de 2026-2 dejan las cargas PUBLICADA que esta siembra reusa.
DO $$
DECLARE
    v_texto text;
BEGIN
    SELECT string_agg(a.codigo || '/' || pe.codigo || '/' || s.numero, ',' ORDER BY a.codigo COLLATE "C", pe.codigo COLLATE "C",
                      s.numero COLLATE "C") INTO v_texto
    FROM abet.carga c
    JOIN abet.seccion s ON s.seccion_id = c.seccion_id
    JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id
    WHERE c.estado = 'PUBLICADA'
      AND ((a.codigo = '5643' AND pe.codigo = '2026-1' AND s.numero IN ('701', '702', '703'))
           OR (a.codigo = '6511' AND pe.codigo = '2026-2' AND s.numero = '401'));
    IF v_texto IS DISTINCT FROM '5643/2026-1/701,5643/2026-1/702,5643/2026-1/703,6511/2026-2/401' THEN
        RAISE EXCEPTION 'Faltan las cargas publicadas de la demostración 011 y de 2026-2 (%)', coalesce(v_texto, 'ninguna');
    END IF;
    IF (SELECT count(*) FROM acceso.usuario_autorizado
        WHERE correo IN ('docente701@example.invalid', 'docente702@example.invalid', 'docente703@example.invalid',
                         'docente.lenguaje401@example.invalid', 'coordinador.quimica@example.invalid')) <> 5 THEN
        RAISE EXCEPTION 'Faltan las cuentas de la demostración 011 y de 2026-2 que esta siembra reusa';
    END IF;
END
$$;

-- Las tres cuentas nuevas, activas, sin nombre y sin contraseña.
INSERT INTO acceso.usuario_autorizado (correo, rol)
VALUES ('profesor.tablero026@example.invalid', 'PROFESOR'),
       ('coordinacion.uno026@example.invalid', 'COORDINADOR'),
       ('coordinacion.carrera026@example.invalid', 'COORDINADOR')
ON CONFLICT (correo) DO NOTHING;

-- El profesor dicta la 701 y la 702 de 5643 en 2026-1, junto a docente701@example.invalid y docente702@example.invalid.
INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)
SELECT u.usuario_id, s.seccion_id
FROM acceso.usuario_autorizado u
JOIN abet.periodo pe ON pe.codigo = '2026-1'
JOIN abet.asignatura a ON a.codigo = '5643'
JOIN abet.seccion s ON s.periodo_id = pe.periodo_id AND s.asignatura_id = a.asignatura_id AND s.numero IN ('701', '702')
WHERE u.correo = 'profesor.tablero026@example.invalid'
ON CONFLICT DO NOTHING;

-- La coordinación del curso de uno coordina 6511 en 2026-2.
INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
SELECT u.usuario_id, a.asignatura_id, pe.periodo_id
FROM acceso.usuario_autorizado u
JOIN abet.asignatura a ON a.codigo = '6511'
JOIN abet.periodo pe ON pe.codigo = '2026-2'
WHERE u.correo = 'coordinacion.uno026@example.invalid'
ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING;

-- La coordinación de la carrera coordina AMB.
INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)
SELECT u.usuario_id, c.carrera_id
FROM acceso.usuario_autorizado u
JOIN abet.carrera c ON c.codigo = 'AMB'
WHERE u.correo = 'coordinacion.carrera026@example.invalid'
ON CONFLICT DO NOTHING;

-- Comprobación final. Cada dato queda como lo describe la cabecera, aunque ya existiera antes. Los textos se ordenan con
-- COLLATE "C", así la comparación no depende de la configuración regional del servidor.
DO $$
DECLARE
    v_texto text;
BEGIN
    SELECT string_agg(u.correo || '=' || u.rol || ':' || coalesce(u.nombre, '-')
                      || CASE WHEN u.activo THEN '' ELSE ' inactivo' END, ',' ORDER BY u.correo COLLATE "C") INTO v_texto
    FROM acceso.usuario_autorizado u
    WHERE u.correo IN ('profesor.tablero026@example.invalid', 'coordinacion.uno026@example.invalid',
                       'coordinacion.carrera026@example.invalid');
    IF v_texto IS DISTINCT FROM 'coordinacion.carrera026@example.invalid=COORDINADOR:-,'
                                || 'coordinacion.uno026@example.invalid=COORDINADOR:-,'
                                || 'profesor.tablero026@example.invalid=PROFESOR:-' THEN
        RAISE EXCEPTION 'Las cuentas nuevas del humo 026 no tienen el rol, el nombre o el estado esperados (%)',
            coalesce(v_texto, 'ninguna');
    END IF;

    -- Quién dicta cada sección que ven las cuatro vistas.
    SELECT string_agg(a.codigo || '/' || pe.codigo || '/' || s.numero || '=' || u.correo, ','
                      ORDER BY a.codigo COLLATE "C", pe.codigo COLLATE "C", s.numero COLLATE "C", u.correo COLLATE "C") INTO v_texto
    FROM acceso.docente_seccion d
    JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id
    JOIN abet.seccion s ON s.seccion_id = d.seccion_id
    JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id
    WHERE (a.codigo = '5643' AND pe.codigo = '2026-1' AND s.numero IN ('701', '702', '703'))
       OR (a.codigo = '6511' AND pe.codigo = '2026-2')
       OR u.correo IN ('profesor.tablero026@example.invalid', 'coordinacion.uno026@example.invalid',
                       'coordinacion.carrera026@example.invalid');
    IF v_texto IS DISTINCT FROM '5643/2026-1/701=docente701@example.invalid,5643/2026-1/701=profesor.tablero026@example.invalid,'
                                || '5643/2026-1/702=docente702@example.invalid,5643/2026-1/702=profesor.tablero026@example.invalid,'
                                || '5643/2026-1/703=docente703@example.invalid,'
                                || '6511/2026-2/401=docente.lenguaje401@example.invalid' THEN
        RAISE EXCEPTION 'Los profesores de las secciones del humo 026 no son los esperados (%)', coalesce(v_texto, 'ninguno');
    END IF;

    SELECT string_agg(u.correo || '=' || coalesce('carrera ' || c.codigo, '')
                      || coalesce('asignatura ' || a.codigo || ' en ' || pe.codigo, ''), ','
                      ORDER BY u.correo COLLATE "C", a.codigo COLLATE "C" NULLS FIRST, pe.codigo COLLATE "C" NULLS FIRST)
      INTO v_texto
    FROM acceso.coordinacion_alcance ca
    JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
    LEFT JOIN abet.carrera c ON c.carrera_id = ca.carrera_id
    LEFT JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
    LEFT JOIN abet.periodo pe ON pe.periodo_id = ca.periodo_id
    WHERE u.correo IN ('coordinador.quimica@example.invalid', 'coordinacion.uno026@example.invalid',
                       'coordinacion.carrera026@example.invalid');
    IF v_texto IS DISTINCT FROM 'coordinacion.carrera026@example.invalid=carrera AMB,'
                                || 'coordinacion.uno026@example.invalid=asignatura 6511 en 2026-2,'
                                || 'coordinador.quimica@example.invalid=asignatura 5643 en 2025-1,'
                                || 'coordinador.quimica@example.invalid=asignatura 5643 en 2025-2,'
                                || 'coordinador.quimica@example.invalid=asignatura 5643 en 2026-1' THEN
        RAISE EXCEPTION 'El alcance de las coordinaciones del humo 026 no es el esperado (%)', coalesce(v_texto, 'ninguno');
    END IF;
    RAISE NOTICE 'Datos del humo de la 026 listos (profesor de la 701 y la 702 de 5643, coordinación de 6511 y de la carrera AMB)';
END
$$;

COMMIT;
