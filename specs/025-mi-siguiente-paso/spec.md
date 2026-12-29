# Feature Specification: Mi siguiente paso

**Feature Branch**: `docs/025-mi-siguiente-paso` del Back (spec) y del Front (contrato y MASTER.md), con la implementación en `feat/025-mi-siguiente-paso` del Back y del Front después de la aprobación (AD-430)
**Created**: 2026-12-17
**Status**: Aprobada el 2026-12-17 con la fusión del [PR #179](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/179) hacia `develop`.
**Input**: Jefferson, el 2026-12-16 a las 23:58, «Elijo la V7, pasemos a producción», sobre la maqueta V7 «Mi siguiente paso» de `prototipos_navegacion/` y su plan `prototipos_navegacion/notas/brief_produccion_v7.md`, que pide una spec con dos entregas. La entrega 1 lleva la llegada al profesor y al profesor que coordina, con el contador del menú sin quitar ninguna entrada de hoy y el camino de 4 pasos. La entrega 2 suma el registro de descargas y la llegada de la coordinación del curso, de la carrera y del Director. Del plan, «Si la spec encuentra un camino más corto, lo propone con su razón.»
**Enmienda del 2026-12-18**: acceso al R-18 de cada curso desde la pantalla de llegada de cada perfil, por los cuatro mensajes de Jefferson del 2026-12-18 que copia literal la sesión «Session 2026-12-18 (acceso al R-18)» de Clarifications. Suma US-381 a US-383 a la entrega 1 y no reescribe la línea Input de arriba
**Enmienda del 2026-12-19**: construcción de la entrega 2, con V1_24 y la versión 0.23.0, el campo `r17.declarada` para una carga con más PI que la plantilla y la regla de «también» y «además» para tres controles del mismo verbo, por el brief de la entrega 2 (`notas_spec025/brief_entrega2.md`, fuera de git) y su auditoría (Session 2026-12-19)

## Épica

> **EP-25. Mi siguiente paso (propuesta).** Hoy el profesor llega a P2 «Mis secciones», una tarjeta por sección con un camino de dos pasos, y la coordinación que no dicta llega a P7 «Avance del registro» (J-46 de la spec 007). Ninguna pantalla junta lo que la persona tiene que hacer con todos sus papeles, y la medición de la maqueta mostró que un profesor mayor en su primer uso no encuentra el paso siguiente entre secciones y menús. Esta épica suma P13 «Mi siguiente paso» (`#/siguiente`), una llegada que dice qué toca ahora con un solo botón principal, qué sigue después y, cuando nada le toca, qué falta y a quién. Lleva el camino de la sección de 2 a 4 pasos (subir el export, escribir el análisis, declarar y descargar el R-17), dice el paso en P3, P4 y P12 y suma «Mi siguiente paso» primera en el menú, con su conteo. La entrega 1 no toca la base. La entrega 2 guarda cada descarga para que el paso 4 sea un pendiente real.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999. Los escenarios del Back usan el mundo de `mundo_022()` (`tests/cargas_de_prueba.py:747-822`), con 999001 «Curso de prueba R-18» y sus secciones 901, 902 y 903, 999002 «Curso de prueba de una sección» con su 901, las cuentas PROFESOR `profesor.901`, `profesor.902`, `profesor.903` y `profesor.999002`, la cuenta COORDINADOR `coordinacion.curso` con la fila de asignatura 999001 y la cuenta COORDINADOR `direccion.amb` con la fila de carrera AMB. Cuando un escenario dice que `coordinacion.curso` dicta la 999001/902, esa sección tiene su fila en `acceso.docente_seccion` en lugar de la de `profesor.902`. Cuando dice que `profesor.901` dicta también la 999002/901, tiene la fila de esa sección en lugar de `profesor.999002`. Los escenarios del Front usan las mismas cuentas con la API simulada, y el humo usa la siembra de `--humo-025` (FR-298). El periodo vigente es 2026-2.

Prefijos e identificadores. La épica continúa la numeración (EP-25). Las historias son US-320 a US-342, porque `develop` llega a US-319. Las decisiones de la carrera siguen desde D-122, las de Jefferson desde J-200 y las del líder desde AD-414. Los requisitos son FR-273 en adelante y los criterios de éxito SC-156 en adelante, después de FR-272 y SC-155. Las tareas empiezan en T620, porque `develop` llega a T615. La pantalla nueva es P13. La entrega 1 no toma migración. La entrega 2 toma V1_22 y la consulta de control que le toque.

Enmienda del 2026-12-18. Las historias son US-381 a US-383, los requisitos FR-346 a FR-349, los criterios de éxito SC-175 y SC-176, las decisiones del líder AD-475 a AD-482, las de Jefferson J-214 a J-216, las tareas T950 a T960 y los textos R25-054 y R25-055. `develop` llega a US-361, FR-323, SC-167, AD-455, J-210 y T850, y la spec 027, sin fusionar, toma US-362 a US-380, FR-324 a FR-345, SC-168 a SC-174, AD-456 a AD-474, J-211 a J-213 y T851 a T941. La enmienda no toma migración ni regla BR nueva, y sus tres historias son de la entrega 1 (`@corte1`).

Enmienda del 2026-12-19. No suma historias. Los requisitos son FR-350 a FR-353, el criterio de éxito SC-177, las decisiones del líder AD-483 a AD-493, la de Jefferson J-217, los textos R25-056 a R25-059 y las reglas vivas BR-R17-19 y BR-R18-38. Las tareas siguen en T720 a T759.

Siglas y términos. Las de las specs 001 a 024 valen aquí. Un paso es una de las cuatro etapas del R-17 de una sección (subir el export, escribir el análisis, declarar el R-17 y descargar el R-17) o del R-18 de un curso (reunir los R-17, escribir el análisis del curso, declarar el R-18 y descargar el R-18). Un documento es el R-17 de una sección o el R-18 de un curso. Un pendiente es un documento con un paso 1, 2 o 3 que la cuenta puede hacer ahora. Un papel es profesor de una sección, coordinación de un curso o coordinación de la carrera, y el sombrero es el rótulo que dice con qué papel se hace un paso. La línea del documento es «R-17 de la sección 901 · Paso 1 de 4».

Los escenarios viven en `specs/025-mi-siguiente-paso/aceptacion/`, en español (`# language: es`), un archivo por historia. El humo con Playwright es la tarea T700. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `app/rutas/secciones.py` (ruta 4) | Suma `r17` y `cambios_sin_declarar` en las secciones con `puede_subir` verdadero, `null` en las demás, y lee en una transacción `REPEATABLE READ, READ ONLY` (entrega 1). Suma `descargado` dentro de `r17` (entrega 2) | Las demás claves, el orden, los errores y la regla de visibilidad |
| `app/rutas/sesion.py` (ruta 2) | POST y GET suman `coordina_en_periodo_vigente` | `dicta_en_periodo_vigente`, `alcance` y los errores |
| `abet_carga/avance.py` | Una función que da `cambios_sin_declarar` de varias cargas en una consulta | `etapas()`, `disponibilidades()` y la ruta 17 en la entrega 1 |
| `app/permisos.py` | Una función que lista las asignaturas con la condición de `_ESCRIBE_EL_CURSO` en un periodo | BR-ACCESO-07, BR-ACCESO-17 y BR-ACCESO-18 (J-200) |
| Rutas 7 y 22 | Un INSERT en el registro de descargas en la misma transacción, antes de responder (entrega 2) | Sus respuestas, cabeceras, guardias y orden de errores |
| Ruta 19 (.zip) | Nada | Todo |
| Rutas 17 y 29 | `descargado` (entrega 2) | Todo lo demás |
| Base | Entrega 1, nada. Entrega 2, la tabla de descargas con V1_22, sus permisos y su consulta de control | Las tablas, vistas y permisos que existen |
| Front | P13 nueva, la llegada (`pantallaInicial`, `recursosDeLlegada` y `recursosDelMenu`), el menú con su conteo, el Camino de 4 pasos en P2, la línea del documento en P3, P4 y P12, la línea antes de declarar y el aviso después de declarar en P4 y P12, un módulo puro con la regla de lo completo, el contrato y el MASTER.md | P1, P5 a P11, los rótulos del menú de hoy, «Guardar declaración» y las reglas de P12 de la spec 022 |

Cambio del 2026-12-18 (acceso al R-18). El Front suma en P13 un botón al R-18 por cada curso que coordina la cuenta y que no tiene control en pantalla (FR-346), en P7 un botón fijo al R-18 en la cabecera de cada tarjeta de curso en lugar del botón bajo el error del .zip por SO (FR-347 y AD-476), y en P12 la descarga del R-18 antes del análisis por indicador (FR-348) con el aviso de FR-349. El MASTER.md del Front y sus documentos reciben su nota fechada (T950). El Back, las rutas 2, 17, 19 y 29, el contrato de la API, la base, P8, `src/App.tsx` y `src/pantallas/MisSecciones.tsx` del Front no cambian.

## Clarifications

### Session 2026-12-17

- Q: ¿P13 reemplaza a P2? → A: No. P13 es una pantalla nueva y P2 sigue como la vista completa de las secciones, con el Camino de 4 pasos. Los destinos de los botones de P13 son las pantallas que ya existen, P3 para subir, P4 para escribir, declarar y descargar el R-17 y P12 para el R-18, en lugar de la pantalla `#/r17/<sección>` de la maqueta (AD-414).
- Q: ¿Quién decide si una sección está en el paso 2 o en el 3? → A: El Front, con las rutas 13 y 14 de su carga y la misma regla de lo completo de P4, sacada a un módulo puro que P4 y P13 comparten, para que nunca discrepen. El Back no copia la regla, porque exige las categorías solo con `EXIGIR_CLASIFICACION=1` y el Front las exige siempre que tiene el catálogo (AD-415).
- Q: ¿Qué es un R-17 declarado en la entrega 1, si nadie guarda las descargas? → A: No es un pendiente. Su paso 4 va sin marca de color, con el texto «Puede descargarlo» y la descarga como enlace secundario, y la llegada nunca dice que a la persona no le falta nada, porque el sistema no sabe si descargó. En la entrega 2 el paso 4 pasa a pendiente hasta que la cuenta descarga la declaración vigente (AD-418).
- Q: ¿La coordinación que dicta fuera de su curso ve esa sección? → A: Todavía no. Production no tiene ninguna cuenta en ese caso (lectura de solo lectura del 2026-12-17), y cambiar la regla abre las rutas 4, 12, 17, 19, 22, 28 y 29, así que BR-ACCESO-17 no cambia y la enmienda queda para después (J-200).
- Q: ¿Cambia el menú? → A: Suma «Mi siguiente paso» primera, con su conteo, y conserva todas las entradas y los rótulos de hoy, que citan los `.feature` de las specs 001 y 004 (`src/servicios/rotulos.ts:1-4`). La maqueta acortaba rótulos, y eso queda para después (AD-420).
- Q: ¿De qué cursos sale el R-18 de la coordinación en la entrega 1? → A: De `coordina_en_periodo_vigente`, un campo nuevo de la ruta 2 con las asignaturas cuyo R-18 escribe la cuenta en el periodo vigente. `alcance.asignaturas` no sirve, porque junta las filas de todos los periodos (`app/permisos.py:109-119`) y la ruta 29 de un curso de otro periodo responde 409 (AD-417).
- Q: ¿Cómo dice la espera el conteo de un curso de una sola sección? → A: Con «sección» en singular cuando el total es 1, «0 de 1 sección con R-17 listo.», como `conteoR17()` de P7 y P12 (`ABET-ULIMA-Front/src/pantallas/Avance.tsx:107`). Lo decidió Jefferson el 2026-12-17 a las 07:33 («Aplica»), J-206.
- Q: ¿De qué periodo son los pasos? → A: Siempre del periodo vigente de la ruta 18, aunque la cabecera muestre otro, porque P13 dice lo que toca en el ciclo en curso (AD-431).

### Session 2026-12-18 (acceso al R-18)

Jefferson abre el 2026-12-18 la cuenta de una coordinación que dicta la única sección de su curso y escribe cuatro mensajes, que esta enmienda copia literal salvo el usuario de esa cuenta y el código de su curso, que van entre corchetes porque el repositorio es público y no guarda datos reales (SC-161).

1. «Abrí la cuenta de [una cuenta de coordinación] no veo dónde está el procedimiento para el R18. Como ella es única profesora de esa sección de ese curso, como quedamos ella tenía que declarar a nivel de curso ahora»
2. «El procedimiento tiene que ser claro para el R18 Ósea es necesario completar el R17 antes de todos los cursos o solamente de ese curso para que se habilite el R18»
3. «El detalle es que ahora mismo no estoy encontrando forma de acceder al R18»
4. Con una captura de «Resumen de la carrera» de esa cuenta, con [su curso] elegido y el botón «Ver el R-18 del curso», «ya lo encontré, solamente lo veo cuando se selecciona, esto puede ser complicado para un docente por favor, considera mejorar esto.»

Su regla general para las pantallas también vale aquí, «que un agente con solo verlo lo pueda entender, que no tenga errores o ruido visual … conserva solo mencionar y decir lo preciso. También evita la redundancia». El diseño sale de un panel con jueces y de una auditoría de tres lentes, un crítico de arquitectura y un crítico de completitud, fuera de git en `notas_r18_acceso/`, y la revisión queda en la sección «Enmienda del 2026-12-18» de `revision-historias.md`.

- Q: ¿Qué le falta a esa cuenta? → A: Encontrar su R-18, no declararlo. La lectura de solo lectura de la base principal del 2026-12-18 da esa cuenta real de Ambiental como COORDINADOR con la fila de asignatura de un curso de una sola sección en 2026-2, del que es la única docente, con su R-17 y su R-18 declarados sobre el borrador vigente. P13 cae en el estado de fin, que junta solo los R-17 en el paso 4 (`src/servicios/siguiente_paso.ts:364-366` del Front), y ningún control de P13 lleva al R-18. En P7 «Ver el R-18 del curso» sale solo bajo el error de un .zip por SO (`src/pantallas/Avance.tsx:290-294`), y en P8 sale solo con un curso elegido (`src/pantallas/ResumenCurso.tsx:53-70`).
- Q: ¿El R-18 de un curso espera los R-17 de todos los cursos o solo los de ese curso? → A: Solo los de las secciones de ese curso en ese periodo. `estado_del_curso()` arma el estado con las secciones del curso pedido (`abet_carga/analisis_curso.py:234`), y la ruta 29 lo dice con «Faltan R-17 del curso en el periodo (completos {listos} de {total}). El R-18 se arma cuando todos están completos.» (`app/rutas/analisis_curso.py:68`). P12 ya responde la pregunta con ese texto y con el paso «Reunir los R-17» de su Camino de 4 pasos, así que P13 no suma una frase nueva (J-216).
- Q: ¿Cómo llega a su R-18 quien coordina y dicta? → A: P13 suma, debajo del estado y encima de «Ver todas mis secciones», un Secondary button «Ver el R-18 del curso {curso}» por cada curso que coordina en el periodo vigente y que no tiene ya un control en pantalla, sin marca «Ahora», sin Primary button y sin sumar al conteo del menú (US-381, FR-346 y AD-475).
- Q: ¿Y la coordinación del curso que no dicta y la de la carrera? → A: P7 suma un botón fijo «Ver el R-18 del curso» en la cabecera de cada tarjeta de curso, en todos los estados del curso y sin pedir la ruta 29 (US-382 y FR-347). El botón que hoy sale bajo el error del .zip por SO se retira, porque la tarjeta tendría dos botones al mismo destino, y la salida del error pasa a ser el de la cabecera (AD-476 y J-215).
- Q: ¿Qué cambia en P12, el destino de esos botones? → A: La descarga del R-18 declarado sube antes del análisis por indicador, y el aviso tras declarar sin otro pendiente deja de mandar a «Mis secciones», donde el R-18 no está (US-383, FR-348, FR-349, AD-478 y AD-479).
- Q: ¿Con qué periodo abre P12 el botón de P13? → A: Con el de la cabecera, como el botón de la espera de hoy, aunque P13 calcule con el vigente. Pasar el periodo a `verR18` toca `src/App.tsx`, que cambia la spec 027, así que queda como límite escrito (AD-481).
- Q: ¿El botón de P13 sale en el estado vacío? → A: La regla lo admite, pero el estado vacío no se alcanza en la entrega 1, porque P13 es de quien dicta en el periodo vigente y cada sección propia da un documento o una espera. `cursosSinControl` conserva esa rama con una prueba unitaria, y la frase del vacío pasa como nota a US-339 (AD-482).
- Q: ¿Cambia el filtro «Mostrar solo las secciones que faltan» de P7? → A: No. Con el filtro marcado, la tarjeta del curso con todas sus secciones listas se oculta con su botón, y queda como límite escrito (Edge Cases).

### Session 2026-12-19 (entrega 2)

La entrega 2 se construye el 2026-12-19 sobre `develop`, con el Back en caed1de y el Front en 22049b7. Una auditoría de solo lectura, con tres lentes, un crítico de arquitectura y un crítico de completitud, revisa las candidatas, y la revisión queda en la sección «Enmienda del 2026-12-19» de `revision-historias.md`.

- Q: ¿Por qué V1_24 y no V1_22? → A: Flyway corre con `outOfOrder = false` (`db/flyway.toml:14`) y V1_23 ya existe, así que una V1_22 nueva no correría. La tabla de FR-302 nace en V1_24, `herramientas_neon/migrar_024.sh` la corre en la rama develop de Neon y la base principal la recibe después de T941 de la spec 027 (FR-307). La versión es la 0.23.0.
- Q: ¿Cómo sabe P13 que una carga con más PI que la plantilla está declarada? → A: Con `r17.declarada` de las rutas 4 y 17, porque `disponibilidad()` revisa la plantilla antes que la declaración (`abet_carga/r17.py:311-314`) y el motivo SUPERA_PLANTILLA no lo dice. Declarada y sin cambios, la sección es un paso 4 sin descarga, no es un pendiente y no suma al conteo (FR-351 y AD-484).
- Q: ¿Qué dicen tres controles con el mismo verbo? → A: El segundo suma «también» y el tercero «además», en todos los verbos, y así ningún par empieza con las mismas cuatro palabras. Los pasos 4 de «Después le toca» dicen «Ir a descargar…» y abren P4 o P12 con la descarga a la vista, así que la única descarga de P13 es la de la tarjeta. Solo un cuarto control del mismo verbo, con cuatro SO o más, queda como límite escrito (FR-350 y AD-490).
- Q: ¿Qué dice el fin de la entrega 2? → A: «Ya declaró y descargó sus {n} R-17. No le falta nada.», sin controles de descarga, porque todo está descargado y P2 y P4 conservan la descarga (AD-486). Quien no tiene R-17 propios lee «Ya declaró y descargó el R-18 de su curso. No le falta nada.», y la carrera sin nada que descargar ni cursos en «La carrera» lee «Por ahora no le toca nada.» (FR-352 y AD-487).
- Q: ¿Cuentan en el menú los R-18 que la carrera descarga? → A: No. Son documentos para ver y descargar, no órdenes (US-340). El conteo suma los pasos 1 a 3 y el paso 4 propio sin descargar (AD-488).
- Q: ¿De dónde sale «La carrera»? → A: De la ruta 17 del periodo vigente, con los cursos que tienen un R-17 que falta. La ruta 29 se pide solo para los cursos con todos sus R-17 listos que la cuenta no coordina, para la tarjeta de la carrera. Un curso en el paso 2 o 3, o con bloqueo, no aparece, y queda como límite escrito (FR-353 y AD-489).
- Q: ¿Qué hace un Front nuevo frente a un Back sin las claves nuevas? → A: Sin `r17.descargado` en la ruta 4, o sin `descargado` en la ruta 29, ese documento sigue la regla de la entrega 1 (AD-418), así que los escenarios de la entrega 1 siguen ciertos para ese Back (AD-492).
- Q: ¿La ruta 22 sigue siendo de solo lectura? → A: No. Anota la descarga en la misma transacción, que pasa a REPEATABLE READ de lectura y escritura, y dos escenarios de las specs 022 y 024 cambian de título sin cambiar lo que comparan de las tablas de V1_19 (AD-483 y AD-493).

### Session 2026-12-20 (D-122 y el paso 4 de P2)

Jefferson delega el 2026-12-20 las dos decisiones que la entrega 2 deja abiertas («decide tú, usa el texto que recomiendas y sigue con el trabajo»), sin fusionar a `main` ni publicar en Production.

- Q: ¿Qué ve en la entrega 2 un R-17 o un R-18 declarado antes del registro de descargas (D-122)? → A: «Declarado. Falta descargarlo.», el valor provisional, que queda como decisión. El sistema conoce las descargas solo por `abet.descarga`, así que la persona que descargó antes de V1_24 descarga una vez más y recibe el documento vigente. Distinguir esas declaraciones pediría que el Back comparara cada declaración con la fecha de V1_24 y que P13 sumara un segundo texto, para un caso que desaparece con una descarga o con una declaración nueva (AD-425).
- Q: ¿Qué dice P2 en el paso 4 de una carga con más PI que la plantilla, declarada y sin cambios? → A: «No disponible», con el punto hueco y sin etiqueta de color, y la tarjeta repite el mensaje de P4 en lugar de la línea que invita a descargar el R-17 (FR-351 y R25-060). La revisión de Codex de T745 encuentra que P2 dice «Puede descargarlo» en esa sección y ofrece un documento que la ruta 7 rechaza con 422.

## User Scenarios & Testing *(mandatory)*

### US-320: La ruta 4 dice el estado del R-17 de cada sección propia (Priority: P1)

Como profesor, quiero que la lista de mis secciones diga si el R-17 de cada una está listo y si tengo cambios sin declarar, para que mi llegada me diga el paso que me toca sin abrir cada sección.

**Why this priority**: Es la entrada de P13, del conteo y del Camino de 4 pasos. La ruta 17, que ya trae `r17`, responde 403 al profesor (`app/rutas/avance.py:47-48`).

**Independent Test**: con el mundo de la 022, `profesor.901` pide la ruta 4 y la 999001/901 trae `r17` {listo true, motivo null} y `cambios_sin_declarar` falso; después de guardar un borrador con la ruta 15 trae `cambios_sin_declarar` verdadero y `r17.listo` sigue verdadero; `direccion.amb` pide la ruta 4 y todas sus secciones traen los dos campos en `null`.

**Base**: `abet.carga`, `abet.mejora_borrador` y `abet.mejora_declaracion` (V1_15), `r17.disponibilidad()` (`abet_carga/r17.py:295-314`), `avance.disponibilidades()` y `avance.cargas_provisionales()` (`abet_carga/avance.py:122-140`), `permisos.secciones_donde_sube()`, y las pruebas de claves cerradas de `tests/test_api_secciones.py:46-61` y `:131-135`.

**Pantalla**: ninguna. La ruta 4, que usan P13 y P2.

**Acceptance Scenarios** (`ruta_4_con_r17.feature`): una sección declarada trae `r17` listo sin cambios; un borrador posterior a la declaración enciende `cambios_sin_declarar` sin cambiar `r17.listo`; un borrador sin ninguna declaración trae `cambios_sin_declarar` verdadero y `motivo` DECLARACION_PENDIENTE; una carga publicada sin borrador ni declaración trae DECLARACION_PENDIENTE y `cambios_sin_declarar` falso; una sección sin carga publicada trae SIN_CARGA_PUBLICADA y `cambios_sin_declarar` falso; una carga con más PI que la plantilla trae SUPERA_PLANTILLA; en la sección que dicta la coordinación, la ruta 4 y la 17 dicen lo mismo; las secciones donde la cuenta no sube traen los dos campos en `null`; sin sesión la ruta responde 401; la respuesta no trae textos del análisis ni datos de personas.

---

### US-321: La ruta 2 dice los cursos que la cuenta coordina en el periodo vigente (Priority: P1)

Como profesor que coordina su curso, quiero que el sistema sepa qué R-18 escribo en el ciclo en curso, para que mi llegada no me muestre cursos de otros ciclos ni de otras personas.

**Why this priority**: Sin el campo, P13 pide la ruta 29 de cada código de `alcance.asignaturas`, que trae todos los periodos, y la ruta 29 no distingue un curso propio que espera R-17 de uno de solo lectura (`app/rutas/analisis_curso.py:251-254`).

**Independent Test**: `coordinacion.curso` con la fila de asignatura 999001 en 2026-2 ingresa y la respuesta de POST y de GET `/api/sesion` trae `coordina_en_periodo_vigente` ["999001"]; `direccion.amb`, con solo la fila de carrera, trae []; `profesor.901` trae [].

**Base**: `acceso.coordinacion_alcance`, la condición de `_ESCRIBE_EL_CURSO` (`app/permisos.py:120-130`), `SesionSalida` y `UsuarioSalida` (`app/rutas/sesion.py:40-90`) y `UsuarioSalida` de la activación (`app/rutas/activacion.py:47-74`).

**Pantalla**: ninguna.

**Acceptance Scenarios** (`ruta_2_cursos_que_coordina.feature`): la coordinación del curso trae su curso del periodo vigente; una fila de asignatura de otro periodo no cuenta; una fila de carrera no cuenta; el profesor trae una lista vacía; la lista sale ordenada y sin repetidos en POST y en GET; la activación de la cuenta trae la misma lista.

---

### US-322: La tarjeta «Ahora» de la llegada (Priority: P1)

Como profesor mayor que entra por primera vez, quiero llegar a una sola pantalla que me diga qué hacer ahora con un solo botón, para no perderme entre secciones y menús.

**Why this priority**: Es el corazón de la V7 que Jefferson eligió.

**Independent Test**: con la API simulada, `profesor.999002` sin carga en la 999002/901 ingresa y ve el título «Mi siguiente paso», una tarjeta con el sombrero «Profesor», la marca «Ahora», «R-17 de la sección 901 · Paso 1 de 4», «Subir el export de la sección 901», su razón y un solo botón principal «Ir a subir el export de la sección 901», visible sin desplazar a 375x812.

**Base**: rutas 4, 8, 13 y 14, y el módulo puro de lo completo (AD-415).

**Pantalla**: P13.

**Acceptance Scenarios** (`tarjeta_ahora.feature`): sin export, paso 1 con «Ir a subir el export…»; con la última carga rechazada, paso 1 con «Ir a subir el export corregido…» y su razón; con el export publicado y PI sin completar, paso 2 con cuántos PI faltan y «Ir a escribir el análisis…»; con todo completo sin declarar, paso 3 con «Ir a declarar el R-17…»; con cambios sin declarar sobre una declaración anterior, paso 3 con «Tiene cambios sin declarar.»; el botón abre P3 o P4 de esa sección con la acción a la vista a 375x812; la pantalla tiene una sola marca «Ahora» y un solo botón principal; ningún texto de la tarjeta trae una fecha.

---

### US-323: El orden de los pasos con varias secciones y papeles (Priority: P1)

Como profesor que coordina su curso, quiero que la llegada ponga primero lo que falta hacer en mis secciones y después mi R-18, para hacer las cosas en el orden en que se destraban.

**Why this priority**: Sin un orden fijo, la tarjeta cambia de sección sin razón y la persona no confía en ella.

**Independent Test**: `coordinacion.curso` dicta la 999001/902 sin export y coordina 999001 con los demás R-17 listos; la tarjeta es la de la 999001/902 en el paso 1 y el R-18 de 999001 no es un pendiente.

**Base**: rutas 2 (`coordina_en_periodo_vigente`), 4, 8, 13, 14 y 29.

**Pantalla**: P13.

**Acceptance Scenarios** (`orden_de_los_pasos.feature`): las secciones con cambios sin declarar van primero; después las demás secciones con un pendiente en el orden de la ruta 4; después los R-18 con cambios sin declarar o desactualizados; después los demás R-18 en paso 2 o 3; un R-18 que espera R-17 no es un pendiente; una sección de otra persona nunca entra en los pasos; un curso que la ruta 29 rechaza con 409 queda fuera; una sección sin plan de medición no es un pendiente.

---

### US-324: «Después le toca» y la vista completa (Priority: P2)

Como profesor con más de un pendiente, quiero ver lo que sigue sin que compita con lo de ahora y llegar a todas mis secciones, para saber cuánto me queda.

**Base**: los pasos de US-323.

**Pantalla**: P13 y P2.

**Acceptance Scenarios** (`despues_le_toca.feature`): con tres pendientes, «Después le toca» trae dos ítems, cada uno con su sombrero, su línea del documento y un botón secundario, sin la marca «Ahora»; con cuatro pendientes sigue con dos ítems; con un solo pendiente la sección no aparece; ningún botón visible de P13 empieza con las mismas cuatro palabras que otro, y el segundo de un mismo verbo suma «también» («Ir a subir también el export de la sección 903»); el enlace «Ver todas mis secciones» del pie abre P2.

---

### US-325: El estado de espera (Priority: P2)

Como coordinación que ya hizo lo suyo, quiero que la llegada me diga qué falta y a quién le toca, para no buscar una orden que no puedo cumplir.

**Base**: ruta 29 (`listo`, `faltan`, `total` y `secciones[].motivo`) y ruta 17 (`etapa`, que separa SIN_CARGA de SIN_PROFESOR, `abet_carga/avance.py:36-47`), que la llegada de la coordinación ya precarga.

**Pantalla**: P13.

**Acceptance Scenarios** (`estado_de_espera.feature`): con su sección declarada y la 999001/901 sin export, la llegada dice «Por ahora no le toca nada.» y «El R-18 de 999001 espera el R-17 de la sección 901, que sube su profesor. 2 de 3 secciones con R-17 listo.», sin marca «Ahora» ni botón principal, con el botón secundario «Ir a 999001 para ver qué falta» que abre P12 de ese curso; con la última carga rechazada dice «que corrige su profesor»; con la carga publicada sin R-17 listo dice «que termina su profesor»; con una sección sin profesor dice «que todavía no tiene profesor asignado»; un profesor con su única sección sin plan lee «La sección 901 espera el plan de medición, que registra la Coordinación de la carrera.»; el texto de qué falta va antes del botón a 375x812; ningún texto nombra a una persona.

---

### US-326: El estado de fin de la entrega 1 (Priority: P1)

Como profesor que ya declaró todo, quiero que la llegada me diga que declaré y dónde descargar mis R-17, para no quedarme con un pendiente que no existe.

**Why this priority**: Sin registro de descargas, el paso 4 no puede quedar pendiente para siempre, y la llegada no puede afirmar que no falta nada (plan de producción y crítica de DA-05).

**Independent Test**: `profesor.901` con la 999001/901 y la 999002/901 declaradas sin cambios ingresa y ve «Ya declaró el R-17 de sus 2 secciones. Puede descargarlos aquí o en Mis secciones.» y la descarga de cada R-17 como enlace secundario, sin marca «Ahora» ni botón principal.

**Base**: rutas 4 y 13 (los SO de la carga, spec 024) y `EnlaceR17`.

**Pantalla**: P13.

**Acceptance Scenarios** (`estado_de_fin.feature`): todo declarado da el estado de fin con un enlace de descarga por sección, y uno por SO cuando la carga mide dos SO o más (J-198 de la spec 024); con una sola sección dice «Ya declaró el R-17 de su sección. Puede descargarlo aquí o en Mis secciones.»; una sección con cambios sin declarar no deja llegar al estado de fin; una sección con SUPERA_PLANTILLA no ofrece descarga y repite el mensaje de P4; ningún texto dice «No le falta nada»; el estado de fin no suma al conteo del menú.

Cambio del 2026-12-19 (AD-492). Estos escenarios rigen cuando la ruta 4 no trae `r17.descargado` ni la ruta 29 trae `descargado`, como un Back anterior a la 0.23.0. Con esas claves, el fin de la entrega 2 es el de FR-352 (`falta_descargarlo.feature`).

---

### US-327: «Mi siguiente paso» en el menú, sin quitar ninguna entrada (Priority: P1)

Como profesor, quiero volver a «Mi siguiente paso» desde cualquier pantalla, para retomar donde dejé.

**Why this priority**: El encargo pide el menú sin quitar ninguna entrada de hoy, y el plan lo repite para los cinco perfiles.

**Independent Test**: el menú del profesor es «Mi siguiente paso», «Mis secciones», «Cargas» y «Ver mis logros por SO»; el de la coordinación que dicta suma «Mi siguiente paso» primera antes de sus entradas de hoy; el de la coordinación que no dicta sigue como hoy en la entrega 1.

**Base**: `src/App.tsx:550-605` y `src/servicios/rotulos.ts`.

**Pantalla**: la cabecera de todas las pantallas con sesión.

**Acceptance Scenarios** (`menu_con_mi_siguiente_paso.feature`): la entrada va primera para el profesor y la coordinación que dicta; cada uno de los cinco perfiles conserva sus entradas y rótulos de hoy en el mismo orden; la entrada lleva `aria-current="page"` en P13; la coordinación que no dicta no la ve en la entrega 1.

Cambio del 2026-12-19 (FR-353). Desde la entrega 2, el menú trae la entrada para toda cuenta COORDINADOR, y el escenario de la coordinación que no dicta cambia de título y pasa a la entrega 2.

---

### US-328: El conteo del menú (Priority: P1)

Como profesor, quiero ver cuántos documentos tengo pendientes junto a «Mi siguiente paso», para saber cuánto me falta sin abrir la pantalla.

**Why this priority**: El encargo lo nombra («el contador del menú»).

**Independent Test**: con dos secciones pendientes el botón muestra «2» y el lector oye «Mi siguiente paso, 2 pendientes»; tras declarar un R-17 en P4 el conteo baja a 1 sin recargar.

**Base**: la ruta 4 en la memoria de la precarga de la spec 019 (`src/servicios/precarga.ts`), la ruta 29 de cada curso de `coordina_en_periodo_vigente` y la época de los datos (`src/servicios/api.ts`).

**Pantalla**: la cabecera.

**Acceptance Scenarios** (`conteo_del_menu.feature`): el conteo suma una unidad por documento con un paso 1, 2 o 3; un R-17 declarado sin cambios no suma; un R-18 que espera R-17 no suma; con 0 no hay número y el nombre es «Mi siguiente paso»; el nombre accesible dice «1 pendiente» o «{n} pendientes»; el conteo se pone al día tras subir, declarar y el primer guardado que deja cambios sin declarar; el conteo no es una región viva propia; el número no cambia el ancho del botón entre 1 y 99.

Cambio del 2026-12-19 (AD-488 y AD-492). El escenario del R-17 declarado que no suma rige sin `r17.descargado`. Un escenario nuevo comprueba que un R-18 que la carrera solo ve y descarga no suma.

---

### US-329: La llegada por cuenta (enmienda de J-46) (Priority: P1)

Como profesor, o coordinación que dicta en el periodo vigente, quiero que al ingresar se abra «Mi siguiente paso», para empezar por lo que me toca.

**Why this priority**: Sin ella P13 existe y nadie llega.

**Independent Test**: `profesor.901` ingresa y la dirección termina en `#/siguiente`; `coordinacion.curso` que dicta también; `direccion.amb`, que no dicta, abre P7 como hoy.

**Base**: `dicta_en_periodo_vigente` de la ruta 2, `pantallaInicial`, `pantallaDeLlegada`, `recursosDeLlegada` y `recursosDelMenu` (`src/servicios/precarga.ts:250-262`), y las pruebas que fijan la llegada (FR-301).

**Pantalla**: P13 y P7.

**Acceptance Scenarios** (`llegada_por_cuenta.feature`): el profesor y la coordinación que dicta llegan a P13 al ingresar y al activar la cuenta; la coordinación que no dicta llega a P7; un fragmento desconocido con sesión cae en la llegada de la cuenta; una cuenta sin secciones en el periodo vigente ve en P13 «No tiene secciones asignadas en el periodo 2026-2.» con el enlace a Mis secciones; un error de red o un 500 muestra el error de siempre con su reintento; un 401 vuelve a P1; la llegada precarga los recursos de P13.

Cambio del 2026-12-19 (FR-353). Desde la entrega 2, toda cuenta COORDINADOR llega a P13, y el escenario de la coordinación que no dicta cambia de título y pasa a la entrega 2.

---

### US-330: El camino de 4 pasos en «Mis secciones» (Priority: P1)

Como profesor, quiero ver en cada sección los cuatro pasos del R-17 con su marca, para saber dónde va cada una.

**Why this priority**: El encargo lo nombra («el camino de 4 pasos»), y P2 sigue siendo la vista completa.

**Independent Test**: la 999002/901 con carga publicada y un PI sin causa muestra «Subir el export» Hecho, «Escribir el análisis» Ahora, «Declarar el R-17» Pendiente y «Descargar el R-17» Pendiente.

**Base**: rutas 4, 8, 13 y 14, `MisSecciones.tsx:44-57` y `:155`.

**Pantalla**: P2.

**Acceptance Scenarios** (`camino_de_4_pasos.feature`): cuatro pasos con sus marcas escritas; una carga rechazada marca el paso 1 «Corregir»; un R-17 declarado marca los pasos 1 a 3 «Hecho» y el paso 4 dice «Puede descargarlo», sin marca de color; la sección que dicta la coordinación también trae el camino y las demás secciones del curso no; una sección sin plan no trae camino; la pantalla tiene como mucho una marca «Ahora»; el lector oye «Paso 2 de 4, ahora. Escribir el análisis»; el Esqueleto de P2 reserva el alto de los 4 pasos.

Cambio del 2026-12-19 (AD-492). El escenario del R-17 declarado con «Puede descargarlo» rige sin `r17.descargado`.

---

### US-331: La línea del documento y el paso en P3 y P4 (Priority: P1)

Como profesor que llegó desde «Mi siguiente paso», quiero que la pantalla diga en qué documento y en qué paso estoy, para confirmar que el botón me trajo al lugar correcto.

**Why this priority**: En la medición, el botón llevaba a una pantalla con otro botón casi igual y la persona creía que ya había declarado (enmienda del 16-12 de la V7).

**Independent Test**: P3 de la 999002/901 dice bajo el título «R-17 de la sección 901 · Paso 1 de 4, subir el export» con el Camino de 4 pasos; P4 de la carga vigente con todo escrito dice «Paso 3 de 4, declarar el R-17».

**Base**: P3 (`SubirExport.tsx`), P4 (`ResultadoCarga.tsx`), rutas 4, 13 y 14.

**Pantalla**: P3 y P4.

**Acceptance Scenarios** (`linea_del_paso.feature`): P3 dice el paso 1, también en modo reemplazo; P4 de la carga vigente dice el paso 2, el 3 o el 4; P4 de una carga REEMPLAZADA, RECHAZADA o EN_CURSO no muestra la línea; la acción del paso queda a la vista sin desplazar a 375x812 en P3 y al abrir P4 desde el botón de la llegada en los pasos 2 y 3.

**Cambio del 2026-12-17 (J-208, cerrada por Jefferson).** En P3 a 375x812 queda a la vista la línea del paso, y el control del archivo va debajo de «Antes de subir», como exige US-60 de la spec 007.

---

### US-332: Lo que pasa al declarar, antes de declarar (Priority: P2)

Como profesor, quiero saber antes de declarar qué pasa al declarar, para no cerrar el documento sin darme cuenta.

**Base**: `AnalisisPorIndicador.tsx` y `AnalisisDelCursoPorIndicador.tsx`, rutas 16 y 31; V1_15 y V1_17, donde cada declaración es una fila nueva y la anterior sigue guardada.

**Pantalla**: P4 y P12.

**Acceptance Scenarios** (`antes_de_declarar.feature`): sobre «Guardar declaración» de P4 se lee «Al declarar, el R-17 queda listo para descargar. Si después cambia un texto, declare de nuevo.»; en P12, la misma línea con el R-18; la línea va antes del botón en el orden de lectura y el botón la nombra con `aria-describedby`; la coordinación de la carrera no ve la línea, porque no ve el botón.

---

### US-333: El aviso tras declarar con la descarga a la vista (Priority: P1)

Como profesor, quiero descargar el R-17 desde donde declaré y saber qué sigue, para cerrar la sección sin buscar el botón al pie.

**Why this priority**: En la medición, la descarga quedaba al pie de P4 y el profesor no la encontraba después de declarar.

**Independent Test**: tras «Guardar declaración» con un 201, junto al botón se lee «Declaró el R-17 de la sección 901. Ya puede descargarlo.» con la descarga del R-17 al lado, a la vista a 375x812; si la cuenta tiene otro pendiente, el aviso trae «Ir a Mi siguiente paso».

**Base**: `ResultadoCarga.tsx:255-283`, `EnlaceR17`, ruta 16 y los pasos de US-323.

**Pantalla**: P4.

**Acceptance Scenarios** (`aviso_tras_declarar.feature`): el aviso y la descarga aparecen junto al botón tras el 201; con dos SO o más, un enlace por SO; con otro pendiente, el aviso trae el botón secundario «Ir a Mi siguiente paso»; sin otro pendiente, el aviso suma «Puede volver a descargarlo desde Mis secciones.»; un 422 de la ruta 16 no muestra el aviso; el aviso no mueve el foco.

---

### US-334: El R-18 paso a paso en P12 (Priority: P1)

Como coordinación del curso, quiero ver en P12 en qué paso del R-18 voy, para saber si me toca reunir, escribir, declarar o descargar.

**Why this priority**: El encargo lo nombra («el R-18 paso a paso para la coordinación»).

**Independent Test**: con 2 de 3 secciones con R-17 listo, P12 de 999001 dice «R-18 del curso 999001 · Paso 1 de 4, reunir los R-17» sin la marca «Ahora» cuando la sección que falta es de otro profesor; con todo listo y el análisis vacío, «Paso 2 de 4, escribir el análisis del curso».

**Base**: `AnalisisDelCurso.tsx` y `AnalisisDelCursoPorIndicador.tsx` (`conCambiosSinDeclarar`, `:349-365`, y `MSG_DESACTUALIZADO`), ruta 29.

**Pantalla**: P12.

**Acceptance Scenarios** (`r18_paso_a_paso.feature`): reunir, escribir, declarar y descargar con su Camino de 4 pasos; el paso 1 lleva «Ahora» solo si una sección que falta es de la propia cuenta; el análisis desactualizado vuelve al paso 3 con su aviso de siempre; tras declarar con un 201 se lee «Declaró el R-18 del curso 999001. Ya puede descargarlo.» con la descarga a la vista; la coordinación de la carrera ve los pasos sin marca «Ahora» y sin campos; un curso con bloqueo (REGLAS_DISTINTAS, MAS_DE_44_SECCIONES o CURSO_DE_VARIAS_CARRERAS) queda en el paso 1 sin «Ahora»; el sombrero no se repite en P12.

---

### US-335: El registro de las descargas del R-17 de una sección (Priority: P1, entrega 2)

Como profesor, quiero que el sistema recuerde que descargué el R-17 vigente de mi sección, para que mi llegada no me pida descargarlo otra vez.

**Why this priority**: Es la entrada del paso 4 real y del estado de fin de la entrega 2.

**Independent Test**: `profesor.901` descarga el R-17 de la carga 501 con la ruta 7 y respuesta 200; la tabla de descargas suma una fila con su usuario, el documento R17, la declaración vigente 701, el SO si la pidió por SO y la hora; un 409 de la ruta 7 no suma filas.

**Base**: tabla nueva de V1_22 (propuesta, `abet.descarga`), `abet.mejora_declaracion`, ruta 7 (`app/rutas/cargas.py:240-264`).

**Pantalla**: ninguna.

**Acceptance Scenarios** (`registro_de_descargas_r17.feature`): una descarga entregada deja una fila con la declaración vigente; una descarga por SO deja el SO; un 403, 409 o 422 no deja fila; si el INSERT falla, la ruta responde 500 sin archivo; la tabla no guarda datos de estudiantes ni el archivo; el rol de la aplicación solo inserta y lee.

Cambio del 2026-12-19 (AD-483 y AD-485). La tabla nace en V1_24 y no en V1_22, porque V1_23 ya existe y Flyway corre con `outOfOrder = false`. El esquema de los rechazos usa a profesor.901 para el 403 y a profesor.903 para el 409 y el 422, porque la ruta 7 no le da 403 a profesor.903 sobre su propia sección (`app/rutas/cargas.py:248-252`).

---

### US-336: El registro de las descargas del R-18 (Priority: P1, entrega 2)

Como coordinación del curso, quiero que el sistema recuerde que descargué el R-18 vigente, para que mi llegada no me lo pida otra vez.

**Base**: la tabla de US-335, la ruta 22 (`app/rutas/resumen_curso.py:284`) y la declaración del análisis del curso.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`registro_de_descargas_r18.feature`): la ruta 22 entregada deja una fila con el curso, el periodo y la declaración vigente del análisis; un rechazo con `X-ABET-R18` no deja fila; la ruta 19 (.zip) no deja fila.

