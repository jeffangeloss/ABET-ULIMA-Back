# Audit: Descarga de los R-17 del curso en un .zip para la coordinación

**Fecha**: 2026-12-04, auditoría de la construcción de la spec 012 (T071)  
**Spec**: [spec.md](./spec.md)  
**Plan**: [plan.md](./plan.md)  
**Tareas**: [tasks.md](./tasks.md)  
**Comando**: `ABET_FRONT_RAIZ=../front-012 uv run --frozen --no-build pytest -q -p no:cacheprovider`, la misma orden sin esa variable sobre los siete archivos de la spec 012, `ABET_FRONT_RAIZ=../front-012` con `tests/aceptacion/pasos/test_matriz_cumplimiento_feature.py`, `scripts/matriz_cumplimiento.py --front ../front-012 --comprobar`, `bash scripts/preflight.sh` y `bash scripts/probar_preflight.sh` en el Back, y `npm run build`, `npx tsc --noEmit`, `npm test`, `npx vitest run tests/spec012`, `bash scripts/preflight.sh` y `npx playwright test e2e/humo_zip.spec.ts --list` en el Front  
**Resultado**: corrida del 2026-12-04 sobre `feat/012-zip-r17-coordinacion` del Back (a2ae5a4, con `develop` integrado hasta 373b7e4) y del Front (af4b508), sin push. La suite completa del Back da 3084 passed y 15 skipped en 405 s, los siete archivos de la spec 012 dan 196 passed y el Front da 473 pruebas aprobadas y 1 pendiente en 31 archivos. De los 29 escenarios (39 casos) de los cuatro `.feature`, los 28 que corren en pytest-bdd y en Vitest pasan en esta corrida, y el humo de Playwright tiene su corrida aprobada del 2026-12-02  
**Estado**: Spec 012 construida en local, que no se fusiona a `develop` antes del 12-12-2026 (J-81). Faltan T060, las capturas de T040 y las tareas de Jefferson (T003 a T005, T070 y T072)

Esta auditoría cruza cada historia de usuario (user story, US) de la spec 012 con sus escenarios en Gherkin, la prueba que los ejecuta y su resultado del 2026-12-04. La matriz `scripts/matriz_cumplimiento.py` liga historias y escenarios solo de las specs 007 y 008, así que el cruce de la spec 012 se hace aquí, a mano. Cada título se compara con el `@scenario` de su archivo de pasos en el Back o con el título exacto de su prueba de Vitest o de Playwright en el Front.

## Resumen

| Conjunto | Historias | Escenarios | Casos | Con prueba | Huecos |
| --- | --- | --- | --- | --- | --- |
| Spec 012 | 4 | 29 | 39 | 29 | 0 |

La matriz de las specs 007 y 008 da, con `--comprobar` y el Front de esta rama, 32 historias, 237 escenarios, 92 reglas, 10 escenarios pendientes con su razón y 0 huecos. Las 92 reglas suman BR-AVANCE-06, BR-R17-15 y BR-R17-16 como «Con escenario». La construcción del 2026-12-02 deja sin regenerar `specs/008-ciclo-quimica-industrial/cumplimiento.md`, que `--comprobar` marca desactualizado, así que esta auditoría lo regenera y lo versiona.

## Historias

| Historia | Escenarios | Pruebas | Estado | Resultado de la corrida |
| --- | --- | --- | --- | --- |
| US-109 | 10 | pytest-bdd `tests/aceptacion/pasos/test_descarga_del_zip_feature.py`, más las pruebas de la ruta 19 de `tests/test_api_resumen_curso.py` | Con prueba | Aprobada |
| US-110 | 6 | pytest-bdd `tests/aceptacion/pasos/test_carpetas_del_zip_feature.py` (3) y `test_descarga_del_zip_feature.py` (3), más `tests/test_r17_zip.py` | Con prueba | Aprobada |
| US-111 | 4 | pytest-bdd `tests/aceptacion/pasos/test_r17_listo_en_el_avance_feature.py`, más `tests/test_r17_disponibilidad.py` y `tests/test_api_avance.py` | Con prueba | Aprobada |
| US-112 | 9 | Vitest `tests/spec012/zip_en_p7.test.tsx` (8) y Playwright `e2e/humo_zip.spec.ts` (1) del Front, más `tests/spec012/api_zip.test.ts` y `tests/spec012/guia_zip.test.ts` | Con prueba | Aprobada en Vitest, con el humo aprobado el 2026-12-02 |

