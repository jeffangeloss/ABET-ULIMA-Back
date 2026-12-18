# Tasks: Mi siguiente paso

**Input**: spec.md, plan.md · **Estado al 2026-12-17**: spec aprobada con la fusión del PR #179 del Back (01:45), contrato y MASTER.md en el PR #165 del Front y el Back de la entrega 1 en `feat/025-mi-siguiente-paso`. Al 2026-12-17 09:28, la entrega 1 está en Production con el Back 0.20.0 (b1ff244, PR #183) y el Front 0.20.0 (e8cdb95, PR #167), y la entrega 2 empieza en T720.

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es la base y `[Jefferson]` marca lo que solo él decide o hace. Cada tarea de código empieza con su prueba, vista fallar, y termina con la prueba que debe pasar y la que no debe pasar. Las tareas de la entrega 1 van de T620 a T716, y las de la entrega 2 de T720 a T759.

## Fase 0 · Descubrimiento

- [x] T620 Contexto con el plan de producción de la V7 y los hechos verificados (lectura de solo lectura de Production del 2026-12-17), 24 candidatas desde cuatro ángulos (C-01 a C-05, C-10 a C-23 y C-30 a C-34), tres lentes y la crítica de arquitectura, fuera de git en `notas_spec025/` · 2026-12-17
- [x] T621 `revision-historias.md`, `spec.md`, `plan.md`, este archivo y los 23 `.feature` [US-320..US-342] · 2026-12-17
- [x] T622 [Back] Registro de los 23 `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py` y la prueba `test_la_spec_025_trae_sus_escenarios_con_su_historia_y_su_corte` · 0,3 h · hecho el 2026-12-17
- [x] T623 [Jefferson] Aprobación por la fusión del PR de la spec, con D-122 y J-200 a J-205 en su valor provisional y la autorización global · 0,1 h · hecho el 2026-12-17 01:45 con la fusión del PR #179 del Back

## Fase 1 · Contrato

- [x] T624 [Back] BR-ACCESO-29 y el cambio fechado de BR-ACCESO-17 (J-200) y de la enmienda de J-46 en `specs/features/acceso/acceso.spec.md`; BR-PERIODO-09 en `specs/features/periodo/periodo.spec.md`; la enmienda fechada de J-46 (J-201) en `specs/007-experiencia-por-cuenta/spec.md` y la del Camino en `specs/008-ciclo-quimica-industrial/spec.md`; las filas R25-001 a R25-053 en `specs/020-textos-sin-ia/textos.md` [US-320] [US-321] [US-329] [US-330] · 0,5 h · hecho el 2026-12-17 en el PR de la spec
- [x] T625 [Front] `docs/03-api/contrato.md` §24 con `r17` y `cambios_sin_declarar` de la ruta 4 (`null` donde la cuenta no sube, `REPEATABLE READ, READ ONLY`) y `coordina_en_periodo_vigente` de la ruta 2 en §4 y §15.3, y su índice en `docs/specs/api-contracts.md`. PR propio que entra antes que el del Back (AD-430) [US-320] [US-321] · 0,5 h · hecho el 2026-12-17 en el PR #165 del Front, fusionado a las 01:03
- [x] T626 [Front] `design-system/abet-ulima/MASTER.md` con la tarjeta «Ahora», «Después le toca», el sombrero, el Camino de 4 pasos con «Puede descargarlo» sin marca, el conteo del menú con cifras tabulares y ancho fijo y la excepción a T10 de «Declarar el R-17» junto a «Guardar declaración» (AD-419), pasado por `ui-con-nombre` y `ui-ux-pro-max`, en el mismo PR de T625 [US-322] [US-328] [US-330] · 0,5 h · hecho el 2026-12-17 en el PR #165 del Front

## Fase 2 · Back de la entrega 1

