# language: es
#
# Escenarios de aceptación de US-174 de la spec 018-activacion-por-enlace (épica EP-18). Un humo con Playwright
# (e2e/humo_activacion.spec.ts del Front) recorre el enlace de punta a punta en local, con la API de scripts/api_local.sh
# --sin-https en el puerto 8000 y Vite en el 5173, nunca en el 8765 ni el 5183, y con la base desechable. Tras publicar,
# una comprobación sin claves revisa Production.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - La base desechable trae la 410 de 450002 del Back con "docente410@example.invalid" y la cuenta
#   "coordinacion@example.invalid" de COORDINADOR, sin credencial, y el humo genera sus enlaces con
#   "generar_enlaces.py --local --aplicar --salida" hacia una carpeta temporal.
# - El humo corre solo contra una dirección local y se detiene si la dirección base no es localhost, 127.0.0.1 o [::1].
# - "La comprobación sin claves" es herramientas_neon/comprobar_produccion_sin_claves.sh, que no usa ninguna credencial.

Característica: Un humo recorre el enlace de punta a punta en local
  Como administrador técnico, quiero un humo que genere un enlace de prueba, lo abra en el Front, active la cuenta, cierre
  la sesión e ingrese con la contraseña nueva, para publicar con evidencia de que el camino completo funciona.

  Antecedentes:
    Dado la API local de "scripts/api_local.sh --sin-https" en el puerto 8000 con la base desechable
    Y Vite en el puerto 5173 con el proxy hacia la API local

  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: El profesor abre su enlace, activa, entra y vuelve a ingresar
    Dado el enlace generado por "generar_enlaces.py --local" para "docente410@example.invalid"
    Cuando el humo abre la dirección del archivo en el navegador
    Entonces la dirección de la barra queda en "#/activar" y se ve el título "Activar cuenta" con el correo del profesor
    Y al escribir la contraseña de prueba en los dos campos y pulsar "Activar cuenta" se ve la pantalla "Mis secciones"
    Y al cerrar la sesión y escribir correo y contraseña en P1 se ve otra vez "Mis secciones"

  # Cambio del 2026-12-10 (spec 020, G2-030 y G4-017). El mensaje dice «responda al correo con el enlace». El título del escenario no cambia. Su paso decía,
  # hasta el 2026-12-09, «Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo que lo trajo para pedir uno nuevo.».
  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: El mismo enlace no sirve una segunda vez
    Dado que el humo activó la cuenta con su enlace
    Cuando el humo vuelve a abrir la misma dirección del archivo
    Entonces un Mensaje con role "alert" dice "Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo con el enlace para pedir uno nuevo."
    Y no hay campos de contraseña

  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: La cuenta COORDINADOR llega a su pantalla
    Dado el enlace generado por "generar_enlaces.py --local" para "coordinacion@example.invalid"
    Cuando el humo abre la dirección del archivo y activa con la contraseña de prueba
    Entonces se ve la pantalla "Avance" y no "Mis secciones"

  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: Quien ya tenía contraseña la reemplaza y la vieja deja de servir
    Dado "docente410@example.invalid" con la contraseña "Clave-Vieja-2026!" asignada con asignar_claves.py y una sesión abierta en el navegador
    Y el enlace generado con "--incluir-con-clave" para esa cuenta
    Cuando el humo abre la dirección del archivo y activa con la contraseña de prueba
    Entonces el navegador queda con la sesión de la cuenta y la sesión anterior ya no sirve
    Y el ingreso con "Clave-Vieja-2026!" responde "Correo o contraseña incorrectos." y el de la contraseña de prueba entra

  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: Con la sesión de otra cuenta abierta el enlace activa la cuenta que corresponde
    Dado la sesión abierta de "coordinacion@example.invalid" en el navegador
    Y el enlace generado para "docente410@example.invalid"
    Cuando el humo abre la dirección del archivo y activa con la contraseña de prueba
    Entonces el navegador queda con la sesión de "docente410@example.invalid" y se ve "Mis secciones"
    Y la sesión de "coordinacion@example.invalid" ya no sirve

  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: Ninguna petición lleva el token en su dirección y la barra lo pierde
    Dado el enlace generado para "docente410@example.invalid"
    Cuando el humo abre la dirección del archivo y se registran las peticiones de red
    Entonces ninguna petición tiene el token en su dirección ni en la cabecera Referer
    Y las rutas 26 y 27 llevan el token solo en el cuerpo
    Y al recargar la página se ve "Para activar su cuenta, abra otra vez el enlace desde su correo."

  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: Con un Back sin la ruta 26 el humo ve el error de red y no rompe el ingreso
    Dado un Back simulado que responde 404 a POST /api/activacion/consulta
    Cuando el humo abre una dirección "#/activar/" con un token cualquiera
    Entonces se ve "No se pudo comprobar el enlace. Intente de nuevo." con el botón "Intentar de nuevo"
    Y la pantalla de ingreso sigue funcionando

  @spec018 @corte1 @US-174 @SC-052 @playwright
  Escenario: El humo se niega a correr contra una dirección que no es local
    Cuando el humo arranca con la dirección base "https://abet-ulima-front.vercel.app"
    Entonces se detiene antes de abrir el navegador con un mensaje que dice que solo corre en local
    Y no usa los puertos 8765 ni 5183

  @spec018 @corte1 @US-174 @SC-052 @manual_windows
  Escenario: La comprobación sin claves de Production confirma las rutas y las cabeceras
    Dado el Back y el Front de la 0.7.0 publicados en Production
    Cuando Jefferson corre "herramientas_neon/comprobar_produccion_sin_claves.sh"
    Entonces POST /api/activacion/consulta con un token inventado responde 410 con "ENLACE_NO_SIRVE" y "Cache-Control" igual a "no-store"
    Y POST /api/activacion/consulta con un cuerpo vacío responde 422 con {"detail": "La petición no tiene la forma esperada."}
    Y el Front responde con "Referrer-Policy" igual a "no-referrer" y "Content-Security-Policy" igual a "frame-ancestors 'none'"
    Y la comprobación no usa ninguna credencial ni crea ningún enlace
