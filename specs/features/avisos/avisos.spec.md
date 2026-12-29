---
name: Avisos
description: Recordatorio de la coordinación del curso con su lectura, fecha límite del registro por carrera y lo que la campana recibe de cada cuenta (rutas 34 a 38), sin datos de personas.
targets:
  - ../../../app/rutas/avisos.py
  - ../../../abet_carga/avisos.py
  - ../../../app/permisos.py
  - ../../../db/migration/V1_25__avisos.sql
  - ../../../db/plataforma/neon/crear_rol_app.sql
  - ../../../db/pruebas/pruebas.sql
---

# Avisos

> **Estado al 2026-12-24.** Jefferson aprueba la spec 028 ese día, con la fusión del [PR #223](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/223). Las reglas llegan con T962, antes de su código. J-218 rige con el valor propuesto y se puede cambiar.

Esta spec viva fija qué entregan las rutas 34 a 38 de `docs/03-api/contrato.md` del Front (sección 26). Un recordatorio es el aviso que envía la coordinación del curso y se guarda. Los avisos de estado salen de lo que falta, los calcula el Front con la función de «Mi siguiente paso» y no se guardan (AD-494).

## User Stories

| ID | Descripción | Spec |
| --- | --- | --- |
| US-384 | La campana y su contador en la cabecera | spec 028 |
| US-385 | El panel dice los mismos pasos que «Mi siguiente paso» | spec 028 |
| US-386 | La coordinación del curso envía un recordatorio | spec 028 |
| US-387 | El profesor recibe el recordatorio y su lectura queda anotada | spec 028 |
| US-388 | La coordinación recuerda desde «Avance del registro» y ve si se leyó | spec 028 |
| US-389 | La coordinación de la carrera fija la fecha límite | spec 028 |
| US-390 | El aviso cambia de tono cuando la fecha se acerca y cuando vence | spec 028 |
| US-391 | Los avisos no llevan datos de personas | spec 028 |

## Business Rules

### BR-AVISOS-01: Quién usa cada ruta
- Las cinco rutas exigen la sesión y responden 401 sin ella. La ruta 34 sirve a toda cuenta y trae solo lo suyo, y la 35 exige ser destinatario y seguir dictando la sección.
- Las rutas 36 y 37 son de la coordinación del curso, con `puede_analizar_curso()`. La ruta 38 es de la coordinación de la carrera, con `puede_fijar_fecha()`, que pide una cuenta COORDINADOR activa con la fila de esa carrera en `acceso.coordinacion_alcance`. No usa `alcance_de()`, que da CARRERA también a una cuenta sin filas.
- Un profesor recibe en las rutas 36 a 38 el 403 «Esta página es de la Coordinación.». Un curso ajeno responde «El curso no está a su cargo.» y una carrera ajena, o que no existe, «La carrera no está a su cargo.».
- El orden de los errores es 401, 403 de rol, 422 de la consulta, 403 del curso o de la carrera, 422 del cuerpo, 403 de la sección y 409. La ruta 35 no tiene consulta y da el 422 del cuerpo antes del 403.
- Toda escritura comprueba el permiso dentro de su transacción (AD-507).
- **Fuente**: US-386 a US-389, FR-357, FR-362, FR-364, AD-498 y AD-507 de la spec 028.
- **Prueba** (`enviar_recordatorio.feature`, `recibir_recordatorio.feature`, `recordar_desde_p7.feature` y `fijar_fecha_limite.feature`): «Solo la coordinación del curso envía recordatorios», «La coordinación anterior pierde el envío en su petición siguiente», «Sin sesión no se leen ni se anotan avisos», «El estado de los recordatorios es solo de la coordinación del curso», «Solo la coordinación de la carrera fija y lee su fecha», «Una carrera ausente o mal formada se rechaza al leer y al fijar» y «Una carrera ajena y una que no existe responden lo mismo».

### BR-AVISOS-02: Qué sección está pendiente y a quién se le recuerda
- Una sección está pendiente en la etapa SIN_CARGA o CON_RECHAZO, o con una carga publicada sin declaración. SIN_PLAN y SIN_PROFESOR no lo están, y un borrador posterior a la declaración tampoco ni se revela.
- Los destinatarios son las cuentas activas que dictan la sección con la regla de `secciones_donde_sube()`, sin contar a quien envía.
- Pendiente, con destinatario y recordada hoy son tres preguntas, y las responde una sola función de `abet_carga/avisos.py`, que usan las rutas 34, 36 y 37.
- **Fuente**: US-386, FR-355 y AD-496 de la spec 028.
- **Prueba** (`enviar_recordatorio.feature` y `recibir_recordatorio.feature`): «Una sección que no espera al profesor no recibe recordatorio», «Los cambios sin declarar no se revelan a la coordinación», «Una sección compartida llega a cada docente activo», «Quien envía no se recuerda a sí mismo», «Una carga publicada sin docente activo no tiene a quién recordar» y «Una fila docente fuera del alcance de la coordinación no da avisos».

### BR-AVISOS-03: El envío del recordatorio
- La ruta 37 recibe de 1 a 100 secciones sin repetir y responde 201 con `enviados` y `omitidas`, por número de sección. Una omitida lleva el primer motivo que se cumple de SIN_PENDIENTE, SIN_DESTINATARIO y RECIENTE.
- Si no envía ninguna, responde 409 solo con `detail`, el motivo de la sección de menor número. Un periodo que no es el vigente responde 409, y una sección ajena al curso responde 403 sin enviar nada.
- Una sección recibe un recordatorio por día de Lima como máximo, garantizado por un índice único sobre la hora del envío. El envío va en una sola transacción con sus destinatarios, y las secciones se escriben en orden de `seccion_id`.
- El recordatorio lleva un texto fijo. La base no guarda ninguna nota (J-226).
- **Fuente**: US-386, FR-359, FR-360, AD-497, J-219 y J-226 de la spec 028.
- **Prueba** (`enviar_recordatorio.feature`): «El recordatorio de una sección llega a quien la dicta», «El envío a todas alcanza solo a las secciones con pasos pendientes», «Una sección recibe un recordatorio por día como máximo», «Al día siguiente se puede recordar otra vez», «Dos envíos a la vez dejan un solo recordatorio», «Una sección de otro curso rechaza el envío entero», «Un cuerpo mal formado se rechaza antes de mirar de quién es la sección», «Un periodo que no es el vigente no recibe recordatorios», «Una falla a mitad del envío no deja nada guardado» y «Una lista de secciones mal formada no envía nada».

### BR-AVISOS-04: Lo que recibe el docente y su lectura
- En la entrega 4 (FR-396), la ruta 34 siempre devuelve `sin_leer_con_la_carrera`. Cuenta hilos con mensajes sin leer de la otra coordinación. Para una cuenta PROFESOR vale 0. `sin_leer` y `conversaciones_sin_leer` conservan su cálculo.
- La ruta 34 trae los recordatorios de la cuenta en el periodo vigente, solo de secciones todavía pendientes que la cuenta sigue dictando y el último de cada una. `sin_leer` cuenta los que no tienen lectura, y no suma los pasos pendientes (J-218). No dice quién lo envió.
- La ruta 35 recibe de 1 a 50 `recordatorio_id` sin repetir y responde 204. Anota la primera lectura y la conserva, también si la sección ya se resolvió o hay un recordatorio más nuevo.
- Si alguno no es de la cuenta, no existe o es de una sección que ya no dicta, responde 403 «El aviso no está a su cargo.» y no anota ninguno.
- **Fuente**: US-387, FR-356 y FR-357 de la spec 028.
- **Prueba** (`recibir_recordatorio.feature`): «La ruta 34 trae solo los recordatorios de la cuenta», «Leer dos veces conserva la primera hora», «Nadie anota la lectura de otra persona», «Una lista de recordatorios mal formada no anota ninguna lectura», «El recordatorio se retira cuando la sección ya no lo necesita», «Quien deja la sección deja de recibir y de anotar su recordatorio», «Un aviso resuelto entre las dos peticiones se anota igual» y «Un pedido con un aviso ajeno no anota ninguno».

### BR-AVISOS-05: Lo que ve la coordinación del curso
- La ruta 36 da por sección `pendiente`, `docentes`, `recordada_hoy` y `ultimo`, que es `null` si la sección nunca se recordó, y la fecha límite del curso, que es `null` si no tiene. Los números de `ultimo` son los del envío.
- La respuesta dice cuántos docentes leyeron y no quiénes. No trae nombres, correos ni identificadores de cuenta.
- **Fuente**: US-388, FR-358 y J-227 de la spec 028.
- **Prueba** (`recordar_desde_p7.feature`): «La ruta 36 no nombra a los docentes ni trae correos» y «Una sección que nunca se recordó trae su último recordatorio en null».

### BR-AVISOS-06: La fecha límite de la carrera
- Cada carrera tiene una sola fecha por periodo. La ruta 38 la fija, la cambia o la quita en el periodo vigente, entre hoy y 180 días después en hora de Lima, y de dos cambios a la vez queda el último confirmado. `GET` y `PUT` responden lo mismo.
- La fecha de un curso es la de la carrera cuyo plan de estudios vigente en el periodo lo trae. Si son varias con fecha, vale la más próxima, aunque ya esté vencida, y si ninguna la tiene es `null`. La resuelve una sola función, que usan las rutas 34 y 36.
- La fecha solo recuerda. Ninguna ruta de carga ni de declaración la lee.
- **Fuente**: US-389, FR-361, FR-363, AD-498 y D-132 de la spec 028.
- **Prueba** (`fijar_fecha_limite.feature`): «La coordinación fija, cambia y quita la fecha de su carrera», «Una fecha que no sirve se rechaza sin guardar nada», «Hoy es el día de Lima y no el del servidor», «El último día permitido se acepta», «Leer la fecha responde lo mismo que fijarla», «La fecha vale para todos los cursos de la carrera en ese periodo», «Un curso de dos carreras toma la fecha más próxima», «Un curso fuera del plan vigente de la carrera no toma su fecha», «Una cuenta con dos carreras fija la fecha de cada una por separado», «Un periodo que no es el vigente no admite fecha», «Dos cambios a la vez dejan el último confirmado» y «La fecha vencida no bloquea ninguna carga ni declaración».

### BR-AVISOS-07: El estado de la fecha
- El estado es EN_PLAZO, CERCA desde 3 días antes o VENCIDA desde el día siguiente, y `dias` es la diferencia con hoy, negativa si venció. Los calcula el Back con el día de Lima, y el navegador no los recalcula.
- **Fuente**: US-390, FR-363 y J-220 de la spec 028.
- **Prueba** (`tono_por_fecha.feature`): «La ruta 34 dice el estado de la fecha con el día de Lima».

### BR-AVISOS-08: Los avisos no llevan datos de personas
- Las respuestas traen listas cerradas de claves, sin nombres, correos ni códigos de estudiante, y toda respuesta lleva `Cache-Control: no-store`. Las tres tablas de V1_25 no tienen texto libre.
- `abet_app` lee las tres tablas, inserta por columnas y actualiza solo `recordatorio_destinatario.leido_en` y las tres columnas de la fecha, sin DELETE ni TRUNCATE. `abet_lectura` y `powerbi_lectura` no las leen.
- Las líneas del registro son `recordatorio_enviado`, `aviso_leido` y `fecha_limite_fijada`, con `usuario_id`, el curso o la carrera y conteos.
- Q29 devuelve los recordatorios sin destinatarios, con quien los envía de destinatario o leídos antes de su envío, y ningún relevo de personas la mueve de 0.
- **Fuente**: US-391, FR-354, FR-364, FR-365, FR-384 y AD-506 de la spec 028.
- **Prueba** (`privacidad_de_los_avisos.feature`): «Las respuestas de los avisos traen solo sus claves», «La base no tiene dónde escribir un texto en el recordatorio», «El rol de la aplicación no borra ni reescribe avisos», «La línea del registro lleva solo identificadores y cuentas», «La consulta de control encuentra un recordatorio imposible» y «El respaldo excluye los mensajes antes de que existan sus tablas».

### BR-AVISOS-09: La campana, el panel y «Mi siguiente paso» dicen lo mismo
- Una sola lectura de la ruta 34 sirve a la campana, al panel y a P13, sin consulta por reloj, y una sola función del Front la une a los documentos de la llegada (AD-495 y AD-508).
- La fecha y el recordatorio salen solo en los pasos 1 a 3 de un R-17, sin cambiar el orden, la marca «Ahora» ni el conteo del menú. Sin la ruta 34, las pantallas se dibujan completas.
- **Fuente**: US-384, US-385, US-390 y FR-366 a FR-371 de la spec 028.
- **Prueba** (`campana_en_la_cabecera.feature`, `panel_con_los_pasos.feature` y `tono_por_fecha.feature`): «El contador cuenta los recordatorios sin leer y no repite el conteo del menú», «El panel y «Mi siguiente paso» nombran los mismos documentos en el mismo orden» y «La fecha sale solo mientras el R-17 espera al docente».

## Verification

La más reciente va primero, y cada línea lleva la fecha, el comando, el archivo de prueba y las reglas que cubre. La parte del Front y el humo se suman con T975.

```text
- 2026-12-24 · HUMO_028=1 npx playwright test e2e/humo_028.spec.ts --project=otros sobre api_local.sh --humo-025 del Back 5ecd190 y el vite build del Front en 3d12c59, la corrección de D-1 (31 passed en 42,6 s, sin fallo esperado) · e2e/humo_028.spec.ts del Front, rama test/028-humo-avisos (PR #210) · BR-AVISOS-01 a BR-AVISOS-09 con un 401 a mitad de «Avance del registro», en el envío del recordatorio y en el PUT de la fecha, que lleva al ingreso (D-1, T974)
- 2026-12-24 · HUMO_028=1 npx playwright test e2e/humo_028.spec.ts --project=otros sobre api_local.sh --humo-025 del Back 5ecd190 y el vite build del Front en fd42166, a 375x812 y 1100 px (31 passed en 52,2 s, con D-1 como fallo esperado), la misma ruta con el Back 6e9d1c4 sin las rutas 34 a 38 (6 passed) y HUMO_025=1 e2e/humo_025.spec.ts con la enmienda de SC-158, con fecha y recordatorio y sin ellos (22 passed en cada base) · e2e/humo_028.spec.ts y e2e/humo_025.spec.ts del Front, rama test/028-humo-avisos · BR-AVISOS-01 a BR-AVISOS-09 de punta a punta con la API real, el 409, el 500 y el 401 de las rutas 34 a 38, el 404 de un Back sin ellas y que «Mi siguiente paso» no cambia con la fecha ni el recordatorio (T974); D-1, un 401 de las rutas 36 a 38 que no llevaba al ingreso, se encontró aquí y se corrige en 3d12c59
- 2026-12-24 · npx vitest run tests/spec028 tests/spec025 sobre el Front b516cec (408 passed en 37 archivos) y uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_avisos_028_feature.py tests/test_api_avisos_028.py tests/test_rutas_protegidas.py tests/test_permisos.py sobre el Back 5ecd190 (225 passed en 52,8 s) · tests/spec028 del Front y test_avisos_028_feature.py del Back · BR-AVISOS-01 a BR-AVISOS-09 en los 102 escenarios de la entrega 1, auditados en specs/028-avisos-y-mensajes/audit.md (T970 a T973 y T975)
- 2026-12-24 · uv run --frozen pytest -q tests/aceptacion/pasos/test_avisos_028_feature.py sobre 7783baa con los pasos de esta rama (95 passed en 21,66 s, 52 escenarios del Back), la suite completa en seis partes (6446 passed y 11 skipped) y con ocho daños al código, uno por corrida, que hacen fallar al menos un escenario cada uno · test_avisos_028_feature.py · BR-AVISOS-01 a BR-AVISOS-08 en lo que prueba el Back (T969)
- 2026-12-24 · uv run --frozen pytest -q tests/test_api_avisos_028.py tests/test_rutas_protegidas.py tests/test_permisos.py sobre 7783baa (128 passed) · test_api_avisos_028.py · BR-AVISOS-01 a BR-AVISOS-08 (T966 a T968)
```
