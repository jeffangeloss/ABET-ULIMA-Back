# language: es
#
# Escenarios de aceptación de US-163 de la spec 018-activacion-por-enlace (épica EP-18). El profesor escribe su
# contraseña en P11, la ruta 27 (POST /api/activacion) la valida, activa la cuenta, cierra la sesión que el navegador
# traiga y abre la sesión nueva en una sola transacción, y el Front lo lleva a su pantalla de llegada.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - T1 es un token vigente de "docente410@example.invalid", cuenta PROFESOR sin credencial, y "la contraseña de prueba"
#   es "Frase-larga-de-ejemplo-2026" (27 caracteres). La cuenta "coordinacion@example.invalid" es COORDINADOR.
# - El orden de la ruta 27 es fijo. Primero acceso.consultar_enlace (NULL da 410 sin calcular ningún hash), después el
#   largo y el correo (422 con detalle propio), después el hash Argon2id y al final una sola transacción con
#   acceso.activar_cuenta, el cierre de la sesión de la cookie y la sesión nueva.
# - Los mensajes son CONTRASENA_LARGO, «La contraseña debe tener entre 15 y 128 caracteres.», y CONTRASENA_CORREO,
#   «La contraseña no puede ser su correo.».
# - Un contador cuenta las llamadas a argon2.PasswordHasher.hash.
# - Las horas son relativas a la hora de la base.

