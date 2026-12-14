-- Plan de medición de los cursos de Ambiental en 2026-2 (script de datos, no migración; spec 013, US-114, FR-004,
-- FR-005 y FR-014, D-66 y J-83). Registra en abet.plan_medicion, con la vigencia AMB-2026, los PI de cada curso de la prueba y la
-- descripción de su instrumento. Los pares curso y PI van en el VALUES de _plan_declarado: todos los PI de cada SO del
-- curso (D-66, resuelta por Stefanny el 2026-12-07; spec 016), y las descripciones salen de un CSV de
-- UTF-8 con encabezado (asignatura,pi,descripcion) que vive fuera de todo repositorio. Las descripciones reales nunca
-- entran a git.
--
-- El CSV se llama descripciones_plan_2026_2.csv y se busca en la carpeta de -v carpeta, a la que el guion entra con \cd,
-- porque \copy no interpola variables. Antes de leerlo, el guion se niega si la carpeta está dentro de un repositorio de
-- git, que psql comprueba con git rev-parse. Si git falta o no puede decirlo, también se niega.
--
-- Antes de escribir comprueba que Ambiental tiene AMB-2026 vigente en 2026-2, que cada par curso y PI pertenece a un SO
-- del curso en abet.asignatura_so de AMB-2026 (si no, se detiene nombrando el curso y el PI) y que el CSV no trae un
-- par que el plan no declara. Una fila que ya existe con otra descripción se actualiza y se informa. Una fila con
-- cargas (abet.carga_columna la referencia) cuya descripción cambiaría detiene todo nombrando el curso, sin escribir,
-- salvo que el curso venga en el permiso explícito -v con_cargas, una lista de códigos separados por comas (FR-014). El
-- R-17 y el R-18 leen el plan al descargarse y la carga no guarda copia de la descripción, así que la evidencia ya
-- publicada de ese curso sale después con la descripción nueva. Un curso del permiso que el plan no declara detiene todo.
-- Las filas del plan de los cursos declarados se bloquean con FOR UPDATE antes de mirar sus cargas, como en
-- instrumento_plan_ambiental_2026_2.sql, para que una carga que se publica durante la corrida espere. Una fila del CSV
-- vacía deja la descripción nula, y una fila existente que el CSV no trae conserva la suya. Las filas de la base de esos
-- cursos que el guion no declara se informan y no se borran.
--
-- Marca de entorno (spec 016, US-138, FR-020, BR-PERIODO-08). Con la marca abet.entorno=preview de develop corre como
-- siempre. Con la marca abet.entorno=production de la rama principal corre solo con -v principal=1, y sin ese permiso
-- termina con error antes de leer el CSV. Con esa marca y -v aplicar=1 exige además -v esperado con la huella que informa
-- la corrida en seco (la línea «esperado=»), la recalcula dentro de la transacción y la deshace entera si difiere. La
-- huella resume cuántas filas del plan son nuevas, cuántas cambian de descripción, cuántas de ellas tienen cargas y cambian
-- con el permiso de su curso y cuántas quedan iguales, con un resumen md5 de cada curso, PI, estado y descripción, y nunca
-- muestra una descripción. Cualquier otra marca, o ninguna, termina
-- con error sin escribir.
--
-- Corre en seco salvo con -v aplicar=1. En seco hace lo mismo en una transacción que se deshace al final. Repetirlo no
-- duplica ni cambia filas, y la segunda corrida informa 0 filas nuevas y 0 descripciones cambiadas. Se corre con el usuario
-- dueño de la base y la conexión directa. En Neon lo corre Jefferson desde el Windows con en_windows.py, primero en seco,
-- después de confirmar el PI de cada profesor y del retiro de la demo, nunca desde la Mac.
--
--   psql "host=$NEON_HOST dbname=$NEON_DB user=$NEON_DB_USER sslmode=verify-full sslrootcert=system" \
--        -X -v ON_ERROR_STOP=1 -v carpeta=RUTA_DE_LA_CARPETA -v aplicar=1 -f db/datos/plan_ambiental_2026_2.sql
--   En la rama principal: -v principal=1 y, para escribir, -v aplicar=1 -v esperado=HUELLA_DE_LA_CORRIDA_EN_SECO.
--   Un curso con cargas: -v con_cargas=450002, en la corrida en seco y en la que escribe.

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
\if :{?con_cargas}
\else
    \set con_cargas ''
\endif
\if :{?carpeta}
\else
    DO $$ BEGIN RAISE EXCEPTION 'Falta -v carpeta, la carpeta de descripciones_plan_2026_2.csv, que va fuera de todo repositorio.'; END $$;
\endif

