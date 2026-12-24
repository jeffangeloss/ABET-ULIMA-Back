# Tasks: Tablero por rol

**Input**: spec.md, plan.md · **Estado al 2026-12-18**: spec aprobada con la fusión del PR #186 del Back y del PR #170 del Front. T780 entró con el PR #171 del Front y T781 a T787 con el segundo PR de AD-447. T790 a T802 entraron con el tercer PR de AD-447 (Front, commit 8cf87ca) y T805 y T815 con el cuarto (Back), el 2026-12-18. T820 a T822 entraron con el tercer PR, junto con los arreglos de los dos jueces a ciegas de T821 (codex-7 y codex-8, en `notas_spec026/juez/`), y la enmienda de los textos de la 026 con el cuarto, el mismo día.

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front y `[Jefferson]` marca lo que solo él decide o hace. Esta spec no tiene tareas `[Base]`, porque no toca la base. Cada tarea de código empieza con su prueba, vista fallar, y termina con la prueba que debe pasar y la que no debe pasar. Las tareas van de T770 a T850, porque la entrega 2 de la spec 025 reserva T720 a T759. Los números entre paréntesis después de una tarea dicen a cuál de los cuatro PR de AD-447 pertenece.

## Fase 0 · Descubrimiento

- [x] T770 Contexto con el prototipo aprobado `prototipos_tablero/por_rol/`, sus notas y la lectura del código de `develop` (Back f48309a, Front a3da527); 20 candidatas desde cuatro ángulos (C-01 a C-20), doce decisiones técnicas (DA-01 a DA-12), tres lentes y la crítica de arquitectura, fuera de git en `notas_spec026/` · 2026-12-17
- [x] T771 `revision-historias.md`, `spec.md`, `plan.md`, este archivo y los 19 `.feature` [US-343..US-361] · 2026-12-17
- [x] T772 [Back] Registro de los 19 `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py` y la prueba `test_la_spec_026_trae_sus_escenarios_con_su_historia` · 0,3 h · en el PR de la spec · entró con el PR #186 del Back
- [x] T773 [Jefferson] Aprobación por la fusión del PR de la spec, con J-209 y J-210 en su valor provisional y la autorización global · 0,1 h · entró con el PR #186 del Back

## Fase 1 · Contrato

- [x] T775 [Back] Cambios fechados de BR-RESULTADOS-10 (J-210), 15, 16, 18 (AD-437), 19 y 22 (AD-438) y BR-RESULTADOS-23 a 25 en `specs/features/resultados/resultados.spec.md`; la línea que remite a esta spec en FR-021 a FR-027 de `specs/011-historico-y-competencias/spec.md`; las filas R26-001 a R26-037 en `specs/020-textos-sin-ia/textos.md` [US-343] [US-344] [US-346] [US-348] [US-355] [US-358] · 0,5 h · en el PR de la spec · entró con el PR #186 del Back
- [x] T776 [Front] Sección 17 de `docs/03-api/contrato.md` con el guardián, `profesores` vacía para el PROFESOR, `indicadores[]` e `indicador`, el tope de 4,0 MB y el vector `faltan_para_la_meta`, y la fila de la ruta 28 en `docs/specs/api-contracts.md` [US-343] [US-344] · 0,5 h · en el PR del Front que entra antes que el de la spec · entró con el PR #170 del Front
- [x] T777 [Front] `docs/00-vision/adr/ADR-015-tablero-por-rol.md`, la sección «Cambio del 2026-12-17, el tablero por rol (spec 026)» de `design-system/abet-ulima/pages/tableros.md` con la tabla «Qué ve cada cuenta» y las piezas por su nombre, y la línea de `design-system/abet-ulima/MASTER.md`, pasados por `ui-con-nombre` y `ui-ux-pro-max`, en el mismo PR de T776 [US-345..US-361] · 0,5 h · entró con el PR #170 del Front

## Fase 2 · Back (PR 2)

