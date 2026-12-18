# language: es
#
# Escenarios de aceptación de US-357 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Los títulos dicen la conclusión, sin la
# cifra de su pieza, y cambian con los filtros.
# Spec: specs/026-tablero-por-rol/spec.md, FR-319.
#
# Este archivo usa solo datos inventados, con la sección 999101/701 y los PI 4.1 a 4.3, correos del dominio reservado example.invalid y
# el periodo 2026-1. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Títulos con la conclusión
  Como persona que lee el tablero, quiero que el título de cada pieza me diga la conclusión, para no tener que deducirla del gráfico.

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: El título dice cuál es el indicador más bajo sin su cifra
    Dado profesor.701@example.invalid con el PI 4.1 en 72,0 %, el PI 4.2 en 84,0 % y el PI 4.3 en 96,0 %
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «El PI 4.1 es el más bajo»
    Y el título no trae «72,0 %»

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Un empate en el más bajo nombra a los dos indicadores
    Dado profesor.701@example.invalid con el PI 4.1 y el PI 4.2 en 72,0 % y el PI 4.3 en 96,0 %
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «Los PI 4.1 y 4.2 son los más bajos»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, S2, R26-039). Con todos los indicadores en la meta el título decía «Todos los PI
  # están en la meta y el más bajo es el PI 4.1». Ahora dice «llegaron a la meta», igual que los títulos de las secciones, los cursos y los
  # profesores.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando todos los indicadores llegan el título nombra al más bajo
    Dado profesor.701@example.invalid con el PI 4.1 en 84,0 %, el PI 4.2 en 90,0 % y el PI 4.3 en 96,0 %
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «Todos los PI llegaron a la meta y el más bajo es el PI 4.1»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F9, R26-010). La tarjeta escribía siempre su línea de cuenta, y con todas las
  # secciones en la meta decía «Las 3 secciones llegaron a la meta.» junto al título de la pieza por sección, que dice lo mismo. Ahora la
  # línea «todos llegaron» no se escribe cuando otra pieza de secciones, cursos o profesores dice «todos llegaron» con al menos tantos
  # elementos, y se queda cuando la pieza tiene menos (los dos escenarios siguientes y el de los cursos con cinco secciones). La primera
  # versión del cambio comparaba el texto de la línea con el título de otra pieza, y esta regla con datos la reemplaza.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando todas las secciones llegan el título lo dice con su número
    Dado profesor.701@example.invalid con tres secciones de 2026-1, todas con 80 % o más
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por sección dice «Las 3 secciones llegaron a la meta»
    Y la tarjeta no escribe «Las 3 secciones llegaron a la meta.»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F9, R26-011 y R26-041). Con todos los cursos en la meta el título de la pieza por
  # curso decía «Los 3 cursos están en la meta» y la tarjeta «Los 3 cursos llegaron a la meta.», dos formas de decir lo mismo. Ahora los dos
  # dicen «llegaron a la meta» y la tarjeta calla la suya. Con tres secciones, una por curso, la pieza por curso (M = 3) también cubre la
  # línea de secciones (N = 3), así que la tarjeta no escribe ninguna cuenta.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando todos los cursos llegan el título lo dice y la tarjeta no repite ninguna cuenta
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1, de una sección cada uno, todos con 80 % o más
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el título de la pieza por curso dice «Los 3 cursos llegaron a la meta»
    Y la tarjeta no escribe «Los 3 cursos llegaron a la meta.»
    Y la tarjeta no escribe «Las 3 secciones llegaron a la meta.»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F9, R26-010 y R26-011). La línea se queda cuando la pieza que dice «todos llegaron»
  # tiene menos elementos que la línea. Aquí la pieza por curso tiene 3 cursos (M = 3) y la línea de secciones cuenta 5 (N = 5), y ninguna
  # pieza dice lo que dice esa línea.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando todos los cursos llegan pero hay más secciones la tarjeta conserva la cuenta de secciones
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1 y cinco secciones, todas con 80 % o más
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el título de la pieza por curso dice «Los 3 cursos llegaron a la meta»
    Y la tarjeta no escribe «Los 3 cursos llegaron a la meta.»
    Y la tarjeta escribe «Las 5 secciones llegaron a la meta.»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G3, R26-041). Si alguna fila no tiene datos, el título de la pieza por curso
  # dice «con datos» después del número, porque la pieza dibuja más filas que las contadas. Sin filas vacías queda como antes.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con un curso sin datos el título de cuenta dice «con datos»
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1 con 80 % o más y un cuarto curso sin ninguna calificación
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el título de la pieza por curso dice «Los 3 cursos con datos llegaron a la meta»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G3, R26-041). Lo mismo vale cuando los cursos con datos empatan debajo de la
  # meta.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con un curso sin datos los cursos que empatan dicen «con datos»
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1 con 70,0 % cada uno y un cuarto curso sin ninguna calificación
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el título de la pieza por curso dice «Los 3 cursos con datos empatan»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K4, R26-039). Con un PI sin ninguna calificación, el título de la pieza
  # por indicador dice «con datos» después de «Todos los PI», porque la pieza dibuja más filas que las contadas.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con un PI sin datos el título de la pieza por indicador dice «con datos»
    Dado profesor.701@example.invalid con el PI 4.1 en 84,0 %, el PI 4.2 en 90,0 % y el PI 4.3 sin ninguna calificación
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «Todos los PI con datos llegaron a la meta y el más bajo es el PI 4.1»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K4 y R26-039). La forma con dos indicadores más bajos dice lo mismo
  # después de «con datos».
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con un PI sin datos el título de los dos PI más bajos dice «con datos»
    Dado profesor.701@example.invalid con los PI 4.1 y 4.2 en 84,0 %, el PI 4.3 en 96,0 % y el PI 4.4 sin ninguna calificación
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «Todos los PI con datos llegaron a la meta y los más bajos son los PI 4.1 y 4.2»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K4 y R26-039). El empate de los PI con datos lo dice igual.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con un PI sin datos el empate de los otros PI dice «con datos»
    Dado profesor.701@example.invalid con los PI 4.1, 4.2 y 4.3 en 84,0 % y el PI 4.4 sin ninguna calificación
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «Los 3 PI con datos empatan»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K4 y R26-039). La pieza de SO dice «con datos» igual que la de PI.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con un SO sin datos el título de la pieza de SO dice «con datos»
    Dado coordinacion.industrial@example.invalid con los SO 4 y 5 en 84,0 % y el SO 6 sin ninguna calificación
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el título de la pieza «SO y sus indicadores» dice «Los 2 SO con datos empatan»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K4, R26-040). Con una sección sin ninguna calificación, el título de la
  # pieza por sección dice «con datos» después del número.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con una sección sin datos el título de la pieza por sección dice «con datos»
    Dado profesor.701@example.invalid con tres secciones de 2026-1, dos con 80 % o más y una sin ninguna calificación
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por sección dice «Las 2 secciones con datos llegaron a la meta»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K4 y R26-040). Las secciones con datos que empatan debajo de la meta
  # también lo dicen.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con una sección sin datos las secciones que empatan dicen «con datos»
    Dado profesor.701@example.invalid con tres secciones de 2026-1, dos con 70,0 % y una sin ninguna calificación
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por sección dice «Las 2 secciones con datos empatan»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K4, R26-039 y R26-040). Sin filas vacías los títulos de PI y de secciones
  # quedan como antes, sin «con datos».
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Sin filas vacías los títulos de indicadores y de secciones no dicen «con datos»
    Dado profesor.701@example.invalid con tres secciones de 2026-1 y los PI 4.1 a 4.3, todos con 80 % o más y con datos
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el título de la pieza por indicador dice «Todos los PI llegaron a la meta y el más bajo es el PI 4.1»
    Y el título de la pieza por sección dice «Las 3 secciones llegaron a la meta»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F9, R26-041). El título de la pieza por profesor y sección decía «Los 2 profesores
  # están en la meta».
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando todos los profesores llegan el título lo dice con su número
    Dado coordinacion.quimica@example.invalid con 999101 de 2026-1, con dos profesores y todas sus secciones con 80 % o más
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces el título de la pieza «Por profesor y sección» dice «Los 2 profesores llegaron a la meta»

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Cuando ningún curso llega la pantalla lo dice
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1, todos bajo el 80 %, con porcentajes distintos
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta dice «Ninguno de los 3 cursos llegó a la meta.»
    Y el título de la pieza por curso nombra al curso más lejano de la meta

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con una sola fila el título dice si llegó o no a la meta
    Dado coordinacion.industrial@example.invalid con un solo curso con resultados en 2026-1, el 999103, con 74,0 %
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el título de la pieza por curso nombra al 999103 y termina en «está debajo de la meta»

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: El título cambia cuando cambia un filtro
    Dado profesor.701@example.invalid con el PI 4.1 en 72,0 % y el PI 4.2 en 76,0 % en 2026-1, y el PI 4.1 en 78,0 % y el PI 4.2 en 70,0 % en 2025-1
    Cuando profesor.701@example.invalid abre el resumen de 2026-1
    Entonces el título de la pieza por indicador dice «El PI 4.1 es el más bajo»
    Cuando elige 2025-1 en lugar de 2026-1
    Entonces el título de la pieza por indicador dice «El PI 4.2 es el más bajo»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M3, R26-011 y R26-010). La tarjeta de la carrera descarta una cuenta con el
  # mismo total y el mismo número que llega que otra anterior, y se queda la de cursos. Con una sección por curso, «2 de 3 cursos» y «2 de 3
  # secciones» dicen lo mismo, y antes la tarjeta escribía las dos.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con una sección por curso la tarjeta escribe solo la cuenta de cursos y no repite la de secciones
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1, de una sección cada uno, y solo dos con 80 % o más
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta escribe «2 de 3 cursos llegaron a la meta.»
    Y la tarjeta no escribe «2 de 3 secciones llegaron a la meta.»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M3 y R26-011). Las formas «Ninguno de los 3 cursos llegó a la meta.» y
  # «1 de 3 cursos llegó a la meta.» salen solas, sin la cuenta de secciones, cuando hay una sección por curso.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con una sección por curso y ninguno en la meta la tarjeta escribe solo la cuenta de cursos
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1, de una sección cada uno, y ninguno con 80 % o más
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta escribe «Ninguno de los 3 cursos llegó a la meta.»
    Y la tarjeta no escribe ninguna cuenta de secciones

  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con una sección por curso y uno solo en la meta la tarjeta escribe solo la cuenta de cursos
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1, de una sección cada uno, y solo uno con 80 % o más
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta escribe «1 de 3 cursos llegó a la meta.»
    Y la tarjeta no escribe ninguna cuenta de secciones

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M3 y R26-011). Con más secciones que cursos las dos cuentas tienen totales
  # distintos y la tarjeta las escribe.
  @spec026 @corte1 @US-357 @delegado_a_vitest
  Escenario: Con tres cursos y cinco secciones la tarjeta escribe las dos cuentas porque los totales son distintos
    Dado coordinacion.industrial@example.invalid con tres cursos de 2026-1 y cinco secciones, con dos cursos y cuatro secciones en la meta
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta escribe «2 de 3 cursos llegaron a la meta.»
    Y la tarjeta escribe «4 de 5 secciones llegaron a la meta.»
