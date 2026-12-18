# Feature Specification: Evolución del curso y competencias por estadío

**Feature Branch**: `docs/011-historico-y-competencias` del Back (PR a `develop`), con el contrato en el Front y la implementación en `feat/011-historico-y-competencias` después de la aprobación
**Created**: 2026-11-25
**Status**: Aprobada el 2026-12-07 por la fusión del PR #64 y enmendada por la decisión de Jefferson del mismo día a las 13:13 (Lima) y por la enmienda del 2026-12-09, idéntico al tablero, con la dirección aprobada por Jefferson en el chat, aprobada por la fusión del PR #89 y publicada en Production con la versión 0.8.0 el mismo día
**Input**: «Si falta data, genera data, todo para que se pueda ver que el sistema funciona de punta a punta :)». El 2026-12-07 a las 13:13 (Lima), Jefferson elige «idéntica con profesor» para P9 y P10. El 2026-12-09 Jefferson pide: «no he visto los gráficos que hizo Steff con su PBI dentro del sistema, insisto, abrelos usando mi windows o algo y necesito que aparezca IDENTICO PARA AYUDAR AL PROFESOR POR FAOV».

## Épica

> **EP-11. Evolución del curso y competencias por estadío (propuesta).** El tablero `Resumen de indicadores ABET - Cursos de Carrera.pbix` de Stefanny Montaño trae dos páginas que el sistema no replica. «Histórico por Profesor» muestra por periodo el promedio de la calificación y los alumnos que aprueban y que no, y «Resumen Competencias - Nivel» muestra lo mismo por competencia y por nivel de la asignatura, con las secciones en la meta y una tabla por sección. Hoy la base tiene un solo periodo con cargas, Química General (5643) de Industrial en 2026-1, y Ambiental tiene en la base el mapeo de competencias y estadíos (V1_03, 95 pares) sin mediciones. Esta épica lleva al sistema la evolución del curso y de sus secciones a lo largo de los periodos, con filtro y detalle por profesor, y el logro de cada competencia en los estadíos INICIAL, REFUERZO y LOGRADO, y genera los datos inventados que faltan para verlas de punta a punta, desde el export hasta la pantalla, con el flujo normal de carga.

> **Enmienda del 2026-12-09, idéntico al tablero.** P8, P9 y P10 replican visual por visual las tres páginas del tablero («Resumen Curso», «Histórico por Profesor» y «Resumen Competencias - Nivel»), con los mismos segmentadores, gráficos, tabla con fila Total, orden y formato condicional, y con los nombres de los profesores. Una sola ruta, la 28, entrega las filas del alcance de la coordinación, y el navegador filtra y suma con los redondeos de PostgreSQL. Las rutas 23 a 25 y las historias US-100 a US-104 se retiran antes de publicarse, y las reemplazan US-180 a US-189. Las historias US-105 a US-108, que siembran los datos de la demostración, siguen iguales.

Convenciones de esta spec. Todos los datos de los escenarios son inventados y se recalculan a mano. Los estudiantes de la demostración usan el rango propio 99500000 a 99599999, fuera de los 99000001 a 99000055 de las pruebas. Los correos son del dominio reservado `example.invalid`, los profesores se llaman «Profesor Inventado» seguido de palabras con letras (AD-61 de la spec 010) y las secciones nuevas llevan el curso SINTETICO_AAAAC_ASIGNATURA_NUMERO. La siembra de Química de la spec 008 (`db/datos/quimica_2026_1_inventado.sql`) sigue igual, con la 701 a la 704 de 5643 en 2026-1, `docente701@example.invalid` a `docente703@example.invalid`, la 704 sin profesor y `coordinador.quimica@example.invalid`, y la coordinación de Ambiental es `coordinacion@example.invalid`, con la fila de la carrera AMB. Ningún escenario toma un valor de las filas del tablero, y el tablero y las tablas maestras reales viven fuera de todo repositorio.

Prefijos e identificadores. La épica continúa la numeración (EP-11). Las historias siguen desde US-100, porque la spec 010 termina en US-99. Las decisiones de la carrera son D-59 y D-60, que en la spec 010 aparecen solo como rótulos de candidatas que salieron, y las de Jefferson desde J-72. Las decisiones del crítico siguen desde AD-83. Las rutas nuevas son la 23, la 24 y la 25 (propuestas, y hasta el 2026-12-07 eran la 22, la 23 y la 24, porque la spec 016 toma la 22 para el R-18), porque la 19 está reservada (J-55), y viven en la §17 del contrato del Front. Las pantallas nuevas son P9 y P10, el registro de la decisión es ADR-011 del Front y las reglas nuevas de la spec viva `resultados` son BR-RESULTADOS-16 a BR-RESULTADOS-19 (propuestas). Esta spec no necesita migraciones.

La enmienda del 2026-12-09 continúa la numeración. Las historias nuevas son US-180 a US-189, después de la última de las demás specs (US-174) y con margen para las specs en curso. Los requisitos nuevos son FR-017 a FR-028, las decisiones del crítico son AD-240 a AD-252 y las de Jefferson J-130 a J-132. La ruta nueva es la 28, porque la 26 y la 27 son de la spec 018, y reemplaza a las rutas 23 a 25, que se retiran antes de publicarse. Las historias US-100 a US-104 y los requisitos FR-001 a FR-011 y FR-016 quedan escritos con su marca de retiro. Las reglas BR-RESULTADOS-16 a BR-RESULTADOS-19 se reescriben, y BR-RESULTADOS-10, 13, 14 y 15 reciben un cambio fechado. Las pantallas P8, P9 y P10 son las del menú «Resumen del curso» (`#/resumen`), «Histórico por profesor» (`#/historico`) y «Competencias por nivel» (`#/competencias`).

Siglas y términos. Las de las specs 001 a 010 valen aquí. El indicador de desempeño (performance indicator, PI) y el resultado del estudiante (student outcome, SO) conservan su sentido. «Nivel esperado o superior» nombra lo que el tablero llama «Aprobados» o «3-4». Una «medición» es el nivel de un estudiante en un PI de una carga PUBLICADA (`uq_medicion` sobre carga, PI y estudiante), y es la unidad de P10. El «estadío» es el nivel de la asignatura en la malla para una competencia (INICIAL, REFUERZO o LOGRADO de `abet.asignatura_competencia`), que el tablero llama «Nivel Asignatura».

Los escenarios viven en `specs/011-historico-y-competencias/aceptacion/`, en español (`# language: es`), en tres archivos. `tablero_de_la_coordinacion.feature` contiene US-187, US-189 y el escenario de PostgreSQL de US-188, `pantallas_del_tablero.feature` US-180 a US-185 (y US-186 hasta su retiro del 2026-12-18, spec 026) y los demás escenarios de US-188, y `datos_de_demostracion.feature` US-105 a US-108. Cambio del 2026-12-10: `leyenda_de_competencias.feature` suma US-235 con 6 escenarios, 5 en pytest-bdd y 1 en Vitest, y son cuatro archivos vigentes. Los cuatro archivos de la primera forma (`evolucion_del_curso.feature`, `pantalla_evolucion_del_curso.feature`, `competencias_por_estadio.feature` y `pantalla_competencias.feature`) se borran con US-100 a US-104. La revisión por refutación está en `revision-historias.md`.

## Datos inventados de la demostración

Química General (5643) de Industrial, PI 6.1, con la meta de 80 % y el nivel esperado 3 de R-2026-BORRADOR de Industrial. Los niveles van como [n1, n2, n3, n4], que son los alumnos calificados en los niveles 1 a 4.

| Periodo | Sección | Niveles | Sin evidencia | Calificados | Con 3 o 4 | % | Promedio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-1 | 701 | [0, 1, 2, 2] | 0 | 5 | 4 | 80,0 | 3,20 |
| 2025-1 | 702 | [1, 2, 2, 0] | 0 | 5 | 2 | 40,0 | 2,20 |
| 2025-2 | 701 | [0, 1, 2, 1] | 0 | 4 | 3 | 75,0 | 3,00 |
| 2025-2 | 702 | [0, 1, 3, 1] | 0 | 5 | 4 | 80,0 | 3,00 |
| 2025-2 | 703 | [1, 1, 1, 0] | 1 | 3 | 1 | 33,3 | 2,00 |
| 2026-1 | 701 | [0, 0, 3, 2] | 0 | 5 | 5 | 100,0 | 3,40 |
| 2026-1 | 702 | [0, 1, 2, 2] | 0 | 5 | 4 | 80,0 | 3,20 |
| 2026-1 | 703 | [1, 1, 2, 1] | 0 | 5 | 3 | 60,0 | 2,60 |
| 2026-1 | 704 | sin carga | sin dato | sin dato | sin dato | sin dato | sin dato |

El curso queda así en cada periodo.

- **2025-1.** Niveles [1, 3, 4, 2], 6 de 10 (60,0 %), promedio 27 / 10 = 2,70 y 1 de 2 secciones publicadas en la meta.
- **2025-2.** Niveles [1, 3, 6, 2], 8 de 12 (66,7 %), promedio 33 / 12 = 2,75, 1 alumno sin evidencia y 1 de 3 secciones en la meta. El promedio simple de los tres porcentajes daría 62,8, y esa cifra no debe salir.
- **2026-1.** Niveles [1, 2, 7, 5], 12 de 15 (80,0 %, en la meta), promedio 46 / 15 = 3,07 y 2 de 3 secciones publicadas en la meta, con la 704 sin carga.

Ambiental (AMB-2026), con la meta de 80 % y el nivel esperado 3 de R-2026-BORRADOR de Ambiental. En AMB-2026 cada SO tiene una sola competencia, así que G4 sale del SO 5, G3 del SO 3, G8 del SO 4 y E2 del SO 2. La base de los escenarios es la de `scripts/api_local.sh` con lo que suma T025, y no carga `db/pruebas/datos_sinteticos.sql`, así que en 2024-2 y 2026-2 trae estas secciones de Ambiental y ninguna otra.

| Periodo | Asignatura | Sección | Origen | Carga | PI del plan | Celdas a las que aporta |
| --- | --- | --- | --- | --- | --- | --- |
| 2024-2 | 450002 | 413 | Semilla de US-106 | PUBLICADA | 5.1, 5.2 y 5.3 | G4 en REFUERZO |
| 2026-2 | 450002 | 410 y 411 | `periodo_2026_2_inventado.sql` | Sin carga | 5.1, 5.2 y 5.3 | G4 en REFUERZO, sin dato |
| 2026-2 | 450002 | 412 | `varias_secciones_2026_2_inventado.sql` | Sin carga | 5.1, 5.2 y 5.3 | G4 en REFUERZO, sin dato |
| 2026-2 | 450002 | 413 | Semilla de US-106 | PUBLICADA | 5.1, 5.2 y 5.3 | G4 en REFUERZO |
| 2026-2 | 450010 | 410 y 412 | `varias_secciones_2026_2_inventado.sql` | Sin carga | 2.1, 2.2 y 5.1 | G4 y E2 en REFUERZO, sin dato |
| 2026-2 | 6511 | 401 | Semilla de US-106 | PUBLICADA | 3.1 y 5.1 | G3 y G4 en INICIAL |
| 2026-2 | 5674 | 401 | Semilla de US-106 | PUBLICADA | 5.1 y 5.2 | G4 en LOGRADO |

En `asignatura_competencia`, 450002 tiene también G8 en REFUERZO y 5674 tiene G3 en LOGRADO, pero sus planes no miden el SO 4 ni el SO 3, así que no aportan secciones a esas celdas (FR-005). Las asignaturas con G3 en REFUERZO (450006, 450009 y 560046) no tienen secciones ni plan en la demostración. Cada carga publicada tiene 5 estudiantes, ninguno sin evidencia, con estos niveles por PI.

| Periodo | Sección | PI | Niveles | Con 3 o 4 | Suma de niveles |
| --- | --- | --- | --- | --- | --- |
| 2024-2 | 450002-413 | 5.1 | [0, 2, 2, 1] | 3 | 2·2 + 3·2 + 4·1 = 14 |
| 2024-2 | 450002-413 | 5.2 | [1, 1, 2, 1] | 3 | 1 + 2 + 6 + 4 = 13 |
| 2024-2 | 450002-413 | 5.3 | [0, 2, 2, 1] | 3 | 14 |
| 2026-2 | 450002-413 | 5.1 | [1, 0, 2, 2] | 4 | 1 + 6 + 8 = 15 |
| 2026-2 | 450002-413 | 5.2 | [0, 1, 2, 2] | 4 | 2 + 6 + 8 = 16 |
| 2026-2 | 450002-413 | 5.3 | [0, 1, 3, 1] | 4 | 2 + 9 + 4 = 15 |
| 2026-2 | 6511-401 | 3.1 | [1, 2, 1, 1] | 2 | 1 + 4 + 3 + 4 = 12 |
| 2026-2 | 6511-401 | 5.1 | [0, 2, 2, 1] | 3 | 4 + 6 + 4 = 14 |
| 2026-2 | 5674-401 | 5.1 | [0, 0, 3, 2] | 5 | 9 + 8 = 17 |
| 2026-2 | 5674-401 | 5.2 | [0, 1, 2, 2] | 4 | 2 + 6 + 8 = 16 |

Las celdas con secciones quedan así, con `conteo_secciones` en el orden total, publicadas, en la meta, debajo de la meta y sin dato.

| Periodo | Celda | Secciones de la celda | Mediciones por nivel | Con 3 o 4 | % | Promedio | En la meta | Conteo de secciones |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024-2 | G4 en REFUERZO | 450002-413 | [1, 5, 6, 3] | 3 + 3 + 3 = 9 de 15 | 60,0 | (14 + 13 + 14) / 15 = 41 / 15 = 2,73 | No | 1, 1, 0, 1, 0 |
| 2026-2 | G4 en INICIAL | 6511-401, PI 5.1 | [0, 2, 2, 1] | 3 de 5 | 60,0 | 14 / 5 = 2,80 | No | 1, 1, 0, 1, 0 |
| 2026-2 | G4 en REFUERZO | 450002-410, 411, 412 y 413 y 450010-410 y 412 | [1, 2, 7, 5], todas de la 413 | 4 + 4 + 4 = 12 de 15 | 80,0 | (15 + 16 + 15) / 15 = 46 / 15 = 3,07 | Sí | 6, 1, 1, 0, 5 |
| 2026-2 | G4 en LOGRADO | 5674-401 | [0, 1, 5, 4] | 5 + 4 = 9 de 10 | 90,0 | (17 + 16) / 10 = 3,30 | Sí | 1, 1, 1, 0, 0 |
| 2026-2 | G3 en INICIAL | 6511-401, PI 3.1 | [1, 2, 1, 1] | 2 de 5 | 40,0 | 12 / 5 = 2,40 | No | 1, 1, 0, 1, 0 |
| 2026-2 | E2 en REFUERZO | 450010-410 y 412 | [0, 0, 0, 0] | 0 de 0 | null | null | null | 2, 0, 0, 0, 2 |

