# Tasks: Activación de la cuenta por enlace personal

**Input**: spec.md, plan.md · **Estado al 2026-12-09**: spec en borrador para aprobación, con la rama `docs/018-activacion-por-enlace` del Back y la implementación todavía sin empezar. Las decisiones de negocio (D-83 a D-87 y J-121 a J-125) son de Jefferson, y T003 se las informa. Cada tarea lleva su estimación en horas, que suma 62,95, de las cuales 6,25 son de las historias P2 y de su despliegue. La publicación sigue el orden de AD-219, con V1_18 antes del Back, el Back antes del Front, el humo local antes de la rama principal y la generación de los enlaces reales al final.

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es una corrida contra Neon desde el Windows de Jefferson (`ssh windows-worker`, con las claves por `en_windows.py`) y `[Jefferson]` marca lo que solo él decide o hace. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar. Ninguna tarea escribe en git un correo real, un nombre real, un token ni una contraseña real, y ninguna tarea envía correos. Las pruebas con base corren en la Mac con el clúster desechable propio y nunca contra Neon. El número de la tarea sigue a su fase por decenas, y las horas son una estimación de trabajo sin contar la espera de las decisiones de Jefferson.

## Fase 0 · Descubrimiento

- [x] T001 Pedido de Jefferson del 2026-12-09 sobre la activación de la cuenta por enlace personal, con las notas de contexto de la sesión, fuera de git · 2026-12-09
- [x] T002 Candidatas C-109 a C-161, auditoría con tres lentes, la lente de la carga en nombre del profesor y el crítico, síntesis, spec, plan, tareas y quince `.feature` · 2026-12-09
- [ ] T003 [Back] Informar a Jefferson de la spec, de D-83 a D-87 y de J-121 a J-125, que son lo único que cambia el significado de negocio y que él decide, y del texto nuevo de P1 (US-166), que cambia lo que ven los profesores de Química en la vista previa congelada hasta el 2026-12-12. La spec avanza sin esperar un sí · 0,1 h

## Fase 1 · Contrato

