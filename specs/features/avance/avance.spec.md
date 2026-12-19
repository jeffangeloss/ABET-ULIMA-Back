---
name: Avance del registro
description: Etapa de cada sección al alcance de la coordinación, por carrera o por curso, y su conteo, en la ruta 17 GET /api/avance, sin cifras del R-17 ni datos de personas.
targets:
  - ../../../app/rutas/avance.py
  - ../../../abet_carga/avance.py
  - ../../../app/permisos.py
---

# Avance del registro

> **Estado al 2026-12-04.** BR-AVANCE-06 recibe su Verification con T071 de la spec 012, en `feat/012-zip-r17-coordinacion` y sin fusionar a `develop`. **Estado al 2026-12-02.** BR-AVANCE-06 llega con la fase 1 de la spec 012 (T010), escrita antes de su código y sin Verification todavía. **Estado al 2026-11-23 (T038).** Los archivos de `targets` existen y BR-AVANCE-01 a 04 tienen su prueba en verde. BR-AVANCE-05 sigue sin código, porque el campo `profesores` espera a D-47 y a D-51. **Estado al 2026-11-23.** Spec viva abierta con la etapa B de la spec 007 (US-64 y US-65, FR-014 de esa spec), que la spec 008 construye con el alcance de la coordinación por carrera o por curso (J-57 y T010 de la spec 008). Las reglas se escriben antes del código, los archivos de `targets` nacen con T038 de la spec 008 y la sección Verification se llena con su T060.

Esta spec viva fija qué devuelve la ruta `GET /api/avance` de la interfaz de programación de aplicaciones (application programming interface, API), la ruta 17 de `docs/03-api/contrato.md` del Front, con la que la coordinación sigue el registro de los profesores sin abrir sección por sección, y qué lee de ella la pantalla P7 «Avance del registro» (propuesta). Cada regla de negocio (business rule, BR) nombra su fuente en `specs/007-experiencia-por-cuenta/spec.md` o en `specs/008-ciclo-quimica-industrial/spec.md`, sean historias de usuario (user stories, US), requisitos funcionales (functional requirements, FR) o decisiones abiertas (D de la carrera y J de Jefferson), con la spec que la fija. Cada regla nombra también las tablas que lee y el escenario que la prueba, citado por su título, de `specs/007-experiencia-por-cuenta/aceptacion/avance_del_registro.feature` o de `specs/008-ciclo-quimica-industrial/aceptacion/avance_del_curso.feature`. Los textos entre «» son literales, y lo marcado «(propuesta)» no está fijado en las decisiones de la spec, como en los `.feature`, aunque algún escenario ya lo compruebe. Los ejemplos usan solo datos inventados, con correos del dominio reservado `example.invalid`.

## User Stories

| ID | Descripción | Spec |
| --- | --- | --- |
| US-64 | La ruta 17 da a la coordinación la etapa de cada sección | spec 007 |
| US-65 | La coordinación entra a P7 y ve cuántas secciones faltan | spec 007 |
| US-66 | P7 dice a quién recordar el registro, que espera a D-47 y a D-51 de la spec 008 | spec 007 |
| US-79 | La ruta 17 y P7 alcanzan a la coordinación del curso | spec 008 |
| US-111 | La ruta 17 dice si el R-17 de cada sección está listo | spec 012 |

## Business Rules

### BR-AVANCE-01: Solo la coordinación lee el avance, en el orden 401, 403 y 422
- `GET /api/avance` exige la sesión y admite solo a un usuario activo con rol COORDINADOR, por `puede_ver_avance()` de `app/permisos.py` (BR-ACCESO-12). Sin sesión responde 401, el profesor recibe 403 con «Esta página es de la Coordinación.» (propuesta) también con un periodo mal formado, y la coordinación con un periodo de otra forma que `AAAA-C` recibe 422 con «El periodo no tiene la forma AAAA-C.».
- Sin `periodo`, la ruta usa `PERIODO_VIGENTE`, como la lista de secciones (BR-PERIODO-01), y con `periodo` sigue el periodo elegido (BR-PERIODO-05). Lleva `Cache-Control: no-store`, como toda `/api`, y entra en la prueba que recorre las rutas registradas (`tests/rutas_registradas.py`).
- **Fuente**: US-64 y FR-008 de la spec 007, y US-79 de la spec 008.
- **Prueba**: «Solo la coordinación lee el avance, en el orden 401, 403 y 422» y «Sin periodo, la ruta 17 usa el periodo vigente» (`avance_del_registro.feature`), y «El profesor del curso no lee el avance» (`avance_del_curso.feature`).

