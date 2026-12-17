# Feature Specification: Activación de la cuenta por enlace personal

**Feature Branch**: `docs/018-activacion-por-enlace` del Back (spec), nacida de `develop`, con la implementación en `feat/018-activacion-por-enlace` del Back y del Front desde `develop` después de la aprobación
**Created**: 2026-12-09
**Status**: Aprobada con el merge del PR #100 del 2026-12-09 y publicada en Production con la versión 0.7.0 el mismo día, con las historias P1 y P2 implementadas en `feat/018-activacion-por-enlace` del Back y del Front. La auditoría de `revision-historias.md` cerró las historias, y Jefferson sigue decidiendo D-83 a D-87 y J-121 a J-125, que se le informan en T003
**Input**: Jefferson, el 2026-12-09. «quiero que cada profesor active su cuenta y escriba su propia contraseña desde un enlace personal que yo le paso. Hoy yo les asigno la contraseña con `herramientas_neon/asignar_claves.py`, y eso tiene que cambiar.» La auditoría debe resolver quién genera los enlaces, cuánto dura un enlace y que sirva una sola vez, que en la base quede solo un hash del token, qué pasa con un profesor que ya tiene contraseña y cómo se reenvía un enlace vencido. «El sistema no envía correos. Deja los enlaces y un texto de mensaje por profesor en archivos fuera de git, y los envío yo.»

## Épica

