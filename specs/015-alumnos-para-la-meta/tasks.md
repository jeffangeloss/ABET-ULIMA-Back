# Tasks: Cuántos alumnos le faltaron a la sección para la meta

**Input**: spec.md, plan.md · **Estado al 2026-12-05**: spec aprobada por Jefferson en el chat el 2026-12-05 («Apruebo la spec 015»), en `docs/015-alumnos-para-la-meta` del Back, empujada el 2026-12-06 con el PR #69 hacia `develop`. Cada tarea lleva su estimación en horas, que suma unas 23

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front y `[Jefferson]` marca lo que solo él decide. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar.

## Fase 0 · Descubrimiento

- [x] T001 Lectura del tablero de Stefanny y de P2, P4 y P6, conversación con Jefferson («si llegó a la meta y cuántos alumnos le faltaron», «que vea un aviso de que faltan esos alumnos», «la segunda, también en mis logros por SO») y boceto en texto · 2026-12-05
- [x] T002 Candidatas, auditoría con tres lentes y el crítico, decisión de Jefferson sobre el dibujo («Entra ahora»), spec y cuatro `.feature` · 2026-12-05
- [x] T003 [Jefferson] Aprobar la spec y J-95 a J-100 · 0,1 h · 2026-12-05, «Apruebo la spec 015»

## Fase 1 · Contrato

