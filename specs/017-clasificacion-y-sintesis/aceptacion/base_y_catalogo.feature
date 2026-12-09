# language: es
#
# Escenarios de aceptación de US-143 y US-144 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). La
# migración V1_17 guarda las categorías de la causa y de la acción en el borrador y en la declaración de cada PI con una
# regla canónica, y la ruta 14 sirve el catálogo de cuatro categorías con su ayuda desde una sola constante del Back.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base desechable de la suite es la de tests/base_desechable.py. «V1_16» es la base con las migraciones hasta V1_16
#   (base_desechable.abierta(hasta=(1, 16))) y «V1_17» es la misma base con la migración nueva aplicada.
# - El catálogo son los cuatro códigos CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR, en ese orden, con los
#   nombres «Contenido», «Metodología», «Alumnos» y «Articulación curricular». Vive en abet_carga/categorias.py.
# - «categorias_canonicas» es la función abet.categorias_canonicas(text[]) de V1_17. Devuelve verdadero si la lista no
#   trae nulos, trae solo códigos del catálogo, no repite ninguno, va en el orden del catálogo y tiene a lo sumo cuatro
#   elementos. La lista vacía es canónica.
# - «abet_app» es el rol de la aplicación que crea db/plataforma/neon/crear_rol_app.sql.
# - Los textos de ayuda entre «» son los de la ruta 14 y siguen marcados como propuesta hasta que Claudia confirme D-78.

