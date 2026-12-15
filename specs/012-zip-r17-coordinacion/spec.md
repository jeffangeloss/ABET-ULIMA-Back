# Feature Specification: Descarga de los R-17 del curso en un .zip para la coordinación

**Feature Branch**: `docs/012-zip-r17-coordinacion` del Back (PR a `develop`), con el contrato en el Front y la implementación en `feat/012-zip-r17-coordinacion` después de la aprobación
**Created**: 2026-11-30
**Status**: Aprobada por Jefferson el 2026-12-02 («Apruebo la 012»), con D-61 a D-65 y J-78 a J-80 en sus valores provisionales y J-81 cerrada. Enmendada el 2026-12-15 con el formato del Portafolio de Medición de Claudia León, que cierra D-62 (sección «Enmienda del 2026-12-15»)
**Input**: «Spec de la descarga de los R-17 en .zip para la coordinación. No depende de Blackboard. Sus decisiones abiertas: el .zip va por curso o por carrera, y los nombres de las carpetas salen del Portafolio de Medición» (`Entregables/ESTADO_BLACKBOARD_2026-11-30.md`, fuera del repositorio), elegida por Jefferson con «Spec del .zip» el 2026-11-30

## Épica

> **EP-12. Los R-17 del curso en un .zip para el Portafolio de Medición (propuesta).** Claudia León, de la coordinación de Ambiental, pide que cada R-17 llegue a una carpeta del repositorio de los cursos de coordinación, que es la Colección de contenido institucional de Blackboard, en la carpeta «Portafolio de Medición». Hoy la Secretaría Académica crea una carpeta por profesor y sección, y cada profesor sube ahí su archivo a mano. La API REST pública de Blackboard solo lee la Colección y WebDAV exige contraseñas, que el proyecto no guarda, así que el sistema no puede escribir en ella. La vía que queda es un .zip con la estructura de carpetas lista, que la coordinación sube una vez con «Cargar paquete ZIP». Esta épica lleva al sistema la descarga de ese .zip por curso y periodo, le dice a la coordinación qué secciones todavía no tienen R-17 y dónde subir el archivo, y retoma la ruta 19 que el contrato reservó para este archivo (J-55 de la spec 008).

Convenciones de esta spec. Todos los datos de los escenarios son inventados. Los estudiantes son del rango 99000001 a 99000055 de las pruebas, los correos son del dominio reservado `example.invalid` y los profesores se llaman «Profesor Inventado» seguido de palabras con letras (AD-61 de la spec 010). La base de los escenarios es la siembra de Química de la spec 008 (`db/datos/quimica_2026_1_inventado.sql`), con la 701 a la 704 de 5643 en 2026-1, `docente701@example.invalid` a `docente703@example.invalid`, la 704 sin profesor y la coordinación del curso `coordinador.quimica@example.invalid`, más las cargas publicadas que arma el arnés con `publicar_seccion_de_quimica()`. Ningún .zip generado entra a git.

