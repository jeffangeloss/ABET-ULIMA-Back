# language: es
#
# Escenarios de aceptación de US-378 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). La asignación de P14 se hace
# sin ratón, y la cuenta y los rechazos se anuncian con role status y role alert según el MASTER.md del diseño.
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-331 y FR-334.
#
# Este archivo usa solo datos inventados, con los 11 evaluados de la sección 450002/410 de 2026-2 y archivos inventados armados en
# memoria.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: La asignación con el teclado y los avisos leídos
  Como profesor, quiero marcar códigos y piezas sin ratón y oír los avisos con un lector de pantalla, para asignar con rapidez y
  sin depender de la vista.

  @spec027 @corte1 @US-378 @delegado_a_vitest
  Escenario: Los códigos se marcan con Tab y la barra espaciadora
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y el archivo A listado
    Cuando el profesor llega con Tab a la casilla de 99000001 y pulsa la barra espaciadora
    Entonces la casilla de 99000001 queda marcada
    Y con Tab llega a la casilla de cada código del archivo A

  @spec027 @corte1 @US-378 @delegado_a_vitest
  Escenario: La cuenta se anuncia como estado
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y el archivo A listado
    Cuando el profesor marca 99000001 con el teclado
    Entonces el elemento de la cuenta tiene role="status" y dice «1 de 11 evaluados con su trabajo»

  @spec027 @corte1 @US-378 @delegado_a_vitest
  Escenario: Los rechazos y los errores se anuncian como alerta
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y P14 abierta
    Cuando el profesor elige un archivo de más de 100 MB y falla «Guardar el avance» por un error de red
    Entonces «Pasa de 100 MB.» se escribe con role="alert"
    Y el error de red se escribe con role="alert"

  @spec027 @corte1 @US-378 @delegado_a_vitest
  Escenario: Cada casilla nombra el código y el archivo abreviado
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y el archivo A listado con su nombre abreviado
    Cuando se lee el nombre accesible de la casilla de 99000004
    Entonces contiene «99000004» y el nombre abreviado del archivo A
    Y ningún control de P14 queda sin nombre accesible

  @spec027 @corte1 @US-378 @delegado_a_vitest
  Escenario: El foco se ve en cada control
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y el archivo A listado
    Cuando el foco pasa por cada control de P14 con Tab
    Entonces cada control con foco muestra un contorno visible, con outline-style distinto de none
