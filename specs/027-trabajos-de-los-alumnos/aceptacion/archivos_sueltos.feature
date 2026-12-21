# language: es
#
# Escenarios de aceptación de US-369 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). P14 lee los archivos
# elegidos o soltados en el navegador, calcula su huella SHA-256 y nunca manda sus bytes (AD-464).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-332 y FR-333.
#
# Este archivo usa solo datos inventados, con dos PDF y un DOCX armados en memoria, un archivo de más de 100 MB simulado por su
# tamaño, y la ruta 32 simulada de la sección 450002/410 de 2026-2.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Traer los archivos sueltos sin subirlos
  Como profesor, quiero elegir o soltar los trabajos que bajé de Blackboard para ordenarlos, sin que salgan de mi computadora.

  @spec027 @corte1 @US-369 @delegado_a_vitest
  Escenario: Los archivos elegidos se listan con su huella abreviada
    Dado P14 abierta en la 410 con la ruta 32 simulada
    Cuando el profesor elige dos PDF y un DOCX inventados
    Entonces la lista trae 3 archivos
    Y cada archivo muestra los primeros 8 caracteres de su SHA-256 como huella abreviada

  @spec027 @corte1 @US-369 @delegado_a_vitest
  Escenario: El nombre original nunca se muestra entero
    Dado P14 abierta en la 410
    Cuando el profesor elige un archivo de nombre «informe_final_del_curso_version_definitiva_para_acreditacion.pdf»
    Entonces la lista muestra el nombre abreviado
    Y ningún texto de la pantalla contiene el nombre entero

  @spec027 @corte1 @US-369 @delegado_a_vitest
  Escenario: El mismo archivo elegido dos veces se lista una vez
    Dado P14 abierta en la 410 con un PDF inventado ya en la lista
    Cuando el profesor elige otra vez el mismo archivo
    Entonces la lista sigue con 1 archivo
    Y P14 escribe «Ya está en la lista.»

  @spec027 @corte1 @US-369 @delegado_a_vitest
  Escenario: Un archivo de más de 100 MB se rechaza antes de leerlo
    Dado P14 abierta en la 410
    Cuando el profesor elige un archivo de 100 MB más un byte
    Entonces P14 escribe «Pasa de 100 MB.» con role="alert"
    Y no se llama a crypto.subtle.digest con sus bytes y el archivo no entra a la lista

  @spec027 @corte1 @US-369 @delegado_a_vitest
  Escenario: Un archivo que no se puede leer se anuncia y los demás siguen
    Dado P14 abierta en la 410
    Cuando el profesor elige un PDF legible y un archivo cuya lectura falla
    Entonces P14 escribe «No se pudo leer. Puede estar dañado.» con role="alert"
    Y la lista trae el PDF legible

  @spec027 @corte1 @US-369 @delegado_a_vitest
  Escenario: Un navegador sin crypto.subtle lo dice como alerta
    Dado un navegador sin crypto.subtle y P14 abierta en la 410
    Cuando el profesor elige un PDF inventado
    Entonces P14 escribe «Este navegador no calcula la huella de los archivos. Use Chrome, Edge, Firefox o Safari actualizados.» con role="alert"
    Y el archivo no entra a la lista

  @spec027 @corte1 @US-369 @delegado_a_vitest
  Escenario: Ninguna petición lleva bytes de un archivo
    Dado P14 abierta en la 410 y el registro de las peticiones de red
    Cuando el profesor elige dos PDF y un DOCX inventados
    Entonces la única petición de P14 es la lectura de la ruta 32
    Y ninguna petición lleva el contenido de un archivo
