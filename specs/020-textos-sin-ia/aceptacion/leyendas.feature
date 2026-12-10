# language: es
#
# Escenarios de aceptación de US-222 de la spec 020-textos-sin-ia (épica EP-20, propuesta). La leyenda de la rejilla y
# la del semáforo dicen qué significa cada muestra y no cómo se dibuja (J-157).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de la ruta 13.
# - La rejilla dibuja primero a los alumnos que llegaron al nivel esperado, después a los que le faltaron a la sección
#   para llegar a la meta y al final a los demás, y la barra de la meta va en el cuadrito número alumnos_para_la_meta.

Característica: Las leyendas dicen qué significa cada muestra
  Como profesor que mira los cuadritos y los colores de P4, quiero que cada muestra de la leyenda diga qué significa,
  para leer la rejilla y el semáforo sin adivinar.

  @spec020 @corte1 @US-222 @delegado_a_vitest
  Escenario: La leyenda de los cuadritos dice qué significa cada muestra, en orden y como lista
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces una sola lista «Leyenda de los cuadritos», antes de las tarjetas, tiene cuatro elementos
    Y dicen, en este orden, «Alumno que llegó al nivel esperado», «Alumno que a la sección le faltó para llegar a la meta», «Otro alumno que no llegó al nivel esperado» y «Alumno con el que la sección llega a la meta»
    Y cada muestra se distingue por su borde o su relleno, sin depender del color, también con colores forzados

  @spec020 @corte1 @US-222 @delegado_a_vitest
  Escenario: Ningún rótulo de la leyenda describe cómo se dibuja la muestra
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la leyenda no dice «Lleno», «Vacío», «borde doble» ni «Borde grueso»

  @spec020 @corte1 @US-222 @delegado_a_vitest
  Esquema del escenario: La leyenda del semáforo dice qué significa cada color
    Dado una respuesta de la ruta 13 con meta_pct 80.0 y corte_rojo_pct <corte>
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces bajo la tabla de niveles la leyenda dice «<leyenda>»

    Ejemplos:
      | corte | leyenda                                                                                         |
      | null  | Verde: el logro llega a la meta de 80 %. Rojo: todavía no llega.                                |
      | 75.0  | Verde: desde la meta de 80 %. Ámbar: desde 75 % hasta debajo de la meta. Rojo: debajo de 75 %.  |
