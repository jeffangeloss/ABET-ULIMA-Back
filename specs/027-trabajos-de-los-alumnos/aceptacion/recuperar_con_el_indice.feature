# language: es
#
# Escenarios de aceptación de US-377 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). Soltar otro día los archivos
# junto con indice.csv rearma la asignación por la huella de cada archivo, sin que el sistema guarde los grupos (AD-463).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-339.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 2026-2, los archivos y el indice.csv de US-376, y variantes
# del índice armadas en memoria.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Recuperar la asignación con el índice
  Como profesor, quiero soltar otro día los archivos junto con el índice que descargué y que lo marcado vuelva solo, para no
  repetir el trabajo sin que el sistema guarde los grupos.

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Con los mismos archivos y el índice la asignación vuelve
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, los archivos de US-376 listados y su indice.csv
    Cuando el profesor pulsa «Recuperar con el índice» y elige indice.csv
    Entonces P14 escribe «Se recuperaron 3 archivos.»
    Y la cuenta dice «11 de 11 evaluados con su trabajo» con los mismos grupos y piezas

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Un archivo cambiado queda sin asignar
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, los archivos de US-376 con un byte cambiado en uno y su indice.csv
    Cuando el profesor recupera con el índice
    Entonces P14 escribe «Se recuperaron 2 archivos.» y «1 archivos no coinciden con el índice y quedan sin asignar.»
    Y el archivo cambiado queda sin códigos

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Un índice de otra sección se rechaza
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, los archivos de US-376 y un indice.csv cuya columna «seccion» es 411
    Cuando el profesor recupera con el índice
    Entonces P14 escribe «El índice es de otra sección.»
    Y la asignación no cambia

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Un índice de una carga anterior avisa y no recupera
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, los archivos de US-376 y un indice.csv cuya columna «carga» no es la carga_id de la ruta 32
    Cuando el profesor recupera con el índice
    Entonces P14 escribe «El índice es de un export anterior. Asigne los archivos de nuevo.»
    Y la asignación no cambia

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Un índice vuelto a guardar por Excel se lee
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, los archivos de US-376 y su indice.csv vuelto a guardar con punto y coma y con las comillas que agrega Excel
    Cuando el profesor recupera con el índice
    Entonces P14 escribe «Se recuperaron 3 archivos.»
    Y la cuenta dice «11 de 11 evaluados con su trabajo»

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Un código que ya no es evaluado no vuelve
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, los archivos de US-376 y un indice.csv que además ligó 99000012, que ya no es evaluado
    Cuando el profesor recupera con el índice
    Entonces ningún archivo queda ligado a 99000012
    Y la cuenta dice «11 de 11 evaluados con su trabajo»

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Un código que Excel dejó en siete cifras se completa con ceros
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, los archivos de US-376 y un indice.csv que además trae una fila cuyo código tiene siete cifras, como lo deja Excel al quitar un cero a la izquierda
    Cuando el profesor recupera con el índice
    Entonces esa fila se busca con su código completado con ceros a la izquierda hasta ocho cifras
    Y ningún archivo queda ligado a ese código, porque no es de ningún evaluado
    Y la cuenta dice «11 de 11 evaluados con su trabajo»

  @spec027 @corte1 @US-377 @delegado_a_vitest
  Escenario: Una rúbrica que arma el sistema no se recupera ni se cuenta
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, el contenido entero del paquete de US-376 y su indice.csv
    Cuando el profesor suelta todo y recupera con el índice
    Entonces las tres rúbricas de medición y 410_Rubrica_general.xlsx se rechazan con «La arma el sistema al descargar.»
    Y P14 escribe «Se recuperaron 3 archivos.»
    Y la cuenta dice «11 de 11 evaluados con su trabajo»