- En 2026-2 las demás celdas no tienen secciones y traen `conteo_secciones` en 0, que son G3 en REFUERZO (450006, 450009 y 560046 sin secciones) y en LOGRADO (5674 sin plan del SO 3), E2 en INICIAL y en LOGRADO, y G6, G8, E1 y E3 en los tres estadíos (450002 no mide el SO 4).
- En 2024-2 solo G4 en REFUERZO tiene secciones, así que G4 en INICIAL y en LOGRADO dicen «Sin medición en el periodo».
- G1, G2, G5 y G7 no tienen SO en AMB-2026.

Las cifras del escenario sin filtro viven en el oráculo escrito a mano `tests/datos_inventados/oraculo_011.md` (propuesta), que copia las tablas de esta sección con su cuenta, junto a las tablas maestras inventadas de las que salen los exports (US-107). En el clúster desechable las tres filas de Química y todas las celdas de Ambiental coinciden con el oráculo. En la rama `demo-011` de Neon la siembra excluye 5643 en 2026-1, que develop ya tiene, así que la fila de 2026-1 de P9 muestra lo que develop tenga, y las celdas de 2026-2 coinciden con el oráculo solo si develop no tiene cargas de 450002, 6511 ni 5674 en 2026-2 (SC-003 y J-72).

Los escenarios de la enmienda usan estas cifras y las siembran ellos mismos cuando necesitan más. La 705 (sin profesor), la 706 (con «Profesor Inventado Varias» y «Profesor Inventado Setecientos Uno»), la 707 (con su conjunto de reglas sin META_LOGRO) y los 200 estudiantes del escenario de redondeo son datos inventados que crea cada prueba en su propia base, no la demostración. En 2026-1 el curso queda en [1, 2, 7, 5], 12 de 15 (80,0 %) y promedio 46 / 15 = 3,07. Las secciones aprobadas, con la meta de 80,0 %, son la 701 y la 702, y la 703 no lo es, así que «% Profesores Aprobados» da 2 de 3, que es 66,67 %. En Ambiental, G4 en 2026-2 suma 24 de 30 mediciones (80,0 %) con promedio 93 / 30 = 3,10, y las secciones se miden por PI como en la tabla anterior.

## Equivalencias con el tablero

El pedido del 2026-12-09 reemplaza la decisión «idéntica con profesor» del 2026-12-07 por una réplica visual por visual de las tres páginas del tablero. Las referencias son las páginas 1 a 3 de `tablero_stefanny_3_paginas.pdf`, las capturas al 100 % de las tres páginas y las definiciones de cada visual leídas del propio `.pbix` en el Power BI Desktop del Windows de Jefferson (posición en el lienzo de 1920 por 1080, campos, orden y formato condicional). Todo eso queda fuera de git. El diseño de cada caja, de los tokens y de las piezas vive en `design-system/abet-ulima/pages/tableros.md` del Front, y la tabla de formato por medida en su sección 5 (AD-246). Las tres pantallas leen la ruta 28 una sola vez y filtran y suman en el navegador (AD-240 y AD-241).

### «Resumen Curso» en P8

| Visual de la página | En P8 | Razón |
| --- | --- | --- |
| Segmentador jerárquico «AÑO, CICLO» | El mismo, con el periodo de la cabecera elegido al abrir | US-185 |
| Segmentador de lista «CURSO» | El mismo, que nace con el curso de `#/resumen?asignatura=` | US-184 |
| Segmentadores de mosaico «PI», «PROFESOR», «SECCIÓN», «Nivel» y «Competencia» | Los mismos, que se filtran entre sí, con «(En blanco)» para un valor que falta | US-184 y US-189 |
| Gráfico de columnas agrupadas «Promedio de CALIFICACIÓN» por PROFESOR y PI | Igual, con los profesores en orden de promedio descendente y una columna por PI | US-181 y BR-RESULTADOS-15 |
| Tarjetas «% Profesores Aprobados» y «Promedio Nota» | Iguales, con «66,67 %» y «3,07» para 5643 en 2026-1 | US-180 y AD-248 |
| Gráfico circular de secciones aprobadas y no aprobadas | Igual, con «2 (66,67 %)» y «1 (33,33 %)» | US-180 |
| Tabla de secciones con fila Total | Igual, en orden de profesor descendente y con el porcentaje coloreado por la meta del R-17 en lugar de los cortes fijos 0,79 y 0,8 del tablero | US-181 y J-130 |
| Barra apilada al 100 % de alumnos aprobados y desaprobados | Igual, partida en 80 y 20 para la misma semilla | US-180 |

### «Histórico por Profesor» en P9

| Visual de la página | En P9 | Razón |
| --- | --- | --- |
| Segmentadores «AÑO, CICLO», «CURSO», «PI», «PROFESOR», «Competencia» y «Nivel» | Los mismos, sin periodo guardado, y el de competencia es el único segmentador de texto | US-184, US-185 y US-186 |
| Gráfico de área del promedio de CALIFICACIÓN por Periodo | Igual, con los periodos en orden de promedio descendente | US-182 |
| Gráfico de líneas de alumnos aprobados y desaprobados por Periodo | Igual, con los periodos en orden de aprobados descendente | US-182 |
| Tabla de secciones y barras de aprobados por periodo | Sin ellas, porque el tablero no las trae. Se retiran con US-101 | US-182 |

### «Resumen Competencias - Nivel» en P10

| Visual de la página | En P10 | Razón |
| --- | --- | --- |
| Segmentadores «Periodo», «SO», «PI», «Nivel Asignatura» y «Competencia» | Los mismos, que se filtran entre sí | US-184 y US-189 |
| Gráfico de área del promedio por periodo | Igual | US-183 |
| Barras horizontales apiladas de secciones aprobadas y no aprobadas por periodo | Iguales, con el periodo de más secciones aprobadas primero | US-183 |
| Barra apilada al 100 % de alumnos aprobados y desaprobados por periodo | Igual, con «Alumnos Aprobados» como rótulo, porque cada uno es una medición de estudiante por PI | US-183 |
| Tabla de secciones con fila Total | Igual, en porcentaje descendente y con el fondo del porcentaje según el rango visible, con corte en el mínimo más el 80 % de la diferencia, y el veredicto de la meta escrito aparte | US-183 y AD-244 |

El clic en una columna, una tajada o una fila del tablero filtra los demás visuales. El sistema no lo replica y se filtra solo con los segmentadores, lo que Jefferson decide en J-131 (AD-252).

## Clarifications

### Cambio del 2026-12-10, leyenda de competencias en P8

Pedido de Jefferson del 2026-12-10. P8 «Resumen del curso» debe decir a los coordinadores el nombre de cada competencia (G4, G8...) y su Student Outcome, que el tablero de Stefanny no dice. El ejemplo real de Ambiental es 450002, con G4 «Trabajo colaborativo» para el SO 5 y G8 «Comportamiento ético» para el SO 4, y 450003, con E1 para el SO 1 y G2 sin SO.

- Q: ¿Dónde va el texto? → A: En una leyenda de competencias debajo del lienzo de P8, fuera de él. El lienzo sigue idéntico al .pbix (AD-243, FR-024 y FR-027), y la leyenda no suma ni cambia una tarjeta, un gráfico ni una tabla de la página.
- Q: ¿Qué cambia en la ruta 28? → A: Cada elemento de `competencias` de una fila suma `nombre` (`abet.competencia.nombre`) y `so`, los números de `abet.competencia_so` de esa versión de catálogo en orden ascendente, y cada fila suma `so_descripcion` (`abet.so.descripcion` del SO de la fila). La lista cerrada de la sección 17.2 pasa de 12 a 13 claves por fila y de 2 a 4 por competencia (FR-109 y BR-RESULTADOS-22).
- Q: ¿Qué pasa con una competencia sin SO, como G2? → A: Con la consulta vigente no sale en ninguna fila, porque cada fila toma solo las competencias que aportan al SO de su PI (BR-RESULTADOS-17). `so` vale `[]` solo si ese filtro cambia, y la prueba comprueba que G2 asignada a una asignatura no sale y que ninguna lista `so` sale vacía. Si la coordinación quiere ver G2 en la leyenda, hace falta una decisión sobre qué filas la traen (J-163).

### Enmienda del 2026-12-10, ancho estable de la página

Pedido de Jefferson del 2026-12-10, con una captura de P8 en la cuenta de la coordinación: «veo que cuando entro a cada uno de los paneles el ancho de la página cambia, repáralo por favor». La medición con la API simulada da a 1100 px el logo, el menú y el título en 186 px en P2, P5, P6 y P7 y en 24 px en P8 y P9, porque el contenedor de `App.tsx` pasaba de `max-w-3xl` centrado a 1920 px.

- Q: ¿Qué cambia de AD-243 y de FR-027? → A: La variante ancha deja de ser solo de P8 a P10. La cabecera y el contenedor miden hasta 1920 px en todas las pantallas, P8, P9 y P10 usan todo ese ancho, y las demás ponen su contenido en una columna de `max-w-3xl` alineada a la izquierda del marco. El canal de la barra vertical no se reserva, porque el navegador de las pruebas oculta la barra y aun así resta su canal, y con las barras clásicas de Windows esa barra solo corre el borde derecho.
- Q: ¿Cambian los datos, las rutas o los textos? → A: No. Cambia solo la posición del contenido en las pantallas angostas desde unos 800 px de ancho de ventana, que dejan su centrado y quedan alineadas con el logo. A 375 px nada cambia.
- Cambio del 2026-12-10, spec 021 (US-246, J-162). Jefferson pide después «colocarlo todo a la izquierda no ayuda, necesito que esté centrado», así que la columna de `max-w-3xl` de P1 a P7 y P11 vuelve a ir centrada dentro del marco de 1920 px. La cabecera y el menú siguen en el mismo lugar en todas las pantallas, P8, P9 y P10 siguen con todo el ancho, y el título se mueve solo al entrar a un tablero.
- Q: ¿Cómo se comprueba? → A: Con `e2e/ancho_estable.spec.ts` del Front, que recorre el menú de la coordinación a 375, 1100 y 1920 px y exige la misma posición de la cabecera, del menú, del `main` y del título en cada pantalla, y con una prueba de Vitest que falla con el contenedor anterior. Las reglas visuales quedan en `design-system/abet-ulima/MASTER.md` del Front.

### Decisión del 2026-12-07 a las 13:13 (Lima)

Jefferson elige «idéntica con profesor» para P9 y P10. En la spec 011 la coordinación sí ve vistas por profesor (D-57). BR-RESULTADOS-10 incorpora una excepción solo para P9 y P10 y sus rutas. P6 y P8 conservan el orden por sección y la omisión de los nombres de docentes. La excepción amplía la visibilidad de nombres prevista por FR-012 de la spec 010 solo a estas dos pantallas y sus tres rutas. En el libro R-17 los nombres siguen solo en D10. Ampliada el 2026-12-09 a P8 y a la ruta 28 (BR-RESULTADOS-10 y Session 2026-12-09).

### Session 2026-12-09

Pedido de Jefferson del 2026-12-09, con su aprobación explícita de esta dirección, como la del 2026-12-07 («idéntica con profesor»): «no he visto los gráficos que hizo Steff con su PBI dentro del sistema, insisto, abrelos usando mi windows o algo y necesito que aparezca IDENTICO PARA AYUDAR AL PROFESOR POR FAOV». Las tres páginas del tablero se abrieron ese día en el Power BI Desktop 2.159 del Windows de Jefferson y se leyó cada visual del `.pbix`. Cada decisión queda como valor provisional hasta que Jefferson la confirme.

- Q: ¿Qué reemplaza la enmienda? → A: Las rutas 23 a 25 y las historias US-100 a US-104 se retiran antes de publicarse, y los reemplazan la ruta 28 (US-187) y las historias US-180 a US-189. La decisión del 2026-12-07 se amplía a P8, y P9 y P10 pasan a replicar sus páginas del tablero (AD-240 y AD-245).
- Q: ¿Por qué P8 muestra nombres de profesores si BR-RESULTADOS-10 y BR-RESULTADOS-15 los excluían? → A: Porque la página «Resumen Curso» los trae y el pedido es idéntico. BR-RESULTADOS-10, 15 y 18 reciben un cambio fechado que extiende la excepción a P8 y a la ruta 28, y P6 y las rutas 12 y 20 siguen sin nombres. La respuesta lleva `Cache-Control: no-store` y su registro no guarda nombres (AD-251).
- Q: ¿Por qué el Front suma y no el Back? → A: Porque el filtrado cruzado de los segmentadores debe responder al instante, y una respuesta nueva por clic no lo logra. El Front suma enteros y redondea la mitad hacia arriba, como `ROUND(numeric)` de PostgreSQL, y los vectores de `tests/tablero/vectores_redondeo.json` del Front los corre el Back contra la base. La excepción fechada alcanza a BR-RESULTADOS-13, 14, 15 y 19, y no a la 11, que es de P6 (AD-241).
- Q: ¿Cuándo una sección o un profesor están aprobados? → A: Una sección suma sus filas visibles, su porcentaje es nulo si sus PI traen niveles esperados distintos o algún logrado nulo, y su meta es nula si las metas difieren. Está aprobada si su porcentaje, en décimos, llega a la meta. «% Profesores Aprobados» cuenta secciones, como la medida del tablero (AD-248).
- Q: ¿Qué cantidad de datos entrega la ruta 28? → A: Una carrera a la vez, la pedida o por omisión la primera, y todo el alcance con alcance CURSO. La respuesta es normalizada, con `secciones` y `filas` que la nombran por posición, y más de 10 000 filas responden 413 (AD-240 y AD-249).
- Q: ¿Por qué P10 rotula «Alumnos Aprobados» si esta spec rotulaba «mediciones»? → A: Por el pedido de idéntico. Cada alumno de esa tabla es una medición de estudiante por PI, igual que una fila del tablero, y la regla de D-32 sigue abierta con la franja provisional (AD-246).
- Q: ¿Qué color usa la tabla de P8? → A: El de la meta del R-17 de cada sección, y no los cortes fijos 0,79 y 0,8 del tablero, que dejan sin color lo que está entre los dos. Es la diferencia J-130, con la meta del R-17 como valor provisional (AD-244).
- Q: ¿El clic en un visual filtra los demás, como en Power BI? → A: No. Es la única diferencia funcional con el tablero, que se informa a Jefferson en J-131 (AD-252).
- Q: ¿Con qué versión sale? → A: La 0.8.0, después de la 0.7.0 de la spec 018 y sin tocar main antes de que esa se publique (J-132).
- Q: ¿Cómo se comprueba que quedó idéntico? → A: Con un humo de Playwright en el clúster desechable que recorre P8, P9 y P10 y guarda capturas lado a lado con las del tablero fuera de todo repositorio, que Jefferson revisa (T045 y T080).

