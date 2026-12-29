-- Consultas de control Q01 a Q14, Q16 y Q17 desde la spec 005, Q18 a Q21 desde la spec 008, Q22 desde la spec 016, Q23 desde la spec 017, Q24 desde la spec 018 Q26 desde la spec 022, Q27 desde la spec 027, Q28 desde la spec 025 y Q29 y Q30 desde la spec 028 para la base de
-- Neon (US-01, FR-001, SC-002, T027, FR-018 de la spec 005, FR-021 de la spec 008, FR-018 y FR-023 de la spec 016, FR-057 de la spec 017, FR-077 de la spec 018 y FR-158 de la spec 022). Son copia literal de las de db/pruebas/pruebas.sql, escritas como consultas sueltas, y
-- db/pruebas/correr_pruebas.sh comprueba que no se aparten de ellas. Cada consulta debe devolver 0 filas.
-- Se corre con el usuario abet_respaldo, de solo lectura, y la conexión directa, en cada rama de Neon.
--
--   psql "host=$NEON_HOST dbname=$NEON_DB user=abet_respaldo sslmode=verify-full sslrootcert=system" \
--        -f db/plataforma/neon/controles_neon.sql
--
-- La sesión pasa a solo lectura antes de la primera consulta, así que el script no escribe aunque lo corra el dueño
-- de la base. Q16 y Q17 leen las tablas de V1_15 y corren solo si la base ya las tiene, así que el archivo sigue
-- sirviendo en una rama anterior a V1_15. Q22 lista las cuentas activas de example.invalid solo si la base lleva la marca abet.entorno=production, así que en develop
-- no avisa. Q23 lee las listas de categorías de V1_17 y corre solo si la base ya tiene abet.categorias_canonicas, así que en una base de V1_15
-- o V1_16 se omite sin error. Q23 llama a abet.categorias_canonicas, que abet_respaldo ejecuta por el EXECUTE que PUBLIC
-- conserva en Neon; si alguien lo revoca, el archivo se detiene con permiso denegado y la salida 3 hasta que abet_respaldo
-- reciba la concesión (revisión del 2026-12-09). Q24 lee la tabla de enlaces de activación de V1_18 y corre solo si la base ya la tiene, así que en una base de V1_17
-- o anterior se omite sin error. Q24 devuelve el usuario_id y el motivo, nunca un correo ni un hash. Q25 es informativa, como Q15 de pruebas.sql: cuenta
-- las contraseñas de personas reales que ningún enlace reemplazó, no entra en la suma de ceros y corre con Q24. Q26 lee las cinco tablas del análisis del curso de V1_19 y corre solo si la base
-- ya las tiene, así que en una base de V1_18 o anterior se omite sin error («Q26 espera a V1_19»). Q26 devuelve la tabla, el periodo_id, el asignatura_id y un motivo (R18_DECLARACION_SIN_FOTO,
-- R18_TEXTO_CON_CODIGO), nunca el texto de una causa ni de una acción. Q27 lee las cuatro tablas de los trabajos de los alumnos de V1_23 y corre solo si la base ya las tiene, así que en una base de V1_22 o anterior se omite sin error
-- («Q27 espera a V1_23»). Q27 devuelve la tabla, un identificador interno y un motivo (REVISION_EVALUADOS_DISTINTOS, REVISION_DE_CARGA_NO_PUBLICADA, REVISION_SIN_CUENTA_DE_PIEZA,
-- COLUMNA_DE_ALUMNO), nunca un código de alumno. Q28 lee el registro de descargas de V1_24 y corre solo si la base ya lo tiene, así que en una base de V1_23 o anterior se omite sin error
-- («Q28 espera a V1_24»). Q28 devuelve la tabla, el identificador interno de la descarga y un motivo (DESCARGA_SIN_SU_DECLARACION), nunca un dato de estudiante. Q29 lee los
-- recordatorios de V1_25 y corre solo si la base ya los tiene («Q29 espera a V1_25»). Q29 devuelve la tabla, el recordatorio_id y un motivo (RECORDATORIO_SIN_DESTINATARIO,
-- RECORDATORIO_A_QUIEN_LO_ENVIA, LEIDO_ANTES_DEL_ENVIO), y un relevo de personas no la mueve de 0. Q30 lee los
-- mensajes de V1_26 y corre solo si la base ya los tiene («Q30 espera a V1_26»). Q30 devuelve la tabla, el mensaje_id y un motivo (MENSAJE_CON_CODIGO_O_CORREO,
-- LADO_CONTRADICE_AL_AUTOR), nunca el texto, y un relevo tampoco la mueve de 0. Al final informa si las veintiocho consultas
-- de ceros devuelven 0 filas, con Q22, Q23, Q24 y Q26 a Q30 en la suma. El texto del RESULTADO nombra Q01 a Q14, Q16 a Q24 y Q26 a Q30 desde V1_26, Q01 a Q14, Q16 a Q24 y Q26 a Q29 desde V1_25, Q01 a Q14, Q16 a Q24 y Q26 a Q28 desde V1_24, Q01 a Q14, Q16 a Q24, Q26 y Q27 desde V1_23, Q01 a Q14, Q16 a Q24 y Q26 desde V1_19, Q01 a Q14 y Q16 a Q24 con V1_18 pero sin V1_19,
-- Q01 a Q14 y Q16 a Q23 con V1_17 pero sin V1_18, y Q01 a Q14 y Q16 a Q21 en una base de V1_15 o V1_16 (Q22 no se nombró desde su llegada);
-- si alguna devuelve filas, termina con
-- error para que la terminal o la integración continua (continuous integration, CI) lo noten. Las filas que muestra
-- una consulta con falla son identificadores internos y nombres de columnas, nunca códigos ni nombres de estudiantes.

