# language: es
#
# Escenarios de aceptación de US-110 de la spec 012-zip-r17-coordinacion (épica EP-12, propuesta). Una sola función
# pura (propuesta, abet_carga/r17_zip.py) arma la ruta de cada entrada del .zip, para que cada subida al Portafolio de
# Medición cree las mismas carpetas y reemplace solo los archivos de igual nombre.
#
# Enmienda del 2026-12-15. D-62 se cierra con el correo y la captura 4 de Claudia León. El .zip ya no trae la carpeta del
# periodo ni la del curso, porque se sube con «Cargar paquete ZIP» estando dentro de la carpeta del curso, y cada sección
# va en una carpeta con solo su número (410/), como en la captura. El .zip se llama como la carpeta del curso, con el
# código y el nombre en mayúsculas, y otra función pura del mismo módulo arma ese nombre. Hasta el 2026-12-15 la entrada
# era AAAA-C/CODIGO Nombre/Sección NNN/ y la limpieza se probaba sobre la carpeta del curso.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - El escenario del R-17 definitivo crea en la base desechable un conjunto de reglas de Industrial APROBADO y completo
#   (tests/cargas_de_prueba.conjunto_aprobado()), publica la 701 con él y pide la ruta 19, así que el nombre sin sufijo sale
#   de r17.generar() y no de una bandera escrita en el paso.
# - «Se arma la entrada» llama a la función con el periodo, el código de la asignatura, el número de la sección y el
#   nombre del R-17 que da r17._nombre(), sin base ni archivos (enmienda del 2026-12-15, antes también con el nombre de
#   la asignatura, que ahora va solo al nombre del .zip).
# - «Se arma el nombre del .zip» llama a la función del nombre con el código y el nombre de la asignatura, sin base.
# - Los nombres de asignatura con caracteres raros son inventados para la prueba y no salen del catálogo.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: Carpetas y nombres de las entradas del .zip
  Como coordinación, quiero que el .zip traiga en su raíz una carpeta por sección con nombres estables, como el interior de
  la carpeta del curso en el Portafolio, para que Blackboard cree las mismas carpetas en cada subida.

  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). El título decía «La entrada lleva el periodo, el curso y la sección, y el
  # nombre del R-17 de la ruta 7», la entrada era «2026-1/5643 Química General/Sección 701/R017_5643_701_2026-1_PROVISIONAL.xlsx»
  # y el último paso decía «Y el nombre se guarda en NFC y zipfile lo marca como UTF-8 por la tilde».
  @spec012 @US-110
  Escenario: La entrada lleva solo la sección y el nombre del R-17 de la ruta 7
    Dado el periodo 2026-1, la asignatura 5643 «Química General», la sección 701 y el R-17 R017_5643_701_2026-1_PROVISIONAL.xlsx
    Cuando se arma la entrada
    Entonces la entrada es «701/R017_5643_701_2026-1_PROVISIONAL.xlsx»
    Y la entrada no empieza con «2026-1/» ni con «5643 »

  @spec012 @US-110
  Escenario: El .zip se llama como la carpeta del curso, en mayúsculas
    Dado la asignatura 5643 «Química General»
    Cuando se arma el nombre del .zip
    Entonces el nombre es «5643 QUÍMICA GENERAL.zip»
    Y el nombre está en NFC

  @spec012 @US-110
  Escenario: Las secciones van en la raíz del .zip en orden de número
    Dado los R-17 de las secciones 1001, 9 y 701 de 9999 en 2026-1
    Cuando se arma el .zip
    Entonces las entradas son «9/R017_9999_9_2026-1.xlsx», «701/R017_9999_701_2026-1.xlsx» y «1001/R017_9999_1001_2026-1.xlsx», en ese orden

  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). El título decía «El nombre de la asignatura se limpia para que sea una
  # carpeta válida», se armaba la entrada y se comparaba la carpeta del curso, con «9999 Física Química» como primer ejemplo.
  @spec012 @US-110
  # «9999 ¿QUÉ ES ESTO.zip» y «9999 .. .. SALIR.zip» salen de la ruta 19 en filename*, pero quedan fuera de la lista cerrada
  # de P7 (J-193), así que el navegador los guarda con el respaldo R017_9999_AAAA-C.zip.
  Esquema del escenario: El nombre de la asignatura se limpia para que sea un nombre de archivo válido
    Dado la asignatura 9999 «<nombre>»
    Cuando se arma el nombre del .zip
    Entonces el nombre es «<nombre_del_zip>»
    Y el nombre no trae «/» ni «\», no empieza con «.» y no tiene un punto ni un espacio antes de «.zip»

    Ejemplos:
      | nombre                          | nombre_del_zip                      |
      | Física / Química                | 9999 FÍSICA QUÍMICA.zip             |
      | Ética: teoría y práctica        | 9999 ÉTICA TEORÍA Y PRÁCTICA.zip    |
      | ¿Qué es *esto*?                 | 9999 ¿QUÉ ES ESTO.zip               |
      | Curso con punto final.          | 9999 CURSO CON PUNTO FINAL.zip      |
      | ../../salir                     | 9999 .. .. SALIR.zip                |
      | Ingeniería de la Straße         | 9999 INGENIERÍA DE LA STRASSE.zip   |

  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). Se armaba la entrada de la sección 701 en 2026-1 y se medía la carpeta del
  # curso.
  @spec012 @US-110
  Escenario: Un nombre largo se corta sin perder el código
    Dado la asignatura 9999 con un nombre inventado de 150 letras «ß»
    Cuando se arma el nombre del .zip
    Entonces el nombre tiene 100 caracteres (propuesta) antes de «.zip» y empieza con «9999 SS»
    Y el corte se hace después de pasar a mayúsculas

  @spec012 @US-110
  Escenario: Dos descargas traen los mismos nombres en el mismo orden
    Dado la 701 y la 702 de 5643 en 2026-1 con su R-17 listo
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1 dos veces
    Entonces las dos traen las mismas entradas en el mismo orden
    Y la prueba no compara los bytes, porque openpyxl escribe la hora en cada libro

  @spec012 @US-110
  Escenario: Ninguna carpeta ni archivo trae datos de personas
    Dado la 701 y la 702 de 5643 en 2026-1 con su R-17 listo y dos profesores en la 701
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces ningún nombre de entrada ni el nombre del .zip traen un correo, «Profesor Inventado» ni un número de ocho cifras
    Y la 701 lleva una sola carpeta «701»
  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). Los pasos decían «ninguna entrada trae un correo…» y «la 701 lleva una sola
  # carpeta «Sección 701»». El contenido de cada R-17 sigue con los datos de personas que ya entrega la ruta 7 (D-65).

  @spec012 @US-110
  Escenario: Un R-17 definitivo lleva el nombre sin sufijo
    Dado la 701 de 5643 en 2026-1 publicada con un conjunto de reglas de Industrial aprobado, creado en la prueba, y con su declaración vigente
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la respuesta es 200 con el tipo application/zip
    Y las entradas del .zip son «701/R017_5643_701_2026-1.xlsx»
  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). La entrada era «2026-1/5643 Química General/Sección 701/R017_5643_701_2026-1.xlsx».
    Y la hoja «Constancia» de esa entrada dice «OFICIAL» en el carácter del R-17
