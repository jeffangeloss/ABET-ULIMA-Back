# Cambios

Los cambios visibles de este repositorio quedan aquí. El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y las versiones siguen [SemVer](https://semver.org/lang/es/). La versión vigente está en `VERSION`.

## Sin publicar

### Añadido

- La enmienda de la spec 028 para el hilo entre la coordinación del curso y la de la carrera (ABET-23), con US-400 a US-405, sus 6 archivos de escenarios, la migración V1_27 y las tareas T1003 a T1016. El Gerente ABET aprueba la enmienda el 2026-12-29. El contrato registra los textos de P15 y el conteo de hilos en la ruta 34.
- V1_27 agrega una referencia a la carrera en las conversaciones y el lado CARRERA en los mensajes. Q30 comprueba que el lado corresponda al tipo de conversación.
- Las rutas 39 a 42 permiten a las coordinaciones del curso y la carrera listar, leer y escribir en el mismo hilo. Los envíos comparten el cupo y la clave con las conversaciones con docentes. La ruta 34 devuelve `sin_leer_con_la_carrera` sin incorporarlo al contador anterior.

## [0.24.0] - 2026-12-26

Esta versión suma los avisos y los mensajes. La coordinación de la carrera fija una fecha límite para el registro, y la coordinación del curso envía recordatorios a sus docentes, que los ven en una campana con su contador. La coordinación del curso y cada docente conversan por mensajes de solo texto. Quien tiene una cuenta autorizada puede ingresar con un código que llega por correo, y la coordinación con más de un curso filtra «Resumen del curso» y «Histórico por profesor» por curso.

Antes del despliegue, la base principal necesita V1_25, V1_26 y los permisos de `abet_app` de `crear_rol_app.sql`. Para el código por correo, Production necesita `RESEND_API_KEY` y `RESEND_FROM_EMAIL`.

### Añadido

- La spec 028 deja fuera la consulta de la conversación cada 30 segundos, porque la medida de T989 no cabe en el presupuesto (J-222, ABET-18). La conversación se pone al día al abrirla, al volver a la pestaña, al enviar y con «Actualizar». No cambia el Back, y el Front la quita con T1002 (PR Front #213 y #214). El costo calculado de la spec va de 0,41 horas de CPU al mes, con solo sus peticiones, a 2,10, con toda la espera de una instancia del Back.
- La medida en develop de la consulta periódica de la spec 028 (T989, ABET-18) consta en `audit.md`, con la CPU de Vercel de las rutas 34, 39 y 40, el cómputo de Neon y la conclusión de que no cabe en el tope de 0,035 s por petición. No cambia código ni la rama principal.
- V1_25 y V1_26 están aplicadas en la rama develop de Neon, con los permisos de `abet_app` comprobados, y `audit.md` registra el estado de T989 (ABET-17 y ABET-18). La rama principal no cambia.
- La auditoría de la entrega 2 de la spec 028 (`audit.md`), con sus 86 escenarios, el humo con el navegador, la medida local de las rutas 34, 39 y 40 y dos defectos hallados, y la línea de Verification de BR-MENSAJES (ABET-18, T988 y T994).
- La ruta 34 suma `conversaciones_sin_leer`, que cuenta conversaciones y no mensajes y entra en `sin_leer` (spec 028, entrega 2, ABET-18, T987). Desde esta versión la ruta 34 también necesita V1_26 y los permisos de `abet_app` en la base.
- La guía «Restaurar un respaldo» de `db/README.md` dice que los mensajes no vuelven y suma el retiro de permisos sin el que `crear_rol_app.sql` se detiene en una base restaurada (spec 028, ABET-18, T986).
- El envío de los mensajes de la spec 028 (entrega 2, ABET-18, T985). La ruta 41 guarda un texto de 1 a 1000 caracteres sin códigos ni correos, no duplica un reintento y admite 10 mensajes por minuto de cada cuenta. El registro guarda el estado y el motivo de cada envío, nunca su texto.
- La lista y la lectura de los mensajes de la spec 028 (entrega 2, ABET-18, T984). La ruta 39 da las conversaciones de la cuenta, la 40 sus mensajes de 50 en 50 y la 42 anota hasta dónde leyó. Solo el docente y la coordinación del curso las leen. Las rutas necesitan V1_26 y sus permisos en la base antes de publicarse.
- Las tablas de los mensajes de la spec 028 (entrega 2, ABET-18, T983). La migración `V1_26__mensajes.sql` crea las conversaciones, sus mensajes de solo texto y hasta dónde leyó cada cuenta, y la base rechaza un texto con un código o un correo. La consulta de control Q30 los vigila. La migración con los permisos de `abet_app` se aplica en Neon antes de publicar el código que las use.
- El contrato de los mensajes de la spec 028 (entrega 2, ABET-18, T981), con BR-MENSAJES, sus textos, los campos, los 422 y el orden de los 409 de las rutas 39 a 42 que faltaban, los textos R28-036 a R28-044, la condición de FR-383 para un Back sin chat y la regla de P7 para una cuenta con carrera y curso, que conserva los dos permisos y ve la vista del curso en los cursos que coordina. No cambia el sistema.
- La auditoría de la entrega 1 de la spec 028 (`specs/028-avisos-y-mensajes/audit.md`), la «Verification» de BR-AVISOS con las corridas del Front y del humo, T970 a T975 marcadas en `tasks.md` y la enmienda del 2026-12-24 de FR-371 con las cuatro decisiones de P7 del Gerente ABET (ABET-17, T975).
- La spec 028 «Avisos y mensajes» queda aprobada el 2026-12-24, con 15 historias en dos entregas, sus escenarios, su plan y sus tareas. Con las respuestas de Jefferson de ese día, la carrera fija una sola fecha límite para todos (D-132) y los mensajes se publican solo cuando él lo pida (D-131). No cambia el sistema (ABET-17 y ABET-18).
- El Back de los avisos de la spec 028 (entrega 1, ABET-17). La migración `V1_25__avisos.sql` crea las tablas de los recordatorios, de sus destinatarios y de la fecha límite de la carrera. La ruta 34 da los avisos de la cuenta y la 35 anota su lectura, la 36 y la 37 dan el estado y el envío del recordatorio de la coordinación del curso, y la 38 lee y fija la fecha límite de la coordinación de la carrera. El respaldo de Neon ya excluye las tablas de mensajes de la entrega 2. La migración y los permisos de `abet_app` se aplican en Neon antes de publicar esta versión.

- Las cuentas autorizadas pueden solicitar un código de acceso por correo y usarlo para iniciar sesión. El código vence a los 10 minutos y sirve una sola vez (ABET-4, T083).
- La [spec 026](specs/026-tablero-por-rol/spec.md) suma la regla del filtro de curso para la coordinación con más de un curso en «Resumen del curso» y en «Histórico por profesor» (US-399, ABET-15). Sin curso elegido se ven todos juntos, con un curso elegido las cifras, los profesores y las secciones son de ese curso, y «Ver el R-18 del curso» aparece para ese curso y el periodo a la vista. El Front la construyó (PR 205 y PR 206) y la ruta 28 no cambia. Un curso de la dirección que la carrera elegida no trae abre sin curso elegido y con los datos de esa carrera, y el texto «sin cargas publicadas» sale solo sin carrera elegida. El mosaico con una sola opción y el histórico sin el botón del R-18 quedan decididos (ABET-15, cierre).

### Corregido

- Tres correcciones de los mensajes de la spec 028 antes de publicarlos (ABET-18). Un mensaje sin ningún carácter visible responde 422 y no se guarda, con la misma lista en la API y en `ck_mensaje_texto`. La hora de un mensaje es la de guardarlo y no la de empezar a esperar su turno. La ruta 39 ordena las secciones por su número, así que la 851 sale antes que la 1002. V1_26 se edita en su mismo archivo, porque no está aplicada en Neon.

- La [auditoría de la spec 019](specs/019-precarga-visual/audit.md) y su T996 registran la corrección de las tres fallas de ABET-20 en el PR Front #204 (`eeb9855`), con sus pruebas y los controles P1, P2 y P3 como pruebas permanentes. La matriz de cumplimiento retira la razón de «Atrás desde P4 abierta con «Ver resultado» vuelve a P7», que ya tiene prueba (ABET-15).

- La [auditoría de la spec 007](specs/007-experiencia-por-cuenta/audit.md) registra 32 escenarios cubiertos, incluido el regreso de P4 a P7, y tres pendientes de decisión. La [auditoría de la spec 019](specs/019-precarga-visual/audit.md) incorpora la segunda revisión y remite a ABET-20 por las fallas abiertas (ABET-16).

- Las listas de tareas de las specs registran las constancias de las tareas hechas, el motivo de cada retiro y los pendientes de las casillas abiertas (ABET-9).

- La spec 016 registra el retiro del R-18 propuesto y el estado de sus tareas. La spec 024 y la auditoría de la spec 001 reflejan las decisiones de Jefferson sobre el Portafolio y los niveles fuera de escala (ABET-8 y ABET-10).

- El envío del código de acceso identifica al Back ante Resend con un `User-Agent` fijo. Si Resend responde con un error HTTP, el registro incluye el estado numérico junto al evento y al tipo de falla (ABET-4).
- La prueba de privacidad revisa el contenido completo para todos los autores y aplica el modo `--pr` para los autores distintos de Dependabot. En la declaración de mejora, el patrón de correos acota la coincidencia antes de la arroba a 64 caracteres y sigue rechazando los textos con correos (ABET-14).

### Cambiado

- Se actualizan `annotated-doc` a 0.0.7, `pycparser` a 3.12 y `psycopg` y `psycopg-binary` a 3.3.9 en el lock y el export de dependencias (ABET-14).

## [0.23.1] - 2026-12-21

Esta versión incluye los cambios de 0.22.0 y 0.23.0, que nunca tuvieron tag. Incorpora «Trabajos de los alumnos», el registro de descargas y el nuevo formato de los Excel R-17 y R-18.

### Cambiado

- El README distingue la versión 0.21.0 de Production de la 0.23.0 de `develop`. El estado de las specs 001 y 020 a 027 cita la aprobación registrada o la fusión de su PR en `develop`.
- La integración continua usa `astral-sh/setup-uv` v10.4.0 fijada por SHA en el paso que instala uv 0.12.8 para Python 3.12 (Dependabot #80).

### Corregido

- Los Excel R-17 y R-18 centran el contenido de las tablas en ambos ejes y usan «PI 6.1: Oportunidad de mejora» como rótulo de los recuadros de análisis. El R-17 deja de dibujar filas sin PI en la tabla II y el R-18 oculta las filas sin sección antes del porcentaje de cumplimiento.
- La hoja «Constancia» del R-17 centra las celdas con contenido en ambos ejes y conserva el ajuste de texto.
- El «Resumen por categorías» del R-18 separa el tipo y el campo con dos puntos en las cuatro filas de conteo, como en «Oportunidad de mejora: Causas».

## [0.23.0] - 2026-12-19

Versión de `develop`, sin tag ni Release. No llega a `main` ni a Production hasta T941 de la spec 027 y T750 de la spec 025, porque la base principal todavía no tiene V1_24.

### Agregado

- V1_24 crea `abet.descarga`, de solo INSERT, con una fila por cada descarga entregada del R-17 (ruta 7) o del R-18 (ruta 22). La fila guarda la cuenta, el documento, la declaración vigente y el SO, sin datos de estudiantes ni el archivo (spec 025, US-335 y US-336, FR-302, BR-R17-19 y BR-R18-38). `abet_app` lee la tabla e inserta solo sus cinco columnas, y la consulta de control Q28 entra en `pruebas.sql` y en `controles_neon.sql`.
- El campo `r17` de las rutas 4 y 17 suma `declarada` y `descargado`, y la ruta 29 suma `descargado` del R-18. `descargado` es verdadero solo con una fila de la cuenta de la sesión para la declaración vigente, así que declarar otra vez lo apaga (US-337, FR-304 y FR-351).

### Cambiado

- Las rutas 7 y 22 corren en una transacción REPEATABLE READ de lectura y escritura y anotan la descarga en la misma transacción del libro. Si la fila no se puede escribir, responden 500 sin archivo (FR-303 y AD-493). El .zip de la ruta 19 no anota descargas y sigue de solo lectura.

### Sin cambios

- La rama develop de Neon está en Flyway 1.24 desde el 2026-12-19 a las 11:36, con respaldo cifrado previo. La principal no recibe V1_24 hasta T941 de la spec 027.
- Un Front sin la entrega 2 sigue funcionando con este Back, porque `declarada` y `descargado` son claves nuevas. El Front de la entrega 2 funciona con un Back anterior por AD-492.

## [0.22.0] - 2026-12-18

Versión de `develop`, sin tag ni Release. No llega a `main` ni a Production hasta que Claudia León responda D-129 de la spec 027.

### Agregado

- La ruta 32 (`GET /api/secciones/{seccion_id}/trabajos`) entrega al profesor de la sección, o a la coordinación que la dicta, los evaluados de la carga PUBLICADA en el orden del R-17, con su nivel por PI, y la plantilla vigente del curso (spec 027, US-362 a US-364, BR-TRABAJOS-01 a BR-TRABAJOS-04). Un evaluado es un alumno aceptado con al menos una medición CALIFICADO. Es la única respuesta con códigos de estudiante (BR-TRABAJOS-08 y AD-467), responde 403 sin la sección a cargo y 409 sin carga publicada, y su línea de registro no trae ningún código.
- La ruta 33 (`POST /api/secciones/{seccion_id}/trabajos/revision`) guarda el avance de los trabajos como cuentas, atado a la carga y a la plantilla del día (US-365, BR-TRABAJOS-05 y BR-TRABAJOS-06). El servidor cuenta los evaluados con la consulta de la ruta 32 y responde 409 si la carga o la plantilla cambiaron.
- La ruta 17 suma en cada sección el campo aditivo `trabajos`, con `estado`, `evaluados` y `ligados`, o `null` sin carga PUBLICADA (US-366, BR-TRABAJOS-07 y el cambio del 2026-12-18 de BR-AVANCE-04).
- V1_23 crea `abet.plantilla_trabajos`, `abet.pieza_plantilla`, `abet.revision_trabajos` y `abet.revision_trabajos_pieza`, sin ninguna columna de estudiante, código ni grupo, con la plantilla general de una sola pieza «Trabajo» y el prefijo «Rubrica» reservado. `abet_app` lee las cuatro tablas e inserta solo en las dos de revisión, y Q27 de `controles_neon.sql` vigila que ninguna tabla de trabajos tenga una columna de estudiante.
- `db/datos/plantilla_trabajos_450046_2026_2.sql` carga la plantilla de Cálculo III (450046) en 2026-2, con la sola pieza «Paper» por alumno, en Word o PDF (spec 027, AD-475). La corre el dueño desde el Windows, y se detiene sin escribir nada si la plantilla vigente de ese curso en ese periodo no queda así. Otro periodo de 450046 sigue con la plantilla general. Bloquea las dos tablas de plantillas hasta el COMMIT, así que otra sesión que escribe plantillas espera, y compara los tipos con sus dimensiones, así que una pieza con `ARRAY[['pdf', 'doc', 'docx']]` no pasa.
- Cada PI de la ruta 32 trae su descripción, su instrumento, su `estadio` en la malla y los descriptores de la rúbrica general, para que P14 arme en el navegador la rúbrica de medición de cada trabajo y la general del paquete (US-380, BR-TRABAJOS-09 y AD-469).

### Seguridad

- certifi 2026.11.20 cierra el aviso crítico GHSA-6q48-6c7w-9gw2 de certifi 2026.7.22, que trae raíces emSign con claves de CA intermedias comprometidas, y entra solo en el grupo dev, por httpx. Con él suben fastapi 0.162.2, psycopg y psycopg-binary 3.3.8, click 8.5.1, pydantic 2.14.3 con pydantic-core 2.50.4 y pytest 9.2.0 con pytest-bdd 9.0.1, que pytest 9.2.0 exige, todos con al menos 14 días publicados, en un solo cambio que reemplaza los PR de Dependabot #48 a #52.

### Sin cambios

- Los archivos de los alumnos nunca llegan al servidor. P14 los lee, los ordena y los empaqueta en el navegador.
- La rama develop de Neon está en Flyway 1.23 desde el 2026-12-18 a las 20:36, y la principal sigue en 1.21. Un Front 0.21.1 sigue funcionando con este Back, porque el campo `trabajos` es aditivo y las rutas 32 y 33 son nuevas.

## [0.21.0] - 2026-12-18

### Agregado

- La ruta 28 (`GET /api/tablero`) deja leer también a la cuenta activa con rol PROFESOR (spec 026, AD-436 y FR-308), que recibe solo las filas de sus secciones de `acceso.docente_seccion`. Su `secciones[].profesores` llega vacía y la ruta ni siquiera lee el nombre de nadie (AD-437). Las rutas 17, 19 a 22 y 29 siguen en 403 para el profesor.
- La ruta 28 suma `indicadores`, una entrada por carrera, versión de catálogo, SO y PI de las filas, con `so_descripcion` y `pi_descripcion` una sola vez, y cada fila nombra la suya por su posición en `indicador` (AD-438 y FR-310).
- `scripts/api_local.sh --humo-026` arma la base desechable del humo del tablero por rol. Suma `db/datos/humo_026_inventado.sql` a la base del humo del tablero, con las cuentas inventadas del profesor, de la coordinación de un curso con varios profesores, de la de un curso con un solo profesor y de la carrera, sin cursos, secciones ni cargas nuevas.

### Cambiado

- El tope de la ruta 28 se mide en bytes del cuerpo serializado, 4 000 000, y ya no en 10 000 filas, porque con las descripciones reales 10 000 filas pesan unos 5,8 MB y Vercel entrega hasta 4,5 MB (AD-439). Un cuerpo más grande responde 413 «El tablero supera el tamaño que el servidor puede entregar.» y no deja línea `consulta_tablero` en el registro.

### Retirado

- `filas[].so_descripcion` de la ruta 28, porque la descripción del SO viaja ahora una sola vez en `indicadores` (AD-447).

### Sin cambios

- No hay migración y Neon sigue en Flyway 1.21. Un Front 0.20.0 sigue funcionando con este Back, y solo su leyenda de competencias de P8 queda sin la descripción de cada SO hasta que se publica el Front 0.21.0. El Back se publica primero, y una vuelta atrás del Back a la 0.20.0 va con la del Front a la 0.20.0.

## [0.20.0] - 2026-12-17

### Agregado

- POST y GET `/api/sesion` y la ruta 27 (`POST /api/activacion`) suman `coordina_en_periodo_vigente`, la lista ordenada y sin repetidos de los códigos de asignatura que la cuenta coordina en el periodo vigente, para que el Front arme la llegada «Mi siguiente paso» de la coordinación del curso (spec 025, US-320, BR-ACCESO-29 y FR-276). Una cuenta PROFESOR, o COORDINADOR sin filas de asignatura en ese periodo, recibe la lista vacía.
- La ruta 4 (`GET /api/secciones`) suma `r17` y `cambios_sin_declarar` en cada sección donde la cuenta sube (spec 025, US-321, BR-PERIODO-09, FR-273 a FR-275). `r17` tiene la forma y el valor del campo de la ruta 17 (`listo`, `motivo` y `provisional`), y `cambios_sin_declarar` es verdadero cuando la carga PUBLICADA de la sección tiene un borrador sin declarar o más nuevo que su declaración vigente, con la regla de `borrador_pendiente` de la ruta 14. En las secciones donde la cuenta no sube, los dos campos valen `null`, para no delatar un borrador que BR-MEJORA-05 oculta. La ruta lee todo en una sola transacción `REPEATABLE READ, READ ONLY`, como la 17, y su respuesta sigue sin cifras, textos del análisis, nombres, correos ni códigos de estudiante.
- `scripts/api_local.sh --humo-025` arma la base desechable del humo y de la medición de la spec 025 con `db/datos/humo_022_inventado.sql` y `db/datos/humo_025_inventado.sql`, que deja los cinco perfiles de la maqueta V7 con datos inventados.

### Sin cambios

- Las claves que ya traían las rutas 1, 2, 4 y 27 no cambian, así que un Front 0.19.0 sigue funcionando con este Back. No hay migración y Neon sigue en Flyway 1.21.

## [0.19.0] - 2026-12-15

### Cambiado

- Con `so`, la ruta 19 (`GET /api/resumen-curso/r17.zip`) ya no entrega el .zip del SO sin su R-18 (enmienda del 2026-12-15 de J-196 de la spec 024, decisión de Jefferson «No, es necesario declarar», FR-263 a FR-268, AD-407 y AD-408). Si el R-18 del curso no se puede armar, la respuesta lleva el estado y el motivo de la ruta 22 precedidos de «El .zip del SO N necesita el R-18 del curso. », y la cabecera `X-ABET-R18` dice cuál de los siete casos es (`R17_PENDIENTES`, `SIN_DECLARAR`, `DESACTUALIZADO`, `VARIAS_CARRERAS`, `REGLAS_DISTINTAS`, `MAS_DE_44` o `MAS_DE_SEIS_PI`). Un .zip entregado siempre dice `INCLUIDO`. Antes el .zip salía igual, sin la carpeta del R-18, y la cabecera avisaba la falta.
- El 409 de ninguna sección con su R-17 listo va antes del rechazo del R-18, y el 413 del tope de tamaño se mide solo con un .zip que ya trae su R-18. Un R-18 del SO sin ningún PI medido responde 422 «El curso no mide el SO N en el periodo.», sin cabecera. Un .zip rechazado no deja línea `descarga_r17` en el registro, y el entregado la deja con `r18=INCLUIDO`.

### Sin cambios

- Sin `so`, la ruta 19 responde igual que en la 0.18.0 (FR-267), y la ruta 7 sigue entregando el R-17 de cada sección con `so` aunque el .zip del SO se rechace (FR-268).

## [0.18.0] - 2026-12-15

### Agregado

- Los entregables del curso salen por SO, porque el Portafolio de Medición de Blackboard se ordena ahora como Ciclo, SO y Curso, sin carpeta por PI (pedido de Claudia León, spec 024, US-313 a US-319). La ruta 19 (`GET /api/resumen-curso/r17.zip`) acepta `so` y arma el .zip de ese SO, llamado como la carpeta del curso más « (SO N)», por ejemplo «450002 PRINCIPIOS DE INGENIERÍA SOSTENIBLE (SO 4).zip». Trae una carpeta por sección con su R-17 de ese SO, la carpeta «Reporte de Nivel de Cumplimiento del SO (R18)» con el R-18 del SO, «Rúbricas» con la rúbrica del SO, y «Encuesta de Percepción del SO de la Asignatura» y «Plan de Mejora (si se requiere)» con un `LEAME.txt` cada una, porque «Cargar y descomprimir» de Blackboard no crea carpetas vacías. La cabecera `X-ABET-R18` dice `INCLUIDO` o por qué el R-18 no entró (por ejemplo `SIN_DECLARAR` o `DESACTUALIZADO`), y el .zip sale igual con lo demás.
- La ruta 7 (`GET /api/cargas/{id}/r17.xlsx`) y la ruta 22 (R-18 del curso) aceptan `so` y entregan el libro solo con los PI de ese SO. La ruta 17 (avance) suma a cada sección el campo `so`, con los SO que mide su curso en el periodo, para que P7 muestre un botón por SO.
- Un `so` que no es un entero de 1 a 20 recibe 422 «El SO debe ser un número entero de 1 a 20.». Un SO que el curso no mide en el periodo recibe 422 «El curso no mide el SO N en el periodo.» en las rutas 19 y 22, y 422 «La carga no mide el SO N.» en la ruta 7.

### Sin cambios

- Sin `so`, las rutas 7, 19 y 22 responden igual que en la 0.17.0 (FR-230), así que un Front 0.17.x sigue funcionando con este Back. El Back se publica antes que el Front 0.18.0 y, si se vuelve atrás, el Front vuelve con él, porque P4 no distingue un Back 0.17.0 (AD-406).

## [0.17.0] - 2026-12-15

### Cambiado

- El .zip de los R-17 del curso (ruta 19, `GET /api/resumen-curso/r17.zip`) sigue el formato del Portafolio de Medición que pide Claudia León en su correo del 2026-12-14 (enmienda del 2026-12-15 de la spec 012, D-62 cerrada). Su raíz trae una carpeta por sección, nombrada solo con su número, con su R-17 dentro, como `410/R017_450002_410_2026-2_PROVISIONAL.xlsx`, y ya no lleva la carpeta del periodo ni la del curso, porque la coordinación lo sube con «Cargar paquete ZIP» estando dentro de la carpeta del curso. Antes cada entrada era `2026-2/450002 Principios de Ingeniería Sostenible/Sección 410/…`.
- El .zip se llama como la carpeta del curso, con el código y el nombre en mayúsculas, como «450002 PRINCIPIOS DE INGENIERÍA SOSTENIBLE.zip». La cabecera `Content-Disposition` lleva ese nombre en `filename*=UTF-8''…` y conserva `filename="R017_CODIGO_AAAA-C.zip"`, solo ASCII, para un navegador o un Front anterior (J-193). El nombre se limpia de los caracteres que un archivo no admite, pasa a mayúsculas y se corta a 100 caracteres sin cortar el código.

## [0.16.0] - 2026-12-15

### Agregado

- `db/migration/V1_21__un_coordinador_por_curso.sql` crea el índice único parcial `uq_coordinacion_alcance_curso` sobre `acceso.coordinacion_alcance (asignatura_id, periodo_id)`, así que un curso tiene una sola coordinación en cada periodo, de una cuenta activa o dada de baja (decisión de Jefferson del 2026-12-15, J-192 de la spec 022, AD-384, FR-224, SC-146, BR-ACCESO-13 y BR-ACCESO-14). Las filas de carrera quedan fuera del índice y no cambian, y cambiar la coordinación de un curso es quitar antes la fila de la cuenta anterior. Antes de crear el índice, la migración se detiene si un curso ya tiene dos coordinaciones en un periodo, y nombra el `asignatura_id` y el `periodo_id` sin ningún correo.

### Cambiado

- `db/herramientas/registrar_coordinacion.py` sale con 1 y no guarda nada, en seco y con `--aplicar`, cuando otra cuenta ya coordina el curso en el periodo, también si otra escritura gana la carrera entre la revisión y el INSERT. El aviso no nombra a la otra cuenta. La cuenta que ya coordina el curso puede repetir su registro con 0 filas nuevas, y los rechazos de forma de `--asignatura`, `--periodo` y `--carrera` nombran el valor recibido solo si tiene forma de código, así que un correo escrito por error ya no se repite.
- `db/datos/humo_022_inventado.sql`, `db/datos/historico_quimica_inventado.sql` y `db/datos/quimica_2026_1_inventado.sql` dan la fila del curso con `ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance`, así que un curso que ya coordina otra cuenta detiene la semilla en vez de quedar sin su fila.

## [0.15.1] - 2026-12-15

### Cambiado

- Solo la coordinación del curso, con su fila de asignatura y periodo, guarda el borrador y declara el análisis del R-18 (decisión de Jefferson del 2026-12-15, J-191 de la spec 022, que enmienda J-170, AD-343, FR-152, SC-106 y BR-ACCESO-27). La coordinación de la carrera, también la de la carrera de las cargas, ve el curso en la ruta 29 con `puede_editar` falso y sin el borrador, y las rutas 30 y 31 le responden 403 «El curso no está a su cargo.». Cada coordinación de curso hace su R-18 con el consolidado de todas sus secciones. La siembra del humo de la 022 (`db/datos/humo_022_inventado.sql`) da a `coordinacion.curso@example.invalid` también el curso 999002, y el texto R22-034 de `specs/020-textos-sin-ia/textos.md` pasa a «Solo la coordinación del curso escribe este análisis.».

## [0.15.0] - 2026-12-14

### Cambiado

- Un 0, o cualquier nivel numérico fuera de 1 a 4, impide publicar la carga (D-06, decisión de Jefferson del 2026-12-14). La carga queda RECHAZADA con un diagnóstico por cada fila afectada, que nombra la fila y su primer PI fuera de escala sin el valor leído, y con el mensaje «La carga no se publicó porque contiene niveles fuera de la escala de 1 a 4.»; no guarda filas ni mediciones y deja vigente la carga anterior. Un «Needs Grading» y una celda vacía con NO_SE_ADMITE siguen rechazando solo su fila. Antes, la fila con ese nivel quedaba fuera y el resto se publicaba (PR #157).
- La tabla de estudiantes del R-17 (`Tabla26`) es una matriz: una fila por estudiante con su código, y una columna «PI x.y» por cada PI de la carga, sin las columnas SO ni PROFESOR. `db/herramientas/conciliar_tabla_maestra.py --r17` lee la matriz (PR #155).
- La sesión (POST y GET) y la ruta 27 devuelven `dicta_en_periodo_vigente`, para que el Front lleve a sus secciones a quien dicta en el periodo vigente, también a la coordinación que dicta. La ruta 17 devuelve `secciones[].r17.provisional`, para que P7 avise de los R-17 provisionales solo cuando los hay (spec 007, J-46, y spec 012, FR-012; PR #158).

## [0.14.0] - 2026-12-14

### Cambiado

- El R-18 lleva el análisis propio de la coordinación del curso también cuando el curso tiene una sola sección, por decisión de la carrera del 2026-12-14. Las rutas 22 y 29 a 31 usan la declaración del curso para todo R-18, y el libro escribe la causa y la acción del curso con el nombre de quien declara y la referencia a las dos declaraciones. Se quitan el 409 UNA_SECCION de la descarga y la copia del R-17 en el libro de una sola sección (spec 022, J-170, J-172, J-174, FR-145, FR-149 y US-261).
- Q26 de `db/plataforma/neon/controles_neon.sql` admite la foto de una sola sección y sigue señalando la declaración sin foto y el texto con un código o un correo.

### Agregado

- `db/datos/instrumento_plan_ambiental_2026_2.sql` pone la evaluación del sílabo como instrumento del plan de 2026-2 de Ambiental, y Proyecto en 450002 (spec 013, FR-013).
- `db/datos/plan_ambiental_2026_2.sql` y `db/datos/instrumento_plan_ambiental_2026_2.sql` aceptan `-v con_cargas`, la lista de cursos cuyas filas del plan con cargas pueden cambiar. Sin ese permiso siguen negándose a cambiar un plan con cargas, y bloquean las filas del plan antes de mirar sus cargas (spec 013, FR-014).
- `db/datos/aprobar_reglas_ambiental.sql` aprueba el conjunto de reglas de Ambiental por la Dirección de la carrera con fecha 2026-12-14 y antes define CORTE_ROJO en 0,601, así que 60,0 % queda en rojo y desde 60,1 % en ámbar. Las cargas que apuntan a ese conjunto dejan de ser provisionales sin volver a subirse, y CONVERSION_NIVEL_0_1 sigue pendiente (spec 023, US-310, PR #151). Esta línea se agregó con la 0.15.0: el guion entró en la 0.14.0 sin su línea.

## [0.13.1] - 2026-12-11

### Agregado

- El R-17 lleva el recuadro «Código / Fecha / Versión» del formato, con «Código: SIG-01-3-FI-R-17», «Fecha: 11/12/2026» y «Versión: N° 3», de H1 a I4 de la hoja «Cursos de Carrera», en el R-17 de la ruta 7 y en cada R-17 del .zip de la ruta 19 (spec 022, US-301, BR-R17-17 y J-185). El libro se arma en memoria y se escribe solo si el recuadro entra bien.

### Cambiado

- El recuadro del R-18 dice «Fecha: 11/12/2026» y «Versión: N° 3», la versión del formato en el sistema nuevo que fija Jefferson, y deja de copiar la errata «Fecha: 10/062025» de la plantilla manual (US-273, BR-R18-28, J-185 cierra D-114). La fecha propia del reporte sigue en D14.

## [0.13.0] - 2026-12-11

### Agregado

- Con TRATO_SIN_EVIDENCIA DEFINIDO en NO_SE_ADMITE en el conjunto de reglas de la carga, una celda de PI vacía rechaza la fila completa del estudiante con el motivo NIVEL_VACIO, y las demás filas válidas de la sección se cargan. Si ninguna fila se acepta, la carga queda rechazada, como con los otros motivos de fila. El rechazo dice «Fila {fila}, PI {pi}, celda sin nivel. La fila completa queda fuera{tambien}.», sin el código del estudiante ni el valor leído, y `alumnos_rechazados_por_nota` de la ruta 13 cuenta también esas filas. Con PENDIENTE, CUENTA_COMO_NO_LOGRADO o SE_EXCLUYE_DEL_DENOMINADOR, la celda vacía se sigue guardando como SIN_EVIDENCIA (spec 023, US-289 a US-299, AD-361).
- `db/migration/V1_20__notas_completas.sql` suma NIVEL_VACIO a `ck_rechazo_fila_motivo` y NO_SE_ADMITE a `ck_parametro_valor_trato`, sin tocar datos, y `R__vista_r17_por_pi.sql` toma con NO_SE_ADMITE el porcentaje sobre el total de alumnos (AD-365 y AD-368).
- `db/datos/regla_3_notas_completas.sql` pasa TRATO_SIN_EVIDENCIA de PENDIENTE a DEFINIDO con NO_SE_ADMITE en el R-2026-BORRADOR de AMB y en el de IND. Corre en seco salvo con `-v aplicar=1`, y en la rama principal pide `-v principal=1` y la huella de la corrida en seco. Los conjuntos siguen en BORRADOR, así que el R-17 sigue PROVISIONAL, y TRATO_SIN_EVIDENCIA sale de los parámetros pendientes (FR-201, FR-203 y FR-204).

### Cambiado

- La línea de «Antes de subir» que copian `specs/020-textos-sin-ia/textos.md` y los `.feature` `antes_de_subir.feature` de la spec 007 y `nivel_en_p3_y_constancia.feature` de la spec 020 pasa a «Cada estudiante lleva un nivel de 1 a 4 en cada PI. No escriba 0. Una celda vacía, un 0 o un nivel fuera de 1 a 4 puede dejar fuera la fila completa de ese estudiante.», con un cambio fechado que conserva el texto anterior (FR-197).

## [0.12.0] - 2026-12-11

### Agregado

- El R-18 oficial por curso con la plantilla de la carrera (spec 022, US-260 a US-278). La ruta 22 entrega el libro con las hojas «I_y_II», «III_y_IV», «Resumen por categorías» y «Constancia», hasta seis PI y 44 secciones, la forma «Código: SIG-01-3-FI-R-18», y la franja y el nombre PROVISIONAL cuando las reglas de la carrera no están aprobadas.
- El análisis del curso de la coordinación (V1_19). La ruta 29 dice si el curso está listo para el R-18 y trae lo que declaró cada sección, la ruta 30 guarda el borrador con versión y la ruta 31 declara el análisis de solo INSERT con la foto del curso. Un curso de una sección toma la declaración vigente de su R-17.
- La coordinación clasifica la causa y la acción de cada PI con las cuatro categorías que usa el profesor (V1_19_1, enmienda del 2026-12-11 de J-173). En un curso de varias secciones, «Resumen por categorías» suma dos filas «Curso» por PI después de las secciones, fuera del conteo.

### Cambiado

- La ruta 22 deja el R-18 propuesto de la spec 016 y entrega solo el R-18 oficial, cuando el curso está listo y su análisis declarado y vigente.
- `crear_rol_app.sql` da a `abet_app` lo justo para escribir el análisis del curso sin DELETE, con INSERT y UPDATE por columna en las listas de categorías del borrador, y la consulta de control Q26 lo vigila.

## [0.11.1] - 2026-12-11

### Agregado

- La ruta 13, `GET /api/cargas/{carga_id}/indicadores`, suma `descripcion_pi` a cada indicador, el texto del PI en el catálogo de su carrera (`abet.pi.descripcion`), para que «Análisis por indicador» de P4 recuerde qué mide cada PI (spec 021, US-240, BR-MEJORA-26). La ruta 12 no cambia y la base no se migra.

## [0.11.0] - 2026-12-10

### Agregado

- La ruta 28, `GET /api/tablero`, suma `nombre` y `so` (los SO de `abet.competencia_so`, ascendentes) a cada competencia de una fila y `so_descripcion` a cada fila, para la leyenda de competencias de P8 (spec 011, US-235, BR-RESULTADOS-22).

### Cambiado

- La spec 011 suma la leyenda de competencias de P8 fuera del lienzo, que sigue idéntico al .pbix. Las claves nuevas no cambian ninguna cifra.

## [0.10.0] - 2026-12-10

### Cambiado

- Los textos del R-17, del R-18 propuesto, del hallazgo de la ruta 13 y de los mensajes 409 y 410 que llegan a la pantalla se reescriben sin señales de redacción generada (spec 020, US-220 a US-233). La franja del R-17 ya no lleva el código del conjunto de reglas ni la orden de no usar, los encabezados P y Q de su tabla de frecuencias pasan a «Alumnos que obtuvieron el nivel esperado o más, de los calificados» y «% sobre el total de alumnos» y se ajustan en varias líneas, y la hoja Constancia del R-18 escribe «Sin carga publicada.» y «Declaración pendiente.» en lugar de las claves internas. Las cifras de los dos libros no cambian.
- Las specs vivas `r17`, `r18`, `resultados`, `mejora` y `carga-export`, los 24 `.feature` cerrados que citaban un texto que cambia, la spec 015, US-41 de la spec 004 y `plantillas/README.md` llevan el cambio fechado del 2026-12-10, y `tests/test_frases_retiradas.py` impide que una frase retirada vuelva al código o a esos documentos (AD-304).

## [0.9.0] - 2026-12-10

### Agregado

- Spec 019 «precarga visual» (US-190 a US-196), que acompaña la 0.9.0 del Front. El Front pide a la vez la sesión, los periodos y los datos de la pantalla, recuerda en la memoria de la pestaña lo que ya mostraron P2, P5, P6 y P7 y espera con un esqueleto con la forma de sus tarjetas. No cambian las rutas ni la base.

### Cambiado

- Enmiendas fechadas de las specs 007 y 008, de `periodo.spec.md` y del índice de specs por la 019.

## [0.8.0] - 2026-12-09

### Agregado

- Spec 011, enmienda del 2026-12-09 (US-180 a US-189). La ruta 28 `GET /api/tablero?carrera=` da a la coordinación una fila por carga publicada y PI de su alcance, en todos sus periodos visibles, con la competencia y el estadío de la carrera y los nombres de los profesores de cada sección, para que P8, P9 y P10 copien las tres páginas del tablero de Power BI y sumen en el navegador (BR-RESULTADOS-16 a BR-RESULTADOS-18, AD-240 a AD-252). Responde 401 sin sesión, 403 al profesor y 422 a una carrera mal formada, lee todo en una transacción READ ONLY con REPEATABLE READ, lleva `Cache-Control: no-store` y deja una línea WARNING `evento=consulta_tablero` sin nombres ni correos. No hace falta migrar la base.
- `db/herramientas/sembrar_demostracion.py` (T024 y T025 de la spec 011) respalda, toma la huella, comprueba una sola vez el rango de códigos de todos los manifiestos y siembra y ensaya la demostración por periodo y asignatura, con `--rama demo|develop|principal` y `--confirmo-principal` sin abreviaturas. Se detiene antes de escribir ante una base sin la marca `abet.entorno`, salvo en el clúster desechable de `scripts/api_local.sh`, y una carga de la demostración que no quedó publicada detiene la siembra. `scripts/api_local.sh` carga la demostración antes del ensayo de 5643 en 2026-1 y ya no usa `db/pruebas/datos_sinteticos.sql`.
- Dos semillas inventadas, la del historial de 5643 en 2025-1 y 2025-2 y la de competencias de Ambiental en 2024-2, en seco salvo con `-v aplicar=1` (T020, T021 y T023), y siete maestras inventadas con su oráculo (T022).

### Cambiado

- El ensayo de capacitación acepta manifiestos de uno o varios PI y concilia cada PI por separado, con `SIN_EVIDENCIA` fuera del denominador de calificados, y el generador de exports acepta varios PI en un solo export por sección y conserva el manifiesto de un PI. La guarda de la semilla de Química de la spec 008 acepta los alcances históricos de 5643 y sigue rechazando los de otro curso.
- La spec 011 y las specs vivas de resultados recogen la enmienda del 2026-12-09, con P8, P9 y P10 idénticas al tablero, la excepción de D-57 y BR-RESULTADOS-10 para los nombres de los profesores en las tres pantallas y las rutas 23 a 25 retiradas antes de publicarse. La spec 009 retira los escenarios de la P8 anterior, con su barra de dos tramos y sin profesores, y la spec 014 admite el borde izquierdo de 3 px en tinta de la tabla del tablero, que marca sin depender del color las celdas debajo de la meta y del tramo bajo.
- `scripts/matriz_cumplimiento.py` cuenta como pendiente una prueba del Front dentro de un `describe.skip`, `describe.todo` o `describe.fixme` y en `it.skip.each` o `test.skip.each`, y no cuenta la que está comentada (hallazgo de la spec 011). `specs/008-ciclo-quimica-industrial/cumplimiento.md` queda regenerado con el Front de la rama.

## [0.7.0] - 2026-12-09

### Agregado

- Licencia MIT en `LICENSE`. El código del repositorio, que ya era público, puede reutilizarse con esa licencia.
- Spec 018, activación de la cuenta por enlace personal de un solo uso (US-157 a US-174). V1_18 crea `acceso.enlace_activacion`, que guarda solo el SHA-256 del token y admite un enlace pendiente por cuenta, y las funciones `acceso.consultar_enlace(text)` y `acceso.activar_cuenta(text, text)`, `SECURITY DEFINER` con `search_path` fijo, que calculan el hash adentro y bloquean la fila con `FOR UPDATE` (BR-ACCESO-21, BR-ACCESO-24 y BR-ACCESO-25). Las rutas públicas 26 (`POST /api/activacion/consulta`) y 27 (`POST /api/activacion`) responden un 410 único `ENLACE_NO_SIRVE` para el enlace vencido, usado, anulado o desconocido, llevan `Cache-Control: no-store` y, al activar, cierran la sesión anterior y abren una nueva con sus dos cookies (BR-ACCESO-22 y BR-ACCESO-23).
- `db/herramientas/generar_enlaces.py` genera en la Mac los enlaces, manda a la base solo los correos y los hashes, anula el pendiente anterior en la misma transacción y deja fuera de git un mensaje por profesor y `resumen.csv`, sin enviar correos. Una cuenta con contraseña recibe un enlace solo con `--incluir-con-clave`, y esa comprobación va después de anular los pendientes, para que una activación que termina mientras corre la herramienta también la detenga (BR-ACCESO-26).
- Consultas de control Q24 y Q25 en `db/pruebas/pruebas.sql` y en `db/plataforma/neon/controles_neon.sql` (US-172). Q24 lista el enlace pendiente y vigente de una cuenta dada de baja y el enlace usado de una cuenta sin credencial, y Q25, informativa, cuenta las contraseñas de personas reales que ningún enlace reemplazó. Las dos se omiten en una base anterior a V1_18.

### Cambiado

- `asignar_claves.py` y `asignar_claves.sql` quedan solo para las cuentas de prueba de `example.invalid` (`CLAVES_DOMINIO`) y pierden `--produccion` (US-171).
- `crear_rol_app.sql` concede a `abet_app` solo el EXECUTE de las dos funciones nuevas, sin acceso a la tabla de enlaces, y `crear_roles_lectura.sql` exige que ningún rol de lectura ejecute una función `SECURITY DEFINER`. En una base con V1_18, `controles_neon.sql` termina con «RESULTADO: Q01 a Q14 y Q16 a Q24 devuelven 0 filas.».

### Corregido

- El R-17 muestra entera la descripción del instrumento de cada PI. La plantilla solo ajusta el texto en G17, así que desde el segundo PI la descripción salía en una sola línea, cortada en G:I. Cada celda G del bloque I toma ahora la letra de G17 (Calibri 9, en negrita y del mismo azul que el resto del bloque) y su alineación, y su fila crece si la descripción del PI o la del instrumento no cabe en el alto de la plantilla, sin pasar de 409 puntos (BR-R17-11, cambio del 2026-12-09).

## [0.6.0] - 2026-12-09

### Agregado

- Spec 017, historias P2 del Back (US-151 a US-155). El R-18 propuesto de la ruta 22 pasa a seis hojas. «Acciones de mejora» suma al final «Categorías de la causa» y «Categorías de la acción», con los nombres del catálogo unidos por «; » y «Sin clasificar» en una declaración sin categorías (BR-R18-08). La hoja nueva «Síntesis por PI», entre «Acciones de mejora» y «Constancia», abre con los totales del curso y sigue con un bloque por PI del plan, con el instrumento, el porcentaje que cumple y la meta de la ruta 20, el «Plan de acción» (`R18_LOGRADO` o `R18_NO_LOGRADO`), qué cuadros llenar, la cobertura de secciones, el conteo por categoría de las causas y de las acciones, los textos declarados una fila por texto y los cuadros A y B vacíos, sin nombres de profesores ni códigos de estudiante (BR-R18-09 a BR-R18-15). La hoja sigue el libro de ejemplo de T016 y se imprime en horizontal, ajustada a una página de ancho.
- Consulta de control Q23 (US-155 y BR-MEJORA-25) en `db/pruebas/pruebas.sql` y en `db/plataforma/neon/controles_neon.sql`, con una guardia que la omite en una base anterior a V1_17. Lista las filas del borrador y de la declaración cuyas listas de categorías no son canónicas y las declaraciones con una sola lista llena, sin la causa ni la acción.

### Cambiado

- En una base con V1_17, `controles_neon.sql` termina con «RESULTADO: Q01 a Q14 y Q16 a Q23 devuelven 0 filas.», y en una de V1_15 o V1_16 sigue con «Q16 a Q21». `db/pruebas/correr_pruebas.sh`, `scripts/demo_corte1.sh` y las pruebas que leen esa línea quedan al día.
- La spec 016 queda enmendada con fecha a seis hojas (FR-003, FR-008, US-129 y D-72) y sus `.feature` del R-18 nombran la hoja nueva (T012 de la spec 017).

## [0.5.0] - 2026-12-08

### Agregado

- Spec 017, historias P1 del Back (US-143 a US-147). La migración V1_17 agrega `categorias_causa` y `categorias_accion` al borrador y a la declaración por PI, con la función `abet.categorias_canonicas` y tres CHECK, y `crear_rol_app.sql` da a `abet_app` el permiso por columna del borrador y el EXECUTE de la función. `abet_carga/categorias.py` fija el catálogo de cuatro categorías con su ayuda, y la ruta 14 lo entrega en `categorias` con las dos listas de cada indicador. La ruta 15 guarda las listas con el texto y rechaza con 422 una categoría ajena o repetida, sin repetir el valor recibido. La ruta 16 copia las listas a la declaración y, con la variable `EXIGIR_CLASIFICACION` en 1 (por omisión 0), responde 422 si un PI queda sin clasificar. La carga que reemplaza hereda las categorías junto con el texto que las respalda. El R-17 sale igual celda por celda con y sin categorías.

## [0.4.5] - 2026-12-08

### Corregido

- El R-17 con seis PI admite unos 561 caracteres por campo y la pantalla prometía 800. La ruta 14 suma el entero `tope_por_campo`, calculado con `r17.componer_recuadros()` y `cabe_en_el_r17()` (561 con seis PI con calificaciones, 748 con cinco y 800 con cuatro o menos, y un escalón menos cuando un PI sin calificaciones ocupa su línea), y el 422 NO_CABE de la ruta 16 nombra el tope y el número de indicadores (BR-MEJORA-08 y BR-MEJORA-09, cambio del 2026-12-08).
- Un PI sin ninguna calificación deja vacías «Logran / calificados» y «% sobre el total» en la tabla de frecuencias del R-17, en lugar de «0 de 0» y 0,0 % (BR-R17-03, cambio del 2026-12-08).

## [0.4.4] - 2026-12-07

### Corregido

- `specs/008-ciclo-quimica-industrial/cumplimiento.md` queda al día con los escenarios y las pruebas nuevas de BR-ACCESO-11 y BR-CARGA-13, que su comprobación contra el Front real había marcado como atrasado, y `specs/016-r18-y-doble-rol/audit.md` cierra la spec 016 con sus 69 escenarios y 80 casos (T060).
- El mensaje de COLUMNA_CODIGO_AUSENTE pasa a «El archivo no tiene la columna Username ni Student ID (Nombre de usuario ni ID de estudiante si Blackboard está en español).», y las specs de la 016, del R-17, de la carga y del acceso quedan al día con el código.
- El lector de exports reconoce los encabezados de Blackboard Ultra con el idioma del usuario en español: «Nombre de usuario» vale lo mismo que Username, «ID de estudiante» lo mismo que Student ID, con la misma precedencia, y el puntaje se reconoce también como «[Puntos totales: 4 Puntuación]», con la coma o el punto decimal (BR-CARGA-07, BR-CARGA-14 y BR-CARGA-15, cambio del 2026-12-07). Antes, una prueba en el Blackboard Ultra de staging mostró que ese export se rechazaba entero con COLUMNA_CODIGO_AUSENTE. Suma el export inventado `gc_SINTETICO_20262_450004_410_fullgc_2026-12-07-10-15-00_es.csv`.

### Cambiado

- El R-17 admite hasta seis PI (BR-R17-08, cambio del 2026-12-07): `r17.TOPE_DE_PI` pasa de 5 a 6, y `SUPERA_PLANTILLA` y el 422 quedan solo para más de seis. D-66 la resolvió Stefanny el 2026-12-07: cada curso de Ambiental mide todos los PI de cada SO, así que 450002 queda con 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3. `db/datos/plan_ambiental_2026_2.sql` declara 18 pares (450001: 2.1, 2.2, 7.1 y 7.2; 450002: 4.1 a 5.3; 450003: 1.1 a 1.3; 450004: 6.1 y 6.2; 450046: 1.1 a 1.3) y registra 15 filas nuevas. El R-18 ya trae seis PI sin cambios de código, y una prueba lo comprueba.

- Revisión de la spec 016. La etapa SIN_PROFESOR de la ruta 17 y las consultas `cursos_listos_prueba.sql`, `secciones_sin_docente.sql` y `profesores_sin_nombre.sql` cuentan como docente a la cuenta COORDINADOR activa con la sección dentro de su alcance, así que la sección que dicta el Director da SIN_CARGA y CON_RECHAZO después de un rechazo, y la fila fuera de su alcance sigue sin contar (BR-AVANCE-03, BR-ACCESO-17). El aviso COORDINADOR de la programación dice «no podrá subir ni declarar» a una cuenta dada de baja. BR-R18-03 y la tabla de la spec 016 dicen lo que hace el código.

### Agregado

- Spec 016, parte de la base (T021 a T027). `registrar_coordinacion.py --carrera` registra la coordinación de una carrera, `plan_ambiental_2026_2.sql` admite la marca production con `-v principal=1` y la huella de la corrida en seco, `asignar_claves.py --produccion` guarda la clave de una cuenta real ya autorizada sin archivo de claves, y la herramienta nueva `baja_coordinacion_de_prueba.py` da de baja coordinacion@example.invalid en seco por omisión, con otra coordinación de AMB exigida y las sesiones cerradas. Q20 lista la fila de `acceso.docente_seccion` fuera del alcance de la cuenta, nace Q22 con la marca production, la programación completa el nombre nulo de la cuenta COORDINADOR que dicta y su aviso dice si podrá subir y declarar según su alcance.
- Spec 016, parte del Back que sirve la API (T020 y T030 a T038). Ruta 22 `GET /api/resumen-curso/r18.xlsx` con el libro del R-18 propuesto de un curso (hojas «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora» y «Constancia», con la marca de propuesta, 409 si el curso es de varias carreras o sin R-18 listo, y la línea `descarga_r18`). La cuenta COORDINADOR sube y declara en la sección que dicta dentro de su alcance (J-51 ligera, `docente_alcanza` en `app/permisos.py`), la ruta 4 trae `puede_subir` por sección, el R-17 de esa sección lleva su nombre en D10 y `cifras_del_curso()` sirve a la ruta 20 sin cambiar sus claves. Nace el escritor de celdas común `abet_carga/celdas.py` y el export inventado de 450004 sección 410.
- Fase 1 de contrato de la spec 016 (T011 a T013). Nace la spec viva `specs/features/r18/r18.spec.md` con BR-R18-01 a BR-R18-07, `acceso.spec.md` suma BR-ACCESO-17 a BR-ACCESO-20 con los cambios fechados de BR-ACCESO-08, 11, 13 y 16, y `r17`, `mejora`, `resultados` y `periodo` suman el cambio fechado de BR-R17-14, BR-MEJORA-05, BR-RESULTADOS-12 y BR-PERIODO-08. Sin cambios de código.

## [0.4.3] - 2026-12-07

### Agregado

- Cookie compañera `abet_hay_sesion` (valor «1», sin HttpOnly, sin token ni datos personales) para que el Front sepa al abrir la página si hay sesión sin pedir nada a la API. El ingreso la fija junto a `abet_sesion`, el cierre la borra y el 401 de `GET /api/sesion` también (BR-ACCESO-03 y BR-ACCESO-06). Sin migraciones.
- Spec 011 «Histórico del curso y competencias por estadío» (EP-11, US-100 a US-108), aprobada el 2026-12-07 por la fusión del PR #64, con P9, P10, las rutas 23 a 25 (antes 22 a 24) y la demostración con datos inventados, en cinco `.feature` con 84 escenarios.
- Spec 016 «R-18 propuesto por curso y la coordinación que dicta, con las cuentas reales de Ambiental» (EP-16, US-129 a US-142), aprobada el 2026-12-07 por la fusión del PR #82, en siete `.feature` con 66 escenarios y 77 casos. Propone la ruta 22 `GET /api/resumen-curso/r18.xlsx` con un libro de cinco hojas marcado como propuesta y su botón en P8, la J-51 ligera para que una cuenta COORDINADOR suba y declare en la sección que dicta dentro de su alcance, su nombre en D10 del R-17, el campo `puede_subir` de la ruta 4, Q20 con la condición de fuera de alcance, `registrar_coordinacion.py --carrera`, el plan de Ambiental y las claves de las cuentas reales en la rama principal con un pedido explícito, la baja de coordinacion@example.invalid con el control Q22 y un humo de solo lectura con la cuenta del Director, sin migraciones. Registra los `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`.

## [0.4.2] - 2026-12-07

### Corregido

- Un export con todos los niveles inválidos (sobre 100, «3,5» o «Needs Grading») y un estudiante sin nota queda RECHAZADA con sus rechazos por fila NIVEL_FUERA_DE_ESCALA o NIVEL_NO_NUMERICO y sus avisos, en lugar de SIN_CALIFICACIONES con «El archivo no trae ningún nivel…» (BR-CARGA-16). SIN_CALIFICACIONES queda para las cargas sin ningún nivel en el archivo, y `Validacion.publicable` exige un nivel entre las filas aceptadas, así que la carga sigue sin publicarse (D-31). El mensaje es el de la carga sin filas aceptadas. Sin migraciones. Con pruebas en `tests/test_validacion.py` y `tests/test_carga.py` y el escenario 4 de US-36 en `exports_blackboard.feature`.
- El aviso PUNTAJE_MAXIMO_DISTINTO de un PI («La columna declara 100 puntos y sus notas están entre 1 y 4. Se cargó igual.») solo se guarda y se muestra si es verdad: su PI no tiene rechazos NIVEL_FUERA_DE_ESCALA ni NIVEL_NO_NUMERICO y la carga es publicable. Antes, una carga RECHAZADA con notas de 75 a 90 sobre 100 lo traía por cada PI, y era falso dos veces (`abet_carga/validacion.py`, BR-CARGA-14). Las cargas ya guardadas no cambian. Decidido sin Jefferson, revisable.
- Con 1 o 2 PI el R-17 ya no oculta las filas 25 y 26 del bloque II, que llevan «Número de alumnos que obtuvieron 3 y 4» (M25) y «Porcentaje de cumplimiento del PI» (M26), y solo oculta las filas de PI sin uso del bloque I (BR-R17-02). Las filas vacías de PI del bloque II vuelven a verse. Con una prueba sin base para 1, 2 y 3 PI y con 40 y 300 mediciones en `tests/test_r17.py`.
- El R-17 cambia por U+FFFD todo lo que XML 1.0 no admite, no solo los caracteres de control: U+FFFE, U+FFFF y los sustitutos sueltos (BR-R17-04). Un U+FFFF pegado en la causa o la acción dejaba el .xlsx de la ruta 7 y el del .zip de la ruta 19 sin abrir. Las tildes, la «ñ» y los emojis no cambian. Con una prueba en `tests/test_r17.py`.
- Dos escrituras simultáneas del análisis de mejora con la misma versión responden 200 a una y 409 a la otra, en lugar de un 500 para la segunda (BR-MEJORA-06). `_guardar` (PUT del borrador) y `_declarar` (POST de la declaración) corren en REPEATABLE READ y la segunda recibía `SerializationFailure` (40001); `_una_vez_mas()` repite una vez la transacción completa y, si vuelve a fallar, el error sube, con el mismo criterio de BR-CARGA-03. El aislamiento no cambia. Con tres pruebas deterministas en `tests/test_api_mejora.py` (PUT y PUT con las versiones 1 y 0, y PUT y declaración con la misma versión).

### Agregado

- Escenario `@delegado_a_vitest` «P4 avisa que hay cambios sin declarar» en US-47 de la spec 005, con el aviso «Tiene cambios sin declarar. El R-17 sale con la declaración anterior hasta que pulse Guardar declaración.» mientras haya cambios guardados después de la declaración (D-37). Solo spec en el Back; lo construye el Front.

## [0.4.1] - 2026-12-06

### Cambiado

- El R-17 amplía la tabla de estudiantes (`Tabla26`) hacia abajo cuando la carga trae más de 142 mediciones, en lugar de responder 422 con `SUPERA_PLANTILLA` (BR-R17-08, propuesta del 2026-12-06, para la sección 410 de Ambiental, que con cinco PI solo cabía hasta 28 estudiantes). `r17.ampliar_tabla()` agrega una fila por medición con el estilo y el alto de la última fila de la plantilla y extiende `Tabla26.ref` y su filtro; con 142 mediciones o menos el libro queda igual. `SUPERA_PLANTILLA` queda solo para una carga de más de cinco PI. `r17.disponibilidad()` ya no cuenta mediciones, la consulta de la tabla ya no corta en 143 filas y `TOPE_DE_MEDICIONES` pasa a `MEDICIONES_DE_LA_PLANTILLA`, así que la ruta 7, el campo `r17` de la ruta 17 y el .zip de la ruta 19 coinciden. La plantilla de `plantillas/` no cambia. Ninguna otra pieza de la hoja apunta a la tabla, y `tests/test_plantilla_r17.py` lo comprueba. Con spec viva (`r17_tabla_ampliada.feature`, BR-R17-08 y `plantillas/README.md`) y pruebas de 143, 200 y 300 mediciones, 142 sin cambio y seis PI en 422.
- La spec 007 dice las seis líneas de «Antes de subir» que P3 muestra desde la spec 013 del Front, y la matriz de cumplimiento enlaza la prueba por su título nuevo.

### Agregado

- Construcción de la spec 013. `db/datos/retirar_demo_2026_2.sql` retira la demo de 2026-2 solo con la marca preview, `db/datos/plan_ambiental_2026_2.sql` registra el plan de la prueba con descripciones desde un CSV fuera de git, `db/plataforma/neon/cursos_listos_prueba.sql` dice qué curso está listo y `db/herramientas/asignar_claves.py` asigna contraseñas a correos reales solo en develop, con BR-PERIODO-07, BR-PERIODO-08 y BR-ACCESO-16.
- Spec 013 «Prueba real de Ambiental 2026-2 en develop de Neon» (EP-13, US-113 a US-118), en borrador, en seis `.feature` con 23 escenarios. Propone el retiro de la demo de 450002, el plan de los cursos de la prueba, la siembra ordenada con controles, las contraseñas de correos reales con la marca preview, la consulta de cursos listos y la guía del profesor.

## [0.4.0] - 2026-12-06

### Agregado

- Construcción de la spec 015 en el Back (US-124 y US-126, T020 a T050). Cada indicador de las rutas 12 y 13 suma `alumnos_para_la_meta`, `faltan_para_la_meta` y `pasa_la_meta_por`, calculadas con el Decimal de la vista y el redondeo de `ROUND(numeric, 1)` y nulas si y solo si `en_meta` lo es (BR-RESULTADOS-20), y la cabecera de la ruta 13 suma `alumnos_rechazados_por_nota` y `filas_rechazadas_por_codigo`, contadas por fila distinta en la misma instantánea (BR-MEJORA-15). Sin migraciones. `specs/015-alumnos-para-la-meta/audit.md` cruza los 41 escenarios con su prueba y su resultado, y el R-17 de la 412 y de la 410 sale igual que en `develop` celda por celda.
- Spec 015 «Cuántos alumnos le faltaron a la sección para la meta» (EP-15, US-124 a US-128), aprobada por Jefferson en el chat el 2026-12-05 («Apruebo la spec 015»), en cuatro `.feature` con 41 escenarios. Propone tres cifras enteras por PI en las rutas 12 y 13 (`alumnos_para_la_meta`, `faltan_para_la_meta` y `pasa_la_meta_por`) con la regla del R-17, dos conteos de filas rechazadas en la cabecera de la ruta 13, la respuesta de la meta al comienzo de P4 con una tarjeta por PI, el aviso de los alumnos rechazados por la nota, la misma frase en P6 y un cuadrito por alumno, sin migraciones ni rutas nuevas.
- Auditoría de la spec 012 (T071). `specs/012-zip-r17-coordinacion/audit.md` cruza las 4 historias y los 29 escenarios (39 casos) con su prueba y su resultado del 2026-12-04, con 0 huecos, y BR-R17-15, BR-R17-16 y BR-AVANCE-06 reciben su Verification. `cumplimiento.md` de la spec 008 suma esas tres reglas, que faltaban desde la construcción del 2026-12-02.
- Construcción de la spec 012 en el Back (T010 y T020 a T024). `r17.disponibilidad()` dice si el R-17 de una carga sale y por qué (BR-R17-16), sin cambiar los mensajes ni los códigos de la ruta 7; la ruta 17 suma el campo `r17` con `listo` y `motivo` (BR-AVANCE-06); `abet_carga/r17_zip.py` arma las entradas del .zip con el periodo, el curso y la sección, y la ruta 19 `GET /api/resumen-curso/r17.zip` entrega a la coordinación los R-17 listos del curso en una transacción de solo lectura, con un 409 único sin secciones, un 413 sobre el tope y una línea de registro sin datos de personas (BR-R17-15). `scripts/preflight.sh` rechaza un .zip con un .xlsx dentro de `tests/datos_inventados/`, y `scripts/api_local.sh --quimica` siembra la 701 a la 704 inventadas de 5643 para el humo de P7. Sin migraciones ni cambios en Neon; no se fusiona a `develop` antes del 12-12-2026 (J-56).
- Cierre de D-56 de la spec 009. Las medidas DAX del tablero «Resumen Curso», leídas del `.pbix` sin sus filas, cuentan como el valor provisional, y la spec anota los dos casos en que el tablero puede diferir de P8, la calificación vacía y la sección agrupada solo por número.
- Spec 012 «Descarga de los R-17 del curso en un .zip para la coordinación» (EP-12, US-109 a US-112) en borrador, que espera la aprobación de Jefferson, con la ruta 19 que reservó J-55, el campo `r17` de la ruta 17 y el botón de P7, en cuatro `.feature` con 28 escenarios y 39 casos.
- Spec 010 «Nombre del profesor en la base y en el R-17» (EP-10, US-95 a US-99), aprobada por Jefferson en el chat el 2026-11-24, en cuatro `.feature` con 30 escenarios y 42 casos. `V1_16__nombre_del_usuario.sql` agrega `acceso.usuario_autorizado.nombre` con `ck_usuario_autorizado_nombre`, Q15 y los permisos de `abet_app` y de los roles de lectura la vigilan, `cargar_programacion.py` y `.sql` leen la columna opcional `nombre`, `abet_carga/r17.py` escribe en D10 los profesores asignados a la sección en orden alfabético y separados por coma con la fila 10 ajustada a su cabida, `db/plataforma/neon/profesores_sin_nombre.sql` cuenta las secciones publicadas con un profesor sin nombre, y el nombre sale solo en D10. Las semillas traen solo nombres inventados. `V1_16` no está aplicada en ninguna rama de Neon.
- Cierre de la spec 010 en el Back (T050 y T060). `specs/010-nombre-del-profesor/audit.md` cruza las 5 historias y los 30 escenarios con su prueba y su resultado del 2026-11-25, con 0 huecos. La suite completa da 2772 passed y 15 skipped, `correr_pruebas.sh` da «RESULTADO: todo pasó», `preflight.sh` pasa sin fallas y la matriz con `--comprobar` da 0 huecos. Las specs vivas `acceso` y `r17` suman su línea Verification del 2026-11-25.
- Spec 008 «Ciclo de punta a punta de Química General en Ingeniería Industrial» (EP-08, US-67 a US-90), aprobada por Jefferson en el chat el 2026-11-23 («Sí, apruébala»), con catálogo IND-2026, coordinación por curso, periodo elegido, exports desde la tabla maestra, conciliación con los R-17 de los profesores, rediseño visual y guía de la capacitación, en doce `.feature` con 202 escenarios y 257 casos.
- Fase 1 de contrato de la spec 008 en el Back (T010, T012 y T013). Reglas BR-PERIODO-05 y 06, BR-ACCESO-12 a 14 y BR-R17-13, cambios fechados en BR-PERIODO-02, BR-ACCESO-07, BR-ACCESO-08 y BR-CARGA-20, la spec viva `avance` con BR-AVANCE-01 a 05, el paso de V1_12 a V1_15 de la spec 005 y el texto nuevo de la carga sin filas aceptadas de la spec 007. Las pruebas leen los doce `.feature` de la spec 008 con 202 escenarios, 257 casos, 41 a Vitest y 14 a Playwright, y `conftest.py` admite V1_12 a V1_15, tablas de `acceso`, rangos de consultas de control y la base desechable de la spec 008. Entra `db/referencia/industrial_2026.json`, solo curricular, y la cifra de US-67 pasa a 38 asignaturas nuevas y 15 reutilizadas.
- Base de la spec 008 (T020 a T025 y T027). V1_12 carga el catálogo IND-2026 de Ingeniería Industrial desde `db/herramientas/generar_v1_12.py`, V1_13 el conjunto R-2026-BORRADOR de Industrial y V1_14 la tabla `acceso.coordinacion_alcance`, que `abet_app` solo lee. Entran los guiones `alcance_coordinacion_ambiental.sql`, `plan_quimica_2026_1.sql` y `quimica_2026_1_inventado.sql`, la consulta de solo lectura `huella_ambiental.sql`, las consultas de control Q18 a Q21 y `db/herramientas/sembrar_quimica.py`, que siembra Química en el orden de FR-020 en seco por omisión. `controles_neon.sql` termina ahora con «RESULTADO: Q01 a Q14 y Q18 a Q21 devuelven 0 filas.».
- Corrección de la revisión del Back de la spec 008. El callback afterMigrate de Flyway da al rol de la API el SELECT de `acceso.coordinacion_alcance`, que `abet_app` necesita antes del despliegue porque nace antes de V1_14. `db/herramientas/sembrar_quimica.py` anuncia en seco los pasos que esperan V1_12 a V1_14, recibe `--huella-antes` en el tramo que sigue al despliegue y termina con 2 si la huella de Ambiental de antes falta, y cuatro escenarios más de US-86 corren en el clúster desechable.
- Back I de la spec 008 (T030 a T033). La coordinación ve solo las secciones de las filas de `acceso.coordinacion_alcance`, por carrera o por asignatura en un periodo, `GET /api/sesion` suma el campo aditivo `alcance` (SECCIONES, CARRERA o CURSO), la ruta 18 `GET /api/periodos` da los periodos con secciones al alcance de cada cuenta, la ruta 8 acepta `periodo`, la API no arranca si una carrera con plan no tiene el conjunto de `CONJUNTO_REGLAS` y `db/herramientas/registrar_coordinacion.py` registra la coordinación de un curso en seco por omisión.
- Back II de la spec 008 (T034 a T036). `scripts/generar_exports_desde_maestra.py` arma desde la tabla maestra un export con el formato de Blackboard por sección, solo con el código y la columna del PI, con `manifiesto.json`, archivos de ejercicio con `--ejercicio` y la comprobación de las tarjetas con `--tarjetas`. B6 del R-17 dice la carrera de la carga, así que el de Química General dice «Carrera de Ingeniería Industrial». Los escenarios de la carga de 5643 y de los errores de la sala pasan con `abet_carga/` sin cambios.
- Conciliador de la tabla maestra de la spec 008 (T037, US-83). `db/herramientas/conciliar_tabla_maestra.py` compara con la tabla maestra, por sección, los códigos y niveles que mide el sistema, el conteo por nivel, el logro como cociente y con un decimal y, con `--r17`, las celdas M24 a M26, E24 y la tabla de estudiantes de cada R-17. Lee la base en una transacción READ ONLY, se niega a leer un archivo dentro de un repositorio git, acepta códigos fuera del rango 99 solo con `--datos-reales` y termina con «N de M secciones iguales.» sin mostrar códigos, nombres ni valores de celdas.
- Ruta 17 `GET /api/avance` de la spec 007 con el alcance de la spec 008 (T038, US-64 y US-79). La coordinación lee la etapa de cada sección de su carrera o de su curso en el periodo (PUBLICADA, CON_RECHAZO, SIN_CARGA, SIN_PROFESOR o SIN_PLAN, con la precedencia de J-48), con el `carga_id` de la carga publicada y el conteo por etapa, sin porcentajes ni datos de personas. El profesor recibe 403 con «Esta página es de la Coordinación.» antes de revisar el periodo, y una coordinación sin alcance recibe la lista vacía.
- Ensayo de la capacitación de la spec 008 (T057, US-84). `db/herramientas/ensayar_capacitacion.py` comprueba el manifiesto del generador y la huella de cada export antes de conectarse, se niega a correr en una base con cargas del curso o con una sección sin profesor, sube cada export con la biblioteca `abet_carga` como el profesor de su sección, descarga cada R-17 y corre el conciliador con `abet_respaldo`, y termina con 0 solo si todas las secciones salen iguales a la tabla maestra. Se niega a leer o escribir dentro de un repositorio git y nunca muestra códigos, nombres ni correos.
- Cierre de la capacitación de la spec 008 (T056, US-89). `db/herramientas/cerrar_capacitacion.py` da de baja en seco por omisión, y con `--aplicar` en una sola transacción, las cuentas PROFESOR del CSV de la programación y la coordinación del curso, cierra sus sesiones vigentes y deja activa toda cuenta con secciones o alcance fuera de la capacitación. Comprueba por su huella SHA-256 que una copia restaurada del respaldo traiga cada export del manifiesto y el mismo manifiesto, informa qué se puede borrar de la Mac sin borrar ningún archivo, no toca las cargas, develop ni main y termina siempre con la línea de D-55.
- Reglas de privacidad de la spec 008 (T052, US-88) en `scripts/preflight.sh`, con el mismo bloque que el Front. El correo prohibido se detecta por su huella SHA-256 en `HUELLAS_CORREOS_PROHIBIDOS` sin repetirlo, los códigos de ocho cifras fuera del rango 99 y de la lista cerrada `CODIGOS_DE_PRUEBA` se buscan en las líneas que agrega un cambio en `specs/`, `tests/`, `e2e/`, `docs/`, `MEMORIA.md` y `CHANGELOG.md`, y fallan las capturas de Playwright, la tabla maestra por su encabezado y las tarjetas de profesor. `--historial` barre develop, main y HEAD, la CI pasa el secreto de las huellas y `tests/aceptacion/pasos/test_guia_y_privacidad_feature.py` corre los ocho escenarios de US-88.
- Matriz de cumplimiento de las specs 007 y 008 (T055, US-90). `scripts/matriz_cumplimiento.py` liga cada historia con sus escenarios y con la prueba que los cubre, en pytest-bdd por lo que recolecta de `tests/aceptacion/pasos` y en Vitest y Playwright del Front por su título exacto, y cada regla de las specs vivas con lo que nombra su línea **Prueba**. La traza queda en `specs/008-ciclo-quimica-industrial/cumplimiento.md`, las excepciones con su razón en `cumplimiento_razones.toml` y el resultado y la fecha de cada corrida en el informe de la CI, que regenera la traza contra el Front de la misma rama y falla ante un hueco o una traza que no está al día.
- Correcciones del cierre del primer bloque de la spec 008. `db/herramientas/ensayar_capacitacion.py` exige `--base-del-ensayo HOST/BASE` y no sube en otra base, `db/herramientas/cerrar_capacitacion.py` se niega con 2 ante un respaldo que es la misma carpeta o un enlace a ella y dice que solo los exports del manifiesto se pueden borrar, la regla de la tabla maestra de `scripts/preflight.sh` lee las primeras 20 líneas no vacías de un texto, el esquema de US-83 suma la tabla del R-17 cambiada (258 casos), dos escenarios de US-88 terminan en skip sin `ABET_FRONT_RAIZ`, la fila de P7 de US-81 y el escenario de la carga publicada de US-61 siguen el código con su cambio fechado, y `cumplimiento.md` queda con 11 escenarios pendientes contra el humo de T053 del Front.
- Cierre del segundo bloque de la spec 008 (T050, T051 y T060). `specs/008-ciclo-quimica-industrial/audit.md` cruza las 32 historias y los 237 escenarios de las specs 007 y 008 con su prueba y su resultado, con 0 huecos y 11 pendientes con su razón, las seis specs vivas que toca la spec suman su línea Verification del 2026-11-23, `tasks.md` marca T044 a T046, T048 a T051, T053 y T060, y `spec.md` y dos `.feature` fechan las lecturas del segundo bloque del Front, el foco de P3, el cotejo de la guía con todo `src/` y el ejercicio de error en la 703.
- Consulta de comprobación de la capacitación de la spec 008 (US-86, T071). `db/plataforma/neon/alcance_capacitacion.sql` cuenta en una sesión de solo lectura las secciones de 5643 en 2026-1 con plan, sus filas de `acceso.docente_seccion`, los profesores distintos, las filas de alcance del curso y las secciones que ese alcance cubre, sin correos ni códigos, y pasa el filtro de `sql_lectura` de `lectura_neon.sh`. El escenario de la lectura sin correos corre en el clúster desechable con 18 secciones inventadas, y `cumplimiento.md` queda con 10 escenarios pendientes.
- Traza de los requerimientos de la spec 008 en `audit.md`, con FR-001 a FR-030, sus escenarios, sus pruebas y el resultado de la corrida, y el Front clonado en la CI antes de pytest con `ABET_FRONT_RAIZ`, para que los escenarios de US-88 que nombran el Front y la comparación de la matriz con el Front real corran en la CI.
- Correcciones de la traza de la spec 008. Cuatro pruebas nuevas atan la sesión de solo lectura y los filtros de `alcance_capacitacion.sql`, la salida 3 del conciliador y la ausencia de una carrera fuera de B6 del R-17, y las filas de FR-015, FR-018, FR-020, FR-025 y FR-030 de `audit.md` citan las pruebas que cubren cada salida. `audit.md` da los 10 pendientes de hoy y fija que el PR del Front se fusiona en develop antes que el del Back.
- Fase 1 de contrato de la spec 005 en el Back (T010). La spec viva nueva `mejora` trae BR-MEJORA-01 a BR-MEJORA-14 con el semáforo, el tipo de registro, el borrador, la declaración, los controles Q16 y Q17, los permisos de `abet_app` y la herencia por PI, y `r17` suma BR-R17-12 y el cambio fechado de BR-R17-04, escritos antes de su código.
- Base de la spec 005 (T021). `V1_15__mejora_borrador_y_declaracion.sql` crea `abet.mejora_borrador`, `abet.mejora_borrador_pi`, `abet.mejora_declaracion` y `abet.mejora_declaracion_pi`, con sus FK a `abet.carga_columna`, los CHECK de tipo, semáforo, coherencia, texto y sin códigos ni correos, y sin columnas de estado, responsable ni plazo. `crear_rol_app.sql` da a `abet_app` el borrador por columnas exactas y solo el INSERT de la declaración, sin DELETE, con sus listas exactas de comprobación.
- `.feature` definitivos de la spec 005 (T012). Los Antecedentes y los escenarios nombran V1_15, `test_lectura_gherkin_es.py` lee los cuatro archivos con 85 escenarios y 118 casos, `REGLAS_DE_COPIA` suma la columna vacía en dos o tres filas y la base desechable comprueba las cuatro tablas de V1_15.
- Consultas de control Q16 y Q17 de la spec 005 (T039). Q16 busca códigos de 8 dígitos y correos en las causas y las acciones del borrador y de la declaración, y Q17 una declaración vigente de una carga PUBLICADA sin la fila de un PI con calificados. Las dos van iguales en `db/pruebas/pruebas.sql` y en `db/plataforma/neon/controles_neon.sql`, que las corre solo con V1_15 y cierra con «RESULTADO: Q01 a Q14 y Q16 a Q21 devuelven 0 filas.».
- El R-17 solo con la declaración vigente completa de la spec 005 (T033, US-49 y US-50, BR-R17-12). `r17.generar()` lanza `DeclaracionPendiente` y la ruta 7 responde 409 «Complete la causa y la acción de cada indicador en la página de la carga antes de descargar el R-17.» sin declaración, con solo un borrador o con la vigente incompleta, también al coordinador. El 409 de la carga no publicada manda. La constancia, las cifras y la declaración se leen en una sola transacción READ ONLY y REPEATABLE READ, B29 y B34 traen un párrafo por PI con el tipo de la foto de la declaración, y `python -m abet_carga r17` termina con el mismo mensaje sin escribir ningún archivo. El ensayo de la capacitación arma sus R-17 sin exigir la declaración. Las pruebas declaran antes con `declarar()` de `tests/cargas_de_prueba.py` (T037).
- Rutas y R-17 de la spec 005 en el Back (T030 a T032, T034, T036 y T037). `abet_carga/resultados.py` suma `semaforo()`, `tipo_de_registro()` y `redactar_hallazgo()`, y la ruta 13 `GET /api/cargas/{carga_id}/indicadores` da por PI las cifras, el semáforo, el hallazgo y el tipo de registro de una carga publicada. Las rutas 14 a 16 leen y guardan el borrador, con una versión por carga y herencia por `pi_id` de la carga que reemplaza, y declaran el análisis por indicador solo para el profesor asignado, con la foto del semáforo y el rechazo del recuadro que no cabe. `abet_carga/r17.py` compone B29 y B34 con un párrafo por PI y el alto de las filas 31 y 36, y `tests/cargas_de_prueba.py` suma `declarar()` y el conjunto R-PRUEBA-SEMAFORO.
- Cierre de la spec 005 en el Back (T050). `specs/005-oportunidades-de-mejora/audit.md` cruza las 10 historias, los 85 escenarios y los 118 casos de los cuatro `.feature` con su prueba y su resultado del 2026-11-24, con 0 pendientes, y `r17` y `mejora` suman su línea Verification. La suite completa da 2560 passed y 15 skipped, `correr_pruebas.sh` da «RESULTADO: todo pasó» y el humo local de P1 a P6 con la declaración del análisis por indicador da 5 passed. T038 enlaza los escenarios de la base sola y de Q16 y Q17, y una prueba nombra cualquier escenario de la spec 005 sin enlace.
- Back de la spec 009 «Resumen del curso para la coordinación» (T013, T014 y T020 a T023, US-91, US-93 y US-94). La ruta 20 `GET /api/resumen-curso?periodo=AAAA-C&asignatura=CODIGO` da a la coordinación las cifras del curso y de cada sección por PI desde `abet.v_r17_por_pi`, con la suma de los alumnos de las cargas publicadas y no el promedio de los porcentajes, el promedio de calificación con `ROUND(numeric, 2)`, la meta con la misma regla del R-17, el conteo de secciones, los nulos sin carga publicada y la marca provisional, con 401, 403 `SOLO_COORDINACION` antes del 422 y 200 con `indicadores` vacío fuera del alcance. La ruta 21 `GET /api/resumen-curso/cursos` da los cursos con plan del alcance, y `db/herramientas/conciliar_tabla_maestra.py --curso` compara el curso y el promedio de cada sección con la tabla maestra y dice solo «igual» o «distinto». US-80 y FR-016 de la spec 008 quedan sustituidos por esta spec, con la razón de sus seis escenarios en `cumplimiento_razones.toml`. Sin migraciones.
- Cierre de la spec 009 en el Back (T040 y T041). `specs/009-resumen-del-curso/audit.md` cruza las 4 historias y los 23 escenarios con su prueba y su resultado del 2026-11-25, con 0 huecos, la traza de FR-001 a FR-012, los criterios SC-001 a SC-004 y los pendientes con su razón, y la spec viva `resultados` suma su línea Verification. La suite completa del Back da 2729 passed y 15 skipped, el Front 420 pruebas aprobadas y 1 `todo`, Playwright 12 passed, ambos `preflight.sh` sin fallas y la matriz 0 huecos.

### Corregido

- R-17 desde la demo de Química. Los recuadros B29 y B34 llevan un bloque por PI con el rótulo en su propia línea, «PI 5.2 · Oportunidad de mejora», y una línea vacía entre bloques, y las filas de PI que la carga no usa quedan ocultas en los bloques I y II (BR-R17-02 y BR-R17-04, propuesta).
- El paso de Vitest del Front en `.github/workflows/ci.yml` corre `./node_modules/.bin/vitest`, el binario que instala `npm ci --ignore-scripts` con la versión del `package-lock.json`, en lugar de `npx vitest`, que podía bajar un paquete sin versión fija y correr sus scripts (SonarCloud, githubactions:S6505 y S8543 en el PR #54). Una prueba falla si ci.yml vuelve a instalar paquetes a pedido.
- La prueba que impide volver a bajar paquetes a pedido en `.github/workflows/ci.yml` detecta también `npm exec` y `npm x` con opciones o varios espacios entre `npm` y la suborden, como `npm --yes exec` y `npm  exec`, y `npm install`, `npm i` o `npm add` con un paquete, que antes pasaban. El patrón queda en `INSTALA_A_PEDIDO`, con 15 órdenes que debe marcar y 11 que no.

## [0.3.0] - 2026-11-23

### Agregado

- Pruebas de la etapa A de la spec 007: los cinco `.feature` entran al analizador con 35 escenarios y 70 casos, y el esquema del lector confirma que los nombres que propone P3 («ABET SO5.1» y los demás) se leen como columnas de PI (T013 y T030).
- Spec 007 «Lo importante para cada cuenta en cada momento» (EP-07, US-59 a US-66), en borrador para la aprobación de Jefferson: P2 con el siguiente paso de cada sección, P3 con «Antes de subir», P4 con «Qué corregir» en una carga rechazada, rótulos por rol y, para la coordinación, la ruta 17 y P7 «Avance del registro». Ningún código cambia.

## [0.2.0] - 2026-11-23

### Agregado

- `db/herramientas/cargar_programacion.py` carga la programación docente post-matrícula (secciones, profesores y asignaciones) en seco por omisión y con `--aplicar` en una sola transacción, y `db/plataforma/neon/secciones_sin_docente.sql` lista las secciones sin profesor (spec 006, US-55 a US-58).
- La decisión abierta D-38 de la spec 001, el nivel esperado según el estadio del curso en la malla (INICIAL, REFUERZO o LOGRADO), para la Coordinación de Ambiental. Mientras no se decida rige un solo NIVEL_ESPERADO, el 3 de R-2026-BORRADOR, para todos los cursos (`specs/001-mvp-carga-r17/spec.md`). Ningún código cambia.
- La descripción del instrumento de medición sale de la base (spec 005, US-51, BR-R17-11). V1_11 agrega `abet.plan_medicion.descripcion_instrumento` varchar(400) nula con `ck_plan_medicion_descripcion`, que exige al menos un carácter visible y ningún blanco a los lados con los 29 blancos de `str.isspace()`, y el R-17 la escribe en G17, G18 y G19 y deja vacía la celda de un PI sin ella. `abet_app` la lee y no la escribe. El guion repetible `db/datos/descripcion_instrumento_2026_2.sql` carga textos de prueba distintos para 5.1, 5.2 y 5.3 de 450002 en 2026-2, y la consulta de solo lectura `db/plataforma/neon/pi_sin_descripcion_instrumento.sql` lista los PI del plan sin descripción. El contenido real espera a D-34.
- Spec 005 «Oportunidades de mejora en la carga, con semáforo, declaración y R-17 desde la base» (EP-05), con 10 historias auditadas (US-45 a US-54) que salen de 15 candidatas, 65 escenarios y 90 casos en Gherkin en español, FR-001 a FR-017, SC-001 a SC-007, D-35 a D-37 y J-29 a J-37, aprobada por Jefferson en el chat el 2026-11-18 (`specs/005-oportunidades-de-mejora/`). Ningún código cambia.
- `specs/004-reportes-docente/audit.md`, con las 8 historias, los 37 escenarios y los 45 casos de la spec 004 aprobados, 12 de ellos en Vitest del Front, y las líneas Verification del 2026-11-18 de `resultados`, `acceso`, `r17` y `periodo` (T050, T051 y T060).
- Ruta `GET /api/resultados?periodo=2026-2` (ruta 12 del contrato del Front) con los logros por SO y PI de las secciones al alcance del usuario, leídos de `abet.v_r17_por_pi` en una sola transacción `READ ONLY` con `REPEATABLE READ`, con los porcentajes como números JSON de un decimal, `en_meta` con la regla del R-17, la marca provisional por sección y una lista cerrada de claves sin datos de personas (US-37 a US-44, BR-RESULTADOS-01 a BR-RESULTADOS-11, T032).
- `abet_carga/resultados.py`, con `en_meta()` y `cifra()`, que también usa `_plan_de_accion` del R-17 (T031).
- `db/plataforma/neon/revisar_permisos_resultados.sql`, revisión de solo lectura de los permisos de `abet_app` que usa la ruta 12, sin migración (T020 y T021).
- Pasos de pytest-bdd de `resultados.feature` y `alcance_y_privacidad.feature`, pruebas de la ruta con 150 secciones, con una segunda versión de catálogo y con un PI 5.10, y el recorrido de las rutas registradas (T030 y T033 a T035).
- Spec viva `resultados` (BR-RESULTADOS-01 a BR-RESULTADOS-11) y BR-ACCESO-10 de la spec 004, con los cambios fechados de BR-ACCESO-07, BR-ACCESO-08, BR-R17-02, BR-PERIODO-01 y BR-PERIODO-04, los dos `.feature` definitivos y la regla de copia «con la columna X.Y vacía en sus N filas» (T010 y T012).
- Spec 004 «Los logros del profesor por SO, solo en sus secciones» (EP-04), con 8 historias auditadas (US-37 a US-44) que salen de 22 candidatas, 37 escenarios y 45 casos en Gherkin en español, FR-001 a FR-021, SC-001 a SC-008, D-32 a D-34 y J-21 a J-28, aprobada por Jefferson en el chat el 2026-11-18 (`specs/004-reportes-docente/`). Ningún código cambia.
- Reemplazo de la carga publicada de una sección con `POST /api/secciones/{seccion_id}/cargas?reemplaza={carga_id}`, para el profesor en su sección y el coordinador en cualquiera de la carrera (`app/permisos.puede_reemplazar()`, valor provisional de D-11). La carga nueva entra con `reemplaza_carga_id`, la anterior pasa a REEMPLAZADA en la misma transacción y nada se borra; un reemplazo RECHAZADO deja la anterior publicada y su `reemplaza_carga_id` nulo, el mismo archivo responde 200 con un aviso y una carga que no es la publicada responde 409 (US-18, BR-CARGA-19, T081).
- `GET /api/cargas?seccion_id=` con la lista resumida de las cargas al alcance del usuario, de la más reciente a la más antigua, con `sha256_corto`, `motivo`, `reemplaza_carga_id` y `reemplazada_por`, y sin `seccion_id`, las de las secciones del periodo vigente (US-19, BR-CARGA-20, T082).
- Confirmación de la sección de un export que no la declara, con un 422 que pregunta «¿Confirma que es de la sección 410 de 450002 en 2026-2?» y trae `requiere_confirmacion`. Con el campo `confirmar_seccion=true` la carga se publica con el AVISO SECCION_SIN_DECLARAR (US-21, BR-CARGA-18, T084).
- La constancia suma `reemplaza_carga_id` y `reemplazada_por`, y el 409 de la sección con carga publicada suma `carga_publicada` (contrato del Front, secciones 3.1, 6 y 7).
- Pasos de `reemplazo_y_cargas.feature` y de US-21 ejecutables con pytest-bdd, y pruebas unitarias del reemplazo, la confirmación, la lista y el alcance (T087).

### Cambiado

- La spec 005 pasa a registrar por indicador una oportunidad de mejora o una buena práctica, fijada por el semáforo, y la spec 006 nueva carga la programación docente post-matrícula. Las dos quedan en borrador para la aprobación de Jefferson.
- D-10 queda decidida el 2026-11-19: los datos reales de estudiantes entran a Neon y a Vercel. La guardia `ck_estudiante_codigo_inventado` sale de las dos ramas de Neon y la constitución, AGENTS.md, el README y la spec 001 lo registran. El repositorio sigue solo con datos inventados.
- `specs/001-mvp-carga-r17/audit.md` aprueba el escenario «Prueba de humo de punta a punta con el export que trae el 5 en la fila 3» de US-17 con la corrida del 2026-11-18 contra la vista previa de `develop`, así que US-17 queda con 8 escenarios aprobados y 3 pendientes, y SC-001 vuelve a sumar los 107 escenarios del corte 1.
- Los routers de `secciones` y `cargas` declaran la dependencia de sesión en `APIRouter(dependencies=…)`, como el de `resultados`, así que una ruta nueva de ellos no responde sin sesión (BR-ACCESO-10 y J-25).
- BR-R17-02 de `specs/features/r17/r17.spec.md` y el apartado «Bloque II» de `plantillas/README.md` documentan que M24 a M26 del R-17 siguen el corte fijo de sus rótulos, los niveles 1 y 2 frente a los niveles 3 y 4, y no NIVEL_ESPERADO. Una prueba nueva de `tests/test_r17.py` lo fija con R-PRUEBA-APROBADO, de nivel esperado 2, y el R-17 que genera `r17.py` no cambia.
- `plantillas/README.md` da G17:I19 como «desde la base» en lugar de «vacía y editable», y `r17_desde_la_base.feature` deja definitivos los escenarios de US-51 con los Antecedentes en V1_11, mientras V1_12 no existe (FR-017).
- El export que no declara su sección en la hoja ni en el nombre recibe en los tres formatos la pregunta de US-21 en lugar del 422 del corte 1, el escenario del corte 1 que lo comprobaba sale de `carga.feature` y los dos de la spec 003 esperan la pregunta (D-02).
- Los escenarios de US-20 siguen omitidos, ahora con la razón de T018, el dominio y la cuenta de Resend de Jefferson.
- `spec.md` de la spec 001 cita el texto vigente del 422 sin sección, el de la spec 003, en US-13 y en D-02, y deja escrito que la pregunta de US-21 vale para los tres formatos, como el comentario de US-21 en `carga.feature` (FR-013 de la spec 003).
- La spec 003 queda cerrada, salvo D-30 (T005). `specs/003-exports-blackboard/audit.md` registra la corrida final de T053 sobre `develop` y corrige lo que refutan tres verificadores, el escenario del `.xlsx` real de US-26 comprueba también `abet.v_r17_por_pi`, `carga-export.spec.md` y `r17.spec.md` reciben su línea del 2026-11-17, y la sección `[0.1.0]` suma la línea de US-30 que faltaba (T053, T060 y T061).
- `.env.example` nombra las cinco variables sin valor y deja en su comentario el valor del piloto de `PERIODO_VIGENTE`, `CONJUNTO_REGLAS` y `GUARDIA_DATOS_INVENTADOS`, como pide el escenario «Las variables del Back están en Vercel y no en el repositorio» de US-17, que queda aprobado. Una copia tal cual ya no arranca la API y deja la guardia encendida (`tests/test_env_example.py`).
- `specs/001-mvp-carga-r17/tasks.md` cierra T074, con las contraseñas de los tres usuarios de prueba en las dos ramas de Neon, y `audit.md` la saca de las tareas abiertas.
- `specs/001-mvp-carga-r17/audit.md` registra la versión 0.1.0 en Production con su sección «Despliegue», y US-17 queda con 6 escenarios aprobados contra Vercel y Neon y 5 pendientes con su razón (T079).
- fastapi 0.162.0, starlette 1.10.0, pydantic 2.14.2 y pillow 13.0.0 en `uv.lock` y `requirements.txt`, `uv_build` hasta 0.13 en `[build-system]` y setup-uv v10.3.3 en la CI, todos con al menos 14 días publicados, en un solo cambio que reemplaza los PR de Dependabot #5, #8, #15, #16, #19 y #20.

### Seguridad

- pillow 13.0.0 cierra los 12 avisos vigentes de pillow 12.3.0, entre ellos el crítico GHSA-5x8w-8jj5-q52h, y pydantic 2.14.2, con pydantic-core 2.50.2, cierra GHSA-qpmf-fgh3-ff25 y GHSA-3r8g-cqwr-jr29 (PR de Dependabot #8 y #20).
- opentelemetry-api 1.45.2, que entra por fastapi y tiene 19 días publicada, cierra GHSA-mf5v-w3w3-f6cg de opentelemetry-api 1.45.1.

## [0.1.0] - 2026-11-17

### Agregado

- Carga del export real de Blackboard en sus tres formatos, `.xlsx`, `.csv` (UTF-8 con BOM, comas y comillas) y `.xls` de texto (UTF-16 LE con BOM y tabuladores), con el lector elegido por el contenido (spec 003, US-27, US-28 y J-18).
- La sección de un export de texto (`.csv` o `.xls`), que no tiene hoja, sale del nombre del archivo y se coteja con la sección y el periodo elegidos, con SECCION_NO_COINCIDE y PERIODO_NO_COINCIDE (spec 003, US-30 y BR-CARGA-11).
- Reconocimiento de las columnas de PI con sus encabezados reales, como «ABET SO5.1 [Total Pts: 100 Score]» y «ABET SO 5.3 […]», en el lector y en la base, con `V1_10__encabezado_pi_con_prefijo.sql` (spec 003, US-26 y J-19).
- El nivel «3.00», «3,00» o «4.0» que Blackboard escribe en el texto vale el entero (US-29, D-03).
- Un export sin ningún nivel en los PI del plan queda RECHAZADO con SIN_CALIFICACIONES y deja libre la sección (US-36, D-31).
- Topes de 5 000 filas de datos (J-20) y de 1 000 000 de celdas recorridas por archivo, y un detalle de lista cerrada en el registro de cada archivo detenido (US-31 y US-32).
- Cuatro exports inventados con la forma del export real y `db/plataforma/neon/revisar_antes_de_v1_10.sql`, que revisa en solo lectura una rama de Neon antes de migrarla.
- Marca de entorno de Vercel en cada rama de Neon (`db/plataforma/neon/marcar_entorno.sql`), que `comprobar_base` compara con `VERCEL_ENV`, así que la API no arranca en Production ni en Preview contra la rama de otro entorno (T077).
- `ignoreCommand` en `vercel.json`, que solo construye Production y la rama `develop`, porque el Back no tiene la protección de Vercel y la vista previa de cualquier otra rama quedaría pública con la base de `develop`.
- `vercel.json` con la región iad1, junto a Neon en us-east-1 (J-17), y la función de FastAPI `app.main:app` de `[tool.vercel]`, que deja fuera del paquete las pruebas, las specs, la documentación, `db/` y los guiones (T071).
- Ramas `main` y `develop` con la configuración de IQBF: `develop` por defecto, PR obligatorio, checks `pruebas` y `flujo`, sin empujes forzados ni borrado (`docs/devops.md`).
- CI con la revisión previa `scripts/preflight.sh` (datos inventados, secretos y memoria) y `release.yml`, que crea el tag y el Release desde este archivo.
- `MEMORIA.md` como memoria de trabajo, `AGENTS.md` con las reglas para personas y agentes, y el hook `pre-commit`.
- Hook `Stop` de Claude Code (`.claude/settings.json`) que no deja terminar un turno con cambios sin registrar en `MEMORIA.md`.
- Spec 001 del MVP «del export de Blackboard al R-17 desde la base»: constitución, 21 historias auditadas con 127 escenarios en Gherkin en español, plan por fases y tareas, aprobada por Jefferson en el chat el 2026-10-28.
- Base de datos en `db/` con su historia desde `jeffangeloss/ABET_ULIMA` (V1_01 a V1_08, las vistas R__ y sus pruebas), que el job `pruebas` corre en un PostgreSQL 16 desechable.
- Esqueleto de Python con uv (`pyproject.toml`, `uv.lock` y `requirements.txt` con hashes para Snyk), `.env.example` y pytest en el job `pruebas`, con la lectura del Gherkin en español por pytest-bdd.
- Generador determinista de los exports inventados de `tests/datos_inventados/` (`scripts/generar_exports_inventados.py`).
- Specs vivas de carga, R-17, acceso y periodo con 43 reglas BR (`specs/features/`), y los seis `.feature` del corte 1 definitivos, con 127 escenarios.
- V1_09 con el esquema `acceso` (usuarios autorizados, credenciales, sesiones, intentos fallidos, docentes por sección y códigos de acceso), el autor de cada carga, cuatro motivos nuevos de rechazo y el PI de los rechazos por PI; el rol de la aplicación con privilegio mínimo, las consultas de control de Neon, la guardia de datos inventados y los datos inventados de 2026-2, con sus pruebas.
- Escenarios del profesor con varias secciones de varias asignaturas (`varias_secciones.feature`, con 133 escenarios en siete archivos), sus datos inventados (`db/datos/varias_secciones_2026_2_inventado.sql`, solo en las bases desechables de las pruebas) y tres exports nuevos con su generador.
- Biblioteca `abet_carga` con el lector del export de Blackboard (revisión del zip, macros y vínculos externos), la validación de la estructura, la sección, el periodo y las filas, la carga en una sola transacción con su huella SHA-256, el R-17 desde `v_r17_por_pi` y la constancia de la carga.
- Plantilla vaciada del R-17 (`plantillas/R017_ambiental_general.xlsx`) con su logotipo aparte y su excepción en `.gitignore` y en `scripts/preflight.sh`.
- `app/permisos.py` con las secciones que ve cada rol y la regla única de quién sube y quién lee.
- Comando `python -m abet_carga` con los subcomandos `cargar` y `r17`, y el guion `scripts/demo_corte1.sh`, que corre la demo del corte 1 en un clúster desechable.
- API del corte 1 con FastAPI (`app/main.py`, `app/configuracion.py`, `app/sesion.py`, `app/rutas/`) y las cinco rutas del contrato, un solo 403 para lo ajeno y lo inexistente (propuesta), límite de intentos con candado por cuenta, `Cache-Control: no-store`, `scripts/asignar_clave.py`, `scripts/api_local.sh` y 81 pruebas en `tests/test_api_*.py`.
- `specs/001-mvp-carga-r17/audit.md` con el cruce de historia, escenario, prueba y resultado (91 aprobados, 15 omitidos y 27 pendientes de 133), la guía de la verificación a mano (T062) y la sección `Verification` fechada del 2026-10-30 en las cuatro specs vivas.

### Cambiado

- La versión del programa pasa a 0.1.0 en `VERSION`, `pyproject.toml`, `abet_carga.__version__` y `uv.lock`, así que cada carga nueva la guarda en `programa_version` y la constancia y el R-17 la muestran (T076 de la spec 001).
- La regla 2 de `scripts/preflight.sh` revisa por contenido cada archivo de `tests/datos_inventados/`, también un texto UTF-16 o en Windows-1252, falla con un contenedor OLE que no está en su lista fija y ve los nombres con caracteres que no son ASCII (US-35).
- Los textos de TIPO_NO_ADMITIDO, CONTENIDO_NO_ES_LIBRO y de la sección sin declarar nombran los tres formatos, y la constancia, P4 y el R-17 muestran «Sin hoja (export de texto)» para un export de texto (US-30, US-31 y US-34).
- `preparacion-neon` de `ABET_ULIMA` llega a `db/` con `git subtree pull` (T022 y T023), con el entorno `neon` de Flyway para `abet` y `acceso`, el callback que repone los permisos de lectura, del respaldo y de las vistas del rol de la API, los roles de lectura de Power BI y del respaldo, el respaldo cifrado con `pg_dump` 18 y su flujo a mano en `.github/workflows/respaldo_neon.yml`.
- PostgreSQL 18, la versión del proyecto ABET-ULIMA de Neon (J-17), en la CI (servicio `postgres:18` y cliente 18 del repositorio PGDG), en el clúster desechable de la Mac (`postgresql@18` de Homebrew o `PG_BIN`, que se niega a seguir con otra versión) y en los escenarios y pasos de aceptación, que exigen `server_version_num` 18. T020 y T021 quedan hechas.
- Escenarios del corte 1 ejecutables con pytest-bdd 9 en español contra la API y la base (`tests/aceptacion/pasos/`), con 170 aprobados y 19 omitidos con su razón, y la prueba de humo `e2e/humo.spec.ts` del Front con Playwright para Node como T053.
- Jefferson decide el 2026-10-28 dos puntos abiertos. J-06 adelanta en local el traslado de `bd/` a `db/` con git subtree, antes del primer `flyway migrate` en Neon y de V1_09, y J-10 suma el esquema `acceso` al respaldo diario de Neon sin los datos de `credencial`, `sesion`, `intento_fallido` ni `codigo_acceso`.

### Seguridad

- Un nivel de miles de cifras, un `[Content_Types].xml` dañado y un nombre de archivo con un carácter de control ya no dejan la carga en 500, y la excepción original de un archivo ilegible no queda encadenada al error que se registra (revisión de seguridad de la spec 003).
- Las vistas `v_r17_por_pi` y `v_tabla_maestra_pi` llevan `security_barrier`, como las que Neon tiene aplicadas desde el 2026-10-27.
- Job `secretos` con gitleaks 8.30.1 fijado por suma SHA-256, y `.gitleaks.toml`.
- Dependabot para las acciones de GitHub, `.sonarcloud.properties` para SonarQube Cloud y `.snyk` con excepciones que vencen.
- `astral-sh/setup-uv` fijado por SHA en v10.3.0, con más de 14 días publicada, y Dependabot para `uv.lock`, con la misma espera de 14 días en las acciones y en los paquetes.
- Las pruebas de la base corren en un clúster de PostgreSQL desechable propio (`db/pruebas/cluster_desechable.sh`) y nunca en el de la Mac, después de que una prueba de mutación borrara la base local `abet_sis_med_dev` el 2026-10-28.
- La guardia del clúster desechable (`tests/cluster_desechable.py` y `db/pruebas/cluster_desechable.sh`) reconoce la integración continua solo con `GITHUB_ACTIONS=true`, `RUNNER_TEMP` no vacío y un sistema distinto de macOS, así que exportar esa variable en la Mac no deja crear ni borrar bases en el clúster local. Las pruebas de Python también crean sus bases en ese clúster.
- La descarga del R-17 lleva `X-Content-Type-Options: nosniff`, para que el navegador no lea el libro como otro tipo, por el hallazgo pythonsecurity:S5131 de SonarQube Cloud.
- La CI instala y corre las pruebas con `uv sync --frozen --no-build` y `uv run --frozen --no-build`, así que ninguna dependencia de terceros se construye desde su código fuente, por el hallazgo githubactions:S8541 de SonarQube Cloud.
- `.sonarcloud.properties` deja fuera del análisis `db/herramientas/`, donde `generar_v1_03.py` llega de `ABET_ULIMA` por git subtree y no se despliega, por los dos hallazgos pythonsecurity:S8707 de SonarQube Cloud.