### BR-AVANCE-02: Las secciones del avance salen de secciones_visibles()
- La ruta devuelve solo las secciones que `app/permisos.secciones_visibles()` da a la cuenta en el periodo, sin una rama por rol ni una condición de alcance propia (BR-ACCESO-07 y BR-ACCESO-13). La coordinación de Ambiental, con la carrera AMB, recibe las secciones de su carrera, y la coordinación de Química General, con 5643 en 2026-1, recibe la 701 a la 704 y ninguna de 450002.
- Un periodo sin secciones al alcance responde 200 con `secciones` vacía y el conteo en 0, así que la coordinación de Ambiental recibe el avance de 2026-1 vacío y la del curso el de 2026-2 vacío.
- **Fuente**: FR-008 de la spec 007, y US-79, FR-008 y FR-014 de la spec 008.
- **Prueba**: «La ruta 17 da la etapa de cada sección en el orden de asignatura y número» (`avance_del_registro.feature`), y «La ruta 17 da la etapa de cada sección del curso y ninguna de otro curso», «Un periodo sin secciones del curso responde vacío» y «La coordinación de Ambiental no ve el avance de Química» (`avance_del_curso.feature`).

### BR-AVANCE-03: La etapa se deriva en cada lectura con la precedencia de J-48
- Cada sección recibe una sola etapa, derivada en cada lectura en una sola consulta del Back y sin guardarse en ninguna tabla. Primero SIN_PLAN, cuando `abet.plan_medicion` no tiene filas de su asignatura en el periodo, después PUBLICADA, con una carga PUBLICADA en `abet.carga`, después SIN_PROFESOR, sin una cuenta activa que dicte la sección en `acceso.docente_seccion`, después CON_RECHAZO, con al menos una carga RECHAZADA, y en otro caso SIN_CARGA.
- Una sección con una carga PUBLICADA y su único profesor dado de baja después queda PUBLICADA, una carga EN_CURSO no cuenta como carga y una carga REEMPLAZADA con su sucesora PUBLICADA deja la sección en PUBLICADA (valor provisional de J-48 de la spec 007). La 704 de Química General, sin profesor, queda en SIN_PROFESOR, como en `secciones_sin_docente.sql` de la spec 006.
- **Cambio del 2026-12-07 (spec 016, J-51 ligera, BR-ACCESO-17).** Dicta la sección una cuenta PROFESOR activa, o una cuenta COORDINADOR activa con la sección dentro de su alcance de `acceso.coordinacion_alcance`, la misma condición de `app/permisos._EN_EL_ALCANCE`, que `abet_carga/avance.py` copia en línea. Una COORDINADOR con su fila fuera de su alcance no cuenta y la sección sigue en SIN_PROFESOR. Así la sección que dicta el Director de 450004 sección 410 da SIN_CARGA, y CON_RECHAZO después de una carga rechazada, porque SIN_PROFESOR ya no la tapa. La regla de las líneas anteriores, que solo contaba cuentas PROFESOR, valía mientras la coordinación no podía subir.
- **Fuente**: US-64, FR-009 y J-48 de la spec 007.
- **Prueba**: «La precedencia de J-48 decide la etapa de cada sección» (`avance_del_registro.feature`) y «La ruta 17 da la etapa de cada sección del curso y ninguna de otro curso» (`avance_del_curso.feature`).

### BR-AVANCE-04: Respuesta, orden y conteo sin cifras del R-17 ni datos de personas
- La ruta responde `periodo`, `conteo`, con `secciones` y una cifra por etapa, y `secciones`, cada una con `seccion_id`, `asignatura` (`codigo` y `nombre`), `numero`, `etapa` y el `carga_id` de su carga PUBLICADA o `null`, en el orden de código de asignatura y número de sección (J-47 de la spec 007).
- La respuesta no trae porcentajes, niveles, cifras del R-17, códigos ni nombres de estudiantes, nombres de profesores ni datos de `acceso.credencial`. El bloque de reglas y la división de la carga publicada entre declarada y por declarar llegan después como campos aditivos.
- P7 escribe lo que trae la ruta, con «N de M secciones con carga publicada.» y cada etapa con texto además de cualquier color, y su título para la coordinación de un curso es «Avance del registro del curso» (propuesta, FR-014 de la spec 008). Sus textos viven en `docs/01-arquitectura/frontend.md` del Front y los prueba Vitest.
- **Fuente**: US-64, US-65, FR-009, FR-010 y J-47 de la spec 007, y FR-014 de la spec 008.
- **Prueba**: «La ruta 17 da la etapa de cada sección en el orden de asignatura y número» (`avance_del_registro.feature`) y «La ruta 17 da la etapa de cada sección del curso y ninguna de otro curso» (`avance_del_curso.feature`). Los escenarios de P7 los prueba Vitest en el Front.
- **Cambio del 2026-12-15 (spec 024).** Cada elemento de `secciones` suma el campo `so` de BR-AVANCE-07, como campo aditivo. Las demás claves, el orden y el conteo no cambian, y la prueba de claves cerradas suma la clave. **Prueba** (`so_en_el_avance.feature`): «Las claves de cada sección son las de hoy más so».
- **Cambio del 2026-12-18 (spec 027, propuesta).** Cada elemento de `secciones` suma el campo `trabajos` de BR-TRABAJOS-07, con `estado`, `evaluados` y `ligados`, o `null` sin carga PUBLICADA, como campo aditivo. El campo trae solo cuentas y estados, así que la regla de esta ruta sobre los códigos de estudiante no cambia. Las demás claves, el orden y el conteo no cambian, y la prueba de claves cerradas suma la clave. **Prueba** (`trabajos_en_la_ruta_17.feature`): «Las claves de cada sección son las de hoy más trabajos».

