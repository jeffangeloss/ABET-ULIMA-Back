# Implementation Plan: Precarga visual de las pantallas de lista

**Branch**: `docs/019-precarga-visual` del Back (spec) y `feat/019-precarga-visual` del Front (implementación), las dos nacidas de `develop` | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

## Summary

El profesor y la coordinación ven sus datos en una sola espera de red al abrir la aplicación o al ingresar, una pantalla de lista ya vista en la pestaña aparece al instante al volver y la primera espera de P2, P5, P6 y P7 muestra un esqueleto con la forma de sus tarjetas. Todo el cambio vive en el Front. `src/servicios/api.ts` suma una época de los datos que sube con cada escritura y cada 401, un servicio nuevo `src/servicios/precarga.ts` guarda en la memoria de la pestaña las respuestas de la ruta 4, la 8, la 12 y la 17 por periodo, App las pide junto con la ruta 2 y la 18, y un componente nuevo `Esqueleto` reemplaza a `Espera` en las pantallas de lista. El Back recibe solo la spec y las enmiendas fechadas de las specs 007 y 008, de la spec viva del periodo y del índice de specs, y su código, su base y el contrato de las rutas no cambian.

## Technical Context

- **Front.** React 19, Vite 8, Tailwind 4 con los tokens de ADR-013, Vitest y Playwright. Nacen `src/servicios/precarga.ts`, un servicio de la cookie compañera, `src/componentes/Esqueleto.tsx`, un gancho de datos recordados para las pantallas, `tests/spec019/` y un humo con Playwright. Cambian `src/servicios/api.ts`, `src/App.tsx`, `src/servicios/secciones_del_profesor.ts`, `src/pantallas/MisSecciones.tsx`, `Cargas.tsx`, `MisLogros.tsx` y `Avance.tsx`, `tests/preparar.ts`, `e2e/api_simulada.ts` y las pruebas existentes que lista FR-096.
- **Back.** Sin código. Cambian `specs/019-precarga-visual/` (nueva), las enmiendas fechadas de `specs/007-experiencia-por-cuenta/spec.md` y `aceptacion/siguiente_paso.feature`, de `specs/008-ciclo-quimica-industrial/aceptacion/sistema_visual.feature`, de `specs/features/periodo/periodo.spec.md` y la fila de `specs/README.md`. `tests/aceptacion/pasos/test_lectura_gherkin_es.py` registra los siete `.feature` de la 019 con su conteo (T110).
- **Base.** Ninguna migración, tabla, control ni rol nuevo. Neon sigue en el plan Free con 0,25 CU (unidades de cómputo) y el sueño de 5 minutos (J-133).
- **Pruebas.** 61 escenarios con 84 casos en siete `.feature`, todos con `@delegado_a_vitest`, que prueba Vitest en `tests/spec019/` con `simularApi` y compuertas. El humo con Playwright mide lo que jsdom no calcula, que es el alto reservado, el desborde a 375 y 1100 px y la ausencia de `Espera` en cada render. La suite de partida del Front en 099b769 da 998 pruebas aprobadas y 1 pendiente con «npm run build && npx vitest run».
- **Datos.** Solo datos inventados, con correos de `example.invalid` (`docente410`, `docente411`, `coordinacion` y `coordinacion.curso`) y las secciones 410 y 411.
- **Variables.** Ninguna nueva.
- **Skills.** `ui-con-nombre` y `ui-ux-pro-max` revisan el MASTER.md del Front para el Esqueleto antes del código (T113), y `superpowers:test-driven-development` guía cada tarea de código, con la prueba vista en rojo antes del cambio.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | La memoria de la pestaña es una copia de lo que la API respondió en la misma época, nunca una fuente. Cada montaje vuelve a pedir lo que dibuja desde la memoria, y toda escritura y todo 401 dejan la copia sin valor (AD-255 y AD-256) |
| II · Privacidad por diseño y solo datos inventados | La memoria vive solo en una variable del módulo, se vacía al salir, al ingresar, al activar y con el 401, `leer()` exige la cookie compañera y el preflight del Front prohíbe el almacenamiento del navegador en `src/` (AD-265 y AD-268). Una respuesta tardía de otra cuenta se descarta por época. Las pruebas usan solo `example.invalid` |
| III · Toda carga es atómica y trazable | No hay carga de datos en esta spec. La subida invalida la memoria salga como salga, así que P2 nunca dibuja un estado anterior a una subida (US-193) |
| IV · Las reglas de la carrera son datos versionados y lo provisional se ve | La spec no toca reglas de la carrera. Las decisiones abiertas D-88 a D-90 y J-133 a J-137 llevan su valor provisional en la spec |
| V · Contrato, historias auditadas y prueba antes de desplegar | 14 candidatas auditadas por tres lentes, el crítico de arquitectura y el crítico de completitud, el contrato de las rutas sin cambio con su nota en `docs/03-api/contrato.md` antes del código, pruebas que se ven fallar, mutantes que deben fallar y un humo con Playwright como puerta de la publicación |
| VI · Capas y privilegio mínimo | `api.ts` sigue siendo la única puerta HTTP, `precarga.ts` no llama a `fetch` y ninguna pantalla pide rutas fuera de lo que su rol ya pedía (FR-093). El Back no cambia permisos ni rutas |

