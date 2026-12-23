# language: es
#
# Escenarios de aceptación de US-388 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La coordinación recuerda desde «Avance del registro» y ve si se leyó
  Como coordinación del curso, quiero enviar el recordatorio donde veo lo que falta y saber si se leyó, para decidir a quién llamar.

  @spec028 @corte1 @US-388 @delegado_a_vitest
  Escenario: P7 ofrece el recordatorio solo donde se puede enviar
    Dado P7 de coordinacion.curso con la 901 lista, la 902 sin carga y la 903 sin declarar
    Cuando carga la tarjeta del curso
    Entonces la 902 y la 903 traen «Enviar recordatorio» y la 901 no
    Y la tarjeta trae «Enviar recordatorio a 2 secciones»

  @spec028 @corte1 @US-388 @delegado_a_vitest
  Escenario: Enviar a todas pide confirmar cuántas secciones lo reciben
    Dado P7 con tres secciones con pasos pendientes, una de ellas recordada hoy
    Cuando la coordinación pulsa el envío a todas
    Entonces P7 pide confirmar el envío a 2 secciones
    Y cancelar no envía ninguna petición a la ruta 37

  @spec028 @corte1 @US-388 @delegado_a_vitest
  Esquema del escenario: P7 dice si se leyó el último recordatorio
    Dado la 902 con un recordatorio cuyo estado de lectura es <lectura>
    Cuando carga la tarjeta del curso
    Entonces la 902 dice «<texto>»

    Ejemplos:
      | lectura                            | texto                                                           |
      | sin leer                           | Recordatorio enviado el 23/12/2026. Sin leer.                   |
      | leído por su único docente         | Recordatorio enviado el 23/12/2026. Leído.                      |
      | leído por sus dos docentes         | Recordatorio enviado el 23/12/2026. Leído.                      |
      | leído por uno de sus dos docentes  | Recordatorio enviado el 23/12/2026. Lo leyó 1 de 2 docentes.    |
      | leído por dos de sus tres docentes | Recordatorio enviado el 23/12/2026. Lo leyeron 2 de 3 docentes. |

  @spec028 @corte1 @US-388 @delegado_a_vitest
  Escenario: Con el recordatorio de hoy el botón explica la espera
    Dado la 902 con un recordatorio de hoy
    Cuando carga la tarjeta del curso
    Entonces su botón está deshabilitado y dice cuándo se puede enviar otro

  @spec028 @corte1 @US-388
  Escenario: P7 no nombra a los docentes ni muestra correos
    Dado la 902 con un recordatorio leído
    Cuando coordinacion.curso pide la ruta 36
    Entonces la respuesta trae solo las claves de su lista cerrada
    Y no trae nombres, correos, usuario_id ni datos de estudiantes

  @spec028 @corte1 @US-388
  Esquema del escenario: El estado de los recordatorios es solo de la coordinación del curso
    Cuando <cuenta> pide la ruta 36 del curso 999001
    Entonces la respuesta es <estado>

    Ejemplos:
      | cuenta                    | estado |
      | nadie con sesión          | 401    |
      | profesor.902              | 403    |
      | direccion.amb             | 403    |
      | la coordinación de 999002 | 403    |

  @spec028 @corte1 @US-388 @delegado_a_vitest
  Escenario: La carrera ve P7 sin los controles del recordatorio
    Dado P7 de direccion.amb con el curso 999001
    Cuando carga la tarjeta del curso
    Entonces la tarjeta no trae «Enviar recordatorio» ni la fecha límite para editar
    Y no sale ninguna petición a la ruta 36

  @spec028 @corte1 @US-388 @delegado_a_vitest
  Escenario: P7 no ofrece recordar una sección sin docente a quien enviarlo
    Dado la 903 con una carga publicada sin declarar y sin otro docente activo que la propia coordinación
    Cuando carga la tarjeta del curso
    Entonces la 903 dice «La sección no tiene otro docente a quien recordar.» y no trae el botón
    Y el envío del curso no la cuenta

  @spec028 @corte1 @US-388 @delegado_a_vitest
  Escenario: P7 dice qué secciones no recibieron el recordatorio
    Dado un envío a dos secciones de las que una declaró su R-17 después de cargar P7
    Cuando la ruta 37 responde con una enviada y una omitida
    Entonces P7 dice «Se envió a 1 de 2 secciones.» y vuelve a pedir la ruta 36