> **EP-18. Activación de la cuenta por enlace personal (propuesta).** Cada profesor autorizado activa su cuenta y escribe su propia contraseña desde un enlace personal de un solo uso que Jefferson le envía por correo. Quien ya tiene una contraseña asignada, como las 5 cuentas reales de Production, la reemplaza con el mismo enlace y sus sesiones abiertas se cierran. Jefferson deja de conocer y de escribir las contraseñas de las personas reales. La base guarda solo el hash del token del enlace, que nace en la Mac de Jefferson, y el hash de la contraseña, y dos funciones del dueño consultan y gastan el enlace sin dar a `abet_app` lectura de la tabla ni escritura de las credenciales. Dos rutas públicas nuevas y una pantalla nueva, P11 «Activar cuenta», recorren el camino. Una herramienta nueva, `generar_enlaces.py`, genera los enlaces y deja en archivos fuera de git el enlace y el mensaje de cada profesor, y el sistema no envía ningún correo. La generación de enlaces desde la app por la coordinación queda diferida.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` (`docente410`, `docente411` y `coordinacion`), el dominio reservado `ejemplo.test` para el papel de un correo real y contraseñas de ejemplo que no sirven en ningún entorno. Las horas de los escenarios son relativas a la hora de la base, nunca fechas fijas, y una fila que fija `usado_en` fija también `creado_en`. Las cuentas reales de Production solo aparecen como conteo (5 cuentas activas). Toda escritura en Neon corre desde el Windows de Jefferson (`ssh windows-worker`), y las corridas automáticas de la herramienta usan `--local` contra un clúster desechable.

Prefijos e identificadores. La épica continúa la numeración (EP-18). Las historias siguen desde US-157, porque la spec 017 llega a US-156, y las candidatas son C-109 a C-161. Las decisiones de la carrera siguen desde D-83, las de Jefferson desde J-121 y las del crítico y del líder son AD-204 a AD-235. Los requisitos siguen desde FR-062 y los criterios desde SC-035. Las reglas nuevas de la spec viva son BR-ACCESO-21 a BR-ACCESO-26 en `specs/features/acceso/acceso.spec.md`, con cambios fechados de BR-ACCESO-10, BR-ACCESO-16 y BR-ACCESO-19. Nacen las rutas 26 y 27, cuya sección del contrato del Front es la 21, porque la spec 011 (PR #89 del Back y #69 del Front) reserva las rutas 23 a 25, la sección 17, P9, P10 y J-114. La migración es V1_18, los controles son Q24 y Q25, la pantalla es P11 y el ADR del Front es ADR-014.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `db/migration/V1_18__enlace_de_activacion.sql` (nuevo) | La tabla `acceso.enlace_activacion` con sus restricciones y su índice parcial, y las funciones `acceso.consultar_enlace(text)` y `acceso.activar_cuenta(text, text)`, con `REVOKE … FROM PUBLIC` y el EXECUTE de `abet_app` si el rol existe | V1_09 a V1_17 y las demás tablas de `acceso` |
| `db/plataforma/neon/crear_rol_app.sql` y `crear_roles_lectura.sql` | La concesión de EXECUTE de las dos funciones a `abet_app` y sus comprobaciones de que ni PUBLIC ni los roles de lectura ejecutan una función `SECURITY DEFINER` de `abet` ni de `acceso` | Las listas de INSERT y UPDATE por columna de `abet_app` |
| `db/pruebas/pruebas.sql`, `probar_rol_app.sql` y `db/plataforma/neon/controles_neon.sql` | Q24 y Q25, casos de privilegios en los N libres a continuación de N08 y el mensaje final de los controles | Q01 a Q23 |
| `db/herramientas/respaldar_neon.sh` | `enlace_activacion` entra a `ACCESO_SIN_DATOS` | El resto del respaldo |
| `db/herramientas/generar_enlaces.py` y `generar_enlaces.sql` (nuevos) | La herramienta de enlaces | `cargar_programacion.py` y el resto de las herramientas |
| `db/herramientas/asignar_claves.py` y `asignar_claves.sql` | La regla `CLAVES_DOMINIO` rechaza todo correo que no sea `@example.invalid` con cualquier marca, y la bandera de correos reales de la spec 016 deja de existir | El camino por el Windows y `--archivo-claves` |
| `app/activacion.py` y `app/rutas/activacion.py` (nuevos), `app/main.py` | Las rutas 26 y 27, públicas, con su registro en `crear_app()` | `app/sesion.py`, el ingreso y el límite de intentos |
| `tests/rutas_registradas.py` y `tests/test_rutas_protegidas.py` | `PUBLICAS` pasa de cuatro a seis rutas | El recorrido de las demás rutas |
| `tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py` | Se reescribe para la regla nueva | Las otras pruebas de asignación |
| `src/pantallas/ActivarCuenta.tsx` (nuevo), `src/App.tsx`, `src/servicios/api.ts` y `vercel.json` del Front | P11, la lectura del fragmento, las funciones `consultarEnlace` y `activarCuenta` y las cabeceras `Referrer-Policy` y `Content-Security-Policy` | La ruta 2, el menú y el resto de las pantallas |
| `src/pantallas/Ingreso.tsx` y `tests/spec013/arreglos_de_pantalla.test.tsx` | El texto de orientación de P1 | El formulario, los rótulos y el orden de foco |
| `specs/features/acceso/acceso.spec.md` y `specs/README.md` | BR-ACCESO-21 a BR-ACCESO-26 y los cambios fechados | BR-ACCESO-01 a BR-ACCESO-20 |
| Rutas 1 a 22 | Nada | Sus claves y sus errores |

## Clarifications

### Session 2026-12-09

- Q: ¿Quién genera los enlaces? → A: Jefferson, con `db/herramientas/generar_enlaces.py`, escribiendo en Neon solo desde el Windows. Las cinco auditorías coinciden, porque el Input dice «un enlace personal que yo le paso», porque generar desde la app obliga a que `abet_app` escriba en `acceso` y a que el token pase por el navegador de la coordinación, y porque con la herramienta el token nace en la Mac y a la base solo llega su hash. La coordinación queda diferida (D-83).
- Q: ¿Por qué las historias de la coordinación (C-139 a C-144) pasan a «después»? → A: La lente de necesidad las refuta porque el Input solo las permite, y las de tamaño y verificabilidad las mueven a una épica diferida. La necesidad existe si un día la coordinación emite enlaces con una función propia y su rastro `generado_por`, que esta spec no construye.
- Q: ¿Cuánto dura un enlace y cuántas veces sirve? → A: 7 días por omisión y un tope de 14 en la base, un solo uso y un solo pendiente por cuenta. Un enlace nuevo anula los pendientes en la misma transacción. Las lentes de necesidad y del crítico piden 14 de tope, y la de verificabilidad pedía 30, que no se aplica (J-121).
- Q: ¿Qué guarda la base del token? → A: Solo su SHA-256 en hexadecimal. Las funciones reciben el token y calculan el hash adentro, porque un hash expuesto se vuelve una credencial para quien lea una copia de la base, y el respaldo de Neon vuelca toda tabla de `acceso` que no esté en `ACCESO_SIN_DATOS` (J-122, AD-220).
- Q: ¿Qué pasa con quien ya tiene contraseña? → A: Recibe enlace solo con `--incluir-con-clave`. Su contraseña vieja vale hasta que alguien use el enlace, que la reemplaza y cierra sus sesiones. Hoy las 5 cuentas reales de Production tienen una contraseña asignada por Jefferson, así que este es el caso central del lanzamiento y la historia sube a P1 (US-165, J-123, D-84).
- Q: ¿Cómo se reenvía un enlace vencido? → A: Jefferson vuelve a correr la herramienta con ese correo. La corrida anula el pendiente y crea otro en una sola transacción. Una ruta de reenvío en la app queda diferida (J-124).
- Q: ¿Cómo responde la app a un enlace que no sirve? → A: Con un 410 único y el mismo texto, `ENLACE_NO_SIRVE`, en las rutas 26 y 27, que cubre también al que ya activó. El crítico propone 404 para el desconocido y 410 con un texto distinto para vencido y usado (AD-227), que queda como alternativa de J-125 porque revelaría que un token existió (J-125).
- Q: ¿Qué largo tiene la contraseña? → A: De 15 a 128 caracteres y distinta del correo, como pide NIST SP 800-63B-4 para una contraseña que es el único factor. El plan y la lente de verificabilidad proponían de 10 a 128, y el cliente puede bajar el mínimo (D-86).
- Q: ¿Cómo prueba la herramienta el camino por el Windows sin tocar Neon? → A: Las corridas automáticas usan `--local` contra un clúster desechable, y el camino por el Windows se prueba con un doble de `subprocess.run` que rechaza todo programa distinto de `ssh` y comprueba que las claves viajen por la entrada estándar y que ni el token ni una clave estén en los argumentos.
- Q: ¿Con qué cuenta queda registrada la carga que Jefferson sube con el export que le pasa la coordinación cuando los profesores ya escriben su propia contraseña? → A: Primero, el profesor sube tras activar. Si el enlace todavía no se envió, Jefferson sube con la cuenta del profesor antes de enviarlo. Si el profesor ya activó y no puede subir, Jefferson usa `python -m abet_carga cargar … --correo <profesor>` desde el Windows, que hoy pide instalar dependencias con permiso suyo. La columna `abet.carga.subida_con` pasa a «después» (D-87).
- Q: ¿Cuándo entra cada prioridad dado que `develop` está congelada hasta el 2026-12-12? → A: La spec y el código de las P1 se escriben y prueban en sus ramas. El texto nuevo de P1 (US-166) cambia lo que ven los profesores de Química en la vista previa, y por eso es P2 y se informa a Jefferson antes de fusionarlo. Ya no se le pregunta, se le informa.

## User Scenarios & Testing *(mandatory)*

### US-157: La base guarda el enlace con solo el hash del token (Priority: P1)

Como administrador técnico, quiero que la base guarde solo el hash del token de cada enlace, con una vigencia acotada y un solo enlace pendiente por cuenta, para que nadie pueda leer un token de la base ni dejar dos enlaces vivos.

**Why this priority**: Todas las demás historias leen o escriben esta tabla. Sin ella no hay enlace que consultar ni gastar, y guardar el hash y no el token es la regla 4 de esta spec.

**Independent Test**: Sobre una base en V1_17, V1_18 crea `acceso.enlace_activacion` vacía. Un INSERT del enlace de `docente410@example.invalid` con el SHA-256 de un token entra con vigencia de 7 días por omisión. Un INSERT con el token en claro viola `ck_enlace_activacion_token`, un segundo pendiente de la misma cuenta viola `uq_enlace_activacion_pendiente`, una vigencia de 14 días y 1 segundo viola `ck_enlace_activacion_vigencia` y un uso fuera de la vigencia viola `ck_enlace_activacion_uso`. El SHA-256 de Python y el de PostgreSQL dan el mismo resultado.

**Base**: `acceso.enlace_activacion` con sus restricciones y el índice parcial, `db/migration/V1_18__enlace_de_activacion.sql`, `db/pruebas/pruebas.sql`, AD-205, AD-206, AD-207, J-121, J-122, BR-ACCESO-21.

**Pantalla**: Ninguna. Una migración y sus pruebas.

**Acceptance Scenarios** (`base_enlace.feature`, 13 escenarios): un enlace con hash de 64 caracteres hexadecimales entra con vigencia de 7 días por omisión; un token en claro no entra como hash; un hash que no tiene 64 minúsculas hexadecimales no entra; el mismo hash no se repite ni entre cuentas distintas; una cuenta no tiene dos enlaces pendientes; un enlace usado o anulado deja lugar a uno nuevo; la vigencia tiene un tope de 14 días y no se invierte; un enlace no se marca como usado fuera de su vigencia; un enlace no se marca como usado y anulado a la vez; un enlace no se anula antes de crearse; un enlace de una cuenta que no existe no entra; la tabla no tiene columna de token ni de contacto y sus comentarios lo dicen; el SHA-256 de Python y el de PostgreSQL coinciden.

---

### US-158: La base dice si un enlace sirve sin dar lectura de la tabla (Priority: P1)

Como administrador técnico, quiero que la aplicación consulte un enlace con una función del dueño que devuelve el correo o NULL, para que la pantalla muestre el correo a quien tiene el token sin que `abet_app` lea hashes.

**Why this priority**: Sin la consulta, la pantalla pediría una contraseña frente a un enlace que ya no sirve, o la aplicación necesitaría SELECT sobre la tabla de hashes, que rompe el privilegio mínimo.

**Independent Test**: `acceso.consultar_enlace(T1)` devuelve `docente410@example.invalid` para el enlace vigente, tres veces seguidas y sin cambiar la fila. Devuelve NULL para un enlace usado, anulado, vencido, de una cuenta dada de baja, desconocido, vacío o de más de 128 caracteres.

**Base**: Función `acceso.consultar_enlace(p_token text) RETURNS text` de V1_18, AD-209, AD-220, AD-223, J-122, BR-ACCESO-22.

**Pantalla**: Ninguna. La pantalla la usa en US-162.

**Acceptance Scenarios** (`base_enlace.feature`, 6 escenarios): un enlace vigente devuelve el correo de su cuenta; abrir el enlace no lo gasta; un enlace que no sirve devuelve NULL sin revelar por qué; un token fuera de 1 a 128 caracteres devuelve NULL; un token de 128 caracteres sí se consulta; la consulta no deja leer la tabla.

---

### US-159: La activación cambia la contraseña y gasta el enlace en una sola operación (Priority: P1)

Como administrador técnico, quiero que una función del dueño escriba la credencial, marque el uso y cierre las sesiones de la cuenta en una sola operación atómica, para que un enlace sirva una sola vez aunque se use desde dos dispositivos a la vez.

**Why this priority**: Es el corazón de la seguridad del enlace. Sin el bloqueo de la fila, dos usos simultáneos podrían escribir dos contraseñas, y sin una sola hora un enlace podría vencer entre su comprobación y su uso.

**Independent Test**: Con dos conexiones, la primera abre una transacción y ejecuta `acceso.activar_cuenta(T1, HC1)` sin confirmar, y la segunda lo ejecuta con HC2 en un hilo. La segunda espera, y al confirmar la primera devuelve NULL. La credencial queda con HC1, `usado_en` es igual a `actualizado_en` y las sesiones de la cuenta quedan vencidas. Un hash que no es Argon2id viola `ck_credencial_hash` y no gasta el enlace.

**Base**: Función `acceso.activar_cuenta(p_token text, p_hash_clave text) RETURNS integer`, `acceso.credencial`, `acceso.sesion`, AD-207, AD-220, AD-223, AD-234, BR-ACCESO-21, BR-ACCESO-22, BR-ACCESO-24.

**Pantalla**: Ninguna. La usa la ruta 27 de US-163.

**Acceptance Scenarios** (`base_enlace.feature`, 10 escenarios): el primer uso escribe la credencial, gasta el enlace y devuelve la cuenta; la credencial, el uso y el cierre de sesiones llevan la misma hora; el segundo uso del mismo enlace no hace nada; dos usos simultáneos, gana uno; el segundo uso espera el bloqueo de la fila y no se adelanta; un enlace que vence mientras el segundo uso espera no sirve; un enlace que no sirve no cambia nada; un token fuera de 1 a 128 caracteres no activa nada; un hash que no es Argon2id deshace todo; la activación cierra las sesiones de la cuenta y no las de otra.

---

### US-160: Solo la aplicación ejecuta las funciones nuevas y nadie lee los hashes (Priority: P1)

Como administrador técnico, quiero que solo `abet_app` ejecute las dos funciones y que ni PUBLIC ni los roles de lectura las ejecuten ni lean los hashes de token, para que la aplicación no cambie la contraseña de nadie sin un token vigente.

**Why this priority**: La aplicación recibe el privilegio mínimo. Con SELECT sobre la tabla, o con UPDATE de la credencial, una aplicación comprometida podría reescribir cualquier contraseña, incluida la de una cuenta COORDINADOR.

**Independent Test**: Sobre un rol desechable creado con `crear_rol_app.sql`, `has_function_privilege` es verdadero para las dos funciones y falso para PUBLIC, y el rol no tiene SELECT, INSERT ni UPDATE de `acceso.enlace_activacion` ni escritura de `acceso.credencial`. El bloque DO de comprobación falla con P0001 ante cualquier concesión de más, y `crear_roles_lectura.sql` comprueba lo mismo para `abet_lectura`, `powerbi_lectura` y `abet_respaldo`.

**Base**: `db/plataforma/neon/crear_rol_app.sql`, `db/plataforma/neon/crear_roles_lectura.sql`, `db/pruebas/probar_rol_app.sql` (casos nuevos en los N libres a continuación de N08), AD-221, AD-222, BR-ACCESO-25.

**Pantalla**: Ninguna. Archivos de roles y sus pruebas.

**Acceptance Scenarios** (`privilegios_y_controles.feature`, 11 escenarios): los privilegios del rol son los de la lista y nada más; el rol no lee la tabla de enlaces; el rol no reescribe la credencial ni el enlace por su cuenta; las funciones tienen la definición que las hace seguras; un objeto temporal con el nombre de una tabla no desvía la función; el rol activa con la función y la activación cambia la credencial y cierra las sesiones; la comprobación de crear_rol_app.sql detecta una concesión de más; la comprobación exige el EXECUTE que la aplicación necesita; PUBLIC no ejecuta ninguna función SECURITY DEFINER de abet ni de acceso; los roles de lectura no ejecutan funciones SECURITY DEFINER; una base anterior a V1_18 sigue sirviendo al script.

---

### US-161: Las rutas 26 y 27 son públicas y no dejan rastro del token (Priority: P1)

Como administrador técnico, quiero que las dos rutas de activación sean públicas, reciban el token solo en el cuerpo y no lo dejen en ninguna caché ni registro, para que un token no se filtre por Vercel, por el navegador ni por la aplicación.

**Why this priority**: Sin la lista cerrada actualizada, una ruta pública nueva pasaría sin que nadie la decida (BR-ACCESO-10), y sin las garantías de caché y registro el token se filtraría.

**Independent Test**: `PUBLICAS` de `tests/rutas_registradas.py` trae seis rutas. Un POST a cada ruta con cuerpo vacío responde 422 y no 401. Ninguna operación de `/api/openapi.json` declara parámetros de camino ni de consulta. Toda respuesta de las rutas lleva `Cache-Control: no-store`, ante un token desconocido no hay `Set-Cookie`, y el registro de la aplicación no contiene el token, su hash ni la contraseña, tampoco ante una falla de la base.

**Base**: `app/rutas/activacion.py` y `app/activacion.py` (módulos nuevos de las rutas 26 y 27), `app/main.py`, `tests/rutas_registradas.py`, `tests/test_rutas_protegidas.py`, AD-211, AD-233, BR-ACCESO-10, BR-ACCESO-22.

**Pantalla**: Ninguna. Rutas de la API.

**Acceptance Scenarios** (`rutas_publicas.feature`, 11 escenarios): la lista pública tiene exactamente seis rutas; las rutas públicas de activación no piden sesión; una ruta fuera de la lista exige sesión; una ruta de activación que no está en la lista y no pide sesión hace fallar la prueba; ninguna ruta de activación declara parámetros de camino ni de consulta; un token en la consulta de la dirección no se lee; un campo de más en el cuerpo se rechaza sin repetirlo; la consulta tampoco acepta un correo ni campos de más; toda respuesta de las rutas 26 y 27 lleva Cache-Control no-store; ante un token desconocido ninguna ruta fija una cookie; el registro de la aplicación no guarda el token, el hash ni la contraseña.

---

### US-162: El profesor abre su enlace y ve la pantalla Activar cuenta (Priority: P1)

Como profesor autorizado, quiero abrir mi enlace y ver para qué cuenta es antes de escribir nada, para saber que activo la mía y para no escribir una contraseña frente a un enlace que ya no sirve.

**Why this priority**: Es la mitad visible del pedido. Sin la pantalla, el enlace no lleva a ninguna parte y el profesor no puede escribir su contraseña.

**Independent Test**: Vitest abre `#/activar/T1` con la ruta 26 simulada que responde el correo de `docente410@example.invalid`, y ve el título «Activar cuenta» con el foco en él, el correo de solo lectura y los campos «Contraseña nueva» y «Repita la contraseña». La dirección queda en `#/activar` antes de la primera petición, ninguna petición lleva el token fuera del cuerpo, y recargar la página dice «Para activar su cuenta, abra otra vez el enlace desde su correo.». Un Back sin la ruta 26 muestra «No se pudo comprobar el enlace. Intente de nuevo.».

