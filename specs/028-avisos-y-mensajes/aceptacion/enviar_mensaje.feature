# language: es
#
# Escenarios de aceptación de US-393 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: Enviar un mensaje de solo texto
  Como coordinación o como profesor del curso, quiero escribir a la otra parte dentro del sistema, para resolver una duda del registro sin buscar su correo.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y una conversación del curso con profesor.902 que tiene dos mensajes inventados

  @spec028 @corte2 @US-393
  Esquema del escenario: El primer mensaje abre la conversación
    Dado profesor.901 sin mensajes con la coordinación
    Cuando <cuenta> envía «¿Puede revisar la sección?» en la conversación con profesor.901
    Entonces la ruta 41 responde 201 con el mensaje
    Y la base guarda una conversación y un mensaje

    Ejemplos:
      | cuenta             |
      | profesor.901       |
      | coordinacion.curso |

  @spec028 @corte2 @US-393
  Esquema del escenario: El largo del mensaje tiene límites
    Cuando profesor.902 envía un texto de <largo>
    Entonces la ruta 41 responde <estado>

    Ejemplos:
      | largo           | estado |
      | 1 carácter      | 201    |
      | 1000 caracteres | 201    |
      | 1001 caracteres | 422    |
      | solo espacios   | 422    |

  @spec028 @corte2 @US-393
  Esquema del escenario: Un código o un correo rechaza el mensaje sin repetir el valor
    Cuando profesor.902 envía un texto con <dato>
    Entonces la ruta 41 responde 422 con «El mensaje no puede llevar códigos ni correos. Escríbalo sin datos de estudiantes.»
    Y ni la respuesta ni el registro contienen el valor
    Y la base no guarda el mensaje

    Ejemplos:
      | dato                                  |
      | el código inventado 99000001          |
      | el código 99000001 pegado a una letra |
      | un correo de example.invalid          |

  @spec028 @corte2 @US-393
  Esquema del escenario: Un número que no es un código se acepta
    Cuando profesor.902 envía «<texto>»
    Entonces la ruta 41 responde 201

    Ejemplos:
      | texto                             |
      | Faltan 11 de 12 en la sección 902 |
      | La reunión es el 30/12/2026       |
      | El PI 5.2 quedó en 78,0 %         |

  @spec028 @corte2 @US-393
  Escenario: La base rechaza un código aunque la API se salte la validación
    Cuando se inserta en la base un mensaje con el código inventado 99000001
    Entonces la base lo rechaza por su restricción

  @spec028 @corte2 @US-393
  Escenario: Un reintento no duplica el mensaje
    Dado un mensaje de profesor.902 enviado con una clave de envío
    Cuando el mismo pedido llega otra vez con la misma clave
    Entonces la ruta 41 responde 200 con el mensaje ya guardado, también con el cupo del minuto agotado
    Y la base conserva un solo mensaje

  @spec028 @corte2 @US-393
  Esquema del escenario: Nadie escribe en una conversación ajena
    Cuando <cuenta> envía un mensaje en la conversación con profesor.902
    Entonces la ruta 41 responde <estado>
    Y la base no guarda el mensaje

    Ejemplos:
      | cuenta                    | estado |
      | nadie con sesión          | 401    |
      | profesor.901              | 403    |
      | direccion.amb             | 403    |
      | la coordinación de 999002 | 403    |

  @spec028 @corte2 @US-393
  Escenario: Demasiados mensajes seguidos esperan
    Dado 10 mensajes de profesor.902 en el último minuto
    Cuando envía otro
    Entonces la ruta 41 responde 429 con «Envió muchos mensajes seguidos. Espere un minuto.»

  @spec028 @corte2 @US-393
  Esquema del escenario: Un mensaje enviado no se edita ni se borra
    Cuando el rol de la aplicación intenta <accion> un mensaje guardado
    Entonces la base responde el SQLSTATE 42501
    Y la API no tiene una ruta para hacerlo

    Ejemplos:
      | accion |
      | editar |
      | borrar |

  @spec028 @corte2 @US-393
  Esquema del escenario: Una clave ya usada con otro envío se rechaza sin devolver el mensaje
    Dado un mensaje de profesor.902 enviado con una clave de envío
    Cuando esa cuenta usa la misma clave con <cambio>
    Entonces la ruta 41 responde 409 con «Ese envío ya se usó con otro mensaje. Escriba el mensaje otra vez.»
    Y la respuesta no trae ningún mensaje y la base no cambia

    Ejemplos:
      | cambio            |
      | otro texto        |
      | otra conversación |

  @spec028 @corte2 @US-393
  Escenario: Los envíos a la vez no pasan del cupo
    Dado una coordinación con 9 mensajes en el último minuto
    Cuando envía a la vez un mensaje a dos docentes distintos
    Entonces uno responde 201 y el otro 429

  @spec028 @corte2 @US-393
  Escenario: Dos primeros mensajes a la vez abren una sola conversación
    Dado profesor.901 sin mensajes con la coordinación
    Cuando las dos partes envían a la vez su primer mensaje
    Entonces la base guarda una conversación con dos mensajes

  @spec028 @corte2 @US-393
  Esquema del escenario: La API y la base juzgan igual cada texto
    Cuando <texto> se envía por la ruta 41 y se inserta en la base ya normalizado
    Entonces las dos <resultado>

    Ejemplos:
      | texto                                      | resultado   |
      | una palabra con la tilde en dos caracteres | lo aceptan  |
      | un texto con salto de línea y tabulación   | lo aceptan  |
      | solo espacios duros                        | lo rechazan |
      | una fecha escrita con 8 cifras seguidas    | lo rechazan |
      | un teléfono de 9 cifras                    | lo aceptan  |
      | una referencia de tres letras y 8 cifras   | lo rechazan |
      | solo un espacio de ancho cero              | lo rechazan |
      | solo un relleno coreano                    | lo rechazan |
      | solo un braille en blanco                  | lo rechazan |
      | un espacio de ancho cero junto a una letra | lo aceptan  |
      | un emoji compuesto con U+200D              | lo aceptan  |

  @spec028 @corte2 @US-393
  Esquema del escenario: Lo que el filtro no reconoce se guarda
    Cuando profesor.902 envía <texto>
    Entonces la ruta 41 responde 201, porque el filtro reconoce solo 8 cifras seguidas y correos

    Ejemplos:
      | texto                                       |
      | un código inventado con un espacio en medio |
      | un nombre inventado                         |
