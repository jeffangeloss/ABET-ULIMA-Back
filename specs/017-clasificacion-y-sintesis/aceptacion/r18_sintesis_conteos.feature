# language: es
#
# Escenarios de aceptación de US-153 y US-154 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). La hoja
# «Síntesis por PI» cuenta por categoría las causas y las acciones declaradas, separadas en oportunidades de mejora y
# buenas prácticas, dice cuántas secciones declararon, suma los totales del curso y lista los textos de cada PI con su
# sección y sus categorías, una fila por texto.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cuentas, las cifras y las constantes son las de r18_sintesis_bloque.feature. En 5.1 la 410 declara
#   OPORTUNIDAD_MEJORA con causa ["ALUMNOS"] y acción ["METODOLOGIA"], y la 412 declara BUENA_PRACTICA con causa
#   ["ALUMNOS", "CONTENIDO"] y acción ["METODOLOGIA"].
# - El cuadro de conteos de cada bloque tiene cuatro filas, «Oportunidad de mejora · Causas», «Oportunidad de mejora ·
#   Acciones», «Buena práctica · Causas» y «Buena práctica · Acciones», y las columnas Contenido, Metodología, Alumnos,
#   Articulación curricular, «Sin clasificar» y «Textos», en el orden del catálogo. «Textos» cuenta cada texto una vez.
# - Un texto con varias categorías cuenta una vez en cada una (J-118), y la hoja lo explica en una nota junto al cuadro.
# - Los textos de cada bloque van una fila por texto con las columnas Sección, Tipo, Campo, Categorías y Texto, ordenadas
#   por tipo, campo y sección.
# - La prueba de privacidad busca los nombres y correos inventados de la semilla (tests/semillas_inventadas.py) y los
#   patrones de un código de 8 dígitos y de un correo, no «un nombre» en general.

