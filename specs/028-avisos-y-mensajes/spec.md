# Feature Specification: Avisos y mensajes

**Feature Branch**: `docs/028-ABET-17-avisos-y-mensajes` del Back (spec). La implementación va en `feat/028-avisos` y después en `feat/028-mensajes`, cada una con el mismo nombre en los dos repos, porque la CI del Back clona la rama del Front que se llama igual (AD-468 de la spec 027)
**Created**: 2026-12-23
**Status**: Borrador para aprobación. Nada se programa hasta que Jefferson la apruebe, y cada entrega se aprueba y se publica por separado.
**Input**: Jefferson, el 2026-12-23, «Seria interesante colocar un panel de notificaciones o alertas de recordatorio para los profesores. Asimismo, tambien sería interesante habilitar un chat entre el coordinador y cada uno de sus profesores.» El alcance propuesto por el Gerente ABET (ABET-17 y ABET-18) reparte el pedido en dos entregas.

## Épica

> **EP-28. Avisos y mensajes (propuesta).** Hoy el profesor se entera de lo que le falta solo si abre «Mi siguiente paso», y la coordinación que ve una sección atrasada en «Avance del registro» tiene que buscar un correo y escribir por fuera del sistema. Esta épica pone una campana en la cabecera con un panel de avisos, deja que la coordinación del curso envíe un recordatorio y fije una fecha límite, y en una segunda entrega abre una conversación de solo texto entre esa coordinación y cada docente de su curso.

**Límite que la spec declara.** Un aviso dentro del sistema no llega a quien no entra. El correo queda como entrega 3, sin historias aquí, después de publicar el ingreso con código (US-20 de la spec 001). J-04 fija el proveedor para datos reales, y D-47 sigue abierta.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid`, códigos de estudiante de 99000000 a 99999999 y asignaturas que empiezan en 999. El mundo común es el curso 999001 de 2026-2, con las secciones 901, 902 y 903, sus docentes `profesor.901`, `profesor.902` y `profesor.903`, la coordinación `coordinacion.curso` y la coordinación de la carrera `direccion.amb`. Se arma sobre `mundo_022` de `tests/cargas_de_prueba.py:769`.

Prefijos e identificadores. Las historias son US-384 a US-398, los requisitos FR-354 a FR-383 y los criterios de éxito SC-178 a SC-186. Las decisiones de la carrera siguen desde D-131, las de Jefferson desde J-218 y las del líder desde AD-494. Las reglas nuevas viven en `specs/features/avisos/avisos.spec.md` y `specs/features/mensajes/mensajes.spec.md`, desde BR-AVISOS-01 y BR-MENSAJES-01. Las tareas empiezan en T961. La pantalla nueva es P15, las rutas nuevas son de la 34 a la 42 y las migraciones V1_25 y V1_26, con las consultas de control Q29 y Q30.

Siglas y términos. Las de las specs 001 a 027 valen aquí. Un aviso es una línea del panel. Un aviso de estado sale de lo que falta y no se guarda. Un recordatorio es el aviso que envía la coordinación del curso y sí se guarda. Una sección recordable es la que espera un paso de su docente que la coordinación ya puede ver (AD-496). La coordinación del curso es la cuenta COORDINADOR activa con la fila de la asignatura en `acceso.coordinacion_alcance`, la misma de `puede_analizar_curso()`. La coordinación de la carrera, que tiene el Director, no lo es. Una conversación es el hilo de un curso, un periodo y un docente.

Los escenarios viven en `specs/028-avisos-y-mensajes/aceptacion/`, en español (`# language: es`), un archivo por historia, con `@corte1` para la entrega 1 y `@corte2` para la entrega 2. La revisión contra las specs 007, 022, 025 y 026 está en `revision-historias.md`. El prototipo de pantallas lo hace UX/UI ABET aparte, y los textos y la disposición se concilian en T963.

## Entregas

| Entrega | Encargo | Historias | Qué deja funcionando |
| --- | --- | --- | --- |
| 1, avisos | ABET-17 | US-384 a US-391 | Campana, panel, recordatorio con su lectura y fecha límite por curso |
| 2, mensajes | ABET-18 | US-392 a US-398 | P15 «Mensajes», consulta periódica y mensajes sin leer en la campana |
| 3, correo | Sin encargo | Ninguna en esta spec | El recordatorio por correo, después de US-20 en Production, J-04 y D-47 |

La entrega 1 no depende de la 2. La entrega 2 usa la campana, el panel y la ruta 34 de la entrega 1.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| Base | V1_25 suma `abet.recordatorio`, `abet.recordatorio_destinatario` y `abet.fecha_limite_curso`. V1_26 suma `acceso.conversacion`, `acceso.mensaje` y `acceso.conversacion_lectura`. Permisos, Q29 y Q30 | Las tablas de carga, medición, declaración y acceso de hoy, y las vistas de los reportes |
| `app/permisos.py` | Una función nueva `parte_de_la_conversacion()` (AD-505) | `puede_subir()`, `puede_analizar_curso()`, `puede_ver_avance()` y las demás |
| Rutas del Back | De la 34 a la 42 | Las rutas 1 a 33, también la 17, que sigue sin nombres, correos ni recordatorios |
| Cabecera del Front | La campana con su contador y su panel | El conteo de «Mi siguiente paso» en el menú (FR-289 de la spec 025) |
| P13 «Mi siguiente paso» | Nada | Sus pasos, sus textos, su marca «Ahora» y su regla de no llevar fechas |
| P7 «Avance del registro» | Para la coordinación del curso, el recordatorio por sección o a todas, su lectura y la fecha límite | La vista de la coordinación de la carrera, las etapas, el conteo y los .zip |
| P15 «Mensajes» | Pantalla nueva de la entrega 2, con su entrada en el menú | P1 a P14 |
| Carga y declaración | Nada. La fecha límite solo recuerda | Todas sus reglas |
| Respaldo | `ACCESO_SIN_DATOS` suma las tres tablas de V1_26 | El resto del guion |

