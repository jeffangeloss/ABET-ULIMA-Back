# language: es
#
# Escenarios de aceptación de US-334 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). P12 dice en qué paso del R-18 va el curso, con su Camino de 4
# pasos, y la marca «Ahora» solo para la coordinación del curso.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-295 a FR-297.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El R-18 paso a paso en P12
  Como coordinación del curso, quiero ver en P12 en qué paso del R-18 voy, para saber si me toca reunir, escribir, declarar o
  descargar.

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Escenario: Con un R-17 de otro profesor pendiente el paso 1 va sin «Ahora»
    Dado coordinacion.curso coordina 999001 con 2 de 3 secciones con R-17 listo
    Y la sección que falta es la 999001/901 de profesor.901
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces bajo el título se lee «R-18 del curso 999001 · Paso 1 de 4, reunir los R-17»
    Y P12 no trae la marca «Ahora»

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Escenario: Con su propia sección pendiente el paso 1 lleva «Ahora»
    Dado coordinacion.curso dicta la 999001/902 sin export y coordina 999001
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces el paso «Reunir los R-17» lleva la marca «Ahora»

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Escenario: Con todos los R-17 listos y el análisis vacío el paso es escribir
    Dado coordinacion.curso coordina 999001 con los tres R-17 listos y el análisis del curso vacío
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces bajo el título se lee «R-18 del curso 999001 · Paso 2 de 4, escribir el análisis del curso»

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Escenario: Un análisis desactualizado vuelve al paso 3 con su aviso de siempre
    Dado coordinacion.curso coordina 999001 con el R-18 declarado y desactualizada verdadera
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces bajo el título se lee «R-18 del curso 999001 · Paso 3 de 4, declarar el R-18»
    Y P12 trae el aviso de análisis desactualizado de la spec 022

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Escenario: Tras declarar el R-18 el aviso deja la descarga a la vista
    Dado coordinacion.curso coordina 999001 con el análisis completo sin declarar
    Cuando coordinacion.curso pulsa «Guardar declaración» en P12 con respuesta 201
    Entonces junto al botón se lee «Declaró el R-18 del curso 999001. Ya puede descargarlo.»
    Y al lado del aviso va la descarga del R-18

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Escenario: La coordinación de la carrera ve los pasos sin «Ahora» y sin campos
    Dado los tres R-17 de 999001 listos y el análisis vacío
    Cuando direccion.amb abre P12 del curso 999001
    Entonces P12 trae el Camino de 4 pasos del R-18
    Y P12 no trae la marca «Ahora», campos de texto ni «Guardar declaración»

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Esquema del escenario: Un curso con bloqueo queda en el paso 1 sin «Ahora»
    Dado coordinacion.curso coordina 999001 y la ruta 29 trae el bloqueo <bloqueo>
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces bajo el título se lee «R-18 del curso 999001 · Paso 1 de 4, reunir los R-17»
    Y P12 no trae la marca «Ahora»

    Ejemplos:
      | bloqueo |
      | REGLAS_DISTINTAS |
      | MAS_DE_44_SECCIONES |
      | CURSO_DE_VARIAS_CARRERAS |

  @spec025 @corte1 @US-334 @delegado_a_vitest
  Escenario: El sombrero no se repite en P12
    Dado coordinacion.curso coordina 999001 con los tres R-17 listos
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces P12 no trae el sombrero «Coordinación del curso»
