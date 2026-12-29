# language: es
#
# Escenarios de aceptación de US-395 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La conversación abierta se pone al día sin recargar la pantalla
  Como parte de una conversación, quiero ver la respuesta sin recargar la pantalla, para conversar con fluidez.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y una conversación del curso con profesor.902 que tiene dos mensajes inventados

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: Con la conversación a la vista no sale ninguna consulta por reloj
    Dado una conversación abierta con el reloj simulado
    Cuando pasan 10 minutos
    Entonces no sale ninguna consulta a la ruta 40 después de la de abrir

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: Pulsar «Actualizar» dos veces no deja dos consultas a la vez
    Dado una conversación abierta y la ruta 40 simulada que tarda 45 segundos
    Cuando la cuenta pulsa «Actualizar» dos veces seguidas
    Entonces nunca hay dos consultas en curso a la vez

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: Una falla conserva lo leído y no se reintenta sola
    Dado una conversación con mensajes ya leídos y la ruta 40 simulada que pasa a responder 500
    Cuando la cuenta pulsa «Actualizar» y después pasan 10 minutos
    Entonces sale una sola consulta y la pantalla dice «No pudimos cargar los mensajes.»
    Y los mensajes ya leídos siguen a la vista

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Esquema del escenario: Abrir, volver a la pestaña, enviar y «Actualizar» ponen al día la conversación
    Dado una conversación que ya se consultó al abrirla
    Cuando la cuenta <accion>
    Entonces sale una consulta a la ruta 40 en ese momento

    Ejemplos:
      | accion                         |
      | vuelve a abrir la conversación |
      | vuelve a la pestaña            |
      | envía un mensaje               |
      | pulsa «Actualizar»             |

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: La conversación dice cuándo se revisó por última vez
    Dado una conversación abierta con el reloj simulado
    Cuando una consulta responde a las 10:15 en Lima
    Entonces se lee «Última revisión: 10:15. Pulse «Actualizar» para ver si hay mensajes nuevos.»
    Y el botón «Actualizar» está a la vista

  @spec028 @corte2 @US-395
  Escenario: La consulta trae solo lo nuevo
    Cuando profesor.902 pide la ruta 40 desde el primer mensaje
    Entonces la respuesta trae solo el segundo mensaje
    Y desde el segundo trae una lista vacía con 200
    Y con más de 50 nuevos trae los 50 primeros y dice que hay más

  @spec028 @corte2 @US-395
  Escenario: Dos mensajes a la vez no dejan un hueco
    Dado un mensaje de profesor.902 cuya transacción sigue abierta
    Cuando coordinacion.curso envía otro y profesor.902 consulta desde el último que vio
    Entonces ningún mensaje guardado queda sin aparecer en las consultas siguientes
