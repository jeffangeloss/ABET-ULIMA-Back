# language: es
#
# Escenarios de aceptación de US-245 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta). Las guías del
# profesor y los documentos del Front describen P4 con la tabla sola, la descripción y las cifras de cada PI y las
# pestañas, y la columna centrada.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueban tests/spec013/guia_del_profesor_ambiental.test.ts,
#   tests/spec017/guias_docentes.test.ts y tests/spec020/documentos.test.ts del Front.
# - El cotejo de una guía busca cada texto entre «» de la guía en src/ del Front (tests/spec008/cotejo_guia.ts).
#
# Cambio del 2026-12-11 (spec 021, J-181, US-300). Donde esta cabecera dice «con la tabla sola», vale la barra del logro de
# cada PI antes de la tabla. El escenario de la guía de Ambiental cambia de título y de pasos, y se suma el de los documentos
# del Front, cuyas pruebas están en tests/spec021/documentos.test.ts, y la de la guía, también en
# tests/spec013/guia_del_profesor_ambiental.test.ts.
# - Cambio del 2026-12-11 (J-182 y AD-327). Las guías nombran el subtítulo «Qué mide el PI <código>», y la de
#   Ambiental dice que las cifras de cada pestaña empiezan con el mismo texto provisional que la tabla.

Característica: Las guías y los documentos describen P4 como queda
  Como profesor que se capacita con la guía de su carrera, quiero que la guía describa P4 como queda, para no buscar
  tarjetas y cuadritos que ya no existen.

  # Cambio del 2026-12-11 (spec 021, J-181). La guía describe también la barra del logro de cada PI. El título decía «La guía de
  # Ambiental describe P4 con la tabla sola, la descripción, las cifras y las pestañas», y su paso, «Y la guía dice que «Cómo va su
  # sección» muestra la tabla de niveles, sin las palabras «tarjeta» ni «cuadrito»».
  @spec021 @corte1 @US-245 @delegado_a_vitest
  Escenario: La guía de Ambiental describe P4 con la barra del logro, la tabla, la descripción, las cifras y las pestañas
    Dado docs/capacitacion/guia_ambiental.md del Front
    Cuando se coteja con src/
    Entonces el cotejo no devuelve ninguna cita sin respaldo
    Y la guía dice que «Cómo va su sección» muestra la barra del logro de cada PI del plan y, debajo, la tabla «Niveles y semáforo por PI»
    Y dice que cada barra cuenta si el PI quedó «En la meta» o «Debajo de la meta» y cuántos alumnos le faltaron para llegar a ella
    Y el apartado de resultado no dice «tarjeta», «cuadrito» ni «rejilla»
    Y dice que el análisis tiene una pestaña por PI con su estado, el subtítulo «Qué mide el PI 4.1» con la descripción del PI y sus cifras sobre los campos
    Y dice que las cifras de cada pestaña empiezan con el mismo texto provisional que la tabla

  @spec021 @corte1 @US-245 @delegado_a_vitest
  Escenario: La guía de Química sigue cierta con un solo PI
    Dado docs/capacitacion/guia_quimica.md del Front, cuya sección mide solo 6.1
    Cuando se coteja con src/
    Entonces el cotejo no devuelve ninguna cita sin respaldo
    Y la guía no dice que el análisis de 6.1 tenga pestañas
    Y dice que el análisis muestra bajo el título de 6.1 el subtítulo «Qué mide el PI 6.1»

  @spec021 @corte1 @US-245 @delegado_a_vitest
  Escenario: Los documentos del Front ya no describen las tarjetas de la meta ni la columna a la izquierda
    Dado design-system/abet-ulima/MASTER.md y docs/01-arquitectura/frontend.md del Front
    Cuando se leen después del cambio
    Entonces el MASTER.md trae la pieza «Pestañas» y la columna de lectura centrada
    Y ninguno de los dos describe las tarjetas de la meta, la leyenda de los cuadritos ni la columna alineada a la izquierda, salvo en un cambio fechado

  # Cambio del 2026-12-11 (spec 021, J-181, US-300). Escenario nuevo.
  @spec021 @corte1 @US-300 @delegado_a_vitest
  Escenario: Los documentos del Front describen la tarjeta del logro de cada PI en P4
    Dado design-system/abet-ulima/MASTER.md y docs/01-arquitectura/frontend.md del Front
    Cuando se leen después del cambio
    Entonces el MASTER.md trae la pieza «Tarjeta del logro» con `TarjetaDelLogro`, «sin la sección» y «no dibuja una barra de 0 %»
    Y la fila «Barra» del MASTER.md nombra forced-colors:forced-color-adjust-none, y su fila «Esqueleto» dice «Skeleton loader de tres tarjetas y una caja» con `EsqueletoDeComoVa`
    Y la sección 20.2 de frontend.md dice «con la tarjeta del logro de cada PI (J-181), la tabla «Niveles y semáforo por PI»» y que `EsqueletoDeComoVa` reserva tres tarjetas del logro
    Y ninguna línea sin fecha de los dos documentos describe un esqueleto de una caja
