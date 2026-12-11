# language: es
#
# Escenarios de aceptación de US-269 y US-273 de la spec 022-r18-oficial (épica EP-22, propuesta). El R-18 oficial es el
# reporte de medición de los indicadores de desempeño (performance indicators, PI) de una asignatura, que la coordinación
# del curso entrega cuando todos los R-17 de sus secciones están completos. US-269 fija la plantilla oficial vaciada del
# adjunto de la Coordinación, con su origen, su logotipo y la regla del preflight que la admite. US-273 repone la
# identificación del formato, la forma «Código: SIG-01-3-FI-R-18», que openpyxl pierde al guardar (cambio de diseño 9 de
# notas_spec022/decisiones_lider.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, estudiantes del rango 99000001
# a 99000099, periodo 2026-2, carrera AMB (Ingeniería Ambiental) y los cursos 999001 (secciones 901 a 903) y 999002 (una
# sola sección, la 901). Ningún escenario copia el nombre del coordinador ni los conteos del adjunto.
#
# Vocabulario de los pasos.
# - «La plantilla» es plantillas/R018_oficial.xlsx, con las hojas I_y_II y III_y_IV del adjunto y sin la hoja «Información
#   por asignatura » (D-111). Se abre con openpyxl y su zip se lee parte por parte, como tests/test_plantilla_r17.py hace con
#   la del R-17 (plantillas/README.md, sección «Cómo se prueba»).
# - «El adjunto» es el libro oficial que mandó la Coordinación, que vive fuera del repositorio porque trae nombres reales
#   (plantillas/README.md, sección «Origen», que fija el mismo método para la plantilla del R-17). Por eso los dos
#   escenarios que lo leen llevan @manual_local y la prueba automática salta sin él.
# - «La coordinación descarga el R-18 de 999001» es GET /api/resumen-curso/r18.xlsx con periodo 2026-2 y asignatura 999001
#   de la cuenta coordinacion.curso@example.invalid, una cuenta COORDINADOR con fila de asignatura para ese curso, y el libro se
#   lee con openpyxl y su zip. Hoy esa ruta vive en app/rutas/resumen_curso.py:187 y arma el R-18 propuesto, que esta spec
#   reemplaza (J-171).
# - «El R-17 completo» de una sección es el de r17.disponibilidad() en verdadero (abet_carga/r17.py:277), y el análisis del
#   curso de varias secciones es el que la coordinación declara por la ruta 31 de la spec. Cada escenario que descarga el
#   libro parte de un curso con todos sus R-17 completos y, si tiene varias secciones, con el análisis declarado.
# - Las celdas se nombran como en la plantilla del adjunto, con las coordenadas de sus dos PI de origen (filas 19 y 20 de
#   I_y_II, bloques de las filas 24 a 70 y 73 a 119, filas 7 y 8 de III_y_IV). La ampliación a seis PI la prueba
#   r18_hojas_oficiales.feature.
# - La lista cerrada de rótulos, de partes y de textos de la plantilla la fija plantillas/README.md en el mismo commit que
#   la plantilla, como hace con la del R-17 (plantillas/README.md, sección «Cómo se actualiza»).
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: Plantilla oficial del R-18 y su identificación
  Como coordinación del curso, quiero que el R-18 parta de la plantilla oficial de la Coordinación, vaciada y con su
  identificación de formato, para entregar el reporte con el mismo aspecto del adjunto y sin datos de personas.

  @spec022 @corte1 @US-269
  Escenario: La plantilla trae solo las dos hojas oficiales
    Dado la plantilla plantillas/R018_oficial.xlsx abierta con openpyxl
    Entonces sus hojas son exactamente "I_y_II" y "III_y_IV", en ese orden y las dos visibles
    Y no trae la hoja "Información por asignatura " ni la hoja oculta "Indicadores por curso"
    Y no trae tablas, porque la tabla del adjunto vivía en la hoja oculta
    Y no trae el nombre definido "Asignatura", que apunta a un libro ajeno
    Y los únicos nombres definidos son las áreas de impresión de las dos hojas

  @spec022 @corte1 @US-269
  Escenario: El zip no trae piezas ajenas ni rastros de personas
    Dado las partes del zip de plantillas/R018_oficial.xlsx
    Entonces ninguna parte está bajo xl/externalLinks/, xl/persons/ ni xl/printerSettings/, y ninguna se llama como un comentario
    Y no hay xl/calcChain.xml, ni vmlDrawing, ni xl/media/, ni xl/drawings/
    Y ninguna relación del zip tiene TargetMode "External"
    Y xl/workbook.xml no trae absPath ni revisionPtr
    Y docProps/core.xml dice "ABET_SIS_MED" como creador y como último autor, sin lastPrinted
    Y la creación y la modificación de docProps/core.xml son la fecha fija del vaciado que anota plantillas/README.md
    Y docProps/app.xml no trae Company
    Y todas las partes del zip llevan la fecha 1980-01-01
    Y la lista de partes es la lista cerrada que fija plantillas/README.md

  # La caché del adjunto es inconsistente (el plan de acción de la segunda fila dice «Felicidades» con el PI vacío), así que
  # la plantilla no deja ninguna fórmula y el generador escribe valores (BR-R17-04, specs/features/r17/r17.spec.md:69).
  @spec022 @corte1 @US-269
  Escenario: Las celdas de dato quedan vacías, sin fórmulas y con sus rótulos y combinaciones
    Dado la hoja "I_y_II" de la plantilla
    Entonces B7, D11, D12, D13, D14 y H14 están vacías, porque el generador escribe la carrera, el código, la asignatura, el coordinador, la fecha y el periodo
    Y B19, C19, E19, G19, B20, C20, E20 y G20 están vacías, con C19:D19, E19:F19 y G19:I19 combinadas
    Y F24, B26 a B69, F26 a I69 y F70 están vacías, y también F73, B75 a B118, F75 a I118 y F119
    Y B26:E26, F24:I24, F70:I70 y F119:I119 siguen combinadas
    Y I26 conserva el formato "0.0%", F70 y F119 conservan "0.00%" y D14 no trae el formato "mm-dd-yy" del adjunto
    Y E3, F4 y G6 no traen el espacio suelto del adjunto
    Y en la hoja "III_y_IV" las celdas B7 a H8, B13 y B16 están vacías, con B13:J13 y B16:J16 combinadas
    Y ninguna celda de las dos hojas es de tipo fórmula
    Y los rótulos que quedan son los de la lista cerrada del README, entre ellos "Coordinador:" en B13 de "I_y_II", la instrucción de B10 y "Firma del Coordinador de Asignatura" en F19 de "III_y_IV"

  # Mismo método de plantillas/README.md. tests/test_plantilla_r17.py:417 hace lo mismo con una celda llena del mapa del R-17.
  @spec022 @corte1 @US-269
  Esquema del escenario: Una copia alterada de la plantilla hace fallar la prueba y nombra la celda
    Dado una copia de la plantilla con <alteracion> escrito en <celda> de "<hoja>"
    Cuando corre tests/test_plantilla_r18.py sobre esa copia
    Entonces la prueba falla y nombra la celda "<celda>" de "<hoja>"

    Ejemplos:
      | hoja     | celda | alteracion                      |
      | I_y_II   | D13   | "Persona Inventada"             |
      | I_y_II   | B26   | 901                             |
      | I_y_II   | F70   | la fórmula "=SUM(G26:G69)"      |
      | III_y_IV | B13   | "Una causa inventada"           |

  # El logotipo del adjunto y plantillas/R017_logotipo.png tienen los mismos píxeles (176 por 173), comprobado el 2026-12-10
  # con Pillow, así que el R-18 reutiliza el PNG del R-17 y la plantilla no lleva imagen (plantillas/README.md, sección
  # «Logotipo»). La ancla del adjunto va de la columna B, fila 1, a la columna C, fila 5.
  @spec022 @corte1 @US-269
  Escenario: El libro entregado lleva un solo logotipo, anclado como en el adjunto
    Dado que 999001 tiene en 2026-2 las secciones 901 y 902 con su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces "I_y_II" tiene exactamente una imagen, con los píxeles de plantillas/R017_logotipo.png
    Y su ancla empieza en la columna B, fila 1, y termina en la columna C, fila 5
    Y "III_y_IV", "Resumen por categorías" y "Constancia" no tienen imágenes

  # Los dos usan el método del vaciado, que corre una sola vez fuera del repositorio sobre una copia del adjunto.
  @spec022 @corte1 @US-269 @manual_local
  Escenario: El vaciado se detiene sin escribir si la huella de la copia no coincide
    Dado una copia del adjunto con un byte cambiado
    Cuando Jefferson corre el guion de vaciado, que no se versiona, sobre esa copia
    Entonces el guion termina con error y no escribe plantillas/R018_oficial.xlsx
    Y el mensaje dice que la huella SHA-256 de la copia no coincide con la que anota plantillas/README.md

  @spec022 @corte1 @US-269 @manual_local
  Escenario: Dos vaciados de la misma copia dan los mismos bytes
    Dado una copia del adjunto cuya huella SHA-256 coincide con la que anota plantillas/README.md
    Cuando Jefferson corre el guion de vaciado dos veces, sobre dos copias nuevas
    Entonces las dos plantillas tienen la misma huella SHA-256, que es la que anota plantillas/README.md
    Y la huella del adjunto es la única que el README copia de él, sin nombres, fechas ni conteos

  # scripts/preflight.sh:71 guarda hoy una sola constante, PLANTILLA_R17, y su regla 1 (:252-253) rechaza toda planilla fuera
  # de tests/datos_inventados/ que no sea esa ruta exacta. La regla 2 lee la plantilla con una función propia (:319).
  # scripts/probar_preflight.sh prueba cada caso en un repositorio temporal.
  @spec022 @corte1 @US-269
  Esquema del escenario: El preflight admite las dos plantillas en su ruta exacta y rechaza cualquier otra planilla
    Dado un repositorio temporal con <ruta> agregada al índice
    Cuando corre scripts/preflight.sh
    Entonces el resultado es <resultado>

    Ejemplos:
      | ruta                                    | resultado                       |
      | plantillas/R017_ambiental_general.xlsx  | que pasa la regla 1             |
      | plantillas/R018_oficial.xlsx            | que pasa la regla 1             |
      | plantillas/R018_otra.xlsx               | que falla la regla 1            |
      | plantillas/copia/R018_oficial.xlsx      | que falla la regla 1            |
      | plantillas/r018_oficial.xlsx            | que falla la regla 1            |

  @spec022 @corte1 @US-269
  Escenario: La regla 2 del preflight revisa la plantilla del R-18 y falla con un código real o un correo
    Dado un repositorio temporal con una copia de plantillas/R018_oficial.xlsx que trae en una celda un número de 8 dígitos que no empieza con 99
    Cuando corre scripts/preflight.sh
    Entonces falla por la regla 2 y nombra la plantilla
    Pero con la copia sin ese número la regla 2 pasa
    Y con una celda que trae un correo de la forma usuario@example.invalid la regla 2 falla

  # .gitignore:7 ignora todo *.xlsx y .gitignore:21 exceptúa hoy solo !plantillas/R017_ambiental_general.xlsx, así que la
  # excepción de la plantilla del R-18 se suma en la misma ruta exacta.
  @spec022 @corte1 @US-269
  Escenario: Git no ignora la plantilla del R-18 pero sí cualquier otra planilla de plantillas
    Dado el repositorio con el .gitignore que exceptúa la plantilla del R-18 en su ruta exacta
    Cuando se consulta git check-ignore sobre plantillas/R018_oficial.xlsx y sobre plantillas/R018_otra.xlsx
    Entonces plantillas/R018_oficial.xlsx no está ignorada
    Y plantillas/R018_otra.xlsx está ignorada

  # US-273 es P2 (@corte2). El adjunto trae un dibujo con una forma redondeada de tres renglones anclada de F2 a J6 y el
  # logotipo anclado de B1 a C5 (notas_spec022/lector_plantilla.md, sección 3, comprobado el 2026-12-10 en
  # xl/drawings/drawing1.xml del adjunto). openpyxl guarda el dibujo con el logotipo y sin la forma, así que el generador la
  # reinyecta al final desde un fragmento XML versionado junto a la plantilla (notas_spec022/prueba_forma.md, LibreOffice la
  # dibuja). El fragmento trae solo los tres textos fijos del formato, sin datos de personas.
  # J-185 (2026-12-11). La forma dice la versión 3 del formato en el sistema nuevo, con la fecha 11/12/2026.
  @spec022 @corte2 @US-273
  Escenario: El libro entregado trae la forma de identificación con sus tres renglones de la versión 3
    Dado que 999001 tiene en 2026-2 las secciones 901 y 902 con su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Y la prueba relee el zip del libro
    Entonces xl/drawings/drawing1.xml trae exactamente un xdr:sp
    Y esa forma dice, en tres renglones, "Código: SIG-01-3-FI-R-18", "Fecha: 11/12/2026" y "Versión: N° 3"
    Y su ancla va de la columna F, fila 2, a la columna J, fila 6, de la hoja "I_y_II"
    Y ninguna parte del zip trae "10/062025" ni "Versión: N° 2"
    Y openpyxl vuelve a abrir el libro sin error y conserva el logotipo

  # J-185 cierra D-114. La fecha del recuadro es la de la versión del formato en el sistema nuevo, no la del reporte, y la
  # fecha propia del reporte sigue en D14.
  @spec022 @corte2 @US-273
  Escenario: La errata de la fecha del formato ya no se copia y la fecha del recuadro es la de la versión 3
    Dado el fragmento XML versionado de la forma de identificación
    Entonces su texto de fecha es exactamente "Fecha: 11/12/2026"
    Y no es "Fecha: 10/062025" ni "Fecha: 10/06/2025"

  @spec022 @corte2 @US-273
  Escenario: El dibujo no queda vacío, duplicado ni con partes repetidas
    Dado que 999001 tiene en 2026-2 las secciones 901 y 902 con su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Y la prueba relee el zip del libro
    Entonces el zip no repite ningún nombre de parte
    Y [Content_Types].xml declara una sola vez la parte xl/drawings/drawing1.xml
    Y ninguna forma del dibujo está sin texto
    Y el dibujo trae una sola imagen y una sola forma, no dos de cada una

  @spec022 @corte2 @US-273
  Escenario: La forma sale solo en la hoja I_y_II
    Dado que 999001 tiene en 2026-2 las secciones 901 y 902 con su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Y la prueba relee el zip del libro
    Entonces solo la hoja "I_y_II" tiene un dibujo asociado
    Y "III_y_IV", "Resumen por categorías" y "Constancia" no traen ninguna forma

  # La prueba de LibreOffice no basta, porque Excel ofrece reparar un dibujo mal formado y puede descartarlo entero, con el
  # logotipo incluido (notas_spec022/auditoria_critico.md, fila 9). Si Excel repara, la forma pasa a texto en las celdas
  # F2:J6 con borde, y ese cambio reescribe este escenario.
  @spec022 @corte2 @US-273 @manual_local
  Escenario: Microsoft Excel de la Mac abre el libro sin pedir reparación y muestra la forma junto al logotipo
    Dado un R-18 de 999001 descargado con la cuenta "coordinacion.curso@example.invalid"
    Cuando Jefferson abre el archivo en Microsoft Excel de la Mac
    Entonces Excel lo abre sin ofrecer reparar el libro
    Y se ve el logotipo en la esquina superior izquierda de "I_y_II" y, a su derecha, el recuadro con "Código: SIG-01-3-FI-R-18"
    Y las demás hojas se abren sin avisos
