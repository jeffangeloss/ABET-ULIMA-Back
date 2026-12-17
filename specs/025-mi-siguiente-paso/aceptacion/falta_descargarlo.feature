# language: es
#
# Escenarios de aceptación de US-338 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. El paso 4 de un documento declarado y no descargado
# es un pendiente que va después de los pasos 1 a 3.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-305.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: «Declarado. Falta descargarlo.» y el paso 4
  Como profesor, quiero que el paso 4 quede pendiente hasta que descargue el R-17 vigente, para no olvidar llevarlo a Blackboard.

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Un R-17 declarado y sin descargar es el paso 4 de la llegada
    Dado profesor.999002 con la 999002/901 declarada, un solo SO y r17.descargado falso
    Cuando profesor.999002 ingresa
    Entonces la tarjeta trae la línea «R-17 de la sección 901 · Paso 4 de 4» y dice «Declarado. Falta descargarlo.»
    Y el único botón principal de P13 es «Descargar el R-17 de la sección 901», que descarga en ese clic

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: El paso 4 va después de los pasos 1 a 3
    Dado profesor.901 con la 999001/901 declarada sin descargar y la 999002/901 sin export
    Cuando profesor.901 ingresa
    Entonces la tarjeta es la del R-17 de la sección 901 del curso 999002 en el paso 1

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Con dos SO el paso 4 trae un enlace por SO
    Dado profesor.901 con la 999001/901 declarada sin descargar y los indicadores 1.1 y 2.1
    Cuando profesor.901 ingresa
    Entonces la tarjeta trae «Descargar el R-17 del SO 1» y «Descargar el R-17 del SO 2»

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Tras descargar la sección dice «Hecho» y el conteo baja
    Dado profesor.999002 con la 999002/901 declarada sin descargar
    Cuando profesor.999002 descarga el R-17 desde la llegada con respuesta 200
    Entonces el camino de la 999002/901 en P2 dice Hecho en sus cuatro pasos
    Y el botón «Mi siguiente paso» no muestra número

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Esquema del escenario: Una descarga que falla no deja «Hecho»
    Dado profesor.999002 con la 999002/901 declarada sin descargar
    Cuando profesor.999002 descarga el R-17 desde la llegada con respuesta <codigo>
    Entonces el paso 4 sigue diciendo «Declarado. Falta descargarlo.»

    Ejemplos:
      | codigo |
      | 409 |
      | 422 |

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Con todo declarado y descargado el fin dice que no falta nada
    Dado profesor.901 con la 999001/901 y la 999002/901 declaradas y descargadas
    Cuando profesor.901 ingresa
    Entonces P13 dice «Ya declaró y descargó sus 2 R-17. No le falta nada.»
