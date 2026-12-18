---
name: Resultados
description: Logros por resultado del estudiante (SO) y por indicador de desempeño (PI) de las secciones al alcance del usuario, leídos de abet.v_r17_por_pi con las cifras y la regla de la meta del R-17, sin datos de personas.
targets:
  - ../../../app/rutas/resultados.py
  - ../../../abet_carga/resultados.py
  - ../../../abet_carga/r17.py
  - ../../../app/permisos.py
  - ../../../db/migration/R__vista_r17_por_pi.sql
  - ../../../db/plataforma/neon/revisar_permisos_resultados.sql
---

# Resultados

> **Estado al 2026-12-17.** BR-RESULTADOS-23 a BR-RESULTADOS-25 llegan con la spec 026 (T775), escritas antes de su código, con los cambios fechados de BR-RESULTADOS-10, 15, 16, 18, 19 y 22 y su línea de Verification con T830. > **Estado al 2026-11-18.** Reglas de la fase 1 de contrato de la spec 004 (T010), escritas antes del código en la rama `feat/004-reportes-docente`, después de la aprobación de Jefferson en el chat el 2026-11-18 («Sí, apruébala»). Los archivos de `targets` nacen o cambian en las fases 2 a 4, y la sección Verification se llena el mismo día con T060, sobre Back 0db6ee3 y Front 203d822. La Verification del 2026-12-09 cubre BR-RESULTADOS-10 y 13 a 19 de la enmienda «idéntico al tablero» de la spec 011, sobre Back bd5dbac y Front 4bb9079.

Esta spec viva fija qué devuelve la ruta `GET /api/resultados` de la interfaz de programación de aplicaciones (application programming interface, API), la ruta 12 de `docs/03-api/contrato.md` del Front, con los logros por resultado del estudiante (student outcome, SO), y qué muestra con ella la pantalla P6 «Mis logros por Student Outcome (SO)» (propuesta). La ruta entrega a cada usuario el logro de cada indicador de desempeño (performance indicator, PI) de sus secciones, agrupado bajo su SO y frente a la meta, con las mismas cifras del R-17 de cada carga. Cada regla de negocio (business rule, BR) nombra su fuente en `specs/004-reportes-docente/spec.md`, sean historias de usuario (user stories, US), requisitos funcionales (functional requirements, FR), criterios de éxito (success criteria, SC), decisiones del crítico de arquitectura (AD) o decisiones de Jefferson (J). Cada regla nombra también la vista, la restricción o la consulta de control que la respalda y el escenario que la prueba, citado por su título, de `specs/004-reportes-docente/aceptacion/resultados.feature` o de `alcance_y_privacidad.feature`. Los textos entre «» son literales, y lo marcado «(propuesta)» no está fijado en las decisiones de la spec, como en los `.feature`, aunque algún escenario ya lo compruebe. Los ejemplos usan solo datos inventados.

## User Stories

| ID | Descripción | Corte |
| --- | --- | --- |
| US-37 | Ver mis logros por SO en el periodo | spec 004 |
| US-38 | El reporte solo muestra mis secciones | spec 004 |
| US-39 | Distinguir lo que todavía no tiene resultado | spec 004 |
| US-40 | Las cifras del reporte son las de mi R-17 | spec 004 (un escenario del corte 2) |
| US-41 | El reporte dice cuándo sus resultados son provisionales | spec 004 |
| US-42 | El reporte no expone a estudiantes ni a otros usuarios | spec 004 |
| US-43 | Ver cómo se reparten mis estudiantes por nivel | spec 004 |
| US-44 | El coordinador ve los resultados de todas las secciones de la carrera | spec 004 |
| US-91 | La coordinación recibe las cifras del curso en la ruta 20 | spec 009 |
| US-92 | P8 muestra el resumen del curso | spec 009 |
| US-93 | La coordinación de la carrera elige el curso | spec 009 |
| US-94 | El conciliador compara el curso y sus secciones con la tabla maestra | spec 009 |
| US-100 | Recibir el histórico filtrado por profesor en la ruta 23 | spec 011 (retirada el 2026-12-09, la reemplaza US-187) |
| US-101 | Consultar el histórico por profesor en P9 | spec 011 (retirada el 2026-12-09, la reemplaza US-182) |
| US-102 | Recibir las competencias por estadío y profesor en la ruta 24 | spec 011 (retirada el 2026-12-09, la reemplazan US-187 y US-189) |
| US-103 | Consultar las competencias por profesor en P10 | spec 011 (retirada el 2026-12-09, la reemplaza US-183) |
| US-104 | Consultar la evolución de una competencia en P10 y la ruta 25 | spec 011 (retirada el 2026-12-09, la reemplaza US-183) |
| US-180 | P8 replica las tarjetas, la torta y la barra al 100 % de «Resumen Curso» | spec 011, enmienda del 2026-12-09 |
| US-181 | P8 nombra a los profesores en la tabla y en el gráfico de columnas | spec 011, enmienda del 2026-12-09 |
| US-182 | P9 replica «Histórico por Profesor» | spec 011, enmienda del 2026-12-09 |
| US-183 | P10 replica «Resumen Competencias - Nivel» | spec 011, enmienda del 2026-12-09 |
| US-184 | Segmentadores de mosaico y de lista que se filtran entre sí | spec 011, enmienda del 2026-12-09 |
| US-185 | Segmentador jerárquico de año y ciclo | spec 011, enmienda del 2026-12-09 |
| US-186 | Segmentador de texto de competencia en P9 | spec 011, enmienda del 2026-12-09 |
| US-187 | La ruta 28 entrega las filas del tablero | spec 011, enmienda del 2026-12-09 |
| US-188 | Las cifras del tablero suman conteos con los redondeos de PostgreSQL | spec 011, enmienda del 2026-12-09 |
| US-189 | Cada fila trae su competencia y su estadío | spec 011, enmienda del 2026-12-09 |
| US-235 | P8 dice el nombre y el SO de cada competencia | spec 011, cambio del 2026-12-10 |
| US-124 | Cuántos alumnos pide la meta en cada indicador | spec 015 |
| US-127 | La misma frase de la meta en Mis logros por SO | spec 015 |
| US-343 | La ruta 28 atiende al profesor con sus secciones y sin nombres | spec 026 |
| US-344 | La ruta 28 trae cada indicador una sola vez y un tope por tamaño | spec 026 |
| US-345 | El menú y la entrada al tablero según la cuenta | spec 026 |
| US-346 | El resumen del profesor | spec 026 |
| US-347 | El histórico de una sola línea | spec 026 |
| US-348 | El resumen del curso con varios profesores | spec 026 |
| US-349 | El curso con un solo profesor se ve como curso | spec 026 |
| US-350 | Los históricos en gráficos pequeños | spec 026 |
| US-351 | El resumen de la carrera por curso | spec 026 |
| US-352 | SO y sus indicadores | spec 026 |
| US-353 | La carrera con un curso elegido | spec 026 |
| US-354 | Competencias por nivel del curso en el plan | spec 026 |
| US-355 | Una medida una sola vez por pantalla | spec 026 |
| US-356 | La leyenda del estado una sola vez | spec 026 |
| US-357 | Títulos con la conclusión | spec 026 |
| US-358 | Calificaciones, alumnos y puntos | spec 026 |
| US-359 | Un solo indicador elegido | spec 026 |
| US-360 | La descripción oficial de SO y PI en pantalla | spec 026 |
| US-361 | Accesibilidad de las piezas | spec 026 |

## Business Rules

### BR-RESULTADOS-01: Una ruta por usuario y por periodo, sin identificadores
- `GET /api/resultados?periodo=2026-2` devuelve los logros de las secciones del periodo al alcance del usuario de la sesión. La ruta no recibe `seccion_id`, `carga_id` ni otro identificador (J-23), y FastAPI ignora el parámetro que la ruta no declara, así que un `seccion_id` en la consulta deja la respuesta igual.
- Sin `periodo`, la ruta usa `PERIODO_VIGENTE` (BR-PERIODO-01). Un `periodo` con otra forma que `AAAA-C` responde 422 con «El periodo no tiene la forma AAAA-C.» (propuesta), y un periodo bien formado sin secciones del usuario responde 200 con `so` y `secciones` vacíos (BR-PERIODO-04).
- Sin cookie, con la sesión vencida o con el usuario dado de baja, la ruta responde 401 con «La sesión venció. Ingrese otra vez.» (propuesta) y sin secciones (BR-ACCESO-06 y BR-ACCESO-10).
- Las respuestas 200, 401 y 422 llevan `Cache-Control: no-store`, como toda respuesta de `/api` (propuesta).
- **Fuente**: US-37, US-38, US-39, US-42, FR-001, FR-002, J-23 y J-25 de la spec 004.
- **Prueba**: «Un seccion_id en la consulta no abre otra sección», «Sin una sesión vigente no hay resultados», «Un periodo mal formado responde 422» y «Ninguna respuesta de la ruta queda en una caché» (`alcance_y_privacidad.feature`), y «Sin secciones en el periodo, la respuesta es una lista vacía y no un error» (`resultados.feature`). La ruta sin `periodo` no tiene escenario, y la comprueba `tests/test_api_resultados.py`.

