# language: es
#
# Escenarios de aceptación de US-332 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Sobre «Guardar declaración» de P4 y de P12 va una línea que dice
# qué pasa al declarar.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-295.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: Lo que pasa al declarar, antes de declarar
  Como profesor, quiero saber antes de declarar qué pasa al declarar, para no cerrar el documento sin darme cuenta.

  @spec025 @corte1 @US-332 @delegado_a_vitest
  Escenario: P4 explica qué pasa al declarar el R-17
    Dado profesor.999002 con la carga 601 completa sin declarar
    Cuando profesor.999002 abre P4 de la carga 601
    Entonces sobre «Guardar declaración» se lee «Al declarar, el R-17 queda listo para descargar. Si después cambia un texto, declare de nuevo.»
    Y «Guardar declaración» nombra esa línea con aria-describedby

  @spec025 @corte1 @US-332 @delegado_a_vitest
  Escenario: P12 explica qué pasa al declarar el R-18
    Dado coordinacion.curso coordina 999001 con los tres R-17 listos
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces sobre «Guardar declaración» se lee «Al declarar, el R-18 queda listo para descargar. Si después cambia un texto, declare de nuevo.»

  @spec025 @corte1 @US-332 @delegado_a_vitest
  Escenario: La línea va antes del botón en el orden de lectura
    Dado profesor.999002 con la carga 601 completa sin declarar
    Cuando profesor.999002 abre P4 de la carga 601
    Entonces la línea aparece antes de «Guardar declaración» en el documento

  @spec025 @corte1 @US-332 @delegado_a_vitest
  Escenario: La coordinación de la carrera no ve la línea de declarar
    Dado los tres R-17 de 999001 listos
    Cuando direccion.amb abre P12 del curso 999001
    Entonces P12 no trae «Al declarar, el R-18 queda listo para descargar.»
