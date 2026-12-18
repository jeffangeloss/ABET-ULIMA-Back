# language: es
#
# Escenarios de aceptación de US-362 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). La ruta 32 entrega al
# profesor de la sección, o a la coordinación que la dicta, sus alumnos evaluados con el nivel de cada PI de su R-17 (AD-455,
# AD-456 y AD-459).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-325 y FR-326.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 2026-2, de 13 filas en el export y 11 aceptadas (99000001 a
# 99000011, con 99000012 y 99000013 rechazadas), los PI 5.1, 5.2 y 5.3, correos del dominio reservado example.invalid y un clúster
# desechable. Lo prueba pytest-bdd con el cliente de prueba de FastAPI y los Antecedentes se arman con tests/cargas_de_prueba.py.

Característica: La ruta 32 entrega al profesor sus evaluados con su nivel por PI
  Como profesor, quiero recibir la lista de alumnos evaluados de mi sección, con el mismo código y nivel por PI de mi R-17, para
  saber a quiénes tengo que cubrir con un trabajo.

  Antecedentes:
    Dado la asignatura 450002 con la sección 410 de 2026-2 y su carga PUBLICADA, con 13 filas en el export y 11 aceptadas
    Y las aceptadas son 99000001 a 99000011, cada una con nivel en los PI 5.1, 5.2 y 5.3, y 99000012 y 99000013 fueron rechazadas
    Y 99000001 tiene los niveles 4, 3 y 3 y 99000004 tiene los niveles 2, 3 y 4
    Y profesor.410@example.invalid dicta la 410
    Y profesor.411@example.invalid dicta la 411 de 450002 en 2026-2
    Y coordinacion.dicta@example.invalid, COORDINADOR, dicta también la 410
    Y coordinacion.ambiental@example.invalid coordina 450002 en 2026-2 sin fila en la 410
    Y la 413 de 450002 en 2026-2 sin ninguna carga publicada, dictada por profesor.413@example.invalid

  @spec027 @corte1 @US-362
  Escenario: El profesor recibe sus 11 evaluados en el orden del R-17 y sin los 2 rechazados
    Cuando profesor.410@example.invalid pide la ruta 32 de la 410
    Entonces la respuesta es 200
    Y «evaluados» trae 11 elementos con los códigos 99000001 a 99000011 en el orden de filas del R-17
    Y no trae 99000012 ni 99000013

  @spec027 @corte1 @US-362
  Escenario: El nivel de cada evaluado es el de su R-17
    Cuando profesor.410@example.invalid pide la ruta 32 de la 410
    Entonces «pi» trae 5.1, 5.2 y 5.3 en el orden del R-17
    Y los «niveles» de 99000001 son 4, 3 y 3 y los de 99000004 son 2, 3 y 4
    Y el nivel de cada uno de los 11 evaluados es igual a su celda del R-17 de la misma carga

  @spec027 @corte1 @US-362
  Escenario: La coordinación que dicta la sección recibe la lista
    Cuando coordinacion.dicta@example.invalid pide la ruta 32 de la 410
    Entonces la respuesta es 200
    Y «evaluados» trae los mismos 11 códigos que recibe profesor.410@example.invalid

  @spec027 @corte1 @US-362
  Esquema del escenario: Sin la sección a su cargo la ruta 32 responde 403
    Cuando <correo> pide la ruta 32 de la 410
    Entonces la respuesta es 403 con el texto «La sección no está a su cargo.»
    Y el cuerpo no trae ningún código de alumno

    Ejemplos:
      | correo                                 |
      | coordinacion.ambiental@example.invalid |
      | profesor.411@example.invalid           |

  @spec027 @corte1 @US-362
  Escenario: La sección sin carga publicada responde 409
    Cuando profesor.413@example.invalid pide la ruta 32 de la 413
    Entonces la respuesta es 409 con el código SIN_CARGA_PUBLICADA
    Y el texto es «La sección todavía no tiene un export publicado.»

  @spec027 @corte1 @US-362
  Escenario: La respuesta trae solo las claves de su lista cerrada y la plantilla vigente
    Cuando profesor.410@example.invalid pide la ruta 32 de la 410
    Entonces la respuesta trae solo las claves «seccion_id», «periodo», «asignatura», «numero», «carga_id», «pi», «evaluados», «plantilla» y «revision»
    Y «asignatura» trae solo «codigo» y «nombre» y cada evaluado trae solo «codigo» y «niveles»
    Y cada elemento de «pi» trae solo «so», «pi», «descripcion», «instrumento», «descripcion_instrumento», «estadio» y «descriptores», y cada descriptor trae solo «nivel» y «descriptor»
    Y «plantilla» trae «plantilla_id», «version» y «piezas», y cada pieza trae «orden», «pieza», «rotulo», «tipos», «obligatoria», «modo» y «tope_bytes»
    Y «revision» va en null porque la 410 no tiene revisión

  @spec027 @corte1 @US-362
  Escenario: El registro anota la lectura sin ningún código
    Cuando profesor.410@example.invalid pide la ruta 32 de la 410
    Entonces el registro trae una línea con evento=lectura_evaluados, usuario_id, seccion_id, carga_id y la cuenta de 11 evaluados
    Y ninguna línea del registro contiene un código de 99000001 a 99000013

  @spec027 @corte1 @US-362
  Escenario: Cada PI trae su descripción, su instrumento y sus descriptores de la rúbrica general
    Dado la rúbrica general con descriptores en los niveles 1 a 4 del PI 5.1 de Ambiental y ninguno en los PI 5.2 y 5.3 de Ambiental
    Y descriptores inventados en el PI 5.2 de Industrial, que tiene el mismo código
    Y el plan de 450002 en 2026-2 sin descripción del instrumento en el PI 5.3
    Cuando profesor.410@example.invalid pide la ruta 32 de la 410
    Entonces la descripción, el instrumento y la descripción del instrumento de cada PI son los del R-17 de la misma carga
    Y el PI 5.1 trae 4 descriptores en el orden de los niveles 1, 2, 3 y 4
    Y los PI 5.2 y 5.3 traen «descriptores» vacío
    Y el PI 5.3 trae «descripcion_instrumento» en null
    Y cada PI trae «estadio» REFUERZO, el de 450002 con el SO 5 en la malla de Ambiental

  @spec027 @corte1 @US-362
  Escenario: Un PI sin estadío en la malla trae estadio null
    Dado una sección inventada de Industrial con su carga publicada, cuya carrera no tiene estadíos en la malla
    Cuando su profesor pide la ruta 32 de esa sección
    Entonces la respuesta es 200 y cada PI trae «estadio» en null