Cambio del 2026-12-19 (AD-483 y AD-493). La ruta 22 rechaza un R-18 sin declarar con 409 SIN_DECLARAR y sin la cabecera `X-ABET-R18`, que solo pone la ruta 19 (`app/rutas/resumen_curso.py:237` y `:318-319`), así que el escenario del rechazo pide el 409. La transacción de la ruta pasa a lectura y escritura, y los escenarios de solo lectura de las specs 022 y 024 cambian de título.

---

### US-337: Lo descargado en las rutas 4, 17 y 29 (Priority: P1, entrega 2)

Como persona que descarga, quiero que mis rutas digan si ya descargué el documento vigente, para que la pantalla diga «Declarado. Falta descargarlo.» o «Hecho».

**Base**: la tabla de US-335, rutas 4, 17 y 29.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`lo_descargado.feature`): `r17.descargado` vale verdadero solo si la cuenta de la sesión descargó la declaración vigente, con o sin SO (J-205); declarar otra vez lo apaga; la descarga de otra cuenta no cuenta; la ruta 29 suma `descargado` del R-18 con la misma regla; un R-17 sin declarar trae `descargado` falso.

Cambio del 2026-12-19 (FR-351 y AD-484). `r17` suma también `declarada`, con dos escenarios de la ruta 4, y un escenario nuevo comprueba que la ruta 17 dice lo descargado con la misma regla que la ruta 4.

