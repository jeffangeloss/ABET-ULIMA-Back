-- Siembra del humo de la spec 022 con datos inventados (script de datos, no migración; T356 de specs/022-r18-oficial/tasks.md y
-- humo_r18_oficial.feature, US-287). Deja en la base desechable de scripts/api_local.sh --humo-022 lo que pide ese .feature.
-- Los cursos 999001 «Curso de prueba de varias secciones», con las secciones 901 y 902, y 999002 «Curso de prueba de una
-- sección», con la 901, de la carrera AMB en 2026-2, cada sección con su curso de Blackboard SINTETICO_20262_<curso>_<sección>
-- (la consulta Q21 de db/plataforma/neon/controles_neon.sql sigue en 0 filas). El plan de medición de AMB con el PI 5.1 en los dos
-- cursos. Las cuentas PROFESOR profesor.901@, profesor.902@ y profesor.999002@ (esta se llama «Ana Prueba Uno»), cada una con su
-- sección en acceso.docente_seccion. La cuenta COORDINADOR coordinacion.curso@ (se llama «Luis Prueba Dos») con el alcance de
-- las asignaturas 999001 y 999002 en 2026-2, que es la que escribe el R-18 de los dos cursos (J-191 de la spec 022, 2026-12-15),
-- y la cuenta COORDINADOR direccion.amb@ con el alcance de la carrera AMB y sin nombre, que solo los ve. Y el conjunto
-- de reglas R-HUMO-022 de AMB, APROBADO con META_LOGRO 0,80, NIVEL_ESPERADO 3, que es el del conjunto vigente de la API local, y los
-- otros tres parámetros DEFINIDOS (la consulta Q11 exige que un conjunto aprobado no deje ninguno pendiente, y sin
-- TRATO_SIN_EVIDENCIA definido el R-18 llevaría el sufijo _PROVISIONAL que el feature no espera, BR-R17-05 y BR-R17-06).
-- Todo es inventado. Los correos terminan en @example.invalid y el archivo no trae códigos de estudiante. No asigna contraseñas, que
-- scripts/api_local.sh guarda aparte como hash, ni crea estudiantes ni cargas, que las suben los profesores con los exports
-- humo_022_*.xlsx de tests/datos_inventados/.
-- Los correos, los números y los cursos son los de mundo_022 de tests/cargas_de_prueba.py, y tests/test_humo_022.py lo comprueba. «Ana
-- Prueba Uno» y «Luis Prueba Dos» son los dos únicos nombres de este archivo y no tienen la forma «Profesor Inventado …» de
-- tests/semillas_inventadas.py, porque el .feature los nombra así. El archivo no entra en la lista SEMILLAS de esa revisión, que
-- sigue exigiendo la forma inventada a las demás semillas, y tests/test_humo_022.py cierra la lista de estos dos nombres.
-- Se corre con el usuario dueño de la base, después de periodo_2026_2_inventado.sql, y se puede repetir. Cada INSERT usa ON CONFLICT
-- DO NOTHING, así que otra corrida no duplica filas ni cambia las que ya existen. La comprobación final detiene el script, y
-- deshace todo, si una fila existente no es la que describe esta cabecera.
--
--   psql -X -v ON_ERROR_STOP=1 -d <base desechable> -f db/datos/humo_022_inventado.sql

\set ON_ERROR_STOP 1

BEGIN;

-- Condición previa. periodo_2026_2_inventado.sql siembra la vigencia del catálogo en 2026-2 y el plan de 450002, con el
-- instrumento del SO 5 que este archivo copia para sus dos cursos.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1
                   FROM abet.catalogo_vigencia v
                   JOIN abet.periodo pe ON pe.periodo_id = v.periodo_id AND pe.codigo = '2026-2'
                   JOIN abet.catalogo_version cv ON cv.catalogo_version_id = v.catalogo_version_id
                                                AND cv.codigo = 'AMB-2026')
       OR NOT EXISTS (SELECT 1
                      FROM abet.asignatura_so aso
                      JOIN abet.asignatura a ON a.asignatura_id = aso.asignatura_id AND a.codigo = '450002'
                      JOIN abet.so s ON s.so_id = aso.so_id AND s.catalogo_version_id = aso.catalogo_version_id AND s.numero = 5)
       OR NOT EXISTS (SELECT 1 FROM acceso.usuario_autorizado WHERE correo = 'docente410@example.invalid') THEN
        RAISE EXCEPTION 'Faltan los datos de db/datos/periodo_2026_2_inventado.sql, que se aplica antes de este archivo';
    END IF;
END
$$;

