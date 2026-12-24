# language: es
#
# Escenarios de aceptación de US-394 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La pantalla «Mensajes»
  Como coordinación o como profesor del curso, quiero ver mis conversaciones y escribir en una sola pantalla o junto al documento del que hablo, para seguir el hilo de cada una.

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

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: La conversación se abre también en la sección y en P7
    Dado la sesión de <cuenta> en <lugar>
    Cuando pulsa «<boton>»
    Entonces la conversación se abre en esa misma pantalla, con el aviso de privacidad, el campo y los mismos textos de «Mensajes»
    Y antes de pulsarlo no sale ninguna petición a la ruta 40

    Ejemplos:
      | cuenta             | lugar                           | boton                                 |
      | profesor.902       | Subir export de la 902          | Escribir a la coordinación del curso  |
      | profesor.902       | Resultado de la carga de la 902 | Escribir a la coordinación del curso  |
      | coordinacion.curso | la fila de la 903 en P7         | Escribir al docente de la sección 903 |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: Solo una conversación está abierta a la vez
    Dado P7 con la conversación de la 902 abierta y el reloj simulado
    Cuando la coordinación abre la de la 903 y pasan 60 segundos
    Entonces la de la 902 se cierra y las consultas por reloj a la ruta 40 son solo las 2 de la 903

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: La conversación no se ofrece a quien no es parte
    Cuando <cuenta> abre <lugar>
    Entonces la pantalla se dibuja completa y no trae ningún botón para escribir

    Ejemplos:
      | cuenta             | lugar                                            |
      | direccion.amb      | P7 con el curso 999001                           |
      | coordinacion.curso | el resultado de la carga de la 903, que no dicta |
      | profesor.902       | el resultado de una carga de un periodo anterior |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: Una sección con dos docentes trae un botón por docente en P7
    Dado la 903 con un docente con nombre inventado y otro sin nombre
    Cuando coordinacion.curso abre P7
    Entonces la fila de la 903 trae un botón por docente y sus textos los distinguen
    Y no muestra ningún correo ni identificador de cuenta

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: El docente no ve el nombre de la coordinación en ningún lugar
    Dado la ruta 39 simulada que por error agrega un nombre inventado de la coordinación
    Cuando profesor.902, con un mensaje sin leer, abre <lugar>
    Entonces se lee «Coordinación del curso 999001» y no se lee ese nombre ni un correo

    Ejemplos:
      | lugar                                       |
      | «Mensajes»                                  |
      | el panel de avisos                          |
      | la tarjeta «Mensajes nuevos»                |
      | la conversación en Subir export             |
      | la conversación en el resultado de la carga |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: Al dejar una conversación se cancela su consulta pendiente
    Dado P7 con la conversación de la 902 abierta y una consulta a la ruta 40 que todavía no responde
    Cuando la coordinación <accion>
    Entonces esa consulta se cancela antes de que salga cualquier otra a la ruta 40

    Ejemplos:
      | accion                            |
      | abre la de la 903                 |
      | cierra la conversación            |
      | elige un filtro que oculta la 902 |
      | va a «Mensajes»                   |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: Sin la pareja en la lista la pantalla sigue igual y sin el botón
    Dado la ruta 39 simulada que <respuesta>
    Cuando la cuenta abre <lugar>
    Entonces la pantalla se dibuja completa, sin un mensaje de error y sin el botón de la conversación

    Ejemplos:
      | respuesta                       | lugar                              |
      | responde 500                    | Subir export de la 902             |
      | responde 500                    | el resultado de la carga de la 902 |
      | responde 500                    | P7                                 |
      | trae solo parejas de otro curso | el resultado de la carga de la 902 |
      | trae solo parejas de otro curso | P7                                 |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Esquema del escenario: Un Back sin mensajes no muestra la entrada ni los botones
    Dado la ruta 34 simulada que <respuesta>
    Cuando profesor.902 abre Subir export de la 902
    Entonces el menú no trae «Mensajes» y la pantalla no trae ningún botón para escribir

    Ejemplos:
      | respuesta                                |
      | responde 200 sin conversaciones_sin_leer |
      | responde 404                             |

  @spec028 @corte2 @US-394 @delegado_a_vitest
  Escenario: Una falla de la ruta 34 no esconde la entrada
    Dado la ruta 34 simulada que responde 500
    Cuando profesor.902 carga el menú
    Entonces el menú trae «Mensajes»
