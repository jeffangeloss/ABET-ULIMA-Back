# Tasks: Entregables por SO para el Portafolio de Medición

**Input**: spec.md, plan.md · **Estado al 2026-12-15**: spec en borrador para aprobación en `docs/024-entregables-por-so` del Back. Se aprueba con la fusión de su PR hacia `develop`, con la autorización global de Jefferson.

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es la base y `[Jefferson]` marca lo que solo él decide o hace. Cada tarea de código empieza con su prueba, vista fallar, y termina con la prueba que debe pasar y la que no debe pasar.

## Fase 0 · Descubrimiento

- [x] T500 Contexto con el pedido de Claudia y los hechos verificados (prueba de carpetas vacías en Staging y lectura de Neon principal), 21 candidatas desde cuatro ángulos, tres lentes y la crítica de arquitectura, fuera de git en `notas_spec024/` · 2026-12-15
- [x] T501 `revision-historias.md`, `spec.md`, `plan.md`, este archivo y los nueve `.feature` [US-311..US-319] · 2026-12-15
- [x] T502 [Jefferson] Aprobación por la fusión del PR de la spec, con D-118 a D-121 y J-194 a J-199 en su valor provisional y la autorización global · 0,1 h · hecho el 2026-12-15 con la fusión del PR #171 del Back

## Fase 1 · Contrato

- [x] T510 [Back] BR-R17-18 nueva y cambios fechados de BR-R17-06, BR-R17-09 y BR-R17-15 en `specs/features/r17/r17.spec.md`; BR-R18-37 nueva y cambios fechados de BR-R18-22, BR-R18-29, BR-R18-30 y BR-R18-31 en `specs/features/r18/r18.spec.md`; BR-AVANCE-07 nueva y cambio fechado de BR-AVANCE-04 en `specs/features/avance/avance.spec.md`; una línea fechada en BR-R17-08 sobre la autorización del 2026-12-03 · 0,5 h · hecho el 2026-12-15 en el PR de la spec
- [x] T511 [Back] Filas nuevas en `specs/020-textos-sin-ia/textos.md` para los textos de FR-226, FR-228, FR-229, FR-234, FR-240, FR-242, FR-250 y FR-253 a FR-257, con el registro sin IA de la spec 020 [US-311..US-319] · 0,5 h · hecho el 2026-12-15 en el PR de la spec
- [x] T512 [Back] Registro de los nueve `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py` y marca «(enmendado)» con comentario fechado en los escenarios de `specs/012-zip-r17-coordinacion/aceptacion/pantalla_zip_en_p7.feature` y `r17_listo_en_el_avance.feature` que cambian · 0,5 h · hecho el 2026-12-15
- [x] T513 [Front] Sección fechada en `docs/03-api/contrato.md` con `so` en las rutas 7, 19 y 22, el campo `so` de la ruta 17, los 422, los nombres con `_SO{n}`, las carpetas del .zip y `X-ABET-R18`, y su índice en `docs/specs/api-contracts.md`. PR propio que entra antes que el del Back (AD-403) [US-311] [US-317] · 0,5 h · hecho el 2026-12-15
- [x] T514 [Front] Los textos de P7 y P4 pasan por `ui-con-nombre`, `ui-ux-pro-max` y `design-system/abet-ulima/MASTER.md`, sin tokens nuevos [US-318] [US-319] · 0,3 h · hecho el 2026-12-15

## Fase 2 · Motor del Back

- [x] T520 [Back] `SO` en `app/configuracion.py` y `sos_del_curso()` en `abet_carga/avance.py`, con pruebas de 450010 ([2, 5]), 999001 ([4, 5]) y una asignatura sin plan ([]). Antes, el arnés de la 024 suma el SO 5 de 999001 en `abet.asignatura_so` y llama a `mundo_022()` con los PI 4.1, 4.2, 5.1 y 5.2, y una prueba falla si el plan de 999001 no trae los cuatro PI (AD-402) [US-311] [US-317] · 0,5 h · hecho el 2026-12-15
- [x] T521 [Back] `r17.generar(…, so=None)` con el filtro de `_VISTA`, `_MEDICIONES` y `_ANALISIS`, `_nombre()` con `_SO{n}`, la línea de la Constancia y la guardia de la carga sin PI del SO, con la comparación celda por celda contra el R-17 sin `so` [US-312] · 1,5 h · hecho el 2026-12-15
- [x] T522 [Back] `analisis_curso.del_so()` y `r18.nombre_del_archivo(…, so)` con la fila del SO en la Constancia, con la comparación contra el R-18 sin `so` [US-314] · 1 h · hecho el 2026-12-15
- [x] T523 [Back] `r17_zip.nombre_del_zip(…, so=None)` con el corte que reserva el sufijo, `armar_zip(entradas)`, las constantes de las carpetas y `CARPETAS_CON_AVISO` con los `LEAME.txt` en UTF-8 con BOM, con las pruebas de hoy de `tests/test_r17_zip.py` al día [US-313] · 1 h · hecho el 2026-12-15
- [x] T524 [Back] `abet_carga/rubrica.py` con el libro de la rúbrica y el `LEAME.txt` de una carrera sin filas, con pruebas de Ambiental, de un PI sin filas y de Industrial [US-316] · 1 h · hecho el 2026-12-15

