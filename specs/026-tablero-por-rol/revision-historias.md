# Revisión de historias de la spec 026 «Tablero por rol»

- **Fecha**: 2026-12-17
- **Spec**: `specs/026-tablero-por-rol/spec.md`
- **Entrada**: 20 candidatas (C-01 a C-20) y 12 decisiones técnicas (DA-01 a DA-12), escritas antes de la auditoría en `notas_spec026/candidatas.md` y `notas_spec026/decisiones_para_el_critico.md`, fuera del repositorio
- **Salida**: 19 historias (US-343 a US-361)
- **Fuentes**: los informes de las tres auditorías, copiados en `notas_spec026/revisiones/` (`lentes_necesidad_tamano.md`, `lente_verificabilidad.md` y `critico_arquitectura.md`), el código de `origin/develop` del Back (f48309a) y del Front (a3da527), y el prototipo aprobado `prototipos_tablero/por_rol/` con sus notas `brief_sin_redundancia.md` y `cambios_sin_redundancia.md`

## Método

Tres revisores intentan refutar cada candidata, sin escribir en el repositorio.

- La lente de necesidad y de solapamiento y tamaño (Claude Sonnet por la API) pregunta si el pedido literal de Jefferson, una regla del prototipo aprobado o un hecho del sistema exige la candidata, y si repite a otra, mezcla dos objetivos o es demasiado chica.
- La lente de verificabilidad (Copilot) abre cada archivo y línea citados, busca las semillas de prueba que sirven a cada escenario y marca los escenarios sin resultado comprobable o que contradicen el código sin decirlo. La primera corrida, con DeepSeek por OpenCode, se cortó porque el cupo gratis se agotó, y no dejó informe.
- El crítico de arquitectura (Claude Opus por la API, esfuerzo alto) juzga DA-01 a DA-12 con SE_SOSTIENE, CAMBIAR o DUDOSA, mide el tamaño de la respuesta y fija el orden de publicación.

Una candidata queda si a lo sumo una lente la marca REFUTADA o MOVER_A_DESPUES. El líder decide los choques entre lentes y entre una lente y el crítico, y deja la razón aquí.

## Hechos que la auditoría corrigió

- `docente_alcanza` no interviene para el PROFESOR. La rama `u.rol = 'PROFESOR' AND _ASIGNADA` de `_ALCANCE` (`app/permisos.py:85-86`) ya le da solo sus secciones y todos sus periodos (`:109-110`), así que el único cambio de alcance es el guardián de `app/rutas/tablero.py:62`.
- `puede_ver_avance()` (`app/permisos.py:200-203`) también guarda las rutas 17, 19 a 22 y 29, así que abrirla al profesor abriría siete rutas más. La spec usa una función nueva (AD-436).
- `evolucion.profesores_por_seccion()` (`app/evolucion.py:10-25`) daría al profesor el nombre de quien comparte su sección (AD-437).
- Con las descripciones reales, una respuesta de 10 000 filas pesa unos 5,8 MB, por encima de los 4,5 MB de Vercel, y el tope por filas ya no protege (AD-439).
- «Faltan N alumnos» ya tiene regla en el Back (BR-RESULTADOS-20, `abet_carga/resultados.py:64`), con el redondeo del R-17. 1599 de 2000 es 79,95 %, que se escribe 80,0 % y llega a la meta (AD-442).
- El Back exige que los escenarios de `pantallas_del_tablero.feature` de la spec 011 tengan una prueba del Front con el mismo título (`tests/aceptacion/pasos/test_pantallas_del_tablero_feature.py:1-10`), y la CI del Back clona la rama del Front con el mismo nombre (`.github/workflows/ci.yml:93-98`). De ahí los cuatro PR de AD-447.
- Hoy el profesor recibe 403 en la ruta 28 y la prueba lo exige (`tests/aceptacion/pasos/test_tablero_de_la_coordinacion_feature.py:210-214`, `e2e/humo_tablero.spec.ts:304-312` del Front).
- Los rótulos del menú de hoy son «Resumen del curso», «Histórico por profesor» y «Competencias por nivel» (`src/servicios/rotulos.ts:36-42`).
- La coordinación del curso que abre P10 ve «Las competencias son de la coordinación de la carrera.» (`src/pantallas/CompetenciasPorNivel.tsx:177-192`), y cada visual vacío repite «No hay datos para lo elegido.» (`src/componentes/tablero/Visual.tsx:37-45`).
- Ninguna semilla de hoy tiene dos secciones del mismo profesor en el mismo curso y periodo (`tests/aceptacion/pasos/escenarios_011.py:48-64` del Back, `tests/tablero/historico_por_profesor.test.tsx:186-188` del Front), ni una carrera de 15 secciones y 11 profesores (`tests/tablero/resumen_del_curso.test.tsx:184-188`). Las semillas son tareas de la fase 0.