## Escenarios

Cada título se compara con el `@scenario` de su archivo de pasos o con el título exacto de su prueba en el Front, y los 30 tienen enlace tras la enmienda de FR-012 del 2026-12-14.

| Archivo `.feature` | Historia | Escenarios | Prueba |
| --- | --- | --- | --- |
| `descarga_del_zip.feature` | US-109 | «El .zip trae un R-17 por cada sección con su R-17 listo»; «Cada entrada es el mismo R-17 que entrega la ruta 7»; «Una sección sin R-17 listo se omite sin fallar el .zip»; «Sin ninguna sección en el .zip la respuesta es el mismo 409»; «Una coordinación sin alcance sobre el curso no recibe sus R-17 listos»; «Sin periodo la ruta usa el periodo vigente»; «La ruta responde 401, 403 y 422 antes de leer la base»; «Un .zip más grande que el tope responde 413»; «La descarga es de solo lectura y deja una línea en el registro sin datos de personas»; «Un error de la base aborta toda la descarga» | `test_descarga_del_zip_feature.py` |
| `carpetas_del_zip.feature` | US-110 | «La entrada lleva el periodo, el curso y la sección, y el nombre del R-17 de la ruta 7»; «El nombre de la asignatura se limpia para que sea una carpeta válida»; «Un nombre largo se corta sin perder el código» | `test_carpetas_del_zip_feature.py` |
| `carpetas_del_zip.feature` | US-110 | «Dos descargas traen los mismos nombres en el mismo orden»; «Un R-17 definitivo lleva el nombre sin sufijo»; «Ninguna carpeta ni archivo trae datos de personas» | `test_descarga_del_zip_feature.py`, porque piden la ruta 19 entera |
| `r17_listo_en_el_avance.feature` | US-111 | «Cada sección trae listo y motivo»; «Una carga que no cabe en la plantilla trae SUPERA_PLANTILLA»; «La ruta 17, la ruta 7 y la ruta 19 coinciden»; «La comprobación no arma libros ni suma datos de personas» | `test_r17_listo_en_el_avance_feature.py` |
| `pantalla_zip_en_p7.feature` | US-112 | «El bloque del curso cuenta los R-17 listos y ofrece el botón»; «Cada sección sin R-17 listo dice por qué»; «El botón descarga el .zip con su nombre y se deshabilita mientras espera»; «Un 409 o un 413 de la ruta 19 se muestra con su detalle»; «P7 dice dónde y cómo subir el .zip»; «Con R-17 provisionales P7 avisa que el provisional se borra a mano»; «Con los R-17 listos definitivos P7 omite el aviso de provisionales»; «Un curso sin R-17 listo no ofrece el botón»; «El profesor no ve el botón» | Vitest `tests/spec012/zip_en_p7.test.tsx` del Front (`@delegado_a_vitest`) |
| `pantalla_zip_en_p7.feature` | US-112 | «El humo descarga el .zip desde P7» | Playwright `e2e/humo_zip.spec.ts` del Front (`@playwright`) |

## Suites completas

| Repositorio | Comando | Resultado |
| --- | --- | --- |
| Back | `ABET_FRONT_RAIZ=../front-012 uv run --frozen --no-build pytest -q -p no:cacheprovider` | 3084 passed y 15 skipped en 404,85 s, después de regenerar `cumplimiento.md`. Sin la variable, la corrida previa da 3081 passed y 18 skipped, porque omite las comparaciones con el Front |
| Back | La misma orden sobre `test_carpetas_del_zip_feature.py`, `test_descarga_del_zip_feature.py`, `test_r17_listo_en_el_avance_feature.py`, `test_r17_zip.py`, `test_r17_disponibilidad.py`, `test_api_resumen_curso.py` y `test_api_avance.py` | 196 passed en 26,47 s (7, 19, 4, 51, 32, 71 y 12 casos) |
| Back | `ABET_FRONT_RAIZ=../front-012` con `tests/aceptacion/pasos/test_matriz_cumplimiento_feature.py` | 41 passed, después de regenerar `cumplimiento.md` |
| Back | `scripts/matriz_cumplimiento.py --front ../front-012 --comprobar` | 0 huecos y 10 pendientes con su razón |
| Back | `bash scripts/preflight.sh` | Sin fallas |
| Back | `bash scripts/probar_preflight.sh` | 83 bien y 0 mal, con el .zip que trae un .xlsx dentro de `tests/datos_inventados/` (FR-014) |
| Front | `npm run build` y `npx tsc --noEmit` | Sin errores |
| Front | `npm test` | 31 archivos, 473 pruebas aprobadas y 1 pendiente |
| Front | `npx vitest run tests/spec012` | 3 archivos y 50 pruebas aprobadas |
| Front | `bash scripts/preflight.sh` | Sin fallas |
| Front | `npx playwright test e2e/humo_zip.spec.ts --list` | Lista 5 pruebas. Su corrida del 2026-12-02 contra `scripts/api_local.sh --sin-https --quimica` da 5 passed, y esta auditoría no la repite |