---

### US-338: «Declarado. Falta descargarlo.» y el paso 4 (Priority: P1, entrega 2)

Como profesor, quiero que el paso 4 quede pendiente hasta que descargue el R-17 vigente, para no olvidar llevarlo a Blackboard.

**Base**: US-337.

**Pantalla**: P13, P2 y P4.

**Acceptance Scenarios** (`falta_descargarlo.feature`): declarado y sin descargar, la llegada pone ese paso después de los pasos 1 a 3, «Paso 4 de 4», con el botón «Descargar el R-17 de la sección 901» que descarga en ese clic, o un enlace por SO con dos SO o más; tras descargar, la sección dice «Hecho» y el conteo baja; una descarga que falla con 409 o 422 no deja «Hecho»; un R-17 declarado antes de V1_22 dice «Declarado. Falta descargarlo.» (D-122); el estado de fin pasa a «Ya declaró y descargó sus 2 R-17. No le falta nada.».

Cambio del 2026-12-19 (FR-350, FR-351, FR-352 y AD-486). El segundo enlace por SO suma «también» y el tercero «además», el fin no trae controles de descarga, y escenarios nuevos cubren tres SO, el paso 4 de «Después le toca» con «Ir a descargar…», la carga SUPERA_PLANTILLA declarada que no es un pendiente y el fin con documentos de dos clases.

