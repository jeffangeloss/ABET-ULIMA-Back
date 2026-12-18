# language: es
#
# Escenarios de aceptación de US-352 de la spec 026-tablero-por-rol (épica EP-26, propuesta). La pieza «SO y sus indicadores», en P8,
# solo para la coordinación de la carrera.
# Spec: specs/026-tablero-por-rol/spec.md, FR-315 y FR-317.
#
# Este archivo usa solo datos inventados, con la carrera Industrial de 2026-1, correos del dominio reservado example.invalid y los SO 1
# y 4 con sus PI. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: SO y sus indicadores
  Como coordinación de la carrera, quiero ver cada SO con sus indicadores debajo, del más lejano al más cercano a la meta, para leer el
  resultado de la carrera por resultado de aprendizaje.

  Antecedentes:
    Dado coordinacion.industrial@example.invalid, que coordina la carrera Industrial, con resultados de 2026-1
    Y el SO 1 con el PI 1.1 (70,0 %) y el PI 1.2 (78,0 %), y el SO 4 con solo el PI 4.1 (84,0 %)

  @spec026 @corte1 @US-352 @delegado_a_vitest
  Escenario: Los SO van de más lejos a más cerca de la meta con sus PI debajo
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la fila gruesa del SO 1 va antes que la del SO 4
    Y el PI 1.1 y el PI 1.2 van debajo del SO 1, con sangría y barra fina

  @spec026 @corte1 @US-352 @delegado_a_vitest
  Escenario: Un SO con un solo indicador es una sola fila
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el SO 4 es la fila «SO 4 (PI 4.1)»
    Y no hay una fila de sangría para el PI 4.1

  @spec026 @corte1 @US-352 @delegado_a_vitest
  Escenario: Las filas de SO y de PI no llevan faltantes
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces ninguna fila de «SO y sus indicadores» dice «faltan»

  @spec026 @corte1 @US-352 @delegado_a_vitest
  Escenario: La coordinación del curso no ve la pieza de SO
    Dado coordinacion.quimica@example.invalid, que coordina 999101 en 2026-1
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la pantalla no trae la pieza «SO y sus indicadores»
