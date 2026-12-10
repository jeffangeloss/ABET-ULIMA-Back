# language: es
#
# Escenarios de aceptación de US-220 de la spec 020-textos-sin-ia (épica EP-20, propuesta). La franja de resultados
# provisionales y los hallazgos dicen «las reglas de la carrera» sin el código del conjunto ni la orden de no usar, y el
# código queda en la Constancia como dato de trazabilidad (J-152 y J-153).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas, y los
#   que no llevan esa etiqueta los prueba pytest-bdd en el Back con la base de pruebas.
# - R-2026-BORRADOR es el conjunto en BORRADOR de V1_06. R-PRUEBA-INCOMPLETO es un conjunto APROBADO al que le falta un
#   parámetro, y R-PRUEBA-SIN-META, R-PRUEBA-SIN-META_LOGRO y R-PRUEBA-SIN-NIVEL_ESPERADO son conjuntos APROBADOS sin
#   META_LOGRO o sin NIVEL_ESPERADO. Los cuatro existen solo en la base de pruebas, como en tests/test_r17.py,
#   tests/test_api_mejora.py y tests/test_api_indicadores.py.
# - La 410 de 450002 publicada desde "sintetico_20262_450002_410.xlsx" da 63,6 %, 63,6 % y 72,7 % en 5.1, 5.2 y 5.3,
#   con META_LOGRO 0,80 y NIVEL_ESPERADO 3, cuyo nombre en la escala de B40 de la plantilla es «Satisfactorio».

