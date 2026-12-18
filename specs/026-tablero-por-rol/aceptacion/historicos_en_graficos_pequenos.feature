# language: es
#
# Escenarios de aceptación de US-350 de la spec 026-tablero-por-rol (épica EP-26, propuesta). Los históricos en gráficos pequeños, en P9,
# para la coordinación del curso (uno por profesor) y la de la carrera (uno por curso).
# Spec: specs/026-tablero-por-rol/spec.md, FR-315 y FR-322.
#
# Este archivo usa solo datos inventados, con 999101 «Química General» en 2024-1, 2025-1 y 2026-1, correos del dominio reservado
# example.invalid y «Profesor Inventado Uno» a «Profesor Inventado Tres». Los escenarios con @delegado_a_vitest los prueba Vitest en
# el Front con la API simulada.

Característica: Los históricos en gráficos pequeños
  Como coordinación del curso o de la carrera, quiero ver la evolución de cada profesor o de cada curso en gráficos pequeños con la misma
  escala, para comparar sin mezclar líneas.

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Un gráfico pequeño por profesor con la misma escala y la meta
    Dado coordinacion.quimica@example.invalid con 999101 en 2024-1, 2025-1 y 2026-1 y con tres profesores, cuyo valor más bajo es 68,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces la pantalla trae tres gráficos pequeños con el nombre de cada profesor como título
    Y el subtítulo dice «todos con la misma escala de 50 % a 100 %»
    Y cada gráfico lleva la marca de la meta

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: El último gráfico ocupa todo el ancho si son impares
    Dado coordinacion.quimica@example.invalid con 999101 en tres periodos y con tres profesores
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces los gráficos de Profesor Inventado Uno y Profesor Inventado Dos van en dos columnas
    Y el de Profesor Inventado Tres ocupa todo el ancho

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: El título cuenta cuántos profesores subieron entre su primer y su último periodo
    Dado Profesor Inventado Uno y Profesor Inventado Dos con 70,0 % en 2024-1 y 76,0 % en 2026-1, y Profesor Inventado Tres con 82,0 % y 80,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el título dice «2 de 3 profesores con más de un periodo subieron entre su primer y su último periodo»

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: Un profesor con un solo periodo trae una frase en lugar del gráfico
    Dado Profesor Inventado Tres con resultados solo en 2026-1, con 78,0 %
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces la tarjeta de Profesor Inventado Tres dice «Solo tiene datos en 2026-1, con 78,0 %. Hace falta más de un periodo para ver su evolución.»
    Y esa tarjeta no dibuja ninguna línea

  @spec026 @corte1 @US-350 @delegado_a_vitest
  Escenario: La carrera trae un gráfico pequeño por curso
    Dado coordinacion.industrial@example.invalid con Industrial en 2024-1, 2025-1 y 2026-1 y los cursos 999103 y 999104
    Cuando coordinacion.industrial@example.invalid abre el histórico
    Entonces la pantalla trae un gráfico pequeño por el curso 999103 y otro por el 999104
    Y ninguna tarjeta lleva el nombre de un profesor