**Base**: Ninguna tabla. `src/App.tsx`, `src/pantallas/ActivarCuenta.tsx` (nuevo), `src/servicios/api.ts` (`consultarEnlace`), `vercel.json`, `design-system/abet-ulima/MASTER.md`, AD-225, AD-226, ADR-014, FR-067.

**Pantalla**: P11 «Activar cuenta», a 1100 y 375 px.

**Acceptance Scenarios** (`pantalla_activar.feature`, 12 escenarios): el Front lee el token del fragmento y lo quita de la dirección antes de pedir nada; la consulta lleva el token solo en el cuerpo; mientras comprueba el enlace la pantalla lo dice y no muestra campos; con un enlace vigente la pantalla muestra el correo y los dos campos; P11 se muestra aunque el navegador tenga la sesión de otra cuenta; la dirección sin token dice cómo seguir; recargar la página después de leer el token no lo recupera; el botón Atrás no vuelve a una dirección con el token; si no se puede comprobar el enlace la pantalla no dice que el enlace no sirve; intentar de nuevo repite la consulta con el token en memoria; los campos se leen y se alcanzan con el teclado a 375 px; las cabeceras de seguridad cubren toda ruta del Front.

---

### US-163: El profesor escribe su contraseña, activa la cuenta y entra (Priority: P1)

Como profesor autorizado, quiero escribir mi propia contraseña y repetirla para dejar mi cuenta activa y entrar a mis secciones, sin que nadie más la conozca y sin gastar mi enlace por un error de tecleo.

**Why this priority**: Es el objetivo del sprint. Hasta que existe, Jefferson sigue escribiendo las contraseñas de las personas.

**Independent Test**: Con T1 vigente de `docente410@example.invalid`, POST /api/activacion con una contraseña de 27 caracteres responde 200 con el correo y el rol PROFESOR, fija las cookies `abet_sesion` y `abet_hay_sesion=1`, deja una credencial Argon2id y el enlace usado. Con una de 14 caracteres responde 422 con `CONTRASENA_LARGO`, sin gastar el enlace y sin calcular ningún hash. La cuenta COORDINADOR llega a Avance y la PROFESOR a «Mis secciones». Dos envíos simultáneos dan un 200 y un 410, y la sesión que el navegador traía de otra cuenta queda vencida.

**Base**: `acceso.activar_cuenta`, `acceso.sesion`, `argon2.PasswordHasher`, `app/activacion.py`, `app/rutas/activacion.py`, `app/sesion.py` (sin cambio), `src/pantallas/ActivarCuenta.tsx`, `src/App.tsx` (`pantallaDeLlegada`), AD-212, AD-213, AD-224, D-86, BR-ACCESO-22, BR-ACCESO-23.

**Pantalla**: P11 en sus estados vigente, activando y error.

**Acceptance Scenarios** (`activar_y_entrar.feature`, 23 escenarios): la activación correcta guarda la credencial, gasta el enlace y abre la sesión; la contraseña no queda en claro en ningún lugar; una contraseña de largo inválido se rechaza sin gastar el enlace; una contraseña de más de 1024 caracteres no entra a la ruta; una contraseña de 15 o de 128 caracteres se acepta; una contraseña igual al correo se rechaza sin distinguir mayúsculas ni espacios de los bordes; tras un rechazo por las reglas el mismo enlace activa con una contraseña válida; un enlace que no sirve se responde antes de validar la contraseña; doble envío con el mismo enlace, gana uno; la sesión que el navegador traía se cierra y queda la de la cuenta del enlace; una cookie de sesión inválida no impide activar; la credencial, el uso del enlace y la sesión van en una sola transacción; la cuenta COORDINADOR activa y recibe su rol; después de activar, la contraseña nueva ingresa; una contraseña equivocada recibe el 401 único del ingreso; cinco fallos del ingreso dan el 429 como siempre; la sesión que abre la activación reinicia la serie de fallos del ingreso; las dos contraseñas deben coincidir antes de enviar; tras un 422 la pantalla conserva el correo, vacía los campos y muestra el detalle junto a ellos; mientras activa, el botón se deshabilita y un segundo clic no envía otra petición; un fallo de red o un 500 al activar permite reintentar; al activar el Front navega a la pantalla de llegada del rol sin pedir la ruta 2.

---

### US-164: Un enlace vencido, usado, anulado o desconocido no sirve y lo dice igual (Priority: P1)

Como persona que abre un enlace que ya no sirve, quiero saber que ya no sirve y qué hacer, sin que la respuesta revele si la cuenta existe, está dada de baja o usó el enlace antes.

**Why this priority**: Un mensaje por estado revelaría qué tokens existieron y qué cuentas están autorizadas, y una pantalla vacía deja al profesor sin salida.

**Independent Test**: Las rutas 26 y 27 responden 410 con `ENLACE_NO_SIRVE` ante un enlace vencido, usado, anulado, desconocido o de una cuenta dada de baja, con cuerpos idénticos byte a byte y sin cookies. Un token de 129 caracteres da 422. Ninguna ruta suma filas a `acceso.intento_fallido` ni calcula el Argon2id. La pantalla muestra el mensaje, sin campos, con el botón «Ir a ingresar».

**Base**: `app/activacion.py`, `src/pantallas/ActivarCuenta.tsx`, J-125, AD-224, BR-ACCESO-22.

**Pantalla**: P11 en su estado de enlace que no sirve.

**Acceptance Scenarios** (`enlace_que_no_sirve.feature`, 12 escenarios): cada ruta responde 410 con el mismo mensaje ante un enlace que no sirve; las respuestas de los cinco estados son idénticas byte a byte; la consulta de un enlace vigente solo devuelve el correo de su dueño; un token de más de 128 caracteres es un cuerpo mal formado y no un enlace desconocido; el Argon2id no se calcula con un enlace que no sirve; con un enlace vigente el Argon2id se calcula una sola vez; ni la consulta ni la activación suman intentos fallidos; las rutas de activación no aceptan un correo y no sirven de oráculo de cuentas; una cuenta dada de baja no activa y su enlace queda pendiente para Q24; la pantalla muestra el mensaje, sin campos, y lleva al ingreso; un 410 al activar lleva al mismo estado de la pantalla; el estado de enlace que no sirve se lee a 375 px.

---

### US-165: El enlace reemplaza la contraseña que la persona ya tenía (Priority: P1)

Como profesor o coordinador que ya entra con una contraseña que Jefferson asignó, quiero escribir una propia con mi enlace, para que la asignada deje de servir.

**Why this priority**: Hoy las 5 cuentas reales de Production tienen una contraseña asignada por Jefferson. Es el caso central del lanzamiento y la única vía para sacar esas contraseñas de circulación.

**Independent Test**: Con la cuenta de `docente410@example.invalid` con credencial y una sesión vigente, activar con T1 devuelve 200, cambia el hash, cierra la sesión anterior y abre una nueva. La contraseña vieja responde 401 y la nueva 200. Mientras el enlace no se use, la vieja sigue sirviendo, y un enlace vencido no la cambia.

**Base**: `acceso.activar_cuenta`, `acceso.credencial`, `acceso.sesion`, J-123, D-84, BR-ACCESO-24.

**Pantalla**: La misma P11, que no revela si había contraseña.

**Acceptance Scenarios** (`reemplazo.feature`, 8 escenarios): el enlace reemplaza la contraseña y cierra las sesiones anteriores; la contraseña vieja deja de servir y la nueva sirve; mientras nadie use el enlace la contraseña vieja sigue sirviendo; un enlace vencido no cambia la contraseña vieja; un enlace no toca la contraseña ni las sesiones de otra cuenta; la respuesta no revela si la cuenta ya tenía contraseña; la cuenta COORDINADOR con contraseña asignada también la reemplaza; la pantalla es la misma con o sin contraseña anterior.

---

### US-166: P1 orienta a quien no tiene contraseña (Priority: P2)

Como profesor que todavía no activó su cuenta, quiero que el ingreso me diga cómo usar mi enlace o conseguir otro, para no quedarme sin entrada.

**Why this priority**: Tiene valor sin cambiar ningún comportamiento de la API, pero cambia lo que ven todos los profesores en P1. Por eso entra después de la activación y avisa de la congelación de `develop` hasta el 2026-12-12.

**Independent Test**: Vitest muestra P1 y encuentra el texto de D-85 bajo el formulario. Una cuenta sin contraseña y con enlace pendiente recibe el mismo 401 que un correo desconocido, sin cambiar cuerpo ni cabeceras, y el límite de cinco fallos sigue igual.

**Base**: `src/pantallas/Ingreso.tsx`, `tests/spec013/arreglos_de_pantalla.test.tsx`, `app/sesion.py` (sin cambio), D-85, BR-ACCESO-04.

**Pantalla**: P1 Ingreso, el párrafo bajo el formulario.

**Acceptance Scenarios** (`ingreso_orienta.feature`, 6 escenarios): P1 menciona el enlace y a la coordinación; el párrafo nuevo no cambia los rótulos ni el orden de foco de P1; una cuenta sin contraseña no se distingue de una desconocida; un enlace pendiente no abre sesión ni cambia el mensaje; un token ya usado tampoco entra por el ingreso; el límite de cinco fallos del ingreso no cambia.

> **Cambio del 2026-12-10 (US-288 de la spec 014).** P1 pasa a una tarjeta centrada, como el ingreso de IQBF. El párrafo de D-85 queda dentro de la tarjeta, bajo el formulario y con su ancho, en lugar de `max-w-sm`. El rótulo del correo pasa a «Correo institucional» y el orden del foco suma «Mostrar» entre la contraseña e «Ingresar». El escenario «El párrafo nuevo no cambia los rótulos ni el orden de foco de P1» conserva su título, porque el párrafo sigue sin cambiarlos, y comprueba los rótulos y el orden que fija US-288.

---

### US-167: Jefferson genera los enlaces de una lista con una corrida en seco (Priority: P1)

Como administrador técnico, quiero ver en seco el estado de cada cuenta de una lista de correos y después generar sus enlaces, para revisar el lote antes de que la base cambie.

**Why this priority**: Sin la herramienta no hay enlaces que enviar. La corrida en seco evita equivocar un lote en Production.

**Independent Test**: `generar_enlaces.py --local --correos docente410@example.invalid,docente411@example.invalid` sin `--aplicar` termina con 0, imprime el estado de cada cuenta y «Corrida en seco. No se guardó nada.», y no escribe ni crea nada. Con `--aplicar` guarda un enlace por cuenta sin contraseña, y rechaza sin escribir a la cuenta dada de baja o inexistente y a la que tiene contraseña sin `--incluir-con-clave`.

**Base**: `db/herramientas/generar_enlaces.py` y `generar_enlaces.sql` (nuevos), `acceso.usuario_autorizado`, `acceso.credencial`, `acceso.enlace_activacion`, AD-204, AD-214, AD-231, J-123, BR-ACCESO-26.

**Pantalla**: Herramienta de terminal, sin pantalla.

