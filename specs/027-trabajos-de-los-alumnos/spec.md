# Feature Specification: Trabajos de los alumnos

**Feature Branch**: `docs/027-trabajos-de-los-alumnos` del Back (spec) y del Front (contrato, ADR-016 y diseño), con la implementación en `feat/027-trabajos-de-los-alumnos` de los dos repos, con el mismo nombre de rama porque la CI del Back clona la rama del Front que se llama igual (AD-468)
**Created**: 2026-12-18
**Status**: Borrador para aprobación. Se aprueba con la fusión del PR de esta spec hacia `develop`, que espera a que entren los PR de la spec 026. El código avanza en sus ramas por el pedido de Jefferson del 2026-12-18 09:26, sin PR a `develop` y sin Production hasta que Claudia León responda
**Input**: Claudia León, coordinación de Ambiental, por Jefferson el 2026-12-17, pide una evidencia por cada alumno evaluado a nivel ABET, de forma ordenada, y cada curso pide piezas distintas (PINS, un informe, un .zip de OpenLCA y una bitácora; Cálculo III, un paper; Química Ambiental, un informe y quizá una foto o un video de la sustentación). Jefferson, el 2026-12-17, «el profesor indica de quién es cada archivo», con el ejemplo de una sección de 13 alumnos y 11 evaluados que pide solo 11 trabajos, y el objetivo de que los acreditadores encuentren la evidencia precisa de lo que evaluó cada docente sin que el sistema guarde los archivos ni use Google Drive. Jefferson, el 2026-12-18, «¿la nota no debería venir del export?» y «Tienes control total». Jefferson, el 2026-12-18 09:26, «Creo que es más fácil editar sobre lo que ya está hecho y optimizar el tiempo es lo mejor, teniendo cuidado de que nada se rompa con lo del tablero, necesito que vayas avanzando con todo lo probable. No subas aún a producción, solamente ya haremos más cambios luego de que claudia me responda al mensaje que le dejé.» Claudia León, el 2026-12-18 09:46, sobre quién llena la rúbrica de medición, «A pesar de esta duda, me inclino por la opción (b)», que es la del sistema, y a las 09:49, «En Cálculo III de Ambiental la evidencia es un paper, y es individual.»

## Épica

> **EP-27. Trabajos de los alumnos (propuesta).** Hoy el acreditador llega del código de un alumno a su trabajo abriendo la portada de cada archivo, porque el R-17 trae solo el código, y nadie avisa cuando un alumno medido no aparece en ningún trabajo (en Industrial 2025-2, 17 de 466). Esta épica da al profesor una pantalla donde junta en su navegador los trabajos que bajó de Blackboard, indica de quién es cada archivo, ve a quién le falta y descarga un paquete con nombres fijos y un índice con el nivel del export publicado. Los archivos nunca salen de su computadora, y el servidor guarda solo la plantilla de cada curso y cuántos evaluados tienen su trabajo.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid`, códigos de estudiante de 99000000 a 99999999 y archivos armados en memoria. La semilla principal es la sección 410 de 450002 en 2026-2, con 13 filas en su export, 11 aceptadas (99000001 a 99000011) y los PI 5.1, 5.2 y 5.3, armada con `publicar()` de `tests/cargas_de_prueba.py:429`, que acepta `rechazos_de_fila`. Las cifras de los escenarios del Front salen de respuestas inventadas de `tests/` y de los archivos de `prueba_paquete_027/`, fuera de los repos.

Prefijos e identificadores. La épica continúa la numeración (EP-27). Las historias son US-362 a US-379, porque `develop` llega a US-361. Las decisiones de la coordinación siguen desde D-123, las de Jefferson desde J-211 y las del líder desde AD-455. Los requisitos son FR-324 en adelante y los criterios de éxito SC-168 en adelante. Las reglas nuevas viven en `specs/features/trabajos/trabajos.spec.md`, desde BR-TRABAJOS-01. Las tareas empiezan en T860. La pantalla nueva es P14 y las rutas nuevas son la 32 y la 33 de `docs/03-api/contrato.md` del Front. La migración es V1_23, porque la entrega 2 de la spec 025 reserva V1_22.

Siglas y términos. Las de las specs 001 a 026 valen aquí. Un evaluado es un alumno aceptado en la carga PUBLICADA de la sección con al menos una medición CALIFICADO (AD-456). Un trabajo es lo que entrega un alumno o un grupo, y puede tener varios archivos. Una pieza es cada parte que pide el curso, como «Trabajo» o «Rúbrica», con sus tipos de archivo, si es obligatoria y si va por alumno, por grupo o libre. La plantilla es la lista de piezas de un curso en un periodo. El paquete es el comprimido que descarga el profesor, con sus archivos renombrados y el índice. El índice es `indice.csv`, dentro del paquete. La huella de un archivo es su resumen SHA-256 (Secure Hash Algorithm de 256 bits). La revisión es el registro de cuentas que deja «Guardar el avance».

Los escenarios viven en `specs/027-trabajos-de-los-alumnos/aceptacion/`, en español (`# language: es`), un archivo por historia. El humo con Playwright es la tarea T915. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| Base | V1_23 suma `abet.plantilla_trabajos`, `abet.pieza_plantilla`, `abet.revision_trabajos` y `abet.revision_trabajos_pieza`, inmutables, con la plantilla general sembrada con la sola pieza «Trabajo» y los nombres que empiezan con «Rubrica» reservados (enmienda del 2026-12-18), sus permisos en `db/roles/crear_rol_app.sql` y la consulta de control Q27 | Las tablas de carga, medición y estudiante, la regla 3 y las vistas del R-17 |
| `app/permisos.py` | Una función `puede_ver_evaluados()` con la semántica de `puede_subir()` (AD-455) | `puede_subir()`, `puede_leer()` y `puede_ver_avance()` |
| `abet_carga/trabajos.py` (nuevo) | La consulta única de evaluados, la plantilla vigente, la revisión y el estado de la ruta 17 | `abet_carga/r17.py`, que sigue armando el R-17 |
| `app/rutas/trabajos.py` (nuevo) | Ruta 32 `GET /api/secciones/{seccion_id}/trabajos`, con la descripción, el instrumento y los descriptores de cada PI desde la enmienda del 2026-12-18, y ruta 33 `POST /api/secciones/{seccion_id}/trabajos/revision` | Las rutas 1 a 31 |
| `app/rutas/avance.py` (ruta 17) | Cada sección suma el campo `trabajos`, sin códigos | La etapa, el conteo, `r17`, `so` y el guardián |
| Front | P14 «Trabajos de los alumnos» en `#/secciones/{id}/trabajos`, el botón de la tarjeta de P2, la línea de trabajos de P7, las rúbricas de medición y la rúbrica general del paquete, armadas en el navegador desde la enmienda del 2026-12-18, y la dependencia `@zip.js/zip.js` 2.25.1 exacta, cargada solo en P14 | El Camino de 4 pasos, `siguiente_paso.ts`, P8 a P13 y el .zip de los R-17 de la ruta 19 |
| Repositorio | El preflight de los dos repos rechaza documentos fuera de las carpetas de pruebas | Las excepciones que ya se versionan, `plantillas/R017_logotipo.png` y `tests/datos_inventados/*.xlsx` |

## Clarifications

### Session 2026-12-18

