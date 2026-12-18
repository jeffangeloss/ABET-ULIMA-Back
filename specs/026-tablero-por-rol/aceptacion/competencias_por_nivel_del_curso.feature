# language: es
#
# Escenarios de aceptación de US-354 de la spec 026-tablero-por-rol (épica EP-26, propuesta). «Competencias por nivel del curso en el
# plan», en P10, solo para la coordinación de la carrera (AD-452).
# Spec: specs/026-tablero-por-rol/spec.md, FR-313, FR-315 y FR-322.
#
# Este archivo usa solo datos inventados, con Ambiental de 2026-1 y la carrera IND-2026 sin competencias asociadas (D-60), correos del
# dominio reservado example.invalid. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Competencias por nivel del curso en el plan
  Como coordinación de la carrera, quiero ver cada competencia por el nivel del curso en el plan, con su cifra frente a la meta, para
  saber en qué nivel del plan falla.

  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: P10 trae una sola pieza de barras con cifra y marca y ninguna tabla visible
    Dado coordinacion.ambiental@example.invalid con resultados de Ambiental en 2026-1
    Cuando coordinacion.ambiental@example.invalid abre las competencias
    Entonces la pantalla trae una sola pieza de barras con la cifra y la marca de la meta en cada fila
    Y la pantalla no trae una tabla visible, un área, barras apiladas ni una barra al 100 %

  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: El subtítulo dice que el nivel es del curso y no del alumno
    Dado coordinacion.ambiental@example.invalid con resultados de Ambiental en 2026-1
    Cuando coordinacion.ambiental@example.invalid abre las competencias
    Entonces el subtítulo dice «Inicial, Refuerzo y Logrado son el nivel del curso en el plan de estudios, no el del alumno.»

  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: Una combinación de nivel y competencia sin datos sale como fila y no se omite
    Dado coordinacion.ambiental@example.invalid con Ambiental de 2026-1 sin cursos de Refuerzo que midan G3
    Cuando coordinacion.ambiental@example.invalid abre las competencias
    Entonces la fila de G3 en Refuerzo dice «Ningún curso de ese nivel midió esta competencia»
    Y esa fila no dibuja barra

  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: Una carrera sin competencias asociadas dice que todavía no las tiene
    Dado coordinacion.industrial@example.invalid con IND-2026, sin competencias asociadas a sus cursos
    Cuando coordinacion.industrial@example.invalid abre las competencias
    Entonces ve «Esta carrera todavía no tiene competencias asociadas a sus cursos.»
    Y la pantalla no dibuja ninguna pieza vacía

  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: La coordinación del curso no tiene la pantalla de competencias
    Dado coordinacion.quimica@example.invalid, que coordina 999101 en 2026-1
    Cuando coordinacion.quimica@example.invalid abre las competencias
    Entonces ve «Las competencias son de la coordinación de la carrera.»
    Y el menú no ofrece «Competencias por nivel del curso en el plan»
