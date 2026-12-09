-- V1_18  Enlace de activación de la cuenta, con solo el hash del token, y las funciones que lo consultan y lo gastan (solo DDL,
-- spec 018, US-157 a US-160, FR-001 a FR-012, D-83, D-86, J-121, J-122 y J-123, AD-204 a AD-209, AD-220 a AD-223 y AD-234,
-- BR-ACCESO-21 a BR-ACCESO-25).
--
-- Cada persona recibe un enlace personal, que Jefferson genera con db/herramientas/generar_enlaces.py desde el Windows. El token
-- nace en la Mac y a la base solo llega su SHA-256 en hexadecimal, así que nadie con acceso de lectura a la tabla (ni el respaldo,
-- que la deja sin datos) puede activar una cuenta. La aplicación nunca lee ni escribe esta tabla: solo ejecuta las dos funciones.
--
-- acceso.enlace_activacion guarda a lo sumo un enlace pendiente por cuenta (uq_enlace_activacion_pendiente), con una vigencia de 7
-- días por omisión y un tope de 14. hash_token es text con la restricción ck_enlace_activacion_token y no char(64), porque un
-- char(64) rechazaría un valor de 65 caracteres con el SQLSTATE 22001 de «valor demasiado largo» y no con el 23514 de la
-- restricción, y el escenario «Un hash que no tiene 64 minúsculas hexadecimales no entra» pide la restricción.
--
-- acceso.consultar_enlace(p_token text) devuelve el correo de la cuenta si el token sirve (de 1 a 128 caracteres, hash conocido,
-- sin usar ni anular, sin vencer y de una cuenta activa), y NULL en cualquier otro caso. No escribe, así que abrir el enlace no lo
-- gasta. acceso.activar_cuenta(p_token text, p_hash_clave text) bloquea la fila del enlace con FOR UPDATE, toma una sola hora
-- v_ahora := clock_timestamp() después del bloqueo, devuelve NULL si el enlace venció mientras esperaba, escribe o reemplaza
-- acceso.credencial, gasta el enlace y vence las sesiones abiertas de la cuenta con esa misma hora, todo en una sola sentencia.
-- Dos usos simultáneos de un token no pasan los dos: el segundo espera el bloqueo y, al confirmarse el primero, ya no encuentra una
-- fila pendiente y recibe NULL. Un hash que no es Argon2id choca con ck_credencial_hash y la sentencia entera se deshace.
--
-- Las dos funciones son SECURITY DEFINER del dueño de acceso.credencial (el usuario de Flyway, nunca abet_app) y fijan
-- search_path = pg_catalog, pg_temp, así que ni una tabla temporal ni un esquema del llamador desvían sus nombres. Reciben el
-- token y no el hash (J-122): la aplicación no calcula el hash del token, que hace la base. PostgreSQL da EXECUTE a PUBLIC sobre
-- toda función nueva, así que esta migración lo revoca y lo concede al rol de la aplicación solo si existe, como V1_17. En una
-- base de pruebas, donde el rol lleva otro nombre, la concesión la hace db/plataforma/neon/crear_rol_app.sql.

CREATE TABLE acceso.enlace_activacion (
    enlace_id   integer     GENERATED ALWAYS AS IDENTITY,
    usuario_id  integer     NOT NULL,
    hash_token  text        NOT NULL,
    creado_en   timestamptz NOT NULL DEFAULT now(),
    expira_en   timestamptz NOT NULL DEFAULT now() + interval '7 days',
    usado_en    timestamptz NULL,
    anulado_en  timestamptz NULL,
    CONSTRAINT pk_enlace_activacion        PRIMARY KEY (enlace_id),
    CONSTRAINT uq_enlace_activacion_token  UNIQUE (hash_token),
    CONSTRAINT ck_enlace_activacion_token  CHECK (hash_token ~ '^[0-9a-f]{64}$'),
    CONSTRAINT ck_enlace_activacion_vigencia CHECK (expira_en > creado_en AND expira_en <= creado_en + interval '14 days'),
    CONSTRAINT ck_enlace_activacion_uso    CHECK (usado_en IS NULL OR usado_en BETWEEN creado_en AND expira_en),
    CONSTRAINT ck_enlace_activacion_anulado CHECK (anulado_en IS NULL OR anulado_en >= creado_en),
    CONSTRAINT ck_enlace_activacion_cierre CHECK (usado_en IS NULL OR anulado_en IS NULL),
    CONSTRAINT fk_enlace_activacion_usuario FOREIGN KEY (usuario_id) REFERENCES acceso.usuario_autorizado (usuario_id)
);
CREATE UNIQUE INDEX uq_enlace_activacion_pendiente ON acceso.enlace_activacion (usuario_id)
    WHERE usado_en IS NULL AND anulado_en IS NULL;
