# language: es
#
# Escenarios de aceptación de US-165 de la spec 018-activacion-por-enlace (épica EP-18). Un enlace de una cuenta que ya
# tiene contraseña la reemplaza y cierra sus sesiones abiertas. Es la única vía para sacar de circulación las contraseñas
# que Jefferson asignó. La contraseña vieja sigue valiendo hasta que alguien use el enlace (D-84, J-123).
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - HC0 es la credencial anterior de "docente410@example.invalid", creada con "Clave-Vieja-2026!". T1 es su token vigente.
# - "La contraseña nueva" es "Frase-larga-de-ejemplo-2026".
# - Horas relativas a la hora de la base. Cada fila que fija usado_en fija también creado_en.
# - Cambio del 2026-12-09, en la implementación. La sesión de los Antecedentes se abre hace 1 hora y no hace 1 día,
#   porque ck_sesion_vigencia limita la vida de una sesión a 12 horas y una de hace 1 día ya no sería vigente.

Característica: El enlace reemplaza la contraseña que la persona ya tenía
  Como profesor que ya entra con una contraseña asignada por Jefferson, quiero que mi enlace me deje escribir una propia,
  para dejar de depender de la que no elegí y para que la anterior deje de servir.

  Antecedentes:
    Dado la cuenta activa "docente410@example.invalid" con rol PROFESOR y una credencial cuyo actualizado_en es de hace 8 días
    Y la contraseña "Clave-Vieja-2026!" de esa cuenta
    Y una sesión vigente de esa cuenta abierta hace 1 hora
    Y un enlace pendiente de esa cuenta con el token T1, creado hace 1 hora, que vence en 7 días

  @spec018 @corte1 @US-165 @SC-043
  Escenario: El enlace reemplaza la contraseña y cierra las sesiones anteriores
    Cuando se envía POST /api/activacion con T1 y la contraseña nueva
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}
    Y acceso.credencial tiene 1 fila de ese usuario con un hash_clave distinto de HC0 y actualizado_en de hace menos de un minuto
    Y la sesión anterior queda con expira_en menor o igual que la hora de la base
    Y existe 1 sesión nueva vigente de ese usuario

  @spec018 @corte1 @US-165 @SC-043
  Escenario: La contraseña vieja deja de servir y la nueva sirve
    Dado el reemplazo anterior terminado y la sesión cerrada con DELETE /api/sesion
    Cuando envía POST /api/sesion con "docente410@example.invalid" y "Clave-Vieja-2026!"
    Entonces la API responde 401 con {"detail": "Correo o contraseña incorrectos."}
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Y con la contraseña nueva responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Y con la contraseña nueva responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Y con la contraseña nueva responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}

  @spec018 @corte1 @US-165 @SC-043
  Escenario: Mientras nadie use el enlace la contraseña vieja sigue sirviendo
    Cuando envía POST /api/sesion con "docente410@example.invalid" y "Clave-Vieja-2026!"
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true}
    Entonces la API responde 200 con {"correo": "docente410@example.invalid", "rol": "PROFESOR", "dicta_en_periodo_vigente": true, "coordina_en_periodo_vigente": []}
    Y el enlace de T1 sigue con usado_en nulo
    Y la credencial conserva HC0

  @spec018 @corte1 @US-165 @SC-043
  Escenario: Un enlace vencido no cambia la contraseña vieja
    Dado el enlace de T1 creado hace 8 días y vencido hace 1 día
    Cuando se envía POST /api/activacion con T1 y la contraseña nueva
    Entonces la API responde 410 con el mensaje "ENLACE_NO_SIRVE"
    Y la credencial conserva HC0
    Y la sesión vigente sigue abierta

  @spec018 @corte1 @US-165 @SC-043
  Escenario: Un enlace no toca la contraseña ni las sesiones de otra cuenta
    Dado la cuenta activa "docente411@example.invalid" con una credencial HC9 y una sesión vigente
    Cuando se envía POST /api/activacion con T1 y la contraseña nueva
    Entonces la credencial de "docente411@example.invalid" sigue siendo HC9
    Y la sesión de "docente411@example.invalid" sigue vigente

  @spec018 @corte1 @US-165 @SC-043
  Escenario: La respuesta no revela si la cuenta ya tenía contraseña
    Dado la cuenta activa "docente411@example.invalid" con rol PROFESOR y sin fila en acceso.credencial
    Y un enlace pendiente de esa cuenta con el token T2
    Cuando se activa con T1 y con T2, las dos con la contraseña nueva
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces las dos respuestas son 200 con el mismo conjunto de claves {"correo", "rol"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces las dos respuestas son 200 con el mismo conjunto de claves ["correo", "rol", "dicta_en_periodo_vigente"]
    Entonces las dos respuestas son 200 con el mismo conjunto de claves ["correo", "rol", "dicta_en_periodo_vigente", "coordina_en_periodo_vigente"]
    Y las dos fijan las mismas cookies con los mismos atributos

  @spec018 @corte1 @US-165 @SC-043
  Escenario: La cuenta COORDINADOR con contraseña asignada también la reemplaza
    Dado la cuenta activa "coordinacion@example.invalid" con rol COORDINADOR, una credencial y una sesión vigente
    Y un enlace pendiente de esa cuenta con el token T3
    Cuando se envía POST /api/activacion con T3 y la contraseña nueva
    # Cambio del 2026-12-14 (llegada de quien dicta).
    # Entonces la API responde 200 con {"correo": "coordinacion@example.invalid", "rol": "COORDINADOR"}
    # Cambio del 2026-12-17 (spec 025, cursos que coordina, FR-276).
    # Entonces la API responde 200 con {"correo": "coordinacion@example.invalid", "rol": "COORDINADOR", "dicta_en_periodo_vigente": false}
    Entonces la API responde 200 con {"correo": "coordinacion@example.invalid", "rol": "COORDINADOR", "dicta_en_periodo_vigente": false, "coordina_en_periodo_vigente": []}
    Y la sesión anterior de esa cuenta queda vencida

  @spec018 @corte1 @US-165 @SC-043 @delegado_a_vitest
  Escenario: La pantalla es la misma con o sin contraseña anterior
    Dado la ruta 26 simulada que responde 200 con {"correo": "docente410@example.invalid"}
    Cuando se abre "#/activar/T1"
    Entonces el título, los rótulos y el botón son los de una cuenta sin contraseña
    Y la pantalla no dice que la cuenta ya tenía contraseña