## Project Structure

```text
ABET-ULIMA-Back/specs/019-precarga-visual/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/arranque_y_llegada.feature  p2_en_paralelo.feature  memoria_de_la_pestana.feature
  aceptacion/memoria_que_se_vacia.feature  precarga_del_menu.feature  esqueleto_p2.feature  esqueleto_p5_p6_p7.feature
ABET-ULIMA-Back/
  specs/007-experiencia-por-cuenta/spec.md  aceptacion/siguiente_paso.feature
  specs/008-ciclo-quimica-industrial/aceptacion/sistema_visual.feature
  specs/features/periodo/periodo.spec.md  specs/README.md
  tests/aceptacion/pasos/test_lectura_gherkin_es.py
ABET-ULIMA-Front/
  src/servicios/api.ts  src/servicios/precarga.ts (nuevo)  servicio de la cookie compañera (nuevo)
  src/servicios/secciones_del_profesor.ts  src/App.tsx
  src/componentes/Esqueleto.tsx (nuevo)  gancho de datos recordados (nuevo)
  src/pantallas/MisSecciones.tsx  Cargas.tsx  MisLogros.tsx  Avance.tsx
  tests/preparar.ts  tests/spec019/ (nuevo, un archivo por historia)  pruebas existentes de FR-096
  e2e/api_simulada.ts  humo de la precarga en e2e/ (nuevo)
  docs/01-arquitectura/frontend.md  docs/00-vision/adr/ADR-004-sesion-propia-mismo-origen.md
  docs/03-api/contrato.md  docs/specs/feature-index.md  design-system/abet-ulima/MASTER.md
```

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Pedido y medición, candidatas, auditoría, decisiones del líder, spec y `.feature` | T100 a T102 |
| 1 · Contrato y documentos | Registro de los `.feature`, enmiendas fechadas del Back, notas del contrato y de la arquitectura del Front y MASTER.md | T110 a T114 |
| 2 · Servicios del Front | Época de los datos en `api.ts`, cookie compañera, `precarga.ts`, P2 en paralelo y el reinicio de las pruebas | T120 a T124 |
| 3 · App y pantallas | Precarga del arranque y de la llegada, vaciado, gancho de datos recordados con su política de error y precarga del menú | T130 a T134 |
| 4 · Esqueleto y humo | Componente Esqueleto en P2, P5, P6 y P7, retraso por ruta en la API simulada y el humo a 375 y 1100 px | T140 a T142 |
| 5 · Pruebas | Enmiendas de las pruebas existentes, suites del Front y del Back, matriz de cumplimiento y revisión con mutantes | T150 a T153 |
| 6 · Publicación y verificación | PR del Front y de la spec, verificación en Preview, versión y verificación en Production | T160 a T164 |
| 7 · Cierre | `audit.md` y la verificación fechada de la spec viva | T170 y T171 |

