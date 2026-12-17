# language: es
#
# Escenarios de aceptación de US-331 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). P3 y P4 dicen bajo el título en qué documento y en qué paso está
# la persona, con el Camino de 4 pasos.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-283 y FR-294.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La línea del documento y el paso en P3 y P4
  Como profesor que llegó desde «Mi siguiente paso», quiero que la pantalla diga en qué documento y en qué paso estoy, para
  confirmar que el botón me trajo al lugar correcto.

  @spec025 @corte1 @US-331 @delegado_a_vitest
  Escenario: P3 dice el paso 1 de la sección
    Dado profesor.999002 con la 999002/901 sin ninguna carga
    Cuando profesor.999002 abre P3 de la 999002/901
    Entonces bajo el título se lee «R-17 de la sección 901 · Paso 1 de 4, subir el export»

  @spec025 @corte1 @US-331 @delegado_a_vitest
  Escenario: P3 en modo reemplazo también dice el paso 1
    Dado profesor.999002 con la carga 601 PUBLICADA de la 999002/901
    Cuando profesor.999002 abre P3 de la 999002/901 para reemplazar la carga 601
    Entonces bajo el título se lee «R-17 de la sección 901 · Paso 1 de 4, subir el export»

  @spec025 @corte1 @US-331 @delegado_a_vitest
  Esquema del escenario: P4 de la carga vigente dice su paso
    Dado profesor.999002 con la carga 601 PUBLICADA de la 999002/901 en el estado <estado>
    Cuando profesor.999002 abre P4 de la carga 601
    Entonces bajo el título se lee «R-17 de la sección 901 · Paso <paso> de 4, <nombre>»

    Ejemplos:
      | estado | paso | nombre |
      | con el PI 1.1 sin causa | 2 | escribir el análisis |
      | completa sin declarar | 3 | declarar el R-17 |
      | declarada sin cambios | 4 | descargar el R-17 |

  @spec025 @corte1 @US-331 @delegado_a_vitest
  Esquema del escenario: P4 de una carga que no es la vigente no muestra la línea
    Dado profesor.999002 con la carga 601 en el estado <estado>
    Cuando profesor.999002 abre P4 de la carga 601
    Entonces P4 no trae la línea del documento ni el camino

    Ejemplos:
      | estado |
      | REEMPLAZADA |
      | RECHAZADA |
      | EN_CURSO |

  @spec025 @corte1 @US-331 @playwright
  Escenario: El botón de declarar de la llegada abre P4 con «Guardar declaración» a la vista
    Dado profesor.999002 con la carga 601 completa sin declarar, en una ventana de 375x812
    Cuando profesor.999002 ingresa y pulsa «Ir a declarar el R-17 de la sección 901»
    Entonces la dirección termina en «#/cargas/601?paso=3»
    Y «Guardar declaración» se ve sin desplazar y tiene el foco
