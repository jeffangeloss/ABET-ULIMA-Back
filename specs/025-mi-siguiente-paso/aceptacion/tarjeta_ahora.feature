# language: es
#
# Escenarios de aceptación de US-322 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). P13 «Mi siguiente paso» muestra una tarjeta con lo que toca
# ahora, su sombrero, la línea del documento, la razón y un solo botón principal.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-277 a FR-283.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La tarjeta «Ahora» de la llegada
  Como profesor mayor que entra por primera vez, quiero llegar a una sola pantalla que me diga qué hacer ahora con un solo botón,
  para no perderme entre secciones y menús.

  @spec025 @corte1 @US-322 @delegado_a_vitest
  Escenario: Sin export la tarjeta pide subir el export de la sección
    Dado profesor.999002 con la 999002/901 sin ninguna carga
    Cuando profesor.999002 ingresa
    Entonces P13 trae el título «Mi siguiente paso»
    Y la tarjeta trae el sombrero «Profesor», la marca «Ahora» y la línea «R-17 de la sección 901 · Paso 1 de 4»
    Y la tarjeta trae el título «Subir el export de la sección 901»
    Y el único botón principal de P13 es «Ir a subir el export de la sección 901»

  @spec025 @corte1 @US-322 @delegado_a_vitest
  Escenario: Con la última carga rechazada la tarjeta pide el export corregido
    Dado profesor.999002 con la última carga de la 999002/901 RECHAZADA
    Cuando profesor.999002 ingresa
    Entonces la tarjeta trae la línea «R-17 de la sección 901 · Paso 1 de 4»
    Y la razón dice «La última carga se rechazó y no se publicó.»
    Y el único botón principal de P13 es «Ir a subir el export corregido de la sección 901»

  @spec025 @corte1 @US-322 @delegado_a_vitest
  Escenario: Con PI sin completar la tarjeta pide escribir el análisis
    Dado profesor.999002 con la carga 601 PUBLICADA de la 999002/901 sin declaración
    Y el PI 1.1 sin causa y el PI 2.1 con causa y acción
    Cuando profesor.999002 ingresa
    Entonces la tarjeta trae la línea «R-17 de la sección 901 · Paso 2 de 4»
    Y la razón dice «Falta escribir el análisis de 1 de 2 PI.»
    Y el único botón principal de P13 es «Ir a escribir el análisis de la sección 901»

  @spec025 @corte1 @US-322 @delegado_a_vitest
  Escenario: Con todo escrito y sin declarar la tarjeta pide declarar el R-17
    Dado profesor.999002 con la carga 601 PUBLICADA de la 999002/901 y sus dos PI completos sin declarar
    Cuando profesor.999002 ingresa
    Entonces la tarjeta trae la línea «R-17 de la sección 901 · Paso 3 de 4»
    Y el único botón principal de P13 es «Ir a declarar el R-17 de la sección 901»

  @spec025 @corte1 @US-322 @delegado_a_vitest
  Escenario: Con cambios sin declarar sobre una declaración anterior la tarjeta pide declarar de nuevo
    Dado profesor.999002 con la carga 601 declarada y cambios_sin_declarar verdadero con los dos PI completos
    Cuando profesor.999002 ingresa
    Entonces la tarjeta trae la línea «R-17 de la sección 901 · Paso 3 de 4»
    Y la razón dice «Tiene cambios sin declarar. El R-17 sale con la declaración anterior hasta que pulse Guardar declaración.»

  # Cambio del 2026-12-17 (J-208, valor provisional «manda US-60»). El control del archivo de P3 queda cerca de y=1290 px a 375x812,
  # debajo de «Antes de subir» de US-60 (spec 007), así que el humo anota su posición y exige a la vista la línea del paso de P3. El
  # último paso vuelve a exigirse cuando Jefferson decida J-208.
  # Cambio del 2026-12-17 (J-208 cerrada por Jefferson, «Confirmo»). Manda US-60 y P3 no cambia, así que el último paso exige a la
  # vista la línea del paso de P3, que es lo que el humo comprueba. El título no cambia, para el cotejo con el humo.
  @spec025 @corte1 @US-322 @playwright
  Escenario: El botón de la tarjeta abre la pantalla con la acción a la vista en el celular
    Dado profesor.999002 con la 999002/901 sin ninguna carga, en una ventana de 375x812
    Cuando profesor.999002 ingresa y pulsa «Ir a subir el export de la sección 901»
    Entonces se abre P3 de la 999002/901
    Y la línea «R-17 de la sección 901 · Paso 1 de 4, subir el export» se ve sin desplazar

  @spec025 @corte1 @US-322 @delegado_a_vitest
  Escenario: La llegada tiene una sola marca «Ahora» y un solo botón principal
    Dado profesor.901 con tres secciones sin export
    Cuando profesor.901 ingresa
    Entonces P13 trae una sola marca «Ahora»
    Y P13 trae un solo botón principal

  @spec025 @corte1 @US-322 @delegado_a_vitest
  Escenario: Ningún texto de la llegada trae una fecha o un plazo
    Dado profesor.901 con tres secciones sin export
    Cuando profesor.901 ingresa
    Entonces ningún texto de P13 trae una fecha, un día de la semana, un mes ni la palabra «plazo»
