# language: es
#
# Escenarios de aceptación de US-367 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). P7 escribe, debajo de cada
# sección, la línea de los trabajos con los textos R27-018 a R27-021, como texto dentro de la lista y no como columna (AD-465).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-342.
#
# Este archivo usa solo datos inventados, con la respuesta simulada de la ruta 17 de las secciones 410, 416 y 417 de 450002 en
# 2026-2 y correos del dominio reservado example.invalid.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La coordinación ve los trabajos en su avance
  Como coordinación, quiero leer en P7, debajo de cada sección, cuántos evaluados tienen su trabajo, para saber a qué profesor
  recordarle.

  @spec027 @corte1 @US-367 @delegado_a_vitest
  Esquema del escenario: Cada estado de los trabajos tiene su texto en P7
    Dado la ruta 17 con la 410 en «trabajos» de estado <estado>, con <evaluados> evaluados y <ligados> ligados
    Cuando coordinacion.ambiental@example.invalid abre P7
    Entonces la 410 trae la línea «<texto>»

    Ejemplos:
      | estado           | evaluados | ligados | texto                                                                          |
      | COMPLETO         | 11        | 11      | Trabajos de los alumnos, 11 de 11 evaluados, completo.                         |
      | INCOMPLETO       | 11        | 8       | Trabajos de los alumnos, 8 de 11 evaluados.                                    |
      | SIN_REVISAR      | 11        | null    | Trabajos de los alumnos sin revisar.                                           |
      | REVISAR_DE_NUEVO | 11        | null    | Trabajos de los alumnos por revisar de nuevo, el export o la plantilla cambió. |

  @spec027 @corte1 @US-367 @delegado_a_vitest
  Escenario: La sección sin carga publicada no lleva línea de trabajos
    Dado la ruta 17 con la 417 en «trabajos» null
    Cuando coordinacion.ambiental@example.invalid abre P7
    Entonces la 417 no trae ninguna línea que empiece con «Trabajos de los alumnos»

  @spec027 @corte1 @US-367 @delegado_a_vitest
  Escenario: Un Back sin el campo trabajos no rompe la lista
    Dado la ruta 17 sin la clave «trabajos» en ninguna sección
    Cuando coordinacion.ambiental@example.invalid abre P7
    Entonces P7 lista las secciones con sus demás líneas, sin ninguna línea de trabajos y sin ningún mensaje de error

  @spec027 @corte1 @US-367 @delegado_a_vitest
  Escenario: El texto de los trabajos no depende solo del color
    Dado la ruta 17 con la 410 en «trabajos» de estado INCOMPLETO, con 11 evaluados y 8 ligados
    Cuando coordinacion.ambiental@example.invalid abre P7
    Entonces la línea de trabajos es un texto dentro del elemento de la lista de la 410 y no una celda de tabla
    Y leída sin estilos dice «Trabajos de los alumnos, 8 de 11 evaluados.»