-- Las dos asignaturas, en el plan de estudios de AMB y con el SO 5, con el instrumento del par de 450002 y el SO 5.
INSERT INTO abet.asignatura (codigo, nombre)
VALUES ('999001', 'Curso de prueba de varias secciones'),
       ('999002', 'Curso de prueba de una sección')
ON CONFLICT DO NOTHING;

INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)
SELECT cv.catalogo_version_id, a.asignatura_id, 5
FROM abet.catalogo_version cv
JOIN abet.asignatura a ON a.codigo IN ('999001', '999002')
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
JOIN abet.asignatura a ON a.codigo IN ('999001', '999002')
WHERE cv.codigo = 'AMB-2026'
ON CONFLICT DO NOTHING;

-- Las tres secciones, con el curso de Blackboard que declara la hoja de cada export humo_022_*.xlsx.
INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)
SELECT pe.periodo_id, a.asignatura_id, v.numero, v.curso_blackboard
FROM (VALUES ('999001', '901', 'SINTETICO_20262_999001_901'),
             ('999001', '902', 'SINTETICO_20262_999001_902'),
             ('999002', '901', 'SINTETICO_20262_999002_901')) AS v (asignatura, numero, curso_blackboard)
JOIN abet.periodo pe ON pe.codigo = '2026-2'
JOIN abet.asignatura a ON a.codigo = v.asignatura
ON CONFLICT DO NOTHING;

-- El plan de medición de los dos cursos en 2026-2, con el PI 5.1 del SO 5.
INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id, instrumento_id)
SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id, aso.instrumento_id
FROM abet.periodo pe
JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'
JOIN abet.asignatura a ON a.codigo IN ('999001', '999002')
JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = '5.1'
JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id
                           AND aso.asignatura_id = a.asignatura_id AND aso.so_id = p.so_id
WHERE pe.codigo = '2026-2'
ON CONFLICT DO NOTHING;

-- Las cinco cuentas, activas y sin contraseña. Una segunda corrida completa solo el nombre nulo y no cambia uno que ya existe.
INSERT INTO acceso.usuario_autorizado (correo, rol, nombre)
VALUES ('profesor.901@example.invalid', 'PROFESOR', NULL),
       ('profesor.902@example.invalid', 'PROFESOR', NULL),
       ('profesor.999002@example.invalid', 'PROFESOR', 'Ana Prueba Uno'),
       ('coordinacion.curso@example.invalid', 'COORDINADOR', 'Luis Prueba Dos'),
       ('direccion.amb@example.invalid', 'COORDINADOR', NULL)
ON CONFLICT (correo) DO UPDATE SET nombre = coalesce(acceso.usuario_autorizado.nombre, EXCLUDED.nombre);

-- Cada profesor dicta su sección. Las coordinaciones no dictan, porque ven los cursos por su alcance.
INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)
SELECT u.usuario_id, s.seccion_id
FROM (VALUES ('profesor.901@example.invalid', '999001', '901'),
             ('profesor.902@example.invalid', '999001', '902'),
             ('profesor.999002@example.invalid', '999002', '901')) AS v (correo, asignatura, numero)
JOIN acceso.usuario_autorizado u ON u.correo = v.correo
JOIN abet.periodo pe ON pe.codigo = '2026-2'
JOIN abet.asignatura a ON a.codigo = v.asignatura
JOIN abet.seccion s ON s.periodo_id = pe.periodo_id AND s.asignatura_id = a.asignatura_id AND s.numero = v.numero
ON CONFLICT DO NOTHING;

-- El alcance de la coordinación de los dos cursos (las asignaturas 999001 y 999002 en 2026-2), la única que escribe su R-18
-- (J-191), y el de la dirección de la carrera (AMB), que lo ve.
INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
SELECT u.usuario_id, a.asignatura_id, pe.periodo_id
FROM acceso.usuario_autorizado u
JOIN abet.asignatura a ON a.codigo IN ('999001', '999002')
JOIN abet.periodo pe ON pe.codigo = '2026-2'
WHERE u.correo = 'coordinacion.curso@example.invalid'
ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING;

INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)
SELECT u.usuario_id, c.carrera_id
FROM acceso.usuario_autorizado u
JOIN abet.carrera c ON c.codigo = 'AMB'
WHERE u.correo = 'direccion.amb@example.invalid'
ON CONFLICT DO NOTHING;

-- El conjunto de reglas de AMB para el humo, APROBADO por una instancia y no por una persona, con los cinco parámetros DEFINIDOS.
INSERT INTO abet.conjunto_reglas (carrera_id, version, estado, aprobado_por, aprobado_en)
SELECT c.carrera_id, 'R-HUMO-022', 'APROBADO', 'Comité de prueba', DATE '2026-10-01'
FROM abet.carrera c
WHERE c.codigo = 'AMB'
ON CONFLICT DO NOTHING;

