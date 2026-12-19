-- V1_24  Registro de descargas: una fila por cada R-17 o R-18 que el servidor entregó a una cuenta (solo DDL, spec 025, entrega 2,
-- US-335 y US-336, FR-302, FR-303, FR-304 y AD-425).
--
-- Una sola tabla de solo INSERT, abet.descarga. Dice qué cuenta descargó qué documento, con qué declaración vigente y, si fue por SO,
-- de cuál. «Declarado. Falta descargarlo.» es «la cuenta no tiene una fila con la declaración vigente»: declarar otra vez crea una
-- declaración nueva y apaga el «descargado» sin borrar nada. Las rutas 7 y 22 escriben la fila en la misma transacción en que arman el
-- archivo, antes de responder 200; la ruta 19 (.zip) no escribe. Si el INSERT falla, la descarga responde 500 sin archivo.
--
-- La tabla no guarda el archivo, un código, un nombre ni una nota de estudiante: solo la cuenta, el documento, la declaración a la que
-- apunta, el SO (de 1 a 20 o nulo) y la hora, que toma now(). Un CHECK exige que un R17 apunte solo a una declaración del R-17 y un R18
-- solo a una del análisis del curso, y la consulta de control Q28 de db/pruebas/pruebas.sql y de controles_neon.sql vigila lo que
-- ningún CHECK debería dejar pasar.
--
-- Los permisos del rol de la aplicación los da db/plataforma/neon/crear_rol_app.sql: SELECT, INSERT por columnas (sin descarga_id ni
-- descargada_en, que ponen la identidad y now()) y nada de UPDATE, DELETE ni TRUNCATE.

CREATE TABLE abet.descarga (
    descarga_id         integer     GENERATED ALWAYS AS IDENTITY,
    usuario_id          integer     NOT NULL,
    documento           text        NOT NULL,
    declaracion_r17_id  integer     NULL,
    declaracion_r18_id  integer     NULL,
    so                  smallint    NULL,
    descargada_en       timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_descarga          PRIMARY KEY (descarga_id),
    CONSTRAINT ck_descarga_documento CHECK (documento IN ('R17', 'R18')),
    -- Un R17 apunta solo a una declaración del R-17 y un R18 solo a una del análisis del curso.
    CONSTRAINT ck_descarga_una_declaracion CHECK (
        (documento = 'R17' AND declaracion_r17_id IS NOT NULL AND declaracion_r18_id IS NULL)
        OR (documento = 'R18' AND declaracion_r18_id IS NOT NULL AND declaracion_r17_id IS NULL)),
    CONSTRAINT ck_descarga_so       CHECK (so IS NULL OR so BETWEEN 1 AND 20),
    CONSTRAINT fk_descarga_usuario  FOREIGN KEY (usuario_id) REFERENCES acceso.usuario_autorizado (usuario_id),
    CONSTRAINT fk_descarga_r17      FOREIGN KEY (declaracion_r17_id) REFERENCES abet.mejora_declaracion (declaracion_id),
    CONSTRAINT fk_descarga_r18      FOREIGN KEY (declaracion_r18_id) REFERENCES abet.r18_declaracion (declaracion_id)
);
-- La lectura de «descargado» busca por cuenta y declaración, con el documento fijo.
CREATE INDEX ix_descarga_r17 ON abet.descarga (usuario_id, declaracion_r17_id) WHERE documento = 'R17';
CREATE INDEX ix_descarga_r18 ON abet.descarga (usuario_id, declaracion_r18_id) WHERE documento = 'R18';

COMMENT ON TABLE abet.descarga IS 'Registro de descargas de solo INSERT: una fila por cada R-17 o R-18 que el servidor entregó a una cuenta, con la declaración vigente que descargó (spec 025, AD-425). No guarda el archivo ni datos de estudiantes.';
COMMENT ON COLUMN abet.descarga.descarga_id IS 'Identificador interno de la descarga.';
COMMENT ON COLUMN abet.descarga.usuario_id IS 'La cuenta de la sesión que descargó el documento.';
COMMENT ON COLUMN abet.descarga.documento IS 'R17 o R18. Un R17 apunta solo a declaracion_r17_id y un R18 solo a declaracion_r18_id.';
COMMENT ON COLUMN abet.descarga.declaracion_r17_id IS 'La declaración vigente del R-17 de la carga (la de mayor declaracion_id) que usó el archivo entregado, o nulo en un R18.';
COMMENT ON COLUMN abet.descarga.declaracion_r18_id IS 'La declaración vigente del análisis del curso que usó el archivo entregado, o nulo en un R17.';
COMMENT ON COLUMN abet.descarga.so IS 'El SO pedido, de 1 a 20, o nulo si la descarga fue de todos los SO.';
COMMENT ON COLUMN abet.descarga.descargada_en IS 'La hora de la descarga, que toma now() al guardar la fila.';
