# language: es
#
# Escenarios de aceptación de US-160 y US-172 de la spec 018-activacion-por-enlace (épica EP-18). Solo abet_app ejecuta
# las dos funciones nuevas, y nadie más ni PUBLIC, y la aplicación no lee los hashes de la tabla ni escribe credenciales
# por su cuenta. Q24 vigila los enlaces y Q25 cuenta las contraseñas que Jefferson todavía conoce.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - "El rol desechable" es el que db/pruebas/probar_rol_app.sql crea con db/plataforma/neon/crear_rol_app.sql dentro de una
#   transacción que se deshace, como en las specs 011 y 017. Los bloques nuevos de esa prueba toman los números N libres
#   a continuación de N08.
# - "El bloque DO de comprobación" es el que cierra crear_rol_app.sql y falla con SQLSTATE P0001 si el rol tiene un
#   privilegio que la lista no declara.
# - Q24 y Q25 son consultas de db/pruebas/pruebas.sql y de db/plataforma/neon/controles_neon.sql. Q24 es un control de
#   ceros con dos motivos y Q25 es informativa y no entra a la suma de ceros, como Q15. Ninguna devuelve un correo.
# - "Una persona real" es una cuenta cuyo correo no termina en @example.invalid. Los escenarios la escriben con el
#   dominio reservado ejemplo.test.
# - Horas relativas a la hora de la base. Cada fila que fija usado_en fija también creado_en.

