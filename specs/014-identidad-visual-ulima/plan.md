# Implementation Plan: Identidad visual de la Universidad de Lima en el Front

**Branch**: `docs/014-identidad-visual-ulima` del Back, con la implementación en `feat/014-identidad-visual-ulima` del Front desde `develop` (b0fa302) después de la aprobación | **Date**: 2026-12-05 | **Spec**: [spec.md](./spec.md)

## Summary

El Front cambia los valores de sus tokens por los de la Universidad de Lima, suma el token `marca` y el logo oficial saneado, pone el encabezado blanco de ancho completo con la franja naranja como borde de la página, cambia la forma de los botones, los campos, los mensajes y las cabeceras de tabla, y conserva los colores de los datos. Ningún texto, ruta ni flujo cambia, y el Back solo recibe la spec y el registro de sus escenarios en la prueba de lectura de Gherkin.

## Technical Context

- **Front.** React 19, Vite 8, Tailwind 4 con tokens literales en `@theme`, Vitest 5 con jsdom y Playwright 1.64.1. Cambian `src/index.css`, `src/componentes/estilos.ts`, `Titulo.tsx`, `Mensaje.tsx`, `Espera.tsx`, `ComoVaSuSeccion.tsx`, `TablaRechazos.tsx`, `src/App.tsx`, `src/pantallas/ResultadoCarga.tsx`, `MisLogros.tsx` y `ResumenCurso.tsx`, y nace `public/logo-ulima.svg`. `src/pantallas/Avance.tsx` no cambia.
- **Pruebas.** `tests/spec014/` en Vitest para los 14 escenarios delegados, `e2e/identidad_ulima.spec.ts` en Playwright para los 7 del navegador, más los cambios de `tests/spec008/sistema_visual.test.tsx` (pares nuevos), `e2e/visual.spec.ts` (comentario de la franja) y `e2e/humo_resumen.spec.ts` (bandera `i`).
- **Back.** Solo documentación y `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, que registra los tres `.feature` y acepta historias de tres dígitos, como la rama de la spec 013.
- **Datos.** Solo los de `e2e/api_simulada.ts` y de las pruebas de Vitest, inventados.
- **Skills.** `frontend-design` y `impeccable` para la dirección y la revisión de jerarquía, `emil-design-eng` para los estados de pulsado y de puntero sin animaciones nuevas, y las guías de UI UX Pro Max como lista de control, sin instalar nada.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | El cambio es solo visual y el Front no calcula datos nuevos |
| II · Privacidad por diseño y solo datos inventados | Las capturas y las pruebas usan cuentas `@example.invalid`, y la guardia de correos ignora mayúsculas |
| III · Toda carga es atómica y trazable | No cambia ninguna carga |
| IV · Las reglas son datos versionados y lo provisional se ve | D-71 y J-88 a J-94 quedan con su valor provisional en la spec |
| V · Contrato, historias auditadas y prueba antes de desplegar | 19 candidatas auditadas por tres lentes y el crítico, la revisión de `impeccable`, y pruebas que se ven fallar antes del cambio |
| VI · Capas y privilegio mínimo | El logo se sirve del mismo origen, sin código ni referencias, y no hay dependencias nuevas |

## Project Structure

```text
ABET-ULIMA-Back/specs/014-identidad-visual-ulima/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/identidad_visual.feature  encabezado_ulima.feature  pantallas_ulima.feature
ABET-ULIMA-Front/
  public/logo-ulima.svg                         (nuevo)
  src/index.css  src/App.tsx  src/componentes/*.tsx  src/componentes/estilos.ts
  src/pantallas/ResultadoCarga.tsx  MisLogros.tsx  ResumenCurso.tsx
  tests/spec014/identidad_visual.test.tsx       (nuevo)
  e2e/identidad_ulima.spec.ts                   (nuevo)
  docs/adr/ADR-013-identidad-visual-ulima.md     (nuevo, propuesto)
```

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Boceto, candidatas, auditoría, revisión de `impeccable`, spec y `.feature` | T001 a T003 |
| 1 · Contrato | Registro de los `.feature` en el Back, cambio fechado de la spec 008 y ADR-013 | T010 a T012 |
| 2 · Base | No aplica, la spec no toca la base | |
| 3 · Back | No aplica, la spec no toca el código del Back | |
| 4 · Front | Pruebas primero y después tokens, logo, encabezado, controles, mensajes, tablas y gráficos | T020 a T032 |
| 5 · Pruebas | Build, Vitest, Playwright, matriz y capturas | T040 a T044 y T060 a T062 |
| 6 · Auditoría | `audit.md` con historia, escenario, prueba y resultado | T050 |
| 7 · Despliegue | PR en borrador, sin fusionar antes del 12-12-2026 | T070 y T071 |

## Estimación y fecha

Unas 14 horas de trabajo de agente en total, sumadas en `tasks.md`. La implementación cabe en una sesión después de la aprobación, y la fusión espera al 12-12-2026 y al orden de J-94. No se promete la aprobación, que es de Jefferson.

## Riesgos

- **Rama 012.** Cambia `Avance.tsx` y usa `botonSecundario`. Si entra antes, P7 toma el estilo nuevo sin conflicto y su captura se rehace.
- **Rama 013.** Cambia la misma línea de `test_lectura_gherkin_es.py` que acepta historias de tres dígitos, con el mismo valor, y suma su propio registro. El rebase lo resuelve sumando los dos registros.
- **Letra.** Las capturas de la Mac no muestran Bahnschrift, que es lo que ve un profesor con Windows (SC-004).
- **Marca.** El logo entra al historial del repositorio público al empujar la rama, así que el push espera el permiso de Jefferson y D-71.
