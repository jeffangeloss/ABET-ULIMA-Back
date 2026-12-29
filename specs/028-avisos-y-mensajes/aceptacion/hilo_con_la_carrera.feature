# language: es
#
# Escenarios de aceptación de US-400 de la spec 028-avisos-y-mensajes (épica EP-28), enmienda del 2026-12-29 (ABET-23), entrega 4.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados. El curso 999001 está en el plan
# vigente de la carrera AMB, que coordina direccion.amb. Ningún paso se ejecuta antes de su tarea (T1007 a T1012).

Característica: Las dos coordinaciones leen su hilo y nadie más
  Como coordinación de un curso, quiero un hilo con la coordinación de mi carrera, para tratar el registro del curso sin buscar un correo.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 en el plan vigente de la carrera AMB, con su coordinación coordinacion.curso
    Y direccion.amb con la fila de la carrera AMB y un hilo del curso con la carrera que tiene dos mensajes inventados

  @spec028 @corte4 @US-400
  Esquema del escenario: Cada coordinación lee los mismos mensajes del hilo con la carrera
    Cuando <cuenta> pide la ruta 40 del curso 999001 con carrera AMB
    Entonces la respuesta trae los dos mensajes en orden, con COORDINACION o CARRERA en el lado de cada uno

    Ejemplos:
      | cuenta             |
      | coordinacion.curso |
      | direccion.amb      |

  @spec028 @corte4 @US-400
  Esquema del escenario: Nadie más lee el hilo con la carrera
    Cuando <cuenta> pide la ruta 40 del curso 999001 con carrera AMB
    Entonces la ruta 40 responde <estado>
    Y la respuesta es la misma si el hilo no tiene ningún mensaje

    Ejemplos:
      | cuenta                                | estado |
      | nadie con sesión                      | 401    |
      | profesor.902                          | 403    |
      | la coordinación de 999002             | 403    |
      | la coordinación de otra carrera       | 403    |
      | una cuenta COORDINADOR sin filas      | 403    |
      | una cuenta de la carrera dada de baja | 401    |

  @spec028 @corte4 @US-400
  Escenario: Todas las cuentas de la carrera leen y escriben en el mismo hilo
    Dado otra cuenta activa con la fila de la carrera AMB
    Cuando esa cuenta lee el hilo y envía un mensaje
    Entonces la ruta 40 le responde los dos mensajes anteriores y la ruta 41 responde 201
    Y direccion.amb y coordinacion.curso leen los tres mensajes en el mismo hilo

  @spec028 @corte4 @US-400
  Escenario: Un curso en el plan de dos carreras tiene dos hilos separados
    Dado el curso 999001 también en el plan vigente de otra carrera inventada, con su propia coordinación
    Cuando coordinacion.curso pide la ruta 39
    Entonces con_la_carrera trae un hilo del curso por cada carrera
    Y la coordinación de cada carrera recibe solo el suyo, y 403 al pedir el de la otra

  @spec028 @corte4 @US-400
  Escenario: Un curso fuera del plan vigente no tiene hilo con la carrera
    Dado el curso 999002 de 2026-2 fuera del plan vigente de la carrera AMB
    Cuando su coordinación y direccion.amb piden las rutas 39 y 40 de ese curso con carrera AMB
    Entonces con_la_carrera no trae ese curso y la ruta 40 les responde 403

  @spec028 @corte4 @US-400
  Escenario: La lista nombra a la otra coordinación sin datos de personas
    Dado coordinacion.curso y direccion.amb con un nombre inventado cada una
    Cuando las dos piden la ruta 39
    Entonces cada hilo trae el código del curso y el código y el nombre de la carrera
    Y ninguna respuesta de las rutas 39 a 41 trae el nombre, el correo ni el identificador de cuenta de quien escribe

  @spec028 @corte4 @US-400
  Esquema del escenario: Una petición mal dirigida al hilo con la carrera se rechaza
    Cuando coordinacion.curso pide la ruta 40 del curso 999001 con <consulta>
    Entonces la ruta 40 responde <estado>

    Ejemplos:
      | consulta                    | estado |
      | carrera y profesor a la vez | 422    |
      | una carrera mal formada     | 422    |
      | una carrera que no existe   | 403    |

  @spec028 @corte4 @US-400
  Escenario: Las filas de carrera no abren las conversaciones con los docentes
    Dado una conversación de profesor.902 con la coordinación del curso 999001
    Cuando direccion.amb pide la ruta 40 de esa conversación con profesor.902
    Entonces la ruta 40 responde 403
    Y la lista conversaciones de su ruta 39 sale vacía
