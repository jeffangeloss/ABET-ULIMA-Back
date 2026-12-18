# Implementation Plan: Tablero por rol

**Branch**: `docs/026-tablero-por-rol` (spec) y `feat/026-tablero-por-rol` (Back y Front, con el mismo nombre) · **Date**: 2026-12-17 · **Spec**: [spec.md](./spec.md)

## Summary

P8, P9 y P10 dejan de replicar el `.pbix` de Stefanny y arman sus piezas según la cuenta, con el aspecto de hoy. El profesor entra al tablero con sus secciones de todos sus periodos y sin nombres de otros profesores. La coordinación del curso compara a sus profesores, salvo cuando el curso tiene uno solo, y entonces lo ve por sección. La coordinación de la carrera compara cursos, SO con sus PI y, en P10, competencias por nivel del curso en el plan. Cada pantalla dice cada cifra una sola vez, con títulos que dan la conclusión, una leyenda del estado y el globo con la descripción oficial de cada SO y PI. El Back abre la ruta 28 al profesor con un guardián propio, vacía `profesores` para él, suma `indicadores[]` y cambia el tope de filas por uno de 4,0 MB, sin migración.

## Technical Context

- **Back**: Python 3.12, FastAPI, psycopg 3, pytest y pytest-bdd, con el clúster desechable de PostgreSQL de las pruebas. No toca la base.
- **Front**: React 19 con Vite y TypeScript, Tailwind v4, Vitest y Playwright. Solo `react` y `react-dom` como dependencias (`package.json:12-15`), y los gráficos en SVG propio (J-24 y J-114).
- **Archivos del Back**: `app/permisos.py` (`puede_ver_tablero()`), `app/rutas/tablero.py` (guardián en `:62`, `profesores` vacía, `indicadores[]`, tope por tamaño), `abet_carga/resultados.py` (descripciones por indicador), `tests/test_api_resultados.py`, `tests/test_permisos_resultados.py`, `tests/test_validacion_tablero_011.py`, `tests/aceptacion/pasos/test_tablero_de_la_coordinacion_feature.py` (el 403 del profesor de `:210-214` cambia y el paso de los vectores de `:302-307` deja de exigir `promedio` y `porcentaje_de_secciones`), `tests/aceptacion/pasos/test_pantallas_del_tablero_feature.py` (títulos de las pruebas del Front), `tests/aceptacion/pasos/escenarios_011.py` (el profesor nuevo con dos secciones en 2026-1, una compartida, y otra en 2025-1) y los pasos nuevos de `ruta_28_del_profesor.feature` e `indicadores_de_la_ruta_28.feature`.
- **Archivos del Front**: `src/servicios/rotulos.ts` (`vistaDelTablero()` y los rótulos), `src/servicios/tablero.ts` y `src/servicios/tablero_vistas.ts` (la suma y las vistas), un módulo puro nuevo de piezas por vista (FR-314), `src/servicios/meta.ts`, `src/servicios/tipos.ts`, `src/servicios/api.ts`, `src/App.tsx` (guardianes `:109-114`, menú `:619-649` y render `:710-717`), `src/pantallas/ResumenCurso.tsx` (P8), `src/pantallas/HistoricoPorProfesor.tsx` (P9), `src/pantallas/CompetenciasPorNivel.tsx` (P10), `src/componentes/tablero/` (`Graficos.tsx`, `Visual.tsx`, `Segmentadores.tsx`, `TablaDelTablero.tsx`, `Lienzo.tsx` y `PantallaDelTablero.tsx`), `tests/tablero/` (con `vectores_redondeo.json`), `tests/respuestas_tablero.ts`, `tests/spec026/` (nueva), `e2e/humo_tablero.spec.ts` (el 403 del profesor de `:304-312` cambia), `e2e/p8_cajas_pi_y_profesor.spec.ts`, `e2e/p9_p10_cajas_pi.spec.ts`, `e2e/tablero_segmentadores.spec.ts`, `e2e/humo_026.spec.ts` (nuevo), `docs/03-api/contrato.md` (sección 17), `docs/specs/api-contracts.md`, `docs/00-vision/adr/ADR-015-tablero-por-rol.md` (nuevo), `design-system/abet-ulima/pages/tableros.md` y `design-system/abet-ulima/MASTER.md`.
- **Rendimiento**: `indicadores[]` deja una descripción por indicador en lugar de una por fila, y el tope de 4,0 MB queda bajo los 4,5 MB de Vercel (AD-439). La suma sigue en el navegador sobre una sola lectura de la ruta 28.

## Constitution Check

