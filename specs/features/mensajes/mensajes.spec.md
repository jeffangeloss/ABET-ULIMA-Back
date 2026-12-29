---
name: Mensajes
description: Conversación de solo texto entre la coordinación de un curso y cada uno de sus docentes, y hilo entre esa coordinación y la de la carrera (propuesto), con quién la lee, qué texto se acepta, qué cuenta como sin leer y dónde quedan los mensajes (rutas 39 a 42).
targets:
  - ../../../app/rutas/mensajes.py
  - ../../../app/rutas/avisos.py
  - ../../../app/permisos.py
  - ../../../db/migration/V1_26__mensajes.sql
  - ../../../db/plataforma/neon/crear_rol_app.sql
  - ../../../db/pruebas/pruebas.sql
---

# Mensajes

> **Estado al 2026-12-24.** Jefferson aprueba la spec 028 ese día, con la fusión del [PR #223](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/223). Las reglas llegan con T981, antes de su código, y las tablas con T983. J-221, J-222, J-223 y J-225 rigen con el valor propuesto y se pueden cambiar. La entrega 2 se publica solo cuando Jefferson lo pida (SC-186).

> **Enmienda propuesta el 2026-12-29 (ABET-23).** BR-MENSAJES-10 a BR-MENSAJES-13 describen el hilo entre la coordinación del curso y la de la carrera. El Gerente ABET la aprueba ese día (T1004). Su código y V1_27 llegan con T1006 a T1012, y V1_27 no está aplicada en Neon. BR-MENSAJES-01 a BR-MENSAJES-09 siguen vigentes para las conversaciones con los docentes, con los cambios fechados que cada una nombra.

Esta spec viva fija qué hacen las rutas 39 a 42 y las tablas de V1_26. Una conversación es el hilo de un curso, un periodo y un docente. Sus dos partes son ese docente y la coordinación del curso, sea quien sea la persona que la ejerce. Los campos que la spec 028 no fijaba los decide el Gerente ABET el 2026-12-24, y constan en BR-MENSAJES-01 a BR-MENSAJES-04, BR-MENSAJES-09 y `plan.md`.

## User Stories

| ID | Descripción | Spec |
| --- | --- | --- |
| US-392 | Solo sus dos partes leen una conversación | spec 028 |
| US-393 | Enviar un mensaje de solo texto | spec 028 |
| US-394 | La pantalla «Mensajes» | spec 028 |
| US-395 | La conversación abierta se pone al día sin recargar la pantalla | spec 028 |
| US-396 | Los mensajes sin leer suman en la campana | spec 028 |
| US-397 | Qué pasa si cambia la coordinación o el docente | spec 028 |
| US-398 | Los mensajes quedan fuera de los respaldos, los reportes y los registros | spec 028 |
| US-400 | Las dos coordinaciones leen su hilo y nadie más | spec 028, enmienda del 2026-12-29 |
| US-401 | Cualquiera de las dos coordinaciones escribe | spec 028, enmienda del 2026-12-29 |
| US-402 | «Mensajes» abre el hilo con la carrera | spec 028, enmienda del 2026-12-29 |
| US-403 | Los mensajes del hilo suman en la campana | spec 028, enmienda del 2026-12-29 |
| US-404 | Quién hereda el hilo y de qué lado escribe cada cuenta | spec 028, enmienda del 2026-12-29 |
| US-405 | El docente no sabe del hilo y lo anterior no cambia | spec 028, enmienda del 2026-12-29 |

## Business Rules

### BR-MENSAJES-01: Quién es parte de una conversación
- Las cuatro rutas exigen la sesión y responden 401 sin ella. `parte_de_la_conversacion()` decide el papel de la cuenta con las filas de hoy, en cada petición, y la usan las rutas 40 a 42.
- Es docente del curso quien `secciones_donde_sube()` acepta en alguna de sus secciones, y es su coordinación quien pasa `puede_analizar_curso()`. Una cuenta tiene un solo papel por curso y periodo, y quien cumple los dos es la coordinación, así que nadie conversa consigo mismo. Quien conversa como docente y después deja de serlo queda ante la coordinación como un docente retirado.
- La coordinación de la carrera no es parte de una conversación con un docente. Cambio propuesto del 2026-12-29, es parte solo del hilo con la carrera (BR-MENSAJES-10). El Director que dicta una sección entra como docente, y una fila docente fuera del alcance de una cuenta COORDINADOR no da nada.
- La coordinación nombra la conversación con `profesor` y el docente no lo manda. Sin `profesor` la cuenta actúa como docente y con él como coordinación.
- Toda cuenta que no es parte recibe el mismo 403, «La conversación no está a su cargo.», también si el docente no existe o nunca conversó y ya no dicta el curso.
- El orden de los errores es 401, 422 de la consulta, 403, 422 del cuerpo, 409 y 429. El periodo, el curso y el docente van en la consulta, y toda respuesta lleva `Cache-Control: no-store`.
- `periodo` es opcional solo en la ruta 39, donde vale el vigente. En las rutas 40 a 42 su ausencia da el 422 del periodo, «El periodo no tiene la forma AAAA-C.». Un `profesor` que no es un entero positivo da el 422 genérico, «La petición no tiene la forma esperada.».
- **Fuente**: US-392, FR-364, FR-373, FR-375, AD-500, AD-505 y AD-507 de la spec 028. El docente que deja de serlo, el periodo opcional y el 422 de `profesor` son decisión del Gerente ABET del 2026-12-24.
- **Prueba** (`leer_la_conversacion.feature` y `enviar_mensaje.feature`): «Nadie más lee la conversación», «Una conversación ajena y una que no existe responden lo mismo», «El Director que dicta una sección lee solo su propia conversación», «La coordinación que dicta en su curso no conversa consigo misma», «Una fila docente fuera del alcance de la coordinación no abre conversaciones» y «Nadie escribe en una conversación ajena».

### BR-MENSAJES-02: La lista de conversaciones
- La ruta 39 trae las parejas posibles de la cuenta en el periodo, con mensajes o sin ellos. A la coordinación le suma las conversaciones que existen con quien dejó el curso, y el docente conserva la suya aunque el curso quede sin coordinación. En los dos casos `puede_escribir` es falso.
- Cada conversación trae `asignatura`, `lado`, `secciones`, `sin_leer`, `ultimo_en` y `puede_escribir`. `secciones` es la lista de números como texto, en orden ascendente por su valor («851» antes que «1002»), y vacía si el docente ya no dicta el curso. `sin_leer` es un entero desde 0. `ultimo_en` es una hora ISO 8601 con el desfase de Lima, o `null` sin mensajes.
- Solo el lado COORDINACION recibe `profesor`, un entero, y `docente`, el nombre como texto o `null`. Es la excepción fechada de BR-RESULTADOS-18 (J-224). El docente no recibe el nombre, el correo ni el identificador de la coordinación en ninguna ruta.
- El orden es por asignatura, después por la menor de sus secciones, que se comparan por número si son solo cifras y por texto en el resto, que va después, con las conversaciones sin secciones al final de su curso, y por último por `profesor`. No cambia al llegar un mensaje.
- Un docente de un curso sin coordinación activa y sin mensajes no lo ve en la lista. La ruta 40 le responde 200 vacío con `puede_escribir` falso y la 41, el 409 del curso sin coordinación.
- **Fuente**: US-392, US-397, FR-374, AD-500 y J-224 de la spec 028. Los tipos y el orden son decisión del Gerente ABET del 2026-12-24.
- **Prueba** (`leer_la_conversacion.feature` y `cambio_de_personas.feature`): «La lista de la coordinación trae a cada docente de su curso una vez», «La lista nombra al docente solo ante la coordinación y nunca con su correo», «Ninguna ruta del chat dice al docente quién es la coordinación», «La coordinación encuentra la conversación de quien dejó el curso» y «El docente conserva su conversación en la lista cuando el curso queda sin coordinación».

### BR-MENSAJES-03: La lectura del hilo
- La ruta 40 da hasta 50 mensajes en orden, que son los últimos, los siguientes a `desde` o los anteriores a `antes`, con `hay_mas` y `puede_escribir`. Cada mensaje trae `mensaje_id`, `lado`, `texto` y `enviado_en`. Un `desde` o un `antes` que no es un entero positivo, y los dos a la vez, dan el 422 genérico.
- Una pareja posible sin mensajes recibe 200 vacío, y leer nunca crea la conversación. La respuesta no dice si la otra parte leyó.
- **Fuente**: US-392, US-395, US-396 y FR-375 de la spec 028. El 422 de `desde` y `antes` es decisión del Gerente ABET del 2026-12-24.
- **Prueba** (`leer_la_conversacion.feature`, `consulta_periodica.feature` y `mensajes_sin_leer.feature`): «Cada parte lee los mismos mensajes en orden», «Una pareja sin mensajes abre una conversación vacía», «Los mensajes llegan de 50 en 50», «Dos mensajes a la vez no dejan un hueco» y «La otra parte no ve si su mensaje se leyó».

### BR-MENSAJES-04: El envío de un mensaje
- La ruta 41 guarda un mensaje y el primero abre la conversación, que es una sola por periodo, curso y docente. Ninguna ruta edita ni borra mensajes.
- `clave_envio` es un UUID canónico de 36 caracteres, en minúsculas, que el Front genera, uno por mensaje, y repite solo al reintentar ese mismo mensaje. En la base es de tipo `uuid` y no se repite para un mismo autor. Si falta o está mal formada, la ruta responde el 422 genérico, «La petición no tiene la forma esperada.». No sale en ninguna respuesta ni línea del registro.
- El 201 trae el mensaje con las claves de la ruta 40 y el texto ya normalizado. El mismo autor con la misma clave, el mismo destino y el mismo texto normalizado recibe 200 con el mismo objeto, sin gastar cupo. Con otro destino u otro texto recibe 409 sin ningún mensaje.
- Una cuenta envía 10 mensajes por minuto como máximo, contados entre todas sus conversaciones, y el siguiente recibe 429 (J-225). Dos envíos a la vez no pasan del cupo.
- Los 409 se miran en este orden y sale el primero que se cumple, que es clave ya usada, periodo que no es el vigente, docente que ya no dicta el curso y curso sin coordinación activa.
- Cada envío toma primero el bloqueo de su autor y después el de su conversación, y recién entonces comprueba el permiso, la clave, el 409 y el cupo e inserta. Así el orden de los identificadores es el de confirmación. `enviado_en` es la hora de guardar el mensaje y no la de empezar a esperar, así que sigue ese mismo orden.
- **Fuente**: US-393, FR-376, FR-378, AD-501, AD-506 y J-225 de la spec 028. La forma de `clave_envio`, la respuesta y el orden de los 409 son decisión del Gerente ABET del 2026-12-24.
- **Prueba** (`enviar_mensaje.feature`): «El primer mensaje abre la conversación», «Un reintento no duplica el mensaje», «Una clave ya usada con otro envío se rechaza sin devolver el mensaje», «Demasiados mensajes seguidos esperan», «Los envíos a la vez no pasan del cupo», «Dos primeros mensajes a la vez abren una sola conversación» y «Un mensaje enviado no se edita ni se borra».

### BR-MENSAJES-05: Qué texto se acepta
- El texto tiene de 1 a 1000 caracteres (J-221), contados después de la normalización de `app/rutas/mejora.py`. Uno vacío, uno sin ningún carácter visible y uno con un carácter de control distinto del salto de línea y la tabulación se rechazan. No son visibles los 29 blancos de `str.isspace()`, los `Default_Ignorable_Code_Point` de Unicode, como el espacio de ancho cero U+200B o el relleno coreano U+3164, ni el braille en blanco U+2800. La lista es `INVISIBLES` de `app/rutas/mensajes.py`, la misma de `ck_mensaje_texto`. Un texto con algo visible se guarda sin tocar esos caracteres, también un emoji compuesto con U+200D. La mitad suelta de un par sustituto de Unicode, que la base no puede guardar, recibe el mismo 422 que un carácter de control, antes de normalizar y de escribir en el registro.
- Un texto con 8 cifras seguidas que no son parte de un número más largo, o con forma de correo, se rechaza con 422 sin repetir el valor. La base aplica las mismas reglas al texto normalizado con una restricción propia, aunque la ruta falle.
- El filtro no promete más. Un nombre, una nota o un código escrito con espacios pasan, y Jefferson acepta ese riesgo, con el aviso fijo «No escriba nombres, códigos ni notas de estudiantes.» junto al campo (D-131).
- **Fuente**: US-393, FR-376, FR-377, D-131 y J-221 de la spec 028, y «Qué texto se acepta» de su `plan.md`.
- **Prueba** (`enviar_mensaje.feature` y `pantalla_mensajes.feature`): «El largo del mensaje tiene límites», «Un código o un correo rechaza el mensaje sin repetir el valor», «Un número que no es un código se acepta», «La base rechaza un código aunque la API se salte la validación», «La API y la base juzgan igual cada texto», «Lo que el filtro no reconoce se guarda» y «El aviso de privacidad está siempre a la vista junto al campo».

### BR-MENSAJES-06: Qué cuenta como sin leer
- La ruta 42 anota hasta qué mensaje de esa conversación leyó la cuenta, sin retroceder, y los anteriores cuentan como leídos. Un mensaje de otra conversación o que no existe responde 422, y la base impide guardarlo.
- Los mensajes del propio lado nunca cuentan como sin leer. Para la coordinación tampoco cuentan los anteriores a su asignación.
- La ruta 34 suma `conversaciones_sin_leer`, que cuenta conversaciones y no mensajes y entra en `sin_leer`, sin decir con quién son.
- **Fuente**: US-396, US-397 y FR-379 de la spec 028.
- **Prueba** (`mensajes_sin_leer.feature` y `cambio_de_personas.feature`): «La campana suma conversaciones y no mensajes», «El mensaje propio no cuenta como sin leer», «Abrir la conversación la marca leída hasta el último mensaje visto», «Nadie marca leída una conversación ajena», «Un mensaje de otra conversación no sirve para marcar la lectura», «Dos lecturas a la vez conservan la más avanzada» y «La coordinación nueva empieza con el historial leído».

### BR-MENSAJES-07: Qué pasa si cambian las personas
- La coordinación nueva del curso hereda sus conversaciones y la anterior pierde el acceso en su petición siguiente. El docente nuevo de una sección empieza con la suya vacía (J-223).
- El docente que deja el curso pierde el acceso y la coordinación conserva el hilo sin poder escribir en él. Quien conserva otra sección del curso no pierde nada.
- El docente que pasa a coordinar el curso deja de ver su conversación anterior, porque sería consigo mismo.
- Una conversación de un periodo anterior se lee con las filas de ese periodo y no se escribe.
- **Fuente**: US-397, FR-373, FR-374, FR-378 y J-223 de la spec 028.
- **Prueba** (`cambio_de_personas.feature`): «La coordinación nueva recibe las conversaciones del curso», «La coordinación anterior pierde el acceso en su siguiente petición», «El docente que deja el curso pierde el acceso y la coordinación conserva el hilo», «No se escribe a quien ya no dicta el curso», «El docente nuevo de la sección empieza con su conversación vacía», «Un curso sin coordinación activa no recibe mensajes», «Un periodo cerrado se lee y no se escribe», «El docente que llega a otra sección conserva su propia conversación», «El docente que pasa a coordinar el curso no conserva una conversación consigo mismo» y «Un docente retirado que nunca conversó responde como una conversación ajena».

### BR-MENSAJES-08: Dónde quedan los mensajes
- Las tres tablas de V1_26 viven en el esquema `acceso`. `abet_app` las lee, inserta por columnas y actualiza solo `conversacion_lectura.hasta_mensaje_id`, sin DELETE ni TRUNCATE. `abet_lectura` y `powerbi_lectura` no las leen.
- El respaldo lleva sus definiciones sin ninguna fila. `abet_respaldo` puede leerlas, y quien administra la base también.
- El texto de un mensaje sale solo en las respuestas correctas de las rutas 40 y 41. Las líneas del registro son `mensaje_enviado`, `mensaje_rechazado` y `conversacion_leida`, con `usuario_id`, el curso y el motivo o los conteos. Las dos primeras llevan el `estado` de la respuesta. `mensaje_rechazado` sale en un 403, un 422 del cuerpo, un 409, un 429 y un 500 de la ruta 41, y no en un 401 ni en un 422 de la consulta. Un 500 suma `error_interno` y tampoco lleva el texto.
- Sin un plazo de conservación no se borra ningún mensaje (D-131).
- Q30 devuelve el identificador de los mensajes con 8 cifras seguidas o forma de correo y de los que tienen un `lado` que contradice a su autor, nunca el texto. El lado PROFESOR es siempre el docente de la conversación y el lado COORDINACION nunca lo es, así que un relevo de personas no la mueve de 0.
- **Fuente**: US-398, FR-372, FR-377, FR-380, AD-499, AD-506 y D-131 de la spec 028.
- **Prueba** (`conservacion_de_mensajes.feature`): «Los roles de los reportes no leen los mensajes», «El respaldo lleva la tabla sin sus mensajes», «Ningún registro lleva el texto de un mensaje», «Mientras la carrera no fije un plazo no se borra ningún mensaje» y «La consulta de control encuentra un código en un mensaje».

### BR-MENSAJES-09: La conversación en las pantallas
- P15 «Mensajes», P3 y P4 de una sección y la fila de P7 abren la misma conversación con un solo componente, y en una pestaña hay como máximo una abierta. Los mensajes viven solo en la memoria de la pantalla.
- El menú trae «Mensajes» solo si la cuenta dicta o coordina un curso en el periodo vigente. Cambio propuesto del 2026-12-29, también si coordina una carrera (BR-MENSAJES-13). La entrada y los botones «Escribir» no salen si la ruta 34 responde 200 sin `conversaciones_sin_leer` o responde 404, porque ese Back no tiene chat. Ante otra falla de la ruta 34 la entrada se queda.
- La conversación vacía dice «Todavía no hay mensajes.» y no lleva otro texto. Los demás textos de P15 y de la conversación son los R28 de `plan.md`.
- La conversación se consulta al abrirla, al volver a la pestaña, después de enviar y con «Actualizar», una consulta a la vez y nunca por reloj (J-222, decisión del Gerente ABET del 2026-12-24). «Actualizar» está siempre a la vista en una conversación cargada. Si una consulta falla, lo leído sigue a la vista y no se reintenta sola. «Volver a cargar los mensajes» sale solo en la falla al abrir y en la de «Ver mensajes anteriores», y lo nuevo se reintenta con «Actualizar».
- El panel y P13 dicen con quién es cada conversación sin leer y llevan a P15, sin mostrar ningún texto.
- **Fuente**: US-394 a US-396, FR-381 a FR-383, FR-386, FR-387, AD-502 y AD-509 de la spec 028. La condición de la ruta 34 y los textos R28-036 a R28-044 son decisión del Gerente ABET del 2026-12-24, y la condición la prueban los dos escenarios que nombran el Back sin mensajes y la falla de la ruta 34.
- **Prueba** (`pantalla_mensajes.feature`, `consulta_periodica.feature` y `mensajes_sin_leer.feature`): «Un Back sin mensajes no muestra la entrada ni los botones», «Una falla de la ruta 34 no esconde la entrada», «Cada cuenta ve sus conversaciones con el nombre que le corresponde», «Solo una conversación está abierta a la vez», «Con la conversación a la vista no sale ninguna consulta por reloj» y «El panel dice con quién es cada conversación sin leer y la abre en «Mensajes»».

### BR-MENSAJES-10: Quién es parte del hilo con la carrera (propuesta, 2026-12-29)
- Hay un hilo por periodo, curso y carrera, si el curso está en el plan de estudios vigente de esa carrera en el periodo (BR-ACCESO-13). Un curso de dos carreras tiene dos hilos separados.
- Lo leen y escriben toda cuenta activa que pasa `puede_analizar_curso()` en el curso y toda cuenta activa que pasa `puede_fijar_fecha()` en la carrera. El lado es COORDINACION para la primera y CARRERA para la segunda, y quien cumple las dos en un curso escribe como COORDINACION.
- El hilo existe si el otro lado tiene una cuenta activa distinta. Sin ella y con mensajes se lee y no se escribe, y sin mensajes responde 403. Fuera del plan vigente responde 403 a las dos y no se borra nada (J-230).
- Quien recibe la asignación hereda el hilo, con lo anterior como leído, y quien la pierde recibe 403 en su petición siguiente.
- Toda otra cuenta recibe «La conversación no está a su cargo.», también si la carrera no existe.
- **Fuente**: US-400, US-404, FR-392, FR-393, AD-514, AD-517 y J-228 de la spec 028.
- **Prueba** (`hilo_con_la_carrera.feature` y `relevo_en_el_hilo_con_la_carrera.feature`): «Nadie más lee el hilo con la carrera», «Un curso en el plan de dos carreras tiene dos hilos separados», «Quien coordina el curso y su carrera escribe del lado del curso en el suyo» y «Sin otra cuenta activa del otro lado el hilo con la carrera no existe».

### BR-MENSAJES-11: Las rutas del hilo con la carrera (propuesta, 2026-12-29)
- La ruta 39 trae los hilos en `con_la_carrera`, aparte de `conversaciones`, con `asignatura`, `carrera`, `carrera_nombre`, `lado`, `sin_leer`, `ultimo_en` y `puede_escribir`. Las rutas 40 a 42 reciben `carrera` en lugar de `profesor`, y los dos a la vez dan el 422 genérico.
- Valen BR-MENSAJES-03 a BR-MENSAJES-06. El cupo y la clave de envío se cuentan entre las conversaciones y los hilos. Sin la otra parte, la coordinación del curso recibe 409 con «La carrera no tiene otra coordinación activa.» y la de la carrera, el 409 del curso sin coordinación.
- La ruta 34 cuenta los hilos en `sin_leer_con_la_carrera`, que `sin_leer` no incluye. Los mensajes de otra cuenta del mismo lado no cuentan, y cada cuenta guarda su propia lectura.
- **Fuente**: US-400, US-401, US-403, FR-394 a FR-396, AD-515 y AD-516 de la spec 028.
- **Prueba** (`escribir_en_el_hilo_con_la_carrera.feature` y `sin_leer_del_hilo_con_la_carrera.feature`): «El primer mensaje de cualquiera de los dos lados abre el hilo con la carrera», «El cupo por minuto suma las conversaciones y los hilos con la carrera», «La ruta 34 cuenta el hilo con la carrera en su propia clave» y «Cada cuenta de la carrera guarda su propia lectura».

### BR-MENSAJES-12: El docente no sabe del hilo con la carrera (propuesta, 2026-12-29)
- Las claves nuevas salen siempre, y para una cuenta PROFESOR valen 0 y `[]` sin consultar los hilos. `carrera` le da el mismo 403 con hilo y sin él.
- Ninguna respuesta del hilo trae el nombre, el correo ni el identificador de una cuenta, y nada dice qué cuenta de la carrera escribió.
- Los hilos usan las tablas de V1_26, así que el respaldo los lleva sin filas y los roles de los reportes no los leen. El registro suma la carrera, sin el texto. Q30 devuelve también el mensaje con un lado que no es de su tipo de conversación.
- La migración no cambia ninguna conversación, mensaje ni lectura que ya exista.
- **Fuente**: US-405, FR-391, FR-397, FR-398, AD-513, AD-518 y AD-519 de la spec 028.
- **Prueba** (`reserva_del_hilo_con_la_carrera.feature`): «El docente recibe lo mismo con el hilo con la carrera y sin él», «La migración conserva las conversaciones con los docentes» y «La consulta de control encuentra un lado que no es del hilo».

### BR-MENSAJES-13: El hilo con la carrera en las pantallas (propuesta, 2026-12-29)
- El hilo se abre solo desde P15. P3, P4 y P7 no cambian. La campana, el panel y la tarjeta de P13 cuentan también estos hilos.
- La cuenta que solo coordina la carrera ve «Mensajes» en el menú si la ruta 34 trae `sin_leer_con_la_carrera`.
- Antes de escribir, la conversación dice que la leen y escriben todas las cuentas que coordinan el curso o la carrera. Cada mensaje dice su lado y nunca «Usted».
- La lista vacía explica quién aparece según la cuenta, y la ayuda del docente no menciona la carrera.
- **Fuente**: US-402, US-403, FR-399 a FR-402 y J-229 de la spec 028.
- **Prueba** (`pantalla_del_hilo_con_la_carrera.feature` y `sin_leer_del_hilo_con_la_carrera.feature`): «Un aviso dice quién lee el hilo con la carrera antes de escribir», «La cuenta que solo coordina la carrera ve «Mensajes» en el menú», «El hilo con la carrera se abre solo desde «Mensajes»» y «La lista vacía explica a cada cuenta quién aparece».

## Verification

La más reciente va primero, y cada línea lleva la fecha, el comando, el archivo de prueba y las reglas que cubre. La parte del Front y el humo se suman con T994.

```text
- 2026-12-29 · uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_hilo_con_la_carrera_028_feature.py tests/test_mensajes_base_028.py (124 passed) en el Back ade3677 · los dos archivos · BR-MENSAJES-10, BR-MENSAJES-11 y BR-MENSAJES-12 en los 35 escenarios del Back, y V1_27 en la base (T1015)
- 2026-12-29 · npx vitest run tests/spec028 (324 passed) en el Front c9e6c54 · tests/spec028/pantalla_del_hilo_con_la_carrera.test.tsx y tests/spec028/sin_leer_del_hilo_con_la_carrera.test.tsx del Front · BR-MENSAJES-13 en sus 9 escenarios delegados (T1015)
- 2026-12-29 · HUMO_028_CARRERA=1 npx playwright test e2e/humo_028_carrera.spec.ts --project=otros (10 passed) con la API real, y con front-viejo y back-viejo (4 passed cada una) · e2e/humo_028_carrera.spec.ts del Front · BR-MENSAJES-10 a BR-MENSAJES-13 en el navegador, a 375 y 1100 px, y las mezclas con la versión 0.24.0 (T1013)
- 2026-12-29 · lectura de la API real en un clúster desechable, con cuentas inventadas · rutas 34 y 39 a 42 · BR-MENSAJES-10 a BR-MENSAJES-12, 403 igual con hilo y sin él, 12 primeros envíos a la vez abren un solo hilo, 24 envíos entre los dos tipos dan 10 mensajes y el registro no lleva el texto. Neon no se comprobó (T1014)
- 2026-12-24 · uv run --frozen --no-build pytest -q -p no:cacheprovider tests/test_api_mensajes_028.py (109 passed) y tests/aceptacion/pasos/test_mensajes_028_feature.py (100 passed) · los dos archivos · BR-MENSAJES-02 en el orden de las secciones, BR-MENSAJES-04 en la hora del envío y BR-MENSAJES-05 en cada carácter invisible y sus vecinos, con la API y la base (D-1 y D-2 de `audit.md`)
- 2026-12-24 · HUMO_028_MENSAJES=1 npx playwright test e2e/humo_028_mensajes.spec.ts --project=otros (12 passed, con D-1 como fallo esperado) con la API real y el Front en el Back f653881, y HUMO_028_MENSAJES_VIEJO=1 con el Back de develop (6 passed) · e2e/humo_028_mensajes.spec.ts del Front · BR-MENSAJES-01, BR-MENSAJES-03, BR-MENSAJES-04, BR-MENSAJES-06, BR-MENSAJES-07 y BR-MENSAJES-09 en el navegador, a 375, 1100 y 1280 px, con dos sesiones a la vez y los negativos de las rutas 39 a 42 con el Director y otra coordinación (T988). BR-MENSAJES-05 queda con un hallazgo, D-1 de audit.md: un texto de solo caracteres invisibles se acepta
- 2026-12-24 · lectura de la API real en un clúster desechable, con cuentas inventadas, y de planes con EXPLAIN (ANALYZE, BUFFERS) · rutas 34, 39, 40 y 41 · BR-MENSAJES-01, BR-MENSAJES-04 y BR-MENSAJES-08: 403 igual para toda cuenta que no es parte, 25 envíos a la vez dan 10 mensajes, el registro de la aplicación no lleva el texto. El registro propio de PostgreSQL sí guarda la fila que viola un CHECK, y en Neon no se comprobó (T994)
- 2026-12-24 · uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_mensajes_028_feature.py (95 passed) y tests/test_api_mensajes_028.py (86 passed) · los dos archivos · BR-MENSAJES-01 a BR-MENSAJES-06 y BR-MENSAJES-08 en los 52 escenarios de la entrega 2 que prueba el Back, la suma de la ruta 34 y la salida completa del servidor sin textos, también en un 500 (T987)
- 2026-12-24 · uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_privilegios_y_controles_feature.py (40 passed) · tests/aceptacion/pasos/test_privilegios_y_controles_feature.py · BR-MENSAJES-08 en el respaldo y en su restauración con dos mensajes (T986)
- 2026-12-24 · uv run --frozen --no-build pytest -q -p no:cacheprovider tests/test_api_mensajes_028.py (83 passed) · tests/test_api_mensajes_028.py · BR-MENSAJES-04, BR-MENSAJES-05 y BR-MENSAJES-08 en la ruta 41, con los envíos a la vez en un orden forzado (T985)
- 2026-12-24 · uv run --frozen --no-build pytest -q -p no:cacheprovider tests/test_api_mensajes_028.py (45 passed) · tests/test_api_mensajes_028.py · BR-MENSAJES-01, BR-MENSAJES-02, BR-MENSAJES-03 y BR-MENSAJES-06 en las rutas 39, 40 y 42, sin la suma de la ruta 34 (T984)
- 2026-12-24 · uv run --frozen --no-build pytest -q -p no:cacheprovider tests/test_mensajes_base_028.py (49 passed) y bash db/pruebas/correr_pruebas.sh (todo pasó, con Q30 en 0 y sus filas dañadas a propósito) · tests/test_mensajes_base_028.py y db/pruebas/pruebas.sql · BR-MENSAJES-05 y BR-MENSAJES-08 en lo que guarda la base, y la clave de envío única por autor de BR-MENSAJES-04 (T983)
```
