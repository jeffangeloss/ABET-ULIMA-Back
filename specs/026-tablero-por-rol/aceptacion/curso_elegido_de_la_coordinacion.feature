# language: es
#
# Escenarios de aceptación de US-399 de la spec 026-tablero-por-rol (enmienda del 2026-12-24, ABET-15). La coordinación con más de un curso en
# la respuesta de la ruta 28 elige el curso en P8 y en P9, como la coordinación de la carrera.
# Spec: specs/026-tablero-por-rol/spec.md, FR-388 a FR-390 y AD-510 a AD-512.
#
# Este archivo usa solo datos inventados, con la carrera Industrial de 2026-1, los cursos 999201 «Física I» (secciones 301 y 302, las dos de
# «Profesor Inventado Uno», con 18 de 25 calificados en el nivel esperado en el PI 4.1) y 999202 «Química General» (secciones 401 de
# «Profesor Inventado Dos» y 402 de «Profesor Inventado Tres», con 35 de 45 en el PI 4.1), y correos del dominio reservado example.invalid.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada. Los 19 tienen su prueba, con el título
# del escenario, en `tests/tablero/curso_elegido_de_la_coordinacion.test.tsx` del Front (T998 a T1000, PR 205 en 416e8dd, y el escenario 19, PR 206 en 345a318).
#
# Lo que el Back ya prueba y esta enmienda no cambia. La ruta 28 entrega a una cuenta con alcance de curso las secciones y las filas de todos
# sus cursos y periodos, con el código y el nombre de cada curso en `secciones[]` (`test_indicadores_de_la_ruta_28_feature.py`), y la
# autorización del R-18 es de cada curso y de cada periodo (`cursos_que_coordina()` y `puede_analizar_curso()`, en
# `tests/test_api_sesion.py`).

