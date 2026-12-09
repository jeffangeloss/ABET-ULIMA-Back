-- Genera los enlaces de activación de una lista de cuentas (spec 018, US-167, US-169 y US-170, FR-072, FR-074 y FR-075).
-- Lo corre db/herramientas/generar_enlaces.py con psql, una sola vez por corrida, con la lista completa. El token nace en
-- la Mac de Jefferson y a la base llegan solo los correos y el SHA-256 de cada token, en hexadecimal. Los correos entran por
-- -v correos=a,b,c y los hashes, en el mismo orden, por la variable de entorno ABET_ENLACES_HASHES, que psql lee con
-- \getenv, así que ni los hashes ni ningún token pasan por los argumentos ni por un archivo.
--
--   ABET_ENLACES_HASHES='h1,h2' psql -X -q -At -v ON_ERROR_STOP=1 -v correos=docente410@example.invalid,docente411@example.invalid \
--        -v entorno=preview -v aplicar=1 -v incluir=0 -v dias=7 -f db/herramientas/generar_enlaces.sql
--
--   entorno   preview (develop), production (rama principal) o local. Con preview o production la marca de la base,
--             «abet.entorno=preview» o «abet.entorno=production» (db/plataforma/neon/marcar_entorno.sql), debe ser esa. Con
--             local no se comprueba marca, porque lo usan las pruebas y el humo contra la copia desechable.
--   aplicar   0 (corrida en seco, por omisión de la herramienta) o 1.
--   incluir   1 admite cuentas que ya tienen contraseña (--incluir-con-clave).
--   dias      vigencia del enlace, de 1 a 14.
--
-- Todo ocurre dentro de una sola transacción, así que un rechazo o un error a medias no deja nada escrito, y cada rechazo
-- lleva su marca al comienzo del mensaje y nombra el correo por su posición en la lista, nunca por su valor.
-- ENLACES_CON_CLAVE se comprueba después de anular los pendientes y no antes. El UPDATE bloquea la fila pendiente de cada
-- cuenta, que es la misma que acceso.activar_cuenta bloquea con FOR UPDATE, así que una activación que terminó mientras
-- la corrida esperaba ese bloqueo ya dejó su credencial a la vista de la comprobación, y una que empieza después encuentra
-- su enlace anulado. Antes, una activación que terminaba entre la comprobación y la anulación dejaba un enlace nuevo en una
-- cuenta con contraseña sin -v incluir=1 (hallazgo de la revisión de Copilot del 2026-12-09, reenvio.feature).
--   ENLACES_ENTORNO    la marca de la base no corresponde a la rama.
--   ENLACES_SIN_CUENTA el correo no existe o su cuenta está dada de baja. Esta herramienta nunca crea ni reactiva cuentas.
--   ENLACES_CON_CLAVE  la cuenta ya tiene contraseña y falta -v incluir=1.
--   ENLACES_DATOS      falta una variable o los hashes no son tantos como los correos.
-- Sin aplicar (corrida en seco) imprime una línea «ESTADO {json}» por correo y no escribe nada. Con aplicar anula el enlace
-- pendiente de cada cuenta (anulado_en = now()), inserta el enlace nuevo y imprime una línea «ENLACE {json}» por correo con
-- su vencimiento en hora de Lima, que devuelve el propio INSERT (RETURNING expira_en), y el nombre para el saludo.

\set ON_ERROR_STOP 1
\if :{?correos}
\else
    \echo 'ENLACES_DATOS: falta la lista de correos, por ejemplo -v correos=docente410@example.invalid.'
    SELECT CAST('falta la lista' AS integer);
\endif
\if :{?entorno}
\else
    \echo 'ENLACES_DATOS: falta -v entorno=preview, production o local.'
    SELECT CAST('falta el entorno' AS integer);
\endif
\if :{?aplicar}
\else
    \set aplicar 0
\endif
\if :{?incluir}
\else
    \set incluir 0
\endif
\if :{?dias}
\else
    \set dias 7
\endif
\getenv hashes ABET_ENLACES_HASHES
\if :{?hashes}
\else
    \set hashes ''
\endif

BEGIN;
SELECT set_config('abet.enlaces_correos', lower(:'correos'), true),
       set_config('abet.enlaces_hashes', :'hashes', true),
       set_config('abet.enlaces_entorno', :'entorno', true),
       set_config('abet.enlaces_aplicar', :'aplicar', true),
       set_config('abet.enlaces_incluir', :'incluir', true) \gset
DO $$
DECLARE
    correos   text[] := string_to_array(current_setting('abet.enlaces_correos'), ',');
    hashes    text[] := string_to_array(current_setting('abet.enlaces_hashes'), ',');
    esperado  text := current_setting('abet.enlaces_entorno');
    marca     text := (SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = current_database());
    sin_cuenta text;
