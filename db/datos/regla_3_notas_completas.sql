-- Regla 3 definida en NO_SE_ADMITE en los dos conjuntos de reglas de Neon (script de datos, no migración; spec 023,
-- US-297, FR-203 y FR-204, AD-369, BR-PERIODO-08). Pasa TRATO_SIN_EVIDENCIA de PENDIENTE a DEFINIDO con valor_texto
-- NO_SE_ADMITE en el R-2026-BORRADOR de AMB (V1_06) y en el de IND (V1_13). Desde entonces la carga rechaza la fila de una celda de PI
-- vacía con el motivo NIVEL_VACIO en el conjunto de la carga, y TRATO_SIN_EVIDENCIA sale de los parámetros pendientes. Los conjuntos
-- siguen en BORRADOR, así que el R-17 sigue PROVISIONAL. El guion no toca NIVEL_ESPERADO, META_LOGRO, CORTE_ROJO ni
-- CONVERSION_NIVEL_0_1, y las migraciones no lo hacen por sí solas porque dejan el conjunto de las pruebas en PENDIENTE.
--
-- Antes de escribir comprueba, en este orden, la marca de entorno (abajo), que abet.flyway_schema_history trae la versión 1.20
-- con éxito (V1_20 amplía ck_parametro_valor_trato; sin ella el UPDATE violaría la restricción), que cada R-2026-BORRADOR de AMB
-- e IND existe y está en BORRADOR, y que su TRATO_SIN_EVIDENCIA está PENDIENTE o ya en NO_SE_ADMITE (otro valor ya definido detiene
-- todo, para no pisar una decisión). Cualquier falla termina con error y sin escribir nada. Los avisos no muestran el valor
-- de ninguna regla.
--
-- Marca de entorno (spec 016, BR-PERIODO-08), como db/datos/plan_ambiental_2026_2.sql. Con la marca abet.entorno=preview de develop
-- corre como siempre. Con la marca abet.entorno=production de la rama principal corre solo con -v principal=1, y con esa marca y
-- -v aplicar=1 exige además -v esperado con la huella que informa la corrida en seco (la línea «esperado=»). La recalcula dentro
-- de la transacción y la deshace entera si difiere. La huella resume cuántos conjuntos cambian y cuántos ya están en NO_SE_ADMITE,
-- con un resumen md5 de la carrera y el estado de cada uno. Cualquier otra marca, o ninguna, termina con error sin escribir.
--
-- Corre en seco salvo con -v aplicar=1. En seco hace lo mismo en una transacción que se deshace al final. Repetirlo no cambia
-- nada, y la segunda corrida avisa «Conjuntos que cambian: 0.». Se corre con el usuario dueño de la base y la conexión directa, y
-- solo en una rama de Neon que ya tiene V1_19 (spec 022) y V1_20. En Neon lo corre Jefferson o la sesión desde el Windows con
-- en_windows.py, primero en seco, nunca desde la Mac.
--
--   psql "host=$NEON_HOST dbname=$NEON_DB user=$NEON_DB_USER sslmode=verify-full sslrootcert=system" \
--        -X -v ON_ERROR_STOP=1 -v aplicar=1 -f db/datos/regla_3_notas_completas.sql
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
-- cualquier otra marca, o ninguna, termina con error sin escribir nada (J-82, D-76).
SELECT coalesce((SELECT shobj_description(d.oid, 'pg_database') FROM pg_database d
                 WHERE d.datname = current_database()), 'ninguna') AS marca \gset
SELECT (:'marca' = 'abet.entorno=production') AS es_principal,
       (:'marca' = 'abet.entorno=preview') AS es_preview,
       (:'marca' = 'abet.entorno=production' AND :'principal' = '1') AS principal_permitida \gset
\if :es_preview
\elif :principal_permitida
\elif :es_principal
    DO $$ BEGIN RAISE EXCEPTION 'La rama principal pide -v principal=1. No se escribió nada.'; END $$;
\else
    DO $$ BEGIN RAISE EXCEPTION 'La base debe estar marcada con abet.entorno=preview (marcar_entorno.sql) o con abet.entorno=production y correr con -v principal=1. No se escribió nada.'; END $$;
\endif

-- Comprobaciones previas. Ninguna escribe, y la primera que falla detiene todo.
DO $$
DECLARE
    v_carrera text;
    v_estado  text;
    v_trato   text;
    v_valor   text;
    v_migracion integer;