### BR-RESULTADOS-02: El alcance sale de app/permisos.secciones_visibles()
- La ruta devuelve solo las secciones que `app/permisos.secciones_visibles()` da al usuario para el periodo, en su mismo orden, por código de asignatura y número de sección, sin una condición de alcance propia (BR-ACCESO-07). El profesor recibe las secciones que `acceso.docente_seccion` le asigna, y el coordinador todas las de la carrera sin filas propias.
- El alcance se lee de la base en cada petición, así que una asignación que el dueño de la base retira deja de verse en la petición siguiente con la misma cookie (BR-ACCESO-06).
- Dos profesores asignados a la misma sección la ven los dos con las mismas cifras, porque `uq_docente_seccion` admite varios usuarios por sección.
- Ninguna parte de la respuesta del profesor trae el número, el `seccion_id` ni el `carga_id` de una sección ajena.
- **Fuente**: US-38, US-44, FR-002, AD-07 y J-28.
- **Prueba**: «El reporte del profesor de varias secciones no trae las de otros profesores», «Cada profesor de una sección ve solo la suya» y «El alcance se lee de la base en cada petición» (`alcance_y_privacidad.feature`), y «El coordinador ve las cinco secciones del periodo» (`resultados.feature`). La codocencia no tiene escenario, y la comprueba `tests/test_api_resultados.py`.

### BR-RESULTADOS-03: Las cifras salen de abet.v_r17_por_pi en una sola instantánea
- Cada indicador sale de `abet.v_r17_por_pi`, filtrada solo por el `carga_id` de la carga PUBLICADA de cada sección visible (`uq_carga_publicada_por_seccion`), la misma fuente del bloque II del R-17 (BR-R17-02 e invariante 1 de ADR-008 del Front).
- La lista de `carga_id` viaja a la base como `int[]` y contiene solo los identificadores que la propia base devuelve en la misma petición, nunca un valor que llega con ella.
- La ruta lee las secciones, las cargas y las cifras en una sola transacción `READ ONLY` con `REPEATABLE READ`, así que un reemplazo del corte 2 que ocurre a mitad de la lectura no deja una sección PUBLICADA sin indicadores.
- `estudiantes_por_nivel` son `n_nivel_1` a `n_nivel_4`, `logrados` es `n_esperado_o_superior`, `calificados` es `n_total` menos `n_sin_evidencia` (BR-R17-03), `sin_evidencia` es `n_sin_evidencia` y `total` es `n_total`.
- `pct_sobre_calificados` es `pct_logro_sobre_calificados`, `pct_sobre_total` es `pct_logro_sobre_total_con_sin_evidencia`, `meta_pct` es `meta_logro_pct` y `nivel_esperado` es el de la vista.
- El filtro por `carga_id` baja dentro de la vista, por debajo de su agregación, porque la vista lleva `security_barrier` y la igualdad de enteros es a prueba de fugas (leakproof). Con 150 secciones sembradas en la base desechable, la ruta del coordinador responde en menos de 1 s, sin contar el arranque en frío de Neon (SC-005).
- Leer la ruta no escribe en ninguna tabla de `abet` ni de `acceso`, y las consultas de control Q01 a Q14 siguen en 0 filas (SC-006).
- **Fuente**: US-37, US-40, FR-004, SC-001, SC-003, SC-005, SC-006, AD-02 y J-26.
- **Prueba**: «El profesor de varias secciones ve sus logros agrupados por SO», «Los nueve indicadores coinciden con los tres R-17», «Con un estudiante sin evidencia, el segundo porcentaje también coincide con el R-17», «Leer el reporte no escribe en la base» y, del corte 2, «Una carga reemplazada sale del reporte» (`resultados.feature`). La instantánea, el plan de `EXPLAIN` y el tiempo con 150 secciones no tienen escenario, y los comprueba `tests/test_api_resultados.py` (T032 y T034).

### BR-RESULTADOS-04: El catálogo de cada indicador sale del plan de su carga
- El SO, su descripción, el PI y el instrumento de cada indicador salen del plan de medición de la carga, que es `abet.plan_medicion` con `abet.pi` por `pi_id`, `abet.so` por `so_id` y `abet.instrumento` por `instrumento_id`, nunca de un código o un número buscados en todo el catálogo.
- La vista no expone `pi_id` (J-26), así que cada fila de la vista se empareja con la fila del plan de su carga por el código del PI. Este código es único dentro del plan, porque el plan usa la versión de catálogo vigente del periodo (`fk_plan_medicion_vigencia`) y `uq_pi_codigo` no repite un código en una versión, de modo que una segunda versión de catálogo en la base no duplica ningún indicador.
- Un PI sin instrumento en el plan, con `plan_medicion.instrumento_id` nulo porque la fuente del catálogo trae «-», llega con `instrumento` nulo.
- Las secciones van en el orden de BR-RESULTADOS-02, y los indicadores de cada sección por el número de su SO y el número de su PI, así que el 5.10 va después del 5.2.
- `pi` de cada sección trae los PI de su plan con la misma lectura y el mismo orden de `GET /api/secciones` (BR-PERIODO-04).
- `so` trae una vez cada SO que mide el plan de alguna sección de la respuesta, por número y con su `numero` y su `descripcion`, aunque la sección no tenga carga.
- **Fuente**: US-37, US-39, FR-005, AD-02 y AD-04.
- **Prueba**: «El profesor de varias secciones ve sus logros agrupados por SO» y «Una sección sin carga publicada no trae cifras» (`resultados.feature`). El PI sin instrumento, la segunda versión de catálogo y el PI 5.10 no tienen escenario, porque ningún dato inventado los trae, y los comprueba `tests/test_api_resultados.py` (T035).

### BR-RESULTADOS-05: Números de un decimal y nulos que nunca valen 0
- Los porcentajes y la meta viajan como números de JavaScript Object Notation (JSON) con el decimal de `ROUND(…, 1)` de la vista, como `81.8` y `80.0`, y nunca como textos (J-22). El Back convierte cada `Decimal` con `abet_carga.resultados.cifra()` antes de responder.
- Un nulo de la vista viaja como `null`, nunca como 0. Un PI sin calificaciones trae `pct_sobre_calificados` nulo y `en_meta` nulo, mientras `pct_sobre_total` vale 0.0. La vista divide con `NULLIF` y deja sin logro al PI sin mediciones calificadas (H80).
- Un conjunto de reglas sin NIVEL_ESPERADO DEFINIDO deja nulos `nivel_esperado`, `logrados`, los dos porcentajes y `en_meta`, y uno sin META_LOGRO DEFINIDA deja nulos `meta_pct` y `en_meta`, como la vista.
- **Fuente**: US-37, US-39, FR-007, FR-013, J-22 y AD-03.
- **Prueba**: «Las cifras viajan como números de un decimal», «Un PI sin calificaciones no sale como 0 %» y «Un estudiante sin evidencia deja dos porcentajes» (`resultados.feature`). La conversión de 63,6 en `63.6` y los nulos de un conjunto sin nivel esperado o sin meta no tienen escenario, y los comprueban `tests/test_resultados.py` y `tests/test_api_resultados.py`.

### BR-RESULTADOS-06: Una sola regla de la meta para la ruta y el R-17
- `en_meta` es verdadero cuando `pct_sobre_calificados` es mayor o igual que `meta_pct`, falso cuando es menor y nulo cuando falta alguno de los dos, así que el 80,0 % justo queda en la meta.
- La decide `abet_carga.resultados.en_meta()`, una función pura que usan la ruta y `_plan_de_accion` de `abet_carga/r17.py`. Así, `en_meta` es verdadero si y solo si la celda H de la fila del PI en el bloque II del R-17 trae el texto de logro (invariante 2 de ADR-008).
- El Front no compara cifras, y P6 escribe el estado que trae la API.
- **Fuente**: US-37, US-40, FR-008 y AD-03.
- **Prueba**: «El 80,0 % justo queda en la meta» y «Los nueve indicadores coinciden con los tres R-17» (`resultados.feature`), y las pruebas de la función en `tests/test_resultados.py`.

### BR-RESULTADOS-07: Lo que todavía no tiene resultado no se cuenta como resultado
- Una sección sin carga PUBLICADA llega con `estado` «SIN_CARGA», `carga_id` nulo, los PI de su plan en `pi` e `indicadores` vacío, también cuando todas sus cargas están RECHAZADAS, igual que en `GET /api/secciones` (BR-PERIODO-04). Una sección sin plan de medición llega además con `pi` vacío.
- Una carga RECHAZADA o REEMPLAZADA no da indicadores, porque la vista filtra `estado = 'PUBLICADA'` (BR-R17-01). El 409 de un segundo archivo en una sección con carga publicada no crea ninguna carga, así que la ruta sigue mostrando la misma carga PUBLICADA.
- Un estudiante sin evidencia cuenta en `sin_evidencia` y en `total` y no en `calificados`, de modo que el indicador trae los dos porcentajes que pide el valor provisional de D-05 de la spec 001, sobre los calificados y sobre el total.
- **Fuente**: US-39, US-40, FR-009, FR-013 y D-05 de la spec 001.
- **Prueba**: «Una sección sin carga publicada no trae cifras», «Una carga rechazada no cuenta como resultado», «Un PI sin calificaciones no sale como 0 %», «Un estudiante sin evidencia deja dos porcentajes» y «Sin secciones en el periodo, la respuesta es una lista vacía y no un error» (`resultados.feature`). Del corte 2, la prueba es «Una carga reemplazada sale del reporte».

