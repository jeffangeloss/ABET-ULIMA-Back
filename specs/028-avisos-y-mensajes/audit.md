# Auditoría de las historias de la entrega 1 de la spec 028, «Avisos y mensajes»

Este archivo cruza cada escenario de la entrega 1 de la spec 028 (US-384 a US-391) con su prueba y su resultado. Los ocho `.feature` de la entrega 1 contienen 102 escenarios, 52 con pasos de pytest-bdd en el Back, 48 delegados a Vitest en el Front y 2 de `@playwright`. Los siete `.feature` de la entrega 2 (US-392 a US-398, ABET-18) quedan fuera de este archivo y esperan su propia auditoría. El código está en `develop` desde el 2026-12-24, con el Back en 5ecd190 (PR #227) y el Front en b516cec (PR #209). La auditoría la hace QA ABET en solo lectura, sin cambiar código ni base.

## Corridas del 2026-12-24

| Comando | Resultado |
| --- | --- |
| `ABET_FRONT_RAIZ=<Front b516cec> uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_avisos_028_feature.py tests/test_api_avisos_028.py tests/test_rutas_protegidas.py tests/test_permisos.py --cucumberjson=<informe>` en el Back de 5ecd190, con la base desechable de las pruebas | 225 aprobadas en 52,8 s, que incluyen los 52 escenarios del Back con las filas de sus esquemas. |
| `npx vitest run tests/spec028 tests/spec025 --reporter=json --outputFile=<informe>` del Front (b516cec) | 408 aprobadas, 0 fallidas y 0 pendientes en 37 archivos: 13 de `tests/spec028`, con los 48 escenarios delegados, y 24 de `tests/spec025`, que el panel compara con «Mi siguiente paso». |
| `uv run --frozen --no-build python -I scripts/matriz_cumplimiento.py --front <Front b516cec> --comprobar` | 32 historias, 242 escenarios, 195 reglas, 9 escenarios pendientes con su razón y 0 huecos, antes y después de los cambios de este archivo. La matriz cubre las specs 007 y 008, así que `cumplimiento.md` no cambia. |
| Humo con Playwright, `HUMO_028=1 npx playwright test e2e/humo_028.spec.ts --project=otros` sobre `bash scripts/api_local.sh --sin-https --humo-025` del Back (5ecd190) y el `vite build` del Front en `fd42166`, a 375x812 y a 1100 px (T974, rama `test/028-humo-avisos` del Front, dda1163) | 31 aprobadas en 52,2 s, con el fallo esperado de D-1 incluido (`test.fail`). Antes, sobre `502045c`, también en verde. |
| El mismo humo sobre la rama `test/028-humo-avisos` del Front en `3d12c59` (PR #210 del Front, que corrige D-1), con el Back 5ecd190 en una base recién arrancada | 31 aprobadas en 42,6 s, sin ningún fallo esperado: el escenario 3e exige que un 401 al enviar un recordatorio lleve al ingreso y no deje «No pudimos cargar el avance del curso». Comprobación aparte con una aserción temporal, no guardada: el 401 del `PUT` de la fecha (ruta 38) también lleva al ingreso. |
| Mismo humo con el Back sin las rutas 34 a 38 (`6e9d1c4`), `HUMO_028_VIEJO=1` | 6 aprobadas. Las rutas responden 404 y, con profesor, `direccion.amb` y `coordinacion.curso` a 375 y 1100 px, la campana sale sin número, sin error y sin controles nuevos. |
| `HUMO_025=1 npx playwright test e2e/humo_025.spec.ts --grep "SC-1" --project=otros` con la enmienda de SC-158, en dos bases recién arrancadas, una sin fecha ni recordatorio y otra con la fecha de `direccion.amb` y recordatorios de `coordinacion.curso` | 22 aprobadas en cada una. Sin la enmienda, con fecha y recordatorio fallaban 10 de 22, porque P13 trae en los pasos 1 a 3 las líneas de R28-005 a R28-007. |
| Muestreo de mutaciones de T972 sobre `502045c`, 18 cambios de una línea en el Front, en `notas_gerente/revisiones/028/humo/mutaciones_t972.md`, fuera de git | 13 las atrapa `tests/spec028` y 5 sobreviven (M06, M08, M09, M11 y M18), sin equivalentes. `fd42166` suma una prueba por cada una de esas cinco. |
| Informe del humo, en `notas_gerente/revisiones/028/humo/informe.md`, fuera de git | Un defecto, D-1, hoy corregido, y las capturas por punto. |

## Escenario, prueba y resultado

Los 52 escenarios del Back quedan enlazados en `tests/aceptacion/pasos/test_avisos_028_feature.py`, y su resultado sale del informe de Cucumber de esa corrida. Cada uno de los 48 escenarios con `@delegado_a_vitest` tiene en `tests/spec028/` o `tests/spec025/` del Front una prueba con su título, y los esquemas llevan una prueba por fila. Los 2 escenarios de `@playwright` los cubre el humo del Front.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-384 | `campana_en_la_cabecera.feature` · La campana está en cada pantalla con sesión | `ABET-ULIMA-Front/tests/spec028/campana_en_la_cabecera.test.tsx` (Vitest, 4 pruebas) | pasa |
| US-384 | `campana_en_la_cabecera.feature` · Sin sesión no hay campana ni se pide la ruta 34 | `ABET-ULIMA-Front/tests/spec028/campana_en_la_cabecera.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-384 | `campana_en_la_cabecera.feature` · El contador cuenta los recordatorios sin leer y no repite el conteo del menú | `ABET-ULIMA-Front/tests/spec028/campana_en_la_cabecera.test.tsx` (Vitest) | pasa |
| US-384 | `campana_en_la_cabecera.feature` · Sin novedades la campana no lleva número | `ABET-ULIMA-Front/tests/spec028/campana_en_la_cabecera.test.tsx` (Vitest) | pasa |
| US-384 | `campana_en_la_cabecera.feature` · Una falla de la ruta 34 no tapa la pantalla ni inventa un cero | `ABET-ULIMA-Front/tests/spec028/campana_en_la_cabecera.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-384 | `campana_en_la_cabecera.feature` · La ruta 34 se pide al llegar, al volver a la pestaña y al abrir el panel, y no por reloj | `ABET-ULIMA-Front/tests/spec028/campana_en_la_cabecera.test.tsx` (Vitest) | pasa |
| US-384 | `campana_en_la_cabecera.feature` · La respuesta tardía de otra sesión se descarta | `ABET-ULIMA-Front/tests/spec028/campana_en_la_cabecera.test.tsx` (Vitest) | pasa |
| US-384 | `campana_en_la_cabecera.feature` · La cabecera con la campana no se desborda (esquema) | `ABET-ULIMA-Front/e2e/humo_028.spec.ts` (Playwright, escenarios 1a, 1b, 1e y 1f a 375x812 y 1100 px) | pasa |
| US-385 | `panel_con_los_pasos.feature` · El panel y «Mi siguiente paso» nombran los mismos documentos en el mismo orden | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest) | pasa |
| US-385 | `panel_con_los_pasos.feature` · Cada aviso lleva a la pantalla donde se resuelve | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest, 5 pruebas) | pasa |
| US-385 | `panel_con_los_pasos.feature` · El aviso desaparece al resolverse | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest) | pasa |
| US-385 | `panel_con_los_pasos.feature` · El panel no trae lo que le toca a otra persona | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-385 | `panel_con_los_pasos.feature` · Sin pendientes el panel lo dice | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest) | pasa |
| US-385 | `panel_con_los_pasos.feature` · Una falla al leer los pasos se dice y se puede reintentar | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest) | pasa |
| US-385 | `panel_con_los_pasos.feature` · El panel se maneja con el teclado | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest) | pasa |
| US-385 | `panel_con_los_pasos.feature` · La fecha y el recordatorio no cambian el orden, la marca ni el conteo de «Mi siguiente paso» | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest) | pasa |
| US-385 | `panel_con_los_pasos.feature` · El cuarto pendiente recordado sale en el panel y no en «Mi siguiente paso» | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest) | pasa |
| US-385 | `panel_con_los_pasos.feature` · «Mi siguiente paso» se dibuja completa sin la ruta 34 | `ABET-ULIMA-Front/tests/spec028/panel_con_los_pasos.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-386 | `enviar_recordatorio.feature` · El recordatorio de una sección llega a quien la dicta | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · El envío a todas alcanza solo a las secciones con pasos pendientes | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Una sección compartida llega a cada docente activo | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Quien envía no se recuerda a sí mismo | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Una sección que no espera al profesor no recibe recordatorio | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-386 | `enviar_recordatorio.feature` · Los cambios sin declarar no se revelan a la coordinación | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Una sección recibe un recordatorio por día como máximo | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Al día siguiente se puede recordar otra vez | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Dos envíos a la vez dejan un solo recordatorio | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Solo la coordinación del curso envía recordatorios | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-386 | `enviar_recordatorio.feature` · Una sección de otro curso rechaza el envío entero | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Un cuerpo mal formado se rechaza antes de mirar de quién es la sección | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Un periodo que no es el vigente no recibe recordatorios | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Una carga publicada sin docente activo no tiene a quién recordar | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Una falla a mitad del envío no deja nada guardado | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-386 | `enviar_recordatorio.feature` · Una lista de secciones mal formada no envía nada | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-386 | `enviar_recordatorio.feature` · La coordinación anterior pierde el envío en su petición siguiente | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-387 | `recibir_recordatorio.feature` · La ruta 34 trae solo los recordatorios de la cuenta | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-387 | `recibir_recordatorio.feature` · El recordatorio se une a su documento en el panel y en «Mi siguiente paso» | `ABET-ULIMA-Front/tests/spec028/recibir_recordatorio.test.tsx` (Vitest) | pasa |
| US-387 | `recibir_recordatorio.feature` · Dibujar el recordatorio anota la lectura y baja el contador | `ABET-ULIMA-Front/tests/spec028/recibir_recordatorio.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-387 | `recibir_recordatorio.feature` · Una lectura que falla deja el recordatorio sin leer | `ABET-ULIMA-Front/tests/spec028/recibir_recordatorio.test.tsx` (Vitest) | pasa |
| US-387 | `recibir_recordatorio.feature` · Leer dos veces conserva la primera hora | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-387 | `recibir_recordatorio.feature` · Nadie anota la lectura de otra persona | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-387 | `recibir_recordatorio.feature` · Una lista de recordatorios mal formada no anota ninguna lectura | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 5 filas) | pasa |
| US-387 | `recibir_recordatorio.feature` · El recordatorio se retira cuando la sección ya no lo necesita | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-387 | `recibir_recordatorio.feature` · Quien deja la sección deja de recibir y de anotar su recordatorio | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-387 | `recibir_recordatorio.feature` · Sin sesión no se leen ni se anotan avisos | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-387 | `recibir_recordatorio.feature` · Un aviso resuelto entre las dos peticiones se anota igual | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-387 | `recibir_recordatorio.feature` · Un pedido con un aviso ajeno no anota ninguno | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-387 | `recibir_recordatorio.feature` · Una fila docente fuera del alcance de la coordinación no da avisos | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-387 | `recibir_recordatorio.feature` · La constancia de lectura se dice una sola vez | `ABET-ULIMA-Front/tests/spec028/recibir_recordatorio.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-388 | `recordar_desde_p7.feature` · P7 ofrece el recordatorio solo donde se puede enviar | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · Enviar a todas pide confirmar cuántas secciones lo reciben | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · P7 dice si se leyó el último recordatorio | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest, 5 pruebas) | pasa |
| US-388 | `recordar_desde_p7.feature` · Con el recordatorio de hoy el botón explica la espera | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · La ruta 36 no nombra a los docentes ni trae correos | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-388 | `recordar_desde_p7.feature` · Una sección que nunca se recordó trae su último recordatorio en null | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-388 | `recordar_desde_p7.feature` · El estado de los recordatorios es solo de la coordinación del curso | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-388 | `recordar_desde_p7.feature` · La carrera ve P7 sin los controles del recordatorio | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · P7 no ofrece recordar una sección sin docente a quien enviarlo | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · P7 dice qué secciones no recibieron el recordatorio | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · El envío a una sola sección sale con un clic | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-388 | `recordar_desde_p7.feature` · P7 dice en pasado a quién se envió el recordatorio | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-388 | `recordar_desde_p7.feature` · El filtro de P7 muestra solo las secciones elegidas | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-388 | `recordar_desde_p7.feature` · Con más de 100 secciones enviables P7 envía las 100 primeras | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · La fila de P7 del curso dice el estado de cada sección | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-388 | `recordar_desde_p7.feature` · La vista de la carrera conserva sus filas de hoy | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-388 | `recordar_desde_p7.feature` · Una falla de la ruta 36 se dice y se puede reintentar | `ABET-ULIMA-Front/tests/spec028/recordar_desde_p7.test.tsx` (Vitest) | pasa |
| US-389 | `fijar_fecha_limite.feature` · La coordinación fija, cambia y quita la fecha de su carrera | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Una fecha que no sirve se rechaza sin guardar nada | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Hoy es el día de Lima y no el del servidor | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Solo la coordinación de la carrera fija y lee su fecha | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 6 filas) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Una carrera ausente o mal formada se rechaza al leer y al fijar | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Leer la fecha responde lo mismo que fijarla | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Una carrera ajena y una que no existe responden lo mismo | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · La fecha vale para todos los cursos de la carrera en ese periodo | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Un curso de dos carreras toma la fecha más próxima | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 5 filas) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Un curso fuera del plan vigente de la carrera no toma su fecha | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Una cuenta con dos carreras fija la fecha de cada una por separado | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Un periodo que no es el vigente no admite fecha | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · La fecha vencida no bloquea ninguna carga ni declaración | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · El último día permitido se acepta | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Dos cambios a la vez dejan el último confirmado | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-389 | `fijar_fecha_limite.feature` · P7 ofrece fijar la fecha o cambiarla | `ABET-ULIMA-Front/tests/spec028/fijar_fecha_limite.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-389 | `fijar_fecha_limite.feature` · P7 trae una tarjeta de la fecha por cada carrera de la cuenta | `ABET-ULIMA-Front/tests/spec028/fijar_fecha_limite.test.tsx` (Vitest) | pasa |
| US-389 | `fijar_fecha_limite.feature` · P7 del curso muestra la fecha sin poder cambiarla | `ABET-ULIMA-Front/tests/spec028/fijar_fecha_limite.test.tsx` (Vitest) | pasa |
| US-389 | `fijar_fecha_limite.feature` · Una coordinación sin filas de alcance no ve la tarjeta de la fecha | `ABET-ULIMA-Front/tests/spec028/fijar_fecha_limite.test.tsx` (Vitest) | pasa |
| US-389 | `fijar_fecha_limite.feature` · P7 le habla a la coordinación de la fecha vencida | `ABET-ULIMA-Front/tests/spec028/fijar_fecha_limite.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-390 | `tono_por_fecha.feature` · La ruta 34 dice el estado de la fecha con el día de Lima | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-390 | `tono_por_fecha.feature` · El aviso escribe la fecha según su estado | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest, 5 pruebas) | pasa |
| US-390 | `tono_por_fecha.feature` · El tono no depende solo del color | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest) | pasa |
| US-390 | `tono_por_fecha.feature` · Sin pendientes no hay aviso de fecha | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest) | pasa |
| US-390 | `tono_por_fecha.feature` · La fecha acompaña al R-17 y no al R-18 | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest) | pasa |
| US-390 | `tono_por_fecha.feature` · Un curso sin fecha deja el aviso como estaba | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest) | pasa |
| US-390 | `tono_por_fecha.feature` · La fecha sale solo mientras el R-17 espera al docente | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest, 4 pruebas) | pasa |
| US-390 | `tono_por_fecha.feature` · La línea de lo vencido lleva al paso desde otra pantalla | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-390 | `tono_por_fecha.feature` · La línea de lo vencido no sale donde no hace falta | `ABET-ULIMA-Front/tests/spec028/tono_por_fecha.test.tsx` (Vitest, 5 pruebas) | pasa |
| US-390 | `tono_por_fecha.feature` · El botón principal sigue a la vista con la fecha y el recordatorio (esquema) | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` con la enmienda de SC-158 (Playwright, con fecha y recordatorio) | pasa |
| US-391 | `privacidad_de_los_avisos.feature` · Las respuestas de los avisos traen solo sus claves | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-391 | `privacidad_de_los_avisos.feature` · La base no tiene dónde escribir un texto en el recordatorio | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-391 | `privacidad_de_los_avisos.feature` · El rol de la aplicación no borra ni reescribe avisos | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-391 | `privacidad_de_los_avisos.feature` · La línea del registro lleva solo identificadores y cuentas | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |
| US-391 | `privacidad_de_los_avisos.feature` · La consulta de control encuentra un recordatorio imposible | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-391 | `privacidad_de_los_avisos.feature` · El respaldo excluye los mensajes antes de que existan sus tablas | `tests/aceptacion/pasos/test_avisos_028_feature.py` (pytest-bdd) | pasa |

