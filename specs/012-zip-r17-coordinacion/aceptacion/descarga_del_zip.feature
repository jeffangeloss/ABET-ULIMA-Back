# language: es
#
# Escenarios de aceptación de US-109 de la spec 012-zip-r17-coordinacion (épica EP-12, propuesta). La ruta 19 entrega
# a la coordinación de un curso un .zip con los R-17 listos de sus secciones en un periodo, para subirlo una sola vez
# al Portafolio de Medición de la Colección de Blackboard con «Cargar paquete ZIP».
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000055.
#
# Vocabulario de los pasos.
# - La base tiene db/datos/quimica_2026_1_inventado.sql y plan_quimica_2026_1.sql de la spec 008, con la 701 a la 704
#   de 5643 en 2026-1, docente701@example.invalid a docente703@example.invalid, la 704 sin profesor y la coordinación
#   del curso coordinador.quimica@example.invalid con una fila de alcance de 5643 en 2026-1.
# - «Con su R-17 listo» es una carga PUBLICADA del arnés (publicar_seccion_de_quimica()) con su declaración vigente
#   completa, que la ruta 7 ya descarga. Las cargas usan R-2026-BORRADOR de Industrial, así que sus R-17 son
#   provisionales.
# - «Con alcance solo del curso 450002» es una cuenta COORDINADOR creada en el escenario, con una única fila de
#   acceso.coordinacion_alcance de esa asignatura y ese periodo, que no ve las secciones de 5643 aunque tengan su R-17 listo.
# - «Las entradas del .zip» son los nombres que lee zipfile del cuerpo de la respuesta, sin escribir el .zip en el
#   repositorio.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: Descarga de los R-17 del curso en un .zip
  Como coordinación de Química General, quiero descargar en un solo .zip los R-17 listos de mi curso, para subirlos una
  sola vez al Portafolio de Medición.

  Antecedentes:
    Dado una base desechable con la siembra de Química de 2026-1

  @spec012 @US-109
  Escenario: El .zip trae un R-17 por cada sección con su R-17 listo
    Dado la 701 y la 702 de 5643 en 2026-1 con su R-17 listo
    Cuando coordinador.quimica@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-1&asignatura=5643 (propuesta)
    Entonces la respuesta es 200 con el tipo application/zip
    Y la cabecera Content-Disposition trae attachment, filename R017_5643_2026-1.zip y filename* con «5643 QUÍMICA GENERAL.zip» en UTF-8
  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). El paso decía «la cabecera Content-Disposition trae attachment y el nombre
  # R017_5643_2026-1.zip».
    Y las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff
    Y las entradas del .zip son 2, la de la 701 y la de la 702 en ese orden

  @spec012 @US-109
  Escenario: Cada entrada es el mismo R-17 que entrega la ruta 7
    Dado la 701 de 5643 en 2026-1 con su R-17 listo
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la entrada de la 701 abre con openpyxl y trae en sus celdas los mismos valores que el R-17 de la ruta 7 de esa carga
    Y su nombre de archivo es el mismo que da la ruta 7

  @spec012 @US-109
  Escenario: Una sección sin R-17 listo se omite sin fallar el .zip
    Dado la 701 de 5643 en 2026-1 con su R-17 listo
    Y la 703 con carga PUBLICADA y sin declaración vigente
    Y la 704 sin carga
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la respuesta es 200
    Y las entradas del .zip son solo la de la 701

  @spec012 @US-109
  Esquema del escenario: Sin ninguna sección en el .zip la respuesta es el mismo 409
    Dado <caso>
    Cuando coordinador.quimica@example.invalid pide el .zip de <asignatura> en <periodo>
    Entonces la respuesta es 409 con «Ninguna sección del curso tiene R-17 listo en el periodo.» (propuesta)
    Y la respuesta no trae cuerpo .zip

    Ejemplos:
      | caso                                                     | asignatura | periodo |
      | la 701 a la 703 publicadas sin declaración vigente       | 5643       | 2026-1  |
      | ninguna carga publicada de 5643 en 2026-1                | 5643       | 2026-1  |
      | la 701 con su R-17 listo y un periodo sin secciones       | 5643       | 2025-2  |

  @spec012 @US-109
  Escenario: Una coordinación sin alcance sobre el curso no recibe sus R-17 listos
    Dado la 701 y la 702 de 5643 en 2026-1 con su R-17 listo
    Y otra.coordinacion@example.invalid con alcance solo del curso 450002 en 2026-1
    Cuando otra.coordinacion@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la respuesta es 409 con «Ninguna sección del curso tiene R-17 listo en el periodo.» (propuesta)
    Y la respuesta no trae cuerpo .zip
    Y coordinador.quimica@example.invalid recibe el .zip de 5643 en 2026-1 con la 701 y la 702

  @spec012 @US-109
  Escenario: Sin periodo la ruta usa el periodo vigente
    Dado la 701 de 5643 en 2026-1 con su R-17 listo y PERIODO_VIGENTE en 2026-1
    Cuando coordinador.quimica@example.invalid pide GET /api/resumen-curso/r17.zip?asignatura=5643
    Entonces la respuesta es 200 y su nombre es «5643 QUÍMICA GENERAL.zip»
  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). El paso decía «su nombre es R017_5643_2026-1.zip».

  @spec012 @US-109
  Esquema del escenario: La ruta responde 401, 403 y 422 antes de leer la base
    Dado <quien>
    Cuando pide GET /api/resumen-curso/r17.zip<consulta>
    Entonces la respuesta es <codigo> con «<detalle>»
    Y la ruta no abrió ninguna consulta a la base

    Ejemplos:
      | quien                                       | consulta                        | codigo | detalle                                                         |
      | una petición sin sesión                     | ?periodo=2026-1&asignatura=5643 | 401    | La sesión venció. Ingrese otra vez.                             |
      | docente701@example.invalid con sesión       | ?periodo=2026-1&asignatura=5643 | 403    | Esta página es de la Coordinación.                              |
      | coordinador.quimica@example.invalid         | ?periodo=2026&asignatura=5643   | 422    | El periodo no tiene la forma AAAA-C.                            |
      | coordinador.quimica@example.invalid         | ?periodo=2026-1&asignatura=56   | 422    | La asignatura no tiene la forma de un código de 4 o 6 cifras.   |
      | coordinador.quimica@example.invalid         | ?periodo=2026-1                 | 422    | La asignatura no tiene la forma de un código de 4 o 6 cifras.   |

  @spec012 @US-109
  Escenario: Un .zip más grande que el tope responde 413
    Dado 5643 en 2026-1 con R-17 listos cuyo .zip suma más de 4 000 000 bytes, con el tope bajado en la prueba
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la respuesta es 413 con «El .zip del curso supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas.» (propuesta)

  @spec012 @US-109
  Escenario: La descarga es de solo lectura y deja una línea en el registro sin datos de personas
    Dado la 701 y la 702 de 5643 en 2026-1 con su R-17 listo y la 703 sin declaración vigente
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la transacción de la ruta es READ ONLY con REPEATABLE READ y la base no gana ninguna fila
    Y el registro abet.api trae una línea con evento=descarga_r17, periodo 2026-1, asignatura 5643, incluidas 701 y 702 y omitidas 703 y 704
    Y esa línea no trae correos, nombres de personas ni números de ocho cifras

  @spec012 @US-109
  Escenario: Un error de la base aborta toda la descarga
    Dado la 701 y la 702 de 5643 en 2026-1 con su R-17 listo
    Y una falla de la base simulada al generar el R-17 de la 702
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la respuesta es 500 con «Ocurrió un error interno. Intente de nuevo.»
    Y la respuesta no trae un .zip parcial
