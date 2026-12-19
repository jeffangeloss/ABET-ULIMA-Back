# language: es
#
# Escenarios de aceptación de US-330 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). P2 «Mis secciones» lleva el Camino de 4 pasos del R-17 en
# cada sección con plan donde la cuenta sube.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-293.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El camino de 4 pasos en «Mis secciones»
  Como profesor, quiero ver en cada sección los cuatro pasos del R-17 con su marca, para saber dónde va cada una.

  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: Una sección con el análisis por escribir marca el paso 2 «Ahora»
    Dado profesor.999002 con la carga 601 PUBLICADA de la 999002/901 y el PI 1.1 sin causa
    Cuando profesor.999002 abre P2
    Entonces el camino de la 999002/901 trae «Subir el export» Hecho, «Escribir el análisis» Ahora, «Declarar el R-17» Pendiente y «Descargar el R-17» Pendiente

  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: Una carga rechazada marca el paso 1 «Corregir»
    Dado profesor.999002 con la última carga de la 999002/901 RECHAZADA
    Cuando profesor.999002 abre P2
    Entonces el camino de la 999002/901 trae «Subir el export» Corregir

  # Cambio del 2026-12-19 (AD-492). Este escenario rige cuando la ruta 4 no trae r17.descargado,
  # como un Back anterior a la 0.23.0. Con esa clave rige falta_descargarlo.feature.
  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: Un R-17 declarado marca tres pasos hechos y ofrece la descarga sin marca de color
    Dado profesor.999002 con la 999002/901 declarada sin cambios
    Cuando profesor.999002 abre P2
    Entonces los pasos 1 a 3 del camino de la 999002/901 dicen Hecho
    Y el paso 4 dice «Puede descargarlo» sin marca de color
    Y P2 no trae la marca «Ahora»

  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: La sección que dicta la coordinación trae el camino y las demás del curso no
    Dado coordinacion.curso dicta la 999001/902 sin export y coordina 999001
    Cuando coordinacion.curso abre P2
    Entonces la 999001/902 trae el Camino de 4 pasos
    Y la 999001/901 y la 999001/903 no traen camino

  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: Una sección sin plan no trae camino
    Dado profesor.999002 con la 999002/901 sin plan de medición
    Cuando profesor.999002 abre P2
    Entonces la 999002/901 no trae camino

  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: P2 tiene como mucho una marca «Ahora»
    Dado profesor.901 con la 999001/901 y la 999002/901 sin export
    Cuando profesor.901 abre P2
    Entonces P2 trae una sola marca «Ahora», en la 999001/901
    Y el paso 1 de la 999002/901 dice Pendiente

  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: El lector oye el número del paso y su marca
    Dado profesor.999002 con la carga 601 PUBLICADA de la 999002/901 y el PI 1.1 sin causa
    Cuando profesor.999002 abre P2
    Entonces el paso actual se lee «Paso 2 de 4, ahora. Escribir el análisis»

  @spec025 @corte1 @US-330 @delegado_a_vitest
  Escenario: El esqueleto de P2 reserva el alto de los cuatro pasos
    Dado la ruta 4 todavía sin responder
    Cuando profesor.901 abre P2
    Entonces el esqueleto de cada tarjeta reserva cuatro filas de paso
