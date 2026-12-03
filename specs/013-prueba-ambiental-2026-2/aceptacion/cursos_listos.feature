# language: es
#
# Escenarios de aceptación de US-117 de la spec 013-prueba-ambiental-2026-2 (épica EP-13, propuesta). La consulta
# (propuesta, db/plataforma/neon/cursos_listos_prueba.sql) dice curso por curso si está listo para la prueba.
#
# Este archivo usa solo datos inventados. En «Dado docente410@example.invalid inactivo» la cuenta viene del retiro.

Característica: Consulta de los cursos listos para la prueba
  Como Jefferson, quiero saber curso por curso si está listo para la prueba y qué le falta, para avisar a cada profesor
  solo cuando su curso puede recibir el export.

  Antecedentes:
    Dado una base desechable con la vigencia AMB-2026 en 2026-2

  @spec013 @US-117
  Escenario: Cada curso trae LISTO o su primer faltante
    Dado 450001 con sección, profesor con nombre y contraseña, y plan con descripción
    Y 450003 con sección y profesor con contraseña y sin plan
    Y 450004 con sección, plan y profesor sin contraseña
    Y 450046 sin sección en 2026-2
    Cuando corre la consulta con el periodo 2026-2 y esos cuatro cursos
    Entonces 450001 da LISTO
    Y 450003 da SIN_PLAN
    Y 450004 da SIN_CONTRASENA
    Y 450046 da SIN_SECCION

  @spec013 @US-117
  Escenario: La salida no trae datos de personas
    Dado los cursos del escenario anterior
    Cuando corre la consulta
    Entonces la salida no trae correos, nombres ni números de ocho cifras

  @spec013 @US-117
  Escenario: La consulta corre en solo lectura
    Cuando corre la consulta en una sesión con default_transaction_read_only
    Entonces termina sin error
