# language: es
#
# Escenarios de aceptación de US-221 de la spec 020-textos-sin-ia (épica EP-20, propuesta). La tarjeta de cada PI en
# «Cómo va su sección» dice si la sección llegó a la meta y, si no llegó, cuántos alumnos le faltaron, sin dos puntos,
# sin la cifra que pedía la meta y sin la frase del excedente (J-154). La spec 015 recibe su enmienda fechada antes del
# código.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas 7, 12,
#   13 y 14, y los que llevan @playwright los prueba Playwright en e2e/ del Front con la API simulada.
# - La 412 de 450002, de "sintetico_20262_450002_412.xlsx", tiene 11 calificados por PI con la meta de 80 %, que pide
#   9. 5.1 llega justo con 9, a 5.2 le faltan 3 con 6 y 5.3 pasa la meta por 1 con 10.
# - La 701 de 5643 es la de la API simulada de la spec 014, con 6.1 en 17 de 22, la meta que pide 18 y 12 filas
#   rechazadas por NIVEL_FUERA_DE_ESCALA.
# - «Sin frase de alumnos» quiere decir que la tarjeta trae el estado y la cifra y ninguna otra oración sobre alumnos
#   que faltan o que sobran.
#
# Retirada parcial del 2026-12-10, spec 021 (US-242 y US-247). Las tarjetas salen de P4, así que quedan retirados los
# escenarios «Cada tarjeta de la 412 dice si llegó a la meta y, si no llegó, cuántos alumnos le faltaron», «Ninguna
# tarjeta dice el excedente ni la cifra que pedía la meta», «Si todos los PI llegan a la meta, las tarjetas conservan
# su rejilla y la leyenda», «Desde 61 calificados la tarjeta no dibuja cuadritos y la frase sigue la misma regla» y «A
# <ancho> px la tarjeta que llega y la que no llega se leen sin desplazar la página a lo ancho». La frase de alumnos,
# la nota de los alumnos sin evidencia y el aviso de rechazos siguen, en el panel de cada PI y antes de la tabla de
# niveles. La lista cerrada de frases retiradas de US-233 sigue vigilando el excedente y la cifra que pedía la meta.

Característica: La respuesta de la meta dice si la sección llegó y cuántos alumnos le faltaron
  Como profesor que lee el resultado de su sección, quiero que P4 y P6 digan, si mi sección no llegó a la meta, cuántos
  alumnos le faltaron, para entender la respuesta sin releerla.

  # Cambio del 2026-12-10 (spec 021, US-247). La frase va en el panel de 6.1 de «Análisis por indicador», que no repite el logro
  # ni la meta. El título del escenario no cambia. Su paso decía «la tarjeta de 6.1 dice «No llegó a la meta de 80 %», «17 de 22
  # alumnos en nivel 3 o más (77,3 %).» y «Le faltó 1 alumno para llegar a la meta.»».
  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: Con un solo alumno la frase va en singular
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el panel de 6.1 dice «Le faltó 1 alumno para llegar a la meta.»

  # Cambio del 2026-12-10 (spec 021, US-247). P4 escribe la frase en el panel de cada PI y no en una tarjeta. Los pasos no
  # cambian. El título decía «P6 dice lo mismo que la tarjeta en cada PI».
  @spec020 @corte1 @US-221 @delegado_a_vitest
  Esquema del escenario: P6 dice lo mismo que el panel de P4 en cada PI
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Mis logros por Student Outcome (SO)»
    Entonces la fila de <pi> <alumnos>

    Ejemplos:
      | pi  | alumnos                                              |
      | 5.1 | va sin frase de alumnos                              |
      | 5.2 | dice «Le faltaron 3 alumnos para llegar a la meta.»  |
      | 5.3 | va sin frase de alumnos                              |

  # Con la columna 5.3 vacía en las filas 2 y 6, 5.3 tiene 9 calificados, 2 sin evidencia y 7 logrados.
  # Cambio del 2026-12-10 (spec 021, US-247). La nota va en el panel de 5.3 de «Análisis por indicador». El título del escenario
  # no cambia. Su paso decía «la tarjeta de 5.3 dice».
  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: Los alumnos sin evidencia se dicen con el verbo del R-17 llenado
    Dado el docente410@example.invalid con la 410 de 450002 publicada con la columna 5.3 vacía en las filas 2 y 6
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el panel de 5.3 dice «2 alumnos sin evidencia en este PI no han sido considerados en este porcentaje.»
    Y con la columna 5.3 vacía solo en la fila 2 dice «1 alumno sin evidencia en este PI no ha sido considerado en este porcentaje.»

  # Cambio del 2026-12-10 (spec 021, US-242). El aviso va antes de la tabla de niveles. El título del escenario no cambia. Su
  # paso decía «antes de las tarjetas».
  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: El aviso de los alumnos rechazados nombra el nivel
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada, con 12 filas rechazadas por NIVEL_FUERA_DE_ESCALA
    Cuando abre «Resultado de la carga» de esa carga
    Entonces antes de la tabla de niveles, y una sola vez en la página, un aviso dice «Faltan 12 alumnos en este resultado, porque sus filas se rechazaron por el nivel. Están en «Rechazos».»
    Y con una sola fila rechazada por NIVEL_FUERA_DE_ESCALA el aviso dice «Falta 1 alumno en este resultado, porque su fila se rechazó por el nivel. Está en «Rechazos».»