Característica: Migración V1_17 y catálogo de categorías
  Como administrador de la base, quiero que cada borrador y cada declaración guarden sus categorías con restricciones
  propias, y como profesor quiero que el catálogo con su ayuda salga del Back, para que ningún valor ajeno entre por la
  API ni por un script y la pantalla no repita la lista.

  @spec017 @corte1 @US-143 @SC-013
  Escenario: V1_17 agrega las dos listas con valor vacío y no cambia las filas anteriores
    Dado que la base V1_16 tiene un borrador con texto en la 410 de 450002 y una declaración vigente de la 411
    Cuando se aplica la migración V1_17
    Entonces abet.mejora_borrador_pi y abet.mejora_declaracion_pi traen categorias_causa y categorias_accion de tipo text[] no nulo con valor por defecto vacío
    Y cada fila anterior de las dos tablas trae las dos listas vacías
    Y la causa, la acción, el tipo, la versión y las cifras de cada fila anterior son los mismos
    Y abet.mejora_declaracion_pi no trae una columna clasificada

  @spec017 @corte1 @US-143 @SC-013
  Esquema del escenario: La base rechaza una lista que no es canónica en las dos tablas
    Dado que la base V1_17 tiene una carga PUBLICADA de la 410 con su borrador y su declaración
    Cuando un INSERT en <tabla> trae <campo> igual a <lista>
    Entonces la base responde con la violación de <restriccion>

    Ejemplos:
      | tabla                       | campo            | lista                              | restriccion                           |
      | abet.mejora_borrador_pi     | categorias_causa | {INFRAESTRUCTURA}                  | ck_mejora_borrador_pi_categorias      |
      | abet.mejora_borrador_pi     | categorias_causa | {ALUMNOS,ALUMNOS}                  | ck_mejora_borrador_pi_categorias      |
      | abet.mejora_borrador_pi     | categorias_accion| {METODOLOGIA,CONTENIDO}            | ck_mejora_borrador_pi_categorias      |
      | abet.mejora_borrador_pi     | categorias_accion| {CONTENIDO,METODOLOGIA,ALUMNOS,ARTICULACION_CURRICULAR,ALUMNOS} | ck_mejora_borrador_pi_categorias |
      | abet.mejora_borrador_pi     | categorias_causa | {NULL}                             | ck_mejora_borrador_pi_categorias      |
      | abet.mejora_declaracion_pi  | categorias_causa | {alumnos}                          | ck_mejora_declaracion_pi_categorias   |
      | abet.mejora_declaracion_pi  | categorias_accion| {ALUMNOS,ALUMNOS}                  | ck_mejora_declaracion_pi_categorias   |

  @spec017 @corte1 @US-143 @SC-013
  Escenario: La lista vacía y la lista de las cuatro categorías en su orden son canónicas
    Dado que la base V1_17 está abierta
    Cuando se evalúa abet.categorias_canonicas con la lista vacía y con las cuatro categorías en el orden del catálogo
    Entonces las dos evaluaciones dan verdadero
    Y la función es IMMUTABLE según pg_proc

  @spec017 @corte1 @US-143 @SC-013
  Escenario: Una declaración trae las dos listas llenas juntas o vacías juntas
    Dado que la base V1_17 tiene una carga PUBLICADA de la 410
    Cuando se inserta una fila de abet.mejora_declaracion_pi con categorias_causa {ALUMNOS} y categorias_accion vacía
    Entonces la base rechaza la fila con ck_mejora_declaracion_pi_clasificacion
    Y una fila con las dos listas vacías se admite
    Y una fila con las dos listas llenas se admite

  @spec017 @corte1 @US-143 @SC-013
  Escenario: El borrador admite una sola lista llena y texto sin categoría
    Dado que la base V1_17 tiene una carga PUBLICADA de la 410
    Cuando se inserta una fila de abet.mejora_borrador_pi con categorias_causa {ALUMNOS}, categorias_accion vacía y causa nula
    Entonces la fila se admite, porque el borrador es parcial (J-117)

  @spec017 @corte1 @US-143 @SC-014
  Escenario: abet_app escribe las listas del borrador y no corrige una declaración
    Dado que db/plataforma/neon/crear_rol_app.sql se aplica después de V1_17
    Cuando la prueba lista los permisos con has_column_privilege
    Entonces abet_app tiene INSERT y UPDATE de categorias_causa y categorias_accion en abet.mejora_borrador_pi
    Y abet_app tiene INSERT de tabla completa y ningún UPDATE de columna en abet.mejora_declaracion_pi
    Y abet_app no tiene DELETE, TRUNCATE ni UPDATE de tabla completa en las cuatro tablas de V1_15

  @spec017 @corte1 @US-143 @SC-014
  Escenario: crear_rol_app.sql se detiene si sobra o falta un permiso de las columnas nuevas
    Dado que abet_app tiene además UPDATE de categorias_causa en abet.mejora_declaracion_pi
    Cuando se aplica db/plataforma/neon/crear_rol_app.sql
    Entonces el archivo se detiene con un aviso y no deja ningún cambio

  @spec017 @corte1 @US-143 @SC-014
  Escenario: En una base anterior a V1_17 el archivo de roles no da permisos sobre las listas
    Dado que la base está en V1_16
    Cuando se aplica db/plataforma/neon/crear_rol_app.sql
    Entonces el archivo termina sin error y abet_app conserva exactamente los permisos de la 016
    Y el archivo no intenta ninguna concesión de EXECUTE sobre abet.categorias_canonicas

  @spec017 @corte1 @US-143 @SC-014
  Escenario: abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto
    Dado que la base desechable ejecuta ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC y después migra hasta V1_17 y revoca a PUBLIC el EXECUTE de abet.categorias_canonicas(text[])
    Cuando se aplica db/plataforma/neon/crear_rol_app.sql
    Entonces has_function_privilege('abet_app', 'abet.categorias_canonicas(text[])', 'EXECUTE') es verdadero
    Y abet_app inserta y actualiza una fila de abet.mejora_borrador_pi e inserta una de abet.mejora_declaracion_pi sin «permission denied»
    Y sin esa concesión el mismo INSERT falla con el SQLSTATE 42501
    Y el archivo se detiene sin dejar cambios si abet_app no puede ejecutar la función con V1_17 aplicada

  @spec017 @corte1 @US-144 @SC-015
  Escenario: La ruta 14 entrega el catálogo con su ayuda en un orden fijo
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y la 410 de 450002 tiene una carga PUBLICADA
    Cuando pide GET /api/cargas/{carga_id}/mejora
    Entonces la respuesta es 200
    Y categorias trae CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR, en ese orden
    Y cada elemento trae codigo, nombre y una ayuda no vacía de a lo sumo 400 caracteres

  @spec017 @corte1 @US-144 @SC-015
  Escenario: El catálogo es el mismo para el profesor, la coordinación y una carga sin texto
    Dado que la 410 de 450002 tiene una carga PUBLICADA sin borrador ni declaración
    Cuando "docente410@example.invalid" y "direccion.amb@example.invalid" piden GET /api/cargas/{carga_id}/mejora
    Entonces las dos respuestas traen el mismo arreglo categorias, con las mismas ayudas
    Y la respuesta del profesor sigue trayendo declaracion nulo, borrador nulo y puede_editar verdadero

  @spec017 @corte1 @US-144 @SC-015
  Escenario: El catálogo del Back y el CHECK de la base dicen lo mismo
    Dado que la base V1_17 está abierta
    Cuando la prueba compara los códigos de abet_carga/categorias.py con los que acepta abet.categorias_canonicas
    Entonces los dos conjuntos son idénticos y tienen cuatro elementos
    Y un código fuera del catálogo del Back se rechaza también en la base

  @spec017 @corte1 @US-144 @SC-015
  Escenario: La ayuda usa solo el alcance con respaldo y avisa que no se escriban personas
    Dado que la ruta 14 entrega el catálogo
    Cuando la prueba lee el texto de ayuda de cada categoría
    Entonces cada ayuda dice «Describa el grupo, sin nombres, códigos ni correos de estudiantes.»
    Y la ayuda de METODOLOGIA nombra la evaluación y no nombra la infraestructura (D-78)
    Y la ayuda de ARTICULACION_CURRICULAR no nombra la gestión ni la coordinación (D-78)
    Y ninguna ayuda lleva el texto de un curso, un profesor o un estudiante
