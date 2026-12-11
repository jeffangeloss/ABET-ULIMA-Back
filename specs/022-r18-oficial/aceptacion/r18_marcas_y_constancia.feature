# language: es
#
# Escenarios de aceptación de US-274, US-276, US-277 y US-278 de la spec 022-r18-oficial (épica EP-22, propuesta). Reúnen lo
# que acompaña a las cifras del R-18 oficial. US-274 fija la franja PROVISIONAL, el nombre del archivo y el título del libro.
# US-276 reemplaza la hoja «Constancia» del R-18 propuesto por la del R-18 oficial, que dice de dónde sale cada cifra y qué
# R-17 y qué análisis cubre. US-277 llena «Coordinador:» y «Fecha:» de la cabecera, y US-278 fija que el libro no lleva
# códigos ni correos de estudiantes ni más nombre de persona que el de D13.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, estudiantes del rango 99000001
# a 99000099, periodo 2026-2, carrera AMB (Ingeniería Ambiental) y los cursos 999001 «Curso de prueba de varias secciones» (secciones 901 a
# 903) y 999002 «Curso de prueba de una sección» (una sola sección, la 901). Ningún escenario copia el nombre del coordinador del
# adjunto de la Coordinación.
#
# Vocabulario de los pasos.
# - La base, la cuenta coordinacion.curso@example.invalid y los pasos «La coordinación descarga el R-18 de 999001» y «La coordinación
#   pide el R-18» son los de r18_hojas_oficiales.feature, y el libro se lee con openpyxl y su zip. Cada escenario que
#   descarga parte de un curso con todos sus R-17 completos (abet_carga/r17.py:277) y, si tiene varias secciones, con el
#   análisis del curso declarado. NIVEL_ESPERADO es 3 y META_LOGRO es 80 cuando un escenario no dice otra cosa.
# - Una cuenta COORDINADOR con nombre es «Coordinación Prueba», la de coordinacion.curso@example.invalid. Una cuenta sin nombre es
#   coord.sinnombre@example.invalid, con fila de carrera AMB. Las cuentas COORDINADOR casi nunca tienen nombre, porque el
#   nombre entra solo por el guion de la programación docente (specs/features/acceso/acceso.spec.md:196, BR-ACCESO-15), así
#   que D13 vacía es un caso corriente y no un error (J-174).
# - La hora de Lima es UTC menos 5 (abet_carga/constancia.py:71), y la fecha de D14 es el día en esa hora.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec. Los textos nuevos de la
#   Constancia y de la franja entran por specs/020-textos-sin-ia/textos.md antes de construirse.

