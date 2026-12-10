# Tasks: Precarga visual de las pantallas de lista

**Input**: spec.md, plan.md · **Estado al 2026-12-10**: spec aprobada por Jefferson en el chat («hazlo, implementa los tres primeros»), con la implementación en `feat/019-precarga-visual` del Front. Las decisiones D-88 a D-90 y J-133 a J-137 son de Jefferson, y T102 se las informa. Cada tarea lleva su estimación en horas, que suma 32,05, de las cuales 3 son de las historias P2.

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front y `[Jefferson]` marca lo que solo él decide o hace. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar, y cada prueba de un caso que no debe pasar lleva un mutante que debe fallar. Ninguna tarea escribe en git un correo real, un nombre real ni una credencial. El número de la tarea sigue a su fase por decenas, y las horas son una estimación de trabajo sin contar la espera de las decisiones de Jefferson.

## Fase 0 · Descubrimiento

- [x] T100 Pedido de Jefferson del 2026-12-10 y medición de los tiempos de Production desde Lima con `curl` y la API de Neon en modo de lectura, fuera de git · 2026-12-10
- [x] T101 Candidatas C-185 a C-198, auditoría con tres lentes, el crítico de arquitectura y el crítico de completitud, decisiones del líder, spec, plan, tareas y siete `.feature` · 2026-12-10
- [ ] T102 [Jefferson] Informar a Jefferson de D-88 a D-90 y de J-133 a J-137, con el costo del plan Launch de Neon de J-133. La implementación avanza con los valores provisionales sin esperar un sí · 0,1 h

## Fase 1 · Contrato y documentos

- [ ] T110 [Back] Registro de los siete `.feature` de la 019 en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con el conteo de 61 escenarios y 84 casos, todos con `@delegado_a_vitest` [US-190..US-196] · 0,5 h
- [x] T111 [Back] Enmiendas fechadas del 2026-12-10 de la spec 007 (US-59 escenario 5, FR-002 y `siguiente_paso.feature:74-79`), de la spec 008 (`sistema_visual.feature:47-55` y `:130`), de `specs/features/periodo/periodo.spec.md:82` y la fila de la 019 en `specs/README.md`, sin cambiar títulos de escenarios, con `cumplimiento.md:212` y `cumplimiento_razones.toml:94` revisados [US-191] [US-195] [US-196] · 0,5 h · 2026-12-10
- [ ] T112 [Front] Notas fechadas en `docs/01-arquitectura/frontend.md` (línea 475 y la ruta 18 «una vez por sesión y antes de P2»), en `docs/00-vision/adr/ADR-004-sesion-propia-mismo-origen.md:88-90` (el arranque también precarga y una cookie vieja cuesta además el 401 de esas rutas) y en `docs/03-api/contrato.md` (las rutas no cambian, el orden de los pedidos y la memoria de JavaScript que no es una caché HTTP), antes del código, sin nombrar en comillas invertidas un archivo que todavía no exista, porque `tests/spec011/documentacion_frontend.test.ts` lo rechaza [US-190] [US-192] [US-193] · 1 h
- [ ] T113 [Front] Revisión del MASTER.md con `ui-con-nombre` y `ui-ux-pro-max` para la pieza Esqueleto generalizada (líneas 65 y 77), con `Espera` solo en P4, P8 a P10 y P11, sin tokens, colores ni sombras nuevos, a 375 y 1100 px, y el ámbito de `ADR-013:8` [US-195] [US-196] · 0,75 h
- [ ] T114 [Front] Entrada de la 019 en `docs/specs/feature-index.md` · 0,1 h

## Fase 2 · Servicios del Front

