# language: es
#
# Escenarios de aceptación de US-224 de la spec 020-textos-sin-ia (épica EP-20, propuesta). Las ayudas de P3, el
# consejo de las filas con un nivel fuera de 1 a 4 y el aviso de puntaje llaman «nivel» al valor de 1 a 4, como P4, P6
# y el R-17 (J-150).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front, y los que no llevan esa etiqueta los prueba
#   pytest-bdd en el Back con la base de pruebas.
# - Un Total Pts de 0 o mayor que numeric(6, 2) entra sin puntaje (D-04), y el aviso no inventa la cifra.

Característica: El valor de 1 a 4 se llama nivel en P3 y en la Constancia
  Como profesor que prepara su columna en Blackboard, quiero que las ayudas y los avisos llamen «nivel» al valor de 1
  a 4, como P4, P6 y el R-17, para no pensar que «nota», «valor» y «nivel» son tres datos distintos.

  @spec020 @corte1 @US-224 @delegado_a_vitest
  Escenario: «Antes de subir» llama nivel al valor de 1 a 4 y conserva la línea del nombre de la columna
    Dado el docente410@example.invalid con la 410 de 450002, cuyo plan mide 5.1, 5.2 y 5.3
    Cuando abre «Subir export» de esa sección
    Entonces «Antes de subir» dice «La columna es de tipo puntos, con 4 puntos, y cada estudiante lleva un nivel entero de 1 a 4.»
    # Cambio del 2026-12-14 (nivel fuera de escala, decisión de Jefferson). La línea pasa a la de abajo, porque un 0 o un nivel fuera de 1 a 4 rechaza la carga entera y ya no solo la fila.
    # Hasta ese cambio decía «Cada estudiante lleva un nivel de 1 a 4 en cada PI. No escriba 0. Una celda vacía, un 0 o un nivel fuera de 1 a 4 puede dejar fuera la fila completa de ese estudiante.».
    # Cambio del 2026-12-10 (spec 023, G1-147, FR-196 y J-179). La línea pasó a la de arriba. Hasta ese cambio decía «Si un estudiante no tiene nivel, deje su celda vacía y no escriba 0. Un 0 o un nivel fuera de 1 a 4 deja fuera la fila completa de ese estudiante.».
    Y dice «Cada estudiante lleva un nivel de 1 a 4 en cada PI. Una celda vacía puede dejar fuera la fila completa de ese estudiante. Un 0 o un nivel fuera de 1 a 4 rechaza el archivo completo.»
    Y sigue diciendo «El nombre de cada columna es ABET SO y el código del PI, con un espacio y el corchete que agrega Blackboard. No lleve guion ni palabras entre el código y el corchete.»

  @spec020 @corte1 @US-224 @delegado_a_vitest
  Escenario: El consejo de las filas con un nivel fuera de 1 a 4 dice «nivel»
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada, con 12 filas rechazadas por NIVEL_FUERA_DE_ESCALA
    Cuando abre «Resultado de la carga» de esa carga
    Entonces «Qué corregir» dice «Algunas filas traen un nivel fuera de 1 a 4. Si registró la nota sobre 20, conviértala al nivel de 1 a 4 de la rúbrica del curso.»

  @spec020 @corte1 @US-224
  Esquema del escenario: El aviso de puntaje llama niveles a los valores de 1 a 4
    Dado una copia de "sintetico_20262_450002_410.xlsx" cuya columna del PI 5.3 declara "<encabezado>"
    Cuando el docente410@example.invalid la sube a la 410 de 450002
    Entonces la constancia trae el aviso PUNTAJE_MAXIMO_DISTINTO del PI 5.3 con el mensaje «PI 5.3. La columna declara <declara> y sus niveles están entre 1 y 4. Se cargó igual.»

    Ejemplos:
      | encabezado                                 | declara                                     |
      | ABET SO5.3 [Total Pts: 4.5 Score] \|9000053 | 4,5 puntos                                  |
      | ABET SO5.3 [Total Pts: 1 Score] \|9000053   | 1 punto                                     |
      | ABET SO5.3 [Total Pts: 0 Score] \|9000053   | un puntaje máximo que el sistema no admite, |
