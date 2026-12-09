# Historias candidatas y plan previo a la auditoría de la activación de la cuenta por enlace personal

**Fecha**: 2026-12-09
**Spec**: `spec.md` de esta carpeta, que nace de la auditoría de esta revisión
**Estado**: fase 2, auditoría cerrada con tres lentes, el crítico de arquitectura y la lente de la carga en nombre del profesor. Las candidatas y el plan previo de la fase 1 quedan como estaban
**Entrada**: 27 historias candidatas (C-109 a C-115, C-119 a C-125, C-129 a C-135 y C-139 a C-144) escritas desde cuatro ángulos, que son el profesor que activa, el administrador técnico que genera los enlaces, la seguridad de la base y de la API, y la coordinación, más 2 de un quinto ángulo (C-160 y C-161, la carga en nombre del profesor). Las lentes añaden las candidatas C-145 a C-159
**Salida**: 18 historias, US-157 a US-174 (15 en P1 y 3 en P2), las decisiones resueltas en «Decisiones resueltas por la auditoría» y las diferidas de la épica de la coordinación
**Fuentes**: el pedido de Jefferson del 2026-12-09, el código y las specs de `develop` en la versión 0.6.0 (`app/sesion.py`, `app/rutas/sesion.py`, `app/main.py`, `specs/features/acceso/acceso.spec.md`, `db/migration/V1_09__crear_acceso.sql`, `db/plataforma/neon/crear_rol_app.sql`, `db/herramientas/asignar_claves.py` y `.sql`, `db/pruebas/pruebas.sql`, `db/pruebas/probar_rol_app.sql`, `db/plataforma/neon/controles_neon.sql`) y, en el Front, `src/App.tsx`, `src/pantallas/Ingreso.tsx`, `src/servicios/api.ts` y `vercel.json`

Privacidad de este archivo. Ningún correo ni nombre de persona real entra a git. Los correos de los ejemplos son `example.invalid` (`docente410`, `docente411` y `coordinacion`) y `ejemplo.test` para el papel de una persona real. Las cuentas reales de Production solo aparecen como conteo, 5 cuentas activas (4 con rol PROFESOR y 1 con rol COORDINADOR) que hoy tienen una contraseña asignada por Jefferson. Los enlaces y los tokens reales viven fuera de git, en archivos con permisos cerrados.

## Input (pedido literal de Jefferson, 2026-12-09)

> quiero que cada profesor active su cuenta y escriba su propia contraseña desde un enlace personal que yo le paso. Hoy yo les asigno la contraseña con `herramientas_neon/asignar_claves.py`, y eso tiene que cambiar.
>
> La auditoría debe resolver estos puntos, que todavía no están decididos:
> - quién genera los enlaces (yo, desde una herramienta, o la coordinación, desde la app);
> - cuánto dura un enlace y que sirva una sola vez;
> - que en la base quede solo un hash del token;
> - qué pasa con un profesor que ya tiene contraseña;
> - cómo se reenvía un enlace vencido.
>
> El sistema no envía correos. Deja los enlaces y un texto de mensaje por profesor en archivos fuera de git, y los envío yo.

## Objetivo del sprint

Cada profesor autorizado entra a ABET por primera vez con un enlace personal de un solo uso, que Jefferson le envía por correo, y en esa pantalla escribe su propia contraseña. Quien ya tiene una contraseña asignada la reemplaza con el mismo enlace, y sus sesiones abiertas se cierran. Jefferson deja de conocer y de escribir las contraseñas de las personas reales. La base guarda solo el hash del token y el hash de la contraseña, y el sistema sigue sin enviar correos.

## Numeración calculada

