# language: es
#
# Escenarios de aceptación de US-190 de la spec 019-precarga-visual (épica EP-19). Al abrir la aplicación con la cookie
# compañera, al ingresar en P1 o al activar en P11, los datos de la primera pantalla salen en el mismo instante que la
# ruta 2 y la 18, en lugar de esperar a que P2 monte con el periodo listo (opción 1, «pedir todo a la vez»). La historia
# fusiona C-185, C-187 y los negativos de C-193 (revision-historias.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - La ruta 2 es GET /api/sesion, la 4 GET /api/secciones, la 8 GET /api/cargas sin seccion_id, la 12 GET /api/resultados,
#   la 17 GET /api/avance y la 18 GET /api/periodos, del contrato del Front. Ninguna cambia.
# - "La cookie compañera" es abet_hay_sesion=1, que dice que hay una sesión sin decir de quién (ADR-004).
# - "Sostenida" significa que la ruta simulada no responde hasta que la prueba la libera, y "salen antes de que vuelva
#   cualquiera" se comprueba en la lista de llamadas de simularApi con todas las rutas sostenidas.
# - "Precargar" es pedir una ruta por src/servicios/precarga.ts antes de que la pantalla la pida, en silencio en el
#   arranque (sin aviso de vencimiento) y con aviso al ingresar o activar.
# - "La memoria" es la de src/servicios/precarga.ts, que vive solo en una variable del módulo de la pestaña.
# - Los escenarios los prueba Vitest en el Front (@delegado_a_vitest) con la API simulada.

