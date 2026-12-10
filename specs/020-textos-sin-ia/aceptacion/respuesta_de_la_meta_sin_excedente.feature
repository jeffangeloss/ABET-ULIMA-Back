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

Característica: La respuesta de la meta dice si la sección llegó y cuántos alumnos le faltaron
  Como profesor que lee «Cómo va su sección», quiero que cada tarjeta diga si mi sección llegó a la meta y, si no
  llegó, cuántos alumnos le faltaron, para entender la respuesta sin releerla.

  @spec020 @corte1 @US-221 @delegado_a_vitest
  Esquema del escenario: Cada tarjeta de la 412 dice si llegó a la meta y, si no llegó, cuántos alumnos le faltaron
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de <pi> dice «<estado>» y «<cifra>»
    Y <alumnos>

    Ejemplos:
      | pi  | estado                     | cifra                                       | alumnos                                              |
      | 5.1 | Llegó a la meta de 80 %    | 9 de 11 alumnos en nivel 3 o más (81,8 %).  | va sin frase de alumnos                              |
      | 5.2 | No llegó a la meta de 80 % | 6 de 11 alumnos en nivel 3 o más (54,5 %).  | dice «Le faltaron 3 alumnos para llegar a la meta.»  |
      | 5.3 | Llegó a la meta de 80 %    | 10 de 11 alumnos en nivel 3 o más (90,9 %). | va sin frase de alumnos                              |

  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: Con un solo alumno la frase va en singular
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 6.1 dice «No llegó a la meta de 80 %», «17 de 22 alumnos en nivel 3 o más (77,3 %).» y «Le faltó 1 alumno para llegar a la meta.»

  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: Ninguna tarjeta dice el excedente ni la cifra que pedía la meta
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces ninguna tarjeta dice «Pasó la meta», «Llegó justo» ni «la meta pedía»
    Y ninguna frase de alumnos lleva dos puntos

  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: Si todos los PI llegan a la meta, las tarjetas conservan su rejilla y la leyenda
    Dado la respuesta simulada de la ruta 13 de una carga en la que 5.1, 5.2 y 5.3 llegan a la meta, con 11 calificados cada uno
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces cada tarjeta dibuja sus 11 cuadritos con el borde grueso de la meta en el cuadrito 9
    Y la leyenda de los cuadritos va una sola vez antes de las tarjetas
    Y ninguna tarjeta trae frase de alumnos

  @spec020 @corte1 @US-221 @delegado_a_vitest
  Esquema del escenario: P6 dice lo mismo que la tarjeta en cada PI
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Mis logros por Student Outcome (SO)»
    Entonces la fila de <pi> <alumnos>

    Ejemplos:
      | pi  | alumnos                                              |
      | 5.1 | va sin frase de alumnos                              |
      | 5.2 | dice «Le faltaron 3 alumnos para llegar a la meta.»  |
      | 5.3 | va sin frase de alumnos                              |

  # Con la columna 5.3 vacía en las filas 2 y 6, 5.3 tiene 9 calificados, 2 sin evidencia y 7 logrados.
  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: Los alumnos sin evidencia se dicen con el verbo del R-17 llenado
    Dado el docente410@example.invalid con la 410 de 450002 publicada con la columna 5.3 vacía en las filas 2 y 6
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 5.3 dice «2 alumnos sin evidencia en este PI no han sido considerados en este porcentaje.»
    Y con la columna 5.3 vacía solo en la fila 2 dice «1 alumno sin evidencia en este PI no ha sido considerado en este porcentaje.»

  @spec020 @corte1 @US-221 @delegado_a_vitest
  Escenario: El aviso de los alumnos rechazados nombra el nivel
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada, con 12 filas rechazadas por NIVEL_FUERA_DE_ESCALA
    Cuando abre «Resultado de la carga» de esa carga
    Entonces antes de las tarjetas, y una sola vez en la página, un aviso dice «Faltan 12 alumnos en este resultado, porque sus filas se rechazaron por el nivel. Están en «Rechazos».»
    Y con una sola fila rechazada por NIVEL_FUERA_DE_ESCALA el aviso dice «Falta 1 alumno en este resultado, porque su fila se rechazó por el nivel. Está en «Rechazos».»

  @spec020 @corte1 @US-221 @delegado_a_vitest
  Esquema del escenario: Desde 61 calificados la tarjeta no dibuja cuadritos y la frase sigue la misma regla
    Dado la respuesta simulada de la ruta 13 con un PI de 61 calificados, <logrados> logrados y la meta que pide 49
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de ese PI no dibuja cuadritos
    Y <frase>

    Ejemplos:
      | logrados | frase                                                 |
      | 45       | dice «Le faltaron 4 alumnos para llegar a la meta.»   |
      | 50       | va sin frase de alumnos                               |

  @spec020 @corte1 @US-221 @playwright
  Esquema del escenario: A <ancho> px la tarjeta que llega y la que no llega se leen sin desplazar la página a lo ancho
    Dado la API simulada con una carga publicada en la que un PI llega a la meta y otro no
    Cuando el profesor abre «Resultado de la carga» de esa carga en una pantalla de <ancho> px de ancho
    Entonces la tarjeta del PI que no llega dice cuántos alumnos le faltaron y la del que llega va sin frase de alumnos
    Y las dos dibujan su rejilla, la leyenda va antes de las tarjetas y la página no se desplaza a lo ancho

    Ejemplos:
      | ancho |
      | 375   |
      | 1100  |
