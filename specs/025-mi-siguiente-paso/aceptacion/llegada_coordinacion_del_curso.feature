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

  # Cambio del 2026-12-19 (AD-482 y AD-487). Escenarios nuevos. La nota de US-339 pide decidir la frase de esta cuenta con el R-18
  # declarado, y el paso 4 del R-18 sin descargar es su tarjeta (FR-305).
  @spec025 @corte2 @US-339 @delegado_a_vitest
  Escenario: Con el R-18 declarado y sin descargar la tarjeta es su descarga
    Dado coordinacion.curso coordina 999001 sin secciones propias, con el R-18 declarado y descargado falso
    Cuando coordinacion.curso ingresa
    Entonces la tarjeta trae la línea «R-18 del curso 999001 · Paso 4 de 4» y dice «Declarado. Falta descargarlo.»
    Y el único botón principal de P13 es «Descargar el R-18 del curso 999001»

  @spec025 @corte2 @US-339 @delegado_a_vitest
  Escenario: Sin R-17 propios y con el R-18 declarado
    Dado coordinacion.curso coordina 999001 sin secciones propias, con el R-18 declarado y descargado
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «Ya declaró y descargó el R-18 de su curso. No le falta nada.»
    Y trae el botón «Ver el R-18 del curso 999001»
    Y P13 no dice «No tiene secciones asignadas en el periodo 2026-2.»

  @spec025 @corte2 @US-339 @delegado_a_vitest
  Escenario: Con dos cursos declarados y descargados el fin habla en plural
    Dado coordinacion.curso coordina 999001 y 999002 sin secciones propias, con los dos R-18 declarados y descargados
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «Ya declaró y descargó el R-18 de sus 2 cursos. No le falta nada.»
    Y trae los botones «Ver el R-18 del curso 999001» y «Ver también el R-18 del curso 999002»
