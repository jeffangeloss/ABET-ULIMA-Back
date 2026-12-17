# language: es
#
# Escenarios de aceptación de US-339 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. La coordinación del curso que no dicta llega a P13
# con su R-18.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-306.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La llegada de la coordinación del curso que no dicta
  Como coordinación del curso que no dicta, quiero llegar a «Mi siguiente paso» con mi R-18, para no leer el avance completo cuando
  solo me toca un paso.

  @spec025 @corte2 @US-339 @delegado_a_vitest
  Escenario: Con todos los R-17 listos la tarjeta es el R-18 del curso
    Dado coordinacion.curso coordina 999001 sin secciones propias y con los tres R-17 listos
    Cuando coordinacion.curso ingresa
    Entonces la dirección termina en «#/siguiente»
    Y la tarjeta trae el sombrero «Coordinación del curso» y la línea «R-18 del curso 999001 · Paso 2 de 4»

  @spec025 @corte2 @US-339 @delegado_a_vitest
  Escenario: Mientras falten R-17 la coordinación del curso ve la espera
    Dado coordinacion.curso coordina 999001 sin secciones propias y la 999001/901 sin export
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «Por ahora no le toca nada.»

  @spec025 @corte2 @US-339 @delegado_a_vitest
  Escenario: El avance del registro sigue en el menú de la coordinación del curso
    Dado coordinacion.curso coordina 999001 sin secciones propias
    Cuando coordinacion.curso ingresa
    Entonces el menú trae «Mi siguiente paso» y la entrada del avance del registro de hoy