- Q: ¿El servidor recibe los trabajos? → A: No. Los archivos se leen, se ordenan y se empaquetan en el navegador del profesor. Los trabajos traen nombre, cara y voz, la autorización D-10 cubre solo los datos del export, Vercel corta en 4,5 MB por petición y un ciclo de cinco cursos de Industrial pesa unos 388 MB (crítico de arquitectura, DA-01).
- Q: ¿Quién recibe los códigos de los evaluados? → A: El profesor asignado y la cuenta COORDINADOR con fila en `acceso.docente_seccion` dentro de su alcance, con la semántica de `puede_subir()` (`app/permisos.py:223-230`). La coordinación sin esa fila recibe 403 y en su avance ve solo cuentas (AD-455).
- Q: ¿Quién cuenta como evaluado? → A: El alumno aceptado con al menos una medición CALIFICADO en los PI de la carga. Con la regla 3 todo aceptado tiene nivel en todos sus PI. En una carga anterior, el alumno con nivel en 2 de 3 PI es evaluado y el índice deja vacío el tercero, y el que no tiene ningún CALIFICADO no lo es (AD-456).
- Q: ¿Qué pasa con la revisión cuando el profesor reemplaza el export? → A: La sección pasa a «Revisar de nuevo». La revisión se ata a la carga y a la plantilla, sin huella del conjunto de evaluados, porque una huella de solo códigos no detecta niveles cambiados y el índice ya descargado quedaría viejo sin aviso (C-10 refutada, AD-458).
- Q: ¿Por qué un .zip de entrada en esta entrega? → A: Porque zip.js ya hace falta para escribir el paquete sin volver a comprimir, y la prueba técnica `prueba_paquete_027/` lee con él los .zip de Blackboard, los nombres en cp437 y ZIP64, con 33 comprobaciones en verde (AD-461).
- Q: ¿La rúbrica de medición es obligatoria? → A: No, mientras Claudia no responda D-123. La plantilla general la trae como pieza no obligatoria, para que ninguna sección quede «Incompleta» solo por ella (DA-12 del crítico). Respuesta reemplazada por la siguiente en la enmienda del 2026-12-18.
- Q (enmienda del 2026-12-18 10:22): ¿Quién arma la rúbrica de medición? → A: El sistema, en el navegador del profesor, con los datos de la ruta 32, porque Claudia se inclinó por esa opción a las 09:46. El paquete trae una rúbrica de medición por trabajo, con la cabecera y el código y el nivel por PI de sus evaluados, y una sola rúbrica general con los descriptores aparte. El profesor ya no la sube, y la plantilla general queda con la sola pieza «Trabajo». D-123 sigue abierta con este valor provisional, y los criterios con peso y el tipo del instrumento esperan a D-128 y D-129 (AD-469 a AD-472). Desde las 10:42 del mismo día, cada nivel va con el descriptor de su estadío, porque las rúbricas oficiales por estadío responden D-130 (AD-473).
- Q (enmienda del 2026-12-18 11:10): ¿Cada curso tiene criterios propios con su peso o basta la rúbrica general (D-128)? → A: Basta la rúbrica de cada SO en la hoja del estadío del curso. Claudia León respondió «Bastan las rúbricas de cada SO. Porque lo que estamos usando actualmente para medir es eso. El SO según el estadío asignado (inicial, refuerzo, logro).» La rúbrica de medición ya usaba esa hoja (AD-473), y desde esta enmienda la rúbrica general del paquete también la muestra, con los cuatro niveles del estadío de cada PI (AD-474). D-129 sigue abierta.
- Q (enmienda del 2026-12-18 23:37): ¿La plantilla de Cálculo III (450046) espera la confirmación de su coordinación? → A: No. Claudia León, que coordina Ambiental, la confirmó el 2026-12-18 a las 09:49 con «En Cálculo III de Ambiental la evidencia es un paper, y es individual», así que entra como dato del periodo 2026-2 con AD-475, T932 y T933. Las plantillas de PINS y Química Ambiental siguen esperando a su coordinación (D-124).
- Q: ¿Se marca «Subido al Portafolio»? → A: No en esta entrega. Depende de dónde va el paquete y de quién lo sube (D-126), y pasa a después con el aviso del cierre de Blackboard (D-125).

## User Scenarios & Testing *(mandatory)*

### US-362: La ruta 32 entrega al profesor sus evaluados con su nivel por PI (Priority: P1)

Como profesor, quiero recibir la lista de alumnos evaluados de mi sección, con el mismo código y nivel por PI de mi R-17, para saber a quiénes tengo que cubrir con un trabajo.

**Why this priority**: Sin esta lista la pantalla no sabe a quién ligar cada archivo. Es la primera ruta JSON que entrega códigos de alumnos, y hoy solo los trae el R-17 en `.xlsx` (`docs/03-api/contrato.md:618` del Front).

**Independent Test**: con la sección 410 inventada, de 13 filas y 11 aceptadas, su profesor recibe 200 con 11 códigos de 99000001 a 99000011, cada uno con sus tres niveles en el orden del R-17, y cada nivel es igual a la celda del R-17 de la misma carga. La coordinación sin fila en la sección recibe 403 y la sección sin carga publicada responde 409.

**Base**: `abet.carga` (V1_07), `abet.carga_fila`, `abet.medicion` y `abet.estudiante.codigo` (V1_08), la matriz del R-17 (`abet_carga/r17.py:225-232` y `:542-597`), `acceso.docente_seccion` (V1_09), `permisos.puede_ver_evaluados()` nueva y `abet_carga/trabajos.py` nuevo.

**Pantalla**: ninguna. La ruta 32, que usa P14.

**Acceptance Scenarios** (`ruta_32_de_los_evaluados.feature`): el profesor recibe sus 11 evaluados en el orden del R-17 y sin los 2 rechazados; el nivel de cada evaluado es el de su R-17; la coordinación que dicta la sección recibe la lista; la coordinación sin fila en la sección y el profesor de otra sección reciben 403; la sección sin carga publicada responde 409; la respuesta trae solo las claves de su lista cerrada y la plantilla vigente; el registro anota la lectura sin ningún código; cada PI trae su descripción, su instrumento y sus descriptores de la rúbrica general (enmienda del 2026-12-18); un PI sin estadío en la malla trae estadio null.

---

### US-363: Quién cuenta como evaluado (Priority: P1)

Como profesor, quiero que mi lista de evaluados sea la de mi R-17 aunque mi carga sea anterior a la regla 3, para no cubrir a quien no se midió ni dejar fuera a quien tiene nivel.

**Why this priority**: Las cargas publicadas antes del 2026-12-11 admiten celdas vacías como SIN_EVIDENCIA (`abet_carga/validacion.py:310-313`) y ninguna columna dice con qué regla se validaron, así que la definición tiene que servir para las dos.

**Independent Test**: con la sección 412 inventada, cuya carga tiene a 99000006 CALIFICADO en 2 de 3 PI y a 99000007 SIN_EVIDENCIA en los 3, la ruta 32 trae a 99000006 con un nivel vacío y no trae a 99000007, y la función de evaluados da la misma cuenta que Q27.

**Base**: `abet.medicion.estado_evidencia` (V1_08:34-51), `db/datos/regla_3_notas_completas.sql` y `abet_carga/trabajos.py`.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`quien_cuenta_como_evaluado.feature`): un alumno con nivel en 2 de 3 PI es evaluado y su tercer nivel va vacío; un alumno sin ningún CALIFICADO no es evaluado; con la regla 3 los evaluados son todos los aceptados; una carga sin evaluados responde 200 con la lista vacía; la cuenta de la función es la de Q27.

---

### US-364: La pantalla dice qué piezas pide mi curso (Priority: P1)

Como profesor, quiero que la pantalla me diga qué piezas pide mi curso en el periodo, con sus tipos de archivo y si son obligatorias, para juntar lo que corresponde sin preguntar.

**Why this priority**: Cada curso pide piezas distintas (pedido de Claudia), y «completo» depende de las piezas obligatorias. Sin plantilla propia, el curso usa la general.

**Independent Test**: un curso sin plantilla recibe la general, versión 1, con la sola pieza «Trabajo», obligatoria y LIBRE (hasta la enmienda del 2026-12-18 traía además «Rúbrica» no obligatoria). Con una plantilla inventada de tres piezas para 999201 en 2026-2, la ruta 32 trae las tres en su orden, y una fila con un tipo fuera de la lista cerrada no entra a la base.

**Base**: `abet.plantilla_trabajos` y `abet.pieza_plantilla` (V1_23), con sus restricciones `CHECK`, y `abet_carga/trabajos.plantilla_vigente()`.

**Pantalla**: P14, la lista de piezas.

**Acceptance Scenarios** (`plantilla_del_curso.feature`): un curso sin plantilla usa la general; un curso con plantilla propia en el periodo usa la suya, en su orden; la plantilla del curso sin periodo vale para todos sus periodos; la versión más alta manda; una pieza con un tipo fuera de la lista se rechaza al cargarla; una pieza con un nombre de ocho cifras se rechaza; una pieza cuyo nombre empieza con Rubrica se rechaza; el rol de la aplicación no escribe plantillas.

---

### US-365: Guardar el avance como cuentas (Priority: P1)

Como profesor, quiero pulsar «Guardar el avance» para que la coordinación vea cuántos de mis evaluados tienen su trabajo, sin que el sistema guarde quiénes son.

**Why this priority**: Es la única escritura de la épica y la fuente del avance de la coordinación (US-366).

**Independent Test**: con la sección 410 y la plantilla general, un cuerpo con 11 ligados, 3 trabajos y las cuentas de las dos piezas da 201 y una fila nueva en `abet.revision_trabajos`, con los evaluados que cuenta el servidor y `completa` verdadera. Un cuerpo con una clave extra, un entero de ocho cifras o más ligados que evaluados da 422 sin fila nueva, y una carga reemplazada da 409 con `reemplazada_por`.

**Base**: `abet.revision_trabajos` y `abet.revision_trabajos_pieza` (V1_23), `abet.carga` con `FOR SHARE`, `_una_vez_mas` (`app/rutas/mejora.py:476`) y `permisos.puede_ver_evaluados()`.

**Pantalla**: P14, el botón «Guardar el avance».

**Acceptance Scenarios** (`ruta_33_guardar_el_avance.feature`): guardar 11 de 11 deja la revisión con su fecha, sus cuentas y su usuario; el servidor calcula los evaluados y si está completa; una pieza obligatoria sin cubrir a todos deja la revisión incompleta; una clave extra, un entero mayor que 5000, más ligados que evaluados, una cuenta de pieza mayor que los ligados o una pieza que no es de la plantilla dan 422 sin guardar nada; una carga que dejó de ser la publicada da 409 con `reemplazada_por`; una plantilla cambiada da 409; una sección sin evaluados da 409; la coordinación sin fila en la sección recibe 403; la respuesta y el registro no traen ningún código.

