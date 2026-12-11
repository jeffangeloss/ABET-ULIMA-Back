# Implementation Plan: P4 con la tabla de niveles sola, qué mide cada PI, sus cifras en una pestaña por PI y la columna centrada

**Branch**: `docs/021-p4-tabla-y-pestanas` del Back, con la implementación en `feat/021-p4-tabla-y-pestanas` del Back y del Front desde `develop` después de la fusión de esta spec | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

## Summary

El Back suma `descripcion_pi` a cada indicador de la ruta 13, leída de `abet.pi.descripcion` en la consulta `_PLAN` y en la misma instantánea que las demás cifras, y la lista cerrada de cada indicador pasa de 19 a 20 claves. La ruta 12 y la 14 no cambian, y la base, las vistas y las migraciones tampoco.

El Front cambia P4 en cuatro puntos. «Cómo va su sección» queda con el aviso de rechazos, la tabla «Niveles y semáforo por PI», el texto provisional bajo la tabla y la leyenda del semáforo, sin tarjetas, sin rejilla y sin su leyenda (J-161). «Análisis por indicador» en edición pasa a una lista de pestañas con el patrón de WAI-ARIA APG, una por PI, con su estado escrito y un panel que trae la descripción, el hallazgo, las cifras de su fila y los campos (J-160). Cada bloque de lectura trae la descripción y las mismas cifras. La columna de lectura de P1 a P7 y P11 vuelve a ir centrada, y los tableros P8 a P10 siguen con todo el ancho (J-162).

> **Cambio del 2026-12-11, spec 021 (J-181, US-300).** «Cómo va su sección» ya no queda con la tabla sola. El Front suma antes de la tabla la tarjeta del logro de P6 de cada PI (`TarjetaDelLogro` de `src/componentes/LogroDelPi.tsx`), sin «Sección N de CÓDIGO», y `MisLogros.tsx` la comparte. El esqueleto `EsqueletoDeComoVa` de `src/pantallas/ResultadoCarga.tsx` reserva tres tarjetas del logro y la caja de la tabla, y la celda «% sobre el total» de la tabla escribe «Sin dato» solo sin calificaciones o sin nivel esperado. La primera línea de cada tarjeta escribe el estado de su fila, así que un PI en ámbar dice «Cerca de la meta». La spec pasa a 54 escenarios con 65 casos, con 4 en pytest-bdd, 40 con `@delegado_a_vitest` (48 casos) y 10 con `@playwright` (13 casos), porque suma `barra_del_logro.feature` con 6 escenarios y 1 escenario en `documentos.feature`. El Back no cambia de código. Donde este plan dice «sin tarjetas» o «la tabla sola» para «Cómo va su sección», valen estas líneas. Los cambios del Front están en el PR #103.

> **Cambio del 2026-12-11, por la tarde (J-182 y AD-327).** El Front cambia dos cosas del panel de cada PI, sin tocar el Back. Lo que mide el PI va como subtítulo, con el rótulo «Qué mide el PI <código>» encima de la descripción en 16 px, y el bloque de cifras empieza con el texto de `franjaProvisional`, el de la leyenda de la tabla. Sale por `hotfix/0.12.1` del Front hacia `main`, que después vuelve a `develop`. La spec queda con 55 escenarios y 68 casos, con 4 en pytest-bdd, 41 con `@delegado_a_vitest` (51 casos) y 10 con `@playwright` (13 casos), porque el esquema de lo provisional trae tres casos y la revisión de J-181 ya había sumado a `barra_del_logro.feature` el escenario del PI en ámbar, que la nota de arriba no cuenta.

## Technical Context