INSERT INTO abet.parametro_valor (conjunto_reglas_id, clave, estado, valor_numero, valor_texto)
SELECT cr.conjunto_reglas_id, v.clave, 'DEFINIDO', v.valor_numero, v.valor_texto
FROM (VALUES ('META_LOGRO', CAST(0.80 AS numeric(9, 4)), CAST(NULL AS varchar(40))),
             ('NIVEL_ESPERADO', 3, NULL),
             ('CORTE_ROJO', 0.50, NULL),
             ('CONVERSION_NIVEL_0_1', NULL, NULL),
             ('TRATO_SIN_EVIDENCIA', NULL, 'SE_EXCLUYE_DEL_DENOMINADOR')) AS v (clave, valor_numero, valor_texto)
JOIN abet.conjunto_reglas cr ON cr.version = 'R-HUMO-022'
JOIN abet.carrera c ON c.carrera_id = cr.carrera_id AND c.codigo = 'AMB'
ON CONFLICT DO NOTHING;

INSERT INTO abet.conversion_nivel_0_1 (conjunto_reglas_id, nivel_original, valor_0_1)
SELECT cr.conjunto_reglas_id, v.nivel, v.valor
FROM (VALUES (1, 0.0000), (2, 0.3333), (3, 0.6667), (4, 1.0000)) AS v (nivel, valor)
JOIN abet.conjunto_reglas cr ON cr.version = 'R-HUMO-022'
JOIN abet.carrera c ON c.carrera_id = cr.carrera_id AND c.codigo = 'AMB'
ON CONFLICT DO NOTHING;

-- Comprobación final. Cada dato queda como lo describe la cabecera, aunque ya existiera antes. Los textos se ordenan con
-- COLLATE "C", así la comparación no depende de la configuración regional del servidor.
DO $$
DECLARE
    v_texto text;
