# language: es
#
# Escenarios de aceptación de US-133, US-134 y US-136 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta). Una
# cuenta COORDINADOR sube el export y declara el análisis en la sección donde tiene fila en acceso.docente_seccion,
# siempre que esa sección esté también en su alcance de coordinación (J-51 ligera, AD-171), sin un segundo rol por
# correo. Su R-17 lleva su nombre en D10, y Q20 y el informe de la programación aceptan ese caso.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base desechable de la suite tiene el periodo 2026-2 con 450002 secciones 410 y 411 y una sección 410 inventada de
#   450004, todas en el plan de estudios de AMB, y un plan inventado de 450004 con el PI 6.2 (D-66).
# - «direccion.amb@example.invalid» es una cuenta COORDINADOR activa con alcance de la carrera AMB y una fila de
#   acceso.docente_seccion en 450004 sección 410. «coord.450010@example.invalid» es una cuenta COORDINADOR activa con
#   alcance solo de 450010 en 2026-2.
# - «gc_SINTETICO_20262_450004_410_fullgc_2026-12-07-10-15-00_es.csv» es un export inventado de tests/datos_inventados/
#   con la forma que baja Blackboard Ultra cuando el idioma del usuario es español (cambio del 2026-12-07).
# - «sintetico_20262_450004_410.xlsx» es un export inventado nuevo de tests/datos_inventados/, con el curso de
#   Blackboard de 450004 sección 410 y la columna del PI 6.2, que arma T020.
# - Las rutas son la 5 (POST /api/secciones/{seccion_id}/cargas), la 7 (GET /api/cargas/{carga_id}/r17.xlsx), la 14
#   (GET /api/cargas/{carga_id}/mejora), la 15 (PUT …/mejora/borrador) y la 16 (POST …/mejora/declaracion).
# - El nombre de la cuenta COORDINADOR en D10 es inventado y empieza por «Profesor Inventado», como pide BR-ACCESO-15.