---

### US-366: La ruta 17 dice el estado de los trabajos de cada sección (Priority: P1)

Como coordinación, quiero que el avance traiga, por sección, cuántos evaluados tienen su trabajo y su estado, para pedir lo que falta sin ver códigos.

**Why this priority**: La coordinación sigue hoy el registro con la ruta 17 (BR-AVANCE-04), y los trabajos son el paso siguiente del mismo seguimiento.

**Independent Test**: con cuatro secciones inventadas, la ruta 17 da `trabajos` en `null` a la sección sin carga publicada, SIN_REVISAR a la publicada sin revisión, COMPLETO con 11 de 11 a la revisada, y REVISAR_DE_NUEVO a la que reemplazó su carga después de revisar. Ninguna respuesta trae un código de alumno.

**Base**: `app/rutas/avance.py:72-82`, `abet_carga/trabajos.estado_de_trabajos()` y BR-AVANCE-04.

**Pantalla**: ninguna. La ruta 17, que usa P7.

**Acceptance Scenarios** (`trabajos_en_la_ruta_17.feature`): una sección sin carga publicada lleva `trabajos` nulo; una publicada sin revisión dice SIN_REVISAR con sus evaluados; la última revisión manda; un reemplazo de la carga deja REVISAR_DE_NUEVO; una plantilla nueva deja REVISAR_DE_NUEVO; las claves de cada sección son las de hoy más `trabajos`; la respuesta no trae códigos.

---

### US-367: La coordinación ve los trabajos en su avance (Priority: P2)

Como coordinación, quiero leer en P7, debajo de cada sección, cuántos evaluados tienen su trabajo, para saber a qué profesor recordarle.

**Why this priority**: Sin la línea en P7 el campo de la ruta 17 no llega a nadie. Va después de las historias del profesor porque la coordinación la necesita recién cuando los profesores empiezan a guardar.

**Independent Test**: con la respuesta inventada de US-366, P7 escribe «Trabajos de los alumnos, 11 de 11 evaluados, completo.», «Trabajos de los alumnos sin revisar.» y «Trabajos de los alumnos por revisar de nuevo, el export o la plantilla cambió.», como texto dentro de la lista y no como columna.

**Base**: `src/pantallas/Avance.tsx` (lista de `:241` y `:328`) del Front.

**Pantalla**: P7.

**Acceptance Scenarios** (`trabajos_en_el_avance.feature`): cada estado tiene su texto; la sección sin carga publicada no lleva línea; un Back sin el campo no rompe la lista; el texto no depende solo del color.

---

### US-368: La tarjeta de la sección lleva a «Trabajos de los alumnos» (Priority: P1)

Como profesor, quiero entrar a «Trabajos de los alumnos» desde la tarjeta de mi sección y ver qué pasa mientras carga, si falta publicar o si algo falla, para no quedar ante una pantalla en blanco.

**Why this priority**: Sin entrada no hay pantalla, y la lente de necesidad pide que la primera historia del Front cubra la espera, el 409 y el error.

**Independent Test**: con la ruta 4 inventada, la tarjeta de la 410 con carga publicada y `puede_subir` trae el botón «Trabajos de los alumnos» y la de una sección sin carga no lo trae. Al pulsarlo, P14 abre en `#/secciones/410/trabajos` con una espera, y con la ruta 32 en 409 escribe que falta publicar el export. El Camino de 4 pasos no cambia.

**Base**: `src/pantallas/MisSecciones.tsx:173-196`, `src/App.tsx` (rutas de `:68-100`), `src/componentes/Mensaje.tsx` y `src/servicios/api.ts` del Front.

**Pantalla**: P2 y P14.

**Acceptance Scenarios** (`entrada_a_trabajos.feature`): el botón aparece solo con carga publicada y `puede_subir`; la dirección abre P14 de esa sección; la espera se anuncia; el 409 dice que falta publicar el export; un 403 dice que la sección no está a su cargo; un error de red se anuncia como alerta; el Camino de 4 pasos sigue con 4 pasos.

---

### US-369: Traer los archivos sueltos sin subirlos (Priority: P1)

Como profesor, quiero elegir o soltar los trabajos que bajé de Blackboard para ordenarlos, sin que salgan de mi computadora.

**Why this priority**: Es la entrada de los archivos. El paquete exige leerlos en el navegador para nombrarlos y calcular su huella.

**Independent Test**: con dos PDF y un DOCX inventados, P14 lista tres archivos con su huella abreviada y su nombre abreviado, el mismo archivo elegido dos veces se lista una sola vez, uno de más de 100 MB se rechaza antes de leerlo, y ninguna petición sale con sus bytes.

**Base**: `src/pantallas/SubirExport.tsx` (input oculto `:107` y zona `:115`) del Front, como modelo, y `prueba_paquete_027/paquete.js` (lectura y huella), fuera de los repos.

**Pantalla**: P14, la zona de archivos.

**Acceptance Scenarios** (`archivos_sueltos.feature`): los archivos elegidos se listan con su huella abreviada; el nombre original nunca se muestra entero; el mismo archivo dos veces se lista una vez; un archivo de más de 100 MB se rechaza con su motivo; un archivo que no se puede leer se anuncia como alerta y los demás siguen; un navegador sin `crypto.subtle` lo dice como alerta; ninguna petición lleva bytes de un archivo.

---

### US-370: Traer el .zip de «Descargar todo» de Blackboard (Priority: P2)

Como profesor, quiero soltar el .zip que baja Blackboard con «Descargar todo», para no descomprimirlo a mano.

**Why this priority**: Ahorra el paso más tedioso, pero la pantalla funciona sin él con archivos sueltos. zip.js ya entra por el paquete (US-376).

**Independent Test**: con los .zip inventados de `prueba_paquete_027/fixtures/zips/`, el de Blackboard con carpetas de dos niveles lista sus 5 archivos, el de nombres en cp437 y el ZIP64 se leen, y el cifrado, el de método desconocido y el de ruta con «..» se rechazan con su motivo.

**Base**: `@zip.js/zip.js` 2.25.1 (AD-461) y `prueba_paquete_027/paquete.js`.

**Pantalla**: P14.

**Acceptance Scenarios** (`zip_de_blackboard.feature`): un .zip con carpetas se lista archivo por archivo; los nombres en UTF-8 y en cp437 se leen; un ZIP64 se lee; una entrada cifrada, una con un método que no es STORE ni DEFLATE y una con «..» o ruta absoluta se rechazan con su motivo; un .zip dentro de un .zip se lista como un archivo; un .zip dañado se anuncia como alerta.

---

### US-371: Indicar de quién es cada archivo (Priority: P1)

Como profesor, quiero marcar en la lista de evaluados al alumno o a los integrantes del grupo de cada archivo, y la pieza que es, para que el paquete diga qué trabajo respalda el nivel de cada alumno.

**Why this priority**: Es el pedido central de Jefferson del 2026-12-17.

**Independent Test**: con los 11 evaluados de la 410 y tres archivos, el primero queda con 5 códigos, el segundo con 3 y el tercero con 3, todos en la pieza «Trabajo», y los no evaluados 99000012 y 99000013 no aparecen para elegir.

**Base**: el estado en memoria de P14 y la plantilla de la ruta 32.

**Pantalla**: P14, la asignación.

**Acceptance Scenarios** (`de_quien_es_cada_archivo.feature`): un archivo queda ligado a los 5 integrantes de su grupo; un archivo queda ligado a un solo alumno; cada archivo elige una pieza de la plantilla; un no evaluado no aparece para elegir; quitar un código lo deja sin trabajo; la asignación no se guarda en el navegador ni en el servidor.

---

### US-372: El mismo grupo tiene el mismo número en todas sus piezas (Priority: P1)

Como profesor, quiero que el mismo grupo tenga el mismo número en todas sus piezas y entre una sesión y otra, para que el paquete no mezcle trabajos de grupos distintos.

**Why this priority**: Los nombres del paquete llevan el grupo (`_G<n>_`), y un número que cambia entre sesiones deja en el Portafolio nombres distintos o duplicados (crítico, DA-07).

**Independent Test**: con los grupos {99000004, 99000005, 99000006} y {99000001, 99000002, 99000003}, el segundo es G1 y el primero G2, porque van por el menor código, sin importar el orden en que se marcaron. El informe y la bitácora del mismo grupo comparten número, y un archivo de un solo alumno se nombra por su código.

**Base**: el módulo puro del paquete en `src/servicios/` (AD-462).

**Pantalla**: P14 y el paquete.

