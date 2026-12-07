# Implementation Plan: Evolución del curso y competencias por estadío

**Branch**: `feat/011-historico-y-competencias` desde `develop` | **Date**: 2026-12-07 | **Spec**: [spec.md](./spec.md)

## Summary

La ruta 23 agrega los periodos visibles de un curso y las rutas 24 y 25 agregan las mediciones por competencia y estadío. Las tres aplican el alcance de coordinación y el filtro de profesor antes de calcular. P9 y P10 presentan los nombres de docentes, las secciones en porcentaje descendente, el área del promedio y las barras de FR-011. Las dos semillas, las tablas maestras inventadas, el ensayo y la siembra en Neon mantienen el plan de demostración (J-72).

## Technical Context

- **Base.** PostgreSQL 18 en Neon con Flyway 13.9 desde `db/`. Sin migraciones ni vistas nuevas (J-74). Las consultas leen `abet.v_r17_por_pi`, `abet.carga`, `abet.seccion`, `abet.plan_medicion`, `abet.pi`, `abet.so`, `abet.periodo`, `abet.competencia`, `abet.competencia_so` y `abet.asignatura_competencia`, `acceso.docente_seccion` y `acceso.usuario_autorizado`, que `abet_app` ya lee (`crear_rol_app.sql:82-105`), en una transacción de solo lectura con aislamiento de lectura repetible. Las semillas nuevas viven en `db/datos/` y corren en seco salvo con `-v aplicar=1`.
- **Back.** Python 3.12 con FastAPI. La ruta 23 se suma a `app/rutas/resumen_curso.py` y las rutas 24 y 25 viven en un router nuevo `app/rutas/resumen_carrera.py` (propuesta), con el guardián `puede_ver_avance()`, `alcance_de()`, `periodos_visibles()` y `secciones_visibles()` de `app/permisos.py`. La consulta de competencias y su conversión viven en `abet_carga/resultados.py` junto a `resumen_del_curso()` y `en_meta()`, con las secciones de cada celda tomadas del plan de estudios, del estadío y del plan de medición, y las que no tienen carga PUBLICADA contadas como sin dato, igual que en la ruta 20 (FR-005). Las tres rutas leen las asignaciones docentes de las secciones visibles antes de aplicar el filtro y agregan cada sección una sola vez (FR-010). Cambian `scripts/generar_exports_desde_maestra.py` (`--pi` como lista) y `db/herramientas/ensayar_capacitacion.py` (manifiesto de varios PI y conciliador por PI), y nace `db/herramientas/sembrar_demostracion.py` (propuesta) con el molde de `sembrar_quimica.py`, que comprueba el rango de códigos una sola vez antes de la primera carga sobre todos los manifiestos juntos.
- **Front.** React 19 con Vite, TypeScript y Tailwind 4, con gráficos vectoriales escalables (Scalable Vector Graphics, SVG) sin dependencias nuevas como valor provisional de J-114. Cambian `src/App.tsx` (vistas `evolucion` y `competencias`, menú y fragmentos), `src/servicios/api.ts` y `src/servicios/tipos.ts` (rutas 23, 24 y 25), `src/pantallas/ResumenCurso.tsx` (exporta `Franja` y `SelectorDeCurso` y enlaza P9) y `src/pantallas/Avance.tsx` (enlace a P9), y nacen `src/pantallas/EvolucionCurso.tsx` (P9) y `src/pantallas/CompetenciasEstadio.tsx` (P10), propuestos.
- **Contrato.** La §17 de `docs/03-api/contrato.md` del Front con las rutas 23, 24 y 25, su lista cerrada de claves y un ejemplo inventado, la tabla general, `docs/specs/api-contracts.md`, `docs/specs/feature-index.md`, ADR-011 y la sección 14 de `docs/01-arquitectura/frontend.md` con P9 y P10.
- **Pruebas.** pytest-bdd 9 en el Back sobre el clúster desechable, Vitest con `simularApi` en el Front para los escenarios `@delegado_a_vitest` y Playwright en `e2e/` para los de 375 px y los humos de P9 y P10, que corren contra `scripts/api_local.sh` con las semillas y las cargas de la demostración, nunca contra el clúster compartido de localhost:5432.
- **Datos.** En los repositorios, solo datos inventados, con estudiantes del rango 99500000 a 99599999. Las tablas maestras inventadas y el oráculo viven en `tests/datos_inventados/`, los exports se escriben fuera de todo repositorio y la siembra real va en la rama `demo-011` de Neon desde el Windows de Jefferson con `en_windows.py`. La siembra excluye 5643 en 2026-1, que develop ya tiene, y `demo-011` hereda de develop los datos reales de 2026-1 que D-10 autoriza en Neon. Las cuentas inventadas de la vista previa ya los ven hoy en develop, y ninguna captura ni humo de Playwright los registra, por el preflight de la spec 008 (FR-022 de esa spec).

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | Las cifras salen de `abet.v_r17_por_pi` y se redondean en PostgreSQL, y P9 y P10 no recalculan |
| II · Privacidad por diseño y solo datos inventados | Listas cerradas con nombres de docentes solo en las rutas 23 a 25 y dentro del alcance. Se excluyen correos, datos de estudiantes y de cuenta. Las capturas y filas del tablero quedan fuera de git |
| III · Toda carga es atómica y trazable | Las cargas de la demostración pasan por `cargar()` con su constancia, su R-17 y su huella, sin INSERT directos |
| IV · Las reglas son datos versionados y lo provisional se ve | La meta y el nivel esperado salen del conjunto de reglas, P9 y P10 muestran la franja provisional y P10 rotula la unidad «mediciones» mientras D-32 siga abierta |
| V · Contrato, historias auditadas y prueba antes de desplegar | 58 candidatas auditadas, contrato de las rutas 23 a 25 antes del código y pruebas primero |
| VI · Capas y privilegio mínimo | `abet_app` no gana permisos, no nace vista ni GRANT y `app/permisos.py` sigue siendo el único dueño de la visibilidad |

