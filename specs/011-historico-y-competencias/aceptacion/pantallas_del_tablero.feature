# language: es
#
# Escenarios de aceptación de US-180 a US-186 y de los tres escenarios de pantalla de US-188 de la spec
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

Característica: Pantallas P8, P9 y P10 idénticas al tablero
  Como coordinación, quiero ver en el sistema las mismas páginas, segmentadores y cifras que en el tablero de Power BI,
  para acompañar al profesor con lo que ya conoce.

  @spec011 @corte1 @US-180 @delegado_a_vitest
  Escenario: P8 escribe las tarjetas, la torta y la barra al 100 % con las cifras del curso
    Dado 5643 en 2026-1 con la semilla
    Cuando la coordinación abre P8 con 2026-1 y 5643 elegidos
    Entonces «Promedio Nota» dice «3,07» y «% Profesores Aprobados» dice «66,67 %»
    Y la torta «Secciones Aprobadas y Secciones No Aprobadas» rotula «2 (66,67 %)» y «1 (33,33 %)»
    Y la barra «Alumnos Aprobados y Alumnos Desaprobados» parte el ancho en 80 y 20

  # El 2026-12-11 la spec 022 (US-279, T355) cambia el título y el botón de este escenario, porque en P8 la entrada a P12
  # «Ver el R-18 del curso» reemplaza a la descarga del R-18 propuesto.
  @spec011 @corte1 @US-180 @delegado_a_vitest
  Escenario: P8 conserva la entrada al R-18 y la franja provisional sobre el lienzo
    Dado las cargas con R-2026-BORRADOR
    Cuando abre P8 con 5643 elegido
    Entonces sobre el lienzo aparecen «Cifras provisionales.» y el botón «Ver el R-18 del curso»
    Y ningún visual del lienzo repite la franja

  @spec011 @corte1 @US-180 @playwright
  Escenario: P8 apila sus visuales a 375 px sin desplazar la página de lado
    Cuando abre P8 a 375 px
    Entonces segmentadores y visuales quedan en una columna
    Y la página no se desplaza de lado
    Y la tabla y el gráfico de columnas se desplazan dentro de su región

  @spec011 @corte1 @US-181 @delegado_a_vitest
  Escenario: La tabla de P8 ordena por profesor descendente y colorea el porcentaje con la meta
    Dado 5643 en 2026-1 con la semilla
    Cuando la coordinación abre P8 con 2026-1 y 5643 elegidos
    Entonces la tabla trae, en este orden, la 701 de «Profesor Inventado Setecientos Uno» con «3,40» y «100,0 %» en verde agua, la 703 de «Profesor Inventado Setecientos Tres» con «2,60» y «60,0 %» en coral, y la 702 de «Profesor Inventado Setecientos Dos» con «3,20» y «80,0 %» en verde agua
    Y la fila Total dice «3,07» y «80,0 %»
    Y cada color tiene su texto «En la meta» o «Debajo de la meta»

  @spec011 @corte1 @US-181 @delegado_a_vitest
  Escenario: El gráfico de columnas ordena a los profesores por su promedio
    Dado 5643 en 2026-1 con la semilla
    Cuando la coordinación abre P8 con 2026-1 y 5643 elegidos
    Entonces «Promedio de CALIFICACIÓN» con el subtítulo «por PROFESOR y PI» pone a «Profesor Inventado Setecientos Uno» (3,40), «Profesor Inventado Setecientos Dos» (3,20) y «Profesor Inventado Setecientos Tres» (2,60), con una columna por PI y la leyenda «6.1»

  @spec011 @corte1 @US-181 @delegado_a_vitest
  Escenario: Una sección sin profesor y una con dos profesores se nombran como en el tablero
    Dado la 705 sin profesor y la 706 con «Profesor Inventado Varias» y «Profesor Inventado Setecientos Uno»
    Cuando la coordinación abre P8
    Entonces la fila de la 705 dice «(En blanco)»
    Y la de la 706 nombra a los dos separados por coma
    Y en el gráfico de columnas la 706 suma a cada uno de sus dos profesores

  @spec011 @corte1 @US-181 @delegado_a_vitest
  Escenario: Una sección sin meta definida va sin color
    Dado la 707 con su conjunto de reglas sin META_LOGRO
    Cuando la coordinación abre P8
    Entonces su porcentaje va sin fondo y dice «Sin meta definida»

  @spec011 @corte1 @US-182 @delegado_a_vitest
  Escenario: El área del promedio y las líneas de aprobados recorren los periodos
    Dado la semilla de 5643 en 2025-1, 2025-2 y 2026-1
    Cuando abre P9 sin elegir año ni ciclo
    Entonces el gráfico de área «Promedio de CALIFICACIÓN» «por Periodo» pone 2026-1 (3,07), 2025-2 (2,75) y 2025-1 (2,70)
    Y el gráfico de líneas «Alumnos Aprobados y Alumnos Desaprobados» «por Periodo» pone 2026-1 (12 y 3), 2025-2 (8 y 4) y 2025-1 (6 y 4)

  @spec011 @corte1 @US-182 @delegado_a_vitest
  Escenario: Elegir un profesor deja solo sus secciones en los dos gráficos
    Dado «Profesor Inventado Setecientos Tres» solo en la 703 de 2026-1
    Cuando elige su mosaico en «PROFESOR»
    Entonces el mosaico queda elegido con `aria-pressed` verdadero
    Y los dos gráficos muestran solo 2026-1 con 2,60, 3 aprobados y 2 desaprobados

  @spec011 @corte1 @US-182 @delegado_a_vitest
  Escenario: P9 muestra solo los segmentadores y los dos gráficos del tablero
    Cuando la coordinación abre P9
    Entonces P9 no trae tabla de secciones ni barras
    Y sus segmentadores son «AÑO, CICLO», «CURSO», «PI», «PROFESOR», «Competencia» y «Nivel»

  @spec011 @corte1 @US-183 @delegado_a_vitest
  Escenario: La tabla de P10 ordena por porcentaje y colorea según el rango
    Dado la semilla de Ambiental
    Cuando elige 2026-2 en «Periodo» y «G4» en «Competencia»
    Entonces la tabla ordena «5674 · 401» con 9, «3,30» y «90,0 %», «450002 · 413» con 12, «3,07» y «80,0 %», y «6511 · 401» con 3, «2,80» y «60,0 %»
    Y solo 90,0 % va en el tramo alto, porque el corte es 60,0 más el 80 % de 30,0, que da 84,0
    Y la fila Total dice 24, «3,10» y «80,0 %»

  @spec011 @corte1 @US-183 @delegado_a_vitest
  Escenario: Las barras de secciones ponen primero el periodo con más secciones aprobadas
    Dado la semilla con «G4» elegida y sin periodo elegido
    Cuando la coordinación abre P10
    Entonces «Secciones Aprobadas y Secciones No Aprobadas» «por Periodo» pone 2026-2 (2 y 1) antes que 2024-2 (0 y 1)
    Y la barra al 100 % pone 2026-2 (24 y 6) antes que 2024-2 (9 y 6)

  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: Un segmentador muestra solo los valores que dejan los demás
    Dado 2026-1 de la semilla
    Cuando elige la 701 en «SECCIÓN» de P8
    Entonces «PROFESOR» muestra solo «Profesor Inventado Setecientos Uno»

  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: Lo elegido que deja de encajar sigue visible y deja los visuales sin datos
    Dado 2025-1 y 2026-1 elegidos en «AÑO, CICLO» de P9 y «Profesor Inventado Varias», que solo dicta en 2026-1, elegido en «PROFESOR»
    Cuando quita 2026-1 de «AÑO, CICLO» con Ctrl y clic
    Entonces «Profesor Inventado Varias» sigue visible y elegido
    Y cada gráfico dice «No hay datos para lo elegido.»

  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: Ctrl con clic suma un mosaico y un clic en el único elegido vuelve a todos
    Cuando hace clic en la 701 y Ctrl con clic en la 702 de «SECCIÓN»
    Entonces quedan elegidas la 701 y la 702
    Y cuando hace Ctrl con clic en la 701 y después clic en la 702, ningún mosaico queda elegido y los visuales vuelven a todas las secciones

  @spec011 @corte1 @US-184 @delegado_a_vitest
  Escenario: Un valor que falta se muestra (En blanco)
    Dado 5643 de IND-2026 sin competencias (D-60)
    Cuando abre P8
    Entonces «Nivel» y «Competencia» muestran el mosaico «(En blanco)»

  @spec011 @corte1 @US-185 @delegado_a_vitest
  Escenario: Marcar un año elige sus ciclos y desmarcar un ciclo deja el otro
    Cuando marca 2025 en «AÑO, CICLO» de P9
    Entonces quedan elegidos 2025-1 y 2025-2
    Y al desmarcar 2025-2 queda elegido 2025-1 y el cuadrito de 2025 vale `mixed`

  @spec011 @corte1 @US-185 @delegado_a_vitest
  Escenario: P8 nace con el periodo de la cabecera elegido
    Dado la cabecera en 2026-1
    Cuando abre P8
    Entonces «AÑO, CICLO» trae marcados 2026 y su ciclo 1

  @spec011 @corte1 @US-186 @delegado_a_vitest
  Escenario: El texto filtra por la competencia que contiene lo escrito
    Dado la semilla de Ambiental en 2026-2
    Cuando escribe «g3» en «Competencia» de P9 y pulsa Enter
    Entonces P9 suma solo la fila de 6511-401 en el PI 3.1 (2,40 de promedio)
    Y una región `aria-live` dice «1 fila»
    Y al vaciar el campo vuelven todas las filas

  @spec011 @corte1 @US-188 @delegado_a_vitest
  Escenario: El promedio se redondea a dos decimales con la mitad hacia arriba
    Dado una sección con 199 estudiantes en el nivel 1 y 1 en el nivel 2, que suman 201 en 200
    Cuando la coordinación abre P8
    Entonces su promedio es «1,01» y no «1,00»

  @spec011 @corte1 @US-188 @delegado_a_vitest
  Escenario: El porcentaje sale de sumar logrados y calificados
    Dado la 701 con 5 de 5, la 702 con 4 de 5, la 703 con 3 de 5 y una 705 con 13 de 16
    Cuando la coordinación abre P8
    Entonces la fila Total dice «80,6 %», que es 25 de 31
    Y la 705 sola dice «81,3 %»

  @spec011 @corte1 @US-188 @playwright
  Escenario: Las cifras de P8 coinciden con la ruta 20 y el porcentaje de cada sección con su R-17
    Dado la API local con la semilla
    Cuando P8 suma las filas sin segmentadores
    Entonces el promedio y el porcentaje del PI 6.1 son los del curso en la ruta 20 (3.07 y 80.0)
