# language: es
#
# Escenarios de aceptación de US-395 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La conversación abierta se pone al día sola
  Como parte de una conversación, quiero ver la respuesta sin recargar la pantalla, para conversar con fluidez.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y una conversación del curso con profesor.902 que tiene dos mensajes inventados

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: Con la conversación a la vista se consulta cada 30 segundos
    Dado una conversación abierta con el reloj simulado
    Cuando pasan 90 segundos
    Entonces salen 3 consultas a la ruta 40, cada una desde el último mensaje recibido

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Esquema del escenario: La consulta se detiene cuando nadie mira
    Dado una conversación abierta con el reloj simulado
    Cuando <situacion>
    Entonces no sale ninguna consulta más a la ruta 40

    Ejemplos:
      | situacion                        |
      | la pestaña queda oculta          |
      | la cuenta va a otra pantalla     |
      | la cuenta cierra la conversación |
      | la sesión vence con un 401       |

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: Tras 5 minutos sin actividad la consulta se pausa y lo dice
    Dado una conversación abierta sin actividad de la cuenta
    Cuando pasan 5 minutos
    Entonces las consultas paran y la pantalla dice «La conversación dejó de actualizarse.» con «Actualizar»
    Y escribir o pulsar «Actualizar» reanuda la consulta

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: Una consulta lenta no se encima con la siguiente
    Dado una consulta que tarda 45 segundos
    Cuando pasan 90 segundos
    Entonces nunca hay dos consultas en curso a la vez

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: Una falla espacia las consultas y conserva lo leído
    Dado la ruta 40 simulada que responde 500 tres veces seguidas
    Cuando pasa el tiempo de esos intentos
    Entonces cada espera es el doble de la anterior, hasta 2 minutos
    Y los mensajes ya leídos siguen a la vista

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

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Esquema del escenario: Abrir, volver a la pestaña y enviar ponen al día la conversación
    Dado una conversación con la consulta pausada
    Cuando la cuenta <accion>
    Entonces sale una consulta a la ruta 40 en ese momento y los 30 segundos empiezan de nuevo

    Ejemplos:
      | accion                         |
      | vuelve a abrir la conversación |
      | vuelve a la pestaña            |
      | envía un mensaje               |

  @spec028 @corte2 @US-395 @delegado_a_vitest
  Escenario: La conversación dice cuándo se revisó por última vez
    Dado una conversación abierta con el reloj simulado
    Cuando una consulta responde a las 10:15 en Lima
    Entonces se lee «Se actualiza sola cada 30 segundos mientras esta conversación está abierta. Última revisión: 10:15.»
    Y al pausarse esa línea cambia por «La conversación dejó de actualizarse.»
