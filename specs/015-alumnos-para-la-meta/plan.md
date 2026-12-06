# Implementation Plan: Cuántos alumnos le faltaron a la sección para la meta

**Branch**: `docs/015-alumnos-para-la-meta` del Back, con la implementación en `feat/015-alumnos-para-la-meta` del Back y del Front desde `develop` (Back 1ab65c5) después de la aprobación | **Date**: 2026-12-05 | **Spec**: [spec.md](./spec.md)

## Summary

El Back suma una función pura que da los alumnos que pide la meta con la regla del R-17, tres claves enteras por indicador en las rutas 12 y 13 y dos conteos de filas rechazadas en la cabecera de la ruta 13, sin migraciones ni cambios de la vista. El Front sube «Cómo va su sección» antes de los rechazos en P4, la separa de la ruta 14 y la abre con una leyenda, un aviso y una tarjeta por PI con su frase y su dibujo de un cuadrito por alumno, y suma la misma frase en P6.

## Technical Context

- **Back.** Python 3.12, FastAPI, psycopg 3 y pytest-bdd. Cambian `abet_carga/resultados.py` (función nueva), `app/rutas/resultados.py` (`_indicador()` e `indicadores_de_la_carga()`, con una consulta de conteo sobre `abet.rechazo_fila` en la misma instantánea) y los pasos de `tests/aceptacion/pasos/`. La vista `abet.v_r17_por_pi` y el R-17 no cambian.
- **Front.** React 19, Vite 8, Tailwind 4 con los tokens de ADR-013, Vitest 5 y Playwright 1.64.1. Cambian `src/pantallas/ResultadoCarga.tsx`, `src/componentes/ComoVaSuSeccion.tsx`, `src/pantallas/MisLogros.tsx`, `src/servicios/tipos.ts` y una función pura de `src/servicios/`, y nacen el componente de la tarjeta con su dibujo, `tests/spec015/` y `e2e/meta_de_la_seccion.spec.ts`. `e2e/api_simulada.ts` suma las claves nuevas.
- **Pruebas.** 13 escenarios en pytest-bdd, entre ellos la comparación con `ROUND(numeric, 1)` de PostgreSQL en la base desechable de la suite, 26 en Vitest y 2 en Playwright.
- **Datos.** Solo los exports de `tests/datos_inventados/`, los conjuntos de prueba R-PRUEBA-APROBADO y R-PRUEBA-SEMAFORO, un conjunto nuevo R-PRUEBA-SIN-META para los pasos y la API simulada del Front.
- **Skills.** `ui-con-nombre` y `ui-ux-pro-max` fijan primero el MASTER.md del Front desde ADR-013, `impeccable` revisa la jerarquía de la tarjeta y `superpowers:test-driven-development` guía cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | Las cifras salen de `abet.v_r17_por_pi` y de `abet.rechazo_fila` con la regla del R-17, y el Front no compara ni redondea |
| II · Privacidad por diseño y solo datos inventados | Las claves nuevas son enteros, sin fila, código, nombre ni correo, y los escenarios usan cuentas `@example.invalid` |
| III · Toda carga es atómica y trazable | No cambia ninguna carga, y el aviso remite a «Rechazos» de la misma carga |
| IV · Las reglas son datos versionados y lo provisional se ve | La meta y el nivel salen del conjunto de reglas, la franja provisional sigue antes de las tarjetas y J-95 a J-100 quedan con su valor provisional |
| V · Contrato, historias auditadas y prueba antes de desplegar | 18 candidatas auditadas por tres lentes y el crítico, el contrato antes del código y pruebas que se ven fallar antes del cambio |
| VI · Capas y privilegio mínimo | `abet_app` ya lee `abet.rechazo_fila`, no hay dependencias nuevas y el dibujo es HTML sin biblioteca (J-24) |

## Project Structure

```text
ABET-ULIMA-Back/specs/015-alumnos-para-la-meta/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/alumnos_para_la_meta.feature  respuesta_de_la_meta.feature
  aceptacion/alumnos_que_no_cuentan.feature  meta_en_mis_logros.feature
ABET-ULIMA-Back/
  abet_carga/resultados.py  app/rutas/resultados.py
  tests/test_resultados.py  tests/aceptacion/pasos/test_*_feature.py
  specs/features/resultados/resultados.spec.md  specs/features/mejora/mejora.spec.md
ABET-ULIMA-Front/
  design-system/abet-ulima/MASTER.md            (nuevo, desde ADR-013)
  src/pantallas/ResultadoCarga.tsx  MisLogros.tsx
  src/componentes/ComoVaSuSeccion.tsx  src/componentes/<tarjeta de la meta>.tsx (nuevo)
  src/servicios/tipos.ts  src/servicios/<frase de la meta>.ts (nuevo o en ayudas.ts)
  tests/spec015/  e2e/meta_de_la_seccion.spec.ts  e2e/api_simulada.ts
  docs/03-api/contrato.md  docs/00-vision/adr/ADR-008-logros-por-pi-en-el-sistema.md
```

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Conversación con Jefferson, boceto, candidatas, auditoría, spec y `.feature` | T001 a T003 |
| 1 · Contrato | Registro de los `.feature`, reglas de las specs vivas, contrato y ADR-008 del Front, y MASTER.md | T010 a T014 |
| 2 · Base | No aplica, la spec no cambia la base ni la vista | |
| 3 · Back | Pruebas primero y después la función, las claves, los conteos y los pasos | T020 a T027 |
| 4 · Front | Pruebas primero y después la frase, el orden de P4, la tarjeta, el aviso, el dibujo y P6 | T030 a T039 |
| 5 · Pruebas | Suites, R-17 sin cambios, matriz, capturas y humo | T040 a T045 |
| 6 · Auditoría | `audit.md` con historia, escenario, prueba y resultado | T050 |
| 7 · Despliegue | PR en borrador y fusión según la congelación de `develop` | T070 y T071 |

## Estimación y fecha

Unas 23 horas de trabajo de agente en total, sumadas en `tasks.md`. La construcción cabe en una o dos sesiones después de la aprobación, y la fusión espera al 12-12-2026 o al permiso expreso de Jefferson. No se promete la aprobación, que es de Jefferson.

## Riesgos

- **Congelación.** `develop` sigue congelada hasta el 12-12-2026 (J-56 y J-81) mientras los profesores de Química registran sus cargas reales. Las rutas 12 y 13 cambian para ellos al fusionar, así que la fusión se pide diciendo qué ven de nuevo.
- **Ramas abiertas.** La 011 reserva BR-RESULTADOS-16 a BR-RESULTADOS-19 y la sección 17 del contrato, y la 012 y la 013 cambian `test_lectura_gherkin_es.py`. El rebase suma los registros sin choque de números.
- **Redondeo.** La comparación con PostgreSQL de US-124 es la única que distingue `Decimal` de `float` en las metas con decimales. Si falla, manda la vista.
- **Ruta 14.** Separar «Cómo va su sección» de la ruta 14 toca el efecto que hoy pide las dos rutas en P4, así que las pruebas de la spec 005 sobre la declaración corren antes y después del cambio.
- **R-17 con otro nivel esperado.** M24 a M26 del R-17 suman fijos los niveles 3 y 4 aunque el nivel esperado sea otro, y la tarjeta sigue a `en_meta`. La diferencia ya existe en P6 y esta spec no la cambia.
