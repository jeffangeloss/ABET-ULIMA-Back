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
    Y el subtítulo empieza con «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente).», porque la vista junta varios PI

  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: Una combinación de nivel y competencia sin datos sale como fila y no se omite
    Dado coordinacion.ambiental@example.invalid con Ambiental de 2026-1 sin cursos de Refuerzo que midan G3
    Cuando coordinacion.ambiental@example.invalid abre las competencias
    Entonces la fila de G3 en Refuerzo dice «Ningún curso de ese nivel midió esta competencia»
    Y esa fila no dibuja barra

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F12, R26-042). El título de la combinación más lejana decía «Inicial, G3
  # Comunicación efectiva es la combinación de nivel del curso en el plan y competencia más lejana de la meta», con el nombre largo que el
  # subtítulo y el riel ya explican. Ahora dice «Inicial, G3 Comunicación efectiva es la más lejana de la meta».
  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G3, R26-042). Ahora conserva el sustantivo corto y dice «Inicial, G3
  # Comunicación efectiva es la combinación más lejana de la meta». El nombre largo sigue fuera, y la forma plural dice «son las
  # combinaciones más lejanas de la meta».
  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: El título nombra la combinación más lejana sin repetir qué es una combinación
    Dado coordinacion.ambiental@example.invalid con Ambiental de 2026-1, donde «Inicial, G3 Comunicación efectiva» es la fila con el porcentaje más bajo
    Cuando coordinacion.ambiental@example.invalid abre las competencias
    Entonces el título dice «Inicial, G3 Comunicación efectiva es la combinación más lejana de la meta»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F12 y F3, R26-041). Los títulos de cuenta decían «Las 4 combinaciones de nivel del
  # curso en el plan y competencia están en la meta» y «Ningún combinación de nivel del curso en el plan y competencia tiene datos con
  # estos filtros». Ahora dicen «Las 4 combinaciones llegaron a la meta» y «Ninguna combinación…», y la forma larga queda solo en el segundo.
  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: Los títulos de cuenta de las competencias usan el sustantivo corto y concuerdan en femenino
    Dado coordinacion.ambiental@example.invalid con Ambiental de 2026-1 y cuatro combinaciones, todas con 80 % o más
    Cuando coordinacion.ambiental@example.invalid abre las competencias
    Entonces el título dice «Las 4 combinaciones llegaron a la meta»
    Cuando elige un nivel y una competencia sin ningún dato
    Entonces el título dice «Ninguna combinación de nivel del curso en el plan y competencia tiene datos con estos filtros»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G3, R26-041). Si alguna combinación no tiene datos, los títulos de cuenta dicen
  # que la cuenta es de las que tienen datos, porque la pieza dibuja más filas que las contadas. Sin filas vacías quedan como antes.
  @spec026 @corte1 @US-354 @delegado_a_vitest
  Escenario: Con una combinación sin datos los títulos de cuenta dicen «con datos»
    Dado coordinacion.ambiental@example.invalid con Ambiental de 2026-1, con cuatro combinaciones con datos, todas con 80 % o más, y una sin datos
    Cuando coordinacion.ambiental@example.invalid abre las competencias
    Entonces el título dice «Las 4 combinaciones con datos llegaron a la meta»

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