Cambio del 2026-12-20 (FR-351 y R25-060). Un esquema nuevo de `falta_descargarlo.feature` comprueba que P2 no ofrece la descarga de una carga con más PI que la plantilla, declarada y sin cambios, al profesor ni a la coordinación que dicta la sección.

---

### US-339: La llegada de la coordinación del curso que no dicta (Priority: P1, entrega 2)

Como coordinación del curso que no dicta, quiero llegar a «Mi siguiente paso» con mi R-18, para no leer el avance completo cuando solo me toca un paso.

**Base**: ruta 29, `coordina_en_periodo_vigente` y `pantallaInicial`.

**Pantalla**: P13.

**Acceptance Scenarios** (`llegada_coordinacion_del_curso.feature`): sin secciones propias y con todos los R-17 listos, ingresa y la tarjeta dice «Coordinación del curso» y «R-18 del curso 999001 · Paso 2 de 4»; mientras falten R-17, el estado de espera de US-325; P7 sigue en el menú.

Nota del 2026-12-18 (AD-482). Cuando esta cuenta llegue a P13 con su R-18 declarado, P13 queda en el estado vacío, cuya frase «No tiene secciones asignadas en el periodo {periodo}.» (FR-292) no describe a una coordinación sin secciones propias. Esta historia decide esa frase y suma su escenario «sin R-17 propios y con el R-18 declarado», en el que el bloque de FR-346 trae el botón del R-18. Con FR-305, el paso 4 del R-18 pendiente de descargar es un control en pantalla, así que `cursosSinControl` lo deja fuera y lo devuelve cuando el curso pasa a «Hecho».

Cambio del 2026-12-19 (FR-352 y AD-487). La frase de la nota es «Ya declaró y descargó el R-18 de su curso. No le falta nada.», o «Ya declaró y descargó el R-18 de sus {n} cursos. No le falta nada.», con el botón de FR-346. Con el R-18 declarado y sin descargar, su tarjeta es la descarga. Tres escenarios nuevos cubren los dos casos y el plural.

---

### US-340: La tarjeta de la coordinación de la carrera (Priority: P1, entrega 2)

Como coordinación de la carrera, quiero llegar al R-18 listo para descargar de un curso que no coordino, para ver y descargar sin órdenes que no me tocan.

**Base**: ruta 29 de cada curso de su carrera en el periodo vigente y US-337.

**Pantalla**: P13.

**Acceptance Scenarios** (`tarjeta_de_la_carrera.feature`): ingresa y un R-18 declarado y no descargado es su tarjeta, con el sombrero «Coordinación de la carrera», la insignia «Ver y descargar» y el botón «Descargar el R-18 del curso 999001»; ningún botón de P13 dice escribir ni declarar un R-18; sin R-18 listos, el estado de espera; un curso de otra carrera no aparece.

Cambio del 2026-12-19 (FR-352 y AD-488). La carrera con todo descargado y sin cursos en «La carrera» lee «Por ahora no le toca nada.» y no la frase del estado vacío, y sus R-18 no suman al conteo del menú.

---

### US-341: La sección «La carrera» (Priority: P2, entrega 2)

Como coordinación de la carrera, quiero ver cada curso que no puede cerrar su R-18 y por qué, para saber a quién preguntar.

**Base**: ruta 17 (`etapa`) y ruta 29.

**Pantalla**: P13.

**Acceptance Scenarios** (`la_carrera.feature`): cada curso que no cierra trae su motivo con la regla de textos de US-325, como «999002 no puede cerrar su R-18. Falta el R-17 de la sección 901, sin export.», con «Ir a 999002 para ver qué falta»; una sección sin profesor dice «sin profesor asignado».

Cambio del 2026-12-19 (FR-353 y AD-489). «La carrera» sale de la ruta 17 y lista solo los cursos con un R-17 que falta. Un escenario nuevo fija el límite escrito, un curso con todos sus R-17 listos y el R-18 sin declarar no aparece.

---

### US-342: La llegada del Director con sus tres papeles (Priority: P1, entrega 2)

Como Director que dicta, coordina un curso y coordina la carrera, quiero una sola llegada con mis pasos de profesor y de curso primero, para que la carrera no me tape lo mío.

**Base**: ruta 2 (`alcance.carreras`, `coordina_en_periodo_vigente` y `dicta_en_periodo_vigente`), rutas 4, 17 y 29.

**Pantalla**: P13.

**Acceptance Scenarios** (`llegada_del_director.feature`): con una sección sin declarar, la tarjeta es la de su sección con el sombrero «Profesor», y después van su curso y «La carrera»; un papel de carrera nunca reemplaza a los otros dos.

---

### US-381: El R-18 de cada curso que coordina, desde «Mi siguiente paso» (Priority: P1, enmienda del 2026-12-18)

Como coordinación del curso que dicta, quiero que P13 me deje abrir el R-18 de cada curso que coordino en cualquier estado, para no buscarlo en «Resumen de la carrera».

**Why this priority**: Es el caso que origina la enmienda. Con su R-17 y su R-18 declarados, P13 cae en el estado de fin, que junta solo los R-17 en el paso 4 (`src/servicios/siguiente_paso.ts:364-366` del Front), y un R-18 en el paso 1 o en el paso 4 nunca es un pendiente (`esPendiente`, `:138`), así que ningún control de P13 lleva a P12 en esos estados.

**Independent Test**: con la API simulada, `coordinacion.curso` dicta la 999002/901 y coordina 999002 como única fila de asignatura, con su R-17 y su R-18 declarados sin cambios; P13 dice «Ya declaró el R-17 de su sección.» con su descarga y trae un solo Secondary button «Ver el R-18 del curso 999002», sin marca «Ahora» ni Primary button, y al pulsarlo la dirección termina en `#/r18?asignatura=999002`.

**Base**: rutas 2 (`coordina_en_periodo_vigente`), 4, 17 y 29; `estadoDeLaLlegada` (`src/servicios/siguiente_paso.ts:349-366`), `cargarLaLlegada` y `cursosDe` (`src/servicios/pendientes.ts:26` y `:57`), que dejan fuera el curso con 409 o 403; el corte de tres pendientes de `Llegada` (`src/pantallas/MiSiguientePaso.tsx:101`); `alVerR18`; y la función pura nueva `cursosSinControl` con la constante `A_LA_VISTA` (AD-475).

**Pantalla**: P13.

**Acceptance Scenarios** (`r18_desde_p13.feature`): con su R-17 y su R-18 declarados, P13 conserva el fin y suma un solo «Ver el R-18 del curso 999002» que abre P12 de ese curso; ese estado no lleva marca «Ahora» ni Primary button, no dice «No le falta nada» ni «Todo listo» y el conteo del menú no sube; con su R-17 pendiente y el R-18 en el paso 1, la tarjeta «Ahora» es la del R-17 y el botón del R-18 va debajo, fuera de la tarjeta; un R-18 que ya está en la tarjeta, en «Después le toca» o en la espera no repite botón; con dos cursos sin control, el segundo dice «Ver también el R-18 del curso {curso}» y ningún par de botones de P13 empieza con las mismas cuatro palabras; tras declarar el R-18 en P12 y volver, el R-18 deja la tarjeta y aparece su botón, con una sola marca «Ahora» como máximo; un profesor no ve ningún botón que nombre el R-18; a 375x812 la tarjeta «Ahora» sigue a la vista sin desplazar con el bloque presente y la página no se desplaza a lo ancho.

Vitest prueba como unidad, sin escenario Gherkin, cinco casos de `cursosSinControl` y `cargarLaLlegada`. El R-18 que queda cuarto en el orden de FR-280, fuera de los `A_LA_VISTA` primeros, recibe su botón; el paso 1 por bloqueo, sin frase de espera, recibe su botón; el estado vacío recibe el botón de cada curso (rama de defensa, AD-482); un curso que la ruta 29 rechaza con 409 o 403 no recibe botón; y la coordinación de la carrera con la fila de un curso recibe solo el botón de ese curso, porque `coordina_en_periodo_vigente` no trae los demás cursos de la carrera.

Cambio del 2026-12-19 (AD-492 y FR-350). Los dos primeros escenarios rigen sin `r17.descargado` ni `descargado` en la ruta 29. El tercer botón del bloque dice «Ver además el R-18 del curso {curso}».

---

### US-382: Un botón fijo al R-18 en cada tarjeta de curso de «Avance del registro» (Priority: P1, enmienda del 2026-12-18)

Como coordinación del curso o de la carrera, quiero un botón «Ver el R-18 del curso» en la tarjeta de cada curso de P7, para abrir el R-18 en cualquier estado sin descargar antes un .zip ni elegir el curso en el Resumen.

**Why this priority**: P7 es la llegada de la coordinación que no dicta en la entrega 1 (FR-291) y la pantalla de trabajo de la carrera, y hoy «Ver el R-18 del curso» sale en P7 solo bajo el error de un .zip por SO con `SIN_DECLARAR` o `DESACTUALIZADO` (`src/pantallas/Avance.tsx:290-294`). La lente de necesidad la movía a después, porque las cinco cuentas COORDINADOR de Production dictan, y la sostienen las lentes de tamaño y de verificabilidad y el crítico de arquitectura.

**Independent Test**: con la respuesta simulada de la ruta 17 con la 901, la 902 y la 903 de 999001, `coordinacion.curso` abre P7 en 2026-2 y la cabecera de la tarjeta de 999001 trae, en este orden, «Ver el resumen del curso», «Ver el histórico por profesor» y «Ver el R-18 del curso», cada uno con `aria-describedby` hacia el h2 del curso; ninguna petición de la ruta 29 sale antes de pulsar, y al pulsar la dirección termina en `#/r18?asignatura=999001`.

**Base**: ruta 17; la cabecera de la tarjeta con sus dos botones y `aria-describedby={idTitulo}` (`src/pantallas/Avance.tsx:246-259`); el botón bajo el error y su estado `codigosDelR18` (`:290-294` y `:147`), que se retiran; `alVerR18`; y `botonSecundario` (`src/componentes/estilos.ts:13`).

**Pantalla**: P7, y P12 como destino.

**Acceptance Scenarios** (`r18_desde_p7.feature`): en espera, pendiente y declarado cada tarjeta trae exactamente un «Ver el R-18 del curso», después de «Ver el resumen del curso» y «Ver el histórico por profesor», con descripción hacia el h2 del curso; el botón no pide la ruta 29 hasta que se pulsa y abre P12 del curso con el periodo de la cabecera, con clic y con Tab y Enter; un rechazo `SIN_DECLARAR` o `DESACTUALIZADO` del .zip muestra su `detail` y no suma un segundo botón al mismo destino, y un 413 o un .zip con INCLUIDO no quitan ni duplican el de la cabecera; la coordinación de la carrera lo ve en cada tarjeta y P12 se abre en lectura y sin «Ahora»; P7 no muestra ninguna marca «Ahora»; a 375, 1100 y 1920 px la cabecera con tres botones se parte en líneas y la página no se desplaza a lo ancho.

Límite escrito. Con «Mostrar solo las secciones que faltan» marcado, P7 oculta la tarjeta del curso con todas sus secciones listas y, con ella, su botón (Edge Cases).

---

### US-383: El R-18 declarado se descarga arriba en P12 (Priority: P1, enmienda del 2026-12-18)

Como coordinación que vuelve a su R-18 declarado, quiero el botón «Descargar el R-18» antes del análisis por indicador, y que el aviso tras declarar no me mande a «Mis secciones», donde el R-18 no está.

**Why this priority**: P12 es el destino de los botones de US-381 y US-382. Hoy la región de la descarga va al pie, después de `EstadoDelCurso` y de `AnalisisDelCursoPorIndicador` (`src/pantallas/AnalisisDelCurso.tsx:155-187`, y MASTER.md:270 «Va al final de la pantalla»), el mismo dolor que US-333 corrige en P4, y el aviso sin otro pendiente dice «Puede volver a descargarlo desde Mis secciones.» (`AnalisisDelCurso.tsx:178`), aunque P2 no trae el R-18.