\set ON_ERROR_STOP 1
SET default_transaction_read_only = on;
SHOW default_transaction_read_only;

\echo 'Q01. Filas leídas distintas de las filas de datos del archivo (C1).'
 SELECT c.carga_id FROM abet.carga c JOIN abet.archivo_origen ao ON ao.archivo_id = c.archivo_id
 WHERE c.estado IN ('PUBLICADA', 'REEMPLAZADA') AND c.filas_leidas <> ao.filas_de_datos;
\set q01 :ROW_COUNT

\echo 'Q02. Columna con menos o más mediciones que filas aceptadas (C1; un rechazo descarta la fila completa).'
 SELECT cc.carga_columna_id FROM abet.carga_columna cc JOIN abet.carga c ON c.carga_id = cc.carga_id
 LEFT JOIN abet.medicion m ON m.carga_columna_id = cc.carga_columna_id
 WHERE c.estado IN ('PUBLICADA', 'REEMPLAZADA')
 GROUP BY cc.carga_columna_id, c.filas_aceptadas HAVING count(m.medicion_id) <> c.filas_aceptadas;
\set q02 :ROW_COUNT

\echo 'Q03. Filas rechazadas sin su registro de rechazo.'
 SELECT c.carga_id FROM abet.carga c
 LEFT JOIN abet.rechazo_fila r ON r.carga_id = c.carga_id AND r.efecto = 'RECHAZA_FILA'
 GROUP BY c.carga_id, c.filas_rechazadas HAVING count(DISTINCT r.fila_origen) <> c.filas_rechazadas;
\set q03 :ROW_COUNT

\echo 'Q04. Columnas con nombres de personas o datos de contacto (privacidad).'
 SELECT table_name, column_name FROM information_schema.columns
 WHERE table_schema = 'abet'
   AND (column_name ~ '(apellido|first_name|last_name|correo|email|telefono|dni)'
        OR (table_name IN ('estudiante', 'medicion', 'carga', 'rechazo_fila', 'carga_columna') AND column_name LIKE '%nombre%'));
