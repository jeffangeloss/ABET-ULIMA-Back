# language: es
#
# Escenarios de aceptación de US-194 de la spec 019-precarga-visual (épica EP-19). Cuando la llegada del rol respondió con el
# periodo listo, App pide en segundo plano las otras pantallas de lista del menú, para que su primera visita no espere. La
# historia es la candidata C-189 con los negativos de C-193 (revision-historias.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - "La llegada" es la pantalla de llegada del rol, P2 para el PROFESOR (ruta 4 y ruta 8) y P7 para el COORDINADOR
#   (ruta 17).
# - "La precarga del menú" sale con setTimeout tras resolver la llegada, una sola vez por época de los datos y periodo,
#   con aviso de vencimiento. Para el PROFESOR pide la ruta 12 y para el COORDINADOR la 4, la 8 y la 12.
# - Las rutas del tablero (P8 a P10) son la 20, la 22, la 23 a la 25 y la 28, y ninguna se precarga.
# - La prueba espera con waitFor y no con tiempos fijos.
# - Enmienda del 2026-12-10 (revisión de la spec 019). Para afirmar que algo no salió, la prueba deja correr dos turnos de la
#   cola de tareas, que alcanzan al setTimeout de la precarga del menú, en lugar de esperar un tiempo fijo. El temporizador
#   precarga el menú solo si la sesión sigue con llegada y con la época de los datos anotada antes de precargar.
# - Los escenarios los prueba Vitest en el Front (@delegado_a_vitest) con la API simulada.
# - Cambio del 2026-12-19 (spec 025). La llegada del PROFESOR es P13 desde la entrega 1 (FR-291), y la de toda cuenta COORDINADOR desde
#   la entrega 2 (FR-353 y AD-491). P13 pide la ruta 4 y la 8 sin periodo, con la 17 si la cuenta tiene la carrera, y la precarga del
#   menú de la coordinación sigue pidiendo la 4 y la 8 con el periodo de la cabecera y la 12.

Característica: Tras la llegada, las otras pantallas de lista del menú se precargan
  Como profesor o coordinación que abre la aplicación, quiero que las otras pantallas de lista de mi menú se pidan en
  segundo plano después de mi pantalla de llegada, para que la primera vez que las abro ya estén listas.

  @spec019 @corte2 @US-194 @SC-060 @delegado_a_vitest
  Escenario: El profesor abre P6 sin espera tras la llegada
    Dado "docente410@example.invalid" con rol "PROFESOR" que acaba de ingresar
    Cuando vuelven la ruta 18, la 4 y la 8 y P2 dibuja la sección 410
    Entonces la ruta 12 se pidió una sola vez
    Y al abrir «Ver mis logros por SO» con la ruta 12 sostenida, P6 dibuja sus logros en el primer render

  # Cambio del 2026-12-19 (entrega 2 de la spec 025, FR-353 y AD-491). La llegada de la coordinación es P13. El título decía «La
  # coordinación precarga P2, P5 y P6 tras su llegada a P7», y los pasos decían «Cuando vuelven la ruta 18 y la 17 y P7 dibuja su
  # avance» y «Entonces la ruta 4, la 8 y la 12 se pidieron una sola vez cada una».
  @spec019 @corte2 @US-194 @SC-060 @delegado_a_vitest
  Escenario: La coordinación precarga P2, P5 y P6 tras su llegada a P13
    Dado "coordinacion@example.invalid" con rol "COORDINADOR" que acaba de ingresar
    Cuando vuelven la ruta 18 y la 17 y P13 dibuja su estado
    Entonces la ruta 4 y la 8 con el periodo y la 12 se pidieron una sola vez cada una
    Y al abrir P2 con la ruta 4 sostenida, la sección 410 está en el primer render

  @spec019 @corte2 @US-194 @SC-060 @delegado_a_vitest
  Escenario: La precarga del menú espera a que responda la llegada
    Dado "docente410@example.invalid" con rol "PROFESOR" que acaba de ingresar
    Y la ruta 4 sostenida
    Entonces la ruta 12 no sale mientras la ruta 4 no responde
    Y la ruta 12 sale después de liberar la ruta 4

  @spec019 @corte2 @US-194 @SC-060 @delegado_a_vitest
  Escenario: La precarga del menú no pide las rutas del tablero
    Dado "coordinacion@example.invalid" con rol "COORDINADOR" de alcance CARRERA que acaba de ingresar
    Cuando la precarga del menú termina
    Entonces no salió la ruta 20, la 22, la 23, la 24, la 25 ni la 28

  @spec019 @corte2 @US-194 @SC-060 @delegado_a_vitest
  Escenario: La precarga del menú sale una vez por periodo
    Dado "docente410@example.invalid" con rol "PROFESOR" con periodos ["2026-2", "2026-1"] y la precarga del menú hecha en "2026-2"
    Cuando el profesor elige "2026-1" en la cabecera y vuelve la llegada de "2026-1"
    Entonces la ruta 12 con periodo "2026-1" se pidió una sola vez
    Y la ruta 12 de "2026-2" no se pidió otra vez

  @spec019 @corte2 @US-194 @SC-060 @delegado_a_vitest
  Escenario: Una falla de la precarga del menú no muestra mensaje
    Dado "docente410@example.invalid" con rol "PROFESOR" que acaba de ingresar
    Y la ruta 12 que responde 500
    Cuando la precarga del menú termina
    Entonces P2 no muestra ningún elemento con role="alert"
    Y la ruta 12 se pidió una sola vez

  @spec019 @corte2 @US-194 @SC-060 @delegado_a_vitest
  Escenario: Un 401 de la precarga del menú lleva a P1
    Dado "docente410@example.invalid" con rol "PROFESOR" que acaba de ingresar
    Y la ruta 12 que responde 401 con «La sesión venció. Ingrese otra vez.»
    Cuando la precarga del menú termina
    Entonces se muestra P1 con el aviso «La sesión venció. Ingrese otra vez.»

# Pruebas: tests/spec019/precarga_del_menu.test.tsx