Característica: Marcas, constancia, responsable y privacidad del R-18 oficial
  Como coordinación del curso, quiero que el libro diga si es provisional, de dónde sale cada cifra, quién lo firma y que no
  expone a nadie, para archivarlo y entregarlo a la Coordinación sin confusiones.

  Antecedentes:
    Dado que la cuenta "coordinacion.curso@example.invalid" es COORDINADOR con nombre "Coordinación Prueba" y fila de asignatura para 999001 y 999002 en 2026-2
    Y que la carrera AMB se llama "Ingeniería Ambiental"
    Y que 999001 se llama "Curso de prueba de varias secciones" y 999002 se llama "Curso de prueba de una sección"
    Y que la API lee la base con la zona horaria UTC, como Neon y la integración continua

  # Corrección del PR 129 (D11). El clúster desechable de una Mac con hora de Lima entrega cada fecha ya en hora de Lima, y un
  # generador que escribe el día o la hora sin convertirlos daría el mismo resultado que el correcto. La conexión de la API
  # lee en UTC, así que 2026-12-11 04:30 UTC llega como tal y solo la conversión a hora de Lima da el 2026-12-10 de D14 y la
  # hora de «Declarado el (hora de Lima)» de la Constancia.

  # ---------------------------------------------------------------------------------------------------------------
  # US-274 · Franja PROVISIONAL, nombre del archivo y título
  # ---------------------------------------------------------------------------------------------------------------

  # BR-R17-05 y BR-R17-06 (specs/features/r17/r17.spec.md:81 y :91-92) valen para el R-18 con el curso por unidad. El
  # nombre de hoy lleva «_PROPUESTA» (app/rutas/resumen_curso.py:215), que se retira con el R-18 propuesto. La fila 8 de
  # I_y_II está libre entre B7 y el título de B9 (notas_spec022/lector_plantilla.md, sección 1).
  @spec022 @corte1 @US-274
  Escenario: Un curso con reglas aprobadas da el R-18 sin franja, con nombre y título definitivos
    Dado que las secciones 901, 902 y 903 de 999001 tienen el conjunto de reglas APROBADO con sus tres parámetros DEFINIDOS
    Y que las tres tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el archivo se llama "R018_999001_2026-2.xlsx"
    Y la fila 8 de "I_y_II" está vacía y sin combinar
    Y el título del libro es "R-18 999001 2026-2"
    Y la respuesta lleva Cache-Control "no-store" y X-Content-Type-Options "nosniff"

  # Una sola sección con reglas sin aprobar basta para marcar el libro entero, porque la cifra del curso suma las cargas y
  # su columna provisional es verdadera si alguna lo es (abet_carga/resultados.py:161, bool_or). La vista marca como
  # provisional un conjunto no aprobado o con menos de tres parámetros DEFINIDOS (db/migration/R__vista_r17_por_pi.sql:22-24).
  # El estilo de la franja es el del R-17, letra roja en negrita sobre relleno amarillo y alto 30 (abet_carga/r17.py:639-650).
  @spec022 @corte1 @US-274
  Escenario: Una sección con reglas sin aprobar marca todo el R-18 como provisional
    Dado que las secciones 901 y 903 de 999001 tienen el conjunto de reglas APROBADO con sus tres parámetros DEFINIDOS
    Y que la sección 902 tiene un conjunto de reglas en BORRADOR
    Y que las tres tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces el archivo se llama "R018_999001_2026-2_PROVISIONAL.xlsx"
    Y B8:I8 de "I_y_II" está combinada y dice "R-18 PROVISIONAL. Las reglas de la carrera aún no están aprobadas." (propuesta)
    Y el título del libro es "R-18 999001 2026-2 PROVISIONAL"

  @spec022 @corte1 @US-274
  Escenario: Un conjunto aprobado que no define todos los parámetros también es provisional, con su propio texto
    Dado que las tres secciones de 999001 tienen el conjunto de reglas APROBADO y la meta, el nivel esperado o el trato de la falta de evidencia en estado PENDIENTE
    Y que las tres tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces B8:I8 de "I_y_II" dice "R-18 PROVISIONAL. Las reglas de la carrera están aprobadas, pero no definen todos los parámetros que usa el R-18." (propuesta)
    Y el archivo se llama "R018_999001_2026-2_PROVISIONAL.xlsx"

  # ck_asignatura_codigo admite códigos de 4 o 6 cifras (app/configuracion.py:29), y el nombre sigue a r17._nombre()
  # (abet_carga/r17.py:415-418), que solo escribe cifras y guiones del código y del periodo.
  @spec022 @corte1 @US-274
  Esquema del escenario: El nombre del archivo lleva solo el código, el periodo y la marca, sin personas ni la palabra propuesta
    Dado que la asignatura <codigo> tiene en <periodo> su R-17 completo en todas sus secciones y reglas <reglas>
    Cuando la coordinación descarga el R-18 de <codigo>
    Entonces el archivo se llama "<nombre>"
    Y el nombre solo contiene cifras, guiones, guiones bajos, "R018", "_PROVISIONAL" y ".xlsx"
    Y el nombre no contiene "PROPUESTA", "@" ni el nombre de una persona

    Ejemplos:
      | codigo | periodo | reglas                         | nombre                              |
      | 999001 | 2026-2  | APROBADO con sus tres parámetros | R018_999001_2026-2.xlsx            |
      | 999002 | 2026-1  | en BORRADOR                    | R018_999002_2026-1_PROVISIONAL.xlsx |
      | 9003   | 2026-2  | APROBADO con sus tres parámetros | R018_9003_2026-2.xlsx              |

  # ---------------------------------------------------------------------------------------------------------------
  # US-276 · Hoja «Constancia» del R-18
  # ---------------------------------------------------------------------------------------------------------------

  # Los números de carga y de declaración son de ejemplo y tienen pocas cifras, así que no chocan con el detector de códigos
  # de 8 dígitos. Reemplaza la Constancia del R-18 propuesto (abet_carga/r18.py:564-580), que dice «Constancia del R-18
  # propuesto», lista el motivo de cada sección omitida y lleva el aviso de propuesta. Con todos los R-17 exigidos ya no
  # queda sección omitida, y la columna «Motivo» se cambia por la declaración del R-17 que cubre cada sección (propuesta).
  # La frase final sigue la del R-17 (abet_carga/r17.py:128-129).
  @spec022 @corte1 @US-276
  Escenario: Un curso de tres secciones nombra cada R-17 que cubre y el análisis del curso
    Dado que la sección 901 de 999001 tiene la carga 9001 con la declaración del R-17 número 501
    Y que la sección 902 tiene la carga 9002 con la declaración número 502 y la 903 la carga 9003 con la declaración número 503
    Y que las tres cargas usan el conjunto de reglas "R-PRUEBA-APROBADO", APROBADO, de la carrera AMB
    Y que el análisis del curso es la declaración del R-18 número 31, declarada por "coordinacion.curso@example.invalid" el 2026-12-10 a las 15:00 hora de Lima
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la última hoja es "Constancia", y su primer campo dice "Documento" con el valor "Constancia del R-18"
    Y dice el periodo "2026-2", la asignatura "999001 Curso de prueba de varias secciones" y el origen "R-17 de la carga publicada de cada sección"
    Y dice la versión de la API igual al contenido del archivo VERSION
    Y dice "Análisis del curso" con "Declaración 31 del R-18", "Declarado por" con "Coordinación del curso" y "Declarado el (hora de Lima)" con "2026-12-10 15:00" (propuesta)
    Y tiene 3 filas de sección con las columnas Sección, Carga, Carrera, Conjunto de reglas y Declaración del R-17 (propuesta)
    Y la fila de la 901 dice 901, 9001, AMB, "R-PRUEBA-APROBADO (APROBADO)" y 501, la de la 902 dice 902, 9002, AMB, el mismo conjunto y 502, y la de la 903 dice 903, 9003, AMB, el mismo conjunto y 503 (propuesta)
    Y ninguna fila dice "Sin carga publicada." ni "Declaración pendiente."
    Y termina con la frase "Los números de este R-18 los calcula el sistema desde las cargas registradas, no desde fórmulas." (propuesta)

  @spec022 @corte1 @US-276
  Escenario: Un curso de una sección dice que el análisis es la declaración de su R-17 y no nombra ninguna del R-18
    Dado que 999002 tiene solo la sección 901, con la carga 9101 y la declaración del R-17 número 601, declarada el 2026-12-09 a las 10:15 hora de Lima
    Cuando la coordinación descarga el R-18 de 999002
    Entonces "Constancia" trae 1 fila de sección, con 901, 9101, AMB, su conjunto de reglas y 601
    Y dice "Análisis del curso" con "Declaración 601 del R-17 de la sección 901" y "Declarado el (hora de Lima)" con "2026-12-09 10:15" (propuesta)
    Y "Constancia" no nombra ninguna declaración del R-18 ni trae el campo "Declarado por"

  # Cambio de diseño 5. Con nivel esperado distinto de 3, los rótulos «1 y 2» y «3 y 4» de la sección II ya no describen las
  # columnas F y G, y la Constancia lo dice (plantillas/README.md, sección «Bloque II», M24 a M26, trae el mismo caso).
  @spec022 @corte1 @US-276
  Escenario: Un PI con nivel esperado distinto de 3 queda anotado en la Constancia
    Dado que 999002 tiene solo la sección 901, con su R-17 completo, y mide el PI 5.1 con el nivel esperado 2
    Cuando la coordinación descarga el R-18 de 999002
    Entonces "Constancia" dice "Nivel esperado del PI 5.1" con "2"
    Y dice que F cuenta los calificados que no llegan al nivel esperado y G los que llegan, y no los niveles 1 y 2 ni 3 y 4 (propuesta)

  @spec022 @corte1 @US-276
  Escenario: Con nivel esperado 3 la Constancia no agrega la nota de los niveles
    Dado que 999002 tiene solo la sección 901, con su R-17 completo, y mide el PI 5.1 con el nivel esperado 3
    Cuando la coordinación descarga el R-18 de 999002
    Entonces ninguna celda de "Constancia" dice "Nivel esperado del PI"
    Y ninguna celda dice que F y G no son los niveles 1 y 2 ni 3 y 4

  # Corrección del PR 129 (D2). La Constancia del R-17 se ajusta a una página A4 de ancho «para que rótulos y valores no se
  # separen» (abet_carga/r17.py:762-766). Sin ese ajuste, las columnas A y B de la Constancia del R-18 suman unos 494 puntos y el
  # ancho imprimible de una hoja A4 es de unos 487, así que los valores salen en otra página que sus rótulos.
  @spec022 @corte1 @US-276
  Escenario: La Constancia se imprime en una página A4 de ancho para que los rótulos y sus valores no se separen
    Dado que 999001 tiene las secciones 901, 902 y 903 completas
    Cuando la coordinación descarga el R-18 de 999001
    Entonces "Constancia" se ajusta a una página A4 de ancho y a las de alto que hagan falta

  # Mismo vocabulario de la Constancia del R-17, «Carácter del R-17», con «PROVISIONAL» y «OFICIAL» (abet_carga/r17.py:784).
  @spec022 @corte1 @US-276
  Esquema del escenario: La Constancia repite el carácter del R-18 que dicen la franja y el nombre del archivo
    Dado que las secciones de 999001 tienen el conjunto de reglas <reglas>
    Y que las tres tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces "Constancia" dice "Carácter del R-18" con "<caracter>" (propuesta)
    Y el nombre del archivo <nombre>

    Ejemplos:
      | reglas                                 | caracter    | nombre                      |
      | APROBADO con sus tres parámetros       | OFICIAL     | no lleva "_PROVISIONAL"     |
      | en BORRADOR                            | PROVISIONAL | lleva "_PROVISIONAL"        |

  # BR-ACCESO-15 deja el nombre del usuario solo en D10 del R-17, y esta spec lo enmienda solo para D13 del R-18 (J-174). La
  # Constancia y la pantalla dicen «coordinación del curso», nunca el nombre ni el correo de quien declaró.
  @spec022 @corte1 @US-276
  Escenario: La Constancia nombra a quien declaró solo como la coordinación del curso
    Dado que 999001 tiene las secciones 901, 902 y 903 completas
    Y que "coordinacion.curso@example.invalid", con nombre "Coordinación Prueba", declara el análisis del curso
    Cuando la coordinación descarga el R-18 de 999001
    Entonces "Constancia" dice "Declarado por" con "Coordinación del curso"
    Y ninguna celda de "Constancia" dice "Coordinación Prueba" ni "coordinacion.curso@example.invalid"
    Y ninguna celda de "Constancia" contiene "@" ni un número de 8 dígitos seguidos

  # ---------------------------------------------------------------------------------------------------------------
  # US-277 · «Coordinador:» y «Fecha:» en la cabecera
  # ---------------------------------------------------------------------------------------------------------------

  # Con una sola sección, D13 sigue la regla de D10 del R-17, los profesores de la sección con nombre (abet_carga/r17.py:354,
  # profesores_de_d10()), y D14 es el día, en hora de Lima, de la declaración vigente del R-17, la de mayor número. La
  # plantilla da a D14 el formato «mm-dd-yy», que en Lima se lee al revés, y D-113 fija «dd/mm/yyyy».
  # 2026-12-10 03:30 UTC son las 22:30 del 2026-12-09 en Lima.
  @spec022 @corte1 @US-277
  Escenario: En un curso de una sección van los profesores y el día de la declaración vigente del R-17
    Dado que 999002 tiene solo la sección 901, dictada por "profesor.901@example.invalid" con nombre "Ana Prueba"
    Y que la sección declaró su R-17 el 2026-12-05 a las 15:10 UTC y otra vez el 2026-12-10 a las 03:30 UTC
    Cuando la coordinación descarga el R-18 de 999002
    Entonces D13 de "I_y_II" dice "Ana Prueba"
    Y D14 guarda la fecha 2026-12-09 con el formato "dd/mm/yyyy"
    Y D14 no es el 2026-12-10, el día en UTC, ni el 2026-12-05 de la primera declaración

  # La fecha de un curso de varias secciones es la de la declaración del curso (D-113), por el día en hora de Lima.
  @spec022 @corte1 @US-277
  Esquema del escenario: En un curso de varias secciones D14 es el día de la declaración del curso en hora de Lima y D13 el nombre de la cuenta
    Dado que 999001 tiene las secciones 901, 902 y 903 completas
    Y que "coordinacion.curso@example.invalid", con nombre "Coordinación Prueba", declara el análisis del curso el <lima> hora de Lima, que son las <utc> UTC
    Cuando la coordinación descarga el R-18 de 999001
    Entonces D13 de "I_y_II" dice "Coordinación Prueba"
    Y D14 guarda la fecha <d14> con el formato "dd/mm/yyyy"

    Ejemplos:
      | lima             | utc              | d14        |
      | 2026-12-10 15:00 | 2026-12-10 20:00 | 2026-12-10 |
      | 2026-12-10 23:30 | 2026-12-11 04:30 | 2026-12-10 |
      | 2026-12-11 00:10 | 2026-12-11 05:10 | 2026-12-11 |

  # J-174. Una cuenta sin nombre firma a mano en F19 de «III_y_IV», y el correo nunca reemplaza al nombre (BR-R17-14,
  # specs/features/r17/r17.spec.md:168).
  @spec022 @corte1 @US-277
  Escenario: Una cuenta sin nombre deja D13 vacía y nunca escribe su correo
    Dado que 999001 tiene las secciones 901, 902 y 903 completas
    Y que "coord.sinnombre@example.invalid", sin nombre registrado, declara el análisis del curso
    Cuando la coordinación descarga el R-18 de 999001
    Entonces D13 de "I_y_II" está vacía
    Y D14 guarda el día de esa declaración
    Y ninguna celda del libro contiene "coord.sinnombre@example.invalid"

  # profesores_de_d10() ordena por la forma sin tildes ni mayúsculas, con el número de usuario como desempate
  # (abet_carga/r17.py:348-363), y la consulta _PROFESORES omite a quien no tiene nombre (abet_carga/r17.py:186-191).
  @spec022 @corte1 @US-277
  Esquema del escenario: D13 de un curso de una sección une los nombres de sus profesores en orden alfabético
    Dado que 999002 tiene solo la sección 901, dictada por <profesores>
    Cuando la coordinación descarga el R-18 de 999002
    Entonces D13 de "I_y_II" <resultado>

    Ejemplos:
      | profesores                                                      | resultado                                |
      | "Ana Prueba"                                                    | dice "Ana Prueba"                        |
      | "Luis Prueba" y "Ana Prueba"                                    | dice "Ana Prueba, Luis Prueba"           |
      | "Beatriz Prueba" y "Ángel Prueba"                               | dice "Ángel Prueba, Beatriz Prueba"      |
      | "Ana Prueba" y un profesor sin nombre registrado                | dice "Ana Prueba"                        |
      | dos profesores sin nombre registrado                            | está vacía                               |

  # Revisión del 2026-12-10. D13:I13 mide 74 de ancho (columnas D a I de la plantilla) y la fila 13 trae 19,5 puntos, así que tres
  # nombres largos unidos con «, » se cortaban en pantalla y al imprimir. Como D10 del R-17 (abet_carga/r17.py:579-588), D13 lleva
  # ajuste de texto y la fila 13 crece a 15 puntos por línea cuando el texto pasa de una línea (AD-348).
  @spec022 @corte1 @US-277
  Escenario: D13 de un curso de una sección con varios profesores ajusta el texto y alza la fila
    Dado que 999002 tiene solo la sección 901, dictada por "Alejandra Beatriz Prueba Quispe", "Bernardo Camilo Prueba Salazar" y "Carolina Daniela Prueba Valdivia"
    Cuando la coordinación descarga el R-18 de 999002
    Entonces D13 de "I_y_II" dice los tres nombres en orden alfabético, con ajuste de texto y alineación arriba
    Y la fila 13 de "I_y_II" mide 30 puntos

  # abet_carga/celdas.py:22 y :27-35. Un nombre que parece fórmula queda como texto con el prefijo de comilla. El arroba y la
  # coma no se admiten en un nombre (ck_usuario_autorizado_nombre, specs/features/acceso/acceso.spec.md:197).
  @spec022 @corte1 @US-277
  Esquema del escenario: Un nombre que empieza por un signo de fórmula sale como texto en D13
    Dado que 999002 tiene solo la sección 901, dictada por un profesor con nombre "<signo>Ana Prueba"
    Cuando la coordinación descarga el R-18 de 999002
    Entonces D13 de "I_y_II" tiene el tipo de dato texto y dice "<signo>Ana Prueba"
    Y openpyxl no la lee como fórmula

    Ejemplos:
      | signo |
      | =     |
      | +     |
      | -     |

  @spec022 @corte1 @US-277
  Escenario: Los profesores de las secciones no salen en D13 de un curso de varias secciones
    Dado que las secciones 901, 902 y 903 de 999001 las dictan "Ana Prueba", "Luis Prueba" y "Beatriz Prueba"
    Y que "coordinacion.curso@example.invalid", con nombre "Coordinación Prueba", declara el análisis del curso
    Cuando la coordinación descarga el R-18 de 999001
    Entonces D13 de "I_y_II" dice "Coordinación Prueba"
    Y D13 no dice "Ana Prueba", "Luis Prueba" ni "Beatriz Prueba"

  # BR-R17-14, cambio del 2026-12-07 (spec 016, US-134). La consulta de D10 toma a toda cuenta con fila en
  # acceso.docente_seccion, sin filtrar por rol, y el R-18 de una sección hereda esa regla.
  @spec022 @corte1 @US-277
  Escenario: Una cuenta de coordinación que dicta la única sección del curso aparece en D13 con su nombre
    Dado que 999002 tiene solo la sección 901, y la dicta "coordinacion.curso@example.invalid", con nombre "Coordinación Prueba" y fila en acceso.docente_seccion
    Cuando la coordinación descarga el R-18 de 999002
    Entonces D13 de "I_y_II" dice "Coordinación Prueba"

  # ---------------------------------------------------------------------------------------------------------------
  # US-278 · Privacidad del R-18 oficial
  # ---------------------------------------------------------------------------------------------------------------

  # Los estilos del libro traen colores en hexadecimal y anchos con decimales, así que el detector mira solo los nodos de
  # texto y los atributos de texto libre, como codigos_reales_en_xml() de tests/test_plantilla_r17.py:325 y
  # textos_de_un_xml() de :183. Un código de estudiante inventado empieza con 99, que ese detector deja pasar, así que aquí
  # se cuentan todos los números de 8 dígitos. El correo se busca en los bytes de cada parte, como codigos_y_correos()
  # (tests/test_plantilla_r17.py:331-338).
  @spec022 @corte1 @US-278
  Escenario: Ninguna parte del libro trae un código de estudiante ni un correo
    Dado que las secciones 901, 902 y 903 de 999001 tienen 80 estudiantes, del 99000001 al 99000080
    Y que las tres tienen su R-17 completo y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces ningún nodo de texto ni atributo de texto libre de ninguna parte XML del zip contiene un número de 8 dígitos seguidos
    Y ninguna parte del zip contiene algo con forma de correo
    Y ninguna celda dice "99000001" ni "99000080"

  # El creador, el último autor y la ausencia de Company repiten los de la plantilla (r18_plantilla.feature). Aquí se comprueban
  # sobre el libro entregado, que openpyxl reescribe. La creación es la hora de la generación en UTC, como la del R-17
  # (abet_carga/r17.py:807-813).
  @spec022 @corte1 @US-278
  Escenario: Las propiedades del libro entregado no llevan personas ni rastros del archivo
    Dado que 999001 tiene en 2026-2 las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces docProps/core.xml dice "ABET_SIS_MED" como creador y como último autor
    Y la fecha de creación es la hora en que se generó el libro y no la fecha fija de la plantilla
    Y docProps/app.xml no trae Company
    Y xl/workbook.xml no trae absPath ni revisionPtr
    Y ninguna relación del zip tiene TargetMode "External", y el libro no trae el nombre definido "Asignatura" ni hojas ocultas ni comentarios

  # El nombre de la persona va solo en D13 (US-277). La regla de BR-R18-05 («no lleva nombres de profesores») se enmienda con
  # fecha solo para esa celda (specs/features/r18/r18.spec.md:68-71 y specs/features/acceso/acceso.spec.md:196).
  @spec022 @corte1 @US-278
  Esquema del escenario: El único nombre de persona del libro está en D13 de I_y_II
    Dado que el curso <curso> <situacion>
    Cuando la coordinación descarga el R-18 de <curso>
    Entonces "<nombre>" aparece solo en D13 de "I_y_II"
    Y no aparece en "III_y_IV", en "Resumen por categorías", en "Constancia", en las propiedades del libro ni en el nombre del archivo

    Ejemplos:
      | curso  | situacion                                                         | nombre              |
      | 999002 | tiene solo la sección 901, dictada por "Ana Prueba"               | Ana Prueba          |
      | 999001 | tiene tres secciones y su análisis lo declara "Coordinación Prueba" | Coordinación Prueba |
