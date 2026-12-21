# language: es
#
# Escenarios de aceptación de US-366 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). La ruta 17 suma a cada
# sección el campo trabajos con su estado y sus cuentas, sin ningún código de alumno (AD-465 y BR-AVANCE-04).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-328.
#
# Este archivo usa solo datos inventados, con las secciones 410, 416, 417 y 418 de 450002 en 2026-2, correos del dominio reservado
# example.invalid y un clúster desechable. Lo prueba pytest-bdd con el cliente de prueba de FastAPI.

Característica: La ruta 17 dice el estado de los trabajos de cada sección
  Como coordinación, quiero que el avance traiga, por sección, cuántos evaluados tienen su trabajo y su estado, para pedir lo que
  falta sin ver códigos.

  Antecedentes:
    Dado la asignatura 450002 con las secciones 410, 416, 417 y 418 de 2026-2
    Y la 410 con carga PUBLICADA de 11 evaluados y una revisión de 11 de 11 sobre la plantilla general
    Y la 416 con carga PUBLICADA de 6 evaluados y ninguna revisión
    Y la 417 con su única carga EN_CURSO
    Y la 418 con una revisión de 6 de 6 sobre su primera carga y una segunda carga PUBLICADA que la reemplazó
    Y coordinacion.ambiental@example.invalid coordina 450002 en 2026-2

  @spec027 @corte1 @US-366
  Escenario: Una sección sin carga publicada lleva trabajos nulo
    Cuando coordinacion.ambiental@example.invalid pide GET /api/avance
    Entonces la respuesta es 200
    Y «trabajos» de la 417 va en null

  @spec027 @corte1 @US-366
  Escenario: Una sección publicada sin revisión dice SIN_REVISAR con sus evaluados
    Cuando coordinacion.ambiental@example.invalid pide GET /api/avance
    Entonces «trabajos» de la 416 es «estado» SIN_REVISAR, «evaluados» 6 y «ligados» null

  @spec027 @corte1 @US-366
  Escenario: La última revisión manda
    Dado que profesor.410@example.invalid guardó después otra revisión de 8 de 11 con la pieza «Trabajo» cubriendo a 8
    Cuando coordinacion.ambiental@example.invalid pide GET /api/avance
    Entonces «trabajos» de la 410 es «estado» INCOMPLETO, «evaluados» 11 y «ligados» 8

  @spec027 @corte1 @US-366
  Escenario: Un reemplazo de la carga deja REVISAR_DE_NUEVO
    Cuando coordinacion.ambiental@example.invalid pide GET /api/avance
    Entonces «trabajos» de la 418 es «estado» REVISAR_DE_NUEVO, «evaluados» 6 de la carga publicada y «ligados» null

  @spec027 @corte1 @US-366
  Escenario: Una plantilla nueva deja REVISAR_DE_NUEVO
    Dado una plantilla propia de 450002 en 2026-2, versión 1, creada después de la revisión de la 410
    Cuando coordinacion.ambiental@example.invalid pide GET /api/avance
    Entonces «trabajos» de la 410 es «estado» REVISAR_DE_NUEVO, «evaluados» 11 y «ligados» null

  @spec027 @corte1 @US-366
  Escenario: Las claves de cada sección son las de hoy más trabajos
    Cuando coordinacion.ambiental@example.invalid pide GET /api/avance
    Entonces cada sección trae solo «seccion_id», «asignatura», «numero», «etapa», «carga_id», «r17», «so» y «trabajos»
    Y «trabajos», cuando no es null, trae solo «estado», «evaluados» y «ligados»

  @spec027 @corte1 @US-366
  Escenario: La respuesta de la ruta 17 no trae códigos
    Cuando coordinacion.ambiental@example.invalid pide GET /api/avance
    Entonces el cuerpo serializado no contiene ningún código de 99000001 a 99000013