## Clarifications

### Session 2026-12-23

- Q: ¿El contador de la campana suma los pasos pendientes? → A: No en la propuesta. El menú ya dice cuántos documentos faltan (FR-289 de la spec 025), y una campana que sume pasos y recordatorios muestra otra cifra al lado, que cuenta dos veces la sección recordada. La campana cuenta solo novedades sin leer, y el panel sí lista los pasos. J-218 guarda la suma como alternativa.
- Q: ¿Quién calcula los avisos de estado? → A: El Front, con `cargarLaLlegada`, la función de P13. El Back no distingue los pasos 2 y 3 (AD-415 de la spec 025), así que una regla propia de la ruta 34 podría discrepar (AD-494).
- Q: ¿A qué secciones llega «Enviar recordatorio a todas»? → A: A las recordables, es decir sin carga, con la carga rechazada o con la declaración pendiente. Los cambios sin declarar no cuentan, porque la coordinación no recibe el borrador (BR-MEJORA-05 y FR-274 de la spec 025), y un envío que los revele es una filtración. Tampoco cuenta la descarga, porque `descargado` de la ruta 17 habla de la cuenta de la sesión y no del docente.
- Q: ¿Cuál es el límite de envíos? → A: Un recordatorio por sección y día de Lima, garantizado por un índice único y no solo por la API (J-219 y AD-497).
- Q: ¿Quién puede enviar y fijar la fecha? → A: Solo la coordinación del curso, con `puede_analizar_curso()`. La coordinación de la carrera ve P7 sin esos controles. Quién fija la fecha es D-132.
- Q: ¿Dónde se ve la fecha límite? → A: En el panel y en P7. P13 no la muestra, porque FR-282 y SC-158 de la spec 025 dejan esa pantalla sin fechas ni plazos.
- Q: ¿Cómo se nombra a cada parte del chat sin correos? → A: La coordinación ve el nombre del docente, que la ruta 28 ya le da, y si no hay nombre ve «Docente de la sección 903». El docente ve «Coordinación del curso 999001», sin nombre, porque ninguna pantalla se lo muestra hoy (J-224).
- Q: ¿Quién hereda la conversación? → A: La coordinación nueva del curso, porque el tema es el registro del curso. El docente nuevo no hereda la del anterior. La pantalla lo avisa antes de escribir (J-223).
- Q: ¿Por qué consulta periódica y no una conexión abierta? → A: Vercel admite hoy conexiones abiertas en sus funciones, pero repartir un mensaje entre dos instancias pide un canal común que el sistema no tiene. Con pocas conversaciones a la vez, una consulta cada 20 segundos cuesta poco y no suma infraestructura (AD-502 y «Costo» de `plan.md`).

## User Scenarios & Testing *(mandatory)*

## Entrega 1 · Avisos (ABET-17)

### US-384: La campana y su contador en la cabecera (Priority: P1)

Como cuenta con sesión, quiero ver en la cabecera cuántas novedades tengo, para enterarme sin buscar en cada pantalla.

**Why this priority**: Es la puerta de las dos entregas, y sin ella un recordatorio solo se ve si el profesor abre la pantalla correcta.

**Independent Test**: con 3 documentos pendientes y 1 recordatorio sin leer, la campana dice 1 y el menú sigue en 3. Con la ruta 34 en 500 o en 404 la pantalla se dibuja completa y sin número.

**Base**: ninguna. Lee la ruta 34.

**Pantalla**: la cabecera de toda pantalla con sesión. P1 y P11 no la llevan.

**Acceptance Scenarios** (`campana_en_la_cabecera.feature`): la campana está en cada pantalla con sesión; sin sesión no hay campana ni se pide la ruta 34; el contador cuenta los recordatorios sin leer y no repite el conteo del menú; sin novedades la campana no lleva número; una falla de la ruta 34 no tapa la pantalla ni inventa un cero; la ruta 34 se pide al llegar y al volver a la pestaña, y no por reloj; la cabecera con la campana no se desborda.

---

### US-385: El panel dice los mismos pasos que «Mi siguiente paso» (Priority: P1)

Como profesor, quiero abrir mis avisos desde cualquier pantalla y llegar con un botón a donde se resuelve cada uno, para no perder tiempo buscando.

**Why this priority**: El alcance pide que el panel y P13 nunca discrepen, y la única forma de asegurarlo es que los dos lean la misma función.

**Independent Test**: con el paso 1 de la 902 y el paso 3 de la 903, el panel y P13 traen los mismos documentos en el mismo orden. El R-18 en espera de otros profesores no sale.

