# language: es
#
# Escenarios de aceptación de US-291 y US-292 de la spec 023-notas-completas (épica EP-23, propuesta). P4 da el
# consejo del motivo NIVEL_VACIO y P3 deja de aconsejar una celda vacía.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999.
#
# Vocabulario de los pasos.
# - Todos los escenarios llevan @delegado_a_vitest. Los prueba Vitest en el Front, con la respuesta simulada de las
#   rutas, en tests/spec023/ (T430 y T431), con el título exacto de cada escenario.
# - Los textos son la propuesta de J-179 y pasan por specs/020-textos-sin-ia/textos.md (T404) y por ui-con-nombre,
#   ui-ux-pro-max y el MASTER.md del Front antes del código (T403).
# - El texto de un consejo nunca remite a Blackboard, porque el export de Química General lo genera la Oficina de
#   Calidad (comentario de QUE_CORREGIR_FILA en src/servicios/ayudas.ts del Front).

Característica: El consejo de la celda vacía y el texto de «Antes de subir»
  Como profesor, quiero que P4 me diga qué hacer con las filas rechazadas por una celda vacía y que P3 no me aconseje
  dejar una celda vacía, para completar el nivel de cada estudiante antes de subir.

  # US-291. En una carga PUBLICADA, queCorregir() une el consejo de cada motivo RECHAZA_FILA (QUE_CORREGIR_FILA).

  @spec023 @corte1 @US-291 @delegado_a_vitest
  Escenario: Una carga publicada con una fila rechazada por la celda vacía muestra su consejo
    Dado la respuesta simulada de una carga PUBLICADA de la sección 410 con 10 filas aceptadas y 1 rechazo NIVEL_VACIO en la fila 3 del PI 5.2
    Cuando el profesor abre P4 de esa carga
    Entonces «Qué corregir.» dice «Algunas filas traen una celda de PI sin nivel. Escriba el nivel de 1 a 4 de cada estudiante en cada PI.»
    Y la tabla de rechazos muestra el mensaje del Back de la fila 3

  @spec023 @corte1 @US-291 @delegado_a_vitest
  Escenario: Los consejos de la celda vacía y del nivel no numérico van en el orden en que aparece cada motivo
    Dado la respuesta simulada de una carga PUBLICADA con un rechazo NIVEL_NO_NUMERICO en la fila 3 y un rechazo NIVEL_VACIO en la fila 5
    Cuando el profesor abre P4 de esa carga
    Entonces «Qué corregir.» dice primero el consejo de NIVEL_NO_NUMERICO y después el de NIVEL_VACIO, una vez cada uno

  # Sin filas aceptadas, queCorregir() devuelve CORREGIR_SIN_FILAS_ACEPTADAS antes de leer MOTIVOS_DE_NIVEL
  # (ayudas.ts:171 del Front, bd8457c), así que la constante MOTIVOS_DE_NIVEL no cambia (AD-363).
  @spec023 @corte1 @US-291 @delegado_a_vitest
  Escenario: Una carga sin filas aceptadas por celdas vacías muestra el consejo de la tabla de rechazos
    Dado la respuesta simulada de una carga RECHAZADA de la sección 410 con 11 filas leídas, 0 aceptadas y 11 rechazos NIVEL_VACIO del PI 5.3
    Cuando el profesor abre P4 de esa carga
    Entonces «Qué corregir.» dice «Corrija en el export cada fila de la tabla de rechazos y suba el export nuevo. Si el export no lo armó usted, pida uno corregido a quien prepara el de su curso.»
    Y ningún texto de P4 nombra Blackboard

  # US-292. Un solo texto vale con la regla y sin ella, así que el Front no necesita una clave nueva (AD-364).

  # Cambio del 2026-12-14 (nivel fuera de escala, decisión de Jefferson). La línea pasa a «Cada estudiante lleva un nivel de 1 a 4 en cada PI. Una celda vacía puede dejar fuera la fila completa de ese estudiante. Un 0 o un nivel fuera de 1 a 4 rechaza el archivo completo.», porque un 0 o un nivel fuera de 1 a 4 rechaza la carga entera y ya no solo la fila.
  # Hasta ese cambio decía «Cada estudiante lleva un nivel de 1 a 4 en cada PI. No escriba 0. Una celda vacía, un 0 o un nivel fuera de 1 a 4 puede dejar fuera la fila completa de ese estudiante.».
  @spec023 @corte1 @US-292 @delegado_a_vitest
  Escenario: «Antes de subir» pide un nivel en cada PI y no aconseja dejar una celda vacía
    Dado la respuesta simulada de la sección 410 de 450002 con los PI 5.1, 5.2 y 5.3
    Cuando el profesor abre P3 de esa sección
    Entonces «Antes de subir» trae la línea «Cada estudiante lleva un nivel de 1 a 4 en cada PI. Una celda vacía puede dejar fuera la fila completa de ese estudiante. Un 0 o un nivel fuera de 1 a 4 rechaza el archivo completo.»
    Y ninguna línea de «Antes de subir» contiene «deje su celda vacía»

  @spec023 @corte1 @US-292 @delegado_a_vitest
  Escenario: Ningún texto del Front ni prueba copia el consejo viejo de la celda vacía
    Cuando se busca «deje su celda vacía» en src/ y tests/ del Front
    Entonces no aparece en ningún archivo