Prefijos e identificadores. La épica continúa la numeración (EP-12). Las historias siguen desde US-109, porque la spec 011 (PR #64, abierto) termina en US-108. Las decisiones de la carrera van desde D-61 y las de Jefferson desde J-78, porque la spec 011 llega a D-60 y a J-77. Las decisiones del crítico siguen desde AD-120. La ruta es la 19, reservada en la §15 del contrato del Front para este archivo, y vive en una §18 nueva del contrato. Las reglas nuevas son BR-R17-15 y BR-R17-16 de la spec viva `r17` y BR-AVANCE-06 de la spec viva `avance` (propuestas), y el registro de la decisión es ADR-012 del Front. Esta spec no necesita migraciones.

Una aclaración de numeración. El estado del 2026-11-30 llama D-42 a la decisión de entregar el .zip por curso o por carrera, pero en `develop` D-42 es la decisión de la spec 005 sobre el estado PROPUESTA de la mejora (`specs/features/mejora/mejora.spec.md`), así que esa decisión es aquí D-61.

Siglas y términos. Las de las specs 001 a 011 valen aquí. La «Colección» es la Colección de contenido institucional de Blackboard (Content Collection), donde viven los repositorios de los cursos de coordinación. El «Portafolio de Medición» es la carpeta de la Colección que Claudia León nombra como destino de los R-17. «Cargar paquete ZIP» es la acción del selector de la Colección que descomprime un .zip en la carpeta donde el usuario está parado. Un «R-17 listo» es el de una sección cuya carga PUBLICADA genera el R-17 sin error, que hoy exige la declaración vigente (BR-R17-12) y caber en la plantilla (BR-R17-08).

Los escenarios viven en `specs/012-zip-r17-coordinacion/aceptacion/`, en español (`# language: es`), en cuatro archivos. `descarga_del_zip.feature` contiene US-109, `carpetas_del_zip.feature` US-110, `r17_listo_en_el_avance.feature` US-111 y `pantalla_zip_en_p7.feature` US-112. La revisión por refutación está en `revision-historias.md`.

## Lo comprobado en Staging

El 2026-11-26 Jefferson sube en el ambiente Staging de la ULima (curso Pro_ABET_C01, vista Ultra, Learn 4001.7) un .zip de prueba con tres carpetas anidadas y solo datos inventados, que vive fuera del repositorio en `Entregables/prueba_zip_staging/`.

- «Cargar paquete ZIP» crea las carpetas anidadas del .zip y conserva las tildes de los nombres guardados en UTF-8.
- Al subir el mismo .zip otra vez con la casilla «sobrescribir el archivo existente con el mismo nombre», el contenido se fusiona y los archivos de igual nombre se reemplazan, sin duplicar carpetas.
- El .zip se descomprime en la carpeta donde el usuario está parado, así que una subida hecha dentro de otra carpeta crea ahí una copia anidada.
- Quedan sin verificar los permisos que heredan las carpetas creadas por el .zip y el borrado de un archivo dentro de ellas (D-65 y T005).

El 2026-12-15 Claude sube, con la sesión de Jefferson en Staging (Pro_ABET_C01, Learn 4001.9), el .zip de 5643 que guarda el humo del Front, con datos inventados, dentro de «Prueba ZIP 2026-12-15/5643 QUÍMICA GENERAL», que ya tiene la carpeta «701» (T080). El Blackboard oficial corre 4001.7 ese día. La copia del .zip, las capturas y el resultado viven fuera del repositorio en `Entregables/prueba_zip_staging/enmienda_2026-12-15/`.

- En 4001.9 la opción está en el menú «Cargar» y se llama «Cargar y descomprimir». Su página dice «Cargue un archivo ZIP y descomprima el contenido en esta carpeta».
- `701/` y `702/` quedan directo dentro de la carpeta del curso, cada una con su R-17 y los mismos bytes que en el .zip, sin carpeta extra ni copia «(1)».
- Una segunda subida con la casilla de sobrescribir marcada reemplaza los dos archivos y no duplica carpetas.

## Clarifications

### Enmienda del 2026-12-15, el .zip con el formato del Portafolio

Pedido de Jefferson del 2026-12-15, a partir del correo «Zip R17 Prueba» de Claudia León del 2026-12-14 y de sus cuatro capturas del Portafolio de Medición de Industrial. El pedido dice «Cuando el coodinador de curso decida descargar el ZIP a para subirlo tiene que contener a las secciones. Primero tengo una duda, podemos hacer que el ZIP principalmente cuando se descargue tenga el nombre del curso en MAYUSCULA como el formato que adjuntó en capturas claudia, pero cuando se suba el zip al content este prácticamente explote y dentro ya se coloquen las secciones? lo menciono porque los profesores solo tendrán acceso de lectura y escritura dentro de la carpeta en mayúscula, lo que les suele demorar es organizar todas las carpetas.» La captura 4 muestra, dentro de la carpeta «560073 PROYECTO DE INGENIERÍA APLICADA II(1)», las secciones 1003 a 1015 solo con su número. La revisión de la enmienda está en `revision-historias.md`, sección «Enmienda del 2026-12-15».

- Q: ¿Qué estructura trae el .zip? → A: La del interior de la carpeta del curso en el Portafolio. El .zip ya no lleva la carpeta del periodo ni la del curso, y su raíz trae una carpeta por sección, nombrada solo con su número, con su R-17 dentro, como `410/R017_450002_410_2026-2_PROVISIONAL.xlsx`. La coordinación entra a la carpeta del curso y lo sube ahí con «Cargar paquete ZIP», que lo descomprime en la carpeta donde está parada, así que cada sección queda directo dentro de la carpeta del curso. La enmienda cierra D-62 con la captura 4 (AD-387 y AD-388).
- Q: ¿Cómo se llama el archivo? → A: Como la carpeta del curso, con el código y el nombre de la asignatura en mayúsculas, por ejemplo «450002 PRINCIPIOS DE INGENIERÍA SOSTENIBLE.zip». El nombre sale de `abet.asignatura.nombre` con la limpieza de FR-005, después `str.upper()`, otra vez NFC y al final el corte a 100 caracteres, porque `upper()` puede alargar el texto, como la «ß», que pasa a «SS». El «(1)» que la captura 3 muestra al final de una carpeta de Industrial no se reproduce (AD-386).
- Q: ¿Cómo llega un nombre con tildes al navegador? → A: Con `filename*=UTF-8''` y el nombre codificado según RFC 5987, porque Starlette escribe las cabeceras en latin-1 y una letra fuera de latin-1 daría un 500. `filename` sigue con `R017_CODIGO_AAAA-C.zip`, solo ASCII, como respaldo. El Front prefiere `filename*`, lo valida con una lista cerrada de caracteres y, si no cumple, usa `filename` o el respaldo de siempre (J-193 y AD-390).
- Q: ¿Entran el R-18, la encuesta, el plan de mejora o las rúbricas? → A: No en esta enmienda. El R-18 sigue con su propio botón (ruta 22), y el correo nombra su carpeta «Reporte de Nivel de Cumplimiento del SO (R18)» mientras la captura 4 dice «Reporte de Nivel de Cumplimiento del PI (R18)», así que una carpeta con el nombre equivocado dejaría una hermana de la que ya existe. Las carpetas de la encuesta, del plan de mejora y de las rúbricas ya existen en la captura 4 con fechas anteriores a las secciones, el sistema no guarda esos archivos y nadie probó que «Cargar paquete ZIP» cree carpetas vacías. Las dos preguntas van a Claudia en D-116 (AD-389 y AD-392).
- Q: ¿Qué hace un curso que mide dos SO, como 450002 con SO4 y SO5? → A: El R-17 de cada sección trae todos los PI de todos los SO de la carga, así que el mismo .zip sirve en la carpeta del curso de cada SO, valor provisional de D-117 hasta que Claudia diga si necesita un .zip por SO.
- Q: ¿Qué falta comprobar en Staging? → A: Que un .zip sin carpeta raíz, subido dentro de una carpeta de curso que ya tiene la carpeta «410», deje las secciones directo dentro de ella, fusione con la casilla de sobrescribir y no cree una copia con «(1)» (T080, de Jefferson). Hasta esa prueba, AD-387 se apoya en la prueba del 2026-11-26 y en la documentación de Anthology, que dice que el paquete se descomprime en la carpeta elegida.

### Cierre del 2026-12-15 de D-116 y D-117 (spec 024)

Claudia León pidió el 2026-12-15 que el Portafolio de Medición se guarde como Ciclo / SO# / Curso, sin carpeta por PI, y que un curso que mide dos SO reciba un .zip por SO con las secciones y su R-17, la carpeta del R-18, la de Rúbricas y las de la Encuesta y del Plan de Mejora. La spec `024-entregables-por-so` toma ese pedido y cierra D-116 y D-117. Las filas de las dos decisiones en «Decisiones abiertas» quedan sin cambios, como registro de la propuesta de entonces.

- Q: ¿Cómo queda D-117? → A: Un .zip por SO. Con el parámetro `so`, la ruta 19 entrega el .zip de un SO con el R-17 de cada sección reducido a los PI de ese SO (FR-231 a FR-237 de la 024), y P7 ofrece un botón «Descargar el .zip del SO {n}» por cada SO del curso (FR-253 de la 024).
- Q: ¿Cómo queda D-116? → A: El .zip de un SO trae el R-18 del SO cuando la ruta 22 lo entregaría y responde `X-ABET-R18` con el resultado (FR-247 y FR-248 de la 024). Trae además la rúbrica general del SO en «Rúbricas» y un `LEAME.txt` en las carpetas de la encuesta y del plan de mejora, porque Blackboard no crea carpetas vacías (FR-239, FR-240, FR-249 y FR-250 de la 024). Los nombres de las cuatro carpetas siguen provisionales hasta D-118 de la 024.
- Q: ¿Qué pasa sin `so`? → A: Las rutas 7, 19 y 22 responden igual que en la 0.17.0 (FR-230 de la 024), así que los escenarios de esta spec siguen vigentes para un Back sin el parámetro y para el botón de P7 frente a una ruta 17 sin el campo `so`.

### Session 2026-11-30

- P. ¿El .zip va por curso o por carrera? → R. Por curso y periodo mientras D-61 siga abierta, con `asignatura` obligatoria como en la ruta 20. Un curso como Química General, con unas 18 secciones de unos 30 KB, da un .zip cercano a 0,55 MB, y una carrera de unas 150 secciones se acerca a los 4,5 MB que una función de Vercel entrega como cuerpo de respuesta (AD-121).
- P. ¿De dónde salen los nombres de las carpetas? → R. De la estructura real del Portafolio de Medición, que todavía no llega (D-62). Mientras tanto el .zip usa `AAAA-C/CODIGO Nombre de la asignatura/Sección NNN/` y no lleva nombres de personas en las rutas.
- P. ¿Cómo sabe la coordinación qué secciones faltan? → R. Por la ruta 17, que suma a cada sección si su R-17 está listo y, si no, por qué (US-111). El .zip no lleva un archivo con esa lista, porque terminaría subido a la Colección (AD-124).
- P. ¿Entran los R-17 provisionales? → R. Sí, con su sufijo `_PROVISIONAL`, porque hoy todos los conjuntos de reglas están en BORRADOR y sin ellos el .zip quedaría vacío. P7 avisa que, al publicarse el definitivo, el provisional sigue en Blackboard y se borra a mano (D-64).

## User Scenarios & Testing *(mandatory)*

### US-109: La coordinación del curso descarga en un .zip los R-17 listos de su curso (Priority: P1)

Como coordinación de un curso, quiero descargar en un solo .zip los R-17 listos de las secciones de mi curso en un periodo, para subirlos una sola vez al Portafolio de Medición en lugar de descargar y subir cada sección por separado.

**Why this priority**: es el pedido de Claudia León y la única vía sin contraseñas para que los R-17 lleguen a la Colección, porque la API pública de Blackboard no escribe en ella.

**Independent Test**: con la siembra de Química, la 701 y la 702 publicadas y declaradas y la 703 publicada sin declaración, la ruta 19 entrega un .zip con dos R-17 y sin la 703 ni la 704.

**Acceptance Scenarios**: `aceptacion/descarga_del_zip.feature`.

1. **Given** la 701 y la 702 de 5643 en 2026-1 con su R-17 listo, **When** `coordinador.quimica@example.invalid` pide `GET /api/resumen-curso/r17.zip?periodo=2026-1&asignatura=5643`, **Then** la respuesta es 200 con `application/zip`, el nombre «5643 QUÍMICA GENERAL.zip» (enmienda del 2026-12-15, antes `R017_5643_2026-1.zip`) y dos entradas, una por sección.
2. **Given** la 703 con carga PUBLICADA sin declaración y la 704 sin carga, **When** la coordinación pide el .zip, **Then** ninguna de las dos aparece y la respuesta sigue siendo 200.
3. **Given** ninguna sección del curso con R-17 listo, o un curso fuera del alcance, **When** la coordinación pide el .zip, **Then** la respuesta es 409 con «Ninguna sección del curso tiene R-17 listo en el periodo.» (propuesta), sin distinguir los dos casos.
4. **Given** una cuenta PROFESOR o una petición sin sesión, **When** pide el .zip, **Then** recibe 403 `SOLO_COORDINACION` o 401, antes de leer la base.

---

### US-110: El .zip trae la estructura de carpetas del Portafolio y nombres seguros (Priority: P1)

Como coordinación, quiero que el .zip traiga en su raíz una carpeta por sección con nombres estables, como el interior de la carpeta del curso en el Portafolio, para que «Cargar paquete ZIP» cree las mismas carpetas cada vez y una nueva subida reemplace solo los archivos de igual nombre. Enmienda del 2026-12-15, antes una carpeta por periodo, curso y sección.

**Why this priority**: sin una estructura fija, cada subida crea ramas nuevas en la Colección que alguien debe ordenar a mano, que es el trabajo que la épica quiere quitar.

**Independent Test**: la función que arma las rutas de las entradas, probada sin base, da `701/R017_5643_701_2026-1_PROVISIONAL.xlsx`, y la que arma el nombre del .zip da «5643 QUÍMICA GENERAL.zip» y limpia los caracteres que un nombre de archivo no admite (enmienda del 2026-12-15).

**Acceptance Scenarios**: `aceptacion/carpetas_del_zip.feature`.

1. **Given** la 701 de 5643 en 2026-1 con un R-17 provisional, **When** se arma su entrada, **Then** la ruta es `701/R017_5643_701_2026-1_PROVISIONAL.xlsx` (enmienda del 2026-12-15, antes `2026-1/5643 Química General/Sección 701/…`), con el nombre del archivo igual al de la ruta 7.
2. **Given** una asignatura cuyo nombre trae «/», «:» u otro carácter que una carpeta no admite, **When** se arma el nombre del .zip, **Then** cada uno se cambia por un espacio, el nombre va en mayúsculas y no queda ninguna barra ni ningún punto o espacio antes de «.zip» (enmienda del 2026-12-15, antes la carpeta del curso).
3. **Given** dos descargas del mismo curso y periodo, **When** se comparan sus entradas, **Then** traen los mismos nombres en el mismo orden, aunque sus bytes difieran por la hora que openpyxl escribe en cada libro.

---

### US-111: La ruta 17 dice si el R-17 de cada sección está listo (Priority: P1)

Como coordinación, quiero ver en el avance del registro qué secciones tienen su R-17 listo y por qué las demás no, para saber antes de descargar qué falta pedirle a cada profesor.

**Why this priority**: P7 hoy cuenta una sección PUBLICADA sin declaración como lista, pero su R-17 no sale ni en la ruta 7 ni en el .zip. Sin esta historia, la pantalla y el .zip se contradicen.

**Independent Test**: con la 701 declarada, la 703 sin declaración y la 704 sin carga, la ruta 17 trae `r17.listo` verdadero en la 701 y falso con `DECLARACION_PENDIENTE` y `SIN_CARGA_PUBLICADA` en las otras dos.

**Acceptance Scenarios**: `aceptacion/r17_listo_en_el_avance.feature`.

1. **Given** la 701 con su R-17 listo, **When** la coordinación pide la ruta 17 de 2026-1, **Then** la 701 trae `r17` con `listo` verdadero y `motivo` nulo.
2. **Given** la 703 publicada sin declaración, **When** la coordinación pide la ruta 17, **Then** la 703 trae `listo` falso y `motivo` `DECLARACION_PENDIENTE`.
3. **Given** una sección cuya carga supera la plantilla, **When** la coordinación pide la ruta 17, **Then** trae `motivo` `SUPERA_PLANTILLA`.
4. **Given** las mismas secciones, **When** se piden la ruta 17 y la ruta 19, **Then** el .zip trae exactamente las secciones con `listo` verdadero.

---

### US-112: P7 ofrece el .zip y dice dónde subirlo (Priority: P1)

Como coordinación, quiero un botón en el avance del registro que descargue el .zip del curso y me diga en qué carpeta y cómo subirlo, para no crear copias anidadas en la Colección.

**Why this priority**: el .zip se descomprime donde uno está parado, así que una subida en la carpeta equivocada deja una copia que hay que borrar a mano, como pasó en la prueba de Staging.

**Independent Test**: Vitest monta P7 con la respuesta de la ruta 17 y comprueba el botón por curso, el conteo «N de M secciones con R-17 listo.», las instrucciones de subida y la franja de los provisionales. El humo con Playwright descarga el .zip en el clúster desechable.

**Acceptance Scenarios**: `aceptacion/pantalla_zip_en_p7.feature`.

1. **Given** la coordinación del curso en P7 con 2 de 4 secciones con R-17 listo, **When** mira el bloque de 5643, **Then** ve «2 de 4 secciones con R-17 listo.» y el botón «Descargar los R-17 del curso (.zip)».
2. **Given** el botón pulsado, **When** la ruta 19 responde, **Then** el navegador guarda «5643 QUÍMICA GENERAL.zip» (enmienda del 2026-12-15, antes `R017_5643_2026-1.zip`), y mientras espera el botón queda deshabilitado con «Preparando el .zip…».
3. **Given** cualquier curso, **When** se muestra el botón, **Then** P7 dice que el .zip se sube en el Portafolio de Medición, dentro de la carpeta del curso de ese periodo que lleva el mismo nombre del .zip, entrando primero a esa carpeta, con «Cargar paquete ZIP», o «Cargar» y luego «Cargar y descomprimir» en la versión nueva de Blackboard, y la casilla de sobrescribir marcada (enmienda del 2026-12-15, antes en el Portafolio del curso de coordinación).
4. **Given** un .zip con R-17 provisionales, **When** se muestra el botón, **Then** P7 avisa que el archivo `_PROVISIONAL` queda en Blackboard al publicarse el definitivo y se borra a mano.
5. **Given** un curso sin R-17 listo, **When** se muestra el bloque, **Then** el botón no aparece y P7 dice «Ninguna sección del curso tiene R-17 listo.».

---

### Edge Cases

- Una carga REEMPLAZADA no entra, porque solo cuenta la carga PUBLICADA de cada sección (`uq_carga_publicada_por_seccion`). Su sucesora genera un R-17 con el mismo nombre, así que la nueva subida lo sobrescribe.
- Una sección con varios profesores lleva una sola carpeta, porque la carpeta se nombra por la sección y no por los profesores (D-62). Los nombres de los profesores siguen solo en D10 del R-17 (BR-R17-14).
- Un R-17 definitivo, con un conjunto de reglas aprobado, se llama sin `_PROVISIONAL`, así que no sobrescribe al provisional que ya se subió, y la guía dice cómo borrarlo (D-64).
- Una coordinación de carrera elige el curso en P7 y descarga un .zip por curso. El .zip de toda la carrera queda fuera mientras D-61 siga abierta.
- Sin `periodo`, la ruta usa `PERIODO_VIGENTE`, como las rutas 17 y 20.
- Un error de la base aborta toda la descarga con el 500 de ERROR_INTERNO, porque deja la transacción inválida. Solo las razones de `R17NoDisponible` omiten una sección.
- Una asignatura con un nombre muy largo se corta a 100 caracteres en el nombre del .zip (propuesta), sin cortar el código y después de pasar a mayúsculas (enmienda del 2026-12-15).
- Subido en la carpeta de otro curso o de otro periodo, el .zip deja ahí las carpetas de sus secciones sin ningún aviso, porque ya no trae la carpeta del curso (enmienda del 2026-12-15). El nombre del .zip y el de cada R-17 llevan el código del curso, el de cada R-17 lleva además el periodo, y P7 dice en qué carpeta va (AD-387).

## Requirements *(mandatory)*

- **FR-001** La ruta 19, `GET /api/resumen-curso/r17.zip?periodo=AAAA-C&asignatura=CODIGO` (propuesta), atiende solo a la cuenta COORDINADOR con el guardián de la ruta 20 y responde 401 sin sesión, 403 `SOLO_COORDINACION` al PROFESOR y 422 con `PERIODO_MAL_FORMADO` o con `ASIGNATURA_MAL_FORMADA` sin leer la base, en ese orden. Sin `periodo` usa PERIODO_VIGENTE, y sin `asignatura` responde el 422 de `ASIGNATURA_MAL_FORMADA`, como la ruta 20.
- **FR-002** La ruta 19 abre una sola transacción READ ONLY con REPEATABLE READ, toma las secciones de la asignatura dentro de `secciones_visibles()` del periodo, lee el `carga_id` PUBLICADO de cada una con `avance.etapas()` y llama a `r17.generar()` por cada carga en una carpeta temporal compartida, sin copiar su lógica. Una sección cuya generación lanza una razón de `R17NoDisponible` (`DeclaracionPendiente`, `SeccionSuperaPlantilla` o `CargaNoPublicada`, la de una carga PUBLICADA sin PI, que la ruta 17 llama `SIN_CARGA_PUBLICADA`) se omite, y cualquier otro error aborta la respuesta.
- **FR-003** Si ninguna sección queda en el .zip, porque el curso está fuera del alcance, no tiene secciones en el periodo o ninguna tiene R-17 listo, la ruta responde 409 con «Ninguna sección del curso tiene R-17 listo en el periodo.» (propuesta), el mismo mensaje en los tres casos, y nunca un .zip vacío.
- **FR-004** La respuesta 200 trae `application/zip`, `Content-Disposition: attachment; filename="R017_CODIGO_AAAA-C.zip"; filename*=UTF-8''…`, con `filename` solo ASCII y `filename*` con el nombre de FR-005 codificado según RFC 5987 (enmienda del 2026-12-15, antes solo `filename`), `Cache-Control: no-store` y `X-Content-Type-Options: nosniff`, como la ruta 7. El .zip se arma en memoria con `zipfile` y sus entradas van en orden de número de sección.
- **FR-005** Cada entrada se llama `NNN/`, con el número de la sección, más el nombre del R-17 que da `r17._nombre()`, armada por una sola función pura (propuesta, `abet_carga/r17_zip.py`), sin carpeta del periodo ni del curso (enmienda del 2026-12-15, antes `AAAA-C/CODIGO Nombre/Sección NNN/`). El .zip se llama `CODIGO NOMBRE.zip`, armado por otra función pura del mismo módulo. El nombre de la asignatura pasa a NFC, cada carácter de control y cada «/», «\», «:», «*», «?», «"», «<», «>» y «|» se cambia por un espacio y los espacios repetidos quedan en uno. Después el texto pasa a mayúsculas con `str.upper()` y otra vez a NFC, se corta a 100 caracteres (propuesta), sin cortar el código, y pierde los puntos y espacios del final antes de «.zip». `zipfile` marca el nombre de una entrada como UTF-8 cuando trae caracteres fuera de ASCII, y las entradas de un R-17 son solo ASCII.
- **FR-006** Si el .zip armado supera 4 000 000 bytes, la ruta responde 413 con «El .zip del curso supera el tamaño que el servidor puede entregar. Descargue los R-17 de cada sección en Cargas.» (propuesta), por debajo del tope de 4,5 MB del cuerpo de una respuesta de Vercel.
- **FR-007** Cada descarga escribe una línea en el registro `abet.api` con `evento=descarga_r17`, `usuario_id`, `periodo`, `asignatura`, las secciones incluidas y las omitidas, sin correos, nombres ni códigos de estudiantes. No nace tabla ni migración (AD-126).
- **FR-008** El .zip contiene solo los R-17 que la ruta 7 ya entrega a esa misma cuenta, sin datos nuevos de personas, y ningún nombre de carpeta o de archivo trae un correo, un nombre de persona ni un código de estudiante. Cambio del 2026-12-15 (spec 024). Con `so`, el .zip suma el R-18 del SO, la rúbrica general y los `LEAME.txt` de FR-239 a FR-250 de la 024, también sin correos, nombres de personas ni códigos de estudiantes.
- **FR-009** La ruta 17 suma a cada sección el objeto `r17`, con `listo` (booleano), `motivo` (`null`, `SIN_CARGA_PUBLICADA`, `DECLARACION_PENDIENTE` o `SUPERA_PLANTILLA`) y `provisional` (FR-012), como campo aditivo de BR-AVANCE-04. La función `r17.disponibilidad()` aporta `listo` y `motivo` y `_generar()` la usa antes de armar el libro. Las rutas 17, 7 y 19 coinciden en la disponibilidad de cada sección. La comprobación no arma ningún libro y la respuesta sigue sin cifras del R-17 ni datos de personas.
- **FR-010** P7 muestra, en el bloque de cada curso, «N de M secciones con R-17 listo.» con las cifras de la ruta 17 sin recalcularlas, y el botón «Descargar los R-17 del curso (.zip)» solo si N es mayor que 0. El botón pide la ruta 19 con `fetch` y credenciales, guarda el archivo con el nombre de su cabecera, que prefiere `filename*` si cumple la lista cerrada de J-193 (enmienda del 2026-12-15), queda deshabilitado con «Preparando el .zip…» mientras espera y muestra el `detail` de un 409 o un 413. Cambio del 2026-12-15 (spec 024). Si las secciones traen el campo `so`, P7 muestra en su lugar un botón «Descargar el .zip del SO {n}» por SO, cada uno con su propia espera y el aviso del R-18 (FR-253 a FR-255 de la 024), y sin el campo queda este botón.
- **FR-011** Junto al botón, P7 dice «Suba el .zip en el Portafolio de Medición, dentro de la carpeta del curso de este periodo, que lleva el mismo nombre del .zip. Entre primero a esa carpeta y elija «Cargar paquete ZIP» o, en la versión nueva de Blackboard, «Cargar» y luego «Cargar y descomprimir». Después marque la casilla para sobrescribir el archivo existente con el mismo nombre. Cada sección queda en su propia carpeta. Si lo sube en otra carpeta, Blackboard crea ahí las carpetas de las secciones.» (propuesta, enmienda del 2026-12-15, antes «Suba el .zip en el Portafolio de Medición del curso de coordinación de su carrera…», y cambio del mismo día tras T080, que suma el nombre de la opción en Learn 4001.9). Con el enlace de la carpeta de la carrera cuando D-63 lo dé, y sin enlace mientras tanto. Cambio del 2026-12-15 (spec 024). Junto a los botones por SO, la ayuda pasa al texto de FR-256 de la 024, que dice que cada .zip va en la carpeta del curso dentro de la carpeta de su SO, y este texto queda con el botón del curso.
- **FR-012** P7 muestra en el bloque de un curso la franja «Estos R-17 son provisionales. Cuando se publique el definitivo, borre en Blackboard el archivo que termina en _PROVISIONAL.» solo si al menos una sección trae `r17.listo` y `r17.provisional` verdaderos. La ruta 17 toma `provisional` de `abet.v_r17_por_pi` con la misma regla que el nombre del R-17 y devuelve `null` si el R-17 sigue pendiente.
- **FR-013** La guía de la coordinación (`docs/capacitacion/` del Front) explica la descarga y la subida con capturas del .zip inventado en Staging, sin datos reales, y cómo borrar un R-17 provisional cuando T005 lo verifique.
- **FR-014** Ningún .zip de R-17 entra al repositorio. Las pruebas lo arman en una carpeta temporal y leen sus entradas con `zipfile`, y el preflight rechaza un .zip con un .xlsx anidado dentro de `tests/datos_inventados/`, porque hoy lo revisaría sin encontrar sus celdas.
- **FR-015** La §18 del contrato del Front describe la ruta 19 con sus códigos, cabeceras y mensajes y el campo `r17` de la ruta 17 con un ejemplo inventado. La tabla general deja de marcar la 19 como reservada, y la ruta 19 entra a la lista de rutas con sesión de la prueba de J-25 y a `tests/rutas_registradas.py`. ADR-012 registra la decisión de la ruta en el Back.

## Success Criteria *(mandatory)*

- **SC-001** Los escenarios de los cuatro `.feature` tienen su prueba en pytest-bdd, en Vitest o en Playwright, y pasan.
- **SC-002** En el clúster desechable de `scripts/api_local.sh` con la siembra de Química, el humo con Playwright descarga desde P7 el .zip de 5643 en 2026-1, lo guarda como «5643 QUÍMICA GENERAL.zip» y lee en él las entradas de las secciones con R-17 listo, como `701/…`, y ninguna otra (enmienda del 2026-12-15).
- **SC-003** Con 30 secciones inventadas de un curso, la ruta 19 responde en menos de 60 segundos en la vista previa de Vercel y entrega menos de 4 000 000 bytes, medido en T060 (propuesta).
- **SC-004** El .zip inventado de 5643, subido en Staging con «Cargar paquete ZIP» dentro de una carpeta de prueba «5643 QUÍMICA GENERAL» que ya tiene la carpeta «701», deja `701/` y `702/` directo dentro de ella, con la 701 fusionada y sin una copia «(1)», y una segunda subida no duplica carpetas. Lo comprueba Jefferson con T080 (enmienda del 2026-12-15). Antes era `2026-1/5643 Química General/Sección NNN/` con T070. Cumplido el 2026-12-15 en Staging, con Learn 4001.9.
- **SC-005** Ninguna respuesta, entrada del .zip ni línea del registro de esta spec trae un dato de personas que la ruta 7 no entregue ya a esa cuenta, como comprueban los escenarios de privacidad.

## Decisiones abiertas

De la carrera, de Claudia León y de la Oficina de Calidad (D). Mientras no se decidan, el sistema aplica el valor provisional.

| ID | Decisión | Valor provisional | Quién decide |
| --- | --- | --- | --- |
| D-61 | Si el .zip va por curso o por toda la carrera | Por curso y periodo, con `asignatura` obligatoria. El de la carrera vuelve con una respuesta por partes si D-61 lo pide y T060 mide que cabe en el tiempo de Vercel | Claudia León y la coordinación de la carrera |
| D-62 | La estructura y los nombres de las carpetas del Portafolio de Medición | Cerrada el 2026-12-15 con el correo y la captura 4 de Claudia León del 2026-12-14. El .zip se llama como la carpeta del curso, `CODIGO NOMBRE EN MAYÚSCULAS.zip`, y trae en su raíz una carpeta por sección con solo su número (`410/`), sin nombres de profesores. Hasta entonces era `AAAA-C/CODIGO Nombre de la asignatura/Sección NNN/` | Claudia León, con la estructura interna del Portafolio |
| D-116 | Si el .zip trae también el R-18 y las carpetas de la encuesta, del plan de mejora y de las rúbricas, y con qué nombre exacto, porque el correo dice «del SO (R18)» y la captura 4 «del PI (R18)» | No las trae. El R-18 se descarga con su propio botón (ruta 22) y las otras carpetas ya existen en el Portafolio | Claudia León |
| D-117 | Si un curso que mide dos SO, como 450002 con SO4 y SO5, sube el mismo .zip en la carpeta del curso de cada SO o necesita un .zip por SO | El mismo .zip en cada carpeta, porque cada R-17 trae todos los PI de todos los SO de la carga | Claudia León |
| D-63 | El enlace de la carpeta del Portafolio de Medición de cada carrera | P7 da solo el texto, sin enlace | Claudia León y la Secretaría Académica |
| D-64 | Si los R-17 provisionales van al Portafolio | Entran con su sufijo, y P7 y la guía avisan que el provisional se borra a mano al llegar el definitivo | Claudia León y la Oficina de Calidad |
| D-65 | Quién ve en la Colección los R-17 subidos, que traen códigos de estudiante, los nombres de los profesores en D10 y el correo de quien subió la carga en la hoja «Constancia» | El mismo público que hoy, porque cada profesor ya sube ese R-17 a la misma carpeta, con la condición de que T005 compruebe en Staging que las carpetas creadas por el .zip heredan los permisos de la carpeta destino | Claudia León y la Secretaría Académica |
| D-53 | Quién entrega los R-17 de Química General a la Oficina de Calidad (spec 008) | Sigue igual. El .zip no la cierra, porque el pedido es de la coordinación de Ambiental para su Portafolio | Oficina de Calidad |

De Jefferson (J).

| ID | Decisión | Valor provisional |
| --- | --- | --- |
| J-78 | Dónde se arma el .zip | En el Back, en la ruta 19 reservada por J-55, y no en el navegador con varias llamadas a la ruta 7 ni en un comando aparte |
| J-79 | La ruta de la ruta 19 | `/api/resumen-curso/r17.zip`, con los mismos parámetros y el mismo guardián que la ruta 20 |
| J-80 | Tiempo máximo de la función en Vercel | Sin `maxDuration` en `vercel.json` hasta que T060 mida el curso más grande. Si pasa de 60 segundos, se fija en `vercel.json` con su razón |
| J-193 | Cómo viaja el nombre del .zip con tildes y espacios | `filename="R017_CODIGO_AAAA-C.zip"`, el de antes y solo ASCII, seguido de `filename*=UTF-8''` con el nombre en mayúsculas codificado. El Front lee primero `filename*`, lo decodifica dentro de un `try`, lo pasa a NFC y lo acepta solo si son el código, un espacio y el nombre con las mayúsculas de la A a la Z, Á, É, Í, Ó, Ú, Ü y Ñ, cifras, espacios y «( ) . , ' -», sin empezar con un espacio, sin un espacio ni un punto antes de «.zip», sin barras, sin «..», terminado en «.zip» y de 100 caracteres como máximo antes de «.zip». Un `filename*` escrito dentro del valor de otro parámetro entre comillas no cuenta. Si no cumple, usa `filename` o `R017_CODIGO_AAAA-C.zip`, así que un nombre con otra letra, como «Ç», o con un signo como «¿» se guarda con ese respaldo (enmienda del 2026-12-15) |
| J-81 | Cuándo se construye | Cerrada el 2026-12-02. Jefferson aprueba la spec 012 sola, sin esperar la spec 011, para mostrar el flujo esa semana. La construcción va en `feat/012-zip-r17-coordinacion` y se prueba en local con datos inventados; la rama no se fusiona a `develop` antes del 12-12-2026, porque `develop` sigue congelada por J-56, y antes de fusionarla se resuelven sus choques con la spec 011 si esa se fusiona primero |

## Fuera de alcance

- El .zip de toda la carrera (C-02), hasta D-61.
- La descarga en .zip para el profesor (C-07), porque el profesor ya descarga su R-17 en la ruta 7.
- Un .zip idéntico byte a byte entre descargas (C-14), porque openpyxl escribe la hora en cada libro, y Blackboard sobrescribe por nombre y no por bytes.
- Un comando de línea para la Secretaría (C-17), que la coordinación no pide.
- Una tabla con el registro de cada descarga (C-21), porque la ruta es de solo lectura y la evidencia ABET es el R-17 subido. Basta la línea del registro de FR-007.
- La subida automática a la Colección (C-23), porque la API REST pública solo la lee, y la escritura en SharePoint con Microsoft Graph (C-24), que nadie pide.
- La verificación de los permisos de las carpetas en Blackboard como historia del sistema (C-25), que pasa a D-65 y a la tarea T005 de Jefferson en Staging.
- El R-18 dentro del .zip y las carpetas de la encuesta, del plan de mejora y de las rúbricas, hasta D-116. El R-18 tiene su propio botón y su ruta 22 (enmienda del 2026-12-15, antes «El R-18, que sigue fuera de las specs»). Cerrado el 2026-12-15 por la spec 024 para el .zip de un SO.
- Un .zip por SO para los cursos que miden dos SO, hasta D-117. Cerrado el 2026-12-15 por la spec 024.
