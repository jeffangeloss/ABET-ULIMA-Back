# Tasks: Textos con las palabras de la Universidad de Lima, sin señales de redacción generada

**Input**: spec.md, plan.md · **Estado al 2026-12-10**: spec aprobada con el merge del PR #111 del Back a las 12:20, construida en las ramas `feat/020-textos-sin-ia` del Back (PR #114) y del Front (PR #93), revisada por otro proveedor y publicada con la 0.10.0, el Back en Production a las 14:35 y el Front a las 14:36. `audit.md` cruza cada escenario con su prueba. Cada tarea lleva su estimación en horas, que suma unas 32

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front y `[Jefferson]` marca lo que solo él decide. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar con el texto actual (FR-107). Los textos exactos salen de `textos.md`, y cada tarea nombra sus filas. Las tareas de contrato van en las ramas `feat/020-textos-sin-ia` del Back y del Front como sus primeros commits, porque un `.feature` cerrado o una guía con el texto nuevo falla hasta que el código cambia, así que T170 y T180 crean esas ramas antes de T160.

## Fase 0 · Descubrimiento

- [x] T150 Lectura de la captura de P4 y del pedido de Jefferson («borremos toda señal de IA», «redacción alineada a maestros»), inventario de los textos visibles del Front y del Back con su archivo y su línea, señales T01 a T16 y glosario de maestros de la universidad · 2026-12-10
- [x] T151 Fase 1, que clasifica cada texto, y fase 2, que propone el texto nuevo con su maestro o su edición mínima y lo verifica contra el código, con la tabla `textos.md` de 74 filas · 2026-12-10
- [x] T152 Candidatas C-220 a C-232, auditoría con tres lentes y el crítico, spec con US-220 a US-233, nueve `.feature` con 62 escenarios y este plan · 2026-12-10
- [x] T153 [Jefferson] Aprobar la spec con el merge de su PR hacia `develop`, autorizado sin pedir el sí desde el 2026-12-06 · 0,1 h · 2026-12-10 (12:20, merge del PR #111)

## Fase 1 · Contrato

- [x] T160 [Back] Registro de los nueve `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con 62 escenarios, 15 en pytest-bdd, 46 con `@delegado_a_vitest` y 1 con `@playwright` [US-220..US-233] · 0,5 h · 2026-12-10 (Back `87c3a24`, 62 escenarios con 95 casos)
- [x] T161 [Back] Cambio fechado de las reglas de las specs vivas `r17`, `r18`, `resultados`, `mejora`, `carga-export` y `avance` que citan un texto que cambia, con el texto nuevo en la regla y el anterior solo en su línea «Cambio del» [US-220..US-230] · 1,5 h · 2026-12-10 (Back `87c3a24`, en `r17`, `r18`, `resultados`, `mejora` y `carga-export`; `avance` no cambia, como anota `audit.md`)
- [x] T162 [Back] Cambio fechado de los 24 `.feature` cerrados de la lista de `plan.md`, con el paso nuevo y el texto anterior en un comentario fechado, y de sus pasos de pytest-bdd [US-220..US-230] · 3 h · 2026-12-10 (Back `87c3a24`, con 27 fallas esperadas antes del código)
- [x] T163 [Back] Enmienda fechada de la spec 015 (FR-008, FR-009, FR-011, FR-012, FR-013, J-98, J-99 y su primera pregunta de Clarifications), de US-41 de la spec 004 y de `plantillas/README.md` [US-220] [US-221] · 0,75 h · 2026-12-10 (Back `87c3a24`)
- [x] T164 [Front] Cambio fechado de `docs/03-api/contrato.md`, `docs/01-arquitectura/frontend.md` y el ADR-008 con los textos nuevos, y el título nuevo de P6 en las dos filas de `docs/specs/feature-index.md` que lo nombran [US-220..US-230] · 1 h · 2026-12-10 (Front `87241b0`)
- [x] T165 [Front] Las dos guías de `docs/capacitacion/` con las citas nuevas, junto con `tests/spec013/guia_del_profesor_ambiental.test.ts` y `tests/spec008/guia_y_privacidad.test.ts`, que hoy exigen «No usar como evidencia oficial.» [US-231] · 1 h · 2026-12-10 (Front `87241b0`)
- [x] T166 [Front] MASTER.md con `ui-con-nombre` y `ui-ux-pro-max`, con una sección de textos que trae una fila por J-150 a J-158 y su maestro, T01 a T16 en la lista de chequeo de la sección 5 y las filas de la rejilla y de la leyenda con los textos nuevos [US-232] · 0,75 h · 2026-12-10 (Front `87241b0`, sin tocar ningún token)

## Fase 3 · Back

- [x] T170 [Back] Rama `feat/020-textos-sin-ia` desde `develop`, después de la fusión de la spec 019, en `wt/back-020-feat` (AD-303) · 0,1 h · 2026-12-10 (desde `develop` `647a26c`, en `wt/back-020-feat`)
- [x] T171 [Back] Pruebas y después la franja del R-17, el 409 de la declaración y el hallazgo de la ruta 13 sin el código del conjunto (G4-133, G4-134, G4-027, G4-086 y G4-088) [US-220] · 1,25 h · 2026-12-10 (Back `553c156`)
- [x] T172 [Back] Pruebas y después los encabezados P y Q de la tabla ampliada del R-17, con el ajuste en varias líneas, los anchos de 10, 23 y 19 y el alto de su fila (G4-131, G4-132 y FR-108) [US-223] · 1 h · 2026-12-10 (Back `553c156`, con la fila 28 del R-17 a 64 de alto)
- [x] T173 [Back] Pruebas y después el aviso de puntaje con «niveles», «1 punto» y «el sistema» (G4-065) [US-224] · 0,5 h · 2026-12-10 (Back `553c156`)
- [x] T174 [Back] Pruebas y después la hoja Constancia del R-17, con la huella, la frase final y «Columnas de PI» con su unidad (G4-152, G4-123 y G4-161) [US-227] · 0,75 h · 2026-12-10 (Back `553c156`)
- [x] T175 [Back] Pruebas y después el 410 de la activación, el 409 del R-18 propuesto y la hoja Constancia del R-18 con el origen y el mapa de los motivos (G4-017, G4-015, G4-177, G4-224 y G4-225) [US-229] [US-230] · 1 h · 2026-12-10 (Back `553c156`)
- [x] T176 [Back] `tests/test_frases_retiradas.py` con la lista cerrada del Back, `ast` sin comentarios ni docstrings, la excepción de `abet_carga/__main__.py`, la pasada por los documentos y sus mutantes (SC-084) [US-233] · 1 h · 2026-12-10 (Back `553c156`, con los tres arreglos de la revisión de Codex y cuatro mutantes de la guarda)
- [x] T177 [Back] `bash scripts/preflight.sh` y revisión de un modelo distinto del autor sobre el diff del Back [US-220..US-233] · 0,5 h · 2026-12-10 («Revisión previa sin fallas (todo)» y la revisión de Codex (gpt-6.2-sol), con X1 a X3 resueltos)

## Fase 4 · Front

- [x] T180 [Front] Rama `feat/020-textos-sin-ia` desde `develop`, después de la fusión de la spec 019, en `wt/front-020` (AD-303) · 0,1 h · 2026-12-10 (desde `develop` `a35bd98`, en `wt/front-020`)
- [x] T181 [Front] Pruebas y después la franja de P4, P6 y P8 a P10 y la Constancia de P4 (G1-140, G1-141, G3-001, G1-017 y G1-019) [US-220] [US-227] · 1 h · 2026-12-10 (Front `4aecc82`)
- [x] T182 [Front] Pruebas y después la frase de alumnos solo cuando faltan y sin la cifra que pedía la meta, `hayRejilla` desde `cuadritosDe()` y la frase de P6 solo en los PI que no llegan (G1-097 a G1-104 y J-154) [US-221] · 2,5 h · 2026-12-10 (Front `4aecc82`, con `hayRejilla` según la enmienda de AD-300 de `audit.md`)
- [x] T183 [Front] Pruebas y después la leyenda de los cuadritos y la del semáforo (G1-049 a G1-052, G1-133 y G1-134) [US-222] · 1 h · 2026-12-10 (Front `4aecc82`)
- [x] T184 [Front] Pruebas y después los encabezados de P4, las cifras de P6 con `alumnos(n)` y «Sin calificaciones» en P4 y P6 (G1-039, G1-044, G1-045, G2-105, G2-114, G2-107 y G1-131) [US-223] · 1,5 h · 2026-12-10 (Front `4aecc82` y `a87cec7`, con `alumnos()` único en `meta.ts`)
- [x] T185 [Front] Pruebas y después «Antes de subir», el consejo del nivel fuera de escala y las glosas de PI y SO (G1-146, G1-147, G1-159, G1-150, G1-036, G2-126 y N-01) [US-224] [US-225] · 1,5 h · 2026-12-10 (Front `4aecc82`)
- [x] T186 [Front] Pruebas y después los textos del export, la huella de P5, los botones que abren P4 y los avisos del enlace, del periodo y del .zip (G2-051, G2-146, G2-147, G1-031, G1-165, G2-098, G2-100, G2-118, G2-160, G2-030, G2-042 y G2-142) [US-226..US-229] · 1,5 h · 2026-12-10 (Front `4aecc82`)
- [x] T187 [Front] Pruebas y después el tablero sin cargas publicadas y «Declaración pendiente.» en P7 (G3-008 y G2-139) [US-230] · 0,5 h · 2026-12-10 (Front `4aecc82`)
- [x] T188 [Front] Prueba de frases retiradas con la lista cerrada del Front sobre `piezasDeFuentes()`, la pasada por los documentos y su mutante [US-233] · 1 h · 2026-12-10 (Front `4aecc82`, con su mutante)
- [x] T189 [Front] Revisión de un modelo distinto del autor sobre el diff del Front [US-220..US-233] · 0,5 h · 2026-12-10 (revisión de OpenCode (DeepSeek v4.1 Flash), con O1 a O4 en `audit.md`)

## Fase 5 · Pruebas y capturas

- [x] T190 [Back] Suite completa y `bash db/pruebas/correr_pruebas.sh`, con la cifra de partida de `develop` medida antes del cambio más las pruebas nuevas (SC-081) · 0,5 h · 2026-12-10 (4279 aprobadas y 15 omitidas en 681 s, 97 más que la partida, y 119 «ok» en `correr_pruebas.sh`)
- [x] T191 [Front] `npm run build`, `npm test` y `npx playwright test`, con la cifra de partida de `develop` más las pruebas nuevas, y `RESERVA_DE_LA_BARRA` medida de nuevo (AD-303 y SC-081) · 0,75 h · 2026-12-10 (`npm run build` sin errores, 1168 aprobadas y 1 pendiente en Vitest, 104 aprobadas en `--project=otros`)
- [x] T192 [Back] El R-17 de la 410, la 411 y la 412 y el R-18 de 450002 salen con las mismas cifras que antes, celda por celda, y solo cambian los textos de `textos.md` (SC-082) · 0,5 h · 2026-12-10 (28 celdas distintas, ninguna cifra, con la 413 y la 414 que anota `audit.md`)
- [x] T193 [Back] `python scripts/matriz_cumplimiento.py --front <ruta del Front> --comprobar` sin huecos y `pytest tests/aceptacion/pasos/test_lectura_gherkin_es.py` en verde (SC-080) · 0,25 h · 2026-12-10 (32 historias, 237 escenarios, 137 reglas y 0 huecos)
- [x] T194 [Front] Humo con `e2e/meta_de_la_seccion.spec.ts` ampliada, con P4 de una sección que llega y otra que no, la franja y la leyenda nuevas a 375 y 1100 px, y P6 (AD-305) [US-221] [US-222] · 1 h · 2026-12-10 (5 aprobadas en `e2e/meta_de_la_seccion.spec.ts`)
- [x] T195 [Front] Capturas de antes y después de P4 a 375 y 1100 px con la API simulada y datos inventados, fuera de git (SC-083) · 0,5 h · 2026-12-10 (seis capturas en `notas_spec020/capturas/`, fuera de git)
- [x] T196 [Front] Humo de Playwright en la vista previa de `develop`, después de la fusión [US-220] [US-221] · 0,5 h · 2026-12-10 (humo local sobre `develop`, con 7 y 5 omitidas, 8 en `activacion` y 8 y 3 omitidas en `humo_tablero`, como anota `audit.md`)

## Fase 6 · Auditoría

- [x] T200 [Back] `audit.md` con historia, escenario, prueba y resultado de los 62 escenarios, y la Verification fechada de las reglas que cambian [US-220..US-233] · 1 h · 2026-12-10 (este cierre)

## Fase 7 · Despliegue

- [x] T210 PR del Back y del Front hacia `develop`, fusionados con el Back primero, sin pedir el sí (permiso del 2026-12-06) · 0,25 h · 2026-12-10 (Front #93 a las 13:39 y Back #114 a las 13:54, con el Front primero como anota `audit.md`)
- [x] T211 Versión nueva de `develop` a `main` en los dos repositorios, después de la versión de la spec 019, con el cupo de Vercel comprobado antes (AD-302) · 0,5 h · 2026-12-10 (Back 0.10.0 en `main` con el tag `v0.10.0` a las 14:35 y Front a las 14:36, con el cupo de Vercel comprobado antes, 69 de los 100 despliegues diarios usados a las 14:13, y 71 a las 14:37)
- [x] T212 Production con el Back primero y el Front enseguida, en la misma ventana, y el humo sobre Production [US-220..US-233] · 0,5 h · 2026-12-10 (Back en Production a las 14:35 y Front a las 14:36, con el humo de Production en salida 0)
