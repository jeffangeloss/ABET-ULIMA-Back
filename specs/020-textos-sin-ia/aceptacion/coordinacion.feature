# language: es
#
# Escenarios de aceptación de US-230 de la spec 020-textos-sin-ia (épica EP-20, propuesta). El tablero, P7 y el R-18
# propuesto dicen cada condición con palabras, sin códigos internos ni el nombre de una vista de la base. Los motivos
# siguen como claves internas y un mapa da su texto (AD-300).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas, y los
#   que no llevan esa etiqueta los prueba pytest-bdd en el Back con la base de pruebas.
# - «Una segunda carrera inventada» es una carrera de prueba distinta de AMB, sin relación con una carrera real.
# - Una declaración incompleta deja algún PI con calificados sin tipo de registro, y la ruta 17 (GET /api/avance) la
#   anota con el motivo DECLARACION_PENDIENTE, igual que la declaración que falta (spec 012, BR-AVANCE-06).
#
# Cambio del 2026-12-10 (spec 022, US-267, US-276 y US-286). El R-18 es el oficial: los textos del 409 de varias carreras
# pierden la palabra «propuesto», la descarga y su aviso pasan de «Resumen del curso» a P12, y la Constancia dice el origen en
# la fila «Origen» y ya no anota secciones omitidas. Los títulos de los escenarios no cambian.

Característica: La coordinación lee cada condición con palabras
  Como coordinación que lee el tablero, el avance y el R-18 propuesto, quiero que cada motivo y cada aviso digan la
  condición con palabras, para entenderlos sin el equipo técnico.

  @spec020 @corte1 @US-230 @delegado_a_vitest
  Escenario: El tablero dice que el curso no tiene cargas publicadas en las carreras a cargo de la cuenta
    Dado una cuenta COORDINADOR con dos carreras en su alcance y la ruta 28 simulada sin filas del curso 99999999 en el periodo "2026-1"
    Cuando abre «Resumen del curso» con el curso 99999999
    Entonces dice «El curso 99999999 no tiene cargas publicadas en las carreras a su cargo.»
    Y no dibuja un tablero vacío
    Y no dice «de su alcance»

  # Cambio del 2026-12-10 (spec 022, US-267). El 409 es el de la ruta 22 del R-18 oficial: el texto pierde «propuesto» y no
  # lleva código. El título del escenario no cambia. Su paso decía, hasta el 2026-12-09, «con el código CURSO_DE_VARIAS_CARRERAS
  # y el detail «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18 propuesto.»».
  @spec020 @corte1 @US-230
  Escenario: El R-18 propuesto de un curso de varias carreras responde 409 con el sistema como sujeto
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Y que 450002 tiene en 2026-2 una carga PUBLICADA de AMB y otra de una segunda carrera inventada
    Cuando pide GET /api/resumen-curso/r18.xlsx con periodo "2026-2" y asignatura "450002"
    Entonces la respuesta es 409 con el detail «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.»

  # Cambio del 2026-12-10 (spec 022, US-286). El aviso del 409 pasa de «Resumen del curso» a P12, debajo del botón «Descargar el
  # R-18», y su texto pierde «propuesto». El título del escenario no cambia. Sus pasos decían, hasta el 2026-12-09, «la ruta 22
  # simulada que responde 409 con el detail «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las
  # mezcla en un R-18 propuesto.»», «la coordinación pide el R-18 propuesto de 450002 en «Resumen del curso»» y «la pantalla
  # muestra «…»».
  @spec020 @corte1 @US-230 @delegado_a_vitest
  Escenario: «Resumen del curso» muestra el aviso del 409 del R-18 propuesto
    Dado la ruta 22 simulada que responde 409 con el detail «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.»
    Cuando la coordinación pulsa «Descargar el R-18» en P12 de 450002
    Entonces P12 muestra «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.» en un mensaje de error con role="alert" debajo del botón
    Y no descarga ningún archivo

  # Cambio del 2026-12-10 (spec 022, US-276). La Constancia oficial dice el origen en la fila «Origen» y ya no anota secciones
  # omitidas, porque la ruta 22 solo entrega el libro con todos los R-17 completos. El curso es el 999001 de la spec 022, con las
  # secciones 901, 902 y 903. El título del escenario no cambia. Sus pasos decían, hasta el 2026-12-09, «450002 tiene en 2026-2 la
  # sección 410 con carga PUBLICADA y declaración, la 411 sin carga y la 412 con carga PUBLICADA sin declaración», «la coordinación
  # descarga el R-18 de 450002», «la fila «Origen de las cifras» de «Constancia»», ««Constancia» anota la 411 con «Sin carga
  # publicada.» y la 412 con «Declaración pendiente.»» y «la fila de la 410 sigue con su carga_id, la carrera de la carga y el
  # código de su conjunto de reglas».
  @spec020 @corte1 @US-230
  Escenario: La hoja Constancia del R-18 dice el origen y los motivos con palabras
    Dado que 999001 tiene en 2026-2 las secciones 901, 902 y 903 completas y el análisis del curso declarado
    Cuando la coordinación descarga el R-18 de 999001
    Entonces la fila «Origen» de «Constancia» dice «R-17 de la carga publicada de cada sección»
    Y «Constancia» trae tres filas de sección y ninguna dice «Sin carga publicada.» ni «Declaración pendiente.»
    Y la fila de la 901 sigue con su carga, la carrera de la carga, el código de su conjunto de reglas y la declaración de su R-17
    Y ninguna celda de «Constancia» dice abet.v_r17_por_pi, SIN_CARGA_PUBLICADA ni DECLARACION_PENDIENTE

  @spec020 @corte1 @US-230 @delegado_a_vitest
  Esquema del escenario: P7 dice «Declaración pendiente.» con la declaración que falta y con la incompleta
    Dado la respuesta simulada de GET /api/avance con la 412 de 450002 sin R-17 listo y el motivo DECLARACION_PENDIENTE, <caso>
    Cuando una cuenta COORDINADOR de la carrera de Ambiental abre «Avance del registro»
    Entonces la fila de la 412 dice «Declaración pendiente.»
    Y no dice «Falta la declaración del análisis.»

    Ejemplos:
      | caso                                          |
      | porque la sección no tiene declaración        |
      | porque su declaración deja un PI sin tipo     |
