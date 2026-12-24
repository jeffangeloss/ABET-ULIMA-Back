-- V1_26  Mensajes entre la coordinación de un curso y cada uno de sus docentes (solo DDL, spec 028, entrega 2, US-392 a US-398, FR-372).
--
-- acceso.conversacion es el hilo de un periodo, un curso y un docente, y hay uno solo por pareja. La otra parte es la coordinación del
-- curso, que se busca en cada petición y no se guarda, porque la hereda quien la reciba (J-223).
-- acceso.mensaje guarda cada mensaje de solo texto con su autor y su lado. acceso.conversacion_lectura guarda hasta qué mensaje de una
-- conversación leyó cada cuenta, y su clave foránea compuesta impide marcar con un mensaje de otro hilo.
--
-- Van en acceso y no en abet, porque el respaldo ya lleva sin datos las tablas de acceso que nombra ACCESO_SIN_DATOS (AD-499). El texto
-- es de 1 a 1000 caracteres (J-221), ya normalizado por la ruta 41, y la base rechaza los solos blancos, con los 29 de str.isspace() que usa
-- V1_15, los controles distintos del salto de línea y la tabulación, y las 8 cifras seguidas o la forma de correo de V1_15. Es de tipo
-- text y no varchar(1000), que recorta en silencio los espacios que pasan del largo. Un nombre, una nota o un código escrito de otra
-- forma pasan (D-131). La consulta de control Q30 de db/pruebas/pruebas.sql y de controles_neon.sql vigila los códigos, los correos y el
-- lado de cada autor, que un CHECK no alcanza porque compara dos tablas.
--
-- Los permisos del rol de la aplicación los da db/plataforma/neon/crear_rol_app.sql: SELECT, INSERT por columnas y UPDATE solo de
-- hasta_mensaje_id, sin DELETE ni TRUNCATE. El callback da el SELECT a abet_respaldo, y los roles de los reportes no reciben ninguno.

CREATE TABLE acceso.conversacion (
    conversacion_id integer     GENERATED ALWAYS AS IDENTITY,
    periodo_id      smallint    NOT NULL,
    asignatura_id   integer     NOT NULL,
    profesor_id     integer     NOT NULL,
    creada_en       timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_conversacion            PRIMARY KEY (conversacion_id),
    CONSTRAINT uq_conversacion_pareja     UNIQUE (periodo_id, asignatura_id, profesor_id),
    CONSTRAINT fk_conversacion_periodo    FOREIGN KEY (periodo_id) REFERENCES abet.periodo (periodo_id),
    CONSTRAINT fk_conversacion_asignatura FOREIGN KEY (asignatura_id) REFERENCES abet.asignatura (asignatura_id),
    CONSTRAINT fk_conversacion_profesor   FOREIGN KEY (profesor_id) REFERENCES acceso.usuario_autorizado (usuario_id)
);