-- La carpeta debe estar fuera de todo repositorio. El comando lleva :'carpeta' con comillas de psql, que las pone para
-- el shell de cada sistema, y 2>&1 junta el mensaje de git, que sale por la salida de error, con su respuesta.
\set dentro `git -C :'carpeta' rev-parse --is-inside-work-tree 2>&1`
-- git responde en inglés o en español según el idioma de la instalación, y cualquier otra respuesta se niega.
SELECT (:'dentro' ~ '^fatal: (not a git repository|no es un repositorio git)') AS fuera \gset
\if :fuera
\else
    DO $$ BEGIN RAISE EXCEPTION 'La carpeta de las descripciones debe estar fuera de todo repositorio de git, o no se pudo comprobar. No se leyó el archivo.'; END $$;
\endif

\cd :carpeta

BEGIN;

-- Marca de entorno. La marca preview de develop basta. La marca production de la rama principal exige -v principal=1, y
-- cualquier otra marca, o ninguna, termina con error antes de leer el CSV sin escribir nada (J-82, D-76).
SELECT coalesce((SELECT shobj_description(d.oid, 'pg_database') FROM pg_database d
                 WHERE d.datname = current_database()), 'ninguna') AS marca \gset
SELECT (:'marca' = 'abet.entorno=production') AS es_principal,
       (:'marca' = 'abet.entorno=preview' OR (:'marca' = 'abet.entorno=production' AND :'principal' = '1')) AS marca_admitida \gset
\if :marca_admitida
\else
    DO $$ BEGIN RAISE EXCEPTION 'La base debe estar marcada con abet.entorno=preview (marcar_entorno.sql) o, con la marca abet.entorno=production de la rama principal, correr con -v principal=1. No se escribió nada.'; END $$;
\endif

CREATE TEMP TABLE _descripcion_csv (asignatura text NOT NULL, pi text NOT NULL, descripcion text,
                                    PRIMARY KEY (asignatura, pi)) ON COMMIT DROP;
\copy _descripcion_csv (asignatura, pi, descripcion) FROM 'descripciones_plan_2026_2.csv' WITH (FORMAT csv, HEADER match, ENCODING 'UTF8')

-- Los pares curso y PI de D-66 para 2026-2. D-66 la resolvió Stefanny el 2026-12-07: cada curso mide todos los PI de cada
-- SO que tributa en abet.asignatura_so de AMB-2026, así que el plan lleva los dos o tres PI de cada SO del curso.
CREATE TEMP TABLE _plan_declarado (asignatura text NOT NULL, pi text NOT NULL, PRIMARY KEY (asignatura, pi)) ON COMMIT DROP;
INSERT INTO _plan_declarado (asignatura, pi)
VALUES
    ('450001', '2.1'),
    ('450001', '2.2'),
    ('450001', '7.1'),
    ('450001', '7.2'),
    ('450002', '4.1'),
    ('450002', '4.2'),
    ('450002', '4.3'),
    ('450002', '5.1'),
    ('450002', '5.2'),
    ('450002', '5.3'),
    ('450003', '1.1'),
    ('450003', '1.2'),
    ('450003', '1.3'),
    ('450004', '6.1'),
    ('450004', '6.2'),
    ('450046', '1.1'),
    ('450046', '1.2'),
    ('450046', '1.3');

-- FR-014. Los cursos del permiso -v con_cargas, sin blancos a los lados. Las variables de psql no se ven dentro de un DO,
-- así que el permiso pasa a una tabla temporal.
CREATE TEMP TABLE _con_cargas_permitido ON COMMIT DROP AS
SELECT DISTINCT btrim(c) AS asignatura FROM unnest(string_to_array(:'con_cargas', ',')) c WHERE btrim(c) <> '';