- Datos inventados en git, con códigos de 99000000 a 99999999, asignaturas que empiezan en 999 y correos `@example.invalid` (Principio II). Las capturas del juez a ciegas usan las mismas filas inventadas.
- Ninguna escritura de base. La spec no tiene migración.
- Pruebas primero, con un escenario por cada historia y el caso que no debe pasar, en especial lo que el profesor no debe ver.
- MEMORIA.md en cada commit, en los dos repos.
- Commits solo a nombre de Jefferson, sin firmas de herramientas.

## Project Structure

```text
ABET-ULIMA-Back/
├── specs/026-tablero-por-rol/
│   ├── spec.md · plan.md · tasks.md · revision-historias.md · audit.md (al cierre)
│   └── aceptacion/ (19 .feature, dos del Back y diecisiete delegados a Vitest)
├── app/{permisos.py, rutas/tablero.py} · abet_carga/resultados.py
└── tests/ (unidad, API y tests/aceptacion/pasos/)
ABET-ULIMA-Front/
├── src/servicios/{rotulos.ts, tablero.ts, tablero_vistas.ts, piezas_del_tablero.ts (nuevo)}
├── src/pantallas/{ResumenCurso, HistoricoPorProfesor, CompetenciasPorNivel}.tsx · src/componentes/tablero/
├── docs/{03-api/contrato.md, specs/api-contracts.md, 00-vision/adr/ADR-015-tablero-por-rol.md}
├── design-system/abet-ulima/{MASTER.md, pages/tableros.md}
└── tests/{tablero/, spec026/} · e2e/humo_026.spec.ts
```

## Phases

| Fase | Qué | Dónde |
| --- | --- | --- |
| 0 | Descubrimiento, auditoría y aprobación de la spec | `notas_spec026/`, `docs/026-tablero-por-rol` |
| 1 | Contrato: cambios fechados de BR-RESULTADOS-10, 15, 16, 18, 19 y 22 y BR-RESULTADOS-23 a 25, remisión desde FR-021 a FR-027 de la spec 011, sección 17 del contrato, ADR-015, `pages/tableros.md` y MASTER.md, y el vector `faltan_para_la_meta` | Back y Front |
| 2 | Back: `puede_ver_tablero()`, `profesores` vacía, `indicadores[]`, tope por tamaño, escenarios del profesor y paso de vectores tolerante | Back |
| 3 | Front: `vistaDelTablero()`, módulo de piezas, componentes en SVG, las tres pantallas por vista, menú, globos, estados vacíos y retiro de las medidas viejas | Front |
| 4 | Back: los `.feature` de pantallas de la spec 011 con los títulos nuevos y sin `filas[].so_descripcion` | Back |
| 5 | Humo con Playwright y juez a ciegas de otro proveedor sobre las capturas | Front |
| 6 | Cierre: `audit.md`, Verification de las reglas, MEMORIA, CHANGELOG y versión | Back y Front |
| 7 | Publicación en Production y comprobación sin claves | Back, Front y Vercel |

## Restricciones y orden de publicación

1. El PR (1) del Front, con el contrato 17 y el vector `faltan_para_la_meta`, entra a `develop` antes que el Back, porque la CI del Back lee el contrato y los vectores del Front (`.github/workflows/ci.yml:93-98`). No quita nada, así que el Back de hoy sigue verde.
2. El PR (2) del Back abre la ruta 28 al profesor y suma `indicadores[]` sin quitar `filas[].so_descripcion`, así que el Front publicado sigue funcionando. El paso de los vectores deja de exigir `promedio` y `porcentaje_de_secciones` antes de que el Front los quite.
3. El PR (3) del Front trae las pantallas nuevas y quita las medidas, sus vectores y sus pruebas. El PR (4) del Back cambia los `.feature` de pantallas de la spec 011 a los títulos nuevos y quita `filas[].so_descripcion`. Los dos se fusionan seguidos, porque el Back exige los títulos de las pruebas del Front (`tests/aceptacion/pasos/test_pantallas_del_tablero_feature.py:1-10`) y su CI clona la rama del Front con el mismo nombre.
4. El Back sale a Production antes que el código del Front. Con el Back nuevo y el Front viejo, el profesor sigue sin entrada en el menú, porque el Front viejo no la dibuja.
5. Antes de publicar corren `humo_026.spec.ts` y los humos de hoy del tablero (`humo_tablero.spec.ts`, `p8_cajas_pi_y_profesor.spec.ts`, `p9_p10_cajas_pi.spec.ts` y `tablero_segmentadores.spec.ts`), según la memoria «Humo antes de publicar».

## Textos del tablero

