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
  Escenario: El navegador no guarda los mensajes durante la sesión ni al cerrarla
    Dado una conversación abierta con un texto a medio escribir
    Cuando la cuenta envía un mensaje y después cierra la sesión
    Entonces localStorage y sessionStorage tienen 0 entradas de mensajes antes y después del cierre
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

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: «Ver mensajes anteriores» suma los que faltan sin perder el lugar
    Dado una conversación abierta con más de 50 mensajes
    Cuando la cuenta pulsa «Ver mensajes anteriores»
    Entonces los anteriores salen encima y el mensaje que se leía sigue a la vista
    Y el control desaparece cuando no hay más

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: Dos docentes sin nombre de la misma sección se distinguen
    Dado dos docentes de la 903 sin nombre en el sistema
    Cuando coordinacion.curso abre «Mensajes»
    Entonces la lista dice «Docente 1 de la sección 903» y «Docente 2 de la sección 903»
    Y no muestra ningún correo ni identificador de cuenta

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: Perder el acceso limpia la conversación
    Dado una conversación abierta con un texto a medio escribir
    Cuando la ruta <ruta> responde 403
    Entonces la pantalla quita los mensajes y el texto, para la consulta y dice «La conversación no está a su cargo.»

    Ejemplos:
      | ruta |
      | 40   |
      | 41   |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: Una respuesta tardía de otra conversación se descarta
    Dado una petición de la conversación con profesor.902 que todavía no responde
    Cuando la coordinación abre la de profesor.903 y después llega esa respuesta
    Entonces la pantalla muestra solo la conversación con profesor.903