**Independent Test**: con la API simulada, `coordinacion.curso` abre P12 de 999001 con el R-18 declarado al día y «Descargar el R-18» va después del conteo y de la línea de lo declarado y antes del análisis por indicador en el orden del documento; tras declarar con un 201 y sin otro pendiente, el aviso dice «Declaró el R-18 del curso 999001. Ya puede descargarlo.» con la descarga y no trae «Puede volver a descargarlo desde Mis secciones.».

**Base**: rutas 22 y 29; `AnalisisDelCurso.tsx` con `EstadoDelCurso` (`:155`), `AnalisisDelCursoPorIndicador` (`:157`), el aviso tras declarar (`:170-180`) y la región de la descarga (`:187`); y `VOLVER_A_DESCARGAR` (`src/servicios/siguiente_paso.ts:39`).

**Pantalla**: P12. P4 no cambia.

**Acceptance Scenarios** (`r18_declarado_en_p12.feature`): con el R-18 declarado al día, «Descargar el R-18» va después del conteo y de la línea de lo declarado y antes del análisis por indicador; en los pasos 1 a 3 no hay botón de descarga, y la región de estado de la descarga existe desde el primer dibujo en el mismo lugar, sin remontarse al llegar la ruta 29; tras declarar con un 201 sin otro pendiente, el aviso trae la descarga y no trae «Puede volver a descargarlo desde Mis secciones.»; tras declarar con otro pendiente, el aviso trae «Ir a Mi siguiente paso» como hoy; a 375x812 y a 1100 px, llegando desde el botón de P13, se mide y se anota la posición de «Descargar el R-18».

### Edge Cases

- Una cuenta con dos secciones del mismo número en cursos distintos, como la 999001/901 y la 999002/901. La línea del documento y el botón suman «del curso 999002» cuando dos secciones de la cuenta comparten número (AD-422).
- Una carga publicada con un PI sin calificados. La regla de lo completo lo marca «Sin dato» y no cuenta como falta escribir, igual que en P4.
- El catálogo de categorías no llega en la ruta 14. P13 decide con causa y acción, como P4 sin catálogo, y la ruta 16 responde 422 si la clasificación es exigida, que P4 ya muestra.
- Una declaración sin clasificación (US-149). Su R-17 sale y P13 no la cuenta como pendiente. P4 sigue pidiendo clasificar y declarar de nuevo (AD-433).
- Una carga con más PI que la plantilla (SUPERA_PLANTILLA, `TOPE_DE_PI = 6`, `abet_carga/r17.py:128`). P13 decide los pasos 2 y 3 con la ruta 14 y, declarada sin cambios, no ofrece descarga y repite el mensaje de P4 (AD-434).
- Un Back anterior sin `r17` en la ruta 4. P13 pide la ruta 14 de cada sección publicada y decide con `declaracion` y `borrador_pendiente`, y el menú no muestra el conteo (FR-278).
- Un Back anterior sin `coordina_en_periodo_vigente`. P13 no muestra pasos del R-18 (FR-279).
- Una coordinación que dicta en un curso que no coordina. En la entrega 1 no ve esa sección, como hoy (J-200).
- Una cuenta cuyo periodo vigente no tiene secciones y la cabecera abre otro periodo (`App.tsx:173-176`). P13 sigue con el vigente (AD-431).
- Enmienda del 2026-12-18. Una cuenta cuya cabecera muestra un periodo distinto del vigente pulsa un botón de FR-346. P13 calcula con el vigente y P12 abre con el periodo de la cabecera (`src/App.tsx:461` y `:717-723`), como el botón de la espera de hoy, así que P12 puede mostrar el R-18 de otro periodo. Queda como límite escrito hasta después de la spec 027, que cambia `src/App.tsx` (AD-481).
- Enmienda del 2026-12-18. Con «Mostrar solo las secciones que faltan» marcado, P7 oculta la tarjeta del curso con todas sus secciones listas (`src/pantallas/Avance.tsx:198`) y, con ella, el botón de FR-347, justo cuando el R-18 de ese curso puede estar pendiente. La casilla nace sin marcar y vive en el estado de la pantalla, y mostrar la cabecera según el estado del R-18 pediría la ruta 29 por curso en P7, así que queda como límite escrito.
- Enmienda del 2026-12-18. Una cuenta que coordina tres cursos o más sin control en pantalla. El segundo y el tercer botón empezarían con «Ver también el R-18», contra FR-284, igual que `descargaConTambien` con tres descargas (`src/servicios/siguiente_paso.ts:215`). La lectura de la base principal del 2026-12-18 no da ninguna cuenta con dos cursos en 2026-2, así que la enmienda prueba uno y dos cursos y deja el tercero como límite escrito, que excepciona la regla de las cuatro palabras de FR-284 hasta que una decisión lo resuelva. Cambio del 2026-12-19 (FR-350). El tercer botón dice «Ver además el R-18 del curso {curso}», así que la excepción pasa a valer solo desde el cuarto curso.

- Enmienda del 2026-12-19. Una carga con cuatro SO o más. El cuarto enlace repite «Descargar además el R-17», contra la regla de las cuatro palabras de FR-284, y queda como límite escrito. Lo mismo vale para un cuarto botón de FR-346.
- Enmienda del 2026-12-19. El .zip de la ruta 19 no anota descargas, porque sigue de solo lectura, así que una sección descargada solo dentro del .zip sigue con «Declarado. Falta descargarlo.». Queda como límite escrito.
- Enmienda del 2026-12-19. Una descarga de un solo SO cierra el paso 4 de una carga con varios SO (J-205). El crítico de la enmienda la marca DUDOSA y propone exigir todos los SO medidos, y la decisión sigue en J-205.
- Enmienda del 2026-12-19. Descargar dos veces el mismo documento suma dos filas. La tabla es de solo INSERT, y `descargado` solo pregunta si hay alguna fila de la cuenta con la declaración vigente.
- Enmienda del 2026-12-19. Un Back que escribe en `abet.descarga` sobre una base sin V1_24 responde 500 a toda descarga del R-17 y del R-18. El orden de FR-307 lo evita, sin una guardia con `to_regclass` que escondería la falta de la tabla (AD-493).
- Enmienda del 2026-12-19. Un curso de la carrera con todos sus R-17 listos y el R-18 en el paso 2 o 3, o con bloqueo, no aparece en «La carrera» ni en la tarjeta de la carrera, y queda como límite escrito (AD-489).

## Requirements *(mandatory)*

### Functional Requirements

Entrega 1, Back.

- **FR-273** La ruta 4 suma `r17` en cada sección con `puede_subir` verdadero, con la forma y el valor del campo `r17` de la ruta 17 (`listo`, `motivo` y `provisional`), calculado con `avance.disponibilidades()` y `avance.cargas_provisionales()` sobre esas secciones, y `null` en las demás. La ruta lee en una transacción `REPEATABLE READ, READ ONLY`, como la 17.
- **FR-274** La ruta 4 suma `cambios_sin_declarar` en cada sección con `puede_subir` verdadero, con la regla de `borrador_pendiente` de la ruta 14 (`app/rutas/mejora.py:430`), que es verdadero cuando su carga PUBLICADA tiene una cabecera de borrador sin declaración o con una versión mayor que la de su declaración vigente. Sin carga PUBLICADA vale falso, y en las secciones donde la cuenta no sube vale `null`, para no delatar un borrador que BR-MEJORA-05 oculta. Se calcula en una sola consulta para todas las secciones.
- **FR-275** La respuesta de la ruta 4 sigue sin cifras, textos del análisis, nombres, correos ni códigos de estudiante, y las pruebas de claves cerradas de la ruta suman las dos claves.
- **FR-276** POST y GET `/api/sesion` y la ruta 27 `POST /api/activacion`, que también lleva a P13 (FR-291), suman `coordina_en_periodo_vigente`, la lista ordenada y sin repetidos de los códigos de asignatura en los que la cuenta cumple la condición de `_ESCRIBE_EL_CURSO` con el periodo vigente, en una consulta. Una cuenta PROFESOR, o COORDINADOR sin filas de asignatura en ese periodo, recibe una lista vacía.

Entrega 1, Front.

- **FR-277** P13 trabaja siempre con el periodo vigente de la ruta 18, y pide la ruta 4 con ese periodo aunque la cabecera muestre otro.
- **FR-278** P13 arma los pasos del R-17 de cada sección de la ruta 4 con `puede_subir` verdadero, o de toda sección si la ruta no trae el campo y la cuenta es PROFESOR. Una sección sin plan no tiene pasos. Sin carga publicada, paso 1, que es «Corregir» si la última carga de la ruta 8 se rechazó. Con carga publicada y `r17.motivo` DECLARACION_PENDIENTE o SUPERA_PLANTILLA, o con `cambios_sin_declarar` verdadero, P13 pide las rutas 13 y 14 de esa carga en paralelo, y es paso 2 si algún PI con calificados no está completo según el módulo de lo completo de P4, y paso 3 si no. Con `r17.listo` verdadero y sin cambios, paso 4 sin marca. Sin el campo `r17`, P13 pide la ruta 14 de cada sección publicada y usa `declaracion` y `borrador_pendiente`.
- **FR-279** P13 arma los pasos del R-18 de cada curso de `coordina_en_periodo_vigente` con su ruta 29 del periodo vigente. Con `listo` falso, paso 1 «Reunir los R-17», que nunca es un pendiente propio. Con `listo` verdadero, paso 2 si algún PI del borrador no está completo, y paso 3 si está completo sin declarar, con cambios sin declarar (`conCambiosSinDeclarar`) o con `desactualizada` verdadera. Con la declaración vigente y sin cambios, paso 4 sin marca. Un 409 o un 403 deja el curso fuera, sin mensaje.
- **FR-280** El orden de los pendientes es el de la V7 con su enmienda del 16-12. Primero las secciones con cambios sin declarar, después las demás secciones con un pendiente en el orden de la ruta 4, después los R-18 con cambios sin declarar o desactualizados y después los demás R-18 en paso 2 o 3, en el orden de `coordina_en_periodo_vigente`.
- **FR-281** La tarjeta «Ahora» lleva, en este orden, el sombrero, la marca «Ahora», la línea del documento, el título de la tarea, la razón y un solo botón principal con verbo y destino, que empieza con «Ir a».
- **FR-282** Los títulos, razones y botones de P13 son los de la tabla «Textos de P13» de `plan.md`, cotejados con la V7 y con `specs/020-textos-sin-ia/textos.md`, sin dos puntos, sin fechas ni plazos, sin nombres de personas y de usted. Enmienda del 2026-12-23 (spec 028, aprobada el 2026-12-24). P13 admite dos textos con fecha, la fecha límite del registro y el recordatorio de la coordinación, solo en los pasos 1 a 3 de un R-17 y debajo del botón de su documento. Los títulos, las razones y los botones siguen sin fechas ni plazos, y ningún texto lleva nombres de personas. Segunda enmienda del 2026-12-24 (entrega 2 de la spec 028, T981). P13 admite al final la tarjeta «Mensajes nuevos», que nombra a la contraparte. Solo la coordinación del curso lee ahí el nombre de un docente, y ningún docente lee el de la coordinación. Sus líneas son enlaces y no botones, así que FR-284 no cambia, y la tarjeta no lleva fechas.
- **FR-283** El botón de la tarjeta lleva a P3 de la sección en el paso 1 (`#/secciones/{id}/subir`), a P4 de su carga vigente en los pasos 2 y 3 con el fragmento `#/cargas/{id}?paso=2` o `?paso=3`, que deja a la vista y con el foco el panel del primer PI que falta o «Guardar declaración», y a P12 del curso en los pasos del R-18.
- **FR-284** «Después le toca» aparece solo con dos pendientes o más y trae como mucho dos ítems, los que siguen al primero en el orden de FR-280, con su sombrero, su línea del documento y un botón secundario con verbo y destino. Ningún ítem lleva la marca «Ahora», y ningún botón visible de P13 empieza con las mismas cuatro palabras que otro. Cuando dos botones tienen el mismo verbo, el que sigue suma «también» después del verbo, como la V7 (`v7_siguiente_paso.html:1066-1080`), con «Ir a subir también el export de la sección 903» o «Descargar también el R-17 de la sección 903». Cambio del 2026-12-18 (FR-346). La regla de «también» vale para los botones al R-18 del bloque de FR-346, así que con dos cursos el segundo dice «Ver también el R-18 del curso {curso}». Con tres cursos sin control o más, el segundo y el tercer botón empiezan con las mismas cuatro palabras, y ese caso queda como excepción a la regla de las cuatro palabras, con el límite escrito de Edge Cases. Cambio del 2026-12-19 (FR-350). El tercer control del mismo verbo suma «además», y la excepción de la línea anterior pasa a valer solo desde el cuarto control.
- **FR-285** Sin pendientes y con un R-18 en paso 1, o con secciones sin plan, P13 muestra el estado de espera, «Por ahora no le toca nada.» y una oración por documento con lo que falta y a quién le toca, con los textos de `plan.md` según la etapa de la ruta 17 o el plan, y el botón secundario «Ir a {curso} para ver qué falta», que abre P12 del curso, como la V7 (`v7_siguiente_paso.html:1166`). Sin marca «Ahora» ni botón principal.
- **FR-286** Sin pendientes ni espera, P13 muestra el estado de fin, «Ya declaró el R-17 de sus {n} secciones. Puede descargarlos aquí o en Mis secciones.» o, con una sección, «Ya declaró el R-17 de su sección. Puede descargarlo aquí o en Mis secciones.», con un `EnlaceR17` por sección, o por SO cuando la carga mide dos SO o más. Una sección con SUPERA_PLANTILLA no lleva enlace y repite el mensaje de P4.
- **FR-287** Al pie de P13 va el enlace «Ver todas mis secciones», que abre P2.
- **FR-288** El menú suma «Mi siguiente paso» primera para PROFESOR y para COORDINADOR con `dicta_en_periodo_vigente` verdadero, con `aria-current="page"` en P13. Las demás entradas, sus rótulos y su orden no cambian para ningún perfil. Cambio del 2026-12-19 (FR-353). Desde la entrega 2, el menú suma la entrada para toda cuenta COORDINADOR.
- **FR-289** El conteo es el número de documentos con un paso 1, 2 o 3 pendiente, sin los pasos 4 ni la espera. Se dibuja dentro del botón como un número con `aria-hidden`, de ancho fijo y con cifras tabulares, y el nombre accesible del botón, en texto `sr-only`, es «Mi siguiente paso, 1 pendiente» o «Mi siguiente paso, {n} pendientes». Con 0 no hay número y el nombre es «Mi siguiente paso». No es una región viva. Cambio del 2026-12-19 (AD-488). Con `descargado`, el paso 4 propio de un documento declarado y sin descargar es un pendiente y suma, y la descarga lo baja. Una sección SUPERA_PLANTILLA declarada sin cambios y los R-18 de la carrera no suman.
- **FR-290** El conteo sale de la ruta 4 del periodo vigente de la memoria de la precarga y de la ruta 29 de cada curso de `coordina_en_periodo_vigente`, sin las rutas 13 y 14, porque el paso 2 o 3 no lo cambia. Se vuelve a calcular cuando sube la época de los datos. El primer guardado del borrador que deja una carga o un curso con cambios sin declarar olvida la ruta 4 de la memoria y vuelve a pedir la 29 del curso, sin subir la época. Cambio del 2026-12-19. Una descarga entregada por las rutas 7 o 22 olvida la ruta 4 de la memoria y vuelve a pedir la 29 del curso, sin subir la época, para que «Hecho» y el conteo cambien sin recargar.
- **FR-291** La llegada de PROFESOR y de COORDINADOR con `dicta_en_periodo_vigente` verdadero es P13 (`#/siguiente`), al ingresar, al activar la cuenta y ante un fragmento desconocido. COORDINADOR sin ese campo verdadero sigue llegando a P7 en la entrega 1. `recursosDeLlegada` precarga la ruta 4 y la 8 para P13 (enmienda de J-46). Cambio del 2026-12-19 (FR-353). Desde la entrega 2, toda cuenta COORDINADOR llega a P13.
- **FR-292** P13 sin secciones ni cursos con pasos dice «No tiene secciones asignadas en el periodo {periodo}.» con el enlace del pie. Un error de red o un 500 de cualquiera de sus rutas muestra el `Mensaje` de error de siempre con su reintento, sin datos viejos de otra sesión (spec 019); un 409 o un 403 de la ruta 29 no es un error. Cambio del 2026-12-19 (FR-352). Una cuenta COORDINADOR sin secciones propias no lee esta frase, sino el fin de FR-352 o «Por ahora no le toca nada.».
- **FR-293** P2 dibuja el Camino de 4 pasos («Subir el export», «Escribir el análisis», «Declarar el R-17» y «Descargar el R-17») en cada sección con plan y `puede_subir` verdadero, o de toda sección con plan del PROFESOR si la ruta no trae el campo, con las marcas «Hecho», «Ahora», «Corregir» y «Pendiente». La marca «Ahora» va solo en la sección del primer pendiente de la cuenta, y las demás secciones con un paso por hacer marcan ese paso «Pendiente». Un R-17 declarado sin cambios marca los pasos 1 a 3 «Hecho» y su paso 4 dice «Puede descargarlo» sin marca de color. El lector oye «Paso {i} de 4, {marca}. {nombre}».
- **FR-294** P3 y P4 de la carga vigente muestran bajo el título la línea «R-17 de la sección {n} · Paso {i} de 4, {nombre en minúscula}» y el Camino de 4 pasos. P4 de una carga REEMPLAZADA, RECHAZADA o EN_CURSO no los muestra.
- **FR-295** Sobre «Guardar declaración» de P4 va «Al declarar, el R-17 queda listo para descargar. Si después cambia un texto, declare de nuevo.», y sobre el de P12 «Al declarar, el R-18 queda listo para descargar. Si después cambia un texto, declare de nuevo.», cada uno enlazado al botón con `aria-describedby`.
- **FR-296** Tras un 201 de la ruta 16, P4 muestra junto a «Guardar declaración» el aviso «Declaró el R-17 de la sección {n}. Ya puede descargarlo.» con la descarga del R-17 a su lado, un `EnlaceR17` o uno por SO, y, si la cuenta tiene otro pendiente, el botón secundario «Ir a Mi siguiente paso»; sin otro pendiente, el aviso suma «Puede volver a descargarlo desde Mis secciones.». Tras un 201 de la ruta 31, P12 hace lo mismo con «Declaró el R-18 del curso {curso}. Ya puede descargarlo.». El aviso usa `Mensaje` con `role="status"` y no mueve el foco. Cambio del 2026-12-18 (FR-349). En P12, el aviso sin otro pendiente ya no suma «Puede volver a descargarlo desde Mis secciones.», porque P2 no trae el R-18. P4 no cambia.
- **FR-297** P12 muestra bajo el título la línea «R-18 del curso {curso} · Paso {i} de 4, {nombre}» con el Camino de 4 pasos del R-18 («Reunir los R-17», «Escribir el análisis del curso», «Declarar el R-18» y «Descargar el R-18»), con la marca «Ahora» solo para la coordinación del curso y solo si el paso es suyo. La coordinación de la carrera ve los pasos sin marca «Ahora».
- **FR-298** `scripts/api_local.sh` suma el modo `--humo-025`, que aplica `db/datos/humo_022_inventado.sql` y después `db/datos/humo_025_inventado.sql` (nuevo), con la fila de `coordinacion.curso` en `acceso.docente_seccion` de una sección y las cuentas de los cinco perfiles de la medición, todo inventado.
- **FR-299** Los textos nuevos de P13, del menú, de P2, P3, P4 y P12 entran a `specs/020-textos-sin-ia/textos.md` y pasan `tests/test_frases_retiradas.py`.
- **FR-300** El PR del Front con el contrato y el MASTER.md entra antes que el del Back, y el código del Front después del Back (memoria `back-antes-que-front-rompe-develop`).
- **FR-301** Las pruebas que fijan la llegada y el menú de hoy cambian a propósito y su cambio se nombra en el PR: `tests/App.test.tsx:269-295`, `tests/spec014/identidad_visual.test.tsx:410-430`, `tests/spec008/avance_del_curso.test.tsx:33-52`, `tests/spec009/resumen_del_curso.test.tsx:31-44`, `tests/spec019/arranque_y_llegada.test.tsx`, `tests/spec019/precarga_del_menu.test.tsx:50-92`, `tests/spec018/activar_y_entrar.test.tsx:132-133` y `ingresar` de `e2e/comun.ts:55-58`, que pasa a esperar la llegada de la cuenta. Cambio del 2026-12-19 (FR-353 y AD-491). En la entrega 2, la llegada de toda cuenta COORDINADOR cambia además las pruebas que abrían P7 al ingresar o pedían la 4 y la 8 después de la ruta 17, en `tests/App.test.tsx`, `tests/ancho_estable.test.tsx`, `tests/pantallas/Avance.test.tsx`, `tests/spec008/`, `tests/spec009/resumen_del_curso.test.tsx`, `tests/spec018/`, `tests/spec019/`, `tests/spec021/columna_centrada.test.tsx`, `tests/spec022/` y `tests/spec025/r18_desde_p7.test.tsx`, que ahora llegan a P13 y abren P7 desde el menú. Los escenarios de las specs 008, 018 y 019 que decían la llegada a P7 cambian con fecha, y dos cambian de título, «P7 lleva el título del curso y se abre desde el menú de su coordinación» y «La coordinación precarga P2, P5 y P6 tras su llegada a P13».

