# language: es
#
# Escenarios de aceptación de US-394 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La pantalla «Mensajes»
  Como coordinación o como profesor del curso, quiero ver mis conversaciones y escribir en una sola pantalla, para seguir el hilo de cada una.

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: Cada cuenta ve sus conversaciones con el nombre que le corresponde
    Dado la sesión de <cuenta> con la API simulada
    Cuando abre «Mensajes»
    Entonces la lista muestra <contraparte>

    Ejemplos:
      | cuenta             | contraparte                                    |
      | profesor.902       | «Coordinación del curso 999001»                |
      | coordinacion.curso | el nombre del docente que tiene nombre         |
      | coordinacion.curso | «Docente de la sección 903» si no tiene nombre |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: El aviso de privacidad está siempre a la vista junto al campo
    Dado una conversación abierta
    Cuando la cuenta escribe un texto largo
    Entonces el aviso «No escriba nombres, códigos ni notas de estudiantes.» sigue a la vista
    Y el campo lo anuncia con aria-describedby

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: Un mensaje rechazado conserva el texto en el campo
    Dado la ruta 41 simulada que responde <estado>
    Cuando la cuenta envía un mensaje
    Entonces el campo conserva el texto y el error sale junto a él
    Y el mensaje no aparece como enviado

    Ejemplos:
      | estado |
      | 422    |
      | 429    |
      | 500    |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: El texto se muestra como texto
    Dado un mensaje con «<b>hola</b> https://example.invalid»
    Cuando se dibuja la conversación
    Entonces se lee tal cual, sin negrita y sin enlace

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: El navegador no guarda los mensajes
    Dado una conversación abierta con un texto a medio escribir
    Cuando la cuenta cierra la sesión
    Entonces localStorage y sessionStorage quedan con 0 entradas de mensajes
    Y otra cuenta en la misma pestaña no ve la conversación ni el texto

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: Una cuenta sin conversaciones posibles no ve la entrada del menú
    Dado la sesión de direccion.amb sin secciones propias ni cursos que coordine
    Cuando carga el menú
    Entonces no trae «Mensajes»
    Y al escribir la dirección de «Mensajes» llega a su pantalla de llegada

  @spec028 @corte2 @US-394 @playwright
  Esquema del escenario: El recorrido completo del chat funciona en teléfono y en computadora
    Dado la API local con datos inventados a <ancho> px
    Cuando la coordinación escribe a un docente, el docente lo lee y responde
    Entonces cada parte ve los dos mensajes y la página no se desplaza a lo ancho

    Ejemplos:
      | ancho |
      | 375   |
      | 1100  |