- **Back.** Python 3.12, FastAPI, psycopg 3 y pytest-bdd 9. Cambia solo `app/rutas/resultados.py`, con `p.descripcion AS descripcion_pi` en `_PLAN` y la clave en `armar` de la ruta 13. Cambian las listas `CLAVES_INDICADOR` de `tests/test_api_indicadores.py` y `CLAVES_RUTA_13` de `tests/aceptacion/pasos/test_alumnos_para_la_meta_feature.py`, y se suma el módulo de pasos de `descripcion_del_pi.feature`.
- **Front.** React 19, Vite 8, Tailwind 4, Vitest y Playwright, sin biblioteca de componentes (J-24). Cambian `src/componentes/ComoVaSuSeccion.tsx`, `src/componentes/AnalisisPorIndicador.tsx`, `src/servicios/mejora.ts` (`estadoDelPi`), `src/servicios/meta.ts`, `src/App.tsx`, `src/pantallas/Ingreso.tsx` y `src/pantallas/ActivarCuenta.tsx`, y se borra `src/componentes/TarjetaDeLaMeta.tsx`.
- **Pruebas.** 47 escenarios, 4 en pytest-bdd con 4 casos, 34 con `@delegado_a_vitest` con 41 casos y 9 con `@playwright` con 11 casos. Las specs 005, 014, 015 y 020 pierden 25 escenarios que nombran las tarjetas, la rejilla o su leyenda, y otros 13 reciben un cambio fechado.
- **Datos.** Solo los exports de `tests/datos_inventados/`, la API simulada del Front (`e2e/api_simulada.ts`) y una respuesta simulada nueva de seis PI, de 4.1 a 5.3, con descripciones del catálogo AMB-2026 de V1_03 y cifras inventadas.
- **Skills.** `redaccion-ieee-q1` para la prosa de los documentos, `ui-con-nombre` y `ui-ux-pro-max` para el MASTER.md y cada pantalla, y `superpowers:test-driven-development` para cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | La descripción sale de `abet.pi` del plan de la carga, y el panel copia las cifras de la ruta 13 con las mismas funciones que la tabla, sin calcular ninguna (FR-118) |
| II · Privacidad por diseño y solo datos inventados | La descripción es texto del catálogo, ningún texto nuevo trae un nombre, un correo ni un código de estudiante (FR-121), y la respuesta de seis PI es inventada |
| III · Toda carga es atómica y trazable | No cambia la carga, la constancia ni el R-17 (SC-092) |
| IV · Las reglas son datos versionados y lo provisional se ve | El texto provisional sale en las mismas condiciones, bajo la tabla y en cada bloque de cifras, sin el recuadro (J-161) |
| V · Contrato, historias auditadas y prueba antes de desplegar | 14 candidatas en dos rondas de tres lentes y un crítico, reglas y retiros fechados antes del código, y una prueba que falla primero por escenario |
| VI · Capas y privilegio mínimo | No hay dependencias nuevas, ni permisos ni consultas fuera de la ruta 13 |

## Decisiones de arquitectura tras la auditoría

Las decisiones AD-310 a AD-316, AD-318 a AD-320 y AD-322 están en `spec.md` con su veredicto. Este plan suma cuatro de ejecución.

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-323 | Los retiros y los cambios fechados de los `.feature` de las specs 005, 014, 015 y 020 van en el PR de esta spec y no en la rama `feat` | Todos los escenarios que cambian son de `@delegado_a_vitest` o de `@playwright`, así que pytest-bdd no los ata y la suite del Back sigue en verde antes del código |
| AD-324 | El Back sale antes que el Front, y el Front trata `descripcion_pi` como opcional | Con el Back anterior el panel queda como hoy (FR-111), así que el orden de publicación no rompe P4 |
| AD-325 | Las pruebas que llenan varios PI, en Vitest y en Playwright, eligen la pestaña de cada PI antes de escribir, y los paneles ocultos se buscan con `{ hidden: true }` solo donde la prueba lo pide | Testing Library y Playwright excluyen de `getByRole` los elementos ocultos, y `fill` falla sobre un campo oculto |
| AD-326 | La versión sale primero en la vista previa de `develop` y llega a Production después de que Jefferson la revise con Claudia | El pedido es de la coordinación y cambia la pantalla que más usa el profesor |

