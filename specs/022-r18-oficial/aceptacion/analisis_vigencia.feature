# language: es
#
# Escenarios de aceptación de US-266 de la spec 022-r18-oficial (épica EP-22, propuesta). El análisis del curso queda
# desactualizado cuando cambia algo de lo que tenía delante al declararse, y la ruta 29 lo dice con desactualizada verdadero
# para que la coordinación del curso lo revise y lo declare de nuevo (cambio de diseño 2). El análisis del curso es la causa y la
# acción de cada indicador de desempeño (performance indicator, PI) que la coordinación del curso declara con la ruta 31.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000000 a 99999999.
#
# Vocabulario de los pasos.
# - Un análisis del curso queda desactualizado, y la ruta 29 trae desactualizada verdadero, si cambia cualquiera de cuatro
#   cosas respecto de su foto. La carga vigente de una sección (un reemplazo, reemplaza_carga_id en
#   db/migration/V1_07__crear_registro_cargas.sql:39). La declaración vigente del R-17 de una sección, que es la de mayor
#   declaracion_id (abet_carga/r17.py:210) y se compara con abet.r18_declaracion_seccion. El conjunto de PI con calificados
#   del curso, contra las filas de abet.r18_declaracion_pi. El logro y la meta del curso de cada PI, contra logro_pct, meta_pct y
#   semaforo de esas filas. La meta sale de parametro_valor en estado DEFINIDO del conjunto de reglas de la carga
#   (db/migration/R__vista_r17_por_pi.sql:16-25), que el dueño de la base cambia al aprobar o corregir reglas y que el rol de la
#   aplicación no escribe (db/plataforma/neon/crear_rol_app.sql:40).
# - Una sección con el R-17 incompleto manda sobre la vigencia. Con ella la ruta 29 responde listo falso y el 409 de R-17
#   pendientes (r18_curso_listo.feature). El reemplazo de carga lo hace la coordinación en su alcance (app/permisos.py:199-205).
# - La ruta 29 es GET /api/r18 con periodo y asignatura, y la ruta 31 es POST /api/r18/declaracion con la misma consulta. Un
#   R-17 completo es el «listo» de r17.disponibilidad() (abet_carga/r17.py:277-297). La foto de la declaración es
#   abet.r18_declaracion_seccion, con la sección, la carga y la declaración del R-17 de cada una. El borrador es el de
#   abet.r18_borrador, que una nueva declaración no borra y que se conserva con los últimos textos.
# - La ruta 31 toma la foto y la compara dentro de su transacción, con SELECT … FOR UPDATE sobre abet.r18_borrador, como
#   _BORRADOR_PARA_DECLARAR de la ruta 16 (app/rutas/mejora.py:145), en REPEATABLE READ (app/rutas/mejora.py:90).
# - Datos. Periodo 2026-2, carrera AMB, nivel esperado 3 y meta de logro de 70,0 %. El curso 999001 tiene las secciones 901, 902 y
#   903, los PI 1.1 y 2.1, las cargas PUBLICADA 501, 502 y 503 y las declaraciones del R-17 701, 702 y 703. PI 1.1, 30 de 40
#   (75,0 %), llega a la meta y es BUENA_PRACTICA con semáforo VERDE. PI 2.1, 20 de 40 (50,0 %), no llega y es
#   OPORTUNIDAD_MEJORA con semáforo ROJO. Una carga nueva 512 reemplaza a la 502 en la 902, con la declaración 712. El 999002 tiene
#   solo la sección 901, su carga 601 y su declaración 801.
# - Cuentas. «coordinacion.curso@example.invalid» es COORDINADOR activa con una fila de asignatura 999001 en 2026-2.
#   «direccion.amb@example.invalid» es COORDINADOR activa con una fila de carrera AMB, cuyo plan de estudios trae 999001 y 999002.
#   «profesor.901@example.invalid» es PROFESOR de la sección 901 de 999001, «profesor.902@example.invalid» de la 902,
#   «profesor.903@example.invalid» de la 903 y «profesor.999002@example.invalid» de la sección 901 de 999002.
# - Los 409 y 422 responden {"detail": mensaje} sin código (app/configuracion.py:187-189).

