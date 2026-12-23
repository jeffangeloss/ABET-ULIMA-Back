# language: es
#
# Escenarios de aceptación de US-397 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: Qué pasa si cambia la coordinación o el docente
  Como coordinación nueva de un curso, quiero encontrar lo que ya se conversó, para no pedir otra vez lo mismo.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y una conversación del curso con profesor.902 que tiene dos mensajes inventados

  @spec028 @corte2 @US-397
  Escenario: La coordinación nueva recibe las conversaciones del curso
    Dado el curso 999001 que pasa de coordinacion.curso a otra cuenta de coordinación
    Cuando la cuenta nueva pide la conversación con profesor.902
    Entonces la ruta 40 responde 200 con los dos mensajes anteriores

  @spec028 @corte2 @US-397
  Esquema del escenario: La coordinación anterior pierde el acceso en su siguiente petición
    Dado el curso 999001 que pasa de coordinacion.curso a otra cuenta de coordinación
    Cuando coordinacion.curso pide <ruta> de la conversación con profesor.902 con la sesión que ya tenía abierta
    Entonces la respuesta es 403

    Ejemplos:
      | ruta       |
      | la ruta 40 |
      | la ruta 41 |
      | la ruta 42 |

  @spec028 @corte2 @US-397
  Escenario: El docente que deja el curso pierde el acceso y la coordinación conserva el hilo
    Dado profesor.902 sin ninguna sección del curso 999001
    Cuando cada parte pide la ruta 40
    Entonces profesor.902 recibe 403
    Y coordinacion.curso recibe 200 con puede_escribir falso

  @spec028 @corte2 @US-397
  Esquema del escenario: No se escribe a quien ya no dicta el curso
    Dado profesor.902 <situacion>
    Cuando coordinacion.curso envía un mensaje en su conversación
    Entonces la ruta 41 responde 409 con «El docente ya no dicta este curso en el periodo.»

    Ejemplos:
      | situacion                     |
      | sin ninguna sección del curso |
      | con su cuenta dada de baja    |

  @spec028 @corte2 @US-397
  Escenario: El docente nuevo de la sección empieza con su conversación vacía
    Dado la 902 que pasa de profesor.902 a una cuenta docente nueva en el curso
    Cuando la cuenta nueva pide su conversación del curso
    Entonces la ruta 40 responde 200 sin mensajes
    Y la conversación de profesor.902 le responde 403

  @spec028 @corte2 @US-397
  Escenario: Un curso sin coordinación activa no recibe mensajes
    Dado el curso 999001 sin una cuenta de coordinación activa
    Cuando profesor.902 envía un mensaje
    Entonces la ruta 41 responde 409 con «El curso no tiene coordinación en este periodo.»
    Y profesor.902 sigue leyendo su conversación

  @spec028 @corte2 @US-397
  Escenario: Un periodo cerrado se lee y no se escribe
    Dado una conversación de 2026-1 con las filas de sus dos partes en ese periodo
    Cuando profesor.902 la lee y después envía un mensaje
    Entonces la ruta 40 responde 200
    Y la ruta 41 responde 409 con «La conversación es de un periodo anterior y solo se puede leer.»

  @spec028 @corte2 @US-397 @delegado_a_vitest
  Escenario: La pantalla avisa que la coordinación puede cambiar
    Dado profesor.902 con su conversación abierta
    Cuando se dibuja la cabecera de la conversación
    Entonces dice «La lee la coordinación del curso, también si cambia la persona.»

  @spec028 @corte2 @US-397
  Escenario: La coordinación nueva empieza con el historial leído
    Dado dos mensajes de profesor.902 que la coordinación anterior no leyó
    Cuando otra cuenta recibe la coordinación del curso y pide la ruta 34
    Entonces conversaciones_sin_leer vale 0
    Y un mensaje posterior de profesor.902 lo sube a 1

  @spec028 @corte2 @US-397
  Escenario: El docente que llega a otra sección conserva su propia conversación
    Dado profesor.901 con mensajes con la coordinación
    Cuando recibe también la 902
    Entonces su conversación del curso sigue siendo una sola y conserva sus mensajes

  @spec028 @corte2 @US-397
  Escenario: La coordinación encuentra la conversación de quien dejó el curso
    Dado profesor.902 sin ninguna sección del curso 999001
    Cuando coordinacion.curso pide la ruta 39
    Entonces la lista trae esa conversación sin secciones y con puede_escribir falso
    Y no trae a una cuenta retirada que nunca tuvo mensajes

  @spec028 @corte2 @US-397
  Escenario: El docente que pasa a coordinar el curso no conserva una conversación consigo mismo
    Dado profesor.902 con mensajes, cuya cuenta pasa a ser la coordinación del curso 999001
    Cuando pide las rutas 39 y 40 de su conversación anterior
    Entonces la lista no la trae y la ruta 40 responde 403

  @spec028 @corte2 @US-397
  Esquema del escenario: Un docente retirado que nunca conversó responde como una conversación ajena
    Dado profesor.901 sin mensajes y sin ninguna sección del curso 999001
    Cuando coordinacion.curso pide la ruta <ruta> con profesor.901
    Entonces la respuesta es 403 con «La conversación no está a su cargo.»

    Ejemplos:
      | ruta |
      | 40   |
      | 41   |
      | 42   |

  @spec028 @corte2 @US-397
  Escenario: El docente conserva su conversación en la lista cuando el curso queda sin coordinación
    Dado el curso 999001 sin una cuenta de coordinación activa
    Cuando profesor.902 pide la ruta 39
    Entonces la lista trae su conversación del curso con puede_escribir falso
