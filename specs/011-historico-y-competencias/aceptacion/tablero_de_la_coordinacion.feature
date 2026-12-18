# language: es
#
# Escenarios de aceptación de US-187, US-188 (el escenario del Back) y US-189 de la spec 011-historico-y-competencias
# (épica EP-11, propuesta, enmienda del 2026-12-09). La ruta 28 GET /api/tablero da a la coordinación una fila por PI de
# cada carga PUBLICADA de su alcance, en todos sus periodos visibles, con los profesores de cada sección y la competencia
# y el estadío de cada fila, para que P8, P9 y P10 repliquen las tres páginas del tablero de Stefanny Montaño (AD-240 y
# AD-247 a AD-251). Reemplaza a las rutas 23 a 25, que se retiran antes de publicarse (AD-245).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99500000 a 99599999.
#
# Vocabulario de los pasos.
# - La base es la de la spec 011 de tests/aceptacion/pasos/escenarios_011.py, con la siembra de Química de 2026-1, la
#   semilla histórica de 2025-1 y 2025-2 y la semilla de Ambiental en 2024-2 y 2026-2. «La semilla» de Química son las
#   cargas del oráculo de 5643 en 2025-1, 2025-2 y 2026-1, y la 704 de 2026-1 no tiene carga.
# - «Las cargas del oráculo» son las de tests/datos_inventados/oraculo_011.md, publicadas con R-2026-BORRADOR, que es
#   provisional.
# - Las claves de la sección 17.2 del contrato del Front son una lista cerrada, que desde el cambio del 2026-12-10 (US-235) suma
#   `so_descripcion` a la fila y `nombre` y `so` a cada competencia. Cambio del 2026-12-18 (spec 026, T805). El campo `so_descripcion`
#   sale de la fila y viaja solo en `indicadores[]`. La respuesta no trae correos, códigos ni
#   nombres de estudiantes, seccion_id, carga_id ni sha256, y los nombres de los profesores viajan solo en `profesores`.
# - El tope es TOPE_DE_BYTES de app/rutas/tablero.py, los 4 000 000 bytes del cuerpo serializado, que la prueba baja para no armar
#   miles de filas (cambio del 2026-12-17, spec 026, AD-439). Antes era TOPE_DE_FILAS, de 10 000 filas.
# - El vector de redondeo es tests/tablero/vectores_redondeo.json del Front, que el Back lee con ABET_FRONT_RAIZ y
#   nunca edita. Sin esa variable el escenario termina en skip con su razón.