-- Comprobaciones previas. Ninguna escribe, y la primera que falla detiene todo.
DO $$
DECLARE
    v_texto text;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM abet.catalogo_vigencia v
                   JOIN abet.periodo pe ON pe.periodo_id = v.periodo_id AND pe.codigo = '2026-2'
                   JOIN abet.carrera c ON c.carrera_id = v.carrera_id AND c.codigo = 'AMB'
                   JOIN abet.catalogo_version cv ON cv.catalogo_version_id = v.catalogo_version_id AND cv.codigo = 'AMB-2026') THEN
        RAISE EXCEPTION 'Ambiental no tiene AMB-2026 como versión vigente en 2026-2. No se escribió nada.';
    END IF;

    -- Cada PI debe ser de un SO que el curso tributa en AMB-2026.
    SELECT string_agg(d.asignatura || ' PI ' || d.pi, ', ' ORDER BY d.asignatura, d.pi) INTO v_texto
    FROM _plan_declarado d
    WHERE NOT EXISTS (SELECT 1 FROM abet.asignatura a
                      JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'
                      JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = d.pi
                      JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id
                                                 AND aso.asignatura_id = a.asignatura_id AND aso.so_id = p.so_id
                      WHERE a.codigo = d.asignatura);
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'Un PI no es de un SO del curso en abet.asignatura_so de AMB-2026 (curso y PI): %. No se escribió nada.',
            v_texto;
    END IF;

    SELECT string_agg(c.asignatura || ' PI ' || c.pi, ', ' ORDER BY c.asignatura, c.pi) INTO v_texto
    FROM _descripcion_csv c
    WHERE NOT EXISTS (SELECT 1 FROM _plan_declarado d WHERE d.asignatura = c.asignatura AND d.pi = c.pi);
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'El CSV trae un curso y un PI que el plan no declara (curso y PI): %. No se escribió nada.', v_texto;
    END IF;

    SELECT string_agg(c.asignatura || ' PI ' || c.pi, ', ' ORDER BY c.asignatura, c.pi) INTO v_texto
    FROM _descripcion_csv c WHERE length(btrim(c.descripcion, E' \t\r\n')) > 400;
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'La descripción pasa de 400 caracteres (curso y PI): %. No se escribió nada.', v_texto;
    END IF;

    SELECT string_agg(c.asignatura, ', ' ORDER BY c.asignatura) INTO v_texto FROM _con_cargas_permitido c
    WHERE NOT EXISTS (SELECT 1 FROM _plan_declarado d WHERE d.asignatura = c.asignatura);
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'El permiso con_cargas nombra un curso que el guion no declara: %. No se escribió nada.', v_texto;
    END IF;
END
$$;

-- Bloquea las filas del plan de 2026-2 de los cursos declarados antes de mirar sus cargas. FOR UPDATE choca con el FOR KEY
-- SHARE que toma la clave foránea de abet.carga_columna al registrar una carga, así que una carga que se publica durante la
-- corrida espera a que el guion termine, y una que ya estaba en curso hace esperar al guion, que después la ve (FR-005). El
-- UPDATE solo tomaría FOR NO KEY UPDATE, que no choca con esa clave foránea.
DO $$
BEGIN
    PERFORM 1 FROM abet.plan_medicion pm
    JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2'
    JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id
    WHERE a.codigo IN (SELECT asignatura FROM _plan_declarado)
    FOR UPDATE OF pm;
END
$$;

-- El plan resuelto contra el catálogo, con la fila que ya tiene la base y la descripción nueva sin blancos a los lados.
-- Una descripción vacía del CSV cuenta como ausente.
CREATE TEMP TABLE _plan ON COMMIT DROP AS
SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id, aso.instrumento_id,
       d.asignatura AS curso, d.pi AS pi_codigo,
       nullif(btrim(c.descripcion, E' \t\r\n'), '') AS descripcion_csv,
       pm.plan_medicion_id, pm.descripcion_instrumento AS descripcion_actual,
       EXISTS (SELECT 1 FROM abet.carga_columna cc WHERE cc.plan_medicion_id = pm.plan_medicion_id) AS con_cargas
FROM _plan_declarado d
JOIN abet.periodo pe ON pe.codigo = '2026-2'
JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'
JOIN abet.asignatura a ON a.codigo = d.asignatura
JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = d.pi
JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id
                           AND aso.asignatura_id = a.asignatura_id AND aso.so_id = p.so_id
LEFT JOIN _descripcion_csv c ON c.asignatura = d.asignatura AND c.pi = d.pi
LEFT JOIN abet.plan_medicion pm ON pm.periodo_id = pe.periodo_id AND pm.asignatura_id = a.asignatura_id AND pm.pi_id = p.pi_id;

-- Una fila con cargas no cambia, porque cambiaría el instrumento que la evidencia ya declaró, salvo con el permiso
-- explícito de su curso (FR-014).
DO $$
DECLARE
    v_texto text;
BEGIN
    SELECT string_agg(DISTINCT x.curso, ', ' ORDER BY x.curso) INTO v_texto
    FROM _plan x
    WHERE x.plan_medicion_id IS NOT NULL AND x.descripcion_csv IS NOT NULL
      AND x.descripcion_actual IS DISTINCT FROM x.descripcion_csv AND x.con_cargas
      AND x.curso NOT IN (SELECT asignatura FROM _con_cargas_permitido);
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'El plan de % ya tiene cargas y su descripción cambiaría. No se escribió nada.', v_texto;
    END IF;
END
$$;