**Acceptance Scenarios** (`numero_de_grupo.feature`): los grupos se numeran por su menor código; el informe y la bitácora del mismo grupo comparten número; un archivo de un solo alumno se nombra por su código y su grupo queda vacío; dos archivos de la misma pieza y el mismo grupo llevan el sufijo `_2`; la extensión va en minúsculas.

---

### US-373: La pantalla cuenta y avisa a quién le falta su trabajo (Priority: P1)

Como profesor, quiero leer cuántos evaluados tienen su trabajo y quién falta, para completar antes de descargar.

**Why this priority**: Es la razón del sistema frente a hoy, porque nadie avisa cuando un medido no aparece en ningún trabajo (decisión 4 de la propuesta).

**Independent Test**: con 10 de los 11 evaluados ligados, la pantalla dice «10 de 11 evaluados con su trabajo» y «Falta el trabajo de 1 evaluado, 99000011.». Con los 11 y la pieza obligatoria cubierta, el estado dice «Completo». La cuenta de la pantalla es la que manda la ruta 33.

**Base**: el módulo puro de cuentas de `src/servicios/` (FR-334).

**Pantalla**: P14, la cuenta.

**Acceptance Scenarios** (`quien_falta.feature`): la cuenta dice cuántos evaluados tienen su trabajo; el aviso nombra a quien falta; con todos y las piezas obligatorias el estado es «Completo»; una pieza obligatoria sin cubrir deja «Incompleto» aunque todos estén ligados; la pieza no obligatoria no cambia el estado; nunca dice «revisado»; una sección sin evaluados no ofrece descargar ni guardar.

---

### US-374: Avisos de coherencia de la asignación (Priority: P3)

Como profesor, quiero que la pantalla me avise cuando una asignación no cuadra con lo que pide el curso, para corregirla antes de descargar.

**Why this priority**: Ayuda pero no bloquea, y es lo primero que se recorta si la semana no alcanza (revisión de historias, C-03b).

**Independent Test**: con una plantilla inventada de una pieza ALUMNO, un archivo con 4 códigos da el aviso. Un código en dos archivos de la misma pieza, un tipo que la pieza no pide y un grupo cuyos integrantes no coinciden entre piezas dan su aviso, y ninguno impide descargar.

**Base**: el módulo puro de avisos de `src/servicios/` y el modo de cada pieza (V1_23).

**Pantalla**: P14.

**Acceptance Scenarios** (`avisos_de_coherencia.feature`): una pieza por alumno con varios códigos avisa; una pieza por grupo con un solo código se acepta; un código en dos archivos de la misma pieza avisa; un tipo que la pieza no pide avisa; integrantes distintos entre piezas avisan; ningún aviso impide descargar.

---

### US-375: El índice con el nivel del export publicado (Priority: P1)

Como profesor, quiero que el paquete traiga un índice que diga, por cada evaluado, su grupo, sus archivos, su nivel en cada PI y su estado, para que el acreditador vaya del código al trabajo sin abrir portadas.

**Why this priority**: Responde a Jefferson del 2026-12-18 («¿la nota no debería venir del export?») y a la necesidad del acreditador (C-17).

**Independent Test**: con la asignación de US-371, `indice.csv` empieza con el BOM de UTF-8, trae 11 filas, una por evaluado, con sección, carga, código, grupo, archivos, un nivel por PI en el orden del R-17, estado LIGADO o SIN_TRABAJO y huellas, y cada nivel es el que trajo la ruta 32.

**Base**: el módulo puro del índice de `src/servicios/` y `prueba_paquete_027/paquete.js`.

**Pantalla**: el paquete.

**Acceptance Scenarios** (`indice_csv.feature`): el índice empieza con el BOM de UTF-8; trae una fila por evaluado con sus columnas en orden; el nivel de cada alumno es el de la ruta 32 y un nivel sin CALIFICADO va vacío; el evaluado sin archivo va como SIN_TRABAJO; cada fila lleva la sección y la carga; del código se llega al archivo y al nivel; después del BOM el índice trae solo caracteres ASCII; cada fila nombra la rúbrica de medición de su trabajo, sin huella.

---

### US-376: El paquete ordenado (Priority: P1)

Como profesor, quiero descargar un comprimido con nombres fijos y el índice, para subirlo a la carpeta de la sección en el Portafolio junto al R-17.

**Why this priority**: Es lo que se entrega a la acreditación.

**Independent Test**: con tres grupos y la plantilla general, el paquete trae `410/410_G1_Trabajo.pdf`, `410/410_G2_Trabajo.pdf`, `410/410_G3_Trabajo.docx` e `indice.csv`, cada entrada con el método y el CRC de su archivo, sin volver a comprimir, y ningún nombre lleva el nombre original, una persona ni una nota.

**Base**: el módulo puro del paquete y zip.js con `passThrough` (`prueba_paquete_027/RESULTADOS.md`).

**Pantalla**: P14, «Descargar los trabajos ordenados».

**Acceptance Scenarios** (`paquete_ordenado.feature`): el paquete trae un archivo por pieza y trabajo con su nombre fijo y el índice; un archivo que vino de un .zip conserva su método y su CRC; un archivo suelto va sin comprimir; ningún nombre lleva el nombre original; el paquete se arma sin ninguna petición; el evaluado sin trabajo no impide descargar. Desde la enmienda del 2026-12-18 el primer escenario cuenta también las rúbricas de US-380.

---

### US-377: Recuperar la asignación con el índice (Priority: P2)

Como profesor, quiero soltar otro día los archivos junto con el índice que descargué y que lo marcado vuelva solo, para no repetir el trabajo sin que el sistema guarde los grupos.

**Why this priority**: Sin ella, la decisión de no guardar los grupos deja al profesor sin nada al recargar. Es el último ítem de la semana y, si no alcanza, cae sin romper nada (revisión de historias, C-06).

**Independent Test**: con los archivos de US-376 y su `indice.csv`, la asignación vuelve completa. Con un byte cambiado en un archivo, ese queda sin asignar. Un índice de otra sección se rechaza y uno de una carga anterior avisa. Un índice que Excel volvió a guardar, con punto y coma y sin ceros iniciales, se lee igual.

**Base**: el módulo puro de recuperación de `src/servicios/` y la huella de cada archivo.

**Pantalla**: P14, «Recuperar con el índice».

**Acceptance Scenarios** (`recuperar_con_el_indice.feature`): con los mismos archivos y el índice, la asignación vuelve; un archivo cambiado queda sin asignar; un índice de otra sección se rechaza; un índice de una carga anterior avisa y no recupera; un índice vuelto a guardar por Excel se lee; un código que ya no es evaluado no vuelve; un código que Excel dejó en siete cifras se completa con ceros; una rúbrica que arma el sistema no se recupera ni se cuenta.

---

### US-378: La asignación con el teclado y los avisos leídos (Priority: P2)

Como profesor, quiero marcar códigos y piezas sin ratón y oír los avisos con un lector de pantalla, para asignar con rapidez y sin depender de la vista.

**Why this priority**: El MASTER.md exige `Mensaje` con `role` y foco visible, y la asignación de 11 alumnos a varios archivos es lo más largo de la pantalla.

**Independent Test**: con el teclado, Tab llega a cada código del archivo y la barra espaciadora lo marca, la cuenta se anuncia con `role="status"` y los rechazos con `role="alert"`, y ningún control queda sin nombre.

**Base**: `src/componentes/Mensaje.tsx:12-21` y `design-system/abet-ulima/MASTER.md` del Front.

**Pantalla**: P14.

**Acceptance Scenarios** (`teclado_y_avisos.feature`): los códigos se marcan con Tab y la barra espaciadora; la cuenta se anuncia como estado; los rechazos y los errores se anuncian como alerta; cada casilla nombra el código y el archivo abreviado; el foco se ve en cada control.

---

### US-379: El aviso antes de perder lo asignado (Priority: P2)

Como profesor, quiero que el navegador me pida confirmar antes de salir con archivos asignados y sin descargar, para no rehacer el trabajo.

**Why this priority**: El preflight del Front prohíbe `localStorage` y `sessionStorage` en `src/` (regla 7), así que la asignación vive en memoria y se pierde al salir.

**Independent Test**: con tres archivos asignados y sin descargar, el evento `beforeunload` se cancela. Después de descargar, no se cancela, y vuelve a cancelarse con un cambio nuevo.

**Base**: el estado de P14.

**Pantalla**: P14.

**Acceptance Scenarios** (`aviso_antes_de_salir.feature`): con asignaciones sin descargar el navegador pide confirmar; después de descargar no pide nada; un cambio después de descargar vuelve a pedir; sin archivos no pide nada; la pantalla dice antes que la asignación se pierde si no descarga el paquete.

### US-380: La rúbrica de medición de cada trabajo la arma el sistema (Priority: P2, enmienda del 2026-12-18)

Como profesor, quiero que el paquete traiga la rúbrica de medición de cada trabajo armada con el nivel del export publicado, para no llenarla a mano y para que no pueda decir otra nota que la del R-17.

