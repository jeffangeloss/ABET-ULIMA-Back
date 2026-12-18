# language: es
#
# Escenarios de aceptación de US-358 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Calificaciones, alumnos y puntos: cada cifra
# dice qué cuenta (AD-442).
# Spec: specs/026-tablero-por-rol/spec.md, FR-316 y FR-317.
#
# Este archivo usa solo datos inventados, con 261 de 306 calificaciones de 999101 «Química General» en 2026-1, correos del dominio
# reservado example.invalid. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Calificaciones, alumnos y puntos
  Como persona que lee el tablero, quiero que cada cifra diga qué cuenta, para no confundir calificaciones con alumnos.

  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: La tarjeta nombra la medida y los niveles una sola vez
    Dado coordinacion.quimica@example.invalid con 261 de 306 calificaciones con nivel 3 o 4 en 999101, 2026-1
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la tarjeta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y ninguna otra pieza repite esa frase

  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Un conteo que suma varios indicadores dice calificaciones
    Dado coordinacion.quimica@example.invalid con 261 de 306 calificaciones de varios PI
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces el denominador dice «261 de 306 calificaciones, cada alumno cuenta una vez por indicador»
    Y ninguna cifra que suma varios PI dice «alumnos»

  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: «faltan N alumnos» va solo en filas de un indicador y su subtítulo lo define
    Dado coordinacion.quimica@example.invalid con el PI 4.1 bajo la meta con 18 de 25 alumnos
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «faltan 2 alumnos»
    Y el subtítulo de la pieza dice «De más lejos a más cerca de la meta. Donde no llega, dice cuántos alumnos más debían tener nivel 3 o 4 para alcanzar el 80 %.»
    Y ninguna fila de curso, de profesor, de sección ni de SO dice «faltan»

  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: La tarjeta da la distancia en puntos y no un conteo de alumnos
    Dado coordinacion.quimica@example.invalid con 261 de 306 calificaciones, o sea 85,3 %
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la tarjeta dice «Supera la meta por 5,3 puntos.»
    Y la tarjeta no dice cuántas calificaciones o alumnos faltan
