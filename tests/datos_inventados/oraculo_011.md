# Oráculo de la demostración de la spec 011

Los siete archivos de valores separados por comas (CSV) de `maestras_011/` contienen una fila por estudiante e indicador de desempeño (PI), con `CÓDIGO INVENTADO` y `NIVEL` entre sus encabezados. `SIN_EVIDENCIA` representa una celda vacía en el export. `programacion.csv` declara los cursos de Blackboard de las secciones con carga y solo contiene correos `@example.invalid`. El código `99500010` aparece en la 702 de 5643 en 2025-1 y 2025-2 y cuenta una vez en cada periodo. [US-107 y FR-005 a FR-011](../../specs/011-historico-y-competencias/spec.md)

El vector de niveles contiene, en orden, los conteos de nivel 1, 2, 3 y 4. Los calificados son la suma del vector y los logrados son la suma de sus dos últimas posiciones. El total suma calificados y sin evidencia. El porcentaje es 100 × logrados / calificados, con un decimal. El promedio divide la suma ponderada de niveles entre los calificados, con dos decimales. La meta es 80,0 %. Los desaprobados son calificados menos logrados.

## Cuenta por sección y PI

| Periodo | Asignatura | Sección | PI | Niveles | Sin evidencia | Calificados + sin evidencia = total | Logrados | Porcentaje (%) | Suma de niveles / calificados = promedio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-1 | 5643 | 701 | 6.1 | [0, 1, 2, 2] | 0 | 0 + 1 + 2 + 2 + 0 = 5 | 2 + 2 = 4 | 100 × 4/5 = 80,0 | (2 + 6 + 8)/5 = 16/5 = 3,20 |
| 2025-1 | 5643 | 702 | 6.1 | [1, 2, 2, 0] | 0 | 1 + 2 + 2 + 0 + 0 = 5 | 2 + 0 = 2 | 100 × 2/5 = 40,0 | (1 + 4 + 6)/5 = 11/5 = 2,20 |
| 2025-2 | 5643 | 701 | 6.1 | [0, 1, 2, 1] | 0 | 0 + 1 + 2 + 1 + 0 = 4 | 2 + 1 = 3 | 100 × 3/4 = 75,0 | (2 + 6 + 4)/4 = 12/4 = 3,00 |
| 2025-2 | 5643 | 702 | 6.1 | [0, 1, 3, 1] | 0 | 0 + 1 + 3 + 1 + 0 = 5 | 3 + 1 = 4 | 100 × 4/5 = 80,0 | (2 + 9 + 4)/5 = 15/5 = 3,00 |
| 2025-2 | 5643 | 703 | 6.1 | [1, 1, 1, 0] | 1 | 1 + 1 + 1 + 0 + 1 = 4 | 1 + 0 = 1 | 100 × 1/3 = 33,3 | (1 + 2 + 3)/3 = 6/3 = 2,00 |
| 2026-1 | 5643 | 701 | 6.1 | [0, 0, 3, 2] | 0 | 0 + 0 + 3 + 2 + 0 = 5 | 3 + 2 = 5 | 100 × 5/5 = 100,0 | (9 + 8)/5 = 17/5 = 3,40 |
| 2026-1 | 5643 | 702 | 6.1 | [0, 1, 2, 2] | 0 | 0 + 1 + 2 + 2 + 0 = 5 | 2 + 2 = 4 | 100 × 4/5 = 80,0 | (2 + 6 + 8)/5 = 16/5 = 3,20 |
| 2026-1 | 5643 | 703 | 6.1 | [1, 1, 2, 1] | 0 | 1 + 1 + 2 + 1 + 0 = 5 | 2 + 1 = 3 | 100 × 3/5 = 60,0 | (1 + 2 + 6 + 4)/5 = 13/5 = 2,60 |
| 2024-2 | 450002 | 413 | 5.1 | [0, 2, 2, 1] | 0 | 0 + 2 + 2 + 1 + 0 = 5 | 2 + 1 = 3 | 100 × 3/5 = 60,0 | (4 + 6 + 4)/5 = 14/5 = 2,80 |
| 2024-2 | 450002 | 413 | 5.2 | [1, 1, 2, 1] | 0 | 1 + 1 + 2 + 1 + 0 = 5 | 2 + 1 = 3 | 100 × 3/5 = 60,0 | (1 + 2 + 6 + 4)/5 = 13/5 = 2,60 |
| 2024-2 | 450002 | 413 | 5.3 | [0, 2, 2, 1] | 0 | 0 + 2 + 2 + 1 + 0 = 5 | 2 + 1 = 3 | 100 × 3/5 = 60,0 | (4 + 6 + 4)/5 = 14/5 = 2,80 |
| 2026-2 | 450002 | 413 | 5.1 | [1, 0, 2, 2] | 0 | 1 + 0 + 2 + 2 + 0 = 5 | 2 + 2 = 4 | 100 × 4/5 = 80,0 | (1 + 6 + 8)/5 = 15/5 = 3,00 |
| 2026-2 | 450002 | 413 | 5.2 | [0, 1, 2, 2] | 0 | 0 + 1 + 2 + 2 + 0 = 5 | 2 + 2 = 4 | 100 × 4/5 = 80,0 | (2 + 6 + 8)/5 = 16/5 = 3,20 |
| 2026-2 | 450002 | 413 | 5.3 | [0, 1, 3, 1] | 0 | 0 + 1 + 3 + 1 + 0 = 5 | 3 + 1 = 4 | 100 × 4/5 = 80,0 | (2 + 9 + 4)/5 = 15/5 = 3,00 |
| 2026-2 | 6511 | 401 | 3.1 | [1, 2, 1, 1] | 0 | 1 + 2 + 1 + 1 + 0 = 5 | 1 + 1 = 2 | 100 × 2/5 = 40,0 | (1 + 4 + 3 + 4)/5 = 12/5 = 2,40 |
| 2026-2 | 6511 | 401 | 5.1 | [0, 2, 2, 1] | 0 | 0 + 2 + 2 + 1 + 0 = 5 | 2 + 1 = 3 | 100 × 3/5 = 60,0 | (4 + 6 + 4)/5 = 14/5 = 2,80 |
| 2026-2 | 5674 | 401 | 5.1 | [0, 0, 3, 2] | 0 | 0 + 0 + 3 + 2 + 0 = 5 | 3 + 2 = 5 | 100 × 5/5 = 100,0 | (9 + 8)/5 = 17/5 = 3,40 |
| 2026-2 | 5674 | 401 | 5.2 | [0, 1, 2, 2] | 0 | 0 + 1 + 2 + 2 + 0 = 5 | 2 + 2 = 4 | 100 × 4/5 = 80,0 | (2 + 6 + 8)/5 = 16/5 = 3,20 |

