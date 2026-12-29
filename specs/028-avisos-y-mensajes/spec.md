# Feature Specification: Avisos y mensajes

**Feature Branch**: `docs/028-ABET-17-avisos-y-mensajes` del Back (spec). La implementación va en `feat/028-avisos` y después en `feat/028-mensajes`, cada una con el mismo nombre en los dos repos, porque la CI del Back clona la rama del Front que se llama igual (AD-468 de la spec 027)
**Created**: 2026-12-23
**Status**: Aprobada por Jefferson el 2026-12-24 («Sí, tal como está»), con la maqueta final de UX/UI ABET y con la fusión del [PR #223](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/223) hacia `develop`. Lo que aprueba y lo que sigue abierto está en «Decisiones abiertas». Ese mismo día Jefferson responde D-131 y D-132 en el chat del Gerente ABET. Cada entrega se publica por separado, y la de los mensajes solo cuando Jefferson lo pida (SC-186).
**Enmienda propuesta el 2026-12-29 (ABET-23)**: el hilo entre la coordinación del curso y la de la carrera, entrega 4, con el alcance que decide el Gerente ABET. Queda aprobada con la fusión de su PR hacia `develop`, y ningún código empieza antes. Las entregas 1 y 2 siguen aprobadas y publicadas como están.
**Input**: Jefferson, el 2026-12-23, «Seria interesante colocar un panel de notificaciones o alertas de recordatorio para los profesores. Asimismo, tambien sería interesante habilitar un chat entre el coordinador y cada uno de sus profesores.» El alcance propuesto por el Gerente ABET (ABET-17 y ABET-18) reparte el pedido en dos entregas.

## Épica

> **EP-28. Avisos y mensajes (propuesta).** Hoy el profesor se entera de lo que le falta solo si abre «Mi siguiente paso», y la coordinación que ve una sección atrasada en «Avance del registro» tiene que buscar un correo y escribir por fuera del sistema. Esta épica pone una campana en la cabecera con un panel de avisos, deja que la coordinación del curso envíe un recordatorio y que la de la carrera fije una sola fecha límite para todos, y en una segunda entrega abre una conversación de solo texto entre esa coordinación y cada docente de su curso. La enmienda del 2026-12-29 suma un hilo entre la coordinación del curso y la de la carrera.

**Límite que la spec declara.** Un aviso dentro del sistema no llega a quien no entra. El correo queda como entrega 3, sin historias aquí, después de publicar el ingreso con código (US-20 de la spec 001). J-04 fija el proveedor para datos reales, y D-47 sigue abierta.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid`, códigos de estudiante de 99000000 a 99999999 y asignaturas que empiezan en 999. El mundo común es el curso 999001 de 2026-2, con las secciones 901, 902 y 903, sus docentes `profesor.901`, `profesor.902` y `profesor.903`, la coordinación `coordinacion.curso` y la coordinación de la carrera `direccion.amb`. Se arma sobre `mundo_022` de `tests/cargas_de_prueba.py:769`.

Prefijos e identificadores. Las historias son US-384 a US-398, los requisitos FR-354 a FR-387 y los criterios de éxito SC-178 a SC-186. La enmienda del 2026-12-29 suma US-400 a US-405, FR-391 a FR-402, SC-188 a SC-192, J-228 a J-230, AD-513 a AD-519, R28-045 a R28-052, BR-MENSAJES-10 a BR-MENSAJES-13, la migración V1_27 y las tareas desde T1003, porque los números intermedios son de la spec 026 y de otras enmiendas. Las decisiones D siguen desde D-131, las de Jefferson desde J-218 y las del líder desde AD-494. Las reglas nuevas viven en `specs/features/avisos/avisos.spec.md` y `specs/features/mensajes/mensajes.spec.md`, desde BR-AVISOS-01 y BR-MENSAJES-01. Las tareas empiezan en T961. La pantalla nueva es P15, las rutas nuevas son de la 34 a la 42 y las migraciones V1_25 y V1_26, con las consultas de control Q29 y Q30.

Siglas y términos. Las de las specs 001 a 027 valen aquí. Un aviso es una línea del panel. Un aviso de estado sale de lo que falta y no se guarda. Un recordatorio es el aviso que envía la coordinación del curso y sí se guarda. Una sección pendiente es la que espera un paso de su docente que la coordinación ya puede ver, y es enviable si además tiene otro docente activo y no se recordó hoy (AD-496). La coordinación del curso es la cuenta COORDINADOR activa con la fila de la asignatura en `acceso.coordinacion_alcance`, la misma de `puede_analizar_curso()`. La coordinación de la carrera, que tiene el Director, no lo es. Un docente del curso es la cuenta que `secciones_donde_sube()` acepta en alguna de sus secciones (AD-505). Una conversación es el hilo de un curso, un periodo y un docente. El hilo con la carrera es el de un curso, un periodo y una carrera, entre la coordinación del curso y la de la carrera (enmienda del 2026-12-29).

Los escenarios viven en `specs/028-avisos-y-mensajes/aceptacion/`, en español (`# language: es`), un archivo por historia, con `@corte1` para la entrega 1, `@corte2` para la entrega 2 y `@corte4` para la entrega 4. La revisión contra las specs 007, 022, 025 y 026 está en `revision-historias.md`. El prototipo de pantallas lo hace UX/UI ABET aparte, y los textos y la disposición se concilian en T963.

## Entregas

| Entrega | Encargo | Historias | Qué deja funcionando |
| --- | --- | --- | --- |
| 1, avisos | ABET-17 | US-384 a US-391 | Campana, panel, recordatorio con su lectura y una fecha límite por carrera |
| 2, mensajes | ABET-18 | US-392 a US-398 | P15 «Mensajes», la misma conversación en la sección y en P7, consulta al abrir, al volver, al enviar y con «Actualizar», y mensajes sin leer en la campana y en P13 |
| 3, correo | Sin encargo | Ninguna en esta spec | El recordatorio por correo, después de US-20 en Production, J-04 y D-47 |
| 4, hilo con la carrera | ABET-23 | US-400 a US-405 | Un hilo por periodo, curso y carrera entre las dos coordinaciones, que se abre desde P15 y suma en la campana, el panel y P13 |

La entrega 1 no depende de la 2. La entrega 2 usa la campana, el panel y la ruta 34 de la entrega 1. La entrega 4 usa las tablas, las rutas 39 a 42 y P15 de la entrega 2, y no espera a la 3.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| Base | V1_25 suma `abet.recordatorio`, `abet.recordatorio_destinatario` y `abet.fecha_limite_carrera`. V1_26 suma `acceso.conversacion`, `acceso.mensaje` y `acceso.conversacion_lectura`. Permisos, Q29 y Q30. En la entrega 4, V1_27 deja que una conversación tenga una carrera en lugar de un docente | Las tablas de carga, medición, declaración y acceso de hoy, y las vistas de los reportes |
| `app/permisos.py` | Dos funciones nuevas, `puede_fijar_fecha()` en la entrega 1 (AD-498) y `parte_de_la_conversacion()` en la 2 (AD-505). En la 4, `parte_del_hilo_con_la_carrera()` (AD-514) | `puede_subir()`, `puede_analizar_curso()`, `puede_ver_avance()` y las demás |
| Rutas del Back | De la 34 a la 42. La entrega 4 no suma rutas. Suma una clave a la 34 y otra a la 39, y el parámetro `carrera` a la 40, la 41 y la 42 | Las rutas 1 a 33, también la 17, que sigue sin nombres, correos ni recordatorios |
| Cabecera del Front | La campana con su contador y su panel, y la línea de lo vencido debajo | El conteo de «Mi siguiente paso» en el menú (FR-289 de la spec 025) |
| P13 «Mi siguiente paso» | La fecha límite y el recordatorio del R-17, debajo del botón de su documento, y en la entrega 2 la tarjeta «Mensajes nuevos» al final, con enmiendas fechadas de FR-282 y SC-158 de la spec 025 | Sus pasos, su orden, sus botones, su marca «Ahora» y el conteo del menú |
| P7 «Avance del registro» | Para la coordinación del curso, el recordatorio por sección o a todas, su lectura, un filtro de secciones y la fecha límite a la vista, sin poder cambiarla, y en la entrega 2 la conversación con cada docente dentro de su fila. Para la coordinación de la carrera, una tarjeta de la fecha límite con su formulario por cada carrera de la cuenta | Lo demás de la vista de la coordinación de la carrera, que no recibe recordatorios, las etapas, el conteo y los .zip |
| P3 y P4 de una sección | En la entrega 2, el docente abre ahí la conversación con la coordinación | La carga, el análisis, la declaración y la descarga |
| P15 «Mensajes» | Pantalla nueva de la entrega 2, con su entrada en el menú. En la entrega 4 trae los hilos con la carrera, y la cuenta que solo coordina la carrera ve la entrada | Las demás pantallas. P3, P4 y P7 no ofrecen el hilo con la carrera |
| Carga y declaración | Nada. La fecha límite solo recuerda | Todas sus reglas |
| Respaldo | `ACCESO_SIN_DATOS` suma las tres tablas de V1_26, y se publica con la entrega 1, antes de que existan | El resto del guion |

## Clarifications

### Session 2026-12-23

- Q: ¿El contador de la campana suma los pasos pendientes? → A: No en la propuesta. El menú ya dice cuántos documentos faltan (FR-289 de la spec 025), y una campana que sume pasos y recordatorios muestra otra cifra al lado, que cuenta dos veces la sección recordada. La campana cuenta solo novedades sin leer, y el panel sí lista los pasos. J-218 guarda la suma como alternativa.
- Q: ¿Quién calcula los avisos de estado? → A: El Front, con `cargarLaLlegada`, la función de P13. El Back no distingue los pasos 2 y 3 (AD-415 de la spec 025), así que una regla propia de la ruta 34 podría discrepar (AD-494). La fecha y el recordatorio se unen a esos documentos una sola vez, para el panel y para P13 (AD-508).
- Q: ¿A qué secciones llega «Enviar recordatorio a todas»? → A: A las enviables, que son las que están sin carga, con la carga rechazada o con la declaración pendiente, tienen otro docente activo y no se recordaron hoy. Los cambios sin declarar no cuentan, porque la coordinación no recibe el borrador (BR-MEJORA-05 y FR-274 de la spec 025), y un envío que los revele es una filtración. Tampoco cuenta la descarga, porque `descargado` de la ruta 17 habla de la cuenta de la sesión y no del docente.
- Q: ¿Cuál es el límite de envíos? → A: Un recordatorio por sección y día de Lima, garantizado por un índice único y no solo por la API (J-219 y AD-497).
- Q: ¿Quién puede enviar recordatorios? → A: Solo la coordinación del curso, con `puede_analizar_curso()`. La coordinación de la carrera ve P7 sin esos controles.
- Q: ¿Quién fija la fecha límite? → A: La carrera, una sola para todos (respuesta de Jefferson a D-132, 2026-12-24). La fija una cuenta COORDINADOR activa con la fila de esa carrera en `acceso.coordinacion_alcance`. La coordinación del curso la ve y no la cambia.
- Q: ¿Qué fecha le toca a un curso? → A: La de la carrera cuyo plan de estudios vigente en el periodo lo trae, la misma relación del alcance de la carrera (BR-ACCESO-13). Si está en más de una carrera con fecha, vale la más próxima, que es la menor de las fechas. Si ninguna tiene, el curso no tiene fecha.
- Q: ¿Dónde se ven la fecha límite y el recordatorio? → A: En el panel, en P13 y en P7 (decisión del Gerente ABET sobre B01). P13 los escribe debajo del botón del documento, para que ese botón no baje, y solo en los pasos 1 a 3 del R-17.
- Q: ¿Cómo se nombra a cada parte del chat sin correos? → A: La coordinación ve el nombre del docente, que la ruta 28 ya le da, y si no hay nombre ve «Docente de la sección 903». El docente ve «Coordinación del curso 999001», sin nombre, porque ninguna pantalla se lo muestra hoy (J-224). Vale igual en el panel, en P13, en la sección y en P7.
- Q: ¿Qué pasa si la asignación cambia mientras alguien escribe? → A: El permiso se comprueba dentro de la misma transacción que escribe. Un cambio de asignación confirmado después de esa comprobación cuenta como posterior, la escritura vale y el acceso termina en la petición siguiente. La aplicación no coordina bloqueos con las operaciones administrativas (AD-507).
- Q: ¿Quién hereda la conversación? → A: La coordinación nueva del curso, porque el tema es el registro del curso. El docente nuevo no hereda la del anterior. La coordinación nueva empieza con ese historial como leído. La pantalla avisa de la herencia antes de escribir (J-223).
- Q: ¿El filtro garantiza que no haya datos de estudiantes en un mensaje? → A: No. Reconoce 8 cifras seguidas y formas de correo. Un nombre, una nota o un código escrito de otra forma pasan. Jefferson acepta ese riesgo, con el aviso fijo junto al campo (D-131, 2026-12-24).
- Q: ¿Dónde se abre una conversación? → A: En P15, en P3 y P4 de la sección para su docente, y en la fila de P7 para la coordinación del curso (decisión del Gerente ABET). El panel y P13 solo llevan a P15.
- Q: ¿Por qué consulta periódica y no una conexión abierta? → A: Vercel admite hoy conexiones abiertas en sus funciones, pero repartir un mensaje entre dos instancias pide un canal común que el sistema no tiene. Con pocas conversaciones a la vez, una consulta cada 30 segundos cuesta poco y no suma infraestructura (AD-502 y «Costo» de `plan.md`).

### Session 2026-12-24

- Q: ¿La conversación abierta conserva la consulta cada 30 segundos? → A: No. T989 mide en develop 133 ms de CPU por consulta contra 35 ms de presupuesto, y SC-184 ya decía que en ese caso la entrega 2 sale sin la consulta por reloj. El Gerente ABET aplica esa regla (J-222), que reemplaza el ritmo de la respuesta del 2026-12-23. Tampoco se abre una conexión permanente, por la misma razón de esa respuesta.

### Session 2026-12-29 (ABET-23, alcance del Gerente ABET)

- Q: ¿La coordinación de la carrera es parte de alguna conversación? → A: Solo del hilo con la coordinación de un curso de su plan. Sigue fuera de las conversaciones con los docentes, y esta respuesta reemplaza la última frase de AD-505 solo para ese hilo.
- Q: ¿A qué carrera pertenece un curso? → A: A la que lo tiene en su plan de estudios vigente en el periodo, la misma relación de la fecha límite (BR-ACCESO-13). Un curso de dos carreras tiene dos hilos, y ninguna carrera sabe del hilo de la otra.
- Q: ¿Quién lee y escribe? → A: Toda cuenta activa que coordina el curso y toda cuenta activa con la fila de esa carrera. La base admite una sola coordinación por curso y periodo (V1_21) y no limita las de la carrera, así que varias personas pueden compartir ese lado. Un aviso lo dice antes de escribir.
- Q: ¿De qué lado escribe quien coordina el curso y también la carrera? → A: Del lado del curso en el suyo, y del lado de la carrera en los demás. El hilo existe solo si el otro lado tiene una cuenta activa distinta, así que nadie conversa consigo mismo.
- Q: ¿Qué pasa si un hilo con mensajes pierde a su otra parte? → A: Se lee y no se escribe, como la conversación de un docente cuyo curso queda sin coordinación. Sin mensajes, el hilo no existe y responde 403.
- Q: ¿Y si el curso sale del plan vigente de la carrera? → A: El alcance no lo dice, y se toma la opción más restrictiva. Ninguna de las dos lo lee mientras el curso esté fuera, y la base no borra nada (J-230).
- Q: ¿Por qué las claves nuevas van aparte en las rutas 34 y 39? → A: El Front publicado rechaza la lista entera si un elemento trae un `lado` que no conoce, y muestra en la campana un número que su lista no explica. Con claves aparte sigue como hoy (AD-515).

## User Scenarios & Testing *(mandatory)*

## Entrega 1 · Avisos (ABET-17)

### US-384: La campana y su contador en la cabecera (Priority: P1)

Como cuenta con sesión, quiero ver en la cabecera cuántas novedades tengo, para enterarme sin buscar en cada pantalla.

**Why this priority**: Es la puerta de las dos entregas, y sin ella un recordatorio solo se ve si el profesor abre la pantalla correcta.

**Independent Test**: con 3 documentos pendientes y 1 recordatorio sin leer, la campana dice 1 y el menú sigue en 3. Con la ruta 34 en 500 o en 404 la pantalla se dibuja completa y sin número.

**Base**: ninguna. Lee la ruta 34.

**Pantalla**: la cabecera de toda pantalla con sesión. P1 y P11 no la llevan.

**Acceptance Scenarios** (`campana_en_la_cabecera.feature`): la campana está en cada pantalla con sesión; sin sesión no hay campana ni se pide la ruta 34; el contador cuenta los recordatorios sin leer y no repite el conteo del menú; sin novedades la campana no lleva número; una falla de la ruta 34 no tapa la pantalla ni inventa un cero; la ruta 34 se pide al llegar, al volver a la pestaña y al abrir el panel, y no por reloj; la cabecera con la campana no se desborda; la respuesta tardía de otra sesión se descarta.

---

### US-385: El panel dice los mismos pasos que «Mi siguiente paso» (Priority: P1)

Como profesor, quiero abrir mis avisos desde cualquier pantalla y llegar con un botón a donde se resuelve cada uno, para no perder tiempo buscando.

**Why this priority**: El alcance pide que el panel y P13 nunca discrepen, y la única forma de asegurarlo es que los dos lean la misma función.

**Independent Test**: con el paso 1 de la 902 y el paso 3 de la 903, el panel y P13 traen los mismos documentos en el mismo orden, con la fecha y el recordatorio o sin ellos. El R-18 en espera de otros profesores no sale.

**Base**: ninguna. Usa `cargarLaLlegada` (`src/servicios/pendientes.ts` del Front) sin una regla nueva.

**Pantalla**: el panel de la campana y P13.

**Acceptance Scenarios** (`panel_con_los_pasos.feature`): el panel y «Mi siguiente paso» nombran los mismos documentos en el mismo orden; cada aviso lleva a la pantalla donde se resuelve; el aviso desaparece al resolverse; el panel no trae lo que le toca a otra persona; sin pendientes el panel lo dice; una falla al leer los pasos se dice y se puede reintentar; el panel se maneja con el teclado; la fecha y el recordatorio no cambian el orden, la marca ni el conteo de «Mi siguiente paso»; el cuarto pendiente recordado sale en el panel y no en «Mi siguiente paso»; «Mi siguiente paso» se dibuja completa sin la ruta 34.

---

### US-386: La coordinación del curso envía un recordatorio (Priority: P1)

Como coordinación del curso, quiero recordar el registro a las secciones con pasos pendientes, para no escribir a cada profesor por fuera del sistema.

**Why this priority**: Es el pedido literal de Jefferson, y US-66 de la spec 007 lo deja esperando a D-47. Un recordatorio dentro del sistema no muestra ningún correo, así que no depende de esa decisión.

**Independent Test**: con la 901 declarada, la 902 sin carga y la 903 sin declarar, el envío a todas alcanza a la 902 y a la 903. Un segundo envío del mismo día responde 409, y el profesor, la carrera y otra coordinación reciben 403.

**Base**: `abet.recordatorio` y `abet.recordatorio_destinatario` nuevas (V1_25), `acceso.docente_seccion` (V1_09), `acceso.coordinacion_alcance` (V1_14) y la etapa de `abet_carga/avance.py`.

**Pantalla**: ninguna. La ruta 37, que usa P7.

**Acceptance Scenarios** (`enviar_recordatorio.feature`): el recordatorio de una sección llega a quien la dicta; el envío a todas alcanza solo a las secciones con pasos pendientes; una sección compartida llega a cada docente activo; quien envía no se recuerda a sí mismo; una sección que no espera al profesor no recibe recordatorio; los cambios sin declarar no se revelan a la coordinación; una sección recibe un recordatorio por día como máximo; al día siguiente se puede recordar otra vez; dos envíos a la vez dejan un solo recordatorio; solo la coordinación del curso envía recordatorios; una sección de otro curso rechaza el envío entero; un cuerpo mal formado se rechaza antes de mirar de quién es la sección; un periodo que no es el vigente no recibe recordatorios; una carga publicada sin docente activo no tiene a quién recordar; una falla a mitad del envío no deja nada guardado; una lista de secciones mal formada no envía nada; la coordinación anterior pierde el envío en su petición siguiente.

---

### US-387: El profesor recibe el recordatorio y su lectura queda anotada (Priority: P1)

Como profesor, quiero ver en mis avisos que la coordinación me recordó un paso, para atenderlo primero.

**Why this priority**: Sin la entrega y la lectura, el envío de US-386 no llega a nadie.

**Independent Test**: profesor.902 ve su recordatorio, unido al aviso del mismo documento, tanto en el panel como en P13, y la campana baja al dibujarlo. Otra cuenta que intenta anotar esa lectura recibe 403.

**Base**: `abet.recordatorio_destinatario.leido_en`, la única columna que el rol de la aplicación actualiza en la entrega 1.

**Pantalla**: el panel de la campana y P13.

**Acceptance Scenarios** (`recibir_recordatorio.feature`): la ruta 34 trae solo los recordatorios de la cuenta; el recordatorio se une a su documento en el panel y en «Mi siguiente paso»; dibujar el recordatorio anota la lectura y baja el contador; una lectura que falla deja el recordatorio sin leer; leer dos veces conserva la primera hora; nadie anota la lectura de otra persona; una lista de recordatorios mal formada no anota ninguna lectura; el recordatorio se retira cuando la sección ya no lo necesita; quien deja la sección deja de recibir y de anotar su recordatorio; sin sesión no se leen ni se anotan avisos; un aviso resuelto entre las dos peticiones se anota igual; un pedido con un aviso ajeno no anota ninguno; una fila docente fuera del alcance de la coordinación no da avisos; la constancia de lectura se dice una sola vez.

---

### US-388: La coordinación recuerda desde «Avance del registro» y ve si se leyó (Priority: P1)

Como coordinación del curso, quiero enviar el recordatorio donde veo lo que falta y saber si se leyó, para decidir a quién llamar.

**Why this priority**: P7 ya dice qué falta en cada sección, y el alcance pide el envío uno por uno o a todas y la constancia de lectura.

**Independent Test**: P7 ofrece el botón en la 902 y la 903 y no en la 901, dice «Sin leer» o «Leído», y la cuenta de la carrera no ve ningún control del recordatorio.

**Base**: las dos tablas de US-386, solo lectura, por la ruta 36.

**Pantalla**: P7, «Avance del registro del curso».

**Acceptance Scenarios** (`recordar_desde_p7.feature`): P7 ofrece el recordatorio solo donde se puede enviar; enviar a todas pide confirmar cuántas secciones lo reciben; P7 dice si se leyó el último recordatorio; con el recordatorio de hoy el botón explica la espera; la ruta 36 no nombra a los docentes ni trae correos; una sección que nunca se recordó trae su último recordatorio en null; el estado de los recordatorios es solo de la coordinación del curso; la carrera ve P7 sin los controles del recordatorio; P7 no ofrece recordar una sección sin docente a quien enviarlo; P7 dice qué secciones no recibieron el recordatorio; el envío a una sola sección sale con un clic; P7 dice en pasado a quién se envió el recordatorio; el filtro de P7 muestra solo las secciones elegidas; con más de 100 secciones enviables P7 envía las 100 primeras; la fila de P7 del curso dice el estado de cada sección; la vista de la carrera conserva sus filas de hoy; una falla de la ruta 36 se dice y se puede reintentar.

---

### US-389: La coordinación de la carrera fija la fecha límite (Priority: P2)

Como coordinación de la carrera, quiero fijar una sola fecha límite del registro para toda mi carrera, para que cada profesor vea la misma fecha.

**Why this priority**: El recordatorio sirve sin fecha, así que la fecha es P2. Ninguna tabla de hoy guarda un plazo del registro. Jefferson decide el 2026-12-24 que la fija la carrera, «una sola para todos» (D-132).

**Independent Test**: la coordinación de la carrera fija, cambia y quita la fecha, y la base conserva una sola fila de la carrera en el periodo. Una fecha pasada recibe 422, la coordinación del curso y una cuenta COORDINADOR sin filas reciben 403, y con la fecha vencida el profesor sube y declara igual que siempre.

**Base**: `abet.fecha_limite_carrera` nueva (V1_25), con una fila por carrera y periodo. El curso llega a su carrera por `abet.catalogo_vigencia` y `abet.plan_estudios`, solo lectura.

**Pantalla**: P7. La coordinación de la carrera tiene una tarjeta con su formulario por cada carrera de la cuenta, y la del curso lee la fecha en la tarjeta del curso.

**Acceptance Scenarios** (`fijar_fecha_limite.feature`): la coordinación fija, cambia y quita la fecha de su carrera; una fecha que no sirve se rechaza sin guardar nada; hoy es el día de Lima y no el del servidor; solo la coordinación de la carrera fija y lee su fecha; una carrera ausente o mal formada se rechaza al leer y al fijar; leer la fecha responde lo mismo que fijarla; una carrera ajena y una que no existe responden lo mismo; la fecha vale para todos los cursos de la carrera en ese periodo; un curso de dos carreras toma la fecha más próxima; un curso fuera del plan vigente de la carrera no toma su fecha; una cuenta con dos carreras fija la fecha de cada una por separado; un periodo que no es el vigente no admite fecha; la fecha vencida no bloquea ninguna carga ni declaración; el último día permitido se acepta; dos cambios a la vez dejan el último confirmado; P7 ofrece fijar la fecha o cambiarla; P7 trae una tarjeta de la fecha por cada carrera de la cuenta; P7 del curso muestra la fecha sin poder cambiarla; una coordinación sin filas de alcance no ve la tarjeta de la fecha; P7 le habla a la coordinación de la fecha vencida.

---

### US-390: El aviso cambia de tono cuando la fecha se acerca y cuando vence (Priority: P2)

Como profesor, quiero que el aviso me diga cuánto falta para la fecha límite, para ordenar mi semana.

**Why this priority**: Una fecha que nadie ve no recuerda nada.

**Independent Test**: con la fecha 2026-12-30, la ruta 34 da EN_PLAZO el 26, CERCA del 27 al 30 y VENCIDA el 31, siempre con el día de Lima. El estado se lee en el texto y no solo en el color.

**Base**: `abet.fecha_limite_carrera`, solo lectura.

**Pantalla**: el panel de la campana, P13 y, con un paso vencido, una línea bajo la cabecera de las demás.

**Acceptance Scenarios** (`tono_por_fecha.feature`): la ruta 34 dice el estado de la fecha con el día de Lima; el aviso escribe la fecha según su estado; el tono no depende solo del color; sin pendientes no hay aviso de fecha; la fecha acompaña al R-17 y no al R-18; un curso sin fecha deja el aviso como estaba; la fecha sale solo mientras el R-17 espera al docente; el botón principal sigue a la vista con la fecha y el recordatorio; la línea de lo vencido lleva al paso desde otra pantalla; la línea de lo vencido no sale donde no hace falta.

---

### US-391: Los avisos no llevan datos de personas (Priority: P1)

Como universidad, quiero que ningún aviso ni registro lleve datos de estudiantes ni correos, para cumplir las reglas de privacidad del sistema.

**Why this priority**: El repositorio, las respuestas y los registros ya cumplen esa regla, y cada tabla y ruta nueva la tiene que probar de nuevo.

**Independent Test**: las respuestas traen solo su lista cerrada de claves, las tablas de la entrega 1 no tienen texto libre y el rol `abet_app` recibe 42501 al borrar un aviso o reescribir un recordatorio.

**Base**: las tres tablas de V1_25, `db/plataforma/neon/crear_rol_app.sql` y la consulta de control Q29.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`privacidad_de_los_avisos.feature`): las respuestas de los avisos traen solo sus claves; la base no tiene dónde escribir un texto en el recordatorio; el rol de la aplicación no borra ni reescribe avisos; la línea del registro lleva solo identificadores y cuentas; la consulta de control encuentra un recordatorio imposible; el respaldo excluye los mensajes antes de que existan sus tablas.

