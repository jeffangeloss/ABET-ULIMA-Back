# language: es
#
# Escenarios de aceptación de US-170 de la spec 018-activacion-por-enlace (épica EP-18). Jefferson reenvía un enlace
# vencido o perdido volviendo a correr generar_enlaces.py con ese correo. La corrida anula el pendiente de la cuenta y
# crea uno nuevo en la misma transacción, de modo que la base nunca tiene dos enlaces pendientes (J-124).
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - Las corridas usan --local contra la copia desechable y escriben en una carpeta temporal, RAIZ_DE_SALIDA.
# - "Pendiente" es un enlace sin usado_en y sin anulado_en, aunque haya vencido, y la base lo limita a uno por cuenta.
# - T1 es el token del enlace anterior y T2 el del enlace nuevo, que se lee del archivo de la corrida.
# - Horas relativas a la hora de la base. Cada fila que fija usado_en fija también creado_en.
# - Cambio del 2026-12-09, tras la revisión de otro proveedor. El escenario «Quien activa mientras corre el reenvío tampoco
#   recibe un enlace sin --incluir-con-clave» nace de un hallazgo de Copilot. Una activación que terminaba entre la
#   comprobación de la contraseña y la anulación de los pendientes dejaba un enlace nuevo en una cuenta con contraseña.
#   La conexión A ejecuta acceso.activar_cuenta y retiene la fila de T1 hasta que la corrida espera ese bloqueo.

Característica: Jefferson reenvía un enlace vencido o perdido
  Como administrador técnico, quiero volver a correr la herramienta con el correo de quien no activó su cuenta para que el
  enlace anterior deje de servir y reciba uno nuevo, para no dejar a nadie con dos enlaces vivos.

  Antecedentes:
    Dado la copia desechable de la base con V1_18 aplicada
    Y la cuenta activa "docente410@example.invalid" con rol PROFESOR y sin fila en acceso.credencial

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Reenviar un enlace vencido anula el anterior y deja uno solo pendiente
    Dado un enlace pendiente de "docente410@example.invalid" con el token T1, creado hace 8 días y vencido hace 1 día
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces el enlace anterior queda con anulado_en distinto de nulo
    Y existe una fila nueva con usado_en nulo, anulado_en nulo y expira_en posterior a la hora de la base
    Y la cuenta tiene 1 enlace pendiente

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Reenviar un enlace vigente que se perdió también anula el anterior
    Dado un enlace pendiente de "docente410@example.invalid" con el token T1, creado hace 1 día, que vence en 6 días
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces el enlace anterior queda con anulado_en distinto de nulo
    Y la cuenta tiene 1 enlace pendiente

  @spec018 @corte1 @US-170 @SC-048
  Escenario: El enlace anterior deja de servir y el nuevo sirve
    Dado un enlace pendiente de "docente410@example.invalid" con el token T1, creado hace 1 día, que vence en 6 días
    Y Jefferson corrió "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Cuando se envía POST /api/activacion/consulta con T1 y con T2
    Entonces la consulta con T1 responde 410 con el mensaje "ENLACE_NO_SIRVE"
    Y la consulta con T2 responde 200 con {"correo": "docente410@example.invalid"}

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Anular el enlace anterior no toca la credencial ni las sesiones
    Dado la cuenta "docente410@example.invalid" con una sesión vigente
    Y un enlace pendiente de esa cuenta con el token T1
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces acceso.credencial sigue sin fila de esa cuenta
    Y la sesión vigente sigue abierta

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Dos corridas seguidas dejan un solo enlace pendiente
    Cuando Jefferson corre dos veces "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la cuenta tiene 2 filas de enlace, la primera con anulado_en distinto de nulo y la segunda pendiente
    Y la primera dirección ya no sirve y la segunda sí

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Quien ya activó no recibe un enlace de reenvío sin --incluir-con-clave
    Dado un enlace de "docente410@example.invalid" creado hace 2 días y usado hace 1 día, con su credencial
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la salida termina con el código 1
    Y el error comienza con "ENLACES_CON_CLAVE"
    Y el enlace usado conserva usado_en y no recibe anulado_en

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Quien activa mientras corre el reenvío tampoco recibe un enlace sin --incluir-con-clave
    Dado un enlace pendiente de "docente410@example.invalid" con el token T1
    Y la conexión A con la transacción abierta después de ejecutar acceso.activar_cuenta con T1 y HC1, sin confirmar
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA" y A confirma mientras la corrida espera el enlace de T1
    Entonces la salida termina con el código 1
    Y el error comienza con "ENLACES_CON_CLAVE"
    Y el enlace usado conserva usado_en y no recibe anulado_en
    Y no se crea ningún archivo

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Si un correo de la lista se rechaza ningún enlace anterior se anula
    Dado un enlace pendiente de "docente410@example.invalid" con el token T1
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid,desconocido@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la salida termina con el código 1
    Y el enlace de T1 sigue pendiente con anulado_en nulo
    Y no se crea ningún archivo

  @spec018 @corte1 @US-170 @SC-048
  Escenario: La corrida en seco no anula el enlace pendiente
    Dado un enlace pendiente de "docente410@example.invalid" con el token T1
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid"
    Entonces el enlace de T1 sigue pendiente con anulado_en nulo
    Y la salida contiene la línea "docente410@example.invalid ENLACE_PENDIENTE"

  @spec018 @corte1 @US-170 @SC-048
  Escenario: Un error a medias deshace la anulación y el enlace anterior sigue pendiente
    Dado un enlace pendiente de "docente410@example.invalid" con el token T1
    Y la herramienta con un error forzado después de anular el pendiente y antes de insertar el nuevo
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la transacción se deshace y el enlace de T1 sigue pendiente con anulado_en nulo