- [x] T010 [Back] Registro de los cuatro `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con el conteo de 41 escenarios, 13 en pytest-bdd, 26 con `@delegado_a_vitest` y 2 con `@playwright` [US-124..US-128] · 0,5 h · 2026-12-06, con 61 casos y la matriz regenerada
- [x] T011 [Back] BR-RESULTADOS-20 (las tres cifras de la meta) y BR-RESULTADOS-21 (P6 escribe la frase sin recalcular) en `specs/features/resultados/resultados.spec.md`, con el cambio fechado de BR-RESULTADOS-09 y BR-RESULTADOS-11 [US-124] [US-127] · 0,75 h · 2026-12-06
- [x] T012 [Back] BR-MEJORA-15 (los conteos de la cabecera de la ruta 13) y BR-MEJORA-16 (P4 abre con la respuesta de la meta y depende solo de la ruta 13) en `specs/features/mejora/mejora.spec.md`, con el cambio fechado de BR-MEJORA-14 [US-125] [US-126] [US-128] · 0,75 h · 2026-12-06, con el de BR-MEJORA-01 por las claves de la cabecera
- [x] T013 [Front] Cambio fechado de las secciones 12.2 y 13.2 de `docs/03-api/contrato.md` con las claves nuevas y su ejemplo, enmienda fechada de ADR-008 y sección de P4 y P6 en `docs/01-arquitectura/frontend.md` [US-124] [US-126] · 0,75 h · 2026-12-06, commit dfef6d2 del Front
- [x] T014 [Front] MASTER.md del sistema de diseño desde ADR-013 con `ui-con-nombre` y `ui-ux-pro-max`, sin cambiar tokens, con la tarjeta, la leyenda y la rejilla nombradas [US-125] [US-128] · 0,5 h · 2026-12-06, commit dfef6d2 del Front; del generador se descartan su paleta y las fuentes de Google

## Fase 3 · Back

- [x] T020 [Back] Rama `feat/015-alumnos-para-la-meta` desde `develop` en `wt/back-015-feat` · 0,1 h · 2026-12-06, desde `develop` 24e1abb
- [x] T021 [Back] Pruebas del redondeo (3 con 66,7, 16 con 81,3, 21 con 81, 22 y 11 con 80, 10 con 100 y la meta de 0) y después la función pura junto a `en_meta()` [US-124] · 1 h · 2026-12-06, 21 pruebas fallaron con `AttributeError` antes de la función
- [x] T022 [Back] Prueba de la comparación con `ROUND(numeric, 1)` de PostgreSQL para calificados de 1 a 60 y metas de 50,0 a 100,0 en pasos de 0,1, en la base desechable de la suite [US-124] · 1 h · 2026-12-06, 60 × 501 metas contra PostgreSQL sin diferencias; la prueba falla si la función usa `float` (16 con 81,3)
- [x] T023 [Back] Pruebas de la 412, de las rutas 12 y 13 iguales y de R-PRUEBA-APROBADO, y después las tres claves en `_indicador()`, con las pruebas de lista cerrada de las dos rutas [US-124] · 1,25 h · 2026-12-06, fallaron con `KeyError` antes de las claves
- [x] T024 [Back] Pasos de la copia con la columna 5.3 vacía en todas las filas y del conjunto R-PRUEBA-SIN-META, y los escenarios de nulos [US-124] · 1 h · 2026-12-06, con R-PRUEBA-SIN-META en `tests/cargas_de_prueba.py`
- [x] T025 [Back] Pruebas de la cabecera con los cuatro exports y el duplicado de una fila rechazada por la nota, y después los dos conteos sobre `abet.rechazo_fila` en la misma instantánea [US-126] · 1,25 h · 2026-12-06, fallaron con `KeyError` antes de la cabecera, y quitar el `DISTINCT` hace fallar una prueba
- [x] T026 [Back] Escenario del reemplazo de la carga con error y de la lista cerrada de la cabecera [US-126] · 0,5 h · 2026-12-06
- [x] T027 [Back] `bash scripts/preflight.sh` y revisión de un modelo distinto del autor sobre el diff del Back [US-124] [US-126] · 0,5 h · 2026-12-06, revisor Opus sobre 7fad3fd sin errores importantes; el nombre de una prueba se corrigió

## Fase 4 · Front

- [x] T030 [Front] Rama `feat/015-alumnos-para-la-meta` desde `develop` en `wt/front-015` · 0,1 h · 2026-12-06, desde `develop` 00eec7d
- [x] T031 [Front] Pruebas y después la función pura de la frase, con singular y plural, el nivel desde `nivel_esperado`, las cuatro ramas y ninguna frase sin las claves [US-125] [US-127] · 1 h · 2026-12-06, commit 4262fd6 del Front, `meta.test.ts` falló sin el módulo
- [x] T032 [Front] Pruebas y después el orden de P4, con «Cómo va su sección» antes de «Rechazos», su propio estado de la ruta 13 y el esqueleto, sin romper las pruebas de la spec 005 [US-125] · 1,5 h · 2026-12-06, commit 4262fd6 del Front
- [x] T033 [Front] Pruebas y después la tarjeta por PI, con el estado, la cifra, la frase, el texto vigente sin dato y el de los sin evidencia [US-125] [US-126] · 1,5 h · 2026-12-06, commit 4262fd6 del Front
- [x] T034 [Front] Pruebas y después el aviso de rechazos una sola vez, con alumnos y filas, singular y plural, y la coordinación [US-126] · 1 h · 2026-12-06, commit 4262fd6 del Front
- [x] T035 [Front] Pruebas y después la rejilla de 10 por fila, la marca de la meta, el borde doble, el tope de 60 y la leyenda [US-128] · 1,5 h · 2026-12-06, commits 4262fd6 y 61d7cb7 del Front, con la marca de la meta como barra en el hueco
- [x] T036 [Front] Pruebas y después la frase en P6 en un elemento propio, igual a la de P4 [US-127] · 0,75 h · 2026-12-06, commit 4262fd6 del Front
- [x] T037 [Front] `e2e/api_simulada.ts` con las claves nuevas y `e2e/meta_de_la_seccion.spec.ts` con los dos escenarios de Playwright [US-125] [US-128] · 1 h · 2026-12-06, commits 4262fd6 y 61d7cb7 del Front, probadas con mutaciones
- [x] T038 [Front] Revisión de `impeccable` sobre la jerarquía de la tarjeta, con el MASTER.md como guía [US-125] [US-128] · 0,5 h · 2026-12-06, a mano con `craft-floor.md` y `layout.md` sobre las capturas
- [x] T039 [Front] Revisión de un modelo distinto del autor sobre el diff del Front [US-125..US-128] · 0,5 h · 2026-12-06, revisor Opus en dos pasadas; la marca de la meta sobre un cuadrito lleno se corrigió en 61d7cb7

## Fase 5 · Pruebas y capturas

- [x] T040 [Back] Suite completa y `bash db/pruebas/correr_pruebas.sh`, con la cifra de partida de `develop` más las pruebas nuevas [US-124] [US-126] · 0,5 h · 2026-12-06, 3026 aprobadas y 15 omitidas, y «RESULTADO: todo pasó»
- [x] T041 [Front] `npm run build`, `npm test` y `npx playwright test`, con la cifra de partida de `develop` más las pruebas nuevas [US-125..US-128] · 0,5 h · 2026-12-06, build sin errores, Vitest 506 y 1 `todo`, Playwright 31 y las 4 de humo como antes
- [x] T042 [Back] El R-17 de la 412 y de la 410 sale igual que antes del cambio, celda por celda [US-124] · 0,5 h · 2026-12-06, 516 celdas iguales salvo el inicio y el fin de la corrida en «Constancia»
- [x] T043 [Back] `python scripts/matriz_cumplimiento.py --front <ruta del Front> --comprobar` sin huecos y `pytest tests/aceptacion/pasos/test_lectura_gherkin_es.py` en verde [US-124..US-128] · 0,25 h · 2026-12-06, 93 reglas y 0 huecos, y 224 aprobadas
- [x] T044 [Front] Capturas de antes y después de P4 y P6 a 1100 y 375 px, solo con la API simulada y datos inventados [US-125] [US-127] [US-128] · 0,5 h · 2026-12-06, 8 capturas en `notas_spec015/capturas/`, fuera del repositorio
- [x] T045 [Front] Humo de Playwright de P4 y P6 en la vista previa de `develop`, después de la fusión (C-18) [US-125] [US-127] · 0,5 h · **Retirada**. La publicación v0.4.0 deja sin efecto este humo previo. La corrida de P4 y P6 en la vista previa queda sin constancia en git.

## Fase 6 · Auditoría

- [x] T050 [Back] `audit.md` con historia, escenario, prueba y resultado de los 41 escenarios [US-124..US-128] · 0,75 h · 2026-12-06

## Fase 7 · Despliegue

- [x] T070 [Jefferson] Permiso para empujar las ramas y abrir los PR en borrador hacia `develop` · 0,1 h · 2026-12-06, «Sube la rama de la spec 015», con el PR #69 del Back; y el 2026-12-06, para la construcción, «Súbela, únela el 12», con los PR #70 del Back y #50 del Front abiertos listos
- [x] T071 [Jefferson] Fusión después del 12-12-2026, o antes con su permiso expreso sabiendo que los profesores de Química ven las tarjetas nuevas, en orden con las ramas 012 y 013 · 0,25 h · Permiso del 2026-12-06: «Súbela, únela el 12». Orden previsto: 012 (#67 del Back y #47 del Front), 013 y 015 (#70 del Back y #50 del Front), cada uno con el Back antes que el Front y puesto al día con `develop` · Hecha el 2026-12-06 con el «Sí, todo» de Jefferson, dicho con la congelación: Back #70 (9a33cb8) y Front #50 (6fd372f), después de la 012; la 013 queda fuera
  - 2026-12-06, «Sí, únelo ahora»: el PR #69 de la spec, solo con documentos, entra a `develop` antes del 12-12-2026. La fusión del código de la construcción sigue pidiendo su permiso.