\set q04 :ROW_COUNT

\echo 'Q05. Asignatura con planes de dos versiones de catálogo de la misma carrera en el mismo periodo (H26).'
 SELECT pm.periodo_id, pm.asignatura_id, pm.carrera_id FROM abet.plan_medicion pm
 GROUP BY pm.periodo_id, pm.asignatura_id, pm.carrera_id HAVING count(DISTINCT pm.catalogo_version_id) > 1;
\set q05 :ROW_COUNT

\echo 'Q06. Carga PUBLICADA o REEMPLAZADA sin columnas reconocidas.'
 SELECT c.carga_id FROM abet.carga c
 WHERE c.estado IN ('PUBLICADA', 'REEMPLAZADA')
   AND NOT EXISTS (SELECT 1 FROM abet.carga_columna cc WHERE cc.carga_id = c.carga_id);
\set q06 :ROW_COUNT

\echo 'Q07. Carga publicada que dice reemplazar a otra que no está REEMPLAZADA (H57).'
 SELECT c.carga_id FROM abet.carga c JOIN abet.carga ant ON ant.carga_id = c.reemplaza_carga_id
 WHERE c.estado IN ('PUBLICADA', 'REEMPLAZADA') AND ant.estado <> 'REEMPLAZADA';
\set q07 :ROW_COUNT

\echo 'Q08. Estudiante y PI en cargas publicadas de dos secciones del mismo curso y periodo.'
 SELECT m.estudiante_id, m.pi_id, s.periodo_id, s.asignatura_id
 FROM abet.medicion m JOIN abet.carga c ON c.carga_id = m.carga_id JOIN abet.seccion s ON s.seccion_id = c.seccion_id
 WHERE c.estado = 'PUBLICADA'
 GROUP BY m.estudiante_id, m.pi_id, s.periodo_id, s.asignatura_id HAVING count(DISTINCT s.seccion_id) > 1;
\set q08 :ROW_COUNT

\echo 'Q09. Parámetro CONVERSION_NIVEL_0_1 DEFINIDO sin sus 4 niveles.'
 SELECT pv.conjunto_reglas_id FROM abet.parametro_valor pv
 LEFT JOIN abet.conversion_nivel_0_1 cn ON cn.conjunto_reglas_id = pv.conjunto_reglas_id
 WHERE pv.clave = 'CONVERSION_NIVEL_0_1' AND pv.estado = 'DEFINIDO'
 GROUP BY pv.conjunto_reglas_id HAVING count(cn.nivel_original) <> 4;
\set q09 :ROW_COUNT

\echo 'Q10. Cargas publicadas del mismo curso, periodo y carrera con conjuntos de reglas distintos.'
 SELECT s.periodo_id, s.asignatura_id, c.carrera_id
 FROM abet.carga c JOIN abet.seccion s ON s.seccion_id = c.seccion_id
 WHERE c.estado = 'PUBLICADA'
 GROUP BY s.periodo_id, s.asignatura_id, c.carrera_id HAVING count(DISTINCT c.conjunto_reglas_id) > 1;
\set q10 :ROW_COUNT

\echo 'Q11. Conjunto de reglas APROBADO con algún parámetro sin DEFINIR, salvo CONVERSION_NIVEL_0_1, que el programa no lee.'
 SELECT cr.conjunto_reglas_id, p.clave
 FROM abet.conjunto_reglas cr CROSS JOIN abet.parametro p
 LEFT JOIN abet.parametro_valor pv ON pv.conjunto_reglas_id = cr.conjunto_reglas_id AND pv.clave = p.clave
 WHERE cr.estado = 'APROBADO' AND pv.estado IS DISTINCT FROM 'DEFINIDO' AND p.clave <> 'CONVERSION_NIVEL_0_1';
\set q11 :ROW_COUNT

