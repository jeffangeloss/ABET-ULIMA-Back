# language: es
#
# Escenarios de aceptación de US-358 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Calificaciones, alumnos y puntos: cada cifra
# dice qué cuenta (AD-442).
# Spec: specs/026-tablero-por-rol/spec.md, FR-316 y FR-317.
#
# Este archivo usa solo datos inventados, con 261 de 306 calificaciones de 999101 «Química General» en 2026-1, correos del dominio
# reservado example.invalid. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Calificaciones, alumnos y puntos
  Como persona que lee el tablero, quiero que cada cifra diga qué cuenta, para no confundir calificaciones con alumnos.

  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: La tarjeta nombra la medida y los niveles una sola vez
    Dado coordinacion.quimica@example.invalid con 261 de 306 calificaciones con nivel 3 o 4 en 999101, 2026-1
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la tarjeta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y ninguna otra pieza repite esa frase

  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Un conteo que suma varios indicadores dice calificaciones
    Dado coordinacion.quimica@example.invalid con 261 de 306 calificaciones de varios PI
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces el denominador dice «261 de 306 calificaciones, cada alumno cuenta una vez por indicador»
    Y ninguna cifra que suma varios PI dice «alumnos»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, F11, R26-013). El subtítulo decía «De más lejos a más cerca de la meta. Donde no
  # llega…», y las barras suben por porcentaje. Ahora dice «De menor a mayor porcentaje. Donde no llega…».
  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G2, R26-013 y R26-033). El escenario se llamaba “«faltan N alumnos» va
  # solo en filas de un indicador y su subtítulo lo define”. Ahora cada fila dice su nivel, «faltan 2 alumnos con nivel 3 o 4», y el
  # subtítulo queda en «De menor a mayor porcentaje», sin explicar qué cuenta «faltan».
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: «faltan N alumnos con nivel 3 o 4» va solo en filas de un indicador y el subtítulo no lo explica
    Dado coordinacion.quimica@example.invalid con el PI 4.1 bajo la meta con 18 de 25 alumnos
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «faltan 2 alumnos con nivel 3 o 4»
    Y el subtítulo de la pieza dice «De menor a mayor porcentaje»
    Y el subtítulo de la pieza no explica qué cuenta «faltan»
    Y ninguna fila de curso, de profesor, de sección ni de SO dice «faltan»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G2 y R26-033). Con un solo alumno que falta, la fila escribe el
  # singular con su nivel.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Un solo alumno que falta se escribe con su nivel
    Dado coordinacion.quimica@example.invalid con el PI 4.1 bajo la meta con 15 de 20 alumnos
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «falta 1 alumno con nivel 3 o 4»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G1, R26-005, R26-006, R26-037 y R26-062). Con un solo PI y un solo
  # curso, cada alumno cuenta una vez y la cifra es de alumnos. Con varios cursos, un mismo alumno cuenta una vez por curso, y la cifra es de
  # calificaciones aunque el PI sea uno solo. Antes bastaba un solo PI para decir «alumnos».
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Un solo PI y un solo curso dicen alumnos
    Dado coordinacion.industrial@example.invalid con el PI 4.1 en el curso 999103, con 150 de 200 alumnos
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y el denominador dice «150 de 200 alumnos»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G1, R26-005, R26-006, R26-007 y R26-062). Con un solo PI y varios
  # cursos, la tarjeta dice calificaciones y que cada alumno cuenta una vez por curso, y no escribe cuántos alumnos más faltan.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Un solo PI en varios cursos dice calificaciones y que cada alumno cuenta una vez por curso
    Dado coordinacion.industrial@example.invalid con el PI 4.1 en los cursos 999103 y 999104, con 150 de 200 calificaciones
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y el denominador dice «150 de 200 calificaciones, cada alumno cuenta una vez por curso»
    Y la línea de la tarjeta dice «Faltan 5,0 puntos para la meta.»
    Y la tarjeta no dice «alumnos más»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G1, R26-006 y R26-062). Con varios PI y varios cursos, el denominador
  # dice las dos repeticiones.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Varios PI en varios cursos dicen que cada alumno cuenta una vez por curso e indicador
    Dado coordinacion.industrial@example.invalid con los PI 4.1 y 4.2 en los cursos 999103 y 999104, con 300 de 400 calificaciones
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el denominador dice «300 de 400 calificaciones, cada alumno cuenta una vez por curso e indicador»
    Y ninguna cifra de la pantalla dice «alumnos» como unidad de esas calificaciones

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K1, R26-033 y R26-062). Con las filas de varios cursos, la fila de un PI
  # bajo la meta cuenta calificaciones, porque un mismo alumno cuenta una vez por curso. Antes decía «faltan 20 alumnos con nivel 3 o 4».
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Con secciones de dos cursos la fila de un PI dice calificaciones y no alumnos
    Dado profesor.701@example.invalid con el PI 4.1 bajo la meta en secciones de 999101 y 999102, con 140 de 200 calificaciones
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «faltan 20 calificaciones con nivel 3 o 4»
    Y la fila del PI 4.1 no dice «alumnos»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K1 y R26-033). Con una sola calificación que falta, la fila escribe el
  # singular de calificación.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Con secciones de dos cursos una sola calificación que falta se escribe en singular
    Dado profesor.701@example.invalid con el PI 4.1 bajo la meta en secciones de 999101 y 999102, con 15 de 20 calificaciones
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «falta 1 calificación con nivel 3 o 4»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K1 y R26-033). Dos secciones de un mismo curso no repiten al alumno, así
  # que la fila sigue diciendo alumnos.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Con dos secciones de un mismo curso la fila de un PI sigue diciendo alumnos
    Dado profesor.701@example.invalid con el PI 4.1 bajo la meta en dos secciones de 999101, con 140 de 200 alumnos
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «faltan 20 alumnos con nivel 3 o 4»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K2, R26-005 y R26-037). Un curso sin ninguna calificación no cuenta
  # como otro curso, así que la tarjeta sigue diciendo alumnos. Antes la regla contaba los cursos de todas las filas de la vista.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Un curso sin calificaciones no cambia alumnos por calificaciones
    Dado coordinacion.industrial@example.invalid con el PI 4.1 en el curso 999103, con 85 de 100 alumnos, y el curso 999104 sin ninguna calificación
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y el denominador dice «85 de 100 alumnos»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K2, R26-005 y R26-037). Un PI sin ninguna calificación tampoco cuenta
  # como otro PI.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Un PI sin calificaciones no cambia alumnos por calificaciones
    Dado profesor.701@example.invalid con el PI 4.1 en 999101, con 85 de 100 alumnos, y el PI 4.2 sin ninguna calificación
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y el denominador dice «85 de 100 alumnos»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K2 y R26-005). Si ninguna fila tiene calificaciones, la regla mira todas
  # las filas, así que dos cursos sin calificaciones dicen calificaciones.
  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: Sin ninguna fila con calificaciones la unidad sale de todas las filas
    Dado coordinacion.industrial@example.invalid con los cursos 999103 y 999104 sin ninguna calificación
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tarjeta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»

  @spec026 @corte1 @US-358 @delegado_a_vitest
  Escenario: La tarjeta da la distancia en puntos y no un conteo de alumnos
    Dado coordinacion.quimica@example.invalid con 261 de 306 calificaciones, o sea 85,3 %
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la tarjeta dice «Supera la meta por 5,3 puntos.»
    Y la tarjeta no dice cuántas calificaciones o alumnos faltan
