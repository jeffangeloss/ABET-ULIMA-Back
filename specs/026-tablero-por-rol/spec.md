# Feature Specification: Tablero por rol

**Feature Branch**: `docs/026-tablero-por-rol` del Back (spec) y del Front (contrato, ADR-015 y diseño), con la implementación en `feat/026-tablero-por-rol` de los dos repos después de la aprobación, con el mismo nombre de rama porque la CI del Back clona la rama del Front que se llama igual (AD-447)
**Created**: 2026-12-17
**Status**: Aprobada el 2026-12-18 con la fusión del [PR #186](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/186) hacia `develop`.
**Enmienda**: 2026-12-24 (ABET-15). La coordinación con más de un curso en la respuesta de la ruta 28 elige el curso en P8 y en P9, como la de la carrera (US-399, FR-388 a FR-390, SC-187 y AD-510 a AD-512). La enmienda suma solo esa regla y sus escenarios, y no cambia código del Back. El 2026-12-24 se cierra su registro: el escenario 19 y la precisión del curso ajeno con una carrera elegida (AD-512), y quedan decididos el mosaico con una sola opción (AD-510) y P9 sin el botón del R-18.
**Input**: Jefferson, el 2026-12-17, sobre el prototipo `prototipos_tablero/por_rol/` y su análisis `notas/analisis.md`. Primero, «Dale ese permiso al profesor, pero solamente sobre su seccion, otro tipo de graficos deberia ser para los que son coordinadores de curso y coordinadores de la carrera». Después, «lo prefiero asi» sobre un curso con un solo profesor que se ve como curso, y «me gusta, aplicalo» sobre la vista de la carrera. Al final, «antes de publicar, asegurate de que un agente con solo verlo lo pueda entender, que no tenga errores o ruido visual generado que no se vea muy saturado, conserva solo mencionar y decir lo preciso. Tambien evita la redundancia, que algun u otro grafico diga lo mismo», y «escribe la especificación del tablero».

## Épica

> **EP-26. Tablero por rol (propuesta).** P8, P9 y P10 replican hoy el tablero de Power BI de Stefanny para la coordinación (BR-RESULTADOS-15 y BR-RESULTADOS-19, «IDÉNTICO» del 2026-12-09), y el profesor recibe 403 (`app/rutas/tablero.py:62`). Esta épica da a cada cuenta solo lo que le corresponde. El profesor ve sus secciones, la coordinación del curso compara a sus profesores, un curso con un solo profesor se ve como curso y la coordinación de la carrera compara cursos, SO y competencias. Cada pantalla conserva el aspecto de Stefanny (fondo crema, verde azulado, menta, salmón, Verdana y mosaicos a la izquierda) y dice cada cifra una sola vez, con el título que da la conclusión, como el prototipo que pasó tres jueces a ciegas el 2026-12-17.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid`, códigos de asignatura de seis cifras que empiezan en 999 y códigos de estudiante de 99000000 a 99999999. Los escenarios del Back usan los mundos de la spec 011 (`tests/aceptacion/pasos/escenarios_011.py`) y de `tests/cargas_de_prueba.py`, con un profesor nuevo que dicta dos secciones en 2026-1, comparte una de ellas y dicta otra en 2025-1. Las cifras de los escenarios del Front salen de las filas inventadas de `tests/tablero/` y no de una cuenta real.

Prefijos e identificadores. La épica continúa la numeración (EP-26). Las historias son US-343 a US-361, porque `develop` llega a US-342. Las decisiones de Jefferson siguen desde J-209 y las del líder desde AD-436. Los requisitos son FR-308 en adelante y los criterios de éxito SC-162 en adelante. Las reglas nuevas son BR-RESULTADOS-23 en adelante. Las tareas empiezan en T770, porque la entrega 2 de la spec 025 reserva T720 a T759. La enmienda del 2026-12-24 (ABET-15) toma los números siguientes a los que ya usa la spec 028, que llega a US-398, FR-387, SC-186, AD-509 y T995, y sus tareas van de T996 a T1001.

Siglas y términos. Las de las specs 001 a 025 valen aquí. Un indicador es un PI (performance indicator). Una calificación es el nivel de un alumno en un PI, así que una cifra que suma varios PI cuenta calificaciones y no alumnos (cada alumno cuenta una vez por indicador). Cambio del 2026-12-18 (T821, segundo juez a ciegas, G1). Con varios cursos un mismo alumno también cuenta una vez por curso, así que una cifra cuenta alumnos solo con un PI y un curso (asignatura) en toda la vista, y calificaciones en cualquier otro caso. Cambio del 2026-12-18 (T821, segundo juez a ciegas, K2). La vista cuenta solo las filas con calificados mayor que 0, o todas si ninguna los tiene, así que una fila vacía de otro curso o de otro PI no cambia la unidad. Cambio del 2026-12-18 (T821, segundo juez a ciegas, K3). Los gráficos pequeños de P9 son la excepción, porque cada gráfico es de un solo curso o de un solo profesor. Cada uno decide la unidad de su subtítulo por su propio curso o profesor con datos, y no por toda la vista. La meta es el 80 % de calificaciones con el nivel esperado o más, con la regla del R-17 (BR-RESULTADOS-06). La distancia a la meta es la meta menos el porcentaje, en puntos y en décimos. Una vista es lo que el tablero muestra a un tipo de cuenta (profesor, coordinación del curso o coordinación de la carrera). Una pieza es un gráfico o una tarjeta del lienzo con su título.

Los escenarios viven en `specs/026-tablero-por-rol/aceptacion/`, en español (`# language: es`), un archivo por historia. El humo con Playwright es la tarea T820. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `app/rutas/tablero.py` (ruta 28) | El guardián pasa a `permisos.puede_ver_tablero()`, que deja pasar a una cuenta activa PROFESOR o COORDINADOR. Para el PROFESOR, `secciones[].profesores` va vacía. La respuesta suma `indicadores[]` y cada fila su `indicador`. El tope pasa de 10 000 filas a 4,0 MB del cuerpo serializado | El alcance de `_ALCANCE` (`app/permisos.py:85-91`), la forma compacta, la transacción de solo lectura, el 422, la cabecera `no-store` y la línea `evento=consulta_tablero` |
| `app/permisos.py` | Una función `puede_ver_tablero()` | `puede_ver_avance()` y las rutas 17, 19, 20, 21, 22 y 29 que la usan (AD-436) |
| `abet_carga/resultados.py` | Las descripciones de SO y PI una sola vez por indicador | `alumnos_para_la_meta()` y BR-RESULTADOS-20 |
| Base | Nada. Las descripciones ya están en `abet.so` y `abet.pi` (V1_03 y V1_12) | Tablas, vistas, permisos y migraciones |
| Front | P8, P9 y P10 dejan de replicar el `.pbix` y arman sus piezas por vista, con tres componentes en SVG propio. El menú del profesor suma «Resumen de mis secciones» e «Histórico de mis secciones», y P10 pasa a «Competencias por nivel del curso en el plan». Salen las medidas Promedio Nota, % Profesores Aprobados y Alumnos Aprobados y Desaprobados | Las direcciones `#/resumen`, `#/historico` y `#/competencias`, la lectura única de la ruta 28, la suma en el navegador, los tokens `tablero-` que quedan, la entrada al R-18 y la franja provisional sobre el lienzo |
| Mosaico CURSO de P8 y P9 (enmienda del 2026-12-24, ABET-15) | La coordinación con alcance de curso ve el mosaico CURSO, primero en el riel, cuando la respuesta de la ruta 28 trae más de un curso (US-399) | La ruta 28, sus permisos, la forma de la respuesta, `vistaDelTablero()` y los rótulos. Con un solo curso, las pantallas de hoy |
| P1 a P7 y P11 a P13 | Nada | Todo |

## Clarifications

### Session 2026-12-17

- Q: ¿El profesor usa otra ruta? → A: No. Usa la ruta 28 con su alcance de secciones, que `_ALCANCE` ya calcula con la rama PROFESOR de `app/permisos.py:85-86`, también para todos sus periodos (`:109-110`). Solo cambia el guardián de `app/rutas/tablero.py:62`, con una función propia, porque `puede_ver_avance()` abre además las rutas 17, 19 a 22 y 29 (AD-436).
- Q: ¿El profesor ve el nombre de quien comparte su sección? → A: No. Para el PROFESOR, `secciones[].profesores` llega vacía, porque su vista no nombra profesores y BR-RESULTADOS-18 exceptúa solo a la coordinación (AD-437).
- Q: ¿Qué es «un solo profesor»? → A: Un solo nombre en las secciones del curso y del periodo que dejan los filtros, aunque dicte varias secciones. Una sección sin profesor forma el grupo «Sin profesor asignado» y cuenta como uno más, y la identidad es el nombre, como en `app/evolucion.py:10-15` (AD-441).
- Q: ¿De dónde sale «faltan N alumnos»? → A: De la regla de BR-RESULTADOS-20 aplicada a los logrados y calificados sumados de las filas filtradas de ese PI, con un vector compartido que el Back corre contra `alumnos_para_la_meta()` (AD-442). Un techo ingenuo da otra cifra, porque 1599 de 2000 es 79,95 %, que se escribe 80,0 % y llega a la meta.
- Q: ¿Qué pasa con la leyenda «Competencias y Student Outcomes» de P8? → A: Queda debajo del lienzo solo en las pantallas de la coordinación de la carrera que ofrecen el mosaico «Competencia», mientras Jefferson no diga otra cosa (J-209).
- Q: ¿La coordinación del curso puede ver a sus profesores de más lejos a más cerca de la meta? → A: Sí, como el prototipo aprobado, lo que enmienda para P8 el orden sin resultado de BR-RESULTADOS-10 y J-28. Queda como J-210 con ese valor provisional, porque J-28 fue de Jefferson.
- Q: ¿Entra P10? → A: Sí, solo para la coordinación de la carrera, con una pieza de barras (US-354).

### Session 2026-12-18 (juez a ciegas, T821)

- Q: ¿El menú de la coordinación de la carrera dice lo mismo que el título de su pantalla? → A: Sí, desde el cambio del 2026-12-18 (juez a ciegas T821, F10). Su menú dice «Resumen de la carrera» e «Histórico por curso», que son los títulos de la carrera sin curso elegido, y la coordinación del curso conserva «Resumen del curso» e «Histórico por profesor». El título mientras la pantalla carga o falla sigue lo que sabe al montarse, y una vez cargada lo fijan las filas (AD-453).
- Q: ¿Qué escribe el histórico cuando hay un solo periodo? → A: Cambio del 2026-12-18 (T821, F7). «Solo hay resultados de un periodo. Hacen falta dos para ver la evolución.» y, solo si el filtro de año y ciclo está activo y quitarlo deja más de un periodo, «Solo hay resultados de un periodo con el filtro de año y ciclo. Quítelo para ver la evolución.». Antes aconsejaba quitar el filtro aunque no hubiera ninguno (R26-016).
- Q: ¿Qué orden dice el subtítulo de las barras y qué cuenta repite la tarjeta? → A: Cambio del 2026-12-18 (T821, F9 y F11). El subtítulo dice «De menor a mayor porcentaje», porque las filas suben por porcentaje (AD-444), y la tarjeta no escribe su línea «todos llegaron» de N unidades cuando otra pieza de secciones, cursos o profesores dice «todos llegaron» con M elementos y M es mayor o igual que N, y la escribe cuando M es menor que N (R26-010 y R26-011, regla con datos de la ronda de S1).
- Q: ¿Qué cambia en la lectura sin cambiar ningún dato? → A: Cambio del 2026-12-18 (T821, F3, F4, F6, F8 y F12 a F14). Los gráficos pequeños del histórico miden lo mismo de ancho y de alto, sean pares o impares. La línea de contexto de la carrera sin curso no dice «en este periodo». Los rótulos del mosaico y de la casilla del riel se parten en hasta dos líneas. P10 usa «combinaciones» y «la más lejana de la meta» sin repetir el nombre largo, y «Ninguna combinación» concuerda en femenino. Un solo profesor o curso con más de un periodo se nombra «El único …». La tabla oculta de la tarjeta dice «Distancia a la meta».

### Session 2026-12-18 (segundo juez a ciegas, T821)

- Q: ¿Cuándo una cifra de la tarjeta cuenta alumnos y cuándo calificaciones? → A: Cambio del 2026-12-18 (T821, G1). Cuenta alumnos solo con un PI y un curso (asignatura) en toda la vista. En cualquier otro caso cuenta calificaciones, porque con varios PI o varios cursos un mismo alumno cuenta una vez por indicador, una vez por curso o una vez por curso e indicador, y el denominador lo dice con «…, cada alumno cuenta una vez por indicador», «…, cada alumno cuenta una vez por curso» o «…, cada alumno cuenta una vez por curso e indicador». La misma regla rige el título de la tarjeta, el subtítulo de P10 y el de P9, y la cola «, N alumnos más con nivel 3 o 4» de la distancia solo se escribe con un PI y un curso (R26-005 a R26-007, R26-019, R26-037, R26-044, R26-046 y R26-062). Antes bastaba un solo PI, y la tarjeta decía «alumnos» aunque la vista juntara varios cursos (AD-455).
- Q: ¿Qué dice la fila de un indicador bajo la meta sobre los alumnos que faltan? → A: Cambio del 2026-12-18 (T821, G2). Dice «falta 1 alumno con nivel 3 o 4» o «faltan N alumnos con nivel 3 o 4», con el nivel en cada fila, y el subtítulo de la pieza queda en «De menor a mayor porcentaje», sin explicar qué cuenta «faltan» (R26-033 y R26-013). Antes la fila decía «faltan N alumnos» y el subtítulo explicaba el nivel.
- Q: ¿Qué dicen los títulos de cuenta cuando alguna fila no tiene datos? → A: Cambio del 2026-12-18 (T821, G3). Las piezas por curso, por profesor y sección y por nivel y competencia agregan «con datos» al sujeto, como en «Los 3 cursos con datos llegaron a la meta» o «Las 4 combinaciones con datos empatan», porque la pieza dibuja más filas que las contadas. Sin filas vacías no cambian. El título de P10 nombra «la combinación más lejana de la meta» con el sustantivo corto (R26-041 y R26-042).
- Q: ¿Dónde va un profesor o un curso con un solo periodo, o sin datos, en los gráficos pequeños? → A: Cambio del 2026-12-18 (T821, G4). En una fila compacta de una línea debajo de la grilla, que dice «{nombre} solo tiene datos en {p}, con {pct}.» con un Status badge «En la meta» o «Debajo de la meta», o «{nombre} · Sin datos» sin Status badge. Con ningún gráfico, la pieza son solo esas filas. Antes cada uno ocupaba una caja de la grilla del alto de un gráfico, con una frase que pedía más de un periodo (R26-018 y R26-055). Cambio del 2026-12-18 (T821, segundo juez a ciegas, K5). El estado de la fila va con el punto de la leyenda de P9 y las mismas dos frases, y la fila sin datos sigue sin marcador. Antes llevaba el Status badge cuadrado de las barras.

### Session 2026-12-18 (segundo juez a ciegas, T821, segunda vuelta)

- Q: ¿Qué dice la fila de un indicador bajo la meta cuando las filas son de varios cursos? → A: Cambio del 2026-12-18 (T821, K1). Dice «falta 1 calificación con nivel 3 o 4» o «faltan N calificaciones con nivel 3 o 4», porque un mismo alumno cuenta una vez por curso (R26-033 y R26-062). Con las filas de un solo curso sigue diciendo «alumno» y «alumnos». Antes decía «alumnos» con cualquier número de cursos.
- Q: ¿Qué filas deciden si una cifra cuenta alumnos o calificaciones? → A: Cambio del 2026-12-18 (T821, K2). Las filas con calificados mayor que 0, o todas si ninguna los tiene, de modo que una fila vacía de otro curso o de otro PI no cambia la unidad (R26-005 a R26-007, R26-019, R26-037, R26-044, R26-046 y R26-062, AD-455). Antes la regla contaba los PI y los cursos de todas las filas de la vista.
- Q: ¿Cómo dicen la unidad y la escala los subtítulos de los gráficos pequeños? → A: Cambio del 2026-12-18 (T821, K3). La unidad se decide por cada curso o profesor con datos, porque cada gráfico es de uno solo. El piso de la escala sale solo de los gráficos que se dibujan, y el subtítulo dice «…, todos con la misma escala de {ymin} % a 100 %» con dos gráficos o más, «…, con la escala de {ymin} % a 100 %» con uno, y no dice escala con ninguno (R26-046). Antes la unidad era la de toda la vista y el piso salía también de las filas compactas.
- Q: ¿Qué dicen los títulos de cuenta de los PI, los SO y las secciones cuando alguna fila no tiene datos? → A: Cambio del 2026-12-18 (T821, K4). Agregan «con datos» al sujeto, como en «Todos los PI con datos llegaron a la meta y el más bajo es el PI 4.1» o «Las 3 secciones con datos empatan». Sin filas vacías no cambian (R26-039 y R26-040).
- Q: ¿Con qué marca va el estado de una fila compacta de P9? → A: Cambio del 2026-12-18 (T821, K5). Con el punto de la leyenda de P9, lleno en la meta y con borde debajo, y el texto «En la meta» o «Debajo de la meta», sin contorno ni ícono. Antes llevaba el Status badge cuadrado de las barras, y P9 tenía dos codificaciones (R26-018, R26-029 y R26-055).
- Q: ¿Qué cuenta la línea de contexto de la carrera y del curso? → A: Cambio del 2026-12-18 (T821, segundo juez a ciegas, M1). Cuenta solo los cursos, las secciones y los profesores de las filas con calificados mayor que 0, o todas si ninguna los tiene, con la misma regla de la tarjeta. Con un curso sin calificados la carrera dice «Ingeniería Industrial, periodo 2026-1. Cubre los 2 cursos con resultados, con 3 secciones y 3 profesores.», y con un solo curso con datos dice «… Cubre el único curso con resultados, con 1 sección y 1 profesor.». El curso con una sección vacía dice «Química General, periodo 2026-1, con 2 secciones y 2 profesores.» o «Química General, periodo 2026-1, 1 sección, la de Profesor Inventado Uno.». Antes contaban las de todas las filas de la vista (R26-021 y R26-022).
- Q: ¿La línea de contexto del curso deja fuera la sección sin calificados? → A: Cambio del 2026-12-18 (T821, revisión de la ronda 7). No. La regla de M1 vale solo para la línea de la carrera sin curso elegido, que dice «con resultados». La del curso y la de la carrera con un curso elegido cuentan todas las secciones y sus profesores, como la pieza por sección, que muestra la sección vacía con «Sin datos». Con 3 secciones y una vacía el curso dice «Química General, periodo 2026-1, con 3 secciones y 3 profesores.» (R26-021).
- Q: ¿Qué cuentas escribe la tarjeta de la carrera cuando dos dicen lo mismo? → A: Cambio del 2026-12-18 (T821, segundo juez a ciegas, M3). Una cuenta con el mismo total y el mismo número que llega que otra anterior no se escribe, y se queda la de cursos. Con una sección por curso la tarjeta dice solo «2 de 3 cursos llegaron a la meta.», «Ninguno de los 3 cursos llegó a la meta.» o «1 de 3 cursos llegó a la meta.». Con 3 cursos y 5 secciones siguen las dos, «2 de 3 cursos llegaron a la meta.» y «4 de 5 secciones llegaron a la meta.». Antes con una sección por curso escribía las dos (R26-010 y R26-011).
- Q: ¿Cómo dice la escala el subtítulo de los gráficos pequeños cuando parte de cero? → A: Cambio del 2026-12-18 (T821, segundo juez a ciegas, M2). Calla el rango, como la línea de P9. Con dos gráficos o más dice «…, todos con la misma escala», y con uno solo no dice nada de la escala. Con un piso mayor que cero no cambia. Antes decía «…, todos con la misma escala de 0 % a 100 %» o «…, con la escala de 0 % a 100 %» (R26-046).
- Q: ¿Qué estado muestra P9 con un solo periodo? → A: Cambio del 2026-12-18 (T821, segundo juez a ciegas, M4). Entre el subtítulo y la frase va el estado del valor, «En la meta» o «Debajo de la meta», con el punto de la leyenda de P9 y sin contorno. No aparece con dos periodos, sin datos ni sin meta común. Antes la pantalla no traía estado y la leyenda de puntos no se usaba (R26-016 y R26-029).

### Session 2026-12-24 (ABET-15, reglas del Gerente ABET del 2026-12-23)

- Q: ¿Cuándo ve la coordinación del curso el filtro de curso? → A: Solo cuando la respuesta de la ruta 28 trae más de un curso para esa cuenta (AD-510). Con un curso, P8 y P9 quedan idénticas a hoy. La condición mira la respuesta y no el periodo a la vista, así que con los cursos coordinados en periodos distintos el mosaico aparece aunque el periodo elegido deje uno solo.
- Q: ¿Cómo funciona? → A: Como el de la coordinación de la carrera (US-353). Va primero en el riel, y sin elegir se ven todos los cursos juntos, con los textos de hoy. Con un curso elegido, el título, la línea de contexto, las cifras, los profesores y las secciones son solo de ese curso, y P8 suma «Ver el R-18 del curso» para ese curso y el periodo a la vista, con la condición que ya rige, que es un solo periodo a la vista y que sea el de la cabecera. El histórico sigue la misma regla de filtro y no trae el botón, porque no lo trae hoy.
- Q: ¿De dónde salen los cursos del filtro y qué pasa con un curso ajeno en la dirección? → A: Solo de la respuesta que la pantalla ya lee, sin ruta, campo ni permiso nuevos (AD-511). Un curso ajeno escrito en la dirección da el texto de hoy, «El curso {código} no tiene cargas publicadas en las carreras a su cargo.», sin riel ni dato de otro curso, mientras todavía no hay carrera elegida. Con una carrera ya elegida que no trae ese curso, la pantalla abre sin curso elegido y con los datos de esa carrera, sin el código ni dato alguno del curso ajeno (AD-512, decisión del Gerente ABET del 2026-12-24). La vista de la carrera y la del profesor no cambian.
- Q: ¿Qué quedó decidido de lo que la regla dejaba abierto? → A: Dos puntos, por el Gerente ABET el 2026-12-24. Un mosaico CURSO con una sola opción se acepta cuando los cursos son de periodos distintos y el periodo elegido deja uno solo (AD-510), y P9 sigue sin el botón «Ver el R-18 del curso», como hoy.
- Q: ¿Cambia la regla de «alumnos» y «calificaciones»? → A: No cambia (AD-455). Sin curso elegido, dos cursos con datos dan calificaciones. Con un curso elegido y un solo PI, las cifras vuelven a decir alumnos, y con varios PI dicen calificaciones por indicador.
- Q: ¿Qué comprobó el Back antes de escribir la regla? → A: Sin código nuevo. La ruta 28 entrega a una cuenta con alcance de curso las secciones y las filas de todos sus cursos y periodos, con el código y el nombre de cada curso en `secciones[]` (`tests/aceptacion/pasos/test_indicadores_de_la_ruta_28_feature.py`, 30 aprobadas con `test_tablero_casos_026.py` y `test_ruta_28_del_profesor_feature.py`). El R-18 se autoriza por curso y por periodo, con la misma condición en `cursos_que_coordina()` y en `puede_analizar_curso()` (`tests/test_api_sesion.py`, `test_br_acceso_29_…`, 4 aprobadas), y el curso ajeno recibe el 409 de la ruta 29 y el 403 de las rutas 30 y 31.

## User Scenarios & Testing *(mandatory)*

### US-343: La ruta 28 atiende al profesor con sus secciones y sin nombres (Priority: P1)

Como profesor, quiero que el tablero me traiga los resultados de mis secciones en todos mis periodos, sin los de otras secciones ni el nombre de nadie, para revisar mi avance sin pedírselo a la coordinación.

**Why this priority**: Es la entrada de las vistas del profesor (US-345 a US-347) y el único cambio de permiso de la épica. Hoy el profesor recibe 403 `SOLO_COORDINACION` (`app/rutas/tablero.py:62`, `app/permisos.py:51`).

**Independent Test**: con el profesor inventado de las secciones 701 y 702 de 2026-1, que comparte la 702, y de la 601 de 2025-1, y la 703 de otro profesor publicada en el mismo curso, `GET /api/tablero` responde 200, `secciones` trae solo 601, 701 y 702, toda lista `profesores` va vacía y el cuerpo serializado no contiene el nombre del otro docente de la 702 ni el de la 703. El mismo profesor sigue en 403 en las rutas 17, 20 y 29.

**Base**: `permisos.puede_ver_tablero()` nueva, `_ALCANCE` (`app/permisos.py:85-91`), `secciones_visibles_en_periodos()` y `periodos_visibles()` (`:169-188`), `evolucion.profesores_por_seccion()` (`app/evolucion.py:10-25`), `acceso.docente_seccion` (V1_09) y las pruebas de `tests/test_rutas_protegidas.py` y `tests/aceptacion/pasos/test_tablero_de_la_coordinacion_feature.py`.

**Pantalla**: ninguna. La ruta 28, que usan P8 y P9.

**Acceptance Scenarios** (`ruta_28_del_profesor.feature`): el profesor recibe solo sus secciones en todos sus periodos; la sección que comparte no revela al otro docente; un profesor sin cargas publicadas recibe 200 con listas vacías; el profesor sigue en 403 en las rutas de la coordinación; la coordinación sigue recibiendo los nombres de su alcance; una cuenta inactiva recibe 403.

---

### US-344: La ruta 28 trae cada indicador una sola vez y un tope por tamaño (Priority: P1)

Como coordinación, quiero que la respuesta del tablero traiga la descripción oficial de cada SO y de cada PI sin repetirla en cada fila, para que las pantallas las muestren y la respuesta no pase el límite de Vercel.

**Why this priority**: La pantalla necesita la descripción del PI (US-360), que la ruta 28 no trae. Con las descripciones reales, la respuesta de 10 000 filas ya pesa unos 5,8 MB, por encima de los 4,5 MB de Vercel (revisión del crítico, hallazgo 3).

**Independent Test**: con una sección de Ambiental y una de Industrial que miden el mismo código de PI, `indicadores[]` trae dos elementos con la descripción de su catálogo, cada fila nombra el suyo por posición y, con el tope bajado en la prueba, una respuesta que lo pasa responde 413.

**Base**: `abet.so.descripcion` y `abet.pi.descripcion` del catálogo vigente de la carrera de la carga (`abet_carga/resultados.py:332-379`), BR-RESULTADOS-16 y BR-RESULTADOS-22.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`indicadores_de_la_ruta_28.feature`): cada indicador trae su descripción una sola vez; el mismo código de PI en dos carreras trae dos descripciones; cada fila nombra su indicador por posición; una respuesta por encima del tope responde 413; la respuesta trae solo las claves de su lista cerrada.

