# language: es
#
# Escenarios de aceptación de US-293, US-295 y US-299 de la spec 023-notas-completas (épica EP-23, propuesta). Un
# conjunto de reglas que no fija TRATO_SIN_EVIDENCIA en NO_SE_ADMITE sigue cargando la celda vacía como SIN_EVIDENCIA,
# como hoy, y la vista calcula pct_logro_segun_regla también con el valor nuevo.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999.
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ con el mismo texto que en las specs 001 y 004.
# - «(paso nuevo)» y «(paso ampliado)» siguen la convención de casilla_vacia.feature.
# - R-PRUEBA-TRATO existe solo en la base de prueba, en AMB e IND, en BORRADOR, con NIVEL_ESPERADO 3 y META_LOGRO 0,80
#   DEFINIDOS, y cambia solo TRATO_SIN_EVIDENCIA según cada escenario.
# - Las cifras de la copia con la columna 5.2 vacía en la fila 3 son las del escenario «Una celda de PI vacía se carga
#   como SIN_EVIDENCIA y no rechaza la fila» de specs/001-mvp-carga-r17/aceptacion/carga.feature, que no cambia. En el
#   PI 5.2 quedan 6 estudiantes en nivel 3 o más, 10 calificados y 1 sin evidencia, así que el porcentaje sobre
#   calificados es 60,0 y sobre el total 54,5.

Característica: Sin la regla de notas completas la carga sigue como hoy
  Como profesor de una carrera cuyo conjunto de reglas no exige un nivel en cada PI, quiero seguir subiendo con celdas
  vacías como hoy, para no quedar bloqueado por una regla que la carrera no adoptó.

  Antecedentes:
    # (paso ampliado)
    Dado una base PostgreSQL 18 desechable con las migraciones V1_01 a V1_20 y los datos de db/datos/periodo_2026_2_inventado.sql
    Y plan_medicion registra los PI 5.1, 5.2 y 5.3 para la asignatura "450002" en "2026-2"
    Y "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y acceso.docente_seccion le asigna la sección 410 de "450002" en "2026-2"
    Y la sección 410 no tiene ninguna carga

  # US-293. Los escenarios de las specs 003, 004, 005, 015, 017, 020 y 021 que suben celdas vacías siguen con
  # R-2026-BORRADOR en PENDIENTE y no cambian. Este esquema prueba además los dos valores DEFINIDOS anteriores.

  @spec023 @corte1 @US-293
  Esquema del escenario: Una celda vacía se carga como SIN_EVIDENCIA con cualquier otro trato
    # (paso nuevo)
    Dado el conjunto de reglas "R-PRUEBA-TRATO" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA <trato>
    Y la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "2026-2", CONJUNTO_REGLAS "R-PRUEBA-TRATO" y GUARDIA_DATOS_INVENTADOS "1"
    Y una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3
    Cuando el profesor sube esa copia a la sección 410
    Entonces la respuesta es 201 y su cuerpo trae estado "PUBLICADA", filas_leidas 11, filas_aceptadas 11 y filas_rechazadas 0
    Y abet.medicion tiene 33 filas de esa carga
    Y la medición de 99000002 en el PI 5.2 tiene estado_evidencia "SIN_EVIDENCIA" y nivel_original nulo
    # (paso nuevo)
    Y abet.v_r17_por_pi del PI 5.2 de esa carga da pct_logro_segun_regla <segun_regla>

    Ejemplos:
      | trato                                        | segun_regla |
      | PENDIENTE                                    | nulo        |
      | DEFINIDO en "CUENTA_COMO_NO_LOGRADO"         | 54,5        |
      | DEFINIDO en "SE_EXCLUYE_DEL_DENOMINADOR"     | 60,0        |

  # US-295. Una carga publicada con SIN_EVIDENCIA antes de fijar NO_SE_ADMITE se lee con el porcentaje sobre el total,
  # que no esconde al estudiante sin nivel (AD-365). Hoy ninguna base tiene una medición SIN_EVIDENCIA, así que el caso
  # se arma con un conjunto en BORRADOR que cambia de valor, como lo hace el guion de US-297.

  @spec023 @corte1 @US-295
  Escenario: Con NO_SE_ADMITE la vista usa el porcentaje sobre el total
    Dado el conjunto de reglas "R-PRUEBA-TRATO" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA PENDIENTE
    Y la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "2026-2", CONJUNTO_REGLAS "R-PRUEBA-TRATO" y GUARDIA_DATOS_INVENTADOS "1"
    Y que una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3 está subido a la sección 410 con respuesta 201 y su carga_id
    # (paso nuevo)
    Cuando el conjunto de reglas "R-PRUEBA-TRATO" pasa TRATO_SIN_EVIDENCIA a DEFINIDO en "NO_SE_ADMITE"
    Entonces abet.v_r17_por_pi del PI 5.2 da n_sin_evidencia 1, n_total 11, n_esperado_o_superior 6, pct_logro_sobre_calificados 60,0 y pct_logro_sobre_total_con_sin_evidencia 54,5
    # (paso nuevo)
    Y abet.v_r17_por_pi de esa carga da pct_logro_segun_regla 63,6 en 5.1, 54,5 en 5.2 y 72,7 en 5.3

  @spec023 @corte1 @US-295
  Escenario: Con NO_SE_ADMITE y sin estudiantes sin evidencia las dos fórmulas coinciden
    Dado el conjunto de reglas "R-PRUEBA-TRATO" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA DEFINIDO en "NO_SE_ADMITE"
    Y la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "2026-2", CONJUNTO_REGLAS "R-PRUEBA-TRATO" y GUARDIA_DATOS_INVENTADOS "1"
    Y que "sintetico_20262_450002_410.xlsx" está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando el profesor descarga el R-17 de esa carga
    # (paso nuevo)
    Entonces abet.v_r17_por_pi de esa carga da pct_logro_segun_regla 63,6 en 5.1, 63,6 en 5.2 y 72,7 en 5.3
    # (paso nuevo)
    Y abet.v_r17_por_pi de esa carga da pct_logro_segun_regla igual a pct_logro_sobre_calificados en los 3 PI

  # US-299. El mismo archivo ya publicado responde antes de validar (BR-CARGA-19), así que la regla nueva no lo
  # revalida y la carga vigente conserva su medición SIN_EVIDENCIA.

  @spec023 @corte1 @US-299
  Escenario: El mismo archivo ya publicado no se revalida con la regla nueva
    Dado el conjunto de reglas "R-PRUEBA-TRATO" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA PENDIENTE
    Y la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "2026-2", CONJUNTO_REGLAS "R-PRUEBA-TRATO" y GUARDIA_DATOS_INVENTADOS "1"
    # (paso nuevo) La carga A sale de la copia, que la prueba guarda para volver a subirla.
    Y la carga A PUBLICADA de una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3 en la sección 410
    Y el conjunto de reglas "R-PRUEBA-TRATO" pasa TRATO_SIN_EVIDENCIA a DEFINIDO en "NO_SE_ADMITE"
    # (paso nuevo)
    Cuando se envía POST /api/secciones/{sección 410}/cargas?reemplaza={A} con la misma copia
    Entonces la API responde 200 con la constancia de la carga A
    Y el cuerpo trae el aviso "Es el mismo archivo de la carga publicada. No se reemplazó."
    Y abet.archivo_origen y abet.carga no ganan ninguna fila
    Y la carga A sigue en estado "PUBLICADA"
    Y la medición de 99000002 en el PI 5.2 tiene estado_evidencia "SIN_EVIDENCIA" y nivel_original nulo
