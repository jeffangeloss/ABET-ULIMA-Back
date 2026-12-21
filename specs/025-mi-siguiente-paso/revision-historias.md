# Revisión de historias de la spec 025 «Mi siguiente paso»

- **Fecha**: 2026-12-17
- **Spec**: `specs/025-mi-siguiente-paso/spec.md`
- **Entrada**: 25 candidatas (C-01 a C-05, C-10 a C-23 y C-30 a C-34) y 12 decisiones técnicas (DA-01 a DA-12), escritas antes de la auditoría en `notas_spec025/candidatas.md` y `notas_spec025/decisiones_para_el_critico.md`, fuera del repositorio
- **Salida**: 23 historias (US-320 a US-342), 15 de la entrega 1 y 8 de la entrega 2
- **Fuentes**: los informes de las tres auditorías, copiados en `notas_spec025/revisiones/` (`lentes_necesidad_tamano.md`, `lente_verificabilidad.md` y `critico_arquitectura.md`), el código de `origin/develop` del Back (3aa153a) y del Front (e3dd789), y los briefs `prototipos_navegacion/notas/brief_v7.md` y `brief_produccion_v7.md`

## Método

Tres revisores intentan refutar cada candidata, sin escribir en el repositorio.

- La lente de necesidad y de solapamiento y tamaño (Claude Sonnet por la API) pregunta si el pedido literal, una regla de la V7 o un hecho del sistema exige la candidata, y si repite a otra, mezcla dos objetivos o está en la entrega equivocada.
- La lente de verificabilidad (DeepSeek por OpenCode) abre cada archivo y línea citados, comprueba los nombres de rutas, campos y textos, y busca escenarios sin resultado comprobable o que contradicen el código sin decirlo.
- El crítico de arquitectura (Claude Opus por la API) juzga las decisiones DA-01 a DA-12 con SE_SOSTIENE, CAMBIAR o DUDOSA, mide el costo de la llegada en peticiones y fija el orden de publicación.

Una candidata queda si a lo sumo una lente la marca REFUTADA o MOVER_A_DESPUES. El líder decide los choques entre lentes y entre una lente y el crítico, y deja la razón en esta revisión.

## Hechos que la auditoría corrigió

- `borrador_pendiente` de la ruta 14 es verdadero también cuando no hay declaración (`app/rutas/mejora.py:430`), así que `cambios_sin_declarar` no significa solo cambios sobre una declaración anterior. La spec conserva la regla de la ruta 14 y separa los textos por `r17.motivo`.
- `alcance.asignaturas` de la ruta 2 junta las filas de todos los periodos (`app/permisos.py:109-119`), mientras que `_ESCRIBE_EL_CURSO` exige el periodo (`:120-130`). La lectura previa que daba a C-03 por innecesaria no lo había visto.
- Después de ingresar, el Front usa la respuesta de POST `/api/sesion`, que no trae `alcance` (`app/rutas/sesion.py:60-74`).
- Guardar el borrador no sube la época de los datos (`src/servicios/api.ts:531` y `src/servicios/r18.ts:167`, `invalida: false`), así que un conteo guardado en la memoria queda viejo tras la primera corrección.
- La memoria de la precarga guarda cuatro recursos con clave por periodo (`src/servicios/precarga.ts:28-29`), y las rutas 13, 14 y 29 no caben sin cambiar la spec 019.
- La marca «Disponible» no existe (`src/pantallas/MisSecciones.tsx:44-45`), y una quinta marca pediría un color que el MASTER.md prohíbe.
- La ruta 29 colapsa SIN_PROFESOR en SIN_CARGA_PUBLICADA (`docs/03-api/contrato.md:1813`), así que «que sube su profesor» sale de la etapa de la ruta 17 (`abet_carga/avance.py:36-47`).
- Con dos SO o más la descarga del R-17 es un enlace por SO (`src/pantallas/ResultadoCarga.tsx:255-272`), no un botón por sección.
- `SUPERA_PLANTILLA` se revisa antes que la declaración (`abet_carga/r17.py:311-314`, `TOPE_DE_PI = 6` en `:128`).
- No existe `migrar_022.sh` y la última migración es V1_21.
- Production tiene 0 cuentas PROFESOR y 5 COORDINADOR que dictan dentro de su alcance, que son los usuarios reales de la entrega 1, y 0 que dictan fuera de su alcance.

## Veredictos por candidata

