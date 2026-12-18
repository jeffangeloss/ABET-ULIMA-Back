-- V1_23  Trabajos de los alumnos: la plantilla de piezas de cada curso y la revisión de solo cuentas (solo DDL y la plantilla general,
-- spec 027, US-364 y US-365, FR-324, AD-457, AD-458 y AD-459).
--
-- Cuatro tablas inmutables para el rol de la aplicación. abet.plantilla_trabajos y abet.pieza_plantilla dicen qué piezas pide un
-- curso (una plantilla por asignatura y periodo, por asignatura sola o la general sin ninguna de las dos, cada una con su versión;
-- la vigente es la de mayor versión del par más específico). Las cargan el dueño o Flyway, nunca la aplicación. abet.revision_trabajos
-- y abet.revision_trabajos_pieza guardan lo que deja «Guardar el avance»: cuántos evaluados tenía la carga, cuántos tienen su
-- trabajo, cuántos trabajos hay, si la revisión está completa y, por cada pieza de la plantilla, cuántos evaluados cubre. Son de
-- solo INSERT, atadas a la carga y a la plantilla, sin huella del conjunto de evaluados (AD-458). Una revisión nueva no cambia la
-- anterior, y la vigente de una carga es la de mayor revision_id.
--
-- Ninguna tabla guarda un código de alumno, un grupo, un nombre ni un archivo: solo enteros acotados, y los dos textos de la pieza
-- (pieza en ASCII para los nombres de archivo y rotulo para la pantalla), que rechazan un número de ocho cifras seguidas. Con todos
-- los enteros hasta 5000 y esos dos textos acotados, ninguna fila admite un código de ocho cifras. La consulta de control Q27 de
-- db/pruebas/pruebas.sql y de controles_neon.sql vigila lo que ninguna fila debe tener.
--
-- Los permisos del rol de la aplicación los da db/plataforma/neon/crear_rol_app.sql: SELECT en las cuatro, INSERT por columnas solo
-- en las dos de revisión (sin guardada_en, que toma now()), y nada de UPDATE, DELETE ni TRUNCATE.

CREATE TABLE abet.plantilla_trabajos (
    plantilla_id   integer     GENERATED ALWAYS AS IDENTITY,
    asignatura_id  integer     NULL,
    periodo_id     smallint    NULL,
    version        smallint    NOT NULL,
    creada_en      timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_plantilla_trabajos          PRIMARY KEY (plantilla_id),
    -- NULLS NOT DISTINCT hace que la plantilla general (sin asignatura ni periodo) y la de una asignatura sin periodo también
    -- tengan una sola fila por versión.
    CONSTRAINT uq_plantilla_trabajos          UNIQUE NULLS NOT DISTINCT (asignatura_id, periodo_id, version),
    CONSTRAINT ck_plantilla_trabajos_version  CHECK (version >= 1),
    -- Un periodo sin asignatura no tiene sentido: la plantilla es general, de un curso o de un curso en un periodo.
    CONSTRAINT ck_plantilla_trabajos_periodo  CHECK (periodo_id IS NULL OR asignatura_id IS NOT NULL),
    CONSTRAINT fk_plantilla_trabajos_asignatura FOREIGN KEY (asignatura_id) REFERENCES abet.asignatura (asignatura_id),
    CONSTRAINT fk_plantilla_trabajos_periodo    FOREIGN KEY (periodo_id) REFERENCES abet.periodo (periodo_id)
);
COMMENT ON TABLE abet.plantilla_trabajos IS 'Versión de la lista de piezas que pide un curso (spec 027, US-364). Sin asignatura ni periodo es la general, que usa todo curso sin plantilla propia. La vigente de una sección es la de mayor versión de (asignatura, periodo), si no de (asignatura, sin periodo), si no la general. Solo la cargan el dueño o Flyway.';

CREATE TABLE abet.pieza_plantilla (
    plantilla_id  integer     NOT NULL,
    orden         smallint    NOT NULL,
    pieza         varchar(24) NOT NULL,
    rotulo        varchar(40) NOT NULL,
    tipos         text[]      NOT NULL,
    obligatoria   boolean     NOT NULL,
    modo          varchar(6)  NOT NULL,
    tope_bytes    bigint      NULL,
    CONSTRAINT pk_pieza_plantilla         PRIMARY KEY (plantilla_id, orden),
    CONSTRAINT uq_pieza_plantilla_pieza   UNIQUE (plantilla_id, pieza),
    CONSTRAINT ck_pieza_plantilla_orden   CHECK (orden BETWEEN 1 AND 20),
    -- ASCII, para el nombre de archivo del paquete (AD-462), sin ocho cifras seguidas, que serían un código de alumno, y sin empezar con
    -- «Rubrica», nombre que reservan las rúbricas que arma el sistema al descargar (AD-471 y AD-472).
    CONSTRAINT ck_pieza_plantilla_pieza   CHECK (pieza ~ '^[A-Z][A-Za-z0-9]{0,23}$' AND pieza !~ '[0-9]{8}' AND pieza NOT LIKE 'Rubrica%'),
    CONSTRAINT ck_pieza_plantilla_rotulo  CHECK (btrim(rotulo) <> '' AND rotulo !~ '[0-9]{8}' AND rotulo !~ '[[:cntrl:]]'),
    CONSTRAINT ck_pieza_plantilla_tipos   CHECK (cardinality(tipos) BETWEEN 1 AND 10
                                                 AND tipos <@ ARRAY['pdf', 'doc', 'docx', 'xlsx', 'pptx', 'zip', 'jpg', 'png', 'mp4', 'mov']::text[]),
    CONSTRAINT ck_pieza_plantilla_modo    CHECK (modo IN ('ALUMNO', 'GRUPO', 'LIBRE')),
    CONSTRAINT ck_pieza_plantilla_tope    CHECK (tope_bytes IS NULL OR tope_bytes > 0),
    CONSTRAINT fk_pieza_plantilla_plantilla FOREIGN KEY (plantilla_id) REFERENCES abet.plantilla_trabajos (plantilla_id)
);
COMMENT ON TABLE abet.pieza_plantilla IS 'Pieza de una plantilla: su nombre para el archivo (ASCII), su rótulo para la pantalla, los tipos de archivo que admite, si es obligatoria y si va por alumno, por grupo o libre (spec 027, AD-457).';
COMMENT ON COLUMN abet.pieza_plantilla.tope_bytes IS 'Tope propio de la pieza en bytes, o nulo para el de la pantalla (J-212).';