---

## Entrega 2 · Mensajes (ABET-18)

### US-392: Solo sus dos partes leen una conversación (Priority: P1)

Como profesor, quiero que lo que converso con la coordinación de mi curso lo leamos solo nosotros, para escribir con confianza.

**Why this priority**: El alcance limita la lectura a las dos partes, y un error aquí expone texto escrito por personas.

**Independent Test**: el profesor y la coordinación del curso leen los dos mensajes. Otro profesor, el Director y la coordinación de otro curso reciben el mismo 403 que una conversación que no existe.

**Base**: `acceso.conversacion` y `acceso.mensaje` nuevas (V1_26).

**Pantalla**: ninguna. Las rutas 39 y 40, que usa P15.

**Acceptance Scenarios** (`leer_la_conversacion.feature`): cada parte lee los mismos mensajes en orden; nadie más lee la conversación; una conversación ajena y una que no existe responden lo mismo; el Director que dicta una sección lee solo su propia conversación; la coordinación que dicta en su curso no conversa consigo misma; la lista de la coordinación trae a cada docente de su curso una vez; la lista nombra al docente solo ante la coordinación y nunca con su correo; una pareja sin mensajes abre una conversación vacía; los mensajes llegan de 50 en 50; una fila docente fuera del alcance de la coordinación no abre conversaciones; ninguna ruta del chat dice al docente quién es la coordinación.

