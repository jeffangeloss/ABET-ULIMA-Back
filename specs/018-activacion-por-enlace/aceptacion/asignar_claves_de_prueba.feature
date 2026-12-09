# language: es
#
# Escenarios de aceptación de US-171 de la spec 018-activacion-por-enlace (épica EP-18). db/herramientas/asignar_claves.py
# queda solo para las cuentas @example.invalid de las pruebas y los humos, en cualquier marca de entorno, y deja de existir
# su bandera de correos reales de la spec 016. Las personas reales escriben su contraseña con un enlace.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - La herramienta corre en su modo local (--local) contra la copia desechable, con un getpass simulado, como en
#   tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py, que se reescribe con esta spec.
# - "La bandera retirada" es la bandera de la spec 016 que admitía correos de personas reales con la marca production. La
#   herramienta ya no la define, y argparse responde con "unrecognized arguments".
# - CLAVES_DOMINIO es la marca de rechazo que ya existía en asignar_claves.sql y que ahora rige para toda marca.
# - "Una persona real" es "profesor.real@ejemplo.test", dominio reservado que no es example.invalid.

Característica: asignar_claves.py queda solo para cuentas de prueba
  Como administrador técnico, quiero que asignar_claves.py deje de aceptar correos de personas reales y quede solo para
  las cuentas @example.invalid, para dejar de conocer y de escribir las contraseñas de los profesores.

  Antecedentes:
    Dado la copia desechable de la base con V1_18 aplicada
    Y la cuenta activa "profesor.real@ejemplo.test" con rol PROFESOR
    Y la cuenta activa "docente410@example.invalid" con rol PROFESOR

  @spec018 @corte2 @US-171 @SC-049
  Esquema del escenario: Un correo de persona real se rechaza con cualquier marca de entorno
    Dado la base con la marca "<marca>"
    Cuando Jefferson corre "asignar_claves.py --local --correos profesor.real@ejemplo.test" con una contraseña de prueba por getpass
    Entonces la salida termina con el código 1
    Y el error comienza con "CLAVES_DOMINIO" y dice que solo se admiten correos de example.invalid
    Y acceso.credencial no gana ninguna fila de esa cuenta

    Ejemplos:
      | marca                      |
      | abet.entorno=preview       |
      | abet.entorno=production    |
      | sin marca                  |

  @spec018 @corte2 @US-171 @SC-049
  Escenario: Una lista con una persona real y una cuenta de prueba no escribe ninguna
    Cuando Jefferson corre "asignar_claves.py --local --correos docente410@example.invalid,profesor.real@ejemplo.test" con una contraseña de prueba por getpass
    Entonces la salida termina con el código 1
    Y el error comienza con "CLAVES_DOMINIO"
    Y acceso.credencial no gana ninguna fila

  @spec018 @corte2 @US-171 @SC-049
  Escenario: Una cuenta de prueba sigue funcionando con --archivo-claves
    Dado el archivo de claves "claves_de_humo" con modo 600 y la línea "docente410@example.invalid Frase-larga-de-ejemplo-2026"
    Cuando Jefferson corre "asignar_claves.py --local --correos docente410@example.invalid --archivo-claves claves_de_humo"
    Entonces la salida termina con el código 0
    Y acceso.credencial tiene 1 fila de "docente410@example.invalid" con hash_clave que empieza por "$argon2id$"

  @spec018 @corte2 @US-171 @SC-049
  Escenario: La bandera retirada ya no existe
    Cuando Jefferson corre "asignar_claves.py --rama principal --confirmo-principal --correos docente410@example.invalid" con la bandera retirada
    Entonces la salida termina con el código 2
    Y el error contiene "unrecognized arguments"
    Y no se pide ninguna contraseña por getpass

  @spec018 @corte2 @US-171 @SC-049
  Escenario: Con --rama principal se sigue exigiendo --confirmo-principal
    Cuando Jefferson corre "asignar_claves.py --rama principal --correos docente410@example.invalid"
    Entonces la salida termina con el código 2
    Y no se abre ninguna conexión

  @spec018 @corte2 @US-171 @SC-049
  Escenario: El camino por el Windows sigue llevando las claves por la entrada estándar
    Cuando se prueba "asignar_claves.py --rama develop --correos docente410@example.invalid" con el doble de subprocess.run, que solo admite el programa ssh
    Entonces ningún argumento del proceso hijo contiene la contraseña ni una clave de Neon
    Y la entrada estándar de ssh las lleva

  @spec018 @corte2 @US-171 @SC-049
  Escenario: Los textos de la spec 013 y 016 que citaban la bandera quedan alineados
    Cuando se lee asignar_claves.py y asignar_claves.sql
    Entonces ninguno de los dos archivos define ni nombra la bandera retirada ni el parámetro "produccion"
    Y BR-ACCESO-16 y BR-ACCESO-19 de specs/features/acceso/acceso.spec.md traen su cambio fechado del 2026-12-09
