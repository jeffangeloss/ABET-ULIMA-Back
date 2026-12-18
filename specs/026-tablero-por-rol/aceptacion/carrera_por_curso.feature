# language: es
#
# Escenarios de aceptación de US-351 de la spec 026-tablero-por-rol (épica EP-26, propuesta). El resumen de la carrera por curso, en P8,
# sin curso elegido.
# Spec: specs/026-tablero-por-rol/spec.md, FR-315 y FR-316.
#
# Este archivo usa solo datos inventados, con la carrera Industrial de 2026-1, los cursos 999103 «Física I», 999104 y 999105, correos
# del dominio reservado example.invalid. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El resumen de la carrera por curso
  Como coordinación de la carrera, quiero ver qué cursos quedan bajo la meta, del más lejano al más cercano, para decidir dónde actuar.

  Antecedentes:
    Dado coordinacion.industrial@example.invalid, que coordina la carrera Industrial, con resultados de 2026-1 en los cursos 999103 «Física I» (82,0 %), 999104 (74,0 %) y 999105 (70,0 %)

  @spec026 @corte1 @US-351 @delegado_a_vitest
  Escenario: Los cursos van de más lejos a más cerca de la meta
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces las barras por curso van en este orden: 999105, 999104, 999103
    Y la primera barra es la del curso con el porcentaje más bajo

  @spec026 @corte1 @US-351 @delegado_a_vitest
  Escenario: La tarjeta cuenta cursos y secciones que llegaron a la meta
    Dado que los tres cursos suman 15 secciones y 7 de ellas llegaron a la meta
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta dice «1 de 3 cursos llegó a la meta.»
    Y la tarjeta dice «7 de 15 secciones llegaron a la meta.»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F8, R26-022). La línea decía «Cubre los 3 cursos con resultados en este periodo»
  # junto a «todos los periodos» o a un periodo ya nombrado al comienzo de la misma línea. Ahora no repite «en este periodo».
  @spec026 @corte1 @US-351 @delegado_a_vitest
  Escenario: La línea de contexto dice el alcance de la carrera
    Dado que los tres cursos suman 15 secciones y 11 profesores
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la línea de contexto dice «Cubre los 3 cursos con resultados, con 15 secciones y 11 profesores.»
    Y la línea de contexto no dice «en este periodo»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F8, R26-022). Antes terminaba en «Cubre el único curso con resultados en este
  # periodo».
  @spec026 @corte1 @US-351 @delegado_a_vitest
  Escenario: Con un solo curso la carrera habla en singular
    Dado que solo 999103 tiene resultados en 2026-1
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la línea de contexto dice «Cubre el único curso con resultados»
    Y la tarjeta no escribe cuántos cursos llegaron a la meta

  @spec026 @corte1 @US-351 @delegado_a_vitest
  Escenario: Sin curso elegido el riel no trae mosaicos de profesor ni de sección
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el riel ofrece el mosaico de curso
    Y el riel no ofrece los de profesor ni de sección

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M1, R26-022). La línea cuenta solo los cursos, las secciones y los
  # profesores de filas con calificados mayor que 0, o todas si ninguna tiene datos, como la tarjeta y las piezas. Antes contaba los de todas
  # las filas de la vista y un curso sin un solo calificado entraba en «Cubre los 3 cursos con resultados».
  @spec026 @corte1 @US-351 @delegado_a_vitest
  Escenario: La línea de contexto no cuenta un curso sin calificados
    Dado que 999103 trae dos secciones, 999104 trae una y 999105 trae una sección sin ninguna calificación en 2026-1, con un profesor distinto en cada sección
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la línea de contexto dice «Cubre los 2 cursos con resultados, con 3 secciones y 3 profesores.»
    Y la línea de contexto no dice «3 cursos», «4 secciones» ni «4 profesores»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M1, R26-022). Con un solo curso con calificados, la línea habla en singular
  # aunque otro curso de la carrera tenga su sección sin calificaciones.
  @spec026 @corte1 @US-351 @delegado_a_vitest
  Escenario: Un solo curso con calificados habla en singular aunque otro curso esté vacío
    Dado que 999103 trae una sección con calificaciones y 999104 trae una sección sin ninguna calificación en 2026-1
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la línea de contexto dice «Cubre el único curso con resultados, con 1 sección y 1 profesor.»