---

### US-393: Enviar un mensaje de solo texto (Priority: P1)

Como coordinación o como profesor del curso, quiero escribir a la otra parte dentro del sistema, para resolver una duda del registro sin buscar su correo.

**Why this priority**: Es el pedido literal de Jefferson.

**Independent Test**: un texto de 1000 caracteres entra y uno de 1001 recibe 422. Un código inventado recibe 422 y no aparece ni en la respuesta ni en el registro, y un reintento con la misma clave no duplica el mensaje.

**Base**: `acceso.mensaje`, con los CHECK de largo y de códigos del mismo patrón de `app/rutas/mejora.py:82`.

**Pantalla**: ninguna. La ruta 41, que usa P15.

**Acceptance Scenarios** (`enviar_mensaje.feature`): el primer mensaje abre la conversación; el largo del mensaje tiene límites; un código o un correo rechaza el mensaje sin repetir el valor; un número que no es un código se acepta; la base rechaza un código aunque la API se salte la validación; un reintento no duplica el mensaje; nadie escribe en una conversación ajena; demasiados mensajes seguidos esperan; un mensaje enviado no se edita ni se borra; una clave ya usada con otro envío se rechaza sin devolver el mensaje; los envíos a la vez no pasan del cupo; dos primeros mensajes a la vez abren una sola conversación; la API y la base juzgan igual cada texto; lo que el filtro no reconoce se guarda.

---

### US-394: La pantalla «Mensajes» (Priority: P1)

Como coordinación o como profesor del curso, quiero ver mis conversaciones y escribir en una sola pantalla o junto al documento del que hablo, para seguir el hilo de cada una.

**Why this priority**: Sin pantalla las rutas no sirven a nadie.

**Independent Test**: el profesor ve «Coordinación del curso 999001» y la coordinación ve a sus docentes. El aviso de privacidad sigue a la vista al escribir, y al cerrar la sesión no queda nada en el navegador.

**Base**: ninguna propia. Las rutas 39 a 42.

**Pantalla**: P15 «Mensajes», en `#/mensajes`, P3 y P4 de la sección para el docente y la fila de P7 para la coordinación del curso.

**Acceptance Scenarios** (`pantalla_mensajes.feature`): cada cuenta ve sus conversaciones con el nombre que le corresponde; el aviso de privacidad está siempre a la vista junto al campo; un mensaje rechazado conserva el texto en el campo; el texto se muestra como texto; el navegador no guarda los mensajes durante la sesión ni al cerrarla; una cuenta sin conversaciones posibles no ve la entrada del menú; el recorrido completo del chat funciona en teléfono y en computadora; «Ver mensajes anteriores» suma los que faltan sin perder el lugar; dos docentes sin nombre de la misma sección se distinguen; perder el acceso limpia la conversación; una respuesta tardía de otra conversación se descarta; la conversación se abre también en la sección y en P7; solo una conversación está abierta a la vez; la conversación no se ofrece a quien no es parte; una sección con dos docentes trae un botón por docente en P7; el docente no ve el nombre de la coordinación en ningún lugar; al dejar una conversación se cancela su consulta pendiente; sin la pareja en la lista la pantalla sigue igual y sin el botón; un Back sin mensajes no muestra la entrada ni los botones; una falla de la ruta 34 no esconde la entrada.

---

### US-395: La conversación abierta se pone al día sin recargar la pantalla (Priority: P2)

Como parte de una conversación, quiero ver la respuesta sin recargar la pantalla, para conversar con fluidez.

**Why this priority**: El chat sirve también al recargar, así que es P2, y el costo medido en T989 deja fuera la consulta por reloj.