Entrega 2.

- **FR-302** V1_22 crea la tabla de descargas (propuesta, `abet.descarga`) con su identificador, `usuario_id`, el documento (R17 o R18), la declaración descargada, el SO cuando la descarga es por SO y `descargada_en`, sin datos de estudiantes ni el archivo. El rol de la aplicación solo tiene INSERT y SELECT, y la consulta de control nueva comprueba que ninguna fila apunta a una declaración de otro documento. Cambio del 2026-12-19 (AD-485). La tabla nace en V1_24, `db/migration/V1_24__registro_de_descargas.sql`, porque V1_23 ya existe y Flyway corre con `outOfOrder = false`. Lleva `declaracion_r17_id` y `declaracion_r18_id`, cada una con su clave foránea, y un CHECK que exige la declaración de su documento y ninguna del otro. `abet_app` tiene SELECT e INSERT por columnas, y la consulta de control es Q28 (BR-R17-19).
- **FR-303** Las rutas 7 y 22 escriben la fila de la descarga en la misma transacción en que arman el archivo, antes de responder 200. Si el INSERT falla, la ruta responde 500 sin archivo. La ruta 19 (.zip) no escribe filas. Cambio del 2026-12-19 (AD-493). Las dos rutas leen y escriben en una transacción REPEATABLE READ de lectura y escritura, la declaración anotada sale de la misma instantánea que el libro y la ruta 22 conserva su línea `evento=descarga_r18`.
- **FR-304** `r17` de las rutas 4 y 17 suma `descargado`, verdadero solo si la cuenta de la sesión tiene una fila del R-17 con la declaración vigente de esa carga, con o sin SO, y la ruta 29 suma `descargado` del R-18 con la misma regla para la declaración vigente del análisis del curso. Cambio del 2026-12-19 (FR-351). `r17` suma también `declarada`.
- **FR-305** Con `descargado`, el paso 4 de un documento declarado y no descargado es un pendiente que va después de todos los pasos 1 a 3, dice «Declarado. Falta descargarlo.» y su botón descarga en ese clic, o trae un enlace por SO. Tras la descarga, la sección o el curso dice «Hecho» y el conteo baja. Cambio del 2026-12-19 (FR-350). El botón que descarga en ese clic es el de la tarjeta. Un paso 4 de «Después le toca» lleva «Ir a descargar…» y abre P4 o P12 con la descarga a la vista.
- **FR-306** La coordinación del curso que no dicta llega a P13 con sus R-18, la coordinación de la carrera llega a P13 con los R-18 listos para descargar de los cursos de su carrera que no coordina y la sección «La carrera», y el Director suma sus tres papeles en ese orden (secciones, curso y carrera). Cambio del 2026-12-19 (FR-353). La regla de «La carrera» y el orden de los bloques los fija FR-353.
- **FR-307** `migrar_022.sh` de `herramientas_neon/`, nuevo, corre V1_22 en Neon develop y después en la principal, desde el Windows de Jefferson, con respaldo previo y la consulta de control en 0 filas. Cambio del 2026-12-19 (AD-493). El guion es `herramientas_neon/migrar_024.sh` y corre V1_24 en la rama develop de Neon antes de fusionar en `develop` el Back que escribe en la tabla. La principal espera a T941 de la spec 027 y a T750, y el Back 0.23.0 no sale a Production antes de V1_24 en la principal, porque FR-303 responde 500 sin la tabla.

Enmienda del 2026-12-18, Front.

- **FR-346** P13 suma, debajo del estado (la tarjeta con «Después le toca», la espera, el fin o el vacío) y encima de «Ver todas mis secciones», un Secondary button `botonSecundarioLegible` por cada curso de `coordina_en_periodo_vigente` cuya ruta 29 respondió 200 y que no tiene control en pantalla, es decir, que no está entre los `A_LA_VISTA` (3) primeros pendientes ni tiene el botón de la espera. El botón dice «Ver el R-18 del curso {curso}», o «Ver también el R-18 del curso {curso}» desde el segundo botón al R-18 que sale en pantalla (FR-284), y llama a `alVerR18(curso)`. Un curso que ya tiene control en pantalla no cuenta, así que el primer botón del bloque nunca lleva «también». Con tres cursos sin control o más rige el límite escrito de Edge Cases. Va sin sombrero, sin marca «Ahora», sin título ni texto de estado y no suma al conteo del menú. Sale solo con la llegada cargada, ni en la espera de carga ni con error. Cambio del 2026-12-19 (FR-350). El tercer botón del bloque dice «Ver además el R-18 del curso {curso}», así que el límite escrito vale solo desde el cuarto curso.
- **FR-347** P7 suma «Ver el R-18 del curso» como tercer botón del grupo de la cabecera de cada tarjeta de curso, después de «Ver el resumen del curso» y «Ver el histórico por profesor», con la clase `botonSecundario` de sus dos vecinos y `aria-describedby` hacia el h2 del curso, en todos los estados del curso y sin pedir la ruta 29. La pantalla y su botón no piden la ruta 29; el conteo del menú de una cuenta que dicta y coordina la sigue pidiendo por FR-290, fuera de P7, y no cambia. P7 retira el botón «Ver el R-18 del curso» bajo el error del .zip por SO y el estado `codigosDelR18`, y el `detail` del rechazo sigue en su lugar sin reescribirse (AD-476).
- **FR-348** En P12, la región de la descarga del R-18 va después de `EstadoDelCurso` y antes de `AnalisisDelCursoPorIndicador`, en el mismo lugar del árbol desde el primer dibujo, y el botón «Descargar el R-18» sale solo con el R-18 declarado al día. Tras declarar, la descarga sigue dentro del aviso (FR-296).
- **FR-349** En P12, el aviso tras declarar el R-18 sin otro pendiente dice «Declaró el R-18 del curso {curso}. Ya puede descargarlo.» con la descarga y no trae «Puede volver a descargarlo desde Mis secciones.». Con otro pendiente trae «Ir a Mi siguiente paso», como hoy. P4 no cambia.

Enmienda del 2026-12-19, entrega 2.

- **FR-350** En P13, cuando dos o más controles visibles empiezan con el mismo verbo, contando «Ir a» con su infinitivo, el segundo suma «también» después del verbo y el tercero «además», en el orden del documento en pantalla, como «Ir a subir además el export de la sección 903», «Descargar además el R-17 del SO 3» o «Ver además el R-18 del curso {curso}». Un paso 4 de «Después le toca» lleva «Ir a descargar el R-17 de la sección {n}», que abre P4 de su carga con `#/cargas/{id}?paso=4` y deja la descarga a la vista y con el foco, o «Ir a descargar el R-18 del curso {curso}», que abre P12, donde la descarga ya va arriba (FR-348). Con dos SO o más, todos los enlaces por SO de la tarjeta son Secondary button. Un cuarto control del mismo verbo queda como límite escrito.
- **FR-351** El campo `r17` de las rutas 4 y 17 suma `declarada`, verdadero si la carga PUBLICADA tiene al menos una declaración en `abet.mejora_declaracion` y falso sin carga PUBLICADA (BR-R17-19). P13, P2 y el menú tratan una carga con `r17.motivo` SUPERA_PLANTILLA, `declarada` verdadero y `cambios_sin_declarar` falso como un paso 4 sin descarga, que no es un pendiente, no suma al conteo y repite el mensaje de P4. Sin `declarada`, como con un Back anterior, siguen con la regla de AD-434. Cambio del 2026-12-20 (hallazgo 3 de la revisión de T745). En P2, el paso 4 de esa sección dice «No disponible» con el punto hueco y sin etiqueta de color, y la línea de lo que falta del profesor, o un párrafo en el mismo lugar para la coordinación que dicta la sección, repite el mensaje de P4 (R25-060). La regla vale también con un Back sin `declarada`, cuando las rutas 13 y 14 dicen que la carga está declarada sin cambios (AD-434). P4 no sabe que la carga supera la plantilla hasta que la ruta 7 responde 422, así que su Camino sigue con «Puede descargarlo» y su `EnlaceR17` muestra el mensaje tras el clic (`src/componentes/EnlaceR17.tsx:83` del Front), que queda como límite escrito.
- **FR-352** El fin de la entrega 2 sale cuando no queda ningún pendiente ni espera. Con R-17 propios dice «Ya declaró y descargó sus {n} R-17. No le falta nada.», o «Ya declaró y descargó su R-17. No le falta nada.» con uno, donde {n} cuenta los R-17 que se pueden descargar. Una sección SUPERA_PLANTILLA declarada no entra en {n} y repite el mensaje de P4, y con solo secciones de ese tipo el fin dice la primera oración del fin de la entrega 1, «Ya declaró el R-17 de su sección.» o «Ya declaró el R-17 de sus {n} secciones.», con el mensaje de P4. Sin R-17 propios y con sus R-18 declarados y descargados dice «Ya declaró y descargó el R-18 de su curso. No le falta nada.» o «Ya declaró y descargó el R-18 de sus {n} cursos. No le falta nada.». El fin no trae controles de descarga, y los botones de FR-346 siguen debajo. Una cuenta COORDINADOR sin documentos propios ni cursos en «La carrera» dice «Por ahora no le toca nada.» en lugar de la frase de FR-292.
- **FR-353** P13 es la llegada de toda cuenta COORDINADOR (J-201 de la entrega 2), con `pantallaInicial`, `recursosDeLlegada` y `recursosDelMenu`, y el menú suma «Mi siguiente paso» para toda cuenta COORDINADOR, con «Avance del registro» en su lugar. Con la carrera, P13 pide la ruta 17 del periodo vigente y arma «La carrera» con los cursos que tienen un R-17 que falta, con el texto de R25-052, y pide la ruta 29 solo de los cursos con todos sus R-17 listos que la cuenta no coordina, para la tarjeta de US-340. Un curso con todos sus R-17 listos en el paso 2 o 3 del R-18, o con bloqueo, no aparece en «La carrera». Los bloques van en este orden, el estado (la tarjeta con «Después le toca», la espera, el fin o el vacío), los botones de FR-346, «La carrera» y el pie.