- [x] T780 [Front] El vector `faltan_para_la_meta` en `tests/tablero/vectores_redondeo.json` (calificados, logrados, meta y esperado), con la frontera 1599 de 2000 y casos de 1 y de 0 faltantes, y su prueba de Vitest contra la regla de AD-442. No quita ningún vector (1) [US-346] · 0,3 d
- [x] T781 [Back] Semilla del profesor nuevo en `tests/aceptacion/pasos/escenarios_011.py` y `tests/cargas_de_prueba.py`, con dos secciones en 2026-1, una de ellas compartida con otro profesor, y una en 2025-1, todo inventado (2) [US-343] · 0,5 d
- [x] T782 [Back] `permisos.puede_ver_tablero()` en `app/permisos.py`, usada solo en `app/rutas/tablero.py:62`, con pruebas de la cuenta PROFESOR activa (200), la inactiva (403) y las rutas 17, 20 y 29, que siguen en 403 para el profesor. El 403 del profesor de `tests/aceptacion/pasos/test_tablero_de_la_coordinacion_feature.py:210-214` pasa a 200 con sus secciones (2) [US-343] · 0,3 d
- [x] T783 [Back] `secciones[].profesores` vacía para el PROFESOR, con la sección compartida como prueba de que no aparece el otro nombre, y la coordinación con los dos nombres como hoy (2) [US-343] · 0,2 d
- [x] T784 [Back] `indicadores[]` con `carrera`, `so`, `pi`, `so_descripcion` y `pi_descripcion` por combinación de carrera de la carga, versión de catálogo, SO y PI, y `indicador` en cada fila, sin quitar `filas[].so_descripcion`. Pruebas de un mismo código de PI en AMB e IND, de un PI sin descripción y del orden estable (2) [US-344] · 0,5 d
- [x] T785 [Back] Tope de 4,0 MB del cuerpo serializado con el 413 y su texto, con la prueba que baja el tope, y la de un cuerpo justo debajo (2) [US-344] · 0,3 d
- [x] T786 [Back] El paso de los vectores de `test_tablero_de_la_coordinacion_feature.py:302-307` corre `faltan_para_la_meta` contra `alumnos_para_la_meta()` con `ABET_FRONT_RAIZ` y deja de exigir `promedio` y `porcentaje_de_secciones` (2) [US-346] · 0,2 d
- [x] T787 [Back] Pasos de pytest-bdd de `ruta_28_del_profesor.feature` e `indicadores_de_la_ruta_28.feature`, su enlace en `test_la_spec_026_…` y la suite entera, con las cifras de partida de `develop` más las nuevas (2) · 0,5 d

## Fase 3 · Front (PR 3)

- [x] T790 [Front] Semillas de `tests/respuestas_tablero.ts` con dos secciones del mismo profesor en un curso y periodo, una sección sin profesor, una compartida, una carrera de quince secciones con once profesores en tres cursos, filas de dos periodos y filas con metas distintas, todo inventado [US-348] [US-349] [US-351] · 0,4 d
- [x] T791 [Front] `tipos.ts` y `api.ts` con `indicadores[]` e `indicador`, tolerantes a un Back sin ellos [US-344] [US-360] · 0,2 d
- [x] T792 [Front] `vistaDelTablero(usuario)` en `src/servicios/rotulos.ts`, los guardianes y el menú de `src/App.tsx` por vista, los títulos de AD-453 y P10 con «Las competencias son de la coordinación de la carrera.» para el profesor y la coordinación del curso [US-345] · 0,5 d
- [x] T793 [Front] Módulo puro `src/servicios/piezas_del_tablero.ts` que arma las piezas de cada vista como datos, con la regla de un solo profesor (AD-441), los faltantes (AD-442), el orden (AD-444), las metas distintas (AD-445), los títulos con la conclusión, «calificaciones» o «alumnos» y el PI único, y pruebas de unidad por cada fila de la tabla de textos del plan [US-346..US-359] · 1,5 d
- [x] T794 [Front] Componentes en SVG propio de `src/componentes/tablero/`, que son la barra con marca de la tarjeta, las barras horizontales con fila de nivel 0 o 1 y marca de la meta, la línea con marcadores y rótulo de dato, los gráficos pequeños y el globo propio de SO y PI con el puntero y el foco (AD-451) [US-347] [US-350] [US-360] [US-361] · 1,2 d
- [x] T795 [Front] P8 por vista en `src/pantallas/ResumenCurso.tsx`, para el profesor, curso con varios profesores, curso con uno, carrera sin curso elegido con cursos y SO, y carrera con un curso elegido [US-346] [US-348] [US-349] [US-351] [US-352] [US-353] · 0,8 d
- [x] T796 [Front] P9 por vista en `src/pantallas/HistoricoPorProfesor.tsx`, con la línea única del profesor y del curso con un profesor, y los gráficos pequeños del curso y de la carrera [US-347] [US-350] · 0,5 d
- [x] T797 [Front] P10 de la carrera en `src/pantallas/CompetenciasPorNivel.tsx`, con una sola pieza de barras por nivel y competencia [US-354] · 0,3 d
- [x] T798 [Front] El riel de mosaicos de cada vista, la leyenda del estado una vez, la leyenda «Competencias y Student Outcomes» solo en la carrera (J-209) y los estados vacíos de AD-446, una vez en el lienzo [US-345] [US-356] · 0,5 d
- [x] T799 [Front] Retiro de Promedio Nota, % Profesores Aprobados y Alumnos Aprobados y Desaprobados, de sus vectores, de sus pruebas y de los componentes que quedan sin usos (AD-443) [US-355] · 0,3 d
- [x] T800 [Front] La prueba de redundancia sobre el modelo de cada vista, con la meta como única repetición permitida, y la de las piezas prohibidas por vista en el DOM (AD-448) [US-355] · 0,3 d
- [x] T801 [Front] Accesibilidad, con la tabla oculta de cada pieza con su estado y sus faltantes, el orden del foco, el contraste de cada token sobre su fondo y la página sin desplazamiento lateral a 375 px [US-361] · 0,4 d
- [x] T802 [Front] Las pruebas de hoy del tablero al día (`tests/tablero/`, `tests/spec011/`, `tests/App.test.tsx` y los títulos que lee el Back), con cada cambio nombrado en el PR, y `docs/01-arquitectura/frontend.md` con las vistas · 0,4 d

