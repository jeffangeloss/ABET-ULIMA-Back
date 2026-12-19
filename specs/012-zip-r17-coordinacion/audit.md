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
| `carpetas_del_zip.feature` | US-110 | «La entrada lleva el periodo, el curso y la sección, y el nombre del R-17 de la ruta 7» (título enmendado el 2026-12-15); «El nombre de la asignatura se limpia para que sea una carpeta válida» (título enmendado el 2026-12-15); «Un nombre largo se corta sin perder el código» | `test_carpetas_del_zip_feature.py` |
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

## Enmienda del 2026-12-15 (formato del Portafolio, T084)

Esta sección cruza la enmienda del 2026-12-15 con sus escenarios y pruebas, sin reescribir las tablas de arriba, que quedan como la auditoría del 2026-12-04. Dos títulos de `carpetas_del_zip.feature` cambian. «La entrada lleva el periodo, el curso y la sección, y el nombre del R-17 de la ruta 7» pasa a «La entrada lleva solo la sección y el nombre del R-17 de la ruta 7», y «El nombre de la asignatura se limpia para que sea una carpeta válida» pasa a «El nombre de la asignatura se limpia para que sea un nombre de archivo válido». Las filas de arriba conservan el título anterior (título enmendado el 2026-12-15).

**Comando**: `ABET_FRONT_RAIZ=../front-zip uv run --frozen --no-build pytest -q -rfE -p no:cacheprovider`, la misma orden sobre los archivos de la spec 012 en dos llamadas (sin mezclar `tests/` con `tests/aceptacion/pasos/`), `scripts/matriz_cumplimiento.py --front ../front-zip --comprobar`, `bash scripts/preflight.sh`, y en el Front `npx tsc --noEmit`, `npx vitest run`, `npm run build`, `bash scripts/preflight.sh` y el humo `npx playwright test e2e/humo_zip.spec.ts` contra `scripts/api_local.sh --sin-https --quimica`.  
**Resultado**: corrida del 2026-12-15 sobre `feat/zip-formato-portafolio` del Back y del Front, desde `develop` 474c194 y dfd6682.

| Conjunto | Historias | Escenarios | Casos | Con prueba | Huecos |
| --- | --- | --- | --- | --- | --- |
| Spec 012 tras la enmienda | 4 | 33 | 48 | 33 | 0 |

| Archivo `.feature` | Historia | Escenarios nuevos o enmendados | Prueba |
| --- | --- | --- | --- |
| `descarga_del_zip.feature` | US-109 | «El .zip trae un R-17 por cada sección con su R-17 listo» y «Sin periodo la ruta usa el periodo vigente», con la cabecera `filename` y `filename*` y el nombre «5643 QUÍMICA GENERAL.zip» | `test_descarga_del_zip_feature.py` |
| `carpetas_del_zip.feature` | US-110 | «La entrada lleva solo la sección y el nombre del R-17 de la ruta 7», «El .zip se llama como la carpeta del curso, en mayúsculas», «Las secciones van en la raíz del .zip en orden de número», «El nombre de la asignatura se limpia para que sea un nombre de archivo válido» (6 ejemplos) y «Un nombre largo se corta sin perder el código» | `test_carpetas_del_zip_feature.py`, sin base |
| `carpetas_del_zip.feature` | US-110 | «Ninguna carpeta ni archivo trae datos de personas», con una sola carpeta «701» | `test_descarga_del_zip_feature.py` |
| `r17_listo_en_el_avance.feature` | US-111 | «La ruta 17, la ruta 7 y la ruta 19 coinciden», sin cambio de texto, con el paso que lee el número de sección del comienzo de cada entrada | `test_r17_listo_en_el_avance_feature.py` |
| `pantalla_zip_en_p7.feature` | US-112 | «El botón descarga el .zip con su nombre y se deshabilita mientras espera», «Un nombre de la cabecera que no cumple la lista cerrada no se usa» (5 ejemplos) y «P7 dice dónde y cómo subir el .zip» | Vitest `tests/spec012/zip_en_p7.test.tsx` del Front, con `it.each` del título exacto |
| `pantalla_zip_en_p7.feature` | US-112 | «El humo descarga el .zip desde P7» | Playwright `e2e/humo_zip.spec.ts` del Front |