## Química General, sumas por periodo sobre las filas de la ruta 28

La tabla suma, por periodo, las filas de la ruta 28 de la primera tabla, que es el cálculo que hace el Front. El conteo de secciones se escribe en el orden total, publicadas, en meta, debajo de meta, sin dato, y es un cálculo a mano que la ruta 28 no entrega. La sección 704 de 2026-1 se cuenta como sin dato porque carece de carga.

| PI | Periodo | Suma por nivel | Logrados y desaprobados | Calificados, sin evidencia y total | Porcentaje (%) | Promedio | Conteo de secciones |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6.1 | 2025-1 | [0+1, 1+2, 2+2, 2+0] = [1, 3, 4, 2] | 4 + 2 = 6, 10 − 6 = 4 | 5 + 5 = 10, 0, 10 + 0 = 10 | 100 × 6/10 = 60,0 | (16 + 11)/10 = 27/10 = 2,70 | (2, 2, 1, 1, 0), 701 en meta y 702 debajo |
| 6.1 | 2025-2 | [0+0+1, 1+1+1, 2+3+1, 1+1+0] = [1, 3, 6, 2] | 3 + 4 + 1 = 8, 12 − 8 = 4 | 4 + 5 + 3 = 12, 1, 12 + 1 = 13 | 100 × 8/12 = 66,7 | (12 + 15 + 6)/12 = 33/12 = 2,75 | (3, 3, 1, 2, 0), 702 en meta y 701 y 703 debajo |
| 6.1 | 2026-1 | [0+0+1, 0+1+1, 3+2+2, 2+2+1] = [1, 2, 7, 5] | 5 + 4 + 3 = 12, 15 − 12 = 3 | 5 + 5 + 5 = 15, 0, 15 + 0 = 15 | 100 × 12/15 = 80,0 | (17 + 16 + 13)/15 = 46/15 = 3,07 | (4, 3, 2, 1, 1), 701 y 702 en meta, 703 debajo y 704 sin dato |

