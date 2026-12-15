# language: es
#
# Escenarios de aceptación de US-319 de la spec 024-entregables-por-so (épica EP-24, propuesta). P4 «Resultado de la carga» muestra,
# cuando los indicadores de la ruta 13 traen dos SO o más, un enlace «Descargar el R-17 del SO {n}» por SO, que pide la ruta 7 con
# `so`. Con un solo SO o sin indicadores muestra el enlace de hoy, «Descargar R-17» (FR-257, J-198). D-65 de la spec 012 dice que
# cada profesor sube su R-17 a la carpeta de su sección, y esta historia deja esa carpeta con solo lo de su SO. Si Claudia León dice
# que solo sube la coordinación, la historia se retira (D-121).
# Spec: specs/024-entregables-por-so/spec.md, FR-257. P2: entra al sprint por D-65 de la 012.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid. Los identificadores de carga son los de la
# respuesta simulada de la ruta 13.
# - 450010 «Gestión Sostenible de Residuos», periodo 2026-2, sección 410 de docente.varias@example.invalid con la carga 7001
#   PUBLICADA y los indicadores 2.1, 2.2 y 5.1.
# - 5643 «Química General», periodo 2026-1, sección 701 de docente701@example.invalid con la carga 7002 PUBLICADA y el indicador 6.1.
#
# Vocabulario de los pasos.
# - Los escenarios de pantalla los prueba Vitest en el Front con la API simulada y llevan @delegado_a_vitest. «(paso nuevo)» marca el
#   paso que no existe y «(paso ampliado)» el que existe y admite ahora so.
# - Hoy P4 ofrece «Descargar R-17» solo con la declaración vigente o ante un Back anterior a la ruta 13 (src/pantallas/ResultadoCarga.tsx:253,
#   J-32). Sin declaración vigente muestra el botón «Descargar R-17» deshabilitado, y esta spec no cambia eso.
# - El SO de cada indicador es el número que precede al punto de su código de PI (ck_pi_codigo_so, V1_02:78), así que 2.1 y 2.2 son
#   del SO 2 y 5.1 es del SO 5.
# - El respaldo del nombre del .xlsx de hoy es R017_carga_{id}.xlsx (src/servicios/api.ts:441-476). Con so lleva _SO{n} antes de «.xlsx».
# - Los textos de FR-257 salen de spec.md sin la marca «(propuesta)» y entran a specs/020-textos-sin-ia/textos.md (FR-258).

Característica: El profesor descarga su R-17 de cada SO en P4
  Como profesor de un curso que mide dos SO, quiero un enlace al R-17 de cada SO en el resultado de mi carga, para subir en la
  carpeta de cada SO solo lo de ese SO.

  @spec024 @corte1 @US-319 @delegado_a_vitest
  Escenario: Una carga de dos SO muestra un enlace por SO
    Dado la carga 7001 PUBLICADA de la 410 de 450010 con los indicadores 2.1, 2.2 y 5.1 y la declaración vigente
    Cuando docente.varias@example.invalid abre P4 de esa carga
    # (paso nuevo)
    Entonces P4 trae los enlaces «Descargar el R-17 del SO 2» y «Descargar el R-17 del SO 5», en ese orden
    # (paso nuevo)
    Y el href del primero es «/api/cargas/7001/r17.xlsx?so=2» y el del segundo es «/api/cargas/7001/r17.xlsx?so=5»
    # (paso nuevo)
    Y P4 no trae el enlace «Descargar R-17»

  @spec024 @corte1 @US-319 @delegado_a_vitest
  Escenario: Una carga de un SO muestra el enlace de hoy
    Dado la carga 7002 PUBLICADA de la 701 de 5643 con el indicador 6.1 y la declaración vigente
    Cuando docente701@example.invalid abre P4 de esa carga
    # (paso nuevo)
    Entonces P4 trae el enlace «Descargar R-17» con el href «/api/cargas/7002/r17.xlsx», sin el parámetro so
    # (paso nuevo)
    Y P4 no trae ningún enlace «Descargar el R-17 del SO»

  # Sin indicadores, ya sea por un Back anterior a la ruta 13 o por una lista vacía, queda el enlace de hoy.
  @spec024 @corte1 @US-319 @delegado_a_vitest
  Esquema del escenario: Sin indicadores queda el enlace de hoy
    Dado la carga 7001 PUBLICADA de la 410 de 450010 con <caso>
    Cuando docente.varias@example.invalid abre P4 de esa carga
    # (paso nuevo)
    Entonces P4 trae el enlace «Descargar R-17» con el href «/api/cargas/7001/r17.xlsx», sin el parámetro so
    Y P4 no trae ningún enlace «Descargar el R-17 del SO»

    Ejemplos:
      | caso                                                                  |
      | la ruta 13 sin respuesta de un Back anterior (404)                    |
      | la ruta 13 con una lista vacía de indicadores y la declaración vigente |

  # El respaldo del nombre lleva el SO, como el del .zip de P7 (FR-257).
  @spec024 @corte1 @US-319 @delegado_a_vitest
  Esquema del escenario: El respaldo del nombre del R-17 lleva el SO
    Dado la carga 7001 PUBLICADA de la 410 de 450010 con los indicadores 2.1, 2.2 y 5.1 y la declaración vigente
    Y la respuesta de la ruta 7 con so=<so>, un libro de Excel y la cabecera <cabecera>
    Cuando docente.varias@example.invalid pulsa «Descargar el R-17 del SO <so>»
    # (paso ampliado) el paso de la 013 guarda R017_carga_{id}.xlsx
    Entonces P4 guarda el archivo <guardado>

    Ejemplos:
      | so | cabecera                                                             | guardado                                   |
      | 2  | attachment; filename="R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx"   | R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx |
      | 5  | attachment; filename="R017_450010_410_2026-2_SO5_PROVISIONAL.xlsx"   | R017_450010_410_2026-2_SO5_PROVISIONAL.xlsx |
      | 2  | attachment; filename="../x.xlsx"                                     | R017_carga_7001_SO2.xlsx                   |
      | 5  | attachment                                                           | R017_carga_7001_SO5.xlsx                   |

  # El clic simple pide el libro con fetch y credenciales, con so en la consulta, como el enlace de hoy (spec 013).
  @spec024 @corte1 @US-319 @delegado_a_vitest
  Escenario: El clic en el enlace de un SO pide la ruta 7 con ese so
    Dado la carga 7001 PUBLICADA de la 410 de 450010 con los indicadores 2.1, 2.2 y 5.1 y la declaración vigente
    Cuando docente.varias@example.invalid pulsa «Descargar el R-17 del SO 5»
    # (paso nuevo)
    Entonces la petición a la ruta 7 es GET /api/cargas/7001/r17.xlsx?so=5 con credenciales
    Y no hay ninguna petición con so=2

  # Sin declaración vigente P4 no ofrece ningún libro, y los enlaces por SO tampoco.
  @spec024 @corte1 @US-319 @delegado_a_vitest
  Escenario: Sin la declaración vigente no hay enlaces por SO
    Dado la carga 7001 PUBLICADA de la 410 de 450010 con los indicadores 2.1, 2.2 y 5.1 y sin declaración vigente
    Cuando docente.varias@example.invalid abre P4 de esa carga
    # (paso nuevo)
    Entonces P4 trae el botón «Descargar R-17» deshabilitado
    Y P4 no trae ningún enlace «Descargar el R-17 del SO»
