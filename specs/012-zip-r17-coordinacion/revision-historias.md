# Revisión por refutación de las historias de la descarga de los R-17 en .zip

**Fecha**: 2026-11-30
**Spec**: [spec.md](./spec.md)
**Entrada**: 25 candidatas escritas desde tres ángulos, el de la coordinación (C-01 a C-08), el del Back, el formato y los límites (C-10 a C-17) y el de la privacidad, la evidencia y la operación en Blackboard (C-20 a C-27), cada una con su pantalla, sus tablas y su Gherkin en español. Salen del pedido del estado del 2026-11-30, que Jefferson elige con «Spec del .zip»
**Salida**: 4 historias (US-109 a US-112) en 4 archivos `.feature`, con 28 escenarios
**Fuentes**: los informes de las tres lentes y del crítico de arquitectura de la sesión del 2026-11-30, una exploración de solo lectura del Back y la prueba de «Cargar paquete ZIP» del 2026-11-26 en Staging, con un .zip de datos inventados que vive fuera del repositorio

## Método

Cada candidata parte refutada y sobrevive solo si resiste tres lentes independientes, como en las specs 001 y 003 a 011. La lente de necesidad pregunta si la exige el pedido, una regla vigente o la operación en Blackboard, y si cambia algo que `develop` no hace ya. La lente de solapamiento y tamaño aplica INVEST (independiente, negociable, valiosa, estimable, pequeña y verificable) y busca choques con las historias que ya existen. La lente de verificabilidad comprueba cada tabla, función, código HTTP y mensaje contra el código de `develop` (5d9c107). Un crítico de arquitectura juzga aparte las decisiones técnicas con SE_SOSTIENE, CAMBIAR o DUDOSA.

Los veredictos de las lentes son SOBREVIVE (S), CORREGIR (C), FUSIONAR (F), PARTIR (P), MOVER_A_DESPUES (M) y REFUTADA (R). Una candidata sale cuando dos lentes o más la marcan R o M. Las que quedan aplican sus FUSIONAR, PARTIR y CORREGIR, y cada decisión con CAMBIAR del crítico toma su alternativa. Las lentes corren en Sonnet y el crítico en Opus, cada uno sin ver el informe del otro.

## Veredictos por candidata

