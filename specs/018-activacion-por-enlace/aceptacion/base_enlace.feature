# language: es
#
# Escenarios de aceptación de US-157, US-158 y US-159 de la spec 018-activacion-por-enlace (épica EP-18). La migración
# V1_18 crea acceso.enlace_activacion, que guarda solo el SHA-256 del token, y las funciones acceso.consultar_enlace y
# acceso.activar_cuenta, que reciben el token y calculan el hash adentro.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - "El dueño" es el usuario con que Flyway aplica las migraciones, que también es dueño de acceso.credencial. Escribe en
#   acceso.enlace_activacion con INSERT directo, como lo hará generar_enlaces.sql.
# - T1, T2 y T3 son tokens de la forma secrets.token_urlsafe(32), de 43 caracteres. H1, H2 y H3 son sus SHA-256 en
#   hexadecimal. HC1 y HC2 son hashes Argon2id en formato PHC calculados con argon2.PasswordHasher() y la contraseña de
#   prueba. HC0 es la credencial anterior de una cuenta.
# - Las horas son relativas a la hora de la base (clock_timestamp()). Cada fila que fija usado_en fija también creado_en.
# - "Dos conexiones" son dos conexiones de psycopg a la base desechable. La primera abre una transacción y bloquea la
#   fila, y la segunda corre en un hilo (AD-234). Las pruebas con dos conexiones corren en la Mac con el clúster
#   desechable de tests/cluster_desechable.py y nunca contra Neon.

