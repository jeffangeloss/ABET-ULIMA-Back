-- V1_19_1  Categorías de la causa y de la acción de cada PI del análisis del curso, en el borrador y en la declaración (solo DDL,
-- spec 022, enmienda del 2026-12-11 de J-173, K1).
--
-- Jefferson pidió el 2026-12-11 que la coordinación del curso comente «de forma más macro, pero con la misma especificación que lo
-- hizo el profesor». V1_19 dejó el análisis del curso sin categorías y no se edita, porque ya está aplicada en la rama develop de
-- Neon. Esta migración copia lo que V1_17 hizo con abet.mejora_borrador_pi y abet.mejora_declaracion_pi: suma las listas
-- categorias_causa y categorias_accion a abet.r18_borrador_pi y a abet.r18_declaracion_pi, con las cuatro categorías del catálogo
-- (CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR) y la función abet.categorias_canonicas(text[]) que V1_17 ya creó.
-- Las dos listas nacen vacías y sin nulos, así que toda fila anterior queda «sin clasificar» y no cambia ninguna otra columna.
--
-- Tres restricciones, con los nombres de V1_17 y el prefijo de cada tabla. ck_r18_borrador_pi_categorias y
-- ck_r18_declaracion_pi_categorias exigen las dos listas canónicas, y ck_r18_declaracion_pi_clasificacion exige que una declaración
-- traiga las dos listas llenas o las dos vacías, porque un PI a medias no es una clasificación. El borrador admite una sola lista
-- llena y texto sin categoría, porque es parcial (J-117). La exigencia de clasificar con al menos una categoría la aplica la
-- ruta 31 con la variable EXIGIR_CLASIFICACION y no la base, para que una declaración anterior siga siendo válida.
--
-- El rol de la aplicación ya ejecuta abet.categorias_canonicas (V1_17 y crear_rol_app.sql), y sus permisos por columna sobre las dos
-- listas del borrador los da db/plataforma/neon/crear_rol_app.sql. La declaración sigue con su INSERT de tabla completa.

ALTER TABLE abet.r18_borrador_pi
    ADD COLUMN categorias_causa  text[] NOT NULL DEFAULT '{}',
    ADD COLUMN categorias_accion text[] NOT NULL DEFAULT '{}',
    ADD CONSTRAINT ck_r18_borrador_pi_categorias CHECK (
        abet.categorias_canonicas(categorias_causa) AND abet.categorias_canonicas(categorias_accion));
COMMENT ON COLUMN abet.r18_borrador_pi.categorias_causa IS 'Categorías de la causa del PI en el análisis del curso, en el orden del catálogo y sin repetir. La lista queda vacía mientras la coordinación del curso no clasifica (spec 022, V1_19_1).';
COMMENT ON COLUMN abet.r18_borrador_pi.categorias_accion IS 'Categorías de la acción del PI en el análisis del curso, en el orden del catálogo y sin repetir. La lista queda vacía mientras la coordinación del curso no clasifica (spec 022, V1_19_1).';

ALTER TABLE abet.r18_declaracion_pi
    ADD COLUMN categorias_causa  text[] NOT NULL DEFAULT '{}',
    ADD COLUMN categorias_accion text[] NOT NULL DEFAULT '{}',
    ADD CONSTRAINT ck_r18_declaracion_pi_categorias CHECK (
        abet.categorias_canonicas(categorias_causa) AND abet.categorias_canonicas(categorias_accion)),
    -- Las dos listas llenas o las dos vacías. Una fila anterior a V1_19_1 trae las dos vacías, y por eso cumple.
    ADD CONSTRAINT ck_r18_declaracion_pi_clasificacion CHECK (
        (cardinality(categorias_causa) = 0) = (cardinality(categorias_accion) = 0));
COMMENT ON COLUMN abet.r18_declaracion_pi.categorias_causa IS 'Categorías de la causa declarada del curso, en el orden del catálogo. La lista queda vacía mientras la coordinación del curso no clasifica, sea una declaración anterior a V1_19_1 o hecha con EXIGIR_CLASIFICACION en 0 (spec 022).';
COMMENT ON COLUMN abet.r18_declaracion_pi.categorias_accion IS 'Categorías de la acción declarada del curso, en el orden del catálogo. La lista queda vacía mientras la coordinación del curso no clasifica, y llena solo si categorias_causa lo está (ck_r18_declaracion_pi_clasificacion).';
