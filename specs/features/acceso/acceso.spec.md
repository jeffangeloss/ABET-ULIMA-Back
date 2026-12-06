---
name: Acceso
description: Usuarios autorizados en el esquema acceso, sesión con contraseña asignada en la cookie abet_sesion, límite de intentos y visibilidad por acceso.docente_seccion.
targets:
  - ../../../app/sesion.py
  - ../../../app/permisos.py
  - ../../../app/rutas/*.py
  - ../../../scripts/asignar_clave.py
  - ../../../db/migration/V1_09__crear_acceso.sql
  - ../../../db/herramientas/cargar_programacion.py
  - ../../../db/herramientas/cargar_programacion.sql
  - ../../../db/plataforma/neon/secciones_sin_docente.sql
  - ../../../db/migration/V1_14__crear_coordinacion_alcance.sql
  - ../../../db/migration/V1_16__nombre_del_usuario.sql
  - ../../../db/plataforma/neon/profesores_sin_nombre.sql
  - ../../../db/datos/alcance_coordinacion_ambiental.sql
  - ../../../db/herramientas/registrar_coordinacion.py
  - ../../../db/plataforma/neon/crear_rol_app.sql
  - ../../../db/herramientas/asignar_claves.py
  - ../../../db/herramientas/asignar_claves.sql
---

# Acceso

> **Estado al 2026-12-03.** BR-ACCESO-16 llega con la fase 1 de la spec 013 (T010), escrita antes de su código. **Estado al 2026-11-25.** BR-ACCESO-15 llega de la fase 1 de la spec 010 (T010), escrita antes de su código, con los cambios fechados de BR-ACCESO-01 y BR-ACCESO-11. **Estado al 2026-11-23.** BR-ACCESO-12 llega de la etapa B de la spec 007 (FR-014), que construye la spec 008, y BR-ACCESO-13 y BR-ACCESO-14 de la fase 1 de la spec 008 (T010), con los cambios fechados de BR-ACCESO-07 y BR-ACCESO-08, todos escritos antes de su código. **Estado al 2026-11-22.** BR-ACCESO-11 llega con la spec 006 (T010), junto con el guion de la programación docente y sus pruebas, y su línea de Verification con T050. **Estado al 2026-11-18.** BR-ACCESO-10 y los cambios fechados de BR-ACCESO-07 y BR-ACCESO-08 llegan con la fase 1 de la spec 004 (T010), escritos antes de su código. **Estado al 2026-11-17.** BR-ACCESO-07 y BR-ACCESO-08 suman el reemplazo y la lista de cargas del corte 2 (T080), escritos antes de su código, y BR-ACCESO-09 espera a T018. **Estado al 2026-10-30.** Reglas de la fase 1 de contrato (T013), escritas antes del código. Los archivos de `targets` nacen en las fases 2 y 3, y los nombres de tablas, columnas y restricciones de `acceso` salen de `V1_09__crear_acceso.sql` (T024) y los permisos de `abet_app`, de `db/plataforma/neon/crear_rol_app.sql` (T025). La sección Verification se llenó el 2026-10-30 con la corrida del corte 1 (T061); las reglas del corte 2 la reciben con T088.

Esta spec viva fija quién entra al sistema, cómo viaja su sesión y qué secciones alcanza cada rol en la interfaz de programación de aplicaciones (application programming interface, API). Cada regla de negocio (business rule, BR) nombra su fuente en `specs/001-mvp-carga-r17/spec.md`, sean historias de usuario (user stories, US), requisitos funcionales (functional requirements, FR), criterios de éxito (success criteria, SC) o decisiones abiertas (D de la carrera y J de Jefferson). Cada regla nombra también la restricción de la base que la respalda y el escenario que la prueba, citado por su título, casi siempre de `specs/001-mvp-carga-r17/aceptacion/acceso.feature`. Los textos entre «» son literales, y lo marcado «(propuesta)» no está fijado en las decisiones de la spec, como en los `.feature`, aunque algún escenario ya lo compruebe. Las reglas del corte 2 llevan esa marca en su título. Todos los correos de los ejemplos son de prueba, con el dominio reservado `example.invalid`.

## User Stories

| ID | Descripción | Corte |
| --- | --- | --- |
| US-04 | Registrar usuarios autorizados y docentes por sección | 1 |
| US-05 | Iniciar sesión con contraseña asignada | 1 |
| US-06 | Ver solo las secciones propias del periodo (la regla de visibilidad) | 1 |
| US-20 | Recibir el código de acceso en el correo institucional | 2 |
| US-38 | El reporte solo muestra mis secciones (spec 004) | spec 004 |
| US-55 | Cargar la programación docente con una corrida en seco antes de escribir (spec 006) | spec 006 |
| US-56 | Lo que ya está en la base no se borra ni cambia sin aviso (spec 006) | spec 006 |
| US-57 | Un archivo con errores no deja nada a medias (spec 006) | spec 006 |
| US-58 | Saber qué secciones quedan sin profesor antes de la semana 15 (spec 006) | spec 006 |
| US-64 | La ruta 17 da a la coordinación la etapa de cada sección (spec 007, la regla de lectura) | spec 007 |
| US-70 | La coordinación de una carrera ve solo su carrera (spec 008) | spec 008 |
| US-71 | La coordinación de Química General ve todas las secciones de su curso (spec 008) | spec 008 |
| US-72 | Registro de la coordinación del curso con corrida en seco (spec 008) | spec 008 |
| US-95 | La base guarda el nombre del profesor en `acceso` (spec 010, propuesta) | spec 010 |
| US-96 | La programación docente trae el nombre del profesor (spec 010, propuesta) | spec 010 |
| US-99 | El nombre sale solo en D10 y git solo lleva nombres inventados (spec 010, propuesta) | spec 010 |
| US-116 | Contraseñas para los correos reales de develop (spec 013, propuesta) | spec 013 |

## Business Rules

### BR-ACCESO-01: Usuarios autorizados en un esquema aparte
- `V1_09__crear_acceso.sql` crea el esquema `acceso` aparte de `abet`, porque la consulta de control Q04 falla si `abet` tiene columnas con nombres o datos de contacto y los usuarios tienen correo.
- `acceso.usuario_autorizado` guarda el correo normalizado, en minúscula y sin espacios, una sola vez (`uq_usuario_autorizado_correo` y `ck_usuario_autorizado_correo`), el rol PROFESOR o COORDINADOR (`ck_usuario_autorizado_rol`), `activo` y `creado_en`. Un usuario se da de baja con `activo` falso y nunca se borra.
- `acceso.docente_seccion` asigna una sección a un profesor una sola vez (`uq_docente_seccion`) y solo con una sección que existe en `abet.seccion` (`fk_docente_seccion_seccion`).
- `acceso.credencial` guarda el hash Argon2id de la contraseña, `acceso.sesion` el hash del token, el usuario, `creada_en` y `expira_en`, y `acceso.codigo_acceso` el hash del código del corte 2 (BR-ACCESO-09). `acceso.intento_fallido` guarda de cada intento fallido `hash_cuenta`, el hash del correo normalizado con el secreto de la aplicación, y nunca el correo. Ese hash es un código de autenticación de mensajes basado en hash (hash-based message authentication code, HMAC), como fija BR-ACCESO-05. Ninguna tabla guarda una contraseña, un token ni un código en claro.
- `abet.carga.subida_por` apunta a `acceso.usuario_autorizado` (`fk_carga_subida_por`) y queda nulo en las cargas anteriores a V1_09.
- `db/datos/periodo_2026_2_inventado.sql` registra activos a `coordinacion@example.invalid` con el rol COORDINADOR y a `docente410@example.invalid` y `docente411@example.invalid` con el rol PROFESOR (valor provisional de D-13). Asigna la 410 de 450002 en 2026-2 a `docente410@example.invalid` y la 411 a `docente411@example.invalid`, no asigna secciones al coordinador y no crea credenciales.
- Q04 devuelve 0 filas, y la consulta Q15 (propuesta), que aplica el filtro de Q04 al esquema `acceso`, devuelve solo la columna del correo de `acceso.usuario_autorizado`.
- **Cambio del 2026-11-25 (spec 010, US-95, propuesta).** `acceso.usuario_autorizado` suma la columna opcional `nombre` (BR-ACCESO-15). El comentario del esquema `acceso` deja de decir que el correo es el único dato de contacto, y Q15 pasa a devolver exactamente `usuario_autorizado.correo` y `usuario_autorizado.nombre`. Q04 no cambia y sigue en 0 filas.
- **Fuente**: US-04, FR-003, FR-006, D-13, Principio II de la constitución y plan.md (Complexity Tracking).
- **Prueba** (`base_neon.feature`): «V1_09 crea el esquema acceso y los motivos nuevos», «Las cargas anteriores a V1_09 conservan subida_por nulo», «El script de datos registra a los usuarios de prueba y sus secciones», «La base rechaza un registro de acceso inválido» y «Los correos solo viven en acceso.usuario_autorizado».

### BR-ACCESO-02: Contraseña asignada con hash Argon2id
- En el corte 1 el usuario entra con la contraseña que le asigna el administrador técnico (J-03). El comando `scripts/asignar_clave.py` (propuesta) lee la contraseña por la entrada estándar sin mostrarla y guarda en `acceso.credencial` solo su hash Argon2id, que empieza por «$argon2id$» (`ck_credencial_hash`).
- El comando corre con la conexión directa del dueño de la base y no con `abet_app` (propuesta), y el texto de la contraseña no aparece en ninguna fila de `acceso`, en la salida del comando ni en un archivo del repositorio.
- **Fuente**: US-05 (escenario 7), FR-009, J-03 y T036.
- **Prueba**: «El administrador técnico asigna una contraseña por comando».

### BR-ACCESO-03: Ingreso y cookie abet_sesion
- `POST /api/sesion` recibe un cuerpo JSON (JavaScript Object Notation) con `correo` y `contrasena`, normaliza el correo sin espacios y en minúscula y compara la contraseña con el hash Argon2id de `acceso.credencial`. Así, « Docente410@EXAMPLE.invalid » entra como `docente410@example.invalid`.
- Con credenciales correctas responde 200 con el correo normalizado y el rol, como `{ "correo": "docente410@example.invalid", "rol": "PROFESOR" }`, y fija la cookie `abet_sesion` con HttpOnly, Secure, SameSite=Lax y Max-Age 43200, que son 12 horas, sin atributo Domain. `Path=/` es (propuesta).
- El valor de la cookie es un token aleatorio. `acceso.sesion` gana 1 fila con el SHA-256 (Secure Hash Algorithm de 256 bits) del token en hexadecimal (`ck_sesion_token` y `uq_sesion_token`), nunca con el token. `abet_app` inserta solo `usuario_id` y `hash_token`, y la base pone `creada_en` y `expira_en`, que queda 12 horas después (`ck_sesion_vigencia`).
- El cuerpo de ninguna respuesta trae el token, y el registro de la aplicación no guarda la contraseña ni el valor de la cookie, porque ninguna credencial entra a los registros (Principio II de la constitución).
- La sesión viaja solo en la cookie y nunca en `localStorage`. La cookie es de primera parte porque el `vercel.json` del Front reescribe `/api/:path*` hacia el Back.
- **Fuente**: US-05, FR-009, FR-023, Principios II y VI de la constitución y ADR-004 del Front.
- **Prueba**: «Un usuario autorizado entra con su contraseña» y «El correo se compara sin espacios ni mayúsculas»; en el piloto, «La cookie de sesión es de primera parte y nunca pasa por el almacenamiento del navegador» (`despliegue.feature`).

### BR-ACCESO-04: Un solo 401 para todo intento fallido
- Un correo desconocido, un usuario sin contraseña, un usuario inactivo y una contraseña errada reciben el mismo 401 con `{ "detail": "Correo o contraseña incorrectos." }`, sin la cabecera Set-Cookie y sin fila nueva en `acceso.sesion`, para no revelar quién está autorizado.
- **Fuente**: US-05 (escenarios 2 y 3), FR-009 y Principio VI de la constitución.
- **Prueba**: «Un intento fallido no revela si el correo está autorizado» y «Un usuario dado de baja deja de entrar».

### BR-ACCESO-05: Límite de intentos de ingreso
- Cinco intentos fallidos seguidos de un mismo correo en 15 minutos hacen que el sexto responda 429 con `{ "detail": "Demasiados intentos. Espere 15 minutos." }` aunque traiga la contraseña correcta, sin crear sesión, y el límite no bloquea a otro correo (valores provisionales, propuesta).
- La cuenta vive en la base, porque las funciones de Vercel no comparten memoria entre peticiones. Cada intento fallido suma una fila a `acceso.intento_fallido` con `hash_cuenta`, el hash del correo normalizado con el secreto de la aplicación, y la base pone `intentado_en`. Este hash es el HMAC con SHA-256 del correo normalizado como en BR-ACCESO-03, en hexadecimal minúscula (`ck_intento_fallido_hash`). `abet_app` lee la tabla e inserta solo `hash_cuenta`, y el índice `ix_intento_fallido_cuenta` sostiene el conteo por hash y hora.
- La cuenta no depende de que el correo esté registrado, porque la tabla no tiene clave foránea hacia `acceso.usuario_autorizado`. Un correo desconocido, un usuario sin contraseña, un usuario inactivo y una contraseña errada suman un intento fallido, y con 5 intentos fallidos del mismo hash en los últimos 15 minutos la API responde este 429 a cualquiera de ellos. Así, el sexto intento tampoco distingue un correo registrado de uno que no lo está (BR-ACCESO-04).
- Para un usuario que existe, los intentos fallidos anteriores a su último ingreso correcto, que es su `acceso.sesion.creada_en` más reciente, no cuentan. De este modo la serie de intentos fallidos seguidos vuelve a empezar sin UPDATE ni DELETE, porque `abet_app` no actualiza `acceso.credencial` ni borra filas (US-02), y el dueño de la base retira las filas viejas cuando haga falta.
- La clave del HMAC se deriva de `SESION_SECRETO` con la etiqueta «acceso.intento_fallido» (propuesta), y la tabla nunca guarda el correo tecleado.
- **Fuente**: US-05 (escenario 4), FR-009, ADR-004 del Front (invariante 5), `ck_intento_fallido_hash` e `ix_intento_fallido_cuenta`.
- **Prueba**: «Cinco intentos fallidos bloquean el correo por 15 minutos».

### BR-ACCESO-06: Sesión vigente leída de la base en cada petición
- Toda ruta salvo `POST /api/sesion`, `DELETE /api/sesion` y, en el corte 2, `POST /api/sesion/codigo` lee la cookie, busca en `acceso.sesion` una fila vigente de un usuario activo y lee su rol y sus secciones desde la base. Sin cookie, con la sesión vencida o con el usuario inactivo responde 401, sin datos y sin escribir en `archivo_origen` ni en `carga`.
- `GET /api/sesion` responde 200 con el correo y el rol del usuario.
- `DELETE /api/sesion` con la cookie de una sesión vigente responde 204, devuelve la cookie con Max-Age 0 y adelanta el vencimiento de la fila a la hora del cierre, sin borrarla, porque `abet_app` no borra (US-02). El cierre es un UPDATE que fija `expira_en` en `least(expira_en, clock_timestamp())`, el único que el rol puede hacer en `acceso`. El `least()` deja igual una sesión ya vencida, porque una hora posterior a `creada_en` más 12 horas viola `ck_sesion_vigencia`. Después, la cookie anterior recibe 401. Sin sesión también responde 204, para que cerrar sesión nunca falle (propuesta).
- El 401 de una ruta con la sesión vencida trae «La sesión venció. Ingrese otra vez.» (propuesta).
- **Fuente**: US-05 (escenarios 3, 5 y 6), US-06 (escenario 6), FR-009, FR-010 y Principio VI de la constitución.
- **Prueba**: «Cerrar la sesión vence la cookie y la fila», «Una sesión vencida no da acceso», «Un usuario dado de baja deja de entrar», «Sin sesión ninguna ruta de datos responde» y «Sin sesión no hay lista».

### BR-ACCESO-07: Visibilidad por acceso.docente_seccion
- Los de arriba ven hacia abajo y los de abajo no ven hacia arriba. El profesor ve solo las secciones que `acceso.docente_seccion` le asigna, y el coordinador ve todas las de la carrera sin filas propias en `acceso.docente_seccion`.
- La regla tiene un solo dueño, `app/permisos.py`, que usan las rutas de secciones, cargas, constancia y R-17, el reporte de medición de la sección, y en el corte 2 la lista de cargas, que parte de las mismas secciones visibles (BR-CARGA-20). Las demás specs vivas solo repiten el caso de su propia ruta.
- En el producto mínimo viable (minimum viable product, MVP), con una sola carrera, las secciones de la carrera son las del periodo cuyas asignaturas están en el catálogo vigente de Ambiental (propuesta).
- **Fuente**: US-06, FR-010, J-02 y Principio VI de la constitución.
- **Prueba**: «El profesor ve únicamente su sección» y «El coordinador ve todas las secciones de la carrera»; con un profesor que dicta tres secciones de dos asignaturas, «El profesor de varias secciones ve sus tres secciones y ninguna otra» (`varias_secciones.feature`).
- **Cambio del 2026-11-18 (spec 004, US-38 y US-44).** `GET /api/resultados`, la ruta 12 del contrato, aplica esta misma regla con `secciones_visibles()` y sin una condición de alcance propia. El profesor ve los logros solo de sus secciones y el coordinador los de todas las de la carrera, sin filas propias en `acceso.docente_seccion` (BR-RESULTADOS-02 y BR-RESULTADOS-10). **Prueba**: «El reporte del profesor de varias secciones no trae las de otros profesores», «Cada profesor de una sección ve solo la suya» y «El alcance se lee de la base en cada petición» (`specs/004-reportes-docente/aceptacion/alcance_y_privacidad.feature`), y «El coordinador ve las cinco secciones del periodo» (`specs/004-reportes-docente/aceptacion/resultados.feature`).
- **Cambio del 2026-11-23 (spec 008, US-70 y US-71).** El alcance del coordinador deja de ser toda sección de una asignatura del plan de estudios de cualquier catálogo vigente del periodo y sale de sus filas en `acceso.coordinacion_alcance` (BR-ACCESO-13). La coordinación de Ambiental, con su fila de la carrera AMB, ve las secciones de las asignaturas del plan de estudios del catálogo vigente de Ambiental en el periodo, así que conserva la 410 y la 411 en 2026-2 y no ve ninguna sección de 5643 en 2026-1, y la coordinación de un curso ve las secciones de su asignatura en su periodo. El profesor sigue con `acceso.docente_seccion`, y `app/permisos.py` sigue siendo el único dueño de la regla. **Prueba**: «La coordinación de Ambiental no ve las secciones de Química General», «La coordinación de Ambiental conserva lo que ya veía», «La coordinación del curso ve las secciones de 5643 en orden y ninguna otra» y «El profesor del curso sigue viendo solo su sección» (`specs/008-ciclo-quimica-industrial/aceptacion/alcance_coordinacion.feature`).

### BR-ACCESO-08: Un solo 403 para lo que no está a cargo del usuario
- Una ruta de sección, de carga, de constancia o del R-17 fuera del alcance del usuario responde 403 con `{ "detail": "La sección no está a su cargo." }`, sin datos de esa sección ni de su carga y sin escribir en `archivo_origen`, `carga` ni `estudiante`.
- En el corte 1 solo sube el profesor asignado, así que el coordinador recibe ese 403 al subir un export, aunque recibe 200 en las rutas de lectura (secciones, constancia y R-17) de cualquier sección de la carrera. En el corte 2 la subida de una carga nueva sigue igual, y `app/permisos.puede_reemplazar()` deja reemplazar al profesor en sus secciones y al coordinador en cualquiera de la carrera (valor provisional de D-11, BR-CARGA-19). Un profesor que pide el reemplazo en una sección ajena recibe ese mismo 403, y la lista de cargas con el `seccion_id` de una sección ajena también (BR-CARGA-20).
- Conocer un identificador ajeno solo produce 403, porque la API comprueba el alcance en cada petición. Una sección o una carga que no existe recibe el mismo 403 (propuesta), y la decisión sigue abierta en la sección 9 de `docs/03-api/contrato.md` del Front.
- **Fuente**: US-06 (escenarios 4 y 8), US-07 (escenarios 6 y 7), US-15 (escenario 4), US-16 (escenario 6), FR-010, SC-009 y D-11.
- **Prueba**: «El profesor no alcanza una sección ajena escribiendo la ruta» (`acceso.feature`), «Un profesor no sube a una sección que no tiene asignada» y «El coordinador no sube en el corte 1» (`carga.feature`), «El R-17 de la 410 según quién lo pide» y «La constancia de la 410 según quién la pide» (`r17_constancia.feature`) y «El profesor de varias secciones no alcanza una sección que no dicta» (`varias_secciones.feature`); en el corte 2, «El profesor no reemplaza la carga de otra sección», el ejemplo del coordinador de «El export corregido reemplaza a la carga con el error» y «El profesor ve solo las cargas de su sección» (`reemplazo_y_cargas.feature`).
- **Cambio del 2026-11-18 (spec 004, US-38).** La ruta 12 no recibe identificadores de sección ni de carga (J-23), así que no tiene un 403 propio, y un `seccion_id` en su consulta deja la respuesta igual (BR-RESULTADOS-01). BR-ACCESO-10 exige este mismo 403 en cada ruta que recibe un identificador, con una prueba que las recorre todas. **Prueba**: «Un seccion_id en la consulta no abre otra sección» y «Ninguna ruta con datos responde sin sesión» (`specs/004-reportes-docente/aceptacion/alcance_y_privacidad.feature`).
- **Cambio del 2026-11-23 (spec 008, US-70 y US-71).** El 403 «La sección no está a su cargo.» alcanza también a la coordinación fuera de su alcance, en la lista de cargas con `seccion_id`, en la constancia y en el R-17. La coordinación de Ambiental lo recibe con una sección o una carga de Química, y la coordinación de un curso con una de otro curso. `puede_reemplazar()` sigue el alcance, así que la coordinación de un curso reemplaza solo en su curso y su periodo (valor provisional de D-52, como D-11), y `puede_subir()` sigue sin dejar a ninguna coordinación una carga nueva. **Prueba**: «Una sección o una carga de Química pedida por la coordinación de Ambiental responde el 403 de siempre», «La coordinación del curso no alcanza otro curso», «La coordinación del curso no sube una carga nueva» y «La coordinación del curso reemplaza en su curso con el valor provisional de D-52» (`specs/008-ciclo-quimica-industrial/aceptacion/alcance_coordinacion.feature`).

### BR-ACCESO-09: Código de acceso por correo (corte 2)
- `POST /api/sesion/codigo` responde 202 con `{ "detail": "Si el correo está autorizado, recibirá un código en unos minutos." }` exista o no el correo, esté activo o no y aunque no tenga la forma de un correo, y solo envía el código a un usuario autorizado y activo.
- El código tiene 6 dígitos, vale 10 minutos, sirve una sola vez y admite 5 intentos (`ck_codigo_acceso_vigencia` y `ck_codigo_acceso_intentos`), y `acceso.codigo_acceso` guarda solo su hash (valores provisionales).
- El código se verifica en `POST /api/sesion` con el correo y el código (propuesta) y abre la sesión de BR-ACCESO-03. Un código vencido, usado o con 5 intentos fallidos responde 401 con «El código venció. Pida uno nuevo.», «El código ya se usó. Pida uno nuevo.» o «El código ya no es válido. Pida uno nuevo.».
- Más de 3 pedidos de un correo en 15 minutos reciben la misma respuesta 202 y no envían otro mensaje (propuesta).
- El proveedor de correo es Resend en el piloto, con dominio propio y los registros de autenticación del correo SPF, DKIM y DMARC (J-04), y las pruebas usan su modo de prueba, que guarda los mensajes en un buzón de prueba sin enviarlos (propuesta).
- **Fuente**: US-20, FR-027 y J-04.
- **Prueba**: «Un usuario autorizado recibe su código», «La respuesta es la misma exista o no el correo», «El código vigente abre la sesión», «Un código que ya no sirve no abre sesión» y «Pedir códigos en ráfaga no llena el buzón».

### BR-ACCESO-10: Ninguna ruta con datos responde sin sesión (spec 004)
- Todo router de `app/rutas/` con datos declara la dependencia de sesión en `APIRouter(dependencies=[Depends(sesion.usuario_actual)])`, así que una ruta nueva de ese router no puede olvidarla. Hoy son los routers de `secciones`, `cargas` y `resultados`. El de `sesion` la declara ruta por ruta, porque sirve también las rutas públicas.
- La lista cerrada de rutas públicas es `POST /api/sesion`, `DELETE /api/sesion`, `POST /api/sesion/codigo` cuando exista y `GET /api/openapi.json`. La API no publica `/docs` ni `/redoc`, porque `app/main.py` deja `docs_url` y `redoc_url` en `None`.
- `tests/test_rutas_protegidas.py` recorre las rutas registradas en la aplicación y exige 401 sin cookie en cada una fuera de esa lista, también en `GET /api/resultados`. En cada ruta que recibe un `seccion_id` o un `carga_id` por el camino o por la consulta, exige además el 403 de BR-ACCESO-08 con «La sección no está a su cargo.» cuando `docente411@example.invalid` le pasa uno de la sección 410 de 450002.
- Una ruta nueva con un identificador que la prueba no sabe armar la hace fallar, de modo que nadie suma una ruta sin decidir su caso 403. El 403 de un identificador que no existe sigue siendo la propuesta de BR-ACCESO-08.
- **Fuente**: US-38 de la spec 004, FR-003, J-25 y el riesgo 1 del crítico de arquitectura (`specs/004-reportes-docente/revision-historias.md`).
- **Prueba**: «Ninguna ruta con datos responde sin sesión» (`specs/004-reportes-docente/aceptacion/alcance_y_privacidad.feature`), y en `tests/test_rutas_protegidas.py` la comprobación de que cada router con datos declara la dependencia.

### BR-ACCESO-11: Programación docente desde el archivo de la carrera (spec 006) (propuesta)
- `db/herramientas/cargar_programacion.py` carga al inicio del ciclo las secciones, los profesores y sus asignaciones del periodo desde el CSV de la programación docente post-matrícula, con las columnas `periodo`, `asignatura`, `seccion` y `correo` y `curso_blackboard` opcional (valor provisional de D-44). Ignora las demás columnas sin leer sus valores y se niega a leer un archivo dentro de un repositorio de git, con «El archivo de la programación debe estar fuera del repositorio.» y código 2.
- Antes de conectarse revisa la forma de cada fila con las restricciones de la base (`ck_asignatura_codigo`, `ck_seccion_numero` y `ck_usuario_autorizado_correo`, con el correo normalizado como en BR-ACCESO-03). Dentro de la transacción revisa el periodo, la asignatura y el curso de Blackboard contra `abet.periodo`, `abet.asignatura` y `uq_seccion_curso_bb`. Una sola fila inválida rechaza el archivo entero con código 1, y el informe nombra cada fila inválida con su número y su motivo, en el orden de las filas.
- La corrida en seco y la corrida con `--aplicar` ejecutan el mismo `db/herramientas/cargar_programacion.sql` en una sola transacción, que termina con ROLLBACK o con COMMIT. Escribe solo con INSERT y `ON CONFLICT DO NOTHING` sobre `uq_seccion`, `uq_usuario_autorizado_correo` y `uq_docente_seccion`, y su único UPDATE completa el `curso_blackboard` nulo de una sección que ya existe. Un correo nuevo entra con el rol PROFESOR, activo y sin contraseña (valor provisional de D-45).
- Nunca borra una fila, nunca cambia `rol` ni `activo` y no toca `acceso.credencial`. Avisa de la asignación o la sección de la base que el archivo no trae, del usuario dado de baja, del coordinador con una sección asignada, que no sube ni declara en ella por BR-ACCESO-08, de la asignatura sin plan de medición y de la que está fuera del plan de estudios vigente.
- Corre con el usuario dueño de la base y las variables de libpq, porque `abet_app` no escribe `abet.seccion`, `acceso.usuario_autorizado` ni `acceso.docente_seccion`, y `crear_rol_app.sql` no cambia. En Neon corre desde el Windows de Jefferson con el orden de FR-015, que describe `db/README.md`.
- `db/plataforma/neon/secciones_sin_docente.sql` lista en una sesión de solo lectura las secciones del periodo con plan de medición y sin ningún profesor activo, y termina con la cantidad. Es informativa y no es un control de `db/pruebas/pruebas.sql`.
- **Cambio del 2026-11-25 (spec 010, US-96, propuesta).** El archivo admite la columna opcional `nombre`, en el archivo y en cada fila, y el guion deja de ignorar esa columna sin leerla, mientras las demás columnas ajenas siguen ignoradas sin leer sus valores (cambio de FR-002 de la spec 006). Antes de conectarse normaliza el nombre a NFC, quita los espacios a los lados, colapsa los internos a uno y aplica la regla de `ck_usuario_autorizado_nombre` (BR-ACCESO-15). Una celda vacía significa sin nombre, un nombre inválido rechaza el archivo con «Fila N. El nombre no es válido.» y dos nombres distintos para un mismo correo lo rechazan con «Fila N. El correo trae otro nombre en otra fila.» (propuestas), sin repetir ningún valor.
- **Cambio del 2026-11-25 (spec 010, US-96, propuesta).** El guion guarda el nombre de un correo nuevo en el INSERT que ya existe y completa el de un correo existente con un UPDATE acotado a `WHERE nombre IS NULL`, que pasa a ser la segunda actualización permitida junto a la del `curso_blackboard` (cambio de FR-005). Un correo con otro nombre no cambia y el informe dice «Aviso. <correo> ya tiene otro nombre en la base y no se cambia.» (propuesta), sin ninguno de los dos nombres. El guion no asigna nombre a una cuenta COORDINADOR y sigue sin cambiar `rol` ni `activo`.
- **Cambio del 2026-11-25 (spec 010, US-96, propuesta).** Con la columna `nombre` en el archivo, la línea de resumen es «Resumen. N secciones nuevas, N usuarios nuevos, N asignaciones nuevas y N nombres completados.», donde los nombres completados cuentan solo usuarios que ya existían con el nombre nulo, y un archivo que solo completa nombres cierra con «Cambios guardados.» (cambio de FR-007 y FR-009). Sin la columna, el informe es el de la spec 006. Ningún informe, registro ni mensaje de error escribe un nombre.
- **Fuente**: US-55 a US-58, FR-001 a FR-015 y SC-001 a SC-007 de la spec 006, D-44, D-45 y J-42, el Principio III de la constitución y AD-01 a AD-05 de `specs/006-programacion-docente/revision-historias.md`.
- **Prueba** (`specs/006-programacion-docente/aceptacion/programacion_docente.feature`): «La corrida en seco informa y no escribe», «La corrida con --aplicar escribe y se puede repetir», «El profesor cargado recibe solo su sección en GET /api/secciones», «Un correo con mayúsculas o espacios se normaliza», «Dos profesores en la misma sección dan dos asignaciones», «El guion no asigna contraseñas», «Una asignación que el archivo no trae se informa y no se borra», «Un coordinador que también dicta conserva su rol», «Un profesor dado de baja no se reactiva», «Una sección de una asignatura sin plan de medición entra con aviso», «Una fila inválida rechaza el archivo entero», «El informe nombra todas las filas inválidas», «Falta una columna obligatoria», «Una falla de la base deshace todo» y «El guion no corre sin sus argumentos ni con el archivo dentro del repositorio»; y en `secciones_sin_docente.feature`, «La consulta encuentra la sección sin profesor activo», «Una sección de una asignatura sin plan de medición no aparece», «La consulta no escribe» y «La consulta pide el periodo». Las pruebas unitarias viven en `tests/test_cargar_programacion.py`. Con el nombre de la spec 010, en `specs/010-nombre-del-profesor/aceptacion/programacion_con_nombre.feature`, «Un profesor nuevo entra con su nombre», «Un profesor ya cargado sin nombre lo recibe y su rol y su estado no cambian», «Un nombre que ya existe no se cambia», «Un archivo sin la columna nombre responde como en la spec 006», «Los espacios del nombre se normalizan antes de guardarlo», «Un nombre inválido rechaza el archivo antes de conectarse» y «Dos nombres distintos para un mismo correo rechazan el archivo».

### BR-ACCESO-12: Lectura del avance solo para la coordinación (spec 007, etapa B) (propuesta)
- `GET /api/avance`, la ruta 17, admite solo a un usuario activo con rol COORDINADOR, por `puede_ver_avance()` de `app/permisos.py` (propuesta). El profesor recibe 403 con «Esta página es de la Coordinación.» (propuesta), también con un periodo mal formado, porque la ruta responde en el orden 401, 403 y 422.
- La regla no da secciones nuevas. Las secciones del avance son las de `secciones_visibles()` (BR-ACCESO-07 y BR-ACCESO-13), así que la coordinación de un curso lee el avance de su curso y la de Ambiental el de su carrera (BR-AVANCE-02).
- **Fuente**: US-64, FR-008 y FR-014 de la spec 007, y US-79 y J-57 de la spec 008.
- **Prueba**: «Solo la coordinación lee el avance, en el orden 401, 403 y 422» (`specs/007-experiencia-por-cuenta/aceptacion/avance_del_registro.feature`) y «El profesor del curso no lee el avance» (`specs/008-ciclo-quimica-industrial/aceptacion/avance_del_curso.feature`).

### BR-ACCESO-13: Alcance de la coordinación por carrera o por curso (spec 008) (propuesta)
- V1_14 crea `acceso.coordinacion_alcance` con `usuario_id`, `carrera_id`, `asignatura_id`, `periodo_id` y `asignado_en`. Cada fila da a una cuenta COORDINADOR el alcance de una carrera, con `carrera_id` y sin asignatura ni periodo, o el de una asignatura en un periodo, con `asignatura_id` y `periodo_id` y sin carrera. `ck_coordinacion_alcance_uno` exige una sola de las dos formas, `ck_coordinacion_alcance_periodo` exige el periodo en la fila de asignatura y lo deja nulo en la de carrera (J-49), y `uq_coordinacion_alcance`, con NULLS NOT DISTINCT, impide repetir una fila.
- El alcance de una carrera son las secciones del periodo cuyas asignaturas están en el plan de estudios del catálogo vigente de esa carrera en el periodo, y el de una asignatura, sus secciones en el periodo de la fila. `_ALCANCE` de `app/permisos.py` une las filas de la cuenta, y `secciones_visibles()`, `puede_leer()` y `puede_reemplazar()` lo siguen. Una cuenta COORDINADOR sin filas no ve nada, y una cuenta dada de baja no alcanza nada (BR-ACCESO-06).
- `puede_subir()` sigue solo con `acceso.docente_seccion` del PROFESOR, así que ninguna coordinación sube una carga nueva. `ck_usuario_autorizado_rol` no cambia y no nace un rol nuevo.
- `GET /api/sesion` suma el campo aditivo `alcance`, con `tipo` (SECCIONES para el profesor, CARRERA o CURSO para la coordinación), `carreras` y `asignaturas`, sin datos de personas (propuesta). Una cuenta con filas de carrera y de asignatura recibe el tipo más amplio, CARRERA, con la unión de las dos, y una cuenta COORDINADOR sin filas recibe CARRERA con las dos listas vacías. El Front elige sus rótulos por `alcance.tipo` sin cambiar el tipo Rol.
- Con dos carreras vigentes en el mismo periodo, una asignatura compartida como 5643 sigue el plan de estudios del catálogo vigente de la carrera de la fila (valor provisional de J-50).
- `abet_app` solo lee la tabla, con el SELECT que suma `db/plataforma/neon/crear_rol_app.sql`, y su INSERT falla con el SQLSTATE 42501. `db/pruebas/probar_rol_app.sql` lista SELECT como su único privilegio en la tabla, y `crear_roles_lectura.sql` se corre otra vez para los roles de solo lectura.
- `db/datos/alcance_coordinacion_ambiental.sql` da la carrera AMB a cada coordinación activa de hoy, en seco salvo `-v aplicar=1`, se puede repetir sin sumar filas y corre antes del código nuevo y de la vigencia de IND-2026, para que la coordinación de Ambiental no quede sin alcance ni vea Química.
- La consulta de control Q20 lista cada cuenta COORDINADOR activa sin fila de alcance o con filas en `acceso.docente_seccion`, con su `usuario_id` y su rol y sin el correo.
- **Fuente**: US-70, US-71, FR-008, FR-009 y FR-021 de la spec 008, J-49, J-50, D-11 y D-52, y el veredicto CAMBIAR del crítico que reemplaza el rol COORD_CURSO por la tabla de alcance (`specs/008-ciclo-quimica-industrial/revision-historias.md`).
- **Prueba** (`specs/008-ciclo-quimica-industrial/aceptacion/alcance_coordinacion.feature`): «Un coordinador sin alcance no ve ninguna sección y Q20 lo lista», «Con las dos carreras vigentes en el mismo periodo, el curso compartido sigue el valor provisional de J-50», «El guion de alcance de Ambiental corre antes del código nuevo y no deja a la coordinación sin alcance», «La base exige un solo alcance por fila», «El rol de la aplicación solo lee el alcance», «La sesión dice el alcance del curso sin un rol nuevo», «Una cuenta con alcance de carrera y de curso recibe el tipo más amplio», «La asignación vale solo en su periodo», «Lee la constancia y el R-17 de una sección de su curso», «Una cuenta de coordinación dada de baja no alcanza nada» y «Q20 lista una coordinación de curso con una sección propia en acceso.docente_seccion». Los rótulos de P2 los prueba Vitest en el Front.

### BR-ACCESO-14: Registro de la coordinación de un curso con corrida en seco (spec 008) (propuesta)
- `db/herramientas/registrar_coordinacion.py` (propuesta) registra la cuenta de la coordinación de un curso con su asignatura y su periodo, y lee el correo solo de la variable `CORREO_COORDINACION`, que en Neon llega por `en_windows.py` desde el Windows de Jefferson, nunca de un argumento ni de un archivo del repositorio.
- Normaliza el correo y corre en seco por omisión, con un informe de 1 cuenta y 1 alcance que no repite el correo. Con `--aplicar` escribe en una sola transacción, con INSERT y ON CONFLICT DO NOTHING en `acceso.usuario_autorizado` (`uq_usuario_autorizado_correo` y `ck_usuario_autorizado_correo`) y en `acceso.coordinacion_alcance`, así que una segunda corrida deja 1 fila en cada tabla.
- Nunca hace UPDATE de `rol` ni de `activo`. Un correo que ya es PROFESOR, una cuenta dada de baja y una asignatura o un periodo inválidos detienen el guion con código 1 sin escribir nada, y sin la variable el guion termina con código 2 sin adivinar el correo. Una asignatura sin plan de medición en el periodo entra con un aviso.
- No toca `acceso.credencial` ni muestra contraseñas, porque Jefferson asigna la contraseña con getpass (J-58).
- **Fuente**: US-72, FR-010 y J-58 de la spec 008, con la forma de corrida en seco de BR-ACCESO-11.
- **Prueba** (`specs/008-ciclo-quimica-industrial/aceptacion/alcance_coordinacion.feature`): «La corrida en seco del registro de la coordinación informa sin repetir el correo», «Con --aplicar escribe una vez y se puede repetir», «Un correo que ya es profesor detiene el guion sin cambiar su rol», «Una cuenta dada de baja no se reactiva», «Un argumento inválido se rechaza antes de escribir», «Sin la variable del correo el guion no adivina», «Una asignatura sin plan de medición entra con aviso» y «El guion no escribe contraseñas ni las muestra».

### BR-ACCESO-15: Nombre del usuario autorizado (spec 010) (propuesta)
- `db/migration/V1_16__nombre_del_usuario.sql` (propuesta, solo DDL) agrega `acceso.usuario_autorizado.nombre varchar(120)`, nulable, con `ck_usuario_autorizado_nombre`. La restricción exige que el nombre sea igual a su versión recortada, no esté vacío, no tenga dos espacios seguidos, no tenga caracteres de control (`[[:cntrl:]]`) ni de formato (U+00AD, U+200B a U+200F, U+202A a U+202E, U+2060 a U+2064 y U+FEFF), no tenga arroba, coma ni dígitos y cumpla `nombre IS NFC NORMALIZED`. La migración actualiza el `COMMENT ON SCHEMA acceso` y comenta la columna como dato personal de la Ley 29733 y su reglamento, el Decreto Supremo (DS) 016-2024-JUS.
- La columna admite nulo, así que todo usuario cargado antes de V1_16 sigue válido con el nombre nulo, y una cuenta COORDINADOR queda sin nombre (AD-64). El nombre se guarda tal como llega, sin cambiar mayúsculas (AD-62).
- El nombre vive solo en `acceso`. Ninguna tabla de `abet` gana una columna de nombre y Q04 sigue en 0 filas. Q15 de `db/pruebas/pruebas.sql` suma `column_name LIKE '%nombre%'` a su filtro de `acceso` y espera exactamente `usuario_autorizado.correo` y `usuario_autorizado.nombre`, con el mensaje «FALLA Q15: en acceso solo usuario_autorizado.correo y usuario_autorizado.nombre deben pasar el filtro» (propuesta). `controles_neon.sql` no cambia y no nace un Q22.
- `abet_app` lee la columna con el SELECT de tabla que ya tiene y recibe el SQLSTATE 42501 en un INSERT o un UPDATE de `acceso.usuario_autorizado`, así que `crear_rol_app.sql` no cambia. `abet_lectura` y `powerbi_lectura` reciben 42501 sobre esa tabla y `abet_respaldo` la lee, de modo que el respaldo de Neon lleva nombres de profesores y entra al tratamiento de la Ley 29733, como declara `db/README.md`.
- Los nombres reales entran solo por `cargar_programacion.py` (BR-ACCESO-11) con un archivo fuera del repositorio, desde el Windows de Jefferson y con la conexión del dueño de la base. V1_16 se aplica primero en develop de Neon con Flyway 13.9, después de un respaldo con `db/herramientas/respaldar_neon.sh`, y llega a la rama principal solo con el permiso de Jefferson (J-71).
- Git lleva solo nombres inventados. Las semillas `db/datos/*_inventado.sql` asignan nombres que empiezan por «Profesor Inventado» y siguen con palabras de solo letras, con correos `@example.invalid`, y ningún CSV rastreado fuera de `tests/datos_inventados/` trae la columna `nombre`.
- `db/plataforma/neon/profesores_sin_nombre.sql` (propuesta) es una consulta informativa de solo lectura que devuelve dos números, las secciones del periodo con carga PUBLICADA que tienen algún PROFESOR sin nombre y los profesores asignados sin nombre, sin correos, nombres ni números de sección. No es un control de `pruebas.sql` ni de `controles_neon.sql`.
- **Fuente**: US-95, US-96 y US-99, FR-001 a FR-003, FR-012 a FR-014, J-65, J-66, J-70, J-71, D-58 y AD-57 a AD-62, AD-77, AD-78 y AD-81 de la spec 010.
- **Prueba** (`specs/010-nombre-del-profesor/aceptacion/nombre_en_la_base.feature`): «Un usuario sin nombre sigue siendo válido», «La base acepta un nombre normalizado con tildes y eñes», «La base rechaza un nombre que no está normalizado o que no parece un nombre», «Q15 encuentra en acceso solo el correo y el nombre del usuario», «Ninguna tabla de abet gana una columna de nombre», «La aplicación lee el nombre y no lo escribe» y «Los roles de lectura no alcanzan el nombre y el rol de respaldo sí lo lee»; y en `privacidad_del_nombre.feature`, «Las semillas solo traen nombres inventados con correos de example.invalid» y «Git no rastrea un archivo de programación con la columna nombre fuera de los datos inventados».

### BR-ACCESO-16: Contraseñas de los correos reales en develop de Neon (spec 013) (propuesta)
- `db/herramientas/asignar_claves.py` (propuesta), versionada desde `herramientas_neon/asignar_claves.py`, pide cada clave con getpass, guarda en `acceso.credencial` solo su hash Argon2id con los parámetros de `scripts/asignar_clave.py` y nunca escribe la clave en la salida, en un registro ni en un archivo, salvo `--archivo-claves` para correos `@example.invalid`.
- Un correo que no termina en `@example.invalid` se acepta solo con la marca `abet.entorno=preview`. Con la marca `production` o sin marca, la herramienta termina con error sin escribir.
- La herramienta no crea cuentas ni reactiva una inactiva. Un correo que no está en `acceso.usuario_autorizado` o que está inactivo termina con error sin escribir.
- **Fuente**: US-116, FR-009, J-85 y el hallazgo 3 de la lente de verificabilidad de la spec 013.
- **Prueba** (`specs/013-prueba-ambiental-2026-2/aceptacion/claves_de_correos_reales.feature`): «Con la marca preview asigna la clave de un correo de otro dominio», «Fuera de develop un correo de otro dominio se rechaza» y «La herramienta no crea ni reactiva cuentas».

## Verification

Corrida del 2026-10-30 en el Back, rama `feat/001-mvp-carga-r17`, sobre un PostgreSQL 16 desechable que arma la propia suite. La más reciente va primero y cada línea lleva la fecha, el comando, el archivo de prueba y las reglas que cubre.

```text
- 2026-11-25 · ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build python -m pytest -q -p no:cacheprovider (2772 passed y 15 skipped) y bash db/pruebas/correr_pruebas.sh («RESULTADO: todo pasó») · test_nombre_en_la_base_feature.py, test_programacion_con_nombre_feature.py, test_privacidad_del_nombre_feature.py, test_cargar_programacion.py → BR-ACCESO-15 y los cambios fechados de BR-ACCESO-01 y BR-ACCESO-11 (spec 010, T060)
- 2026-11-23 · uv run --frozen --no-build pytest -q -p no:cacheprovider (2095 passed y 18 skipped) y npm test del Front (283 aprobadas) · test_alcance_coordinacion_feature.py, test_avance_feature.py, test_api_avance.py, test_api_sesion.py, test_permisos.py, front/tests/spec008/alcance_coordinacion.test.tsx → BR-ACCESO-12 a BR-ACCESO-14 y los cambios fechados de BR-ACCESO-07 y BR-ACCESO-08 (spec 008, T060)
- 2026-11-22 · uv run --frozen --offline --no-build pytest -q -p no:cacheprovider · test_programacion_docente_feature.py, test_secciones_sin_docente_feature.py, test_cargar_programacion.py → BR-ACCESO-11 (spec 006)
- 2026-11-18 · uv run --frozen --no-build pytest -q -p no:cacheprovider · test_alcance_resultados_feature.py, test_resultados_feature.py, test_rutas_protegidas.py, test_api_resultados.py → BR-ACCESO-07, BR-ACCESO-08 y BR-ACCESO-10 con la ruta 12 (spec 004)
- 2026-11-17 · uv run --frozen --no-build pytest -q -p no:cacheprovider · test_reemplazo_y_cargas_feature.py, test_permisos.py, test_api_cargas.py → BR-ACCESO-07 y BR-ACCESO-08 en el corte 2 (reemplazo y lista de cargas)
- 2026-10-30 · uv run --frozen pytest -q tests/aceptacion -rA · test_acceso_feature.py, test_base_neon_feature.py, test_carga_feature.py, test_r17_constancia_feature.py, test_varias_secciones_feature.py → BR-ACCESO-01 a BR-ACCESO-08
- 2026-10-30 · uv run --frozen pytest -q tests -rA · test_api_cargas.py, test_api_secciones.py, test_api_sesion.py, test_comando.py, test_permisos.py, test_varias_secciones.py → BR-ACCESO-02 a BR-ACCESO-08
```

Resultado del 2026-11-22 (spec 006, rama `feat/006-programacion-docente`, PostgreSQL 18 desechable, sin commit): suite completa, 1659 passed y 15 skipped in 166.54s (0:02:46); BR-ACCESO-11 con sus 19 escenarios y 29 casos aprobados y 63 pruebas de `tests/test_cargar_programacion.py`, y el detalle por historia en `specs/006-programacion-docente/audit.md`.

Resultado del 2026-11-18 (spec 004, rama `feat/004-reportes-docente`, PostgreSQL 18 desechable): suite completa, 1440 passed y 15 skipped in 156.81s (0:02:36); BR-ACCESO-10 y los cambios de BR-ACCESO-07 y BR-ACCESO-08 con sus escenarios aprobados, y el detalle por historia en `specs/004-reportes-docente/audit.md`.

Resultado del 2026-11-17 (corte 2, rama `feat/001-corte-2`, PostgreSQL 18 desechable): suite completa, 1289 passed y 15 skipped in 141.47s (0:02:21); aceptación, 300 passed y 14 skipped, con los 9 casos de US-20 omitidos por T018; el detalle por historia está en la sección «Corte 2» de `specs/001-mvp-carga-r17/audit.md`.

Resultado: aceptación, 170 passed, 19 skipped in 116.97s (0:01:56); suite completa, 852 passed, 20 skipped in 241.50s (0:04:01). Las pantallas P1 a P4 tienen sus pruebas en el Front (`npm test`, 8 archivos y 76 pruebas aprobadas), que `audit.md` lista por grupo.

### Resultado por regla

Las columnas de escenarios cuentan los del corte 1 que la regla cita en su **Prueba**. Un escenario omitido o pendiente se nombra en `audit.md`, que lista su razón.

| Regla | Escenarios (aprobados, omitidos, pendientes) | Pruebas unitarias aprobadas | Resultado |
| --- | --- | --- | --- |
| BR-ACCESO-01 | 5, 0, 0 | 0 | Aprobada |
| BR-ACCESO-02 | 1, 0, 0 | 3 | Aprobada |
| BR-ACCESO-03 | 2, 0, 1 | 3 | Aprobada en local; 1 pendiente (ver audit.md) |
| BR-ACCESO-04 | 2, 0, 0 | 5 | Aprobada |
| BR-ACCESO-05 | 1, 0, 0 | 8 | Aprobada |
| BR-ACCESO-06 | 5, 0, 0 | 10 | Aprobada |
| BR-ACCESO-07 | 3, 0, 0 | 17 | Aprobada |
| BR-ACCESO-08 | 6, 0, 0 | 23 | Aprobada |
| BR-ACCESO-09 | 0, 5, 0 | 0 | Corte 2, pendiente de T018, T083 y T086 |
| BR-ACCESO-10 | 1, 0, 0 | 7 | Aprobada el 2026-11-18 (spec 004) |
| BR-ACCESO-11 | 19, 0, 0 | 63 | Aprobada el 2026-11-22 en la copia de trabajo (spec 006); la corrida real en Neon espera a T060 a T066 |

Con la spec 004, BR-ACCESO-07 suma «El reporte del profesor de varias secciones no trae las de otros profesores», «Cada profesor de una sección ve solo la suya», «El alcance se lee de la base en cada petición» y «El coordinador ve las cinco secciones del periodo», y BR-ACCESO-08 suma «Un seccion_id en la consulta no abre otra sección» y «Ninguna ruta con datos responde sin sesión», todos aprobados el 2026-11-18.

En el corte 2, BR-ACCESO-07 y BR-ACCESO-08 suman los escenarios «El profesor no reemplaza la carga de otra sección», «El export corregido reemplaza a la carga con el error» (ejemplo del coordinador) y «El profesor ve solo las cargas de su sección», aprobados el 2026-11-17, y las pruebas de `puede_reemplazar()` de `test_permisos.py` (8), también aprobadas.
