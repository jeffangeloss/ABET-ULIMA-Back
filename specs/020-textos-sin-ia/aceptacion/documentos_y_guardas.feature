# language: es
#
# Escenarios de aceptación de US-231, US-232 y US-233 de la spec 020-textos-sin-ia (épica EP-20, propuesta). Las guías
# del profesor citan los textos nuevos, el MASTER.md fija los términos y la lista de chequeo, y una prueba en cada
# repositorio impide que vuelva una frase retirada (AD-304).
#
# Este archivo usa solo datos inventados y no cita a ninguna persona.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front, y los que no llevan esa etiqueta los prueba
#   pytest-bdd en el Back.
# - «La lista cerrada de frases retiradas» es la lista de frases completas de `plan.md` (AD-304), una por repositorio,
#   que esta spec quita de las pantallas, del R-17, del R-18 y de la API.
# - En el Front, las cadenas de `src/` salen de `piezasDeFuentes()` de `tests/spec008/cotejo_guia.ts`, que ya quita los
#   comentarios. En el Back, salen de `ast` sobre `abet_carga/` y `app/`, sin los comentarios ni las docstrings, porque
#   una docstring describe el código y no llega a ninguna pantalla.
# - `abet_carga/__main__.py` es la excepción del Back, porque la línea de órdenes de la spec 001 (T039) no cambia y
#   sigue imprimiendo «Huella SHA-256».
# - Una línea de un cambio o de un estado fechados empieza con «Cambio del» o «Estado al» y su fecha con guiones, con o
#   sin negrita, y es la única que puede citar el texto anterior de un documento.