Cada texto sale del prototipo aprobado (`prototipos_tablero/por_rol/por_rol.js`, fuera de los repos), del Front de hoy o de una decisión de la spec, y la columna Fuente lo dice. Las llaves marcan lo que cambia con los filtros. Los textos van sin dos puntos, sin fechas y de usted, y entran a `specs/020-textos-sin-ia/textos.md` con T772.

| ID | Dónde | Texto | Fuente |
| --- | --- | --- | --- |
| R26-001 | Menú del profesor, P8 | «Resumen de mis secciones» | `profesor.html:70` del prototipo |
| R26-002 | Menú del profesor, P9 | «Histórico de mis secciones» | `profesor.html:70` del prototipo |
| R26-003 | Menú de la carrera, P10 | «Competencias por nivel del curso en el plan» | `carrera.html:73` del prototipo |
| R26-004 | Título de P8 y P9 de la carrera sin curso elegido | «Resumen de la carrera» e «Histórico por curso» | `por_rol.js:736-737` (AD-453) |
| R26-005 | Título de la tarjeta de la meta | «Alumnos con nivel 3 o 4» con un solo PI y «Calificaciones con nivel 3 o 4» con varios | `por_rol.js:340` y `:86` |
| R26-006 | Denominador de la tarjeta con varios PI | «{c} calificaciones, cada alumno cuenta una vez por indicador» | `por_rol.js:342` |
| R26-007 | Distancia bajo la meta | «Faltan {d} puntos para la meta.» y, con un solo PI, «Faltan {d} puntos para la meta, {n} alumnos más con nivel 3 o 4.» (singular «1 alumno más») | `por_rol.js:339` |
| R26-008 | Distancia sobre la meta | «Supera la meta por {d} puntos.» | `por_rol.js:338` |
| R26-009 | Justo en la meta | «Llega justo a la meta.» | `por_rol.js:338` |
| R26-010 | Línea de la tarjeta del profesor y del curso | «Las {n} secciones llegaron a la meta.», «Ninguna de las {n} secciones llegó a la meta.» y «{l} de {n} secciones llegaron a la meta.», con «llegó» cuando {l} es 1, solo si hay más de una sección | `por_rol.js:320-327` y `:541-543` |
| R26-011 | Línea de la tarjeta de la carrera | «{l} de {n} cursos llegaron a la meta.», con las mismas formas de R26-010, solo si hay más de un curso | `por_rol.js:320-327` y `:541-543` |
| R26-012 | Subtítulo de las barras | «De más lejos a más cerca de la meta», con «, con las secciones de cada profesor debajo» o «, con los PI de cada SO debajo» cuando hay filas hijas | `por_rol.js:404`, `:427` y `:454` |
| R26-013 | Subtítulo de las barras por PI | «De más lejos a más cerca de la meta. Donde no llega, dice cuántos alumnos más debían tener nivel 3 o 4 para alcanzar el 80 %.» | `por_rol.js:379` |
| R26-014 | Título de las barras con un elemento bajo la meta | «El PI {pi} es el más bajo», «La sección {n} es la más lejana de la meta» y sus plurales | `por_rol.js:295` y `:314-315` |
| R26-015 | Título del histórico de una línea | «Su resultado subió {d} puntos entre {p1} y {p2}», con «bajó» o «se mantuvo», y «El curso…» en el curso de un profesor | `por_rol.js:488` y `:580-581` |
| R26-016 | Histórico con un solo periodo | «Hace falta más de un periodo para dibujar la evolución. Elija otro periodo o quite el filtro de año y ciclo.» | `por_rol.js:484` |
| R26-017 | Título de los gráficos pequeños | «{s} de {n} profesores con más de un periodo subieron entre su primer y su último periodo», y «cursos» en la carrera | `por_rol.js:514` |
| R26-018 | Gráfico pequeño con un solo periodo | «Solo tiene datos en {p}, con {pct}. Hace falta más de un periodo para ver su evolución.» | `por_rol.js:523` |
| R26-019 | Subtítulo de P10 | «{Alumnos o Calificaciones} con nivel 3 o 4. Inicial, Refuerzo y Logrado son el nivel del curso en el plan de estudios, no el del alumno.» | `por_rol.js:600` |
| R26-020 | Línea de contexto del profesor | «{curso}, {periodo}, secciones {a} y {b}.», y «sección {a}» con una sola | `por_rol.js:621`, sin el nombre del profesor (AD-454) |
| R26-021 | Línea de contexto del curso | «{curso}, {periodo}, con {n} secciones y {m} profesores.», y con un profesor «{curso}, {periodo}, {n} secciones, las {n} de {profesor}.» | `por_rol.js:622-625` |
| R26-022 | Línea de contexto de la carrera | «{carrera}, {periodo}. Cubre los {n} cursos con resultados en este periodo, con {s} secciones y {m} profesores.» | `por_rol.js:628` |
| R26-023 | Mosaicos del riel | «AÑO, CICLO», «CURSO», «PI», «PROFESOR», «SECCIÓN», «Nivel del curso en el plan» y «Competencia» | `por_rol.js:638` |
| R26-024 | Grupo de una sección sin profesor | «Sin profesor asignado» | AD-441 |
| R26-025 | Cuenta sin resultados | «Todavía no hay resultados publicados de sus secciones.» (profesor) y «Todavía no hay resultados publicados en su alcance.» (coordinación) | AD-446 |
| R26-026 | Filtro sin coincidencias | «No hay datos para lo elegido.», una vez en el lienzo | Front `src/componentes/tablero/Visual.tsx:37-45` y AD-446 |
| R26-027 | Metas distintas | «Los resultados elegidos tienen metas distintas. Elija un curso o un periodo.» | AD-445 |
| R26-028 | P10 para el profesor y la coordinación del curso | «Las competencias son de la coordinación de la carrera.» | Front `src/pantallas/CompetenciasPorNivel.tsx:177-192` |
| R26-029 | Leyenda y estado de cada fila | Leyenda «✓ En la meta, 80 % o más» y «✕ Debajo de la meta», una vez bajo la línea de contexto, y «En la meta» o «Debajo de la meta» en cada fila | `por_rol.js:12-13` y `:36`, y el Front de hoy, que ya dice «Debajo de la meta» |
| R26-030 | Cuerpo de más de 4,0 MB | «El tablero supera el tamaño que el servidor puede entregar.» | FR-311 |
| R26-031 | Título del profesor con una sola sección | «Resumen de mi sección» e «Histórico de mi sección» | `profesor.html:71` del prototipo (AD-453) |
| R26-032 | Título de P9 del curso con un solo profesor | «Histórico del curso» | `curso-un-profesor.html:71` del prototipo (AD-453) |
| R26-033 | Faltantes de una fila de la pieza por PI | «falta 1 alumno» y «faltan {n} alumnos» | `por_rol.js:376` |
| R26-034 | Título del histórico con un solo periodo | «Su resultado llega a {pct} en {p}», y «El curso…» en el curso de un profesor | `por_rol.js:482` |
| R26-035 | Fila de P10 sin datos | «Ningún curso de ese nivel midió esta competencia» | `por_rol.js:599` |
| R26-036 | P10 de una carrera sin competencias asociadas | «Esta carrera todavía no tiene competencias asociadas a sus cursos.» | US-354, con IND-2026 (D-60) |
| R26-037 | Denominador de la tarjeta con un solo PI | «{l} de {c} alumnos» | `por_rol.js:341` |

