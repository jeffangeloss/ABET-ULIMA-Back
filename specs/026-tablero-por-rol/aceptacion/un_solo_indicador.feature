# language: es
#
# Escenarios de aceptación de US-359 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Con un solo indicador elegido, la tarjeta
# ya es ese indicador y ninguna otra pieza repite su cifra.
# Spec: specs/026-tablero-por-rol/spec.md, FR-316.
#
# Este archivo usa solo datos inventados, con la carrera Industrial de 2026-1 y el PI 4.1 con 18 de 25 alumnos (72,0 %), correos del
# dominio reservado example.invalid. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Un solo indicador elegido
  Como persona que filtra el tablero por un indicador, quiero que la pantalla no repita en otra pieza la cifra de la tarjeta, para leer
  el indicador una sola vez.

  @spec026 @corte1 @US-359 @delegado_a_vitest
  Escenario: Con un solo PI elegido no hay pieza por indicador ni por SO
    Dado coordinacion.industrial@example.invalid con resultados de Industrial en 2026-1 y varios PI
    Cuando elige el mosaico del PI 4.1
    Entonces la pantalla no dibuja la pieza por indicador
    Y la pantalla no dibuja «SO y sus indicadores»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G1, R26-005 a R26-007). El escenario se llamaba «La tarjeta de un solo PI
  # habla de alumnos y dice cuántos más faltan». Hablar de alumnos exige además un solo curso, porque un alumno de dos cursos cuenta una vez
  # por curso. Con un solo PI y un solo curso la tarjeta no cambia.
  @spec026 @corte1 @US-359 @delegado_a_vitest
  Escenario: La tarjeta de un solo PI y un solo curso habla de alumnos y dice cuántos más faltan
    Dado coordinacion.industrial@example.invalid con el PI 4.1 en 18 de 25 alumnos, todos del curso 999103
    Cuando elige el mosaico del PI 4.1
    Entonces la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y el denominador dice «18 de 25 alumnos»
    Y la línea de la tarjeta dice «Faltan 8,0 puntos para la meta, 2 alumnos más con nivel 3 o 4.»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G1, R26-005 a R26-007 y R26-062). Con un solo PI en dos cursos la
  # tarjeta habla de calificaciones, y su línea dice solo la distancia en puntos, sin la cola de alumnos.
  @spec026 @corte1 @US-359 @delegado_a_vitest
  Escenario: Un solo PI en varios cursos habla de calificaciones y no dice cuántos alumnos más faltan
    Dado coordinacion.industrial@example.invalid con el PI 4.1 en 18 de 25 calificaciones, repartidas entre los cursos 999103 y 999104
    Cuando elige el mosaico del PI 4.1
    Entonces la tarjeta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y el denominador dice «18 de 25 calificaciones, cada alumno cuenta una vez por curso»
    Y la línea de la tarjeta dice «Faltan 8,0 puntos para la meta.»