### Key Entities

Entrega 1, ninguna nueva. La spec lee `abet.carga`, `abet.mejora_borrador`, `abet.mejora_declaracion`, `abet.v_r17_por_pi`, `acceso.coordinacion_alcance` y el análisis del curso con los permisos de hoy. Entrega 2, la tabla de descargas de FR-302. Cambio del 2026-12-19. La tabla de descargas es `abet.descarga` de V1_24 (FR-302 y AD-485).

## Success Criteria *(mandatory)*

- **SC-156** Los escenarios de los `.feature` de la entrega 1 tienen su prueba en pytest-bdd, en Vitest o en Playwright, y pasan.
- **SC-157** La suite del Back, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida de sus corridas de `develop` más las pruebas nuevas.
- **SC-158** En el clúster desechable de `scripts/api_local.sh --humo-025`, el humo con Playwright recorre P13 con el profesor y con la coordinación que dicta a 375x812 y a 1100 px, y comprueba una sola marca «Ahora» y un solo botón principal por pantalla, ningún texto con fecha, el botón principal visible sin desplazar a 375x812, el conteo del menú antes y después de declarar, ningún texto de lo que se lee para actuar en P13 bajo 16 px y el alto de la cabecera del Director a 375 px. Enmienda del 2026-12-23 (spec 028, aprobada el 2026-12-24). El humo comprueba que P13 no trae ninguna fecha fuera de esos dos textos, y que sin fecha límite ni recordatorio no trae ninguna. Todo lo demás de SC-158 sigue igual, también con los dos textos a la vista. Segunda enmienda del 2026-12-24 (entrega 2 de la spec 028, T981). P13 admite al final la tarjeta «Mensajes nuevos», que nombra a la contraparte. Solo la coordinación del curso lee ahí el nombre de un docente, y ningún docente lee el de la coordinación. Sus líneas son enlaces y no botones, así que FR-284 no cambia, y la tarjeta no lleva fechas.
- **SC-159** La medición de los cinco perfiles de la maqueta (`profesor`, `prof_coord`, `coord_curso`, `coord_carrera` y `dir_doble`) en el mismo clúster deja en `notas_spec025/medicion/` las capturas y la tabla de lo que ve cada perfil, sin datos reales.
- **SC-160** Después de publicar, la versión nueva responde en Production, comprobada sin claves con `herramientas_neon/comprobar_produccion_sin_claves.sh`, y el bundle del Front en Production trae P13.
- **SC-161** Ninguna respuesta, captura ni línea del registro de esta spec trae un dato de personas que la ruta no entregue ya a esa cuenta, y ningún dato real entra al repositorio.
- **SC-175** Enmienda del 2026-12-18. En el clúster desechable de `scripts/api_local.sh --humo-025`, con los cinco perfiles de SC-159 y la cuenta que dicta con todo declarado, una tabla dice cuántos botones al R-18 ve cada perfil en P13 y en P7, al llegar y tras declarar en P12 y volver, con como máximo una marca «Ahora» y un Primary button por pantalla.
- **SC-176** Enmienda del 2026-12-18. Llegando desde P13 con el R-18 declarado, «Descargar el R-18» queda antes del análisis por indicador, con su posición medida a 375x812 y a 1100 px y anotada junto a las capturas.
- **SC-177** Enmienda del 2026-12-19. En el clúster desechable de `scripts/api_local.sh --humo-025`, el humo de la entrega 2 recorre la descarga del paso 4 del profesor, la llegada de la coordinación del curso que no dicta, la de la carrera y la del Director, a 375x812 y a 1100 px, y comprueba como máximo una marca «Ahora» y un Primary button por pantalla, ningún par de controles con las mismas cuatro palabras, el conteo del menú antes y después de descargar y una fila nueva de `abet.descarga` por descarga entregada.

## Decisiones abiertas

De la carrera (D). Mientras no se decidan, el sistema aplica el valor provisional.

| ID | Decisión | Valor provisional | Quién decide |
| --- | --- | --- | --- |
| D-122 | Qué ve en la entrega 2 un R-17 o un R-18 declarado antes del registro de descargas | «Declarado. Falta descargarlo.», porque el sistema no sabe si se descargó. Cerrada el 2026-12-20 con este mismo texto, porque Jefferson delega la decisión («decide tú, usa el texto que recomiendas y sigue con el trabajo») (Session 2026-12-20) | Claudia León, delegada por Jefferson el 2026-12-20 |

De Jefferson (J).

| ID | Decisión | Valor provisional |
| --- | --- | --- |
| J-200 | La coordinación que dicta una sección fuera de su alcance (enmienda de BR-ACCESO-17 y 18) | Sigue sin verla ni trabajarla, sin cambios en BR-ACCESO-17 y 18, hasta que la consulta de Production de `notas_spec025/contexto.md` dé más de 0 filas. Al 2026-12-17 da 0, y el cambio abre las rutas 4, 12, 17, 19, 22, 28 y 29 y quita la defensa de AD-171. El encargo pedía la enmienda en la entrega 1, y esta spec la deja para después como camino más corto |
| J-201 | La llegada por cuenta (enmienda de J-46 de la spec 007) | P13 para PROFESOR y para COORDINADOR que dicta en el periodo vigente; P7 para COORDINADOR que no dicta en la entrega 1, y P13 para todos en la entrega 2 |
| J-202 | Un R-17 declarado en la entrega 1 | Paso 4 sin marca, con «Puede descargarlo», sin contar como pendiente, y descarga en el estado de fin, que nunca dice «No le falta nada» |
| J-203 | La prueba con 2 o 3 profesores reales en Preview antes de publicar la entrega 1 | La coordina Jefferson y no detiene la publicación mientras él no diga lo contrario |
| J-204 | Textos nuevos | Los de la tabla «Textos de P13» de `plan.md` y de FR-285, FR-286, FR-289 y FR-292 a FR-297, con el registro de la spec 020 |
| J-205 | Qué descarga cierra el paso 4 de un R-17 con dos SO o más (entrega 2) | Cualquier descarga del R-17 de la declaración vigente, con o sin SO |
| J-206 | El conteo de la espera de un curso de una sola sección (R25-028) | Cerrada por Jefferson el 2026-12-17 a las 07:33 («Aplica»). «sección» en singular cuando el total es 1, «0 de 1 sección con R-17 listo.», con la misma regla de `conteoR17()` de P7 y P12 |
| J-207 | La razón del paso 2 del R-18 de un curso de una sola sección (R25-022) | Cerrada por Jefferson el 2026-12-17 («Confirmo»). «La sección {n} tiene su R-17 listo. Ya puede escribir el análisis del curso.», porque «Las {t} secciones» con {t} en 1 diría «Las 1 secciones» |
| J-208 | P3 en un celular de 375x812 al llegar desde la tarjeta «Ahora» (2026-12-17) | Cerrada por Jefferson el 2026-12-17 («Confirmo»). Manda US-60 de la spec 007 y P3 no cambia. La lista «Antes de subir» va antes del control del archivo (`antes_de_subir.feature` de la 007) y mide unos 554 px, así que el control queda cerca de y=1290 px y no se ve sin desplazar, como pedían el escenario «El botón de la tarjeta abre la pantalla con la acción a la vista en el celular» y US-331. El humo anota la posición y exige a la vista la línea del paso |
| J-214 | Textos nuevos de la enmienda del 2026-12-18 | R25-054 «Ver el R-18 del curso {curso}» y R25-055 «Ver también el R-18 del curso {curso}» en P13. R24-017 pasa a «Retirado el 2026-12-18», y el botón fijo de P7 reutiliza la etiqueta «Ver el R-18 del curso» que ya existe en P8 (`src/pantallas/ResumenCurso.tsx:66`) |
| J-215 | El botón «Ver el R-18 del curso» bajo el error del .zip por SO (FR-269 de la spec 024) | Se retira, y la salida del error es el botón de la cabecera de la misma tarjeta (AD-476). El crítico de arquitectura la marca DUDOSA, porque el MASTER.md registra ese botón como *Error Recovery* desde el 2026-12-15, así que vale con la autorización global de Jefferson y el informe del PR la nombra |
| J-216 | La pregunta 2 de Jefferson, si el R-18 espera los R-17 de todos los cursos o solo los de ese curso | Solo los de las secciones de ese curso en ese periodo (`abet_carga/analisis_curso.py:234`). P12 la responde con «Faltan R-17 del curso en el periodo (completos {listos} de {total}).» (`app/rutas/analisis_curso.py:68`) y con el paso «Reunir los R-17», sin frase nueva en P13. El crítico anota que el texto dice «del curso» y no «solo de este curso», y si Jefferson quiere esa palabra explícita es un texto sin molde que vuelve como decisión |
| J-217 | Textos nuevos de la entrega 2 | R25-056 «Ya declaró y descargó sus {n} R-17. No le falta nada.» y su singular, R25-057 «Ya declaró y descargó el R-18 de su curso. No le falta nada.» y su plural, R25-058 «Ir a descargar el R-17 de la sección {n}» e «Ir a descargar el R-18 del curso {curso}», y R25-059, las formas con «además» de FR-350, todos en P13 y con el registro de la spec 020 |

Con la autorización global de Jefferson, la fusión del PR de esta spec fija estos valores provisionales, y el informe del PR los nombra.

