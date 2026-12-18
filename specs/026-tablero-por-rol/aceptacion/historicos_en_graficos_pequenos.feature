# language: es
#
# Escenarios de aceptación de US-350 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Los históricos en gráficos pequeños, en P9,
# para la coordinación del curso (uno por profesor) y la de la carrera (uno por curso).
# Spec: specs/026-tablero-por-rol/spec.md, FR-315 y FR-322.
#
# Este archivo usa solo datos inventados, con 999101 «Química General» en 2024-1, 2025-1 y 2026-1, correos del dominio reservado
# example.invalid y «Profesor Inventado Uno» a «Profesor Inventado Tres». Los escenarios con @delegado_a_vitest los prueba Vitest en
# el Front con la API simulada.

Característica: Los históricos en gráficos pequeños
  Como coordinación del curso o de la carrera, quiero ver la evolución de cada profesor o de cada curso en gráficos pequeños con la misma
  escala, para comparar sin mezclar líneas.

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Un gráfico pequeño por profesor con la misma escala y la meta
    Dado coordinacion.quimica@example.invalid con 999101 en 2024-1, 2025-1 y 2026-1 y con tres profesores, cuyo valor más bajo es 68,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces la pantalla trae tres gráficos pequeños con el nombre de cada profesor como título
    Y el subtítulo dice «todos con la misma escala de 50 % a 100 %»
    Y cada gráfico lleva la marca de la meta

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F13). El escenario se llamaba «El último gráfico ocupa todo el ancho si son
  # impares», y el tercero de tres ocupaba las dos columnas y medía el doble. Ahora la grilla reparte las filas por igual y ningún gráfico
  # ocupa las dos columnas.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Todos los gráficos pequeños tienen el mismo ancho, sean pares o impares
    Dado coordinacion.quimica@example.invalid con 999101 en tres periodos y con tres profesores
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces los gráficos de Profesor Inventado Uno y Profesor Inventado Dos van en dos columnas
    Y el de Profesor Inventado Tres mide lo mismo de ancho y de alto que los otros dos
    Y ningún gráfico ocupa las dos columnas

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: El título cuenta cuántos profesores subieron entre su primer y su último periodo
    Dado Profesor Inventado Uno y Profesor Inventado Dos con 70,0 % en 2024-1 y 76,0 % en 2026-1, y Profesor Inventado Tres con 82,0 % y 80,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el título dice «2 de 3 profesores con más de un periodo subieron entre su primer y su último periodo»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F14, R26-017). Con un solo profesor de más de un periodo el título decía «1 de 1
  # profesor con más de un periodo subió entre su primer y su último periodo». Ahora nombra al único y dice si subió, bajó o se mantuvo.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Un solo profesor con más de un periodo se nombra como el único
    Dado Profesor Inventado Uno con 70,0 % en 2024-1 y 76,0 % en 2026-1, y Profesor Inventado Dos y Profesor Inventado Tres con resultados solo en 2026-1
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el título dice «El único profesor con más de un periodo subió entre su primer y su último periodo»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G4, R26-018). El escenario se llamaba “Un profesor con un solo periodo trae una
  # frase en lugar del gráfico”, y la frase «Solo tiene datos en 2026-1, con 78,0 %. Hace falta más de un periodo para ver su evolución.»
  # ocupaba una caja de la grilla del alto de un gráfico. Ahora el profesor con un solo periodo va en una fila compacta de una línea
  # debajo de la grilla, con su estado como Status badge.
  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K5, R26-018 y R26-029). El estado de la fila ya no es el Status badge
  # cuadrado de las barras, y es el punto de la leyenda de P9, lleno en la meta y con borde debajo, con el texto «En la meta» o «Debajo de
  # la meta». Así P9 tiene una sola codificación.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Un profesor con un solo periodo va en una fila compacta debajo de la grilla y no en una caja de la grilla
    Dado Profesor Inventado Uno y Profesor Inventado Dos con tres periodos, y Profesor Inventado Tres con resultados solo en 2026-1, con 78,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces debajo de la grilla una fila compacta dice «Profesor Inventado Tres solo tiene datos en 2026-1, con 78,0 %.»
    Y esa fila lleva el estado «Debajo de la meta» con el punto de la leyenda de P9, sin contorno ni ícono
    Y la grilla no trae ninguna caja de Profesor Inventado Tres
    Y la pantalla no dice «Hace falta más de un periodo para ver su evolución»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G4, R26-018 y R26-055). Un profesor sin ningún dato va en una fila compacta
  # sin Status badge, porque no tiene estado que decir.
  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K5 y R26-055). La fila sin datos sigue sin ningún marcador de estado.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Un profesor sin datos va en una fila compacta con «Sin datos» y sin estado
    Dado Profesor Inventado Uno con tres periodos, y Profesor Inventado Cuatro sin ninguna calificación en 2026-1
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces debajo de la grilla una fila compacta dice «Profesor Inventado Cuatro · Sin datos»
    Y esa fila no lleva ningún marcador de estado

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G4 y R26-018). Si ningún elemento tiene más de un periodo, la pieza son solo
  # filas compactas y su título no cambia.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Sin ningún gráfico, la pieza son solo filas compactas y el título dice que ninguno tiene más de un periodo
    Dado Profesor Inventado Uno, Profesor Inventado Dos y Profesor Inventado Tres con resultados solo en 2026-1
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el título dice «Ningún profesor tiene más de un periodo con estos filtros»
    Y la pantalla no trae ningún gráfico pequeño
    Y la pantalla trae tres filas compactas, una por profesor

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F14, R26-017). La carrera con un solo curso de más de un periodo decía «1 de 1
  # curso con más de un periodo subió entre su primer y su último periodo».
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Un solo curso con más de un periodo se nombra como el único
    Dado coordinacion.industrial@example.invalid con 999103 en 2024-1 y 2026-1, con 80,0 % y 76,0 %, y 999104 solo en 2026-1
    Cuando coordinacion.industrial@example.invalid abre el histórico
    Entonces el título dice «El único curso con más de un periodo bajó entre su primer y su último periodo»

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: La carrera trae un gráfico pequeño por curso
    Dado coordinacion.industrial@example.invalid con Industrial en 2024-1, 2025-1 y 2026-1 y los cursos 999103 y 999104
    Cuando coordinacion.industrial@example.invalid abre el histórico
    Entonces la pantalla trae un gráfico pequeño por el curso 999103 y otro por el 999104
    Y ninguna tarjeta lleva el nombre de un profesor

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K5 y R26-018). La fila compacta usa el mismo punto que la leyenda de P9,
  # con las mismas clases, y no dibuja ningún ícono ni el borde del Status badge.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: La fila compacta usa el mismo punto que la leyenda de P9
    Dado Profesor Inventado Uno y Profesor Inventado Dos con tres periodos, y Profesor Inventado Tres con resultados solo en 2026-1, con 78,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el punto de la fila de Profesor Inventado Tres tiene las mismas clases que el punto «Debajo de la meta» de la leyenda
    Y la fila no dibuja ningún ícono ni el borde del Status badge

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K3, R26-046). Cada gráfico es de un solo curso, así que la carrera con un
  # PI y varios cursos dice «Alumnos». Antes la unidad era la de toda la vista y decía «Calificaciones».
  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K3 y R26-046). El Dado da el valor mínimo de 70,0 %, que fija el piso de
  # 60 % de la escala, porque sin porcentajes el 60 no se deriva de los datos.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: El subtítulo de la carrera dice alumnos con un PI aunque haya varios cursos porque cada gráfico es de un solo curso
    Dado coordinacion.industrial@example.invalid con el PI 4.1 en 999103 y 999104, cada curso en dos periodos y un valor mínimo de 70,0 %
    Cuando coordinacion.industrial@example.invalid abre el histórico
    Entonces el subtítulo dice «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo, todos con la misma escala de 60 % a 100 %»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K3 y R26-046). Con dos PI en el mismo curso, un mismo alumno cuenta una
  # vez por indicador, y el subtítulo dice «Calificaciones».
  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K3 y R26-046). El Dado da el valor mínimo de 70,0 %, que fija el piso de
  # 60 % de la escala.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: El subtítulo de la carrera dice calificaciones con dos PI
    Dado coordinacion.industrial@example.invalid con los PI 4.1 y 4.2 en 999103 y 999104, cada curso en dos periodos y un valor mínimo de 70,0 %
    Cuando coordinacion.industrial@example.invalid abre el histórico
    Entonces el subtítulo dice «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo, todos con la misma escala de 60 % a 100 %»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K3, R26-046). El piso de la escala sale solo de los gráficos que se
  # dibujan, así que una fila compacta de 50,0 % no baja la escala de dos gráficos. Antes salía de todas las series.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Una fila compacta de 50,0 % no baja la escala de los gráficos
    Dado Profesor Inventado Uno y Profesor Inventado Dos con tres periodos y un valor mínimo de 70,0 %, y Profesor Inventado Tres con resultados solo en 2026-1, con 50,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el subtítulo dice «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo, todos con la misma escala de 60 % a 100 %»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K3 y R26-046). Con un solo gráfico el subtítulo no dice «todos», porque no
  # hay otros con quien compartir la escala.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Con un solo gráfico el subtítulo dice «con la escala» y no «todos»
    Dado Profesor Inventado Uno con tres periodos y un valor mínimo de 70,0 %, y Profesor Inventado Tres con resultados solo en 2026-1, con 50,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el subtítulo dice «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo, con la escala de 60 % a 100 %»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K3 y R26-046). Sin ningún gráfico no hay eje que explicar, y el
  # subtítulo no dice escala.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Sin ningún gráfico el subtítulo no dice escala
    Dado Profesor Inventado Uno, Profesor Inventado Dos y Profesor Inventado Tres con resultados solo en 2026-1
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el subtítulo dice «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo»
    Y el subtítulo no dice «escala»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M2 y R26-046). Si la escala parte de cero, el subtítulo calla el rango,
  # como la línea de P9, y dice «todos con la misma escala». Antes decía «todos con la misma escala de 0 % a 100 %». Un valor mínimo
  # menor que 20,0 % da el piso de cero.
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Con la escala desde cero y dos gráficos el subtítulo dice «todos con la misma escala» sin rango
    Dado Profesor Inventado Uno y Profesor Inventado Dos con tres periodos y un valor mínimo de 5,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el subtítulo dice «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo, todos con la misma escala»
    Y el subtítulo no dice «0 % a 100 %»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M2 y R26-046). Con un solo gráfico y la escala desde cero el subtítulo
  # no dice nada de la escala. Antes decía «con la escala de 0 % a 100 %».
  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Con la escala desde cero y un solo gráfico el subtítulo no dice escala
    Dado Profesor Inventado Uno con tres periodos y un valor mínimo de 5,0 %, y Profesor Inventado Tres con resultados solo en 2026-1, con 50,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el subtítulo dice «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo»
    Y el subtítulo no dice «escala»