| Repositorio | Comando | Resultado |
| --- | --- | --- |
| Back | Suite completa con `ABET_FRONT_RAIZ=../front-zip` | 1 failed, 4954 passed y 20 skipped en 1073,55 s. La falla era el paso de «La ruta 17, la ruta 7 y la ruta 19 coinciden», que todavía leía «Sección NNN/», y tras leer «NNN/R017_» su archivo da 4 passed en 3,03 s |
| Back | `tests/test_api_resumen_curso.py` y `tests/test_r17_zip.py` | 137 passed en 27,18 s, después de fijar a mano el `filename*` esperado de 450002 |
| Back | `test_carpetas_del_zip_feature.py`, `test_descarga_del_zip_feature.py` y `test_matriz_cumplimiento_feature.py` | 70 passed en 123,32 s |
| Back | `scripts/matriz_cumplimiento.py --front ../front-zip --comprobar` | 32 historias, 242 escenarios, 166 reglas, 10 pendientes con su razón y 0 huecos, con BR-R17-15 en 18 escenarios después de regenerar `cumplimiento.md` |
| Back | `bash scripts/preflight.sh` | Sin fallas |
| Front | `npx tsc --noEmit` y `npm run build` | Sin errores |
| Front | `npx vitest run` | 111 archivos, 1513 pruebas aprobadas y 1 pendiente |
| Front | `bash scripts/preflight.sh` | Sin fallas |
| Front | `npx playwright test e2e/humo_zip.spec.ts` | 5 passed con una base recién armada, el archivo «5643 QUÍMICA GENERAL.zip» y las entradas `701/R017_5643_701_2026-1_PROVISIONAL.xlsx` y `702/R017_5643_702_2026-1_PROVISIONAL.xlsx` |

| Criterio | Estado al 2026-12-15 | Evidencia o razón |
| --- | --- | --- |
| SC-002 | Cumplido | El humo descarga desde P7 el .zip «5643 QUÍMICA GENERAL.zip» con las entradas de la 701 y la 702 en su carpeta y sin la 703 ni la 704 |
| SC-004 | Pendiente de Jefferson (T080) | La subida en Staging de un .zip sin carpeta raíz dentro de una carpeta «5643 QUÍMICA GENERAL» que ya tiene la «701» |

