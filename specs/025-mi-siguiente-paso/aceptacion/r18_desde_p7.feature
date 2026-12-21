# language: es
#
# Escenarios de aceptación de US-382 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta), enmienda del 2026-12-18. P7 «Avance del
# registro» suma un botón fijo «Ver el R-18 del curso» como tercer botón de la cabecera de cada tarjeta de curso, en todos los estados del
# curso y sin pedir la ruta 29, y retira el botón que salía bajo el error del .zip por SO (AD-476, enmienda de FR-269 de la spec 024).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-347.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.
#
# «La respuesta de la ruta 17 de 999001» trae la 901, la 902 y la 903 de 999001 con so [4, 5]. «Abre P12 de 999001» quiere decir que la
# dirección termina en «#/r18?asignatura=999001». Límite escrito (Edge Cases de spec.md). Con «Mostrar solo las secciones que faltan»
# marcado, la tarjeta del curso con todas sus secciones listas se oculta con su botón.

Característica: Un botón fijo al R-18 en cada tarjeta de curso de Avance del registro
  Como coordinación del curso o de la carrera, quiero un botón «Ver el R-18 del curso» en la tarjeta de cada curso de P7, para abrir el
  R-18 en cualquier estado sin descargar antes un .zip ni elegir el curso en el Resumen.

  @spec025 @corte1 @US-382 @delegado_a_vitest
  Esquema del escenario: La cabecera de cada tarjeta de P7 trae un solo botón al R-18 en cualquier estado del curso
    Dado la respuesta de la ruta 17 de 999001 con <secciones>
    Cuando coordinacion.curso abre P7 en 2026-2
    Entonces la cabecera de la tarjeta de 999001 trae, en este orden, «Ver el resumen del curso», «Ver el histórico por profesor» y «Ver el R-18 del curso»
    Y la tarjeta de 999001 trae exactamente un botón «Ver el R-18 del curso»
    Y ese botón lleva aria-describedby hacia el h2 «999001 Curso de prueba R-18»

    Ejemplos:
      | secciones                                              |
      | la 901 sin export y la 902 y la 903 con R-17 listo     |
      | las tres con R-17 listo y el análisis sin declarar     |
      | las tres con R-17 listo y el análisis declarado        |

  @spec025 @corte1 @US-382 @delegado_a_vitest
  Escenario: El botón fijo de P7 no pide la ruta 29 hasta que se pulsa y abre P12 del curso
    Dado la respuesta de la ruta 17 de 999001 con las tres secciones con R-17 listo
    Cuando coordinacion.curso abre P7 en 2026-2
    Entonces P7 no pide la ruta 29
    Y al pulsar «Ver el R-18 del curso» de la tarjeta de 999001 se abre P12 de 999001 con el periodo de la cabecera

  @spec025 @corte1 @US-382 @delegado_a_vitest
  Escenario: El botón fijo de P7 se alcanza con Tab y se pulsa con Enter
    Dado la respuesta de la ruta 17 de 999001 con las tres secciones con R-17 listo
    Cuando coordinacion.curso abre P7 en 2026-2, llega con Tab a «Ver el R-18 del curso» de la tarjeta de 999001 y pulsa Enter
    Entonces se abre P12 de 999001 con el periodo de la cabecera
    Y el foco recorre «Ver el resumen del curso», «Ver el histórico por profesor» y «Ver el R-18 del curso» en ese orden

  @spec025 @corte1 @US-382 @delegado_a_vitest
  Esquema del escenario: Un rechazo del R-18 del .zip deja un solo botón al R-18 en la tarjeta
    Dado la respuesta de la ruta 17 de 999001 con las tres secciones con R-17 listo
    Y la respuesta 409 de la ruta 19 con so=4, la cabecera X-ABET-R18 <cabecera> y «<detalle>»
    Cuando coordinacion.curso pulsa «Descargar el .zip del SO 4»
    Entonces P7 muestra ese detalle junto al botón del SO 4 y no guarda ningún archivo
    Y la tarjeta de 999001 trae exactamente un botón «Ver el R-18 del curso», el de su cabecera

    Ejemplos:
      | cabecera       | detalle                                                                                                                                 |
      | SIN_DECLARAR   | El .zip del SO 4 necesita el R-18 del curso. Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.   |
      | DESACTUALIZADO | El .zip del SO 4 necesita el R-18 del curso. El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.  |

  @spec025 @corte1 @US-382 @delegado_a_vitest
  Esquema del escenario: Un 413 o un .zip con INCLUIDO conservan el botón fijo de la cabecera sin duplicarlo
    Dado la respuesta de la ruta 17 de 999001 con las tres secciones con R-17 listo
    Y <respuesta> de la ruta 19 con so=4
    Cuando coordinacion.curso pulsa «Descargar el .zip del SO 4»
    Entonces la tarjeta de 999001 trae exactamente un botón «Ver el R-18 del curso», el de su cabecera

    Ejemplos:
      | respuesta                                                                                                                         |
      | la respuesta 413 con «El .zip del SO 4 supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas.» |
      | un .zip con la cabecera X-ABET-R18 INCLUIDO                                                                                       |

  @spec025 @corte1 @US-382 @delegado_a_vitest
  Escenario: La coordinación de la carrera ve el botón fijo y abre P12 en lectura
    Dado la respuesta de la ruta 17 de 999001 con las tres secciones con R-17 listo y el análisis sin declarar
    Cuando direccion.amb abre P7 en 2026-2 y pulsa «Ver el R-18 del curso» de la tarjeta de 999001
    Entonces se abre P12 de 999001 con el periodo de la cabecera
    Y P12 no trae la marca «Ahora», campos de texto ni «Guardar declaración»

  @spec025 @corte1 @US-382 @delegado_a_vitest
  Escenario: Avance del registro no muestra ninguna marca Ahora con el botón fijo
    Dado la respuesta de la ruta 17 de 999001 con la 901 sin export y la 902 y la 903 con R-17 listo
    Cuando coordinacion.curso abre P7 en 2026-2
    Entonces P7 no trae la marca «Ahora»

  @spec025 @corte1 @US-382 @playwright
  Esquema del escenario: La cabecera de la tarjeta con tres botones se parte en líneas sin desplazar a lo ancho
    Dado la API simulada de e2e/ancho_estable.spec.ts con la coordinación del curso, en una ventana de <ancho> px
    Cuando la coordinación del curso abre P7
    Entonces la cabecera de cada tarjeta de curso trae «Ver el R-18 del curso» dentro del ancho de la tarjeta
    Y la página no se desplaza a lo ancho

    Ejemplos:
      | ancho |
      | 375   |
      | 1100  |
      | 1920  |
