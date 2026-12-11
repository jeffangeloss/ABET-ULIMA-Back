# Revisión por refutación de las historias de las notas completas

**Fecha**: 2026-12-10
**Spec**: [spec.md](./spec.md)
**Entrada**: 32 historias candidatas (C-01 a C-32), escritas desde cuatro ángulos, que son el profesor que sube su export, la coordinación y la carrera que aprueban las reglas y leen el R-17, la base con la evidencia y la privacidad, y quien mantiene las pruebas. Las candidatas comparan dos diseños, A (regla fija) y B (tercer valor de la regla 3)
**Salida**: 11 historias (US-289 a US-299) con el diseño B. Diez salen de la regla de la auditoría y US-299 entra por un hallazgo del crítico que ninguna lente evaluó. C-02, C-08, C-11, C-14 (como frase propia), C-15, C-31 (como escenario) y C-32 salen, y C-18, C-23, C-26, C-28, C-29 y C-30 quedan como tareas o restricciones del plan
**Fuentes**: `contexto.md`, `candidatas.md`, `auditoria_necesidad.md`, `auditoria_tamano.md`, `auditoria_verificable.md` y `auditoria_critico.md`, en la carpeta `notas_spec023/` de `ABET_SIS_MED`, fuera del repositorio porque `contexto.md` cita cifras agregadas de un export real. Ninguna cifra de ese export entra a este archivo

## Método

Cada candidata parte refutada y sobrevive solo si resiste tres lentes independientes, como en las specs 015 y 022. La lente de necesidad pregunta si la exige el pedido literal de Jefferson («Por lo que entiendo, siempre deben estar calificados, así que esa regla debe estar por favor.»), un hecho verificado, una regla BR viva o una restricción de la base. La lente de solapamiento y tamaño aplica INVEST (independiente, negociable, valiosa, estimable, pequeña y comprobable) contra las demás candidatas y contra las specs 001, 003, 015 y 020. La lente de verificabilidad coteja cada escenario con el código de `origin/develop` del Back (593d7f7) y del Front (bd8457c), con los pasos de `tests/aceptacion/pasos/` y con los exports de `tests/datos_inventados/`, sin correr la suite. Un crítico de arquitectura ataca los dos diseños y diecisiete decisiones técnicas.

Los veredictos de las lentes son SOBREVIVE, CORREGIR, FUSIONAR, PARTIR, MOVER_A_DESPUES y REFUTADA, y los del crítico SE_SOSTIENE, CAMBIAR y DUDOSA. Una candidata queda en el sprint si a lo sumo una lente la marca REFUTADA o MOVER_A_DESPUES, y las fusiones y particiones se aplican. Cuando dos lentes chocan, decide la razón que cita archivo y línea del código o de una spec viva y que el líder vuelve a leer, y la tabla de choques dice cuál fue.

## Veredictos por candidata

Abreviaturas. S es SOBREVIVE, C es CORREGIR, F es FUSIONAR, P es PARTIR, M es MOVER_A_DESPUES y R es REFUTADA. «Solo A» y «solo B» marcan las candidatas que dependen del diseño.