## Fase 4 · Back (PR 4)

- [x] T805 [Back] Los `.feature` de pantallas de la spec 011 con los títulos nuevos del Front, `tests/aceptacion/pasos/test_pantallas_del_tablero_feature.py` al día y el retiro de `filas[].so_descripcion`, con su prueba de claves cerradas. Se fusiona justo después del PR (3) (4) [US-344] · 0,5 d

## Fase 5 · Humo y juez

- [x] T815 [Back] Modo `--humo-026` de `scripts/api_local.sh` con `db/datos/humo_026_inventado.sql`, que suma las cuentas de las cuatro vistas (profesor, curso de varios profesores, curso de uno y carrera) a las filas del humo del tablero de hoy · 0,3 d
- [x] T820 [Front] Humo con Playwright `e2e/humo_026.spec.ts` sobre `--humo-026`, que recorre las cuatro vistas a 375 px y a 1366 px, el profesor sin nombres, secciones ni cursos ajenos en la pantalla ni en la respuesta, el porcentaje con nivel 3 o 4 cruzado con la ruta 20 (AD-450), ninguna pieza prohibida por vista y el globo con el foco (SC-165) [US-343] [US-345] [US-355] [US-361] · 0,7 d
- [x] T821 [Front] Juez a ciegas de otro proveedor que solo ve las capturas de las cuatro vistas a 1366 px, con sus hallazgos corregidos o anotados, fuera de git en `notas_spec026/juez/` (SC-164) · 0,3 d
- [x] T822 [Front] Los humos de hoy del tablero (`humo_tablero.spec.ts`, cuyo 403 del profesor de `:304-312` pasa a su vista, `p8_cajas_pi_y_profesor.spec.ts`, `p9_p10_cajas_pi.spec.ts` y `tablero_segmentadores.spec.ts`) al día y en verde antes de publicar · 0,2 d

## Fase 6 · Cierre

- [x] T830 [Back] `audit.md` con historia, escenario, prueba y resultado, y la Verification fechada de las reglas de T775 · 0,5 h
- [x] T831 [Back] [Front] Revisión del código por otro proveedor, solo lectura, con sus hallazgos corregidos o anotados · 0,5 h
- [x] T832 [Back] [Front] MEMORIA.md, CHANGELOG y la versión siguiente en los dos repos, notas en `notas_spec026/` y el mensaje simple a Jefferson · 0,3 h

## Fase 7 · Publicación