Característica: Filas del tablero para la coordinación
  Como coordinación, quiero recibir de una sola vez las filas de cada carga publicada de mi alcance, para que P8, P9 y
  P10 sumen en el navegador las mismas cifras que el tablero de Power BI sin pedir otra respuesta por segmentador.

  Antecedentes:
    Dado una base desechable de la spec 011 con la siembra de Química de 2026-1, la semilla histórica de 2025-1 y 2025-2 y la semilla de Ambiental

  @spec011 @corte1 @US-187
  Escenario: La coordinación recibe una fila por PI de cada carga publicada de su alcance
    Dado coordinador.quimica@example.invalid con la semilla
    Cuando pide GET /api/tablero
    Entonces recibe 200 con filas de la 701, 702 y 703 de 2026-1 y ninguna de la 704
    Y la fila de la 701 trae [0, 0, 3, 2], 5 logrados, 5 calificados, 0 sin evidencia, el nivel esperado 3, la meta 80.0 y provisional verdadero
    Y su sección trae «Profesor Inventado Setecientos Uno»
    Y la respuesta trae 8 filas, todas de 5643 y de la carrera IND

  @spec011 @corte1 @US-187
  Escenario: Los periodos anteriores entran en la misma respuesta
    Dado coordinador.quimica@example.invalid con la semilla
    Cuando pide GET /api/tablero
    Entonces `secciones` trae 2025-1, 2025-2 y 2026-1
    Y `secciones` trae la 701 y la 702 de 2025-1, la 701, la 702 y la 703 de 2025-2 y la 701, la 702 y la 703 de 2026-1, en ese orden
    Y `secciones` no trae la 704 de 2026-1, que no tiene carga publicada

  # Cambio del 2026-12-17 (spec 026, US-343 y AD-436). El profesor deja de recibir 403 en la ruta 28 y recibe sus secciones sin
  # nombres de otros docentes, y el título cambia el 2026-12-18. Antes: «El profesor recibe 403 y sin sesión la ruta del tablero
  # responde 401». El 403 de la cuenta inactiva y el de las rutas 17, 20 y 29 están en ruta_28_del_profesor.feature.
  @spec011 @corte1 @US-187
  Escenario: El profesor recibe solo sus secciones y sin sesión la ruta del tablero responde 401
    Dado docente701@example.invalid con sesión y la semilla
    Cuando pide GET /api/tablero
    Entonces recibe 200 solo con la 701 de 2025-1, de 2025-2 y de 2026-1, sin 403 y sin nombres de profesores
    Y alguien sin sesión que pide GET /api/tablero recibe 401 y sin secciones ni filas

  @spec011 @corte1 @US-187
  Escenario: La respuesta del tablero trae solo las claves de su lista cerrada y no se guarda
    Dado coordinador.quimica@example.invalid con la semilla
    Cuando pide GET /api/tablero
    Entonces las claves son las de la sección 17.2 del contrato, sin correos, códigos ni nombres de estudiantes, seccion_id, carga_id ni sha256, y la cabecera `Cache-Control` vale `no-store`
    Y los nombres de los profesores viajan solo en `profesores`

  @spec011 @corte1 @US-187
  Escenario: Una carrera mal formada recibe 422 y una fuera del alcance recibe listas vacías
    Dado coordinacion@example.invalid con la semilla
    Cuando pide GET /api/tablero?carrera=amb, GET /api/tablero?carrera=A y GET /api/tablero?carrera=ABCDEFGHIJK
    Entonces cada una recibe 422 con «La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas.» sin leer secciones ni cifras
    Y GET /api/tablero?carrera=IND recibe 200 con `carrera` en null, `carreras` con AMB, `secciones` vacía y `filas` vacía
    Y GET /api/tablero sin carrera recibe las filas de AMB, la primera carrera de su alcance
    Y coordinador.quimica@example.invalid con GET /api/tablero?carrera=AMB recibe 200 con `carreras` con IND, `secciones` vacía y `filas` vacía

  # Cambio del 2026-12-17 (spec 026, US-344 y AD-439). El tope es del tamaño del cuerpo serializado y no del número de filas, y el
  # título se conserva porque BR-RESULTADOS-16 lo cita. Antes: «el tope bajado a 2 filas» y «con el tope en 8 filas, que es el número
  # de filas de su alcance, recibe 200».
  @spec011 @corte1 @US-187
  Escenario: Más filas que el tope responden 413
    Dado coordinador.quimica@example.invalid con la semilla y el tope bajado a la mitad del tamaño de su respuesta en la prueba
    Cuando pide GET /api/tablero
    Entonces recibe 413 con «El tablero supera el tamaño que el servidor puede entregar.» y sin filas
    Y con el tope en el tamaño exacto de su respuesta recibe 200, y con un byte menos recibe 413

  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, AD-443 y FR-312). Los pasos decían «cada promedio y cada porcentaje coinciden…» y
  # «cada porcentaje de secciones y cada veredicto de la meta coinciden…», pero el promedio y el porcentaje de secciones salieron del
  # tablero con sus vectores, y el Back solo compara el porcentaje, el veredicto de la meta y los faltantes. Los pasos dicen ahora solo eso.
  @spec011 @corte1 @US-188
  Escenario: Los vectores de redondeo dan lo mismo en Vitest y en PostgreSQL
    Dado `tests/tablero/vectores_redondeo.json` del Front
    Cuando el Back calcula cada vector con ROUND(numeric) en PostgreSQL
    Entonces cada porcentaje coincide con el esperado del archivo
    Y cada veredicto de la meta coincide con el esperado del archivo
    Y cada faltante para la meta coincide con el que da el Back con alumnos_para_la_meta

  # Cambio del 2026-12-10 (US-235). Las listas de este paso suman `nombre` y `so`. Antes eran `[{"codigo": "G4", "estadio": "REFUERZO"}]` y
  # `[{"codigo": "G3", "estadio": "INICIAL"}]`.
  @spec011 @corte1 @US-189
  Escenario: Una fila de Ambiental trae la competencia de su SO con el estadío de la asignatura
    Dado coordinacion@example.invalid con la semilla de Ambiental
    Cuando pide GET /api/tablero
    Entonces la fila de 450002-413 de 2026-2 en el PI 5.1 trae `[{"codigo": "G4", "estadio": "REFUERZO", "nombre": "Trabajo colaborativo", "so": [5]}]`, y la de 6511-401 en el PI 3.1 trae `[{"codigo": "G3", "estadio": "INICIAL", "nombre": "Comunicación efectiva", "so": [3]}]`
    Y la fila de 6511-401 en el PI 5.1 trae `G4` en INICIAL y ninguna fila trae la competencia de otro SO

  @spec011 @corte1 @US-189
  Escenario: Una fila de Industrial trae la lista de competencias vacía
    Dado coordinador.quimica@example.invalid con la semilla
    Cuando pide GET /api/tablero
    Entonces cada fila de 5643 trae `competencias` vacía