**Acceptance Scenarios** (`generar_enlaces.feature`, 14 escenarios): sin --aplicar la herramienta no escribe nada; la corrida en seco dice el estado de cada cuenta; la corrida en seco no se detiene por una cuenta que --aplicar rechazaría; con --aplicar cada cuenta sin contraseña recibe su enlace; una cuenta COORDINADOR recibe enlace como una cuenta PROFESOR; una cuenta dada de baja o inexistente rechaza toda la corrida sin escribir; un correo que no existe se rechaza igual y no crea la cuenta; una cuenta con contraseña se rechaza sin la bandera --incluir-con-clave; con --incluir-con-clave la cuenta recibe enlace y conserva su contraseña y su sesión hasta usarlo; un argumento inválido se rechaza antes de abrir ninguna conexión; la herramienta exige una sola fuente de conexión y una lista de correos; la herramienta no ofrece fuentes de cuentas distintas de la lista; --dias fija la vigencia entre 1 y 14 días; la herramienta no crea cuentas ni reactiva las dadas de baja.

---

### US-168: Los enlaces quedan en archivos fuera de git, con su mensaje, y se limpian (Priority: P1)

Como administrador técnico, quiero que la herramienta deje un archivo por profesor con su enlace y el texto del mensaje, fuera de git y con permisos cerrados, y que los borre al vencer, para enviar cada correo yo mismo sin que el sistema envíe nada.

**Why this priority**: El Input pide archivos fuera de git y un texto por profesor. Los archivos son el único lugar donde existe el token, así que sus permisos y su borrado son parte de la seguridad.

**Independent Test**: Una corrida con `--aplicar --salida` deja una carpeta con modo 700, un archivo `.txt` por cuenta y un `resumen.csv` sin tokens, todos con modo 600, con el enlace del fragmento `#/activar/`, el asunto, el saludo y el vencimiento en hora de Lima. Una salida relativa, dentro de git o ya existente se rechaza con código 2 antes de conectarse. `--limpiar` borra solo las carpetas cuyos enlaces vencieron todos.

**Base**: `db/herramientas/generar_enlaces.py`, AD-216, AD-230, BR-ACCESO-26.

**Pantalla**: Herramienta de terminal, sin pantalla.

**Acceptance Scenarios** (`archivos_de_enlaces.feature`, 14 escenarios): un archivo por cuenta con permisos 600 en una carpeta 700; el archivo trae para, asunto, saludo, enlace, vencimiento y la instrucción de responder; una cuenta sin nombre se saluda con una fórmula general; el token viaja en el fragmento y no en la ruta ni en la consulta; la hora del archivo es la de la base en hora de Lima; la salida en pantalla nunca muestra un token ni una dirección; una salida que no cumple se rechaza antes de abrir la conexión; una carpeta sin permiso de escritura se rechaza antes de conectarse; si la escritura falla después de guardar en la base la herramienta lo dice y se repite la corrida; repetir la corrida tras la falla deja un solo enlace pendiente y un archivo completo; la herramienta no envía ningún correo; limpiar borra las carpetas cuyos enlaces ya vencieron; limpiar toca solo dentro de la carpeta de salida y no anula enlaces; limpiar sin carpeta de salida o con una dentro de git se rechaza.

---

### US-169: La herramienta respeta la marca de entorno, la dirección de cada rama y la confirmación de la principal (Priority: P1)

Como administrador técnico, quiero que cada enlace use la dirección del Front de su rama y que la rama principal exija una confirmación, para que un enlace de develop nunca llegue a un profesor real como si fuera de Production.

**Why this priority**: Un enlace con la dirección equivocada no abre la pantalla correcta o apunta a una base distinta, y una corrida en Production por descuido genera enlaces reales.

**Independent Test**: Con la marca `abet.entorno=preview`, `--rama develop` escribe enlaces con la dirección de la vista previa, y con `abet.entorno=production` y `--confirmo-principal`, `--rama principal` usa la de Production. Sin `--confirmo-principal` la principal sale con código 2 antes de conectarse, y una marca que no corresponde a la rama sale con código 1 y la marca `ENLACES_ENTORNO`. El camino por el Windows se prueba con un doble de `subprocess.run`.

**Base**: `db/herramientas/generar_enlaces.py` y `generar_enlaces.sql`, `db/plataforma/neon/marcar_entorno.sql`, AD-204, BR-ACCESO-26.

**Pantalla**: Herramienta de terminal, sin pantalla.

**Acceptance Scenarios** (`entorno_y_ramas.feature`, 10 escenarios): develop usa la dirección de la vista previa; la rama principal usa la dirección de Production; con --local la dirección es la del Vite local salvo que se pase --url-front; --url-front solo acepta https o un servidor local y solo con --local; la rama principal exige --confirmo-principal; la marca de la base debe corresponder a la rama; un correo de persona real corre en la rama principal con la marca production sin más banderas; el camino por el Windows lleva las claves por la entrada estándar y nunca el token; con --local la herramienta usa DATABASE_URL o --base y no pasa por el Windows; ninguna rama se elige por omisión.

---

### US-170: Jefferson reenvía un enlace vencido o perdido (Priority: P1)

Como administrador técnico, quiero volver a correr la herramienta con el correo de quien no activó su cuenta para que el enlace anterior deje de servir y reciba uno nuevo, para no dejar a nadie con dos enlaces vivos.

**Why this priority**: Sin el reenvío, un profesor que pierde su correo o deja vencer el enlace queda sin entrada, y el índice único parcial impide crear otro mientras el anterior siga pendiente.

**Independent Test**: Con un enlace pendiente vencido de `docente410@example.invalid`, una corrida con `--aplicar` lo anula, crea uno nuevo y deja la cuenta con un solo pendiente. El token anterior responde 410 y el nuevo sirve. Un error forzado entre la anulación y la inserción deshace las dos, y la corrida en seco no anula nada.

**Base**: `db/herramientas/generar_enlaces.sql`, `uq_enlace_activacion_pendiente`, J-124, AD-207, BR-ACCESO-21, BR-ACCESO-26.

**Pantalla**: Herramienta de terminal, sin pantalla.

**Acceptance Scenarios** (`reenvio.feature`, 9 escenarios): reenviar un enlace vencido anula el anterior y deja uno solo pendiente; reenviar un enlace vigente que se perdió también anula el anterior; el enlace anterior deja de servir y el nuevo sirve; anular el enlace anterior no toca la credencial ni las sesiones; dos corridas seguidas dejan un solo enlace pendiente; quien ya activó no recibe un enlace de reenvío sin --incluir-con-clave; si un correo de la lista se rechaza ningún enlace anterior se anula; la corrida en seco no anula el enlace pendiente; un error a medias deshace la anulación y el enlace anterior sigue pendiente.

---

### US-171: `asignar_claves.py` queda solo para cuentas de prueba (Priority: P2)

Como administrador técnico, quiero que `asignar_claves.py` deje de aceptar correos de personas reales y quede solo para las cuentas `@example.invalid`, para dejar de conocer y de escribir las contraseñas de los profesores.

**Why this priority**: Mientras la herramienta acepte correos reales, la regla de que Jefferson no escribe contraseñas depende de su disciplina. Los humos siguen necesitando contraseñas de cuentas de prueba, así que la herramienta no desaparece.

**Independent Test**: `asignar_claves.py --local --correos profesor.real@ejemplo.test` sale con código 1 y `CLAVES_DOMINIO` con cualquier marca de entorno, y no escribe ninguna fila. Con `docente410@example.invalid` y `--archivo-claves` sigue funcionando. La bandera de la spec 016 para correos reales ya no existe y argparse la rechaza.

**Base**: `db/herramientas/asignar_claves.py` y `asignar_claves.sql`, `tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py` (se reescribe), AD-215, AD-232, BR-ACCESO-16, BR-ACCESO-19.

**Pantalla**: Herramienta de terminal, sin pantalla.

**Acceptance Scenarios** (`asignar_claves_de_prueba.feature`, 7 escenarios): un correo de persona real se rechaza con cualquier marca de entorno; una lista con una persona real y una cuenta de prueba no escribe ninguna; una cuenta de prueba sigue funcionando con --archivo-claves; la bandera retirada ya no existe; con --rama principal se sigue exigiendo --confirmo-principal; el camino por el Windows sigue llevando las claves por la entrada estándar; los textos de la spec 013 y 016 que citaban la bandera quedan alineados.

---

### US-172: Q24 vigila los enlaces y Q25 cuenta las contraseñas que Jefferson aún conoce (Priority: P2)

Como administrador técnico, quiero una consulta de control que avise de un enlace incoherente con su cuenta y una consulta informativa que cuente las contraseñas reales que ningún enlace reemplazó, para detectar una activación a medias y para saber cuándo el lanzamiento terminó.

**Why this priority**: Una baja posterior a la generación no anula el enlace, y el control lo hace visible. Q25 mide el avance del lanzamiento sin mostrar ningún correo.

**Independent Test**: Q24 devuelve 0 filas con la base sana, una fila con el motivo `ENLACE_PENDIENTE_DE_CUENTA_DE_BAJA` o `ENLACE_USADO_SIN_CREDENCIAL` ante cada incoherencia, y nunca un correo. `controles_neon.sql` termina con «RESULTADO: Q01 a Q14 y Q16 a Q24 devuelven 0 filas.». Q25 devuelve un solo número y baja a 0 cuando la cuenta real activa con su enlace.

**Base**: `db/pruebas/pruebas.sql`, `db/plataforma/neon/controles_neon.sql`, `db/herramientas/respaldar_neon.sh` (`ACCESO_SIN_DATOS`), AD-217, AD-229, BR-ACCESO-25.

**Pantalla**: Herramienta de terminal, sin pantalla.

**Acceptance Scenarios** (`privilegios_y_controles.feature`, 13 escenarios): con la base sana Q24 devuelve 0 filas; un enlace pendiente y vigente de una cuenta dada de baja aparece sin mostrar el correo; un enlace vencido o anulado de una cuenta dada de baja no es falla de Q24; un enlace usado sin credencial aparece; un segundo enlace pendiente no llega a Q24 porque la base lo impide; controles_neon.sql suma Q24 y el mensaje final nombra Q01 a Q14 y Q16 a Q24; con un enlace de una cuenta dada de baja controles_neon.sql termina con error; en una base anterior a V1_18 Q24 se omite sin error; pruebas.sql avisa que Q24 y Q25 pasaron; Q25 cuenta las contraseñas de personas reales que ningún enlace reemplazó; después de activar con un enlace, la cuenta real deja de contar en Q25; Q25 no cuenta cuentas de prueba, dadas de baja ni sin contraseña; el respaldo de Neon no lleva los hashes de los enlaces.

---

### US-173: V1_18 llega a las dos ramas de Neon y la publicación sigue su orden (Priority: P1)

Como administrador técnico, quiero aplicar V1_18 en develop y después en la rama principal desde el Windows, con respaldo previo, y publicar el Back antes que el Front, para que las rutas y las funciones existan donde el Front las llama y para no tocar la base desde la Mac.

**Why this priority**: Si el Front sale antes que el Back, el enlace abre una pantalla que llama a rutas que no existen, y si la migración no llega antes que el Back, las rutas fallan en Production.