BEGIN
    IF esperado NOT IN ('preview', 'production', 'local') THEN
        RAISE EXCEPTION 'ENLACES_DATOS: el entorno debe ser preview, production o local y no se escribió nada.';
    END IF;
    IF esperado <> 'local' AND marca IS DISTINCT FROM 'abet.entorno=' || esperado THEN
        RAISE EXCEPTION 'ENLACES_ENTORNO: la marca de la base no corresponde a la rama pedida y no se escribió nada.';
    END IF;
    IF current_setting('abet.enlaces_aplicar') <> '1' THEN
        RETURN;
    END IF;
    IF cardinality(hashes) IS DISTINCT FROM cardinality(correos) THEN
        RAISE EXCEPTION 'ENLACES_DATOS: los hashes no son tantos como los correos y no se escribió nada.';
    END IF;
    SELECT string_agg(p.ord::text, ', ' ORDER BY p.ord) INTO sin_cuenta
    FROM unnest(correos) WITH ORDINALITY AS p (correo, ord)
    LEFT JOIN acceso.usuario_autorizado u ON u.correo = p.correo
    WHERE u.usuario_id IS NULL OR NOT u.activo;
    IF sin_cuenta IS NOT NULL THEN
        RAISE EXCEPTION 'ENLACES_SIN_CUENTA: el correo número % de la lista no existe o su cuenta está dada de baja, y no se escribió nada.', sin_cuenta;
    END IF;
END
$$;

\if :aplicar
    UPDATE acceso.enlace_activacion e
       SET anulado_en = now()
      FROM acceso.usuario_autorizado u
     WHERE e.usuario_id = u.usuario_id
       AND u.correo = ANY (string_to_array(current_setting('abet.enlaces_correos'), ','))
       AND e.usado_en IS NULL AND e.anulado_en IS NULL;

    DO $$
    DECLARE
        correos   text[] := string_to_array(current_setting('abet.enlaces_correos'), ',');
        con_clave text;
    BEGIN
        IF current_setting('abet.enlaces_incluir') <> '1' THEN
            SELECT string_agg(p.ord::text, ', ' ORDER BY p.ord) INTO con_clave
            FROM unnest(correos) WITH ORDINALITY AS p (correo, ord)
            JOIN acceso.usuario_autorizado u ON u.correo = p.correo
            JOIN acceso.credencial c ON c.usuario_id = u.usuario_id;
            IF con_clave IS NOT NULL THEN
                RAISE EXCEPTION 'ENLACES_CON_CLAVE: el correo número % de la lista ya tiene contraseña, use --incluir-con-clave para reemplazarla con un enlace, y no se escribió nada.', con_clave;
            END IF;
        END IF;
    END
    $$;

    WITH nuevos AS (
        INSERT INTO acceso.enlace_activacion (usuario_id, hash_token, expira_en)
        SELECT u.usuario_id, h.hash, now() + make_interval(days => :'dias'::integer)
        FROM unnest(string_to_array(current_setting('abet.enlaces_correos'), ',')) WITH ORDINALITY AS p (correo, ord)
        JOIN unnest(string_to_array(current_setting('abet.enlaces_hashes'), ',')) WITH ORDINALITY AS h (hash, ord)
          ON h.ord = p.ord
        JOIN acceso.usuario_autorizado u ON u.correo = p.correo
        RETURNING usuario_id, expira_en
    )
    SELECT 'ENLACE ' || json_build_object(
               'pos', p.ord,
               'expira', to_char(n.expira_en AT TIME ZONE 'America/Lima', 'YYYY-MM-DD HH24:MI'),
               'nombre', u.nombre)::text
    FROM nuevos n
    JOIN acceso.usuario_autorizado u ON u.usuario_id = n.usuario_id
    JOIN unnest(string_to_array(current_setting('abet.enlaces_correos'), ',')) WITH ORDINALITY AS p (correo, ord)
      ON p.correo = u.correo
    ORDER BY p.ord;
\else
    SELECT 'ESTADO ' || json_build_object(
               'pos', p.ord,
               'estado', CASE WHEN u.usuario_id IS NULL THEN 'SIN_CUENTA'
                              WHEN NOT u.activo THEN 'DADA_DE_BAJA'
                              WHEN pendiente.expira_en IS NOT NULL THEN 'ENLACE_PENDIENTE'
                              WHEN usado.hay THEN 'ENLACE_USADO'
                              WHEN c.usuario_id IS NOT NULL THEN 'CON_CONTRASENA'
                              ELSE 'SIN_CONTRASENA' END,
               'hasta', CASE WHEN u.activo AND pendiente.expira_en IS NOT NULL
                             THEN to_char(pendiente.expira_en AT TIME ZONE 'America/Lima', 'YYYY-MM-DD HH24:MI') END)::text
    FROM unnest(string_to_array(current_setting('abet.enlaces_correos'), ',')) WITH ORDINALITY AS p (correo, ord)
    LEFT JOIN acceso.usuario_autorizado u ON u.correo = p.correo
    LEFT JOIN acceso.credencial c ON c.usuario_id = u.usuario_id
    LEFT JOIN LATERAL (SELECT e.expira_en FROM acceso.enlace_activacion e
                       WHERE e.usuario_id = u.usuario_id AND e.usado_en IS NULL AND e.anulado_en IS NULL) pendiente ON true
    LEFT JOIN LATERAL (SELECT true AS hay FROM acceso.enlace_activacion e
                       WHERE e.usuario_id = u.usuario_id AND e.usado_en IS NOT NULL LIMIT 1) usado ON true
    ORDER BY p.ord;
\endif
COMMIT;
