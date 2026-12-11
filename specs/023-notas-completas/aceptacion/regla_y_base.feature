# language: es
#
# Escenarios de aceptación de US-294, US-296 y US-297 de la spec 023-notas-completas (épica EP-23, propuesta). La
# regla 3 queda DEFINIDA en NO_SE_ADMITE sin aprobar el conjunto, la migración V1_20 amplía las dos listas cerradas y
# un guion de db/datos/ fija el valor en los dos R-2026-BORRADOR.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999.
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ con el mismo texto que en las specs 001, 004 y 017.
# - «(paso nuevo)» y «(paso ampliado)» siguen la convención de casilla_vacia.feature.
# - La base de los escenarios de US-296 y US-297 es el PostgreSQL 18 desechable de la suite, nunca Neon ni el clúster
#   compartido de localhost:5432. V1_19 es de la spec 022, y Flyway admite el hueco de versión en una base nueva, así
#   que estos escenarios corren antes y después de que V1_19 llegue a develop (AD-368).
# - El guion db/datos/regla_3_notas_completas.sql corre en seco salvo con -v aplicar=1 y sigue la marca de entorno de
#   BR-PERIODO-08, como db/datos/plan_ambiental_2026_2.sql. Sus avisos son propuesta.

Característica: La regla 3 definida y la base que la admite
  Como coordinación de Ambiental e Industrial, quiero que la regla 3 figure como definida en el conjunto de mi carrera
  y que la base la admita, para ver que el sistema ya exige el nivel y que lo único pendiente es aprobar el conjunto.

  # US-294. El conjunto sigue en BORRADOR, así que el R-17 sigue PROVISIONAL (BR-R17-05), y TRATO_SIN_EVIDENCIA sale de
  # parametros_pendientes. Ningún texto muestra el valor de la regla (AD-367).

  @spec023 @corte1 @US-294
  Escenario: Con la regla 3 definida y el conjunto en borrador el R-17 sigue provisional
    # (paso ampliado)
    Dado una base PostgreSQL 18 desechable con las migraciones V1_01 a V1_20 y los datos de db/datos/periodo_2026_2_inventado.sql
    # (paso nuevo)
    Y el conjunto de reglas "R-PRUEBA-NOTAS-COMPLETAS" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA DEFINIDO en "NO_SE_ADMITE"
    Y la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "2026-2", CONJUNTO_REGLAS "R-PRUEBA-NOTAS-COMPLETAS" y GUARDIA_DATOS_INVENTADOS "1"
    Y plan_medicion registra los PI 5.1, 5.2 y 5.3 para la asignatura "450002" en "2026-2"
    Y "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y acceso.docente_seccion le asigna la sección 410 de "450002" en "2026-2"
    Y que "sintetico_20262_450002_410.xlsx" está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la hoja "Cursos de Carrera" muestra bajo el título una franja que contiene "PROVISIONAL" y "Las reglas de la carrera aún no están aprobadas."
    # (paso nuevo)
    Y abet.v_r17_por_pi devuelve 3 filas de ese carga_id con provisional verdadero y trato_sin_evidencia "NO_SE_ADMITE"
    # (paso nuevo)
    Y la hoja "Constancia" no nombra TRATO_SIN_EVIDENCIA entre los parámetros pendientes

  @spec023 @corte1 @US-294
  Escenario: Las rutas de resultados dejan de listar la regla 3 entre los parámetros pendientes
    # (paso ampliado)
    Dado una base PostgreSQL 18 desechable con las migraciones V1_01 a V1_20 y los datos de db/datos/periodo_2026_2_inventado.sql
    # (paso nuevo)
    Y el conjunto de reglas "R-PRUEBA-NOTAS-COMPLETAS" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA DEFINIDO en "NO_SE_ADMITE"
    Y la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "2026-2", CONJUNTO_REGLAS "R-PRUEBA-NOTAS-COMPLETAS" y GUARDIA_DATOS_INVENTADOS "1"
    Y plan_medicion registra los PI 5.1, 5.2 y 5.3 para la asignatura "450002" en "2026-2"
    Y "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y acceso.docente_seccion le asigna la sección 410 de "450002" en "2026-2"
    Y que "sintetico_20262_450002_410.xlsx" está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/resultados?periodo=2026-2
    Entonces la sección 410 de "450002" trae provisional verdadero, conjunto_reglas_estado "BORRADOR" y parametros_pendientes con CONVERSION_NIVEL_0_1 y CORTE_ROJO

  # US-296. Una sola migración amplía las dos listas cerradas y no toca datos.

  @spec023 @corte1 @US-296
  Esquema del escenario: La base V1_20 admite el motivo y el valor nuevos
    # (paso nuevo)
    Dado que la base V1_20 tiene una carga PUBLICADA de la 410 con su columna del PI 5.2
    Cuando un INSERT en <tabla> trae <campos>
    # (paso nuevo)
    Entonces la base acepta la fila

    Ejemplos:
      | tabla                | campos                                                                           |
      | abet.rechazo_fila    | motivo NIVEL_VACIO, efecto RECHAZA_FILA, fila_origen 3 y la columna del PI 5.2   |
      | abet.parametro_valor | clave TRATO_SIN_EVIDENCIA, estado DEFINIDO y valor_texto NO_SE_ADMITE            |

  @spec023 @corte1 @US-296
  Esquema del escenario: La base V1_20 sigue rechazando lo que no está en sus listas
    Dado que la base V1_20 tiene una carga PUBLICADA de la 410 con su columna del PI 5.2
    Cuando un INSERT en <tabla> trae <campos>
    Entonces la base responde con la violación de <restriccion>

    Ejemplos:
      | tabla                | campos                                                                  | restriccion                 |
      | abet.rechazo_fila    | motivo OTRO_MOTIVO, efecto RECHAZA_FILA y fila_origen 3                 | ck_rechazo_fila_motivo      |
      | abet.parametro_valor | clave TRATO_SIN_EVIDENCIA, estado DEFINIDO y valor_texto OTRO           | ck_parametro_valor_trato    |
      | abet.parametro_valor | clave TRATO_SIN_EVIDENCIA, estado PENDIENTE y valor_texto NO_SE_ADMITE  | ck_parametro_valor_pendiente |

  @spec023 @corte1 @US-296
  Escenario: V1_20 no reescribe las cargas publicadas
    # (paso nuevo)
    Dado una base PostgreSQL 18 desechable en V1_18 con la carga PUBLICADA de "sintetico_20262_450002_410.xlsx" en la sección 410 y sus 33 mediciones CALIFICADO
    # (paso nuevo)
    Cuando se aplican las migraciones pendientes hasta V1_20
    # (paso nuevo)
    Entonces abet.medicion conserva 33 filas de esa carga, todas con estado_evidencia "CALIFICADO"
    # (paso nuevo)
    Y la carga conserva su conjunto_reglas_id y su estado "PUBLICADA"
    # (paso nuevo)
    Y el comentario de abet.rechazo_fila.motivo nombra NIVEL_VACIO entre los motivos con RECHAZA_FILA

  # US-297. El guion fija el valor en los dos R-2026-BORRADOR, que crean V1_06 (AMB) y V1_13 (IND).

  @spec023 @corte1 @US-297
  Escenario: El guion en seco informa y no escribe
    # (paso nuevo)
    Dado una base PostgreSQL 18 desechable en V1_20 con la marca abet.entorno "preview" y los dos R-2026-BORRADOR con TRATO_SIN_EVIDENCIA en PENDIENTE
    # (paso nuevo)
    Cuando se corre db/datos/regla_3_notas_completas.sql sin -v aplicar=1
    # (paso nuevo)
    Entonces el guion termina sin error y avisa «Conjuntos que cambian: 2.» y «En seco: no se escribió nada.»
    # (paso nuevo)
    Y TRATO_SIN_EVIDENCIA sigue en PENDIENTE en los dos R-2026-BORRADOR

  @spec023 @corte1 @US-297
  Escenario: El guion aplicado define la regla 3 en los dos conjuntos y repetirlo no cambia nada
    Dado una base PostgreSQL 18 desechable en V1_20 con la marca abet.entorno "preview" y los dos R-2026-BORRADOR con TRATO_SIN_EVIDENCIA en PENDIENTE
    # (paso nuevo)
    Cuando se corre db/datos/regla_3_notas_completas.sql con -v aplicar=1 dos veces
    # (paso nuevo)
    Entonces TRATO_SIN_EVIDENCIA queda DEFINIDO con valor_texto "NO_SE_ADMITE" en el R-2026-BORRADOR de AMB y en el de IND
    # (paso nuevo)
    Y NIVEL_ESPERADO, META_LOGRO, CORTE_ROJO y CONVERSION_NIVEL_0_1 de los dos conjuntos no cambian
    # (paso nuevo)
    Y la segunda corrida avisa «Conjuntos que cambian: 0.» y abet.parametro_valor no gana ninguna fila

  @spec023 @corte1 @US-297
  Esquema del escenario: El guion se detiene sin escribir cuando la base no está lista
    # (paso nuevo)
    Dado una base PostgreSQL 18 desechable <estado>
    Cuando se corre db/datos/regla_3_notas_completas.sql con -v aplicar=1
    # (paso nuevo)
    Entonces el guion termina con error y el aviso «<aviso>»
    # (paso nuevo)
    Y abet.parametro_valor queda igual que antes de la corrida

    Ejemplos:
      | estado                                                                                          | aviso                                                                     |
      | en V1_18 con la marca abet.entorno "preview"                                                    | Falta la migración V1_20. No se escribió nada.                            |
      | en V1_20 con la marca abet.entorno "preview" y el R-2026-BORRADOR de AMB en estado APROBADO     | El conjunto R-2026-BORRADOR de AMB no está en BORRADOR. No se escribió nada. |
      | en V1_20 con la marca abet.entorno "production" y sin -v principal=1                            | La rama principal pide -v principal=1. No se escribió nada.               |