- [x] T630 [Back] `cursos_que_coordina(conn, usuario, periodo)` en `app/permisos.py` con la condición de `_ESCRIBE_EL_CURSO` y el periodo, en una consulta, con pruebas de una fila de asignatura del periodo, una de otro periodo, una de carrera, un PROFESOR y dos filas del mismo curso [US-321] · 0,5 h · hecho el 2026-12-17 en `feat/025-mi-siguiente-paso`
- [x] T631 [Back] POST y GET `/api/sesion` y la ruta 27 `POST /api/activacion` con `coordina_en_periodo_vigente`, y las pruebas de claves cerradas de `tests/test_api_sesion.py` y `tests/test_api_activacion.py` al día [US-321] · 0,5 h · hecho el 2026-12-17 en `feat/025-mi-siguiente-paso`
- [x] T632 [Back] Ruta 4 con `r17` y `cambios_sin_declarar` en las secciones con `puede_subir`, `null` en las demás, en `REPEATABLE READ, READ ONLY`, con `avance.disponibilidades()`, `avance.cargas_provisionales()` y una consulta para los cambios, y la prueba de claves cerradas de `tests/test_api_secciones.py` al día. Antes, una prueba compara la ruta 4 y la 17 sobre la sección que dicta la coordinación [US-320] · 1,5 h · hecho el 2026-12-17 en `feat/025-mi-siguiente-paso`
- [x] T633 [Back] Modo `--humo-025` de `scripts/api_local.sh` con `db/datos/humo_025_inventado.sql`, que suma a `--humo-022` la fila de `coordinacion.curso` en `acceso.docente_seccion` y las cuentas de los cinco perfiles de la medición, y `tests/test_humo_022.py` al día si cambia la lista de cuentas [US-322] [US-329] · 1 h · hecho el 2026-12-17 en `feat/025-mi-siguiente-paso`
- [x] T635 [Back] Pasos de pytest-bdd de `ruta_4_con_r17.feature` y `ruta_2_cursos_que_coordina.feature`, el enlace de sus escenarios en `test_la_spec_025_…` y la suite entera, con las cifras de partida de `develop` más las nuevas · 1 h

## Fase 3 · Front de la entrega 1

- [x] T640 [Front] `tipos.ts` y `api.ts` con `r17` y `cambios_sin_declarar` de la ruta 4 y `coordina_en_periodo_vigente` de la ruta 2, opcionales para tolerar un Back sin ellos [US-320] [US-321] · 0,3 h
- [x] T641 [Front] `src/servicios/lo_completo.ts`, que saca de `AnalisisPorIndicador.tsx` `textosIniciales`, `hayCatalogo` y `estadoDelPi`, con las pruebas de P4 de las specs 017 y 022 sin cambios (AD-415) [US-322] · 1 h
- [x] T642 [Front] `src/servicios/siguiente_paso.ts`, puro: los pasos del R-17 y del R-18 (FR-278 y FR-279), el orden (FR-280), los textos de R25-001 a R25-053, la regla de «también» (FR-284), la espera, el fin y el conteo (FR-289), con pruebas de unidad por cada fila de la tabla [US-322..US-326] [US-328] · 3 h
- [x] T643 [Front] `src/pantallas/MiSiguientePaso.tsx` (P13) con la tarjeta «Ahora», «Después le toca», la espera, el fin con `EnlaceR17`, el vacío, el error con reintento y el pie, y las pruebas de `tests/spec025/` de esos `.feature` [US-322..US-326] · 3 h
- [x] T644 [Front] `App.tsx` y `precarga.ts` con `#/siguiente` en `RUTAS_FIJAS`, `pantallaInicial` con P13, `recursosDeLlegada` con las rutas 4 y 8, el menú con «Mi siguiente paso» primera y su conteo, y el olvido de la ruta 4 tras el primer guardado con cambios (FR-290) [US-327] [US-328] [US-329] · 2 h
- [x] T645 [Front] `src/componentes/CaminoDePasos.tsx` y P2 con el Camino de 4 pasos, la marca «Ahora» solo en la sección del primer pendiente y «Puede descargarlo» sin marca [US-330] · 1,5 h
- [x] T646 [Front] La línea del paso y el Camino en P3, P4 y P12, y `#/cargas/{id}?paso=2|3` con el foco en el primer PI que falta o en «Guardar declaración» [US-331] [US-334] · 1,5 h
- [x] T647 [Front] Los avisos de antes y después de declarar en P4 y P12 (FR-295 y FR-296) [US-332] [US-333] [US-334] · 1 h
- [x] T648 [Front] Las pruebas de FR-301 al día, con su cambio nombrado en el PR: `tests/App.test.tsx`, `tests/spec014/identidad_visual.test.tsx`, `tests/spec008/avance_del_curso.test.tsx`, `tests/spec009/resumen_del_curso.test.tsx`, `tests/spec019/arranque_y_llegada.test.tsx`, `tests/spec019/precarga_del_menu.test.tsx`, `tests/spec018/activar_y_entrar.test.tsx` y `ingresar` de `e2e/comun.ts`, y las de `sistema_visual.feature` de la spec 008 que nombran el camino de dos pasos [US-329] [US-330] · 1 h
- [x] T649 [Front] `docs/01-arquitectura/frontend.md` con P13 y la llegada, y la guía de capacitación si nombra la llegada a P2 · 0,3 h

