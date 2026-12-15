# language: es
#
# Escenarios de aceptación de US-318 de la spec 024-entregables-por-so (épica EP-24, propuesta). P7 «Avance del registro» ofrece en el
# bloque de cada curso un botón por SO, «Descargar el .zip del SO {n}», en lugar de «Descargar los R-17 del curso (.zip)», cuando las
# secciones del curso traen el campo `so` de la ruta 17 y el curso mide al menos un SO (FR-253, J-197). Cada botón pide la ruta 19
# con `so`, avisa si el .zip no trae el R-18 (cabecera X-ABET-R18) y la ayuda dice en qué carpeta del Portafolio se sube cada .zip.
# Spec: specs/024-entregables-por-so/spec.md, FR-253 a FR-256 y SC-150. Enmienda con fecha a
# specs/012-zip-r17-coordinacion/aceptacion/pantalla_zip_en_p7.feature: los escenarios de la 012 «El bloque del curso cuenta los R-17
# listos y ofrece el botón», «El botón descarga el .zip con su nombre y se deshabilita mientras espera», «P7 dice dónde y cómo subir
# el .zip» y «El humo descarga el .zip desde P7» pasan a «(enmendado)» con el texto de este archivo cuando la ruta 17 trae `so`. Sin
# el campo `so` (un Back de la 0.17.0) siguen como están (SC-148).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
# - 450010 «Gestión Sostenible de Residuos», periodo 2026-2, secciones 410 y 412 con r17 listo, `so` [2, 5], cuenta
#   coord.450010@example.invalid (fila de asignatura 450010).
# - 5643 «Química General», periodo 2026-1, secciones 701 y 702 con r17 listo y la 703 y la 704 sin él, `so` [6], cuenta
#   coordinador.quimica@example.invalid.
# - 999001 «Curso de prueba R-18», periodo 2026-2, PI 4.1, 4.2, 5.1 y 5.2, secciones 901, 902 y 903, `so` [4, 5], cuenta
#   coordinacion.curso@example.invalid, solo en el humo.
#
# Vocabulario de los pasos.
# - Los escenarios de pantalla los prueba Vitest en el Front con respuestas simuladas de las rutas 17 y 19 y llevan
#   @delegado_a_vitest. El de Playwright lleva @playwright y corre en el clúster desechable de scripts/api_local.sh --humo-024
#   (FR-261, SC-150).
# - P7 escribe las cifras de la ruta 17 y no las recalcula. Los pasos de la 012 existen en tests/spec012/ del Front y se reutilizan
#   cuando el texto es el mismo.
# - «Con la cabecera X-ABET-R18» es una respuesta simulada de la ruta 19 con esa cabecera. La API y el Front comparten origen por
#   el rewrite, así que P7 la lee sin Access-Control-Expose-Headers (AD-399).
# - Los textos de FR-253 a FR-257 salen de spec.md sin la marca «(propuesta)» y entran a specs/020-textos-sin-ia/textos.md (FR-258).
#   Viven en docs/01-arquitectura/frontend.md.
# - La lista cerrada de J-193 admite en filename* las mayúsculas de la A a la Z, Á, É, Í, Ó, Ú, Ü y Ñ, cifras, espacios y «( ) . , ' -», y
#   100 caracteres como máximo antes de «.zip». «450010 GESTIÓN SOSTENIBLE DE RESIDUOS (SO 2).zip» y
#   «999001 CURSO DE PRUEBA R-18 (SO 4).zip» la cumplen.

