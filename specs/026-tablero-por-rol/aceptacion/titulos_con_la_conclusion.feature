# language: es
#
# Escenarios de aceptación de US-357 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Los títulos dicen la conclusión, sin la
# cifra de su pieza, y cambian con los filtros.
# Spec: specs/026-tablero-por-rol/spec.md, FR-319.
#
# Este archivo usa solo datos inventados, con la sección 999101/701 y los PI 4.1 a 4.3, correos del dominio reservado example.invalid y
# el periodo 2026-1. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Títulos con la conclusión
  Como persona que lee el tablero, quiero que el título de cada pieza me diga la conclusión, para no tener que deducirla del gráfico.

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: El título dice cuál es el indicador más bajo sin su cifra
    Dado profesor.701@example.invalid con el PI 4.1 en 72,0 %, el PI 4.2 en 84,0 % y el PI 4.3 en 96,0 %
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «El PI 4.1 es el más bajo»
    Y el título no trae «72,0 %»

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Un empate en el más bajo nombra a los dos indicadores
    Dado profesor.701@example.invalid con el PI 4.1 y el PI 4.2 en 72,0 % y el PI 4.3 en 96,0 %
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «Los PI 4.1 y 4.2 son los más bajos»

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando todas las secciones llegan el título lo dice con su número
    Dado profesor.701@example.invalid con tres secciones de 2026-1, todas con 80 % o más
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por sección dice «Las 3 secciones llegaron a la meta»

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando ningún curso llega la pantalla lo dice
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1, todos bajo el 80 %, con porcentajes distintos
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta dice «Ninguno de los 3 cursos llegó a la meta.»
    Y el título de la pieza por curso nombra al curso más lejano de la meta

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con una sola fila el título dice si llegó o no a la meta
    Dado coordinacion.industrial@example.invalid con un solo curso con resultados en 2026-1, el 999103, con 74,0 %
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el título de la pieza por curso nombra al 999103 y termina en «está debajo de la meta»

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: El título cambia cuando cambia un filtro
    Dado profesor.701@example.invalid con el PI 4.1 en 72,0 % y el PI 4.2 en 76,0 % en 2026-1, y el PI 4.1 en 78,0 % y el PI 4.2 en 70,0 % en 2025-1
    Cuando profesor.701@example.invalid abre el resumen de 2026-1
    Entonces el título de la pieza por indicador dice «El PI 4.1 es el más bajo»
    Cuando elige 2025-1 en lugar de 2026-1
    Entonces el título de la pieza por indicador dice «El PI 4.2 es el más bajo»
