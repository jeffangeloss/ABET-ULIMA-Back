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

  # Cambio del 2026-12-19 (FR-350). El segundo enlace suma «también», como el estado de fin desde la revisión del 2026-12-17 (FR-284).
  # El título no cambia.
  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Con dos SO el paso 4 trae un enlace por SO
    Dado profesor.901 con la 999001/901 declarada sin descargar y los indicadores 1.1 y 2.1
    Cuando profesor.901 ingresa
    Entonces la tarjeta trae «Descargar el R-17 del SO 1» y «Descargar también el R-17 del SO 2»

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

  # Cambio del 2026-12-19 (AD-486). El último paso es nuevo. El título no cambia.
  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Con todo declarado y descargado el fin dice que no falta nada
    Dado profesor.901 con la 999001/901 y la 999002/901 declaradas y descargadas
    Cuando profesor.901 ingresa
    Entonces P13 dice «Ya declaró y descargó sus 2 R-17. No le falta nada.»
    Y P13 no trae ningún control de descarga

  # Cambio del 2026-12-19 (FR-350). Escenarios nuevos.
  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Con tres SO el tercer enlace suma «además»
    Dado profesor.901 con la 999001/901 declarada sin descargar y los indicadores 1.1, 2.1 y 3.1
    Cuando profesor.901 ingresa
    Entonces la tarjeta trae «Descargar el R-17 del SO 1», «Descargar también el R-17 del SO 2» y «Descargar además el R-17 del SO 3»
    Y ningún par de botones visibles de P13 empieza con las mismas cuatro palabras

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Un paso 4 de «Después le toca» lleva a la descarga de su pantalla
    Dado profesor.901 con la 999001/901, la 999001/902 y la 999001/903 declaradas sin descargar
    Cuando profesor.901 ingresa
    Entonces el botón principal es «Descargar el R-17 de la sección 901»
    Y «Después le toca» trae «Ir a descargar el R-17 de la sección 902» y «Ir a descargar también el R-17 de la sección 903»
    Y el botón «Ir a descargar el R-17 de la sección 902» abre P4 de su carga con la descarga a la vista

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Una carga con más PI que la plantilla y declarada no es un pendiente
    Dado profesor.999002 con la 999002/901 declarada, siete PI, r17.declarada verdadero y sin cambios sin declarar
    Cuando profesor.999002 ingresa
    Entonces P13 no trae la marca «Ahora» ni un botón de descarga de esa sección
    Y el botón «Mi siguiente paso» no muestra número

  # Cambio del 2026-12-19 (FR-352, de la auditoría de la enmienda). Escenarios nuevos del fin con documentos de dos clases.
  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Una sección que supera la plantilla no entra en la cuenta del fin y conserva el mensaje de P4
    Dado profesor.901 con la 999001/901 declarada y descargada y la 999002/901 declarada con siete PI y sin cambios sin declarar
    Cuando profesor.901 ingresa
    Entonces P13 dice «Ya declaró y descargó su R-17. No le falta nada.»
    Y P13 repite el mensaje de P4 para una carga con más PI que la plantilla en la 999002/901

  @spec025 @corte2 @US-338 @delegado_a_vitest
  Escenario: Con su R-17 y el R-18 de su curso descargados el fin habla del R-17 y suma el botón al R-18
    Dado coordinacion.curso dicta la 999002/901 y coordina 999002, con el R-17 y el R-18 declarados y descargados
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «Ya declaró y descargó su R-17. No le falta nada.»
    Y debajo del fin P13 trae un solo botón secundario «Ver el R-18 del curso 999002»

  # Cambio del 2026-12-20 (FR-351 y R25-060, hallazgo 3 de la revisión de T745). P2 no ofrece la descarga de una carga con más PI
  # que la plantilla, declarada y sin cambios, y repite el mensaje de P4.
  @spec025 @corte2 @US-338 @delegado_a_vitest
  Esquema del escenario: En P2 una carga con más PI que la plantilla y declarada no ofrece la descarga
    Dado <cuenta> con la <seccion> declarada, siete PI, r17.declarada verdadero y sin cambios sin declarar
    Cuando <cuenta> abre Mis secciones
    Entonces el paso 4 de la <seccion> dice «No disponible» sin marca de color
    Y la tarjeta de la <seccion> dice «<mensaje>»
    Y ningún texto de la tarjeta dice «Puede descargarlo»

    Ejemplos:
      | caso                   | cuenta             | seccion    | mensaje                                                                                    |
      | profesor               | profesor.999002    | 999002/901 | El R-17 de esta sección no cabe en la plantilla. Escriba a la coordinación de su carrera. |
      | coordinación que dicta | coordinacion.curso | 999001/902 | El R-17 de esta sección no cabe en la plantilla.                                           |