### BR-RESULTADOS-08: La marca provisional va por sección
- Cada sección con carga trae `provisional` de la vista y `conjunto_reglas`, `conjunto_reglas_estado` y `parametros_pendientes` del conjunto de reglas de su carga (`carga.conjunto_reglas_id`), con los valores y el orden de la constancia (BR-R17-10). Una sección sin carga trae los cuatro campos nulos.
- Con R-2026-BORRADOR, `provisional` es verdadero y `parametros_pendientes` trae TRATO_SIN_EVIDENCIA, CORTE_ROJO y CONVERSION_NIVEL_0_1. Un conjunto APROBADO con un parámetro de la vista en PENDIENTE sigue provisional, el caso que vigila la consulta de control Q11, y solo un conjunto APROBADO con NIVEL_ESPERADO, META_LOGRO y TRATO_SIN_EVIDENCIA DEFINIDOS da `provisional` falso (BR-R17-05).
- En Neon ningún conjunto se aprueba dentro del producto mínimo viable (minimum viable product, MVP), así que el piloto muestra siempre resultados provisionales.
- **Fuente**: US-41, FR-010 y Principio IV de la constitución.
- **Prueba**: «Con R-2026-BORRADOR los resultados son provisionales», «Con reglas aprobadas los resultados salen sin la marca» y «Un conjunto aprobado que no define todos sus parámetros sigue provisional» (`resultados.feature`).

### BR-RESULTADOS-09: Lista cerrada de claves y ningún dato de personas
- La respuesta trae solo `periodo`, `so` y `secciones`, y cada elemento de `so` trae solo `numero` y `descripcion`.
- Cada sección trae solo `seccion_id`, `asignatura` (con `codigo` y `nombre`), `numero`, `estado`, `carga_id`, `pi`, `conjunto_reglas`, `conjunto_reglas_estado`, `parametros_pendientes`, `provisional` e `indicadores`.
- Cada indicador trae solo `so`, `pi`, `instrumento`, `nivel_esperado`, `estudiantes_por_nivel`, `logrados`, `calificados`, `sin_evidencia`, `total`, `pct_sobre_calificados`, `pct_sobre_total`, `meta_pct` y `en_meta`. La ruta arma cada objeto campo por campo, sin `SELECT *` ni copias de filas enteras (AD-14).
- Ninguna parte trae `subida_por`, `nombre_archivo`, `sha256`, `trato_sin_evidencia`, `pct_logro_segun_regla`, un correo ni el código o el nombre de un estudiante. La ruta no consulta `abet.estudiante` ni `abet.archivo_origen`, y de `abet.medicion` recibe solo los conteos que agrega la vista, aunque `abet_app` puede leer las tres tablas (Principio II de la constitución).
- Cambio del 2026-12-06 (spec 015, J-96). Cada indicador suma `alumnos_para_la_meta`, `faltan_para_la_meta` y `pasa_la_meta_por`, enteros o nulos, que fija BR-RESULTADOS-20, así que la lista cerrada del indicador pasa de 13 a 16 claves y las demás listas no cambian.
- **Fuente**: US-42, FR-006 y AD-14, y US-124 y FR-003 de la spec 015.
- **Prueba**: «La respuesta trae solo las claves de la lista cerrada» y «La respuesta no trae códigos, nombres ni correos» (`alcance_y_privacidad.feature`), «El coordinador ve las cinco secciones del periodo» (`resultados.feature`) y «Las rutas 12 y 13 traen solo su lista cerrada de claves con las tres nuevas» (`specs/015-alumnos-para-la-meta/aceptacion/alumnos_para_la_meta.feature`).

