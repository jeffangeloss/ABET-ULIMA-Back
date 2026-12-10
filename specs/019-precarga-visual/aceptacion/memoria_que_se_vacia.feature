# language: es
#
# Escenarios de aceptación de US-193 de la spec 019-precarga-visual (épica EP-19). La memoria de la pestaña deja de valer
# cuando algo la contradice, que es la salida, otro ingreso, una activación, una escritura, un 401 o la cookie compañera
# borrada, y nunca sale de una variable del módulo. La historia fusiona C-191, C-192 y la prohibición de almacenamiento de
# C-188 (revision-historias.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - "La época de los datos" es el contador de src/servicios/api.ts que sube al terminar toda petición no GET, salga como
#   salga, con todo 401 de cualquier ruta y al confirmar el ingreso o la activación (AD-255 y AD-256). "La memoria queda
#   vacía" significa que subió la época y que leer() no devuelve nada de lo anterior.
# - guardarBorrador (PUT del borrador de P4) y consultarEnlace (POST /api/activacion/consulta) pasan invalida false y no
#   suben la época. declarar sí la sube.
# - "Una lectura en vuelo" es una petición de la ruta 4 que salió antes del cambio de época y vuelve después, con la ruta
#   sostenida y liberada por la prueba.
# - Enmienda del 2026-12-10 (revisión de la spec 019). "La sección 410 en la memoria" y "una lectura en vuelo" las deja una
#   precarga, sin consumir, para que «al volver a P2 la ruta 4 sale otra vez» distinga una memoria vaciada de una que no.
#   La memoria se vacía además cuando la pestaña vuelve a verse después de estar oculta (AD-273).
# - "La cookie compañera" es abet_hay_sesion=1, y leer() exige haySesionMarcada().
# - El preflight del Front (scripts/preflight.sh) prohíbe nombrar el almacenamiento del navegador en src/, incluso en
#   comentarios, y cubre así IndexedDB, que jsdom no implementa.
# - Los escenarios los prueba Vitest en el Front (@delegado_a_vitest) con la API simulada.

Característica: La memoria de la pestaña se vacía cuando algo la contradice
  Como profesor o coordinación que comparte un equipo o vuelve tras subir un archivo, quiero que lo recordado se olvide al
  salir, al cambiar de cuenta y después de cada escritura, para que nadie vea datos de otra cuenta ni un estado anterior a
  lo que acabo de hacer.

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: Otra cuenta no ve lo que vio la anterior
    Dado P2 de "docente410@example.invalid" ya dibujada con la sección 410
    Cuando sale con «Salir» y entra "docente411@example.invalid" con la ruta 4 sostenida
    Entonces el primer render de P2 no tiene la sección 410
    Y P2 muestra el esqueleto hasta que vuelve la ruta 4

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: La activación de otra cuenta vacía la memoria
    Dado P2 de "docente410@example.invalid" ya dibujada con la sección 410
    Cuando se abre en la misma pestaña el enlace de "docente411@example.invalid" y la cuenta se activa
    Entonces el primer render de la pantalla de llegada no tiene la sección 410

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: Una respuesta tardía de la cuenta anterior no entra a la memoria
    Dado una sesión de "docente410@example.invalid" con una lectura de la ruta 4 en vuelo
    Cuando "docente411@example.invalid" se activa en P11 y después vuelve esa lectura con la sección 410
    Entonces la memoria no guarda la sección 410
    Y P2 de "docente411@example.invalid" no dibuja la sección 410 en ningún momento

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: Tras subir un export, P2 no dibuja «Sin carga»
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y P2 con la sección 410 «Sin carga» en la memoria
    Cuando el profesor sube un export de la sección 410 y vuelve a «Mis secciones» con la ruta 4 sostenida
    Entonces P2 no dibuja «Sin carga» en el primer render
    Y P2 muestra el esqueleto hasta que vuelve la ruta 4

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: Una lectura que salió antes de la subida no repone la memoria
    Dado una sesión de "docente410@example.invalid" con una lectura de la ruta 4 en vuelo
    Cuando termina la subida de un export de la sección 410
    Y después vuelve esa lectura con la sección 410 «Sin carga»
    Entonces la memoria no guarda esa respuesta
    Y al volver a P2 la ruta 4 sale otra vez

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Esquema del escenario: Una escritura vacía la memoria salga como salga
    Dado una sesión de "docente410@example.invalid" con la sección 410 en la memoria
    Cuando la subida de un export responde <respuesta>
    Entonces la memoria queda vacía
    Y al volver a P2 la ruta 4 sale otra vez

    Ejemplos:
      | respuesta                         |
      | 201 con la carga PUBLICADA        |
      | 201 con la carga RECHAZADA        |
      | 422                               |
      | 500                               |
      | sin respuesta, con status 0       |

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: Declarar vacía la memoria
    Dado una sesión de "docente410@example.invalid" con la ruta 17 y la ruta 4 en la memoria
    Cuando el profesor declara en P4
    Entonces la memoria queda vacía

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: Guardar el borrador y consultar un enlace no vacían la memoria
    Dado una sesión de "docente410@example.invalid" con la sección 410 en la memoria
    Cuando P4 guarda el borrador con un PUT
    Y P11 consulta un enlace con POST /api/activacion/consulta
    Entonces la memoria sigue con la sección 410
    Y al volver a P2 la tarjeta está en el primer render

  @spec019 @corte1 @US-193 @SC-059 @delegado_a_vitest
  Escenario: Un 401 callado también vacía la memoria
    Dado una sesión de "docente410@example.invalid" con la sección 410 en la memoria
    Cuando una petición sin aviso de vencimiento recibe 401
    Entonces la memoria queda vacía
    Y ninguna pantalla muestra un aviso por ese 401

  @spec019 @corte1 @US-193 @SC-058 @delegado_a_vitest
  Escenario: Sin la cookie compañera, la memoria no se lee
    Dado una sesión de "docente410@example.invalid" con la sección 410 en la memoria
    Cuando otra pestaña cierra la sesión y borra la cookie compañera
    Y el profesor vuelve a P2 con la ruta 4 sostenida
    Entonces P2 no dibuja la sección 410 en el primer render

  @spec019 @corte1 @US-193 @SC-058 @delegado_a_vitest
  Escenario: Ninguna clave de la aplicación queda en el almacenamiento del navegador
    Dado P2, P5, P6 y P7 ya vistas en la pestaña
    Entonces localStorage y sessionStorage no tienen ninguna clave de la aplicación
    Y history.state no guarda datos de las rutas 4, 8, 12 ni 17
    Y document.cookie no gana ninguna cookie además de las de la sesión

# Pruebas: tests/spec019/memoria_que_se_vacia.test.tsx