---

### US-345: El menú y la entrada al tablero según la cuenta (Priority: P1)

Como persona que usa el sistema, quiero que el menú me ofrezca solo las pantallas del tablero que me corresponden, con un nombre que diga qué voy a ver, para no abrir una pantalla vacía o ajena.

**Why this priority**: Hoy el resumen y el histórico son solo de COORDINADOR (`src/App.tsx:110-113` y `:629-639`) y P10 solo de la carrera (`src/servicios/rotulos.ts:45-47`).

**Independent Test**: con las cuentas inventadas de cada tipo, el menú del profesor trae «Resumen de mis secciones» e «Histórico de mis secciones», el de la coordinación del curso «Resumen del curso» e «Histórico por profesor», y el de la carrera «Resumen de la carrera» e «Histórico por curso» más «Competencias por nivel del curso en el plan». La coordinación que dicta ve la vista de su alcance. Cambio del 2026-12-18 (T821, F10). El menú de la carrera decía antes «Resumen del curso» e «Histórico por profesor», como el de la coordinación del curso.

**Base**: `vistaDelTablero(usuario)`, exportada desde `src/servicios/rotulos.ts` sobre `cuentaDe` (`:9-12`), los guardianes de `src/App.tsx:105-115` y el menú de `:615-660`.

**Pantalla**: el menú, P8, P9 y P10.

