# Tasks: Evolución del curso y competencias por estadío

**Input**: spec.md, plan.md · **Estado al 2026-12-07**: spec aprobada por la fusión del PR #64 y enmendada a las 13:13 (Lima) por la decisión «idéntica con profesor». D-32, D-38, D-59, D-60 y J-114 conservan sus valores provisionales. Las estimaciones de T003 a T054 suman 74,5 h e incluyen T010.

Cada tarea lleva al comienzo el lugar donde ocurre, como en las specs anteriores. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es la base como código de `db/` con sus pruebas en el clúster desechable o su corrida en Neon desde el Windows, y `[Jefferson]` marca lo que solo él decide, autoriza o corre. Mientras J-72 conserve su valor provisional, ninguna tarea escribe en develop ni en la rama principal de Neon. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar.

## Fase 0 · Descubrimiento

- [x] T001 Candidatas, auditoría con tres lentes y el crítico, spec y cinco `.feature` · 2026-11-25
- [x] T002 [Jefferson] Aprobación de la spec mediante la fusión del PR #64 y decisión «idéntica con profesor» para P9 y P10 · 2026-12-07
- [ ] T003 [Jefferson] Llevar D-59 a Claudia León y a la coordinación, recordar D-32 y D-38 a la coordinación de Ambiental y a la Oficina de Calidad y llevar D-60 a la coordinación de Industrial [US-100] [US-102] [US-103] · 0,5 h

## Fase 1 · Contrato

