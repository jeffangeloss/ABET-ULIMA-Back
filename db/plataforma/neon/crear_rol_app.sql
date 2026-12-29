-- Crea el rol de la aplicación con privilegio mínimo en la base de Neon (US-02, FR-004, J-02 y Principio VI).
-- Se corre a mano con el usuario dueño del proyecto de Neon y la conexión directa, después de V1_09, y se puede
-- repetir. Cada corrida deja los permisos del rol tal como los declara este archivo, en una sola transacción.
--
--   export APP_DB_CLAVE="$(openssl rand -hex 32)"    # se guarda en el gestor de claves
--   psql "host=$NEON_HOST dbname=$NEON_DB user=$NEON_DB_USER sslmode=verify-full sslrootcert=system" \
--        -v ON_ERROR_STOP=1 -f db/plataforma/neon/crear_rol_app.sql
--
-- La clave va en hexadecimal porque la aplicación la usa dentro de DATABASE_URL, donde una «/» de base64 corta la
-- cadena de conexión si no va codificada en porcentaje.
--
-- El nombre del rol llega en la variable de psql rol_app y vale abet_app si no se pasa. Las pruebas de db/pruebas/
-- usan -v rol_app=<nombre único> en cada corrida, porque los roles son del clúster y no de una base.
--
-- Permisos que deja el script.
--   abet     SELECT sobre organización, catálogo, plan de medición, reglas, registro de cargas y las dos vistas;
--            INSERT en archivo_origen, carga, carga_columna, carga_fila, estudiante, medicion y rechazo_fila;
--            UPDATE solo de estado, filas_leidas, filas_aceptadas, filas_rechazadas y terminada_en de carga.
--   acceso   SELECT de usuario_autorizado, credencial, docente_seccion, sesion, intento_fallido y, desde V1_14,
--            coordinacion_alcance; INSERT solo de sesion.usuario_id, sesion.hash_token e
--            intento_fallido.hash_cuenta, porque las fechas de una sesión y de un intento salen de los valores por
--            defecto de la base; UPDATE solo de sesion.expira_en, para el cierre de sesión.
--   mejora   desde V1_15 (spec 005, BR-MEJORA-12), SELECT de mejora_borrador, mejora_borrador_pi, mejora_declaracion
--            y mejora_declaracion_pi; INSERT de carga_id, version y actualizado_por y UPDATE de version,
--            actualizado_en y actualizado_por en mejora_borrador; INSERT de carga_id, pi_id, causa y accion y UPDATE
--            de causa y accion en mejora_borrador_pi; INSERT de tabla completa en las dos tablas de la declaración,
--            que el rol no corrige ni borra. Un PI vaciado en el borrador queda con causa y accion nulas por UPDATE.
--   clasificación  desde V1_17 (spec 017, US-143 y BR-MEJORA-17), INSERT y UPDATE de categorias_causa y categorias_accion
--            en mejora_borrador_pi, y EXECUTE de abet.categorias_canonicas(text[]), que los CHECK de las dos tablas llaman
--            con los permisos de quien escribe. La declaración no suma permisos de columna, porque su INSERT es de tabla
--            completa. crear_roles_lectura.sql revoca el EXECUTE por defecto del esquema abet, pero esa orden no quita el EXECUTE
--            que PUBLIC recibe sobre una función nueva, así que la concesión es una defensa por si un administrador lo revoca
--            a PUBLIC. Sin ella y con esa revocación, cada INSERT y UPDATE del borrador y de la declaración fallaría con el
--            SQLSTATE 42501.
--   análisis del curso  desde V1_19 (spec 022, US-262 y US-268, BR-R18-23), SELECT de r18_borrador, r18_borrador_pi, r18_declaracion,
--            r18_declaracion_pi y r18_declaracion_seccion; INSERT de periodo_id, asignatura_id, version y actualizado_por y UPDATE de
--            version, actualizado_en y actualizado_por en r18_borrador; INSERT de periodo_id, asignatura_id, pi_id, causa y accion y
--            UPDATE de causa y accion en r18_borrador_pi; INSERT de tabla completa en las tres tablas de la declaración, que el rol no
--            corrige ni borra. La identidad de r18_declaracion no pide permiso sobre su secuencia, como la de mejora_declaracion.
--   trabajos de los alumnos  desde V1_23 (spec 027, US-364 y US-365, FR-324), SELECT de plantilla_trabajos, pieza_plantilla,
--            revision_trabajos y revision_trabajos_pieza; INSERT por columnas, sin guardada_en ni los identificadores, solo en las dos
--            tablas de revisión. La aplicación no escribe plantillas, ni actualiza, ni borra, ni vacía ninguna de las cuatro.
--   registro de descargas  desde V1_24 (spec 025, US-335 y US-336, FR-302), SELECT de descarga; INSERT por columnas de usuario_id,
--            documento, declaracion_r17_id, declaracion_r18_id y so, sin descarga_id ni descargada_en, que ponen la identidad y now().
--            La aplicación no actualiza, ni borra, ni vacía la tabla.
--   avisos   desde V1_25 (spec 028, US-391, FR-354), SELECT de recordatorio, recordatorio_destinatario y fecha_limite_carrera; INSERT por
--            columnas, sin recordatorio_id ni las horas, que pone la base; UPDATE solo de recordatorio_destinatario.leido_en y de fecha,
--            fijada_por y fijada_en en fecha_limite_carrera. La aplicación no borra ni vacía ninguna de las tres.
--   mensajes desde V1_26 (spec 028, US-392, US-393 y US-398, FR-372), SELECT de acceso.conversacion, acceso.mensaje y
--            acceso.conversacion_lectura; INSERT por columnas, sin los identificadores ni las horas, que pone la base; UPDATE solo de
--            conversacion_lectura.hasta_mensaje_id. La aplicación no edita ni borra ningún mensaje.
--   activación  desde V1_18 (spec 018, US-160), EXECUTE de acceso.consultar_enlace(text) y acceso.activar_cuenta(text, text),
--            dos funciones SECURITY DEFINER del dueño que leen acceso.enlace_activacion y escriben acceso.credencial, que el rol
--            no lee ni escribe por su cuenta: sin SELECT, INSERT ni UPDATE sobre la tabla de enlaces y sin INSERT ni UPDATE sobre
--            la credencial. Son las únicas funciones del esquema acceso que el rol ejecuta, y PUBLIC no ejecuta ninguna función
--            SECURITY DEFINER de abet ni de acceso (V1_18 revoca ese EXECUTE y la comprobación final lo exige).
-- El rol no tiene DELETE ni TRUNCATE en ninguna tabla, tampoco en las cuatro de V1_15, las cinco de V1_19, las cuatro de V1_23, la de V1_24, las tres de V1_25 ni las tres de V1_26, no escribe conjunto_reglas, parametro_valor, catalogo_*,
-- plan_medicion, seccion, usuario_autorizado, credencial, docente_seccion ni coordinacion_alcance, y no cambia
-- conjunto_reglas_id, subida_por, archivo_id, seccion_id ni reemplaza_carga_id de una carga. Para T083 lee las columnas
-- de codigo_acceso, inserta usuario_id y hash_codigo, y actualiza intentos y usado_en. La base asigna la identidad y la vigencia.
--
-- Las repetibles R__ borran y recrean sus vistas, y con eso el rol pierde el SELECT de v_r17_por_pi y de
-- v_tabla_maestra_pi. Desde T023, db/callbacks/afterMigrate__permisos_lectura.sql repone esos dos permisos al final
-- de cada migrate de Flyway. En los caminos con psql, este script se repite después de volver a aplicar una R__.
--
-- El rol se crea por SQL y no desde la consola de Neon, porque Neon da a los roles de la consola el rol
-- neon_superuser, con atributos de administración que la aplicación no necesita, igual que en
-- crear_roles_lectura.sql. Convive con abet_lectura, powerbi_lectura y abet_respaldo, que siguen de solo lectura.
--
-- La contraseña se lee de la variable de entorno APP_DB_CLAVE con \getenv, así que no pasa por la línea de
-- comandos, por el historial ni por la salida. Neon pide recibirla en texto plano para revisar que sea robusta,
-- por eso no se usa \password. Si la variable falta, el rol queda sin contraseña nueva y el script lo avisa (T028).