**Acceptance Scenarios** (`menu_del_tablero_por_cuenta.feature`): el menú del profesor ofrece sus dos pantallas y no las competencias; la dirección de las competencias escribe al profesor y a la coordinación del curso «Las competencias son de la coordinación de la carrera.», como hoy hace con la del curso (`src/pantallas/CompetenciasPorNivel.tsx:177-192`); la carrera ve las tres; la coordinación que dicta ve la vista de su alcance; un profesor sin resultados publicados ve «Todavía no hay resultados publicados de sus secciones.»; un curso que no es suyo en la dirección deja el mismo texto; con una sola sección el título dice «Resumen de mi sección» y el menú no cambia (AD-453). Cambio del 2026-12-18 (T821). El menú de la carrera dice «Resumen de la carrera» e «Histórico por curso» y el de la coordinación del curso conserva los suyos; el título mientras la pantalla carga o falla sigue lo que sabe al montarse; y lo que repone la memoria manda sobre el curso de P2, de modo que un cambio manual de carrera vuelve al título de la carrera.

---

### US-346: El resumen del profesor (Priority: P1)

Como profesor, quiero ver si mis secciones llegaron a la meta y, en cada indicador, cuántos alumnos me faltaron, para saber dónde reforzar.

**Why this priority**: Es la pregunta principal del profesor (`prototipos_tablero/roles/notas/auditoria_profesor.md:41`) y la razón del permiso.

**Independent Test**: con las filas inventadas de la sección 701, la tarjeta de la meta dice «Faltan 5,5 puntos para la meta», el PI 4.1 con 18 de 25 dice «faltan 2 alumnos con nivel 3 o 4», y con una sola sección no hay pieza por sección. Cambio del 2026-12-18 (T821, segundo juez a ciegas, G2). Antes decía «faltan 2 alumnos». Cambio del 2026-12-18 (T821, segundo juez a ciegas, K1). Con las filas de varios cursos el PI bajo la meta dice «faltan N calificaciones con nivel 3 o 4».

**Base**: `src/servicios/tablero.ts` (medidas de la sección 17.3 del contrato), el vector `faltan_para_la_meta` de `tests/tablero/vectores_redondeo.json`, y `alumnos_para_la_meta()` del Back (`abet_carga/resultados.py:64`).

**Pantalla**: P8, vista del profesor.

**Acceptance Scenarios** (`resumen_del_profesor.feature`): la tarjeta dice la distancia en puntos, «Supera la meta por N puntos» o «Llega justo a la meta.»; el denominador dice calificaciones con más de un PI o más de un curso (cambio del 2026-12-18, T821, segundo juez a ciegas, G1); con una sola sección no hay pieza por sección y con dos hay una barra por sección; cada PI bajo la meta dice cuántos alumnos con nivel 3 o 4 faltaron con la regla del R-17 (cambio del 2026-12-18, T821, segundo juez a ciegas, G2), y con las filas de varios cursos dice «faltan N calificaciones con nivel 3 o 4» (K1); los faltantes de un PI salen de sus calificaciones sumadas y no de sumar los de cada sección; 79,95 % se escribe 80,0 % y llega a la meta; un PI sin calificaciones no dibuja barra ni faltantes; el riel ofrece solo periodo y PI; la línea de contexto dice el curso, el periodo y las secciones sin el nombre del profesor (AD-454).

---

### US-347: El histórico de una sola línea (Priority: P1)

Como profesor, o como coordinación de un curso con un solo profesor, quiero ver cómo cambió el resultado de un periodo a otro frente a la meta, para saber si mejora.

**Why this priority**: Es la segunda pantalla del profesor y reemplaza al gráfico de área del promedio, que no muestra la meta.

**Independent Test**: con 76,3 % en 2024-1 y 80,0 % en 2026-1, el título dice «Su resultado subió 3,7 puntos entre 2024-1 y 2026-1» y la línea lleva la cifra en cada punto y la meta. Con un solo periodo, una frase reemplaza al gráfico y dice «Solo hay resultados de un periodo. Hacen falta dos para ver la evolución.». Cambio del 2026-12-18 (T821, F7). Solo con el filtro de año y ciclo activo, y cuando quitarlo deja más de un periodo, la frase dice «Solo hay resultados de un periodo con el filtro de año y ciclo. Quítelo para ver la evolución.». Antes pedía «Elija otro periodo o quite el filtro de año y ciclo» aunque no hubiera filtro. Cambio del 2026-12-18 (T821, segundo juez a ciegas, M4). Entre el subtítulo y la frase va el estado del valor, «Debajo de la meta» con 76,0 % o «En la meta» con 90,0 %, con el punto de la leyenda de P9. Con dos periodos no hay estado fuera de la línea.

