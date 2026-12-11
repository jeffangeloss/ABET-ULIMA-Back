# language: es
#
# Escenarios de aceptación de US-301 de la spec 022-r18-oficial, que nace de la enmienda J-185 del 2026-12-11. El R-17 es el
# reporte de medición de los indicadores de desempeño (performance indicators, PI) de una sección. Jefferson pide que el
# recuadro «Código / Fecha / Versión» del R-18 pase a la fecha 11/12/2026 y a la versión 3, y que el R-17 lo lleve también
# «porque tiene que tener sentido». El R-17 que genera la app nunca tuvo recuadro, porque la plantilla de Ambiental
# (plantillas/R017_ambiental_general.xlsx) no lo trae, así que US-301 lo agrega y no lo actualiza. El código del formato,
# SIG-01-3-FI-R-17, sale de los R-17 oficiales de Industrial, que lo traen en la cabecera.
#
# El recuadro del R-17 reusa abet_carga/forma_r18.py, que reinyecta la forma que openpyxl pierde al guardar, con su propio
# fragmento plantillas/R017_forma.xml y la hoja «Cursos de Carrera». La forma va de H1 a I4, junto al logotipo de B1 a B4 y
# sobre la fila 5 de «Facultad de Ingeniería», y termina en el borde derecho de la columna I. La fecha del recuadro es la de la
# versión del formato y no la del reporte, y ninguna celda del R-17 cambia.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, estudiantes del rango 99000001
# a 99000099, periodo 2026-2, carrera AMB (Ingeniería Ambiental) y los cursos 999001 (secciones 901 a 903) y 999002 (una
# sola sección, la 901). La forma trae solo los tres textos fijos del formato, sin datos de personas.
#
# Vocabulario de los pasos.
# - La ruta 7 es GET /api/cargas/{carga_id}/r17.xlsx (app/rutas/cargas.py), que entrega el R-17 de una carga a quien puede
#   leer su sección. La ruta 19 es GET /api/resumen-curso/r17.zip (app/rutas/resumen_curso.py), que entrega en un .zip el R-17
#   de cada sección con su R-17 listo a la cuenta COORDINADOR.
# - Las filas y columnas se nombran con letra y número de Excel, desde la fila 1.

Característica: El R-17 lleva el recuadro de identificación del formato en su versión 3

  @spec022 @corte2 @US-301
  Escenario: El R-17 de la sección 901 de 999002 trae el recuadro de la versión 3 junto a la cabecera
    Dado que la sección 901 de 999002 tiene la carga 601 PUBLICADA y su declaración vigente 801
    Cuando el profesor de esa sección descarga su R-17 por la ruta 7
    Y la prueba relee el zip del R-17
    Entonces el dibujo de la hoja "Cursos de Carrera" trae el logotipo y exactamente un xdr:sp
    Y esa forma del R-17 dice, en tres renglones, "Código: SIG-01-3-FI-R-17", "Fecha: 11/12/2026" y "Versión: N° 3"
    Y su ancla va de la columna H, fila 1, a la columna I, fila 4, de la hoja "Cursos de Carrera"
    Y la hoja "Constancia" no tiene dibujo asociado
    Y openpyxl vuelve a abrir el R-17, conserva el logotipo y el zip no repite ningún nombre de parte

  @spec022 @corte2 @US-301
  Escenario: Cada R-17 del .zip del curso trae el recuadro de la versión 3
    Dado que 999001 tiene en 2026-2 las secciones 901 y 902 con su R-17 listo
    Cuando la coordinación descarga el .zip de los R-17 de 999001 por la ruta 19
    Entonces el .zip trae un R-17 por cada una de las secciones 901 y 902
    Y cada R-17 del .zip trae exactamente una forma, con "Código: SIG-01-3-FI-R-17", "Fecha: 11/12/2026" y "Versión: N° 3"

  # El R-17 no tenía dibujo con forma, y Excel ofrece reparar un dibujo mal formado y puede descartarlo entero, con el
  # logotipo incluido. La prueba con LibreOffice no basta. Si Excel repara, la forma pasa a texto en H1:I4 con borde, y ese
  # cambio reescribe este escenario.
  @spec022 @corte2 @US-301 @manual_local
  Escenario: Microsoft Excel de la Mac abre el R-17 sin pedir reparación y muestra el recuadro sin tapar la cabecera
    Dados un R-17 de un PI, uno de seis PI y uno con la franja PROVISIONAL, generados en la base local
    Cuando cada uno se abre en Microsoft Excel de la Mac
    Entonces ninguno ofrece reparar el libro
    Y el recuadro se ve en H1:I4 junto al logotipo, sin tapar el título, la franja ni la tabla
