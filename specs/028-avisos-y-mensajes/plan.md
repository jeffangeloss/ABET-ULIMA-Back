# Implementation Plan: Avisos y mensajes

**Branch**: `docs/028-ABET-17-avisos-y-mensajes` (spec), `feat/028-avisos` (entrega 1) y `feat/028-mensajes` (entrega 2), con el mismo nombre en el Back y en el Front · **Date**: 2026-12-23 · **Spec**: [spec.md](./spec.md)

## Summary

La entrega 1 pone una campana en la cabecera. Su panel junta los pasos que ya calcula «Mi siguiente paso» con los recordatorios que la coordinación del curso envía desde P7 y con la fecha límite que fija la coordinación de la carrera, y P13 muestra los mismos dos datos. La entrega 2 suma P15 «Mensajes», una conversación de solo texto entre la coordinación de un curso y cada docente, que se pone al día al abrirla, al volver a la pestaña, al enviar y con «Actualizar», y avisa en la misma campana y en P13. La misma conversación se abre junto a la sección y en la fila de P7. La entrega 4 (enmienda del 2026-12-29, ABET-23) suma un hilo entre la coordinación del curso y la de la carrera, descrito en «Entrega 4 · Hilo con la carrera». Este plan describe las tablas, los permisos y las rutas, y no trae ninguna migración escrita.

## Technical Context

- **Back**: Python 3.12, FastAPI, psycopg 3, pytest y pytest-bdd, con el clúster desechable de las pruebas y Flyway con `outOfOrder = false`. Sin dependencias nuevas.
- **Front**: React 19 con Vite y TypeScript, Vitest y Playwright. Sin dependencias nuevas.
- **Archivos del Back, entrega 1**: `db/migration/V1_25__avisos.sql`, `db/plataforma/neon/crear_rol_app.sql`, `db/pruebas/pruebas.sql` y `db/plataforma/neon/controles_neon.sql` (Q29), `db/pruebas/correr_pruebas.sh`, `db/herramientas/respaldar_neon.sh`, `abet_carga/avisos.py` y `app/rutas/avisos.py` (nuevos), `app/main.py`, `tests/rutas_registradas.py`, `tests/test_base_desechable.py`, `tests/cargas_de_prueba.py` y los pasos de `tests/aceptacion/pasos/`.
- **Archivos del Back, entrega 2**: `db/migration/V1_26__mensajes.sql`, `crear_rol_app.sql`, `pruebas.sql`, `controles_neon.sql` y `correr_pruebas.sh` (Q30), `app/permisos.py`, `app/rutas/mensajes.py` (nuevo), `app/rutas/avisos.py` y sus pruebas.
- **Archivos del Front**: la cabecera, el panel nuevo, `src/pantallas/MiSiguientePaso.tsx`, `e2e/humo_025.spec.ts`, `src/servicios/api.ts` y `tipos.ts`, `src/pantallas/Avance.tsx`, y en la entrega 2 `src/pantallas/Mensajes.tsx`, la conversación como un componente que usan `Mensajes.tsx`, `Avance.tsx`, P3 y P4, `src/App.tsx` y el menú. `src/servicios/pendientes.ts` se usa sin cambiar su regla.

## Constitution Check

- Del estudiante no entra ningún dato nuevo. V1_25 no tiene texto libre. V1_26 guarda texto escrito por personas, con el aviso fijo, el rechazo de códigos y correos en la API y en la base, y su límite declarado.
- Todo lo que se escribe en una base va por migración, desde el Windows de Jefferson y con su permiso.
- Pruebas primero, con el caso negativo de cada permiso.
- `MEMORIA.md` en cada commit de los dos repos, y commits solo a nombre de Jefferson.

## Quién puede qué

Un solo papel por cuenta activa, curso y periodo, con las reglas que `app/permisos.py` ya tiene y una nueva para la fecha de la carrera. Quien cumple los dos papeles en un mismo curso es su coordinación para el chat, y para los avisos cuenta también como docente.

- **Docente del curso.** `secciones_donde_sube()` acepta al menos una de sus secciones. Es la cuenta PROFESOR asignada, o la cuenta COORDINADOR asignada con la sección dentro de su alcance, de carrera o de curso. Una fila docente fuera de ese alcance no da nada.
- **Coordinación del curso.** `puede_analizar_curso()`. La fila de carrera no basta.
- **Coordinación de la carrera.** `puede_fijar_fecha()`, nueva. Pide una cuenta COORDINADOR activa con la fila de esa carrera en `acceso.coordinacion_alcance`. El tipo CARRERA de `alcance_de()` no basta, porque lo recibe también una cuenta sin filas. Quien tiene además la fila de un curso conserva los dos permisos.

| Operación | Docente | Coordinación del curso | Coordinación de la carrera, sin fila docente | Otra cuenta |
| --- | --- | --- | --- | --- |
| Ver sus avisos y la fecha (34) | Los suyos | Solo si dicta | Lista vacía | Lista vacía |
| Anotar la lectura (35) | Los suyos | Solo si es destinataria | 403 | 403 |
| Ver y enviar recordatorios (36 y 37) | 403 | Sí | 403 | 403 |
| Leer, fijar, cambiar y quitar la fecha de la carrera (38) | 403 | 403, la ve en la 36 | Sí, con la fila de esa carrera | 403, también la coordinación de otra carrera y la cuenta COORDINADOR sin filas |
| Hilo con la carrera, leer, escribir y marcar leído (39 a 42, entrega 4) | 403, y lista vacía en la 39 | Sí, el de su curso con cada carrera de su plan | Sí, el de cada curso del plan de su carrera, salvo el que coordina la misma cuenta, donde escribe del lado del curso | 403, y lista vacía en la 39 |
| Listar conversaciones con docentes (39) | La suya con la coordinación, y la que ya existe si el curso queda sin ella | Una por docente, y las que existen con quien dejó el curso | Lista vacía | Lista vacía |
| Leer y marcar leída (40 y 42) | La suya | Las de su curso, y 403 con quien lo dejó sin haber conversado | 403 | 403 |
| Escribir (41) | La suya, 409 sin coordinación activa | A un docente actual, 409 si ya no dicta y 403 si además nunca conversó | 403 | 403 |

Las tres filas de conversaciones hablan de las conversaciones con los docentes, y la enmienda del 2026-12-29 no las cambia. El Director que dicta una sección entra por la columna «Docente». Una cuenta dada de baja recibe 401 en su petición siguiente, como hoy. En un periodo anterior se lee con las filas de ese periodo y no se escribe.