## Project Structure

```text
ABET-ULIMA-Back/
  app/rutas/resumen_curso.py                 ruta 23, junto a las rutas 20 y 21
  app/rutas/resumen_carrera.py               rutas 24 y 25 (propuesta)
  abet_carga/resultados.py                   evolución por periodo y consulta de competencias
  db/datos/historico_quimica_inventado.sql   5643 en 2025-1 y 2025-2 (propuesta)
  db/datos/competencias_ambiental_inventado.sql  6511, 450002 y 5674 en 2026-2 y 450002 en 2024-2 (propuesta)
  db/herramientas/sembrar_demostracion.py    siembra de la demostración desde el Windows (propuesta)
  db/herramientas/ensayar_capacitacion.py    manifiesto de varios PI y conciliador por PI
  scripts/generar_exports_desde_maestra.py   --pi como lista
  scripts/api_local.sh                       suma las semillas y las cargas de la demostración
  tests/datos_inventados/maestras_011/       tablas maestras inventadas (propuesta)
  tests/datos_inventados/oraculo_011.md      cifras escritas a mano (propuesta)
  tests/aceptacion/pasos/                    pasos de los cinco .feature
  specs/011-historico-y-competencias/        spec, revisión, plan, tareas y .feature
ABET-ULIMA-Front/
  src/pantallas/EvolucionCurso.tsx           P9 (propuesta)
  src/pantallas/CompetenciasEstadio.tsx      P10 (propuesta)
  src/servicios/api.ts y tipos.ts            rutas 23, 24 y 25
  tests/spec011/                             Vitest de las dos pantallas
  e2e/humo_evolucion.spec.ts y humo_competencias.spec.ts
  docs/03-api/contrato.md y docs/00-vision/adr/ADR-011-evolucion-y-competencias.md
```

## Phases