Característica: Los documentos citan los textos nuevos y una prueba cuida que no vuelvan los retirados
  Como equipo que mantiene el sistema, quiero que las guías y el MASTER.md digan los textos nuevos y que una prueba
  falle si una frase retirada vuelve, para que el cambio no se pierda en la próxima spec.

  @spec020 @corte1 @US-231 @delegado_a_vitest
  Esquema del escenario: Cada cita de la guía existe en el código o en el contrato
    Dado la guía "<guia>" del Front
    Cuando cotejar() compara sus citas entre comillas latinas con las cadenas de src/ y los mensajes de docs/03-api/contrato.md
    Entonces ninguna cita queda sin su texto
    Y la guía no trae ninguna frase de la lista cerrada de frases retiradas del Front

    Ejemplos:
      | guia                                |
      | docs/capacitacion/guia_ambiental.md |
      | docs/capacitacion/guia_quimica.md   |

  # El escenario «La guía de Ambiental describe la tarjeta de la meta con la leyenda nueva y sin el excedente» se retira el
  # 2026-12-10 con la spec 021 (US-245), porque la tarjeta y su leyenda salen de P4. Lo reemplaza «La guía de Ambiental describe
  # P4 con la tabla sola, la descripción, las cifras y las pestañas» de specs/021-p4-tabla-y-pestanas/aceptacion/documentos.feature.
  # Cambio del 2026-12-11 (spec 021, J-181). Ese escenario de la 021 se llama desde entonces «La guía de Ambiental describe P4 con
  # la barra del logro, la tabla, la descripción, las cifras y las pestañas».

  @spec020 @corte1 @US-231 @delegado_a_vitest
  Esquema del escenario: Cada guía cita el aviso provisional sin la orden de no usar
    Dado la guía "<guia>" del Front
    Cuando se lee lo que dice del aviso de resultados provisionales
    Entonces cita «Resultados provisionales. Las reglas de la carrera aún no están aprobadas.»
    Y no cita «No usar como evidencia oficial.»

    Ejemplos:
      | guia                                |
      | docs/capacitacion/guia_ambiental.md |
      | docs/capacitacion/guia_quimica.md   |

  @spec020 @corte1 @US-231 @delegado_a_vitest
  Escenario: La guía de Química llama a P6 por su título y conserva la franja de P7
    Dado la guía "docs/capacitacion/guia_quimica.md" del Front
    Cuando se leen su apartado «2.6 Ver los logros en P6» y su apartado «R-17 provisionales y definitivos»
    Entonces el primero cita el botón «Ver mis logros por SO» y llama a la pantalla «Mis logros por Student Outcome (SO)»
    Y el segundo sigue citando «Estos R-17 son provisionales. Cuando se publique el definitivo, borre en Blackboard el archivo que termina en _PROVISIONAL.»

  # Cambio del 2026-12-10 (spec 021, US-245). La rejilla y su leyenda salen de P4 y del MASTER.md. El título del escenario no
  # cambia. Su paso sumaba «las filas de la rejilla y de la leyenda dicen, en este orden, «Alumno que llegó al nivel esperado»,
  # «Alumno que a la sección le faltó para llegar a la meta», «Otro alumno que no llegó al nivel esperado» y «Alumno con el que
  # la sección llega a la meta»».
  @spec020 @corte1 @US-232 @delegado_a_vitest
  Escenario: El MASTER.md fija cada decisión de los textos y la lista de chequeo
    Dado "design-system/abet-ulima/MASTER.md" del Front
    Cuando se lee su sección de textos
    Entonces trae una fila por cada decisión de J-150 a J-158, cada una con su maestro o con «sin maestro»
    Y la lista de chequeo de su sección 5 nombra las señales T01 a T16
    Y el MASTER.md no trae ninguna frase de la lista cerrada de frases retiradas del Front fuera de una línea de un cambio fechado

  @spec020 @corte1 @US-233 @delegado_a_vitest
  Escenario: Ninguna cadena del código del Front trae una frase retirada
    Dado la lista cerrada de frases retiradas del Front, entre ellas «No usar como evidencia oficial.», «Pasó la meta por» y «la meta pedía»
    Cuando la prueba lee las cadenas de cada archivo de src/ con piezasDeFuentes()
    Entonces ninguna cadena trae una frase de la lista

  @spec020 @corte1 @US-233 @delegado_a_vitest
  Esquema del escenario: Una frase retirada hace fallar la prueba del Front en una cadena y no en un comentario
    Dado una copia de src/servicios/formato.ts con «No usar como evidencia oficial.» <ubicacion>
    Cuando corre la prueba de las frases retiradas sobre esa copia
    Entonces la prueba <resultado>

    Ejemplos:
      | ubicacion               | resultado                            |
      | dentro de una cadena    | falla y nombra el archivo y la frase |
      | dentro de un comentario | pasa                                 |

  @spec020 @corte1 @US-233
  Escenario: Ninguna cadena del código del Back trae una frase retirada
    Dado la lista cerrada de frases retiradas del Back, entre ellas «No usar como evidencia oficial.», «registrada en la base» y «Huella SHA-256»
    Cuando la prueba recorre con ast las cadenas de abet_carga/ y app/, sin los comentarios ni las docstrings
    Entonces ninguna cadena trae una frase de la lista, salvo las de abet_carga/__main__.py

  @spec020 @corte1 @US-233
  Esquema del escenario: Una frase retirada hace fallar la prueba del Back en una cadena y no en un comentario ni en la línea de órdenes
    Dado una copia de <archivo> con «Huella SHA-256» <ubicacion>
    Cuando corre la prueba de las frases retiradas sobre esa copia
    Entonces la prueba <resultado>

    Ejemplos:
      | archivo                | ubicacion               | resultado                            |
      | abet_carga/r17.py      | dentro de una cadena    | falla y nombra el archivo y la frase |
      | abet_carga/r17.py      | dentro de un comentario | pasa                                 |
      | abet_carga/r17.py      | dentro de una docstring | pasa                                 |
      | abet_carga/__main__.py | dentro de una cadena    | pasa                                 |

  @spec020 @corte1 @US-233
  Esquema del escenario: Ningún documento del sistema trae una frase retirada fuera de sus líneas fechadas
    Dado <documentos> del <repositorio>
    Cuando la prueba de las frases retiradas de ese repositorio los lee
    Entonces ninguna línea trae una frase de la lista cerrada de ese repositorio, salvo las líneas de un cambio o de un estado fechados

    Ejemplos:
      | repositorio | documentos                                                                                                                                                                   |
      | Back        | las specs vivas r17, r18, resultados, mejora, carga-export y avance, y plantillas/README.md                                                                                  |
      | Front       | docs/03-api/contrato.md, docs/01-arquitectura/frontend.md, docs/specs/feature-index.md, las dos guías de docs/capacitacion/, el ADR-008 y design-system/abet-ulima/MASTER.md |
