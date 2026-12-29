# Tasks: Prueba real de Ambiental 2026-2 en develop de Neon

**Input**: spec.md, plan.md · **Estado al 2026-12-03**: spec aprobada por Jefferson en el chat el 2026-12-03 («Sí, apruebo»), con D-66 a D-70 y J-83 a J-87 en sus valores provisionales. Cada tarea lleva su estimación en horas, que suma unas 25

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es la base como código de `db/` con sus pruebas en el clúster desechable y `[Jefferson]` marca lo que solo él decide o corre desde su Windows. Toda escritura en Neon la hace Jefferson, o Claude con su permiso, desde el Windows por `en_windows.py`, con respaldo previo, primero en seco y sin credenciales en archivos ni argumentos. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar.

## Fase 0 · Descubrimiento

- [x] T001 Candidatas, auditoría con tres lentes y el crítico, spec y seis `.feature` · 2026-12-03
- [x] T002 [Jefferson] Aprobar la spec y J-82 a J-87 · 2026-12-03, «Sí, apruebo»
- [ ] T003 [Jefferson] Pedir a cada profesor la confirmación de su PI (D-66) y su correo institucional, y a Claudia León D-67 a D-70 [US-114] [US-115] · 1 h · **Vigente**. D-67 a D-70 y la confirmación de D-76 quedan con la responsable de la carrera y la Coordinación de Ambiental. D-66 está resuelta.
- [ ] T004 [Jefferson] Escribir en `datos_reales/ambiental_2026_2/` el CSV de la programación y el de las descripciones, fuera de todo repositorio [US-114] [US-115] · 1 h · **Sin constancia**. La siembra de diciembre acredita el uso de un CSV. La preparación de ambos archivos queda sin constancia en git.

## Fase 1 · Contrato

- [x] T010 [Back] BR-PERIODO-07, BR-PERIODO-08 y BR-ACCESO-16 en las specs vivas y la fila de `specs/README.md` [US-113] [US-114] [US-116] · 2026-12-03
- [x] T011 [Back] `db/README.md` con el orden de la siembra de FR-007, las herramientas de `herramientas_neon/` suspendidas mientras dure la prueba y los comandos de `en_windows.py` sin valores secretos [US-115] · 2026-12-03
- [x] T012 [Back] Pasos compartidos de los Antecedentes en `tests/aceptacion/pasos/conftest.py` y el conteo de la spec 013 (23 escenarios) en `test_lectura_gherkin_es.py` [US-113..US-117] · 2026-12-03

## Fase 2 · Base

- [x] T020 [Base] Escribir primero los pasos de `retiro_de_la_demo.feature` y después `db/datos/retirar_demo_2026_2.sql`, con la marca preview, el orden de FR-002, la desactivación de FR-003 y los conteos esperados [US-113] · 2026-12-03
- [x] T021 [Base] Escribir primero los pasos de `plan_ambiental.feature` y después `db/datos/plan_ambiental_2026_2.sql`, con VALUES, `\copy` desde el CSV, el par SO comprobado y la negativa con cargas [US-114] · 2026-12-03
- [x] T022 [Base] Escribir primero los pasos de `cursos_listos.feature` y después `db/plataforma/neon/cursos_listos_prueba.sql`, en solo lectura y sin datos de personas [US-117] · 2026-12-03
- [x] T023 [Base] Escribir primero y después comprobar los pasos de `siembra_ordenada.feature`, con la huella por partes, `alcance_capacitacion.sql` y Q01 a Q21 [US-115] · 2026-12-03
- [x] T074 [Base] Escribir primero los cuatro escenarios de FR-013 en `plan_ambiental.feature` y después `db/datos/instrumento_plan_ambiental_2026_2.sql`, con la marca de entorno, la huella y la negativa por cargas [US-114] · 2026-12-14
- [x] T076 [Base] Escribir primero los escenarios 11 y 12 de FR-014 y sus pruebas sin escenario, y después el permiso `-v con_cargas` en los dos guiones del plan, con Proyecto en 450002 y el bloqueo `FOR UPDATE` en `plan_ambiental_2026_2.sql` [US-114] · 2026-12-14