**Base**: ninguna. Usa `cargarLaLlegada` (`src/servicios/pendientes.ts` del Front) sin una regla nueva.

**Pantalla**: el panel de la campana.

**Acceptance Scenarios** (`panel_con_los_pasos.feature`): el panel y «Mi siguiente paso» nombran los mismos documentos en el mismo orden; cada aviso lleva a la pantalla donde se resuelve; el aviso desaparece al resolverse; el panel no trae lo que le toca a otra persona; sin pendientes el panel lo dice; una falla al leer los pasos se dice y se puede reintentar; el panel cerrado no agrega fechas ni marcas a «Mi siguiente paso»; el panel se maneja con el teclado.

---

### US-386: La coordinación del curso envía un recordatorio (Priority: P1)

Como coordinación del curso, quiero recordar el registro a las secciones con pasos pendientes, para no escribir a cada profesor por fuera del sistema.

**Why this priority**: Es el pedido literal de Jefferson, y US-66 de la spec 007 lo deja esperando a D-47. Un recordatorio dentro del sistema no muestra ningún correo, así que no depende de esa decisión.

**Independent Test**: con la 901 declarada, la 902 sin carga y la 903 sin declarar, el envío a todas alcanza a la 902 y a la 903. Un segundo envío del mismo día responde 409, y el profesor, la carrera y otra coordinación reciben 403.

**Base**: `abet.recordatorio` y `abet.recordatorio_destinatario` nuevas (V1_25), `acceso.docente_seccion` (V1_09), `acceso.coordinacion_alcance` (V1_14) y la etapa de `abet_carga/avance.py`.

**Pantalla**: ninguna. La ruta 37, que usa P7.

**Acceptance Scenarios** (`enviar_recordatorio.feature`): el recordatorio de una sección llega a quien la dicta; el envío a todas alcanza solo a las secciones con pasos pendientes; una sección compartida llega a cada docente activo; quien envía no se recuerda a sí mismo; una sección que no espera al profesor no recibe recordatorio; los cambios sin declarar no se revelan a la coordinación; una sección recibe un recordatorio por día como máximo; al día siguiente se puede recordar otra vez; dos envíos a la vez dejan un solo recordatorio; solo la coordinación del curso envía recordatorios; una sección de otro curso rechaza el envío entero; un periodo que no es el vigente no recibe recordatorios.

---

### US-387: El profesor recibe el recordatorio y su lectura queda anotada (Priority: P1)

Como profesor, quiero ver en mis avisos que la coordinación me recordó un paso, para atenderlo primero.

**Why this priority**: Sin la entrega y la lectura, el envío de US-386 no llega a nadie.

**Independent Test**: profesor.902 ve su recordatorio, unido al aviso del mismo documento, y la campana baja al abrir el panel. Otra cuenta que intenta anotar esa lectura recibe 403.

**Base**: `abet.recordatorio_destinatario.leido_en`, la única columna que el rol de la aplicación actualiza en la entrega 1.

**Pantalla**: el panel de la campana.

**Acceptance Scenarios** (`recibir_recordatorio.feature`): la ruta 34 trae solo los recordatorios de la cuenta; el recordatorio se une al aviso del mismo documento; abrir el panel anota la lectura y baja el contador; una lectura que falla deja el recordatorio sin leer; leer dos veces conserva la primera hora; nadie anota la lectura de otra persona; el recordatorio se retira cuando la sección ya no lo necesita; quien deja la sección deja de recibir su recordatorio; sin sesión no se leen ni se anotan avisos.

---

### US-388: La coordinación recuerda desde «Avance del registro» y ve si se leyó (Priority: P1)

Como coordinación del curso, quiero enviar el recordatorio donde veo lo que falta y saber si se leyó, para decidir a quién llamar.

**Why this priority**: P7 ya dice qué falta en cada sección, y el alcance pide el envío uno por uno o a todas y la constancia de lectura.

**Independent Test**: P7 ofrece el botón en la 902 y la 903 y no en la 901, dice «Sin leer» o «Leído», y la cuenta de la carrera no ve ningún control.

**Base**: las dos tablas de US-386, solo lectura, por la ruta 36.

**Pantalla**: P7, «Avance del registro del curso».

**Acceptance Scenarios** (`recordar_desde_p7.feature`): P7 ofrece el recordatorio solo donde se puede enviar; enviar a todas pide confirmar cuántas secciones lo reciben; P7 dice si se leyó el último recordatorio; con el recordatorio de hoy el botón explica la espera; P7 no nombra a los docentes ni muestra correos; el estado de los recordatorios es solo de la coordinación del curso; la carrera ve P7 sin los controles del recordatorio.

---

### US-389: La coordinación del curso fija la fecha límite (Priority: P2)

Como coordinación del curso, quiero fijar hasta cuándo espero el registro de mi curso, para que cada profesor vea la misma fecha.

**Why this priority**: El recordatorio sirve sin fecha, así que la fecha es P2. Ninguna tabla de hoy guarda un plazo del registro.

**Independent Test**: la coordinación fija, cambia y quita la fecha, y la base conserva los tres cambios. Una fecha pasada recibe 422, y con la fecha vencida el profesor sube y declara igual que siempre.

