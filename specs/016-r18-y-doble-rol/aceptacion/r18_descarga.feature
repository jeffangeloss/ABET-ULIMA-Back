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
#
# Cambio del 2026-12-10 (spec 022, US-267). La ruta 22 entrega el R-18 oficial de la carrera, solo con todos los R-17 del curso
# completos y el análisis del curso vigente, con el nombre R018_{asignatura}_{periodo}.xlsx y sin la palabra «propuesto». Quedan
# vivos los escenarios del 403 y de los 422 de la consulta, que no cambian. Los otros seis se retiran, y cada uno deja su
# comentario con el escenario que lo reemplaza en specs/022-r18-oficial/aceptacion/r18_descarga_oficial.feature,
# r18_marcas_y_constancia.feature o r18_resumen_por_categorias.feature. El texto anterior de cada escenario está en el historial
# de git.

Característica: Descarga del R-18 propuesto de un curso
  Como coordinación de la carrera o del curso, quiero descargar en un solo Excel el R-18 propuesto de un curso del
  periodo, para llevar a la reunión de mejora las cifras de todas sus secciones sin armarlas a mano.

  # El escenario «La coordinación de la carrera descarga el R-18 de un curso con dos secciones publicadas» se retira el
  # 2026-12-10 con la spec 022 (US-129), porque la ruta 22 ya no entrega un libro de seis hojas con el nombre terminado en
  # _PROPUESTA ni con secciones sin R-17 completo. Lo reemplazan «La coordinación del curso descarga el R-18 de un curso
  # completo con el análisis vigente» y «La coordinación de la carrera descarga el mismo R-18 con su fila de carrera» de
  # r18_descarga_oficial.feature, y «La hoja va tercera, después de las dos hojas oficiales, y el libro no trae las hojas del
  # R-18 propuesto» de r18_resumen_por_categorias.feature.

  @spec016 @corte1 @US-129
  Escenario: Un PROFESOR pide el R-18 y recibe 403 sin que la API lea ninguna sección
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "2026-9" y asignatura "450002"
    Entonces la respuesta es 403 con el código SOLO_COORDINACION y el detail «Esta página es de la Coordinación.»
    Y la API no llama a permisos.secciones_visibles

  # El escenario «Un curso fuera del alcance o sin cargas publicadas responde 409 con el mismo detail» se retira el 2026-12-10
  # con la spec 022 (US-129), porque el texto «Ninguna sección del curso tiene una carga publicada para el R-18.» y su código
  # SIN_R18_LISTO salen con el R-18 propuesto. Lo reemplaza «Un curso ajeno y uno sin secciones reciben el mismo texto sin
  # cifras» de r18_descarga_oficial.feature, con el texto «Ninguna sección del curso está a su cargo en el periodo.».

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

  # El escenario «La marca de propuesta se ve en cada hoja y en las propiedades del libro» se retira el 2026-12-10 con la spec
  # 022 (US-129), porque el libro oficial no lleva la marca de propuesta. Lo reemplazan «Un curso con reglas aprobadas da el
  # R-18 sin franja, con nombre y título definitivos» y «Una sección con reglas sin aprobar marca todo el R-18 como provisional»
  # de r18_marcas_y_constancia.feature.

  # El escenario «El sistema no agrega al libro códigos de estudiante, correos ni nombres de personas» se retira el 2026-12-10
  # con la spec 022 (US-129), porque D13 de «I_y_II» lleva ahora el nombre del coordinador o de los profesores. Lo reemplazan
  # «Ninguna parte del libro trae un código de estudiante ni un correo» y «Las propiedades del libro entregado no llevan
  # personas ni rastros del archivo» de r18_marcas_y_constancia.feature.

  # El escenario «La descarga es de solo lectura y deja una línea de registro sin correos» se retira el 2026-12-10 con la spec
  # 022 (US-129), porque la línea de registro suma el campo analisis. La reemplaza «La descarga es de solo lectura y deja una
  # línea de registro sin textos ni personas» de r18_descarga_oficial.feature.

  # El escenario «Un curso con cargas de dos carreras en el periodo no mezcla sus cifras» se retira el 2026-12-10 con la spec
  # 022 (US-129), porque su texto decía «R-18 propuesto» y el 409 ya no lleva código. Lo cubre la fila de la carrera IND de «La
  # ruta 22 no entrega ningún libro mientras el curso no esté listo» de r18_descarga_oficial.feature, con el texto «El curso
  # tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.».
