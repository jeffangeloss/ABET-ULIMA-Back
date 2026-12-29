-- V1_25  Avisos: recordatorios por sección, quién los recibe y la fecha límite de cada carrera (solo DDL, spec 028, entrega 1,
-- US-386 a US-391, FR-354).
--
-- abet.recordatorio guarda un envío por sección y día de Lima, con el índice único que decide cuando dos personas envían a la vez.
-- abet.recordatorio_destinatario guarda quién lo recibe, que son los docentes de la sección al enviarlo, y cuándo lo leyó cada uno.
-- abet.fecha_limite_carrera guarda la fecha vigente de una carrera en un periodo, y una fecha nula es una carrera sin fecha.
--
-- Ninguna tabla guarda texto libre ni datos de estudiantes. Las horas las pone la base con now() y los identificadores son
-- identidades. La consulta de control Q29 de db/pruebas/pruebas.sql y de controles_neon.sql vigila lo que un CHECK no alcanza, porque
-- compara dos tablas.
--
-- Los permisos del rol de la aplicación los da db/plataforma/neon/crear_rol_app.sql: SELECT, INSERT por columnas y UPDATE solo de
-- leido_en y de las tres columnas de la fecha, sin DELETE ni TRUNCATE. El callback da el SELECT a abet_respaldo.

CREATE TABLE abet.recordatorio (
    recordatorio_id integer     GENERATED ALWAYS AS IDENTITY,
    seccion_id      integer     NOT NULL,
    enviado_por     integer     NOT NULL,
    enviado_en      timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_recordatorio         PRIMARY KEY (recordatorio_id),
    CONSTRAINT fk_recordatorio_seccion FOREIGN KEY (seccion_id) REFERENCES abet.seccion (seccion_id),
    CONSTRAINT fk_recordatorio_cuenta  FOREIGN KEY (enviado_por) REFERENCES acceso.usuario_autorizado (usuario_id)
);
-- La zona va escrita en la expresión, así que el día no depende de la zona de la sesión y PostgreSQL la acepta como inmutable.
CREATE UNIQUE INDEX uq_recordatorio_seccion_dia
    ON abet.recordatorio (seccion_id, ((enviado_en AT TIME ZONE 'America/Lima')::date));

CREATE TABLE abet.recordatorio_destinatario (
    recordatorio_id integer     NOT NULL,
    usuario_id      integer     NOT NULL,
    leido_en        timestamptz NULL,
    CONSTRAINT pk_recordatorio_destinatario PRIMARY KEY (recordatorio_id, usuario_id),
    CONSTRAINT fk_recordatorio_destinatario_recordatorio FOREIGN KEY (recordatorio_id) REFERENCES abet.recordatorio (recordatorio_id),
    CONSTRAINT fk_recordatorio_destinatario_cuenta FOREIGN KEY (usuario_id) REFERENCES acceso.usuario_autorizado (usuario_id)
);
CREATE INDEX ix_recordatorio_destinatario_usuario ON abet.recordatorio_destinatario (usuario_id);

CREATE TABLE abet.fecha_limite_carrera (
    periodo_id smallint    NOT NULL,
    carrera_id smallint    NOT NULL,
    fecha      date        NULL,
    fijada_por integer     NOT NULL,
    fijada_en  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_fecha_limite_carrera         PRIMARY KEY (periodo_id, carrera_id),
    CONSTRAINT fk_fecha_limite_carrera_periodo FOREIGN KEY (periodo_id) REFERENCES abet.periodo (periodo_id),
    CONSTRAINT fk_fecha_limite_carrera_carrera FOREIGN KEY (carrera_id) REFERENCES abet.carrera (carrera_id),
    CONSTRAINT fk_fecha_limite_carrera_cuenta  FOREIGN KEY (fijada_por) REFERENCES acceso.usuario_autorizado (usuario_id)
);

COMMENT ON TABLE abet.recordatorio IS 'Un recordatorio de la coordinación a los docentes de una sección, uno por sección y día de Lima (spec 028). No guarda texto ni datos de estudiantes.';
COMMENT ON COLUMN abet.recordatorio.recordatorio_id IS 'Identificador interno del recordatorio.';
COMMENT ON COLUMN abet.recordatorio.seccion_id IS 'La sección con pasos pendientes que se recuerda.';
COMMENT ON COLUMN abet.recordatorio.enviado_por IS 'La cuenta de la coordinación que lo envía, que nunca es destinataria.';
COMMENT ON COLUMN abet.recordatorio.enviado_en IS 'La hora del envío, que toma now(). Su día en hora de Lima no se repite en la misma sección.';
COMMENT ON TABLE abet.recordatorio_destinatario IS 'Los docentes que reciben cada recordatorio, fijados al enviarlo, y la lectura de cada uno (spec 028).';
COMMENT ON COLUMN abet.recordatorio_destinatario.recordatorio_id IS 'El recordatorio recibido.';
COMMENT ON COLUMN abet.recordatorio_destinatario.usuario_id IS 'La cuenta que lo recibe.';
COMMENT ON COLUMN abet.recordatorio_destinatario.leido_en IS 'La hora de la primera lectura, o nulo si la cuenta todavía no lo lee.';
COMMENT ON TABLE abet.fecha_limite_carrera IS 'La fecha límite vigente de una carrera en un periodo, que orienta y no bloquea ninguna carga ni declaración (spec 028).';
COMMENT ON COLUMN abet.fecha_limite_carrera.periodo_id IS 'El periodo de la fecha.';
COMMENT ON COLUMN abet.fecha_limite_carrera.carrera_id IS 'La carrera cuya coordinación la fija.';
COMMENT ON COLUMN abet.fecha_limite_carrera.fecha IS 'El último día del plazo en hora de Lima, o nulo si la carrera quitó su fecha.';
COMMENT ON COLUMN abet.fecha_limite_carrera.fijada_por IS 'La cuenta del último cambio.';
COMMENT ON COLUMN abet.fecha_limite_carrera.fijada_en IS 'La hora del último cambio.';