-- Huella de la corrida en seco. Cuenta las filas nuevas, las de descripción cambiada, cuántas de ellas tienen cargas y
-- cambian con el permiso de su curso, y las iguales, y resume con md5 el curso, el PI, el estado y la descripción de cada
-- una, sin mostrar ninguna descripción.
SELECT format('nuevas:%s,cambiadas:%s,con_cargas:%s,iguales:%s,md5:%s',
              count(*) FILTER (WHERE estado = 'nueva'), count(*) FILTER (WHERE estado LIKE 'cambia%'),
              count(*) FILTER (WHERE estado = 'cambia_con_cargas'), count(*) FILTER (WHERE estado = 'igual'),
              left(md5(coalesce(string_agg(curso || '|' || pi_codigo || '|' || estado || '|' || coalesce(descripcion_csv, ''), E'\n'
                                           ORDER BY curso, pi_codigo), '')), 12)) AS huella
FROM (SELECT x.curso, x.pi_codigo, x.descripcion_csv,
             CASE WHEN x.plan_medicion_id IS NULL THEN 'nueva'
                  WHEN x.descripcion_csv IS NULL OR x.descripcion_actual IS NOT DISTINCT FROM x.descripcion_csv THEN 'igual'
                  WHEN x.con_cargas THEN 'cambia_con_cargas' ELSE 'cambia' END AS estado
      FROM _plan x) estados \gset
-- Las filas con cargas que cambian, que solo llegan aquí con el permiso de su curso.
SELECT coalesce(string_agg(x.curso || ' PI ' || x.pi_codigo, ', ' ORDER BY x.curso, x.pi_codigo), '') AS con_permiso
FROM _plan x
WHERE x.con_cargas AND x.descripcion_csv IS NOT NULL AND x.descripcion_actual IS DISTINCT FROM x.descripcion_csv \gset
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

WITH nuevas AS (
    INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id,
                                    instrumento_id, descripcion_instrumento)
    SELECT x.periodo_id, x.asignatura_id, x.carrera_id, x.catalogo_version_id, x.so_id, x.pi_id, x.instrumento_id,
           x.descripcion_csv
    FROM _plan x
    WHERE x.plan_medicion_id IS NULL
    RETURNING 1
)
SELECT count(*) AS plan_nuevas FROM nuevas \gset

WITH cambiadas AS (
    UPDATE abet.plan_medicion pm SET descripcion_instrumento = x.descripcion_csv
    FROM _plan x
    WHERE pm.plan_medicion_id = x.plan_medicion_id AND x.descripcion_csv IS NOT NULL
      AND pm.descripcion_instrumento IS DISTINCT FROM x.descripcion_csv
    RETURNING 1
)
SELECT count(*) AS plan_cambiadas FROM cambiadas \gset

-- Lo que queda sin descripción y lo que la base tiene de esos cursos sin que el guion lo declare, ya con lo escrito.
SELECT coalesce(string_agg(x.curso || ' PI ' || x.pi_codigo, ', ' ORDER BY x.curso, x.pi_codigo), '') AS sin_descripcion
FROM _plan x
JOIN abet.plan_medicion pm ON pm.periodo_id = x.periodo_id AND pm.asignatura_id = x.asignatura_id AND pm.pi_id = x.pi_id
WHERE pm.descripcion_instrumento IS NULL \gset

SELECT coalesce(string_agg(a.codigo || ' PI ' || p.codigo, ', ' ORDER BY a.codigo, p.codigo), '') AS no_declaradas
FROM abet.plan_medicion pm
JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2'
JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id
JOIN abet.pi p ON p.pi_id = pm.pi_id
WHERE a.codigo IN (SELECT asignatura FROM _plan_declarado)
  AND NOT EXISTS (SELECT 1 FROM _plan_declarado d WHERE d.asignatura = a.codigo AND d.pi = p.codigo) \gset

SELECT format('%s %s y %s %s.', :plan_nuevas, CASE WHEN :plan_nuevas = 1 THEN 'fila nueva' ELSE 'filas nuevas' END,
              :plan_cambiadas, CASE WHEN :plan_cambiadas = 1 THEN 'descripción cambiada' ELSE 'descripciones cambiadas' END)
       AS plan_resumen \gset
SELECT (:'sin_descripcion' <> '') AS hay_sin_descripcion, (:'no_declaradas' <> '') AS hay_no_declaradas,
       (:'con_permiso' <> '') AS hay_con_permiso \gset

\if :aplicar
    COMMIT;
    \echo 'Plan de Ambiental en 2026-2 guardado. Registró' :plan_resumen
\else
    ROLLBACK;
    \echo 'Plan de Ambiental en 2026-2 en seco. Registraría' :plan_resumen 'No se guardó nada, y -v aplicar=1 lo guarda.'
\endif
\if :hay_sin_descripcion
    \echo 'Sin descripción en el CSV, queda nula (curso y PI):' :sin_descripcion
\endif
\if :hay_no_declaradas
    \echo 'En la base y no declaradas por el guion, no se borran (curso y PI):' :no_declaradas
\endif
\if :hay_con_permiso
    \echo 'Filas con cargas que cambian con el permiso de su curso (curso y PI):' :con_permiso
\endif
