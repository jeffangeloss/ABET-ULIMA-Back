# language: es
#
# Escenarios de aceptación de US-195 de la spec 019-precarga-visual (épica EP-19). Mientras P2 «Mis secciones» espera la
# ruta 4, ocupa su lugar un esqueleto con la forma de sus tarjetas en lugar del recuadro naranja «Cargando secciones»
# (opción 3). La historia es la candidata C-194 y fija el contrato del componente Esqueleto (revision-historias.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Enmienda del 2026-12-10 (revisión de la spec 019). En la línea siguiente, aria-busy="true" va en el contenedor de las
#   cajas y no en la raíz. Las cajas fuera de una tarjeta son linea y no papel, y con forced-colors toman GrayText.
# - "El esqueleto" es src/componentes/Esqueleto.tsx, con data-componente="esqueleto", role="status", aria-busy="true", su
#   texto de espera en sr-only y sus cajas dentro de un contenedor aria-hidden. Las cajas son papel sobre la superficie de la
#   tarjeta y laten solo con motion-safe:animate-pulse.
# - "Espera" es src/componentes/Espera.tsx, con data-componente="espera" y su indicador [data-indicador], que sigue en P4,
#   en P8 a P10 y en P11.
# - El alto reservado y la ausencia de desborde a 375 y 1100 px no se miden en jsdom y los mide el humo con Playwright de
#   las tareas (T142).
# - Los escenarios los prueba Vitest en el Front (@delegado_a_vitest) con la API simulada.

Característica: P2 espera con un esqueleto de sus tarjetas
  Como profesor o coordinación que abre P2, quiero ver la forma de las tarjetas de mis secciones mientras llegan los datos,
  en lugar del recuadro naranja «Cargando secciones», para que la pantalla no salte cuando llegan.

  @spec019 @corte1 @US-195 @SC-061 @delegado_a_vitest
  Escenario: P2 del profesor espera con tarjetas que reservan el camino
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y la ruta 4 sostenida
    Cuando el profesor abre P2
    Entonces P2 muestra el esqueleto con dos tarjetas de sección
    Y cada tarjeta reserva el camino de la sección y la línea de lo que falta
    Y P2 no muestra ningún elemento con data-componente="espera"

  @spec019 @corte1 @US-195 @SC-061 @delegado_a_vitest
  Escenario: P2 de la coordinación espera con tarjetas simples
    Dado una sesión de "coordinacion@example.invalid" con rol "COORDINADOR"
    Y la ruta 4 sostenida
    Cuando abre P2
    Entonces P2 muestra el esqueleto con dos tarjetas de sección sin camino
    Y P2 no muestra ningún elemento con data-componente="espera"

  @spec019 @corte1 @US-195 @SC-061 @delegado_a_vitest
  Escenario: El lector de pantalla oye «Cargando secciones»
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y la ruta 4 sostenida
    Cuando el profesor abre P2
    Entonces hay una sola región con role="status" y aria-busy="true"
    Y su texto para el lector de pantalla es «Cargando secciones»
    Y las cajas del esqueleto quedan dentro de un contenedor con aria-hidden="true"
    # Enmienda del 2026-12-10 (revisión de la spec 019, AD-269 enmendado). aria-busy="true" va en el contenedor aria-hidden
    # de las cajas y no en la región con role="status", porque un lector que respeta aria-busy podría no anunciar nunca el
    # texto de espera. El primer paso se lee como «hay una sola región con role="status", sin aria-busy, y aria-busy="true"
    # está en el contenedor de las cajas». El título y los pasos no cambian.

  @spec019 @corte1 @US-195 @SC-061 @delegado_a_vitest
  Escenario: Con movimiento reducido el esqueleto no late
    Dado que el navegador pide prefers-reduced-motion
    Y una sesión de "docente410@example.invalid" con rol "PROFESOR" con la ruta 4 sostenida
    Cuando el profesor abre P2
    Entonces toda clase de animación del esqueleto lleva el prefijo motion-safe
    Y la única clase de animación es motion-safe:animate-pulse

  @spec019 @corte1 @US-195 @SC-061 @delegado_a_vitest
  Escenario: El esqueleto usa solo las clases y los colores del sistema visual
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR" con la ruta 4 sostenida
    Cuando el profesor abre P2
    Entonces las cajas usan bg-papel sobre la superficie de la tarjeta
    Y el esqueleto no usa sombras, colores ni tokens que no estén en src/index.css

  @spec019 @corte1 @US-195 @SC-061 @delegado_a_vitest
  Escenario: Al llegar los datos no queda ninguna región de espera
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR" con la ruta 4 sostenida
    Y P2 con el esqueleto
    Cuando la ruta 4 responde la sección 410
    Entonces P2 dibuja la tarjeta de la sección 410
    Y P2 no muestra el esqueleto ni ninguna región con aria-busy="true"

  @spec019 @corte1 @US-195 @SC-061 @delegado_a_vitest
  Esquema del escenario: Las pantallas que no son listas siguen con Espera
    Dado la cuenta "<cuenta>" con rol "<rol>"
    Y la ruta de <pantalla> sostenida
    Cuando se abre <pantalla>
    Entonces <pantalla> muestra el componente Espera con «<texto>»
    Y <pantalla> no muestra el esqueleto

    Ejemplos:
      | pantalla               | texto                           | cuenta                       | rol         |
      | P4                     | Cargando la constancia          | docente410@example.invalid   | PROFESOR    |
      | P8                     | Cargando el tablero del curso…  | coordinacion@example.invalid | COORDINADOR |
      | P11                    | Comprobando el enlace           | docente410@example.invalid   | PROFESOR    |

# Pruebas: tests/spec019/esqueleto_p2.test.tsx
