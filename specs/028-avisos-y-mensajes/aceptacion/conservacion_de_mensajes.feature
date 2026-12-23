# language: es
#
# Escenarios de aceptación de US-398 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: Los mensajes quedan fuera de los respaldos, los reportes y los registros
  Como universidad, quiero saber dónde quedan los mensajes, para decidir cuánto tiempo se conservan.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y una conversación del curso con profesor.902 que tiene dos mensajes inventados

  @spec028 @corte2 @US-398
  Esquema del escenario: Los roles de los reportes no leen los mensajes
    Cuando el rol <rol> consulta la tabla de mensajes
    Entonces la base responde el SQLSTATE 42501

    Ejemplos:
      | rol             |
      | abet_lectura    |
      | powerbi_lectura |

  @spec028 @corte2 @US-398
  Escenario: El respaldo lleva la tabla sin sus mensajes
    Dado una base inventada con dos mensajes
    Cuando corre el respaldo
    Entonces el archivo trae la definición de las tablas de mensajes
    Y no trae ninguna fila de esas tablas

  @spec028 @corte2 @US-398
  Esquema del escenario: Ningún registro lleva el texto de un mensaje
    Cuando profesor.902 envía <mensaje>
    Entonces el registro trae el evento, el usuario_id y el estado
    Y no trae el texto, un nombre ni un correo

    Ejemplos:
      | mensaje                                     |
      | un mensaje que se acepta                    |
      | un mensaje con el código inventado 99000001 |
      | un mensaje que falla con 500                |

  @spec028 @corte2 @US-398
  Escenario: Mientras la carrera no fije un plazo no se borra ningún mensaje
    Dado un mensaje de un periodo anterior
    Cuando corren las migraciones y las rutas de esta spec
    Entonces el mensaje sigue en la base
    Y ninguna tarea programada borra mensajes

  @spec028 @corte2 @US-398
  Escenario: La consulta de control encuentra un código en un mensaje
    Dado un mensaje con un código inventado sembrado sin la restricción
    Cuando corre la consulta de control de los mensajes
    Entonces devuelve su identificador sin el texto
    Y sin esa siembra devuelve 0 filas, también después de cambiar la coordinación y el docente