Característica: La franja y los hallazgos hablan de las reglas de la carrera
  Como profesor que abre el resultado de su carga mientras las reglas de la carrera siguen en borrador, quiero que la
  franja diga solo que los resultados son provisionales y por qué, sin el código interno del conjunto ni una orden
  seca, para entenderla con una sola lectura.

  # Cambio del 2026-12-10 (spec 021, J-161). En P4 la franja es el texto bajo la tabla de niveles, sobre la leyenda del
  # semáforo, y no un recuadro. El título y los pasos del escenario no cambian.
  @spec020 @corte1 @US-220 @delegado_a_vitest
  Esquema del escenario: Con las reglas en borrador, la franja de P4 y la de P6 no traen el código del conjunto
    Dado el docente410@example.invalid con la 410 de 450002 publicada con R-2026-BORRADOR en BORRADOR
    Cuando abre <pantalla>
    Entonces la franja dice «Resultados provisionales. Las reglas de la carrera aún no están aprobadas.»
    Y la franja no dice «R-2026-BORRADOR» ni «No usar como evidencia oficial»

    Ejemplos:
      | pantalla                               |
      | «Resultado de la carga» de esa carga   |
      | «Mis logros por Student Outcome (SO)»  |

  # Cambio del 2026-12-10 (spec 021, J-161). En P4 la franja es el texto bajo la tabla de niveles, sobre la leyenda del
  # semáforo, y no un recuadro. El título y los pasos del escenario no cambian.
  @spec020 @corte1 @US-220 @delegado_a_vitest
  Escenario: Con las reglas aprobadas e incompletas, la franja lo dice sin el código del conjunto
    Dado la respuesta simulada de la ruta 13 de una carga con provisional verdadero, conjunto_reglas "R-PRUEBA-INCOMPLETO" y conjunto_reglas_estado "APROBADO"
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces la franja dice «Resultados provisionales. Las reglas de la carrera están aprobadas, pero no definen todos los parámetros que usan estos resultados.»
    Y la franja no dice «R-PRUEBA-INCOMPLETO» ni «No usar como evidencia oficial»

  @spec020 @corte1 @US-220
  Escenario: Con las reglas en borrador, la franja del R-17 dice lo mismo que la pantalla y la Constancia conserva el código
    Dado la 410 de 450002 publicada desde "sintetico_20262_450002_410.xlsx" con R-2026-BORRADOR en BORRADOR y su declaración completa
    Cuando se genera su R-17
    Entonces B7 de la hoja "Cursos de Carrera" dice «R-17 PROVISIONAL. Las reglas de la carrera aún no están aprobadas.»
    Y B7 no contiene «R-2026-BORRADOR» ni «No usar como evidencia oficial»
    Y la fila «Conjunto de reglas» de la hoja «Constancia» dice «R-2026-BORRADOR (BORRADOR)»
    Y el nombre del archivo termina en "_PROVISIONAL.xlsx"

  @spec020 @corte1 @US-220
  Escenario: Con un conjunto aprobado al que le falta un parámetro, la franja del R-17 lo dice sin el código
    Dado la 411 de 450002 publicada con R-PRUEBA-INCOMPLETO en APROBADO y su declaración completa
    Cuando se genera su R-17
    Entonces B7 de la hoja "Cursos de Carrera" dice «R-17 PROVISIONAL. Las reglas de la carrera están aprobadas, pero no definen todos los parámetros que usa el R-17.»
    Y B7 no contiene «R-PRUEBA-INCOMPLETO»
    Y el archivo se llama "R017_450002_411_2026-2_PROVISIONAL.xlsx"

  @spec020 @corte1 @US-220 @delegado_a_vitest
  Esquema del escenario: La franja del tablero dice lo mismo sin la orden de no usar
    Dado una cuenta COORDINADOR de la carrera de Ambiental con filas provisionales del curso 450002 en la ruta 28
    Cuando abre «<pantalla>»
    Entonces la franja dice «Cifras provisionales. Las reglas de la carrera aún no están aprobadas o no definen todos los parámetros que usan estas cifras.»
    Y la franja no dice «No usar como evidencia oficial»

    Ejemplos:
      | pantalla               |
      | Resumen del curso      |
      | Histórico por profesor |
      | Competencias por nivel |

  @spec020 @corte1 @US-220
  Escenario: La declaración con reglas sin meta responde 409 con las reglas de la carrera
    Dado la 410 de 450002 publicada con R-PRUEBA-SIN-META en APROBADO, sin META_LOGRO
    Cuando el docente410@example.invalid declara el análisis de esa carga
    Entonces la API responde 409 con {"detail": "Las reglas de la carrera aún no definen la meta o el nivel esperado. La declaración queda pendiente hasta que la coordinación los defina."}
    Y abet.mejora_declaracion no tiene filas de esa carga

  @spec020 @corte1 @US-220
  Esquema del escenario: El hallazgo de un PI con un parámetro sin definir habla de las reglas de la carrera
    Dado la 410 de 450002 publicada con "<conjunto>" en APROBADO, sin <parametro>
    Cuando el docente410@example.invalid pide la ruta 13 de esa carga
    Entonces el hallazgo de 5.1 dice «5.1: las reglas de la carrera aún no definen la meta o el nivel esperado.»
    Y los de 5.2 y 5.3 dicen lo mismo con su PI

    Ejemplos:
      | conjunto                    | parametro      |
      | R-PRUEBA-SIN-META_LOGRO     | META_LOGRO     |
      | R-PRUEBA-SIN-NIVEL_ESPERADO | NIVEL_ESPERADO |

  @spec020 @corte1 @US-220
  Escenario: El hallazgo de un PI con cifras dice el porcentaje de alumnos con el nombre del nivel y la meta aparte
    Dado la 410 de 450002 publicada desde "sintetico_20262_450002_410.xlsx" con R-2026-BORRADOR
    Cuando el docente410@example.invalid pide la ruta 13 de esa carga
    Entonces el hallazgo de 5.1 dice «5.1: 63,6 % de alumnos en nivel Satisfactorio o más. Meta 80,0 %.»
    Y el de 5.3 dice «5.3: 72,7 % de alumnos en nivel Satisfactorio o más. Meta 80,0 %.»

  @spec020 @corte1 @US-220 @delegado_a_vitest
  Escenario: La franja de P7 no cambia
    Dado una cuenta COORDINADOR de la carrera de Ambiental con el curso 450002 con R-17 provisionales listos en el periodo "2026-2"
    Cuando abre «Avance del registro»
    Entonces la franja sigue diciendo «Estos R-17 son provisionales. Cuando se publique el definitivo, borre en Blackboard el archivo que termina en _PROVISIONAL.»
