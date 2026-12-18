# language: es
#
# Escenarios de aceptación de US-355 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Una medida una sola vez por pantalla, sobre
# el modelo de la vista (AD-448).
# Spec: specs/026-tablero-por-rol/spec.md, FR-314 y FR-315.
#
# Este archivo usa solo datos inventados, con las semillas inventadas de tests/tablero/ del Front, correos del dominio reservado
# example.invalid y el periodo 2026-1. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Una medida una sola vez por pantalla
  Como persona que lee el tablero, quiero que ninguna pieza repita lo que otra ya dice, para entenderlo con solo verlo.

  @spec026 @corte1 @US-355 @delegado_a_vitest
  Escenario: Las piezas retiradas no aparecen en ninguna vista
    Dado las cuatro vistas, la del profesor, la del curso, la del curso con un solo profesor y la de la carrera, con las semillas inventadas
    Cuando cada cuenta abre sus pantallas
    Entonces ninguna trae «% Profesores Aprobados», «Promedio Nota», el gráfico de columnas, la torta, la tabla con fila Total, la barra al 100 %, el área, las líneas de aprobados ni las barras apiladas

  @spec026 @corte1 @US-355 @delegado_a_vitest
  Escenario: Ninguna medida se repite en dos piezas de una pantalla salvo la meta del 80 %
    Dado las cuatro vistas con las semillas inventadas
    Cuando se arma el modelo de cada pantalla
    Entonces ninguna medida aparece en dos piezas de la misma pantalla
    Y la meta del 80 % es la única repetición permitida

  @spec026 @corte1 @US-355 @delegado_a_vitest
  Escenario: Un filtro sin coincidencias lo dice una sola vez en el lienzo
    Dado coordinacion.quimica@example.invalid con 999101 de 2026-1 y de 2025-1, y «Profesor Inventado Tres», que dictó solo en 2026-1
    Cuando abre el resumen, elige a «Profesor Inventado Tres» y después solo 2025-1
    Entonces el lienzo dice «No hay datos para lo elegido.» una sola vez
    Y no dibuja ninguna pieza vacía