> **Cambio del 2026-12-11 (J-181).** AD-326 pedía la revisión de Jefferson con Claudia en la vista previa de `develop` antes de Production. Los cuatro pedidos del 2026-12-11 son los cambios de esta spec más J-181, así que la spec sale a Production con el Front 0.12.0 y el Back 0.11.1 sin esperar esa revisión. No hay una decisión de arquitectura nueva.

## Project Structure

```text
ABET-ULIMA-Back/specs/021-p4-tabla-y-pestanas/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/descripcion_del_pi.feature  tabla_sola.feature  pestanas_por_pi.feature
  aceptacion/cifras_junto_a_la_escritura.feature  columna_centrada.feature  documentos.feature
  aceptacion/barra_del_logro.feature (nuevo, 2026-12-11, J-181)
ABET-ULIMA-Back/
  app/rutas/resultados.py
  tests/test_api_indicadores.py  tests/aceptacion/pasos/test_alumnos_para_la_meta_feature.py
  tests/aceptacion/pasos/test_descripcion_del_pi_feature.py (nuevo)  tests/aceptacion/pasos/test_lectura_gherkin_es.py
  specs/features/mejora/mejora.spec.md  specs/features/resultados/resultados.spec.md
  specs/005, 014, 015 y 020/aceptacion/ (retiros y cambios fechados)  specs/011, 015 y 020/spec.md (notas fechadas)
ABET-ULIMA-Front/
  src/componentes/ComoVaSuSeccion.tsx  AnalisisPorIndicador.tsx  TarjetaDeLaMeta.tsx (se borra)
  src/servicios/mejora.ts  meta.ts  src/App.tsx  src/pantallas/Ingreso.tsx  ActivarCuenta.tsx
  tests/spec021/ (nuevo)  tests/spec005, spec014, spec015 y spec020 (pruebas que se retiran o reescriben)
  e2e/api_simulada.ts  e2e/p4_pestanas.spec.ts (nuevo)  e2e/ancho_estable.spec.ts  e2e/humo*.spec.ts
  docs/03-api/contrato.md  docs/01-arquitectura/frontend.md  docs/capacitacion/guia_ambiental.md  guia_quimica.md
  design-system/abet-ulima/MASTER.md
```

## Pruebas del Front que se retiran o se reescriben

Cada prueba que afirma una tarjeta, la rejilla, su leyenda o la franja como recuadro se borra junto con su escenario retirado, o se reescribe con el paso nuevo del escenario enmendado. La cifra de partida de `npm test` y de `npx playwright test` se mide en `develop` antes del cambio, y `audit.md` lista cada prueba retirada con su escenario (SC-091).