### BR-AVANCE-05: Los correos de los profesores esperan a D-47 y a D-51
- El campo `profesores` de US-66 no existe mientras D-47 no se responda en Ambiental ni D-51 en Industrial. Si la respuesta es sí, trae solo a la cuenta COORDINADOR, en orden alfabético, los correos de los usuarios activos con rol PROFESOR de `acceso.docente_seccion` en las secciones CON_RECHAZO y SIN_CARGA, y `[]` en las demás, sin nombres y sin envío desde la aplicación.
- La ruta 17 de Industrial sale sin el campo `profesores`, y la guía de la capacitación no lo promete (US-87 de la spec 008).
- **Fuente**: US-66, FR-010 y D-47 de la spec 007, y D-51 de la spec 008.
- **Prueba**: «La ruta 17 trae solo los correos de los profesores activos de las secciones que faltan» (`avance_del_registro.feature`), que espera a D-47 con los demás escenarios de US-66.

### BR-AVANCE-06: Campo r17 de cada sección (spec 012) (propuesta)
- Cada elemento de `secciones` suma el campo `r17`, un objeto con `listo` (booleano), `provisional` y `motivo`, que es `null` cuando `listo` es verdadero y `SIN_CARGA_PUBLICADA`, `SUPERA_PLANTILLA` o `DECLARACION_PENDIENTE` cuando es falso. Es un campo aditivo de BR-AVANCE-04, así que las demás claves, el orden y el conteo no cambian.
- El valor sale de `r17.disponibilidad()` (BR-R17-16), la misma función que `_generar()` usa antes de armar el libro, así que la ruta 17, la ruta 7 y la ruta 19 dicen lo mismo de cada sección. Una sección sin carga PUBLICADA, como la 703 con solo una carga RECHAZADA o la 704 sin carga, trae `listo` falso y `SIN_CARGA_PUBLICADA`, y una sección PUBLICADA sin declaración vigente completa trae `DECLARACION_PENDIENTE`, aunque su etapa siga siendo PUBLICADA (BR-AVANCE-03).
- La comprobación prescinde del libro y de la plantilla. La respuesta sigue sin cifras del R-17, niveles, correos ni nombres de personas. Las demás reglas de la ruta no cambian, ni el orden 401, 403 y 422 (BR-AVANCE-01) ni las secciones de `secciones_visibles()` (BR-AVANCE-02).
- Enmienda del 2026-12-14 (FR-012). Para un R-17 listo, `provisional` es verdadero si alguna fila de su carga en `abet.v_r17_por_pi` tiene la marca provisional. Para un R-17 pendiente, el valor es `null`. La consulta usa la misma instantánea que la disponibilidad.
- P7 cuenta «N de M secciones con R-17 listo.» con estas cifras, sin recalcularlas, y escribe el motivo de cada sección que no está lista (US-112 de la spec 012).
- **Fuente**: US-111, FR-009 y FR-010 de la spec 012, y AD-124.
- **Prueba** (`specs/012-zip-r17-coordinacion/aceptacion/r17_listo_en_el_avance.feature`): «Cada sección trae listo y motivo», «Una carga que no cabe en la plantilla trae SUPERA_PLANTILLA», «La ruta 17, la ruta 7 y la ruta 19 coinciden» y «La comprobación no arma libros ni suma datos de personas». La prueba de las claves cerradas de BR-AVANCE-04 pasa a esperar `r17` en cada sección (T021), y los escenarios de P7 los prueba Vitest en el Front.