**Independent Test**: El clúster desechable aplica V1_18 y `db/pruebas/correr_pruebas.sh` termina con código 0. V1_18 no cambia ninguna fila existente, migra una base sin el rol de la aplicación y revoca el EXECUTE de PUBLIC. El plan lista el orden de publicación de AD-219. La migración de Neon se verifica a mano con `herramientas_neon/migrar_018.sh` desde el Windows, y no tiene escenario automático.

**Base**: `db/migration/V1_18__enlace_de_activacion.sql`, `db/plataforma/neon/crear_rol_app.sql`, `herramientas_neon/migrar_018.sh` (fuera de git), AD-218, AD-219, FR-078.

**Pantalla**: Ninguna.

**Acceptance Scenarios** (`migracion_y_publicacion.feature`, 9 escenarios): el clúster desechable aplica V1_18 y las pruebas pasan; V1_18 no cambia ninguna fila existente; V1_18 migra una base sin el rol de la aplicación y le da EXECUTE si el rol existe; V1_18 revoca el EXECUTE de PUBLIC y Flyway valida las migraciones anteriores; el plan fija el orden de publicación; un Front con un Back que todavía no tiene la ruta 26 no rompe el ingreso; develop se migra desde el Windows con respaldo previo; la rama principal termina con salida 3 por Q22 y sigue con DESDE_PASO; generar los enlaces reales va al final y solo en la rama principal ya publicada.

---

### US-174: Un humo recorre el enlace de punta a punta en local (Priority: P1)

Como administrador técnico, quiero un humo que genere un enlace de prueba, lo abra en el Front, active la cuenta, cierre la sesión e ingrese con la contraseña nueva, para publicar con evidencia de que el camino completo funciona.

**Why this priority**: Las pruebas por pieza no prueban que el fragmento, la consulta, la activación, la sesión y la pantalla de llegada encajen. El humo es la puerta antes de publicar.

**Independent Test**: El humo `e2e/humo_activacion.spec.ts` genera el enlace con `generar_enlaces.py --local`, lo abre, activa con la contraseña de prueba, ve «Mis secciones», cierra la sesión e ingresa. Abrir el mismo enlace otra vez muestra `ENLACE_NO_SIRVE`. La cuenta COORDINADOR llega a Avance. El humo se niega a correr contra una dirección que no sea local.

**Base**: `e2e/humo_activacion.spec.ts` y `e2e/comun.ts` del Front, `scripts/api_local.sh`, `herramientas_neon/comprobar_produccion_sin_claves.sh` (fuera de git), AD-235.

**Pantalla**: P11, P2, Avance e Ingreso.

**Acceptance Scenarios** (`humo_activacion.feature`, 9 escenarios): el profesor abre su enlace, activa, entra y vuelve a ingresar; el mismo enlace no sirve una segunda vez; la cuenta COORDINADOR llega a su pantalla; quien ya tenía contraseña la reemplaza y la vieja deja de servir; con la sesión de otra cuenta abierta el enlace activa la cuenta que corresponde; ninguna petición lleva el token en su dirección y la barra lo pierde; con un Back sin la ruta 26 el humo ve el error de red y no rompe el ingreso; el humo se niega a correr contra una dirección que no es local; la comprobación sin claves de Production confirma las rutas y las cabeceras.

---

### Edge Cases

