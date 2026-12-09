-- V1_17  Categorías de la causa y de la acción de cada PI, en el borrador y en la declaración (solo DDL, spec 017, US-143,
-- FR-031 a FR-038, D-77, J-115, J-117 y AD-194 a AD-203, BR-MEJORA-17 a BR-MEJORA-25).
--
-- Cada fila por PI de abet.mejora_borrador_pi y de abet.mejora_declaracion_pi suma dos listas de texto, categorias_causa y
-- categorias_accion, con las cuatro categorías del catálogo de D-77 (CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR).
-- Las dos nacen vacías y sin nulos, así que toda fila anterior queda «sin clasificar» y no cambia ninguna otra columna.
--
-- abet.categorias_canonicas(text[]) dice si una lista es canónica: sin nulos, solo códigos del catálogo, sin repetir y en el
-- orden del catálogo, que sale a lo sumo con cuatro elementos. La lista vacía es canónica. La función es IMMUTABLE y no
-- lee ninguna tabla, porque el catálogo es una constante, la misma que abet_carga/categorias.py y que una prueba compara.
--
-- Tres restricciones. ck_mejora_borrador_pi_categorias y ck_mejora_declaracion_pi_categorias exigen las dos listas
-- canónicas. ck_mejora_declaracion_pi_clasificacion exige que una declaración traiga las dos listas llenas o las dos
-- vacías, porque un PI a medias no es una clasificación. El borrador admite una sola lista llena y texto sin categoría,
-- porque es parcial (J-117). La exigencia de clasificar con al menos una categoría la aplica la ruta 16 con la variable
-- EXIGIR_CLASIFICACION, y no la base, para que una declaración anterior y la de un cliente anterior sigan siendo válidas.
--
-- Los CHECK llaman a la función con los permisos de quien escribe la fila, así que el rol de la aplicación necesita
-- EXECUTE. crear_roles_lectura.sql ejecuta ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC,
-- pero esa orden no quita el EXECUTE que PUBLIC recibe por defecto sobre una función nueva, porque los privilegios por
-- omisión de un esquema solo se suman a los globales. Por eso hoy abet_app ya ejecuta la función por PUBLIC, y la concesión
-- explícita del bloque DO final (si el rol existe) y la de db/plataforma/neon/crear_rol_app.sql, que además la comprueba en
-- cada corrida, son una defensa por si un administrador revoca ese EXECUTE a PUBLIC. Sin ellas y con esa revocación, cada
-- INSERT y UPDATE de las dos tablas fallaría con el SQLSTATE 42501.
-- Los permisos por columna de abet_app sobre las dos listas nuevas también los da crear_rol_app.sql.

CREATE FUNCTION abet.categorias_canonicas(lista text[]) RETURNS boolean
    LANGUAGE sql IMMUTABLE PARALLEL SAFE
    AS $$
        -- La lista es canónica si es igual a lo que queda del catálogo, en su orden, al quedarse con sus códigos. Un código
        -- ajeno, un repetido, un nulo o un desorden hacen que las dos listas difieran.
        SELECT lista IS NOT NULL
               AND lista = ARRAY(SELECT codigo
                                 FROM unnest(ARRAY['CONTENIDO', 'METODOLOGIA', 'ALUMNOS', 'ARTICULACION_CURRICULAR'])
                                      WITH ORDINALITY AS catalogo (codigo, orden)
                                 WHERE codigo = ANY (lista)
                                 ORDER BY orden)
    $$;
COMMENT ON FUNCTION abet.categorias_canonicas(text[]) IS 'Verdadero si la lista trae solo códigos del catálogo de categorías (CONTENIDO, METODOLOGIA, ALUMNOS, ARTICULACION_CURRICULAR), sin repetir y en ese orden. La lista vacía es canónica (spec 017, US-143).';

ALTER TABLE abet.mejora_borrador_pi
    ADD COLUMN categorias_causa  text[] NOT NULL DEFAULT '{}',
    ADD COLUMN categorias_accion text[] NOT NULL DEFAULT '{}',
    ADD CONSTRAINT ck_mejora_borrador_pi_categorias CHECK (
        abet.categorias_canonicas(categorias_causa) AND abet.categorias_canonicas(categorias_accion));
COMMENT ON COLUMN abet.mejora_borrador_pi.categorias_causa IS 'Categorías de la causa del PI, en el orden del catálogo y sin repetir. Vacía mientras el profesor no clasifica (spec 017).';
COMMENT ON COLUMN abet.mejora_borrador_pi.categorias_accion IS 'Categorías de la acción del PI, en el orden del catálogo y sin repetir. Vacía mientras el profesor no clasifica (spec 017).';

ALTER TABLE abet.mejora_declaracion_pi
    ADD COLUMN categorias_causa  text[] NOT NULL DEFAULT '{}',
    ADD COLUMN categorias_accion text[] NOT NULL DEFAULT '{}',
    ADD CONSTRAINT ck_mejora_declaracion_pi_categorias CHECK (
        abet.categorias_canonicas(categorias_causa) AND abet.categorias_canonicas(categorias_accion)),
    -- Las dos listas llenas o las dos vacías. Una fila anterior a V1_17 trae las dos vacías, y por eso cumple.
    ADD CONSTRAINT ck_mejora_declaracion_pi_clasificacion CHECK (
        (cardinality(categorias_causa) = 0) = (cardinality(categorias_accion) = 0));
COMMENT ON COLUMN abet.mejora_declaracion_pi.categorias_causa IS 'Categorías de la causa declarada, en el orden del catálogo. Vacía en toda declaración «sin clasificar», sea anterior a V1_17 o hecha con EXIGIR_CLASIFICACION en 0 (spec 017).';
COMMENT ON COLUMN abet.mejora_declaracion_pi.categorias_accion IS 'Categorías de la acción declarada, en el orden del catálogo. Vacía igual que categorias_causa, y llena solo si ella lo está (ck_mejora_declaracion_pi_clasificacion).';

-- El rol de la aplicación ejecuta la función en cada INSERT y UPDATE. En Neon el rol se llama abet_app, y en una base sin
-- ese rol (la de un clúster de pruebas, donde el rol lleva otro nombre) la concesión la hace crear_rol_app.sql.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'abet_app') THEN
        GRANT EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) TO abet_app;
    END IF;
END
$$;
