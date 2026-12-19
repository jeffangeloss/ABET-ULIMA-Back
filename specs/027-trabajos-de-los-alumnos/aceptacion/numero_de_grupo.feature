# language: es
#
# Escenarios de aceptación de US-372 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). Los grupos se numeran por el
# menor código de sus integrantes, con G1 para el menor, y los nombres del paquete salen de ese número (AD-462).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-336.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 2026-2, la plantilla general, el curso inventado 999201 con
# la sección 801 y su plantilla de Informe y Bitácora, y archivos armados en memoria.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El mismo grupo tiene el mismo número en todas sus piezas
  Como profesor, quiero que el mismo grupo tenga el mismo número en todas sus piezas y entre una sesión y otra, para que el
  paquete no mezcle trabajos de grupos distintos.

  @spec027 @corte1 @US-372 @delegado_a_vitest
  Escenario: Los grupos se numeran por su menor código
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y los grupos {99000004, 99000005, 99000006} y {99000001, 99000002, 99000003}, marcados en ese orden, en PDF de la pieza «Trabajo»
    Cuando se arma el paquete
    Entonces el grupo de 99000001 es G1 y el de 99000004 es G2
    Y las entradas son 410/410_G1_Trabajo.pdf y 410/410_G2_Trabajo.pdf

  @spec027 @corte1 @US-372 @delegado_a_vitest
  Escenario: El informe y la bitácora del mismo grupo comparten número
    Dado la sección 801 de 999201 con la plantilla de «Informe» y «Bitácora», y el grupo {99000001, 99000002, 99000003} en un PDF de cada pieza
    Cuando se arma el paquete
    Entonces las entradas son 801/801_G1_Informe.pdf y 801/801_G1_Bitacora.pdf

  @spec027 @corte1 @US-372 @delegado_a_vitest
  Escenario: Un archivo de un solo alumno se nombra por su código y su grupo queda vacío
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y un PDF de la pieza «Trabajo» ligado solo a 99000009
    Cuando se arma el paquete
    Entonces la entrada es 410/410_99000009_Trabajo.pdf
    Y la fila de 99000009 en indice.csv trae el grupo vacío

  @spec027 @corte1 @US-372 @delegado_a_vitest
  Escenario: Dos archivos de la misma pieza y el mismo grupo llevan el sufijo _2
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y dos PDF de la pieza «Trabajo» ligados al mismo grupo {99000001, 99000002}
    Cuando se arma el paquete
    Entonces las entradas son 410/410_G1_Trabajo.pdf y 410/410_G1_Trabajo_2.pdf
    Y el primero es el de menor huella

  @spec027 @corte1 @US-372 @delegado_a_vitest
  Escenario: La extensión va en minúsculas
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y un archivo «Trabajo.PDF» ligado a 99000001
    Cuando se arma el paquete
    Entonces la entrada es 410/410_99000001_Trabajo.pdf