| Candidata | Título | Necesidad, solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- |
| C-01 | El estado del R-17 en la ruta 4 | CORREGIR, falta DECLARACION_PENDIENTE | CORREGIR, claves cerradas de `test_api_secciones.py:46-61`, contrato, SUPERA_PLANTILLA y borrador sin declaración | US-320, con los campos solo donde la cuenta sube (crítico, DA-03) |
| C-02 | La coordinación que dicta fuera de su curso | MOVER_A_DESPUES, 0 cuentas en Production y el cambio abre seis rutas | CORREGIR, choca con BR-ACCESO-17 y su escenario 4 es falso (401) | Después (J-200). Dos marcas M y C, y el crítico CAMBIAR en DA-09 |
| C-03 | Los cursos que coordina, en la ruta 2 | REFUTADA, `alcance.asignaturas` ya existe | SOBREVIVE | US-321. Una sola R, y el crítico la pide en DA-04 con evidencia |
| C-04 | Registro de descargas | PARTIR, ruta 7 por un lado y 19 y 22 por otro | CORREGIR, el .zip no se atribuye a una declaración | US-335 (ruta 7) y US-336 (ruta 22), sin la ruta 19 (crítico, DA-10) |
| C-05 | Lo descargado en las rutas 4, 17 y 29 | SOBREVIVE | CORREGIR, la ruta 29 no trae el id de la declaración | US-337, con la regla por cuenta y declaración vigente |
| C-10 | La llegada con la tarjeta «Ahora» | PARTIR, tarjeta, orden y destino | CORREGIR, la línea del brief no trae el curso y faltan los textos nuevos | US-322 (tarjeta), US-323 (orden) y FR-283 (destino); el curso solo cuando el número se repite (AD-422) |
| C-11 | El orden con varios papeles | CORREGIR, la descarga es de la entrega 2 | CORREGIR, falta decir que la coordinación dicta | US-323 |
| C-12 | «Después le toca» | SOBREVIVE, absorbe C-23 | CORREGIR, falta la unidad de «pendiente» y los textos literales | US-324, con «pendiente» definido como documento |
| C-13 | El estado de espera | SOBREVIVE, absorbe la espera de C-31 | CORREGIR, la ruta 29 no separa SIN_PROFESOR | US-325, con la etapa de la ruta 17 |
| C-14 | El estado de fin de la entrega 1 | CORREGIR, un enlace por SO | CORREGIR, SUPERA_PLANTILLA y el literal del aviso | US-326, sin «No le falta nada» (crítico, DA-05) |
| C-15 | La entrada del menú con su contador | PARTIR, entradas y conteo | CORREGIR, falta la época y las pruebas que cambian | US-327 (entradas) y US-328 (conteo) |
| C-16 | La llegada por cuenta | CORREGIR, falta la coordinación que dicta | CORREGIR, falta el texto de la enmienda de J-46 | US-329 |
| C-17 | El camino de 4 pasos | CORREGIR, «Disponible» no existe | CORREGIR, el camino hoy es solo del profesor | US-330, con el paso 4 sin marca y la enmienda del MASTER.md |
| C-18 | La línea del paso en P3 y P4 | SOBREVIVE | SOBREVIVE | US-331 |
| C-19 | Declarar sin sorpresas y descargar enseguida | PARTIR, línea antes y aviso después | CORREGIR, enlaces por SO y el aviso sin definir | US-332 (antes) y US-333 (después) |
| C-20 | El R-18 paso a paso en P12 | CORREGIR, falta la carrera en P12 | CORREGIR, literal del escenario 3 | US-334 |
| C-21 | «Siguiente indicador» | MOVER_A_DESPUES, no está en el encargo | CORREGIR | Después. Una M, y el líder la confirma porque ni el encargo ni el plan la piden |
| C-22 | Letra de 16 px | MOVER_A_DESPUES y PARTIR | CORREGIR, el cambio es global y pide Playwright | Lo de P13 entra a SC-158; el ajuste global va a Después |
| C-23 | «Ver todo mi ciclo» | FUSIONAR con C-12 | CORREGIR, literal y destino | En US-324, con «Ver todas mis secciones» hacia P2 |
| C-30 | «Declarado. Falta descargarlo.» | CORREGIR, un enlace por SO | CORREGIR, falta la descarga fallida | US-338 |
| C-31 | La coordinación del curso que no dicta | FUSIONAR su espera con C-13 | CORREGIR, falta «sin secciones propias» | US-339 |
| C-32 | La coordinación de la carrera | PARTIR, tarjeta y «La carrera» | CORREGIR, sombrero e insignia aparte y cursos de su carrera | US-340 y US-341 |
| C-33 | El Director con sus tres papeles | SOBREVIVE | SOBREVIVE | US-342 |
| C-34 | Sombreros por papel | FUSIONAR con C-10 | FUSIONAR | En US-322, US-339, US-340 y US-342 |

