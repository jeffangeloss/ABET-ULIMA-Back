# language: es
#
# Escenarios de aceptación de US-368 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). La tarjeta de P2 abre P14 en
# #/secciones/{id}/trabajos y P14 dice con Mensaje qué pasa mientras carga, si falta publicar o si algo falla (AD-466).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-330 y FR-331.
#
# Este archivo usa solo datos inventados, con la respuesta simulada de la ruta 4 y de la ruta 32 para la sección 450002/410 de
# 2026-2, y correos del dominio reservado example.invalid.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La tarjeta de la sección lleva a Trabajos de los alumnos
  Como profesor, quiero entrar a Trabajos de los alumnos desde la tarjeta de mi sección y ver qué pasa mientras carga, si falta
  publicar o si algo falla, para no quedar ante una pantalla en blanco.

  @spec027 @corte1 @US-368 @delegado_a_vitest
  Esquema del escenario: El botón aparece solo con carga publicada y puede_subir
    Dado la ruta 4 con la 410 en «carga_id» <carga> y «puede_subir» <puede>
    Cuando profesor.410@example.invalid abre P2
    Entonces la tarjeta de la 410 <resultado> el botón «Trabajos de los alumnos»

    Ejemplos:
      | carga | puede | resultado |
      | 4101  | true  | trae      |
      | null  | true  | no trae   |
      | 4101  | false | no trae   |

  @spec027 @corte1 @US-368 @delegado_a_vitest
  Escenario: La dirección abre P14 de esa sección
    Dado la ruta 4 con la 410 en «carga_id» 4101 y «puede_subir» true, y la ruta 32 de la 410 con la asignatura 450002 «Asignatura Inventada»
    Cuando profesor.410@example.invalid pulsa «Trabajos de los alumnos» en la tarjeta de la 410
    Entonces la dirección es #/secciones/410/trabajos
    Y P14 tiene por título «Trabajos de los alumnos»
    Y la línea bajo el título dice «450002 Asignatura Inventada, sección 410, 2026-2.»

  @spec027 @corte1 @US-368 @delegado_a_vitest
  Escenario: La espera se anuncia mientras la ruta 32 no responde
    Dado la ruta 32 de la 410 sin responder todavía
    Cuando profesor.410@example.invalid abre #/secciones/410/trabajos
    Entonces P14 escribe «Cargando los evaluados de la sección…» con role="status"

  @spec027 @corte1 @US-368 @delegado_a_vitest
  Escenario: El 409 dice que falta publicar el export
    Dado la ruta 32 de la 410 en 409 con el código SIN_CARGA_PUBLICADA
    Cuando profesor.410@example.invalid abre #/secciones/410/trabajos
    Entonces P14 escribe «La sección todavía no tiene un export publicado. Publíquelo antes de juntar los trabajos.»

  @spec027 @corte1 @US-368 @delegado_a_vitest
  Escenario: Un 403 dice que la sección no está a su cargo
    Dado la ruta 32 de la 410 en 403
    Cuando coordinacion.ambiental@example.invalid abre #/secciones/410/trabajos
    Entonces P14 escribe «La sección no está a su cargo.»

  @spec027 @corte1 @US-368 @delegado_a_vitest
  Escenario: Un error de red se anuncia como alerta
    Dado la ruta 32 de la 410 con un error de red
    Cuando profesor.410@example.invalid abre #/secciones/410/trabajos
    Entonces P14 escribe un mensaje de error con role="alert"
    Y la pantalla no queda en blanco

  @spec027 @corte1 @US-368 @delegado_a_vitest
  Escenario: El Camino de 4 pasos sigue con 4 pasos
    Dado la ruta 4 con la 410 en «carga_id» 4101 y «puede_subir» true
    Cuando profesor.410@example.invalid abre P2
    Entonces la tarjeta de la 410 muestra el Camino de 4 pasos, con 4 pasos
    Y el botón «Trabajos de los alumnos» no es un quinto paso