## Veredictos por candidata

| Candidata | Título | Necesidad, solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- |
| C-01 | El profesor abre el tablero con sus secciones | SOBREVIVE, CORREGIR (falta el periodo, absorbe C-04 y C-08) | CORREGIR, el 403 de hoy y la interfaz cerrada | US-343 (la ruta) y US-345 (el menú y la entrada). El líder separa la ruta de la pantalla, como en la 025 |
| C-02 | El resumen del profesor | SOBREVIVE, CORREGIR (redondeo de «faltan» y «Supera la meta») | CORREGIR, falta el contexto del escenario del PI | US-346, con la frontera de 79,95 % y el PI sin calificaciones |
| C-03 | El histórico del profesor | SOBREVIVE | SOBREVIVE, el título y la frase son textos nuevos | US-347, con el periodo sin resultados y el curso de un solo profesor |
| C-04 | El profesor no ve comparaciones | SOBREVIVE, FUSIONAR con C-01 | CORREGIR, no es conducta de hoy | Dentro de US-345 y US-346 (riel con periodo y PI) |
| C-05 | El curso con varios profesores | SOBREVIVE, CORREGIR (profesor de una sección, empate) | CORREGIR, falta el contexto del segundo escenario | US-348, con «Sin profesor asignado» y la sección compartida (crítico, DA-04) |
| C-06 | El curso con un solo profesor | SOBREVIVE | CORREGIR, no hay semilla de dos secciones del mismo profesor | US-349, con el cambio de periodo de la lente de necesidad |
| C-07 | El histórico del curso | SOBREVIVE, FUSIONAR con C-11 | CORREGIR, sin escenarios | US-350 |
| C-08 | La coordinación que dicta | SOBREVIVE, FUSIONAR con C-01 | CORREGIR, falta la cuenta | Escenario de US-345, «ve la vista de su alcance» (crítico, DA-09) |
| C-09 | La carrera sin curso elegido | SOBREVIVE, PARTIR | CORREGIR, la semilla de tres cursos tiene tres secciones | US-351 (cursos y contexto) y US-352 (SO y sus indicadores) |
| C-10 | La carrera con un curso elegido | SOBREVIVE, CORREGIR (sin escenarios) | CORREGIR, sin escenarios | US-353 |
| C-11 | El histórico de la carrera | SOBREVIVE, FUSIONAR con C-07 | CORREGIR, sin escenarios | Dentro de US-350 |
| C-12 | Competencias por nivel del curso en el plan | SOBREVIVE, CORREGIR (carrera sin cursos) | CORREGIR, la fila sin datos cambia el texto de hoy | US-354, con la carrera sin competencias asociadas (IND-2026, D-60) |
| C-13 | Una cifra una vez por pantalla | SOBREVIVE, PARTIR | CORREGIR, definir qué cuenta como cifra y pieza | US-355 (piezas retiradas y medida repetida sobre el modelo de la vista, crítico DA-11) y US-356 (leyenda única). La enmienda del «IDÉNTICO» va a las decisiones, no a una historia |
| C-14 | Títulos con la conclusión | SOBREVIVE, CORREGIR (un escenario por caso) | CORREGIR, los títulos de hoy son fijos | US-357 |
| C-15 | Calificaciones, alumnos y puntos | SOBREVIVE, PARTIR | CORREGIR, hoy dice «% Alumnos 3-4» y «Alumnos Aprobados» | US-358 (vocabulario) y US-359 (un solo PI elegido) |
| C-16 | Descripción oficial de SO y PI | SOBREVIVE, CORREGIR (sin descripción) | CORREGIR, la respuesta cerrada no trae la del PI | US-344 (la ruta) y US-360 (la pantalla) |
| C-17 | Accesibilidad y móvil | SOBREVIVE la accesibilidad, REFUTADA la parte móvil | CORREGIR, sin caso de 375 px | US-361. El líder conserva «la página no se desplaza de lado a ningún ancho» porque ya es regla de `pages/tableros.md` (sección 3), no una exigencia nueva de 375 px |
| C-18 | Privacidad del profesor en la respuesta | SOBREVIVE | CORREGIR, contradice el 403 y falta el contexto | Dentro de US-343, con la prueba que propone el crítico en DA-02 |
| C-19 | Estado vacío por rol | REFUTADA, FUSIONAR con C-18 | CORREGIR, hoy cada visual repite el texto vacío | La respuesta vacía va en US-343 y los textos en US-345 (AD-446). Choque entre las lentes: el crítico pide decidir qué ve la cuenta sin resultados, así que el texto queda como decisión del líder y no como historia |
| C-20 | Comprobación automática y humo | REFUTADA, MOVER_A_DESPUES | CORREGIR, enumerar vistas y reglas | No es historia. Va a las tareas T800 a T820, con el modelo de la vista de AD-448 |