**Base**: `abet.fecha_limite_curso` nueva (V1_25), de solo INSERT.

**Pantalla**: P7, en la tarjeta del curso.

**Acceptance Scenarios** (`fijar_fecha_limite.feature`): la coordinación fija, cambia y quita la fecha de su curso; una fecha que no sirve se rechaza sin guardar nada; hoy es el día de Lima y no el del servidor; solo la coordinación del curso fija su fecha; la fecha es de un curso y de un periodo; un periodo que no es el vigente no admite fecha; la fecha vencida no bloquea ninguna carga ni declaración.

---

### US-390: El aviso cambia de tono cuando la fecha se acerca y cuando vence (Priority: P2)

Como profesor, quiero que el aviso me diga cuánto falta para la fecha del curso, para ordenar mi semana.

**Why this priority**: Una fecha que nadie ve no recuerda nada.

**Independent Test**: con la fecha 2026-12-30, la ruta 34 da EN_PLAZO el 26, CERCA del 27 al 30 y VENCIDA el 31, siempre con el día de Lima. El estado se lee en el texto y no solo en el color.

**Base**: `abet.fecha_limite_curso`, solo lectura.

**Pantalla**: el panel de la campana. P13 no cambia, porque FR-282 de la spec 025 no admite fechas.

**Acceptance Scenarios** (`tono_por_fecha.feature`): la ruta 34 dice el estado de la fecha con el día de Lima; el aviso escribe la fecha según su estado; el tono no depende solo del color; sin pendientes no hay aviso de fecha; la fecha acompaña al R-17 y no al R-18; un curso sin fecha deja el aviso como estaba.

---

### US-391: Los avisos no llevan datos de personas (Priority: P1)

Como universidad, quiero que ningún aviso ni registro lleve datos de estudiantes ni correos, para cumplir las reglas de privacidad del sistema.

**Why this priority**: El repositorio, las respuestas y los registros ya cumplen esa regla, y cada tabla y ruta nueva la tiene que probar de nuevo.

**Independent Test**: las respuestas traen solo su lista cerrada de claves, las tablas de la entrega 1 no tienen texto libre y el rol `abet_app` recibe 42501 al borrar o reescribir.

**Base**: las tres tablas de V1_25, `db/plataforma/neon/crear_rol_app.sql` y la consulta de control Q29.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`privacidad_de_los_avisos.feature`): las respuestas de los avisos traen solo sus claves; la base no tiene dónde escribir un texto en el recordatorio; el rol de la aplicación no borra ni reescribe avisos; la consulta de control encuentra un destinatario ajeno; la línea del registro lleva solo identificadores y cuentas.

---

## Entrega 2 · Mensajes (ABET-18)

### US-392: Solo sus dos partes leen una conversación (Priority: P1)

Como profesor, quiero que lo que converso con la coordinación de mi curso lo leamos solo nosotros, para escribir con confianza.

**Why this priority**: El alcance limita la lectura a las dos partes, y un error aquí expone texto escrito por personas.

**Independent Test**: el profesor y la coordinación del curso leen los dos mensajes. Otro profesor, el Director y la coordinación de otro curso reciben el mismo 403 que una conversación que no existe.

**Base**: `acceso.conversacion` y `acceso.mensaje` nuevas (V1_26).

**Pantalla**: ninguna. Las rutas 39 y 40, que usa P15.

**Acceptance Scenarios** (`leer_la_conversacion.feature`): cada parte lee la conversación completa; nadie más lee la conversación; una conversación ajena y una que no existe responden lo mismo; el Director que dicta una sección lee solo su propia conversación; la coordinación que dicta en su curso no conversa consigo misma; la lista de la coordinación trae a cada docente de su curso una vez; la lista nombra al docente solo ante la coordinación y nunca con su correo.

---

### US-393: Enviar un mensaje de solo texto (Priority: P1)

Como coordinación o como profesor del curso, quiero escribir a la otra parte dentro del sistema, para resolver una duda del registro sin buscar su correo.

**Why this priority**: Es el pedido literal de Jefferson.

**Independent Test**: un texto de 1000 caracteres entra y uno de 1001 recibe 422. Un código inventado recibe 422 y no aparece ni en la respuesta ni en el registro, y un reintento con la misma clave no duplica el mensaje.

**Base**: `acceso.mensaje`, con los CHECK de largo y de códigos del mismo patrón de `app/rutas/mejora.py:82`.

**Pantalla**: ninguna. La ruta 41, que usa P15.

**Acceptance Scenarios** (`enviar_mensaje.feature`): el primer mensaje abre la conversación; el largo del mensaje tiene límites; un código o un correo rechaza el mensaje sin repetir el valor; un número que no es un código se acepta; la base rechaza un código aunque la API se salte la validación; un reintento no duplica el mensaje; nadie escribe en una conversación ajena; demasiados mensajes seguidos esperan; un mensaje enviado no se edita ni se borra.

---

### US-394: La pantalla «Mensajes» (Priority: P1)

Como coordinación o como profesor del curso, quiero ver mis conversaciones y escribir en una sola pantalla, para seguir el hilo de cada una.

**Why this priority**: Sin pantalla las rutas no sirven a nadie.

