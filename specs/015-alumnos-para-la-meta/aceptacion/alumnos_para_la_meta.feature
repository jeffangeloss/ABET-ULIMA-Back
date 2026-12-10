# language: es
#
# Escenarios de aceptación de US-124 de la spec 015-alumnos-para-la-meta (épica EP-15, propuesta). Cada indicador de
# las rutas 12 y 13 trae cuántos alumnos pide la meta, cuántos le faltaron a la sección y por cuántos la pasó, con la
# misma regla del R-17.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999.
#
# Vocabulario de los pasos.
# - alumnos_para_la_meta es el menor n entre 0 y calificados cuyo ROUND(100 × n / calificados, 1) llega a meta_pct,
#   con el mismo redondeo de numeric que abet.v_r17_por_pi (J-96). La meta entra como el Decimal de la vista, nunca
#   como el número de punto flotante de cifra().
# - faltan_para_la_meta es alumnos_para_la_meta menos logrados, o 0, y pasa_la_meta_por es logrados menos
#   alumnos_para_la_meta, o 0. Las tres claves son nulas si y solo si en_meta es nulo.
# - Las cifras de la 412 y de la 410 de 450002 son las de semaforo.feature y resultados.feature, recalculadas en
#   revision-historias.md.

Característica: Cuántos alumnos pide la meta en cada indicador
  Como profesor que acaba de subir su export, quiero que el sistema diga cuántos alumnos pedía la meta, cuántos le
  faltaron a mi sección y por cuántos la pasó, calculados como el R-17, para entender la distancia a la meta en
  personas y no solo en un porcentaje.

  @spec015 @corte1 @US-124
  Esquema del escenario: La 412 de 450002 trae cuántos alumnos pide la meta, cuántos faltan y por cuántos la pasa
    Dado que "docente.varias@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_412.xlsx" está subido a la sección 412 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces el indicador <pi> trae logrados <logrados>, calificados 11, meta_pct 80.0 y en_meta <en_meta>
    Y trae alumnos_para_la_meta 9, faltan_para_la_meta <faltan> y pasa_la_meta_por <pasa> como enteros

    Ejemplos:
      | pi  | logrados | en_meta   | faltan | pasa |
      | 5.1 | 9        | verdadero | 0      | 0    |
      | 5.2 | 6        | falso     | 3      | 0    |
      | 5.3 | 10       | verdadero | 0      | 1    |

  @spec015 @corte1 @US-124
  Escenario: Las rutas 12 y 13 dan las mismas tres cifras de la meta
    Dado que "docente.varias@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_412.xlsx" está subido a la sección 412 con respuesta 201 y su carga_id
    Cuando se envían GET /api/cargas/{carga_id}/indicadores y GET /api/resultados?periodo=2026-2
    Entonces cada indicador de la sección 412 trae en las dos respuestas los mismos alumnos_para_la_meta, faltan_para_la_meta y pasa_la_meta_por

  # Con R-PRUEBA-APROBADO el nivel esperado es 2 y la meta 70 %. 8 de 11 da 72,7 % y 7 de 11 da 63,6 %.
  @spec015 @corte1 @US-124 @reglas_aprobadas_de_prueba
  Escenario: Con otro nivel esperado y otra meta la cifra sale del conjunto de reglas
    Dado que la base tiene el conjunto "R-PRUEBA-APROBADO" de Ambiental en estado "APROBADO" con META_LOGRO 0,70, NIVEL_ESPERADO 2, CORTE_ROJO 0,50, TRATO_SIN_EVIDENCIA "SE_EXCLUYE_DEL_DENOMINADOR" y la conversión de sus 4 niveles, como en el caso A03 de pruebas.sql
    Y la API configurada con CONJUNTO_REGLAS "R-PRUEBA-APROBADO"
    Y que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_410.xlsx" está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/resultados?periodo=2026-2
    Entonces 5.1, 5.2 y 5.3 de la sección 410 traen nivel_esperado 2, logrados 10, calificados 11 y meta_pct 70.0
    Y traen alumnos_para_la_meta 8, faltan_para_la_meta 0 y pasa_la_meta_por 2

  # 2 de 3 da 66,666… y ROUND lo deja en 66,7, así que la meta de 66,7 % pide 2 y no 3, que daría un techo de
  # 0,667 × 3. 13 de 16 da 81,25 y ROUND de numeric lo sube a 81,3, mientras un número de punto flotante lo deja en
  # 81,2 y pediría 14. 17 de 21 da 80,95…, que ROUND deja en 81,0.
  @spec015 @corte1 @US-124
  Esquema del escenario: El número que pide la meta usa el redondeo del R-17
    Dado un indicador con <calificados> calificados y una meta de <meta> %
    Cuando se calcula alumnos_para_la_meta con la función del Back
    Entonces la función pide <pide> alumnos
    Y en_meta con <pide> logrados es verdadero y con <menos_uno> logrados es falso

    Ejemplos:
      | calificados | meta  | pide | menos_uno |
      | 3           | 66.7  | 2    | 1         |
      | 16          | 81.3  | 13   | 12        |
      | 21          | 81.0  | 17   | 16        |
      | 22          | 80.0  | 18   | 17        |
      | 11          | 80.0  | 9    | 8         |
      | 10          | 100.0 | 10   | 9         |

  @spec015 @corte1 @US-124
  Escenario: Con una meta de 0 % la meta pide 0 alumnos y nadie le falta
    Dado un indicador con 10 calificados, 0 logrados y una meta de 0.0 %
    Cuando se calcula alumnos_para_la_meta con la función del Back
    Entonces la función pide 0 alumnos, faltan_para_la_meta es 0 y pasa_la_meta_por es 0

  @spec015 @corte1 @US-124
  Escenario: La cifra coincide con la meta que decide PostgreSQL en todas las combinaciones
    Dado la base de prueba con abet.v_r17_por_pi
    Cuando se compara, para calificados de 1 a 60, logrados de 0 a calificados y metas de 50,0 a 100,0 en pasos de 0,1, la cifra de la función con ROUND(100.0 × logrados / calificados, 1) >= meta calculado en PostgreSQL
    Entonces ninguna combinación difiere
    Y la comparación usa la meta como numeric y no como número de punto flotante

  @spec015 @corte1 @US-124
  Escenario: Un indicador sin calificaciones trae las tres cifras nulas y no un fracaso inventado
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.3 vacía en todas las filas está subida a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces el indicador 5.3 trae calificados 0, en_meta nulo, alumnos_para_la_meta nulo, faltan_para_la_meta nulo y pasa_la_meta_por nulo
    Y los indicadores 5.1 y 5.2 traen sus tres cifras enteras

  @spec015 @corte1 @US-124
  Escenario: Con la meta sin definir ningún indicador trae cifras de la meta
    Dado que la base tiene el conjunto "R-PRUEBA-SIN-META" de Ambiental en estado "BORRADOR" con NIVEL_ESPERADO 3 en DEFINIDO y META_LOGRO en PENDIENTE, y la API configurada con ese CONJUNTO_REGLAS
    Y que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_410.xlsx" está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces cada indicador trae en_meta nulo y alumnos_para_la_meta, faltan_para_la_meta y pasa_la_meta_por nulos
    Y la API responde 200 y no 500

  # Cambio del 2026-12-10 (spec 021, US-241, BR-MEJORA-26). La ruta 13 suma descripcion_pi y llega a 20 claves, y la ruta 12
  # sigue con las suyas. El título del escenario no cambia. Su paso decía «Y cada indicador de la ruta 13 trae esas mismas
  # claves más semaforo, hallazgo y tipo_registro».
  @spec015 @corte1 @US-124
  Escenario: Las rutas 12 y 13 traen solo su lista cerrada de claves con las tres nuevas
    Dado que "docente.varias@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_412.xlsx" está subido a la sección 412 con respuesta 201 y su carga_id
    Cuando se envían GET /api/cargas/{carga_id}/indicadores y GET /api/resultados?periodo=2026-2
    Entonces cada indicador de la ruta 12 trae solo las claves de BR-RESULTADOS-09 más alumnos_para_la_meta, faltan_para_la_meta y pasa_la_meta_por
    Y cada indicador de la ruta 13 trae esas mismas claves más semaforo, hallazgo, tipo_registro y descripcion_pi
    Y ningún valor de las tres claves nuevas es un texto, un código, un nombre o un correo
