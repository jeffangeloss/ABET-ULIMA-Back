# Implementation Plan: Evolución del curso y competencias por estadío

**Branch**: `feat/011-historico-y-competencias` desde `develop` | **Date**: 2026-12-07, enmendado el 2026-12-09 | **Spec**: [spec.md](./spec.md)

## Summary

La ruta 23 agrega los periodos visibles de un curso y las rutas 24 y 25 agregan las mediciones por competencia y estadío. Las tres aplican el alcance de coordinación y el filtro de profesor antes de calcular. P9 y P10 presentan los nombres de docentes, las secciones en porcentaje descendente, el área del promedio y las barras de FR-011. Las dos semillas, las tablas maestras inventadas, el ensayo y la siembra en Neon mantienen el plan de demostración (J-72).

**Enmienda del 2026-12-09, idéntico al tablero.** P8, P9 y P10 replican visual por visual las tres páginas del tablero, con segmentadores que se filtran entre sí y con los nombres de los profesores. La ruta 28 (`GET /api/tablero`) entrega las filas del alcance de la coordinación, una por PI de cada carga publicada, y el navegador filtra y suma con los redondeos de PostgreSQL. Las rutas 23 a 25 se retiran antes de publicarse y los puntos de este plan que las nombran quedan reemplazados por la sección «Enmienda del 2026-12-09» más abajo. Las dos semillas, las tablas maestras inventadas, el ensayo y la siembra en Neon siguen igual.

## Technical Context

- **Base.** PostgreSQL 18 en Neon con Flyway 13.9 desde `db/`. Sin migraciones ni vistas nuevas (J-74). Las consultas leen `abet.v_r17_por_pi`, `abet.carga`, `abet.seccion`, `abet.plan_medicion`, `abet.pi`, `abet.so`, `abet.periodo`, `abet.competencia`, `abet.competencia_so` y `abet.asignatura_competencia`, `acceso.docente_seccion` y `acceso.usuario_autorizado`, que `abet_app` ya lee (`crear_rol_app.sql:82-105`), en una transacción de solo lectura con aislamiento de lectura repetible. Las semillas nuevas viven en `db/datos/` y corren en seco salvo con `-v aplicar=1`.
- (Primera forma, reemplazada el 2026-12-09 en lo que toca a las rutas 23 a 25 y a P9 y P10.) **Back.** Python 3.12 con FastAPI. La ruta 23 se suma a `app/rutas/resumen_curso.py` y las rutas 24 y 25 viven en un router nuevo `app/rutas/resumen_carrera.py` (propuesta), con el guardián `puede_ver_avance()`, `alcance_de()`, `periodos_visibles()` y `secciones_visibles()` de `app/permisos.py`. La consulta de competencias y su conversión viven en `abet_carga/resultados.py` junto a `resumen_del_curso()` y `en_meta()`, con las secciones de cada celda tomadas del plan de estudios, del estadío y del plan de medición, y las que no tienen carga PUBLICADA contadas como sin dato, igual que en la ruta 20 (FR-005). Las tres rutas leen las asignaciones docentes de las secciones visibles antes de aplicar el filtro y agregan cada sección una sola vez (FR-010). Cambian `scripts/generar_exports_desde_maestra.py` (`--pi` como lista) y `db/herramientas/ensayar_capacitacion.py` (manifiesto de varios PI y conciliador por PI), y nace `db/herramientas/sembrar_demostracion.py` (propuesta) con el molde de `sembrar_quimica.py`, que comprueba el rango de códigos una sola vez antes de la primera carga sobre todos los manifiestos juntos.
- (Primera forma, reemplazada el 2026-12-09 en lo que toca a las rutas 23 a 25 y a P9 y P10.) **Front.** React 19 con Vite, TypeScript y Tailwind 4, con gráficos vectoriales escalables (Scalable Vector Graphics, SVG) sin dependencias nuevas como valor provisional de J-114. Cambian `src/App.tsx` (vistas `evolucion` y `competencias`, menú y fragmentos), `src/servicios/api.ts` y `src/servicios/tipos.ts` (rutas 23, 24 y 25), `src/pantallas/ResumenCurso.tsx` (exporta `Franja` y `SelectorDeCurso` y enlaza P9) y `src/pantallas/Avance.tsx` (enlace a P9), y nacen `src/pantallas/EvolucionCurso.tsx` (P9) y `src/pantallas/CompetenciasEstadio.tsx` (P10), propuestos.
- (Primera forma, reemplazada el 2026-12-09 en lo que toca a las rutas 23 a 25 y a P9 y P10.) **Contrato.** La §17 de `docs/03-api/contrato.md` del Front con las rutas 23, 24 y 25, su lista cerrada de claves y un ejemplo inventado, la tabla general, `docs/specs/api-contracts.md`, `docs/specs/feature-index.md`, ADR-011 y la sección 14 de `docs/01-arquitectura/frontend.md` con P9 y P10.
- (Primera forma, reemplazada el 2026-12-09 en lo que toca a las rutas 23 a 25 y a P9 y P10.) **Pruebas.** pytest-bdd 9 en el Back sobre el clúster desechable, Vitest con `simularApi` en el Front para los escenarios `@delegado_a_vitest` y Playwright en `e2e/` para los de 375 px y los humos de P9 y P10, que corren contra `scripts/api_local.sh` con las semillas y las cargas de la demostración, nunca contra el clúster compartido de localhost:5432.
- **Datos.** En los repositorios, solo datos inventados, con estudiantes del rango 99500000 a 99599999. Las tablas maestras inventadas y el oráculo viven en `tests/datos_inventados/`, los exports se escriben fuera de todo repositorio y la siembra real va en la rama `demo-011` de Neon desde el Windows de Jefferson con `en_windows.py`. La siembra excluye 5643 en 2026-1, que develop ya tiene, y `demo-011` hereda de develop los datos reales de 2026-1 que D-10 autoriza en Neon. Las cuentas inventadas de la vista previa ya los ven hoy en develop, y ninguna captura ni humo de Playwright los registra, por el preflight de la spec 008 (FR-022 de esa spec).