**Independent Test**: el profesor ve «Coordinación del curso 999001» y la coordinación ve a sus docentes. El aviso de privacidad sigue a la vista al escribir, y al cerrar la sesión no queda nada en el navegador.

**Base**: ninguna propia. Las rutas 39 a 42.

**Pantalla**: P15 «Mensajes», en `#/mensajes`.

**Acceptance Scenarios** (`pantalla_mensajes.feature`): cada cuenta ve sus conversaciones con el nombre que le corresponde; el aviso de privacidad está siempre a la vista junto al campo; un mensaje rechazado conserva el texto en el campo; el texto se muestra como texto; el navegador no guarda los mensajes; una cuenta sin conversaciones posibles no ve la entrada del menú; el recorrido completo del chat funciona en teléfono y en computadora.

---

### US-395: La conversación abierta se pone al día sola (Priority: P2)

Como parte de una conversación, quiero ver la respuesta sin recargar la pantalla, para conversar con fluidez.

**Why this priority**: El chat sirve también al recargar, así que es P2, y su costo pide un límite escrito.

**Independent Test**: en 60 segundos salen 3 consultas, ninguna con la pestaña oculta, y tras 10 minutos sin actividad la pantalla se pausa y lo dice.

**Base**: `acceso.mensaje`, con su orden de llegada.

**Pantalla**: P15.

**Acceptance Scenarios** (`consulta_periodica.feature`): con la conversación a la vista se consulta cada 20 segundos; la consulta se detiene cuando nadie mira; tras 10 minutos sin actividad la consulta se pausa y lo dice; una consulta lenta no se encima con la siguiente; una falla espacia las consultas y conserva lo leído; la consulta trae solo lo nuevo; dos mensajes a la vez no dejan un hueco.

---

### US-396: Los mensajes sin leer suman en la campana (Priority: P1)

Como parte de una conversación, quiero que la campana me avise de un mensaje nuevo, para no abrir «Mensajes» a cada rato.

**Why this priority**: Es la razón por la que el alcance junta las dos entregas en una sola spec.

**Independent Test**: dos conversaciones con mensajes nuevos suman 2, aunque una traiga dos mensajes, y el aviso no muestra el texto.

**Base**: `acceso.conversacion_lectura` nueva (V1_26).

**Pantalla**: el panel de la campana.

**Acceptance Scenarios** (`mensajes_sin_leer.feature`): la campana suma conversaciones y no mensajes; el mensaje propio no cuenta como sin leer; el aviso lleva a la conversación sin mostrar el mensaje; abrir la conversación la marca leída hasta el último mensaje visto; nadie marca leída una conversación ajena; la otra parte no ve si su mensaje se leyó.

---

### US-397: Qué pasa si cambia la coordinación o el docente (Priority: P1)

Como coordinación nueva de un curso, quiero encontrar lo que ya se conversó, para no pedir otra vez lo mismo.

**Why this priority**: El alcance pide decirlo, y la respuesta decide quién puede leer lo que otra persona escribió.

**Independent Test**: la coordinación nueva lee el hilo y la anterior recibe 403 en su siguiente petición. El docente que deja el curso recibe 403 y el que llega empieza con una conversación vacía.

**Base**: `acceso.coordinacion_alcance`, con `uq_coordinacion_alcance_curso` (V1_21), y `acceso.docente_seccion`, consultadas en cada petición.

**Pantalla**: P15.

**Acceptance Scenarios** (`cambio_de_personas.feature`): la coordinación nueva recibe las conversaciones del curso; la coordinación anterior pierde el acceso en su siguiente petición; el docente que deja el curso pierde el acceso y la coordinación conserva el hilo; no se escribe a quien ya no dicta el curso; el docente nuevo de la sección empieza con su conversación vacía; un curso sin coordinación activa no recibe mensajes; un periodo cerrado se lee y no se escribe; la pantalla avisa que la coordinación puede cambiar.

---

### US-398: Los mensajes quedan fuera de los respaldos, los reportes y los registros (Priority: P1)

Como universidad, quiero saber dónde quedan los mensajes, para decidir cuánto tiempo se conservan.

**Why this priority**: El plazo es de la carrera (D-131), y hasta que lo fije la spec tiene que decir qué copias existen.

**Independent Test**: los roles de reportes reciben 42501, el respaldo trae las tablas sin filas y ninguna línea del registro lleva el texto.

**Base**: las tres tablas de V1_26, `db/herramientas/respaldar_neon.sh:61` y la consulta de control Q30.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`conservacion_de_mensajes.feature`): los roles de los reportes no leen los mensajes; el respaldo lleva la tabla sin sus mensajes; ningún registro lleva el texto de un mensaje; mientras la carrera no fije un plazo no se borra ningún mensaje; la consulta de control encuentra un código en un mensaje.

---

### Edge Cases

