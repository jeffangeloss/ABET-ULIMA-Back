# language: es
#
# Escenarios de aceptación de US-123 de la spec 014-identidad-visual-ulima (épica EP-14, propuesta). Cada pantalla de
# P1 a P8 toma la identidad de la Universidad de Lima sin cambiar sus rótulos, sus flujos, el orden del foco ni el uso
# a 375 px, y sin sumar movimiento.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Las mayúsculas son de CSS (text-transform), así que el texto del DOM y el nombre accesible no cambian (J-91).
# - P7 vive en src/pantallas/Avance.tsx, que esta spec no edita porque la rama feat/012-zip-r17-coordinacion lo cambia.
#   P7 toma la identidad por los tokens y por las clases compartidas.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front, y los que llevan @playwright los prueba
#   Playwright 1.64.1 en e2e/ del Front, con la API simulada.

Característica: Cada pantalla con la identidad de la universidad y sin cambios de uso
  Como profesor o coordinación que ya conoce el sistema, quiero que cada pantalla se vea como la universidad sin que
  cambie ningún texto, paso ni atajo de teclado, para seguir registrando como antes.

  # Cambio del 2026-12-10 (spec 020, N-01, J-158). El título de P6 dice «Student Outcome (SO)». El título del escenario no cambia.
  # Su fila decía, hasta el 2026-12-09, «Mis logros por SO».
  @spec014 @corte1 @US-123 @playwright
  Esquema del escenario: Cada pantalla toma la identidad de la universidad con su título intacto
    Dado <sesion>
    Cuando se abre <pantalla>
    Entonces el título de nivel 1 va en mayúsculas por CSS, en negrita y con la fuente de títulos
    Y getByRole("heading", { level: 1, name: "<titulo>", exact: true }) lo encuentra
    Y el fondo de la página es #F4F4F4

    Ejemplos:
      | pantalla | titulo                        | sesion                                                                    |
      | Ingreso  | Ingreso                       | ninguna sesión abierta                                                    |
      | P2       | Mis secciones                 | una sesión de "docente701@example.invalid" con rol "PROFESOR"             |
      | P3       | Subir export                  | una sesión de "docente701@example.invalid" con rol "PROFESOR"             |
      | P4       | Resultado de la carga         | una sesión de "docente701@example.invalid" con rol "PROFESOR"             |
      | P5       | Cargas                        | una sesión de "docente701@example.invalid" con rol "PROFESOR"             |
      | P6       | Mis logros por Student Outcome (SO) | una sesión de "docente701@example.invalid" con rol "PROFESOR"             |
      | P7       | Avance del registro del curso | una sesión de "coordinador.quimica@example.invalid" con rol "COORDINADOR" |
      | P8       | Resumen del curso             | una sesión de "coordinador.quimica@example.invalid" con rol "COORDINADOR" |

  @spec014 @corte1 @US-123 @delegado_a_vitest
  Escenario: Los rótulos y los textos fijados no cambian con la identidad de la universidad
    Dado las pruebas de Vitest de las specs 007, 008, 009 y 010 del Front
    Cuando corren después del cambio de la identidad
    Entonces pasan sin cambiar ningún texto esperado
    Y "Los rótulos fijados no cambian con el rediseño" de la spec 008 pasa sin cambios
    Y ningún archivo de src/ cambia un texto que muestra una pantalla

  @spec014 @corte1 @US-123 @playwright
  Escenario: A 375 px ninguna pantalla se desplaza de lado y cada control mide al menos 24 px
    Dado las pruebas de US-82 de e2e/visual.spec.ts del Front
    Cuando corren con la letra y el encabezado nuevos
    Entonces ninguna pantalla de P2 a P8 se desplaza de lado a 375 px
    Y cada control de P2, P6 y P8 mide al menos 24 px de alto y de ancho

  @spec014 @corte1 @US-123 @delegado_a_vitest
  Escenario: La identidad de la universidad no suma movimiento
    Dado las clases de src/ antes y después del cambio de la identidad
    Cuando una prueba busca clases de transición y de animación
    Entonces no aparece ninguna clase de animación nueva
    Y el bloque de prefers-reduced-motion de src/index.css se conserva

  @spec014 @corte1 @US-123 @playwright
  Escenario: Ningún correo se muestra en el cuerpo de P8, ni en minúsculas ni en mayúsculas
    Dado una sesión de "coordinador.quimica@example.invalid" con rol "COORDINADOR" en P8
    Cuando Playwright lee el texto visible del contenido principal
    Entonces ese texto no contiene "example.invalid" sin distinguir mayúsculas de minúsculas
    Y el correo de la cuenta solo aparece en el encabezado
