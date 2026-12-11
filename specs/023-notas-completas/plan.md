# Implementation Plan: Notas completas, la celda de PI vacía rechaza la fila

**Branch**: `docs/023-notas-completas` del Back, con la implementación en `feat/023-notas-completas` del Back y del Front desde `develop` (Back 593d7f7, Front bd8457c) después de la aprobación | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

## Summary

La regla 3 (TRATO_SIN_EVIDENCIA) gana el valor NO_SE_ADMITE. La carga lee la regla del conjunto que fija para la sección y la pasa a la validación, que con ese valor rechaza la fila de una celda de PI vacía con el motivo NIVEL_VACIO. La migración V1_20 amplía las dos listas cerradas, la vista suma la rama del valor nuevo, la constancia trae su mensaje y la ruta 13 cuenta esas filas en el aviso de alumnos que faltan. El Front suma el consejo del motivo y cambia la línea de «Antes de subir». Un guion de `db/datos/` fija el valor en los dos R-2026-BORRADOR de Neon, que siguen en BORRADOR.

## Technical Context

- **Back.** Python 3.12, FastAPI, psycopg 3 y pytest-bdd. Cambian `abet_carga/modelos.py` (`Motivo.NIVEL_VACIO` y el campo de `ContextoSeccion`), `abet_carga/carga.py` (`_seccion()`), `abet_carga/validacion.py` (`_nivel` y el paso 4 del docstring), `abet_carga/constancia.py` (`_DE_FILA`), `app/rutas/resultados.py` (`_RECHAZOS`), `tests/cargas_de_prueba.py` (el trato como parámetro de `conjunto_aprobado()`) y los pasos de `tests/aceptacion/pasos/`.
- **Base.** PostgreSQL 18 con Flyway 13.9. Nacen `db/migration/V1_20__notas_completas.sql` y `db/datos/regla_3_notas_completas.sql`, y cambian `db/migration/R__vista_r17_por_pi.sql` y `db/pruebas/pruebas.sql`. Las pruebas corren en el PostgreSQL desechable de la suite o en `db/pruebas/cluster_desechable.sh`, nunca en el clúster compartido de `localhost:5432`.
- **Front.** React 19, Vite 8, Vitest 5 y Playwright 1.64.1. Cambian `src/servicios/ayudas.ts` (`QUE_CORREGIR_FILA` y `LINEAS_FIJAS_ANTES_DE_SUBIR`), `e2e/api_simulada.ts`, las pruebas que copian el texto viejo, `docs/03-api/contrato.md`, `docs/01-arquitectura/frontend.md` y el comentario de `src/servicios/tipos.ts:258`, y nacen `tests/spec023/` y `e2e/humo_notas_completas.spec.ts`.
- **Pruebas.** 22 escenarios en pytest-bdd y 5 en Vitest, más los casos de restricción de `pruebas.sql` y el humo de Playwright en la vista previa.
- **Datos.** Solo `tests/datos_inventados/sintetico_20262_450002_410.xlsx` y sus copias, y los conjuntos de prueba R-PRUEBA-NOTAS-COMPLETAS y R-PRUEBA-TRATO, que existen solo en la base de prueba, en AMB y en IND.
- **Skills.** `ui-con-nombre` y `ui-ux-pro-max` con el MASTER.md del Front para los tres textos nuevos, el registro de `specs/020-textos-sin-ia/textos.md` y `superpowers:test-driven-development` en cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | La regla sale de `abet.parametro_valor` del conjunto de la carga, y el porcentaje según la regla sale de la vista |
| II · Privacidad por diseño y solo datos inventados | El rechazo nuevo no guarda el código ni el valor leído, y los escenarios usan cuentas `@example.invalid` y códigos de 99000000 a 99999999 |
| III · Toda carga es atómica y trazable | El rechazo por fila deja una fila en `abet.rechazo_fila` con su PI, y una carga sin filas aceptadas sigue sin publicar |
| IV · Las reglas son datos versionados y lo provisional se ve | El valor vive en el conjunto versionado y el R-17 sigue PROVISIONAL mientras el conjunto esté en BORRADOR |
| V · Contrato, historias auditadas y prueba antes de desplegar | 32 candidatas auditadas por tres lentes y el crítico, el contrato del Front antes del Back y pruebas que se ven fallar antes del cambio |
| VI · Capas y privilegio mínimo | `abet_app` ya lee `abet.parametro_valor`; el guion lo corre el dueño de la base desde el Windows |

## Project Structure