- Una cuenta con una sección recordada en dos días distintos ve un solo aviso, con la fecha del último recordatorio. El anterior queda sin leer en la base, no cuenta en la campana y P7 muestra solo el último.
- Un profesor que publica su carga después de un recordatorio de SIN_CARGA sigue viendo el recordatorio mientras la sección espere la declaración, porque la sección sigue siendo recordable.
- Una sección que supera las filas de la plantilla es recordable mientras no esté declarada. Declarada, ya no espera al docente.
- La coordinación que dicta una sección de su curso ve sus propios pasos en el panel y no se envía recordatorios ni conversa consigo misma.
- El Director que dicta una sección recibe el recordatorio como docente y conversa solo del lado del profesor.
- Un docente con dos secciones del mismo curso tiene una sola conversación. Si deja una y conserva la otra, no pierde el acceso.
- La fecha límite de hoy sigue vigente hasta las 23:59 de Lima, y VENCIDA empieza al día siguiente.
- La fecha límite quitada y vuelta a poner deja tres filas, y la última manda.
- Un nombre o una nota escritos a mano no se detectan. El patrón ve 8 cifras seguidas y formas de correo, como en J-36, y el aviso fijo cubre el resto.
- Un número de 8 cifras que no es un código también se rechaza. Es el mismo límite de la declaración de mejora.
- Un Back anterior a la 028 responde 404 a la ruta 34, y el Front muestra la campana sin número y el panel solo con los pasos.
- Una conversación de un periodo anterior se lee por la ruta 40 con las filas de ese periodo. P15 muestra solo el periodo vigente en esta entrega.

## Requirements *(mandatory)*

### Functional Requirements · Entrega 1

Base y Back.

- **FR-354** V1_25 crea `abet.recordatorio`, `abet.recordatorio_destinatario` y `abet.fecha_limite_curso` con el esquema de `plan.md`. `abet_app` recibe SELECT, INSERT por columnas y UPDATE solo de `recordatorio_destinatario.leido_en`, sin DELETE ni TRUNCATE.
- **FR-355** `abet_carga/avisos.py` tiene una sola función que dice si una sección es recordable (AD-496), y la usan las rutas 34, 36 y 37.
- **FR-356** La ruta 34 `GET /api/avisos` responde, para la cuenta de la sesión y el periodo vigente, `fechas_limite`, `recordatorios` y `sin_leer`. Trae solo recordatorios propios de secciones todavía recordables que la cuenta sigue dictando, el último de cada sección.
- **FR-357** La ruta 35 `POST /api/avisos/lectura` anota la primera lectura de los recordatorios propios y responde 204. Un identificador ajeno o inexistente responde el mismo 403 y no anota ninguno.
- **FR-358** La ruta 36 `GET /api/recordatorios` da a la coordinación del curso, por sección, si es recordable, si ya se recordó hoy y el último recordatorio con cuántos destinatarios tiene y cuántos lo leyeron, más la fecha límite del curso. No trae nombres, correos ni identificadores de cuenta.
- **FR-359** La ruta 37 `POST /api/recordatorios` envía a una lista de secciones o a todas las del curso, y responde 201 con `enviados` y `omitidas`, cada omitida con SIN_PENDIENTE, RECIENTE o SIN_DESTINATARIO. Si no envía ninguno responde 409 con el motivo. Los destinatarios son los docentes activos de la sección, sin quien envía.
- **FR-360** El límite de J-219 vive en un índice único por sección y día de Lima, y dos envíos a la vez dejan uno solo.
- **FR-361** La ruta 38 `PUT /api/fecha-limite` fija, cambia o quita la fecha de un curso del periodo vigente, entre hoy y 180 días después en hora de Lima. Cada cambio es una fila nueva.
- **FR-362** Las rutas 36, 37 y 38 usan `puede_analizar_curso()`, y las que escriben lo comprueban otra vez dentro de la transacción.
- **FR-363** El estado de la fecha es EN_PLAZO, CERCA desde 3 días antes o VENCIDA desde el día siguiente, lo calcula el Back con el día de Lima y ninguna ruta de carga ni de declaración lo lee.
- **FR-364** Las rutas nuevas responden en el orden 401, 403, 422, 409 y 429, con `Cache-Control: no-store`, listas cerradas de claves y líneas de registro con `usuario_id` y cuentas, sin nombres, correos ni textos.
- **FR-365** Q29 devuelve las filas que rompen una regla de V1_25 y da 0 en la base de pruebas.

Front.

- **FR-366** La cabecera de toda pantalla con sesión lleva la campana, con `sin_leer` de la ruta 34 y su nombre accesible. Con 0 o con una falla no lleva número.
- **FR-367** El Front pide la ruta 34 al iniciar la sesión, al volver a ver la pestaña y al abrir el panel. No hay consulta por reloj en la entrega 1.
- **FR-368** El panel lista los documentos de `cargarLaLlegada` en su orden, con los recordados primero y sin repetirlos. Cada aviso dice qué falta y de qué sección o curso es, y lleva un botón secundario a la pantalla donde se resuelve.
- **FR-369** El panel escribe la fecha límite solo en los avisos del R-17, con un texto por estado. Sus botones no cuentan para la regla de las cuatro palabras de FR-284 de la spec 025, porque repiten a propósito los de P13 y cada uno lleva su documento en el nombre accesible.
- **FR-370** El panel anota la lectura de los recordatorios que dibuja, sin vaciar la memoria de las otras pantallas (`invalida: false` de `src/servicios/api.ts`).
- **FR-371** P7 de la coordinación del curso muestra el envío por sección y a todas, con su confirmación, el estado de lectura y el control de la fecha límite. La vista de la carrera no pide la ruta 36.