- [ ] T120 [Front] [P1] Pruebas y después la época de los datos en `src/servicios/api.ts` (`epocaDeLosDatos()` y `alInvalidar(oyente)`), las opciones `{ avisar, invalida }` de `pedir` con la compatibilidad de las llamadas posicionales, la subida de la época en el `finally` de toda petición no GET y con todo 401, `invalida: false` en `guardarBorrador` y `consultarEnlace`, la subida al confirmar `iniciarSesion` y `activarCuenta`, `avisar` opcional en `listarSecciones`, `listarCargas`, `obtenerResultados` y `obtenerAvance`, y `avisarVencimiento(detail, generacion)` [US-193] · 2,5 h
- [ ] T121 [Front] [P1] `haySesionMarcada` en un servicio de la cookie compañera, reexportada desde `src/App.tsx` para `tests/App.test.tsx:4` [US-193] · 0,5 h
- [ ] T122 [Front] [P1] Pruebas y después `src/servicios/precarga.ts` con los recursos cerrados, la clave `${recurso}|${periodo ?? ''}`, `fijarVigente`, las entradas en curso con su época, el guardado condicionado a la época y al `periodo` del cuerpo en la 12 y la 17, el borrado al rechazar, la regla de frescura, `leer` con `haySesionMarcada`, `avisarVencimiento` para el 401 de una promesa silenciosa, `alInvalidar`, `olvidarPrecarga` y `recursosDelFragmento`, `recursosDeLlegada` y `recursosDelMenu`, sin nombrar el almacenamiento del navegador ni llamar a `fetch` [US-190] [US-192] [US-193] · 3 h
- [ ] T123 [Front] [P1] Pruebas y después la ruta 4 y la 8 a la vez en `src/servicios/secciones_del_profesor.ts`, con la 8 en `.catch(() => [])` adjunto al crearla e ignorada si la 4 viene vacía, y la coordinación sin la 8 [US-191] · 0,75 h
- [ ] T124 [Front] [P1] `olvidarPrecarga()` en el `afterEach` de `tests/preparar.ts` [US-193] · 0,25 h

## Fase 3 · App y pantallas

- [ ] T130 [Front] [P1] Pruebas y después la precarga del arranque en `src/App.tsx` junto a `sesionActual()` y `listarPeriodos(false)`, sin cancelarla en la limpieza del efecto, y `fijarVigente(p.vigente)` antes de `setEstadoPeriodo`, con `main` vacío mientras responden la ruta 2 y la 18 [US-190] · 1,5 h
- [ ] T131 [Front] [P1] Pruebas y después la precarga de la llegada en `alIngresar`, después del `if` de `retenido`, y en `alActivar`, con la ruta 18 una sola vez [US-190] · 1 h
- [ ] T132 [Front] [P1] Pruebas y después `olvidarPrecarga()` en `salir()` y en el oyente del 401 de App [US-193] · 0,5 h
- [ ] T133 [Front] [P1] Pruebas y después el gancho de datos recordados en P2, P5, P6 y P7, con todas las claves de la pantalla en la misma época, la política de error (0, 429 y 5xx mantienen, otro 4xx borra con su detail y el 401 va a P1), el reemplazo sin mover el foco y la coordinación sin la 8 en P2 [US-192] · 3 h
- [ ] T134 [Front] [P2] Pruebas y después la precarga del menú desde App al resolver la llegada, con `setTimeout(…, 0)`, una vez por `${epoca}|${periodo}` y sin rutas de P8 a P10 [US-194] · 1,5 h

## Fase 4 · Esqueleto y humo

- [ ] T140 [Front] [P1] Pruebas y después `src/componentes/Esqueleto.tsx` con las formas de P2 del profesor y de la coordinación, `role="status"`, `aria-busy="true"`, `data-componente="esqueleto"`, el texto en `sr-only`, cajas `aria-hidden` y `motion-safe:animate-pulse`, y su uso en P2 [US-195] · 2 h
- [ ] T141 [Front] [P2] Pruebas y después las formas de P5, P6 y P7 y su uso en `Cargas.tsx`, `MisLogros.tsx` y `Avance.tsx`, con los textos de espera de hoy [US-196] · 1,5 h
- [ ] T142 [Front] [P1] Retraso por ruta en las opciones de `e2e/api_simulada.ts` y un humo con Playwright que recarga `#/secciones` con la cookie compañera, afirma sobre el conjunto de `pedidas` sin duplicados que las rutas 2, 18, 4 y 8 salieron antes de la primera respuesta, cuenta con un observador de mutaciones que ningún render muestra `[data-componente="espera"]`, vuelve a P2 desde P5 sin esqueleto y mide a 375 y 1100 px que no hay desborde horizontal y que el esqueleto reserva el alto de la tarjeta, con capturas fuera de git [US-190] [US-192] [US-195] [US-196] · 2,5 h · Enmienda del 2026-12-10 (revisión de la spec 019). El retraso por ruta es una compuerta (`retener` y `soltar`), y el humo mide también P5, P6 y P7 y emula `forced-colors: active` en P2 (FR-097)