| Candidata | Título | Necesidad | Solapamiento y tamaño | Verificabilidad | Destino |
| --- | --- | --- | --- | --- | --- |
| C-01 | La coordinación del curso descarga en un .zip los R-17 de su curso | S, es el pedido de Claudia León | S, es la historia central | C, la semilla de 5643 no trae cargas ni declaraciones, así que el Dado usa el arnés | US-109 |
| C-02 | La coordinación de la carrera descarga un .zip de toda la carrera | M, D-61 abierta | F con C-01, misma ruta | R, unas 150 secciones de unos 30 KB rozan el tope de 4,5 MB, y sin `asignatura` la ruta devolvería todo el alcance y no «la carrera» | Sale, a «Fuera de alcance» con D-61 |
| C-03 | Estructura Periodo, curso, sección y archivo | S | F con C-08 y C-12 | C, los nombres dependen de D-62 | US-110, con C-08 y C-12 |
| C-04 | La pantalla dice dónde subir el .zip | S, el .zip se descomprime donde uno está parado | F con C-16 y C-22 | C, el enlace depende de D-63 | US-112, con C-16 y C-22 |
| C-05 | P7 dice qué secciones tienen R-17 y cuáles no | S | P, toca la ruta 17 y P7 | C, `avance.etapas()` no mira la declaración, y copiar BR-R17-08 y BR-R17-12 haría que la pantalla y el .zip difieran | Se parte en US-111 (ruta 17) y US-112 (P7) |
| C-06 | Un LEEME.txt dentro del .zip | M, la pantalla da la misma información | F con C-05 | C, el archivo terminaría subido a la Colección | Se fusiona con C-05, sin LEEME (AD-124) |
| C-07 | El profesor descarga un .zip de sus secciones | R, el pedido es de la coordinación | R, el profesor ya descarga cada R-17 en la ruta 7 | S | Sale |
| C-08 | Mismos nombres al volver a descargar | S | F con C-03 | S, el nombre sale de `r17._nombre()` | US-110 |
| C-10 | La ruta que arma el .zip | S | S, grande pero cohesiva | C, el número es la ruta 19, reservada por J-55 de la spec 008, y no la 25 | US-109 |
| C-11 | Omitir secciones sin R-17 y 409 si no queda ninguna | S | F con C-10 | C, el 409 vale también para un curso fuera del alcance | US-109 |
| C-12 | Nombres UTF-8 y sin caracteres prohibidos | S, `abet.asignatura.nombre` no tiene restricción de caracteres | F con C-03 | C, `zipfile` pone solo la marca UTF-8 | US-110 |
| C-13 | Respetar el tope de Vercel | S | F con C-10 | C, el N fijo no estaba definido y el tope no estaba verificado | US-109, con un tope en bytes (FR-006) y la medición de T060 |
| C-14 | .zip determinista | M, nadie lo exige | S | R, `_propiedades()` fija `created` con la hora (`abet_carga/r17.py`, línea 617) y openpyxl escribe `modified` al guardar | Sale. US-110 pide solo los mismos nombres en el mismo orden |
| C-15 | Nombre y cabeceras del .zip | S | F con C-10 | S, las cabeceras son las de la ruta 7 | US-109 |
| C-16 | Los R-17 provisionales entran con su sufijo | S | F con C-04 | C, el borrado en Blackboard no está verificado | US-112, con D-64 y T005 |
| C-17 | Comando de línea para la Secretaría | M, la coordinación no lo pide | M, duplicaría la lógica salvo que viva en `abet_carga` | S | Sale |
| C-20 | El .zip no trae datos nuevos de personas | S | F con C-10 como criterio | C, la hoja «Constancia» trae el correo de quien subió y D10 los nombres de los profesores, que la ruta 7 ya entrega | FR-008 y D-65 |
| C-21 | Tabla con el registro de cada descarga | M | S | R, la ruta es READ ONLY y una tabla pide V1_17 y un GRANT INSERT | Sale. Queda una línea del registro (FR-007, AD-126) |
| C-22 | Guía de la coordinación | S | F con C-04 | C, la guía vigente es la de Química de Industrial y no se prueba en la CI | US-112 y FR-013 |
| C-23 | El sistema sube el .zip a la Colección | R, la API REST pública solo lee la Colección | S | R | Sale |
| C-24 | SharePoint con Microsoft Graph | R, nadie la pide | S | R | Sale |
| C-25 | Verificar en Staging los permisos heredados | S | M, no es una historia del Back | M, solo se prueba en Staging | D-65 y T005 de Jefferson |
| C-26 | Solo datos inventados y ningún .zip real en git | S | F, restricción transversal | C, el preflight lee del .zip externo solo `xl/worksheets/*.xml` y `xl/sharedStrings.xml`, así que un .zip con .xlsx anidados pasaría sin revisión | FR-014 |
| C-27 | Humo con Playwright desde P7 | S | F con C-01 como tarea | S | Escenario @playwright de US-112 y T050 |

## Veredicto del crítico de arquitectura

