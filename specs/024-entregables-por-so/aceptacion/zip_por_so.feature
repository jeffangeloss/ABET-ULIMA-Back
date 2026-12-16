# language: es
#
# Escenarios de aceptación de US-313 de la spec 024-entregables-por-so (épica EP-24, propuesta). La ruta 19 con `so` entrega un
# .zip por SO con las secciones, cada una con su R-17 de ese SO, y con las carpetas que el Portafolio de Medición espera dentro de
# la carpeta del curso: «Reporte de Nivel de Cumplimiento del SO (R18)», «Rúbricas», «Encuesta de Percepción del SO de la
# Asignatura» y «Plan de Mejora (si se requiere)». Blackboard Staging (Learn 4001.9) no crea una carpeta vacía al descomprimir un
# .zip, así que la encuesta y el plan llevan un LEAME.txt breve que se puede borrar (D-120, AD-401). El R-18 y la rúbrica viven en
# zip_por_so_r18.feature y rubricas_del_so.feature.
# Spec: specs/024-entregables-por-so/spec.md, FR-236 a FR-242 y FR-251. Enmienda con fecha a los escenarios de
# specs/012-zip-r17-coordinacion/aceptacion/descarga_del_zip.feature y carpetas_del_zip.feature, que sin so no cambian (FR-230).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes de 99000000 a
# 99999999.
# - 999001 «Curso de prueba R-18» de mundo_022() (tests/cargas_de_prueba.py:769-817), periodo 2026-2, carrera AMB, PI 4.1, 4.2, 5.1
#   y 5.2, secciones 901, 902 y 903 con su R-17 completo y el análisis del curso sin declarar, cuenta coordinacion.curso@example.invalid
#   (fila de asignatura 999001). Mide los SO 4 y 5.
#   Enmienda del 2026-12-15 (J-196, FR-263). El .zip por SO sale solo con el análisis del curso declarado, porque la ruta 19 con so
#   no entrega el .zip si la ruta 22 no entregaría el R-18 del curso. Por eso cada escenario que espera un .zip declara el análisis
#   después de sus «Dado», y el .zip trae siempre la carpeta del R-18. Los rechazos sin análisis declarado viven en zip_por_so_r18.feature.
# - 450010 «Gestión Sostenible de Residuos» (db/datos/varias_secciones_2026_2_inventado.sql), periodo 2026-2, secciones 410 y 412
#   de docente.varias@example.invalid, PI 2.1 y 2.2 (SO 2) y 5.1 (SO 5), coordinación coord.450010@example.invalid (fila de
#   asignatura 450010). Mide los SO 2 y 5. Sus R-17 son provisionales (conjunto de reglas del arnés en BORRADOR).
# - 5643 «Química General» de la siembra de Química de 2026-1, secciones 701 a 704, solo PI 6.1 (IND-2026), cuenta
#   coordinador.quimica@example.invalid. Mide el SO 6. Sus R-17 son provisionales (R-2026-BORRADOR).
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ (test_descarga_del_zip_feature.py y test_carpetas_del_zip_feature.py) y
#   se reutilizan con el mismo texto. «(paso nuevo)» marca el que no existe en develop y «(paso ampliado)» el que existe y admite
#   ahora so o los datos nuevos.
# - «Las entradas del .zip» son los nombres que lee zipfile del cuerpo de la respuesta, sin escribir el .zip en el repositorio. Las
#   entradas de R-17 son las de las secciones y van primero, en orden de número de sección. Después van el R-18, la rúbrica y los
#   avisos en un orden fijo (FR-238): R-18, rúbrica, encuesta y plan de mejora. El .zip no escribe entradas de directorio.
# - Las carpetas del Portafolio son constantes de abet_carga/r17_zip.py (FR-239), fijadas por Jefferson al cerrar D-118 el 2026-12-15. Las cuatro:
#     Reporte de Nivel de Cumplimiento del SO (R18)
#     Rúbricas
#     Encuesta de Percepción del SO de la Asignatura
#     Plan de Mejora (si se requiere)
# - Textos de FR-240 y FR-242 sin la marca «(propuesta)», que entran a specs/020-textos-sin-ia/textos.md (FR-258).
# - verificar: FR-240 da la plantilla «Esta carpeta es para {uso}.» y no fija el {uso}. Este archivo usa «la encuesta de percepción
#   del SO de la asignatura» y «el plan de mejora, si se requiere», y la revisión de la spec decide los dos.
# - verificar: los nombres de los R-17 de 999001 salen sin _PROVISIONAL porque R-PRUEBA-022 es aprobado y completo
#   (tests/cargas_de_prueba.py:790). Si el arnés usa un conjunto en BORRADOR, cada nombre suma _PROVISIONAL después de _SO{n}.

