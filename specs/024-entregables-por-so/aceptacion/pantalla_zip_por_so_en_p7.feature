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
# Enmienda del 2026-12-15 (J-196 enmendada por Jefferson, «No, es necesario declarar»). La ruta 19 con `so` ya no entrega el .zip sin
# su R-18 y responde el motivo con el código en X-ABET-R18 (FR-263). P7 muestra ese motivo como error, no guarda nada y, con
# SIN_DECLARAR o DESACTUALIZADO, ofrece «Ver el R-18 del curso», que abre P12 (FR-269). Un 200 sin INCLUIDO tampoco se guarda
# (FR-270), y la ayuda avisa antes de pulsar (FR-271). Los escenarios del aviso de FR-255, que se retira, se enmiendan en sitio con su
# título nuevo, y la ayuda y los errores suman lo nuevo. Spec: FR-269 a FR-271 y SC-155.
#
# Enmienda del 2026-12-18 (spec 025, US-382, AD-476 y J-215). P7 suma un botón fijo «Ver el R-18 del curso» en la cabecera de cada tarjeta
# de curso (FR-347 de la spec 025) y retira el que salía bajo el error con SIN_DECLARAR o DESACTUALIZADO, para que la tarjeta no traiga
# dos botones al mismo destino. La salida del error (Error Recovery) es el botón de la cabecera de la misma tarjeta. Los escenarios que
# nombraban el botón bajo el error pasan a exigir que no haya un segundo botón y que la salida sea el de la cabecera, con título nuevo, y
# el título anterior queda en un comentario. El detail del Back no cambia. Spec: líneas fechadas de US-318, FR-269 y FR-270.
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
  # El .zip que no sale sin su R-18 (FR-269 y FR-270, enmienda del 2026-12-15)
  # ---------------------------------------------------------------------------------------------------------------

  # Antes «Una cabecera X-ABET-R18 distinta de INCLUIDO muestra el aviso del R-18 junto al botón», con un .zip guardado. Ahora la ruta
  # 19 rechaza el .zip, y el botón hacia P12 sale solo con los dos códigos que se resuelven declarando el análisis.
  # Cambio del 2026-12-18 (spec 025, AD-476). Antes «Un rechazo del R-18 muestra su motivo y, si falta declarar, ofrece ver el R-18 del
  # curso», con el botón bajo el error en SIN_DECLARAR y DESACTUALIZADO. Ahora ningún código suma un botón bajo el error, y la tarjeta
  # conserva un solo «Ver el R-18 del curso», el de su cabecera.
  @spec024 @corte1 @US-318 @delegado_a_vitest
  Esquema del escenario: Con so el rechazo del R-18 muestra su motivo y la tarjeta conserva un solo botón al R-18 del curso
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    # (paso nuevo)
    Y la respuesta <estado> de la ruta 19 con so=<so>, la cabecera X-ABET-R18 <cabecera> y «<detalle>»
    Cuando la coordinación pulsa «Descargar el .zip del SO <so>»
    Entonces P7 muestra ese detalle junto al botón y no guarda ningún archivo
    # (paso de la enmienda del 2026-12-18)
    Y bajo el error no aparece el botón secundario «Ver el R-18 del curso»
    # (paso de la enmienda del 2026-12-18)
    Y la tarjeta de 450010 trae exactamente un botón «Ver el R-18 del curso», el de su cabecera

    Ejemplos:
      | so | estado | cabecera       | detalle                                                                                                                                     |
      | 2  | 409    | SIN_DECLARAR   | El .zip del SO 2 necesita el R-18 del curso. Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.       |
      | 5  | 409    | DESACTUALIZADO | El .zip del SO 5 necesita el R-18 del curso. El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.      |
      | 2  | 409    | R17_PENDIENTES | El .zip del SO 2 necesita el R-18 del curso. Faltan R-17 del curso en el periodo (completos 1 de 2). El R-18 se arma cuando todos están completos. |
      | 2  | 422    | MAS_DE_SEIS_PI | El .zip del SO 2 necesita el R-18 del curso. El curso mide 7 PI y el R-18 admite hasta 6.                                                   |

  # Cambio del 2026-12-18 (spec 025, AD-476). Antes «"Ver el R-18 del curso" abre P12 del curso con el periodo de P7 y se usa con el
  # teclado», con el botón bajo el error. Ahora la salida del error es el botón de la cabecera de la misma tarjeta.
  @spec024 @corte1 @US-318 @delegado_a_vitest
  Escenario: Tras un rechazo sin declarar la salida al R-18 es el botón de la cabecera de la tarjeta y se usa con el teclado
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Y la respuesta 409 de la ruta 19 con so=2, la cabecera X-ABET-R18 SIN_DECLARAR y «El .zip del SO 2 necesita el R-18 del curso. Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.»
    Cuando la coordinación pulsa «Descargar el .zip del SO 2» y después, con el teclado, el «Ver el R-18 del curso» de la cabecera de la tarjeta de 450010
    # (paso nuevo)
    Entonces P7 pide abrir P12 de la asignatura 450010, que usa el mismo periodo de la cabecera que P7
    # (paso de la enmienda del 2026-12-18)
    Y el error es del SO 2, el botón del SO 5 no muestra nada y la tarjeta no trae otro «Ver el R-18 del curso»

  # Antes «Con la cabecera X-ABET-R18 en INCLUIDO P7 no muestra el aviso del R-18». Un 200 sin INCLUIDO solo llega de un Back 0.18.x en
  # una vuelta atrás, y el Front nuevo no guarda ese .zip (AD-412).
  # Cambio del 2026-12-18 (spec 025, AD-476). Antes «Con so P7 guarda solo un 200 con la cabecera X-ABET-R18 en INCLUIDO», con la fila
  # SIN_DECLARAR que ofrecía «Ver el R-18 del curso» bajo el error. Ahora ninguna fila suma un segundo botón al R-18.
  @spec024 @corte1 @US-318 @delegado_a_vitest
  Esquema del escenario: Con so P7 guarda solo un 200 con INCLUIDO y no suma un segundo botón al R-18 del curso
    Dado la respuesta de la ruta 17 con la 410 y la 412 de 450010 con r17 listo y so [2, 5] en las dos
    Y la respuesta de la ruta 19 con so=2, un .zip y la cabecera X-ABET-R18 <cabecera>
    Cuando la coordinación pulsa «Descargar el .zip del SO 2»
    # (paso nuevo)
    Entonces P7 <resultado>

    Ejemplos:
      | cabecera     | resultado                                                                                                                                                                                             |
      | INCLUIDO     | guarda el .zip y no muestra ningún error junto al botón                                                                                                                                               |
      | SIN_DECLARAR | no guarda ningún archivo, muestra «El .zip del SO 2 llegó sin el R-18 del curso y no se guardó. Revise el R-18 del curso antes de descargarlo de nuevo.» y la tarjeta trae un solo «Ver el R-18 del curso», el de su cabecera |
      | (ausente)    | no guarda ningún archivo, muestra «El .zip del SO 2 llegó sin el R-18 del curso y no se guardó. Revise el R-18 del curso antes de descargarlo de nuevo.» y la tarjeta trae un solo «Ver el R-18 del curso», el de su cabecera |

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
    # (paso de la enmienda del 2026-12-15, FR-269) sin X-ABET-R18 no hay botón hacia P12. Desde la enmienda del 2026-12-18 ningún código
    # suma ese botón bajo el error, y el de la cabecera de la tarjeta sigue en su lugar.
    Y bajo el error no aparece el botón secundario «Ver el R-18 del curso»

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
    # (enmendado el 2026-12-15, FR-271) la ayuda empieza con la condición del R-18
    Entonces junto a los botones dice «Cada .zip trae el R-18 de su SO, así que el análisis del curso debe estar declarado antes de descargarlo. Suba cada .zip en el Portafolio de Medición, dentro de la carpeta del curso en la carpeta de su SO. Entre primero a esa carpeta y elija «Cargar paquete ZIP» o, en la versión nueva de Blackboard, «Cargar» y luego «Cargar y descomprimir». Después marque la casilla para sobrescribir el archivo existente con el mismo nombre. Cada sección queda en su propia carpeta.»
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

  # Enmienda del 2026-12-15 (SC-155). El mismo curso del humo con el análisis sin declarar.
  @spec024 @corte1 @US-318 @playwright
  Escenario: El humo con el análisis sin declarar muestra el rechazo y lleva a P12
    # (paso nuevo)
    Dado el clúster desechable de scripts/api_local.sh --humo-024 con HUMO_024_SIN_DECLARAR=1, con 999001 y sus tres secciones con R-17 listo y el análisis del curso sin declarar
    Cuando coordinacion.curso@example.invalid entra, abre P7 en 2026-2 y pulsa «Descargar el .zip del SO 4»
    # (paso nuevo)
    Entonces P7 muestra «El .zip del SO 4 necesita el R-18 del curso. Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.» y el navegador no guarda ningún archivo
    # (paso nuevo)
    # (paso de la enmienda del 2026-12-18) el botón es el de la cabecera de la tarjeta, el único de la tarjeta
    Y el «Ver el R-18 del curso» de la cabecera de la tarjeta de 999001 abre P12 con el título «R-18 del curso»
