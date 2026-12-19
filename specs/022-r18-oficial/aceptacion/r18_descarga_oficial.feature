# language: es
#
# Escenarios de aceptación de US-267 de la spec 022-r18-oficial (épica EP-22, propuesta). La ruta 22 conserva su dirección y
# entrega el R-18 oficial de un curso, que es el reporte de medición de los indicadores de desempeño (performance indicators,
# PI) de un curso en un periodo, solo cuando todos los R-17 de sus secciones están completos y el análisis del curso está
# declarado y vigente. En otro caso responde 409 con un texto que dice qué falta, y nunca entrega un libro incompleto. Reúne las
# candidatas C-285, C-290 y C-291, y enmienda con fecha a US-129 de la spec 016, que entregaba el libro propuesto aunque
# faltaran R-17.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000000 a 99999999.
#
# Vocabulario de los pasos.
# - La ruta 22 es GET /api/resumen-curso/r18.xlsx con los parámetros periodo y asignatura (app/rutas/resumen_curso.py:186). La
#   ruta 29 es GET /api/r18 con la misma consulta y dice si el curso está listo y si su análisis está desactualizado
#   (r18_curso_listo.feature y analisis_vigencia.feature). El análisis del curso es la causa y la acción de cada PI, que declara
#   la coordinación del curso con la ruta 31 (analisis_borrador_y_declaracion.feature).
# - Un R-17 completo es el «listo» de r17.disponibilidad() (abet_carga/r17.py:277-297). Todo curso requiere una declaración vigente de R-18 (J-172).
# - Todas las respuestas 409 y 422 son {"detail": mensaje} sin código (app/configuracion.py:187-189), así que los escenarios
#   comprueban el texto. Los textos que ya existen son «Esta página es de la Coordinación.» (app/permisos.py:48), los dos de la
#   consulta (app/configuracion.py:27 y :30) y «La sesión venció. Ingrese otra vez.» (app/sesion.py:56 y :180). Los demás son
#   propuesta y entran a specs/020-textos-sin-ia/textos.md antes de construirse. Reemplazan al de app/rutas/resumen_curso.py:84,
#   que decía «carga publicada», y al de :85, que decía «propuesto».
# - El orden de la ruta 22 es 401 sin sesión, 403 si no es coordinación, 422 del periodo, 422 de la asignatura, 409 de un curso
#   sin secciones a su cargo (el mismo texto para un curso ajeno y uno vacío, J-106), 409 de varias carreras, 409 de reglas
#   distintas, 409 de R-17 pendientes, 409 de análisis sin declarar y 409 de análisis desactualizado. Un R-17 pendiente manda sobre
#   los dos últimos. Los 403 y los 422 de la consulta no cambian y siguen cubiertos por specs/016-r18-y-doble-rol/aceptacion/r18_descarga.feature.
#   El 422 de un curso con más de 44 secciones es de US-270.
# - El nombre del archivo es R018_{asignatura}_{periodo}.xlsx y pierde el sufijo del propuesto. La franja PROVISIONAL, las
#   hojas, las cifras y el contenido de cada cuadro son de US-269 a US-274, y este archivo solo comprueba lo que decide la ruta.
# - Los 409 no traen Content-Disposition, y la ruta no escribe nada en la base. Lee en una transacción REPEATABLE READ y READ
#   ONLY (app/rutas/resumen_curso.py:75 y :204-205).
# - La línea de la descarga es evento=descarga_r18 con la hora de Lima, usuario_id, periodo, asignatura, incluidas y omitidas
#   (_registrar_r18, app/rutas/resumen_curso.py:222-226). Incluye analisis=curso. Sale con el nivel WARNING, como las demás líneas con evento de abet.api, y sin
#   correos, nombres ni textos.
# - Datos como en los demás archivos de la spec. Periodo 2026-2, carrera AMB, nivel esperado 3 y meta de 70,0 %. El curso 999001
#   tiene las secciones 901, 902 y 903, los PI 1.1 y 2.1, las cargas PUBLICADA 501, 502 y 503 y las declaraciones del R-17 701,
#   702 y 703. PI 1.1, 30 de 40 (75,0 %), y PI 2.1, 20 de 40 (50,0 %). El curso 999002 tiene solo la sección 901, su carga 601 y
#   su declaración 801, con PI 1.1 de 10 de 12 (83,3 %) y PI 2.1 de 6 de 12 (50,0 %). 999003 y 999009 son otros cursos.
# - Cuentas. «coordinacion.curso@example.invalid» es COORDINADOR activa con una fila de asignatura 999001 en 2026-2.
#   «direccion.amb@example.invalid» es COORDINADOR activa con una fila de carrera AMB, cuyo plan de estudios trae 999001 y 999002.
#   «coordinacion.otra@example.invalid» es COORDINADOR activa con una fila de asignatura 999003.
#   «profesor.901@example.invalid» es PROFESOR de la sección 901 de 999001.