Característica: La coordinación con más de un curso elige el curso
  Como coordinación de más de un curso, quiero elegir uno en «Resumen del curso» y en «Histórico por profesor», para ver solo sus cifras,
  sus profesores y sus secciones y abrir su R-18, sin que los cursos se mezclen.

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: La coordinación con dos cursos en la respuesta ve el filtro de curso primero en el riel
    Dado coordinacion.dos.cursos@example.invalid, que coordina 999201 «Física I» y 999202 «Química General» en 2026-1, y la respuesta de la ruta 28 trae los dos
    Cuando abre «Resumen del curso»
    Entonces el riel ofrece los mosaicos en este orden: CURSO, AÑO, CICLO, PI, PROFESOR y SECCIÓN
    Y el mosaico CURSO ofrece «Física I» y «Química General» y ninguno está elegido

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Sin curso elegido la coordinación ve sus cursos juntos y sin el botón del R-18
    Dado coordinacion.dos.cursos@example.invalid con el periodo 2026-1 en la cabecera y ningún curso elegido
    Cuando abre «Resumen del curso»
    Entonces el título dice «Resumen del curso»
    Y la línea de contexto dice «Física I y Química General, periodo 2026-1, con 4 secciones y 3 profesores.»
    Y las cifras de la pantalla suman los dos cursos
    Y la pantalla no trae el botón «Ver el R-18 del curso»

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Elegir un curso deja el título, el contexto, las cifras, los profesores y las secciones solo de ese curso
    Dado coordinacion.dos.cursos@example.invalid con «Resumen del curso» abierto en 2026-1
    Cuando elige el curso 999202 en el mosaico CURSO
    Entonces el título dice «Resumen del curso»
    Y la línea de contexto dice «Química General, periodo 2026-1, con 2 secciones y 2 profesores.»
    Y las cifras de la tarjeta y de «Por profesor y sección» son solo las de la 999202
    Y los mosaicos PROFESOR y SECCIÓN ofrecen solo a «Profesor Inventado Dos» y «Profesor Inventado Tres», y las secciones 401 y 402

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Con un curso elegido aparece «Ver el R-18 del curso» para ese curso y el periodo a la vista
    Dado coordinacion.dos.cursos@example.invalid con el periodo 2026-1 en la cabecera
    Cuando elige el curso 999202 en el mosaico CURSO
    Entonces la pantalla trae un solo botón «Ver el R-18 del curso»
    Y al pulsarlo se abre P12 de la 999202 con el periodo 2026-1

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Quitar el curso elegido vuelve a ver los cursos juntos y limpia los filtros de profesor y de sección
    Dado coordinacion.dos.cursos@example.invalid con la 999202 elegida, el profesor «Profesor Inventado Tres» y la sección 402
    Cuando quita el curso 999202 con otro clic en el mosaico CURSO
    Entonces la pantalla vuelve a decir «Física I y Química General, periodo 2026-1, con 4 secciones y 3 profesores.»
    Y no queda elegido ningún profesor ni sección
    Y la pantalla no trae el botón «Ver el R-18 del curso»

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: El histórico por profesor ofrece el mismo filtro de curso y lo aplica a sus gráficos
    Dado coordinacion.dos.cursos@example.invalid con los dos cursos en dos periodos, 2025-2 y 2026-1
    Cuando abre «Histórico por profesor»
    Entonces el riel ofrece los mosaicos en este orden: CURSO, AÑO, CICLO, PI y PROFESOR
    Y al elegir la 999202, el título sigue diciendo «Histórico por profesor» y los gráficos pequeños son los de «Profesor Inventado Dos» y «Profesor Inventado Tres»
    Y la pantalla no trae el botón «Ver el R-18 del curso»

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Con un solo curso en la respuesta las pantallas quedan idénticas a hoy
    Dado coordinacion.un.curso@example.invalid, que coordina solo 999202 «Química General» en 2026-1
    Cuando abre «Resumen del curso» y «Histórico por profesor»
    Entonces el riel no ofrece el mosaico CURSO en ninguna de las dos
    Y «Resumen del curso» trae el botón «Ver el R-18 del curso» con el periodo 2026-1 en la cabecera, como hoy

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: El filtro ofrece solo los cursos de la respuesta y no pide otra ruta
    Dado coordinacion.dos.cursos@example.invalid, cuya respuesta de la ruta 28 trae 999201 y 999202
    Cuando abre «Resumen del curso» y elige un curso
    Entonces el mosaico CURSO ofrece solo la 999201 y la 999202
    Y la pantalla pide la ruta 28 una sola vez y no pide ninguna otra ruta ni un campo nuevo

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Un curso ajeno escrito en la dirección no revela nada y deja el texto de hoy
    Dado coordinacion.dos.cursos@example.invalid, que no coordina 999299
    Cuando abre la dirección de «Resumen del curso» y la de «Histórico por profesor» con el curso 999299
    Entonces cada pantalla dice «El curso 999299 no tiene cargas publicadas en las carreras a su cargo.»
    Y no dibuja el riel, ni el mosaico CURSO, ni el nombre ni la cifra de ningún curso

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Los cursos coordinados en periodos distintos ofrecen el filtro según el periodo a la vista
    Dado coordinacion.dos.periodos@example.invalid, que coordina 999201 en 2026-1 y 999202 en 2026-2, y la respuesta trae los dos
    Cuando abre «Resumen del curso» con el periodo 2026-2 en la cabecera
    Entonces el riel trae el mosaico CURSO, porque la respuesta trae dos cursos
    Y el mosaico CURSO ofrece solo «Química General»
    Y al marcar también 2026-1 en AÑO, CICLO, el mosaico ofrece «Física I» y «Química General»

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Un curso elegido que no existe en el periodo que se elige después sigue elegido y la pantalla lo dice
    Dado coordinacion.dos.periodos@example.invalid con «Resumen del curso» abierto en 2026-1 y la 999201 elegida
    Cuando cambia el periodo de la cabecera a 2026-2
    Entonces el mosaico CURSO conserva «Física I» elegido
    Y el lienzo dice «No hay datos para lo elegido.» una sola vez
    Y la pantalla no trae el botón «Ver el R-18 del curso»
    Y quitar el curso elegido muestra «Química General» de 2026-2

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Con dos periodos a la vista el botón del R-18 no aparece aunque haya un curso elegido
    Dado coordinacion.dos.cursos@example.invalid con la 999202 elegida en 2025-2 y 2026-1
    Cuando abre «Resumen del curso» con el periodo 2026-1 en la cabecera
    Entonces la pantalla no trae el botón «Ver el R-18 del curso»
    Y al dejar solo 2026-1 en AÑO, CICLO la pantalla trae un solo botón «Ver el R-18 del curso» de la 999202

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Un curso con un solo profesor se ve como curso al elegirlo
    Dado coordinacion.dos.cursos@example.invalid con «Resumen del curso» abierto en 2026-1, donde «Profesor Inventado Uno» dicta las dos secciones de la 999201
    Cuando elige el curso 999201 en el mosaico CURSO
    Entonces la línea de contexto dice «Física I, periodo 2026-1, 2 secciones, las dos de Profesor Inventado Uno.»
    Y la pantalla trae una barra por sección y no trae «Por profesor y sección»
    Y el riel no ofrece el mosaico PROFESOR
    Y «Histórico por profesor» se titula «Histórico del curso» con la 999201 elegida

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Sin curso elegido las cifras de dos cursos dicen calificaciones
    Dado coordinacion.dos.cursos@example.invalid con el PI 4.1 en la 999201 y en la 999202, y ningún curso elegido
    Cuando abre «Resumen del curso»
    Entonces la tarjeta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y su denominador dice «53 de 70 calificaciones, cada alumno cuenta una vez por curso»
    Y la distancia dice «Faltan 4,3 puntos para la meta.» sin la cola de alumnos
    Y con el PI 4.2 también en los dos cursos, el denominador dice «cada alumno cuenta una vez por curso e indicador»

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Con un curso elegido y un solo PI las cifras vuelven a decir alumnos
    Dado coordinacion.dos.cursos@example.invalid con el PI 4.1 en la 999201 y en la 999202
    Cuando elige el curso 999202 en el mosaico CURSO
    Entonces la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y su denominador dice «35 de 45 alumnos»
    Y la distancia dice «Faltan 2,2 puntos para la meta, 1 alumno más con nivel 3 o 4.»

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Con un curso elegido y varios PI las cifras dicen calificaciones por indicador
    Dado coordinacion.dos.cursos@example.invalid con los PI 4.1 y 4.2 en la 999201 y en la 999202
    Cuando elige el curso 999202 en el mosaico CURSO
    Entonces la tarjeta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)»
    Y su denominador dice que cada alumno cuenta una vez por indicador y no dice que cuenta una vez por curso
    Y la distancia no trae la cola de alumnos

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Un curso sin calificaciones no cambia la unidad de las cifras de la coordinación
    Dado coordinacion.dos.cursos@example.invalid con el PI 4.1 y calificados solo en la 999201, mientras la 999202 trae sus filas sin calificados
    Cuando abre «Resumen del curso» sin curso elegido
    Entonces el mosaico CURSO ofrece los dos cursos
    Y la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)» y su denominador dice «18 de 25 alumnos»

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Con cursos de dos carreras el filtro depende de la respuesta de la carrera elegida
    Dado coordinacion.dos.carreras@example.invalid, que coordina 999201 de Industrial y 999202 de Ambiental, con el selector «Carrera» en «Todas»
    Cuando abre «Resumen del curso»
    Entonces el riel trae el mosaico CURSO con los dos cursos
    Y al elegir la carrera Industrial, cuya respuesta trae solo la 999201, el riel no trae el mosaico CURSO

  @spec026 @corte1 @US-399 @delegado_a_vitest
  Escenario: Un curso de la dirección que la carrera elegida no trae abre sin curso elegido y con los datos de esa carrera
    Dado coordinacion.dos.carreras@example.invalid, que coordina 999201 de Industrial y 999202 de Ambiental, con la carrera Industrial elegida y la dirección con el curso 999202
    Cuando abre «Resumen del curso»
    Entonces la pantalla abre sin curso elegido y con los datos de la carrera Industrial
    Y no dice «El curso 999202 no tiene cargas publicadas en las carreras a su cargo.» ni muestra el código ni dato alguno del curso 999202