## Choques entre lentes

- **C-03.** La lente de necesidad la refuta porque la ruta 2 ya trae `alcance.asignaturas`, y la de verificabilidad la deja. El crítico muestra que ese campo junta todos los periodos y que la ruta 29 no separa la espera de la solo lectura. Queda con una sola R y la evidencia del crítico, como US-321.
- **C-02.** Una lente la mueve a Después y la otra la corrige. El crítico también la aplaza (DA-09). El encargo pedía la enmienda en la entrega 1, y la spec la deja para después como camino más corto, con la consulta de Production como condición para volver a pedirla (J-200).
- **C-22.** Las dos lentes coinciden en partirla. Lo medible de P13 entra a SC-158 y el ajuste global de 16 px va a Después.

## Historias y escenarios faltantes

| Faltante | Destino |
| --- | --- |
| F-01, llegada sin nada asignado | US-329, «No tiene secciones asignadas en el periodo 2026-2.» |
| F-02, menú de los cinco perfiles | US-327 |
| F-03, fallo de red o 401 en la llegada | US-329 y AD-432 |
| F-04, precarga de la llegada | US-329 y FR-291 |
| F-05, orden entre secciones con el rechazo | US-322 y US-323 |
| F-06, R-17 declarados antes del registro de descargas | US-338 y D-122 |
| F-07, PR del Front solo de contrato | FR-300 y AD-430 |
| F-08, enmienda de J-46, MASTER.md y pruebas de la llegada | US-329, FR-301 y la sección de decisiones que la spec enmienda |
| F-09, reglas medibles de P13 | SC-158 |
| Negativos | Sin sesión, 401 en la ruta 4; secciones ajenas con los campos en `null`; R-18 nunca declarado sin desactualizar; curso con bloqueo en el paso 1 sin «Ahora»; carrera sin «Guardar declaración»; descarga con 409 sin fila ni «Hecho»; descarga de otra cuenta que no cuenta; INSERT fallido con 500 sin archivo; sección sin plan sin pasos; sección sin profesor en la espera |

## Crítica de arquitectura

| # | Decisión | Veredicto | Destino |
| --- | --- | --- | --- |
| DA-01 | P13 nueva en `#/siguiente`, P2 se queda | SE_SOSTIENE | AD-414, con `RUTAS_FIJAS`, `pantallaInicial` y `recursosDelFragmento`, y el camino de la coordinación que dicta como enmienda del MASTER.md |
| DA-02 | Paso 2 o 3 en el Front con `estadoDelPi` | SE_SOSTIENE con condiciones | AD-415, con un módulo puro que comparten P4 y P13 y las rutas 13 y 14 en paralelo |
| DA-03 | La ruta 4 suma `r17` y `cambios_sin_declarar` | SE_SOSTIENE con cambios | AD-416, solo donde la cuenta sube y en `REPEATABLE READ` |
| DA-04 | R-18 con la ruta 29 por cada curso de `alcance.asignaturas` | CAMBIAR | AD-417, con `coordina_en_periodo_vigente` en la ruta 2 (US-321) |
| DA-05 | Marca nueva «Disponible» | CAMBIAR | AD-418, el paso 4 sin marca y el fin sin «No le falta nada» |
| DA-06 | «Guardar declaración» se queda | SE_SOSTIENE | AD-419, con la excepción a T10 anotada en el MASTER.md |
| DA-07 | Menú intacto más la entrada nueva con conteo | DUDOSA | AD-421, con conteo por documento, ancho fijo y el alto de la cabecera del Director medido en SC-158 |
| DA-08 | La coordinación que no dicta sigue en P7 | SE_SOSTIENE | FR-291 y J-201 |
| DA-09 | Enmienda de BR-ACCESO-17 y 18 en la entrega 1 | CAMBIAR (aplazar) | J-200 |
| DA-10 | Registro de descargas de solo INSERT | SE_SOSTIENE con huecos | AD-425 y J-205, con la misma transacción, 500 si falla y sin la ruta 19 |
| DA-11 | Conteo con los datos de P13 en la memoria | CAMBIAR | AD-421 y FR-290, con las rutas 4 y 29 y el olvido de la ruta 4 tras el primer guardado con cambios |
| DA-12 | Medición en Preview con Playwright | DUDOSA | AD-426, con la medición en el clúster desechable y un humo de lectura en Preview |

