# language: es
#
# Escenarios de aceptación de US-349 de la spec 026-tablero-por-rol (épica EP-26, propuesta). El curso con un solo profesor se ve como
# curso, en P8 y P9, con la regla de AD-441 (un solo nombre, y «Sin profesor asignado» cuenta como uno más).
# Spec: specs/026-tablero-por-rol/spec.md, FR-318.
#
# Este archivo usa solo datos inventados, con 999101 «Química General» y 999102 «Química Orgánica», correos del dominio reservado
# example.invalid y periodos de 2025-1 a 2026-1. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El curso con un solo profesor
  Como coordinación del curso, quiero que un curso dictado por un solo profesor no se presente como una comparación entre profesores,
  para no leer una comparación que no existe.

  @spec026 @corte1 @US-349 @delegado_a_vitest
  Escenario: Dos secciones del mismo profesor se ven como curso
    Dado coordinacion.quimica@example.invalid con 999102 «Química Orgánica» de 2026-1, con las secciones 801 y 802 de «Profesor Inventado Uno»
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la pantalla no trae «Por profesor y sección»
    Y la pantalla trae una barra por la sección 801 y otra por la 802
    Y la línea de contexto dice «Química Orgánica, periodo 2026-1, 2 secciones, las dos de Profesor Inventado Uno»

  @spec026 @corte1 @US-349 @delegado_a_vitest
  Escenario: Elegir un profesor en el riel cambia la vista a la del curso
    Dado coordinacion.quimica@example.invalid con 999101 de 2026-1 dictada por cuatro profesores
    Cuando elige el mosaico de «Profesor Inventado Cuatro»
    Entonces la pantalla no trae «Por profesor y sección»
    Y la pantalla trae una barra por cada sección de Profesor Inventado Cuatro

  @spec026 @corte1 @US-349 @delegado_a_vitest
  Escenario: Un periodo con un profesor y otro con tres cambian de vista al elegirlos
    Dado coordinacion.quimica@example.invalid con 999101 dictada solo por Profesor Inventado Uno en 2025-1 y por tres profesores en 2026-1
    Cuando elige el periodo 2025-1
    Entonces la pantalla no trae «Por profesor y sección»
    Cuando elige el periodo 2026-1 y quita 2025-1
    Entonces la pantalla trae «Por profesor y sección»

  @spec026 @corte1 @US-349 @delegado_a_vitest
  Escenario: Una sección sin profesor junto a la de un profesor da dos grupos
    Dado coordinacion.quimica@example.invalid con 999101 de 2026-1, con la 301 de Profesor Inventado Uno y la 302 sin profesor
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la pantalla trae «Por profesor y sección» con dos barras
    Y una de las barras es «Sin profesor asignado, sección 302»

  @spec026 @corte1 @US-349 @delegado_a_vitest
  Escenario: El histórico del curso con un solo profesor se titula «Histórico del curso»
    Dado coordinacion.quimica@example.invalid con 999102 «Química Orgánica», cuyas secciones 801 y 802 dicta «Profesor Inventado Uno» en 2025-1 y 2026-1
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el título de la pantalla dice «Histórico del curso»
    Y el menú sigue diciendo «Histórico por profesor»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M1, R26-021, y revisión de la ronda 7). La línea de contexto del curso
  # cuenta todas las secciones de la vista, también la que no tiene calificados, como la pieza por sección, que la muestra con «Sin datos».
  # Solo la línea de la carrera sin curso elegido, que dice «con resultados», deja fuera las filas sin calificados.
  @spec026 @corte1 @US-349 @delegado_a_vitest
  Escenario: La línea de contexto del curso cuenta también la sección sin calificados y a su profesor
    Dado coordinacion.quimica@example.invalid con 999101 de 2026-1, con las secciones 701 de Profesor Inventado Uno, 702 de Profesor Inventado Dos y 703 de Profesor Inventado Tres sin ninguna calificación
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la línea de contexto dice «Química General, periodo 2026-1, con 3 secciones y 3 profesores.»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M1, R26-021, y revisión de la ronda 7). Con dos secciones de un solo
  # profesor y una sin calificados, la línea cuenta las dos y nombra a su profesor.
  @spec026 @corte1 @US-349 @delegado_a_vitest
  Escenario: La línea de contexto del curso con un solo profesor cuenta también su sección sin calificados
    Dado coordinacion.quimica@example.invalid con 999101 de 2026-1, con las secciones 701 y 702 de Profesor Inventado Uno y la 702 sin ninguna calificación
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la línea de contexto dice «Química General, periodo 2026-1, 2 secciones, las dos de Profesor Inventado Uno.»
