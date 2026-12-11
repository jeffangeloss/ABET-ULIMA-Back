# language: es
#
# Escenarios de aceptación de US-247 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta). Cada panel del
# análisis, y cada bloque de lectura de la coordinación, muestra bajo el hallazgo las cifras de su PI con el mismo texto
# que su fila de la tabla de niveles, más la frase de los alumnos que le faltaron a la sección y la nota de los alumnos
# sin evidencia, que dejaban las tarjetas de la meta.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas 13 y 14,
#   y los que llevan @playwright los prueba Playwright en e2e/ del Front con la API simulada.
# - «Las cifras del PI» son los niveles 1 a 4, los alumnos que obtuvieron el nivel esperado o más de los calificados y
#   el estado escrito, con las mismas funciones de formato que las celdas de la fila de la tabla (AD-322). El logro y la
#   meta no se repiten, porque los dice el hallazgo del Back.
# - La 412 de 450002 da 9, 6 y 10 de 11 en 5.1, 5.2 y 5.3, y la meta pide 9 (spec 015). Con la columna 5.3 vacía en las
#   filas 2 y 6, la 410 tiene en 5.3 9 calificados, 2 sin evidencia y 7 logrados.
# - Cambio del 2026-12-11 (AD-327). Lo provisional se dice con el texto de franjaProvisional() de
#   src/servicios/formato.ts del Front, el mismo de la leyenda de la tabla, con el motivo.

Característica: Cada PI se escribe con sus cifras a la vista
  Como profesor que escribe la causa y la acción de un PI, o como coordinadora que las lee, quiero ver en el mismo panel
  los niveles de ese PI, cuántos alumnos llegaron, su estado y cuántos le faltaron a la sección, para contrastar el
  análisis con lo que el PI obtuvo.

  @spec021 @corte1 @US-247 @delegado_a_vitest
  Escenario: Cada panel muestra las cifras de su PI con el mismo texto que su fila de la tabla
    Dado la respuesta simulada de seis PI publicada
    Cuando el profesor elige, una por una, las seis pestañas
    Entonces cada panel muestra bajo el hallazgo los niveles 1 a 4, los alumnos que obtuvieron el nivel esperado o más de los calificados y el estado de su PI
    Y cada uno de esos valores tiene el mismo texto que su celda en la fila del PI de «Niveles y semáforo por PI»
    Y el panel no escribe aparte el logro ni la meta

  @spec021 @corte1 @US-247 @delegado_a_vitest
  Escenario: El estado del panel sale del semáforo de la ruta 13
    Dado una respuesta inventada de la ruta 13 en la que 4.1 trae semaforo AMBAR con un logro sobre la meta
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces el panel de 4.1 dice «Cerca de la meta», como su fila de la tabla, y no «En la meta»

  @spec021 @corte1 @US-247 @delegado_a_vitest
  Escenario: La sección a la que le faltaron alumnos lo dice en el panel del PI
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga y elige la pestaña de 5.2
    Entonces el panel de 5.2 dice «Le faltaron 3 alumnos para llegar a la meta.» bajo sus cifras
    Y los paneles de 5.1 y 5.3 no escriben ninguna frase de alumnos
    Y la frase de 5.2 es la misma, letra por letra, que la de 5.2 en «Mis logros por Student Outcome (SO)»

  @spec021 @corte1 @US-247 @delegado_a_vitest
  Escenario: Los alumnos sin evidencia se avisan en el panel de su PI
    Dado el docente410@example.invalid con la 410 de 450002 publicada con la columna 5.3 vacía en las filas 2 y 6
    Cuando abre «Resultado de la carga» de esa carga y elige la pestaña de 5.3
    Entonces el panel de 5.3 dice «2 alumnos sin evidencia en este PI no han sido considerados en este porcentaje.» una sola vez
    Y los paneles de 5.1 y 5.2 no traen ese texto
    Y el texto no dice que esos alumnos «no cuentan», porque TRATO_SIN_EVIDENCIA sigue pendiente

  @spec021 @corte1 @US-247 @delegado_a_vitest
  Escenario: Un PI sin dato no inventa cifras en su panel
    Dado el docente410@example.invalid con la 410 de 450002 publicada con la columna 5.3 vacía en todas las filas
    Cuando abre «Resultado de la carga» de esa carga y elige la pestaña de 5.3
    Entonces el panel de 5.3 escribe el mismo estado que su fila de la tabla, «Sin calificaciones (11 alumnos sin evidencia)»
    Y no escribe «0,0 %», «0 de 0» ni una frase de alumnos que faltan

  @spec021 @corte1 @US-247 @delegado_a_vitest
  Esquema del escenario: El bloque de cifras dice si los resultados son provisionales y por qué
    Dado la respuesta simulada de la 410 de 450002 con <reglas>
    Cuando el profesor abre «Resultado de la carga» de esa carga, y la coordinación la abre con una declaración vigente
    Entonces el bloque de cifras de 5.1, en el panel del profesor y en el bloque de lectura de la coordinación, <provisional>

    Ejemplos:
      | reglas                                      | provisional                                                                                                                                       |
      | R-2026-BORRADOR en BORRADOR                 | empieza con «Resultados provisionales. Las reglas de la carrera aún no están aprobadas.»                                                          |
      | reglas APROBADAS con un parámetro pendiente | empieza con «Resultados provisionales. Las reglas de la carrera están aprobadas, pero no definen todos los parámetros que usan estos resultados.» |
      | reglas APROBADAS con todos sus parámetros   | no dice «Resultados provisionales»                                                                                                                |

  @spec021 @corte1 @US-247 @delegado_a_vitest
  Escenario: La coordinación lee lo declarado junto a las cifras del PI
    Dado una cuenta COORDINADOR de Ambiental sin puede_editar y la 410 de 450002 con una declaración vigente
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el bloque de lectura de 5.1 muestra bajo el hallazgo las mismas cifras que la fila 5.1 de la tabla
    Y debajo muestra la causa y la acción declaradas, sin casillas ni campos editables

  @spec021 @corte1 @US-247 @playwright
  Escenario: A 375 px las cifras van sobre los campos sin desplazar la página a lo ancho
    Dado la API simulada con la respuesta de seis PI
    Cuando el profesor abre «Resultado de la carga» de esa carga a 375 px de ancho
    Entonces en el panel de 4.1 las cifras terminan antes de que empiece el campo de la causa
    Y la página no se desplaza a lo ancho