**Base**: `porPeriodo` y `ordenarPeriodos` (`src/servicios/tablero_vistas.ts:165-177`).

**Pantalla**: P9, vistas del profesor y del curso con un solo profesor.

**Acceptance Scenarios** (`historico_de_una_linea.feature`): el título dice cuánto cambió entre el primer y el último periodo; un resultado igual dice «se mantuvo»; con un solo periodo no se dibuja la evolución y la frase aconseja quitar el filtro de año y ciclo solo si está activo y quitarlo deja más de un periodo (cambio del 2026-12-18); un periodo sin resultados no aparece en el eje; el curso con un solo profesor dice «El curso»; con un solo periodo la frase marca el estado del valor con el punto de la leyenda, y con dos periodos la línea no lo repite (cambio del 2026-12-18, T821, segundo juez a ciegas, M4).

---

### US-348: El resumen del curso con varios profesores (Priority: P1)

Como coordinación del curso, quiero ver qué indicador y qué profesor y sección están más lejos de la meta, para saber a quién acompañar.

**Why this priority**: Es la pregunta de la coordinación del curso (`prototipos_tablero/roles/notas/auditoria_coordinador_curso.md:65`). Reemplaza la tabla por sección, el gráfico de columnas y la torta de P8.

**Independent Test**: con Química General inventada de 2026-1 y cuatro profesores, la tarjeta dice «3 de 8 secciones llegaron a la meta» y la primera barra de «Por profesor y sección» es la del profesor más lejos de la meta, con sus dos secciones debajo, con sangría.

**Base**: `tablaDeSecciones` y `columnasPorProfesorYPi` (`src/servicios/tablero_vistas.ts:61` y `:105-108`), que se reemplazan, y `contarSecciones` (`:138`).

**Pantalla**: P8, vista del curso.

**Acceptance Scenarios** (`curso_con_varios_profesores.feature`): la tarjeta cuenta las secciones que llegaron a la meta; los profesores van de más lejos a más cerca de la meta y el empate va por nombre; las secciones de quien dicta varias van debajo de su barra y quien dicta una lleva «, sección 304» en su fila; ninguna fila de profesor dice «faltan»; una sección sin profesor sale bajo «Sin profesor asignado»; una sección con dos profesores sale bajo los dos; con metas distintas la tarjeta lo dice y no dibuja marca ni estado (AD-445).

---

### US-349: El curso con un solo profesor se ve como curso (Priority: P1)

Como coordinación del curso, quiero que un curso dictado por un solo profesor no se presente como una comparación entre profesores, para no leer una comparación que no existe.

**Why this priority**: Es la segunda decisión de Jefferson del 2026-12-17 («lo prefiero asi»). Hoy `columnasPorProfesorYPi` no mira cuántos profesores hay.

**Independent Test**: con Química Orgánica inventada de 2026-1 y las secciones 801 y 802 del mismo profesor, la pantalla no trae «Por profesor y sección», trae una barra por sección y la línea de contexto dice «Química Orgánica, periodo 2026-1, 2 secciones, las dos de Profesor Inventado Uno». Cambio del 2026-12-18 (T821, segundo juez a ciegas, M1). La línea cuenta solo las secciones y los profesores con calificados, así que con una sección sin calificados dice «Química General, periodo 2026-1, con 2 secciones y 2 profesores.» o «Química General, periodo 2026-1, 1 sección, la de Profesor Inventado Uno.». Cambio del 2026-12-18 (T821, revisión de la ronda 7). Esa regla vale solo para la carrera sin curso elegido, así que la línea del curso cuenta la sección sin calificados, como la pieza por sección, y dice «Química General, periodo 2026-1, con 3 secciones y 3 profesores.» o «Química General, periodo 2026-1, 2 secciones, las dos de Profesor Inventado Uno.».

**Base**: la regla de AD-441, en un módulo puro de `src/servicios/`.

**Pantalla**: P8 y P9, vista del curso.

**Acceptance Scenarios** (`curso_con_un_profesor.feature`): dos secciones del mismo profesor se ven como curso; el filtro que deja un solo profesor cambia la vista; un periodo con un profesor y otro con tres cambian de vista al elegirlos; una sección sin profesor junto a la de un profesor da dos grupos; el histórico del curso con un solo profesor se titula «Histórico del curso» (AD-453); la línea de contexto del curso no cuenta una sección sin calificados ni a su profesor, y habla de una sola sección si la otra no tiene calificados (cambio del 2026-12-18, T821, segundo juez a ciegas, M1). Desde la revisión de la ronda 7 del 2026-12-18, esos dos escenarios dicen que la línea del curso cuenta también la sección sin calificados, como la pieza por sección.

---

### US-350: Los históricos en gráficos pequeños (Priority: P2)

Como coordinación del curso o de la carrera, quiero ver la evolución de cada profesor o de cada curso en gráficos pequeños con la misma escala, para comparar sin mezclar líneas.

**Why this priority**: Reemplaza las líneas de aprobados y desaprobados de P9, que cuentan alumnos y cambian con el tamaño de la sección.

**Independent Test**: con Química General inventada en tres periodos, P9 trae un gráfico pequeño por profesor con el nombre como título, la misma escala y la meta, en dos columnas, todos del mismo ancho y del mismo alto, sean pares o impares. Cambio del 2026-12-18 (T821, F13). Antes el último de un número impar ocupaba las dos columnas. Con un solo profesor o curso de más de un periodo, el título dice «El único profesor con más de un periodo subió entre su primer y su último periodo», con «bajó» o «se mantuvo» y con «curso» en la carrera (F14), y ya no «1 de 1 …». Cambio del 2026-12-18 (T821, segundo juez a ciegas, G4). Un profesor o curso con un solo periodo, o sin datos, va en una fila compacta de una línea debajo de la grilla, que dice «Profesor Inventado Tres solo tiene datos en 2026-1, con 78,0 %.» con su estado como Status badge, o «{nombre} · Sin datos» sin Status badge. Sin ningún gráfico, la pieza son solo esas filas. Antes cada uno ocupaba una caja de la grilla con la frase «Solo tiene datos en {p}, con {pct}. Hace falta más de un periodo para ver su evolución.». Cambio del 2026-12-18 (T821, segundo juez a ciegas, K5). La fila lleva su estado con el punto de la leyenda de P9 y las mismas dos frases, y la fila sin datos sigue sin marcador. Cambio del 2026-12-18 (T821, segundo juez a ciegas, K3 y K5). El subtítulo dice la unidad por curso o por profesor y «todos con la misma escala de 60 % a 100 %» con dos gráficos o más, «con la escala de 60 % a 100 %» con uno y ninguna escala con ninguno. Antes la fila llevaba el Status badge cuadrado de las barras. Cambio del 2026-12-18 (T821, segundo juez a ciegas, M2). Con la escala desde cero el subtítulo calla el rango, como la línea de P9, y dice «todos con la misma escala» con dos gráficos o más y nada de escala con uno solo. Antes decía «de 0 % a 100 %».

**Base**: `porPeriodo` (`src/servicios/tablero_vistas.ts:165`).

**Pantalla**: P9, vistas del curso y de la carrera.

**Acceptance Scenarios** (`historicos_en_graficos_pequenos.feature`): un gráfico pequeño por profesor con la misma escala; todos tienen el mismo ancho, sean pares o impares (cambio del 2026-12-18); el título cuenta cuántos subieron entre su primer y su último periodo; un solo profesor o curso con más de un periodo se nombra como el único (cambio del 2026-12-18); un profesor con un solo periodo va en una fila compacta debajo de la grilla, y no en una caja de la grilla (cambio del 2026-12-18, T821, segundo juez a ciegas, G4); la fila compacta lleva el punto de la leyenda y no el Status badge (K5); el subtítulo dice la unidad por curso o por profesor (K3) y la escala según cuántos gráficos se dibujan, sin que una fila compacta la baje (K3); con la escala desde cero el subtítulo calla el rango, con dos gráficos y con uno (cambio del 2026-12-18, T821, segundo juez a ciegas, M2); la carrera trae uno por curso.

---

### US-351: El resumen de la carrera por curso (Priority: P1)

Como coordinación de la carrera, quiero ver qué cursos quedan bajo la meta, del más lejano al más cercano, para decidir dónde actuar.

**Why this priority**: Es la tercera decisión de Jefferson del 2026-12-17 («me gusta, aplicalo») y la pregunta de la carrera (`auditoria_coordinador_carrera.md:69`).

**Independent Test**: con Industrial inventada de 2026-1 y tres cursos, la tarjeta dice «1 de 3 cursos llegó a la meta» y «7 de 15 secciones llegaron a la meta», la primera barra es la del curso más lejano y la línea de contexto dice «Cubre los 3 cursos con resultados, con 15 secciones y 11 profesores.». Cambio del 2026-12-18 (T821, F8). La línea decía «… con resultados en este periodo», que repetía el periodo que ya nombra su comienzo. Cambio del 2026-12-18 (T821, segundo juez a ciegas, M1). La línea cuenta solo los cursos, las secciones y los profesores de las filas con calificados, así que con un curso sin calificados dice «Cubre los 2 cursos con resultados, con 3 secciones y 3 profesores.», y con un solo curso con datos, «Cubre el único curso con resultados, con 1 sección y 1 profesor.».

**Base**: el módulo de las vistas en `src/servicios/`, sobre las filas de la ruta 28.

**Pantalla**: P8, vista de la carrera sin curso elegido.

**Acceptance Scenarios** (`carrera_por_curso.feature`): los cursos van de más lejos a más cerca de la meta; la tarjeta cuenta cursos y secciones; la línea de contexto dice el alcance sin «en este periodo» (cambio del 2026-12-18); la línea de contexto no cuenta un curso sin calificados y habla en singular con un solo curso con datos (cambio del 2026-12-18, T821, segundo juez a ciegas, M1); con un solo curso la tarjeta habla en singular; sin curso elegido el riel no trae mosaicos de profesor ni de sección.

---

### US-352: SO y sus indicadores (Priority: P1)

Como coordinación de la carrera, quiero ver cada SO con sus indicadores debajo, del más lejano al más cercano a la meta, para leer el resultado de la carrera por resultado de aprendizaje.

**Why this priority**: Solo la carrera ve los SO (decisión del 2026-12-17). Reemplaza las barras por SO y por PI separadas, que repetían cifras.

**Independent Test**: con Industrial inventada, la pieza trae una barra gruesa por SO y sus PI debajo con sangría y barra fina, y un SO con un solo PI es una sola fila «SO 4 (PI 4.1)».

