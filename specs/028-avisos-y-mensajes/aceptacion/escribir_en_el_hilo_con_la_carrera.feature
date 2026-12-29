# language: es
#
# Escenarios de aceptación de US-401 de la spec 028-avisos-y-mensajes (épica EP-28), enmienda del 2026-12-29 (ABET-23), entrega 4.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados. El curso 999001 está en el plan
# vigente de la carrera AMB, que coordina direccion.amb. Ningún paso se ejecuta antes de su tarea (T1007 a T1012).

Característica: Cualquiera de las dos coordinaciones escribe en el hilo con la carrera
  Como coordinación de la carrera o del curso, quiero escribir primero cuando lo necesito, para no esperar a que la otra parte empiece.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 en el plan vigente de la carrera AMB, con su coordinación coordinacion.curso
    Y direccion.amb con la fila de la carrera AMB, sin ningún mensaje entre las dos

  @spec028 @corte4 @US-401
  Esquema del escenario: El primer mensaje de cualquiera de los dos lados abre el hilo con la carrera
    Cuando <cuenta> envía un mensaje al hilo del curso 999001 con carrera AMB
    Entonces la ruta 41 responde 201 con el lado <lado> y la base guarda un solo hilo del curso con esa carrera

    Ejemplos:
      | cuenta             | lado         |
      | coordinacion.curso | COORDINACION |
      | direccion.amb      | CARRERA      |

  @spec028 @corte4 @US-401
  Esquema del escenario: Nadie más escribe en el hilo con la carrera
    Cuando <cuenta> envía un mensaje al hilo del curso 999001 con carrera AMB
    Entonces la ruta 41 responde <estado> y la base no cambia

    Ejemplos:
      | cuenta                           | estado |
      | nadie con sesión                 | 401    |
      | profesor.902                     | 403    |
      | la coordinación de 999002        | 403    |
      | la coordinación de otra carrera  | 403    |
      | una cuenta COORDINADOR sin filas | 403    |

  @spec028 @corte4 @US-401
  Esquema del escenario: El hilo con la carrera aplica las mismas reglas de texto
    Cuando direccion.amb envía <texto> al hilo
    Entonces la ruta 41 responde 422 sin repetir el valor y la base no guarda nada

    Ejemplos:
      | texto                        |
      | un texto vacío               |
      | un texto de 1001 caracteres  |
      | el código inventado 99000001 |
      | un correo inventado          |

  @spec028 @corte4 @US-401
  Escenario: El cupo por minuto suma las conversaciones y los hilos con la carrera
    Dado coordinacion.curso con 9 mensajes a docentes y 1 a la carrera en el último minuto
    Cuando envía otro mensaje al hilo con la carrera
    Entonces la ruta 41 responde 429

  @spec028 @corte4 @US-401
  Escenario: Un reintento en el hilo con la carrera no duplica el mensaje
    Cuando direccion.amb envía dos veces el mismo texto con la misma clave
    Entonces la primera respuesta es 201, la segunda es 200 con el mismo mensaje y la base guarda uno

  @spec028 @corte4 @US-401
  Escenario: Una clave usada con un docente no sirve para el hilo con la carrera
    Dado un mensaje de coordinacion.curso a profesor.902 con una clave de envío
    Cuando envía el mismo texto con esa clave al hilo con la carrera
    Entonces la ruta 41 responde 409 sin ningún mensaje

  @spec028 @corte4 @US-401
  Escenario: Dos primeros mensajes a la vez abren un solo hilo con la carrera
    Cuando coordinacion.curso y direccion.amb envían a la vez el primer mensaje
    Entonces las dos respuestas son 201 y la base guarda un hilo con los dos mensajes

  @spec028 @corte4 @US-401
  Escenario: El hilo con la carrera de un periodo cerrado se lee y no se escribe
    Dado un hilo del curso con la carrera en 2026-1, con mensajes y con sus filas de ese periodo
    Cuando direccion.amb lo lee y después envía un mensaje
    Entonces la ruta 40 responde 200 con puede_escribir falso
    Y la ruta 41 responde 409 con «La conversación es de un periodo anterior y solo se puede leer.»

  @spec028 @corte4 @US-401
  Escenario: Un mensaje del hilo con la carrera no se edita ni se borra
    Dado un mensaje de direccion.amb en el hilo
    Cuando el rol abet_app intenta cambiar su texto o borrarlo
    Entonces la base responde el SQLSTATE 42501