- [ ] T010 [Back] Registro de los quince `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con el conteo de 197 escenarios y 265 casos, 160 escenarios en pytest-bdd (224 casos), 25 con `@delegado_a_vitest` (29 casos), 8 con `@playwright` y 4 con `@manual_windows`, y una prueba `test_la_spec_018_trae_197_escenarios_...` como la de la 017 [US-157..US-174] · 0,75 h
- [x] T011 [Back] BR-ACCESO-21 a BR-ACCESO-26 en `specs/features/acceso/acceso.spec.md`, con los cambios fechados del 2026-12-09 de BR-ACCESO-10, BR-ACCESO-16 y BR-ACCESO-19, la nota «Estado al 2026-12-09» y `targets` ampliado [US-157..US-170] · 1,25 h · 2026-12-09
- [ ] T012 [Front] Sección 21 de `docs/03-api/contrato.md` con el texto del contrato del plan, la fila de las rutas 26 y 27 en `docs/specs/api-contracts.md` y el ADR-014 de la lectura del fragmento, antes de escribir código [US-161..US-164] · 1,25 h
- [ ] T013 [Front] Revisión del MASTER.md con `ui-con-nombre` y `ui-ux-pro-max` para P11, con los dos campos de contraseña, el `Mensaje` de error, el estado de enlace que no sirve y el foco, sin tokens nuevos, a 1100 y 375 px [US-162..US-164] · 0,75 h
- [x] T014 [Back] Fila de la 018 en `specs/README.md` y entrada de `MEMORIA.md` · 0,25 h · 2026-12-09

## Fase 2 · Base

- [ ] T020 [Back] [P1] Pruebas y después `db/migration/V1_18__enlace_de_activacion.sql` con la tabla, sus restricciones, el índice parcial, las dos funciones `SECURITY DEFINER` con `search_path = pg_catalog, pg_temp`, el `REVOKE … FROM PUBLIC` y el bloque DO que concede EXECUTE a `abet_app` si el rol existe, con `base_desechable.abierta(hasta=(1, 17))` en el clúster desechable de `tests/cluster_desechable.py` [US-157] [US-158] [US-159] · 4,5 h
- [ ] T021 [Back] [P1] Prueba de que el SHA-256 de Python y el de PostgreSQL coinciden, y prueba de dos usos simultáneos con dos conexiones de psycopg, la primera con la fila bloqueada en una transacción abierta y la segunda en un hilo que recibe NULL después del COMMIT (AD-234) [US-157] [US-159] · 2 h
- [ ] T022 [Back] [P1] Pruebas por función con `has_function_privilege` y después `crear_rol_app.sql` (EXECUTE de las dos funciones y el bloque DO que exige el conjunto exacto), `crear_roles_lectura.sql` y los casos nuevos de `probar_rol_app.sql` en los N libres a continuación de N08 (el último caso existente es P49) [US-160] · 2,5 h
- [ ] T023 [Back] [P2] Pruebas y después Q24 (control de ceros con dos motivos y sin correos) y Q25 (informativa) en `db/pruebas/pruebas.sql` y en `db/plataforma/neon/controles_neon.sql` con su guardia de V1_18, el mensaje final «Q01 a Q14 y Q16 a Q24 devuelven 0 filas.» y `enlace_activacion` en `ACCESO_SIN_DATOS` de `db/herramientas/respaldar_neon.sh` [US-172] · 2,5 h

## Fase 3 · Back

- [ ] T030 [Back] [P1] Rama `feat/018-activacion-por-enlace` desde `develop`, y `app/activacion.py` con los tres mensajes, la validación del largo y del correo y la consulta y activación contra las funciones, con pruebas primero [US-161] [US-163] [US-164] · 2 h
- [ ] T031 [Back] [P1] Pruebas y después la ruta 26 en `app/rutas/activacion.py` y su registro en `app/main.py`, con `PUBLICAS` de `tests/rutas_registradas.py` en seis rutas y `tests/test_rutas_protegidas.py` ajustada [US-161] [US-164] · 2 h
- [ ] T032 [Back] [P1] Pruebas y después la ruta 27 con su orden fijo (consulta, validación, Argon2id, una transacción con `activar_cuenta`, cierre de la sesión de la cookie y sesión nueva), las cookies `abet_sesion` y `abet_hay_sesion`, y la llegada de cada rol [US-163] [US-165] · 4 h
- [ ] T033 [Back] [P1] Pruebas y después `Cache-Control: no-store` en las dos rutas, la ausencia de `Set-Cookie` ante un token desconocido, el 422 genérico ante campos de más, el registro sin token, hash ni contraseña con `caplog` incluso ante una falla de la base, y que `acceso.intento_fallido` no cambie [US-161] [US-164] · 1,5 h
- [ ] T034 [Back] [P2] Pruebas y después `CLAVES_DOMINIO` en `db/herramientas/asignar_claves.sql` y `asignar_claves.py` (solo `@example.invalid`, sin la bandera de correos reales de la 016), con `tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py` reescrito [US-171] · 1,5 h
- [ ] T035 [Back] [P1] Pruebas y después `db/herramientas/generar_enlaces.py` y `generar_enlaces.sql`, con los argumentos, los estados por correo, la corrida en seco y los rechazos `ENLACES_*`, con `--local` contra el clúster desechable [US-167] · 4 h
- [ ] T036 [Back] [P1] Pruebas y después `--aplicar`, la anulación de pendientes y la inserción en una transacción con `RETURNING expira_en`, `--incluir-con-clave`, `--dias` y el reenvío de un enlace vencido o perdido [US-167] [US-170] · 2,5 h
- [ ] T037 [Back] [P1] Pruebas y después los archivos de enlaces (`<salida>/<rama>_<AAAAMMDD-HHMM>/`, `<correo>.txt` con modo 600, `resumen.csv` sin tokens, carpeta con modo 700), el rechazo de una salida relativa, dentro de git o existente, y `--limpiar` [US-168] · 3 h
- [ ] T038 [Back] [P1] Pruebas y después la marca de entorno, la dirección de cada rama, `--confirmo-principal`, `--url-front` solo con `--local` y el camino por el Windows con `en_windows.py`, probado con un doble de `subprocess.run` que rechaza todo programa distinto de `ssh` [US-169] · 2,5 h
- [ ] T039 [Back] [P1] Barrido de privacidad de la 018 (`tests/test_barrido_018.py`, como `tests/test_barrido_017.py`) que busca números de 8 cifras fuera de 99000001 a 99000099, correos que no sean de `example.invalid` ni de `ejemplo.test` y los patrones de secreto, y el texto de `cargar_programacion` que remite a `asignar_claves.py`, según lo que decida Jefferson [FR-081] · 1,5 h

## Fase 4 · Front

- [ ] T050 [Front] [P1] Pruebas y después `consultarEnlace` y `activarCuenta` en `src/servicios/api.ts` y sus tipos, con `pedir` y `ErrorApi` [US-162] [US-163] · 1,5 h
- [ ] T051 [Front] [P1] Pruebas y después la lectura de `#/activar/<token>` al cargar el módulo en `src/App.tsx`, antes de la ruta 2, con el token en memoria, `history.replaceState` hacia `#/activar`, P11 fuera del árbol de la sesión y la llegada por rol con `pantallaDeLlegada` [US-162] [US-163] · 2,5 h
- [ ] T052 [Front] [P1] Pruebas y después `src/pantallas/ActivarCuenta.tsx` con sus estados (comprobando, vigente, activando, enlace que no sirve, error de red y sin token), el foco, los mensajes del Front y los campos vacíos tras un 422 [US-162] [US-163] [US-164] · 3,5 h
- [ ] T053 [Front] [P1] Prueba y después `Referrer-Policy: no-referrer` y `Content-Security-Policy: frame-ancestors 'none'` en `vercel.json` [US-162] · 0,5 h
- [ ] T054 [Front] [P2] Pruebas y después el texto de orientación de `src/pantallas/Ingreso.tsx` (línea 62) y `tests/spec013/arreglos_de_pantalla.test.tsx` (línea 318), que cambian lo que ven los profesores de Química en la vista previa congelada hasta el 2026-12-12 [US-166] · 0,5 h
- [ ] T055 [Front] [P1] Humo con Playwright `e2e/humo_activacion.spec.ts` y ayudantes en `e2e/comun.ts`, con `scripts/api_local.sh --sin-https` en el puerto 8000 y Vite en el 5173, que genera el enlace con `generar_enlaces.py --local`, activa, cierra la sesión, ingresa y cubre COORDINADOR, el reemplazo, la sesión de otra cuenta y un Back sin la ruta 26 [US-174] · 3 h