| Archivo | Qué cambia |
| --- | --- |
| `tests/spec015/respuesta_de_la_meta.test.tsx` | Quedan solo las pruebas del orden de la sección, y salen las de las tarjetas y la rejilla |
| `tests/spec015/alumnos_que_no_cuentan.test.tsx` | El aviso va antes de la tabla, y la prueba de los alumnos sin evidencia pasa al panel en `tests/spec021/` |
| `tests/spec015/meta.test.ts` y `tests/spec015/comun.tsx` | Salen los casos de `cuadritosDe()` y de las funciones de `meta.ts` que quedan sin uso, y `fraseDeAlumnos` y `alumnosSinEvidencia` siguen |
| `tests/spec020/leyendas.test.tsx` | Sale la leyenda de los cuadritos y sigue la del semáforo |
| `tests/spec020/respuesta_de_la_meta.test.tsx` | Salen las cinco pruebas retiradas, y las del singular, los sin evidencia y el aviso pasan al panel y a la tabla |
| `tests/spec020/nivel_y_siglas.test.tsx` | La glosa queda solo en el encabezado de la tabla, con el título nuevo del escenario |
| `tests/spec020/documentos.test.ts` | La guía de Ambiental y el MASTER.md sin la tarjeta ni la rejilla |
| `tests/spec020/franja_y_hallazgos.test.tsx` y `tests/spec005/semaforo.test.tsx` | El texto provisional se busca bajo la tabla y no en un recuadro |
| `tests/spec014/identidad_visual.test.tsx` | Sale la franja de `ComoVaSuSeccion` de la lista de bordes |
| `tests/spec013/guia_del_profesor_ambiental.test.ts` y `tests/spec017/guias_docentes.test.ts` | Cotejan la guía nueva con el código |
| `tests/spec005/declaracion.test.tsx` y `tests/spec017/p4_clasifica.test.tsx` | Las pruebas que llenan varios PI eligen la pestaña de cada uno (AD-325) |
| `tests/ancho_estable.test.tsx` y `e2e/ancho_estable.spec.ts` | La columna de P1 a P7 y P11 va centrada, y la cabecera y el menú no se mueven |
| `e2e/meta_de_la_seccion.spec.ts`, `e2e/visual.spec.ts`, `e2e/precarga.spec.ts` y `e2e/identidad_ulima.spec.ts` | Salen las tarjetas y la rejilla de P4, y P6 sigue igual |
| `e2e/humo.spec.ts`, `e2e/humo_ambiental.spec.ts`, `e2e/humo_csv.spec.ts`, `e2e/humo_zip.spec.ts` y `e2e/clasificacion_p4.spec.ts` | Los humos que declaran eligen la pestaña de cada PI, y el de Química sigue sin pestañas |

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Capturas y pedidos, inventario de P4, candidatas, dos rondas de auditoría, spec, `.feature` y plan | T220 a T222 |
| 1 · Contrato | Registro de los `.feature`, reglas BR, retiros y cambios fechados en las specs del Back, y documentos, guías y MASTER.md en el Front | T230 a T233 |
| 2 · Base | No aplica, la spec no cambia la base, las vistas ni las migraciones | |
| 3 · Back | Pruebas primero y después `descripcion_pi` en la ruta 13 | T240 a T242 |
| 4 · Front | Pruebas primero y después la tabla sola, la descripción, las pestañas, el estado, las cifras y el centrado | T250 a T259 |
| 5 · Pruebas | Suites, R-17 y R-18 sin cambios, matriz, medida de la región, capturas y humo | T260 a T266 |
| 6 · Auditoría | `audit.md` con historia, escenario, prueba y resultado | T270 |
| 7 · Despliegue | PR, fusión, vista previa y, después de la revisión de Jefferson, Production | T280 a T282 |

## Estimación y fecha

La suma de `tasks.md` da unas 18 horas de trabajo de agente después de esta spec, la mayor parte en el Front (unas 10 horas). La vista previa de `develop` se publica cuando terminan las fases 3 a 6, y Production espera la revisión de Jefferson con Claudia (AD-326). La spec no promete una hora de Production.

## Riesgos

- **Pruebas que buscan elementos ocultos.** Al pasar a pestañas, cada prueba que hoy llena los campos de varios PI falla hasta elegir la pestaña. AD-325 lo resuelve en las mismas tareas que cambian la pantalla.
- **Guardado al cambiar de pestaña.** Safari y Firefox de macOS no enfocan un botón con el clic, así que la salida de foco del campo no siempre ocurre. El cambio de pestaña llama al guardado pendiente sin esperar la pausa (FR-115).
- **Funciones compartidas con P6.** `fraseDeAlumnos` y `alumnosSinEvidencia` siguen en `meta.ts` porque P6 y el panel las usan, y solo se borran las funciones que quedan sin uso (AD-315).
- **Contraste y foco de las pestañas.** El estado escrito y el borde de la pestaña elegida se miden contra su fondo, contra el relleno vecino y con colores forzados, no solo contra el blanco.
- **Cupo de Vercel.** IQBF comparte el cupo de despliegues, así que la vista previa y Production se publican cuando el cupo alcanza para el Back y el Front.