\echo 'Q12. Fila aceptada fuera del rango de filas de datos del archivo.'
 SELECT f.carga_id, f.fila_origen FROM abet.carga_fila f JOIN abet.carga c ON c.carga_id = f.carga_id
 WHERE f.fila_origen > c.filas_de_datos + 1;
\set q12 :ROW_COUNT

\echo 'Q13. Carga PUBLICADA o REEMPLAZADA con filas aceptadas distintas de sus filas registradas.'
 SELECT c.carga_id FROM abet.carga c LEFT JOIN abet.carga_fila f ON f.carga_id = c.carga_id
 WHERE c.estado IN ('PUBLICADA', 'REEMPLAZADA')
 GROUP BY c.carga_id, c.filas_aceptadas HAVING count(f.fila_origen) <> c.filas_aceptadas;
\set q13 :ROW_COUNT

\echo 'Q14. Carga REEMPLAZADA sin ninguna carga que la reemplace (H57).'
 SELECT a.carga_id FROM abet.carga a
 WHERE a.estado = 'REEMPLAZADA' AND NOT EXISTS (SELECT 1 FROM abet.carga n WHERE n.reemplaza_carga_id = a.carga_id);
\set q14 :ROW_COUNT

SELECT to_regclass('abet.mejora_borrador') IS NOT NULL AS con_v1_15 \gset
\if :con_v1_15
\echo 'Q16. Causa o acción del análisis por indicador con un código de 8 dígitos o un correo (spec 005).'
 SELECT 'mejora_borrador_pi' AS tabla, b.carga_id, b.pi_id FROM abet.mejora_borrador_pi b
 WHERE b.causa ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
    OR b.accion ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
 UNION ALL
 SELECT 'mejora_declaracion_pi', d.declaracion_id, d.pi_id FROM abet.mejora_declaracion_pi d
 WHERE d.causa ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
    OR d.accion ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+';
\set q16 :ROW_COUNT

\echo 'Q17. Declaración vigente de una carga PUBLICADA sin la fila de un PI con calificados (spec 005).'
 SELECT d.carga_id, p.codigo AS pi FROM abet.mejora_declaracion d
 JOIN abet.carga c ON c.carga_id = d.carga_id AND c.estado = 'PUBLICADA'
 JOIN abet.carga_columna cc ON cc.carga_id = d.carga_id JOIN abet.pi p ON p.pi_id = cc.pi_id
 WHERE d.declaracion_id = (SELECT max(v.declaracion_id) FROM abet.mejora_declaracion v WHERE v.carga_id = d.carga_id)
   AND EXISTS (SELECT 1 FROM abet.medicion m WHERE m.carga_columna_id = cc.carga_columna_id AND m.estado_evidencia = 'CALIFICADO')
   AND NOT EXISTS (SELECT 1 FROM abet.mejora_declaracion_pi dp WHERE dp.declaracion_id = d.declaracion_id AND dp.pi_id = cc.pi_id);
\set q17 :ROW_COUNT
\else
\echo 'Q16 y Q17 esperan a V1_15 (spec 005), que esta base todavía no tiene.'
\set q16 0
\set q17 0
\endif

\echo 'Q18. Curso con plan de medición de dos carreras en el mismo periodo (spec 008).'
 SELECT a.codigo AS asignatura, pe.codigo AS periodo FROM abet.plan_medicion pm
 JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id
 GROUP BY a.codigo, pe.codigo HAVING count(DISTINCT pm.carrera_id) > 1;
\set q18 :ROW_COUNT

\echo 'Q19. Carrera con plan de medición sin conjunto de reglas (spec 008).'
 SELECT DISTINCT c.codigo AS carrera, pe.codigo AS periodo FROM abet.plan_medicion pm
 JOIN abet.carrera c ON c.carrera_id = pm.carrera_id JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id
 WHERE NOT EXISTS (SELECT 1 FROM abet.conjunto_reglas cr WHERE cr.carrera_id = pm.carrera_id);