**Base**: el módulo de las vistas en `src/servicios/`.

**Pantalla**: P8, vista de la carrera.

**Acceptance Scenarios** (`so_y_sus_indicadores.feature`): los SO van de más lejos a más cerca de la meta con sus PI debajo; un SO con un solo PI es una sola fila; las filas de SO y de PI no llevan faltantes; la coordinación del curso no ve la pieza.

---

### US-353: La carrera con un curso elegido (Priority: P2)

Como coordinación de la carrera, quiero elegir un curso y ver sus profesores y secciones, para pasar del resultado de la carrera al del curso sin cambiar de pantalla.

**Why this priority**: Completa la vista de la carrera aprobada. Sin ella, la carrera no llega a las secciones.

**Independent Test**: al elegir Química General inventada, la pantalla trae la tarjeta con la línea de secciones, «SO y sus indicadores» y «Por profesor y sección», y el riel suma los mosaicos de profesor y de sección de ese curso. Al volver a «sin curso», esos filtros se limpian.

**Base**: el estado de los segmentadores en memoria (`src/componentes/tablero/Segmentadores.tsx`).

**Pantalla**: P8, vista de la carrera.

**Acceptance Scenarios** (`carrera_con_un_curso.feature`): elegir un curso trae sus profesores y secciones; volver a «sin curso» limpia los filtros de profesor y de sección.

---

### US-354: Competencias por nivel del curso en el plan (Priority: P2)

Como coordinación de la carrera, quiero ver cada competencia por el nivel del curso en el plan, con su cifra frente a la meta, para saber en qué nivel del plan falla.

**Why this priority**: Es la tercera pantalla de la carrera. Reemplaza el área, las barras apiladas, la barra al 100 % y la tabla de P10.

**Independent Test**: con Ambiental inventada de 2026-1, P10 trae una sola pieza de barras con cifra y marca, el subtítulo dice «Inicial, Refuerzo y Logrado son el nivel del curso en el plan de estudios, no el del alumno.» y la combinación de G3 en Refuerzo sin datos dice «Ningún curso de ese nivel midió esta competencia».

**Base**: `filas[].competencias` de la ruta 28 (BR-RESULTADOS-17 y 22), `src/pantallas/CompetenciasPorNivel.tsx`.

**Pantalla**: P10.

**Acceptance Scenarios** (`competencias_por_nivel_del_curso.feature`): una sola pieza de barras sin tabla; el subtítulo dice que el nivel es del curso; una combinación sin datos no se omite; una carrera sin competencias asociadas, como IND-2026 (D-60), dice «Esta carrera todavía no tiene competencias asociadas a sus cursos.»; la coordinación del curso no ve la pantalla. Cambio del 2026-12-18 (T821). El título nombra la combinación más lejana sin repetir su nombre largo, como «Inicial, G3 Comunicación efectiva es la combinación más lejana de la meta», y los títulos de cuenta usan «combinaciones» y «Ninguna combinación». Cambio del 2026-12-18 (T821, segundo juez a ciegas, G3). El título conserva el sustantivo corto «combinación» («es la más lejana» no lo decía), y con alguna combinación sin datos los títulos de cuenta dicen «Las 4 combinaciones con datos llegaron a la meta» o «Las 4 combinaciones con datos empatan».

---

### US-355: Una medida una sola vez por pantalla (Priority: P1)

Como persona que lee el tablero, quiero que ninguna pieza repita lo que otra ya dice, para entenderlo con solo verlo.

**Why this priority**: Es el pedido de Jefferson del 2026-12-17 («evita la redundancia») y lo que midieron los tres jueces a ciegas.

**Independent Test**: en las cuatro vistas con las semillas inventadas no hay tarjeta de promedio, cuadros por sección, distribución por niveles, fila Total, tabla visible, torta ni área, y el modelo de cada vista no da la misma medida en dos piezas, salvo la meta.

**Base**: el módulo de las vistas en `src/servicios/`, que devuelve las piezas de cada pantalla como datos (AD-448).

**Pantalla**: P8, P9 y P10.

**Acceptance Scenarios** (`una_medida_una_vez.feature`): las piezas retiradas no aparecen en ninguna vista; ninguna medida se repite en dos piezas de una pantalla, salvo la meta del 80 %; un filtro sin coincidencias lo dice una sola vez en el lienzo (AD-446).

---

### US-356: La leyenda del estado una sola vez (Priority: P2)

Como persona que lee el tablero, quiero leer una sola vez qué significan los colores y las marcas, para no ver la misma leyenda en cada pieza.

**Why this priority**: La leyenda repetida en cada pieza es ruido que el primer juez a ciegas señaló.

**Independent Test**: la leyenda «✓ En la meta, 80 % o más» y «✕ Debajo de la meta» va una vez, bajo la línea de contexto, y ninguna pieza la repite. En el histórico usa los puntos de las líneas.

**Base**: la línea de contexto de cada pantalla.

**Pantalla**: P8, P9 y P10.

**Acceptance Scenarios** (`leyenda_del_estado.feature`): la leyenda va una vez bajo la línea de contexto; en el histórico usa los puntos de las líneas.

---

### US-357: Títulos con la conclusión (Priority: P1)

Como persona que lee el tablero, quiero que el título de cada pieza me diga la conclusión, para no tener que deducirla del gráfico.

**Why this priority**: Es la regla de lectura del prototipo aprobado (ronda 3, punto 1) y lo que pidió Jefferson («con solo verlo»).

**Independent Test**: con el PI 4.1 como el más bajo, el título de la pieza por indicador dice «El PI 4.1 es el más bajo» y no trae la cifra de su barra. Al cambiar un filtro, el título cambia.

**Base**: el módulo de las vistas en `src/servicios/`.

**Pantalla**: P8, P9 y P10.

**Acceptance Scenarios** (`titulos_con_la_conclusion.feature`): el título dice cuál es el más bajo sin su cifra; un empate nombra a los dos; cuando todas llegan dice «Las N secciones llegaron a la meta», y la tarjeta no repite esa cuenta, como tampoco la de los cursos, y los títulos de la pieza por sección, por curso y por profesor y sección dicen «llegaron a la meta» en lugar de «están en la meta» (cambio del 2026-12-18, T821, F9). La tarjeta cuenta solo cursos y secciones, y calla su línea «todos llegaron» de N unidades cuando otra pieza de la pantalla, por sección, por curso o por profesor y sección, dice «todos llegaron» con M elementos y M es mayor o igual que N, y la conserva cuando M es menor, como «Las 5 secciones llegaron a la meta.» con 3 cursos; los títulos de la pieza por PI y por SO dicen «Todos los PI llegaron a la meta y el más bajo es el PI 4.1» y no cuentan para esa regla (cambio del 2026-12-18, T821, ronda de S1 y S2); cuando ninguna llega lo dice; con una sola fila dice si llegó o no; el título cambia con los filtros. Cambio del 2026-12-18 (T821, segundo juez a ciegas, G3). Con alguna fila sin datos, los títulos de la pieza por curso, por profesor y sección y por nivel y competencia agregan «con datos» al sujeto de «llegaron a la meta» y de «empatan», como «Los 3 cursos con datos llegaron a la meta», y sin filas vacías quedan como antes. Cambio del 2026-12-18 (T821, segundo juez a ciegas, K4). Con alguna fila sin datos, los títulos de la pieza por PI, por SO y por sección también agregan «con datos» al sujeto, como «Todos los PI con datos llegaron a la meta y el más bajo es el PI 4.1», «Los 3 SO con datos empatan» y «Las 3 secciones con datos llegaron a la meta», y sin filas vacías quedan como antes. Cambio del 2026-12-18 (T821, segundo juez a ciegas, M3). La tarjeta de la carrera no escribe una cuenta con el mismo total y el mismo número que llega que otra anterior, y se queda la de cursos. Con una sección por curso dice solo «2 de 3 cursos llegaron a la meta.», «Ninguno de los 3 cursos llegó a la meta.» o «1 de 3 cursos llegó a la meta.», y con 3 cursos y 5 secciones escribe las dos, «2 de 3 cursos llegaron a la meta.» y «4 de 5 secciones llegaron a la meta.».

---

### US-358: Calificaciones, alumnos y puntos (Priority: P1)

Como persona que lee el tablero, quiero que cada cifra diga qué cuenta, para no confundir calificaciones con alumnos.

**Why this priority**: Los cuatro jueces a ciegas confundieron alumnos con calificaciones, y la memoria del proyecto registra el error de «921 alumnos» (2026-12-15).

**Independent Test**: la tarjeta de la meta se titula «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)», su denominador dice «261 de 306 calificaciones, cada alumno cuenta una vez por indicador», solo las filas de un PI dicen «faltan N alumnos», y el subtítulo de esa pieza define una vez qué cuenta. Cambio del 2026-12-18 (T821, segundo juez a ciegas, G1 y G2). Con un solo PI y un curso la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)» y su denominador dice «25 de 31 alumnos». Con un solo PI y varios cursos dice «Calificaciones con nivel 3 (Satisfactorio) o 4 (Sobresaliente)» y «150 de 200 calificaciones, cada alumno cuenta una vez por curso», y con varios de los dos, «…, cada alumno cuenta una vez por curso e indicador». Las filas de un PI bajo la meta dicen «faltan N alumnos con nivel 3 o 4», y el subtítulo de la pieza queda en «De menor a mayor porcentaje». Antes bastaba un solo PI para decir «alumnos», y el subtítulo explicaba el nivel. Cambio del 2026-12-18 (T821, segundo juez a ciegas, K1 y K2). Con las filas de varios cursos la fila de un PI dice «faltan N calificaciones con nivel 3 o 4», y una fila vacía de otro curso o de otro PI no cambia «alumnos» por «calificaciones».

**Base**: los textos de las piezas.

**Pantalla**: P8.

**Acceptance Scenarios** (`calificaciones_y_alumnos.feature`): la tarjeta nombra la medida y los niveles una vez; un conteo que suma varios PI dice calificaciones; «faltan N alumnos con nivel 3 o 4» va solo en filas de un PI, y el subtítulo de la pieza queda en «De menor a mayor porcentaje» sin definir qué cuenta (cambio del 2026-12-18, T821, F11, y del segundo juez a ciegas, G2); la tarjeta dice calificaciones y que cada alumno cuenta una vez por curso con un PI y varios cursos, y cada alumno una vez por curso e indicador con varios de los dos (cambio del 2026-12-18, T821, segundo juez a ciegas, G1); con las filas de varios cursos la fila de un PI dice «faltan N calificaciones con nivel 3 o 4», y con las de un curso dice alumnos (K1); una fila sin calificaciones de otro curso o de otro PI no cambia la unidad (K2); la tarjeta da la distancia en puntos y no un conteo.

---

### US-359: Un solo indicador elegido (Priority: P2)

