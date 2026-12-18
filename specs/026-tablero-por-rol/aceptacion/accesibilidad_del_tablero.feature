# language: es
#
# Escenarios de aceptación de US-361 de la spec 026-tablero-por-rol (épica EP-26, propuesta). La accesibilidad de las piezas del
# tablero, con las reglas de la sección 6 de `pages/tableros.md`.
# Spec: specs/026-tablero-por-rol/spec.md, FR-322.
#
# Este archivo usa solo datos inventados, correos del dominio reservado example.invalid y el periodo 2026-1. Los escenarios con
# @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Accesibilidad del tablero
  Como persona que usa un lector de pantalla, el teclado o colores forzados, quiero leer cada pieza del tablero, para no depender de la
  vista ni del color.

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F4, R26-052). La fila de la tabla oculta de la tarjeta decía «Distancia con la
  # meta». Ahora dice «Distancia a la meta», el término del glosario de la spec.
  @spec026 @corte1 @US-361 @delegado_a_vitest
  Escenario: Cada gráfico tiene nombre y una tabla oculta con las mismas cifras
    Dado coordinacion.industrial@example.invalid con resultados de Industrial en 2026-1
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces cada SVG tiene role «img» y aria-labelledby con el título de su pieza
    Y cada pieza trae una tabla sr-only con las mismas cifras que dibuja
    Y la tabla de la tarjeta de la meta trae la fila «Distancia a la meta»

  @spec026 @corte1 @US-361 @delegado_a_vitest
  Escenario: Ningún estado depende solo del color
    Dado coordinacion.industrial@example.invalid con cursos en la meta y debajo de la meta
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces cada estado lleva un ícono y la palabra «En la meta» o «Debajo de la meta»

  @spec026 @corte1 @US-361 @delegado_a_vitest
  Escenario: La página no se desplaza de lado a ningún ancho
    Dado coordinacion.industrial@example.invalid con resultados de Industrial en 2026-1
    Cuando abre el resumen con un ancho de 1366, de 768 y de 375 píxeles
    Entonces el ancho del documento no pasa del ancho de la ventana en ninguno

  @spec026 @corte1 @US-361 @delegado_a_vitest
  Escenario: En un contenedor angosto el riel se pliega detrás de un botón
    Dado coordinacion.industrial@example.invalid con el periodo 2026-1 y el PI 4.1 elegidos, en una ventana de 375 píxeles
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el riel está plegado
    Y el botón dice «Filtros (2)»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F6, R26-023). El rótulo del mosaico y el de la casilla de la lista se cortaban
  # en una línea con «…», y «Profesor Inventado Setecientos» quedaba en «Profesor Inventado Setecient…». Ahora el mismo texto se parte en
  # hasta dos líneas, y el rótulo entero sigue siendo el nombre accesible del botón.
  @spec026 @corte1 @US-361 @delegado_a_vitest
  Escenario: Un rótulo largo del riel se parte en hasta dos líneas y conserva su nombre accesible
    Dado coordinacion.quimica@example.invalid con 999101 de 2026-1 y el profesor «Profesor Inventado Setecientos», con un rótulo más largo que el mosaico
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces el mosaico y la casilla de la lista parten el rótulo en hasta dos líneas y no lo cortan con «…»
    Y el nombre accesible del botón es el rótulo entero

  @spec026 @corte1 @US-361 @delegado_a_vitest
  Escenario: Con colores forzados las barras conservan su contorno
    Dado coordinacion.industrial@example.invalid con resultados de Industrial en 2026-1 y los colores forzados
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces cada barra y cada marca de la meta conserva su contorno