## Tablas nuevas

Los nombres de restricciones se fijan al escribir la migración. Las columnas evitan las palabras «nombre» y «correo», que Q15 reserva en `acceso`. Las claves foráneas usan el tipo de la tabla a la que apuntan. Las horas las pone la base con `now()`, salvo `mensaje.enviado_en`, que toma `clock_timestamp()` porque el envío espera sus bloqueos con la transacción ya empezada, y los identificadores son identidades, así que la aplicación no los inserta.

### V1_25, entrega 1, esquema `abet`

| Tabla | Columnas | Claves, reglas e índices |
| --- | --- | --- |
| `recordatorio` | `recordatorio_id`, `seccion_id`, `enviado_por`, `enviado_en` | Foráneas a la sección y a la cuenta. Índice único por `seccion_id` y el día de `enviado_en` en hora de Lima |
| `recordatorio_destinatario` | `recordatorio_id`, `usuario_id`, `leido_en` (admite nulo) | Clave por las dos primeras, foráneas al recordatorio y a la cuenta. Índice por `usuario_id` |
| `fecha_limite_carrera` | `periodo_id`, `carrera_id`, `fecha` (admite nulo), `fijada_por`, `fijada_en` | Clave por las dos primeras, foráneas al periodo, a la carrera y a la cuenta. `fecha` nula es una carrera sin fecha |

T964 comprueba en PostgreSQL 18 que la expresión del día sirve para el índice único.

### V1_26, entrega 2, esquema `acceso`

| Tabla | Columnas | Claves, reglas e índices |
| --- | --- | --- |
| `conversacion` | `conversacion_id`, `periodo_id`, `asignatura_id`, `profesor_id`, `creada_en` | Única por periodo, asignatura y profesor, con sus tres foráneas |
| `mensaje` | `mensaje_id`, `conversacion_id`, `autor_id`, `lado`, `texto`, `clave_envio`, `enviado_en` | Foráneas a la conversación y a la cuenta. `lado` es PROFESOR o COORDINACION. CHECK del texto según la tabla de casos. `clave_envio` es de tipo `uuid`. Única por `autor_id` y `clave_envio`, y por `conversacion_id` y `mensaje_id`, que también sirve para leer el hilo. Índice por `autor_id` y `enviado_en` para el cupo |
| `conversacion_lectura` | `conversacion_id`, `usuario_id`, `hasta_mensaje_id` | Clave por las dos primeras. Foránea compuesta de `conversacion_id` y `hasta_mensaje_id` a `mensaje`, que impide marcar con un mensaje de otro hilo |

### Permisos

| Rol | V1_25 | V1_26 |
| --- | --- | --- |
| `abet_app` | SELECT, INSERT por columnas, UPDATE de `recordatorio_destinatario.leido_en` y de `fecha`, `fijada_por` y `fijada_en` de `fecha_limite_carrera` | SELECT, INSERT por columnas, UPDATE solo de `conversacion_lectura.hasta_mensaje_id` |
| `abet_lectura` y `powerbi_lectura` | Ninguno | Ninguno |
| `abet_respaldo` | SELECT, por el callback de hoy | SELECT, por el mismo callback. El rol puede leer los mensajes aunque la copia los excluya |

Ningún rol de la aplicación recibe DELETE ni TRUNCATE. `crear_rol_app.sql` compara los permisos por columna con listas exactas, así que cada migración suma las suyas con una condición por versión, como V1_23 y V1_24.

### Controles

- **Q29**, recordatorios sin destinatarios, con quien los envía de destinatario o leídos antes de su envío.
- **Q30**, mensajes con 8 cifras seguidas o forma de correo, y mensajes cuyo `lado` contradice a su autor, porque el lado PROFESOR es siempre el `profesor_id` de la conversación y el lado COORDINACION nunca lo es. Devuelve identificadores sin el texto.
- Ninguna de las dos mira si alguien dicta o coordina hoy, así que un relevo válido deja 0 filas.
- Las dos entran en `control_cero` de `pruebas.sql`, con la copia exacta en `controles_neon.sql` dentro de un `\if` por versión, su término en la suma del cierre y la línea de RESULTADO que busca `correr_pruebas.sh`.

## Cómo se escribe sin choques

1. Toda escritura comprueba el permiso en su misma transacción (AD-507). Las de esta spec corren en READ COMMITTED.
2. La ruta 37 inserta cada sección con `ON CONFLICT DO NOTHING`, en orden de `seccion_id`, y sus destinatarios en la misma transacción. Una sección que no inserta es RECIENTE.
3. La ruta 38 es un solo `INSERT … ON CONFLICT DO UPDATE` sobre la fila del curso.
4. La ruta 41 toma el bloqueo del autor, crea la conversación si falta, toma el de la conversación y sigue en este orden, que es permiso, clave ya usada, periodo que no es el vigente, docente que ya no dicta el curso, curso sin coordinación, cupo e inserción. Entre los 409 sale el primero que se cumple.
5. La ruta 42 guarda el mayor entre lo que había y `hasta` en una sola orden.

## Qué texto se acepta

La ruta 41 usa la normalización de `normalizar()` (`app/rutas/mejora.py`), que es NFC, saltos de línea `\n` y largo en puntos de código después de normalizar. El CHECK y Q30 juzgan el texto ya normalizado.

| Caso | API y base |
| --- | --- |
| 1 y 1000 caracteres | Aceptan |
| Vacío, 1001 caracteres o sin ningún carácter visible, que son los 29 blancos de `str.isspace()`, los `Default_Ignorable_Code_Point` de Unicode y U+2800 | Rechazan |
| Algo visible junto a esos caracteres, como un emoji compuesto con U+200D | Aceptan, sin tocar el texto |
| Salto de línea y tabulación | Aceptan |
| Otro carácter de control | Rechazan |
| La mitad suelta de un par sustituto de Unicode (`\ud800` en JSON) | La API lo rechaza con el texto del carácter de control, antes de normalizar y de escribir en el registro. La base no lo puede guardar |
| 8 cifras ASCII seguidas, también pegadas a letras, como fecha compacta o teléfono fijo | Rechazan |
| 6, 7 o 9 cifras seguidas, y fechas con barras | Aceptan |
| Forma de correo | Rechazan |
| Código con espacios o en cifras de ancho completo, nombre o nota | Aceptan. Es el riesgo que Jefferson acepta en D-131 |

