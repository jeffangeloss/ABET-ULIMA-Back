# language: es
#
# Escenarios de aceptación de US-270, US-271 y US-272 de la spec 022-r18-oficial (épica EP-22, propuesta). Las dos hojas
# oficiales del R-18, I_y_II y III_y_IV, salen de la plantilla que fija r18_plantilla.feature. US-270 llena la cabecera y las
# secciones I y II con las cifras del sistema, US-271 amplía el libro hasta seis indicadores de desempeño (performance
# indicators, PI) y US-272 llena la sección III con la meta, el «Plan de acción» y los cuadros A y B, un renglón por PI.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, estudiantes del rango 99000001
# a 99000099, periodo 2026-2, carrera AMB (Ingeniería Ambiental) y los cursos 999001 «Curso de prueba de varias secciones» (secciones 901 a
# 903) y 999002 «Curso de prueba de una sección» (una sola sección, la 901). Ningún escenario copia los conteos ni el coordinador del
# adjunto de la Coordinación.
#
# Vocabulario de los pasos.
# - La base y los pasos de «La coordinación descarga el R-18 de 999001» son los de r18_plantilla.feature. Cada escenario que
#   descarga parte de un curso con todos sus R-17 completos (abet_carga/r17.py:277) y, si tiene varias secciones, con el
#   análisis del curso declarado. Cuando un escenario no dice otra cosa, el conjunto de reglas de las secciones tiene
#   NIVEL_ESPERADO 3 y META_LOGRO 80, así que los niveles 3 y 4 son los que logran.
# - «La coordinación pide el R-18 de 999001» es la misma petición leída como respuesta HTTP, sin abrir el libro. Se usa en
#   los escenarios que esperan un 409 o un 422.
# - Una cuenta COORDINADOR sin más datos es coordinacion.curso@example.invalid, con fila de asignatura para 999001 y 999002.
# - Las cifras salen de cifras_del_curso() (abet_carga/resultados.py:148, la consulta del curso, y :137, la de cada sección),
#   la misma función que usa GET /api/resumen-curso (app/rutas/resumen_curso.py:90), y el total del curso suma alumnos y no
#   promedia porcentajes. El logro de una sección es el de la E24 de su R-17 (abet_carga/r17.py:676, formato «0.0%»).
# - Un porcentaje se escribe como fracción con el formato de la plantilla (0.0% en las secciones y en III_y_IV, 0.00% en la
#   fila del porcentaje de cada PI, 0% en la meta). Todo valor se escribe como valor y nunca como fórmula (BR-R17-04,
#   specs/features/r17/r17.spec.md:69).
# - Las coordenadas con seis PI y con un solo PI son decisión de diseño de esta spec (notas_spec022/decisiones_lider.md,
#   cambios 5, 6 y 10), calculadas sobre las del adjunto. La sección I pasa de las filas 19 y 20 a las filas 19 a 24, el
#   título II de B22 a B26 y cada bloque de 49 filas (título, encabezado, 44 filas de sección, total y dos filas libres) se
#   desplaza 4 filas, y el bloque k empieza en la fila 28 más 49 por k.
# - Los textos de error entre comillas son propuestas y pasan por specs/020-textos-sin-ia/textos.md antes de construirse.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: Hojas oficiales del R-18
  Como coordinación del curso, quiero la cabecera, las cifras por sección, la meta y los cuadros de causas y acciones en las
  dos hojas oficiales, para entregar a la Coordinación el R-18 en su formato y con las cifras del sistema.

  Antecedentes:
    Dado que la cuenta "coordinacion.curso@example.invalid" es COORDINADOR con fila de asignatura para 999001 y 999002 en 2026-2
    Y que la carrera AMB se llama "Ingeniería Ambiental"
    Y que 999001 se llama "Curso de prueba de varias secciones" y 999002 se llama "Curso de prueba de una sección"
    Y que el plan de 999001 describe el PI 5.1 como "Diseña un experimento y analiza sus resultados.", con el instrumento "Informe de laboratorio" y la descripción del instrumento "Informe final calificado con una rúbrica de cinco criterios."

  # ---------------------------------------------------------------------------------------------------------------
  # US-270 · Cabecera y secciones I y II con valores
  # ---------------------------------------------------------------------------------------------------------------

  # El adjunto guarda el código de la asignatura como número, y el generador lo guarda como texto, como D8 del R-17
  # (abet_carga/r17.py:572), porque un código de cuatro cifras con ceros a la izquierda no sobrevive como número.
  @spec022 @corte1 @US-270
  Escenario: La cabecera lleva la carrera del curso, el código como texto, la asignatura y el periodo
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces B7 de "I_y_II" dice "Carrera de Ingeniería Ambiental"
    Y D11 guarda "999001" como texto
    Y D12 dice "Curso de prueba de varias secciones"
    Y H14 dice "2026-2"
    Y ninguna celda de "I_y_II" dice "Industrial"

  # 16 de 20 = 80,0 %
  # 14 de 20 = 70,0 %
  # 28 de 40 = 70,0 %
  # 16 + 14 + 28 = 58 logrados de 20 + 20 + 40 = 80 calificados, 58 de 80 = 72,5 %. El promedio de los tres porcentajes
  # daría 73,3 %, que el libro no escribe.
  @spec022 @corte1 @US-270
  Escenario: Cada sección ocupa una fila del bloque de su PI y el total suma los alumnos del curso
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con el nivel esperado 3
    Y que la sección 901 tiene 4 calificados en los niveles 1 y 2 y 16 en los niveles 3 y 4
    Y que la sección 902 tiene 6 calificados en los niveles 1 y 2 y 14 en los niveles 3 y 4
    Y que la sección 903 tiene 12 calificados en los niveles 1 y 2 y 28 en los niveles 3 y 4
    Y que las tres secciones tienen su R-17 completo y el análisis del curso declarado
    Y que la sección 903 subió su carga primero y la 901 la última
    Cuando la coordinación descarga el R-18 de 999001
    Entonces F24 de "I_y_II" dice "5.1"
    Y la fila 26 dice 901 en B, 4 en F, 16 en G, 20 en H y 0.8 en I con formato "0.0%"
    Y la fila 27 dice 902 en B, 6 en F, 14 en G, 20 en H y 0.7 en I con formato "0.0%"
    Y la fila 28 dice 903 en B, 12 en F, 28 en G, 40 en H y 0.7 en I con formato "0.0%"
    Y F70 guarda 0.725 con formato "0.00%", porque 58 de los 80 calificados logran
    Y F70 es el porcentaje del PI 5.1 que GET /api/resumen-curso da para 999001 en 2026-2

  # Con el nivel esperado 3, F y G son exactamente los niveles «1 y 2» y «3 y 4» de los rótulos de la plantilla, y I vale G
  # entre H, igual que la E24 del R-17 (notas_spec022/auditoria_critico.md, fila 10).
  @spec022 @corte1 @US-270
  Escenario: El porcentaje de cada sección es el mismo que su R-17 escribe en E24
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 de los conteos anteriores
    Y que las tres secciones tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001 y el R-17 de cada una de sus tres secciones
    Entonces I26, I27 e I28 de "I_y_II" son iguales, una por una, a E24 de "Cursos de Carrera" del R-17 de la 901, la 902 y la 903

  @spec022 @corte1 @US-270
  Escenario: Ninguna celda de las dos hojas es una fórmula y los encabezados de bloque son valores
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces ninguna celda de "I_y_II" ni de "III_y_IV" es de tipo fórmula
    Y F24 de "I_y_II" guarda el texto "5.1" y no "=+B19"
    Y H26 e I26 guardan números y no las fórmulas "=IF(F26+G26=0,\"\",F26+G26)" ni "=IFERROR(G26/H26,\"\")" del adjunto

  # Con el nivel esperado 2 logran los niveles 2, 3 y 4, que son 5 + 7 + 5 = 17 de 20 calificados = 85,0 %. Los rótulos
  # «1 y 2» y «3 y 4» de la plantilla darían 8, 12 y 60,0 %, y el sistema no los usa con ese nivel, así que la Constancia
  # anota el nivel esperado (US-276). Mismo caso que M24 a M26 del R-17 (plantillas/README.md, sección «Bloque II»).
  @spec022 @corte1 @US-270
  Escenario: Con un nivel esperado distinto de 3, F cuenta los que no llegan y G los que llegan
    Dado que 999002 tiene en 2026-2 solo la sección 901, con su R-17 completo, y mide el PI 5.1 con el nivel esperado 2
    Y que la sección 901 tiene 3, 5, 7 y 5 calificados en los niveles 1, 2, 3 y 4
    Cuando la coordinación descarga el R-18 de 999002
    Entonces la fila 26 de "I_y_II" dice 901 en B, 3 en F, 17 en G, 20 en H y 0.85 en I
    Y F70 guarda 0.85
    Y la fila 26 no dice 8 en F ni 12 en G

  # Una cifra nula queda como celda vacía y nunca como 0 (D-73, specs/features/r18/r18.spec.md:54). La plantilla del adjunto
  # hace lo mismo con la fórmula de H26, que da «» si F y G suman 0.
  @spec022 @corte1 @US-270
  Escenario: Una sección sin calificados deja vacíos el total y el porcentaje, no un cero
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con la sección 901 de 4 y 16, la 902 de 6 y 14 y la 903 con 5 estudiantes
    Y que los 5 estudiantes de la 903 están todos SIN_EVIDENCIA en el PI 5.1
    Y que las tres secciones tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la fila 28 de "I_y_II" dice 903 en B, 0 en F y 0 en G
    Y H28 e I28 están vacías, sin "0%" ni "#DIV/0!"
    Y F70 guarda 0.75, porque 30 de los 40 calificados logran
    # 16 + 14 = 30 logrados de 20 + 20 = 40 calificados = 75,0 %, y los 5 SIN_EVIDENCIA no cuentan.

  # Corrección del PR 129 (D5). 4 + 14 = 18 calificados, y los 2 SIN_EVIDENCIA no cuentan, así que H dice 18 y no los 20 alumnos de
  # la sección. Es la fórmula del adjunto, H = F + G, y la E24 de su R-17 da 14 de 18 = 77,8 %, con el porcentaje redondeado a un decimal. Los escenarios anteriores o no traen
  # ningún SIN_EVIDENCIA o los traen todos, y en los dos casos el total de alumnos y los calificados coinciden.
  @spec022 @corte1 @US-270
  Escenario: Una sección con calificados y con alumnos SIN_EVIDENCIA suma solo a los calificados en H
    Dado que 999002 tiene en 2026-2 solo la sección 901, con su R-17 completo, y mide el PI 5.1 con 4 calificados en los niveles 1 y 2, 14 en los niveles 3 y 4 y 2 SIN_EVIDENCIA
    Cuando la coordinación descarga el R-18 de 999002 y el R-17 de su única sección
    Entonces la fila 26 de "I_y_II" dice 901 en B, 4 en F, 14 en G y 18 en H
    Y I26 guarda 0.778, 14 de 18 calificados con un decimal de porcentaje, y es igual a E24 de "Cursos de Carrera" del R-17 de la 901
    Y H26 no cuenta a los 2 estudiantes SIN_EVIDENCIA y no dice 20

  @spec022 @corte1 @US-270
  Escenario: Un PI que ningún alumno califica en todo el curso deja vacío el total de su bloque
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que en el PI 5.2 los estudiantes de las tres secciones están todos SIN_EVIDENCIA
    Cuando la coordinación descarga el R-18 de 999001
    Entonces F73 de "I_y_II" dice "5.2" y las filas 75 a 77 dicen 901, 902 y 903 con 0 en F y 0 en G
    Y H75 a H77 e I75 a I77 están vacías
    Y F119 está vacía, sin "0%" ni "#DIV/0!"
    Y el bloque del PI 5.1 conserva su total en F70

  @spec022 @corte1 @US-270
  Escenario: La sección I trae el PI, su descripción, su instrumento y la descripción del instrumento
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces B19 de "I_y_II" dice "5.1"
    Y C19 dice "Diseña un experimento y analiza sus resultados."
    Y E19 dice "Informe de laboratorio"
    Y G19 dice "Informe final calificado con una rúbrica de cinco criterios."

  @spec022 @corte1 @US-270
  Escenario: Un PI sin descripción del instrumento deja vacía la celda de la descripción
    Dado que el plan de 999001 deja sin descripción del instrumento el PI 5.1, que sigue con el instrumento "Informe de laboratorio"
    Y que 999001 tiene en 2026-2 las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces E19 de "I_y_II" dice "Informe de laboratorio"
    Y G19 está vacía y no dice "None" ni "Sin descripción"

  # abet_carga/celdas.py:22 lista los cuatro signos y :27-35 escribe el texto como texto con el prefijo de comilla.
  @spec022 @corte1 @US-270
  Esquema del escenario: Una descripción que empieza por un signo de fórmula sale como texto
    Dado que la descripción del instrumento del PI 5.1 de 999001 es "<signo>SUMA(A1:A9) criterios de la rúbrica"
    Y que 999001 tiene en 2026-2 las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces G19 de "I_y_II" tiene el tipo de dato texto y el mismo texto
    Y openpyxl no la lee como fórmula

    Ejemplos:
      | signo |
      | =     |
      | +     |
      | -     |
      | @     |

  # 16 de 20 = 80,0 % en cada una de las 44 secciones, y 44 por 16 = 704 logrados de 44 por 20 = 880 calificados = 80,0 %.
  @spec022 @corte1 @US-270
  Escenario: Un curso de 44 secciones llena las filas del bloque sin insertar ninguna
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con 44 secciones, de la 901 a la 944
    Y que cada sección tiene 4 calificados en los niveles 1 y 2 y 16 en los niveles 3 y 4
    Y que las 44 secciones tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces las secciones van de la fila 26 a la 69 de "I_y_II", con 901 en B26 y 944 en B69
    Y B70 dice "Porcentaje de cumplimiento del indicador de desempeño (PI)" y F70 guarda 0.8 con formato "0.00%"

  # La ampliación de los bloques de la plantilla pasa a después (J-175). Con 45 secciones el generador no trunca el libro.
  @spec022 @corte1 @US-270
  Escenario: Un curso de 45 secciones no recibe un libro truncado
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con 45 secciones, de la 901 a la 945
    Y que las 45 secciones tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación pide el R-18 de 999001
    Entonces la respuesta es 422 con el detail "El curso tiene 45 secciones y el R-18 admite hasta 44." (propuesta)
    Y la respuesta no es un archivo .xlsx y no trae Content-Disposition

  # ---------------------------------------------------------------------------------------------------------------
  # US-271 · Hasta seis PI en el libro
  # ---------------------------------------------------------------------------------------------------------------

  # Cada sección trae 20 calificados. Conteos de los niveles 1 y 2 y 3 y 4 en la 901 y en la 902, y el logro del curso.
  #   4.1 · 4 y 16, 4 y 16 · 32 de 40 = 80,0 %
  #   4.2 · 2 y 18, 4 y 16 · 34 de 40 = 85,0 %
  #   4.3 · 6 y 14, 4 y 16 · 30 de 40 = 75,0 %
  #   5.1 · 2 y 18, 2 y 18 · 36 de 40 = 90,0 %
  #   5.2 · 8 y 12, 4 y 16 · 28 de 40 = 70,0 %
  #   5.3 · 10 y 10, 6 y 14 · 24 de 40 = 60,0 %
  # Los PI salen en el orden de SO y PI de abet_carga/resultados.py:130.
  @spec022 @corte1 @US-271
  Escenario: Un curso de seis PI ocupa seis filas en I y en III y seis bloques en II
    Dado que 999001 mide los PI 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3 en 2026-2 con las secciones 901 y 902 completas y el análisis del curso declarado
    Y que el PI 4.1 tiene 4 y 16 en la 901 y 4 y 16 en la 902
    Y que el PI 4.2 tiene 2 y 18 en la 901 y 4 y 16 en la 902
    Y que el PI 4.3 tiene 6 y 14 en la 901 y 4 y 16 en la 902
    Y que el PI 5.1 tiene 2 y 18 en la 901 y 2 y 18 en la 902
    Y que el PI 5.2 tiene 8 y 12 en la 901 y 4 y 16 en la 902
    Y que el PI 5.3 tiene 10 y 10 en la 901 y 6 y 14 en la 902
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la sección I de "I_y_II" ocupa las filas 19 a 24, con 4.1 en B19 y 5.3 en B24, y el título II está en B26
    Y los seis bloques de la sección II empiezan en las filas 28, 77, 126, 175, 224 y 273, y F28 dice "4.1" y F273 dice "5.3"
    Y la 901 está en B30 y la 902 en B31 del primer bloque, y en B275 y B276 del último
    Y las filas del porcentaje de cada PI son la 74, la 123, la 172, la 221, la 270 y la 319
    Y F74 guarda 0.8, F123 guarda 0.85, F172 guarda 0.75, F221 guarda 0.9, F270 guarda 0.7 y F319 guarda 0.6
    Y cada fila de sección conserva B:E combinadas, como la fila 26 de la plantilla
    Y "III_y_IV" lleva los seis PI en las filas 7 a 12, con 4.1 en B7 y 5.3 en B12, y F12 guarda 0.6
    Y el área de impresión de "I_y_II" llega hasta la fila 319 y la de "III_y_IV" hasta la fila 34

  # Las filas ocultas quedan vacías y con el formato de la plantilla, como las de la sección I del R-17 que su carga no usa
  # (abet_carga/r17.py:681-682). El área de impresión del adjunto, A1:J59 y B1:J20, deja fuera el total del primer bloque
  # (notas_spec022/lector_plantilla.md, sección 3), así que el libro la recalcula.
  @spec022 @corte1 @US-271
  Escenario: Un curso de un PI oculta la segunda fila de cada hoja y el segundo bloque
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la fila 20 de "I_y_II" y las filas 73 a 119 están ocultas
    Y la fila 8 de "III_y_IV" está oculta
    Y ninguna celda de las filas ocultas trae un valor
    Y las filas 29 a 69 de "I_y_II" quedan vacías y con el formato de la plantilla, porque tres secciones ocupan las filas 26 a 28
    Y el área de impresión de "I_y_II" llega hasta la fila 70 y la de "III_y_IV" hasta la fila 20

  @spec022 @corte1 @US-271
  Escenario: Un curso de dos PI conserva la geometría de la plantilla
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces ninguna fila de "I_y_II" ni de "III_y_IV" está oculta
    Y el título II sigue en B22 y los bloques empiezan en las filas 24 y 73, con totales en F70 y F119
    Y el área de impresión de "I_y_II" llega hasta la fila 119

  # Revisión del 2026-12-10, hallazgos de impresión y de vista. El adjunto trae «ajustar a una página» (fitToPage) sin fitToHeight, y
  # Excel toma 1 por omisión, así que un área de 319 filas se encogía a una sola hoja A4 y no se leía. El libro la ajusta al ancho y
  # deja el alto libre (fitToHeight 0). La vista de I_y_II venía guardada en B64, en medio del primer bloque, y el libro abre en A1.
  @spec022 @corte1 @US-271
  Escenario: Las dos hojas se imprimen a todo el ancho de la página en las hojas que haga falta y abren en la primera celda
    Dado que 999001 mide los PI 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3 en 2026-2 con las secciones 901 y 902 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces "I_y_II" y "III_y_IV" se ajustan a una página de ancho y a las de alto que hagan falta
    Y "I_y_II" y "III_y_IV" abren con su primera celda a la vista, en A1

  # Revisión del 2026-12-10. El plan de medición se guarda por carrera, y las secciones de las cargas son de una sola carrera
  # (409 de varias carreras en otro caso), así que el libro lleva los PI del plan de esa carrera. Los PI de otra carrera del mismo
  # curso (abet.plan_medicion, uq_plan_medicion) no entran: saldrían con el código solo, sin descripción ni instrumento.
  @spec022 @corte1 @US-271
  Escenario: El plan de otra carrera no suma PI sin descripción al libro
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que el plan de 999001 en 2026-2 trae además los PI 1.1 y 2.1 de la carrera IND, sin cargas de esa carrera
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la sección I de "I_y_II" lleva solo los PI 5.1 en B19 y 5.2 en B20, y los bloques empiezan en las filas 24 y 73
    Y "III_y_IV" lleva solo los PI 5.1 en B7 y 5.2 en B8
    Y ninguna hoja menciona los PI 1.1 ni 2.1

  # Revisión del 2026-12-10. Un curso de siete PI no se alcanza con datos. Cada carga cuenta como PI suyos todos los del plan de su
  # carrera (abet.v_r17_por_pi trae una fila por PI del plan, abet_carga/r17.py:215), así que con un plan de siete PI cada sección
  # queda en SUPERA_PLANTILLA y el 409 de R-17 pendientes llega antes (escenario siguiente). El 422 es la guarda que AD-351 deja en la
  # ruta 22 por si el plan que lee el sistema trae más de seis PI, y este escenario fuerza esa lectura sin tocar r17.py.
  @spec022 @corte1 @US-271
  Escenario: Si el plan que lee el sistema trae siete PI la ruta 22 responde 422 y no entrega un libro truncado
    Dado que 999001 mide los PI 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3 en 2026-2 con las secciones 901 y 902 completas y el análisis del curso declarado
    Y que la lectura del plan del curso trae además el PI 6.1
    Cuando la coordinación pide el R-18 de 999001
    Entonces la respuesta es 422 con el detail "El curso mide 7 PI y el R-18 admite hasta 6." (propuesta)
    Y la respuesta no es un archivo .xlsx y no trae Content-Disposition

  # El texto del 409 es el de US-267 (notas_spec022/candidatas_d.md, C-291), propuesta que pasa por textos.md.
  @spec022 @corte1 @US-271
  Escenario: Un plan de siete PI deja el R-17 de cada sección pendiente y no se entrega el libro
    Dado que el plan de 999001 en 2026-2 tiene los PI 4.1, 4.2, 4.3, 5.1, 5.2, 5.3 y 6.1
    Y que las secciones 901 y 902 tienen una carga PUBLICADA y su declaración completa
    Y que el análisis del curso está declarado
    Cuando la coordinación pide el R-18 de 999001
    Entonces la respuesta es 409 con el detail "Faltan R-17 del curso en el periodo (completos 0 de 2). El R-18 se arma cuando todos están completos." (propuesta)
    Y la respuesta no es un archivo .xlsx
    Y la respuesta no es un 422

  # ---------------------------------------------------------------------------------------------------------------
  # US-272 · Sección III con la meta, el plan de acción literal y un renglón por PI en los cuadros A y B
  # ---------------------------------------------------------------------------------------------------------------

  # Cifras de los dos PI en las tres secciones de 999001.
  #   5.1 · 901 con 4 y 16, 902 con 6 y 14, 903 con 12 y 28 · 58 de 80 = 72,5 %
  #   5.2 · 901 con 2 y 18, 902 con 4 y 16, 903 con 6 y 34 · 68 de 80 = 85,0 %
  # Con la meta en 70, el 72,5 % la supera aunque no llegue al 80 % de la fórmula del adjunto (F7>=80%), y el plan de
  # acción usa el mismo predicado que el tipo de cada PI, resultados.en_meta() (abet_carga/resultados.py:57), como el R-17
  # (abet_carga/r17.py:685-690).
  @spec022 @corte1 @US-272
  Escenario: Con una meta de 70 % el plan de acción felicita y los valores no son fórmulas
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que el conjunto de reglas de las tres secciones tiene META_LOGRO 70
    Y que el PI 5.1 logra 58 de 80 calificados y el PI 5.2 logra 68 de 80
    Cuando la coordinación descarga el R-18 de 999001
    Entonces B7 de "III_y_IV" dice "5.1", C7 dice la descripción del PI, D7 el instrumento y E7 la descripción del instrumento
    Y F7 guarda 0.725 con formato "0.0%" y G7 guarda 0.7 con formato "0%"
    Y H7 dice "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."
    Y B8 dice "5.2", F8 guarda 0.85 con formato "0.0%" y G8 guarda 0.7
    Y H8 dice "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."
    Y ninguna celda de "III_y_IV" dice "inicie el proceso de mejora"

  # D-112. El texto de «no logrado» es el literal del adjunto, con la lista de talleres, y enmienda D-79 de la spec 017
  # (abet_carga/r18.py:77-82 lo recortaba antes de «Taller Alumnos»).
  @spec022 @corte1 @US-272
  Escenario: Con una meta de 80 % el PI que no la alcanza trae el texto completo de la plantilla
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que el conjunto de reglas de las tres secciones tiene META_LOGRO 80
    Y que el PI 5.1 logra 58 de 80 calificados y el PI 5.2 logra 68 de 80
    Cuando la coordinación descarga el R-18 de 999001
    Entonces G7 de "III_y_IV" guarda 0.8 con formato "0%"
    Y H7 dice "El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar, inicie el proceso de mejora: Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura"
    Y H8 dice "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."

  # 16 + 16 + 32 = 64 logrados de 20 + 20 + 40 = 80 calificados = 80,0 %, justo la meta, y en_meta() usa «mayor o igual».
  @spec022 @corte1 @US-272
  Escenario: Un logro igual a la meta felicita
    Dado que 999001 mide solo el PI 5.3 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que el conjunto de reglas tiene META_LOGRO 80
    Y que el PI 5.3 tiene 4 y 16 en la 901, 4 y 16 en la 902 y 8 y 32 en la 903
    Cuando la coordinación descarga el R-18 de 999001
    Entonces F7 de "III_y_IV" guarda 0.8 y G7 guarda 0.8
    Y H7 dice "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."

  # Corrección del PR 129 (D10). META_LOGRO admite decimales, y la vista los redondea a uno (meta_logro_pct). Con el formato «0%» una
  # meta de 72,5 % se leería 73 %, junto a un logro de 72,5 % y a «Logró alcanzar». G lleva «0%» si la meta es entera y «0.0%» si
  # no. 58 de 80 = 72,5 %, justo la meta, y en_meta() usa «mayor o igual».
  @spec022 @corte1 @US-272
  Escenario: Una meta con decimales se muestra con su decimal y no se redondea junto a un logro que la alcanza
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que el conjunto de reglas tiene META_LOGRO 72,5, que la base guarda como 0,725
    Y que el PI 5.1 logra 58 de 80 calificados
    Cuando la coordinación descarga el R-18 de 999001
    Entonces F7 de "III_y_IV" guarda 0.725 con formato "0.0%" y G7 guarda 0.725 con formato "0.0%"
    Y H7 dice "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."

  # D-112. La instrucción de B10 se copia literal aunque la meta sea otra, y se le avisa a la carrera fuera del libro.
  @spec022 @corte1 @US-272
  Escenario: La instrucción de los cuadros se copia literal aunque la meta sea 70 %
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que el conjunto de reglas tiene META_LOGRO 70
    Cuando la coordinación descarga el R-18 de 999001
    Entonces B10 de "III_y_IV" dice "Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; de superarse, llene solo el segundo (B)."
    Y el rótulo del cuadro A empieza con "A. Identifique las causas principales que pudieron influir en no alcanzar el indicador"
    Y el rótulo del cuadro B dice "B. Proponga acciones concretas que permitan superar las causas identificadas y/o mejorar el resultado del indicador"

  # El tipo del renglón sale del curso y se dice con el rótulo de r17.componer_recuadros(), «PI 5.1 · Oportunidad de mejora»
  # (abet_carga/r17.py:591-612). El renglón de cada PI es una fila combinada de B a J, en vez del texto único de tres filas
  # del R-17, porque una fila de 147,5 caracteres de ancho no alcanza para seis PI (notas_spec022/auditoria_critico.md,
  # fila 11). Con dos PI, el cuadro A ocupa las filas 13 y 14, el rótulo B pasa a B16, el cuadro B ocupa las filas 17 y 18 y
  # la firma pasa de F19 a F21.
  @spec022 @corte1 @US-272
  Escenario: Los cuadros A y B llevan un renglón por PI, con su tipo y su texto debajo
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 con las secciones 901, 902 y 903 completas y el conjunto de reglas con META_LOGRO 80
    Y que el análisis del curso declara para el PI 5.1 la causa "La práctica guiada ocupó pocas sesiones." y la acción "Agregar dos sesiones de práctica guiada antes del informe."
    Y que declara para el PI 5.2 la causa "Las rúbricas se compartieron antes del primer informe." y la acción "Mantener las rúbricas publicadas desde la primera semana."
    Cuando la coordinación descarga el R-18 de 999001
    Entonces B13 de "III_y_IV", combinada de B a J, dice "PI 5.1 · Oportunidad de mejora" y debajo "La práctica guiada ocupó pocas sesiones."
    Y B14, combinada de B a J, dice "PI 5.2 · Buena práctica" y debajo "Las rúbricas se compartieron antes del primer informe."
    Y B16 es el rótulo del cuadro B, y B17 y B18, combinadas de B a J, dicen "PI 5.1 · Oportunidad de mejora" y "PI 5.2 · Buena práctica", cada una con su acción debajo
    Y las cuatro celdas tienen ajuste de texto y alineación arriba
    Y F21 conserva "Firma del Coordinador de Asignatura" sin firma ni imagen
    Y el área de impresión de "III_y_IV" llega hasta la fila 22

  # Aviso para la construcción. alto_de_fila_final() resta 30 puntos, las dos primeras filas de los recuadros de tres filas
  # del R-17 (abet_carga/r17.py:624-626), y con un renglón por fila ese descuento recortaría el texto. El esperado de este
  # escenario se calcula a mano, a 15 puntos por línea (r17.ALTO_DE_LINEA, abet_carga/r17.py:146), y no con esa función.
  # El ancho de B a J es de unos 147,5 caracteres y lineas_del_recuadro() usa el 90 % (abet_carga/r17.py:615-622), así que
  # caben 132 por línea. Un campo de 800 caracteres, el tope de app/rutas/mejora.py:79, ocupa 7 líneas, y con
  # la línea del rótulo del PI son 8, es decir 8 por 15 = 120 puntos. Ningún alto pasa de 409, el tope de Excel
  # (abet_carga/r17.py:147).
  @spec022 @corte1 @US-272
  Escenario: Seis PI con 800 caracteres por campo caben en sus renglones sin pasar de 409 puntos
    Dado que 999001 mide los PI 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3 en 2026-2 con las secciones 901 y 902 completas y el conjunto de reglas con META_LOGRO 80
    Y que el análisis del curso declara en cada PI una causa y una acción de exactamente 800 caracteres
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el cuadro A tiene seis renglones combinados de B a J y el cuadro B otros seis
    Y cada uno de los 12 renglones trae el rótulo de su PI y los 800 caracteres completos, sin cortar
    Y cada uno de los 12 renglones mide 120 puntos de alto
    Y ningún alto de fila de "III_y_IV" pasa de 409 puntos
    Y F33 conserva "Firma del Coordinador de Asignatura" y el área de impresión llega hasta la fila 34

  # Decisión 4 de notas_spec022/decisiones_lider.md. Un PI sin calificados en el curso no lleva fila en el análisis.
  @spec022 @corte1 @US-272
  Escenario: Un PI sin calificados no recibe renglón en los cuadros ni cifra en el plan de acción
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Y que en el PI 5.2 los estudiantes de las tres secciones están todos SIN_EVIDENCIA
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el cuadro A trae un solo renglón, el del PI 5.1, y el cuadro B trae un solo renglón, el del PI 5.1
    Y ningún renglón de los cuadros dice "PI 5.2"
    Y F8 y H8 de "III_y_IV" están vacías
    Y H8 no dice "¡Felicidades!" ni "El indicador aún no alcanza"

  # Con una sola sección, el R-18 se completa con la declaración vigente de su R-17 (J-172), y el renglón dice lo mismo que
  # el recuadro de causas del R-17 de esa carga, que arma r17.componer_recuadros().
  # 9 de 12 = 75,0 %, debajo de la meta de 80 %.
  @spec022 @corte1 @US-272
  Escenario: Un curso de una sección copia en los cuadros lo que declaró el profesor en su R-17
    Dado que 999002 tiene en 2026-2 solo la sección 901, con 3 calificados en los niveles 1 y 2 y 9 en los niveles 3 y 4, y META_LOGRO 80
    Y que su R-17 declara para el PI 5.1 la causa "Dos entregas coincidieron con el cierre del ciclo." y la acción "Mover la segunda entrega una semana antes."
    Cuando la coordinación descarga el R-18 de 999002
    Entonces B13 de "III_y_IV" dice "PI 5.1 · Oportunidad de mejora" y debajo "Dos entregas coincidieron con el cierre del ciclo."
    Y B16 dice "PI 5.1 · Oportunidad de mejora" y debajo "Mover la segunda entrega una semana antes."
    Y esos dos textos son los del PI 5.1 en los recuadros B29 y B34 del R-17 de esa carga
    Y la hoja "III_y_IV" no trae ningún rótulo de borrador ni de propuesta

  # Los textos de las secciones aparecen en la hoja «Resumen por categorías» (US-275) y no en los cuadros.
  @spec022 @corte1 @US-272
  Escenario: Los cuadros llevan el análisis del curso y no los textos de las secciones
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y META_LOGRO 80
    Y que la 901 declara en su R-17 la causa "Texto de la sección 901 que no va a los cuadros."
    Y que el análisis del curso declara la causa "Las tres secciones dedicaron poco tiempo a la práctica." y la acción "Coordinar una sesión de práctica común."
    Cuando la coordinación descarga el R-18 de 999001
    Entonces B13 de "III_y_IV" dice "PI 5.1 · Oportunidad de mejora" y debajo "Las tres secciones dedicaron poco tiempo a la práctica."
    Y ninguna celda de "III_y_IV" dice "Texto de la sección 901 que no va a los cuadros."

  # 58 de 80 = 72,5 %, debajo de la meta de 80 %. La 901 declaró «Buena práctica» porque 16 de 20 = 80,0 % llega a la meta,
  # pero el tipo del PI en el análisis del curso sale del logro del curso, con en_meta() (abet_carga/resultados.py:57), y no
  # de las secciones. No usa el corte rojo, que cifras_del_curso() no trae.
  @spec022 @corte1 @US-272
  Escenario: El tipo del renglón sale del logro del curso y no del tipo que declaró una sección
    Dado que 999001 mide solo el PI 5.1 en 2026-2 con META_LOGRO 80 y el PI 5.1 con 58 de 80 calificados logrados
    Y que la sección 901 declaró su R-17 como "Buena práctica", porque 16 de 20 llegan a la meta
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el renglón del PI 5.1 en el cuadro A y en el cuadro B empieza con "PI 5.1 · Oportunidad de mejora"
    Y ningún renglón de los cuadros dice "Buena práctica"