Como persona que filtra el tablero por un indicador, quiero que la pantalla no repita en otra pieza la cifra de la tarjeta, para leer el indicador una sola vez.

**Why this priority**: Con un solo PI elegido, la tarjeta y la pieza por indicador dan la misma cifra (`cambios_sin_redundancia.md`, «Decisiones donde el brief no alcanzaba»).

**Independent Test**: al elegir el PI 4.1, no se dibujan la pieza por indicador ni la de SO, la tarjeta se titula «Alumnos con nivel 3 (Satisfactorio) o 4 (Sobresaliente)» y su línea dice «2 alumnos más con nivel 3 o 4.». Cambio del 2026-12-18 (T821, segundo juez a ciegas, G1). Eso vale con un solo PI y un curso, y con un PI y varios cursos la tarjeta dice calificaciones y su línea no trae la cola de alumnos.

**Base**: el módulo de las vistas en `src/servicios/`.

**Pantalla**: P8.

**Acceptance Scenarios** (`un_solo_indicador.feature`): con un solo PI no hay pieza por indicador ni por SO; la tarjeta habla de alumnos y dice cuántos más faltan, solo si la vista tiene un PI y un curso; con un PI y varios cursos habla de calificaciones y no escribe cuántos alumnos más faltan (cambio del 2026-12-18, T821, segundo juez a ciegas, G1).

---

### US-360: La descripción oficial de SO y PI en pantalla (Priority: P2)

Como persona que lee el tablero, quiero ver qué mide cada SO y cada PI sin que su texto llene la pantalla, para entender las etiquetas cortas.

**Why this priority**: El segundo juez a ciegas no entendía «SO 4» ni «PI 4.1». Las etiquetas cortas se quedan para no saturar.

**Independent Test**: al pasar el puntero o el foco por «PI 4.1», el globo dice la descripción de `indicadores[]` sin cambios, y la tabla oculta la trae en su columna «Descripción». Una etiqueta sin descripción queda solo con su rótulo.

**Base**: `indicadores[]` de la ruta 28 (US-344).

**Pantalla**: P8, P9 y P10.

**Acceptance Scenarios** (`descripcion_de_so_y_pi.feature`): el globo trae la descripción oficial al pasar el puntero y con el foco; la tabla oculta la trae; los mosaicos del PI la llevan; una etiqueta sin descripción queda con su rótulo y sin globo vacío.

---

### US-361: Accesibilidad de las piezas (Priority: P1)

Como persona que usa un lector de pantalla, el teclado o colores forzados, quiero leer cada pieza del tablero, para no depender de la vista ni del color.

**Why this priority**: Las reglas de accesibilidad de `pages/tableros.md` (sección 6) siguen vigentes, y las piezas nuevas deben cumplirlas.

**Independent Test**: cada SVG tiene `role="img"` y `aria-labelledby` con su título, su tabla `sr-only` trae las mismas cifras, cada estado lleva ícono y palabra, la página no se desplaza de lado a ningún ancho, y en un contenedor angosto el riel se pliega detrás de un botón que dice los filtros elegidos.

**Base**: `src/componentes/tablero/` y la sección 6 de `design-system/abet-ulima/pages/tableros.md`.

**Pantalla**: P8, P9 y P10.

**Acceptance Scenarios** (`accesibilidad_del_tablero.feature`): cada gráfico tiene nombre y tabla oculta; ningún estado depende solo del color; la página no se desplaza de lado; el riel se pliega en un contenedor angosto; un rótulo largo del riel se parte en hasta dos líneas y su nombre accesible es el rótulo entero (cambio del 2026-12-18, T821, F6); la tabla oculta de la tarjeta dice «Distancia a la meta» (F4); con colores forzados las barras conservan su contorno.

---

### US-399: La coordinación con más de un curso elige el curso (Priority: P1)

Como coordinación de más de un curso, quiero elegir uno en «Resumen del curso» y en «Histórico por profesor», para ver solo sus cifras, sus profesores y sus secciones y abrir su R-18, sin que los cursos se mezclen.

**Why this priority**: Una cuenta con filas de asignatura de dos cursos, como la inventada de `tests/test_api_sesion.py` que coordina 450002 y 450010 en 2026-2, ve hoy los dos cursos sumados en la misma pantalla, sin filtro y sin el botón «Ver el R-18 del curso», que exige un solo curso a la vista. La coordinación de la carrera ya los separa con el mosaico CURSO (US-353), y la del curso no.

**Independent Test**: con `coordinacion.dos.cursos@example.invalid` inventada y los cursos 999201 «Física I» y 999202 «Química General» de 2026-1, el riel de P8 y el de P9 traen CURSO primero. Sin elegir, la línea de contexto de P8 dice «Física I y Química General, periodo 2026-1, con 4 secciones y 3 profesores.» y no hay botón del R-18. Al elegir la 999202, dice «Química General, periodo 2026-1, con 2 secciones y 2 profesores.» y trae «Ver el R-18 del curso». Con un solo curso en la respuesta, el riel no trae CURSO.

**Base**: `mosaicosDe()` y `armarPantalla()` de `src/servicios/piezas_del_tablero.ts`, la barra de `src/pantallas/ResumenCurso.tsx` y la lectura única de la ruta 28. En el Back no cambia nada, porque `permisos.alcance_de()`, `cursos_que_coordina()` y `puede_analizar_curso()` ya entregan lo que el filtro necesita.

**Pantalla**: P8 y P9, vista del curso.

**Acceptance Scenarios** (`curso_elegido_de_la_coordinacion.feature`): el riel ofrece CURSO primero con dos cursos en la respuesta; sin elegir se ven juntos y sin el botón del R-18; elegir un curso deja todo solo de ese curso; el botón del R-18 es de ese curso y del periodo a la vista; quitar el curso limpia los filtros de profesor y de sección; el histórico sigue la misma regla; con un solo curso las pantallas quedan idénticas a hoy; el filtro sale de la respuesta y no pide otra ruta; un curso ajeno en la dirección deja el texto de hoy mientras no hay carrera elegida, y con una carrera elegida que no lo trae la pantalla abre sin curso elegido y con los datos de esa carrera; los cursos de periodos distintos, el curso elegido que no existe en el periodo que se elige después, el curso con un solo profesor y la regla de «alumnos» y «calificaciones» con uno o varios cursos tienen su caso límite.

---

### Edge Cases

- Una sección del profesor sin carga PUBLICADA no trae fila (BR-RESULTADOS-16), así que no cuenta en «N secciones».
- Las filas filtradas con metas distintas dan una meta nula (contrato 17.3). La tarjeta dice «Los resultados elegidos tienen metas distintas. Elija un curso o un periodo.» y no dibuja la marca ni el estado (AD-445).
- La coordinación del curso con filas en varios periodos ve en el histórico los periodos de su alcance (BR-PERIODO-05).
- La carrera con un curso sin resultados en el periodo no lo dibuja. La línea de contexto dice «Cubre los N cursos con resultados», sin «en este periodo» desde el cambio del 2026-12-18 (T821, F8). Cambio del 2026-12-18 (T821, segundo juez a ciegas, M1). La línea cuenta solo los cursos, las secciones y los profesores de las filas con calificados mayor que 0, o todas si ninguna los tiene, así que un curso sin calificados no entra en «Cubre los N cursos con resultados» ni en sus secciones y profesores.
- Cambio del 2026-12-24 (ABET-15, US-399). Cursos coordinados en periodos distintos. La respuesta trae las secciones de todos los periodos del alcance, y el mosaico CURSO aparece porque trae dos cursos, aunque el periodo a la vista deje uno solo. Sus opciones salen de las filas que dejan los demás filtros (AD-242), así que con 2026-2 en la cabecera ofrece solo el curso de 2026-2, y con los dos periodos marcados ofrece los dos. El botón del R-18 va con el curso elegido y un solo periodo a la vista, el de la cabecera.
- Cambio del 2026-12-24 (ABET-15, US-399). Un curso elegido que no existe en el periodo que se elige después sigue elegido, con su nombre tomado de una fila de otro periodo, y el lienzo dice «No hay datos para lo elegido.» una sola vez (AD-446), sin piezas y sin el botón del R-18. Quitar el curso con otro clic vuelve a los cursos del periodo.
- Cambio del 2026-12-24 (ABET-15, US-399). Un curso con un solo profesor, una vez elegido, se ve como curso (AD-441). El título de P9 es «Histórico del curso», P8 trae una barra por sección sin «Por profesor y sección», y el riel no ofrece PROFESOR. Sin elegir, los profesores de todos los cursos cuentan juntos, y con dos o más nombres se ve «Por profesor y sección» con la sección rotulada con su curso.
- Cambio del 2026-12-24 (ABET-15, US-399). La unidad de las cifras sigue AD-455 sobre las filas que dejan los filtros. Sin curso elegido, dos cursos con calificados dan calificaciones y «cada alumno cuenta una vez por curso», o «por curso e indicador» con varios PI. Con un curso elegido y un PI dan alumnos, con la cola «, N alumnos más con nivel 3 o 4», y con varios PI dan calificaciones «por indicador». Un curso sin calificados no cuenta como otro curso al decidir la unidad (K2).
- Cambio del 2026-12-24 (ABET-15, US-399). Con cursos de dos carreras y el selector «Carrera» en «Todas», la respuesta trae los dos y el filtro aparece. Al elegir una carrera, la nueva respuesta decide si hay más de un curso, y con uno solo el mosaico CURSO desaparece.
- Cambio del 2026-12-24 (ABET-15, US-399). Un curso ajeno escrito en la dirección no deja que la pantalla dibuje el riel ni ningún dato. La lectura de la ruta 28 para ese curso falla con `CursoSinCargas` y la pantalla dice el texto de hoy (AD-512). El curso que sí es de la cuenta nace elegido, como el de P7.
- Cambio del 2026-12-24 (ABET-15, US-399, decisión del Gerente ABET). El texto «El curso … no tiene cargas publicadas…» aparece solo mientras no hay carrera elegida. Con una carrera ya elegida que no trae el curso de la dirección, `PantallaDelTablero.tsx` descarta el curso, abre sin curso elegido y con los datos de esa carrera, y no muestra el código ni dato alguno del curso ajeno. La vista de la carrera y la del profesor no cambian.

## Requirements *(mandatory)*

### Functional Requirements

Back.

