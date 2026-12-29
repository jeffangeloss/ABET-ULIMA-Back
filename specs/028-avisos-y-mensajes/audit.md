# Auditoría de las historias de la entrega 1 de la spec 028, «Avisos y mensajes»

Este archivo cruza cada escenario de la entrega 1 de la spec 028 (US-384 a US-391) con su prueba y su resultado. Los ocho `.feature` de la entrega 1 contienen 102 escenarios, 52 con pasos de pytest-bdd en el Back, 48 delegados a Vitest en el Front y 2 de `@playwright`. Los siete `.feature` de la entrega 2 (US-392 a US-398, ABET-18) tienen su auditoría al final de este archivo. El código está en `develop` desde el 2026-12-24, con el Back en 5ecd190 (PR #227) y el Front en b516cec (PR #209). La auditoría la hace QA ABET en solo lectura, sin cambiar código ni base.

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

- Los humos de esta corrida del 2026-12-24 usan la base desechable. Para el estado de V1_25 en Neon principal y las comprobaciones de Production, ver «Publicación de la versión 0.24.0».
- Contraseñas de cuentas reales: el humo usa cuentas inventadas de `--humo-025` y de `e2e/humo_028_siembra.sql`.
- Safari y Firefox: el humo corre solo en Chromium.
- La corrección de D-1 está probada sobre `3d12c59`. El humo no se repite sobre `2761695`, la fusión del PR #210 en `develop`, cuyo árbol es idéntico al de `3d12c59`.
- Mutaciones sobre `fd42166` o `develop`: el muestreo de T972 es de `502045c`, y que las cinco pruebas nuevas atrapen M06, M08, M09, M11 y M18 no está comprobado.
- Los 2 escenarios de `@playwright` los cubre el humo, que está en `develop` del Front desde la fusión del PR #210 y que la CI no corre (`HUMO_028=1`).
- La estética de los avisos queda en la revisión de UX/UI ABET.

---

# Auditoría de las historias de la entrega 2 de la spec 028, «Avisos y mensajes»

Este apartado cruza cada escenario de la entrega 2 (US-392 a US-398, rutas 39 a 42 y `conversaciones_sin_leer` de la ruta 34) con su prueba y su resultado. Los siete `.feature` contienen 86 escenarios: 52 con pasos de pytest-bdd en el Back, 33 delegados a Vitest en el Front y 1 de `@playwright`. Desde la decisión sobre J-222 son 84, con 31 delegados a Vitest (ver «Decisión sobre la consulta por reloj»). La revisión es de QA ABET (ABET-18) sobre el Back `f653881` (PR #229, `pruebas` en verde) y el Front `77cb856` (PR #212, `pruebas` en verde), más el guion de humo `e2e/humo_028_mensajes.spec.ts` del Front. Jefferson pide publicar la entrega 2 el 2026-12-26 (SC-186). La entrega está en Production desde el 2026-12-28, con la versión 0.24.0.

## Corridas del 2026-12-24 (entrega 2)

| Comando | Resultado |
| --- | --- |
| `ABET_FRONT_RAIZ=<Front 77cb856> uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_mensajes_028_feature.py tests/test_api_mensajes_028.py tests/test_mensajes_base_028.py --cucumberjson=<informe>` en el Back `f653881`, con la base desechable de las pruebas | 230 aprobadas, 0 fallidas, en 79,6 s: 95 del pytest-bdd (52 escenarios con las filas de sus esquemas), 86 de la API y 49 de la base. |
| `npx vitest run tests/spec028 --reporter=json --outputFile=<informe>` del Front `77cb856` | 285 aprobadas, 0 fallidas y 0 pendientes en 19 archivos, 4 de ellos de mensajes (`mensajes_sin_leer`, `pantalla_mensajes`, `reglas_de_la_conversacion`, `uso_de_la_conversacion`). |
| `HUMO_028_MENSAJES=1 npx playwright test e2e/humo_028_mensajes.spec.ts --project=otros` con `bash scripts/api_local.sh --sin-https --humo-025` del Back `f653881`, `vite build` + `vite preview` del Front `77cb856` y `bash e2e/humo_028_preparar.sh`, a 375x812, 1100 y 1280 px (T988) | 12 aprobadas en 44 s: 11 escenarios y D-1 como fallo esperado (`test.fail`). Cubre la ida y vuelta con dos sesiones a la vez, los negativos de las rutas 39 a 42 con el Director y otra coordinación, P3, P4 (también a 1280 px) y P7, el reintento de un envío cuya respuesta se pierde, el borrador por conversación, la pausa a los 5 minutos con «Actualizar», el 401 en cada ruta del chat y el foco tras un 409 y un 403. |
| `HUMO_028_MENSAJES_VIEJO=1` sobre el Back de `develop` (`95d69bc`) con V1_26 aplicada y el mismo Front | 6 aprobadas. Las rutas 39 a 42 responden 404 y, con profesor, `coordinacion.curso` y `direccion.amb` a 375 y 1100 px, no hay entrada «Mensajes», botón «Escribir» ni error. |
| `HUMO_028=1 npx playwright test e2e/humo_028.spec.ts --project=otros` completo, con el Back `f653881` en una base recién arrancada | 31 aprobadas, 6 omitidas (las del Back viejo, que corren aparte). |
| `HUMO_025=1 npx playwright test e2e/humo_025.spec.ts --project=otros` completo, con el Back `f653881` en una base recién arrancada | 22 aprobadas. P13 con la tarjeta «Mensajes nuevos» conserva una sola marca «Ahora» y un solo botón principal, a la vista a 375x812 (comprobado en el escenario 1 de `humo_028_mensajes.spec.ts`). |
| El Back nuevo (`f653881`) sobre una base sin las tablas de V1_26 | La ruta 34 y las rutas 39 a 42 responden 500 (`UndefinedTable`, sin texto del mensaje en el registro). Con el Back de `develop` sobre una base con V1_26, la ruta 34 sigue en 200 y las rutas nuevas dan 404. Por eso V1_26 va en la base antes de publicar. |
| Planes y CPU de las rutas 34, 39 y 40 (T989, parte local), informe fuera de git en `notas_gerente/revisiones/028/humo_mensajes/costo.md` | Ver «Costo». |

## Escenario, prueba y resultado (entrega 2)

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-392 | `leer_la_conversacion.feature` · Cada parte lee los mismos mensajes en orden (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-392 | `leer_la_conversacion.feature` · Nadie más lee la conversación (esquema, 5 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 5 filas) | pasa |
| US-392 | `leer_la_conversacion.feature` · Una conversación ajena y una que no existe responden lo mismo (esquema, 4 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-392 | `leer_la_conversacion.feature` · El Director que dicta una sección lee solo su propia conversación | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-392 | `leer_la_conversacion.feature` · La coordinación que dicta en su curso no conversa consigo misma | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-392 | `leer_la_conversacion.feature` · La lista de la coordinación trae a cada docente de su curso una vez | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-392 | `leer_la_conversacion.feature` · La lista nombra al docente solo ante la coordinación y nunca con su correo | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-392 | `leer_la_conversacion.feature` · Una pareja sin mensajes abre una conversación vacía (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-392 | `leer_la_conversacion.feature` · Los mensajes llegan de 50 en 50 | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-392 | `leer_la_conversacion.feature` · Una fila docente fuera del alcance de la coordinación no abre conversaciones | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-392 | `leer_la_conversacion.feature` · Ninguna ruta del chat dice al docente quién es la coordinación (esquema, 4 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · El primer mensaje abre la conversación (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · El largo del mensaje tiene límites (esquema, 4 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · Un código o un correo rechaza el mensaje sin repetir el valor (esquema, 3 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · Un número que no es un código se acepta (esquema, 3 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · La base rechaza un código aunque la API se salte la validación | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-393 | `enviar_mensaje.feature` · Un reintento no duplica el mensaje | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-393 | `enviar_mensaje.feature` · Nadie escribe en una conversación ajena (esquema, 4 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · Demasiados mensajes seguidos esperan | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-393 | `enviar_mensaje.feature` · Un mensaje enviado no se edita ni se borra (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · Una clave ya usada con otro envío se rechaza sin devolver el mensaje (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · Los envíos a la vez no pasan del cupo | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-393 | `enviar_mensaje.feature` · Dos primeros mensajes a la vez abren una sola conversación | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-393 | `enviar_mensaje.feature` · La API y la base juzgan igual cada texto (esquema, 6 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 6 filas) | pasa |
| US-393 | `enviar_mensaje.feature` · Lo que el filtro no reconoce se guarda (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-396 | `mensajes_sin_leer.feature` · La campana suma conversaciones y no mensajes | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-396 | `mensajes_sin_leer.feature` · El mensaje propio no cuenta como sin leer | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-396 | `mensajes_sin_leer.feature` · El panel dice con quién es cada conversación sin leer y la abre en «Mensajes» (esquema, 2 filas) | `ABET-ULIMA-Front/tests/spec028/mensajes_sin_leer.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Si la lista de conversaciones falla se dice solo cuántas son (esquema, 2 filas) | `ABET-ULIMA-Front/tests/spec028/mensajes_sin_leer.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Sin conversaciones sin leer no se pide la lista ni sale la tarjeta (esquema, 2 filas) | `ABET-ULIMA-Front/tests/spec028/mensajes_sin_leer.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-396 | `mensajes_sin_leer.feature` · La tarjeta «Mensajes nuevos» va al final de «Mi siguiente paso» | `ABET-ULIMA-Front/tests/spec028/mensajes_sin_leer.test.tsx` (Vitest, 1 prueba) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Abrir la conversación la marca leída hasta el último mensaje visto | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Nadie marca leída una conversación ajena (esquema, 4 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-396 | `mensajes_sin_leer.feature` · La otra parte no ve si su mensaje se leyó | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Un mensaje de otra conversación no sirve para marcar la lectura (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Dos lecturas a la vez conservan la más avanzada | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Leer la conversación baja la campana sin esperar otra carga | `ABET-ULIMA-Front/tests/spec028/mensajes_sin_leer.test.tsx` (Vitest, 1 prueba) | pasa |
| US-396 | `mensajes_sin_leer.feature` · Un conteo viejo se corrige con una sola petición (esquema, 2 filas) | `ABET-ULIMA-Front/tests/spec028/mensajes_sin_leer.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-397 | `cambio_de_personas.feature` · La coordinación nueva recibe las conversaciones del curso | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · La coordinación anterior pierde el acceso en su siguiente petición (esquema, 3 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-397 | `cambio_de_personas.feature` · El docente que deja el curso pierde el acceso y la coordinación conserva el hilo | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · No se escribe a quien ya no dicta el curso (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-397 | `cambio_de_personas.feature` · El docente nuevo de la sección empieza con su conversación vacía | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · Un curso sin coordinación activa no recibe mensajes | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · Un periodo cerrado se lee y no se escribe | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · La pantalla avisa que la coordinación puede cambiar | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-397 | `cambio_de_personas.feature` · La coordinación nueva empieza con el historial leído | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · El docente que llega a otra sección conserva su propia conversación | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · La coordinación encuentra la conversación de quien dejó el curso | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · El docente que pasa a coordinar el curso no conserva una conversación consigo mismo | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-397 | `cambio_de_personas.feature` · Un docente retirado que nunca conversó responde como una conversación ajena (esquema, 3 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-397 | `cambio_de_personas.feature` · El docente conserva su conversación en la lista cuando el curso queda sin coordinación | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-398 | `conservacion_de_mensajes.feature` · Los roles de los reportes no leen los mensajes (esquema, 2 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-398 | `conservacion_de_mensajes.feature` · El respaldo lleva la tabla sin sus mensajes | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-398 | `conservacion_de_mensajes.feature` · Ningún registro lleva el texto de un mensaje (esquema, 3 filas) | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-398 | `conservacion_de_mensajes.feature` · Mientras la carrera no fije un plazo no se borra ningún mensaje | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-398 | `conservacion_de_mensajes.feature` · La consulta de control encuentra un código en un mensaje | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-395 | `consulta_periodica.feature` · Con la conversación a la vista no sale ninguna consulta por reloj | `ABET-ULIMA-Front/tests/spec028/consulta_periodica.test.tsx` (Vitest, 1 prueba) | pasa |
| US-395 | `consulta_periodica.feature` · Pulsar «Actualizar» dos veces no deja dos consultas a la vez | `ABET-ULIMA-Front/tests/spec028/consulta_periodica.test.tsx` (Vitest, 1 prueba) | pasa |
| US-395 | `consulta_periodica.feature` · Una falla conserva lo leído y no se reintenta sola | `ABET-ULIMA-Front/tests/spec028/consulta_periodica.test.tsx` (Vitest, 1 prueba) | pasa |
| US-395 | `consulta_periodica.feature` · La consulta trae solo lo nuevo | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-395 | `consulta_periodica.feature` · Dos mensajes a la vez no dejan un hueco | `tests/aceptacion/pasos/test_mensajes_028_feature.py` (pytest-bdd) | pasa |
| US-395 | `consulta_periodica.feature` · Abrir, volver a la pestaña, enviar y «Actualizar» ponen al día la conversación (esquema, 4 filas) | `ABET-ULIMA-Front/tests/spec028/consulta_periodica.test.tsx` (Vitest, 4 pruebas) | pasa |
| US-395 | `consulta_periodica.feature` · La conversación dice cuándo se revisó por última vez | `ABET-ULIMA-Front/tests/spec028/consulta_periodica.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · Cada cuenta ve sus conversaciones con el nombre que le corresponde (esquema, 3 filas) | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · El aviso de privacidad está siempre a la vista junto al campo | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · Un mensaje rechazado conserva el texto en el campo (esquema, 3 filas) | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · El texto se muestra como texto | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · El navegador no guarda los mensajes durante la sesión ni al cerrarla | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · Una cuenta sin conversaciones posibles no ve la entrada del menú | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · El recorrido completo del chat funciona en teléfono y en computadora (esquema, 2 filas) | `ABET-ULIMA-Front/e2e/humo_028_mensajes.spec.ts` (Playwright, humo) | pasa (humo T988, 12 aprobadas) |
| US-394 | `pantalla_mensajes.feature` · «Ver mensajes anteriores» suma los que faltan sin perder el lugar | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · Dos docentes sin nombre de la misma sección se distinguen | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · Perder el acceso limpia la conversación (esquema, 2 filas) | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · Una respuesta tardía de otra conversación se descarta | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · La conversación se abre también en la sección y en P7 (esquema, 3 filas) | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · Solo una conversación está abierta a la vez | `ABET-ULIMA-Front/tests/spec028/consulta_periodica.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · La conversación no se ofrece a quien no es parte (esquema, 3 filas) | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · Una sección con dos docentes trae un botón por docente en P7 | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 1 prueba) | pasa |
| US-394 | `pantalla_mensajes.feature` · El docente no ve el nombre de la coordinación en ningún lugar (esquema, 5 filas) | `ABET-ULIMA-Front/tests/spec028/mensajes_sin_leer.test.tsx` y `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 5 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · Al dejar una conversación se cancela su consulta pendiente (esquema, 4 filas) | `ABET-ULIMA-Front/tests/spec028/consulta_periodica.test.tsx` (Vitest, 4 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · Sin la pareja en la lista la pantalla sigue igual y sin el botón (esquema, 5 filas) | `ABET-ULIMA-Front/tests/spec028/pantalla_mensajes.test.tsx` (Vitest, 5 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · Un Back sin mensajes no muestra la entrada ni los botones (esquema, 2 filas) | `ABET-ULIMA-Front/tests/spec028/reglas_de_la_conversacion.test.tsx` (Vitest, 4 pruebas) | pasa |
| US-394 | `pantalla_mensajes.feature` · Una falla de la ruta 34 no esconde la entrada | `ABET-ULIMA-Front/tests/spec028/reglas_de_la_conversacion.test.tsx` (Vitest, 1 prueba) | pasa |

Total desde la decisión sobre J-222: 84 escenarios, 83 con prueba automática que pasa y 1 de humo que pasa. Los 6 que cambian con ella se prueban en el Front `7eb3bf2` (T1002). En la auditoría de `f653881` y `77cb856`, anterior a esa decisión, eran 86 y todos pasaban.

## Defectos hallados

Los dos primeros salen de la lectura del diff y de una repetición en la base desechable. No se corrigen aquí, porque el código es del Back y el reparto es del Gerente ABET.

**D-1 · media a baja · corregido en `18918c4` · Back, `app/rutas/mensajes.py` (`_texto_y_clave`), `app/rutas/mejora.py` (`normalizar`) y `ck_mensaje_texto` de `db/migration/V1_26__mensajes.sql`.** Un mensaje que solo parece vacío se guarda. `str.strip()` y el `btrim` del CHECK quitan los 29 blancos de `str.isspace()`, pero no los caracteres de formato ni los rellenos invisibles. Con la API real, `POST /api/conversaciones/mensajes` con `texto` igual a `\u200b`, `\u200b\u200b\u200b`, `\ufeff`, `\u2060`, `\u3164`, `\u2800`, `\u00ad`, `\u200d`, `\u200e` o `\u180e` responde 201 y suma 1 a `sin_leer` de la otra parte, que ve una burbuja en blanco. Con espacios, U+00A0, U+3000 o U+0085 responde 422. El cupo de 10 por minuto limita el ruido. Si se acepta como defecto, el arreglo es rechazar con el mismo 422 de «solo blancos» el texto sin ningún carácter visible, en `normalizar` y en el CHECK, que aún no corre en Neon. El humo lo deja a la vista con `test.fail`.

**D-2 · baja · corregido en `18918c4` · Back, `db/migration/V1_26__mensajes.sql` (`enviado_en ... DEFAULT now()`) y `app/rutas/mensajes.py` (`_GUARDAR`).** `now()` es la hora de inicio de la transacción, y el envío espera los dos bloqueos antes de insertar, así que `enviado_en` puede quedar por detrás del momento de la confirmación y por detrás de un mensaje con `mensaje_id` menor. Comprobado: dentro de una transacción, `clock_timestamp()` supera a `now()` en más de 2 s tras un `pg_sleep(3)`. Lo señala también la segunda lectura. Afecta la hora que se muestra, la ventana del cupo (que sí usa `clock_timestamp()`) y el corte `m.enviado_en >= p.asignado_en` de los sin leer de una coordinación nueva. La espera real es de milisegundos con el cupo y los bloqueos por autor, así que el efecto práctico es pequeño. La corrección propuesta es `DEFAULT clock_timestamp()`. No se repitió con dos envíos que esperan un bloqueo.

**Observación sin repetir (baja), corregida en `18918c4`.** La lista ordena por `secciones[1]`, que es texto, así que una sección «10» queda antes que la «2». Con los datos de la prueba (901 a 903) no se nota. Es una lectura de la segunda revisión que no se repitió en vivo.

## Permisos, bloqueos y registro

Comprobado con la API real en el clúster desechable, con cuentas inventadas:

- Docente ajeno, docente con `profesor` de otro, otra coordinación, coordinación de la carrera, Director que no dicta, cuenta que dicta y coordina el mismo curso (con y sin `profesor`) y docente sin secciones reciben el mismo 403 en las rutas 40, 41 y 42. La lista de la ruta 39 no trae conversaciones ajenas.
- Una cuenta de baja con la sesión abierta recibe 401 en las rutas 39 a 42, y la coordinación ve la conversación con `puede_escribir` falso y un 409 al escribirle. Un docente retirado pierde el acceso (403) y la coordinación conserva el hilo, sin poder escribirle (409). La coordinación anterior pierde el acceso en su petición siguiente y la nueva ve el historial como leído. Un periodo sin filas de la cuenta (2026-1 en la base de prueba) da 403 en lectura y en envío.
- Veinticinco envíos a la vez de una misma cuenta dan 9 de 201 y 16 de 429 con 1 previo, es decir 10 en el minuto, y los identificadores salen consecutivos y en orden. Una clave repetida con el mismo texto da 200 sin gastar cupo, con otro texto 409, y una clave en mayúsculas o sin guiones, 422.
- El registro de la aplicación lleva `usuario_id`, el curso y el motivo, sin el texto de ninguno de los mensajes enviados. En un fallo por una tabla ausente, el registro anota `tipo=UndefinedTable sqlstate=42P01` sin texto.
- El registro propio de PostgreSQL sí guarda la fila rechazada. En el clúster desechable, un `INSERT` directo que viola `ck_mensaje_sin_codigos` deja en `servidor.log` el `DETAIL: Failing row contains (...)` con el texto entero y el `STATEMENT` con el valor. La aplicación no deja que un texto rechazado llegue a la base, porque el Back lo rechaza antes con 422, pero un fallo de la base por otra causa o una consulta a mano sí lo registraría. En Neon no se comprobó cómo lo guarda su registro.

## Costo (T989, parte local)

Medido en el clúster desechable con un periodo inventado de 60 cursos nuevos, 250 secciones, 120 docentes, 25 coordinaciones (una con 5 cursos), 89 conversaciones y 2 107, 6 321 y 21 070 mensajes, con un solo proceso y peticiones secuenciales:

- La CPU del proceso por petición es de 1,0 a 1,4 ms en las rutas 34, 39 y 40, de ellos unos 0,85 ms de base (sesión, conexión y FastAPI). El presupuesto de `plan.md` es de 1 h de CPU al mes, que con 102 960 peticiones son 35 ms por petición. Diez veces más mensajes no mueve la cifra.
- La ruta 40 cabe sin cambios: `Index Scan` en `uq_mensaje_conversacion`, 0,13 ms en PostgreSQL.
- Lo que pesa es `PAREJAS` (`app/permisos.py`), que las rutas 34 y 39 arman completa para cualquier cuenta: unos 2,2 ms de `EXPLAIN` con 155 cursos y 243 docentes, dos `Nested Loop Anti Join` cuadráticos y estimaciones de 1 a 3 filas contra 243 reales. Su costo crece con el periodo y no con los mensajes. Una variante que filtra los cursos de la cuenta con `a.asignatura_id = ANY (ARRAY(...))` baja el plan a 0,04 a 0,15 ms y da la misma salida en 157 cuentas y 2 periodos. Queda como propuesta y no se aplicó.
- Ninguna cifra medida descarta consultar cada 30 segundos la conversación abierta. Lo que sí pesa es el volumen: la campana (ruta 34) no se consulta por reloj, solo la conversación a la vista (ruta 40), así que las invocaciones al mes dependen de cuántas conversaciones queden abiertas y no de cuántas sesiones haya. Con 200 conversaciones abiertas 8 horas al día en 22 días serían 4,2 millones de invocaciones contra el millón del plan Hobby de Vercel, que se verifica en `develop`.
- T989 sigue abierta: faltan la medida en `develop` con Neon, el costo de abrir cada conexión en Neon y la comprobación de los planes de las cuentas reales, que necesitan V1_26 en Neon (T995).

## Neon develop y medida en develop (T989, 2026-12-24)

- V1_25 y V1_26 están aplicadas en la rama develop de Neon desde las 20:29 a las 20:31 (Lima) con `herramientas_neon/migrar_028.sh` y `07492e3`, después de un respaldo cifrado. Flyway marca 1.26, las seis tablas tienen 0 filas, `abet_app` tiene exactamente los permisos por columna de `crear_rol_app.sql` sin DELETE ni TRUNCATE, PUBLIC y los roles de lectura no escriben, el conteo de `carga`, `medicion`, `usuario_autorizado` y `docente_seccion` no cambió y las consultas de control dan Q01 a Q14, Q16 a Q24 y Q26 a Q30 en 0 filas.
- El preview del Back en `develop` sirve `07492e3`. Las rutas 34, 39 y 40 no se midieron allí, porque exigen sesión y ningún ayudante entra sin una contraseña que no hay o que habría que asignar con una escritura. Tampoco se corrió la consulta cada 30 segundos.
- Planes leídos: Neon `free_v3` y Vercel `hobby`. Neon, proyecto ABET-ULIMA, del 2026-12-01 al 2026-12-25: 150 832 s de actividad con 0,25 CU fijo, que son 10,5 CU-h calculados. Sumados los 44 CU-h de la consulta cada 30 segundos, la cota es 54,5 CU-h contra 60 de presupuesto, solo calculada. El uso del mes de Vercel no se leyó.
- Registro de Neon con una fila rechazada: `log_min_error_statement = panic`, `log_error_verbosity = terse` y `log_parameter_max_length_on_error = 0`, así que por configuración el texto rechazado no queda en el registro del servidor de develop. No se provocó el rechazo ni se leyó la principal, así que no prueba el comportamiento ni lo que guardan la exportación de Neon o el pooler.
- T989 sigue abierta. Detalle en `notas_gerente/revisiones/028/neon_develop.md` (fuera de git).

## Medida en develop de la consulta periódica (T989, 2026-12-24 a las 22:28, Lima)

- La prueba del chat de punta a punta no se hizo. El preview del Back de `develop` tiene como periodo vigente 2026-2, y las dos cuentas inventadas autorizadas para la medida (coordinación y docente de 5643) solo existen en 2026-1. Las rutas 39 y 40 las ven y responden 200, pero con `puede_escribir` falso, así que un envío daría 409. No se envió ningún mensaje, recordatorio ni fecha límite, y `acceso.mensaje`, `acceso.conversacion` y `acceso.conversacion_lectura` siguen en 0 filas.
- Medida con las dos cuentas, desde el Windows contra el preview (`herramientas_neon/medir_028.py`, fuera de git). Tiempo de respuesta visto desde el cliente, que suma la red (mediana y p95 en ms)
  - ruta 34, 30 peticiones: 282 y 309.
  - ruta 39, 30 peticiones: 255 y 281.
  - ruta 40, una consulta cada 30 s por 20 minutos desde las dos cuentas, 80 peticiones con la conversación abierta y vacía: 269 y 314.
- CPU activa por petición, leída en Vercel (`vercel.function_invocation.function_cpu_time_ms`, proyecto del Back, entorno preview). La ruta 34 da media 29,4 ms, p95 36 y máximo 37 en 34 invocaciones. La ruta 39 da media 27,6 ms y p95 33 en 32. La ruta 40 da media 132,8 ms y p95 275 en 80, y se parte en dos grupos. La segunda petición de cada ronda, hecha 0,3 s después de la primera, cuesta de 16 a 27 ms. La primera, hecha tras unos 30 s sin tráfico, cuesta de 216 a 291 ms, con unos 250 ms de centro. Todas fueron «hot» para Vercel. La causa de los 250 ms no se comprobó. La hipótesis es la espera de 30 s, porque la primera petición de la ronda 0, hecha justo tras las 60 de las rutas 34 y 39, costó 27 ms.
- Contra el tope de 0,035 s por petición, la ruta 34 usa el 84 % en caliente y la 39 el 79 %, con un p95 de la 34 apenas encima. La ruta 40 cabe en caliente (54 %) y no cabe con la consulta espaciada que prevé el diseño (3,8 veces el tope de media). La CPU local de 1 a 1,4 ms de la medida anterior no se parece a la de Vercel, que es 15 a 25 veces mayor.
- CPU del mes, calculada con el supuesto de `plan.md` (102 960 peticiones). Con 29 ms por petición suma 0,84 h contra 1 h de la spec 028. Con la media medida de la ruta 40 suma 3,8 h, y si todas fueran como la primera de cada ronda, 7,1 h. Hobby da 4 h al mes para toda la cuenta. Invocaciones, también calculadas, 200 sesiones con las rutas 34 y 40 cada 30 s suman 8,4 millones al mes contra 1 millón de Hobby.
- Neon, endpoint de develop (0,25 CU fijo). Con una consulta cada 30 s el cómputo no se suspendió, activo de las 22:25:15 a las 22:54:31 (Lima), y se suspendió 5 min 12 s después de la última actividad (la lectura previa había dado unos 6 min). Contadores del proyecto, que se actualizan con retraso, al 2026-12-25 03:25Z y al 03:46Z (UTC) respectivamente: actividad 152 540 s y 154 788 s, y 38 640 y 39 207 CU-s. Subieron 2248 s y 567 CU-s (0,16 CU-h) en 21 minutos, más que el tiempo transcurrido, así que otra rama también estuvo activa y el aumento no se atribuye solo a develop. Solo develop, por sus marcas de arranque y suspensión, suma 1756 s, 0,12 CU-h calculados.
- Suma rehecha, sin el traslape de la medida anterior. Diciembre lleva 39 207 CU-s, 10,9 CU-h, en 24,2 días, y proyecta 14,0 CU-h al mes con el ritmo actual. La consulta cada 30 s en 8 h por 22 días con un solo endpoint activo suma 44,0 CU-h. El total queda en 58,0 CU-h como cota, contra 60, sin descontar las horas de la base que ya caen dentro de esas ventanas. Si la rama principal y develop consultan a la vez, la cota se duplica y pasa de 60. El tamaño del endpoint de la rama principal no se leyó.
- Conclusión, no cabe. La consulta de la ruta 40 cada 30 s mide 133 ms de CPU por petición de media contra 35 ms, y las rutas 34 y 39 quedan en el 80 % del tope solo en caliente. Lo que no se pudo medir es el comportamiento con muchas sesiones a la vez, que mantendrían caliente la función, y el chat con mensajes. Si la decisión J-222 se toma con esta medida, la conversación sale sin la consulta por reloj. Detalle en `notas_gerente/revisiones/028/medida_develop.md` (fuera de git).
- Tras la medida, las dos cuentas quedan con contraseñas al azar que nadie conserva, sus sesiones están vencidas (0 vigentes) y las contraseñas usadas ya no entran (401 en las dos). Hubo tres corridas del guion, la primera cortada por el periodo, y seis ingresos de verificación fallidos.

## Decisión sobre la consulta por reloj (J-222, 2026-12-24)

El Gerente ABET decide que la entrega 2 se publica sin la consulta cada 30 segundos, con la regla que SC-184 y `plan.md` ya tenían escrita y con la medida del apartado anterior. T989 queda cerrada.

- `consulta_periodica.feature` pasa de 9 a 7 escenarios. Se retiran «La consulta se detiene cuando nadie mira» y «Tras 5 minutos sin actividad la consulta se pausa y lo dice», y cambian los otros cinco delegados a Vitest. «Solo una conversación está abierta a la vez», de `pantalla_mensajes.feature`, conserva su título y cambia sus pasos.
- Los dos escenarios del Back no cambian, y la ruta 40 conserva `desde` y `hay_mas`.
- T1002 cierra los 6 escenarios que cambian. Sus títulos están en `tests/spec028/consulta_periodica.test.tsx` del Front `9271431`, que no difiere de `7eb3bf2`, donde Frontend ABET corre `tests/spec028` con 285 de 285 aprobadas.
- QA ABET corre `e2e/humo_028_mensajes.spec.ts` sobre el Front `b4e0450` (PR #213) con el Back `69c31f5`, con 12 aprobadas y 6 omitidas, que son las de la prueba 9 y piden un Back sin chat. Ese humo halla un botón repetido cuando falla lo nuevo, y el PR #214 lo corrige. El #214 no tiene humo con navegador, solo Vitest.

### Causa de los 250 ms y costo rehecho

- El gasto no es de la petición. Es la CPU que el proceso consume mientras espera, 9,6 ms por segundo en el preview (R² = 0,98, 36 peticiones en caliente), y Vercel la carga a la petición siguiente. Tras 30,9 s de espera, una ruta que no toca la base dura 4 ms y figura con 288 ms de CPU. La conexión con Neon y el arranque quedan descartados como causa.
- El origen más probable es el ciclo de uvicorn, que despierta el proceso 10 veces por segundo. No está probado en Vercel.
- La espera es del Back entero y no solo del chat, y no depende del número de peticiones. Con una instancia despierta 8 horas por 22 días son 1,69 horas de CPU al mes, que con las 0,41 de las peticiones suman 2,10. La spec cabe en su tope de 1 hora si se cuentan solo sus peticiones, y no cabe si se le carga toda la espera. El cálculo está en «Costo de las consultas» de `plan.md`.
- Ese modelo también corrige las 7,1 horas del apartado de la medida, que cuentan la misma espera una vez por petición. La decisión sobre J-222 no cambia, porque la consulta por reloj mantenía despierta la instancia. Detalle en `notas_gerente/revisiones/028/cpu_primera_peticion.md` (fuera de git).

## Segunda lectura

La hizo OpenCode con `deepseek-v4.1-flash-free`, un modelo que no es Claude, porque el autor del Back es Claude y las cuotas de Gemini (agy y agy2) estaban agotadas. Revisó solo el diff de `app/`, `db/migration/` y `db/plataforma/`, sin ejecutar nada. Hallazgo: `enviado_en` con `now()` (D-2) y el orden de secciones como texto (observación). No encontró otros defectos en los permisos, los bloqueos, el registro, los CHECK ni los GRANT. Su informe no prueba que no los haya.

## Contradicciones halladas

Ninguna nueva. El humo confirma las reglas de `mensajes.spec.md`.

## No verificado

- El registro de Neon con una fila rechazada solo se lee por configuración en develop. La prueba de los permisos mínimos usa el clúster desechable con `crear_rol_app.sql` y el rol sin contraseña. Para V1_26 y los permisos en la rama principal, ver «Publicación de la versión 0.24.0».
- El efecto de muchas sesiones a la vez en la CPU de Vercel y en el cómputo de Neon, la tasa de CPU en espera en Production y su origen exacto en Vercel, la CPU del arranque en frío y del cierre de una instancia, los cargos de Vercel (la consulta responde 404), y el chat con mensajes en develop, porque el periodo vigente del preview es 2026-2 y las cuentas autorizadas son de 2026-1. La CPU de Vercel y el cómputo de Neon de la consulta cada 30 s con dos sesiones sí se midieron (ver «Medida en develop»).
- Dos envíos que esperan un bloqueo a la vez con el orden de las confirmaciones forzado: lo prueban las pruebas del Back (T985), y el humo solo repite 25 envíos simultáneos de una cuenta.
- El PR Front #214 en un navegador: su cambio lo prueba solo Vitest.
- Safari y Firefox: el humo corre solo en Chromium.
- Las cuentas reales y sus contraseñas: el humo usa cuentas inventadas de `--humo-025` y de `e2e/humo_028_siembra.sql`.
- La estética del chat queda en la revisión de UX/UI ABET.

## Publicación de la versión 0.24.0

Jefferson autoriza la publicación el 2026-12-26 con «publica todo» (T976, T980 y T995) y confirma las claves el 2026-12-28. Las dos entregas de la spec 028 se publican el 2026-12-28 a las 19:48 (Lima) con estos commits de `main` y sus Releases.

- Back `76d7bed53fb7ccfe181cf3b7917b2fbfc064f1f7`, [PR #234](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/234) y [Release y tag v0.24.0](https://github.com/jeffangeloss/ABET-ULIMA-Back/releases/tag/v0.24.0).
- Front `8545f4883af015ca7713cb9b46bb26b711b877b3`, [PR #216](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/216) y [Release y tag v0.24.0](https://github.com/jeffangeloss/ABET-ULIMA-Front/releases/tag/v0.24.0).

QA ABET comprueba el 2026-12-28 que Neon principal está en Flyway 1.26 desde el 2026-12-26, con V1_25 y V1_26 aplicadas antes del despliegue. Las seis tablas tienen 0 filas y los permisos de `abet_app` coinciden con `crear_rol_app.sql`. En Production están configuradas `RESEND_API_KEY` y `RESEND_FROM_EMAIL`.

Las comprobaciones de la publicación registran 401 en las rutas nuevas sin cookie y 422 al solicitar un código de ingreso con cuerpo vacío. La pantalla de ingreso abre a 1440 y 390 px sin errores. Entre las 19:48 y las 20:05 (Lima) no se observan errores de ejecución.

Quedan por verificar en Production la entrega del correo con el código, el chat con mensajes y los 5xx del borde sin registro.

---

# Auditoría de las historias de la entrega 4 de la spec 028, «Avisos y mensajes»

Este apartado cruza cada escenario de la entrega 4 (US-400 a US-405, el hilo entre la coordinación del curso y la de la carrera) con su prueba y su resultado. Los seis `.feature` contienen 45 escenarios, 35 con pasos de pytest-bdd en el Back, 9 delegados a Vitest en el Front y 1 de `@playwright`. La revisión es de QA ABET (ABET-23) sobre el Back `ade3677` (PR #242) y el Front `3c63f8b` (PR #225), más el humo de `c9e6c54`, que no cambia `src/`. Ningún defecto hallado impide que la entrega pase a `develop`.

## Corridas del 2026-12-29 (entrega 4)

| Comando | Resultado |
| --- | --- |
| `uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py tests/test_mensajes_base_028.py --cucumberjson=<informe>` en el Back `ade3677`, con la base desechable de las pruebas | 124 aprobadas en 35,5 s. El informe trae los 35 escenarios del Back, que con las filas de sus esquemas son 66 casos. |
| `npx vitest run tests/spec028 --reporter=json --outputFile=<informe>` del Front `c9e6c54` | 324 aprobadas, 0 fallidas y 0 pendientes en 21 archivos, con los 9 escenarios delegados. |
| `HUMO_028_CARRERA=1 npx playwright test e2e/humo_028_carrera.spec.ts --project=otros` sobre `bash scripts/api_local.sh --sin-https --humo-025` del Back `ade3677` y el `vite build` del Front `3c63f8b`, a 375 y 1100 px (T1013) | 10 aprobadas y 8 omitidas, que son las de las dos pasadas siguientes. Las sesiones son de la coordinación del curso, de dos cuentas de la carrera y de un docente. |
| `HUMO_028_CARRERA=front-viejo`, el Front 0.24.0 con el Back nuevo | 4 aprobadas. El Front publicado conserva sus conversaciones y no muestra el hilo. |
| `HUMO_028_CARRERA=back-viejo`, el Front nuevo con el Back 0.24.0 (SC-191) | 4 aprobadas. Sin las claves nuevas no hay hilo, entrada nueva ni error a la vista. |
| `e2e/humo_028.spec.ts`, `e2e/humo_028_mensajes.spec.ts` y `e2e/humo_025.spec.ts`, cada uno en su base | 31 aprobadas y 6 omitidas, 12 aprobadas y 6 omitidas, y 22 aprobadas en dos corridas sobre la misma base. |
| `bash db/pruebas/correr_pruebas.sh` dentro de un clúster desechable ajeno al guion | «RESULTADO: todo pasó». El clúster sigue vivo y sin bases ni roles sobrantes. |

## Escenario, prueba y resultado (entrega 4)

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-400 | `hilo_con_la_carrera.feature` · Cada coordinación lee los mismos mensajes del hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-400 | `hilo_con_la_carrera.feature` · Nadie más lee el hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 6 filas) | pasa |
| US-400 | `hilo_con_la_carrera.feature` · Todas las cuentas de la carrera leen y escriben en el mismo hilo | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-400 | `hilo_con_la_carrera.feature` · Un curso en el plan de dos carreras tiene dos hilos separados | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-400 | `hilo_con_la_carrera.feature` · Un curso fuera del plan vigente no tiene hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-400 | `hilo_con_la_carrera.feature` · La lista nombra a la otra coordinación sin datos de personas | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-400 | `hilo_con_la_carrera.feature` · Una petición mal dirigida al hilo con la carrera se rechaza | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-400 | `hilo_con_la_carrera.feature` · Las filas de carrera no abren las conversaciones con los docentes | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · El primer mensaje de cualquiera de los dos lados abre el hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · Nadie más escribe en el hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 5 filas) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · El hilo con la carrera aplica las mismas reglas de texto | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 4 filas) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · El cupo por minuto suma las conversaciones y los hilos con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · Un reintento en el hilo con la carrera no duplica el mensaje | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · Una clave usada con un docente no sirve para el hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · Dos primeros mensajes a la vez abren un solo hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · El hilo con la carrera de un periodo cerrado se lee y no se escribe | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-401 | `escribir_en_el_hilo_con_la_carrera.feature` · Un mensaje del hilo con la carrera no se edita ni se borra | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · La lista dice con qué coordinación es cada hilo | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · Un aviso dice quién lee el hilo con la carrera antes de escribir | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · El mensaje de otra cuenta de la misma carrera no dice «Usted» | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 1 prueba) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · La cuenta que solo coordina la carrera ve «Mensajes» en el menú | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · Sin el hilo con la carrera en el Back la cuenta de la carrera no ve la entrada | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · La lista vacía explica a cada cuenta quién aparece | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 3 pruebas) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · El hilo con la carrera se abre solo desde «Mensajes» | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 4 pruebas) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · Quien dicta un curso y coordina su carrera distingue sus dos hilos | `ABET-ULIMA-Front/tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx` (Vitest, 1 prueba) | pasa |
| US-402 | `pantalla_del_hilo_con_la_carrera.feature` · Las dos coordinaciones conversan en teléfono y en computadora | `ABET-ULIMA-Front/e2e/humo_028_carrera.spec.ts` (Playwright, 2 filas, a 375 y 1100 px) | pasa |
| US-403 | `sin_leer_del_hilo_con_la_carrera.feature` · La ruta 34 cuenta el hilo con la carrera en su propia clave | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-403 | `sin_leer_del_hilo_con_la_carrera.feature` · El mensaje de otra cuenta del mismo lado no cuenta como sin leer | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-403 | `sin_leer_del_hilo_con_la_carrera.feature` · Cada cuenta de la carrera guarda su propia lectura | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-403 | `sin_leer_del_hilo_con_la_carrera.feature` · Nadie más marca leído el hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-403 | `sin_leer_del_hilo_con_la_carrera.feature` · Un mensaje de un docente no sirve para marcar leído el hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-403 | `sin_leer_del_hilo_con_la_carrera.feature` · La campana, el panel y «Mi siguiente paso» cuentan el hilo con la carrera | `ABET-ULIMA-Front/tests/spec028/sin_leer_del_hilo_con_la_carrera.test.tsx` (Vitest, 2 pruebas) | pasa |
| US-404 | `relevo_en_el_hilo_con_la_carrera.feature` · Quien recibe la asignación hereda el hilo con la carrera como leído | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-404 | `relevo_en_el_hilo_con_la_carrera.feature` · Quien coordina el curso y su carrera escribe del lado del curso en el suyo | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-404 | `relevo_en_el_hilo_con_la_carrera.feature` · Quien coordina un curso y la carrera escribe del lado de la carrera en los demás | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-404 | `relevo_en_el_hilo_con_la_carrera.feature` · Sin otra cuenta activa del otro lado el hilo con la carrera no existe | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 3 filas) | pasa |
| US-404 | `relevo_en_el_hilo_con_la_carrera.feature` · Un hilo con mensajes que pierde a la otra parte queda de solo lectura | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-404 | `relevo_en_el_hilo_con_la_carrera.feature` · Un curso que sale del plan vigente cierra su hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-405 | `reserva_del_hilo_con_la_carrera.feature` · El docente recibe lo mismo con el hilo con la carrera y sin él | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 8 filas) | pasa |
| US-405 | `reserva_del_hilo_con_la_carrera.feature` · Las claves nuevas valen cero y vacío para todo docente | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-405 | `reserva_del_hilo_con_la_carrera.feature` · El docente que dejó el curso no llega al hilo con la carrera | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-405 | `reserva_del_hilo_con_la_carrera.feature` · La migración conserva las conversaciones con los docentes | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |
| US-405 | `reserva_del_hilo_con_la_carrera.feature` · La base rechaza una conversación con dos contrapartes o con ninguna | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-405 | `reserva_del_hilo_con_la_carrera.feature` · La consulta de control encuentra un lado que no es del hilo | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd, 2 filas) | pasa |
| US-405 | `reserva_del_hilo_con_la_carrera.feature` · El hilo con la carrera queda fuera del respaldo, los reportes y los registros | `tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py` (pytest-bdd) | pasa |

Total, 45 escenarios, 44 con prueba automática que pasa y 1 de humo que pasa.

## Defectos hallados (entrega 4)

Los dos son de gravedad baja y no se corrigen aquí.

**D-3 · baja · abierto · Back, `db/pruebas/correr_pruebas.sh`.** Si la variable `CLUSTER_CARPETA` llega exportada desde el entorno y la corrida falla, el guion apaga ese clúster ajeno y borra su carpeta. Se repite con un clúster propio, su carpeta en `CLUSTER_CARPETA` y un fallo provocado. Nada del repositorio exporta esa variable. Basta un `unset CLUSTER_CARPETA` al comienzo del guion.

**D-4 · baja · abierto · hueco de la spec, no del código.** Una cuenta coordina el curso y la carrera, escribe del lado del curso y después pierde el curso. Desde entonces lee del lado de la carrera, y su propio mensaje le cuenta como sin leer (la ruta 34 pasa de 0 a 1). FR-396 cuenta por lado y el código la cumple. Ningún escenario describe este relevo.

## Permisos, reserva y concurrencia (entrega 4)

Comprobado con la API real en el clúster desechable, con cuentas inventadas.

- El docente del curso, la coordinación de otro curso y la de otra carrera reciben el mismo 403 con hilo y sin él. Una coordinación de otro curso que dicta en este tampoco nota el hilo, caso sin escenario propio.
- El docente recibe las mismas respuestas de las rutas 34, 39 y 40 antes y después de que las coordinaciones conversan. Un docente retirado recibe 403 y una cuenta de baja, 401.
- Doce primeros envíos simultáneos abren un solo hilo. La misma clave enviada ocho veces a la vez da un 201 y siete 200. Veinticuatro envíos simultáneos entre los dos tipos de conversación dan diez 201 y catorce 429. Una clave usada en un tipo da 409 en el otro.
- Sin otra cuenta activa del otro lado, el hilo con mensajes responde 200 de solo lectura y el envío, 409.
- Ninguna respuesta del hilo trae nombre, correo ni identificador de una cuenta, y el registro de la aplicación no lleva el texto de los mensajes.

## Migración (entrega 4)

V1_27 sobre una base en V1_26 con mensajes conserva conversaciones, mensajes y lecturas. El Back 0.24.0 da las mismas respuestas antes y después de V1_27, también con un hilo guardado, y sigue enviando con 201. `crear_rol_app.sql` se aplica dos veces sin error y no da `UPDATE` ni `DELETE`. Las consultas de control quedan en 0 filas. El orden inverso no sirve, porque el Back nuevo sobre V1_26 falla en las rutas 34 y 39 para las coordinaciones. V1_27 va primero, como dice `plan.md`.

## Costo (T1014, parte local)

Medido en el clúster desechable con un periodo inventado de 60 cursos, 240 secciones y 7 200 mensajes, un solo proceso y peticiones secuenciales. La mediana de la CPU por petición va en ms.

| Ruta y cuenta | Back nuevo | Back 0.24.0 |
| --- | --- | --- |
| 34, carrera | 1,93 | 2,27 |
| 34, docente | 1,87 | 2,53 |
| 39, carrera | 1,93 | 1,53 |
| 39, docente | 1,60 | 1,87 |

- Las cuatro quedan lejos de los 35 ms por petición de `plan.md`. El equipo tenía otra carga, así que las diferencias de décimas entre versiones no prueban una mejora.
- Con la cuenta de carrera, `EXPLAIN (ANALYZE, BUFFERS)` da 4,69 ms y 1130 buffers en `_LISTA`, 0,72 ms y 392 en `_LISTA_CARRERA`, y 0,81 ms y 104 en `_HILOS_SIN_LEER`. Con la de docente, `_LISTA` da 4,44 ms y 1135, y las consultas de hilos no se ejecutan.
- T1014 sigue abierta. Falta la medida en `develop` con Neon, que necesita V1_27 allí (T1016). La CPU de Vercel en la entrega 2 fue de 15 a 25 veces la local.

## Segunda lectura (entrega 4)

La hizo OpenCode con `deepseek-v4.1-flash-free`, que no es Claude ni Codex, sobre el diff del Back y sin ejecutar nada. No confirma ningún defecto. Anota riesgos bajos, que son D-3, la comparación textual de rutas en la guarda de `correr_pruebas.sh` y la falta de un escenario para la coordinación de otro curso que dicta en este. QA ABET repitió D-3 y probó el último caso con la API, que pasa.

## No verificado (entrega 4)

- Neon. V1_27 no está aplicada en ninguna rama, y no hay medida de las rutas 34 y 39 en `develop`.
- Las cuentas reales y sus contraseñas, pendientes de Jefferson.
- Safari y Firefox. El humo corre solo en Chromium.
- La suite completa del Back en la máquina de QA ABET. La corre el check `pruebas` del PR.
