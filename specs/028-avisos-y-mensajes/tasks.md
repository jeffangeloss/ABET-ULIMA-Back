# Tasks: Avisos y mensajes

**Input**: spec.md, plan.md · **Estado al 2026-12-28**: las entregas 1 y 2 están en Production con la versión 0.24.0, y la entrega 4 (ABET-23) es una enmienda del 2026-12-29 que espera su aprobación. Jefferson aprueba la spec el 2026-12-24 con la fusión del [PR #223](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/223), antes de que empiecen las tareas de código.

`[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[QA]` es la comprobación de QA ABET y `[Jefferson]` marca lo que solo él decide o autoriza. Cada tarea de código empieza con su prueba, vista fallar, y termina con lo que debe pasar y lo que no. Las tareas empiezan en T961.

## Fase 0 · Spec

- [x] T961 [QA] Lectura del código y de las specs 007, 022, 025 y 026, `revision-historias.md`, `spec.md`, `plan.md`, este archivo y los 15 `.feature` · 2026-12-23
- [x] T977 [Jefferson] Aprobación de la spec con la maqueta final («Sí, tal como está»), hecha con la fusión del [PR #223](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/223). Aprueba J-219, J-220, J-224, J-226 y J-227. J-218, J-221, J-222, J-223 y J-225 rigen con el valor propuesto y se pueden cambiar. Jefferson responde D-131 y D-132 ese mismo día, en el chat del Gerente ABET · 2026-12-24

## Entrega 1 · Avisos (ABET-17)

### Contrato

- [x] T962 [Back] `specs/features/avisos/avisos.spec.md` con BR-AVISOS, los textos R28-001 a R28-014 y R28-024 a R28-027 y R28-031 a R28-035 en `specs/020-textos-sin-ia/textos.md`, las enmiendas de FR-282 y SC-158 en la spec 025 con su fecha, y el registro de los 15 `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py` [US-384..US-398] · 2026-12-24
- [x] T963 [Front] Conciliación con el prototipo de UX/UI ABET, también de la tarjeta de la fecha en P7 de la coordinación de la carrera (respuesta a D-132), página del panel en `design-system/abet-ulima/pages/`, las reglas de P13, de la campana y de la línea de lo vencido en `MASTER.md` y rutas 34 a 38 en `docs/03-api/contrato.md` [US-384..US-390] · 2026-12-24 · [PR #208 del Front](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/208)

### Base y Back

- [x] T964 [Back] Comprobar que V1_25 sigue libre en `develop` y usar el número siguiente si no lo está. V1_25 con sus índices, las listas exactas de `crear_rol_app.sql`, la lista de migraciones de las pruebas, y Q29 en `pruebas.sql`, `controles_neon.sql` y `correr_pruebas.sh`, probados en una base nueva y en una que viene de V1_24 [US-391] · 2026-12-24
- [x] T978 [Back] `respaldar_neon.sh` excluye las tres tablas de V1_26 y no exige sus definiciones antes de esa migración, probado con una base sin ellas [US-391] · 2026-12-24
- [x] T965 [Back] `abet_carga/avisos.py` con lo pendiente, los docentes y lo recordado hoy de cada sección, la fecha de cada curso según las carreras cuyo plan vigente lo trae, y su estado en hora de Lima [US-386] [US-390] · 2026-12-24
- [x] T966 [Back] Rutas 34 y 35, con las pruebas del `no-store` en el 204 de la 35 y de la segunda lectura que conserva la primera hora [US-387] [US-390] · 2026-12-24
- [x] T967 [Back] Rutas 36 y 37, con la prueba de dos envíos a la vez, de una falla a mitad, del cambio de día en Lima, de lo que cambia entre la 36 y la 37, y de `destinatarios` y el orden por número [US-386] [US-388] · 2026-12-24
- [x] T968 [Back] `puede_fijar_fecha()` en `app/permisos.py`, probada con una cuenta COORDINADOR sin filas, con la coordinación de un curso, con la de otra carrera y con una cuenta de dos carreras, y la ruta 38 con `PUT` y `GET`, con las pruebas del curso de dos carreras, de `fecha_limite` en `null`, de que la 34 y la 36 dan la fecha del último cambio confirmado con dos transacciones en orden conocido, y de que una fecha vencida no cambia la carga ni la declaración [US-389] · 2026-12-24
- [x] T969 [Back] Pasos de pytest-bdd de la entrega 1, el 401 de las rutas 34 a 38, el 403 y el 422 de las rutas 35 a 38, claves cerradas, `no-store` y líneas del registro [US-386..US-391]

### Front

- [x] T970 [Front] Campana en la cabecera, lectura de la ruta 34 y tolerancia al 404 y al 500 [US-384] · 2026-12-24 · [PR #209 del Front](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/209)
- [x] T971 [Front] La unión de la llegada con la ruta 34, el panel y P13 con sus dos textos, la línea de lo vencido, la lectura sin vaciar la memoria y el teclado [US-385] [US-387] [US-390] · 2026-12-24 · [PR #209 del Front](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/209)
- [x] T972 [Front] P7 con el envío, la confirmación, el resultado, la lectura, el filtro y la fecha límite a la vista para la coordinación del curso, y la tarjeta de la fecha con su formulario por cada carrera para la de la carrera [US-388] [US-389] · 2026-12-24 · [PR #209 del Front](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/209)
- [x] T973 [Front] Pruebas de Vitest con el título de cada escenario y la comparación del panel con P13 en los casos de `tests/spec025` y con cuatro pendientes (SC-180) [US-384..US-390] · 2026-12-24 · [PR #209 del Front](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/209)

### Humo y cierre

- [x] T974 [QA] Humo con Playwright a 375x812 y 1100 px, `humo_025.spec.ts` con la enmienda de SC-158, con fecha y recordatorio y sin ellos, y los permisos negativos de las rutas 34 a 38 en develop con cuentas inventadas [US-384..US-391] · 2026-12-24 · humo de la rama `test/028-humo-avisos` del Front, con D-1 corregido y comprobado sobre `3d12c59` (PR #210 del Front, fusionado en `2761695`). El humo prueba con la API real lo que la pantalla muestra (otra cuenta en la misma pestaña, 401, 409 y 500), y los 403 de las rutas 34 a 38 salen de las pruebas del Back, ver `audit.md`
- [x] T975 [QA] `audit.md` de la entrega 1 y Verification de BR-AVISOS · 2026-12-24 · [PR #228 del Back](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/228)
- [x] T976 [Jefferson] Permiso para V1_25 en Neon desde el Windows y para publicar en el orden de `plan.md` · 2026-12-26 · Jefferson autoriza con «publica todo». V1_25 queda aplicada antes del despliegue, con Flyway en 1.26 en la rama principal de Neon desde el 2026-12-26, según la comprobación de QA ABET del 2026-12-28. La entrega 1 se publica con v0.24.0 el 2026-12-28 a las 19:48 (Lima). Ver «Publicación de la versión 0.24.0» en `audit.md`.

## Entrega 2 · Mensajes (ABET-18)

### Contrato

- [x] T980 [Jefferson] Pedido de publicar la entrega 2 (SC-186). D-131 ya tiene su respuesta · 2026-12-26 · «publica todo» de Jefferson. La entrega 2 se publica el 2026-12-28 a las 19:48 (Lima) con la versión 0.24.0, en el [PR Back #234](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/234) y el [PR Front #216](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/216).
- [x] T981 [Back] `specs/features/mensajes/mensajes.spec.md` con BR-MENSAJES, el cambio fechado de BR-RESULTADOS-18 (J-224) los textos R28-015 a R28-023 y R28-028 a R28-030, y la segunda enmienda de FR-282 y SC-158 en la spec 025 [US-392..US-398] · 2026-12-24
- [x] T982 [Front] Rutas 39 a 42 y el campo `conversaciones_sin_leer` de la 34 en el contrato, y en el sistema de diseño la página de P15, la conversación en P3, P4 y P7 con su único botón principal, y la tarjeta de P13 [US-394..US-396] · Hecha el 2026-12-24: la sección 27 del contrato (`docs/03-api/contrato.md`) y `design-system/abet-ulima/pages/mensajes.md` están en `develop` del Front, comprobado el 2026-12-26 en `9271431`

### Base y Back

- [x] T983 [Back] V1_26 con sus índices, las listas exactas de `crear_rol_app.sql` y Q30 en los mismos tres archivos que Q29, con el caso de un relevo que deja 0 filas [US-392] [US-398] · 2026-12-24
- [x] T984 [Back] `parte_de_la_conversacion()` y las rutas 39, 40 y 42, con todos los 403, el docente retirado sin conversación y el curso sin coordinación [US-392] [US-396] [US-397] · 2026-12-24
- [x] T985 [Back] Ruta 41, con el rechazo sin eco, la tabla de casos del texto, la clave de envío, los dos bloqueos, los 409 y el 429 [US-393] [US-395] [US-397] · 2026-12-24
- [x] T986 [Back] La prueba del respaldo con las tablas de V1_26 y dos mensajes, y la guía de restauración con los permisos y los mensajes que no vuelven [US-398] · 2026-12-24
- [x] T987 [Back] `conversaciones_sin_leer` en la ruta 34, pasos de pytest-bdd y la prueba del registro sin textos, también en un 500 [US-396] [US-398] · 2026-12-24

### Front

- [x] T990 [Front] P15 con su entrada en el menú, la lista, el campo y el aviso fijo, y la conversación como un solo componente que se abre también en P3, P4 y la fila de P7, una a la vez y sin botón si la ruta 39 falla [US-394] [US-397] · 2026-12-24 · humo de `e2e/humo_028_mensajes.spec.ts` del Front (12 aprobadas con el Back `f653881` y el Front `77cb856`)
- [x] T991 [Front] Consulta periódica con sus pausas, esperas y respuestas descartadas, y la consulta pendiente cancelada al cambiar de conversación o de pantalla [US-395] · 2026-12-24 · humo de `e2e/humo_028_mensajes.spec.ts` del Front (12 aprobadas con el Back `f653881` y el Front `77cb856`), con la consulta, la pausa y las respuestas descartadas. T1002 retira la consulta por reloj, la pausa y la espera doble
- [x] T992 [Front] Conversaciones sin leer en la campana, y su contraparte en el panel y en la tarjeta de P13, con la ruta 39, su falla y el conteo viejo [US-396] · 2026-12-24 · humo de `e2e/humo_028_mensajes.spec.ts` del Front (12 aprobadas con el Back `f653881` y el Front `77cb856`), con la campana, el panel y la tarjeta de P13
- [x] T993 [Front] Pruebas de Vitest con el título de cada escenario [US-394..US-397] · 2026-12-24 · 285 pruebas de `tests/spec028` aprobadas en el Front `77cb856`
- [x] T1002 [Front] Quitar la consulta por reloj, la pausa a los 5 minutos y la espera doble, sin dejar un interruptor, con «Actualizar» siempre a la vista y el texto nuevo de R28-022. Las pruebas primero, con los títulos nuevos de `consulta_periodica.feature`, y el contrato, el sistema de diseño y el humo al día. Va antes de publicar la entrega 2 [US-394] [US-395] · 2026-12-24 · PR Front #213 (`b4e0450`, fusión `626f4fe`), que quita el reloj, y PR Front #214 (`7eb3bf2`, fusión `9271431`), que deja un solo botón cuando falla lo nuevo. 285 de 285 pruebas de `tests/spec028` en `7eb3bf2`. Humo de QA ABET sobre `b4e0450` con el Back `69c31f5`, 12 aprobadas y 6 omitidas. El #214 no tiene humo con navegador

### Humo y cierre

- [x] T988 [QA] Humo con dos sesiones, coordinación y docente, y los permisos negativos de las rutas 39 a 42, con el Director y otra coordinación incluidos, la conversación en P4 y en P7 a 375 y 1100 px, y `humo_025.spec.ts` con la tarjeta «Mensajes nuevos» [US-392..US-398] · 2026-12-24 · humo de `e2e/humo_028_mensajes.spec.ts` en el Front (12 aprobadas con el Back `f653881` y el Front `77cb856`), `humo_028.spec.ts` (31) y `humo_025.spec.ts` (22) completos y el Back sin mensajes (6). Hallazgo D-1 en `audit.md`
- [x] T989 [QA] Medida en develop de la CPU por petición y del cómputo de Neon contra el presupuesto de `plan.md`, con la ruta 39 del panel, P13, P3, P4 y P7 incluida, y comprobación del plan de las dos cuentas. Si no cabe, la conversación sale sin la consulta por reloj (J-222) · Parte local hecha el 2026-12-24 (ver «Costo» en `audit.md`): queda abierta la medida en `develop` con Neon y la comprobación de los planes de las cuentas, que necesitan V1_26 en Neon (T995). Si la medida en Neon no cabe, queda como opción la variante de `PAREJAS` que filtra los cursos de la cuenta con `ANY (ARRAY(...))`, descrita en «Costo», que hoy cuesta un 4 % del presupuesto · V1_25 y V1_26 en develop el 2026-12-24, con sus permisos comprobados. La medida en develop no se pudo hacer: las rutas 34, 39 y 40 exigen sesión y no hay una contraseña de cuenta inventada sin escribir una nueva. Calculado, no medido: 54,5 CU-h contra 60. Plan de Neon `free_v3` y de Vercel `hobby`; el uso de Vercel no se leyó (ver «Neon develop» en `audit.md`). Medida hecha el 2026-12-24 con las cuentas 40 y 22 (autorizadas en el ítem 22): CPU de Vercel de 29,4 ms (ruta 34) y 27,6 ms (ruta 39) en caliente, y 132,8 ms de media en la ruta 40 con la consulta cada 30 s (unos 250 ms la primera de cada ronda), contra 35 ms. Conclusión, no cabe, y con la regla de SC-184 el Gerente ABET decide que la conversación sale sin la consulta por reloj (J-222), que se quita con T1002. Cerrada el 2026-12-24. Sin hacer, por el periodo 2026-2 del preview, la prueba del chat con mensajes, que necesita cuentas con coordinación y docente en 2026-2 en develop (ver «Medida en develop» en `audit.md`)
- [x] T994 [QA] `audit.md` de la entrega 2 y Verification de BR-MENSAJES · 2026-12-24 · `audit.md` de la entrega 2 y Verification de BR-MENSAJES, en el PR #229
- [x] T995 [Jefferson] Permiso para V1_26 en Neon desde el Windows y para publicar · Develop hecho el 2026-12-24 con `migrar_028.sh` (autorizado en el ítem 22). Jefferson autoriza la publicación el 2026-12-26 con «publica todo». La rama principal de Neon está en Flyway 1.26 desde el 2026-12-26. QA ABET comprueba el 2026-12-28 que las seis tablas tienen 0 filas y que los permisos de `abet_app` coinciden con `crear_rol_app.sql`. La versión 0.24.0 se publica el 2026-12-28 a las 19:48 (Lima).

## Entrega 4 · Hilo con la carrera (ABET-23, enmienda del 2026-12-29)

Ninguna tarea de código empieza antes de T1004.

### Spec y contrato

- [x] T1003 [QA] Enmienda de `spec.md`, `plan.md`, este archivo, `revision-historias.md`, `mensajes.spec.md` y los 6 `.feature` de `@corte4` [US-400..US-405] · 2026-12-29
- [x] T1004 [Gerente ABET] El Gerente ABET aprueba la enmienda el 2026-12-29 con el permiso general de Jefferson, quien pide la función ese día. J-228 a J-230 rigen con el valor propuesto.
- [x] T1005 [Back] Registrar los 6 `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con `corte4` y las historias US-400 a US-405, R28-045 a R28-052 y la ayuda de R28-015 en `specs/020-textos-sin-ia/textos.md`, y la clave nueva de la ruta 34 en `specs/features/avisos/avisos.spec.md` [US-400..US-405]

### Base y Back

- [x] T1006 [Back] Comprobar que V1_27 sigue libre. V1_27 con la opción A, la lista de `crear_rol_app.sql`, Q30 en `pruebas.sql`, `controles_neon.sql` y `correr_pruebas.sh`, y la prueba del respaldo con un hilo. Probada en una base nueva y en una que viene de V1_26 con datos, con las consultas del Back 0.24.0 sobre V1_27 (SC-190) [US-401] [US-405]
- [x] T1007 [Back] `parte_del_hilo_con_la_carrera()`, la exclusión expresa en `PAREJAS` y las rutas 39, 40 y 42 con `carrera`, con todos los 403, el curso de dos carreras, el curso fuera del plan y la cuenta con los dos papeles [US-400] [US-403] [US-404]
- [x] T1008 [Back] Ruta 41 con `carrera`, con los dos bloqueos, el cupo y la clave entre los dos tipos, los 409 y el registro con la carrera [US-401] [US-404] [US-405]
- [x] T1009 [Back] `sin_leer_con_la_carrera` en la ruta 34, los pasos de pytest-bdd de los 5 archivos del Back, la prueba de los dos mundos (SC-188) y las listas cerradas de claves de `test_avisos_028_feature.py`, `test_mensajes_028_feature.py` y `test_api_avisos_028.py`, que hoy no traen las dos claves [US-403] [US-405]

### Front

- [x] T1010 [Front] Sección 27 del contrato con las dos claves y `carrera`, y en `design-system/abet-ulima/pages/mensajes.md` la fila del hilo, su cabecera, el lado sin «Usted» y la lista vacía, con `ui-con-nombre` y `ui-ux-pro-max` [US-402] [US-403] · 2026-12-29 · sección 27.9 de `docs/03-api/contrato.md` y sección 13 de `pages/mensajes.md`, cotejadas por QA ABET con las respuestas de la API
- [x] T1011 [Front] P15 con los hilos, la entrada del menú para la carrera y los textos, con las pruebas de Vitest primero. Incluye el escenario «Una cuenta sin conversaciones posibles no ve la entrada del menú», que pasa a una cuenta COORDINADOR sin filas, y que P3, P4 y P7 no cambian [US-402] · 2026-12-29 · `tests/spec028` del Front `c9e6c54` pasa 324 pruebas, con los 8 escenarios de Vitest de US-402
- [x] T1012 [Front] La campana con las dos claves, y la línea del hilo en el panel y en P13, con el conteo viejo, la falla de la ruta 39 y un Back sin las claves (SC-191) [US-403] · 2026-12-29 · la misma corrida, con el escenario de Vitest de US-403, y `HUMO_028_CARRERA=back-viejo` con 4 aprobadas (SC-191)

### Humo y cierre

- [x] T1013 [QA] Humo con Playwright en el Front a 375 y 1100 px, con dos sesiones, coordinación del curso y de la carrera, una tercera de docente que no ve nada nuevo, y una pasada del Front 0.24.0 con el Back nuevo [US-400..US-405] · 2026-12-29 · `e2e/humo_028_carrera.spec.ts` del Front `c9e6c54`, 10 aprobadas, y 4 con el Front 0.24.0
- [ ] T1014 [QA] Medida en develop de las rutas 34 y 39 con una cuenta de carrera y con una de docente, contra el tope de `plan.md` [US-400] [US-403]
- [x] T1015 [QA] `audit.md` de la entrega 4, con los 6 `.feature`, y Verification de BR-MENSAJES-10 a BR-MENSAJES-13 [US-400..US-405] · 2026-12-29 · auditoría de la entrega 4 en `audit.md` y Verification de `mensajes.spec.md`
- [ ] T1016 [Jefferson] Permiso para V1_27 en Neon desde el Windows y pedido de publicar la entrega 4 (SC-192)

## Después

La entrega 3 (correo) pide una spec o una enmienda propia, cuando US-20 esté en Production y D-47 tenga respuesta.