- **FR-308** La ruta 28 deja pasar a una cuenta activa PROFESOR o COORDINADOR con `permisos.puede_ver_tablero()`, y responde 403 `SOLO_COORDINACION` a una cuenta inactiva, como hoy. `puede_ver_avance()` no cambia.
- **FR-309** Para el PROFESOR, la ruta 28 entrega las secciones de `acceso.docente_seccion` con carga PUBLICADA en todos sus periodos, con `carreras` de sus cargas y `carrera` en `null`, y cada `secciones[].profesores` vacía.
- **FR-310** La ruta 28 suma `indicadores[]`, una entrada por combinación de carrera de la carga, versión de catálogo, SO y PI presente en `filas`, con `carrera`, `so`, `pi`, `so_descripcion` y `pi_descripcion`, y cada fila suma `indicador`, su posición en esa lista. `filas[].so_descripcion` se retira en el cuarto PR (AD-447), cuando el Front ya lee `indicadores[]`. Cambio del 2026-12-18 (T805 y T821). La fila ya no trae la clave, y el Front lee la descripción del SO solo de `indicadores[]`, sin lectura de respaldo en la fila.
- **FR-311** La ruta 28 responde 413 con «El tablero supera el tamaño que el servidor puede entregar.» cuando el cuerpo serializado pasa de 4,0 MB, en lugar del tope de 10 000 filas. Las pruebas bajan el tope.
- **FR-312** El vector `faltan_para_la_meta` de `tests/tablero/vectores_redondeo.json` del Front (calificados, logrados y meta, y el esperado) corre en el Back con `ABET_FRONT_RAIZ` contra `alumnos_para_la_meta()`, y el paso de los vectores deja de exigir `promedio` y `porcentaje_de_secciones` antes de que el Front los quite.

Front.

- **FR-313** `vistaDelTablero(usuario)` de `src/servicios/rotulos.ts` da PROFESOR, CURSO o CARRERA. Los guardianes y el menú de `src/App.tsx` la usan, con los rótulos «Resumen de mis secciones» e «Histórico de mis secciones» para el profesor, y «Competencias por nivel del curso en el plan» para P10. El título de la pantalla sigue la regla de AD-453. Cambio del 2026-12-18 (T821, F10). El menú de la coordinación de la carrera lleva «Resumen de la carrera» e «Histórico por curso», y el de la coordinación del curso conserva «Resumen del curso» e «Histórico por profesor».
- **FR-314** Un módulo puro de `src/servicios/` arma las piezas de cada vista como datos (tipo de pieza, título, subtítulo, filas con cifra, estado y nivel), y P8, P9 y P10 solo las dibujan. Las pruebas de redundancia y de títulos corren sobre ese modelo.
- **FR-315** Las piezas de cada vista son las de la tabla «Qué ve cada cuenta» de `pages/tableros.md` (sección «Cambio del 2026-12-17, el tablero por rol»). Salen las tarjetas «% Profesores Aprobados» y «Promedio Nota», el gráfico de columnas, la torta, la tabla con fila Total, la barra al 100 %, el área, las líneas de aprobados y las barras apiladas.
- **FR-316** La tarjeta de la meta es una barra con marca (bullet chart) con el título que nombra la medida, la cifra una vez, el denominador, la marca de la meta, el estado y la distancia en puntos, más las líneas «N de M secciones llegaron a la meta» y «N de M cursos llegó a la meta» donde corresponden. Cambio del 2026-12-18 (T821, F9). Una línea «todos llegaron» de N unidades no se escribe cuando otra pieza de secciones, cursos o profesores dice «todos llegaron» con M elementos y M es mayor o igual que N, y se escribe cuando M es menor que N. La primera versión del mismo día comparaba el texto de la línea con el título de otra pieza y esta regla con datos la reemplaza. Cambio del 2026-12-18 (T821, segundo juez a ciegas, G1). El título, el denominador y la cola «, N alumnos más con nivel 3 o 4» de la distancia hablan de alumnos solo con un PI y un curso, y en otro caso de calificaciones con «cada alumno cuenta una vez por indicador», «… por curso» o «… por curso e indicador» (AD-455). Cambio del 2026-12-18 (T821, segundo juez a ciegas, K2). La unidad sale de las filas con calificados mayor que 0, o de todas si ninguna los tiene. Cambio del 2026-12-18 (T821, segundo juez a ciegas, M3). La tarjeta de la carrera no escribe una cuenta con el mismo total y el mismo número que llega que otra anterior, y se queda la de cursos, como con una sección por curso. Con más secciones que cursos siguen las dos cuentas.
- **FR-317** «faltan N alumnos» va solo en las filas de la pieza por indicador bajo la meta, con la regla de AD-442. Ninguna otra fila lleva faltantes. Cambio del 2026-12-18 (T821, segundo juez a ciegas, G2). La fila dice «falta 1 alumno con nivel 3 o 4» o «faltan N alumnos con nivel 3 o 4», y el subtítulo de la pieza no explica qué cuenta «faltan». Cambio del 2026-12-18 (T821, segundo juez a ciegas, K1). Con las filas de varios cursos la fila dice «falta 1 calificación con nivel 3 o 4» o «faltan N calificaciones con nivel 3 o 4», porque un mismo alumno cuenta una vez por curso, y con las filas de un curso dice «alumno» y «alumnos». Antes decía «alumnos» con cualquier número de cursos.
- **FR-318** La vista del curso usa la regla de AD-441 para decidir entre «Por profesor y sección» y las barras por sección.
- **FR-319** Los títulos dicen la conclusión sin la cifra de su pieza y cambian con los filtros. Una cifra va en el título solo si no aparece en la pieza, como el cambio en puntos del histórico.
- **FR-320** Cada etiqueta de SO y PI lleva su descripción de `indicadores[]` en un globo que aparece con el puntero y con el foco, en la tabla oculta y en el mosaico del PI. Sin descripción, la etiqueta queda sola.
- **FR-321** La leyenda del estado va una vez bajo la línea de contexto. La leyenda «Competencias y Student Outcomes» queda debajo del lienzo solo en las pantallas de la carrera con el mosaico «Competencia» (J-209).
- **FR-322** Las piezas son SVG propio, sin dependencias nuevas (J-24 y J-114), con tres componentes: barras horizontales con fila de nivel 0 o 1, línea con marcadores y rótulo de dato, y gráficos pequeños. Los componentes de hoy se borran cuando quedan sin usos.
- **FR-323** El humo cruza el porcentaje con nivel 3 o 4 de la ruta 20 en vez de «Promedio Nota» (AD-450).
- **FR-388** `mosaicosDe()` de `src/servicios/piezas_del_tablero.ts` ofrece «curso» como primer mosaico de P8 y de P9 de la vista CURSO cuando `secciones[]` de la respuesta trae más de una asignatura, y no lo ofrece con una o ninguna. Los demás mosaicos y su orden no cambian, y la vista de la carrera conserva el suyo (enmienda del 2026-12-24, US-399 y AD-510).
- **FR-389** Con un curso elegido en la vista CURSO, el título, la línea de contexto, las piezas y los mosaicos de profesor y de sección salen de las filas de ese curso, con las reglas de una cuenta de un solo curso (AD-441 y AD-455). P8 ofrece «Ver el R-18 del curso» con la condición de hoy, que es un solo curso y un solo periodo a la vista, el de la cabecera, y P9 no lo ofrece. Quitar el curso limpia los filtros de profesor y de sección, como en US-353.
- **FR-390** El filtro no pide otra ruta ni suma un campo, un permiso o un rótulo nuevo a la ruta 28, y un curso de la dirección que la respuesta no trae da el texto de hoy sin riel y sin dato de otro curso mientras no hay carrera elegida. Con una carrera ya elegida que no trae ese curso, la pantalla abre sin curso elegido y con los datos de esa carrera, sin el código ni dato alguno del curso ajeno (AD-511 y AD-512).

## Success Criteria *(mandatory)*

- **SC-162** Los escenarios de los `.feature` de esta spec tienen su prueba en pytest-bdd, en Vitest o en Playwright, y pasan.
- **SC-163** La suite del Back, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida de sus corridas de `develop` más las pruebas nuevas.
- **SC-164** Un juez a ciegas de otro proveedor, que solo ve las capturas de las cuatro vistas a 1366 px con datos inventados, no encuentra dos piezas que digan lo mismo ni un término sin definir, como el tercer juez del prototipo.
- **SC-165** El humo con Playwright recorre las cuatro vistas con las cuentas inventadas y comprueba que el profesor no ve nombres, secciones ni cursos ajenos.
- **SC-166** Después de publicar, la versión nueva responde en Production, comprobada sin claves con `herramientas_neon/comprobar_produccion_sin_claves.sh`.
- **SC-167** Ninguna respuesta, captura ni línea del registro trae un dato de personas que la ruta no entregue ya a esa cuenta, y ningún dato real entra al repositorio.
- **SC-187** Con la API simulada, una cuenta con dos cursos elige uno en P8 y en P9 y ve solo sus cifras, sus profesores y sus secciones, y con un solo curso las pantallas no cambian. Los escenarios de `curso_elegido_de_la_coordinacion.feature` tienen su prueba en Vitest y las pruebas de P8 y P9 de hoy siguen en verde sin cambiar su título.

## Decisiones abiertas

De Jefferson (J). Mientras no se decidan, el sistema aplica el valor provisional.

| ID | Decisión | Valor provisional | Quién decide |
| --- | --- | --- | --- |
| J-209 | Dónde queda la leyenda «Competencias y Student Outcomes» que pidió el 2026-12-10 («Especificar a los coordinadores tanto de los G4 y de los outcomes») | Debajo del lienzo solo en P8 y P10 de la coordinación de la carrera, que son las únicas con el mosaico «Competencia» | Jefferson |
| J-210 | Si la coordinación del curso ve a sus profesores ordenados de más lejos a más cerca de la meta, lo que enmienda para P8 el orden sin resultado de J-28 y BR-RESULTADOS-10 | Sí, como el prototipo aprobado el 2026-12-17 | Jefferson |