## Fase 5 · Pruebas

- [ ] T060 [Back] [P1] Suite completa del Back con `uv run --frozen --no-build pytest -q -p no:cacheprovider` contra la de partida de `develop` (3651 aprobadas y 15 omitidas), `db/pruebas/correr_pruebas.sh` y `flyway validate`, y revisión de las pruebas existentes que cambian con el grep del plan [US-157..US-170] [US-173] · 1 h
- [ ] T061 [Front] [P1] Suite de Vitest contra la de partida (738 aprobadas y 1 pendiente en 47 archivos), compilación, el humo nuevo y los humos existentes, y capturas de P11 a 1100 y 375 px con y sin enlace vigente [US-162..US-166] [US-174] · 1,5 h
- [ ] T062 [Back] [P2] Suite de las historias P2 (asignación de claves, Q24 y Q25 y el texto de P1) y repetición del barrido de T039 [US-166] [US-171] [US-172] · 0,5 h

## Fase 6 · Auditoría

- [ ] T070 [Back] [P1] `audit.md` con historia, escenario, prueba y resultado de los 15 `.feature` de las P1, la revisión y lo que no se verificó [US-157..US-170] [US-173] [US-174] · 1 h
- [ ] T071 [Back] [P2] Parte P2 de `audit.md` con los escenarios de US-166, US-171 y US-172 [US-166] [US-171] [US-172] · 0,5 h