\set q19 :ROW_COUNT

\echo 'Q20. Cuenta COORDINADOR activa sin alcance o con una fila de acceso.docente_seccion fuera de su alcance (spec 008 y spec 016).'
 SELECT u.usuario_id, u.rol FROM acceso.usuario_autorizado u
 WHERE u.rol = 'COORDINADOR' AND u.activo
   AND (NOT EXISTS (SELECT 1 FROM acceso.coordinacion_alcance ca WHERE ca.usuario_id = u.usuario_id)
        OR EXISTS (SELECT 1 FROM acceso.docente_seccion d JOIN abet.seccion s ON s.seccion_id = d.seccion_id
                   WHERE d.usuario_id = u.usuario_id
                     AND NOT EXISTS (SELECT 1 FROM acceso.coordinacion_alcance ca
                                     WHERE ca.usuario_id = u.usuario_id
                                       AND ((ca.asignatura_id = s.asignatura_id AND ca.periodo_id = s.periodo_id)
                                            OR EXISTS (SELECT 1 FROM abet.catalogo_vigencia v
                                                       JOIN abet.plan_estudios pl ON pl.catalogo_version_id = v.catalogo_version_id
                                                       WHERE v.carrera_id = ca.carrera_id AND v.periodo_id = s.periodo_id
                                                         AND pl.asignatura_id = s.asignatura_id)))));
\set q20 :ROW_COUNT

\echo 'Q21. Sección cuyo curso de Blackboard no declara su periodo, su asignatura y su número (spec 008).'
 SELECT s.seccion_id, s.numero, a.codigo AS asignatura, pe.codigo AS periodo FROM abet.seccion s
 JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id
 WHERE s.curso_blackboard IS NOT NULL
   AND s.curso_blackboard !~ ('(^|_)' || pe.anio || pe.ciclo || '_' || a.codigo || '_' || s.numero || '$');
\set q21 :ROW_COUNT

\echo 'Q22. Cuenta de example.invalid activa en una base con la marca abet.entorno=production (spec 016).'
 SELECT u.usuario_id FROM acceso.usuario_autorizado u
 WHERE u.activo AND u.correo ~ '@example[.]invalid$'
   AND (SELECT shobj_description(d.oid, 'pg_database') FROM pg_database d WHERE d.datname = current_database())
       = 'abet.entorno=production';
\set q22 :ROW_COUNT

SELECT to_regprocedure('abet.categorias_canonicas(text[])') IS NOT NULL AS con_v1_17 \gset
\if :con_v1_17
\echo 'Q23. Listas de categorías que no son canónicas o declaración con una sola lista llena (spec 017).'
 SELECT 'mejora_borrador_pi' AS tabla, b.carga_id, b.pi_id FROM abet.mejora_borrador_pi b
 WHERE abet.categorias_canonicas(b.categorias_causa) IS NOT TRUE
    OR abet.categorias_canonicas(b.categorias_accion) IS NOT TRUE
 UNION ALL
 SELECT 'mejora_declaracion_pi', d.declaracion_id, d.pi_id FROM abet.mejora_declaracion_pi d
 WHERE abet.categorias_canonicas(d.categorias_causa) IS NOT TRUE
    OR abet.categorias_canonicas(d.categorias_accion) IS NOT TRUE
    OR (cardinality(d.categorias_causa) = 0) <> (cardinality(d.categorias_accion) = 0);
\set q23 :ROW_COUNT
\else
\echo 'Q23 espera a V1_17 (spec 017), que esta base todavía no tiene.'
\set q23 0
\endif

