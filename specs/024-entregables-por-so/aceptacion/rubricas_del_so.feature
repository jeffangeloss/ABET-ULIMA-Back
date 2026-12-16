# language: es
#
# Escenarios de aceptación de US-316 de la spec 024-entregables-por-so (épica EP-24, propuesta). La carpeta «Rúbricas» del .zip trae
# la rúbrica general de los PI del SO, que sale de abet.rubrica_nivel (pi_id, nivel, descriptor), en el libro
# RUBRICA_{asignatura}_{periodo}_SO{n}.xlsx que arma abet_carga/rubrica.py con openpyxl y abet_carga/celdas.py (FR-249, AD-398). Si
# ningún PI del SO tiene filas, la carpeta lleva un LEAME.txt (FR-250, D-119).
# Spec: specs/024-entregables-por-so/spec.md, FR-249 y FR-250.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a 99999999.
# - 999001 «Curso de prueba R-18» de mundo_022(conexion, pis=("4.1", "4.2", "5.1", "5.2")), periodo 2026-2, carrera AMB (catálogo
#   AMB-2026, con la rúbrica de sus 17 PI y los niveles -1, 1, 2, 3, 4 y 5, 102 filas en total, db/migration/V1_03:508-510),
#   secciones 901, 902 y 903 con su R-17 completo, cuenta coordinacion.curso@example.invalid. Mide los SO 4 y 5.
#   Enmienda del 2026-12-15 (J-196, FR-263). El .zip por SO sale solo con el análisis del curso declarado, y por eso cada escenario
#   lo declara después de sus «Dado».
# - 5643 «Química General» de la siembra de Química de 2026-1, solo con el PI 6.1 (IND-2026, sin filas en abet.rubrica_nivel,
#   db/migration/V1_12:246-248), cuenta coordinador.quimica@example.invalid.
#   Con la misma enmienda, el R-18 de 5643 exige el R-17 listo de las cuatro secciones que ve la cuenta (701 a 704) y el análisis declarado.
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ y se reutilizan con el mismo texto. «(paso nuevo)» marca el que no existe
#   en develop y «(paso ampliado)» el que existe y admite ahora so o los datos nuevos.
# - El libro tiene la hoja «Rúbrica general» y las columnas SO, PI, Descripción del PI, Nivel y Descriptor, con una fila de encabezado
#   y una fila por PI del SO y por nivel, ordenadas por PI y por nivel. La descripción del PI sale de abet.pi y el descriptor de
#   abet.rubrica_nivel. La base no guarda rótulos de nivel, y el libro no los inventa.
# - Un PI cuya rúbrica falta lleva una sola fila con el nivel vacío y el descriptor «Sin rúbrica en el sistema» (FR-250). Los
#   textos de FR-250 entran sin la marca «(propuesta)» a specs/020-textos-sin-ia/textos.md (FR-258).
# - verificar: los PI 5.1 y 5.2 en 999001 necesitan que mundo_022() acepte pis con SO 5, y la rúbrica de los PI 4.1, 4.2, 5.1 y 5.2
#   de AMB-2026 debe tener sus seis niveles en la base de prueba. La carpeta de la rúbrica de un curso real nunca sale de este
#   archivo.

