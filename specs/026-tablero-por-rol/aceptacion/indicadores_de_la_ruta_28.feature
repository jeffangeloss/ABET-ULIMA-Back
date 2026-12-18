# language: es
#
# Escenarios de aceptación de US-344 de la spec 026-tablero-por-rol (épica EP-26, propuesta). La ruta 28 trae cada SO y cada PI una sola
# vez en «indicadores», con su descripción oficial, y un tope por tamaño del cuerpo (AD-438 y AD-439).
# Spec: specs/026-tablero-por-rol/spec.md, FR-310 y FR-311.
#
# Este archivo usa solo datos inventados, con una asignatura de Ambiental (999101) y una de Industrial (999103) que miden el mismo
# código de PI, descripciones inventadas, correos del dominio reservado example.invalid y el periodo 2026-1. Lo prueba pytest-bdd.

Característica: Los indicadores de la ruta 28
  Como coordinación, quiero que la respuesta del tablero traiga la descripción oficial de cada SO y de cada PI sin repetirla en cada
  fila, para que las pantallas las muestren y la respuesta no pase el límite de Vercel.

  Antecedentes:
    Dado la sección 701 de 999101 «Química General» de Ambiental y la 801 de 999103 «Física I» de Industrial, ambas de 2026-1 con carga PUBLICADA
    Y las dos miden el PI 4.1 del SO 4, cada una con la descripción de su catálogo
    Y coordinacion.cursos@example.invalid coordina los cursos 999101 y 999103 en 2026-1, así que recibe las filas de las dos carreras

  @spec026 @corte1 @US-344
  Escenario: Cada indicador trae su descripción una sola vez
    Cuando coordinacion.cursos@example.invalid pide GET /api/tablero
    Entonces «indicadores» trae una entrada por combinación de carrera de la carga, versión de catálogo, SO y PI
    Y cada entrada trae «so_descripcion» y «pi_descripcion» una sola vez aunque el PI 4.1 aparezca en varias filas

  @spec026 @corte1 @US-344
  Escenario: El mismo código de PI en dos carreras trae dos descripciones
    Cuando coordinacion.cursos@example.invalid pide GET /api/tablero
    Entonces «indicadores» trae dos entradas del PI 4.1, una de Ambiental y otra de Industrial
    Y la «pi_descripcion» de cada una es la de su catálogo y no la de la otra

  @spec026 @corte1 @US-344
  Escenario: Cada fila nombra su indicador por posición
    Cuando coordinacion.cursos@example.invalid pide GET /api/tablero
    Entonces el campo «indicador» de cada fila es la posición de su entrada en «indicadores»
    Y la entrada de esa posición tiene la carrera, el SO y el PI de la fila

  @spec026 @corte1 @US-344
  Escenario: Una respuesta por encima del tope de tamaño responde 413
    Dado el tope del cuerpo serializado bajado en la prueba a la mitad del tamaño de esta misma respuesta
    Cuando coordinacion.cursos@example.invalid pide GET /api/tablero
    Entonces la respuesta es 413
    Y el mensaje es «El tablero supera el tamaño que el servidor puede entregar.»

  @spec026 @corte1 @US-344
  Escenario: Las entradas de indicadores traen solo las claves de su lista cerrada
    Cuando coordinacion.cursos@example.invalid pide GET /api/tablero
    Entonces cada entrada de «indicadores» trae solo carrera, so, pi, so_descripcion y pi_descripcion
    Y la respuesta no se guarda en la caché
