# language: es
#
# Escenarios de aceptación de US-346 de la spec 026-tablero-por-rol (épica EP-26, propuesta). El resumen del profesor, en P8: la tarjeta
# de la meta, las secciones y los indicadores con los alumnos que faltaron (AD-442).
# Spec: specs/026-tablero-por-rol/spec.md, FR-316 y FR-317.
#
# Este archivo usa solo datos inventados, con la sección 999101/701 de 25 alumnos y 8 PI (200 calificaciones), correos del dominio
# reservado example.invalid y el periodo 2026-1. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El resumen del profesor
  Como profesor, quiero ver si mis secciones llegaron a la meta y, en cada indicador, cuántos alumnos me faltaron, para saber dónde
  reforzar.

  @spec026 @corte1 @US-346 @delegado_a_vitest
  Esquema del escenario: La tarjeta dice la distancia a la meta en puntos
    Dado profesor.701@example.invalid con la 999101/701 de 2026-1 con <logradas> de 200 calificaciones con nivel 3 o 4
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la tarjeta dice «<linea>»
    Y la tarjeta no escribe un conteo de alumnos

    Ejemplos:
      | logradas | linea                          |
      | 149      | Faltan 5,5 puntos para la meta. |
      | 168      | Supera la meta por 4,0 puntos. |
      | 160      | Llega justo a la meta.         |

  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: El denominador dice calificaciones cuando la cifra suma varios indicadores
    Dado profesor.701@example.invalid con la 999101/701 con 8 PI, con 149 de 200 calificaciones con nivel 3 o 4
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el denominador de la tarjeta dice «149 de 200 calificaciones, cada alumno cuenta una vez por indicador»
    Cuando elige el PI 4.1, con 18 de 25
    Entonces el denominador dice «18 de 25 alumnos», porque la vista tiene un solo PI y un solo curso

  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: Con una sola sección no hay pieza por sección y con dos hay una barra por sección
    Dado profesor.701@example.invalid con la 999101/701 de 2026-1 y la 999101/702 de 2025-1
    Cuando profesor.701@example.invalid abre el resumen de 2026-1
    Entonces la pantalla no trae la pieza por sección
    Cuando elige también 2025-1
    Entonces la pantalla trae una pieza con una barra por la sección 701 y otra por la 702

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G2, R26-033). La fila decía «faltan 2 alumnos», y ahora dice su nivel.
  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: Cada indicador bajo la meta dice cuántos alumnos faltaron con la regla del R-17
    Dado profesor.701@example.invalid con el PI 4.1 con 18 de 25 alumnos con nivel 3 o 4 y el PI 4.3 con 24 de 25
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «faltan 2 alumnos con nivel 3 o 4»
    Y la fila del PI 4.3 no dice cuántos faltan

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, G2, R26-033). La fila decía «falta 1 alumno», y ahora dice su nivel.
  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: Los faltantes de un PI salen de sus calificaciones sumadas y no de sumar los de cada sección
    Dado profesor.701@example.invalid con el PI 4.1 con 6 de 10 alumnos con nivel 3 o 4 en la 701 y 9 de 10 en la 702, las dos de 2026-1
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la fila del PI 4.1 dice «75,0 %» y «falta 1 alumno con nivel 3 o 4»
    Y no dice «faltan 2 alumnos con nivel 3 o 4», que sería la suma de los faltantes de cada sección

  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: Un 79,95 % se escribe 80,0 % y llega a la meta
    Dado profesor.701@example.invalid con un solo PI, el 4.1, con 1599 de 2000 alumnos con nivel 3 o 4
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la tarjeta escribe «80,0 %»
    Y la tarjeta dice «Llega justo a la meta.»
    Y la fila del PI 4.1 no dice cuántos faltan

  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: Un indicador sin calificaciones no dibuja barra ni faltantes
    Dado profesor.701@example.invalid con el PI 4.5 sin ninguna calificación en 2026-1
    Cuando profesor.701@example.invalid abre el resumen
    Entonces la fila del PI 4.5 dice «Sin datos»
    Y la fila del PI 4.5 no dibuja barra ni dice «faltan»

  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: El riel del profesor ofrece solo periodo e indicador
    Dado profesor.701@example.invalid con la 999101/701 publicada
    Cuando profesor.701@example.invalid abre el resumen
    Entonces el riel ofrece los mosaicos de «AÑO, CICLO» y de «PI»
    Y el riel no ofrece los de curso, profesor, sección, nivel ni competencia

  @spec026 @corte1 @US-346 @delegado_a_vitest
  Escenario: La línea de contexto dice el curso, el periodo y las secciones sin el nombre del profesor
    Dado profesor.701@example.invalid con la 701 y la 702 de 999101 «Química General» en 2026-1
    Cuando profesor.701@example.invalid abre el resumen de 2026-1
    Entonces la línea de contexto dice «Química General, periodo 2026-1, secciones 701 y 702.»
    Y la pantalla no escribe el nombre de ningún profesor
