# Tasks: P4 con la tabla de niveles sola, qué mide cada PI, sus cifras en una pestaña por PI y la columna centrada

**Input**: spec.md, plan.md · **Estado al 2026-12-10**: spec propuesta en la rama `docs/021-p4-tabla-y-pestanas` del Back. **Estado al 2026-12-11**: J-181 enmienda el Front con la tarjeta del logro (T283, PR #103 del Front). J-182 y AD-327 enmiendan el panel de cada PI (T284 y T285, hotfix 0.12.1 del Front).

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front y `[Jefferson]` marca lo que solo él decide. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar con el código actual.

## Fase 0 · Descubrimiento

- [x] T220 Lectura de las cuatro capturas de P4 de Claudia y de los cinco pedidos de Jefferson, e inventario de P4 con su archivo y su línea · 2026-12-10
- [x] T221 Candidatas C-240 a C-253, dos rondas de auditoría con tres lentes y el crítico, spec con US-240 a US-247, seis `.feature` con 47 escenarios y este plan · 2026-12-10
- [x] T222 [Jefferson] Aprobar la spec con el merge de su PR hacia `develop`, autorizado sin pedir el sí desde el 2026-12-06 · 0,1 h · 2026-12-10 (PR #119, 6798da0)

## Fase 1 · Contrato

- [x] T230 [Back] Registro de los seis `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con 47 escenarios, 4 en pytest-bdd, 34 con `@delegado_a_vitest` y 9 con `@playwright`, y los conteos de la 015 y de la 020 después de los retiros [US-240..US-247] · 0,5 h · 2026-12-10 (506 aprobadas)
- [x] T231 [Back] BR-MEJORA-26 y BR-MEJORA-27, cambios fechados de BR-MEJORA-01, BR-MEJORA-14, BR-MEJORA-16 y BR-RESULTADOS-21, y `cumplimiento.md` regenerado [US-240..US-247] · 0,75 h · 2026-12-10 (matriz con 139 reglas y 0 huecos)
- [x] T232 [Back] Retiros y cambios fechados de los `.feature` de las specs 005, 014, 015 y 020 que nombran las tarjetas, la rejilla o la franja como recuadro, notas fechadas en US-125 a US-128 de la 015 y en US-221, US-222 y US-225 de la 020, y enmienda de la Clarification del ancho estable y de FR-027 de la 011 (FR-120, AD-323) [US-242] [US-246] [US-247] · 1 h · 2026-12-10
- [x] T233 [Front] Sección 13.2 de `docs/03-api/contrato.md` con `descripcion_pi`, `docs/01-arquitectura/frontend.md`, las dos guías de `docs/capacitacion/` con `tests/spec013/guia_del_profesor_ambiental.test.ts` y `tests/spec017/guias_docentes.test.ts`, y el MASTER.md con la pieza «Pestañas» y sin la regla que prohíbe centrar la columna, con `ui-con-nombre` y `ui-ux-pro-max` [US-245] · 1,25 h · 2026-12-10 (Front `0685fc8`, 78 pruebas de documentos y guías)

## Fase 3 · Back

- [x] T240 [Back] Rama `feat/021-p4-tabla-y-pestanas` desde `develop`, después de la fusión de esta spec · 0,1 h · 2026-12-10
- [x] T241 [Back] Pruebas y después `p.descripcion AS descripcion_pi` en `_PLAN` y la clave solo en `armar` de la ruta 13 de `app/rutas/resultados.py`, con `CLAVES_INDICADOR` y `CLAVES_RUTA_13` de 20 claves y el módulo de pasos de `descripcion_del_pi.feature` [US-241] · 1 h · 2026-12-10 (603 aprobadas; enmienda fechada de `alumnos_para_la_meta.feature` de la 015)
- [x] T242 [Back] `bash scripts/preflight.sh` y revisión de un modelo distinto del autor sobre el diff del Back [US-241] · 0,5 h · 2026-12-10 (preflight en la CI del PR #121; revisión de Codex gpt-6.2-sol sin bloqueantes, con el arreglo del paso del contrato)

## Fase 4 · Front

- [x] T250 [Front] Rama `feat/021-p4-tabla-y-pestanas` desde `develop` en `wt/front-021` · 0,1 h · 2026-12-10
- [x] T251 [Front] Respuesta simulada de seis PI, de 4.1 a 5.3, con las descripciones de AMB-2026 y cifras inventadas, en `e2e/api_simulada.ts` y en los datos de Vitest de `tests/spec021/` [US-240..US-247] · 0,5 h · 2026-12-10 (Codex)
- [x] T252 [Front] Pruebas y después la descripción del PI entre el título y el hallazgo, en la edición y en la lectura, opcional con un Back anterior (FR-111 y FR-112) [US-240] · 0,75 h · 2026-12-10 (Codex)
- [x] T253 [Front] Pruebas y después «Cómo va su sección» con la tabla sola, el texto provisional bajo la tabla y el esqueleto de una caja; se borran `TarjetaDeLaMeta.tsx`, `LeyendaDeLaRejilla` y las funciones de `meta.ts` sin uso, y se retiran o reescriben las pruebas de la tabla de `plan.md` (FR-113) [US-242] · 1,5 h · 2026-12-10 (Codex)
- [x] T254 [Front] Pruebas y después la lista de pestañas con el patrón de WAI-ARIA APG, la activación automática, el tabulador en la elegida, los paneles con `hidden`, el guardado pendiente al cambiar de pestaña y un solo PI sin lista (FR-114 a FR-116) [US-243] · 2,5 h · 2026-12-10 (Codex)
- [x] T255 [Front] Pruebas y después `estadoDelPi` en `src/servicios/mejora.ts`, compartida con «Guardar declaración», y el estado de ancho fijo dentro de cada pestaña (FR-117) [US-244] · 1 h · 2026-12-10 (Codex)
- [x] T256 [Front] Pruebas y después el bloque de cifras de cada panel y de cada bloque de lectura, con las funciones de la fila de la tabla, `fraseDeAlumnos`, `alumnosSinEvidencia` y «Resultados provisionales.» (FR-118) [US-247] · 1,25 h · 2026-12-10 (Codex)
- [x] T257 [Front] Pruebas y después `mx-auto max-w-3xl` en el `main` de P1 a P7 y P11, `mx-auto` en las tarjetas de `Ingreso.tsx` y `ActivarCuenta.tsx`, y `e2e/ancho_estable.spec.ts` con la columna centrada (FR-119) [US-246] · 1 h · 2026-12-10 (OpenCode y Claude)
- [x] T258 [Front] Las pruebas de Vitest y los humos de Playwright que llenan varios PI eligen la pestaña de cada PI, y `e2e/p4_pestanas.spec.ts` cubre los escenarios de `@playwright` de la spec (AD-325) [US-240] [US-242] [US-243] [US-247] · 1 h · 2026-12-10 (Codex; los humos con la API local quedan para T266)
- [x] T259 [Front] Revisión de un modelo distinto del autor sobre el diff del Front, con capturas a 375 y 1100 px [US-240..US-247] · 0,5 h · 2026-12-10 (Copilot gpt-6-luna; capturas de T265)

## Fase 5 · Pruebas y capturas

- [x] T260 [Back] Suite completa y `bash db/pruebas/correr_pruebas.sh`, con la cifra de partida de `develop` medida antes del cambio más las pruebas nuevas (SC-091) · 0,5 h · 2026-12-10 (CI del PR #121, 4348 aprobadas y 17 omitidas, «RESULTADO: todo pasó»)
- [x] T261 [Front] `npm run build`, `npm test` y `npx playwright test`, con la cifra de partida de `develop` más las pruebas nuevas y menos las retiradas de `plan.md` (SC-091) · 0,75 h · 2026-12-10 (1173 aprobadas en Vitest; Playwright sin los humos que piden la API local)
- [x] T262 [Back] El R-17 de la 410, la 411 y la 412 y el R-18 de 450002 salen iguales que antes, celda por celda (SC-092) · 0,25 h · 2026-12-10 (por lectura del código: el R-17 y el R-18 no importan app/rutas/resultados.py; ver audit.md)
- [x] T263 [Back] `python scripts/matriz_cumplimiento.py --front <ruta del Front> --comprobar` sin huecos y `pytest tests/aceptacion/pasos/test_lectura_gherkin_es.py` en verde (SC-090) · 0,25 h · 2026-12-10 (0 huecos y 506 aprobadas)
- [x] T264 [Front] Alto de la región «Análisis por indicador» con la respuesta de seis PI, menor que la mitad de 4472 px a 1100 px y de 5708 px a 375 px (SC-093) · 0,25 h · 2026-12-10 (1216 px a 1100 y 1640 px a 375)
- [x] T265 [Front] Capturas de P4 a 375, 1100 y 1920 px con la API simulada y datos inventados, en `notas_spec021/capturas/`, fuera de git (SC-094) · 0,5 h · 2026-12-10 (nueve capturas)
- [x] T266 [Front] Humo de Playwright en la vista previa de `develop`, después de la fusión [US-240..US-247] · 0,5 h · **Retirada**. La publicación de J-181 deja sin efecto este humo previo. La corrida en la vista previa queda sin constancia en git.

## Fase 6 · Auditoría

- [x] T270 [Back] `audit.md` con historia, escenario, prueba y resultado de los 47 escenarios, las pruebas retiradas con su escenario y la Verification fechada de BR-MEJORA-26 y BR-MEJORA-27 [US-240..US-247] · 1 h · 2026-12-10

## Fase 7 · Despliegue

- [x] T280 PR del Back y del Front hacia `develop`, fusionados con el Back primero, sin pedir el sí (permiso del 2026-12-06, AD-324) · 0,25 h · **Hecha**. El [PR Back #121](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/121) se fusiona antes que el [PR Front #103](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/103). Ambos apuntan a `develop`.
- [x] T281 Vista previa de `develop` del Back y del Front con el cupo de Vercel comprobado antes, para que Jefferson la revise con Claudia (AD-326) · 0,5 h · **Retirada**. La enmienda J-181 autoriza la publicación directa. La revisión en vista previa queda sin constancia en git.
- [x] T282 [Jefferson] Versión nueva de `develop` a `main` y Production, con el Back primero, el Front enseguida y el humo sobre Production, después de su revisión · 0,5 h · **Hecha**. `MEMORIA.md` registra la salida con Front v0.12.0 y Back v0.11.1 por J-181. El tag del Front precede al del Back. La memoria del Front registra la comprobación sin claves al publicar el ajuste v0.12.1.

> **Cambio del 2026-12-11 (J-181).** Los cuatro pedidos del 2026-12-11 son los cambios de esta spec más J-181, así que T281 y T282 no esperan la revisión en la vista previa que pedía AD-326. La spec sale a Production con el Front 0.12.0 y el Back 0.11.1. T253 se lee con T283, porque «Cómo va su sección» ya no queda con la tabla sola ni con un esqueleto de una caja.

## Fase 8 · Enmienda J-181 del 2026-12-11

- [x] T283 [Front] J-181 en el Front, PR #103. La tarjeta del logro de P6 (`TarjetaDelLogro` de `src/componentes/LogroDelPi.tsx`) va antes de la tabla en «Cómo va su sección», sin «Sección N de CÓDIGO», con `MisLogros.tsx` que la comparte; `EsqueletoDeComoVa` reserva tres tarjetas del logro y la caja de la tabla; la celda «% sobre el total» escribe «Sin dato» solo sin calificaciones o sin nivel esperado; la tarjeta escribe el estado de su fila, así que un PI en ámbar dice «Cerca de la meta»; las dos barras llevan `forced-colors:forced-color-adjust-none`; el MASTER.md, `frontend.md` y la guía de Ambiental lo describen (FR-208) [US-300] [US-242] [US-245] · 2026-12-11 (`tests/spec021/barra_del_logro.test.tsx`, `resultado_carga.test.tsx` y `documentos.test.ts` y `e2e/p4_pestanas.spec.ts`)

## Fase 9 · Enmienda J-182 y AD-327 del 2026-12-11

- [x] T284 [Front] J-182 y AD-327 en el Front, por `hotfix/0.12.1` hacia `main` (Front 0.12.1). `InicioDelPi` de `src/componentes/AnalisisPorIndicador.tsx` dibuja el rótulo «Qué mide el PI <código>» sobre la descripción en `text-base`, y el bloque de cifras empieza con `franjaProvisional(datos)` en la edición y en la lectura. `tests/spec021/resultado_carga.test.tsx` enmienda cuatro pruebas y reemplaza la de lo provisional por un esquema de tres casos, y MASTER.md, `frontend.md`, las guías de Ambiental y de Química y `tests/spec021/documentos.test.ts` describen el cambio.
- [x] T285 [Back] La spec, `descripcion_del_pi.feature`, `cifras_junto_a_la_escritura.feature`, `documentos.feature`, BR-MEJORA-27 y la cuenta de `test_lectura_gherkin_es.py`, que pasa de 66 a 68 casos y de 49 a 51 en Vitest.