## Estimación y fecha

Back, unos 3 días entre los PR (2) y (4). Front, de 7 a 8 días, de los que el módulo de piezas, los componentes en SVG y las tres pantallas llevan unos cuatro. Humo, juez a ciegas y cierre, 1,5 días. En total, de 11,5 a 12,5 días de trabajo, según el crítico de arquitectura. Se promete la spec con su plan el 2026-12-17, y la publicación cuando pasen el humo y el juez, sin fecha fija mientras J-209 y J-210 sigan en su valor provisional y la suite del Back (unos 16 min por PR) y el cupo de Vercel no se midan para esta versión.

## Riesgos

- Los PR (3) y (4) dependen uno del otro. Si (3) entra y (4) se atrasa, la CI del Back en `develop` pide títulos de pruebas del Front que ya no existen. Se abren juntos y se fusionan seguidos, primero el del Front.
- Hoy ninguna semilla tiene dos secciones del mismo profesor en el mismo curso y periodo, ni una carrera con quince secciones y once profesores (`lente_verificabilidad.md`). Las semillas nuevas son la primera tarea de las fases 2 y 3, y sin ellas los escenarios de US-348, US-349 y US-351 no se pueden escribir.
- Quitar Promedio Nota quita también la prueba de humo que cruza el Front con la ruta 20. El cruce con el porcentaje con nivel 3 o 4 entra antes de quitarla (AD-450).
- La prueba de redundancia sobre el DOM sería frágil, porque la meta aparece a propósito en la tarjeta y en la marca de cada barra. Corre sobre el modelo de la vista (AD-448), así que una pieza dibujada fuera del modelo escaparía a ella. La revisión del código lo controla.
- Production tiene cinco cuentas COORDINADOR que dictan dentro de su alcance y ninguna PROFESOR (lectura del 2026-12-17 de la spec 025). La vista del profesor se comprueba en Production solo cuando exista una cuenta PROFESOR.
