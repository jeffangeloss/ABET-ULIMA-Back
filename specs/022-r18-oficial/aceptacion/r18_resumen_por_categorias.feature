# language: es
#
# Escenarios de aceptación de US-275 de la spec 022-r18-oficial (épica EP-22, propuesta). Después de las dos hojas oficiales,
# el libro del R-18 trae la hoja «Resumen por categorías», que cuenta por indicador de desempeño (performance indicator, PI)
# las causas y las acciones que declaró cada sección en su R-17, según las cuatro categorías de Claudia, y lista cada texto
# con su sección. Es lo que pidió Jefferson el 2026-12-10, «una hoja con el resumen por las categorías de Claudia», y
# reemplaza a la hoja «Síntesis por PI» del R-18 propuesto de la spec 017. Las reglas de los conteos y de los textos siguen
# vivas (BR-R18-12 y BR-R18-14, specs/features/r18/r18.spec.md:110 y :122). Los conteos cuentan solo lo que declararon las
# secciones.
#
# Enmienda del 2026-12-11 (J-173, K5). Este encabezado decía «El análisis del curso no se clasifica (J-173), así que la hoja cuenta
# solo lo que declararon las secciones». Jefferson pidió el 2026-12-11: «la petición era que se genere en base a la nueva plantilla que
# nos pasó la profesora claudia, nos faltaba además poder escribir y ver en base a los comentarios de los profesores del curso, y cómo
# coordinador del curso, este ya podría simplemente comentar de forma más macro, pero con la misma especificación que lo hizo el
# profesor.» Por eso el análisis del curso lleva categorías, y en un curso de varias secciones cada bloque de PI lista, después de las
# filas de las secciones, dos filas del análisis del curso (causa y acción) con «Curso» en la columna Sección, su tipo, su campo, sus
# categorías y su texto. La tabla de conteo sigue contando solo lo que declaró cada sección (BR-R18-12), porque el análisis del curso
# sintetiza esas mismas secciones y sumarlo las contaría dos veces. En un curso de una sección no hay filas «Curso», porque su
# análisis es el R-17 de esa sección, que ya está listado. Las hojas I_y_II y III_y_IV no cambian, porque la plantilla de Claudia no
# trae celdas de categoría. Los pasos que cuentan «filas de texto» cuentan las filas de las secciones, y las filas «Curso» tienen sus
# propios escenarios. La historia no se borra.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, estudiantes del rango 99000001
# a 99000099, periodo 2026-2, carrera AMB (Ingeniería Ambiental) y los cursos 999001 «Curso de prueba de varias secciones» (secciones 901 a
# 903) y 999002 «Curso de prueba de una sección» (una sola sección, la 901).
#
# Vocabulario de los pasos.
# - La base, la cuenta coordinacion.curso@example.invalid y los pasos «La coordinación descarga el R-18 de 999001» son los de
#   r18_hojas_oficiales.feature. El libro se lee con openpyxl. META_LOGRO es 80 y NIVEL_ESPERADO es 3 en todo el archivo.
# - Cifras de 999001 en el PI 5.1. La 901 logra 16 de 20 = 80,0 %, la 902 logra 14 de 20 = 70,0 % y la 903 logra 28 de 40 =
#   70,0 %. Con la meta en 80, la 901 declara «Buena práctica» y la 902 y la 903 declaran «Oportunidad de mejora», porque
#   el tipo de cada sección sale del semáforo de su carga (abet_carga/resultados.py:101).
# - Declaraciones de los R-17 en el PI 5.1, con las categorías en el orden del catálogo (abet_carga/categorias.py:28-43).
#     901 · Buena práctica · causa «La rúbrica se compartió con tiempo.» [METODOLOGIA] · acción «Mantener la rúbrica y
#           ampliar el tema de muestreo.» [CONTENIDO, METODOLOGIA]
#     902 · Oportunidad de mejora · causa «La entrega coincidió con la semana de parciales.» [ALUMNOS] · acción «Agregar una
#           sesión de práctica guiada.» [METODOLOGIA]
#     903 · Oportunidad de mejora · causa «El tema de muestreo se vio tarde y pocos asistieron a la práctica.» [CONTENIDO,
#           ALUMNOS] · acción «Adelantar el tema de muestreo dos semanas.» [CONTENIDO]
# - El cuadro de conteos de cada bloque se llama «Conteo por categoría del PI {pi}» (abet_carga/r18.py:524). Tiene cuatro
#   filas, «Oportunidad de mejora · Causas», «Oportunidad de mejora · Acciones», «Buena práctica · Causas» y «Buena
#   práctica · Acciones», y las columnas Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y
#   «Textos», en el orden del catálogo (abet_carga/r18.py:102-106). «Textos» cuenta cada texto una vez, y un texto con varias
#   categorías cuenta una vez en cada una (J-118).
# - Los textos de cada bloque van una fila por texto, con las columnas Sección, Tipo, Campo, Categorías y Texto, ordenadas
#   por tipo, campo y sección, y las categorías de un texto se unen con «; » en el orden del catálogo, o dicen «Sin
#   clasificar» si no tiene ninguna (abet_carga/r18.py:325-329).
# - Una declaración anterior a V1_17 guarda las dos listas de categorías vacías, la única forma que admite
#   ck_mejora_declaracion_pi_clasificacion junto a las dos llenas (db/migration/V1_17__clasificacion_de_causas_y_acciones.sql:55).
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: Hoja «Resumen por categorías» del R-18
  Como coordinación del curso, quiero los conteos por categoría y los textos que declaró cada sección, por PI,
  para sustentar el análisis del curso sin abrir cada R-17.

  Antecedentes:
    Dado que la cuenta "coordinacion.curso@example.invalid" es COORDINADOR con fila de asignatura para 999001 y 999002 en 2026-2
    Y que 999001 mide solo el PI 5.1 en 2026-2 con las secciones 901, 902 y 903 completas y el análisis del curso declarado después de la última declaración de las secciones
    Y que las declaraciones vigentes de los R-17 de las tres secciones son las del vocabulario

  @spec022 @corte1 @US-275
  Escenario: La hoja va tercera, después de las dos hojas oficiales, y el libro no trae las hojas del R-18 propuesto
    Cuando la coordinación descarga el R-18 de 999001
    Entonces las hojas son "I_y_II", "III_y_IV", "Resumen por categorías" y "Constancia", en ese orden
    Y el libro no trae "Curso", "Indicadores del curso", "Por sección", "Acciones de mejora", "Síntesis por PI" ni "Información por asignatura "

  # Oportunidad de mejora · Causas, 902 [ALUMNOS] y 903 [CONTENIDO, ALUMNOS], da Contenido 1 y Alumnos 2.
  # Oportunidad de mejora · Acciones, 902 [METODOLOGIA] y 903 [CONTENIDO], da Contenido 1 y Metodología 1.
  # Buena práctica · Causas, 901 [METODOLOGIA], da Metodología 1.
  # Buena práctica · Acciones, 901 [CONTENIDO, METODOLOGIA], da Contenido 1 y Metodología 1.
  @spec022 @corte1 @US-275
  Escenario: El conteo separa oportunidades y buenas prácticas, causas y acciones
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el cuadro "Conteo por categoría del PI 5.1" de "Resumen por categorías" trae, en las columnas Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos»
    Y la fila «Oportunidad de mejora · Causas» dice 1, 0, 2, 0, 0 y 2
    Y la fila «Oportunidad de mejora · Acciones» dice 1, 1, 0, 0, 0 y 2
    Y la fila «Buena práctica · Causas» dice 0, 1, 0, 0, 0 y 1
    Y la fila «Buena práctica · Acciones» dice 1, 1, 0, 0, 0 y 1

  # La causa de la 903 tiene dos categorías, así que cuenta en Contenido y en Alumnos, y «Textos» la cuenta una vez.
  # Alumnos 2 más Contenido 1 son 3 marcas de categoría para 2 textos.
  @spec022 @corte1 @US-275
  Escenario: Un texto con varias categorías cuenta una vez en cada una y una vez en «Textos»
    Cuando la coordinación descarga el R-18 de 999001
    Entonces en la fila «Oportunidad de mejora · Causas» del PI 5.1, la suma de Contenido, Metodología, Alumnos y Articulación curricular es 3 y «Textos» es 2
    Y la nota junto al cuadro dice "Un texto con varias categorías cuenta una vez en cada una de ellas y una sola vez en «Textos», así que la suma por categoría puede superar el número de textos."

  @spec022 @corte1 @US-275
  Escenario: Las columnas de categorías siguen el orden del catálogo
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la cabecera del cuadro de conteos del PI 5.1 trae en este orden Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos»

  @spec022 @corte1 @US-275
  Escenario: Cada texto ocupa una fila con su sección, su tipo, su campo y sus categorías
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el bloque del PI 5.1 trae 6 filas de texto de las secciones, tres causas y tres acciones
    Y la causa de la 903 dice Sección 903, Tipo «Oportunidad de mejora», Campo «Causa», Categorías «Contenido; Alumnos» y el texto «El tema de muestreo se vio tarde y pocos asistieron a la práctica.»
    Y la acción de la 901 dice Sección 901, Tipo «Buena práctica», Campo «Acción», Categorías «Contenido; Metodología» y el texto «Mantener la rúbrica y ampliar el tema de muestreo.»
    Y un texto con dos categorías aparece en una sola fila

  # Corrección del PR 129 (D4). La columna Texto de esta hoja mide 70 de ancho, 63 caracteres por línea, y la del R-17 mide 187. Un
  # texto que cabe en el R-17 puede pasar de los 409 puntos que Excel admite en una fila de esta hoja, y Excel corta el final sin
  # aviso. Esos textos ya están declarados y la hoja no los rechaza. El texto sigue en filas seguidas, partido en sus saltos de línea,
  # con 27 líneas o menos en cada una (27 por 15 son 405 puntos). Las filas de continuación repiten Sección, Tipo, Campo y
  # Categorías, y el conteo cuenta textos y no filas.
  @spec022 @corte1 @US-275
  Esquema del escenario: Un texto de muchas líneas ocupa filas seguidas de 27 líneas o menos y no pierde ninguna
    Dado que la 902 declaró en el PI 5.1 una causa de <viñetas> viñetas de una línea cada una, «- Punto 01», «- Punto 02» y así hasta la última
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la causa de la 902 ocupa filas seguidas del bloque del PI 5.1 con <reparto> líneas
    Y ninguna fila de texto de "Resumen por categorías" mide más de 409 puntos y cada una mide 15 puntos por línea, con 30 como mínimo
    Y las filas de la causa de la 902 repiten Sección 902, Tipo «Oportunidad de mejora», Campo «Causa» y Categorías «Alumnos»
    Y las filas de la causa de la 902, unidas por saltos de línea, dicen el texto completo de la causa
    Y «Textos» del PI 5.1 suma 6, uno por texto y no uno por fila

    Ejemplos:
      | viñetas | reparto    |
      | 27      | 27         |
      | 28      | 27 y 1     |
      | 36      | 27 y 9     |
      | 55      | 27, 27 y 1 |

  # Cada línea cuenta lo que ocupa a 63 caracteres, y el texto se parte solo donde ya hay un salto de línea. 22 viñetas y un
  # párrafo de 539 caracteres, 9 líneas, suman 31 líneas, así que el párrafo pasa entero a la fila siguiente.
  @spec022 @corte1 @US-275
  Escenario: Un párrafo largo no se parte por la mitad y pasa entero a la fila siguiente
    Dado que la 902 declaró en el PI 5.1 una causa de 22 viñetas de una línea cada una y, debajo, un párrafo de 539 caracteres sin saltos de línea
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la causa de la 902 ocupa filas seguidas del bloque del PI 5.1 con 22 y 9 líneas
    Y ninguna fila de texto de "Resumen por categorías" mide más de 409 puntos y cada una mide 15 puntos por línea, con 30 como mínimo
    Y las filas de la causa de la 902, unidas por saltos de línea, dicen el texto completo de la causa
    Y «Textos» del PI 5.1 suma 6, uno por texto y no uno por fila

  @spec022 @corte1 @US-275
  Escenario: Los textos van ordenados por tipo, campo y sección
    Cuando la coordinación descarga el R-18 de 999001
    Entonces las filas del bloque del PI 5.1 van en este orden, Oportunidad de mejora · Causa de la 902, la 903, Oportunidad de mejora · Acción de la 902, la 903, Buena práctica · Causa de la 901 y Buena práctica · Acción de la 901

  # La 902 declaró antes de V1_17, con las dos listas vacías. La causa de la 903 sigue en Contenido y Alumnos.
  # Oportunidad de mejora · Causas pasa a Contenido 1, Alumnos 1, «Sin clasificar» 1 y «Textos» 2.
  # Oportunidad de mejora · Acciones pasa a Contenido 1, «Sin clasificar» 1 y «Textos» 2.
  @spec022 @corte1 @US-275
  Escenario: Una declaración anterior a V1_17 cuenta en «Sin clasificar» de su tipo y de sus dos campos
    Dado que la 902 declaró el PI 5.1 antes de V1_17, con las dos listas de categorías vacías
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la fila «Oportunidad de mejora · Causas» del PI 5.1 dice 1, 0, 1, 0, 1 y 2
    Y la fila «Oportunidad de mejora · Acciones» del PI 5.1 dice 1, 0, 0, 0, 1 y 2
    Y la causa y la acción de la 902 dicen «Sin clasificar» en la columna Categorías

  # Dos PI con las tres secciones declaradas como oportunidad de mejora. En el PI 4.1 las causas son 901 [ALUMNOS], 902
  # [ALUMNOS] y 903 [METODOLOGIA], y las acciones son 901 [METODOLOGIA], 902 [METODOLOGIA] y 903 [CONTENIDO].
  @spec022 @corte1 @US-275
  Escenario: Cada PI con calificados tiene su bloque, en el orden de SO y PI
    Dado que 999001 mide los PI 4.1 y 5.1 en 2026-2 y las tres secciones declaran el PI 4.1 como oportunidad de mejora con esas categorías
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la hoja trae el cuadro "Conteo por categoría del PI 4.1" antes que el de "Conteo por categoría del PI 5.1"
    Y la fila «Oportunidad de mejora · Causas» del PI 4.1 dice 0, 1, 2, 0, 0 y 3
    Y la fila «Oportunidad de mejora · Acciones» del PI 4.1 dice 1, 2, 0, 0, 0 y 3
    Y las dos filas de «Buena práctica» del PI 4.1 dicen 0, 0, 0, 0, 0 y 0

  @spec022 @corte1 @US-275
  Escenario: Un PI que ninguna sección califica no trae textos declarados
    Dado que 999001 mide los PI 5.1 y 5.2 en 2026-2 y en el PI 5.2 los estudiantes de las tres secciones están todos SIN_EVIDENCIA
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el bloque del PI 5.2 dice "Sin textos declarados en este indicador."
    Y su cuadro de conteos trae ceros en las seis columnas de sus cuatro filas

  @spec022 @corte1 @US-275
  Escenario: Entra solo la declaración vigente de cada sección
    Dado que la 901 declaró dos veces el PI 5.1 y la segunda declaración cambia su causa a "La rúbrica se publicó el primer día." con la categoría ALUMNOS
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el bloque del PI 5.1 trae para la 901 la causa "La rúbrica se publicó el primer día." con la categoría «Alumnos»
    Y ninguna celda de la hoja dice "La rúbrica se compartió con tiempo."
    Y la fila «Buena práctica · Causas» del PI 5.1 dice 0, 0, 1, 0, 0 y 1

  @spec022 @corte1 @US-275
  Escenario: Un borrador sin declarar no entra en la hoja
    Dado que la profesora de la 902 guarda un borrador nuevo del PI 5.1 con la causa "Texto del borrador sin declarar."
    Cuando la coordinación descarga el R-18 de 999001
    Entonces ninguna celda de "Resumen por categorías" dice "Texto del borrador sin declarar."
    Y la 902 sigue con su causa declarada "La entrega coincidió con la semana de parciales."

  # Enmienda del 2026-12-11 (J-173, K5). Antes decía «El análisis del curso lo escribe la coordinación sin categorías (J-173), y vive en
  # los cuadros A y B de III_y_IV» y el escenario se llamaba «La hoja no trae el análisis del curso ni le asigna categorías». El
  # análisis del curso ahora se clasifica y sus filas «Curso» no entran en los conteos.
  @spec022 @corte1 @US-275
  Escenario: El análisis del curso no entra en los conteos de las secciones
    Dado que el análisis del curso declara para el PI 5.1 la causa "Las tres secciones dedicaron poco tiempo a la práctica." [ALUMNOS] y la acción "Coordinar una sesión de práctica común." [METODOLOGIA]
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la fila «Oportunidad de mejora · Causas» del PI 5.1 dice 1, 0, 2, 0, 0 y 2
    Y la fila «Oportunidad de mejora · Acciones» del PI 5.1 dice 1, 1, 0, 0, 0 y 2
    Y los conteos del PI 5.1 siguen contando 6 textos, los de las tres secciones

  @spec022 @corte1 @US-275
  Escenario: El análisis del curso va en dos filas «Curso» después de las filas de las secciones, con su tipo y sus categorías
    Dado que el análisis del curso declara para el PI 5.1 la causa "Las tres secciones dedicaron poco tiempo a la práctica." [ALUMNOS, ARTICULACION_CURRICULAR] y la acción "Coordinar una sesión de práctica común." [METODOLOGIA]
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el bloque del PI 5.1 trae, después de las 6 filas de las secciones, dos filas con Sección «Curso», la causa y luego la acción
    Y la causa del curso dice Tipo «Oportunidad de mejora», Campo «Causa», Categorías «Alumnos; Articulación curricular» y el texto «Las tres secciones dedicaron poco tiempo a la práctica.»
    Y la acción del curso dice Tipo «Oportunidad de mejora», Campo «Acción», Categorías «Metodología» y el texto «Coordinar una sesión de práctica común.»

  # Con las listas vacías, que es lo que guarda una declaración del curso anterior a V1_19_1, las filas «Curso» dicen «Sin clasificar».
  @spec022 @corte1 @US-275
  Escenario: Un análisis del curso sin categorías sale como «Sin clasificar» en sus filas «Curso»
    Dado que el análisis del curso se declaró sin categorías
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la causa y la acción del curso del PI 5.1 dicen «Sin clasificar» en la columna Categorías
    Y la fila «Oportunidad de mejora · Causas» del PI 5.1 dice 1, 0, 2, 0, 0 y 2

  # Con una sección, el análisis del curso es la declaración vigente de su R-17 (J-172), y la hoja la muestra igual.
  @spec022 @corte1 @US-275
  Escenario: Un curso de una sección cuenta lo que declaró esa sección
    Dado que 999002 tiene en 2026-2 solo la sección 901, con su R-17 completo y META_LOGRO 80
    Y que su declaración vigente del PI 5.1 es "Oportunidad de mejora" con la causa "Dos entregas coincidieron con el cierre del ciclo." [ALUMNOS] y la acción "Mover la segunda entrega una semana antes." [METODOLOGIA]
    Cuando la coordinación descarga el R-18 de 999002
    Entonces la fila «Oportunidad de mejora · Causas» del PI 5.1 dice 0, 0, 1, 0, 0 y 1
    Y la fila «Oportunidad de mejora · Acciones» del PI 5.1 dice 0, 1, 0, 0, 0 y 1
    Y el bloque trae dos filas de texto, las dos con Sección 901

  # Enmienda del 2026-12-11 (K5). En un curso de una sección el análisis del curso es el R-17 de esa sección, que ya está listado.
  @spec022 @corte1 @US-275
  Escenario: Un curso de una sección no trae filas «Curso»
    Dado que 999002 tiene en 2026-2 solo la sección 901, con su R-17 completo y META_LOGRO 80
    Y que su declaración vigente del PI 5.1 es "Oportunidad de mejora" con la causa "Dos entregas coincidieron con el cierre del ciclo." [ALUMNOS] y la acción "Mover la segunda entrega una semana antes." [METODOLOGIA]
    Cuando la coordinación descarga el R-18 de 999002
    Entonces ninguna fila del bloque del PI 5.1 trae «Curso» en la columna Sección
    Y el bloque trae dos filas de texto, las dos con Sección 901

  # abet_carga/celdas.py:22 lista los cuatro signos y :27-35 escribe el texto como texto con el prefijo de comilla.
  @spec022 @corte1 @US-275
  Esquema del escenario: Un texto que empieza por un signo de fórmula sale como texto
    Dado que la 902 declara en el PI 5.1 la acción "<signo>SUMA(A1:A9) revisar la rúbrica"
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la celda de esa acción en "Resumen por categorías" tiene el tipo de dato texto y el mismo texto
    Y openpyxl no la lee como fórmula

    Ejemplos:
      | signo |
      | =     |
      | +     |
      | -     |
      | @     |

  # BR-R18-05, specs/features/r18/r18.spec.md:68-71, y BR-ACCESO-15, specs/features/acceso/acceso.spec.md:196. El nombre de un
  # profesor sale solo en D13 de I_y_II y solo en un curso de una sección (US-277, US-278).
  @spec022 @corte1 @US-275
  Escenario: La hoja nombra a cada sección por su número, sin su profesor, sin quien declaró y sin datos de estudiantes
    Dado que la 901 la dicta "profesor.901@example.invalid" con nombre "Ana Prueba" y declaró la cuenta "profesor.901@example.invalid"
    Y que los estudiantes de las tres secciones tienen códigos del 99000001 al 99000080
    Cuando la coordinación descarga el R-18 de 999001
    Entonces ninguna celda de "Resumen por categorías" dice "Ana Prueba", "profesor.901@example.invalid" ni un código de estudiante
    Y la hoja no trae las columnas "Declarada por", "declarada_por", "Responsable" ni "Plazo"