| ID | Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- | --- |
| AD-120 | El .zip se arma en el Back, en una ruta | SE_SOSTIENE | Un solo lugar decide los nombres, el alcance y la foto de la base. Armarlo en el navegador con varias llamadas a la ruta 7 llevaría la estructura de carpetas al Front, con una foto distinta en cada llamada | Un comando de línea que envuelva la misma función, si algún día la Secretaría lo pide (J-78) |
| AD-121 | `asignatura` obligatoria, por curso | SE_SOSTIENE como provisional | 18 secciones de unos 30 KB dan unos 0,55 MB, y el .xlsx ya viene comprimido. El corte práctico queda cerca de 140 secciones. La documentación de Vercel (Functions, Limitations, revisada el 2026-11-30) fija 4,5 MB para el cuerpo de una respuesta que no va por partes, y 300 segundos por omisión con Fluid compute | El .zip de la carrera con una respuesta por partes, o el Front pidiendo curso por curso, después de medir los segundos por sección (D-61 y T060) |
| AD-122 | Estructura `AAAA-C/CODIGO Nombre/Sección NNN/` | SE_SOSTIENE con reparo | Las subidas se fusionan, pero un cambio del nombre de la asignatura o de la estructura del Portafolio crea otra rama | Una sola función pura con sus pruebas, abierta hasta D-62 |
| AD-123 | Omitir las secciones sin R-17 y responder 409 si no queda ninguna | SE_SOSTIENE | Fallar todo castiga al curso por una sola sección | El crítico propone el 403 de BR-ACCESO-08 para un curso fuera del alcance, y la lente de verificabilidad un 409 igual para los dos casos. Queda el 409 único, porque la ruta 20 tampoco revela un curso fuera del alcance |
| AD-124 | Cómo sabe la pantalla qué secciones faltan | Campo en la ruta 17, SE_SOSTIENE. Cabecera de la respuesta, DUDOSA. LEEME dentro del .zip, CAMBIAR | El LEEME terminaría subido a la Colección, y la cabecera pide `Access-Control-Expose-Headers` y tiene tope de tamaño | `r17` con `listo` y `motivo` en la ruta 17, desde una función que `_generar()` también usa (FR-009) |
| AD-125 | Incluir los R-17 `_PROVISIONAL` | DUDOSA | El definitivo se llama distinto, así que el provisional queda en Blackboard como evidencia vieja, y hoy todos son provisionales | Dejarlos fuera salvo que se pidan, o nombrar la entrada sin sufijo, que se aparta de BR-R17-05. Pasa a D-64 con el valor provisional de incluirlos y avisar |
| AD-126 | Una tabla con el registro de cada descarga | CAMBIAR | Escribe dentro de una ruta de solo lectura, pide migración, permisos del rol y escritura en Neon desde el Windows, y la evidencia ABET es el R-17 subido | Una línea en el registro `abet.api` sin datos de estudiantes (FR-007) |
| AD-127 | .zip determinista | CAMBIAR | Inalcanzable sin tocar el R-17, porque `created` y `modified` llevan la hora, y Blackboard sobrescribe por nombre | Mismos nombres y mismo orden (US-110) |
| AD-128 | Limpiar los nombres y la marca UTF-8 | SE_SOSTIENE | `zipfile` pone la marca 0x800 solo con caracteres fuera de ASCII | NFC, sin puntos ni espacios al final, tope de largo y `filename` ASCII en Content-Disposition (FR-004 y FR-005) |
| AD-129 | Una transacción READ ONLY con REPEATABLE READ que reutiliza `r17.generar()` | SE_SOSTIENE | `generar()` usa la transacción abierta si la hay. `R17NoDisponible` es una excepción de Python que no aborta la transacción, y un error SQL sí, así que ese debe abortar todo | Una carpeta temporal compartida y el .zip en `BytesIO` (FR-002 y FR-004) |
| AD-130 | Descarga desde el Front (nueva) | Faltaba | Una navegación directa no muestra el 409 | `fetch` con credenciales y `blob`, con el nombre de la cabecera y un aviso mientras espera (FR-010) |
| AD-131 | `periodo` ausente (nueva) | Faltaba | Las rutas 17 y 20 usan PERIODO_VIGENTE | El mismo valor por omisión (FR-001) |
| AD-132 | Repetición del botón (nueva) | Faltaba | Cada clic arma N libros con openpyxl | Deshabilitar el botón mientras espera, sin límite de frecuencia por ahora (FR-010) |

## Hechos del código que corrigen supuestos de las candidatas

