# language: es
#
# Escenarios de aceptación de US-126 de la spec 015-alumnos-para-la-meta (épica EP-15, propuesta). Cuando una carga
# publicada trae filas rechazadas o alumnos sin evidencia, P4 avisa cuántos alumnos no entran en el resultado.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999.
#
# Vocabulario de los pasos.
# - alumnos_rechazados_por_nota cuenta las filas distintas (fila_origen) de abet.rechazo_fila de la carga con efecto
#   RECHAZA_FILA y motivo NIVEL_FUERA_DE_ESCALA o NIVEL_NO_NUMERICO. Una fila así tiene un código válido y no repetido,
#   así que es un alumno que falta (J-95).
# - filas_rechazadas_por_codigo cuenta las filas distintas con RECHAZA_FILA y motivo CODIGO_VACIO, CODIGO_INVALIDO o
#   CODIGO_DUPLICADO. El sistema no sabe si una de ellas es un alumno, porque una fila vacía entre datos también da
#   CODIGO_VACIO y un código repetido es la segunda aparición de un alumno que ya entró, así que el aviso las nombra
#   como filas (J-95).
# - Las dos claves viajan en la cabecera de la ruta 13, una vez por carga y no por PI, y son enteros (J-95).
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas.

Característica: Los alumnos que no entran en el resultado
  Como profesor cuya carga tuvo filas rechazadas o alumnos sin nota, quiero un aviso que diga cuántos alumnos no
  entran en el resultado, para no leer «le faltaron 3 alumnos» como definitivo.

  @spec015 @corte1 @US-126
  Esquema del escenario: La cabecera de la ruta 13 cuenta los alumnos rechazados por la nota y las filas rechazadas por el código
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que <archivo> está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces la respuesta trae alumnos_rechazados_por_nota <por_nota> y filas_rechazadas_por_codigo <por_codigo> como enteros

    Ejemplos:
      | archivo                                                                          | por_nota | por_codigo |
      | "sintetico_20262_450002_410.xlsx"                                                | 0        | 0          |
      | "export_inventado_410_con_error.xlsx"                                            | 1        | 0          |
      | una copia de "sintetico_20262_450002_410.xlsx" con el Username vacío en la fila 3 | 0        | 1          |
      | una copia de "sintetico_20262_450002_410.xlsx" con el Username 99000001 en la fila 12 | 0    | 1          |

  @spec015 @corte1 @US-126
  Escenario: El duplicado de un alumno rechazado por la nota cuenta un alumno y una fila
    Dado una carga PUBLICADA de la sección 410 con la fila 3 rechazada por NIVEL_FUERA_DE_ESCALA y la fila 12 rechazada por CODIGO_DUPLICADO del mismo código de la fila 3
    Cuando se lee la cabecera de su ruta 13
    Entonces trae alumnos_rechazados_por_nota 1 y filas_rechazadas_por_codigo 1

  @spec015 @corte1 @US-126
  Escenario: La cabecera de la ruta 13 trae solo su lista cerrada de claves con las dos nuevas
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "export_inventado_410_con_error.xlsx" está subido a la sección 410 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces la respuesta trae solo carga_id, estado, provisional, conjunto_reglas, conjunto_reglas_estado, parametros_pendientes, meta_pct, corte_rojo_pct, alumnos_rechazados_por_nota, filas_rechazadas_por_codigo e indicadores
    Y ningún valor de la respuesta trae un número de fila, un código, un nombre o un correo de estudiante

  @spec015 @corte1 @US-126
  Escenario: La carga que reemplaza a la del error ya no trae alumnos rechazados
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y la carga A PUBLICADA de "export_inventado_410_con_error.xlsx" en la sección 410
    Cuando la reemplaza la carga B de "sintetico_20262_450002_410.xlsx"
    Entonces la ruta 13 de la carga B trae alumnos_rechazados_por_nota 0 y filas_rechazadas_por_codigo 0
    Y sus indicadores 5.1, 5.2 y 5.3 traen 7, 7 y 8 de 11, con faltan_para_la_meta 2, 2 y 1
    Y la ruta 13 de la carga A responde 409, porque ya no está publicada

  # Cambio del 2026-12-10 (spec 020, G1-104, J-150). El aviso llama «nivel» al valor de 1 a 4. El título del escenario no cambia. Su paso decía, hasta el 2026-12-09,
  # «Faltan 12 alumnos en este resultado, porque sus filas se rechazaron por la nota. Están en «Rechazos».».
  @spec015 @corte1 @US-126 @delegado_a_vitest
  Escenario: La 701 avisa una sola vez que faltan 12 alumnos rechazados por la nota
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada, con 12 filas rechazadas por NIVEL_FUERA_DE_ESCALA
    Cuando abre «Resultado de la carga» de esa carga
    Entonces antes de las tarjetas, y una sola vez en la página, un aviso dice «Faltan 12 alumnos en este resultado, porque sus filas se rechazaron por el nivel. Están en «Rechazos».»
    Y el aviso no repite «Reemplazar carga», que la página ya ofrece una vez

  # Cambio del 2026-12-10 (spec 020, G1-103, J-150). El aviso llama «nivel» al valor de 1 a 4. El título del escenario no cambia. Su paso decía, hasta el 2026-12-09,
  # «Falta 1 alumno en este resultado, porque su fila se rechazó por la nota. Está en «Rechazos».».
  @spec015 @corte1 @US-126 @delegado_a_vitest
  Escenario: Con un solo alumno rechazado el aviso va en singular
    Dado el docente410@example.invalid con la 410 de 450002 publicada desde "export_inventado_410_con_error.xlsx", con la fila 3 rechazada por NIVEL_FUERA_DE_ESCALA
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el aviso dice «Falta 1 alumno en este resultado, porque su fila se rechazó por el nivel. Está en «Rechazos».»

  @spec015 @corte1 @US-126 @delegado_a_vitest
  Escenario: Una fila rechazada por el código se avisa como fila y no como alumno
    Dado el docente410@example.invalid con una copia de la 410 de 450002 publicada con el Username 99000001 repetido en la fila 12
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el aviso dice «1 fila se rechazó por el código del alumno y no entra en este resultado. Está en «Rechazos».»
    Y el aviso no dice «Falta 1 alumno»

  @spec015 @corte1 @US-126 @delegado_a_vitest
  Escenario: Sin filas rechazadas no hay aviso de rechazos
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la página no trae el aviso de alumnos ni de filas rechazadas

  # Con la columna 5.3 vacía en las filas 2 y 6, 5.3 tiene 9 calificados, 2 sin evidencia y 7 logrados.
  # Cambio del 2026-12-10 (spec 020, G1-102, J-156). El aviso dice «no han sido considerados». El título del escenario no cambia. Su paso decía, hasta el 2026-12-09,
  # «2 alumnos sin evidencia en este PI no entran en este porcentaje.».
  @spec015 @corte1 @US-126 @delegado_a_vitest
  Escenario: Los alumnos sin evidencia se avisan en la tarjeta de su PI
    Dado el docente410@example.invalid con la 410 de 450002 publicada con la columna 5.3 vacía en las filas 2 y 6
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 5.3 dice «2 alumnos sin evidencia en este PI no han sido considerados en este porcentaje.»
    Y las tarjetas de 5.1 y 5.2 no traen ese texto
    Y el texto no dice que esos alumnos «no cuentan», porque TRATO_SIN_EVIDENCIA sigue pendiente

  @spec015 @corte1 @US-126 @delegado_a_vitest
  Escenario: La coordinación lee el aviso sin una orden dirigida al profesor
    Dado una cuenta COORDINADOR de Ambiental con la 410 de 450002 publicada desde "export_inventado_410_con_error.xlsx" en su alcance
    Cuando abre «Resultado de la carga» de esa carga
    Entonces ve el mismo aviso que el profesor
    Y el aviso no dice «corrija» ni «Para sumarlo»