| Candidata | Título de la candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- | --- |
| C-01 | La casilla vacía rechaza la fila con la regla definida (solo B) | S, absorbe C-03, C-04 y C-21 | P, el cableado de la regla sale aparte (N-1) | C, pasos con la copia sintética de 11 filas y PUBLICADA con 10 aceptadas | US-289, con el cableado como FR-190 y AD-362 |
| C-02 | La casilla vacía rechaza siempre (solo A) | S solo si se elige A | M | C | Sale con el diseño A (AD-358) |
| C-03 | Manda la primera celda inválida | F en C-01 | S | C, con el paso de dos celdas de `conftest.py:928` | Esquema de US-289 |
| C-04 | Una columna de PI vacía no publica | F, la parte del Back en C-01 y la del Front en C-07 | C, sin afirmar el 201 si no se lee | C, 201 y RECHAZADA verificados en `carga.py:242` y `:517-518` | Escenario de US-289 y escenario de US-291 |
| C-05 | El paso 5 no confunde la celda vacía | R | F | R | Sale; el crítico deja el escenario del aviso del puntaje en US-289 |
| C-06 | Mensaje del Back | S | C, quitar «también de» | S | US-290, con «también de» (choque 2) |
| C-07 | Consejo del Front | C | C | C | US-291 |
| C-08 | «Antes de subir» según la regla (solo B) | S | P, falta la clave del contrato (N-2) | C, el tipo de la sección no trae la regla | Sale (choque 1) |
| C-09 | «Antes de subir» con un texto único (solo A) | S solo si se elige A | M | S | US-292, reescrita para B (choque 1) |
| C-10 | Sin la regla definida no se bloquea | F en C-24 | C, con C-31 y tres valores | F en C-24 | US-293 |
| C-11 | Nombre del motivo y del valor | R | R | R | AD-359 y AD-360 |
| C-12 | Regla 3 DEFINIDA y conjunto en BORRADOR (solo B) | S, sin el escenario de APROBADO | S | C, la columna se llama `provisional` | US-294, con C-14 reescrita |
| C-13 | La vista calcula con el valor nuevo (solo B) | S | C, fijar la fórmula | C, cifras del caso con SIN_EVIDENCIA | US-295, con `pct_sobre_total` (AD-365) |
| C-14 | La Constancia con frase propia | M | M | M | Escenario de US-294 sin frase nueva (AD-367) |
| C-15 | Cambiar el valor sin migración | R | R | M | Sale |
| C-16 | V1_20 amplía `ck_rechazo_fila_motivo` | S, absorbe C-17 | S, fusiona C-17 | P, el comentario de columna pasa a tarea | US-296 |
| C-17 | V1_20 amplía `ck_parametro_valor_trato` (solo B) | F en C-16 | F en C-16 | S, más el caso de `ck_parametro_valor_pendiente` | US-296 |
| C-18 | V1_20 después de V1_19 | C, restricción del plan | C, tarea con una comprobación | C, tarea de publicación | Restricción del plan, AD-368, T443 y T461 |
| C-19 | Guion de `db/datos/` (solo B) | S | S | C, avisos definidos y clúster desechable | US-297 |
| C-20 | V1_20 no reescribe datos | R | M | C, con cifras inventadas | Sale como historia por dos lentes; queda como escenario de US-296 con 33 mediciones del export inventado |
| C-21 | El rechazo no guarda el código | F en C-01 y C-06 | S como prueba | F en C-06 | Escenario de US-289 |
| C-22 | Conteo J-95 con la casilla vacía | S | C | C, solo la ruta 13 | US-298, en la clave vigente (AD-366) |
| C-23 | BR-CARGA-15 y paso 4 | C, tarea | P, Back y Front aparte | C, tarea por repositorio | T400 (Back) y T401 (Front) |
| C-24 | Pruebas que esperan SIN_EVIDENCIA | F con C-25 y C-10 | F con C-25 | F con C-25 | US-293 y T426 |
| C-25 | Pasos «con la columna X vacía» y siete specs | F | F | F | US-293 y T426 |
| C-26 | Paso de la regla 3 en los Antecedentes (solo B) | C, tarea | S | C, crea el conjunto en AMB e IND | T420 (choque 5) |
| C-27 | Pruebas de la base | S | F en C-16 | C, avisos «ok A», sin Q27 | T410, dentro de US-296 |
| C-28 | Orden de los PR Front y Back | C, plan | C, plan | M, plan | Restricción del plan y AD-370 |
| C-29 | Textos y pruebas que copian el texto viejo | F | F | F | T404 y escenario de US-292 |
| C-30 | Humo de Playwright | M | C, tarea final | M | T464 [Front], tarea obligatoria del método |
| C-31 | Informe para Química | R | F en C-10 | R, Química es de Industrial | Sale como escenario; J-180 y una línea del informe de cierre (choque 6) |
| C-32 | P6 conserva «Sin calificaciones» | R | R | R | Sale |

Cuentas por lente, tomadas de las tablas de cada informe. La lente de necesidad cuenta C-02 y C-09 como S condicionadas.

| Lente | S | C | F | P | M | R |
| --- | --- | --- | --- | --- | --- | --- |
| Necesidad | 11 | 5 | 8 | 0 | 2 | 6 |
| Solapamiento y tamaño | 6 | 9 | 7 | 3 | 4 | 3 |
| Verificabilidad | 3 | 15 | 5 | 1 | 4 | 4 |

## Choques entre lentes y cómo se deciden