0. **Descubrimiento.** Candidatas, auditoría, spec y cinco `.feature`, y aprobación de Jefferson.
1. **Contrato.** BR-RESULTADOS-16 a BR-RESULTADOS-19 en la spec viva `resultados`, con el cambio fechado de BR-RESULTADOS-10, la §17 del contrato del Front, ADR-011 y la sección 14 de `frontend.md`.
2. **Base y datos.** Las dos semillas, las tablas maestras inventadas, el oráculo, el generador con varios PI, el ensayo con varios PI, la siembra de la demostración y `api_local.sh` con los datos de la demostración, con pytest-bdd primero.
3. **Back.** Rutas 23, 24 y 25, con alcance y filtro de profesor, las listas cerradas, el promedio por sección en la ruta 24 y el orden de AD-109 en las secciones. T030 a T032 prueban primero los escenarios.
4. **Front.** P9 y P10 con selector de profesor, tablas por sección y profesor, color relativo al rango visible y gráficos de área y barras. J-114 propone SVG. T040 a T045 cubren los escenarios de Vitest y Playwright, incluidos el uso a 375 px y la navegación con teclado.
5. **Pruebas y humo.** Suites del Back y del Front, `preflight.sh`, la matriz de cumplimiento y los humos con Playwright en el clúster desechable y en la vista previa de la demostración.
6. **Auditoría.** `audit.md`, la Verification fechada de la spec viva `resultados`, `MEMORIA.md` y `CHANGELOG.md`.
7. **Despliegue.** Solo código, porque no hay migraciones. La rama `demo-011` de Neon se crea desde develop y se siembra desde el Windows con el permiso de Jefferson, sin 5643 en 2026-1, la vista previa de la rama de git de la demostración apunta a ella y la fusión en `develop` lleva P9 y P10 a la vista previa de develop, donde se ven con los datos que develop tenga.

## Estimación y fecha

Las estimaciones de T003 a T054 en `tasks.md` suman 74,5 h con T010. J-77 sitúa el trabajo de implementación después de la spec 010 y fuera de la ventana congelada de la capacitación.

## Riesgos

- D-59 queda para la validación de P9 con Claudia León. La enmienda de D-57 ya incluye el filtro de profesor en P9.
- Si D-32 fija otro método para una competencia medida por varios PI, cambian la consulta de US-102 y sus escenarios, no las pantallas.
- Si D-38 da un nivel esperado por estadío, cambian el conjunto de reglas y las celdas de P10.
- Las ficciones del catálogo (IND-2026 en 2025 y AMB-2026 en 2024-2) ocupan el par carrera y periodo que después necesita el catálogo real cuando lleguen los R-17 antiguos (H34), así que viven solo en la rama de la demostración y en el clúster desechable (J-75).
- La rama `demo-011` hereda de develop los datos reales de 2026-1 (D-10) y las cargas de 2026-2 que develop tenga. La siembra excluye 5643 en 2026-1, así que la fila de 2026-1 de P9 muestra lo que develop tenga y su oráculo vale solo en el clúster desechable. Si develop tiene cargas de 450002, 6511 o 5674 en 2026-2, la siembra las informa y omite el ensayo de esa asignatura, y SC-003 no compara sus celdas. El conteo de secciones sin dato de 2026-2 depende además de las secciones que develop tenga, porque `varias_secciones_2026_2_inventado.sql` no entra en Neon, así que SC-003 no lo compara.
- Los datos reales de 2026-1 que hereda `demo-011` ya los ven hoy en develop las cuentas inventadas de la vista previa. El humo contra la vista previa de la demostración no afirma la fila de 2026-1 ni guarda capturas, y el preflight de la spec 008 impide versionar capturas y resultados de Playwright.
- Si la construcción se cruza con la ventana de registro del 30-11 al 12-12, la vista previa de develop está congelada (J-56 de la spec 008), así que P9 y P10 se prueban en local y en la vista previa de la demostración.
