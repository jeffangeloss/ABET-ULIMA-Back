-- Aprobación de las reglas de Ambiental por la Dirección de la carrera (script de datos, no migración; spec 023, US-310,
-- FR-220 a FR-223, J-190 y AD-380 a AD-383). Pasa el R-2026-BORRADOR de AMB, la misma fila que crea V1_06, de BORRADOR a
-- APROBADO con aprobado_por «Dirección de la carrera» y aprobado_en 2026-12-14, y antes define CORTE_ROJO en 0,601. La ruta de
-- resultados muestra el corte como 60,1 % y semaforo() da ÁMBAR con logro >= corte sobre el logro redondeado a un decimal, así
-- que 60,0 % queda en ROJO y desde 60,1 % en ÁMBAR, como pidió la carrera («60% para abajo en rojo»), sin cambiar código
-- (AD-380). La versión conserva su nombre, porque la API busca CONJUNTO_REGLAS por nombre en cada carrera con plan e Industrial
-- sigue en R-2026-BORRADOR (AD-381). Las cargas que ya apuntan a este conjunto dejan de ser provisionales sin volver a subirse
-- (AD-382). CONVERSION_NIVEL_0_1 sigue PENDIENTE, porque el programa no la lee y la carrera no la decidió (AD-383).
--
-- Antes de escribir comprueba, en este orden, la marca de entorno (abajo),
-- que abet.flyway_schema_history trae la versión 1.20 con éxito, que el R-2026-BORRADOR de AMB existe y está en BORRADOR, que
-- NIVEL_ESPERADO, META_LOGRO y TRATO_SIN_EVIDENCIA están DEFINIDOS con los valores que confirmó la carrera (3, 0,80 y
-- NO_SE_ADMITE) y que CORTE_ROJO está PENDIENTE o ya en 0,601, con el conjunto y sus parámetros bloqueados con FOR UPDATE
-- desde que los lee. Cualquier falla termina con error y sin escribir nada. Los
-- avisos no muestran el valor de ninguna regla. El conjunto de Industrial no se toca.
--
-- Marca de entorno (spec 016, BR-PERIODO-08), como db/datos/regla_3_notas_completas.sql. Con la marca abet.entorno=preview de
-- develop corre como siempre. Con la marca abet.entorno=production de la rama principal corre solo con -v principal=1, y con esa
-- marca y -v aplicar=1 exige además -v esperado con la huella que informa la corrida en seco (la línea «esperado=»). La
-- recalcula dentro de la transacción y la deshace entera si difiere. La huella dice si el conjunto cambia y cuántas cargas
-- PUBLICADAS apuntan a él, con un resumen md5 del conjunto, su estado, el estado de CORTE_ROJO y esas cargas. Cualquier otra
-- marca, o ninguna, termina con error sin escribir.
--
-- Corre en seco salvo con -v aplicar=1. En seco hace lo mismo en una transacción que se deshace al final. Una segunda corrida
-- se detiene con el aviso de que el conjunto ya no está en BORRADOR, porque el programa no edita un conjunto APROBADO (V1_05).
-- Se corre con el usuario dueño de la base y la conexión directa. En Neon lo corre Jefferson o la sesión desde el Windows con
-- en_windows.py, primero en seco, nunca desde la Mac.
--
--   psql "host=$NEON_HOST dbname=$NEON_DB user=$NEON_DB_USER sslmode=verify-full sslrootcert=system" \
--        -X -v ON_ERROR_STOP=1 -v aplicar=1 -f db/datos/aprobar_reglas_ambiental.sql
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

-- Comprobaciones previas. Ninguna escribe, y la primera que falla detiene todo. El conjunto de AMB y sus parámetros se
-- leen con FOR UPDATE en el mismo bloque que los valida, así que lo validado son las filas bloqueadas, y nada cambia entre
-- las comprobaciones y la escritura (revisión de Codex del 2026-12-14).
DO $$
DECLARE
    v_conjunto  smallint;
    v_estado    text;
    v_migracion integer;
    v_nivel     boolean;
    v_meta      boolean;
    v_trato     boolean;
    v_corte     boolean;