## Estimación y fecha

Unas 32,05 horas de trabajo en total, sumadas en `tasks.md`, de las cuales 3 son de las historias P2 (US-194 y US-196). Las historias P1 caben en tres sesiones de trabajo y las P2 en media más, y la publicación espera la verificación en Preview. La fecha de Production no se promete hasta que las suites y el humo pasan, porque la versión y la publicación las decide el líder con Jefferson.

## Orden de construcción

1. US-191 antes que US-190, porque sin la ruta 4 y la 8 en paralelo dentro de `seccionesDelProfesor` la precarga de P2 repetiría la serie.
2. US-193 antes que US-192 y US-194, porque los lectores necesitan la época y los puntos de vaciado. Una memoria sin vaciado entre cuentas filtra datos de una sesión a la siguiente, así que US-192 no se publica sin US-193.
3. US-195 antes que US-196, porque fija el contrato del componente.
4. El humo con Playwright al final de la fase 4, cuando las cuatro pantallas ya esperan con su esqueleto.

## Orden de publicación

El Back no cambia código, así que la publicación es solo del Front. La CI del Back clona la rama del Front del mismo nombre y, si no existe, `develop`. Como la rama de la spec se llama `docs/019-precarga-visual` y la del Front `feat/019-precarga-visual`, la matriz de cumplimiento del PR de la spec corre contra `develop` del Front, que tiene los mismos títulos de prueba, y la del PR del Front la corre la CI del Front.

1. La rama del Front en su PR hacia `develop`, con su CI en verde (T160).
2. El PR de la spec hacia `develop` del Back, con la matriz de cumplimiento en verde (T161).
3. La verificación en Preview con la API de develop (T162).
4. La versión y la publicación del Front en Production, que hace el líder (T163).
5. La verificación en Production (T164) y, al final, `audit.md` (T170).

## Decisiones de arquitectura de la auditoría

Las decisiones AD-253 a AD-271 viven en `spec.md` con su veredicto. Las tres CAMBIAR del crítico (AD-255, AD-256 y AD-261) se aplican tal cual, la DUDOSA (AD-264) queda fuera como D-88 y las SE_SOSTIENE se aplican con sus condiciones. El diseño que se implementa es el del archivo de decisiones del líder del 2026-12-10, que resume `revision-historias.md` en «Decisiones resueltas por la auditoría».

## Riesgos

- **Tamaño de las respuestas de la coordinación.** No está medido el tamaño de la ruta 8 y de la 12 de una coordinación de carrera, que la precarga del menú pide sin abrir P5 ni P6.
- **Instancias frías de Vercel.** Cuatro peticiones simultáneas en frío podrían despertar varias instancias en lugar de reutilizar una, y el arranque podría tardar más que en serie. La verificación en Production lo mide (T164) y, si pasa, el resultado se anota en `audit.md`.
- **Neon dormida.** La precarga no quita el despertar de la base tras 5 minutos sin uso, que la medición del 2026-12-10 no separa. La opción 4 queda en J-133.
- **401 tardío de la cookie vencida.** Con la regla de J-135, un 401 tardío de una precarga del arranque vacía la memoria de un ingreso posterior. Solo obliga a volver a pedir.
- **Reanuncio del conteo de P7.** Una actualización que cambia el conteo lo reanuncia por su `role="status"` (AD-266).
- **Pruebas inestables.** Las listas exactas de llamadas de las pruebas existentes pasan o fallan según el momento con la precarga del menú, y se reescriben en T150.
- **Contaminación entre pruebas.** Una variable del módulo vive entre las pruebas de un archivo, y `olvidarPrecarga()` en el `afterEach` de `tests/preparar.ts` la vacía (T124).
- **Simulador de e2e.** La API simulada responde la ruta 17 a cualquier cuenta y arma su clave sin la consulta, así que el 403 del profesor se prueba solo en Vitest y el periodo se distingue solo en `pedidas`.
- **Preflight del Front.** Un comentario que nombre el almacenamiento del navegador en `src/` tumba el hook y la CI (`scripts/preflight.sh:292-308`).

