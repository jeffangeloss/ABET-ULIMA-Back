# language: es
#
# Escenarios de aceptación de US-336 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. La ruta 22 deja una fila con la declaración vigente del
# análisis del curso, y la ruta 19 (.zip) no deja filas.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-302 y FR-303.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El registro de las descargas del R-18
  Como coordinación del curso, quiero que el sistema recuerde que descargué el R-18 vigente, para que mi llegada no me lo pida otra
  vez.

  @spec025 @corte2 @US-336
  Escenario: Una descarga entregada del R-18 deja una fila con la declaración vigente del análisis
    Dado el R-18 de 999001 del periodo 2026-2 declarado
    Cuando coordinacion.curso descarga el R-18 de 999001 con respuesta 200
    Entonces el registro de descargas suma una fila con su cuenta, el documento R18 y esa declaración

  # Cambio del 2026-12-19 (AD-483). La ruta 22 rechaza un R-18 sin declarar con 409 SIN_DECLARAR y sin la cabecera X-ABET-R18, que solo
  # pone la ruta 19 (app/rutas/resumen_curso.py:237 y :318-319). El título no cambia.
  @spec025 @corte2 @US-336
  Escenario: Un R-18 rechazado no deja fila
    Dado el R-18 de 999001 sin declarar
    Cuando coordinacion.curso pide el R-18 de 999001 y la respuesta es 409
    Entonces el registro de descargas no suma filas

  @spec025 @corte2 @US-336
  Escenario: El .zip de la ruta 19 no deja fila
    Dado el R-18 de 999001 del periodo 2026-2 declarado
    Cuando coordinacion.curso descarga el .zip del curso 999001 con respuesta 200
    Entonces el registro de descargas no suma filas
