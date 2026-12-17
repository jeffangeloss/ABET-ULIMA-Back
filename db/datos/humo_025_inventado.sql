-- Siembra del humo y de la medición de la spec 025 con datos inventados (script de datos, no migración; T633 de
-- specs/025-mi-siguiente-paso/tasks.md, FR-298, SC-158 y SC-159). Se corre después de db/datos/humo_022_inventado.sql en la base
-- desechable de scripts/api_local.sh --humo-025 y deja en ella las cuentas de los cinco perfiles de la medición de la maqueta V7.
--   profesor       profesor.901@, que dicta la 999001/901 (de humo_022) y la 999003/901.
--   prof_coord     coordinacion.curso@, que coordina 999001 y 999002 (de humo_022) y dicta la 999001/902 en lugar de profesor.902@,
--                  como dice la convención de spec.md («Cuando un escenario dice que coordinacion.curso dicta la 999001/902…»).
--   coord_curso    coordinacion.otra@, que coordina 999003 «Otro curso de prueba» y no dicta, como en mundo_022 de
--                  tests/cargas_de_prueba.py.
--   coord_carrera  direccion.amb@, con el alcance de la carrera AMB (de humo_022).
--   dir_doble      direccion.doble@, que dicta la 999004/901, coordina 999004 «Curso de prueba de la dirección» y coordina la
--                  carrera AMB, los tres papeles de la persona dir_doble de prototipos_navegacion/comun/persona_director.js.
-- Cada curso tiene una sola coordinación en 2026-2, como exige uq_coordinacion_alcance_curso (V1_21), así que coord_curso y
-- dir_doble coordinan cursos propios. Los dos cursos nuevos van en el plan de AMB con el PI 5.1 del SO 5, como 999001 y 999002, y
-- sus secciones con el curso de Blackboard SINTETICO_20262_<curso>_<sección> (la consulta Q21 sigue en 0 filas). Ninguna sección
-- nueva trae carga, porque los exports humo_022_*.xlsx declaran la hoja de 999001 y 999002, así que la 999003/901 y la 999004/901
-- quedan en el paso 1 del camino del R-17.
-- Todo es inventado. Los correos terminan en @example.invalid y el archivo no trae nombres de personas ni códigos de estudiante. Las
-- dos cuentas nuevas quedan sin nombre, así que el archivo no entra en la revisión de nombres de tests/semillas_inventadas.py. No
-- asigna contraseñas, que scripts/api_local.sh guarda aparte como hash.
-- Se corre con el usuario dueño de la base y se puede repetir. Cada INSERT usa ON CONFLICT DO NOTHING y el DELETE de la fila de
-- profesor.902@ no hace nada en otra corrida. La comprobación final detiene el script, y deshace todo, si una fila no es la que
-- describe esta cabecera. Después de este archivo, humo_022_inventado.sql ya no se puede volver a correr, porque su comprobación
-- final espera a profesor.902@ en la 999001/902.
--
--   psql -X -v ON_ERROR_STOP=1 -d <base desechable> -f db/datos/humo_025_inventado.sql

\set ON_ERROR_STOP 1

BEGIN;

-- Condición previa. humo_022_inventado.sql siembra 999001 con la 902, las cuentas coordinacion.curso@ y direccion.amb@ y el
-- conjunto R-HUMO-022, que este archivo no repite.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1
                   FROM abet.seccion s
                   JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id AND pe.codigo = '2026-2'
                   JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id AND a.codigo = '999001'
                   WHERE s.numero = '902')
       OR NOT EXISTS (SELECT 1 FROM acceso.usuario_autorizado WHERE correo = 'coordinacion.curso@example.invalid')
       OR NOT EXISTS (SELECT 1 FROM acceso.usuario_autorizado WHERE correo = 'direccion.amb@example.invalid')
       OR NOT EXISTS (SELECT 1 FROM abet.conjunto_reglas WHERE version = 'R-HUMO-022') THEN
        RAISE EXCEPTION 'Faltan los datos de db/datos/humo_022_inventado.sql, que se aplica antes de este archivo';
    END IF;
END
$$;

-- Los dos cursos nuevos, en el plan de estudios de AMB y con el SO 5, con el instrumento del par de 450002 y el SO 5.
INSERT INTO abet.asignatura (codigo, nombre)
VALUES ('999003', 'Otro curso de prueba'),
       ('999004', 'Curso de prueba de la dirección')
ON CONFLICT DO NOTHING;

INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)
SELECT cv.catalogo_version_id, a.asignatura_id, 5
FROM abet.catalogo_version cv
JOIN abet.asignatura a ON a.codigo IN ('999003', '999004')
WHERE cv.codigo = 'AMB-2026'
ON CONFLICT DO NOTHING;

INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id, instrumento_id)
SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id,
       (SELECT aso.instrumento_id
        FROM abet.asignatura_so aso
        JOIN abet.asignatura a2 ON a2.asignatura_id = aso.asignatura_id AND a2.codigo = '450002'
        WHERE aso.catalogo_version_id = cv.catalogo_version_id AND aso.so_id = s.so_id)