## Rutas y errores

Todas exigen sesión (401 «La sesión venció. Ingrese otra vez.»), llevan `Cache-Control: no-store` y no ponen textos en la dirección. El periodo, el curso y el docente van en la consulta, como en las rutas 29 a 31, y se declaran opcionales en FastAPI para que el 422 lo dé la ruta después del 401 y del 403 de rol.

| Ruta | Quién | Pedido | Respuesta | Errores propios |
| --- | --- | --- | --- | --- |
| 34 `GET /api/avisos` | Toda cuenta, solo lo suyo | Nada | 200 `periodo`, `sin_leer`, `fechas_limite[]` (`asignatura`, `fecha`, `estado`, `dias`), `recordatorios[]` (`recordatorio_id`, `seccion_id`, `enviado_en`, `leido`) y, en la entrega 2, `conversaciones_sin_leer` | Ninguno |
| 35 `POST /api/avisos/lectura` | Destinatario que sigue dictando la sección | Cuerpo `recordatorios[]`, de 1 a 50 enteros `recordatorio_id` sin repetir, como `{"recordatorios": [14, 15]}` | 204 | 422, 403 «El aviso no está a su cargo.» |
| 36 `GET /api/recordatorios` | Coordinación del curso | Consulta `periodo`, `asignatura` | 200 `fecha_limite` y `secciones[]` (`seccion_id`, `numero`, `pendiente`, `docentes`, `recordada_hoy`, `ultimo` con `enviado_en`, `destinatarios` y `leidos`, o `null`) | 403, 422 |
| 37 `POST /api/recordatorios` | Coordinación del curso | La misma consulta y cuerpo `secciones[]`, de 1 a 100 sin repetir | 201 `enviados[]` (`seccion_id`, `destinatarios`) y `omitidas[]` (`seccion_id`, `motivo`), las dos por número de sección | 403, 422, 409 |
| 38 `PUT /api/fecha-limite` y `GET /api/fecha-limite` | Coordinación de la carrera | Consulta `periodo`, `carrera`, y en el `PUT` cuerpo `fecha` o `null` | 200 en los dos, solo `{"fecha_limite": {...}}` o `{"fecha_limite": null}`, con la forma de la 36 | 403, 422 y, en el `PUT`, 409 |
| 39 `GET /api/conversaciones` | Toda cuenta, solo las suyas | Consulta `periodo` opcional | 200 `conversaciones[]` (`asignatura`, `lado`, `secciones[]`, `sin_leer`, `ultimo_en`, `puede_escribir` y, solo del lado COORDINACION, `profesor` y `docente`), con los tipos y el orden de las notas | 422 |
| 40 `GET /api/conversaciones/mensajes` | Las dos partes | Consulta `periodo`, `asignatura`, `profesor` solo de la coordinación, y `desde` o `antes`, no los dos | 200 `mensajes[]` (`mensaje_id`, `lado`, `texto`, `enviado_en`), `hay_mas` y `puede_escribir` | 422, 403 |
| 41 `POST /api/conversaciones/mensajes` | Las dos partes | La misma consulta y cuerpo `texto` y `clave_envio` | 201 con el mensaje y 200 en un reintento idéntico, con el mismo objeto `mensaje_id`, `lado`, `texto` y `enviado_en` | 422, 403, 409, 429 |
| 42 `POST /api/conversaciones/lectura` | Las dos partes | La misma consulta y cuerpo `hasta` | 204 | 422, 403 |

Notas.

- `fecha_limite` es un objeto con `fecha`, `estado` y `dias`, o `null` si no hay fecha. Las rutas 36 y 38 traen siempre la clave, y la 34 lista solo los cursos con fecha. La 34 y la 36 dan la fecha del curso ya resuelta, que es la menor, aunque ya esté vencida, entre las carreras cuyo plan de estudios vigente en el periodo lo trae (`abet.catalogo_vigencia` y `abet.plan_estudios`, BR-ACCESO-13). La 38 da la de la carrera pedida, sin resolver.
- `ultimo` de la ruta 36 va siempre, y es `null` en una sección que nunca se recordó.
- `destinatarios` de la ruta 37 es el número de filas que ese envío guarda, y de ahí sale el singular o el plural de R28-024. El motivo del 409 es el de la sección de menor número, y va solo en `detail`, sin otra clave.
- Los 403 de las rutas 36 y 37 son los de la ruta 29, «Esta página es de la Coordinación.» para el rol y «El curso no está a su cargo.» para el curso. La 38 usa el mismo para el rol y «La carrera no está a su cargo.» para la carrera, también si no existe, para no revelar cuáles hay. Una `carrera` ausente o mal formada da 422 con «La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas.», el texto que ya usa la ruta 28. Una sección que no es del curso responde «La sección no está a su cargo.» y no se envía nada.
- El orden es 401, 403 de rol en las rutas 36 a 38, 422 de la consulta, 403 del curso, de la carrera o de la conversación, 422 del cuerpo, 403 de la sección en la ruta 37, 409 y 429. En la ruta 35, que no tiene consulta, el 422 del cuerpo va antes del 403. P7 lee las carreras de la cuenta de `alcance.carreras` de `GET /api/sesion`, sin rutas ni claves nuevas.
- Los seis puntos que siguen son decisión del Gerente ABET del 2026-12-24, porque la spec no los fijaba.
  - `clave_envio` es un UUID canónico de 36 caracteres. Lo genera el Front con `crypto.randomUUID()`, uno por mensaje, y lo repite solo al reintentar ese mismo mensaje. No sale en ninguna respuesta ni línea del registro. Si falta o está mal formada, la ruta 41 responde el 422 genérico, «La petición no tiene la forma esperada.». PostgreSQL acepta otras escrituras de un UUID, así que la forma canónica la exige la ruta.
  - En la ruta 39, `secciones` es la lista de `numero` como texto (`["901", "903"]`), ascendente por su valor, y vacía si el docente ya no dicta el curso. `profesor` es entero y `docente` es el nombre como texto o `null`. `ultimo_en` es una hora ISO 8601 con el desfase de Lima, como `enviado_en`, o `null` sin mensajes, y `sin_leer` es un entero desde 0.
  - La ruta 39 ordena por asignatura, después por la menor de sus secciones, por número si son solo cifras y por texto en el resto, que va después, con las conversaciones sin secciones al final de su curso, y por último por `profesor`. El orden no cambia al llegar un mensaje.
  - El 201 de la ruta 41 y el 200 de su reintento traen el mismo objeto, con las claves de un elemento de `mensajes[]` de la ruta 40, que son `mensaje_id`, `lado`, `texto` y `enviado_en`. El `texto` va ya normalizado.
  - `periodo` es opcional solo en la ruta 39, donde vale el vigente. En las rutas 40 a 42 es obligatorio, y su ausencia da el 422 del periodo, «El periodo no tiene la forma AAAA-C.», como en la ruta 36.
  - Un `profesor`, un `desde` o un `antes` que no es un entero positivo, y `desde` y `antes` a la vez, dan el 422 genérico, «La petición no tiene la forma esperada.».
