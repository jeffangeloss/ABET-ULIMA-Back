# language: es
#
# Escenarios de aceptación de US-396 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: Los mensajes sin leer suman en la campana
  Como parte de una conversación, quiero que la campana me avise de un mensaje nuevo, para no abrir «Mensajes» a cada rato.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y una conversación del curso con profesor.902 que tiene dos mensajes inventados

  @spec028 @corte2 @US-396
  Escenario: La campana suma conversaciones y no mensajes
    Dado dos mensajes de profesor.902 y uno de profesor.903 sin leer
    Cuando coordinacion.curso pide la ruta 34
    Entonces conversaciones_sin_leer vale 2, con un recordatorio sin leer sin_leer vale 3
    Y la respuesta no trae nombres, identificadores de cuenta ni textos

  @spec028 @corte2 @US-396
  Escenario: El mensaje propio no cuenta como sin leer
    Cuando profesor.902 envía un mensaje y pide la ruta 34
    Entonces sin_leer no sube por su propio mensaje

  @spec028 @corte2 @US-396 @delegado_a_vitest
  Esquema del escenario: El panel dice con quién es cada conversación sin leer y la abre en «Mensajes»
    Dado <cuenta> con una conversación que tiene 2 mensajes sin leer y otra sin ninguno
    Cuando abre el panel y pulsa la línea de mensajes
    Entonces la única línea de mensajes dice «<linea>» y abre «Mensajes» con esa conversación
    Y el panel no trae el texto de ningún mensaje y la dirección no lleva ningún identificador de cuenta

    Ejemplos:
      | cuenta             | linea                                                        |
      | profesor.902       | Coordinación del curso 999001, 2 mensajes sin leer           |
      | coordinacion.curso | Docente de la sección 902, curso 999001, 2 mensajes sin leer |

  @spec028 @corte2 @US-396 @delegado_a_vitest
  Esquema del escenario: Si la lista de conversaciones falla se dice solo cuántas son
    Dado dos conversaciones con mensajes sin leer y la ruta 39 simulada que responde 500
    Cuando la cuenta abre <lugar>
    Entonces se lee «Tiene 2 conversaciones con mensajes sin leer.» con «Abrir Mensajes» y sin un mensaje de error

    Ejemplos:
      | lugar               |
      | el panel            |
      | «Mi siguiente paso» |

  @spec028 @corte2 @US-396 @delegado_a_vitest
  Esquema del escenario: Sin conversaciones sin leer no se pide la lista ni sale la tarjeta
    Dado la ruta 34 simulada que <respuesta>
    Cuando la cuenta abre «Mi siguiente paso» y después el panel
    Entonces no sale ninguna petición a la ruta 39 y no se lee «Mensajes nuevos»

    Ejemplos:
      | respuesta                         |
      | trae conversaciones_sin_leer en 0 |
      | responde 500                      |

  @spec028 @corte2 @US-396 @delegado_a_vitest
  Escenario: La tarjeta «Mensajes nuevos» va al final de «Mi siguiente paso»
    Dado dos documentos pendientes y una conversación con un mensaje sin leer
    Cuando la cuenta abre «Mi siguiente paso»
    Entonces la tarjeta sale después de los pasos, con una línea que abre esa conversación en «Mensajes»
    Y los pasos, su orden, la marca «Ahora», el botón principal y el conteo del menú son los mismos que sin ella

  @spec028 @corte2 @US-396
  Escenario: Abrir la conversación la marca leída hasta el último mensaje visto
    Dado dos mensajes sin leer de los que profesor.902 vio el primero
    Cuando pide la ruta 42 hasta el primero
    Entonces la ruta 42 responde 204 y queda 1 sin leer
    Y pedirla otra vez hasta uno anterior no aumenta los sin leer

  @spec028 @corte2 @US-396
  Esquema del escenario: Nadie marca leída una conversación ajena
    Cuando <cuenta> pide la ruta 42 de la conversación con profesor.902
    Entonces la ruta 42 responde <estado>
    Y los sin leer de sus dos partes no cambian

    Ejemplos:
      | cuenta                    | estado |
      | nadie con sesión          | 401    |
      | profesor.901              | 403    |
      | direccion.amb             | 403    |
      | la coordinación de 999002 | 403    |

  @spec028 @corte2 @US-396
  Escenario: La otra parte no ve si su mensaje se leyó
    Dado un mensaje de profesor.902 leído por coordinacion.curso
    Cuando profesor.902 pide las rutas 39 y 40
    Entonces ninguna trae la lectura de la otra parte

  @spec028 @corte2 @US-396
  Esquema del escenario: Un mensaje de otra conversación no sirve para marcar la lectura
    Cuando profesor.902 pide la ruta 42 hasta <mensaje>
    Entonces la ruta 42 responde 422 y sus sin leer no cambian

    Ejemplos:
      | mensaje                         |
      | un mensaje de otra conversación |
      | un mensaje que no existe        |

  @spec028 @corte2 @US-396
  Escenario: Dos lecturas a la vez conservan la más avanzada
    Cuando llegan a la vez dos lecturas de profesor.902, hasta el primero y hasta el segundo mensaje
    Entonces las dos responden 204 y queda leída hasta el segundo

  @spec028 @corte2 @US-396 @delegado_a_vitest
  Escenario: Leer la conversación baja la campana sin esperar otra carga
    Dado la campana en 1 por una conversación
    Cuando la cuenta abre esa conversación y la ruta 42 responde 204
    Entonces se pide la ruta 34 y la campana queda sin número

  @spec028 @corte2 @US-396 @delegado_a_vitest
  Esquema del escenario: Un conteo viejo se corrige con una sola petición
    Dado la campana en 1 por una conversación que la cuenta ya leyó en otra pestaña
    Cuando la cuenta abre <lugar> y la ruta 39 responde sin mensajes sin leer
    Entonces se quita <pieza> y la ruta 34 se pide una sola vez más
    Y con esa respuesta la campana queda sin número

    Ejemplos:
      | lugar               | pieza                        |
      | el panel            | la línea de mensajes         |
      | «Mi siguiente paso» | la tarjeta «Mensajes nuevos» |
