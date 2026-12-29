# Tasks: Identidad visual de la Universidad de Lima en el Front

**Input**: spec.md, plan.md · **Estado al 2026-12-05**: spec aprobada por Jefferson en el chat el 2026-12-05 («Apruebo la spec 014») y construida en `feat/014-identidad-visual-ulima` del Front (PR #48 en borrador del Front, con el PR #68 de esta spec). Faltan T062 y T071. `develop` sigue congelada hasta el 12-12-2026. Cada tarea lleva su estimación en horas, que suma unas 14

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front y `[Jefferson]` marca lo que solo él decide. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar.

## Fase 0 · Descubrimiento

- [x] T001 Medición del sitio de la universidad, boceto desechable con capturas de P1-error, P2, P6 y P8, y aprobación de la dirección por Jefferson («con el logo tambiém») · 2026-12-05
- [x] T002 Candidatas, auditoría con tres lentes y el crítico, revisión de `impeccable`, spec y tres `.feature` · 2026-12-05
- [x] T003 [Jefferson] Aprobar la spec, D-71 y J-88 a J-94 · 2026-12-05, «Apruebo la spec 014»

## Fase 1 · Contrato

- [x] T010 [Back] Registro de los tres `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con historias de tres dígitos y el conteo de 21 escenarios, 14 en Vitest y 7 en Playwright [US-119..US-123] · 2026-12-05
- [x] T011 [Back] Cambio fechado de FR-017 en `specs/008-ciclo-quimica-industrial/spec.md`, sin cambiar los títulos de sus escenarios, y la fila de `specs/README.md` [US-119] · 2026-12-05
- [x] T012 [Front] ADR-013 propuesto, con la paleta, la pila tipográfica, el logo y el alcance de las mayúsculas, y la sección del sistema visual de `docs/01-arquitectura/frontend.md` [US-119] [US-120] · 2026-12-05, ADR-013 y sección 14

## Fase 4 · Front

- [x] T020 [Front] Rama `feat/014-identidad-visual-ulima` desde `develop` (b0fa302) en un worktree aparte de `wt/front-012` · 2026-12-05, `wt/front-014`
- [x] T021 [Front] Pruebas de US-119 en `tests/spec014/identidad_visual.test.tsx` y después los tokens de `src/index.css`, `marca`, la pila tipográfica y los pares de `estilos.ts`, con el comentario sin «azul» [US-119] · 2026-12-05
- [x] T022 [Front] Prueba del archivo del logo y copia saneada en `public/logo-ulima.svg` (9 694 bytes, sin metadatos de Inkscape, con `role="img"` y `aria-label`) [US-120] · 2026-12-05
- [x] T023 [Front] Pruebas de US-120 y después el encabezado blanco de ancho completo, el logo como `<img>` con ancho y alto, el nombre y el menú en mayúsculas, el subrayado `marca` y la franja como borde de la página [US-120] · 2026-12-05
- [x] T024 [Front] Pruebas de US-121 y después `boton`, `botonSecundario`, `campo` y `tarjeta`, con los estados de puntero y de pulsado de `emil-design-eng` sin transiciones nuevas [US-121] · 2026-12-05
- [x] T025 [Front] Bordes completos en `Mensaje.tsx`, `Espera.tsx`, la franja de `ComoVaSuSeccion.tsx` y las tarjetas de estado de `ResultadoCarga.tsx` [US-121] · 2026-12-05, también SubirExport, Cargas e Ingreso
- [x] T026 [Front] Regla `thead th` en `@layer base`, fondo #E6E6E6 de las barras y contorno blanco de la línea de la meta de P8 [US-122] · 2026-12-05
- [x] T027 [Front] `Titulo.tsx` en mayúsculas por CSS y en negrita, y `e2e/identidad_ulima.spec.ts` con los siete escenarios de Playwright [US-122] [US-123] · 2026-12-05
- [x] T028 [Front] Bandera `i` en las guardias de correos de `e2e/humo_resumen.spec.ts` y comentario de la franja en `e2e/visual.spec.ts` [US-123] · 2026-12-05
- [x] T032 [Front] Revisión de un agente de otro proveedor sobre el diff, con `impeccable` como guía de la crítica [US-119..US-123] · 2026-12-05, revisión del líder (Opus) y no de otro proveedor, con dos correcciones devueltas al Implementer
- [x] T029 [Front] Enmienda del 2026-12-11 (J-183): «ABET ULIMA» sin «, carga del R-17» en `MarcaDelSistema` de `src/App.tsx` y en el `<title>` de `index.html`, con las pruebas de `tests/spec014/identidad_visual.test.tsx`, `tests/spec014/tarjeta_de_ingreso.test.tsx` y `tests/spec008/sistema_visual.test.tsx` [US-120] [US-123] [US-288] · 2026-12-11, rama `fix/titulo-abet-ulima` del Front
- [x] T030 [Front] Enmienda del 2026-12-11 (J-184): `public/icono-abet.svg` y su enlace `rel="icon"` en `index.html`, con la prueba «La pestaña muestra el ícono de barras con la meta servido desde el mismo origen» en `tests/spec014/identidad_visual.test.tsx` [US-120] · 2026-12-11, rama `fix/icono-abet-pestana` del Front

## Fase 5 · Pruebas y capturas

- [x] T040 [Front] `npm run build` y `npm test`, con al menos las 423 aprobadas y 1 pendiente de `develop` (b0fa302) más las nuevas [US-119..US-123] · 2026-12-05, 440 aprobadas y 1 todo
- [x] T041 [Front] `npx playwright test`, con `e2e/visual.spec.ts` y el humo de Playwright de las specs 008 y 009 [US-120] [US-123] · 2026-12-05, 28 passed; el humo espera las contraseñas
- [x] T042 [Front] Preflight del Front y comprobación de que ningún texto de `src/` cambió [US-123] · 2026-12-05
- [x] T043 [Back] `python scripts/matriz_cumplimiento.py --front <ruta del Front> --comprobar`, aunque no cambie ningún texto, como constancia [US-123] · 2026-12-05, 0 huecos
- [x] T044 [Back] `pytest tests/aceptacion/pasos/test_lectura_gherkin_es.py` en verde [US-119..US-123] · 2026-12-05, 203 aprobadas
- [x] T060 [Front] Capturas de antes desde b0fa302 de Ingreso, Ingreso con error y P2 a P8 a 1100 y 375 px, solo con la API simulada y datos inventados · 2026-12-05, `demo_spec014/antes`
- [x] T061 [Front] Capturas de después de las mismas pantallas, con la nota de que salen de la Mac · 2026-12-05, `demo_spec014/despues`
- [ ] T062 [Front] Captura de P7 de nuevo cuando `feat/012-zip-r17-coordinacion` entre a `develop` · 0,1 h · **Sin constancia**. La captura nueva de P7 tras la spec 012 queda sin constancia en git.

## Fase 6 · Auditoría

- [x] T050 [Back] `audit.md` con historia, escenario, prueba y resultado de los 21 escenarios [US-119..US-123] · 2026-12-05
- [x] T051 [Back] Enmienda del 2026-12-09 de la spec 011: se retira «La línea de la meta se ve sobre cualquier tramo de la barra de P8», la cabecera de US-122 se comprueba en P4 y los colores de US-122 leen solo `COLORES` de P6, con 20 escenarios en `test_lectura_gherkin_es.py` [US-122] · 2026-12-09

## Fase 7 · Despliegue

- [x] T070 [Jefferson] Permiso para empujar `feat/014-identidad-visual-ulima` del Front y `docs/014-identidad-visual-ulima` del Back y abrir los PR en borrador hacia `develop`, sabiendo que el push publica el logo en el repositorio público · 0,1 h. Hecha el 2026-12-05 («Sí, empuja»), con el PR #68 y el PR #48 del Front
- [ ] T071 [Jefferson] Fusión después del 12-12-2026, en el orden 012, 013 y 014 con rebase, y con D-71 cerrada (J-94) · 0,5 h · **Sin constancia**. El Front publica la 014 en v0.4.0 y el [PR Back #136](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/136) se fusiona el 2026-12-11. El orden previsto después del 12 de diciembre y el cierre de D-71 quedan sin constancia en git.
