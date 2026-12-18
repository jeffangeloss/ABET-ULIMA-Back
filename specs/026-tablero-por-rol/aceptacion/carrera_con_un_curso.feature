# language: es
#
# Escenarios de aceptación de US-353 de la spec 026-tablero-por-rol (épica EP-26, propuesta). La carrera con un curso elegido, en P8.
# Spec: specs/026-tablero-por-rol/spec.md, FR-315.
#
# Este archivo usa solo datos inventados, con la carrera Industrial con 999103 «Física I» y 999104, correos del dominio reservado
# example.invalid y el periodo 2026-1. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La carrera con un curso elegido
  Como coordinación de la carrera, quiero elegir un curso y ver sus profesores y secciones, para pasar del resultado de la carrera al del
  curso sin cambiar de pantalla.

  @spec026 @corte1 @US-353 @delegado_a_vitest
  Escenario: Elegir un curso trae sus profesores y sus secciones
    Dado coordinacion.industrial@example.invalid, que coordina la carrera, con los cursos 999103 «Física I» y 999104 en 2026-1
    Cuando elige el curso 999103
    Entonces la pantalla trae la tarjeta con la línea de secciones, «SO y sus indicadores» y «Por profesor y sección»
    Y el riel suma los mosaicos de profesor y de sección de la 999103 y no los de la 999104

  @spec026 @corte1 @US-353 @delegado_a_vitest
  Escenario: Volver a «sin curso» limpia los filtros de profesor y de sección
    Dado coordinacion.industrial@example.invalid con la 999103 elegida, el profesor «Profesor Inventado Uno» y la sección 301
    Cuando vuelve a «sin curso» quitando el mosaico del curso 999103
    Entonces el riel no ofrece los mosaicos de profesor ni de sección
    Y al elegir otra vez la 999103 no queda elegido ningún profesor ni sección
