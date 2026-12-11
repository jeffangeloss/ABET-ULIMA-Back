-- V1_20  Notas completas: la lista de motivos de rechazo gana NIVEL_VACIO y TRATO_SIN_EVIDENCIA admite NO_SE_ADMITE (solo DDL,
-- spec 023, US-296, FR-198, AD-360, AD-368).
--
-- Con TRATO_SIN_EVIDENCIA en NO_SE_ADMITE, el programa de carga rechaza la fila entera de una celda de PI vacía con el motivo
-- NIVEL_VACIO y el efecto RECHAZA_FILA, como «Needs Grading». Sin esta migración, el INSERT del rechazo viola
-- ck_rechazo_fila_motivo (lista de V1_10) y el guion db/datos/regla_3_notas_completas.sql viola ck_parametro_valor_trato (lista
-- de V1_05). Esta migración no inserta, actualiza ni borra datos: las cargas publicadas conservan sus mediciones y su conjunto
-- de reglas, y el valor de la regla 3 lo fija el guion de db/datos/, que corre aparte.
--
-- V1_19 es de la spec 022 (análisis del curso). db/flyway.toml fija outOfOrder = false, así que una base que ya está en V1_20 no
-- admite después V1_19, y la migración de cada rama de Neon empieza por comprobar que V1_19 esté aplicada (T461 de la 023).

-- La lista de motivos de V1_10 más NIVEL_VACIO.
ALTER TABLE abet.rechazo_fila
    DROP CONSTRAINT ck_rechazo_fila_motivo,
    ADD CONSTRAINT ck_rechazo_fila_motivo CHECK (motivo IN (
        'CODIGO_VACIO', 'CODIGO_INVALIDO', 'CODIGO_DUPLICADO', 'NIVEL_FUERA_DE_ESCALA', 'NIVEL_NO_NUMERICO',
        'COLUMNA_PI_FUERA_DEL_PLAN', 'PI_DEL_PLAN_AUSENTE', 'ARCHIVO_SIN_FILAS', 'SECCION_NO_COINCIDE',
        'PUNTAJE_MAXIMO_DISTINTO', 'COLUMNA_CODIGO_AUSENTE', 'PI_REPETIDO', 'PERIODO_NO_COINCIDE',
        'SECCION_SIN_DECLARAR', 'SIN_CALIFICACIONES', 'NIVEL_VACIO'));
COMMENT ON COLUMN abet.rechazo_fila.motivo IS 'Lista cerrada de motivos. El programa de carga usa RECHAZA_FILA con CODIGO_VACIO, CODIGO_INVALIDO, CODIGO_DUPLICADO, NIVEL_FUERA_DE_ESCALA, NIVEL_NO_NUMERICO y NIVEL_VACIO (V1_20, la celda de PI vacía con TRATO_SIN_EVIDENCIA en NO_SE_ADMITE); RECHAZA_CARGA con ARCHIVO_SIN_FILAS, PI_DEL_PLAN_AUSENTE, COLUMNA_CODIGO_AUSENTE, PI_REPETIDO, SECCION_NO_COINCIDE, PERIODO_NO_COINCIDE y SIN_CALIFICACIONES (V1_10); y AVISO con COLUMNA_PI_FUERA_DEL_PLAN, PUNTAJE_MAXIMO_DISTINTO y SECCION_SIN_DECLARAR. La base no ata el motivo al efecto.';

-- La regla de V1_05 con un tercer valor para TRATO_SIN_EVIDENCIA: NO_SE_ADMITE, que la carga lee como «la celda de PI vacía
-- rechaza la fila». Un parámetro PENDIENTE sigue sin valor (ck_parametro_valor_pendiente) y valor_numero sigue nulo.
ALTER TABLE abet.parametro_valor
    DROP CONSTRAINT ck_parametro_valor_trato,
    ADD CONSTRAINT ck_parametro_valor_trato CHECK (clave <> 'TRATO_SIN_EVIDENCIA' OR estado = 'PENDIENTE'
        OR (valor_numero IS NULL AND valor_texto IN ('CUENTA_COMO_NO_LOGRADO', 'SE_EXCLUYE_DEL_DENOMINADOR', 'NO_SE_ADMITE')));
COMMENT ON CONSTRAINT ck_parametro_valor_trato ON abet.parametro_valor IS 'TRATO_SIN_EVIDENCIA DEFINIDO lleva uno de tres valores de texto: CUENTA_COMO_NO_LOGRADO, SE_EXCLUYE_DEL_DENOMINADOR o NO_SE_ADMITE (V1_20, la celda de PI vacía rechaza la fila con NIVEL_VACIO). PENDIENTE no lleva valor.';