## Defecto corregido

**D-1 · media a baja · Front, corregido y comprobado sobre `3d12c59`.** Las rutas 36 a 38 se pedían con `avisar:false` en `src/servicios/recordatorios.ts`, así que un 401 a mitad de sesión en «Avance del registro» no llevaba al ingreso. Al enviar un recordatorio con la sesión vencida, P7 decía «No pudimos cargar el avance del curso 999003.» con un reintento que repetía el 401, y el `PUT` de la fecha decía «La sesión venció. Ingrese otra vez.» dentro de la tarjeta, sin redirigir. Frontend ABET lo corrige en el PR #210 del Front, sobre `dda1163`, y quita `avisar:false` de las cuatro llamadas. Con esa punta, el escenario `3e` del humo pasa sin `test.fail` y exige el ingreso, y el 401 de la fecha lleva también al ingreso. La corrección está en `develop` del Front desde el 2026-12-24, con la fusión del PR #210 en `2761695`.

## Observaciones por diseño

- La campana pasa de «Avisos, N sin leer» a «Avisos» en cuanto P13 o el panel dibujan el recordatorio, porque la lectura se anota al dibujarlo (FR-370).
- La ruta 37 responde `SIN_PENDIENTE`, y no `SIN_DESTINATARIO`, cuando la sección pierde a todos sus docentes entre la lectura y el envío.
- Declarar con la fecha vencida no se bloquea (BR-AVISOS, «La fecha solo recuerda»).