\set ON_ERROR_STOP 1
\set ECHO none
\if :{?rol_app}
\else
    \set rol_app abet_app
\endif

BEGIN;

-- Los bloques DO no ven las variables de psql, así que el nombre del rol pasa por una variable de la sesión.
SET abet.rol_app = :'rol_app';

-- El rol de la aplicación nunca es uno de lectura ni el usuario que corre el script.
DO $$
DECLARE
    v_rol text := current_setting('abet.rol_app');
BEGIN
    IF v_rol IN ('abet_lectura', 'powerbi_lectura', 'abet_respaldo') OR v_rol IN (current_user, session_user) THEN
        RAISE EXCEPTION 'El rol % no puede ser el rol de la aplicación', v_rol;
    END IF;
END
$$;

SELECT format('CREATE ROLE %I LOGIN', :'rol_app')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'rol_app') \gexec

-- Permisos desde cero. REVOKE ALL sobre una tabla quita también los permisos por columna.
REVOKE ALL ON DATABASE :"DBNAME" FROM :"rol_app";
REVOKE ALL ON SCHEMA abet, acceso FROM :"rol_app";
REVOKE ALL ON ALL TABLES IN SCHEMA abet, acceso FROM :"rol_app";
REVOKE ALL ON ALL SEQUENCES IN SCHEMA abet, acceso FROM :"rol_app";
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA abet, acceso FROM :"rol_app";

GRANT CONNECT ON DATABASE :"DBNAME" TO :"rol_app";
GRANT USAGE ON SCHEMA abet, acceso TO :"rol_app";

-- Lectura de organización, catálogo, plan de medición, reglas, registro de cargas y vistas del R-17. La lista
-- deja fuera flyway_schema_history, que la aplicación no necesita.
GRANT SELECT ON
    abet.facultad, abet.carrera, abet.periodo, abet.asignatura, abet.seccion,
    abet.catalogo_version, abet.catalogo_vigencia, abet.so, abet.pi, abet.rubrica_nivel, abet.instrumento,
    abet.plan_estudios, abet.asignatura_so, abet.competencia, abet.competencia_so, abet.asignatura_competencia,
    abet.plan_medicion,
    abet.conjunto_reglas, abet.parametro, abet.parametro_valor, abet.conversion_nivel_0_1,
    abet.archivo_origen, abet.carga, abet.carga_columna, abet.carga_fila, abet.estudiante, abet.medicion,
    abet.rechazo_fila,
    abet.v_r17_por_pi, abet.v_tabla_maestra_pi
    TO :"rol_app";