**Independent Test**: en 10 minutos con la conversación a la vista no sale ninguna consulta después de la de abrir, y volver a la pestaña, enviar y «Actualizar» hacen salir una cada vez.

**Base**: `acceso.mensaje`, con su orden de llegada.

**Pantalla**: toda conversación abierta, en P15, P3, P4 o P7.

**Acceptance Scenarios** (`consulta_periodica.feature`): con la conversación a la vista no sale ninguna consulta por reloj; pulsar «Actualizar» dos veces no deja dos consultas a la vez; una falla conserva lo leído y no se reintenta sola; abrir, volver a la pestaña, enviar y «Actualizar» ponen al día la conversación; la conversación dice cuándo se revisó por última vez; la consulta trae solo lo nuevo; dos mensajes a la vez no dejan un hueco.

---

### US-396: Los mensajes sin leer suman en la campana (Priority: P1)

Como parte de una conversación, quiero que la campana me avise de un mensaje nuevo, para no abrir «Mensajes» a cada rato.

**Why this priority**: Es la razón por la que el alcance junta las dos entregas en una sola spec.

**Independent Test**: dos conversaciones con mensajes nuevos suman 2, aunque una traiga dos mensajes, y el panel y P13 dicen con quién es cada una sin mostrar ningún texto.

**Base**: `acceso.conversacion_lectura` nueva (V1_26).

**Pantalla**: el panel de la campana y P13.

**Acceptance Scenarios** (`mensajes_sin_leer.feature`): la campana suma conversaciones y no mensajes; el mensaje propio no cuenta como sin leer; el panel dice con quién es cada conversación sin leer y la abre en «Mensajes»; si la lista de conversaciones falla se dice solo cuántas son; sin conversaciones sin leer no se pide la lista ni sale la tarjeta; la tarjeta «Mensajes nuevos» va al final de «Mi siguiente paso»; abrir la conversación la marca leída hasta el último mensaje visto; nadie marca leída una conversación ajena; la otra parte no ve si su mensaje se leyó; un mensaje de otra conversación no sirve para marcar la lectura; dos lecturas a la vez conservan la más avanzada; leer la conversación baja la campana sin esperar otra carga; un conteo viejo se corrige con una sola petición.

---

### US-397: Qué pasa si cambia la coordinación o el docente (Priority: P1)

Como coordinación nueva de un curso, quiero encontrar lo que ya se conversó, para no pedir otra vez lo mismo.

**Why this priority**: El alcance pide decirlo, y la respuesta decide quién puede leer lo que otra persona escribió.

**Independent Test**: la coordinación nueva lee el hilo, que empieza como leído, y la anterior recibe 403 en su siguiente petición. El docente que deja el curso recibe 403 y el que llega empieza con una conversación vacía.

**Base**: `acceso.coordinacion_alcance`, con `uq_coordinacion_alcance_curso` (V1_21), y `acceso.docente_seccion`, consultadas en cada petición.

**Pantalla**: P15.

**Acceptance Scenarios** (`cambio_de_personas.feature`): la coordinación nueva recibe las conversaciones del curso; la coordinación anterior pierde el acceso en su siguiente petición; el docente que deja el curso pierde el acceso y la coordinación conserva el hilo; no se escribe a quien ya no dicta el curso; el docente nuevo de la sección empieza con su conversación vacía; un curso sin coordinación activa no recibe mensajes; un periodo cerrado se lee y no se escribe; la pantalla avisa que la coordinación puede cambiar; la coordinación nueva empieza con el historial leído; el docente que llega a otra sección conserva su propia conversación; la coordinación encuentra la conversación de quien dejó el curso; el docente que pasa a coordinar el curso no conserva una conversación consigo mismo; un docente retirado que nunca conversó responde como una conversación ajena; el docente conserva su conversación en la lista cuando el curso queda sin coordinación.

---

### US-398: Los mensajes quedan fuera de los respaldos, los reportes y los registros (Priority: P1)

Como universidad, quiero saber dónde quedan los mensajes, para decidir cuánto tiempo se conservan.

**Why this priority**: La respuesta a D-131 no fija un plazo, y mientras no lo haya la spec tiene que decir qué copias existen.

**Independent Test**: los roles de reportes reciben 42501, el respaldo trae las tablas sin filas y ninguna línea del registro lleva el texto.

**Base**: las tres tablas de V1_26, `db/herramientas/respaldar_neon.sh:61` y la consulta de control Q30.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`conservacion_de_mensajes.feature`): los roles de los reportes no leen los mensajes; el respaldo lleva la tabla sin sus mensajes; ningún registro lleva el texto de un mensaje; mientras la carrera no fije un plazo no se borra ningún mensaje; la consulta de control encuentra un código en un mensaje.

---

## Entrega 4 · Hilo con la carrera (ABET-23, enmienda del 2026-12-29)

### US-400: Las dos coordinaciones leen su hilo y nadie más (Priority: P1)

Como coordinación de un curso, quiero un hilo con la coordinación de mi carrera, para tratar el registro del curso sin buscar un correo.

**Why this priority**: Es la base de las demás historias, y un error aquí expone texto escrito entre dos coordinaciones.

**Independent Test**: coordinacion.curso y direccion.amb leen los mismos dos mensajes. El docente, otra coordinación de curso, la de otra carrera y una cuenta sin filas reciben el mismo 403, haya mensajes o no.

**Base**: `acceso.conversacion` con `carrera_id` (V1_27), `acceso.coordinacion_alcance`, `abet.catalogo_vigencia` y `abet.plan_estudios`, solo lectura.

**Pantalla**: ninguna. Las rutas 39 y 40, que usa P15.

**Acceptance Scenarios** (`hilo_con_la_carrera.feature`): cada coordinación lee los mismos mensajes del hilo con la carrera; nadie más lee el hilo con la carrera; todas las cuentas de la carrera leen y escriben en el mismo hilo; un curso en el plan de dos carreras tiene dos hilos separados; un curso fuera del plan vigente no tiene hilo con la carrera; la lista nombra a la otra coordinación sin datos de personas; una petición mal dirigida al hilo con la carrera se rechaza; las filas de carrera no abren las conversaciones con los docentes.

---

### US-401: Cualquiera de las dos coordinaciones escribe (Priority: P1)

Como coordinación de la carrera o del curso, quiero escribir primero cuando lo necesito, para no esperar a que la otra parte empiece.

**Why this priority**: Sin el envío el hilo no sirve, y el alcance pide que cualquiera de los dos lados empiece.

**Independent Test**: el primer mensaje de cada lado abre un solo hilo. El texto, el cupo de 10 por minuto, la clave de envío y el periodo cerrado responden igual que en la entrega 2.

**Base**: `acceso.conversacion` y `acceso.mensaje`, con el lado CARRERA (V1_27).

**Pantalla**: ninguna. La ruta 41, que usa P15.

**Acceptance Scenarios** (`escribir_en_el_hilo_con_la_carrera.feature`): el primer mensaje de cualquiera de los dos lados abre el hilo con la carrera; nadie más escribe en el hilo con la carrera; el hilo con la carrera aplica las mismas reglas de texto; el cupo por minuto suma las conversaciones y los hilos con la carrera; un reintento en el hilo con la carrera no duplica el mensaje; una clave usada con un docente no sirve para el hilo con la carrera; dos primeros mensajes a la vez abren un solo hilo con la carrera; el hilo con la carrera de un periodo cerrado se lee y no se escribe; un mensaje del hilo con la carrera no se edita ni se borra.

---

### US-402: «Mensajes» abre el hilo con la carrera (Priority: P1)

Como coordinación del curso o de la carrera, quiero encontrar este hilo en «Mensajes», para usar la misma pantalla que ya conozco.

**Why this priority**: Es la única puerta del hilo, y hoy la cuenta que solo coordina la carrera no ve «Mensajes» en el menú.

**Independent Test**: direccion.amb, sin secciones ni cursos, ve la entrada y su hilo con «Coordinación del curso 999001». Antes de escribir lee quiénes lo leen, y P7 no trae ningún botón nuevo.

**Base**: ninguna propia. Las rutas 34 y 39 a 42, y `alcance.carreras` de la ruta 2.

**Pantalla**: P15 «Mensajes» y el menú.

**Acceptance Scenarios** (`pantalla_del_hilo_con_la_carrera.feature`): la lista dice con qué coordinación es cada hilo; un aviso dice quién lee el hilo con la carrera antes de escribir; el mensaje de otra cuenta de la misma carrera no dice «Usted»; la cuenta que solo coordina la carrera ve «Mensajes» en el menú; sin el hilo con la carrera en el Back la cuenta de la carrera no ve la entrada; la lista vacía explica a cada cuenta quién aparece; el hilo con la carrera se abre solo desde «Mensajes»; quien dicta un curso y coordina su carrera distingue sus dos hilos; las dos coordinaciones conversan en teléfono y en computadora.

---

### US-403: Los mensajes del hilo suman en la campana (Priority: P1)

Como coordinación del curso o de la carrera, quiero que la campana cuente también este hilo, para no abrir «Mensajes» a cada rato.

**Why this priority**: El hilo se abre solo desde P15, así que sin la campana nadie se entera de una respuesta.

**Independent Test**: con un hilo y una conversación sin leer, la ruta 34 da 1 en cada clave y la campana dice 2. La lectura de una cuenta de la carrera no cambia la de otra.

**Base**: `acceso.conversacion_lectura`, que ya guarda una lectura por cuenta.

**Pantalla**: la campana, su panel y la tarjeta «Mensajes nuevos» de P13.

**Acceptance Scenarios** (`sin_leer_del_hilo_con_la_carrera.feature`): la ruta 34 cuenta el hilo con la carrera en su propia clave; el mensaje de otra cuenta del mismo lado no cuenta como sin leer; cada cuenta de la carrera guarda su propia lectura; nadie más marca leído el hilo con la carrera; un mensaje de un docente no sirve para marcar leído el hilo con la carrera; la campana, el panel y «Mi siguiente paso» cuentan el hilo con la carrera.

---

### US-404: Quién hereda el hilo y de qué lado escribe cada cuenta (Priority: P1)

Como coordinación nueva del curso o de la carrera, quiero encontrar lo conversado y escribir de un solo lado, para que nadie converse consigo mismo.

**Why this priority**: Una misma cuenta puede coordinar un curso y su carrera, y sin esta regla recibe un hilo consigo misma.

**Independent Test**: quien coordina el curso y la carrera escribe con COORDINACION en su curso y con CARRERA en otro. Si es la única cuenta de la carrera, el hilo de su curso no existe.

**Base**: `acceso.coordinacion_alcance`, consultada en cada petición, con `asignado_en` de la fila que da el lado.

**Pantalla**: P15.

**Acceptance Scenarios** (`relevo_en_el_hilo_con_la_carrera.feature`): quien recibe la asignación hereda el hilo con la carrera como leído; quien coordina el curso y su carrera escribe del lado del curso en el suyo; quien coordina un curso y la carrera escribe del lado de la carrera en los demás; sin otra cuenta activa del otro lado el hilo con la carrera no existe; un hilo con mensajes que pierde a la otra parte queda de solo lectura; un curso que sale del plan vigente cierra su hilo con la carrera.