## Decisiones del líder

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-436 | Una función `permisos.puede_ver_tablero()` (cuenta activa, PROFESOR o COORDINADOR), usada solo en `app/rutas/tablero.py:62` | `puede_ver_avance()` abre además las rutas 17 (`app/rutas/avance.py:47`), 19 a 22 (`app/rutas/resumen_curso.py:117-293`) y 29 (`app/rutas/analisis_curso.py:228-378`) |
| AD-437 | Para el PROFESOR, `secciones[].profesores` va vacía, sin cambiar la forma | `evolucion.profesores_por_seccion()` (`app/evolucion.py:10-25`) daría el nombre de quien comparte la sección, y la vista del profesor no nombra profesores |
| AD-438 | `indicadores[]` con la carrera y la versión de catálogo en su clave | La descripción sale del catálogo vigente de la carrera de la carga (`abet_carga/resultados.py:332-335`), así que el mismo código de PI choca entre AMB e IND |
| AD-439 | Tope de 4,0 MB del cuerpo serializado, no de filas | Con las descripciones reales, 10 000 filas pesan unos 5,8 MB, por encima de los 4,5 MB de Vercel |
| AD-440 | `vistaDelTablero(usuario)` exportada desde `rotulos.ts` sobre `cuentaDe`, sin un campo nuevo en la ruta 28 | `cuentaDe` (`src/servicios/rotulos.ts:9-12`) ya separa PROFESOR, CURSO y CARRERA con la sesión |
| AD-441 | «Un solo profesor» es un solo nombre en las secciones del curso y del periodo que dejan los filtros. Una sección sin profesor forma «Sin profesor asignado» y cuenta como uno más, y una con dos profesores va bajo los dos | Contar solo los nombres atribuía la sección vacía al único profesor. La identidad es el nombre (`app/evolucion.py:10-15`) |
| AD-442 | «faltan N alumnos» aplica la regla de BR-RESULTADOS-20 a L y C sumados de las filas filtradas de un PI, con el vector compartido `faltan_para_la_meta`. La distancia en puntos es la meta menos el porcentaje, en décimos, sin redondeo nuevo | Un techo ingenuo da otra cifra en la frontera (79,95 %), y la suma de faltantes por sección no es la del PI. Cambio del 2026-12-18 (T821, segundo juez a ciegas, G2). La fila escribe «faltan N alumnos con nivel 3 o 4» y no explica el nivel en el subtítulo. Cambio del 2026-12-18 (T821, segundo juez a ciegas, K1). Con las filas de varios cursos escribe «calificaciones» en lugar de «alumnos» |
| AD-443 | Salen Promedio Nota, % Profesores Aprobados y Alumnos Aprobados y Desaprobados, con sus vectores y pruebas, en el orden de AD-447 | Ninguna vista aprobada los usa. El promedio mide otra escala sin meta y la torta repetía la tarjeta |
| AD-444 | Ordenar de más lejos a más cerca de la meta, con empate por nombre. Cambio del 2026-12-18 (T821, F11). El subtítulo de las barras dice «De menor a mayor porcentaje», porque las filas suben por porcentaje | Lo que pide atención va primero, como un Pareto (`analisis.md`, sección 4.2, regla 7) |
| AD-445 | Con metas distintas en las filas filtradas, la tarjeta lo dice y no dibuja marca ni estado | `metaDeFilas` da nulo (contrato 17.3), y un estado sin meta sería inventado |
| AD-446 | La cuenta sin resultados ve «Todavía no hay resultados publicados de sus secciones.» (profesor) o «Todavía no hay resultados publicados en su alcance.» (coordinación), sin piezas vacías. Un filtro sin coincidencias escribe «No hay datos para lo elegido.» una sola vez en el lienzo, no en cada pieza como hoy (`src/componentes/tablero/Visual.tsx:37-45`) | Una pieza vacía no dice nada, el primer juez la leyó como error, y repetir el texto en cada pieza es la redundancia que la épica quita |
| AD-447 | Cuatro PR con el mismo nombre de rama. (1) Front, contrato 17 y el vector `faltan_para_la_meta`, sin quitar nada. (2) Back, guardián, `profesores` vacía, `indicadores[]`, tope por tamaño, escenarios del profesor y paso de vectores tolerante. (3) Front, las pantallas, sin las medidas y pruebas viejas. (4) Back, los `.feature` de pantallas de la spec 011 con los títulos nuevos y sin `filas[].so_descripcion`. (3) y (4) se fusionan seguidos | La CI del Back clona la rama del Front con el mismo nombre o `develop` (`.github/workflows/ci.yml:93-98`) y exige títulos de pruebas del Front (`tests/aceptacion/pasos/test_pantallas_del_tablero_feature.py:1-10`) |
| AD-448 | La prueba de redundancia corre sobre el modelo de la vista (FR-314), con la meta como única repetición permitida. En el DOM se prueban solo las piezas prohibidas por vista y la zona vacía | En el DOM la meta aparece a propósito en la tarjeta y en la marca de cada barra, y la prueba sería frágil |
| AD-449 | ADR-015 del Front reemplaza en parte a ADR-011. `pages/tableros.md` suma la sección del tablero por rol, que manda sobre sus secciones 3 a 5, y conserva los tokens que se siguen usando | El «IDÉNTICO» del 2026-12-09 deja de regir para P8, P9 y P10 |
| AD-450 | El humo cruza el porcentaje con nivel 3 o 4 de la ruta 20 en vez de «Promedio Nota» | Promedio Nota sale (AD-443) y el cruce con la ruta 20 sigue siendo la prueba de que el Front suma como el Back |
| AD-451 | El globo de SO y PI es propio, aparece con el puntero y con el foco y no lleva cifras | El `title` nativo no aparece con el foco, y la sección 7 de `pages/tableros.md` prohíbe que un globo sea el único lugar de una cifra |
| AD-452 | P10 entra a esta spec solo para la carrera, con una pieza | Jefferson aprobó la vista de la carrera con sus competencias, y P10 de hoy repite cifras en cuatro piezas |
| AD-453 | El menú lleva los rótulos fijos de cada vista, y el título de la pantalla cambia con las filas filtradas. Con una sola sección, el profesor lee «Resumen de mi sección» e «Histórico de mi sección». Con un solo profesor, P9 del curso se titula «Histórico del curso». Sin curso elegido, P8 y P9 de la carrera se titulan «Resumen de la carrera» e «Histórico por curso». Cambio del 2026-12-18 (T821, F10). El menú de la vista de la carrera lleva esos mismos rótulos, y la vista del curso conserva «Resumen del curso» e «Histórico por profesor». El título mientras la pantalla carga o falla sigue lo que la pantalla sabe al montarse. La carrera que entra con un curso elegido, el de P2 o el que recuerda la memoria, lee «Resumen del curso» o «Histórico por profesor». La memoria manda sobre el curso de P2, y un cambio manual de carrera vuelve al título de la carrera | El prototipo pone los rótulos en singular (`profesor.html:71`, `curso-un-profesor.html:71`) y titula la carrera sin curso (`por_rol.js:736-737`), pero el menú se dibuja antes de leer la ruta 28, así que solo el título puede saber cuántas secciones o profesores hay |
| AD-454 | La línea de contexto del profesor no lleva su nombre y dice «{curso}, {periodo}, secciones {a} y {b}.» | El prototipo la abre con el nombre (`por_rol.js:621`), pero la sesión no trae el nombre (`src/servicios/tipos.ts:19-31` del Front) y la ruta 28 le manda `profesores` vacía (AD-437), y el profesor ya sabe quién es |
| AD-455 | Desde el 2026-12-18 (T821, segundo juez a ciegas, G1), la cifra de la tarjeta, el título de la tarjeta, el subtítulo de P9 y el de P10 hablan de alumnos solo con un PI y un curso (asignatura) en toda la vista, y de calificaciones en cualquier otro caso. El denominador dice qué se repite con «cada alumno cuenta una vez por indicador», «… por curso» o «… por curso e indicador», y la cola «, N alumnos más con nivel 3 o 4» solo va con un PI y un curso. Cambio del 2026-12-18 (T821, segundo juez a ciegas, K2 y K3). Las filas sin calificados no cuentan, salvo que ninguna los tenga, y los gráficos pequeños deciden la unidad por cada curso o profesor con datos y no por toda la vista | Un alumno que cursa dos cursos aporta una calificación por cada uno, así que sumar sus filas da calificaciones. Antes bastaba un solo PI, y el segundo juez a ciegas lee «alumnos» donde la cifra junta varios cursos. Una fila sin calificados no aporta a la cifra, así que no cuenta como otro curso ni como otro PI. Cambio del 2026-12-18 (T821, segundo juez a ciegas, M1). La línea de contexto de la carrera y la del curso usan la misma regla y cuentan solo las secciones y los profesores con calificados |
| AD-510 | El mosaico CURSO de la coordinación del curso aparece en P8 y en P9 cuando la respuesta de la ruta 28 trae más de una asignatura en `secciones[]`, sin mirar el periodo a la vista ni cuántos cursos coordina la cuenta | La regla es del Gerente ABET (2026-12-23). La respuesta es lo que la pantalla ya conoce, y un mosaico con una sola opción por el periodo elegido es el costo de que la condición no cambie al cambiar de periodo. Decidido el 2026-12-24: ese mosaico se acepta y P9 sigue sin el botón del R-18 |
| AD-511 | El filtro ofrece solo los cursos de la respuesta. No hay ruta, campo ni permiso nuevo, y `vistaDelTablero()` sigue dando CURSO | `alcance_de()`, `secciones_visibles_en_periodos()` y `cursos_que_coordina()` ya entregan los cursos y su autorización por curso y periodo, y un campo nuevo sería otro contrato que mantener |
| AD-512 | Un curso ajeno escrito en la dirección da el texto de hoy, que es el mensaje de `CursoSinCargas`, sin riel ni dato de otro curso, solo mientras no hay carrera elegida. Con una carrera ya elegida que no trae el curso, la pantalla abre sin curso elegido y con los datos de esa carrera, sin el código ni dato alguno del curso ajeno. Cambio del 2026-12-24 (decisión del Gerente ABET) | El curso se pide con `obtenerTableroDelCurso()`, que falla antes de dibujar el tablero, y el código escrito por la persona es lo único que el texto repite. `CursoSinCargas` sale solo con `carrera === undefined`. Con una carrera elegida, `PantallaDelTablero.tsx` descarta el curso que la respuesta no trae, de modo que la persona conserva sus datos y no ve el código ajeno |

## Decisiones que esta spec cierra o enmienda

- El «IDÉNTICO» de la spec 011 (2026-12-09) deja de regir para el contenido del lienzo de P8, P9 y P10. BR-RESULTADOS-15 y BR-RESULTADOS-19 reciben su cambio fechado, y FR-021 a FR-027 de la spec 011 una línea que remite a esta spec.
- BR-RESULTADOS-10 suma un cambio fechado para P8 (orden de los profesores, J-210) y BR-RESULTADOS-18 otro para el profesor (AD-437).
- BR-RESULTADOS-16 cambia el guardián y el tope, y BR-RESULTADOS-22 lleva la descripción a `indicadores[]`.
- La memoria `p9-p10-identicas-al-pbi` (2026-12-07) queda reemplazada por las tres decisiones de Jefferson del 2026-12-17.
- Enmienda del 2026-12-24 (ABET-15). El selector de curso de P8 que la tabla de equivalencias y US-93 de la spec 009 dejan solo para la coordinación de la carrera pasa a ser también de la coordinación con más de un curso (US-399). BR-RESULTADOS-26 lo registra, y la spec 009 lleva una nota fechada que remite a esta spec.

## Fuera de alcance

- «Ver mis logros por SO» (ruta 1 y P6), que no cambia.
- El clic en una barra no filtra las demás piezas (AD-252 de la spec 011 sigue).
- La Dirección, que no existe como rol (`db/migration/V1_09__crear_acceso.sql:27`).
- El nombre a la vista de cada SO y PI, la base de cada barra y el eje desde 0 % en el histórico, que el tercer juez pidió y no se tomaron para no saturar.
- La coordinación que dicta fuera de su alcance (J-200 de la spec 025).
- Cambio del 2026-12-24 (ABET-15). P10 de la coordinación con más de un curso, que sigue diciendo «Las competencias son de la coordinación de la carrera.» (R26-028), y el botón «Ver el R-18 del curso» en P9, que no existe hoy.
