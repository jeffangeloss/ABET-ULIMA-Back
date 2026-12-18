# language: es
#
# Escenarios de aceptación de US-375 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). indice.csv dice por cada
# evaluado su grupo, sus archivos, su nivel en cada PI y su estado, con el nivel que trajo la ruta 32 (AD-463).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-337.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 2026-2, de 11 evaluados con los PI 5.1, 5.2 y 5.3, la
# plantilla general y la asignación de US-371, con tres grupos y archivos armados en memoria.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El índice con el nivel del export publicado
  Como profesor, quiero que el paquete traiga un índice que diga, por cada evaluado, su grupo, sus archivos, su nivel en cada PI y
  su estado, para que el acreditador vaya del código al trabajo sin abrir portadas.

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: El índice empieza con el BOM de UTF-8
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y la asignación armada
    Cuando se genera indice.csv
    Entonces sus tres primeros bytes son EF BB BF
    Y no hay ninguna línea que empiece con «sep=»

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: Trae una fila por evaluado con sus columnas en orden
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y la asignación armada
    Cuando se genera indice.csv
    Entonces el encabezado trae seccion, carga, codigo, grupo, archivos, nivel_PI_5.1, nivel_PI_5.2, nivel_PI_5.3, estado, huellas y rubricas, en ese orden
    Y trae 11 filas de datos, una por evaluado

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: El nivel de cada alumno es el de la ruta 32 y un nivel sin CALIFICADO va vacío
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y la asignación armada
    Y la sección 412 de 2026-2, anterior a la regla 3, con 99000006 en los «niveles» 3, 2 y null de la ruta 32
    Cuando se genera indice.csv de cada sección
    Entonces cada una de las 11 filas de la 410 trae en nivel_PI_5.1, nivel_PI_5.2 y nivel_PI_5.3 los «niveles» de su código en la ruta 32
    Y la fila de 99000001 trae 4, 3 y 3 y la de 99000004 trae 2, 3 y 4
    Y la fila de 99000006 de la 412 trae 3 y 2 y la celda de nivel_PI_5.3 vacía

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: El evaluado sin archivo va como SIN_TRABAJO
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y 99000011 sin ningún archivo
    Cuando se genera indice.csv
    Entonces la fila de 99000011 trae el estado SIN_TRABAJO con «archivos», «huellas» y «rubricas» vacías
    Y las filas de los 10 ligados traen el estado LIGADO

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: Cada fila lleva la sección y la carga
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y la asignación armada
    Cuando se genera indice.csv
    Entonces la columna «seccion» de las 11 filas es 410
    Y la columna «carga» de las 11 filas es el carga_id de la ruta 32

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: Del código se llega al archivo y al nivel
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con 99000004 en el grupo G2 y los niveles 2, 3 y 4
    Cuando se busca 99000004 en indice.csv
    Entonces la fila trae el grupo G2 y el archivo 410/410_G2_Trabajo.pdf
    Y los niveles 2, 3 y 4

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: Después del BOM el índice trae solo caracteres ASCII
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla de prueba de 450002 con el rótulo «Bitácora» en su segunda pieza
    Y un archivo de la pieza «Bitácora» cuyo nombre original es «Evaluación_grupal.pdf»
    Cuando se genera indice.csv
    Entonces todos los bytes después de EF BB BF son ASCII
    Y la columna «archivos» nombra ese archivo por su nombre fijo del paquete, sin el nombre original ni el rótulo con tilde

  @spec027 @corte1 @US-375 @delegado_a_vitest
  Escenario: Cada fila nombra la rúbrica de medición de su trabajo, sin huella
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con G1 de 99000001 a 99000003, G2 de 99000004 a 99000006 y G3 de 99000007 a 99000010, y 99000011 sin trabajo
    Cuando se genera indice.csv
    Entonces la fila de 99000004 trae en «rubricas» 410/410_G2_Rubrica_de_medicion.xlsx
    Y la columna «huellas» no trae la huella de ninguna rúbrica
