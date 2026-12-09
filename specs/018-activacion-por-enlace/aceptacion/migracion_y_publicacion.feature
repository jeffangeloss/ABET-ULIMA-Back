# language: es
#
# Escenarios de aceptación de US-173 de la spec 018-activacion-por-enlace (épica EP-18). V1_18 llega a las dos ramas de
# Neon desde el Windows de Jefferson, con respaldo previo, y la publicación sigue un orden fijo, con el Back primero y la
# generación de enlaces reales al final. Los escenarios con @manual_windows son una verificación manual con
# herramientas_neon/migrar_018.sh (fuera de git) y no tienen paso automático, porque ninguna prueba automática toca Neon.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - "El clúster desechable" es el de tests/cluster_desechable.py y db/pruebas/cluster_desechable.sh, con socket propio, sin
#   TCP y nunca en localhost:5432.
# - "El Windows" es DESKTOP-FKQ5ENS, al que se llega con ssh windows-worker. Toda escritura en Neon sale de allí.
# - El orden de publicación es de AD-219: V1_18 en develop, Back en develop, Front en develop, humo local, V1_18 en la
#   rama principal, Back en Production, Front en Production y, al final, generar_enlaces.py en la rama principal.
# - Q22 da 1 fila en la rama principal hasta la T086 de la spec 016, y toda migración de la principal termina con la
#   salida 3 en Q22 y se reanuda con DESDE_PASO=3.

Característica: V1_18 llega a las dos ramas de Neon y la publicación sigue su orden
  Como administrador técnico, quiero aplicar V1_18 en develop y después en la rama principal desde el Windows, con
  respaldo previo, y publicar el Back antes que el Front, para que las rutas y las funciones de la activación existan
  donde el Front las llama y para no tocar la base desde la Mac.

  @spec018 @corte1 @US-173 @SC-051
  Escenario: El clúster desechable aplica V1_18 y las pruebas pasan
    Dado un clúster desechable con las migraciones hasta V1_17
    Cuando se corre "db/pruebas/correr_pruebas.sh"
    Entonces Flyway aplica "V1_18" sin error
    Y acceso.enlace_activacion existe con "uq_enlace_activacion_pendiente"
    Y las funciones "acceso.consultar_enlace(text)" y "acceso.activar_cuenta(text,text)" existen
    Y "pruebas.sql" y "probar_rol_app.sql" terminan con el código 0

  @spec018 @corte1 @US-173 @SC-051
  Escenario: V1_18 no cambia ninguna fila existente
    Dado una base en V1_17 con una credencial, una sesión y un intento fallido
    Cuando se aplica V1_18
    Entonces las filas de acceso.credencial, acceso.sesion y acceso.intento_fallido son las mismas
    Y acceso.enlace_activacion queda con 0 filas

  @spec018 @corte1 @US-173 @SC-051
  Escenario: V1_18 migra una base sin el rol de la aplicación y le da EXECUTE si el rol existe
    Dado una base en V1_17 sin el rol "abet_app"
    Cuando se aplica V1_18
    Entonces la migración termina sin error
    Y si el rol "abet_app" se crea después y se corre crear_rol_app.sql el rol ejecuta las dos funciones nuevas

  @spec018 @corte1 @US-173 @SC-051
  Escenario: V1_18 revoca el EXECUTE de PUBLIC y Flyway valida las migraciones anteriores
    Cuando se aplica V1_18 y se corre "flyway validate"
    Entonces PUBLIC no ejecuta ninguna de las dos funciones
    Y la validación no encuentra un cambio en una migración ya aplicada

  @spec018 @corte1 @US-173 @SC-051
  Escenario: El plan fija el orden de publicación
    Cuando se lee la sección "Orden de publicación" de specs/018-activacion-por-enlace/plan.md
    Entonces lista en este orden V1_18 en develop, Back en develop, Front en develop, humo local, V1_18 en la rama principal, Back en Production, Front en Production y generar_enlaces.py en la rama principal
    Y dice que el Front no sale a Production antes que el Back

  @spec018 @corte1 @US-173 @SC-051 @delegado_a_vitest
  Escenario: Un Front con un Back que todavía no tiene la ruta 26 no rompe el ingreso
    Dado un Back sin la ruta 26 que responde 404 a POST /api/activacion/consulta
    Cuando se abre "#/ingreso" y se abre "#/activar/T1"
    Entonces P1 funciona como siempre
    Y P11 muestra "No se pudo comprobar el enlace. Intente de nuevo." con el botón "Intentar de nuevo"

  @spec018 @corte1 @US-173 @SC-051 @manual_windows
  Escenario: develop se migra desde el Windows con respaldo previo
    Dado la rama develop de Neon en V1_17
    Cuando Jefferson corre "herramientas_neon/migrar_018.sh" por "ssh windows-worker" con las claves por la entrada estándar
    Entonces el primer paso guarda un respaldo con "pg_dump" en el Windows antes de migrar
    Y flyway_schema_history termina con "1.18" en estado exitoso
    Y "crear_rol_app.sql" termina con su comprobación en verde
    Y los controles Q01 a Q24 devuelven 0 filas en develop
    Y ningún comando de la migración corrió en la Mac contra Neon

  @spec018 @corte1 @US-173 @SC-051 @manual_windows
  Escenario: La rama principal termina con salida 3 por Q22 y sigue con DESDE_PASO
    Dado la rama principal con la marca "abet.entorno=production" y "coordinacion@example.invalid" activa
    Y develop ya migrada y comprobada con el Front de la vista previa
    Cuando Jefferson corre "herramientas_neon/migrar_018.sh" sobre la principal
    Entonces la corrida termina con el código 3 en Q22 con 1 fila mientras la T086 de la spec 016 no esté hecha
    Y Q24 devuelve 0 filas
    Y Jefferson reanuda con "DESDE_PASO=3" sin repetir el respaldo ni V1_18

  @spec018 @corte1 @US-173 @SC-051 @manual_windows
  Escenario: Generar los enlaces reales va al final y solo en la rama principal ya publicada
    Dado V1_18 aplicada en la rama principal, el Back de la 0.7.0 en Production y el Front de la 0.7.0 en Production
    Cuando Jefferson corre "generar_enlaces.py --rama principal --confirmo-principal" sin --aplicar con la lista de correos reales
    Entonces la corrida en seco muestra el estado de cada cuenta
    Y solo después de revisarla Jefferson la repite con "--aplicar --salida" hacia una carpeta fuera de git
    Y ningún enlace real se genera antes de que el Front de Production lea el fragmento "#/activar/"
