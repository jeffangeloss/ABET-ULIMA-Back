# language: es
#
# Escenarios de aceptación de US-164 de la spec 018-activacion-por-enlace (épica EP-18). Un enlace vencido, usado,
# anulado o desconocido, o de una cuenta dada de baja, recibe la misma respuesta en las rutas 26 y 27, un 410 con
# ENLACE_NO_SIRVE, sin revelar cuál fue la causa ni si la cuenta existe (J-125).
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - ENLACE_NO_SIRVE es «Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al
#   correo que lo trajo para pedir uno nuevo.».
# - T1 es el token vigente de "docente410@example.invalid", T2 el de "docente411@example.invalid" y T3 uno que no está en
#   la tabla. Los demás tokens se arman en cada ejemplo.
# - Un contador cuenta las llamadas a argon2.PasswordHasher.hash.
# - Horas relativas a la hora de la base. Cada fila que fija usado_en fija también creado_en.

Característica: Un enlace que no sirve recibe siempre la misma respuesta
  Como persona que abre un enlace de activación, quiero saber que el enlace ya no sirve y qué hacer, sin que la
  respuesta revele si la cuenta existe, si está dada de baja o si el enlace se usó antes.

  Antecedentes:
    Dado la cuenta activa "docente410@example.invalid" con rol PROFESOR y un enlace pendiente con el token T1, creado hace 1 hora, que vence en 7 días
    Y la cuenta activa "docente411@example.invalid" con rol PROFESOR y sin fila en acceso.credencial

  # Cambio del 2026-12-10 (spec 020, G2-030 y G4-017). El mensaje dice «responda al correo con el enlace». El título del escenario no cambia. Su paso decía,
  # hasta el 2026-12-09, «Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo que lo trajo para pedir uno nuevo.».
  @spec018 @corte1 @US-164 @SC-042
  Esquema del escenario: Cada ruta responde 410 con el mismo mensaje ante un enlace que no sirve
    Dado el enlace de "docente411@example.invalid" "<estado>"
    Cuando se envía "<ruta>" con el token de ese enlace y la contraseña "Frase-larga-de-ejemplo-2026"
    Entonces la API responde 410 con {"detail": "Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo con el enlace para pedir uno nuevo."}
    Y no se fija ninguna cookie
    Y no se escribe ninguna fila en acceso.credencial, acceso.sesion ni acceso.intento_fallido

    Ejemplos:
      | estado                                                                | ruta                              |
      | creado hace 8 días, vencido hace 1 día y sin usar                     | POST /api/activacion/consulta     |
      | creado hace 8 días, vencido hace 1 día y sin usar                     | POST /api/activacion              |
      | creado hace 2 días, usado hace 1 día                                  | POST /api/activacion/consulta     |
      | creado hace 2 días, usado hace 1 día                                  | POST /api/activacion              |
      | anulado hace 1 hora                                                   | POST /api/activacion/consulta     |
      | anulado hace 1 hora                                                   | POST /api/activacion              |
      | vigente de una cuenta con activo igual a false                        | POST /api/activacion/consulta     |
      | vigente de una cuenta con activo igual a false                        | POST /api/activacion              |
      | con un token de 43 caracteres que no está en la tabla                 | POST /api/activacion/consulta     |
      | con un token de 43 caracteres que no está en la tabla                 | POST /api/activacion              |
      | con un token de 128 caracteres que no está en la tabla                | POST /api/activacion              |

  @spec018 @corte1 @US-164 @SC-042
  Escenario: Las respuestas de los cinco estados son idénticas byte a byte
    Dado un enlace vencido, uno usado, uno anulado, uno de una cuenta dada de baja y el token T3 que no existe
    Cuando se envía POST /api/activacion con cada uno y la contraseña "Frase-larga-de-ejemplo-2026"
    Entonces las cinco respuestas son 410 con cuerpos idénticos byte a byte
    Y las cabeceras de las cinco respuestas son las mismas, sin Set-Cookie

  @spec018 @corte1 @US-164 @SC-042
  Escenario: La consulta de un enlace vigente solo devuelve el correo de su dueño
    Cuando se envía POST /api/activacion/consulta con T1
    Entonces la API responde 200 con {"correo": "docente410@example.invalid"}
    Y la respuesta no contiene ningún dato de otra cuenta, ni el rol, ni el nombre, ni fechas
    Y el enlace de T1 sigue con usado_en nulo

  @spec018 @corte1 @US-164 @SC-042
  Escenario: Un token de más de 128 caracteres es un cuerpo mal formado y no un enlace desconocido
    Cuando se envía POST /api/activacion/consulta con un token de 129 caracteres
    Entonces la API responde 422 con {"detail": "La petición no tiene la forma esperada."}

  @spec018 @corte1 @US-164 @SC-042
  Escenario: El Argon2id no se calcula con un enlace que no sirve
    Dado el enlace de "docente411@example.invalid" anulado hace 1 hora
    Y un contador de PasswordHasher.hash
    Cuando se envía POST /api/activacion con el token de ese enlace, con T3 y con un token de la cuenta dada de baja, todos con la contraseña "Frase-larga-de-ejemplo-2026"
    Entonces las tres respuestas son 410
    Y el contador marca 0 llamadas

  @spec018 @corte1 @US-164 @SC-042
  Escenario: Con un enlace vigente el Argon2id se calcula una sola vez
    Dado un contador de PasswordHasher.hash
    Cuando se envía POST /api/activacion con T1 y la contraseña "Frase-larga-de-ejemplo-2026"
    Entonces la API responde 200
    Y el contador marca 1 llamada

  @spec018 @corte1 @US-164 @SC-042
  Escenario: Ni la consulta ni la activación suman intentos fallidos
    Dado que acceso.intento_fallido tiene 0 filas
    Cuando se envía POST /api/activacion/consulta con T3
    Y se envía POST /api/activacion con T3 y con un cuerpo mal formado
    Y se envía POST /api/activacion con T1 y una contraseña de 3 caracteres
    Entonces acceso.intento_fallido sigue con 0 filas

  @spec018 @corte1 @US-164 @SC-042
  Escenario: Las rutas de activación no aceptan un correo y no sirven de oráculo de cuentas
    Cuando se envía POST /api/activacion con {"token": "T1", "contrasena": "Frase-larga-de-ejemplo-2026", "correo": "docente411@example.invalid"}
    Entonces la API responde 422 con {"detail": "La petición no tiene la forma esperada."}
    Y el cuerpo no contiene ningún correo

  @spec018 @corte1 @US-164 @SC-042
  Escenario: Una cuenta dada de baja no activa y su enlace queda pendiente para Q24
    Dado que el dueño pone activo igual a false a "docente410@example.invalid"
    Cuando se envía POST /api/activacion con T1 y la contraseña "Frase-larga-de-ejemplo-2026"
    Entonces la API responde 410 con el mensaje "ENLACE_NO_SIRVE"
    Y acceso.credencial no tiene fila de "docente410@example.invalid"
    Y el enlace de T1 sigue con usado_en nulo y anulado_en nulo

  # Cambio del 2026-12-10 (spec 020, G2-030 y G4-017). El mensaje dice «responda al correo con el enlace». El título del escenario no cambia. Su paso decía,
  # hasta el 2026-12-09, «Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo que lo trajo para pedir uno nuevo.».
  @spec018 @corte1 @US-164 @SC-042 @delegado_a_vitest
  Escenario: La pantalla muestra el mensaje, sin campos, y lleva al ingreso
    Dado la ruta 26 simulada que responde 410 con el mensaje "ENLACE_NO_SIRVE"
    Cuando se abre "#/activar/T1"
    Entonces un Mensaje con role "alert" dice "Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo con el enlace para pedir uno nuevo."
    Y no hay campos de contraseña ni botón "Activar cuenta"
    Y hay un botón "Ir a ingresar" que lleva a "#/ingreso"
    Y el foco queda en el h1 "Activar cuenta"

  @spec018 @corte1 @US-164 @SC-042 @delegado_a_vitest
  Escenario: Un 410 al activar lleva al mismo estado de la pantalla
    Dado la pantalla P11 con el enlace vigente y la ruta 27 simulada que responde 410 con el mensaje "ENLACE_NO_SIRVE"
    Cuando se escribe la contraseña de prueba en los dos campos y se pulsa "Activar cuenta"
    Entonces un Mensaje con role "alert" dice el mismo texto de "ENLACE_NO_SIRVE"
    Y desaparecen los campos de contraseña y queda el botón "Ir a ingresar"

  @spec018 @corte1 @US-164 @SC-042 @delegado_a_vitest
  Escenario: El estado de enlace que no sirve se lee a 375 px
    Dado la pantalla en el estado de enlace que no sirve a 375 px de ancho
    Entonces el Mensaje no provoca desborde horizontal
    Y el botón "Ir a ingresar" es alcanzable con el teclado