## Pruebas y especificaciones existentes que cambian

| Qué | Cambio |
| --- | --- |
| `specs/007-experiencia-por-cuenta/spec.md` (US-59, escenario 5, y FR-002) y `aceptacion/siguiente_paso.feature:74-79` | Enmienda fechada del 2026-12-10. La ruta 8 sale junto con la 4 y se ignora sin secciones. El título «Sin secciones asignadas, P2 dice a quién acudir y no pide la ruta 8» no cambia |
| `specs/008-ciclo-quimica-industrial/aceptacion/sistema_visual.feature:47-55` y `:130` | Enmienda fechada. Las filas «esperando» de P2, P5 y P7 pasan al esqueleto, con su región `status` y el texto de espera para el lector de pantalla. Los títulos no cambian |
| `specs/008-ciclo-quimica-industrial/cumplimiento.md:212` y `cumplimiento_razones.toml:94` | Sin cambio. Reproducen el título del escenario, que no cambia, y la matriz los regenera igual con `--comprobar` |
| `specs/features/periodo/periodo.spec.md:82` | Nota fechada de la precarga sin periodo y del alias del vigente |
| `tests/spec008/sistema_visual.test.tsx:151-178` y el escenario de movimiento reducido | P2, P5 y P7 «esperando» buscan el esqueleto con `role="status"` y su texto, sin `data-componente="espera"`, con el mismo título |
| `tests/pantallas/MisSecciones.test.tsx:96-104` | Con la ruta 4 vacía, la lista de llamadas suma la ruta 8, con el mismo título |
| `tests/pantallas/MisSecciones.test.tsx:231`, `tests/pantallas/Avance.test.tsx:131-132` y `tests/spec008/avance_del_curso.test.tsx:36-60` | Las listas exactas de llamadas se reescriben para la precarga del menú |
| `tests/spec008/periodo_elegido.test.tsx:89-93` y `tests/spec005/navegacion.test.tsx:82` | Siguen con la revalidación en cada montaje, y se revisan con el esqueleto y su texto en `sr-only` |
| `tests/spec011/revision_app.test.tsx:15-42` | StrictMode con la eliminación de pedidos duplicados, que debe seguir pasando |
| `tests/App.test.tsx:4`, `:379-386` y `:419` | La importación de `haySesionMarcada` sigue por la reexportación, `main` sigue vacío y el arranque sin fragmento sigue pidiendo solo la ruta 2 y la 18 |
| `tests/spec018/respuestas_tardias.test.tsx:37-58` | Arranca en `#/secciones` y no mapea la ruta 4 ni la 8, así que suma esas rutas o acepta la precarga callada |
| `tests/spec014/identidad_visual.test.tsx:376` | Sin cambio, porque el esqueleto usa solo `motion-safe:animate-pulse` |

## Contrato de la API que copia el Front

Las rutas 1 a 28 no cambian. La nota fechada de `docs/03-api/contrato.md` dice que desde la spec 019 el Front pide la ruta 4, la 8, la 12 o la 17 junto con la ruta 2 y la 18 al arrancar y al ingresar, que puede pedir las de su menú en segundo plano tras la llegada, que la memoria de JavaScript de la pestaña no es una caché HTTP y que `Cache-Control: no-store` sigue en toda respuesta de `/api`.
