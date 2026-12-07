# language: es
#
# Escenarios de aceptación de US-103 y US-104 de la spec 011-historico-y-competencias (épica EP-11, propuesta). P10
# «Competencias por estadío» dibuja lo que traen las rutas 24 y 25, con una matriz de competencia por estadío, el
# detalle de cada celda por sección y profesor y la evolución con área y barras (FR-011 y J-114).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios de pantalla los prueba Vitest en el Front con la respuesta simulada del primer escenario de
#   competencias_por_estadio.feature y llevan @delegado_a_vitest, y los de Playwright llevan @playwright.
# - P10 escribe lo que trae la API y no recalcula ninguna cifra (BR-RESULTADOS-11). Su unidad es la medición de un
#   estudiante en un PI, y nunca escribe «alumnos».

Característica: Pantalla de las competencias por estadío
  Como coordinación de Ambiental, quiero ver una matriz de competencia por estadío con la cifra escrita en cada celda,
  para llevar al comité el logro de la carrera a lo largo de la malla.

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: P10 escribe la matriz de G4 con una cifra por estadío
    Dado la respuesta de la ruta 24 de AMB en 2026-2
    Cuando la coordinación abre P10 en 2026-2
    Entonces la fila G4 dice en INICIAL «3 de 5 mediciones en el nivel esperado o superior (60,0 %)» y «Debajo de la meta»
    Y dice en REFUERZO «12 de 15 mediciones en el nivel esperado o superior (80,0 %)» y «En la meta»
    Y dice en LOGRADO «9 de 10 mediciones en el nivel esperado o superior (90,0 %)» y «En la meta»
    Y cada celda escribe su porcentaje y el estado de la meta

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: La fila de cada competencia dice su SO y sus PI medidos
    Dado la respuesta de la ruta 24 de AMB en 2026-2
    Cuando la coordinación abre P10 en 2026-2
    Entonces la fila G4 dice «G4 · SO 5 · PI 5.1, 5.2 y 5.3»

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: El detalle de una celda trae sus asignaturas, secciones, profesores y PI
    Dado la respuesta de la ruta 24 de AMB en 2026-2
    Cuando la coordinación despliega G4 en REFUERZO
    Entonces la primera fila muestra 450002, sección 413, «Profesor Inventado Cuatrocientos Trece», 12 de 15 mediciones (80,0 %) y promedio 3,07
    Y ve la 410, la 411 y la 412 de 450002 y la 410 y la 412 de 450010 con «Sin carga publicada» y sin barra de 0 %
    Y ve «PI 5.1, 4 de 5 (80,0 %)», «PI 5.2, 4 de 5 (80,0 %)» y «PI 5.3, 4 de 5 (80,0 %)»
    Y ve «Promedio de calificación 3,07 de 4», «1 de 1 sección publicada en la meta» y «5 secciones sin carga publicada»
    Y ninguna celda trae un correo ni un dato de estudiante

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: Una celda sin medición no dibuja una barra de 0 %
    Dado la respuesta de la ruta 24 de AMB en 2026-2
    Cuando la coordinación abre P10 en 2026-2
    Entonces G3 en REFUERZO y en LOGRADO dice «Sin medición en el periodo» y no dibuja barra ni porcentaje

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: Las competencias sin SO lo dicen en la fila
    Dado la respuesta de la ruta 24 de AMB en 2026-2
    Cuando la coordinación abre P10 en 2026-2
    Entonces las filas G1, G2, G5 y G7 dicen «Sin SO asociado» y no traen celdas con cifra

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: P10 rotula mediciones y marca las cifras provisionales
    Dado la respuesta de la ruta 24 de AMB en 2026-2 con provisional verdadero
    Cuando la coordinación abre P10 en 2026-2
    Entonces P10 muestra la franja «Cifras provisionales.» sobre la matriz
    Y dice «Cada medición es el nivel de un estudiante en un PI.»
    Y ninguna celda dice «alumnos»

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: Una carrera sin el mapeo de competencias lo dice con texto
    Dado una cuenta COORDINADOR con alcance de la carrera IND y la respuesta de la ruta 24 de IND en 2026-1 con competencias vacía
    Cuando abre P10 en 2026-1
    Entonces lee «La carrera aún no tiene el mapeo de competencias por estadío.»
    Y no ve ninguna celda con porcentaje

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: La coordinación de un curso lee que la página es de la carrera
    Dado coordinador.quimica@example.invalid con alcance CURSO
    Cuando abre la dirección «#/competencias»
    Entonces lee «Las competencias son de la coordinación de la carrera.»
    Y no ve ninguna celda con porcentaje

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: P10 ordena y colorea el detalle sin reordenar la matriz
    Dado una celda simulada de P10 con 60,0 %, 80,0 %, 90,0 % y una sección sin medición de otra asignatura
    Cuando la coordinación abre la matriz y despliega esa celda
    Entonces la matriz conserva G1 a G8, E1 a E3 e INICIAL, REFUERZO y LOGRADO
    Y el detalle lista 90,0 %, 80,0 %, 60,0 % y nulo en ese orden entre todas las asignaturas
    Y el fondo de 90,0 % y 60,0 % usa los extremos de esa tabla y el nulo queda sin color

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: Solo la coordinación de la carrera ve las competencias en el menú
    Dado una sesión de coordinacion@example.invalid, otra de coordinador.quimica@example.invalid y otra de docente413@example.invalid
    Cuando cada una abre el menú
    Entonces solo la coordinación de la carrera ve «Competencias por estadío»
    Y la dirección «#/competencias» lleva al profesor a su pantalla de llegada

  @spec011 @corte1 @US-104 @delegado_a_vitest
  Escenario: P10 dibuja el promedio y las barras de evolución de G4 por estadío
    Dado la respuesta de la ruta 25 de G4 con 2024-2 y 2026-2
    Cuando la coordinación elige «G4» en el selector «Competencia» de P10
    Entonces REFUERZO muestra en el área 3,07 y 2,73, en ese orden
    Y ve las barras al 100 % de 12 logradas y 3 desaprobadas y de 9 logradas y 6 desaprobadas
    Y ve las barras de secciones en la meta y debajo de la meta con 1 y 0, y 0 y 1
    Y la fila de 2024-2 dice en REFUERZO «9 de 15 mediciones en el nivel esperado o superior (60,0 %)» y en INICIAL «Sin medición en el periodo»
    Y la fila de 2026-2 dice en REFUERZO «12 de 15 mediciones en el nivel esperado o superior (80,0 %)»

  @spec011 @corte1 @US-103 @playwright
  Escenario: P10 a 375 px desplaza a lo ancho la matriz y el detalle dentro de sus regiones
    Dado la coordinación de la carrera en P10 con la API simulada a 375 px de ancho
    Entonces la página no se desplaza a lo ancho y la matriz y la tabla se desplazan dentro de sus regiones
    Y el foco alcanza el filtro «Profesor», la matriz y el detalle, que escriben sus valores en texto

  @spec011 @corte1 @US-103 @delegado_a_vitest
  Escenario: P10 aplica el mismo filtro de profesor a las rutas 24 y 25
    Dado P10 en G4 con «Todos» en el selector «Profesor» y «Profesor Inventado Uno» entre sus opciones
    Cuando la coordinación elige «Profesor Inventado Uno»
    Entonces P10 pide las rutas 24 y 25 con el mismo parámetro profesor
    Y la matriz, la tabla y los gráficos muestran las respuestas filtradas
    Y el único porcentaje de la tabla recibe un fondo neutro
    Y al volver a «Todos» ambas consultas omiten el parámetro profesor