## Enmienda del 2026-12-09

- **Back.** La ruta 28 vive en `app/rutas/tablero.py` (propuesta), con el guardián `puede_ver_avance()`, `alcance_de()` y `periodos_visibles()` de `app/permisos.py` y la nueva `secciones_visibles_en_periodos()`, que reúsa `_ALCANCE` sin filtro de periodo (AD-250). Las filas salen de una consulta en `abet_carga/resultados.py` sobre `abet.v_r17_por_pi`, `abet.carga`, `abet.seccion` y el catálogo de competencias, en una transacción `READ ONLY` y `REPEATABLE READ`, con `profesores_por_seccion()` de `app/evolucion.py`, que se conserva. La respuesta es normalizada (AD-249), con tope de 10 000 filas que responde 413, `Cache-Control: no-store` y una línea WARNING sin nombres en cada consulta que responde 200 (AD-251). Se retiran `app/rutas/resumen_carrera.py`, la ruta 23 de `app/rutas/resumen_curso.py`, `profesor_valido()` y las pruebas que solo las ejercitaban (AD-245). Las rutas 20 y 21 siguen publicadas.
- **Front.** `src/servicios/tablero.ts` suma con enteros y filtra con funciones puras (AD-241 y AD-242), con sus vectores en `tests/tablero/vectores_redondeo.json`. Un kit de SVG y de segmentadores con los tokens `tablero-*` de `src/index.css` y sus pares en `src/componentes/estilos.ts`, y una variante ancha del contenedor de `src/App.tsx` (AD-243). P8 se rehace como «Resumen Curso» en `src/pantallas/ResumenCurso.tsx`, y P9 y P10 reemplazan a `EvolucionCurso.tsx`, `Competencias.tsx` y `EvolucionDeCompetencia.tsx`, con los menús «Histórico por profesor» (`#/historico`) y «Competencias por nivel» (`#/competencias`).
- **Contrato.** La §17 de `docs/03-api/contrato.md` del Front describe la ruta 28, y `design-system/abet-ulima/pages/tableros.md` fija las cajas, los tokens, las piezas y el formato de cada medida. ADR-011 se enmienda.
- **Pruebas.** pytest-bdd sobre el clúster desechable para `tablero_de_la_coordinacion.feature`, con los vectores de redondeo contra PostgreSQL por `ABET_FRONT_RAIZ`, Vitest con `simularApi` para los escenarios `@delegado_a_vitest` de `pantallas_del_tablero.feature` y Playwright para los de 375 px y el humo de las tres páginas, con capturas lado a lado fuera de todo repositorio.
- **Versión.** La 0.8.0, después de la 0.7.0 de la spec 018 y sin tocar main antes de que esa se publique (J-132).

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | Las filas salen de `abet.v_r17_por_pi`. El Front suma sus conteos con aritmética entera igual al redondeo de PostgreSQL, como excepción fechada a BR-RESULTADOS-13, 14, 15 y 19 que los vectores compartidos prueban contra la base (AD-241) |
| II · Privacidad por diseño y solo datos inventados | Lista cerrada con nombres de docentes solo en la ruta 28 y dentro del alcance, sin guardarse (`no-store`). Se excluyen correos, datos de estudiantes y de cuenta. Las capturas y filas del tablero quedan fuera de git |
| III · Toda carga es atómica y trazable | Las cargas de la demostración pasan por `cargar()` con su constancia, su R-17 y su huella, sin INSERT directos |
| IV · Las reglas son datos versionados y lo provisional se ve | La meta y el nivel esperado salen del conjunto de reglas, P8, P9 y P10 muestran la franja provisional mientras D-32 siga abierta, y P10 rotula «Alumnos Aprobados» como el tablero, aunque cada uno es una medición |
| V · Contrato, historias auditadas y prueba antes de desplegar | 73 candidatas auditadas (58 y 15 de la enmienda), contrato de la ruta 28 antes del código y pruebas primero |
| VI · Capas y privilegio mínimo | `abet_app` no gana permisos, no nace vista ni GRANT y `app/permisos.py` sigue siendo el único dueño de la visibilidad |

