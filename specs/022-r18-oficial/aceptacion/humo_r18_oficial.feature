# language: es
#
# Escenarios de aceptación de US-287 de la spec 022-r18-oficial (épica EP-22, propuesta). Un humo de punta a punta con
# Playwright recorre el R-18 oficial con datos inventados. Un curso de dos secciones va desde los R-17 pendientes hasta la
# descarga del libro con el análisis del curso, y un curso de una sección descarga el R-18 con lo que declaró su profesora.
# Reemplaza a US-141 y a las partes de US-156 que descargan el R-18 propuesto.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, el periodo 2026-2, la carrera AMB
# (Ingeniería Ambiental) y estudiantes del rango 99000001 a 99000099.
# - Curso 999001 «Curso de prueba de varias secciones», con solo las secciones 901 y 902 en la base local del humo (la base
#   desechable es nueva y no comparte las tres secciones de los escenarios de Vitest) y el PI 5.1 con meta de 80,0 %. La 901 es
#   de profesor.901@example.invalid y la 902, de profesor.902@example.invalid.
# - Curso 999002 «Curso de prueba de una sección», con la sección 901 de profesor.999002@example.invalid, llamada «Ana Prueba
#   Uno», y el PI 5.1 con meta de 80,0 %.
# - Cuentas de la coordinación. coordinacion.curso@example.invalid, llamada «Luis Prueba Dos» y con fila de asignatura 999001, y
#   direccion.amb@example.invalid, con fila de carrera AMB y sin nombre.
# - El conjunto de reglas de la carrera está APROBADO con la meta definida, para que el nombre del libro no lleve el sufijo
#   _PROVISIONAL (BR-R17-05 y BR-R17-06). Con reglas sin aprobar la prueba espera el sufijo y lo lee de la respuesta.
#
# Vocabulario de los pasos.
# - Todos los escenarios llevan @playwright. Extienden e2e/humo.spec.ts del Front, leen el libro con celdasDelLibro y
#   todasLasCeldas (e2e/comun.ts:121 y :149), y las contraseñas salen de ABET_CLAVES_ARCHIVO (e2e/comun.ts:14), el archivo que
#   imprime scripts/api_local.sh del Back. Las celdas se buscan por su rótulo y no por una dirección fija cuando el libro inserta
#   filas, como lo hace conteosDeSintesis (e2e/comun.ts:270).
# - El humo corre solo con HUMO_022=1 sobre scripts/api_local.sh con la base desechable, nunca contra Preview ni Production ni
#   contra localhost:5432, porque una declaración es de solo INSERT y no se borra. Es la misma regla que HUMO_017
#   (e2e/humo.spec.ts:269-275). La base local con 999001 y 999002, sus cuentas y sus exports inventados fue una tarea de la spec,
#   porque api_local.sh creaba otras cuentas. Desde T356 (enmienda del 2026-12-11) la prepara `bash scripts/api_local.sh --humo-022`
#   con db/datos/humo_022_inventado.sql y los exports tests/datos_inventados/humo_022_*.xlsx de scripts/generar_exports_inventados.py.
# - El R-17 y el R-18 son los reportes de medición de los indicadores de desempeño (performance indicators, PI) de una sección
#   y de una asignatura. «Análisis del curso» es la causa y la acción de cada PI que escribe la coordinación del curso. «R-18
#   oficial» es el libro de Excel con las hojas «I_y_II», «III_y_IV», «Resumen por categorías» y «Constancia».
# - Las cifras del libro salen de las del sistema. En «I_y_II» la columna F son los calificados que no llegan al nivel esperado,
#   la G los que llegan, la H los calificados de la sección y la I el logro de la sección. La fila del porcentaje del PI es el
#   logro del curso (decisión 5). «Hoy» es el día de la ejecución en hora de Lima.
# - D13 y D14 siguen la decisión 8. Con una sección, D13 lleva el nombre de la profesora y D14 el día de su declaración. Con
#   varias, D13 lleva el nombre de la cuenta que declaró y D14 el día de la declaración del curso. D14 tiene el formato
#   «dd/mm/yyyy».
# - El humo existente se reapunta como tarea. HUMO_017 buscaba el botón «(propuesta)» y el humo de la cuenta del Director buscaba
#   el nombre «_PROPUESTA.xlsx» y ese botón. Las líneas e2e/humo.spec.ts:277 y e2e/humo_r18.spec.ts:20-21 hoy son comentarios y
#   ya no buscan esos textos (enmienda del 2026-12-11, T356).
# - La guarda guardaDeLocalhost (e2e/comun.ts:245-262) se generaliza para que su mensaje no hable solo de la clasificación.
#
# Reglas de design-system/abet-ulima/MASTER.md que estos escenarios respetan. P12 es una columna de max-w-3xl centrada, como P1 a P7 y P11 desde la
# 021 (enmienda del 2026-12-11, J-162; antes decía «pegada a la izquierda»), y no se desplaza a lo ancho a 375 px, el logo, el menú y el título no se mueven al pasar de pantalla (MASTER.md, sección
# «Cambio del 2026-12-10, el ancho estable de la página»), el foco se ve con focus-visible y ningún estado depende solo del color.
#
# Conflictos y supuestos que ningún maestro del repo resuelve.
# - Si el curso que usa hoy el humo de solo lectura de la cuenta del Director contra Production (e2e/humo_r18.spec.ts:20) tiene
#   algún R-17 pendiente, ese humo recibe el 409 y no el libro.
#   Cuál de los dos comprueba queda para Jefferson, y este archivo no lo cubre.
# - No verificado con qué librería lee el humo las celdas del libro (comun.ts:121 lee las cadenas compartidas del zip). Si cambia
#   el libro de dos hojas a uno con filas insertadas, la prueba usa los rótulos de «I_y_II» y no las direcciones.
# - El texto de H7 de «III_y_IV» es el literal de la plantilla (D-112) y su umbral es la meta del conjunto de reglas.