Revisaron el cambio Codex (gpt-6.2-sol, solo lectura), un revisor de Claude sobre su informe y tres revisores de Claude, de coherencia, pruebas y redacción, con un verificador cada uno. Sus hallazgos confirmados se corrigen en la misma rama. La lista cerrada del Front pasa a la letra de J-193, con un nombre de un carácter, «(» al comienzo y el tope de 100 caracteres, y lee los parámetros de la cabecera enteros. La prueba de la cabecera fija a mano el nombre esperado, y el humo deja de exigir la marca UTF-8 en entradas que ahora son ASCII. Un mutante de cada guarda de `nombreDelZip` (sin «..», sin NFC, sin el tope, sin leer las comillas y con `filename` antes que `filename*`) hace fallar al menos una prueba.

Pendientes de la enmienda. T080 y T085 son de Jefferson. D-116 (el R-18 y las carpetas de la encuesta, del plan y de las rúbricas) y D-117 (un .zip por SO) siguen con su valor provisional. Un nombre con una letra fuera de la lista de J-193, como «Ç», o con «¿» sale en `filename*`, y P7 lo guarda con el respaldo `R017_CODIGO_AAAA-C.zip`.

## T080 y la ayuda de P7 (2026-12-15, T086)

Esta sección registra T080 y el cambio de la ayuda de P7 que trajo, sin reescribir las tablas de arriba. El título del escenario «P7 dice dónde y cómo subir el .zip» no cambia, y su texto esperado suma «o, en la versión nueva de Blackboard, «Cargar» y luego «Cargar y descomprimir»», con el comentario de la fecha en `pantalla_zip_en_p7.feature`.

T080 se hizo el 2026-12-15 a las 12:20 y a las 12:21, con la sesión de Jefferson en Blackboard Staging (Learn 4001.9, curso Pro_ABET_C01). El .zip inventado de 5643 del humo del Front, subido con «Cargar» y luego «Cargar y descomprimir» dentro de «Prueba ZIP 2026-12-15/5643 QUÍMICA GENERAL», que ya tenía la carpeta «701», deja `701/` y `702/` directo dentro de ella, cada una con su R-17 y los bytes del .zip, sin carpeta extra ni copia «(1)». La segunda subida con la casilla de sobrescribir reemplaza los dos archivos. La evidencia vive fuera del repositorio en `Entregables/prueba_zip_staging/enmienda_2026-12-15/`. El Blackboard oficial corre 4001.7, con «Cargar paquete ZIP», así que la ayuda nombra las dos opciones.

| Repositorio | Comando | Resultado |
| --- | --- | --- |
| Back | `scripts/matriz_cumplimiento.py --front ../front-ayuda --comprobar` | 32 historias, 242 escenarios, 166 reglas, 10 pendientes con su razón y 0 huecos |
| Back | `tests/test_frases_retiradas.py` con `ABET_FRONT_RAIZ=../front-ayuda` | 29 passed |
| Back | `tests/aceptacion/pasos/test_matriz_cumplimiento_feature.py` con `ABET_FRONT_RAIZ=../front-ayuda` | 41 passed en 84,19 s |
| Front | `npx tsc --noEmit` y `npm run build` | Sin errores |
| Front | `npx vitest run` | 111 archivos, 1513 pruebas aprobadas y 1 pendiente |
| Front | `URL_FRONT=http://localhost:5199 npx playwright test e2e/humo_zip.spec.ts` contra `scripts/api_local.sh --sin-https --quimica` | 5 passed con una base recién armada, con la ayuda nueva completa en el bloque de 5643 |

| Criterio | Estado al 2026-12-15 | Evidencia o razón |
| --- | --- | --- |
| SC-004 | Cumplido | T080 en Staging, con Learn 4001.9 y «Cargar y descomprimir» |

Pendientes. T085 sigue con Jefferson. D-116 y D-117 pasan a la spec 024, que trata el R-17, el R-18 y el .zip por SO. La misma tarde, en Staging, «Cargar y descomprimir» no crea las carpetas vacías de un .zip y responde «Correcto» igual, y crea una carpeta solo si trae un archivo dentro (`Entregables/prueba_zip_staging/carpetas_por_so/`).

## Cambio del 2026-12-19 (spec 025, FR-304 y FR-351)

La entrega 2 de la spec 025 suma `declarada` y `descargado` al final de `r17` en la ruta 4. El paso «Y cada sección trae solo las claves de BR-AVANCE-04 más r17…» de «La comprobación no arma libros ni suma datos de personas» (US-111) cierra ahora con «y r17 trae solo listo, motivo, provisional, declarada y descargado», y el `.feature` guarda el texto anterior en un comentario fechado. El título no cambia, la prueba sigue en `tests/aceptacion/pasos/test_r17_listo_en_el_avance_feature.py` y el resultado con el paso nuevo es «pasa». El .zip de la ruta 19 no anota descargas, así que «La descarga es de solo lectura y deja una línea en el registro sin datos de personas» sigue cierto.

Corrida del 2026-12-19. El resultado sale de la suite entera del Back con `ABET_FRONT_RAIZ=<Front>` (6119 aprobadas y 20 omitidas en 1894,32 s, sobre e8042ca de `feat/025-entrega2` con este cambio), las dos sin fallas.
