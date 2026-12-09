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

Característica: Categorías en la hoja de acciones de mejora del R-18
  Como coordinación, quiero que cada fila declarada del R-18 traiga las categorías de su causa y de su acción, para
  filtrar y agrupar en Excel.

  @spec017 @corte2 @US-151 @SC-024
  Escenario: La fila de acción trae las categorías con sus nombres
    Dado que la 410 de 450002 declara 5.1 con categorias_causa ["ALUMNOS"] y categorias_accion ["METODOLOGIA", "CONTENIDO"]
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Acciones de mejora» trae en la fila de 5.1 de la 410 «Alumnos» en «Categorías de la causa» y «Contenido; Metodología» en «Categorías de la acción»

  @spec017 @corte2 @US-151 @SC-024
  Escenario: Una declaración anterior a V1_17 dice «Sin clasificar»
    Dado que la 411 de 450002 tiene una declaración hecha antes de V1_17
    Cuando la coordinación descarga el R-18 de 450002
    Entonces las dos columnas de las filas de la 411 dicen «Sin clasificar»

  @spec017 @corte2 @US-151 @SC-024
  Escenario: Una sección pendiente deja vacías las dos columnas
    Dado que la 411 de 450002 tiene carga PUBLICADA y solo un borrador clasificado
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la fila de la 411 dice «Pendiente» y las dos columnas de categorías están vacías
    Y el borrador clasificado no entra al libro

  @spec017 @corte2 @US-151 @SC-024
  Escenario: Las columnas nuevas van al final y las anteriores no se mueven
    Dado que la hoja «Acciones de mejora» de la spec 016 tiene sus once columnas en un orden fijo
    Cuando la coordinación descarga el R-18 de 450002
    Entonces las once primeras columnas conservan su orden y su texto de cabecera
    Y las columnas doce y trece son «Categorías de la causa» y «Categorías de la acción»

  @spec017 @corte2 @US-151 @SC-024
  Escenario: La hoja sigue sin nombrar a quien declara
    Dado que la 410 declara con categorías
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la hoja no trae declarada_por, correos, nombres de profesores ni códigos de estudiante
