# language: es
#
# Escenarios de aceptación de US-113 de la spec 013-prueba-ambiental-2026-2 (épica EP-13, propuesta). El guion de
# retiro (propuesta, db/datos/retirar_demo_2026_2.sql) quita de develop de Neon la demo de 2026-2 de 450002.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000055.
#
# Vocabulario de los pasos.
# - «La demo de 2026-2» es la siembra de db/datos/periodo_2026_2_inventado.sql con una carga PUBLICADA que reemplaza a
#   otra en la 410, una PUBLICADA en la 411 y el borrador y la declaración de la mejora de la 410, armados por el arnés.
# - «La siembra de Química» es db/datos/quimica_2026_1_inventado.sql con su plan y una carga PUBLICADA en la 701.
# - «Química de 2026-1 queda igual» compara antes y después los conteos de alcance_capacitacion.sql y las cargas de 2026-1.

Característica: Retiro de la demo de 2026-2 en develop de Neon
  Como Jefferson, quiero retirar la demo de 2026-2 de 450002, para que la 410 real no herede cargas, profesores ni
  descripciones inventadas.

  Antecedentes:
    Dado una base desechable con la demo de 2026-2 y la siembra de Química
    Y la marca de entorno preview

  @spec013 @corte1 @US-113
  Escenario: En seco el retiro informa y no cambia nada
    Cuando corre el retiro sin aplicar
    Entonces informa por tabla cuántas filas retiraría
    Y la base no cambia

  @spec013 @corte1 @US-113
  Escenario: El retiro quita la demo y deja Química igual
    Cuando corre el retiro con aplicar
    Entonces 2026-2 no tiene secciones con curso de Blackboard SINTETICO_
    Y no quedan cargas, mediciones, borradores ni declaraciones de esas secciones
    Y docente410@example.invalid y docente411@example.invalid quedan inactivas y sin borrar
    Y Química de 2026-1 queda igual
    Y los controles Q01 a Q21 dan 0

  @spec013 @corte1 @US-113
  Escenario: Una sección de 2026-2 que no es de la demo no se toca
    Dado la 304 de 450001 en 2026-2 con el curso de Blackboard 20262_450001_304
    Cuando corre el retiro con aplicar
    Entonces la 304 de 450001 sigue con su profesor

  @spec013 @corte1 @US-113
  Esquema del escenario: Fuera de develop el retiro no escribe
    Dado la marca de entorno <marca>
    Cuando corre el retiro con aplicar
    Entonces termina con error sin escribir

    Ejemplos:
      | marca     |
      | principal |
      | ninguna   |

  @spec013 @corte1 @US-113
  Escenario: Un conteo inesperado deshace todo
    Dado una medición más en la 410 que la esperada por el guion
    Cuando corre el retiro con aplicar
    Entonces termina con error y la base queda como antes
