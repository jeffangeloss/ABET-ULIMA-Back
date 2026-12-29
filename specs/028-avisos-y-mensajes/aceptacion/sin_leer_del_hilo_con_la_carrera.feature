# language: es
#
# Escenarios de aceptación de US-403 de la spec 028-avisos-y-mensajes (épica EP-28), enmienda del 2026-12-29 (ABET-23), entrega 4.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados. El curso 999001 está en el plan
# vigente de la carrera AMB, que coordina direccion.amb. Ningún paso se ejecuta antes de su tarea (T1007 a T1012).

Característica: Los mensajes del hilo con la carrera suman en la campana
  Como coordinación del curso o de la carrera, quiero que la campana cuente también este hilo, para no abrir «Mensajes» a cada rato.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 en el plan vigente de la carrera AMB, con su coordinación coordinacion.curso
    Y direccion.amb con la fila de la carrera AMB y un hilo del curso con la carrera que tiene dos mensajes inventados

  @spec028 @corte4 @US-403
  Escenario: La ruta 34 cuenta el hilo con la carrera en su propia clave
    Dado dos mensajes de direccion.amb y uno de profesor.902 que coordinacion.curso no leyó
    Cuando coordinacion.curso pide la ruta 34
    Entonces sin_leer_con_la_carrera vale 1 y conversaciones_sin_leer vale 1
    Y sin_leer vale 1, porque no suma el hilo con la carrera

  @spec028 @corte4 @US-403
  Escenario: El mensaje de otra cuenta del mismo lado no cuenta como sin leer
    Dado otra cuenta activa con la fila de la carrera AMB
    Cuando esa cuenta envía un mensaje al hilo
    Entonces sin_leer_con_la_carrera no sube para direccion.amb y sube a 1 para coordinacion.curso

  @spec028 @corte4 @US-403
  Escenario: Cada cuenta de la carrera guarda su propia lectura
    Dado un mensaje de coordinacion.curso sin leer y otra cuenta activa con la fila de la carrera AMB
    Cuando direccion.amb lo marca leído con la ruta 42
    Entonces la otra cuenta de la carrera lo conserva sin leer
    Y ninguna respuesta dice a coordinacion.curso si se leyó

  @spec028 @corte4 @US-403
  Esquema del escenario: Nadie más marca leído el hilo con la carrera
    Cuando <cuenta> pide la ruta 42 del curso 999001 con carrera AMB
    Entonces la ruta 42 responde <estado> y ninguna lectura cambia

    Ejemplos:
      | cuenta                          | estado |
      | nadie con sesión                | 401    |
      | profesor.902                    | 403    |
      | la coordinación de otra carrera | 403    |

  @spec028 @corte4 @US-403
  Escenario: Un mensaje de un docente no sirve para marcar leído el hilo con la carrera
    Dado un mensaje de profesor.902 a coordinacion.curso
    Cuando coordinacion.curso pide la ruta 42 con carrera AMB hasta ese mensaje
    Entonces la ruta 42 responde 422 y sus sin leer no cambian

  @spec028 @corte4 @US-403 @delegado_a_vitest
  Esquema del escenario: La campana, el panel y «Mi siguiente paso» cuentan el hilo con la carrera
    Dado la sesión de <cuenta> con sin_leer en 0 y sin_leer_con_la_carrera en 1
    Cuando abre el panel y después «Mi siguiente paso»
    Entonces la campana dice 1 y los dos muestran la línea «<linea>», que abre ese hilo en «Mensajes»
    Y ninguno trae el texto de un mensaje

    Ejemplos:
      | cuenta             | linea                                                                              |
      | coordinacion.curso | Coordinación de la carrera Ingeniería Inventada, curso 999001, 2 mensajes sin leer |
      | direccion.amb      | Coordinación del curso 999001, carrera Ingeniería Inventada, 2 mensajes sin leer   |
