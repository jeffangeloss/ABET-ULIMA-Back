# language: es
#
# Escenarios de aceptación de US-162 de la spec 018-activacion-por-enlace (épica EP-18). La pantalla P11 «Activar cuenta»
# (src/pantallas/ActivarCuenta.tsx) abre desde el fragmento #/activar/<token>, guarda el token solo en memoria, lo quita
# de la dirección antes de cualquier petición y comprueba el enlace con la ruta 26. Los escenarios los prueba Vitest en el
# Front con simularApi, y los de la dirección y el historial los prueba también el humo de Playwright (US-174).
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - T1 es un token vigente de "docente410@example.invalid" y el Front corre en "https://abet-ulima-front.vercel.app".
# - Mensaje es el componente de src/componentes con role="alert" para errores.
# - "Fuera del árbol de la sesión" significa que P11 se pinta antes de pedir la ruta 2 y sin el menú ni la pantalla de
#   llegada, aunque el navegador traiga una cookie abet_sesion de otra cuenta.
# - pantallaDeLlegada es la función de src/App.tsx que elige la pantalla de cada rol.

Característica: El profesor abre su enlace y ve la pantalla Activar cuenta
  Como profesor autorizado, quiero abrir mi enlace personal y ver mi cuenta lista para activar, sin que la dirección
  conserve el token, para que nadie más la use desde mi historial o mi pantalla.

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: El Front lee el token del fragmento y lo quita de la dirección antes de pedir nada
    Dado el Front en la dirección "https://abet-ulima-front.vercel.app/#/activar/T1"
    Cuando el módulo de src/App.tsx carga
    Entonces la dirección de la barra queda en "#/activar" con history.replaceState antes de la primera petición de red
    Y el token queda solo en memoria y no en localStorage, sessionStorage, cookies ni document.title

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: La consulta lleva el token solo en el cuerpo
    Dado el Front en la dirección "https://abet-ulima-front.vercel.app/#/activar/T1"
    Cuando la pantalla comprueba el enlace
    Entonces se envía POST /api/activacion/consulta con el cuerpo {"token": "T1"}
    Y ninguna petición de red tiene T1 en su dirección ni en su cabecera Referer
    Y no se pide la ruta 2 antes de mostrar la pantalla

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: Mientras comprueba el enlace la pantalla lo dice y no muestra campos
    Dado la ruta 26 simulada con una respuesta que tarda
    Cuando se abre "#/activar/T1"
    Entonces el título "Activar cuenta" es un h1 y el foco está en él
    Y se ve el estado "Comprobando el enlace"
    Y no hay campos de contraseña

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: Con un enlace vigente la pantalla muestra el correo y los dos campos
    Dado la ruta 26 simulada que responde 200 con {"correo": "docente410@example.invalid"}
    Cuando se abre "#/activar/T1"
    Entonces se ve el correo "docente410@example.invalid" como texto de solo lectura
    Y hay un campo "Contraseña nueva" y un campo "Repita la contraseña", los dos de tipo password
    Y hay un botón "Activar cuenta" habilitado
    Y el foco sigue en el h1 "Activar cuenta"

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: P11 se muestra aunque el navegador tenga la sesión de otra cuenta
    Dado la cookie "abet_sesion" de "docente411@example.invalid" en el navegador
    Y la ruta 26 simulada que responde 200 con {"correo": "docente410@example.invalid"}
    Cuando se abre "#/activar/T1"
    Entonces la pantalla muestra "Activar cuenta" con el correo "docente410@example.invalid"
    Y no se muestra el menú ni ninguna pantalla de "docente411@example.invalid"
    Y la ruta 2 no se pide mientras P11 está en pantalla

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: La dirección sin token dice cómo seguir
    Cuando se abre "#/activar" sin ningún token en memoria
    Entonces un Mensaje con role "alert" dice "Para activar su cuenta, abra otra vez el enlace desde su correo."
    Y hay un enlace "Ir a ingresar" que lleva a "#/ingreso"
    Y no se envía ninguna petición a las rutas 26 ni 27

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: Recargar la página después de leer el token no lo recupera
    Dado que la pantalla abrió "#/activar/T1" y dejó la dirección en "#/activar"
    Cuando la persona recarga la página
    Entonces la pantalla muestra "Para activar su cuenta, abra otra vez el enlace desde su correo."
    Y no se envía ninguna petición a las rutas 26 ni 27

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: El botón Atrás no vuelve a una dirección con el token
    Dado que la pantalla abrió "#/activar/T1" y dejó la dirección en "#/activar"
    Cuando la persona pulsa Atrás en el navegador
    Entonces la entrada del historial de esa página tiene la dirección "#/activar" y no contiene T1

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Esquema del escenario: Si no se puede comprobar el enlace la pantalla no dice que el enlace no sirve
    Dado la ruta 26 simulada que responde "<respuesta>"
    Cuando se abre "#/activar/T1"
    Entonces un Mensaje con role "alert" dice "No se pudo comprobar el enlace. Intente de nuevo."
    Y hay un botón "Intentar de nuevo"
    Y el texto "Este enlace ya no sirve" no aparece

    Ejemplos:
      | respuesta                          |
      | un error de red                    |
      | 404 por un Back sin la ruta 26     |
      | 500                                |

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: Intentar de nuevo repite la consulta con el token en memoria
    Dado la pantalla con el mensaje "No se pudo comprobar el enlace. Intente de nuevo."
    Y la ruta 26 simulada que ahora responde 200 con {"correo": "docente410@example.invalid"}
    Cuando se pulsa "Intentar de nuevo"
    Entonces se envía POST /api/activacion/consulta con el cuerpo {"token": "T1"}
    Y se ve el correo "docente410@example.invalid" y los campos de contraseña

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: Los campos se leen y se alcanzan con el teclado a 375 px
    Dado la pantalla con un enlace vigente a 375 px de ancho
    Cuando se recorre con la tecla Tab
    Entonces el orden de foco es "Contraseña nueva", "Repita la contraseña" y "Activar cuenta"
    Y cada campo tiene su rótulo visible
    Y la página no se desplaza en horizontal

  @spec018 @corte1 @US-162 @SC-040 @delegado_a_vitest
  Escenario: Las cabeceras de seguridad cubren toda ruta del Front
    Cuando se lee vercel.json del Front
    Entonces la sección de cabeceras para toda ruta incluye "Referrer-Policy" igual a "no-referrer"
    Y incluye "Content-Security-Policy" igual a "frame-ancestors 'none'"
    Y la reescritura de "/api/:path*" hacia el Back no cambia
