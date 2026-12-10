# language: es
#
# Escenarios de aceptación de US-227, US-228 y US-229 de la spec 020-textos-sin-ia (épica EP-20, propuesta). La
# Constancia y el R-17 dicen de dónde salen sus datos sin términos de la base ni del export, los botones que abren P4
# hablan del resultado y los avisos del enlace vencido, del periodo y del .zip dicen un paso por oración.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas, y los
#   que no llevan esa etiqueta los prueba pytest-bdd en el Back con la base de pruebas.
# - La huella corta de una carga son los primeros 12 caracteres de su SHA-256, y la huella completa tiene 64.
# - Un Total Pts de 0 o mayor que numeric(6, 2) entra sin puntaje (D-04), y la Constancia no inventa la cifra.

Característica: La Constancia, los botones y los avisos se leen sin jerga técnica
  Como profesor que guarda la Constancia de su carga y sigue las indicaciones del sistema, quiero que cada fila, cada
  botón y cada aviso digan con palabras corrientes qué muestran y qué hacer, para no depender del equipo técnico.

  @spec020 @corte1 @US-227 @delegado_a_vitest
  Escenario: La Constancia de P4 dice la huella del archivo y el conjunto provisional en minúsculas
    Dado la respuesta simulada de la ruta 13 de una carga publicada de la 412 de 450002 con R-2026-BORRADOR en BORRADOR y provisional verdadero
    Cuando el docente.varias@example.invalid abre «Resultado de la carga» de esa carga
    Entonces la Constancia rotula la huella completa con «Huella del archivo (SHA-256)»
    Y la fila «Conjunto de reglas» dice «R-2026-BORRADOR (provisional)»
    Y la Constancia no dice «Huella SHA-256» ni «(PROVISIONAL)»

  @spec020 @corte1 @US-227 @delegado_a_vitest
  Escenario: La lista de «Cargas» dice la huella del archivo
    Dado la respuesta simulada de las cargas de la 410 de 450002 con una carga cuya huella corta es "3f2a9c1b7d4e"
    Cuando el docente410@example.invalid abre «Cargas» de esa sección
    Entonces la tarjeta de esa carga dice «Huella del archivo 3f2a9c1b7d4e»
    Y no dice «Huella 3f2a9c1b7d4e»

  @spec020 @corte1 @US-227
  Escenario: La hoja Constancia del R-17 dice la huella del archivo y el origen de sus números sin la base
    Dado la 410 de 450002 publicada desde "sintetico_20262_450002_410.xlsx" con su declaración completa
    Cuando se genera su R-17
    Entonces la hoja Constancia tiene la fila «Huella del archivo (SHA-256)» con la huella completa del archivo
    Y su última fila dice «Los números de este R-17 los calcula el sistema desde la carga registrada, no desde fórmulas.»
    Y ninguna celda de la hoja dice «Huella SHA-256», «registrada en la base» ni «Total Pts»

  @spec020 @corte1 @US-227
  Esquema del escenario: La fila «Columnas de PI» dice el puntaje máximo de cada columna con su unidad
    Dado una copia de "sintetico_20262_450002_410.xlsx" cuya columna del PI 5.1 declara "<encabezado>"
    Cuando el docente410@example.invalid la sube a la 410 de 450002 y se genera el R-17 de esa carga
    Entonces la fila «Columnas de PI» de la hoja Constancia dice «<columna>» para el PI 5.1

    Ejemplos:
      | encabezado                                 | columna                             |
      | ABET SO5.1 [Total Pts: 4 Score] \|9000051   | 5.1 (4 puntos)                      |
      | ABET SO5.1 [Total Pts: 4.5 Score] \|9000051 | 5.1 (4,5 puntos)                    |
      | ABET SO5.1 [Total Pts: 1 Score] \|9000051   | 5.1 (1 punto)                       |
      | ABET SO5.1 [Total Pts: 0 Score] \|9000051   | 5.1 (sin puntaje máximo registrado) |

  @spec020 @corte1 @US-228 @delegado_a_vitest
  Esquema del escenario: «Cargas» y «Avance del registro» abren P4 con «Ver resultado»
    Dado <cuenta> con la 410 de 450002 publicada en el periodo "2026-2"
    Cuando abre <pantalla>
    Entonces el botón de la carga de la 410 dice «Ver resultado» y abre «Resultado de la carga» de esa carga
    Y la pantalla no tiene botones «Ver constancia» ni «Ver la carga»

    Ejemplos:
      | cuenta                                            | pantalla                       |
      | el docente410@example.invalid                     | «Cargas» de la 410 de 450002   |
      | una cuenta COORDINADOR de la carrera de Ambiental | «Avance del registro»          |

  @spec020 @corte1 @US-228 @delegado_a_vitest
  Escenario: P6 abre P4 con un nombre único por sección
    Dado una respuesta de GET /api/resultados con la sección 412 de "450002" PUBLICADA y las secciones 410 y 412 de "450010" en "SIN_CARGA"
    Cuando el docente.varias@example.invalid abre «Mis logros por Student Outcome (SO)»
    Entonces la sección 412 de "450002" ofrece el botón «Ver el resultado de la carga de la sección 412 de 450002», que abre P4 con el carga_id de esa sección
    Y ninguna sección ofrece «Ver la carga de la sección 412 de 450002»

  @spec020 @corte1 @US-229
  Esquema del escenario: Las rutas de activación responden 410 con la acción en su orden
    Dado la cuenta activa "docente411@example.invalid" con rol PROFESOR y un enlace creado hace 8 días, vencido hace 1 día y sin usar
    Cuando se envía "<ruta>" con el token de ese enlace y la contraseña "Frase-larga-de-ejemplo-2026"
    Entonces la API responde 410 con {"detail": "Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo con el enlace para pedir uno nuevo."}
    Y el cuerpo no dice «el correo que lo trajo»

    Ejemplos:
      | ruta                          |
      | POST /api/activacion/consulta |
      | POST /api/activacion          |

  @spec020 @corte1 @US-229 @delegado_a_vitest
  Escenario: «Activar cuenta» muestra el mismo aviso que la API
    Dado la ruta 26 simulada que responde 410 con el mensaje "ENLACE_NO_SIRVE"
    Cuando se abre "#/activar/T1"
    Entonces un Mensaje con role "alert" dice "Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo con el enlace para pedir uno nuevo."
    Y hay un botón "Ir a ingresar" que lleva a "#/ingreso"

  @spec020 @corte1 @US-229 @delegado_a_vitest
  Escenario: La lista vacía de P2 dice primero la condición y después la acción
    Dado el docente411@example.invalid sin secciones con medición ABET en el periodo "2026-2"
    Cuando abre «Mis secciones»
    Entonces la lista vacía dice «Si dictó una sección con medición ABET en otro periodo, elíjalo en la cabecera.»
    Y después sigue diciendo «Si dicta una sección con medición ABET en este periodo, escriba a la Coordinación de la carrera.»
    Y no dice «en otro ciclo»

  @spec020 @corte1 @US-229 @delegado_a_vitest
  Escenario: Las instrucciones del .zip de P7 dicen un paso por oración
    Dado una cuenta COORDINADOR de la carrera de Ambiental con el curso 450002 con R-17 listos en el periodo "2026-2"
    Cuando abre «Avance del registro»
    Entonces bajo el botón del .zip dice "Suba el .zip en el Portafolio de Medición del curso de coordinación de su carrera. Entre primero a esa carpeta y elija «Cargar paquete ZIP». Después marque la casilla para sobrescribir el archivo existente con el mismo nombre. Si lo sube en otra carpeta, Blackboard crea ahí una copia."
