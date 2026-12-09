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

Característica: Bloque por PI de la hoja «Síntesis por PI»
  Como coordinación, quiero una hoja por curso con el esquema de la sección III del R-18 oficial, para escribir la
  síntesis sin armar la tabla a mano.

  @spec017 @corte2 @US-152 @SC-025
  Escenario: La hoja nueva existe, sigue a «Acciones de mejora» y precede a «Constancia»
    Dado que 450002 tiene secciones con carga PUBLICADA
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el libro trae seis hojas, «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora», «Síntesis por PI» y «Constancia», en ese orden
    Y la celda A1 de «Síntesis por PI» dice «PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera.»

  @spec017 @corte2 @US-152 @SC-025
  Escenario: Cada PI del plan tiene su bloque en el orden de SO y PI
    Dado que 450002 tiene en 2026-2 la 410 con carga PUBLICADA y sus seis PI, del 4.1 al 5.3
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Síntesis por PI» trae seis bloques, uno por PI, en el orden de SO y PI
    Y cada bloque trae el instrumento, la descripción del PI, el porcentaje que cumple, la meta y el «Plan de acción»

  @spec017 @corte2 @US-152 @SC-025
  Escenario: El porcentaje y la meta de cada bloque son los de la ruta 20
    Dado que 450002 tiene la 410 y la 412 con carga PUBLICADA
    Cuando la coordinación descarga el R-18 y pide GET /api/resumen-curso de 450002 en el mismo periodo
    Entonces el porcentaje que cumple de cada PI es el logro sobre calificados de la ruta 20
    Y la meta de cada PI es la del conjunto de reglas del sistema y no 80 por omisión

  @spec017 @corte2 @US-152 @SC-025
  Escenario: Un PI debajo de la meta trae el texto de mejora y uno en la meta trae la felicitación
    Dado que 5.1 queda en 72,7 % con la meta de 80 % y 5.3 queda en 81,8 %
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el «Plan de acción» de 5.1 es R18_NO_LOGRADO, sin la lista de talleres
    Y el «Plan de acción» de 5.3 es R18_LOGRADO

  @spec017 @corte2 @US-152 @SC-025
  Escenario: El R-18 usa sus propias constantes y el R-17 conserva las suyas
    Dado que abet_carga/r18.py define R18_LOGRADO y R18_NO_LOGRADO
    Cuando la prueba las compara con las de abet_carga/r17.py
    Entonces R18_NO_LOGRADO empieza por NO_LOGRADO y agrega «, inicie el proceso de mejora.»
    Y NO_LOGRADO del R-17 no cambia

  @spec017 @corte2 @US-152 @SC-025
  Escenario: Un PI con instrumento sin registrar lo dice y no deja la celda en blanco
    Dado que el PI 6.2 de un curso inventado tiene descripcion_instrumento nula en abet.plan_medicion
    Cuando la coordinación descarga el R-18 de ese curso
    Entonces el bloque de 6.2 dice «Sin instrumento registrado» en el instrumento

  @spec017 @corte2 @US-152 @SC-026
  Escenario: El bloque indica qué cuadros llenar según el resultado del curso
    Dado que 450002 tiene la 410 y la 412 publicadas con R-2026-BORRADOR y meta 0,80
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el bloque de 5.1 dice «Llene los cuadros A y B»
    Y el bloque de 5.3 dice «Llene solo el cuadro B»
    Y el bloque de 5.3 trae la nota «Hay secciones con oportunidad de mejora en este indicador»

  @spec017 @corte2 @US-152 @SC-026
  Escenario: Un PI sin cifra de curso pide llenar los dos cuadros
    Dado que dos secciones de un curso inventado tienen metas distintas en 5.1
    Cuando la coordinación descarga el R-18 de ese curso
    Entonces el bloque de 5.1 dice «Metas distintas entre secciones» en lugar de la meta
    Y dice «Llene los cuadros A y B»
    Y el «Plan de acción» queda con «Sin cifra del curso para decidir el plan de acción.»

  @spec017 @corte2 @US-152 @SC-026
  Escenario: Un PI que ninguna carga publicada mide lo dice y no afirma metas distintas
    Dado que ninguna carga publicada de un curso inventado mide el PI 6.2
    Cuando la coordinación descarga el R-18 de ese curso
    Entonces el bloque de 6.2 dice «Sin cargas publicadas que midan este indicador» y no dice «Metas distintas entre secciones»
    Y dice «Llene los cuadros A y B»
    Y la instrucción de los cuadros queda sin meta numérica, con el texto «Llene ambos cuadros (A y B) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo (B)»

  @spec017 @corte2 @US-152 @SC-026
  Escenario: Un PI con meta definida y sin porcentaje dice por qué
    Dado que el PI 5.2 de un curso inventado tiene la meta 0,80 y ningún calificado, o niveles esperados distintos entre sus secciones
    Cuando la coordinación descarga el R-18 de ese curso
    Entonces el bloque de 5.2 dice la meta del sistema y «Sin calificados o con niveles esperados distintos» en el lugar del porcentaje
    Y no dice «Metas distintas entre secciones»
    Y dice «Llene los cuadros A y B»

  @spec017 @corte2 @US-152 @SC-026
  Escenario: Un conjunto de reglas provisional marca la hoja
    Dado que el conjunto de reglas de la 410 es provisional
    Cuando la coordinación descarga el R-18 de 450002
    Entonces cada bloque dice «Indicador provisional» y la hoja «Curso» sigue diciendo Sí en indicadores provisionales

  @spec017 @corte2 @US-152 @SC-027
  Escenario: Cada PI trae sus dos cuadros vacíos con la instrucción oficial
    Dado que la hoja «Síntesis por PI» tiene un bloque para 5.1
    Cuando la coordinación abre el bloque
    Entonces el cuadro A y el cuadro B existen como rangos combinados con borde y su celda superior izquierda está vacía
    Y la instrucción dice «Llene ambos cuadros (A y B) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo (B)» con la meta del sistema

  @spec017 @corte2 @US-152 @SC-027
  Escenario: Ninguna celda de los cuadros lleva fórmula ni texto de los profesores
    Cuando la prueba lee las celdas de los cuadros A y B con openpyxl
    Entonces su valor es nulo y su tipo de dato no es fórmula
    Y la hoja no copia en ellos ninguna causa ni acción declarada
