# language: es
#
# Escenarios de aceptación de US-263, US-264 y US-265 de la spec 022-r18-oficial (épica EP-22, propuesta). La coordinación
# del curso guarda un borrador del análisis del curso con la ruta 30, lo declara con la ruta 31 y es la única que escribe
# (J-170). El análisis del curso es la causa y la acción de cada indicador de desempeño (performance indicator, PI), el cuadro
# A y el cuadro B del R-18 oficial. Las dos rutas copian a las rutas 15 y 16 del
# análisis por indicador de una carga, con la clave del curso en la consulta y no en el cuerpo (cambio de diseño 3).
#
# Enmienda del 2026-12-11 (J-173, K2 a K4). Este archivo decía «sin categorías (cambio de diseño 1 y J-173)». Jefferson pidió el
# 2026-12-11: «la petición era que se genere en base a la nueva plantilla que nos pasó la profesora claudia, nos faltaba además
# poder escribir y ver en base a los comentarios de los profesores del curso, y cómo coordinador del curso, este ya podría
# simplemente comentar de forma más macro, pero con la misma especificación que lo hizo el profesor.» Por eso la coordinación del
# curso clasifica la causa y la acción de cada PI con las mismas cuatro categorías y las mismas reglas que el profesor en el R-17
# (spec 017, BR-MEJORA-17 a BR-MEJORA-25). Los escenarios que dicen «sin categorías» se enmiendan, y los escenarios del final del
# archivo cubren las listas en las rutas 29, 30 y 31 (las claves categorias_causa y categorias_accion de cada indicador, la
# validación de app/rutas/mejora.py, EXIGIR_CLASIFICACION en la ruta 31 y los CHECK de V1_19_1). La historia no se borra.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000000 a 99999999.
#
# Vocabulario de los pasos.
# - La ruta 30 es PUT /api/r18/borrador y la ruta 31 es POST /api/r18/declaracion, las dos con periodo y asignatura en la
#   consulta, obligatorios (un periodo ausente da el mismo 422 que uno mal formado) y sin periodo por omisión. La ruta 29 es
#   GET /api/r18, que lee el borrador y la declaración vigente. Las claves de sus respuestas son propuesta de plan.md.
# - El cuerpo de la ruta 30 es {"version": n, "indicadores": [{"pi", "tipo", "causa", "accion", "categorias_causa", "categorias_accion"}]}
#   (las dos listas son opcionales desde la enmienda del 2026-12-11, y una clave ausente es la lista vacía), con versión 0 para el primer
#   guardado, y su respuesta es 200 con la versión nueva y actualizado_en en hora de Lima (app/rutas/mejora.py:522). El cuerpo
#   de la ruta 31 es {"version": n} y su respuesta es 201 con declarada_en e indicadores (app/rutas/mejora.py:597-601). Un
#   409 de versión trae además el borrador vigente, como Rechazo en app/rutas/mejora.py:170-177.
# - El orden de las respuestas de las rutas 30 y 31 es 401 sin sesión, 403 si la cuenta no es COORDINADOR, 422 de la consulta, 403
#   si la cuenta no escribe en el curso, 422 del cuerpo, 409 de R-17 pendientes, de reglas
#   distintas o de varias carreras, 422 del contenido y 409 de la versión. En la ruta 31 el 409 de la versión separa los dos 422 de
#   «Complete la causa y la acción de cada indicador.» (sin borrador y con campos en blanco), como la ruta 16 (app/rutas/mejora.py:565-572;
#   enmienda del 2026-12-11). El guardián va antes de leer el cuerpo (AD-23, app/rutas/mejora.py:11-13 y :461-474), y la escritura lo
#   repite dentro de su transacción, antes de leer el estado del curso (corrección D1 del PR 129, 2026-12-11). Un R-17 completo es el «listo» de r17.disponibilidad() (abet_carga/r17.py:277-297).
# - La ruta 31 mide el renglón de cada PI antes de escribir (corrección D3 del PR 129, 2026-12-11). Cada salto de línea de la causa o de
#   la acción ocupa un renglón del R-18, a 15 puntos, y Excel corta sin avisar un renglón de más de 409 puntos, así que la ruta compone el
#   recuadro de cada PI con r17.componer_recuadros(), como lo escribe el libro, y lo mide con cabe_en_el_renglon() de abet_carga/r18.py. 27
#   líneas a 15 puntos, con la del rótulo del PI, miden 405 y caben. 28 miden 420 y no caben. La ruta 30 no mide, como la ruta 15.
# - Escribe el análisis del curso solo una cuenta COORDINADOR activa con una fila de asignatura del curso en el periodo: cada
#   coordinación de curso hace su R-18 con el consolidado de sus secciones (J-191, decisión de Jefferson del 2026-12-15, que
#   enmienda el cambio de diseño 7). Una fila de carrera, sea la de la carrera de las cargas o la de otra carrera que alcanza el
#   curso por su plan de estudios (app/permisos.py:66-72), lo lee y no lo firma.
# - El tipo de cada PI sale del logro y la meta del curso, con resultados.en_meta() (abet_carga/resultados.py:57) y sin corte
#   rojo. La foto del semáforo de la declaración es VERDE cuando llega a la meta y ROJO cuando no llega (cambio de diseño 4).
# - La normalización del texto es app/rutas/mejora.py:183-199. Pasa a NFC (la forma normal compuesta de Unicode), cambia \r\n
#   por \n, admite hasta 800 caracteres, rechaza los de control salvo \n y \t y rechaza un número de 8 dígitos o un correo. El
#   patrón es CODIGO_O_CORREO (app/rutas/mejora.py:82). Los 409 y 422 responden {"detail": mensaje} sin código
#   (app/configuracion.py:187-189).
# - Textos que ya existen y se reusan, con su línea. «Esta página es de la Coordinación.» (app/permisos.py:48), «Otra pestaña
#   guardó un texto más reciente.» (app/rutas/mejora.py:64), «El borrador cambió después de este guardado. Guarde otra vez
#   antes de declarar.» (:65), «Complete la causa y la acción de cada indicador.» (:68), «El tipo de registro de cada indicador
#   lo fija su semáforo.» (:71), «Cada campo admite hasta 800 caracteres.» (:72), «El texto trae caracteres que no se pueden
#   guardar.» (:73), «La declaración no puede llevar códigos ni correos. Describa las causas y las acciones sin datos de
#   estudiantes.» (:74-75), «El cuerpo trae claves que esta ruta no admite.» (:61), «Cada indicador va una sola vez en el
#   cuerpo.» (:62), «La petición no tiene la forma esperada.» (app/configuracion.py:32) y los dos de la consulta en
#   app/configuracion.py:27 y :30.
# - Textos nuevos, propuesta que entra a specs/020-textos-sin-ia/textos.md antes de construirse. «El curso no está a su cargo.»
#   (como SIN_ALCANCE, app/permisos.py:46),
#   «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.», «Las secciones del
#   curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas.», «El curso tiene
#   cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.», «El indicador 3.1 no pertenece a este
#   curso.» y el de un PI sin calificados, «El indicador 2.1 no lleva registro porque su semáforo no tiene dato.»
#   (app/rutas/mejora.py:500 y :503).
# - La línea de falla del registro de abet.api trae solo el evento, el tipo de la falla, el SQLSTATE y la restricción, sin texto
#   (registrar_falla, app/configuracion.py:192-197). Los eventos nuevos son borrador_r18_rechazado y declaracion_r18_rechazada.
#   SQLSTATE es el código de error de cinco caracteres de PostgreSQL y CHECK es una restricción de comprobación.
# - Datos como en r18_curso_listo.feature. Periodo 2026-2, carrera AMB, nivel esperado 3 y meta de 70,0 %. El curso 999001 tiene
#   las secciones 901, 902 y 903, los PI 1.1 y 2.1, las cargas PUBLICADA 501, 502 y 503 y las declaraciones del R-17 701, 702 y
#   703. PI 1.1, 30 de 40 (75,0 %), llega a la meta y es BUENA_PRACTICA. PI 2.1, 20 de 40 (50,0 %), no llega y es
#   OPORTUNIDAD_MEJORA. El PI 3.1 no está en el plan. 999002 tiene una sección. 999003 es otro curso.
# - Los textos del borrador completo. PI 1.1, causa «El curso alcanza la meta porque las tres secciones comparten la guía de
#   laboratorio.» y acción «Mantener la guía de laboratorio común en las tres secciones.». PI 2.1, causa «Las tres secciones
#   llegan al informe final sin una rúbrica compartida.» y acción «Entregar una rúbrica común del informe final en la primera
#   semana del ciclo.».
# - Cuentas. «coordinacion.curso@example.invalid» es COORDINADOR activa con una fila de asignatura 999001 en 2026-2.
#   «direccion.amb@example.invalid» es COORDINADOR activa con una fila de carrera AMB, cuyo plan de estudios trae 999001 y 999002.
#   «direccion.ind@example.invalid» es COORDINADOR activa con una fila de carrera IND, cuyo plan de estudios 2026-2 también trae
#   999001, aunque sus cargas son de AMB. «coordinacion.otra@example.invalid» es COORDINADOR activa con una fila de asignatura
#   999003. «profesor.901@example.invalid» es PROFESOR de la sección 901 de 999001.