FROM abet.catalogo_version cv
JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero = 5
JOIN abet.asignatura a ON a.codigo IN ('999003', '999004')
WHERE cv.codigo = 'AMB-2026'
ON CONFLICT DO NOTHING;

INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)
SELECT pe.periodo_id, a.asignatura_id, v.numero, v.curso_blackboard
FROM (VALUES ('999003', '901', 'SINTETICO_20262_999003_901'),
             ('999004', '901', 'SINTETICO_20262_999004_901')) AS v (asignatura, numero, curso_blackboard)
JOIN abet.periodo pe ON pe.codigo = '2026-2'
JOIN abet.asignatura a ON a.codigo = v.asignatura
ON CONFLICT DO NOTHING;

INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id, instrumento_id)
SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id, aso.instrumento_id
FROM abet.periodo pe
JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'
JOIN abet.asignatura a ON a.codigo IN ('999003', '999004')
JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = '5.1'
JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id
                           AND aso.asignatura_id = a.asignatura_id AND aso.so_id = p.so_id
WHERE pe.codigo = '2026-2'
ON CONFLICT DO NOTHING;

-- Las dos cuentas nuevas, activas, sin nombre y sin contraseña.
INSERT INTO acceso.usuario_autorizado (correo, rol)
VALUES ('coordinacion.otra@example.invalid', 'COORDINADOR'),
       ('direccion.doble@example.invalid', 'COORDINADOR')
ON CONFLICT (correo) DO NOTHING;

-- La 999001/902 pasa de profesor.902@ a coordinacion.curso@, que así coordina su curso y dicta una de sus secciones.
DELETE FROM acceso.docente_seccion d
USING acceso.usuario_autorizado u, abet.seccion s, abet.asignatura a, abet.periodo pe
WHERE d.usuario_id = u.usuario_id AND u.correo = 'profesor.902@example.invalid'
  AND d.seccion_id = s.seccion_id AND s.asignatura_id = a.asignatura_id AND a.codigo = '999001' AND s.numero = '902'
  AND s.periodo_id = pe.periodo_id AND pe.codigo = '2026-2';

INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)
SELECT u.usuario_id, s.seccion_id
FROM (VALUES ('coordinacion.curso@example.invalid', '999001', '902'),
             ('profesor.901@example.invalid', '999003', '901'),
             ('direccion.doble@example.invalid', '999004', '901')) AS v (correo, asignatura, numero)
JOIN acceso.usuario_autorizado u ON u.correo = v.correo
JOIN abet.periodo pe ON pe.codigo = '2026-2'
JOIN abet.asignatura a ON a.codigo = v.asignatura
JOIN abet.seccion s ON s.periodo_id = pe.periodo_id AND s.asignatura_id = a.asignatura_id AND s.numero = v.numero
ON CONFLICT DO NOTHING;

-- coordinacion.otra@ coordina 999003 y direccion.doble@ coordina 999004 en 2026-2 y la carrera AMB.
INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
SELECT u.usuario_id, a.asignatura_id, pe.periodo_id
FROM (VALUES ('coordinacion.otra@example.invalid', '999003'),
             ('direccion.doble@example.invalid', '999004')) AS v (correo, asignatura)
JOIN acceso.usuario_autorizado u ON u.correo = v.correo
JOIN abet.asignatura a ON a.codigo = v.asignatura
JOIN abet.periodo pe ON pe.codigo = '2026-2'
ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING;

INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)
SELECT u.usuario_id, c.carrera_id
FROM acceso.usuario_autorizado u
JOIN abet.carrera c ON c.codigo = 'AMB'
WHERE u.correo = 'direccion.doble@example.invalid'
ON CONFLICT DO NOTHING;

-- Comprobación final. Cada dato queda como lo describe la cabecera, aunque ya existiera antes. Los textos se ordenan con
-- COLLATE "C", así la comparación no depende de la configuración regional del servidor.
DO $$
DECLARE
    v_texto text;
