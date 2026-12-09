# language: es
#
# Escenarios de aceptación de US-137, US-138, US-139 y US-140 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta).
# Las herramientas que dejan lista la rama principal de Neon para Ambiental en 2026-2 registran la coordinación de una
# carrera, escriben el plan confirmado de los cursos, guardan la clave de una cuenta real con un pedido explícito y dan
# de baja la cuenta de prueba de la coordinación cuando la cuenta real ya entra.
#
# Este archivo usa solo datos inventados. Los correos son del dominio reservado example.invalid, y el que hace de correo
# real es del dominio reservado ejemplo.test, como en claves_de_correos_reales.feature de la spec 013.
#
# Vocabulario de los pasos.
# - Cada escenario corre las herramientas contra una base desechable de la suite, nunca contra Neon. La marca de entorno
#   es el comentario de la base, «abet.entorno=production» o «abet.entorno=preview», que pone marcar_entorno.sql y se lee
#   con shobj_description sobre pg_database.
# - CORREO_COORDINACION es la variable de entorno de registrar_coordinacion.py, que en Neon llega por en_windows.py desde
#   el Windows de Jefferson. Los escenarios con correo de example.invalid la ponen en el entorno del proceso.
# - «La baja» es la herramienta que da de baja coordinacion@example.invalid (propuesta, nombre en el plan), en seco por
#   omisión y con escritura solo con aplicar, siguiendo el patrón de db/herramientas/cerrar_capacitacion.py.
# - Q22 es la consulta de control nueva de db/plataforma/neon/controles_neon.sql (propuesta), después de Q21.
# - Las salidas son las de cada herramienta, 0 bien o en seco, 1 por un dato o un estado que se rechaza, 2 por un
#   argumento o una variable que faltan y 3 por psql o la base.