Las decisiones que el crítico dejó abiertas quedan así. El periodo de P13 es el vigente (AD-431). «Sin declarar» es el motivo DECLARACION_PENDIENTE (FR-278). La declaración sin clasificación no es un pendiente (AD-433). El conteo cuenta documentos (FR-289). «Ir a declarar» abre P4 con `?paso=3` y el foco en «Guardar declaración» (FR-283). Una falla que no es 409 ni 403 muestra el error con reintento (AD-432). La ruta 8 sigue en la llegada (AD-435). P13 filtra por `puede_subir` (FR-278). El tope de tiempo de la ruta 4 deja de ser un riesgo porque los campos solo se calculan donde la cuenta sube (AD-416). `ingresar` de los e2e y las pruebas de la llegada cambian a propósito (FR-301).

## Lista que sale de la auditoría

| Id | Historia | Candidatas | Prioridad | `.feature` |
| --- | --- | --- | --- | --- |
| US-320 | La ruta 4 dice el estado del R-17 de cada sección propia | C-01 | P1 | `ruta_4_con_r17.feature` |
| US-321 | La ruta 2 dice los cursos que la cuenta coordina en el periodo vigente | C-03 | P1 | `ruta_2_cursos_que_coordina.feature` |
| US-322 | La tarjeta «Ahora» de la llegada | C-10, C-34 | P1 | `tarjeta_ahora.feature` |
| US-323 | El orden de los pasos con varias secciones y papeles | C-10, C-11 | P1 | `orden_de_los_pasos.feature` |
| US-324 | «Después le toca» y la vista completa | C-12, C-23 | P2 | `despues_le_toca.feature` |
| US-325 | El estado de espera | C-13, C-31 | P2 | `estado_de_espera.feature` |
| US-326 | El estado de fin de la entrega 1 | C-14 | P1 | `estado_de_fin.feature` |
| US-327 | «Mi siguiente paso» en el menú, sin quitar ninguna entrada | C-15 | P1 | `menu_con_mi_siguiente_paso.feature` |
| US-328 | El conteo del menú | C-15 | P1 | `conteo_del_menu.feature` |
| US-329 | La llegada por cuenta (enmienda de J-46) | C-16 | P1 | `llegada_por_cuenta.feature` |
| US-330 | El camino de 4 pasos en «Mis secciones» | C-17 | P1 | `camino_de_4_pasos.feature` |
| US-331 | La línea del documento y el paso en P3 y P4 | C-18 | P1 | `linea_del_paso.feature` |
| US-332 | Lo que pasa al declarar, antes de declarar | C-19 | P2 | `antes_de_declarar.feature` |
| US-333 | El aviso tras declarar con la descarga a la vista | C-19 | P1 | `aviso_tras_declarar.feature` |
| US-334 | El R-18 paso a paso en P12 | C-20 | P1 | `r18_paso_a_paso.feature` |
| US-335 | El registro de las descargas del R-17 de una sección | C-04 | P1, entrega 2 | `registro_de_descargas_r17.feature` |
| US-336 | El registro de las descargas del R-18 | C-04 | P1, entrega 2 | `registro_de_descargas_r18.feature` |
| US-337 | Lo descargado en las rutas 4, 17 y 29 | C-05 | P1, entrega 2 | `lo_descargado.feature` |
| US-338 | «Declarado. Falta descargarlo.» y el paso 4 | C-30 | P1, entrega 2 | `falta_descargarlo.feature` |
| US-339 | La llegada de la coordinación del curso que no dicta | C-31, C-34 | P1, entrega 2 | `llegada_coordinacion_del_curso.feature` |
| US-340 | La tarjeta de la coordinación de la carrera | C-32, C-34 | P1, entrega 2 | `tarjeta_de_la_carrera.feature` |
| US-341 | La sección «La carrera» | C-32 | P2, entrega 2 | `la_carrera.feature` |
| US-342 | La llegada del Director con sus tres papeles | C-33, C-34 | P1, entrega 2 | `llegada_del_director.feature` |

Quedan para después C-02 (J-200), C-21 y el ajuste global de C-22.

## Enmienda del 2026-12-18 (acceso al R-18)

- **Fecha**: 2026-12-18
- **Entrada**: los cuatro mensajes de Jefferson del 2026-12-18 (Clarifications de `spec.md`), seis candidatas (C-01 a C-06) y trece decisiones técnicas, escritas antes de la auditoría en `notas_r18_acceso/workflow_mapa_diseno.json` (clave `final`), fuera del repositorio
- **Salida**: tres historias (US-381 a US-383), las tres de la entrega 1
- **Fuentes**: `notas_r18_acceso/workflow_auditoria.json`, con las tres lentes, el crítico de arquitectura y el crítico de completitud, y `notas_r18_acceso/decisiones.md`, que manda donde difiera de ellos. El código es el de `origin/develop` del Back (07e0fb6) y del Front (0e239e7)

### Método