## Fase 3 · Rutas del Back

- [x] T530 [Back] Ruta 7 con `so`: forma después de `_seccion_legible()`, 422 de la carga sin el SO y nombre con `_SO{n}` [US-311] [US-312] · 0,5 h · hecho el 2026-12-15
- [x] T531 [Back] Ruta 22 con `so`: forma, SO no medido, guardias del curso, `del_so()` y registro con `so=` [US-311] [US-314] · 0,5 h · hecho el 2026-12-15
- [x] T532 [Back] Ruta 19 con `so`: forma, SO no medido, omisión de la sección sin el SO, R-18 con todas las secciones visibles y `X-ABET-R18`, rúbrica, avisos, 413 con el SO y registro con `so=` y `r18=` [US-311] [US-313] [US-315] [US-316] · 1,5 h · hecho el 2026-12-15
- [x] T533 [Back] Ruta 17 con el campo `so` y la prueba de claves cerradas al día [US-317] · 0,3 h · hecho el 2026-12-15
- [x] T534 [Back] Pasos de pytest-bdd de los siete `.feature` del Back y corrida de la suite entera, con las cifras de partida de `develop` más las nuevas · 1 h · hecho el 2026-12-15

## Fase 4 · Front

- [x] T540 [Front] `api.ts` y `tipos.ts`: `descargarZipDelCurso(periodo, asignatura, so?)` con el respaldo `_SO{n}` y la cabecera `X-ABET-R18`, `urlR17(cargaId, so?)` y `descargarR17` con el respaldo `_SO{n}`, `so` en `SeccionDeAvance` [US-318] [US-319] · 0,5 h · hecho el 2026-12-15
- [x] T541 [Front] P7: botones por SO solo con el campo `so`, espera por (curso, SO), aviso del R-18, ayuda nueva, y las pruebas de `tests/spec012/` y `tests/spec020/` que nombran el botón de hoy al día [US-318] · 1,5 h · hecho el 2026-12-15
- [x] T542 [Front] P4: `EnlaceR17` con un enlace por SO cuando la ruta 13 trae dos SO o más [US-319] · 1 h · hecho el 2026-12-15
- [x] T543 [Front] Guía §4.6 y `docs/01-arquitectura/frontend.md` al día, con `tests/spec012/guia_zip.test.ts` [US-318] · 0,5 h · hecho el 2026-12-15

## Fase 5 · Humo y Staging

- [x] T550 [Back] Modo `--humo-024` de `scripts/api_local.sh` con `db/datos/humo_024_inventado.sql`, copiado del `--humo-022`, y `tests/test_humo_022.py` al día si cambia la lista de cuentas [US-318] · 1 h · hecho el 2026-12-15
- [x] T560 [Front] Humo con Playwright: `e2e/humo_zip.spec.ts` al día con el botón por SO de Química, y un humo nuevo que descarga desde P7 los dos .zip del curso de dos SO, revisa sus entradas y mide la duración de cada descarga [US-318] · 1 h · hecho el 2026-12-15
- [x] T570 [Front] Humo de P4 con el enlace por SO, o su escenario en Vitest si el humo no lo alcanza [US-319] · 0,5 h · hecho el 2026-12-15
- [x] T580 [Jefferson] Prueba en Staging con los dos .zip inventados del curso de dos SO, en carpetas de prueba con forma de SO y curso, con capturas en `Entregables/prueba_zip_staging/por_so/`. La sesión la conduce en el navegador integrado con la sesión de Jefferson [US-313] · 0,5 h · hecho el 2026-12-15

## Fase 6 · Cierre

- [x] T590 [Back] Sección fechada en `specs/012-zip-r17-coordinacion/spec.md` que cierra D-116 y D-117 y remite a la 024, sin reescribir sus filas, y líneas «Cambio del 2026-12-15 (spec 024)» en FR-008, FR-010 y FR-011 · 0,3 h · hecho el 2026-12-15
- [x] T591 [Back] `audit.md` con historia, escenario, prueba y resultado, y la Verification fechada de las specs vivas · 0,5 h · hecho el 2026-12-15
- [x] T592 [Back] [Front] MEMORIA.md al día en los dos repos y CHANGELOG con la versión nueva · 0,3 h · hecho el 2026-12-15

## Fase 7 · Publicación

