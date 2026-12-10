# language: es
#
# Escenarios de aceptación de US-127 de la spec 015-alumnos-para-la-meta (épica EP-15, propuesta). P6 «Mis logros por
# SO» suma a cada PI la misma frase de alumnos que P4, con las cifras de la ruta 12. Desde la spec 021, del 2026-12-10, P4
# escribe la frase en el panel de cada PI de «Análisis por indicador» y no en una tarjeta.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de la ruta 12.
# - La frase sale de la misma función pura del Front que usa P4 (J-98), y va en un elemento propio, después de la línea
#   vigente del PI, que no cambia (BR-RESULTADOS-11).
# - P6 no trae el aviso de filas rechazadas, que vive en P4 (C-08 queda para después), y sigue ofreciendo «Ver la carga
#   de la sección N de A».

Característica: La misma frase de la meta en Mis logros por SO
  Como profesor que vuelve a ver sus resultados en «Mis logros por SO», quiero leer ahí la misma frase de alumnos que
  en el resultado de la carga, para que ninguna página contradiga a la otra.

  # Cambio del 2026-12-10 (spec 020, G1-097 a G1-100 y N-01, J-154 y J-158). El PI que llega a la meta no lleva frase, y el título de P6
  # dice «Student Outcome (SO)». El título del escenario no cambia. Sus filas decían, hasta el 2026-12-09, «Llegó justo: la meta pedía 9 y llegaron 9.», «Le faltaron 3
  # alumnos: la meta pedía 9.» y «Pasó la meta por 1 alumno: la meta pedía 9.», y su paso, «Mis logros por SO».
  @spec015 @corte1 @US-127 @delegado_a_vitest
  Esquema del escenario: Cada PI de la 412 lleva su frase de alumnos debajo de su línea vigente
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada
    Cuando abre «Mis logros por Student Outcome (SO)»
    Entonces la fila de <pi> de la sección 412 conserva su línea «<linea>»
    Y <alumnos>

    Ejemplos:
      | pi  | linea                                                          | alumnos                                                                                  |
      | 5.1 | 5.1 · Sección 412 de 450002 · 81,8 % (9 de 11) · En la meta     | no escribe ninguna frase de alumnos                                                      |
      | 5.2 | 5.2 · Sección 412 de 450002 · 54,5 % (6 de 11) · Debajo de la meta | debajo, en un elemento propio, dice «Le faltaron 3 alumnos para llegar a la meta.»       |
      | 5.3 | 5.3 · Sección 412 de 450002 · 90,9 % (10 de 11) · En la meta    | no escribe ninguna frase de alumnos                                                      |

  # Cambio del 2026-12-10 (spec 020, G1-097 a G1-100 y N-01). Solo el PI que no llega a la meta lleva frase, y el título de P6 dice
  # «Student Outcome (SO)». El título del escenario no cambia. Su paso decía, hasta el 2026-12-09, «la frase de alumnos de cada PI es la misma» y «Mis logros por SO».
  # Cambio del 2026-12-10 (spec 021, US-247). En P4 la frase va en el panel de cada PI y no en una tarjeta. El título y los pasos
  # del escenario no cambian.
  @spec015 @corte1 @US-127 @delegado_a_vitest
  Escenario: P4 y P6 escriben la misma frase con las mismas cifras
    Dado la misma 412 de 450002 en la respuesta simulada de la ruta 12 y en la de la ruta 13
    Cuando el profesor abre «Mis logros por Student Outcome (SO)» y después «Resultado de la carga» de esa carga
    Entonces la frase de alumnos de cada PI que no llega a la meta es la misma en las dos páginas, letra por letra

  # Cambio del 2026-12-10 (spec 020, N-01). El título de P6 dice «Student Outcome (SO)». El título del escenario no cambia. Su paso decía, hasta el 2026-12-09,
  # «Mis logros por SO».
  @spec015 @corte1 @US-127 @delegado_a_vitest
  Escenario: Un Back anterior sin las cifras de la meta deja P6 como antes
    Dado la respuesta simulada de la ruta 12 de la 412 sin las claves alumnos_para_la_meta, faltan_para_la_meta y pasa_la_meta_por
    Cuando el profesor abre «Mis logros por Student Outcome (SO)»
    Entonces cada fila conserva su línea, su barra y sus niveles
    Y ninguna parte de la página dice «undefined», «NaN» ni «null»

  # Cambio del 2026-12-10 (spec 020, G2-107 y N-01, J-156). El conteo lleva su unidad y el título de P6 dice «Student Outcome (SO)». El título del escenario no cambia. 
  # Sus pasos decían, hasta el 2026-12-09, «Sin calificaciones (11 sin evidencia)», «no dice «Le faltaron», «Pasó la meta» ni «Llegó
  # justo»» y «Mis logros por SO».
  @spec015 @corte1 @US-127 @delegado_a_vitest
  Esquema del escenario: Lo que no se mide no lleva frase de alumnos
    Dado la respuesta simulada de la ruta 12 con <caso>
    Cuando el profesor abre «Mis logros por Student Outcome (SO)»
    Entonces esa fila escribe su texto vigente, <vigente>, y no dice «Le faltaron» ni «Le faltó»

    Ejemplos:
      | caso                                        | vigente                                  |
      | una sección SIN_CARGA                       | el de la sección sin carga               |
      | un PI sin calificaciones con 11 alumnos sin evidencia | «Sin calificaciones (11 alumnos sin evidencia)» |

  # Cambio del 2026-12-10 (spec 020, G1-097 a G1-100 y N-01). Solo el PI que no llega a la meta lleva frase, y el título de P6 dice
  # «Student Outcome (SO)». El título del escenario no cambia. Sus pasos decían, hasta el 2026-12-09, «cada PI de cada sección lleva su frase de alumnos» y «Mis logros
  # por SO».
  @spec015 @corte1 @US-127 @delegado_a_vitest
  Escenario: La coordinación ve la frase en P6 sin un orden por resultado
    Dado una cuenta COORDINADOR de Ambiental con la 410 y la 412 de 450002 publicadas en su alcance
    Cuando abre «Mis logros por Student Outcome (SO)»
    Entonces cada PI de cada sección que no llega a la meta lleva su frase de alumnos
    Y las secciones van por código de asignatura y número de sección, nunca por cuántos alumnos les faltaron
