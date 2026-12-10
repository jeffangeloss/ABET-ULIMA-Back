# language: es
#
# Escenarios de aceptación de US-166 de la spec 018-activacion-por-enlace (épica EP-18). P1 Ingreso orienta a quien no
# tiene contraseña con un texto fijo de la pantalla, y la API sigue sin distinguir una cuenta sin contraseña de una
# desconocida (BR-ACCESO-04), con el mismo límite de intentos (BR-ACCESO-05).
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - El texto de P1 es el de D-85: «Si recibió un enlace para activar su cuenta, ábralo desde ese correo. Si no tiene
#   contraseña o la olvidó, escriba a la coordinación de su carrera, que pedirá un enlace nuevo.».
# - "La cuenta con enlace" es "docente410@example.invalid", sin fila en acceso.credencial y con un enlace pendiente.

Característica: P1 orienta a quien no tiene contraseña sin revelar cuentas
  Como profesor que todavía no activó su cuenta, quiero que el ingreso me diga cómo usar mi enlace o conseguir uno
  nuevo, para no quedarme sin entrada, sin que la pantalla ni la API revelen qué correos están autorizados.

  @spec018 @corte2 @US-166 @SC-044 @delegado_a_vitest
  Escenario: P1 menciona el enlace y a la coordinación
    Cuando se muestra P1 sin sesión
    Entonces el párrafo bajo el formulario dice "Si recibió un enlace para activar su cuenta, ábralo desde ese correo. Si no tiene contraseña o la olvidó, escriba a la coordinación de su carrera, que pedirá un enlace nuevo."
    Y el texto anterior "Si no tiene contraseña o la olvidó, escriba a la coordinación de su carrera." ya no aparece solo
    Y el párrafo no contiene ningún correo ni nombre de persona

  @spec018 @corte2 @US-166 @SC-044 @delegado_a_vitest
  Escenario: El párrafo nuevo no cambia los rótulos ni el orden de foco de P1
    Cuando se muestra P1 a 375 px de ancho
    Entonces el párrafo no provoca desborde horizontal
    # Cambio del 2026-12-10 (US-288 de la spec 014). Los rótulos son «Correo institucional» y «Contraseña», y el orden del
    # foco es el correo, la contraseña, «Mostrar» e «Ingresar».
    Y los campos de P1 conservan los rótulos y el orden de foco que fija US-288 de la spec 014

  @spec018 @corte2 @US-166 @SC-044
  Escenario: Una cuenta sin contraseña no se distingue de una desconocida
    Dado la cuenta activa "docente410@example.invalid" sin fila en acceso.credencial y con un enlace pendiente
    Cuando envía POST /api/sesion con ese correo y cualquier contraseña
    Y envía POST /api/sesion con "desconocido@example.invalid" y la misma contraseña
    Entonces las dos respuestas son 401 con {"detail": "Correo o contraseña incorrectos."}
    Y las dos son idénticas en cuerpo y en cabeceras
    Y acceso.intento_fallido gana 1 fila por cada una

  @spec018 @corte2 @US-166 @SC-044
  Escenario: Un enlace pendiente no abre sesión ni cambia el mensaje
    Dado la cuenta activa "docente410@example.invalid" sin fila en acceso.credencial y con un enlace pendiente de token T1
    Cuando envía POST /api/sesion con ese correo y T1 como contraseña
    Entonces la API responde 401 con {"detail": "Correo o contraseña incorrectos."}
    Y no fija ninguna cookie
    Y el enlace de T1 sigue con usado_en nulo

  @spec018 @corte2 @US-166 @SC-044
  Escenario: Un token ya usado tampoco entra por el ingreso
    Dado el enlace de T1 usado hace 1 día, creado hace 2 días, de una cuenta con su credencial
    Cuando envía POST /api/sesion con el correo de esa cuenta y T1 como contraseña
    Entonces la API responde 401 con {"detail": "Correo o contraseña incorrectos."}

  @spec018 @corte2 @US-166 @SC-044
  Escenario: El límite de cinco fallos del ingreso no cambia
    Dado 5 fallos de POST /api/sesion de "docente410@example.invalid" en los últimos 15 minutos
    Cuando se envía POST /api/sesion con "docente410@example.invalid" y una contraseña equivocada
    Entonces la respuesta es 429 con {"detail": "Demasiados intentos. Espere 15 minutos."}
    Y acceso.intento_fallido sigue con 5 filas de esa cuenta