BEGIN
    SELECT string_agg(a.codigo || '=' || a.nombre, ',' ORDER BY a.codigo COLLATE "C") INTO v_texto
    FROM abet.asignatura a WHERE a.codigo IN ('999001', '999002');
    IF v_texto IS DISTINCT FROM '999001=Curso de prueba de varias secciones,999002=Curso de prueba de una sección' THEN
        RAISE EXCEPTION 'Las asignaturas 999001 y 999002 no son las esperadas (%)', coalesce(v_texto, 'ninguna');
    END IF;

    SELECT string_agg(a.codigo || '/' || s.numero || '=' || coalesce(s.curso_blackboard, 'sin curso'), ','
                      ORDER BY a.codigo COLLATE "C", s.numero COLLATE "C") INTO v_texto
    FROM abet.seccion s
    JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id AND pe.codigo = '2026-2'
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id AND a.codigo IN ('999001', '999002');
    IF v_texto IS DISTINCT FROM '999001/901=SINTETICO_20262_999001_901,999001/902=SINTETICO_20262_999001_902,'
                                || '999002/901=SINTETICO_20262_999002_901' THEN
        RAISE EXCEPTION 'Las secciones de 999001 y 999002 en 2026-2 o su curso de Blackboard no son los esperados (%)',
            coalesce(v_texto, 'ninguna');
    END IF;

    SELECT string_agg(a.codigo || '=' || c.codigo || ':' || p.codigo, ',' ORDER BY a.codigo COLLATE "C", p.codigo COLLATE "C")
      INTO v_texto
    FROM abet.plan_medicion pm
    JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2'
    JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id AND a.codigo IN ('999001', '999002')
    JOIN abet.carrera c ON c.carrera_id = pm.carrera_id
    JOIN abet.pi p ON p.pi_id = pm.pi_id;
    IF v_texto IS DISTINCT FROM '999001=AMB:5.1,999002=AMB:5.1' THEN
        RAISE EXCEPTION 'El plan de medición de 999001 y 999002 en 2026-2 no es el PI 5.1 de AMB (%)', coalesce(v_texto, 'vacío');
    END IF;

    SELECT string_agg(u.correo || '=' || u.rol || ':' || coalesce(u.nombre, '-')
                      || CASE WHEN u.activo THEN '' ELSE ' inactivo' END, ',' ORDER BY u.correo COLLATE "C") INTO v_texto
    FROM acceso.usuario_autorizado u
    WHERE u.correo IN ('profesor.901@example.invalid', 'profesor.902@example.invalid', 'profesor.999002@example.invalid',
                       'coordinacion.curso@example.invalid', 'direccion.amb@example.invalid');
    IF v_texto IS DISTINCT FROM 'coordinacion.curso@example.invalid=COORDINADOR:Luis Prueba Dos,'
                                || 'direccion.amb@example.invalid=COORDINADOR:-,'
                                || 'profesor.901@example.invalid=PROFESOR:-,'
                                || 'profesor.902@example.invalid=PROFESOR:-,'
                                || 'profesor.999002@example.invalid=PROFESOR:Ana Prueba Uno' THEN
        RAISE EXCEPTION 'Las cuentas del humo no tienen el rol, el nombre o el estado esperados (%)', coalesce(v_texto, 'ninguna');
    END IF;

    -- Cada sección de los dos cursos tiene un solo profesor, el suyo, y ninguna de las cinco cuentas dicta otra cosa.
    SELECT string_agg(u.correo || '=' || a.codigo || '/' || s.numero, ',' ORDER BY u.correo COLLATE "C") INTO v_texto
    FROM acceso.docente_seccion d
    JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id
    JOIN abet.seccion s ON s.seccion_id = d.seccion_id
    JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id
    WHERE a.codigo IN ('999001', '999002')
       OR u.correo IN ('profesor.901@example.invalid', 'profesor.902@example.invalid', 'profesor.999002@example.invalid',
                       'coordinacion.curso@example.invalid', 'direccion.amb@example.invalid');
    IF v_texto IS DISTINCT FROM 'profesor.901@example.invalid=999001/901,profesor.902@example.invalid=999001/902,'
                                || 'profesor.999002@example.invalid=999002/901' THEN
        RAISE EXCEPTION 'Los profesores de las secciones del humo no son los esperados (%)', coalesce(v_texto, 'ninguno');
    END IF;

    SELECT string_agg(u.correo || '=' || coalesce('carrera ' || c.codigo, '')
                      || coalesce('asignatura ' || a.codigo || ' en ' || pe.codigo, ''), ','
                      ORDER BY u.correo COLLATE "C", a.codigo COLLATE "C")
      INTO v_texto
    FROM acceso.coordinacion_alcance ca
    JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
    LEFT JOIN abet.carrera c ON c.carrera_id = ca.carrera_id
    LEFT JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
    LEFT JOIN abet.periodo pe ON pe.periodo_id = ca.periodo_id
    WHERE u.correo IN ('profesor.901@example.invalid', 'profesor.902@example.invalid', 'profesor.999002@example.invalid',
                       'coordinacion.curso@example.invalid', 'direccion.amb@example.invalid');
    IF v_texto IS DISTINCT FROM 'coordinacion.curso@example.invalid=asignatura 999001 en 2026-2,'
                                || 'coordinacion.curso@example.invalid=asignatura 999002 en 2026-2,'
                                || 'direccion.amb@example.invalid=carrera AMB' THEN
        RAISE EXCEPTION 'El alcance de las coordinaciones del humo no es el esperado (%)', coalesce(v_texto, 'ninguno');
    END IF;

    SELECT cr.estado || '|' || (SELECT string_agg(pv.clave || '=' || pv.estado || ':' || coalesce(pv.valor_numero::text, '')
                                                  || coalesce(pv.valor_texto, ''), ',' ORDER BY pv.clave COLLATE "C")
                                FROM abet.parametro_valor pv WHERE pv.conjunto_reglas_id = cr.conjunto_reglas_id)
           || '|' || (SELECT count(*) FROM abet.conversion_nivel_0_1 cn WHERE cn.conjunto_reglas_id = cr.conjunto_reglas_id)
      INTO v_texto
    FROM abet.conjunto_reglas cr
    JOIN abet.carrera c ON c.carrera_id = cr.carrera_id AND c.codigo = 'AMB'
    WHERE cr.version = 'R-HUMO-022';
    IF v_texto IS DISTINCT FROM 'APROBADO|CONVERSION_NIVEL_0_1=DEFINIDO:,CORTE_ROJO=DEFINIDO:0.5000,META_LOGRO=DEFINIDO:0.8000,'
                                || 'NIVEL_ESPERADO=DEFINIDO:3.0000,TRATO_SIN_EVIDENCIA=DEFINIDO:SE_EXCLUYE_DEL_DENOMINADOR|4' THEN
        RAISE EXCEPTION 'El conjunto de reglas R-HUMO-022 de AMB no es el esperado (%)', coalesce(v_texto, 'ninguno');
    END IF;
    RAISE NOTICE 'Datos del humo de la 022 listos (999001 con 901 y 902, 999002 con 901, PI 5.1, cinco cuentas y R-HUMO-022 aprobado)';
END
$$;

COMMIT;