- La ruta 19 del contrato del Front está reservada «para el archivo con los R-17 publicados del curso» (§15.6 y §15.7), por J-55 de la spec 008, que la deja para cuando D-53 pida la entrega por la coordinación. La spec 008 sacó esta idea como C-24 porque el pedido de entonces no nombraba la descarga, y el de ahora sí.
- En `develop`, D-42 es la decisión de la spec 005 sobre el estado PROPUESTA (`specs/features/mejora/mejora.spec.md`), así que la decisión de curso o carrera es D-61.
- `uq_carga_publicada_por_seccion` (V1_07) deja una sola carga PUBLICADA por sección, y `avance.etapas()` ya da su `carga_id`, así que la ruta 19 no necesita consulta nueva para hallarla.
- `generar()` lanza `CargaNoPublicada`, `DeclaracionPendiente` y `SeccionSuperaPlantilla`, todas subclases de `R17NoDisponible`. La primera no ocurre si solo se piden las cargas PUBLICADA.
- La ruta 20 exige `asignatura` (422 sin ella) y responde 200 vacío a un curso fuera del alcance para no revelarlo.
- La fila de carrera de `acceso.coordinacion_alcance` (V1_14) no lleva periodo, y `alcance_de()` da el tipo CURSO sin carreras a la coordinación de un curso, así que el .zip por carrera no tiene sentido para ella.
- `scripts/preflight.sh` lee de un .zip solo las hojas y las cadenas compartidas, así que un .zip con .xlsx anidados daría 0 coincidencias sin haber revisado nada (FR-014).
- BR-AVANCE-04 anuncia que la división de la carga publicada entre declarada y por declarar llega como campo aditivo, que es el `r17` de US-111.
- Ninguna ruta de descarga deja hoy un registro de quién descargó.

## Faltantes que la spec cubre

- La fila 19 del contrato y su recuento, la prueba de rutas con sesión de J-25 y `tests/rutas_registradas.py` (FR-015).
- El periodo por omisión y su 422 (FR-001).
- La coordinación de un curso, que no tiene carrera, descarga solo su curso (Edge Cases).
- Un tope en bytes medido en lugar de un N fijo, con una prueba de tiempo (FR-006, SC-003 y T060).
- Un arnés de cargas PUBLICADA con declaración, porque la semilla de 5643 no las trae (vocabulario de los `.feature`).
- La hoja «Constancia» con el correo de quien subió la carga, que pasa a D-65 sin cambiar el R-17.
- La carga REEMPLAZADA y el provisional que queda en Blackboard (Edge Cases y D-64).

## Lista final del sprint

| Historia | Prioridad | Candidatas | Archivo |
| --- | --- | --- | --- |
| US-109 La coordinación del curso descarga en un .zip los R-17 listos de su curso | P1 | C-01, C-10, C-11, C-13, C-15 y C-20 | `descarga_del_zip.feature` |
| US-110 El .zip trae la estructura de carpetas del Portafolio y nombres seguros | P1 | C-03, C-08 y C-12 | `carpetas_del_zip.feature` |
| US-111 La ruta 17 dice si el R-17 de cada sección está listo | P1 | C-05 (parte de la ruta) y C-06 | `r17_listo_en_el_avance.feature` |
| US-112 P7 ofrece el .zip y dice dónde subirlo | P1 | C-04, C-05 (parte de P7), C-16, C-22 y C-27 | `pantalla_zip_en_p7.feature` |

## Decisiones que salen de la revisión

- D-61 a D-65 de la carrera y J-78 a J-81 de Jefferson, con sus valores provisionales en `spec.md`.
- AD-120 a AD-132 del crítico, en la tabla de arriba.

## Enmienda del 2026-12-15 · el .zip con el formato del Portafolio