### BR-RESULTADOS-10: El coordinador ve la carrera sin un orden por resultado
- El coordinador recibe con la misma ruta todas las secciones de la carrera en el periodo, las que `_ALCANCE` de `app/permisos.py` da al rol COORDINADOR sin filas en `acceso.docente_seccion` (BR-ACCESO-07), con las mismas cifras que ve el profesor de cada sección.
- Las secciones van por código de asignatura y número de sección, nunca por su porcentaje, y la respuesta no trae correos ni nombres de profesores, para que P6 no arme un ranking de docentes (H05 y J-28).
- La comparación entre secciones de N9, el consolidado por PI y la cifra por SO (D-32) y el agregado del curso o de la carrera (D-33) quedan fuera de esta ruta. Cambio del 2026-11-24 (spec 009, J-61). El agregado del curso para la coordinación sale de la ruta 20 (BR-RESULTADOS-12 a BR-RESULTADOS-15), y la ruta 12 sigue sin él.
- Cambio del 2026-12-07 a las 13:13 (Lima), spec 011. Jefferson elige «idéntica con profesor». La excepción abarca solo P9 y P10 y sus rutas 23 a 25. La coordinación puede filtrar por docente y ver los nombres de las secciones de su alcance. Las tablas ordenan por porcentaje descendente y los gráficos por su valor. P6, P8 y las rutas 12 y 20 mantienen su orden y excluyen nombres docentes.
- Cambio del 2026-12-09, spec 011 (idéntico al tablero). La excepción de nombres de docentes pasa a P8, P9, P10 y la ruta 28, que reemplaza a las rutas 23 a 25. La coordinación ve los nombres de las secciones de su alcance en la tabla y en el gráfico de columnas de P8, y una sección sin profesor se nombra «(En blanco)». P6 y las rutas 12 y 20 siguen sin nombres y con su orden. La respuesta de la ruta 28 lleva `Cache-Control: no-store` (BR-RESULTADOS-18).
- **Fuente**: US-44, AD-09 y J-28, y D-57, AD-109 y FR-011 de la spec 011. Cambio del 2026-12-09, US-181, US-187 y AD-251 de la spec 011.
- **Prueba**: «El coordinador ve las cinco secciones del periodo» y «P6 del coordinador agrupa por asignatura y no ordena por resultado» (`resultados.feature`). **Prueba del cambio del 2026-12-09**: «Una sección sin profesor y una con dos profesores se nombran como en el tablero» y «La tabla de P8 ordena por profesor descendente y colorea el porcentaje con la meta» (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`), y «La respuesta del tablero trae solo las claves de su lista cerrada y no se guarda» (`specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature`).
- **Cambio del 2026-12-17 (spec 026, J-210, valor provisional).** En P8, la coordinación del curso ve a sus profesores, sus secciones y sus PI de más lejos a más cerca de la meta, con el empate por nombre (AD-444), y la coordinación de la carrera ve así sus cursos y sus SO. El orden sin resultado de J-28 sigue en P6 y en las rutas 12 y 20, que siguen sin nombres. El profesor no ve nombres en ninguna pantalla del tablero (BR-RESULTADOS-18). **Prueba**: «Los profesores van de más lejos a más cerca de la meta y el empate va por nombre» (`specs/026-tablero-por-rol/aceptacion/curso_con_varios_profesores.feature`) y «Los cursos van de más lejos a más cerca de la meta» (`specs/026-tablero-por-rol/aceptacion/carrera_por_curso.feature`).

### BR-RESULTADOS-11: P6 escribe lo que trae la API y no lo recalcula
- La pantalla P6 «Mis logros por Student Outcome (SO)» (propuesta) del Front consume solo esta ruta. Agrupa los indicadores bajo su SO con la descripción que trae `so`, y cada fila escribe su PI, su sección, su porcentaje, su fracción y su estado, «En la meta» o «Debajo de la meta» (propuestas).
- La barra de cada fila es de lenguaje de marcado de hipertexto (HyperText Markup Language, HTML) y Tailwind, con el ancho en `style` y sin biblioteca de gráficos (J-24). Lleva `aria-hidden`, y la meta se marca con una línea y con texto, de modo que ningún estado depende solo del color (criterios 1.4.1 y 1.4.11 de las pautas de accesibilidad para el contenido web, Web Content Accessibility Guidelines, WCAG).
- P6 escribe con texto lo que no se mide, que es la sección sin carga, el PI sin calificaciones, los estudiantes sin evidencia, el nivel esperado o la meta sin definir, el PI sin instrumento, la sección sin plan y la lista vacía, y nunca dibuja una barra de 0 % para un nulo (SC-004).
- P6 muestra la franja provisional de cada sección con el texto que corresponde a `conjunto_reglas_estado`, como `_franja` de `abet_carga/r17.py`, y ofrece, en cada sección PUBLICADA con `carga_id` entero positivo, «Ver el resultado de la carga de la sección N de A» (propuesta), que abre P4 de esa carga, el único lugar que ofrece el R-17. Una sección sin `carga_id` válido no ofrece ni el botón ni ningún enlace al R-17.
- Cambio del 2026-11-24 (spec 005, J-32, FR-009). Antes P6 ofrecía el R-17 de cada sección PUBLICADA por la ruta del R-17 de su carga. P6 ya no ofrece el R-17, porque el R-17 solo sale con la declaración vigente completa (BR-R17-12) y un enlace desde P6 podría abrir un 409 en JSON. Cada sección PUBLICADA con `carga_id` entero positivo ofrece en su lugar «Ver la carga de la sección N de A» (propuesta), que abre P4 de esa carga, el único lugar que ofrece el R-17, y una sección sin `carga_id` válido no ofrece ni el botón ni ningún enlace al R-17. El escenario «P6 ofrece el R-17 de cada sección publicada» conserva su título como clave de las referencias, y su prueba del Front, antes «ofrece el R-17 solo de cada sección publicada, con el carga_id de su carga», dice ahora «ofrece Ver la carga solo de cada sección publicada, con el carga_id de su carga, y ningún enlace al R-17».
- P6 no ofrece «Subir export», no muestra correos ni nombres de profesores y no escribe en `localStorage` ni en `sessionStorage`. P2 y P4 siguen sin porcentajes (invariante 8 de ADR-008).
- Cambio del 2026-12-06 (spec 015, J-98). Cada fila con las tres cifras de la meta suma, debajo de su línea vigente y en un elemento propio, la frase de alumnos de BR-RESULTADOS-21. La línea, la barra, los niveles y «Ver la carga de la sección N de A» no cambian.
- Cambio del 2026-12-10 (spec 020, N-01, G2-118, G1-140 y G1-141). El título de P6 era «Mis logros por SO», y «Logros por SO de la carrera» y «Logros por SO del curso» en los títulos de la coordinación. El botón de cada sección era «Ver la carga de la sección N de A». La franja era «Resultados provisionales. Las reglas de la carrera (conjunto R) aún no están aprobadas. No usar como evidencia oficial.».
- **Fuente**: US-37 a US-44, FR-011 a FR-016, SC-004, SC-007, J-24 y la sección 9 de `docs/01-arquitectura/frontend.md` del Front.
- **Prueba**: los diez escenarios con `@delegado_a_vitest` de los dos `.feature`, que comprueban `tests/pantallas/MisLogros.test.tsx` y `tests/App.test.tsx` del Front, y la prueba de humo de `e2e/humo.spec.ts` del Front contra la vista previa de `develop` (T043 y T071).

### BR-RESULTADOS-12: La ruta 20 resume un curso solo para la coordinación y dentro de su alcance (propuesta)
- `GET /api/resumen-curso?periodo=AAAA-C&asignatura=CODIGO` atiende solo a la cuenta COORDINADOR con el guardián de la ruta 17, responde 403 `SOLO_COORDINACION` al PROFESOR, 401 sin sesión y 422 con un periodo o una asignatura mal formados, sin leer la base.
- Las secciones salen de `app/permisos.secciones_visibles()` filtradas por la asignatura y el periodo, así que fuera del alcance la respuesta es 200 con `indicadores` vacío y no revela si el curso existe, como las rutas 12 y 17.
- La respuesta trae solo las claves de la lista cerrada de la ruta 20 del contrato, sin datos de personas.
- **Fuente**: US-91, FR-001 a FR-003 y FR-008 de la spec 009, D-33 y J-61.
- **Prueba**: «El profesor recibe 403 en el resumen del curso», «La coordinación de Ambiental recibe el resumen de 5643 sin indicadores» y «La respuesta del resumen trae solo las claves de su lista cerrada» (`resumen_del_curso.feature`).
- **Cambio del 2026-12-07 (spec 016, US-130, propuesta).** La ruta 20 se arma sobre `cifras_del_curso()` de `abet_carga/resultados.py`, la función interna que comparte con la ruta 22 (BR-R18-03), sin cambiar la lista cerrada de claves ni las cifras. **Prueba** (`specs/016-r18-y-doble-rol/aceptacion/r18_hojas.feature`): «La hoja de indicadores del curso trae las mismas cifras que la ruta 20», y las pruebas de la ruta 20 de `resumen_del_curso.feature` siguen iguales.

### BR-RESULTADOS-13: El curso suma alumnos y no promedia porcentajes (propuesta)
- Las cifras del curso suman los conteos de las cargas PUBLICADA de `abet.v_r17_por_pi`. El porcentaje es la suma de logrados entre la suma de calificados y el promedio de calificación es la suma de cada nivel por su conteo entre la suma de los conteos, con `ROUND(numeric, 1)` y `ROUND(numeric, 2)` en PostgreSQL, nunca en float.
- Los calificados son `n_total` menos `n_sin_evidencia`, y los estudiantes sin evidencia se informan aparte y no entran al promedio.
- Es el valor provisional de D-32 (J-60), y la respuesta lo marca provisional mientras el conjunto de reglas lo sea.
- Cambio del 2026-12-09, spec 011 (AD-241). P8, P9 y P10 repiten esas sumas en TypeScript sobre las filas de la ruta 28, con enteros y la mitad hacia arriba, que es lo que hace `ROUND(numeric)` con conteos no negativos: el promedio en centésimos, el porcentaje en décimos y el porcentaje de secciones en centésimos. Es una excepción fechada a la regla de no recalcular en el Front, y la sostienen los vectores de `tests/tablero/vectores_redondeo.json` del Front, que Vitest y el Back, contra PostgreSQL con `ABET_FRONT_RAIZ`, corren por igual.
- **Fuente**: US-91, FR-004 de la spec 009, D-32, J-60 y H13. Cambio del 2026-12-09, US-188, FR-021 y AD-241 de la spec 011.
- **Prueba**: «El curso suma alumnos de las secciones publicadas y no promedia porcentajes» y «Cada sección trae sus cifras en orden de número y la sección sin carga no inventa un porcentaje» (`resumen_del_curso.feature`). **Prueba del cambio del 2026-12-09**: «El promedio se redondea a dos decimales con la mitad hacia arriba» y «El porcentaje sale de sumar logrados y calificados» (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`), y «Los vectores de redondeo dan lo mismo en Vitest y en PostgreSQL» (`specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature`).

### BR-RESULTADOS-14: La meta del curso y el conteo de secciones siguen la regla del R-17 (propuesta)
- `en_meta` del curso y de cada sección sale de `abet_carga.resultados.en_meta()` sobre el porcentaje ya redondeado (BR-RESULTADOS-06).
- `conteo_secciones` cuenta `en_meta` y `debajo_de_la_meta` solo sobre las secciones publicadas y `sin_dato` aparte, y un curso sin cargas publicadas trae `calificados` 0 con el porcentaje, el promedio y `en_meta` en `null`.
- Si las secciones del curso traen metas distintas, `meta_pct` y `en_meta` del curso quedan en `null`.
- **Fuente**: US-91, FR-005 a FR-007 de la spec 009 y BR-RESULTADOS-07. Cambio del 2026-12-09, US-181, US-183, FR-022 y AD-244 de la spec 011.
- Cambio del 2026-12-09, spec 011 (AD-244 y AD-248). Una sección de P8 suma sus filas visibles y está en la meta si su porcentaje, en décimos, llega a su meta. Su porcentaje es nulo si sus PI traen niveles esperados distintos o algún logrado nulo, y su meta es nula si difieren, y entonces no tiene veredicto. P8 colorea el porcentaje con ese veredicto y dice «Sin meta definida» si falta, y P10 colorea con el corte del mínimo más el 80 % de la diferencia de los porcentajes visibles, con todas las filas en el tramo alto si el rango es 0, y escribe el veredicto de la meta aparte (J-130).
- **Prueba**: «El conteo de secciones cuenta la meta solo sobre las publicadas», «El curso cumple con el 80,0 justo y no cumple con 75,0, igual que el R-17» y «Un curso sin cargas publicadas trae nulos y no ceros» (`resumen_del_curso.feature`). **Prueba del cambio del 2026-12-09**: «La tabla de P8 ordena por profesor descendente y colorea el porcentaje con la meta», «Una sección sin meta definida va sin color» y «La tabla de P10 ordena por porcentaje y colorea según el rango» (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`).

### BR-RESULTADOS-15: P8 replica «Resumen Curso» con profesores y suma en el Front (propuesta)
- Cambio del 2026-12-09, spec 011 (US-180 y US-181). P8 replica la página «Resumen Curso» del tablero: tarjetas «% Profesores Aprobados» y «Promedio Nota», gráfico circular de secciones aprobadas y no aprobadas, barra al 100 % de alumnos aprobados y desaprobados, gráfico de columnas del promedio por profesor y PI, y tabla de secciones con profesor, promedio, porcentaje y fila Total, en orden de profesor descendente. Escribe las cifras que suman las filas de la ruta 28 según BR-RESULTADOS-13 y 14, con segmentadores que se filtran entre sí, y deja sobre el lienzo el título, la franja «Cifras provisionales.» y el botón «Descargar el R-18 del curso (propuesta)». Reemplaza lo que esta regla decía desde el 2026-11-24, que se conserva abajo como registro.
- Solo la cuenta COORDINADOR ve «Resumen del curso» en el menú.
- **Fuente**: US-92, FR-009 de la spec 009, J-62, J-63 y D-57, y US-180, US-181, FR-024 y AD-251 de la spec 011.
- **Prueba**: «P8 escribe las tarjetas, la torta y la barra al 100 % con las cifras del curso», «P8 conserva la entrada al R-18 y la franja provisional sobre el lienzo», «P8 apila sus visuales a 375 px sin desplazar la página de lado», «La tabla de P8 ordena por profesor descendente y colorea el porcentaje con la meta», «El gráfico de columnas ordena a los profesores por su promedio» y «Una sección sin profesor y una con dos profesores se nombran como en el tablero» (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`), y «Solo la coordinación ve el enlace al resumen del curso en el menú» (`pantalla_resumen_del_curso.feature`).
- Texto vigente hasta el 2026-12-08, reemplazado por lo anterior.
  - P8 escribe las cifras de la ruta 20 tal como llegan y dibuja las barras con HTML y Tailwind, con el ancho en `style` y `aria-hidden`, sin biblioteca de gráficos y sin torta (J-24 y J-62).
  - Las filas y las barras van en orden de número de sección, sin correos ni nombres de profesores y sin la tarjeta de porcentaje de profesores (BR-RESULTADOS-10 y valor general de D-57).
  - Solo la cuenta COORDINADOR ve «Resumen del curso» en el menú.
  - **Fuente**: US-92, FR-009 de la spec 009, J-62, J-63 y D-57.
  - **Prueba**: «P8 no muestra profesores ni ordena por resultado», «P8 trae una fila por sección con su barra y la línea de la meta» y «Solo la coordinación ve el enlace al resumen del curso en el menú» (`pantalla_resumen_del_curso.feature`).
