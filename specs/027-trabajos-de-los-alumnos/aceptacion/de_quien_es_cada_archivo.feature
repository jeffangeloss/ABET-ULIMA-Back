# language: es
#
# Escenarios de aceptación de US-371 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). El profesor marca en la
# lista de evaluados al alumno o a los integrantes del grupo de cada archivo y la pieza que es, solo en la memoria de la pestaña.
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-333.
#
# Este archivo usa solo datos inventados, con los 11 evaluados de la sección 450002/410 de 2026-2, de 99000001 a 99000011, la
# plantilla general y tres archivos inventados A, B y C ya listados.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Indicar de quién es cada archivo
  Como profesor, quiero marcar en la lista de evaluados al alumno o a los integrantes del grupo de cada archivo, y la pieza que
  es, para que el paquete diga qué trabajo respalda el nivel de cada alumno.

  @spec027 @corte1 @US-371 @delegado_a_vitest
  Escenario: Un archivo queda ligado a los 5 integrantes de su grupo
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y el archivo A listado
    Cuando el profesor marca 99000001, 99000002, 99000003, 99000004 y 99000005 en el archivo A
    Entonces el archivo A queda con 5 códigos
    Y la cuenta dice «5 de 11 evaluados con su trabajo»

  @spec027 @corte1 @US-371 @delegado_a_vitest
  Escenario: Un archivo queda ligado a un solo alumno
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y el archivo C listado
    Cuando el profesor marca 99000011 en el archivo C
    Entonces el archivo C queda con 1 código, 99000011

  @spec027 @corte1 @US-371 @delegado_a_vitest
  Escenario: Cada archivo elige una pieza de la plantilla
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, la plantilla de prueba de 450002 con «Trabajo» y «Bitácora» y el archivo A listado
    Cuando el profesor abre la lista de piezas del archivo A
    Entonces la lista ofrece solo «Trabajo» y «Bitácora»
    Y al elegir «Bitácora» el archivo A queda en esa pieza

  @spec027 @corte1 @US-371 @delegado_a_vitest
  Escenario: Un no evaluado no aparece para elegir
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con 99000012 y 99000013 rechazadas en el export, y el archivo A listado
    Cuando el profesor mira las casillas del archivo A
    Entonces hay 11 casillas, de 99000001 a 99000011
    Y no hay casilla de 99000012 ni de 99000013

  @spec027 @corte1 @US-371 @delegado_a_vitest
  Escenario: Quitar un código lo deja sin trabajo
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y los 11 códigos marcados en los archivos A, B y C
    Cuando el profesor desmarca 99000011
    Entonces la cuenta dice «10 de 11 evaluados con su trabajo»
    Y el aviso dice «Falta el trabajo de 1 evaluado, 99000011.»

  @spec027 @corte1 @US-371 @delegado_a_vitest
  Escenario: La asignación no se guarda en el navegador ni en el servidor
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y el registro de las peticiones de red
    Cuando el profesor marca códigos en los archivos A, B y C
    Entonces localStorage y sessionStorage quedan vacíos y no se crea ninguna base de IndexedDB
    Y no sale ninguna petición después de la lectura de la ruta 32