Las mismas tres lentes de la revisión del 2026-12-17 intentan refutar cada candidata, la de necesidad, la de solapamiento y tamaño y la de verificabilidad, y la lente de necesidad lee además la base principal en solo lectura. El crítico de arquitectura juzga las decisiones con SE_SOSTIENE, CAMBIAR o DUDOSA, y un crítico de completitud busca lo que ninguna candidata cubre. El líder decide los choques y deja la razón aquí.

### Hechos que la auditoría corrigió

- El estado de fin de P13 junta solo los R-17 en el paso 4 (`src/servicios/siguiente_paso.ts:364-366` del Front), y un R-18 en el paso 1 o en el paso 4 nunca es un pendiente (`esPendiente`, `:138`), así que ningún control de P13 lleva al R-18 declarado.
- La lectura de la base principal del 2026-12-18 da cinco cuentas COORDINADOR activas, cada una con una sola fila de asignatura en 2026-2 y una sola sección por curso, y las cinco dictan. Ninguna coordina dos cursos y ninguna llega a P7 por omisión (`src/servicios/precarga.ts:285`).
- El estado vacío de P13 con un R-18 declarado no se alcanza en la entrega 1, porque P13 es de quien dicta en el periodo vigente y cada sección propia da un documento o una espera.
- El `detail` del rechazo `SIN_DECLARAR` dice «Declárelo en la página del R-18» (`app/rutas/resumen_curso.py:94`), un nombre que ningún botón lleva, y el de `DESACTUALIZADO` no nombra destino (`:95`).
- Tras declarar el R-18 sin otro pendiente, P12 dice «Puede volver a descargarlo desde Mis secciones.» (`src/pantallas/AnalisisDelCurso.tsx:178`), aunque P2 no trae el R-18, y la descarga del R-18 va al pie de P12 (`:187`).
- Con tres cursos sin control, «Ver también el R-18 del curso A» y «Ver también el R-18 del curso B» comparten las cuatro primeras palabras, contra FR-284, el mismo límite de `descargaConTambien` (`src/servicios/siguiente_paso.ts:215`).
- La siembra de `--humo-025` da a `coordinacion.curso` los cursos 999001 y 999002 (`db/datos/humo_025_inventado.sql:5`), así que el humo de todo declarado muestra dos botones.

### Veredictos por candidata

| Candidata | Título | Necesidad | Solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- | --- |
| C-01 | Botón al R-18 en P13 | SOBREVIVE, el caso real y los mensajes 1, 3 y 4 | SOBREVIVE, absorbe C-02, C-03 y C-05 | CORREGIR, el clic sobre `alVerR18` no es observable y se mide por la dirección | US-381 |
| C-02 | El R-18 tapado por otro pendiente | CORREGIR, dos escenarios resuelven casos que los datos no tienen | FUSIONAR con C-01 | CORREGIR, el cuarto pendiente es otro curso y el R-18 en espera ya tiene botón | Escenarios de US-381 |
| C-03 | Dos cursos, «también» | REFUTADA, ninguna cuenta real coordina dos cursos | FUSIONAR con C-01 | CORREGIR, el tercer curso rompe FR-284 | Escenario de US-381, porque la siembra de `--humo-025` da dos cursos a `coordinacion.curso`, y línea fechada de FR-284 |
| C-04 | Botón fijo en P7 | MOVER_A_DESPUES, ninguna cuenta real llega a P7 por omisión | PARTIR, botón fijo y retiro del botón bajo el error | PARTIR, el retiro mueve muchas más pruebas que las listadas | US-382, más las líneas fechadas de US-318 y FR-269 de la spec 024 |
| C-05 | Estado vacío | REFUTADA, inalcanzable en la entrega 1 | FUSIONAR con C-01 | MOVER_A_DESPUES | Sin historia. Rama de defensa con prueba unitaria y nota en US-339 (AD-482) |
| C-06 | 375 px | FUSIONAR, criterio transversal sin persona propia | FUSIONAR, P13 a US-381 y P7 a US-382 | CORREGIR, P7 no tiene hoy una medida a lo ancho | Escenarios de US-381 y US-382 |

### Choques entre lentes

