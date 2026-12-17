# language: es
#
# Escenarios de aceptación de US-342 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. El Director con sus tres papeles ve primero sus pasos
# de profesor y de curso, y después la carrera.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-306.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La llegada del Director con sus tres papeles
  Como Director que dicta, coordina un curso y coordina la carrera, quiero una sola llegada con mis pasos de profesor y de curso
  primero, para que la carrera no me tape lo mío.

  @spec025 @corte2 @US-342 @delegado_a_vitest
  Escenario: La sección propia va primero y la carrera al final
    Dado una cuenta COORDINADOR que dicta la 999001/902 sin declarar, coordina 999001 y tiene la carrera AMB
    Cuando la cuenta ingresa
    Entonces la tarjeta es la del R-17 de la sección 902 con el sombrero «Profesor»
    Y después van su curso y la sección «La carrera», en ese orden

  @spec025 @corte2 @US-342 @delegado_a_vitest
  Escenario: Tener la carrera nunca reemplaza los pasos propios
    Dado una cuenta COORDINADOR que dicta la 999001/902 sin export y tiene la carrera AMB con un R-18 listo para descargar
    Cuando la cuenta ingresa
    Entonces la tarjeta es la del R-17 de la sección 902
    Y el R-18 listo de la carrera no lleva la marca «Ahora»
