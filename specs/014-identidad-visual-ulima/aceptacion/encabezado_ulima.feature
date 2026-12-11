# language: es
#
# Escenarios de aceptación de US-120 de la spec 014-identidad-visual-ulima (épica EP-14, propuesta). El encabezado
# blanco de ancho completo muestra el logo oficial de la Universidad de Lima, el nombre del sistema, la cuenta y el
# menú con la pantalla actual subrayada en naranja, y una franja naranja decora el borde de la página.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - El logo es una copia saneada de https://www.ulima.edu.pe/themes/custom/ulima/logo.svg, descargada con el permiso
#   de Jefferson del 2026-12-05 y servida desde el mismo origen del Front (J-90). Su uso en develop espera a D-71.
# - «marca» es el naranja #FF5117 de la universidad, que solo decora (J-89).
# - El orden del foco empieza en «Salir» y sigue con el menú (US-82 de la spec 008).
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front, y los que llevan @playwright los prueba
#   Playwright 1.64.1 en e2e/ del Front, con la API simulada.

Característica: Encabezado con el logo oficial de la universidad
  Como profesor o coordinación, quiero ver el logo de la Universidad de Lima y la pantalla en la que estoy en un
  encabezado como el del sitio de la universidad, para saber que uso el sistema oficial y no perderme en el menú.

  @spec014 @corte1 @US-120 @delegado_a_vitest
  Esquema del escenario: El encabezado muestra el logo oficial servido desde el mismo origen
    Dado <estado_de_la_sesion>
    Cuando se abre <pantalla>
    Entonces el encabezado muestra una imagen con el nombre "Universidad de Lima"
    Y su src es "/logo-ulima.svg", que no empieza por http
    Y la imagen declara su ancho y su alto
    Pero la imagen no es un enlace ni toma el foco

    # Cambio del 2026-12-10 (US-288). Ingreso ya no lleva el encabezado común, y su logo lo comprueba el primer
    # escenario de tarjeta_de_ingreso.feature.
    Ejemplos:
      | estado_de_la_sesion                                                   | pantalla |
      | una sesión de "docente701@example.invalid" con rol "PROFESOR"          | P2       |
      | una sesión de "coordinador.quimica@example.invalid" con rol "COORDINADOR" | P8       |

  @spec014 @corte1 @US-120 @delegado_a_vitest
  Escenario: El logo es un SVG saneado y sin código
    Dado el archivo public/logo-ulima.svg del Front
    Cuando una prueba lo lee como texto
    Entonces no trae <script>, atributos on…=, href, url( ni <image>
    Y no trae metadatos de Inkscape ni de Sodipodi
    Y su raíz declara role="img" y aria-label="Universidad de Lima"
    Y pesa menos de 12 KB

  # Enmienda del 2026-12-11 (J-184). La pestaña lleva un ícono propio del sistema, que no es la estrella de la universidad.
  @spec014 @corte1 @US-120 @delegado_a_vitest
  Escenario: La pestaña muestra el ícono de barras con la meta servido desde el mismo origen
    Dado los archivos index.html y public/icono-abet.svg del Front
    Cuando una prueba los lee como texto
    Entonces index.html enlaza un solo ícono, con rel="icon", type="image/svg+xml" y href "/icono-abet.svg", que no empieza por http
    Y el ícono es un cuadrado #C93C0C con tres barras #FFFFFF que suben y una línea de la meta #1D1D1B
    Y la tercera barra cruza la línea de la meta y la segunda no llega a ella
    Y las barras y la línea llegan a 3 a 1 contra el cuadrado
    Pero el ícono no trae <script>, atributos on…=, href, url( ni <image>, ni la estrella ni el naranja #FF5117
    Y pesa menos de 1 KB

  @spec014 @corte1 @US-120 @playwright
  Escenario: La pantalla actual se subraya en naranja sobre el encabezado blanco
    Dado una sesión de "coordinador.quimica@example.invalid" con rol "COORDINADOR" en P8
    Cuando Playwright lee el estilo calculado del encabezado y del menú
    Entonces el encabezado tiene fondo #FFFFFF y ocupa todo el ancho de la página
    Y el botón del menú "Resumen del curso" lleva aria-current="page" y un subrayado de 3 px en #FF5117
    Y los botones del menú van en mayúsculas por CSS
    Y getByRole("button", { name: "Resumen del curso", exact: true }) encuentra el botón

  @spec014 @corte1 @US-120 @playwright
  Esquema del escenario: La franja naranja decora el borde de la página sin tapar el contenido
    Dado una sesión de "docente701@example.invalid" con rol "PROFESOR" en P2
    Cuando la ventana mide <ancho> px de ancho
    Entonces la página lleva un borde #FF5117 de <grosor> px en su lado <lado>
    Y el contenido principal empieza después de ese borde
    Y la página no se desplaza de lado

    Ejemplos:
      | ancho | grosor | lado      |
      | 375   | 4      | superior  |
      | 768   | 8      | izquierdo |
      | 1100  | 8      | izquierdo |

  @spec014 @corte1 @US-120 @playwright
  Escenario: El orden del foco empieza en «Salir» y no pasa por el logo ni la franja
    Dado una sesión de "docente701@example.invalid" con rol "PROFESOR" en P2
    Cuando se hace clic en el punto (1, 1) de la página y se pulsa Tab
    Entonces el foco llega primero a "Salir" y después al primer botón del menú
    Pero ni el logo ni la franja toman el foco
