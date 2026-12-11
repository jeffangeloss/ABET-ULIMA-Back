# language: es
#
# Escenarios de aceptación de US-300 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta), del cambio del
# 2026-12-11 (J-181, enmienda de J-161). «Cómo va su sección» suma, antes de la tabla de niveles, la tarjeta del logro de
# cada PI que P6 «Mis logros» ya dibuja, sin «Sección N de CÓDIGO» en su primera línea, porque toda la página de P4 es de
# una sección. La rejilla de cuadritos no vuelve.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con tests/spec021/barra_del_logro.test.tsx y la
#   respuesta simulada de la ruta 13, y el que lleva @playwright lo prueba Playwright en e2e/p4_pestanas.spec.ts del
#   Front con la API simulada.
# - «La tarjeta del logro» es TarjetaDelLogro de src/componentes/LogroDelPi.tsx del Front, la que comparten P4 y P6. Trae
#   la primera línea del PI, la frase de los alumnos que faltaron cuando corresponde, «Instrumento: …», la barra del
#   logro con la línea de la meta y «Meta M %», y el reparto por nivel con su barra apilada.
# - La 412 de 450002 da 9, 6 y 10 de 11 en 5.1, 5.2 y 5.3, con la meta de 80 % (spec 015), así que 5.2 queda en
#   54,5 % (6 de 11) y le faltan 3 alumnos.
# - «Un PI sin calificaciones» es el 5.1 con los cuatro niveles en 0 y 11 alumnos sin evidencia. «Un PI sin meta» es el
#   5.2 con la meta, el estado y las cifras de alumnos que faltan en null. La tarjeta no dibuja ni la barra del logro, ni
#   la línea de la meta, ni «Meta M %» en esos dos casos.
# - «La 410 en ámbar» es la respuesta R-PRUEBA-SEMAFORO de la 410 de 450002, con la meta de 80 % y el corte de 75 %, en
#   la que 5.3 tiene 7 de 9 (77,8 %), en ámbar, y 2 alumnos sin evidencia.