**Why this priority**: Claudia se inclinó el 2026-12-18 por que el sistema arme la rúbrica (D-123), y hoy el profesor la llena aparte del export, así que su nota puede diferir de la del R-17. Va en P2 porque el índice ya une el código con su trabajo y su nivel, y la rúbrica suma la constancia por trabajo.

**Independent Test**: con la asignación de tres grupos de la 410, el paquete trae tres rúbricas de medición, cada una con solo los códigos de su grupo y el nivel de la ruta 32, y una sola rúbrica general con la hoja del estadío de cada PI (AD-474). Cada nivel va con el descriptor de la hoja del estadío del curso (AD-473), cada libro trae las partes y relaciones de un .xlsx, y ninguna celda trae un nombre ni el tipo del instrumento.

**Base**: ninguna tabla nueva. Los datos llegan por la ruta 32 desde `abet.plan_medicion`, `abet.instrumento`, `abet.pi` y `abet.rubrica_nivel` (AD-469).

**Pantalla**: P14, al descargar.

**Acceptance Scenarios** (`rubrica_de_medicion.feature`): cada trabajo de grupo trae su rúbrica con el nivel del export; un trabajo de un solo alumno lleva su código en el nombre de la rúbrica; un nivel sin CALIFICADO va vacío en la rúbrica; la rúbrica de medición trae su cabecera y su tabla, sin nombres ni tipo; cada nivel va con el descriptor de su estadío; un PI sin estadío o sin descriptor de ese nivel deja vacío el descriptor; el paquete trae una sola rúbrica general con los descriptores aparte; la rúbrica general trae los cuatro niveles del estadío de cada PI; un PI sin estadío trae en la rúbrica general los niveles de la Base; un curso sin rúbrica general lo dice en todos sus PI; un dato del plan que falta deja su celda vacía; cada libro trae las partes y relaciones de un .xlsx y sus códigos como texto; un evaluado sin trabajo no aparece en ninguna rúbrica de medición.

---

### Edge Cases

- Una sección con dos SO, como PINS, lleva sus PI de los dos en la misma lista y el mismo paquete, en el orden del R-17. El paquete por SO espera a D-126 (AD-456).
- Una revisión guardada sobre una carga que después se reemplaza queda en la base atada a la carga REEMPLAZADA, y la ruta 17 da REVISAR_DE_NUEVO (AD-458).
- Un profesor que guarda mientras otro reemplaza la carga recibe 409 con `reemplazada_por` después de un reintento (AD-460).
- Un archivo vacío se lista con su huella, y un archivo de 0 bytes en un .zip también.
- Dos archivos con la misma huella y nombres distintos se listan una sola vez, porque son el mismo contenido.
- La coordinación que dicta la sección ve P14 como el profesor (AD-455), y la que no la dicta no ve el botón.
- Una sección cuyos PI no tienen descriptores lleva igual la rúbrica general, con «Sin rúbrica en el sistema» en cada PI, a diferencia del .zip por SO de la spec 024, que la omite (`abet_carga/rubrica.py:48-52`), porque el acreditador ve así que la falta es del sistema y no del paquete (AD-470).

## Requirements *(mandatory)*

### Functional Requirements

Base y Back.

- **FR-324** V1_23 crea `abet.plantilla_trabajos`, `abet.pieza_plantilla`, `abet.revision_trabajos` y `abet.revision_trabajos_pieza` con el esquema de AD-457, siembra la plantilla general y da al rol `abet_app` SELECT en las cuatro e INSERT por columnas solo en las dos de revisión, sin UPDATE, DELETE ni TRUNCATE. `db/pruebas/pruebas.sql` suma Q27 con su aviso «ok Q27».
- **FR-325** `abet_carga/trabajos.py` tiene una sola consulta de evaluados por carga, con el SO como filtro opcional, que da cada código con sus niveles en el orden de PI y de filas del R-17 y `null` en el PI sin CALIFICADO, la plantilla vigente de una asignatura en un periodo, la última revisión de una carga y el estado de la ruta 17.
- **FR-326** La ruta 32 `GET /api/secciones/{seccion_id}/trabajos` responde 401 sin sesión, 403 con «La sección no está a su cargo.» si `puede_ver_evaluados()` no la deja pasar, 409 `SIN_CARGA_PUBLICADA` con «La sección todavía no tiene un export publicado.» y 200 con la lista cerrada de AD-459, en una transacción de solo lectura, con la línea `evento=lectura_evaluados` sin códigos.
- **FR-327** La ruta 33 `POST /api/secciones/{seccion_id}/trabajos/revision` recibe el cuerpo de AD-459, calcula los evaluados y si la revisión está completa, guarda una revisión con sus cuentas por pieza y responde 201 con la revisión, o 422, 409 o 403 según AD-459 y AD-460, con la línea `evento=revision_trabajos` sin códigos.
- **FR-328** La ruta 17 suma a cada sección `trabajos`, con `estado`, `evaluados` y `ligados`, o `null` sin carga publicada, según AD-465.
- **FR-329** El preflight de los dos repos rechaza `.pdf`, `.doc`, `.docx`, `.zip`, `.jpg`, `.png`, `.mp4` y `.mov` fuera de las carpetas de pruebas, y `.xlsx` fuera de `tests/datos_inventados/` en el Back, con la excepción de `plantillas/R017_logotipo.png`.

Front.

- **FR-330** La tarjeta de cada sección de P2 suma el botón secundario «Trabajos de los alumnos» cuando la sección tiene `carga_id` y `puede_subir`, que abre P14 en `#/secciones/{id}/trabajos`. El Camino de 4 pasos y `siguiente_paso.ts` no cambian (AD-466).
- **FR-331** P14 lee la ruta 32 una vez al abrir, con la espera, el 403, el 409 y el error de red escritos con `Mensaje`, y muestra el curso, la sección, el periodo, las piezas de la plantilla y la lista de evaluados.
- **FR-332** P14 lee archivos sueltos y `.zip` en el navegador, con `@zip.js/zip.js` 2.25.1 exacta cargada con `import()` solo en P14, calcula la huella SHA-256 de cada archivo, rechaza con su motivo lo que pasa el tope de J-212, las entradas cifradas, los métodos que no son STORE ni DEFLATE y las rutas que salen de la carpeta, y nunca muestra entero el nombre original.
- **FR-333** P14 guarda la asignación (pieza y códigos de cada archivo) solo en la memoria de la pestaña, sin `localStorage`, `sessionStorage`, IndexedDB ni petición alguna.
- **FR-334** Un módulo puro de `src/servicios/` calcula los ligados, los trabajos, la cuenta por pieza, si está completa y quién falta, con la misma regla que el servidor (AD-459), y P14 la escribe con `role="status"`.
- **FR-335** El mismo módulo da los avisos de coherencia de US-374, que no impiden descargar.
- **FR-336** El paquete nombra cada archivo `<sección>/<sección>_G<n>_<Pieza>.<ext>` o `<sección>/<sección>_<código>_<Pieza>.<ext>` según AD-462 y lleva `indice.csv` en la raíz.
- **FR-337** `indice.csv` sigue AD-463, con el separador de J-213 como parámetro.
- **FR-338** El paquete conserva el método y el CRC de un archivo que vino de un `.zip` con `passThrough`, guarda sin comprimir un archivo suelto y se descarga con una URL de Blob, sin petición.
- **FR-339** «Recuperar con el índice» rearma la asignación por la huella de cada archivo, rechaza el índice de otra sección, avisa del de otra carga y tolera un índice vuelto a guardar por Excel (AD-463).
- **FR-340** «Guardar el avance» manda la ruta 33 con las cuentas del módulo de FR-334 y escribe el 201, el 409 y el 422 con `Mensaje`.
- **FR-341** P14 cancela `beforeunload` mientras haya una asignación cambiada después de la última descarga, y lo dice en la pantalla antes.
- **FR-342** P7 escribe la línea de trabajos de cada sección con los textos de R27-018 a R27-021, como texto dentro de la lista, y la omite cuando `trabajos` es `null` o falta.
- **FR-343** La ruta 32 suma a cada elemento de `pi` las claves `descripcion`, `instrumento`, `descripcion_instrumento`, `estadio` y `descriptores`, con las mismas consultas del R-17 y de `abet_carga/rubrica.py`, acotadas al catálogo de la carga (AD-469). Enmienda del 2026-12-18.
- **FR-344** El paquete trae una rúbrica de medición por trabajo, con cada nivel junto al descriptor de su estadío (AD-473), y una sola rúbrica general, como libros .xlsx escritos en el navegador con zip.js, con los nombres, las hojas y las columnas de AD-470. La rúbrica general muestra, por PI, la hoja de su estadío (AD-474). Enmienda del 2026-12-18.
- **FR-345** `indice.csv` suma la columna `rubricas`, y P14 rechaza al leer un archivo con el nombre de una rúbrica del sistema y no lo cuenta en la ruta 33 (AD-471). Enmienda del 2026-12-18.

