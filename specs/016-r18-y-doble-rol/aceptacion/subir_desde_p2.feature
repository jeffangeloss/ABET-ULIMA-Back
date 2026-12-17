# language: es
#
# Escenarios de aceptación de US-135 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta). La ruta 4 suma por cada
# sección el campo aditivo puede_subir, calculado con la misma regla de permisos.puede_subir(), y P2 pinta «Subir
# export» solo donde ese campo es verdadero.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - La base desechable de la suite tiene el periodo 2026-2 con 450002 secciones 410 y 411 y una sección 410 inventada de
#   450004, todas en el plan de estudios de AMB.
# - «direccion.amb@example.invalid» es una cuenta COORDINADOR activa con alcance de la carrera AMB y una fila de
#   acceso.docente_seccion en 450004 sección 410. Hace el papel del Director que dicta ese curso.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de la ruta 4, y los
#   demás pytest-bdd en el Back.
# - Que un PROFESOR conserva su P2 ya lo prueban las suites de P2 del Front y programacion_docente.feature de la spec 006.

Característica: Subir export desde P2 donde la cuenta puede subir
  Como Director de la carrera con una cuenta COORDINADOR, quiero ver en P2 el botón «Subir export» solo en las secciones
  que dicto, para subir sin buscar la sección entre todas las de la carrera.

  @spec016 @corte1 @US-135
  Escenario: La ruta 4 marca puede_subir en la sección que dicta la coordinación
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Cuando pide GET /api/secciones con periodo "2026-2"
    Entonces la sección 410 de 450004 trae puede_subir igual a true
    Y las secciones 410 y 411 de 450002 traen puede_subir igual a false

  @spec016 @corte1 @US-135
  Escenario: La ruta 4 marca puede_subir en las secciones del profesor
    Dado que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Cuando pide GET /api/secciones con periodo "2026-2"
    Entonces cada sección de la respuesta trae puede_subir igual a true
    # Cambio del 2026-12-17 (spec 025, BR-PERIODO-09).
    # Y ninguna sección trae una clave que no esté en la lista cerrada de la ruta 4 más puede_subir
    Y ninguna sección trae una clave que no esté en la lista cerrada de la ruta 4 más puede_subir, r17 y cambios_sin_declarar

  @spec016 @corte1 @US-135 @delegado_a_vitest
  Escenario: P2 pinta «Subir export» solo donde puede_subir es verdadero
    Dado que la ruta 4 simulada marca puede_subir en 450004 sección 410 y no en 450002 sección 410
    Cuando "direccion.amb@example.invalid" abre «Secciones de la carrera»
    Entonces ve «Subir export» en 450004 sección 410 y no en 450002 sección 410
    Y «Subir export» abre SubirExport de 450004 sección 410

  @spec016 @corte1 @US-135 @delegado_a_vitest
  Escenario: Un Back anterior sin el campo deja P2 como hoy
    Dado que la ruta 4 simulada no trae puede_subir
    Cuando una cuenta PROFESOR y una cuenta COORDINADOR abren P2
    Entonces la cuenta PROFESOR ve «Subir export» en sus secciones
    Y la cuenta COORDINADOR no lo ve en ninguna