- `desde` y `antes` filtran dentro de la conversación pedida, así que un identificador de otra no muestra nada ajeno. Un `hasta` de otra conversación o que no existe da el mismo 422.
- Con `hay_mas` en una consulta con `desde`, el Front pide el resto enseguida.
- El 403 de las rutas 40 a 42 es uno solo, «La conversación no está a su cargo.», también si el docente no existe, para no revelar cuentas ni conversaciones.
- Un cuerpo de otra forma responde el 422 genérico de `app/main.py`, sin repetir la entrada.
- Una cuenta que es docente y coordinación en cursos distintos elige el lado por el campo `profesor`. Sin él actúa como docente y con él como coordinación.
- Líneas del registro: `recordatorio_enviado`, `aviso_leido`, `fecha_limite_fijada`, `mensaje_enviado`, `mensaje_rechazado` y `conversacion_leida`, con `usuario_id`, curso y conteos o motivo, y sin textos. `fecha_limite_fijada` lleva la carrera en lugar del curso. Un 500 deja `error_interno` con el tipo de falla, el SQLSTATE y la restricción, como hoy (`app/configuracion.py`), y el de la ruta 41 suma su `mensaje_rechazado`.
- Los cinco puntos que siguen son decisión del Gerente ABET del 2026-12-24, tomada antes del código de las rutas.
  - En la ruta 41, `mensaje_enviado` lleva `estado` 201, o 200 en un reintento, y `mensaje_rechazado` lleva `estado` y `motivo` en un 403, un 422 del cuerpo, un 409, un 429 y un 500. Un 401 y un 422 de la consulta no dejan línea, porque ahí el curso no es fiable.
  - `conversacion_leida` lleva en `sin_leer` los mensajes que quedan sin leer en esa conversación.
  - Una cuenta que coordina el curso y además lo dicta es solo coordinación. Si antes conversa como docente y después deja de serlo, la coordinación del curso ve ese hilo como el de un docente retirado. La base admite una sola coordinación por curso y periodo (`uq_coordinacion_alcance_curso`, V1_21), así que dos coordinaciones a la vez no ocurren.
  - Un docente de un curso sin coordinación activa y sin mensajes no lo ve en la ruta 39, recibe 200 vacío con `puede_escribir` falso en la 40 y el 409 «El curso no tiene coordinación en este periodo.» en la 41.
  - Un `clave_envio` con letras mayúsculas da el 422 genérico, porque la forma canónica es en minúsculas.
- `tests/rutas_registradas.py` comprueba solo el 401 de estas rutas, porque ninguna recibe `seccion_id` ni `carga_id` en la dirección. El recurso ajeno se prueba en sus pasos (T969 y T987).

## Pantallas que tocan

| Pantalla | Entrega 1 | Entrega 2 |
| --- | --- | --- |
| Cabecera de P2 a P10 y de P12 a P14 | Campana, contador y panel, y la línea de lo vencido salvo en P13 | El contador suma conversaciones y el panel dice con quién es cada una |
| P7 | Para la coordinación del curso, recordatorio por sección y a todas, lectura, filtro y la fecha límite sin formulario, en las filas de la maqueta, que reemplazan a las de hoy. Para la de la carrera, una tarjeta de la fecha límite con su formulario por cada carrera de la cuenta, y las filas de hoy. La fecha vencida va sin negrita | La conversación con cada docente, dentro de su fila |
| P3 y P4 | Solo la cabecera | La conversación con la coordinación, para el docente de la sección |
| P13 | La fecha límite y el recordatorio, debajo del botón de su documento | La tarjeta «Mensajes nuevos», al final |
| P15 «Mensajes» | No existe | Nueva, con su entrada en el menú |
| P1 y P11 | Nada | Nada |

Antes de construir, el diseño pasa por `ui-con-nombre` y `ui-ux-pro-max` y por el `MASTER.md` del Front, y se concilia con el prototipo de UX/UI ABET (T963). Un botón con el texto en dos líneas lleva 10 px de relleno vertical y 44 px de alto mínimo. Las fechas siguen la forma del contrato, 30/12/2026.

## Textos

Aprobados con la spec el 2026-12-24, salvo R28-045 a R28-052, que son de la enmienda del 2026-12-29 y entran con T1005. Los demás entran a `specs/020-textos-sin-ia/textos.md` con T962 y T981. Ya recogen los de la maqueta final de UX/UI ABET, con las diferencias que explica `revision-historias.md`.