## Fase 4 · Humo y medición de la entrega 1

- [x] T700 [Front] Humo con Playwright `e2e/humo_025.spec.ts` sobre `scripts/api_local.sh --humo-025`: P13 del profesor y de la coordinación que dicta a 375x812 y a 1100 px, una sola marca «Ahora» y un solo botón principal por pantalla, ningún texto con fecha, el botón principal visible sin desplazar a 375x812, el conteo antes y después de declarar, ningún texto para actuar bajo 16 px y el alto de la cabecera del Director a 375 px (SC-158) [US-322] [US-328] [US-329] · 2 h
- [x] T701 [Front] Medición de los cinco perfiles (`profesor`, `prof_coord`, `coord_curso`, `coord_carrera` y `dir_doble`) en el mismo clúster, con capturas y la tabla de lo que ve cada perfil en `notas_spec025/medicion/`, fuera de git (SC-159, AD-426) · 1 h
- [x] T702 [Front] Los humos de hoy que pasan por `ingresar` corren con la llegada nueva antes de publicar · 0,3 h
- [x] T703 [Front] J-206 y J-207 (2026-12-17): una sola función del conteo «{l} de {t} sección o secciones con R-17 listo.» para P7, P12 y la espera de P13, donde hoy `conteoR17()` de `src/pantallas/Avance.tsx:107` pone el singular y `esperaDelCurso()` de `src/servicios/siguiente_paso.ts:306` arma su propia copia sin él, y la razón del paso 2 del R-18 de R25-022 en singular con una sola sección, con las pruebas de los dos escenarios nuevos y la del humo [US-323] [US-325] · 0,5 h

## Fase 5 · Cierre de la entrega 1

- [x] T710 [Back] `audit.md` con historia, escenario, prueba y resultado de la entrega 1, y la Verification fechada de BR-ACCESO-29 y BR-PERIODO-09 · 0,5 h
- [x] T711 [Back] [Front] Revisión del código por otro proveedor, solo lectura, con sus hallazgos corregidos o anotados · 0,5 h
- [x] T712 [Back] [Front] MEMORIA.md, CHANGELOG y versión 0.20.0 en los dos repos, notas en `notas_spec025/` y el mensaje simple a Jefferson · 0,3 h

## Fase 6 · Publicación de la entrega 1

- [x] T715 [Back] PR a `develop`, release a `main` con su tag tras el merge verificado y Production comprobada con las claves nuevas · 0,5 h
- [x] T716 [Front] PR del código a `develop`, release a `main` con su tag y Production comprobada con `herramientas_neon/comprobar_produccion_sin_claves.sh` y el bundle con P13 (SC-160) · 0,5 h

## Fase 7 · Entrega 2