CREATE TABLE acceso.mensaje (
    mensaje_id      integer     GENERATED ALWAYS AS IDENTITY,
    conversacion_id integer     NOT NULL,
    autor_id        integer     NOT NULL,
    lado            varchar(12) NOT NULL,
    texto           text        NOT NULL,
    clave_envio     uuid        NOT NULL,
    enviado_en      timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_mensaje              PRIMARY KEY (mensaje_id),
    -- Sirve a la clave foránea compuesta de la lectura y a leer el hilo en orden.
    CONSTRAINT uq_mensaje_conversacion UNIQUE (conversacion_id, mensaje_id),
    CONSTRAINT uq_mensaje_autor_clave  UNIQUE (autor_id, clave_envio),
    CONSTRAINT fk_mensaje_conversacion FOREIGN KEY (conversacion_id) REFERENCES acceso.conversacion (conversacion_id),
    CONSTRAINT fk_mensaje_autor        FOREIGN KEY (autor_id) REFERENCES acceso.usuario_autorizado (usuario_id),
    CONSTRAINT ck_mensaje_lado         CHECK (lado IN ('PROFESOR', 'COORDINACION')),
    CONSTRAINT ck_mensaje_texto        CHECK (
        char_length(texto) BETWEEN 1 AND 1000
        AND btrim(texto, U&'\0009\000A\000B\000C\000D\001C\001D\001E\001F\0020\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000') <> ''
        AND texto !~ '[\u0001-\u0008\u000B-\u001F\u007F-\u009F]'),
    CONSTRAINT ck_mensaje_sin_codigos  CHECK (
        texto !~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+')
);
-- El cupo de la ruta 41 cuenta los mensajes de una cuenta en el último minuto, entre todas sus conversaciones.
CREATE INDEX ix_mensaje_autor_enviado ON acceso.mensaje (autor_id, enviado_en);

CREATE TABLE acceso.conversacion_lectura (
    conversacion_id  integer NOT NULL,
    usuario_id       integer NOT NULL,
    hasta_mensaje_id integer NOT NULL,
    CONSTRAINT pk_conversacion_lectura         PRIMARY KEY (conversacion_id, usuario_id),
    CONSTRAINT fk_conversacion_lectura_cuenta  FOREIGN KEY (usuario_id) REFERENCES acceso.usuario_autorizado (usuario_id),
    CONSTRAINT fk_conversacion_lectura_mensaje FOREIGN KEY (conversacion_id, hasta_mensaje_id)
                                               REFERENCES acceso.mensaje (conversacion_id, mensaje_id)
);

COMMENT ON TABLE acceso.conversacion IS 'El hilo entre la coordinación de un curso y uno de sus docentes en un periodo, uno solo por pareja (spec 028).';
COMMENT ON COLUMN acceso.conversacion.conversacion_id IS 'Identificador interno de la conversación.';
COMMENT ON COLUMN acceso.conversacion.periodo_id IS 'El periodo de la conversación.';
COMMENT ON COLUMN acceso.conversacion.asignatura_id IS 'El curso, cuya coordinación es la otra parte.';
COMMENT ON COLUMN acceso.conversacion.profesor_id IS 'La cuenta del docente, que es el autor de todos los mensajes del lado PROFESOR.';
COMMENT ON COLUMN acceso.conversacion.creada_en IS 'La hora del primer envío, que crea la conversación.';
COMMENT ON TABLE acceso.mensaje IS 'Los mensajes de solo texto de una conversación, que la aplicación no edita ni borra y que el respaldo deja fuera (spec 028).';
COMMENT ON COLUMN acceso.mensaje.mensaje_id IS 'Identificador interno del mensaje, que da el orden del hilo.';
COMMENT ON COLUMN acceso.mensaje.conversacion_id IS 'La conversación del mensaje.';
COMMENT ON COLUMN acceso.mensaje.autor_id IS 'La cuenta que lo escribe.';
COMMENT ON COLUMN acceso.mensaje.lado IS 'PROFESOR si lo escribe el docente de la conversación y COORDINACION si lo escribe quien coordina el curso.';
COMMENT ON COLUMN acceso.mensaje.texto IS 'El texto normalizado, de 1 a 1000 caracteres. El filtro reconoce solo 8 cifras seguidas y la forma de correo (D-131).';
COMMENT ON COLUMN acceso.mensaje.clave_envio IS 'El UUID que el Front genera por mensaje, para que un reintento no lo duplique. No sale en ninguna respuesta.';
COMMENT ON COLUMN acceso.mensaje.enviado_en IS 'La hora del envío, que toma now().';
COMMENT ON TABLE acceso.conversacion_lectura IS 'Hasta qué mensaje de cada conversación leyó cada cuenta (spec 028).';
COMMENT ON COLUMN acceso.conversacion_lectura.conversacion_id IS 'La conversación leída.';
COMMENT ON COLUMN acceso.conversacion_lectura.usuario_id IS 'La cuenta que lee.';
COMMENT ON COLUMN acceso.conversacion_lectura.hasta_mensaje_id IS 'El último mensaje leído, que es de la misma conversación. Los anteriores cuentan como leídos.';
