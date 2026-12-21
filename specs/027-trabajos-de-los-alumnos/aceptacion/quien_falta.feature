# language: es
#
# Escenarios de aceptación de US-373 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). La cuenta, el aviso de quién
# falta y el estado de P14 salen del módulo puro de cuentas, con la misma regla que el servidor (AD-459).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-334.
#
# Este archivo usa solo datos inventados, con los 11 evaluados de la sección 450002/410 de 2026-2, la plantilla general con
# «Trabajo» obligatoria, una plantilla de prueba de 450002 con «Trabajo» obligatoria y «Bitácora» no obligatoria, y archivos
# armados en memoria.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La pantalla cuenta y avisa a quién le falta su trabajo
  Como profesor, quiero leer cuántos evaluados tienen su trabajo y quién falta, para completar antes de descargar.

  @spec027 @corte1 @US-373 @delegado_a_vitest
  Escenario: La cuenta dice cuántos evaluados tienen su trabajo
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y 10 de los 11 evaluados ligados a un archivo
    Cuando el profesor mira la cuenta
    Entonces dice «10 de 11 evaluados con su trabajo» con role="status"

  @spec027 @corte1 @US-373 @delegado_a_vitest
  Esquema del escenario: El aviso nombra a quien falta
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y <faltan> evaluados sin archivo
    Cuando el profesor mira el aviso
    Entonces dice «<aviso>»

    Ejemplos:
      | faltan | aviso                                                          |
      | 1      | Falta el trabajo de 1 evaluado, 99000011.                      |
      | 3      | Falta el trabajo de 3 evaluados, 99000009, 99000010, 99000011. |

  @spec027 @corte1 @US-373 @delegado_a_vitest
  Escenario: Con todos y las piezas obligatorias el estado es Completo
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y los 11 evaluados ligados a archivos de la pieza «Trabajo»
    Cuando el profesor mira el estado
    Entonces dice «Completo» y «Están todas las piezas obligatorias de todos los evaluados.»

  @spec027 @corte1 @US-373 @delegado_a_vitest
  Escenario: Una pieza obligatoria sin cubrir deja Incompleto aunque todos estén ligados
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla de prueba de 450002, con 9 evaluados en la pieza «Trabajo» y los 11 en la pieza «Bitácora»
    Cuando el profesor mira la cuenta y el estado
    Entonces la cuenta dice «11 de 11 evaluados con su trabajo»
    Y el estado dice «Incompleto» y «Falta la pieza Trabajo de 2 evaluados.»

  @spec027 @corte1 @US-373 @delegado_a_vitest
  Escenario: La pieza no obligatoria no cambia el estado
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla de prueba de 450002 y los 11 evaluados en la pieza «Trabajo» y ninguno en la pieza «Bitácora»
    Cuando el profesor mira el estado
    Entonces dice «Completo»
    Y no dice nada de la pieza «Bitácora»

  @spec027 @corte1 @US-373 @delegado_a_vitest
  Escenario: La pantalla nunca dice revisado
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y los 11 evaluados en la pieza «Trabajo»
    Cuando el profesor lee la cuenta, el estado y los avisos
    Entonces ningún texto contiene «revisado» ni «revisada»

  @spec027 @corte1 @US-373 @delegado_a_vitest
  Escenario: Una sección sin evaluados no ofrece descargar ni guardar
    Dado la sección 450002/414 de 2026-2 con la ruta 32 en 200 y «evaluados» vacía
    Cuando el profesor abre P14
    Entonces P14 escribe «La sección no tiene alumnos evaluados, así que no hay trabajos que juntar.»
    Y no ofrece «Guardar el avance» ni «Descargar los trabajos ordenados»
