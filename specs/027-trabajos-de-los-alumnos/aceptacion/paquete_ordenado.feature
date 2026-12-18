# language: es
#
# Escenarios de aceptación de US-376 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). El botón Descargar los
# trabajos ordenados arma en el navegador un .zip con nombres fijos e indice.csv, sin volver a comprimir y sin ninguna petición
# (AD-462 y AD-461).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-336 y FR-338.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 2026-2, la plantilla general, tres grupos con un PDF, un
# PDF y un DOCX armados en memoria, y el registro de las peticiones de red.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El paquete ordenado
  Como profesor, quiero descargar un comprimido con nombres fijos y el índice, para subirlo a la carpeta de la sección en el
  Portafolio junto al R-17.

  @spec027 @corte1 @US-376 @delegado_a_vitest
  Escenario: El paquete trae un archivo por pieza y trabajo con su nombre fijo y el índice
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y tres grupos con los archivos G1 en PDF, G2 en PDF y G3 en DOCX de la pieza «Trabajo»
    Cuando el profesor pulsa «Descargar los trabajos ordenados»
    Entonces el paquete trae 410/410_G1_Trabajo.pdf, 410/410_G2_Trabajo.pdf, 410/410_G3_Trabajo.docx, las rúbricas 410/410_G1_Rubrica_de_medicion.xlsx, 410/410_G2_Rubrica_de_medicion.xlsx y 410/410_G3_Rubrica_de_medicion.xlsx, 410/410_Rubrica_general.xlsx e indice.csv
    Y no trae ninguna otra entrada

  @spec027 @corte1 @US-376 @delegado_a_vitest
  Escenario: Un archivo que vino de un zip conserva su método y su CRC
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y un PDF que vino de un .zip de Blackboard con el método DEFLATE y un CRC conocido
    Cuando el profesor descarga el paquete
    Entonces su entrada tiene el método DEFLATE y el mismo CRC
    Y sus bytes comprimidos son los mismos del .zip de origen

  @spec027 @corte1 @US-376 @delegado_a_vitest
  Escenario: Un archivo suelto va sin comprimir
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y un PDF elegido suelto
    Cuando el profesor descarga el paquete
    Entonces su entrada tiene el método STORE
    Y su CRC es el de los bytes del PDF

  @spec027 @corte1 @US-376 @delegado_a_vitest
  Escenario: Ningún nombre lleva el nombre original, una persona ni una nota
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y un archivo «Alumno_Inventado_Uno_nota_18.pdf» ligado a 99000001
    Cuando el profesor descarga el paquete
    Entonces ninguna entrada del paquete contiene «Alumno_Inventado_Uno» ni «nota_18»
    Y indice.csv tampoco los contiene

  @spec027 @corte1 @US-376 @delegado_a_vitest
  Escenario: El paquete se arma sin ninguna petición
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y tres grupos con sus archivos, con el registro de las peticiones de red
    Cuando el profesor descarga el paquete
    Entonces no sale ninguna petición durante el armado
    Y la descarga usa una URL de Blob

  @spec027 @corte1 @US-376 @delegado_a_vitest
  Escenario: El evaluado sin trabajo no impide descargar
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y 10 de los 11 evaluados ligados
    Cuando el profesor mira el botón «Descargar los trabajos ordenados»
    Entonces está habilitado
    Y indice.csv trae 11 filas, una de ellas con el estado SIN_TRABAJO
