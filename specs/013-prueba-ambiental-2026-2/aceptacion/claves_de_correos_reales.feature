# language: es
#
# Escenarios de aceptación de US-116 de la spec 013-prueba-ambiental-2026-2 (épica EP-13, propuesta). La herramienta de
# contraseñas (propuesta, db/herramientas/asignar_claves.py) acepta un correo de cualquier dominio solo con la marca
# preview. La clave de las pruebas llega por un getpass simulado y nunca se escribe en la salida.
#
# Este archivo usa solo datos inventados. «Un correo de otro dominio» es prueba.real@ejemplo.test, un dominio reservado
# para pruebas que no es example.invalid.

Característica: Contraseñas para los correos reales de develop
  Como Jefferson, quiero asignar desde mi terminal la contraseña de cada profesor de la prueba, para que ingrese sin que
  la clave quede en ningún archivo ni registro.

  Antecedentes:
    Dado una base desechable con prueba.real@ejemplo.test activo como PROFESOR
    Y docente410@example.invalid inactivo como PROFESOR

  @spec013 @corte1 @US-116
  Escenario: Con la marca preview asigna la clave de un correo de otro dominio
    Dado la marca de entorno preview
    Cuando la herramienta asigna la clave de prueba.real@ejemplo.test
    Entonces acceso.credencial guarda un hash Argon2id de esa cuenta
    Y la salida no trae la clave

  @spec013 @corte1 @US-116
  Esquema del escenario: Fuera de develop un correo de otro dominio se rechaza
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
      | no.existe@ejemplo.test       |
      | docente410@example.invalid   |