### Session 2026-11-25

- Q: ¿Por qué P10 no se demuestra con Industrial? → A: IND-2026 no tiene rúbricas por nivel (D-50 de la spec 008) ni competencias ni estadíos (D-60), y las aserciones de `V1_12:246-264` exigen 0 filas en `rubrica_nivel`, `competencia` y `asignatura_competencia`. Inventar ese mapeo sería una migración con datos curriculares falsos. P10 se demuestra con Ambiental y dice con texto que Industrial aún no tiene el mapeo.
- Q: ¿Por qué el segundo periodo de Ambiental es 2024-2? → A: La coordinación de una carrera ve toda sección de una asignatura de su plan de estudios en un periodo con vigencia, y 5643 está en el plan de AMB-2026. Una vigencia de AMB en 2025-1, 2025-2 o 2026-1 deja a la coordinación de Ambiental ver las secciones de Química General de la demostración, así que la semilla crea el periodo 2024-2, que no tiene secciones de 5643 (J-75).
- Q: ¿Por qué la demostración no va a develop de Neon? → A: develop ya tiene 18 secciones de 5643 en 2026-1 con cargas de la capacitación, el ensayo se niega a cargar una asignatura con cargas en el periodo y J-52 pide una base aparte. La demostración vive en una rama de Neon creada desde develop, y retirarla es borrar esa rama (J-72).
- Q: ¿Las cargas de la demostración son R-17 antiguos? → A: No. Son exports inventados con el formato de Blackboard, así que quedan como BLACKBOARD_EXPORT. R17_HISTORICO queda para el lector de los R-17 de periodos anteriores (H34), que esta spec no construye y que hará falta cuando lleguen los R-17 reales.

Decisiones del dueño técnico del 2026-11-25. Cada una queda como valor provisional hasta la aprobación de la spec.

- Q: ¿Qué secciones forman una celda de la ruta 24? → A: Las de las asignaturas del plan de estudios de la carrera que tienen ese estadío para esa competencia en `abet.asignatura_competencia` y un `plan_medicion` de un PI de un SO de esa competencia en el periodo. Las que tienen carga PUBLICADA suman sus mediciones, y las demás, sin carga o con una carga RECHAZADA, cuentan en `conteo_secciones.sin_dato`, igual que en la ruta 20. El oráculo se recalcula con todas las secciones que la base de los escenarios trae, así que G4 en REFUERZO de 2026-2 tiene seis secciones y cinco sin dato, y la base de los escenarios no carga `db/pruebas/datos_sinteticos.sql` (FR-005, FR-006 y 2026-11-25).
- Q: ¿Dónde se comprueba el rango de códigos de la demostración? → A: En `sembrar_demostracion.py`, una sola vez antes de la primera carga y sobre los exports de todos los manifiestos juntos, y no en `ensayar_capacitacion.py`, que carga un manifiesto por corrida sin mirar el rango (FR-013, FR-014 y 2026-11-25).
- Q: ¿Qué siembra la demostración en 2026-1 de la rama `demo-011`? → A: Nada. La siembra excluye 5643 en 2026-1, que develop ya tiene, y `demo-011` hereda de develop los datos reales de 2026-1 que D-10 autoriza en Neon. Las cuentas inventadas de la vista previa ya los ven hoy en develop, y ninguna captura ni humo de Playwright los registra, por el preflight de la spec 008, que impide versionar capturas y resultados de Playwright (FR-022 de esa spec). Las celdas de 2026-2 del oráculo se comprueban en el clúster desechable, y en `demo-011` solo si develop no tiene cargas de esas asignaturas en 2026-2. Si las tiene, la siembra las informa y omite su ensayo (FR-014, SC-003, J-72 y 2026-11-25).
- Q: ¿La siembra se detiene entera o por asignatura ante cargas ajenas? → A: Depende del periodo. En los periodos que la demostración crea (2024-2, 2025-1 y 2025-2) una carga de una sección sin el prefijo SINTETICO_ es inesperada y la siembra entera se detiene antes de escribir. En un periodo que ya existe, como 2026-2, la siembra informa la asignatura con cargas ajenas y omite su ensayo, sin detenerse, que es lo que suponen SC-003 y J-72 (FR-014 y 2026-11-25).
- Q: ¿En qué orden arma `scripts/api_local.sh` la base de los escenarios? → A: Primero `sembrar_demostracion.py`, con su comprobación del rango, y después el ensayo de 5643 en 2026-1, porque esos exports no están en los manifiestos de la demostración y la comprobación del rango los leería como cargas ajenas. `plan_quimica_2026_1.sql` recibe una `DESCRIPCION_INSTRUMENTO` inventada (T025 y 2026-11-25).
- Q: ¿Qué recibe en la ruta 25 una cuenta con alcance CURSO? → A: 200 con la lista de periodos vacía, igual que la ruta 24, y la ruta 25 acepta el mismo parámetro opcional `carrera` (FR-009 y 2026-11-25).
- Q: ¿Quién decide la falta de la «Base cursos - Nivel» de Industrial? → A: La coordinación de Industrial, en la decisión nueva D-60, con el valor provisional «P10 muestra solo Ambiental». D-50 vuelve a su dueña, Stefanny Montaño, y a su alcance de la spec 008, que son las rúbricas por nivel de los PI de Industrial (2026-11-25).
- Q: ¿Siguen abiertas D-56 y D-32? → A: D-56 no. Se cierra el 2026-11-25 en la spec 009, porque las medidas DAX (Data Analysis Expressions) del tablero coinciden con el valor provisional (rama `docs/009-cierre-d56`). D-32 sigue abierta y nace en la spec 004 como el resumen de un PI medido en varias secciones y de un SO a partir de sus PI (H06 y P14), y esta spec no le atribuye PA-13, que en la spec 004 es solo la propuesta del SO en la meta (2026-11-25).
- Q: ¿Qué hace la siembra ante una base sin la marca `abet.entorno`? → A: Se detiene antes de escribir, salvo en el clúster desechable de `scripts/api_local.sh`. La rama principal lleva `abet.entorno=production` y `develop` `abet.entorno=preview`, y una base restaurada desde un respaldo no lleva marca hasta correr `marcar_entorno.sql` (revisión de Copilot, 2026-12-07).

## User Scenarios & Testing *(mandatory)*

### US-100: La coordinación recibe la evolución del curso en la ruta 23 (Priority: P1)

> **Retirada el 2026-12-09, reemplazada por US-187.** El texto de abajo es el vigente hasta esa fecha y se conserva como registro.

La coordinación de un curso o de una carrera recibe las cifras de cada periodo y sección, con el profesor asignado, y puede filtrar el histórico por profesor.

**Why this priority**: P9 necesita resultados de varios periodos y por profesor. La ruta reutiliza la agregación de la spec 009 después de aplicar el alcance y el filtro.

**Independent Test**: en el clúster desechable, la ruta 23 devuelve para el PI 6.1 los periodos 2026-1, 2025-2 y 2025-1 con 80,0 %, 66,7 % y 60,0 %. Al filtrar por el profesor inventado de la 701, vuelven a calcularse los tres totales solo sobre esa sección de cada periodo.

**Base**: `abet.v_r17_por_pi`, `abet.seccion`, `abet.carga`, `abet.plan_medicion`, `abet.pi`, `abet.so`, `abet.periodo` (`anio` y `ciclo`) y `acceso.coordinacion_alcance` por `app/permisos.periodos_visibles()`, `secciones_visibles()` y `puede_ver_avance()`, con `abet_carga/resultados.resumen_del_curso()`. Los nombres salen de `acceso.docente_seccion` y `acceso.usuario_autorizado` (FR-010). Sin migración.
**Pantalla**: ninguna propia. P9 la consume (US-101).

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/evolucion_del_curso.feature`):

1. **La evolución trae un elemento por periodo en porcentaje descendente**, con 12 de 15, 8 de 12 y 6 de 10 y solo 2026-1 en la meta.
2. **Cada periodo suma alumnos y no promedia porcentajes**, con 66,7 y no 62,8 en 2025-2.
3. **Cada periodo trae sus niveles, su promedio y sus alumnos sin evidencia.**
4. **El conteo de secciones de cada periodo cuenta la meta solo sobre las publicadas.**
5. **Las secciones van dentro de su periodo en porcentaje descendente y con su profesor.**
6. **Un periodo con secciones y sin cargas publicadas trae nulos y no ceros.**
7. **Metas distintas dentro de un periodo dejan nula solo la meta de ese periodo.**
8. **Los periodos desempatan por año y ciclo.**
9. **La coordinación del curso ve solo los periodos de su alcance.**
10. **Cada periodo trae las mismas cifras que la ruta 20 de ese periodo.**
11. **Con un conjunto de reglas provisional cada periodo sale provisional.**
12. **La respuesta de la evolución trae solo las claves de su lista cerrada**, con los nombres de docentes acotados a las claves `profesores`.
13. **El profesor recibe 403 en la evolución del curso.**
14. **Sin sesión la evolución responde 401.**
15. **Una asignatura mal formada responde 422 sin leer la base.**
16. **La coordinación de Ambiental recibe la evolución de 5643 sin indicadores.**
17. **La ruta 23 filtra por profesor antes de calcular.**
18. **Un profesor fuera del alcance y uno inexistente reciben la misma respuesta vacía.**

---

### US-101: P9 muestra la evolución del curso (Priority: P1)

> **Retirada el 2026-12-09, reemplazada por US-182.** El texto de abajo es el vigente hasta esa fecha y se conserva como registro.

La coordinación de Química General filtra P9 por profesor y ve el promedio, los aprobados y desaprobados y las cifras de cada sección por periodo.

**Why this priority**: P9 presenta las cifras de la ruta 23 con los gráficos y el filtro de «Histórico por Profesor».

**Independent Test**: Vitest comprueba el filtro «Profesor», el área del promedio, las barras de aprobados y desaprobados y la tabla de 2025-2 en el orden 702, 701 y 703 con sus profesores inventados.

**Base**: ninguna directa. P9 escribe lo que traen las rutas 23 y 21 (BR-RESULTADOS-11).
**Pantalla**: P9 «Evolución del curso» (propuesta), solo para la cuenta COORDINADOR, en el menú después de «Resumen del curso», enlazada desde cada curso de P7 y desde P8, con el fragmento `#/evolucion?asignatura=` y montada con `key` por asignatura. Reutiliza `Franja` y `SelectorDeCurso` de `src/pantallas/ResumenCurso.tsx`. El gráfico y la tabla siguen FR-011.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantalla_evolucion_del_curso.feature`):

1. **P9 escribe una fila por periodo en porcentaje descendente con su cifra.**
2. **Cada fila escribe su promedio, sus alumnos sin evidencia y sus secciones en la meta.**
3. **P9 dibuja el área del promedio y las barras de aprobados y desaprobados.**
4. **El detalle de un periodo ordena las secciones y colorea el porcentaje por rango.**
5. **Un periodo sin cargas publicadas no dibuja una barra de 0 %.**
6. **P9 filtra gráficos y tabla por profesor.**
7. **P9 marca las cifras provisionales.**
8. **La coordinación de la carrera elige el curso de la evolución.**
9. **Solo la coordinación ve la evolución y la abre desde P7 y P8.**
10. **P9 a 375 px no se desplaza a lo ancho y se recorre con teclado** (Playwright).

---

### US-102: La coordinación de la carrera recibe el logro por competencia y estadío en la ruta 24 (Priority: P1)

> **Retirada el 2026-12-09, reemplazada por US-187 y US-189.** El texto de abajo es el vigente hasta esa fecha y se conserva como registro.

La coordinación de Ambiental recibe las cifras de cada competencia y estadío en un periodo, con las asignaturas, las secciones, sus profesores y los PI que componen cada celda. El filtro de profesor aplica a sus agregados.

**Why this priority**: sin estas cifras P10 no tiene qué mostrar, y hoy ningún módulo de `abet_carga` ni de `app` lee `asignatura_competencia` ni `competencia_so`.

**Independent Test**: en el clúster desechable, la ruta 24 da a G4 3 de 5 en INICIAL, 12 de 15 en REFUERZO y 9 de 10 en LOGRADO. Con «Profesor Inventado Uno» asignado solo a 450002-413 quedan 12 de 15 en REFUERZO y sin mediciones en INICIAL y LOGRADO.