Característica: Solo la aplicación ejecuta las funciones de activación y los controles vigilan los enlaces
  Como administrador técnico, quiero que abet_app solo pueda activar cuentas con las funciones del dueño y que dos
  consultas de control vigilen los enlaces y las contraseñas asignadas, para que la aplicación no pueda cambiar la
  contraseña de nadie sin un token vigente y para saber cuándo Jefferson deja de conocer las contraseñas reales.

  Antecedentes:
    Dado la base de ensayo con V1_18 aplicada y crear_rol_app.sql corrido con un rol desechable
    Y la cuenta activa "docente410@example.invalid" con rol PROFESOR, una credencial HC0 y dos sesiones vigentes
    Y la cuenta activa "docente411@example.invalid" con rol PROFESOR, una credencial HC9 y una sesión vigente
    Y un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días

  # US-160

  @spec018 @corte1 @US-160 @SC-038
  Escenario: Los privilegios del rol son los de la lista y nada más
    Cuando se consultan los privilegios del rol desechable
    Entonces el rol ejecuta "acceso.consultar_enlace(text)" y "acceso.activar_cuenta(text,text)"
    Y el conjunto de funciones del esquema acceso que el rol ejecuta es exactamente esas dos
    Y PUBLIC no ejecuta ninguna de las dos
    Y el rol no tiene SELECT, INSERT ni UPDATE sobre ninguna columna de "acceso.enlace_activacion"
    Y el rol no tiene INSERT, UPDATE ni DELETE sobre "acceso.credencial"

  @spec018 @corte1 @US-160 @SC-038
  Escenario: El rol no lee la tabla de enlaces
    Cuando el rol ejecuta "SELECT hash_token FROM acceso.enlace_activacion"
    Entonces falla con SQLSTATE 42501 y el nombre "enlace_activacion"

  @spec018 @corte1 @US-160 @SC-038
  Escenario: El rol no reescribe la credencial ni el enlace por su cuenta
    Cuando el rol ejecuta un UPDATE de acceso.credencial con hash_clave HC1 para "docente411@example.invalid"
    Y el rol ejecuta un INSERT en acceso.credencial para una cuenta COORDINADOR sin credencial
    Y el rol ejecuta un UPDATE de acceso.enlace_activacion que pone expira_en un año después
    Entonces las tres sentencias fallan con SQLSTATE 42501
    Y la credencial de "docente411@example.invalid" sigue siendo HC9

  @spec018 @corte1 @US-160 @SC-038
  Escenario: Las funciones tienen la definición que las hace seguras
    Cuando se consulta pg_proc para acceso.consultar_enlace(text) y acceso.activar_cuenta(text,text)
    Entonces las dos son SECURITY DEFINER
    Y proconfig de cada una contiene "search_path=pg_catalog, pg_temp"
    Y el dueño de cada una es el dueño de acceso.credencial y no es el rol de la aplicación
    Y acceso.activar_cuenta es VOLATILE

  @spec018 @corte1 @US-160 @SC-038
  Escenario: Un objeto temporal con el nombre de una tabla no desvía la función
    Dado que el rol crea una tabla temporal "credencial" con las mismas columnas
    Cuando el rol ejecuta acceso.activar_cuenta con T1 y HC1
    Entonces devuelve el usuario_id de "docente410@example.invalid"
    Y acceso.credencial de ese usuario tiene hash_clave igual a HC1
    Y la tabla temporal "credencial" tiene 0 filas

  @spec018 @corte1 @US-160 @SC-038
  Escenario: El rol activa con la función y la activación cambia la credencial y cierra las sesiones
    Cuando el rol ejecuta acceso.activar_cuenta con T1 y HC1
    Entonces acceso.credencial de "docente410@example.invalid" cambia de HC0 a HC1 y su actualizado_en avanza
    Y el enlace tiene usado_en distinto de nulo
    Y las 2 sesiones de "docente410@example.invalid" tienen expira_en menor o igual que la hora de la base
    Y la sesión de "docente411@example.invalid" conserva su expira_en

  @spec018 @corte1 @US-160 @SC-038
  Esquema del escenario: La comprobación de crear_rol_app.sql detecta una concesión de más
    Dado que el dueño concede "<concesion>" al rol desechable
    Cuando se vuelve a correr el bloque DO de comprobación de crear_rol_app.sql
    Entonces falla con SQLSTATE P0001 y un mensaje que nombra el rol

    Ejemplos:
      | concesion                                                          |
      | SELECT sobre acceso.enlace_activacion                              |
      | INSERT sobre acceso.enlace_activacion                              |
      | UPDATE (usado_en) sobre acceso.enlace_activacion                   |
      | UPDATE (hash_clave) sobre acceso.credencial                        |
      | INSERT sobre acceso.credencial                                     |
      | EXECUTE de otra función del esquema acceso                         |

  @spec018 @corte1 @US-160 @SC-038
  Escenario: La comprobación exige el EXECUTE que la aplicación necesita
    Dado que el dueño revoca EXECUTE de "acceso.activar_cuenta(text,text)" al rol desechable
    Cuando se corre el bloque DO de comprobación de crear_rol_app.sql
    Entonces falla con SQLSTATE P0001 porque el rol no ejecuta la función de activación

  @spec018 @corte1 @US-160 @SC-038
  Escenario: PUBLIC no ejecuta ninguna función SECURITY DEFINER de abet ni de acceso
    Dado que el dueño concede EXECUTE de "acceso.activar_cuenta(text,text)" a PUBLIC
    Cuando se corre el bloque DO de comprobación de crear_rol_app.sql
    Entonces falla con SQLSTATE P0001 porque PUBLIC ejecuta una función SECURITY DEFINER

  @spec018 @corte1 @US-160 @SC-038
  Esquema del escenario: Los roles de lectura no ejecutan funciones SECURITY DEFINER
    Cuando se corre crear_roles_lectura.sql y se consulta qué funciones SECURITY DEFINER de abet y de acceso ejecuta "<rol>"
    Entonces no ejecuta ninguna
    Y si el dueño concede EXECUTE de "acceso.consultar_enlace(text)" a "<rol>" la comprobación de crear_roles_lectura.sql falla

    Ejemplos:
      | rol             |
      | abet_lectura    |
      | powerbi_lectura |
      | abet_respaldo   |

  @spec018 @corte1 @US-160 @SC-038
  Escenario: Una base anterior a V1_18 sigue sirviendo al script
    Dado una base de V1_17 sin las funciones ni la tabla
    Cuando se corre crear_rol_app.sql con un rol desechable
    Entonces termina sin error con el aviso "Rol … listo, sin atributos de administración y con los permisos de la aplicación"
    Y el rol no recibe ningún EXECUTE de acceso

  # US-172

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Con la base sana Q24 devuelve 0 filas
    Dado un enlace pendiente y vigente de "docente410@example.invalid" que tiene su credencial
    Y un enlace usado de "docente411@example.invalid", creado hace 2 días, usado hace 1 día, con su credencial
    Cuando se corre Q24
    Entonces devuelve 0 filas

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Un enlace pendiente y vigente de una cuenta dada de baja aparece sin mostrar el correo
    Cuando el dueño pone activo igual a false a "docente410@example.invalid" y se corre Q24
    Entonces devuelve 1 fila con el usuario_id de esa cuenta y el motivo "ENLACE_PENDIENTE_DE_CUENTA_DE_BAJA"
    Y ninguna columna de la fila es un correo

  @spec018 @corte2 @US-172 @SC-050
  Esquema del escenario: Un enlace vencido o anulado de una cuenta dada de baja no es falla de Q24
    Dado el enlace de "docente410@example.invalid" "<estado>"
    Cuando el dueño pone activo igual a false a "docente410@example.invalid" y se corre Q24
    Entonces devuelve 0 filas

    Ejemplos:
      | estado                                                   |
      | creado hace 8 días y vencido hace 1 día, sin usar         |
      | anulado hace 1 hora                                       |

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Un enlace usado sin credencial aparece
    Dado el enlace de "docente411@example.invalid" creado hace 2 días, usado hace 1 día, sin ninguna fila en acceso.credencial de esa cuenta
    Cuando se corre Q24
    Entonces devuelve 1 fila con el motivo "ENLACE_USADO_SIN_CREDENCIAL"

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Un segundo enlace pendiente no llega a Q24 porque la base lo impide
    Cuando el dueño inserta otro enlace pendiente de "docente410@example.invalid"
    Entonces la inserción falla con SQLSTATE 23505 y la restricción "uq_enlace_activacion_pendiente"
    Y Q24 sigue devolviendo 0 filas

  @spec018 @corte2 @US-172 @SC-050
  Escenario: controles_neon.sql suma Q24 y el mensaje final nombra Q01 a Q14 y Q16 a Q24
    Cuando se corre controles_neon.sql sobre la base sana
    Entonces la salida lista "Q24" con 0 filas
    Y el mensaje final es "RESULTADO: Q01 a Q14 y Q16 a Q24 devuelven 0 filas."

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Con un enlace de una cuenta dada de baja controles_neon.sql termina con error
    Dado un enlace pendiente y vigente de una cuenta dada de baja
    Cuando se corre controles_neon.sql
    Entonces la salida lista "Q24" con 1 fila
    Y el mensaje final es "RESULTADO: al menos una consulta de control devuelve filas, con el detalle en su bloque de arriba."
    Y el script termina con error

  @spec018 @corte2 @US-172 @SC-050
  Escenario: En una base anterior a V1_18 Q24 se omite sin error
    Dado una base de V1_17 sin la tabla acceso.enlace_activacion
    Cuando se corre controles_neon.sql
    Entonces la salida dice "Q24 espera a V1_18 (spec 018), que esta base todavía no tiene."
    Y el mensaje final nombra "Q01 a Q14 y Q16 a Q23"
    Y la salida termina sin error de SQL

  @spec018 @corte2 @US-172 @SC-050
  Escenario: pruebas.sql avisa que Q24 y Q25 pasaron
    Cuando db/pruebas/correr_pruebas.sh corre pruebas.sql sobre la base sembrada
    Entonces la salida contiene los avisos "ok Q24" y "ok Q25"
    Y la comparación de controles de pruebas.sql incluye a Q24 en su lista de ceros y no incluye a Q25

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Q25 cuenta las contraseñas de personas reales que ningún enlace reemplazó
    Dado la cuenta activa "profesor.real@ejemplo.test" con rol PROFESOR y una credencial creada hace 3 días
    Y la cuenta "docente410@example.invalid" con credencial
    Cuando se corre Q25
    Entonces devuelve una sola fila con un solo número, 1
    Y la salida no contiene ningún correo

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Después de activar con un enlace, la cuenta real deja de contar en Q25
    Dado la cuenta activa "profesor.real@ejemplo.test" con rol PROFESOR y una credencial creada hace 3 días
    Y un enlace pendiente de esa cuenta
    Cuando se ejecuta acceso.activar_cuenta con el token de ese enlace y HC1 y se corre Q25
    Entonces devuelve el número 0

  @spec018 @corte2 @US-172 @SC-050
  Escenario: Q25 no cuenta cuentas de prueba, dadas de baja ni sin contraseña
    Dado la cuenta "profesor.real2@ejemplo.test" con credencial y activo igual a false
    Y la cuenta activa "profesor.real3@ejemplo.test" sin credencial
    Y las cuentas de prueba "docente410@example.invalid" y "docente411@example.invalid" con credencial
    Cuando se corre Q25
    Entonces devuelve el número 0

  @spec018 @corte2 @US-172 @SC-050
  Escenario: El respaldo de Neon no lleva los hashes de los enlaces
    Cuando se lee db/herramientas/respaldar_neon.sh
    Entonces la lista ACCESO_SIN_DATOS contiene "enlace_activacion"
    Y un respaldo de la base de ensayo con un enlace pendiente restaura la tabla acceso.enlace_activacion con 0 filas
