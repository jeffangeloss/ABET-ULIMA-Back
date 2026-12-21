# language: es
#
# Escenarios de aceptación de US-324 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). «Después le toca» trae como mucho dos pendientes que siguen al de
# ahora, y el pie lleva a Mis secciones.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-284 y FR-287.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: «Después le toca» y la vista completa
  Como profesor con más de un pendiente, quiero ver lo que sigue sin que compita con lo de ahora y llegar a todas mis secciones,
  para saber cuánto me queda.

  @spec025 @corte1 @US-324 @delegado_a_vitest
  Escenario: Con tres pendientes «Después le toca» trae dos ítems sin la marca «Ahora»
    Dado profesor.901 con la 999001/901, la 999001/903 y la 999002/901 sin export
    Cuando profesor.901 ingresa
    Entonces «Después le toca» trae dos ítems, cada uno con el sombrero «Profesor», su línea del documento y un botón secundario
    Y ningún ítem de «Después le toca» trae la marca «Ahora»

  @spec025 @corte1 @US-324 @delegado_a_vitest
  Escenario: Con cuatro pendientes «Después le toca» sigue con dos ítems
    Dado profesor.901 con cuatro secciones sin export
    Cuando profesor.901 ingresa
    Entonces «Después le toca» trae dos ítems

  @spec025 @corte1 @US-324 @delegado_a_vitest
  Escenario: Con un solo pendiente no aparece «Después le toca»
    Dado profesor.999002 con la 999002/901 sin ninguna carga
    Cuando profesor.999002 ingresa
    Entonces P13 no trae el título «Después le toca»

  @spec025 @corte1 @US-324 @delegado_a_vitest
  Escenario: Dos botones con el mismo verbo no empiezan con las mismas palabras
    Dado profesor.901 con la 999001/901 y la 999001/903 sin export
    Cuando profesor.901 ingresa
    Entonces el botón principal es «Ir a subir el export de la sección 901»
    Y el botón de «Después le toca» es «Ir a subir también el export de la sección 903»
    Y ningún par de botones visibles de P13 empieza con las mismas cuatro palabras

  @spec025 @corte1 @US-324 @delegado_a_vitest
  Escenario: El enlace del pie abre Mis secciones
    Dado profesor.999002 con la 999002/901 sin ninguna carga
    Cuando profesor.999002 ingresa y pulsa «Ver todas mis secciones»
    Entonces se abre P2 «Mis secciones»

  # Cambio del 2026-12-19 (FR-350). Escenario nuevo. El tercer botón con el mismo verbo suma «además», y la regla de las cuatro
  # palabras de FR-284 vale con tres botones.
  @spec025 @corte2 @US-324 @delegado_a_vitest
  Escenario: Con tres botones del mismo verbo el tercero suma «además»
    Dado profesor.901 con la 999001/901, la 999001/902 y la 999001/903 sin export
    Cuando profesor.901 ingresa
    Entonces el botón principal es «Ir a subir el export de la sección 901»
    Y «Después le toca» trae «Ir a subir también el export de la sección 902» y «Ir a subir además el export de la sección 903»
    Y ningún par de botones visibles de P13 empieza con las mismas cuatro palabras
