-- V1_19  Análisis del curso para el R-18 oficial, con su borrador, su declaración y la foto de las secciones que esa declaración
-- cubre (solo DDL, spec 022, US-262, FR-146 y FR-147, AD-340 y AD-350, J-173).
--
-- Cinco tablas, con la clave del curso (periodo_id, asignatura_id) donde V1_15 usa carga_id, porque el R-18 es de un curso en un
-- periodo y no de una carga. abet.r18_borrador guarda una sola versión por curso, que la ruta 30 sube en la misma transacción en
-- que reemplaza los registros de abet.r18_borrador_pi. abet.r18_declaracion es de solo INSERT, y la declaración vigente de un
-- curso es la de mayor declaracion_id, como la de una carga en abet.mejora_declaracion. abet.r18_declaracion_pi guarda por PI el
-- tipo que fija el semáforo y la foto del logro, la meta y el semáforo que vio la coordinación, y abet.r18_declaracion_seccion
-- guarda por sección la carga y la declaración del R-17 que el análisis cubría al declararse, para decidir después si sigue
-- vigente (US-266). Ninguna tabla guarda categorías (cambio de diseño 1, J-173), estado, responsable ni plazo.
--
-- Las restricciones copian a las de V1_15. Las causas y las acciones admiten hasta 800 caracteres y rechazan, en el borrador y en
-- la declaración, un número de exactamente 8 dígitos no rodeado de otros dígitos o un correo, con el mismo patrón ASCII que
-- ck_mejora_borrador_pi_sin_codigos y la consulta de control Q16. Una columna nula pasa ese CHECK, así que el borrador admite un
-- campo vacío. En la declaración, causa y acción son obligatorias y no en blanco, con los 29 blancos de str.isspace() de Python
-- que usa ck_plan_medicion_descripcion de V1_11. La coherencia exige, con el semáforo presente, BUENA_PRACTICA solo con VERDE y
-- OPORTUNIDAD_MEJORA con AMBAR o ROJO (D-39), y la foto admite nulos, como en V1_15.
--
-- Claves foráneas. Los PI de las dos tablas por PI apuntan al plan de medición del curso (uq_plan_medicion, V1_04:17), así que
-- solo entran los PI que el curso mide en ese periodo. La fila por PI de la declaración repite el curso de su cabecera con una FK
-- compuesta hacia uq_r18_declaracion_curso, y esa FK va antes que la del plan para que una fila con otro curso falle por la
-- cabecera. Cada sección de la foto apunta con cuatro FK compuestas a su declaración, a la sección del curso
-- (uq_seccion_extendida, V1_01:63), a la carga de esa sección con su carrera (uq_carga_seccion, V1_07:48) y a la declaración del
-- R-17 de esa misma carga (uq_mejora_declaracion_carga, V1_15:57), así que una foto no mezcla cursos, periodos, secciones, cargas
-- ni carreras. La FK de la declaración va primero, como en V1_15.
--
-- AD-350. D13 de la hoja «I_y_II» del R-18 oficial lleva el nombre de la cuenta que declaró el análisis, así que el comentario de
-- acceso.usuario_autorizado.nombre, que V1_16 dejó en «solo sale en D10 del R-17», se reemplaza aquí con un COMMENT ON COLUMN
-- nuevo (el de V1_16 no se edita). La columna sigue igual y la aplicación solo la lee.
--
-- Los permisos del rol de la aplicación los da db/plataforma/neon/crear_rol_app.sql, sin DELETE, y la consulta de control Q26 de
-- db/plataforma/neon/controles_neon.sql vigila lo que la aplicación nunca deja.

CREATE TABLE abet.r18_borrador (
    periodo_id       smallint    NOT NULL,
    asignatura_id    integer     NOT NULL,
    version          integer     NOT NULL,
    actualizado_en   timestamptz NOT NULL DEFAULT now(),
    actualizado_por  integer     NOT NULL,
    CONSTRAINT pk_r18_borrador             PRIMARY KEY (periodo_id, asignatura_id),
    -- La versión 0 es la de un curso sin borrador, así que la primera fila guardada empieza en 1.
    CONSTRAINT ck_r18_borrador_version     CHECK (version >= 1),
    CONSTRAINT fk_r18_borrador_periodo     FOREIGN KEY (periodo_id) REFERENCES abet.periodo (periodo_id),
    CONSTRAINT fk_r18_borrador_asignatura  FOREIGN KEY (asignatura_id) REFERENCES abet.asignatura (asignatura_id),
    CONSTRAINT fk_r18_borrador_usuario     FOREIGN KEY (actualizado_por) REFERENCES acceso.usuario_autorizado (usuario_id)
);
COMMENT ON TABLE abet.r18_borrador IS 'Cabecera del borrador del análisis de un curso para el R-18 oficial, con una sola versión por curso y periodo (spec 022, US-263 y AD-340).';
COMMENT ON COLUMN abet.r18_borrador.version IS 'Versión del borrador, desde 1. La ruta 30 la sube en cada guardado y responde 409 si el cuerpo trae otra.';

