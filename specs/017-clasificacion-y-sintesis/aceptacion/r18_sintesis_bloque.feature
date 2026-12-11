# language: es
#
# Escenarios de aceptación de US-152 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). La hoja nueva
# «Síntesis por PI» del R-18 propuesto trae un bloque por PI que sigue la sección III del R-18 oficial de Industrial, con
# el instrumento, el porcentaje que cumple, la meta, el «Plan de acción», la indicación de qué cuadros llenar y los
# cuadros A y B vacíos para que la coordinación escriba su síntesis en el Excel.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cuentas y la descarga son las de specs/016-r18-y-doble-rol/aceptacion/r18_descarga.feature. Con la 410 y
#   la 412 de 450002 publicadas con R-2026-BORRADOR (meta 0,80), el curso da 5.1 en 72,7 % (16 de 22), 5.2 en 59,1 % (13
#   de 22) y 5.3 en 81,8 % (18 de 22). La 410 tiene los tres PI en OPORTUNIDAD_MEJORA, y la 412 tiene 5.1 y 5.3 en
#   BUENA_PRACTICA y 5.2 en OPORTUNIDAD_MEJORA. Estas cifras se recalculan con el ayudante filas_por_nivel antes de
#   escribir las pruebas (T037).
# - Las constantes R18_LOGRADO y R18_NO_LOGRADO viven en abet_carga/r18.py. R18_LOGRADO es «¡Felicidades! Logró alcanzar
#   el indicador. Lo animamos a seguir mejorando con nuevas iniciativas.» y R18_NO_LOGRADO es «El indicador aún no alcanza
#   lo esperado, pero es una buena oportunidad para mejorar, inicie el proceso de mejora.», sin la lista de talleres de
#   Industrial (D-79, propuesta). Las constantes LOGRADO y NO_LOGRADO de r17.py no cambian.
# - Las indicaciones son «Llene los cuadros A y B» y «Llene solo el cuadro B», y la nota es «Hay secciones con oportunidad
#   de mejora en este indicador» (propuesta). La instrucción de los cuadros es «Llene ambos cuadros (A y B) cuando el
#   indicador sale menor a la meta; de superarse, llene solo el segundo (B)», con la meta del sistema en lugar de 80 %.
# - Un cuadro es un rango combinado con borde, porque una celda vacía sin estilo no existe en el XML. La prueba lee
#   ws.merged_cells y el valor de su celda superior izquierda.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.
#
# Retirada del 2026-12-10, spec 022 (US-270 a US-272, US-274 y US-275). El libro oficial no trae la hoja «Síntesis por PI»: su
# bloque por PI pasa a la hoja «III_y_IV» de la plantilla de la carrera, con los cuadros A y B llenos con el análisis del curso.
# Los trece escenarios de este archivo se retiran, y cada uno deja su comentario con el escenario que lo reemplaza en
# specs/022-r18-oficial/aceptacion/. El texto anterior de cada escenario está en el historial de git.