---

### US-405: El docente no sabe del hilo y lo anterior no cambia (Priority: P1)

Como universidad, quiero que ninguna ruta muestre a un docente que este hilo existe, para que las coordinaciones conversen con reserva.

**Why this priority**: El alcance prohíbe que el docente lea o deduzca el hilo, y las conversaciones ya publicadas no pueden cambiar.

**Independent Test**: profesor.902 recibe el mismo estado, las mismas claves y los mismos valores en dos mundos iguales, uno con el hilo y otro sin él. Una base en V1_26 con mensajes conserva todos sus valores después de V1_27.

**Base**: V1_27, `crear_rol_app.sql`, `respaldar_neon.sh` y la consulta de control Q30.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`reserva_del_hilo_con_la_carrera.feature`): el docente recibe lo mismo con el hilo con la carrera y sin él; las claves nuevas valen cero y vacío para todo docente; el docente que dejó el curso no llega al hilo con la carrera; la migración conserva las conversaciones con los docentes; la base rechaza una conversación con dos contrapartes o con ninguna; la consulta de control encuentra un lado que no es del hilo; el hilo con la carrera queda fuera del respaldo, los reportes y los registros.

---

### Edge Cases

- Una cuenta con una sección recordada en dos días distintos ve un solo aviso, con la fecha del último recordatorio. El anterior queda sin leer en la base, no cuenta en la campana y P7 muestra solo el último.
- Un profesor que publica su carga después de un recordatorio de SIN_CARGA sigue viendo el recordatorio mientras la sección espere la declaración, porque la sección sigue pendiente.
- Una sección que supera la plantilla está pendiente mientras no esté declarada. Declarada, ya no espera al docente.
- La coordinación que dicta una sección de su curso ve sus propios pasos en el panel y no se envía recordatorios ni conversa consigo misma.
- El Director que dicta una sección recibe el recordatorio como docente y conversa solo del lado del profesor.
- Un docente con dos secciones del mismo curso tiene una sola conversación. Si deja una y conserva la otra, no pierde el acceso.
- La fecha límite de hoy sigue vigente hasta las 23:59 de Lima, y VENCIDA empieza al día siguiente.
- La fecha límite quitada y vuelta a poner reusa la fila de la carrera en el periodo, y no queda historial de fechas.
- Un curso de dos carreras puede mostrar una fecha anterior a la que fija una de ellas. La tarjeta de cada carrera dice la suya, y el docente y la coordinación del curso ven la más próxima, sin el nombre de la carrera. La fecha menor vale aunque ya esté vencida.
- Un curso que ningún plan de estudios vigente trae no tiene fecha límite, aunque su periodo tenga otras.
- Una cuenta con una fila de carrera y otra de curso fija la fecha por la primera y envía recordatorios por la segunda.
- Una cuenta COORDINADOR sin filas recibe el alcance CARRERA de `alcance_de()` sin ninguna carrera. No fija ni lee ninguna fecha, y P7 no le muestra la tarjeta.
- Un nombre, una nota o un código partido con espacios no se detectan. El patrón ve 8 cifras seguidas y formas de correo, como en J-36. El aviso fijo lo pide, no lo impide.
- Un número de 8 cifras que no es un código, como una fecha sin barras, también se rechaza. Es el mismo límite de la declaración de mejora.
- Un Back anterior a la 028 responde 404 a la ruta 34. La campana sale sin número, y el panel y P13 muestran solo los pasos.
- Una cuenta COORDINADOR con una fila docente fuera de su alcance no es docente de ese curso, así que no recibe avisos ni conversa.
- Una cuenta que dicta o coordina un curso, o que coordina una carrera, sin ninguna pareja posible ve «Mensajes» en el menú y la lista vacía con su texto.
- El docente que pasa a coordinar su mismo curso deja de ver su conversación anterior, porque sería consigo mismo.
- Una conversación de un periodo anterior se lee por la ruta 40 con las filas de ese periodo. P15 muestra solo el periodo vigente en esta entrega.
- La fila de carrera no lleva periodo, así que la coordinación nueva de la carrera lee también los hilos de periodos anteriores por la ruta 40, con el plan vigente en cada uno.
- Quien dicta una sección y coordina la carrera del mismo curso tiene dos entradas de ese curso en P15, la de docente y la de la carrera. Las dos nombran a la misma coordinación, y la segunda línea las distingue (R28-047).
- Una cuenta que escribe del lado de la carrera y después recibe el curso pasa al lado del curso. Sus mensajes anteriores conservan el lado con el que se escribieron.
- La coordinación de una carrera con varias cuentas ve los mensajes de sus colegas como de su propio lado. No suman sin leer y no dicen qué cuenta los escribió.

## Requirements *(mandatory)*

### Functional Requirements · Entrega 1

Base y Back.

- **FR-354** V1_25 crea `abet.recordatorio`, `abet.recordatorio_destinatario` y `abet.fecha_limite_carrera` con las claves, los índices y los permisos de `plan.md`. `abet_app` actualiza solo `recordatorio_destinatario.leido_en` y las tres columnas de la fecha, sin DELETE ni TRUNCATE.
- **FR-355** `abet_carga/avisos.py` tiene una sola función que da de cada sección si está pendiente, sus docentes activos sin contar a quien pregunta y si se recordó hoy (AD-496). La usan las rutas 34, 36 y 37.
- **FR-356** La ruta 34 `GET /api/avisos` responde, para la cuenta de la sesión y el periodo vigente, `fechas_limite`, `recordatorios` y `sin_leer`. Las fechas van por curso, ya resueltas con FR-361, y son solo las de los cursos que la cuenta dicta y que tienen una. Los recordatorios son solo los propios, de secciones todavía pendientes que la cuenta sigue dictando, y el último de cada una. Sin nada que mostrar responde listas vacías.
- **FR-357** La ruta 35 `POST /api/avisos/lectura` recibe en `recordatorios` una lista de 1 a 50 enteros `recordatorio_id` sin repetir, anota su primera lectura y responde 204, también si la sección se resolvió o hay otro más nuevo. Si alguno no es de la cuenta, no existe o es de una sección que ya no dicta, responde el mismo 403 y no anota ninguno. Una lista de otra forma o con un repetido responde 422.
- **FR-358** La ruta 36 `GET /api/recordatorios` da a la coordinación del curso, por sección, `pendiente`, `docentes` (cuántos lo recibirían), `recordada_hoy` y `ultimo`, el último recordatorio con su número de destinatarios y de lecturas, que va siempre y es `null` si la sección nunca se recordó, más `fecha_limite` del curso, ya resuelta con FR-361, que va siempre y es `null` si el curso no tiene fecha. Los números son los del envío, también para una coordinación nueva. No trae nombres, correos ni identificadores de cuenta.
- **FR-359** La ruta 37 `POST /api/recordatorios` recibe una lista de 1 a 100 secciones sin repetir y responde 201 con `enviados`, cada uno con los destinatarios que se guardaron, y `omitidas`, cada una con SIN_PENDIENTE, SIN_DESTINATARIO o RECIENTE, el primero que se cumpla. Las dos listas van por número de sección. Si no envía ninguno responde 409 solo con `detail`, que dice el motivo de la sección de menor número. Una sección ajena al curso responde 403 y no envía nada, después del 422 de un cuerpo mal formado. Todo el envío va en una transacción, con sus destinatarios.
- **FR-360** El límite de J-219 es un índice único por sección y día de Lima sobre la hora del envío, que es la del comienzo de la transacción. El conflicto se trata por sección como RECIENTE, y las secciones se escriben en orden de `seccion_id`.
- **FR-361** La ruta 38 `/api/fecha-limite` trabaja sobre una carrera y un periodo. `PUT` fija, cambia o quita la fecha de la carrera en el periodo vigente, entre hoy y 180 días después en hora de Lima, y `GET` la lee. La carrera tiene una sola fila por periodo, y de dos cambios a la vez queda el último confirmado. Las dos responden 200 con la única clave `fecha_limite`, con la forma de la ruta 36. La fecha de un curso es la de la carrera cuyo plan de estudios vigente en el periodo lo trae, la más próxima si son varias carreras con fecha, aunque ya esté vencida, y `null` si ninguna la tiene. Una `carrera` ausente o mal formada responde 422 con el texto de la ruta 28.
- **FR-362** Las rutas 36 y 37 usan `puede_analizar_curso()`. La ruta 38, al leer y al escribir, usa `puede_fijar_fecha()`, que acepta solo una cuenta COORDINADOR activa con la fila de esa carrera en `acceso.coordinacion_alcance`. No usa `alcance_de()`, que da CARRERA también a una cuenta sin filas. El profesor, la coordinación del curso, la de otra carrera y la cuenta sin filas reciben 403, con el texto del rol para el profesor y con «La carrera no está a su cargo.» para los demás. Toda escritura de esta spec comprueba el permiso dentro de su transacción, con la regla de AD-507.
- **FR-363** El estado de la fecha es EN_PLAZO, CERCA desde 3 días antes o VENCIDA desde el día siguiente, lo calcula el Back con el día de Lima y ninguna ruta de carga ni de declaración lo lee.
- **FR-364** Las rutas nuevas siguen el orden de las rutas 29 a 31, que es 401, 403 de rol si la ruta lo tiene, 422 de la dirección, 403 del curso o de la conversación, 422 del cuerpo, 409 y 429. El periodo, el curso y el docente van en la consulta y no en el cuerpo. Llevan `Cache-Control: no-store`, listas cerradas de claves y líneas de registro con `usuario_id` y conteos, sin nombres, correos ni textos.
- **FR-365** Q29 busca lo que ningún cambio de personas puede causar, y da 0 en la base de pruebas y en `controles_neon.sql`.
- **FR-384** El respaldo excluye desde la entrega 1 los datos de las tres tablas de V1_26, y exige sus definiciones solo cuando el historial de Flyway del volcado ya trae esa migración, como hoy con V1_18.

Front.

