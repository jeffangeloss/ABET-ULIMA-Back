# language: es
#
# Escenarios de aceptación de US-196 de la spec 019-precarga-visual (épica EP-19). P5 «Cargas», P6 «Mis logros por SO» y P7
# «Avance» esperan su primera respuesta con el esqueleto de su propia forma, con el contrato de US-195 y su texto de espera
# de hoy para el lector de pantalla. La historia es la candidata C-195, con un Esquema por pantalla (revision-historias.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - "El esqueleto de <forma>" es src/componentes/Esqueleto.tsx con data-forma igual a p5, p6 o p7, con el contrato de
#   esqueleto_p2.feature (role="status", aria-busy="true", texto en sr-only y cajas aria-hidden). Enmienda del 2026-12-10
#   (revisión de la spec 019). aria-busy="true" va en el contenedor de las cajas, y el humo e2e/precarga.spec.ts mide a 375
#   y 1100 px que las tarjetas de P5 y P6 ocupan el lugar y el alto de las reales, y en P7 el resumen, el encabezado del
#   curso y la primera fila.
# - Los textos de espera son los de hoy. P5 dice «Cargando las cargas», P6 el de esperaDeLogros de src/servicios/rotulos.ts
#   según el rol y el alcance, y P7 «Cargando el avance del registro».
# - P7 tiene además un párrafo con role="status" del conteo (src/pantallas/Avance.tsx), que existe solo con el avance
#   cargado.
# - "coordinacion@example.invalid" tiene alcance CARRERA y "coordinacion.curso@example.invalid" alcance CURSO.
# - Los escenarios los prueba Vitest en el Front (@delegado_a_vitest) con la API simulada.

Característica: P5, P6 y P7 esperan con su propio esqueleto
  Como profesor o coordinación que abre P5, P6 o P7 por primera vez, quiero ver la forma de su contenido mientras llega,
  para que todas las pantallas de lista esperen igual que P2.

  @spec019 @corte2 @US-196 @SC-061 @delegado_a_vitest
  Esquema del escenario: P5 espera con tarjetas de carga por sección
    Dado una sesión de "<cuenta>" con rol "<rol>"
    Y la ruta 4 y la ruta 8 sostenidas
    Cuando la cuenta abre «Cargas»
    Entonces P5 muestra el esqueleto de p5 con una sección y sus tarjetas de carga
    Y el lector de pantalla oye «Cargando las cargas»
    Y P5 no muestra ningún elemento con data-componente="espera"

    Ejemplos:
      | cuenta                       | rol         |
      | docente410@example.invalid   | PROFESOR    |
      | coordinacion@example.invalid | COORDINADOR |

  @spec019 @corte2 @US-196 @SC-061 @delegado_a_vitest
  Esquema del escenario: P6 espera con tarjetas de SO y el texto de su rol
    Dado una sesión de "<cuenta>" con rol "<rol>"
    Y la ruta 12 sostenida
    Cuando la cuenta abre P6
    Entonces P6 muestra el esqueleto de p6 con la tarjeta de una sección y la de un SO
    Y el lector de pantalla oye «<texto>»
    Y P6 no muestra ningún elemento con data-componente="espera"

    Ejemplos:
      | cuenta                             | rol         | texto                               |
      | docente410@example.invalid         | PROFESOR    | Cargando sus logros…                |
      | coordinacion@example.invalid       | COORDINADOR | Cargando los logros de la carrera…  |
      | coordinacion.curso@example.invalid | COORDINADOR | Cargando los logros del curso…      |

  @spec019 @corte2 @US-196 @SC-061 @delegado_a_vitest
  Esquema del escenario: P7 espera con el resumen y las secciones por curso
    Dado una sesión de "<cuenta>" con rol "COORDINADOR"
    Y la ruta 17 sostenida
    Cuando la cuenta abre P7
    Entonces P7 muestra el esqueleto de p7 con la tarjeta del resumen y un curso con sus secciones
    Y el lector de pantalla oye «Cargando el avance del registro»
    Y P7 no muestra ningún elemento con data-componente="espera"

    Ejemplos:
      | cuenta                             |
      | coordinacion@example.invalid       |
      | coordinacion.curso@example.invalid |

  @spec019 @corte2 @US-196 @SC-061 @delegado_a_vitest
  Escenario: Al cargar P7 queda solo el status del conteo
    Dado una sesión de "coordinacion@example.invalid" con rol "COORDINADOR"
    Y P7 con el esqueleto mientras la ruta 17 no responde
    Cuando la ruta 17 responde el avance de la sección 410
    Entonces P7 no muestra el esqueleto
    Y el único elemento con role="status" es el párrafo del conteo
    # Enmienda del 2026-12-10 (revisión de la spec 019). Desde la spec 012 la ruta 17 trae el campo r17, y cada curso que
    # ofrece el .zip tiene además una región con role="status" vacía y oculta para «Preparando el .zip…» y el aviso del R-17
    # provisional, que ya existían antes de esta spec. El paso anterior se lee como «el único elemento con role="status" que
    # tiene texto propio de la pantalla es el párrafo del conteo, y las demás regiones son, por cada curso con .zip, la vacía
    # del .zip y el aviso provisional». La prueba las cuenta en lugar de descartarlas. El título no cambia.

  @spec019 @corte2 @US-196 @SC-061 @delegado_a_vitest
  Esquema del escenario: Con movimiento reducido ningún esqueleto late
    Dado que el navegador pide prefers-reduced-motion
    Y una sesión de "<cuenta>" con rol "<rol>" con la ruta de <pantalla> sostenida
    Cuando la cuenta abre <pantalla>
    Entonces toda clase de animación del esqueleto lleva el prefijo motion-safe

    Ejemplos:
      | pantalla | cuenta                       | rol         |
      | P5       | docente410@example.invalid   | PROFESOR    |
      | P6       | docente410@example.invalid   | PROFESOR    |
      | P7       | coordinacion@example.invalid | COORDINADOR |

# Pruebas: tests/spec019/esqueleto_p5_p6_p7.test.tsx