- Safe Links de Microsoft reescribe la dirección de un enlace de un correo de la ULima con su fragmento y la abre para analizarla. Abrir el enlace no lo gasta, porque la consulta no escribe, y por eso existe el escenario «Abrir el enlace no lo gasta». Microsoft sí ve el token.
- Un profesor abre el enlace en dos dispositivos a la vez. Gana un solo uso, y el otro recibe `ENLACE_NO_SIRVE`.
- Un profesor con la sesión de otra cuenta abierta en el navegador abre su enlace. P11 se muestra fuera del árbol de la sesión y la activación vence la sesión de la cookie que traiga la petición y abre la de la cuenta del enlace.
- El profesor recarga la página después de que el Front leyó el token. El token vive solo en memoria y la dirección ya no lo trae, así que P11 pide abrir otra vez el enlace desde el correo.
- Un enlace vence mientras el profesor escribe. La activación responde 410 con `ENLACE_NO_SIRVE`, porque la función comprueba la vigencia con la hora de la base tomada después del bloqueo de la fila.
- Una contraseña de 14 caracteres, de 129 a 1024 caracteres o igual al correo (sin distinguir mayúsculas, después de recortar espacios) responde 422 con un detalle propio y no gasta el enlace. Una de más de 1024 caracteres responde el 422 genérico de forma, y un token de más de 128 caracteres también.
- Una cuenta se da de baja después de generar su enlace. El enlace no sirve (410) y queda pendiente, y Q24 lo muestra. Reactivar la cuenta revive su enlace vigente, que Q24 deja de mostrar.
- La herramienta falla al escribir los archivos después de guardar en la base. Dice que los enlaces se guardaron y que los archivos no quedaron completos, y la corrida se repite con `--aplicar`, que anula el pendiente y genera otro.
- Una cuenta sin nombre en `acceso.usuario_autorizado` recibe el saludo «Estimado(a) docente».
- Copiar develop desde la principal trae a la vista previa los enlaces pendientes de Production. Quien copie develop anula esos enlaces o los borra en la copia antes de usarla.
- Un registro de sentencias de Neon guardaría el token como parámetro de la consulta si alguien lo activa. Nadie lo activa para esta aplicación, y el riesgo queda escrito.
- `history.replaceState` quita el token de la dirección pero no borra la visita del historial global del navegador, que puede guardar la dirección con el fragmento. El riesgo queda escrito y el enlace de un solo uso lo acota.
- Los archivos de enlaces entran a Time Machine mientras existan. `--limpiar` los borra cuando vencen, y Time Machine conserva copias que Jefferson excluye de la carpeta de salida.
- Un Back anterior sin las rutas 26 y 27 recibe el enlace. P11 muestra «No se pudo comprobar el enlace. Intente de nuevo.» y no afirma que el enlace no sirva.
- La cuenta COORDINADOR activa igual que un PROFESOR y llega a Avance. La cuenta de prueba `coordinacion@example.invalid` de Q22 recibe enlaces solo en pruebas.
- El texto nuevo de P1 cambia lo que ven los profesores de Química en la vista previa mientras `develop` esté congelada hasta el 2026-12-12.
- Las rutas públicas no tienen límite de peticiones. La consulta cuesta un acceso por índice y el Argon2id solo corre con un enlace vigente, así que un atacante no gasta CPU con tokens al azar. Adivinar un token de 256 bits es inviable.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-062** V1_18 crea `acceso.enlace_activacion (enlace_id integer GENERATED ALWAYS AS IDENTITY, usuario_id integer NOT NULL, hash_token text NOT NULL, creado_en timestamptz NOT NULL DEFAULT now(), expira_en timestamptz NOT NULL DEFAULT now() + interval '7 days', usado_en timestamptz NULL, anulado_en timestamptz NULL)` con `pk_enlace_activacion`, `uq_enlace_activacion_token`, `ck_enlace_activacion_token` (`hash_token ~ '^[0-9a-f]{64}$'`), `ck_enlace_activacion_vigencia` (`expira_en > creado_en AND expira_en <= creado_en + interval '14 days'`), `ck_enlace_activacion_uso` (`usado_en IS NULL OR usado_en BETWEEN creado_en AND expira_en`), `ck_enlace_activacion_anulado` (`anulado_en IS NULL OR anulado_en >= creado_en`), `ck_enlace_activacion_cierre` (`usado_en IS NULL OR anulado_en IS NULL`), `fk_enlace_activacion_usuario` hacia `acceso.usuario_autorizado (usuario_id)` y el índice único parcial `uq_enlace_activacion_pendiente (usuario_id) WHERE usado_en IS NULL AND anulado_en IS NULL`. Los comentarios de la tabla y de sus columnas dicen «hash SHA-256 del token, nunca el token». La tabla no tiene columna de token, enlace, URL, correo ni clave (US-157). Enmienda del 2026-12-09, en la implementación: `hash_token` es `text` y no `char(64)`, porque un `char(64)` rechazaría un valor de 65 caracteres con el SQLSTATE 22001 de «valor demasiado largo» y no con el 23514 de `ck_enlace_activacion_token`, que es el que pide el escenario «Un hash que no tiene 64 minúsculas hexadecimales no entra».
- **FR-063** `acceso.consultar_enlace(p_token text) RETURNS text` es `SECURITY DEFINER`, con `SET search_path = pg_catalog, pg_temp`, nombres con esquema y sin SQL dinámico. Devuelve el correo solo si el token tiene de 1 a 128 caracteres, su `encode(pg_catalog.sha256(convert_to(p_token, 'UTF8')), 'hex')` coincide con una fila sin `usado_en` ni `anulado_en`, con `expira_en` posterior a la hora de la base, y la cuenta está activa. En otro caso devuelve NULL. No escribe (US-158).
- **FR-064** `acceso.activar_cuenta(p_token text, p_hash_clave text) RETURNS integer` es `SECURITY DEFINER`, VOLATILE, con el mismo `search_path`. Devuelve NULL ante un token fuera de 1 a 128 caracteres. Bloquea con `FOR UPDATE` la fila del enlace pendiente de una cuenta activa, toma una sola hora `v_ahora := clock_timestamp()` después del bloqueo, devuelve NULL si `expira_en <= v_ahora`, inserta o reemplaza `acceso.credencial` (`ON CONFLICT (usuario_id) DO UPDATE SET hash_clave = EXCLUDED.hash_clave, actualizado_en = v_ahora`), fija `usado_en = v_ahora`, vence las sesiones abiertas de la cuenta con `expira_en = least(expira_en, v_ahora)` y devuelve el `usuario_id`. Un `p_hash_clave` que no es Argon2id choca con `ck_credencial_hash` y no gasta el enlace (US-159).
- **FR-065** V1_18 hace `REVOKE ALL ON FUNCTION acceso.consultar_enlace(text), acceso.activar_cuenta(text, text) FROM PUBLIC` y concede EXECUTE a `abet_app` en un bloque DO si el rol existe, como V1_17. El dueño de las funciones es el dueño de `acceso.credencial` (el usuario de Flyway) y nunca `abet_app`. `crear_rol_app.sql` concede EXECUTE de las dos funciones, y su bloque DO exige que el conjunto de funciones de `acceso` que el rol ejecuta sea exactamente esas dos, que PUBLIC no ejecute ninguna función `SECURITY DEFINER` de `abet` ni de `acceso`, y que el rol no tenga SELECT, INSERT ni UPDATE sobre `acceso.enlace_activacion` ni escritura sobre `acceso.credencial`. `crear_roles_lectura.sql` exige que `abet_lectura`, `powerbi_lectura` y `abet_respaldo` no ejecuten ninguna función `SECURITY DEFINER` de `abet` ni de `acceso`. `probar_rol_app.sql` lo prueba en los N libres a continuación de N08 (US-160).
- **FR-066** La ruta 26 `POST /api/activacion/consulta` recibe `{"token": str}` con `max_length=128` y responde 200 con `{"correo": "…"}` o 410 con `{"detail": ENLACE_NO_SIRVE}`. La ruta 27 `POST /api/activacion` recibe `{"token": str, "contrasena": str}` con `max_length=128` y `max_length=1024`. Las dos son públicas, entran a `PUBLICAS` de `tests/rutas_registradas.py` (de cuatro a seis rutas), llevan `Cache-Control: no-store` por el middleware de `app/main.py`, no declaran parámetros de camino ni de consulta, rechazan un campo de más con el 422 genérico «La petición no tiene la forma esperada.», no leen ni escriben `acceso.intento_fallido` y no registran el token, su hash ni la contraseña en ningún registro. La lógica vive en `app/activacion.py` y las rutas en `app/rutas/activacion.py`, registradas en `crear_app()` con el prefijo `/api` (US-161).
- **FR-067** El Front suma la pantalla P11 «Activar cuenta» (`src/pantallas/ActivarCuenta.tsx`) con el `h1` «Activar cuenta». `src/App.tsx` lee `#/activar/<token>` al cargar el módulo, antes de pedir la ruta 2, guarda el token solo en memoria, reemplaza el fragmento por `#/activar` con `history.replaceState` antes de cualquier petición y muestra P11 fuera del árbol de la sesión, aunque haya una sesión abierta. `#/activar` sin token en memoria muestra «Para activar su cuenta, abra otra vez el enlace desde su correo.» con un enlace a P1. P11 tiene los estados comprobando, vigente (correo de solo lectura, «Contraseña nueva», «Repita la contraseña» y el botón «Activar cuenta»), activando, enlace que no sirve (Mensaje con `role="alert"` y `ENLACE_NO_SIRVE`, botón «Ir a ingresar», sin campos), error de red con «Intentar de nuevo» y sin token. Al abrir, el foco va al `h1`. `src/servicios/api.ts` suma `consultarEnlace(token)` y `activarCuenta(token, contrasena)`, que usan `pedir` y `ErrorApi`. `vercel.json` suma las cabeceras `Referrer-Policy: no-referrer` y `Content-Security-Policy: frame-ancestors 'none'` para toda ruta. Un error de red, un 404 o un 500 al consultar muestra «No se pudo comprobar el enlace. Intente de nuevo.» (US-162). Enmienda del 2026-12-09, en la implementación: `src/App.tsx` lee el token también con cada `hashchange`, con el mismo reemplazo del fragmento, porque pegar el enlace en una pestaña que ya tiene abierta la aplicación solo cambia el fragmento y no vuelve a cargar el módulo; cada enlace nuevo monta P11 otra vez y la respuesta tardía de la pantalla anterior no decide la navegación.
- **FR-068** Cambio del 2026-12-14 (llegada de quien dicta). La ruta 27 sigue un orden fijo. (1) Llama a `acceso.consultar_enlace`, y si da NULL responde 410 sin calcular ningún hash. (2) Valida el largo y el correo, y responde 422 con `CONTRASENA_LARGO` o `CONTRASENA_CORREO`. (3) Calcula el Argon2id con `PasswordHasher()`. (4) En una sola transacción (`conexion.transaction()`) llama a `acceso.activar_cuenta` (NULL da 410), vence la sesión de la cookie `abet_sesion` que traiga la petición con `sesion.cerrar` y abre la sesión nueva con el INSERT de `acceso.sesion`. En esa misma transacción comprueba el permiso de subir un export en alguna sección de `PERIODO_VIGENTE` según BR-ACCESO-17. (5) Responde 200 `{"correo": "…", "rol": "PROFESOR" | "COORDINADOR", "dicta_en_periodo_vigente": bool}` con las cookies `abet_sesion` y `abet_hay_sesion=1` de `sesion.fijar_cookie` y `sesion.fijar_aviso`. Una falla de la base deshace la transacción y responde el 500 genérico. El Front pide la contraseña dos veces, rechaza que no coincidan sin enviar nada, vacía los campos y lleva el foco a «Contraseña nueva» tras un 422, y navega con reemplazo a la pantalla de llegada tras pedir la ruta 2. Si esa consulta falla, usa el usuario de la ruta 27 (US-163). Cambio del 2026-12-17 (spec 025, FR-276 y BR-ACCESO-29). La respuesta 200 suma `coordina_en_periodo_vigente`, la lista ordenada de los códigos de asignatura que la cuenta coordina en `PERIODO_VIGENTE`, calculada en la misma transacción.
- **FR-069** Los mensajes son `ENLACE_NO_SIRVE` «Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo que lo trajo para pedir uno nuevo.», `CONTRASENA_LARGO` «La contraseña debe tener entre 15 y 128 caracteres.» y `CONTRASENA_CORREO` «La contraseña no puede ser su correo.». Solo del Front son «Las dos contraseñas no coinciden.», «No se pudo comprobar el enlace. Intente de nuevo.», «Para activar su cuenta, abra otra vez el enlace desde su correo.» y «No se pudo activar la cuenta. Intente de nuevo.». Un enlace vencido, usado, anulado, desconocido o de una cuenta dada de baja recibe el mismo 410 con cuerpos y cabeceras idénticos y sin cookies (US-164).
- **FR-070** Activar con el enlace de una cuenta que ya tiene credencial reemplaza `hash_clave`, avanza `actualizado_en`, vence sus sesiones abiertas y abre una nueva. La contraseña vieja vale hasta que alguien use el enlace, y un enlace vencido no la cambia. La respuesta y la pantalla no revelan si había contraseña (US-165).
- **FR-071** `src/pantallas/Ingreso.tsx` reemplaza su línea de orientación por «Si recibió un enlace para activar su cuenta, ábralo desde ese correo. Si no tiene contraseña o la olvidó, escriba a la coordinación de su carrera, que pedirá un enlace nuevo.», y `tests/spec013/arreglos_de_pantalla.test.tsx` se actualiza. La API sigue sin distinguir una cuenta sin contraseña de una desconocida, con el mismo 401 y el mismo límite de cinco fallos (US-166).
- **FR-072** `python -I db/herramientas/generar_enlaces.py (--rama develop | --rama principal | --local) --correos A,B[,…] [--incluir-con-clave] [--dias N] [--aplicar --salida RUTA_ABSOLUTA] [--confirmo-principal] [--url-front URL]` genera los enlaces. Sin `--aplicar` es corrida en seco, que imprime por correo su estado (SIN_CONTRASENA, CON_CONTRASENA, ENLACE_PENDIENTE con la hora de Lima de su vencimiento, ENLACE_USADO, DADA_DE_BAJA, SIN_CUENTA) y termina con «Corrida en seco. No se guardó nada.», sin escribir nada y sin ningún token. `--dias` va de 1 a 14, 7 por omisión. El token nace en la Mac con `secrets.token_urlsafe(32)`, y al Windows y a la base viajan solo los correos y los SHA-256, por `en_windows.py` y `\getenv`, como `asignar_claves.py`. Con `--local` usa `DATABASE_URL` del entorno o `--base` y no pasa por el Windows. Los rechazos llevan su marca al comienzo del mensaje y no escriben nada. `ENLACES_ENTORNO`, `ENLACES_SIN_CUENTA` y `ENLACES_CON_CLAVE` salen con código 1, y `ENLACES_ARGUMENTOS` y `ENLACES_SALIDA` salen con código 2 antes de abrir ninguna conexión. Un correo en un rechazo se nombra por su posición en la lista. Enmienda del 2026-12-09, en la implementación: si el Windows o la base no responden, la herramienta sale con código 3, como `asignar_claves.py`, y si los archivos fallan después de guardar los enlaces en la base, sale con código 4. La herramienta no crea cuentas, no reactiva las dadas de baja y no ofrece `--programacion` ni `--periodo` (US-167).
- **FR-073** Con `--aplicar --salida`, la herramienta crea `<salida>/<rama>_<AAAAMMDD-HHMM>/` con modo 700, un `<correo>.txt` por cuenta con modo 600 con «Para», «Asunto» («Active su cuenta de ABET ULIMA»), un cuerpo con saludo por nombre (o «Estimado(a) docente» si el nombre es nulo), el enlace, «El enlace vence el <fecha y hora de Lima> y sirve una sola vez.» y «Si el enlace vence, responda a este correo para pedir uno nuevo.», y `resumen.csv` (correo, expira_en en hora de Lima, archivo) sin tokens. Comprueba los modos al terminar, rechaza una salida relativa, con `.git` en un ancestro, ya existente o sin permiso de escritura (`--aplicar` sin `--salida` es un `ENLACES_ARGUMENTOS`, como en el último ejemplo del esquema de argumentos inválidos de `generar_enlaces.feature`; enmienda del 2026-12-09), y nunca envía correos ni muestra un token en pantalla. Si la escritura falla después de guardar en la base, lo dice y la corrida se repite con `--aplicar`. `--limpiar --salida RUTA_ABSOLUTA` borra las carpetas de corrida bajo `--salida` cuyo `resumen.csv` tiene todos los enlaces vencidos, solo dentro de `--salida` y sin anular enlaces (US-168).
- **FR-074** La dirección de cada rama es `https://abet-ulima-front-git-develop-jeffangeloss-projects.vercel.app` (develop) y `https://abet-ulima-front.vercel.app` (principal), y el enlace es `<dirección>/#/activar/<token>`. `--rama principal` exige `--confirmo-principal`. `--url-front` vale solo con `--local` (por omisión `http://localhost:5173`) y acepta `https` o `http://localhost` y `http://127.0.0.1`. La SQL comprueba la marca de entorno (`abet.entorno=preview` en develop y `abet.entorno=production` en la principal) con `shobj_description`, como `asignar_claves.sql`. La herramienta no tiene bandera de correos reales ni regla de dominio (US-169).
- **FR-075** En una sola transacción, la herramienta anula los pendientes de cada cuenta (`anulado_en = now()`) e inserta el enlace nuevo con `RETURNING expira_en`, todo o nada. Un error entre las dos deshace las dos, la corrida en seco no anula nada y una cuenta con contraseña por una activación anterior se rechaza sin `--incluir-con-clave` (US-170). Enmienda del 2026-12-09, tras la revisión de otro proveedor. La comprobación de la contraseña va después de la anulación, porque el UPDATE bloquea la fila pendiente que `acceso.activar_cuenta` bloquea con `FOR UPDATE`, así que una activación que termina mientras corre la herramienta también rechaza la corrida sin `--incluir-con-clave`, como pide el escenario «Quien activa mientras corre el reenvío tampoco recibe un enlace sin --incluir-con-clave» de `reenvio.feature`.
- **FR-076** `CLAVES_DOMINIO` de `asignar_claves.sql` rechaza todo correo que no termine en `@example.invalid` con cualquier marca de entorno, y la bandera de correos reales de la spec 016 deja de existir en `asignar_claves.py` y en `asignar_claves.sql`. `tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py` se reescribe. Fuera de git, `herramientas_neon/asignar_claves.py` se retira a `herramientas_neon/retirados/` y `herramientas_neon/comprobar_version.sh` y `comprobar_guardia.sh` pasan a llamar a `db/herramientas/asignar_claves.py` de la copia del Back. Lo que la copia tenía de más se lleva a la versionada solo si esos guiones lo usan (US-171).
- **FR-077** Q24 de `db/pruebas/pruebas.sql` y de `db/plataforma/neon/controles_neon.sql` es un control de ceros con dos motivos y sin correos, `ENLACE_PENDIENTE_DE_CUENTA_DE_BAJA` (enlace pendiente y vigente de una cuenta dada de baja) y `ENLACE_USADO_SIN_CREDENCIAL` (enlace usado de una cuenta sin `acceso.credencial`). En una base sin V1_18 imprime «Q24 espera a V1_18 (spec 018), que esta base todavía no tiene.», como Q23. Q25 es informativa, fuera de la suma de ceros, como Q15, y devuelve un solo número, las cuentas activas cuyo correo no termina en `@example.invalid`, con `acceso.credencial` y sin un enlace con `usado_en >= credencial.actualizado_en`. El mensaje final es «RESULTADO: Q01 a Q14 y Q16 a Q24 devuelven 0 filas.», con el aviso «ok QNN» de `pruebas.sql`. `db/herramientas/respaldar_neon.sh` suma `enlace_activacion` a `ACCESO_SIN_DATOS` (US-172).
- **FR-078** V1_18 y `crear_rol_app.sql` se aplican en develop y en la rama principal de Neon desde el Windows, con respaldo previo, con `herramientas_neon/migrar_018.sh` (fuera de git), que sigue a `migrar_017.sh` y reanuda con `DESDE_PASO` cuando `migrar_neon.sh` se detiene en Q22. El orden de publicación es V1_18 en develop, Back en develop, Front en develop, humo local, V1_18 en la rama principal, Back en Production, Front en Production y, al final, `generar_enlaces.py` en la rama principal (US-173).
- **FR-079** El humo `e2e/humo_activacion.spec.ts` del Front corre con `scripts/api_local.sh --sin-https` en el puerto 8000 y Vite en el 5173, nunca en el 8765 ni el 5183. Genera el enlace de una cuenta de prueba con `generar_enlaces.py --local`, lo abre, activa, cierra la sesión e ingresa, y cubre la cuenta COORDINADOR, el reemplazo de una contraseña, la sesión de otra cuenta y un Back sin la ruta 26. Se niega a correr contra una dirección que no sea local. Tras publicar, `herramientas_neon/comprobar_produccion_sin_claves.sh` comprueba sin credenciales las rutas y las cabeceras de Production (US-174).
- **FR-080** El contrato del Front suma la sección 21 con las rutas 26 y 27 y la fila de `docs/specs/api-contracts.md`, antes del código. `tests/aceptacion/pasos/test_lectura_gherkin_es.py` registra los quince `.feature` de la 018 con su conteo de escenarios y casos.
- **FR-081** Ningún correo real, nombre real, token ni contraseña real entra a git, a un registro o a una salida. Un barrido de `specs/018-activacion-por-enlace` y de las pruebas de la 018 busca números de 8 cifras fuera de 99000001 a 99000099, correos que no sean de `example.invalid` ni de `ejemplo.test`, los patrones de secreto del preflight y las cuentas reales de Production, como el barrido de la 017.