### BR-AVANCE-07: Campo so de cada sección (spec 024) (propuesta)
- Cada elemento de `secciones` suma el campo `so`, la lista de los SO que mide la asignatura de la sección en el periodo, en orden ascendente, como enteros. Sale de `sos_del_curso(conexion, periodo_id, asignatura_id)` de `abet_carga/avance.py`, que lee el plan del periodo y la asignatura y une los SO de todas sus carreras, sin mirar la carrera de la cuenta, y vale `[]` para una asignatura sin plan. Una sección sin carga trae los SO de su asignatura (AD-400).
- Es la misma función que usan las rutas 19 y 22 para el 422 del SO no medido, así que P7 nunca ofrece un botón para un SO que la ruta rechazaría. La ruta 17 sigue sin armar libros, sin escribir archivos y sin cifras del R-17, niveles, correos ni nombres de personas.
- P7 ofrece un botón «Descargar el .zip del SO {n}» por cada SO de la lista, también en un curso de un SO, y sin el campo, frente a un Back anterior, el botón de hoy (J-197). Los textos de P7 los prueba Vitest en el Front.
- **Fuente**: US-317 y US-318, FR-227, FR-252 y FR-253 de la spec 024, J-197 y AD-400.
- **Prueba** (`specs/024-entregables-por-so/aceptacion/so_en_el_avance.feature`): «Cada sección trae los SO del plan de su asignatura en orden ascendente», «Una sección sin carga trae los SO de su asignatura», «Una asignatura sin plan trae una lista vacía», «La lista sale en orden ascendente aunque el plan se haya cargado en desorden», «La lista une los SO de todas las carreras del plan», «La lista coincide con los SO que las rutas 19 y 22 aceptan», «Las claves de cada sección son las de hoy más so» y «La ruta 17 sigue sin armar libros ni escribir archivos».

## Verification

- 2026-12-18 (T920 de la spec 027). `ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_trabajos_027_feature.py` da 44 passed sobre 24caf55, el árbol de `develop` e2ee6bf, con los escenarios de `specs/027-trabajos-de-los-alumnos/aceptacion/trabajos_en_la_ruta_17.feature`, y `npx vitest run` del Front sobre 70114b2 da 2299 aprobadas, con `tests/spec027/trabajos_en_el_avance.test.tsx`. Cubre el cambio del 2026-12-18 de BR-AVANCE-04, el campo aditivo `trabajos` con solo cuentas y estados, sin códigos de estudiante.
- 2026-12-15 · ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider con los siete módulos de pasos de la spec 024 (150 passed en 52,59 s, sobre 5f25f7e de feat/024-entregables-por-so). `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` da 17 passed y cubre BR-AVANCE-07 y el cambio fechado de BR-AVANCE-04, y `npx vitest run tests/spec024` del Front da 84 passed (spec 024, T591).
- 2026-12-04 (T071 de la spec 012). `ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider` da 3084 passed y 15 skipped, con `tests/aceptacion/pasos/test_r17_listo_en_el_avance_feature.py` (4 passed), `tests/test_r17_disponibilidad.py` (32 passed) y `tests/test_api_avance.py` (12 passed) en verde, y `npx vitest run tests/spec012` del Front da 50 aprobadas. Cubre BR-AVANCE-06 en la ruta 17 y en P7, con la carga de cuatro PI lista desde la ampliación del R-17 (PR #66). Auditoría en `specs/012-zip-r17-coordinacion/audit.md`, en `feat/012-zip-r17-coordinacion` y sin fusionar a `develop`.
- 2026-11-23 (T060 de la spec 008). `uv run --frozen --no-build pytest -q -p no:cacheprovider` da 2095 passed y 18 skipped, con `tests/aceptacion/pasos/test_avance_feature.py` y `tests/test_api_avance.py` en verde, y `npm test` del Front da 283 aprobadas y 1 pendiente, con `tests/pantallas/Avance.test.tsx` y `tests/spec008/avance_del_curso.test.tsx`. Cubre BR-AVANCE-01 a 04 en la ruta 17 y en P7, con el título «Avance del registro del curso» para el alcance CURSO. El pendiente es «Atrás desde P4 abierta con «Ver la carga» vuelve a P7», que espera a US-52 de la spec 005, y BR-AVANCE-05 sigue esperando a D-47 y a D-51.
- 2026-11-23 (T038 de la spec 008). `uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_avance_feature.py tests/test_api_avance.py` da 21 passed. Cubre BR-AVANCE-01 (el orden 401, 403 y 422, el periodo vigente y las rutas registradas), BR-AVANCE-02 (la carrera, el curso, Ambiental sin Química, el periodo vacío y la coordinación sin alcance), BR-AVANCE-03 (el esquema de J-48 con siete casos y la lectura sin escritura) y BR-AVANCE-04 (las claves cerradas, el orden, el conteo y SC-005 con 60 secciones). BR-AVANCE-05 espera a D-47 y a D-51. La línea de T060 llega con la auditoría.