- [x] T840 [Back] Release a `main` con su tag tras el merge verificado y Production comprobada con un profesor inventado del humo, sin claves (SC-166) · 0,5 h
- [x] T841 [Front] Release a `main` con su tag y Production comprobada con `herramientas_neon/comprobar_produccion_sin_claves.sh` y el bundle con las tres vistas · 0,5 h
- [ ] T850 [Jefferson] J-209 (la leyenda «Competencias y Student Outcomes») y J-210 (el orden de los profesores en P8). Si alguna cambia, su texto y su prueba cambian antes de T840 · 0,1 h · **Vigente**. El responsable del proyecto tiene pendiente confirmar la leyenda de J-209 y el orden de P8 de J-210.

## Fase 8 · Enmienda del 2026-12-24 (ABET-15, US-399)

- [x] T997 [Back] La regla del filtro de curso de la coordinación con más de un curso, US-399 con `curso_elegido_de_la_coordinacion.feature` (18 escenarios, y el 19 desde el cierre, todos delegados a Vitest), FR-388 a FR-390, SC-187, AD-510 a AD-512, R26-063 a R26-065, BR-RESULTADOS-26, la nota de la spec 009 y el registro del archivo en `tests/aceptacion/pasos/test_lectura_gherkin_es.py` [US-399] · 0,3 d · Hecha el 2026-12-24 (PR de ABET-15 del Back). Comprueba que la ruta 28 trae los cursos y que el R-18 se autoriza curso por curso, sin código nuevo en el Back.
- [ ] T998 [Front] Pruebas primero, vistas fallar, de los 18 escenarios de US-399 en `tests/spec026/piezas_del_tablero.test.ts` y `tests/tablero/`, y después `mosaicosDe()` con «curso» primero en P8 y P9 de la vista CURSO si `secciones[]` trae más de una asignatura [US-399] · 0,3 d · Hecha el 2026-12-24 (PR 205 del Front, 416e8dd). Constancia: `tests/tablero/curso_elegido_de_la_coordinacion.test.tsx` y `tests/spec026/piezas_del_tablero.test.ts` traen los 18 títulos de los escenarios, y `mosaicosDe()` pone «curso» primero en P8 y P9 de la vista CURSO si `secciones[]` trae más de una asignatura. Las pruebas de hoy de la vista CURSO no cambian.
- [ ] T999 [Front] P8 y P9 con el curso elegido de la coordinación del curso. La memoria del tablero y el curso de P7 lo respetan, la barra de `ResumenCurso.tsx` ofrece «Ver el R-18 del curso» con la condición de hoy, y el curso ajeno de la dirección da el texto de `CursoSinCargas` sin riel [US-399] · 0,3 d · Hecha el 2026-12-24 (PR 205 del Front, 416e8dd, y PR 206, 345a318). Constancia: `TableroPorRol.tsx` limpia profesor y sección al quitar el curso, y `PantallaDelTablero.tsx` descarta el curso de la dirección que la respuesta no trae cuando la carrera ya está elegida, de modo que `CursoSinCargas` sale solo sin carrera elegida (escenario 19, AD-512).
- [ ] T1000 [Front] La tabla «Qué ve cada cuenta» de `design-system/abet-ulima/pages/tableros.md`, `docs/03-api/contrato.md` (sin campo nuevo, solo la nota) y la suite entera, con el humo 026 sin cambio [US-399] · 0,2 d · Hecha el 2026-12-24 (PR 205 del Front, 416e8dd). Constancia: la tabla de `tableros.md` y la nota de `contrato.md` cambian sin campo nuevo. El humo no se corrió, lo corre QA ABET antes de publicar.
- [ ] T1001 [Back] Las filas de US-399 en `audit.md` de la spec 026 y la Verification fechada de BR-RESULTADOS-26, cuando T998 a T1000 estén fusionadas [US-399] · 0,2 h · Hecha el 2026-12-24 (PR de cierre de ABET-15 del Back). Constancia: `audit.md` trae las filas de US-399, y `resultados.spec.md` la Verification fechada de BR-RESULTADOS-26 y el escenario 19.

## Estimación

Back, 3 días entre T781 y T805. Front, de 7 a 8 días entre T780 y T802. Humo y juez, 1,5 días entre T815 y T822. Cierre y publicación, unas 2,5 h. La suma de las tareas da 12,1 días sin el cierre (3 del Back, 7,6 del Front y 1,5 del humo), dentro de los 11,5 a 12,5 días del crítico de arquitectura.

Enmienda del 2026-12-24 (ABET-15). Suma 0,8 días al Front (T998 a T1000) y 0,3 días al Back (T997 y T1001), y no cambia las estimaciones anteriores.