Característica: Conteos, cobertura y textos de la hoja «Síntesis por PI»
  Como coordinación, quiero ver por PI cuántas causas y cuántas acciones caen en cada categoría, cuántas secciones
  declararon y leer los textos con su sección, para sintetizar sin releer toda la declaración.

  @spec017 @corte2 @US-153 @SC-028
  Escenario: El conteo separa oportunidades y buenas prácticas, causas y acciones
    Dado que 5.1 tiene dos secciones declaradas, la 410 como OPORTUNIDAD_MEJORA y la 412 como BUENA_PRACTICA, con las categorías de los pasos
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el cuadro de 5.1 trae Alumnos 1 en «Oportunidad de mejora · Causas» y Alumnos 1 y Contenido 1 en «Buena práctica · Causas»
    Y Metodología 1 en «Oportunidad de mejora · Acciones» y Metodología 1 en «Buena práctica · Acciones»

  @spec017 @corte2 @US-153 @SC-028
  Escenario: Un texto con varias categorías cuenta una vez en cada una y «Textos» lo cuenta una vez
    Dado que la causa de la 412 en 5.1 trae las categorías ALUMNOS y CONTENIDO
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la fila «Buena práctica · Causas» de 5.1 trae Alumnos 1, Contenido 1 y Textos 1
    Y la nota junto al cuadro dice que un texto con varias categorías cuenta una vez en cada una

  @spec017 @corte2 @US-153 @SC-028
  Escenario: Una declaración sin clasificar cuenta en «Sin clasificar» de su tipo y campo
    Dado que la 411 declara 5.1 antes de V1_17 como OPORTUNIDAD_MEJORA
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el cuadro de 5.1 trae 1 en «Sin clasificar» de «Oportunidad de mejora · Causas» y de «Oportunidad de mejora · Acciones»
    Y la hoja «Constancia» no cambia

  @spec017 @corte2 @US-153 @SC-028
  Escenario: Las columnas de categorías siguen el orden del catálogo
    Dado que la hoja «Síntesis por PI» tiene un cuadro de conteos
    Cuando la prueba lee su cabecera
    Entonces las columnas son Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos», en ese orden

  @spec017 @corte2 @US-153 @SC-029
  Escenario: Cada bloque dice cuántas secciones tienen carga y cuántas declararon
    Dado que 450002 tiene la 410 y la 412 con carga PUBLICADA, la 410 con declaración vigente y la 412 solo con borrador
    Cuando la coordinación descarga el R-18 de 450002
    Entonces cada bloque dice «Secciones con carga publicada 2», «Secciones con declaración vigente 1» y «Secciones pendientes 1»
    Y nombra las secciones por su número y no por su profesor

  @spec017 @corte2 @US-153 @SC-029
  Escenario: Un PI sin calificados en una sección no cuenta como pendiente
    Dado que la 412 tiene el PI 4.3 sin ningún calificado y una declaración vigente en los demás PI
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el bloque de 4.3 cuenta la 412 como sin calificados y no como pendiente (D-40)

  @spec017 @corte2 @US-153 @SC-029
  Escenario: Las secciones con carga se reparten en declaradas, pendientes y sin calificados
    Dado que 450002 tiene la 410 con declaración vigente, la 411 con carga PUBLICADA y solo borrador, la 412 con el PI 4.3 sin ningún calificado y la 413 con carga PUBLICADA que no mide 4.3
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el bloque de 4.3 dice «Secciones con carga publicada 3», «Secciones con declaración vigente 1», «Secciones pendientes 1» y «Secciones sin calificados en este indicador 1», con la 412 nombrada
    Y la 413 no cuenta en «Secciones con carga publicada» de ese bloque
    Y la carga publicada es igual a declaradas más pendientes más sin calificados

  @spec017 @corte2 @US-153 @SC-029
  Escenario: Los totales del curso suman los cuadros de los bloques
    Dado que 450002 tiene declaraciones clasificadas en los seis PI de la 410 y de la 412
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la hoja abre con «Totales del curso» y la fila de cada tipo y campo es la suma de los cuadros de los seis bloques, columna por columna
    Y la nota explica que la suma por categoría puede superar el número de textos

  @spec017 @corte2 @US-154 @SC-030
  Escenario: Los textos aparecen una fila por texto con su sección y sus categorías
    Dado que la causa de la 410 en 5.1 es «La entrega coincidió con la semana de parciales.» con la categoría ALUMNOS
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el bloque de 5.1 trae una fila con Sección 410, Tipo «Oportunidad de mejora», Campo «Causa», Categorías «Alumnos» y ese texto

  @spec017 @corte2 @US-154 @SC-030
  Escenario: Un texto con dos categorías aparece una sola vez
    Dado que la acción de la 412 en 5.1 trae las categorías CONTENIDO y METODOLOGIA
    Cuando la coordinación descarga el R-18 de 450002
    Entonces el bloque de 5.1 trae una sola fila con ese texto y «Contenido; Metodología» en Categorías

  @spec017 @corte2 @US-154 @SC-030
  Escenario: Un texto sin clasificar dice «Sin clasificar» y un texto con signo de fórmula sale como texto
    Dado que la 411 declara antes de V1_17 una acción que empieza por «=»
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la fila de esa acción dice «Sin clasificar» en Categorías
    Y la celda del texto se guarda como texto con prefijo de comilla

  @spec017 @corte2 @US-154 @SC-030
  Escenario: Los textos van ordenados por tipo, campo y sección
    Dado que 5.1 tiene textos declarados en la 410 y en la 412
    Cuando la coordinación descarga el R-18 de 450002
    Entonces las filas del bloque van con oportunidad de mejora antes de buena práctica, causa antes de acción y sección de menor a mayor

  @spec017 @corte2 @US-154 @SC-033
  Escenario: La hoja no lleva nombres, correos ni códigos de estudiante
    Dado que las declaraciones inventadas de 450002 no traen datos de personas
    Cuando la coordinación descarga el R-18 de 450002
    Entonces ninguna celda de «Síntesis por PI» contiene los nombres ni los correos inventados de la semilla
    Y ninguna celda coincide con el patrón de un código de 8 dígitos ni con el de un correo
    Y la hoja no trae declarada_por ni el nombre de un profesor

  @spec017 @corte2 @US-153 @SC-033
  Escenario: La descarga sigue dejando una línea de registro sin textos ni categorías
    Dado que la coordinación descarga el R-18 de 450002 con declaraciones clasificadas
    Cuando la prueba lee la línea evento=descarga_r18 de abet.api
    Entonces la línea trae las mismas claves de la spec 016 y no trae causas, acciones ni categorías