- **FR-366** La cabecera de toda pantalla con sesión lleva la campana, con `sin_leer` de la ruta 34 y su nombre accesible. Con 0 o con una falla no lleva número.
- **FR-367** Una sola lectura de la ruta 34 sirve a la cabecera, al panel y a P13. Se pide al iniciar la sesión, al volver a ver la pestaña, al abrir el panel y después de una escritura que cambia los pasos. No hay consulta por reloj, y una respuesta de otra sesión se descarta.
- **FR-368** El panel lista los documentos de `cargarLaLlegada` en su orden y sin tope, salvo los R-18 que la carrera solo puede ver, que no son órdenes. Cada aviso dice qué falta y de qué sección o curso es, y lleva un botón secundario a la pantalla donde se resuelve. Si la lectura de los pasos falla, el panel dice R28-031.
- **FR-369** Una sola función del Front une la llegada con la ruta 34, la fecha por código de curso y el recordatorio por `seccion_id`, y solo en los pasos 1 a 3 del R-17. El panel y P13 dibujan su resultado con los mismos textos. En P13 van debajo del botón del documento, en «Ahora» y en «Después le toca». R28-004 sale una sola vez por panel o pantalla, en el primer documento recordado. Los botones del panel no cuentan para la regla de las cuatro palabras de FR-284 de la spec 025, porque repiten a propósito los de P13 y cada uno lleva su documento en el nombre accesible.
- **FR-370** El panel o P13 anota la lectura de un recordatorio una vez, cuando lo dibuja con la pestaña a la vista, sin exigir que la persona desplace la página y sin vaciar la memoria de las otras pantallas (`invalida: false` de `src/servicios/api.ts`).
- **FR-371** P7 de la coordinación del curso muestra el envío por sección y a todas las enviables, las omitidas si algo cambió entre la lectura y el envío, el estado de lectura y la fecha límite sin control para cambiarla. P7 manda en `secciones` las enviables que da la ruta 36, con un máximo de 100 por número de sección, y el botón cuenta las que manda. El envío a varias secciones pide confirmar en la misma página, con «Enviar» y «Cancelar», y el de una sola sale con un clic. El resultado se escribe en pasado. Un filtro muestra todas las secciones, las que tienen pasos pendientes o las que tienen su último recordatorio sin leer, y una opción en 0 queda deshabilitada. P7 de la coordinación de la carrera muestra una tarjeta de la fecha límite con su formulario por cada código de `alcance.carreras` de la ruta 2, y ninguna si la lista está vacía. La tarjeta lleva siempre R28-035, y una fecha vencida no va en negrita. Esa vista pide la ruta 38 y no la 36, y no trae recordatorios. En los cursos que la cuenta coordina, las filas de la maqueta reemplazan a las de hoy, con el estado de la sección, su último recordatorio y sus botones, y conservan la línea de los trabajos y «Ver resultado». La vista de la carrera conserva las suyas. Si la ruta 36 falla, la tarjeta lo dice con R28-032 y permite pedirla otra vez.
- **FR-385** Con un R-17 en los pasos 1 a 3 y la fecha VENCIDA, una línea bajo la cabecera lo dice y lleva a ese paso. Con varios dice cuántos son y abre el panel. No sale en P13 ni en la pantalla a la que lleva, no flota y no suma peticiones, porque usa la unión de FR-369.

### Functional Requirements · Entrega 2

Base y Back.

- **FR-372** V1_26 crea `acceso.conversacion`, `acceso.mensaje` y `acceso.conversacion_lectura` con las claves, los índices y los permisos de `plan.md`. `abet_app` actualiza solo `conversacion_lectura.hasta_mensaje_id`, sin DELETE ni TRUNCATE.
- **FR-373** `parte_de_la_conversacion()` aplica la matriz de `plan.md` con las filas de hoy, en cada petición. Las rutas 40 a 42 la usan.
- **FR-374** La ruta 39 `GET /api/conversaciones` lista las parejas posibles de la cuenta en el periodo, con mensajes o sin ellos, y a la coordinación también las conversaciones que existen con docentes que dejaron el curso, sin secciones y con `puede_escribir` falso. El docente conserva su conversación existente aunque el curso quede sin coordinación, también con `puede_escribir` falso. Trae los mensajes sin leer de cada una. El nombre del docente va solo a la coordinación, y es `null` si no existe.
- **FR-375** La ruta 40 `GET /api/conversaciones/mensajes` da hasta 50 mensajes en orden, que son los últimos, los siguientes a `desde` o los anteriores a `antes`, con `hay_mas`. Trae el lado de cada uno y no dice si la otra parte leyó. Una pareja posible sin mensajes recibe 200 vacío, y leer nunca crea la conversación. Un docente retirado que nunca tuvo conversación da a la coordinación el mismo 403 que una ajena, también en las rutas 41 y 42.
- **FR-376** La ruta 41 `POST /api/conversaciones/mensajes` guarda un texto de 1 a 1000 caracteres con la normalización de `app/rutas/mejora.py` y una clave de envío. El mismo autor con la misma clave, el mismo destino y el mismo texto normalizado recibe 200 con el mensaje ya guardado, sin gastar cupo. Con otro destino u otro texto recibe 409 sin ningún mensaje.
- **FR-377** Un texto con 8 cifras seguidas o forma de correo recibe 422 sin repetir el valor, y un CHECK con el mismo patrón lo rechaza en la base. El texto de un mensaje sale solo en las respuestas correctas de las rutas 40 y 41, para sus dos partes. Ningún error ni registro lo lleva, tampoco un 500. El filtro no promete más que esos dos patrones.
- **FR-378** La ruta 41 responde 409 en un periodo que no es el vigente, sin coordinación activa o con un docente que ya no dicta el curso, y 429 desde el mensaje 11 de una cuenta en un minuto, contado entre todas sus conversaciones y sin que dos envíos a la vez lo pasen.
- **FR-379** La ruta 42 `POST /api/conversaciones/lectura` anota hasta qué mensaje de esa conversación leyó la cuenta, sin retroceder. Los anteriores cuentan como leídos. Los mensajes del propio lado nunca cuentan como sin leer, y para la coordinación tampoco los anteriores a su asignación (`coordinacion_alcance.asignado_en`). La ruta 34 suma `conversaciones_sin_leer`, un número que entra en `sin_leer`, sin decir con quién.
- **FR-380** Los roles `abet_lectura` y `powerbi_lectura` no leen las tablas de V1_26, el respaldo lleva sus definiciones sin filas y Q30 da 0 en la base de pruebas y en `controles_neon.sql`.

Front.

- **FR-381** P15 «Mensajes» muestra la lista, la conversación con «Ver mensajes anteriores», el campo con su límite y el aviso de privacidad siempre a la vista. Los textos se dibujan como texto, sin HTML ni enlaces, y viven solo en la memoria de la pantalla. Un 403 los quita junto con el texto a medio escribir, y una respuesta de otra conversación o de otra sesión se descarta.
- **FR-382** El Front consulta la ruta 40 al abrir la conversación, al volver a la pestaña, después de enviar y al pulsar «Actualizar», una a la vez y nunca por reloj. «Actualizar» está siempre a la vista en una conversación abierta y cargada, y el botón principal sigue siendo «Enviar mensaje». La pantalla dice la hora de la última revisión (R28-022). Si una consulta falla, lo leído sigue a la vista con R28-043 y no se reintenta sola. «Volver a cargar los mensajes» sale solo en la falla al abrir y en la de «Ver mensajes anteriores». Con la conversación cargada, lo nuevo se reintenta con «Actualizar». La ruta 40 conserva `desde` y `hay_mas` (enmienda del 2026-12-24, decisión del Gerente ABET).
- **FR-383** El menú trae «Mensajes» solo si la cuenta dicta o coordina un curso en el periodo vigente. La entrada y los botones «Escribir» no salen si la ruta 34 responde 200 sin `conversaciones_sin_leer` o responde 404, porque ese Back no tiene chat. Ante otra falla de la ruta 34 la entrada se queda (enmienda del 2026-12-24, decisión del Gerente ABET).
- **FR-386** La misma conversación de P15 se abre con un botón en P3 y P4 de una sección, para su docente, y en la fila de P7, para la coordinación del curso, con un botón por docente. El botón sale solo si la ruta 39 trae esa pareja en el periodo vigente, y si la ruta falla no sale y la pantalla sigue igual. Usa las rutas 39 a 42 sin cambios. En una pestaña hay como máximo una conversación abierta, y abrir otra, ocultar su fila o ir a otra pantalla cierra la anterior. Su consulta pendiente de la ruta 40 se cancela antes de pedir la nueva.
- **FR-387** Con `conversaciones_sin_leer` mayor que 0, el panel al abrirse y P13 al dibujarse piden la ruta 39 y muestran una línea por conversación con mensajes sin leer, con su contraparte. En P13 van en la tarjeta «Mensajes nuevos», después de los pasos y antes de «Ver todas mis secciones». Cada línea es un enlace a P15 con esa conversación abierta, que viaja en la memoria del Front y no en la dirección. Mientras la ruta 39 responde, y si falla, queda R28-023. Si responde sin mensajes sin leer, se quitan la línea y la tarjeta y la ruta 34 se pide una sola vez, sin repetir la 39 por ese resultado. Ninguno muestra textos de mensajes. Al docente el Front le escribe siempre «Coordinación del curso {codigo}», sin leer otro dato de la respuesta.

### Functional Requirements · Entrega 4 (enmienda del 2026-12-29)

Base y Back.

- **FR-391** V1_27 deja que `acceso.conversacion` tenga un docente o una carrera, exactamente uno, con un solo hilo por periodo, curso y carrera, y suma CARRERA a los lados de `acceso.mensaje`. No escribe, cambia ni borra ninguna fila. `abet_app` suma solo el INSERT de `conversacion.carrera_id`, sin UPDATE, DELETE ni TRUNCATE nuevos.
- **FR-392** El hilo con la carrera es posible si el curso está en el plan de estudios vigente de esa carrera en el periodo (BR-ACCESO-13) y cada lado tiene una cuenta activa distinta. Con mensajes y sin la otra parte se lee y no se escribe. Sin mensajes y sin la otra parte no existe. Fuera del plan vigente responde 403 a las dos, aunque tenga mensajes.
- **FR-393** El lado sale de las filas de hoy, en cada petición. Es COORDINACION si la cuenta pasa `puede_analizar_curso()` en ese curso, y si no, CARRERA si pasa `puede_fijar_fecha()` en esa carrera. Una cuenta tiene un solo lado por hilo, y el lado CARRERA de un hilo nunca incluye a quien coordina su curso.
- **FR-394** La ruta 39 suma la clave `con_la_carrera`, que va siempre, con los hilos de la cuenta ordenados por asignatura y después por carrera. Cada uno trae `asignatura`, `carrera`, `carrera_nombre`, `lado`, `sin_leer`, `ultimo_en` y `puede_escribir`. La clave `conversaciones` conserva sus elementos, sus claves y su orden, y nunca trae un hilo con la carrera.
- **FR-395** Las rutas 40 a 42 reciben `carrera`, el código, en lugar de `profesor`. Los dos a la vez dan el 422 genérico, y una carrera mal formada, el texto de la ruta 28. Quien no es parte recibe el 403 de siempre, también si la carrera no existe. Lo demás de FR-375 a FR-379 vale igual, con el cupo y la clave de envío contados entre las conversaciones y los hilos. El 409 por falta de la otra parte es R28-050 para el curso y el de siempre para la carrera.
- **FR-396** La ruta 34 suma la clave `sin_leer_con_la_carrera`, que va siempre y cuenta hilos y no mensajes. `sin_leer` y `conversaciones_sin_leer` conservan su significado y no la incluyen. Para cada cuenta no cuentan los mensajes de su propio lado, aunque los escriba otra cuenta, ni los anteriores a la asignación que le da ese lado.
- **FR-397** Ninguna respuesta a un docente cambia porque el hilo exista. Para una cuenta PROFESOR las claves nuevas valen 0 y `[]` sin consultar los hilos, y `carrera` en las rutas 40 a 42 da el mismo 403 con hilo y sin él. La consulta de las conversaciones con los docentes excluye los hilos con la carrera de forma expresa.
- **FR-398** Las líneas `mensaje_enviado`, `mensaje_rechazado` y `conversacion_leida` suman la carrera cuando el hilo es con ella, sin textos ni nombres. El respaldo y los roles de los reportes no cambian, porque no hay tablas nuevas. Q30 suma el lado que no es del tipo de conversación.

