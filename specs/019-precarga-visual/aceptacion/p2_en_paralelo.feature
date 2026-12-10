# language: es
#
# Escenarios de aceptación de US-191 de la spec 019-precarga-visual (épica EP-19). P2 «Mis secciones» del profesor pide la
# ruta 4 y la ruta 8 a la vez, en lugar de esperar la 4 para pedir la 8, en cada entrada a P2 y no solo al arrancar. La
# historia es la candidata C-186 (revision-historias.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - La ruta 4 es GET /api/secciones y la ruta 8 es GET /api/cargas sin seccion_id, del contrato del Front. Ninguna cambia.
# - La falla de la ruta 8 sigue callada, como pide FR-002 de la spec 007. Esta spec enmienda con fecha solo la frase «ni con
#   la lista vacía» de FR-002 y el escenario «Sin secciones asignadas, P2 dice a quién acudir y no pide la ruta 8» de
#   specs/007-experiencia-por-cuenta/aceptacion/siguiente_paso.feature, cuyo título no cambia.
# - "Sostenida" significa que la ruta simulada no responde hasta que la prueba la libera.
# - Los escenarios los prueba Vitest en el Front (@delegado_a_vitest) con la API simulada.

Característica: P2 del profesor pide la ruta 4 y la ruta 8 a la vez
  Como profesor que abre P2 por el menú, quiero que la lista de mis secciones y la de mis cargas se pidan juntas, para no
  esperar una y después la otra cada vez que vuelvo a P2.

  Antecedentes:
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"

  @spec019 @corte1 @US-191 @SC-056 @delegado_a_vitest
  Escenario: La ruta 8 sale antes de que vuelva la ruta 4
    Dado la ruta 4 sostenida
    Cuando el profesor abre P2 «Mis secciones»
    Entonces la ruta 8 ya salió mientras la ruta 4 no responde
    Y cada una salió una sola vez

  @spec019 @corte1 @US-191 @SC-056 @delegado_a_vitest
  Escenario: Sin secciones, P2 ignora la respuesta de la ruta 8
    Dado la ruta 4 que responde una lista vacía
    Y la ruta 8 que responde una carga RECHAZADA de la sección 410
    Cuando el profesor abre P2 «Mis secciones»
    Entonces ve «No tiene secciones asignadas en este periodo.»
    Y P2 no muestra ninguna tarjeta ni «Ver por qué se rechazó»

  @spec019 @corte1 @US-191 @SC-056 @delegado_a_vitest
  Escenario: Si la ruta 8 falla, P2 dibuja la ruta 4 sin mensaje
    Dado la ruta 4 que responde la sección 410 con tiene_plan "true" y estado "SIN_CARGA"
    Y la ruta 8 que responde 500
    Cuando el profesor abre P2 «Mis secciones»
    Entonces la fila de la sección 410 dice «Falta subir el export de Blackboard de esta sección.»
    Y P2 no muestra ningún mensaje de error ni «Ver por qué se rechazó»

  @spec019 @corte1 @US-191 @SC-056 @delegado_a_vitest
  Escenario: Si fallan la 4 y la 8, P2 muestra solo el error de la 4
    Dado la ruta 4 que responde 500 con «Ocurrió un error interno. Intente de nuevo.»
    Y la ruta 8 que responde 500
    Cuando el profesor abre P2 «Mis secciones»
    Entonces P2 muestra «Ocurrió un error interno. Intente de nuevo.» una sola vez
    Y ningún rechazo de la ruta 8 queda sin manejar

  @spec019 @corte1 @US-191 @SC-056 @delegado_a_vitest
  Escenario: La coordinación sigue sin pedir la ruta 8 en P2
    Dado una sesión de "coordinacion@example.invalid" con rol "COORDINADOR" en lugar de la del profesor
    Y la ruta 4 que responde la sección 410 en estado "SIN_CARGA"
    Cuando abre P2
    Entonces P2 pide la ruta 4
    Y P2 no pide la ruta 8

# Pruebas: tests/spec019/p2_en_paralelo.test.tsx
