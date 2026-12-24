# language: es
#
# Escenarios de aceptación de US-386 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La coordinación del curso envía un recordatorio
  Como coordinación del curso, quiero recordar el registro a las secciones con pasos pendientes, para no escribir a cada profesor por fuera del sistema.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y la 901 con su R-17 declarado, la 902 sin carga y la 903 con una carga publicada sin declarar

  @spec028 @corte1 @US-386
  Escenario: El recordatorio de una sección llega a quien la dicta
    Cuando coordinacion.curso envía el recordatorio de la 902
    Entonces la ruta 37 responde 201 con la 902 en enviados y 1 en destinatarios
    Y la base guarda un recordatorio de la 902 con profesor.902 como único destinatario y sin leer

  @spec028 @corte1 @US-386
  Escenario: El envío a todas alcanza solo a las secciones con pasos pendientes
    Dado coordinacion.curso con la ruta 36 leída, que da como enviables la 902 y la 903
    Y la 903 que declara su R-17 antes del envío
    Cuando coordinacion.curso envía el recordatorio de la 902 y la 903
    Entonces la ruta 37 responde 201 con la 902 en enviados y la 903 en omitidas con SIN_PENDIENTE
    Y la 901, que la ruta 36 da sin paso pendiente, no va en el pedido ni en la respuesta

  @spec028 @corte1 @US-386
  Escenario: Una sección compartida llega a cada docente activo
    Dado la 902 asignada también a profesor.903 y a una cuenta dada de baja
    Cuando coordinacion.curso envía el recordatorio de la 902
    Entonces la ruta 37 responde 201 con 2 en destinatarios
    Y la base guarda como destinatarios a profesor.902 y profesor.903

  @spec028 @corte1 @US-386
  Escenario: Quien envía no se recuerda a sí mismo
    Dado coordinacion.curso con la ruta 36 leída y la 902 que pasa a tenerla como única docente antes del envío
    Cuando coordinacion.curso envía el recordatorio de la 902 y la 903
    Entonces la 902 sale en omitidas con SIN_DESTINATARIO
    Y la base no guarda ningún recordatorio de la 902

  @spec028 @corte1 @US-386
  Esquema del escenario: Una sección que no espera al profesor no recibe recordatorio
    Dado la 902 en el estado <estado>
    Cuando coordinacion.curso envía el recordatorio de la 902
    Entonces la ruta 37 responde 409 con «La sección no tiene pasos pendientes que recordar.»
    Y la base no guarda ningún recordatorio

    Ejemplos:
      | estado                              |
      | R-17 declarado                      |
      | sin plan de medición                |
      | sin profesor asignado               |
      | más PI que la plantilla y declarada |

  @spec028 @corte1 @US-386
  Escenario: Los cambios sin declarar no se revelan a la coordinación
    Dado la 901 declarada con un borrador posterior de su profesor
    Cuando coordinacion.curso envía el recordatorio de la 901
    Entonces la ruta 37 responde 409 con «La sección no tiene pasos pendientes que recordar.»
    Y ninguna clave de la respuesta dice que hay un borrador

  @spec028 @corte1 @US-386
  Escenario: Una sección recibe un recordatorio por día como máximo
    Dado un recordatorio de la 902 enviado hoy a las 08:00 de Lima
    Cuando coordinacion.curso envía otro de la 902 hoy a las 20:00 de Lima
    Entonces la ruta 37 responde 409 con «Ya envió un recordatorio a esta sección hoy. Puede enviar otro mañana.»
    Y la base conserva un solo recordatorio de la 902 de hoy

  @spec028 @corte1 @US-386
  Escenario: Al día siguiente se puede recordar otra vez
    Dado un recordatorio de la 902 enviado ayer a las 20:00 de Lima
    Cuando coordinacion.curso envía otro de la 902 hoy a las 08:00 de Lima
    Entonces la ruta 37 responde 201 con la 902 en enviados

  @spec028 @corte1 @US-386
  Escenario: Dos envíos a la vez dejan un solo recordatorio
    Cuando llegan a la vez dos envíos de la 902 de coordinacion.curso
    Entonces uno responde 201 y el otro 409
    Y la base conserva un solo recordatorio de la 902 de hoy

  @spec028 @corte1 @US-386
  Esquema del escenario: Solo la coordinación del curso envía recordatorios
    Cuando <cuenta> pide enviar el recordatorio de la 902 del curso 999001
    Entonces la ruta 37 responde <estado> con «<detalle>»
    Y la base no guarda ningún recordatorio

    Ejemplos:
      | cuenta                    | estado | detalle                             |
      | nadie con sesión          | 401    | La sesión venció. Ingrese otra vez. |
      | profesor.902              | 403    | Esta página es de la Coordinación.  |
      | direccion.amb             | 403    | El curso no está a su cargo.        |
      | la coordinación de 999002 | 403    | El curso no está a su cargo.        |

  @spec028 @corte1 @US-386
  Escenario: Una sección de otro curso rechaza el envío entero
    Cuando coordinacion.curso envía a la vez el recordatorio de la 902 del curso 999001 y el de una sección del curso 999002
    Entonces la ruta 37 responde 403 con «La sección no está a su cargo.»
    Y la base no guarda ningún recordatorio

  @spec028 @corte1 @US-386
  Escenario: Un cuerpo mal formado se rechaza antes de mirar de quién es la sección
    Cuando coordinacion.curso envía dos veces en la misma lista una sección del curso 999002
    Entonces la ruta 37 responde 422 con «La petición no tiene la forma esperada.» y no 403
    Y la base no guarda ningún recordatorio

  @spec028 @corte1 @US-386
  Escenario: Un periodo que no es el vigente no recibe recordatorios
    Dado coordinacion.curso con la fila del curso 999001 también en 2026-1
    Cuando envía el recordatorio de la 902 de 2026-1
    Entonces la ruta 37 responde 409 con «Solo se envían recordatorios del periodo vigente.»

  @spec028 @corte1 @US-386
  Escenario: Una carga publicada sin docente activo no tiene a quién recordar
    Dado la 903 con su única cuenta docente dada de baja
    Cuando coordinacion.curso envía el recordatorio de la 903
    Entonces la ruta 37 responde 409 con «La sección no tiene otro docente a quien recordar.»
    Y la respuesta trae solo la clave detail
    Y la base no guarda ningún recordatorio

  @spec028 @corte1 @US-386
  Escenario: Una falla a mitad del envío no deja nada guardado
    Dado una falla provocada al guardar los destinatarios de la 903
    Cuando coordinacion.curso envía el recordatorio de la 902 y la 903
    Entonces la ruta 37 responde 500
    Y la base no guarda ningún recordatorio ni destinatario

  @spec028 @corte1 @US-386
  Esquema del escenario: Una lista de secciones mal formada no envía nada
    Cuando coordinacion.curso envía <lista>
    Entonces la ruta 37 responde 422 con «La petición no tiene la forma esperada.»
    Y la base no guarda ningún recordatorio

    Ejemplos:
      | lista                |
      | una lista vacía      |
      | la 902 repetida      |
      | más de 100 secciones |

  @spec028 @corte1 @US-386
  Esquema del escenario: La coordinación anterior pierde el envío en su petición siguiente
    Dado el curso 999001 que pasa a otra cuenta de coordinación y coordinacion.curso como docente de la 902
    Cuando coordinacion.curso pide la ruta <ruta> del curso
    Entonces la respuesta es 403 y la base no cambia

    Ejemplos:
      | ruta |
      | 36   |
      | 37   |