- [x] T010 [Back] BR-RESULTADOS-16 a BR-RESULTADOS-19 (propuestas) en `specs/features/resultados/resultados.spec.md`, con las rutas 23 a 25, la unidad «mediciones» y la excepción fechada de BR-RESULTADOS-10 para P9 y P10 [US-100..US-104] · 1,5 h
- [x] T011 [Front] §17 de `docs/03-api/contrato.md` con las rutas 23, 24 y 25, sus listas cerradas, el filtro de profesor y un ejemplo inventado, la tabla general con la ruta 19 reservada, `docs/specs/api-contracts.md` y `docs/specs/feature-index.md` [US-100] [US-102] [US-104] · 2 h · 2026-12-07 (Front c4f3ac1, PR #69)
- [x] T012 [Front] ADR-011 «Evolución del curso y competencias por estadío», que enmienda ADR-010 y la §16.4 del contrato, y la sección 14 de `docs/01-arquitectura/frontend.md` con P9 y P10, su excepción y el valor provisional de J-114 [US-101] [US-103] · 1,5 h · 2026-12-07 (Front c4f3ac1, PR #69)

## Fase 2 · Base y datos

- [x] T020 [Base] Escribir primero los escenarios de US-105 y después `db/datos/historico_quimica_inventado.sql`, en seco salvo con `-v aplicar=1`, idempotente, con la ficción de IND-2026 declarada, en `SEMILLAS` de `tests/semillas_inventadas.py` y con las partes 1 a 6 de la huella iguales [US-105] · 3 h
- [x] T021 [Base] Escribir primero los escenarios de US-106 y después `db/datos/competencias_ambiental_inventado.sql`, con el periodo 2024-2, la ficción de AMB-2026 declarada, los planes de 6511, 450002 y 5674, la 413 y las dos 401 y un profesor inventado por sección, en `SEMILLAS` [US-106] · 3 h
- [x] T022 [Back] Tablas maestras inventadas en `tests/datos_inventados/maestras_011/`, el oráculo `tests/datos_inventados/oraculo_011.md` calculado a mano y `--pi` como lista en `scripts/generar_exports_desde_maestra.py`, con los escenarios del generador, de los bytes fijos y de las huellas distintas primero [US-107] · 4 h · 2026-12-07
- [x] T023 [Back] Escribir primero los escenarios del estudiante en dos periodos, del flujo normal y de la segunda corrida, y después el manifiesto de varios PI y el conciliador por PI en `db/herramientas/ensayar_capacitacion.py`, sin comprobación del rango. La segunda corrida termina con 1 por CON_CARGAS, como hoy, sin subir ningún archivo [US-107] · 2,5 h
- [x] T024 [Back] Escribir primero los escenarios de US-108 y después `db/herramientas/sembrar_demostracion.py` (propuesta), con respaldo, huella, la comprobación única del rango antes de la primera carga sobre todos los manifiestos juntos, semillas, ensayo por periodo y asignatura sin 5643 en 2026-1, controles, `--rama demo|develop|principal`, `--confirmo-principal`, la negativa ante secciones sin SINTETICO_, el aviso y la omisión de una asignatura con cargas que no son de la demostración y sus comandos con la salida esperada en `db/README.md` [US-108] · 4,5 h
- [x] T025 [Back] `scripts/api_local.sh` suma al clúster desechable `quimica_2026_1_inventado.sql`, `plan_quimica_2026_1.sql`, las dos semillas y las cargas de la demostración, también las de 5643 en 2026-1 con el ensayo, sin `db/pruebas/datos_sinteticos.sql`, y suma `coordinador.quimica@example.invalid` a las cuentas a las que asigna contraseña, para los pasos de pytest-bdd y los humos. Corre `sembrar_demostracion.py` antes del ensayo de 5643 en 2026-1 y pasa a `plan_quimica_2026_1.sql` una `DESCRIPCION_INSTRUMENTO` inventada [US-105] [US-106] [US-107] · 1,5 h

## Fase 3 · Back

- [x] T030 [Back] Escribir primero las pruebas de US-100 y después la ruta 23 en `app/rutas/resumen_curso.py`. Leer los docentes de las secciones visibles, aplicar el filtro de FR-010, reutilizar `resumen_del_curso()` por periodo en una sola transacción y devolver `desaprobados` y periodos y secciones por porcentaje descendente. Probar el alcance, la lista cerrada, los nulos y los empates. Registrar la ruta y los pasos [US-100] · 6 h
- [x] T031 [Back] Escribir primero las pruebas de US-102 y después la consulta de competencias y la ruta 24. Aplicar el filtro a las secciones visibles de FR-005 antes de agregarlas, tomar los docentes sin multiplicar mediciones y devolver nombres, promedio de sección y desaprobados. Probar orden descendente de secciones, nulos, alcance, validación, lista cerrada y 0 mediciones sin estadío [US-102] · 8 h
- [x] T032 [Back] Escribir primero las pruebas de US-104 y después la ruta 25 con la consulta filtrada de T031 por periodo visible, las opciones de profesor de la competencia y las listas cerradas. Probar su concordancia con la ruta 24 y la validación de competencia, carrera y profesor [US-104] · 3,5 h

## Fase 4 · Front

- [x] T040 [Front] Escribir primero las pruebas de Vitest de US-101 y después P9. Dibujar el área y las barras de FR-011 según J-114, con el orden de AD-109, sus cifras escritas, nulos y franja provisional. Mostrar la tabla de sección y profesor con color relativo al rango [US-101] · 7,5 h
- [x] T041 [Front] Integrar P9 en el menú de coordinación con el fragmento `#/evolucion?asignatura=`, el enlace desde P7 y P8 y el selector de curso de la ruta 21. Tipar la ruta 23 e incorporar «Profesor» con «Todos», nueva consulta y actualización de las cifras y el detalle [US-101] · 3 h
- [x] T042 [Front] Escribir primero las pruebas de Vitest de US-103 y después P10. Mostrar la matriz con su orden curricular y el detalle por celda con una tabla de secciones y profesores en porcentaje descendente y con color relativo al rango. Conservar «mediciones», los estados vacíos, el menú de alcance CARRERA y la franja provisional [US-103] · 7,5 h
- [x] T043 [Front] Escribir primero las pruebas de Vitest de US-103 y US-104 y después tipar las rutas 24 y 25. Compartir «Profesor» entre matriz, detalle y evolución, y dibujar el área y las barras por competencia y estadío según FR-011, AD-109 y J-114 [US-103] [US-104] · 4 h
- [x] T044 [Front] P9 y P10 en la lista `PANTALLAS` de `e2e/visual.spec.ts` con su caso de `api_simulada.ts`, a 375 px, con foco en el filtro «Profesor» y en los detalles, y sin desborde de página [US-101] [US-103] · 2 h
- [ ] T045 [Front] Pruebas de humo con Playwright `e2e/humo_evolucion.spec.ts` y `e2e/humo_competencias.spec.ts`, primero contra `scripts/api_local.sh` con los datos de la demostración, donde `coordinador.quimica@example.invalid` ve en P9 80,0 %, 66,7 % y 60,0 % en ese orden y `coordinacion@example.invalid` ve en P10 60,0 %, 80,0 % y 90,0 % para G4, con verificación local del filtro de profesor, el orden y los gráficos, y después contra la vista previa de la demostración, donde solo afirma 2025-1 y 2025-2 en P9 y 2024-2 en P10, y 2026-2 solo si la siembra no omitió esas asignaturas (SC-003), sin afirmar la fila de 2026-1 ni guardar capturas [US-101] [US-103] · 3 h
  - 2026-12-08: la parte local está hecha en el Front (`4eb03c5` y `31bb950`, PR #69). Falta la corrida contra la vista previa de `demo-011` (J-72), que espera el permiso de Jefferson para la siembra aplicada y sus variables de vista previa de Vercel.

## Fase 5 a 7 · Pruebas, auditoría y despliegue

- [ ] T050 [Back] Suites completas del Back y del Front, `preflight.sh` en los dos y la matriz de cumplimiento con los cinco `.feature` [US-100..US-108] · 1 h
- [ ] T051 [Back] `audit.md` con el cruce de historia, escenario, prueba y resultado y la Verification fechada de la spec viva `resultados` [US-100..US-108] · 1,5 h
- [ ] T052 [Base] Con el permiso de Jefferson, crear la rama `demo-011` de Neon desde develop y cargar en ella los datos inventados desde DESKTOP-FKQ5ENS con `python3 -I ~/.claude/scripts/en_windows.py`, primero en seco y después con `--aplicar`, con el respaldo de `respaldar_neon.sh`, el ensayo por periodo y asignatura sin 5643 en 2026-1, que develop ya tiene, y los controles de `controles_neon.sql`, y comprobar con la huella que develop no cambió (SC-005). Si Jefferson elige develop en J-72, la misma corrida va solo a los periodos sin cargas reales [US-108] · 2 h
- [ ] T053 [Jefferson] Poner en Vercel las variables de vista previa limitadas a la rama de git de la demostración del Back, apuntando a `demo-011`, asignar las contraseñas de las cuentas inventadas y mostrar P9 y P10 a Stefanny Montaño y a Claudia León (SC-003) [US-101] [US-103] · 1 h
- [ ] T054 [Jefferson] Autorizar empujar `feat/011-historico-y-competencias` del Back y del Front y fusionar sus PR en `develop`, fuera de la ventana congelada de la capacitación, y borrar la rama `demo-011` cuando la demostración ya no haga falta [US-100..US-108] · 0,5 h