- **Cambio del 2026-12-17 (spec 026, AD-449).** P8 deja de replicar «Resumen Curso». Arma las piezas de la vista de la cuenta (BR-RESULTADOS-23) con las cifras que suman las filas de la ruta 28, y conserva el título, la franja «Cifras provisionales.» y la entrada al R-18 sobre el lienzo. Salen las tarjetas «% Profesores Aprobados» y «Promedio Nota», la torta, la barra al 100 %, el gráfico de columnas y la tabla con fila Total (AD-443). El profesor también ve P8, como «Resumen de mis secciones». **Prueba**: «Las piezas retiradas no aparecen en ninguna vista» (`specs/026-tablero-por-rol/aceptacion/una_medida_una_vez.feature`) y «El menú del profesor ofrece sus dos pantallas y no las competencias» (`specs/026-tablero-por-rol/aceptacion/menu_del_tablero_por_cuenta.feature`).

### BR-RESULTADOS-16: La ruta 28 entrega las filas del tablero (propuesta)
- Reescrita el 2026-12-09, spec 011. La regla del 2026-12-07 sobre la ruta 23 se retira con las rutas 23 a 25 antes de publicarse (AD-245).
- `GET /api/tablero[?carrera=CODIGO]` atiende solo a la coordinación con el guardián de la ruta 20. Responde 401 sin sesión, 403 `SOLO_COORDINACION` al profesor y 422 ante una `carrera` mal formada, sin leer la base. Con alcance CARRERA toma la carrera pedida o, sin ella, la primera en orden de código, y una carrera fuera del alcance recibe `secciones` y `filas` vacías y `carreras` con las de su alcance, igual que una inexistente. Con alcance CURSO entrega las filas de todas las carreras de sus cursos.
- Entrega una fila por PI de cada carga PUBLICADA de las secciones del alcance en todos sus periodos visibles, con la clave (periodo, carrera de la carga, sección, SO, PI), en forma compacta: `secciones` con su periodo, curso, número y profesores, y `filas` que nombran su sección por posición (AD-247 y AD-249). Las secciones salen de `secciones_visibles_en_periodos()` y todo se lee en una transacción de solo lectura con aislamiento de lectura repetible (AD-250). Una sección sin carga PUBLICADA no trae fila.
- Más de 10 000 filas responden 413 con «El tablero supera el tamaño que el servidor puede entregar.». La respuesta lleva `Cache-Control: no-store` y cada consulta que responde 200 deja una línea WARNING `evento=consulta_tablero`, como `evento=descarga_r18` de la spec 016, con `usuario_id`, carrera y número de filas, sin nombres ni correos (AD-251).
- **Fuente**: US-187, FR-017 a FR-019 y AD-240 de la spec 011.
- **Prueba**: «La coordinación recibe una fila por PI de cada carga publicada de su alcance», «Los periodos anteriores entran en la misma respuesta», «Una carrera mal formada recibe 422 y una fuera del alcance recibe listas vacías» y «Más filas que el tope responden 413» (`specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature`).
- **Cambio del 2026-12-17 (spec 026, AD-436 y AD-439).** El guardián pasa a `permisos.puede_ver_tablero()`, que deja pasar a una cuenta activa PROFESOR o COORDINADOR, y la cuenta inactiva sigue en 403 `SOLO_COORDINACION`. El PROFESOR recibe las secciones de `acceso.docente_seccion` con carga PUBLICADA en todos sus periodos, con `carrera` en `null` y `carreras` de sus cargas, y sigue en 403 en las rutas 17, 19 a 22 y 29, cuyo guardián `puede_ver_avance()` no cambia. El tope de 10 000 filas pasa a 4,0 MB del cuerpo serializado, con el mismo 413 y el mismo texto. **Prueba**: «El profesor recibe solo las secciones que dicta en todos sus periodos», «Un profesor sin cargas publicadas recibe listas vacías», «El profesor sigue sin entrar a las rutas de la coordinación» y «Una cuenta inactiva recibe 403 aunque dicte secciones» (`specs/026-tablero-por-rol/aceptacion/ruta_28_del_profesor.feature`), y «Una respuesta por encima del tope de tamaño responde 413» (`specs/026-tablero-por-rol/aceptacion/indicadores_de_la_ruta_28.feature`).

### BR-RESULTADOS-17: Cada fila trae su competencia y su estadío (propuesta)
- Reescrita el 2026-12-09, spec 011. La regla del 2026-12-07 sobre las rutas 24 y 25 se retira con ellas.
- Cada fila de la ruta 28 trae `competencias`, la lista de `codigo` y `estadio` (INICIAL, REFUERZO o LOGRADO) de las competencias de su SO en la carrera de su carga, con el estadío de la asignatura en `abet.asignatura_competencia` del catálogo vigente. La lista es vacía si la carrera no tiene el mapeo, como IND-2026 (D-60). El estadío solo agrupa, y el nivel esperado de cada fila es el de su conjunto de reglas (D-38).
- Cambio del 2026-12-10 (spec 011, US-235 y BR-RESULTADOS-22). Cada competencia suma `nombre` y `so`, y cada fila suma `so_descripcion`. El filtro por el SO del PI no cambia, así que una competencia sin SO, como G2, no sale en ninguna fila (J-163).
- **Fuente**: US-189 y FR-018 de la spec 011.
- **Prueba**: «Una fila de Ambiental trae la competencia de su SO con el estadío de la asignatura» y «Una fila de Industrial trae la lista de competencias vacía» (`specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature`).

### BR-RESULTADOS-18: Los nombres de docentes se limitan a las secciones visibles (propuesta)
- Reescrita el 2026-12-09, spec 011.
- En la ruta 28, los nombres salen de `acceso.docente_seccion` y `acceso.usuario_autorizado` solo para las secciones del alcance de la consulta y aparecen únicamente bajo las claves `profesores`, ordenados y sin repetir. Son la excepción fechada de BR-RESULTADOS-10 para P8, P9 y P10.
- La lista de claves es cerrada. La respuesta no trae correos, identificadores de cuenta, códigos ni nombres de estudiantes, `seccion_id`, `carga_id`, `subida_por`, `nombre_archivo` ni `sha256`, y no se guarda (`Cache-Control: no-store`). Una carrera fuera del alcance recibe el mismo resultado que una inexistente.
- **Fuente**: D-57, FR-017, FR-020 y SC-004 de la spec 011, con la excepción fechada a la visibilidad de nombres de FR-012 de la spec 010. En el R-17 los nombres salen solo en D10.
- **Prueba**: «El profesor recibe solo sus secciones y sin sesión la ruta del tablero responde 401» (título enmendado el 2026-12-18 por la spec 026), «La respuesta del tablero trae solo las claves de su lista cerrada y no se guarda» y «Una carrera mal formada recibe 422 y una fuera del alcance recibe listas vacías» (`specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature`).
- **Cambio del 2026-12-17 (spec 026, AD-437).** Para el PROFESOR, cada `secciones[].profesores` va vacía, también en la sección que comparte, porque su vista no nombra profesores. La coordinación sigue recibiendo los nombres de su alcance. El escenario «El profesor recibe 403 y sin sesión la ruta del tablero responde 401» de la spec 011, desde el 2026-12-18 «El profesor recibe solo sus secciones y sin sesión la ruta del tablero responde 401», cambia en el PR del Back de la spec 026 a la parte de la sesión. **Prueba**: «La sección que comparte no revela el nombre del otro docente» y «La coordinación recibe los nombres de las secciones de su alcance» (`specs/026-tablero-por-rol/aceptacion/ruta_28_del_profesor.feature`).