Front.

- **FR-399** P15 lista los hilos de `con_la_carrera` después de las conversaciones con los docentes y los abre con el mismo componente, con las rutas 40 a 42 y `carrera`. El menú trae «Mensajes» también si `alcance.carreras` de la ruta 2 tiene algún código y la ruta 34 trae `sin_leer_con_la_carrera`. Para esa cuenta, un 200 sin la clave o un 404 esconde la entrada, y ante otra falla vale FR-383. P3, P4 y P7 no ofrecen el hilo ni cambian.
- **FR-400** Con el hilo abierto, R28-046 reemplaza a R28-018 y está a la vista antes del campo, también sin mensajes. Cada mensaje dice su lado con R28-049 y nunca «Usted», porque lo puede haber escrito otra cuenta. El aviso fijo, el límite, «Actualizar» y las fallas son los de FR-381 y FR-382.
- **FR-401** La campana muestra `sin_leer` más `sin_leer_con_la_carrera`. El panel y P13 piden la ruta 39 si `conversaciones_sin_leer` o `sin_leer_con_la_carrera` es mayor que 0, y suman una línea R28-048 por hilo sin leer, que abre P15 con él. R28-023 cuenta las dos claves. Lo demás de FR-387 vale igual.
- **FR-402** La lista vacía de P15 explica quién aparece según la cuenta (R28-015, R28-051 y R28-052), y el texto del docente no menciona la carrera. Con un Back sin `con_la_carrera` quedan los textos de hoy.

## Success Criteria *(mandatory)*

- **SC-178** Cada escenario de los 21 `.feature`, 15 de las entregas 1 y 2 y 6 de la 4, tiene su prueba en pytest-bdd, en Vitest o en Playwright, y pasa antes de publicar su entrega.
- **SC-179** Cada ruta de la 34 a la 42 tiene su prueba de 401. Las rutas 35 a 38 y 40 a 42 tienen una de 403 que comprueba que la base no cambió, y la 34 y la 39 una que comprueba que solo traen lo propio.
- **SC-180** Con el mismo mundo inventado, los documentos de P13, sin contar los R-18 que la carrera solo puede ver, son los primeros del panel, en el mismo orden y con la misma fecha y el mismo recordatorio, en todos los casos de `tests/spec025` del Front y en uno con cuatro pendientes.
- **SC-181** Las rutas 34 a 38 no traen ningún correo ni código de estudiante. En las rutas 39 a 42 el sistema no agrega ninguno, y todo mensaje guardado pasa el filtro de FR-377. Ninguna línea del registro ni respuesta de error trae el texto de un mensaje.
- **SC-182** P13 cumple SC-158 de la spec 025 con su enmienda, a 375x812 y a 1100 px. La única fecha de la página es la de esta spec, y la campana no aumenta el alto de la cabecera, cuyo botón principal ya termina en 812,3 px con la cuenta más cargada (`audit.md` de la 025). La tarjeta «Mensajes nuevos» va al final y no mueve ese botón.
- **SC-183** Q29 y Q30 dan 0 filas en la base de pruebas y una fila con cada siembra a propósito.
- **SC-184** Una conversación abierta que nadie toca durante 10 minutos no hace ninguna consulta a la ruta 40 después de la de abrir, y nunca hay dos en curso a la vez. La consulta cada 30 segundos no cabe en el presupuesto de `plan.md` según la medida de T989, así que la entrega 2 se publica sin ella (enmienda del 2026-12-24).
- **SC-185** Las suites del Back y del Front pasan con las cifras de partida de `develop` más las pruebas nuevas.
- **SC-186** La entrega 2 no se publica en Production hasta que Jefferson lo pida (respuesta a D-131, 2026-12-24).
- **SC-188** Con dos mundos inventados iguales, uno con hilo y otro sin él, las respuestas de las rutas 34 y 39 a 42 a un docente son iguales en estado, claves y valores, salvo el número de `mensaje_id`.
- **SC-189** Cada operación del hilo con la carrera (leer, escribir y marcar leído) tiene su prueba de 401 y de 403, que comprueba que la base no cambió, con el docente, la coordinación de otro curso, la de otra carrera y una cuenta sin filas.
- **SC-190** Una base en V1_26 con conversaciones, mensajes y lecturas conserva los mismos valores en V1_27, y el Back 0.24.0 responde lo mismo sobre las dos.
- **SC-191** El Front anterior a la entrega 4 muestra las mismas conversaciones, la misma campana y ningún error con el Back nuevo, y el Front nuevo se ve como el anterior con un Back sin las claves nuevas.
- **SC-192** Q30 da 0 filas en la base de pruebas y una por cada siembra a propósito, y la entrega 4 no se publica en Production hasta que Jefferson lo pida.

## Decisiones abiertas

De la carrera (D) y de Jefferson (J). Mientras una no se decida, el sistema aplica el valor provisional. El estado al 2026-12-24 es este.

- **Aprobados por Jefferson**, porque la pregunta de aprobación los nombra. J-219 (un recordatorio por sección al día), J-220 (fecha cercana desde 3 días antes, que nunca impide registrar), J-224 (la coordinación ve el nombre del docente y el docente ve «Coordinación del curso»), J-226 (texto fijo) y J-227 (el profesor sabe que la coordinación ve si abrió el recordatorio).
- **Rigen con el valor propuesto y se pueden cambiar.** J-218, J-221, J-222, J-223 y J-225. La pregunta de aprobación no los nombra, así que no constan como confirmados. El valor de J-222 cambia el 2026-12-24 por decisión del Gerente ABET, con la medida de T989 y la regla de SC-184, y no es una respuesta de Jefferson.
- **Respondidas por Jefferson el 2026-12-24, en el chat del Gerente ABET.** D-132 queda cerrada con «La carrera una sola para todos». En D-131 acepta el riesgo del texto que el filtro no reconoce, con el aviso fijo junto al campo. No da un plazo de conservación, así que sigue el valor provisional de no borrar ningún mensaje.

| ID | Decisión | Valor provisional o propuesto | Quién decide |
| --- | --- | --- | --- |
| D-131 | Cuánto tiempo se conservan los mensajes, y si se acepta el riesgo de que alguien escriba un nombre, una nota o un código de una forma que el filtro no reconoce | Riesgo aceptado, con el aviso fijo junto al campo. Sin plazo, sigue el valor provisional. No se borra ningún mensaje, no existe tarea de borrado y el respaldo los deja fuera. Un plazo pide después una historia propia | Jefferson, respondida el 2026-12-24 |
| D-132 | Quién fija la fecha límite, cada coordinación de curso o la carrera una para todos | Cerrada. La carrera, una sola para todos | Jefferson, cerrada el 2026-12-24 |
| J-218 | Qué cuenta la campana | Solo novedades sin leer (recordatorios y conversaciones). La alternativa del alcance suma además los pasos pendientes y repite el número del menú | Jefferson |
| J-219 | Límite de envíos repetidos | Uno por sección y día de Lima | Jefferson |
| J-220 | Desde cuándo la fecha está cerca | 3 días antes | Jefferson |
| J-221 | Largo máximo de un mensaje | 1000 caracteres | Jefferson |
| J-222 | Cuándo se consulta la conversación abierta | Al abrir, al volver a la pestaña, después de enviar y con «Actualizar», sin consulta por reloj (decisión del Gerente ABET del 2026-12-24, que reemplaza los 30 segundos con pausa a los 5 minutos) | Jefferson, si quiere cambiarlo |
| J-223 | Quién hereda la conversación al cambiar las personas | La coordinación nueva sí, con lo anterior como leído, y el docente nuevo no | Jefferson |
| J-228 | Quién conversa con la coordinación de la carrera | Solo la coordinación de cada curso de su plan, con todas las cuentas de cada lado en el mismo hilo (alcance del Gerente ABET del 2026-12-29). Los docentes quedan fuera | Jefferson, si quiere cambiarlo |
| J-229 | Si el hilo con la carrera dice qué cuenta escribió cada mensaje | No. Dice solo el lado, también a las demás cuentas de la misma carrera | Jefferson, si quiere cambiarlo |
| J-230 | Qué pasa con el hilo si el curso sale del plan vigente de la carrera | Ninguna de las dos lo lee, no se borra y vuelve si el curso vuelve al plan | Jefferson, si quiere cambiarlo |
| J-224 | El nombre del docente en los mensajes | Se muestra a la coordinación de su curso en P15, en el panel, en P13 y en P7, con un cambio fechado de BR-RESULTADOS-18. Si no se aprueba, se usa siempre la sección | Jefferson |
| J-225 | Tope de mensajes seguidos | 10 por minuto y cuenta | Jefferson |
| J-226 | Si el recordatorio admite una nota escrita | No. Lleva un texto fijo, y así la entrega 1 no guarda texto libre | Jefferson |
| J-227 | Si el docente sabe que su lectura se registra | Sí. El panel dice «La coordinación del curso ve si abrió este recordatorio.» En el chat ninguna parte ve la lectura de la otra | Jefferson |

D-47 (si la coordinación ve los correos de los profesores) sigue abierta y esta spec no la necesita.

