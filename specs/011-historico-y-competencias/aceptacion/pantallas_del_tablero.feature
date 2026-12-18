# language: es
#
# Escenarios de aceptación de US-180 a US-185 y de los tres escenarios de pantalla de US-188 de la spec
# 011-historico-y-competencias (épica EP-11, propuesta, enmienda del 2026-12-09). P8 «Resumen del curso», P9 «Histórico
# por profesor» y P10 «Competencias por nivel» replican las tres páginas del tablero de Stefanny Montaño. Leen la
# ruta 28 una sola vez, filtran con segmentadores y suman en el navegador con enteros y la mitad hacia arriba (AD-240,
# AD-241 y AD-242). Reemplaza a pantalla_evolucion_del_curso.feature y pantalla_competencias.feature.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios de pantalla los prueba Vitest en el Front con la respuesta simulada de la ruta 28 y llevan
#   @delegado_a_vitest, y los de navegador llevan @playwright. El Back los liga con
#   tests/aceptacion/pasos/test_pantallas_del_tablero_feature.py, que busca en el Front, con ABET_FRONT_RAIZ, una prueba
#   con el título exacto del escenario, y falla si no existe o si está pendiente.
# - P8, P9 y P10 suman las filas de la ruta 28 y no leen ninguna otra cifra (BR-RESULTADOS-19). Los rótulos y los
#   formatos son los de design-system/abet-ulima/pages/tableros.md del Front.
# - La semilla de Química es 5643 con el PI 6.1, meta 80,0 y nivel esperado 3 en 2025-1, 2025-2 y 2026-1, con las
#   cargas del oráculo de tests/datos_inventados/oraculo_011.md. La de Ambiental es la de 2026-2 y 2024-2 de la
#   misma tabla. Las secciones 705, 706 y 707 de los escenarios de P8 las arma la respuesta simulada de Vitest.
#
# Cambio del 2026-12-18 (spec 026, T805 y AD-447). El PR 3 del Front quita de P8, P9 y P10 la tabla con fila Total, el gráfico
# de columnas, la torta, la barra al 100 %, el área, las líneas de aprobados y las barras por periodo (AD-443), y arma las
# piezas de cada vista (specs/026-tablero-por-rol/spec.md). Los escenarios de este archivo toman el título exacto de la
# prueba del Front que hoy los comprueba, que en Vitest empieza en minúscula cuando el Front la escribió así, y cada escenario
# que cambió dice arriba su título y su contenido de antes. P8, P9 y P10 ya no se describen como las tres páginas del tablero
# de Stefanny Montaño, sino como las piezas de la spec 026.
#
# Retirada del 2026-12-18, spec 026 (AD-443 y J-209). Quedan retirados los escenarios «La tabla de P8 ordena por profesor
# descendente y colorea el porcentaje con la meta» y «El gráfico de columnas ordena a los profesores por su promedio», porque
# la tabla con fila Total y el gráfico de columnas salieron de P8 y los reemplazan los de curso_con_varios_profesores.feature
# (US-348); «Una sección sin meta definida va sin color», porque el color de la celda salió con la tabla y lo reemplaza «Con
# metas distintas la tarjeta lo dice y no dibuja marca ni estado» de la misma spec (US-348); y «El texto filtra por la
# competencia que contiene lo escrito» (US-186), porque ninguna vista de P9 trae el mosaico «Competencia» (J-209 y la tabla
# «Qué ve cada cuenta» de design-system/abet-ulima/pages/tableros.md del Front). El Front retiró con ellos sus pruebas.

