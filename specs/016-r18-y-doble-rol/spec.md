# Feature Specification: R-18 propuesto por curso y la coordinación que dicta, con las cuentas reales de Ambiental

**Feature Branch**: `docs/016-r18-y-doble-rol` del Back (spec, sin push), nacida de `develop`, con la implementación en `feat/016-r18-y-doble-rol` del Back y del Front después de la aprobación
**Created**: 2026-12-07
**Status**: Aprobada por fusión en `develop` el 2026-12-07 con el [PR Back #82](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/82) (`054ef76`). El [PR Back #86](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/86) (`663b674`) integra la construcción. El alcance vigente figura en la enmienda del 2026-12-23.
**Input**: Jefferson, el 2026-12-07. «Deseo que se use la cuenta real de todos, el sistema tiene que estar listo para usarse y generar el R17 y R18 por favor». Ante las preguntas responde «Propuesta desde el R-17 (Recomendado)» para el R-18, «Solo coordinación» para su acceso, «Darla de baja (Recomendado)» para la cuenta de prueba coordinacion@example.invalid y «Solo los 5 de Ambiental (Recomendado)» para el alcance

## Enmienda del 2026-12-23

La [spec 022](../022-r18-oficial/spec.md) retira el R-18 propuesto por decisión de Jefferson (J-171), que el [PR Back #123](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/123) integra en `develop` el 2026-12-10. El [PR Back #129](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/129) sustituye el libro en la ruta 22 y la spec 022 reemplaza las historias US-129 a US-132 y US-142 con el libro oficial y su descarga desde la pantalla P12.

Sigue vigente la coordinación que dicta (US-133 a US-136). Una cuenta activa con rol COORDINADOR sube el export, edita y declara el análisis de su sección si tiene asignación docente y la sección está dentro de su alcance de coordinación. El R-17 lleva su nombre en la celda D10 y la pantalla P2 ofrece «Subir export» según `puede_subir`, conforme al [PR Back #86](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/86) y al [PR Front #66](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/66).

La puesta en marcha de Ambiental conserva el registro de coordinación por carrera, el plan de medición y la baja de la cuenta de prueba (US-137, US-138 y US-140). La [spec 018](../018-activacion-por-enlace/spec.md) sustituye la asignación de claves reales de US-139 por la activación mediante enlace personal. El [registro de tareas](tasks.md) reúne las constancias de puesta en marcha y el estado del humo de US-141.

## Épica

> **EP-16. El R-18 propuesto y la puesta en marcha de Ambiental con cuentas reales (propuesta).** La coordinación descarga desde P8 un Excel por curso con el R-18 propuesto, marcado como propuesta hasta que llegue la plantilla oficial de la carrera. Por cada indicador de desempeño (performance indicator, PI), el libro dice cuántos estudiantes hay en cada nivel, el porcentaje que llega a la meta, el desglose por sección y las acciones de mejora declaradas. El Director de la carrera de Ambiental, que también dicta 450004, entra con una sola cuenta COORDINADOR, sube y declara en su sección y obtiene su R-17. Las herramientas dejan lista la rama principal de Neon para los cinco cursos de Ambiental del 2026-2 con las cuentas reales, y la cuenta de prueba de la coordinación queda dada de baja.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid`, el dominio reservado `ejemplo.test` para el papel de un correo real y códigos de estudiante de 99000000 a 99999999. «direccion.amb@example.invalid» hace el papel del Director de la carrera, y su correo real, su nombre y su clave nunca entran a git. Las cifras de los escenarios salen de los conteos que fija cada paso y se recalculan en `revision-historias.md`. Toda escritura en Neon corre desde el Windows de Jefferson.

Prefijos e identificadores. La épica continúa la numeración (EP-16). Las historias siguen desde US-129, porque la spec 015 llega a US-128, y las candidatas fueron C-69 a C-86. Las decisiones de la carrera siguen desde D-72, las de Jefferson desde J-101 y las del crítico son AD-170 a AD-193. Las reglas nuevas de las specs vivas serán BR-ACCESO-17 a BR-ACCESO-20 y BR-R18-01 a BR-R18-07 en la spec viva nueva `r18`. La ruta nueva es la 22, porque la tabla del contrato llega a la 21, y su sección del contrato es la 19, porque la rama de la spec 011 reserva la 17.

Siglas y términos. Las de las specs 001 a 015 valen aquí. El R-18 es el reporte de medición por asignatura que pide el requisito N7 del cliente, y en esta spec es una propuesta armada desde el R-17, no la plantilla oficial (D-72). La rama principal es la rama de Neon con la marca `abet.entorno=production`, y develop es la de la marca `preview`. J-51 ligera es la regla por la que una cuenta COORDINADOR escribe en la sección donde tiene fila en `acceso.docente_seccion`, si esa sección también está en su alcance de coordinación, sin un segundo rol por correo.

Los escenarios viven en `specs/016-r18-y-doble-rol/aceptacion/`, en español (`# language: es`), en siete archivos. `r18_descarga.feature` contiene US-129, `r18_hojas.feature` US-130, US-131 y US-142, `r18_en_p8.feature` US-132, `coordinacion_que_dicta.feature` US-133, US-134 y US-136, `subir_desde_p2.feature` US-135, `puesta_en_marcha_ambiental.feature` US-137 a US-140 y `humo_con_la_cuenta_del_director.feature` US-141. Suman 69 escenarios con 80 casos, 59 en pytest-bdd (con el de la cuenta de baja que suma la revisión del 2026-12-07), 7 delegados a Vitest y 3 a Playwright. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `app/rutas/resumen_curso.py` | La ruta 22 `GET /api/resumen-curso/r18.xlsx` con su línea de registro | Las rutas 19, 20 y 21, sus claves y sus errores |
| `abet_carga/resultados.py` | `cifras_del_curso()`, la función interna con las cifras crudas en `Decimal` y los niveles por sección, sobre la que se arma `resumen_del_curso()` | La lista cerrada de claves de la ruta 20 y la regla de BR-RESULTADOS-13 y BR-RESULTADOS-14 |
| `abet_carga/r18.py` (nuevo) y un escritor de celdas común con `abet_carga/r17.py` | El libro del R-18 propuesto con cinco hojas, que son seis desde la enmienda del 2026-12-09 (spec 017, T012) | El libro del R-17 y su plantilla |
| `app/permisos.py` | `_ALCANCE` suma la condición de docente para la cuenta COORDINADOR, usada solo por `puede_subir()` y `puede_declarar()` | `secciones_visibles()`, `periodos_visibles()`, `puede_leer()`, `puede_reemplazar()` y `puede_ver_avance()` |
| `abet_carga/r17.py` (`_PROFESORES`) | D10 toma toda cuenta, activa o dada de baja, con fila en `acceso.docente_seccion` y nombre | El resto del R-17 |
| Ruta 4 `GET /api/secciones` | El campo aditivo `puede_subir` por sección | Las claves vigentes |
| P8 y P2 del Front | El botón del R-18 en P8 y «Subir export» según `puede_subir` en P2 | La llegada por rol, P4, P7 y el .zip de la ruta 19 |
| `db/herramientas/` | `registrar_coordinacion.py --carrera`, `asignar_claves.py --produccion`, el nombre de la cuenta COORDINADOR que dicta en `cargar_programacion` y la herramienta nueva de la baja | `cerrar_capacitacion.py`, `respaldar_neon.sh` y la regla de no cambiar `rol` ni reactivar cuentas |
| `db/datos/plan_ambiental_2026_2.sql` | Admite la marca production con un permiso explícito y la huella de la corrida en seco | La marca preview de develop y el CSV fuera de git |
| `db/plataforma/neon/controles_neon.sql` | Q20 con la condición de fuera de alcance y la consulta nueva Q22 | Q01 a Q19 y Q21 |
| Base y migraciones | Nada | `uq_usuario_autorizado_correo`, `ck_usuario_autorizado_rol`, V1_14, V1_15 y la vista `abet.v_r17_por_pi` |

## Clarifications

### Session 2026-12-07

- Q: ¿Qué es el R-18 mientras no llega la plantilla oficial de la carrera? → A: «Propuesta desde el R-17 (Recomendado)» (Jefferson). Un Excel por curso que, por cada PI, muestra cuántos estudiantes hay en cada nivel, el porcentaje que llega a la meta, el desglose por sección y las acciones de mejora declaradas, marcado como «propuesta». La plantilla oficial es D-72 y D-15 lo dejó fuera en las specs 001 y 002.
- Q: ¿Quién descarga el R-18? → A: «Solo coordinación» (Jefferson). La ruta 22 sigue a `puede_ver_avance()` y el PROFESOR recibe 403.
- Q: ¿Qué pasa con la cuenta de prueba coordinacion@example.invalid de J-86? → A: «Darla de baja (Recomendado)» (Jefferson), con activo falso y sin borrar filas, cuando exista la cuenta real del Director, y el humo pasa a usar la cuenta del Director.
- Q: ¿Qué cursos entran? → A: «Solo los 5 de Ambiental (Recomendado)» (Jefferson), que son 450001 (sección 304), 450002, 450003, 450004 y 450046 (sección 410) del 2026-2.
- Q: ¿Cómo sube y declara el Director, que coordina la carrera y es el único docente de 450004 sección 410? → A: Con la J-51 ligera, decisión del líder de la sesión que J-103 deja revisable. La cuenta COORDINADOR escribe donde tiene fila en `acceso.docente_seccion` y la sección está en su alcance, sin migrar a dos roles (AD-170 y AD-171).
- Q: ¿Por qué el R-18 no trae los alumnos que faltan para la meta ni el promedio de nivel? → A: Jefferson pide el porcentaje que llega a la meta, y la lente de necesidad saca esas columnas. Quedan fuera de alcance.

### Session 2026-12-09 (enmienda de la spec 017)

- Q: ¿Qué cambia en el libro del R-18 con la spec 017? → A: El libro pasa de cinco a seis hojas, con «Síntesis por PI» entre «Acciones de mejora» y «Constancia» (BR-R18-09), y «Acciones de mejora» suma al final «Categorías de la causa» y «Categorías de la acción», así que pasa de once a trece columnas (BR-R18-08). Cambian la tabla «Qué cambia y qué no», el Independent Test de US-129, FR-003, FR-008, D-72, el último paso del primer escenario de `r18_descarga.feature` y la cabecera de `r18_descarga.feature` y de `r18_hojas.feature`, que es el archivo de US-130. Antes, FR-003, US-129 y ese paso nombraban cinco hojas, de «Curso» a «Constancia», y FR-008 terminaba en «Estado de la declaración». Las demás reglas de esta spec y el conteo de sus escenarios no cambian (T012 de la spec 017).

## User Scenarios & Testing *(mandatory)*

### US-129: Descargar el R-18 propuesto de un curso (Priority: P1)

Como coordinación de la carrera o del curso, quiero descargar en un solo Excel el R-18 propuesto de un curso del periodo, para llevar a la reunión de mejora las cifras de todas sus secciones sin armarlas a mano.

**Why this priority**: Es la mitad literal del pedido («generar el R17 y R18») y la respuesta «Solo coordinación» fija su acceso. Las demás historias del R-18 escriben dentro de este libro.

**Independent Test**: con 450002 del 2026-2 y sus secciones 410 y 411 publicadas, `direccion.amb@example.invalid` pide la ruta 22 y recibe 200 con el tipo XLSX, el nombre `R018_450002_2026-2_PROPUESTA.xlsx`, Cache-Control no-store y las seis hojas en orden (enmienda del 2026-12-09, spec 017), y un PROFESOR recibe 403 sin que la API lea secciones.

**Base**: `abet.v_r17_por_pi`, `abet.carga` y `acceso.coordinacion_alcance`, sin cambios. `app/rutas/resumen_curso.py`, `abet_carga/r18.py`, `app/permisos.py` (`puede_ver_avance()` y `secciones_visibles()`), BR-ACCESO-10, BR-ACCESO-12 y BR-R18-01, BR-R18-02, BR-R18-05 y BR-R18-07.

**Pantalla**: ninguna. La ruta 22.

**Acceptance Scenarios** (`r18_descarga.feature`): la coordinación de la carrera descarga el R-18 de un curso con dos secciones publicadas; un PROFESOR recibe 403 sin que la API lea ninguna sección; un curso fuera del alcance o sin cargas publicadas responde 409 con el mismo detail; un pedido mal formado responde 422 después del 403; la marca de propuesta se ve en cada hoja y en las propiedades del libro; el sistema no agrega códigos de estudiante, correos ni nombres; la descarga es de solo lectura y deja una línea de registro sin correos; un curso con cargas de dos carreras no mezcla sus cifras.

---

### US-130: Cifras del curso y por sección en el R-18 (Priority: P1)

> **Cambio del 2026-12-10, spec 022 (US-130, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-270 a US-272 (cifras del curso y de cada sección en las secciones I y II del libro oficial) de la spec 022.

Como coordinación, quiero ver por cada PI del curso y de cada sección cuántos estudiantes hay en cada nivel y el porcentaje que llega a la meta, para saber qué PI pide una acción del curso entero y comparar las secciones.

**Why this priority**: Los niveles, el porcentaje que llega a la meta y el desglose por sección son literales en la respuesta de Jefferson sobre el R-18.

**Independent Test**: con la sección 410 de 450002 en los niveles 1, 2, 4 y 4 del PI 5.1 y la 411 en 2, 2, 1 y 1, la fila del PI 5.1 de «Indicadores del curso» trae 3, 4, 5 y 5 con 10 logrados de 17 y logro 58.8. Cada fila coincide con la ruta 20 del mismo periodo.

**Base**: `abet.v_r17_por_pi` y `abet.plan_medicion`. `cifras_del_curso()` de `abet_carga/resultados.py` (AD-177), con `_CIFRAS_POR_SECCION` y `_CIFRAS_DEL_CURSO`, BR-RESULTADOS-13, BR-RESULTADOS-14 y BR-R18-03.

**Pantalla**: ninguna. Las hojas «Indicadores del curso» y «Por sección».

**Acceptance Scenarios** (`r18_hojas.feature`): la hoja de indicadores del curso trae las mismas cifras que la ruta 20; los niveles de las secciones suman los del curso en cada PI; una sección sin carga aparece con el estado Sin carga y las cifras vacías; un PI con distinto nivel esperado entre secciones deja vacío el logro del curso y lo conserva por sección; un conjunto de reglas provisional marca los indicadores y la hoja del curso.

---

### US-131: Acciones de mejora declaradas en el R-18 (Priority: P1)

> **Cambio del 2026-12-10, spec 022 (US-131, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-275 (hoja «Resumen por categorías») junto con US-272 (cuadros A y B de la sección III) de la spec 022.

Como coordinación, quiero ver en el R-18 la causa y la acción que declara cada profesor por PI y sección, para preparar los acuerdos de la reunión de mejora sin abrir cada R-17.

**Why this priority**: «Las acciones de mejora declaradas» es literal en la respuesta de Jefferson, y el R-18 sin ellas no sirve a la reunión de mejora.

**Independent Test**: con dos declaraciones de la 410 de 450002, la hoja «Acciones de mejora» trae solo la acción de la segunda en el PI 5.1; con la 411 solo en borrador, trae una fila «Pendiente» sin texto; y una acción que empieza por «=» sale como texto.

**Base**: `abet.mejora_declaracion` y `abet.mejora_declaracion_pi` (V1_15), con `_VIGENTE` y `_ANALISIS` de `abet_carga/r17.py`. No lee `abet.mejora_borrador` ni `abet.mejora_borrador_pi`. BR-MEJORA-04, BR-MEJORA-10, D-42, BR-R18-04 y BR-R18-05.

**Pantalla**: ninguna. La hoja «Acciones de mejora».

**Acceptance Scenarios** (`r18_hojas.feature`): entra solo la declaración vigente de cada carga; una sección sin declaración aparece como pendiente y su borrador no entra; un PI sin calificados no lleva acción; el R-18 no inventa responsable, plazo ni estado, ni nombra a quien declara; una acción que empieza por un signo de fórmula sale como texto, con «=», «+», «-» y «@».

---

### US-132: Botón del R-18 en P8 (Priority: P1)

> **Cambio del 2026-12-10, spec 022 (US-132, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-279 (P8 lleva a P12 «R-18 del curso») junto con US-286 (descarga desde P12) de la spec 022.

Como coordinación, quiero un botón en P8 que descargue el R-18 propuesto del curso que tengo a la vista, para no salir de la pantalla del resumen.

**Why this priority**: El pedido dice que el sistema tiene que estar listo para usarse, y sin botón el R-18 existe solo en la API.

**Independent Test**: Vitest abre P8 de 450002 con la respuesta simulada y encuentra «Descargar el R-18 del curso (propuesta)» con su aviso, «Preparando el R-18…» deshabilitado mientras la ruta 22 no responde y el detail de un 409 en un mensaje de error.

**Base**: ninguna tabla. `src/pantallas/ResumenCurso.tsx`, `descargarR18DelCurso` en `src/servicios/api.ts` con el patrón de `descargarZipDelCurso`, `guardarArchivo` de `src/servicios/archivo.ts` y `design-system/abet-ulima/MASTER.md`.

**Pantalla**: P8 «Resumen del curso», a 1100 y 375 px.

**Acceptance Scenarios** (`r18_en_p8.feature`): la coordinación ve en P8 el botón del R-18 con su aviso de propuesta; el botón se deshabilita mientras se arma el archivo; un error de la ruta 22 muestra el detail de la API, con 409 y 403; sin respuesta del servicio P8 lo dice sin inventar un archivo; un nombre de archivo que no cumple el patrón se reemplaza por el nombre por defecto.

---

### US-133: Una cuenta COORDINADOR sube y declara en la sección que dicta (Priority: P1)

Como Director de la carrera con una sola cuenta COORDINADOR, quiero subir el export y declarar el análisis de la sección que dicto, para obtener su R-17 sin una segunda cuenta de profesor.

**Why this priority**: El Director es el único docente de 450004 sección 410 y entra como COORDINADOR. Hoy `puede_subir()` y `puede_declarar()` excluyen a toda cuenta COORDINADOR, así que sin esta historia 450004 no tiene export, R-17 ni acciones para el R-18.

**Independent Test**: `direccion.amb@example.invalid`, con alcance AMB y fila de docente en 450004 sección 410, sube con 201, declara con 201 y descarga su R-17 con 200, recibe 403 SIN_ALCANCE al subir en 450002 sección 410, y la ruta 20 le devuelve las mismas secciones que antes del cambio.

**Base**: `acceso.docente_seccion`, `acceso.coordinacion_alcance` y `acceso.usuario_autorizado`, sin cambios de esquema. `_ALCANCE`, `puede_subir()` y `puede_declarar()` de `app/permisos.py`, las rutas 5, 7, 14, 15 y 16, `abet_carga/__main__.py`, BR-ACCESO-08, BR-ACCESO-13, BR-ACCESO-17 y BR-MEJORA-05.

**Pantalla**: P4, donde `AnalisisPorIndicador` ya obedece a `mejora.puede_editar`. La subida desde P2 es US-135.

**Acceptance Scenarios** (`coordinacion_que_dicta.feature`): sube en la sección que dicta y su rol sigue siendo COORDINADOR; sin fila en docente_seccion no sube aunque la sección esté en su alcance; una fila en docente_seccion fuera de su alcance de coordinación no da escritura; edita el análisis en la sección que dicta; declara y obtiene el R-17 de su sección; lee sin editar el análisis de la sección de otro profesor; una cuenta dada de baja recibe 401 aunque conserve su fila; la lectura de la coordinación no cambia con la fila de docente_seccion.

---

### US-134: El R-17 de la sección que dicta la coordinación lleva su nombre en D10 (Priority: P1)

Como Director que dicta 450004, quiero que el R-17 de mi sección diga mi nombre en D10, como el de cualquier profesor, para entregar a ABET un R-17 completo.

**Why this priority**: BR-R17-14 exige los profesores de la sección en D10, y con la J-51 ligera el R-17 de 450004 sección 410 saldría con D10 vacía, porque `_PROFESORES` filtra el rol PROFESOR y una cuenta COORDINADOR nunca recibe nombre.

**Independent Test**: con la cuenta COORDINADOR nombrada «Profesor Inventado Direccion» por `cargar_programacion` y la 410 de 450004 publicada y declarada, la celda D10 de su R-17 dice ese nombre, y una cuenta COORDINADOR que el archivo no asigna sigue sin nombre.

**Base**: `acceso.usuario_autorizado.nombre` (V1_16) y `acceso.docente_seccion`. `_PROFESORES` de `abet_carga/r17.py`, `db/herramientas/cargar_programacion.sql`, BR-ACCESO-11, BR-ACCESO-15, BR-R17-14 y J-113.

**Pantalla**: ninguna. El R-17 de la ruta 7.

**Acceptance Scenarios** (`coordinacion_que_dicta.feature`): el R-17 de la sección que dicta la coordinación lleva su nombre en D10; la programación completa el nombre nulo de la cuenta COORDINADOR que dicta sin cambiar su rol; una cuenta COORDINADOR que no dicta en el archivo no recibe nombre.

---

### US-135: P2 ofrece «Subir export» donde la cuenta puede subir (Priority: P1)

Como Director de la carrera con una cuenta COORDINADOR, quiero ver en P2 el botón «Subir export» solo en las secciones que dicto, para subir sin buscar la sección entre todas las de la carrera.

**Why this priority**: P2 oculta «Subir export» a toda cuenta COORDINADOR (`const subir = esProfesor && (...)` en `MisSecciones.tsx`), y la primera subida de 450004 sección 410 no puede ir por «reemplazar», porque todavía no hay carga.

**Independent Test**: la ruta 4 da a `direccion.amb@example.invalid` `puede_subir` true en 450004 sección 410 y false en 450002, y Vitest encuentra «Subir export» solo en la primera.

**Base**: ninguna tabla nueva. `app/rutas/secciones.py` con un EXISTS de la regla de `puede_subir()` en su consulta, `src/pantallas/MisSecciones.tsx` y `src/servicios/tipos.ts` del Front.

**Pantalla**: P2 «Secciones de la carrera» y «Mis secciones».

**Acceptance Scenarios** (`subir_desde_p2.feature`): la ruta 4 marca puede_subir en la sección que dicta la coordinación; la ruta 4 marca puede_subir en las secciones del profesor; P2 pinta «Subir export» solo donde puede_subir es verdadero; un Back anterior sin el campo deja P2 como hoy.

---

### US-136: Q20 y el aviso de la programación aceptan a la coordinación que dicta (Priority: P1)

Como administrador, quiero que el control Q20 y el informe de `cargar_programacion.py` dejen de tratar como error a un COORDINADOR que dicta dentro de su alcance, para que los controles no fallen con la cuenta real del Director.

**Why this priority**: Q20 falla en cuanto la programación asigna 450004 sección 410 al Director, y el informe diría que la cuenta «no podrá subir ni declarar», que con US-133 deja de ser cierto.

**Independent Test**: Q20 no devuelve a `direccion.amb@example.invalid` y sí devuelve a `coord.450010@example.invalid` con su fila de docente fuera de su alcance, y el aviso de la programación cambia con el alcance de la cuenta.

**Base**: Q20 de `db/plataforma/neon/controles_neon.sql`, `db/herramientas/cargar_programacion.sql` (registro A de tipo COORDINADOR) y `cargar_programacion.py:312` (texto del aviso). Se reescriben el escenario «Q20 lista una coordinación de curso con una sección propia en acceso.docente_seccion» de `specs/008-ciclo-quimica-industrial/aceptacion/alcance_coordinacion.feature` y el último paso de «Un coordinador que también dicta conserva su rol» de `specs/006-programacion-docente/aceptacion/programacion_docente.feature`.

**Pantalla**: ninguna. Un control y una herramienta.

**Acceptance Scenarios** (`coordinacion_que_dicta.feature`): Q20 no lista a una coordinación que dicta dentro de su alcance; Q20 lista a una coordinación con una fila de docente_seccion fuera de su alcance; la programación avisa según el alcance de la cuenta COORDINADOR que asigna; la programación avisa que una cuenta COORDINADOR dada de baja no podrá subir ni declarar aunque su alcance cubra la sección.

---

### US-137: registrar_coordinacion.py registra el alcance de una carrera (Priority: P1)

Como administrador, quiero registrar con `--carrera AMB` la coordinación de toda la carrera, en seco primero y desde el Windows, para dar al Director su alcance sin escribir SQL a mano con su correo real.

**Why this priority**: La herramienta solo registra alcance por asignatura y periodo, y `alcance_coordinacion_ambiental.sql` solo da AMB a una cuenta COORDINADOR sin ninguna fila. Sin `--carrera`, el alta del Director exige SQL a mano.

**Independent Test**: con CORREO_COORDINACION de un correo inventado nuevo, la corrida en seco informa 1 cuenta y 1 alcance sin escribir, `--aplicar` crea la fila de AMB con asignatura y periodo nulos, una segunda corrida suma 0 y un correo PROFESOR sale con 1 sin cambiar el rol.

**Base**: `acceso.usuario_autorizado`, `abet.carrera` y `acceso.coordinacion_alcance`, con `ck_coordinacion_alcance_uno`, `ck_coordinacion_alcance_periodo` y `uq_coordinacion_alcance`. `db/herramientas/registrar_coordinacion.py`, BR-ACCESO-14 y BR-ACCESO-18.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`puesta_en_marcha_ambiental.feature`): el registro de la coordinación de una carrera corre en seco sin escribir y sin repetir el correo; con --aplicar crea la fila de carrera con la asignatura y el periodo nulos; una segunda corrida no suma filas; un correo que ya es PROFESOR se rechaza sin cambiar el rol; el registro rechaza los argumentos que no acepta antes de escribir.

---

### US-138: El plan confirmado de los cursos de Ambiental llega a la rama principal (Priority: P1)

Como administrador, quiero escribir en la rama principal el plan de medición confirmado de los cursos de Ambiental, con un permiso explícito y la huella de la corrida en seco, para que las cuatro secciones nuevas puedan recibir exports.

**Why this priority**: `cargar_programacion` no escribe planes y `plan_ambiental_2026_2.sql` exige la marca preview, así que hoy ninguna herramienta deja en la rama principal el plan de D-66, y una sección sin plan no recibe exports.

**Independent Test**: con la marca production, el guion sin `-v principal=1` termina con error sin escribir, con el permiso y la huella escribe los 18 pares confirmados de D-66, una huella distinta deshace todo y la ruta 4 trae `tiene_plan` true en la sección nueva.

**Base**: `abet.plan_medicion`, `abet.asignatura_so` y la vigencia AMB-2026. `db/datos/plan_ambiental_2026_2.sql`, BR-PERIODO-08, D-66, D-76 y AD-140.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`puesta_en_marcha_ambiental.feature`): con la marca production y sin el permiso explícito el plan no escribe; con la marca production, el permiso y la huella de la corrida en seco el plan escribe los PI confirmados; una huella distinta deshace el plan entero; la sección con su plan nuevo queda lista para recibir exports.

---

### US-139: La clave de una cuenta real en la rama principal (Priority: P1)

Como administrador, quiero guardar la clave de una cuenta real autorizada en la rama principal con un pedido explícito, para que los profesores y el Director entren a la página oficial con su cuenta.

**Why this priority**: Es la primera parte del pedido («que se use la cuenta real de todos»). `asignar_claves.sql` rechaza con CLAVES_DOMINIO todo correo ajeno a `example.invalid` sin la marca preview, y el código por correo de US-20 espera a Resend, así que hoy ninguna cuenta real tiene contraseña en la rama principal.

**Independent Test**: con la marca production, `asignar_claves.py --produccion` guarda solo el hash Argon2id de la clave de `persona.real@ejemplo.test` y POST /api/sesion responde 200, sin `--produccion` sigue CLAVES_DOMINIO y `--produccion` con `--archivo-claves` sale con 2.

**Base**: `acceso.credencial` y `acceso.usuario_autorizado`. `db/herramientas/asignar_claves.py` y su SQL, BR-ACCESO-16 (cambio fechado), BR-ACCESO-19 y J-101.

**Pantalla**: ninguna nueva. La entrada es P1.

**Acceptance Scenarios** (`puesta_en_marcha_ambiental.feature`): con la marca production y --produccion se guarda la clave de un correo real autorizado; sin --produccion un correo real sigue rechazado en la rama principal; --produccion no admite el archivo de claves; --produccion no crea ni reactiva cuentas. Cambio del 2026-12-09 (spec 018, US-171): la bandera `--produccion` se retira, ningún correo real pasa por `asignar_claves.py` y estos cuatro escenarios se reescriben con el rechazo (BR-ACCESO-19); las personas reales escriben su contraseña con el enlace de `generar_enlaces.py`.

---

### US-140: Baja de la cuenta de prueba de la coordinación y su control (Priority: P1)

Como administrador, quiero dar de baja coordinacion@example.invalid solo cuando la cuenta real del Director ya entra con alcance AMB, y un control que avise de una cuenta de prueba activa en la rama principal, para que la carrera no quede sin coordinación ni conserve una cuenta inventada activa.

**Why this priority**: Es la respuesta «Darla de baja (Recomendado)» de Jefferson, con activo falso y sin borrar filas.

**Independent Test**: sin otra coordinación AMB activa con credencial la baja sale con 1 sin escribir, con ella pone activo falso, conserva el alcance y la credencial y cierra las sesiones, una segunda corrida informa 0, y Q22 lista la cuenta de prueba activa solo con la marca production.

**Base**: `acceso.usuario_autorizado.activo`, `acceso.sesion.expira_en`, `acceso.coordinacion_alcance` y `acceso.credencial`. La herramienta nueva de la baja con el patrón de `cerrar_capacitacion.py`, Q22 de `controles_neon.sql`, `db/datos/retirar_demo_2026_2.sql`, FR-003 de la spec 013, BR-ACCESO-04, BR-ACCESO-06, BR-ACCESO-20 y J-86, que se reemplaza.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`puesta_en_marcha_ambiental.feature`): sin otra coordinación de AMB activa con credencial la baja no se aplica; la baja en seco informa lo que haría sin escribir; la baja pone activo falso, conserva las filas y cierra las sesiones; una segunda corrida de la baja informa 0; Q22 lista una cuenta de prueba activa en una base de la rama principal; Q22 no avisa en una base de develop.

---

### US-141: Humo de solo lectura con la cuenta del Director (Priority: P2)

Como administrador, quiero que el humo de Production entre con la cuenta del Director en lugar de coordinacion@example.invalid y que solo lea, para confirmar que la coordinación descarga el R-18 sin dejar su clave en ningún archivo.

**Why this priority**: Jefferson pide que el humo pase a usar la cuenta del Director, pero la corrida es manual y depende de US-139 y de J-102.

**Base**: ninguna tabla. `e2e/humo_r18.spec.ts` del Front (propuesta), las variables HUMO_CORREO_DIRECTOR y HUMO_CLAVE_DIRECTOR (propuestas) y la configuración de traza de Playwright.

**Pantalla**: P1, P7 y P8.

**Acceptance Scenarios** (`humo_con_la_cuenta_del_director.feature`): el humo descarga el R-18 y no deja la clave en el informe ni en las trazas; sin las variables el humo no abre el navegador; el humo con la cuenta real no sube ni declara.

---

### US-142: Constancia del R-18 (Priority: P3)

> **Cambio del 2026-12-10, spec 022 (US-142, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-276 (hoja «Constancia» del R-18) de la spec 022.

Como coordinación, quiero que el R-18 diga de qué cargas salen sus cifras y por qué omite una sección, para poder demostrar ante ABET de dónde viene cada número.

**Why this priority**: Nadie la pide de forma expresa y una lente la mueve a después, pero la regla del método la conserva y la hoja ya está en el libro de US-129.

**Base**: `abet.carga` (`carga_id`, `carrera_id`), `abet.conjunto_reglas`, `etapas()` de `abet_carga/avance.py` y el cálculo de la declaración vigente de `abet_carga/r17.py`, sin el tope de la plantilla del R-17. BR-R18-06.

**Pantalla**: ninguna. La hoja «Constancia».

**Acceptance Scenarios** (`r18_hojas.feature`): la constancia lista la carga, la carrera y el conjunto de reglas de cada sección incluida; la constancia explica cada omisión con el motivo propio del R-18; dos descargas sin cambios dan las mismas celdas salvo la hora de generación.

---

### Edge Cases

- Un curso sin ninguna carga publicada o fuera del alcance de la cuenta. La ruta 22 responde 409 SIN_R18_LISTO con un solo detail, que no dice si el curso tiene secciones (J-106).
- Un curso cuyas cargas publicadas del periodo son de más de una carrera. La ruta 22 responde 409 CURSO_DE_VARIAS_CARRERAS y no mezcla cifras (J-112).
- Secciones de un mismo curso con distinto nivel esperado o distinta meta. El curso deja vacíos los logrados, el logro y «En la meta», y «Por sección» los conserva (D-73).
- Una sección con carga publicada y sin declaración. Entran sus cifras, su fila de acciones dice «Pendiente» y la Constancia la anota con DECLARACION_PENDIENTE (D-74).
- TRATO_SIN_EVIDENCIA sigue pendiente. El logro es sobre calificados, como BR-RESULTADOS-13, y la hoja trae aparte los sin evidencia (D-75).
- Una sección con muchos PI, por ejemplo los seis de 450002 (4.1 a 5.3) o más. El R-18 no tiene plantilla y no aplica SUPERA_PLANTILLA, que el R-17 reserva para más de seis PI (BR-R17-08, cambio del 2026-12-07).
- Una causa o una acción que empieza por «=», «+», «-» o «@». La celda sale como texto con el escritor de celdas común.
- Una cuenta COORDINADOR con fila de docente en una sección fuera de su alcance. No sube ni declara ahí, no ve esa sección y Q20 la lista.
- La cuenta del Director ya existe como PROFESOR en la rama principal. `registrar_coordinacion.py` la rechaza con 1 y la historia de C-79 se reabre (J-104).
- La cuenta del Director dada de baja conserva su fila de docente. Toda petición responde 401.
- Un Back anterior sin `puede_subir`. P2 vuelve a decidir con el rol, como hoy.
- coordinacion@example.invalid es la única coordinación AMB activa. La baja no se aplica.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** La ruta 22 `GET /api/resumen-curso/r18.xlsx` vive en `app/rutas/resumen_curso.py` y responde en el orden 401 sin sesión (BR-ACCESO-10), 403 SOLO_COORDINACION por `puede_ver_avance()`, periodo por defecto `periodo_vigente`, 422 PERIODO_MAL_FORMADO, 422 ASIGNATURA_MAL_FORMADA si la asignatura falta o no tiene 4 o 6 cifras, 409 CURSO_DE_VARIAS_CARRERAS y 409 SIN_R18_LISTO. Ningún 4xx lee secciones antes de su turno. La ruta entra en `tests/rutas_registradas.py` y `tests/test_rutas_protegidas.py`.
- **FR-002** La ruta lee en una sola transacción REPEATABLE READ y READ ONLY (`_SOLO_LECTURA`), toma las secciones de `secciones_visibles()` filtradas por la asignatura y responde con la constante XLSX, `Content-Disposition: attachment; filename="R018_{codigo_asignatura}_{periodo}_PROPUESTA.xlsx"`, Cache-Control no-store y X-Content-Type-Options nosniff.
- **FR-003** `abet_carga/r18.py` arma el libro con openpyxl 3.1.5 sin plantilla, con las hojas «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora», «Síntesis por PI» y «Constancia» en ese orden (enmienda del 2026-12-09, spec 017, BR-R18-09). La celda A1 de cada hoja dice «PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera.», las cabeceras empiezan en la fila 2 o más abajo y el título y el asunto del libro dicen «R-18 propuesto» (AD-181).
- **FR-004** `abet_carga/resultados.py` suma `cifras_del_curso(conexion, secciones)`, que devuelve en la misma instantánea las filas crudas del curso y de cada sección con `Decimal` y con los niveles 1 a 4 por sección. `resumen_del_curso()` se arma sobre ella sin cambiar la lista cerrada de la ruta 20 (BR-RESULTADOS-12), y `r18.py` no repite su SQL (AD-177).
- **FR-005** La hoja «Curso» trae Documento (R-18 por asignatura, propuesta), Carrera, Periodo, Código, Asignatura, Secciones del curso, Secciones con carga publicada, Indicadores provisionales (Sí o No) y Generado en, con la hora de Lima.
- **FR-006** La hoja «Indicadores del curso» trae una fila por PI del plan, en el orden de SO y PI, con SO, PI, Nivel esperado, Meta (%), Nivel 1, Nivel 2, Nivel 3, Nivel 4, Sin evidencia, Total, Calificados, Logrados, Logro sobre calificados (%), En la meta, Secciones en la meta, Secciones debajo de la meta, Secciones sin dato y Provisional. Una cifra nula queda como celda vacía, nunca como 0 (D-73).
- **FR-007** La hoja «Por sección» trae una fila por PI y sección, con SO, PI, Sección, Estado (Publicada o Sin carga), Nivel esperado, Meta (%), Nivel 1 a Nivel 4, Sin evidencia, Calificados, Logrados, Logro sobre calificados (%) y En la meta. La sección sin carga publicada lleva sus cifras vacías.
- **FR-008** La hoja «Acciones de mejora» lee solo la declaración vigente de cada carga, `max(declaracion_id)`, con SO, PI, Sección, Tipo (Oportunidad de mejora o Buena práctica), Causa, Acción, Logro declarado (%), Meta declarada (%), Semáforo, Declarada en (fecha), Estado de la declaración (Vigente o Pendiente), Categorías de la causa y Categorías de la acción, estas dos al final (enmienda del 2026-12-09, spec 017, BR-R18-08). No lee el borrador, no trae `declarada_por` ni columnas de responsable, plazo o estado (D-42), y un PI sin calificados no lleva fila (BR-MEJORA-04). Todo texto pasa por el escritor de celdas común de `r17.py` y `r18.py`, que lo guarda como texto con prefijo de comilla (AD-180).
- **FR-009** La hoja «Constancia» trae el periodo, la asignatura, por cada sección su `carga_id`, la carrera de la carga y el código del conjunto de reglas o el motivo de la omisión (SIN_CARGA_PUBLICADA o DECLARACION_PENDIENTE), el origen de las cifras (`abet.v_r17_por_pi`), la versión de `VERSION` y el aviso de propuesta. El motivo sale de la declaración vigente sin el tope de la plantilla del R-17, así que nunca dice SUPERA_PLANTILLA.
- **FR-010** La ruta escribe en `abet.api` una línea WARNING con `evento=descarga_r18`, `usuario_id`, periodo, asignatura y las secciones incluidas y omitidas, sin correos ni nombres, con el molde de `descarga_r17`.
- **FR-011** El libro no lleva códigos de estudiante, correos, nombres de profesores ni `declarada_por`. La causa y la acción se copian tal como las declara el profesor, bajo BR-MEJORA-10 (J-105).
- **FR-012** En P8, un botón secundario «Descargar el R-18 del curso (propuesta)» llama a `descargarR18DelCurso(periodo, asignatura)` de `src/servicios/api.ts` y guarda con `guardarArchivo`. Mientras espera dice «Preparando el R-18…», queda deshabilitado y lo anuncia una región role="status". Un error muestra el detail de la API o «El servicio no respondió. Intente de nuevo.». El nombre sale de Content-Disposition solo si cumple el patrón del .zip con la extensión `.xlsx`, y si no es `R018_{asignatura}_{periodo}_PROPUESTA.xlsx`. Un aviso de propuesta acompaña al botón. El diseño pasa antes por `ui-con-nombre`, `ui-ux-pro-max` y el MASTER.md del Front.
- **FR-013** `_ALCANCE` de `app/permisos.py` suma el parámetro `docente_alcanza`. Con él, una cuenta COORDINADOR activa alcanza una sección si tiene fila en `acceso.docente_seccion` y la sección está en su alcance de `acceso.coordinacion_alcance`. Solo `puede_subir()`, `puede_declarar()` y la llamada de `abet_carga/__main__.py` lo usan, y las demás funciones de permisos no cambian (BR-ACCESO-17, AD-171).
- **FR-014** `leer_mejora()` da `puede_editar` true a esa cuenta en su sección y las rutas 15 y 16 la dejan escribir. El docstring de `puede_declarar()` deja de remitir al R-18.
- **FR-015** `_PROFESORES` de `abet_carga/r17.py` toma a toda cuenta activa con fila en `acceso.docente_seccion` de la sección y con nombre, sin filtrar por rol. `cargar_programacion.sql` completa con `WHERE nombre IS NULL` el nombre de una cuenta COORDINADOR que el archivo asigna a una sección, sin cambiar `rol` ni `activo` (J-113).
- **FR-016** La ruta 4 suma `puede_subir` booleano por sección, calculado en la misma consulta con la regla de `puede_subir()`. Para un PROFESOR vale true en sus secciones.
- **FR-017** P2 pinta «Subir export» según `puede_subir`. Si la ruta 4 no trae el campo, P2 decide con el rol, como hoy.
- **FR-018** Q20 lista cada cuenta COORDINADOR activa sin fila de alcance o con una fila de `acceso.docente_seccion` en una sección que su alcance no cubre, con `usuario_id` y rol y sin el correo. El aviso de tipo COORDINADOR de `cargar_programacion` dice «podrá subir y declarar» dentro del alcance con la cuenta activa y «no podrá subir ni declarar» fuera de él y también cuando la cuenta está dada de baja, aunque su alcance cubra la sección (AD-175 y AD-176).
- **FR-019** `registrar_coordinacion.py` suma `--carrera CODIGO`, excluyente con `--asignatura` y `--periodo` (salida 2). Con una carrera inexistente sale con 1. Escribe la fila (usuario, carrera) con asignatura y periodo nulos con `ON CONFLICT DO NOTHING` en la misma transacción que la cuenta, conserva la corrida en seco, el correo de CORREO_COORDINACION y el rechazo de un rol distinto, y nunca cambia `rol` ni `activo` (BR-ACCESO-18).
- **FR-020** `plan_ambiental_2026_2.sql` admite la marca production solo con `-v principal=1`. Con esa marca y `-v aplicar=1` exige `-v esperado` con la huella de la corrida en seco, la recalcula en la transacción y la deshace si difiere. Sin `-v principal=1` termina con error antes de leer el CSV (BR-PERIODO-08).
- **FR-021** `asignar_claves.py` suma `--produccion`. Con la marca production, solo esa bandera admite un correo ajeno a `example.invalid`, la clave llega por getpass, se guarda solo su hash Argon2id y nunca sale en la salida ni en un archivo. `--produccion` con `--archivo-claves` sale con 2 antes de pedir claves, y CLAVES_SIN_CUENTA sigue para un correo inexistente o inactivo (BR-ACCESO-19).
- **FR-022** Una herramienta nueva de `db/herramientas/` (propuesta, `baja_coordinacion_de_prueba.py`) da de baja coordinacion@example.invalid, en seco por omisión y con escritura solo con `--aplicar`. Exige otra cuenta COORDINADOR activa con alcance AMB y credencial, pone `activo = false`, cierra sus sesiones con `least(expira_en, clock_timestamp())`, no borra filas, no cambia el rol y no toca `acceso.credencial`. Una segunda corrida informa 0 (BR-ACCESO-20).
- **FR-023** Q22 de `controles_neon.sql` lista, solo con la marca production, cada cuenta activa de `example.invalid`, con `usuario_id` y sin el correo, y entra en la condición de controles en cero.
- **FR-024** `e2e/humo_r18.spec.ts` del Front lee el correo y la clave del Director de HUMO_CORREO_DIRECTOR y HUMO_CLAVE_DIRECTOR, termina antes de abrir el navegador si falta una, apaga la traza en el paso de ingreso y solo lee (ingreso, P7, P8 y la descarga del R-18).
- **FR-025** El contrato del Front suma la sección 19 con la ruta 22 y sus errores, el cambio fechado de la ruta 4 por `puede_subir` y la fila de la ruta 22 en `docs/specs/api-contracts.md`, antes del código.
- **FR-026** Ningún correo real, nombre real ni clave entra a git, a un registro o a una salida. Toda escritura y toda lectura en Neon corre desde el Windows con `en_windows.py`, y el CSV de la programación y del plan vive fuera de todo repositorio.

### Cambios fechados del 2026-12-07 (14:01)

- **D-66 resuelta por Stefanny el 2026-12-07: cada curso mide todos los PI de cada SO.** `db/datos/plan_ambiental_2026_2.sql` declara, para 2026-2, 450001 con 2.1, 2.2, 7.1 y 7.2, 450002 con 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3, 450003 con 1.1, 1.2 y 1.3, 450004 con 6.1 y 6.2, y 450046 con 1.1, 1.2 y 1.3 (18 pares, y no los 8 provisionales). En la base de prueba, que ya trae solo los 3 PI de 5.x de 450002, la corrida registra 15 filas nuevas (los 18 pares menos esos 3). En la rama principal de Neon, que ya tiene 17 de los 18 pares (todos menos el 4.3 de 450002), la corrida registra 1 fila nueva (450002 con 4.3), cifra que confirma la corrida en seco. D-76 deja de ser provisional en lo que toca a los PI y sigue en lo que toca al retiro de la demo y a las descripciones.
- **El R-17 admite hasta seis PI (BR-R17-08).** Con esa regla, 450002 queda con seis PI, y `SUPERA_PLANTILLA` y `SeccionSuperaPlantilla` quedan solo para más de seis. El R-18 no tiene tope ni plantilla y trae los seis PI en «Indicadores del curso», «Por sección» y «Acciones de mejora» (escenario «Un curso con seis PI trae sus seis PI en las hojas de indicadores, por sección y de acciones»).
- **El lector acepta los encabezados del export de Blackboard Ultra con el idioma del usuario en español (BR-CARGA-07, BR-CARGA-14 y BR-CARGA-15).** «Nombre de usuario» vale lo mismo que Username, «ID de estudiante» lo mismo que Student ID, con la misma precedencia, y el puntaje se reconoce también como «[Puntos totales: 4 Puntuación]». Una prueba en el Blackboard Ultra de staging mostró que ese export se rechazaba entero con COLUMNA_CODIGO_AUSENTE.

### Reglas de las specs vivas (propuestas)

- **BR-ACCESO-17**: Escritura de una cuenta COORDINADOR en la sección que dicta dentro de su alcance (J-51 ligera), con el cambio fechado de BR-ACCESO-08 y de la frase «`puede_subir()` sigue solo con `acceso.docente_seccion` del PROFESOR» de BR-ACCESO-13.
- **BR-ACCESO-18**: Registro de la coordinación de una carrera con `registrar_coordinacion.py --carrera`, junto a BR-ACCESO-14.
- **BR-ACCESO-19**: Clave de un correo real en la rama principal con `--produccion`, con el cambio fechado de BR-ACCESO-16.
- **BR-ACCESO-20**: Baja de la cuenta de prueba de la coordinación y control Q22, que reemplaza J-86.
- Cambios fechados de BR-ACCESO-11 (nombre de la cuenta COORDINADOR que dicta y aviso según el alcance) y de BR-ACCESO-13 (Q20 con la condición de fuera de alcance).
- **BR-R18-01** a **BR-R18-07**, en la spec viva nueva `specs/features/r18/r18.spec.md` (J-109), que cubren la ruta 22 y su orden de errores, el libro y su marca de propuesta, las cifras desde `cifras_del_curso()`, las acciones de la declaración vigente, la privacidad y el escritor de celdas, la constancia y sus motivos, y el curso de varias carreras.
- Cambios fechados de BR-R17-14 (D10 sin filtrar por rol), BR-MEJORA-05 (escribe también la cuenta COORDINADOR que dicta), BR-RESULTADOS-12 (la ruta 20 se arma sobre `cifras_del_curso()` sin cambiar claves) y BR-PERIODO-08 (el plan en la rama principal con permiso y huella).

### Key Entities

Ninguna nueva. La spec lee `abet.v_r17_por_pi`, `abet.mejora_declaracion`, `abet.mejora_declaracion_pi`, `abet.carga`, `acceso.docente_seccion` y `acceso.coordinacion_alcance` como ya existen, y escribe con las herramientas de siempre en `acceso.usuario_autorizado`, `acceso.coordinacion_alcance`, `acceso.credencial`, `acceso.sesion` y `abet.plan_medicion`.

## Success Criteria *(mandatory)*

- **SC-001** Los 69 escenarios de los siete `.feature` tienen su prueba y pasan, 59 en pytest-bdd del Back, 7 en Vitest y 3 en Playwright del Front, dos de estos en la corrida manual de US-141.
- **SC-002** La suite del Back, `correr_pruebas.sh`, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida que den sus corridas de `develop` antes del cambio más las pruebas nuevas.
- **SC-003** La ruta 20 devuelve las mismas claves y cifras que antes del cambio, y el R-17 de una sección de un PROFESOR sale igual celda por celda, salvo el inicio y el fin de la corrida en «Constancia».
- **SC-004** En la rama principal, los cinco cursos de Ambiental del 2026-2 (450001 sección 304 y 450002, 450003, 450004 y 450046 sección 410) tienen sección, plan confirmado y docente, salvo los que D-76 o D-70 dejen sin confirmar, que se informan.
- **SC-005** En la rama principal, el Director entra con su cuenta, sube el export de 450004 sección 410, declara, descarga su R-17 con su nombre en D10 y descarga el R-18 de 450004, y coordinacion@example.invalid queda con activo falso, con Q20 y Q22 en 0 filas. Cada uno de los cinco cursos con al menos una carga publicada da su R-18 a la coordinación, y cada sección declarada da su R-17.
- **SC-006** `bash scripts/preflight.sh` pasa con HUELLAS_CORREOS_PROHIBIDOS puesta, y ningún archivo del cambio trae un correo real, un nombre real ni una clave.

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| D-72 | Plantilla oficial, nombre completo y hojas del R-18 | El libro de FR-003, con seis hojas desde la enmienda del 2026-12-09 (spec 017), marcado como propuesta | Carrera, con la plantilla que la Coordinación de Ambiental quedó en enviar |
| D-73 | Regla del curso cuando sus secciones tienen distinto nivel esperado o distinta meta | Logrados, logro y «En la meta» vacíos en el curso, como `_CIFRAS_DEL_CURSO` | Carrera |
| D-74 | Si una sección con la declaración pendiente entra al R-18 | Entran sus cifras y sus acciones van como «Pendiente» | Carrera |
| D-75 | Trato de SIN_EVIDENCIA en el logro del curso | Logro sobre calificados, como BR-RESULTADOS-13 | Carrera |
| D-76 | Confirmación de los PI provisionales de D-66 para 450001, 450003, 450004 y 450046 | El 2026-12-07 Jefferson da control total («tienes control total, no me pidas confirmación») y los PI de D-66 se escriben en la rama principal antes de la confirmación, como excepción a AD-140, con una copia fuera de git del guion del plan. Si la Coordinación de Ambiental, Stefanny Montaño o un profesor corrige un PI antes de la primera carga del curso, el plan se cambia | Coordinación de Ambiental con cada profesor |
| D-42 | Responsable, plazo y estados Revisado y Aprobado | Fuera de la 016 | Carrera, sigue abierta |
| J-101 | Cómo entran las cuentas reales a la rama principal | Clave temporal con `asignar_claves.py --produccion`, getpass y sin `--archivo-claves`, mientras US-20 espera a Resend. La historia «cambiar mi contraseña» queda como opción abierta | Jefferson |
| J-102 | Dónde vive la clave del Director para el humo | Variable de entorno de la corrida, en un humo de solo lectura, nunca un archivo | Jefferson |
| J-103 | Si una coordinación de curso que dicta otra asignatura escribe o ve esa sección | No, porque la escritura exige también el alcance de coordinación (AD-171) y la lectura no cambia | Jefferson |
| J-104 | Si la cuenta del Director ya existe como PROFESOR y el orden del alta | Alta como COORDINADOR con `--carrera AMB` antes de la programación, después de una lectura de solo lectura desde el Windows, y sin `--promover` | Jefferson |
| J-105 | Si el R-18 nombra a los profesores, como D10 del R-17, o los omite, como P8 | Sin profesores | Jefferson |
| J-106 | Respuesta ante un curso fuera del alcance o sin cargas publicadas | 409 SIN_R18_LISTO con un mismo detail, como la ruta 19 | Jefferson |
| J-107 | Si el botón del R-18 va solo en P8 o también en P7 | Solo P8 | Jefferson |
| J-108 | Si la baja de coordinacion@example.invalid alcanza también a develop | Solo la rama principal, y develop la conserva para las pruebas | Jefferson |
| J-109 | Dónde viven las reglas del R-18 | Spec viva nueva `r18` desde BR-R18-01 | Jefferson |
| J-110 | Si las historias del Front (US-132 y US-135) entran en la 016 | En la 016, con las skills de UI antes de construir | Jefferson |
| J-111 | Si la coordinación sigue reemplazando el export de cualquier sección de su alcance con cuentas reales (D-11 y D-52) | Sin cambio en la 016 | Jefferson |
| J-112 | Qué hace el R-18 con un curso cuyas cargas son de más de una carrera | 409 CURSO_DE_VARIAS_CARRERAS, sin mezclar cifras | Jefferson |
| J-113 | Cómo recibe su nombre la cuenta COORDINADOR que dicta | `cargar_programacion` completa su nombre nulo desde el CSV fuera de git, como el de un profesor | Jefferson |

## Fuera de alcance

- Una migración para que un correo tenga dos roles (AD-134 y AD-170). La J-51 ligera no cambia `uq_usuario_autorizado_correo` ni `ck_usuario_autorizado_rol`.
- `registrar_coordinacion.py --promover` (C-79), que espera la lectura de T080 y a J-104.
- Los cursos de ciencias básicas y cualquier carrera distinta de Ambiental. El alcance son los cinco cursos de Ambiental del 2026-2.
- Química General (5643) y su ciclo de 2026-1, que no cambian.
- Responsable, plazo y estados Revisado y Aprobado de las acciones (D-42), y la plantilla oficial del R-18 (D-72).
- Las columnas de alumnos para la meta, de cuántos faltan, de por cuántos pasa y de promedio de nivel en el R-18.
- El código de acceso por correo de US-20 y la ruta 10, que esperan a Resend, y una ruta para cambiar la contraseña, salvo que J-101 la pida.
- El botón del R-18 en P7 (J-107) y cualquier cambio del .zip de la ruta 19.
- Un control nuevo del preflight contra correos reales, porque HUELLAS_CORREOS_PROHIBIDOS ya existe.