## Decisiones del líder

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-494 | Los avisos de estado los calcula el Front con `cargarLaLlegada`, y la ruta 34 trae solo lo que se guarda | Dos cálculos de la misma regla terminan por discrepar, y el Back no distingue los pasos 2 y 3 (AD-415) |
| AD-495 | Una sola ruta 34 para la campana, sin consulta por reloj | El recordatorio no es urgente al segundo, y una consulta por cada pestaña abierta mantiene despierta la base |
| AD-496 | Pendiente, con destinatario y recordada hoy son tres preguntas. Pendiente es la etapa SIN_CARGA o CON_RECHAZO, o una carga publicada sin declaración. SIN_PLAN y SIN_PROFESOR no lo son | Es lo que la coordinación ya ve en P7. Una carga publicada sigue PUBLICADA aunque su docente ya no esté activo (`abet_carga/avance.py`), así que puede faltar a quién enviarle |
| AD-497 | Los destinatarios se guardan al enviar, y el índice único usa la hora del envío en hora de Lima, sin una columna de día ni de motivo | La lectura es de una persona, y ninguna pantalla lee el motivo. Una sola hora no puede contradecirse |
| AD-498 | La fecha límite es una fila por carrera y periodo. `puede_fijar_fecha()` busca la fila de la carrera, el Back resuelve la fecha de cada curso con la relación de BR-ACCESO-13 y calcula su estado | La carrera fija una sola para todos (D-132). `alcance_de()` da CARRERA también a una cuenta sin filas, así que no sirve de permiso. Nadie pidió un historial, la base ordena sola dos cambios a la vez, y el reloj del navegador no decide un vencimiento |
| AD-499 | Los mensajes viven en el esquema `acceso` | `abet` va entero al respaldo y sus columnas las revisa Q04. En `acceso` ya existe una lista de tablas que el respaldo lleva sin datos |
| AD-500 | La coordinación nombra la conversación con `profesor`, el identificador de la cuenta, que solo ella recibe y solo en la ruta 39. El docente no manda ni recibe ninguno, y la ruta 34 no lo trae | Una conversación sin mensajes todavía no existe en la base, y una sección compartida no distingue a sus docentes. El número no da ningún permiso por sí solo |
| AD-501 | Cada envío toma `pg_advisory_xact_lock` primero sobre su autor y después sobre su conversación, en READ COMMITTED, y recién entonces comprueba el permiso, la clave y el cupo e inserta | El primero ordena el cupo y la clave, y el segundo hace que el orden de los identificadores sea el de confirmación, sin el cual `desde` puede saltarse un mensaje. En REPEATABLE READ la instantánea sería anterior a la espera. `SELECT … FOR UPDATE` pide un permiso de UPDATE que el rol no debe tener |
| AD-502 | La conversación se consulta cuando la persona actúa, sin reloj y sin una conexión abierta | Una conexión abierta pide un canal común entre instancias. La consulta cada 30 segundos mide 133 ms de CPU de media contra 35 ms y mantiene despierta la base (T989). El código del reloj se quita sin dejar un interruptor. Cambia el 2026-12-24 |
| AD-503 | Marcar leído no sube la época de la memoria del Front | Vaciarla en cada apertura del panel deshace la precarga de la spec 019 |
| AD-504 | Dos migraciones y dos publicaciones, en el orden base, Back y Front | La entrega 1 sirve sola, y la 2 se publica solo cuando Jefferson lo pida |
| AD-505 | Un solo papel por cuenta, curso y periodo, con las reglas de `app/permisos.py` (matriz de `plan.md`). `parte_de_la_conversacion()` combina `puede_analizar_curso()` y el alcance docente de `puede_subir()`, y no define otro | Una fila docente fuera del alcance de una cuenta COORDINADOR no da permiso hoy, y tampoco aquí. La coordinación de la carrera no es parte de estas conversaciones. Cambia el 2026-12-29 solo para el hilo con la carrera, que tiene su propia regla (AD-514) |
| AD-506 | Ninguna ruta edita ni borra recordatorios ni mensajes, y el rol no tiene DELETE | El alcance lo pide para los mensajes, y la falta del permiso lo garantiza aunque falle el código |
| AD-507 | El permiso se comprueba en la transacción que escribe. Un cambio de asignación confirmado después cuenta como posterior, y el acceso termina en la petición siguiente. Una lectura usa una sola instantánea | Decisión del Gerente ABET. Ordenar las escrituras con las operaciones administrativas pide bloqueos en guiones que no son de esta spec, para una ventana de milisegundos |
| AD-508 | El panel y P13 comparten la respuesta de la ruta 34 y una sola función que la une a los documentos | Dos uniones de los mismos datos terminan por discrepar, y dos lecturas duplican peticiones |
| AD-509 | La contraparte del panel y de P13 sale de la ruta 39, que se pide solo con mensajes sin leer y no se guarda en la memoria del Front | La ruta 34 sigue sin decir con quién es (C09), y una lista guardada mostraría mensajes ya leídos |
| AD-513 | El hilo con la carrera usa las tablas de V1_26, con `carrera_id` en `acceso.conversacion` (opción A de `plan.md`) | La clave de envío, el cupo, los bloqueos, los permisos, el respaldo sin datos y Q30 ya valen para esas tablas. Unas tablas aparte repiten cada garantía y obligan a sumar el cupo entre dos |
| AD-514 | `parte_del_hilo_con_la_carrera()` es una función y una consulta propias, y `PAREJAS` no cambia salvo para excluir los hilos | Una sola consulta con los dos tipos puede mostrar un hilo a un docente por un error de una condición. Separadas, la del docente nunca lee un hilo |
| AD-515 | Las claves `con_la_carrera` y `sin_leer_con_la_carrera` van aparte, siempre presentes, y `sin_leer` no las suma | El Front 0.24.0 rechaza la lista entera ante un `lado` desconocido (`resumenDe` de `mensajes.ts`), y un número sumado en la campana quedaría sin explicación. Una clave que solo sale cuando hay hilo delata que existe |
| AD-516 | La carrera va como código en `carrera`, y el lado lo resuelve el Back | El código ya viaja en las rutas 28 y 38 y no es de una persona. Una cuenta tiene un solo lado por hilo, así que no lo elige |
| AD-517 | El hilo sin la otra parte existe solo si ya tiene mensajes, y entonces es de solo lectura | Es la regla que ya vale para el docente de un curso sin coordinación (FR-374) |
| AD-518 | Un mensaje del hilo nunca dice «Usted» ni qué cuenta lo escribió | Varias cuentas comparten el lado de la carrera, y «Usted» atribuye a quien lee un texto ajeno. Decir quién escribió pide un nombre que el alcance prohíbe |
| AD-519 | Una cuenta PROFESOR no consulta los hilos | Su respuesta es constante por construcción, y la ruta 34 no suma costo para la mayoría de las cuentas |

## Decisiones que esta spec cierra o enmienda

- **US-66 de la spec 007** («a quién recordar») queda atendida dentro del sistema por US-386 a US-388, sin mostrar correos. Su versión con correos sigue esperando a D-47.
- **BR-RESULTADOS-18** recibe un cambio fechado en la entrega 2 (T981), con la ruta 39 como excepción que da el nombre del docente a la coordinación de su curso (J-224).
- **BR-AVANCE-04 y BR-AVANCE-05** no cambian. El recordatorio llega por la ruta 36, y la 17 conserva su lista cerrada.
- **FR-282 y SC-158 de la spec 025** se enmiendan con estos textos, que T962 copia con su fecha en la spec 025, sin tocar los resultados de su `audit.md`.
  - *FR-282, enmienda del 2026-12-23 (spec 028).* P13 admite dos textos con fecha, la fecha límite del registro y el recordatorio de la coordinación, solo en los pasos 1 a 3 de un R-17 y debajo del botón de su documento. Los títulos, las razones y los botones siguen sin fechas ni plazos, y ningún texto lleva nombres de personas.
  - *SC-158, enmienda del 2026-12-23 (spec 028).* El humo comprueba que P13 no trae ninguna fecha fuera de esos dos textos, y que sin fecha límite ni recordatorio no trae ninguna. Todo lo demás de SC-158 sigue igual, también con los dos textos a la vista.
  - *FR-282 y SC-158, segunda enmienda, con la entrega 2 (T981).* P13 admite al final la tarjeta «Mensajes nuevos», que nombra a la contraparte. Solo la coordinación del curso lee ahí el nombre de un docente, y ningún docente lee el de la coordinación. Sus líneas son enlaces y no botones, así que FR-284 no cambia, y la tarjeta no lleva fechas.
- **FR-371, enmienda del 2026-12-24 (T975).** La decidió el Gerente ABET al revisar la entrega 1 en el Front, no Jefferson, y `design-system/abet-ulima/pages/avisos.md` del Front la señalaba como pendiente de pasar a esta spec. Cuatro decisiones de P7.
  - *Fuera del periodo vigente.* Las rutas 37 y 38 responden 409 (FR-361), así que P7 no ofrece botones que solo fallan. Se ven la fecha y la lectura de los recordatorios, sin «Enviar recordatorio» ni su confirmación, y sin «Fijar fecha límite», «Cambiar fecha límite» ni «Quitar fecha». Un periodo es el vigente si coincide con el de la ruta 18.
  - *Filtro por curso.* En la vista del curso, el filtro «Todas ({n})», «Faltan ({n})» y «Sin leer ({n})» reemplaza al casillero «Mostrar solo las secciones que faltan», y cada curso lleva el suyo. El casillero queda arriba de la pantalla y actúa solo sobre los cursos que conservan la tabla de hoy, es decir los que no tienen esta vista, o cuya ruta 36 dio 404, falló o vino sin secciones, y no aparece mientras la ruta 36 responde. Al cambiar de periodo el filtro empieza de cero.
  - *El .zip.* El bloque del .zip va después de las filas de la sección. Un curso que conserva la tabla de hoy lo deja donde está hoy, y el bloque no salta mientras la ruta 36 responde, porque el esqueleto de 4 filas ocupa su lugar.
  - *Qué cuenta como «Sin leer».* Es el último recordatorio de la sección que ningún docente abrió (`leidos` en 0). Con todos los docentes la marca es «Leído» y, con algunos pero no todos, la fila dice «Lo leyó 1 de {n} docentes.» o «Lo leyeron {l} de {n} docentes.» sin marca y no entra en el filtro «Sin leer». El resultado del envío de una sola sección se dice en su fila, y si el filtro elegido la deja fuera, o el envío fue a todas, se dice bajo el botón del curso con el foco ahí.
- **FR-371, segunda enmienda del 2026-12-24 (T981).** La decide el Gerente ABET y cierra la contradicción 1 de `audit.md`. La regla de que la coordinación de la carrera no envía recordatorios vale para los cursos que la cuenta no coordina. Una cuenta con filas de carrera y de curso conserva los dos permisos, y en los cursos que coordina ve la vista del curso, con el envío y la lectura de los recordatorios. El escenario «La carrera ve P7 sin los controles del recordatorio» no cambia, porque su cuenta no coordina ningún curso.
- **FR-284 y FR-289 de la spec 025** no cambian en P13 ni en el menú. FR-369 escribe la excepción del panel.

- **Enmienda del 2026-12-29 (ABET-23).** Decide el alcance el Gerente ABET. Cambia lo que sigue, y lo demás de las entregas 1 y 2 queda igual.
  - *AD-505.* La coordinación de la carrera sigue sin ser parte de las conversaciones con los docentes. Es parte solo del hilo con la carrera.
  - *FR-383.* La entrada «Mensajes» sale también para quien solo coordina una carrera, con la condición de FR-399. El escenario «Una cuenta sin conversaciones posibles no ve la entrada del menú» conserva su título y pasa a una cuenta COORDINADOR sin filas de alcance.
  - *FR-387 y J-218.* La campana suma además `sin_leer_con_la_carrera`, y el panel y P13 traen también los hilos con la carrera.
  - *R28-015.* La lista vacía ya lleva una ayuda por cuenta desde ABET-22 (Front `740914f`), que esta spec no tenía escrita. La del docente no cambia, la de la coordinación del curso pasa a R28-052 y la de la carrera es R28-051.
  - *BR-RESULTADOS-18.* No cambia. El hilo con la carrera no trae nombres ni identificadores de personas.

## Fuera de alcance

- El correo, las notificaciones del navegador y los mensajes de texto al teléfono.
- Conversaciones de un docente con la coordinación de la carrera y de las coordinaciones de cursos distintos entre sí, y abrir el hilo con la carrera desde P3, P4 o P7.
- Grupos, chat entre profesores, adjuntos, imágenes, enlaces activos, edición, borrado, búsqueda y reacciones.
- Un aviso de la fecha límite que bloquee, cierre o marque una carga o una declaración.
- Recordatorios automáticos por calendario, y recordatorios sobre el R-18 o sobre los trabajos de los alumnos.
- La lectura de las conversaciones con los docentes por el Director o por quien administra el sistema desde una pantalla.
- El borrado por antigüedad, porque la respuesta a D-131 no fija un plazo.
