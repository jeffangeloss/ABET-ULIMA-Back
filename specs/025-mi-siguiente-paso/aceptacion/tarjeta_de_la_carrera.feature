# language: es
#
# Escenarios de aceptación de US-340 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. La coordinación de la carrera llega a P13 con el R-18
# listo para descargar de un curso de su carrera que no coordina.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-306.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La tarjeta de la coordinación de la carrera
  Como coordinación de la carrera, quiero llegar al R-18 listo para descargar de un curso que no coordino, para ver y descargar sin
  órdenes que no me tocan.

  @spec025 @corte2 @US-340 @delegado_a_vitest
  Escenario: Un R-18 declarado y no descargado es la tarjeta de la carrera
    Dado el R-18 de 999001 declarado y no descargado por direccion.amb
    Cuando direccion.amb ingresa
    Entonces la tarjeta trae el sombrero «Coordinación de la carrera» y la insignia «Ver y descargar»
    Y el único botón principal de P13 es «Descargar el R-18 del curso 999001»

  @spec025 @corte2 @US-340 @delegado_a_vitest
  Escenario: La carrera nunca lee una orden de escribir o declarar un R-18
    Dado el R-18 de 999001 con los tres R-17 listos y sin escribir
    Cuando direccion.amb ingresa
    Entonces ningún botón de P13 dice escribir ni declarar un R-18

  @spec025 @corte2 @US-340 @delegado_a_vitest
  Escenario: Sin R-18 listos la carrera ve la espera
    Dado ningún R-18 de la carrera AMB declarado
    Cuando direccion.amb ingresa
    Entonces P13 dice «Por ahora no le toca nada.»

  @spec025 @corte2 @US-340 @delegado_a_vitest
  Escenario: Un curso de otra carrera no aparece en la llegada de la carrera
    Dado el R-18 de 999003 de otra carrera declarado
    Cuando direccion.amb ingresa
    Entonces P13 no nombra el curso 999003

  # Cambio del 2026-12-19 (FR-352, de la auditoría de la enmienda). Escenario nuevo. Sin nada que descargar ni cursos en «La carrera», la
  # carrera no cae en la frase del estado vacío (FR-292), que habla de secciones asignadas.
  @spec025 @corte2 @US-340 @delegado_a_vitest
  Escenario: Con todos los R-18 descargados y ningún R-17 que falte la carrera no lee la frase del vacío
    Dado los R-18 de la carrera AMB declarados y descargados por direccion.amb y todos sus R-17 listos
    Cuando direccion.amb ingresa
    Entonces P13 dice «Por ahora no le toca nada.»
    Y P13 no dice «No tiene secciones asignadas en el periodo 2026-2.»
