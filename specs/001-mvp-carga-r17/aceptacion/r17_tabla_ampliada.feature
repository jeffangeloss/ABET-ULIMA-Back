# language: es
#
# Escenarios de aceptación de BR-R17-08 (cambio del 2026-12-06, propuesta, y matriz desde el 2026-12-14) de la spec 001, historia US-15. La tabla de
# estudiantes del R-17, Tabla26, trae 142 filas en la plantilla. Una carga con más de 142 mediciones la amplía hacia
# abajo en lugar de recibir el 422 de SUPERA_PLANTILLA, que queda solo para un plan de más de seis PI (cambio del
# 2026-12-07: con la decisión de Stefanny de que cada curso mida todos los PI de cada SO, el 450002 mide seis PI, y los
# bloques del reporte se amplían hasta seis). Motivo: la sección 410 de Ambiental (450002, cinco o seis PI) puede tener
# más de 28 estudiantes, y 28 por cinco PI son las 142 filas de la plantilla.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes de los rangos
# 99000000 a 99999999.
#
# Vocabulario de los pasos.
# - Los Antecedentes son los de r17_industrial.feature de la spec 008, sin la carga de la 701. La 701 de 5643 mide solo
#   el PI 6.1, así que cada estudiante aporta una medición, y la sección 410 de 450002 mide cinco, seis o siete PI, según
#   el escenario (el séptimo, el PI 1.1, solo existe en la base desechable del escenario), con el plan que el escenario registra en plan_medicion para ese ensayo.
# - «descarga el R-17 de esa carga» es GET /api/cargas/{carga_id}/r17.xlsx. Desde US-49 el R-17 sale solo con la
#   declaración vigente, que el paso de la descarga registra antes con declarar() de tests/cargas_de_prueba.py.
# - «el libro» es el .xlsx de la respuesta leído con openpyxl, y la tabla de estudiantes es Tabla26, con su rango y el de
#   su filtro.
# - Cambio del 2026-12-14 (pedido de Jefferson): la tabla es una matriz. La columna B trae el código de cada estudiante
#   una sola vez y hay una columna por PI de la carga, de la C en adelante, con el encabezado «PI 4.1» y el nivel de cada
#   estudiante en ese PI. Ya no lleva las columnas SO ni PROFESOR, el código ya no se repite por cada PI y la tabla mide
#   justo lo que trae la carga, sin filas vacías de la plantilla debajo. La tabla crece hacia abajo con los estudiantes
#   y hacia la derecha con los PI.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: El R-17 trae la tabla de estudiantes como matriz, con una fila por estudiante y una columna por PI
  Como profesor de una sección, quiero que mi R-17 traiga a cada estudiante una sola vez con su nivel en cada PI, para
  leer y entregar el reporte sin el código repetido por cada PI ni columnas vacías.

  Antecedentes:
    Dado una base desechable de la spec 008 con el plan de 5643 en 2026-1 para "IND" con el PI 6.1, el instrumento «Portafolio 3» y la descripción "Texto de prueba del Portafolio 3"
    Y "docente701@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"

  @US-15 @corte1
  Esquema del escenario: Un PI con muchos estudiantes da una fila por estudiante
    Dado la carga PUBLICADA inventada de la 701 con <estudiantes> estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la descarga responde 200 con el libro
    Y Tabla26 y su filtro cubren B42:C<ultima>
    Y los encabezados de Tabla26 son «CÓDIGO DEL ESTUDIANTE» y «PI 6.1»
    Y las filas 43 a <ultima> traen en B el código y en C el nivel de cada estudiante, en el orden de la carga
    Y la fila <siguiente> no tiene valores ni formato
    Y el libro se vuelve a abrir y a guardar sin error

    Ejemplos:
      | estudiantes | ultima | siguiente |
      | 142         | 184    | 185       |
      | 143         | 185    | 186       |
      | 300         | 342    | 343       |

  @US-15 @corte1
  Escenario: Cinco PI con 40 estudiantes dan 40 filas y cinco columnas de PI
    Dado la carga PUBLICADA inventada de la 410 de 450002 con 5 PI y 40 estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la descarga responde 200 con el libro
    Y Tabla26 y su filtro cubren B46:G86
    Y la tabla trae 40 filas, una por estudiante sin repetir el código, con el nivel de cada PI en su columna, en el orden de los PI y de la carga
    Y la fila 87 no tiene valores ni formato

  @US-15 @corte1
  Escenario: Seis PI con 40 estudiantes dan 40 filas y seis columnas de PI
    Dado la carga PUBLICADA inventada de la 410 de 450002 con 6 PI y 40 estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la descarga responde 200 con el libro
    Y Tabla26 y su filtro cubren B48:H88
    Y la tabla trae 40 filas, una por estudiante sin repetir el código, con el nivel de cada PI en su columna, en el orden de los PI y de la carga
    Y la fila 89 no tiene valores ni formato

  @US-15 @corte1
  Escenario: Más de seis PI siguen sin R-17
    Dado la carga PUBLICADA inventada de la 410 de 450002 con 7 PI y 2 estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la respuesta es 422 con detail "La sección supera las filas de la plantilla del R-17."
    Y la respuesta no trae ningún archivo adjunto