Característica: P7 ofrece un .zip por SO y dice dónde subirlo
  Como coordinación, quiero en P7 un botón por cada SO del curso y una ayuda que diga en qué carpeta va cada .zip, para no subir un
  .zip en la carpeta de otro SO.

  # ---------------------------------------------------------------------------------------------------------------
  # Un botón por SO (FR-253)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: Un curso de dos SO trae un botón por SO y no el botón del curso
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Cuando la coordinación abre P7 en 2026-2
    # (paso nuevo)
    Entonces el bloque de 450010 trae los botones «Descargar el .zip del SO 2» y «Descargar el .zip del SO 5», en ese orden
    # (paso nuevo)
    Y el bloque de 450010 no trae el botón «Descargar los R-17 del curso (.zip)»
    Y el bloque de 450010 dice «2 de 2 secciones con R-17 listo.»

  # El curso de un solo SO también recibe su botón por SO, para que el nombre del .zip lleve el SO que va en la carpeta (J-197).
  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: Un curso de un solo SO trae un solo botón por SO
    Dado la respuesta de la ruta 17 con la 701 y la 702 de 5643 con r17 listo, la 703 y la 704 sin él, y so [6] en las cuatro
    Cuando la coordinación abre P7 en 2026-1
    Entonces el bloque de 5643 dice «2 de 4 secciones con R-17 listo.»
    # (paso nuevo)
    Y el bloque de 5643 trae el botón «Descargar el .zip del SO 6» y ningún otro botón de .zip
    # (paso nuevo)
    Y el bloque de 5643 no trae el botón «Descargar los R-17 del curso (.zip)»

  # Un Back de la 0.17.0 ignora so y entrega el archivo completo, así que sin el campo, o con una lista vacía, queda el botón de hoy (AD-403).
  @spec024 @corte1 @US-318 @delegado_a_vitest
  Esquema del escenario: Sin el campo so o con una lista vacía queda el botón de hoy
    Dado la respuesta de la ruta 17 con la 701 y la 702 de 5643 con r17 listo, <caso>
    Cuando la coordinación abre P7 en 2026-1
    Entonces el bloque de 5643 trae el botón «Descargar los R-17 del curso (.zip)»
    # (paso nuevo)
    Y el bloque de 5643 no trae ningún botón «Descargar el .zip del SO»

    Ejemplos:
      | caso                                       |
      | sin la clave so en ninguna sección          |
      | con so [] en las dos secciones              |

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: Un curso sin R-17 listo no ofrece ningún botón
    Dado la respuesta de la ruta 17 con las cuatro secciones de 5643 sin r17 listo y so [6] en las cuatro
    Cuando la coordinación abre P7 en 2026-1
    Entonces el bloque de 5643 dice «Ninguna sección del curso tiene R-17 listo.» y no trae el botón
    # (paso nuevo)
    Y el bloque de 5643 no trae ningún botón «Descargar el .zip del SO»

  # ---------------------------------------------------------------------------------------------------------------
  # La descarga (FR-254)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: El botón del SO descarga su .zip con su nombre y solo él queda en espera
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Y la respuesta de la ruta 19 con so=2, un .zip, filename R017_450010_2026-2_SO2.zip y filename* con «450010 GESTIÓN SOSTENIBLE DE RESIDUOS (SO 2).zip», demorada en la prueba
    Cuando la coordinación pulsa «Descargar el .zip del SO 2»
    # (paso nuevo)
    Entonces la petición de la ruta 19 lleva periodo 2026-2, asignatura 450010 y so 2
    # (paso nuevo)
    Y el botón «Descargar el .zip del SO 2» queda deshabilitado con «Preparando el .zip…»
    # (paso nuevo)
    Y el botón «Descargar el .zip del SO 5» sigue habilitado con su texto
    # (paso ampliado) el paso de la 012 guarda «5643 QUÍMICA GENERAL.zip»
    Y al llegar la respuesta P7 guarda el archivo «450010 GESTIÓN SOSTENIBLE DE RESIDUOS (SO 2).zip» y vuelve a habilitar el botón

  # El respaldo del nombre lleva el SO (FR-254): filename* si cumple J-193, si no filename y si no R017_{asignatura}_{periodo}_SO{n}.zip.
  @spec024 @corte1 @US-318 @delegado_a_vitest
  Esquema del escenario: El nombre de la cabecera que no cumple la lista cerrada no se usa y el respaldo lleva el SO
    Dado la respuesta de la ruta 19 de 450010 en 2026-2 con so=2 y la cabecera <cabecera>
    Cuando la coordinación pulsa «Descargar el .zip del SO 2»
    Entonces P7 guarda el archivo <guardado>

    Ejemplos:
      | cabecera                                                                                                                  | guardado                                              |
      | attachment; filename="R017_450010_2026-2_SO2.zip"                                                                         | R017_450010_2026-2_SO2.zip                            |
      | attachment; filename="R017_450010_2026-2_SO2.zip"; filename*=UTF-8''450010%20GESTI%C3%93N%20SOSTENIBLE%20(SO%202).zip     | 450010 GESTIÓN SOSTENIBLE (SO 2).zip                  |
      | attachment; filename="R017_450010_2026-2_SO2.zip"; filename*=UTF-8''..%2F..%2Fx.zip                                       | R017_450010_2026-2_SO2.zip                            |
      | attachment; filename*=UTF-8''450010%20GESTI%C3%93N%20(SO%202).exe                                                         | R017_450010_2026-2_SO2.zip                            |
      | attachment; filename*=UTF-8''450010%20GESTI%C3%93N%20SOSTENIBLE%20DE%20RESIDUOS%20(SO%202)                                | R017_450010_2026-2_SO2.zip                            |
      | attachment; filename*=UTF-8''450010%5CGESTI%C3%93N%20(SO%202).zip                                                         | R017_450010_2026-2_SO2.zip                            |
      | attachment                                                                                                                | R017_450010_2026-2_SO2.zip                            |

  # ---------------------------------------------------------------------------------------------------------------
  # El aviso del R-18 (FR-255)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Esquema del escenario: Una cabecera X-ABET-R18 distinta de INCLUIDO muestra el aviso del R-18 junto al botón
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Y la respuesta de la ruta 19 con so=<so>, un .zip y la cabecera X-ABET-R18 <cabecera>
    Cuando la coordinación pulsa «Descargar el .zip del SO <so>»
    Entonces P7 guarda el .zip
    # (paso nuevo)
    Y junto al botón del SO <so> dice «<aviso>»

    Ejemplos:
      | so | cabecera         | aviso                                                                                                                                                                      |
      | 2  | SIN_DECLARAR     | Este .zip no trae el R-18 del SO 2, porque el R-18 del curso todavía no se puede descargar. Vea el motivo en «Ver el resumen del curso» y luego en «Ver el R-18 del curso». |
      | 2  | R17_PENDIENTES   | Este .zip no trae el R-18 del SO 2, porque el R-18 del curso todavía no se puede descargar. Vea el motivo en «Ver el resumen del curso» y luego en «Ver el R-18 del curso». |
      | 5  | DESACTUALIZADO   | Este .zip no trae el R-18 del SO 5, porque el R-18 del curso todavía no se puede descargar. Vea el motivo en «Ver el resumen del curso» y luego en «Ver el R-18 del curso». |

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: Con la cabecera X-ABET-R18 en INCLUIDO P7 no muestra el aviso del R-18
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Y la respuesta de la ruta 19 con so=2, un .zip y la cabecera X-ABET-R18 INCLUIDO
    Cuando la coordinación pulsa «Descargar el .zip del SO 2»
    Entonces P7 guarda el .zip
    # (paso nuevo)
    Y P7 no muestra ningún texto que empiece con «Este .zip no trae el R-18»

  # ---------------------------------------------------------------------------------------------------------------
  # Los errores (FR-254)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Esquema del escenario: Un 409, un 413 o un 422 de la ruta 19 se muestra con su detalle y no guarda ningún archivo
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Y la respuesta <codigo> de la ruta 19 con so=2 y «<detalle>»
    Cuando la coordinación pulsa «Descargar el .zip del SO 2»
    Entonces P7 muestra ese detalle junto al botón y no guarda ningún archivo
    # (paso nuevo)
    Y el botón «Descargar el .zip del SO 2» vuelve a habilitarse con su texto

    Ejemplos:
      | codigo | detalle                                                                                                          |
      | 409    | Ninguna sección del curso tiene R-17 listo en el periodo.                                                        |
      | 413    | El .zip del SO 2 supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas.  |
      | 422    | El curso no mide el SO 2 en el periodo.                                                                          |

  # ---------------------------------------------------------------------------------------------------------------
  # La ayuda (FR-256, J-197)
  # ---------------------------------------------------------------------------------------------------------------

  # (enmendado) de «P7 dice dónde y cómo subir el .zip» de la 012. El texto de la 012 decía que la carpeta del curso «lleva el mismo
  # nombre del .zip». Con un .zip por SO esa frase deja de ser verdad y se retira.
  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: P7 dice en qué carpeta se sube cada .zip
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Cuando la coordinación abre P7 en 2026-2
    Entonces junto a los botones dice «Suba cada .zip en el Portafolio de Medición, dentro de la carpeta del curso en la carpeta de su SO. Entre primero a esa carpeta y elija «Cargar paquete ZIP» o, en la versión nueva de Blackboard, «Cargar» y luego «Cargar y descomprimir». Después marque la casilla para sobrescribir el archivo existente con el mismo nombre. Cada sección queda en su propia carpeta.»
    Y no trae ningún enlace mientras D-63 siga abierta

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: La ayuda nueva no dice que la carpeta lleva el nombre del .zip
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Cuando la coordinación abre P7 en 2026-2
    # (paso nuevo)
    Entonces ningún texto de P7 dice «que lleva el mismo nombre del .zip» ni «Si lo sube en otra carpeta, Blackboard crea ahí las carpetas de las secciones»

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: Con R-17 provisionales P7 sigue avisando que el provisional se borra a mano
    Dado la respuesta de la ruta 17 con la 410 de 450010 con r17.listo verdadero y r17.provisional verdadero, y so [2, 5]
    Cuando la coordinación abre P7 en 2026-2
    Entonces P7 trae la franja «Estos R-17 son provisionales. Cuando se publique el definitivo, borre en Blackboard el archivo que termina en _PROVISIONAL.»

  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: El profesor no ve los botones por SO
    Dado docente.varias@example.invalid con sesión
    Cuando abre sus pantallas
    Entonces ninguna trae un botón «Descargar el .zip del SO» y P7 no está en su menú

  # ---------------------------------------------------------------------------------------------------------------
  # Humo con Playwright (FR-261, SC-150)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-318 @playwright
  Escenario: El humo descarga desde P7 los dos .zip de un curso de dos SO
    # (paso nuevo)
    Dado el clúster desechable de scripts/api_local.sh --humo-024 con 999001 midiendo los PI 4.1, 4.2, 5.1 y 5.2, sus tres secciones con R-17 listo y el análisis del curso declarado
    Cuando coordinacion.curso@example.invalid entra, abre P7 en 2026-2 y pulsa «Descargar el .zip del SO 4» y «Descargar el .zip del SO 5»
    # (paso nuevo)
    Entonces el navegador guarda «999001 CURSO DE PRUEBA R-18 (SO 4).zip» y «999001 CURSO DE PRUEBA R-18 (SO 5).zip» en una carpeta temporal fuera del repositorio
    # (paso nuevo)
    Y el primer .zip trae «901/», «902/» y «903/» con R-17 de solo los PI 4.1 y 4.2, «Reporte de Nivel de Cumplimiento del SO (R18)/R018_999001_2026-2_SO4.xlsx» y «Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx»
    # (paso nuevo)
    Y el segundo .zip trae «901/», «902/» y «903/» con R-17 de solo los PI 5.1 y 5.2, «Reporte de Nivel de Cumplimiento del SO (R18)/R018_999001_2026-2_SO5.xlsx» y «Rúbricas/RUBRICA_999001_2026-2_SO5.xlsx»
    # (paso nuevo)
    Y los dos .zip traen «Encuesta de Percepción del SO de la Asignatura/LEAME.txt» y «Plan de Mejora (si se requiere)/LEAME.txt»
    # (paso nuevo)
    Y la prueba anota en su salida la duración de cada descarga, sin fijar un límite
    # verificar: el nombre de los archivos 999001 sin _PROVISIONAL depende de que --humo-024 use un conjunto de reglas aprobado, como
    # R-PRUEBA-022 de mundo_022(). El modo --humo-024 se copia del --humo-022 y suma el SO 4 al plan de 999001 (AD-402).
