# language: es
#
# Escenarios de aceptación de US-116 de la spec 013-prueba-ambiental-2026-2 (épica EP-13, propuesta). La herramienta de
# contraseñas (db/herramientas/asignar_claves.py) aceptaba un correo de cualquier dominio con la marca preview. Cambio
# del 2026-12-09 (spec 018, US-171): ya no acepta ninguno que no sea de example.invalid, con ninguna marca, porque las
# personas reales escriben su contraseña con un enlace (generar_enlaces.py). Los tres escenarios quedan con el mismo
# número y ahora prueban ese rechazo. La clave de las pruebas llega por un getpass simulado y nunca se escribe en la salida.
#
# Este archivo usa solo datos inventados. «Un correo de otro dominio» es prueba.real@ejemplo.test, un dominio reservado
# para pruebas que no es example.invalid.

Característica: Contraseñas solo para las cuentas de prueba
  Como Jefferson, quiero que la herramienta de contraseñas rechace el correo de una persona real con cualquier marca,
  para no conocer ni escribir la contraseña de ningún profesor.

  Antecedentes:
    Dado una base desechable con prueba.real@ejemplo.test activo como PROFESOR
    Y docente410@example.invalid inactivo como PROFESOR

  @spec013 @corte1 @US-116
  Escenario: Con la marca preview un correo de otro dominio se rechaza
    Dado la marca de entorno preview
    Cuando la herramienta asigna la clave de prueba.real@ejemplo.test
    Entonces termina con error sin escribir
    Y la salida no trae la clave

  @spec013 @corte1 @US-116
  Esquema del escenario: Con cualquier otra marca un correo de otro dominio se rechaza
    Dado la marca de entorno <marca>
    Cuando la herramienta asigna la clave de prueba.real@ejemplo.test
    Entonces termina con error sin escribir

    Ejemplos:
      | marca     |
      | principal |
      | ninguna   |

  @spec013 @corte1 @US-116
  Esquema del escenario: La herramienta no crea ni reactiva cuentas
    Dado la marca de entorno preview
    Cuando la herramienta asigna la clave de <correo>
    Entonces termina con error sin escribir

    Ejemplos:
      | correo                       |
      | no.existe@example.invalid    |
      | docente410@example.invalid   |