- [ ] T720 [Back] V1_22 con la tabla de descargas (FR-302), el rol de la aplicación con INSERT y SELECT y la consulta de control nueva de `db/pruebas/pruebas.sql` con su aviso «ok QNN», con pruebas antes de la migración [US-335] [US-336] · 1,5 h
- [ ] T721 [Base] `herramientas_neon/migrar_022.sh`, fuera del repo, que corre V1_22 en Neon develop y después en la principal desde el Windows de Jefferson (`ssh windows-worker`), con respaldo previo y la consulta de control en 0 filas (FR-307) · 1 h
- [ ] T722 [Back] Las rutas 7 y 22 escriben la fila en la misma transacción del archivo y responden 500 sin archivo si el INSERT falla; la ruta 19 no escribe (FR-303) [US-335] [US-336] · 1 h
- [ ] T723 [Back] `descargado` en `r17` de las rutas 4 y 17 y en la ruta 29 (FR-304) [US-337] · 1 h
- [ ] T724 [Front] Contrato §24 al día con la entrega 2, en un PR que entra antes que el del Back · 0,3 h
- [ ] T730 [Front] El paso 4 pendiente «Declarado. Falta descargarlo.», su descarga en un clic, «Hecho» y el conteo (FR-305) [US-338] · 1,5 h
- [ ] T731 [Front] La llegada de la coordinación del curso que no dicta (enmienda de J-201) [US-339] · 1 h
- [ ] T732 [Front] La tarjeta de la coordinación de la carrera y la sección «La carrera» [US-340] [US-341] · 2 h
- [ ] T733 [Front] La llegada del Director con sus tres papeles [US-342] · 1 h
- [ ] T735 [Back] Pasos de pytest-bdd de `registro_de_descargas_r17.feature`, `registro_de_descargas_r18.feature` y `lo_descargado.feature`, su enlace en `test_la_spec_025_…` y la suite entera · 1 h
- [ ] T740 [Front] Humo con Playwright de la entrega 2: descarga desde P13 y P4, el paso 4 que pasa a «Hecho», la llegada de la carrera y la del Director [US-338..US-342] · 1,5 h
- [ ] T745 [Back] [Front] `audit.md` de la entrega 2, Verification fechada, revisión por otro proveedor, MEMORIA, CHANGELOG, versión 0.21.0 y mensaje a Jefferson · 1 h
- [ ] T750 [Front] [Back] Publicación de la entrega 2 en el orden de la fase 6, después de T721 en las dos ramas de Neon · 1 h

## Fase 8 · Enmienda del 2026-12-18 (acceso al R-18)

Los botones al R-18 de P13 y de P7 y la descarga arriba en P12 (US-381 a US-383), en el orden de AD-430. Es trabajo del Front, que sale como 0.21.1, y el Back recibe solo documentos. Las tareas van de T950 a T960, después de T941 de la spec 027.

