-- Plantilla de trabajos de Cálculo III (450046) en 2026-2 (script de datos, no migración; spec 027, AD-475, D-124 y
-- BR-TRABAJOS-03). Crea la versión 1 de la plantilla del par (450046, 2026-2) con una sola pieza, «Paper», en Word o PDF,
-- obligatoria y por alumno, porque Claudia León, que coordina Ambiental, escribió el 2026-12-18 a las 09:49 «En Cálculo III
-- de Ambiental la evidencia es un paper, y es individual». Va atada al periodo, así que otro periodo de 450046 sigue con la
-- plantilla general hasta que su coordinación responda. No trae nombres, correos ni códigos de estudiante.
--
-- Se corre con el usuario dueño de la base y la conexión directa, después de V1_23, porque abet_app solo lee las plantillas
-- (db/plataforma/neon/crear_rol_app.sql). En Neon lo corre Jefferson desde el Windows (ssh windows-worker), en la rama
-- develop (T933) y en la principal con la publicación (T941), nunca desde la Mac. Se puede repetir, porque cada INSERT
-- escribe solo lo que falta, y el bloque final detiene el script, y deshace todo, si la plantilla vigente de 450046 en
-- 2026-2 no es la versión 1 de ese par con la sola pieza «Paper». Las dos tablas de plantillas quedan bloqueadas hasta el COMMIT,
-- así que otra sesión que escribe plantillas espera, y lo que el bloque comprueba sigue valiendo al confirmar. Una sección de
-- 450046 en 2026-2 con una revisión guardada con la plantilla general pasa a «Revisar de nuevo» (AD-458), y el script informa
-- cuántas hay.
--
--   psql "host=$NEON_HOST dbname=$NEON_DB user=$NEON_DB_USER sslmode=verify-full sslrootcert=system" \
--        -X -v ON_ERROR_STOP=1 -f db/datos/plantilla_trabajos_450046_2026_2.sql

\set ON_ERROR_STOP 1

BEGIN;

-- SHARE ROW EXCLUSIVE choca con los INSERT, UPDATE y DELETE de otras sesiones y consigo mismo, y deja leer a abet_app.
LOCK TABLE abet.plantilla_trabajos, abet.pieza_plantilla IN SHARE ROW EXCLUSIVE MODE;

INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)
SELECT a.asignatura_id, pe.periodo_id, 1
FROM abet.asignatura a
JOIN abet.periodo pe ON pe.codigo = '2026-2'
WHERE a.codigo = '450046'
  AND NOT EXISTS (SELECT 1 FROM abet.plantilla_trabajos p
                  WHERE p.asignatura_id = a.asignatura_id AND p.periodo_id = pe.periodo_id AND p.version = 1);

-- La pieza entra solo en una plantilla sin piezas, así que una versión 1 que ya traía otras no se mezcla con «Paper».
INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)
SELECT p.plantilla_id, 1, 'Paper', 'Paper', ARRAY['pdf', 'doc', 'docx'], true, 'ALUMNO'
FROM abet.plantilla_trabajos p
JOIN abet.asignatura a ON a.asignatura_id = p.asignatura_id AND a.codigo = '450046'
JOIN abet.periodo pe   ON pe.periodo_id = p.periodo_id AND pe.codigo = '2026-2'
WHERE p.version = 1
  AND NOT EXISTS (SELECT 1 FROM abet.pieza_plantilla x WHERE x.plantilla_id = p.plantilla_id);

-- La vigente sale con el mismo orden de abet_carga/trabajos.py (_ORDEN_DE_LA_PLANTILLA), del par más específico al más
-- general y, dentro de cada par, la versión más alta. Los tipos se comparan con tipos::text, que conserva las dimensiones,
-- porque ck_pieza_plantilla_tipos acepta ARRAY[['pdf', 'doc', 'docx']] y array_to_string lo dejaría pasar.
DO $$
DECLARE
    v_asignatura  integer;
    v_periodo     smallint;
    v_plantilla   integer;
    v_del_par     boolean;
    v_version     smallint;
    v_piezas      text;
BEGIN
    SELECT asignatura_id INTO v_asignatura FROM abet.asignatura WHERE codigo = '450046';
    SELECT periodo_id INTO v_periodo FROM abet.periodo WHERE codigo = '2026-2';
    IF v_asignatura IS NULL OR v_periodo IS NULL THEN
        RAISE EXCEPTION 'Falta la asignatura 450046 o el periodo 2026-2 en la base.';
    END IF;

    SELECT p.plantilla_id, p.asignatura_id IS NOT NULL AND p.periodo_id IS NOT NULL, p.version
    INTO v_plantilla, v_del_par, v_version
    FROM abet.plantilla_trabajos p
    WHERE (p.asignatura_id IS NULL AND p.periodo_id IS NULL)
       OR (p.asignatura_id = v_asignatura AND (p.periodo_id IS NULL OR p.periodo_id = v_periodo))
    ORDER BY (p.asignatura_id IS NULL), (p.periodo_id IS NULL), p.version DESC
    LIMIT 1;

    SELECT string_agg(format('%s|%s|%s|%s|%s|%s|%s', orden, pieza, rotulo, tipos::text, obligatoria::text,
                             modo, coalesce(tope_bytes::text, '')), ' ; ' ORDER BY orden)
    INTO v_piezas
    FROM abet.pieza_plantilla
    WHERE plantilla_id = v_plantilla;

    IF NOT coalesce(v_del_par, false) OR v_version <> 1
       OR v_piezas IS DISTINCT FROM '1|Paper|Paper|{pdf,doc,docx}|true|ALUMNO|' THEN
        RAISE EXCEPTION 'La plantilla vigente de 450046 en 2026-2 no es la versión 1 del par con la sola pieza «Paper» '
                        '(del par %, versión %, piezas %).', coalesce(v_del_par, false)::text, v_version, coalesce(v_piezas, 'ninguna');
    END IF;
END $$;

-- Secciones de 450046 en 2026-2 cuya última revisión se guardó con otra plantilla y pasan a «Revisar de nuevo» (AD-458).
SELECT count(*) AS revisiones_a_revisar_de_nuevo
FROM abet.revision_trabajos r
JOIN abet.carga c        ON c.carga_id = r.carga_id
JOIN abet.seccion s      ON s.seccion_id = c.seccion_id
JOIN abet.asignatura a   ON a.asignatura_id = s.asignatura_id AND a.codigo = '450046'
JOIN abet.periodo pe     ON pe.periodo_id = s.periodo_id AND pe.codigo = '2026-2'
JOIN abet.plantilla_trabajos p ON p.plantilla_id = r.plantilla_id
WHERE r.revision_id = (SELECT max(r2.revision_id) FROM abet.revision_trabajos r2 WHERE r2.carga_id = r.carga_id)
  AND NOT (p.asignatura_id IS NOT DISTINCT FROM a.asignatura_id AND p.periodo_id IS NOT DISTINCT FROM pe.periodo_id);

COMMIT;
