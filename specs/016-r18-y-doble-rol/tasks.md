# Tasks: R-18 propuesto por curso y la coordinación que dicta, con las cuentas reales de Ambiental

**Input**: spec.md, plan.md · **Estado al 2026-12-07**: spec propuesta, pendiente de la aprobación de Jefferson, en `docs/016-r18-y-doble-rol` del Back, sin push. Cada tarea lleva su estimación en horas, que suma unas 44

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es una corrida contra Neon desde el Windows de Jefferson (`ssh windows-worker`, con las claves por `en_windows.py`) y `[Jefferson]` marca lo que solo él decide o hace. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar. Ninguna tarea escribe en git un correo real, un nombre real ni una clave.

## Fase 0 · Descubrimiento

- [x] T001 Pedido de Jefferson («Deseo que se use la cuenta real de todos, el sistema tiene que estar listo para usarse y generar el R17 y R18 por favor») y sus cuatro respuestas, y cinco mapas de lectura del Back, del Front y del material del R-18 · 2026-12-07
- [x] T002 Candidatas C-69 a C-86, auditoría con tres lentes y el crítico, spec y siete `.feature` · 2026-12-07
- [ ] T003 [Jefferson] Aprobar la spec, D-72 a D-76 en su valor provisional para pedirlas a la carrera y J-101 a J-113 · 0,1 h

## Fase 1 · Contrato

