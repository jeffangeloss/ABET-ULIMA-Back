# language: es
#
# Escenarios de aceptación de US-345 de la spec 026-tablero-por-rol (épica EP-26, propuesta). El menú y la entrada al tablero según la
# cuenta, con `vistaDelTablero(usuario)` (AD-440).
# Spec: specs/026-tablero-por-rol/spec.md, FR-313.
#
# Este archivo usa solo datos inventados, correos del dominio reservado example.invalid y el periodo 2026-1. Los escenarios con
# @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El menú del tablero según la cuenta
  Como persona que usa el sistema, quiero que el menú me ofrezca solo las pantallas del tablero que me corresponden, con un nombre que
  diga qué voy a ver, para no abrir una pantalla vacía o ajena.

  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: El menú del profesor ofrece sus dos pantallas y no las competencias
    Dado profesor.701@example.invalid con la 999101/701 publicada en 2026-1
    Cuando profesor.701@example.invalid ingresa
    Entonces el menú ofrece «Resumen de mis secciones» e «Histórico de mis secciones»
    Y el menú no ofrece «Competencias por nivel del curso en el plan»

  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: Quien no es de la carrera lee que las competencias son de la coordinación de la carrera
    Dado profesor.701@example.invalid y coordinacion.quimica@example.invalid, que coordina el curso 999101
    Cuando cada una abre la dirección de las competencias
    Entonces cada una ve «Las competencias son de la coordinación de la carrera.»
    Y ninguna ve la pieza de barras de competencias

  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: La coordinación de la carrera ve las tres pantallas
    Dado coordinacion.industrial@example.invalid, que coordina la carrera Industrial
    Cuando coordinacion.industrial@example.invalid ingresa
    Entonces el menú ofrece tres pantallas
    Y la tercera es «Competencias por nivel del curso en el plan»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, AD-453 y R26-060). El menú de la coordinación de la carrera decía «Resumen del
  # curso» e «Histórico por profesor», los rótulos de la coordinación del curso, mientras la página se titulaba «Resumen de la carrera» e
  # «Histórico por curso». Ahora el botón dice lo mismo que el título sin curso elegido, y la coordinación del curso conserva los suyos.
  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: El menú de la coordinación de la carrera lleva los rótulos de la carrera
    Dado coordinacion.industrial@example.invalid, que coordina la carrera Industrial
    Cuando coordinacion.industrial@example.invalid ingresa
    Entonces el menú ofrece «Resumen de la carrera» e «Histórico por curso»
    Y el menú no ofrece «Resumen del curso» ni «Histórico por profesor»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, AD-453 y R26-061). El título mientras la pantalla carga o falla era siempre
  # «Resumen del curso» e «Histórico por profesor» para la carrera, con curso elegido o sin él, y la carrera sin curso cambiaba a «Resumen
  # de la carrera» al terminar de cargar. Ahora sigue lo que la pantalla sabe al montarse, y una vez cargada lo fijan las filas.
  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: El título mientras carga sigue lo que la pantalla sabe al montarse
    Dado coordinacion.industrial@example.invalid, que coordina la carrera Industrial, con la ruta 28 sin responder todavía
    Cuando abre el resumen sin un curso elegido
    Entonces el título mientras carga dice «Resumen de la carrera»
    Cuando abre el histórico sin un curso elegido
    Entonces el título mientras carga dice «Histórico por curso»
    Cuando abre el resumen con el curso 999103 elegido en P2
    Entonces el título mientras carga dice «Resumen del curso»
    Cuando abre el histórico con el curso 999103 elegido en P2
    Entonces el título mientras carga dice «Histórico por profesor»

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, AD-453 y R26-061). Lo que la memoria repone manda sobre el curso de P2, y un
  # cambio manual de carrera vuelve al título de la carrera.
  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: La memoria manda sobre el curso de P2 y un cambio manual de carrera vuelve al título de la carrera
    Dado coordinacion.industrial@example.invalid, que coordina la carrera Industrial, con la ruta 28 sin responder todavía
    Cuando abre el resumen con el curso 999103 elegido en P2 y con la memoria que recuerda la carrera sin curso
    Entonces el título mientras carga dice «Resumen de la carrera»
    Cuando abre el resumen con el curso 999103 elegido en P2 y cambia de carrera a mano
    Entonces el título mientras carga dice «Resumen de la carrera»

  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: La coordinación del curso que también dicta ve la vista de su alcance
    Dado coordinacion.quimica@example.invalid, que coordina 999101 y dicta la 999101/701 en 2026-1
    Cuando coordinacion.quimica@example.invalid abre el resumen
    Entonces el menú ofrece «Resumen del curso» e «Histórico por profesor»
    Y la pantalla trae los resultados de todo el curso y no solo los de la 701

  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: Un profesor sin resultados publicados lee que todavía no los hay
    Dado profesor.703@example.invalid sin ninguna carga PUBLICADA
    Cuando profesor.703@example.invalid abre el resumen
    Entonces ve «Todavía no hay resultados publicados de sus secciones.»
    Y la pantalla no dibuja ninguna pieza

  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: Un curso que no es del profesor en la dirección deja el mismo texto
    Dado profesor.701@example.invalid con la 999101/701 publicada y sin la 999102
    Cuando profesor.701@example.invalid escribe en la dirección del resumen el curso 999102
    Entonces ve «Todavía no hay resultados publicados de sus secciones.»
    Y la pantalla no muestra ningún dato de la 999102

  @spec026 @corte1 @US-345 @delegado_a_vitest
  Escenario: Con una sola sección el título de la pantalla habla en singular y el menú no cambia
    Dado profesor.703@example.invalid, que dicta solo la 703 de 999101 en 2026-1
    Cuando profesor.703@example.invalid abre el resumen de 2026-1
    Entonces el título de la pantalla dice «Resumen de mi sección»
    Y el menú sigue diciendo «Resumen de mis secciones» e «Histórico de mis secciones»