## Success Criteria *(mandatory)*

- **SC-168** Los escenarios de los `.feature` de esta spec tienen su prueba en pytest-bdd, en Vitest o en Playwright, y pasan.
- **SC-169** La suite del Back, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida de sus corridas de `develop` más las pruebas nuevas.
- **SC-170** El humo con Playwright arma un paquete con archivos inventados y comprueba que ninguna petición de P14 lleva más bytes que el cuerpo de la ruta 33 ni un archivo.
- **SC-171** El nivel de cada evaluado en la ruta 32 es el de su R-17 de la misma carga (prueba del Back), y el del índice es el de la ruta 32 (prueba del Front).
- **SC-172** Q27 da 0 filas en la base de pruebas, y ninguna tabla nueva, respuesta de las rutas 17 y 33 ni línea del registro trae un código de alumno.
- **SC-174** Cada rúbrica del paquete del humo se abre sin aviso de reparación en Excel y en LibreOffice Calc (T899, comprobación a mano con archivos inventados). Enmienda del 2026-12-18.
- **SC-173** Nada de esta épica llega a `main`, a la base principal de Neon ni a Production hasta que Claudia responda y Jefferson lo pida.

## Decisiones abiertas

De la coordinación (D) y de Jefferson (J). Mientras no se decidan, el sistema aplica el valor provisional.

| ID | Decisión | Valor provisional | Quién decide |
| --- | --- | --- | --- |
| D-123 | Quién llena la rúbrica de medición de cada trabajo, el profesor o el sistema desde el export (decisión 6 de la propuesta) | Desde la enmienda del 2026-12-18, el sistema la arma en el navegador (US-380), porque Claudia escribió a las 09:46 «A pesar de esta duda, me inclino por la opción (b)». Antes, el profesor la subía como la pieza «Rúbrica», no obligatoria | Claudia León |
| D-124 | Qué piezas pide cada curso y si cada una va por alumno, por grupo o libre (decisiones 7 y 8) | La plantilla general para todos los cursos salvo Cálculo III en 2026-2. Cálculo III (450046) pide un «Paper» por ALUMNO, en Word o PDF (Claudia, 2026-12-18 09:49), que entra como dato de plantilla del curso en 2026-2 con `db/datos/plantilla_trabajos_450046_2026_2.sql` (AD-475, enmienda del 2026-12-18 23:37). Los exámenes escaneados de Industrial esperan a que Claudia averigüe | Claudia León y cada coordinación |
| D-125 | Si Blackboard borra el contenido de los cursos al cerrar el ciclo | La pantalla no avisa nada sobre el cierre | Claudia León |
| D-126 | Dónde va el paquete en el Portafolio, por sección o por SO, y quién lo sube (decisiones 9 y 10) | Un paquete por sección con todos sus PI, y nadie marca «Subido al Portafolio» | Claudia León y la universidad |
| D-127 | Si se aceptan fotos y videos con alumnos (decisión 12) | Ninguna pieza de la plantilla general los pide | La universidad |
| D-128 | Si cada curso tiene criterios propios con su peso o basta la rúbrica general (enmienda del 2026-12-18) | Cerrada por Claudia León el 2026-12-18, sin criterios ni pesos: «Bastan las rúbricas de cada SO. Porque lo que estamos usando actualmente para medir es eso. El SO según el estadío asignado (inicial, refuerzo, logro).» La rúbrica general muestra la hoja del estadío de cada PI (AD-474) | Cerrada |
| D-129 | Qué es el tipo del instrumento de la cabecera de la rúbrica (enmienda del 2026-12-18) | La rúbrica no lleva tipo, porque `abet.instrumento` guarda solo el nombre | Claudia León |
| D-130 | A qué nivel de la rúbrica general (-1 y 1 a 5) corresponde el nivel 1 a 4 del profesor (enmienda del 2026-12-18) | Cerrada el 2026-12-18 a las 10:42 sin preguntarle a Claudia, porque la responden las rúbricas oficiales por estadío (SO1 a SO7, hojas Base, Inicial, Refuerzo y Logrado, que Jefferson compartió el 2026-12-02, fuera de git) y la guía de Ambiental (`ABET-ULIMA-Front/docs/capacitacion/guia_ambiental.md:119`, en `main`). La equivalencia es INICIAL 1→-1, 2→1, 3→2 y 4→3, REFUERZO n→n y LOGRADO n→n+1 (AD-473) | Cerrada |
| J-211 | El modelo de la propuesta, decisiones 1 a 4 (los trabajos quedan en Blackboard, el profesor ve los códigos de sus evaluados, los grupos no se guardan y «completo» quiere decir que el archivo está) | Lo recomendado, sin objeción de Jefferson el 2026-12-18 | Jefferson |
| J-212 | Tope por archivo en el navegador | 100 MB, porque la huella sin streaming sube la memoria unas tres veces el tamaño del archivo (`prueba_paquete_027/RESULTADOS.md`) | Jefferson |
| J-213 | Separador de `indice.csv` | Punto y coma desde el 2026-12-18. Excel para Mac con la región es_PE deja cada línea de `indice_coma.csv` en la columna A y separa en columnas la de `tildes_puntoycoma.csv`, y en Windows la región es-PE usa «;» como separador de listas. A las 11:08, `indice_puntoycoma.csv` completo abrió en 8 columnas y 12 filas, con las huellas de 64 caracteres como texto entero y las celdas vacías vacías (`notas_evidencias/prueba_excel_y_staging_2026-12-18.md`, fuera de git). Jefferson lo confirma en T940 | Jefferson |

