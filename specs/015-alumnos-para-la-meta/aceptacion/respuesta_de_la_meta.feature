# language: es
#
# Escenarios de aceptación de US-125 y US-128 de la spec 015-alumnos-para-la-meta (épica EP-15, propuesta). P4
# «Resultado de la carga» abre «Cómo va su sección» antes de los rechazos, con una tarjeta por PI que dice si la
# sección llegó a la meta y cuántos alumnos le faltaron, y con un cuadrito por alumno calificado.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas 7, 13 y
#   14, y los que llevan @playwright los prueba Playwright en e2e/ del Front con la API simulada (e2e/api_simulada.ts).
# - La 701 de 5643 es la de la API simulada de la spec 014, con 34 filas leídas, 22 aceptadas, 12 rechazadas por
#   NIVEL_FUERA_DE_ESCALA y el PI 6.1 con los niveles 2, 3, 10 y 7, así que 17 de 22 dan 77,3 % y la meta pide 18.
# - Los textos de la tarjeta son propuestas (J-98). La frase sale de una función pura del Front que recibe las cifras
#   del Back y no compara ni redondea. El único cálculo del Front es el del dibujo, vacíos = calificados − logrados −
#   faltan_para_la_meta, que no decide ningún estado (J-100).

Característica: La respuesta de la meta arriba del resultado de la carga
  Como profesor que acaba de subir su export, quiero leer arriba del resultado, en una frase por PI, si mi sección llegó
  a la meta y cuántos alumnos le faltaron, y verlo en un cuadrito por alumno, para entender mi resultado sin bajar hasta
  el final de la página.

  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: «Cómo va su sección» va antes de los rechazos y abre con una tarjeta por PI
    Dado el docente410@example.invalid con la 410 de 450002 publicada desde "export_inventado_410_con_error.xlsx", con la fila 3 rechazada
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la sección «Cómo va su sección» va antes de «Rechazos» y de la constancia
    Y abre con la franja provisional y con tres tarjetas, 5.1, 5.2 y 5.3, en ese orden, antes de la tabla de niveles
    Y las tres dicen «No llegó a la meta de 80 %», con 6 de 10, 6 de 10 y 7 de 10 alumnos en nivel 3 o más

  # Cambio del 2026-12-10 (spec 020, G1-097 a G1-100, J-154). La sección que llega a la meta no lleva frase de alumnos, y la que no
  # llega dice cuántos alumnos le faltaron sin la cifra que pedía la meta. El título del escenario no cambia, porque otras specs lo
  # citan. Sus filas decían, hasta el 2026-12-09, «Llegó justo: la meta pedía 9 y llegaron 9.», «Le faltaron 3 alumnos: la meta pedía 9.»
  # y «Pasó la meta por 1 alumno: la meta pedía 9.».
  @spec015 @corte1 @US-125 @delegado_a_vitest
  Esquema del escenario: Cada tarjeta de la 412 dice si llegó a la meta y cuántos alumnos le faltaron o le sobraron
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de <pi> dice «<estado>»
    Y dice «<cifra>»
    Y <alumnos>

    Ejemplos:
      | pi  | estado                      | cifra                                          | alumnos                                                      |
      | 5.1 | Llegó a la meta de 80 %     | 9 de 11 alumnos en nivel 3 o más (81,8 %).     | no trae frase de alumnos                                     |
      | 5.2 | No llegó a la meta de 80 %  | 6 de 11 alumnos en nivel 3 o más (54,5 %).     | dice «Le faltaron 3 alumnos para llegar a la meta.»          |
      | 5.3 | Llegó a la meta de 80 %     | 10 de 11 alumnos en nivel 3 o más (90,9 %).    | no trae frase de alumnos                                     |

  # Cambio del 2026-12-10 (spec 020, G1-097, J-154 y J-155). La frase no repite la cifra que pedía la meta. El título del escenario no cambia. Su paso decía,
  # hasta el 2026-12-09, «Le faltó 1 alumno: la meta pedía 18.».
  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: Con un solo alumno la frase va en singular
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 6.1 dice «No llegó a la meta de 80 %», «17 de 22 alumnos en nivel 3 o más (77,3 %).» y «Le faltó 1 alumno para llegar a la meta.»

  # Cambio del 2026-12-10 (spec 020, G1-099, J-154). La sección que llega a la meta no lleva frase de alumnos. El título del escenario no cambia. 
  # Su paso decía, hasta el 2026-12-09, «Pasó la meta por 2 alumnos: la meta pedía 8.».
  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: Con otro nivel esperado y otra meta la tarjeta los toma del conjunto de reglas
    Dado el docente410@example.invalid con la 410 de 450002 publicada con R-PRUEBA-APROBADO, nivel esperado 2 y meta de 70 %
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 5.1 dice «Llegó a la meta de 70 %», y «10 de 11 alumnos en nivel 2 o más (90,9 %).», sin frase de alumnos
    Y ninguna tarjeta dice «nivel 3»

  # R-PRUEBA-SEMAFORO, con la columna 5.3 vacía en las filas 2 y 6, da 7 de 9 y 77,8 %, en la banda ámbar.
  # Cambio del 2026-12-10 (spec 020, G1-097, J-154). La frase no repite la cifra que pedía la meta. El título del escenario no cambia. Su paso decía,
  # hasta el 2026-12-09, «Le faltó 1 alumno: la meta pedía 8.».
  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: Un PI en ámbar no llegó a la meta y la tabla conserva su semáforo
    Dado el docente410@example.invalid con la 410 de 450002 publicada con R-PRUEBA-SEMAFORO y la columna 5.3 vacía en las filas 2 y 6
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 5.3 dice «No llegó a la meta de 80 %», «7 de 9 alumnos en nivel 3 o más (77,8 %).» y «Le faltó 1 alumno para llegar a la meta.»
    Y la fila 5.3 de la tabla de niveles conserva su luz ámbar y su texto de estado

  # Cambio del 2026-12-10 (spec 020, G2-107, J-156). El conteo lleva su unidad. El título del escenario no cambia. Su paso decía, hasta el 2026-12-09, «Sin
  # calificaciones (11 sin evidencia)».
  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: Un PI sin calificaciones no inventa alumnos que faltan
    Dado el docente410@example.invalid con la 410 de 450002 publicada con la columna 5.3 vacía en todas las filas
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 5.3 dice «Sin calificaciones (11 alumnos sin evidencia)», como la tabla de niveles
    Y no dice «Le faltaron», no dibuja cuadritos y no escribe un 0,0 %

  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: Un Back anterior sin las cifras de la meta deja la tabla sin tarjetas rotas
    Dado la respuesta simulada de la ruta 13 de la 412 sin las claves alumnos_para_la_meta, faltan_para_la_meta y pasa_la_meta_por
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces «Cómo va su sección» muestra la tabla de niveles como antes de esta spec
    Y ninguna parte de la página dice «undefined», «NaN» ni «null»

  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: Las tarjetas dependen solo de la ruta 13 y reservan su lugar mientras cargan
    Dado la ruta 13 de la 412 que responde y la ruta 14 que responde 500
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces las tres tarjetas y la tabla de niveles se ven
    Y el análisis por indicador muestra su propio error
    Y mientras la ruta 13 no responde, un esqueleto con el alto de las tarjetas ocupa su lugar y anuncia «Cargando cómo va su sección»

  @spec015 @corte1 @US-125 @delegado_a_vitest
  Esquema del escenario: Una carga que no está publicada no muestra tarjetas
    Dado una carga <estado> de la sección 410
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces P4 no pide la ruta 13 y no muestra «Cómo va su sección» ni tarjetas

    Ejemplos:
      | estado      |
      | RECHAZADA   |
      | REEMPLAZADA |

  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: Las tarjetas hablan solo de la sección y van en orden de SO y PI
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada, con 81,8 %, 54,5 % y 90,9 % en 5.1, 5.2 y 5.3
    Cuando abre «Resultado de la carga» de esa carga
    Entonces las tarjetas van en el orden 5.1, 5.2 y 5.3 y no en el orden de su porcentaje
    Y ninguna tarjeta trae una cifra del curso, de otra sección ni de otro profesor
    Y la página trae una sola franja «Resultados provisionales…», antes de las tarjetas

  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: La coordinación ve las mismas tarjetas con el mismo texto
    Dado una cuenta COORDINADOR de Ambiental con la 412 de 450002 publicada en su alcance
    Cuando abre «Resultado de la carga» de esa carga
    Entonces ve las mismas tres tarjetas con los mismos textos que el profesor de la sección

  @spec015 @corte1 @US-125 @playwright
  Escenario: A 375 px la respuesta de la meta cabe sin desplazar la página a lo ancho
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada
    Cuando abre «Resultado de la carga» en una pantalla de 375 px de ancho
    Entonces la tarjeta de 6.1 y su dibujo caben en el ancho y la página no se desplaza a lo ancho
    Y el estado, la cifra y la frase de alumnos se leen en ese orden con el teclado y con el árbol de accesibilidad

  @spec015 @corte1 @US-128 @delegado_a_vitest
  Esquema del escenario: Cada tarjeta de la 412 dibuja un cuadrito por alumno calificado con la meta marcada
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de <pi> dibuja 11 cuadritos en filas de 10, <llenos> llenos, <faltaron> marcados como faltantes y <vacios> vacíos
    Y el cuadrito 9 lleva el borde grueso de la meta
    Y el dibujo lleva aria-hidden y el texto de la tarjeta dice las mismas cifras

    Ejemplos:
      | pi  | llenos | faltaron | vacios |
      | 5.1 | 9      | 0        | 2      |
      | 5.2 | 6      | 3        | 2      |
      | 5.3 | 10     | 0        | 1      |

  @spec015 @corte1 @US-128 @delegado_a_vitest
  Escenario: La 701 dibuja 22 cuadritos en tres filas con la meta en el 18
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de 6.1 dibuja 22 cuadritos en filas de 10, 10 y 2, con 17 llenos, 1 marcado como faltante y 4 vacíos
    Y el cuadrito 18 lleva el borde grueso de la meta

  # Cambio del 2026-12-10 (spec 020, G1-049 a G1-052, J-157). La leyenda dice qué significa cada muestra y sirve para cualquier meta.
  # El título del escenario no cambia. Su paso decía, hasta el 2026-12-09, «Lleno, llegó al nivel esperado», «Con borde doble, le faltó para la meta», «Vacío, no llegó»
  # y «Borde grueso, ahí se cumple la meta».
  @spec015 @corte1 @US-128 @delegado_a_vitest
  Escenario: La leyenda dice con texto qué significa cada cuadrito
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces una leyenda visible, una sola vez antes de las tarjetas, dice «Alumno que llegó al nivel esperado», «Alumno que a la sección le faltó para llegar a la meta», «Otro alumno que no llegó al nivel esperado» y «Alumno con el que la sección llega a la meta»
    Y la leyenda no depende del color, porque cada estado tiene su propio borde o relleno

  # Cambio del 2026-12-10 (spec 020, G1-097 a G1-100 y G2-107, J-154 y J-156). La primera fila usa una sección que no llega, porque la
  # que llega ya no lleva frase. El título del escenario no cambia. Sus filas decían, hasta el 2026-12-09, «con 61 calificados, 50 logrados y la meta que pide 49»
  # con «Pasó la meta por 1 alumno: la meta pedía 49.», «Sin calificaciones (11 sin evidencia)» y «no dice «Le faltaron», «Pasó la meta» ni
  # «Llegó justo»».
  @spec015 @corte1 @US-128 @delegado_a_vitest
  Esquema del escenario: Sin cifras de la meta o con más de 60 calificados no hay dibujo y la frase sigue
    Dado la respuesta simulada de la ruta 13 con un PI <caso>
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces la tarjeta de ese PI no dibuja cuadritos
    Y <frase>

    Ejemplos:
      | caso                                                   | frase                                                         |
      | con 61 calificados, 40 logrados y la meta que pide 49  | dice «Le faltaron 9 alumnos para llegar a la meta.»           |
      | sin calificaciones                                      | dice «Sin calificaciones (11 alumnos sin evidencia)»          |
      | sin la clave alumnos_para_la_meta                       | no dice «Le faltaron» ni «Le faltó»                         |

  @spec015 @corte1 @US-128 @playwright
  Escenario: El dibujo se distingue con colores forzados y sus marcas llegan a 3 a 1
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada en la API simulada
    Cuando abre «Resultado de la carga» con forced-colors activo y después sin él
    Entonces en la tarjeta de 5.2 los cuadritos marcados como faltantes se distinguen de los vacíos por su borde
    Y sin colores forzados el relleno y los bordes de los cuadritos dan al menos 3 a 1 contra el fondo de la tarjeta
