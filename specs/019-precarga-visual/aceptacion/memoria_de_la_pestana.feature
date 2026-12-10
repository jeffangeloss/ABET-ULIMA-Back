# language: es
#
# Escenarios de aceptación de US-192 de la spec 019-precarga-visual (épica EP-19). Una pantalla de lista ya vista en la
# pestaña (P2, P5, P6 o P7) aparece con sus datos en el primer render al volver y se pone al día sola (opción 2, «no volver
# a cargar lo que ya se vio mientras la pestaña sigue abierta»). La historia fusiona C-188, C-190 y el negativo de C-193
# en P2 (revision-historias.md).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - "La memoria" es la de src/servicios/precarga.ts, que guarda la respuesta cruda de la ruta 4, la 8 sin seccion_id, la 12
#   y la 17 por periodo, con la época de los datos con que salió cada pedido.
# - "En el primer render" significa que la prueba encuentra el texto con getByText sin esperar, con la ruta de la pantalla
#   sostenida, y "pide otra vez" que la ruta vuelve a aparecer en la lista de llamadas.
# - La regla de frescura entrega sin volver a pedir una respuesta que ninguna pantalla consumió, y una vez consumida, el
#   montaje siguiente la dibuja y la vuelve a pedir.
# - "Una falla pasajera" es el status 0 de una falla de red, el 429 o un 5xx (AD-261).
# - Los escenarios los prueba Vitest en el Front (@delegado_a_vitest) con la API simulada.

Característica: Una pantalla ya vista aparece al instante y se actualiza en silencio
  Como profesor o coordinación que va y vuelve entre las pantallas del menú, quiero que una pantalla que ya vi en esta
  pestaña aparezca con sus datos en el primer dibujo y se ponga al día sola, para no ver otra vez la espera de algo que ya
  tenía en pantalla.

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: Volver a P2 desde P5 dibuja la tarjeta en el primer render
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y P2 ya dibujada con la sección 410
    Cuando el profesor abre «Cargas» y vuelve a «Mis secciones» con la ruta 4 sostenida
    Entonces la tarjeta de la sección 410 está en el primer render de P2
    Y P2 pide otra vez la ruta 4 y la 8
    Y P2 no muestra el esqueleto

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Esquema del escenario: Volver a P5, P6 o P7 no muestra el esqueleto
    Dado una sesión de "<cuenta>" con rol "<rol>"
    Y <pantalla> ya dibujada con la sección 410
    Cuando la cuenta abre otra pantalla del menú y vuelve a <pantalla> con <rutas> sostenida
    Entonces la sección 410 está en el primer render de <pantalla>
    Y <pantalla> pide otra vez <rutas>

    Ejemplos:
      | pantalla | rutas            | cuenta                       | rol         |
      | P5       | la ruta 4 y la 8 | docente410@example.invalid   | PROFESOR    |
      | P6       | la ruta 12       | docente410@example.invalid   | PROFESOR    |
      | P7       | la ruta 17       | coordinacion@example.invalid | COORDINADOR |

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: La respuesta nueva reemplaza lo dibujado sin mover el foco
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y la sección 410 «Sin carga» en la memoria
    Y la ruta 4 que ahora responde la sección 410 publicada
    Cuando el profesor vuelve a P2
    Entonces P2 dibuja primero la 410 «Sin carga» y después la 410 publicada
    Y el foco sigue en el título de P2, que no se remonta
    Y P2 no muestra ningún aviso del cambio

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: Con otro periodo no se dibuja lo del periodo anterior
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR" con periodos ["2026-2", "2026-1"]
    Y P6 ya dibujada en "2026-2"
    Cuando el profesor elige "2026-1" en la cabecera con la ruta 12 de "2026-1" sostenida
    Entonces P6 no dibuja nada de "2026-2"
    Y P6 muestra el esqueleto hasta que vuelve la ruta 12 de "2026-1"

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: Lo pedido sin periodo sirve para el periodo vigente
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y la ruta 4 y la 8 sin periodo en la memoria, sin consumir
    Y la ruta 18 que responde vigente "2026-2" y periodos ["2026-2"]
    Cuando P2 se monta con el periodo "2026-2"
    Entonces P2 dibuja la sección 410 en el primer render
    Y P2 no pide la ruta 4 con periodo "2026-2"

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: P5 espera si en la memoria falta la ruta 8
    Dado una sesión de "coordinacion@example.invalid" con rol "COORDINADOR"
    Y P2 ya vista, con la ruta 4 en la memoria y sin la ruta 8
    Cuando abre «Cargas» con la ruta 8 sostenida
    Entonces P5 muestra el esqueleto
    Y P5 no dice «Sin cargas» en ninguna sección

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: P2 de la coordinación no lee la ruta 8 de la memoria
    Dado una sesión de "coordinacion@example.invalid" con rol "COORDINADOR"
    Y la ruta 8 en la memoria con una carga RECHAZADA de la sección 410
    Cuando abre P2
    Entonces ninguna fila dice «Falta subir el export de Blackboard de esta sección.»
    Y P2 no ofrece «Ver por qué se rechazó»

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Esquema del escenario: Una falla pasajera deja lo dibujado sin mensaje
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y la sección 410 en la memoria
    Y la ruta 4 que ahora responde <status>
    Cuando el profesor vuelve a P2
    Entonces la tarjeta de la sección 410 sigue en P2
    Y P2 no muestra ningún elemento con role="alert"

    Ejemplos:
      | status            |
      | 0, falla de red   |
      | 429               |
      | 500               |
      | 503               |

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Esquema del escenario: Otro error 4xx borra lo dibujado y muestra su detail
    Dado una sesión de "<cuenta>" con rol "<rol>"
    Y <pantalla> con la sección 410 en la memoria
    Y <ruta> que ahora responde <status> con «<detail>»
    Cuando la cuenta vuelve a <pantalla>
    Entonces la sección 410 desaparece de <pantalla>
    Y <pantalla> muestra «<detail>» con role="alert"

    Ejemplos:
      | pantalla | ruta       | status | detail                               | cuenta                       | rol         |
      | P7       | la ruta 17 | 403    | Esta página es de la Coordinación.   | coordinacion@example.invalid | COORDINADOR |
      | P2       | la ruta 4  | 422    | El periodo no tiene la forma AAAA-C. | docente410@example.invalid   | PROFESOR    |

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: Sin nada dibujado, el error sale como hoy
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y la memoria vacía
    Y la ruta 4 que responde 500 con «Ocurrió un error interno. Intente de nuevo.»
    Cuando el profesor abre P2
    Entonces P2 muestra «Ocurrió un error interno. Intente de nuevo.» con role="alert"
    Y P2 no muestra el esqueleto

  @spec019 @corte1 @US-192 @SC-057 @delegado_a_vitest
  Escenario: Un 401 en la actualización lleva a P1 y vacía la memoria
    Dado una sesión de "docente410@example.invalid" con rol "PROFESOR"
    Y la sección 410 en la memoria
    Y la ruta 4 que ahora responde 401 con «La sesión venció. Ingrese otra vez.»
    Cuando el profesor vuelve a P2
    Entonces se muestra P1 con el aviso «La sesión venció. Ingrese otra vez.»
    Y tras el ingreso de "docente411@example.invalid" con la ruta 4 sostenida, P2 no muestra la sección 410

# Pruebas: tests/spec019/memoria_de_la_pestana.test.tsx
