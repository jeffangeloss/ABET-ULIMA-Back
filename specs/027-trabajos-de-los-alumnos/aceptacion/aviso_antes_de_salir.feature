# language: es
#
# Escenarios de aceptación de US-379 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). P14 cancela beforeunload
# mientras haya una asignación cambiada después de la última descarga, y lo dice antes en la pantalla.
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-341.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 2026-2, tres archivos inventados asignados y el evento
# beforeunload de la ventana.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: El aviso antes de perder lo asignado
  Como profesor, quiero que el navegador me pida confirmar antes de salir con archivos asignados y sin descargar, para no rehacer
  el trabajo.

  @spec027 @corte1 @US-379 @delegado_a_vitest
  Escenario: Con asignaciones sin descargar el navegador pide confirmar
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y tres archivos asignados que no se descargaron
    Cuando la ventana dispara beforeunload
    Entonces el evento se cancela con preventDefault

  @spec027 @corte1 @US-379 @delegado_a_vitest
  Escenario: Después de descargar no pide nada
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y tres archivos asignados que se descargaron en el paquete
    Cuando la ventana dispara beforeunload
    Entonces el evento no se cancela

  @spec027 @corte1 @US-379 @delegado_a_vitest
  Escenario: Un cambio después de descargar vuelve a pedir
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general, tres archivos asignados y el paquete ya descargado
    Cuando el profesor marca un código más en un archivo
    Entonces al disparar beforeunload el evento se cancela de nuevo

  @spec027 @corte1 @US-379 @delegado_a_vitest
  Escenario: Sin archivos no pide nada
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y ningún archivo listado
    Cuando la ventana dispara beforeunload
    Entonces el evento no se cancela

  @spec027 @corte1 @US-379 @delegado_a_vitest
  Escenario: La pantalla dice antes que lo asignado se pierde si no se descarga
    Dado la sección 450002/410 de 2026-2 con 11 evaluados, de 99000001 a 99000011, y la plantilla general y ningún archivo listado
    Cuando el profesor abre P14
    Entonces escribe «Lo asignado vive solo en esta pestaña. Si sale sin descargar los trabajos ordenados, se pierde.» antes de la zona de archivos