BEGIN
    SELECT string_agg(a.codigo || '=' || a.nombre, ',' ORDER BY a.codigo COLLATE "C") INTO v_texto
    FROM abet.asignatura a WHERE a.codigo IN ('999003', '999004');
    IF v_texto IS DISTINCT FROM '999003=Otro curso de prueba,999004=Curso de prueba de la dirección' THEN
        RAISE EXCEPTION 'Las asignaturas 999003 y 999004 no son las esperadas (%)', coalesce(v_texto, 'ninguna');
    END IF;

    SELECT string_agg(a.codigo || '/' || s.numero || '=' || coalesce(s.curso_blackboard, 'sin curso'), ','
                      ORDER BY a.codigo COLLATE "C", s.numero COLLATE "C") INTO v_texto
    FROM abet.seccion s
    JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id AND pe.codigo = '2026-2'
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id AND a.codigo IN ('999003', '999004');
    IF v_texto IS DISTINCT FROM '999003/901=SINTETICO_20262_999003_901,999004/901=SINTETICO_20262_999004_901' THEN
        RAISE EXCEPTION 'Las secciones de 999003 y 999004 en 2026-2 o su curso de Blackboard no son los esperados (%)',
            coalesce(v_texto, 'ninguna');
    END IF;

    SELECT string_agg(a.codigo || '=' || c.codigo || ':' || p.codigo, ',' ORDER BY a.codigo COLLATE "C", p.codigo COLLATE "C")
      INTO v_texto
    FROM abet.plan_medicion pm
    JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2'
    JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id AND a.codigo IN ('999003', '999004')
    JOIN abet.carrera c ON c.carrera_id = pm.carrera_id
    JOIN abet.pi p ON p.pi_id = pm.pi_id;
    IF v_texto IS DISTINCT FROM '999003=AMB:5.1,999004=AMB:5.1' THEN
        RAISE EXCEPTION 'El plan de medición de 999003 y 999004 en 2026-2 no es el PI 5.1 de AMB (%)', coalesce(v_texto, 'vacío');
    END IF;

    SELECT string_agg(u.correo || '=' || u.rol || ':' || coalesce(u.nombre, '-')
                      || CASE WHEN u.activo THEN '' ELSE ' inactivo' END, ',' ORDER BY u.correo COLLATE "C") INTO v_texto
    FROM acceso.usuario_autorizado u
    WHERE u.correo IN ('coordinacion.otra@example.invalid', 'direccion.doble@example.invalid');
    IF v_texto IS DISTINCT FROM 'coordinacion.otra@example.invalid=COORDINADOR:-,direccion.doble@example.invalid=COORDINADOR:-' THEN
        RAISE EXCEPTION 'Las cuentas nuevas del humo no tienen el rol, el nombre o el estado esperados (%)', coalesce(v_texto, 'ninguna');
    END IF;

    -- Quién dicta cada sección de los cuatro cursos, y nada más dictan las cuentas de los perfiles.
    SELECT string_agg(u.correo || '=' || a.codigo || '/' || s.numero, ','
                      ORDER BY u.correo COLLATE "C", a.codigo COLLATE "C", s.numero COLLATE "C") INTO v_texto
    FROM acceso.docente_seccion d
    JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id
    JOIN abet.seccion s ON s.seccion_id = d.seccion_id
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id
    WHERE a.codigo IN ('999001', '999002', '999003', '999004')
       OR u.correo IN ('profesor.901@example.invalid', 'profesor.902@example.invalid', 'coordinacion.curso@example.invalid',
                       'coordinacion.otra@example.invalid', 'direccion.amb@example.invalid', 'direccion.doble@example.invalid');
    IF v_texto IS DISTINCT FROM 'coordinacion.curso@example.invalid=999001/902,direccion.doble@example.invalid=999004/901,'
                                || 'profesor.901@example.invalid=999001/901,profesor.901@example.invalid=999003/901,'
                                || 'profesor.999002@example.invalid=999002/901' THEN
        RAISE EXCEPTION 'Los profesores de las secciones del humo no son los esperados (%)', coalesce(v_texto, 'ninguno');
    END IF;

    SELECT string_agg(u.correo || '=' || coalesce('carrera ' || c.codigo, '')
                      || coalesce('asignatura ' || a.codigo || ' en ' || pe.codigo, ''), ','
                      ORDER BY u.correo COLLATE "C", a.codigo COLLATE "C" NULLS FIRST)
      INTO v_texto
    FROM acceso.coordinacion_alcance ca
    JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
    LEFT JOIN abet.carrera c ON c.carrera_id = ca.carrera_id
    LEFT JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
    LEFT JOIN abet.periodo pe ON pe.periodo_id = ca.periodo_id
    WHERE u.correo IN ('coordinacion.curso@example.invalid', 'coordinacion.otra@example.invalid',
                       'direccion.amb@example.invalid', 'direccion.doble@example.invalid');
    IF v_texto IS DISTINCT FROM 'coordinacion.curso@example.invalid=asignatura 999001 en 2026-2,'
                                || 'coordinacion.curso@example.invalid=asignatura 999002 en 2026-2,'
                                || 'coordinacion.otra@example.invalid=asignatura 999003 en 2026-2,'
                                || 'direccion.amb@example.invalid=carrera AMB,'
                                || 'direccion.doble@example.invalid=carrera AMB,'
                                || 'direccion.doble@example.invalid=asignatura 999004 en 2026-2' THEN
        RAISE EXCEPTION 'El alcance de las coordinaciones del humo no es el esperado (%)', coalesce(v_texto, 'ninguno');
    END IF;

    -- Las dos secciones nuevas nacen sin ninguna carga, en ningún estado, para que el humo las vea en «Sin carga».
    SELECT string_agg(a.codigo || '/' || s.numero || '=' || c.estado, ',' ORDER BY a.codigo COLLATE "C", c.carga_id) INTO v_texto
    FROM abet.carga c
    JOIN abet.seccion s ON s.seccion_id = c.seccion_id
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id
    WHERE a.codigo IN ('999003', '999004');
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'Las secciones 901 de 999003 y 999004 ya tienen cargas (%)', v_texto;
    END IF;
    RAISE NOTICE 'Datos del humo de la 025 listos (999003 y 999004 con su 901 y los cinco perfiles de la medición)';
END
$$;

COMMIT;
