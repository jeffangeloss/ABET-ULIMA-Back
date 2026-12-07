# language: es
#
# Escenarios de aceptación de US-118 de la spec 013-prueba-ambiental-2026-2 (épica EP-13, propuesta). La guía del
# profesor (propuesta, docs/capacitacion/guia_ambiental.md del Front) se prueba en Vitest, como la guía de Química,
# así que los escenarios llevan @delegado_a_vitest.
#
# Este archivo usa solo datos inventados.

Característica: Guía del profesor de Ambiental
  Como profesor de un curso de Ambiental, quiero una guía corta para armar mi columna, subir el export y descargar mi R-17,
  para que la carga salga bien a la primera.

  @spec013 @corte1 @US-118 @delegado_a_vitest
  Escenario: El ejemplo de columna de la guía lo acepta el lector
    Dado el ejemplo de columna de la guía
    Cuando se compara con el patrón de columna de PI del lector del Back
    Entonces el lector lo acepta
    Y la guía avisa que el nombre no lleva guiones

  @spec013 @corte1 @US-118 @delegado_a_vitest
  Escenario: La guía trae la declaración y el aviso de provisional
    Dado los pasos de la guía
    Cuando se leen en orden
    Entonces declarar el análisis va antes de descargar el R-17
    Y la guía avisa que el R-17 sale provisional

  @spec013 @corte1 @US-118 @delegado_a_vitest
  Escenario: La guía no trae datos reales
    Dado el texto de la guía
    Cuando lo revisa el preflight
    Entonces no trae correos fuera de example.invalid, nombres reales ni números de ocho cifras fuera del rango 99
