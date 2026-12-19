# Feature Specification: Entregables por SO para el Portafolio de Medición

**Feature Branch**: `docs/024-entregables-por-so` del Back (spec), con la implementación en `feat/024-entregables-por-so` del Back y del Front después de la aprobación (AD-403)
**Created**: 2026-12-15
**Status**: Borrador para aprobación. Se aprueba con la fusión del PR de esta spec hacia `develop`, con la autorización global de Jefferson para subir, fusionar y publicar sin pedirle el sí
**Input**: Claudia León, por Jefferson, el 2026-12-15, con la estructura nueva del Portafolio de Medición en Blackboard (Ciclo / SO# / Curso, sin carpeta por PI). «Las viñetas resaltadas son las carpetas que tendrán algo dentro, como vimos ya podemos general el R17 y R18.» «Las que no están resaltadas deben tener solo la carpeta creada.» «Si digamos un curso tiene involucrado dos SO y dentro los PI respectivos, tenemos que generar dos versiones del R17 y R18. Donde se segrege o solamente se conserve lo correspondiente a dicho SO.» Jefferson aceptó con «empieza» el orden de trabajo de la sesión, que nombra R-17, R-18 y rúbricas por SO, un .zip por SO con sus carpetas, un botón por SO en P7, la ayuda, la guía, el humo, la prueba en Staging y la publicación.

## Épica

> **EP-24. Entregables por SO (propuesta).** Desde la 0.17.0 la ruta 19 entrega un solo .zip por curso con el R-17 de cada sección, y cada R-17 trae todos los PI de todos los Student Outcomes (SO) de la carga. En el Portafolio nuevo cada curso vive dentro de la carpeta de su SO, así que un curso que mide dos SO, como 450001 (SO 2 y 7) y 450002 (SO 4 y 5) en 2026-2, necesita dos entregas, cada una solo con sus PI. Esta épica suma el parámetro opcional `so` a las rutas 7, 19 y 22, arma el R-17 y el R-18 de un SO, entrega un .zip por SO con las secciones y las carpetas del curso (el R-18, las rúbricas, la encuesta y el plan de mejora), ofrece en P7 un botón por SO y en P4 un enlace por SO. Sin `so`, las tres rutas responden como en la 0.17.0.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999. Los cursos de los escenarios son 999001 «Curso de prueba R-18» de `mundo_022()` (`tests/cargas_de_prueba.py:769-817`) con los PI 4.1, 4.2, 5.1 y 5.2 de Ambiental, 450010 «Gestión Sostenible de Residuos» de `db/datos/varias_secciones_2026_2_inventado.sql` (SO 2 con 2.1 y 2.2, SO 5 con 5.1) y 5643 «Química General» de la siembra de Química (solo 6.1, IND-2026). En los datos inventados 450002 mide solo 5.1 a 5.3 (`db/datos/periodo_2026_2_inventado.sql:43`), así que ningún escenario lo usa con dos SO. Los cursos reales de dos SO salen de una lectura de solo lectura de Neon principal del 2026-12-15 y no entran a ninguna prueba.

Prefijos e identificadores. La épica continúa la numeración (EP-24). Las historias son US-311 a US-319, porque `develop` llega a US-310 (US-999 es una etiqueta de prueba). Las decisiones de la carrera siguen desde D-118 (D-117 de la 012), las de Jefferson desde J-194 (J-193 de la 012) y las del líder desde AD-393 (AD-392). Los requisitos son FR-225 a FR-262 y los criterios de éxito SC-147 a SC-154, después de FR-224 y SC-146. Las tareas empiezan en T500, porque `develop` llega a T494. Las reglas nuevas de las specs vivas son BR-R17-18, BR-R18-37 y BR-AVANCE-07. La spec no toma migración ni consulta de control Q. La enmienda del 2026-12-15 de J-196 suma FR-263 a FR-272, SC-155, AD-407 a AD-413, las candidatas C-22 a C-30 y las tareas T600 a T615.

Siglas y términos. Las de las specs 001 a 023 valen aquí. Un SO del curso es un número de SO con al menos un PI en `abet.plan_medicion` del periodo y la asignatura. Pedir con `so` es llamar a una ruta con el parámetro de consulta `so`. El Portafolio es el Portafolio de Medición de Blackboard, y una carpeta del curso es la carpeta con el nombre del curso dentro de la carpeta de su SO.

Los escenarios viven en `specs/024-entregables-por-so/aceptacion/`, en español (`# language: es`), en nueve archivos, uno por historia. El humo con Playwright es la tarea T560 y la prueba en Staging la T580. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `app/configuracion.py` | El patrón `SO` | `PERIODO` y `ASIGNATURA` |
| `abet_carga/r17.py` | `generar()` y `_generar()` reciben `so=None`; `_VISTA`, `_MEDICIONES` y `_ANALISIS` filtran por SO cuando viene; `_nombre()` suma `_SO{n}`; la hoja «Constancia» suma una línea | `disponibilidad()`, `TOPE_DE_PI`, la declaración por carga, la geometría de la plantilla y todo lo que sale sin `so` |
| `abet_carga/r18.py` y `abet_carga/analisis_curso.py` | `del_so()` filtra el estado y el análisis; `nombre_del_archivo()` suma `_SO{n}`; la Constancia del R-18 dice el SO | Las guardias, la vigencia y la declaración por curso |
| `abet_carga/r17_zip.py` | `nombre_del_zip(…, so=None)`, `armar_zip()` con entradas (ruta, bytes), las constantes de las carpetas y los avisos | La limpieza de nombres de J-193 y el orden por sección |
| `abet_carga/rubrica.py` (nuevo) | El libro de la rúbrica general de un SO | `abet.rubrica_nivel` y sus permisos |
| Rutas 7, 19 y 22 | El parámetro `so`, sus 422, el nombre con `_SO{n}`, las carpetas, el R-18 y la cabecera `X-ABET-R18` de la ruta 19 | Las respuestas sin `so`, el guardián, el orden 401, 403 y 422 y la transacción de solo lectura |
| Ruta 17 | El campo aditivo `so` de cada sección | `r17`, `etapa`, `conteo` y el resto de las claves |
| Front | P7 con un botón por SO y la ayuda nueva, P4 con un enlace por SO, `api.ts`, `tipos.ts`, el contrato y la guía | P12, P2, P5, P6 y P8 |
| Base | Nada | Tablas, vistas, permisos y migraciones |

## Clarifications

### Enmienda del 2026-12-15 de J-196 (decisión de Jefferson)

Ante la pregunta de si le servía que el .zip saliera solo con los R-17 mientras no hay análisis, Jefferson respondió el 2026-12-15 «No, es necesario declarar». Con `so`, la ruta 19 ya no entrega el .zip sin el R-18 del SO, y P7 dice por qué y qué hacer. Sin `so`, el .zip del curso no cambia (FR-230 y FR-267). La enmienda cambia US-315 y US-318 en sitio, retira FR-248 y FR-255, enmienda FR-251 y suma FR-263 a FR-272, SC-155 y AD-407 a AD-413. Las candidatas C-22 a C-30 y su auditoría están en `revision-historias.md`. La fila de J-196 en «Decisiones abiertas» queda como registro de la propuesta de entonces, con su línea de cambio.

- Q: ¿Qué códigos de `X-ABET-R18` detienen el .zip? → A: Los siete. Con `R17_PENDIENTES`, `REGLAS_DISTINTAS`, `VARIAS_CARRERAS` y `MAS_DE_44` la ruta 30 no deja guardar ni declarar el análisis, y con `MAS_DE_SEIS_PI` la ruta 22 no arma el libro, así que con cualquiera de ellos el .zip saldría sin R-18, que es lo que Jefferson rechaza (AD-407). En esos cursos el R-17 de cada sección sigue en P4 (FR-268).
- Q: ¿Qué responde la ruta 19? → A: El estado HTTP y el motivo de la ruta 22 para ese código, después de «El .zip del SO {n} necesita el R-18 del curso. », con el código en `X-ABET-R18` y sin ningún .zip (FR-263, AD-408 y AD-409).
- Q: ¿Qué hace P7? → A: Muestra el motivo como error junto al botón y no guarda nada. Si el código es `SIN_DECLARAR` o `DESACTUALIZADO`, suma el botón «Ver el R-18 del curso», que abre P12, donde la coordinación del curso declara el análisis (FR-269 y AD-413). La ayuda de los .zip por SO avisa antes de pulsar que cada .zip necesita el análisis declarado (FR-271).
- Q: ¿Qué pasa con el aviso de FR-255? → A: Se retira. El Front nuevo guarda un .zip por SO solo si la respuesta trae `X-ABET-R18: INCLUIDO` y trata cualquier otro 200 como error, así que un Back 0.18.x en una vuelta atrás tampoco deja guardar un .zip sin R-18 (FR-270 y AD-412).

### Enmienda del 2026-12-18 (spec 025, acceso al R-18)

La enmienda del 2026-12-18 de la spec 025 suma a P7 un botón fijo «Ver el R-18 del curso» en la cabecera de cada tarjeta de curso, en todos los estados del curso y sin pedir la ruta 29 (US-382 y FR-347 de la spec 025), porque Jefferson no encontraba el R-18 de una coordinación que dicta. Con ese botón, el que sale bajo el error del .zip por SO con `SIN_DECLARAR` o `DESACTUALIZADO` dejaría dos botones al mismo destino en la misma tarjeta, así que se retira (AD-476 y J-215 de la spec 025). La salida del error (*Error Recovery*) es el botón de la cabecera, y el `detail` del Back no cambia. US-318, FR-269, FR-270 y SC-155 reciben su línea fechada sin reescribir sus filas, AD-413 queda sustituida por AD-476 de la spec 025, y en `pantalla_zip_por_so_en_p7.feature` los escenarios que nombraban el botón bajo el error exigen que la tarjeta no traiga un segundo botón y que la salida sea el de su cabecera, con título nuevo y el anterior en un comentario.

### Cierre del 2026-12-15 de D-118, D-119 y D-121 (decisión de Jefferson)

Jefferson decidió el 2026-12-15 tres de las cuatro preguntas para Claudia León. Las cuatro carpetas del curso dentro del .zip por SO llevan los nombres de su lista, la lista nueva, y no los de la captura del Portafolio del 14-12 (D-118). La carpeta «Rúbricas» lleva la rúbrica general que el sistema guarda para los PI del SO (D-119). El R-17 de cada sección lo sube al Portafolio la coordinación del curso, porque es quien tiene el permiso sobre la carpeta del curso (D-121). Los nombres de D-118 ya son las constantes de `abet_carga/r17_zip.py`, así que el .zip, P7 y la ayuda no cambian. Las filas de D-118, D-119 y D-121 en «Decisiones abiertas» quedan sin cambios, como registro de la propuesta de entonces.

- Q: ¿Qué nombres quedan? → A: «Reporte de Nivel de Cumplimiento del SO (R18)», «Rúbricas», «Encuesta de Percepción del SO de la Asignatura» y «Plan de Mejora (si se requiere)», que son `CARPETA_R18`, `CARPETA_RUBRICAS`, `CARPETA_ENCUESTA` y `CARPETA_PLAN` de `abet_carga/r17_zip.py` (FR-239). Los nombres de la captura del 14-12, «del PI (R18)» y «(Sí se requiere)», no se usan.
- Q: ¿Qué cambia con D-119? → A: Nada en el sistema. El .zip ya trae `Rúbricas/RUBRICA_{asignatura}_{periodo}_SO{n}.xlsx` desde `abet.rubrica_nivel` (FR-249). En Neon principal, el 2026-12-15, Ambiental tiene rúbrica para sus 17 PI con los niveles -1 y 1 a 5 (102 filas), así que sus cursos reciben el libro. Industrial tiene 21 PI sin filas y sigue con el `LEAME.txt` de FR-250 hasta que su rúbrica entre al sistema.
- Q: ¿Qué cambia con D-121? → A: Nada en el sistema. P7 ya dice a la coordinación que suba cada .zip, y la guía de capacitación ya dice que la subida la hace la coordinación con su cuenta de Blackboard. P4 ofrece al profesor «Descargar el R-17 del SO {n}» (FR-257) sin pedirle que lo suba, así que US-319 queda como descarga y no se retira, aunque la sesión de aclaraciones lo anunciaba para este caso. Quitar esos enlaces sería un cambio de una pantalla publicada que nadie pidió.
- Q: ¿Qué sigue abierto? → A: D-120, que sigue con su valor provisional y espera a Claudia León.

### Session 2026-12-15

- Q: ¿Qué pide Claudia con «dos versiones del R17 y R18»? → A: «Donde se segrege o solamente se conserve lo correspondiente a dicho SO.» El líder lo lee como un R-17 por sección y un R-18 por curso para cada SO, con solo los PI de ese SO, entregados en un .zip por SO que se sube en la carpeta del curso dentro de la carpeta de su SO.
- Q: ¿Por qué un parámetro y no rutas nuevas? → A: Las rutas 7, 19 y 22 ya comparten guardián, orden de errores y transacción, y el Front publicado las llama sin parámetros. Sin `so` responden como en la 0.17.0, así que el Back nuevo puede salir antes que el Front (AD-393).
- Q: ¿Qué hace el .zip con las carpetas que no tienen contenido? → A: Blackboard Staging (Learn 4001.9) no crea una carpeta vacía al descomprimir un .zip, aunque responda «Correcto», y la crea si trae un archivo dentro, también uno con nombre que empieza con punto, que queda a la vista (prueba del 2026-12-15, `Entregables/prueba_zip_staging/carpetas_por_so/`). La encuesta y el plan de mejora llevan un `LEAME.txt` breve que se puede borrar (D-120).
- Q: ¿Qué pasa si el R-18 todavía no se puede descargar? → A: El .zip sale con los R-17 y sin la carpeta del R-18, y la respuesta lleva el motivo en la cabecera `X-ABET-R18`, que P7 convierte en un aviso. Un `LEAME.txt` con la razón quedaría en Blackboard junto al R-18 cuando el .zip lo traiga, porque Blackboard solo reemplaza los archivos de igual nombre (J-196 y AD-399).
- Q: ¿La Constancia del R-17 de un SO describe solo ese SO? → A: No. Sus cifras, como la huella SHA-256 del archivo subido, las filas y las columnas, son de la carga entera y no se pueden partir. La hoja suma una línea que lo dice (J-195). Es una excepción a la letra del pedido, y el informe a Jefferson la nombra.
- Q: ¿Qué hace el profesor? → A: D-65 de la spec 012 dice que cada profesor sube su R-17 a la carpeta de su sección. Para que esa carpeta quede solo con lo de su SO, P4 ofrece un enlace por SO cuando la carga mide dos SO o más (J-198). Si Claudia dice que solo sube la coordinación, US-319 se retira (D-121).
- Q: ¿Qué es «Rúbricas»? → A: La rúbrica general del sistema de los PI del SO, de `abet.rubrica_nivel`. Ambiental tiene los 6 niveles de sus 17 PI e Industrial no tiene filas, así que su carpeta lleva un `LEAME.txt` (D-119 y AD-398).

## User Scenarios & Testing *(mandatory)*

### US-311: El parámetro `so` en las rutas 7, 19 y 22 (Priority: P1)

Como coordinación de un curso que mide dos SO, quiero pedir cada archivo con el número de SO y recibir un error claro si el número no sirve, para descargar solo lo de ese SO sin que cambie nada para quien no lo pide.

**Why this priority**: Es la entrada de las otras ocho historias. Sin ella no hay R-17, R-18 ni .zip por SO.

**Independent Test**: con 999001 en 2026-2 y los PI 4.1, 4.2, 5.1 y 5.2, la coordinación del curso pide la ruta 19 con `so=abc` y recibe 422 «El SO debe ser un número entero de 1 a 20.» sin ninguna consulta a la base; con `so=6` recibe 422 «El curso no mide el SO 6 en el periodo.»; sin `so` recibe el .zip de la 0.17.0.

**Base**: `abet.plan_medicion` y `abet.pi` (`so_numero`), `ck_so_numero`, `secciones_visibles()`.

**Pantalla**: ninguna. Las rutas 7, 19 y 22.

**Acceptance Scenarios** (`parametro_so.feature`): un `so` mal formado responde 422 sin leer la base; el profesor con un `so` mal formado recibe 403 en la ruta 19; un SO que el curso no mide responde 422 en las rutas 19 y 22; un curso fuera del alcance responde el 409 de hoy con cualquier `so`; la ruta 7 con un SO que la carga no mide responde 422 y una sección ajena el 403 de hoy; sin `so` las tres rutas responden como en la 0.17.0.

---

### US-312: El R-17 de un SO trae solo sus PI y se llama con su SO (Priority: P1)

Como profesor o coordinación, quiero el R-17 de una sección con solo los PI de un SO y el SO en su nombre, para subirlo a la carpeta de ese SO sin PI de otro.

**Why this priority**: Es el «se conserve lo correspondiente a dicho SO» del pedido para el R-17.

**Independent Test**: la sección 410 de 450010 con su R-17 listo; la ruta 7 con `so=2` entrega `R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx`, sus bloques I y II y su matriz traen solo 2.1 y 2.2 con las mismas cifras que el R-17 sin `so`, B15 dice «Student Outcome (SO) 2» y la hoja «Constancia» empieza con «Este R-17 muestra solo los PI del SO 2. La constancia describe la carga completa.».

**Base**: `abet.v_r17_por_pi` (`so`), `abet.medicion` y `abet.pi` (`so_numero`), `abet.r17_declaracion`.

**Pantalla**: ninguna. La ruta 7 y el armado del .zip.

**Acceptance Scenarios** (`r17_por_so.feature`): el R-17 del SO 2 trae solo 2.1 y 2.2 con las cifras del R-17 completo; el del SO 5 trae solo 5.1 y oculta las filas sobrantes del bloque I; los recuadros A y B nombran solo los PI del SO; un estudiante con mediciones de otro SO no suma filas vacías a la matriz; la Constancia describe la carga entera con su línea nueva; el nombre lleva `_SO{n}` antes de `_PROVISIONAL`; la disponibilidad sigue siendo de la carga.

---

### US-313: Un .zip por SO con las secciones y las carpetas del curso (Priority: P1)

Como coordinación, quiero un .zip por SO del curso que traiga las secciones con su R-17 de ese SO y las carpetas que el Portafolio espera, para subirlo en la carpeta del curso dentro de la carpeta de su SO.

**Why this priority**: Es la entrega que pide Claudia. Sin ella la coordinación sube el mismo .zip con todos los PI en las dos carpetas.

**Independent Test**: la coordinación del curso pide la ruta 19 de 999001 con `so=4` y recibe `filename="R017_999001_2026-2_SO4.zip"` y `filename*` con «999001 CURSO DE PRUEBA R-18 (SO 4).zip», las entradas `901/…_SO4_PROVISIONAL.xlsx` a `903/…`, `Encuesta de Percepción del SO de la Asignatura/LEAME.txt` y `Plan de Mejora (si se requiere)/LEAME.txt`, y ninguna entrada de directorio.

**Base**: las de la ruta 19 (`secciones_visibles()`, `avance.etapas()`, `abet.carga`), más US-312, US-315 y US-316.

**Pantalla**: ninguna. La ruta 19.

**Acceptance Scenarios** (`zip_por_so.feature`): el .zip del SO trae sus secciones y se llama con el SO; las carpetas de la encuesta y del plan traen un `LEAME.txt` y ninguna carpeta queda sin archivo; un curso de un solo SO tiene la misma forma; una sección cuya carga no trae el SO pedido queda omitida; ninguna sección con R-17 listo responde el 409 de hoy; un nombre largo se corta sin perder el código ni « (SO N)»; el .zip por SO respeta el tope de 4 000 000 bytes con un texto que nombra el SO; ningún nombre ni aviso trae datos de personas y el registro lleva el SO; dos descargas traen las mismas entradas en el mismo orden.

---

### US-314: El R-18 de un SO trae solo sus PI (Priority: P1)

Como coordinación de un curso que mide dos SO, quiero el R-18 de un SO con solo sus PI, las cifras del curso y el análisis declarado, para subirlo en la carpeta de ese SO.

**Why this priority**: Es el «dos versiones del … R18» del pedido, y US-315 lo usa dentro del .zip.

**Independent Test**: 999001 con sus tres secciones con R-17 completo y el análisis declarado; la ruta 22 con `so=4` entrega `R018_999001_2026-2_SO4_PROVISIONAL.xlsx`, sus hojas I a IV traen solo 4.1 y 4.2 con las mismas cifras y la misma causa y acción que el R-18 sin `so`, «Resumen por categorías» trae solo los bloques de 4.1 y 4.2 y la Constancia dice el SO 4.

**Base**: `abet.r18_declaracion`, `abet.r18_declaracion_pi`, `abet.plan_medicion`, `EstadoDelCurso` y `AnalisisVigente`.

**Pantalla**: ninguna. La ruta 22 (P12 no cambia).

**Acceptance Scenarios** (`r18_por_so.feature`): el R-18 del SO 4 trae solo sus PI con las cifras y el análisis del R-18 completo; «Resumen por categorías» cuenta solo los PI del SO; las guardias son del curso y un cambio en el SO 5 deja desactualizado también el R-18 del SO 4; el nombre lleva `_SO{n}`; el registro lleva el SO.

---

### US-315: El .zip por SO incluye su R-18 vigente, o la respuesta dice por qué no sale (Priority: P1)

Como coordinación, quiero que el .zip del SO traiga su R-18 cuando el análisis del curso permite descargarlo y, si no, que me diga por qué sin frenar los R-17, para subir los R-17 primero y completar el R-18 después.

**Why this priority**: La carpeta del R-18 es una de las resaltadas del pedido, y los R-17 no pueden esperar al análisis del curso.

**Independent Test**: con el análisis vigente, el .zip de 999001 con `so=4` trae `Reporte de Nivel de Cumplimiento del SO (R18)/R018_999001_2026-2_SO4_PROVISIONAL.xlsx`, el mismo libro que la ruta 22 con `so=4`, y `X-ABET-R18: INCLUIDO`; sin declarar, trae los R-17, no trae esa carpeta y responde `X-ABET-R18: SIN_DECLARAR`.

**Base**: las de US-314 y la ruta 19, en la misma transacción de solo lectura.

**Pantalla**: ninguna. La ruta 19 (P7 lee la cabecera en US-318).

**Acceptance Scenarios** (`zip_por_so_r18.feature`): con el análisis vigente el .zip trae el R-18 del SO; un Esquema con cada motivo de la ruta 22 (R-17 pendientes, sin declarar, desactualizado) da el .zip sin la carpeta del R-18 y la cabecera con su código; el R-18 se arma con todas las secciones visibles del curso aunque una quede omitida del .zip; el registro dice `r18=` con el código.

**Cambio del 2026-12-15 (J-196 enmendada por Jefferson, C-22 con C-23 y C-27).** Antes el título era «El R-18 del SO dentro del .zip, o el motivo en la respuesta», y sin R-18 posible el .zip salía con los R-17. Ahora la historia dice «Como coordinación, quiero que el .zip del SO salga solo con su R-18 y, si el R-18 no se puede armar, que la descarga se detenga y me diga el motivo, para no subir al Portafolio un .zip incompleto». El Independent Test sin declarar espera un 409 con «El .zip del SO 4 necesita el R-18 del curso. Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.», `X-ABET-R18: SIN_DECLARAR`, sin `Content-Disposition` y sin línea `evento=descarga_r17`. En `zip_por_so_r18.feature`, el Esquema de los motivos espera el rechazo con su código en las filas `R17_PENDIENTES`, `SIN_DECLARAR`, `DESACTUALIZADO` y `REGLAS_DISTINTAS`, la sección omitida por su R-17 pendiente detiene el .zip y el registro de un .zip entregado dice `r18=INCLUIDO`. En `zip_por_so.feature`, un curso con cargas de dos carreras da `VARIAS_CARRERAS`, y cada escenario que espera un .zip declara antes el análisis. `MAS_DE_44` y `MAS_DE_SEIS_PI` se prueban en `tests/test_api_so_024.py` con el rechazo simulado (FR-263 a FR-268).

---

### US-316: La rúbrica general del SO dentro del .zip (Priority: P1)

Como coordinación, quiero que la carpeta «Rúbricas» del .zip traiga la rúbrica general de los PI del SO, para no armarla a mano cada ciclo.

**Why this priority**: «Rúbricas» es una carpeta resaltada del pedido, y la sesión líder nombró el archivo de rúbricas por SO en la implementación.

**Independent Test**: el .zip de 999001 con `so=4` trae `Rúbricas/RUBRICA_999001_2026-2_SO4.xlsx` con una fila por nivel -1, 1, 2, 3, 4 y 5 de 4.1 y de 4.2, con el descriptor de `abet.rubrica_nivel` y ninguna fila de 5.x; el .zip de 5643 con `so=6` trae `Rúbricas/LEAME.txt`.

**Base**: `abet.rubrica_nivel` (`pi_id`, `nivel`, `descriptor`), `abet.pi`, `abet.plan_medicion`, con el `SELECT` que `abet_app` ya tiene.

**Pantalla**: ninguna. La ruta 19.

**Acceptance Scenarios** (`rubricas_del_so.feature`): Ambiental trae el libro con los seis niveles de cada PI del SO; un PI del SO sin filas lleva «Sin rúbrica en el sistema»; Industrial lleva `Rúbricas/LEAME.txt`; el libro no trae nombres, correos ni códigos.

---

### US-317: La ruta 17 dice qué SO mide cada sección (Priority: P1)

Como pantalla P7, quiero saber qué SO mide cada curso, para ofrecer un botón por SO sin pedir otra ruta por curso.

**Why this priority**: Sin este campo P7 no puede armar los botones de US-318.

**Independent Test**: la ruta 17 en 2026-2 trae en cada sección de 450010 `so: [2, 5]`, en las de 999001 `so: [4, 5]` y en una asignatura sin plan `so: []`, con las demás claves de hoy.

**Base**: `abet.plan_medicion`, `abet.pi`, por periodo y asignatura sin mirar la carrera.

**Pantalla**: ninguna. La ruta 17.

**Acceptance Scenarios** (`so_en_el_avance.feature`): cada sección trae los SO del plan de su asignatura en orden ascendente; una asignatura sin plan trae una lista vacía; la lista coincide con los SO que las rutas 19 y 22 aceptan; las claves de la sección son las de hoy más `so`.

---

### US-318: P7 ofrece un .zip por SO, dice dónde subirlo y qué falta si no sale (Priority: P1)

Como coordinación, quiero en P7 un botón por cada SO del curso y una ayuda que diga en qué carpeta va cada .zip, para no subir un .zip en la carpeta de otro SO.

**Why this priority**: Es la pantalla del pedido. Sin ella la coordinación no llega a los .zip por SO.

**Independent Test**: P7 con la respuesta de la ruta 17 de 450010 (`so: [2, 5]`, R-17 listos) muestra «Descargar el .zip del SO 2» y «Descargar el .zip del SO 5», no muestra «Descargar los R-17 del curso (.zip)», y la ayuda dice que cada .zip va en la carpeta del curso dentro de la carpeta de su SO.

**Base**: ninguna propia. Lee las rutas 17 y 19.

**Pantalla**: P7 «Avance del registro».

**Acceptance Scenarios** (`pantalla_zip_por_so_en_p7.feature`): un curso de dos SO trae un botón por SO; un curso de un SO trae un solo botón por SO; sin el campo `so` (Back viejo) queda el botón de hoy; el botón guarda el .zip con su nombre y solo él queda en espera; el respaldo del nombre lleva el SO; la cabecera `X-ABET-R18` distinta de INCLUIDO muestra el aviso del R-18; un 409, 413 o 422 se muestra con su detalle; la ayuda nueva no dice que la carpeta lleva el nombre del .zip; el humo descarga los dos .zip de un curso de dos SO.

**Cambio del 2026-12-15 (J-196 enmendada por Jefferson, C-24 con C-25, C-27 y C-28).** Antes el título era «P7 ofrece un .zip por SO y dice dónde subirlo», y una cabecera `X-ABET-R18` distinta de INCLUIDO mostraba el aviso del R-18 de FR-255. Ahora el rechazo de la ruta 19 con `so` muestra su `detail` como error junto al botón, no guarda ningún archivo y, con `SIN_DECLARAR` o `DESACTUALIZADO`, suma el botón secundario «Ver el R-18 del curso», que abre P12 del curso. Un 200 sin INCLUIDO tampoco se guarda, y la ayuda avisa antes de pulsar que cada .zip necesita el análisis declarado. En `pantalla_zip_por_so_en_p7.feature`, el escenario del aviso del R-18 pasa a esos dos casos, y el humo suma el curso sin declarar (FR-269 a FR-271 y SC-155).

Cambio del 2026-12-18 (spec 025, AD-476 y J-215). El rechazo de la ruta 19 con `so` sigue mostrando su `detail` como error junto al botón del SO, pero ya no suma el botón «Ver el R-18 del curso» debajo con ningún código. La salida del error es el botón fijo «Ver el R-18 del curso» de la cabecera de la misma tarjeta (FR-347 de la spec 025), y la tarjeta trae uno solo. En `pantalla_zip_por_so_en_p7.feature`, «Un rechazo del R-18 muestra su motivo y, si falta declarar, ofrece ver el R-18 del curso» pasa a «Con so el rechazo del R-18 muestra su motivo y la tarjeta conserva un solo botón al R-18 del curso», «"Ver el R-18 del curso" abre P12 del curso con el periodo de P7 y se usa con el teclado» pasa a «Tras un rechazo sin declarar la salida al R-18 es el botón de la cabecera de la tarjeta y se usa con el teclado», y «Con so P7 guarda solo un 200 con la cabecera X-ABET-R18 en INCLUIDO» pasa a «Con so P7 guarda solo un 200 con INCLUIDO y no suma un segundo botón al R-18 del curso».

---

### US-319: El profesor descarga su R-17 de cada SO en P4 (Priority: P2)

Como profesor de un curso que mide dos SO, quiero un enlace al R-17 de cada SO en el resultado de mi carga, para subir en la carpeta de cada SO solo lo de ese SO.

**Why this priority**: P2, porque la coordinación ya recibe esos R-17 en el .zip. Entra al sprint porque D-65 de la 012 dice que el profesor sube su R-17 a la carpeta de su sección (D-121).

**Independent Test**: P4 con una carga de 450010 cuyos indicadores traen 2.1, 2.2 y 5.1 muestra «Descargar el R-17 del SO 2» y «Descargar el R-17 del SO 5», con `so=2` y `so=5` en la ruta 7; con una carga de 5643 (solo 6.1) muestra el enlace de hoy.

**Base**: ninguna propia. Lee las rutas 7 y 13.

**Pantalla**: P4 «Resultado de la carga».

**Acceptance Scenarios** (`enlace_r17_por_so.feature`): una carga de dos SO muestra un enlace por SO; una carga de un SO muestra el enlace de hoy; sin indicadores queda el enlace de hoy; el respaldo del nombre lleva el SO.

### Edge Cases

- Un curso de dos carreras con planes distintos: los SO salen de la unión del plan del periodo y la asignatura, y una sección cuya carga no trae el SO pedido se omite del .zip y da 422 en la ruta 7 (AD-395).
- Un curso de más de seis PI en dos SO: la disponibilidad sigue siendo de la carga y el R-18 del curso, así que sus R-17 quedan con SUPERA_PLANTILLA y el R-18 con su 422, como hoy (AD-396). En 2026-2 ningún curso llega ahí.
- Un Front nuevo contra un Back 0.17.0, en una vuelta atrás: el Back ignora `so` y entrega el archivo completo. P7 y P4 ofrecen los botones por SO solo cuando las respuestas traen el campo nuevo (AD-403).
- Desde la enmienda del 2026-12-15, un curso con cargas de dos carreras, reglas distintas, más de 44 secciones o más de seis PI no tiene .zip por SO mientras la causa siga (AD-407). El R-17 de cada sección sale en P4, desde «Ver resultado» de P7 o desde Cargas, con `so` o sin él (FR-268). La omisión de una sección cuya carga no trae el SO pedido queda para un curso de una carrera.
- Dos descargas seguidas del SO 4 y el SO 5 son dos instantáneas. Si alguien declara entre las dos, los dos R-18 pueden salir de declaraciones distintas, y la Constancia de cada uno nombra la suya.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-225** Las rutas 7, 19 y 22 aceptan el parámetro de consulta opcional `so`, recibido como texto y validado a mano con `SO = re.compile("[1-9]|1[0-9]|20")` de `app/configuracion.py` (AD-394).
- **FR-226** En las rutas 19 y 22 el orden es 401, 403, 422 de periodo, 422 de asignatura y 422 `SO_MAL_FORMADO` «El SO debe ser un número entero de 1 a 20.» (propuesta), sin leer la base. En la ruta 7 la forma se valida después de `_seccion_legible()`, así que una sección ajena sigue con su 403.
- **FR-227** Una función de `abet_carga/avance.py` (propuesta, `sos_del_curso(conexion, periodo_id, asignatura_id)`) devuelve los SO del plan del periodo y la asignatura, unidos entre carreras y en orden ascendente. La usan la ruta 17 y las rutas 19 y 22 (AD-400).
- **FR-228** En las rutas 19 y 22, sin secciones visibles responden el 409 de hoy con cualquier `so`. Con secciones visibles y un `so` fuera de `sos_del_curso()`, responden 422 `SO_NO_MEDIDO` «El curso no mide el SO {n} en el periodo.» (propuesta) sin armar ningún libro (AD-395).
- **FR-229** En la ruta 7, una carga sin PI del SO pedido en `abet.v_r17_por_pi` responde 422 «La carga no mide el SO {n}.» (propuesta), antes de armar el libro y sin `IndexError`.
- **FR-230** Sin `so`, las rutas 7, 19 y 22 responden con los mismos códigos, cabeceras, nombres y entradas que la 0.17.0, y sus escenarios de las specs 012 y 022 no cambian.
- **FR-231** `r17.generar(conexion, carga_id, carpeta, *, exigir_declaracion=True, so=None)` pasa `so` a `_generar()`. Con `so`, `_VISTA`, `_MEDICIONES` y `_ANALISIS` suman `AND so = %s` o `AND p.so_numero = %s`, y `_PLAN` no cambia, porque se lee por código.
- **FR-232** `disponibilidad()`, `TOPE_DE_PI` y la exigencia de la declaración no cambian con `so`, así que la ruta 17, la ruta 7 y la ruta 19 coinciden en la disponibilidad de cada sección (AD-396).
- **FR-233** Con `so`, el libro trae en los bloques I y II, en las frecuencias, en B15, en el título, en los recuadros A y B y en la matriz solo los PI del SO, con las mismas cifras celda por celda que el R-17 sin `so`. Un estudiante sin mediciones del SO no tiene fila en la matriz.
- **FR-234** Con `so`, la hoja «Constancia» del R-17 conserva todas sus filas de la carga y suma al comienzo «Este R-17 muestra solo los PI del SO {n}. La constancia describe la carga completa.» (propuesta, J-195).
- **FR-235** Con `so`, `_nombre()` da `R017_{asignatura}_{seccion}_{periodo}_SO{n}[_PROVISIONAL].xlsx`, con `_SO{n}` antes de `_PROVISIONAL` (J-194).
- **FR-236** `r17_zip.nombre_del_zip(codigo, nombre, so=None)` limpia el nombre como hoy y, con `so`, corta la base a `100 - len(" (SO N)")` caracteres, le quita el punto o espacio final y le suma « (SO N)» antes de «.zip» (J-194).
- **FR-237** Con `so`, la ruta 19 responde `filename="R017_{asignatura}_{periodo}_SO{n}.zip"` y `filename*` con el nombre de FR-236, ambos dentro de la lista cerrada de J-193.
- **FR-238** `r17_zip.armar_zip(entradas)` recibe pares (ruta, bytes) con cada parte ya validada por `_parte_segura`, pone primero los R-17 en orden de número de sección y después el R-18, la rúbrica y los avisos en un orden fijo, rechaza rutas repetidas y no escribe entradas de directorio (AD-397).
- **FR-239** Los nombres de carpeta «Reporte de Nivel de Cumplimiento del SO (R18)», «Rúbricas», «Encuesta de Percepción del SO de la Asignatura» y «Plan de Mejora (si se requiere)» son constantes de `abet_carga/r17_zip.py`, en un solo lugar, provisionales hasta D-118. Cambio del 2026-12-15 (D-118 cerrada por Jefferson). Los cuatro nombres quedan fijos y dejan de ser provisionales.
- **FR-240** Con `so`, el .zip trae `Encuesta de Percepción del SO de la Asignatura/LEAME.txt` y `Plan de Mejora (si se requiere)/LEAME.txt`, cada uno con «Esta carpeta es para {uso}. Blackboard no crea carpetas vacías, por eso viene con este archivo. Puede borrarlo.» (propuesta), con {uso} «la encuesta de percepción del SO de la asignatura» o «el plan de mejora, si se requiere», en UTF-8 con BOM (D-120 y AD-401). La lista `CARPETAS_CON_AVISO` se vacía sin tocar el resto del armado.
- **FR-241** Con `so`, la ruta 19 omite la sección cuya carga no trae PI del SO, igual que una sección con `R17NoDisponible`, y la nombra en «omitidas» del registro.
- **FR-242** Con `so`, el 413 dice «El .zip del SO {n} supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas.» (propuesta). El tope se mide con el R-18, la rúbrica y los avisos dentro, y ninguno se quita para caber (AD-405).
- **FR-243** `analisis_curso.del_so(estado, analisis, so)` devuelve un estado y un análisis con solo los PI del SO en `indicadores`, `cifras.plan`, `cifras.del_curso`, `cifras.por_seccion` y `analisis.indicadores`, con `dataclasses.replace` y sin consultar la base (AD-396).
- **FR-244** La ruta 22 con `so` evalúa todas sus guardias sobre el curso entero, en el orden de hoy, y recién después aplica `del_so()` y llama a `r18.armar()`. Un cambio en un PI de otro SO deja el análisis desactualizado también para este SO.
- **FR-245** Con `so`, el R-18 trae en las hojas I a IV, en «Resumen por categorías» y en la Constancia solo los PI del SO, con las mismas cifras, causas y acciones que el R-18 sin `so`. «Resumen por categorías» se recalcula solo, porque recorre `estado.cifras.plan`.
- **FR-246** Con `so`, `nombre_del_archivo()` da `R018_{asignatura}_{periodo}_SO{n}[_PROVISIONAL].xlsx` y la Constancia del R-18 suma la fila «Student Outcome (SO)» con el número (J-194).
- **FR-247** Con `so`, la ruta 19 calcula en la misma transacción el estado del curso con todas sus secciones visibles y, si la ruta 22 entregaría el R-18, suma `Reporte de Nivel de Cumplimiento del SO (R18)/` con el libro de FR-245 y responde `X-ABET-R18: INCLUIDO` (J-196).
- **FR-248** Si la ruta 22 no entregaría el R-18, la ruta 19 con `so` entrega el .zip sin la carpeta del R-18 y responde `X-ABET-R18` con el código del rechazo (`R17_PENDIENTES`, `SIN_DECLARAR`, `DESACTUALIZADO`, `VARIAS_CARRERAS`, `REGLAS_DISTINTAS`, `MAS_DE_44` o `MAS_DE_SEIS_PI`), sin 409 por esa razón (AD-399). **Retirado el 2026-12-15 (J-196 enmendada por Jefferson). Lo reemplaza FR-263.**
- **FR-249** `abet_carga/rubrica.py` (nuevo) arma con openpyxl y `abet_carga/celdas.py` el libro `RUBRICA_{asignatura}_{periodo}_SO{n}.xlsx` con la hoja «Rúbrica general» y las columnas SO, PI, Descripción del PI, Nivel y Descriptor, una fila por PI del SO y nivel en orden, desde el `pi_id` del plan (AD-398).
- **FR-250** Un PI del SO sin filas en `abet.rubrica_nivel` lleva una fila con «Sin rúbrica en el sistema» en Descriptor. Si ningún PI del SO tiene filas, el .zip trae `Rúbricas/LEAME.txt` con «Las rúbricas de este SO todavía no están en el sistema. Suba aquí la rúbrica general y las específicas del curso.» (propuesta) en lugar del libro (D-119).
- **FR-251** Las líneas `evento=descarga_r17` y `evento=descarga_r18` del registro `abet.api` suman `so=N` cuando viene, y la del .zip suma `r18=` con INCLUIDO o el código, sin correos, nombres ni códigos de estudiantes (AD-404). La ruta 7 sigue sin registro. **Cambio del 2026-12-15 (FR-266).** La línea del .zip por SO sale solo con un .zip entregado, así que `r18=` dice siempre INCLUIDO.
- **FR-252** La ruta 17 suma a cada sección el campo `so`, la lista de FR-227, como campo aditivo de BR-AVANCE-04, y la prueba de claves cerradas suma la clave.
- **FR-253** P7 muestra, si las secciones del curso traen `so` y N es mayor que 0, un botón «Descargar el .zip del SO {n}» por cada SO del curso, también en un curso de un SO, en lugar de «Descargar los R-17 del curso (.zip)». Sin el campo, muestra el botón de hoy (J-197).
- **FR-254** El botón pide la ruta 19 con `so`, queda deshabilitado con «Preparando el .zip…» solo él, guarda el archivo con `filename*` si cumple J-193, si no con `filename` y si no con `R017_{asignatura}_{periodo}_SO{n}.zip`, y muestra el `detail` de un 409, 413 o 422.
- **FR-255** Si la respuesta trae `X-ABET-R18` distinto de INCLUIDO, P7 muestra junto al botón «Este .zip no trae el R-18 del SO {n}, porque el R-18 del curso todavía no se puede descargar. Vea el motivo en «Ver el resumen del curso» y luego en «Ver el R-18 del curso».» (propuesta). **Retirado el 2026-12-15 (AD-412). Lo reemplazan FR-269 y FR-270.**
- **FR-256** La ayuda de P7 pasa a «Suba cada .zip en el Portafolio de Medición, dentro de la carpeta del curso en la carpeta de su SO. Entre primero a esa carpeta y elija «Cargar paquete ZIP» o, en la versión nueva de Blackboard, «Cargar» y luego «Cargar y descomprimir». Después marque la casilla para sobrescribir el archivo existente con el mismo nombre. Cada sección queda en su propia carpeta.» (propuesta, J-197), y deja de decir que la carpeta lleva el nombre del .zip.
- **FR-257** P4 muestra, si los indicadores de la ruta 13 traen dos SO o más, un enlace «Descargar el R-17 del SO {n}» por SO con `so` en la ruta 7, y con un SO o sin indicadores el enlace de hoy. El respaldo del nombre es `R017_carga_{id}_SO{n}.xlsx` (J-198).
- **FR-258** Los textos nuevos de FR-226, FR-228, FR-229, FR-234, FR-240, FR-242, FR-250 y FR-253 a FR-257 entran a `specs/020-textos-sin-ia/textos.md` y pasan `tests/test_frases_retiradas.py` (J-199).
- **FR-259** El contrato del Front (`docs/03-api/contrato.md`) describe `so` en las rutas 7, 19 y 22, el campo `so` de la ruta 17, los 422 nuevos, los nombres con `_SO{n}`, las carpetas del .zip y la cabecera `X-ABET-R18`, en una sección fechada.
- **FR-260** La guía de la coordinación (`docs/capacitacion/guia_quimica.md` §4.6) y `docs/01-arquitectura/frontend.md` describen un .zip por SO, la carpeta del SO y el aviso del R-18.
- **FR-261** `scripts/api_local.sh` suma el modo `--humo-024` con `db/datos/humo_024_inventado.sql`, copiado del `--humo-022`, con un curso inventado de Ambiental de dos SO, coordinación del curso con alcance de asignatura, R-17 listos y análisis declarado (AD-402).
- **FR-262** El PR del Front con el contrato entra antes que el del Back, en ramas de igual nombre, y el código del Front después del Back (AD-403).

Requisitos de la enmienda del 2026-12-15 de J-196.

- **FR-263** Con `so`, la ruta 19 entrega el .zip solo si la ruta 22 entregaría el R-18 del SO, con las mismas guardias sobre el curso entero y en el mismo orden (`VARIAS_CARRERAS`, `REGLAS_DISTINTAS`, `R17_PENDIENTES`, `MAS_DE_44`, `MAS_DE_SEIS_PI`, `SIN_DECLARAR` y `DESACTUALIZADO`). Si no, responde el estado HTTP de la ruta 22 para ese código, 422 con `MAS_DE_44` y `MAS_DE_SEIS_PI` y 409 con los demás, con `{"detail": "El .zip del SO {n} necesita el R-18 del curso. " + motivo}`, donde el motivo es el texto de la ruta 22 sin cambios, y con `X-ABET-R18` igual al código, sin `Content-Disposition` y sin ningún .zip (AD-407 a AD-409).
- **FR-264** La ruta 19 con `so` sigue el orden 401, 403, 422 de periodo, asignatura o `so` mal formados, 422 del SO fuera del plan con secciones visibles, generación de los R-17, 409 de ninguna sección lista sin `X-ABET-R18`, rechazo de FR-263 y 413 del tope. Un rechazo del R-18 sale antes de armar el .zip, de medir su tamaño y de registrar la descarga (AD-410).
- **FR-265** Si el R-18 del SO quedaría sin PI, la ruta 19 con `so` responde el 422 «El curso no mide el SO {n} en el periodo.» de la ruta 22, sin el prefijo de FR-263 y sin `X-ABET-R18` (AD-411).
- **FR-266** Un rechazo de FR-263 o FR-265 no deja la línea `evento=descarga_r17`, y la línea de un .zip por SO entregado dice `r18=INCLUIDO` (enmienda de FR-251).
- **FR-267** Sin `so`, la ruta 19 entrega el .zip de la 0.17.0 aunque el análisis del curso no esté declarado (FR-230).
- **FR-268** El rechazo detiene solo el paquete del SO. La ruta 7 sigue entregando el R-17 de cada sección, con `so` y sin él, y la guía de la coordinación dice dónde descargarlo cuando el .zip del curso no sale (C-30).
- **FR-269** Ante un rechazo de la ruta 19 con `so`, P7 muestra el `detail` como error junto al botón del SO, sin reescribirlo, y no guarda ningún archivo. Si `X-ABET-R18` es `SIN_DECLARAR` o `DESACTUALIZADO`, suma debajo el botón secundario «Ver el R-18 del curso», que abre P12 del mismo curso con el periodo de la cabecera, el mismo que usa P7. Con otro código, sin la cabecera o ante un 413, no muestra ese botón (AD-413). Cambio del 2026-12-18 (spec 025, AD-476 y J-215). P7 ya no suma el botón bajo el error con ningún código y retira el estado `codigosDelR18`. La salida del error es el botón fijo «Ver el R-18 del curso» de la cabecera de la misma tarjeta (FR-347 de la spec 025), que abre P12 del curso con el periodo de la cabecera, así que la tarjeta no trae dos botones al mismo destino. El `detail` del Back no cambia, y AD-413 queda sustituida por AD-476 de la spec 025.
- **FR-270** Con `so`, P7 guarda el archivo solo si el 200 trae `X-ABET-R18: INCLUIDO`. Un 200 con otro valor o sin la cabecera, que solo da un Back 0.18.x en una vuelta atrás, se muestra como error con «El .zip del SO {n} llegó sin el R-18 del curso y no se guardó. Revise el R-18 del curso antes de descargarlo de nuevo.» (propuesta), con el botón de FR-269 si el código lo pide, y no guarda nada (AD-412). Cambio del 2026-12-18 (spec 025, AD-476). El error de un 200 sin INCLUIDO ya no suma el botón de FR-269, y la salida es el botón de la cabecera de la tarjeta.
- **FR-271** La ayuda de los .zip por SO de P7 suma «Cada .zip trae el R-18 de su SO, así que el análisis del curso debe estar declarado antes de descargarlo.» (propuesta, C-25 fusionada con C-24).
- **FR-272** Los textos de FR-263, FR-270 y FR-271 entran a `specs/020-textos-sin-ia/textos.md` y pasan `tests/test_frases_retiradas.py`. El contrato del Front describe la respuesta nueva en una sección fechada, y la guía de la coordinación, `docs/01-arquitectura/frontend.md` y `design-system/abet-ulima/MASTER.md` del Front dejan de decir que el .zip sale sin el R-18 (C-27). El orden de los PR sigue FR-262.

### Key Entities

Ninguna nueva. La spec lee `abet.plan_medicion`, `abet.pi`, `abet.rubrica_nivel`, `abet.v_r17_por_pi`, `abet.medicion` y las declaraciones del R-17 y del R-18 con los permisos de hoy.

## Success Criteria *(mandatory)*

- **SC-147** Los escenarios de los nueve `.feature` tienen su prueba en pytest-bdd, en Vitest o en Playwright, y pasan.
- **SC-148** Los escenarios de las specs 012 y 022 que piden las rutas 7, 19 y 22 sin `so` pasan sin cambios, y los de P7 marcados «(enmendado)» pasan con su texto nuevo.
- **SC-149** La suite del Back, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida de sus corridas de `develop` más las pruebas nuevas.
- **SC-150** En el clúster desechable de `scripts/api_local.sh --humo-024`, el humo con Playwright descarga desde P7 los dos .zip del curso de dos SO, con nombres distintos, cada uno con solo los PI de su SO en sus R-17, su R-18 y su rúbrica, y mide la duración de cada descarga.
- **SC-151** Los dos .zip del curso inventado, subidos en Staging con «Cargar y descomprimir» en carpetas de prueba con forma de SO y curso, crean las secciones, la carpeta del R-18, la de rúbricas y las dos carpetas con su `LEAME.txt`, con tildes y paréntesis. Lo comprueba la tarea T580 con capturas en `Entregables/`.
- **SC-152** Ninguna respuesta, nombre de entrada, `LEAME.txt`, libro de rúbrica ni línea del registro de esta spec trae un dato de personas que la ruta 7 no entregue ya a esa cuenta.
- **SC-153** Después de publicar, la versión nueva responde en Production con `so` y sin `so`, comprobada sin claves con `herramientas_neon/comprobar_produccion_sin_claves.sh`.
- **SC-154** Ningún .zip, libro ni export real entra al repositorio.
- **SC-155** En el clúster desechable de `scripts/api_local.sh --humo-024` con `HUMO_024_SIN_DECLARAR=1`, el humo con Playwright pulsa «Descargar el .zip del SO 4» en P7, ve el motivo del rechazo, comprueba que no se guardó ningún archivo y abre P12 del curso con «Ver el R-18 del curso» (enmienda del 2026-12-15). Cambio del 2026-12-18 (spec 025, AD-476). «Ver el R-18 del curso» es el botón de la cabecera de la tarjeta, el único de la tarjeta.

## Decisiones abiertas

De la carrera y de Claudia León (D). Mientras no se decidan, el sistema aplica el valor provisional.

| ID | Decisión | Valor provisional | Quién decide |
| --- | --- | --- | --- |
| D-118 | El nombre exacto de cada carpeta del curso, porque la lista de Jefferson dice «del SO (R18)» y «(si se requiere)» y la captura del 14-12 dice «del PI (R18)» y «(Sí se requiere)» | «Reporte de Nivel de Cumplimiento del SO (R18)», «Rúbricas», «Encuesta de Percepción del SO de la Asignatura» y «Plan de Mejora (si se requiere)», constantes de un solo lugar | Claudia León (pregunta 1) |
| D-119 | Qué espera la carpeta «Rúbricas» | La rúbrica general del sistema de los PI del SO, y un `LEAME.txt` si la carrera no tiene rúbrica en el sistema. Las específicas las sube la coordinación | Claudia León (pregunta 2) |
| D-120 | Las carpetas sin contenido, porque Blackboard no crea carpetas vacías | Encuesta y Plan de Mejora con un `LEAME.txt` breve que se puede borrar | Claudia León (pregunta 4) |
| D-121 | Quién sube el R-17 de cada sección en la estructura por SO | El profesor con P4 y la coordinación con el .zip, los dos por SO | Claudia León (pregunta 5) |

De Jefferson (J).

| ID | Decisión | Valor provisional |
| --- | --- | --- |
| J-194 | Nombres de los archivos pedidos con `so` | `_SO{n}` en el R-17, el R-18, la rúbrica y el `filename` del .zip, y « (SO N)» en el nombre UTF-8 del .zip, siempre que se pide `so`, también en un curso de un SO. Sin `so`, los nombres de hoy |
| J-195 | La Constancia del R-17 de un SO | Describe la carga entera con una línea que lo dice, porque la huella del archivo y sus filas no se pueden partir. Es una excepción a «solamente se conserve lo correspondiente a dicho SO» |
| J-196 | El .zip sin R-18 posible | Sale con los R-17, sin la carpeta del R-18, y P7 dice por qué. No frena los R-17 ni deja un aviso que después quede viejo en Blackboard |
| J-197 | Los botones de P7 | Uno por SO del curso, también en un curso de un SO, con la ayuda nueva. El botón de hoy queda solo frente a un Back sin el campo `so` |
| J-198 | El R-17 del profesor | Un enlace por SO en P4 cuando la carga mide dos SO o más, y el de hoy si mide uno |
| J-199 | Textos nuevos | Las propuestas de FR-226, FR-228, FR-229, FR-234, FR-240, FR-242, FR-250 y FR-253 a FR-257, con el registro de la spec 020 |

**Cambio del 2026-12-15 (J-196 enmendada por Jefferson).** El valor de J-196 pasa a «El .zip del SO no sale sin su R-18, y P7 dice por qué y lleva a declarar el análisis», por su respuesta «No, es necesario declarar». La fila queda como registro de la propuesta de entonces (FR-263 a FR-272).

Con la autorización global de Jefferson, la fusión del PR de esta spec fija estos valores provisionales, y el informe del PR los nombra.

## Decisiones del líder

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-393 | Parámetro opcional `so` en las rutas 7, 19 y 22, sin rutas nuevas, y sin `so` la respuesta de la 0.17.0 | Las tres comparten guardián, orden de errores y transacción (`resumen_curso.py:148-154` y `:204-210`, `cargas.py:237-238`), y el Front publicado las llama sin parámetros (crítico, filas 1 y 2) |
| AD-394 | `so` como texto con un patrón de 1 a 20 | Un `so: int` daría el 422 genérico de FastAPI antes del 403 (`app/main.py:120`), y `ck_so_numero` admite 1 a 20 (`V1_02:57`) |
| AD-395 | SO no medido: 409 de hoy sin secciones visibles, 422 con secciones visibles, 422 en la ruta 7 y omisión en el .zip | Un 422 antes del alcance revelaría el plan de un curso ajeno (J-106, crítico fila 16), y un R-17 sin filas tomaría `filas[0]` (`r17.py:334` y `:606`, crítico fila 17) |
| AD-396 | Disponibilidad y guardias por carga y por curso, y el filtro por SO al final | La declaración del R-17 es una por carga (`r17.py:204-213`) y la del análisis una por curso (`analisis_curso.py:66-69`); partirlas cambiaría la ruta 17, la ruta 29 y P12 (crítico, filas 10 y 11) |
| AD-397 | `armar_zip()` con pares (ruta, bytes) y las carpetas como constantes de `r17_zip.py` | Hoy solo acepta R-17 por sección (`r17_zip.py:108-124`), y los nombres cambian en un solo lugar cuando Claudia responda (crítico, filas 12 y 19) |
| AD-398 | La rúbrica en un módulo nuevo, desde el `pi_id` del plan, sin rótulos de nivel | `test_r17_industrial_feature.py:305` prohíbe leer `rubrica_nivel` desde `r17.py`, las filas son por `pi_id` de un catálogo y la base no guarda rótulos (crítico fila 8) |
| AD-399 | El motivo del R-18 ausente en la cabecera `X-ABET-R18` | La API y el Front comparten origen por el rewrite, así que P7 la lee sin `Access-Control-Expose-Headers`, y un `LEAME.txt` con la razón quedaría junto al R-18 en la subida siguiente (crítico fila 7) |
| AD-400 | El campo `so` de la ruta 17 por sección, desde el plan sin mirar la carrera, con la misma función que valida el 422 | La ruta 17 no tiene objeto por curso (`avance.py:66-68`), y un botón nunca debe pedir un SO que la ruta rechaza (crítico filas 9 y 18) |
| AD-401 | Los `LEAME.txt` en UTF-8 con BOM | Sin verificar cómo se ve un `.txt` sin BOM en la Colección, y el BOM es inocuo |
| AD-402 | Pruebas con 999001 de `mundo_022()` y 450010, y humo con `--humo-024` | 450002 inventado mide solo 5.1 a 5.3 (`conftest.py:1714`), y 450010 no tiene cargas ni coordinación con alcance (crítico fila 15, lente de verificabilidad) El arnés llama a `mundo_022(pis=("4.1", "4.2", "5.1", "5.2"))` y suma la fila del SO 5 en `abet.asignatura_so`, porque `mundo_022()` siembra solo los SO 1 a 4 (`tests/cargas_de_prueba.py:784-788`) y `plan()` une con `asignatura_so` (`:110-111`), así que sin esa fila los PI del SO 5 se pierden en silencio |
| AD-403 | Contrato del Front, después el Back, después el código del Front, con los botones por SO solo frente al campo nuevo | Un Back viejo ignora `so` y entrega el archivo completo (crítico fila 2), y la CI del Back lee el contrato del Front |
| AD-404 | `so=` y `r18=` en el registro, sin registro nuevo en la ruta 7 | La línea de hoy no dice qué SO se entregó (crítico fila 23) |
| AD-405 | El tope de 4 000 000 bytes sobre el .zip entero, con el texto del SO | El R-18, la rúbrica y los avisos suman bytes, y quitarlos en silencio para caber escondería una entrega incompleta (crítico filas 7 y 22) |
| AD-406 | P4 no distingue un Back 0.17.0, y una vuelta atrás del Back a la 0.17.x se hace junto con la del Front a la 0.17.1 (cierre del 2026-12-15) | La ruta 13 ya traía `so` en cada indicador, así que P4 no tiene un campo nuevo que mirar, y el orden de publicación saca primero el Back (revisión de Codex del Front) |
| AD-407 | Los siete códigos de `X-ABET-R18` detienen el .zip del SO (enmienda del 2026-12-15) | Con cualquiera de ellos el .zip saldría sin R-18, que Jefferson rechaza. La ruta 30 no deja declarar con cuatro de ellos (`app/rutas/analisis_curso.py:257-266`) y la ruta 22 no arma el libro con `MAS_DE_SEIS_PI`. El crítico la marcó DUDOSA porque esos cursos pierden el .zip, y su alternativa, documentar la descarga de cada R-17 en P4, es FR-268 |
| AD-408 | El estado HTTP y el motivo de la ruta 22, con el prefijo del .zip | Las dos rutas no se contradicen, y el Front ya muestra el `detail` de un 409 o un 422 (`src/servicios/api.ts:246-269`) |
| AD-409 | `X-ABET-R18` también en la respuesta del rechazo, leída en `aErrorApi` del Front | `pedir()` lanza antes de devolver la respuesta, así que leerla en `descargarZipDelCurso` cubre solo los éxitos (`src/servicios/api.ts:287-303`) |
| AD-410 | El orden de FR-264, con el 409 de ninguna sección lista antes del R-18 y el 413 después | Conserva el 409 que no revela el plan de un curso ajeno, y el tamaño depende del .zip completo (`app/rutas/resumen_curso.py:166-230`) |
| AD-411 | El R-18 del SO vacío responde el 422 del SO no medido, sin cabecera | Es la respuesta de la ruta 22 para el mismo caso, y ningún código de `X-ABET-R18` lo nombra |
| AD-412 | Con `so`, el Front nuevo guarda solo un 200 con INCLUIDO, y el aviso de FR-255 se retira | El crítico pidió CAMBIAR la propuesta de dejar el aviso, porque dejaba guardar el .zip sin R-18 de un Back 0.18.x y, sin la cabecera, en silencio. Una vuelta atrás del Back a la 0.18.x va con la del Front a la 0.18.0 |
| AD-413 | «Ver el R-18 del curso» bajo el error con `SIN_DECLARAR` o `DESACTUALIZADO`, hacia P12 del curso con el periodo de la cabecera | Son los dos códigos que se resuelven declarando. P7 y P12 leen el mismo periodo de la cabecera (`src/App.tsx:442` y `:643-669`), y P12 dice a una cuenta sin permiso «Solo la coordinación del curso escribe este análisis.» (`src/componentes/AnalisisDelCursoPorIndicador.tsx:72`). El crítico pidió verificar ese periodo y el foco con teclado |

## Decisiones que esta spec cierra

- D-116 de la spec 012 («Si el .zip trae también el R-18 y las carpetas…»): cerrada por el pedido del 2026-12-15. El .zip por SO trae el R-18, las rúbricas y las carpetas de la encuesta y del plan, con los nombres y contenidos provisionales de D-118 a D-120.
- D-117 de la spec 012 («Si un curso que mide dos SO … necesita un .zip por SO»): cerrada por el pedido del 2026-12-15, un .zip por SO.
- La spec 012 recibe una sección fechada que remite aquí, sin reescribir sus filas, y FR-008, FR-010 y FR-011 de la 012 reciben su línea «Cambio del 2026-12-15 (spec 024)».

## Fuera de alcance

- Los botones del R-18 por SO en P12 (C-08 del Front). La coordinación recibe el R-18 de cada SO dentro del .zip, y P12 sigue con el R-18 del curso.
- Un análisis del R-18 por SO. El análisis sigue siendo uno por curso (AD-396).
- Un `LEAME.txt` con la razón dentro de la carpeta del R-18 (C-04b).
- Deshabilitar el botón del .zip de un SO según la vigencia del análisis (C-26, refutada en la enmienda del 2026-12-15). La ruta 17 no trae la vigencia, y el Back detiene el .zip aunque P7 tenga datos viejos.
- Registrar los rechazos del .zip con su código (C-29, para después). La línea `evento=descarga_r17` acredita solo descargas entregadas.
- Partir la Constancia del R-17 por SO (J-195).
- El .zip de toda la carrera (D-61 de la 012).
- La subida automática a Blackboard.
- Comprobar Learn 4001.7 del Blackboard oficial, que no tiene un entorno de prueba. T580 prueba en Staging (4001.9).