Característica: «Cómo va su sección» suma la tarjeta del logro de cada PI
  Como profesor, quiero ver en «Cómo va su sección» la tarjeta del logro de cada PI, la misma de «Mis logros», para leer
  en una barra con su meta si mi sección llegó y cuántos alumnos le faltaron, sin buscarlo en la tabla.

  @spec021 @corte1 @US-300 @delegado_a_vitest
  Escenario: Un PI debajo de la meta dibuja la frase de los alumnos que faltaron, la barra con su meta y una línea sin «Sección»
    Dado la respuesta simulada de la 412 de 450002 con la meta de 80 %
    Cuando se dibuja «Cómo va su sección» con ella
    Entonces la tarjeta de 5.2 dice en su primera línea «5.2 · 54,5 % (6 de 11) · Debajo de la meta» y, debajo, «Le faltaron 3 alumnos para llegar a la meta.»
    Y la tarjeta de 5.2 trae «Meta 80 %» y una barra con el nombre «Logro 54,5 %, meta 80 %, debajo de la meta», llena hasta 54,5 % y con la línea de la meta en 80 %
    Y la tarjeta de 5.2 trae una sola barra de niveles y no dice «Sección»
    Y la tarjeta de 5.1, que llega a la meta, no escribe «Le faltó» ni «Le faltaron»
    Y el relleno de la barra de 5.2 es ámbar (#b45309), su línea de la meta es #0f172a y el relleno de la barra de 5.1 es verde (#047857)

  @spec021 @corte1 @US-300 @delegado_a_vitest
  Esquema del escenario: Un PI <caso> escribe su texto y no dibuja ninguna barra de 0 %
    Dado la respuesta simulada de la 412 de 450002 con un PI <caso>
    Cuando se dibuja su tarjeta del logro
    Entonces la primera línea de la tarjeta dice «<texto>»
    Y la tarjeta no dibuja la barra del logro, ni la línea de la meta, ni ninguna barra con role img
    Y ninguna cifra de la tarjeta dice «0,0 %» ni «0 %», y no lleva «Meta M %»

    Ejemplos:
      | caso               | texto                                               |
      | sin calificaciones | 5.1 · Sin calificaciones (11 alumnos sin evidencia) |
      | sin meta           | 5.2 · 54,5 % (6 de 11) · Sin meta definida          |

  @spec021 @corte1 @US-300 @delegado_a_vitest
  Escenario: Un PI sin meta y con alumnos sin evidencia escribe el mismo porcentaje sobre el total en su tarjeta y en la tabla
    Dado un PI 5.2 sin meta, con 6 logrados de 11 calificados y 1 alumno sin evidencia, y un PI 5.1 sin calificaciones
    Cuando se dibuja «Cómo va su sección» con ellos
    Entonces la tarjeta de 5.2 dice «50,0 % del total (6 de 12)» y la celda «% sobre el total» de su fila de la tabla dice «50,0 %»
    Y la celda «% sobre el total» de 5.1 dice «Sin dato»
    Y ni la fila ni la tarjeta de 5.1 escriben «0,0 %» ni «0 %»

  @spec021 @corte1 @US-300 @delegado_a_vitest
  Escenario: Las dos barras llevan forced-colors:forced-color-adjust-none para que el alto contraste no las borre
    Dado la tarjeta del logro de 5.2 de la 412 de 450002
    Cuando se dibuja
    Entonces la barra del logro y la barra de niveles llevan la clase forced-colors:forced-color-adjust-none
    Y las barras pequeñas de la columna Logro de la tabla de niveles no la llevan

  @spec021 @corte1 @US-300 @delegado_a_vitest
  Escenario: P6 conserva «Sección N de CÓDIGO» en la primera línea de cada PI con los mismos datos
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada
    Cuando abre «Mis logros por Student Outcome (SO)»
    Entonces la primera línea de cada PI de «SO 5» empieza con el PI y sigue con «Sección N de CÓDIGO»
    Y la de 5.2 dice «5.2 · Sección 412 de 450002 · 54,5 % (6 de 11) · Debajo de la meta»

  # Revisión externa del 2026-12-11. La tarjeta de P6 decide el estado con en_meta, y en P4 escribía «Debajo de la meta» en
  # un PI en ámbar, las palabras que la tabla y su leyenda reservan para el rojo.
  @spec021 @corte1 @US-300 @delegado_a_vitest
  Escenario: Un PI en ámbar dice «Cerca de la meta» en su tarjeta, en su barra y en su fila, y P6 sigue diciendo «Debajo de la meta»
    Dado la respuesta simulada de la 410 en ámbar
    Cuando se dibuja «Cómo va su sección» con ella
    Entonces la tarjeta de 5.3 dice en su primera línea «5.3 · 77,8 % de los calificados (7 de 9) y 63,6 % del total (7 de 11), con 2 alumnos sin evidencia · Cerca de la meta»
    Y la barra de 5.3 se llama «Logro 77,8 %, meta 80 %, cerca de la meta» y la celda «Estado» de su fila dice «Cerca de la meta»
    Y la primera línea de cada tarjeta termina con el texto de la celda «Estado» de su fila
    Y la tarjeta de 5.3 no dice «Debajo de la meta»
    Y la misma tarjeta de 5.3 dibujada como en P6, con «Sección 410 de 450002», termina en «Debajo de la meta», su barra se llama «Logro 77,8 %, meta 80 %, debajo de la meta» y no dice «Cerca de la meta»

  @spec021 @corte1 @US-300 @playwright
  Esquema del escenario: A <ancho> px el esqueleto de «Cómo va su sección» reserva el alto de una tarjeta del logro
    Dado la API simulada con la respuesta de seis PI y la ruta 13 de la 412 de 450002 en espera
    Cuando el profesor abre «Resultado de la carga» de esa carga a <ancho> px de ancho
    Entonces el esqueleto de «Cómo va su sección» dibuja tres cajas de tarjeta del logro y una caja de la tabla, y la página no se desplaza a lo ancho
    Y cuando la ruta 13 responde, el alto de cada caja de tarjeta difiere en menos de 24 px del alto de la tarjeta real de 4.2
    Y el esqueleto desaparece y la página sigue sin desplazarse a lo ancho

    Ejemplos:
      | ancho |
      | 375   |
      | 1100  |
