# language: es
#
# Escenarios de aceptación de US-235 de la spec 011-historico-y-competencias (épica EP-11, propuesta, cambio del 2026-12-10).
# La ruta 28 GET /api/tablero suma a cada competencia de una fila su `nombre` y los números de los SO a los que aporta
# (`so`), y a cada fila la descripción de su SO (`so_descripcion`, que desde el 2026-12-18 viaja solo en `indicadores[]`), para que P8 diga a la coordinación qué es G4 y a qué
# Student Outcome responde, en una leyenda fuera del lienzo (AD-306 y FR-109), que desde el 2026-12-18 va solo en la vista de la
# carrera (spec 026, J-209 y AD-449).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99500000 a 99599999. Los textos de nombre y de descripción son los del catálogo AMB-2026 y IND-2026 de V1_03 y V1_12.
#
# Vocabulario de los pasos.
# - La base es la de la spec 011 de tests/aceptacion/pasos/escenarios_011.py, con las cargas del oráculo de 2026-2 de
#   450002, 5674 y 6511, publicadas con R-2026-BORRADOR.
# - «La 401 de 6511» mide el PI 3.1, del SO 3, y el PI 5.1, del SO 5, y tiene G3 y G4 en INICIAL.
# - Los SO de una competencia son los de abet.competencia_so de su misma versión de catálogo, en orden ascendente.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de la ruta 28.

Característica: Nombre y SO de cada competencia y descripción del SO de cada fila
  Como coordinación, quiero que P8 diga el nombre de cada competencia y el Student Outcome al que responde, para leer
  «G4 · Trabajo colaborativo» y, debajo, «SO 5» con su descripción, sin buscar la tabla de equivalencias.

  Antecedentes:
    Dado una base desechable de la spec 011 con las cargas de Ambiental y de Química de 2026

  @spec011 @corte1 @US-235
  Escenario: Cada competencia de una fila trae su nombre y el SO al que aporta
    Dado coordinacion@example.invalid con las cargas de Ambiental de 2026-2
    Cuando pide GET /api/tablero
    Entonces la fila de 6511-401 en el PI 3.1 trae `G3` con el nombre «Comunicación efectiva» y `so` [3]
    Y la fila de 6511-401 en el PI 5.1 trae `G4` con el nombre «Trabajo colaborativo» y `so` [5]
    Y la fila de 450002-413 en el PI 5.1 trae `G4` con el nombre «Trabajo colaborativo» y `so` [5]

  @spec011 @corte1 @US-235
  Escenario: Una competencia que aporta a dos SO trae los dos en orden ascendente
    Dado coordinacion@example.invalid con las cargas de Ambiental de 2026-2 y G4 aportando también al SO 3
    Cuando pide GET /api/tablero
    Entonces la fila de 6511-401 en el PI 3.1 trae `G3` con `so` [3] y `G4` con `so` [3, 5], en ese orden
    Y la fila de 6511-401 en el PI 5.1 trae `G4` con `so` [3, 5]
    Y la fila de 450002-413 en el PI 5.1 trae `G4` con `so` [3, 5]

  @spec011 @corte1 @US-235
  Escenario: Una competencia sin SO no sale en ninguna fila y ninguna lista de SO sale vacía
    Dado coordinacion@example.invalid con las cargas de Ambiental de 2026-2 y G2, que no aporta a ningún SO, asignada a 6511
    Cuando pide GET /api/tablero
    Entonces ninguna fila trae `G2`
    Y toda competencia de toda fila trae su `so` con el SO de su fila

  # Cambio del 2026-12-18 (spec 026, T805 y AD-447). Antes se llamaba «Cada fila trae la descripción del SO de su catálogo» y
  # comprobaba `so_descripcion` en cada fila de la ruta 28. La clave salió de la fila y la descripción del SO viaja solo en
  # `indicadores[]`, desde el 2026-12-17, donde cada fila la alcanza por su posición `indicador`.
  @spec011 @corte1 @US-235
  Escenario: Cada indicador trae la descripción del SO de su catálogo
    Dado coordinacion@example.invalid con las cargas de Ambiental de 2026-2
    Cuando pide GET /api/tablero
    Entonces el indicador de la fila de 6511-401 en el PI 3.1 trae la descripción del SO 3 de AMB-2026 y el del PI 5.1 trae la del SO 5
    Y el indicador de la fila de 450002-413 en el PI 5.1 trae la misma descripción del SO 5 que el de 6511-401
    Y ninguna fila trae `so_descripcion`

  # Cambio del 2026-12-18 (spec 026, T805). Antes decía que cada fila de 5643 traía la descripción del SO 6, y ahora la trae el
  # indicador de cada fila.
  @spec011 @corte1 @US-235
  Escenario: La descripción del SO es la de la versión de catálogo de la carrera de la carga
    Dado coordinador.quimica@example.invalid con las cargas de Química de 2026-1
    Cuando pide GET /api/tablero
    Entonces el indicador de cada fila de 5643, del SO 6, trae la descripción del SO 6 de IND-2026
    Y esa descripción no es la del SO 6 de AMB-2026

  # Cambio del 2026-12-18 (spec 026, T805 y AD-449). Antes se llamaba «P8 muestra una leyenda con el nombre y el SO de cada competencia
  # fuera del lienzo» y exigía el lienzo idéntico al .pbix.
  # Cambio del 2026-12-18 (spec 026, juez a ciegas T821, AD-453 y R26-060). El paso decía «abre «Resumen del curso»», el rótulo de la
  # coordinación del curso, y la coordinación de la carrera de Ambiental, que es la única que ve la leyenda, abre ahora «Resumen de la
  # carrera».
  @spec011 @corte1 @US-235 @delegado_a_vitest
  Escenario: escribe una definición por competencia del segmentador, con su SO y su descripción
    Dado coordinacion@example.invalid en P8 con la respuesta simulada de la ruta 28 de Ambiental
    Cuando abre «Resumen de la carrera»
    Entonces debajo del lienzo hay una leyenda con «G4 · Trabajo colaborativo» y su «SO 5», y «G8 · Comportamiento ético» y su «SO 4», cada SO con su descripción
