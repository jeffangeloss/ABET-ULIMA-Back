# Historias candidatas y auditoría del R-18 oficial por curso

**Fecha**: 2026-12-10
**Spec**: 022-r18-oficial, rama `docs/022-r18-oficial` del Back (`wt/back-022`, creada desde `develop` en 52eb9b5, que el 2026-12-10 sigue en 28fb62d con los PR #119 y #120) y del Front (`wt/front-022`, creada en d591e32, con `origin/develop` en c1e7527)
**Estado**: fase 2, auditoría cerrada con tres lentes y el crítico de arquitectura, y resolución del líder aplicada. El contrato que manda es `notas_spec022/decisiones_lider.md`, y donde `notas_spec022/diseno.md` difiere manda el líder
**Entrada**: 34 historias candidatas (C-260 a C-296, con C-268, C-269 y C-289 sin usar), escritas desde cuatro ángulos, que son la coordinación del curso que usa el sistema, el libro oficial, la base con los permisos y la evidencia, y el retiro del R-18 propuesto con su compatibilidad
**Salida**: 28 historias, US-260 a US-287 (26 en P1 y 2 en P2), la tabla de la lista final y las decisiones D-110 a D-115 y J-170 a J-176
**Fuentes**: el pedido de Jefferson del 2026-12-10 y sus dos respuestas, siete informes de lectura (`lector_*.md`), `diseno.md`, `candidatas_a.md` a `candidatas_d.md`, las auditorías de necesidad, tamaño, verificabilidad y crítico, `auditoria_resultado.json`, `prueba_forma.md` y el código de `develop` en las dos copias

El R-17 y el R-18 son los reportes de medición de los indicadores de desempeño (performance indicators, PI) de una sección y de un curso. El Back es el repositorio de la API y el Front el de la interfaz. P1 a P12 numeran las pantallas del Front. C es una candidata, US una historia de usuario, BR una regla de negocio, D una decisión de la carrera, J una decisión de Jefferson, AD una decisión de arquitectura, FR un requisito funcional, SC un criterio de éxito y T una tarea. Un CHECK es una restricción de comprobación de PostgreSQL y una FK una clave foránea.

Privacidad de este archivo. Las notas de origen viven fuera de git y la plantilla adjunta trae nombres de personas reales en el coordinador de la cabecera y en las propiedades del libro. Aquí no entra ninguno. Los datos de los escenarios son inventados, con cuentas `@example.invalid`, códigos de estudiante inventados que empiezan en 99, los cursos 999001 (varias secciones, 901 a 903) y 999002 (una sección, 901), el periodo 2026-2 y la carrera AMB. Las rutas de archivo del Back son relativas a `wt/back-022` y las del Front a `wt/front-022`.

## Input (pedido literal de Jefferson, 2026-12-10)

> a claudia le gusta el trabajo hecho para el R17, ahora tenemos que hacerlo para el R18 que es el análisis respectivo luego de que se han completado todos los R17 de un curso. Si en caso es uno solo, pues prácticamente queda en ese curso como completado

El pedido termina con un emoji de sonrisa que no se copia. Trae como adjunto el reporte oficial de Industrial «REPORTE DE MEDICIÓN DE LOS INDICADORES DE DESEMPEÑO (PI) DE LA ASIGNATURA ÉTICA Y GESTIÓN HUMANA (R18).xlsx», con el curso 560070 del periodo 2025-2, coordinador de asignatura, secciones 901 a 910 y el PI 4.3. La copia de lectura vive en el scratchpad de la sesión y el original sigue en `~/Downloads/`.

### Respuestas de Jefferson (2026-12-10)

| N.º | Pregunta | Respuesta | Qué decide |
| --- | --- | --- | --- |
| 1 | ¿Quién escribe el análisis (cuadros A y B) y firma como «Coordinador» en un curso con varias secciones? | «Coordinación del curso», es decir, cualquier cuenta COORDINADOR que tenga ese curso en su alcance, por fila de carrera o de asignatura en `acceso.coordinacion_alcance`. Con una sola sección, el R-18 se completa solo con lo que declaró el profesor en su R-17 | J-170 y J-172, con la precisión de la regla 7 del líder |
| 2 | ¿Qué pasa con el «R-18 propuesto» de P8 (specs 016 y 017)? | «Reemplazarlo (Recomendado)», un solo botón con el R-18 oficial y, al final del libro, una hoja con el resumen por las categorías de Claudia y la constancia, como en el R-17 | J-171 |

Lo que el pedido ya dice. El R-18 está listo cuando todos los R-17 del curso en el periodo están completos (carga PUBLICADA y declaración vigente completa, BR-R17-12), y con una sola sección el curso queda completo con ese R-17.

## Objetivo del sprint

La coordinación de un curso obtiene el R-18 oficial, con la plantilla de la Coordinación (hojas `I_y_II` y `III_y_IV`), recién cuando todos los R-17 del curso en el periodo están completos. Con un curso de una sección, el R-18 oficial queda completo solo, con el análisis que el profesor declaró en su R-17. Con varias secciones, la coordinación del curso escribe por PI la causa (cuadro A) y la acción (cuadro B), guarda un borrador, declara el análisis del curso y descarga el libro. El R-18 propuesto de las specs 016 y 017 se retira.

## Numeración elegida

`lector_reservas.md` midió los máximos de `develop` y de las copias activas el 2026-12-10 y sugirió US-248, C-254, D-102, J-163, AD-327, FR-122, SC-095, T283 y BR-R18-16 como primeros libres. El líder deja margen a la spec 021 y a so-y-competencias, que el 2026-12-10 ya están en `origin/develop` (PR #119 y #120) con máximos US-247, C-253, AD-326, FR-130, SC-094, T282, J-163, D-101 y BR-MEJORA-27, y fija lo siguiente.

| Serie | Valor de la spec 022 |
| --- | --- |
| Épica | EP-22 |
| Candidatas `C-` | C-260 a C-296 (usadas 34, sin C-268, C-269 ni C-289) |
| Historias `US-` | US-260 a US-287 |
| Decisiones de la carrera `D-` | D-110 a D-115 |
| Decisiones de Jefferson `J-` | J-170 a J-176 |
| Decisiones de arquitectura `AD-` | AD-340 en adelante |
| Requisitos, criterios y tareas | FR-140 en adelante, SC-100 en adelante, T300 en adelante (FR-130 lo usa feat/so-y-competencias) |
| Reglas | BR-R18-16 en adelante y BR-ACCESO-27 en adelante. BR-R18-01 a BR-R18-15 se retiran o se enmiendan con fecha, y BR-R18-12 y BR-R18-14 siguen vivas para la hoja «Resumen por categorías» |
| Rutas y pantalla | rutas 29 a 31, sección 22 del contrato, P12 |
| Base | V1_19 (la más alta hoy es V1_18, `db/migration/V1_18__enlace_de_activacion.sql`) y consulta de control Q26 (Q25 es la última, `db/plataforma/neon/controles_neon.sql:208`) |

## Método

Cada candidata parte refutada y sobrevive solo si resiste las tres lentes de la skill `specs-back-front` (necesidad, solapamiento y tamaño, y verificabilidad contra el código y la base). El crítico de arquitectura califica las decisiones técnicas con SE_SOSTIENE, CAMBIAR o DUDOSA. Una candidata queda en el sprint si al menos dos lentes no la sacan, y sacarla significa REFUTADA o MOVER_A_DESPUES. Un FUSIONAR o un PARTIR se aplica aunque las demás lentes la dejen en pie, y cada CORREGIR entra al texto de la historia que resulta. El líder junta los veredictos y su resolución manda sobre la regla cuando difieren, y cada diferencia se dice en el veredicto final.

## Mapas de lectura

Siete lectores revisaron el código y las notas en solo lectura. Aquí va el resumen de cada informe con sus hallazgos clave y su lugar en el código. Las citas se releyeron contra `wt/back-022` y `wt/front-022`. Lo que el lector marcó como NO ENCONTRADO o NO VERIFICADO se conserva así.

### Acceso y roles (`lector_acceso.md`)

- Solo hay dos roles, PROFESOR y COORDINADOR (`db/migration/V1_09__crear_acceso.sql:27`). Una fila de `acceso.coordinacion_alcance` con asignatura y periodo equivale a una coordinación de curso, y la fila de carrera a una coordinación de carrera (`db/migration/V1_14__crear_coordinacion_alcance.sql:13`, `specs/features/acceso/acceso.spec.md:175-177`, `app/permisos.py:66-72`).
- La ruta 22 es de solo lectura y admite a cualquier COORDINADOR activo mediante `puede_ver_avance` (`app/permisos.py:172-175`). El profesor recibe 403 (`app/rutas/resumen_curso.py:194-195`). Hoy nadie escribe un R-18, porque la escritura de la coordinación de curso quedó reservada para él (`app/permisos.py:218-219`).
- La ruta 17 entrega por sección si el R-17 está listo y su motivo (`app/rutas/avance.py:52-58`), pero ningún campo dice que el curso está completo. NO ENCONTRADO, por lo que se deriva de que todas las secciones visibles estén listas.
- Una sección sin docente cuenta como sección del curso, porque `secciones_visibles` no exige fila de docente a la coordinación (`app/permisos.py:80-87`).
- `acceso.usuario_autorizado.nombre` es `varchar(120)` y admite nulo (`db/migration/V1_16__nombre_del_usuario.sql:9-12`), y solo sale en D10 del R-17 (`abet_carga/r17.py:354`, BR-ACCESO-15 en `specs/features/acceso/acceso.spec.md:196-198`). El rótulo «Coordinador:» no tiene respaldo en el código y choca con BR-R18-05 (`specs/features/r18/r18.spec.md:68`), lo que obliga a una enmienda.
- Las cuentas reales de coordinación y cuántas tienen nombre son NO VERIFICADO, porque no se consultó la base. En el repositorio solo hay cuentas inventadas.

### Lo que dijo Claudia y las decisiones abiertas (`lector_claudia.md`)

- El R-17 se mostró a Claudia en una demostración del 2026-12-09, con la sección 410 de 450002 sobre una base local desechable. Ninguna nota registra su reacción. NO ENCONTRADO.
- El R-18 oficial de Industrial trae por PI el instrumento, su descripción, el porcentaje, la meta y el «Plan de acción» automático. Los cuadros A y B son por PI, y la instrucción pide llenar ambos si el indicador sale menor a 80 % y solo el B si lo supera. Quién escribe A y B no está escrito en ninguna nota. La firma dice «Firma del Coordinador de Asignatura».
- Las secciones de Ambiental 2026-2 que citan las notas son una por curso (450001, 450002, 450003, 450004 y 450046), así que el curso de una sección es el caso real de hoy.
- Siguen abiertas D-72 (plantilla oficial) y D-78 a D-82. El mensaje a Claudia y a Mechelle lo envía Jefferson, y no hay constancia de envío.

### Front y pantallas (`lector_front.md`)

- P8 monta `BotonDelR18` solo con un curso y un periodo a la vista (`src/pantallas/ResumenCurso.tsx:82` y `:98-103`), con el texto «Descargar el R-18 del curso (propuesta)» y su aviso (`src/componentes/BotonDelR18.tsx:9-12`). P7 cuenta «N de M secciones con R-17 listo» (`src/pantallas/Avance.tsx:77-78`) y traduce los tres motivos (`src/pantallas/Avance.tsx:53-57`).
- El formulario del profesor es `src/componentes/AnalisisPorIndicador.tsx` (687 líneas). Solo exporta el tipo `Textos` (`:41`). Sus piezas `GrupoDeCategorias` (`:177`) y `Campo` (`:268`), el guardado a los 2,5 s con tope de 15 s (`:46-47`) y el botón deshabilitado (`:679`) se reutilizan como patrón, pero no tal cual, porque las rutas 13 a 16 son por carga.
- La ruta más alta del contrato es la 28 (`docs/03-api/contrato.md:64`) y la sección más alta la 21 (`docs/03-api/contrato.md:1587`). La ruta 29 y la sección 22 quedan libres.
- El MASTER.md exige el orden sistema de diseño primero y pantalla después, tokens por nombre, `max-w-3xl` para una pantalla que no es tablero (`design-system/abet-ulima/MASTER.md:193`) y fija la palabra «propuesta» en el botón del R-18 (`:96`, `:98` y `:205`), regla que esta spec cambia.

### Plantilla oficial (`lector_plantilla.md`)

- El libro adjunto trae cuatro hojas, `I_y_II`, `III_y_IV`, «Información por asignatura » (con espacio final) y la oculta «Indicadores por curso» (comprobado en `xl/workbook.xml` de la copia de lectura). La forma redondeada con «Código: SIG-01-3-FI-R-18», «Fecha: 10/062025» (con la errata) y «Versión: N° 2» está en `xl/drawings/drawing1.xml`.
- `I_y_II` trae B7 «Carrera de …» con la carrera dentro del texto, D11 el código, D12 la asignatura, D13 el coordinador, D14 la fecha con formato `mm-dd-yy` y H14 el periodo. La sección I tiene dos filas de PI y la II dos bloques de 44 filas de sección, con F y G como conteos de los niveles 1 y 2 y 3 y 4, H como calificados e I como porcentaje.
- `III_y_IV` trae por PI el porcentaje, la meta como 0.8 literal y el «Plan de acción» con un IF sobre 80 % que, en su versión no lograda, agrega la lista «Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura». La instrucción de B10 dice «menor a 80%». Los cuadros A y B son un solo rango vacío cada uno en la plantilla.
- La hoja «Información por asignatura » es el mapa de Industrial y no de Ambiental. La plantilla trae piezas ajenas que hay que vaciar, entre ellas el enlace externo, el nombre `Asignatura`, los comentarios, la tabla de la hoja oculta y el área de impresión cortada en la fila 59.
- Ampliar a seis PI exige insertar filas en la sección I y repetir bloques de 49 filas, con sus combinaciones y referencias, y reponer el logotipo y la forma, que openpyxl pierde al guardar (`plantillas/README.md:41`).

### El R-17 y las rutas 14 a 16 (`lector_r17.md`)

- `abet_carga/r17.py` abre la plantilla (`:114`) y su hoja `Cursos de Carrera` (`:116`), admite hasta seis PI (`TOPE_DE_PI`, `:125`), ampliar con `_ampliar_plantilla` (`:453`), recompone el logotipo con `_logotipo` (`:560`) y arma la Constancia con `_hoja_constancia` (`:740`).
- La disponibilidad por sección es `disponibilidad()` (`abet_carga/r17.py:277-297`), con SIN_CARGA_PUBLICADA (`:292`), SUPERA_PLANTILLA (`:293-294`) y DECLARACION_PENDIENTE. La declaración vigente es la de mayor `declaracion_id` (`:210`).
- Los cuadros A y B del R-17 son un solo texto por cuadro con un bloque por PI, armado por `componer_recuadros` (`:591`), con `lineas_del_recuadro` (`:615`) y `alto_de_fila_final` (`:624`). El R-17 no usa las categorías.
- La ruta 15 es `PUT /cargas/{id}/mejora/borrador` (`app/rutas/mejora.py:460`) y la 16 `POST …/mejora/declaracion` (`:525`), con el 409 de tipo contra el semáforo (`:505-506`), el 409 de regla sin definir (`:563-564`), el 422 de análisis incompleto (`:573-574`) y `normalizar` (`:183`). Las categorías son cuatro códigos en `abet_carga/categorias.py:28`.
- Reutilizables sin cambios para otro libro, `celdas.escribir` (`abet_carga/celdas.py:27`), `componer_recuadros`, `alto_de_fila_final`, `profesores_de_d10` (`abet_carga/r17.py:354`) y `disponibilidad`.

### El R-18 propuesto (`lector_r18prop.md`)

- `abet_carga/r18.py` arma un libro de seis hojas con openpyxl y sin plantilla (`HOJAS` en `:60`, plan de acción en `:80-82`, `armar` en `:167`, `_bloques` en `:374` y `_tabla_de_conteo` en `:446`). La ruta 22 es `GET /resumen-curso/r18.xlsx` (`app/rutas/resumen_curso.py:186-219`) con el guardián `puede_ver_avance` (`:194-195`) y el nombre `_PROPUESTA` (`:215`).
- Hoy el libro se genera aunque falten R-17. Solo falla sin ninguna carga publicada (`abet_carga/r18.py:179`), y una sección sin declaración sale con una fila «Pendiente» (`:309-312`). Los dos 409 hablan de «carga publicada» y de «propuesto» (`app/rutas/resumen_curso.py:84-85`).
- Convivir con el propuesto es barato y reemplazarlo es caro. El lector contó 66 escenarios en ocho archivos `.feature` y 73 con dos humos, y pruebas de pytest, Vitest y Playwright que nombran el botón y el nombre del archivo (`e2e/humo_r18.spec.ts:21-22`, `e2e/humo.spec.ts:277`).
- El botón del Front rechaza una respuesta que no sea `spreadsheetml`, toma el nombre de `content-disposition` y, si no lo valida, usa el nombre por defecto con `_PROPUESTA` (`src/servicios/api.ts:564-580`, patrón en `:448`).

### Reservas de numeración (`lector_reservas.md`)

- Máximos en `develop` y en las copias al 2026-12-10, entre ellos US-233 y US-247 (`wt/back-021`), C-232 y C-253, AD-305 y AD-326, FR-108 y FR-121, SC-084 y SC-094, T212 y T282, EP-20 y EP-21, BR-R18-15, BR-ACCESO-26, ruta 28, sección 21 del contrato, P11 y V1_18.
- Choques detectados. J-160 y J-161 de so-y-competencias caen en el rango que las notas de la 021 reservan, BR-MEJORA-26 lo usan las dos, y la 021 ya superó varias de sus reservas (AD-326, FR-121, SC-094, T282). La ruta 29, la sección 22, P12, V1_19 y la spec 022 están libres.
- `wt/front-esqueleto-p2` no existe en disco, aunque su rama `fix/esqueleto-p2` sí existe en el remoto.

## Hechos comprobados en el código que cambian varias candidatas a la vez

- Un escenario corre en un solo ejecutor. `tests/aceptacion/pasos/test_lectura_gherkin_es.py:1173-1199` exige que cada escenario de la spec 016 vaya a pytest-bdd, a Vitest (`@delegado_a_vitest`) o a Playwright (`@playwright`), nunca a dos. Los escenarios que mezclan una frase de pantalla con una fila de `abet.r18_*` se parten en uno de pantalla y uno de base.
- El nombre de una persona no sale en pantalla. BR-ACCESO-15 deja `acceso.usuario_autorizado.nombre` solo en D10 del R-17 (`specs/features/acceso/acceso.spec.md:196-198`) y el COMMENT de V1_16 lo repite (`db/migration/V1_16__nombre_del_usuario.sql:31`). La salida sin enmienda es no mostrar nombres en P12, y la salida con enmienda es escribir el nombre solo en D13 del libro, con un `COMMENT ON COLUMN` nuevo en V1_19.
- Las categorías van en el orden del catálogo. `abet.categorias_canonicas` (`db/migration/V1_17__clasificacion_de_causas_y_acciones.sql:27`) y `abet_carga/categorias.py:28` fijan CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR. Una lista como `[METODOLOGIA, CONTENIDO]` la rechaza el CHECK.
- Una declaración trae las dos listas de categorías llenas o las dos vacías (`ck_mejora_declaracion_pi_clasificacion`, `db/migration/V1_17__clasificacion_de_causas_y_acciones.sql:55`).
- Los 409 no llevan código. La API responde solo `{"detail": mensaje}` (`app/configuracion.py:187-189`), así que un «409 con el código R17_PENDIENTES» se prueba por el texto del detail.
- Una carga con más de seis PI da SUPERA_PLANTILLA (`abet_carga/r17.py:125` y `:293-294`) y una sin PI da SIN_CARGA_PUBLICADA (`:292`). Esa sección deja el R-18 en 409 antes de cualquier 422 de «más de seis PI», que solo se alcanza si cada carga mide seis PI o menos y la unión del curso pasa de seis.
- `_violacion()` de `app/rutas/mejora.py:436-449` relanza toda restricción que no conoce, así que un CHECK nuevo `ck_r18_*` saldría como 500 y no como 422 si no se extiende el mapeo.
- `db/plataforma/neon/crear_rol_app.sql:204-240` compara con cadenas exactas las tablas y columnas que escribe el rol de la aplicación, de modo que V1_19 obliga a ampliarlas en el mismo cambio.
- `scripts/preflight.sh:71` y `:252-253` rechazan toda planilla fuera de `plantillas/R017_ambiental_general.xlsx` (`.gitignore:21` la exceptúa solo a ella), así que la plantilla del R-18 exige una segunda ruta exacta.
- La meta del curso es nula cuando las secciones tienen reglas distintas (`abet_carga/resultados.py:152-164`), de modo que el curso no admite análisis hasta igualarlas (D-115).
- Los conteos de las pruebas de lectura del Gherkin pasan de 106 y 118 a 74 y 86 en la 017 (5 + 13 + 14 = 32 escenarios del R-18 propuesto) y de 69 y 80 a 42 y 46 en la 016, según la lente de verificabilidad (`tests/aceptacion/pasos/test_lectura_gherkin_es.py:1197-1199` y `:1249-1252`).
- Los datos de las candidatas usan dos periodos (2026-2 en el ángulo A y 2026-1 en el C) y códigos de estudiante inventados. Los `.feature` fijan uno solo, el 2026-2, con los cursos 999001 y 999002.

## Candidatas

Cada candidata va en forma compacta, con su rol y pantalla, la historia, la prioridad que traía y su base. Los escenarios completos viven en `notas_spec022/candidatas_a.md` a `candidatas_d.md` y no se copian.

### Ángulo A, la coordinación que usa el sistema (C-260 a C-267)

#### C-260. Entrar a P12 «R-18 del curso» desde P8 y desde P7

- **Rol y pantalla.** Coordinación del curso (toda cuenta COORDINADOR con el curso en su alcance), P12 nueva con las entradas desde P8 y P7.
- **Historia.** Como coordinación del curso, quiero abrir el R-18 del curso desde el resumen del curso y desde el avance del registro, para llegar al análisis del curso sin buscar una pantalla aparte.
- **Prioridad.** P1
- **Base.** Ninguna tabla nueva. P8 monta `BotonDelR18` solo cuando la vista trae un curso y un periodo (`src/pantallas/ResumenCurso.tsx:82` y `:98-103`), con el texto «Descargar el R-18 del curso (propuesta)» (`src/componentes/BotonDelR18.tsx:9-12`). P7 ya ofrece por curso «Ver el resumen del curso» y «Ver el histórico por profesor» (`src/pantallas/Avance.tsx:191-198`). La ruta 22 responde 403 a quien no es COORDINADOR (`app/rutas/resumen_curso.py:194-195`, con `permisos.puede_ver_avance` en `app/permisos.py:172-175`). La ruta 29 propuesta lee las secciones con `permisos.secciones_visibles()` (`app/permisos.py:134`) filtradas por asignatura, como la ruta 22 (`app/rutas/resumen_curso.py:204-205`).

#### C-261. Ver qué R-17 faltan antes del R-18

- **Rol y pantalla.** Coordinación del curso, P12.
- **Historia.** Como coordinación del curso, quiero ver cuántas secciones tienen el R-17 completo y, de las que faltan, cuál es y por qué, para saber a quién pedirle qué antes de que el R-18 esté listo.
- **Prioridad.** P1
- **Base.** Sin tabla nueva. La ruta 29 propuesta devuelve por sección `numero`, `listo` y `motivo`, y por curso `listo` y `una_seccion`, con la regla de `r17.disponibilidad()` (`abet_carga/r17.py:277-297`) y sus tres motivos SIN_CARGA_PUBLICADA, SUPERA_PLANTILLA y DECLARACION_PENDIENTE. P7 ya traduce los motivos (`src/pantallas/Avance.tsx:53-57`) y cuenta «N de M secciones con R-17 listo» (`src/pantallas/Avance.tsx:77-78`). Una sección sin docente cuenta y bloquea.

#### C-262. El curso de una sección queda completo con su R-17

- **Rol y pantalla.** Coordinación del curso, P12 en lectura.
- **Historia.** Como coordinación del curso que tiene una sola sección, quiero que el R-18 quede completo en cuanto el R-17 de esa sección lo está, con lo que declaró el profesor, para no escribir dos veces el mismo análisis.
- **Prioridad.** P1
- **Base.** Sin escritura. Lee la declaración vigente de la carga, que es la de mayor `declaracion_id` (`abet_carga/r17.py:210`), y sus filas de `abet.mejora_declaracion_pi`. Los profesores salen de la regla de D10 (`abet_carga/r17.py:354`). La ruta 29 responde `una_seccion` verdadero y `puede_editar` falso.

#### C-263. Escribir por PI la causa y la acción del curso, con categorías y guardado automático

- **Rol y pantalla.** Coordinación del curso, P12 con formulario.
- **Historia.** Como coordinación del curso de varias secciones con todos los R-17 completos, quiero escribir por PI la causa (cuadro A) y la acción (cuadro B) del curso y marcar sus categorías, con un borrador que se guarda solo, para armar el análisis del curso sin perder lo escrito.
- **Prioridad.** P1
- **Base.** Nuevas en V1_19, `abet.r18_borrador` y `abet.r18_borrador_pi`, con la clave del curso y los CHECK de V1_15 (`db/migration/V1_15__mejora_borrador_y_declaracion.sql:41`) y de V1_17. La ruta 30 propuesta es el espejo de la ruta 15 (`app/rutas/mejora.py:460`), con `normalizar()` (`app/rutas/mejora.py:183`) y el 409 de versión. El formulario sigue el patrón de `Campo` (`src/componentes/AnalisisPorIndicador.tsx:268`), con guardado a los 2,5 s y a lo sumo a los 15 s (`:46-47`).

#### C-264. Declarar el análisis del curso y leerlo después

- **Rol y pantalla.** Coordinación del curso, P12.
- **Historia.** Como coordinación del curso de varias secciones, quiero guardar la declaración del análisis del curso cuando cada PI tiene causa, acción y categorías, y después leer qué se declaró, quién y cuándo, para que el R-18 lleve un análisis cerrado y firmado.
- **Prioridad.** P1
- **Base.** Nuevas en V1_19, `abet.r18_declaracion` (solo INSERT, vigente la de mayor id) y `abet.r18_declaracion_pi`, con la coherencia entre tipo y semáforo (`db/migration/V1_15__mejora_borrador_y_declaracion.sql:79`). La ruta 31 propuesta es el espejo de la ruta 16 (`app/rutas/mejora.py:525`), con el 422 de análisis incompleto (`app/rutas/mejora.py:573-574`) y el 409 de versión. El botón se deshabilita como el del profesor (`src/componentes/AnalisisPorIndicador.tsx:679`).

#### C-265. Ver lo que declaró cada sección para sintetizar

- **Rol y pantalla.** Coordinación del curso, P12 (bloque de ayuda junto al formulario de cada PI).
- **Historia.** Como coordinación del curso de varias secciones, quiero ver por PI lo que declaró cada sección, con su tipo, sus categorías y los conteos por categoría, para escribir la síntesis del curso sin abrir cada R-17.
- **Prioridad.** P1
- **Base.** Sin escritura. Lee `abet.mejora_declaracion_pi` de la declaración vigente de cada carga del curso y las cifras por sección de `resultados.cifras_del_curso()` (`abet_carga/resultados.py:227`). La regla de conteo existe en el R-18 propuesto, con un texto contado una vez en cada categoría que marca (BR-R18-12 en `specs/features/r18/r18.spec.md:110` y `_tabla_de_conteo` en `abet_carga/r18.py:446`).

#### C-266. Saber que el análisis quedó desactualizado y declararlo otra vez

- **Rol y pantalla.** Coordinación del curso, P12.
- **Historia.** Como coordinación del curso de varias secciones, quiero que P12 avise cuando una sección cambió su carga o su declaración después de la declaración del análisis, y conservar los textos en el borrador, para revisar el análisis y declararlo de nuevo sin entregar un R-18 viejo.
- **Prioridad.** P2
- **Base.** Nueva en V1_19, `abet.r18_declaracion_seccion` (`declaracion_id`, `seccion_id`, `carga_id`, `mejora_declaracion_id`), la foto de los R-17 que cubrió la declaración. La ruta 29 la compara con la carga PUBLICADA vigente y con la declaración vigente de cada sección, y responde `desactualizada`. Un reemplazo de carga es posible hoy (`app/permisos.py:199-205`) y el profesor puede declarar de nuevo (`abet_carga/r17.py:210`).

#### C-267. Descargar el R-18 oficial desde P12

- **Rol y pantalla.** Coordinación del curso, P12.
- **Historia.** Como coordinación del curso, quiero descargar el R-18 con la plantilla oficial desde P12 cuando el curso está completo, y entender por qué no puedo cuando falta algo, para subir a Blackboard el reporte que pide la carrera.
- **Prioridad.** P1
- **Base.** Sin escritura. Lee la declaración vigente del curso, o con una sección la del R-17. La ruta 22 conserva su dirección (`app/rutas/resumen_curso.py:186`) y hoy fija el nombre `_PROPUESTA` (`app/rutas/resumen_curso.py:215`). La espera y el error siguen a `BotonDelR18`, y el nombre por defecto del Front es `src/servicios/api.ts:576`.

### Ángulo B, el libro oficial (C-270 a C-279)

#### C-270. Plantilla oficial del R-18 vaciada, con origen reproducible

- **Rol y pantalla.** Equipo que mantiene el sistema, sin pantalla.
- **Historia.** Como equipo que mantiene el sistema, quiero la plantilla oficial del R-18 vaciada en `plantillas/R018_oficial.xlsx`, con su origen escrito en `plantillas/README.md`, para que el generador parta del formato de la Coordinación sin datos de personas ni piezas ajenas y para que cualquiera pueda repetir el vaciado y obtener los mismos bytes.
- **Prioridad.** P1
- **Base.** Ninguna tabla. Archivos nuevos `plantillas/R018_oficial.xlsx`, un apartado en `plantillas/README.md` y `tests/test_plantilla_r18.py`. El preflight admite hoy una sola plantilla (`scripts/preflight.sh:71` y `:252-253`, `.gitignore:21`), así que se amplía con una segunda ruta exacta. El precedente de vaciado del R-17 está en `plantillas/README.md:7`.

#### C-271. Cabecera y secciones I y II con valores y formatos de la plantilla

- **Rol y pantalla.** Coordinación del curso (cuenta COORDINADOR con el curso en su alcance), P12 «R-18 del curso» (propuesta del brief de diseño) y la descarga de la ruta 22.
- **Historia.** Como coordinación del curso, quiero que el R-18 llene la cabecera y las secciones I y II de `I_y_II` con valores escritos y no con fórmulas, una fila por sección dentro del bloque de cada PI, para que el libro se lea igual en cualquier visor y cada cifra cuadre con la ruta 20.
- **Prioridad.** P1
- **Base.** `abet.asignatura`, `abet.carrera`, `abet.pi`, `abet.plan_medicion`, `resultados.cifras_del_curso()` (`abet_carga/resultados.py:227`), `resultados.resumen_sobre()` (`abet_carga/resultados.py:254`) y el escritor común `celdas.escribir()` (`abet_carga/celdas.py:27`). Los valores se escriben sin fórmulas, porque la plantilla calcula H7 con un IF y la caché de H8 queda inconsistente según `lector_plantilla.md`.

#### C-272. Ampliación a seis PI y a más de 44 secciones por bloque

- **Rol y pantalla.** Coordinación del curso, P12 y la ruta 22.
- **Historia.** Como coordinación del curso con hasta seis PI o con más de 44 secciones, quiero que el libro amplíe las filas de la plantilla en vez de truncar el reporte, para que todo PI y toda sección del curso aparezcan con el formato oficial.
- **Prioridad.** P1
- **Base.** `abet.plan_medicion` y `permisos.secciones_visibles()` (`app/permisos.py:134`). La plantilla trae dos filas de PI y dos bloques de 44 secciones, y el R-17 admite seis PI (`abet_carga/r17.py:125`) con el precedente de `_ampliar_plantilla()` (`abet_carga/r17.py:453`). Una carga con más de seis PI da SUPERA_PLANTILLA (`abet_carga/r17.py:293-294`).

#### C-273. Sección III con la meta del conjunto de reglas, el «Plan de acción» literal y los cuadros A y B compuestos por PI

- **Rol y pantalla.** Coordinación del curso, P12 y la ruta 22.
- **Historia.** Como coordinación del curso, quiero que la hoja `III_y_IV` traiga por PI el porcentaje del curso, la meta de su conjunto de reglas, el «Plan de acción» con el texto de la plantilla y los cuadros A y B con un bloque por PI, para entregar el análisis en el formato que pide la Coordinación.
- **Prioridad.** P1
- **Base.** Meta del conjunto de reglas y cifras de `cifras_del_curso()`. La plantilla escribe la meta como 0.8 literal y el IF de H7 con 80 % (comprobado en la copia de lectura). El R-18 propuesto recortó el texto de no logrado antes de la lista de talleres (`abet_carga/r18.py:80-82`, D-79 de la spec 017) y el R-17 compone un bloque por PI con `componer_recuadros()` (`abet_carga/r17.py:591`). Con una sección los textos salen de `abet.mejora_declaracion_pi`, y con varias de `abet.r18_declaracion_pi`.

#### C-274. Logotipo e identificación SIG-01-3-FI-R-18

- **Rol y pantalla.** Coordinación del curso, sin pantalla propia (se ve en el libro descargado).
- **Historia.** Como coordinación del curso, quiero que el R-18 muestre el logotipo y la identificación «Código, SIG-01-3-FI-R-18 / Fecha / Versión» de la plantilla, para que el documento se reconozca como el formato del sistema de gestión de la Facultad.
- **Prioridad.** P2
- **Base.** Ninguna tabla. El logotipo es `plantillas/R017_logotipo.png`, que se reinserta como en `abet_carga/r17.py:560`. La forma con «Código: SIG-01-3-FI-R-18», «Fecha: 10/062025» y «Versión: N° 2» está en `xl/drawings/drawing1.xml` de la copia de lectura, y openpyxl pierde siempre las formas (`plantillas/README.md:41`).

#### C-275. Franja PROVISIONAL, nombre del archivo y propiedades del libro

- **Rol y pantalla.** Coordinación del curso, P12 y la ruta 22.
- **Historia.** Como coordinación del curso, quiero que el R-18 diga PROVISIONAL en la hoja, en el nombre y en el título cuando alguna sección tiene reglas provisionales, y que el archivo se llame con el código y el periodo, para no confundir un borrador con el reporte oficial al archivarlo.
- **Prioridad.** P1
- **Base.** `abet.v_r17_por_pi.provisional` (`db/migration/R__vista_r17_por_pi.sql:25`) y el estado del conjunto de reglas de cada sección. El nombre actual lleva `_PROPUESTA` (`app/rutas/resumen_curso.py:215`) y la cabecera `Cache-Control: no-store` se conserva. La franja y el título siguen a BR-R17-05 y BR-R17-06.

#### C-276. Hoja «Resumen por categorías»

- **Rol y pantalla.** Coordinación del curso, P12 y la ruta 22.
- **Historia.** Como coordinación del curso, quiero una hoja «Resumen por categorías» después de las dos hojas oficiales, con los conteos por categoría de Claudia y lo que declaró cada sección por PI, para sustentar el análisis del curso sin abrir cada R-17.
- **Prioridad.** P1
- **Base.** `abet.mejora_declaracion` y `abet.mejora_declaracion_pi` de la declaración vigente de cada carga, con `abet.categorias_canonicas` (`db/migration/V1_17__clasificacion_de_causas_y_acciones.sql:27`). Las reglas son BR-R18-04, BR-R18-12 (`specs/features/r18/r18.spec.md:110`) y BR-R18-14 (`specs/features/r18/r18.spec.md:122`). Los códigos de categoría están en `abet_carga/categorias.py:28`.

#### C-277. Hoja «Constancia» del R-18

- **Rol y pantalla.** Coordinación del curso, P12 y la ruta 22.
- **Historia.** Como coordinación del curso, quiero una hoja «Constancia» al final del libro que diga de dónde sale cada cifra y qué R-17 y qué análisis cubre el reporte, para respaldar el R-18 ante una auditoría de ABET.
- **Prioridad.** P1
- **Base.** `abet.carga`, `abet.mejora_declaracion` (`db/migration/V1_15__mejora_borrador_y_declaracion.sql:49-54`), el conjunto de reglas de cada sección y, con varias secciones, `abet.r18_declaracion` y `abet.r18_declaracion_seccion`. La Constancia del R-17 es el modelo (`abet_carga/r17.py:740`).

#### C-278. «Coordinador:» y «Fecha:» según el curso tenga una o varias secciones

- **Rol y pantalla.** Coordinación del curso y profesor de un curso de una sección, P12 y la ruta 22.
- **Historia.** Como coordinación del curso, quiero que «Coordinador:» y «Fecha:» digan quién hizo el análisis y cuándo, con los profesores y la fecha del R-17 en un curso de una sección y con la cuenta que declaró en uno de varias, para que el R-18 nombre al responsable real del análisis.
- **Prioridad.** P1
- **Base.** Con una sección, `acceso.docente_seccion`, `acceso.usuario_autorizado.nombre` (`db/migration/V1_16__nombre_del_usuario.sql:9-12`) y `abet.mejora_declaracion.declarada_en`. Con varias, `abet.r18_declaracion.declarada_por` y `declarada_en` unidas con el nombre. BR-ACCESO-15 deja el nombre solo en D10 del R-17 (`specs/features/acceso/acceso.spec.md:196-198`) y se enmienda para D13 del R-18.

#### C-279. Privacidad del R-18 oficial

- **Rol y pantalla.** Equipo que mantiene el sistema y coordinación del curso, sin pantalla.
- **Historia.** Como equipo que mantiene el sistema, quiero que el R-18 no lleve códigos ni correos de estudiantes ni datos de personas fuera de D13, en ninguna parte del zip, para que el libro pueda circular entre la coordinación y la carrera sin exponer a nadie.
- **Prioridad.** P1
- **Base.** Ninguna tabla. Los textos ya pasan el CHECK sin códigos de 8 dígitos ni correos de V1_15 (`db/migration/V1_15__mejora_borrador_y_declaracion.sql:41`). El registro de la descarga es `_registrar_r18()` (`app/rutas/resumen_curso.py:222`). Las reglas vigentes son BR-R18-05 (`specs/features/r18/r18.spec.md:68`) y BR-R18-15 (`specs/features/r18/r18.spec.md:127`).

### Ángulo C, base, vigencia, permisos y evidencia (C-280 a C-288)

#### C-280. V1_19 crea el borrador y la declaración del análisis del curso, espejo de V1_15 y V1_17

- **Rol y pantalla.** Administrador de la base, sin pantalla.
- **Historia.** Como administrador de la base, quiero que V1_19 cree el borrador y la declaración del análisis del curso con las mismas restricciones que el análisis por indicador de una carga, para que ningún texto con códigos o correos, ninguna categoría ajena y ningún tipo incoherente con el semáforo entre por la API ni por un guion.
- **Prioridad.** P1
- **Base.** Nuevas en V1_19, `abet.r18_borrador`, `abet.r18_borrador_pi`, `abet.r18_declaracion` y `abet.r18_declaracion_pi`, con la clave del curso (`periodo_id`, `asignatura_id`) y las restricciones de V1_15 (`db/migration/V1_15__mejora_borrador_y_declaracion.sql:21-94`) y de V1_17. Hoy no existe dónde guardar el análisis del curso, porque la escritura de la coordinación de curso queda para el R-18 (`app/permisos.py:218-219`).

#### C-281. La declaración del curso guarda la foto de las secciones y de los R-17 que cubre

- **Rol y pantalla.** Coordinación del curso y administrador de la base, sin pantalla (la lee la Constancia del libro y la ruta 29).
- **Historia.** Como coordinación del curso, quiero que cada declaración del análisis guarde qué sección, qué carga y qué declaración del R-17 tenía delante, para que el sistema sepa cuándo el análisis deja de corresponder a los R-17 vigentes y la Constancia diga qué cubrió.
- **Prioridad.** P1
- **Base.** Nueva en V1_19, `abet.r18_declaracion_seccion`, solo INSERT, con cuatro claves foráneas compuestas hacia `uq_r18_declaracion_curso`, `uq_seccion_extendida` (`db/migration/V1_01__crear_organizacion.sql:63`), `uq_carga_seccion` (`db/migration/V1_07__crear_registro_cargas.sql:48`) y `uq_mejora_declaracion_carga` (`db/migration/V1_15__mejora_borrador_y_declaracion.sql:57`).

#### C-282. El Back calcula si todos los R-17 del curso están completos

- **Rol y pantalla.** Coordinación del curso, P12 (y P7 y P8, que enlazan a ella).
- **Historia.** Como coordinación del curso, quiero que el Back diga si cada sección del curso tiene su R-17 completo y cuántas faltan, para no escribir ni descargar un R-18 sobre R-17 a medias y saber a qué sección pedirle que termine.
- **Prioridad.** P1
- **Base.** Solo lectura. Función nueva propuesta `r18.estado_del_curso()` sobre `permisos.secciones_visibles()` filtradas por asignatura (`app/permisos.py:134`) y `r17.disponibilidad()` (`abet_carga/r17.py:277-297`), en una transacción de solo lectura (`app/rutas/resumen_curso.py:75`). Hoy la ruta 22 genera el libro aunque falten R-17, porque solo falla sin ninguna carga publicada (`abet_carga/r18.py:179`).

#### C-283. Solo la coordinación del curso escribe el análisis, y el profesor recibe 403

- **Rol y pantalla.** Coordinación del curso y profesor, P12.
- **Historia.** Como coordinación del curso, de carrera o de asignatura, quiero ser la única que guarda el borrador y declara el análisis de un curso de varias secciones, para que la firma de «Coordinador» corresponda a quien tiene el curso en su alcance y un profesor no escriba sobre las secciones de otros.
- **Prioridad.** P1
- **Base.** Función nueva propuesta `permisos.puede_escribir_r18()`, verdadera para una cuenta COORDINADOR activa con alguna sección de la asignatura en `secciones_visibles()` (`app/permisos.py:66-87`). Las rutas 30 y 31 repiten el orden de errores de las rutas 15 y 16 (`app/rutas/mejora.py:10-12`), la repetición ante 40001 (`app/rutas/mejora.py:476-486`) y el 422 de un CHECK en lugar de un 500 (`app/rutas/mejora.py:436-449`), que hoy relanza toda restricción desconocida.

#### C-284. El análisis queda desactualizado cuando una sección reemplaza su carga o vuelve a declarar

- **Rol y pantalla.** Coordinación del curso, P12.
- **Historia.** Como coordinación del curso, quiero que el sistema marque el análisis como desactualizado cuando una sección reemplaza su carga o declara de nuevo su R-17, para no entregar un R-18 cuyo análisis habla de cifras o textos que ya no son los vigentes.
- **Prioridad.** P1
- **Base.** Solo lectura. Compara la foto de `abet.r18_declaracion_seccion` con la carga PUBLICADA actual (`reemplaza_carga_id` en `db/migration/V1_07__crear_registro_cargas.sql:39`) y con el máximo `declaracion_id` de la carga (`abet_carga/r17.py:210`). Función propuesta `r18.vigencia()`, que alimenta el campo `desactualizada` de la ruta 29 y el 409 de la ruta 22.

#### C-285. La ruta 22 entrega el R-18 oficial solo con todos los R-17 completos y el análisis vigente

- **Rol y pantalla.** Coordinación (de carrera o de curso), P12 y P8.
- **Historia.** Como coordinación, quiero que la descarga del R-18 responda con un error claro cuando faltan R-17, cuando el curso de varias secciones no tiene análisis declarado o cuando el análisis está desactualizado, para no recibir nunca un R-18 incompleto con apariencia de oficial.
- **Prioridad.** P1
- **Base.** Solo lectura, en una transacción de solo lectura (`app/rutas/resumen_curso.py:75`). La ruta 22 hoy dice «carga publicada» y «propuesto» (`app/rutas/resumen_curso.py:84-85`) y conserva el 409 de varias carreras. Orden propuesto 401, 403, 422 de periodo y de asignatura, 409 sin secciones al alcance (J-106, `app/rutas/resumen_curso.py:211`), 409 de varias carreras, 409 de R-17 pendientes, 409 sin análisis, 409 desactualizado y 422 de más de seis PI.

#### C-286. Permisos del rol de la aplicación y consulta de control Q26 para el análisis del curso

- **Rol y pantalla.** Administrador de la base, sin pantalla.
- **Historia.** Como administrador de la base, quiero que el rol de la aplicación escriba el análisis del curso solo con los permisos que necesita, sin DELETE, y que una consulta de control nueva avise de cualquier fila que la aplicación nunca debería dejar, para detectar en cada rama de Neon un dato fuera de regla antes de que llegue a un R-18.
- **Prioridad.** P2
- **Base.** `db/plataforma/neon/crear_rol_app.sql`, con SELECT de las cinco tablas, INSERT y UPDATE solo de las columnas que escribe la aplicación, sin DELETE, y la comprobación exacta de columnas (`db/plataforma/neon/crear_rol_app.sql:204-240`). Q26 se agrega a `db/plataforma/neon/controles_neon.sql` y a `db/pruebas/pruebas.sql`, después de Q25 (`db/plataforma/neon/controles_neon.sql:208`).

#### C-287. Registro de eventos del análisis y de la descarga sin datos de personas

- **Rol y pantalla.** Equipo de operación (Jefferson), sin pantalla.
- **Historia.** Como responsable de operación, quiero que cada declaración y cada descarga del R-18 dejen una línea en el registro con solo identificadores, para reconstruir quién declaró y qué se descargó sin que el registro guarde nombres, correos, códigos de estudiantes ni textos del análisis.
- **Prioridad.** P2
- **Base.** No escribe la base. Líneas propuestas `evento=declaracion_r18` y `evento=descarga_r18` con solo identificadores. La línea actual de la descarga es `app/rutas/resumen_curso.py:222-226` y `registrar_falla` es `app/configuracion.py:192-197`. Las rutas 15 y 16 solo registran fallas (`app/rutas/mejora.py:520` y `:595`).

#### C-288. V1_19 se aplica en develop y en la principal de Neon solo desde el Windows

- **Rol y pantalla.** Jefferson como administrador de Neon, sin pantalla.
- **Historia.** Como administrador de Neon, quiero aplicar V1_19 y los permisos del rol con un guion que corre en el Windows, con respaldo cifrado antes y controles después, para que ninguna escritura en la base salga de la Mac y una falla se detenga antes de dejar la rama a medias.
- **Prioridad.** P2
- **Base.** Guion propuesto `herramientas_neon/migrar_019.sh`, fuera de los repos, con el modelo de `migrar_018.sh`. Toca las cinco tablas de V1_19 y los permisos de `abet_app`. Toda migración sale desde el Windows de Jefferson (`ssh windows-worker`).

### Ángulo D, retiro del R-18 propuesto y compatibilidad (C-290 a C-296)

#### C-290. La ruta 22 deja de entregar el libro propuesto y entrega el R-18 oficial

- **Rol y pantalla.** Coordinación del curso, sin pantalla (la ruta 22 la llama P12 o el botón de P8).
- **Historia.** Como coordinación del curso, quiero que la dirección de siempre del R-18 entregue solo el libro oficial, para no recibir nunca el formato propuesto con hojas que la Coordinación no pidió.
- **Prioridad.** P1
- **Base.** Retira de `abet_carga/r18.py` la tupla `HOJAS` (`:60`), las constantes de plan de acción (`:80-82`) y `_bloques` (`:374`), y conserva `cifras_del_curso()`, `resumen_sobre()`, `celdas.escribir()` y `_registrar_r18` (`app/rutas/resumen_curso.py:222`). El nombre del archivo deja el sufijo `_PROPUESTA` (`app/rutas/resumen_curso.py:215`).

#### C-291. Los 409 de la ruta 22 hablan de los R-17 que faltan y no de «carga publicada» ni de «propuesto»

- **Rol y pantalla.** Coordinación del curso, P12 y P8 (muestran el detail tal cual, como hoy `src/componentes/BotonDelR18.tsx:34` del Front).
- **Historia.** Como coordinación del curso, quiero que el aviso del R-18 diga cuántos R-17 del curso faltan, para saber a qué secciones pedir la declaración en vez de leer que falta una «carga publicada».
- **Prioridad.** P1
- **Base.** Constantes de `app/rutas/resumen_curso.py:84-85`, la cuenta de secciones de `permisos.secciones_visibles()` y el «listo» de `r17.disponibilidad()`. El mismo detail con «propuesto» está escrito en la spec cerrada 020. La API responde solo `detail` (`app/configuracion.py:187-189`), así que no existe un código de error.

#### C-292. Las specs 016, 017 y 020 reciben su enmienda fechada y la matriz de cumplimiento sigue en verde

- **Rol y pantalla.** Jefferson como mantenedor del repo, sin pantalla.
- **Historia.** Como Jefferson, quiero que las specs cerradas 016, 017 y 020 y la spec viva `r18` digan con fecha qué retira la spec 022, sin borrar su historia, para que la matriz de cumplimiento y las pruebas de lectura del Gherkin sigan pasando con lo que de verdad existe.
- **Prioridad.** P1
- **Base.** Archivos de las specs 016, 017 y 020 y de la spec viva `specs/features/r18/r18.spec.md`. La matriz de cumplimiento exige que cada regla nombre un escenario o una prueba que exista, y la prueba de lectura del Gherkin fija las cifras de escenarios (`tests/aceptacion/pasos/test_lectura_gherkin_es.py:1197-1199` y `:1249-1252`).

#### C-293. P8 cambia el botón «(propuesta)» por la entrada a P12 y el MASTER.md retira la regla de la palabra «propuesta»

- **Rol y pantalla.** Coordinación del curso, P8 «Resumen del curso» y P12 «R-18 del curso».
- **Historia.** Como coordinación del curso, quiero que P8 lleve al R-18 oficial del curso que está a la vista, sin el aviso de que el formato es una propuesta, para no dudar de cuál es el libro que se entrega a la Coordinación.
- **Prioridad.** P1
- **Base.** Front `src/pantallas/ResumenCurso.tsx:98-103`, `src/componentes/BotonDelR18.tsx:9-12` y `src/servicios/api.ts:564-580`. El MASTER.md fija la palabra «propuesta» en el botón, su aviso y el libro (`design-system/abet-ulima/MASTER.md:96`, `:98` y `:205`). Las pruebas del botón cambian.

#### C-294. La guarda de frases retiradas impide que vuelva el R-18 propuesto

- **Rol y pantalla.** Jefferson como mantenedor, sin pantalla.
- **Historia.** Como Jefferson, quiero que la guarda de frases retiradas incluya las del R-18 propuesto, para que una sesión futura no reponga la marca, el nombre del archivo o el aviso viejo en el código o en una spec viva.
- **Prioridad.** P2
- **Base.** Sin base. La guarda es `tests/test_frases_retiradas.py`, con `FRASES_DEL_BACK` (`:31`) y `FRASES_DEL_FRONT` (`:45`). Una prueba exige que la tupla sea igual a la tabla del plan de la spec 020 (`tests/test_frases_retiradas.py:184`).

#### C-295. El Front y el Back conviven en cualquier orden de despliegue

- **Rol y pantalla.** Coordinación del curso, P7, P8 y P12.
- **Historia.** Como coordinación del curso, quiero que la página funcione si el Front nuevo llega antes que el Back nuevo o después, para no ver un error crudo ni un formulario que la API todavía no atiende en el rato entre los dos despliegues.
- **Prioridad.** P2
- **Base.** Ruta 22 sin cambio de dirección, rutas 29 a 31 nuevas y una clave `r18_curso` de la ruta 17 que no existe. El Front acepta el nombre nuevo del archivo por `NOMBRE_DEL_XLSX` (`src/servicios/api.ts:448`).

#### C-296. Un humo con Playwright recorre el flujo completo del R-18 oficial con datos inventados

- **Rol y pantalla.** Jefferson, que corre el humo; recorre P2, P4, P7, P8 y P12 con un profesor y la coordinación inventados.
- **Historia.** Como Jefferson, quiero un humo de punta a punta que declare los R-17 de un curso de dos secciones, escriba y declare el análisis del curso y descargue el R-18 oficial, y que descargue directo el de un curso de una sección, para comprobar el flujo real antes de publicar.
- **Prioridad.** P1
- **Base.** Las tablas de V1_19, `abet.mejora_declaracion` y `abet.mejora_declaracion_pi`, sobre un clúster desechable con la API local y nunca en `localhost:5432`. Los humos actuales buscan el nombre `_PROPUESTA` y el botón «(propuesta)» (`e2e/humo_r18.spec.ts:21-22` y `e2e/humo.spec.ts:277`) y se adaptan.

## Auditoría de las candidatas

Tres lentes, cada una en un subagente que parte de refutar, califican las 34 candidatas. Los veredictos posibles son SOBREVIVE, CORREGIR, PARTIR, FUSIONAR, MOVER_A_DESPUES y REFUTADA. La razón de cada lente se copia en forma corta de `auditoria_resultado.json`, y el texto completo vive en `auditoria_necesidad.md`, `auditoria_tamano.md` y `auditoria_verificable.md`. La lente de tamaño midió que, sin contar a las otras lentes, quedaban 27 historias y 1 tarea, y la 016 y la 017 cerraron 14 cada una.

### Resumen de veredictos

| Candidata | Necesidad | Tamaño | Verificabilidad | Final | Destino |
| --- | --- | --- | --- | --- | --- |
| C-260 | PARTIR | FUSIONAR | CORREGIR | FUSIONAR con C-293 | US-279 |
| C-261 | CORREGIR | FUSIONAR | CORREGIR | FUSIONAR con C-282 | US-260 y US-280 |
| C-262 | SOBREVIVE | CORREGIR | CORREGIR | SOBREVIVE CORREGIDA y PARTIDA | US-261 y US-281 |
| C-263 | PARTIR | PARTIR | CORREGIR | PARTIR en C-263a y C-263b | US-263 y US-283 |
| C-264 | CORREGIR | PARTIR | CORREGIR | PARTIR en C-264a y C-264b | US-264 y US-284 |
| C-265 | PARTIR | SOBREVIVE | CORREGIR | SOBREVIVE CORREGIDA | US-282 |
| C-266 | FUSIONAR | FUSIONAR | CORREGIR | FUSIONAR con C-284 | US-266 y US-285 |
| C-267 | SOBREVIVE | CORREGIR | CORREGIR | SOBREVIVE CORREGIDA | US-286 |
| C-270 | CORREGIR | CORREGIR | CORREGIR | SOBREVIVE CORREGIDA | US-269 |
| C-271 | SOBREVIVE | SOBREVIVE | SOBREVIVE | SOBREVIVE | US-270 |
| C-272 | PARTIR | PARTIR | CORREGIR | PARTIR | US-271 |
| C-273 | SOBREVIVE | SOBREVIVE | CORREGIR | SOBREVIVE CORREGIDA | US-272 |
| C-274 | PARTIR | CORREGIR | CORREGIR | PARTIR | US-269 y US-273 |
| C-275 | SOBREVIVE | CORREGIR | SOBREVIVE | SOBREVIVE CORREGIDA | US-274 |
| C-276 | SOBREVIVE | SOBREVIVE | CORREGIR | SOBREVIVE CORREGIDA | US-275 |
| C-277 | SOBREVIVE | SOBREVIVE | SOBREVIVE | SOBREVIVE | US-276 |
| C-278 | SOBREVIVE | SOBREVIVE | CORREGIR | SOBREVIVE CORREGIDA | US-277 |
| C-279 | SOBREVIVE | CORREGIR | CORREGIR | SOBREVIVE CORREGIDA | US-278 |
| C-280 | CORREGIR | FUSIONAR | SOBREVIVE | FUSIONAR con C-281 | US-262 |
| C-281 | SOBREVIVE | FUSIONAR | CORREGIR | FUSIONAR con C-280 | US-262 |
| C-282 | SOBREVIVE | FUSIONAR | SOBREVIVE | FUSIONAR con C-261 | US-260 |
| C-283 | SOBREVIVE | SOBREVIVE | CORREGIR | SOBREVIVE CORREGIDA | US-265 |
| C-284 | SOBREVIVE | FUSIONAR | SOBREVIVE | SOBREVIVE y absorbe C-266 | US-266 |
| C-285 | SOBREVIVE | FUSIONAR | FUSIONAR | SOBREVIVE y absorbe C-290 y C-291 | US-267 |
| C-286 | PARTIR | SOBREVIVE | SOBREVIVE | SOBREVIVE | US-268 |
| C-287 | MOVER_A_DESPUES | FUSIONAR | CORREGIR | MOVER_A_DESPUES (el registro `declaracion_r18`) | ninguna |
| C-288 | CORREGIR | CORREGIR | CORREGIR | TAREA | ninguna |
| C-290 | FUSIONAR | FUSIONAR | FUSIONAR | FUSIONAR con C-285 | US-267 |
| C-291 | FUSIONAR | FUSIONAR | FUSIONAR | FUSIONAR con C-285 | US-267 |
| C-292 | CORREGIR | CORREGIR | CORREGIR | TAREA | ninguna |
| C-293 | FUSIONAR | FUSIONAR | FUSIONAR | FUSIONAR con C-260 | US-279 |
| C-294 | MOVER_A_DESPUES | SOBREVIVE | CORREGIR | TAREA (MOVER_A_DESPUES según necesidad) | ninguna |
| C-295 | REFUTADA | FUSIONAR | PARTIR | REFUTADA | ninguna |
| C-296 | CORREGIR | SOBREVIVE | SOBREVIVE | SOBREVIVE CORREGIDA | US-287 |

### Veredictos por candidata

#### C-260. Entrar a P12 «R-18 del curso» desde P8 y desde P7

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | PARTIR | El botón de P8 debe dejar de decir (propuesta) por la respuesta 2 (BotonDelR18.tsx:10-12; ResumenCurso.tsx:82 y :100-103) y el nombre por defecto no puede terminar en _PROPUESTA (api.ts:576). La entrada desde P7 no la pide nadie, porque P7 ya lleva a P8 (Avance.tsx:191-198) y cuenta R-17 listos (Avance.tsx:77-78). |
| Solapamiento y tamaño | FUSIONAR | Sus escenarios 1 y 2 son los de C-293 (control a P12 con un curso a la vista, sin él con dos), sobre ResumenCurso.tsx:82 y :100. Queda una historia solo Front de 5 o 6 escenarios, con la regla del MASTER.md. |
| Verificabilidad | CORREGIR | Verificado, P8 monta BotonDelR18 con un solo curso y periodo (ResumenCurso.tsx:98-100), ruta 22 en resumen_curso.py:187-219, secciones_visibles en permisos.py:134. El escenario 4 mezcla pantalla (Vitest) con el 403 de la ruta 29 (pytest-bdd). |

**Veredicto final.** FUSIONAR con C-293, destino US-279. Queda el control «Ver el R-18 del curso» de P8 hacia P12, el nombre por defecto sin `_PROPUESTA` y la regla del MASTER.md. La entrada desde P7 pasa a MOVER_A_DESPUES y los escenarios de acceso pasan a C-283.

#### C-261. Ver qué R-17 faltan antes del R-18

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | Mostrar cuántos R-17 faltan responde al pedido literal, pero el esquema de tres motivos y el escenario de ninguna sección completa reescriben textos que P7 ya traduce (Avance.tsx:53-57 y :77-78). |
| Solapamiento y tamaño | FUSIONAR | P7 ya cuenta 'N de M con R-17 listo' y escribe los tres motivos con las mismas cadenas (Avance.tsx:49-55 y :76-78, US-112), y sus escenarios 3 y 4 repiten C-282. Lo nuevo es el agregado del curso en la ruta 29 y su pantalla. |
| Verificabilidad | CORREGIR | Cifras recalculadas correctas (36/43=83,7 %, 25/30=83,3 %, 17/27=63,0 %, curso 78/100). La regla de listo existe en r17.py:277-296. |

**Veredicto final.** FUSIONAR con C-282, destino US-260 y US-280. La ruta de estado va con C-282 en US-260 y la pantalla en US-280. P12 reutiliza los textos de los motivos de P7, y solo SUPERA_PLANTILLA y REGLAS_DISTINTAS son textos nuevos, que pasan por `specs/020-textos-sin-ia/textos.md`.

#### C-262. El curso de una sección queda completo con su R-17

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es la segunda frase del pedido (con una sola sección el curso queda completado) y la respuesta 1. Sin esta lectura el curso de una sección no tiene cómo usarse. |
| Solapamiento y tamaño | CORREGIR | Es el caso que Jefferson pidió con sus palabras, así que no es trivial, pero repite C-283 y C-261 y atribuye a P12 campos que diseno.md no le asigna. |
| Verificabilidad | CORREGIR | La lectura de la declaración vigente existe (r17.py:210). El escenario 1 muestra «Coordinador, Ana Prueba Uno» en pantalla, lo que contradice BR-ACCESO-15 (acceso.spec.md:196, nombre solo en D10) sin decirlo. |

**Veredicto final.** SOBREVIVE CORREGIDA y PARTIDA, destino US-261 y US-281. El Back, donde la ruta 29 trae la declaración vigente del R-17 como análisis y las rutas 30 y 31 responden 409, va en US-261. La lectura y la descarga sin nombres en pantalla van en US-281.

#### C-263. Escribir por PI la causa y la acción del curso, con categorías y guardado automático

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | PARTIR | Escribir causa y acción por PI con borrador, versión y rechazo de códigos y correos es la respuesta 1. Las categorías sobre los textos del curso no las pide nadie, la respuesta 2 usa las categorías solo en el resumen del libro, que cuenta lo declarado por cada sección, y el R-17 no las muestra en sus cuadros (r17.py:591-612). |
| Solapamiento y tamaño | PARTIR | Mezcla una ruta espejo de mejora.py (601 líneas) con un formulario espejo de AnalisisPorIndicador.tsx (687 líneas). Mismo criterio que C-87 en la 017 (revision-historias.md:509). |
| Verificabilidad | CORREGIR | Verificado, PAUSA_MS=2500 (AnalisisPorIndicador.tsx:46), textos «Borrador guardado a las», «Conservar el texto de esta pantalla» y «Usar el texto guardado» existen (:587-599), version acepta 0 (mejora.py:158,249), texto 409 en mejora.py:64. Los escenarios 2 y 5 mezclan frase de pantalla y fila de abet.r18_borrador_pi, que no corren en un solo ejecutor. |

**Veredicto final.** PARTIR en C-263a y C-263b, destino US-263 y US-283. La ruta 30 va en US-263 y el formulario de P12 con guardado automático en US-283. Las casillas de categorías del análisis del curso pasan a MOVER_A_DESPUES (J-173) y el escenario del profesor pasa a C-283.

#### C-264. Declarar el análisis del curso y leerlo después

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | Declarar es necesario porque de la declaración salen Coordinador, Fecha y la vigencia, y la respuesta 1 dice que la coordinación firma. Los escenarios de categorías dependen de lo que C-263 mueve y el de firma vacía repite C-278. |
| Solapamiento y tamaño | PARTIR | Mismo problema que C-263 (tres 422 y 409 de la ruta más el botón y la lectura). Además propone una Q26 que C-286 también propone. |
| Verificabilidad | CORREGIR | Textos 422 verificados (mejora.py:68,78) y orden de categorías del escenario 1 correcto. «por Luis Prueba Dos» muestra un nombre en pantalla y contradice BR-ACCESO-15 sin enmienda; el escenario 4 pierde sentido sin nombre en pantalla; el escenario 1 mezcla pantalla y base. |

**Veredicto final.** PARTIR en C-264a y C-264b, destino US-264 y US-284. La ruta 31, con la foto de C-281 y el 422 de texto que no cabe, va en US-264. La pantalla dice solo «Declarado el …», sin nombres. Q26 sale de su base y queda en C-286.

#### C-265. Ver lo que declaró cada sección para sintetizar

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | PARTIR | Ver lo declarado por cada sección es la razón de esperar a los R-17 completos y sobrevive en su forma mínima. Los conteos por categoría en pantalla duplican la hoja de C-276 (BR-R18-12, r18.spec.md:110) y el escenario de que la ayuda no copia el texto prueba una ausencia que nadie pidió. |
| Solapamiento y tamaño | SOBREVIVE | Cinco escenarios sobre un solo panel de lectura y el payload de la ruta 29. Reemplaza US-153 y US-154. |
| Verificabilidad | CORREGIR | Los conteos cuadran con los datos compartidos, pero el dato compartido de A (acción de 901 [METODOLOGIA, CONTENIDO], causa de 903 [ALUMNOS, CONTENIDO]) viola el orden de abet.categorias_canonicas (V1_17:27; categorias.py:20-52) y el CHECK lo rechaza. El escenario 4 omite que sin los 30 calificados de 902 el curso queda en 53/70=75,7 %. |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-282. La lente de necesidad pidió PARTIR y mover los conteos a después. El líder la conserva completa porque el pedido del 2026-12-08 exige «la capacidad de sintetizar (con ayuda por la clasificación)». Los datos de los escenarios quedan en el orden del catálogo.

#### C-266. Saber que el análisis quedó desactualizado y declararlo otra vez

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | FUSIONAR | La vigencia es necesaria porque un reemplazo de carga cambia las cifras y deja incoherente el tipo con el semáforo (mejora.py:505-506) y un R-17 nuevo desalinea la hoja de resumen. Pero los escenarios repiten los de C-284. |
| Solapamiento y tamaño | FUSIONAR | Sus escenarios 1, 2 y 4 son los 2, 3 y 5 de C-284, ambas calculan 'desactualizada' desde la misma foto de secciones. Además declara P2 pero etiqueta @corte1 (test_lectura_gherkin_es.py:1220). |
| Verificabilidad | CORREGIR | Es la mecánica de C-284 vista desde la pantalla, y se mantiene separada por ser pantalla frente a Back. Su prioridad es P2 pero C-267 (escenario 4) y C-285 (409 de desactualizado) dependen de ella. |

**Veredicto final.** FUSIONAR con C-284, destino US-266 y US-285. La mecánica de vigencia es la de C-284 y la parte de pantalla es el aviso de P12 con los textos conservados en el borrador.

#### C-267. Descargar el R-18 oficial desde P12

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es el único botón con el R-18 oficial de la respuesta 2, en el lugar donde el curso queda listo, y reutiliza el botón con espera y error existente. |
| Solapamiento y tamaño | CORREGIR | Sus escenarios de espera y de error con detail repiten r18_en_p8.feature:27-34 (US-132), y los 409 son de la ruta 22. |
| Verificabilidad | CORREGIR | Descarga actual en resumen_curso.py:187-219 y fallback del nombre en api.ts:576. El escenario 5 supone un 422 por siete PI, pero con una carga de siete PI la ruta responde 409 por SUPERA_PLANTILLA (r17.py:125,293-294). |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-286. Queda el botón de P12 con el nombre por defecto `R018_{codigo}_{periodo}.xlsx`. Los 409 se prueban en C-285 y la espera y el error ya existen en `BotonDelR18`.

#### C-270. Plantilla oficial del R-18 vaciada, con origen reproducible

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | La plantilla oficial vaciada es la condición del pedido, y el preflight rechaza toda planilla distinta de la del R-17 (preflight.sh:71, :252-253; .gitignore:21), así que sin tocarlos no se puede subir. El escenario de bytes repetibles contradice diseno.md y el precedente (plantillas/README.md:7), porque el guion no se versiona. |
| Solapamiento y tamaño | CORREGIR | Seis escenarios caben. El escenario 4 no corre en integración continua (plantillas/README.md:5-17) y la plantilla no contempla la forma que el líder ya probó. |
| Verificabilidad | CORREGIR | Verificado con openpyxl, la copia trae 4 hojas (una oculta), 30 partes, comments1/2 y dos VML, el nombre definido Asignatura, creador DUIS y último autor con nombre de persona; las combinaciones C19:D19, E19:F19, G19:I19 y B26:E26 existen. El escenario 3 omite la columna B con números de sección reales (B26, B27). |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-269. Absorbe el logotipo de C-274, el preflight con segunda ruta exacta y la forma de `prueba_forma.md`. El escenario de dos vaciados con los mismos bytes sale de la prueba automática porque el adjunto vive fuera de git.

#### C-271. Cabecera y secciones I y II con valores y formatos de la plantilla

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Cabecera y secciones I y II con valores y no fórmulas son el núcleo del libro. BR-R17-04 fija valores y la plantilla trae una caché inconsistente en III_y_IV H8. |
| Solapamiento y tamaño | SOBREVIVE | Cuatro escenarios con cifras que cuadran (16/20, 14/20, 30/40). Reemplaza r18_hojas.feature:29 y :97. |
| Verificabilidad | SOBREVIVE | Cifras recalculadas correctas (4/16/20=0,8; 6/14/20=0,7; 30/40=0,75). D11 es texto, F24 trae =+B19, formatos 0.0% en I26, 0.00% en F70 y mm-dd-yy en D14, B26:E26 combinada, tal como supone. |

**Veredicto final.** SOBREVIVE, destino US-270. Recibe la regla 5 (cifras del sistema, con la igualdad con la E del R-17) y el 422 de más de 44 secciones por bloque.

#### C-272. Ampliación a seis PI y a más de 44 secciones por bloque

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | PARTIR | La ampliación a seis PI es necesaria porque la plantilla solo trae dos filas y el R-17 admite seis (r17.py:125 y :293), y Ambiental tiene cursos de seis PI. Ampliar más de 44 secciones no lo exige ningún dato conocido (el mayor registrado es de 18, no verificado en la base). Lo necesario es no truncar en silencio. |
| Solapamiento y tamaño | PARTIR | Dos dimensiones de inserción independientes (filas de PI y secciones por bloque). Con siete PI cada carga da SUPERA_PLANTILLA (r17.py:293) y el 409 llega antes de cualquier 422. |
| Verificabilidad | CORREGIR | La aritmética cuadra, con 6 PI el título II pasa de B22 a B26, bloques en 28, 77, 126, 175, 224 y 273 (paso 49) y totales en 74, 123, 172, 221, 270 y 319; cuadros a B17 y B20 y firma a F23; con 46 secciones el total pasa a la fila 72. El escenario de siete PI es inalcanzable como está, porque una carga con siete PI da SUPERA_PLANTILLA y 409 (r17.py:293-294). |

**Veredicto final.** PARTIR, destino US-271. Queda la ampliación hasta seis PI. La ampliación de bloques de más de 44 secciones pasa a MOVER_A_DESPUES (J-175) y el curso con más de 44 secciones responde 422. El 422 de siete PI se reescribe con cargas de seis o menos.

#### C-273. Sección III con la meta del conjunto de reglas, el «Plan de acción» literal y los cuadros A y B compuestos por PI

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | La sección III es lo que pide el R-18 oficial. El umbral es la meta del conjunto de reglas porque la regla vigente de la meta lo manda (r17.py:685-690) y de otro modo el libro contradiría al semáforo. |
| Solapamiento y tamaño | SOBREVIVE | Cuatro escenarios sobre una hoja. Reemplaza US-152. |
| Verificabilidad | CORREGIR | Verificado, H7 de la plantilla trae la lista «Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura», B10 dice «menor a 80%», G7 es 0,8 literal. r18.py:77-82 (spec 017, D-79) recortó esa lista a propósito y R18_NO_LOGRADO termina en «mejora.». La candidata la repone sin decir que enmienda D-79. |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-272. Declara la enmienda de D-79 (D-112), compone un renglón por PI en los cuadros A y B (regla 6) y agrega el caso de secciones con metas distintas (D-115).

#### C-274. Logotipo e identificación SIG-01-3-FI-R-18

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | PARTIR | El logotipo viaja con la plantilla y el R-17 ya lo reinserta (r17.py:560-565). La forma con el código SIG-01-3-FI-R-18 no tiene respaldo de necesidad, porque openpyxl pierde siempre las formas y el R-17 se entregó sin ellas (plantillas/README.md:41). |
| Solapamiento y tamaño | CORREGIR | Sus escenarios 2 y 3 escriben la identificación como texto y exigen que el zip no traiga forma, lo contrario de lo comprobado en prueba_forma.md. |
| Verificabilidad | CORREGIR | Verificado, la forma trae «Código, SIG-01-3-FI-R-18», «Fecha, 10/062025» y «Versión, N° 2» anclada de F2 a J6; el logotipo está en B1 con los mismos píxeles que plantillas/R017_logotipo.png (176x173, bytes iguales). El espacio suelto está en G6, no en F4. |

**Veredicto final.** PARTIR, destino US-269 y US-273. El logotipo viaja con la plantilla en US-269. La identificación SIG-01-3-FI-R-18 queda como US-273 (P2) con la forma reinyectada (regla 9), porque dos lentes no la sacan. La errata «10/062025» se copia literal (D-114).

#### C-275. Franja PROVISIONAL, nombre del archivo y propiedades del libro

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | En el piloto ningún conjunto de reglas se aprueba y todo sale provisional (r17.spec.md:87), así que sin franja y sufijo el libro pasaría por definitivo, contra BR-R17-05 y BR-R17-06. El sufijo _PROPUESTA se retira de todos modos (resumen_curso.py:215). |
| Solapamiento y tamaño | CORREGIR | Es dueña del nombre R018_{codigo}_{periodo}[_PROVISIONAL].xlsx que repiten C-285, C-290 y C-293, y su escenario 1 repite lo de autor de C-270 y C-279. |
| Verificabilidad | SOBREVIVE | La fila 8 de I_y_II está vacía en la plantilla, el sufijo _PROVISIONAL sigue BR-R17-05 y BR-R17-06 (r17.spec.md:81,91-92), v_r17_por_pi.provisional existe (R__vista_r17_por_pi.sql:25), Cache-Control no-store está en resumen_curso.py:216 y los códigos de 4 o 6 cifras caben en el nombre (configuracion.py:29). |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-274. Conserva la franja, el nombre y el título. Los atributos de autor pasan a C-279.

#### C-276. Hoja «Resumen por categorías»

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Lo pide la respuesta 2 palabra por palabra (resumen por las categorías de Claudia). BR-R18-12 y BR-R18-04 ya fijan sus reglas. |
| Solapamiento y tamaño | SOBREVIVE | Cuatro escenarios sobre una hoja. Reemplaza US-153 y US-154 y usa la misma función de conteo que C-265, sin fusionarse porque la superficie es otra. |
| Verificabilidad | CORREGIR | La declaración exige las dos listas llenas o las dos vacías (ck_mejora_declaracion_pi_clasificacion, V1_17:55). El escenario hace que 802 clasifique la causa y deje la acción sin clasificar, fila imposible en la base. |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-275. Una declaración que clasifica la causa clasifica también la acción, y una anterior a V1_17 con las dos listas vacías cuenta como «Sin clasificar» en un escenario aparte.

#### C-277. Hoja «Constancia» del R-18

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Lo pide la respuesta 2 (la constancia, como en el R-17). BR-R18-06 fija su contenido y la foto de C-281 da la declaración que cubre cada sección. |
| Solapamiento y tamaño | SOBREVIVE | Tres escenarios. Reemplaza la Constancia de US-142 (r18_hojas.feature:113-129). |
| Verificabilidad | SOBREVIVE | Los datos que la Constancia lista existen (abet.carga, abet.mejora_declaracion en V1_15:49-54, r18.py:564) y el escenario 3 no choca con el detector de códigos porque los ids tienen pocas cifras. No verificado que la Constancia del R-17 traiga una versión de la API. |

**Veredicto final.** SOBREVIVE, destino US-276. La Constancia reemplaza a la del R-18 propuesto y ya no lleva motivo de omisión, porque no queda sección omitida.

#### C-278. «Coordinador:» y «Fecha:» según el curso tenga una o varias secciones

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Coordinador y Fecha están en la plantilla oficial y la respuesta 1 dice quién firma. Cambia BR-R18-05, cuya enmienda debe quedar escrita. |
| Solapamiento y tamaño | SOBREVIVE | Tres escenarios sobre dos celdas con una regla cada una. Es la dueña de D13 y D14 y los reutiliza C-262 como lectura. |
| Verificabilidad | CORREGIR | Conversión de zona correcta (03:30 UTC del 10 son las 22:30 del 9 en Lima). Escribir el nombre de un profesor o de la coordinación en D13 contradice BR-ACCESO-15 y el COMMENT de V1_16 sin enmendarlos. |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-277. Aplica la regla 8 (J-174, D-113), enmienda BR-ACCESO-15 solo para D13 y agrega los casos del profesor sin nombre y de dos profesores.

#### C-279. Privacidad del R-18 oficial

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Lleva dos BR vigentes que el cambio tocaría, BR-R18-05 (r18.spec.md:68, con la enmienda de D13) y BR-R18-15 (r18.spec.md:127, registro sin personas ni textos). Sin ella la enmienda no queda escrita. |
| Solapamiento y tamaño | CORREGIR | Sus escenarios 1 y 3 repiten C-270, C-275, BR-R18-15 y r18_descarga.feature:81 y :88. |
| Verificabilidad | CORREGIR | «Ninguna parte XML contiene un número de 8 dígitos» falla con la propia plantilla, que trae códigos de color; tests/test_plantilla_r17.py resuelve eso con codigos_reales_en_xml. El escenario 3 (registro de la descarga) lo prueba C-287 y el 2 (nombre solo en D13) repite C-278. |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-278. Se queda con «ningún código ni correo en el libro» y «el nombre solo en D13». El registro de la descarga pasa a C-285.

#### C-280. V1_19 crea el borrador y la declaración del análisis del curso, espejo de V1_15 y V1_17

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | Sin tablas la respuesta 1 no se puede cumplir, y hoy no existe dónde guardar (permisos.py:218-219). La coherencia de tipo y semáforo y el rechazo de códigos y correos son reglas vigentes de V1_15. |
| Solapamiento y tamaño | FUSIONAR | Las dos son la migración V1_19, un solo archivo SQL con cinco tablas. El título de C-280 dice cuatro y su propia lista trae la foto. |
| Verificabilidad | SOBREVIVE | Espejo verificado de V1_15 (tipo varchar(18), semaforo varchar(5) con VERDE, AMBAR y ROJO, ck_..._coherencia en V1_15:79, ck_..._texto con los 29 blancos en :80-83) y de V1_17 (ck_..._categorias, ck_..._clasificacion). Los cuatro nombres ck_r18_* son coherentes y se prueban con el clúster desechable como en la spec 017. |

**Veredicto final.** FUSIONAR con C-281, destino US-262. Una sola migración V1_19, sin las columnas ni las restricciones de categorías del análisis del curso (J-173).

#### C-281. La declaración del curso guarda la foto de las secciones y de los R-17 que cubre

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | La foto de carga y declaración del R-17 por sección es el mecanismo mínimo de C-284 y alimenta la Constancia de C-277. |
| Solapamiento y tamaño | FUSIONAR | Es una tabla más de V1_19 con sus FK compuestas y no tiene valor de usuario aparte. |
| Verificabilidad | CORREGIR | Dice «tres FK compuestas» y lista cuatro, a uq_r18_declaracion_curso, uq_seccion_extendida (V1_01:63), uq_carga_seccion (V1_07:48) y uq_mejora_declaracion_carga (V1_15:57). La base responde con el nombre de la restricción violada, no con «la FK a uq_…». 901, 902 y 903 son números de sección y seccion_id es el identificador de abet.seccion. |

**Veredicto final.** FUSIONAR con C-280, destino US-262. Cuatro claves foráneas con nombre propio. Su escenario de declarar pasa a C-264a.

#### C-282. El Back calcula si todos los R-17 del curso están completos

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es el pedido literal hecho regla del Back. No existe campo de curso completo (lector_acceso.md) y hoy la ruta 22 genera el libro aunque falten R-17 (r18.py:179). |
| Solapamiento y tamaño | FUSIONAR | Sus escenarios 2 y 3 repiten US-111, que ya prueba cada motivo con r17.disponibilidad() (r17_listo_en_el_avance.feature:21-47). Lo propio es el agregado del curso y se junta con la pantalla de C-261. |
| Verificabilidad | SOBREVIVE | La regla de listo se deriva de r17.disponibilidad() (r17.py:277-296) y las secciones de permisos.secciones_visibles() (permisos.py:134). Los cuatro escenarios son de la ruta 29 y corren en pytest-bdd. |

**Veredicto final.** FUSIONAR con C-261, destino US-260. El agregado del curso con sus motivos. El caso del curso de una sección lo cubre C-262.

#### C-283. Solo la coordinación del curso escribe el análisis, y el profesor recibe 403

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es la respuesta 1 en forma de permiso, con filas de carrera o de asignatura en acceso.coordinacion_alcance. La escritura de la coordinación estaba reservada para este R-18 (permisos.py:218-219). |
| Solapamiento y tamaño | SOBREVIVE | Dueña de quién escribe, con la función nueva puede_escribir_r18 (consistente con permisos.py:216-219). Queda por unificar que la coordinación ajena recibe 409 en lectura y 403 en escritura. |
| Verificabilidad | CORREGIR | Referencias verificadas, SOLO_COORDINACION en permisos.py:48, exigir_clasificacion en configuracion.py:115, normalizar en mejora.py:183, repetición ante 40001 en mejora.py:477-486. _violacion (mejora.py:436-449) termina con raise falla para toda restricción desconocida, así que los ck_r18_* nuevos darían 500 y no 422. Fuera de alcance, la ruta 29 responde 409 (J-106) y las rutas 30 y 31 responden 403, diferencia no decidida. |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-265. Aplica la regla 7 (J-170), extiende el mapeo de los CHECK `ck_r18_*` a 422 y recibe los escenarios de acceso de C-260, C-262 y C-263.

#### C-284. El análisis queda desactualizado cuando una sección reemplaza su carga o vuelve a declarar

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es la condición para que el R-18 sea correcto, porque un reemplazo o una declaración nueva dejan el análisis hablando de cifras y textos que ya no son los vigentes. Absorbe C-266. |
| Solapamiento y tamaño | FUSIONAR | Cinco escenarios de Back y uno de Front caben en una historia al tamaño de la 017. Absorbe el aviso de pantalla y el borrador conservado de C-266. |
| Verificabilidad | SOBREVIVE | La vigencia se deriva de datos que existen, reemplaza_carga_id (V1_07:39), declaración vigente igual a max(declaracion_id) (r17.py:210) y reemplazo por la coordinación (permisos.py:199). Los cinco escenarios son de la ruta 29 y corren en pytest-bdd. |

**Veredicto final.** SOBREVIVE y absorbe C-266, destino US-266. Aplica la vigencia completa (regla 2), con el escenario de la meta aprobada con las cargas intactas.

#### C-285. La ruta 22 entrega el R-18 oficial solo con todos los R-17 completos y el análisis vigente

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es la mitad de la respuesta 2 y del pedido. La ruta 22 hoy dice carga publicada (resumen_curso.py:84) y propuesto (:85) y entrega el libro con R-17 pendientes. |
| Solapamiento y tamaño | FUSIONAR | Cuatro candidatas entregan la misma ruta con los mismos 409. La historia resultante tiene unos siete escenarios, el promedio de la 017. |
| Verificabilidad | FUSIONAR | C-285, C-290 y C-291 describen la misma ruta 22 y se prueban en el mismo archivo. La API responde solo {"detail", mensaje} (configuracion.py:187-189), así que «409 con el código R17_PENDIENTES» no se puede afirmar. |

**Veredicto final.** SOBREVIVE y absorbe C-290 y C-291, destino US-267. Una sola historia de la ruta 22. Cada error afirma el texto del detail y no un código, y el caso REGLAS_DISTINTAS entra con D-115.

#### C-286. Permisos del rol de la aplicación y consulta de control Q26 para el análisis del curso

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | PARTIR | Los permisos del rol son necesarios porque crear_rol_app.sql compara con listas exactas las tablas y columnas escribibles y lanza excepción si no coinciden (crear_rol_app.sql:206, :225, :242). Q26 es higiene, porque las tablas nacen con sus restricciones y la consulta repite lo que la base ya rechaza. |
| Solapamiento y tamaño | SOBREVIVE | Cinco escenarios sobre dos archivos SQL, con precedente en US-160 y US-172 de la 018. Es la dueña de Q26 y C-264 debe soltarla. |
| Verificabilidad | SOBREVIVE | Los GRANT y la comprobación final de crear_rol_app.sql (bloques de V1_15 y V1_17 y has_function_privilege final) son el modelo, y Q25 existe como informativa (controles_neon.sql:208), así que Q26 es el número siguiente; V1_19 y Q26 no aparecen en back-021, back-so ni front-so al 2026-12-10. |

**Veredicto final.** SOBREVIVE, destino US-268. Dos lentes la dejan en pie, así que Q26 se queda con los permisos del rol, pese al PARTIR de la lente de necesidad.

#### C-287. Registro de eventos del análisis y de la descarga sin datos de personas

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | MOVER_A_DESPUES | Registrar cada declaración nueva no lo pide nadie, y las rutas 15 y 16 tampoco registran un éxito. El único cambio necesario del registro es el de la descarga, que cae en C-279 y C-285. |
| Solapamiento y tamaño | FUSIONAR | Las rutas 15 y 16 solo registran fallas (mejora.py:520 y :595), así que una línea de éxito no tiene precedente ni pedido. Los otros dos escenarios son de esas rutas. |
| Verificabilidad | CORREGIR | Verificado, la línea evento=descarga_r18 está en resumen_curso.py:222-226 y registrar_falla en configuracion.py:192-197. El escenario 3 pide una fila que la base rechaza aunque la escriba el dueño, porque el CHECK también obliga al dueño. |

**Veredicto final.** MOVER_A_DESPUES (el registro `declaracion_r18`), destino ninguna. Ninguna lente pide el registro del éxito de una declaración, y las rutas 15 y 16 tampoco lo hacen. La línea de la descarga cambia dentro de US-267 y su privacidad queda en US-278.

#### C-288. V1_19 se aplica en develop y en la principal de Neon solo desde el Windows

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | Aplicar V1_19 en Neon desde el Windows es obligatorio por la instrucción global de Jefferson y para que el R-18 funcione en la principal, pero es un paso operativo. Los escenarios prueban un guion fuera de los repos y no el producto. |
| Solapamiento y tamaño | CORREGIR | La 018 trató migración y publicación como una historia con orden fijo (migracion_y_publicacion.feature:12-14, US-173), y esta solo trae la migración. |
| Verificabilidad | CORREGIR | El modelo es migrar_018.sh (fuera de git, T081 de la spec 018). Los escenarios tocan Neon y ninguna prueba automática puede hacerlo; migracion_y_publicacion.feature:1-6 de la 018 los marca @manual_windows. |

**Veredicto final.** TAREA, destino ninguna. La aplicación de V1_19 en Neon desde el Windows pasa a tareas, con respaldo, V1_19, permisos, comprobaciones y confirmación para la principal (regla 12).

#### C-290. La ruta 22 deja de entregar el libro propuesto y entrega el R-18 oficial

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | FUSIONAR | El reemplazo es la respuesta 2 y es la misma candidata C-285. Sus escenarios repiten C-270, C-285 y tests/test_rutas_protegidas.py. |
| Solapamiento y tamaño | FUSIONAR | Sus escenarios 1 y 3 son los de C-285, C-275 y C-276 y su escenario 4 repite test_rutas_protegidas.py:75-79, como reconoce su propia cuenta. |
| Verificabilidad | FUSIONAR | El escenario 4 se declara repetido de test_rutas_protegidas.py:75-79 y el 3 repite C-285. Verificado que la plantilla no contiene «propuest» en ninguna celda. |

**Veredicto final.** FUSIONAR con C-285, destino US-267. Aporta que ninguna celda ni propiedad del libro diga «propuesta» y el retiro de las hojas viejas.

#### C-291. Los 409 de la ruta 22 hablan de los R-17 que faltan y no de «carga publicada» ni de «propuesto»

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | FUSIONAR | Que el 409 diga cuántos R-17 faltan es necesario porque el actual habla de carga publicada y propuesto (resumen_curso.py:84-85), pero ya está dicho en C-285 con R17_PENDIENTES, faltan y total. Solo cambia el texto. |
| Solapamiento y tamaño | FUSIONAR | Sus cuatro escenarios son los 409 de C-285 con su texto. El texto es parte del error y los textos pasan por la tabla de la spec 020. |
| Verificabilidad | FUSIONAR | Los dos textos por reemplazar existen (resumen_curso.py:84-85) y su contenido es el de los 409 de la ruta 22. No existe un código en la respuesta, solo detail. |

**Veredicto final.** FUSIONAR con C-285, destino US-267. Los 409 hablan de los R-17 que faltan, con cuántos y de cuántos, y los textos pasan por la tabla de la spec 020.

#### C-292. Las specs 016, 017 y 020 reciben su enmienda fechada y la matriz de cumplimiento sigue en verde

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | Retirar el propuesto rompe BR-R18-02 y BR-R18-08 a BR-R18-15 y los conteos exactos de las pruebas (test_lectura_gherkin_es.py:1197-1199 y :1249-1252), así que la enmienda es necesaria. Pero la historia y sus cuatro escenarios prueban la herramienta de la matriz y no el producto. |
| Solapamiento y tamaño | CORREGIR | No es historia de usuario. En la 017 la enmienda de la 016 fue la tarea T012 (tasks.md:17). |
| Verificabilidad | CORREGIR | Cifras recalculadas contra los archivos, 017 pasa de 106 y 118 a 74 y 86 (5+13+14=32); 016 tiene r18_descarga 8 escenarios y 11 casos, r18_hojas 14 y 17, r18_en_p8 5 y 6, así que pasa de 69 y 80 a 42 y 46. test_lectura_gherkin_es.py:1198-1199 y :1249-1254 también fijan por_archivo, destinos y los nombres de función con cifras (:1173, :1219). |

**Veredicto final.** TAREA, destino ninguna. La enmienda de las specs 016, 017 y 020 y los conteos de `test_lectura_gherkin_es.py` pasan a tareas (regla 12), con BR-R18-12 y BR-R18-14 vivas.

#### C-293. P8 cambia el botón «(propuesta)» por la entrada a P12 y el MASTER.md retira la regla de la palabra «propuesta»

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | FUSIONAR | Es el mismo cambio de P8 que C-260. Aporta la regla de MASTER.md sobre la palabra propuesta (MASTER.md:96-98 y :205) y el nombre por defecto (api.ts:576), que se conservan. |
| Solapamiento y tamaño | FUSIONAR | Sus escenarios 1 y 2 son los de C-260. El escenario 3 repite el 5 de US-132 (r18_en_p8.feature:53). |
| Verificabilidad | FUSIONAR | Los escenarios 1 y 2 repiten los de P8 de C-260 y el 3 es el nombre por defecto de la descarga. Verificado MASTER.md:96, :98 y :205 y api.ts:576. |

**Veredicto final.** FUSIONAR con C-260, destino US-279. Aporta la regla del MASTER.md sobre la palabra «propuesta». Su nombre por defecto pasa a US-286.

#### C-294. La guarda de frases retiradas impide que vuelva el R-18 propuesto

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | MOVER_A_DESPUES | La guarda de frases retiradas (test_frases_retiradas.py:30-45) es higiene que nadie pidió y sin evidencia de que una sesión futura vaya a reponer el texto. |
| Solapamiento y tamaño | SOBREVIVE | Tres escenarios sobre test_frases_retiradas.py, en el límite de lo trivial pero con mutante propio y la excepción del estado PROPUESTA de tipos.ts:308, que existe. Etiqueta @corte1 contradice su P2. |
| Verificabilidad | CORREGIR | test_frases_retiradas.py:184-188 exige que FRASES_DEL_BACK sea igual a las frases de la tabla de specs/020-textos-sin-ia/plan.md, así que sumar seis frases a esa tupla rompe una prueba de una spec cerrada. La guarda del Front corre solo con ABET_FRONT_RAIZ (:168, :248). |

**Veredicto final.** TAREA (MOVER_A_DESPUES según necesidad), destino ninguna. La guarda de frases retiradas pasa a tareas (regla 12).

#### C-295. El Front y el Back conviven en cualquier orden de despliegue

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | REFUTADA | Es especulativa. Un Front viejo con el Back nuevo ya funciona porque el patrón del nombre acepta R018_999001_2026-2_PROVISIONAL.xlsx (api.ts:448) y el botón muestra cualquier 409. |
| Solapamiento y tamaño | FUSIONAR | El orden Back antes que Front es el de AD-219 en la 018. Los escenarios 1 y 2 prueban un Front viejo que la nueva historia no puede ejecutar, el 4 depende de una clave r18_curso inventada y el patrón de claves ausentes ya existe en Avance.tsx:69-71 y :143. |
| Verificabilidad | PARTIR | Los escenarios 1 y 2 piden probar el botón de develop d591e32, y Vitest corre el código de la rama, no el de un commit viejo, así que no se pueden probar. El escenario 4 depende de una clave r18_curso de la ruta 17 que ningún diseño define. |

**Veredicto final.** REFUTADA, destino ninguna. Es especulativa. El Front viejo ya funciona con el Back nuevo y la ventana entre despliegues es de minutos. El orden de despliegue queda en el plan.

#### C-296. Un humo con Playwright recorre el flujo completo del R-18 oficial con datos inventados

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | Los humos actuales rompen con el cambio, porque humo_r18.spec.md busca el nombre _PROPUESTA y el botón (propuesta) (humo_r18.spec.ts:21-22) y HUMO_017 recorre el botón del propuesto. Adaptarlos es necesario. |
| Solapamiento y tamaño | SOBREVIVE | Cuatro escenarios, el primero largo como en todo humo, con precedente en US-141, US-156 y US-174. Sustituye a los humos del R-18 propuesto y las cuentas cuadran (14/20 da 70,0 % y 10/12 da 83,3 %). |
| Verificabilidad | SOBREVIVE | Cifras recalculadas correctas, 901 con 2, 8, 10 y 80,0 %; 902 con 4, 6, 10 y 60,0 %; curso 14/20=70,0 % bajo la meta de 80,0 %; 999002 con 10/12=83,3 %. Hay precedente de humo por spec (e2e/humo.spec.ts, HUMO_017, y humo_clasificacion.feature). Al construir hay que comprobar con qué librería lee el humo las celdas del .xlsx descargado, y depende de C-273 para H7 y de C-278 para D13. |

**Veredicto final.** SOBREVIVE CORREGIDA, destino US-287. Adapta los humos del R-18 propuesto al flujo nuevo, con un curso de dos secciones hasta la descarga y uno de una sección.

### Tabla del crítico de arquitectura

El crítico juzgó 18 decisiones técnicas de `diseno.md` y de las candidatas contra el código de `wt/back-022` y `wt/front-022`. Las notas que dejó al líder dicen que las filas 2, 6, 10 y 11 cambian escenarios ya escritos, que la fila 1 refuta el supuesto de que la pertenencia del PI no puede quedar en la base, y que las filas 14 y 15 son preguntas para Jefferson que la spec no resuelve sin su respuesta. La última columna es la resolución del líder.

| Decisión | Veredicto | Razón | Alternativa | Resolución del líder |
| --- | --- | --- | --- | --- |
| Tablas de V1_19 con la clave del curso (periodo_id, asignatura_id) | SE_SOSTIENE | uq_plan_medicion UNIQUE (periodo_id, asignatura_id, pi_id) en V1_04__crear_plan_medicion.sql:17 deja un solo plan por PI y curso, y la carrera de la carga sale de ese plan (carga.py:440). El supuesto de candidatas_c de que no hay clave única para la pertenencia del PI es falso. El brief dice cuatro tablas y lista cinco. | FK (periodo_id, asignatura_id, pi_id) a abet.plan_medicion en r18_borrador_pi y r18_declaracion_pi, espejo de fk_mejora_borrador_pi_columna (V1_15:45); corregir el conteo de tablas. | Se sostiene. AD-340 en adelante fija las tablas con clave por curso, y la FK de cada PI al plan de medición queda como alternativa del crítico |
| Foto de las secciones (carga y declaración del R-17) como única señal de vigencia | CAMBIAR | La meta y la marca provisional salen de parametro_valor DEFINIDO y conjunto_reglas.estado (R__vista_r17_por_pi.sql:16-27), que el dueño cambia por DML; al aprobar reglas el semáforo del curso cambia sin cambiar ninguna carga y el R-18 sale con tipo viejo y sin franja PROVISIONAL. Un PI nuevo en el plan tampoco se detecta. | vigencia() compara además logro_pct, meta_pct y semaforo de r18_declaracion_pi con las cifras actuales y el conjunto de PI con el plan; la ruta 31 toma la foto con SELECT FOR UPDATE sobre r18_borrador como mejora.py:145. | Cambia. Regla 2, vigencia completa con cuatro condiciones y foto tomada con `SELECT … FOR UPDATE` sobre `abet.r18_borrador` |
| Ruta 22 conserva su URL con el R-18 oficial | SE_SOSTIENE | El Front viejo acepta el nombre nuevo por NOMBRE_DEL_XLSX (api.ts:448) y muestra el detail del 409. Quedan sin nombrar el humo humo_r18_director.sh:9-11 que exige un libro, el 422 de más de seis PI inalcanzable por SUPERA_PLANTILLA (r17.py:293-294) y la pérdida de incluidas/omitidas en la línea del registro (resumen_curso.py:222-226). | Mantener la URL, cambiar el nombre por omisión _PROPUESTA (api.ts:577), adaptar los humos del R-18 antes de publicar, quitar el 422 del orden de errores y conservar incluidas en el registro. | Se sostiene. La ruta 22 conserva su dirección |
| Rutas 29 a 31 espejo de 14 a 16 con la clave del curso en el cuerpo | CAMBIAR | Con la clave en el cuerpo no se puede dar el 403 antes de leerlo (AD-23, mejora.py:10-12) a una coordinación fuera del alcance, y el periodo por omisión (resumen_curso.py:196) en una escritura puede guardar en otro periodo. | PUT /api/r18/borrador?periodo=…&asignatura=… y POST /api/r18/declaracion?periodo=…&asignatura=…, periodo obligatorio, guardián antes de leer el cuerpo. | Cambia. Regla 3, clave del curso en la consulta, periodo obligatorio y guardián antes del cuerpo |
| Curso listo con r17.disponibilidad() en todas las secciones, también la sección sin docente | SE_SOSTIENE | Reutiliza BR-R17-12 (r17.py:277-297) y la carga por avance.etapas (resumen_curso.py:155-157); el conjunto de secciones no depende de quién mira (permisos.py:66-72). La sección sin docente no se puede cargar (permisos.py:176-185) y queda con el mismo motivo SIN_CARGA_PUBLICADA, bloqueando el R-18 sin pista del arreglo. | Leer las secciones de abet.seccion del curso, dar el motivo SIN_PROFESOR de avance.py:57-59 en la ruta 29 y dejar a la carrera la exclusión con motivo escrito. | Se sostiene, con D-110 (una sección que nunca llega a su R-17 bloquea el R-18) |
| Tipo de cada PI desde el semáforo del curso | CAMBIAR | Con metas o niveles esperados distintos entre cargas, _CIFRAS_DEL_CURSO deja nulos meta y logro (resultados.py:152-164), el semáforo da SIN_DATO y el curso nunca se declara. cifras_del_curso no trae CORTE_ROJO, que solo lee la ruta 13 (app/rutas/resultados.py:228). | Corte del curso con la regla de la meta (igual en todas o nulo) y motivo REGLAS_DISTINTAS en las rutas 29, 31 y 22 con la salida de reemplazar con las mismas reglas (H57, V1_07:73-76). | Cambia. Regla 4, tipo por `en_meta` y motivo REGLAS_DISTINTAS (D-115) |
| Curso de una sección completo con su R-17 y 409 en las rutas 30 y 31 | SE_SOSTIENE | Sigue la respuesta 1 de Jefferson; con una sección la meta del curso es la de la carga y el tipo declarado coincide. El riesgo de forma va en los cuadros A y B. | Mantener, con la Constancia que nombra la declaración del R-17 que cubre. | Se sostiene, con J-172 |
| Plantilla vaciada con guion de un solo uso y hoja Información por asignatura retirada | SE_SOSTIENE | Repite el método del R-17 (plantillas/README.md, Origen) y la hoja es el mapa de Industrial. Faltan el área de impresión que corta en la fila 59 y pierde el total B70 y el bloque 2, los formatos condicionales con umbrales fijos 0,75/0,8/0,87 y el riesgo de insertar bloques de 47 filas con combinaciones en tiempo de ejecución (r17.py:480-505 mueve filas sueltas). | Vaciado con seis filas de PI y seis bloques ya armados que r17-like oculta; recalcular el área de impresión; quitar o reescribir con la meta los formatos condicionales; confirmar con la carrera que la forma SIG vale para Ambiental. | Se sostiene, con D-111 (la hoja «Información por asignatura» se retira) |
| Forma SIG-01-3-FI-R-18 reinyectada en el zip o como texto en celdas | DUDOSA | La reinyección se prueba con openpyxl y LibreOffice (prueba_forma.md) pero no con Excel, que ante un dibujo mal formado repara el libro y puede descartar el dibujo con el logotipo. | Reinyectar solo si el libro abre sin reparación en Excel; si no, texto en celdas F2:J6 con borde; la errata 10/062025 la decide la carrera. | Dudosa. Regla 9, fragmento XML versionado, prueba de relectura del zip y tarea manual en Excel; errata copiada literal (D-114) |
| Mapa de la sección II con F niveles 1 y 2, G niveles 3 y 4, H calificados, I porcentaje | CAMBIAR | I calculado como G/H deja de ser el logro con nivel esperado distinto de 3 (plantillas/README.md:120-122) y el R-18 mostraría un porcentaje por sección distinto del E del R-17; F70 con 0.00% muestra 83,00 % frente al 83,0 % del R-17. | I desde pct_logro_sobre_calificados y F70 desde pct_sobre_calificados (resultados.py:136, 156-157), formato 0.0%, prueba que compara cada I con la E del R-17 de la misma carga y nota en la Constancia si el nivel esperado no es 3. | Cambia. Regla 5, la sección II usa las cifras del sistema |
| Cuadros A y B compuestos con componer_recuadros() en un solo texto por cuadro | CAMBIAR | El cuadro del R-18 es una fila B13:J13 de unos 147,5 caracteres frente a 208,6 en tres filas del R-17 (r17.py:615), con tope de 409 puntos (r17.py:147). Con una sección, textos que el tope del R-17 admite (mejora.py:212-227) no caben y Excel los recorta sin aviso, y la ruta 22 no puede rechazar un texto ya declarado. | Un renglón combinado de B a J por PI en cada cuadro, con alto por alto_de_fila_final(); o un tope propio con la geometría de III_y_IV y prueba de una sección con seis PI al tope del R-17. | Cambia. Regla 6, un renglón por PI en los cuadros A y B con tope de 800 por campo |
| Plan de acción con el texto literal y el umbral de la meta del conjunto de reglas | SE_SOSTIENE | El texto con talleres es el de la plantilla y el 80 % fijo contradice la meta; debe usar en_meta() sobre el porcentaje redondeado (resultados.py:57-61) como _plan_de_accion del R-17 (r17.py:685-690) para no contradecir el tipo. B10 literal choca con la meta y con la causa de Buena práctica en el cuadro A. | Mismo predicado que el tipo, celda vacía sin meta, B10 literal y decisión de la carrera sobre el 80 % y el cuadro A. | Se sostiene, con D-112 (texto literal con la lista de talleres, enmienda de D-79) |
| Valores y nunca fórmulas | SE_SOSTIENE | BR-R17-04; además las fórmulas de III_y_IV apuntan a filas de I_y_II que se mueven al ampliar y la caché de H8 ya es incoherente (lector_plantilla.md). | Mantener con una prueba que falle ante cualquier celda que empiece por «=». | Se sostiene (BR-R17-04) |
| Coordinador, con el nombre de la cuenta que declaró y Fecha, con el día de la declaración | DUDOSA | Las cuentas COORDINADOR quedan sin nombre (acceso.spec.md:196, AD-64) y los nombres entran solo por cargar_programacion para profesores (V1_16:6), así que D13 sale vacía casi siempre; D14 con mm-dd-yy se lee al revés en Lima. | Preguntar a Jefferson si la coordinación registra su nombre o si D13 queda para firmar a mano; D14 con dd/mm/yyyy; la Constancia dice declarado por la coordinación del curso. | Dudosa y resuelta. Regla 8, J-174 y D-113 |
| Escriben toda cuenta COORDINADOR con el curso en su alcance | DUDOSA | La fila de carrera alcanza por plan de estudios sin mirar la carrera de las cargas (permisos.py:66-72), así que en un curso común a dos planes la coordinación de X firma el R-18 de un curso de la carrera Y. No verificado si hoy existe ese caso. | Exigir que la carrera de la fila sea la de las cargas (única por BR-R18-07) o fila de asignatura, y confirmarlo con Jefferson. | Dudosa y resuelta. Regla 7, J-170 |
| Retiro del R-18 propuesto y enmienda de unos 60 escenarios | SE_SOSTIENE | 59 escenarios y esquemas en seis .feature, cifras fijas en test_lectura_gherkin_es.py:1198 y :1249 y test_coordinacion_feature.py:30-39 que carga test_r18_feature.py. La 021 ya modifica test_lectura_gherkin_es.py, resultados.spec.md y mejora.spec.md en wt/back-021, y so-y-competencias resultados.spec.md en wt/back-so. | PR propio después de que 021 y so-y-competencias lleguen a develop, mover antes publicar() y pedir() a un módulo compartido y reescribir las BR-R18 con marca fechada. | Se sostiene, con J-171 y la enmienda de las specs 016, 017 y 020 como tareas |
| P12 reutilizando el patrón de AnalisisPorIndicador.tsx | CAMBIAR | La 021 reescribe AnalisisPorIndicador.tsx y mejora.ts con pestañas por PI (wt/back-021/specs/021-p4-tabla-y-pestanas/plan.md:14) y wt/front-so cambia ResumenCurso.tsx, MASTER.md y contrato.md, los mismos archivos de la 022. El periodo de la cabecera puede mandar un guardado pendiente al otro curso. | Front de la 022 después de 021 y so-y-competencias; extraer Campo, GrupoDeCategorias e Insignia a src/componentes/analisis/ en un PR previo; adoptar las pestañas de la 021 y guardar lo pendiente antes de cambiar de periodo. | Cambia. Regla 11 y J-176, extraer Campo, Insignia y el guardado a `src/componentes/analisis/` |
| Orden de despliegue, V1_19 desde el Windows, Back y Front | SE_SOSTIENE | V1_19 solo agrega tablas y el Front viejo sirve con el Back nuevo. Los permisos de crear_rol_app.sql deben ir antes del Back (o 42501 da 500), migrar_019.sh debe cambiar la comprobación de V1_18 (migrar_018.sh:39-40) y la versión choca con la 0.11.0 de so-y-competencias. Ni back-021 ni back-so usan V1_19 ni Q26. | develop con Preview y humo, luego principal con --confirmo-principal; V1_19 y permisos, Back, humos del R-18 adaptados, Front; versión siguiente a la de so-y-competencias. | Se sostiene. La aplicación de V1_19 en Neon va como tarea desde el Windows (regla 12), y después el Back y al final el Front |

## Resolución del líder

El líder resuelve con `notas_spec022/decisiones_lider.md`, que manda sobre `diseno.md`. Lo que sigue lo resume sin cambiar su contenido.

### Cambios de diseño que salen de la auditoría

1. **Sin categorías en el análisis del curso** (lente de necesidad sobre C-263 y C-280). La coordinación escribe causa y acción por PI sin clasificarlas, y V1_19 no lleva `categorias_causa` ni `categorias_accion`. La ayuda para sintetizar sí muestra las categorías y los conteos de lo que declaró cada sección, por el pedido del 2026-12-08, y por eso C-265 queda completa contra el PARTIR de necesidad. Clasificar el análisis del curso es MOVER_A_DESPUES (J-173).
2. **Vigencia completa** (crítico, CAMBIAR). La declaración del curso queda desactualizada si cambia la carga vigente de una sección, la declaración vigente del R-17 de una sección, el conjunto de PI con calificados del curso, o el logro y la meta del curso de un PI. La ruta 31 toma la foto con `SELECT … FOR UPDATE` sobre `abet.r18_borrador`, como `app/rutas/mejora.py:145`.
3. **Rutas con la clave del curso en la consulta** (crítico, CAMBIAR). Ruta 29 `GET /api/r18?periodo=&asignatura=`, ruta 30 `PUT /api/r18/borrador?periodo=&asignatura=` y ruta 31 `POST /api/r18/declaracion?periodo=&asignatura=`, con `periodo` obligatorio en las tres y el guardián de permisos antes de leer el cuerpo (AD-23).
4. **Tipo de cada PI del curso** (crítico, CAMBIAR). BUENA_PRACTICA si `resultados.en_meta(logro_del_curso, meta_del_curso)` es verdadero y OPORTUNIDAD_MEJORA si es falso, sin el corte rojo, que `cifras_del_curso()` no trae. Si la meta del curso es nula porque las secciones tienen reglas distintas (`abet_carga/resultados.py:152-164`), el curso no admite análisis ni R-18 y la ruta 29 lo dice con el motivo REGLAS_DISTINTAS (D-115). Un PI sin calificados en el curso no lleva fila.
5. **Sección II con las cifras del sistema** (crítico, CAMBIAR). F es calificados menos logrados, G logrados, H calificados, I el logro sobre calificados de la sección y la fila del porcentaje del PI el logro sobre calificados del curso. Con nivel esperado 3, F y G son exactamente «1 y 2» y «3 y 4», como los rótulos de la plantilla, y con otro nivel la Constancia lo anota. Los valores salen de `cifras_del_curso()`, así que el R-18 coincide con la E del R-17 de cada carga y una prueba lo compara. Los formatos son 0.0 % en I y en la sección III y 0.00 % en la fila del PI.
6. **Cuadros A y B con un renglón por PI** (crítico, CAMBIAR). En `III_y_IV`, cada cuadro tiene una fila combinada de B a J por cada PI con fila, con el texto «PI 4.3 · Oportunidad de mejora» y debajo el análisis, y el alto sale de `alto_de_fila_final()` (`abet_carga/r17.py:624`) con la geometría de `III_y_IV`. El plan difiere en AD-348, que calcula el alto a mano, a 15 puntos por línea y 132 caracteres por línea, porque `alto_de_fila_final()` resta 30 puntos pensados para el recuadro del R-17 (`abet_carga/r17.py:624-626`), y el `.feature` de las hojas oficiales sigue el cálculo a mano. El líder confirma AD-348 el 2026-12-10, y la sección I sigue la misma regla. El tope por campo es 800, y una prueba con seis PI y 800 caracteres por campo comprueba que ningún alto pasa de 409 puntos.
7. **Quién escribe** (crítico, DUDOSA, resuelto). Escribe una cuenta COORDINADOR activa con fila de asignatura para ese curso y periodo, o con fila de carrera cuya carrera es la de las cargas del curso, única por BR-R18-07. Una coordinación de otra carrera que alcanza el curso por plan de estudios no lo firma (J-170). El profesor recibe 403. Enmienda del 2026-12-15 (J-191): escribe solo la cuenta con fila de asignatura del curso en el periodo, y ninguna fila de carrera lo firma, tampoco la de la carrera de las cargas.
8. **«Coordinador:» y «Fecha:»** (crítico, DUDOSA, resuelto). En un curso de una sección, D13 lleva los nombres de los profesores de la sección por la regla de D10 del R-17 (`profesores_de_d10`) y D14 el día, en hora de Lima, de la declaración vigente del R-17. Con varias secciones, D13 lleva el nombre de la cuenta que declaró o queda vacía para firmar a mano, y D14 el día de la declaración del curso. D14 usa `dd/mm/yyyy` y no el `mm-dd-yy` de la plantilla (D-113). La pantalla no muestra nombres, solo «Declarado el …», y BR-ACCESO-15 se enmienda solo para D13 del R-18 (J-174).
9. **Forma SIG-01-3-FI-R-18** (crítico, DUDOSA). Se reinyecta desde un fragmento XML versionado (`prueba_forma.md`), con una prueba que relee el zip y encuentra un `xdr:sp`, y una tarea manual que abre el libro en Microsoft Excel de la Mac y comprueba que no pide reparación. Si Excel repara, la forma pasa a texto en las celdas F2:J6 con borde. La errata «10/062025» se copia literal (D-114).
10. **Más de 44 secciones por bloque** (necesidad, PARTIR). Un curso con más de 44 secciones responde 422 en la ruta 22, y la ruta 29 lo dice. La ampliación de los bloques es MOVER_A_DESPUES (J-175). Más de seis PI en el curso también da 422, y una carga con siete PI ya da 409 por SUPERA_PLANTILLA.
11. **Front después de la 021 y de so-y-competencias** (crítico, CAMBIAR). La 021 reescribe `AnalisisPorIndicador.tsx` y `mejora.ts` con pestañas por PI, y so-y-competencias cambia `ResumenCurso.tsx`, `MASTER.md` y `contrato.md`. La construcción del Front de la 022 empieza con `develop` al día después de esas dos fusiones, extrae las piezas comunes (Campo, Insignia y el guardado con versión) a `src/componentes/analisis/` y adopta las pestañas por PI si ya están en `develop`. Un cambio de periodo en la cabecera guarda antes lo pendiente (J-176).
12. **Lo que pasa a tareas y no a historias.** La enmienda de las specs 016, 017 y 020, la matriz de cumplimiento, los conteos de `test_lectura_gherkin_es.py`, la guarda de frases retiradas del propuesto y la aplicación de V1_19 en Neon desde el Windows (C-288, C-292 y C-294).
13. **Refutadas o después.** C-295 REFUTADA. La entrada desde P7 (parte de C-260), el registro `declaracion_r18` (C-287) y la identificación por categorías del análisis del curso son MOVER_A_DESPUES.

### Decisiones de la carrera, provisionales hasta que respondan Claudia o la Coordinación

| ID | Decisión |
| --- | --- |
| D-110 | Una sección del curso que nunca llega a su R-17 completo bloquea el R-18, y la coordinación la ve en P12 y en P7. |
| D-111 | La hoja «Información por asignatura» se retira, porque la del adjunto es el mapa de Industrial (la plantilla del R-17 también retiró sus otras hojas). |
| D-112 | «Plan de acción» con el texto literal de la plantilla, lista de talleres incluida (enmienda de D-79), con el umbral en la meta del conjunto de reglas. La instrucción de B10 («menor a 80%») se copia literal y se avisa a la carrera que no sigue una meta distinta de 0,80. |
| D-113 | «Fecha:» es el día de la declaración que cierra el R-18, con formato día, mes y año. |
| D-114 | La errata «Fecha: 10/062025» de la identificación del formato se copia literal. |
| D-115 | Un curso cuyas secciones tienen reglas distintas (meta o nivel esperado) no admite análisis ni R-18 hasta igualarlas. |

### Decisiones de Jefferson

| ID | Decisión |
| --- | --- |
| J-170 | Escribe la coordinación del curso (respuesta del 2026-12-10, «Coordinación del curso»), con la precisión de la regla 7. |
| J-171 | El R-18 oficial reemplaza al propuesto (respuesta del 2026-12-10, «Reemplazarlo (Recomendado)»). |
| J-172 | El curso de una sección se completa solo con su R-17 (pedido literal), y las rutas 30 y 31 responden 409. |
| J-173 | El análisis del curso no se clasifica, y la ayuda muestra las categorías de las secciones. |
| J-174 | D13 con el nombre de la cuenta que declaró o vacía. Con una sección, los profesores. La pantalla no muestra nombres. |
| J-175 | Más de 44 secciones por bloque responde 422, y la ampliación queda para después. |
| J-176 | El Front de la 022 se construye después de la 021 y de so-y-competencias. |

### Arquitectura y despliegue (AD-340 en adelante, para `plan.md`)

Tablas de V1_19 con clave por curso. Foto y vigencia completa. Rutas 29 a 31 con la clave en la consulta y espejo de las rutas 14 a 16. Ruta 22 con la misma dirección y el libro nuevo. `abet_carga/r18.py` reescrito sobre la plantilla, reutilizando `celdas.py`, `cifras_del_curso()`, `resumen_sobre()`, `componer_recuadros()` y los ayudantes del R-17. Mapa de la sección II de la regla 5. Cuadros por PI de la regla 6. Forma reinyectada de la regla 9. Retiro de las hojas del propuesto y de su marca. Orden de despliegue, V1_19 en develop y en la principal desde el Windows, después el Back y al final el Front.

Enmiendas que van antes del código. BR-R18-01 a BR-R18-15 se retiran o se enmiendan con fecha, con BR-R18-12 y BR-R18-14 vivas. BR-ACCESO-15 se enmienda solo para D13 del R-18. La regla del MASTER.md sobre la palabra «propuesta» cambia con US-279. Las specs 016, 017 y 020 reciben su enmienda fechada como tarea.

## Sprint que sale de la auditoría

Son 28 historias, US-260 a US-287. El orden de la tabla es el orden de dependencia, primero el Back, las reglas y la base, después el libro oficial y al final el Front.

### Back, reglas y base

| Historia | Título | Prioridad | Candidatas de origen |
| --- | --- | --- | --- |
| US-260 | La ruta 29 dice si el curso está listo para el R-18 | P1 | C-282 y la parte de ruta de C-261 |
| US-261 | El curso de una sección queda completo con su R-17 | P1 | C-262 |
| US-262 | V1_19 guarda el borrador, la declaración del análisis del curso y la foto de las secciones | P1 | C-280 y C-281, sin categorías |
| US-263 | Guardar el borrador del análisis del curso (ruta 30) | P1 | C-263a |
| US-264 | Declarar el análisis del curso (ruta 31) | P1 | C-264a |
| US-265 | Solo la coordinación del curso escribe el análisis | P1 | C-283, con la regla 7 |
| US-266 | El análisis queda desactualizado cuando cambian los R-17 o las cifras | P1 | C-284 y la parte de ruta de C-266, con la regla 2 |
| US-267 | La ruta 22 entrega el R-18 oficial solo con todo listo | P1 | C-285, C-290 y C-291 |
| US-268 | Permisos del rol de la aplicación y la consulta de control Q26 | P2 | C-286 |

### Libro oficial

| Historia | Título | Prioridad | Candidatas de origen |
| --- | --- | --- | --- |
| US-269 | Plantilla oficial vaciada con su origen y el preflight | P1 | C-270 y el logotipo de C-274 |
| US-270 | Cabecera y secciones I y II con valores | P1 | C-271, con la regla 5 y el 422 de más de 44 secciones |
| US-271 | Hasta seis PI en el libro | P1 | C-272, escenarios 1 y 2 y el 422 corregido por la lente de verificabilidad |
| US-272 | Sección III con la meta, el plan de acción literal y un renglón por PI en los cuadros A y B | P1 | C-273 y la regla 6 |
| US-273 | Identificación SIG-01-3-FI-R-18 reinyectada | P2 | C-274, con la regla 9 |
| US-274 | Franja PROVISIONAL, nombre del archivo y título | P1 | C-275 |
| US-275 | Hoja «Resumen por categorías» | P1 | C-276 |
| US-276 | Hoja «Constancia» del R-18 | P1 | C-277 |
| US-277 | «Coordinador:» y «Fecha:» | P1 | C-278, con la regla 8 |
| US-278 | Privacidad del R-18 oficial | P1 | C-279 |

### Front

| Historia | Título | Prioridad | Candidatas de origen |
| --- | --- | --- | --- |
| US-279 | P8 lleva a P12 «R-18 del curso» | P1 | C-260 y C-293, con el texto «Ver el R-18 del curso» y la regla del MASTER.md |
| US-280 | P12 dice cuántos R-17 faltan y cuáles | P1 | C-261, con los textos de los motivos de P7 |
| US-281 | P12 con un curso de una sección | P1 | C-262, lectura de lo declarado y descarga, sin nombres |
| US-282 | P12 muestra lo que declaró cada sección con sus categorías y conteos | P1 | C-265 |
| US-283 | P12 escribe el análisis por PI con guardado automático | P1 | C-263b |
| US-284 | P12 declara y muestra lo declarado | P1 | C-264b |
| US-285 | P12 avisa que el análisis está desactualizado | P1 | La parte de pantalla de C-266 |
| US-286 | Descargar el R-18 oficial desde P12 | P1 | C-267, con el nombre por defecto `R018_{codigo}_{periodo}.xlsx` |
| US-287 | Humo con Playwright del R-18 oficial | P1 | C-296, un curso de dos secciones hasta la descarga y uno de una sección |

### Fuera del sprint

Quedan REFUTADAS o en MOVER_A_DESPUES las siguientes candidatas y partes de candidata, y tres encargos pasan a tareas.

| Candidata o parte | Veredicto | Por qué |
| --- | --- | --- |
| C-295. El Front y el Back conviven en cualquier orden de despliegue | REFUTADA | Es especulativa. Un Front viejo con el Back nuevo ya funciona, porque el patrón del nombre acepta el archivo nuevo (`src/servicios/api.ts:448`) y el botón muestra cualquier 409. La ventana entre despliegues es de minutos, los escenarios 1 y 2 piden probar un commit viejo que Vitest no ejecuta, y el escenario 4 depende de una clave `r18_curso` de la ruta 17 que ningún diseño define. El orden Back antes que Front queda en el plan. |
| C-287. Registro `declaracion_r18` | MOVER_A_DESPUES | Nadie pide registrar el éxito de una declaración, y las rutas 15 y 16 solo registran fallas (`app/rutas/mejora.py:520` y `:595`). El cambio de la línea de la descarga entra en US-267 y su privacidad en US-278. |
| Parte de C-260. Entrada a P12 desde P7 | MOVER_A_DESPUES | Nadie la pide, porque P7 ya lleva a P8 (`src/pantallas/Avance.tsx:191-198`) y cuenta los R-17 listos (`:77-78`). |
| Partes de C-263, C-264 y C-280. Categorías del análisis del curso | MOVER_A_DESPUES (J-173) | La respuesta 2 usa las categorías solo en el resumen del libro, que cuenta lo declarado por cada sección, y el R-17 no las muestra en sus cuadros (`abet_carga/r17.py:591-612`). Ninguna nota registra que Claudia quiera clasificar el análisis del curso. |
| Parte de C-272. Ampliación a más de 44 secciones por bloque | MOVER_A_DESPUES (J-175) | Ningún dato conocido la exige y lo necesario es no truncar en silencio, con un 422. |
| C-288. Aplicar V1_19 en Neon desde el Windows | TAREA | Es un paso operativo obligatorio por la instrucción global de Jefferson, y sus escenarios prueban un guion fuera de los repos y no el producto. |
| C-292. Enmienda de las specs 016, 017 y 020 | TAREA | No es historia de usuario. En la 017 la enmienda de la 016 fue la tarea T012. Su criterio, la matriz en verde con los conteos nuevos, pasa a condición de cierre de US-267. |
| C-294. Guarda de frases retiradas | TAREA | Es higiene que nadie pidió. Si la suite cae por una frase retirada, se arregla dentro de la tarea de la enmienda. |

Escenarios sueltos que las lentes sacaron de sus candidatas y que no llegan a ninguna historia, entre ellos el de bytes repetibles de C-270 (pasa a verificación manual), el del nombre sin personas de C-275 (lo cubre C-279), la clave aditiva de la ruta 17 de C-295 y los escenarios de teclado y ancho de C-293 (los cubre la lista de chequeo del MASTER.md).

## Lo que no se verificó

- Cuántas cuentas COORDINADOR reales tienen nombre, y por eso cuántos R-18 de varias secciones saldrían con D13 vacía. No se consultó la base.
- Cuántas secciones tiene como máximo un curso real. El mayor registrado en las notas es de 18, y no se verificó en la base.
- Si Claudia o la carrera quieren clasificar el análisis del curso o ver el código del formato en el libro. `lector_claudia.md` no registra respuesta.
- Si pytest-bdd acepta un `.feature` con todos sus escenarios en comentarios (duda de C-292), que no se probó.
- Si el libro reinyectado con su forma abre sin reparación en Microsoft Excel de la Mac. Es la tarea manual de la regla 9.
- Si Q26 sigue libre en las copias de la 021 y de so-y-competencias. El crítico y la lente de verificabilidad no la hallaron en `wt/back-021`, `wt/back-so` ni `wt/front-so` al 2026-12-10.
- Si alguna alerta de Vercel lee los campos `incluidas` y `omitidas` de la línea `evento=descarga_r18`, que el cambio de la ruta 22 modifica.
- Las cifras de los escenarios se recalculan contra los datos de prueba antes de pasar a los `.feature`, y la lente de verificabilidad ya recalculó las de C-261, C-271, C-272, C-292 y C-296. Las de las demás se recalculan al escribirlos.


## Enmienda J-185 del 2026-12-11 (recuadro «Código / Fecha / Versión»)

**Entrada**: Jefferson, el 2026-12-11. «una observación he notado que en la generación del R18 hay esta cabecera, tmb debería actualizarse, si ocurre para el R17 aplicarlo porque tiene que tener sentido por favor», «ok. Ya que ahora todo vive en un sistema nuevo, pásalo todo por favor a una fecha nueva 11/12/2026» y «versión 3 ponle» (el primer mensaje cierra con un emoji que no se copia). Cuatro candidatas, C-301 a C-304, escritas desde el R-18, el R-17, la verificación en Excel y la documentación, con la misma auditoría de tres lentes y el crítico. Las notas de origen son `notas_spec022/enmienda_cabecera/candidatas.md` y `auditoria.md`, fuera de git.

**Salida**: US-273 cambia dos escenarios, nace US-301 con tres escenarios y J-185 cierra D-114.

| Candidata | Veredicto | Por qué |
| --- | --- | --- |
| C-301. El R-18 lleva el recuadro del sistema nuevo | FUSIONAR en US-273 y CORREGIR | US-273 ya es la forma del R-18, y una historia nueva duplicaría la traza. Sus pasos se reescriben con la redacción de los que existen en `tests/aceptacion/pasos/test_r18_plantilla_feature.py`, y se conserva el paso nuevo que barre todas las partes del zip en busca de la errata y de la versión 2. |
| C-302. El R-17 lleva el mismo recuadro | CORREGIR, pasa a US-301 | Es una historia propia, con otra hoja y otro reporte. El R-17 de la app nunca tuvo recuadro, así que lo agrega y no lo actualiza. El escenario de un fragmento roto no es de aceptación, porque el fragmento está versionado, y pasa a una prueba de unidad. El ancla se escribe con letras, de H1 a I4. |
| C-303. Excel y LibreOffice abren los dos libros | FUSIONAR en US-301 | No tiene valor de usuario propio. El escenario manual del R-18 ya existe y T345 está cerrada, y la estructura del dibujo del R-18 no cambia. Solo el R-17 suma un escenario `@manual_local`. |
| C-304. Specs vivas, plantillas y decisiones | TAREA | No tiene rol ni beneficio de usuario. Es el cierre documental, que incluye regenerar `specs/008-ciclo-quimica-industrial/cumplimiento.md` y las huellas de `plantillas/README.md`. |

| Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- |
| Reusar `forma_r18.reinyectar_forma` con el fragmento y la hoja como parámetros | SE_SOSTIENE | La función no depende del R-18 ni importa `r17` ni `r18`, así que no hay ciclo, y dos copias duplicarían la lógica de ids y de cierre. Con los valores por omisión actuales siguen pasando las pruebas de sus mensajes. | Renombrar el módulo a `forma_sig.py` no vale el ruido. Una prueba fija que los dos fragmentos dicen la misma fecha y la misma versión. |
| Reinyectar después de `libro.save(ruta)` | CAMBIAR | Si la reinyección falla, el libro sin recuadro ya queda en disco, y `db/herramientas/ensayar_capacitacion.py` y `db/herramientas/sembrar_demostracion.py` escriben en una carpeta propia que no se borra. | Guardar en memoria, reinyectar y recién escribir, como hace `abet_carga/r18.py`. |
| Ancla de H1 a I4 | SE_SOSTIENE | Las filas 1 a 4 están vacías y el logotipo va en B1 a B4, así que el recuadro no tapa el título, la franja ni la tabla. | El borde final sube hasta el ancho de la columna I para alinearse con la tabla, y una prueba fija el ancla. |
| Publicar por `develop` mientras el PR #142 lleva la 0.13.0 a `main` | CAMBIAR | Lo que entra a `develop` entra al #142 sobre la marcha y cambia lo que ya se verificó. | La rama espera a que el #142 esté fusionado, y después sale como 0.13.1 por `develop` y `main`. |

Lo que no se verificó en la enmienda es que la carrera de Ambiental use el código SIG-01-3-FI-R-17, que sale de los R-17 de Industrial, y que Microsoft Excel de la Mac abra el R-17 con la forma sin ofrecer reparación, que queda como tarea manual.