```text
ABET-ULIMA-Back/specs/023-notas-completas/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/casilla_vacia.feature  sin_la_regla.feature
  aceptacion/consejo_y_antes_de_subir.feature  regla_y_base.feature
ABET-ULIMA-Back/
  abet_carga/modelos.py  carga.py  validacion.py  constancia.py
  app/rutas/resultados.py
  db/migration/V1_20__notas_completas.sql (nueva)  db/migration/R__vista_r17_por_pi.sql
  db/datos/regla_3_notas_completas.sql (nuevo)  db/pruebas/pruebas.sql
  tests/cargas_de_prueba.py  tests/test_validacion.py  tests/test_carga.py  tests/test_constancia.py
  tests/test_api_indicadores.py  tests/aceptacion/pasos/
  specs/features/carga-export/carga-export.spec.md  specs/features/r17/r17.spec.md  specs/features/mejora/mejora.spec.md
  specs/020-textos-sin-ia/textos.md  specs/020-textos-sin-ia/aceptacion/nivel_en_p3_y_constancia.feature
  specs/007-experiencia-por-cuenta/aceptacion/antes_de_subir.feature
ABET-ULIMA-Front/
  src/servicios/ayudas.ts  e2e/api_simulada.ts  e2e/humo_notas_completas.spec.ts (nuevo)
  tests/spec023/ (nuevo)  tests/pantallas/SubirExport.test.tsx  tests/servicios/ayudas.test.ts
  tests/spec013/  tests/spec020/nivel_y_siglas.test.tsx
  docs/03-api/contrato.md  docs/01-arquitectura/frontend.md
```

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Contexto, candidatas, tres lentes, crítica, spec y `.feature` | T390 a T392 |
| 1 · Contrato | Reglas de las specs vivas, contrato del Front, registro de los `.feature`, textos y MASTER.md | T400 a T404 |
| 2 · Base | V1_20, la rama de la vista, los casos de `pruebas.sql` y el guion de `db/datos/` | T410 a T413 |
| 3 · Back | Pruebas primero, pasos, cableado de la regla, motivo, mensaje, conteo y regresión | T420 a T427 |
| 4 · Front | Pruebas primero, consejo, línea de «Antes de subir» y API simulada | T430 a T433 |
| 5 · Pruebas | Suites, R-17 sin cambios, matriz y la puerta de Flyway | T440 a T443 |
| 6 · Auditoría | `audit.md` con historia, escenario, prueba y resultado | T450 |
| 7 · Despliegue | PR del Front y del Back, V1_20 y guion en cada rama de Neon desde el Windows, humo e informe | T460 a T466 |

## Restricciones y orden de publicación

- **V1_19 antes de V1_20.** `db/flyway.toml` fija `outOfOrder = false`. Una base nueva de la CI migra V1_18 y V1_20 sin queja, pero una rama de Neon ya en V1_20 no admite después V1_19. El PR del Back de esta spec entra a `develop` después de que `V1_19__analisis_del_curso.sql` de la spec 022 esté en `develop`, y la migración de cada rama de Neon empieza por comprobar que `flyway_schema_history` trae la versión 1.19 con éxito (T461). Si la 022 se retrasa, la 023 no renumera su migración sin acuerdo con esa sesión.
- **Front antes que Back.** El PR del Front con el contrato y las pruebas de Vitest entra primero, y la rama del Back se llama igual que la del Front, porque la CI del Back clona la rama del Front del mismo nombre (AD-370).
- **Escrituras de base desde el Windows.** Toda migración, el guion de `db/datos/` y su comprobación en Neon corren desde el Windows de la casa de Jefferson con `en_windows.py`, en seco primero.
- **Congelamiento J-56.** `develop` sigue congelada hasta el 2026-12-12. Con la autorización global no se pregunta, pero el informe del PR dice que, desde el guion en la rama develop de Neon, Química rechaza la celda vacía en la vista previa (J-180).
- **Choques con la 022.** La 023 no toca `db/pruebas/correr_pruebas.sh`, `controles_neon.sql` ni `crear_rol_app.sql`, ni las partes de `docs/03-api/contrato.md` que cambia la rama `feat/022-r18-oficial`. Su cambio del contrato va donde viven BR-CARGA-15 y la tabla de motivos, y si suma una nota al comienzo la pone como nota aparte.
- **PR #103 del Front.** La 023 no toca sus archivos.

## Estimación y fecha

Unas 26,6 horas de trabajo de agente pendientes, sumadas en `tasks.md`. La construcción del Back y del Front cabe en una o dos sesiones después de la aprobación. La publicación en Neon depende de que V1_19 llegue a cada rama, así que no tiene fecha propia y va con la 0.12.0 de la spec 022 o después. La aprobación es la fusión del PR de esta spec con la autorización global de Jefferson.

## Riesgos

- **Conducta de Flyway.** Que una base en V1_20 rechace después V1_19 sale del manual y no de una corrida. T443 lo comprueba en un clúster desechable antes de migrar Neon.
- **Química en la vista previa.** Con el guion aplicado en la rama develop, un export de 5643 con celdas vacías pierde esas filas. El informe del PR y el de cierre lo dicen.
- **Pasos compartidos.** El paso de la base admite hoy hasta V1_15 en `conftest.py` y la ampliación a V1_20 toca a todas las specs que lo usan. La regresión de T426 corre los escenarios de las siete specs antes y después.
- **Textos.** Los tres textos son propuesta (J-179). Si cambian, cambian también `textos.md`, las pruebas y los escenarios de US-290 a US-292.
- **Cargas ya publicadas.** Hoy ninguna base tiene una medición SIN_EVIDENCIA. Si alguna aparece antes del guion, la vista la lee con el porcentaje sobre el total (AD-365).