## Project Structure

```text
ABET-ULIMA-Back/
  app/rutas/tablero.py                       ruta 28 (propuesta)
  app/permisos.py                            secciones_visibles_en_periodos() (AD-250)
  abet_carga/resultados.py                   consulta de las filas del tablero
  db/datos/historico_quimica_inventado.sql   5643 en 2025-1 y 2025-2 (propuesta)
  db/datos/competencias_ambiental_inventado.sql  6511, 450002 y 5674 en 2026-2 y 450002 en 2024-2 (propuesta)
  db/herramientas/sembrar_demostracion.py    siembra de la demostración desde el Windows (propuesta)
  db/herramientas/ensayar_capacitacion.py    manifiesto de varios PI y conciliador por PI
  scripts/generar_exports_desde_maestra.py   --pi como lista
  scripts/api_local.sh                       suma las semillas y las cargas de la demostración
  tests/datos_inventados/maestras_011/       tablas maestras inventadas (propuesta)
  tests/datos_inventados/oraculo_011.md      cifras escritas a mano (propuesta)
  tests/aceptacion/pasos/                    pasos de los tres .feature
  specs/011-historico-y-competencias/        spec, revisión, plan, tareas y .feature
  (retirados el 2026-12-09) app/rutas/resumen_carrera.py y la ruta 23 de app/rutas/resumen_curso.py
ABET-ULIMA-Front/
  src/servicios/tablero.ts y tipos.ts        suma, filtros y ruta 28
  src/pantallas/ResumenCurso.tsx             P8 como «Resumen Curso»
  src/pantallas/ (P9 y P10)                  reemplazan a EvolucionCurso.tsx, Competencias.tsx y EvolucionDeCompetencia.tsx
  tests/tablero/                             Vitest de las sumas, los segmentadores y los vectores de redondeo
  e2e/                                       humo de P8, P9 y P10 con capturas lado a lado
  design-system/abet-ulima/pages/tableros.md y docs/03-api/contrato.md (§17)
```

