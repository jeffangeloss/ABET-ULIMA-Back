# language: es
#
# Escenarios de aceptación de US-141 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta). El humo de Production
# entra con la cuenta del Director de la carrera en lugar de coordinacion@example.invalid, solo para leer, y su clave
# viaja en una variable de entorno de la corrida sin quedar en ningún archivo.
#
# Este archivo usa solo datos inventados. Ningún escenario escribe el correo ni la clave del Director, que llegan en
# variables de entorno de la corrida y nunca entran a git.
#
# Vocabulario de los pasos.
# - Los tres escenarios llevan @playwright y viven en e2e/humo_r18.spec.ts del Front (propuesta). La corrida es manual,
#   desde la Mac o el Windows, con las variables HUMO_CORREO_DIRECTOR y HUMO_CLAVE_DIRECTOR (propuestas), y la suite
#   automática solo corre el escenario sin variables.
# - «Solo lectura» es ingreso, P7, P8 y la descarga del R-18, sin la ruta 5, la 15 ni la 16 (J-102).
#
# Cambio del 2026-12-10 (spec 022, US-287). El humo de solo lectura deja de descargar el R-18 propuesto. El libro oficial solo
# se entrega con el análisis del curso declarado, y declararlo es escribir, así que el humo con la cuenta del Director llega a
# P12 y lee el estado del R-18 sin descargar ni declarar. Los tres escenarios conservan su título, y el primero cambia su paso.

Característica: Humo de solo lectura con la cuenta del Director
  Como administrador, quiero un humo de Production con la cuenta real del Director que solo lea, para confirmar que la
  coordinación descarga el R-18 sin dejar su clave en ningún archivo.

  # Cambio del 2026-12-10 (spec 022, US-287). El humo ya no descarga el libro. El título del escenario no cambia. Su paso decía,
  # hasta el 2026-12-09, «descarga el archivo R018_450002_2026-2_PROPUESTA.xlsx desde P8».
  @spec016 @corte1 @US-141 @playwright
  Escenario: El humo descarga el R-18 y no deja la clave en el informe ni en las trazas
    Dado que HUMO_CORREO_DIRECTOR y HUMO_CLAVE_DIRECTOR llegan como variables de entorno de la corrida
    Cuando corre el humo del R-18 contra Production con la traza apagada en el paso de ingreso
    Entonces llega a P12 desde P8 de 450002 del 2026-2 y lee el estado del R-18 sin descargar ni declarar
    Y una búsqueda de la clave en playwright-report/ y en test-results/ da 0 coincidencias

  @spec016 @corte1 @US-141 @playwright
  Escenario: Sin las variables el humo no abre el navegador
    Dado que falta HUMO_CLAVE_DIRECTOR
    Cuando corre el humo del R-18
    Entonces termina antes de abrir el navegador con un mensaje que nombra la variable y no el correo

  @spec016 @corte1 @US-141 @playwright
  Escenario: El humo con la cuenta real no sube ni declara
    Dado que HUMO_CORREO_DIRECTOR y HUMO_CLAVE_DIRECTOR llegan como variables de entorno de la corrida
    Cuando corre el humo del R-18 contra Production
    Entonces ninguna petición del humo es POST o PUT, salvo POST /api/sesion