**Base**: `abet.seccion` de `secciones_visibles()` unida a `abet.catalogo_vigencia` y `abet.plan_estudios` de la carrera en el periodo, a `abet.asignatura_competencia` por versión y asignatura (`pk_asignatura_competencia`, `ck_asignatura_competencia_estadio`), a `abet.competencia_so` por competencia y versión y a `abet.plan_medicion` de la carrera por periodo, asignatura y SO, con `abet.pi` por `pm.pi_id` y su código, y `abet.v_r17_por_pi` de las cargas PUBLICADA de esas secciones por `carga_id` con `abet.carga` (`carrera_id` y `seccion_id`). La carrera sale de `app/permisos.alcance_de()` y las secciones de `secciones_visibles()`. `abet_app` ya lee esas tablas (`crear_rol_app.sql:82-91`). Sin migración ni vista nueva (AD-84).
**Pantalla**: ninguna propia. P10 la consume (US-103).

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/competencias_por_estadio.feature`):

1. **G4 trae una celda por estadío con sus mediciones**, con 60,0, 80,0 y 90,0.
2. **Cada celda trae sus asignaturas, sus secciones y su desglose por PI**, con las seis secciones de G4 en REFUERZO y cinco sin dato.
3. **La 450002 suma a G4 por el SO 5 y no a G8.**
4. **La unidad de la celda es la medición de un estudiante en un PI.**
5. **Una celda sin mediciones trae nulos y no ceros.**
6. **Una sección sin carga publicada cuenta como sin dato en su celda.**
7. **Las competencias sin SO vienen sin celdas.**
8. **El plan de Industrial de 5643 no suma a E3 de Ambiental.**
9. **Todos los estadíos cuentan con el mismo nivel esperado.**
10. **Las competencias y los estadíos van en un orden fijo.**
11. **Cada celda trae sus mediciones por nivel y su promedio.**
12. **Con un conjunto de reglas provisional las celdas salen provisionales.**
13. **La respuesta de las competencias trae solo las claves de su lista cerrada.**
14. **La coordinación de un curso recibe la lista de competencias vacía.**
15. **Una carrera sin el mapeo de competencias recibe la lista vacía.**
16. **El profesor recibe 403 en las competencias y sin sesión la ruta responde 401.**
17. **Un periodo o una carrera mal formados responden 422 sin leer la base.**
18. **Una carrera fuera del alcance responde 200 con la lista vacía.**
19. **La ruta 24 filtra por profesor antes de calcular.**

---

### US-103: P10 muestra las competencias por estadío (Priority: P1)

> **Retirada el 2026-12-09, reemplazada por US-183.** El texto de abajo es el vigente hasta esa fecha y se conserva como registro.

La coordinación de Ambiental filtra por profesor la matriz de competencia por estadío y ve las asignaturas, las secciones y los PI de cada celda.

**Why this priority**: es lo que la coordinación ve de la página 3 del tablero. Sin P10 la ruta 24 no llega a nadie.

**Independent Test**: con la respuesta simulada del primer escenario de US-102, Vitest encuentra en P10 la fila «G4 · SO 5 · PI 5.1, 5.2 y 5.3» con «12 de 15 mediciones en el nivel esperado o superior (80,0 %)» en REFUERZO, la fila G1 con «Sin SO asociado» y ninguna celda con la palabra «alumnos».

**Base**: ninguna directa. P10 escribe lo que trae la ruta 24 (BR-RESULTADOS-11).
**Pantalla**: P10 «Competencias por estadío» (propuesta), en el menú solo de la cuenta COORDINADOR con alcance CARRERA, con el fragmento `#/competencias` y el periodo de la cabecera. La matriz va en una región desplazable con nombre «Matriz de competencias», con las cifras escritas y un detalle por celda que muestra la tabla de FR-011.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantalla_competencias.feature`):

1. **P10 escribe la matriz de G4 con una cifra por estadío.**
2. **La fila de cada competencia dice su SO y sus PI medidos.**
3. **El detalle de una celda trae sus asignaturas, secciones, profesores y PI.**
4. **Una celda sin medición no dibuja una barra de 0 %.**
5. **Las competencias sin SO lo dicen en la fila.**
6. **P10 rotula mediciones y marca las cifras provisionales.**
7. **Una carrera sin el mapeo de competencias lo dice con texto.**
8. **La coordinación de un curso lee que la página es de la carrera.**
9. **P10 ordena y colorea el detalle sin reordenar la matriz.**
10. **Solo la coordinación de la carrera ve las competencias en el menú.**
11. **P10 a 375 px desplaza a lo ancho la matriz y el detalle dentro de sus regiones** (Playwright).
12. **P10 aplica el mismo filtro de profesor a las rutas 24 y 25.**

---

### US-104: La coordinación de la carrera ve la evolución de una competencia (Priority: P2)

> **Retirada el 2026-12-09, reemplazada por US-183.** El texto de abajo es el vigente hasta esa fecha y se conserva como registro.

La coordinación de Ambiental elige una competencia y consulta sus tres estadíos mediante gráficos y una tabla por periodo, con el filtro de profesor de P10.

**Why this priority**: los tres gráficos de la página 3 usan el periodo como eje, pero la matriz de US-103 ya responde la pregunta principal de la coordinación en un periodo, así que la evolución va después.

**Independent Test**: `GET /api/resumen-carrera/competencias/evolucion?competencia=G4` (propuesta) da a la coordinación de Ambiental 2024-2 y 2026-2 en ese orden, con REFUERZO en 60,0 y 80,0 e INICIAL sin medición en 2024-2.

**Base**: la consulta de US-102 una vez por periodo de `periodos_visibles()`, en la misma transacción de solo lectura.
**Pantalla**: P10, con el selector «Competencia», los gráficos por estadío y su tabla de valores por periodo.

**Acceptance Scenarios** (`competencias_por_estadio.feature` y `pantalla_competencias.feature`):

1. **La evolución de G4 trae los periodos visibles en orden cronológico.**
2. **Un periodo sin la vigencia de la carrera no aparece en la evolución.**
3. **Una competencia mal formada responde 422 y el profesor recibe 403.**
4. **La evolución de las competencias trata el alcance y la carrera como la ruta 24.**
5. **P10 dibuja el promedio y las barras de evolución de G4 por estadío.**
6. **La ruta 25 filtra los periodos por el mismo profesor que la ruta 24.**

---

### US-105: La semilla de Química suma 2025-1 y 2025-2 (Priority: P1)

Como dueño técnico, quiero una semilla `db/datos/historico_quimica_inventado.sql` (propuesta) con la vigencia de IND-2026, el plan de 5643 con el PI 6.1, las secciones, sus profesores y la fila de alcance de la coordinación del curso en 2025-1 y 2025-2, para que 5643 tenga tres periodos con carga y P9 muestre una evolución.

**Why this priority**: es el «si falta data, genera data» del pedido. Sin un segundo periodo, P9 tiene un solo punto.

**Independent Test**: en un clúster desechable con la siembra de Química de la spec 008, la semilla con `-v aplicar=1` deja a 5643 con plan del PI 6.1 en 2025-1, 2025-2 y 2026-1, y la ruta 18 ofrece a `coordinador.quimica@example.invalid` 2026-1, 2025-2 y 2025-1.

**Base**: `abet.catalogo_vigencia` (`pk_catalogo_vigencia`), `abet.plan_medicion` (`fk_plan_medicion_vigencia` y `uq_plan_medicion`), `abet.seccion` (`uq_seccion` y `uq_seccion_curso_bb`), `acceso.docente_seccion` (`uq_docente_seccion`) y `acceso.coordinacion_alcance` (`ck_coordinacion_alcance_periodo`), con la huella de `db/plataforma/neon/huella_ambiental.sql` y la lista `SEMILLAS` de `tests/semillas_inventadas.py`. La vigencia de IND-2026 en 2025 es una ficción del catálogo (H26) que vive solo en la rama de la demostración y en el clúster desechable (J-75).
**Pantalla**: ninguna. Da los datos de P9.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/datos_de_demostracion.feature`):

1. **La semilla histórica corre en seco salvo con aplicar.**
2. **Con aplicar 5643 queda con plan, secciones, profesores y alcance en 2025-1 y 2025-2.**
3. **La ruta 18 ofrece los tres periodos a la coordinación del curso.**
4. **Las semillas de la demostración no cambian el catálogo.**
5. **Una segunda corrida de las semillas no duplica filas.**

---

### US-106: La semilla de Ambiental cubre los tres estadíos y un segundo periodo (Priority: P1)

Como dueño técnico, quiero una semilla `db/datos/competencias_ambiental_inventado.sql` (propuesta) con una asignatura por estadío de G4 en 2026-2 (6511 en INICIAL, 450002 en REFUERZO y 5674 en LOGRADO) y la 450002 en el periodo nuevo 2024-2, para que P10 muestre sus tres estadíos con datos y el segmentador «Periodo» ofrezca dos periodos.

**Why this priority**: sin esta semilla Ambiental no tiene mediciones en INICIAL ni en LOGRADO, y P10 sale casi vacía.

**Independent Test**: en un clúster desechable con `periodo_2026_2_inventado.sql`, la semilla con `-v aplicar=1` deja el plan de 6511 con 3.1 y 5.1 y el de 5674 con 5.1 y 5.2 en 2026-2, la sección 413 de 450002 en 2026-2 y en 2024-2, y ningún plan con un SO que su asignatura no tributa.

**Base**: `abet.periodo` (2024-2, con `ck_periodo_anio` y `ck_periodo_ciclo`), `abet.catalogo_vigencia` (AMB-2026 en 2024-2, ficción del catálogo de J-75, y en 2026-2, que ya existe), `abet.plan_medicion` (`fk_plan_medicion_asig_so` y `fk_plan_medicion_pi`), `abet.asignatura_so`, `abet.seccion` y `acceso.docente_seccion`, con un profesor inventado por sección nueva. Reutiliza `coordinacion@example.invalid` y no crea otra cuenta de coordinación.
**Pantalla**: ninguna. Da los datos de P10.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/datos_de_demostracion.feature`):

1. **La semilla de Ambiental respeta el SO de cada asignatura.**
2. **La semilla crea 2024-2 sin abrir Química a la coordinación de Ambiental.**
3. **Cada sección nueva de Ambiental tiene un profesor inventado.**

---

### US-107: Las tablas maestras inventadas suben por el flujo normal de carga (Priority: P1)

Como dueño técnico, quiero que las tablas maestras inventadas de cada periodo y asignatura pasen por `scripts/generar_exports_desde_maestra.py` y suban con `db/herramientas/ensayar_capacitacion.py` como el profesor de cada sección, para que la demostración recorra el lector, la validación, la publicación, el R-17 y el conciliador reales, sin INSERT directos en `abet.medicion`.

**Why this priority**: es lo que muestra el sistema de punta a punta. Sin cargas, P9 y P10 solo muestran nulos.

**Independent Test**: en el clúster desechable de `scripts/api_local.sh` con las semillas de US-105 y US-106, el ensayo de cada periodo y asignatura termina con «Ensayo sin diferencias», sin comprobar el rango de códigos, y la ruta 28 da las filas del oráculo `tests/datos_inventados/oraculo_011.md`.

**Base**: las tablas maestras inventadas de `tests/datos_inventados/maestras_011/` (propuesta), con códigos del rango 99500000 a 99599999, `generar_exports_desde_maestra.py` con `--pi` como lista (AD-97), `ensayar_capacitacion.py` con un manifiesto de varios PI y una corrida del conciliador por PI, sin la comprobación del rango, que vive en `sembrar_demostracion.py` (US-108), `abet_carga/carga.py` (`cargar()`, `tipo_fuente` BLACKBOARD_EXPORT por `ck_archivo_origen_tipo`, `fk_carga_reglas` y `ck_carga_conciliada`), `uq_archivo_origen_sha256`, `uq_carga_columna_pi`, `ck_carga_columna_encabezado`, `uq_estudiante_codigo` y `ck_estudiante_codigo`.
**Pantalla**: P4 (constancia de cada carga), y da los datos de P9 y P10.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/datos_de_demostracion.feature`):

1. **El generador arma un export por sección con todos sus PI.**
2. **Dos corridas del generador dan los mismos bytes.**
3. **Ningún export de la demostración repite la huella de otro.**
4. **Un mismo estudiante inventado aparece en dos periodos con un solo registro**, sin que el ensayo compruebe el rango.
5. **Cada export sube por el flujo normal y queda publicado con su R-17.**
6. **Una segunda corrida del ensayo no sube nada.**
7. **El oráculo escrito a mano coincide con las tablas maestras y con la ruta 28.** Las filas de `GET /api/tablero` sobre la base cargada con las tablas maestras traen, por sección y PI, los mismos `estudiantes_por_nivel`, `logrados`, `calificados` y `sin_evidencia` que la tabla «Cuenta por sección y PI» del oráculo, sin una fila más ni una menos para la coordinación de Química y la de Ambiental. El Front suma esas filas por periodo y por celda de competencia, así que el escenario no cuenta secciones por celda (enmienda del 2026-12-09).

---

### US-108: La demostración se siembra en una rama de Neon aparte desde el Windows (Priority: P1)

Como Jefferson, quiero que las semillas y las cargas de la demostración corran desde DESKTOP-FKQ5ENS con `en_windows.py` en una rama de Neon creada desde develop, con respaldo previo, corrida en seco y negativa ante la rama principal, para ver P9 y P10 en una vista previa sin tocar develop ni la rama principal.

**Why this priority**: el pedido es que se vea que el sistema funciona, y eso pasa por una vista previa con datos en Neon. La regla global de Jefferson exige que toda escritura en una base salga del Windows.

**Independent Test**: sin `--aplicar`, `db/herramientas/sembrar_demostracion.py --rama demo` (propuesta) informa el respaldo, la huella, la comprobación del rango, las filas que escribiría y los ensayos que correría, sin 5643 en 2026-1, y no escribe, y con `--rama principal --aplicar` sin `--confirmo-principal` termina con 2 antes de conectarse.

**Base**: `db/herramientas/respaldar_neon.sh`, `db/plataforma/neon/huella_ambiental.sql`, `db/plataforma/neon/controles_neon.sql`, las semillas de US-105 y US-106 y el ensayo de US-107, con `~/.claude/scripts/en_windows.py` para las variables de libpq. El guion sigue el molde de `sembrar_quimica.py`, comprueba el rango de códigos una sola vez antes de la primera carga, nunca carga 5643 en 2026-1, se detiene si uno de los periodos que la demostración crea (2024-2, 2025-1 y 2025-2) tiene cargas de secciones cuyo `curso_blackboard` no empieza con SINTETICO_, y en un periodo que ya existe, como 2026-2, omite, con aviso, el ensayo de una asignatura que ya tiene en el periodo cargas que no son de la demostración (FR-014).
**Pantalla**: P9 y P10 en la vista previa de Vercel que apunta a la rama de la demostración (J-72).

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/datos_de_demostracion.feature`):

