# language: es
#
# Escenarios de aceptación de US-321 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). POST y GET /api/sesion y POST /api/activacion suman coordina_en_periodo_vigente,
# los cursos cuyo R-18 escribe la cuenta en el periodo vigente (AD-417).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-276.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La ruta 2 dice los cursos que la cuenta coordina en el periodo vigente
  Como profesor que coordina su curso, quiero que el sistema sepa qué R-18 escribo en el ciclo en curso, para que mi llegada no
  me muestre cursos de otros ciclos ni de otras personas.

  @spec025 @corte1 @US-321
  Escenario: La coordinación del curso trae su curso del periodo vigente al ingresar y al pedir la sesión
    Dado coordinacion.curso con la fila de asignatura 999001 en el periodo 2026-2
    Cuando coordinacion.curso ingresa con POST /api/sesion
    Entonces la respuesta trae coordina_en_periodo_vigente con «999001»
    Y GET /api/sesion trae coordina_en_periodo_vigente con «999001»

  @spec025 @corte1 @US-321
  Escenario: Una fila de asignatura de otro periodo no cuenta como curso que coordina
    Dado coordinacion.curso con la fila de asignatura 999001 en el periodo 2026-2
    Y coordinacion.curso con la fila de asignatura 999002 en el periodo 2026-1
    Cuando coordinacion.curso pide GET /api/sesion
    Entonces coordina_en_periodo_vigente trae solo «999001»

  @spec025 @corte1 @US-321
  Escenario: Una fila de carrera no cuenta como curso que coordina
    Dado direccion.amb con la fila de carrera AMB
    Cuando direccion.amb pide GET /api/sesion
    Entonces coordina_en_periodo_vigente es una lista vacía
    Y alcance.carreras trae «AMB» como hoy

  @spec025 @corte1 @US-321
  Escenario: El profesor trae una lista vacía de cursos que coordina
    Cuando profesor.901 ingresa con POST /api/sesion
    Entonces la respuesta trae coordina_en_periodo_vigente como una lista vacía

  @spec025 @corte1 @US-321
  Escenario: Los cursos que coordina salen ordenados y sin repetidos
    Dado coordinacion.curso con las filas de asignatura 999002 y 999001 en el periodo 2026-2
    Cuando coordinacion.curso pide GET /api/sesion
    Entonces coordina_en_periodo_vigente trae «999001» y «999002», en ese orden

  @spec025 @corte1 @US-321
  Escenario: La activación de la cuenta trae los cursos que coordina
    Dado coordinacion.curso con la fila de asignatura 999001 en el periodo 2026-2 y un enlace de activación vigente
    Cuando coordinacion.curso activa su cuenta con POST /api/activacion
    Entonces la respuesta trae coordina_en_periodo_vigente con «999001»
