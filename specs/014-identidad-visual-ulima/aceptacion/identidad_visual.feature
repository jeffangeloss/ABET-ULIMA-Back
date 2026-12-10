# language: es
#
# Escenarios de aceptación de US-119, US-121 y US-122 de la spec 014-identidad-visual-ulima (épica EP-14, propuesta).
# Las pantallas toman la paleta y la tipografía de la Universidad de Lima con contraste AA (US-119), los botones, los
# campos y los mensajes toman su forma (US-121) y las tablas y los gráficos conservan su significado (US-122).
#
# Cambio del 2026-12-09, spec 011. P8 «Resumen del curso» pasa a replicar «Resumen Curso» del tablero de Stefanny
# Montaño con el estilo de Power BI (design-system/abet-ulima/pages/tableros.md del Front), sin la barra de dos tramos ni
# la tabla de la spec 009. Queda retirado el escenario «La línea de la meta se ve sobre cualquier tramo de la barra de
# P8», porque esa barra ya no existe. «Las cabeceras de las tablas van en mayúsculas de 12 px y su nombre no cambia» pasa
# a la tabla de P4, porque la del tablero lleva el estilo de Power BI, y «Los colores de los gráficos conservan su
# significado» lee solo COLORES de P6, porque TRAMOS de P8 ya no existe. «Mensajes, espera y tarjetas de estado llevan un
# borde completo y no una barra lateral» admite una sola excepción, el borde izquierdo de 3 px en tinta de la tabla del
# tablero, que marca sin depender del color las celdas debajo de la meta y del tramo bajo (WCAG 1.4.1) y no es la barra
# de estado de un mensaje.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - AA es el nivel de conformidad de las pautas de accesibilidad para el contenido web (Web Content Accessibility
#   Guidelines, WCAG) 2.2 que pide 4,5 a 1 en el texto normal y 3 a 1 en los componentes y gráficos.
# - Los tokens son los valores literales del bloque @theme de src/index.css del Front (FR-017 de la spec 008).
# - «marca» es el naranja #FF5117 de la universidad, que solo decora (J-89). «institucional» es el naranja #C93C0C
#   del botón principal, con texto blanco.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front, y los que llevan @playwright los prueba
#   Playwright 1.64.1 en e2e/ del Front, con la API simulada.