-- Escritura de una carga en una sola transacción de la aplicación (Principio III).
GRANT INSERT ON abet.archivo_origen, abet.carga, abet.carga_columna, abet.carga_fila, abet.estudiante,
                abet.medicion, abet.rechazo_fila TO :"rol_app";
-- Cierre de la carga. conjunto_reglas_id no está en la lista, así que una carga publicada conserva sus reglas.
GRANT UPDATE (estado, filas_leidas, filas_aceptadas, filas_rechazadas, terminada_en) ON abet.carga TO :"rol_app";

-- La aplicación lee usuarios, credenciales, asignaciones, sesiones e intentos fallidos, abre y cierra sesiones y
-- registra cada intento fallido. El INSERT va por columnas, así que creada_en, expira_en e intentado_en salen
-- siempre de now() y el tope de 12 horas de ck_sesion_vigencia corre desde la hora real de la sesión. Las altas,
-- las bajas, las contraseñas y las asignaciones quedan para el dueño de la base.
GRANT SELECT ON acceso.usuario_autorizado, acceso.credencial, acceso.docente_seccion, acceso.sesion,
                acceso.intento_fallido TO :"rol_app";
GRANT INSERT (usuario_id, hash_token) ON acceso.sesion TO :"rol_app";
GRANT UPDATE (expira_en) ON acceso.sesion TO :"rol_app";
GRANT INSERT (hash_cuenta) ON acceso.intento_fallido TO :"rol_app";
GRANT SELECT (codigo_acceso_id, usuario_id, hash_codigo, creado_en, expira_en, intentos, usado_en),
      INSERT (usuario_id, hash_codigo), UPDATE (intentos, usado_en)
      ON acceso.codigo_acceso TO :"rol_app";

-- Desde V1_14 (spec 008, US-70), la aplicación lee el alcance de cada coordinación y no lo escribe. En una base
-- anterior a V1_14 la tabla no existe y la orden no corre, así el script sigue sirviendo en la rama que no la tiene.
SELECT format('GRANT SELECT ON acceso.coordinacion_alcance TO %I', :'rol_app')
WHERE to_regclass('acceso.coordinacion_alcance') IS NOT NULL \gexec

-- Desde V1_15 (spec 005, US-47, US-48 y BR-MEJORA-12), la aplicación guarda el borrador por columnas exactas e inserta
-- la declaración, sin DELETE. actualizado_en y declarada_en toman now() por defecto al insertar, y la ruta 15 fija
-- actualizado_en en cada UPDATE. En una base anterior a V1_15 las tablas no existen y las órdenes no corren.
SELECT orden FROM (VALUES
    (format('GRANT SELECT ON abet.mejora_borrador, abet.mejora_borrador_pi, abet.mejora_declaracion, '
            'abet.mejora_declaracion_pi TO %I', :'rol_app')),
    (format('GRANT INSERT (carga_id, version, actualizado_por), UPDATE (version, actualizado_en, actualizado_por) '
            'ON abet.mejora_borrador TO %I', :'rol_app')),
    (format('GRANT INSERT (carga_id, pi_id, causa, accion), UPDATE (causa, accion) ON abet.mejora_borrador_pi TO %I',
            :'rol_app')),
    (format('GRANT INSERT ON abet.mejora_declaracion, abet.mejora_declaracion_pi TO %I', :'rol_app'))
) AS t (orden)
WHERE to_regclass('abet.mejora_borrador') IS NOT NULL \gexec

-- Desde V1_17 (spec 017, US-143), la aplicación guarda las categorías del borrador por columnas exactas y ejecuta la
-- función que usan los CHECK de las dos tablas. En una base anterior a V1_17 la función no existe y las órdenes no corren,
-- así que el archivo no intenta ninguna concesión de EXECUTE. La declaración sigue con su INSERT de tabla completa.
SELECT format('GRANT INSERT (categorias_causa, categorias_accion), UPDATE (categorias_causa, categorias_accion) '
              'ON abet.mejora_borrador_pi TO %I', :'rol_app')
WHERE to_regprocedure('abet.categorias_canonicas(text[])') IS NOT NULL \gexec
SELECT format('GRANT EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) TO %I', :'rol_app')
WHERE to_regprocedure('abet.categorias_canonicas(text[])') IS NOT NULL \gexec

-- Desde V1_19 (spec 022, US-262 y US-268), la aplicación guarda el borrador del análisis del curso por columnas exactas e inserta
-- su declaración y la foto de sus secciones, sin DELETE. actualizado_en y declarada_en toman now() por defecto al insertar, y la ruta 30
-- fija actualizado_en en cada UPDATE. En una base anterior a V1_19 las tablas no existen y las órdenes no corren, así que el archivo
-- sigue sirviendo en una rama que no las tiene.
SELECT orden FROM (VALUES
    (format('GRANT SELECT ON abet.r18_borrador, abet.r18_borrador_pi, abet.r18_declaracion, abet.r18_declaracion_pi, '
            'abet.r18_declaracion_seccion TO %I', :'rol_app')),
    (format('GRANT INSERT (periodo_id, asignatura_id, version, actualizado_por), UPDATE (version, actualizado_en, actualizado_por) '
            'ON abet.r18_borrador TO %I', :'rol_app')),
    (format('GRANT INSERT (periodo_id, asignatura_id, pi_id, causa, accion), UPDATE (causa, accion) '
            'ON abet.r18_borrador_pi TO %I', :'rol_app')),
    (format('GRANT INSERT ON abet.r18_declaracion, abet.r18_declaracion_pi, abet.r18_declaracion_seccion TO %I', :'rol_app'))
) AS t (orden)
WHERE to_regclass('abet.r18_borrador') IS NOT NULL \gexec

