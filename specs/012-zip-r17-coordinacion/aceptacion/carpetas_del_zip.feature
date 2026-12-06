# language: es
#
# Escenarios de aceptación de US-110 de la spec 012-zip-r17-coordinacion (épica EP-12, propuesta). Una sola función
# pura (propuesta, abet_carga/r17_zip.py) arma la ruta de cada entrada del .zip, con la estructura provisional de D-62,
# para que cada subida al Portafolio de Medición cree la misma rama de carpetas y reemplace solo los archivos de igual
# nombre.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - El escenario del R-17 definitivo crea en la base desechable un conjunto de reglas de Industrial APROBADO y completo
#   (tests/cargas_de_prueba.conjunto_aprobado()), publica la 701 con él y pide la ruta 19, así que el nombre sin sufijo sale
#   de r17.generar() y no de una bandera escrita en el paso.
# - «Se arma la entrada» llama a la función con el periodo, el código y el nombre de la asignatura, el número de la
#   sección y el nombre del R-17 que da r17._nombre(), sin base ni archivos.
# - Los nombres de asignatura con caracteres raros son inventados para la prueba y no salen del catálogo.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: Carpetas y nombres de las entradas del .zip
  Como coordinación, quiero que el .zip traiga una carpeta por periodo, curso y sección con nombres estables, para que
  Blackboard cree la misma rama de carpetas en cada subida.

  @spec012 @US-110
  Escenario: La entrada lleva el periodo, el curso y la sección, y el nombre del R-17 de la ruta 7
    Dado el periodo 2026-1, la asignatura 5643 «Química General», la sección 701 y el R-17 R017_5643_701_2026-1_PROVISIONAL.xlsx
    Cuando se arma la entrada
    Entonces la entrada es «2026-1/5643 Química General/Sección 701/R017_5643_701_2026-1_PROVISIONAL.xlsx»
    Y el nombre se guarda en NFC y zipfile lo marca como UTF-8 por la tilde

  @spec012 @US-110
  Esquema del escenario: El nombre de la asignatura se limpia para que sea una carpeta válida
    Dado el periodo 2026-1, la asignatura 9999 «<nombre>», la sección 701 y el R-17 R017_9999_701_2026-1.xlsx
    Cuando se arma la entrada
    Entonces la carpeta del curso es «<carpeta>»
    Y la entrada no empieza con «/», no trae «\» y ninguna de sus partes entre «/» es «..»

    Ejemplos:
      | nombre                          | carpeta                         |
      | Física / Química                | 9999 Física Química             |
      | Ética: teoría y práctica        | 9999 Ética teoría y práctica    |
      | ¿Qué es *esto*?                 | 9999 ¿Qué es esto               |
      | Curso con punto final.          | 9999 Curso con punto final      |
      | ../../salir                     | 9999 .. .. salir                |

  @spec012 @US-110
  Escenario: Un nombre largo se corta sin perder el código
    Dado la asignatura 9999 con un nombre inventado de 150 letras
    Cuando se arma la entrada de la sección 701 en 2026-1
    Entonces la carpeta del curso tiene 100 caracteres (propuesta) y empieza con «9999 »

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
    Entonces ninguna entrada trae un correo, «Profesor Inventado» ni un número de ocho cifras
    Y la 701 lleva una sola carpeta «Sección 701»

  @spec012 @US-110
  Escenario: Un R-17 definitivo lleva el nombre sin sufijo
    Dado la 701 de 5643 en 2026-1 publicada con un conjunto de reglas de Industrial aprobado, creado en la prueba, y con su declaración vigente
    Cuando coordinador.quimica@example.invalid pide el .zip de 5643 en 2026-1
    Entonces la respuesta es 200 con el tipo application/zip
    Y las entradas del .zip son «2026-1/5643 Química General/Sección 701/R017_5643_701_2026-1.xlsx»
    Y la hoja «Constancia» de esa entrada dice «OFICIAL» en el carácter del R-17
