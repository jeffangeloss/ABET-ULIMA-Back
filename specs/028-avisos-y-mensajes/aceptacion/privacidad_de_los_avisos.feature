# language: es
#
# Escenarios de aceptación de US-391 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: Los avisos no llevan datos de personas
  Como universidad, quiero que ningún aviso ni registro lleve datos de estudiantes ni correos, para cumplir las reglas de privacidad del sistema.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y la 901 con su R-17 declarado, la 902 sin carga y la 903 con una carga publicada sin declarar

  @spec028 @corte1 @US-391
  Escenario: Las respuestas de los avisos traen solo sus claves
    Dado un recordatorio de la 902 y la fecha límite de la carrera AMB
    Cuando se piden las rutas 34, 36, 37 y 38 con la cuenta que las usa
    Entonces cada respuesta trae solo las claves de su lista cerrada y Cache-Control no-store
    Y ninguna trae un código de estudiante, un correo ni un nombre de persona

  @spec028 @corte1 @US-391
  Escenario: La base no tiene dónde escribir un texto en el recordatorio
    Cuando se leen las columnas de las tablas nuevas de la entrega 1
    Entonces ninguna guarda texto libre, nombres, correos ni datos de estudiantes

  @spec028 @corte1 @US-391
  Esquema del escenario: El rol de la aplicación no borra ni reescribe avisos
    Cuando el rol de la aplicación intenta <accion>
    Entonces la base responde el SQLSTATE 42501

    Ejemplos:
      | accion                                |
      | borrar un recordatorio                |
      | cambiar la sección de un recordatorio |
      | borrar una fecha límite               |
      | vaciar la tabla de destinatarios      |

  @spec028 @corte1 @US-391
  Escenario: La línea del registro lleva solo identificadores y cuentas
    Cuando coordinacion.curso envía el recordatorio de la 902 y la 903
    Entonces el registro trae evento=recordatorio_enviado con el usuario_id, el curso y cuántas secciones
    Y no trae nombres ni correos

  @spec028 @corte1 @US-391
  Esquema del escenario: La consulta de control encuentra un recordatorio imposible
    Dado un recordatorio sembrado <falla>
    Cuando corre la consulta de control de los avisos
    Entonces devuelve una fila sin nombres ni correos
    Y sin esa siembra devuelve 0 filas, también después de cambiar la coordinación y el docente

    Ejemplos:
      | falla                              |
      | sin ningún destinatario            |
      | con quien lo envía de destinatario |
      | leído antes de su envío            |

  @spec028 @corte1 @US-391
  Escenario: El respaldo excluye los mensajes antes de que existan sus tablas
    Dado una base inventada sin las tablas de mensajes de la entrega 2
    Cuando corre el respaldo publicado con la entrega 1
    Entonces el respaldo termina bien y nombra las tres tablas que todavía no exige