Se calcula con `grep` en `specs/`, `docs/` y `MEMORIA.md` de `develop` del Back y del Front al 2026-12-09, y en la rama de la spec 011 (PR #89 del Back y #69 del Front), que ya reserva identificadores.

| Serie | Último en `develop` | Primero libre para la 018 | Nota |
| --- | --- | --- | --- |
| Candidatas `C-` | C-108 (spec 017) | C-109 | Los cuatro ángulos usan C-109 a C-144, las lentes C-145 a C-159 (sin uso C-148 y C-149) y la lente de la carga C-160 y C-161 |
| Historias `US-` | US-156 (spec 017) | US-157 | US-157 a US-174 después de la auditoría |
| Decisiones del cliente `D-` | D-82 (spec 017) | D-83 | D-83 a D-87 |
| Decisiones técnicas `J-` | J-120 (spec 017) | J-121 | J-121 a J-125 |
| Decisiones de arquitectura `AD-` | AD-203 (spec 017) | AD-204 | AD-204 a AD-235 |
| Reglas `BR-ACCESO-` | BR-ACCESO-20 | BR-ACCESO-21 | BR-ACCESO-21 a BR-ACCESO-26, con cambios fechados de BR-ACCESO-10, BR-ACCESO-16 y BR-ACCESO-19 en `specs/features/acceso/acceso.spec.md` |
| Requisitos `FR-` y criterios `SC-` | FR-061 y SC-034 (spec 017) | FR-062 y SC-035 | También las tareas `T001` desde cero en la carpeta de la 018 |
| Épica | EP-17 | EP-18 | |
| Rutas | 22 (`GET /api/resumen-curso/r18.xlsx`) | 26 y 27 | La spec 011 (PR #89 del Back y #69 del Front) reserva las rutas 23 a 25, la sección 17 del contrato, P9 y P10, y J-114 |
| Sección del contrato (`docs/03-api/contrato.md` del Front) | 20 (spec 017) | 21 | |
| Migración | V1_17 | V1_18 | |
| Consulta de control | Q23 | Q24 y Q25 | `db/pruebas/pruebas.sql` y `db/plataforma/neon/controles_neon.sql` |
| ADR del Front | ADR-013 | ADR-014 | |
| Pantalla del Front | P8 en `develop` (P9 y P10 son de la 011) | P11 «Activar cuenta» | |

## Método previsto

Cuatro redactores Sonnet escribieron las candidatas desde un ángulo cada uno, y un quinto escribió las dos de la carga en nombre del profesor. Un plan previo del líder propone AD-204 a AD-219. Tres lentes Sonnet (necesidad, tamaño y verificabilidad) y un crítico de arquitectura Opus auditan las candidatas y el plan, y una lente Sonnet audita la carga en nombre del profesor. El líder sintetiza en `sintesis.md`, fuente única de esta spec, y un redactor Sonnet escribe los documentos. Cuando dos auditorías chocan manda la síntesis, que anota la razón.

Las candidatas siguen como las escribió cada redactor, reducidas a su encabezado, su traza, su base, su pantalla y los títulos de sus escenarios, porque el Gherkin final de cada historia vive en `aceptacion/`. Los nombres que las candidatas usan y que la síntesis descarta (`vence_en`, `/api/activaciones`, `--tambien-con-clave`, `ENLACES_DOMINIO` y `--produccion`) figuran en «Nombres descartados».

## Candidatas desde el profesor que activa

### C-109. Abrir el enlace personal y ver la pantalla «Activar cuenta»

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor autorizado, quiero abrir mi enlace personal y ver para qué cuenta es antes de escribir nada, para saber que activo mi propia cuenta.

**Traza.** Input, «cada profesor active su cuenta … desde un enlace personal que yo le paso». Contexto, sección 5, «La pantalla» (si consulta el enlace antes de mostrar el formulario, si muestra el correo) y «Dónde viaja el token». Depende de la decisión abierta sobre mostrar el correo completo, enmascarado o no mostrarlo. Esta historia propone mostrarlo completo porque lo ve solo quien tiene el enlace.

**Base.** tabla de enlaces `acceso.enlace_activacion` (nuevo, requiere migración) con hash del token, `usuario_id`, `creado_en`, `expira_en`, `usado_en`. Lectura de `acceso.usuario_autorizado.correo` y `activo`. La ruta 26 no escribe nada, así que no amplía los privilegios de `abet_app` más allá de leer la tabla nueva (regla 5, la auditoría lo declara en `crear_rol_app.sql`).

**Pantalla.** pantalla nueva «Activar cuenta» (numeración de P la fija la auditoría), alcanzable sin sesión. `App.tsx` debe resolver `#/activar/<token>` antes de mostrar `<Ingreso>` y aun con la cookie `abet_hay_sesion` puesta.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Un enlace vigente muestra el correo de su dueño
- El token sale de la dirección tras leerse
- Un profesor con sesión abierta ve igual la pantalla del enlace
- Accesibilidad al abrir

### C-110. Activar la cuenta escribiendo la contraseña propia y entrar

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor autorizado, quiero escribir mi propia contraseña y repetirla para dejar mi cuenta activa y entrar a mis secciones sin que nadie más la conozca.

**Traza.** Input, «escriba su propia contraseña» y «Jefferson deja de conocer y de escribir las contraseñas de las personas reales» (objetivo propuesto). Regla 4, solo hashes. Regla 5, privilegio mínimo de `abet_app`. Decisión abierta «Cómo escribe la app la contraseña» (permisos por columna o función `SECURITY DEFINER`). Decisión abierta sobre si al terminar se abre la sesión o se vuelve a P1. Esta historia propone abrir la sesión, por una razón simple (el profesor ya demostró tener el enlace y escribió su contraseña) y porque evita un segundo tecleo. Si la auditoría elige volver a P1, cambia solo el último bloque del primer escenario.

**Base.** `acceso.credencial(usuario_id, hash_clave, actualizado_en)` con `ck_credencial_hash` (Argon2id PHC) escrita por una vía de privilegio mínimo (nuevo, requiere migración). `acceso.enlace_activacion.usado_en` se marca en la misma transacción que la credencial. `acceso.sesion` recibe una fila con el SHA-256 del token de cookie, como hoy. Consulta de control Q24 (propuesta) «enlace usado sin credencial» devuelve 0 filas.

**Pantalla.** pantalla nueva «Activar cuenta». Al terminar va a `pantallaDeLlegada(usuario)`, que es P2 para PROFESOR.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Activación correcta abre la sesión del profesor
- La contraseña no queda en claro en ningún lugar
- Las dos contraseñas deben coincidir antes de enviar
- Doble envío con el mismo enlace
- El rol de la aplicación sigue sin escribir credenciales directamente

### C-111. Reglas de la contraseña nueva y su rechazo sin gastar el enlace

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor autorizado, quiero saber qué reglas cumple una contraseña y corregirla sin perder mi enlace para no tener que pedir otro por un error de tecleo.

**Traza.** Decisión abierta «reglas de contraseña (largo mínimo y máximo)». El login ya admite hasta 1024 caracteres (`IngresoEntrada`), así que la regla propuesta es un máximo de 1024 y un mínimo de 12 (propuesta). Un enlace de un solo uso no se consume con un rechazo de reglas.

**Base.** validación en la ruta 27 antes de tocar `acceso.credencial` y `acceso.enlace_activacion`. Sin tabla nueva más allá de la de C-109. Si el mínimo se valida con Pydantic (`Field(min_length=12)`), FastAPI responde 422 por defecto, así que la auditoría decide si el contrato usa 400 con el `{detail}` en español mediante el ayudante `error()` de `app/configuracion.py` (esta historia propone 400).

**Pantalla.** pantalla nueva «Activar cuenta». Debajo del campo, texto fijo «Use entre 12 y 1024 caracteres. No use su correo.» (propuesta). Cada error en un `Mensaje` con `role="alert"`.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Una contraseña que no cumple se rechaza y el enlace sigue vigente
- Contraseña de 1025 caracteres
- Contraseña de 12 y de 1024 caracteres
- Tras el rechazo la pantalla conserva el correo mostrado y vacía los campos

### C-112. Enlace vencido, ya usado o inválido, con su texto y su salida

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor autorizado, quiero que un enlace que ya no sirve me diga por qué y qué hacer, para no quedarme frente a una pantalla vacía.

**Traza.** Input, «cuánto dura un enlace y que sirva una sola vez» y «cómo se reenvía un enlace vencido». Depende de las decisiones abiertas sobre vigencia (esta historia usa 7 días, propuesta), sobre quién reenvía (los textos nombran a la coordinación, y si la auditoría elige que reenvíe Jefferson el texto cambia a «escriba a la persona que le envió el enlace») y sobre si distinguir vencido de usado (propuesta, se distingue porque solo lo ve quien tiene el token). Un token desconocido y uno malformado dan el mismo texto, para no revelar qué tokens existieron.

**Base.** `acceso.enlace_activacion.expira_en` y `usado_en` (nuevo). La comparación usa `expira_en > now()`. Consulta de control Q25 o Q24 (propuesta) «enlace vigente de una cuenta dada de baja».

**Pantalla.** pantalla nueva «Activar cuenta» en su estado de error, sin formulario, con un enlace «Ir al ingreso» que lleva a `#/ingreso` de P1.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- La consulta y la activación rechazan el enlace según su estado
- La activación con un enlace vencido no cambia nada
- Enlace de una cuenta dada de baja
- Reenvío con un enlace nuevo anula el anterior
- Accesibilidad del estado de error

### C-113. El profesor que ya tiene contraseña y recibe un enlace

Rol Profesor · Prioridad P2 · Fase sprint (si la auditoría decide que el enlace reemplaza contraseñas) o después

**Historia.** Como profesor que ya entra con una contraseña asignada, quiero que mi enlace me deje escribir una propia, para dejar de depender de la que me dio Jefferson.

**Traza.** Input, «qué pasa con un profesor que ya tiene contraseña». Contexto, sección 5, «Profesor que ya tiene contraseña». Decisión abierta, con tres salidas (el enlace reemplaza y cierra sesiones, el enlace se niega, la herramienta lo salta sin bandera). Esta historia propone la primera, porque es la única que permite sacar de circulación las contraseñas que Jefferson ya conoce, y exige que la herramienta de generación pida una bandera explícita para crear el enlace de una cuenta con credencial. Si la auditoría elige la segunda salida, el primer escenario se vuelve el 410 o el 409 del segundo.

**Base.** `acceso.credencial` se actualiza (`hash_clave`, `actualizado_en`) en lugar de insertarse. Las filas de `acceso.sesion` vigentes del usuario se vencen con `expira_en = least(expira_en, clock_timestamp())`, como el cierre de sesión. Control Q24 (propuesta) «cuentas con credencial y enlace pendiente sin bandera de restablecimiento». Sin esta historia no hay camino para el olvido de contraseña.

**Pantalla.** la misma pantalla «Activar cuenta». El título no cambia y el correo se muestra igual (la pantalla no revela si ya había contraseña).

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- El enlace reemplaza la contraseña y cierra las sesiones anteriores
- La contraseña vieja deja de servir
- Un enlace no puede activar la cuenta de otro profesor

### C-114. Ingresar después con la contraseña propia y equivocarse sin romper los límites

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor con la cuenta activada, quiero ingresar desde P1 con mi contraseña y recibir el mismo trato de siempre si me equivoco, para que activar la cuenta no cambie cómo funciona el ingreso.

**Traza.** Regla 6, «El 401 único del ingreso (BR-ACCESO-04) y el límite de intentos (BR-ACCESO-05) no cambian». Input, «cuando el profesor se equivoca de contraseña después». Un enlace usado no sirve para ingresar.

**Base.** `acceso.intento_fallido` con `hash_cuenta` (HMAC con SESION_SECRETO) como hoy. El conteo de fallos se reinicia tras `acceso.sesion.creada_en`, y la sesión que abre la activación cuenta como ingreso correcto (propuesta, la auditoría lo confirma).

**Pantalla.** P1 Ingreso, sin cambios en el formulario.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- El profesor ingresa con su contraseña propia
- La contraseña equivocada da el 401 único
- Cinco fallos dan el 429
- Los fallos de la activación no cuentan como fallos de ingreso
- Un token usado no entra por el ingreso

### C-115. P1 orienta a quien no tiene contraseña sin revelar cuentas

Rol Profesor · Prioridad P2 · Fase sprint

**Historia.** Como profesor que todavía no activó su cuenta, quiero que el ingreso me diga cómo conseguir o usar mi enlace, para no quedarme sin entrada.

**Traza.** Contexto, sección 3, P1 con el texto fijo «Si no tiene contraseña o la olvidó, escriba a la coordinación de su carrera.» Contexto, sección 5, «qué dice P1 a quien no tiene contraseña». La API sigue sin distinguir una cuenta sin contraseña de una desconocida (BR-ACCESO-04), así que la orientación vive en un texto fijo de la pantalla, nunca en la respuesta. Depende de quién reenvía los enlaces. El texto nombra a la coordinación, y si lo hace Jefferson o la herramienta cambia la frase final.

**Base.** sin tabla ni consulta nuevas. `_CREDENCIAL` de `app/sesion.py` sigue tratando una cuenta sin credencial como fallo con hash de relleno.

**Pantalla.** P1 Ingreso, el párrafo bajo el formulario.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- P1 menciona el enlace de activación
- Una cuenta sin contraseña no se distingue de una desconocida
- Accesibilidad de P1 a 375 px

## Candidatas desde el administrador técnico que genera los enlaces

### C-119. Generar enlaces de activación de una lista de correos

Rol Administrador técnico (Jefferson). · Prioridad P1. · Fase Sprint de la spec 018.

**Historia.** Como administrador técnico, quiero generar un enlace personal de un solo uso para cada correo de una lista, con el token creado en la Mac y solo su hash enviado al Windows y a Neon, para que cada profesor escriba su propia contraseña sin que yo la conozca.

**Traza.** Input «quiero que cada profesor active su cuenta y escriba su propia contraseña desde un enlace personal que yo le paso» y «que en la base quede solo un hash del token». Reglas 2 y 4 del contexto (Neon solo desde el Windows y solo hashes). Depende de las decisiones abiertas «Quién genera los enlaces» (opción a), «Solo el hash del token» (SHA-256 propuesto porque la herramienta no conoce `SESION_SECRETO`) y «Vigencia y un solo uso».

**Base.** `acceso.enlace_activacion` (nuevo, requiere migración). Restricciones propuestas `ck_enlace_activacion_token` (hex de 64), `uq_enlace_activacion_token`, `fk_enlace_activacion_usuario` y `ck_enlace_activacion_vigencia` (`vence_en` mayor que `creado_en` y a lo más 30 días después). Lee `acceso.usuario_autorizado` (`correo`, `activo`). Escribe solo el dueño de la base, desde `db/herramientas/generar_enlaces.sql` (nuevo). `abet_app` no recibe privilegios sobre esta tabla en esta historia.

**Pantalla.** Herramienta de terminal, sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Cada correo recibe un enlace y la base guarda solo el hash
- El token se crea en la Mac y al Windows viaja solo su hash
- Un solo uso queda marcado cuando el profesor activa
- Un hash que no es hexadecimal de 64 se rechaza

### C-120. Corrida en seco y selección de cuentas por lista, archivo de programación o periodo

Rol Administrador técnico (Jefferson). · Prioridad P1 la corrida en seco y la lista, P2 el periodo. · Fase La corrida en seco y la lista en el sprint. «Todas las cuentas activas sin contraseña de un periodo» puede pasar a después.

**Historia.** Como administrador técnico, quiero ver en seco cuántas cuentas recibirían enlace y cuántas se saltarían, y poder elegirlas por lista de correos, por un archivo de programación fuera de git o por todas las cuentas activas sin contraseña de un periodo, para revisar el lote antes de que la base cambie.

**Traza.** Patrón de `baja_coordinacion_de_prueba.py` («corre en seco por omisión») y `cargar_programacion.py` (archivo de programación, BR-ACCESO-11). Regla 3 (archivos reales fuera de git). El Input no pide el periodo, es una propuesta de este ángulo que depende de si la auditoría quiere el arranque de Production «una cuenta por correo» o «todas de una vez» (decisión abierta «Migración en Neon», cuántas cuentas reales reciben enlace).

**Base.** Lee `acceso.usuario_autorizado`, `acceso.credencial`, `acceso.docente_seccion` (para el periodo, por la sección y su periodo) y `acceso.enlace_activacion` (nuevo). Sin escritura en seco. El nombre exacto de la columna de periodo se fija al leer `V1_09` y `abet.periodo`, y no se inventa aquí.

**Pantalla.** Herramienta de terminal, sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Sin --aplicar la herramienta no escribe nada
- El archivo de programación fuera de git aporta los correos
- Todas las cuentas activas sin contraseña de un periodo
- Pedir a la vez lista y periodo es un argumento inválido
- Un correo repetido o mal formado se rechaza antes de conectarse

### C-121. Archivos de salida fuera de git con el enlace y el mensaje de cada profesor

Rol Administrador técnico (Jefferson). · Prioridad P1. · Fase Sprint de la spec 018.

**Historia.** Como administrador técnico, quiero que la herramienta deje por profesor un archivo con su enlace, su correo, el asunto y el cuerpo del mensaje y la fecha de vencimiento en hora de Lima, fuera de git y con permisos 600, para copiar y enviar cada correo a mano sin que el sistema envíe nada.

**Traza.** Input «El sistema no envía correos. Deja los enlaces y un texto de mensaje por profesor en archivos fuera de git, y los envío yo.» Reglas 1, 3 y 4 del contexto (la salida con enlaces es la única excepción a «ningún token en claro»). Depende de las decisiones abiertas «Archivos de salida para Jefferson» (aquí un archivo por profesor más un índice `indice.csv` sin enlaces) y «Vigencia y un solo uso». El texto del mensaje que se propone pide revisión del cliente.

**Base.** Sin tablas nuevas. Lee `vence_en` y `nombre` devueltos por la base tras el INSERT de `acceso.enlace_activacion` (nuevo), de modo que el vencimiento del archivo es el de la base y no el reloj de la Mac.

**Pantalla.** Herramienta de terminal, sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Un archivo por profesor con permisos 600 en una carpeta 700
- El archivo trae enlace, asunto, cuerpo y vencimiento en hora de Lima
- El token viaja en el fragmento y no en la ruta ni en la consulta
- La carpeta de salida dentro de un repositorio git se rechaza
- Si no se pueden escribir los archivos, los enlaces escritos en la base no quedan pendientes
- La herramienta no envía ningún correo

### C-122. Cuentas con contraseña, dadas de baja, inexistentes y reenvío de un enlace vencido

Rol Administrador técnico (Jefferson). · Prioridad P1. · Fase Sprint de la spec 018.

**Historia.** Como administrador técnico, quiero que la herramienta salte la cuenta que ya tiene contraseña, rechace sin escribir la cuenta dada de baja o inexistente, y que un enlace nuevo anule los pendientes de una cuenta cuando reenvío uno vencido, para no dejar a nadie con dos enlaces vivos ni reactivar cuentas por error.

**Traza.** Input «qué pasa con un profesor que ya tiene contraseña» y «cómo se reenvía un enlace vencido». Regla 9 (esta spec no crea cuentas ni reactiva cuentas dadas de baja) y regla de `asignar_claves.sql` («una baja es `activo = false`, nunca un DELETE»). Depende de las decisiones abiertas «Profesor que ya tiene contraseña» (aquí se propone saltar salvo `--incluir-con-clave`, que además cierra sus sesiones; que el enlace reemplace la contraseña es la parte más delicada) y «Reenvío de un enlace vencido» (aquí uno nuevo anula los pendientes, con un solo enlace vigente por cuenta).

**Base.** `acceso.credencial` (existe una fila por cuenta con contraseña), `acceso.usuario_autorizado.activo`, `acceso.sesion.expira_en` (cierre con `least(expira_en, clock_timestamp())` como `baja_coordinacion_de_prueba.py` si se reemplaza una contraseña) y `acceso.enlace_activacion.anulado_en` con `uq_enlace_activacion_pendiente` (nuevo). Marcas de rechazo propuestas `ENLACES_SIN_CUENTA` y `ENLACES_SALTADA`, en el mismo estilo que `CLAVES_SIN_CUENTA`.

**Pantalla.** Herramienta de terminal, sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- La cuenta que ya tiene contraseña se salta
- Con --incluir-con-clave la cuenta recibe enlace y conserva su contraseña hasta que la reemplace
- Una cuenta dada de baja se rechaza sin escribir
- Un correo que no existe se rechaza igual
- Reenviar un enlace vencido anula el anterior y deja uno solo vigente
- Un segundo enlace vigente de la misma cuenta lo impide la base

### C-123. Marca de entorno, URL base según la rama y banderas de la rama principal

Rol Administrador técnico (Jefferson). · Prioridad P1. · Fase Sprint de la spec 018.

**Historia.** Como administrador técnico, quiero que la herramienta use la URL del Front que corresponde a la rama y exija la marca de entorno y las banderas de confirmación en la rama principal, para que un enlace de develop nunca llegue a un profesor real como si fuera de Production y una corrida en Production nunca ocurra por descuido.

**Traza.** `asignar_claves.py` (develop con `NEON_HOST_DEVELOP`, principal con `NEON_HOST` y `--confirmo-principal`, `--produccion` para correos reales con la marca production, BR-ACCESO-16 y BR-ACCESO-19), `marcar_entorno.sql` (`abet.entorno=preview` y `abet.entorno=production`), URLs del Front de la sección 3 del contexto. Depende de la decisión abierta «Quién genera los enlaces» y de si la auditoría repite el par `--confirmo-principal` más `--produccion` (propuesto) o lo unifica en una sola bandera.

**Base.** `generar_enlaces.sql` (nuevo) lee la marca con `shobj_description(oid, 'pg_database')`, igual que `asignar_claves.sql`. Un correo que no es de `@example.invalid` exige `abet.entorno=preview`, o `abet.entorno=production` con `-v produccion=1`. Marca de rechazo propuesta `ENLACES_DOMINIO`.

**Pantalla.** Herramienta de terminal, sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- develop usa la URL de la vista previa
- la rama principal usa la URL de Production
- La rama principal exige --confirmo-principal
- Un correo real con la marca production exige --produccion
- --produccion no vale con develop
- Una base sin marca rechaza un correo real
- Una URL base pasada a mano con --local se valida

### C-124. Destino de asignar_claves.py después de la spec

Rol Administrador técnico (Jefferson). · Prioridad P2. · Fase Sprint de la spec 018, después de que `generar_enlaces.py` funcione en Production. Puede pasar a después si el cliente quiere conservar un camino de emergencia.

**Historia.** Como administrador técnico, quiero que `asignar_claves.py` deje de aceptar correos de personas reales y quede solo para las cuentas `@example.invalid` de las pruebas y los humos, versionada y con su copia fuera de git igual de limitada, para dejar de conocer y de escribir las contraseñas de los profesores.

**Traza.** Input «Hoy yo les asigno la contraseña con `herramientas_neon/asignar_claves.py`, y eso tiene que cambiar» y objetivo del sprint «Jefferson deja de conocer y de escribir las contraseñas de las personas reales». Depende totalmente de la decisión abierta «Qué pasa con `asignar_claves.py`». Las alternativas son (1) solo `@example.invalid`, que se propone aquí, (2) que desaparezca y las pruebas usen otra vía, (3) que siga igual. Con (3) esta historia no entra.

**Base.** `db/herramientas/asignar_claves.sql` (existe) cambia la regla 1, de modo que `CLAVES_DOMINIO` rechaza todo correo que no termine en `@example.invalid` en cualquier marca, y deja de leer `produccion`. No se agrega ninguna tabla. La copia `herramientas_neon/asignar_claves.py` (fuera de git) recibe el mismo cambio.

**Pantalla.** Herramienta de terminal, sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Un correo real se rechaza aunque la marca sea preview
- Un correo de prueba sigue funcionando con --archivo-claves
- La bandera --produccion deja de existir
- Las dos copias dicen lo mismo

### C-125. Migración V1_18 en develop y en la rama principal, con respaldo, rol de la app y controles

Rol Administrador técnico (Jefferson). · Prioridad P1. · Fase Sprint de la spec 018, develop primero y la rama principal después de comprobar la vista previa. Avisar que develop está congelada hasta el 2026-12-12 (regla 8) y que los profesores de Química no ven cambios, porque V1_18 solo agrega una tabla y permisos.

**Historia.** Como administrador técnico, quiero aplicar la migración V1_18 en develop y después en la rama principal de Neon desde el Windows, con respaldo previo, el script del rol de la aplicación y los controles, para que las tablas y los permisos de la activación existan en las dos ramas sin tocar la base desde la Mac.

**Traza.** Regla 2 (Neon solo desde el Windows), sección 3 («La siguiente migración libre es V1_18», `crear_rol_app.sql`, controles Q01 a Q23, Q22 da hoy 1 fila en la principal y toda migración de la principal termina con salida 3 en Q22). Depende de las decisiones abiertas «Cómo escribe la app la contraseña» (si `abet_app` recibe EXECUTE de una función `SECURITY DEFINER` o permisos por columna, la comprobación de `crear_rol_app.sql` y `probar_rol_app.sql` cambian) y «Control de la base» (si Q24 existe y qué detecta).

**Base.** `db/migration/V1_18__crear_enlace_activacion.sql` (nuevo) con `acceso.enlace_activacion`, `uq_enlace_activacion_pendiente` y las restricciones de C-119. `db/plataforma/neon/crear_rol_app.sql` (existe) declara la concesión mínima que la decisión elija, y su bloque DO final falla si el rol tiene un privilegio no declarado. `db/pruebas/probar_rol_app.sql` lo prueba con un rol desechable. `db/plataforma/neon/controles_neon.sql` y `db/pruebas/pruebas.sql` suman Q24 (nuevo) con la propuesta «enlace pendiente de una cuenta inactiva, o más de un enlace pendiente por cuenta», que debe dar 0 filas. Un script `db/herramientas/migrar_018.sh` (nuevo) o el patrón de `migrar_017.sh` con `DESDE_PASO` encadena respaldo, Flyway, `crear_rol_app.sql` y controles.

**Pantalla.** Herramienta de terminal, sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- El clúster desechable aplica V1_18 y las pruebas pasan
- develop se migra desde el Windows con respaldo previo
- La rama principal termina con salida 3 por Q22 y sigue con DESDE_PASO
- Abet_app no gana privilegios que la lista no declara
- Q24 detecta un enlace pendiente de una cuenta dada de baja
- Una base sin V1_18 no rompe los controles

## Candidatas desde la seguridad de la base y de la API

### C-129. La base guarda solo el hash del token del enlace y admite un solo enlace pendiente por cuenta

Rol Administrador técnico (Jefferson) · Prioridad P1 · Fase sprint

**Historia.** Como administrador técnico, quiero que la base guarde de cada enlace de activación solo el hash del token, con restricciones que impidan un token en claro, un hash repetido, un uso fuera de la vigencia y dos enlaces pendientes de una misma cuenta, para que una copia de la base o una lectura indebida no entregue ningún enlace que pueda usarse.

**Traza.** Input, «que en la base quede solo un hash del token» y «cómo se reenvía un enlace vencido». Regla 4 del contexto (solo hashes en la base). Decisiones abiertas «Solo el hash del token» (tabla nueva en `acceso` o la tabla vacía `acceso.codigo_acceso`) y «Reenvío de un enlace vencido». La historia propone la tabla nueva, porque `acceso.codigo_acceso` fija 10 minutos, 6 dígitos y 5 intentos en `ck_codigo_acceso_vigencia` y `ck_codigo_acceso_intentos`, y su `hash_codigo` es de un código corto con otra amenaza (adivinar 6 dígitos, no 256 bits). El algoritmo propuesto es SHA-256 como `acceso.sesion.hash_token`, porque el token tiene 256 bits de entropía y la herramienta de Jefferson no conoce `SESION_SECRETO`; si la auditoría elige HMAC, cambia solo la función que calcula el hash y no la forma de la tabla. El tope de vigencia de la restricción (14 días) y el valor por defecto (7 días) dependen de la decisión «Vigencia y un solo uso». El índice único parcial no puede usar `now()` en su predicado, así que un enlace vencido sigue «pendiente» hasta que la herramienta de reenvío lo anule; por eso esta historia depende de que el reenvío anule el enlace anterior en la misma transacción que inserta el nuevo.

**Base.** Tabla `acceso.enlace_activacion` (nuevo, requiere migración V1_18) con las columnas `enlace_id bigint GENERATED ALWAYS AS IDENTITY`, `usuario_id integer NOT NULL`, `hash_token char(64) NOT NULL`, `creado_en timestamptz NOT NULL DEFAULT now()`, `expira_en timestamptz NOT NULL DEFAULT now() + interval '7 days'`, `usado_en timestamptz NULL` y `anulado_en timestamptz NULL`. Restricciones (todas nuevas) `pk_enlace_activacion`, `uq_enlace_activacion_token UNIQUE (hash_token)`, `ck_enlace_activacion_token CHECK (hash_token ~ '^[0-9a-f]{64}$')`, `ck_enlace_activacion_vigencia CHECK (expira_en > creado_en AND expira_en <= creado_en + interval '14 days')`, `ck_enlace_activacion_cierre CHECK (usado_en IS NULL OR anulado_en IS NULL)`, `ck_enlace_activacion_uso CHECK (usado_en IS NULL OR (usado_en >= creado_en AND usado_en <= expira_en))` y `fk_enlace_activacion_usuario FOREIGN KEY (usuario_id) REFERENCES acceso.usuario_autorizado (usuario_id)`. Índice único parcial `uq_enlace_activacion_pendiente ON acceso.enlace_activacion (usuario_id) WHERE usado_en IS NULL AND anulado_en IS NULL` (nuevo). Comentarios de tabla y de columna que digan «hash, nunca el token», como los de `acceso.sesion`. La tabla no lleva columna de correo ni de contacto, así que Q04 y Q15 siguen sin cambio. Pruebas en `db/pruebas/pruebas.sql`.

**Pantalla.** Sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Un enlace con hash de 64 caracteres hexadecimales entra
- Un token en claro no entra como hash
- Un hash con mayúsculas o con 63 caracteres no entra
- El mismo hash no se repite ni entre cuentas distintas
- Una cuenta no tiene dos enlaces pendientes
- Un enlace usado o anulado deja lugar a uno nuevo
- La vigencia no pasa del tope y no se invierte
- Un enlace no se marca como usado y anulado a la vez ni después de vencer
- La tabla no tiene columna de token ni de contacto

### C-130. Un enlace sirve una sola vez, también con dos usos simultáneos, y su vencimiento lo verifica la base

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor con un enlace personal, quiero que el enlace sirva una sola vez aunque se abra desde dos dispositivos al mismo tiempo y que venza a la hora que dice la base, para que nadie más pueda activar mi cuenta con una copia del enlace.

**Traza.** Input, «cuánto dura un enlace y que sirva una sola vez» y «cómo se reenvía un enlace vencido». Decisiones abiertas «Vigencia y un solo uso» (cuántos días, qué responde un enlace usado o vencido) y «Reenvío de un enlace vencido» (un solo enlace vigente por cuenta, el nuevo anula los anteriores). Regla 4 del contexto. El escenario de reenvío depende de que la auditoría acepte «un solo enlace pendiente por cuenta». El de la cuenta dada de baja depende de la regla 9 del contexto (esta spec no reactiva cuentas) y alimenta Q24 (C-135). Si la auditoría decide que el mensaje distingue un enlace vencido de uno usado, cambia solo el texto de respuesta de la API (C-133) y no la función.

**Base.** Función `acceso.activar_cuenta(p_hash_token text, p_hash_clave text)` (nuevo, requiere migración V1_18). Su primer paso es `SELECT … FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u … WHERE e.hash_token = p_hash_token AND e.usado_en IS NULL AND e.anulado_en IS NULL AND e.expira_en > clock_timestamp() AND u.activo FOR UPDATE OF e`, que bloquea la fila; en READ COMMITTED el segundo uso espera el bloqueo, vuelve a evaluar el filtro con `usado_en` ya escrito y no encuentra fila. La hora sale de la base (`clock_timestamp()`), nunca de la aplicación ni del cliente. Restricciones usadas `ck_enlace_activacion_uso` y `uq_enlace_activacion_pendiente` (C-129). Pruebas en `db/pruebas/pruebas.sql` (dos conexiones con `\connect` o `dblink` en el clúster desechable de `correr_pruebas.sh`) y en el Back (`tests/aceptacion/pasos/`, con dos hilos y dos conexiones a la base desechable).

**Pantalla.** Sin pantalla (la respuesta visible está en C-133).

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- El primer uso escribe la credencial y marca el enlace
- El segundo uso del mismo enlace no hace nada
- Dos usos simultáneos activan una sola vez
- El segundo uso espera el bloqueo de fila y no se adelanta
- Un enlace vencido no sirve aunque nadie lo haya usado
- Un enlace anulado no sirve
- Un hash desconocido devuelve lo mismo que un enlace usado
- Una cuenta dada de baja no activa y su enlace queda pendiente
- Reenviar un enlace vencido anula el anterior y deja uno solo pendiente

### C-131. La aplicación escribe la credencial solo con una función del dueño y sin ampliar de más a abet_app

Rol Administrador técnico (Jefferson) · Prioridad P1 · Fase sprint

**Historia.** Como administrador técnico, quiero que `abet_app` pueda activar una cuenta solo mediante una función del dueño que valida el hash del token, escribe la credencial, marca el uso y cierra las sesiones abiertas en una sola transacción, y que `abet_app` no lea la tabla de enlaces ni escriba credenciales por su cuenta, para que la aplicación no pueda cambiar la contraseña de ninguna cuenta sin un token vigente.

**Traza.** Input, «que en la base quede solo un hash del token» y «qué pasa con un profesor que ya tiene contraseña». Regla 5 del contexto (privilegio mínimo de `abet_app`, toda ampliación con su comprobación en `crear_rol_app.sql` y su prueba en `probar_rol_app.sql`). Decisión abierta «Cómo escribe la app la contraseña». La historia propone la función `SECURITY DEFINER` y descarta los permisos por columna por esta razón. Un `GRANT INSERT (usuario_id, hash_clave), UPDATE (hash_clave, actualizado_en) ON acceso.credencial` más `SELECT` y `UPDATE (usado_en)` sobre la tabla de enlaces permite a una app comprometida, o a un error de la ruta, reescribir la contraseña de cualquier cuenta, incluida una COORDINADOR, sin presentar token alguno, y deja la lectura de todos los hashes de token a `abet_app`. Con la función, la aplicación solo pasa el hash de un token que ya tiene que existir. La decisión final es de la auditoría (AD-204 propuesto). El escenario de las sesiones abiertas depende de la decisión «Profesor que ya tiene contraseña» (si el enlace reemplaza la contraseña y cierra sus sesiones). Si la auditoría elige que la coordinación genera los enlaces desde la app (opción b o c), hace falta una segunda función del dueño, por ejemplo `acceso.emitir_enlace(p_usuario_id integer, p_hash_token text, p_vigencia interval)` (nuevo), que valide el alcance de `acceso.coordinacion_alcance` y anule el enlace anterior, y esta historia crece con sus propias comprobaciones; con la opción a, esa función no existe y la comprobación de `crear_rol_app.sql` prohíbe cualquier otro EXECUTE en `acceso`.

**Base.** Función `acceso.activar_cuenta(text, text)` (nuevo, requiere migración V1_18) con `SECURITY DEFINER`, `SET search_path = pg_catalog, acceso, pg_temp`, tablas siempre con esquema, y un cuerpo que, tras el bloqueo de C-130, ejecuta `INSERT INTO acceso.credencial (usuario_id, hash_clave) … ON CONFLICT (usuario_id) DO UPDATE SET hash_clave = EXCLUDED.hash_clave, actualizado_en = clock_timestamp()`, `UPDATE acceso.enlace_activacion SET usado_en = clock_timestamp()` y `UPDATE acceso.sesion SET expira_en = least(expira_en, clock_timestamp()) WHERE usuario_id = … AND expira_en > clock_timestamp()`, la misma expresión de cierre de `app/sesion.py` que respeta `ck_sesion_vigencia`. `ck_credencial_hash` sigue rechazando todo hash que no sea Argon2id en formato PHC. En la migración, `REVOKE ALL ON FUNCTION … FROM PUBLIC`. En `db/plataforma/neon/crear_rol_app.sql` (cambio), junto al patrón de V1_17, `SELECT format('GRANT EXECUTE ON FUNCTION acceso.activar_cuenta(text, text) TO %I', :'rol_app') WHERE to_regprocedure('acceso.activar_cuenta(text,text)') IS NOT NULL \gexec`. En el bloque DO de comprobación (cambio), tres cláusulas nuevas con `RAISE EXCEPTION`, que el rol tenga `EXECUTE` de la función cuando existe, que `has_any_column_privilege(v_rol, 'acceso.enlace_activacion', 'SELECT')` y los `INSERT` y `UPDATE` por columna sobre esa tabla sean falsos, y que el conjunto de funciones de `acceso` con `EXECUTE` para el rol sea exactamente `acceso.activar_cuenta(text,text)`. Las listas exactas de `INSERT` y `UPDATE` por columna de `crear_rol_app.sql` (líneas 196 a 230) no cambian, y la prueba exige que no cambien. En `db/pruebas/probar_rol_app.sql` (cambio), bloques con `SET LOCAL ROLE :"rol_app"` y un rol desechable, numerados con el número libre siguiente al último N del archivo.

**Pantalla.** Sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Los privilegios del rol son los de la lista y nada más
- El rol no lee la tabla de enlaces
- El rol no reescribe la credencial de otra cuenta
- La función tiene la definición que lo hace seguro
- Un objeto temporal con el nombre de una tabla no desvía la función
- La activación cambia la contraseña, marca el uso y cierra las sesiones en una transacción
- Un hash que no es Argon2id deshace todo
- La comprobación de crear_rol_app.sql detecta una concesión de más
- La comprobación exige el EXECUTE que la app necesita
- Una base anterior a V1_18 sigue sirviendo al script

### C-132. El token no viaja en la ruta ni en la consulta, no se cachea y no queda en ningún registro

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor que recibe un enlace por correo, quiero que el token del enlace viaje solo en el fragmento de la dirección del Front y en el cuerpo de una petición, y que ninguna respuesta ni registro lo guarde, para que el token no quede en los registros de Vercel, en el historial del navegador de un equipo compartido ni en una caché.

**Traza.** Input, «que en la base quede solo un hash del token» y el punto «Dónde viaja el token» (decisión abierta del contexto, sección 5). Hechos del contexto, `vercel.json` reescribe `/api/:path*` al Back y un fragmento `#/…` nunca viaja al servidor, ni a los registros de Vercel, ni a la cabecera Referer. Regla 4 del contexto. Hecho de develop, `app/main.py` ya fija `Cache-Control: no-store` en toda respuesta de `/api/` (marcado «propuesta» en su comentario), y `registrar_falla` en `app/configuracion.py` ya limita el registro al tipo, el SQLSTATE y la restricción; esta historia exige que las rutas nuevas no rompan ninguna de las dos garantías y las vuelve una prueba. La ruta del fragmento (`#/activar/<token>`) y el reemplazo del fragmento por `#/activar` tras leerlo son propuestas que dependen de la decisión abierta «La pantalla». El escenario de la salida de la herramienta aplica solo si la auditoría elige la opción (a) o (c) para quién genera los enlaces, y su salida de terminal no muestra ningún token porque el único lugar que lo guarda es el archivo fuera de git del Input. La longitud máxima del token de la entrada (128) sigue `LARGO_MAXIMO_DEL_TOKEN` de `app/sesion.py`.

**Base.** Sin tablas nuevas. Cuerpo `ActivacionEntrada` (nuevo) con `token` (máximo 128 caracteres) y `contrasena` (máximo 1024, como `IngresoEntrada`) y `extra="forbid"` (propuesta). El 422 de un cuerpo mal formado sigue siendo el `FORMA_INESPERADA` de `app/configuracion.py` («La petición no tiene la forma esperada.»), que no repite ningún valor recibido. Pruebas en `tests/aceptacion/pasos/` con `caplog`, y en el Front con Vitest (`simularApi`) y Playwright (`e2e/`).

**Pantalla.** Pantalla nueva «Activar cuenta» (fragmento `#/activar/<token>`, propuesta) y respuestas de las rutas 26 y 27.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Ninguna ruta de activación recibe el token por el camino ni por la consulta
- Un token en la consulta no se lee
- Un campo de más en el cuerpo se rechaza sin repetirlo
- Toda respuesta de las rutas nuevas lleva Cache-Control no-store
- El registro de la aplicación no guarda el token, el hash ni la contraseña
- El Front lee el token del fragmento y no lo manda en la dirección
- La salida de la herramienta que genera los enlaces no muestra ningún token

### C-133. Las respuestas de activación no revelan si una cuenta existe y el límite de intentos del ingreso no cambia

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como persona que abre un enlace de activación, quiero que cualquier enlace que no sirve reciba la misma respuesta, sin decir si la cuenta existe, si está dada de baja o si el enlace se usó antes, y que el ingreso con contraseña siga con su 401 único y su límite de intentos, para que ninguna de las dos pantallas permita averiguar qué correos están autorizados.

**Traza.** Reglas 6 del contexto (el 401 único de BR-ACCESO-04 y el límite de BR-ACCESO-05 no cambian) y 4. Hechos de develop, `app/sesion.py` hace verificar un hash de relleno (`_hash_de_relleno`) cuando el correo no existe o no tiene contraseña, para que el tiempo no distinga un correo registrado (BR-ACCESO-02 y BR-ACCESO-04), y `hash_cuenta` cuenta fallos por correo. Las rutas 26 y 27 no reciben correo, así que no ofrecen un oráculo de correos; el riesgo es el mensaje distinto por estado del enlace. La historia propone un mensaje único para desconocido, usado, vencido, anulado y de cuenta dada de baja. Dependen de decisiones abiertas el texto exacto y el código 410 (decisión «Vigencia y un solo uso», que pide «qué responde un enlace usado o vencido»; una alternativa legítima distingue «vencido» para guiar al profesor, y la historia la deja a la auditoría con el costo de que revelaría que ese token existió), si la activación abre la sesión o manda a P1 (decisión «La pantalla»), y qué dice P1 a quien no tiene contraseña. El escenario del límite de intentos tiene dos desenlaces según la decisión de abrir sesión. Si la activación inserta una fila en `acceso.sesion`, el conteo de BR-ACCESO-05 se reinicia por su regla («solo los fallos posteriores a la última `acceso.sesion.creada_en`»), y el expediente propone eso como válido porque quien activa presenta un token secreto de 256 bits; si no la inserta, la serie sigue hasta que pasen 15 minutos. La activación nunca suma filas a `acceso.intento_fallido`, porque no hay correo que contar y un token adivinado no es un intento contra una cuenta.

**Base.** Sin tablas nuevas. La ruta 27 llama a `acceso.activar_cuenta` y traduce `NULL` en `error(410, ENLACE_NO_SIRVE)` (nuevo, `app/activacion.py`). La aplicación calcula el hash Argon2id de la contraseña nueva antes de llamar a la función y con cualquier token (propuesta, para que el 410 cueste lo mismo que el 200), con `argon2.PasswordHasher()` por defecto como `scripts/asignar_clave.py`. `acceso.intento_fallido` y `ix_intento_fallido_cuenta` no cambian. Pruebas en `tests/aceptacion/pasos/` y en `tests/test_rutas_protegidas.py`.

**Pantalla.** Pantalla nueva «Activar cuenta» (mensaje con `role="alert"`) y P1 Ingreso sin cambio de mensajes.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Todo enlace que no sirve recibe la misma respuesta
- La consulta previa del enlace responde igual
- El hash de la contraseña cuesta lo mismo con un enlace que sirve y con uno que no
- Las rutas de activación no aceptan un correo
- La activación no suma intentos fallidos
- El límite de cinco fallos del ingreso sigue igual
- Una activación que no abre sesión no levanta el bloqueo del ingreso
- Una activación que abre sesión reinicia la serie por la regla existente
- El ingreso con contraseña conserva su 401 único
- Después de activar, la contraseña nueva ingresa y la anterior no

### C-134. La lista cerrada de rutas públicas de BR-ACCESO-10 suma solo las rutas de activación

Rol Administrador técnico (Jefferson) · Prioridad P1 · Fase sprint

**Historia.** Como administrador técnico, quiero que la lista cerrada de rutas sin sesión de BR-ACCESO-10 sume exactamente las rutas de activación y que la prueba que recorre las rutas lo compruebe, para que ninguna ruta nueva quede abierta por olvido y las dos rutas públicas nuevas no abran nada más que la activación.

**Traza.** Hecho del contexto, `tests/test_rutas_protegidas.py` recorre las rutas registradas y tiene una lista cerrada de rutas públicas (`PUBLICAS` en `tests/rutas_registradas.py`, hoy `POST /api/sesion`, `DELETE /api/sesion`, `POST /api/sesion/codigo` y `GET /api/openapi.json`). BR-ACCESO-10 en `specs/features/acceso/acceso.spec.md`. Las rutas 26 y 27 son propuestas y la ruta 26 depende de la decisión «La pantalla» (consulta previa del enlace). Si la auditoría elige que la coordinación genera los enlaces desde la app (decisión «Quién genera los enlaces», opciones b y c), la ruta de emisión (por ejemplo `POST /api/activacion/enlaces`, nuevo) no es pública, exige sesión y rol COORDINADOR, y el último escenario aplica; con la opción a, el escenario se descarta. `POST /api/sesion/codigo` sigue en la lista, reservada para US-20, y esta historia no la toca.

**Base.** Sin cambios de base. Cambio de `tests/rutas_registradas.py` (la lista `PUBLICAS` suma `("POST", "/api/activacion")` y, si existe, `("POST", "/api/activacion/consulta")`) y de `tests/test_rutas_protegidas.py` (las aserciones de la prueba «las rutas públicas no piden la sesión» suman las dos rutas y su `Cache-Control`). Cambio de BR-ACCESO-10 en la spec viva (nueva regla BR-ACCESO-21 propuesta para la activación). Ninguna ruta de activación recibe `seccion_id` ni `carga_id`, así que no entra al recorrido del 403 único de BR-ACCESO-08.

**Pantalla.** Sin pantalla.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- La lista pública tiene exactamente seis rutas
- Las rutas públicas de activación no piden sesión
- Ninguna ruta pública nueva fija una cookie de sesión por sí sola
- Una ruta nueva fuera de la lista exige sesión
- Una ruta de activación no declarada en la lista hace fallar la prueba
- La emisión de enlaces desde la app exige coordinación (solo con la opción b o c)

### C-135. La consulta de control Q24 encuentra enlaces que no deben seguir pendientes ni usados sin contraseña

Rol Administrador técnico (Jefferson) · Prioridad P2 · Fase sprint

**Historia.** Como administrador técnico, quiero una consulta de control Q24 que devuelva 0 filas cuando todo enlace de activación es coherente con su cuenta, y una fila por cada enlace pendiente de una cuenta dada de baja o usado sin que su cuenta tenga contraseña, para detectar después de cada migración o carga una activación que quedó a medias o un enlace vivo de una persona sin acceso.

**Traza.** Decisión abierta «Control de la base» (si nace Q24, por ejemplo un enlace pendiente de una cuenta dada de baja, o más de un enlace pendiente por cuenta) y «Migración en Neon» (controles en develop y en la principal). La historia deja fuera «más de un pendiente por cuenta», porque `uq_enlace_activacion_pendiente` (C-129) lo hace imposible y una consulta que nunca puede dar filas no controla nada. Hecho del contexto, la siguiente consulta libre es Q24, y `db/plataforma/neon/controles_neon.sql` termina con un mensaje «RESULTADO» que nombra las consultas y una suma en cero. Q23 es el modelo, corre solo si la base ya tiene el objeto y en una anterior se omite con el aviso «Q23 espera a V1_17 (spec 017), que esta base todavía no tiene.», y Q24 sigue ese patrón. La consulta devuelve `usuario_id` y el motivo y nunca el correo, para que Q15 siga siendo la única consulta que muestra contactos (Q04 y Q15 sin cambio). La consulta informativa de cuentas sin contraseña ni enlace depende de la misma decisión y queda fuera de la suma de ceros. Q22 sigue dando 1 fila en la rama principal hasta la T086 de la spec 016, sin relación con esta historia, así que la migración V1_18 de la principal sigue con salida 3 y `DESDE_PASO`.

**Base.** Consulta Q24 (nuevo) en `db/plataforma/neon/controles_neon.sql` y en `db/pruebas/pruebas.sql`, en la tabla `control_cero` junto a Q22 y Q23. SQL propuesto, `SELECT e.usuario_id, 'ENLACE_PENDIENTE_DE_CUENTA_DE_BAJA' AS motivo FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u ON u.usuario_id = e.usuario_id WHERE e.usado_en IS NULL AND e.anulado_en IS NULL AND NOT u.activo UNION ALL SELECT e.usuario_id, 'ENLACE_USADO_SIN_CREDENCIAL' FROM acceso.enlace_activacion e WHERE e.usado_en IS NOT NULL AND NOT EXISTS (SELECT 1 FROM acceso.credencial c WHERE c.usuario_id = e.usuario_id)`. El mensaje final nombra «Q01 a Q14 y Q16 a Q24» desde V1_18 y la lista que cierra la suma suma Q24. Informativa propuesta, un conteo (sin correos) de cuentas PROFESOR activas sin credencial y sin enlace pendiente.

**Pantalla.** Herramienta de terminal (`controles_neon.sql`, corre desde el Windows) y sin pantalla de la app.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Una base sana devuelve 0 filas
- Un enlace pendiente de una cuenta dada de baja aparece
- Un enlace usado sin credencial aparece
- Un segundo enlace pendiente no llega a Q24 porque la base lo impide
- Un enlace vencido y pendiente de una cuenta activa no es falla de Q24
- controles_neon.sql incluye Q24 en su suma de ceros
- Con una base sana el mensaje final nombra Q24
- En una base anterior a V1_18 Q24 se omite sin error
- La consulta informativa cuenta sin mostrar correos

## Candidatas desde la coordinación

### C-139. La coordinación genera el enlace de activación de un profesor de su alcance

Rol COORDINADOR (con `acceso.coordinacion_alcance`) · Prioridad P2 · Fase sprint solo si la auditoría elige (b) o (c); si elige (a), no existe.

**Historia.** Como coordinación de una carrera o de un curso, quiero generar desde la app el enlace personal de un profesor que dicta en mi alcance para copiarlo y enviárselo yo misma y que el profesor escriba su propia contraseña.

**Traza.** el Input pide «cada profesor active su cuenta y escriba su propia contraseña desde un enlace personal» y deja abierto «quién genera los enlaces (yo, desde una herramienta, o la coordinación, desde la app)». El Input permite esta historia y no la exige. La alternativa (b) del contexto la describe. Depende de la decisión abierta «Cómo escribe la app la contraseña» y, más cerca, de cómo `abet_app` inserta el hash del token sin romper la regla 5 (privilegio mínimo). Esta historia solo inserta la fila del enlace y nunca escribe `acceso.credencial`. El Input pide además que el sistema no envíe correos, y aquí tampoco se envía nada, porque la coordinación copia el enlace y lo manda ella.

**Base.**

- `acceso.enlace_activacion` (nuevo, requiere migración V1_18) con `uq_enlace_activacion_token` sobre `hash_token`, `ck_enlace_activacion_token` (hex de 64, como `ck_sesion_token`) y `fk_enlace_activacion_usuario`.
- Escritura por la app (decisión abierta, regla 5). Opción 1, `GRANT INSERT (usuario_id, hash_token, vence_en, generado_por)` solo sobre esa tabla. Opción 2, función `SECURITY DEFINER` (nuevo) `acceso.generar_enlace(usuario_id, hash_token, generado_por)` con solo EXECUTE para `abet_app`. En los dos casos `crear_rol_app.sql` declara el privilegio y `probar_rol_app.sql` lo prueba.
- Alcance con `app/permisos.py` (existe). Se necesita una función nueva `puede_activar_a(conexion, usuario_id, profesor_id, periodo)` (nuevo) que reutiliza `_EN_EL_ALCANCE` y `acceso.docente_seccion`, para que `permisos.py` siga siendo el único dueño de la regla de alcance.
- Token generado en el Back con `secrets.token_urlsafe(32)` (supuesto) y hash SHA-256 como `acceso.sesion` (decisión abierta frente al HMAC con `SESION_SECRETO`). En la base nunca queda el token.

**Pantalla.** P11 «Cuentas de profesores» (nuevo), con el botón «Generar enlace» (nuevo) por fila y un recuadro con el enlace y el botón «Copiar enlace» (nuevo). Sin pantalla propia de la ruta, que es JSON.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- La coordinación genera el enlace y la respuesta lo muestra una sola vez
- Generar el enlace no escribe la contraseña ni abre la sesión del profesor
- Sin sesión no se genera nada

### C-140. La coordinación no genera enlaces fuera de su alcance ni para otras cuentas

Rol COORDINADOR y PROFESOR · Prioridad P1 dentro de (b), porque sin ella (b) no es defendible · Fase sprint junto con C-139.

**Historia.** Como administrador técnico, quiero que la ruta de generación respete el alcance de cada coordinación y rechace cualquier otro destino para que ninguna coordinación fabrique el enlace de una cuenta que no le corresponde.

**Traza.** BR-ACCESO-08 (el 403 de sección ajena) y BR-ACCESO-10 (toda ruta con identificador devuelve el mismo 403 para lo ajeno y lo inexistente) del contexto. El Input no pide esta historia de forma literal. La exige la alternativa (b) por la regla 5 y por BR-ACCESO-08. Si la auditoría elige solo (a), desaparece. Decisión abierta que toca. Qué cuenta como «profesor de su alcance», si basta una fila de `acceso.docente_seccion` en una sección visible del periodo pedido o en cualquier periodo, y qué hace una cuenta COORDINADOR que dicta (spec 016, BR-ACCESO-17). La historia propone «PROFESOR activo con al menos una sección visible de la coordinación en el periodo pedido» y excluye cuentas COORDINADOR, entre ellas la del Director de Ambiental.

**Base.**

- `acceso.usuario_autorizado.rol` y `activo` (existen), `acceso.docente_seccion` y `acceso.coordinacion_alcance` (existen).
- `permisos.puede_activar_a()` (nuevo, ver C-139) devuelve falso para un profesor sin sección en el alcance, un identificador inexistente, una cuenta dada de baja y una cuenta COORDINADOR.
- Constante `permisos.PROFESOR_AJENO = "El profesor no está a su cargo."` (nuevo).
- Sin migración propia.

**Pantalla.** sin pantalla propia. P11 no ofrece «Generar enlace» para filas fuera del alcance, porque la ruta 26 no las devuelve.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Un profesor de otra carrera da 403
- Un identificador que no existe da el mismo 403 que uno ajeno
- Una cuenta dada de baja da 403
- Otra cuenta COORDINADOR da 403
- Un profesor no usa la ruta
- La ruta figura en la lista cerrada de rutas con sesión

### C-141. La coordinación ve el estado de activación de los profesores de su alcance

Rol COORDINADOR · Prioridad P2 · Fase sprint si la auditoría elige (b) o (c); la versión de solo lectura sirve también a (a), ver C-143.

**Historia.** Como coordinación de una carrera o de un curso, quiero ver qué profesores de mi alcance ya activaron su cuenta y cuáles no para saber a quién generar o reenviar un enlace y a quién recordarle.

**Traza.** el Input pide «cada profesor active su cuenta», y el texto fijo de P1 («escriba a la coordinación de su carrera») ya manda a la coordinación a resolver el acceso del profesor. El Input permite esta historia y no la exige. Choca con BR-AVANCE-05 del Back, que dice que el campo `profesores` de US-66 «espera a D-47 y a D-51» y no existe. Mostrar nombres y correos de profesores a la coordinación es una decisión del cliente que sigue abierta, así que esta historia depende de ella y la auditoría debe resolver D-47 y D-51 o declarar que esta pantalla no las toca. Para mostrar lo mínimo, la lista trae `usuario_id`, `nombre`, `correo`, `secciones` y `estado`, y nunca hashes, fechas de contraseña ni `actualizado_en`.

**Base.**

- Lectura de `acceso.usuario_autorizado`, `acceso.docente_seccion`, `acceso.credencial` (solo la existencia de la fila, no sus columnas) y `acceso.enlace_activacion` (nuevo). `abet_app` ya lee `credencial`, pero la consulta no selecciona `hash_clave` ni `actualizado_en`.
- Estado derivado en cada lectura y sin guardarlo, con valores cerrados. `CON_CONTRASENA` (hay fila en `acceso.credencial`), `ENLACE_VIGENTE` (sin credencial, enlace sin usar y no vencido), `ENLACE_VENCIDO` (sin credencial y el último enlace vencido sin usar) y `SIN_ENLACE`. La clave `vence_en` aparece solo con `ENLACE_VIGENTE`.
- Consulta de control Q24 (nuevo), en la que la lista de la ruta no cuenta como control. Se menciona por si la auditoría quiere una versión para el administrador (cuentas PROFESOR activas sin credencial y sin enlace vigente, con `usuario_id` y sin correo).
- Alcance por `permisos.secciones_visibles()`, sin condición de alcance propia en la ruta, como la ruta 17 (BR-AVANCE-02).

**Pantalla.** P11 «Cuentas de profesores» (nuevo), una fila por profesor con el estado en una insignia (badge) y el botón de C-139. Alternativa, sección dentro de P7 Avance.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- La lista trae el estado de cada profesor del alcance
- La lista no trae datos de contraseña ni de otras carreras
- Un profesor no lee la lista
- Un periodo mal formado responde 422

### C-142. La coordinación genera uno nuevo cuando el enlace venció o se perdió y el anterior queda anulado

Rol COORDINADOR · Prioridad P2 · Fase sprint si la auditoría elige (b) o (c).

**Historia.** Como coordinación, quiero generar otro enlace para un profesor cuyo enlace venció o se perdió y que el anterior deje de servir para que haya un solo enlace vigente por cuenta.

**Traza.** el Input dice «cómo se reenvía un enlace vencido» y «que sirva una sola vez». Lo exige como punto a resolver y no fija la respuesta. Decisiones abiertas del contexto que toca. «Reenvío de un enlace vencido» (uno nuevo anula los anteriores, un solo vigente por cuenta), «Vigencia y un solo uso» y «Profesor que ya tiene contraseña». Esta historia propone anular el anterior y devolver 409 si la cuenta ya tiene contraseña, a falta de la decisión sobre si el enlace reemplaza una contraseña. Esa decisión no se da por tomada. Un enlace que reemplaza una contraseña ajena equivale, para la coordinación, a poder entrar como el profesor, y por eso la propuesta la deja fuera.

**Base.**

- `acceso.enlace_activacion` (nuevo). El anterior se anula marcando `usado_en` o una columna `anulado_en` (nuevo, decisión abierta) y no con DELETE, para dejar rastro. Una restricción de unicidad parcial (nuevo) `uq_enlace_activacion_vigente` sobre `usuario_id` donde `usado_en IS NULL AND anulado_en IS NULL` impide dos pendientes por cuenta.
- La anulación y la inserción van en una sola transacción. Si falla la inserción, el enlace anterior sigue como estaba.
- Q24 (nuevo) podría contar cuentas con más de un enlace pendiente. Con la restricción única parcial el resultado esperado es 0 y la consulta sirve de guardia.

**Pantalla.** P11 «Cuentas de profesores» (nuevo). Con estado `ENLACE_VENCIDO` o `ENLACE_VIGENTE` el botón dice «Generar enlace nuevo» (nuevo) y avisa «El enlace anterior dejará de servir.» (propuesta, texto de P11 y no de la API).

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Un enlace vencido se reemplaza por uno nuevo
- Un enlace vigente que se pierde se anula al generar otro
- La coordinación no reemplaza la contraseña de un profesor que ya la tiene
- Dos pedidos simultáneos dejan un solo enlace vigente

### C-143. La coordinación consulta, sin generar nada, qué profesores aún no tienen contraseña

Rol COORDINADOR · Prioridad P3 · Fase sprint solo si la auditoría elige (a); después en cualquier otro caso.

**Historia.** Como coordinación, quiero ver qué profesores de mi alcance todavía no activaron su cuenta para avisar al administrador técnico cuando un profesor dice que no puede entrar, aunque el enlace lo genere él con su herramienta.

**Traza.** la alternativa (a) del contexto, y el texto fijo de P1, «Si no tiene contraseña o la olvidó, escriba a la coordinación de su carrera.», que hoy manda al profesor a la coordinación sin que ella pueda saber nada del estado de su cuenta. El Input permite esta historia y no la exige. Con (a), la coordinación no escribe nada en la base. Esta historia es la parte de solo lectura de C-141 sin los botones de C-139 y C-142, y por eso comparte la ruta 26. Si la auditoría elige (b) o (c), la C-143 se absorbe en la C-141. Depende de las mismas decisiones D-47 y D-51 que la C-141. Además, si el texto de P1 cambia («escriba a la coordinación» ya no sería cierto bajo (a)), esa decisión es de la historia del profesor y no de esta.

**Base.**

- Igual que la C-141, sin `acceso.enlace_activacion` si el enlace no se consulta (estado solo `CON_CONTRASENA` o `SIN_CONTRASENA`). Con la tabla nueva puede sumar `ENLACE_VIGENTE` y `ENLACE_VENCIDO`.
- Sin escritura de `abet_app`, por lo que la regla 5 no cambia y `crear_rol_app.sql` no se toca en esta historia.
- La ruta 27 no existe en esta variante.

**Pantalla.** P11 «Cuentas de profesores» (nuevo), solo lectura y sin botones. Texto propuesto del pie, «Para que un profesor active su cuenta, escriba al administrador técnico.» (propuesta, nuevo).

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- La lista distingue al que tiene contraseña del que no
- La variante de solo lectura no tiene ruta de escritura
- El rol de la aplicación sigue sin escribir en acceso

### C-144. El token se muestra una sola vez y no queda en registros, caché ni almacenamiento del navegador

Rol COORDINADOR · Prioridad P1 dentro de (b) · Fase sprint junto con C-139.

**Historia.** Como administrador técnico, quiero que el enlace generado por la coordinación se vea una sola vez en pantalla y no persista en el navegador, en la caché ni en los registros para que el token no se filtre por el camino que la alternativa (b) abre.

**Traza.** regla 4 del contexto (ningún registro ni mensaje de error muestra un token, salvo el archivo de enlaces fuera de git que pide el Input) y la decisión abierta «Dónde viaja el token». El Input no pide esta historia, pero la regla 4 la exige si hay (b), porque con (b) el token sale en una respuesta HTTP al navegador de una persona distinta del profesor, cosa que con (a) no pasa. Riesgos nombrados. La app escribe una tabla de `acceso` (regla 5). El token queda visible a la coordinación, que también podría usarlo ella para escribir una contraseña ajena y entrar como el profesor, lo que ninguna historia de esta lista puede impedir. La spec debe aceptar ese riesgo o descartar (b). La historia lo deja escrito como riesgo de la decisión y no como criterio de aceptación. Registrar `generado_por` en la fila deja rastro de quién generó cada enlace. Los archivos de salida del Input (enlaces y mensaje por profesor, fuera de git) son de la alternativa (a) y esta historia no los toca.

**Base.**

- `acceso.enlace_activacion.generado_por` (nuevo, ver C-139) como único rastro de auditoría.
- Cabecera `Cache-Control: no-store` en la respuesta de la ruta 27.
- Registro de la aplicación y mensajes de error sin el valor de `token` ni de `hash_token` (regla 4).
- Prueba de que `vercel.json` no pone el token en la ruta ni en la consulta, porque llega solo en el cuerpo JSON de la respuesta.

**Pantalla.** P11 «Cuentas de profesores» (nuevo). El enlace aparece en un recuadro con `role="status"` y se pierde al navegar o al recargar. El botón «Copiar enlace» usa el portapapeles del navegador y no escribe en `localStorage`, `sessionStorage` ni cookies.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- La respuesta no se guarda en caché
- Ningún registro de la aplicación contiene el token
- La pantalla muestra el enlace una vez y no lo guarda
- Un fallo de la base no revela el token

## Candidatas de la lente de la carga en nombre del profesor (C-160 y C-161)

| ID | Título | Destino |
| --- | --- | --- |
| C-160 | Jefferson sube el export que le pasa la coordinación sin entrar con la cuenta del profesor | D-87 con valor provisional y una nota de procedimiento, sin código |
| C-161 | Queda registrado quién sube una carga en nombre del profesor | Fusionada con C-160. La columna `abet.carga.subida_con` pasa a MOVER_A_DESPUES |

## Candidatas que añaden las lentes (C-145 a C-159)

| ID | Título | Origen | Destino |
| --- | --- | --- | --- |
| C-145 | El Director activa su propia cuenta y escribe su contraseña | Necesidad | US-163 y la parte de la herramienta de US-167 |
| C-146 | Un humo recorre el enlace completo en la vista previa y la publicación respeta el orden Back y Front | Necesidad | US-173 y US-174 |
| C-147 | Jefferson sabe qué cuentas reales todavía no pasaron por un enlace | Necesidad | US-172 (Q25) |
| C-150 | La base responde si un enlace sirve y de quién es, sin dar lectura de la tabla | Tamaño | US-158 |
| C-151 | Humo de extremo a extremo de la activación y orden de publicación | Tamaño | US-173 y US-174 |
| C-152 | Las cuentas COORDINADOR también activan por enlace | Tamaño | US-163 y US-167 |
| C-153 | Jefferson ve el estado de los enlaces para saber a quién reenviar | Tamaño | La corrida en seco de US-167 |
| C-154 | Jefferson borra los archivos de enlaces después de enviarlos | Tamaño | US-168 (`--limpiar`) |
| C-155 | Humo de la activación de punta a punta con una cuenta de prueba | Verificabilidad | US-174 |
| C-156 | Recarga y vuelta atrás tras leer el token | Verificabilidad | US-162 |
| C-157 | Orden de publicación y ruta ausente | Verificabilidad | US-173 y US-162 |
| C-158 | Archivos de salida con nombre nulo y con falla de escritura posterior al INSERT | Verificabilidad | US-168 |
| C-159 | Cambios obligatorios en pruebas y specs existentes | Verificabilidad | Lista de pruebas que cambian en `plan.md` |

## Plan previo a la auditoría

Lo propone el líder antes de la auditoría. El crítico de arquitectura ataca cada decisión con SE_SOSTIENE, CAMBIAR o DUDOSA, y ninguna está aprobada en esta fase.

| ID | Decisión propuesta | Por qué |
| --- | --- | --- |
| AD-204 | Jefferson genera los enlaces con una herramienta versionada nueva, `db/herramientas/generar_enlaces.py` con `db/herramientas/generar_enlaces.sql`, que corre en su Mac y escribe en Neon desde el Windows por la entrada estándar de `ssh windows-worker bash -s` (como `asignar_claves.py`), o con `--local` contra un clúster desechable en las pruebas. La coordinación no genera enlaces en este sprint | El Input dice «un enlace personal que yo le paso»; la escritura en Neon solo sale del Windows; generar desde la app obliga a que `abet_app` inserte en la tabla de enlaces y a que el token pase por el navegador de la coordinación |
| AD-205 | Tabla nueva `acceso.enlace_activacion (enlace_id, usuario_id, hash_token char(64), creado_en, expira_en, usado_en, anulado_en)` en V1_18, con `uq_enlace_activacion_token`, `ck_enlace_activacion_token` (hex de 64), `ck_enlace_activacion_vigencia` (expira_en > creado_en y a lo sumo 30 días), `ck_enlace_activacion_cierre` (no usado y anulado a la vez), `fk_enlace_activacion_usuario` y el índice único parcial `uq_enlace_activacion_pendiente (usuario_id) WHERE usado_en IS NULL AND anulado_en IS NULL`. No se reutiliza `acceso.codigo_acceso` | `codigo_acceso` es del código por correo de US-20, con 10 minutos y 5 intentos fijados por CHECK; mezclar los dos rompería sus restricciones o sus historias |
| AD-206 | El token es `secrets.token_urlsafe(32)` (256 bits) generado en la Mac; la base guarda solo su SHA-256 en hexadecimal minúscula, como `acceso.sesion.hash_token` | La herramienta no conoce `SESION_SECRETO` (las variables de Vercel son sensitive), así que un HMAC obligaría a moverla; con 256 bits de entropía un hash lento no agrega nada |
| AD-207 | Vigencia de 7 días por DEFAULT de la base (`now() + interval '7 days'`), un solo uso (`usado_en`) y un solo enlace pendiente por cuenta. Generar un enlace nuevo anula, en la misma transacción, los pendientes de esa cuenta (`anulado_en = now()`), estén vencidos o no; así se reenvía un enlace vencido | Una semana cubre que el correo se lea con retraso sin dejar enlaces vivos mucho tiempo; el índice único parcial vuelve imposible tener dos vivos |
| AD-208 | La app escribe la credencial solo a través de una función `SECURITY DEFINER` del dueño, `acceso.activar_cuenta(p_hash_token char(64), p_hash_clave text)`, con `SET search_path = pg_catalog, acceso`, que bloquea la fila del enlace (`FOR UPDATE`), exige enlace pendiente, vigente y de una cuenta activa, inserta o reemplaza `acceso.credencial`, marca `usado_en`, cierra las sesiones abiertas de esa cuenta con `least(expira_en, clock_timestamp())` y devuelve el `usuario_id` o un estado de rechazo. `abet_app` recibe solo EXECUTE de esa función y no recibe SELECT ni escritura de `acceso.enlace_activacion` ni escritura de `acceso.credencial` | Mantiene la regla de privilegio mínimo; una app comprometida no puede fijar la contraseña de cualquiera, solo la de quien tenga un token vigente, porque sin SELECT de la tabla tampoco ve los hashes |
| AD-209 | La consulta previa del enlace (para mostrar el correo o el motivo antes del formulario) es otra función `SECURITY DEFINER`, `acceso.consultar_enlace(p_hash_token char(64))`, que devuelve el estado (VIGENTE, VENCIDO, USADO, INVALIDO) y, solo si está vigente, el correo, sin escribir nada | Evita dar SELECT de la tabla a la app |
| AD-210 | El token viaja en el fragmento de la URL del Front (`https://…/#/activar/<token>`) y en el cuerpo JSON de los POST; nunca en la ruta ni en la consulta de una petición. Al terminar, el Front reemplaza el fragmento (`history.replaceState`) | El fragmento no llega al servidor, a los registros de Vercel ni a la cabecera Referer |
| AD-211 | Dos rutas públicas nuevas, la 26 `POST /api/activacion/consulta` con `{token}` y la 27 `POST /api/activacion` con `{token, contrasena}`, que se suman a la lista cerrada de BR-ACCESO-10, con `Cache-Control: no-store` | Rutas sin sesión, por definición; la lista cerrada obliga a decidirlas |
| AD-212 | La ruta 27, al activar, abre la sesión como POST /api/sesion (cookie `abet_sesion` y `abet_hay_sesion`) y el Front pasa a la pantalla de inicio de la cuenta | Un paso menos para el profesor; el enlace ya prueba que el correo es suyo, y la sesión nueva reinicia la serie de fallos de BR-ACCESO-05 |
| AD-213 | Contraseña de 10 a 128 caracteres, distinta del correo, sin otra regla de composición; el Front la pide dos veces y la API valida el largo con 422. El hash Argon2id lo calcula la API con `PasswordHasher()` de argon2-cffi | Guía de contraseñas memorizadas sin reglas de composición; el tope de 128 evita un Argon2id costoso con un cuerpo enorme |
| AD-214 | Una cuenta que ya tiene contraseña recibe enlace solo con la bandera `--tambien-con-clave`; usado, el enlace reemplaza la contraseña y cierra sus sesiones abiertas. Sin la bandera, la herramienta la salta y lo informa | Hoy las 5 cuentas reales de Production tienen una contraseña que Jefferson conoce, y el Input pide que eso cambie |
| AD-215 | `asignar_claves.py` (versionada y la copia de `herramientas_neon/`) queda solo para cuentas `@example.invalid`; un correo real sale con 2 y remite a `generar_enlaces.py`. `--produccion` deja de existir | El Input dice que la asignación de Jefferson «tiene que cambiar»; los humos siguen necesitando contraseñas de cuentas de prueba |
| AD-216 | Salida de la herramienta en una carpeta nueva por corrida, fuera de git, `ABET_SIS_MED/datos_reales/enlaces/<rama>_<AAAAMMDD-HHMM>/` con modo 700, un archivo `.txt` por cuenta con modo 600 (Para, Asunto, Cuerpo con el enlace y el vencimiento en hora de Lima) y un `resumen.csv` sin tokens. La herramienta se niega a escribir dentro de un repositorio de git | El Input pide archivos fuera de git y un texto por profesor |
| AD-217 | Q24 en `pruebas.sql` y `controles_neon.sql`: enlace pendiente y vigente de una cuenta dada de baja, con `usuario_id` y sin correo | Una baja posterior al enlace no lo anula sola; el control lo hace visible |
| AD-218 | V1_18 y `crear_rol_app.sql` en develop y en la rama principal de Neon desde el Windows, con respaldo previo, siguiendo `migrar_017.sh` (en la principal, `DESDE_PASO=3` después de que `migrar_neon.sh` se detiene en Q22) | Patrón probado el 2026-12-08 |
| AD-219 | El Back sale primero en Production; el Front después. Las rutas 26 y 27 no cambian ninguna ruta existente | Regla de publicación del proyecto |
## Auditoría de las candidatas

Cada lente califica cada candidata con CORREGIR, FUSIONAR, REFUTADA, MOVER_A_DESPUES o un veredicto equivalente y da su razón en una frase. Las tablas resumen la razón en su primera oración. El detalle, con la evidencia por archivo y línea, vive en las notas de trabajo fuera del repositorio.

### Lente de necesidad

| ID | Veredicto | Razón corta |
| --- | --- | --- |
| C-109 | CORREGIR | La pantalla de apertura del enlace es el centro del Input, y la consulta previa evita que el profesor escriba una contraseña frente a un enlace muerto. |
| C-110 | CORREGIR | Es la historia núcleo, P1, y sobrevive. |
| C-111 | CORREGIR | Una contraseña elegida por la persona exige un mínimo y un máximo, y que el rechazo no gaste el enlace. |
| C-112 | CORREGIR | El profesor necesita saber que el enlace ya no sirve y a quién pedir otro. |
| C-113 | CORREGIR | Es el caso de todas las cuentas reales de Production. |
| C-114 | FUSIONAR (con C-110) | Repite el 401 único y el límite de cinco fallos, que la regla 6 declara sin cambio y que ya tienen pruebas propias. |
| C-115 | CORREGIR | El texto fijo de P1 manda a «la coordinación» a pedir contraseña y con la opción (a) la coordinación no puede dar acceso, así que el texto pasa a ser falso y debe cambiar. |
| C-119 | CORREGIR | Es la herramienta del Input y sobrevive. |
| C-120 | PARTIR | La corrida en seco por omisión y la selección por lista de correos protegen el lanzamiento a Production, donde son 5 cuentas. |
| C-121 | CORREGIR | Es literal del Input. |
| C-122 | CORREGIR | Cubre dos puntos del Input, la cuenta con contraseña y el reenvío, y el rechazo de bajas e inexistentes por la regla 9. |
| C-123 | CORREGIR | La URL base por rama y la marca de entorno son necesarias, porque un enlace de develop no puede llegar a un profesor real. |
| C-124 | CORREGIR | El Input pide que la asignación de Jefferson cambie y el objetivo no se cumple si `asignar_claves.py` sigue aceptando correos reales. |
| C-125 | CORREGIR | La migración V1_18 en las dos ramas es requisito del lanzamiento. |
| C-129 | CORREGIR | La tabla con solo el hash es literal del Input. |
| C-130 | CORREGIR | El uso único, también simultáneo, y el vencimiento por reloj de la base son literales del Input. |
| C-131 | SOBREVIVE | Es la forma de cumplir el Input sin romper la regla 5, con comprobación en `crear_rol_app.sql` y prueba en `probar_rol_app.sql` que la propia regla exige. |
| C-132 | CORREGIR | Que el token viaje solo en el fragmento y en el cuerpo es requisito de privacidad del contexto y de la regla 4. |
| C-133 | FUSIONAR (con C-112) | Un solo mensaje para todo enlace que no sirve es la parte útil y vive en C-112. |
| C-134 | FUSIONAR (con C-132) | La lista cerrada de rutas públicas tiene que cambiar o la prueba existente falla, pero es una consecuencia de las rutas nuevas y no una historia. |
| C-135 | REFUTADA | El enlace pendiente de una cuenta de baja no hace daño porque `acceso.activar_cuenta` exige cuenta activa. |
| C-139 | REFUTADA | El Input dice «un enlace personal que yo le paso» y que Jefferson envía los correos. |
| C-140 | REFUTADA | Solo existe para acotar a C-139, y el escenario de un correo de la coordinación que da 403 no sirve a nada si C-139 no existe. |
| C-141 | MOVER_A_DESPUES | Que la coordinación vea quién activó es una necesidad plausible cuando haya muchas cuentas, pero el Input no la pide, Production tiene 5 cuentas que Jefferson conoce una por una y choca con D-47, D-51 y BR-AVANCE-05. |
| C-142 | REFUTADA | El reenvío exigido por el Input queda cubierto por C-122 con la herramienta de Jefferson, que anula el pendiente en la misma transacción. |
| C-143 | MOVER_A_DESPUES | Es la lectura de C-141 con otro encabezado y P3. |
| C-144 | REFUTADA | Solo existe porque C-139 saca el token por el navegador de la coordinación. |

### Lente de tamaño

| ID | Veredicto | Razón corta |
| --- | --- | --- |
| C-109 | CORREGIR | Es la vista de solo lectura de la pantalla y se prueba sola, pero su Base contradice la regla 5 y el escenario de la sesión ajena queda ambiguo. |
| C-110 | FUSIONAR (queda como base de C-111) | La activación y las reglas de la contraseña son la misma ruta y la misma pantalla, y juntas son revisables. |
| C-111 | FUSIONAR en C-110 | Sin la ruta de C-110 no hay nada que rechazar y comparte sus datos. |
| C-112 | CORREGIR | Mezcla la pantalla de error con el contrato de la API, con el reenvío y con la cuenta de baja, y choca con C-133 en 404 frente a 410. |
| C-113 | FUSIONAR (base de la historia de reemplazo) | El reemplazo es la regla de negocio que pide el Input para las 5 cuentas reales, que ya tienen contraseña, pero dos de sus tres escenarios repiten a C-131 y a C-133. |
| C-114 | REFUTADA | Describe el ingreso que ya existe y no cambia, y sus cinco escenarios son regresión de BR-ACCESO-04 y BR-ACCESO-05. |
| C-115 | CORREGIR | Es un cambio chico y propio del Front, pero su segundo escenario repite el 401 idéntico de C-133 y el texto nombra a la coordinación. |
| C-119 | CORREGIR | Es el núcleo de la herramienta, pero dos de sus cuatro escenarios son pruebas de la tabla y no de la herramienta. |
| C-120 | PARTIR | Mezcla la corrida en seco, que es seguridad de la herramienta, con dos fuentes de cuentas que el Input no pide. |
| C-121 | CORREGIR | Objetivo único y probable solo, pero repite la URL de C-123 y la salida sin token de C-132. |
| C-122 | PARTIR | Tiene tres objetivos, saltar la cuenta con contraseña, rechazar bajas e inexistentes, y reenviar. |
| C-123 | CORREGIR | Se prueba sola, pero su política de `--produccion` choca con la de C-124 y con el plan AD-215. |
| C-124 | CORREGIR | Objetivo único, pero un escenario no se puede automatizar. |
| C-125 | PARTIR | Junta el despliegue con los privilegios de la app y con Q24, que son historias propias. |
| C-129 | CORREGIR | Es la base correcta de la tabla, con errores menores de datos. |
| C-130 | FUSIONAR (queda como base de la función `activar_cuenta`) | Prueba la misma función que C-131, con rol Profesor y sin pantalla. |
| C-131 | PARTIR | Mezcla la función, los privilegios del rol y el cierre de sesiones, que son tres revisiones distintas. |
| C-132 | FUSIONAR (queda como base de C-134) | Los dos describen cómo las rutas públicas nuevas cumplen las guardas del Back, y juntas siguen siendo chicas. |
| C-133 | PARTIR | Une respuestas uniformes, costo constante del hash, el límite del ingreso y el efecto de abrir sesión, y la mitad repite al ingreso existente. |
| C-134 | FUSIONAR en C-132 | Con tres escenarios útiles no justifica una historia. |
| C-135 | CORREGIR | Es la definición correcta de Q24, y es la única de las cuatro. |
| C-139 | MOVER_A_DESPUES | Existe solo si se elige (b) o (c), y el Input pide que Jefferson pase los enlaces. |
| C-140 | MOVER_A_DESPUES | Es una guarda de C-139 y no se prueba sin ella. |
| C-141 | MOVER_A_DESPUES | Choca con la decisión abierta D-47 y D-51 sobre mostrar profesores a la coordinación. |
| C-142 | MOVER_A_DESPUES | Es el reenvío de C-139 y su escenario del 409 contradice el reemplazo de F-10. |
| C-143 | FUSIONAR en C-141 (diferida) | Es el subconjunto de solo lectura de C-141 y comparte ruta. |
| C-144 | MOVER_A_DESPUES | Solo aplica a la alternativa (b) y su caché y registros ya los prueba F-05. |

### Lente de verificabilidad

| ID | Veredicto | Razón corta |
| --- | --- | --- |
| C-109 | CORREGIR | La Base dice que la ruta 26 «lee la tabla nueva», lo que contradice AD-208 y AD-209 (sin SELECT para `abet_app`). |
| C-110 | CORREGIR (y PARTIR) | El primer escenario es verificable (200 con `{"correo","rol"}`, cookies reales, fila Argon2id, `usado_en`, fila en `acceso.sesion`). |
| C-111 | CORREGIR | Propone un 400 que la API no usa. |
| C-112 | CORREGIR | La tabla de estados da tres textos distintos (vencido, usado y desconocido con 404), lo que choca con C-133 (mensaje único) y con la ruta 26. |
| C-113 | CORREGIR | Funciona como escenario de API (reemplazo y cierre de sesiones). |
| C-114 | FUSIONAR con C-133 | El 401 único, el 429 y el reinicio por sesión nueva ya existen y tienen pruebas. |
| C-115 | CORREGIR | El cambio de texto es verificable y barato, pero el segundo escenario (401 idéntico para una cuenta sin contraseña) repite BR-ACCESO-04 ya probado. |
| C-119 | CORREGIR | Usa `vence_en` (el resto del esquema usa `expira_en`). |
| C-120 | PARTIR | El archivo de programación real exige las columnas `periodo`, `asignatura`, `seccion` y `correo`, y el escenario trae solo `correo`. |
| C-121 | CORREGIR | El título promete que los enlaces no quedan pendientes si falla la escritura de archivos, pero el único escenario falla antes de conectar. |
| C-122 | CORREGIR | La bandera se llama `--incluir-con-clave` y el plan dice `--tambien-con-clave`. |
| C-123 | CORREGIR | `--rama principal` y `--rama develop` van a Neon real, así que «el enlace del archivo empieza con la URL de Production» no se puede probar sin SSH. |
| C-124 | CORREGIR | El cuarto escenario compara con `herramientas_neon/asignar_claves.py`, que está fuera de git y no existe en CI. |
| C-125 | PARTIR | Mezcla tres asuntos. |
| C-129 | CORREGIR | Es la historia más verificable, con SQLSTATE y restricciones. |
| C-130 | CORREGIR | El Antecedente usa 2026-12-10 a 2026-12-17 con «la hora de la base dentro de la vigencia», que `clock_timestamp()` no permite fijar y que se vence el 2026-12-17. |
| C-131 | CORREGIR | La comprobación solo menciona una función y AD-209 tiene otra (`consultar_enlace`). |
| C-132 | CORREGIR | Casi todo es verificable (OpenAPI sin parámetros, 422 genérico, `no-store`, formato de `registrar_falla`). |
| C-133 | CORREGIR | El escenario «no abre sesión y no levanta el bloqueo» depende de una decisión pendiente, y un escenario condicional no se automatiza (AD-212 decide abrir la sesión). |
| C-134 | CORREGIR | Los escenarios 4, 5 y 6 inventan rutas (`/pendientes`, `/reenviar`, `/enlaces`) que no existen y piden «que la prueba falle», lo que una prueba que pasa no puede afirmar. |
| C-135 | CORREGIR | Q24 es comprobable con 0 filas o con una fila por motivo. |
| C-139 | MOVER_A_DESPUES | Depende de elegir (b) o (c), y AD-204 elige (a). |
| C-140 | MOVER_A_DESPUES | Cita BR-ACCESO-10 para el 403 único, que es BR-ACCESO-08. |
| C-141 | MOVER_A_DESPUES | Choca con BR-AVANCE-05 (D-47 y D-51, no verificado aquí). |
| C-142 | MOVER_A_DESPUES | El 409 «El profesor ya activó su cuenta.» contradice AD-214 (el enlace reemplaza la contraseña). |
| C-143 | FUSIONAR con C-141 (y MOVER_A_DESPUES) | «404 o 405» no es un resultado único, y bajo (b) o (c) se absorbe en C-141. |
| C-144 | MOVER_A_DESPUES | Existe solo bajo (b) o (c). |

### Lente de la carga en nombre del profesor

| ID | Veredicto | Razón corta |
| --- | --- | --- |
| C-160 | CORREGIR | La necesidad es real, porque la activación por enlace cierra el único camino con el que Jefferson sube hoy el export de otra persona, pero no es una historia de código. |
| C-161 | FUSIONAR con C-160 y MOVER_A_DESPUES para la columna `subida_con` | La atribución es la consecuencia de la alternativa elegida en C-160 y se decide en la misma D-87. |

### Crítico de arquitectura

Veredictos del crítico sobre AD-204 a AD-219 y sobre las decisiones nuevas AD-220 a AD-232 que propone.

| AD | Veredicto | Razón corta |
| --- | --- | --- |
| AD-204 | SE_SOSTIENE | El Input dice «un enlace personal que yo le paso». |
| AD-205 | SE_SOSTIENE con ajustes | `codigo_acceso` fija 10 minutos y 5 intentos por CHECK, otra amenaza. |
| AD-206 | SE_SOSTIENE | 256 bits de entropía hacen inútil un hash lento o un HMAC, y la herramienta no conoce `SESION_SECRETO`. |
| AD-207 | SE_SOSTIENE | El índice único parcial no puede usar `now()`, así que un vencido sigue «pendiente» hasta que se anule, y la herramienta lo anula al generar otro. |
| AD-208 | CAMBIAR | Tres fallas. |
| AD-209 | SE_SOSTIENE con cambio de firma | Evita dar SELECT de la tabla a la app. |
| AD-210 | DUDOSA | El fragmento sí queda fuera de los registros de Vercel y de la cabecera Referer. |
| AD-211 | SE_SOSTIENE | El middleware ya pone `Cache-Control: no-store` a toda respuesta de `/api/`, así que la cabecera es una prueba más que un cambio. |
| AD-212 | SE_SOSTIENE con dos condiciones | El enlace prueba el correo y la sesión nueva reinicia la serie de BR-ACCESO-05 por su regla actual. |
| AD-213 | CAMBIAR | El 422 se sostiene, porque el proyecto usa 422 con su propio detalle en 21 lugares y ningún 400, y C-111 propone 400 sin razón. |
| AD-214 | SE_SOSTIENE | Es el único camino para sacar de circulación las 5 contraseñas reales que Jefferson conoce. |
| AD-215 | SE_SOSTIENE con un cambio | La regla CLAVES_DOMINIO pasa a rechazar todo correo real en cualquier marca. |
| AD-216 | SE_SOSTIENE con ajustes | `datos_reales/` existe hoy con modo 755, así que la herramienta debe crear la carpeta de la corrida con 700 y comprobarlo, y buscar `.git` en todo ancestro (la raíz `ABET_SIS_MED` no es repo, pero `wt/*` sí). |
| AD-217 | SE_SOSTIENE ampliada | Una baja posterior al enlace no lo anula, y una reactivación por `cargar_programacion.py` lo revive si sigue vigente. |
| AD-218 | SE_SOSTIENE con un guion nuevo | `migrar_017.sh` tiene V1_17 escrito en la comprobación de la ref, en `DESDE_PASO=3` y en las consultas del paso 4, así que hace falta `migrar_018.sh`. |
| AD-219 | CAMBIAR (completar) | El orden real tiene más pasos. |
| AD-220 (nueva) | Propuesta | El hash guardado deja de servir para activar, igual que hoy el hash de `acceso.sesion` no sirve para entrar. |
| AD-221 (nueva) | Propuesta | `ALTER DEFAULT PRIVILEGES IN SCHEMA abet` no quita el EXECUTE global de PUBLIC y ni siquiera cubre `acceso`. |
| AD-222 (nueva) | Propuesta | Hoy el respaldo vuelca los datos de toda tabla de `acceso` salvo cuatro, y la comprobación del mismo guion exige que la tabla excluida llegue sin datos. |
| AD-223 (nueva) | Propuesta | Con Flyway en Neon, el dueño es el usuario de `NEON_DB_USER`, miembro de `neon_superuser`, así que un descuido corre con mucho privilegio. |
| AD-224 (nueva) | Propuesta, rechaza la propuesta de C-133 | C-133 pide hashear con cualquier token para igualar tiempos, pero las rutas no reciben correo y el tiempo solo revelaría si un token de 256 bits existe. |
| AD-225 (nueva) | Propuesta | Hoy cualquier fragmento desconocido con sesión cae a la pantalla de llegada y sin sesión muestra P1. |
| AD-226 (nueva) | Propuesta | El fragmento no viaja en Referer por norma, así que la primera es defensa barata. |
| AD-227 (nueva) | Propuesta, rechaza el mensaje único de C-133 | Distinguir vencido de usado solo lo ve quien tiene el token, y orienta al profesor. |
| AD-228 (nueva) | Propuesta | Las candidatas usan dos nombres para la columna, la ruta y la bandera |
| AD-229 (nueva) | Propuesta | Mide cuántas contraseñas que Jefferson conoce siguen vivas, sin tabla ni columna nueva |
| AD-230 (nueva) | Propuesta | `datos_reales/` es 755 y nada borra hoy los archivos con tokens, que además entran a las copias de la Mac |
| AD-231 (nueva) | Propuesta | El Director de Ambiental es la quinta cuenta real con contraseña asignada por Jefferson, y la pantalla de llegada ya distingue el rol |
| AD-232 (nueva) | Propuesta | Dos copias que ya difieren no se pueden mantener iguales con una prueba de encabezados (C-124) |

### Nombres descartados

Los nombres de la primera columna aparecen en las candidatas y en el plan previo y la síntesis los reemplaza por los de la segunda.

| Nombre descartado | Nombre que rige | Razón |
| --- | --- | --- |
| `vence_en` | `expira_en` | Es el nombre de `acceso.sesion` y el que usan el plan y la seguridad |
| `/api/activaciones` y `/api/activaciones/consulta` | `/api/activacion` y `/api/activacion/consulta` | Un solo nombre de ruta, en singular, y las rutas 26 y 27 |
| `--tambien-con-clave` | `--incluir-con-clave` | Un solo nombre de bandera |
| `ENLACES_DOMINIO` y `--produccion` | Ninguno | La herramienta nueva no tiene regla de dominio ni bandera de correos reales. La marca de entorno y `--confirmo-principal` bastan |
| `acceso.activar_cuenta(p_hash_token char(64), …)` | `acceso.activar_cuenta(p_token text, p_hash_clave text)` | La función recibe el token y calcula el hash adentro, porque un hash expuesto sería una credencial |
| 404 distinto de 410 | Un 410 único con `ENLACE_NO_SIRVE` | J-125, con la alternativa del crítico escrita |
| Tope de 30 días y contraseña de 10 a 128 | Tope de 14 días y contraseña de 15 a 128 | D-86 y J-121 |

## Decisiones resueltas por la auditoría

### Votos y resolución de los choques

| Tema | Votos | Resolución |
| --- | --- | --- |
| Quién genera los enlaces | Las cinco, Jefferson con la herramienta | D-83, Jefferson con `db/herramientas/generar_enlaces.py`. La coordinación queda diferida |
| Historias de la coordinación C-139 a C-144 | Necesidad REFUTADA (139, 140, 142, 144), tamaño y verificabilidad MOVER_A_DESPUES | MOVER_A_DESPUES (épica diferida), porque la necesidad existe si un día la coordinación emite enlaces con una función propia y su rastro `generado_por` |
| Tope de vigencia | Necesidad 14, crítico 14, verificabilidad 30 | 14 días de tope en `ck_enlace_activacion_vigencia` y 7 por defecto |
| Respuesta al enlace que no sirve | Necesidad, tamaño y verificabilidad, un 410 único. Crítico, 404 y 410 distintos | Un 410 único con `ENLACE_NO_SIRVE` en las rutas 26 y 27, con un texto que cubre al que ya activó. El crítico queda como alternativa de J-125 |
| Largo de la contraseña | Plan y verificabilidad 10 a 128, crítico 12 o 15 (NIST SP 800-63B-4 pide 15 para una contraseña que es el único factor) | D-86, valor provisional 15 a 128 y distinta del correo. El cliente puede bajarlo |
| Bandera para cuentas con contraseña | Crítico y necesidad `--incluir-con-clave`, verificabilidad `--tambien-con-clave` | `--incluir-con-clave` |
| Confirmación de la principal | Tamaño, `--confirmo-principal` más `--produccion`. Verificabilidad, solo `--confirmo-principal` | Solo `--confirmo-principal`. La herramienta nueva no tiene `--produccion` ni la regla `ENLACES_DOMINIO` |
| Q24 | Necesidad REFUTADA y propone una informativa. Tamaño, crítico y verificabilidad la conservan | Q24 control de ceros con dos motivos (C-135 y AD-217) y Q25 informativa (AD-229, C-147), como Q15 |
| Firma de las funciones | Crítico y verificabilidad, el token y no el hash | `acceso.consultar_enlace(p_token text)` devuelve el correo o NULL, `acceso.activar_cuenta(p_token text, p_hash_clave text)` devuelve el `usuario_id` o NULL |
| C-114 | Necesidad FUSIONAR, tamaño REFUTADA, verificabilidad FUSIONAR | Sin historia propia. Sus dos escenarios útiles pasan a US-163 y US-164 |
| C-113 | Las cuatro la suben a P1 | US-165, P1 |
| Carga en nombre del profesor (C-160 y C-161) | Lente de la carga, CORREGIR y FUSIONAR, sin código | D-87 con valor provisional y una nota de procedimiento. `abet.carga.subida_con` pasa a MOVER_A_DESPUES |

### Decisiones abiertas con valor provisional

| ID | Tipo | Pregunta | Valor provisional | Alternativas |
| --- | --- | --- | --- | --- |
| D-83 | Cliente | ¿Quién genera los enlaces? | Jefferson con la herramienta, escribiendo en Neon solo desde el Windows | La coordinación desde la app, diferida, con función emisora propia y `generado_por` |
| D-84 | Cliente | ¿Se borra, pasada una fecha, la contraseña de quien no activó? | No. La contraseña vieja sigue hasta que se use un enlace | Borrarla en una fecha que fije el cliente |
| D-85 | Cliente | ¿Qué dice la app a quien necesita un enlace nuevo? | P1 manda a la coordinación de la carrera, que lo pide, y el 410 manda a responder al correo que trajo el enlace | Un solo canal |
| D-86 | Cliente | ¿Cuál es el largo mínimo de la contraseña? | 15, como pide NIST SP 800-63B-4 para una contraseña que es el único factor, con 128 de máximo y distinta del correo | 10 o 12 |
| D-87 | Cliente | Cuando los profesores escriben su propia contraseña, ¿con qué cuenta queda registrada la carga que Jefferson sube con el export que le pasa la coordinación? | Primero, el profesor sube tras activar (opción d). Si el enlace todavía no se envió, Jefferson sube con la cuenta del profesor antes de enviarlo (opción e, transitoria). Si el profesor ya activó y no puede subir, Jefferson usa `python -m abet_carga cargar … --correo <profesor>` desde el Windows (opción a), que hoy pide instalar dependencias con permiso de Jefferson. En (a) y (e) Jefferson anota fuera de git el `carga_id`, la fecha y el correo, porque `abet.carga.subida_por` y la hoja «Constancia» del R-17 dirán el profesor | (b) cuenta COORDINADOR de Jefferson con filas en `acceso.docente_seccion`, la peor según la lente de la carga. (c) el Director sube sin fila, que cambia D-11, BR-ACCESO-08 y BR-ACCESO-17 |
| J-121 | Técnica | ¿Cuánto dura un enlace y cuántas veces sirve? | 7 días por defecto, tope de 14 en la base, un solo uso y un solo pendiente por cuenta. Un enlace nuevo anula los pendientes en la misma transacción | 30 días de tope |
| J-122 | Técnica | ¿Qué guarda la base del token? | Solo su SHA-256 en hexadecimal. Las funciones reciben el token y calculan el hash adentro | Recibir el hash (descartado por el crítico) |
| J-123 | Técnica | ¿Qué pasa con quien ya tiene contraseña? | Recibe enlace solo con `--incluir-con-clave`. Su contraseña vieja vale hasta que use el enlace, que la reemplaza y cierra sus sesiones | Rechazar a quien ya tiene contraseña |
| J-124 | Técnica | ¿Cómo se reenvía un enlace vencido? | Jefferson vuelve a correr la herramienta con ese correo. La corrida anula el pendiente y crea otro | Una ruta de reenvío en la app, diferida |
| J-125 | Técnica | ¿Cómo responde la app a un enlace que no sirve? | Un 410 único con `ENLACE_NO_SIRVE` en las rutas 26 y 27 | 404 para desconocido y 410 con un texto para vencido y otro para usado (crítico, AD-227) |

### Decisiones de arquitectura, con el veredicto del crítico y lo que se aplica

- AD-204 SE_SOSTIENE. AD-205 SE_SOSTIENE con ajustes (`expira_en`, tope 14, `ck_enlace_activacion_uso`). AD-206 SE_SOSTIENE con la prueba de igualdad de SHA-256. AD-207 SE_SOSTIENE. AD-208 CAMBIAR, se aplica AD-220, AD-221 y AD-223. AD-209 SE_SOSTIENE con firma por token y devuelve el correo o NULL. AD-210 DUDOSA, se aplica AD-225 y el riesgo del historial global queda escrito. AD-211 SE_SOSTIENE con `/api/activacion`. AD-212 SE_SOSTIENE con una transacción y el cierre de la sesión previa del navegador. AD-213 CAMBIAR, se aplica D-86 y la validación en la ruta con detalle propio (`Field(max_length=1024)` como el ingreso). AD-214 SE_SOSTIENE con `--incluir-con-clave`. AD-215 SE_SOSTIENE, se aplica AD-232. AD-216 SE_SOSTIENE con ajustes, se aplica AD-230. AD-217 SE_SOSTIENE ampliada (dos motivos). AD-218 SE_SOSTIENE con `herramientas_neon/migrar_018.sh`. AD-219 CAMBIAR, el orden completo es V1_18 en develop, Back en develop, Front en develop, humo local, V1_18 en la principal, Back en Production, Front en Production y recién después `generar_enlaces.py` en la principal.
- AD-220 a AD-232 del crítico se aplican, salvo AD-227, que queda como alternativa de J-125 (se aplica el 410 único).
- AD-233 (líder). Las rutas viven en `app/rutas/activacion.py` y su lógica en `app/activacion.py`, que reutiliza `app/sesion.py` sin cambiar el ingreso.
- AD-234 (líder). La prueba de dos usos simultáneos usa dos conexiones de psycopg. La primera bloquea la fila dentro de una transacción abierta y la segunda corre en un hilo, que debe recibir NULL después del COMMIT de la primera (riesgo del crítico sobre `dblink`).
- AD-235 (líder). El humo local usa `scripts/api_local.sh --sin-https` en el puerto 8000 y Vite en 5173, nunca 8765 ni 5183, que usa la demostración de la sesión madre.

### Riesgos que quedan escritos en el plan

Safe Links de Microsoft reescribe la dirección con el fragmento y la ve Microsoft, aunque abrir el enlace no lo gasta, porque la consulta no escribe (escenario «Abrir el enlace no lo gasta»). Las rutas públicas no tienen límite de peticiones, pero la consulta cuesta un índice y el Argon2id solo corre con un enlace vigente. Un registro de sentencias de Neon guardaría el token como parámetro si alguien lo activa. Copiar develop desde la principal traería enlaces pendientes a la vista previa. Reactivar una cuenta dada de baja revive su enlace vigente, y Q24 lo muestra. Los archivos de enlaces entran a Time Machine hasta que `--limpiar` los borra. `replaceState` no borra la visita del historial global del navegador. El texto nuevo de P1 cambia lo que ven los profesores de Química en la vista previa congelada hasta el 12-12.

## Lista final de historias

| US | P | Título | Base y candidatas absorbidas | Archivo `.feature` (en `aceptacion/`) |
| --- | --- | --- | --- | --- |
| US-157 | P1 | La base guarda el enlace con solo el hash del token | C-129, más los escenarios 3 y 4 de C-119, la prueba de que Python y PostgreSQL dan el mismo SHA-256 (AD-206) y el arreglo del hash H4 (tamaño) | `base_enlace.feature` |
| US-158 | P1 | La base dice si un enlace sirve sin dar lectura de la tabla | C-150 y la Base de C-109 | `base_enlace.feature` |
| US-159 | P1 | La activación cambia la contraseña y gasta el enlace en una sola operación | C-130, la función de C-131, el doble envío de C-110, AD-220 y AD-223 | `base_enlace.feature` |
| US-160 | P1 | Solo la aplicación ejecuta las funciones nuevas y nadie lee los hashes | Privilegios y bloque DO de C-131, escenario 4 de C-125, AD-221 y AD-222 | `privilegios_y_controles.feature` |
| US-161 | P1 | Las rutas 26 y 27 son públicas y no dejan rastro del token | C-132 y C-134 (lista pública de seis rutas, sin sesión, sin Set-Cookie ante un token desconocido) | `rutas_publicas.feature` |
| US-162 | P1 | El profesor abre su enlace y ve la pantalla Activar cuenta | C-109, la pantalla de C-112, C-156, la parte del Front de C-157, AD-225 y AD-226 | `pantalla_activar.feature` |
| US-163 | P1 | El profesor escribe su contraseña, activa la cuenta y entra | C-110, C-111, la sesión que reinicia la serie (C-114 y C-133), la llegada de la cuenta COORDINADOR (C-145 y C-152), AD-212, AD-224 y D-86 | `activar_y_entrar.feature` |
| US-164 | P1 | Un enlace vencido, usado, anulado o desconocido no sirve y lo dice igual | Escenarios 1 a 5 de C-133, el contrato de C-112, el «no suma intentos» de C-114 y J-125 | `enlace_que_no_sirve.feature` |
| US-165 | P1 | El enlace reemplaza la contraseña que la persona ya tenía | C-113, el cierre de sesiones de C-131, la contraseña vieja de C-133 y C-145 escenario 3 | `reemplazo.feature` |
| US-166 | P2 | P1 orienta a quien no tiene contraseña | C-115 y D-85 | `ingreso_orienta.feature` |
| US-167 | P1 | Jefferson genera los enlaces de una lista con una corrida en seco | C-119, la corrida en seco, `--correos` y los argumentos inválidos de C-120, los escenarios 1 a 4 de C-122, la parte de la herramienta de C-145 y C-152 (COORDINADOR), el estado por cuenta de C-153 en la corrida en seco y AD-231 | `generar_enlaces.feature` |
| US-168 | P1 | Los enlaces quedan en archivos fuera de git, con su mensaje, y se limpian | C-121, C-154, C-158 (nombre nulo y falla al escribir), AD-216 y AD-230 | `archivos_de_enlaces.feature` |
| US-169 | P1 | La herramienta respeta la marca de entorno, la dirección de cada rama y la confirmación de la principal | C-123 | `entorno_y_ramas.feature` |
| US-170 | P1 | Jefferson reenvía un enlace vencido o perdido | Escenarios 5 y 6 de C-122, el reenvío de C-112 y de C-130, J-124 | `reenvio.feature` |
| US-171 | P2 | `asignar_claves.py` queda solo para cuentas de prueba | C-124, AD-215 y AD-232 | `asignar_claves_de_prueba.feature` |
| US-172 | P2 | Q24 vigila los enlaces y Q25 cuenta las contraseñas que Jefferson aún conoce | C-135, los escenarios Q24 de C-125, C-147, AD-217 y AD-229 | `privilegios_y_controles.feature` |
| US-173 | P1 | V1_18 llega a las dos ramas de Neon y la publicación sigue su orden | Escenarios 1 a 3 de C-125, la parte del orden de C-146 y C-151, AD-218 y AD-219. Verificación manual con `herramientas_neon/migrar_018.sh`, sin escenario automático contra Neon | `migracion_y_publicacion.feature` |
| US-174 | P1 | Un humo recorre el enlace de punta a punta en local | C-146, C-151 y C-155, en local con `scripts/api_local.sh --sin-https` y Vite en 5173, más la comprobación sin claves de Production | `humo_activacion.feature` |

Diferidas (MOVER_A_DESPUES): C-139, C-140, C-141 con C-143, C-142, C-144 (épica de la coordinación), las fuentes `--programacion` y `--periodo` de C-120 y la columna `abet.carga.subida_con` de C-161.
Sin historia: C-114 (absorbida), C-160 (pasa a D-87 y a una nota de procedimiento), C-159 (lista de pruebas existentes que cambian, va al plan).
IDs de candidata sin uso: C-148 y C-149.