### Functional Requirements · Entrega 2

Base y Back.

- **FR-372** V1_26 crea `acceso.conversacion`, `acceso.mensaje` y `acceso.conversacion_lectura` con el esquema de `plan.md`. `abet_app` recibe SELECT, INSERT por columnas y UPDATE solo de `conversacion_lectura.hasta_mensaje_id`, sin DELETE ni TRUNCATE.
- **FR-373** `parte_de_la_conversacion()` dice si la cuenta es el profesor, la coordinación o ninguna de las dos en una conversación, con las filas de hoy, en cada petición. Las rutas 40 a 42 la usan, y las que escriben la repiten dentro de la transacción.
- **FR-374** La ruta 39 `GET /api/conversaciones` lista las conversaciones posibles de la cuenta en el periodo, con mensajes o sin ellos, sus secciones, los mensajes sin leer y si puede escribir. El nombre del docente va solo a la coordinación, y es `null` si no existe.
- **FR-375** La ruta 40 `GET /api/conversaciones/mensajes` da los mensajes en orden, desde uno dado o los últimos 50, con el lado de cada uno y sin decir si la otra parte leyó.
- **FR-376** La ruta 41 `POST /api/conversaciones/mensajes` guarda un texto de 1 a 1000 caracteres, normalizado como en la declaración de mejora, con una clave de envío que hace seguro el reintento.
- **FR-377** Un texto con un código o un correo recibe 422 sin repetir el valor, y un CHECK con el mismo patrón lo rechaza en la base. Ni la respuesta ni el registro llevan el texto, tampoco en un 500.
- **FR-378** La ruta 41 responde 409 en un periodo que no es el vigente, sin coordinación activa o con un docente que ya no dicta el curso, y 429 desde el mensaje 11 de una cuenta en un minuto.
- **FR-379** La ruta 42 `POST /api/conversaciones/lectura` anota hasta qué mensaje leyó la cuenta, sin retroceder. La ruta 34 suma `mensajes`, con las conversaciones sin leer, y cada una cuenta 1 en `sin_leer`.
- **FR-380** Los roles `abet_lectura` y `powerbi_lectura` no leen las tablas de V1_26, el respaldo lleva sus definiciones sin filas y Q30 da 0 en la base de pruebas.

Front.

- **FR-381** P15 «Mensajes» muestra la lista, la conversación, el campo con su límite y el aviso de privacidad siempre a la vista. Los textos se dibujan como texto, sin HTML ni enlaces, y viven solo en la memoria de la pantalla.
- **FR-382** Con la conversación abierta y la pestaña visible, P15 consulta la ruta 40 cada 20 segundos, una a la vez. Se pausa a los 10 minutos sin actividad y dobla la espera ante una falla, hasta 2 minutos.
- **FR-383** El menú trae «Mensajes» solo si la cuenta dicta o coordina un curso en el periodo vigente.

## Success Criteria *(mandatory)*

- **SC-178** Cada escenario de los 15 `.feature` tiene su prueba en pytest-bdd, en Vitest o en Playwright, y pasa antes de publicar su entrega.
- **SC-179** Cada ruta de la 34 a la 42 tiene una prueba de 401 y una de 403 que comprueba que la base no cambió.
- **SC-180** Con el mismo mundo inventado, el panel y P13 dan los mismos documentos en el mismo orden en todos los casos de `tests/spec025` del Front.
- **SC-181** Ninguna respuesta de las rutas 34 a 42 trae un correo ni un código de estudiante, y ninguna línea del registro trae el texto de un mensaje.
- **SC-182** P13 conserva SC-158 de la spec 025 con la campana en la cabecera, a 375 y a 1100 px.
- **SC-183** Q29 y Q30 dan 0 filas en la base de pruebas y una fila con cada siembra a propósito.
- **SC-184** Una conversación abierta hace como máximo 180 consultas por hora, y ninguna con la pestaña oculta.
- **SC-185** Las suites del Back y del Front pasan con las cifras de partida de `develop` más las pruebas nuevas.
- **SC-186** La entrega 2 no se publica en Production sin la respuesta de la carrera a D-131 o la autorización escrita de Jefferson para publicar con el valor provisional.

## Decisiones abiertas

De la carrera (D) y de Jefferson (J). Mientras no se decidan, el sistema aplica el valor provisional. Todos los valores J- son propuestas que vale confirmar o cambiar al aprobar la spec.