SELECT to_regclass('acceso.enlace_activacion') IS NOT NULL AS con_v1_18 \gset
\if :con_v1_18
\echo 'Q24. Enlace de activación pendiente y vigente de una cuenta dada de baja, o usado sin que la cuenta tenga credencial (spec 018).'
 SELECT e.usuario_id, 'ENLACE_PENDIENTE_DE_CUENTA_DE_BAJA' AS motivo
 FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u ON u.usuario_id = e.usuario_id
 WHERE e.usado_en IS NULL AND e.anulado_en IS NULL AND e.expira_en > clock_timestamp() AND NOT u.activo
 UNION ALL
 SELECT e.usuario_id, 'ENLACE_USADO_SIN_CREDENCIAL'
 FROM acceso.enlace_activacion e
 WHERE e.usado_en IS NOT NULL AND NOT EXISTS (SELECT 1 FROM acceso.credencial c WHERE c.usuario_id = e.usuario_id);
\set q24 :ROW_COUNT
\echo 'Q25. Informativa: contraseñas de personas reales que ningún enlace reemplazó (spec 018). No entra en la suma de ceros.'
 SELECT count(*) AS contrasenas_reales_sin_enlace
 FROM acceso.usuario_autorizado u JOIN acceso.credencial c ON c.usuario_id = u.usuario_id
 WHERE u.activo AND u.correo !~ '@example[.]invalid$'
   AND NOT EXISTS (SELECT 1 FROM acceso.enlace_activacion e WHERE e.usuario_id = u.usuario_id AND e.usado_en >= c.actualizado_en);
\else
\echo 'Q24 espera a V1_18 (spec 018), que esta base todavía no tiene.'
\set q24 0
\endif

SELECT to_regclass('abet.r18_declaracion') IS NOT NULL AS con_v1_19 \gset
\if :con_v1_19
\echo 'Q26. Fila del análisis del curso que la aplicación nunca deja: declaración sin la foto de sus secciones o con la de una sola, o texto con un código o un correo (spec 022).'
 SELECT 'r18_declaracion' AS tabla, d.periodo_id, d.asignatura_id, 'R18_DECLARACION_SIN_FOTO' AS motivo
 FROM abet.r18_declaracion d
 WHERE NOT EXISTS (SELECT 1 FROM abet.r18_declaracion_seccion s WHERE s.declaracion_id = d.declaracion_id)
 UNION ALL
 SELECT 'r18_borrador_pi', b.periodo_id, b.asignatura_id, 'R18_TEXTO_CON_CODIGO'
 FROM abet.r18_borrador_pi b
 WHERE b.causa ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
    OR b.accion ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
 UNION ALL
 SELECT 'r18_declaracion_pi', p.periodo_id, p.asignatura_id, 'R18_TEXTO_CON_CODIGO'
 FROM abet.r18_declaracion_pi p
 WHERE p.causa ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
    OR p.accion ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+';
\set q26 :ROW_COUNT
\else
\echo 'Q26 espera a V1_19 (spec 022), que esta base todavía no tiene.'
\set q26 0
\endif

SELECT to_regclass('abet.revision_trabajos') IS NOT NULL AS con_v1_23 \gset
\if :con_v1_23
\echo 'Q27. Revisión de trabajos de los alumnos imposible: evaluados que no son los de su carga, carga que no está publicada ni reemplazada, pieza sin su cuenta, o columna de alumno, de grupo, de nombre o de correo en las cuatro tablas (spec 027).'
 SELECT 'revision_trabajos' AS tabla, r.revision_id AS id, 'REVISION_EVALUADOS_DISTINTOS' AS motivo
 FROM abet.revision_trabajos r
 WHERE r.evaluados <> (SELECT count(DISTINCT m.estudiante_id) FROM abet.medicion m
                       WHERE m.carga_id = r.carga_id AND m.estado_evidencia = 'CALIFICADO')
 UNION ALL
 SELECT 'revision_trabajos', r.revision_id, 'REVISION_DE_CARGA_NO_PUBLICADA'
 FROM abet.revision_trabajos r JOIN abet.carga c ON c.carga_id = r.carga_id
 WHERE c.estado NOT IN ('PUBLICADA', 'REEMPLAZADA')
 UNION ALL
 SELECT 'revision_trabajos', r.revision_id, 'REVISION_SIN_CUENTA_DE_PIEZA'
 FROM abet.revision_trabajos r JOIN abet.pieza_plantilla pp ON pp.plantilla_id = r.plantilla_id
 WHERE NOT EXISTS (SELECT 1 FROM abet.revision_trabajos_pieza rp WHERE rp.revision_id = r.revision_id AND rp.orden = pp.orden)
 UNION ALL
 SELECT c.relname::text, a.attnum::integer, 'COLUMNA_DE_ALUMNO'
 FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'abet'
   AND c.relname IN ('plantilla_trabajos', 'pieza_plantilla', 'revision_trabajos', 'revision_trabajos_pieza')
   AND a.attnum > 0 AND NOT a.attisdropped AND a.attname ~ '(estudiante|alumno|codigo|grupo|nombre|correo|archivo|huella)';
