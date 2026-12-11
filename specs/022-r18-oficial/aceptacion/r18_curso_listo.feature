# language: es
#
# Escenarios de aceptación de US-260 y US-261 de la spec 022-r18-oficial (épica EP-22, propuesta). La ruta 29 dice si un
# curso está listo para el R-18 oficial, que es el reporte de medición de los indicadores de desempeño (performance
# indicators, PI) de un curso en un periodo. El curso está listo cuando todas sus secciones tienen el R-17 completo, que es
# el reporte de medición de una sección, y cuando el sistema puede armar las cifras del curso con una sola meta. Un curso de
# una sección queda completo con su R-17 (J-172), y entonces el análisis del curso es la declaración vigente de esa sección.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000000 a 99999999.
#
# Vocabulario de los pasos.
# - La API es la interfaz de programación del Back. La ruta 29 es GET /api/r18 con los parámetros periodo y asignatura, los
#   dos obligatorios (propuesta, cambio de diseño 3 de decisiones_lider.md). Las rutas 30 y 31 son PUT /api/r18/borrador y
#   POST /api/r18/declaracion con la misma consulta, y la ruta 22 es GET /api/resumen-curso/r18.xlsx.
# - Los nombres de las claves de la respuesta de la ruta 29 son propuesta y los fija plan.md. Son periodo, asignatura,
#   listo, faltan, total, una_seccion, bloqueo, secciones (numero, listo y motivo de cada una), indicadores (pi, tipo,
#   calificados, logrados, logro_pct, meta_pct y semaforo), borrador, declaracion, desactualizada, puede_editar y
#   tope_por_campo. bloqueo es nulo o uno de CURSO_DE_VARIAS_CARRERAS, REGLAS_DISTINTAS y MAS_DE_44_SECCIONES.
# - Un R-17 completo es el «listo» de r17.disponibilidad() (abet_carga/r17.py:277-297), que pide una carga PUBLICADA con PI,
#   a lo sumo seis PI (TOPE_DE_PI, abet_carga/r17.py:125) y una declaración vigente completa (BR-R17-12). Sus tres motivos
#   de no listo son SIN_CARGA_PUBLICADA, SUPERA_PLANTILLA y DECLARACION_PENDIENTE (abet_carga/r17.py:262-266).
# - Las secciones del curso son las de abet.seccion del curso en el periodo que ve la cuenta, por
#   permisos.secciones_visibles() filtradas por asignatura (app/permisos.py:134, como app/rutas/resumen_curso.py:204-205). Una
#   sección sin profesor y sin carga cuenta como R-17 faltante.
# - El periodo es 2026-2 y la carrera es AMB, con nivel esperado 3 y meta de logro de 70,0 %. El curso 999001 «Curso de
#   prueba R-18» tiene las secciones 901, 902 y 903, los PI 1.1 y 2.1 en su plan de medición, las cargas PUBLICADA 501, 502 y
#   503 y las declaraciones vigentes del R-17 701, 702 y 703. El curso 999002 «Curso de prueba de una sección» tiene la sección
#   901, su carga PUBLICADA 601, su declaración vigente 801, hecha el 2026-12-05 a las 10:15 hora de Lima, y los mismos dos
#   PI. 999003 y 999009 son otros cursos.
# - Cifras de 999001 por sección, en el orden 901, 902 y 903, como logrados de calificados.
#   PI 1.1 con 15 de 20 (75,0 %), 6 de 10 (60,0 %) y 9 de 10 (90,0 %), que suman 30 de 40 (75,0 %) en el curso.
#   PI 2.1 con 10 de 20 (50,0 %), 5 de 10 (50,0 %) y 5 de 10 (50,0 %), que suman 20 de 40 (50,0 %) en el curso.
#   Con la meta de 70,0 %, el PI 1.1 llega a la meta y el PI 2.1 no. Cifras de 999002 en su única sección, PI 1.1 con 10 de 12
#   (83,3 %) y PI 2.1 con 6 de 12 (50,0 %).
# - El tipo de cada PI del curso sale de resultados.en_meta() sobre el logro y la meta del curso (abet_carga/resultados.py:57),
#   sin el corte rojo, que cifras_del_curso() no trae (cambio de diseño 4). Llega a la meta es BUENA_PRACTICA con semáforo
#   VERDE, y no llega es OPORTUNIDAD_MEJORA con semáforo ROJO, como tipo_de_registro() (abet_carga/resultados.py:101-107). La
#   meta y el logro del curso quedan nulos cuando las cargas no coinciden (_CIFRAS_DEL_CURSO, abet_carga/resultados.py:148-175).
# - Cuentas. «coordinacion.curso@example.invalid» es COORDINADOR activa con una fila de asignatura 999001 en 2026-2 en
#   acceso.coordinacion_alcance. «direccion.amb@example.invalid» es COORDINADOR activa con una fila de carrera AMB, cuyo plan
#   de estudios vigente en 2026-2 trae 999001 y 999002. «coordinacion.otra@example.invalid» es COORDINADOR activa con una fila
#   de asignatura 999003. «profesor.901@example.invalid» es PROFESOR de la sección 901 de 999001, y
#   «profesor.999002@example.invalid» es PROFESOR de la sección 901 de 999002.
# - Un 409 o un 422 responde solo {"detail": mensaje} (app/configuracion.py:187-189), sin código, así que los escenarios
#   comprueban el texto del detail. Un periodo ausente se trata como mal formado, porque las rutas 29 a 31 no toman el periodo
#   vigente por omisión (cambio de diseño 3). Los textos entre «» son propuesta y entran a specs/020-textos-sin-ia/textos.md antes de
#   construirse. Los de errores que ya existen son los de app/permisos.py:48 y app/configuracion.py:27-30.

