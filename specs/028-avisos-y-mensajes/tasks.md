# Tasks: Avisos y mensajes

**Input**: spec.md, plan.md · **Estado al 2026-12-23**: spec en borrador en `docs/028-ABET-17-avisos-y-mensajes`. Ninguna tarea de código empieza antes de T977.

`[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[QA]` es la comprobación de QA ABET y `[Jefferson]` marca lo que solo él decide o autoriza. Cada tarea de código empieza con su prueba, vista fallar, y termina con lo que debe pasar y lo que no. Las tareas empiezan en T961.

## Fase 0 · Spec

- [x] T961 [QA] Lectura del código y de las specs 007, 022, 025 y 026, `revision-historias.md`, `spec.md`, `plan.md`, este archivo y los 15 `.feature` · 2026-12-23
- [ ] T977 [Jefferson] Aprobación con la fusión del PR, con J-218 a J-227 confirmadas o cambiadas, y D-131 y D-132 enviadas a la carrera

## Entrega 1 · Avisos (ABET-17)

### Contrato

- [ ] T962 [Back] `specs/features/avisos/avisos.spec.md` con BR-AVISOS, los textos R28-001 a R28-014 en `specs/020-textos-sin-ia/textos.md` y el registro de los 15 `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py` [US-384..US-398]
- [ ] T963 [Front] Conciliación con el prototipo de UX/UI ABET, página del panel en `design-system/abet-ulima/pages/` y rutas 34 a 38 en `docs/03-api/contrato.md` [US-384..US-390]

### Base y Back

- [ ] T964 [Back] V1_25, permisos de `crear_rol_app.sql`, lista de migraciones de las pruebas y Q29 con su siembra a propósito [US-391]
- [ ] T965 [Back] `abet_carga/avisos.py` con la sección recordable y el estado de la fecha en hora de Lima [US-386] [US-390]
- [ ] T966 [Back] Rutas 34 y 35 [US-387] [US-390]
- [ ] T967 [Back] Rutas 36 y 37, con la prueba de dos envíos a la vez [US-386] [US-388]
- [ ] T968 [Back] Ruta 38 y la prueba de que una fecha vencida no cambia la carga ni la declaración [US-389]
- [ ] T969 [Back] Pasos de pytest-bdd de la entrega 1, claves cerradas, `no-store` y líneas del registro [US-386..US-391]

### Front

- [ ] T970 [Front] Campana en la cabecera, lectura de la ruta 34 y tolerancia al 404 y al 500 [US-384]
- [ ] T971 [Front] Panel con `cargarLaLlegada`, recordatorios unidos, fecha límite, lectura sin vaciar la memoria y teclado [US-385] [US-387] [US-390]
- [ ] T972 [Front] P7 con el envío, la confirmación, la lectura y la fecha límite, solo para la coordinación del curso [US-388] [US-389]
- [ ] T973 [Front] Pruebas de Vitest con el título de cada escenario y la comparación del panel con P13 en los casos de `tests/spec025` (SC-180) [US-384..US-390]

### Humo y cierre

- [ ] T974 [QA] Humo con Playwright a 375 y 1100 px, y los permisos negativos de las rutas 34 a 38 en develop con cuentas inventadas [US-384..US-391]
- [ ] T975 [QA] `audit.md` de la entrega 1 y Verification de BR-AVISOS
- [ ] T976 [Jefferson] Permiso para V1_25 en Neon desde el Windows y para publicar en el orden base, Back y Front

## Entrega 2 · Mensajes (ABET-18)

### Contrato

- [ ] T980 [Jefferson] Respuesta de la carrera a D-131 o autorización escrita para publicar con el valor provisional (SC-186)
- [ ] T981 [Back] `specs/features/mensajes/mensajes.spec.md` con BR-MENSAJES, el cambio fechado de BR-RESULTADOS-18 (J-224) y los textos R28-015 a R28-023 [US-392..US-398]
- [ ] T982 [Front] Rutas 39 a 42 y el campo `mensajes` de la 34 en el contrato, y la página de P15 en el sistema de diseño [US-394..US-396]

### Base y Back

- [ ] T983 [Back] V1_26, permisos y Q30 con su siembra a propósito [US-392] [US-398]
- [ ] T984 [Back] `parte_de_la_conversacion()` y las rutas 39, 40 y 42, con todos los 403 [US-392] [US-396] [US-397]
- [ ] T985 [Back] Ruta 41, con el rechazo sin eco, la clave de envío, el orden de llegada, los 409 y el 429 [US-393] [US-395] [US-397]
- [ ] T986 [Back] `ACCESO_SIN_DATOS` con las tres tablas, la prueba del respaldo y la nota en la guía de restauración [US-398]
- [ ] T987 [Back] `mensajes` en la ruta 34, pasos de pytest-bdd y la prueba del registro sin textos, también en un 500 [US-396] [US-398]

### Front

- [ ] T990 [Front] P15 con su entrada en el menú, la lista, la conversación, el campo y el aviso fijo [US-394] [US-397]
- [ ] T991 [Front] Consulta periódica con sus pausas y esperas [US-395]
- [ ] T992 [Front] Conversaciones sin leer en la campana y en el panel [US-396]
- [ ] T993 [Front] Pruebas de Vitest con el título de cada escenario [US-394..US-397]

### Humo y cierre

- [ ] T988 [QA] Humo con dos sesiones, coordinación y docente, y los permisos negativos de las rutas 39 a 42, con el Director y otra coordinación incluidos [US-392..US-398]
- [ ] T989 [QA] Medida en develop de la CPU por consulta y del cómputo de Neon con una conversación abierta, y comprobación del plan de las dos cuentas (J-222)
- [ ] T994 [QA] `audit.md` de la entrega 2 y Verification de BR-MENSAJES
- [ ] T995 [Jefferson] Permiso para V1_26 en Neon desde el Windows y para publicar

## Después

La entrega 3 (correo) pide una spec o una enmienda propia, cuando US-20 esté en Production y D-47 tenga respuesta.