COMMENT ON TABLE acceso.enlace_activacion IS 'Enlace de activación de una cuenta (spec 018). Guarda solo el hash SHA-256 del token, nunca el token. Vence a los 7 días por omisión (tope de 14), sirve una sola vez y una cuenta tiene a lo sumo uno pendiente. Lo escribe el dueño de la base con db/herramientas/generar_enlaces.py, y la aplicación solo ejecuta acceso.consultar_enlace y acceso.activar_cuenta.';
COMMENT ON COLUMN acceso.enlace_activacion.hash_token IS 'hash SHA-256 del token, nunca el token, en hexadecimal minúscula de 64 caracteres. El token nace en la Mac con secrets.token_urlsafe(32) y viaja solo en el enlace que Jefferson envía.';
COMMENT ON COLUMN acceso.enlace_activacion.expira_en IS 'Fin de la vigencia, creado_en más 7 días por omisión y a lo sumo creado_en más 14 días (ck_enlace_activacion_vigencia).';
COMMENT ON COLUMN acceso.enlace_activacion.usado_en IS 'Hora en que acceso.activar_cuenta gastó el enlace, la misma de la credencial y del cierre de las sesiones de la cuenta. Un enlace usado no vuelve a servir.';
COMMENT ON COLUMN acceso.enlace_activacion.anulado_en IS 'Hora en que una corrida nueva de generar_enlaces.py reemplazó el enlace pendiente. Un enlace anulado no vuelve a servir.';

CREATE FUNCTION acceso.consultar_enlace(p_token text) RETURNS text
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path = pg_catalog, pg_temp
    AS $$
        SELECT u.correo
        FROM acceso.enlace_activacion e
        JOIN acceso.usuario_autorizado u ON u.usuario_id = e.usuario_id
        WHERE p_token IS NOT NULL
          AND pg_catalog.length(p_token) BETWEEN 1 AND 128
          AND e.hash_token = pg_catalog.encode(pg_catalog.sha256(pg_catalog.convert_to(p_token, 'UTF8')), 'hex')
          AND e.usado_en IS NULL
          AND e.anulado_en IS NULL
          AND e.expira_en > pg_catalog.clock_timestamp()
          AND u.activo
    $$;
COMMENT ON FUNCTION acceso.consultar_enlace(text) IS 'Correo de la cuenta del enlace si el token sirve (de 1 a 128 caracteres, hash conocido, sin usar ni anular, sin vencer y de una cuenta activa), y NULL en cualquier otro caso, sin decir por qué. No escribe, así que abrir el enlace no lo gasta (spec 018, US-158).';

CREATE FUNCTION acceso.activar_cuenta(p_token text, p_hash_clave text) RETURNS integer
    LANGUAGE plpgsql VOLATILE SECURITY DEFINER
    SET search_path = pg_catalog, pg_temp
    AS $$
DECLARE
    v_enlace  integer;
    v_usuario integer;
    v_expira  timestamptz;
    v_ahora   timestamptz;
BEGIN
    IF p_token IS NULL OR pg_catalog.length(p_token) NOT BETWEEN 1 AND 128 THEN
        RETURN NULL;
    END IF;
    -- El bloqueo de la fila serializa los usos del mismo token. Bajo READ COMMITTED, el segundo uso espera aquí, y cuando el
    -- primero confirma, PostgreSQL vuelve a evaluar el WHERE con la fila nueva: usado_en ya no es nulo y no devuelve nada.
    SELECT e.enlace_id, e.usuario_id, e.expira_en
      INTO v_enlace, v_usuario, v_expira
    FROM acceso.enlace_activacion e
    JOIN acceso.usuario_autorizado u ON u.usuario_id = e.usuario_id
    WHERE e.hash_token = pg_catalog.encode(pg_catalog.sha256(pg_catalog.convert_to(p_token, 'UTF8')), 'hex')
      AND e.usado_en IS NULL
      AND e.anulado_en IS NULL
      AND u.activo
    FOR UPDATE OF e;
    IF NOT FOUND THEN
        RETURN NULL;
    END IF;
    -- Una sola hora, tomada después del bloqueo: un enlace que vence mientras el uso esperaba ya no sirve, y la credencial, el
    -- uso y el cierre de las sesiones llevan la misma hora.
    v_ahora := pg_catalog.clock_timestamp();
    IF v_expira <= v_ahora THEN
        RETURN NULL;
    END IF;
    INSERT INTO acceso.credencial (usuario_id, hash_clave, actualizado_en)
    VALUES (v_usuario, p_hash_clave, v_ahora)
    ON CONFLICT (usuario_id) DO UPDATE SET hash_clave = EXCLUDED.hash_clave, actualizado_en = v_ahora;
    UPDATE acceso.enlace_activacion SET usado_en = v_ahora WHERE enlace_id = v_enlace;
    UPDATE acceso.sesion SET expira_en = LEAST(expira_en, v_ahora) WHERE usuario_id = v_usuario;
    RETURN v_usuario;
END
$$;
COMMENT ON FUNCTION acceso.activar_cuenta(text, text) IS 'Escribe o reemplaza la credencial de la cuenta del enlace con el hash Argon2id dado, gasta el enlace y vence las sesiones abiertas de la cuenta con una sola hora, y devuelve el usuario_id. Devuelve NULL si el token no sirve o venció mientras esperaba el bloqueo. Un hash que no es Argon2id choca con ck_credencial_hash y no gasta el enlace (spec 018, US-159).';

REVOKE ALL ON FUNCTION acceso.consultar_enlace(text), acceso.activar_cuenta(text, text) FROM PUBLIC;

-- El rol de la aplicación ejecuta las dos funciones. En Neon se llama abet_app, y en una base sin ese rol la concesión la hace
-- db/plataforma/neon/crear_rol_app.sql.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'abet_app') THEN
        GRANT EXECUTE ON FUNCTION acceso.consultar_enlace(text), acceso.activar_cuenta(text, text) TO abet_app;
    END IF;
END
$$;