## Contradicciones halladas

La auditoría las anota sin resolverlas. El Gerente ABET cierra la primera el 2026-12-24 (T981), y la segunda la recoge la enmienda de FR-371 de T975.

1. La spec dice que la coordinación de la carrera no envía recordatorios (Q de `spec.md` sobre quién puede enviarlos) y que su vista «no trae recordatorios» (FR-371). El escenario «La carrera ve P7 sin los controles del recordatorio» (`recordar_desde_p7.feature`) lo prueba con `direccion.amb`, que no coordina ningún curso. El Front construye otra cosa para una cuenta con filas de carrera y de curso, por decisión del Gerente ABET del 2026-12-24 (`design-system/abet-ulima/pages/avisos.md`): conserva los dos permisos y ve, en los cursos de `coordina_en_periodo_vigente`, la vista del curso con el envío. El humo la verifica con `direccion.doble` (escenario 4a), pero ningún escenario ni FR de la spec lo dice. **Cerrada el 2026-12-24 por decisión del Gerente ABET**, con la segunda enmienda de FR-371. La regla de que la carrera no envía recordatorios vale para los cursos que la cuenta no coordina. Una cuenta con carrera y curso conserva los dos permisos y ve la vista del curso en los cursos que coordina. El escenario no cambia, porque `direccion.amb` no coordina ningún curso.
2. FR-371 no dice qué hace P7 en un periodo que no es el vigente, donde las rutas 37 y 38 responden 409 (FR-361). El Front lo resuelve sin botones de envío ni de fecha, y la enmienda de FR-371 lo recoge.

## No verificado

- Neon real: V1_25 no está aplicada (T976 es de Jefferson) y ningún humo corre contra Neon, Preview ni Production.
- Contraseñas de cuentas reales: el humo usa cuentas inventadas de `--humo-025` y de `e2e/humo_028_siembra.sql`.
- Safari y Firefox: el humo corre solo en Chromium.
- La corrección de D-1 está probada sobre `3d12c59`. El humo no se repite sobre `2761695`, la fusión del PR #210 en `develop`, cuyo árbol es idéntico al de `3d12c59`.
- Mutaciones sobre `fd42166` o `develop`: el muestreo de T972 es de `502045c`, y que las cinco pruebas nuevas atrapen M06, M08, M09, M11 y M18 no está comprobado.
- Los 2 escenarios de `@playwright` los cubre el humo, que está en `develop` del Front desde la fusión del PR #210 y que la CI no corre (`HUMO_028=1`).
- La estética de los avisos queda en la revisión de UX/UI ABET.
