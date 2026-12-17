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
