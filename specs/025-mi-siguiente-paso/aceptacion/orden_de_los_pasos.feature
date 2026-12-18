# language: es
#
# Escenarios de aceptación de US-323 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). El orden de los pendientes de P13 con varias secciones y
# papeles, el de la V7 con su enmienda del 16-12 (AD-427).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-278 a FR-280.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El orden de los pasos con varias secciones y papeles
  Como profesor que coordina su curso, quiero que la llegada ponga primero lo que falta hacer en mis secciones y después mi R-18,
  para hacer las cosas en el orden en que se destraban.

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: Una sección con cambios sin declarar va antes que una sección sin export
    Dado profesor.901 dicta la 999001/901 sin export y la 999002/901 declarada con cambios sin declarar
    Cuando profesor.901 ingresa
    Entonces la tarjeta es la del R-17 de la sección 901 del curso 999002 en el paso 3
    Y «Después le toca» trae el R-17 de la sección 901 del curso 999001 en el paso 1

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: Las secciones sin cambios siguen el orden de la ruta 4
    Dado profesor.901 dicta la 999001/901 y la 999002/901, las dos sin export, en ese orden en la ruta 4
    Cuando profesor.901 ingresa
    Entonces la tarjeta es la del R-17 de la sección 901 del curso 999001

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: La sección propia va antes que el R-18 del curso que coordina
    Dado coordinacion.curso dicta la 999001/902 y coordina 999001
    Y las tres secciones de 999001 con el R-17 listo y la 999001/902 con cambios sin declarar
    Y el análisis del curso 999001 sin escribir
    Cuando coordinacion.curso ingresa
    Entonces la tarjeta es la del R-17 de la sección 902 en el paso 3
    Y «Después le toca» trae el R-18 del curso 999001 en el paso 2 con el sombrero «Coordinación del curso»

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: Un R-18 que espera R-17 no es un pendiente
    Dado coordinacion.curso dicta la 999001/902 sin export y coordina 999001
    Cuando coordinacion.curso ingresa
    Entonces la tarjeta es la del R-17 de la sección 902 en el paso 1
    Y «Después le toca» no aparece
    Y el conteo del menú es 1

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: Un R-18 con cambios sin declarar va antes que un R-18 por escribir
    Dado coordinacion.curso dicta la 999001/902 declarada y coordina 999001 y 999002
    Y el R-18 de 999001 con todos los R-17 listos y sin escribir
    Y el R-18 de 999002 declarado con cambios sin declarar
    Cuando coordinacion.curso ingresa
    Entonces la tarjeta es la del R-18 del curso 999002 en el paso 3
    Y «Después le toca» trae el R-18 del curso 999001 en el paso 2

  # Cambio del 2026-12-17 (J-207, valor provisional). Escenario nuevo. Con una sola sección, la razón del paso 2 del R-18 nombra la
  # sección en singular, porque R25-022 con {t} en 1 diría «Las 1 secciones tienen su R-17 listo.».
  # Cambio del 2026-12-17 (J-207 cerrada por Jefferson, «Confirmo»). El escenario queda como está.
  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: La razón del paso 2 del R-18 de un curso de una sola sección va en singular
    Dado coordinacion.curso dicta la 999001/902 declarada y coordina 999002
    Y la 999002/901 con el R-17 listo y el análisis del curso 999002 sin escribir
    Cuando coordinacion.curso ingresa
    Entonces la tarjeta es la del R-18 del curso 999002 en el paso 2
    Y la tarjeta dice «La sección 901 tiene su R-17 listo. Ya puede escribir el análisis del curso.»

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: Una sección de otra persona nunca entra en los pasos
    Dado coordinacion.curso dicta la 999001/902 declarada y coordina 999001
    Y la 999001/901 de profesor.901 sin export
    Cuando coordinacion.curso ingresa
    Entonces ningún botón de P13 lleva a subir el export de la sección 901
    Y P13 muestra el estado de espera

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: Un curso que la ruta 29 rechaza con 409 queda fuera sin mensaje
    Dado coordinacion.curso dicta la 999001/902 sin export y coordina 999001 y 999009
    Y la ruta 29 de 999009 responde 409
    Cuando coordinacion.curso ingresa
    Entonces P13 no nombra el curso 999009
    Y P13 no muestra un mensaje de error

  @spec025 @corte1 @US-323 @delegado_a_vitest
  Escenario: Una sección sin plan de medición no es un pendiente
    Dado profesor.999002 con la 999002/901 sin plan de medición
    Cuando profesor.999002 ingresa
    Entonces P13 no trae la marca «Ahora»
    Y el conteo del menú no muestra número
