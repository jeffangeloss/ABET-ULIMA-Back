# language: es
#
# Escenarios de aceptación de US-387 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: El profesor recibe el recordatorio y su lectura queda anotada
  Como profesor, quiero ver en mis avisos que la coordinación me recordó un paso, para atenderlo primero.

  @spec028 @corte1 @US-387
  Escenario: La ruta 34 trae solo los recordatorios de la cuenta
    Dado un recordatorio de la 902 y otro de la 903
    Cuando profesor.902 pide la ruta 34
    Entonces la respuesta trae el recordatorio de la 902 sin leer y sin_leer vale 1
    Y no nombra la 903 ni dice quién lo envió

  @spec028 @corte1 @US-387 @delegado_a_vitest
  Escenario: El recordatorio se une a su documento en el panel y en «Mi siguiente paso»
    Dado la 902 en el paso 1 y un recordatorio de la 902
    Cuando profesor.902 abre «Mi siguiente paso» y después el panel de avisos
    Entonces cada uno trae la 902 una sola vez, en su orden de siempre
    Y los dos dicen que la coordinación del curso lo recordó y cuándo

  @spec028 @corte1 @US-387 @delegado_a_vitest
  Esquema del escenario: Dibujar el recordatorio anota la lectura y baja el contador
    Dado un recordatorio de la 902 sin leer
    Cuando <lugar> dibuja ese recordatorio con la pestaña a la vista
    Entonces sale una sola petición a la ruta 35 con ese recordatorio
    Y con el 204 la campana queda sin número y la memoria de las otras pantallas no se vacía

    Ejemplos:
      | lugar               |
      | el panel            |
      | «Mi siguiente paso» |

  @spec028 @corte1 @US-387 @delegado_a_vitest
  Escenario: Una lectura que falla deja el recordatorio sin leer
    Dado la ruta 35 simulada que responde 500
    Cuando profesor.902 abre el panel
    Entonces la campana conserva su número y el panel sigue a la vista

  @spec028 @corte1 @US-387
  Escenario: Leer dos veces conserva la primera hora
    Dado un recordatorio de la 902 leído por profesor.902 a las 09:00
    Cuando profesor.902 lo anota otra vez con la ruta 35
    Entonces la ruta 35 responde 204 con Cache-Control en no-store
    Y la hora de lectura sigue siendo la de las 09:00

  @spec028 @corte1 @US-387
  Esquema del escenario: Nadie anota la lectura de otra persona
    Dado un recordatorio de la 902
    Cuando <cuenta> pide la ruta 35 con <recordatorio>
    Entonces la ruta 35 responde 403 con «El aviso no está a su cargo.»
    Y el recordatorio sigue sin leer

    Ejemplos:
      | cuenta             | recordatorio      |
      | profesor.901       | el de la 902      |
      | coordinacion.curso | el de la 902      |
      | direccion.amb      | el de la 902      |
      | profesor.902       | uno que no existe |

  @spec028 @corte1 @US-387
  Esquema del escenario: Una lista de recordatorios mal formada no anota ninguna lectura
    Dado un recordatorio de la 902 sin leer
    Cuando profesor.902 pide la ruta 35 con <lista> en recordatorios
    Entonces la ruta 35 responde 422 con «La petición no tiene la forma esperada.»
    Y el recordatorio sigue sin leer

    Ejemplos:
      | lista                                 |
      | una lista vacía                       |
      | el de la 902 repetido                 |
      | 51 números distintos                  |
      | un texto en lugar de un número entero |
      | un objeto con recordatorio_id         |

  @spec028 @corte1 @US-387
  Escenario: El recordatorio se retira cuando la sección ya no lo necesita
    Dado un recordatorio de la 903 sin leer
    Cuando profesor.903 declara el R-17 y pide la ruta 34
    Entonces la respuesta no trae el recordatorio de la 903 y sin_leer vale 0

  @spec028 @corte1 @US-387
  Escenario: Quien deja la sección deja de recibir y de anotar su recordatorio
    Dado un recordatorio de la 902 sin leer
    Y profesor.902 sin su fila de docente en la 902
    Cuando profesor.902 pide la ruta 34
    Entonces la respuesta no trae ningún recordatorio
    Y la ruta 35 con ese recordatorio responde 403

  @spec028 @corte1 @US-387
  Esquema del escenario: Sin sesión no se leen ni se anotan avisos
    Cuando nadie con sesión pide la ruta <ruta>
    Entonces la respuesta es 401

    Ejemplos:
      | ruta |
      | 34   |
      | 35   |

  @spec028 @corte1 @US-387
  Escenario: Un aviso resuelto entre las dos peticiones se anota igual
    Dado profesor.903 con la respuesta de la ruta 34 que trae el recordatorio de la 903
    Cuando declara el R-17 y después pide la ruta 35 con ese recordatorio
    Entonces la ruta 35 responde 204

  @spec028 @corte1 @US-387
  Escenario: Un pedido con un aviso ajeno no anota ninguno
    Dado un recordatorio de la 902 y otro de la 903
    Cuando profesor.902 pide la ruta 35 con los dos
    Entonces la ruta 35 responde 403 y los dos siguen sin leer

  @spec028 @corte1 @US-387
  Escenario: Una fila docente fuera del alcance de la coordinación no da avisos
    Dado una cuenta COORDINADOR de otro curso con una fila de docente en la 902
    Cuando coordinacion.curso recuerda la 902 y esa cuenta pide la ruta 34
    Entonces la cuenta no es destinataria y su respuesta no trae el recordatorio ni la fecha del curso 999001

  @spec028 @corte1 @US-387 @delegado_a_vitest
  Esquema del escenario: La constancia de lectura se dice una sola vez
    Dado dos documentos pendientes de la cuenta con un recordatorio cada uno
    Cuando se dibuja <lugar>
    Entonces «La coordinación del curso ve si abrió este recordatorio.» sale una sola vez, en el primer documento recordado

    Ejemplos:
      | lugar               |
      | el panel            |
      | «Mi siguiente paso» |
