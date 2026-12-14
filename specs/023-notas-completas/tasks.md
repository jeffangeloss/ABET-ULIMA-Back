# Tasks: Notas completas, la celda de PI vacía rechaza la fila

**Input**: spec.md, plan.md · **Estado al 2026-12-10**: spec en borrador para aprobación en `docs/023-notas-completas` del Back, sin commit. Se aprueba con la fusión de su PR hacia `develop`, con la autorización global de Jefferson. Cada tarea lleva su estimación en horas, y las pendientes suman 26,6

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es la base (migraciones, `db/datos/`, `db/pruebas/` y Neon) y `[Jefferson]` marca lo que solo él decide. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar. Toda escritura en una rama de Neon corre desde el Windows con `en_windows.py`, nunca desde la Mac.

## Fase 0 · Descubrimiento

- [x] T390 Contexto con el pedido de Jefferson y los hechos verificados, 32 candidatas desde cuatro ángulos, tres lentes y la crítica de arquitectura, fuera de git en `notas_spec023/` · 2026-12-10
- [x] T391 `revision-historias.md`, `spec.md`, `plan.md`, este archivo y los cuatro `.feature` [US-289..US-299] · 2026-12-10
- [x] T392 [Jefferson] Aprobación por la fusión del PR de la spec, con J-178 a J-180 en su valor provisional y la autorización global · 0,1 h · 2026-12-11 (00:43, merge del PR #127)

## Fase 1 · Contrato

- [x] T400 [Back] Cambio fechado de BR-CARGA-15 y BR-CARGA-21 nueva en `specs/features/carga-export/carga-export.spec.md`, cambio fechado de BR-R17-05 en `specs/features/r17/r17.spec.md` y cambio fechado de BR-MEJORA-15 en `specs/features/mejora/mejora.spec.md` [US-289] [US-294] [US-295] [US-298] · 2026-12-10, escritos antes del código
- [x] T401 [Front] Cambio fechado de BR-CARGA-15 y de la tabla de motivos en `docs/03-api/contrato.md` (líneas 273 y 328 en bd8457c) y de `docs/01-arquitectura/frontend.md` (líneas 404, 420 y 819), sin tocar las partes que cambia `feat/022-r18-oficial` [US-289] [US-291] [US-292] · 2026-12-11
- [x] T402 [Back] Registro de los cuatro `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con 27 escenarios y 40 casos, 22 en pytest-bdd y 5 con `@delegado_a_vitest`, y `@spec023` y `@corte1` en cada escenario [US-289..US-299] · 2026-12-11
- [x] T403 [Front] Los tres textos nuevos pasan por `ui-con-nombre`, `ui-ux-pro-max` y el MASTER.md del Front, sin tokens nuevos [US-291] [US-292] · 2026-12-11
- [x] T404 [Back] Cambio fechado de G1-147 y filas nuevas del mensaje y del consejo en `specs/020-textos-sin-ia/textos.md`, con el registro sin IA de la spec 020, y la fila de la línea vieja de «Antes de subir» al día, con cambio fechado, en `specs/007-experiencia-por-cuenta/aceptacion/antes_de_subir.feature` y `specs/020-textos-sin-ia/aceptacion/nivel_en_p3_y_constancia.feature` [US-290] [US-291] [US-292] · 2026-12-11

## Fase 2 · Base

- [x] T410 [Base] Casos de `db/pruebas/pruebas.sql` primero (NIVEL_VACIO y NO_SE_ADMITE aceptados; OTRO_MOTIVO, OTRO y NO_SE_ADMITE en PENDIENTE rechazados, con los avisos «ok A» siguientes libres), vistos fallar en V1_18, y después `db/migration/V1_20__notas_completas.sql` con las dos restricciones y el `COMMENT ON COLUMN abet.rechazo_fila.motivo`, sin datos; `bash db/pruebas/correr_pruebas.sh` en el clúster desechable [US-296] · 2026-12-11
- [x] T411 [Base] Rama `WHEN 'NO_SE_ADMITE' THEN k.pct_sobre_total` en `R__vista_r17_por_pi.sql` y su `COMMENT ON VIEW`, con la prueba de la vista primero [US-295] · 2026-12-11
- [x] T412 [Base] `db/datos/regla_3_notas_completas.sql`, en seco por defecto y con `-v aplicar=1`, con la comprobación de V1_20 y de BORRADOR, la marca de entorno de BR-PERIODO-08, la huella para la rama principal y sus avisos, probado en la base desechable con los escenarios de US-297 [US-297] · 2026-12-11
- [x] T413 [Base] Escenario de V1_20 sobre una base en V1_18 con una carga publicada, que conserva sus 33 mediciones CALIFICADO y su conjunto [US-296] · 2026-12-11

## Fase 3 · Back

- [x] T420 [Back] Rama `feat/023-notas-completas` desde `develop` (AD-370). Pasos nuevos y ampliados de los `.feature`, que son la base hasta V1_20, la copia con dos cambios (la celda vacía de una fila y «Needs Grading» de otra), el conjunto en AMB e IND con el trato del escenario, el cambio de trato de un conjunto, las aserciones de mediciones sin SIN_EVIDENCIA, de rechazos por motivo, del texto del código y de la vista por PI, y `conjunto_aprobado()` de `tests/cargas_de_prueba.py` con el trato como parámetro [US-289..US-299] · 2026-12-11
- [x] T421 [Back] Pruebas y después el campo booleano de `ContextoSeccion` con valor por defecto falso y la lectura de TRATO_SIN_EVIDENCIA en `_seccion()`, con todos los llamadores de `validar()` sin cambio de conducta [US-289] [US-293] · 2026-12-11
- [x] T422 [Back] Pruebas y después `Motivo.NIVEL_VACIO` y `_nivel` con el contexto, el paso 4 del docstring de `validacion.py` al día, y la prueba de que `_MOTIVOS_DE_NIVEL` no cambia y el aviso PUNTAJE_MAXIMO_DISTINTO sigue [US-289] · 2026-12-11
- [x] T423 [Back] Pruebas y después `_DE_FILA["NIVEL_VACIO"]` en `abet_carga/constancia.py`, con la aserción de que ningún mensaje trae el código [US-290] · 2026-12-11
- [x] T424 [Back] Pruebas y después NIVEL_VACIO en el primer filtro de `_RECHAZOS` de `app/rutas/resultados.py`, con la lista cerrada de la ruta 13 sin cambios [US-298] · 2026-12-11
- [x] T425 [Back] Escenarios del reemplazo con una celda vacía y del mismo archivo con la regla nueva [US-299] · 2026-12-11
- [x] T426 [Back] Regresión de los escenarios de las specs 001, 003, 004, 005, 015, 017, 020 y 021 que suben una celda vacía, con `pytest -k` antes y después del cambio y la misma cuenta de aprobadas [US-293] · 2026-12-11
- [x] T427 [Back] `bash scripts/preflight.sh` y revisión de un modelo distinto del autor sobre el diff del Back [US-289..US-299] · 0,75 h · 2026-12-11, OpenCode (`opencode/deepseek-v4.1-flash-free`) y un workflow de Claude sin fallas altas, con los hallazgos y sus arreglos en `audit.md` («T427 · Revisión del Back por otros modelos») y `scripts/preflight.sh --staged` antes del commit

## Fase 4 · Front

- [x] T430 [Front] Rama `feat/023-notas-completas` desde `develop`. Pruebas en `tests/spec023/` y después la clave NIVEL_VACIO de `QUE_CORREGIR_FILA`, con `MOTIVOS_DE_NIVEL` y CORREGIR_SIN_FILAS_ACEPTADAS sin cambios [US-291] · 2026-12-11
- [x] T431 [Front] Pruebas y después la tercera línea de `LINEAS_FIJAS_ANTES_DE_SUBIR`, y las pruebas que copian el texto viejo (`tests/pantallas/SubirExport.test.tsx`, `tests/servicios/ayudas.test.ts`, `tests/spec013/` y `tests/spec020/nivel_y_siglas.test.tsx`) al día [US-292] · 2026-12-11
- [x] T432 [Front] `e2e/api_simulada.ts` con una carga que trae un rechazo NIVEL_VACIO [US-291] · 2026-12-11
- [x] T433 [Front] Revisión de un modelo distinto del autor sobre el diff del Front [US-291] [US-292] · 0,5 h · 2026-12-11, OpenCode (`opencode/deepseek-v4.1-flash-free`) sin hallazgos altos ni medios y con tres bajos de documentación, arreglados en el Front (3cd3fc1) y en FR-197

## Fase 5 · Pruebas

- [x] T440 [Back] Suite completa y `bash db/pruebas/correr_pruebas.sh`, con la cifra de partida de `develop` más las pruebas nuevas [US-289..US-299] · 2026-12-11
- [x] T441 [Front] `npm run build`, `npm test` y `npx playwright test`, con la cifra de partida de `develop` más las pruebas nuevas [US-291] [US-292] · 2026-12-11
- [x] T442 [Back] El R-17 de la 410 con R-2026-BORRADOR sale igual que antes, celda por celda, y `python scripts/matriz_cumplimiento.py --front <ruta del Front> --comprobar` sin huecos [US-294] · 2026-12-11
- [x] T443 [Base] En un clúster desechable con Flyway 13.9, una base en V1_20 que recibe después V1_19 hace fallar `migrate`, y una en V1_19 pasa a V1_20 sin migraciones ignoradas; el resultado queda en `audit.md` [US-296] · 2026-12-11

## Fase 6 · Auditoría

- [x] T450 [Back] `audit.md` con historia, escenario, prueba y resultado de los 27 escenarios, y la Verification fechada de BR-CARGA-15, BR-CARGA-21, BR-R17-05 y BR-MEJORA-15 [US-289..US-299] · 2026-12-11

## Fase 7 · Despliegue

- [x] T460 [Front] PR del Front hacia `develop` con el contrato, los textos y sus pruebas, antes que el del Back (AD-370) [US-291] [US-292] · 0,25 h · 2026-12-11, el PR #110 del Front entró a `develop` a las 14:11 (3fa6eff), antes que el PR #128 del Back a las 14:48 (7ac0582)
- [x] T461 [Base] Puerta de V1_19. El PR del Back entra a `develop` solo con `V1_19__analisis_del_curso.sql` ya en `develop`, y antes de migrar cada rama de Neon una consulta de solo lectura desde el Windows comprueba que `flyway_schema_history` trae la versión 1.19 con éxito; sin ella, la tarea se detiene [US-296] · 0,25 h · 2026-12-11, `develop` ya traía V1_19 y V1_19_1 cuando entró el #128, y `herramientas_neon/migrar_020.sh` leyó `flyway=1.19.1` antes de migrar la rama develop (14:48) y la principal (14:52)
- [x] T462 [Base] V1_20 en la rama develop de Neon desde el Windows, después de T461, y la consulta de solo lectura de las dos restricciones. Cambiar `R__vista_r17_por_pi.sql` hace que Flyway la vuelva a aplicar con `DROP VIEW ... CASCADE` y quite a `abet_app` el SELECT de `v_r17_por_pi`, así que la migración va con un guion como `herramientas_neon/migrar_018.sh`, que corre `crear_rol_app.sql` sin `APP_DB_CLAVE` después de `migrar_neon.sh`, y nunca con `flyway migrate` solo. La consulta de solo lectura comprueba también que `abet_app` tiene SELECT en `v_r17_por_pi` y en `v_tabla_maestra_pi` [US-296] · 0,5 h · 2026-12-11, con `herramientas_neon/migrar_020.sh develop` sobre 7ac0582: respaldo cifrado `develop_antes_v1_20_20261211T1448`, V1_20 a las 14:49 según el `installed_on` de Flyway, `crear_rol_app.sql` sin `APP_DB_CLAVE` y, en solo lectura, las dos restricciones, `select_app=true` y `flyway=1.20`, con Q01 a Q14, Q16 a Q24 y Q26 en 0
- [x] T463 [Base] `db/datos/regla_3_notas_completas.sql` en la rama develop de Neon desde el Windows, en seco y después con `-v aplicar=1`, y la consulta de SC-134 [US-297] · 0,5 h · 2026-12-11, con `herramientas_neon/sql_develop.sh` sobre 7ac0582: en seco `cambian:2,iguales:0`, guardado a las 14:50 y una segunda corrida en seco con `cambian:0,iguales:2`. SC-134 da AMB e IND en DEFINIDO con NO_SE_ADMITE y sus R-2026-BORRADOR en BORRADOR
- [x] T464 [Front] Humo de Playwright en la vista previa de `develop` (`e2e/humo_notas_completas.spec.ts`), que sube un export inventado con una celda vacía y ve el rechazo NIVEL_VACIO y su consejo en P4, y la línea nueva de «Antes de subir» en P3 (C-30) [US-289] [US-291] [US-292] · 1 h · 2026-12-11, en local con `scripts/api_local.sh --sin-https --quimica` y no en la vista previa, porque sus secciones 5643-3NN son reales de Química en capacitación y Vercel no tenía cupo; Playwright 1 de 1, con las capturas fuera de git en `notas_spec023/capturas/`
- [x] T465 [Base] V1_20 y el guion en la rama principal de Neon desde el Windows con la 0.12.0 de la spec 022 o después, con `-v principal=1` y la huella de la corrida en seco, y la consulta de SC-134. La migración va con el mismo guion de T462, que vuelve a correr `crear_rol_app.sql` sin `APP_DB_CLAVE` después de `migrar_neon.sh`, y la consulta de solo lectura comprueba que `abet_app` tiene SELECT en `v_r17_por_pi` y en `v_tabla_maestra_pi` antes de dar la tarea por hecha [US-296] [US-297] · 0,75 h · 2026-12-11, con `herramientas_neon/migrar_020.sh principal` sobre 7ac0582: respaldo cifrado `principal_antes_v1_20_20261211T1452` y V1_20 a las 14:52 según el `installed_on` de Flyway. `migrar_neon.sh` se detuvo en sus controles por Q22, la fila ya conocida hasta la T086 de la 016, y `DESDE_PASO=3` corrió `crear_rol_app.sql` sin `APP_DB_CLAVE` a las 14:54, con `select_app=true` y `flyway=1.20`. La regla 3 con `-v principal=1` dio en seco `cambian:2,iguales:0`, se guardó con esa huella a las 14:54 y una segunda corrida en seco dio `cambian:0,iguales:2`. SC-134 da AMB e IND en DEFINIDO con NO_SE_ADMITE y sus R-2026-BORRADOR en BORRADOR
- [x] T466 [Back] Informe de cierre con lo que cambia para Química en la vista previa (J-180), las cifras de las suites y la versión publicada [US-293] · 0,25 h Hecho el 2026-12-11 en la sección «T466 · Informe de cierre» de `audit.md`, con el Back 0.13.0 en Production desde las 15:41 y el Front 0.14.0 desde las 15:55, el humo sin claves de Production sin faltas a las 15:57:38, sin subir ningún export, y una consulta de solo lectura de las 15:59 sin mediciones SIN_EVIDENCIA ni cargas registradas desde las 14:48 en las dos ramas de Neon. · 2026-12-11

## Fase 8 · Enmienda del 2026-12-14, las reglas de Ambiental aprobadas (US-310, J-190)

- [x] T490 [Back] Session 2026-12-14, US-310, FR-220 a FR-223, SC-145, J-190, AD-380 a AD-383 y `aprobar_reglas.feature` [US-310] · 2026-12-14
- [x] T491 [Base] `db/datos/aprobar_reglas_ambiental.sql` y Q11 sin CONVERSION_NIVEL_0_1 en `pruebas.sql` y `controles_neon.sql`, con pruebas que deben pasar, pruebas que no deben pasar y mutantes [US-310] · 2026-12-14
- [x] T492 [Back] Revisión de otro proveedor (Codex, solo lectura) sobre el guion y Q11 [US-310] · 2026-12-14
- [x] T493 [Base] El guion en la rama principal de Neon desde el Windows, con respaldo cifrado, corrida en seco, `-v principal=1` y la huella, y después la consulta de SC-145 y `controles_neon.sql` [US-310] · 2026-12-14
- [x] T494 [Back] El R-17 de la carga de 450002 y el R-18 de 450002 descargados de Production, sin `_PROVISIONAL`, con el texto del plan y «Proyecto» [US-310] · 2026-12-14
