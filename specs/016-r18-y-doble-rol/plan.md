# Implementation Plan: R-18 propuesto por curso y la coordinación que dicta, con las cuentas reales de Ambiental

**Branch**: `docs/016-r18-y-doble-rol` del Back, nacida de `develop`, con la implementación en `feat/016-r18-y-doble-rol` del Back y del Front desde `develop` después de la aprobación | **Date**: 2026-12-07 | **Spec**: [spec.md](./spec.md)

## Summary

El Back suma la ruta 22, que entrega el R-18 propuesto de un curso como un libro de cinco hojas armado sobre una función interna nueva de `abet_carga/resultados.py`, y la J-51 ligera en `app/permisos.py`, que deja a una cuenta COORDINADOR subir y declarar en la sección que dicta dentro de su alcance. El R-17 de esa sección lleva su nombre en D10, la ruta 4 dice dónde puede subir cada cuenta y Q20 acepta a la coordinación que dicta. Las herramientas de la base suman el alcance de una carrera, el plan en la rama principal, la clave de una cuenta real con un pedido explícito, la baja de la cuenta de prueba y el control Q22. El Front suma el botón del R-18 en P8, «Subir export» según `puede_subir` en P2 y un humo de solo lectura con la cuenta del Director. No hay migraciones.

## Technical Context

- **Back.** Python 3.12, FastAPI, psycopg 3, openpyxl 3.1.5 con Pillow y pytest-bdd 9. Cambian `app/rutas/resumen_curso.py` (ruta 22), `abet_carga/resultados.py` (`cifras_del_curso()`), `app/permisos.py` (`_ALCANCE` con `docente_alcanza`), `app/rutas/secciones.py` (`puede_subir`), `app/rutas/mejora.py` (docstring y `puede_editar`), `abet_carga/r17.py` (`_PROFESORES` y el escritor de celdas que pasa a un módulo común) y `abet_carga/__main__.py`. Nace `abet_carga/r18.py`.
- **Base.** Sin migraciones. Cambian `db/herramientas/registrar_coordinacion.py`, `db/herramientas/asignar_claves.py` y su SQL, `db/herramientas/cargar_programacion.sql` y `.py`, `db/datos/plan_ambiental_2026_2.sql`, `db/datos/retirar_demo_2026_2.sql` y `db/plataforma/neon/controles_neon.sql` (Q20 y Q22). Nace la herramienta de la baja de la cuenta de prueba. Toda corrida en Neon va desde el Windows con `ssh windows-worker` y `en_windows.py`, en seco antes de aplicar y con un respaldo previo con `respaldar_neon.sh`.
- **Front.** React 19, Vite 8, Tailwind 4 con los tokens de ADR-013, Vitest y Playwright. Cambian `src/pantallas/ResumenCurso.tsx`, `src/pantallas/MisSecciones.tsx`, `src/servicios/api.ts` y `src/servicios/tipos.ts`, y nacen `tests/spec016/` y `e2e/humo_r18.spec.ts`. `e2e/api_simulada.ts` suma la ruta 22 y el campo `puede_subir`.
- **Pruebas.** 56 escenarios en pytest-bdd, entre ellos los de las herramientas sobre la base desechable de la suite, 7 en Vitest y 3 en Playwright, dos de estos en la corrida manual de US-141.
- **Datos.** Solo datos inventados en git. Nace `tests/datos_inventados/sintetico_20262_450004_410.xlsx` con `scripts/generar_exports_inventados.py`. El correo, el nombre y la clave del Director y de los profesores viven en el `.env` de la Mac y en CSV fuera de todo repositorio.
- **Skills.** `ui-con-nombre` y `ui-ux-pro-max` revisan antes el MASTER.md del Front para el botón de P8 y el de P2, y `superpowers:test-driven-development` guía cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | Las cifras del R-18 salen de `abet.v_r17_por_pi` por `cifras_del_curso()`, la misma función de la ruta 20, y las acciones de la declaración vigente de la base |
| II · Privacidad por diseño y solo datos inventados | El R-18 no lleva códigos, correos ni nombres de profesores, la línea de registro no lleva correos y los escenarios usan cuentas `@example.invalid` y `@ejemplo.test` |
| III · Toda carga es atómica y trazable | La subida del Director usa la ruta 5 de siempre, y la Constancia del R-18 dice la carga de cada cifra |
| IV · Las reglas son datos versionados y lo provisional se ve | El R-18 lleva la marca de propuesta en cada hoja y en su nombre, y la columna Provisional sigue al conjunto de reglas |
| V · Contrato, historias auditadas y prueba antes de desplegar | 18 candidatas auditadas por tres lentes y el crítico, la sección 19 del contrato antes del código y pruebas que se ven fallar antes del cambio |
| VI · Capas y privilegio mínimo | La J-51 ligera no amplía la lectura ni el reemplazo, `abet_app` sigue sin escribir `acceso` y las herramientas corren con el dueño de la base desde el Windows |

## Project Structure

