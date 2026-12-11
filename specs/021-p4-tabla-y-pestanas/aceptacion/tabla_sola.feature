# language: es
#
# Escenarios de aceptación de US-242 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta). «Cómo va su sección»
# muestra solo la tabla de niveles por PI, con sus leyendas y el aviso de rechazos, sin las tarjetas de la meta de la
# spec 015 ni su rejilla de cuadritos.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de la ruta 13, y los
#   que llevan @playwright los prueba Playwright en e2e/ del Front con la API simulada.
# - La respuesta simulada de seis PI es una carga inventada de Ambiental con 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3, meta de
#   80 % y CORTE_ROJO pendiente.
# - El texto de la franja provisional es el de franjaProvisional() de src/servicios/formato.ts, sin cambios (J-161).
# - La respuesta de seis PI trae un 4.2 con la frase de los alumnos que faltaron, y desde el 2026-12-11 el esqueleto reserva tres cajas con el
#   alto de esa tarjeta (EsqueletoDeComoVa de src/pantallas/ResultadoCarga.tsx del Front).
#
# Cambio del 2026-12-11 (spec 021, J-181, US-300). Este archivo conserva su nombre, pero «Cómo va su sección» ya no muestra
# solo la tabla. Suma antes de ella la tarjeta del logro de cada PI, la de P6 sin «Sección N de CÓDIGO», y la rejilla de
# cuadritos no vuelve. El primer párrafo de esta cabecera decía «muestra solo la tabla de niveles por PI, con sus leyendas y
# el aviso de rechazos, sin las tarjetas de la meta de la spec 015 ni su rejilla de cuadritos». Los escenarios de la tarjeta
# del logro están en barra_del_logro.feature. Cuatro escenarios de este archivo cambian de título y de pasos, cada uno con
# su comentario fechado, y los otros dos siguen como estaban.

