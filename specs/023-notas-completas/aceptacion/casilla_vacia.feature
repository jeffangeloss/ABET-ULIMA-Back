# language: es
#
# Escenarios de aceptación de US-289, US-290, US-298 y US-299 de la spec 023-notas-completas (épica EP-23, propuesta). Con la
# regla 3 del conjunto de la carga, TRATO_SIN_EVIDENCIA, DEFINIDA en NO_SE_ADMITE, una celda de PI vacía rechaza la
# fila de ese estudiante con el motivo NIVEL_VACIO y efecto RECHAZA_FILA, igual que «Needs Grading» (D-01).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999. El export sintetico_20262_450002_410.xlsx trae 11 filas, los PI 5.1, 5.2 y 5.3, y el código 99000002 en la
# fila 3. Ninguna cifra sale de un export real.
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ y se reutilizan con el mismo texto que en las specs 001,
#   004, 015 y 017.
# - «(paso nuevo)» marca el paso que no existe en develop (593d7f7) y que nace con T420 de tasks.md.
# - «(paso ampliado)» marca un paso existente cuya expresión se amplía, como la base con las migraciones hasta V1_20.
# - R-PRUEBA-NOTAS-COMPLETAS existe solo en la base de prueba, en las carreras AMB e IND, en BORRADOR, con
#   NIVEL_ESPERADO 3, META_LOGRO 0,80 y TRATO_SIN_EVIDENCIA DEFINIDOS y CORTE_ROJO y CONVERSION_NIVEL_0_1 en PENDIENTE,
#   como quedan los dos R-2026-BORRADOR de Neon después del guion de US-297.

