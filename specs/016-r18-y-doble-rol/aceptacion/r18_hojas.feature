# language: es
#
# Escenarios de aceptación de US-130, US-131 y US-142 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta). Las hojas
# del R-18 propuesto copian las cifras del curso y de cada sección que calcula abet_carga/resultados.py, las acciones
# de la declaración vigente de cada carga y la constancia de lo que entra y lo que se omite.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cargas y «direccion.amb@example.invalid» son los de r18_descarga.feature. «La coordinación descarga el
#   R-18» es GET /api/resumen-curso/r18.xlsx de esa cuenta con periodo 2026-2, y las hojas se leen con openpyxl.
# - «filas_por_nivel» arma un export inventado con los conteos por nivel de cada PI (tests/cargas_de_prueba.py).
# - Las cifras de la hoja «Indicadores del curso» salen de cifras_del_curso(), la función interna que comparten la ruta 20
#   y el R-18 (AD-177), así que la ruta 20 es la referencia del cotejo. Una celda numérica guarda el número, y la coma
#   decimal es solo el formato de la celda.
# - Enmienda del 2026-12-09 (spec 017, T012). El libro trae seis hojas y «Acciones de mejora» trece columnas, con
#   «Categorías de la causa» y «Categorías de la acción» al final, después de «Estado de la declaración». Los escenarios de
#   esas dos columnas viven en specs/017-clasificacion-y-sintesis/aceptacion/r18_acciones_con_categorias.feature.
# - Un conjunto de reglas provisional es uno que no está APROBADO con NIVEL_ESPERADO, META_LOGRO y TRATO_SIN_EVIDENCIA
#   DEFINIDOS, la columna provisional de abet.v_r17_por_pi. No tiene relación con los PI provisionales de D-66.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.
#
# Retirada del 2026-12-10, spec 022 (US-270 a US-272, US-274 a US-278). El libro oficial trae las hojas «I_y_II», «III_y_IV»,
# «Resumen por categorías» y «Constancia», y ya no trae «Curso», «Indicadores del curso», «Por sección» ni «Acciones de mejora».
# Los catorce escenarios de este archivo se retiran, y cada uno deja su comentario con el escenario que lo reemplaza en
# specs/022-r18-oficial/aceptacion/. El texto anterior de cada escenario está en el historial de git.