Característica: Borrador y declaración del análisis del curso
  La coordinación del curso escribe por indicador la causa y la acción del curso, guarda un borrador con versión y lo declara
  cuando está completo, para que el R-18 oficial lleve un análisis cerrado. Nadie más escribe, y la base repite las
  restricciones de la ruta.

  @spec022 @corte1 @US-263
  Escenario: La coordinación guarda el primer borrador con la versión 0
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el curso no tiene borrador
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con periodo "2026-2" y asignatura "999001", versión 0 y los textos del borrador completo en los PI 1.1 y 2.1
    Entonces la respuesta es 200 con versión 1 y actualizado_en en hora de Lima
    Y abet.r18_borrador trae una fila de 999001 en 2026-2 con versión 1 y actualizado_por igual al usuario_id de la cuenta
    Y abet.r18_borrador_pi trae dos filas, la del PI 1.1 y la del PI 2.1, con sus textos

  @spec022 @corte1 @US-263
  Escenario: El guardado siguiente sube la versión y vacía el PI que ya no viaja
    Dado que el borrador de 999001 está en la versión 1 con los textos de los PI 1.1 y 2.1
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 1 y solo el PI 1.1 con su causa y su acción
    Entonces la respuesta es 200 con versión 2
    Y la fila del PI 2.1 de abet.r18_borrador_pi queda con causa y acción nulas
    # como _VACIAR_LOS_DEMAS de la ruta 15 (app/rutas/mejora.py:141-144)

  @spec022 @corte1 @US-263
  Escenario: La coordinación del curso lee su borrador en la ruta 29
    Dado que "coordinacion.curso@example.invalid" guardó el borrador de 999001 en la versión 1
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces borrador trae la versión 1 y los textos guardados en los PI 1.1 y 2.1, con sus listas de categorías vacías
    Y puede_editar es verdadero

  # J-191 (2026-12-15). La coordinación de la carrera ve el R-18 del curso para otros fines y no lo escribe, así que la ruta 29 no
  # le trae el borrador, como a la coordinación de otra carrera.
  @spec022 @corte1 @US-265
  Escenario: La coordinación de la carrera de las cargas no recibe el borrador del curso
    Dado que "coordinacion.curso@example.invalid" guardó el borrador de 999001 en la versión 1
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces borrador es nulo y puede_editar es falso

  @spec022 @corte1 @US-263
  Escenario: Un guardado con una versión vieja responde 409 con el borrador vigente
    Dado que el borrador de 999001 está en la versión 2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 1 y un texto distinto en la causa del PI 2.1
    Entonces la respuesta es 409 con el detail «Otra pestaña guardó un texto más reciente.»
    Y la respuesta trae el borrador de la versión 2
    Y abet.r18_borrador_pi no cambia

  @spec022 @corte1 @US-263
  Escenario: Dos guardados simultáneos con la misma versión terminan en un 200 y un 409
    Dado que el borrador de 999001 está en la versión 1
    Cuando dos peticiones de la ruta 30 con versión 1 llegan a la vez
    Entonces una responde 200 con versión 2 y la otra responde 409 con el detail «Otra pestaña guardó un texto más reciente.»
    Y ninguna responde 500
    # la repetición ante el SQLSTATE 40001, como _una_vez_mas de la ruta 15 (app/rutas/mejora.py:476-486)

  @spec022 @corte1 @US-263
  Esquema del escenario: Un código de estudiante o un correo en el texto se rechaza con 422
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y <texto> en el PI 2.1
    Entonces la respuesta es 422 con el detail «La declaración no puede llevar códigos ni correos. Describa las causas y las acciones sin datos de estudiantes.»
    Y abet.r18_borrador no trae filas de 999001

    Ejemplos:
      | texto                                                      |
      | la causa «Falta del alumno 99000123 en la entrega»         |
      | la acción «Escribir a alumno@example.invalid cada semana»  |

  @spec022 @corte1 @US-263
  Esquema del escenario: El tope de 800 caracteres vale por campo y se mide después de normalizar
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y <texto> como causa del PI 2.1
    Entonces la respuesta es <respuesta>

    Ejemplos:
      | texto                                               | respuesta                                                        |
      | un texto de 800 caracteres                          | 200 con versión 1                                                |
      | un texto de 801 caracteres                          | 422 con el detail «Cada campo admite hasta 800 caracteres.»      |
      | un texto con un carácter de control                 | 422 con el detail «El texto trae caracteres que no se pueden guardar.» |

  @spec022 @corte1 @US-263
  Escenario: El texto se guarda en NFC y con saltos de línea \n
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y la causa del PI 2.1 «Evaluación sin criterio», con la o seguida del acento combinado U+0301, y un salto de línea \r\n a continuación
    Entonces abet.r18_borrador_pi guarda la causa con la «ó» como un solo carácter (NFC) y con el salto \n
    Y la longitud guardada cuenta esa «ó» como un carácter

  @spec022 @corte1 @US-263
  Escenario: El tipo del cuerpo tiene que ser el que fija la meta del curso
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 2.1 con tipo BUENA_PRACTICA
    Entonces la respuesta es 422 con el detail «El tipo de registro de cada indicador lo fija su semáforo.»
    Y abet.r18_borrador no trae filas de 999001
    # el PI 2.1 llega a 50,0 % y la meta es 70,0 %, así que su tipo es OPORTUNIDAD_MEJORA

  @spec022 @corte1 @US-263
  Esquema del escenario: Un indicador ajeno al plan o sin calificados no entra al borrador
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y <situacion>
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI <pi> con tipo OPORTUNIDAD_MEJORA, causa y acción
    Entonces la respuesta es 422 con el detail <detail>
    Y abet.r18_borrador no trae filas de 999001

    Ejemplos:
      | situacion                                          | pi  | detail                                                                       |
      | el plan de 999001 no incluye el PI 3.1             | 3.1 | «El indicador 3.1 no pertenece a este curso.»                                |
      | ninguna sección tiene calificados en el PI 2.1     | 2.1 | «El indicador 2.1 no lleva registro porque su semáforo no tiene dato.»       |

  # Corrección D7 del PR 129 (2026-12-11). El plan de medición es por carrera, y el curso mide los PI del plan de la carrera de sus cargas.
  @spec022 @corte1 @US-263
  Escenario: Un indicador que solo mide otra carrera no pertenece a este curso
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el plan de IND en 999001 trae además el PI 3.1, que el plan de AMB no trae
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 3.1 con tipo OPORTUNIDAD_MEJORA, causa y acción
    Entonces la respuesta es 422 con el detail «El indicador 3.1 no pertenece a este curso.»
    Y abet.r18_borrador no trae filas de 999001
    # las cargas de 999001 son de AMB, así que el PI 3.1 de IND no es del curso aunque exista en un plan de medición del mismo curso y periodo

  @spec022 @corte1 @US-263
  Esquema del escenario: Un cuerpo con claves que la ruta no admite o un PI repetido responde 422
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con <cuerpo>
    Entonces la respuesta es 422 con el detail <detail>

    Ejemplos:
      | cuerpo                                                                         | detail                                                |
      | el PI 2.1 con una clave estado "ABIERTO"                                       | «El cuerpo trae claves que esta ruta no admite.»      |
      | una clave carga_id en la raíz del cuerpo                                       | «El cuerpo trae claves que esta ruta no admite.»      |
      | el PI 2.1 dos veces                                                            | «Cada indicador va una sola vez en el cuerpo.»        |
      | el texto «no es json»                                                          | «La petición no tiene la forma esperada.»             |
    # enmienda del 2026-12-11: categorias_causa y categorias_accion ya son claves del indicador, así que la clave ajena del caso es otra

  @spec022 @corte1 @US-263
  Esquema del escenario: Con un R-17 pendiente, reglas distintas o cargas de varias carreras la coordinación no guarda borrador
    Dado que <estado>
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y los textos del borrador completo
    Entonces la respuesta es 409 con el detail <detail>
    Y abet.r18_borrador no trae filas de 999001

    Ejemplos:
      | estado                                                                                       | detail                                                                                                                      |
      | la 903 de 999001 tiene su carga 503 sin declaración vigente del R-17, y las otras tienen R-17 completo | «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.»                      |
      | las tres secciones tienen R-17 completo y la carga 502 usa una meta de 75,0 %                | «Las secciones del curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas.»     |
      | las tres secciones tienen R-17 completo y la 902 tiene una carga PUBLICADA de IND            | «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.»                          |

  @spec022 @corte1 @US-263
  Esquema del escenario: Un pedido sin periodo o con una consulta mal formada no escribe en ningún periodo
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y que el periodo vigente es 2026-2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con <consulta> y versión 0 con los textos del borrador completo
    Entonces la respuesta es 422 con el detail <detail>
    Y abet.r18_borrador no trae filas de 999001 en ningún periodo

    Ejemplos:
      | consulta                          | detail                                                          |
      | solo asignatura "999001"          | «El periodo no tiene la forma AAAA-C.»                          |
      | periodo "2026-2" y sin asignatura | «La asignatura no tiene la forma de un código de 4 o 6 cifras.» |

  @spec022 @corte1 @US-263
  Escenario: Una restricción de la base que la ruta deja pasar sale como 422 y no como 500
    Dado que la revisión de códigos de la API está desactivada en la prueba y las tres secciones de 999001 tienen el R-17 completo
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y la causa «Falta del alumno 99000001» en el PI 2.1
    Entonces la respuesta es 422 con el detail «La declaración no puede llevar códigos ni correos. Describa las causas y las acciones sin datos de estudiantes.»
    Y el registro de abet.api trae una línea ERROR con evento=borrador_r18_rechazado, sqlstate=23514 y restriccion=ck_r18_borrador_pi_sin_codigos
    Y ninguna línea del registro trae «99000001» ni el texto de la causa
    # _violacion de la ruta 15 termina con raise para toda restricción que no conoce (app/rutas/mejora.py:436-449), así que las ck_r18_* se suman a su mapa

  @spec022 @corte1 @US-264
  Escenario: La coordinación declara el análisis completo del curso
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el borrador está en la versión 3 con los textos del borrador completo
    Cuando "coordinacion.curso@example.invalid" envía la ruta 31 con periodo "2026-2", asignatura "999001" y versión 3
    Entonces la respuesta es 201 con declarada_en en hora de Lima y los indicadores 1.1 y 2.1 con su tipo, su causa, su acción y las dos listas de categorías vacías
    Y abet.r18_declaracion trae una fila de 999001 con version_borrador 3 y declarada_por igual al usuario_id de la cuenta
    Y abet.r18_declaracion_pi trae el PI 1.1 con tipo BUENA_PRACTICA, logro_pct 75.0, meta_pct 70.0 y semáforo VERDE
    # 30 de 40 = 75,0 %
    Y trae el PI 2.1 con tipo OPORTUNIDAD_MEJORA, logro_pct 50.0, meta_pct 70.0 y semáforo ROJO
    # 20 de 40 = 50,0 %

  @spec022 @corte1 @US-264
  Escenario: Declarar guarda la foto de las tres secciones y de sus R-17 vigentes
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el borrador completo está en la versión 3
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces abet.r18_declaracion_seccion trae 3 filas de esa declaración
    Y las filas son la 901 con la carga 501 y la declaración 701, la 902 con la carga 502 y la declaración 702, y la 903 con la carga 503 y la declaración 703
    Y cada fila trae la carrera AMB de su carga

  @spec022 @corte1 @US-264
  Esquema del escenario: Un indicador sin causa o sin acción no se declara
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y <borrador>
    Cuando "coordinacion.curso@example.invalid" envía la ruta 31 con la versión vigente
    Entonces la respuesta es 422 con el detail «Complete la causa y la acción de cada indicador.»
    Y abet.r18_declaracion no trae filas de 999001

    Ejemplos:
      | borrador                                                          |
      | el curso no tiene ningún borrador                                 |
      | el borrador trae el PI 1.1 sin causa                              |
      | el borrador trae el PI 2.1 con la acción vacía                    |
      | el borrador trae el PI 2.1 con la acción de solo espacios         |
      | el borrador trae solo el PI 1.1, y el PI 2.1 tiene calificados    |

  @spec022 @corte1 @US-264
  Escenario: Una versión distinta de la del borrador responde 409 con el borrador vigente
    Dado que el borrador completo de 999001 está en la versión 3
    Cuando "coordinacion.curso@example.invalid" envía la ruta 31 con versión 2
    Entonces la respuesta es 409 con el detail «El borrador cambió después de este guardado. Guarde otra vez antes de declarar.»
    Y la respuesta trae el borrador de la versión 3
    Y abet.r18_declaracion no trae filas de 999001

  # Corrección D8 del PR 129 (2026-12-11). El 409 de la versión va antes del segundo 422 de «Complete…», como en la ruta 16.
  @spec022 @corte1 @US-264
  Escenario: Una versión vieja manda sobre un campo en blanco del borrador
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con la acción del PI 2.1 vacía
    Cuando "coordinacion.curso@example.invalid" envía la ruta 31 con versión 2
    Entonces la respuesta es 409 con el detail «El borrador cambió después de este guardado. Guarde otra vez antes de declarar.»
    Y la respuesta trae el borrador de la versión 3
    Y abet.r18_declaracion no trae filas de 999001

  # Corrección D9 del PR 129 (2026-12-11). Con la declaración esperando el bloqueo del borrador, un guardado que confirma la versión 4
  # hace fallar ese bloqueo con el SQLSTATE 40001 (REPEATABLE READ), y mejora._una_vez_mas lo repite hasta el 409.
  @spec022 @corte1 @US-264
  Escenario: Un guardado que confirma mientras la declaración espera deja un 409 y no un 500
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el borrador completo está en la versión 3
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y la versión 3 mientras otra pestaña suya guarda con la ruta 30 la versión 4
    Entonces la respuesta es 409 con el detail «El borrador cambió después de este guardado. Guarde otra vez antes de declarar.»
    Y la respuesta trae el borrador de la versión 4
    Y abet.r18_declaracion no trae filas de 999001

  @spec022 @corte1 @US-264
  Escenario: Una declaración nueva reemplaza a la anterior y no la borra
    Dado que 999001 tiene la declaración 1 del análisis del curso con la causa del PI 2.1 «Las tres secciones llegan al informe final sin una rúbrica compartida.»
    Cuando la coordinación cambia la acción del PI 2.1 en el borrador y declara de nuevo con la ruta 31
    Entonces abet.r18_declaracion trae 2 filas de 999001 y la vigente es la de mayor declaracion_id
    Y abet.r18_declaracion_pi conserva las dos filas de la declaración 1 sin cambios
    Y la ruta 29 trae en declaracion la acción nueva

  @spec022 @corte1 @US-264
  Esquema del escenario: La ruta 31 responde 409 mientras el curso no esté listo
    Dado que <estado>
    Y que el borrador completo de 999001 está en la versión 3
    Cuando "coordinacion.curso@example.invalid" envía la ruta 31 con versión 3
    Entonces la respuesta es 409 con el detail <detail>
    Y abet.r18_declaracion no trae filas de 999001

    Ejemplos:
      | estado                                                                              | detail                                                                                                                  |
      | la 903 tiene su carga 503 sin declaración vigente, y la 901 y la 902 tienen R-17 completo | «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.»                  |
      | las tres tienen R-17 completo y la carga 502 usa un nivel esperado de 2             | «Las secciones del curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas.» |
      | las tres tienen R-17 completo y la 902 tiene una carga PUBLICADA de IND             | «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.»                       |

  @spec022 @corte1 @US-264
  Escenario: Con seis PI y 800 caracteres por campo la declaración cabe en el R-18 oficial
    Dado que el plan de 999001 mide seis PI con calificados en las tres secciones, todas con el R-17 completo
    Y que el borrador completo trae 800 caracteres en la causa y en la acción de cada uno de los seis PI
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31
    Entonces la respuesta es 201 con seis indicadores
    Y la ruta no responde 422 de cabida, porque cada PI tiene su propio renglón en los cuadros A y B (cambio de diseño 6)
    # la comprobación de que ningún alto de fila pasa de 409 puntos es del libro, en US-272

  # Corrección D3 del PR 129 (2026-12-11). 36 viñetas de una línea llenan 37 renglones con el rótulo y pasan de 409 puntos (555), así que
  # no se declaran, y 27 viñetas con el rótulo son 28 renglones, 420 puntos, el primer caso que ya no cabe. 26 viñetas y el rótulo son
  # 27 renglones, 405 puntos, el último que cabe.
  @spec022 @corte1 @US-264
  Esquema del escenario: Un análisis que no cabe en su renglón del R-18 no se declara
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con <texto>
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 422 con el detail «El análisis del PI <pi> no cabe en su renglón del R-18, porque cada salto de línea ocupa un renglón. Acorte su causa o su acción.»
    Y abet.r18_declaracion no trae filas de 999001
    # el borrador se escribe en la base porque la ruta 30 no mide y guarda hasta 800 caracteres con saltos de línea, como la ruta 15

    Ejemplos:
      | texto                                                                                 | pi  |
      | 27 viñetas de una línea en la causa del PI 1.1                                        | 1.1 |
      | 36 viñetas de una línea en la causa del PI 1.1                                        | 1.1 |
      | 36 viñetas de una línea en la acción del PI 2.1                                       | 2.1 |
      | 36 viñetas de una línea en la acción del PI 2.1 y en la causa del PI 1.1              | 1.1 |

  @spec022 @corte1 @US-264
  Escenario: Un análisis de 27 líneas con el rótulo cabe en su renglón y el libro lo muestra entero
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con 26 viñetas de una línea en la causa del PI 1.1 y en la acción del PI 2.1
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 201
    Y el libro de la ruta 22 deja los renglones de esos dos PI con 27 líneas, 405 puntos de alto y sus 26 viñetas completas
    # 27 × 15 = 405, por debajo de los 409 de Excel

  @spec022 @corte1 @US-264
  Escenario: Un PI sin calificados en el curso no lleva fila en la declaración
    Dado que ninguna sección de 999001 tiene mediciones calificadas del PI 2.1 y las tres secciones tienen el R-17 completo
    Y que el borrador trae causa y acción solo del PI 1.1
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31
    Entonces la respuesta es 201 con un solo indicador, el PI 1.1
    Y abet.r18_declaracion_pi trae una fila de esa declaración y ninguna del PI 2.1

  @spec022 @corte1 @US-264
  Esquema del escenario: La respuesta no trae el nombre ni el correo de quien declaró
    Dado que "<cuenta>" declara el análisis completo de 999001 en 2026-2
    Cuando la misma cuenta pide la ruta 29 de 999001
    Entonces declaracion trae declarada_en y los indicadores, sin el nombre de la cuenta y sin su correo
    Y la respuesta de la ruta 31 tampoco los trae
    # el nombre sale solo en D13 del libro (BR-ACCESO-15 enmendada, cambio de diseño 8) y nunca en pantalla

    Ejemplos:
      | cuenta                               |
      | coordinacion.curso@example.invalid   |

  @spec022 @corte1 @US-264
  Escenario: Una declaración que la API deja pasar y el CHECK rechaza sale como 422 con un registro sin datos
    Dado que el dueño de la base soltó ck_r18_borrador_pi_sin_codigos y dejó en el borrador la causa «Falta del alumno 99000001», y la revisión de códigos de la API está desactivada en la prueba
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31
    Entonces la respuesta es 422 con el detail «La declaración no puede llevar códigos ni correos. Describa las causas y las acciones sin datos de estudiantes.»
    Y el registro de abet.api trae una línea ERROR con evento=declaracion_r18_rechazada, sqlstate=23514 y restriccion=ck_r18_declaracion_pi_sin_codigos
    Y ninguna línea del registro trae «99000001» ni el texto de la causa
    Y abet.r18_declaracion no trae filas de 999001

  @spec022 @corte1 @US-265
  Esquema del escenario: La coordinación del curso guarda el borrador y declara
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el curso tiene el borrador completo en la versión 1
    Cuando "<cuenta>" envía <ruta>
    Entonces la respuesta es <respuesta>
    Y la tabla <tabla> trae la fila con el usuario_id de la cuenta en <columna>

    Ejemplos:
      | cuenta                               | ruta                                         | respuesta           | tabla                | columna           |
      | coordinacion.curso@example.invalid   | la ruta 30 con versión 1 y el PI 1.1         | 200 con versión 2   | abet.r18_borrador    | actualizado_por   |
      | coordinacion.curso@example.invalid   | la ruta 31 con versión 1                     | 201                 | abet.r18_declaracion | declarada_por     |

  @spec022 @corte1 @US-265
  Esquema del escenario: El profesor recibe 403 aunque su cuerpo no sea JSON
    Dado que "profesor.901@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y dicta la 901 de 999001
    Cuando envía <ruta> con el cuerpo «no es json»
    Entonces la respuesta es 403 con el detail «Esta página es de la Coordinación.»
    Y abet.r18_borrador y abet.r18_declaracion no traen filas de 999001
    # el guardián va antes de leer el cuerpo (AD-23, app/rutas/mejora.py:11-13 y :461-474)

    Ejemplos:
      | ruta                  |
      | la ruta 30            |
      | la ruta 31            |

  @spec022 @corte1 @US-265
  Esquema del escenario: Una coordinación sin el curso en su alcance recibe 403 antes de leer el cuerpo
    Dado que "coordinacion.otra@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y solo el curso 999003 en su alcance
    Y que las tres secciones de 999001 tienen el R-17 completo y el borrador está en la versión 2
    Cuando envía <ruta> para 999001 en 2026-2 con el cuerpo «no es json»
    Entonces la respuesta es 403 con el detail «El curso no está a su cargo.»
    Y abet.r18_borrador y abet.r18_declaracion no cambian

    Ejemplos:
      | ruta                  |
      | la ruta 30            |
      | la ruta 31            |

  # Corrección D1 del PR 129 (2026-12-11). El 403 de antes del cuerpo no basta si la cuenta pierde el curso mientras la ruta lee el cuerpo y
  # todavía lo ve por otro alcance, y por eso la escritura repite puede_analizar_curso() en su propia transacción.
  @spec022 @corte1 @US-265
  Esquema del escenario: La coordinación que pierde el curso mientras la ruta lee el cuerpo recibe 403 y no escribe nada
    Dado que "direccion.ind@example.invalid" tiene una fila de carrera IND, y las cargas de 999001 en 2026-2 son de AMB
    Y que las tres secciones de 999001 tienen el R-17 completo y el borrador está en la versión 1
    Cuando "coordinacion.curso@example.invalid" envía <ruta> y, antes de que la ruta devuelva el cuerpo, el dueño de la base cambia su fila de asignatura 999001 por una fila de carrera IND
    Entonces la respuesta es 403 con el detail «El curso no está a su cargo.»
    Y abet.r18_borrador y abet.r18_declaracion no cambian
    # con la fila de carrera IND la cuenta sigue viendo 999001 por el plan de estudios de IND y ya no lo escribe, porque una fila de carrera no firma el análisis del curso (J-191)

    Ejemplos:
      | ruta                  |
      | la ruta 30            |
      | la ruta 31            |

  # J-191 (2026-12-15). Cada coordinación de curso hace su R-18. La coordinación de la carrera de las cargas solo lo ve, como la de otra
  # carrera que alcanza el curso por su plan de estudios.
  @spec022 @corte1 @US-265
  Esquema del escenario: La coordinación de una carrera no firma el análisis del curso, aunque sea la carrera de sus cargas
    Dado que "<cuenta>" tiene una fila de carrera <carrera>, y las cargas de 999001 en 2026-2 son de AMB
    Y que las tres secciones de 999001 tienen el R-17 completo y el borrador está en la versión 1
    Cuando envía <ruta> para 999001 en 2026-2 con una versión y un cuerpo válidos
    Entonces la respuesta es 403 con el detail «El curso no está a su cargo.»
    Y abet.r18_borrador y abet.r18_declaracion no cambian

    Ejemplos:
      | cuenta                          | carrera | ruta                  |
      | direccion.amb@example.invalid   | AMB     | la ruta 30            |
      | direccion.amb@example.invalid   | AMB     | la ruta 31            |
      | direccion.ind@example.invalid   | IND     | la ruta 30            |
      | direccion.ind@example.invalid   | IND     | la ruta 31            |

  @spec022 @corte1 @US-265
  Esquema del escenario: La coordinación de una carrera ve el curso en la ruta 29 y no lo edita
    Dado que "<cuenta>" tiene una fila de carrera <carrera>, y las cargas de 999001 en 2026-2 son de AMB
    Y que las tres secciones de 999001 tienen el R-17 completo
    Cuando pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta es 200 con listo verdadero y puede_editar falso
    # J-191 enmienda BR-R18-07 y J-170. La lectura sigue el alcance de app/permisos.py:66-72 y la escritura exige la fila de asignatura

    Ejemplos:
      | cuenta                          | carrera |
      | direccion.amb@example.invalid   | AMB     |
      | direccion.ind@example.invalid   | IND     |

  @spec022 @corte1 @US-265
  Esquema del escenario: Sin sesión las rutas del análisis del curso responden 401
    Cuando una petición sin cookie de sesión pide <ruta> con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 401 con el detail «La sesión venció. Ingrese otra vez.»
    Y la API no lee ninguna fila de abet.r18_borrador

    Ejemplos:
      | ruta                  |
      | la ruta 30            |
      | la ruta 31            |


  # ------------------------------------------------------------------------------------------------------------------------
  # Enmienda del 2026-12-11 (J-173, K2 a K4). La coordinación del curso clasifica con las cuatro categorías del R-17. «Sin
  # clasificar» es una lista vacía. El catálogo, en su orden, es CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR
  # (abet_carga/categorias.py). La ruta 30 reusa la validación de app/rutas/mejora.py (_revisar_categorias y _en_orden) y la
  # ruta 31 reusa _revisar_clasificacion, así que los mensajes son los de las rutas 15 y 16.
  # ------------------------------------------------------------------------------------------------------------------------

  @spec022 @corte1 @US-263
  Escenario: La coordinación guarda las categorías de la causa y de la acción y la ruta 29 las devuelve
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el curso no tiene borrador
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 1.1 con categorias_causa ["CONTENIDO"] y categorias_accion ["METODOLOGIA", "ALUMNOS"]
    Entonces la respuesta es 200 con versión 1
    Y abet.r18_borrador_pi guarda en el PI 1.1 categorias_causa ["CONTENIDO"] y categorias_accion ["METODOLOGIA", "ALUMNOS"]
    Y la ruta 29 de 999001 trae en el borrador, para el PI 1.1, categorias_causa ["CONTENIDO"] y categorias_accion ["METODOLOGIA", "ALUMNOS"]

  @spec022 @corte1 @US-263
  Escenario: Las categorías se guardan en el orden del catálogo aunque lleguen desordenadas
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el curso no tiene borrador
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 2.1 con categorias_causa ["ALUMNOS", "CONTENIDO"] y categorias_accion ["ARTICULACION_CURRICULAR", "METODOLOGIA"]
    Entonces la respuesta es 200 con versión 1
    Y abet.r18_borrador_pi guarda en el PI 2.1 categorias_causa ["CONTENIDO", "ALUMNOS"] y categorias_accion ["METODOLOGIA", "ARTICULACION_CURRICULAR"]
    Y la ruta 29 de 999001 trae en el borrador, para el PI 2.1, categorias_causa ["CONTENIDO", "ALUMNOS"] y categorias_accion ["METODOLOGIA", "ARTICULACION_CURRICULAR"]

  @spec022 @corte1 @US-263
  Escenario: El borrador del curso admite una sola lista llena y un PI sin categorías
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2 y el curso no tiene borrador
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 1.1 con categorias_causa ["ALUMNOS"] y categorias_accion []
    Entonces la respuesta es 200 con versión 1
    Y abet.r18_borrador_pi guarda en el PI 1.1 categorias_causa ["ALUMNOS"] y categorias_accion []
    Y la ruta 29 de 999001 trae en el borrador, para el PI 1.1, categorias_causa ["ALUMNOS"] y categorias_accion []
    # J-117. El borrador es parcial, y la exigencia de clasificar es de la declaración

  @spec022 @corte1 @US-263
  Escenario: El guardado siguiente vacía las categorías del PI que ya no viaja y las de un PI sin la clave
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 trae los PI 1.1 y 2.1 clasificados
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 1 y solo el PI 1.1 con su causa y su acción
    Entonces la respuesta es 200 con versión 2
    Y abet.r18_borrador_pi guarda en el PI 2.1 categorias_causa [] y categorias_accion []
    Y abet.r18_borrador_pi guarda en el PI 1.1 categorias_causa [] y categorias_accion []
    # como _VACIAR_LOS_DEMAS de la ruta 15, que también limpia las listas (app/rutas/mejora.py:141-144)

  @spec022 @corte1 @US-263
  Esquema del escenario: Una lista inválida se rechaza con 422, sin repetir el valor y sin cambiar nada en el análisis del curso
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 2.1 con <lista>
    Entonces la respuesta es 422 con el detail <detail>
    Y abet.r18_borrador no trae filas de 999001
    Y la respuesta no repite ninguna categoría enviada

    Ejemplos:
      | lista                                                                   | detail                                          |
      | categorias_causa ["alumnos"] y categorias_accion []                     | «La categoría no pertenece al catálogo.»        |
      | categorias_causa [] y categorias_accion ["OTRA"]                        | «La categoría no pertenece al catálogo.»        |
      | categorias_causa ["ALUMNOS", "ALUMNOS"] y categorias_accion []          | «Cada categoría va una sola vez en cada lista.» |
      | categorias_causa [] y categorias_accion ["CONTENIDO", "CONTENIDO", "ALUMNOS"] | «Cada categoría va una sola vez en cada lista.» |
      | categorias_causa "ALUMNOS" y categorias_accion []                       | «La petición no tiene la forma esperada.»       |
      | categorias_causa [] y categorias_accion [1]                             | «La petición no tiene la forma esperada.»       |

  @spec022 @corte1 @US-263
  Escenario: La validación de las categorías va antes del 409 de un R-17 pendiente
    Dado que la 903 de 999001 tiene su carga 503 sin declaración vigente del R-17, y las otras tienen R-17 completo
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 2.1 con categorias_causa ["OTRA"] y categorias_accion []
    Entonces la respuesta es 422 con el detail «La categoría no pertenece al catálogo.»
    Y abet.r18_borrador no trae filas de 999001
    # el 422 del cuerpo manda sobre los 409 del curso, como en la ruta 15 sobre el 409 de la carga no publicada (app/rutas/mejora.py:11-13)

  @spec022 @corte1 @US-263
  Escenario: Una categoría que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 en el análisis del curso
    Dado que la revisión de categorías de la API está desactivada en la prueba y las tres secciones de 999001 tienen el R-17 completo
    Cuando "coordinacion.curso@example.invalid" envía la ruta 30 con versión 0 y el PI 2.1 con categorias_causa ["OTRA"] y categorias_accion []
    Entonces la respuesta es 422 con el detail «La categoría no pertenece al catálogo.»
    Y el registro de abet.api trae una línea ERROR con evento=borrador_r18_rechazado, sqlstate=23514 y restriccion=ck_r18_borrador_pi_categorias
    Y ninguna línea del registro trae «OTRA»
    Y abet.r18_borrador no trae filas de 999001

  @spec022 @corte1 @US-264
  Esquema del escenario: Con la exigencia encendida, declarar con un PI sin clasificar responde 422 en el análisis del curso
    Dado que EXIGIR_CLASIFICACION vale 1
    Y que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con los textos del borrador completo
    Y que el borrador de 999001 trae <clasificacion>
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 422 con el detail «Clasifique la causa y la acción de cada indicador con al menos una categoría.»
    Y abet.r18_declaracion no trae filas de 999001
    Y la respuesta no repite ninguna categoría enviada

    Ejemplos:
      | clasificacion                                                                |
      | el PI 1.1 clasificado y el PI 2.1 sin categorías                             |
      | el PI 1.1 clasificado y el PI 2.1 solo con categorias_causa ["ALUMNOS"]      |

  @spec022 @corte1 @US-264
  Escenario: Con la exigencia encendida, la declaración guarda las categorías de cada PI, también en una buena práctica en el análisis del curso
    Dado que EXIGIR_CLASIFICACION vale 1
    Y que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con los textos del borrador completo
    Y que el borrador de 999001 trae los PI 1.1 y 2.1 clasificados
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 201 con las categorías de los PI 1.1 y 2.1
    Y abet.r18_declaracion_pi guarda en el PI 1.1 categorias_causa ["METODOLOGIA"] y categorias_accion ["CONTENIDO", "METODOLOGIA"]
    Y abet.r18_declaracion_pi guarda en el PI 2.1 categorias_causa ["ALUMNOS"] y categorias_accion ["METODOLOGIA"]
    # el PI 1.1 es BUENA_PRACTICA y el 2.1 OPORTUNIDAD_MEJORA, y los dos llevan las dos listas llenas

  @spec022 @corte1 @US-264
  Escenario: Con la exigencia apagada, declarar sin categorías se admite y deja las listas vacías en el análisis del curso
    Dado que EXIGIR_CLASIFICACION vale 0
    Y que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con los textos del borrador completo
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 201 con las listas de categorías vacías en los PI 1.1 y 2.1
    Y abet.r18_declaracion_pi guarda en el PI 1.1 categorias_causa [] y categorias_accion []
    Y abet.r18_declaracion_pi guarda en el PI 2.1 categorias_causa [] y categorias_accion []

  @spec022 @corte1 @US-264
  Escenario: Con la exigencia apagada, un PI con una sola lista llena responde el mismo 422 en el análisis del curso
    Dado que EXIGIR_CLASIFICACION vale 0
    Y que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con los textos del borrador completo
    Y que el borrador de 999001 trae el PI 1.1 clasificado y el PI 2.1 solo con categorias_causa ["ALUMNOS"]
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 422 con el detail «Clasifique la causa y la acción de cada indicador con al menos una categoría.»
    Y abet.r18_declaracion no trae filas de 999001

  # El orden de la ruta 16 (app/rutas/mejora.py:565-575). El 422 de la clasificación va después de «Complete la causa y la acción de
  # cada indicador.» y antes del 422 de «no cabe en su renglón».
  @spec022 @corte1 @US-264
  Esquema del escenario: El 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida en el análisis del curso
    Dado que EXIGIR_CLASIFICACION vale 1
    Y que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con <borrador>
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 422 con el detail <detail>
    Y abet.r18_declaracion no trae filas de 999001

    Ejemplos:
      | borrador                                                                         | detail                                                                                                |
      | la causa del PI 2.1 vacía y ninguna categoría                                    | «Complete la causa y la acción de cada indicador.»                                                    |
      | 36 viñetas de una línea en la acción del PI 2.1 y ninguna categoría              | «Clasifique la causa y la acción de cada indicador con al menos una categoría.»                       |
      | 36 viñetas de una línea en la acción del PI 2.1 y los dos PI clasificados        | «El análisis del PI 2.1 no cabe en su renglón del R-18, porque cada salto de línea ocupa un renglón. Acorte su causa o su acción.» |

  @spec022 @corte1 @US-264
  Escenario: Una declaración a medias que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 en el análisis del curso
    Dado que EXIGIR_CLASIFICACION vale 0 y la revisión de la clasificación de la API está desactivada en la prueba
    Y que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con los textos del borrador completo
    Y que el borrador de 999001 trae el PI 1.1 clasificado y el PI 2.1 solo con categorias_causa ["ALUMNOS"]
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y versión 3
    Entonces la respuesta es 422 con el detail «Clasifique la causa y la acción de cada indicador con al menos una categoría.»
    Y el registro de abet.api trae una línea ERROR con evento=declaracion_r18_rechazada, sqlstate=23514 y restriccion=ck_r18_declaracion_pi_clasificacion
    Y ninguna línea del registro trae «ALUMNOS»
    Y abet.r18_declaracion no trae filas de 999001

  @spec022 @corte1 @US-264
  Escenario: La ruta 29 trae las categorías del borrador y de la declaración, y reclasificar el borrador no desactualiza la declaración
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que el borrador de 999001 está en la versión 3 con los textos del borrador completo
    Y que el borrador de 999001 trae los PI 1.1 y 2.1 clasificados
    Y que 999001 tiene su análisis declarado con la versión 3 del borrador
    Y que después el borrador de 999001 pasa a la versión 4 con el PI 2.1 en categorias_causa ["ARTICULACION_CURRICULAR"] y categorias_accion ["CONTENIDO"]
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces declaracion trae en el PI 2.1 categorias_causa ["ALUMNOS"] y categorias_accion ["METODOLOGIA"]
    Y borrador trae en el PI 2.1 categorias_causa ["ARTICULACION_CURRICULAR"] y categorias_accion ["CONTENIDO"]
    Y desactualizada es falso
    # BR-R18-21 no cambia. La vigencia compara las secciones, las cargas, los R-17 y las cifras, y las categorías no entran en la foto

  @spec022 @corte1 @US-264
  Esquema del escenario: En un curso de una sección la ruta 29 trae las categorías que el profesor declaró en su R-17
    Dado que 999002 tiene solo la sección 901 con su R-17 completo
    Y que el profesor de 999002 <declaracion>
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999002 en 2026-2
    Entonces indicadores trae en el PI 2.1 las categorías <causa> y <accion> del R-17 de la sección 901
    Y declaracion es nulo
    Y borrador es nulo

    Ejemplos:
      | declaracion                                                                       | causa       | accion                       |
      | clasificó el PI 2.1 con ALUMNOS en la causa y CONTENIDO y METODOLOGIA en la acción | ["ALUMNOS"] | ["CONTENIDO", "METODOLOGIA"] |
      | declaró el PI 2.1 sin clasificar                                                  | []          | []                           |