1. **Sin --aplicar la siembra de la demostración no escribe y no toca 5643 en 2026-1.**
2. **La rama principal pide --confirmo-principal y termina antes de conectarse.**
3. **La siembra comprueba el rango de códigos una sola vez antes de la primera carga.**
4. **Un estudiante del rango en la base detiene la siembra antes de escribir.**
5. **Un export con un código fuera del rango detiene la siembra antes de conectarse.**
6. **La siembra se detiene ante cargas de secciones sin el prefijo SINTETICO_.**
7. **La siembra informa y omite una asignatura con cargas que no son de la demostración.**
8. **Una segunda corrida de la siembra no sube nada.**
9. **Las consultas de control no dan filas después de la siembra.**

### US-180: P8 replica las tarjetas, la torta y la barra al 100 % de «Resumen Curso» (Priority: P1)

La coordinación de Química General abre P8 y ve, con las cifras de su curso, las dos tarjetas, la torta de secciones y la barra de alumnos del tablero de Stefanny Montaño.

**Why this priority**: es lo primero que el pedido del 2026-12-09 exige idéntico. P8 de `develop` (spec 009) no muestra la torta ni la tarjeta de profesores, porque BR-RESULTADOS-15 y US-92.3 las prohíben, y esta historia las enmienda.

**Independent Test**: Vitest abre P8 con 5643 en 2026-1 y la semilla y encuentra «Promedio Nota» en «3,07», «% Profesores Aprobados» en «66,67 %», la torta con «2 (66,67 %)» y «1 (33,33 %)», y la barra de alumnos partida en 80 y 20.

**Base**: la ruta 28 (US-187). Enmienda BR-RESULTADOS-15 y US-92.3 de la spec 009.
**Pantalla**: P8 «Resumen del curso» (`#/resumen`), solo para la cuenta COORDINADOR. El título, la franja «Cifras provisionales.» y el botón del R-18 quedan sobre el lienzo, y los visuales van dentro de él (FR-024 y FR-027).

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`):

1. **dibuja la tarjeta, los PI y los profesores con sus secciones debajo, con los mosaicos de profesor y de sección** (Vitest), con la semilla de ocho secciones y cuatro profesores de la coordinación del curso. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «P8 escribe las tarjetas, la torta y la barra al 100 % con las cifras del curso», con la semilla de 2026-1. Salieron «Promedio Nota», «% Profesores Aprobados», la torta y la barra al 100 % (AD-443).)
2. **conserva la entrada al R-18 y la franja provisional, una sola vez y fuera del lienzo** (Vitest), con el botón «Ver el R-18 del curso» y ninguna pieza que repita la franja. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «P8 conserva la entrada al R-18 y la franja provisional sobre el lienzo».)
3. **P8 apila sus visuales a 375 px sin desplazar la página de lado** (Playwright). (Contenido enmendado el 2026-12-18 por la spec 026, T805. Antes: la tabla y el gráfico de columnas se desplazaban dentro de su región, y ahora salieron y el riel se cierra detrás del botón «Filtros». El humo de Playwright se pone al día en T822.)

---

### US-181: P8 nombra a los profesores en la tabla y en el gráfico de columnas (Priority: P1)

La coordinación ve en P8 qué profesor dicta cada sección, con su promedio y su porcentaje coloreado por la meta, y el promedio de cada profesor por PI.

**Why this priority**: el pedido es ayudar al profesor, y sin los nombres la tabla y el gráfico de columnas no dicen a quién corresponde cada cifra. Esta historia enmienda BR-RESULTADOS-10 y BR-RESULTADOS-15, que hoy excluyen los nombres en P8.

**Independent Test**: Vitest encuentra la tabla de P8 con la 701 de «Profesor Inventado Setecientos Uno» en «3,40» y «100,0 %», la 703 en «2,60» y «60,0 %» y la 702 en «3,20» y «80,0 %», en ese orden, y la fila Total en «3,07» y «80,0 %».

**Base**: `secciones[].profesores` de la ruta 28 (US-187). Enmienda BR-RESULTADOS-10 (la excepción de nombres pasa a P8, P9, P10 y la ruta 28) y BR-RESULTADOS-15.
**Pantalla**: P8, con la tabla de secciones con fila Total y el gráfico de columnas agrupadas.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`):

1. ~~**La tabla de P8 ordena por profesor descendente y colorea el porcentaje con la meta**~~ (Retirado el 2026-12-18 por la spec 026, AD-443: la tabla con fila Total salió de P8. Lo reemplazan los escenarios de `specs/026-tablero-por-rol/aceptacion/curso_con_varios_profesores.feature`, US-348.)
2. ~~**El gráfico de columnas ordena a los profesores por su promedio**~~ (Retirado el 2026-12-18 por la spec 026, AD-443: el gráfico de columnas y el promedio salieron de P8. Lo reemplaza «Por profesor y sección» de US-348.)
3. **una sección sin profesor es el grupo «Sin profesor asignado» y la compartida cuenta con cada uno de sus dos profesores (AD-441)** (Vitest), con «(En blanco)» en el mosaico «PROFESOR» y la sección compartida debajo de cada uno de sus dos profesores. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Una sección sin profesor y una con dos profesores se nombran como en el tablero», con los dos nombres separados por coma.)
4. ~~**Una sección sin meta definida va sin color**~~ (Retirado el 2026-12-18 por la spec 026, AD-443 y AD-445: el color de la celda salió con la tabla. Lo reemplaza «Con metas distintas la tarjeta lo dice y no dibuja marca ni estado» de `curso_con_varios_profesores.feature`.)

---

### US-182: P9 replica «Histórico por Profesor» (Priority: P1)

La coordinación abre P9 y ve el promedio de la calificación y los alumnos aprobados y desaprobados por periodo, y los acota con los segmentadores.

**Why this priority**: es la página 2 del tablero y la que el pedido del 2026-12-09 dice no haber visto. Reemplaza US-101, porque el tablero no trae la tabla por periodo ni las barras que P9 dibujaba.

**Independent Test**: Vitest abre P9 con la semilla de 5643 en 2025-1, 2025-2 y 2026-1 y encuentra el gráfico de área con 2026-1 (3,07), 2025-2 (2,75) y 2025-1 (2,70), y el de líneas con 12 y 3, 8 y 4, y 6 y 4 aprobados y desaprobados en el mismo orden.

**Base**: la ruta 28 (US-187).
**Pantalla**: P9 «Histórico por profesor» (`#/historico`, que reemplaza a `#/evolucion`), con el selector de curso por el segmentador «CURSO» y el fragmento `#/historico?asignatura=` desde P7.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`):

1. **de la coordinación del curso dibuja un gráfico pequeño por profesor con la misma escala** (Vitest), sin elegir año ni ciclo. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «El área del promedio y las líneas de aprobados recorren los periodos». El área y las líneas salieron con AD-443.)
2. **con un profesor elegido la pieza pasa de los gráficos pequeños a una línea del curso con su título** (Vitest). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Elegir un profesor deja solo sus secciones en los dos gráficos», con `aria-pressed` verdadero en su mosaico.)
3. **sin ningún gráfico viejo: ni área, ni líneas de aprobados, ni tabla de secciones (lo que no debe pasar)** (Vitest). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «P9 muestra solo los segmentadores y los dos gráficos del tablero». Los mosaicos de P9 dependen ahora de la vista y ninguna trae «Competencia» (J-209).)

---

### US-183: P10 replica «Resumen Competencias - Nivel» (Priority: P1)

La coordinación de Ambiental abre P10 y ve, por competencia y nivel de la asignatura, la tabla de secciones con su fila Total y las barras por periodo.

**Why this priority**: es la página 3 del tablero. Reemplaza US-103 y US-104, y rotula «Alumnos Aprobados» como el tablero, porque cada uno es una medición de estudiante por PI, igual que una fila del tablero.

**Independent Test**: Vitest elige 2026-2 en «Periodo» y «G4» en «Competencia» con la semilla de Ambiental y encuentra la tabla en el orden «5674 · 401», «450002 · 413» y «6511 · 401», con 90,0 %, 80,0 % y 60,0 %, y la fila Total en 24, «3,10» y «80,0 %».

**Base**: la ruta 28 con `competencias` (US-187 y US-189).
**Pantalla**: P10 «Competencias por nivel» (`#/competencias`), solo para la cuenta COORDINADOR con alcance CARRERA.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`):

1. **elegir una competencia deja su fila, con el título de una sola fila, y el contexto cuenta lo elegido** (Vitest), con «Refuerzo, G4 Trabajo colaborativo» en 73,3 %. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «La tabla de P10 ordena por porcentaje y colorea según el rango», con el corte en 84,0. La tabla salió con AD-443.)
2. **elegir un periodo deja solo lo medido en él: 2024-2 trae la 450002 con 9 de 15, que es 60,0 %** (Vitest). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Las barras de secciones ponen primero el periodo con más secciones aprobadas». Las barras por periodo salieron con AD-443.)

---

### US-184: Segmentadores de mosaico y de lista que se filtran entre sí (Priority: P1)

La coordinación acota P8, P9 y P10 con segmentadores como los de Power BI, y cada uno ofrece solo lo que dejan los demás.

**Why this priority**: sin segmentadores que se filtren entre sí, ninguna página responde las preguntas del tablero. Hoy solo existe el selector «Profesor».

**Independent Test**: Vitest elige la 701 en «SECCIÓN» de P8 con 2026-1 de la semilla y comprueba que «PROFESOR» muestra solo «Profesor Inventado Setecientos Uno».

**Base**: ninguna propia. Función pura sobre las filas de la ruta 28 (AD-242), con estado en memoria y nunca en `localStorage` ni en `sessionStorage`.
**Pantalla**: P8, P9 y P10.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`):

1. **un mosaico muestra solo los valores que dejan los demás, y el de profesor sale del riel cuando queda uno solo (AD-441)** (Vitest). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Un segmentador muestra solo los valores que dejan los demás».)
2. **lo elegido que deja de encajar sigue visible y deja el vacío una sola vez** (Vitest), con «No hay datos para lo elegido.» una vez en el lienzo y ninguna pieza (AD-446). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Lo elegido que deja de encajar sigue visible y deja los visuales sin datos», con el texto en cada gráfico.)
3. **Ctrl con clic suma un mosaico y un clic en el único elegido vuelve a todos, y la tarjeta sigue lo elegido** (Vitest). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Ctrl con clic suma un mosaico y un clic en el único elegido vuelve a todos».)
4. **una fila sin competencias es una entrada con competencia y nivel «(En blanco)»** (Vitest), con 5643 de IND-2026 sin competencias (D-60). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Un valor que falta se muestra (En blanco)».)

---

### US-185: Segmentador jerárquico de año y ciclo (Priority: P2)

La coordinación marca un año para elegir sus ciclos y desmarca un ciclo para dejar el otro.

**Why this priority**: acota los periodos como el tablero, pero P8 a P10 responden las preguntas principales con los segmentadores de US-184.

**Independent Test**: Vitest marca 2025 en «AÑO, CICLO» de P9 y encuentra elegidos 2025-1 y 2025-2.

**Base**: ninguna propia. Usa los periodos de `secciones` de la ruta 28.
**Pantalla**: P8, P9 y P10, con casillas `role="checkbox"` y `aria-checked`.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`):

1. **marcar un año elige sus ciclos y desmarcar un ciclo deja el otro** (Vitest), con el cuadrito del año en `mixed`. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Marcar un año elige sus ciclos y desmarcar un ciclo deja el otro», con la inicial en mayúscula, como la prueba del Front.)
2. **P8 nace con el periodo de la cabecera elegido** (Vitest).

---

### US-186: Segmentador de texto de competencia en P9 (Priority: P2)

> **Retirada el 2026-12-18, spec 026 (T805, J-209 y AD-449).** Ninguna vista de P9 trae el mosaico «Competencia», según la tabla «Qué ve cada cuenta» de `design-system/abet-ulima/pages/tableros.md` del Front, así que no queda segmentador de texto en el tablero. El texto de abajo es el vigente hasta esa fecha y se conserva como registro, y su escenario sale de `pantallas_del_tablero.feature`.

La coordinación escribe parte del código de una competencia y P9 suma solo las filas que la contienen.

**Why this priority**: es el único segmentador de texto del tablero y solo está en la página 2.

**Independent Test**: Vitest escribe «g3» en «Competencia» de P9 con la semilla de Ambiental en 2026-2, pulsa Enter y encuentra solo la fila de 6511-401 en el PI 3.1.

**Base**: ninguna propia. Usa `competencias` de cada fila (US-189).
**Pantalla**: P9.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`):

1. ~~**El texto filtra por la competencia que contiene lo escrito**~~ (Retirado el 2026-12-18 por la spec 026, J-209 y AD-449: ninguna vista de P9 trae el mosaico «Competencia», según la tabla «Qué ve cada cuenta» de `design-system/abet-ulima/pages/tableros.md` del Front. El Front retiró sus pruebas.)

---

### US-235: P8 dice el nombre y el SO de cada competencia (Priority: P1)

Como coordinación, quiero que P8 diga el nombre de cada competencia y el Student Outcome al que responde, para leer «G4 · Trabajo colaborativo» y, debajo, «SO 5» con su descripción, sin buscar la tabla de equivalencias.

**Why this priority**: Jefferson lo pide el 2026-12-10, porque el tablero de Stefanny muestra G4 y G8 sin decir qué son. Es una leyenda fuera del lienzo y no cambia lo que replica el .pbix.

**Independent Test**: en el clúster desechable, la fila de 6511-401 en el PI 3.1 trae `{"codigo": "G3", "estadio": "INICIAL", "nombre": "Comunicación efectiva", "so": [3]}` y la del PI 5.1 trae G4 con `"so": [5]`, y cada fila trae la descripción de su SO en la versión de catálogo de su carrera.

**Base**: `abet.competencia`, `abet.competencia_so`, `abet.so` y `abet.catalogo_vigencia`, sin migración. `abet_carga/resultados.py` (`filas_del_tablero()`), BR-RESULTADOS-17 y BR-RESULTADOS-22.
**Pantalla**: P8, con la leyenda debajo del lienzo.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/leyenda_de_competencias.feature`):

