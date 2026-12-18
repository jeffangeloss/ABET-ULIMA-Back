# language: es
#
# Escenarios de aceptación de US-380 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). El paquete trae la rúbrica de
# medición de cada trabajo, armada en el navegador con el nivel del export publicado que trajo la ruta 32 y el descriptor de ese nivel en
# la hoja del estadío del curso, y una sola rúbrica general con la hoja del estadío de cada PI (enmienda del 2026-12-18 por la decisión 6,
# D-123 provisional en la opción del sistema, AD-469 a AD-474, con D-128 cerrada). Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-343 a FR-345.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 2026-2, de 11 evaluados con los PI 5.1, 5.2 y 5.3, la sección
# 412, anterior a la regla 3, la sección 801 del curso inventado 999201 de Industrial, la ruta 32 simulada y archivos armados en memoria.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La rúbrica de medición de cada trabajo la arma el sistema
  Como profesor, quiero que el paquete traiga la rúbrica de medición de cada trabajo armada con el nivel del export publicado, para
  no llenarla a mano y para que no pueda decir otra nota que la del R-17.

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Cada trabajo de grupo trae su rúbrica con el nivel del export
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con G1 de 99000001 a 99000003, G2 de 99000004 a 99000006 y G3 de 99000007 a 99000010, y 99000004 en los niveles 2, 3 y 4
    Cuando el profesor descarga los trabajos ordenados
    Entonces el paquete trae 410/410_G1_Rubrica_de_medicion.xlsx, 410/410_G2_Rubrica_de_medicion.xlsx y 410/410_G3_Rubrica_de_medicion.xlsx
    Y la tabla de alumnos de 410_G2_Rubrica_de_medicion.xlsx trae exactamente 99000004, 99000005 y 99000006
    Y 99000004 trae 2, 3 y 4 en las columnas de los PI 5.1, 5.2 y 5.3, el mismo nivel de la ruta 32

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Un trabajo de un solo alumno lleva su código en el nombre de la rúbrica
    Dado la sección 801 de 999201 con la pieza «Informe» por ALUMNO y un archivo de esa pieza ligado solo a 99000001
    Cuando el profesor descarga los trabajos ordenados
    Entonces el paquete trae 801/801_99000001_Rubrica_de_medicion.xlsx
    Y su tabla de alumnos trae solo a 99000001

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Un nivel sin CALIFICADO va vacío en la rúbrica
    Dado la sección 412 de 2026-2, anterior a la regla 3, con 99000006 en los «niveles» 3, 2 y null de la ruta 32 y ligado a un trabajo
    Cuando el profesor descarga los trabajos ordenados
    Entonces la fila de 99000006 en su rúbrica de medición trae 3 y 2 y la celda del nivel del PI 5.3 vacía
    Y la celda «Descriptor PI 5.3» de 99000006 queda vacía

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: La rúbrica de medición trae su cabecera y su tabla, sin nombres ni tipo
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y un archivo «Alumno_Inventado_Uno_nota_18.pdf» ligado a 99000001
    Cuando se arma la rúbrica de medición de su trabajo
    Entonces su hoja «Rúbrica de medición» trae los rótulos «Asignatura», «Semestre» y «Sección»
    Y una tabla de PI con «SO», «PI», «Descripción del PI», «Estadío», «Instrumento» y «Descripción del instrumento», una fila por PI en el orden del R-17, con «Refuerzo» en «Estadío»
    Y una tabla de alumnos con «Código», «Nivel PI 5.1», «Descriptor PI 5.1», «Nivel PI 5.2», «Descriptor PI 5.2», «Nivel PI 5.3» y «Descriptor PI 5.3»
    Y ninguna celda trae «Tipo», «Alumno_Inventado_Uno» ni «nota_18»

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Esquema del escenario: Cada nivel va con el descriptor de su estadío
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con el PI 5.1 en el estadío <estadio>, los descriptores inventados «Descriptor base -1», «Descriptor base 1», «Descriptor base 2», «Descriptor base 3», «Descriptor base 4» y «Descriptor base 5» en sus niveles -1 y 1 a 5, y 99000001 con nivel <nivel> en el PI 5.1
    Cuando se arma la rúbrica de medición de su trabajo
    Entonces la celda «Nivel PI 5.1» de 99000001 trae <nivel>
    Y la celda «Descriptor PI 5.1» de 99000001 trae «<descriptor>»

    Ejemplos:
      | estadio  | nivel | descriptor         |
      | INICIAL  | 1     | Descriptor base -1 |
      | INICIAL  | 2     | Descriptor base 1  |
      | INICIAL  | 4     | Descriptor base 3  |
      | REFUERZO | 3     | Descriptor base 3  |
      | LOGRADO  | 1     | Descriptor base 2  |
      | LOGRADO  | 4     | Descriptor base 5  |

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Un PI sin estadío o sin descriptor de ese nivel deja vacío el descriptor
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con el PI 5.2 con «estadio» en null y descriptores en sus niveles 1 a 5, el PI 5.3 en REFUERZO y sin descriptores, y 99000001 con nivel 3 en los dos
    Cuando se arma la rúbrica de medición de su trabajo
    Entonces las celdas «Nivel PI 5.2» y «Nivel PI 5.3» de 99000001 traen 3
    Y las celdas «Descriptor PI 5.2» y «Descriptor PI 5.3» de 99000001 quedan vacías
    Y la celda «Estadío» del PI 5.2 queda vacía

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: El paquete trae una sola rúbrica general con los descriptores aparte
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, tres grupos y los descriptores de los niveles 1 a 4 del PI 5.1
    Cuando el profesor descarga los trabajos ordenados
    Entonces el paquete trae una sola 410/410_Rubrica_general.xlsx
    Y su hoja «Rúbrica general» trae las columnas «SO», «PI», «Descripción del PI», «Estadío», «Nivel» y «Descriptor», con los niveles 1 a 4 del PI 5.1 en orden y «Refuerzo» en «Estadío»
    Y los PI 5.2 y 5.3, sin descriptores, traen una sola fila con el nivel vacío y «Sin rúbrica en el sistema»

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Esquema del escenario: La rúbrica general trae los cuatro niveles del estadío de cada PI
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con el PI 5.1 en el estadío <estadio> y los descriptores inventados «Descriptor base -1», «Descriptor base 1», «Descriptor base 2», «Descriptor base 3», «Descriptor base 4» y «Descriptor base 5» en sus niveles -1 y 1 a 5
    Cuando el profesor descarga los trabajos ordenados
    Entonces la rúbrica general trae para el PI 5.1 los niveles 1, 2, 3 y 4, con «<d1>», «<d2>», «<d3>» y «<d4>»
    Y la celda «Estadío» del PI 5.1 trae «<texto>»

    Ejemplos:
      | estadio  | texto    | d1                 | d2                | d3                | d4                |
      | INICIAL  | Inicial  | Descriptor base -1 | Descriptor base 1 | Descriptor base 2 | Descriptor base 3 |
      | REFUERZO | Refuerzo | Descriptor base 1  | Descriptor base 2 | Descriptor base 3 | Descriptor base 4 |
      | LOGRADO  | Logrado  | Descriptor base 2  | Descriptor base 3 | Descriptor base 4 | Descriptor base 5 |

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Un PI sin estadío trae en la rúbrica general los niveles de la Base
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, con el PI 5.2 con «estadio» en null y descriptores en sus niveles -1 y 1 a 5
    Cuando el profesor descarga los trabajos ordenados
    Entonces la rúbrica general trae para el PI 5.2 los niveles -1, 1, 2, 3, 4 y 5 en ese orden, cada uno con su descriptor
    Y la celda «Estadío» del PI 5.2 queda vacía

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Un curso sin rúbrica general lo dice en todos sus PI
    Dado la sección 801 de 999201, de Industrial, cuyos PI traen «descriptores» vacío en la ruta 32
    Cuando el profesor descarga los trabajos ordenados
    Entonces 801/801_Rubrica_general.xlsx trae una fila por PI con el nivel vacío y «Sin rúbrica en el sistema»

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Un dato del plan que falta deja su celda vacía
    Dado la sección 450002/410 de 2026-2 con 11 evaluados y el PI 5.3 con «descripcion_instrumento» en null en la ruta 32
    Cuando se arma la rúbrica de medición de un trabajo
    Entonces la celda «Descripción del instrumento» del PI 5.3 queda vacía
    Y la celda no trae «null» ni «undefined»

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Cada libro trae las partes y relaciones de un .xlsx y sus códigos como texto
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y tres grupos
    Cuando se abre como .zip cada rúbrica del paquete
    Entonces cada una trae [Content_Types].xml, _rels/.rels, xl/workbook.xml, xl/_rels/workbook.xml.rels y una hoja en xl/worksheets/
    Y cada relación apunta a una parte que existe y cada parte tiene su tipo en [Content_Types].xml
    Y cada celda de un código es de texto, no un número

  @spec027 @corte1 @US-380 @delegado_a_vitest
  Escenario: Un evaluado sin trabajo no aparece en ninguna rúbrica de medición
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y 99000011 sin ningún archivo
    Cuando el profesor descarga los trabajos ordenados
    Entonces ninguna rúbrica de medición trae a 99000011
    Y su fila de indice.csv trae «rubricas» vacía