\set q27 :ROW_COUNT
\else
\echo 'Q27 espera a V1_23 (spec 027), que esta base todavía no tiene.'
\set q27 0
\endif

SELECT to_regclass('abet.descarga') IS NOT NULL AS con_v1_24 \gset
\if :con_v1_24
\echo 'Q28. descarga cuyo documento no apunta a una sola declaración de su tipo: un R17 sin declaración del R-17 o con una del R-18, un R18 sin declaración del R-18 o con una del R-17, o un documento que no es R17 ni R18 (spec 025).'
 SELECT 'descarga' AS tabla, d.descarga_id AS id, 'DESCARGA_SIN_SU_DECLARACION' AS motivo
 FROM abet.descarga d
 WHERE d.documento NOT IN ('R17', 'R18')
    OR (d.documento = 'R17' AND (d.declaracion_r17_id IS NULL OR d.declaracion_r18_id IS NOT NULL))
    OR (d.documento = 'R18' AND (d.declaracion_r18_id IS NULL OR d.declaracion_r17_id IS NOT NULL));
\set q28 :ROW_COUNT
\else
\echo 'Q28 espera a V1_24 (spec 025), que esta base todavía no tiene.'
\set q28 0
\endif

SELECT to_regclass('abet.recordatorio') IS NOT NULL AS con_v1_25 \gset
\if :con_v1_25
\echo 'Q29. recordatorio sin destinatarios, con quien lo envía de destinatario o leído antes de su envío (spec 028).'
 SELECT 'recordatorio' AS tabla, r.recordatorio_id AS id, 'RECORDATORIO_SIN_DESTINATARIO' AS motivo
 FROM abet.recordatorio r
 WHERE NOT EXISTS (SELECT 1 FROM abet.recordatorio_destinatario d WHERE d.recordatorio_id = r.recordatorio_id)
 UNION ALL
 SELECT 'recordatorio_destinatario', r.recordatorio_id, 'RECORDATORIO_A_QUIEN_LO_ENVIA'
 FROM abet.recordatorio r JOIN abet.recordatorio_destinatario d USING (recordatorio_id)
 WHERE d.usuario_id = r.enviado_por
 UNION ALL
 SELECT 'recordatorio_destinatario', r.recordatorio_id, 'LEIDO_ANTES_DEL_ENVIO'
 FROM abet.recordatorio r JOIN abet.recordatorio_destinatario d USING (recordatorio_id)
 WHERE d.leido_en < r.enviado_en;
\set q29 :ROW_COUNT
\else
\echo 'Q29 espera a V1_25 (spec 028), que esta base todavía no tiene.'
\set q29 0
\endif

SELECT to_regclass('acceso.mensaje') IS NOT NULL AS con_v1_26 \gset
\if :con_v1_26
SELECT EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = 'acceso.conversacion'::regclass
               AND attname = 'carrera_id' AND NOT attisdropped) AS con_v1_27 \gset
