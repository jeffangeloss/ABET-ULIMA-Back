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

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, R26-016). La frase decía «Hace falta más de un periodo para dibujar la evolución.
  # Elija otro periodo o quite el filtro de año y ciclo.» aunque no hubiera ningún filtro de año y ciclo que quitar. Ahora dice lo que hay
  # y lo que falta, y el consejo de quitar el filtro llega en el escenario siguiente.
  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Con un solo periodo una frase reemplaza al gráfico
    Dado profesor.701@example.invalid con resultados solo en 2026-1, con 78,0 %
    Cuando profesor.701@example.invalid abre el histórico
    Entonces el título dice «Su resultado llega a 78,0 % en 2026-1»
    Y ve «Solo hay resultados de un periodo. Hacen falta dos para ver la evolución.»
    Y la pantalla no dibuja ninguna línea

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, R26-016). El consejo de quitar el filtro de año y ciclo solo se escribe si el
  # filtro está activo y, sin él, con los demás filtros intactos, quedan más de un periodo.
  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Con un solo periodo por el filtro de año y ciclo la frase aconseja quitarlo
    Dado profesor.701@example.invalid con resultados en 2025-1 y 2026-1, con 78,0 % en 2026-1
    Cuando profesor.701@example.invalid elige 2026-1 en el filtro de año y ciclo y abre el histórico
    Entonces ve «Solo hay resultados de un periodo con el filtro de año y ciclo. Quítelo para ver la evolución.»
    Y la pantalla no dibuja ninguna línea

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, R26-016). Con el filtro activo pero sin otro periodo que mostrar al quitarlo,
  # el consejo no sería verdad y la frase sale sin él.
  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Con el filtro de año y ciclo activo y un solo periodo en total la frase no aconseja quitarlo
    Dado profesor.701@example.invalid con resultados solo en 2026-1, con 78,0 %
    Cuando profesor.701@example.invalid elige 2026-1 en el filtro de año y ciclo y abre el histórico
    Entonces ve «Solo hay resultados de un periodo. Hacen falta dos para ver la evolución.»
    Y la frase no trae «Quítelo»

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

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, K2, R26-044). El subtítulo de la línea dice «Alumnos» o «Calificaciones»
  # con la regla de la tarjeta, así que una sección vacía de otro curso no lo cambia. Antes contaba los cursos de todas las filas de la vista.
  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Un curso sin calificaciones no cambia el «Alumnos» del subtítulo de la línea
    Dado profesor.701@example.invalid con 70 de 100 alumnos en 2025-1 y 90 de 100 en 2026-1 en 999101, y una sección de 999102 sin ninguna calificación en 2026-1
    Cuando profesor.701@example.invalid abre el histórico
    Entonces el subtítulo dice «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente) por periodo, escala de 60 % a 100 %»

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M4, R26-016 y R26-029). Con un solo periodo, entre el subtítulo y la frase
  # va el estado del valor, con el punto de la leyenda de P9 y el texto «Debajo de la meta» o «En la meta», sin contorno ni ícono. Así la
  # leyenda de puntos se usa y el estado se ve. Antes la pantalla traía el título y la frase, sin estado.
  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Con un solo periodo debajo de la meta la frase marca el estado del valor con el punto de la leyenda
    Dado profesor.701@example.invalid con resultados solo en 2026-1, con 76,0 %
    Cuando profesor.701@example.invalid abre el histórico
    Entonces entre el subtítulo y la frase ve «Debajo de la meta» con el punto de la leyenda de P9
    Y el estado no lleva contorno ni ícono

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M4 y R26-029). Un valor de 80,0 % o más dice «En la meta».
  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Con un solo periodo en la meta la frase marca el estado del valor con el mismo punto
    Dado profesor.701@example.invalid con resultados solo en 2026-1, con 90,0 %
    Cuando profesor.701@example.invalid abre el histórico
    Entonces entre el subtítulo y la frase ve «En la meta» con el punto de la leyenda de P9

  # Cambio del 2026-12-18 (spec 026, segundo juez a ciegas, T821, M4 y R26-029). Con dos periodos, sin datos o sin meta común no hay estado
  # que escribir fuera de la línea.
  @spec026 @corte1 @US-347 @delegado_a_vitest
  Escenario: Con dos periodos la línea no repite el estado fuera de ella
    Dado profesor.701@example.invalid con 76,3 % en 2024-1 y 80,0 % en 2026-1
    Cuando profesor.701@example.invalid abre el histórico
    Entonces la pantalla no trae «En la meta» ni «Debajo de la meta» entre el subtítulo y la línea
