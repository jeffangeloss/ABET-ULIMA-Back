# language: es
#
# Escenarios de aceptación de US-153 y US-154 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). La hoja
# «Síntesis por PI» cuenta por categoría las causas y las acciones declaradas, separadas en oportunidades de mejora y
# buenas prácticas, dice cuántas secciones declararon, suma los totales del curso y lista los textos de cada PI con su
# sección y sus categorías, una fila por texto.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cuentas, las cifras y las constantes son las de r18_sintesis_bloque.feature. En 5.1 la 410 declara
#   OPORTUNIDAD_MEJORA con causa ["ALUMNOS"] y acción ["METODOLOGIA"], y la 412 declara BUENA_PRACTICA con causa
#   ["ALUMNOS", "CONTENIDO"] y acción ["METODOLOGIA"].
# - El cuadro de conteos de cada bloque tiene cuatro filas, «Oportunidad de mejora · Causas», «Oportunidad de mejora ·
#   Acciones», «Buena práctica · Causas» y «Buena práctica · Acciones», y las columnas Contenido, Metodología, Alumnos,
#   Articulación curricular, «Sin clasificar» y «Textos», en el orden del catálogo. «Textos» cuenta cada texto una vez.
# - Un texto con varias categorías cuenta una vez en cada una (J-118), y la hoja lo explica en una nota junto al cuadro.
# - Los textos de cada bloque van una fila por texto con las columnas Sección, Tipo, Campo, Categorías y Texto, ordenadas
#   por tipo, campo y sección.
# - La prueba de privacidad busca los nombres y correos inventados de la semilla (tests/semillas_inventadas.py) y los
#   patrones de un código de 8 dígitos y de un correo, no «un nombre» en general.
#
# Retirada del 2026-12-10, spec 022 (US-275). Los conteos por categoría y los textos de cada PI pasan a la hoja «Resumen por
# categorías» del libro oficial, que cuenta solo lo que declaró cada sección y conserva BR-R18-12 y BR-R18-14. Los catorce
# escenarios de este archivo se retiran, y cada uno deja su comentario con el escenario que lo reemplaza en
# specs/022-r18-oficial/aceptacion/r18_resumen_por_categorias.feature. El texto anterior de cada escenario está en el historial
# de git.

Característica: Conteos, cobertura y textos de la hoja «Síntesis por PI»
  Como coordinación, quiero ver por PI cuántas causas y cuántas acciones caen en cada categoría, cuántas secciones
  declararon y leer los textos con su sección, para sintetizar sin releer toda la declaración.

  # El escenario «El conteo separa oportunidades y buenas prácticas, causas y acciones» se retira el 2026-12-10 con la spec 022
  # (US-153), porque la hoja «Síntesis por PI» sale del libro. La reemplaza el escenario del mismo título de
  # r18_resumen_por_categorias.feature.

  # El escenario «Un texto con varias categorías cuenta una vez en cada una y «Textos» lo cuenta una vez» se retira el
  # 2026-12-10 con la spec 022 (US-153), porque la hoja «Síntesis por PI» sale del libro. La reemplaza «Un texto con varias
  # categorías cuenta una vez en cada una y una vez en «Textos»».

  # El escenario «Una declaración sin clasificar cuenta en «Sin clasificar» de su tipo y campo» se retira el 2026-12-10 con la
  # spec 022 (US-153), porque la hoja «Síntesis por PI» sale del libro. La reemplaza «Una declaración anterior a V1_17 cuenta en
  # «Sin clasificar» de su tipo y de sus dos campos».

  # El escenario «Las columnas de categorías siguen el orden del catálogo» se retira el 2026-12-10 con la spec 022 (US-153),
  # porque la hoja «Síntesis por PI» sale del libro. La reemplaza el escenario del mismo título de
  # r18_resumen_por_categorias.feature.

  # El escenario «Cada bloque dice cuántas secciones tienen carga y cuántas declararon» se retira el 2026-12-10 con la spec 022
  # (US-154), porque la ruta 22 solo entrega el libro con todos los R-17 completos, así que ya no hay secciones pendientes que
  # contar. Lo cubre «La ruta 22 no entrega ningún libro mientras el curso no esté listo» de r18_descarga_oficial.feature.

  # El escenario «Un PI sin calificados en una sección no cuenta como pendiente» se retira el 2026-12-10 con la spec 022
  # (US-154), porque la hoja ya no cuenta secciones pendientes. Lo reemplaza «Un PI que ninguna sección califica no trae textos
  # declarados» de r18_resumen_por_categorias.feature.

  # El escenario «Las secciones con carga se reparten en declaradas, pendientes y sin calificados» se retira el 2026-12-10 con
  # la spec 022 (US-154), porque la ruta 22 solo entrega el libro con todos los R-17 completos, así que ya no hay secciones
  # pendientes que repartir. Lo cubre «La ruta 22 no entrega ningún libro mientras el curso no esté listo» de
  # r18_descarga_oficial.feature.

  # El escenario «Los totales del curso suman los cuadros de los bloques» se retira el 2026-12-10 con la spec 022 (US-154),
  # porque «Resumen por categorías» cuenta por PI y no repite un total del curso, y las cifras del curso están en «I_y_II». La
  # hoja nueva no tiene un escenario de totales.

  # El escenario «Los textos aparecen una fila por texto con su sección y sus categorías» se retira el 2026-12-10 con la spec
  # 022 (US-154), porque la hoja «Síntesis por PI» sale del libro. La reemplaza «Cada texto ocupa una fila con su sección, su
  # tipo, su campo y sus categorías» de r18_resumen_por_categorias.feature.

  # El escenario «Un texto con dos categorías aparece una sola vez» se retira el 2026-12-10 con la spec 022 (US-154), porque la
  # hoja «Síntesis por PI» sale del libro. La reemplazan «Cada texto ocupa una fila con su sección, su tipo, su campo y sus
  # categorías» y «Un texto con varias categorías cuenta una vez en cada una y una vez en «Textos»» de
  # r18_resumen_por_categorias.feature.

  # El escenario «Un texto sin clasificar dice «Sin clasificar» y un texto con signo de fórmula sale como texto» se retira el
  # 2026-12-10 con la spec 022 (US-154), porque la hoja «Síntesis por PI» sale del libro. La reemplazan «Una declaración
  # anterior a V1_17 cuenta en «Sin clasificar» de su tipo y de sus dos campos» y «Un texto que empieza por un signo de fórmula
  # sale como texto» de r18_resumen_por_categorias.feature.

  # El escenario «Los textos van ordenados por tipo, campo y sección» se retira el 2026-12-10 con la spec 022 (US-154), porque
  # la hoja «Síntesis por PI» sale del libro. La reemplaza el escenario del mismo título de r18_resumen_por_categorias.feature.

  # El escenario «La hoja no lleva nombres, correos ni códigos de estudiante» se retira el 2026-12-10 con la spec 022 (US-154),
  # porque la hoja «Síntesis por PI» sale del libro. La reemplaza «La hoja nombra a cada sección por su número, sin su profesor,
  # sin quien declaró y sin datos de estudiantes» de r18_resumen_por_categorias.feature.

  # El escenario «La descarga sigue dejando una línea de registro sin textos ni categorías» se retira el 2026-12-10 con la spec
  # 022 (US-154), porque la línea de registro suma el campo analisis. La reemplaza «La descarga es de solo lectura y deja una
  # línea de registro sin textos ni personas» de r18_descarga_oficial.feature.