Las pruebas del Back corren en clústeres desechables de PostgreSQL, nunca en `localhost:5432` ni en Neon.

## Requisitos y criterios de éxito

| Criterio | Estado al 2026-12-04 | Evidencia o razón |
| --- | --- | --- |
| SC-001 | Cumplido | Los 29 escenarios tienen prueba. Los 20 de pytest-bdd y los 8 de Vitest pasan el 2026-12-04, y el de Playwright tiene su corrida aprobada del 2026-12-02 |
| SC-002 | Cumplido el 2026-12-02 | El humo descarga desde P7 el .zip de 5643 en 2026-1 con las entradas de la 701 y la 702 y sin la 703 ni la 704. No se repite después de integrar `develop` |
| SC-003 | Pendiente (T060) | La medición pide 30 secciones inventadas en develop de Neon, que sigue congelada hasta el 12-12-2026 (J-56). Hasta esa medición, `vercel.json` sigue sin `maxDuration` (J-80) |
| SC-004 | Pendiente de Jefferson (T070) | Se comprueba en Staging con el .zip inventado de 5643 |
| SC-005 | Cumplido | Pasan «Ninguna carpeta ni archivo trae datos de personas», «La descarga es de solo lectura y deja una línea en el registro sin datos de personas» y «La comprobación no arma libros ni suma datos de personas» |

| Requisito | Historia | Prueba |
| --- | --- | --- |
| FR-001 a FR-004, FR-006 y FR-007 | US-109 | `descarga_del_zip.feature` y las pruebas de la ruta 19 de `tests/test_api_resumen_curso.py` |
| FR-005 | US-110 | `carpetas_del_zip.feature` y `tests/test_r17_zip.py` |
| FR-008 | US-109 y US-110 | Los escenarios de privacidad de `descarga_del_zip.feature` y `carpetas_del_zip.feature` |
| FR-009 | US-111 | `r17_listo_en_el_avance.feature`, `tests/test_r17_disponibilidad.py` y `tests/test_api_avance.py` |
| FR-010 a FR-012 | US-112 | `pantalla_zip_en_p7.feature`, con Vitest `tests/spec012/zip_en_p7.test.tsx` y `tests/spec012/api_zip.test.ts` |
| FR-013 | US-112 | `tests/spec012/guia_zip.test.ts` comprueba el texto de la guía. Las capturas de Staging esperan T005 y T070 |
| FR-014 | Ninguna | `scripts/preflight.sh` y `scripts/probar_preflight.sh` |
| FR-015 | US-109 y US-111 | La §18 de `docs/03-api/contrato.md` del Front, que `tests/spec012/api_zip.test.ts` sigue en los códigos y el `detail` de la ruta 19. Ninguna prueba coteja el texto del contrato entero |

## Pendientes y riesgos

- La integración de `develop` del 2026-12-04 trae el R-17 de cuatro y cinco PI (PR #66). Una sección de cuatro o cinco PI entra ahora al .zip, como cubre `test_br_r17_16_cuatro_pi_caben_y_mas_pi_que_el_tope_no_caben`, pero ningún humo descarga un .zip con una sección así.
- T060 y J-80 esperan a que `develop` se descongele el 12-12-2026. Si la ruta 19 tarda más de 60 segundos con 30 secciones, `vercel.json` suma `maxDuration` con su razón.
- La franja de provisionales de P7 aparece siempre mientras todos los conjuntos de reglas sigan en BORRADOR, hallazgo menor de la revisión del 2026-12-02 que la §15.4 de `docs/01-arquitectura/frontend.md` del Front ya anota.
- Antes de fusionar, la rama resuelve sus choques con la spec 011 si esa se fusiona primero (J-81), y vuelve a correr la suite completa con `ABET_FRONT_RAIZ`.
- T003 (D-61 a D-65 con Claudia León y la Secretaría Académica), T004, T005, T070 y T072 son de Jefferson.