Característica: Un .zip por SO con las secciones y las carpetas del curso
  Como coordinación, quiero un .zip por SO del curso que traiga las secciones con su R-17 de ese SO y las carpetas que el
  Portafolio espera, para subirlo en la carpeta del curso dentro de la carpeta de su SO.

  # ---------------------------------------------------------------------------------------------------------------
  # El .zip del SO y su nombre (FR-236, FR-237)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-313
  Esquema del escenario: El .zip del SO trae sus secciones y se llama con el SO
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=<so>
    Entonces la respuesta es 200 con el tipo application/zip
    # (paso ampliado) el paso de la 012 admite el nombre con « (SO N)»
    Y la cabecera Content-Disposition trae attachment, filename R017_999001_2026-2_SO<so>.zip y filename* con «999001 CURSO DE PRUEBA R-18 (SO <so>).zip» en UTF-8
    Y las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff
    # (paso nuevo)
    Y las entradas del .zip son, en este orden, «901/R017_999001_901_2026-2_SO<so>.xlsx», «902/R017_999001_902_2026-2_SO<so>.xlsx», «903/R017_999001_903_2026-2_SO<so>.xlsx», «Reporte de Nivel de Cumplimiento del SO (R18)/R018_999001_2026-2_SO<so>.xlsx», «Rúbricas/RUBRICA_999001_2026-2_SO<so>.xlsx», «Encuesta de Percepción del SO de la Asignatura/LEAME.txt» y «Plan de Mejora (si se requiere)/LEAME.txt»
    # (paso nuevo)
    Y ninguna entrada del .zip termina en «/»
    # (paso nuevo)
    Y cada R-17 del .zip trae en B15 «Student Outcome (SO) <so>» y en la columna B del bloque I solo los PI <pis>
    Y el nombre del .zip está en NFC

    Ejemplos:
      | so | pis       |
      | 4  | 4.1 y 4.2 |
      | 5  | 5.1 y 5.2 |

  # La coordinación del curso de dos SO que más usa P7: las dos secciones de 450010 y los dos SO del humo.
  @spec024 @corte1 @US-313
  Esquema del escenario: El .zip de cada SO de 450010 trae la 410 y la 412 con los PI de su SO
    # (paso nuevo)
    Dado la 410 y la 412 de 450010 en 2026-2 con su R-17 listo
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coord.450010@example.invalid" declaró el análisis de 450010 en 2026-2
    Cuando coord.450010@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=450010&so=<so>
    Entonces la respuesta es 200 con el tipo application/zip
    Y la cabecera Content-Disposition trae attachment, filename R017_450010_2026-2_SO<so>.zip y filename* con «450010 GESTIÓN SOSTENIBLE DE RESIDUOS (SO <so>).zip» en UTF-8
    # (paso nuevo)
    Y las entradas de R-17 del .zip son «410/R017_450010_410_2026-2_SO<so>_PROVISIONAL.xlsx» y «412/R017_450010_412_2026-2_SO<so>_PROVISIONAL.xlsx», en ese orden
    # (paso nuevo)
    Y cada R-17 del .zip trae en B15 «Student Outcome (SO) <so>» y en la columna B del bloque I solo los PI <pis>

    Ejemplos:
      | so | pis       |
      | 2  | 2.1 y 2.2 |
      | 5  | 5.1       |

  # ---------------------------------------------------------------------------------------------------------------
  # Las carpetas sin contenido (FR-240, D-120, AD-401)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-313
  Esquema del escenario: La encuesta y el plan de mejora traen un LEAME.txt breve con BOM
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    # (paso nuevo)
    Entonces la entrada «<carpeta>/LEAME.txt» dice «Esta carpeta es para <uso>. Blackboard no crea carpetas vacías, por eso viene con este archivo. Puede borrarlo.»
    # (paso nuevo)
    Y la entrada «<carpeta>/LEAME.txt» empieza con los bytes EF BB BF y se decodifica como UTF-8
    # (paso nuevo)
    Y la entrada «<carpeta>/LEAME.txt» no trae un correo, un número de ocho cifras ni un nombre de persona

    Ejemplos:
      | carpeta                                          | uso                                                |
      | Encuesta de Percepción del SO de la Asignatura   | la encuesta de percepción del SO de la asignatura  |
      | Plan de Mejora (si se requiere)                  | el plan de mejora, si se requiere                  |

  # Blackboard Staging no crea una carpeta que no trae ningún archivo, así que ninguna carpeta del .zip queda sin uno (prueba del
  # 2026-12-15, Entregables/prueba_zip_staging/carpetas_por_so/).
  @spec024 @corte1 @US-313
  Escenario: Ninguna carpeta del .zip queda sin un archivo
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    # (paso nuevo)
    Entonces cada carpeta que nombran las entradas del .zip, cada prefijo de ruta antes de una «/», contiene al menos un archivo
    # (paso nuevo)
    Y las carpetas del .zip son «901», «902», «903», «Reporte de Nivel de Cumplimiento del SO (R18)», «Rúbricas», «Encuesta de Percepción del SO de la Asignatura» y «Plan de Mejora (si se requiere)»
    # (paso nuevo)
    Y el .zip no trae entradas de directorio

  # La lista CARPETAS_CON_AVISO se vacía sin tocar el resto del armado (FR-240), si Blackboard cambia y crea carpetas vacías.
  @spec024 @corte1 @US-313
  Escenario: Con la lista CARPETAS_CON_AVISO vacía el .zip sale sin esas dos carpetas y el resto igual
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    # (paso nuevo)
    Y la lista CARPETAS_CON_AVISO vacía en la prueba
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    # (paso nuevo)
    Entonces las entradas del .zip son, en este orden, «901/R017_999001_901_2026-2_SO4.xlsx», «902/R017_999001_902_2026-2_SO4.xlsx», «903/R017_999001_903_2026-2_SO4.xlsx», «Reporte de Nivel de Cumplimiento del SO (R18)/R018_999001_2026-2_SO4.xlsx» y «Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx»

  # ---------------------------------------------------------------------------------------------------------------
  # Un curso de un solo SO (J-194, J-197)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-313
  Escenario: Un curso de un solo SO tiene la misma forma con so y lleva el SO en el nombre
    Dado una base desechable con la siembra de Química de 2026-1
    # (paso nuevo) el R-18 exige que todas las secciones que ve la cuenta tengan su R-17 listo, y coordinador.quimica ve la 701 a la 704
    Y las secciones 701 a 704 de 5643 en 2026-1 con su R-17 listo
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinador.quimica@example.invalid" declaró el análisis de 5643 en 2026-1
    Cuando coordinador.quimica@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-1&asignatura=5643&so=6
    Entonces la respuesta es 200 con el tipo application/zip
    Y la cabecera Content-Disposition trae attachment, filename R017_5643_2026-1_SO6.zip y filename* con «5643 QUÍMICA GENERAL (SO 6).zip» en UTF-8
    # (paso nuevo)
    Y las entradas del .zip son, en este orden, «701/R017_5643_701_2026-1_SO6_PROVISIONAL.xlsx», «702/R017_5643_702_2026-1_SO6_PROVISIONAL.xlsx», «703/R017_5643_703_2026-1_SO6_PROVISIONAL.xlsx», «704/R017_5643_704_2026-1_SO6_PROVISIONAL.xlsx», «Reporte de Nivel de Cumplimiento del SO (R18)/R018_5643_2026-1_SO6_PROVISIONAL.xlsx», «Rúbricas/LEAME.txt», «Encuesta de Percepción del SO de la Asignatura/LEAME.txt» y «Plan de Mejora (si se requiere)/LEAME.txt»
    # (paso nuevo)
    Y la entrada «Rúbricas/LEAME.txt» dice «Las rúbricas de este SO todavía no están en el sistema. Suba aquí la rúbrica general y las específicas del curso.»
    # (paso nuevo)
    Y el .zip trae la entrada «Reporte de Nivel de Cumplimiento del SO (R18)/R018_5643_2026-1_SO6_PROVISIONAL.xlsx»

  # ---------------------------------------------------------------------------------------------------------------
  # La sección cuya carga no trae el SO pedido y el curso con dos carreras (FR-241, FR-263, AD-395)
  # ---------------------------------------------------------------------------------------------------------------

  # La 412 de 450010 sube un export con solo la columna del PI 5.1 y es de Industrial, así que el curso tiene cargas de dos carreras
  # en el periodo. La ruta 22 no mezcla carreras en un R-18, y desde la enmienda del 2026-12-15 el .zip del SO no sale sin él. La
  # omisión de FR-241 sigue probada en zip_por_so_r18.feature («El R-18 se arma con todas las secciones del curso aunque una quede
  # omitida del .zip») y en tests/test_api_so_024.py::test_fr_241.
  @spec024 @corte1 @US-313
  Esquema del escenario: Con cargas de dos carreras el .zip del SO no sale y la cabecera dice VARIAS_CARRERAS
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo y la 412 con su R-17 listo y una carga que mide solo el PI 5.1
    Cuando coord.450010@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=450010&so=<so>
    Entonces la respuesta es 409 con «El .zip del SO <so> necesita el R-18 del curso. El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.»
    # (paso nuevo)
    Y la cabecera X-ABET-R18 es VARIAS_CARRERAS
    Y la respuesta no trae cuerpo .zip
    # (paso nuevo)
    Y el registro abet.api no trae ninguna línea con evento=descarga_r17

    Ejemplos:
      | so |
      | 2  |
      | 5  |

  # Sin ninguna sección en el .zip la respuesta es el 409 de hoy, también cuando todas se omiten por el SO.
  @spec024 @corte1 @US-313
  Esquema del escenario: Sin ninguna sección en el .zip la respuesta es el 409 de hoy
    # (paso nuevo)
    Dado <caso>
    Cuando coord.450010@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=450010&so=2
    Entonces la respuesta es 409 con «Ninguna sección del curso tiene R-17 listo en el periodo.»
    Y la respuesta no trae cuerpo .zip

    Ejemplos:
      | caso                                                                                                  |
      | la 410 y la 412 de 450010 con carga PUBLICADA y sin declaración vigente                               |
      | la 410 y la 412 de 450010 con su R-17 listo y cargas que miden solo el PI 5.1                         |

  # ---------------------------------------------------------------------------------------------------------------
  # El corte del nombre (FR-236, J-194)
  # ---------------------------------------------------------------------------------------------------------------

  # La base mide 100 menos lo que ocupa « (SO N)», y el nombre entero antes de «.zip» queda en 100 caracteres como máximo, que es el
  # tope de la lista cerrada de J-193. Con SO 4 el sufijo ocupa 7 caracteres y con SO 12 ocupa 8.
  @spec024 @corte1 @US-313
  Esquema del escenario: Un nombre largo se corta sin perder el código ni « (SO N)»
    Dado la asignatura 9999 con un nombre inventado de 150 letras «ß»
    # (paso ampliado) el paso de la 012 admite «con so <n>»
    Cuando se arma el nombre del .zip con so <so>
    Entonces el nombre tiene 100 caracteres antes de «.zip» y empieza con «9999 SS»
    Y el nombre termina en « (SO <so>)» antes de «.zip»
    Y el corte se hace después de pasar a mayúsculas

    Ejemplos:
      | so |
      | 4  |
      | 12 |
      | 20 |

  # La base se corta a 93 caracteres y su último carácter es un espacio, que se quita antes de sumar « (SO 4)».
  @spec024 @corte1 @US-313
  Escenario: El corte que cae en un espacio lo quita antes de sumar el SO
    # (paso nuevo)
    Dado la asignatura 9999 con un nombre inventado de 87 letras «X», un espacio y 50 letras «Y»
    Cuando se arma el nombre del .zip con so 4
    Entonces el nombre tiene 99 caracteres antes de «.zip» y empieza con «9999 XXX»
    Y el nombre termina en «X (SO 4)» antes de «.zip»
    Y el nombre no trae un punto ni un espacio antes de « (SO 4)»

  @spec024 @corte1 @US-313
  Esquema del escenario: El nombre con so se limpia como el de hoy
    Dado la asignatura 9999 «<nombre>»
    Cuando se arma el nombre del .zip con so 4
    Entonces el nombre es «<nombre_del_zip>»
    Y el nombre no trae «/» ni «\», no empieza con «.» y no tiene un punto ni un espacio antes de «.zip»

    Ejemplos:
      | nombre                          | nombre_del_zip                          |
      | Física / Química                | 9999 FÍSICA QUÍMICA (SO 4).zip          |
      | Curso con punto final.          | 9999 CURSO CON PUNTO FINAL (SO 4).zip   |
      | ../../salir                     | 9999 .. .. SALIR (SO 4).zip             |

  # ---------------------------------------------------------------------------------------------------------------
  # El armado del .zip (FR-238, FR-239, AD-397)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-313
  Escenario: Las secciones van primero en orden de número y después el R-18, la rúbrica y los avisos
    # (paso ampliado) el paso de la 012 recibe pares (ruta, bytes) y no solo R-17
    Dado los R-17 de las secciones 1001, 9 y 701 de 9999 en 2026-1 con so 4, el R-18, la rúbrica y los dos avisos
    Cuando se arma el .zip
    Entonces las entradas son «9/R017_9999_9_2026-1_SO4.xlsx», «701/R017_9999_701_2026-1_SO4.xlsx», «1001/R017_9999_1001_2026-1_SO4.xlsx», «Reporte de Nivel de Cumplimiento del SO (R18)/R018_9999_2026-1_SO4.xlsx», «Rúbricas/RUBRICA_9999_2026-1_SO4.xlsx», «Encuesta de Percepción del SO de la Asignatura/LEAME.txt» y «Plan de Mejora (si se requiere)/LEAME.txt», en ese orden
    # (paso nuevo)
    Y el .zip no trae entradas de directorio

  @spec024 @corte1 @US-313
  Escenario: Una ruta repetida rechaza el armado
    # (paso nuevo)
    Dado dos entradas con la ruta «701/R017_9999_701_2026-1_SO4.xlsx»
    Cuando se arma el .zip
    # (paso nuevo)
    Entonces el armado falla con un ValueError y no entrega ningún .zip

  @spec024 @corte1 @US-313
  Esquema del escenario: Los nombres de las carpetas son constantes y pasan por _parte_segura
    # (paso nuevo)
    Dado la constante <constante> de abet_carga/r17_zip.py
    # (paso nuevo)
    Cuando se pasa su valor por _parte_segura
    # (paso nuevo)
    Entonces el valor es «<carpeta>» y _parte_segura no lo rechaza

    Ejemplos:
      | constante          | carpeta                                          |
      | CARPETA_R18        | Reporte de Nivel de Cumplimiento del SO (R18)    |
      | CARPETA_RUBRICAS   | Rúbricas                                         |
      | CARPETA_ENCUESTA   | Encuesta de Percepción del SO de la Asignatura   |
      | CARPETA_PLAN       | Plan de Mejora (si se requiere)                  |
    # verificar: los nombres de las constantes (CARPETA_R18, CARPETA_RUBRICAS, CARPETA_ENCUESTA y CARPETA_PLAN) son propuesta de
    # este archivo; FR-239 dice «constantes de abet_carga/r17_zip.py» sin fijar sus identificadores.

  # ---------------------------------------------------------------------------------------------------------------
  # El tope de 4 000 000 bytes (FR-242, AD-405)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-313
  Esquema del escenario: Un .zip más grande que el tope responde 413 con un texto que nombra el SO
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    # (paso nuevo)
    Y el tope del .zip de 999001 bajado en la prueba, de modo que el .zip entero supera 4 000 000 bytes
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001<consulta>
    Entonces la respuesta es 413 con «<detalle>»
    Y la respuesta no trae cuerpo .zip

    Ejemplos:
      | consulta | detalle                                                                                                        |
      | &so=4    | El .zip del SO 4 supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas. |
      | &so=5    | El .zip del SO 5 supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas. |
      |          | El .zip del curso supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas. |

  # El tope se mide con el R-18, la rúbrica y los avisos dentro, y ninguno se quita para caber.
  @spec024 @corte1 @US-313
  Escenario: El tope se mide con la rúbrica y los avisos dentro y no se quitan para caber
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    # (paso nuevo)
    Y el tope del .zip de 999001 bajado a la suma de los bytes de los tres R-17 del SO 4, de modo que solo los R-17 caben
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    Entonces la respuesta es 413 con «El .zip del SO 4 supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas.»
    Y la respuesta no trae cuerpo .zip

  # ---------------------------------------------------------------------------------------------------------------
  # Datos de personas, registro y determinismo (FR-251, SC-152)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-313
  Escenario: Ningún nombre ni aviso trae datos de personas
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    Entonces ningún nombre de entrada ni el nombre del .zip traen un correo, «Profesor Inventado» ni un número de ocho cifras
    # (paso nuevo)
    Y cada LEAME.txt del .zip no trae un correo, un número de ocho cifras ni un nombre de la lista inventada
    # (paso nuevo)
    Y la entrada «Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx» no trae en ninguna celda un correo, un número de ocho cifras ni «Profesor Inventado»
    # no se afirma que el .zip entero esté libre de nombres: el contenido de cada R-17 sigue con los datos de personas que ya
    # entrega la ruta 7 (D-65 de la 012, SC-152).

  @spec024 @corte1 @US-313
  Escenario: La descarga es de solo lectura y el registro lleva el SO sin datos de personas
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    Entonces la transacción de la ruta es READ ONLY con REPEATABLE READ y la base no gana ninguna fila
    # (paso nuevo)
    Y el registro abet.api trae una línea con evento=descarga_r17, periodo 2026-2, asignatura 999001, so 4, incluidas 901, 902 y 903 y omitidas ninguna
    Y esa línea no trae correos, nombres de personas ni números de ocho cifras

  @spec024 @corte1 @US-313
  Escenario: Dos descargas del mismo SO traen las mismas entradas en el mismo orden
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso de la enmienda del 2026-12-15, FR-263)
    Y que "coordinacion.curso@example.invalid" declaró el análisis de 999001 en 2026-2
    # (paso nuevo)
    Cuando coordinacion.curso@example.invalid pide el .zip del SO 4 de 999001 en 2026-2 dos veces
    Entonces las dos traen las mismas entradas en el mismo orden
    Y la prueba no compara los bytes, porque openpyxl escribe la hora en cada libro
