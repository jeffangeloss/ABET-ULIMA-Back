# language: es
#
# Escenarios de aceptación de US-356 de la spec 026-tablero-por-rol (épica EP-26, propuesta). La leyenda del estado una sola vez por
# pantalla, bajo la línea de contexto.
# Spec: specs/026-tablero-por-rol/spec.md, FR-321.
#
# Este archivo usa solo datos inventados, correos del dominio reservado example.invalid y periodos de 2024-1 a 2026-1. Los escenarios con
# @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La leyenda del estado
  Como persona que lee el tablero, quiero leer una sola vez qué significan los colores y las marcas, para no ver la misma leyenda en cada
  pieza.

  @spec026 @corte1 @US-356 @delegado_a_vitest
  Escenario: La leyenda va una sola vez bajo la línea de contexto
    Dado profesor.701@example.invalid con la 999101/701 publicada en 2026-1
    Cuando profesor.701@example.invalid abre el resumen
    Entonces bajo la línea de contexto la pantalla dice «✓ En la meta, 80 % o más» y «✕ Debajo de la meta»
    Y ninguna pieza repite esa leyenda

  @spec026 @corte1 @US-356 @delegado_a_vitest
  Escenario: En el histórico la leyenda usa los puntos de las líneas
    Dado profesor.701@example.invalid con resultados en 2024-1 y 2026-1
    Cuando profesor.701@example.invalid abre el histórico
    Entonces la leyenda dice «En la meta, 80 % o más» y «Debajo de la meta» con los puntos de las líneas
    Y no usa las marcas de las barras
