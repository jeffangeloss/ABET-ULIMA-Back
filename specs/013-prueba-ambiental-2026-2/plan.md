# Implementation Plan: Prueba real de Ambiental 2026-2 en develop de Neon

**Branch**: `docs/013-prueba-ambiental-2026-2` del Back (PR a `develop`), con la implementación en `feat/013-prueba-ambiental-2026-2` después de la aprobación | **Date**: 2026-12-03 | **Spec**: [spec.md](./spec.md)

## Summary

Develop de Neon tiene la demo inventada de 450002 en las secciones 410 y 411 y solo el plan de 450002. El plan retira esa demo con un guion que borra en seco por omisión, registra el plan de 2026-2 de los cursos de la prueba con los PI de D-66, siembra las secciones con `cargar_programacion.py`, asigna contraseñas a los correos reales con una herramienta versionada y da una consulta de cursos listos. La guía del profesor vive en el Front. No hay migraciones, rutas ni pantallas nuevas.

## Technical Context

- **Base.** PostgreSQL 18 en Neon con Flyway 13.9, sin migración nueva. Nacen `db/datos/retirar_demo_2026_2.sql`, `db/datos/plan_ambiental_2026_2.sql` y `db/plataforma/neon/cursos_listos_prueba.sql` (propuestas).
- **Back.** Python 3.12. Nace `db/herramientas/asignar_claves.py` (propuesta), versionada desde `herramientas_neon/`, con getpass y Argon2id. `cargar_programacion.py` no cambia.
- **Front.** Nace `docs/capacitacion/guia_ambiental.md` con su prueba en Vitest, y la prueba de humo con Playwright recorre la vista previa con una cuenta inventada.
- **Pruebas.** pytest-bdd 9 sobre `tests/cluster_desechable.py`, nunca en localhost:5432 ni en Neon. El ensayo completo corre después en una rama hija desechable de develop de Neon (J-87).
- **Datos.** En el repositorio, solo `example.invalid`, «Profesor Inventado» y códigos 99. Los correos, los nombres y las descripciones reales viven en `datos_reales/ambiental_2026_2/`, fuera de todo repositorio, y entran a Neon solo desde el Windows de Jefferson por `en_windows.py`.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | El plan y las secciones viven en la base, y la consulta de US-117 los lee en solo lectura |
| II · Privacidad por diseño y solo datos inventados | Ningún dato real entra a git, las herramientas se niegan a leer un archivo dentro de un repositorio y la consulta no muestra correos ni nombres |
| III · Toda carga es atómica y trazable | Retiro, plan y programación corren en una transacción cada uno, en seco por omisión y con conteos esperados |
| IV · Las reglas son datos versionados y lo provisional se ve | Los R-17 salen PROVISIONALES (AD-139) y los PI provisionales esperan la confirmación de D-66 |
| V · Contrato, historias auditadas y prueba antes de desplegar | 13 candidatas auditadas, crítico de arquitectura, pruebas primero y ensayo en rama hija |
| VI · Capas y privilegio mínimo | El retiro corre con el dueño y solo con la marca preview, porque `abet_app` no tiene DELETE |

## Phases

0. **Descubrimiento.** Candidatas, auditoría con tres lentes y el crítico, spec y seis `.feature`, y aprobación de Jefferson.
1. **Contrato.** BR-PERIODO-07, BR-PERIODO-08 y BR-ACCESO-16 en las specs vivas, `db/README.md` con el orden de la siembra y los pasos compartidos de los Antecedentes.
2. **Base.** Retiro, plan y consulta de cursos listos, con pytest-bdd primero.
3. **Back.** `asignar_claves.py` versionada, con pytest-bdd primero.
4. **Front.** Guía del profesor con Vitest y la prueba de humo con Playwright.
5. **Pruebas y ensayo.** Suites del Back y del Front, `correr_pruebas.sh`, `preflight.sh` y la siembra completa en una rama hija de develop de Neon.
6. **Auditoría.** `audit.md`, las líneas Verification de las specs vivas, `MEMORIA.md` y `CHANGELOG.md`.
7. **Despliegue en develop de Neon.** Respaldo cifrado y la siembra en el orden de FR-007 desde el Windows, cada paso primero en seco y con el «sí» de Jefferson.

## Estimación y fecha

### Descarga del R-17 con cinco PI

El ensayo de la sección 410 publica y declara los cinco PI. Jefferson pide continuar con la ampliación del reporte. Primero se reproduce el 422 mediante la ruta de descarga, con cuatro y cinco PI como casos de expansión y con seis como límite. Después el generador agrega filas en los dos bloques, desplaza las zonas inferiores y actualiza los rangos como parte del mismo XLSX. Por último se comprueban la constancia, los recuadros, la tabla de 142 mediciones y las salidas para planes de uno a tres PI.

La estimación por tarea está en `tasks.md` y suma unas 25 horas, de las cuales unas 15 son de construcción. Con unas 9 horas diarias la construcción cubre dos días después de la aprobación. La siembra en develop depende además de los correos reales y de la confirmación de los PI de cada profesor (D-66), y 450046 de su sílabo y su docente (D-70).
