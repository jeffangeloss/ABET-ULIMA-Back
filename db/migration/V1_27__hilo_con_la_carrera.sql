-- V1_27. Hilo con la coordinación de la carrera (spec 028, entrega 4).
ALTER TABLE acceso.conversacion
    ADD COLUMN carrera_id smallint REFERENCES abet.carrera(carrera_id),
    ALTER COLUMN profesor_id DROP NOT NULL,
    ADD CONSTRAINT ck_conversacion_contraparte CHECK (num_nonnulls(profesor_id, carrera_id) = 1);

CREATE UNIQUE INDEX uq_conversacion_carrera ON acceso.conversacion (periodo_id, asignatura_id, carrera_id)
    WHERE carrera_id IS NOT NULL;

ALTER TABLE acceso.mensaje
    DROP CONSTRAINT ck_mensaje_lado,
    ADD CONSTRAINT ck_mensaje_lado CHECK (lado IN ('PROFESOR', 'COORDINACION', 'CARRERA'));

COMMENT ON COLUMN acceso.conversacion.profesor_id IS 'Docente de la conversación. Nulo si la contraparte es una carrera.';
COMMENT ON COLUMN acceso.conversacion.carrera_id IS 'Carrera del hilo entre coordinaciones. Nulo en conversaciones con docentes.';
COMMENT ON COLUMN acceso.mensaje.lado IS 'Lado del envío: PROFESOR, COORDINACION del curso o CARRERA.';