Característica: Una cuenta COORDINADOR que también dicta
  Como Director de la carrera con una sola cuenta COORDINADOR, quiero subir el export y declarar el análisis de la sección
  que dicto, para obtener su R-17 sin una segunda cuenta de profesor.

  @spec016 @corte1 @US-133
  Escenario: Sube en la sección que dicta y su rol sigue siendo COORDINADOR
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Cuando sube "sintetico_20262_450004_410.xlsx" a 450004 sección 410 por la ruta 5
    Entonces la respuesta es 201 con la constancia de la carga
    Y su rol sigue siendo COORDINADOR en acceso.usuario_autorizado

  @spec016 @corte1 @US-133
  Escenario: El export de Blackboard Ultra con el idioma en español se carga igual que el de inglés
    # Cambio del 2026-12-07 (BR-CARGA-07, BR-CARGA-14 y BR-CARGA-15). Un usuario de Blackboard con el idioma en español
    # baja un export con «Nombre de usuario», «ID de estudiante» y «[Puntos totales: 4 Puntuación]», que el lector
    # rechazaba entero con COLUMNA_CODIGO_AUSENTE. El .csv inventado es UTF-8 con BOM, con todo entre comillas y las
    # notas con coma decimal («3,00»), y trae los PI 6.2 y 6.1 en ese orden. Su plan es el de D-66 resuelta el 2026-12-07.
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Y que el plan de 450004 en 2026-2 trae los PI 6.1 y 6.2
    Cuando sube "gc_SINTETICO_20262_450004_410_fullgc_2026-12-07-10-15-00_es.csv" a 450004 sección 410 por la ruta 5
    Entonces la respuesta es 201 con la constancia de la carga
    Y la constancia dice 4 filas leídas y aceptadas, ningún rechazo ni aviso, y los PI 6.1 y 6.2 con puntaje 4

  @spec016 @corte1 @US-133
  Escenario: Sin fila en docente_seccion no sube aunque la sección esté en su alcance
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Cuando sube "sintetico_20262_450002_410.xlsx" a 450002 sección 410 por la ruta 5, sin el parámetro reemplaza
    Entonces la respuesta es 403 con el código SIN_ALCANCE y el detail «La sección no está a su cargo.»
    Y no nace ninguna fila en abet.carga

  @spec016 @corte1 @US-133
  Escenario: Una fila en docente_seccion fuera de su alcance de coordinación no da escritura
    Dado que "coord.450010@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y una fila de acceso.docente_seccion en 450004 sección 410
    Cuando sube "sintetico_20262_450004_410.xlsx" a 450004 sección 410 por la ruta 5
    Entonces la respuesta es 403 con el código SIN_ALCANCE
    Y GET /api/secciones con periodo "2026-2" no trae la sección 410 de 450004

  @spec016 @corte1 @US-133
  Escenario: Edita el análisis en la sección que dicta
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada y 450004 sección 410 tiene su carga PUBLICADA
    Cuando pide GET /api/cargas/{carga_id}/mejora de esa carga
    Entonces la respuesta es 200 con puede_editar igual a true y su borrador

  @spec016 @corte1 @US-133
  Escenario: Declara y obtiene el R-17 de su sección
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada y guarda un borrador completo de 450004 sección 410 por la ruta 15
    Cuando declara por la ruta 16
    Entonces la respuesta es 201 con la declaración vigente
    Y la ruta 7 de esa carga responde 200 con el R-17

  @spec016 @corte1 @US-133
  Escenario: Lee sin editar el análisis de la sección de otro profesor
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada y 450002 sección 410 tiene la carga PUBLICADA de "docente410@example.invalid"
    Cuando pide GET /api/cargas/{carga_id}/mejora de esa carga
    Entonces la respuesta es 200 con puede_editar igual a false y sin borrador
    Y PUT /api/cargas/{carga_id}/mejora/borrador de esa carga responde 403 con SIN_ALCANCE

  @spec016 @corte1 @US-133
  Escenario: Una cuenta dada de baja recibe 401 aunque conserve su fila en docente_seccion
    Dado que "direccion.amb@example.invalid" tenía la sesión iniciada y su cuenta pasa a activo falso
    Cuando sube "sintetico_20262_450004_410.xlsx" a 450004 sección 410 por la ruta 5
    Entonces la respuesta es 401, como toda petición de una cuenta dada de baja (BR-ACCESO-06)
    Y no nace ninguna fila en abet.carga

  @spec016 @corte1 @US-133
  Escenario: La lectura de la coordinación no cambia con la fila de docente_seccion
    Dado que "direccion.amb@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB
    Cuando pide GET /api/resumen-curso de 450002 y de 450004 con periodo "2026-2"
    Entonces cada respuesta trae las secciones que da su alcance de la carrera AMB, ni más ni menos que antes de este cambio

  @spec016 @corte1 @US-134
  Escenario: El R-17 de la sección que dicta la coordinación lleva su nombre en D10
    Dado que "direccion.amb@example.invalid" tiene el nombre «Profesor Inventado Direccion» y 450004 sección 410 su carga PUBLICADA con su declaración vigente
    Cuando pide la ruta 7 de esa carga
    Entonces la celda D10 del R-17 dice «Profesor Inventado Direccion»

  @spec016 @corte1 @US-134
  Escenario: La programación completa el nombre nulo de la cuenta COORDINADOR que dicta sin cambiar su rol
    Dado que "direccion.amb@example.invalid" es COORDINADOR activa sin nombre
    Y un CSV inventado que la asigna a 450004 sección 410 con el nombre «Profesor Inventado Direccion»
    Cuando corre cargar_programacion.py con --aplicar
    Entonces la cuenta queda con ese nombre y su rol sigue siendo COORDINADOR
    Y el informe cuenta 1 nombre completado sin escribir el nombre

  @spec016 @corte1 @US-134
  Escenario: Una cuenta COORDINADOR que no dicta en el archivo no recibe nombre
    Dado que "coord.450010@example.invalid" es COORDINADOR activa sin nombre y sin fila en el CSV inventado
    Cuando corre cargar_programacion.py con --aplicar
    Entonces la cuenta sigue sin nombre

  @spec016 @corte1 @US-136
  Escenario: Q20 no lista a una coordinación que dicta dentro de su alcance
    Dado que "direccion.amb@example.invalid" es COORDINADOR activa con alcance de la carrera AMB y fila en acceso.docente_seccion en 450004 sección 410
    Cuando corre db/plataforma/neon/controles_neon.sql
    Entonces Q20 no devuelve su usuario_id

  @spec016 @corte1 @US-136
  Escenario: Q20 lista a una coordinación con una fila de docente_seccion fuera de su alcance
    Dado que "coord.450010@example.invalid" es COORDINADOR activa con una fila de acceso.docente_seccion en 450004 sección 410
    Cuando corre db/plataforma/neon/controles_neon.sql
    Entonces Q20 devuelve su usuario_id y su rol, sin el correo

  @spec016 @corte1 @US-136
  Esquema del escenario: La programación avisa según el alcance de la cuenta COORDINADOR que asigna
    Dado un CSV inventado que asigna "<cuenta>" a 450004 sección 410
    Cuando corre cargar_programacion.py con --aplicar
    Entonces nace la fila en acceso.docente_seccion y el rol sigue siendo COORDINADOR
    Y el aviso de tipo COORDINADOR dice que la cuenta <aviso> en esa sección

    Ejemplos:
      | cuenta                        | aviso                        |
      | direccion.amb@example.invalid | podrá subir y declarar       |
      | coord.450010@example.invalid  | no podrá subir ni declarar   |

  # Revisión del 2026-12-07 (H2). Una cuenta de baja no escribe (401, BR-ACCESO-06), así que el aviso de COORDINADOR no
  # le promete subir aunque su alcance cubra la sección, y el aviso de BAJA dice que no verá la sección.
  @spec016 @corte1 @US-136
  Escenario: La programación avisa que una cuenta COORDINADOR dada de baja no podrá subir ni declarar aunque su alcance cubra la sección
    Dado un CSV inventado que asigna "direccion.amb@example.invalid" a 450004 sección 410, con la cuenta dada de baja
    Cuando corre cargar_programacion.py con --aplicar
    Entonces nace la fila en acceso.docente_seccion y el rol sigue siendo COORDINADOR
    Y el aviso de tipo COORDINADOR dice que la cuenta no podrá subir ni declarar en esa sección