Característica: La rúbrica general del SO dentro del .zip
  Como coordinación, quiero que la carpeta «Rúbricas» del .zip traiga la rúbrica general de los PI del SO, para no armarla a mano
  cada ciclo.

  @spec024 @corte1 @US-316
  Esquema del escenario: Ambiental trae el libro con los seis niveles de cada PI del SO
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=<so>
    # (paso nuevo)
    Entonces la entrada «Rúbricas/RUBRICA_999001_2026-2_SO<so>.xlsx» abre con openpyxl y trae la hoja «Rúbrica general»
    # (paso nuevo)
    Y su fila 1 dice «SO», «PI», «Descripción del PI», «Nivel» y «Descriptor» en las columnas A a E
    # (paso nuevo)
    Y trae 12 filas de datos, una por PI <pis> y por nivel -1, 1, 2, 3, 4 y 5, en ese orden, con la columna A en <so>
    # (paso nuevo)
    Y el descriptor de cada fila es el de abet.rubrica_nivel del PI y el nivel, y la descripción del PI es la de abet.pi
    # (paso nuevo)
    Y ninguna fila trae un PI <ausentes>
    # (paso nuevo)
    Y ninguna celda del libro es una fórmula

    Ejemplos:
      | so | pis       | ausentes  |
      | 4  | 4.1 y 4.2 | 5.1 o 5.2 |
      | 5  | 5.1 y 5.2 | 4.1 o 4.2 |

  # Una carrera con rúbrica para unos PI y no para otros: el PI sin filas lleva la fila de aviso y no se omite.
  @spec024 @corte1 @US-316
  Escenario: Un PI del SO sin filas en la rúbrica lleva «Sin rúbrica en el sistema»
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    # (paso nuevo)
    Y que el PI 4.2 de AMB-2026 no tiene filas en abet.rubrica_nivel en la base de prueba
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    # (paso nuevo)
    Entonces la entrada «Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx» trae 7 filas de datos: 6 del PI 4.1, una por nivel, y 1 del PI 4.2
    # (paso nuevo)
    Y la fila del PI 4.2 trae la columna Nivel vacía y la columna Descriptor con «Sin rúbrica en el sistema»
    Y el .zip no trae «Rúbricas/LEAME.txt»

  @spec024 @corte1 @US-316
  Escenario: Si ningún PI del SO tiene filas la carpeta trae un LEAME.txt y no un libro
    Dado una base desechable con la siembra de Química de 2026-1
    # (paso nuevo) el R-18 exige que todas las secciones que ve la cuenta tengan su R-17 listo
    Y las secciones 701 a 704 de 5643 en 2026-1 con su R-17 listo
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinador.quimica@example.invalid" declaró el análisis de 5643 en 2026-1
    Cuando coordinador.quimica@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-1&asignatura=5643&so=6
    # (paso nuevo)
    Entonces la carpeta «Rúbricas» del .zip trae solo «Rúbricas/LEAME.txt»
    # (paso nuevo)
    Y la entrada «Rúbricas/LEAME.txt» dice «Las rúbricas de este SO todavía no están en el sistema. Suba aquí la rúbrica general y las específicas del curso.»
    # (paso nuevo)
    Y la entrada «Rúbricas/LEAME.txt» empieza con los bytes EF BB BF y se decodifica como UTF-8
    # (paso nuevo)
    Y el .zip no trae ninguna entrada que empiece con «Rúbricas/RUBRICA_»

  # El libro y el LEAME.txt describen el sistema de los PI y no a las personas (SC-152).
  @spec024 @corte1 @US-316
  Escenario: El libro de la rúbrica no trae nombres, correos ni códigos
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    # (paso ampliado) el paso de la 024 lee celdas de la entrada de la rúbrica
    Entonces la entrada «Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx» no trae en ninguna celda un correo, un número de ocho cifras ni «Profesor Inventado»
    # (paso nuevo)
    Y el libro no trae ninguna hoja distinta de «Rúbrica general» ni ninguna celda con el nombre de una sección o de una cuenta
    # (paso nuevo)
    Y el libro lleva en sus propiedades el nombre del sistema como autor y no el de una persona
    # verificar: la última línea exige conocer cómo openpyxl fija creator en celdas.py. Si el módulo no lo fija, el escenario comprueba
    # solo las dos líneas anteriores.

  @spec024 @corte1 @US-316
  Escenario: El nombre del libro de la rúbrica lleva el SO y la entrada está en NFC
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    # (paso nuevo)
    Entonces el nombre de la entrada de la rúbrica es «Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx» y está en NFC
    # (paso nuevo)
    Y el nombre de la carpeta pasa por _parte_segura sin ser rechazado
