# Implementation Plan: Descarga de los R-17 del curso en un .zip para la coordinación

**Branch**: `docs/012-zip-r17-coordinacion` del Back (PR a `develop`), con el contrato en el Front y la implementación en `feat/012-zip-r17-coordinacion` después de la aprobación | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

## Summary

La coordinación descarga hoy cada R-17 por separado en la ruta 7, y Claudia León pide que todos lleguen a una carpeta del Portafolio de Medición en la Colección de Blackboard, donde el sistema no puede escribir. El plan retoma la ruta 19 reservada por J-55 de la spec 008 para entregar en un .zip los R-17 listos de un curso y un periodo, con la estructura de carpetas que «Cargar paquete ZIP» reproduce en la Colección. Suma a la ruta 17 si el R-17 de cada sección está listo, desde la misma función que usa la generación, y lleva a P7 el botón, el conteo y las instrucciones de subida. No hay migraciones ni dependencias nuevas.

## Technical Context

- **Base.** Sin migraciones, vistas ni GRANT. La ruta 19 lee lo mismo que la ruta 7 (`abet.carga`, `abet.v_r17_por_pi`, la declaración de V1_15 y los profesores de V1_16) en una transacción READ ONLY con REPEATABLE READ.
- **Back.** Python 3.12 con FastAPI. La ruta 19 se suma a `app/rutas/resumen_curso.py` con el guardián `puede_ver_avance()` y `secciones_visibles()` de `app/permisos.py`, y toma el `carga_id` de `avance.etapas()`. Nace `abet_carga/r17_zip.py` (propuesta) con la función pura de las entradas y el armado en `BytesIO` con `zipfile`. `abet_carga/r17.py` suma `disponibilidad()` (propuesta), que `_generar()` llama antes de armar el libro y que `abet_carga/avance.py` usa para el campo `r17` de la ruta 17. El registro usa el logger `abet.api` que ya existe. `scripts/preflight.sh` rechaza un .zip con un .xlsx anidado dentro de `tests/datos_inventados/` (FR-014).
- **Front.** React 19 con Vite, TypeScript y Tailwind 4, sin dependencias nuevas. Cambian `src/pantallas/Avance.tsx` (conteo, motivo por sección, botón, instrucciones y franja), `src/servicios/api.ts` (descarga con `fetch` y `blob`) y `src/servicios/tipos.ts` (campo `r17`).
- **Contrato.** La §18 de `docs/03-api/contrato.md` del Front con la ruta 19 y el campo `r17` de la ruta 17, la tabla general sin la ruta 19 reservada, `docs/specs/api-contracts.md`, ADR-012 y la sección de P7 de `docs/01-arquitectura/frontend.md`.
- **Pruebas.** pytest-bdd 9 en el Back sobre el clúster desechable, con el .zip leído en memoria por `zipfile`. Vitest con `simularApi` en el Front para los escenarios `@delegado_a_vitest` y Playwright para el humo de P7 contra `scripts/api_local.sh`, con la descarga en una carpeta temporal fuera de todo repositorio.
- **Despliegue.** Vercel sin `maxDuration` hasta que T060 mida el curso más grande (J-80). La prueba en Staging de la subida del .zip inventado y de los permisos de sus carpetas la hace Jefferson (T005 y T070).

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | El .zip reúne los R-17 que genera `r17.generar()` sin recalcular nada, y la ruta 17 y la ruta 19 usan la misma `disponibilidad()` |
| II · Privacidad por diseño y solo datos inventados | El .zip no trae datos que la ruta 7 no entregue ya a esa cuenta, las rutas de las entradas no llevan nombres de personas y ningún .zip entra a git. D-65 deja a la carrera el público de la Colección |
| III · Toda carga es atómica y trazable | No cambia la carga. La descarga deja una línea del registro sin datos de estudiantes |
| IV · Las reglas son datos versionados y lo provisional se ve | Los R-17 provisionales conservan su sufijo y P7 avisa qué hacer con ellos (D-64) |
| V · Contrato, historias auditadas y prueba antes de desplegar | 25 candidatas auditadas, contrato de la ruta 19 antes del código y pruebas primero |
| VI · Capas y privilegio mínimo | `abet_app` no gana permisos y `app/permisos.py` sigue siendo el único dueño de la visibilidad |

## Fases

| Fase | Contenido | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Candidatas, auditoría, spec, aprobación y consultas a la carrera | T001 a T005 |
| 1 · Contrato | BR-R17-15, BR-R17-16 y BR-AVANCE-06 en las specs vivas, §18 del contrato y ADR-012 | T010 a T012 |
| 2 · Base | Sin cambios | — |
| 3 · Back | `disponibilidad()`, campo `r17` de la ruta 17, `r17_zip.py`, ruta 19 y preflight | T020 a T024 |
| 4 · Front | P7 y la descarga | T030 a T031 |
| 5 · Guía | Guía de la coordinación con el .zip inventado | T040 |
| 6 · Humo y medición | Humo de P7 con Playwright y medición del curso grande | T050 y T060 |
| 7 · Despliegue y cierre | Prueba en Staging, `audit.md`, Verification de las specs vivas y despliegue | T070 a T072 |

## Riesgos

- Los permisos que heredan las carpetas creadas por el .zip en la Colección siguen sin probarse, y deciden si el .zip puede usarse con R-17 que traen códigos de estudiante (D-65 y T005).
- Si el proyecto de Vercel no usa Fluid compute, el tiempo máximo por omisión puede ser menor que 300 segundos, y T060 lo mide antes de desplegar.
- Si D-62 cambia los nombres después de las primeras subidas, quedan ramas duplicadas en la Colección que alguien borra a mano.