```text
ABET-ULIMA-Back/specs/016-r18-y-doble-rol/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/r18_descarga.feature  r18_hojas.feature  r18_en_p8.feature
  aceptacion/coordinacion_que_dicta.feature  subir_desde_p2.feature
  aceptacion/puesta_en_marcha_ambiental.feature  humo_con_la_cuenta_del_director.feature
ABET-ULIMA-Back/
  app/rutas/resumen_curso.py  app/rutas/secciones.py  app/rutas/mejora.py  app/permisos.py
  abet_carga/resultados.py  abet_carga/r17.py  abet_carga/r18.py (nuevo)  abet_carga/celdas.py (nuevo, propuesta)
  abet_carga/__main__.py
  db/herramientas/registrar_coordinacion.py  asignar_claves.py  asignar_claves.sql
  db/herramientas/cargar_programacion.py  cargar_programacion.sql  baja_coordinacion_de_prueba.py (nuevo)
  db/datos/plan_ambiental_2026_2.sql  retirar_demo_2026_2.sql  db/plataforma/neon/controles_neon.sql
  tests/test_api_resumen_curso.py  tests/test_permisos.py  tests/rutas_registradas.py  tests/test_rutas_protegidas.py
  tests/aceptacion/pasos/test_*_feature.py  tests/datos_inventados/sintetico_20262_450004_410.xlsx (nuevo)
  specs/features/r18/r18.spec.md (nuevo)  specs/features/acceso/acceso.spec.md
  specs/features/r17/r17.spec.md  specs/features/mejora/mejora.spec.md
  specs/features/resultados/resultados.spec.md  specs/features/periodo/periodo.spec.md
ABET-ULIMA-Front/
  src/pantallas/ResumenCurso.tsx  src/pantallas/MisSecciones.tsx
  src/servicios/api.ts  src/servicios/tipos.ts
  tests/spec016/  e2e/humo_r18.spec.ts (nuevo)  e2e/api_simulada.ts
  docs/03-api/contrato.md  docs/specs/api-contracts.md  design-system/abet-ulima/MASTER.md
```

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Pedido y respuestas de Jefferson, cinco mapas, candidatas, auditoría, spec y `.feature` | T001 a T003 |
| 1 · Contrato | Registro de los `.feature`, reglas de las specs vivas, contrato del Front y MASTER.md | T010 a T015 |
| 2 · Base | Pruebas primero y después las herramientas, Q20, Q22 y el export inventado de 450004 | T020 a T027 |
| 3 · Back | Pruebas primero y después `cifras_del_curso()`, la ruta 22, el libro, la J-51 ligera, `puede_subir` y D10 | T030 a T039 |
| 4 · Front | Pruebas primero y después el botón de P8, P2 con `puede_subir`, los textos de P4 y el humo | T040 a T046 |
| 5 · Pruebas | Suites, R-17 y ruta 20 sin cambios, matriz y capturas | T050 a T054 |
| 6 · Auditoría | `audit.md` con historia, escenario, prueba y resultado | T060 |
| 7 · Despliegue | PR, fusión, publicación y puesta en marcha de la rama principal desde el Windows | T070 a T087 |

## Estimación y fecha

Unas 44 horas de trabajo en total, sumadas en `tasks.md`, más el tiempo de Jefferson en las decisiones, en las claves y en la confirmación de los PI. La construcción cabe en tres o cuatro sesiones después de la aprobación. La puesta en marcha de la rama principal depende de J-101, de D-76 y de que el Director y los profesores reciban su clave. No se promete la aprobación, que es de Jefferson.

## Riesgos

- **Ingreso de las cuentas reales.** El pedido depende de J-101. Con el valor provisional, Jefferson conoce la clave temporal de cada persona y nadie puede cambiarla, porque no existe una ruta para eso.
- **J-51 ligera.** Un error en `_ALCANCE` ampliaría la lectura de toda cuenta COORDINADOR. Las pruebas de `tests/test_permisos.py` que fijan la lectura y el reemplazo corren antes y después del cambio.
- **Reemplazo por la coordinación.** Con la cuenta real del Director, el reemplazo de un export ajeno dentro del alcance ya existe (D-11) y J-111 lo deja a Jefferson.
- **Curso compartido.** Un curso con cargas de dos carreras daría un 409. T081 corre Q18 de solo lectura en la rama principal antes de construir.
- **PI provisionales.** El plan de los cuatro cursos nuevos está en la rama principal desde el 2026-12-07 con los PI de D-66, por el control total de Jefferson (D-76). Si un PI cambia después de la primera carga del curso, el guion del plan se niega, así que la corrección llega antes de que el profesor suba su export.
- **Cuenta del Director.** Si su correo ya existe como PROFESOR, `registrar_coordinacion.py` lo rechaza, y C-79 vuelve con un cambio único revisado (J-104).
- **Escenarios vigentes.** La J-51 ligera reescribe escenarios de las specs 006 y 008. Sus pasos de `tests/aceptacion/pasos/` cambian en la misma tarea que la regla.