Característica: Curso listo para el R-18 oficial
  La coordinación del curso consulta cuántos R-17 de las secciones están completos y por qué falta cada uno, para pedir la
  declaración pendiente antes de escribir o descargar el R-18 oficial. Un curso de una sección queda completo con su R-17.

  @spec022 @corte1 @US-260
  Escenario: Un curso con sus tres R-17 completos queda listo
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 200 con listo verdadero, faltan 0, total 3, una_seccion falso y bloqueo nulo
    Y secciones trae la 901, la 902 y la 903, cada una con listo verdadero y motivo nulo
    Y puede_editar es verdadero

  @spec022 @corte1 @US-260
  Esquema del escenario: Una sección sin R-17 completo deja el curso pendiente y dice el motivo
    Dado que las secciones 901 y 902 de 999001 tienen el R-17 completo y la 903 tiene <estado>
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta es 200 con listo falso, faltan 1 y total 3
    Y la 903 trae listo falso y motivo <motivo>
    Y la 901 y la 902 traen listo verdadero y motivo nulo
    Y puede_editar es falso

    Ejemplos:
      | estado                                                    | motivo                |
      | su carga 503 PUBLICADA sin declaración vigente del R-17   | DECLARACION_PENDIENTE |
      | su carga 503 RECHAZADA y ninguna carga PUBLICADA          | SIN_CARGA_PUBLICADA   |

  @spec022 @corte1 @US-260
  Escenario: Una sección sin profesor suma al total y cuenta como faltante
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que 999001 suma la sección 904 sin fila en acceso.docente_seccion y sin carga
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo falso, faltan 1 y total 4
    Y la 904 trae motivo SIN_CARGA_PUBLICADA

  @spec022 @corte1 @US-260
  Escenario: Ninguna sección completa deja el curso en cero de tres
    Dado que ninguna de las tres secciones de 999001 tiene una carga PUBLICADA
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo falso, faltan 3 y total 3
    Y la 901, la 902 y la 903 traen motivo SIN_CARGA_PUBLICADA

  @spec022 @corte1 @US-260
  Escenario: Un plan de siete PI deja todas las secciones sin R-17 completo
    Dado que el plan de medición de 999001 en 2026-2 mide siete PI y las tres secciones tienen carga PUBLICADA y declaración
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo falso, faltan 3 y total 3
    Y la 901, la 902 y la 903 traen motivo SUPERA_PLANTILLA

  @spec022 @corte1 @US-260
  Escenario: La ruta 29 trae por PI el logro del curso, la meta y el tipo que fija la meta
    Dado que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo con las cifras de los datos compartidos
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces indicadores trae el PI 1.1 con calificados 40, logrados 30, logro_pct 75.0, meta_pct 70.0, tipo BUENA_PRACTICA y semáforo VERDE
    # 30 de 40 = 75,0 %, que es mayor o igual que la meta de 70,0 %
    Y trae el PI 2.1 con calificados 40, logrados 20, logro_pct 50.0, meta_pct 70.0, tipo OPORTUNIDAD_MEJORA y semáforo ROJO
    # 20 de 40 = 50,0 %, que es menor que la meta de 70,0 %

  @spec022 @corte1 @US-260
  Escenario: Un PI sin calificados en el curso no lleva fila
    Dado que ninguna sección de 999001 tiene mediciones calificadas del PI 2.1 y las tres secciones tienen el R-17 completo
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo verdadero
    Y indicadores trae solo el PI 1.1 y ninguna fila del PI 2.1

  @spec022 @corte1 @US-260
  Esquema del escenario: Reglas distintas entre las cargas dejan el curso sin cifras del curso
    Dado que las tres secciones de 999001 tienen el R-17 completo y la carga 502 de la 902 usa un conjunto de reglas de AMB con <regla>
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta es 200 con listo falso, faltan 0 y bloqueo REGLAS_DISTINTAS
    Y indicadores trae tipo nulo en los PI 1.1 y 2.1, porque falta la meta o el logro del curso
    # con metas distintas la meta del curso queda nula, y con niveles esperados distintos quedan nulos los logrados y el logro

    Ejemplos:
      | regla                                |
      | una meta de logro de 75,0 %          |
      | un nivel esperado de 2               |

  @spec022 @corte1 @US-260
  Escenario: Cargas de más de una carrera dejan el curso bloqueado
    Dado que la sección 902 de 999001 tiene una carga PUBLICADA de la carrera IND y las otras dos son de AMB
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta es 200 con listo falso y bloqueo CURSO_DE_VARIAS_CARRERAS

  @spec022 @corte1 @US-260
  Escenario: Un curso con 45 secciones queda bloqueado porque el libro admite 44 por indicador
    Dado que 999001 tiene 45 secciones en 2026-2, todas con el R-17 completo
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta es 200 con listo falso, faltan 0, total 45 y bloqueo MAS_DE_44_SECCIONES
    # la ampliación de los bloques de 44 secciones queda para después (J-175)

  @spec022 @corte1 @US-260
  Escenario: Un curso fuera del alcance y uno sin secciones responden 409 con el mismo detail
    Dado que "coordinacion.otra@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y solo el curso 999003 en su alcance
    Y que 999001 tiene tres secciones en 2026-2 y 999009 no tiene ninguna
    Cuando pide la ruta 29 con asignatura "999001" y después con asignatura "999009", los dos en 2026-2
    Entonces las dos respuestas son 409 con el detail «Ninguna sección del curso está a su cargo en el periodo.»
    # J-106, como el 409 de app/rutas/resumen_curso.py:84. El texto no repite «carga publicada»
    Y ninguna de las dos trae número de secciones ni la palabra «completos»

  @spec022 @corte1 @US-260
  Escenario: El profesor recibe 403 en la ruta 29
    Dado que "profesor.901@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Cuando pide la ruta 29 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 403 con el detail «Esta página es de la Coordinación.»
    Y la API no llama a permisos.secciones_visibles

  @spec022 @corte1 @US-260
  Esquema del escenario: Un pedido mal formado responde 422 con el mismo texto de la ruta 22
    Dado que "coordinacion.curso@example.invalid" tiene la sesión iniciada con rol "COORDINADOR"
    Cuando pide la ruta 29 con <consulta>
    Entonces la respuesta es 422 con el detail <detail>

    Ejemplos:
      | consulta                                  | detail                                                          |
      | solo asignatura "999001"                  | «El periodo no tiene la forma AAAA-C.»                          |
      | periodo "2026-3" y asignatura "999001"    | «El periodo no tiene la forma AAAA-C.»                          |
      | solo periodo "2026-2"                     | «La asignatura no tiene la forma de un código de 4 o 6 cifras.» |
      | periodo "2026-2" y asignatura "99900"     | «La asignatura no tiene la forma de un código de 4 o 6 cifras.» |

  @spec022 @corte1 @US-260
  Escenario: Sin sesión la ruta 29 responde 401 y no lee nada
    Cuando una petición sin cookie de sesión pide la ruta 29 con periodo "2026-2" y asignatura "999001"
    Entonces la respuesta es 401 con el detail «La sesión venció. Ingrese otra vez.»
    # app/sesion.py:56 y :180

  @spec022 @corte1 @US-261
  Escenario: El curso de una sección queda completo con su R-17
    Dado que 999002 tiene solo la sección 901, con su carga PUBLICADA y su declaración vigente completa
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999002 en 2026-2
    Entonces la respuesta es 200 con listo verdadero, una_seccion verdadero, faltan 0 y total 1
    Y puede_editar es falso y borrador es nulo
    Y desactualizada es falso

  @spec022 @corte1 @US-261
  Escenario: La ruta 29 trae la declaración vigente del R-17 como análisis del curso de una sección
    Dado que la declaración vigente 801 de la carga 601 trae el PI 1.1 como BUENA_PRACTICA con la causa «Los ejercicios guiados de cada clase sostienen el logro.» y la acción «Mantener los ejercicios guiados y compartirlos con las demás secciones.»
    Y que trae el PI 2.1 como OPORTUNIDAD_MEJORA con la causa «Las rúbricas del informe final llegan tarde a los estudiantes.» y la acción «Entregar la rúbrica en la primera semana del ciclo.»
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999002 en 2026-2
    Entonces declaracion trae esos dos indicadores con el mismo tipo, la misma causa y la misma acción
    Y declaracion trae declarada_en «2026-12-05T10:15:00-05:00»
    Y la respuesta no trae el nombre ni el correo de quien declaró

  # 2026-12-11. Renombrado: el título repetía el de p12_entrada_y_estados.feature, que el Front liga a una prueba de Vitest.
  @spec022 @corte1 @US-261
  Escenario: Sin la declaración del profesor la sección única del curso no está completa
    Dado que la sección 901 de 999002 tiene la carga 601 PUBLICADA y ninguna declaración
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999002 en 2026-2
    Entonces la respuesta trae listo falso, una_seccion verdadero, faltan 1 y total 1
    Y la 901 trae motivo DECLARACION_PENDIENTE
    Y declaracion es nulo

  @spec022 @corte1 @US-261
  Escenario: Una declaración nueva del profesor reemplaza al análisis anterior del curso de una sección
    Dado que la carga 601 tiene la declaración 801 y "profesor.999002@example.invalid" declara de nuevo con otra acción en el PI 2.1
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999002 en 2026-2
    Entonces declaracion trae la acción nueva del PI 2.1
    Y abet.mejora_declaracion conserva la declaración 801 con sus filas sin cambios

  @spec022 @corte1 @US-261
  Esquema del escenario: La coordinación no escribe un análisis del curso en un curso de una sección
    Dado que 999002 tiene solo la sección 901 con su R-17 completo
    Y que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR"
    Cuando envía <ruta> para 999002 en 2026-2
    Entonces la respuesta es 409 con el detail «El curso tiene una sola sección y toma el análisis del R-17 de esa sección.»
    Y abet.r18_borrador, abet.r18_borrador_pi, abet.r18_declaracion, abet.r18_declaracion_pi y abet.r18_declaracion_seccion no traen filas de 999002

    Ejemplos:
      | ruta                                                                                              |
      | la ruta 30 con version 0 y el PI 1.1 con tipo BUENA_PRACTICA y causa y acción                      |
      | la ruta 31 con version 1                                                                          |