### BR-RESULTADOS-19: P8, P9 y P10 replican el tablero y suman en el Front (propuesta)
- Reescrita el 2026-12-09, spec 011. La regla del 2026-12-07 sobre las tablas y las barras de P9 y P10 se retira.
- P8, P9 y P10 leen la ruta 28 una sola vez y filtran y suman sus visuales en el navegador con los segmentadores, que se filtran entre sí, con las medidas, los nulos, el orden, los colores y el formato de la sección 5 de `design-system/abet-ulima/pages/tableros.md` del Front. P9 muestra solo los segmentadores y los gráficos de área y de líneas, y P10 el área, las barras de secciones, la barra al 100 % y la tabla con fila Total, con «Alumnos Aprobados» como rótulo. El clic en un visual no filtra los demás (J-131). J-114 sigue vigente, con SVG dibujado en el Front.
- Cada visual lleva su texto y una tabla de cifras `sr-only`, y ningún estado depende solo del color. Las sumas cumplen la excepción fechada de BR-RESULTADOS-13 y 14.
- **Fuente**: US-182 a US-188, FR-021 a FR-027, AD-241 a AD-246 y J-114 de la spec 011.
- **Prueba**: «El área del promedio y las líneas de aprobados recorren los periodos», «Elegir un profesor deja solo sus secciones en los dos gráficos», «P9 muestra solo los segmentadores y los dos gráficos del tablero», «La tabla de P10 ordena por porcentaje y colorea según el rango», «Las barras de secciones ponen primero el periodo con más secciones aprobadas», «Un segmentador muestra solo los valores que dejan los demás», «Lo elegido que deja de encajar sigue visible y deja los visuales sin datos», «Ctrl con clic suma un mosaico y un clic en el único elegido vuelve a todos», «Un valor que falta se muestra (En blanco)», «Marcar un año elige sus ciclos y desmarcar un ciclo deja el otro», «P8 nace con el periodo de la cabecera elegido», «El texto filtra por la competencia que contiene lo escrito», «El promedio se redondea a dos decimales con la mitad hacia arriba», «El porcentaje sale de sumar logrados y calificados» y «Las cifras de P8 coinciden con la ruta 20 y el porcentaje de cada sección con su R-17» (`specs/011-historico-y-competencias/aceptacion/pantallas_del_tablero.feature`).
- **Cambio del 2026-12-17 (spec 026, AD-449 y AD-452).** P8, P9 y P10 dejan de replicar el tablero de Power BI. Siguen leyendo la ruta 28 una sola vez y sumando en el navegador, con los segmentadores que se filtran entre sí, pero cada pantalla arma las piezas de la vista de la cuenta (BR-RESULTADOS-23) con las reglas de BR-RESULTADOS-24 y 25. P9 dibuja una línea con rótulos de dato o un gráfico pequeño por profesor o por curso, y P10 es solo de la coordinación de la carrera, con una pieza de barras por nivel del curso en el plan y competencia. Salen el área, las líneas de aprobados, las barras apiladas, la barra al 100 % y la tabla con fila Total, y J-114 sigue vigente. **Prueba**: «Un gráfico pequeño por profesor con la misma escala y la meta» (`specs/026-tablero-por-rol/aceptacion/historicos_en_graficos_pequenos.feature`), «El título dice cuánto cambió entre el primer y el último periodo» (`specs/026-tablero-por-rol/aceptacion/historico_de_una_linea.feature`) y «P10 trae una sola pieza de barras con cifra y marca y ninguna tabla visible» (`specs/026-tablero-por-rol/aceptacion/competencias_por_nivel_del_curso.feature`).

### BR-RESULTADOS-20: Las tres cifras de la meta siguen la regla del R-17 (propuesta)
- `alumnos_para_la_meta` es el menor entero n entre 0 y `calificados` cuyo `ROUND(100 × n / calificados, 1)` llega a `meta_pct`. Lo calcula una función pura de `abet_carga/resultados.py`, junto a `en_meta()`, con `Decimal` y el redondeo de la mitad hacia arriba que aplica `numeric` en PostgreSQL. La meta entra como el `Decimal` de `meta_logro_pct` de la vista y nunca como el número de punto flotante de `cifra()`, porque 13 de 16 da 81,25, que `numeric` sube a 81,3 y un número de punto flotante deja en 81,2 (J-96).
- `faltan_para_la_meta` es el mayor entre 0 y `alumnos_para_la_meta` menos `logrados`, y `pasa_la_meta_por` es el mayor entre 0 y `logrados` menos `alumnos_para_la_meta`. Las tres claves viajan como enteros JSON y son nulas si y solo si `en_meta` es nulo, como en un PI sin calificaciones o en un conjunto sin META_LOGRO o sin NIVEL_ESPERADO definidos, así que un nulo nunca viaja como 0.
- `faltan_para_la_meta` vale 0 si y solo si `en_meta` es verdadero, porque el porcentaje redondeado crece con los logrados y la función busca el menor n que llega a la meta.
- `_indicador()` de `app/rutas/resultados.py` suma las tres claves, así que la ruta 12 y la ruta 13 las traen a la vez y con los mismos valores. Ninguna lleva un número de fila, un código, un nombre o un correo, y `abet.v_r17_por_pi`, la base y el R-17 no cambian.
- Con la 412 de 450002 y R-2026-BORRADOR, 5.1, 5.2 y 5.3 traen `alumnos_para_la_meta` 9, `faltan_para_la_meta` 0, 3 y 0 y `pasa_la_meta_por` 0, 0 y 1.
- **Fuente**: US-124, FR-001 a FR-003 y FR-005 de la spec 015, J-96 y BR-RESULTADOS-06.
- **Prueba**: «La 412 de 450002 trae cuántos alumnos pide la meta, cuántos faltan y por cuántos la pasa», «Las rutas 12 y 13 dan las mismas tres cifras de la meta», «Con otro nivel esperado y otra meta la cifra sale del conjunto de reglas», «El número que pide la meta usa el redondeo del R-17», «Con una meta de 0 % la meta pide 0 alumnos y nadie le falta», «La cifra coincide con la meta que decide PostgreSQL en todas las combinaciones», «Un indicador sin calificaciones trae las tres cifras nulas y no un fracaso inventado» y «Con la meta sin definir ningún indicador trae cifras de la meta» (`specs/015-alumnos-para-la-meta/aceptacion/alumnos_para_la_meta.feature`).

### BR-RESULTADOS-21: P6 escribe la frase de alumnos sin recalcularla (propuesta)
- Cada PI de P6 con las tres cifras de BR-RESULTADOS-20 suma, en un elemento propio y después de su línea vigente, la frase de alumnos, solo si a la sección le faltan alumnos, que es «Le faltó 1 alumno para llegar a la meta.» o «Le faltaron F alumnos para llegar a la meta.» (propuestas, J-98 y J-154). Un PI que llega a la meta no lleva frase.
- Cambio del 2026-12-10 (spec 020, G1-097 a G1-100, J-154). Salen las frases del excedente y la cifra que pedía la meta. Antes la frase era «Le faltó 1 alumno: la meta pedía A.», «Le faltaron F alumnos: la meta pedía A.», «Pasó la meta por 1 alumno: la meta pedía A.», «Pasó la meta por S alumnos: la meta pedía A.» o «Llegó justo: la meta pedía A y llegaron L.».
- La arma una función pura del Front que comparten P4 y P6. Recibe las cifras del Back sin compararlas ni redondearlas y no devuelve frase si falta una de las tres claves, así que con un Back anterior P6 queda como antes y ninguna parte dice «undefined», «NaN» ni «null».
- La sección sin carga y el PI sin calificaciones conservan su texto vigente y no llevan frase. P6 no trae el aviso de filas rechazadas, que vive en P4 (C-08 de la spec 015), y las secciones siguen sin un orden por resultado (BR-RESULTADOS-10).
- Cambio del 2026-12-10 (spec 021, US-247). En P4 la frase va en el panel de cada PI de «Análisis por indicador» y no en una tarjeta, con la misma función.
- Cambio del 2026-12-11 (spec 021, J-181 y BR-MEJORA-28). La frase va también en la tarjeta del logro de cada PI de «Cómo va su sección», la misma tarjeta de P6 sin «Sección N de CÓDIGO», con la misma función y sin cambiar el panel de «Análisis por indicador».
- **Fuente**: US-127, FR-009 y FR-013 de la spec 015 y J-98.
- **Prueba**: «Cada PI de la 412 lleva su frase de alumnos debajo de su línea vigente», «P4 y P6 escriben la misma frase con las mismas cifras», «Un Back anterior sin las cifras de la meta deja P6 como antes», «Lo que no se mide no lleva frase de alumnos» y «La coordinación ve la frase en P6 sin un orden por resultado» (`specs/015-alumnos-para-la-meta/aceptacion/meta_en_mis_logros.feature`).

