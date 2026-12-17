# language: es
#
# Escenarios de aceptación de US-325 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Sin pendientes y con algo que falta, P13 dice «Por ahora no le
# toca nada.», qué falta y a quién le toca, sin marca «Ahora» ni botón principal.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-285.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El estado de espera
  Como coordinación que ya hizo lo suyo, quiero que la llegada me diga qué falta y a quién le toca, para no buscar una orden que
  no puedo cumplir.

  @spec025 @corte1 @US-325 @delegado_a_vitest
  Escenario: La coordinación que ya declaró espera el export de otra sección
    Dado coordinacion.curso dicta la 999001/902 declarada y coordina 999001
    Y la 999001/901 sin export y la 999001/903 con el R-17 listo
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «Por ahora no le toca nada.»
    Y P13 dice «El R-18 de 999001 espera el R-17 de la sección 901, que sube su profesor. 2 de 3 secciones con R-17 listo.»
    Y P13 no trae la marca «Ahora» ni un botón principal
    Y el botón secundario «Ir a 999001 para ver qué falta» abre P12 del curso 999001

  # Cambio del 2026-12-17 (J-206, decisión de Jefferson). Escenario nuevo. Con una sola sección, el conteo de la espera dice «sección»
  # en singular, como conteoR17() de P7 y P12, y ya no «0 de 1 secciones» como pedía R25-028 hasta ese cambio.
  @spec025 @corte1 @US-325 @delegado_a_vitest
  Escenario: La espera de un curso de una sola sección dice «sección» en singular
    Dado coordinacion.curso dicta la 999001/902 declarada y coordina 999002
    Y la 999002/901 sin export
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «El R-18 de 999002 espera el R-17 de la sección 901, que sube su profesor. 0 de 1 sección con R-17 listo.»
    Y ningún texto de P13 dice «0 de 1 secciones»

  @spec025 @corte1 @US-325 @delegado_a_vitest
  Esquema del escenario: La espera nombra cada causa con su verbo
    Dado coordinacion.curso dicta la 999001/902 declarada y coordina 999001
    Y la etapa de la 999001/901 en la ruta 17 es <etapa>
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «El R-18 de 999001 espera el R-17 de la sección 901, <frase>.»

    Ejemplos:
      | etapa | frase |
      | SIN_CARGA | que sube su profesor |
      | CON_RECHAZO | que corrige su profesor |
      | PUBLICADA | que termina su profesor |
      | SIN_PROFESOR | que todavía no tiene profesor asignado |

  @spec025 @corte1 @US-325 @delegado_a_vitest
  Escenario: Un profesor con su única sección sin plan lee qué falta
    Dado profesor.999002 con la 999002/901 sin plan de medición
    Cuando profesor.999002 ingresa
    Entonces P13 dice «Por ahora no le toca nada.»
    Y P13 dice «La sección 901 espera el plan de medición, que registra la Coordinación de la carrera.»

  @spec025 @corte1 @US-325 @playwright
  Escenario: En el celular el texto de qué falta va antes del botón
    Dado coordinacion.curso dicta la 999001/902 declarada y la 999001/901 sin export, en una ventana de 375x812
    Cuando coordinacion.curso ingresa
    Entonces el texto de qué falta queda arriba del botón «Ir a 999001 para ver qué falta»

  @spec025 @corte1 @US-325 @delegado_a_vitest
  Escenario: La espera no nombra a ninguna persona
    Dado coordinacion.curso dicta la 999001/902 declarada y la 999001/901 sin export
    Cuando coordinacion.curso ingresa
    Entonces ningún texto de P13 trae un correo ni el nombre de una cuenta