## Phases

0. **Descubrimiento.** Candidatas, auditoría, spec y cinco `.feature`, y aprobación de Jefferson.
1. **Contrato.** BR-RESULTADOS-16 a BR-RESULTADOS-19 en la spec viva `resultados`, con el cambio fechado de BR-RESULTADOS-10, la §17 del contrato del Front, ADR-011 y la sección 14 de `frontend.md`. El 2026-12-09 se reescriben las reglas 16 a 19 para la ruta 28 y reciben cambios fechados las 10, 13, 14 y 15 (T060 y T070).
2. **Base y datos.** Las dos semillas, las tablas maestras inventadas, el oráculo, el generador con varios PI, el ensayo con varios PI, la siembra de la demostración y `api_local.sh` con los datos de la demostración, con pytest-bdd primero.
3. **Back.** (Primera forma, retirada el 2026-12-09, véase la fase 8.) Rutas 23, 24 y 25, con alcance y filtro de profesor, las listas cerradas, el promedio por sección en la ruta 24 y el orden de AD-109 en las secciones. T030 a T032 prueban primero los escenarios.
4. **Front.** (Primera forma, retirada el 2026-12-09, véase la fase 9.) P9 y P10 con selector de profesor, tablas por sección y profesor, color relativo al rango visible y gráficos de área y barras. J-114 propone SVG. T040 a T045 cubren los escenarios de Vitest y Playwright, incluidos el uso a 375 px y la navegación con teclado.
5. **Pruebas y humo.** Suites del Back y del Front, `preflight.sh`, la matriz de cumplimiento y los humos con Playwright en el clúster desechable y en la vista previa de la demostración.
6. **Auditoría.** `audit.md`, la Verification fechada de la spec viva `resultados`, `MEMORIA.md` y `CHANGELOG.md`.
7. **Despliegue.** Solo código, porque no hay migraciones. La rama `demo-011` de Neon se crea desde develop y se siembra desde el Windows con el permiso de Jefferson, sin 5643 en 2026-1, la vista previa de la rama de git de la demostración apunta a ella y la fusión en `develop` lleva P9 y P10 a la vista previa de develop, donde se ven con los datos que develop tenga.

8. **Enmienda, Back (T060 a T065).** Los escenarios de US-187 y US-189 primero, `secciones_visibles_en_periodos()`, la ruta 28, el retiro de las rutas 23 a 25, los vectores de redondeo contra PostgreSQL y los pasos de los dos `.feature` nuevos.
9. **Enmienda, Front (T070 a T078).** El contrato de la §17 y `tableros.md`, `tablero.ts` con sus vectores, los segmentadores, el kit de SVG con los tokens y la variante ancha, P8, P9 y P10, el retiro de la primera forma y el uso a 375 px.
10. **Enmienda, humo y revisión (T045, T080 y T081).** El humo de Playwright con P8 y las capturas lado a lado, la revisión de Jefferson y la versión 0.8.0, con la fusión a `develop` fuera de la ventana congelada.

## Estimación y fecha

Las estimaciones de T003 a T054 en `tasks.md` suman 74,5 h con T010, y las de la enmienda del 2026-12-09 (T060 a T081) suman 62,0 h, más la hora que T045 gana de 3 a 4 h, así que el total es 137,5 h. J-77 sitúa el trabajo de implementación después de la spec 010 y fuera de la ventana congelada de la capacitación.

