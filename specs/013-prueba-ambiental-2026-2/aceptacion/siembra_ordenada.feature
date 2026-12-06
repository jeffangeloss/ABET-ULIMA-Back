# language: es
#
# Escenarios de aceptación de US-115 de la spec 013-prueba-ambiental-2026-2 (épica EP-13, propuesta). La siembra corre
# retiro, plan y programación en ese orden, con controles al cierre de cada paso.
#
# Este archivo usa solo datos inventados. El CSV de programación de las pruebas vive en una carpeta temporal fuera del
# repositorio, con correos de example.invalid y nombres «Profesor Inventado» seguidos de palabras con letras.
#
# En develop de Neon, Jefferson corre los pasos uno por uno desde el Windows (db/README.md). «Un paso que falla detiene
# los siguientes» prueba que el plan termina con un código distinto de 0 ante un error, que es lo que corta la secuencia.

Característica: Siembra ordenada de la prueba con controles
  Como Jefferson, quiero correr los pasos de la siembra en un orden fijo con controles, para que un error se detecte en el
  paso que lo causa y Química de 2026-1 nunca cambie.

  Antecedentes:
    Dado una base desechable con la demo de 2026-2 y la siembra de Química
    Y la marca de entorno preview

  @spec013 @corte1 @US-115
  Escenario: La programación crea cada sección con su profesor
    Dado el retiro y el plan aplicados
    Cuando cargar_programacion.py corre con aplicar y las secciones 304 de 450001 y 410 de 450002, 450003 y 450004
    Entonces cada sección existe en 2026-2 con un profesor activo con nombre

  @spec013 @corte1 @US-115
  Escenario: La siembra deja iguales las partes que no le tocan
    Dado la huella de Ambiental por partes, alcance_capacitacion.sql y los controles antes de empezar
    Cuando corren el retiro, el plan y la programación con aplicar
    Entonces las partes 1 a 7 y 9 de la huella no cambian
    Y alcance_capacitacion.sql da lo mismo para 5643 en 2026-1
    Y los controles Q01 a Q21 dan 0

  @spec013 @corte1 @US-115
  Escenario: Un paso que falla detiene los siguientes
    Dado el plan con un PI ajeno a los SO de un curso
    Cuando corre la siembra
    Entonces el plan termina con error
    Y la programación no corre