-- Desde V1_19_1 (spec 022, enmienda del 2026-12-11), la aplicación guarda las dos listas de categorías del borrador del curso por
-- columnas exactas, como en el borrador del R-17 (V1_17). La declaración sigue con su INSERT de tabla completa. En una base con V1_19 y
-- sin V1_19_1 las columnas no existen y la orden no corre, así que el archivo sigue sirviendo en esa base.
SELECT format('GRANT INSERT (categorias_causa, categorias_accion), UPDATE (categorias_causa, categorias_accion) '
              'ON abet.r18_borrador_pi TO %I', :'rol_app')
WHERE EXISTS (SELECT 1 FROM pg_attribute
              WHERE attrelid = to_regclass('abet.r18_borrador_pi') AND attname = 'categorias_causa' AND NOT attisdropped) \gexec

-- Desde V1_23 (spec 027, US-364 y US-365), la aplicación lee las plantillas de trabajos y sus piezas, que solo carga el dueño, e inserta
-- las revisiones por columnas exactas, sin DELETE ni UPDATE. guardada_en toma now() por defecto, y revision_id es una identidad. En una
-- base anterior a V1_23 las tablas no existen y las órdenes no corren.
SELECT orden FROM (VALUES
    (format('GRANT SELECT ON abet.plantilla_trabajos, abet.pieza_plantilla, abet.revision_trabajos, '
            'abet.revision_trabajos_pieza TO %I', :'rol_app')),
    (format('GRANT INSERT (carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_por) '
            'ON abet.revision_trabajos TO %I', :'rol_app')),
    (format('GRANT INSERT (revision_id, plantilla_id, orden, cuenta) ON abet.revision_trabajos_pieza TO %I', :'rol_app'))
) AS t (orden)
WHERE to_regclass('abet.revision_trabajos') IS NOT NULL \gexec

-- Desde V1_24 (spec 025, US-335 y US-336), la aplicación lee el registro de descargas e inserta cada descarga por columnas exactas, sin
-- DELETE ni UPDATE. descarga_id es una identidad y descargada_en toma now(). En una base anterior a V1_24 la tabla no existe y las
-- órdenes no corren.
SELECT orden FROM (VALUES
    (format('GRANT SELECT ON abet.descarga TO %I', :'rol_app')),
    (format('GRANT INSERT (usuario_id, documento, declaracion_r17_id, declaracion_r18_id, so) ON abet.descarga TO %I', :'rol_app'))
) AS t (orden)
WHERE to_regclass('abet.descarga') IS NOT NULL \gexec

-- Desde V1_25 (spec 028, US-391), la aplicación lee los avisos, inserta recordatorios, destinatarios y fechas por columnas exactas, y
-- actualiza solo la lectura de un destinatario y las tres columnas de la fecha, sin DELETE. En una base anterior a V1_25 las tablas no
-- existen y las órdenes no corren.
SELECT orden FROM (VALUES
    (format('GRANT SELECT ON abet.recordatorio, abet.recordatorio_destinatario, abet.fecha_limite_carrera TO %I', :'rol_app')),
    (format('GRANT INSERT (seccion_id, enviado_por) ON abet.recordatorio TO %I', :'rol_app')),
    (format('GRANT INSERT (recordatorio_id, usuario_id), UPDATE (leido_en) ON abet.recordatorio_destinatario TO %I', :'rol_app')),
    (format('GRANT INSERT (periodo_id, carrera_id, fecha, fijada_por), UPDATE (fecha, fijada_por, fijada_en) '
            'ON abet.fecha_limite_carrera TO %I', :'rol_app'))
) AS t (orden)
WHERE to_regclass('abet.recordatorio') IS NOT NULL \gexec

-- Desde V1_26 (spec 028, US-392 y US-393), la aplicación lee las conversaciones, inserta conversaciones, mensajes y lecturas por columnas
-- exactas, y actualiza solo hasta qué mensaje leyó una cuenta, sin DELETE. En una base anterior a V1_26 las tablas no existen y las
-- órdenes no corren.
SELECT orden FROM (VALUES
    (format('GRANT SELECT ON acceso.conversacion, acceso.mensaje, acceso.conversacion_lectura TO %I', :'rol_app')),
    (format('GRANT INSERT (periodo_id, asignatura_id, profesor_id) ON acceso.conversacion TO %I', :'rol_app')),
    (format('GRANT INSERT (conversacion_id, autor_id, lado, texto, clave_envio) ON acceso.mensaje TO %I', :'rol_app')),
    (format('GRANT INSERT (conversacion_id, usuario_id, hasta_mensaje_id), UPDATE (hasta_mensaje_id) '
            'ON acceso.conversacion_lectura TO %I', :'rol_app'))
) AS t (orden)
WHERE to_regclass('acceso.mensaje') IS NOT NULL \gexec
SELECT format('GRANT INSERT (carrera_id) ON acceso.conversacion TO %I', :'rol_app')
WHERE EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = to_regclass('acceso.conversacion')
              AND attname = 'carrera_id' AND NOT attisdropped)
\gexec