## Riesgos

- La enmienda del 2026-12-09 deja a J-130 (color de P8 con la meta del R-17 y no con los cortes fijos del tablero) y a J-131 (el clic en un visual no filtra) como diferencias con el tablero que Jefferson debe confirmar. Si exige el texto o el color literal, cambian el módulo de medidas y su prueba, no la ruta.
- Una carrera grande podría acercarse al tope de 10 000 filas de la ruta 28 y recibir 413, con el límite de 4,5 MB del cuerpo de una respuesta de Vercel y sin compresión en el Back (AD-240).
- La serie dos del tablero (#D2B04C) da 1,95 a 1 sobre el fondo, debajo del 3 a 1 de WCAG 1.4.11. Se conserva el relleno por el pedido de idéntico y cada marca lleva un borde de 1 px que sí llega (AD-243).
- D-59 queda para la validación de P9 con Claudia León. La enmienda de D-57 ya incluye el filtro de profesor en P9.
- Si D-32 fija otro método para una competencia medida por varios PI, cambian la consulta de US-102 y sus escenarios, no las pantallas.
- Si D-38 da un nivel esperado por estadío, cambian el conjunto de reglas y las celdas de P10.
- Las ficciones del catálogo (IND-2026 en 2025 y AMB-2026 en 2024-2) ocupan el par carrera y periodo que después necesita el catálogo real cuando lleguen los R-17 antiguos (H34), así que viven solo en la rama de la demostración y en el clúster desechable (J-75).
- La rama `demo-011` hereda de develop los datos reales de 2026-1 (D-10) y las cargas de 2026-2 que develop tenga. La siembra excluye 5643 en 2026-1, así que la fila de 2026-1 de P9 muestra lo que develop tenga y su oráculo vale solo en el clúster desechable. Si develop tiene cargas de 450002, 6511 o 5674 en 2026-2, la siembra las informa y omite el ensayo de esa asignatura, y SC-003 no compara sus celdas. El conteo de secciones sin dato de 2026-2 depende además de las secciones que develop tenga, porque `varias_secciones_2026_2_inventado.sql` no entra en Neon, así que SC-003 no lo compara.
- Los datos reales de 2026-1 que hereda `demo-011` ya los ven hoy en develop las cuentas inventadas de la vista previa. El humo contra la vista previa de la demostración no afirma la fila de 2026-1 ni guarda capturas, y el preflight de la spec 008 impide versionar capturas y resultados de Playwright.
- Si la construcción se cruza con la ventana de registro del 30-11 al 12-12, la vista previa de develop está congelada (J-56 de la spec 008), así que P9 y P10 se prueban en local y en la vista previa de la demostración.

## Cambio del 2026-12-10, nombre y SO de cada competencia (US-235)

- **AD-306.** La consulta `_FILAS_DEL_TABLERO` de `abet_carga/resultados.py` suma al `json_build_object` de cada competencia `nombre` y `so`, este último con una subconsulta sobre `abet.competencia_so` y `abet.so` de la misma versión de catálogo (`vig.catalogo_version_id`), ordenada por número y con `'[]'` si no hubiera filas. Suma a la fila `so_descripcion`, de `abet.so` por (`vig.catalogo_version_id`, `v.so`) con la vigencia del periodo y la carrera de la carga. Sin migración, sin una consulta más y en la misma instantánea.
- **Una competencia sin SO.** El filtro de la consulta vigente (BR-RESULTADOS-17) exige una fila de `abet.competencia_so` con el SO del PI, así que una competencia como G2 no sale en ninguna fila y `so` no sale vacío. La prueba lo deja escrito, y llevar G2 a la leyenda exige cambiar el filtro con una decisión (J-163).
- **Riesgo.** El Front de otra copia lee estas claves en paralelo. Una clave más no rompe a un Front anterior, porque las pruebas de la ruta 28 comparan la lista cerrada solo en el Back.