BEGIN
    -- EXECUTE porque una base sin Flyway no tiene la tabla, y esa falta debe dar el mismo aviso y no un error de relación.
    IF to_regclass('abet.flyway_schema_history') IS NOT NULL THEN
        EXECUTE 'SELECT count(*) FROM abet.flyway_schema_history WHERE version = ''1.20'' AND success' INTO v_migracion;
    END IF;
    IF coalesce(v_migracion, 0) = 0 THEN
        RAISE EXCEPTION 'Falta la migración V1_20. No se escribió nada.';
    END IF;
    FOREACH v_carrera IN ARRAY ARRAY['AMB', 'IND'] LOOP
        SELECT cr.estado INTO v_estado
        FROM abet.conjunto_reglas cr JOIN abet.carrera c ON c.carrera_id = cr.carrera_id
        WHERE c.codigo = v_carrera AND cr.version = 'R-2026-BORRADOR';
        IF NOT FOUND THEN
            RAISE EXCEPTION 'El conjunto R-2026-BORRADOR de % no existe. No se escribió nada.', v_carrera;
        ELSIF v_estado <> 'BORRADOR' THEN
            RAISE EXCEPTION 'El conjunto R-2026-BORRADOR de % no está en BORRADOR. No se escribió nada.', v_carrera;
        END IF;
        SELECT pv.estado, pv.valor_texto INTO v_trato, v_valor
        FROM abet.parametro_valor pv
        JOIN abet.conjunto_reglas cr ON cr.conjunto_reglas_id = pv.conjunto_reglas_id AND cr.version = 'R-2026-BORRADOR'
        JOIN abet.carrera c ON c.carrera_id = cr.carrera_id AND c.codigo = v_carrera
        WHERE pv.clave = 'TRATO_SIN_EVIDENCIA';
        IF NOT FOUND THEN
            RAISE EXCEPTION 'El conjunto R-2026-BORRADOR de % no tiene TRATO_SIN_EVIDENCIA. No se escribió nada.', v_carrera;
        ELSIF v_trato = 'DEFINIDO' AND v_valor IS DISTINCT FROM 'NO_SE_ADMITE' THEN
            RAISE EXCEPTION 'TRATO_SIN_EVIDENCIA de R-2026-BORRADOR de % ya está definido con otro valor. No se escribió nada.', v_carrera;
        END IF;
    END LOOP;
END
$$;

-- Huella de la corrida en seco. Cuenta los conjuntos que cambian y los que ya están en NO_SE_ADMITE, y resume con md5 la
-- carrera y el estado de cada uno, sin mostrar ningún valor.
CREATE TEMP TABLE _trato ON COMMIT DROP AS
SELECT c.codigo AS carrera, pv.conjunto_reglas_id, pv.clave,
       CASE WHEN pv.estado = 'PENDIENTE' THEN 'cambia' ELSE 'igual' END AS estado
FROM abet.parametro_valor pv
JOIN abet.conjunto_reglas cr ON cr.conjunto_reglas_id = pv.conjunto_reglas_id AND cr.version = 'R-2026-BORRADOR'
JOIN abet.carrera c ON c.carrera_id = cr.carrera_id AND c.codigo IN ('AMB', 'IND')
WHERE pv.clave = 'TRATO_SIN_EVIDENCIA';

SELECT format('cambian:%s,iguales:%s,md5:%s',
              count(*) FILTER (WHERE estado = 'cambia'), count(*) FILTER (WHERE estado = 'igual'),
              left(md5(coalesce(string_agg(carrera || '|' || estado, E'\n' ORDER BY carrera), '')), 12)) AS huella
FROM _trato \gset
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

-- Solo TRATO_SIN_EVIDENCIA y solo si sigue PENDIENTE, así que repetirlo no cambia nada.
WITH cambiadas AS (
    UPDATE abet.parametro_valor pv SET estado = 'DEFINIDO', valor_texto = 'NO_SE_ADMITE'
    FROM _trato t
    WHERE pv.conjunto_reglas_id = t.conjunto_reglas_id AND pv.clave = t.clave AND pv.estado = 'PENDIENTE'
    RETURNING 1
)
SELECT count(*) AS conjuntos_cambian FROM cambiadas \gset

SELECT format('Conjuntos que cambian: %s.', :conjuntos_cambian) AS resumen \gset
\if :aplicar
    COMMIT;
    \echo 'Regla 3 guardada.' :resumen
\else
    ROLLBACK;
    \echo 'Regla 3 en seco.' :resumen
    \echo 'En seco: no se escribió nada. -v aplicar=1 lo guarda.'
\endif
