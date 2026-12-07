# language: es
#
# Escenarios de aceptación de BR-R17-08 (cambio del 2026-12-06, propuesta) de la spec 001, historia US-15. La tabla de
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
#   su filtro. La última fila de la plantilla es la 184, y su formato (bordes sin línea inferior y formato numérico
#   General en B a F) lo copia cada fila nueva.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: El R-17 amplía la tabla de estudiantes cuando la carga trae más de 142 mediciones
  Como profesor de una sección con muchos estudiantes, quiero que mi R-17 traiga a todos mis estudiantes, para
  entregar el reporte completo en lugar de recibir un error por el tamaño de mi sección.

  Antecedentes:
    Dado una base desechable de la spec 008 con el plan de 5643 en 2026-1 para "IND" con el PI 6.1, el instrumento «Portafolio 3» y la descripción "Texto de prueba del Portafolio 3"
    Y "docente701@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR"

  @US-15 @corte1
  Esquema del escenario: Más de 142 mediciones amplían la tabla hacia abajo
    Dado la carga PUBLICADA inventada de la 701 con <estudiantes> estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la descarga responde 200 con el libro
    Y Tabla26 y su filtro cubren B42:F<ultima>
    Y las filas 43 a <ultima> traen en B, C, E y F el SO 6, el PI 6.1, el código y el nivel de cada estudiante, en el orden de la carga
    Y las filas 185 a <ultima> tienen el formato de la fila 184
    Y la fila <siguiente> no tiene valores ni formato
    Y el libro se vuelve a abrir y a guardar sin error

    Ejemplos:
      | estudiantes | ultima | siguiente |
      | 143         | 185    | 186       |
      | 300         | 342    | 343       |

  @US-15 @corte1
  Escenario: 142 mediciones dejan la tabla en su rango original
    Dado la carga PUBLICADA inventada de la 701 con 142 estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la descarga responde 200 con el libro
    Y Tabla26 y su filtro cubren B42:F184
    Y la fila 185 no tiene valores ni formato

  @US-15 @corte1
  Escenario: Cinco PI con 40 estudiantes llenan 200 filas con la tabla corrida por los bloques ampliados
    Dado la carga PUBLICADA inventada de la 410 de 450002 con 5 PI y 40 estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la descarga responde 200 con el libro
    Y Tabla26 y su filtro cubren B46:F246
    Y la tabla trae 200 filas, 40 por cada PI, en el orden de los PI y de la carga
    Y las filas 189 a 246 tienen el formato de la fila 188

  @US-15 @corte1
  Escenario: Seis PI con 40 estudiantes llenan 240 filas con la tabla corrida por los bloques ampliados
    Dado la carga PUBLICADA inventada de la 410 de 450002 con 6 PI y 40 estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la descarga responde 200 con el libro
    Y Tabla26 y su filtro cubren B48:F288
    Y la tabla trae 240 filas, 40 por cada PI, en el orden de los PI y de la carga
    Y las filas 191 a 288 tienen el formato de la fila 190

  @US-15 @corte1
  Escenario: Más de seis PI siguen sin R-17
    Dado la carga PUBLICADA inventada de la 410 de 450002 con 7 PI y 2 estudiantes y su análisis declarado
    Cuando el profesor descarga el R-17 de esa carga
    Entonces la respuesta es 422 con detail "La sección supera las filas de la plantilla del R-17."
    Y la respuesta no trae ningún archivo adjunto