- [x] T010 [Back] Registro de los siete `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con el conteo de 66 escenarios y 77 casos, 56 en pytest-bdd, 7 con `@delegado_a_vitest` y 3 con `@playwright` [US-129..US-142] · 0,5 h · 2026-12-07, 260 aprobadas
- [ ] T011 [Back] Spec viva nueva `specs/features/r18/r18.spec.md` con BR-R18-01 a BR-R18-07, su frontmatter y sus `targets` [US-129..US-132] [US-142] · 1 h
- [ ] T012 [Back] BR-ACCESO-17 a BR-ACCESO-20 en `specs/features/acceso/acceso.spec.md`, con los cambios fechados de BR-ACCESO-08, BR-ACCESO-11, BR-ACCESO-13 (Q20) y BR-ACCESO-16 [US-133] [US-136] [US-137] [US-139] [US-140] · 1 h
- [ ] T013 [Back] Cambios fechados de BR-R17-14, BR-MEJORA-05, BR-RESULTADOS-12 y BR-PERIODO-08, y las filas de `specs/README.md` de las specs vivas que cambian [US-130] [US-133] [US-134] [US-138] · 0,75 h
- [ ] T014 [Front] Sección 19 de `docs/03-api/contrato.md` con la ruta 22, su ejemplo de cabeceras, sus reglas y su tabla de errores, el cambio fechado de la ruta 4 por `puede_subir` y la fila de la ruta 22 en `docs/specs/api-contracts.md` [US-129] [US-135] · 1 h
- [ ] T015 [Front] Revisión del MASTER.md con `ui-con-nombre` y `ui-ux-pro-max` para el botón secundario del R-18 con su aviso de propuesta y el «Subir export» de P2, sin tokens nuevos [US-132] [US-135] · 0,5 h

## Fase 2 · Base

- [ ] T020 [Back] Export inventado `tests/datos_inventados/sintetico_20262_450004_410.xlsx` con `scripts/generar_exports_inventados.py`, con el curso de Blackboard de 450004 sección 410, la columna del PI 6.2 y códigos 99, y la sección y el plan inventados de 450004 en las semillas de prueba [US-133] [US-135] · 0,75 h
- [ ] T021 [Back] Pruebas y después `registrar_coordinacion.py --carrera`, excluyente con `--asignatura`, con la carrera inexistente en 1 y la fila de carrera con periodo nulo [US-137] · 1,5 h
- [ ] T022 [Back] Pruebas y después `plan_ambiental_2026_2.sql` con `-v principal=1` y la huella de la corrida en seco para la marca production [US-138] · 1,5 h
- [ ] T023 [Back] Pruebas y después `asignar_claves.py --produccion`, con getpass, sin `--archivo-claves` y con CLAVES_SIN_CUENTA intacto [US-139] · 1,25 h
- [ ] T024 [Back] Pruebas y después la herramienta de la baja de coordinacion@example.invalid, en seco por omisión, con la otra coordinación AMB exigida y el cierre de sesiones, y el ajuste de `db/datos/retirar_demo_2026_2.sql` [US-140] · 1,5 h
- [ ] T025 [Back] Pruebas y después Q20 con la condición de fuera de alcance y Q22 con la marca production en `controles_neon.sql`, con el total de la condición de controles en cero [US-136] [US-140] · 1 h
- [ ] T026 [Back] Pruebas y después el aviso de tipo COORDINADOR según el alcance y el nombre nulo de la cuenta COORDINADOR que dicta en `cargar_programacion.sql` y `.py`, reescribiendo el último paso de «Un coordinador que también dicta conserva su rol» de la spec 006 [US-134] [US-136] · 1,5 h
- [ ] T027 [Back] Reescritura del escenario de Q20 de `specs/008-ciclo-quimica-industrial/aceptacion/alcance_coordinacion.feature` y su paso en `test_alcance_coordinacion_feature.py` [US-136] · 0,5 h

## Fase 3 · Back

- [ ] T030 [Back] Rama `feat/016-r18-y-doble-rol` desde `develop`, y la ruta 22 en `tests/rutas_registradas.py` y `tests/test_rutas_protegidas.py` [US-129] · 0,25 h
- [ ] T031 [Back] Pruebas y después `cifras_del_curso()` en `abet_carga/resultados.py`, con `resumen_del_curso()` sobre ella y las pruebas de lista cerrada de la ruta 20 sin cambios [US-130] · 2 h
- [ ] T032 [Back] Pruebas y después el escritor de celdas común de `r17.py` y `r18.py`, con los signos «=», «+», «-» y «@» y el R-17 de la 412 igual celda por celda [US-131] · 1 h
- [ ] T033 [Back] Pruebas y después la ruta 22 con su orden de errores, sus cabeceras, la transacción de solo lectura, los dos 409 y la línea `descarga_r18` [US-129] · 2 h
- [ ] T034 [Back] Pruebas y después `abet_carga/r18.py` con las hojas «Curso», «Indicadores del curso» y «Por sección», la marca de propuesta y las propiedades del libro [US-129] [US-130] · 2,5 h
- [ ] T035 [Back] Pruebas y después las hojas «Acciones de mejora» y «Constancia», con la declaración vigente, los motivos propios y dos descargas iguales [US-131] [US-142] · 2 h
- [ ] T036 [Back] Pruebas y después `_ALCANCE` con `docente_alcanza`, usado por `puede_subir()`, `puede_declarar()` y `abet_carga/__main__.py`. Lleva las pruebas de `tests/test_permisos.py`, `test_api_cargas.py` y `test_api_mejora.py` que fijan la lectura y el reemplazo antes y después, y la reescritura de los escenarios «La coordinación del curso no sube una carga nueva» y «P2 rotula el curso y no ofrece subir» de `alcance_coordinacion.feature` de la spec 008 [US-133] · 2,5 h
- [ ] T037 [Back] Pruebas y después `puede_subir` en la ruta 4 [US-135] · 1 h
- [ ] T038 [Back] Pruebas y después `_PROFESORES` de `abet_carga/r17.py` sin filtrar por rol [US-134] · 0,75 h
- [ ] T039 [Back] Pasos de pytest-bdd de los 56 escenarios del Back, `bash scripts/preflight.sh` y revisión de un modelo distinto del autor sobre el diff [US-129..US-140] [US-142] · 2 h

## Fase 4 · Front

- [ ] T040 [Front] Rama `feat/016-r18-y-doble-rol` desde `develop` y `e2e/api_simulada.ts` con la ruta 22 y `puede_subir` [US-132] [US-135] · 0,5 h
- [ ] T041 [Front] Pruebas y después `descargarR18DelCurso` en `src/servicios/api.ts`, con el nombre por defecto y el patrón del nombre [US-132] · 1 h
- [ ] T042 [Front] Pruebas y después el botón del R-18 en P8, con su aviso, su espera, su región role="status" y sus errores, a 1100 y 375 px [US-132] · 1,5 h
- [ ] T043 [Front] Pruebas y después P2 con `puede_subir`, con la caída al rol si falta el campo [US-135] · 1 h
- [ ] T044 [Front] `e2e/humo_r18.spec.ts` con las variables del Director, la traza apagada en el ingreso, solo lectura y el escenario sin variables en la suite automática [US-141] · 1,5 h
- [ ] T045 [Front] Revisión de los textos de P4 que dependen del rol (R17_COORDINADOR y el 422 de EnlaceR17) cuando la coordinación abre su propia sección, con prueba si cambian [US-133] · 0,5 h
- [ ] T046 [Front] Revisión de un modelo distinto del autor sobre el diff del Front [US-132] [US-135] [US-141] · 0,5 h

## Fase 5 · Pruebas y capturas

- [ ] T050 [Back] Suite completa y `bash db/pruebas/correr_pruebas.sh`, con la cifra de partida de `develop` más las pruebas nuevas [US-129..US-140] [US-142] · 0,5 h
- [ ] T051 [Front] `npm run build`, `npm test` y `npx playwright test`, con la cifra de partida de `develop` más las pruebas nuevas [US-132] [US-135] [US-141] · 0,5 h
- [ ] T052 [Back] La ruta 20 da las mismas claves y cifras y el R-17 de una sección de un PROFESOR sale igual celda por celda antes y después del cambio [US-130] [US-134] · 0,5 h
- [ ] T053 [Back] `python scripts/matriz_cumplimiento.py --front <ruta del Front> --comprobar` sin huecos y `pytest tests/aceptacion/pasos/test_lectura_gherkin_es.py` en verde [US-129..US-142] · 0,25 h
- [ ] T054 [Front] Capturas de antes y después de P8 y P2 a 1100 y 375 px, solo con la API simulada y datos inventados, fuera del repositorio [US-132] [US-135] · 0,5 h

## Fase 6 · Auditoría

- [x] T060 [Back] `audit.md` con historia, escenario, prueba y resultado de los 69 escenarios (80 casos), las corridas, la revisión y lo que no se verificó [US-129..US-142] · 1 h

## Fase 7 · Despliegue y puesta en marcha

- [ ] T070 [Jefferson] Permiso para empujar la rama de la spec y abrir su PR hacia `develop` · 0,1 h
- [ ] T071 [Back] [Front] PR de la construcción hacia `develop`, fusión con el Back antes que el Front y versión en `main` con su publicación en Production [US-129..US-142] · 1 h
- [ ] T080 [Base] Lectura de solo lectura en la rama principal y en develop de si el correo del Director existe en `acceso.usuario_autorizado` y con qué rol, sin escribir el correo en la salida (J-104) [US-137] · 0,25 h
- [ ] T081 [Base] Q18 de solo lectura en la rama principal para los cinco cursos de Ambiental del 2026-2 (J-112) [US-129] · 0,25 h
> Estado del 2026-12-07 en la rama principal, con el control total de Jefferson y respaldo cifrado previo en el Windows. T082, T083 y T084 ya se aplicaron con copias fuera de git de las herramientas (`herramientas_neon/principal_coordinacion_carrera_2026_2.sql`, `herramientas_neon/principal_plan_ambiental_cuatro_2026_2.sql` y `cargar_programacion.py` de `main`), salvo la sección de 450046, cuya docente todavía no tiene correo institucional. Cada una repetida en seco da 0 filas nuevas. Estas tareas quedan para repetir la puesta en marcha con las herramientas versionadas de la 016, que deben dar 0 filas nuevas sobre lo ya escrito.

- [ ] T082 [Base] `cargar_programacion.py` con el CSV fuera de git, en seco y después con `--aplicar`, para 450001 sección 304 y 450003, 450004 y 450046 sección 410 del 2026-2 en la rama principal, después de T083 y de un respaldo con `respaldar_neon.sh`, con el informe como evidencia en `audit.md` (C-81) [US-133] [US-134] · 0,5 h
- [ ] T083 [Base] `registrar_coordinacion.py --carrera AMB` del Director en la rama principal, en seco y después con `--aplicar`, con CORREO_COORDINACION por `en_windows.py` [US-137] · 0,25 h
- [ ] T084 [Base] `plan_ambiental_2026_2.sql` con `-v principal=1` en la rama principal, solo con los PI que D-76 confirme, en seco y después con la huella [US-138] · 0,5 h
- [ ] T085 [Base] [Jefferson] Claves de las cuentas reales del Director y de los profesores de Ambiental con `asignar_claves.py --produccion` y getpass, según J-101, y entrega de cada clave a su dueño fuera de todo archivo [US-139] · 0,5 h
- [x] T086 [Base] Baja de coordinacion@example.invalid en la rama principal, en seco y después con `--aplicar`, solo después de comprobar que el Director entra con su cuenta, y `controles_neon.sql` con Q20 y Q22 en 0 filas [US-140] · 0,5 h · 2026-12-14 08:09 (Lima), desde el Windows con el `db/` de `develop` e9601a9, tras el respaldo cifrado `principal_antes_arreglos_…` de las 08:09. El Director entró con su cuenta el 2026-12-11 a las 16:11. En seco: 1 cuenta por dar de baja y 0 sesiones vigentes; con `--aplicar`, la cuenta queda con activo falso, y `controles_neon.sql` da Q20 y Q22 en 0 filas y el RESULTADO «Q01 a Q14, Q16 a Q24 y Q26 devuelven 0 filas»
- [ ] T087 [Jefferson] Humo de solo lectura `e2e/humo_r18.spec.ts` contra Production con las variables del Director en su máquina, con la búsqueda de la clave en `playwright-report/` y `test-results/` en 0 coincidencias [US-141] · 0,25 h