-- Desde V1_18 (spec 018, US-160), la aplicación activa cuentas con dos funciones SECURITY DEFINER y no toca la tabla de enlaces
-- ni escribe la credencial. En una base anterior a V1_18 las funciones no existen y las órdenes no corren.
SELECT format('GRANT EXECUTE ON FUNCTION acceso.consultar_enlace(text), acceso.activar_cuenta(text, text) TO %I', :'rol_app')
WHERE to_regprocedure('acceso.activar_cuenta(text, text)') IS NOT NULL \gexec

-- Comprobación final. Se detiene, y la transacción se deshace, si algo queda distinto de lo que promete el archivo.
-- Las funciones has_*_privilege cuentan también lo que llega por PUBLIC.
DO $$
DECLARE
    v_rol    text := current_setting('abet.rol_app');
    r        record;
    v_texto  text;
    -- Las cuatro tablas de V1_15 suman permisos a las listas exactas, solo en una base que ya las tiene.
    v_mejora boolean := to_regclass('abet.mejora_borrador') IS NOT NULL;
    -- Desde V1_17, el borrador suma las dos columnas de categorías a las listas exactas y la función exige EXECUTE.
    v_clasif boolean := to_regprocedure('abet.categorias_canonicas(text[])') IS NOT NULL;
    -- Desde V1_19, las cinco tablas del análisis del curso suman permisos a las listas exactas, solo en una base que ya las tiene.
    v_r18    boolean := to_regclass('abet.r18_borrador') IS NOT NULL;
    -- Desde V1_19_1, el borrador del curso suma las dos listas de categorías a las listas exactas.
    v_r18c   boolean := EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = to_regclass('abet.r18_borrador_pi')
                                AND attname = 'categorias_causa' AND NOT attisdropped);
    -- Desde V1_23, las cuatro tablas de trabajos suman SELECT y las dos de revisión suman INSERT por columnas, solo en una base que las tiene.
    v_trab   boolean := to_regclass('abet.revision_trabajos') IS NOT NULL;
    -- Desde V1_24, el registro de descargas suma SELECT y un INSERT por columnas, solo en una base que lo tiene.
    v_desc   boolean := to_regclass('abet.descarga') IS NOT NULL;
    -- Desde V1_25, las tres tablas de los avisos suman SELECT, INSERT y UPDATE por columnas, solo en una base que las tiene.
    v_avis   boolean := to_regclass('abet.recordatorio') IS NOT NULL;
    -- Desde V1_26, las tres tablas de los mensajes suman SELECT, INSERT por columnas y un UPDATE, solo en una base que las tiene.
    v_mens   boolean := to_regclass('acceso.mensaje') IS NOT NULL;
    v_hilo   boolean := EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = to_regclass('acceso.conversacion')
                                AND attname = 'carrera_id' AND NOT attisdropped);
    -- Desde V1_18, la aplicación ejecuta las dos funciones de activación y nada más del esquema acceso.
    v_enlace boolean := to_regprocedure('acceso.activar_cuenta(text, text)') IS NOT NULL;