### Reglas de las specs vivas (propuestas)

- **BR-ACCESO-21**: Enlace de activación con tabla, hash, vigencia, un pendiente por cuenta y un solo uso (US-157, US-159, US-170, AD-205, AD-206, AD-207).
- **BR-ACCESO-22**: Consulta y activación por las rutas 26 y 27, públicas, con 410 único, Argon2id solo con enlace vigente, sin intentos fallidos y con sesión abierta en una transacción (US-158, US-161, US-163, US-164, AD-211, AD-212, AD-224).
- **BR-ACCESO-23**: Contraseña elegida por su dueño, de 15 a 128 caracteres y distinta del correo (US-163, D-86).
- **BR-ACCESO-24**: Reemplazo de una contraseña y cierre de sesiones por el enlace (US-165, J-123).
- **BR-ACCESO-25**: Funciones del dueño, EXECUTE solo de `abet_app`, ninguno de PUBLIC ni de los roles de lectura, y la tabla fuera del respaldo (US-160, US-172, AD-221, AD-222).
- **BR-ACCESO-26**: Herramienta de enlaces, solo de Jefferson, con marca de entorno, banderas, archivos fuera de git y sin envío de correos (US-167 a US-170, AD-204, AD-230).
- Cambios fechados del 2026-12-09 en BR-ACCESO-10 (la lista pública suma las rutas 26 y 27), BR-ACCESO-16 y BR-ACCESO-19 (`asignar_claves.py` solo para `@example.invalid`, sin la bandera de correos reales).

### Key Entities

- **Enlace de activación** (`acceso.enlace_activacion`, nuevo). Guarda el hash SHA-256 del token de una cuenta, su creación, su vencimiento, su uso y su anulación. Hay a lo sumo un enlace pendiente por cuenta.
- Se leen y escriben como ya existen `acceso.usuario_autorizado`, `acceso.credencial` y `acceso.sesion`, y no se toca `acceso.intento_fallido`.

## Success Criteria *(mandatory)*

- **SC-035** La base con V1_18 guarda solo hashes de 64 caracteres hexadecimales, rechaza el token en claro, un hash repetido, un segundo pendiente, una vigencia fuera de 1 segundo a 14 días, un uso fuera de la vigencia, un enlace usado y anulado a la vez y una cuenta inexistente, y el SHA-256 de Python y el de PostgreSQL coinciden (US-157).
- **SC-036** `acceso.consultar_enlace` devuelve el correo solo de un enlace vigente de una cuenta activa, devuelve NULL en todo otro caso, no cambia la fila y acepta tokens de 1 a 128 caracteres (US-158).
- **SC-037** `acceso.activar_cuenta` gasta el enlace una sola vez con dos usos simultáneos, espera el bloqueo de la fila, usa una sola hora, vence las sesiones de la cuenta y de ninguna otra, y un hash que no es Argon2id deshace todo (US-159).
- **SC-038** Solo `abet_app` ejecuta las dos funciones, PUBLIC y los roles de lectura no, el rol no lee la tabla de enlaces ni escribe credenciales, y `crear_rol_app.sql` y `crear_roles_lectura.sql` se detienen si sobra o falta un permiso (US-160).
- **SC-039** `PUBLICAS` trae seis rutas, las dos nuevas no piden sesión ni declaran parámetros de camino ni de consulta, toda respuesta lleva `Cache-Control: no-store`, ante un token desconocido no hay `Set-Cookie` y el registro no contiene el token, el hash ni la contraseña (US-161).
- **SC-040** P11 lee el fragmento, deja la dirección en `#/activar` antes de pedir nada, guarda el token solo en memoria, muestra el correo y los campos con un enlace vigente, se alcanza con el teclado a 375 px, no afirma que el enlace no sirve ante un fallo de red y `vercel.json` trae las dos cabeceras (US-162).
- **SC-041** La activación guarda una credencial Argon2id, gasta el enlace, cierra la sesión previa y abre la nueva en una transacción, rechaza una contraseña de largo o correo inválidos sin gastar el enlace, calcula el Argon2id solo con un enlace vigente, lleva a cada rol a su pantalla y no suma intentos fallidos (US-163).
- **SC-042** Un enlace que no sirve recibe el mismo 410 con cuerpos y cabeceras idénticos en las dos rutas, sin cookies ni filas nuevas, y P11 lo muestra sin campos y con «Ir a ingresar» (US-164).
- **SC-043** El enlace de una cuenta con contraseña la reemplaza y cierra sus sesiones, la vieja deja de servir tras el reemplazo y sigue sirviendo antes, un enlace vencido no la cambia y la respuesta no revela si había contraseña (US-165).
- **SC-044** P1 muestra el texto de D-85, la API no distingue una cuenta sin contraseña de una desconocida y el límite de cinco fallos no cambia (US-166).
- **SC-045** La herramienta sin `--aplicar` no escribe nada y dice el estado de cada cuenta, con `--aplicar` guarda un enlace por cuenta sin contraseña, y rechaza sin escribir una cuenta inexistente, dada de baja o con contraseña sin `--incluir-con-clave` (US-167).
- **SC-046** Los archivos quedan fuera de git con modo 700 y 600, traen el enlace en el fragmento, el asunto, el saludo y el vencimiento en hora de Lima de la base, la herramienta no muestra un token ni envía un correo, y `--limpiar` borra solo carpetas vencidas dentro de la salida (US-168).
- **SC-047** El enlace usa la dirección de su rama, la principal exige `--confirmo-principal`, una marca que no corresponde a la rama se rechaza, y el camino por el Windows lleva las claves por la entrada estándar y nunca el token (US-169).
- **SC-048** Reenviar anula el pendiente y crea uno nuevo en una transacción, el anterior deja de servir y la corrida en seco no anula nada (US-170).
- **SC-049** `asignar_claves.py` rechaza todo correo que no sea `@example.invalid` con cualquier marca, sigue sirviendo a las cuentas de prueba y ya no define la bandera de correos reales (US-171).
- **SC-050** Q24 da cero filas con la base sana y una fila por motivo sin mostrar correos, Q25 cuenta las contraseñas reales que ningún enlace reemplazó, el mensaje final nombra Q01 a Q14 y Q16 a Q24 y el respaldo no lleva los hashes (US-172).
- **SC-051** V1_18 se aplica en el clúster desechable con las pruebas en verde, no cambia filas existentes, migra una base sin el rol de la aplicación y el plan fija el orden de publicación, con la verificación manual en las dos ramas de Neon desde el Windows (US-173).
- **SC-052** El humo recorre el enlace de punta a punta en local, cubre la cuenta COORDINADOR, el reemplazo, la sesión de otra cuenta y un Back sin la ruta 26, y se niega a correr contra una dirección que no es local (US-174).
- **SC-053** Ningún archivo de la 018 trae un correo real, un token, una contraseña real ni un número de 8 cifras fuera del rango inventado (FR-081).

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| D-83 | ¿Quién genera los enlaces? | Jefferson con la herramienta, escribiendo en Neon solo desde el Windows. Alternativa, la coordinación desde la app, diferida, con función emisora propia y `generado_por` | Jefferson |
| D-84 | ¿Se borra, pasada una fecha, la contraseña de quien no activó? | No. La contraseña vieja sigue hasta que se use un enlace. Alternativa, borrarla en una fecha que fije el cliente | Cliente |
| D-85 | ¿Qué dice la app a quien necesita un enlace nuevo? | P1 manda a la coordinación de la carrera, que pide el enlace, y el 410 manda a responder al correo que trajo el enlace. Alternativa, un solo canal | Cliente |
| D-86 | ¿Cuál es el largo mínimo de la contraseña? | 15, como pide NIST SP 800-63B-4 para una contraseña que es el único factor, con 128 de máximo y distinta del correo. Alternativas, 10 o 12 | Cliente |
| D-87 | Cuando los profesores escriben su propia contraseña, ¿con qué cuenta queda registrada la carga que Jefferson sube con el export que le pasa la coordinación? | Primero, el profesor sube tras activar (opción d). Si el enlace todavía no se envió, Jefferson sube con la cuenta del profesor antes de enviarlo (opción e, transitoria). Si el profesor ya activó y no puede subir, Jefferson usa `python -m abet_carga cargar … --correo <profesor>` desde el Windows (opción a), que hoy pide instalar dependencias con su permiso. En (a) y (e) Jefferson anota fuera de git el `carga_id`, la fecha y el correo, porque `abet.carga.subida_por` y la hoja «Constancia» del R-17 dirán el profesor. Alternativas, (b) una cuenta COORDINADOR de Jefferson con filas en `acceso.docente_seccion`, la peor según la lente de la carga, y (c) el Director sube sin fila, que cambia D-11, BR-ACCESO-08 y BR-ACCESO-17 | Cliente |
| J-121 | ¿Cuánto dura un enlace y cuántas veces sirve? | 7 días por omisión, tope de 14 en la base, un solo uso y un solo pendiente por cuenta, y un enlace nuevo anula los pendientes en la misma transacción. Alternativa, 30 días de tope | Jefferson |
| J-122 | ¿Qué guarda la base del token? | Solo su SHA-256 en hexadecimal, y las funciones reciben el token y calculan el hash adentro. Alternativa descartada, recibir el hash | Jefferson |
| J-123 | ¿Qué pasa con quien ya tiene contraseña? | Recibe enlace solo con `--incluir-con-clave`, y su contraseña vieja vale hasta que use el enlace, que la reemplaza y cierra sus sesiones. Alternativa, rechazar a quien ya tiene contraseña | Jefferson |
| J-124 | ¿Cómo se reenvía un enlace vencido? | Jefferson vuelve a correr la herramienta con ese correo, y la corrida anula el pendiente y crea otro. Alternativa, una ruta de reenvío en la app, diferida | Jefferson |
| J-125 | ¿Cómo responde la app a un enlace que no sirve? | Un 410 único con `ENLACE_NO_SIRVE` en las rutas 26 y 27. Alternativa, 404 para desconocido y 410 con un texto para vencido y otro para usado (crítico, AD-227) | Jefferson |