- C-03. La lente de necesidad la refuta porque ninguna cuenta real coordina dos cursos, y las otras dos la funden con C-01. El líder la deja como escenario de US-381, porque la siembra de `--humo-025` da dos cursos a `coordinacion.curso` y el humo de todo declarado los muestra, y limita el escenario a dos cursos, con el tercero como límite escrito (Edge Cases).
- C-04. La lente de necesidad la mueve a después, y las de tamaño y de verificabilidad la parten. El crítico de arquitectura dice SE_SOSTIENE del botón fijo, porque es el único camino que cubre la coordinación que no dicta y la carrera sin tocar `src/App.tsx`. Con dos lentes y el crítico a favor, el líder la sostiene como US-382 y saca el retiro del botón bajo el error a AD-476 y a la enmienda de la spec 024.
- C-05. Necesidad la refuta, tamaño la funde y verificabilidad la mueve a después. El crítico dice CAMBIAR en su decisión 12 por la misma razón, así que no hay historia y la rama queda como defensa (AD-482).

### Faltantes y su destino

| Faltante | Destino |
| --- | --- |
| La descarga a la vista al llegar a P12 desde el botón | US-383 y SC-176 |
| Ida y vuelta P13, P12 y P13 tras declarar el R-18 | Escenario de US-381 y SC-175 |
| Periodo de la cabecera distinto del vigente | Edge Cases y AD-481 |
| La pregunta 2 de Jefferson sin escenario | J-216, que la responde con el texto de P12 |
| El aviso de P12 que manda a «Mis secciones» | US-383, FR-349 y AD-479 |
| El error del .zip sin botón contiguo y con «la página del R-18» | AD-476 y J-215, con *Error Recovery* escrito en el MASTER.md (T950) |
| Documentos vivos del Front que describen el botón retirado | T950 |
| La descarga del R-18 al pie de P12 | US-383, FR-348 y AD-478 |
| El fin que nombra solo el R-17 junto al botón del R-18 | AD-480. El botón nombra el documento y el curso, y P12 dice el estado |
| SC-158, SC-159, T700 y T701 desactualizados y el literal de Production | SC-175, T957 y T960 |
| Lo que la entrega 2 debe ajustar | Nota de US-339 y riesgo fechado de `plan.md` |
| Registro en `test_lectura_gherkin_es.py` sin romper el corte | T951 |
| Teclado, foco y nombre accesible | Escenarios de US-382 y `aria-describedby` de FR-347 |
| Sin peticiones nuevas hasta pulsar | Escenarios de US-381 y US-382 |
| La carrera con la fila de un curso | Caso de unidad de US-381 |
| P12 que rechaza un curso desde P7 | Sin cambio. P12 escribe el `detail` de un rechazo de la ruta 29 (`src/pantallas/AnalisisDelCurso.tsx:152`), y P7 no pide la ruta 29 antes del clic (FR-347) |
| El filtro de P7 que oculta la tarjeta | Edge Cases, límite escrito |

### Crítica de arquitectura

| # | Decisión | Veredicto | Destino |
| --- | --- | --- | --- |
| 1 | P13 suma un Secondary button «Ver el R-18 del curso {curso}» por cada curso sin control en pantalla, con «Ver también…» desde el segundo | SE_SOSTIENE | FR-346 y AD-475 |
| 2 | P7 suma un botón fijo en la cabecera de cada tarjeta, sin la ruta 29 | SE_SOSTIENE | FR-347. El crítico propone considerar el botón primero en el grupo, y el líder lo deja tercero, después de sus dos vecinos de hoy |
| 3 | Retirar el botón bajo el error del .zip por SO y `codigosDelR18`, y enmendar FR-269 | DUDOSA | AD-476 y J-215, con la condición del crítico, *Error Recovery* escrito en el MASTER.md con el botón de la cabecera |
| 4 | Sin descarga directa del R-18 desde P13 y sin frase nueva sobre cuándo se habilita | SE_SOSTIENE | J-216 y Fuera de alcance |
| 5 | El filtro de P7 queda como está | SE_SOSTIENE | Edge Cases, con el caso exacto |
| 6 | P8, P12, `src/App.tsx`, `src/pantallas/MisSecciones.tsx`, el Back, el contrato y la base no cambian | SE_SOSTIENE | AD-481 con el riesgo del periodo. P12 sí cambia después, por US-383, sin tocar la ruta 29 |
| 7 | Función pura `cursosSinControl` | SE_SOSTIENE | AD-475 |
| 8 | Constante `A_LA_VISTA` = 3 que comparten la regla y el corte | SE_SOSTIENE | AD-475 |
| 9 | El cálculo en `cargarLaLlegada` después de la ruta 17 | SE_SOSTIENE | AD-475 |
| 10 | El botón de P13 es un `<button>` `botonSecundarioLegible` que llama a `alVerR18`, solo con la llegada cargada | SE_SOSTIENE | FR-346 |
| 11 | `botonSecundario` (14 px) para el botón de P7 | DUDOSA | AD-477. El crítico propone pasar los tres botones de la cabecera a `botonSecundarioLegible`, y el líder sigue con el tamaño de sus vecinos mientras C-22 no llegue |
| 12 | El botón de P13 sale también en el estado vacío, con su decisión de la frase | CAMBIAR | AD-482, con la rama como defensa y la frase en la nota de US-339 |
| 13 | Choque con la spec 027 en los archivos del Front | SE_SOSTIENE | Solo `Avance.tsx` se toca en las dos ramas, en trozos distintos, y la nota del MASTER.md va dentro de la sección de la spec 025 (T950) |