## Fase 5 · Pruebas

- [ ] T150 [Front] [P1] Enmiendas fechadas de las pruebas existentes de FR-096 (`tests/spec008/sistema_visual.test.tsx:151-178`, `tests/pantallas/MisSecciones.test.tsx:96-104` y `:231`, `tests/pantallas/Avance.test.tsx:131-132`, `tests/spec008/avance_del_curso.test.tsx:36-60`, `tests/spec008/periodo_elegido.test.tsx:89-93`, `tests/spec005/navegacion.test.tsx:82`, `tests/spec011/revision_app.test.tsx:15-42`, `tests/App.test.tsx:379-386` y `:419` y `tests/spec018/respuestas_tardias.test.tsx:37-58`), sin cambiar ningún título [US-190..US-196] · 2 h · Enmienda del 2026-12-10 (revisión de la spec 019). La lista real es la de la enmienda de FR-096, con `tests/spec009/resumen_del_curso.test.tsx` y `tests/pantallas/MisLogros.test.tsx`, y los otros cinco archivos pasan sin cambio
- [ ] T151 [Front] Suite de Vitest y compilación («npm run build && npx vitest run») contra la de partida (998 aprobadas y 1 pendiente), los humos existentes, el humo nuevo y el preflight del Front [US-190..US-196] · 0,75 h
- [ ] T152 [Back] Suite del Back, `scripts/preflight.sh`, `scripts/probar_preflight.sh` y `scripts/matriz_cumplimiento.py --comprobar --front` contra la rama del Front, sin cambiar títulos de escenarios ni de pruebas · 0,5 h
- [ ] T153 [Front] Revisión del diff por otro proveedor con los mutantes de FR-095 (sello de época quitado, mapa de entradas en curso sin vaciar y opción `invalida` ignorada), que deben hacer fallar sus pruebas · 1 h · Enmienda del 2026-12-10 (revisión de la spec 019). Los mutantes que aplican son los de la enmienda de FR-095, porque el sello solo y el mapa sin vaciar solo sobreviven por el control redundante de la época al leer

## Fase 6 · Publicación y verificación

- [ ] T160 [Front] Empujar `feat/019-precarga-visual` y abrir su PR hacia `develop`, con la CI del Front en verde · 0,25 h
- [ ] T161 [Back] Empujar `docs/019-precarga-visual` y abrir el PR de la spec hacia `develop`, con la matriz de cumplimiento en verde · 0,1 h
- [ ] T162 [Front] Verificación en Preview con la API de develop y una cuenta de prueba de `example.invalid`. La recarga de `#/secciones` muestra en las herramientas de red las rutas 2, 18, 4 y 8 en paralelo, P2 aparece sin el aviso naranja, volver a P2 desde P5 no muestra el esqueleto, y salir e ingresar con otra cuenta de prueba no muestra la sección anterior [US-190] [US-192] [US-193] [US-195] · 1 h
- [ ] T163 [Front] Versión y publicación del Front en Production, que hacen el líder y Jefferson con el CHANGELOG, la VERSION y la MEMORIA · 0,75 h
- [ ] T164 [Front] Verificación en Production sin escribir credenciales en git, con la recarga de `#/secciones` en las herramientas de red, el tiempo hasta el primer dibujo de P2 frente a la medición del 2026-12-10 y la comprobación de que las peticiones simultáneas en frío no tardan más que en serie [US-190] [US-195] · 0,5 h

## Fase 7 · Cierre

- [ ] T170 [Back] `audit.md` con historia, escenario, prueba y resultado de los siete `.feature`, la verificación en Preview y en Production, los mutantes de T153 y lo que no se verificó [US-190..US-196] · 1,5 h
- [ ] T171 [Back] Verificación fechada en `specs/features/periodo/periodo.spec.md` y entrada final de `MEMORIA.md` · 0,25 h
