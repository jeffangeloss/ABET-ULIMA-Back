# language: es
#
# Escenarios de aceptación de US-341 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. La sección «La carrera» lista cada curso que no puede
# cerrar su R-18 y por qué.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-306.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La sección «La carrera»
  Como coordinación de la carrera, quiero ver cada curso que no puede cerrar su R-18 y por qué, para saber a quién preguntar.

  @spec025 @corte2 @US-341 @delegado_a_vitest
  Escenario: Un curso sin un export trae su motivo y su botón
    Dado la 999002/901 sin export
    Cuando direccion.amb ingresa
    Entonces «La carrera» dice «999002 no puede cerrar su R-18. Falta el R-17 de la sección 901, sin export.»
    Y trae el botón secundario «Ir a 999002 para ver qué falta»

  @spec025 @corte2 @US-341 @delegado_a_vitest
  Escenario: Una sección sin profesor se dice como tal
    Dado la 999001/903 sin profesor asignado
    Cuando direccion.amb ingresa
    Entonces «La carrera» dice «999001 no puede cerrar su R-18. Falta el R-17 de la sección 903, sin profesor asignado.»

  # Cambio del 2026-12-19 (FR-353 y AD-489, de la auditoría de la enmienda). Escenario nuevo del límite escrito. «La carrera» lista solo
  # los cursos con un R-17 que falta, y un curso en el paso 2 o 3 del R-18 es de su coordinación del curso.
  @spec025 @corte2 @US-341 @delegado_a_vitest
  Escenario: Un curso con sus R-17 listos y el R-18 sin declarar no aparece en «La carrera»
    Dado la 999001/901, la 999001/902 y la 999001/903 con su R-17 listo y el R-18 de 999001 sin declarar
    Cuando direccion.amb ingresa
    Entonces «La carrera» no nombra el curso 999001