### Lista que sale de la auditoría

| Id | Historia | Candidatas | Prioridad | `.feature` |
| --- | --- | --- | --- | --- |
| US-381 | El R-18 de cada curso que coordina, desde «Mi siguiente paso» | C-01, C-02, C-03, C-05 y C-06 | P1, entrega 1 | `r18_desde_p13.feature` |
| US-382 | Un botón fijo al R-18 en cada tarjeta de curso de «Avance del registro» | C-04 y C-06 | P1, entrega 1 | `r18_desde_p7.feature` |
| US-383 | El R-18 declarado se descarga arriba en P12 | Faltante de completitud | P1, entrega 1 | `r18_declarado_en_p12.feature` |

Quedan para después la descarga directa del R-18 desde P13, pasar el periodo a `verR18` (AD-481), el tercer curso sin control y P7 a 16 px (C-22).

## Enmienda del 2026-12-19 (entrega 2)

- **Fecha**: 2026-12-19
- **Entrada**: ocho candidatas (C-01 a C-08), siete hechos leídos en el código (H1 a H7) y seis decisiones técnicas (DT-1 a DT-6), escritas por el líder antes de la auditoría en `notas_spec025/entrega2/candidatas.md`, fuera del repositorio
- **Salida**: ninguna historia nueva. Cuatro requisitos (FR-350 a FR-353), once decisiones del líder (AD-483 a AD-493), J-217 y escenarios nuevos o enmendados en los `.feature` de US-327, US-328, US-329, US-335 a US-341 y en dos de las specs 022 y 024
- **Fuentes**: `notas_spec025/revisiones/entrega2_auditoria_api-1.md`, la auditoría de solo lectura de un agente Sonnet por la API, con las tres lentes, el crítico de arquitectura y el crítico de completitud. El código es el de `origin/develop` del Back (caed1de) y del Front (22049b7)

### Método

Las tres lentes de la revisión del 2026-12-17 intentan refutar cada candidata, la de necesidad, la de solapamiento y tamaño y la de verificabilidad, con archivo y línea. El crítico de arquitectura juzga las seis decisiones con SE_SOSTIENE, CAMBIAR o DUDOSA, y el crítico de completitud lista lo que la entrega 2 necesita y ninguna candidata cubre. El líder decide cada veredicto y lo escribe en `spec.md`.

### Hechos que la auditoría confirmó o corrigió

- Confirma H1 a H7. La ruta 22 no pone `X-ABET-R18` (`app/rutas/resumen_curso.py:104` y `:237`), la ruta 7 no le da 403 a profesor.903 sobre su propia sección y `disponibilidad()` revisa la plantilla antes que la declaración (`abet_carga/r17.py:311-314`).
- Corrige la carpeta de las migraciones, que es `db/migration/` y no `db/migraciones/` (`plan.md`).
- Encuentra una contradicción previa de la spec, FR-289 decía «sin los pasos 4» y FR-305 decía que el conteo baja tras descargar.
- `pasoDeLaSeccion` (`src/servicios/siguiente_paso.ts:119` del Front) devuelve el paso 4 sin la marca de SUPERA_PLANTILLA cuando la carga no necesita análisis, así que P13 ofrecería una descarga que responde 422.

