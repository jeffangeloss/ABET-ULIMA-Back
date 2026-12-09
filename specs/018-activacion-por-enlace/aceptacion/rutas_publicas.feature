# language: es
#
# Escenarios de aceptación de US-161 de la spec 018-activacion-por-enlace (épica EP-18). Las rutas 26
# (POST /api/activacion/consulta) y 27 (POST /api/activacion) son públicas, reciben el token solo en el cuerpo JSON y no
# dejan rastro de él.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - T1 es un token vigente de "docente410@example.invalid", T3 uno desconocido y "la contraseña de prueba" es
#   "Frase-larga-de-ejemplo-2026". HC1 es el hash Argon2id que calcula la ruta.
# - PUBLICAS es la lista de rutas sin sesión de tests/rutas_registradas.py. Pasa de cuatro a seis rutas con esta spec.
# - "El registro de la aplicación" es el que captura caplog en los pasos, con el formato de registrar_falla de
#   app/configuracion.py (evento, tipo, sqlstate y restricción, sin valores).

Característica: Las rutas de activación son públicas y no dejan rastro del token
  Como administrador técnico, quiero que las dos rutas de activación sean las únicas rutas nuevas sin sesión y que el
  token no viaje en la dirección ni quede en ninguna caché ni registro, para que un token no se filtre por los
  registros de Vercel, el historial del navegador o un registro de la aplicación.

  Antecedentes:
    Dado la cuenta activa "docente410@example.invalid" con rol PROFESOR y sin fila en acceso.credencial
    Y un enlace pendiente de esa cuenta con el token T1, creado hace 1 hora, que vence en 7 días

  @spec018 @corte1 @US-161 @SC-039
  Escenario: La lista pública tiene exactamente seis rutas
    Cuando se lee PUBLICAS en tests/rutas_registradas.py
    Entonces contiene "POST /api/sesion", "DELETE /api/sesion", "POST /api/sesion/codigo", "GET /api/openapi.json", "POST /api/activacion" y "POST /api/activacion/consulta"
    Y no contiene ninguna otra ruta

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Las rutas públicas de activación no piden sesión
    Cuando se envía cada ruta pública de activación sin cookie y con un cuerpo vacío
    Entonces ninguna responde 401
    Y las dos responden 422 con {"detail": "La petición no tiene la forma esperada."}

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Una ruta fuera de la lista exige sesión
    Dado una ruta registrada "GET /api/activacion/pendientes" que no está en PUBLICAS
    Cuando se envía sin la cookie abet_sesion
    Entonces responde 401 con {"detail": "La sesión venció. Ingrese otra vez."} y "Cache-Control" igual a "no-store"

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Una ruta de activación que no está en la lista y no pide sesión hace fallar la prueba
    Dado una ruta registrada "POST /api/activacion/reenviar" que no está en PUBLICAS y que no exige sesión
    Cuando corre la prueba que recorre las rutas registradas sin cookie
    Entonces la prueba falla con la ruta "POST /api/activacion/reenviar" y su código distinto de 401

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Ninguna ruta de activación declara parámetros de camino ni de consulta
    Cuando se recorren las operaciones de /api/openapi.json cuyo camino empieza con "/api/activacion"
    Entonces ninguna operación declara un parámetro de camino ni de consulta
    Y cada operación declara un cuerpo JSON con el campo "token" de a lo sumo 128 caracteres

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Un token en la consulta de la dirección no se lee
    Cuando se envía POST /api/activacion?token=T1 con el cuerpo {"contrasena": "Frase-larga-de-ejemplo-2026"}
    Entonces la respuesta es 422 con {"detail": "La petición no tiene la forma esperada."}
    Y el enlace de T1 sigue con usado_en nulo
    Y acceso.credencial no tiene fila de "docente410@example.invalid"

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Un campo de más en el cuerpo se rechaza sin repetirlo
    Cuando se envía POST /api/activacion con {"token": "T1", "contrasena": "Frase-larga-de-ejemplo-2026", "correo": "docente410@example.invalid"}
    Entonces la respuesta es 422 con {"detail": "La petición no tiene la forma esperada."}
    Y el cuerpo de la respuesta no contiene T1, la contraseña ni el correo

  @spec018 @corte1 @US-161 @SC-039
  Escenario: La consulta tampoco acepta un correo ni campos de más
    Cuando se envía POST /api/activacion/consulta con {"token": "T1", "correo": "docente410@example.invalid"}
    Entonces la respuesta es 422 con {"detail": "La petición no tiene la forma esperada."}

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Toda respuesta de las rutas 26 y 27 lleva Cache-Control no-store
    Cuando se envía POST /api/activacion/consulta con T1
    Y se envía POST /api/activacion/consulta con el token T3 desconocido
    Y se envía POST /api/activacion con T1 y la contraseña de prueba
    Y se envía POST /api/activacion con T1 otra vez
    Y se envía POST /api/activacion con un cuerpo sin token
    Entonces las cinco respuestas, con códigos 200, 410, 200, 410 y 422, llevan la cabecera "Cache-Control" igual a "no-store"

  @spec018 @corte1 @US-161 @SC-039
  Escenario: Ante un token desconocido ninguna ruta fija una cookie
    Cuando se envía POST /api/activacion con T3 y la contraseña de prueba
    Y se envía POST /api/activacion/consulta con T3
    Entonces ninguna respuesta trae la cabecera "Set-Cookie"

  @spec018 @corte1 @US-161 @SC-039
  Escenario: El registro de la aplicación no guarda el token, el hash ni la contraseña
    Dado el registro de la aplicación capturado por la prueba
    Cuando se envían POST /api/activacion con éxito, con un enlace usado y con un cuerpo mal formado, todos con T1 y la contraseña de prueba
    Y se fuerza una falla de la base con SQLSTATE 23514 y la restricción "ck_credencial_hash" en la ruta 27
    Entonces la respuesta de la falla es 500 con {"detail": "Ocurrió un error interno. Intente de nuevo."}
    Y ningún mensaje del registro contiene T1, su SHA-256, la contraseña, el hash HC1 ni el correo
    Y el mensaje de la falla es "evento=error_interno tipo=CheckViolation sqlstate=23514 restriccion=ck_credencial_hash" o su equivalente sin valores
