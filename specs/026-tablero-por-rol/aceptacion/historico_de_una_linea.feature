# language: es
#
# Escenarios de aceptación de US-347 de la spec 026-tablero-por-rol (épica EP-26, propuesta). El histórico de una sola línea, en P9, para
# el profesor y para el curso con un solo profesor.
# Spec: specs/026-tablero-por-rol/spec.md, FR-314 y FR-319.
#
# Este archivo usa solo datos inventados, correos del dominio reservado example.invalid y periodos de 2024-1 a 2026-1. Los escenarios con
# @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El histórico de una sola línea
  Como profesor, o como coordinación de un curso con un solo profesor, quiero ver cómo cambió el resultado de un periodo a otro frente a
  la meta, para saber si mejora.

  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: El título dice cuánto cambió entre el primer y el último periodo
    Dado profesor.701@example.invalid con 76,3 % en 2024-1, 78,0 % en 2025-1 y 80,0 % en 2026-1
    Cuando profesor.701@example.invalid abre el histórico
    Entonces el título dice «Su resultado subió 3,7 puntos entre 2024-1 y 2026-1»
    Y la línea lleva la cifra en cada punto y la marca de la meta

  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Un resultado igual en el primer y el último periodo dice que se mantuvo
    Dado profesor.701@example.invalid con 78,0 % en 2024-1 y 78,0 % en 2026-1
    Cuando profesor.701@example.invalid abre el histórico
    Entonces el título dice «Su resultado se mantuvo entre 2024-1 y 2026-1»

  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Con un solo periodo una frase reemplaza al gráfico
    Dado profesor.701@example.invalid con resultados solo en 2026-1, con 78,0 %
    Cuando profesor.701@example.invalid abre el histórico
    Entonces el título dice «Su resultado llega a 78,0 % en 2026-1»
    Y ve «Hace falta más de un periodo para dibujar la evolución. Elija otro periodo o quite el filtro de año y ciclo.»
    Y la pantalla no dibuja ninguna línea

  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Un periodo sin resultados no aparece en el eje
    Dado profesor.701@example.invalid con resultados en 2024-1, 2025-1 y 2026-1 y ninguno en 2025-2
    Cuando profesor.701@example.invalid abre el histórico
    Entonces el eje trae 2024-1, 2025-1 y 2026-1
    Y el eje no trae 2025-2

  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: El curso con un solo profesor dice «El curso»
    Dado coordinacion.quimica@example.invalid con 999102 «Química Orgánica» dictada solo por «Profesor Inventado Uno», con 74,0 % en 2025-1 y 76,0 % en 2026-1
    Cuando coordinacion.quimica@example.invalid abre el histórico
    Entonces el título dice «El curso subió 2,0 puntos entre 2025-1 y 2026-1»