### BR-RESULTADOS-22: La ruta 28 trae el nombre y los SO de cada competencia y la descripción del SO de cada fila (propuesta)
- Cada elemento de `competencias` de una fila de la ruta 28 suma `nombre`, de `abet.competencia.nombre`, y `so`, la lista de enteros de todos los SO de `abet.competencia_so` de esa competencia en la misma versión de catálogo, ascendentes y `[]` si no hubiera ninguno. Cada fila suma `so_descripcion`, de `abet.so.descripcion` del SO de la fila en la versión de catálogo vigente de la carrera de su carga.
- La lista cerrada de la sección 17.2 pasa a 13 claves por fila y 4 por competencia (`codigo`, `estadio`, `nombre` y `so`), y ninguna otra clave se suma. Con Ambiental, 6511-401 trae G3 con `so` [3] en el PI 3.1 y G4 con `so` [5] en el PI 5.1, y con G4 aportando también al SO 3 trae `so` [3, 5]. Una competencia sin SO, como G2, no sale en ninguna fila, y ninguna lista `so` sale vacía. La fila de 5643 trae la descripción del SO 6 de IND-2026 y no la de AMB-2026.
- **Fuente**: US-235, FR-109 y AD-306 de la spec 011 y J-159.
- **Prueba**: «Cada competencia de una fila trae su nombre y el SO al que aporta», «Una competencia que aporta a dos SO trae los dos en orden ascendente», «Una competencia sin SO no sale en ninguna fila y ninguna lista de SO sale vacía», «Cada fila trae la descripción del SO de su catálogo», «La descripción del SO es la de la versión de catálogo de la carrera de la carga» y «La respuesta del tablero trae solo las claves de su lista cerrada y no se guarda» (`specs/011-historico-y-competencias/aceptacion/leyenda_de_competencias.feature` y `tablero_de_la_coordinacion.feature`).
- **Cambio del 2026-12-17 (spec 026, AD-438).** La respuesta suma `indicadores[]`, una entrada por combinación de carrera de la carga, versión de catálogo, SO y PI presente en `filas`, con `carrera`, `so`, `pi`, `so_descripcion` y `pi_descripcion`, y cada fila suma `indicador`, la posición de su entrada. El mismo código de PI en AMB e IND da dos entradas. `filas[].so_descripcion` se retira en el cuarto PR de la spec 026, cuando el Front ya lee `indicadores[]`. **Prueba**: «Cada indicador trae su descripción una sola vez», «El mismo código de PI en dos carreras trae dos descripciones», «Cada fila nombra su indicador por posición» y «Las entradas de indicadores traen solo las claves de su lista cerrada» (`specs/026-tablero-por-rol/aceptacion/indicadores_de_la_ruta_28.feature`).

### BR-RESULTADOS-23: Cada cuenta ve la vista del tablero que le corresponde (spec 026) (propuesta)
- `vistaDelTablero(usuario)` del Front da PROFESOR, CURSO o CARRERA a partir del rol y del alcance de la sesión, sin un campo nuevo en la ruta 28 (AD-440). El profesor ve sus secciones, la coordinación del curso compara a sus profesores y la coordinación de la carrera compara cursos, SO y, en P10, competencias por nivel del curso en el plan. La coordinación que también dicta ve la vista de su alcance.
- Un curso es «de un solo profesor» cuando las secciones del curso y del periodo que dejan los filtros tienen un solo nombre. Una sección sin profesor forma el grupo «Sin profesor asignado» y cuenta como uno más, y una sección con dos profesores va bajo los dos. Con un solo profesor, la pantalla muestra una barra por sección y no «Por profesor y sección» (AD-441).
- El menú del profesor trae «Resumen de mis secciones» e «Histórico de mis secciones», y el de la carrera suma «Competencias por nivel del curso en el plan». El profesor y la coordinación del curso que abren P10 leen «Las competencias son de la coordinación de la carrera.». El título de la pantalla cambia con las filas filtradas según AD-453.
- La cuenta sin resultados publicados lee «Todavía no hay resultados publicados de sus secciones.» o «Todavía no hay resultados publicados en su alcance.», sin piezas vacías, y un filtro sin coincidencias escribe «No hay datos para lo elegido.» una sola vez en el lienzo (AD-446).
- **Fuente**: US-345, US-348, US-349, US-351, US-353 y US-354, FR-313, FR-315 y FR-318, AD-440, AD-441, AD-446 y AD-453 de la spec 026, y las tres decisiones de Jefferson del 2026-12-17.
- **Prueba**: «El menú del profesor ofrece sus dos pantallas y no las competencias», «Quien no es de la carrera lee que las competencias son de la coordinación de la carrera», «La coordinación de la carrera ve las tres pantallas», «La coordinación del curso que también dicta ve la vista de su alcance» y «Un profesor sin resultados publicados lee que todavía no los hay» (`specs/026-tablero-por-rol/aceptacion/menu_del_tablero_por_cuenta.feature`), «Dos secciones del mismo profesor se ven como curso» y «Una sección sin profesor junto a la de un profesor da dos grupos» (`specs/026-tablero-por-rol/aceptacion/curso_con_un_profesor.feature`), y «Un filtro sin coincidencias lo dice una sola vez en el lienzo» (`specs/026-tablero-por-rol/aceptacion/una_medida_una_vez.feature`).

### BR-RESULTADOS-24: La distancia a la meta y los faltantes siguen la regla del R-17 (spec 026) (propuesta)
- La tarjeta de la meta dice la distancia en puntos, que es la meta menos el porcentaje ya redondeado a un decimal, sin otro redondeo. Bajo la meta escribe «Faltan D puntos para la meta.», sobre ella «Supera la meta por D puntos.» y en ella «Llega justo a la meta.». Así, 1599 de 2000 es 79,95 %, que se escribe 80,0 % y llega justo a la meta.
- «faltan N alumnos» va solo en las filas de la pieza por PI que están bajo la meta, y N aplica la regla de BR-RESULTADOS-20 a los logrados y calificados sumados de las filas filtradas de ese PI, nunca a la suma de los faltantes de cada sección. El vector `faltan_para_la_meta` de `tests/tablero/vectores_redondeo.json` del Front lo corren Vitest y el Back, este contra `alumnos_para_la_meta()` con `ABET_FRONT_RAIZ` (AD-442).
- Con metas distintas en las filas filtradas, la tarjeta dice «Los resultados elegidos tienen metas distintas. Elija un curso o un periodo.» y no dibuja la marca ni el estado (AD-445).
- **Fuente**: US-346 y US-348, FR-312, FR-316 y FR-317, AD-442 y AD-445 de la spec 026, y BR-RESULTADOS-20.
- **Prueba**: «La tarjeta dice la distancia a la meta en puntos», «Cada indicador bajo la meta dice cuántos alumnos faltaron con la regla del R-17», «Los faltantes de un PI salen de sus calificaciones sumadas y no de sumar los de cada sección» y «Un 79,95 % se escribe 80,0 % y llega a la meta» (`specs/026-tablero-por-rol/aceptacion/resumen_del_profesor.feature`), y «Con metas distintas la tarjeta lo dice y no dibuja marca ni estado» (`specs/026-tablero-por-rol/aceptacion/curso_con_varios_profesores.feature`).

### BR-RESULTADOS-25: Una medida una sola vez, con su unidad y la conclusión en el título (spec 026) (propuesta)
- Ninguna medida aparece en dos piezas de la misma pantalla, salvo la meta del 80 %, y la prueba corre sobre el modelo de cada vista (AD-448). La leyenda del estado va una sola vez, bajo la línea de contexto.
- Una cifra que suma varios PI cuenta calificaciones, porque cada alumno cuenta una vez por indicador, y una de un solo PI cuenta alumnos. La tarjeta lo dice en su título y en su denominador.
- El título de cada pieza dice su conclusión sin repetir la cifra de la pieza, como «El PI 4.1 es el más bajo», y cambia con los filtros. Una cifra va en el título solo si no aparece en la pieza, como el cambio en puntos del histórico.
- **Fuente**: US-355 a US-358, FR-314, FR-319 y FR-321, AD-443 y AD-448 de la spec 026, y el pedido de Jefferson del 2026-12-17 de evitar que un gráfico diga lo mismo que otro.
- **Prueba**: «Ninguna medida se repite en dos piezas de una pantalla salvo la meta del 80 %» (`specs/026-tablero-por-rol/aceptacion/una_medida_una_vez.feature`), «La leyenda va una sola vez bajo la línea de contexto» (`specs/026-tablero-por-rol/aceptacion/leyenda_del_estado.feature`), «Un conteo que suma varios indicadores dice calificaciones» (`specs/026-tablero-por-rol/aceptacion/calificaciones_y_alumnos.feature`), y «El título dice cuál es el indicador más bajo sin su cifra» y «El título cambia cuando cambia un filtro» (`specs/026-tablero-por-rol/aceptacion/titulos_con_la_conclusion.feature`).

## Verification

Corrida del 2026-11-18 en el Back y en el Front, rama `feat/004-reportes-docente`, sobre un PostgreSQL 18 desechable que arma la propia suite. La más reciente va primero y cada línea lleva la fecha, el comando, el archivo de prueba y las reglas que cubre.