Característica: Descarga del R-18 oficial de un curso
  La coordinación descarga el R-18 oficial solo cuando el curso está completo y su análisis está vigente, y recibe un aviso que
  dice qué falta cuando no lo está, para subir a Blackboard un reporte que no deja ninguna parte sin llenar.

  @spec022 @corte1 @US-267
  Escenario: La coordinación del curso descarga el R-18 de un curso completo con el análisis vigente
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 200 con el tipo de un libro de Excel
    Y la cabecera Content-Disposition trae attachment y el nombre R018_999001_2026-2.xlsx
    Y las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff
    Y el nombre del archivo no termina en _PROPUESTA

  @spec022 @corte1 @US-267
  Escenario: La coordinación de la carrera descarga el mismo R-18 con su fila de carrera
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando "direccion.amb@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 200 con el tipo de un libro de Excel y el nombre R018_999001_2026-2.xlsx
    # la descarga queda en el alcance de lectura (puede_ver_avance y secciones_visibles), no en el de escritura de la ruta 31

  @spec022 @corte1 @US-267
  Escenario: Un curso de una sección requiere la declaración del curso para descargar
    Dado que 999002 tiene solo la sección 901 con su R-17 completo y ninguna fila en abet.r18_declaracion
    Cuando "direccion.amb@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999002"
    Entonces la respuesta es 409 con el detail «Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.»
    Y la respuesta no trae Content-Disposition
    Y abet.r18_declaracion sigue sin filas de 999002

  @spec022 @corte1 @US-267
  Esquema del escenario: La ruta 22 no entrega ningún libro mientras el curso no esté listo
    Dado que <estado>
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 409 con el detail <detail>
    Y la respuesta no trae Content-Disposition
    Y la ruta no arma ningún libro, ni siquiera con una fila «Pendiente»

    Ejemplos:
      | estado                                                                                                     | detail                                                                                                                  |
      | la 903 tiene su carga 503 sin declaración vigente del R-17, y la 901 y la 902 tienen R-17 completo         | «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.»                  |
      | las tres tienen R-17 completo y el curso tiene solo un borrador del análisis                               | «Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.»                              |
      | las tres tienen R-17 completo y no hay ni borrador ni declaración del análisis                             | «Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.»                              |
      | las tres tienen R-17 completo y la 902 reemplazó su carga por la 512 con la declaración 712 completa         | «El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.»                             |
      | las tres tienen R-17 completo, el análisis está declarado y la meta del curso cambió de 70,0 % a 45,0 %      | «El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.»                             |
      | las tres tienen R-17 completo y la 902 tiene una carga PUBLICADA de la carrera IND                          | «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.»                      |
      | las tres tienen R-17 completo y la carga 502 usa una meta de 75,0 %                                         | «Las secciones del curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas.» |

  @spec022 @corte1 @US-267
  Escenario: Con ninguna sección completa el aviso dice cero de las tres
    Dado que la 901 no tiene carga, la 902 tiene su carga 502 RECHAZADA y la 903 tiene la carga 503 sin declaración vigente
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 409 con el detail «Faltan R-17 del curso en el periodo (completos 0 de 3). El R-18 se arma cuando todos están completos.»

  # 2026-12-11. Renombrado: el título repetía el de analisis_vigencia.feature y cada título debe ser único dentro de la 022.
  @spec022 @corte1 @US-267
  Escenario: Un R-17 pendiente manda en la descarga sobre el análisis desactualizado
    Dado que el análisis de 999001 está declarado y la 902 reemplaza su carga por la 512, que todavía no tiene declaración
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 409 con el detail «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.»

  @spec022 @corte1 @US-267
  Escenario: Un curso de una sección con la declaración pendiente responde 409 con la cuenta de una sola sección
    Dado que la sección 901 de 999002 tiene la carga 601 PUBLICADA y ninguna declaración
    Cuando "direccion.amb@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999002"
    Entonces la respuesta es 409 con el detail «Faltan R-17 del curso en el periodo (completos 0 de 1). El R-18 se arma cuando todos están completos.»

  @spec022 @corte1 @US-267
  Esquema del escenario: La ruta 22 solo entrega el libro cuando la ruta 29 dice que el curso está listo y vigente
    Dado que 999001 está en el estado <estado> en 2026-2
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 y después la ruta 22 de 999001
    Entonces la ruta 29 trae listo <listo> y desactualizada <desactualizada>
    Y la ruta 22 responde <respuesta>

    Ejemplos:
      | estado                                                    | listo      | desactualizada | respuesta |
      | las tres con R-17 completo y el análisis al día           | verdadero  | falso          | 200       |
      | las tres con R-17 completo y el análisis desactualizado   | verdadero  | verdadero      | 409       |
      | dos con R-17 completo y una pendiente                     | falso      | falso          | 409       |
    # las dos rutas salen de la misma función de vigencia (cambio de diseño 2), y el esquema impide que el botón y la ruta se contradigan

  @spec022 @corte1 @US-267
  Esquema del escenario: Un curso ajeno y uno sin secciones reciben el mismo texto sin cifras
    Dado que "<cuenta>" tiene la sesión iniciada con rol "COORDINADOR"
    Y que 999001 tiene tres secciones en 2026-2 con el R-17 completo y 999009 no tiene ninguna
    Cuando pide la ruta 22 con periodo "2026-2" y asignatura "<asignatura>"
    Entonces la respuesta es 409 con el detail «Ninguna sección del curso está a su cargo en el periodo.»
    Y el detail no trae un número de secciones ni la palabra «completos»
    # J-106, el mismo texto que la ruta 29 (r18_curso_listo.feature)

    Ejemplos:
      | cuenta                               | asignatura |
      | coordinacion.otra@example.invalid    | 999001     |
      | direccion.amb@example.invalid        | 999009     |

  @spec022 @corte1 @US-267
  Escenario: Ningún texto de la ruta 22 habla de carga publicada ni de propuesta
    Dado que 999001 está en cada uno de los estados de los 409 de la ruta 22 en 2026-2
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 en cada estado
    Entonces ningún detail contiene las frases «carga publicada», «propuesto» ni «PROPUESTA»

  @spec022 @corte1 @US-267
  Escenario: El profesor recibe 403 y la ruta no arma ningún libro
    Dado que "profesor.901@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y dicta la 901 de 999001
    Cuando pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 403 con el detail «Esta página es de la Coordinación.»
    Y la API no llama a permisos.secciones_visibles

  @spec022 @corte1 @US-267
  Escenario: Sin sesión la ruta 22 responde 401 y no entrega ningún libro
    Cuando una petición sin cookie de sesión pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 401 con el detail «La sesión venció. Ingrese otra vez.» y el tipo JSON
    Y la respuesta no trae Content-Disposition

  # Corrección del PR 129 (D12). El estado del curso, la vigencia del análisis y el libro salen de la misma instantánea. Si el estado y la
  # vigencia se leyeran en una transacción anterior, una redeclaración de un R-17 confirmada entre las dos dejaría un libro sin el 409
  # de desactualizado. Las tres lecturas comparten la conexión y el inicio de la transacción, y el contenido de las seis tablas, no
  # solo su número de filas, queda igual.
  # Cambio del 2026-12-19 (spec 025, AD-483). La descarga anota su fila en abet.descarga dentro de la misma transacción, que deja de
  # ser READ ONLY. El análisis, los R-17 y las tablas de V1_19 siguen sin cambios. Título enmendado; el anterior decía «La descarga es
  # de solo lectura y deja una línea de registro sin textos ni personas».
  @spec022 @corte1 @US-267
  Escenario: La descarga no cambia el análisis del curso y deja una línea de registro sin textos ni personas
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo y el análisis del curso está vigente
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la ruta lee el estado del curso, la vigencia del análisis y el libro en una sola transacción REPEATABLE READ de lectura y escritura
    Y las cinco tablas de V1_19 y abet.mejora_declaracion conservan las mismas filas con el mismo contenido
    Y el registro de abet.api trae una línea WARNING con evento=descarga_r18, el usuario_id de la cuenta, periodo=2026-2, asignatura=999001, incluidas=901,902,903, omitidas=- y analisis=curso
    Y la línea no trae correos, nombres ni el texto de ninguna causa o acción

  @spec022 @corte1 @US-267
  Escenario: Un curso de una sección deja en la línea de registro que su análisis es el del curso
    Dado que 999002 tiene solo la sección 901 con su R-17 completo y el análisis del curso vigente
    Cuando "direccion.amb@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999002"
    Entonces el registro de abet.api trae una línea WARNING con evento=descarga_r18, incluidas=901, omitidas=- y analisis=curso

  @spec022 @corte1 @US-267
  Escenario: Un 409 no deja la línea de descarga
    Dado que la 903 de 999001 tiene su carga 503 sin declaración vigente del R-17
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 409
    Y el registro de abet.api no trae ninguna línea con evento=descarga_r18 de esa petición
