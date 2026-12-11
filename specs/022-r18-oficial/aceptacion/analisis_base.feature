# language: es
#
# Escenarios de aceptación de US-262 y US-268 de la spec 022-r18-oficial (épica EP-22, propuesta). La migración V1_19 crea
# las cinco tablas donde la coordinación del curso guarda el borrador, la declaración del análisis del curso y la foto de las
# secciones que esa declaración cubre, con las mismas restricciones de V1_15 y sin categorías (cambio de diseño 1 y J-173). Los
# permisos del rol de la aplicación y la consulta de control Q26 son P2 y llevan @corte2.
#
# Enmienda del 2026-12-11 (J-173, K1). La migración nueva V1_19_1 suma las listas categorias_causa y categorias_accion a
# abet.r18_borrador_pi y a abet.r18_declaracion_pi, porque Jefferson pidió el 2026-12-11: «la petición era que se genere en base
# a la nueva plantilla que nos pasó la profesora claudia, nos faltaba además poder escribir y ver en base a los comentarios de
# los profesores del curso, y cómo coordinador del curso, este ya podría simplemente comentar de forma más macro, pero con la
# misma especificación que lo hizo el profesor.» V1_19 no se edita, porque ya está aplicada en develop de Neon, y sigue «sin
# categorías» por sí sola, como dicen los escenarios 1 y 7. V1_19_1 copia lo que V1_17 hizo con mejora_borrador_pi y
# mejora_declaracion_pi (db/migration/V1_17__clasificacion_de_causas_y_acciones.sql:47-62), con ck_r18_borrador_pi_categorias,
# ck_r18_declaracion_pi_categorias y ck_r18_declaracion_pi_clasificacion, y V1_20 es de la spec 023. Los escenarios nuevos van al final
# del archivo, y el escenario de los permisos del borrador (el 8) suma las dos listas en su paso. «V1_19_1» es la base con las migraciones
# hasta V1_19_1, y «V1_19 sin V1_19_1» es la que tiene hasta V1_19.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000000 a 99999999.
#
# Vocabulario de los pasos.
# - La base desechable de la suite es la de tests/base_desechable.py, que migra hasta la última versión, y el clúster desechable
#   de tests/cluster_desechable.py sirve a las pruebas que aplican crear_rol_app.sql y los controles. «V1_18» es la base con las
#   migraciones hasta V1_18 y «V1_19» es la misma base con la migración nueva aplicada.
# - El análisis del curso es el texto de la causa y de la acción de cada indicador de desempeño (performance indicator, PI)
#   de un curso en un periodo, que escribe la coordinación del curso. R-17 es el reporte de medición de una sección y R-18 es el
#   de un curso. CHECK es una restricción de comprobación de PostgreSQL, FK es una clave foránea (foreign key) y SQLSTATE es el
#   código de error de cinco caracteres que PostgreSQL devuelve.
# - Las cinco tablas de V1_19, con la clave del curso (periodo_id, asignatura_id) en lugar de carga_id, y las restricciones que
#   los escenarios nombran (los nombres son propuesta de plan.md).
#   abet.r18_borrador (pk_r18_borrador, ck_r18_borrador_version con version mayor o igual que 1) y abet.r18_borrador_pi (pk,
#   causa y acción de 800 caracteres a lo sumo y nulas, ck_r18_borrador_pi_sin_codigos, fk_r18_borrador_pi_borrador y
#   fk_r18_borrador_pi_plan hacia uq_plan_medicion de abet.plan_medicion, db/migration/V1_04__crear_plan_medicion.sql:17).
#   abet.r18_declaracion (identidad, solo INSERT, uq_r18_declaracion_curso, ck_r18_declaracion_version) y
#   abet.r18_declaracion_pi (tipo, causa y acción obligatorias, logro_pct, meta_pct y semaforo como foto, ck_r18_declaracion_pi_tipo,
#   _semaforo, _coherencia, _texto, _sin_codigos, fk_r18_declaracion_pi_cabecera y fk_r18_declaracion_pi_plan).
#   abet.r18_declaracion_seccion (declaracion_id, periodo_id, asignatura_id, seccion_id, carga_id, carrera_id y
#   mejora_declaracion_id no nulo) con cuatro FK compuestas, fk_r18_declaracion_seccion_declaracion hacia uq_r18_declaracion_curso,
#   _seccion hacia uq_seccion_extendida (db/migration/V1_01__crear_organizacion.sql:63), _carga hacia uq_carga_seccion
#   (db/migration/V1_07__crear_registro_cargas.sql:48) y _mejora hacia uq_mejora_declaracion_carga
#   (db/migration/V1_15__mejora_borrador_y_declaracion.sql:57), y pk_r18_declaracion_seccion sobre declaracion_id y seccion_id.
#   Ninguna lleva columnas de estado, responsable, plazo ni categorías (V1_19 sola; la enmienda del 2026-12-11 suma las listas en V1_19_1).
# - Los CHECK y las FK de las tablas por PI copian a las de V1_15. El texto de la declaración no puede ser vacío ni de solo
#   blancos, entre ellos los 29 de str.isspace() que fija ck_mejora_declaracion_pi_texto
#   (db/migration/V1_15__mejora_borrador_y_declaracion.sql:80-83). La coherencia exige BUENA_PRACTICA solo con VERDE, y
#   OPORTUNIDAD_MEJORA con cualquier otro semáforo o con semáforo nulo (D-39, V1_15:79).
# - El curso 999001 «Curso de prueba de varias secciones» tiene las secciones 901, 902 y 903 en 2026-2 de la carrera AMB, con los PI 1.1 y 2.1
#   en su plan de medición, las cargas PUBLICADA 501, 502 y 503 y las declaraciones vigentes del R-17 701, 702 y 703. El curso
#   999002 tiene la sección 901, su carga 601 y su declaración del R-17 801, con los PI 1.1 y 2.1. El PI 3.1 no está en el plan de
#   ninguno de los dos. Los números 901, 902 y 903 son los de la sección y se resuelven a su seccion_id.
# - «abet_app» es el rol de la aplicación que crea db/plataforma/neon/crear_rol_app.sql, con el permiso por columnas del
#   borrador de V1_15 (db/plataforma/neon/crear_rol_app.sql:131-139) y sin DELETE ni TRUNCATE en ninguna tabla. «abet_respaldo» es
#   el rol de solo lectura que corre db/plataforma/neon/controles_neon.sql.
# - Q26 es la consulta de control nueva (la última es Q25, informativa, db/plataforma/neon/controles_neon.sql:208) y devuelve
#   solo la tabla, el periodo_id, el asignatura_id y un motivo, nunca un texto de la causa ni de la acción. La forma exacta de
#   sus columnas la fija plan.md.

