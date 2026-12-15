# language: es
#
# Escenarios de aceptación de US-311 de la spec 024-entregables-por-so (épica EP-24, propuesta). Las rutas 7 (R-17 de una
# carga), 19 (.zip del curso) y 22 (R-18 del curso) aceptan el parámetro de consulta opcional `so`, que se recibe como texto
# y se valida a mano con SO = re.compile("[1-9]|1[0-9]|20") (FR-225, AD-394). Con `so` mal formado responden 422, con un SO que
# el curso no mide responden 422 solo si la cuenta ve secciones del curso, y sin `so` responden como en la 0.17.0 (FR-230).
# Spec: specs/024-entregables-por-so/spec.md, FR-225, FR-226, FR-228, FR-229, FR-230 y FR-241 (por la omisión de secciones,
# que vive en zip_por_so.feature).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes de 99000000 a
# 99999999.
# - 999001 «Curso de prueba R-18» de mundo_022() (tests/cargas_de_prueba.py:769-817), periodo 2026-2, carrera AMB, con los PI
#   4.1, 4.2, 5.1 y 5.2, las secciones 901, 902 y 903 con sus R-17 completos y el análisis del curso declarado. Mide los SO 4 y 5.
#   Cuentas: coordinacion.curso@example.invalid (COORDINADOR con fila de asignatura 999001), coordinacion.otra@example.invalid
#   (fila de asignatura 999003), direccion.amb@example.invalid (fila de carrera AMB) y profesor.901@example.invalid (PROFESOR
#   de la 901).
# - 450010 «Gestión Sostenible de Residuos» de db/datos/varias_secciones_2026_2_inventado.sql, periodo 2026-2, secciones 410
#   y 412 de docente.varias@example.invalid, con los PI 2.1 y 2.2 (SO 2) y 5.1 (SO 5). Mide los SO 2 y 5. La coordinación es
#   coord.450010@example.invalid (fila de asignatura 450010). docente410@example.invalid dicta la 410 de 450002 y no ve las
#   cargas de 450010.
# - 5643 «Química General» de la siembra de Química de 2026-1, solo con el PI 6.1 (IND-2026), con la coordinación
#   coordinador.quimica@example.invalid. Mide el SO 6.
# - Nunca se usa 450002 con dos SO: en los datos inventados mide solo 5.1 a 5.3 (db/datos/periodo_2026_2_inventado.sql:43).
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ (test_descarga_del_zip_feature.py, test_r18_descarga_oficial_feature.py
#   y pasos_r18_oficial.py) y se reutilizan con el mismo texto.
# - «(paso nuevo)» marca un paso que no existe en develop. «(paso ampliado)» marca un paso existente cuya expresión admite
#   ahora el parámetro so o los datos nuevos.
# - Los textos de los 422 son los de FR-226, FR-228 y FR-229 sin la marca «(propuesta)», y entran a
#   specs/020-textos-sin-ia/textos.md (FR-258). Los 401, 403, 409 y los 422 de periodo y asignatura son los de hoy.
# - «La ruta no abrió ninguna consulta a la base» excluye la lectura del guardián (rol), como en la 012.
# - verificar: mundo_022(conexion, pis=("4.1", "4.2", "5.1", "5.2")) debe aceptar esos PI de AMB-2026, y abet.asignatura_so
#   de 999001 solo trae los SO 1 a 4 (tests/cargas_de_prueba.py:784-788), así que el SO 5 de 999001 sale de plan_medicion y la
#   siembra del escenario debe confirmarlo.

Característica: El parámetro so en las rutas 7, 19 y 22
  Como coordinación de un curso que mide dos SO, quiero pedir cada archivo con el número de SO y recibir un error claro si el
  número no sirve, para descargar solo lo de ese SO sin que cambie nada para quien no lo pide.

  # ---------------------------------------------------------------------------------------------------------------
  # Un so mal formado responde 422 antes de leer la base (FR-226)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-311
  Esquema del escenario: Un so con otra forma responde 422 sin leer la base
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    # (paso nuevo) el mismo paso de la ruta 19, escrito para la ruta 22
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/<ruta>?periodo=2026-2&asignatura=999001&so=<so>
    Entonces la respuesta es 422 con «El SO debe ser un número entero de 1 a 20.»
    Y la ruta no abrió ninguna consulta a la base
    Y la respuesta no trae Content-Disposition

    Ejemplos:
      | ruta       | so  |
      | r17.zip    | abc |
      | r17.zip    | 4.5 |
      | r17.zip    | 0   |
      | r17.zip    | 21  |
      | r17.zip    | 04  |
      | r17.zip    |     |
      | r18.xlsx   | abc |
      | r18.xlsx   | 4.5 |
      | r18.xlsx   | 0   |
      | r18.xlsx   | 21  |
      | r18.xlsx   | 04  |
      | r18.xlsx   |     |

  # El guardián va primero (FR-226): un profesor con un so mal formado recibe el 403 de hoy y no el 422.
  @spec024 @corte1 @US-311
  Escenario: Un profesor con un so mal formado recibe 403 en la ruta 19
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y profesor.901@example.invalid con sesión
    Cuando pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=abc
    Entonces la respuesta es 403 con «Esta página es de la Coordinación.»
    Y la ruta no abrió ninguna consulta a la base

  # El orden de los errores de la consulta es 401, 403, 422 del periodo, 422 de la asignatura y 422 del so (FR-226).
  @spec024 @corte1 @US-311
  Esquema del escenario: El so mal formado se evalúa después de la sesión, el rol, el periodo y la asignatura
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y <quien>
    Cuando pide GET /api/resumen-curso/<ruta><consulta>
    Entonces la respuesta es <codigo> con «<detalle>»
    Y la ruta no abrió ninguna consulta a la base

    Ejemplos:
      | quien                                      | ruta     | consulta                                         | codigo | detalle                                                       |
      | una petición sin sesión                    | r17.zip  | ?periodo=2026-2&asignatura=999001&so=abc         | 401    | La sesión venció. Ingrese otra vez.                           |
      | una petición sin sesión                    | r18.xlsx | ?periodo=2026-2&asignatura=999001&so=abc         | 401    | La sesión venció. Ingrese otra vez.                           |
      | profesor.901@example.invalid con sesión    | r18.xlsx | ?periodo=2026-2&asignatura=999001&so=abc         | 403    | Esta página es de la Coordinación.                            |
      | coordinacion.curso@example.invalid         | r17.zip  | ?periodo=2026&asignatura=999001&so=abc           | 422    | El periodo no tiene la forma AAAA-C.                          |
      | coordinacion.curso@example.invalid         | r18.xlsx | ?periodo=2026&asignatura=999001&so=abc           | 422    | El periodo no tiene la forma AAAA-C.                          |
      # Corregido el 2026-12-15 en la implementacion: 9990 tiene 4 cifras y es un codigo valido, asi que se usa 99900 (5 cifras), como en tests/test_api_so_024.py.
      | coordinacion.curso@example.invalid         | r17.zip  | ?periodo=2026-2&asignatura=99900&so=abc          | 422    | La asignatura no tiene la forma de un código de 4 o 6 cifras. |
      | coordinacion.curso@example.invalid         | r18.xlsx | ?periodo=2026-2&so=abc                           | 422    | La asignatura no tiene la forma de un código de 4 o 6 cifras. |

  # ---------------------------------------------------------------------------------------------------------------
  # Un SO que el curso no mide (FR-228)
  # ---------------------------------------------------------------------------------------------------------------

  # 999001 mide los SO 4 y 5. El 1 y el 20 tienen la forma correcta y el curso no los mide, así que el 422 no depende de la forma.
  @spec024 @corte1 @US-311
  Esquema del escenario: Un SO que el curso no mide responde 422 en las rutas 19 y 22 sin armar ningún libro
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/<ruta>?periodo=2026-2&asignatura=999001&so=<so>
    Entonces la respuesta es 422 con «El curso no mide el SO <so> en el periodo.»
    Y la respuesta no trae Content-Disposition
    Y la ruta no arma ningún libro, ni siquiera con una fila «Pendiente»

    Ejemplos:
      | ruta     | so |
      | r17.zip  | 6  |
      | r17.zip  | 1  |
      | r17.zip  | 20 |
      | r18.xlsx | 6  |
      | r18.xlsx | 1  |
      | r18.xlsx | 20 |

  # J-106. Un 422 antes del alcance revelaría el plan de un curso ajeno, así que sin secciones visibles se responde el 409 de hoy
  # con cualquier so bien formado. coordinacion.otra tiene alcance solo de 999003 y 999009 no tiene secciones.
  @spec024 @corte1 @US-311
  Esquema del escenario: Un curso fuera del alcance responde el 409 de hoy con cualquier so
    Dado que 999001 tiene tres secciones en 2026-2 con el R-17 completo y 999009 no tiene ninguna
    Cuando <cuenta> pide GET /api/resumen-curso/<ruta>?periodo=2026-2&asignatura=<asignatura>&so=<so>
    Entonces la respuesta es 409 con «<detalle>»
    Y la respuesta no trae Content-Disposition

    Ejemplos:
      | cuenta                              | ruta     | asignatura | so | detalle                                                        |
      | coordinacion.otra@example.invalid   | r17.zip  | 999001     | 4  | Ninguna sección del curso tiene R-17 listo en el periodo.      |
      | coordinacion.otra@example.invalid   | r17.zip  | 999001     | 6  | Ninguna sección del curso tiene R-17 listo en el periodo.      |
      | direccion.amb@example.invalid       | r17.zip  | 999009     | 4  | Ninguna sección del curso tiene R-17 listo en el periodo.      |
      | coordinacion.otra@example.invalid   | r18.xlsx | 999001     | 4  | Ninguna sección del curso está a su cargo en el periodo.       |
      | coordinacion.otra@example.invalid   | r18.xlsx | 999001     | 6  | Ninguna sección del curso está a su cargo en el periodo.       |
      | direccion.amb@example.invalid       | r18.xlsx | 999009     | 4  | Ninguna sección del curso está a su cargo en el periodo.       |

  # ---------------------------------------------------------------------------------------------------------------
  # La ruta 7 (FR-226, FR-229)
  # ---------------------------------------------------------------------------------------------------------------

  # En la ruta 7 la forma del so se valida después de _seccion_legible(), así que una sección ajena sigue con su 403.
  @spec024 @corte1 @US-311
  Esquema del escenario: La ruta 7 con un so mal formado responde 422 en una sección propia
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    Cuando docente.varias@example.invalid pide GET /api/cargas/{carga de la 410}/r17.xlsx?so=<so>
    Entonces la respuesta es 422 con «El SO debe ser un número entero de 1 a 20.»
    # (paso nuevo)
    Y la respuesta no trae un libro

    Ejemplos:
      | so  |
      | abc |
      | 4.5 |
      | 0   |
      | 21  |
      |     |

  @spec024 @corte1 @US-311
  Esquema del escenario: La ruta 7 con una sección ajena responde el 403 de hoy con cualquier so
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    Cuando docente410@example.invalid pide GET /api/cargas/{carga de la 410 de 450010}/r17.xlsx?so=<so>
    Entonces la respuesta es 403 con «La sección no está a su cargo.»
    # (paso nuevo)
    Y la respuesta no trae un libro

    Ejemplos:
      | so  |
      | abc |
      | 2   |
      | 6   |

  # La 410 de 450010 mide el SO 2 y el SO 5, así que el 1 y el 6 son bien formados y no los mide.
  @spec024 @corte1 @US-311
  Esquema del escenario: La ruta 7 con un SO que la carga no mide responde 422 sin armar el libro
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    Cuando docente.varias@example.invalid pide GET /api/cargas/{carga de la 410}/r17.xlsx?so=<so>
    Entonces la respuesta es 422 con «La carga no mide el SO <so>.»
    # (paso nuevo)
    Y la respuesta no trae un libro
    # (paso nuevo)
    Y la respuesta no trae IndexError ni un error interno

    Ejemplos:
      | so |
      | 1  |
      | 6  |
      | 20 |

  # ---------------------------------------------------------------------------------------------------------------
  # Sin so, las tres rutas responden como en la 0.17.0 (FR-230)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-311
  Escenario: Sin so la ruta 19 entrega el .zip de la 0.17.0, sin carpetas nuevas ni cabecera del R-18
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001
    Entonces la respuesta es 200 con el tipo application/zip
    Y la cabecera Content-Disposition trae attachment, filename R017_999001_2026-2.zip y filename* con «999001 CURSO DE PRUEBA R-18.zip» en UTF-8
    Y las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff
    # (paso nuevo)
    Y las entradas de R-17 del .zip son «901/R017_999001_901_2026-2.xlsx», «902/R017_999001_902_2026-2.xlsx» y «903/R017_999001_903_2026-2.xlsx», en ese orden
    # (paso nuevo)
    Y el .zip trae 3 entradas y ninguna carpeta del Portafolio
    # (paso nuevo)
    Y la respuesta no trae la cabecera X-ABET-R18
    # verificar: 999001 de mundo_022() usa el conjunto R-PRUEBA-022, aprobado y completo, así que sus R-17 son definitivos y el
    # nombre no lleva _PROVISIONAL. Los nombres de los escenarios vigentes de la 022 (R018_999001_2026-2.xlsx) confirman la
    # ausencia del sufijo para el R-18.

  @spec024 @corte1 @US-311
  Escenario: Sin so la ruta 22 entrega el R-18 de la 0.17.0 con todos los PI del curso
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    # (paso ampliado) la expresión del nombre admite _SO{n} opcional
    Entonces la respuesta es 200 con el tipo de un libro de Excel y el nombre R018_999001_2026-2.xlsx
    Y las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff
    # (paso nuevo)
    Y la hoja «I_y_II» trae los bloques de los PI 4.1, 4.2, 5.1 y 5.2
    Y el nombre del archivo no termina en _PROPUESTA

  @spec024 @corte1 @US-311
  Escenario: Sin so la ruta 7 entrega el R-17 de la 0.17.0 con los tres PI de la carga
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    Cuando docente.varias@example.invalid pide GET /api/cargas/{carga de la 410}/r17.xlsx
    # (paso nuevo)
    Entonces la respuesta es 200 y su nombre es «R017_450010_410_2026-2_PROVISIONAL.xlsx»
    # (paso nuevo)
    Y B15 de «Cursos de Carrera» dice «Student Outcome (SO) 2 y 5»
    # (paso nuevo)
    Y las celdas B17, B18 y B19 de «Cursos de Carrera» dicen 2.1, 2.2 y 5.1
    # verificar: el R-17 de 450010 sale provisional porque el arnés lo publica con un conjunto de reglas en BORRADOR, como las
    # cargas de las specs 008 y 012 (R-2026-BORRADOR). Con un conjunto aprobado el nombre no lleva _PROVISIONAL.
