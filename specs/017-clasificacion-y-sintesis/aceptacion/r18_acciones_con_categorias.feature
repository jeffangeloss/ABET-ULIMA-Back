# language: es
#
# Escenarios de aceptación de US-151 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). La hoja «Acciones de
# mejora» del R-18 propuesto suma dos columnas con las categorías de la causa y de la acción de cada fila declarada.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cuentas y la descarga son las de specs/016-r18-y-doble-rol/aceptacion/r18_descarga.feature. «La
#   coordinación descarga el R-18» es GET /api/resumen-curso/r18.xlsx de «direccion.amb@example.invalid» con periodo
#   2026-2, y las hojas se leen con openpyxl.
# - Las dos columnas nuevas son «Categorías de la causa» y «Categorías de la acción», y van al final de la hoja, después
#   de «Estado de la declaración». Las categorías se escriben con su nombre, unidas por «; » y en el orden del catálogo.
# - El ayudante declarar() de tests/cargas_de_prueba.py recibe categorías opcionales (T034) y las inserta por SQL.
#
# Retirada del 2026-12-10, spec 022 (US-275). El libro oficial no trae la hoja «Acciones de mejora», y las categorías de cada
# texto pasan a «Resumen por categorías». Los cinco escenarios de este archivo se retiran, y cada uno deja su comentario con el
# escenario que lo reemplaza en specs/022-r18-oficial/aceptacion/r18_resumen_por_categorias.feature. El texto anterior de cada
# escenario está en el historial de git.

Característica: Categorías en la hoja de acciones de mejora del R-18
  Como coordinación, quiero que cada fila declarada del R-18 traiga las categorías de su causa y de su acción, para
  filtrar y agrupar en Excel.

  # El escenario «La fila de acción trae las categorías con sus nombres» se retira el 2026-12-10 con la spec 022 (US-151),
  # porque la hoja «Acciones de mejora» sale del libro. La reemplaza «Cada texto ocupa una fila con su sección, su tipo, su
  # campo y sus categorías».

  # El escenario «Una declaración anterior a V1_17 dice «Sin clasificar»» se retira el 2026-12-10 con la spec 022 (US-151),
  # porque la hoja «Acciones de mejora» sale del libro. La reemplaza «Una declaración anterior a V1_17 cuenta en «Sin
  # clasificar» de su tipo y de sus dos campos».

  # El escenario «Una sección pendiente deja vacías las dos columnas» se retira el 2026-12-10 con la spec 022 (US-151), porque
  # una sección pendiente deja el R-17 sin completar y la ruta 22 responde 409. Lo reemplazan «Un borrador sin declarar no entra
  # en la hoja» de r18_resumen_por_categorias.feature y «La ruta 22 no entrega ningún libro mientras el curso no esté listo» de
  # r18_descarga_oficial.feature.

  # El escenario «Las columnas nuevas van al final y las anteriores no se mueven» se retira el 2026-12-10 con la spec 022
  # (US-151), porque la hoja «Acciones de mejora» y sus trece columnas salen del libro. La reemplaza «Las columnas de categorías
  # siguen el orden del catálogo».

  # El escenario «La hoja sigue sin nombrar a quien declara» se retira el 2026-12-10 con la spec 022 (US-151), porque la hoja
  # «Acciones de mejora» sale del libro. La reemplaza «La hoja nombra a cada sección por su número, sin su profesor, sin quien
  # declaró y sin datos de estudiantes».