### Veredictos por candidata

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Decisión del líder |
| --- | --- | --- | --- | --- |
| C-01 `r17.declarada` | SOBREVIVE | SOBREVIVE | CORREGIR, la ruta 17 no tiene lector de `declarada` y `pasoDeLaSeccion` debe copiar la marca | FR-351 y AD-484. Se conserva en las dos rutas por la forma común de FR-273, y el Front copia la marca en el paso 4 |
| C-02 «además» e «Ir a descargar» | SOBREVIVE | PARTIR, la regla del verbo y los ítems con `?paso=4` | CORREGIR, `?paso=4` toca `src/App.tsx:72` y `:93` y `ResultadoCarga.tsx:49`, y los textos nuevos piden registro | FR-350 y AD-490, con las dos partes en el mismo requisito y J-217 para los textos. El cuarto control queda como límite escrito |
| C-03 fin sin descargas | REFUTADA en parte, nada exige quitar la descarga del fin | FUSIONAR con C-04 | CORREGIR, el fin con una sección SUPERA_PLANTILLA queda sin texto | FR-352 y AD-486. Se conserva el fin sin descargas por la regla de Jefferson contra la redundancia, y FR-352 escribe el caso de las dos clases de documentos |
| C-04 frases del fin y de la carrera | SOBREVIVE | PARTIR, curso y carrera | CORREGIR, la carrera sin nada caía en la frase del vacío y faltaba el plural | FR-352 y AD-487, con escenarios del plural y de la carrera sin nada |
| C-05 conteo | SOBREVIVE | FUSIONAR con C-01 | CORREGIR, citar US-340 y no AD-429 | AD-488, con la línea fechada de FR-289 |
| C-06 «La carrera» | SOBREVIVE | SOBREVIVE | SOBREVIVE, falta el escenario del límite | FR-353 y AD-489, con el escenario del curso en el paso 2 o 3 |
| C-07 orden de los bloques | REFUTADA en parte, FR-346 ya fija estado, botones y pie | FUSIONAR con C-06 | SOBREVIVE fusionada | Dentro de FR-353 |
| C-08 P13 para toda cuenta COORDINADOR | SOBREVIVE | SOBREVIVE | CORREGIR, arrastra `recursosDeLlegada` y `recursosDelMenu`, y la carrera necesita la ruta 17 | FR-353 y AD-491. US-327 y US-329 cambian el título de su escenario de la coordinación que no dicta |

### Crítica de arquitectura

| Decisión | Veredicto | Razón | Decisión del líder |
| --- | --- | --- | --- |
| DT-1 dos columnas de declaración con clave foránea y CHECK | SE_SOSTIENE | Las dos cabeceras tienen clave primaria de una columna (V1_15 y V1_19) | AD-485 |
| DT-2 INSERT por columnas | SE_SOSTIENE | El patrón existe en `crear_rol_app.sql:141-145`. Falta decir el SELECT, y Q28 comparte párrafo con Q27 de la spec 027 en `controles_neon.sql:19-22` | AD-485, con SELECT, y la línea RESULTADO que nombra Q28 |
| DT-3 transacción de lectura y escritura en el handler | SE_SOSTIENE con tres precisiones | `generar` no devuelve el id de la declaración, la conexión es `autocommit` y un Back sin la tabla da 500 a toda descarga | AD-493. La declaración sale de la misma instantánea y el orden de FR-307 reemplaza una guardia con `to_regclass` |
| DT-4 `descargado` con el mayor `declaracion_id`, con o sin SO | DUDOSA | Descargar solo un SO deja la sección en «Hecho» | Se conserva J-205, que es la decisión provisional de Jefferson, y Edge Cases lo escribe |
| DT-5 `declarada` en `campo_r17` compartido | SE_SOSTIENE | Obliga a pasar `usuario_id` a `r17_de_las_secciones` y a las rutas 4 y 17, y la spec 027 también toca la ruta 17 | AD-484 |
| DT-6 V1_24 en develop antes del Back y la principal tras T941 | SE_SOSTIENE | Con `outOfOrder = false`, V1_24 antes de V1_23 bloquearía V1_23 | FR-307 y AD-493 |

### Faltantes y su destino

| Faltante | Destino |
| --- | --- |
| Texto de FR-350, FR-351 y AD-483 en adelante, que los `.feature` ya citaban | `spec.md`, esta enmienda |
| V1_22 y `migrar_022.sh` | FR-302 y FR-307 con su línea fechada, `plan.md` y `tasks.md` |
| `esPendiente`, `ordenar`, el sombrero y la insignia «Ver y descargar» no admiten el paso 4 pendiente ni la carrera | T730 a T733 del Front |
| Fin con R-17 y R-18 en la misma cuenta | FR-352 y un escenario de `falta_descargarlo.feature` |
| La descarga debe olvidar la ruta 4 y la 29 de la memoria | FR-290 con su línea fechada |
| Un Front nuevo frente a un Back sin las claves | AD-492 y la nota de los escenarios de la entrega 1 |
| El .zip de la ruta 19 no anota descargas | Edge Cases, como límite escrito |
| La línea `evento=descarga_r18` junto al INSERT | FR-303 con su línea fechada |
| Q28 en `controles_neon.sql` y en `pruebas.sql` | T721 y `migrar_024.sh` |
| Privacidad, retención y doble descarga | AD-485 y Edge Cases |

### Lista que sale de la auditoría

No cambia la lista de historias de la entrega 2 (US-335 a US-342). Cambian sus requisitos, sus escenarios y sus textos, con la tabla de veredictos de arriba.
