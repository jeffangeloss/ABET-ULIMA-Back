# language: es
#
# Escenarios de aceptación de US-245 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta). Las guías del
# profesor y los documentos del Front describen P4 con la tabla sola, la descripción y las cifras de cada PI y las
# pestañas, y la columna centrada.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueban tests/spec013/guia_del_profesor_ambiental.test.ts,
#   tests/spec017/guias_docentes.test.ts y tests/spec020/documentos.test.ts del Front.
# - El cotejo de una guía busca cada texto entre «» de la guía en src/ del Front (tests/spec008/cotejo_guia.ts).

Característica: Las guías y los documentos describen P4 como queda
  Como profesor que se capacita con la guía de su carrera, quiero que la guía describa P4 como queda, para no buscar
  tarjetas y cuadritos que ya no existen.

  @spec021 @corte1 @US-245 @delegado_a_vitest
  Escenario: La guía de Ambiental describe P4 con la tabla sola, la descripción, las cifras y las pestañas
    Dado docs/capacitacion/guia_ambiental.md del Front
    Cuando se coteja con src/
    Entonces el cotejo no devuelve ninguna cita sin respaldo
    Y la guía dice que «Cómo va su sección» muestra la tabla de niveles, sin las palabras «tarjeta» ni «cuadrito»
    Y dice que el análisis tiene una pestaña por PI con su estado, qué mide el PI y sus cifras sobre los campos

  @spec021 @corte1 @US-245 @delegado_a_vitest
  Escenario: La guía de Química sigue cierta con un solo PI
    Dado docs/capacitacion/guia_quimica.md del Front, cuya sección mide solo 6.1
    Cuando se coteja con src/
    Entonces el cotejo no devuelve ninguna cita sin respaldo
    Y la guía no dice que el análisis de 6.1 tenga pestañas

  @spec021 @corte1 @US-245 @delegado_a_vitest
  Escenario: Los documentos del Front ya no describen las tarjetas de la meta ni la columna a la izquierda
    Dado design-system/abet-ulima/MASTER.md y docs/01-arquitectura/frontend.md del Front
    Cuando se leen después del cambio
    Entonces el MASTER.md trae la pieza «Pestañas» y la columna de lectura centrada
    Y ninguno de los dos describe las tarjetas de la meta, la leyenda de los cuadritos ni la columna alineada a la izquierda, salvo en un cambio fechado
