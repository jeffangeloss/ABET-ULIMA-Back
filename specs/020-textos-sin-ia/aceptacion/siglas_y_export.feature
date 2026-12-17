# language: es
#
# Escenarios de aceptación de US-225 y US-226 de la spec 020-textos-sin-ia (épica EP-20, propuesta). PI y SO llevan su
# nombre completo una vez por pantalla, con la forma de la plantilla del R-17 (J-158), y el export lleva «de
# Blackboard» en su primera aparición y un solo nombre después.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Todos los escenarios los prueba Vitest en el Front con la respuesta simulada de las rutas.
# - La plantilla del R-17 escribe «Indicador de Desempeño (PI)» y «Student Outcome (SO)».

Característica: Las siglas se explican una vez y el export tiene un solo nombre
  Como profesor nuevo en la medición ABET, quiero leer una vez en cada pantalla qué son un PI y un SO, y que el sistema
  llame al archivo que subo siempre de la misma forma, para no depender de que alguien me lo explique.

  @spec020 @corte1 @US-225 @delegado_a_vitest
  Esquema del escenario: La primera línea de «Antes de subir» explica el PI con uno o con varios PI
    Dado una sección de 450002 cuyo plan mide <pi>
    Cuando su profesor abre «Subir export» de esa sección
    Entonces la primera línea de «Antes de subir» dice «<linea>»

    Ejemplos:
      | pi             | linea                                                                                                           |
      | 5.1            | En Blackboard, una columna por Indicador de Desempeño (PI), con el nombre ABET SO5.1.                           |
      | 5.1, 5.2 y 5.3 | En Blackboard, una columna por Indicador de Desempeño (PI), con los nombres ABET SO5.1, ABET SO5.2 y ABET SO5.3. |

  # Cambio del 2026-12-10 (spec 021, US-242). La lista de tarjetas sale de P4. El título decía «P4 explica el PI en el encabezado
  # de la tabla y en el nombre de la lista de tarjetas», y sus pasos sumaban «la lista de tarjetas tiene el nombre accesible «La
  # meta de cada Indicador de Desempeño (PI)»» y «el título de cada tarjeta sigue diciendo «PI 5.1», «PI 5.2» y «PI 5.3»».
  # Cambio del 2026-12-11 (spec 021, J-181). La sección vuelve a tener una lista, la de la tarjeta del logro de cada PI, con el
  # nombre accesible «El logro de cada Indicador de Desempeño (PI) frente a la meta». El título no cambia, y el escenario suma el
  # paso «Y la única lista de la sección es «El logro de cada Indicador de Desempeño (PI) frente a la meta», sin rejilla de
  # cuadritos» (tests/spec020/nivel_y_siglas.test.tsx del Front).
  @spec020 @corte1 @US-225 @delegado_a_vitest
  Escenario: P4 explica el PI en el encabezado de la tabla de niveles
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el primer encabezado de la tabla de niveles dice «Indicador de Desempeño (PI)»
    Y la única lista de la sección es «El logro de cada Indicador de Desempeño (PI) frente a la meta», sin rejilla de cuadritos

  @spec020 @corte1 @US-225 @delegado_a_vitest
  Esquema del escenario: El título de P6 explica el SO para cada cuenta
    Dado <cuenta> con cargas publicadas en el periodo "2026-2"
    Cuando abre P6
    Entonces el título dice «<titulo>»

    Ejemplos:
      | cuenta                                             | titulo                                         |
      | el docente410@example.invalid                      | Mis logros por Student Outcome (SO)            |
      | una cuenta COORDINADOR de la carrera de Ambiental  | Logros por Student Outcome (SO) de la carrera  |
      | una cuenta COORDINADOR del curso 450002            | Logros por Student Outcome (SO) del curso      |

  @spec020 @corte1 @US-225 @delegado_a_vitest
  Escenario: El párrafo de entrada de P6 explica el PI
    Dado el docente410@example.invalid con la 410 de 450002 publicada en el periodo "2026-2"
    Cuando abre «Mis logros por Student Outcome (SO)»
    Entonces el párrafo de entrada dice «Periodo 2026-2. Cada fila compara un Indicador de Desempeño (PI) de una sección con la meta de la carrera, con las cifras del R-17 de su carga.»

  @spec020 @corte1 @US-225 @delegado_a_vitest
  Escenario: El menú, el botón de P4 y las tarjetas de P2 siguen sin glosa
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando recorre la cabecera, «Resultado de la carga» de esa carga y «Mis secciones»
    Entonces el botón del menú y el de P4 que abre P6 dicen «Ver mis logros por SO»
    Y la tarjeta de la 412 en «Mis secciones» dice «PI del plan: 5.1, 5.2, 5.3» y no dice «Indicador de Desempeño»

  # Cambio del 2026-12-17 (spec 025, FR-293). El primer paso del camino de cuatro pasos se llama «Subir el export», como la V7, y la
  # tarjeta nombra el export de Blackboard en la línea de lo que falta. El título no cambia. Su último paso decía, hasta el
  # 2026-12-16, «el primer paso de la tarjeta de la 410 dice «Subir el export de Blackboard»».
  @spec020 @corte1 @US-226 @delegado_a_vitest
  Escenario: El primer paso de P2 nombra el export de Blackboard
    Dado el docente410@example.invalid con la 410 de 450002 sin carga publicada
    Cuando abre «Mis secciones»
    Entonces el primer paso de la tarjeta de la 410 dice «Subir el export»
    Y la tarjeta de la 410 dice «Falta subir el export de Blackboard de esta sección.»

  @spec020 @corte1 @US-226 @delegado_a_vitest
  Esquema del escenario: El aviso de P7 sobre las secciones sin plan nombra el export de Blackboard
    Dado una cuenta COORDINADOR de la carrera de Ambiental con <secciones> sin plan de medición en el periodo
    Cuando abre «Avance del registro»
    Entonces el aviso dice «<aviso>»

    Ejemplos:
      | secciones   | aviso                                                                                                 |
      | 1 sección   | 1 sección sin plan de medición, en la que su profesor no puede subir el export de Blackboard.         |
      | 2 secciones | 2 secciones sin plan de medición, en las que sus profesores no pueden subir el export de Blackboard.  |

  @spec020 @corte1 @US-226 @delegado_a_vitest
  Escenario: La carga rechazada sin filas aceptadas ofrece otro export y dice qué corregir en el export
    Dado la respuesta simulada de una carga RECHAZADA de la 410 de 450002 sin filas aceptadas y sin RECHAZA_CARGA
    Cuando el docente410@example.invalid abre «Resultado de la carga» de esa carga
    Entonces el botón principal dice «Subir otro export»
    Y «Qué corregir» dice «Corrija en el export cada fila de la tabla de rechazos y suba el export nuevo. Si el export no lo armó usted, pida uno corregido a quien prepara el de su curso.»