**Entrada**: el pedido de Jefferson del 2026-12-15 sobre el correo «Zip R17 Prueba» de Claudia León del 2026-12-14, con su árbol del Portafolio («Ciclo / SO# / Curso / Secciones…») y cuatro capturas del Portafolio de Medición de Industrial, citados literal en la sección «Enmienda del 2026-12-15» de `spec.md`. Seis candidatas (C-01 a C-06 de la enmienda, numeradas aparte de las de la revisión del 2026-11-30) y seis decisiones técnicas (AD-a a AD-f), a las que el crítico suma dos, el registro de la descarga y las carpetas fuera de las secciones, y que la tabla numera AD-385 a AD-392, escritas desde la coordinación del curso, el Back y la privacidad.
**Salida**: ninguna historia nueva. La enmienda cambia US-109 (escenario 1 y «Sin periodo la ruta usa el periodo vigente»), US-110 y US-112 (escenarios 2 y 3, el escenario nuevo de la lista cerrada y el del humo), FR-004, FR-005, FR-010, FR-011, SC-002 y SC-004, cierra D-62 y abre D-116, D-117 y J-193.
**Fuentes**: los informes de las tres lentes (Sonnet) y del crítico de arquitectura (Opus) del 2026-12-15, cada uno sin ver los demás, sobre `develop` del Back (474c194) y del Front (dfd6682).

### Veredictos por candidata

| Candidata | Título | Necesidad | Solapamiento y tamaño | Verificabilidad | Destino |
| --- | --- | --- | --- | --- | --- |
| C-01 | El .zip se llama como la carpeta del curso y trae las secciones en su raíz | S, son las dos mitades del pedido | P, el nombre enmienda US-109 y las entradas enmiendan US-110 | C, la base de la historia no toca `abet.v_r17_por_pi`, la cabecera `filename*` necesita su escenario y el corte va después de `upper()` | Enmienda de US-109 (nombre) y de US-110 (entradas), sin historia nueva |
| C-02 | El R-18 del curso entra al .zip cuando ya se puede descargar | M, el pedido no lo nombra y el R-18 tiene su propio botón | P y M, siete causas de omisión, el tope y el registro sin escenario | C, el R-18 lee `abet.r18_declaracion` y no `abet.r18_borrador`, y con la 411 y la 412 sin carga nunca sale | Sale, a D-116 |
| C-03 | P7 explica dónde subir el .zip y guarda el nombre en mayúsculas | S, sin el Front el nombre nunca llega al navegador | P, el nombre y el texto de ayuda tienen razones de cambio distintas | C, falta el escenario del texto y los casos de `filename*` mal formado | Enmienda de US-112 (escenarios 2 y 3) y escenario nuevo de la lista cerrada |
| C-04 | Carpetas vacías para la encuesta, el plan de mejora y las rúbricas | R, el pedido no las pide y ya existen en la captura 4 | F con C-01, pero sin construir antes de Staging | M, los nombres del correo y de la captura difieren y nadie probó carpetas vacías | Sale, a D-116 |
| C-05 | Un .zip por curso y SO para los cursos con dos SO | R, nadie lo pide y el R-17 trae todos los PI | M, es una épica que cambia el R-17 oficial | M, la ruta 19 no recibe SO y la base de prueba no trae los PI 4.x de 450002 | Sale, a D-117 |
| C-06 | Ninguna entrada trae datos de personas y los nombres siguen siendo seguros | F con C-01 | F, repite el escenario vigente de privacidad | F, solo cambia «Sección 701» por «701» | Fusionada en US-110, con el esquema de limpieza sobre el nombre del .zip |

Ninguna candidata sobrevive como historia propia. C-02, C-04 y C-05 salen porque dos lentes o más las marcan R o M. C-01, C-03 y C-06 se aplican como enmiendas de las historias que ya existen, con los escenarios que piden sus correcciones, como el orden 9, 701 y 1001 en la raíz, la «ß» que crece en mayúsculas y los nombres de cabecera que no cumplen la lista cerrada.

### Crítico de arquitectura

| ID | Decisión | Veredicto | Razón | Destino |
| --- | --- | --- | --- | --- |
| AD-385 | La ruta 19 conserva su dirección y sus guardias | SE_SOSTIENE | P7 es su única llamante y el contrato, las pruebas y el humo fijan la dirección | Sin cambio |
| AD-386 | El nombre en mayúsculas se deriva de `abet.asignatura.nombre`, sin columna nueva | SE_SOSTIENE | El nombre ya llega a la ruta 19 y la limpieza ya existe. `upper()` alarga «ß», así que el corte va después | Función pura `nombre_del_zip()` en `abet_carga/r17_zip.py`, con limpieza, `upper()`, NFC y corte, en ese orden |
| AD-387 | El .zip no lleva carpeta raíz | DUDOSA | Lo pide Jefferson y Blackboard descomprime en la carpeta elegida, pero una subida en otro curso ya no da aviso y nadie probó un .zip sin raíz | Se mantiene con dos condiciones, la prueba de Staging T080 y el texto de P7 en la misma versión que el Back. El periodo en el nombre del .zip queda sin hacer, porque se aparta de «igual que la carpeta» |
| AD-388 | La carpeta de cada sección es solo su número | SE_SOSTIENE | La captura 4 muestra 1003 a 1015 sin «Sección», y otro nombre crearía carpetas hermanas | Sin cambio |
| AD-389 | El R-18 entra cuando pasan las condiciones de la ruta 22 | CAMBIAR | La regla se sostiene, pero copiar las guardias de la ruta 22 duplica su orden y el `assert` de `r18.armar()` tumbaría el .zip | Sin efecto, porque C-02 sale. Si D-116 lo pide, una función `motivo_sin_r18()` en `abet_carga/analisis_curso.py` sirve a las dos rutas |
| AD-390 | `filename` ASCII sin tildes y `filename*` en UTF-8 | CAMBIAR | `filename*` hace falta, porque Starlette codifica en latin-1, pero un respaldo transliterado pide una regla más sin uso | `filename` sigue con `R017_CODIGO_AAAA-C.zip`, `filename*` lleva el nombre en mayúsculas y el Front lo valida con la lista cerrada de J-193 |
| AD-391 | Qué línea deja la descarga con el R-18 dentro | DUDOSA | Solo aplica si el R-18 entra | Sin efecto, la línea `descarga_r17` no cambia |
| AD-392 | Las carpetas fuera de las secciones (R-18, encuesta, plan y rúbricas) | DUDOSA | Los nombres del correo y de la captura difieren, y una carpeta con otro nombre deja una hermana | No se crean, hasta D-116 |

### Faltantes que la enmienda cubre

- El texto de P7 y de la guía de la coordinación, que mandaban a subir el .zip en el Portafolio del curso de coordinación de la carrera y que con el .zip sin raíz derramarían ahí las carpetas de las secciones (FR-011 y FR-013).
- La lectura de `filename*` en el Front, con `decodeURIComponent` dentro de un `try`, porque un porcentaje mal formado no debe romper la descarga (J-193).
- Las pruebas que fijan la estructura anterior, en `tests/test_r17_zip.py`, `tests/test_api_resumen_curso.py`, los pasos de `carpetas_del_zip.feature` y `descarga_del_zip.feature`, y en el Front `tests/spec012/`, `tests/spec020/export_y_botones.test.tsx` y `e2e/humo_zip.spec.ts`.
- La prueba en Staging de un .zip sin raíz dentro de una carpeta de curso que ya tiene secciones (T080).

### Lista de la enmienda

| Historia | Qué cambia | Archivo |
| --- | --- | --- |
| US-109 | El nombre del .zip en el escenario 1 y en «Sin periodo la ruta usa el periodo vigente» | `descarga_del_zip.feature` |
| US-110 | Las entradas `NNN/archivo`, el nombre del .zip en mayúsculas, el orden en la raíz, el corte después de `upper()` y la carpeta «701» del escenario de privacidad | `carpetas_del_zip.feature` |
| US-112 | El archivo guardado, la lista cerrada de la cabecera, el texto de ayuda y el humo | `pantalla_zip_en_p7.feature` |