1. **«Antes de subir» (C-08 frente a C-09).** La necesidad deja C-08 y el solapamiento la parte con una clave nueva del contrato (N-2). La verificabilidad comprueba que el tipo de la sección (`src/servicios/tipos.ts:42` del Front) no trae ningún dato de la regla, y el crítico muestra que un texto único es verdadero con la regla y sin ella. Decide la razón del código. Sin clave nueva, C-08 y N-2 salen, y C-09 queda reescrita para B como US-292 (AD-364).
2. **«También de» en el mensaje (C-06).** El solapamiento afirma que el ejemplo «también de 5.1 y 5.3» exige leer las otras celdas vacías de la fila. El crítico lee `abet_carga/constancia.py:267-272`, donde «también de» nombra los otros PI del plan de la carga, igual que en NIVEL_FUERA_DE_ESCALA. Decide el código, y el mensaje conserva `{tambien}` (US-290).
3. **`_MOTIVOS_DE_NIVEL` del Back (C-05).** El solapamiento propone sumar NIVEL_VACIO. El crítico lee `validacion.py:159-163`, donde ese conjunto también quita el aviso PUNTAJE_MAXIMO_DISTINTO del PI con un rechazo de nivel, y una celda vacía no pone ningún nivel fuera de 1 a 4. Decide el código. El conjunto y el paso 5 no cambian, y US-289 prueba que el aviso sigue (AD-363).
4. **`MOTIVOS_DE_NIVEL` del Front (C-04 y C-07).** La necesidad y la verificabilidad piden sumar NIVEL_VACIO para que una carga sin filas aceptadas muestre consejo. El líder lee `src/servicios/ayudas.ts` del Front y la función `queCorregir()` devuelve CORREGIR_SIN_FILAS_ACEPTADAS en la línea 171, antes de leer `MOTIVOS_DE_NIVEL` en la 174. Esa constante solo sirve a una carga RECHAZADA con filas aceptadas sin ningún nivel, que con NO_SE_ADMITE no puede ocurrir. Decide el código, y la constante no cambia. Solo `QUE_CORREGIR_FILA` suma la clave (US-291).
5. **Paso de la regla 3 (C-26).** El solapamiento la deja como historia y la necesidad y la verificabilidad como tarea. Es andamiaje de pruebas sin resultado propio para un usuario, así que queda como T420 y su texto se marca «(paso nuevo)» en los `.feature`.
6. **Química (C-10 y C-31).** Las candidatas suponen que Química no cambia con B. La verificabilidad lee `tests/cargas_de_prueba.py:158` y `:452`, donde las secciones de 5643 usan la carrera IND, así que el guion de US-297 aplicado al conjunto de Industrial también rechaza su celda vacía. Decide el código. J-180 fija que el guion se aplica en las dos ramas de Neon y el informe de cierre lo dice.
7. **Cifra de C-13.** La verificabilidad propone 1 sin evidencia y 4 calificadas con niveles 4, 3, 3 y 2 y espera 50,0 sobre el total, pero 3 de 5 da 60,0. La spec no usa ese caso. US-295 usa la copia de la spec 001 con la columna 5.2 vacía en la fila 3, cuyas cifras (6 de 11, 54,5 sobre el total, y 6 de 10, 60,0 sobre calificados) ya prueba `carga.feature`.
8. **El 201 de C-04.** El crítico no leyó el código de estado y lo deja como no verificado. La verificabilidad lo lee en `carga.py:242` y BR-CARGA-16 lo fija, así que el escenario lo afirma.

## Historias y escenarios faltantes

| Faltante | La proponen | Historia o requisito final |
| --- | --- | --- |
| La regla llega a la validación por `ContextoSeccion` (N-1) | Solapamiento, verificabilidad, crítico (fila 1) | FR-190 y AD-362, probado por los escenarios de US-289 y US-293 y por T421 |
| Clave del contrato para el texto condicionado (N-2) | Solapamiento | Sale con el texto único (choque 1) |
| Carga con mezcla de celdas vacías y niveles inválidos | Solapamiento | Esquema de US-289 y escenario de US-298 |
| El reemplazo y el mismo archivo | Crítico (fila 15, DUDOSA) | US-299. Ninguna lente la evaluó, así que entra como P2 con dos escenarios que reutilizan pasos de BR-CARGA-19 |
| El guion se detiene con un conjunto APROBADO | Crítico (fila 16) | Escenario de US-297 |
| El valor PENDIENTE con texto | Verificabilidad (C-17) | Escenario de US-296 con `ck_parametro_valor_pendiente` |
| Marca de entorno del guion | Convención de `db/datos/plan_ambiental_2026_2.sql` y BR-PERIODO-08 | Escenario de US-297 y FR-204 |

## Crítica de arquitectura