1. **Cada competencia de una fila trae su nombre y el SO al que aporta**, con G3 en el SO 3 y G4 en el SO 5.
2. **Una competencia que aporta a dos SO trae los dos en orden ascendente**, con G4 en [3, 5].
3. **Una competencia sin SO no sale en ninguna fila y ninguna lista de SO sale vacía**, con G2 asignada a 6511.
4. **Cada indicador trae la descripción del SO de su catálogo**, la del SO 3 y la del SO 5 de AMB-2026. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «Cada fila trae la descripción del SO de su catálogo», cuando `so_descripcion` viajaba en cada fila.)
5. **La descripción del SO es la de la versión de catálogo de la carrera de la carga**, la del SO 6 de IND-2026 y no la de AMB-2026.
6. **escribe una definición por competencia del segmentador, con su SO y su descripción** (Vitest). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «P8 muestra una leyenda con el nombre y el SO de cada competencia fuera del lienzo».)

---

### US-187: La ruta 28 entrega las filas del tablero (Priority: P1)

La coordinación recibe una fila por PI de cada carga publicada de su alcance, con los profesores de cada sección, y P8, P9 y P10 filtran y suman esas filas en el navegador. Absorbe C-181.

**Why this priority**: sin esta ruta las tres pantallas no tienen de dónde filtrar entre segmentadores. Reemplaza US-100 y US-102.

**Independent Test**: en el clúster desechable, `coordinador.quimica@example.invalid` recibe de `GET /api/tablero` las filas de la 701, 702 y 703 de 2026-1 y de 2025-1 y 2025-2, y ninguna de la 704, que no tiene carga.