- [x] T595 [Front] PR del contrato a `develop`, fusionado antes que el del Back · 0,2 h · hecho el 2026-12-15
- [x] T596 [Back] PR a `develop`, release a `main` con su tag y Production comprobada con `so` y sin `so` · 0,5 h · hecho el 2026-12-15
- [x] T597 [Front] PR del código a `develop`, release a `main` con su tag y Production comprobada con `herramientas_neon/comprobar_produccion_sin_claves.sh` [SC-153] · 0,5 h · hecho el 2026-12-15

## Enmienda del 2026-12-15 de J-196 (decisión de Jefferson, «No, es necesario declarar»)

Las tareas siguen el orden de AD-403 y FR-262, que es el contrato del Front, el Back y el código del Front, con las pruebas antes del código.

- [x] T600 [Back] Candidatas C-22 a C-29, auditoría de Codex con tres lentes y crítico, y enmienda de `spec.md`, `revision-historias.md`, BR-R17-15 y `textos.md` (R24-014 a R24-017, R24-011 retirado) [US-315, US-318] · 1 h · hecho el 2026-12-15
- [x] T601 [Back] Pruebas antes del código en `tests/test_api_so_024.py`, de FR-263 a FR-268, en rojo contra `cd326be` [US-315] · 0,5 h · hecho el 2026-12-15
- [x] T602 [Back] `zip_por_so_r18.feature`, `zip_por_so.feature`, `rubricas_del_so.feature` y `pantalla_zip_por_so_en_p7.feature` enmendados en sitio, con sus pasos [US-315, US-318] · 1 h · hecho el 2026-12-15
- [x] T603 [Back] La ruta 19 con `so` rechaza el .zip sin R-18 en `app/rutas/resumen_curso.py` [US-315] · 0,5 h · hecho el 2026-12-15
- [x] T604 [Back] `HUMO_024_SIN_DECLARAR=1` en `scripts/sembrar_humo_024.py` para el humo de SC-155 [US-318] · 0,2 h · hecho el 2026-12-15
- [x] T605 [Front] Contrato `docs/03-api/contrato.md` §23.8 fechada, con marcas en §23.2, §23.4 y §23.6 [US-315] · 0,3 h · hecho el 2026-12-15 (PR #161 del Front)
- [x] T606 [Front] Pruebas de Vitest en `tests/spec024/zip_exige_r18_en_p7.test.tsx` y las de `zip_por_so_en_p7.test.tsx` al día, antes del código [US-318] · 0,5 h · hecho el 2026-12-15
- [x] T607 [Front] `ErrorApi` con `r18`, P7 con el error, el botón hacia P12 y la ayuda, y `App.tsx` con `alVerR18` [US-318] · 1 h · hecho el 2026-12-15
- [x] T608 [Front] `MASTER.md`, guía §4.6 y `docs/01-arquitectura/frontend.md` al día [US-318] · 0,3 h · hecho el 2026-12-15
- [x] T609 [Front] Humo con Playwright del curso sin declarar, y el humo de hoy con el análisis declarado [SC-150, SC-155] · 0,5 h. Cambio del 2026-12-15 en la implementación: suma `e2e/humo_zip.spec.ts` de Química, que deja a la 703 y la 704 sin carga, así que ahora comprueba el rechazo con R17_PENDIENTES y la ruta 7 de la 701 y la 702 (FR-268) · hecho el 2026-12-15 (con la API local: SC-155 1 passed, `humo_zip_por_so.spec.ts` 1 passed y `humo_zip.spec.ts` 5 passed)
- [x] T610 [Back] [Front] Revisión del código por otro proveedor · 0,3 h · hecho el 2026-12-15 (Codex, solo lectura, sin hallazgos en el Back y dos casos menores del Front corregidos en 422fc91)
- [x] T611 [Back] `audit.md` con la sección de la enmienda y Verification fechada de BR-R17-15 · 0,3 h · hecho el 2026-12-15
- [x] T612 [Back] [Front] MEMORIA.md, CHANGELOG y versión 0.19.0 en los dos repos · 0,2 h · hecho el 2026-12-15 (PR #176 del Back y #162 del Front)
- [x] T613 [Front] PR del contrato a `develop`, fusionado antes que el del Back · 0,2 h · hecho el 2026-12-15 (PR #161, fusionado a las 22:40)
- [x] T614 [Back] PR a `develop`, release a `main` con su tag y Production comprobada con `so` y sin `so` · 0,5 h · hecho el 2026-12-15 (PR #176 y #177, eee119e, `v0.19.0`, en Production a las 23:58; sin cookie la ruta 19 con `so` da 401, y el rechazo con sesión lo cubren el humo y las pruebas)
- [x] T615 [Front] PR del código a `develop`, release a `main` con su tag y Production comprobada con `herramientas_neon/comprobar_produccion_sin_claves.sh` [SC-153] · 0,5 h · hecho el 2026-12-15 (PR #162 y #163, 2908d0d, `v0.19.0`, en Production a las 23:58)
