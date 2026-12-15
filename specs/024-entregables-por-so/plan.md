# Implementation Plan: Entregables por SO para el Portafolio de Medición

**Branch**: `docs/024-entregables-por-so` (spec) y `feat/024-entregables-por-so` (Back y Front) · **Date**: 2026-12-15 · **Spec**: [spec.md](./spec.md)

## Summary

El parámetro opcional `so` llega a las rutas 7, 19 y 22. El R-17 y el R-18 se arman como hoy, con las mismas guardias, y al final filtran sus PI por SO. La ruta 19 con `so` arma un .zip por SO con los R-17 de las secciones, el R-18 cuando el análisis del curso lo permite, la rúbrica general del SO y dos carpetas con un `LEAME.txt`. La ruta 17 dice qué SO mide cada sección, P7 ofrece un botón por SO y P4 un enlace por SO. Sin `so` nada cambia.

## Technical Context

- **Back**: Python 3.12, FastAPI, psycopg 3, openpyxl, pytest y pytest-bdd, con el clúster desechable de PostgreSQL de las pruebas. Ningún cambio de base.
- **Front**: React con Vite y TypeScript, Vitest y Playwright.
- **Archivos del Back**: `app/configuracion.py`, `app/rutas/cargas.py` (ruta 7), `app/rutas/resumen_curso.py` (rutas 19 y 22), `app/rutas/avance.py` (ruta 17), `abet_carga/avance.py`, `abet_carga/r17.py`, `abet_carga/r18.py`, `abet_carga/analisis_curso.py`, `abet_carga/r17_zip.py`, `abet_carga/rubrica.py` (nuevo), `scripts/api_local.sh`, `db/datos/humo_024_inventado.sql` (nuevo), las pruebas y los pasos.
- **Archivos del Front**: `src/servicios/api.ts`, `src/servicios/tipos.ts`, `src/pantallas/Avance.tsx`, `src/componentes/EnlaceR17.tsx`, `src/pantallas/ResultadoCarga.tsx`, `docs/03-api/contrato.md`, `docs/01-arquitectura/frontend.md`, `docs/capacitacion/guia_quimica.md`, `tests/spec024/`, las pruebas de `tests/spec012/` y `tests/spec020/` que nombran el botón de hoy y `e2e/humo_zip.spec.ts`.
- **Rendimiento**: un .zip por SO arma lo mismo que el de hoy más un R-18 y una rúbrica. El humo mide la duración (SC-150).

## Constitution Check

- Datos inventados en git, con códigos de 99000000 a 99999999 y correos `@example.invalid` (Principio II).
- Ninguna escritura de base desde la Mac. La spec no escribe ninguna base, y los humos corren en el clúster desechable.
- Pruebas primero, con un escenario por cada ítem de la spec y el caso que no debe pasar.
- MEMORIA.md en cada commit, en los dos repos.
- Commits solo a nombre de Jefferson, sin firmas de herramientas.

## Project Structure

```text
ABET-ULIMA-Back/
├── specs/024-entregables-por-so/
│   ├── spec.md · plan.md · tasks.md · revision-historias.md · audit.md (al cierre)
│   └── aceptacion/ (9 .feature)
├── abet_carga/{r17.py, r18.py, analisis_curso.py, r17_zip.py, rubrica.py, avance.py}
├── app/{configuracion.py, rutas/{cargas.py, resumen_curso.py, avance.py}}
├── db/datos/humo_024_inventado.sql · scripts/api_local.sh
└── tests/ (unidad, API y tests/aceptacion/pasos/)
ABET-ULIMA-Front/
├── src/{servicios/{api.ts, tipos.ts}, pantallas/{Avance.tsx, ResultadoCarga.tsx}, componentes/EnlaceR17.tsx}
├── docs/{03-api/contrato.md, 01-arquitectura/frontend.md, capacitacion/guia_quimica.md}
└── tests/spec024/ · e2e/humo_zip.spec.ts
```

## Phases

| Fase | Qué | Dónde |
| --- | --- | --- |
| 0 | Descubrimiento, auditoría y aprobación de la spec | `notas_spec024/`, `docs/024-entregables-por-so` |
| 1 | Contrato: BR de las specs vivas, textos de la spec 020, contrato del Front, registro de los `.feature` | Back y Front |
| 2 | Motor del Back: `so` en `r17`, `del_so` en el R-18, `nombre_del_zip`, `armar_zip`, rúbrica, `sos_del_curso` | Back |
| 3 | Rutas 7, 17, 19 y 22 con sus 422, la cabecera y el registro | Back |
| 4 | Front: P7, P4, `api.ts`, tipos, ayuda, guía y pruebas que cambian | Front |
| 5 | Humo `--humo-024` con Playwright y la prueba en Staging | Back, Front y Jefferson |
| 6 | Cierre: `audit.md`, Verification de las specs vivas, sección fechada en la 012, MEMORIA | Back y Front |
| 7 | Publicación: contrato del Front, Back, Front, comprobación en Production | Back, Front y Vercel |

## Restricciones y orden de publicación

1. El PR del Front con el contrato entra a `develop` antes que el del Back, porque la CI del Back lee el contrato del Front (AD-403).
2. El Back sale a Production antes que el código del Front, porque sin `so` responde como la 0.17.0 y el Front publicado sigue funcionando.
3. El código del Front ofrece los botones por SO solo cuando la ruta 17 trae `so`, así que una vuelta atrás del Back deja el botón de hoy.
4. Antes de publicar corren el humo `humo_zip.spec.ts` y el nuevo del curso de dos SO (memoria «Humo antes de publicar»).

## Estimación y fecha

Back, unas 6 h de un agente con pruebas primero; Front, unas 4 h; humo y Staging, 1,5 h; cierre y publicación, 1,5 h. Se promete la spec con su plan el 2026-12-15 y la publicación cuando pasen el humo y la prueba en Staging, sin fecha fija mientras el cupo de Vercel y la suite del Back (unos 16 min por PR) no se midan para esta versión.

## Riesgos

- Learn 4001.7 del Blackboard oficial no se probó: si no crea las carpetas con su `LEAME.txt` o rompe las tildes, la ayuda dice cómo crearlas a mano, y los nombres sin tilde quedan como plan B (crítico fila 24).
- La duración de un .zip con el R-18 dentro en Vercel no se midió. El humo la mide y, si se acerca al límite, se fija `maxDuration` antes de publicar.
- Los nombres de las carpetas y el contenido de «Rúbricas» esperan a Claudia (D-118 y D-119). Cambiarlos es un cambio de constantes.
- Otra sesión trabaja en `feat/013-plan-con-cargas` del Back en la carpeta principal. Esta spec trabaja en copias propias bajo `wt/`.