## Veredictos del crítico de arquitectura

| Decisión | Veredicto | Qué tomó la spec |
| --- | --- | --- |
| DA-01 La ruta 28 para el profesor | SE_SOSTIENE | AD-436, con `puede_ver_tablero()` solo en la ruta 28 y la prueba de que las rutas 17, 20 y 29 siguen en 403 |
| DA-02 El Back filtra por cuenta | CAMBIAR | AD-437, `profesores` vacía para el profesor. La explicación con `docente_alcanza` se retira |
| DA-03 `cuentaDe` elige la vista | SE_SOSTIENE | AD-440, `vistaDelTablero(usuario)` exportada |
| DA-04 «Un solo profesor» | DUDOSA | AD-441, con «Sin profesor asignado» como un grupo más y la identidad por nombre |
| DA-05 Descripción del PI en `indicadores[]` | CAMBIAR | AD-438 y AD-439, con carrera y versión de catálogo en la clave y el tope por tamaño |
| DA-06 SVG propio | SE_SOSTIENE | FR-322, borrar cada componente cuando quede sin usos |
| DA-07 Medidas que salen | CAMBIAR | AD-442 y AD-443, con el vector `faltan_para_la_meta` antes de quitar nada |
| DA-08 Enmienda del «IDÉNTICO» | SE_SOSTIENE | AD-449, ADR-015 y los cambios fechados de BR-RESULTADOS-15 y 19 |
| DA-09 La coordinación que dicta | SE_SOSTIENE, precisar | Escenario de US-345, «ve la vista de su alcance» |
| DA-10 Orden de publicación | CAMBIAR | AD-447, cuatro PR con el mismo nombre de rama |
| DA-11 El comprobador pasa a pruebas | SE_SOSTIENE, acotar | AD-448, la repetición sobre el modelo de la vista |
| DA-12 El histórico en todos los periodos | SE_SOSTIENE | Sin código, cubierto por la sección de 2025-1 de US-343 |

## Decisiones que el crítico pidió y cómo quedaron

1. La cuenta activa sin resultados recibe 200 vacío y ve el texto de AD-446. La cuenta inactiva recibe 403 como hoy (FR-308).
2. `profesores` vacía para el profesor, con un cambio fechado de BR-RESULTADOS-18 (AD-437).
3. La clave de `indicadores[]` lleva carrera y versión de catálogo, y `filas[].so_descripcion` sale en el cuarto PR (FR-310). Las `competencias` repetidas por fila no se mueven, porque el tope por tamaño ya cubre su peso.
4. El tope es por tamaño, de 4,0 MB (AD-439).
5. Las metas distintas dejan la tarjeta sin marca ni estado (AD-445).
6. P10 entra, solo para la carrera (AD-452).
7. El humo cruza el porcentaje con nivel 3 o 4 de la ruta 20 (AD-450).
8. «Calificaciones» en los agregados de varios PI y «alumnos» solo por PI (US-358).

## Casos borde de la lente de necesidad

| Caso | Dónde queda |
| --- | --- |
| Sección dictada por dos profesores | US-343 (la respuesta del profesor) y US-348 (la vista del curso) |
| Sección del profesor sin carga publicada | Edge Cases de la spec, con BR-RESULTADOS-16 |
| Cambio de periodo que cambia el tipo de curso | US-349 |
| Periodo intermedio sin resultados | US-347 |
| Denominador cero | US-346 |
| Frontera de la meta | US-346, con el vector de AD-442 |
| Cuenta desactivada | US-343 |
| Coordinación del curso con varios periodos | Edge Cases de la spec |
| Carrera con un solo curso | US-351 |
| Curso sin resultados en el periodo | Edge Cases de la spec |
| Curso ajeno en la dirección del profesor | US-345 |
| SO o PI sin descripción | US-360 |