Característica: Paleta, tipografía, controles y datos con la identidad de la universidad
  Como profesor o coordinación que entra al sistema de medición de la universidad, quiero reconocer los colores, la
  letra y los controles de la Universidad de Lima sin perder contraste ni el significado de los datos, para confiar en
  que el sistema es de la universidad y leer cada pantalla sin esfuerzo.

  @spec014 @corte1 @US-119 @delegado_a_vitest
  Escenario: Los colores de la universidad cumplen el contraste AA en cada par que usan las pantallas
    Dado los tokens de src/index.css con papel #F4F4F4, superficie #FFFFFF, tinta #1D1D1B e institucional #C93C0C
    Cuando una prueba calcula la razón de contraste de cada par de paresDeTexto y de paresDeComponente
    Entonces cada par de texto tiene al menos 4,5 a 1
    Y el texto blanco del botón principal sobre #C93C0C tiene al menos 4,5 a 1
    Y cada borde, anillo de foco y marca tiene al menos 3 a 1 contra su fondo

  @spec014 @corte1 @US-119 @delegado_a_vitest
  Escenario: El naranja de la marca solo decora sobre blanco
    Dado el token marca #FF5117
    Cuando una prueba recorre las clases de src/
    Entonces ninguna clase pone texto en el color marca
    Y marca aparece en paresDeComponente solo contra superficie
    Pero no aparece contra papel, donde da 2,96 a 1

  @spec014 @corte1 @US-119 @delegado_a_vitest
  Escenario: Ningún par de color que usan las pantallas queda fuera de la lista revisada
    Dado las clases de texto y de fondo que comparte cada elemento de src/
    Cuando una prueba arma sus pares
    Entonces cada par está en paresDeTexto o en paresDeComponente
    Y ningún elemento pone texto institucional sobre pendiente-fondo, donde da 4,34 a 1

  @spec014 @corte1 @US-119 @delegado_a_vitest
  Escenario: La letra DIN sale de las fuentes del sistema sin descargar nada
    Dado src/index.css y la carpeta dist del Front después de npm run build
    Cuando una prueba lee las fuentes del bloque @theme y los archivos generados
    Entonces --font-sans y --font-titulo empiezan por "DIN Next LT Pro" y siguen con Bahnschrift
    Y solo --font-titulo nombra "DIN Alternate"
    Y ningún archivo declara una regla de fuentes ni trae un archivo .woff, .woff2, .ttf u .otf
    Y package.json no suma dependencias

  @spec014 @corte1 @US-119 @delegado_a_vitest
  Escenario: El anillo de foco se ve junto al botón naranja
    Dado el anillo de foco #1A5FD0, que dibuja la clase boton a 2 px del control
    Cuando una prueba calcula su contraste contra el papel y contra la superficie
    Entonces tiene al menos 3 a 1 contra los dos fondos
    Y la clase boton conserva outline-offset-2

  @spec014 @corte1 @US-121 @delegado_a_vitest
  Escenario: El botón principal es naranja y el secundario blanco, los dos en minúscula normal
    Dado las clases boton y botonSecundario de src/componentes/estilos.ts
    Cuando una prueba las lee
    Entonces boton usa el fondo institucional, el texto sobre-institucional y la negrita
    Y botonSecundario usa el fondo superficie, el borde tinta y el texto tinta
    Pero ninguna de las dos pone el texto en mayúsculas

  # Cambio del 2026-12-10 (spec 021, J-161). La franja de ComoVaSuSeccion sale y su texto pasa a la leyenda de la tabla. El título
  # del escenario no cambia. Su paso decía «Dado Mensaje, Espera, la franja de ComoVaSuSeccion y las tarjetas de estado de P4 y P5».
  @spec014 @corte1 @US-121 @delegado_a_vitest
  Escenario: Mensajes, espera y tarjetas de estado llevan un borde completo y no una barra lateral
    Dado Mensaje, Espera y las tarjetas de estado de P4 y P5
    Cuando una prueba lee sus clases
    Entonces cada uno lleva un borde completo del color de su tono
    Y ninguna clase de src/componentes ni de src/pantallas pone un borde de color en un solo lado, salvo TablaDelTablero
    Y TablaDelTablero solo pone el borde izquierdo de 3 px en tinta, que marca las celdas debajo de la meta y del tramo bajo

  @spec014 @corte1 @US-121 @delegado_a_vitest
  Escenario: Los campos conservan la etiqueta, el orden y el error de hoy
    Dado una sesión de "docente701@example.invalid" con rol "PROFESOR"
    Cuando abre P3 y elige un archivo que no es .xls
    Entonces el campo del periodo y el del archivo conservan su etiqueta y su orden
    Y el campo usa el borde borde-campo, que tiene al menos 3 a 1 contra la superficie
    Y el error se muestra con el mismo texto y el rol "alert"

  @spec014 @corte1 @US-122 @playwright
  Escenario: Las cabeceras de las tablas van en mayúsculas de 12 px y su nombre no cambia
    Dado una sesión de "docente701@example.invalid" con rol "PROFESOR" en P4
    Cuando Playwright lee el estilo calculado de cada th de thead
    Entonces text-transform es uppercase y el tamaño es 12 px
    Y getByRole("columnheader", { name: "Estado", exact: true }) encuentra su cabecera
    Pero los th de fila del cuerpo de la tabla no van en mayúsculas

  @spec014 @corte1 @US-122 @delegado_a_vitest
  Escenario: Los colores de los gráficos conservan su significado
    Dado COLORES de src/pantallas/MisLogros.tsx
    Cuando una prueba los lee
    Entonces el verde "en la meta" sigue en #047857 y el ámbar "debajo" sigue en #B45309
    Y los niveles de P6 conservan sus azules
    Y el fondo de las barras es #E6E6E6, con al menos 3 a 1 contra el verde, el ámbar y la meta
