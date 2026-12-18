# language: es
#
# Escenarios de aceptación de US-348 de la spec 026-tablero-por-rol (épica EP-26, propuesta). El resumen del curso con varios profesores,
# en P8: la pieza «Por profesor y sección» de más lejos a más cerca de la meta (AD-444 y J-210).
# Spec: specs/026-tablero-por-rol/spec.md, FR-315 y FR-318.
#
# Este archivo usa solo datos inventados, con 999101 «Química General» de 2026-1, correos del dominio reservado example.invalid y
# profesores «Profesor Inventado Uno» a «Profesor Inventado Cuatro». Los escenarios con @delegado_a_vitest los prueba Vitest en el
# Front con la API simulada.

Característica: El resumen del curso con varios profesores
  Como coordinación del curso, quiero ver qué indicador y qué profesor y sección están más lejos de la meta, para saber a quién
  acompañar.

  Antecedentes:
    Dado coordinacion.quimica@example.invalid, que coordina 999101 «Química General» en 2026-1, con estas secciones de 200 calificaciones
      | profesor                 | sección | logradas |
      | Profesor Inventado Uno    | 301     | 136      |
      | Profesor Inventado Uno    | 302     | 144      |
      | Profesor Inventado Dos    | 303     | 152      |
      | Profesor Inventado Tres   | 304     | 152      |
      | Profesor Inventado Cuatro | 305     | 168      |
      | Profesor Inventado Cuatro | 306     | 168      |
      | Profesor Inventado Cuatro | 307     | 160      |
      | Profesor Inventado Cuatro | 308     | 144      |

  @spec026 @corte1 @US-348 @delegado_a_vitest
  Escenario: La tarjeta cuenta las secciones que llegaron a la meta
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la tarjeta dice «3 de 8 secciones llegaron a la meta.»

  @spec026 @corte1 @US-348 @delegado_a_vitest
  Escenario: Los profesores van de más lejos a más cerca de la meta y el empate va por nombre
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces las barras de «Por profesor y sección» van en este orden: Profesor Inventado Uno, Profesor Inventado Dos, Profesor Inventado Tres, Profesor Inventado Cuatro
    Y Profesor Inventado Dos y Profesor Inventado Tres, con 76,0 % cada uno, van por nombre

  @spec026 @corte1 @US-348 @delegado_a_vitest
  Escenario: Quien dicta varias secciones las lleva debajo de su barra y quien dicta una la lleva en su fila
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces las secciones 301 y 302 van debajo de la barra de Profesor Inventado Uno, con sangría y barra fina
    Y la fila de Profesor Inventado Tres dice «Profesor Inventado Tres, sección 304»
    Y esa fila no trae secciones debajo

  @spec026 @corte1 @US-348 @delegado_a_vitest
  Escenario: Ninguna fila de profesor dice cuántos faltan
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces ninguna fila de «Por profesor y sección» dice «faltan»

  @spec026 @corte1 @US-348 @delegado_a_vitest
  Escenario: Una sección sin profesor sale bajo «Sin profesor asignado»
    Dado la sección 309 de 999101 con carga PUBLICADA y sin profesor
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la pieza trae una barra «Sin profesor asignado, sección 309»
    Y esa barra cuenta como un grupo más

  @spec026 @corte1 @US-348 @delegado_a_vitest
  Escenario: Una sección con dos profesores sale bajo los dos
    Dado la sección 310 de 999101, dictada por Profesor Inventado Uno y por Profesor Inventado Cuatro
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces la sección 310 sale debajo de la barra de Profesor Inventado Uno
    Y la sección 310 sale debajo de la barra de Profesor Inventado Cuatro

  @spec026 @corte1 @US-348 @delegado_a_vitest
  Escenario: Con metas distintas la tarjeta lo dice y no dibuja marca ni estado
    Dado coordinacion.quimica@example.invalid con 999101 de 2025-1 con una meta de 70 % y de 2026-1 con la de 80 %
    Cuando abre el resumen y elige los dos periodos
    Entonces la tarjeta dice «Los resultados elegidos tienen metas distintas. Elija un curso o un periodo.»
    Y la tarjeta no dibuja la marca de la meta ni el estado