| ID | Dónde | Texto |
| --- | --- | --- |
| R28-001 | Campana | «Avisos» y «Avisos, {n} sin leer» |
| R28-002 | Panel sin avisos | «No tiene avisos.» |
| R28-003 | Panel y P13, documento recordado | «La coordinación del curso le recordó este paso el {fecha}.» |
| R28-004 | Panel y P13, debajo del primer R28-003 y una sola vez | «La coordinación del curso ve si abrió este recordatorio.» |
| R28-005 | Panel y P13, fecha en plazo | «La fecha límite del registro es el {fecha}.» |
| R28-006 | Panel y P13, fecha cerca | «Faltan {n} días para la fecha límite del registro, el {fecha}.», «Falta 1 día para la fecha límite del registro, el {fecha}.» y «La fecha límite del registro es hoy.» |
| R28-007 | Panel y P13, fecha vencida | «La fecha límite del registro venció el {fecha}. Todavía puede registrar.» |
| R28-008 | P7, envío | «Enviar recordatorio», «Enviar recordatorio a {n} secciones» y, con una, «Enviar recordatorio a 1 sección», que cuentan solo las enviables que se mandan, 100 como máximo |
| R28-009 | P7, confirmación del envío a varias secciones | «Se envía un recordatorio a los docentes de {n} secciones.», «Enviar» y «Cancelar». El nombre accesible de «Enviar» es «Enviar el recordatorio a los docentes de {n} secciones» |
| R28-010 | P7, lectura | «Recordatorio enviado el {fecha}. Sin leer.», «Recordatorio enviado el {fecha}. Leído.», «Recordatorio enviado el {fecha}. Lo leyó 1 de {n} docentes.» y «Recordatorio enviado el {fecha}. Lo leyeron {l} de {n} docentes.» |
| R28-011 | P7 y 409 de la ruta 37, sección ya recordada hoy | «Ya envió un recordatorio a esta sección hoy. Puede enviar otro mañana.» |
| R28-012 | Los demás 409 de la ruta 37, y P7 con el segundo | «La sección no tiene pasos pendientes que recordar.», «La sección no tiene otro docente a quien recordar.» y «Solo se envían recordatorios del periodo vigente.» |
| R28-013 | Fecha límite en P7 | «Fecha límite del registro» y, si la cuenta tiene más de una carrera, «Fecha límite del registro, {carrera}» con el código de la carrera. Solo para la coordinación de la carrera, «Fijar fecha límite», «Cambiar fecha límite», «Guardar fecha» y «Quitar fecha» |
| R28-014 | Errores de la ruta 38 | «Elija una fecha desde hoy hasta dentro de 180 días.», «Solo se fija la fecha del periodo vigente.» y «La carrera no está a su cargo.» |
| R28-015 | P15 y menú | «Mensajes», «Ver mensajes anteriores» y, con la lista vacía, «No tiene conversaciones en este periodo.». Debajo va una ayuda por cuenta (ABET-22, Front `740914f`). La del docente es «Cuando su curso tenga coordinación, podrá escribirle desde aquí.» La de la coordinación del curso es «Aquí aparece cada docente que dicta una sección de sus cursos y tiene su cuenta activa. Las secciones que dicta usted no abren una conversación.», que en la entrega 4 pasa a R28-052 |
| R28-016 | Contraparte | «Coordinación del curso {codigo}». Sin nombre, «Docente de la sección {numero}» con la menor de sus secciones, «Docente {k} de la sección {numero}» si hay dos sin nombre en ella, en el orden de la ruta 39, y «Docente que ya no dicta el curso» |
| R28-017 | Aviso fijo del campo | «No escriba nombres, códigos ni notas de estudiantes.» |
| R28-018 | Cabecera de la conversación | «La lee la coordinación del curso, también si cambia la persona.» |
| R28-019 | 422 de la ruta 41 | «El mensaje no puede llevar códigos ni correos. Escríbalo sin datos de estudiantes.», «Escriba un mensaje de 1 a 1000 caracteres.» y, por un carácter de control o que la base no puede guardar, el texto que ya usa la declaración de mejora |
| R28-020 | 409 de la ruta 41 | «El docente ya no dicta este curso en el periodo.», «El curso no tiene coordinación en este periodo.», «La conversación es de un periodo anterior y solo se puede leer.» y «Ese envío ya se usó con otro mensaje. Escriba el mensaje otra vez.» |
| R28-021 | 429 de la ruta 41 | «Envió muchos mensajes seguidos. Espere un minuto.» |
| R28-022 | Conversación, última revisión | «Última revisión: {hora}. Pulse «Actualizar» para ver si hay mensajes nuevos.» y «Actualizar» |
| R28-023 | Panel y P13, si la ruta 39 falla o todavía no responde | «Tiene {n} conversaciones con mensajes sin leer.», «Tiene 1 conversación con mensajes sin leer.» y «Abrir Mensajes» |
| R28-024 | P7, resultado del envío | «Se envió un recordatorio a los docentes de {n} secciones.», «Se envió un recordatorio al docente de la sección {numero}.», «Se envió un recordatorio a los docentes de la sección {numero}.» si `destinatarios` pasa de 1, y «Se envió a {e} de {n} secciones.» si alguna se omitió |
| R28-025 | P7, fecha vencida | «La fecha límite del registro venció. Los docentes todavía pueden registrar.», junto a la fecha |
| R28-026 | Línea de lo vencido | «Tiene 1 paso vencido, el R-17 de la sección {numero}. La fecha límite del registro venció el {fecha}.» y «Ir al paso vencido de la sección {numero}». Con otros por vencer suma «Otro vence el {fecha}, el de la sección {numero}.» o «Otros {n} pasos vencen pronto.» Con varios vencidos dice «Tiene {n} pasos vencidos.» y «Ver los {n} pasos vencidos» |
| R28-027 | P7, filtro | «Mostrar secciones» como leyenda oculta, «Todas ({n})», «Faltan ({n})» y «Sin leer ({n})» |
| R28-028 | Panel y P13, línea por conversación | «{contraparte}, {n} mensajes sin leer» y «{contraparte}, 1 mensaje sin leer», con la contraparte de R28-016. A la coordinación se le suma «curso {codigo}» después de la contraparte |
| R28-029 | P13, tarjeta | «Mensajes nuevos» |
| R28-030 | P3, P4 y P7, conversación | «Escribir a la coordinación del curso», «Escribir a {nombre}» y, sin nombre, «Escribir al docente de la sección {numero}» o «Escribir al docente {k} de la sección {numero}», y «Cerrar la conversación» |
| R28-031 | Panel, falla al leer los pasos | «No pudimos cargar sus avisos.» y «Volver a cargar los avisos» |
| R28-032 | P7 del curso, falla de la ruta 36 | «No pudimos cargar el avance del curso {curso}.» y «Volver a cargar el avance» |
| R28-033 | P7 del curso, sección con el R-17 declarado | «R-17 declarado» |
| R28-034 | P7, nombre accesible del botón de una sección | «Enviar recordatorio a la sección {numero}» |
| R28-035 | P7, tarjeta de la fecha de la carrera | «La fecha límite solo recuerda. No bloquea ninguna carga ni declaración.» |
| R28-036 | Conversación, envío | «Enviar mensaje» y, mientras espera la respuesta, «Enviando» |
| R28-037 | Conversación, etiqueta del campo | «Escriba su mensaje» |
| R28-038 | Conversación, contador del campo | «{n} de 1000» |
| R28-039 | Conversación vacía, sin otro texto | «Todavía no hay mensajes.» |
| R28-040 | Conversación, divisor antes del primer mensaje sin leer | «Mensajes nuevos» |
| R28-041 | P15, marca de la lista | «Mensaje nuevo» |
| R28-042 | Conversación, nombre del propio lado | «Usted» |
| R28-043 | Conversación, falla de la ruta 40 | «No pudimos cargar los mensajes.» y, solo si falla al abrir o en «Ver mensajes anteriores», «Volver a cargar los mensajes» |
| R28-044 | P15, falla de la ruta 39 | «No pudimos cargar sus conversaciones.» y «Volver a cargar las conversaciones» |
| R28-045 | Entrega 4. Contraparte del hilo con la carrera | «Coordinación de la carrera {nombre}» para la coordinación del curso y «Coordinación del curso {codigo}» para la de la carrera |
| R28-046 | Entrega 4. Cabecera del hilo, en lugar de R28-018 | «Leen y escriben aquí todas las cuentas que coordinan el curso {codigo} o la carrera {nombre}, también si cambian las personas.» |
| R28-047 | Entrega 4. P15, segunda línea de la fila del hilo | «Curso {codigo}» para la coordinación del curso y «Carrera {nombre}» para la de la carrera |
| R28-048 | Entrega 4. Panel y P13, línea por hilo sin leer | «Coordinación de la carrera {nombre}, curso {codigo}, {n} mensajes sin leer» y «Coordinación del curso {codigo}, carrera {nombre}, {n} mensajes sin leer», con «1 mensaje sin leer» en singular |
| R28-049 | Entrega 4. Lado de cada mensaje del hilo, en lugar de R28-042 | Los dos nombres de R28-045, también para el lado propio |
| R28-050 | Entrega 4. 409 de la ruta 41 | «La carrera no tiene otra coordinación activa.» |
| R28-051 | Entrega 4. Lista vacía de quien coordina una carrera y ningún curso | «Aquí aparece la coordinación de cada curso del plan de su carrera, cuando es una cuenta activa distinta de la suya.» |
| R28-052 | Entrega 4. Lista vacía de quien coordina un curso, también si coordina una carrera | «Aquí aparecen los docentes con cuenta activa que dictan una sección de sus cursos y la coordinación de la carrera, si es otra cuenta. Las secciones que dicta usted no abren una conversación.» |