## Fase 7 · Publicación y puesta en marcha

- [ ] T080 [Back] Empujar la rama de la spec, abrir su PR hacia `develop` e informar a Jefferson de que el texto de P1 llega con las P2 y de que `develop` sigue congelada hasta el 2026-12-12, que se informa y no se pregunta · 0,1 h
- [ ] T081 [Jefferson] `herramientas_neon/migrar_018.sh`, fuera de git, que sigue a `migrar_017.sh` con respaldo, V1_18, `crear_rol_app.sql` y los controles, con `DESDE_PASO` para reanudar tras la salida 3 de Q22 en la rama principal [US-173] · 1 h
- [ ] T082 [Base] Respaldo de develop con `respaldar_neon.sh` y después V1_18 y `crear_rol_app.sql` seguidos en la rama develop de Neon, desde el Windows con las claves por `en_windows.py`, y `has_function_privilege('abet_app', 'acceso.consultar_enlace(text)', 'EXECUTE')` y de `activar_cuenta` en verdadero, con Q01 a Q24 en cero [US-173] · 0,5 h
- [ ] T083 [Back] [P1] PR de las historias P1 hacia `develop`, con el Back antes que el Front, y de `develop` a `main`, con el Back antes que el Front en cada paso (AD-219) [US-157..US-170] [US-173] [US-174] · 1 h
- [ ] T084 [Front] [P1] Humo local con el Back y el Front de `develop` publicados, con `scripts/api_local.sh --sin-https` y Vite en 5173, antes de tocar la rama principal [US-174] · 0,5 h
- [ ] T085 [Base] Respaldo de la rama principal y V1_18 con `crear_rol_app.sql` en la rama principal de Neon antes de publicar el Back en Production, con la salida 3 en Q22 mientras la T086 de la spec 016 no esté hecha y la reanudación con `DESDE_PASO=3` [US-173] · 0,75 h
- [ ] T086 [Back] [Front] [P1] Versión 0.7.0 en el Back y en el Front, y publicación en Production con el Back primero y el Front después, sin que el Front salga antes que el Back [US-173] · 0,75 h
- [ ] T087 [Base] `herramientas_neon/comprobar_produccion_sin_claves.sh` ampliado con las rutas 26 y 27 (410 ante un token inventado, sin cookies, con `Cache-Control: no-store`) y las dos cabeceras de `vercel.json`, sin credenciales [US-174] · 0,5 h
- [ ] T088 [Jefferson] [P2] Retirar `herramientas_neon/asignar_claves.py` a `herramientas_neon/retirados/` y hacer que `herramientas_neon/comprobar_version.sh` y `comprobar_guardia.sh` llamen a `db/herramientas/asignar_claves.py` de la copia del Back, fuera de git [US-171] · 0,5 h
- [ ] T089 [Base] [P2] Q24 y Q25 de `controles_neon.sql` en la rama principal y en develop, de solo lectura, con Q24 en 0 filas y Q25 con el número de contraseñas reales que ningún enlace reemplazó [US-172] · 0,25 h
- [ ] T090 [Jefferson] Generación de los enlaces reales, al final y solo con el Front de Production leyendo `#/activar/`. Primero `generar_enlaces.py --rama principal --confirmo-principal` sin `--aplicar`, con la lista de correos reales en un archivo fuera de git, y después con `--aplicar --salida` hacia una carpeta fuera de git, `--incluir-con-clave` para las 5 cuentas reales de Production, el envío de cada correo por Jefferson y `--limpiar` al vencer [US-167] [US-168] [US-169] · 0,5 h
- [ ] T091 [Jefferson] Procedimiento de D-87, sin código. Para una carga que sube Jefferson con el export de la coordinación, el profesor sube tras activar, o Jefferson sube con su cuenta antes de enviar el enlace, o usa `python -m abet_carga cargar … --correo <profesor>` desde el Windows con permiso para instalar las dependencias, y anota fuera de git el `carga_id`, la fecha y el correo · 0,25 h