Característica: El profesor escribe su contraseña, activa la cuenta y entra
  Como profesor autorizado, quiero escribir mi propia contraseña y repetirla para dejar mi cuenta activa y entrar a mis
  secciones, sin que nadie más la conozca y sin gastar mi enlace por un error de tecleo.

  Antecedentes:
    Dado la cuenta activa "docente410@example.invalid" con rol PROFESOR y sin fila en acceso.credencial
    Y un enlace pendiente de esa cuenta con el token T1, creado hace 1 hora, que vence en 7 días

  @spec018 @corte1 @US-163 @SC-041
  Escenario: La activación correcta guarda la credencial, gasta el enlace y abre la sesión
    Cuando se envía POST /api/activacion con {"token": "T1", "contrasena": "Frase-larga-de-ejemplo-2026"}
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}
    Y fija la cookie "abet_sesion" con HttpOnly, Secure, SameSite=Lax, Path=/ y Max-Age 43200
    Y fija la cookie "abet_hay_sesion=1"
    Y la respuesta lleva "Cache-Control" igual a "no-store"
    Y existe 1 fila en acceso.credencial de ese usuario cuyo hash_clave empieza por "$argon2id$"
    Y el enlace queda con usado_en distinto de nulo
    Y existe 1 fila nueva en acceso.sesion con hash_token de 64 caracteres hexadecimales

  @spec018 @corte1 @US-163 @SC-041
  Escenario: La contraseña no queda en claro en ningún lugar
    Dado el registro de la aplicación capturado por la prueba
    Cuando se envía POST /api/activacion con T1 y la contraseña de prueba
    Entonces ninguna columna de ninguna tabla de acceso contiene la contraseña de prueba ni T1
    Y el registro de la aplicación no contiene la contraseña ni T1
    Y la respuesta no contiene la contraseña, T1 ni el hash

  @spec018 @corte1 @US-163 @SC-041
  Esquema del escenario: Una contraseña de largo inválido se rechaza sin gastar el enlace
    Cuando se envía POST /api/activacion con T1 y una contraseña de "<largo>" caracteres
    Entonces la API responde 422 con {"detail": "La contraseña debe tener entre 15 y 128 caracteres."}
    Y no hay fila de ese usuario en acceso.credencial
    Y el enlace conserva usado_en en nulo
    Y no se crea ninguna fila en acceso.sesion ni se fija ninguna cookie
    Y el contador de PasswordHasher.hash marca 0 llamadas

    Ejemplos:
      | largo |
      | 14    |
      | 129   |
      | 1024  |

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Una contraseña de más de 1024 caracteres no entra a la ruta
    Cuando se envía POST /api/activacion con T1 y una contraseña de 1025 caracteres
    Entonces la API responde 422 con {"detail": "La petición no tiene la forma esperada."}
    Y el enlace conserva usado_en en nulo

  @spec018 @corte1 @US-163 @SC-041
  Esquema del escenario: Una contraseña de 15 o de 128 caracteres se acepta
    Cuando se envía POST /api/activacion con T1 y una contraseña de "<largo>" caracteres
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}
    Y el contador de PasswordHasher.hash marca 1 llamada

    Ejemplos:
      | largo |
      | 15    |
      | 128   |

  @spec018 @corte1 @US-163 @SC-041
  Esquema del escenario: Una contraseña igual al correo se rechaza sin distinguir mayúsculas ni espacios de los bordes
    Cuando se envía POST /api/activacion con T1 y la contraseña "<contrasena>"
    Entonces la API responde 422 con {"detail": "La contraseña no puede ser su correo."}
    Y el enlace conserva usado_en en nulo
    Y el contador de PasswordHasher.hash marca 0 llamadas

    Ejemplos:
      | contrasena                                    |
      | docente410@example.invalid                    |
      | DOCENTE410@Example.Invalid                    |
      | docente410@example.invalid entre dos espacios |

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Tras un rechazo por las reglas el mismo enlace activa con una contraseña válida
    Dado que POST /api/activacion con T1 y una contraseña de 14 caracteres respondió 422
    Cuando se envía POST /api/activacion con T1 y la contraseña de prueba
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}
    Y el enlace queda con usado_en distinto de nulo

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Un enlace que no sirve se responde antes de validar la contraseña
    Dado el enlace de T1 usado hace 1 día, creado hace 2 días
    Cuando se envía POST /api/activacion con T1 y una contraseña de 3 caracteres
    Entonces la API responde 410 con el mensaje "ENLACE_NO_SIRVE"
    Y el contador de PasswordHasher.hash marca 0 llamadas

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Doble envío con el mismo enlace, gana uno
    Cuando se envían dos POST /api/activacion simultáneos con T1 y la contraseña de prueba
    Entonces exactamente uno responde 200 y el otro responde 410
    Y acceso.credencial tiene 1 fila de ese usuario
    Y acceso.sesion tiene 1 fila nueva de ese usuario

  @spec018 @corte1 @US-163 @SC-041
  Escenario: La sesión que el navegador traía se cierra y queda la de la cuenta del enlace
    Dado la cuenta "docente411@example.invalid" con una sesión vigente cuyo token es la cookie "abet_sesion" del navegador
    Cuando se envía POST /api/activacion con T1, la contraseña de prueba y esa cookie
    Entonces la sesión de "docente411@example.invalid" queda con expira_en menor o igual que la hora de la base
    Y la respuesta fija una cookie "abet_sesion" distinta de la anterior
    Y la sesión nueva pertenece a "docente410@example.invalid"

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Una cookie de sesión inválida no impide activar
    Cuando se envía POST /api/activacion con T1, la contraseña de prueba y la cookie "abet_sesion" con el valor "no-es-una-sesion"
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}

  @spec018 @corte1 @US-163 @SC-041
  Escenario: La credencial, el uso del enlace y la sesión van en una sola transacción
    Dado que la inserción en acceso.sesion se fuerza a fallar con SQLSTATE 23514
    Cuando se envía POST /api/activacion con T1 y la contraseña de prueba
    Entonces la API responde 500 con {"detail": "Ocurrió un error interno. Intente de nuevo."}
    Y no hay fila de ese usuario en acceso.credencial
    Y el enlace conserva usado_en en nulo

  @spec018 @corte1 @US-163 @SC-041
  Escenario: La cuenta COORDINADOR activa y recibe su rol
    Dado la cuenta activa "coordinacion@example.invalid" con rol COORDINADOR y sin fila en acceso.credencial
    Y un enlace pendiente de esa cuenta con el token T2
    Cuando se envía POST /api/activacion con T2 y la contraseña de prueba
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "coordinacion@example.invalid", "rol": "COORDINADOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "coordinacion@example.invalid", "rol": "COORDINADOR", "dicta_en_periodo_vigente": false}
    Entonces la API responde 200 con {"correo": "coordinacion@example.invalid", "rol": "COORDINADOR", "dicta_en_periodo_vigente": false, "coordina_en_periodo_vigente": []}
    Y fija las cookies "abet_sesion" y "abet_hay_sesion=1"

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Después de activar, la contraseña nueva ingresa
    Dado que "docente410@example.invalid" activó su cuenta con T1 y la contraseña de prueba
    Y cerró su sesión con DELETE /api/sesion
    Cuando envía POST /api/sesion con su correo y la contraseña de prueba
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}
    Y fija "abet_sesion" y "abet_hay_sesion=1"

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Una contraseña equivocada recibe el 401 único del ingreso
    Dado que "docente410@example.invalid" activó su cuenta con T1 y la contraseña de prueba
    Cuando envía POST /api/sesion con su correo y una contraseña errada
    Entonces la API responde 401 con {"detail": "Correo o contraseña incorrectos."}
    Y no fija ninguna cookie
    Y acceso.intento_fallido gana 1 fila con hash_cuenta de 64 caracteres hexadecimales

  @spec018 @corte1 @US-163 @SC-041
  Escenario: Cinco fallos del ingreso dan el 429 como siempre
    Dado que "docente410@example.invalid" activó su cuenta con T1 y la contraseña de prueba
    Cuando se envían 5 contraseñas erradas en 15 minutos y una sexta con la contraseña de prueba
    Entonces la sexta responde 429 con {"detail": "Demasiados intentos. Espere 15 minutos."}
    Y acceso.intento_fallido no gana otra fila

  @spec018 @corte1 @US-163 @SC-041
  Escenario: La sesión que abre la activación reinicia la serie de fallos del ingreso
    Dado 5 fallos de POST /api/sesion de "docente410@example.invalid" en los últimos 15 minutos
    Cuando "docente410@example.invalid" activa su cuenta con T1 y la contraseña de prueba
    Y cierra su sesión con DELETE /api/sesion
    Y envía POST /api/sesion con su correo y la contraseña de prueba
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la última respuesta es 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la última respuesta es 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la última respuesta es 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}
    Y la sesión que abrió la activación tiene creada_en posterior a los 5 fallos

  @spec018 @corte1 @US-163 @SC-041 @delegado_a_vitest
  Escenario: Las dos contraseñas deben coincidir antes de enviar
    Dado la pantalla P11 con el enlace vigente de "docente410@example.invalid"
    Cuando escribe "Frase-larga-de-ejemplo-2026" en "Contraseña nueva" y "Otra-frase-distinta-2026" en "Repita la contraseña" y pulsa "Activar cuenta"
    Entonces no se envía ninguna petición a la ruta 27
    Y aparece un Mensaje con role "alert" y el texto "Las dos contraseñas no coinciden."
    Y los dos campos de contraseña quedan vacíos y el foco va a "Contraseña nueva"

  @spec018 @corte1 @US-163 @SC-041 @delegado_a_vitest
  Escenario: Tras un 422 la pantalla conserva el correo, vacía los campos y muestra el detalle junto a ellos
    Dado la pantalla P11 con el enlace vigente de "docente410@example.invalid"
    Y la ruta 27 simulada que responde 422 con {"detail": "La contraseña debe tener entre 15 y 128 caracteres."}
    Cuando escribe la misma contraseña corta en los dos campos y pulsa "Activar cuenta"
    Entonces el Mensaje con role "alert" muestra "La contraseña debe tener entre 15 y 128 caracteres." junto a los campos
    Y el correo "docente410@example.invalid" sigue visible
    Y los dos campos están vacíos y el foco está en "Contraseña nueva"

  @spec018 @corte1 @US-163 @SC-041 @delegado_a_vitest
  Escenario: Mientras activa, el botón se deshabilita y un segundo clic no envía otra petición
    Dado la pantalla P11 con el enlace vigente y la ruta 27 simulada con una respuesta que tarda
    Cuando se escribe la contraseña de prueba en los dos campos y se pulsa "Activar cuenta" dos veces
    Entonces se envía una sola petición a la ruta 27
    Y el botón queda deshabilitado mientras espera

  @spec018 @corte1 @US-163 @SC-041 @delegado_a_vitest
  Esquema del escenario: Un fallo de red o un 500 al activar permite reintentar
    Dado la pantalla P11 con el enlace vigente y la ruta 27 simulada que responde "<respuesta>"
    Cuando se escribe la contraseña de prueba en los dos campos y se pulsa "Activar cuenta"
    Entonces un Mensaje con role "alert" dice "No se pudo activar la cuenta. Intente de nuevo."
    Y el botón "Activar cuenta" vuelve a estar habilitado
    Y el token sigue en memoria para el reintento

    Ejemplos:
      | respuesta        |
      | un error de red  |
      | 500              |

  @spec018 @corte1 @US-163 @SC-041 @delegado_a_vitest
  Esquema del escenario: Al activar el Front pide la ruta 2 como P1 y navega a la pantalla de llegada del rol
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Dado la pantalla P11 con el enlace vigente, la ruta 27 simulada que responde 200 con {"correo": "<correo>", "rol": "<rol>"} y la ruta 2 simulada que responde el mismo usuario con su alcance
    Dado la pantalla P11 con el enlace vigente, la ruta 27 simulada que responde 200 con {"correo": "<correo>", "rol": "<rol>", "dicta_en_periodo_vigente": false} y la ruta 2 simulada que responde el mismo usuario con su alcance
    Cuando se escribe la contraseña de prueba en los dos campos y se pulsa "Activar cuenta"
    Entonces el Front pide la ruta 2 una sola vez y después de la ruta 27
    Y fija el usuario de la ruta 2 y navega con reemplazo a la pantalla "<pantalla>"
    Y el botón Atrás no vuelve a P11

    # Cambio del 2026-12-19 (spec 025). La llegada del PROFESOR es P13 desde la entrega 1 (FR-291), y la de toda cuenta COORDINADOR desde
    # la entrega 2 (FR-353 y AD-491). La columna decía «Mis secciones» y «Avance».
    Ejemplos:
      | correo                         | rol          | pantalla          |
      | docente410@example.invalid     | PROFESOR     | Mi siguiente paso |
      | coordinacion@example.invalid   | COORDINADOR  | Mi siguiente paso |

  @spec018 @corte1 @US-163 @SC-041 @delegado_a_vitest
  Escenario: Si la ruta 2 falla después de activar, el Front usa el usuario de la ruta 27
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Dado la pantalla P11 con el enlace vigente, la ruta 27 simulada que responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"} y la ruta 2 simulada con un error de red
    Dado la pantalla P11 con el enlace vigente, la ruta 27 simulada que responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true} y la ruta 2 simulada con un error de red
    Cuando se escribe la contraseña de prueba en los dos campos y se pulsa "Activar cuenta"
    Entonces el Front fija el usuario de la ruta 27 y navega con reemplazo a la pantalla "Mis secciones"
    Y la pantalla no muestra ningún mensaje de error
