# Tasks: Descarga de los R-17 del curso en un .zip para la coordinación

**Input**: spec.md, plan.md · **Estado al 2026-12-02**: aprobada por Jefferson («Apruebo la 012»), con D-61 a D-65 y J-78 a J-80 en sus valores provisionales. J-81 queda cerrada, así que la construcción empieza sin esperar la spec 011 y no se fusiona a `develop` antes del 12-12-2026 (J-56). Cada tarea lleva su estimación en horas, que suma unas 30,5

Cada tarea lleva al comienzo el lugar donde ocurre, como en las specs anteriores. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front y `[Jefferson]` marca lo que solo él decide, autoriza o corre. Esta spec no tiene tareas `[Base]`. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar.

## Fase 0 · Descubrimiento

- [x] T001 Candidatas, auditoría con tres lentes y el crítico, spec y cuatro `.feature` · 2026-11-30
- [x] T002 [Jefferson] Aprobar la spec y J-78 a J-81 · 2026-12-02, «Apruebo la 012», con J-81 cerrada
- [ ] T003 [Jefferson] Llevar D-61 a D-65 a Claudia León y a la Secretaría Académica, junto con la estructura interna del Portafolio de Medición que ya se le pidió [US-109] [US-110] [US-112] · 0,5 h · **Vigente**. D-61, D-63, D-64 y D-65 siguen con la responsable de la carrera. El formato de Portafolio resuelve D-62.
- [x] T004 [Jefferson] Avisar en la spec 008 que J-55 vuelve como ruta 19 por esta spec, sin cerrar D-53 · 0,25 h · **Hecha**. La spec 008 registra que J-55 vuelve como ruta 19 y conserva D-53 abierta.
- [ ] T005 [Jefferson] En Staging, como Profesor de Pro_ABET_C01, revisar los permisos que heredan las carpetas creadas por el .zip de prueba y borrar un archivo dentro de ellas, y anotar el resultado en D-65 y D-64 [US-112] · 1 h · **Vigente**. El responsable del proyecto tiene pendiente verificar en Staging los permisos heredados y el borrado.

## Fase 1 · Contrato

- [x] T010 [Back] BR-R17-15 «Archivo .zip con los R-17 listos del curso» y BR-R17-16 «Disponibilidad del R-17» en `specs/features/r17/r17.spec.md`, y BR-AVANCE-06 «Campo r17 de cada sección» en `specs/features/avance/avance.spec.md`, todas propuestas [US-109] [US-110] [US-111] · 1,5 h · hecha el 2026-12-02
- [x] T011 [Front] §18 de `docs/03-api/contrato.md` con la ruta 19, sus códigos, cabeceras, mensajes y un ejemplo inventado, el campo `r17` de la ruta 17, la tabla general sin la ruta 19 reservada y `docs/specs/api-contracts.md` [US-109] [US-111] · 1,5 h · hecha el 2026-12-02
- [x] T012 [Front] ADR-012 «El .zip de los R-17 se arma en el Back» y la sección de P7 de `docs/01-arquitectura/frontend.md` con el botón, el conteo, los motivos, las instrucciones y la franja [US-112] · 1 h · hecha el 2026-12-02

## Fase 3 · Back

- [x] T020 [Back] Escribir primero los escenarios de US-111 y después `r17.disponibilidad()`, que `_generar()` llama antes de armar el libro, sin cambiar los mensajes de la ruta 7 [US-111] · 3 h · hecha el 2026-12-02
- [x] T021 [Back] Campo `r17` de la ruta 17 con `listo` y `motivo`, y la prueba de las claves cerradas de BR-AVANCE-04 actualizada [US-111] · 2 h · hecha el 2026-12-02
- [x] T022 [Back] Escribir primero los escenarios de US-110 y después `abet_carga/r17_zip.py` con la función pura de las entradas y el armado en `BytesIO` [US-110] · 2,5 h · hecha el 2026-12-02
- [x] T023 [Back] Escribir primero los escenarios de US-109 y después la ruta 19 en `app/rutas/resumen_curso.py`, con el 409 único, el 413, las cabeceras, la línea del registro, `tests/rutas_registradas.py` y la prueba de rutas con sesión de J-25 [US-109] · 4 h · hecha el 2026-12-02
- [x] T024 [Back] `scripts/preflight.sh` rechaza un .zip con un .xlsx anidado dentro de `tests/datos_inventados/`, con su caso en `scripts/probar_preflight.sh` (FR-014) · 1 h · hecha el 2026-12-02

## Fase 4 · Front

- [x] T030 [Front] Escribir primero los escenarios `@delegado_a_vitest` de US-112 y después el bloque de cada curso en `src/pantallas/Avance.tsx`, con el conteo, el motivo por sección, el botón, las instrucciones y la franja [US-112] · 3,5 h · hecha el 2026-12-02
- [x] T031 [Front] Descarga con `fetch`, credenciales y `blob` en `src/servicios/api.ts`, con el nombre de la cabecera, el botón deshabilitado mientras espera y el `detail` del 409 y del 413, y el campo `r17` en `src/servicios/tipos.ts` [US-112] · 1,5 h · hecha el 2026-12-02