- [x] T950 [Front] `design-system/abet-ulima/MASTER.md` con la nota fechada del bloque de P13, del botón fijo de P7 y de la descarga arriba en P12, que dice en la fila «Camino al R-18» que *Error Recovery* se cumple con el botón de la cabecera (AD-476), dentro de la sección de la spec 025 y nunca en la línea 1, pasada por `ui-con-nombre` y `ui-ux-pro-max`; y los documentos que describen el botón retirado o la llegada sin el bloque nuevo, `docs/03-api/contrato.md:2040`, `docs/01-arquitectura/frontend.md:672` y `:934-939` y `docs/capacitacion/guia_quimica.md:173` [US-381] [US-382] [US-383] · 0,5 h
- [x] T951 [Back] La enmienda en `spec.md` (Clarifications, US-381 a US-383, Edge Cases, FR-346 a FR-349, líneas fechadas de FR-284 y FR-296, nota de US-339, SC-175 y SC-176, J-214 a J-216 y AD-475 a AD-482), `revision-historias.md`, los tres `.feature`, `plan.md`, este archivo, R25-054, R25-055 y el retiro de R24-017 en `specs/020-textos-sin-ia/textos.md`, las líneas fechadas de US-318, FR-269, FR-270 y SC-155 y los escenarios de `pantalla_zip_por_so_en_p7.feature` de la spec 024, las tres filas marcadas «título enmendado el 2026-12-18» con su sección fechada en `specs/024-entregables-por-so/audit.md`, la nota de `specs/022-r18-oficial/spec.md:72` y `tests/aceptacion/pasos/test_lectura_gherkin_es.py` con los tres archivos nuevos [US-381] [US-382] [US-383] · 1 h · escrito el 2026-12-18 en la copia de trabajo de `docs/025-acceso-al-r18`, sin commit, y la marca la pone el líder al commitear con MEMORIA.md
- [x] T952 [Front] Pruebas primero de `cursosSinControl` y `A_LA_VISTA` en `src/servicios/siguiente_paso.ts`, vistas fallar, con los casos de unidad de US-381 (el cuarto pendiente, el paso 1 por bloqueo, el vacío, el 409 o 403 y la carrera con la fila de un curso) y la regla de «también» con dos cursos [US-381] · 0,5 h
- [x] T953 [Front] `cursosSinControl` en `src/servicios/siguiente_paso.ts`, su cálculo en `cargarLaLlegada` de `src/servicios/pendientes.ts` después de la ruta 17 y el bloque de P13 en `src/pantallas/MiSiguientePaso.tsx` entre la llegada y «Ver todas mis secciones», solo con la llegada cargada, con las pruebas de `r18_desde_p13.feature` en `tests/spec025/` y la fila de R25-054 y R25-055 en «Textos de P13» de `tests/spec025/siguiente_paso.test.ts` [US-381] · 1,5 h
- [x] T954 [Front] El botón fijo de P7 en la cabecera de cada tarjeta de `src/pantallas/Avance.tsx`, el retiro del botón bajo el error y de `codigosDelR18`, las pruebas de `r18_desde_p7.feature` y los escenarios renombrados de `pantalla_zip_por_so_en_p7.feature` en `tests/spec024/zip_exige_r18_en_p7.test.tsx` [US-382] · 1 h
- [x] T955 [Front] La región de la descarga del R-18 antes de `AnalisisDelCursoPorIndicador` en `src/pantallas/AnalisisDelCurso.tsx`, el aviso sin «Puede volver a descargarlo desde Mis secciones.» en P12 y las pruebas de `r18_declarado_en_p12.feature`, con las de P4 sin cambios [US-383] · 1 h
- [x] T956 [Front] Los e2e de los escenarios `@playwright`, `e2e/humo_025.spec.ts` con un paso de todo declarado y una ayuda `declararR18`, la medida de la cabecera de P7 a 375, 1100 y 1920 px y los humos `e2e/humo_zip.spec.ts`, `e2e/humo_zip_por_so.spec.ts` y `e2e/humo_zip_sin_declarar.spec.ts` al día con el botón de la cabecera [US-381] [US-382] [US-383] · 1,5 h
- [x] T957 [Front] Medición de SC-175 y SC-176 en el clúster desechable de `--humo-025`, con la tabla de botones al R-18 por perfil en P13 y en P7, la posición de «Descargar el R-18» a 375x812 y a 1100 px y las capturas en `notas_r18_acceso/medicion/`, fuera de git · 1 h
- [x] T958 [Back] [Front] Revisión del código por otro proveedor, solo lectura, con sus hallazgos corregidos o anotados · 0,5 h
- [x] T959 [Back] [Front] Cierre con la sección de la enmienda en `audit.md`, la corrida de los tres escenarios renombrados en la sección «Enmienda del 2026-12-18 de la spec 025» de `specs/024-entregables-por-so/audit.md`, MEMORIA.md y CHANGELOG del Front con la versión 0.21.1, y el mensaje simple a Jefferson · 0,5 h
- [ ] T960 [Front] Publicación del Front 0.21.1 con `herramientas_neon/publicar_0211.sh`, y comprobación de Production sin claves con un literal propio de la versión, «Ver también el R-18 del curso», escrito entero en el código · 0,5 h