## Decisiones del líder

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-455 | `permisos.puede_ver_evaluados()` con la semántica de `puede_subir()`, es decir el profesor asignado y la cuenta COORDINADOR con fila en `acceso.docente_seccion` dentro de su alcance. La coordinación sin esa fila recibe 403. Las rutas 32 y 33 la usan, y las dos anotan `evento=… usuario_id seccion_id carga_id` y cuentas, sin códigos, como `app/rutas/resumen_curso.py:376` | El crítico (DA-02) mostró que «la coordinación recibe 403» era falso para la que dicta (`app/permisos.py:223-230`), y una función propia evita abrir de más si `puede_subir()` cambia |
| AD-456 | Un evaluado es un alumno de la carga con al menos una medición CALIFICADO. La consulta vive una sola vez en `abet_carga/trabajos.py`, con el SO como filtro opcional, y la usan las rutas 32, 33 y 17. Q27 la repite en SQL y una prueba compara las dos. La pantalla, las cuentas y el paquete cubren la carga entera | El R-17 lista también a quien tiene todo SIN_EVIDENCIA (`abet_carga/r17.py:223-231`), y su trabajo no respalda ningún nivel. «CALIFICADO en todos los PI» dejaba fuera a quien tiene nivel. El paquete por SO depende de dónde va en el Portafolio (D-126), y el filtro queda listo para entonces |
| AD-457 | V1_23 con cuatro tablas inmutables y el esquema del crítico (`revisiones/critico_arquitectura.md` de `notas_spec027/`), sin `marca_portafolio` ni `huella_vector`, con `pieza_plantilla.rotulo` para la pantalla («Rúbrica» con tilde) y `pieza` en ASCII para los nombres. Enmendada el 2026-12-18 por AD-472. La migración siembra la plantilla general, versión 1, con «Trabajo» (pdf, doc y docx, obligatoria, LIBRE) y «Rubrica» (pdf, doc, docx y xlsx, no obligatoria, LIBRE). Las plantillas de cada curso entran después como datos desde el Windows | Dos tablas con `jsonb` admitían piezas inventadas y códigos, y una tabla hija mutable sin DELETE quedaba con filas viejas (crítico, DA-04). La plantilla general es la base de toda sección, así que va con la migración |
| AD-458 | La revisión se ata a `carga_id` y `plantilla_id`, de solo INSERT y sin huella. Todo reemplazo de la carga y toda plantilla nueva dejan la sección en REVISAR_DE_NUEVO | La huella de solo códigos no ve niveles cambiados (C-10 refutada por dos lentes) y la de códigos y niveles solo ahorra un clic en un caso raro, porque US-377 hace barato rehacer la asignación |
| AD-459 | La ruta 32 responde `seccion_id`, `periodo`, `asignatura` (`codigo` y `nombre`), `numero`, `carga_id`, `pi` (lista de `{so, pi}` en el orden del R-17), `evaluados` (lista de `{codigo, niveles}`), `plantilla` (`plantilla_id`, `version` y `piezas` con `orden`, `pieza`, `rotulo`, `tipos`, `obligatoria`, `modo` y `tope_bytes`) y `revision` (la última de la carga o `null`). La ruta 33 recibe `carga_id`, `plantilla_id`, `ligados`, `trabajos` y `piezas` (lista de `{orden, cuenta}`, una por pieza de la plantilla), con toda clave extra en 422, cada cuenta (`ligados`, `trabajos` y la de cada pieza) entre 0 y 5000, y `carga_id` y `plantilla_id` como enteros positivos que solo se guardan si son la carga PUBLICADA y la plantilla vigente (si no, el 409 de AD-460). La cuenta de una pieza es cuántos evaluados cubre un archivo de esa pieza, y no puede pasar de `ligados`, que no puede pasar de los evaluados que cuenta el servidor. `trabajos` no pasa de `ligados` y es 0 solo con `ligados` en 0. El servidor guarda `completa` cuando todos los evaluados están ligados y toda pieza obligatoria los cubre a todos, lo que con una pieza obligatoria o más es lo mismo que pedir solo lo segundo (precisado el 2026-12-18 tras la revisión de Codex, el informe `codex-3` del 2026-12-18 en `notas_spec027/revisiones/`, para que P14, la ruta 33 y `ck_revision_trabajos_completa` digan lo mismo también con una plantilla sin piezas obligatorias) | Con las cuentas hasta 5000, en ellas no cabe un código de ocho cifras (crítico, DA-09), y un identificador que no es el de la carga o la plantilla responde 409 sin guardar nada; los identificadores no llevan el tope porque crecen con los años. El servidor ya conoce los evaluados y no los recibe, y «completa» sale de una regla que el Front repite con la misma prueba |
| AD-460 | La ruta 33 abre la transacción en REPEATABLE READ, bloquea la carga con `SELECT estado FROM abet.carga WHERE carga_id = %s FOR SHARE` antes de insertar, repite una vez un 40001 con `_una_vez_mas`, cuya instantánea nueva ve el reemplazo y responde 409 `CARGA_REEMPLAZADA` con «El export de la sección cambió. Vuelva a abrir la pantalla.» y `reemplazada_por`. Un segundo 40001 seguido sube como error 500, igual que en BR-CARGA-03 y BR-MEJORA-06 (precisado el 2026-12-18 tras la revisión de Codex). Una carga que ya no es la PUBLICADA da el mismo 409, una plantilla que ya no es la vigente da 409 `PLANTILLA_CAMBIADA` con «La plantilla del curso cambió. Vuelva a abrir la pantalla.», y una carga sin evaluados da 409 `SIN_EVALUADOS` con «La sección no tiene alumnos evaluados.» | Sin el bloqueo, una revisión puede quedar atada a una carga que se reemplazó en el mismo instante (riesgo 1 del crítico) |
| AD-461 | `@zip.js/zip.js` 2.25.1 exacta, publicada el 2026-11-29, sin dependencias y con licencia BSD-3-Clause, cargada con `import()` solo en P14. ADR-016 del Front explica por qué el paquete de trabajos se arma en el navegador, a diferencia del .zip de los R-17 (ADR-012, líneas 26 y 27) | La prueba técnica pasó 33 de 33 con ella, y las versiones 2.26.0 y 2.27.0, del 2026-12-14, no cumplen la regla de 14 días de antigüedad |
| AD-462 | Los grupos se numeran por el menor código de sus integrantes, con G1 para el menor. Un archivo con un solo código se nombra por el código. Dos archivos de la misma pieza y el mismo grupo o alumno llevan `_2`, `_3` y así, en el orden de su huella. La extensión va en minúsculas y la pieza en ASCII | Un número por el orden en pantalla cambia entre sesiones y deja nombres distintos o duplicados en el Portafolio (crítico, DA-07) |
| AD-463 | `indice.csv` es un formato para la máquina, en UTF-8 con BOM y sin la línea `sep=`, con las columnas `seccion`, `carga`, `codigo`, `grupo`, `archivos`, una `nivel_PI_<pi>` por PI en el orden del R-17, `estado` y `huellas`, con los archivos y las huellas separados por « \| ». La recuperación detecta el separador por el encabezado, completa los códigos con ceros hasta ocho cifras y tolera las comillas que agrega Excel | Si Excel vuelve a guardar el CSV, cambia el separador y quita el cero inicial, y la línea `sep=` hace que Excel ignore el BOM (crítico, DA-06) |
| AD-464 | La huella es SHA-256 con Web Crypto, sin streaming, y el tope de J-212 se aplica antes de leer el archivo | `crypto.subtle.digest` necesita el archivo entero en memoria, y con 100 MB de entrada la prueba midió de 340 a 514 MB de memoria |
| AD-465 | `trabajos` de la ruta 17 es `{estado, evaluados, ligados}` o `null`. Sin carga PUBLICADA va `null`. Con carga PUBLICADA y sin revisión de ninguna carga de la sección es SIN_REVISAR, con `ligados` en `null`. Con la última revisión sobre la carga PUBLICADA y la plantilla vigente es COMPLETO o INCOMPLETO, según `completa`. Con revisiones solo de cargas anteriores o de otra plantilla es REVISAR_DE_NUEVO, con `ligados` en `null`. `evaluados` es siempre la cuenta de la carga PUBLICADA. P7 lo escribe como texto dentro de la lista (`src/pantallas/Avance.tsx:241`), sin columna | La coordinación necesita distinguir «nadie empezó» de «hay que rehacerlo», y P7 es una lista, no una tabla (lente de necesidad, C-09) |
| AD-466 | El botón va en la tarjeta de P2, después de los de hoy, como botón secundario, y P14 no es un quinto paso | Un quinto paso toca 13 archivos del Front y 6 `.feature` y choca con la entrega 2 de la spec 025 (DA-11) |
| AD-467 | La sección de las rutas 32 y 33 del contrato declara una excepción explícita a `docs/03-api/contrato.md:618` («Ninguna respuesta trae códigos…») y a `:91`, válida solo para la ruta 32 y solo para la cuenta de AD-455. Las demás prohibiciones de códigos, cada una sobre su ruta (BR-AVANCE-04, BR-CARGA-07, BR-CARGA-08, BR-RESULTADOS-18, BR-MEJORA-10 y BR-MEJORA-26), no cambian | Es la primera ruta JSON con códigos, y la excepción tiene que leerse en el mismo lugar que la regla |
| AD-469 | Desde la enmienda del 2026-12-18, cada elemento de `pi` de la ruta 32 suma `descripcion`, `instrumento` y `descripcion_instrumento`, los del R-17 de la carga y en `null` si el plan no los tiene, y `descriptores`, la lista de `{nivel, descriptor}` de `abet.rubrica_nivel` del `pi_id` de la carga, en orden de nivel y vacía sin filas. Las consultas salen de `abet_carga/r17.py:169` y de `abet_carga/rubrica.py`, sin copiarlas, y un PI de otra carrera con el mismo código no aporta descriptores. Desde las 10:42 del mismo día suma `estadio`, con INICIAL, REFUERZO o LOGRADO desde `abet.asignatura_competencia` y `abet.competencia_so` del catálogo vigente de la carrera de la carga en el periodo, la misma unión de `abet_carga/resultados.py:316`, y en `null` si la asignatura no tiene estadío para el SO del PI o tiene más de uno. Ninguna clave trae códigos, y la lista cerrada de cada `pi` pasa de dos claves a siete | La rúbrica se arma en el navegador y necesita esos textos sin una ruta nueva. La consulta de la spec 024 une los planes de varias carreras, así que acotarla al `pi_id` de la carga evita descriptores de otro catálogo (auditoría de Codex del 2026-12-18, DA-15). |
| AD-470 | P14 escribe cada rúbrica como un .xlsx mínimo con zip.js, con `[Content_Types].xml`, `_rels/.rels`, `xl/workbook.xml`, `xl/_rels/workbook.xml.rels` y una hoja con celdas `inlineStr`, XML escapado y los códigos como texto. Cada trabajo, con el nombre de AD-462, lleva `<sección>/<sección>_G<n>_Rubrica_de_medicion.xlsx` o `<sección>/<sección>_<código>_Rubrica_de_medicion.xlsx`, con la hoja «Rúbrica de medición» (asignatura, semestre, sección, una tabla de PI con SO, PI, descripción, estadío, instrumento y descripción del instrumento, y una tabla con el código y, por PI, el nivel y su descriptor, de sus evaluados). El paquete lleva una sola `<sección>/<sección>_Rubrica_general.xlsx` con la hoja «Rúbrica general» y las columnas de `abet_carga/rubrica.py`, siempre presente, con la columna «Estadío» desde AD-474 | zip.js ya está en P14 y una biblioteca de Excel sumaría peso y otra revisión de dependencias. Una rúbrica general por paquete evita repetir todos los descriptores en cada trabajo (auditoría de Codex, DA-16). Hasta las 10:42 del 2026-12-18 el nivel y el descriptor iban separados, porque D-130 seguía abierta |
| AD-471 | Las rúbricas son derivadas. `indice.csv` suma la columna `rubricas` con las rúbricas de medición de los trabajos del evaluado, separadas por « \| », sin huella, porque cada descarga las vuelve a armar. No cuentan en la ruta 33 ni en «completa». Ninguna `pieza` de una plantilla empieza con «Rubrica» (restricción CHECK de V1_23), y P14 rechaza al leer un archivo cuyo nombre termina en `_Rubrica_de_medicion.xlsx` o `_Rubrica_general.xlsx`, con «La arma el sistema al descargar.» | Mezclar derivados con originales hacía que la recuperación intentara asignarlos, inflaba las cuentas y podía chocar con una pieza llamada «Rubrica» (auditoría de Codex, DA-18) |
| AD-472 | La plantilla general de V1_23, todavía sin aplicar en ninguna base de Neon, siembra una sola pieza, «Trabajo». Si D-123 vuelve a la opción del profesor, la pieza vuelve como una versión 2 de la plantilla general, con otro nombre que no empiece con «Rubrica», y las rúbricas del sistema se retiran del paquete | El profesor ya no sube la rúbrica con el valor provisional de D-123. Como V1_23 no está publicada, cambiar su siembra no deja revisiones viejas en REVISAR_DE_NUEVO (auditoría de Codex, DA-17) |
| AD-473 | Desde las 10:42 del 2026-12-18, la rúbrica de medición pone junto a cada nivel el descriptor del nivel base que le corresponde en la hoja del estadío del PI, con INICIAL 1→-1, 2→1, 3→2 y 4→3, REFUERZO n→n y LOGRADO n→n+1, tomado de `descriptores`. Queda vacío si el nivel es `null`, si `estadio` es `null` o si no hay descriptor de ese nivel base. La equivalencia vive en una sola función del Front con su prueba de los seis casos de `rubrica_de_medicion.feature`, y la columna «Estadío» de la tabla de PI dice «Inicial», «Refuerzo» o «Logrado» | Cada hoja por estadío de las rúbricas oficiales SO1 a SO7 copia las celdas de la hoja Base con ese desplazamiento, comprobado celda por celda en los siete libros y en los 17 PI (la sesión «Evidencias por alumno para ABET» y una lectura propia de los libros con openpyxl). Con el descriptor al lado, el acreditador lee qué significa el nivel sin buscarlo en la rúbrica general |
| AD-474 | Desde las 11:10 del 2026-12-18, con D-128 cerrada, la rúbrica general trae por cada PI con estadío sus cuatro niveles, del 1 al 4, cada uno con el descriptor del nivel base que le da AD-473, y la columna «Estadío» con «Inicial», «Refuerzo» o «Logrado». Un PI con `estadio` en `null` trae los niveles de la Base (-1 y 1 a 5) en orden, con «Estadío» vacío, y un PI sin descriptores, una sola fila con el nivel vacío y «Sin rúbrica en el sistema». Un nivel cuyo nivel base no tiene descriptor deja vacío el descriptor | Claudia León cerró D-128: lo que se usa para medir es la rúbrica de cada SO en la hoja del estadío asignado. En SO1 a SO7 esa hoja tiene cuatro niveles, «No Satisfactorio», «En Proceso», «Satisfactorio» y «Sobresaliente» (hojas «Inicial», «Refuerzo» y «Logrado» de SO1.xlsx a SO7.xlsx, leídas con openpyxl fuera de git; sus 204 celdas, 17 PI por 3 estadíos y 4 niveles, son iguales a las de la Base con la equivalencia de AD-473), con las celdas de la Base desplazadas. Los nombres de los niveles no van, porque `abet.rubrica_nivel` guarda solo el número y el descriptor. La Base queda para el PI sin estadío, que no tiene otra hoja |
| AD-475 | Desde la enmienda del 2026-12-18 23:37, Cálculo III (450046) tiene en 2026-2 su propia plantilla, versión 1, con una sola pieza, «Paper» (rótulo «Paper», tipos `pdf`, `doc` y `docx`, obligatoria y en modo `ALUMNO`, sin `tope_bytes`). La carga el guion de datos `db/datos/plantilla_trabajos_450046_2026_2.sql`, que el dueño corre desde el Windows, en la rama develop de Neon con T933 y en la principal con T941. El guion se puede repetir, porque inserta la plantilla y su pieza solo si faltan, y en la misma transacción comprueba que la vigente de 450046 en 2026-2 sea esa versión 1 del par con la sola pieza y todos sus atributos, y lo deshace todo ante cualquier diferencia, como una versión 1 con otra pieza o una versión 2 que ya manda. Al terminar informa cuántas secciones de 450046 en 2026-2 tienen su última revisión con otra plantilla y pasan a «Revisar de nuevo» (AD-458). T933 y T941 corren el guion solo si esa cuenta es 0 en la lectura previa, y las revisiones anteriores se conservan, porque las tablas de revisión son de solo INSERT | Claudia León confirmó la pieza el 2026-12-18 a las 09:49 («En Cálculo III de Ambiental la evidencia es un paper, y es individual»). La plantilla va atada al periodo y no a la asignatura sin periodo, porque la respuesta cubre 2026-2 y otro periodo vuelve a la general por el orden de BR-TRABAJOS-03. La rama develop no tenía revisiones a las 23:40 y la principal todavía no tiene V1_23, así que ninguna revisión pasaba a «Revisar de nuevo», y la condición de T933 y T941 lo exige en cada base al momento de la carga (crítico de Codex, que puso en CAMBIAR la idempotencia y el efecto sobre las revisiones). Un guion de datos, y no una migración, deja la carga fuera de Flyway como las demás plantillas de un curso, que llegan cuando su coordinación responde |
| AD-468 | Las ramas llevan el mismo nombre en los dos repos. El PR de esta spec y los del código se abren después de que entren los PR de la spec 026, y antes de abrirlos cada rama trae `develop` con un merge, sin cambiar nada del tablero, y corre la suite completa. La rama del Front con el contrato se fusiona antes que la del Back | La CI del Back clona la rama del Front que se llama igual o `develop` (`.github/workflows/ci.yml:87-97`), y el PR #172 del Front toca `docs/03-api/contrato.md`, `src/App.tsx` y `tests/pantallas/Avance.test.tsx` |

