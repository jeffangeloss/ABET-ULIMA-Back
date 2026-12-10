# language: es
#
# Escenarios de aceptación de US-129 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta). La ruta 22 entrega a la
# coordinación un libro de Excel con el R-18 propuesto de un curso en un periodo, armado desde abet.v_r17_por_pi y la
# declaración vigente de cada carga, mientras no llegue la plantilla oficial de la carrera (D-72).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base desechable de la suite tiene el periodo 2026-2 con 450002 secciones 410 y 411 en el plan de estudios de
#   AMB, como tests/cargas_de_prueba.py. «Con carga PUBLICADA» es una carga del arnés C.publicar() con exports
#   inventados, y «con su declaración vigente» es C.declarar() sobre esa carga.
# - «direccion.amb@example.invalid» es una cuenta COORDINADOR activa, creada en el escenario, con una fila de
#   acceso.coordinacion_alcance de la carrera AMB y sin periodo. Hace el papel del Director de la carrera.
# - «coord.450010@example.invalid» es una cuenta COORDINADOR activa con una sola fila de alcance de 450010 en 2026-2.
# - La ruta 22 es GET /api/resumen-curso/r18.xlsx (propuesta), con los parámetros periodo y asignatura.
# - El tipo de un libro de Excel es application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, la constante XLSX
#   de app/rutas/cargas.py.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.
# - Enmienda del 2026-12-09 (spec 017, T012). El libro trae seis hojas, con «Síntesis por PI» entre «Acciones de mejora» y
#   «Constancia», y antes de ella nombraba cinco. Los escenarios de la hoja nueva viven en
#   specs/017-clasificacion-y-sintesis/aceptacion/r18_sintesis_bloque.feature y r18_sintesis_conteos.feature.

Característica: Descarga del R-18 propuesto de un curso
  Como coordinación de la carrera o del curso, quiero descargar en un solo Excel el R-18 propuesto de un curso del
  periodo, para llevar a la reunión de mejora las cifras de todas sus secciones sin armarlas a mano.

  @spec016 @corte1 @US-129
  Escenario: La coordinación de la carrera descarga el R-18 de un curso con dos secciones publicadas
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Y que 450002 tiene en 2026-2 las secciones 410 y 411 con carga PUBLICADA y su declaración vigente
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "2026-2" y asignatura "450002"
    Entonces la respuesta es 200 con el tipo de un libro de Excel
    Y la cabecera Content-Disposition trae attachment y el nombre R018_450002_2026-2_PROPUESTA.xlsx
    Y las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff
    Y el libro trae las hojas «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora», «Síntesis por PI» y «Constancia», en ese orden

  @spec016 @corte1 @US-129
  Escenario: Un PROFESOR pide el R-18 y recibe 403 sin que la API lea ninguna sección
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "2026-9" y asignatura "450002"
    Entonces la respuesta es 403 con el código SOLO_COORDINACION y el detail «Esta página es de la Coordinación.»
    Y la API no llama a permisos.secciones_visibles

  @spec016 @corte1 @US-129
  Esquema del escenario: Un curso fuera del alcance o sin cargas publicadas responde 409 con el mismo detail
    Dado que "<cuenta>" tiene la sesión iniciada con rol "COORDINADOR"
    Y que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y 450003 tiene la sección 410 sin carga PUBLICADA
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "2026-2" y asignatura "<asignatura>"
    Entonces la respuesta es 409 con el código SIN_R18_LISTO y el detail «Ninguna sección del curso tiene una carga publicada para el R-18.» (propuesta)
    Y la respuesta no dice si el curso tiene secciones

    Ejemplos:
      | cuenta                        | asignatura |
      | coord.450010@example.invalid  | 450002     |
      | direccion.amb@example.invalid | 450003     |

  @spec016 @corte1 @US-129
  Esquema del escenario: Un pedido mal formado de la coordinación responde 422 después del 403
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "<periodo>" y asignatura "<asignatura>"
    Entonces la respuesta es 422 con el código <codigo>
    Y la API no llama a permisos.secciones_visibles

    Ejemplos:
      | periodo | asignatura | codigo                 |
      | 2026-9  | 450002     | PERIODO_MAL_FORMADO    |
      | 2026-2  | 45A002     | ASIGNATURA_MAL_FORMADA |
      | 2026-2  |            | ASIGNATURA_MAL_FORMADA |

  @spec016 @corte1 @US-129
  Escenario: La marca de propuesta se ve en cada hoja y en las propiedades del libro
    Dado un R-18 de 450002 del 2026-2 descargado por "direccion.amb@example.invalid"
    Cuando openpyxl abre el libro
    Entonces la celda A1 de cada hoja dice «PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera.»
    Y las cabeceras de cada tabla empiezan en la fila 2 o más abajo
    Y el título y el asunto de las propiedades del libro dicen «R-18 propuesto»

  @spec016 @corte1 @US-129
  Escenario: El sistema no agrega al libro códigos de estudiante, correos ni nombres de personas
    Dado un R-18 de 450002 del 2026-2 armado con "sintetico_20262_450002_410.xlsx" y "export_inventado_411.xlsx"
    Cuando se leen todas las celdas de todas las hojas
    Entonces ninguna celda que escribe el sistema tiene un número de ocho cifras seguidas ni un correo
    Y ninguna celda tiene un nombre de profesor ni una columna declarada_por

  @spec016 @corte1 @US-129
  Escenario: La descarga es de solo lectura y deja una línea de registro sin correos
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Y que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y la 411 sin carga
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "2026-2" y asignatura "450002"
    Entonces la ruta lee en una sola transacción REPEATABLE READ y READ ONLY
    Y el registro abet.api tiene una línea WARNING con evento=descarga_r18, su usuario_id, el periodo, la asignatura y las secciones incluidas y omitidas
    Y la línea no tiene correos ni nombres

  # Cambio del 2026-12-10 (spec 020, G4-015). El sujeto de «no las mezcla» es el sistema. El título del escenario no cambia. Su paso decía, hasta el 2026-12-09, «El
  # curso tiene cargas de más de una carrera en el periodo, y el R-18 propuesto no las mezcla.».
  @spec016 @corte1 @US-129
  Escenario: Un curso con cargas de dos carreras en el periodo no mezcla sus cifras
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Y que 450002 tiene en 2026-2 una carga PUBLICADA de AMB y otra de una segunda carrera inventada
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "2026-2" y asignatura "450002"
    Entonces la respuesta es 409 con el código CURSO_DE_VARIAS_CARRERAS y el detail «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18 propuesto.» (propuesta)