Característica: La base guarda el enlace de activación con solo el hash del token y lo gasta una vez
  Como administrador técnico, quiero que la base guarde solo el hash del token de cada enlace y que dos funciones del
  dueño lo consulten y lo gasten, para que nadie pueda activar una cuenta sin un token vigente ni leer tokens de la base.

  Antecedentes:
    Dado la base de ensayo con las migraciones hasta V1_18
    Y la cuenta activa "docente410@example.invalid" con rol PROFESOR y sin fila en acceso.credencial
    Y la cuenta activa "docente411@example.invalid" con rol PROFESOR y sin fila en acceso.credencial
    Y la tabla acceso.enlace_activacion vacía

  # US-157

  @spec018 @corte1 @US-157 @SC-035
  Escenario: Un enlace con hash de 64 caracteres hexadecimales entra con vigencia de 7 días por omisión
    Cuando el dueño inserta un enlace de "docente410@example.invalid" con hash_token H1 y sin fijar creado_en ni expira_en
    Entonces la inserción termina sin error
    Y la tabla acceso.enlace_activacion tiene 1 fila con usado_en nulo y anulado_en nulo
    Y expira_en de esa fila es creado_en más 7 días

  @spec018 @corte1 @US-157 @SC-035
  Escenario: Un token en claro no entra como hash
    Cuando el dueño inserta un enlace con hash_token igual al token T1 de 43 caracteres
    Entonces la inserción falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_token"
    Y la tabla acceso.enlace_activacion sigue con 0 filas

  @spec018 @corte1 @US-157 @SC-035
  Esquema del escenario: Un hash que no tiene 64 minúsculas hexadecimales no entra
    Cuando el dueño inserta un enlace con hash_token "<hash>"
    Entonces la inserción falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_token"

    Ejemplos:
      | hash                                              |
      | H1 en mayúsculas                                  |
      | H1 sin su último carácter                         |
      | H1 con un carácter más                            |
      | H1 con la letra g en lugar de un dígito           |
      | cadena vacía                                      |

  @spec018 @corte1 @US-157 @SC-035
  Escenario: El mismo hash no se repite ni entre cuentas distintas
    Dado un enlace de "docente410@example.invalid" con hash_token H1
    Cuando el dueño inserta un enlace de "docente411@example.invalid" con hash_token H1
    Entonces la inserción falla con SQLSTATE 23505 y la restricción "uq_enlace_activacion_token"

  @spec018 @corte1 @US-157 @SC-035
  Escenario: Una cuenta no tiene dos enlaces pendientes
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1
    Cuando el dueño inserta otro enlace de "docente410@example.invalid" con hash_token H2
    Entonces la inserción falla con SQLSTATE 23505 y la restricción "uq_enlace_activacion_pendiente"

  @spec018 @corte1 @US-157 @SC-035
  Escenario: Un enlace usado o anulado deja lugar a uno nuevo
    Dado un enlace de "docente410@example.invalid" con hash_token H1, creado hace 2 días, que vence en 5 días y usado hace 1 día
    Y un enlace de "docente411@example.invalid" con hash_token H3, creado hace 2 días, que vence en 5 días y anulado hace 1 día
    Cuando el dueño inserta un enlace de "docente410@example.invalid" con hash_token H2
    Y el dueño inserta un enlace de "docente411@example.invalid" con hash_token H4
    Entonces las dos inserciones terminan sin error
    Y cada cuenta tiene 1 enlace pendiente

  @spec018 @corte1 @US-157 @SC-035
  Esquema del escenario: La vigencia tiene un tope de 14 días y no se invierte
    Cuando el dueño inserta un enlace con creado_en hace 1 día y expira_en "<expira_en>"
    Entonces "<resultado>"

    Ejemplos:
      | expira_en                                       | resultado                                                                          |
      | exactamente 14 días después de creado_en         | la inserción termina sin error                                                     |
      | 14 días y 1 segundo después de creado_en         | la inserción falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_vigencia" |
      | un segundo antes de creado_en                    | la inserción falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_vigencia" |
      | igual a creado_en                                | la inserción falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_vigencia" |

  @spec018 @corte1 @US-157 @SC-035
  Esquema del escenario: Un enlace no se marca como usado fuera de su vigencia
    Dado un enlace pendiente de "docente410@example.invalid" creado hace 2 días que vence en 5 días
    Cuando el dueño actualiza usado_en a "<usado_en>"
    Entonces "<resultado>"

    Ejemplos:
      | usado_en                                  | resultado                                                                      |
      | un instante dentro de la vigencia          | la actualización termina sin error                                             |
      | un segundo después de expira_en            | la actualización falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_uso" |
      | un segundo antes de creado_en              | la actualización falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_uso" |

  @spec018 @corte1 @US-157 @SC-035
  Escenario: Un enlace no se marca como usado y anulado a la vez
    Dado un enlace pendiente de "docente410@example.invalid" creado hace 2 días que vence en 5 días
    Cuando el dueño actualiza usado_en y anulado_en en la misma fila
    Entonces la actualización falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_cierre"

  @spec018 @corte1 @US-157 @SC-035
  Escenario: Un enlace no se anula antes de crearse
    Dado un enlace pendiente de "docente410@example.invalid" creado hace 2 días que vence en 5 días
    Cuando el dueño actualiza anulado_en a un segundo antes de creado_en
    Entonces la actualización falla con SQLSTATE 23514 y la restricción "ck_enlace_activacion_anulado"

  @spec018 @corte1 @US-157 @SC-035
  Escenario: Un enlace de una cuenta que no existe no entra
    Cuando el dueño inserta un enlace con usuario_id 999999 y hash_token H1
    Entonces la inserción falla con SQLSTATE 23503 y la restricción "fk_enlace_activacion_usuario"

  @spec018 @corte1 @US-157 @SC-035
  Escenario: La tabla no tiene columna de token ni de contacto y sus comentarios lo dicen
    Cuando se consultan las columnas de acceso.enlace_activacion en information_schema.columns
    Entonces el conjunto de nombres es exactamente "enlace_id, usuario_id, hash_token, creado_en, expira_en, usado_en, anulado_en"
    Y ninguna columna se llama token, enlace, url, correo ni clave
    Y el comentario de la tabla y el de la columna hash_token contienen "hash SHA-256 del token, nunca el token"

  @spec018 @corte1 @US-157 @SC-035
  Escenario: El SHA-256 de Python y el de PostgreSQL coinciden
    Dado un token T1 generado con secrets.token_urlsafe(32) que contiene los caracteres "-" y "_"
    Cuando se calcula hashlib.sha256 de T1 en UTF-8 y encode(sha256(convert_to(T1, 'UTF8')), 'hex') en la base
    Entonces los dos resultados son iguales y tienen 64 caracteres hexadecimales en minúscula
    Y un enlace insertado con el hash de Python se encuentra con acceso.consultar_enlace(T1)

  # US-158

  @spec018 @corte1 @US-158 @SC-036
  Escenario: Un enlace vigente devuelve el correo de su cuenta
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días
    Cuando se ejecuta acceso.consultar_enlace con T1
    Entonces devuelve "docente410@example.invalid"

  @spec018 @corte1 @US-158 @SC-036
  Escenario: Abrir el enlace no lo gasta
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días
    Cuando se ejecuta acceso.consultar_enlace con T1 tres veces seguidas
    Entonces las tres veces devuelve "docente410@example.invalid"
    Y la fila del enlace conserva usado_en nulo, anulado_en nulo y el mismo expira_en
    Y acceso.credencial sigue sin fila de "docente410@example.invalid"
    Y después un uso de acceso.activar_cuenta con T1 y HC1 devuelve el usuario_id de esa cuenta

  @spec018 @corte1 @US-158 @SC-036
  Esquema del escenario: Un enlace que no sirve devuelve NULL sin revelar por qué
    Dado el enlace "<estado>"
    Cuando se ejecuta acceso.consultar_enlace con el token de ese enlace
    Entonces devuelve NULL
    Y la fila del enlace no cambia

    Ejemplos:
      | estado                                                                                               |
      | usado hace 1 día, creado hace 2 días y vencido en 5 días                                              |
      | anulado hace 1 día, creado hace 2 días y vencido en 5 días                                            |
      | vencido hace 1 segundo, creado hace 8 días                                                            |
      | vigente de una cuenta dada de baja con activo igual a false                                           |
      | cuyo hash no está en la tabla                                                                         |

  @spec018 @corte1 @US-158 @SC-036
  Esquema del escenario: Un token fuera de 1 a 128 caracteres devuelve NULL
    Cuando se ejecuta acceso.consultar_enlace con un token de "<largo>" caracteres
    Entonces devuelve NULL

    Ejemplos:
      | largo |
      | 0     |
      | 129   |
      | 5000  |

  @spec018 @corte1 @US-158 @SC-036
  Escenario: Un token de 128 caracteres sí se consulta
    Dado un enlace pendiente de "docente410@example.invalid" cuyo hash_token es el SHA-256 de un token de 128 caracteres
    Cuando se ejecuta acceso.consultar_enlace con ese token
    Entonces devuelve "docente410@example.invalid"

  @spec018 @corte1 @US-158 @SC-036
  Escenario: La consulta no deja leer la tabla
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1
    Cuando se consulta pg_proc para acceso.consultar_enlace(text)
    Entonces la función devuelve un solo valor de tipo text
    Y no tiene ningún parámetro de salida ni devuelve filas de la tabla

  # US-159

  @spec018 @corte1 @US-159 @SC-037
  Escenario: El primer uso escribe la credencial, gasta el enlace y devuelve la cuenta
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días
    Cuando se ejecuta acceso.activar_cuenta con T1 y HC1
    Entonces devuelve el usuario_id de "docente410@example.invalid"
    Y acceso.credencial tiene 1 fila de ese usuario con hash_clave igual a HC1
    Y el enlace tiene usado_en distinto de nulo

  @spec018 @corte1 @US-159 @SC-037
  Escenario: La credencial, el uso y el cierre de sesiones llevan la misma hora
    Dado la cuenta "docente410@example.invalid" con una sesión vigente
    Y un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días
    Cuando se ejecuta acceso.activar_cuenta con T1 y HC1
    Entonces usado_en del enlace es igual a actualizado_en de la credencial
    Y la sesión anterior tiene expira_en igual a esa hora

  @spec018 @corte1 @US-159 @SC-037
  Escenario: El segundo uso del mismo enlace no hace nada
    Dado que acceso.activar_cuenta ya se ejecutó con T1 y HC1
    Cuando se ejecuta acceso.activar_cuenta con T1 y otro hash Argon2id HC2
    Entonces devuelve NULL
    Y acceso.credencial sigue con hash_clave igual a HC1 y el mismo actualizado_en
    Y usado_en del enlace no cambia

  @spec018 @corte1 @US-159 @SC-037
  Escenario: Dos usos simultáneos, gana uno
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días
    Y dos conexiones A y B de la misma base
    Cuando A y B ejecutan a la vez acceso.activar_cuenta con T1, A con HC1 y B con HC2
    Entonces exactamente una de las dos devuelve el usuario_id y la otra devuelve NULL
    Y acceso.credencial tiene 1 fila con el hash de la conexión que ganó
    Y el enlace tiene un solo valor de usado_en

  @spec018 @corte1 @US-159 @SC-037
  Escenario: El segundo uso espera el bloqueo de la fila y no se adelanta
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días
    Y la conexión A con la transacción abierta después de ejecutar acceso.activar_cuenta con T1 y HC1, sin confirmar
    Cuando la conexión B ejecuta acceso.activar_cuenta con T1 y HC2 en un hilo
    Entonces B queda esperando hasta que A confirma
    Y al confirmar A, B devuelve NULL y acceso.credencial conserva HC1

  @spec018 @corte1 @US-159 @SC-037
  Escenario: Un enlace que vence mientras el segundo uso espera no sirve
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1 que vence dentro de 2 segundos
    Y la conexión A que retiene el bloqueo de esa fila durante 3 segundos sin gastar el enlace
    Cuando la conexión B ejecuta acceso.activar_cuenta con T1 y HC1 en un hilo
    Entonces B devuelve NULL después de que A suelta el bloqueo
    Y acceso.credencial no tiene fila de "docente410@example.invalid"
    Y usado_en del enlace sigue nulo

  @spec018 @corte1 @US-159 @SC-037
  Esquema del escenario: Un enlace que no sirve no cambia nada
    Dado el enlace "<estado>" de "docente410@example.invalid"
    Cuando se ejecuta acceso.activar_cuenta con el token de ese enlace y HC1
    Entonces devuelve NULL
    Y acceso.credencial no tiene fila de "docente410@example.invalid"
    Y la fila del enlace no cambia

    Ejemplos:
      | estado                                                       |
      | vencido hace 1 día, creado hace 8 días, sin usar              |
      | anulado hace 1 día, creado hace 2 días                        |
      | con un hash que no está en la tabla                           |
      | pendiente de una cuenta con activo igual a false              |

  @spec018 @corte1 @US-159 @SC-037
  Escenario: Un token fuera de 1 a 128 caracteres no activa nada
    Dado un enlace pendiente de "docente410@example.invalid" con hash_token H1
    Cuando se ejecuta acceso.activar_cuenta con un token de 129 caracteres y HC1
    Y se ejecuta acceso.activar_cuenta con un token vacío y HC1
    Entonces las dos ejecuciones devuelven NULL
    Y acceso.credencial no tiene fila de "docente410@example.invalid"

  @spec018 @corte1 @US-159 @SC-037
  Escenario: Un hash que no es Argon2id deshace todo
    Dado la cuenta "docente410@example.invalid" con una credencial HC0 y dos sesiones vigentes
    Y un enlace pendiente de "docente410@example.invalid" con hash_token H1, creado hace 1 hora, que vence en 7 días
    Cuando se ejecuta acceso.activar_cuenta con T1 y el texto "Clave-De-Prueba-2026!"
    Entonces falla con SQLSTATE 23514 y la restricción "ck_credencial_hash"
    Y acceso.credencial de "docente410@example.invalid" sigue siendo HC0
    Y el enlace sigue con usado_en nulo
    Y las 2 sesiones siguen vigentes

  @spec018 @corte1 @US-159 @SC-037
  Escenario: La activación cierra las sesiones de la cuenta y no las de otra
    Dado la cuenta "docente410@example.invalid" con dos sesiones vigentes
    Y la cuenta "docente411@example.invalid" con una sesión vigente
    Y un enlace pendiente de "docente410@example.invalid" con hash_token H1
    Cuando se ejecuta acceso.activar_cuenta con T1 y HC1
    Entonces las 2 sesiones de "docente410@example.invalid" tienen expira_en menor o igual que la hora de la base
    Y la sesión de "docente411@example.invalid" conserva su expira_en
