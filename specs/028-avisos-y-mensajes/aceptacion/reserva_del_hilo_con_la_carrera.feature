# language: es
#
# Escenarios de aceptación de US-405 de la spec 028-avisos-y-mensajes (épica EP-28), enmienda del 2026-12-29 (ABET-23), entrega 4.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados. El curso 999001 está en el plan
# vigente de la carrera AMB, que coordina direccion.amb. Ningún paso se ejecuta antes de su tarea (T1007 a T1012).

Característica: El docente no sabe del hilo con la carrera y lo anterior no cambia
  Como universidad, quiero que ninguna ruta muestre a un docente que este hilo existe, para que las coordinaciones conversen con reserva.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 en el plan vigente de la carrera AMB, con su coordinación coordinacion.curso
    Y direccion.amb con la fila de la carrera AMB y un hilo del curso con la carrera que tiene dos mensajes inventados

  @spec028 @corte4 @US-405
  Esquema del escenario: El docente recibe lo mismo con el hilo con la carrera y sin él
    Dado las respuestas de profesor.902 en un mundo igual donde el curso y la carrera nunca conversan
    Cuando profesor.902 pide <peticion>
    Entonces el estado, las claves y los valores son los mismos en los dos mundos
    Y solo puede cambiar el número de mensaje_id, que es una serie de todo el sistema

    Ejemplos:
      | peticion                                                |
      | la ruta 34                                              |
      | la ruta 39                                              |
      | la ruta 40 de su conversación                           |
      | la ruta 40 con carrera AMB                              |
      | la ruta 41 con carrera AMB                              |
      | la ruta 42 con carrera AMB hasta un mensaje del hilo    |
      | la ruta 42 de su conversación hasta un mensaje del hilo |
      | la ruta 40 con una carrera que no existe                |

  @spec028 @corte4 @US-405
  Escenario: Las claves nuevas valen cero y vacío para todo docente
    Cuando profesor.902 pide las rutas 34 y 39
    Entonces sin_leer_con_la_carrera vale 0 y con_la_carrera sale vacía
    Y conversaciones trae solo su conversación, con las claves de antes

  @spec028 @corte4 @US-405
  Escenario: El docente que dejó el curso no llega al hilo con la carrera
    Dado profesor.902 sin ninguna sección del curso 999001
    Cuando pide las rutas 39 y 40 del curso, sin carrera y con carrera AMB
    Entonces la lista no trae el curso y la ruta 40 responde 403 en los dos casos

  @spec028 @corte4 @US-405
  Escenario: La migración conserva las conversaciones con los docentes
    Dado una base en V1_26 con una conversación de profesor.902, dos mensajes y una lectura
    Cuando corre la migración del hilo con la carrera
    Entonces la conversación, los mensajes y la lectura conservan todos sus valores
    Y las rutas 39 a 42 responden a sus dos partes lo mismo que antes, salvo la clave con_la_carrera vacía

  @spec028 @corte4 @US-405
  Esquema del escenario: La base rechaza una conversación con dos contrapartes o con ninguna
    Cuando el dueño de la base inserta una conversación con <contraparte>
    Entonces la base responde el SQLSTATE 23514

    Ejemplos:
      | contraparte               |
      | un docente y una carrera  |
      | ningún docente ni carrera |

  @spec028 @corte4 @US-405
  Esquema del escenario: La consulta de control encuentra un lado que no es del hilo
    Dado un mensaje sembrado a propósito con el lado <lado> en <hilo>
    Cuando corre la consulta de control de los mensajes
    Entonces devuelve su identificador sin el texto
    Y sin esa siembra devuelve 0 filas, también después de cambiar las dos coordinaciones

    Ejemplos:
      | lado     | hilo                            |
      | PROFESOR | el hilo con la carrera          |
      | CARRERA  | una conversación con un docente |

  @spec028 @corte4 @US-405
  Escenario: El hilo con la carrera queda fuera del respaldo, los reportes y los registros
    Cuando corre el respaldo, los roles de los reportes consultan los mensajes y direccion.amb envía un mensaje
    Entonces el archivo no trae ninguna fila de mensajes y los roles reciben el SQLSTATE 42501
    Y la línea del registro trae la cuenta, el curso y la carrera, sin el texto