P7 conserva sus textos de hoy donde ya dice el mismo estado. Son «Sin carga», «Declaración pendiente.», «El curso no tiene secciones en este periodo.» y el `detail` de una falla de la ruta 17.

## Costo de las consultas

El supuesto es de 60 cuentas en 22 días hábiles al mes, de las que 20 conversan cada día. El uso real no se conoce. La fila de la ruta 40 por reloj, con 52 800 peticiones, sale de la tabla el 2026-12-24 con la decisión sobre J-222.

| Origen | Cálculo al mes | Peticiones |
| --- | --- | --- |
| Ruta 34, al llegar, al volver, al abrir el panel y tras una escritura | 60 × 22 × 15 | 19 800 |
| Abrir una conversación en cualquier lugar (rutas 39, 40 y 42), 4 veces al día | 20 × 22 × 4 × 3 | 5 280 |
| Ruta 39 en el panel y en P13 con mensajes sin leer, 5 veces al día | 20 × 22 × 5 | 2 200 |
| Ruta 39 al abrir P3, P4 o P7, 4 veces al día | 60 × 22 × 4 | 5 280 |
| Enviar 10 mensajes al día (rutas 41 y 40) | 20 × 22 × 10 × 2 | 8 800 |
| Marcar leídos los que llegan (rutas 42 y 34) | 20 × 22 × 10 × 2 | 8 800 |
| **Total** | | **50 160** |