```text
- 2026-12-10 · npx vitest run del Front (1168 aprobadas y 1 todo en 85 archivos) y npx playwright test e2e/meta_de_la_seccion.spec.ts (5 passed) · front/tests/spec020/franja_y_hallazgos.test.tsx, front/tests/spec020/nivel_y_siglas.test.tsx, front/tests/spec020/export_y_botones.test.tsx, front/tests/spec020/respuesta_de_la_meta.test.tsx, front/tests/spec015/respuesta_de_la_meta.test.tsx y front/e2e/meta_de_la_seccion.spec.ts → cambios fechados de BR-RESULTADOS-11 y BR-RESULTADOS-21 (spec 020, T181, T182, T185, T186, T191 y T194)
- 2026-12-09 · ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider (4182 passed y 15 skipped en 694 s), la corrida aislada de los módulos de la 011 con test_lectura_gherkin_es.py (522 passed in 52.70s), npx vitest run del Front (998 aprobadas y 1 todo en 70 archivos), npm run build, npx playwright test con la API simulada (89 passed) y e2e/humo_tablero.spec.ts contra scripts/api_local.sh --sin-https (8 passed y 3 skipped) · test_tablero_de_la_coordinacion_feature.py, test_pantallas_del_tablero_feature.py, test_tablero_casos_011.py, test_validacion_tablero_011.py, test_rutas_protegidas.py, front/tests/tablero/ y front/e2e/visual.spec.ts → cambios fechados de BR-RESULTADOS-10 y BR-RESULTADOS-13 a BR-RESULTADOS-15 y reglas reescritas BR-RESULTADOS-16 a BR-RESULTADOS-19, con la ruta 28 GET /api/tablero y P8, P9 y P10 idénticas al tablero (spec 011, T051 y audit.md)
- 2026-12-07 · ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider (3394 passed y 15 skipped) y bash db/pruebas/correr_pruebas.sh («RESULTADO: todo pasó») · test_cifras_del_curso.py, test_rutas_protegidas.py → cambio fechado de BR-RESULTADOS-12, con la ruta 20 en las mismas claves (spec 016, T031 y T052)
- 2026-12-06 · ABET_FRONT_RAIZ=../front-015 uv run --frozen --no-build python -m pytest -q -p no:cacheprovider (3026 passed y 15 skipped) y npx vitest run del Front (506 aprobadas y 1 todo) · test_alumnos_para_la_meta_feature.py, test_resultados.py, test_api_resultados.py, test_api_indicadores.py, front/tests/spec015/meta.test.ts, respuesta_de_la_meta.test.tsx y meta_en_mis_logros.test.tsx → BR-RESULTADOS-09, BR-RESULTADOS-11, BR-RESULTADOS-20 y BR-RESULTADOS-21 (spec 015, audit.md)
- 2026-11-25 · ABET_FRONT_RAIZ=../front-009 uv run --frozen --no-build python -m pytest -q -p no:cacheprovider (2729 passed y 15 skipped) y npm test del Front (420 aprobadas y 1 todo) · test_resumen_del_curso_feature.py, test_resumen_del_curso_consulta.py, test_api_resumen_curso.py, test_rutas_protegidas.py, front/tests/spec009/resumen_del_curso.test.tsx → BR-RESULTADOS-12 a BR-RESULTADOS-14 (ruta 20, solo coordinación, suma de conteos sin promediar porcentajes, meta del R-17) y BR-RESULTADOS-15 (P8 sin profesores y sin recalcular), con e2e/visual.spec.ts (12 passed) para P8 a 375 px (spec 009, T040 y T041, audit.md)
- 2026-11-25 · python -m pytest tests/test_conciliar_curso.py y test_conciliacion_del_curso_feature.py · la opción --curso del conciliador compara el curso y el promedio de cada sección con la tabla maestra y dice solo igual o distinto → FR-011 de la spec 009 (BR-RESULTADOS-13)
- 2026-11-23 · uv run --frozen --no-build pytest -q -p no:cacheprovider (2095 passed y 18 skipped) y npm test del Front (283 aprobadas) · test_r17_industrial_feature.py, test_periodo_elegido_feature.py, front/tests/spec008/r17_industrial.test.tsx → BR-RESULTADOS-01 a BR-RESULTADOS-10 con el catálogo de Industrial y el periodo elegido, y BR-RESULTADOS-11 con la barra de P6 y su aria-label (spec 008, T060)
- 2026-11-18 · uv run --frozen --no-build pytest -q -p no:cacheprovider · test_resultados_feature.py, test_alcance_resultados_feature.py, test_api_resultados.py, test_resultados.py, test_rutas_protegidas.py, test_permisos_resultados.py → BR-RESULTADOS-01 a BR-RESULTADOS-10
- 2026-11-18 · npx vitest run (Front) · tests/pantallas/MisLogros.test.tsx, tests/App.test.tsx, tests/servicios/api.test.ts, tests/servicios/formato.test.ts → BR-RESULTADOS-11
- 2026-11-18 · npx playwright test e2e/humo.spec.ts (Front) contra scripts/api_local.sh del Back · los dos casos de P6 → BR-RESULTADOS-03 y BR-RESULTADOS-11 en local
- 2026-11-18 · revisar_permisos_resultados.sql en la rama develop de Neon, desde el Windows de Jefferson y en solo lectura → BR-RESULTADOS-03 (sin migración)
```

Resultado: suite completa del Back, 1440 passed y 15 skipped in 156.81s (0:02:36), con los 45 casos de los dos `.feature` de la spec 004 aprobados, 12 de ellos delegados a Vitest; Vitest del Front, 11 archivos y 164 pruebas aprobadas; humo local, 5 passed; Neon `develop`, «Faltan 0 permisos de lectura de la ruta 12.». El detalle por historia está en `specs/004-reportes-docente/audit.md`, y la corrida del humo contra la vista previa de `develop` queda para T071, después de las dos fusiones.

### Resultado por regla

Las columnas de escenarios cuentan los que la regla cita en su **Prueba**, y un caso delegado a Vitest cuenta como aprobado cuando su prueba del Front pasa.

| Regla | Escenarios (aprobados, omitidos, pendientes) | Casos | Pruebas unitarias aprobadas | Resultado |
| --- | --- | --- | --- | --- |
| BR-RESULTADOS-01 | 5, 0, 0 | 10 | 12 | Aprobada |
| BR-RESULTADOS-02 | 4, 0, 0 | 5 | 2 | Aprobada |
| BR-RESULTADOS-03 | 5, 0, 0 | 5 | 7 | Aprobada, con el `EXPLAIN` y 150 secciones (SC-005) |
| BR-RESULTADOS-04 | 2, 0, 0 | 2 | 3 | Aprobada |
| BR-RESULTADOS-05 | 3, 0, 0 | 3 | 10 | Aprobada |
| BR-RESULTADOS-06 | 2, 0, 0 | 2 | 34 | Aprobada |
| BR-RESULTADOS-07 | 6, 0, 0 | 7 | 5 | Aprobada |
| BR-RESULTADOS-08 | 3, 0, 0 | 3 | 3 | Aprobada |
| BR-RESULTADOS-09 | 3, 0, 0 | 3 | 1 | Aprobada |
| BR-RESULTADOS-10 | 2, 0, 0 | 2 | 1 | Aprobada, con un escenario delegado a Vitest |
| BR-RESULTADOS-11 | 10, 0, 0 | 12 | 20 en Vitest | Aprobada en Vitest y en el humo local; la vista previa queda para T071 |
| BR-RESULTADOS-10 (cambio del 2026-12-09) | 3, 0, 0 | 3 | 34 en `test_tablero_casos_011.py` y `test_validacion_tablero_011.py` | Aprobada, con dos escenarios delegados a Vitest y la lista cerrada de la ruta 28 |
| BR-RESULTADOS-13 (cambio del 2026-12-09) | 3, 0, 0 | 3 | Las de `tests/tablero/medidas.test.ts` y `resumen_del_curso.test.tsx` del Front | Aprobada, con los vectores de redondeo del Front en PostgreSQL con `ABET_FRONT_RAIZ` |
| BR-RESULTADOS-14 (cambio del 2026-12-09) | 3, 0, 0 | 3 | Las de `tests/tablero/` del Front | Aprobada en Vitest |
| BR-RESULTADOS-15 (cambio del 2026-12-09) | 7, 0, 0 | 7 | Las de `tests/tablero/resumen_del_curso.test.tsx` del Front | Aprobada en Vitest, en Playwright y en el humo local, con 6 escenarios de la spec 011 y 1 de la spec 009; la vista previa queda para T052 |
| BR-RESULTADOS-16 | 4, 0, 0 | 4 | 34 en `test_tablero_casos_011.py` y `test_validacion_tablero_011.py` | Aprobada, con 404 en las rutas 23 a 25 y el 401 de `GET /api/tablero` en `test_rutas_protegidas.py` |
| BR-RESULTADOS-17 | 2, 0, 0 | 2 | 34, las mismas de BR-RESULTADOS-16 | Aprobada |
| BR-RESULTADOS-18 | 3, 0, 0 | 3 | 34, las mismas de BR-RESULTADOS-16 | Aprobada, con la línea WARNING sin nombres ni correos |
| BR-RESULTADOS-19 | 15, 0, 0 | 15 | Las de `tests/tablero/` del Front | Aprobada en Vitest, con el 375 px de P8, P9 y P10 en `e2e/visual.spec.ts` (89 passed con la API simulada) |