Característica: Análisis del curso desactualizado
  La coordinación del curso sabe cuándo el análisis que declaró ya no corresponde a los R-17 ni a las cifras vigentes, para
  revisarlo y declararlo de nuevo sin entregar un R-18 oficial con un análisis viejo.

  Antecedentes:
    Dado que las tres secciones de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso con la foto 901 con 501 y 701, 902 con 502 y 702, y 903 con 503 y 703
    Y que la declaración trae el PI 1.1 con logro 75,0 % y meta 70,0 %, y el PI 2.1 con logro 50,0 % y meta 70,0 %

  @spec022 @corte1 @US-266
  Escenario: Sin cambios en las secciones ni en las cifras el análisis sigue vigente
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo verdadero y desactualizada falso
    Y declaracion trae los dos indicadores 1.1 y 2.1 de la declaración vigente

  @spec022 @corte1 @US-266
  Escenario: Un reemplazo de carga con su R-17 declarado deja el análisis desactualizado
    Dado que la 902 reemplaza la carga 502 por la 512, que queda PUBLICADA con la declaración 712 completa
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo verdadero y desactualizada verdadero
    Y borrador conserva los textos de la última versión guardada
    Y puede_editar es verdadero

  @spec022 @corte1 @US-266
  Escenario: Una declaración nueva del R-17 de una sección deja el análisis desactualizado
    Dado que "profesor.903@example.invalid" declara de nuevo la carga 503 y su declaración vigente pasa a ser la 713
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae desactualizada verdadero

  @spec022 @corte1 @US-266
  Escenario: Guardar un borrador del R-17 sin declararlo no cambia la vigencia
    Dado que "profesor.901@example.invalid" guarda la versión 3 del borrador de la carga 501 sin declararla
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae desactualizada falso
    # la vigente del R-17 es la declaración, no el borrador (app/rutas/mejora.py:145 y abet_carga/r17.py:210)

  @spec022 @corte1 @US-266
  Escenario: Una declaración nueva del curso vuelve a dejar el análisis vigente
    Dado que la 902 tiene la carga 512 con la declaración 712 y el análisis está desactualizado
    Cuando "coordinacion.curso@example.invalid" declara de nuevo con la ruta 31 y la versión vigente del borrador
    Entonces la respuesta es 201
    Y abet.r18_declaracion trae 2 filas de 999001 y la vigente es la de mayor declaracion_id
    Y la foto de la declaración nueva trae la 902 con la carga 512 y la declaración 712
    Y la foto de la declaración anterior conserva la 902 con la carga 502 y la declaración 702
    Y la ruta 29 trae desactualizada falso

  @spec022 @corte1 @US-266
  Escenario: Una meta aprobada con las cargas intactas deja el análisis desactualizado
    Dado que el dueño de la base cambia META_LOGRO de 70,0 a 45,0 en el conjunto de reglas de AMB que usan las tres cargas
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo verdadero y desactualizada verdadero
    Y indicadores trae el PI 2.1 con logro_pct 50.0, meta_pct 45.0 y tipo BUENA_PRACTICA
    # 20 de 40 = 50,0 %, que ahora es mayor o igual que 45,0 %. La declaración sigue diciendo OPORTUNIDAD_MEJORA con meta 70,0 %
    Y la declaración vigente sigue con el PI 2.1 como OPORTUNIDAD_MEJORA y meta 70,0 %

  @spec022 @corte1 @US-266
  Escenario: Una meta corregida que no cambia ningún tipo también deja el análisis desactualizado
    Dado que el dueño de la base cambia META_LOGRO de 70,0 a 72,0 en el conjunto de reglas de AMB que usan las tres cargas
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae desactualizada verdadero
    Y indicadores trae el PI 1.1 con tipo BUENA_PRACTICA y el PI 2.1 con tipo OPORTUNIDAD_MEJORA, los mismos tipos declarados
    # 30 de 40 = 75,0 %, mayor o igual que 72,0 %, y 20 de 40 = 50,0 %, menor que 72,0 %. La meta de la foto, 70,0 %, ya no es la del curso

  # Corrección D6 del PR 129 (2026-12-11). Con la meta y el semáforo iguales, solo el logro distingue la foto del curso, y un cambio de
  # NIVEL_ESPERADO que mueve el logro sin cruzar la meta llega a esta misma situación.
  @spec022 @corte1 @US-266
  Escenario: Un logro de la foto que ya no es el del curso deja el análisis desactualizado, aunque la meta y el semáforo sigan iguales
    Dado que el dueño de la base cambia a 60,0 el logro_pct del PI 2.1 de la declaración vigente, y su meta, su tipo y su semáforo siguen iguales
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae desactualizada verdadero
    Y indicadores trae el PI 2.1 con logro_pct 50.0, meta_pct 70.0 y tipo OPORTUNIDAD_MEJORA
    Y la ruta 22 responde 409 con el detail «El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.»
    # 20 de 40 = 50,0 % hoy y 60,0 % en la foto. La meta de 70,0 % y el semáforo ROJO son los mismos

  @spec022 @corte1 @US-266
  Escenario: Una declaración a la que le falta la fila de un PI con calificados queda desactualizada
    Dado que el dueño de la base borra la fila del PI 2.1 de la declaración vigente, que la ruta 31 nunca deja sin esa fila
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae desactualizada verdadero
    # el PI 2.1 tiene 40 calificados en el curso, así que el conjunto de PI declarados ya no es el del curso

  @spec022 @corte1 @US-266
  Escenario: Una sección que aparece después de declarar deja el análisis desactualizado
    Dado que 999001 suma la sección 904 con su carga PUBLICADA 504 y su declaración 704 completa
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo verdadero, faltan 0 y total 4
    Y desactualizada es verdadero, porque la foto trae solo las secciones 901, 902 y 903

  @spec022 @corte1 @US-266
  Escenario: Un R-17 pendiente manda sobre el análisis desactualizado
    Dado que la 902 reemplaza la carga 502 por la 512, que queda PUBLICADA y todavía sin declaración
    Cuando "coordinacion.curso@example.invalid" pide la ruta 29 de 999001 en 2026-2
    Entonces la respuesta trae listo falso, faltan 1 y total 3
    Y la 902 trae motivo DECLARACION_PENDIENTE
    Y puede_editar es falso

  @spec022 @corte1 @US-266
  Escenario: La foto de la declaración nueva es la de los R-17 vigentes al declarar y no los del último borrador
    Dado que la coordinación guardó el borrador de 999001 en la versión 4
    Y que después "profesor.903@example.invalid" declara de nuevo la carga 503 y su vigente pasa a ser la 713
    Cuando "coordinacion.curso@example.invalid" declara con la ruta 31 y la versión 4
    Entonces la respuesta es 201
    Y la foto de la declaración nueva trae la 903 con la carga 503 y la declaración 713
    Y la ruta 29 trae desactualizada falso

  @spec022 @corte1 @US-266
  Escenario: Una declaración del R-17 que llega mientras se declara el curso nunca deja un análisis vigente con una foto vieja
    Dado que el borrador de 999001 está en la versión 4
    Cuando "profesor.903@example.invalid" declara de nuevo la carga 503 al mismo tiempo que "coordinacion.curso@example.invalid" declara con la ruta 31 y la versión 4
    Entonces la ruta 31 responde 201
    Y si la foto trae la declaración 713 de la 903, la ruta 29 trae desactualizada falso
    Y si la foto trae la declaración 703 de la 903, la ruta 29 trae desactualizada verdadero
    # la compuerta es el SELECT … FOR UPDATE sobre abet.r18_borrador, en la misma transacción que la foto (cambio de diseño 2)

  @spec022 @corte1 @US-266
  Escenario: Una declaración nueva del único R-17 desactualiza el análisis del curso
    Dado que 999002 tiene solo la sección 901 con su R-17 completo y su análisis del curso vigente
    Y que "profesor.999002@example.invalid" declara de nuevo la carga 601 y su declaración vigente pasa a ser la 802
    Cuando "direccion.amb@example.invalid" pide la ruta 29 de 999002 en 2026-2
    Entonces la respuesta trae desactualizada verdadero
    Y declaracion conserva el análisis del curso anterior