**Base**: `abet.carga` (PUBLICADA), `abet.v_r17_por_pi`, `abet.seccion`, `abet.periodo`, `abet.asignatura`, `abet.carrera`, `acceso.docente_seccion`, `acceso.usuario_autorizado`, `periodos_visibles()` y la nueva `secciones_visibles_en_periodos()` de `app/permisos.py` (AD-250). Sin migración.
**Pantalla**: ninguna propia. P8, P9 y P10 la consumen.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature`):

1. **La coordinación recibe una fila por PI de cada carga publicada de su alcance**, con la 701 en [0, 0, 3, 2], 5 logrados, 5 calificados, nivel esperado 3, meta 80.0 y provisional.
2. **Los periodos anteriores entran en la misma respuesta**, con 2025-1, 2025-2 y 2026-1 en `secciones`.
3. **El profesor recibe solo sus secciones y sin sesión la ruta del tablero responde 401.** (Título enmendado el 2026-12-18 por la spec 026, US-343. Antes: «El profesor recibe 403 y sin sesión la ruta del tablero responde 401».)
4. **La respuesta del tablero trae solo las claves de su lista cerrada y no se guarda**, con `Cache-Control` en `no-store`.
5. **Una carrera mal formada recibe 422 y una fuera del alcance recibe listas vacías.**
6. **Más filas que el tope responden 413**, con el tope bajado a 2 filas en la prueba.

---

### US-188: Las cifras del tablero suman conteos con los redondeos de PostgreSQL (Priority: P1)

Las cifras que P8, P9 y P10 calculan en el navegador coinciden con las que PostgreSQL redondea para el R-17 y la ruta 20. Absorbe C-184.

**Why this priority**: AD-241 mueve la suma al Front y exige probar que no se aparta del redondeo de la base. Un promedio de 1,005 que sale como «1,00» desmiente al tablero que la coordinación compara.

**Independent Test**: Vitest calcula una sección con 199 estudiantes en el nivel 1 y 1 en el nivel 2, que suman 201 en 200, y su promedio es «1,01».

**Base**: `tests/tablero/vectores_redondeo.json` del Front, que el Back corre contra PostgreSQL con `ABET_FRONT_RAIZ`, y `abet.v_r17_por_pi`.
**Pantalla**: P8, P9 y P10.

**Acceptance Scenarios**:

1. **una sección con 13 de 16 sale con 81,3 %, la mitad hacia arriba, y no con 81,2 %** (Vitest, `pantallas_del_tablero.feature`). (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «El promedio se redondea a dos decimales con la mitad hacia arriba», con 199 estudiantes en el nivel 1 y 1 en el nivel 2 en «1,01». «Promedio Nota» salió de P8 (AD-443), y los vectores de promedio siguen en `tests/tablero/vectores_redondeo.json`.)
2. **el porcentaje sale de sumar logrados y calificados, no de promediar los porcentajes de las secciones** (Vitest, `pantallas_del_tablero.feature`), con 80,6 % para 25 de 31 en la tarjeta. (Título enmendado el 2026-12-18 por la spec 026, T805. Antes: «El porcentaje sale de sumar logrados y calificados», con la fila Total y el 81,3 % de la 705, que ahora es el escenario 1.)
3. **Los vectores de redondeo dan lo mismo en Vitest y en PostgreSQL** (pytest-bdd, `tablero_de_la_coordinacion.feature`).
4. **Las cifras de P8 coinciden con la ruta 20 y el porcentaje de cada sección con su R-17** (Playwright, `pantallas_del_tablero.feature`), con 80.0 en el PI 6.1. (Contenido enmendado el 2026-12-18 por la spec 026, T805. Antes: 3.07 y 80.0. El promedio salió de P8 y el humo se pone al día en T822.)

---

### US-189: Cada fila trae su competencia y su estadío (Priority: P2)

Cada fila de la ruta 28 trae las competencias de su SO con el estadío de la asignatura, para que los segmentadores «Nivel» y «Competencia» funcionen.

**Why this priority**: sin estos campos los dos segmentadores quedan vacíos, pero las tablas y los gráficos de P8 y P9 no dependen de ellos.

**Independent Test**: en el clúster desechable, la fila de 450002-413 de 2026-2 en el PI 5.1 trae `[{"codigo": "G4", "estadio": "REFUERZO"}]`.

**Base**: `abet.catalogo_vigencia`, `abet.plan_estudios`, `abet.asignatura_competencia`, `abet.competencia`, `abet.competencia_so`, `abet.so` y `abet.pi`, con la carrera de la carga.
**Pantalla**: ninguna propia. La consumen P8, P9 y P10.

**Acceptance Scenarios** (`specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature`):

1. **Una fila de Ambiental trae la competencia de su SO con el estadío de la asignatura**, con G4 en REFUERZO para 450002-413 y G3 en INICIAL para 6511-401.
2. **Una fila de Industrial trae la lista de competencias vacía.**

---

### Edge Cases

- *Retirado el 2026-12-09 con la ruta 23.* Una asignatura cuyo plan cambia de PI entre periodos trae en la ruta 23 un elemento por PI, y cada PI lista solo los periodos en que su plan lo mide.
- *Retirado el 2026-12-09 con las rutas 23 y 25.* Un periodo con plan y sin secciones visibles no aparece en la ruta 23 ni en la 25, igual que en la ruta 18.
- *Reemplazado el 2026-12-09 por FR-018, una sección sin carga PUBLICADA no trae fila.* Una sección sin carga PUBLICADA, porque no tiene carga o porque su carga quedó RECHAZADA, cuenta en `conteo_secciones.sin_dato` de su periodo y de cada celda a la que aporta, igual que en la ruta 20, y no suma mediciones.
- *Retirado el 2026-12-09 con la ruta 24.* Una asignatura con un estadío para una competencia y sin plan de un PI de un SO de esa competencia en el periodo no aporta secciones a esa celda, como 450002 en G8 y 5674 en G3 en 2026-2.
- *Retirado el 2026-12-09 con la ruta 24, la reemplaza FR-018.* Una sección cuyo plan mide PI de dos competencias aporta a las celdas de las dos, y cada celda suma solo las mediciones de sus PI, como la 401 de 6511 en G3 y en G4 de INICIAL.
- *Vigente el 2026-12-09 en las filas de la ruta 28.* Un alumno sin evidencia no cuenta en los calificados ni en el promedio de su periodo, y una medición sin evidencia no cuenta en los calificados de su celda.
- *Reemplazado el 2026-12-09 por US-189.* Toda medición de AMB-2026 tiene estadío, porque los 61 pares asignatura-SO de AMB-2026 tienen su competencia y su estadío. Una prueba afirma que la consulta de US-102 deja 0 mediciones sin estadío con las semillas de la demostración.
- *Reemplazado el 2026-12-09 por AD-247, `competencias` es una lista y cada fila se suma una vez.* Un SO con dos competencias en una versión futura hace que una medición sume a las dos filas, y ninguna pantalla suma filas de competencias distintas (AD-85).
- El periodo de verano (ciclo 0) desempata antes del ciclo 1 del mismo año en los órdenes por valor. Sigue vigente en los gráficos de P9 y P10.
- *Reemplazado el 2026-12-09 por FR-017, la ruta 28 acepta `carrera`.* Una cuenta COORDINADOR con varias carreras pide la carrera con el parámetro opcional `carrera` de las rutas 24 y 25. Sin el parámetro, cada ruta usa la primera en orden de código (propuesta).

Casos límite de la enmienda del 2026-12-09.

- Una sección sin profesor se nombra «(En blanco)» y una con dos profesores aparece en la tabla con sus dos nombres separados por coma y suma a cada uno en el gráfico de columnas, sin duplicar sus conteos en la tabla ni en las tarjetas.
- Una sección sin META_LOGRO en su conjunto de reglas queda sin color y dice «Sin meta definida», y nunca se dibuja como 0 ni como coral.
- Una sección cuyos PI traen niveles esperados distintos tiene porcentaje nulo y no cuenta como aprobada ni como no aprobada.
- Un rango de porcentajes de 0 en la tabla de P10 deja todas las filas en el tramo alto, como Power BI, y un porcentaje nulo queda sin color.
- Con un solo periodo, el área y las líneas dibujan solo sus marcadores.
- Un valor elegido en un segmentador que ya no encaja con los demás sigue visible y elegido, y los visuales dicen «No hay datos para lo elegido.».
- Una cuenta con alcance CURSO recibe las filas de las carreras de sus cursos con `carrera` en `null`, y una carrera fuera del alcance recibe `secciones` y `filas` vacías y `carreras` con las de su alcance, igual que una inexistente.
- Una carrera sin el mapeo de competencias trae `competencias` vacía en cada fila, y los segmentadores «Nivel» y «Competencia» ofrecen solo «(En blanco)».

## Requirements *(mandatory)*

- **FR-001** *Retirado el 2026-12-09, reemplazado por FR-017.* `GET /api/resumen-curso/evolucion?asignatura=CODIGO[&profesor=NOMBRE]` (propuesta) usa el guardián de coordinación de la ruta 20. Responde 401 sin sesión y 403 `SOLO_COORDINACION` al PROFESOR. Tras el guardián, una asignatura o un filtro mal formados dan 422 sin leer resultados.
- **FR-002** *Retirado el 2026-12-09, reemplazado por FR-019.* La ruta 23 recorre `periodos_visibles()` y toma las secciones de la asignatura que devuelve `secciones_visibles()` para cada periodo. FR-010 define cómo obtiene los profesores y filtra las secciones antes de llamar a `resultados.resumen_del_curso()`. Todas las lecturas comparten una transacción de solo lectura con aislamiento de lectura repetible (`READ ONLY`, `REPEATABLE READ`). Un periodo sin secciones coincidentes se omite. Fuera del alcance la ruta responde 200, con `indicadores` y `profesores` vacíos y el nombre de la asignatura en `null`.
- **FR-003** *Retirado el 2026-12-09, reemplazado por FR-018.* La ruta 23 devuelve `asignatura` (`codigo` y `nombre`), `profesores` e `indicadores`. Cada indicador trae `so`, `pi` y `periodos`, en orden de SO y PI. Cada periodo trae `periodo`, `nivel_esperado`, `meta_pct`, `provisional`, `curso`, `conteo_secciones` y `secciones`, como en la §16.2 del contrato. `curso` suma `desaprobados` y cada sección suma `profesores`. Los periodos van por porcentaje del curso descendente, con nulos al final y empate por año y ciclo ascendente. Las secciones van por porcentaje descendente, con nulos al final y empate por número ascendente.
- **FR-004** *Retirado el 2026-12-09, reemplazado por FR-017.* La ruta 24, `GET /api/resumen-carrera/competencias?periodo=AAAA-C[&carrera=CODIGO][&profesor=NOMBRE]` (propuesta), atiende solo a la cuenta COORDINADOR, toma la carrera de `alcance_de()` y responde 401, 403 `SOLO_COORDINACION` y 422 con `PERIODO_MAL_FORMADO` o con «La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas.» (propuesta, según `ck_carrera_codigo`) sin leer la base. Sin periodo usa PERIODO_VIGENTE. La ruta valida `profesor` como indica FR-010. Una cuenta con alcance CURSO, una carrera fuera de sus filas de alcance y una carrera sin mapeo reciben 200 con `competencias` y `profesores` vacíos.
- **FR-005** *Retirado el 2026-12-09, reemplazado por FR-018.* La consulta de la ruta 24 vive en `abet_carga/resultados.py` (AD-84). Las secciones de una celda (competencia, estadío y periodo) son las de `secciones_visibles()` cuya asignatura está en el plan de estudios de la versión vigente de la carrera en el periodo, tiene ese estadío para esa competencia en `abet.asignatura_competencia` de esa versión y tiene en el periodo un `plan_medicion` de la carrera con un PI de un SO de esa competencia según `abet.competencia_so`. Las secciones con carga PUBLICADA de la carrera suman a la celda sus mediciones de esos PI desde `abet.v_r17_por_pi`, unida por `carga_id` con `abet.carga`, `abet.plan_medicion` y `abet.pi` dentro de la versión del plan. Las demás, sin carga o con una carga RECHAZADA, cuentan en `conteo_secciones.sin_dato`, igual que en la ruta 20. FR-010 aplica el filtro sobre las secciones de cada celda antes de agregar. La consulta usa los permisos de lectura vigentes.
- **FR-006** *Retirado el 2026-12-09, reemplazado por FR-018.* La respuesta de la ruta 24 trae `periodo`, `carrera` (`codigo` y `nombre`), `profesores` y `competencias`. Las competencias van en el orden de las genéricas G1 a G8 y después las específicas E1 a E3, cada una con `codigo`, `nombre`, `so`, `pis` y `estadios`, donde `pis` son los PI del plan de medición que aportan a sus celdas en el periodo, en orden de código. Una competencia sin SO trae `so` en `null` y `estadios` vacío. Una con SO trae los tres estadios en el orden INICIAL, REFUERZO y LOGRADO.
  - Cada estadío trae `estadio`, `nivel_esperado`, `meta_pct`, `provisional`, `mediciones_por_nivel`, `logrados`, `desaprobados`, `calificados`, `sin_evidencia`, `pct_sobre_calificados`, `promedio_nivel`, `en_meta`, `conteo_secciones` (con `total`, `publicadas`, `en_meta`, `debajo_de_la_meta` y `sin_dato`, como la ruta 20), `pis` y `asignaturas`. Los elementos de `pis` traen `pi`, `logrados`, `calificados` y `pct_sobre_calificados`.
  - Cada elemento de `asignaturas` trae `codigo`, `nombre` y `secciones` en orden de código de asignatura. Cada sección trae `numero`, `estado`, `profesores`, `logrados`, `calificados`, `promedio_nivel`, `pct_sobre_calificados` y `en_meta`. El estado es PUBLICADA o SIN_CARGA, con las cinco cifras en `null` sin carga publicada. Las secciones de cada asignatura van por porcentaje descendente, con nulos al final y empate por número ascendente. La lista de claves es cerrada (propuesta).
- **FR-007** *Retirado el 2026-12-09, reemplazado por FR-021.* Cada celda suma mediciones de estudiante por PI de las cargas PUBLICADA y nunca promedia porcentajes. El porcentaje es la suma de logrados entre la suma de calificados con `ROUND(numeric, 1)`, el promedio es la suma de cada nivel por su conteo entre la suma de los conteos con `ROUND(numeric, 2)` y `en_meta` sale de `en_meta()` sobre el porcentaje redondeado. Una celda sin mediciones trae `calificados` 0 y el porcentaje, el promedio y `en_meta` en `null`, y una celda sin secciones trae además `conteo_secciones` en 0 y `asignaturas` vacío. Si las metas de sus cargas difieren, `meta_pct` y `en_meta` de la celda quedan en `null`.
- **FR-008** *Retirado el 2026-12-09, reemplazado por FR-018.* El estadío solo agrupa, y el nivel esperado de cada celda es el NIVEL_ESPERADO del conjunto de reglas de sus cargas (D-38).
- **FR-009** *Retirado el 2026-12-09, reemplazado por FR-017.* La ruta 25, `GET /api/resumen-carrera/competencias/evolucion?competencia=CODIGO[&carrera=CODIGO][&profesor=NOMBRE]` (propuesta), atiende solo a la cuenta COORDINADOR, responde 401 y 403 `SOLO_COORDINACION` como la ruta 24, toma la carrera de `alcance_de()` con el mismo parámetro opcional `carrera` y valida sin leer la base `competencia` con «La competencia no tiene la forma de una letra G o E seguida de su número.» (propuesta, según `ck_competencia_codigo`) y `carrera` con el mensaje de FR-004. Valida y aplica `profesor` como las rutas 23 y 24. Devuelve `carrera`, `profesores`, `competencia` (`codigo`, `nombre` y `so`) y `periodos`, con un elemento por periodo de `periodos_visibles()` en orden ascendente, y cada uno con `periodo` y los tres estadios de esa competencia con las claves de FR-006 salvo `asignaturas`. Una cuenta con alcance CURSO, una carrera fuera de sus filas de alcance y una carrera sin mapeo reciben 200 con `periodos` y `profesores` vacíos, igual que en la ruta 24.
- **FR-010** *Retirado el 2026-12-09, reemplazado por FR-020.* Las rutas 23, 24 y 25 obtienen los nombres de las cuentas asignadas en `acceso.docente_seccion` y `acceso.usuario_autorizado` solo para las secciones de su alcance. Siguen el criterio de equipos docentes de D10 del R-17 (J-67 y J-103), incluidas las cuentas de coordinación que dictan y las cuentas dadas de baja que conservan su asignación. Una sección sin nombre asignado trae `profesores` vacío. Las listas `profesores` reúnen nombres no vacíos, únicos y en orden alfabético. En la raíz ofrecen las opciones de las secciones de la consulta antes del filtro de profesor. La ruta 23 las toma del curso en sus periodos visibles, la 24 de sus celdas del periodo y la 25 de la competencia elegida en sus periodos visibles. La lista de cada sección muestra todos sus docentes. El parámetro opcional `profesor` coincide con el nombre exacto. Un nombre compartido selecciona todas sus coincidencias visibles. Una sección con varios docentes cuenta una sola vez. La ausencia del parámetro incluye todas las secciones. Un filtro que no cumple el formato de `ck_usuario_autorizado_nombre` o excede 120 caracteres da 422 sin leer resultados. El mensaje de validación y los registros de las rutas excluyen el valor del filtro. Un nombre válido sin coincidencia en el alcance devuelve los mismos agregados vacíos que uno inexistente.
  - Los nombres solo aparecen bajo las claves `profesores`. Las rutas excluyen correos, identificadores de cuenta, datos de estudiantes, `subida_por`, `nombre_archivo` y `sha256`. Entran a la lista de rutas con sesión de J-25 y a `tests/rutas_registradas.py`.
- **FR-011** *Retirado el 2026-12-09, reemplazado por FR-023 a FR-027.* P9 y P10 muestran «Profesor» con «Todos» y actualizan sus gráficos y tablas con las cifras del Back. Dibujan el área del promedio por periodo y barras de aprobados y desaprobados. P10 usa barras al 100 % para las mediciones y suma barras de secciones en la meta y debajo de la meta. `desaprobados` equivale a `calificados` menos `logrados` y excluye los registros sin evidencia. Vale `null` si `logrados` es nulo. El Back entrega los conteos y el Front los representa sin recalcular los indicadores.
  - El área ordena por promedio descendente, las barras de aprobados por su conteo descendente y las barras de secciones por el conteo en la meta descendente. Cada gráfico deja los valores nulos al final y desempata por año y ciclo ascendente. Un periodo con promedio nulo deja un hueco en el área. Sin calificados o sin nivel esperado definido, el periodo queda sin barra de alumnos o mediciones.
  - La tabla de P9 agrupa por periodo y la de P10 por la celda elegida. Ambas muestran sección, profesor, aprobados, promedio y porcentaje. P10 incluye la asignatura y ordena las filas de toda la celda en una sola tabla. El porcentaje va de mayor a menor, con nulos al final y empate por código de asignatura y número de sección.
  - El fondo del porcentaje usa una escala de coral a verde azulado entre el menor y el mayor porcentaje visible de cada tabla tras el filtro. Valores iguales reciben el mismo color y cuando el rango se reduce a un solo valor se usa un fondo neutro. Los nulos quedan sin color y la meta absoluta conserva su texto.
  - Los gráficos tienen valores y leyendas en texto, la tabla escribe todos los porcentajes y ningún estado depende solo del color. P9 rotula alumnos y P10 rotula mediciones. La franja «Cifras provisionales.» aparece si alguna cifra de la respuesta es provisional. J-114 propone gráficos vectoriales escalables (Scalable Vector Graphics, SVG) dibujados en el Front.
- **FR-012** La semilla de US-105 y la de US-106 corren en seco salvo con `-v aplicar=1`, son idempotentes, entran a `SEMILLAS` de `tests/semillas_inventadas.py` y dejan iguales las partes 1 a 6 de `huella_ambiental.sql` y las aserciones de `V1_12:246-264`.
- **FR-013** `generar_exports_desde_maestra.py` acepta varios `--pi` y escribe un export por sección con todos sus PI, con bytes fijos y salida fuera de todo repositorio. `ensayar_capacitacion.py` acepta un manifiesto con varios PI y corre el conciliador una vez por PI, y no comprueba el rango de códigos de la demostración, que es de `sembrar_demostracion.py` (FR-014).
- **FR-014** `db/herramientas/sembrar_demostracion.py` (propuesta) corre en orden respaldo, huella, comprobación del rango, semillas, ensayo por periodo y asignatura y consultas de control de `controles_neon.sql`, en seco sin `--aplicar`, con `--rama demo|develop|principal` y con `--confirmo-principal` exigido antes de conectarse para la principal.
  - Antes de conectarse lee los exports de todos los manifiestos y termina con 1 si alguno trae un código fuera de 99500000 a 99599999, con «Un export de la demostración trae códigos fuera del rango 99500000 a 99599999.» (propuesta), que nombra el periodo, la asignatura y la sección sin el código.
  - Ya conectada, comprueba el rango una sola vez, antes de la primera escritura y sobre todos los manifiestos juntos, y termina con 1 sin escribir, con «El rango de códigos de la demostración ya está en uso.» (propuesta), si `abet.estudiante` tiene un código del rango sin mediciones o con alguna medición de una carga cuyo archivo no tiene la huella SHA-256 de un export de los manifiestos. Si pasa, el informe lo dice una sola vez con «Rango de códigos de la demostración libre.» (propuesta), y ningún ensayo lo vuelve a comprobar.
  - Nunca carga 5643 en 2026-1, que develop ya tiene, y no escribe en 2026-1. En el clúster desechable esas cargas las hace `scripts/api_local.sh` con el ensayo (T025).
  - Se detiene sin escribir ante un periodo que escribe con cargas de secciones sin el prefijo SINTETICO_. Una asignatura que ya tiene en el periodo cargas de secciones SINTETICO_ que no son de la demostración se informa con «ASIGNATURA en PERIODO ya tiene cargas que no son de la demostración. Se omite su ensayo.» (propuesta) y su ensayo no corre, y un export cuya carga ya existe por su huella se informa como cargado y no se sube.
  - Se lanza desde el Windows con `en_windows.py`, y sus comandos y salidas esperadas quedan en `db/README.md`.
- **FR-015** Las cargas de la demostración quedan con `tipo_fuente` BLACKBOARD_EXPORT, y R17_HISTORICO sigue reservado para el lector de H34 (AD-98).
- **FR-016** *Retirado el 2026-12-09, reemplazado por FR-028.* La §17 del contrato del Front describe las rutas 23 a 25 con sus listas cerradas y ejemplos inventados. La tabla general las suma y conserva la ruta 19 como reservada. El registro de decisión de arquitectura (Architecture Decision Record, ADR) 011 enmienda ADR-010 y la §16.4 para el filtro y la tabla por profesor.
- **FR-017** `GET /api/tablero[?carrera=CODIGO]` (propuesta, ruta 28) atiende solo a la cuenta COORDINADOR con el guardián de la ruta 20. Responde 401 sin sesión, 403 `SOLO_COORDINACION` con «Esta página es de la Coordinación.» al PROFESOR y 422 con «La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas.» ante una `carrera` mal formada, sin leer la base. Con alcance CARRERA toma la `carrera` pedida si está en su alcance y, sin ella, la primera en orden de código. Una `carrera` fuera del alcance recibe 200 con `carrera` en `null`, `secciones` y `filas` vacías y `carreras` con las de su alcance, y no revela si existe. Con alcance CURSO entrega las filas de todas las carreras de sus cursos y `carrera` en `null`.
- **FR-018** La respuesta trae `carrera`, `carreras`, `secciones` y `filas`. Cada fila corresponde a una carga PUBLICADA y a un PI de `abet.v_r17_por_pi`, con la clave (periodo, carrera de la carga, sección, SO, PI), y nombra su sección por su posición en `secciones` (AD-247 y AD-249). Cada sección trae `periodo`, `asignatura`, `asignatura_nombre`, `numero` y `profesores`, la lista ordenada de nombres asignados, vacía si nadie dicta la sección. Cada fila trae `estudiantes_por_nivel`, `logrados`, `calificados`, `sin_evidencia`, `nivel_esperado`, `meta_pct`, `provisional` y `competencias`, la lista de `codigo` y `estadio` de las competencias de su SO en la carrera de la carga, vacía si la carrera no tiene el mapeo (D-60). Una sección sin carga PUBLICADA no trae fila. Más de 10 000 filas responden 413 con «El tablero supera el tamaño que el servidor puede entregar.» (propuesta).
- **FR-019** Las secciones salen de `secciones_visibles_en_periodos()` de `app/permisos.py`, que reúsa la consulta de alcance de `secciones_visibles()` sin filtro de periodo, y los periodos de `periodos_visibles()` (AD-250). Una sola consulta de filas y todas las lecturas comparten una transacción de solo lectura con aislamiento de lectura repetible (`READ ONLY`, `REPEATABLE READ`).
- **FR-020** Los nombres de docentes salen de `acceso.docente_seccion` y `acceso.usuario_autorizado` solo para las secciones del alcance, con el criterio de equipos docentes de D10 del R-17 (J-67 y J-103), y aparecen solo bajo las claves `profesores`. La lista de claves es cerrada y excluye correos, identificadores de cuenta, códigos y nombres de estudiantes, `seccion_id`, `carga_id`, `subida_por`, `nombre_archivo` y `sha256`. La respuesta lleva `Cache-Control: no-store` y cada consulta que responde 200 deja una línea WARNING `evento=consulta_tablero`, como `evento=descarga_r18` de la spec 016, con `usuario_id`, carrera y número de filas, sin nombres ni correos (AD-251). La ruta entra a la lista de rutas con sesión de J-25 y a `tests/rutas_registradas.py`.
- **FR-021** El Front suma las filas con enteros y la mitad hacia arriba, como `ROUND(numeric)` de PostgreSQL con conteos no negativos (AD-241). El promedio va en centésimos enteros, el porcentaje en décimos, el porcentaje de secciones en centésimos y `enMeta` compara décimos. El porcentaje y los logrados son nulos si las filas traen niveles esperados distintos o algún logrado nulo, la meta es nula si las metas difieren, y una medida sin datos nunca se dibuja como 0. Los vectores de `tests/tablero/vectores_redondeo.json` del Front corren en Vitest y, desde el Back con `ABET_FRONT_RAIZ`, contra PostgreSQL.
- **FR-022** Una sección suma sus filas visibles y está aprobada si su porcentaje, en décimos, llega a su meta. Su porcentaje es nulo si sus PI traen niveles esperados distintos o algún logrado nulo, y su meta es nula si difieren, y entonces no cuenta como aprobada ni como no aprobada. «% Profesores Aprobados» divide las secciones aprobadas entre las secciones con veredicto (AD-248).
- **FR-023** Los segmentadores son una función pura sobre las filas en memoria, con filtrado cruzado entre ellos (AD-242). Hay de mosaico y de lista (un clic elige solo ese valor, un clic en el único elegido vuelve a todos y Ctrl con clic suma), jerárquico de año y ciclo y de texto, que filtra por «contiene» sin distinguir mayúsculas al pulsar Enter. Un valor elegido que deja de encajar sigue visible y deja los visuales con «No hay datos para lo elegido.». Un valor que falta se ofrece como «(En blanco)». El estado vive en memoria y nunca en `localStorage` ni en `sessionStorage`, y un clic en un visual no filtra los demás (AD-252).
- **FR-024** P8 dibuja los visuales de «Resumen Curso» de la sección «Equivalencias con el tablero», con las cifras de FR-021 y FR-022. La tabla ordena por profesor descendente y colorea el porcentaje con `enMeta` de la sección, sin color y con «Sin meta definida» si es nulo, y cada color lleva su texto «En la meta» o «Debajo de la meta». Una sección sin profesor se nombra «(En blanco)» y una con dos suma a cada uno de ellos en el gráfico de columnas. El título, la franja «Cifras provisionales.» y el botón del R-18 quedan sobre el lienzo (AD-244).
- **FR-025** P9 dibuja el gráfico de área del promedio y el de líneas de aprobados y desaprobados, con los periodos ordenados por su primera medida de mayor a menor y el desempate por año y ciclo. No trae tabla de secciones ni barras.
- **FR-026** P10 dibuja el área, las barras de secciones aprobadas y no aprobadas, la barra al 100 % y la tabla de secciones con su fila Total. La tabla ordena por porcentaje descendente y colorea con el corte del mínimo más el 80 % de la diferencia, con todas las filas en el tramo alto si el rango es 0, sin color si el porcentaje es nulo, y escribe el veredicto de la meta aparte (AD-244). Solo la cuenta COORDINADOR con alcance CARRERA la ve.
- **FR-027** P8, P9 y P10 usan todo el ancho del contenedor, que desde la enmienda del 2026-12-10 mide hasta 1920 px en todas las pantallas, con las demás en una columna de `max-w-3xl` alineada a la izquierda, centrada desde el cambio del 2026-12-10 de la spec 021 (J-162). Desde 1180 px de ancho el lienzo es una caja 16:9 con cada visual en porcentajes de su caja del `.pbix`, y por debajo es una columna, sin escalar el texto, que se fija en píxeles y no baja de 12 px (AD-243). Los colores son los tokens `tablero-*` con sus pares probados en `estilos.ts`, y la serie dos conserva su relleno #D2B04C con un borde de 1 px #8C6D1F. Los títulos son los de Power BI en español y el formato de cada medida sigue la tabla de la sección 5 de `tableros.md` (AD-246). Cada gráfico es un `svg` con `role="img"` y una tabla `sr-only` con sus cifras, ningún estado depende solo del color y nada se anima. Con un solo periodo, el área y las líneas dibujan solo sus marcadores. J-114 sigue vigente, con SVG dibujado en el Front sin dependencias nuevas.
- **Cambio del 2026-12-17 (spec 026).** FR-024, FR-025 y FR-026 dejan de regir P8, P9 y P10, que arman las piezas de la vista de cada cuenta según `specs/026-tablero-por-rol/spec.md` (FR-313 a FR-322) y BR-RESULTADOS-23 a 25. FR-021, FR-022, FR-023 y FR-027 siguen, salvo el promedio y el porcentaje de secciones de FR-021, que salen con sus medidas (AD-443 de la spec 026).
- **FR-028** La §17 del contrato del Front describe la ruta 28 con su lista cerrada y un ejemplo inventado, y su sección 17.3 describe cómo suma el Front. ADR-011 registra la decisión y reemplaza los diseños `p9-evolucion.md` y `p10-competencias.md` por `tableros.md`. Las rutas 23 a 25, `profesor_valido()` y sus pruebas se retiran antes de publicarse, `profesores_por_seccion()` de `app/evolucion.py` se conserva, y las rutas 20 y 21 siguen publicadas (AD-245).
- **FR-109** Cambio del 2026-12-10 (US-235, AD-306). Cada elemento de `competencias` de una fila de la ruta 28 trae `codigo`, `estadio`, `nombre` (`abet.competencia.nombre`) y `so`, la lista de enteros de todos los SO de `abet.competencia_so` de esa competencia en la misma versión de catálogo, ascendentes y `[]` si no hubiera ninguno. Cada fila trae `so_descripcion`, la `abet.so.descripcion` del SO de la fila en la versión de catálogo vigente de la carrera de su carga. La lista cerrada de la fila pasa a 13 claves y la de la competencia a 4 (BR-RESULTADOS-22). Cambio del 2026-12-18 (spec 026, T805 y AD-447). La fila deja de traer `so_descripcion`, que viaja solo en `indicadores[]`, y su lista cerrada pasa de 14 a 13 claves con `seccion` e `indicador`.
- **FR-130** Cambio del 2026-12-10 (US-235, J-159). P8 muestra debajo del lienzo una leyenda de competencias con el código, el nombre y los SO de cada competencia que traen sus filas, sin cambiar ninguna tarjeta, gráfico ni tabla del lienzo, que sigue idéntico al .pbix (FR-024).

## Success Criteria *(mandatory)*

- **SC-001** Los escenarios de los tres `.feature` vigentes (`tablero_de_la_coordinacion`, `pantallas_del_tablero` y `datos_de_demostracion`) tienen su prueba en pytest-bdd, en Vitest o en Playwright, y pasan.
- **SC-002** En el clúster desechable de `scripts/api_local.sh` con las semillas y las cargas de la demostración, el humo con Playwright ve en P8 «Promedio Nota» en «3,07» y «% Profesores Aprobados» en «66,67 %», en P9 el área con 2026-1 (3,07), 2025-2 (2,75) y 2025-1 (2,70) y en P10 la tabla de G4 en 2026-2 con 90,0 %, 80,0 % y 60,0 % en ese orden. En las tres comprueba un segmentador, el orden de las tablas y los gráficos, y guarda capturas fuera de todo repositorio para compararlas lado a lado con las del tablero.
- **SC-003** En la vista previa que apunta a la rama `demo-011`, P9 de 5643 muestra 2025-1 y 2025-2 con las cifras del oráculo (2,70 y 2,75) y P10 de Ambiental muestra G4 en 2024-2 con 60,0 %. Las filas de 2026-2 se comprueban en el clúster desechable (SC-002), y en `demo-011` solo si develop no tiene cargas de 450002, 6511 ni 5674 en 2026-2. Si las tiene, la siembra las informa y omite su ensayo, y SC-003 no compara esas filas. La fila de 2026-1 de P9 muestra los datos reales de develop (D-10), que el humo no afirma ni captura.
- **SC-004** Las listas cerradas permiten nombres de docentes solo en la ruta 28 y en P8, P9 y P10, dentro del alcance de coordinación. Los escenarios y el barrido de privacidad de la spec 008 comprueban la ausencia de datos de estudiantes, correos y datos de cuenta.
- **SC-005** Develop y la rama principal de Neon quedan sin filas de la demostración, como muestra la huella de develop antes y después de la siembra.
- **SC-006** Cada promedio y cada porcentaje de los vectores de `tests/tablero/vectores_redondeo.json` del Front coincide con el que calcula PostgreSQL con `ROUND(numeric)`, y las cifras de P8 coinciden con la ruta 20 y con el R-17 (US-188).

## Decisiones abiertas

De la carrera, de la Oficina de Calidad, de Claudia León y de Stefanny (D). Mientras no se decidan, el sistema aplica el valor provisional.

| ID | Decisión | Valor provisional | Quién decide |
| --- | --- | --- | --- |
| D-59 | Si la «evolución histórica» de P9 cubre lo que pide Claudia León | Curso y secciones por periodo con filtro de profesor, según D-57 para la 011 | Claudia León y la coordinación de la carrera |
| D-32 | Cómo se resume un PI medido en varias secciones y un SO a partir de sus PI (D-32 de la spec 004, H06 y P14) y, en esta spec, una competencia medida por varios PI y asignaturas | Suma de mediciones de estudiante por PI en cada celda, rotulada «mediciones», con la franja provisional | Coordinación de Ambiental y Oficina de Calidad |
| D-38 | Si cada estadío tiene su propio nivel esperado | Un solo NIVEL_ESPERADO por conjunto de reglas, y el estadío solo agrupa | Coordinación de Ambiental |
| D-50 | Rúbricas por nivel de los PI de Industrial (spec 008) | IND-2026 en BORRADOR sin filas en `abet.rubrica_nivel` hasta la «Plantilla Base - Final» de Industrial, como en la spec 008 | Stefanny Montaño |
| D-56 | Fórmulas DAX de «Alumnos Aprobados», «Alumnos Desaprobados», «Secciones No Aprobadas» y «Promedio Nota» | Cerrada el 2026-11-25 en la spec 009, porque las medidas del tablero coinciden con el valor provisional, sobre los calificados (rama `docs/009-cierre-d56`) | Stefanny Montaño |
| D-60 | La «Base cursos - Nivel» de Industrial, con las competencias y el estadío de cada asignatura de IND-2026 | P10 muestra solo Ambiental, y P10 de Industrial dice con texto que la carrera aún no tiene el mapeo | Coordinación de Industrial |

D-57 se enmienda para la spec 011 por decisión de Jefferson del 2026-12-07 a las 13:13 (Lima). La coordinación sí ve vistas por profesor en P9 y P10. La decisión general sigue con su valor provisional fuera de estas dos pantallas. El 2026-12-09 la enmienda alcanza también a P8 y a la ruta 28.

De Jefferson (J).

| ID | Decisión | Valor provisional |
| --- | --- | --- |
| J-72 | Dónde vive la demostración en Neon y cómo se ve | Una rama `demo-011` creada desde develop, sembrada desde el Windows con respaldo previo y corrida en seco. La siembra excluye 5643 en 2026-1, que develop ya tiene, y `demo-011` hereda los datos reales de 2026-1 que D-10 autoriza en Neon, que las cuentas inventadas de la vista previa ya ven hoy en develop y que ninguna captura ni humo de Playwright registra (preflight de la spec 008). Las celdas de 2026-2 del oráculo valen en `demo-011` solo si develop no tiene cargas de esas asignaturas en 2026-2 (SC-003). La vista previa de una rama de git propia del Back y del Front apunta a ella con variables de vista previa limitadas a esa rama, que pone Jefferson, y el retiro es borrar la rama. La alternativa de la lente de necesidad es develop solo en los periodos sin cargas reales |
| J-73 | Ruta 23 y P9 propias en lugar de un modo de varios periodos en la ruta 20 o una pestaña en P8 | Ruta 23 y P9, enlazada desde el menú, P7 y P8. Reemplazada el 2026-12-09 por la ruta 28 y por P9 como réplica del tablero (AD-240) |
| J-74 | Consulta de las competencias en `resultados.py` o vista R__ nueva | Consulta en `resultados.py`, y una vista nace solo si Power BI la pide, con su decisión |
| J-75 | Ficciones del catálogo de la demostración | IND-2026 en 2025-1 y 2025-2 y AMB-2026 en el periodo nuevo 2024-2, solo en la rama de la demostración y en el clúster desechable, declaradas en cada semilla |
| J-76 | Construir P9 y P10 con D-32 y D-59 abiertas, con D-56 ya cerrada en la spec 009 | Sí, con la franja provisional, como J-60 de la spec 009 |
| J-77 | Cuándo se construye | Después de construir la spec 010 y fuera de la ventana congelada de la capacitación (J-56), con unas 74,5 h con el contrato, el humo, la carga en Neon y el cierre |
| J-114 | Técnica de los gráficos de área y barras de P9 y P10 | SVG dibujado en el Front sin dependencias nuevas. Una biblioteca queda como alternativa si la revisión muestra una necesidad que el SVG no cubre |
| J-130 | Con qué se colorea el porcentaje de la tabla de P8 | La meta del R-17 de cada sección (`enMeta`), sin color si es nula, en lugar de los cortes fijos 0,79 y 0,8 del tablero, que dejan sin color lo que está entre los dos |
| J-131 | Si un clic en una columna, una tajada o una fila filtra los demás visuales, como en Power BI | No filtra. Los segmentadores son la única forma de filtrar, y la diferencia se informa a Jefferson |
| J-132 | Número de versión de la enmienda | 0.8.0, después de la 0.7.0 de la spec 018, sin tocar main antes de que esa se publique |
| J-159 | Leyenda de competencias de P8 | Debajo del lienzo, con el nombre y los SO de la ruta 28, sin tocar el lienzo | Jefferson |
| J-163 | Qué filas traen una competencia sin SO, como G2 | Ninguna, como BR-RESULTADOS-17: la leyenda dice solo las competencias que aportan a un SO medido. Cambiarlo exige una decisión sobre el filtro | Jefferson |

## Fuera de alcance

- Pasar de un periodo de P9 al resumen de ese periodo en P8 (C-08), porque el selector de la cabecera ya abre P8 en cualquier periodo.
- La conciliación de varios periodos en una sola corrida (C-35), porque el ensayo corre el conciliador por periodo.
- Un guion de retiro que borre filas en develop (C-49), porque el retiro es borrar la rama de la demostración.
- El umbral de celda pequeña (C-66), que pediría una decisión de la carrera para las rutas 20 y 28 a la vez.
- El aviso de datos de demostración (C-67). Si hiciera falta, la alternativa del crítico es un aviso por entorno en la vista previa, sin tocar el contrato.
- Las vistas por profesor fuera de P8, P9 y P10.
- El filtro de los demás visuales por el clic en uno (J-131).
- El lector de los R-17 de periodos anteriores (H34) y la conciliación con datos reales de periodos anteriores, que esperan esos R-17.
- El mapeo de competencias y estadíos de Industrial, hasta D-60, y sus rúbricas por nivel, hasta D-50 de la spec 008.
- Ningún valor de las filas del tablero entra a git, ni como oráculo ni como ejemplo (C-69 como restricción), y la igualdad con el tablero se prueba fuera del repositorio, como en el cierre de D-56 de la spec 009.