CREATE TABLE abet.revision_trabajos (
    revision_id   integer     GENERATED ALWAYS AS IDENTITY,
    carga_id      integer     NOT NULL,
    plantilla_id  integer     NOT NULL,
    evaluados     smallint    NOT NULL,
    ligados       smallint    NOT NULL,
    trabajos      smallint    NOT NULL,
    completa      boolean     NOT NULL,
    guardada_en   timestamptz NOT NULL DEFAULT now(),
    guardada_por  integer     NOT NULL,
    CONSTRAINT pk_revision_trabajos           PRIMARY KEY (revision_id),
    -- Clave extendida para que cada cuenta por pieza repita la plantilla de su revisión con una FK compuesta.
    CONSTRAINT uq_revision_trabajos_plantilla UNIQUE (revision_id, plantilla_id),
    CONSTRAINT ck_revision_trabajos_evaluados CHECK (evaluados BETWEEN 1 AND 5000),
    CONSTRAINT ck_revision_trabajos_ligados   CHECK (ligados BETWEEN 0 AND evaluados),
    -- Un trabajo liga a uno o más evaluados: nunca hay más trabajos que ligados, y hay al menos uno cuando hay ligados.
    CONSTRAINT ck_revision_trabajos_trabajos  CHECK (trabajos BETWEEN 0 AND ligados AND (trabajos = 0) = (ligados = 0)),
    CONSTRAINT ck_revision_trabajos_completa  CHECK (NOT completa OR ligados = evaluados),
    CONSTRAINT fk_revision_trabajos_carga     FOREIGN KEY (carga_id) REFERENCES abet.carga (carga_id),
    CONSTRAINT fk_revision_trabajos_plantilla FOREIGN KEY (plantilla_id) REFERENCES abet.plantilla_trabajos (plantilla_id),
    CONSTRAINT fk_revision_trabajos_usuario   FOREIGN KEY (guardada_por) REFERENCES acceso.usuario_autorizado (usuario_id)
);
CREATE INDEX ix_revision_trabajos_carga ON abet.revision_trabajos (carga_id, revision_id DESC);
COMMENT ON TABLE abet.revision_trabajos IS 'Avance que deja «Guardar el avance», de solo INSERT y solo con cuentas: la vigente de una carga es la de mayor revision_id (spec 027, US-365, AD-458 y AD-459).';
COMMENT ON COLUMN abet.revision_trabajos.evaluados IS 'Evaluados de la carga que contó el servidor al guardar, nunca los que dice el navegador (AD-456).';
COMMENT ON COLUMN abet.revision_trabajos.completa IS 'Verdadera si todos los evaluados están ligados y toda pieza obligatoria de la plantilla los cubre a todos. La deriva el servidor.';

CREATE TABLE abet.revision_trabajos_pieza (
    revision_id   integer  NOT NULL,
    plantilla_id  integer  NOT NULL,
    orden         smallint NOT NULL,
    cuenta        smallint NOT NULL,
    CONSTRAINT pk_revision_trabajos_pieza         PRIMARY KEY (revision_id, orden),
    CONSTRAINT ck_revision_trabajos_pieza_cuenta  CHECK (cuenta BETWEEN 0 AND 5000),
    -- La FK a la revisión repite su plantilla, y la FK a la pieza exige que la plantilla tenga ese orden.
    CONSTRAINT fk_revision_trabajos_pieza_revision FOREIGN KEY (revision_id, plantilla_id)
                                                   REFERENCES abet.revision_trabajos (revision_id, plantilla_id),
    CONSTRAINT fk_revision_trabajos_pieza_pieza    FOREIGN KEY (plantilla_id, orden)
                                                   REFERENCES abet.pieza_plantilla (plantilla_id, orden)
);
COMMENT ON TABLE abet.revision_trabajos_pieza IS 'Cuántos evaluados cubre un archivo de cada pieza de la plantilla en una revisión, sin saber quiénes son (spec 027, AD-459).';

-- La plantilla general, versión 1 (AD-457). Todo curso sin plantilla propia usa esta única pieza, «Trabajo»: la rúbrica de medición la arma el
-- sistema y no se sube (AD-471). Las plantillas de cada curso
-- entran después como datos, desde el Windows de Jefferson, con una versión más alta.
INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version) VALUES (NULL, NULL, 1);
INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)
SELECT p.plantilla_id, v.orden, v.pieza, v.rotulo, v.tipos, v.obligatoria, 'LIBRE'
FROM abet.plantilla_trabajos p,
     (VALUES (1, 'Trabajo', 'Trabajo', ARRAY['pdf', 'doc', 'docx'], true)) AS v (orden, pieza, rotulo, tipos, obligatoria)
WHERE p.asignatura_id IS NULL AND p.periodo_id IS NULL AND p.version = 1;