En 2025-2, el promedio simple de los porcentajes de sección da (75,0 + 80,0 + 33,3)/3 = 62,8 %. El Front muestra 66,7 %, calculado sobre los 12 calificados. En `demo-011` la fila de 2026-1 proviene de develop y queda fuera del cotejo con estas cifras inventadas.

## Ambiental, sumas por celda de competencia y estadío sobre las filas de la ruta 28

La tabla suma, por celda, las filas de la ruta 28 de la primera tabla que la competencia y el estadío de cada fila asignan a la celda, y ese cálculo es del Front. Cada estudiante aporta una medición por PI. En el catálogo AMB-2026, el resultado del estudiante (student outcome, SO) 5 aporta a la competencia G4, el SO 3 a G3 y el SO 2 a E2. El total de cada celda con carga coincide con el de calificados, porque las maestras de Ambiental tienen un nivel para cada medición.

| Competencia y estadío | Periodo | Secciones de la celda | Suma por nivel | Logrados y desaprobados | Calificados | Porcentaje (%) y promedio | Conteo de secciones |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G4 REFUERZO | 2024-2 | 450002-413, PI 5.1 a 5.3 | [0+1+0, 2+1+2, 2+2+2, 1+1+1] = [1, 5, 6, 3] | 3 + 3 + 3 = 9, 15 − 9 = 6 | 5 + 5 + 5 = 15 | 100 × 9/15 = 60,0 y (14 + 13 + 14)/15 = 41/15 = 2,73 | (1, 1, 0, 1, 0), 413 debajo |
| G4 INICIAL | 2026-2 | 6511-401, PI 5.1 | [0, 2, 2, 1] | 3, 5 − 3 = 2 | 5 | 100 × 3/5 = 60,0 y 14/5 = 2,80 | (1, 1, 0, 1, 0), 401 debajo |
| G4 REFUERZO | 2026-2 | 450002-410, 411, 412 y 413, y 450010-410 y 412 | [1+0+0, 0+1+1, 2+2+3, 2+2+1] = [1, 2, 7, 5], todas de la 413 | 4 + 4 + 4 = 12, 15 − 12 = 3 | 5 + 5 + 5 = 15 | 100 × 12/15 = 80,0 y (15 + 16 + 15)/15 = 46/15 = 3,07 | (4+2, 1, 1, 0, 3+2) = (6, 1, 1, 0, 5), 413 en meta |
| G4 LOGRADO | 2026-2 | 5674-401, PI 5.1 y 5.2 | [0+0, 0+1, 3+2, 2+2] = [0, 1, 5, 4] | 5 + 4 = 9, 10 − 9 = 1 | 5 + 5 = 10 | 100 × 9/10 = 90,0 y (17 + 16)/10 = 33/10 = 3,30 | (1, 1, 1, 0, 0), 401 en meta |
| G3 INICIAL | 2026-2 | 6511-401, PI 3.1 | [1, 2, 1, 1] | 2, 5 − 2 = 3 | 5 | 100 × 2/5 = 40,0 y 12/5 = 2,40 | (1, 1, 0, 1, 0), 401 debajo |
| E2 REFUERZO | 2026-2 | 450010-410 y 412, PI 2.1 y 2.2 | [0, 0, 0, 0] en el recuento de las maestras | 0 de 0 en las maestras | 0 + 0 = 0 en las maestras | `null` en ambas cifras | (2, 0, 0, 0, 2), ambas secciones sin dato |

Las secciones con plan y sin carga, como cinco de G4 en REFUERZO y dos de E2 en REFUERZO en 2026-2, no traen fila en la ruta 28 y el Front no las suma. El conteo de secciones de la tabla las incluye.

G4 en REFUERZO es la única celda con secciones en 2024-2. En 2026-2, G3 en REFUERZO tiene cero secciones de `450006`, `450009` y `560046`. G3 en LOGRADO tiene cero secciones con plan del SO 3 y G8 en REFUERZO tiene cero con plan del SO 4. E2 en INICIAL y LOGRADO y las demás celdas de G6, G8, E1 y E3 tienen conteo (0, 0, 0, 0, 0). G1, G2, G5 y G7 carecen de SO en AMB-2026.

El conteo de secciones corresponde al clúster desechable de T025. En `demo-011`, el cotejo de 2026-2 abarca logro, calificados, porcentaje y promedio si develop carece de cargas en las tres asignaturas de la demostración.