## Fase 3 · Back

- [x] T030 [Back] Escribir primero los pasos de `claves_de_correos_reales.feature` y después `db/herramientas/asignar_claves.py`, desde la copia de `herramientas_neon/`, con la marca preview para otros dominios, sin crear ni reactivar cuentas y sin la clave en la salida [US-116] · 2026-12-03

## Fase 4 · Front

- [x] T040 [Front] Escribir primero la prueba en Vitest de `guia_del_profesor_ambiental.feature` y después `docs/capacitacion/guia_ambiental.md` [US-118] · 2026-12-03
- [ ] T041 [Front] Prueba de humo con Playwright contra la vista previa de develop, con una cuenta inventada de la rama hija, que sube un export inventado de un curso de la prueba, declara y descarga su R-17 PROVISIONAL [US-114] [US-118] · 1 h · El ensayo local con Vite y la API conectada a la rama hija pasa el 2026-12-03. Falta correrla en Vercel. Véase [audit.md](./audit.md). · **Vigente**. [audit.md](audit.md) registra el ensayo local. El responsable del proyecto tiene pendiente el humo en la vista previa.

## Fase 5 a 7 · Pruebas, auditoría y despliegue

- [x] T050 [Back] Suites completas del Back y del Front, `bash db/pruebas/correr_pruebas.sh` y `preflight.sh` en los dos [US-113..US-118] · 2026-12-03
- [x] T051 [Jefferson] Ensayo de la siembra completa en una rama hija desechable de develop de Neon, desde el Windows, y borrado de la rama al terminar [US-115] · 2026-12-03 · [Resultado del ensayo](./audit.md)
- [x] T060 [Back] `audit.md`, las líneas Verification de las specs vivas, `MEMORIA.md` y `CHANGELOG.md` [US-113..US-118] · 1 h · **Hecha**. [audit.md](audit.md), `MEMORIA.md` y `CHANGELOG.md` registran la construcción y la cobertura de aceptación.
- [x] T070 [Jefferson] Autorizar empujar `feat/013-prueba-ambiental-2026-2` del Back y del Front y fusionar sus PR en `develop` · 0,5 h · **Hecha**. Los [PR Back #73](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/73) y Front #53 acreditan la fusión en `develop` del 2026-12-06.
- [x] T071 [Jefferson] Siembra en develop de Neon en el orden de FR-007, cada paso en seco y después con aplicar, con respaldo cifrado previo [US-113] [US-114] [US-115] · 1 h · **Hecha**. [audit.md](audit.md) registra el respaldo, la corrida en seco y la aplicación de la siembra en `develop` el 2026-12-03 y la siembra de la rama principal el 2026-12-06.
- [ ] T072 [Jefferson] Contraseñas de los profesores reales con `asignar_claves.py` y la consulta de US-117 con LISTO en cada curso confirmado (SC-002) [US-116] [US-117] · 0,5 h · **Sin constancia**. [audit.md](audit.md) registra `SIN_CONTRASENA` en la rama principal. La asignación posterior y el estado `LISTO` quedan sin constancia en git.
- [ ] T073 [Jefferson] Registrar en `audit.md`, sin datos personales, el R-17 PROVISIONAL de cada curso cuyo profesor suba su export (SC-004) [US-114] · 0,5 h · **Sin constancia**. El R-17 provisional de la carga real queda sin constancia en git. Depende de que el docente suba su export.
- [x] T075 [Jefferson] Correr `instrumento_plan_ambiental_2026_2.sql` en la rama principal desde el Windows, con respaldo cifrado previo, en seco y después con `aplicar` y la huella [US-114] · 2026-12-14
- [x] T077 [Jefferson] Correr en la rama principal, desde el Windows y con respaldo cifrado previo, `plan_ambiental_2026_2.sql` con el texto de 450002 y `instrumento_plan_ambiental_2026_2.sql`, los dos con `-v con_cargas=450002`, en seco y después con `aplicar` y la huella [US-114] · 2026-12-14
