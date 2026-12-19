# language: es
#
# Escenarios de aceptación de US-374 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). P14 avisa cuando una
# asignación no cuadra con lo que pide el curso, sin impedir descargar.
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-335.
#
# Este archivo usa solo datos inventados, con el curso inventado 999201 y la sección 801 de 2026-2 con 4 evaluados, de 99000001 a
# 99000004, una plantilla con «Informe» por ALUMNO y «Bitácora» por GRUPO, y archivos armados en memoria.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Avisos de coherencia de la asignación
  Como profesor, quiero que la pantalla me avise cuando una asignación no cuadra con lo que pide el curso, para corregirla antes
  de descargar.

  @spec027 @corte1 @US-374 @delegado_a_vitest
  Escenario: Una pieza por alumno con varios códigos avisa
    Dado la sección 801 con la pieza «Informe» por ALUMNO y un archivo de esa pieza ligado a 99000001, 99000002, 99000003 y 99000004
    Cuando el profesor mira los avisos
    Entonces dice «La pieza Informe va por alumno y este archivo tiene 4 alumnos.»

  @spec027 @corte1 @US-374 @delegado_a_vitest
  Escenario: Una pieza por grupo con un solo código se acepta
    Dado la sección 801 con la pieza «Bitácora» por GRUPO y un archivo de esa pieza ligado solo a 99000001
    Cuando el profesor mira los avisos
    Entonces no hay ningún aviso de la pieza «Bitácora»

  @spec027 @corte1 @US-374 @delegado_a_vitest
  Escenario: Un código en dos archivos de la misma pieza avisa
    Dado la sección 801 con dos archivos de la pieza «Informe» y 99000003 marcado en los dos
    Cuando el profesor mira los avisos
    Entonces dice «99000003 está en dos archivos de la pieza Informe.»

  @spec027 @corte1 @US-374 @delegado_a_vitest
  Escenario: Un tipo que la pieza no pide avisa
    Dado la sección 801 con un archivo .mp4 en la pieza «Informe», que pide pdf y docx
    Cuando el profesor mira los avisos
    Entonces dice «El curso no pide archivos .mp4 en la pieza Informe.»

  @spec027 @corte1 @US-374 @delegado_a_vitest
  Escenario: Integrantes distintos entre piezas avisan
    Dado la sección 801 con el grupo {99000001, 99000002, 99000003} en «Informe» y {99000001, 99000002, 99000004} en «Bitácora»
    Cuando el profesor mira los avisos
    Entonces dice «Los integrantes no coinciden con los del mismo grupo en la pieza Bitácora.»

  @spec027 @corte1 @US-374 @delegado_a_vitest
  Escenario: Ningún aviso impide descargar
    Dado la sección 801 con los cuatro avisos anteriores a la vez
    Cuando el profesor mira el botón «Descargar los trabajos ordenados»
    Entonces está habilitado
    Y al pulsarlo se arma el paquete