BEGIN
    SELECT rolsuper, rolbypassrls, rolcreaterole, rolcreatedb, rolreplication, rolcanlogin
      INTO r FROM pg_roles WHERE rolname = v_rol;
    IF r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication THEN
        RAISE EXCEPTION 'El rol % tiene un atributo de administración y la aplicación no debe usarlo', v_rol;
    END IF;
    IF NOT r.rolcanlogin THEN
        RAISE EXCEPTION 'El rol % no puede iniciar sesión', v_rol;
    END IF;
    -- Membresías directas e indirectas. El rol no hereda permisos de ningún otro.
    IF EXISTS (SELECT 1 FROM pg_roles g WHERE g.rolname <> v_rol AND pg_has_role(v_rol, g.oid, 'MEMBER')) THEN
        RAISE EXCEPTION 'El rol % pertenece a otro rol y heredaría sus permisos', v_rol;
    END IF;
    IF NOT has_database_privilege(v_rol, current_database(), 'CONNECT')
       OR NOT has_schema_privilege(v_rol, 'abet', 'USAGE') OR NOT has_schema_privilege(v_rol, 'acceso', 'USAGE')
       OR has_schema_privilege(v_rol, 'abet', 'CREATE') OR has_schema_privilege(v_rol, 'acceso', 'CREATE') THEN
        RAISE EXCEPTION 'El rol % no tiene la conexión y el uso de los esquemas, o puede crear objetos en ellos', v_rol;
    END IF;
    -- Ningún UPDATE de tabla completa, DELETE, TRUNCATE, REFERENCES ni TRIGGER, que el dueño de una tabla sí tendría.
    -- REFERENCES admite permisos por columna, así que se mira con has_any_column_privilege.
    SELECT string_agg(n.nspname || '.' || c.relname, ', ' ORDER BY n.nspname, c.relname) INTO v_texto
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
      AND (has_table_privilege(v_rol, c.oid, 'UPDATE') OR has_table_privilege(v_rol, c.oid, 'DELETE')
           OR has_table_privilege(v_rol, c.oid, 'TRUNCATE') OR has_any_column_privilege(v_rol, c.oid, 'REFERENCES')
           OR has_table_privilege(v_rol, c.oid, 'TRIGGER'));
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'El rol % puede modificar o vaciar %', v_rol, v_texto;
    END IF;
    -- INSERT de tabla completa solo en las siete tablas de una carga y, desde V1_15, en las dos de la declaración y, desde V1_19, en
    -- las tres de la declaración del curso.
    SELECT string_agg(n.nspname || '.' || c.relname, ',' ORDER BY n.nspname, c.relname) INTO v_texto
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
      AND has_table_privilege(v_rol, c.oid, 'INSERT');
    IF v_texto IS DISTINCT FROM 'abet.archivo_origen,abet.carga,abet.carga_columna,abet.carga_fila,abet.estudiante,'
                                || 'abet.medicion,'
                                || (CASE WHEN v_mejora THEN 'abet.mejora_declaracion,abet.mejora_declaracion_pi,' ELSE '' END)
                                || (CASE WHEN v_r18 THEN 'abet.r18_declaracion,abet.r18_declaracion_pi,'
                                        || 'abet.r18_declaracion_seccion,' ELSE '' END)
                                || 'abet.rechazo_fila' THEN
        RAISE EXCEPTION 'El rol % inserta filas completas en otras tablas que las de una carga (%)', v_rol, v_texto;
    END IF;
    -- INSERT por columnas, que has_table_privilege no ve, solo en las columnas de sesion e intento_fallido que no
    -- tienen valor por defecto y, desde V1_15 y V1_19, en las de los dos borradores sin valor por defecto.
    SELECT string_agg(n.nspname || '.' || c.relname || '.' || a.attname, ',' ORDER BY n.nspname, c.relname, a.attnum)
      INTO v_texto
    FROM pg_attribute a
    JOIN pg_class c ON c.oid = a.attrelid
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p', 'v', 'm', 'f') AND a.attnum > 0
      AND NOT a.attisdropped AND NOT has_table_privilege(v_rol, c.oid, 'INSERT')
      AND has_column_privilege(v_rol, c.oid, a.attnum, 'INSERT');
    IF v_texto IS DISTINCT FROM (CASE WHEN v_desc THEN 'abet.descarga.usuario_id,abet.descarga.documento,'
                                    || 'abet.descarga.declaracion_r17_id,abet.descarga.declaracion_r18_id,abet.descarga.so,' ELSE '' END)
                                || (CASE WHEN v_avis THEN 'abet.fecha_limite_carrera.periodo_id,abet.fecha_limite_carrera.carrera_id,'
                                        || 'abet.fecha_limite_carrera.fecha,abet.fecha_limite_carrera.fijada_por,' ELSE '' END)
                                || (CASE WHEN v_mejora THEN 'abet.mejora_borrador.carga_id,abet.mejora_borrador.version,'
                                    || 'abet.mejora_borrador.actualizado_por,abet.mejora_borrador_pi.carga_id,'
                                    || 'abet.mejora_borrador_pi.pi_id,abet.mejora_borrador_pi.causa,'
                                    || 'abet.mejora_borrador_pi.accion,' ELSE '' END)
                                || (CASE WHEN v_clasif THEN 'abet.mejora_borrador_pi.categorias_causa,'
                                        || 'abet.mejora_borrador_pi.categorias_accion,' ELSE '' END)
                                || (CASE WHEN v_r18 THEN 'abet.r18_borrador.periodo_id,abet.r18_borrador.asignatura_id,'
                                        || 'abet.r18_borrador.version,abet.r18_borrador.actualizado_por,'
                                        || 'abet.r18_borrador_pi.periodo_id,abet.r18_borrador_pi.asignatura_id,'
                                        || 'abet.r18_borrador_pi.pi_id,abet.r18_borrador_pi.causa,'
                                        || 'abet.r18_borrador_pi.accion,' ELSE '' END)
                                || (CASE WHEN v_r18c THEN 'abet.r18_borrador_pi.categorias_causa,'
                                        || 'abet.r18_borrador_pi.categorias_accion,' ELSE '' END)
                                || (CASE WHEN v_avis THEN 'abet.recordatorio.seccion_id,abet.recordatorio.enviado_por,'
                                        || 'abet.recordatorio_destinatario.recordatorio_id,'
                                        || 'abet.recordatorio_destinatario.usuario_id,' ELSE '' END)
                                || (CASE WHEN v_trab THEN 'abet.revision_trabajos.carga_id,abet.revision_trabajos.plantilla_id,'
                                        || 'abet.revision_trabajos.evaluados,abet.revision_trabajos.ligados,'
                                        || 'abet.revision_trabajos.trabajos,abet.revision_trabajos.completa,'
                                        || 'abet.revision_trabajos.guardada_por,abet.revision_trabajos_pieza.revision_id,'
                                        || 'abet.revision_trabajos_pieza.plantilla_id,abet.revision_trabajos_pieza.orden,'
                                        || 'abet.revision_trabajos_pieza.cuenta,' ELSE '' END)
                                || 'acceso.codigo_acceso.usuario_id,acceso.codigo_acceso.hash_codigo,'
                                || (CASE WHEN v_mens THEN 'acceso.conversacion.periodo_id,acceso.conversacion.asignatura_id,'
                                        || 'acceso.conversacion.profesor_id,'
                                        || (CASE WHEN v_hilo THEN 'acceso.conversacion.carrera_id,' ELSE '' END)
                                        || 'acceso.conversacion_lectura.conversacion_id,'
                                        || 'acceso.conversacion_lectura.usuario_id,'
                                        || 'acceso.conversacion_lectura.hasta_mensaje_id,' ELSE '' END)
                                || 'acceso.intento_fallido.hash_cuenta,'
                                || (CASE WHEN v_mens THEN 'acceso.mensaje.conversacion_id,acceso.mensaje.autor_id,acceso.mensaje.lado,'
                                        || 'acceso.mensaje.texto,acceso.mensaje.clave_envio,' ELSE '' END)
                                || 'acceso.sesion.usuario_id,acceso.sesion.hash_token' THEN
        RAISE EXCEPTION 'El rol % inserta otras columnas que usuario_id y hash_token de sesion, hash_cuenta de intento_fallido, las de codigo_acceso y las de los borradores de V1_15 y V1_19, de las revisiones de V1_23, del registro de descargas de V1_24, de los avisos de V1_25 y de los mensajes de V1_26 (%)', v_rol, v_texto;
    END IF;
    SELECT string_agg(n.nspname || '.' || c.relname || '.' || a.attname, ',' ORDER BY n.nspname, c.relname, a.attnum)
      INTO v_texto
    FROM pg_attribute a
    JOIN pg_class c ON c.oid = a.attrelid
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p') AND a.attnum > 0 AND NOT a.attisdropped
      AND has_column_privilege(v_rol, c.oid, a.attnum, 'UPDATE');
    IF v_texto IS DISTINCT FROM 'abet.carga.estado,abet.carga.filas_leidas,abet.carga.filas_aceptadas,'
                                || 'abet.carga.filas_rechazadas,abet.carga.terminada_en,'
                                || (CASE WHEN v_avis THEN 'abet.fecha_limite_carrera.fecha,abet.fecha_limite_carrera.fijada_por,'
                                        || 'abet.fecha_limite_carrera.fijada_en,' ELSE '' END)
                                || (CASE WHEN v_mejora THEN 'abet.mejora_borrador.version,abet.mejora_borrador.actualizado_en,'
                                        || 'abet.mejora_borrador.actualizado_por,abet.mejora_borrador_pi.causa,'
                                        || 'abet.mejora_borrador_pi.accion,' ELSE '' END)
                                || (CASE WHEN v_clasif THEN 'abet.mejora_borrador_pi.categorias_causa,'
                                        || 'abet.mejora_borrador_pi.categorias_accion,' ELSE '' END)
                                || (CASE WHEN v_r18 THEN 'abet.r18_borrador.version,abet.r18_borrador.actualizado_en,'
                                        || 'abet.r18_borrador.actualizado_por,abet.r18_borrador_pi.causa,'
                                        || 'abet.r18_borrador_pi.accion,' ELSE '' END)
                                || (CASE WHEN v_r18c THEN 'abet.r18_borrador_pi.categorias_causa,'
                                        || 'abet.r18_borrador_pi.categorias_accion,' ELSE '' END)
                                || (CASE WHEN v_avis THEN 'abet.recordatorio_destinatario.leido_en,' ELSE '' END)
                                || 'acceso.codigo_acceso.intentos,acceso.codigo_acceso.usado_en,'
                                || (CASE WHEN v_mens THEN 'acceso.conversacion_lectura.hasta_mensaje_id,' ELSE '' END)
                                || 'acceso.sesion.expira_en' THEN
        RAISE EXCEPTION 'El rol % actualiza otras columnas que el estado y los conteos de la carga, el vencimiento de la sesión, los intentos y el uso del código, las de los borradores de V1_15 y V1_19, las de los avisos de V1_25 y la lectura de una conversación de V1_26 (%)', v_rol, v_texto;
    END IF;
    IF v_clasif AND NOT has_function_privilege(v_rol, 'abet.categorias_canonicas(text[])', 'EXECUTE') THEN
        RAISE EXCEPTION 'El rol % no ejecuta categorias_canonicas y fallaría en cada INSERT y UPDATE del análisis (V1_17)', v_rol;
    END IF;
    -- Las funciones del esquema acceso que el rol ejecuta, también por PUBLIC, son las dos de la activación desde V1_18 y
    -- ninguna antes. La tabla de enlaces no se lee ni se escribe (el INSERT y el UPDATE ya los miden las listas de arriba).
    SELECT string_agg(p.oid::regprocedure::text, ',' ORDER BY p.oid::regprocedure::text) INTO v_texto
    FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
    WHERE n.nspname = 'acceso' AND has_function_privilege(v_rol, p.oid, 'EXECUTE');
    IF v_texto IS DISTINCT FROM (CASE WHEN v_enlace THEN 'acceso.activar_cuenta(text,text),acceso.consultar_enlace(text)' END) THEN
        RAISE EXCEPTION 'El rol % ejecuta otras funciones del esquema acceso que las dos de la activación (%) o no ejecuta alguna de ellas (V1_18)',
            v_rol, v_texto;
    END IF;
    IF v_enlace AND (has_any_column_privilege(v_rol, 'acceso.enlace_activacion', 'SELECT')
                     OR has_table_privilege(v_rol, 'acceso.credencial', 'INSERT')
                     OR has_any_column_privilege(v_rol, 'acceso.credencial', 'INSERT')
                     OR has_any_column_privilege(v_rol, 'acceso.credencial', 'UPDATE')) THEN
        RAISE EXCEPTION 'El rol % lee la tabla de enlaces o escribe la credencial por su cuenta, y solo debe activar con las funciones (V1_18)', v_rol;
    END IF;
    -- Ninguna función SECURITY DEFINER de abet ni de acceso queda ejecutable por PUBLIC, que recibe EXECUTE de cada función nueva.
    SELECT string_agg(p.oid::regprocedure::text, ',' ORDER BY p.oid::regprocedure::text) INTO v_texto
    FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
    WHERE n.nspname IN ('abet', 'acceso') AND p.prosecdef
      AND (p.proacl IS NULL OR EXISTS (SELECT 1 FROM aclexplode(p.proacl) a WHERE a.grantee = 0 AND a.privilege_type = 'EXECUTE'));
    IF v_texto IS NOT NULL THEN
        RAISE EXCEPTION 'PUBLIC ejecuta funciones SECURITY DEFINER (%), y el rol % no debería recibirlas por ahí', v_texto, v_rol;
    END IF;
    IF to_regclass('acceso.coordinacion_alcance') IS NOT NULL
       AND NOT has_table_privilege(v_rol, 'acceso.coordinacion_alcance', 'SELECT') THEN
        RAISE EXCEPTION 'El rol % no lee el alcance de las coordinaciones (V1_14)', v_rol;
    END IF;
    IF v_mejora AND (NOT has_table_privilege(v_rol, 'abet.mejora_borrador', 'SELECT')
                     OR NOT has_table_privilege(v_rol, 'abet.mejora_borrador_pi', 'SELECT')
                     OR NOT has_table_privilege(v_rol, 'abet.mejora_declaracion', 'SELECT')
                     OR NOT has_table_privilege(v_rol, 'abet.mejora_declaracion_pi', 'SELECT')) THEN
        RAISE EXCEPTION 'El rol % no lee las cuatro tablas del análisis por indicador (V1_15)', v_rol;
    END IF;
    IF v_r18 AND (NOT has_table_privilege(v_rol, 'abet.r18_borrador', 'SELECT')
                  OR NOT has_table_privilege(v_rol, 'abet.r18_borrador_pi', 'SELECT')
                  OR NOT has_table_privilege(v_rol, 'abet.r18_declaracion', 'SELECT')
                  OR NOT has_table_privilege(v_rol, 'abet.r18_declaracion_pi', 'SELECT')
                  OR NOT has_table_privilege(v_rol, 'abet.r18_declaracion_seccion', 'SELECT')) THEN
        RAISE EXCEPTION 'El rol % no lee las cinco tablas del análisis del curso (V1_19)', v_rol;
    END IF;
    IF v_trab AND (NOT has_table_privilege(v_rol, 'abet.plantilla_trabajos', 'SELECT')
                   OR NOT has_table_privilege(v_rol, 'abet.pieza_plantilla', 'SELECT')
                   OR NOT has_table_privilege(v_rol, 'abet.revision_trabajos', 'SELECT')
                   OR NOT has_table_privilege(v_rol, 'abet.revision_trabajos_pieza', 'SELECT')) THEN
        RAISE EXCEPTION 'El rol % no lee las cuatro tablas de los trabajos de los alumnos (V1_23)', v_rol;
    END IF;
    IF v_desc AND NOT has_table_privilege(v_rol, 'abet.descarga', 'SELECT') THEN
        RAISE EXCEPTION 'El rol % no lee el registro de descargas (V1_24)', v_rol;
    END IF;
    IF v_avis AND (NOT has_table_privilege(v_rol, 'abet.recordatorio', 'SELECT')
                   OR NOT has_table_privilege(v_rol, 'abet.recordatorio_destinatario', 'SELECT')
                   OR NOT has_table_privilege(v_rol, 'abet.fecha_limite_carrera', 'SELECT')) THEN
        RAISE EXCEPTION 'El rol % no lee las tres tablas de los avisos (V1_25)', v_rol;
    END IF;
    IF v_mens AND (NOT has_table_privilege(v_rol, 'acceso.conversacion', 'SELECT')
                   OR NOT has_table_privilege(v_rol, 'acceso.mensaje', 'SELECT')
                   OR NOT has_table_privilege(v_rol, 'acceso.conversacion_lectura', 'SELECT')) THEN
        RAISE EXCEPTION 'El rol % no lee las tres tablas de los mensajes (V1_26)', v_rol;
    END IF;
    IF NOT has_table_privilege(v_rol, 'abet.v_r17_por_pi', 'SELECT')
       OR NOT has_table_privilege(v_rol, 'abet.v_tabla_maestra_pi', 'SELECT')
       OR NOT has_table_privilege(v_rol, 'abet.parametro_valor', 'SELECT')
       OR NOT has_table_privilege(v_rol, 'acceso.credencial', 'SELECT')
       OR NOT has_table_privilege(v_rol, 'acceso.intento_fallido', 'SELECT')
       OR has_table_privilege(v_rol, 'acceso.codigo_acceso', 'SELECT')
       OR EXISTS (
           SELECT 1
           FROM unnest(ARRAY['codigo_acceso_id', 'usuario_id', 'hash_codigo', 'creado_en',
                             'expira_en', 'intentos', 'usado_en']) AS c(columna)
           WHERE NOT has_column_privilege(v_rol, 'acceso.codigo_acceso', c.columna, 'SELECT')
       ) THEN
        RAISE EXCEPTION 'El rol % no conserva la lectura de las vistas, las reglas o los datos de acceso previstos', v_rol;
    END IF;
    RAISE NOTICE 'Rol % listo, sin atributos de administración y con los permisos de la aplicación', v_rol;
END
$$;

\getenv clave_app APP_DB_CLAVE
\if :{?clave_app}
    ALTER ROLE :"rol_app" PASSWORD :'clave_app';
    \echo 'Contraseña del rol' :rol_app 'fijada desde APP_DB_CLAVE.'
\else
    \echo 'Aviso: falta APP_DB_CLAVE, así que el rol' :rol_app 'no recibe contraseña nueva (T028).'
\endif
\unset clave_app

COMMIT;
