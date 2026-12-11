# language: es
#
# Escenarios de aceptación de US-156 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). Un humo de punta a
# punta con Playwright marca categorías, declara y descarga el R-18 con su síntesis, contra la API local del Back y una
# base desechable, con la exigencia apagada y con la exigencia encendida.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - Todos los escenarios llevan @playwright. Extienden e2e/humo.spec.ts del Front y leen el R-18 con el ingreso de
#   e2e/humo_r18.spec.ts y con celdasDelLibro. Corren dos veces, con EXIGIR_CLASIFICACION igual a 0 y a 1, porque es la
#   única prueba que une las casillas, la ruta 16 y la hoja nueva y que ve el desfase de despliegue de AD-195.
# - Una declaración es de solo INSERT, así que el humo corre solo contra scripts/api_local.sh con la base desechable, nunca
#   contra Preview ni Production. Las cuentas son «docente410@example.invalid» y «coordinacion@example.invalid», las dos que
#   crea scripts/api_local.sh (cambio del 2026-12-09, T056, porque «direccion.amb@example.invalid» existe solo en la base
#   de las pruebas del Back).
# - El humo clasifica los tres PI, porque con uno sin clasificar el botón de declarar queda deshabilitado.
#
# Cambio del 2026-12-10 (spec 022, US-275). La hoja «Síntesis por PI» sale del libro, y los conteos pasan a «Resumen por
# categorías». Los escenarios 1 y 2 leen la hoja nueva y conservan su título. La coordinación inventada descarga el R-18 con el
# R-17 completo y el análisis vigente que exige la ruta 22 (US-267).

Característica: Humo de la clasificación y de la síntesis
  Como Jefferson, quiero un humo de punta a punta que marque categorías, declare y descargue el R-18 con su síntesis, para
  comprobar el flujo con la pantalla real.

  # Cambio del 2026-12-10 (spec 022, US-275). El conteo se lee en «Resumen por categorías». El título del escenario no cambia.
  # Su paso decía, hasta el 2026-12-09, ««Síntesis por PI» cuenta Alumnos 1 en «Oportunidad de mejora · Causas» de 5.1».
  @spec017 @corte2 @US-156 @SC-032 @playwright
  Escenario: Del borrador clasificado al R-18 con síntesis, con la exigencia apagada
    Dado que la API local corre con EXIGIR_CLASIFICACION igual a 0 y el profesor inventado abre P4 de la 410 con su carga PUBLICADA
    Cuando marca «Alumnos» en la causa de 5.1 y «Metodología» y «Contenido» en su acción, clasifica 5.2 y 5.3, escribe los textos y declara
    Entonces la pantalla muestra la declaración con sus insignias
    Y la coordinación inventada descarga el R-18 y el cuadro «Conteo por categoría del PI 5.1» de «Resumen por categorías» cuenta Alumnos 1 en «Oportunidad de mejora · Causas»

  # Cambio del 2026-12-10 (spec 022, US-275). Los conteos se leen en «Resumen por categorías». El título del escenario no
  # cambia. Su paso decía, hasta el 2026-12-09, «lee los mismos conteos en «Síntesis por PI»».
  @spec017 @corte2 @US-156 @SC-032 @playwright
  Escenario: Del borrador clasificado al R-18 con síntesis, con la exigencia encendida
    Dado que la API local corre con EXIGIR_CLASIFICACION igual a 1 y el profesor inventado abre P4 de la 410
    Cuando clasifica los tres PI, escribe los textos y declara
    Entonces la declaración se crea con 201 y la coordinación inventada lee los mismos conteos en «Resumen por categorías»

  @spec017 @corte2 @US-156 @SC-032 @playwright
  Escenario: Con la exigencia encendida un PI sin clasificar no se declara desde la pantalla
    Dado que la API local corre con EXIGIR_CLASIFICACION igual a 1 y el profesor deja la acción de 5.3 sin categoría
    Cuando mira el botón de declarar
    Entonces el botón está deshabilitado y la API no recibe ninguna declaración

  @spec017 @corte2 @US-156 @SC-032 @playwright
  Escenario: El humo no corre contra Preview ni Production
    Dado que la variable del humo apunta a una dirección que no es localhost
    Cuando se inicia el humo de la clasificación
    Entonces termina antes de abrir el navegador y no escribe ninguna declaración