Característica: Bloque por PI de la hoja «Síntesis por PI»
  Como coordinación, quiero una hoja por curso con el esquema de la sección III del R-18 oficial, para escribir la
  síntesis sin armar la tabla a mano.

  # El escenario «La hoja nueva existe, sigue a «Acciones de mejora» y precede a «Constancia»» se retira el 2026-12-10 con la
  # spec 022 (US-152), porque la hoja «Síntesis por PI» sale del libro. La reemplaza «La hoja va tercera, después de las dos
  # hojas oficiales, y el libro no trae las hojas del R-18 propuesto» de r18_resumen_por_categorias.feature.

  # El escenario «Cada PI del plan tiene su bloque en el orden de SO y PI» se retira el 2026-12-10 con la spec 022 (US-152),
  # porque el bloque por PI pasa a «III_y_IV». Lo reemplaza «Un curso de seis PI ocupa seis filas en I y en III y seis bloques
  # en II» de r18_hojas_oficiales.feature.

  # El escenario «El porcentaje y la meta de cada bloque son los de la ruta 20» se retira el 2026-12-10 con la spec 022
  # (US-152), porque el porcentaje y la meta pasan a «III_y_IV». Lo reemplazan «El porcentaje de cada sección es el mismo que su
  # R-17 escribe en E24» y «Con una meta de 70 % el plan de acción felicita y los valores no son fórmulas» de
  # r18_hojas_oficiales.feature.

  # El escenario «Un PI debajo de la meta trae el texto de mejora y uno en la meta trae la felicitación» se retira el 2026-12-10
  # con la spec 022 (US-152), porque el plan de acción toma el texto literal de la plantilla. Lo reemplazan «Con una meta de 80
  # % el PI que no la alcanza trae el texto completo de la plantilla» y «Un logro igual a la meta felicita» de
  # r18_hojas_oficiales.feature.

  # El escenario «El R-18 usa sus propias constantes y el R-17 conserva las suyas» se retira el 2026-12-10 con la spec 022
  # (US-152), porque el plan de acción deja de salir de R18_LOGRADO y R18_NO_LOGRADO y sale de los textos de la plantilla. Lo
  # reemplaza «Con una meta de 80 % el PI que no la alcanza trae el texto completo de la plantilla» de
  # r18_hojas_oficiales.feature.

  # El escenario «Un PI con instrumento sin registrar lo dice y no deja la celda en blanco» se retira el 2026-12-10 con la spec
  # 022 (US-152), porque la plantilla oficial deja vacía la celda de la descripción del instrumento que falta. Lo reemplaza «Un
  # PI sin descripción del instrumento deja vacía la celda de la descripción» de r18_hojas_oficiales.feature.

  # El escenario «El bloque indica qué cuadros llenar según el resultado del curso» se retira el 2026-12-10 con la spec 022
  # (US-152), porque la instrucción de los cuadros se copia literal de la plantilla. La reemplaza «La instrucción de los cuadros
  # se copia literal aunque la meta sea 70 %» de r18_hojas_oficiales.feature.

  # El escenario «Un PI sin cifra de curso pide llenar los dos cuadros» se retira el 2026-12-10 con la spec 022 (US-152), porque
  # un curso con metas distintas entre sus secciones responde 409 y no entrega libro. Lo reemplaza la fila de las reglas
  # distintas de «La ruta 22 no entrega ningún libro mientras el curso no esté listo» de r18_descarga_oficial.feature.

  # El escenario «Un PI que ninguna carga publicada mide lo dice y no afirma metas distintas» se retira el 2026-12-10 con la
  # spec 022 (US-152), porque un PI sin calificados en el curso no lleva bloque ni renglón. Lo reemplaza «Un PI sin calificados
  # no recibe renglón en los cuadros ni cifra en el plan de acción» de r18_hojas_oficiales.feature.

  # El escenario «Un PI con meta definida y sin porcentaje dice por qué» se retira el 2026-12-10 con la spec 022 (US-152),
  # porque un PI sin calificados en el curso no lleva bloque ni renglón. Lo reemplazan «Un PI que ningún alumno califica en todo
  # el curso deja vacío el total de su bloque» y «Un PI sin calificados no recibe renglón en los cuadros ni cifra en el plan de
  # acción» de r18_hojas_oficiales.feature.

  # El escenario «Un conjunto de reglas provisional marca la hoja» se retira el 2026-12-10 con la spec 022 (US-152), porque la
  # marca provisional pasa a la franja, al nombre y al título del libro. La reemplaza «Una sección con reglas sin aprobar marca
  # todo el R-18 como provisional» de r18_marcas_y_constancia.feature.

  # El escenario «Cada PI trae sus dos cuadros vacíos con la instrucción oficial» se retira el 2026-12-10 con la spec 022
  # (US-152), porque los cuadros A y B salen llenos con el análisis del curso. Lo reemplaza «Los cuadros A y B llevan un renglón
  # por PI, con su tipo y su texto debajo» de r18_hojas_oficiales.feature.

  # El escenario «Ninguna celda de los cuadros lleva fórmula ni texto de los profesores» se retira el 2026-12-10 con la spec 022
  # (US-152), porque los cuadros llevan el análisis del curso, no los textos de las secciones. Lo reemplazan «Los cuadros llevan
  # el análisis del curso y no los textos de las secciones» y «Ninguna celda de las dos hojas es una fórmula y los encabezados
  # de bloque son valores» de r18_hojas_oficiales.feature.