| ID | Decisión | Valor provisional o propuesto | Quién decide |
| --- | --- | --- | --- |
| D-131 | Cuánto tiempo se conservan los mensajes | No se borra ninguno, no existe tarea de borrado y el respaldo los deja fuera. Un plazo pide después una historia propia | La carrera |
| D-132 | Quién fija la fecha límite, cada coordinación de curso o la carrera una para todos | Cada coordinación de curso la suya | La carrera |
| J-218 | Qué cuenta la campana | Solo novedades sin leer (recordatorios y conversaciones). La alternativa del alcance suma además los pasos pendientes y repite el número del menú | Jefferson |
| J-219 | Límite de envíos repetidos | Uno por sección y día de Lima | Jefferson |
| J-220 | Desde cuándo la fecha está cerca | 3 días antes | Jefferson |
| J-221 | Largo máximo de un mensaje | 1000 caracteres | Jefferson |
| J-222 | Ritmo de la consulta periódica | 20 segundos, con pausa a los 10 minutos sin actividad | Jefferson |
| J-223 | Quién hereda la conversación al cambiar las personas | La coordinación nueva sí y el docente nuevo no | Jefferson |
| J-224 | El nombre del docente en «Mensajes» | Se muestra a la coordinación de su curso, con un cambio fechado de BR-RESULTADOS-18. Si no se aprueba, se usa siempre la sección | Jefferson |
| J-225 | Tope de mensajes seguidos | 10 por minuto y cuenta | Jefferson |
| J-226 | Si el recordatorio admite una nota escrita | No. Lleva un texto fijo, y así la entrega 1 no guarda texto libre | Jefferson |
| J-227 | Si el docente sabe que su lectura se registra | Sí. El panel dice «La coordinación del curso ve si abrió este recordatorio.» En el chat ninguna parte ve la lectura de la otra | Jefferson |

D-47 (si la coordinación ve los correos de los profesores) sigue abierta y esta spec no la necesita.

## Decisiones del líder

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-494 | Los avisos de estado los calcula el Front con `cargarLaLlegada`, y la ruta 34 trae solo lo que se guarda | Dos cálculos de la misma regla terminan por discrepar, y el Back no distingue los pasos 2 y 3 (AD-415) |
| AD-495 | Una sola ruta 34 para la campana, sin consulta por reloj | El recordatorio no es urgente al segundo, y una consulta por cada pestaña abierta mantiene despierta la base |
| AD-496 | Recordable es la etapa SIN_CARGA o CON_RECHAZO, o una carga publicada sin declaración. SIN_PLAN y SIN_PROFESOR no lo son | Es lo que la coordinación ya ve en P7. Las otras dos no dependen del docente |
| AD-497 | Los destinatarios se guardan al enviar, y el día de Lima es una columna con índice único por sección | La lectura es de una persona, y el índice resuelve dos envíos a la vez sin bloqueos |
| AD-498 | La fecha límite es de solo INSERT y su estado lo calcula el Back | Queda quién la cambió y cuándo, y el reloj del navegador no decide un vencimiento |
| AD-499 | Los mensajes viven en el esquema `acceso` | `abet` va entero al respaldo y sus columnas las revisa Q04. En `acceso` ya existe una lista de tablas que el respaldo lleva sin datos |
| AD-500 | La coordinación nombra la conversación con `profesor`, el identificador de la cuenta, que solo ella recibe en la ruta 39. El docente no manda ni recibe ninguno | Una conversación sin mensajes todavía no existe en la base, y una sección compartida no distingue a sus docentes. El número no da ningún permiso por sí solo |
| AD-501 | Cada envío toma `pg_advisory_xact_lock` sobre su conversación antes de insertar | Los identificadores se reparten antes de confirmar, y sin ese orden una consulta con `desde` puede saltarse un mensaje. `SELECT … FOR UPDATE` pide un permiso de UPDATE que el rol no debe tener |
| AD-502 | Consulta periódica en lugar de una conexión abierta | Una conexión abierta pide un canal común entre instancias. Se revisa si el uso real pasa de lo estimado en `plan.md` |
| AD-503 | Marcar leído no sube la época de la memoria del Front | Vaciarla en cada apertura del panel deshace la precarga de la spec 019 |
| AD-504 | Dos migraciones y dos publicaciones, en el orden base, Back y Front | La entrega 1 sirve sola, y D-131 no la detiene |
| AD-505 | `parte_de_la_conversacion()` es una función propia de `app/permisos.py` | `puede_subir()` y `puede_ver_avance()` dejan pasar a la coordinación de la carrera, que aquí no es parte |
| AD-506 | Ninguna ruta edita ni borra recordatorios ni mensajes, y el rol no tiene DELETE | El alcance lo pide para los mensajes, y la falta del permiso lo garantiza aunque falle el código |

## Decisiones que esta spec cierra o enmienda

- **US-66 de la spec 007** («a quién recordar») queda atendida dentro del sistema por US-386 a US-388, sin mostrar correos. Su versión con correos sigue esperando a D-47.
- **BR-RESULTADOS-18** recibe un cambio fechado en la entrega 2 (T981), con la ruta 39 como excepción que da el nombre del docente a la coordinación de su curso (J-224).
- **BR-AVANCE-04 y BR-AVANCE-05** no cambian. El recordatorio llega por la ruta 36, y la 17 conserva su lista cerrada.
- **FR-282, FR-284 y FR-289 de la spec 025** no cambian en P13 ni en el menú. FR-369 escribe la excepción del panel.

## Fuera de alcance

- El correo, las notificaciones del navegador y los mensajes de texto al teléfono.
- Grupos, chat entre profesores, adjuntos, imágenes, enlaces activos, edición, borrado, búsqueda y reacciones.
- Un aviso de la fecha límite que bloquee, cierre o marque una carga o una declaración.
- Recordatorios automáticos por calendario, y recordatorios sobre el R-18 o sobre los trabajos de los alumnos.
- La lectura de conversaciones por el Director o por quien administra el sistema desde una pantalla.
- El borrado por antigüedad, que espera a D-131.
