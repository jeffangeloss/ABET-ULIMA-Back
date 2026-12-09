# language: es
#
# Escenarios de aceptación de US-155 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta), y de la privacidad
# de toda la spec. La consulta de control Q23 vigila la forma canónica y la clasificación de las dos tablas en la suite y
# en Neon, y un barrido confirma que la carpeta de la 017 no trae datos reales.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - Q23 es la consulta de db/pruebas/pruebas.sql y de db/plataforma/neon/controles_neon.sql. Devuelve solo identificadores
#   (carga y PI) y nunca la causa ni la acción. Tiene su caso en la transacción que se deshace de pruebas.sql y entra en la
#   lista de controles en cero, como Q16 y Q17.
# - El caso de Q23 quita el CHECK con DROP CONSTRAINT dentro de la transacción, escribe la fila ajena y se deshace.
# - El barrido es una prueba del Back que recorre specs/017-clasificacion-y-sintesis y tests/ de la 017 con patrones.

Característica: Controles de la base y privacidad de la clasificación
  Como administrador, quiero una consulta de control que avise de cualquier categoría ajena o de una clasificación a
  medias, y quiero que la 017 no abra una vía para datos reales, para detectar un cambio hecho sin pasar por la API y
  cumplir BR-MEJORA-10 y BR-R18-05.

  @spec017 @corte2 @US-155 @SC-031
  Escenario: Q23 da cero filas con la base sembrada
    Dado que la base sembrada de pruebas tiene declaraciones clasificadas, declaraciones anteriores y borradores con una sola lista llena
    Cuando db/pruebas/correr_pruebas.sh ejecuta Q23
    Entonces Q23 devuelve cero filas

  @spec017 @corte2 @US-155 @SC-031
  Escenario: Q23 detecta una categoría fuera del catálogo sin mostrar el texto
    Dado que un superusuario quita ck_mejora_borrador_pi_categorias dentro de la transacción y escribe categorias_causa {OTRA} en una fila de prueba
    Cuando se ejecuta Q23
    Entonces devuelve la carga y el PI de esa fila
    Y no devuelve la causa ni la acción

  @spec017 @corte2 @US-155 @SC-031
  Escenario: Q23 detecta una declaración con una sola lista llena
    Dado que un superusuario quita ck_mejora_declaracion_pi_clasificacion dentro de la transacción y escribe una fila con categorias_causa {ALUMNOS} y categorias_accion vacía
    Cuando se ejecuta Q23
    Entonces devuelve la declaración y el PI de esa fila sin el texto

  @spec017 @corte2 @US-155 @SC-031
  Escenario: Q23 detecta listas repetidas o fuera de orden en las dos tablas
    Dado que un superusuario quita los CHECK de categorías dentro de la transacción y escribe {ALUMNOS,ALUMNOS} en el borrador y {METODOLOGIA,CONTENIDO} en la declaración
    Cuando se ejecuta Q23
    Entonces devuelve una fila por cada una de las dos escrituras

  @spec017 @corte2 @US-155 @SC-031
  Escenario: Neon corre los mismos controles solo si V1_17 está aplicada
    Dado que db/plataforma/neon/controles_neon.sql trae Q23 con su guardia de V1_17
    Cuando se ejecuta en una base con V1_17 y en una base de V1_16
    Entonces en la primera Q23 entra en la condición de controles en cero y en la segunda se omite sin error

  @spec017 @corte2 @SC-033
  Escenario: Los archivos de la 017 usan solo datos inventados
    Dado que la carpeta specs/017-clasificacion-y-sintesis y los archivos de prueba de la 017 existen
    Cuando la prueba busca códigos de 8 dígitos fuera del rango 99000001 a 99000099, correos fuera de example.invalid y ejemplo.test, y los textos de la hoja de las notas de origen que el preflight vigila con HUELLAS_CORREOS_PROHIBIDOS
    Entonces no encuentra ninguno
    Y bash scripts/preflight.sh pasa