### Decisiones de arquitectura de la auditoría

| ID | Decisión | Veredicto |
| --- | --- | --- |
| AD-204 | Jefferson genera los enlaces con `db/herramientas/generar_enlaces.py` y `generar_enlaces.sql`, que corren en su Mac y escriben en Neon desde el Windows. La coordinación no genera enlaces en este sprint | SE_SOSTIENE |
| AD-205 | Tabla `acceso.enlace_activacion` con `expira_en`, tope de 14 días, `ck_enlace_activacion_uso` y `uq_enlace_activacion_pendiente`, sin reutilizar `acceso.codigo_acceso` | SE_SOSTIENE con ajustes |
| AD-206 | El token es `secrets.token_urlsafe(32)` en la Mac y la base guarda su SHA-256 en hexadecimal, con una prueba de que el de Python y el de PostgreSQL coinciden | SE_SOSTIENE |
| AD-207 | Vigencia de 7 días por omisión, un solo uso y un solo pendiente por cuenta. El enlace nuevo anula los pendientes en la misma transacción | SE_SOSTIENE |
| AD-208 | La aplicación escribe la credencial solo con una función `SECURITY DEFINER` del dueño. Se aplica como AD-220, AD-221 y AD-223 | CAMBIAR, resuelta |
| AD-209 | `acceso.consultar_enlace(p_token text)` devuelve el correo o NULL y no escribe | SE_SOSTIENE con la firma por token |
| AD-210 | El token viaja en el fragmento de la dirección del Front y en el cuerpo de los POST. Se aplica como AD-225 y el riesgo del historial global queda escrito | DUDOSA, resuelta |
| AD-211 | Rutas 26 y 27 públicas con la raíz `/api/activacion`, en la lista cerrada de BR-ACCESO-10 y con `Cache-Control: no-store` | SE_SOSTIENE |
| AD-212 | La ruta 27 abre la sesión en una sola transacción y cierra la sesión previa que el navegador traiga | SE_SOSTIENE con la sesión previa |
| AD-213 | Contraseña de 15 a 128 caracteres y distinta del correo, con 422 de detalle propio en la ruta (D-86) | CAMBIAR, resuelta |
| AD-214 | Una cuenta con contraseña recibe enlace solo con `--incluir-con-clave`, y el enlace usado la reemplaza y cierra sus sesiones | SE_SOSTIENE |
| AD-215 | `asignar_claves.py` queda solo para cuentas `@example.invalid`. Se aplica con AD-232 | SE_SOSTIENE |
| AD-216 | Salida en una carpeta nueva por corrida, fuera de git, con archivos por cuenta y un `resumen.csv` sin tokens. Se aplica con AD-230 | SE_SOSTIENE con ajustes |
| AD-217 | Q24 en `pruebas.sql` y `controles_neon.sql`, ampliada a dos motivos y sin correos | SE_SOSTIENE ampliada |
| AD-218 | V1_18 y `crear_rol_app.sql` en develop y en la rama principal desde el Windows, con respaldo previo y `herramientas_neon/migrar_018.sh` | SE_SOSTIENE |
| AD-219 | Orden de publicación completo, V1_18 en develop, Back en develop, Front en develop, humo local, V1_18 en la principal, Back en Production, Front en Production y `generar_enlaces.py` en la principal | CAMBIAR, resuelta |
| AD-220 | `acceso.activar_cuenta(p_token text, p_hash_clave text)` recibe el token y calcula el hash adentro, porque un hash expuesto sería una credencial | Del crítico, se aplica |
| AD-221 | V1_18 hace `REVOKE ALL … FROM PUBLIC` sobre las dos funciones y concede EXECUTE solo a `abet_app`. Los bloques DO de `crear_rol_app.sql` y `crear_roles_lectura.sql` lo comprueban | Del crítico, se aplica |
| AD-222 | `crear_rol_app.sql` exige que el conjunto de funciones de `acceso` que el rol ejecuta sea exactamente las dos nuevas | Del crítico, se aplica |
| AD-223 | Higiene de la función, `search_path = pg_catalog, pg_temp`, nombres con esquema, sin SQL dinámico, VOLATILE y una sola hora `clock_timestamp()` después del bloqueo | Del crítico, se aplica |
| AD-224 | El Argon2id se calcula solo con un enlace vigente. La ruta 27 consulta primero y responde 410 sin hash si el enlace no sirve | Del crítico, se aplica |
| AD-225 | El Front lee `#/activar/<token>` al cargar el módulo, guarda el token solo en memoria, reemplaza el fragmento antes de cualquier petición y muestra P11 fuera del árbol de la sesión | Del crítico, se aplica |
| AD-226 | `vercel.json` suma `Referrer-Policy: no-referrer` y `Content-Security-Policy: frame-ancestors 'none'` para toda ruta | Del crítico, se aplica |
| AD-227 | Respuestas distintas por estado, 404 para desconocido y 410 con un texto para vencido y otro para usado | Descartada, queda como alternativa de J-125. Se aplica el 410 único |
| AD-228 | Nombres únicos, `expira_en`, `/api/activacion`, `--incluir-con-clave`, marcas `ENLACES_*` y P11 «Activar cuenta» | Del crítico, se aplica |
| AD-229 | Q25 informativa, fuera de la suma de ceros, que cuenta las contraseñas de personas reales que ningún enlace reemplazó | Del crítico, se aplica |
| AD-230 | La herramienta crea la carpeta con 700 y los archivos con 600, los verifica, rechaza un destino con `.git` en un ancestro y trae `--limpiar` | Del crítico, se aplica |
| AD-231 | `generar_enlaces.py` admite cuentas COORDINADOR además de PROFESOR | Del crítico, se aplica |
| AD-232 | Se retira `herramientas_neon/asignar_claves.py` y queda solo la versionada | Del crítico, se aplica |
| AD-233 | Las rutas viven en `app/rutas/activacion.py` y su lógica en `app/activacion.py`, que reutiliza `app/sesion.py` sin cambiar el ingreso | Del líder |
| AD-234 | La prueba de dos usos simultáneos usa dos conexiones de psycopg, la primera con la fila bloqueada en una transacción abierta y la segunda en un hilo | Del líder |
| AD-235 | El humo local usa `scripts/api_local.sh --sin-https` en el puerto 8000 y Vite en el 5173, nunca el 8765 ni el 5183 | Del líder |

## Dependencias

- La spec 017 y la versión 0.6.0 de `develop` en el Back y el Front. La suite de partida de `develop` (0ecca1c) da 3651 pruebas aprobadas y 15 omitidas, y Vitest del Front 738 aprobadas y 1 pendiente en 47 archivos.
- La spec 011 (PR #89 del Back y #69 del Front) reserva las rutas 23 a 25, la sección 17 del contrato, P9, P10 y J-114. Esta spec usa las rutas 26 y 27, la sección 21 y P11, y si la 011 se fusiona antes cambia solo el número de pantalla.
- `develop` está congelada hasta el 2026-12-12 (J-56 y J-81). Las P1 se escriben y prueban en sus ramas y el texto de P1 (US-166) se informa antes de fusionarlo.
- Los permisos de Jefferson para instalar dependencias en el Windows, si usa la opción (a) de D-87.

## Supuestos

- Las 5 cuentas reales de Production reciben su enlace con `--incluir-con-clave`, y las cuentas nuevas de la próxima programación docente lo reciben sin la bandera.
- El mensaje de cada profesor lo copia y envía Jefferson a mano, y el sistema nunca envía correos.
- Tras un rechazo por no coincidir las dos contraseñas, P11 vacía los campos y lleva el foco a «Contraseña nueva», igual que tras un 422. Es un valor provisional del Front que Jefferson puede cambiar sin tocar la API.
- El código de salida 2 de `ENLACES_ARGUMENTOS` y `ENLACES_SALIDA` sigue la lectura de «Salida 1 en un rechazo y 2 sin conexión» de la síntesis, que sale con 2 todo rechazo previo a abrir la conexión. La implementación (2026-12-09) deja el 3 para el Windows o la base que no responden, como `asignar_claves.py`, y el 4 para los archivos que fallan después de guardar en la base.
- Q25 cuenta las cuentas cuyo correo no termina en `@example.invalid`, y los escenarios usan `ejemplo.test` para el papel de una persona real.
- La carpeta de salida de los archivos de enlaces la elige Jefferson fuera de cualquier repositorio.

## Fuera de alcance

- La generación de enlaces por la coordinación desde la app, su estado de activación, su reenvío y la pantalla de cuentas de profesores (C-139 a C-144), que forman una épica diferida con una función emisora propia y su rastro `generado_por`.
- Las fuentes `--programacion` y `--periodo` de la herramienta (C-120).
- La columna `abet.carga.subida_con` y el cambio de `puede_subir` para distinguir el origen de una carga (C-161).
- Una ruta de reenvío en la app, el borrado de la contraseña de quien no activó (D-84) y los límites de peticiones de las rutas públicas.
- El envío de correos por el sistema.
- Cambios en el ingreso con contraseña, en el límite de intentos y en las rutas 1 a 22.
- La ayuda sobre el almacenamiento de contraseñas en navegadores y la recuperación de contraseña por correo con código (US-20).
