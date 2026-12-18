# language: es
#
# Escenarios de aceptación de US-360 de la spec 026-tablero-por-rol (épica EP-26, propuesta). La descripción oficial de SO y PI en
# pantalla, con un globo propio que aparece con el puntero y con el foco (AD-451).
# Spec: specs/026-tablero-por-rol/spec.md, FR-320.
#
# Este archivo usa solo datos inventados, con descripciones inventadas del PI 4.1 y del SO 4, correos del dominio reservado
# example.invalid y el periodo 2026-1. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La descripción oficial de SO y PI
  Como persona que lee el tablero, quiero ver qué mide cada SO y cada PI sin que su texto llene la pantalla, para entender las etiquetas
  cortas.

  Antecedentes:
    Dado coordinacion.industrial@example.invalid con Industrial de 2026-1
    Y «indicadores» con la descripción inventada «Descripción inventada del PI 4.1 para las pruebas» del PI 4.1 y «Descripción inventada del SO 4 para las pruebas» del SO 4

  @spec026 @corte1 @US-360 @delegado_a_vitest
  Escenario: El globo trae la descripción oficial con el puntero y con el foco
    Cuando coordinacion.industrial@example.invalid abre el resumen y pasa el puntero por la etiqueta «PI 4.1»
    Entonces el globo dice «Descripción inventada del PI 4.1 para las pruebas» sin cambios
    Cuando pone el foco del teclado en la etiqueta «PI 4.1»
    Entonces el globo dice lo mismo

  @spec026 @corte1 @US-360 @delegado_a_vitest
  Escenario: La tabla oculta trae la descripción en su columna
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces la tabla oculta de la pieza trae la columna «Descripción»
    Y la fila del PI 4.1 trae «Descripción inventada del PI 4.1 para las pruebas»

  @spec026 @corte1 @US-360 @delegado_a_vitest
  Escenario: Los mosaicos del PI llevan su descripción
    Cuando coordinacion.industrial@example.invalid abre el resumen
    Entonces el mosaico del PI 4.1 en el riel lleva «Descripción inventada del PI 4.1 para las pruebas» en su globo

  @spec026 @corte1 @US-360 @delegado_a_vitest
  Escenario: Una etiqueta sin descripción queda con su rótulo y sin globo vacío
    Dado el PI 4.2 sin descripción en «indicadores»
    Cuando coordinacion.industrial@example.invalid abre el resumen y pasa el puntero por la etiqueta «PI 4.2»
    Entonces la etiqueta dice «PI 4.2»
    Y no aparece ningún globo