## Fase 5 · Guía

- [ ] T040 [Front] Sección de la guía de la coordinación en `docs/capacitacion/` con la descarga desde P7, la subida con «Cargar paquete ZIP» en la carpeta correcta, la casilla de sobrescribir y el borrado del provisional, con capturas del .zip inventado en Staging y sin datos reales (FR-013) [US-112] · 2 h · texto hecho el 2026-12-02; faltan las capturas de Staging, que dependen de T005 y T070 · **Vigente**. La guía de Química contiene el texto. El responsable del proyecto tiene pendientes las capturas de Staging.

## Fase 6 · Humo y medición

- [x] T050 [Front] Humo con Playwright de P7 contra `scripts/api_local.sh`, con la descarga en una carpeta temporal fuera del repositorio y sus entradas leídas [US-112] · 2 h · hecha el 2026-12-02
- [ ] T060 [Back] Medir la ruta 19 con 30 secciones inventadas de un curso en la vista previa de Vercel, anotar los segundos y los bytes en SC-003 y decidir J-80 [US-109] · 1 h · **Vigente**. El responsable del proyecto tiene pendiente medir la ruta 19 con 30 secciones en la vista previa y decidir J-80.

## Fase 7 · Despliegue y cierre

- [x] T070 [Jefferson] Subir en Staging el .zip inventado de 5643 que da la vista previa, dentro de una carpeta de prueba, y comprobar SC-004 · 0,5 h · **Hecha**. `MEMORIA.md` registra T080 en Staging y el resultado de SC-004 para el [PR Back #170](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/170).
- [x] T071 [Back] `audit.md` con historia, escenario, prueba y resultado, y la Verification fechada de BR-R17-15, BR-R17-16 y BR-AVANCE-06 · 1 h · hecha el 2026-12-04, con `cumplimiento.md` de la spec 008 regenerado · [audit.md](./audit.md)
- [x] T072 [Jefferson] Autorizar el despliegue en Production después de `audit.md` · 0,25 h · Autorizado el 2026-12-06 con el «Sí, todo» de Jefferson, que pidió el sistema en la página oficial para el lunes 2026-12-07; Back #67 y Front #47 fusionados en `develop` y publicados en la versión 0.4.0. T060 sigue abierta

## Fase 8 · Enmienda del 2026-12-15 (formato del Portafolio)

- [x] T080 [Jefferson] Subir en Staging el .zip inventado de 5643 dentro de una carpeta de prueba «5643 QUÍMICA GENERAL» que ya tiene la carpeta «701», con la casilla de sobrescribir, y comprobar SC-004 enmendado, que `701/` y `702/` quedan directo dentro de ella sin una copia «(1)». Hecho el 2026-12-15 a las 12:20 y 12:21 con la sesión de Jefferson en Staging (Learn 4001.9), con la opción «Cargar y descomprimir» · 0,5 h
- [x] T081 [Back] Escribir primero los escenarios enmendados de US-109 y US-110 y después `ruta_de_entrada()` con `NNN/archivo`, `nombre_del_zip()` en `abet_carga/r17_zip.py` y la cabecera con `filename` y `filename*` de la ruta 19, con las pruebas de `tests/test_r17_zip.py`, `tests/test_api_resumen_curso.py` y los pasos de los dos `.feature` [US-109, US-110] · 3 h
- [x] T082 [Front] Escribir primero los escenarios enmendados de US-112 y después `nombreDelZip()` con `filename*` y la lista cerrada de J-193, el texto de ayuda de P7, la guía de la coordinación, la §18 del contrato y la §15 de `docs/01-arquitectura/frontend.md` [US-112] · 3 h
- [x] T083 [Front] Humo `e2e/humo_zip.spec.ts` con el nombre «5643 QUÍMICA GENERAL.zip» y las entradas `701/` y `702/` contra `scripts/api_local.sh` [US-112] · 1 h
- [x] T084 [Back] Sección «Enmienda del 2026-12-15» en `audit.md`, sin reescribir las filas de la matriz, y la Verification fechada del cambio de BR-R17-15 · 1 h
- [x] T085 [Jefferson] Llevar a Claudia León D-116 (R-18 y carpetas de la encuesta, del plan y de las rúbricas en el .zip, con el nombre exacto «del SO» o «del PI») y D-117 (un .zip por SO en los cursos con dos SO) · 0,25 h · **Retirada**. La spec 024 registra el cierre de D-116 y D-117 el 2026-12-15.
- [x] T086 [Front] [Back] La ayuda de P7, la guía, FR-011 y su escenario suman «Cargar» y luego «Cargar y descomprimir», el nombre de la opción en Learn 4001.9 que encontró T080 (Front 0.17.1) [US-112] · 0,5 h
