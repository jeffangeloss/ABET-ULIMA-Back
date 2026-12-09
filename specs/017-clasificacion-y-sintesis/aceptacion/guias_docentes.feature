# language: es
#
# Escenarios de aceptación de US-150 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). Las guías de
# capacitación de Ambiental y de Química explican cómo clasificar una causa y una acción, la regla de declarar y qué
# pasa con una declaración anterior.
#
# Este archivo usa solo datos inventados. Las guías usan los textos inventados de la spec 005 y no los de las notas de
# origen.
#
# Vocabulario de los pasos.
# - Las guías son docs/capacitacion/guia_ambiental.md y docs/capacitacion/guia_quimica.md del Front. Todos los
#   escenarios llevan @delegado_a_vitest, porque los prueban las pruebas de documentación del Front (tests/spec013 y
#   tests/spec008), que ya cotejan cada texto citado contra src/ y contra docs/03-api/contrato.md.
# - La sección «Análisis por indicador» de guia_ambiental.md amplía su párrafo. guia_quimica.md recibe un paso nuevo y una
#   fila en su tabla de errores.

Característica: Las guías docentes explican la clasificación
  Como profesor que se capacita, quiero que la guía diga cómo clasificar una causa y una acción con la ayuda de cada
  categoría, para declarar bien desde el primer export.

  @spec017 @corte1 @US-150 @SC-023 @delegado_a_vitest
  Escenario: Las dos guías nombran las cuatro categorías y la regla de declarar
    Cuando la prueba lee guia_ambiental.md y guia_quimica.md
    Entonces cada una nombra Contenido, Metodología, Alumnos y Articulación curricular
    Y cada una dice que declarar exige al menos una categoría en la causa y en la acción de cada indicador

  @spec017 @corte1 @US-150 @SC-023 @delegado_a_vitest
  Escenario: Las guías explican la reclasificación y piden no escribir personas
    Cuando la prueba lee las dos guías
    Entonces cada una explica que una declaración anterior queda «Sin clasificar» y que se corrige declarando otra vez
    Y cada una repite que el texto no lleva nombres, códigos ni correos de estudiantes

  @spec017 @corte1 @US-150 @SC-023 @delegado_a_vitest
  Escenario: La guía de Química trae el paso nuevo y el 422 en su tabla de errores
    Cuando la prueba lee guia_quimica.md
    Entonces la lista de pasos trae el paso de clasificar antes del de declarar
    Y la tabla de errores trae la fila del mensaje «Clasifique la causa y la acción de cada indicador con al menos una categoría.»

  @spec017 @corte1 @US-150 @SC-023 @delegado_a_vitest
  Escenario: Cada texto de pantalla que citan las guías existe en el Front o en el contrato
    Cuando el cotejo de tests/spec013 y tests/spec008 recorre las dos guías
    Entonces cada texto entre «» que las guías citan de la pantalla o de la API existe en src/ o en docs/03-api/contrato.md