Característica: Migración V1_19 del análisis del curso
  La base guarda el borrador, la declaración del análisis del curso y la foto de las secciones con las restricciones de V1_15,
  para que sea la segunda defensa de lo que las rutas 30 y 31 ya revisan, y el rol de la aplicación escribe solo lo que necesita.

  @spec022 @corte1 @US-262
  Escenario: V1_19 crea las cinco tablas sin tocar las de V1_15 ni guardar categorías
    Dado que la base V1_18 tiene la carga 501 con su declaración 701 del R-17 en 999001
    Cuando se aplica la migración V1_19
    Entonces existen abet.r18_borrador, abet.r18_borrador_pi, abet.r18_declaracion, abet.r18_declaracion_pi y abet.r18_declaracion_seccion
    Y abet.mejora_declaracion conserva su fila 701 con la misma versión y la misma fecha
    Y solo abet.r18_declaracion_seccion trae una columna carga_id
    Y ninguna de las cinco tablas trae una columna cuyo nombre empiece por categorias

  @spec022 @corte1 @US-262
  Esquema del escenario: La base rechaza un registro del análisis del curso que la ruta nunca escribiría
    Dado que la base V1_19 tiene el borrador versión 1 y la declaración 1 de 999001 en 2026-2
    Cuando un INSERT en <tabla> trae <campo> igual a <valor>
    Entonces la base responde con la violación de <restriccion>

    Ejemplos:
      | tabla                      | campo            | valor                                | restriccion                           |
      | abet.r18_borrador_pi       | causa            | 'Falta del alumno 99000001'          | ck_r18_borrador_pi_sin_codigos        |
      | abet.r18_borrador_pi       | accion           | 'Escribir a x@example.invalid'       | ck_r18_borrador_pi_sin_codigos        |
      | abet.r18_declaracion_pi    | causa            | 'Ver al alumno 99000002'             | ck_r18_declaracion_pi_sin_codigos     |
      | abet.r18_declaracion_pi    | accion           | 'Escribir a y@example.invalid'       | ck_r18_declaracion_pi_sin_codigos     |
      | abet.r18_declaracion_pi    | causa            | '   '                                | ck_r18_declaracion_pi_texto           |
      | abet.r18_declaracion_pi    | accion           | U&'\00A0\3000'                       | ck_r18_declaracion_pi_texto           |
      | abet.r18_declaracion_pi    | tipo             | 'OTRO'                               | ck_r18_declaracion_pi_tipo            |
      | abet.r18_declaracion_pi    | semaforo         | 'AZUL'                               | ck_r18_declaracion_pi_semaforo        |
      | abet.r18_borrador          | version          | 0                                    | ck_r18_borrador_version               |
      | abet.r18_declaracion       | version_borrador | 0                                    | ck_r18_declaracion_version            |

  @spec022 @corte1 @US-262
  Esquema del escenario: La declaración exige el tipo coherente con la foto del semáforo
    Dado que la base V1_19 tiene la declaración 1 de 999001 en 2026-2
    Cuando un INSERT en abet.r18_declaracion_pi trae el PI 2.1 con tipo <tipo>, semáforo <semaforo>, logro 50,0 y meta 70,0
    Entonces la base <resultado>

    Ejemplos:
      | tipo                | semaforo | resultado                                                     |
      | BUENA_PRACTICA      | ROJO     | responde con la violación de ck_r18_declaracion_pi_coherencia |
      | OPORTUNIDAD_MEJORA  | VERDE    | responde con la violación de ck_r18_declaracion_pi_coherencia |
      | OPORTUNIDAD_MEJORA  | ROJO     | admite la fila                                                |
      | BUENA_PRACTICA      | VERDE    | admite la fila                                                |
      | OPORTUNIDAD_MEJORA  | nulo     | admite la fila                                                |

  @spec022 @corte1 @US-262
  Esquema del escenario: La base rechaza un PI ajeno al plan del curso y una fila sin su cabecera
    Dado que la base V1_19 tiene el borrador versión 1 y la declaración 1 de 999001 en 2026-2 y ningún borrador de 999002
    Cuando un INSERT en <tabla> trae <fila>
    Entonces la base responde con la violación de <restriccion>

    Ejemplos:
      | tabla                   | fila                                                              | restriccion                       |
      | abet.r18_borrador_pi    | el PI 3.1 en el borrador de 999001                                | fk_r18_borrador_pi_plan           |
      | abet.r18_declaracion_pi | el PI 3.1 en la declaración 1 de 999001                           | fk_r18_declaracion_pi_plan        |
      | abet.r18_borrador_pi    | el PI 1.1 de 999002, que no tiene borrador                        | fk_r18_borrador_pi_borrador       |
      | abet.r18_declaracion_pi | el PI 1.1 de la declaración 1 de 999001 con la asignatura 999002  | fk_r18_declaracion_pi_cabecera    |

  @spec022 @corte1 @US-262
  Escenario: La declaración de un curso de tres secciones guarda la foto de sus tres R-17
    Dado que la base V1_19 tiene la declaración 1 de 999001 en 2026-2 y las cargas 501, 502 y 503 con las declaraciones 701, 702 y 703
    Cuando se insertan en abet.r18_declaracion_seccion las filas 901 con 501 y 701, 902 con 502 y 702, y 903 con 503 y 703
    Entonces la base admite las tres filas
    Y cada fila trae la carrera AMB de su carga

  @spec022 @corte1 @US-262
  Esquema del escenario: La base rechaza una foto incoherente con el curso, la carga o el R-17 de la sección
    Dado que la base V1_19 tiene la declaración 1 de 999001 y la declaración 2 de 999002, las dos en 2026-2
    Cuando un INSERT en abet.r18_declaracion_seccion trae <fila>
    Entonces la base responde con la violación de <restriccion>

    Ejemplos:
      | fila                                                                                         | restriccion                                  |
      | la declaración 1, la sección 901 de 999002, su carga 601 y su declaración 801                | fk_r18_declaracion_seccion_seccion           |
      | la declaración 1, la sección 902, la carga 501 de la 901 y la declaración 701                | fk_r18_declaracion_seccion_carga             |
      | la declaración 1, la sección 902, su carga 502 y la declaración 701 de la carga 501          | fk_r18_declaracion_seccion_mejora            |
      | la declaración 2 de 999002, la sección 901 de 999001, su carga 501 y su declaración 701      | fk_r18_declaracion_seccion_declaracion       |
      | la declaración 1 con la sección 901 por segunda vez                                          | pk_r18_declaracion_seccion                   |
      | la declaración 1, la sección 901, su carga 501 y mejora_declaracion_id nulo                  | not null de mejora_declaracion_id            |

  @spec022 @corte1 @US-262
  Escenario: V1_19 actualiza el comentario del nombre de la cuenta para decir que sale en D13 del R-18 oficial
    Dado que la base V1_18 trae el comentario de acceso.usuario_autorizado.nombre de V1_16, que dice que solo sale en D10 del R-17
    # db/migration/V1_16__nombre_del_usuario.sql:31. El comentario de V1_16 no se edita, y un COMMENT ON COLUMN nuevo va en V1_19
    Cuando se aplica la migración V1_19
    Entonces el comentario de la columna dice que el nombre sale en D10 de «Cursos de Carrera» del R-17 y en D13 de «I_y_II» del R-18 oficial
    Y el comentario sigue diciendo que el nombre es un dato personal y que la aplicación solo lo lee
    # enmienda de BR-ACCESO-15 solo para D13 del R-18 oficial (cambio de diseño 8)

  @spec022 @corte2 @US-268
  Escenario: El rol de la aplicación escribe el análisis del curso sin DELETE
    Dado que la base V1_19 y db/plataforma/neon/crear_rol_app.sql corrido para el rol abet_app
    Entonces abet_app tiene SELECT en las cinco tablas de V1_19
    Y abet_app tiene INSERT de periodo_id, asignatura_id, version y actualizado_por, y UPDATE de version, actualizado_en y actualizado_por, en abet.r18_borrador
    # Enmienda del 2026-12-11 (K1). Antes decía «INSERT de periodo_id, asignatura_id, pi_id, causa y accion, y UPDATE de causa y accion».
    Y abet_app tiene INSERT de periodo_id, asignatura_id, pi_id, causa, accion, categorias_causa y categorias_accion, y UPDATE de causa, accion, categorias_causa y categorias_accion, en abet.r18_borrador_pi
    Y abet_app tiene INSERT de tabla completa en abet.r18_declaracion, abet.r18_declaracion_pi y abet.r18_declaracion_seccion
    Y abet_app no tiene UPDATE, DELETE ni TRUNCATE en esas tres tablas de la declaración
    Y la comprobación final de crear_rol_app.sql termina sin excepción

  @spec022 @corte2 @US-268
  Esquema del escenario: El rol de la aplicación no borra ni corrige lo que ya declaró
    Dado que la base V1_19 tiene el borrador versión 1 y la declaración 1 con su foto de 999001 en 2026-2
    Cuando abet_app ejecuta <sentencia>
    Entonces la base responde con permiso denegado y el SQLSTATE 42501

    Ejemplos:
      | sentencia                                                   |
      | DELETE FROM abet.r18_borrador                               |
      | DELETE FROM abet.r18_borrador_pi                            |
      | DELETE FROM abet.r18_declaracion                            |
      | DELETE FROM abet.r18_declaracion_pi                         |
      | DELETE FROM abet.r18_declaracion_seccion                    |
      | UPDATE abet.r18_declaracion_pi SET causa = 'Otra causa'     |
      | UPDATE abet.r18_declaracion SET declarada_por = 1           |
      | TRUNCATE abet.r18_borrador_pi                               |

  @spec022 @corte2 @US-268
  Escenario: crear_rol_app.sql se detiene si sobra un permiso de las tablas nuevas
    Dado que abet_app tiene además UPDATE de causa en abet.r18_declaracion_pi
    Cuando se aplica db/plataforma/neon/crear_rol_app.sql
    Entonces el archivo se detiene con un aviso que nombra la columna y no deja ningún cambio

  @spec022 @corte2 @US-268
  Escenario: crear_rol_app.sql sigue sirviendo en una base anterior a V1_19
    Dado que la base está en V1_18
    Cuando se aplica db/plataforma/neon/crear_rol_app.sql
    Entonces el archivo termina sin error y abet_app conserva exactamente los permisos de la spec 018
    Y el archivo no intenta ninguna concesión sobre abet.r18_borrador, que no existe
    # como el bloque de V1_15, que se condiciona con to_regclass (db/plataforma/neon/crear_rol_app.sql:139)

  @spec022 @corte2 @US-268
  Escenario: Q26 da 0 filas con un análisis del curso correcto
    Dado que la base V1_19 tiene la declaración 1 de 999001 con su foto de 3 secciones y el borrador versión 1
    Cuando abet_respaldo corre db/plataforma/neon/controles_neon.sql
    Entonces Q26 devuelve 0 filas
    Y el RESULTADO dice «Q01 a Q14, Q16 a Q24 y Q26 devuelven 0 filas.»
    Y Q25 sigue como informativa y no entra en la suma

  @spec022 @corte2 @US-268
  Esquema del escenario: Q26 avisa de un dato que la aplicación nunca deja y devuelve solo identificadores
    Dado que la base V1_19 tiene la declaración 1 de 999001 con su foto de 3 secciones, y el dueño de la base <preparacion>
    Cuando abet_respaldo corre db/plataforma/neon/controles_neon.sql
    Entonces Q26 devuelve 1 fila con el periodo_id y el asignatura_id de 999001 en 2026-2 y el motivo <motivo>
    Y la fila no trae la causa ni la acción
    Y el archivo termina con error

    Ejemplos:
      | preparacion                                                                          | motivo                           |
      | borra las tres filas de abet.r18_declaracion_seccion de la declaración 1             | R18_DECLARACION_SIN_FOTO         |
      | deja una sola fila en abet.r18_declaracion_seccion de la declaración 1               | R18_DECLARACION_DE_UNA_SECCION   |
      | suelta ck_r18_declaracion_pi_sin_codigos y escribe «Falta del alumno 99000003»       | R18_TEXTO_CON_CODIGO             |
    # el tercer caso repite el truco de pruebas.sql para Q16 y Q23, que suelta el CHECK dentro de la transacción (db/pruebas/pruebas.sql:1448-1470)

  @spec022 @corte2 @US-268
  Escenario: controles_neon.sql trae Q26 igual a la de pruebas.sql y la suma de ceros la incluye
    Dado que db/pruebas/pruebas.sql define Q26 en su lista de consultas de ceros
    Cuando la prueba compara el bloque de Q26 de db/plataforma/neon/controles_neon.sql con el de pruebas.sql
    Entonces los dos bloques son iguales, y el archivo trae un único \set q26 :ROW_COUNT
    Y la suma de ceros del archivo trae :q26 junto a las demás
    # la comparación existente está en db/pruebas/pruebas.sql:1792-1802

  @spec022 @corte2 @US-268
  Escenario: controles_neon.sql sigue sirviendo en una base sin V1_19
    Dado que la base está en V1_18
    Cuando abet_respaldo corre db/plataforma/neon/controles_neon.sql
    Entonces el archivo dice que Q26 espera a V1_19 y termina sin error
    Y el RESULTADO dice «Q01 a Q14 y Q16 a Q24 devuelven 0 filas.»


  # ------------------------------------------------------------------------------------------------------------------------
  # Enmienda del 2026-12-11 (J-173, K1). V1_19_1 clasifica el análisis del curso con las listas de V1_17.
  # ------------------------------------------------------------------------------------------------------------------------

  @spec022 @corte1 @US-262
  Escenario: V1_19_1 suma las listas de categorías al borrador y a la declaración del curso sin cambiar las filas anteriores
    Dado que la base V1_19 sin V1_19_1 tiene el borrador versión 1 y la declaración 1 con su foto de 999001 en 2026-2
    Cuando se aplica la migración V1_19_1
    Entonces abet.r18_borrador_pi y abet.r18_declaracion_pi traen las columnas categorias_causa y categorias_accion, de tipo text[], no nulas y con valor por defecto vacío
    Y las filas anteriores de las dos tablas conservan su causa y su acción y traen las dos listas vacías
    Y las otras tres tablas de V1_19 no traen ninguna columna cuyo nombre empiece por categorias
    Y el comentario de cada columna nueva dice que la lista queda vacía mientras la coordinación del curso no clasifica
    # una fila anterior queda «sin clasificar», y la declaración la admite porque las dos listas vacías cumplen ck_r18_declaracion_pi_clasificacion

  @spec022 @corte1 @US-262
  Esquema del escenario: La base rechaza una lista de categorías que no es canónica en el borrador y en la declaración del curso
    Dado que la base V1_19_1 tiene el borrador versión 1 y la declaración 1 de 999001 en 2026-2
    Cuando un INSERT en <tabla> trae <campo> igual a <valor>
    Entonces la base responde con la violación de <restriccion>

    Ejemplos:
      | tabla                      | campo             | valor                  | restriccion                          |
      | abet.r18_borrador_pi       | categorias_causa  | '{ALUMNOS,CONTENIDO}'  | ck_r18_borrador_pi_categorias        |
      | abet.r18_borrador_pi       | categorias_accion | '{OTRA}'               | ck_r18_borrador_pi_categorias        |
      | abet.r18_borrador_pi       | categorias_causa  | '{ALUMNOS,ALUMNOS}'    | ck_r18_borrador_pi_categorias        |
      | abet.r18_declaracion_pi    | categorias_causa  | '{ALUMNOS,CONTENIDO}'  | ck_r18_declaracion_pi_categorias     |
      | abet.r18_declaracion_pi    | categorias_accion | '{OTRA}'               | ck_r18_declaracion_pi_categorias     |
      | abet.r18_declaracion_pi    | categorias_causa  | '{ALUMNOS,ALUMNOS}'    | ck_r18_declaracion_pi_categorias     |
    # abet.categorias_canonicas() rechaza el desorden, el código ajeno y el repetido, como en las dos tablas de V1_17

  @spec022 @corte1 @US-262
  Esquema del escenario: La declaración del curso trae las dos listas llenas o las dos vacías
    Dado que la base V1_19_1 tiene la declaración 1 de 999001 en 2026-2
    Cuando un INSERT en abet.r18_declaracion_pi trae categorias_causa <causa> y categorias_accion <accion>
    Entonces la base <resultado>

    Ejemplos:
      | causa         | accion                  | resultado                                                          |
      | '{ALUMNOS}'   | '{}'                    | responde con la violación de ck_r18_declaracion_pi_clasificacion   |
      | '{}'          | '{CONTENIDO}'           | responde con la violación de ck_r18_declaracion_pi_clasificacion   |
      | '{ALUMNOS}'   | '{CONTENIDO,METODOLOGIA}' | admite la fila                                                   |
      | '{}'          | '{}'                    | admite la fila                                                     |

  @spec022 @corte1 @US-262
  Escenario: El borrador del curso admite una sola lista llena
    Dado que la base V1_19_1 tiene el borrador versión 1 de 999001 en 2026-2
    Cuando un INSERT en abet.r18_borrador_pi trae categorias_causa '{ALUMNOS}' y categorias_accion '{}'
    Entonces la base admite la fila del borrador con categorias_causa {ALUMNOS} y categorias_accion vacía
    # J-117. El borrador es parcial, y la exigencia de clasificar es de la ruta 31 con EXIGIR_CLASIFICACION

  @spec022 @corte2 @US-268
  Escenario: crear_rol_app.sql se detiene si sobra un permiso de las listas del curso
    Dado que abet_app tiene además UPDATE de categorias_causa en abet.r18_declaracion_pi
    Cuando se aplica db/plataforma/neon/crear_rol_app.sql
    Entonces el archivo se detiene con un aviso que nombra la columna abet.r18_declaracion_pi.categorias_causa y no deja ningún cambio

  @spec022 @corte2 @US-268
  Escenario: crear_rol_app.sql sigue sirviendo en una base con V1_19 y sin V1_19_1
    Dado que la base está en V1_19 sin V1_19_1
    Cuando se aplica db/plataforma/neon/crear_rol_app.sql
    Entonces el archivo termina sin error y abet_app conserva exactamente los permisos de V1_19
    Y el archivo no intenta ninguna concesión sobre las listas de categorías del curso, que no existen
    # como el bloque de V1_17, que se condiciona con to_regprocedure (db/plataforma/neon/crear_rol_app.sql:151-156)

