# language: es
#
# Escenarios de aceptación de US-365 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). La ruta 33 guarda una
# revisión de solo cuentas, atada a la carga y a la plantilla, y nunca recibe ni guarda un código de alumno (AD-459 y AD-460).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-327.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 11 evaluados, una plantilla de prueba de 450002, la 414 sin evaluados,
# correos del dominio reservado example.invalid y un clúster desechable. Lo prueba pytest-bdd con el cliente de prueba de FastAPI
# y mira abet.revision_trabajos y abet.revision_trabajos_pieza con la conexión del dueño.

Característica: La ruta 33 guarda el avance como cuentas
  Como profesor, quiero pulsar «Guardar el avance» para que la coordinación vea cuántos de mis evaluados tienen su trabajo, sin
  que el sistema guarde quiénes son.

  Antecedentes:
    Dado la asignatura 450002 con la sección 410 de 2026-2 y su carga PUBLICADA, con 13 filas en el export y 11 aceptadas
    Y las aceptadas son 99000001 a 99000011, cada una con nivel en los PI 5.1, 5.2 y 5.3, y 99000012 y 99000013 fueron rechazadas
    Y 99000001 tiene los niveles 4, 3 y 3 y 99000004 tiene los niveles 2, 3 y 4
    Y profesor.410@example.invalid dicta la 410
    Y una plantilla de prueba de 450002 en 2026-2, versión 1, con las piezas 1 «Trabajo» obligatoria y 2 «Bitácora» no obligatoria
    Y coordinacion.ambiental@example.invalid coordina 450002 en 2026-2 sin fila en la 410
    Y la 414 de 450002 en 2026-2 con carga PUBLICADA y 4 filas todas SIN_EVIDENCIA, dictada por profesor.414@example.invalid
    Y ninguna revisión guardada

  @spec027 @corte1 @US-365
  Escenario: Guardar 11 de 11 deja la revisión con su fecha, sus cuentas y su usuario
    Cuando profesor.410@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con los ligados en 11, los trabajos en 3 y las piezas (1, 11) y (2, 0)
    Entonces la respuesta es 201
    Y abet.revision_trabajos trae una fila nueva de la carga de la 410, con la fecha, el usuario de profesor.410@example.invalid, 11 ligados y 3 trabajos
    Y abet.revision_trabajos_pieza trae las cuentas 11 para la pieza 1 y 0 para la pieza 2

  @spec027 @corte1 @US-365
  Escenario: El servidor calcula los evaluados y si la revisión está completa
    Cuando profesor.410@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con los ligados en 11, los trabajos en 3 y las piezas (1, 11) y (2, 0)
    Entonces la respuesta trae «evaluados» 11 y «completa» verdadera
    Y el cuerpo enviado no incluía «evaluados» ni «completa»

  @spec027 @corte1 @US-365
  Escenario: Una pieza obligatoria sin cubrir a todos deja la revisión incompleta
    Cuando profesor.410@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con los ligados en 11, los trabajos en 2 y las piezas (1, 10) y (2, 0)
    Entonces la respuesta es 201 con «completa» falsa y «evaluados» 11
    Y la fila de abet.revision_trabajos queda con completa en falso

  @spec027 @corte1 @US-365
  Esquema del escenario: Un cuerpo fuera de la lista cerrada da 422 y no guarda nada
    Cuando profesor.410@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con <cambio>
    Entonces la respuesta es 422
    Y abet.revision_trabajos y abet.revision_trabajos_pieza no tienen ninguna fila nueva

    Ejemplos:
      | cambio                                                        |
      | una clave extra «codigos»                                      |
      | un «ligados» de 5001                                           |
      | un «ligados» de 99000001, un entero de ocho cifras             |
      | un «ligados» de 12 con 11 evaluados                            |
      | una cuenta de 8 en la pieza 1 con «ligados» de 5               |
      | una pieza con «orden» 9, que no es de la plantilla             |

  @spec027 @corte1 @US-365
  Escenario: Una carga que dejó de ser la publicada da 409 con reemplazada_por
    Dado una carga nueva PUBLICADA de la 410 que reemplaza a la del cuerpo
    Cuando profesor.410@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con el carga_id de la carga anterior, los ligados en 11, los trabajos en 3 y las piezas (1, 11) y (2, 0)
    Entonces la respuesta es 409 con el código CARGA_REEMPLAZADA y el texto «El export de la sección cambió. Vuelva a abrir la pantalla.»
    Y «reemplazada_por» es el carga_id de la carga nueva
    Y abet.revision_trabajos no tiene ninguna fila nueva

  @spec027 @corte1 @US-365
  Escenario: Una plantilla cambiada da 409
    Dado la versión 2 de la plantilla de prueba de 450002 en 2026-2, creada después de que el profesor abrió la pantalla
    Cuando profesor.410@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con el plantilla_id de la versión 1, los ligados en 11, los trabajos en 3 y las piezas (1, 11) y (2, 0)
    Entonces la respuesta es 409 con el código PLANTILLA_CAMBIADA y el texto «La plantilla del curso cambió. Vuelva a abrir la pantalla.»
    Y abet.revision_trabajos no tiene ninguna fila nueva

  @spec027 @corte1 @US-365
  Escenario: Una sección sin evaluados da 409
    Cuando profesor.414@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 414 con los ligados en 0, los trabajos en 0 y las piezas (1, 0) y (2, 0)
    Entonces la respuesta es 409 con el código SIN_EVALUADOS y el texto «La sección no tiene alumnos evaluados.»
    Y abet.revision_trabajos no tiene ninguna fila nueva

  @spec027 @corte1 @US-365
  Escenario: La coordinación sin fila en la sección recibe 403
    Cuando coordinacion.ambiental@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con un cuerpo válido
    Entonces la respuesta es 403 con el texto «La sección no está a su cargo.»
    Y abet.revision_trabajos no tiene ninguna fila nueva

  @spec027 @corte1 @US-365
  Escenario: La respuesta y el registro no traen ningún código
    Cuando profesor.410@example.invalid envía POST /api/secciones/{seccion_id}/trabajos/revision de la 410 con un cuerpo válido
    Entonces la respuesta 201 no contiene ningún código de 99000001 a 99000013
    Y el registro trae una línea con evento=revision_trabajos, usuario_id, seccion_id, carga_id y las cuentas
    Y ninguna línea del registro contiene un código de 99000001 a 99000013