Característica: Pantallas P8, P9 y P10 por vista de la cuenta
  Como coordinación, quiero ver en P8, P9 y P10 las piezas de la vista de mi cuenta (spec 026), con segmentadores que se filtran entre sí,
  para acompañar al profesor con las cifras que suman las filas de la ruta 28.

  # Cambio del 2026-12-18 (spec 026, US-341 y T805). Antes se llamaba «P8 escribe las tarjetas, la torta y la barra al 100 %
  # con las cifras del curso» y comprobaba «Promedio Nota» en «3,07», «% Profesores Aprobados» en «66,67 %», la torta y la barra
  # al 100 %, que salieron con AD-443. Ahora P8 de la coordinación de un curso con varios profesores dibuja la tarjeta de la
  # meta, la pieza por PI y la pieza «Por profesor y sección», con la semilla de ocho secciones y cuatro profesores del Front.
  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G2, R26-033). La fila del PI decía «faltan 60 alumnos», y ahora dice
  # «faltan 60 alumnos con nivel 3 o 4». El título del escenario no cambia.
  @spec011 @corte1 @US-180 @delegado_a_vitest
  Escenario: dibuja la tarjeta, los PI y los profesores con sus secciones debajo, con los mosaicos de profesor y de sección
    Dado un curso de 8 secciones y 4 profesores con la semilla de la coordinación del curso
    Cuando la coordinación del curso abre P8
    Entonces la línea de contexto dice «Química General, todos los periodos, con 8 secciones y 4 profesores.»
    Y el riel trae «AÑO, CICLO», «PI», «PROFESOR» y «SECCIÓN»
    Y la tarjeta dice «1224 de 1600 calificaciones», «76,5 %», «Faltan 3,5 puntos para la meta.» y «3 de 8 secciones llegaron a la meta.»
    Y la pieza por PI pone el PI 4.2 con «72,5 %» y «faltan 60 alumnos con nivel 3 o 4» antes que el PI 4.1 con «80,5 %» y «Ninguno»
    Y «Por profesor y sección» pone a «Profesor Inventado Uno» con «70,0 %» y debajo la sección 301 con «68,0 %» y la 302 con «72,0 %»

  # Cambio del 2026-12-18 (spec 026, T805). Antes se llamaba «P8 conserva la entrada al R-18 y la franja provisional sobre el
  # lienzo». El contenido es el mismo: la franja y el botón «Ver el R-18 del curso» van sobre el lienzo, una sola vez.
  # El 2026-12-11 la spec 022 (US-279, T355) cambió el título y el botón de este escenario, porque en P8 la entrada a P12
  # «Ver el R-18 del curso» reemplaza a la descarga del R-18 propuesto.
  @spec011 @corte1 @US-180 @delegado_a_vitest
  Escenario: conserva la entrada al R-18 y la franja provisional, una sola vez y fuera del lienzo
    Dado las cargas con R-2026-BORRADOR
    Cuando abre P8 con 5643 elegido
    Entonces sobre el lienzo aparecen «Cifras provisionales.» y el botón «Ver el R-18 del curso»
    Y ni la franja ni el botón están dentro del lienzo
    Y «Cifras provisionales» aparece una sola vez en la pantalla

  # Cambio del 2026-12-18 (spec 026, T805 y T822). Antes decía «Entonces segmentadores y visuales quedan en una columna» y
  # «Y la tabla y el gráfico de columnas se desplazan dentro de su región». La tabla y el gráfico de columnas salieron de P8, y a
  # 375 px el riel se cierra detrás del botón «Filtros». El título no cambia, y el humo de Playwright se pone al día en T822.
  @spec011 @corte1 @US-180 @playwright
  Escenario: P8 apila sus visuales a 375 px sin desplazar la página de lado
    Cuando abre P8 a 375 px
    Entonces las piezas del lienzo quedan en una columna
    Y los mosaicos del riel esperan detrás del botón «Filtros»
    Y la página no se desplaza de lado

  # Cambio del 2026-12-18 (spec 026, US-348 y AD-441). Antes se llamaba «Una sección sin profesor y una con dos profesores se
  # nombran como en el tablero» y comprobaba «(En blanco)» en la tabla, la coma entre dos nombres y la suma en el gráfico de
  # columnas. Ahora la sección sin profesor es el grupo «Sin profesor asignado» y la compartida cuenta con cada uno de sus dos
  # profesores en «Por profesor y sección».
  @spec011 @corte1 @US-181 @delegado_a_vitest
  Escenario: una sección sin profesor es el grupo «Sin profesor asignado» y la compartida cuenta con cada uno de sus dos profesores (AD-441)
    Dado la 309 sin profesor con 80 de 100 y la 310 de «Profesor Inventado Uno» y «Profesor Inventado Cuatro» con 60 de 100
    Cuando la coordinación del curso abre P8
    Entonces el mosaico «PROFESOR» trae «(En blanco)»
    Y «Por profesor y sección» pone «Sin profesor asignado, sección 309» con «80,0 %» y «En la meta»
    Y «Profesor Inventado Uno» queda con «68,0 %» y «Debajo de la meta», y «Profesor Inventado Cuatro» con «77,8 %» y «Debajo de la meta»
    Y la sección 310 aparece dos veces, una debajo de cada uno de sus dos profesores

  # Cambio del 2026-12-18 (spec 026, US-347). Antes se llamaba «El área del promedio y las líneas de aprobados recorren los
  # periodos» y comprobaba el área de «Promedio de CALIFICACIÓN» y las líneas de «Alumnos Aprobados y Alumnos Desaprobados» por
  # periodo, que salieron con AD-443. Ahora P9 de la coordinación del curso dibuja un gráfico pequeño por profesor con la misma
  # escala y la meta.
  @spec011 @corte1 @US-182 @delegado_a_vitest
  Escenario: de la coordinación del curso dibuja un gráfico pequeño por profesor con la misma escala
    Dado tres profesores de un curso en tres periodos, con el Uno de 70 a 76, el Dos de 70 a 76 y el Tres de 82 a 80
    Cuando la coordinación del curso abre P9 sin elegir año ni ciclo
    Entonces el riel trae «AÑO, CICLO», «PI» y «PROFESOR»
    Y el título dice «2 de 3 profesores con más de un periodo subieron entre su primer y su último periodo»
    Y el gráfico dice «todos con la misma escala de 60 % a 100 %» y nombra a los tres profesores

  # Cambio del 2026-12-18 (spec 026, US-343). Antes se llamaba «Elegir un profesor deja solo sus secciones en los dos gráficos» y
  # comprobaba «Profesor Inventado Setecientos Tres» con 2,60 y los dos gráficos del tablero. Ahora, al elegir un profesor, la
  # pieza de gráficos pequeños pasa a una línea del curso con su título.
  @spec011 @corte1 @US-182 @delegado_a_vitest
  Escenario: con un profesor elegido la pieza pasa de los gráficos pequeños a una línea del curso con su título
    Dado el Tres, que baja de 82 a 80 entre 2024-1 y 2026-1, y el Uno, que sube de 70 a 76
    Cuando elige su mosaico en «PROFESOR»
    Entonces la línea de contexto dice «Química General, todos los periodos, 2 secciones, las dos de Profesor Inventado Tres.»
    Y la línea dice «El curso bajó 2,0 puntos entre 2024-1 y 2026-1» con «82,0 %» y «80,0 %», los dos «En la meta»
    Y al elegir al Uno la línea dice «El curso subió 6,0 puntos entre 2024-1 y 2026-1»

  # Cambio del 2026-12-18 (spec 026, US-343 y AD-443). Antes se llamaba «P9 muestra solo los segmentadores y los dos gráficos del
  # tablero» y listaba «AÑO, CICLO», «CURSO», «PI», «PROFESOR», «Competencia» y «Nivel». Los mosaicos de P9 ahora dependen de la
  # vista y ninguna trae «Competencia» (J-209), y los dos gráficos salieron. El título pasa a lo que no debe pasar.
  @spec011 @corte1 @US-182 @delegado_a_vitest
  Escenario: sin ningún gráfico viejo: ni área, ni líneas de aprobados, ni tabla de secciones (lo que no debe pasar)
    Cuando la coordinación del curso abre P9
    Entonces P9 no trae la tabla «Secciones»
    Y el lienzo no dibuja ningún área
    Y la pantalla no escribe «Alumnos Aprobados», «Promedio de CALIFICACIÓN» ni «Secciones Aprobadas»

  # Cambio del 2026-12-18 (spec 026, US-354). Antes se llamaba «La tabla de P10 ordena por porcentaje y colorea según el rango» y
  # comprobaba la tabla con fila Total y el corte de 84,0. La tabla salió: P10 es una sola pieza de barras por nivel del curso
  # en el plan y competencia, y la fila de G4 dice su porcentaje y su estado.
  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F8). La línea de contexto decía «Cubre los 3 cursos con resultados en este
  # periodo» junto a «todos los periodos». Ahora dice «Cubre los 3 cursos con resultados», sin «en este periodo».
  @spec011 @corte1 @US-183 @delegado_a_vitest
  Escenario: elegir una competencia deja su fila, con el título de una sola fila, y el contexto cuenta lo elegido
    Dado la semilla de Ambiental con la descripción del SO
    Cuando elige «G4» en «Competencia»
    Entonces la línea de contexto dice «Ingeniería Ambiental, todos los periodos. Cubre los 3 cursos con resultados, con 4 secciones y 3 profesores.»
    Y la pieza trae solo «Refuerzo, G4 Trabajo colaborativo» con «73,3 %» y «Debajo de la meta»
    Y el título dice «Refuerzo, G4 Trabajo colaborativo está debajo de la meta»

  # Cambio del 2026-12-18 (spec 026, US-354). Antes se llamaba «Las barras de secciones ponen primero el periodo con más
  # secciones aprobadas» y ordenaba 2026-2 y 2024-2 en las barras de secciones y en la barra al 100 %, que salieron con AD-443.
  # Ahora elegir un periodo deja solo lo medido en él.
  @spec011 @corte1 @US-183 @delegado_a_vitest
  Escenario: elegir un periodo deja solo lo medido en él: 2024-2 trae la 450002 con 9 de 15, que es 60,0 %
    Dado la semilla de Ambiental con la descripción del SO
    Cuando marca 2024-2 en «AÑO, CICLO»
    Entonces «Competencia» ofrece solo «G4»
    Y la pieza trae «Refuerzo, G4 Trabajo colaborativo» con «60,0 %» y «Debajo de la meta»

  # Cambio del 2026-12-18 (spec 026, T805). Antes se llamaba «Un segmentador muestra solo los valores que dejan los demás» y
  # elegía la 701 en «SECCIÓN» de P8 con la semilla de Química. Ahora comprueba lo mismo con la semilla de la coordinación del
  # curso, y el mosaico «PROFESOR» sale del riel cuando queda un solo profesor (AD-441).
  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: un mosaico muestra solo los valores que dejan los demás, y el de profesor sale del riel cuando queda uno solo (AD-441)
    Dado un curso de 8 secciones y 4 profesores con la semilla de la coordinación del curso
    Cuando elige a «Profesor Inventado Uno» en «PROFESOR»
    Entonces «SECCIÓN» muestra solo la 301 y la 302
    Y «PROFESOR» sigue mostrando a los cuatro profesores, porque el profesor elegido es el que filtra
    Y al quitar al profesor y elegir la 303 en «SECCIÓN», el mosaico «PROFESOR» sale del riel

  # Cambio del 2026-12-18 (spec 026, US-346 y AD-446). Antes decía que cada gráfico dice «No hay datos para lo elegido.». Ahora
  # el vacío se dice una sola vez en el lienzo y ninguna pieza lo repite. Antes se llamaba «Lo elegido que deja de encajar sigue
  # visible y deja los visuales sin datos».
  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: lo elegido que deja de encajar sigue visible y deja el vacío una sola vez
    Dado 2025-1 y 2026-1 elegidos en «AÑO, CICLO» de P9 y «Profesor Inventado Varias», que solo dicta en 2026-1, elegido en «PROFESOR»
    Cuando quita 2026-1 de «AÑO, CICLO»
    Entonces «Profesor Inventado Varias» sigue visible y elegido
    Y «No hay datos para lo elegido.» aparece una sola vez
    Y el lienzo no dibuja ninguna pieza

  # Cambio del 2026-12-18 (spec 026, T805). Antes se llamaba «Ctrl con clic suma un mosaico y un clic en el único elegido vuelve
  # a todos» y comprobaba las secciones elegidas. Ahora la tarjeta también sigue lo elegido, y el título dice «y la tarjeta
  # sigue lo elegido».
  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: Ctrl con clic suma un mosaico y un clic en el único elegido vuelve a todos, y la tarjeta sigue lo elegido
    Dado un curso de 8 secciones y 4 profesores con la semilla de la coordinación del curso
    Cuando hace clic en la 301 y Ctrl con clic en la 302 de «SECCIÓN»
    Entonces quedan elegidas la 301 y la 302, y la tarjeta dice «280 de 400 calificaciones»
    Y cuando hace Ctrl con clic en la 301 y después clic en la 302, ningún mosaico queda elegido y la tarjeta dice «1224 de 1600 calificaciones»

  # Cambio del 2026-12-18 (spec 026, US-184). Antes se llamaba «Un valor que falta se muestra (En blanco)» y abría P8 con 5643
  # sin competencias. Ahora lo comprueba la función que arma las opciones de los segmentadores, y «(En blanco)» no entra en la
  # leyenda de competencias porque no es una competencia.
  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: una fila sin competencias es una entrada con competencia y nivel «(En blanco)»
    Dado 5643 de IND-2026 sin competencias (D-60)
    Cuando se calculan las opciones de los segmentadores de competencia y de nivel
    Entonces cada uno ofrece solo el valor «(En blanco)», sin elegir

  # Cambio del 2026-12-18 (spec 026, US-184). Antes se llamaba «Marcar un año elige sus ciclos y desmarcar un ciclo deja el otro»,
  # con la inicial en mayúscula. Ahora, con un solo periodo elegido, P9 dice que ningún profesor tiene más de un periodo.
  @spec011 @corte1 @US-185 @delegado_a_vitest
  Escenario: marcar un año elige sus ciclos y desmarcar un ciclo deja el otro
    Cuando marca 2025 en «AÑO, CICLO» de P9
    Entonces quedan elegidos 2025-1 y 2025-2
    Y al desmarcar 2025-2 queda elegido 2025-1 y el cuadrito de 2025 vale `mixed`
    Y P9 dice «Ningún profesor tiene más de un periodo con estos filtros»

  @spec011 @corte1 @US-185 @delegado_a_vitest
  Escenario: P8 nace con el periodo de la cabecera elegido
    Dado la cabecera en 2026-1
    Cuando abre P8
    Entonces «AÑO, CICLO» trae marcados 2026 y su ciclo 1

  # Cambio del 2026-12-18 (spec 026, US-340 y AD-443). Antes se llamaba «El promedio se redondea a dos decimales con la mitad hacia
  # arriba» y comprobaba un promedio de «1,01» para una sección con 199 estudiantes en el nivel 1 y 1 en el nivel 2. El promedio
  # salió de P8, P9 y P10 con «Promedio Nota» (AD-443). Los vectores de promedio y de porcentaje de secciones salieron con sus
  # funciones (AD-443). La mitad hacia arriba que P8 escribe es la del porcentaje.
  @spec011 @corte1 @US-188 @delegado_a_vitest
  Escenario: una sección con 13 de 16 sale con 81,3 %, la mitad hacia arriba, y no con 81,2 %
    Dado una 705 con 13 de 16
    Cuando la coordinación abre P8
    Entonces la fila de la 705 dice «81,3 %» y no «81,2 %»

  # Cambio del 2026-12-18 (spec 026, US-340 y AD-443). Antes se llamaba «El porcentaje sale de sumar logrados y calificados» y
  # comprobaba la fila Total de la tabla en «80,6 %» y la 705 sola en «81,3 %», que ahora es el escenario de arriba. Ahora la
  # cifra está en la tarjeta de la meta.
  @spec011 @corte1 @US-188 @delegado_a_vitest
  Escenario: el porcentaje sale de sumar logrados y calificados, no de promediar los porcentajes de las secciones
    Dado la 701 con 5 de 5, la 702 con 4 de 5, la 703 con 3 de 5 y una 705 con 13 de 16
    Cuando la coordinación abre P8
    Entonces la tarjeta dice «25 de 31 alumnos» y «80,6 %»

  # Cambio del 2026-12-18 (spec 026, US-340). Antes decía que el promedio y el porcentaje del PI 6.1 eran los del curso en la
  # ruta 20 (3.07 y 80.0). El promedio salió de P8 con «Promedio Nota» (AD-443), así que queda el porcentaje. El título no
  # cambia, y el humo de Playwright se pone al día en T822.
  @spec011 @corte1 @US-188 @playwright
  Escenario: Las cifras de P8 coinciden con la ruta 20 y el porcentaje de cada sección con su R-17
    Dado la API local con la semilla
    Cuando P8 suma las filas sin segmentadores
    Entonces el porcentaje del PI 6.1 es el del curso en la ruta 20 (80.0)