## Decisiones del líder

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-414 | P13 es una pantalla nueva en `#/siguiente`, con su fragmento en `RUTAS_FIJAS`, un tercer valor en `pantallaInicial` y su entrada en `recursosDelFragmento`, y sus botones llevan a P3, P4 y P12 | P2 sigue siendo la vista completa que citan los `.feature` de las specs 001, 004 y 007, y P3, P4 y P12 ya tienen las acciones (crítico, DA-01) |
| AD-415 | El paso 2 o 3 lo calcula el Front con un módulo puro en `src/servicios/` que saca de P4 `textosIniciales`, `hayCatalogo` y `estadoDelPi`, y P4 y P13 lo usan | El Back exige las categorías solo con `EXIGIR_CLASIFICACION=1` y el Front siempre que tiene el catálogo (`src/servicios/mejora.ts:94-106`), y la regla de P4 vive hoy en el componente (`AnalisisPorIndicador.tsx:91` y `:212`) (crítico, DA-02) |
| AD-416 | La ruta 4 suma `r17` y `cambios_sin_declarar` solo en las secciones donde la cuenta sube, con `null` en las demás, y lee en `REPEATABLE READ, READ ONLY` | La ruta 17 responde 403 al profesor; para la carrera, calcularlo en todas sus secciones repetiría el costo de la 17 en cada visita a P2, y `cambios_sin_declarar` en una sección ajena delataría un borrador (crítico, DA-03) |
| AD-417 | La ruta 2 suma `coordina_en_periodo_vigente` en POST y en GET | `alcance.asignaturas` junta todos los periodos, la ruta 29 de un curso de otro periodo responde 409 y su `puede_editar` no separa la espera de la solo lectura. POST también lo trae porque, después de ingresar, el Front usa la respuesta del POST y esa respuesta no trae `alcance`. La lente de necesidad refutó C-03 y el crítico lo pidió; el líder sigue al crítico, que trae la evidencia de `app/permisos.py:109-130` |
| AD-418 | En la entrega 1 el paso 4 de un R-17 declarado va sin marca, con «Puede descargarlo», no cuenta y el estado de fin nunca dice «No le falta nada» | Una quinta marca pediría un color nuevo, que el MASTER.md prohíbe, y sin registro de descargas el sistema no sabe si falta descargar (crítico, DA-05) |
| AD-419 | «Guardar declaración» conserva su nombre, el paso se llama «Declarar el R-17» y el botón de la llegada «Ir a declarar el R-17 de la sección {n}» | El botón lo citan las pruebas y los `.feature` de las specs 005, 017 y 022, y el par «declarar» y «Guardar declaración» ya convive en `MSG_SIN_DECLARAR` (`src/servicios/mejora.ts:16`). El MASTER.md anota la excepción a T10 (crítico, DA-06) |
| AD-420 | El menú conserva sus entradas y rótulos y suma «Mi siguiente paso» primera | Los rótulos los citan los `.feature` de las specs 001 y 004 (`src/servicios/rotulos.ts:1-4`), y el plan pide que ningún perfil pierda una entrada |
| AD-421 | El conteo cuenta documentos con un paso 1, 2 o 3, sale de las rutas 4 y 29 y tiene ancho fijo | La memoria de la precarga guarda 4 recursos por periodo (`precarga.ts:28-29`), el guardado del borrador no sube la época (`api.ts:531`, `r18.ts:167`) y un número que cambia el ancho movería el menú (crítico, DA-07 y DA-11) |
| AD-422 | La línea del documento suma el curso solo cuando dos secciones de la cuenta comparten número | En los datos de Ambiental 2026-2 los números de sección se repiten entre cursos, y el brief de la V7 no trae el curso (`brief_v7.md:57-58`) |
| AD-423 | Sin icono en el sombrero ni en la marca | El MASTER.md prohíbe iconos decorativos, y el sombrero ya dice el papel con su texto |
| AD-424 | La razón de la tarjeta va sin el rótulo en negrita «Por qué toca ahora.» de la maqueta | La señal T14 del MASTER.md prohíbe la negrita en la prosa |
| AD-425 | El registro de descargas es una tabla de solo INSERT, escrita en la misma transacción de las rutas 7 y 22, con 500 si falla | «Falta descargarlo» es «la cuenta no tiene una fila con la declaración vigente», declarar otra vez lo apaga sin borrar nada, y servir un archivo sin su fila dejaría un pendiente falso (crítico, DA-10) |
| AD-426 | La medición de la entrega 1 corre en el clúster desechable de `--humo-025` con el Front en Vite y los cinco perfiles; en Preview solo va un humo de lectura sin ingresar | Playwright en Preview subiría y declararía en Neon develop desde el Mac, contra la regla de escribir solo desde el Windows, y los perfiles de Preview tienen contraseñas reales que solo escribe Jefferson (crítico, DA-12) |
| AD-427 | El orden de los pendientes es el de la V7 (`v7_siguiente_paso.html:422-458`) | Es el diseño elegido, con su enmienda del 16-12 |
| AD-428 | El paso 1 del R-18 nunca es un pendiente por sí solo | La sección propia que falta ya cuenta como paso de esa sección, y la de otro profesor no es una orden que la cuenta pueda cumplir |
| AD-429 | Los pasos del R-18 de la coordinación de la carrera no llevan «Ahora» | Solo la coordinación del curso escribe y declara (J-191 de la spec 022) |
| AD-430 | Contrato y MASTER.md del Front, después el Back, después el código del Front | La CI del Back lee el contrato del Front de `develop` |
| AD-431 | P13 usa siempre el periodo vigente | Dice lo que toca en el ciclo en curso, y la ruta 29 exige un periodo explícito (`app/rutas/analisis_curso.py:137`) |
| AD-432 | Un error que no es 409 ni 403 en cualquiera de las rutas de P13 muestra el error con reintento, no una llegada a medias | Una llegada sin un documento diría un siguiente paso falso, y `useDatosRecordados` ya borra todo con un error no pasajero (`useDatosRecordados.ts:57-61`) |
| AD-433 | Una declaración sin clasificación no es un pendiente en P13 | Su R-17 sale (`listo` verdadero), y saberlo pediría la ruta 14 de cada sección declarada en cada llegada |
| AD-434 | SUPERA_PLANTILLA se trata como DECLARACION_PENDIENTE para los pasos 2 y 3 y, declarada, no ofrece descarga | `disponibilidad()` revisa la plantilla antes que la declaración (`abet_carga/r17.py:311-314`), así que el motivo no dice si hay declaración |
| AD-435 | La ruta 8 sigue en la precarga de la llegada | Dice si la última carga se rechazó, que es el paso «Corregir»; la ruta 4 no lo trae y la llegada de la coordinación que dicta ya la pide hoy |
| AD-475 | La regla «un control por destino» de P13 (FR-346) vive en una función pura `cursosSinControl`, con la constante exportada `A_LA_VISTA` = 3 que también usa el corte de la tarjeta y de «Después le toca» (`src/pantallas/MiSiguientePaso.tsx:101`), y se calcula en `cargarLaLlegada` después de la ruta 17 | La regla depende del estado y de la lista de documentos, porque el fin y el vacío no llevan los R-18, y se prueba sin React, como `estadoDeLaLlegada`. Con la constante, el corte y la regla no se separan, y el cálculo después de la ruta 17 parte del estado final de la llegada (crítico, decisiones 7 a 9) |
| AD-476 | Se retiran el botón bajo el error del .zip por SO y el estado `codigosDelR18` (`src/pantallas/Avance.tsx:147` y `:290-294`). La salida del error (*Error Recovery*) es el botón de la cabecera de la misma tarjeta, y la tarjeta no repite un nombre accesible al mismo destino. El `detail` del Back no cambia («Declárelo en la página del R-18», `app/rutas/resumen_curso.py:94`), y `e.r18` de `api.ts` queda sin lector hasta después de la spec 027 | Con dos SO rechazados ya salen hoy dos botones idénticos, y el botón fijo sumaría un tercero al mismo destino. El crítico la marca DUDOSA y pide escribir en el MASTER.md que *Error Recovery* se cumple con el botón de la cabecera (J-215 y T950) |
| AD-477 | El botón de P7 usa `botonSecundario` (14 px), como sus dos vecinos | El MASTER.md deja `text-sm` en las pantallas que la spec 025 no rehízo, y mezclar tamaños en una fila es ruido visual. El crítico la marca DUDOSA, porque esta enmienda sí cambia P7, y propone pasar los tres botones a `botonSecundarioLegible`. Llevar P7 a 16 px sigue en C-22 |
| AD-478 | La descarga del R-18 sube antes del análisis por indicador (FR-348) | Es el mismo dolor que US-333 corrige en P4, y los botones de P13 y de P7 llegan a P12 arriba (crítico de completitud) |
| AD-479 | El aviso del R-18 sin otro pendiente va sin frase de vuelta (FR-349) | P2 no trae el R-18, y la vuelta depende del perfil, P13 para quien dicta y P7 para quien no dicta |
| AD-480 | El bloque nuevo de P13 no lleva título, región ni texto de estado | Cada botón nombra el documento y el curso, y P12 dice el estado con su Camino de 4 pasos. Un texto de estado nuevo en P13 repetiría lo que P12 dice, contra la regla de Jefferson de evitar la redundancia |
| AD-481 | P13 calcula con el periodo vigente (AD-431) y P12 abre con el de la cabecera, como el botón de la espera de hoy | Pasar el periodo a `verR18` toca `src/App.tsx` (`:461`), que la spec 027 cambia, así que queda como límite escrito (Edge Cases) |
| AD-482 | El estado vacío no se alcanza en la entrega 1, y `cursosSinControl` conserva su rama con una prueba unitaria | P13 es de PROFESOR o de COORDINADOR con `dicta_en_periodo_vigente` verdadero (`src/servicios/precarga.ts:285`), y cada sección propia da un documento o una espera. El caso llega con US-339, que recibe la nota (crítico, decisión 12, CAMBIAR) |
| AD-483 | Los escenarios de la entrega 2 y los de las specs 022 y 024 que contradicen el código o la escritura nueva cambian sus pasos, y su título cuando el título deja de ser cierto | La ruta 22 no pone `X-ABET-R18` (`app/rutas/resumen_curso.py:237` y `:318-319`) y la ruta 7 no le da 403 a profesor.903 sobre su propia sección (`app/rutas/cargas.py:248-252`). Las rutas 7 y 22 escriben su fila, así que «La descarga es de solo lectura y deja una línea de registro sin textos ni personas» de la spec 022 y «La ruta 22 con so es de solo lectura» de la spec 024 cambian de título |
| AD-484 | `declarada` y `descargado` van en `campo_r17`, compartido por las rutas 4 y 17 | FR-273 pide la misma forma en las dos rutas (`abet_carga/avance.py:143-150`). La auditoría anota que la ruta 17 no tiene hoy un lector de `declarada`, y su costo es una columna de la misma consulta (crítico, DT-5) |
| AD-485 | `abet.descarga` lleva una columna de declaración por documento, cada una con su clave foránea, y un CHECK por documento. `abet_app` tiene SELECT e INSERT por columnas, y Q28 vigila lo mismo que el CHECK | Una columna sin clave foránea admitiría una declaración inexistente, y las dos cabeceras tienen clave primaria de una columna (V1_15 y V1_19). La tabla guarda `usuario_id`, que no es un dato de estudiantes, y no se borra, porque «Falta descargarlo» depende de su historia (crítico, DT-1 y DT-2) |
| AD-486 | El fin de la entrega 2 no trae controles de descarga | Todo lo del fin está descargado, P2 y P4 conservan la descarga y repetirla en el fin es la redundancia que Jefferson pide evitar (Session 2026-12-18). La lente de necesidad anota que el fin de la entrega 1 sí la traía, porque el sistema no sabía si se había descargado |
| AD-487 | Los textos nuevos son R25-056 a R25-059 y los fija J-217 | Siguen el molde de R25-035 y de R25-054, con «y descargó» y con «No le falta nada.», que AD-418 reservaba para cuando el sistema supiera si se descargó |
| AD-488 | El conteo suma el paso 4 propio sin descargar y no suma los R-18 de la carrera ni una sección SUPERA_PLANTILLA declarada | FR-289 decía «sin los pasos 4» y FR-305 «el conteo baja», una contradicción que encuentra la auditoría. Los R-18 de la carrera no son órdenes (US-340), y `cursosDe` solo recibe `coordina_en_periodo_vigente` (`src/servicios/pendientes.ts:26-37` del Front) |
| AD-489 | «La carrera» sale de la ruta 17, y la ruta 29 se pide solo de los cursos con todos sus R-17 listos que la cuenta no coordina | La ruta 17 dice qué R-17 falta y por qué para toda la carrera en una petición, y la ruta 29 de cada curso sumaría una petición por curso en cada llegada. Un curso en el paso 2 o 3 es de su coordinación del curso, así que queda fuera como límite escrito |
| AD-490 | El tercer control del mismo verbo suma «además», y los pasos 4 de «Después le toca» abren la descarga en su pantalla | Con «también» en el segundo y en el tercero, los dos empiezan con las mismas cuatro palabras (`botonesDe`, `src/servicios/siguiente_paso.ts:229-232` del Front). Con «Ir a descargar…» la única descarga de P13 es la de la tarjeta, y `?paso=4` deja la descarga de P4 a la vista, como `?paso=2` y `?paso=3` (FR-283) |
| AD-491 | P13 es la llegada de toda cuenta COORDINADOR, con sus bloques en el orden de FR-353 | J-201 lo fijaba para la entrega 2. La auditoría anota que el cambio de `pantallaInicial` (`src/servicios/precarga.ts:284-285`) arrastra `recursosDeLlegada` y `recursosDelMenu`, y que la carrera sin secciones necesita la ruta 17 en P13. FR-346 ya ponía sus botones entre el estado y el pie, y «La carrera» va después, porque la cuenta solo la mira |
| AD-492 | Sin `r17.descargado` en la ruta 4, o sin `descargado` en la ruta 29, ese documento sigue la regla de la entrega 1 | Un Front 0.23.0 frente a un Back anterior no inventa un pendiente que no puede cerrar, como hace FR-278 sin `r17`. Los escenarios de la entrega 1 siguen ciertos para ese Back, y sus pruebas no cambian |
| AD-493 | Las rutas 7 y 22 abren una transacción REPEATABLE READ de lectura y escritura y el INSERT va en el handler, no en `r17.generar()` ni en `r18.armar()`. V1_24 corre antes que el Back que escribe, sin guardia con `to_regclass` | La ruta 19 usa las mismas funciones y sigue de solo lectura (`app/rutas/resumen_curso.py:200` y `:272`). Una guardia que saltara el INSERT sin la tabla serviría archivos sin fila y dejaría pendientes falsos, y el orden de FR-307 evita el 500 de FR-303 (crítico, DT-3 y DT-6) |

## Decisiones que esta spec cierra o enmienda

- J-46 de la spec 007 recibe la enmienda del 2026-12-17 (J-201), con una línea fechada en `specs/007-experiencia-por-cuenta/spec.md` que dice «Enmienda del 2026-12-17 (J-201 de la spec 025). P13 "Mi siguiente paso" para PROFESOR y para COORDINADOR que dicta al menos una sección del periodo vigente. P7 para COORDINADOR sin asignación docente válida en ese periodo hasta la entrega 2 de la spec 025.», sin reescribir su fila.
- El Camino de dos pasos de la spec 008 (US-81) pasa a cuatro pasos, con una línea fechada en su spec.
- BR-ACCESO-17 y 18 no cambian (J-200), y su spec viva suma una línea fechada que remite a J-200.
- Enmienda del 2026-12-18. US-318, FR-269, FR-270 y SC-155 de la spec 024 reciben su línea «Cambio del 2026-12-18 (spec 025, AD-476)», sin reescribir sus filas, y en `specs/024-entregables-por-so/aceptacion/pantalla_zip_por_so_en_p7.feature` los escenarios que nombraban el botón bajo el error pasan a exigir que la tarjeta no traiga un segundo «Ver el R-18 del curso» y que la salida sea el de su cabecera, con títulos nuevos. AD-413 de la spec 024 queda sustituida por AD-476.
- Enmienda del 2026-12-18. La respuesta de `specs/022-r18-oficial/spec.md:72`, que dejaba para después la entrada a P12 desde P7, recibe la línea fechada que la da por hecha con FR-347.
- Enmienda del 2026-12-18. FR-284 y FR-296 de esta spec reciben su línea fechada (FR-346 y FR-349), y US-339 la nota de AD-482.
- Enmienda del 2026-12-18. En el Front, el MASTER.md, `docs/03-api/contrato.md:2040`, `docs/01-arquitectura/frontend.md:672` y `:934-939` y `docs/capacitacion/guia_quimica.md:173` describen el botón bajo el error o la llegada sin el bloque nuevo, y cambian con T950.

- Enmienda del 2026-12-19. «La descarga es de solo lectura y deja una línea de registro sin textos ni personas» de `specs/022-r18-oficial/aceptacion/r18_descarga_oficial.feature` y «La ruta 22 con so es de solo lectura» de `specs/024-entregables-por-so/aceptacion/r18_por_so.feature` cambian de título y de paso (AD-483), y sus `audit.md` suman la sección fechada sin reescribir su fila. BR-R17-12, BR-R17-16, BR-R18-22 y BR-PERIODO-09 reciben su cambio fechado, y BR-R17-19 y BR-R18-38 son nuevas.
- Enmienda del 2026-12-19. En esta spec, US-327 y US-329 cambian el título de su escenario de la coordinación que no dicta, que pasa a la entrega 2, y los escenarios de la entrega 1 del fin, del camino y de US-381 suman su nota de AD-492.

## Fuera de alcance

- La enmienda de BR-ACCESO-17 para la coordinación que dicta fuera de su alcance (J-200).
- El botón «Siguiente indicador» en las pestañas por PI de P4 y P12 (C-21).
- Llevar a 16 px el menú y los botones de todas las pantallas (C-22). En la entrega 1 solo P13 y lo nuevo de P2, P3, P4 y P12 cumplen los 16 px.
- Acortar los rótulos del menú como en la maqueta («Logros por SO», «Mi curso 450002»).
- El control «Rellenar con texto de ejemplo» de la maqueta, que el Front no tiene (memoria `controles-de-maqueta-copian-el-front`).
- Fechas, plazos o avisos de vencimiento, porque el sistema no guarda fechas de entrega.
- Sacar la ruta 8 de la llegada con un campo `con_rechazo` en la ruta 4 (AD-435).
- Enmienda del 2026-12-18. Una descarga directa del R-18 desde P13, que pediría un título del fin que nombre el R-18 y chocaría con US-338 (crítico, decisión 4), y una frase nueva en P13 sobre cuándo se habilita el R-18 (J-216).
- Enmienda del 2026-12-18. Pasar el periodo de P13 a `verR18` (AD-481), llevar los botones de P7 a 16 px (AD-477 y C-22) y mostrar la tarjeta de P7 con el filtro marcado según el estado del R-18.
- Enmienda del 2026-12-19. La base principal, `main`, Production y T750, que esperan a T941 de la spec 027.
