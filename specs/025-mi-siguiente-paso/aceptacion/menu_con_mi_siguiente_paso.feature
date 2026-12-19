# language: es
#
# Escenarios de aceptación de US-327 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). El menú suma «Mi siguiente paso» primera para el profesor y la
# coordinación que dicta, y conserva las entradas y los rótulos de hoy (AD-420).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-288.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: «Mi siguiente paso» en el menú, sin quitar ninguna entrada
  Como profesor, quiero volver a «Mi siguiente paso» desde cualquier pantalla, para retomar donde dejé.

  @spec025 @corte1 @US-327 @delegado_a_vitest
  Escenario: El menú del profesor empieza con «Mi siguiente paso»
    Cuando profesor.901 ingresa
    Entonces el menú trae «Mi siguiente paso», «Mis secciones», «Cargas» y «Ver mis logros por SO», en ese orden

  @spec025 @corte1 @US-327 @delegado_a_vitest
  Esquema del escenario: Cada perfil conserva sus entradas de hoy en el mismo orden
    Dado la cuenta <perfil>
    Cuando la cuenta ingresa
    Entonces el menú trae, sin «Mi siguiente paso», las mismas entradas y rótulos que antes de esta spec, en el mismo orden

    Ejemplos:
      | perfil |
      | profesor.901 |
      | coordinacion.curso que dicta la 999001/902 |
      | coordinacion.curso sin secciones propias |
      | direccion.amb |
      | una cuenta COORDINADOR que dicta, coordina 999001 y tiene la carrera AMB |

  @spec025 @corte1 @US-327 @delegado_a_vitest
  Escenario: La entrada se marca como la página actual en P13
    Cuando profesor.901 ingresa
    Entonces «Mi siguiente paso» lleva aria-current con el valor «page»

  # Cambio del 2026-12-19 (J-201, entrega 2, y AD-491). El menú suma «Mi siguiente paso» para toda cuenta COORDINADOR. Título enmendado; el
  # anterior decía «La coordinación que no dicta no ve la entrada en la entrega 1».
  @spec025 @corte2 @US-327 @delegado_a_vitest
  Escenario: La coordinación que no dicta ve la entrada desde la entrega 2
    Cuando direccion.amb ingresa
    Entonces el menú trae «Mi siguiente paso» primera y la entrada del avance del registro de hoy