BEGIN
    -- EXECUTE porque una base sin Flyway no tiene la tabla, y esa falta debe dar el mismo aviso y no un error de relación.
    IF to_regclass('abet.flyway_schema_history') IS NOT NULL THEN
        EXECUTE 'SELECT count(*) FROM abet.flyway_schema_history WHERE version = ''1.20'' AND success' INTO v_migracion;
    END IF;
    IF coalesce(v_migracion, 0) = 0 THEN
        RAISE EXCEPTION 'Falta la migración V1_20. No se escribió nada.';
    END IF;
    SELECT cr.conjunto_reglas_id, cr.estado INTO v_conjunto, v_estado
    FROM abet.conjunto_reglas cr JOIN abet.carrera c ON c.carrera_id = cr.carrera_id
    WHERE c.codigo = 'AMB' AND cr.version = 'R-2026-BORRADOR'
    FOR UPDATE OF cr;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'El conjunto R-2026-BORRADOR de AMB no existe. No se escribió nada.';
    ELSIF v_estado <> 'BORRADOR' THEN
        RAISE EXCEPTION 'El conjunto R-2026-BORRADOR de AMB ya no está en BORRADOR. No se escribió nada.';
    END IF;
    PERFORM 1 FROM abet.parametro_valor WHERE conjunto_reglas_id = v_conjunto FOR UPDATE;
    SELECT coalesce(bool_or(clave = 'NIVEL_ESPERADO' AND estado = 'DEFINIDO' AND valor_numero = 3), false),
           coalesce(bool_or(clave = 'META_LOGRO' AND estado = 'DEFINIDO' AND valor_numero = 0.80), false),
           coalesce(bool_or(clave = 'TRATO_SIN_EVIDENCIA' AND estado = 'DEFINIDO' AND valor_texto = 'NO_SE_ADMITE'), false),
           coalesce(bool_or(clave = 'CORTE_ROJO' AND (estado = 'PENDIENTE' OR valor_numero = 0.601)), false)
      INTO v_nivel, v_meta, v_trato, v_corte
    FROM abet.parametro_valor WHERE conjunto_reglas_id = v_conjunto;
    IF NOT v_nivel THEN
        RAISE EXCEPTION 'NIVEL_ESPERADO del R-2026-BORRADOR de AMB no es el que confirmó la carrera. No se escribió nada.';
    ELSIF NOT v_meta THEN
        RAISE EXCEPTION 'META_LOGRO del R-2026-BORRADOR de AMB no es el que confirmó la carrera. No se escribió nada.';
    ELSIF NOT v_trato THEN
        RAISE EXCEPTION 'TRATO_SIN_EVIDENCIA del R-2026-BORRADOR de AMB no es el que confirmó la carrera. No se escribió nada.';
    ELSIF NOT v_corte THEN
        RAISE EXCEPTION 'CORTE_ROJO del R-2026-BORRADOR de AMB ya está definido con otro valor o no existe. No se escribió nada.';
    END IF;
END
$$;

-- Huella de la corrida en seco. Dice si el conjunto cambia y cuántas cargas PUBLICADAS apuntan a él, y resume con md5 el
-- conjunto, su estado, el estado de CORTE_ROJO y esas cargas, sin mostrar ningún valor de regla.
CREATE TEMP TABLE _conjunto ON COMMIT DROP AS
SELECT cr.conjunto_reglas_id, cr.estado,
       (SELECT pv.estado FROM abet.parametro_valor pv
        WHERE pv.conjunto_reglas_id = cr.conjunto_reglas_id AND pv.clave = 'CORTE_ROJO') AS corte,
       (SELECT coalesce(string_agg(k.carga_id::text, ',' ORDER BY k.carga_id), '') FROM abet.carga k
        WHERE k.conjunto_reglas_id = cr.conjunto_reglas_id AND k.estado = 'PUBLICADA') AS cargas,
       (SELECT count(*) FROM abet.carga k
        WHERE k.conjunto_reglas_id = cr.conjunto_reglas_id AND k.estado = 'PUBLICADA') AS n_cargas
FROM abet.conjunto_reglas cr JOIN abet.carrera c ON c.carrera_id = cr.carrera_id
WHERE c.codigo = 'AMB' AND cr.version = 'R-2026-BORRADOR';

SELECT format('cambia:%s,cargas_publicadas:%s,md5:%s',
              count(*) FILTER (WHERE estado = 'BORRADOR'), coalesce(sum(n_cargas), 0),
              left(md5(coalesce(string_agg(conjunto_reglas_id || '|' || estado || '|' || corte || '|' || cargas, E'\n'), '')), 12))
       AS huella
FROM _conjunto \gset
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

-- Primero CORTE_ROJO, mientras el conjunto sigue en BORRADOR, y después la aprobación de la misma fila.
UPDATE abet.parametro_valor pv SET estado = 'DEFINIDO', valor_numero = 0.601
FROM _conjunto t
WHERE pv.conjunto_reglas_id = t.conjunto_reglas_id AND pv.clave = 'CORTE_ROJO' AND pv.estado = 'PENDIENTE';

WITH aprobados AS (
    UPDATE abet.conjunto_reglas cr
    SET estado = 'APROBADO', aprobado_por = 'Dirección de la carrera', aprobado_en = DATE '2026-12-14'
    FROM _conjunto t
    WHERE cr.conjunto_reglas_id = t.conjunto_reglas_id AND cr.estado = 'BORRADOR'
    RETURNING 1
)
SELECT count(*) AS conjuntos_cambian FROM aprobados \gset

-- Cargas PUBLICADAS del conjunto que la vista del R-17 ya da como oficiales, dentro de la misma transacción.
SELECT count(DISTINCT v.carga_id) AS cargas_oficiales
FROM abet.v_r17_por_pi v JOIN abet.carga k ON k.carga_id = v.carga_id
JOIN _conjunto t ON t.conjunto_reglas_id = k.conjunto_reglas_id
WHERE NOT v.provisional \gset

SELECT format('Conjuntos que cambian: %s. Cargas publicadas que dejan de ser provisionales: %s.',
              :conjuntos_cambian, :cargas_oficiales) AS resumen \gset
\if :aplicar
    COMMIT;
    \echo 'Reglas de Ambiental aprobadas.' :resumen
\else
    ROLLBACK;
    \echo 'Reglas de Ambiental en seco.' :resumen
    \echo 'En seco: no se escribió nada. -v aplicar=1 lo guarda.'
\endif