\if :con_v1_27
\echo 'Q30. mensaje con 8 cifras seguidas o forma de correo, o con un lado que contradice a su autor (spec 028).'
 SELECT 'mensaje' AS tabla, m.mensaje_id AS id, 'MENSAJE_CON_CODIGO_O_CORREO' AS motivo
 FROM acceso.mensaje m
 WHERE m.texto ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
 UNION ALL
 SELECT 'mensaje', m.mensaje_id, 'LADO_CONTRADICE_AL_AUTOR'
 FROM acceso.mensaje m JOIN acceso.conversacion c USING (conversacion_id)
 WHERE c.profesor_id IS NOT NULL AND m.lado <> 'CARRERA'
   AND (m.lado = 'PROFESOR') <> (m.autor_id = c.profesor_id)
 UNION ALL
 SELECT 'mensaje', m.mensaje_id, 'LADO_NO_ES_DE_LA_CONVERSACION'
 FROM acceso.mensaje m JOIN acceso.conversacion c USING (conversacion_id)
 WHERE (c.carrera_id IS NOT NULL AND m.lado = 'PROFESOR')
    OR (c.profesor_id IS NOT NULL AND m.lado = 'CARRERA');
\set q30 :ROW_COUNT
\else
\echo 'Q30 (V1_26). mensaje con 8 cifras seguidas o forma de correo, o con un lado que contradice a su autor (spec 028).'
 SELECT 'mensaje' AS tabla, m.mensaje_id AS id, 'MENSAJE_CON_CODIGO_O_CORREO' AS motivo
 FROM acceso.mensaje m
 WHERE m.texto ~ '(^|[^0-9])[0-9]{8}([^0-9]|$)|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+'
 UNION ALL
 SELECT 'mensaje', m.mensaje_id, 'LADO_CONTRADICE_AL_AUTOR'
 FROM acceso.mensaje m JOIN acceso.conversacion c USING (conversacion_id)
 WHERE (m.lado = 'PROFESOR') <> (m.autor_id = c.profesor_id);
\set q30 :ROW_COUNT
\endif
\else
\echo 'Q30 espera a V1_26 (spec 028), que esta base todavía no tiene.'
\set q30 0
\endif

SELECT (:q01 + :q02 + :q03 + :q04 + :q05 + :q06 + :q07 + :q08 + :q09 + :q10 + :q11 + :q12 + :q13 + :q14 + :q16 + :q17 + :q18 + :q19 + :q20 + :q21 + :q22 + :q23 + :q24 + :q26 + :q27 + :q28 + :q29 + :q30) = 0
       AS controles_en_cero \gset
\if :controles_en_cero
    \if :con_v1_26
        \echo 'RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q30 devuelven 0 filas.'
    \elif :con_v1_25
        \echo 'RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q29 devuelven 0 filas.'
    \elif :con_v1_24
        \echo 'RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q28 devuelven 0 filas.'
    \elif :con_v1_23
        \echo 'RESULTADO: Q01 a Q14, Q16 a Q24, Q26 y Q27 devuelven 0 filas.'
    \elif :con_v1_19
        \echo 'RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 devuelven 0 filas.'
    \elif :con_v1_18
        \echo 'RESULTADO: Q01 a Q14 y Q16 a Q24 devuelven 0 filas.'
    \elif :con_v1_17
        \echo 'RESULTADO: Q01 a Q14 y Q16 a Q23 devuelven 0 filas.'
    \elif :con_v1_15
        \echo 'RESULTADO: Q01 a Q14 y Q16 a Q21 devuelven 0 filas.'
    \else
        \echo 'RESULTADO: Q01 a Q14 y Q18 a Q21 devuelven 0 filas.'
    \endif
\else
    \echo 'RESULTADO: al menos una consulta de control devuelve filas, con el detalle en su bloque de arriba.'
    DO $$ BEGIN RAISE EXCEPTION 'Consultas de control con filas'; END $$;
\endif