| # | Decisión | Veredicto | Razón | Destino |
| --- | --- | --- | --- | --- |
| 1 | Diseño B frente al diseño A | SE_SOSTIENE | La regla vive como dato versionado y la carga ya fija su conjunto. A rompe los pasos de siete specs y cambia Química durante el congelamiento J-56 | AD-358 |
| 2 | El valor nuevo dentro de TRATO_SIN_EVIDENCIA | DUDOSA | La clave gana un efecto de validación además del cálculo, aunque un parámetro aparte dejaría la regla 3 PENDIENTE | AD-358 y BR-CARGA-21 documentan los dos efectos; la rama del CASE va en la misma V1_20 |
| 3 | Motivo NIVEL_VACIO | SE_SOSTIENE | Sigue el prefijo `NIVEL_` y la palabra «nivel» de DL-1, y cabe en `varchar(30)` | AD-359 |
| 4 | Valor NO_SE_ADMITE | SE_SOSTIENE | Se lee como los otros dos valores y cabe en `varchar(40)` | AD-360 |
| 5 | Rechazo por fila (D-01) | SE_SOSTIENE | Es el efecto de «Needs Grading», y un rechazo de carga dejaría sin R-17 a toda la sección por un estudiante | AD-361 |
| 6 | Paso 5 y `_MOTIVOS_DE_NIVEL` | CAMBIAR | Sumar el motivo borraría un aviso verdadero del puntaje | AD-363 |
| 7 | «También de» en el mensaje | SE_SOSTIENE con una precisión | Nombra los otros PI del plan | US-290 |
| 8 | Texto condicionado de «Antes de subir» | CAMBIAR | Un texto único es verdadero en los dos casos y no pide clave | AD-364 y US-292 |
| 9 | CASE con el valor nuevo | SE_SOSTIENE con `pct_sobre_total` | Sin rama el valor da NULL, y el porcentaje sobre el total no esconde al estudiante sin nivel | AD-365 y US-295 |
| 10 | Conteo J-95 y ruta 12 | CAMBIAR a la clave vigente | El motivo entra en `alumnos_rechazados_por_nota`; la ruta 12 no tiene conteo | AD-366 y US-298 |
| 11 | El valor en la Constancia, el R-17 y P4 | CAMBIAR | Ningún valor del trato se muestra hoy, y la regla solo sale de la lista de pendientes | AD-367 y US-294 |
| 12 | Dependencia de V1_19 | SE_SOSTIENE con una puerta | Una base ya en V1_20 no admite después V1_19 con `outOfOrder = false` | AD-368, T443 y T461 |
| 13 | Orden Front antes que Back en la CI | CAMBIAR el nombre de la rama | La CI del Back clona la rama del Front con el mismo nombre | AD-370 |
| 14 | Cargas ya publicadas con SIN_EVIDENCIA | SE_SOSTIENE | V1_20 solo cambia CHECK y la lectura no cambia salvo `pct_logro_segun_regla` | US-295 y escenario de US-296 |
| 15 | Reemplazo de una carga | DUDOSA, falta una historia | Un reemplazo se valida con el conjunto vigente y el mismo archivo no se revalida | US-299 y AD-371 |
| 16 | Guion de `db/datos/` | SE_SOSTIENE | El comentario de V1_05 solo prohíbe editar un conjunto APROBADO, y el guion comprueba que el estado sea BORRADOR antes de escribir | AD-369 y US-297 |
| 17 | C-15 | CAMBIAR a fuera de alcance | El conjunto lo elige una variable de Vercel | Fuera de alcance |

El crítico deja dos puntos sin verificar. El primero es el código de estado de la subida, que la verificabilidad sí lee (choque 8). El segundo es la conducta exacta de Flyway 13.9 ante una versión menor que la aplicada, que sale del manual y no de una corrida, y que T443 comprueba en un clúster desechable antes de migrar Neon.

## Lista que sale de la auditoría

| Historia | Prioridad | Candidatas | `.feature` |
| --- | --- | --- | --- |
| US-289. La celda de PI vacía rechaza la fila con NIVEL_VACIO | P1 | C-01, C-03, C-04, C-05 (aviso), C-21 | `casilla_vacia.feature` |
| US-290. El mensaje del rechazo nombra la fila y el PI | P1 | C-06, C-21 | `casilla_vacia.feature` |
| US-291. P4 da el consejo de la celda vacía | P1 | C-07, C-04 (Front) | `consejo_y_antes_de_subir.feature` |
| US-292. «Antes de subir» deja de aconsejar la celda vacía | P1 | C-09 reescrita, C-29 | `consejo_y_antes_de_subir.feature` |
| US-293. Sin NO_SE_ADMITE la carga sigue como hoy | P1 | C-10, C-24, C-25, C-31 | `sin_la_regla.feature` |
| US-294. La regla 3 definida con el conjunto en BORRADOR | P1 | C-12, C-14 | `regla_y_base.feature` |
| US-295. La vista calcula el porcentaje con NO_SE_ADMITE | P1 | C-13 | `sin_la_regla.feature` |
| US-296. V1_20 amplía las dos listas cerradas | P1 | C-16, C-17, C-20, C-27 | `regla_y_base.feature` |
| US-297. Guion que define la regla 3 en Neon | P1 | C-19 | `regla_y_base.feature` |
| US-298. El aviso de alumnos que faltan cuenta la celda vacía | P1 | C-22 | `casilla_vacia.feature` |
| US-299. Un reemplazo sigue la regla vigente | P2 | Fila 15 del crítico | `casilla_vacia.feature` y `sin_la_regla.feature` |

Quedan fuera C-02 y la parte A de C-09 por el diseño, C-08 por el texto único, C-11 como historia, C-14 como frase propia, C-15, C-31 como escenario y C-32. C-18, C-23, C-26, C-28, C-29 y C-30 son tareas o restricciones de `plan.md` y `tasks.md`.