CREATE TABLE abet.r18_borrador_pi (
    periodo_id     smallint     NOT NULL,
    asignatura_id  integer      NOT NULL,
    pi_id          smallint     NOT NULL,
    causa          varchar(800) NULL,
    accion         varchar(800) NULL,
    CONSTRAINT pk_r18_borrador_pi             PRIMARY KEY (periodo_id, asignatura_id, pi_id),
    CONSTRAINT ck_r18_borrador_pi_sin_codigos CHECK (
        causa !~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
        AND accion !~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'),
    CONSTRAINT fk_r18_borrador_pi_borrador    FOREIGN KEY (periodo_id, asignatura_id) REFERENCES abet.r18_borrador (periodo_id, asignatura_id),
    CONSTRAINT fk_r18_borrador_pi_plan        FOREIGN KEY (periodo_id, asignatura_id, pi_id) REFERENCES abet.plan_medicion (periodo_id, asignatura_id, pi_id)
);
COMMENT ON TABLE abet.r18_borrador_pi IS 'Causa y acción del borrador de cada PI del plan del curso, nulas mientras la coordinación no las escribe (spec 022, US-263).';

CREATE TABLE abet.r18_declaracion (
    declaracion_id    integer     GENERATED ALWAYS AS IDENTITY,
    periodo_id        smallint    NOT NULL,
    asignatura_id     integer     NOT NULL,
    version_borrador  integer     NOT NULL,
    declarada_en      timestamptz NOT NULL DEFAULT now(),
    declarada_por     integer     NOT NULL,
    CONSTRAINT pk_r18_declaracion             PRIMARY KEY (declaracion_id),
    -- Clave extendida para que cada fila por PI y cada sección repitan el curso de su cabecera con una FK compuesta.
    CONSTRAINT uq_r18_declaracion_curso       UNIQUE (declaracion_id, periodo_id, asignatura_id),
    CONSTRAINT ck_r18_declaracion_version     CHECK (version_borrador >= 1),
    CONSTRAINT fk_r18_declaracion_periodo     FOREIGN KEY (periodo_id) REFERENCES abet.periodo (periodo_id),
    CONSTRAINT fk_r18_declaracion_asignatura  FOREIGN KEY (asignatura_id) REFERENCES abet.asignatura (asignatura_id),
    CONSTRAINT fk_r18_declaracion_usuario     FOREIGN KEY (declarada_por) REFERENCES acceso.usuario_autorizado (usuario_id)
);
COMMENT ON TABLE abet.r18_declaracion IS 'Cabecera de cada declaración del análisis de un curso, de solo INSERT. La vigente de un curso en un periodo es la de mayor declaracion_id (spec 022, US-264 y AD-340).';
COMMENT ON COLUMN abet.r18_declaracion.version_borrador IS 'Versión exacta del borrador que la ruta 31 declara.';

CREATE TABLE abet.r18_declaracion_pi (
    declaracion_id  integer      NOT NULL,
    pi_id           smallint     NOT NULL,
    periodo_id      smallint     NOT NULL,
    asignatura_id   integer      NOT NULL,
    tipo            varchar(18)  NOT NULL,
    causa           varchar(800) NOT NULL,
    accion          varchar(800) NOT NULL,
    logro_pct       numeric(4,1) NULL,
    meta_pct        numeric(4,1) NULL,
    semaforo        varchar(5)   NULL,
    CONSTRAINT pk_r18_declaracion_pi             PRIMARY KEY (declaracion_id, pi_id),
    CONSTRAINT ck_r18_declaracion_pi_tipo        CHECK (tipo IN ('OPORTUNIDAD_MEJORA', 'BUENA_PRACTICA')),
    CONSTRAINT ck_r18_declaracion_pi_semaforo    CHECK (semaforo IN ('VERDE', 'AMBAR', 'ROJO')),
    -- Con la foto del semáforo, BUENA_PRACTICA va solo con VERDE y OPORTUNIDAD_MEJORA con AMBAR o ROJO (D-39).
    CONSTRAINT ck_r18_declaracion_pi_coherencia  CHECK (semaforo IS NULL OR (tipo = 'BUENA_PRACTICA') = (semaforo = 'VERDE')),
    -- Al menos un carácter que no sea uno de los 29 blancos de V1_11.
    CONSTRAINT ck_r18_declaracion_pi_texto       CHECK (
        btrim(causa, U&'\0009\000A\000B\000C\000D\001C\001D\001E\001F\0020\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000') <> ''
        AND btrim(accion, U&'\0009\000A\000B\000C\000D\001C\001D\001E\001F\0020\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000') <> ''),
    CONSTRAINT ck_r18_declaracion_pi_sin_codigos CHECK (
        causa !~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
        AND accion !~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'),
    -- La FK a la cabecera va primero, así que una fila con otro curso falla por ella antes que por la del plan.
    CONSTRAINT fk_r18_declaracion_pi_cabecera    FOREIGN KEY (declaracion_id, periodo_id, asignatura_id)
                                                 REFERENCES abet.r18_declaracion (declaracion_id, periodo_id, asignatura_id),
    CONSTRAINT fk_r18_declaracion_pi_plan        FOREIGN KEY (periodo_id, asignatura_id, pi_id)
                                                 REFERENCES abet.plan_medicion (periodo_id, asignatura_id, pi_id)
);
COMMENT ON TABLE abet.r18_declaracion_pi IS 'Registro declarado de cada PI del curso, con el tipo que fija el semáforo y la foto de lo que vio la coordinación (spec 022, US-264, J-40 y D-39).';
COMMENT ON COLUMN abet.r18_declaracion_pi.tipo IS 'OPORTUNIDAD_MEJORA si el PI no alcanza la meta (AMBAR o ROJO) y BUENA_PRACTICA si la alcanza (VERDE).';
COMMENT ON COLUMN abet.r18_declaracion_pi.semaforo IS 'Foto del semáforo al declarar. Un cambio posterior de la meta no la cambia (J-40).';

CREATE TABLE abet.r18_declaracion_seccion (
    declaracion_id         integer  NOT NULL,
    periodo_id             smallint NOT NULL,
    asignatura_id          integer  NOT NULL,
    seccion_id             integer  NOT NULL,
    carga_id               integer  NOT NULL,
    carrera_id             smallint NOT NULL,
    mejora_declaracion_id  integer  NOT NULL,
    CONSTRAINT pk_r18_declaracion_seccion             PRIMARY KEY (declaracion_id, seccion_id),
    -- Una FK por cada pieza de la foto, en este orden. Cada una repite en la fila lo que comparte con la tabla a la que apunta.
    CONSTRAINT fk_r18_declaracion_seccion_declaracion FOREIGN KEY (declaracion_id, periodo_id, asignatura_id)
                                                      REFERENCES abet.r18_declaracion (declaracion_id, periodo_id, asignatura_id),
    CONSTRAINT fk_r18_declaracion_seccion_seccion     FOREIGN KEY (seccion_id, periodo_id, asignatura_id)
                                                      REFERENCES abet.seccion (seccion_id, periodo_id, asignatura_id),
    CONSTRAINT fk_r18_declaracion_seccion_carga       FOREIGN KEY (carga_id, seccion_id, carrera_id)
                                                      REFERENCES abet.carga (carga_id, seccion_id, carrera_id),
    CONSTRAINT fk_r18_declaracion_seccion_mejora      FOREIGN KEY (mejora_declaracion_id, carga_id)
                                                      REFERENCES abet.mejora_declaracion (declaracion_id, carga_id)
);
COMMENT ON TABLE abet.r18_declaracion_seccion IS 'Foto de cada sección que una declaración del análisis del curso cubre, con su carga y la declaración de su R-17 al declarar (spec 022, US-264 y US-266).';
COMMENT ON COLUMN abet.r18_declaracion_seccion.mejora_declaracion_id IS 'Declaración vigente del R-17 de la carga al declarar el análisis del curso. Una declaración nueva del R-17 la deja atrás y el análisis queda desactualizado.';

COMMENT ON COLUMN acceso.usuario_autorizado.nombre IS 'Nombre del usuario tal como lo escribe la carrera, opcional (nulo en las cuentas COORDINADOR y en los usuarios sin cargar), de hasta 120 caracteres, recortado, sin dobles espacios, sin coma, arroba ni dígitos y en NFC (ck_usuario_autorizado_nombre). Es un dato personal de la Ley 29733 y su reglamento, el DS 016-2024-JUS, y sale en D10 de la hoja «Cursos de Carrera» del R-17 (spec 010) y en D13 de la hoja «I_y_II» del R-18 oficial (spec 022, AD-350), donde queda vacía si la cuenta que declaró no tiene nombre. Lo carga cargar_programacion.py y la aplicación solo lo lee.';