## Decisiones que esta spec cierra o enmienda

- `docs/03-api/contrato.md:618` y `:91` del Front reciben la excepción fechada de AD-467.
- BR-AVANCE-04 suma un cambio fechado con el campo `trabajos`, sin códigos.
- El ADR-012 del Front sigue para el .zip de los R-17, y ADR-016 cubre el paquete de trabajos.
- La propuesta v4 (`notas_evidencias/propuesta.md`, fuera de los repos) decía «CALIFICADO en todos los PI» y V1_22, y queda reemplazada por AD-456 y V1_23.
- Enmienda del 2026-12-18 10:22, por la respuesta de Claudia sobre D-123. La pieza «Rúbrica» de la plantilla general (AD-457) y la respuesta a «¿La rúbrica de medición es obligatoria?» quedan reemplazadas por US-380 y AD-469 a AD-472, auditadas por Codex en `notas_spec027/revisiones/` (necesidad SOBREVIVE, tamaño PARTIR y verificabilidad CORREGIR, con DA-15 a DA-18 en CAMBIAR y sus alternativas aplicadas).
- Enmienda del 2026-12-18 23:37, por la respuesta de Claudia del 09:49 sobre D-124. D-124 daba por confirmada la plantilla de Cálculo III y «Fuera de alcance» la dejaba esperando a su coordinación. AD-475 resuelve esa contradicción con la carga de la plantilla en 2026-2, y «Fuera de alcance» queda con PINS y Química Ambiental. Codex la criticó en solo lectura, con su informe copiado en `notas_spec027/revisiones/`, y dejó AD-475 en SE_SOSTIENE, con la idempotencia y el efecto sobre las revisiones en CAMBIAR y sus alternativas aplicadas.

## Fuera de alcance

- La marca «Subido al Portafolio» (C-08) y el aviso del cierre de Blackboard (C-13), que esperan a D-125 y D-126.
- La huella del vector de códigos y niveles para conservar una revisión tras un reemplazo (DA-03 del crítico).
- Los criterios con peso y el tipo del instrumento (D-128 y D-129). D-128 se cerró el 2026-12-18 sin criterios ni pesos, así que solo el tipo espera (D-129). Hasta la enmienda del 2026-12-18 esta línea dejaba fuera toda la rúbrica armada por el sistema, y hasta las 10:42 de ese día también la unión del nivel con su descriptor (D-130, cerrada).
- Los exámenes escaneados de Cálculo II, Cálculo III y Ecuaciones Diferenciales de Industrial, que Claudia averigua desde el 2026-12-18 09:50.
- La lectura de portadas para proponer la asignación.
- Las plantillas reales de PINS y Química Ambiental, que entran como datos cuando su coordinación las confirme (D-124). Hasta la enmienda del 2026-12-18 23:37 esta línea nombraba también Cálculo III, que Claudia León confirmó a las 09:49 y entra con AD-475.
- El paquete por SO (D-126).
- El tope propio de una pieza (`tope_bytes`). Ninguna plantilla lo trae, y P14 aplica a todo archivo el tope de J-212 (precisado el 2026-12-18 tras la revisión de Codex).