Característica: Puesta en marcha de Ambiental en la rama principal
  Como administrador que trabaja desde el Windows, quiero herramientas en seco por omisión para registrar la coordinación
  de la carrera, el plan confirmado, las claves de las cuentas reales y la baja de la cuenta de prueba, para dejar la
  página oficial lista sin escribir SQL a mano con datos reales.

  @spec016 @corte1 @US-137
  Escenario: El registro de la coordinación de una carrera corre en seco sin escribir y sin repetir el correo
    Dado que CORREO_COORDINACION vale "direccion.amb@example.invalid" y la cuenta no existe
    Cuando corre registrar_coordinacion.py con --carrera AMB y sin --aplicar
    Entonces el informe dice que crearía 1 cuenta COORDINADOR y 1 alcance de la carrera AMB, sin el correo
    Y la base no cambia y la salida es 0

  @spec016 @corte1 @US-137
  Escenario: Con --aplicar el registro crea la fila de carrera con la asignatura y el periodo nulos
    Dado que CORREO_COORDINACION vale "direccion.amb@example.invalid" y la cuenta no existe
    Cuando corre registrar_coordinacion.py con --carrera AMB --aplicar
    Entonces acceso.usuario_autorizado tiene la cuenta con rol COORDINADOR, activa y sin credencial
    Y acceso.coordinacion_alcance tiene una fila con la carrera AMB, sin asignatura y sin periodo
    Y la salida es 0

  @spec016 @corte1 @US-137
  Escenario: Una segunda corrida del registro no suma filas
    Dado que la cuenta COORDINADOR de "direccion.amb@example.invalid" ya tiene su fila de alcance de AMB
    Cuando corre otra vez registrar_coordinacion.py con --carrera AMB --aplicar
    Entonces el informe dice 0 cuentas y 0 alcances nuevos, y la salida es 0

  @spec016 @corte1 @US-137
  Escenario: Un correo que ya es PROFESOR se rechaza sin cambiar el rol
    Dado que CORREO_COORDINACION vale "docente410@example.invalid", que es PROFESOR activo
    Cuando corre registrar_coordinacion.py con --carrera AMB --aplicar
    Entonces la salida es 1 y el rol sigue siendo PROFESOR
    Y acceso.coordinacion_alcance no gana ninguna fila

  @spec016 @corte1 @US-137
  Esquema del escenario: El registro rechaza los argumentos que no acepta antes de escribir
    Dado que CORREO_COORDINACION vale "direccion.amb@example.invalid"
    Cuando corre registrar_coordinacion.py con <argumentos>
    Entonces la salida es <salida> y la base no cambia

    Ejemplos:
      | argumentos                                         | salida |
      | --carrera AMB --asignatura 450004 --periodo 2026-2 | 2      |
      | --carrera XYZ --aplicar                            | 1      |

  @spec016 @corte1 @US-138
  Escenario: Con la marca production y sin el permiso explícito el plan no escribe
    Dado una base con la marca «abet.entorno=production» y la vigencia AMB-2026 en 2026-2
    Cuando corre plan_ambiental_2026_2.sql con -v aplicar=1 y sin -v principal=1
    Entonces termina con error antes de leer el CSV y no escribe nada

  @spec016 @corte1 @US-138
  Escenario: Con la marca production, el permiso y la huella de la corrida en seco el plan escribe los PI confirmados
    Dado una base con la marca «abet.entorno=production» y las secciones 410 de 450003 y de 450004 sin plan
    Y la huella que informa la corrida en seco con -v principal=1
    Cuando corre plan_ambiental_2026_2.sql con -v principal=1, -v aplicar=1 y -v esperado con esa huella
    Entonces abet.plan_medicion tiene los PI 1.1, 1.2 y 1.3 de 450003 y los PI 6.1 y 6.2 de 450004 en 2026-2
    Y una segunda corrida informa 0 filas nuevas

  @spec016 @corte1 @US-138
  Escenario: Una huella distinta deshace el plan entero
    Dado una base con la marca «abet.entorno=production» y las secciones 410 de 450003 y de 450004 sin plan
    Cuando corre plan_ambiental_2026_2.sql con -v principal=1, -v aplicar=1 y -v esperado con una huella que no coincide
    Entonces termina con error y abet.plan_medicion no cambia

  @spec016 @corte1 @US-138
  Escenario: La sección con su plan nuevo queda lista para recibir exports
    Dado que el plan de 450004 se escribió en la base con la marca production
    Cuando "direccion.amb@example.invalid" pide GET /api/secciones con periodo "2026-2"
    Entonces la sección 410 de 450004 trae tiene_plan igual a true y los PI 6.1 y 6.2

  # Cambio del 2026-12-09 (spec 018, US-171): asignar_claves.py ya no guarda la clave de un correo real con ninguna marca,
  # ni existe la bandera --produccion. Las personas reales escriben su contraseña con un enlace (generar_enlaces.py). Los
  # cuatro escenarios de US-139 siguen siendo cuatro y ahora prueban ese rechazo.
  @spec016 @corte1 @US-139
  Escenario: Con la marca production un correo real se rechaza con CLAVES_DOMINIO
    Dado una base con la marca «abet.entorno=production» y "persona.real@ejemplo.test" como PROFESOR activo
    Cuando corre asignar_claves.py para ese correo y la clave llegaría por getpass
    Entonces termina con CLAVES_DOMINIO y acceso.credencial no cambia

  @spec016 @corte1 @US-139
  Escenario: En la rama principal un correo real sigue rechazado y el error no nombra ninguna bandera
    Dado una base con la marca «abet.entorno=production» y "persona.real@ejemplo.test" como PROFESOR activo
    Cuando corre asignar_claves.py para ese correo y la clave llegaría por getpass
    Entonces termina con CLAVES_DOMINIO y acceso.credencial no cambia
    Y el error no nombra --produccion

  @spec016 @corte1 @US-139
  Escenario: La bandera --produccion ya no existe
    Dado una base con la marca «abet.entorno=production»
    Cuando corre asignar_claves.py con --produccion
    Entonces la salida es 2 antes de pedir ninguna clave y la base no cambia

  @spec016 @corte1 @US-139
  Escenario: asignar_claves.py no crea ni reactiva cuentas
    Dado una base con la marca «abet.entorno=production» y "persona.baja@example.invalid" con activo falso
    Cuando corre asignar_claves.py para ese correo y para "persona.nueva@example.invalid", que no existe
    Entonces termina con CLAVES_SIN_CUENTA en los dos correos y acceso.credencial no cambia

  @spec016 @corte1 @US-140
  Esquema del escenario: Sin otra coordinación de AMB activa con credencial la baja no se aplica
    Dado que coordinacion@example.invalid es COORDINADOR activa con alcance de la carrera AMB
    Y que "direccion.amb@example.invalid" <estado>
    Cuando corre la baja con aplicar
    Entonces la salida es 1 y acceso.usuario_autorizado no cambia

    Ejemplos:
      | estado                                                                   |
      | no existe                                                                |
      | es COORDINADOR activa con alcance de la carrera AMB y sin credencial     |
      | es COORDINADOR con alcance de la carrera AMB, credencial y activo falso  |

  @spec016 @corte1 @US-140
  Escenario: La baja en seco informa lo que haría sin escribir
    Dado que "direccion.amb@example.invalid" es COORDINADOR activa con alcance de la carrera AMB y credencial
    Y que coordinacion@example.invalid tiene una sesión vigente
    Cuando corre la baja sin aplicar
    Entonces informa 1 cuenta por dar de baja y 1 sesión vigente, sin correos
    Y la base no cambia y la salida es 0

  @spec016 @corte1 @US-140
  Escenario: La baja pone activo falso, conserva las filas y cierra las sesiones
    Dado que "direccion.amb@example.invalid" es COORDINADOR activa con alcance de la carrera AMB y credencial
    Y que coordinacion@example.invalid tiene una sesión vigente
    Cuando corre la baja con aplicar
    Entonces coordinacion@example.invalid queda con activo falso y su rol sigue siendo COORDINADOR
    Y su fila de acceso.coordinacion_alcance y su fila de acceso.credencial siguen en la base
    Y sus filas de acceso.sesion quedan con expira_en menor o igual que clock_timestamp()

  @spec016 @corte1 @US-140
  Escenario: Una segunda corrida de la baja informa 0
    Dado que coordinacion@example.invalid ya tiene activo falso
    Cuando corre la baja otra vez con aplicar
    Entonces informa 0 cuentas nuevas dadas de baja y la salida es 0

  @spec016 @corte1 @US-140
  Escenario: Q22 lista una cuenta de prueba activa en una base de la rama principal
    Dado una base con la marca «abet.entorno=production» y coordinacion@example.invalid activa
    Cuando corre db/plataforma/neon/controles_neon.sql
    Entonces Q22 devuelve su usuario_id sin el correo
    Y el resultado final no dice que todos los controles devuelven 0 filas

  @spec016 @corte1 @US-140
  Escenario: Q22 no avisa en una base de develop
    Dado una base con la marca «abet.entorno=preview» y cuentas de example.invalid activas
    Cuando corre db/plataforma/neon/controles_neon.sql
    Entonces Q22 devuelve 0 filas