Característica: Hojas del R-18 propuesto
  Como coordinación, quiero las cifras del curso y de cada sección, las acciones declaradas y la constancia en el R-18,
  para preparar la reunión de mejora y respaldar cada número ante ABET.

  # El escenario «La hoja de indicadores del curso trae las mismas cifras que la ruta 20» se retira el 2026-12-10 con la spec
  # 022 (US-130), porque la hoja «Indicadores del curso» sale del libro. Lo reemplaza «Cada sección ocupa una fila del bloque de
  # su PI y el total suma los alumnos del curso» de r18_hojas_oficiales.feature, y «El porcentaje de cada sección es el mismo
  # que su R-17 escribe en E24» conserva la igualdad con el R-17.

  # El escenario «Un curso con seis PI trae sus seis PI en las hojas de indicadores, por sección y de acciones» se retira el
  # 2026-12-10 con la spec 022 (US-130), porque las tres hojas salen del libro. Lo reemplaza «Un curso de seis PI ocupa seis
  # filas en I y en III y seis bloques en II» de r18_hojas_oficiales.feature.

  # El escenario «Los niveles de las secciones suman los del curso en cada PI» se retira el 2026-12-10 con la spec 022 (US-130),
  # porque el libro oficial trae por sección los alumnos que no llegan y los que llegan al nivel esperado, no los cuatro
  # niveles. Lo reemplaza «Cada sección ocupa una fila del bloque de su PI y el total suma los alumnos del curso» de
  # r18_hojas_oficiales.feature.

  # El escenario «Una sección sin carga aparece con el estado Sin carga y las cifras vacías» se retira el 2026-12-10 con la spec
  # 022 (US-130), porque la ruta 22 ya no entrega el libro con una sección sin R-17 completo, sino un 409. Lo reemplaza «La ruta
  # 22 no entrega ningún libro mientras el curso no esté listo» de r18_descarga_oficial.feature.

  # El escenario «Un PI con distinto nivel esperado entre secciones deja vacío el logro del curso y lo conserva por sección» se
  # retira el 2026-12-10 con la spec 022 (US-130), porque un curso con reglas distintas entre sus secciones responde 409 y no
  # entrega libro. Lo reemplaza la fila de la meta distinta de «La ruta 22 no entrega ningún libro mientras el curso no esté
  # listo» de r18_descarga_oficial.feature.

  # El escenario «Un conjunto de reglas provisional marca los indicadores y la hoja del curso» se retira el 2026-12-10 con la
  # spec 022 (US-130), porque la marca provisional pasa a la franja, al nombre y al título del libro. La reemplaza «Una sección
  # con reglas sin aprobar marca todo el R-18 como provisional» de r18_marcas_y_constancia.feature.

  # El escenario «Entra solo la declaración vigente de cada carga» se retira el 2026-12-10 con la spec 022 (US-131), porque la
  # hoja «Acciones de mejora» sale del libro. La reemplaza «Entra solo la declaración vigente de cada sección» de
  # r18_resumen_por_categorias.feature.

  # El escenario «Una sección sin declaración aparece como pendiente y su borrador no entra» se retira el 2026-12-10 con la spec
  # 022 (US-131), porque una sección sin declaración deja el R-17 pendiente y la ruta 22 responde 409. Lo reemplazan «Un
  # borrador sin declarar no entra en la hoja» de r18_resumen_por_categorias.feature y «La ruta 22 no entrega ningún libro
  # mientras el curso no esté listo» de r18_descarga_oficial.feature.

  # El escenario «Un PI sin calificados no lleva acción» se retira el 2026-12-10 con la spec 022 (US-131), porque la hoja
  # «Acciones de mejora» sale del libro. Lo reemplazan «Un PI sin calificados no recibe renglón en los cuadros ni cifra en el
  # plan de acción» de r18_hojas_oficiales.feature y «Un PI que ninguna sección califica no trae textos declarados» de
  # r18_resumen_por_categorias.feature.

  # El escenario «El R-18 no inventa responsable, plazo ni estado, ni nombra a quien declara» se retira el 2026-12-10 con la
  # spec 022 (US-131), porque D13 de «I_y_II» lleva ahora el nombre del coordinador. Lo reemplazan «La hoja nombra a cada
  # sección por su número, sin su profesor, sin quien declaró y sin datos de estudiantes» de r18_resumen_por_categorias.feature
  # y «La Constancia nombra a quien declaró solo como la coordinación del curso» de r18_marcas_y_constancia.feature.

  # El escenario «Una acción que empieza por un signo de fórmula sale como texto» se retira el 2026-12-10 con la spec 022
  # (US-131), porque la hoja «Acciones de mejora» sale del libro. Lo reemplazan «Un texto que empieza por un signo de fórmula
  # sale como texto» de r18_resumen_por_categorias.feature y «Una descripción que empieza por un signo de fórmula sale como
  # texto» de r18_hojas_oficiales.feature.

  # El escenario «La constancia lista la carga, la carrera y el conjunto de reglas de cada sección incluida» se retira el
  # 2026-12-10 con la spec 022 (US-142), porque la Constancia del libro oficial lista además la declaración del R-17 de cada
  # sección y el análisis del curso. La reemplaza «Un curso de tres secciones nombra cada R-17 que cubre y el análisis del
  # curso» de r18_marcas_y_constancia.feature.

  # El escenario «La constancia explica cada omisión con el motivo propio del R-18» se retira el 2026-12-10 con la spec 022
  # (US-142), porque ya no hay secciones omitidas, porque la ruta 22 responde 409 mientras falte un R-17. Lo reemplaza el último
  # paso de «Un curso de tres secciones nombra cada R-17 que cubre y el análisis del curso» de r18_marcas_y_constancia.feature,
  # donde ninguna fila dice «Sin carga publicada.» ni «Declaración pendiente.».

  # El escenario «Dos descargas sin cambios dan las mismas celdas salvo la hora de generación» se retira el 2026-12-10 con la
  # spec 022 (US-142), porque el libro oficial no trae la hoja «Curso» con la hora de generación, y sus propiedades llevan
  # fechas fijas. La igualdad de dos libros descargados ya no tiene un escenario en la spec 022 (queda como pendiente de la
  # spec).