Característica: Al abrir la aplicación o al ingresar, los datos de la primera pantalla salen junto con la ruta 18
  Como profesor o coordinación que abre la aplicación con su sesión, recarga la página o ingresa, quiero que los datos de
  mi primera pantalla salgan en el mismo instante que la sesión y el periodo, para ver mi pantalla en una sola espera de
  red y no en tres seguidas.

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: La recarga de #/secciones pide las rutas 2, 18, 4 y 8 a la vez
    Dado la cookie compañera y el fragmento "#/secciones"
    Y las rutas 2, 18, 4 y 8 sostenidas
    Cuando la aplicación arranca
    Entonces las rutas 2, 18, 4 y 8 salen antes de que vuelva cualquiera de ellas
    Y la ruta 4 y la 8 salen sin periodo
    Y main no muestra nada mientras la ruta 2 y la 18 no responden

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: P2 dibuja lo precargado sin pedirlo otra vez
    Dado la cookie compañera y el fragmento "#/secciones"
    Y la ruta 2 que responde "docente410@example.invalid" con rol "PROFESOR"
    Y la ruta 18 que responde vigente "2026-2" y periodos ["2026-2"]
    Y la ruta 4 que responde la sección 410 en estado "SIN_CARGA"
    Cuando la aplicación arranca y vuelven las cuatro rutas
    Entonces P2 dibuja la tarjeta de la sección 410
    Y la ruta 4 y la ruta 8 se pidieron una sola vez cada una

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: Con otro periodo elegido, P2 pide el suyo
    Dado la cookie compañera y el fragmento "#/secciones"
    Y la ruta 18 que responde vigente "2026-2" y periodos ["2026-1"]
    Y la ruta 4 sin periodo que responde la sección 410 y la ruta 4 con periodo "2026-1" que responde la sección 411
    Cuando la aplicación arranca
    Entonces P2 pide la ruta 4 y la ruta 8 con periodo "2026-1"
    Y P2 dibuja la sección 411 y no la sección 410

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: Si la ruta 18 falla, P2 usa lo precargado sin periodo
    Dado la cookie compañera y el fragmento "#/secciones"
    Y la ruta 18 que responde 500
    Y la ruta 4 sin periodo que responde la sección 410
    Cuando la aplicación arranca
    Entonces P2 dibuja la sección 410 sin mostrar un error de la ruta 18
    Y la ruta 4 se pidió una sola vez

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Esquema del escenario: Cada fragmento precarga solo sus rutas
    Dado la cookie compañera y el fragmento "<fragmento>"
    Y las rutas 2 y 18 sostenidas
    Cuando la aplicación arranca
    Entonces junto con la ruta 2 y la 18 salen solo <rutas>

    Ejemplos:
      | fragmento    | rutas            |
      | #/secciones  | la ruta 4 y la 8 |
      | #/cargas     | la ruta 4 y la 8 |
      | #/logros     | la ruta 12       |
      | #/avance     | la ruta 17       |
      | #/resumen    | ninguna otra     |
      | #/           | ninguna otra     |

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: El profesor con #/avance llega a P2 sin mensaje del 403
    Dado la cookie compañera y el fragmento "#/avance"
    Y la ruta 2 que responde "docente410@example.invalid" con rol "PROFESOR"
    Y la ruta 17 que responde 403
    Cuando la aplicación arranca
    Entonces se muestra P2 «Mis secciones»
    Y ninguna pantalla muestra un mensaje de la ruta 17
    Y la respuesta de la ruta 17 no queda en la memoria

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: La coordinación con #/secciones no recibe las líneas del profesor
    Dado la cookie compañera y el fragmento "#/secciones"
    Y la ruta 2 que responde "coordinacion@example.invalid" con rol "COORDINADOR"
    Y la ruta 4 que responde la sección 410 en estado "SIN_CARGA"
    Y la ruta 8 que responde una carga RECHAZADA de la sección 410
    Cuando la aplicación arranca
    Entonces P2 dibuja la sección 410 sin «Falta subir el export de Blackboard de esta sección.»
    Y P2 no ofrece «Ver por qué se rechazó»

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: Con la cookie vencida, nada precargado queda en la memoria
    Dado la cookie compañera y el fragmento "#/secciones"
    Y la ruta 2, la 4 y la 8 que responden 401
    Cuando la aplicación arranca
    Entonces se muestra P1 «Ingreso» sin el aviso de sesión vencida
    Y la memoria queda vacía
    Y tras el ingreso de "docente410@example.invalid" con la ruta 4 sostenida, P2 muestra el esqueleto y ninguna sección

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: Una precarga con 401 lleva a P1 al consumirla
    Dado la cookie compañera y el fragmento "#/secciones"
    Y la ruta 2 que responde "docente410@example.invalid" con rol "PROFESOR"
    Y la ruta 4 precargada que responde 401 con «La sesión venció. Ingrese otra vez.»
    Cuando P2 se monta y recibe esa respuesta
    Entonces se muestra P1 con el aviso «La sesión venció. Ingrese otra vez.»
    Y P2 no muestra ese texto como un error propio

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: Una precarga que falla no queda en la memoria
    Dado la cookie compañera y el fragmento "#/secciones"
    Y la ruta 4 precargada que responde 500 antes de que P2 se monte
    Cuando P2 se monta
    Entonces P2 pide otra vez la ruta 4
    Y la memoria no guarda ningún error

  @spec019 @corte1 @US-190 @SC-054 @delegado_a_vitest
  Escenario: Con StrictMode, la ruta 4 y la 8 salen una sola vez
    Dado App montada dentro de StrictMode con la cookie compañera y el fragmento "#/secciones"
    Cuando la aplicación arranca y el efecto de arranque corre dos veces
    Entonces la ruta 4 y la ruta 8 salen una sola vez cada una
    Y P2 dibuja sus datos al volver esas respuestas

  @spec019 @corte1 @US-190 @SC-055 @delegado_a_vitest
  Escenario: El profesor que ingresa pide la 4 y la 8 junto con la ruta 18
    Dado P1 sin sesión
    Y las rutas 18, 4 y 8 sostenidas
    Cuando "docente410@example.invalid" con rol "PROFESOR" ingresa con su contraseña
    Entonces la ruta 18, la 4 y la 8 salen antes de que vuelva cualquiera de ellas
    Y la ruta 18 se pidió una sola vez desde el ingreso

  @spec019 @corte1 @US-190 @SC-055 @delegado_a_vitest
  Escenario: La coordinación que ingresa pide la ruta 17 junto con la ruta 18
    Dado P1 sin sesión
    Y las rutas 18 y 17 sostenidas
    Cuando "coordinacion@example.invalid" con rol "COORDINADOR" ingresa con su contraseña
    Entonces la ruta 18 y la 17 salen antes de que vuelva cualquiera de ellas
    # Cambio del 2026-12-19 (entrega 2 de la spec 025, FR-353 y AD-491). La llegada de la coordinación es P13, que pide la ruta 4 y la 8
    # junto con la 17 de la carrera. El paso decía «Y no sale la ruta 4 ni la 8 antes de que vuelva la ruta 17». El título no cambia.
    Y la ruta 4 y la 8 salen sin esperar a que vuelva la ruta 17

  @spec019 @corte1 @US-190 @SC-055 @delegado_a_vitest
  Escenario: La cuenta que se activa pide su llegada junto con la ruta 18
    Dado P11 con un enlace vigente de "docente410@example.invalid"
    Y las rutas 18, 4 y 8 sostenidas
    Cuando la cuenta se activa con una contraseña válida
    Entonces la ruta 18, la 4 y la 8 salen antes de que vuelva cualquiera de ellas

  @spec019 @corte1 @US-190 @SC-055 @delegado_a_vitest
  Escenario: El mismo profesor que recupera P4 no precarga nada
    Dado P4 de "docente410@example.invalid" retenida bajo el ingreso con texto sin guardar (AD-22)
    Cuando el mismo profesor ingresa otra vez
    Entonces P4 vuelve con su texto
    Y no sale la ruta 4, la 8, la 12 ni la 17

# Pruebas: tests/spec019/arranque_y_llegada.test.tsx
