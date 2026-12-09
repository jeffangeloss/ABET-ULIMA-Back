-- Guarda el hash Argon2id de la contraseña de un usuario autorizado (spec 013, US-116, FR-009 y T030). Lo corre
-- db/herramientas/asignar_claves.py con psql, una vez por correo, y el hash llega por la variable de entorno
-- ABET_HASH_CLAVE, que psql lee con \getenv, así que ni el hash ni la clave pasan por los argumentos.
--
--   ABET_HASH_CLAVE='$argon2id$...' psql -X -q -At -v ON_ERROR_STOP=1 -v correo=docente410@example.invalid \
--        -f db/herramientas/asignar_claves.sql
--
-- Tres reglas, todas dentro de una sola transacción, así que un rechazo no escribe nada.
--   1. Un correo que no termina en @example.invalid se rechaza con cualquier marca de entorno, o sin marca, y la
--      transacción se detiene con CLAVES_DOMINIO (spec 018, US-171, FR-076). Las personas reales escriben su contraseña
--      con el enlace que genera db/herramientas/generar_enlaces.py, y esta herramienta queda para las cuentas de prueba.
--   2. El correo debe existir en acceso.usuario_autorizado y estar activo, y esta herramienta nunca crea ni reactiva una
--      cuenta. Si no, la transacción se detiene con CLAVES_SIN_CUENTA.
--   3. Solo se guarda el hash, en acceso.credencial, con el reemplazo del anterior si existe, como en
--      scripts/asignar_clave.py. La restricción ck_credencial_hash de V1_09 rechaza todo lo que no sea un hash Argon2id.
-- Los mensajes de error no repiten el correo ni el hash. Sin -v correo o sin la variable de entorno, se detiene antes de
-- escribir con CLAVES_DATOS.

\set ON_ERROR_STOP 1
\if :{?correo}
\else
    \echo 'CLAVES_DATOS: falta el correo, por ejemplo -v correo=docente410@example.invalid.'
    SELECT CAST('falta el correo' AS integer);
\endif
\getenv hash ABET_HASH_CLAVE
\if :{?hash}
\else
    \echo 'CLAVES_DATOS: falta la variable de entorno ABET_HASH_CLAVE.'
    SELECT CAST('falta el hash' AS integer);
\endif

BEGIN;
SELECT set_config('abet.correo_pedido', lower(btrim(:'correo')), true),
       set_config('abet.hash_pedido', :'hash', true) \gset
DO $$
DECLARE
    pedido text := current_setting('abet.correo_pedido');
BEGIN
    IF pedido !~ '@example\.invalid$' THEN
        RAISE EXCEPTION 'CLAVES_DOMINIO: solo se admiten correos de example.invalid y no se escribió nada.';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM acceso.usuario_autorizado WHERE correo = pedido AND activo) THEN
        RAISE EXCEPTION 'CLAVES_SIN_CUENTA: el correo no existe o está inactivo y no se escribió nada.';
    END IF;
    INSERT INTO acceso.credencial (usuario_id, hash_clave)
    SELECT usuario_id, current_setting('abet.hash_pedido') FROM acceso.usuario_autorizado WHERE correo = pedido
    ON CONFLICT (usuario_id) DO UPDATE SET hash_clave = EXCLUDED.hash_clave, actualizado_en = now();
END
$$;
COMMIT;