Característica: La celda de PI vacía rechaza la fila cuando la regla 3 no admite la falta de evidencia
  Como profesor que sube el export de su sección, quiero que una celda de PI vacía rechace la fila de ese estudiante
  con un motivo claro mientras el conjunto de reglas de la carrera exija un nivel de 1 a 4 en cada PI, para corregir
  el export antes de que el estudiante quede sin evidencia en el R-17.

  Antecedentes:
    # (paso ampliado) La expresión de la base acepta hasta V1_20.
    Dado una base PostgreSQL 18 desechable con las migraciones V1_01 a V1_20 y los datos de db/datos/periodo_2026_2_inventado.sql
    # (paso nuevo)
    Y el conjunto de reglas "R-PRUEBA-NOTAS-COMPLETAS" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA DEFINIDO en "NO_SE_ADMITE"
    Y la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "2026-2", CONJUNTO_REGLAS "R-PRUEBA-NOTAS-COMPLETAS" y GUARDIA_DATOS_INVENTADOS "1"
    Y plan_medicion registra los PI 5.1, 5.2 y 5.3 para la asignatura "450002" en "2026-2"
    Y "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y acceso.docente_seccion le asigna la sección 410 de "450002" en "2026-2"
    Y la sección 410 no tiene ninguna carga

  # US-289. La fila sale entera, como con un nivel inválido, y el resto de la sección se publica.

  @spec023 @corte1 @US-289
  Escenario: Una celda de PI vacía rechaza la fila completa con NIVEL_VACIO
    Dado una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3
    Cuando el profesor sube esa copia a la sección 410
    Entonces la respuesta es 201 y su cuerpo trae estado "PUBLICADA", filas_leidas 11, filas_aceptadas 10 y filas_rechazadas 1
    Y abet.rechazo_fila tiene 1 fila de esa carga con motivo "NIVEL_VACIO", efecto "RECHAZA_FILA", fila_origen 3 y la carga_columna_id del PI 5.2
    Y abet.medicion tiene 30 filas de esa carga y ninguna de la fila_origen 3
    # (paso nuevo)
    Y ninguna medición de esa carga tiene estado_evidencia "SIN_EVIDENCIA"
    Y abet.v_r17_por_pi de esa carga da pct_logro_sobre_calificados 60,0 en 5.1, 60,0 en 5.2 y 70,0 en 5.3

  # La primera celda inválida en el orden de las columnas del archivo decide el motivo (BR-CARGA-15), también entre una celda vacía y
  # otra que no es un nivel.
  @spec023 @corte1 @US-289
  Esquema del escenario: La primera celda inválida de la fila decide el motivo
    Dado una copia de "sintetico_20262_450002_410.xlsx" con "<primera>" en la columna "5.1" y "<segunda>" en la columna "5.2" de la fila 3
    Cuando el profesor sube esa copia a la sección 410
    Entonces la respuesta es 201 y su cuerpo trae estado "PUBLICADA", filas_leidas 11, filas_aceptadas 10 y filas_rechazadas 1
    Y abet.rechazo_fila tiene 1 fila de esa carga con motivo "<motivo>", efecto "RECHAZA_FILA", fila_origen 3 y la carga_columna_id del PI <pi>

    Ejemplos:
      | primera       | segunda       | motivo            | pi  |
      |               | Needs Grading | NIVEL_VACIO       | 5.1 |
      | Needs Grading |               | NIVEL_NO_NUMERICO | 5.1 |
      | 3             |               | NIVEL_VACIO       | 5.2 |
      |               |               | NIVEL_VACIO       | 5.1 |

  # Sin filas aceptadas la carga no se publica, por el camino vigente de BR-CARGA-16, sin un motivo de carga nuevo.
  @spec023 @corte1 @US-289
  Escenario: Una columna de PI vacía en todas las filas deja la carga sin publicar
    Dado una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.3 vacía en todas las filas
    Cuando el profesor sube esa copia a la sección 410
    Entonces la respuesta es 201 y su cuerpo trae estado "RECHAZADA", filas_leidas 11, filas_aceptadas 0 y filas_rechazadas 11
    # (paso nuevo)
    Y abet.rechazo_fila tiene 11 filas de esa carga con motivo "NIVEL_VACIO", efecto "RECHAZA_FILA" y la carga_columna_id del PI 5.3
    Y abet.medicion tiene 0 filas de esa carga
    # (paso nuevo)
    Y abet.rechazo_fila no tiene ninguna fila de esa carga con motivo "SIN_CALIFICACIONES"

  # El aviso del puntaje máximo sigue, porque una celda vacía no pone ningún nivel fuera de 1 a 4 (AD-363). En el
  # export inventado la columna 5.3 declara 20 puntos.
  @spec023 @corte1 @US-289
  Escenario: Una celda vacía no quita el aviso del puntaje máximo de su PI
    Dado una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.3 vacía en la fila 3
    Cuando el profesor sube esa copia a la sección 410
    Entonces la respuesta es 201 y su cuerpo trae estado "PUBLICADA", filas_leidas 11, filas_aceptadas 10 y filas_rechazadas 1
    Y abet.rechazo_fila tiene 1 fila de esa carga con motivo "NIVEL_VACIO", efecto "RECHAZA_FILA", fila_origen 3 y la carga_columna_id del PI 5.3
    Y el cuerpo trae conjunto_reglas "R-PRUEBA-NOTAS-COMPLETAS", provisional verdadero y 1 aviso con motivo "PUNTAJE_MAXIMO_DISTINTO" y PI "5.3"

  # BR-CARGA-17. El rechazo nuevo hereda la regla de no guardar el código ni el valor leído.
  @spec023 @corte1 @US-289
  Escenario: El rechazo NIVEL_VACIO no guarda ni devuelve el código del estudiante
    Dado una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3
    Cuando el profesor sube esa copia a la sección 410
    # (paso nuevo)
    Entonces ni el cuerpo de la respuesta ni las filas de abet.rechazo_fila de esa carga contienen el texto "99000002"
    # (paso nuevo)
    Y ningún rechazo del cuerpo trae un campo valor ni valor_leido

  # US-290. El mensaje sigue la forma de NIVEL_FUERA_DE_ESCALA y NIVEL_NO_NUMERICO de abet_carga/constancia.py, con
  # «también de» los otros PI del plan de la carga, no las otras celdas vacías de la fila (AD-361). El texto es
  # propuesta de J-179 y entra a specs/020-textos-sin-ia/textos.md con T404.

  @spec023 @corte1 @US-290
  Esquema del escenario: El mensaje del rechazo nombra la fila y el primer PI vacío
    Dado una copia de "sintetico_20262_450002_410.xlsx" <cambio>
    Cuando el profesor sube esa copia a la sección 410
    Entonces el cuerpo de la respuesta trae el rechazo con fila 3, PI "<pi>", motivo "NIVEL_VACIO" y el mensaje "<mensaje>"

    Ejemplos:
      | cambio                                                                | pi  | mensaje                                                                                 |
      | con la columna 5.2 vacía en la fila 3                                 | 5.2 | Fila 3, PI 5.2, celda sin nivel. La fila completa queda fuera, también de 5.1 y 5.3. |
      | con "" en la columna "5.1" y "" en la columna "5.3" de la fila 3      | 5.1 | Fila 3, PI 5.1, celda sin nivel. La fila completa queda fuera, también de 5.2 y 5.3. |

  @spec023 @corte1 @US-290
  Escenario: La constancia de la carga guarda el mismo mensaje
    Dado que una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3 está subido a la sección 410 con respuesta 201 y su carga_id
    # (paso nuevo)
    Cuando se pide la constancia de esa carga
    # (paso nuevo)
    Entonces la constancia trae 1 rechazo con motivo "NIVEL_VACIO" y el mensaje "Fila 3, PI 5.2, celda sin nivel. La fila completa queda fuera, también de 5.1 y 5.3."
    # (paso nuevo)
    Y ningún mensaje de la constancia nombra Blackboard

  # US-298. El conteo de J-95 de la cabecera de la ruta 13 suma la fila rechazada por la celda vacía, porque su código
  # es válido y no repetido, así que es un estudiante que falta.

  @spec023 @corte1 @US-298
  Esquema del escenario: La cabecera de la ruta 13 cuenta la fila rechazada por la celda vacía como un alumno que falta
    Dado que <archivo> está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces la respuesta trae alumnos_rechazados_por_nota <por_nota> y filas_rechazadas_por_codigo <por_codigo> como enteros

    Ejemplos:
      | archivo                                                                                                        | por_nota | por_codigo |
      | una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3                           | 1        | 0          |
      | una copia de "sintetico_20262_450002_410.xlsx" con "" en la columna "5.1" y "" en la columna "5.2" de la fila 3 | 1        | 0          |
      | una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en las filas 2 y 6                     | 2        | 0          |

  @spec023 @corte1 @US-298
  Escenario: La celda vacía y el nivel inválido de dos estudiantes suman en la misma clave
    # (paso nuevo) Dos cambios en una misma copia, la celda vacía de la fila 3 y «Needs Grading» de la fila 5, porque con los dos en una sola fila manda la primera y solo habría un rechazo.
    Dado que una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.1 vacía en la fila 3 y "Needs Grading" en la columna "5.2" de la fila 5 está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces la respuesta trae alumnos_rechazados_por_nota 2 y filas_rechazadas_por_codigo 0 como enteros
    Y la respuesta trae solo carga_id, estado, provisional, conjunto_reglas, conjunto_reglas_estado, parametros_pendientes, meta_pct, corte_rojo_pct, alumnos_rechazados_por_nota, filas_rechazadas_por_codigo e indicadores

  # US-299. Un reemplazo se valida con el conjunto vigente de la sección.

  @spec023 @corte1 @US-299
  Escenario: El reemplazo con una celda vacía publica sin esa fila
    Dado la carga A PUBLICADA de "sintetico_20262_450002_410.xlsx" en la sección 410
    Y una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3
    # (paso nuevo) La misma petición de reemplazo de la spec 001 con la copia del paso anterior.
    Cuando se envía POST /api/secciones/{sección 410}/cargas?reemplaza={A} con esa copia
    Entonces la API responde 201 con la constancia de una carga B en estado "PUBLICADA"
    Y la carga B tiene filas_leidas 11, filas_aceptadas 10, filas_rechazadas 1, 30 mediciones y reemplaza_carga_id igual a A
    # (paso nuevo) Forma corta del paso de la spec 001, que además cuenta mediciones y rechazos de la carga A.
    Y la carga A queda en estado "REEMPLAZADA"
    # (paso nuevo)
    Y la cabecera de la ruta 13 de la carga B trae alumnos_rechazados_por_nota 1
