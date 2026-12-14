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
#
# Retirada del 2026-12-10, spec 021 (US-242, J-161). P4 deja en «Cómo va su sección» el aviso de rechazos, la tabla de
# niveles, el texto provisional y la leyenda del semáforo, sin tarjetas de la meta, sin rejilla y sin su leyenda, así
# que quedan retirados los escenarios «Cada tarjeta de la 412 dice si llegó a la meta y cuántos alumnos le faltaron o
# le sobraron», «Con un solo alumno la frase va en singular», «Con otro nivel esperado y otra meta la tarjeta los toma
# del conjunto de reglas», «Un PI en ámbar no llegó a la meta y la tabla conserva su semáforo», «Un PI sin
# calificaciones no inventa alumnos que faltan», «Un Back anterior sin las cifras de la meta deja la tabla sin
# tarjetas rotas», «Las tarjetas dependen solo de la ruta 13 y reservan su lugar mientras cargan», «Una carga que no
# está publicada no muestra tarjetas», «Las tarjetas hablan solo de la sección y van en orden de SO y PI», «La
# coordinación ve las mismas tarjetas con el mismo texto», «A 375 px la respuesta de la meta cabe sin desplazar la
# página a lo ancho», «Cada tarjeta de la 412 dibuja un cuadrito por alumno calificado con la meta marcada», «La 701
# dibuja 22 cuadritos en tres filas con la meta en el 18», «La leyenda dice con texto qué significa cada cuadrito»,
# «Sin cifras de la meta o con más de 60 calificados no hay dibujo y la frase sigue» y «El dibujo se distingue con
# colores forzados y sus marcas llegan a 3 a 1». Los reemplazan US-242 y US-247 de
# specs/021-p4-tabla-y-pestanas/aceptacion/tabla_sola.feature y cifras_junto_a_la_escritura.feature. Este archivo
# conserva el escenario del orden de la sección, que sigue vigente con otro título y otros pasos.
#
# Cambio del 2026-12-11 (spec 021, J-181, US-300). P4 vuelve a dibujar una tarjeta por PI en «Cómo va su sección», pero es la
# tarjeta del logro de P6, con su barra y sin «Sección N de CÓDIGO», y no las tarjetas de la meta ni su rejilla de cuadritos,
# que siguen retiradas. El escenario de este archivo cambia otra vez de título y de pasos, con su comentario fechado.

Característica: La respuesta de la meta arriba del resultado de la carga
  Como profesor que acaba de subir su export, quiero leer cómo va mi sección arriba del resultado, antes de los
  rechazos, para entender mi resultado sin bajar hasta el final de la página.

  # Cambio del 2026-12-10 (spec 021, US-242). Las tarjetas salen de P4. El título decía «“Cómo va su sección” va antes de los
  # rechazos y abre con una tarjeta por PI», y sus pasos, «abre con la franja provisional y con tres tarjetas, 5.1, 5.2 y 5.3, en
  # ese orden, antes de la tabla de niveles» y «las tres dicen «No llegó a la meta de 80 %», con 6 de 10, 6 de 10 y 7 de 10 alumnos
  # en nivel 3 o más».
  # Cambio del 2026-12-11 (spec 021, J-181). La sección abre con la lista de tarjetas del logro, entre el aviso y la tabla. El título
  # decía ««Cómo va su sección» va antes de los rechazos y abre con la tabla de niveles», y su último paso, «Y la sección no trae
  # tarjetas de la meta».
  @spec015 @corte1 @US-125 @delegado_a_vitest
  Escenario: «Cómo va su sección» va antes de los rechazos y abre con la barra del logro de cada PI
    Dado el docente410@example.invalid con la 410 de 450002 publicada desde "export_inventado_410_sin_nivel.xlsx", con la fila 3 rechazada por NIVEL_NO_NUMERICO
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la sección «Cómo va su sección» va antes de «Rechazos» y de la constancia
    Y dentro de ella el aviso de rechazos va antes de la lista «El logro de cada Indicador de Desempeño (PI) frente a la meta», que va antes de la tabla de niveles
    Y la lista trae una tarjeta del logro por cada PI, 5.1, 5.2 y 5.3, en ese orden, y la tabla trae los mismos tres PI
    Y la sección no trae tarjetas de la meta, ni rejilla de cuadritos
