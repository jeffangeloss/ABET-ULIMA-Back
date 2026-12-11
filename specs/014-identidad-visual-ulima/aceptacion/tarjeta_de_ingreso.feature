# language: es
#
# Escenarios de aceptación de US-288 de la spec 014-identidad-visual-ulima, de la enmienda del 2026-12-10. Jefferson
# pide «cambia el login, por algo así» con una captura del ingreso de IQBF, y P1 pasa a una tarjeta centrada con el logo,
# la sigla y la frase del sistema, una franja naranja y el formulario, sin el encabezado común (FR-014 y J-177).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid. La contraseña de los
# escenarios es un texto de prueba que no pertenece a ninguna cuenta.
#
# Vocabulario de los pasos.
# - La sigla es «ABET» y la frase «Carga del R-17», que salen del nombre que tuvo el sistema hasta el 2026-12-11,
#   «ABET ULIMA, carga del R-17». Desde J-183 la cabecera de la sesión dice solo «ABET ULIMA».
# - «marca» es el naranja #FF5117 de la universidad, que solo decora (J-89).
# - El párrafo de D-85 es «Si recibió un enlace para activar su cuenta, ábralo desde ese correo. Si no tiene contraseña o
#   la olvidó, escriba a la coordinación de su carrera, que pedirá un enlace nuevo.» (US-166 de la spec 018).
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front, y los que llevan @playwright los prueba
#   Playwright en e2e/ del Front, con la API simulada.

Característica: P1 en una tarjeta centrada, como el ingreso de IQBF
  Como profesor o coordinación que entra al sistema, quiero un ingreso en una sola tarjeta con el logo de la
  universidad, el nombre del sistema y el formulario, como el de IQBF, para reconocer el sistema oficial y entrar sin
  distracciones.

  @spec014 @corte1 @US-288 @delegado_a_vitest
  Escenario: La tarjeta muestra el logo, la sigla, la frase y la franja
    Dado ninguna sesión abierta
    Cuando se abre P1
    Entonces la tarjeta muestra una imagen con el nombre "Universidad de Lima" y src "/logo-ulima.svg"
    Y a su lado la sigla "ABET", y debajo la frase "Carga del R-17"
    Y una franja marca separa la cabecera de la tarjeta del formulario, oculta para el lector de pantalla
    Y el título de nivel 1 "Ingreso" recibe el foco y está oculto a la vista
    Pero la imagen no es un enlace ni toma el foco

  # Cambio del 2026-12-11 (J-183). El nombre del sistema es «ABET ULIMA». El paso decía, hasta el 2026-12-10, el texto
  # «ABET ULIMA, carga del R-17». El título del escenario no cambia.
  @spec014 @corte1 @US-288 @delegado_a_vitest
  Escenario: P1 no muestra el encabezado común ni el borde de la página
    Dado ninguna sesión abierta
    Cuando se abre P1
    Entonces la página no tiene encabezado ni el texto "ABET ULIMA"
    Y la raíz de la página no lleva el borde marca
    Pero después de ingresar como "docente701@example.invalid", P2 muestra el encabezado común con el logo, el borde marca y "Salir"

  @spec014 @corte1 @US-288 @delegado_a_vitest
  Escenario: Los campos llevan su rótulo y el foco sigue el orden visual
    Dado ninguna sesión abierta
    Cuando se abre P1
    Entonces el campo de correo tiene el rótulo visible "Correo institucional" y el de contraseña el rótulo "Contraseña"
    Y el orden del foco es el correo, la contraseña, "Mostrar" e "Ingresar"
    Pero ningún campo usa un texto de ejemplo en lugar de su rótulo

  @spec014 @corte1 @US-288 @delegado_a_vitest
  Escenario: «Mostrar» deja ver la contraseña y «Ocultar» la vuelve a esconder
    Dado P1 con "clave-de-prueba-1" escrita en la contraseña
    Cuando se pulsa "Mostrar"
    Entonces el campo de contraseña pasa a texto y conserva "clave-de-prueba-1"
    Y el botón dice "Ocultar", con el nombre accesible "Ocultar contraseña"
    Cuando se pulsa "Ocultar"
    Entonces el campo vuelve a contraseña y el botón dice "Mostrar", con el nombre accesible "Mostrar contraseña"
    Pero ningún clic envía el formulario ni llama a la API

  @spec014 @corte1 @US-288 @delegado_a_vitest
  Escenario: Un ingreso fallido esconde otra vez la contraseña y conserva el correo
    Dado P1 con "docente701@example.invalid" en el correo y "clave-de-prueba-1" visible con "Mostrar"
    Cuando se pulsa "Ingresar" y la API responde 401 con "Correo o contraseña incorrectos."
    Entonces el mensaje aparece dentro de la tarjeta
    Y el correo conserva "docente701@example.invalid"
    Y la contraseña queda vacía, de tipo contraseña, y el botón dice "Mostrar"

  @spec014 @corte1 @US-288 @delegado_a_vitest
  Escenario: El aviso de la sesión vencida va dentro de la tarjeta
    Dado una sesión que venció con el texto "La sesión venció. Ingrese otra vez."
    Cuando se abre P1
    Entonces el aviso aparece dentro de la tarjeta, después de la franja y antes del campo de correo

  @spec014 @corte1 @US-288 @delegado_a_vitest
  Escenario: P1 no ofrece «¿Olvidó su contraseña?» ni ningún enlace
    Dado ninguna sesión abierta
    Cuando se abre P1
    Entonces la página no contiene el texto "¿Olvidó su contraseña?" ni ningún enlace
    Y el párrafo de D-85 va dentro de la tarjeta, después del formulario

  @spec014 @corte1 @US-288 @playwright
  Esquema del escenario: La tarjeta queda centrada y sin desborde
    Dado ninguna sesión abierta
    Cuando la ventana mide <ancho> por <alto> px y se abre P1
    Entonces la tarjeta mide como máximo 480 px de ancho y sus márgenes izquierdo y derecho difieren en 1 px o menos
    Y sus márgenes superior e inferior difieren en 1 px o menos
    Y el logo, la línea y la sigla caben en una sola fila
    Y la franja mide 4 px de alto, tiene el color #FF5117 y ocupa el ancho de la tarjeta
    Y los campos, "Mostrar" e "Ingresar" miden al menos 44 px de alto
    Pero la página no se desplaza de lado

    Ejemplos:
      | ancho | alto |
      | 375   | 812  |
      | 1280  | 800  |