# Cambio del 2026-12-11 (spec 021, J-181). La característica decía ««Cómo va su sección» muestra solo la tabla de niveles», y
# su descripción, «Como profesor, quiero que «Cómo va su sección» muestre la tabla de niveles por PI sin las tarjetas de la
# meta ni sus cuadritos, para leer el resultado de mi sección en un solo lugar».
Característica: «Cómo va su sección» muestra la tarjeta del logro de cada PI y la tabla de niveles
  Como profesor, quiero que «Cómo va su sección» muestre la tarjeta del logro de cada PI y la tabla de niveles, sin los
  cuadritos de la meta, para leer el resultado de mi sección en un solo lugar.

  # Cambio del 2026-12-11 (spec 021, J-181). Antes de la tabla va la lista de tarjetas del logro. El título decía ««Cómo va su
  # sección» muestra solo la tabla y sus leyendas», y su paso, «Entonces «Cómo va su sección» no tiene tarjetas de la meta, ni
  # rejilla de cuadritos, ni la lista «Leyenda de los cuadritos», ni la lista «La meta de cada Indicador de Desempeño (PI)»».
  @spec021 @corte1 @US-242 @delegado_a_vitest
  Escenario: «Cómo va su sección» muestra la barra del logro de cada PI y la tabla con sus leyendas
    Dado la respuesta simulada de seis PI publicada
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces «Cómo va su sección» no tiene tarjetas de la meta ni rejilla de cuadritos
    Y su única lista, «El logro de cada Indicador de Desempeño (PI) frente a la meta», trae una tarjeta del logro por PI, de 4.1 a 5.3, en ese orden
    Y cada tarjeta dibuja su barra con el nombre «Logro …» y su primera línea no dice «Sección»
    Y la lista va antes de la tabla «Niveles y semáforo por PI», que tiene seis filas, de 4.1 a 5.3, en ese orden
    Y debajo de la tabla se lee «Verde: el logro llega a la meta de 80 %. Rojo: todavía no llega.»

  @spec021 @corte1 @US-242 @delegado_a_vitest
  Esquema del escenario: Lo provisional se dice en la leyenda de la tabla y no en un recuadro aparte
    Dado la respuesta simulada de la 410 de 450002 con <reglas>
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces entre la tabla de niveles y la leyenda del semáforo <provisional>
    Y «Cómo va su sección» no tiene un recuadro de aviso para lo provisional

    Ejemplos:
      | reglas                                                   | provisional                                                                                                                         |
      | R-2026-BORRADOR en BORRADOR                              | se lee «Resultados provisionales. Las reglas de la carrera aún no están aprobadas.»                                                   |
      | reglas APROBADAS con un parámetro pendiente              | se lee «Resultados provisionales. Las reglas de la carrera están aprobadas, pero no definen todos los parámetros que usan estos resultados.» |
      | reglas APROBADAS con todos sus parámetros                | no se lee ningún texto de resultados provisionales                                                                                   |

  @spec021 @corte1 @US-242 @delegado_a_vitest
  Escenario: El aviso de rechazos va antes de la tabla de niveles
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada, con 12 filas rechazadas por NIVEL_FUERA_DE_ESCALA
    Cuando abre «Resultado de la carga» de esa carga
    Entonces dentro de «Cómo va su sección», antes de la tabla de niveles, un aviso dice «Faltan 12 alumnos en este resultado, porque sus filas se rechazaron por el nivel. Están en «Rechazos».»

  # Cambio del 2026-12-11 (spec 021, J-181). El esqueleto reserva tres tarjetas del logro y la caja de la tabla. El título decía
  # «Mientras la ruta 13 responde, el esqueleto es una sola caja», y sus pasos, «Entonces «Cómo va su sección» dibuja un esqueleto
  # de una sola caja, ocupado para los lectores de pantalla, que anuncia «Cargando cómo va su sección»» y «Y el esqueleto no
  # dibuja tres cajas ni la forma de una tarjeta».
  @spec021 @corte1 @US-242 @delegado_a_vitest
  Escenario: Mientras la ruta 13 responde, el esqueleto reserva tres tarjetas del logro y la tabla
    Dado la respuesta de la ruta 13 de la 412 de 450002 en espera
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces «Cómo va su sección» dibuja un esqueleto ocupado para los lectores de pantalla, con aviso en vivo educado, que anuncia «Cargando cómo va su sección» solo para ellos
    Y el esqueleto dibuja, en este orden, tres cajas con la forma de la tarjeta del logro y una caja de la tabla, todas ocultas al lector de pantalla
    Y todavía no dibuja ninguna tarjeta del logro ni la tabla de niveles

  # Cambio del 2026-12-11 (spec 021, J-181). La tarjeta del logro de P4 es la de P6, así que P6 conserva su primera línea. El
  # título decía «Quitar las tarjetas de P4 no cambia Mis logros», y el escenario no traía el paso «Y la primera línea de cada PI
  # sigue con «Sección 412 de 450002»».
  @spec021 @corte1 @US-242 @delegado_a_vitest
  Escenario: La barra del logro de P4 no cambia Mis logros
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada
    Cuando abre «Mis logros por Student Outcome (SO)»
    Entonces la fila de 5.2 dice «Le faltaron 3 alumnos para llegar a la meta.»
    Y las filas de 5.1 y 5.3 no escriben ninguna frase de alumnos
    Y la primera línea de cada PI sigue con «Sección 412 de 450002»

  # Cambio del 2026-12-11 (spec 021, J-181). El título decía «A 375 y 1100 px «Cómo va su sección» no tiene tarjetas y la página no
  # se desplaza a lo ancho», y su paso, «Entonces «Cómo va su sección» no tiene tarjetas de la meta ni rejilla de cuadritos».
  @spec021 @corte1 @US-242 @playwright
  Escenario: A 375 y 1100 px «Cómo va su sección» dibuja la barra del logro y la página no se desplaza a lo ancho
    Dado la API simulada con la respuesta de seis PI
    Cuando el profesor abre «Resultado de la carga» de esa carga a 375 y a 1100 px de ancho
    Entonces «Cómo va su sección» dibuja seis tarjetas del logro, sin tarjetas de la meta ni rejilla de cuadritos
    Y la barra de cada tarjeta cabe dentro de su caja
    Y la tabla de niveles se desplaza dentro de su región y la página no se desplaza a lo ancho
