# language: es
#
# Escenarios de aceptación de US-326 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Sin pendientes ni espera, P13 dice que la persona declaró sus
# R-17 y ofrece descargarlos, sin decir que no le falta nada (AD-418).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-286.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.
#
# Cambio del 2026-12-19 (AD-492). Los escenarios de la entrega 1 de este archivo rigen cuando la ruta 4 no trae r17.descargado ni la ruta 29
# trae descargado, como un Back anterior a la 0.23.0. Con esas claves rigen falta_descargarlo.feature y llegada_coordinacion_del_curso.feature.

Característica: El estado de fin de la entrega 1
  Como profesor que ya declaró todo, quiero que la llegada me diga que declaré y dónde descargar mis R-17, para no quedarme con un
  pendiente que no existe.

  @spec025 @corte1 @US-326 @delegado_a_vitest
  Escenario: Con dos secciones declaradas la llegada ofrece descargar cada R-17
    Dado profesor.901 con la 999001/901 y la 999002/901 declaradas sin cambios, cada una con un solo SO
    Cuando profesor.901 ingresa
    Entonces P13 dice «Ya declaró el R-17 de sus 2 secciones. Puede descargarlos aquí o en Mis secciones.»
    Y P13 trae un enlace secundario de descarga del R-17 por sección
    Y P13 no trae la marca «Ahora» ni un botón principal

  @spec025 @corte1 @US-326 @delegado_a_vitest
  Escenario: Con una sola sección declarada el fin habla en singular
    Dado profesor.999002 con la 999002/901 declarada sin cambios
    Cuando profesor.999002 ingresa
    Entonces P13 dice «Ya declaró el R-17 de su sección. Puede descargarlo aquí o en Mis secciones.»

  @spec025 @corte1 @US-326 @delegado_a_vitest
  Escenario: Una carga de dos SO trae un enlace por SO en el fin
    Dado profesor.901 con la 999001/901 declarada sin cambios y los indicadores 1.1 y 2.1
    Cuando profesor.901 ingresa
    Entonces P13 trae «Descargar el R-17 del SO 1» y «Descargar el R-17 del SO 2» de esa sección

  @spec025 @corte1 @US-326 @delegado_a_vitest
  Escenario: Una sección con cambios sin declarar no deja llegar al fin
    Dado profesor.901 con la 999001/901 declarada sin cambios y la 999002/901 con cambios sin declarar
    Cuando profesor.901 ingresa
    Entonces P13 no dice «Ya declaró el R-17»
    Y la tarjeta es la del R-17 de la sección 901 del curso 999002 en el paso 3

  @spec025 @corte1 @US-326 @delegado_a_vitest
  Escenario: Una sección que supera la plantilla no ofrece descarga en el fin
    Dado profesor.999002 con la 999002/901 declarada y r17 con motivo «SUPERA_PLANTILLA»
    Cuando profesor.999002 ingresa
    Entonces P13 no trae un enlace de descarga del R-17 de esa sección
    Y P13 repite el mensaje de P4 para una carga con más PI que la plantilla

  @spec025 @corte1 @US-326 @delegado_a_vitest
  Escenario: El fin no afirma que no falta nada y no suma al conteo
    Dado profesor.901 con la 999001/901 y la 999002/901 declaradas sin cambios
    Cuando profesor.901 ingresa
    Entonces ningún texto de P13 dice «No le falta nada»
    Y el conteo del menú no muestra número