- **Invocaciones.** Vercel Hobby incluye 1 millón al mes ([plan Hobby](https://vercel.com/docs/plans/hobby)). El total usa cerca del 5 %. La tabla no cuenta las consultas de la ruta 40 al volver a la pestaña ni con «Actualizar», cuya frecuencia no se conoce.
- **CPU.** El mismo plan incluye 4 horas de CPU activa al mes para todo el Back, y la spec 028 se fija un tope de 1 hora, que con 50 160 peticiones son 0,072 segundos por petición. Vercel carga además a cada petición la CPU que el proceso gasta mientras la espera, 9,6 ms por segundo en el preview. Esa espera es del Back entero y no solo del chat, y las peticiones de una misma instancia se la reparten. El gasto calculado es un intervalo.

  | Parte | Supuesto | CPU al mes |
  | --- | --- | --- |
  | Peticiones de la spec 028, el mínimo | 50 160 a 29,4 ms, la media en caliente de la ruta 34 | 0,41 horas |
  | Espera de una instancia | Despierta 8 horas al día por 22 días, 176 horas a 9,6 ms por segundo | 1,69 horas |
  | Suma, el máximo con una instancia | Toda la espera del Back se carga a la spec 028 | 2,10 horas |

  La spec cabe en su tope de 1 hora si se cuentan solo sus peticiones, y no cabe si se le carga toda la espera del Back. Con la espera incluida cabría hasta con unas 61 horas de instancia despierta al mes, cerca de 2,8 por día hábil. El máximo cabe en las 4 horas de Vercel, que también pagan las demás rutas. Cada instancia más que siga despierta esas 176 horas suma otras 1,69. El cálculo supone la misma tasa en Production, donde no se midió, y el mismo costo en las rutas 40, 41 y 42 que en la 34. Reemplaza el máximo anterior de 3,48 horas, que contaba la misma espera una vez por petición.
- **Base.** Neon Free incluye 100 horas de cómputo (CU-h) por proyecto al mes y suspende la base tras 5 minutos sin uso ([planes](https://neon.com/docs/introduction/plans)). El tope del proyecto entero es de 60 CU-h. Sin el reloj, una conversación abierta que nadie toca ya no impide la suspensión. Las demás peticiones sí despiertan la base, y con el supuesto de la tabla son 2 280 al día, una cada 13 segundos si se reparten en 8 horas. Por eso la cota de 58 CU-h de T989, con la base activa 8 horas por 22 días, se conserva como el caso más alto con un solo endpoint activo, y el ahorro no está medido.
- **Resultado de T989.** La consulta cada 30 segundos no cabe. Mide 133 ms de CPU de media contra los 35 ms que daba 1 hora entre 102 960 peticiones, así que la conversación se publica sin ella (J-222) y se pone al día al abrir, al volver a la pestaña, al enviar y con «Actualizar». El detalle está en `audit.md`.
- Las cifras de los planes salen de una búsqueda del 2026-12-23 y no de las cuentas. `db/README.md` dice que Neon usa el plan gratuito, y T989 lee los dos planes en las cuentas, `free_v3` en Neon y `hobby` en Vercel.

## Entrega 4 · Hilo con la carrera

Enmienda del 2026-12-29 (ABET-23). Nada de este apartado está escrito en código ni aplicado en una base.

### Esquema, V1_27 descrita y no escrita

| | Opción A, la recomendada. Las tablas de V1_26 con una carrera | Opción B. Tres tablas aparte |
| --- | --- | --- |
| Qué cambia | `acceso.conversacion` suma `carrera_id`, que admite nulo, y `profesor_id` pasa a admitirlo. Un CHECK exige exactamente uno de los dos. `ck_mensaje_lado` suma CARRERA | `acceso` suma el hilo, sus mensajes y sus lecturas, con las mismas columnas y CHECK de V1_26 |
| Filas existentes | No cambian. Todas tienen docente y cumplen el CHECK | No se tocan |
| Clave de envío y cupo | Siguen en una sola tabla y valen entre los dos tipos sin código nuevo | La unicidad por autor no cruza tablas, y el cupo suma dos conteos |
| Respaldo sin datos | Ya está. `ACCESO_SIN_DATOS` excluye las tres tablas | `respaldar_neon.sh` suma tres nombres y se publica en `main` antes de la migración. Un respaldo con el guion viejo se lleva los mensajes |
| Permisos | Una columna más en un INSERT | Tres tablas más en las listas exactas |
| Riesgo de que un docente vea el hilo | Existe si una consulta olvida el tipo. Lo cubren AD-514, FR-397 y SC-188 | Menor, por la separación física |

Se recomienda la opción A. El riesgo que la B evita se cubre con una consulta propia y una prueba de dos mundos, y la B suma un riesgo que la A no tiene, el del respaldo con mensajes.

Contenido de V1_27 con la opción A, solo DDL.

1. `acceso.conversacion.carrera_id`, `smallint`, admite nulo, con su foránea a `abet.carrera`.
2. `profesor_id` sin NOT NULL, y un CHECK con `num_nonnulls(profesor_id, carrera_id) = 1`.
3. Índice único parcial por `periodo_id`, `asignatura_id` y `carrera_id`, donde `carrera_id` no es nulo. `uq_conversacion_pareja` no cambia, porque trata los nulos como distintos.
4. `ck_mensaje_lado` se reemplaza por uno con PROFESOR, COORDINACION y CARRERA. El lado de la coordinación del curso sigue siendo COORDINACION en los dos tipos.
5. Los comentarios de las columnas que cambian.

La migración toma un bloqueo exclusivo breve sobre dos tablas. Si otra spec toma V1_27 antes, pasa al número siguiente.

### Permisos y controles

- **`abet_app`.** Suma INSERT de `conversacion.carrera_id`. El SELECT es de tabla y ya cubre la columna. Ningún UPDATE, DELETE ni TRUNCATE nuevo. `crear_rol_app.sql` compara listas exactas, así que suma la columna solo si existe en la base.
- **`abet_lectura`, `powerbi_lectura` y `abet_respaldo`.** Sin cambios.
- **Q30.** Suma el motivo LADO_NO_ES_DE_LA_CONVERSACION, para un PROFESOR en un hilo con la carrera o un CARRERA en una conversación con un docente. LADO_CONTRADICE_AL_AUTOR sigue solo para las conversaciones con docentes. Q30 no mira quién coordina hoy, así que un relevo deja 0 filas. Como nombra `carrera_id`, `controles_neon.sql` lleva la versión de V1_26 y la de V1_27 en un `\if` por versión. No hace falta un número de control nuevo.
- **Respaldo.** `respaldar_neon.sh` no cambia. T1006 repite su prueba con un hilo con la carrera. Restaurar un respaldo devuelve la base sin mensajes, como hoy.

### Rutas

No hay rutas nuevas. El orden de los errores, `no-store` y la forma de los mensajes son los de la entrega 2.

| Ruta | Qué suma | Errores propios |
| --- | --- | --- |
| 34 | `sin_leer_con_la_carrera`, entero desde 0, siempre presente. `sin_leer` no lo incluye | Ninguno |
| 39 | `con_la_carrera[]`, siempre presente, con `asignatura`, `carrera` (código), `carrera_nombre`, `lado` (COORDINACION o CARRERA), `sin_leer`, `ultimo_en` y `puede_escribir`, por asignatura y después por carrera | Ninguno |
| 40 | Consulta `carrera` en lugar de `profesor`. `lado` de cada mensaje puede ser CARRERA | 422 genérico con los dos, 422 de la ruta 28 con una carrera mal formada y el 403 de siempre |
| 41 | La misma consulta | Los de la 40, y 409 en este orden, que es clave ya usada, periodo que no es el vigente y falta de la otra parte. Después, 429 |
| 42 | La misma consulta | Los de la 40, y 422 con un `hasta` de otra conversación |

Un ejemplo de `con_la_carrera` con datos inventados es `{"asignatura": "999001", "carrera": "AMB", "carrera_nombre": "Ingeniería Inventada", "lado": "COORDINACION", "sin_leer": 2, "ultimo_en": "2026-12-29T09:40:00-05:00", "puede_escribir": true}`.

Quién ve qué en la ruta 39, y qué responden las otras tres.

| Situación del hilo | Ruta 39 | 40 y 42 | 41 |
| --- | --- | --- | --- |
| Las dos partes activas, con mensajes o sin ellos | Sale, `puede_escribir` verdadero en el periodo vigente | 200 y 204 | 201 |
| Falta la otra parte y hay mensajes | Sale, `puede_escribir` falso | 200 y 204 | 409 |
| Falta la otra parte y no hay mensajes | No sale | 403 | 403 |
| El curso no está en el plan vigente de la carrera | No sale | 403 | 403 |

La ruta 42 en un hilo sin mensajes responde 422, porque ningún `hasta` existe, como hoy.

### Compatibilidad

| Combinación | Qué pasa |
| --- | --- |
| Back 0.24.0 con la base en V1_27 | Sigue igual. Inserta conversaciones con docente, y `PAREJAS` descarta una fila sin `profesor_id` al unirla con la cuenta. Sale de leer el código, y T1006 lo prueba |
| Back nuevo con la base en V1_26 | Las rutas 34 y 39 de la coordinación fallan. Por eso la migración va antes |
| Front 0.24.0 con el Back nuevo | Ignora las dos claves nuevas. La lista, la campana y el menú quedan como hoy, y nadie ve el hilo hasta recargar con el Front nuevo |
| Front nuevo con un Back sin las claves | Se ve como el 0.24.0 y no manda `carrera` |
| Pestaña con el Front nuevo y el Back devuelto a 0.24.0 | Ese Back ignora `carrera` y trata la petición como de un docente. Quien coordina recibe 403. Quien además dicta el curso escribe en su propia conversación de docente, que lee la misma coordinación del curso. Para volver atrás se retira primero el Front |

### Lo que un docente podría deducir

- Las claves nuevas salen para todas las cuentas con el mismo valor fijo para un docente, así que su presencia no dice nada de su curso.
- `mensaje_id` es una serie de todo el sistema. Un salto dice que alguien escribió en algún lugar, como ya pasa con las conversaciones de otros cursos, y no dice quién ni en qué curso.
- Los tiempos de respuesta no se igualan. Una cuenta PROFESOR no consulta los hilos en las rutas 34 y 39, y el 403 de las rutas 40 a 42 sale antes de leer mensajes.

### Costo

La ruta 34 suma una consulta solo para las cuentas COORDINADOR. No hay consulta por reloj ni rutas nuevas. El número de hilos por carrera no se conoce aquí, y una carrera tiene uno por cada curso de su plan con coordinación. T1014 mide las rutas 34 y 39 con esa cuenta contra el tope de 1 hora de «Costo de las consultas».

### Orden de publicación

1. V1_27 en la rama develop de Neon, desde `ssh windows-worker`, después `crear_rol_app.sql` y `controles_neon.sql` en 0.
2. El Back y después el Front en `develop`, con el humo de T1013 y la medida de T1014.
3. Con el pedido de Jefferson (SC-192), los mismos pasos en la rama principal, que son migración, permisos, controles en 0, Back y al final Front.
4. Para volver atrás, primero el Front y después el Back. V1_27 no se revierte, y los hilos quedan guardados sin verse.

## Phases

| Fase | Qué | Dónde |
| --- | --- | --- |
| 0 | Spec, revisión y aprobación, hecha el 2026-12-24 | Back, rama `docs/` |
| 1 | Contrato de la entrega 1, con BR-AVISOS, textos y diseño conciliado | Back y Front |
| 2 | Base y Back de la entrega 1 | Back |
| 3 | Front de la entrega 1 | Front |
| 4 | Humo, cierre y publicación de la entrega 1 | Back, Front, Neon y Vercel |
| 5 | Contrato, base y Back de la entrega 2 | Back y Front |
| 6 | Front de la entrega 2 | Front |
| 7 | Humo, medida del costo, cierre y publicación de la entrega 2 | Back, Front, Neon y Vercel |
| 8 | Entrega 4, el hilo con la carrera, con su contrato, V1_27, Back, Front, humo y publicación (T1003 a T1016) | Back, Front, Neon y Vercel |

## Restricciones y orden de publicación

1. En cada entrega el orden es la migración, `crear_rol_app.sql`, `controles_neon.sql` en 0, el Back y al final el Front. El callback de Flyway repone solo los permisos de lectura, así que `crear_rol_app.sql` es un paso aparte, y sin él las rutas nuevas fallan con 42501. La CI corre las migraciones y ese guion dentro de `db/pruebas/correr_pruebas.sh`. El Front tolera un Back sin la ruta 34.
2. V1_25 y V1_26 corren solo desde `ssh windows-worker`, primero en la rama develop de Neon y en la principal con el permiso de Jefferson.
3. Si otra spec toma V1_25 antes, estas migraciones pasan a los números siguientes, porque Flyway corre sin `outOfOrder`.
4. El respaldo que excluye las tres tablas de mensajes se publica con la entrega 1. V1_26 no corre en una base hasta que `respaldar_neon.sh` de `main` y de `develop` lo traiga. Desde entonces el flujo `respaldo-neon`, que se lanza a mano, se corre solo desde esas dos ramas, porque una rama vieja trae el guion viejo.
5. La entrega 2 se publica solo cuando Jefferson lo pida (SC-186).

## Riesgos

- **Texto libre.** Una persona puede escribir un nombre, una nota o un código partido con espacios y ningún patrón lo ve. El aviso fijo lo pide y no lo impide. Jefferson acepta ese riesgo el 2026-12-24 (D-131).
- **Acceso de administración.** Quien administra la base y el rol `abet_respaldo` pueden leer los mensajes. La spec no los cifra. La respuesta a D-131 no menciona este punto.
- **Hilo con la carrera.** Todas las cuentas de la carrera leen lo que escribe una coordinación de curso, y una fila de carrera nueva abre todos sus hilos, también los de periodos anteriores. La pantalla lo avisa antes de escribir (R28-046), sin decir cuántas cuentas son.
- **Curso compartido.** Un curso de dos carreras toma la fecha más próxima, así que una carrera adelanta el plazo de un curso que la otra también tiene. Ninguna pantalla dice de qué carrera viene.
- **Herencia.** La coordinación nueva lee lo que se escribió a la anterior. La pantalla lo avisa siempre (J-223).
- **Copias.** El respaldo deja fuera los mensajes, y restaurarlo devuelve una base sin ellos y sin permisos, porque va con `--no-privileges`, así que después corren los guiones de roles. El historial de restauración de Neon sí los trae, 6 horas en el plan gratuito (`db/README.md`).
- **Registro de lectura.** La base guarda cuándo se dibujó el recordatorio a cada persona. La coordinación recibe cuántos lo leyeron, no quién ni cuándo, aunque en una sección con un solo docente el número lo dice. El docente lo sabe por R28-004 (J-227).
- **P13 y la cabecera.** El botón principal ya termina en el borde de la pantalla de 375x812 con la cuenta más cargada. Por eso los dos textos van debajo del botón y la campana no suma alto (SC-182).
- **Alcance del aviso.** Quien no entra al sistema no ve nada hasta la entrega 3.