Característica: Humo del R-18 oficial de punta a punta
  Como Jefferson, quiero un humo que recorra el R-18 oficial con datos inventados, para comprobar el flujo con la pantalla real
  antes de publicar.

  # La 901 publica 10 calificados con 8 en los niveles 3 y 4 y la 902 publica 10 con 6.
  # 10 - 8 = 2, 8 de 10 = 80,0 %. 10 - 6 = 4, 6 de 10 = 60,0 %. Curso, 8 + 6 = 14 de 10 + 10 = 20, 14 de 20 = 70,0 %, debajo de la
  # meta de 80,0 %, así que el PI 5.1 del curso es «Oportunidad de mejora».
  @spec022 @corte1 @US-287 @playwright
  Escenario: De los R-17 pendientes al análisis del curso declarado
    Dado la API local recién arrancada con 999001 del 2026-2, el PI 5.1 con meta de 80,0 % y las secciones 901 de "profesor.901@example.invalid" y 902 de "profesor.902@example.invalid"
    Y que las dos secciones publican su carga, la 901 con 10 calificados y 8 en los niveles 3 y 4, y la 902 con 10 calificados y 6 en los niveles 3 y 4
    Cuando "profesor.901@example.invalid" declara el R-17 de la 901 con su causa, su acción y sus categorías
    Y "coordinacion.curso@example.invalid" abre P12 de 999001 desde el botón «Ver el R-18 del curso» de P8
    Entonces P12 dice «1 de 2 secciones con R-17 listo.» y nombra la 902 con «Declaración pendiente.»
    Y P12 no muestra campos de causa ni de acción ni los botones «Guardar declaración» y «Descargar el R-18»
    Cuando "profesor.902@example.invalid" declara el R-17 de la 902 con su causa, su acción y sus categorías
    Y la coordinación abre P12 de 999001 otra vez
    Entonces P12 dice «2 de 2 secciones con R-17 listo.» y muestra el PI 5.1 con «70,0 %», la meta «80,0 %» y «Oportunidad de mejora»
    Y la ayuda del PI 5.1 trae las filas de 901 y de 902 con «80,0 %» y «60,0 %» y sus categorías
    Y el formulario no trae casillas de categoría
    Cuando la coordinación escribe la causa y la acción del PI 5.1 y espera a que la pantalla diga «Borrador guardado a las»
    Y pulsa «Guardar declaración»
    Entonces P12 dice «Declarado el» con la fecha de hoy y la hora de Lima, y no muestra ningún nombre ni correo
    Y ve el botón «Descargar el R-18»

  @spec022 @corte1 @US-287 @playwright
  Escenario: El R-18 oficial de dos secciones trae las cifras y el análisis declarados
    Dado que 999001 del 2026-2 tiene el análisis del curso declarado por "coordinacion.curso@example.invalid" en el escenario anterior
    Cuando la coordinación descarga el R-18 desde P12
    Entonces el archivo se llama "R018_999001_2026-2.xlsx"
    Y el libro tiene las hojas «I_y_II», «III_y_IV», «Resumen por categorías» y «Constancia», en ese orden
    Y en «I_y_II» la fila de la sección 901 trae 2, 8, 10 y 0.8, y la de la sección 902 trae 4, 6, 10 y 0.6
    Y el porcentaje del PI 5.1 en «I_y_II» y en la columna F de la fila del PI en «III_y_IV» es 0.7, y la meta es 0.8
    Y la celda del plan de acción de «III_y_IV» empieza con «El indicador aún no alcanza lo esperado»
    Y los cuadros A y B traen «PI 5.1 · Oportunidad de mejora» y la causa y la acción que escribió la coordinación
    Y D13 de «I_y_II» dice «Luis Prueba Dos» y D14 trae la fecha de hoy con el formato «dd/mm/yyyy»
    Y ninguna celda de ninguna hoja trae un correo ni un número de 8 dígitos de un estudiante

  # La profesora declara 12 calificados con 10 en los niveles 3 y 4.
  # 12 - 10 = 2, 10 de 12 = 83,3 %. Es igual o mayor que la meta de 80,0 %, así que el plan de acción es el de logro.
  # Enmienda del 2026-12-11 (T356). El libro escribe el logro con un decimal del porcentaje, 83,3 %, es decir 0.833, igual que la
  # E24 del R-17 de la sección y que la corrección D5 del PR 129. Antes decía 0.8333, 10 entre 12 sin redondear, y la primera
  # corrida del humo contra la API local leyó 0.833.
  @spec022 @corte1 @US-287 @playwright
  Escenario: El curso de una sección descarga el R-18 con lo que declaró la profesora y sin análisis de la coordinación
    Dado que 999002 del 2026-2 tiene solo la sección 901 de "profesor.999002@example.invalid", con 12 calificados y 10 en los niveles 3 y 4
    Y que la profesora declaró el R-17 de la 901 con su causa y su acción
    Cuando "direccion.amb@example.invalid" abre P12 de 999002
    Entonces P12 dice «Curso de una sección. El R-18 toma el análisis que declaró el profesor en su R-17.» y muestra en lectura lo declarado
    Y P12 dice «Declarado el» con la fecha de hoy y no muestra «Ana Prueba Uno», «Coordinador:» ni un correo
    Y P12 no ofrece campos de texto ni «Guardar declaración»
    Cuando la coordinación descarga el R-18 desde P12
    Entonces el archivo se llama "R018_999002_2026-2.xlsx"
    Y la fila de la sección 901 de «I_y_II» trae 2, 10, 12 y 0.833 (83,3 %, con tolerancia de 0.0001), y el porcentaje del PI 5.1 es el mismo valor
    Y la celda del plan de acción de «III_y_IV» empieza con «¡Felicidades!»
    Y los cuadros A y B traen la causa y la acción que declaró la profesora
    Y D13 de «I_y_II» dice «Ana Prueba Uno» y D14 trae el día en que la profesora declaró, con el formato «dd/mm/yyyy»

  # El ancho estable se mide como en e2e/ancho_estable.spec.ts. En 1100 y 1920 px el contenido es una columna de max-w-3xl, que son
  # 768 px, centrada en el marco (enmienda del 2026-12-11, J-162; antes decía «pegada a la izquierda»).
  @spec022 @corte1 @US-287 @playwright
  Escenario: P12 no desplaza la página a lo ancho ni mueve la cabecera en 375, 1100 y 1920 px
    Dado la API local con 999001 del 2026-2 con las dos secciones con el R-17 listo y el formulario del análisis del curso abierto
    Cuando "coordinacion.curso@example.invalid" abre P7 y después P12 en cada uno de los tres anchos
    Entonces el ancho desplazable de la página no supera su ancho visible en P12
    Y el logo, el menú y el título están en el mismo lugar en P7 y en P12
    # Enmienda del 2026-12-11 (T356). El paso decía «queda alineado a la izquierda con el logo» y contradecía J-162, la columna
    # max-w-3xl centrada de MASTER.md del Front, así que ahora dice «queda centrado en el marco».
    Y en 1100 y 1920 px el contenido de P12 no pasa de 768 px de ancho y queda centrado en el marco
    Y con la tecla Tab el foco se ve en los dos campos de texto y en el botón «Guardar declaración»

  @spec022 @corte1 @US-287 @playwright
  Escenario: El humo no corre contra una dirección que no es localhost y no declara nada
    Dado HUMO_022 igual a 1 y URL_FRONT con una dirección que no es localhost
    Cuando se carga el archivo del humo del R-18 oficial
    Entonces la guarda de localhost lo detiene antes de abrir el navegador y no declara nada
    Y el mensaje nombra la variable URL_FRONT y no repite su valor
