# language: es
#
# Escenarios de aceptación de US-92 de la spec 009-resumen-del-curso (épica EP-09, propuesta).
#
# Retirada del 2026-12-09, spec 011. P8 «Resumen del curso» pasa a replicar «Resumen Curso» del tablero de Stefanny
# Montaño con la ruta 28, con tarjetas, torta, barra al 100 % y los profesores de cada sección, así que quedan retirados
# los escenarios «P8 escribe las cifras del curso con su barra de dos tramos», «P8 trae una fila por sección con su barra
# y la línea de la meta», «P8 no muestra profesores ni ordena por resultado», «P8 marca las cifras provisionales», «P8 de
# un curso sin cargas no dibuja barras de 0 %» y «P8 a 375 px no se desplaza a lo ancho y se recorre con teclado». Los
# reemplazan US-180 y US-181 de specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature. Este archivo
# conserva el escenario del enlace en el menú, que sigue vigente.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - El escenario de pantalla lo prueba Vitest en el Front y lleva @delegado_a_vitest.

Característica: Pantalla del resumen del curso
  Como coordinación de Química General, quiero llegar a P8 desde el menú y desde cada curso de P7, para ubicar qué
  secciones necesitan un plan de acción. Lo que P8 dibuja lo describen US-180 y US-181 de la spec 011.

  @spec009 @corte1 @US-92 @delegado_a_vitest
  Escenario: Solo la coordinación ve el enlace al resumen del curso en el menú
    Dado una sesión de coordinador.quimica@example.invalid y otra de docente701@example.invalid
    Cuando cada una abre el menú
    Entonces la coordinación ve «Resumen del curso» y el profesor no
    Y P7 de la coordinación enlaza cada curso con su P8
