# Revisión por refutación de las historias de los entregables por SO

**Fecha**: 2026-12-15
**Spec**: [spec.md](./spec.md)
**Entrada**: 21 historias candidatas (C-01 a C-21), escritas desde cuatro ángulos, que son la coordinación que sube el .zip al Portafolio, el profesor que descarga su R-17, la base con la evidencia y la privacidad, y las pruebas con la publicación.
**Salida**: 9 historias (US-311 a US-319). C-08 del Front (los botones del R-18 por SO en P12) queda para después, C-04b (un `LEAME.txt` con la razón en la carpeta del R-18) y C-17 como historia salen, y C-19 a C-21 pasan a tareas o a secciones de la spec.
**Fuentes**: `contexto.md`, `candidatas.md`, `mapa_codigo.md`, `auditoria_necesidad.md`, `auditoria_tamano.md`, `auditoria_verificable.md`, `auditoria_critico.md` y `decisiones_024.md`, en la carpeta `notas_spec024/` de `ABET_SIS_MED`, fuera del repositorio porque `contexto.md` cita la lectura de Neon principal. Ninguna cifra de una base real entra a esta carpeta.

## Método

Cada candidata parte refutada y sobrevive solo si resiste tres lentes independientes, como en las specs 015, 022 y 023. La lente de necesidad pregunta si la exige el pedido literal de Claudia León por Jefferson («tenemos que generar dos versiones del R17 y R18. Donde se segrege o solamente se conserve lo correspondiente a dicho SO»), un hecho verificado, una regla viva o una restricción de la base. La lente de solapamiento y tamaño aplica INVEST contra las otras candidatas y contra las specs 012, 016 y 022. La lente de verificabilidad coteja cada escenario con el código, las semillas y los pasos de `origin/develop`. Las tres lentes corrieron en Claude Sonnet y el crítico de arquitectura en Claude Opus, porque la segunda cuenta de Claude perdió la sesión antes de empezar. Ninguna lente leyó el veredicto de otra.

Los veredictos de las lentes son SOBREVIVE, CORREGIR, FUSIONAR, PARTIR, MOVER_A_DESPUES y REFUTADA, y los del crítico SE_SOSTIENE, CAMBIAR y DUDOSA. Una candidata queda en el sprint si a lo sumo una lente la marca REFUTADA o MOVER_A_DESPUES, y las fusiones y particiones se aplican. Cuando las lentes chocan, decide el líder con la razón escrita en «Choques entre lentes».

## Hechos que la auditoría corrigió

- `candidatas.md` decía que en Ambiental los PI 2.3 y 7.3 no tienen filas de rúbrica. Es falso. AMB-2026 no tiene esos PI, y sus 17 PI tienen los 6 niveles (102 filas, `V1_03:508-510`). Los PI 2.3 y 7.3 existen solo en IND-2026, que tiene 0 filas (`V1_12:246-248`). Lo encontró la lente de verificabilidad y lo confirmó una consulta de solo lectura a Neon principal del 2026-12-15, por catálogo.
- El mapa del código leyó una copia vieja del Front. En `origin/develop` y en `origin/main`, `nombreDelZip` ya lee primero `filename*` con la lista cerrada de J-193 (`src/servicios/api.ts:574-580`), así que la forma «CODIGO NOMBRE (SO N).zip» llega al disco (crítico).
- En los datos inventados 450002 mide solo 5.1 a 5.3 (`db/datos/periodo_2026_2_inventado.sql:43`), y `tests/aceptacion/pasos/conftest.py:1714` lo fija. Los escenarios usan 999001 de `mundo_022()` y 450010 (lente de verificabilidad y crítico, fila 15).

## Veredictos por candidata

Abreviaturas. S es SOBREVIVE, C es CORREGIR, F es FUSIONAR, P es PARTIR, M es MOVER_A_DESPUES y R es REFUTADA.

| Candidata | Título de la candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- | --- |
| C-01 | Un .zip por SO | S, absorbe C-02 y C-09 | C y F, con C-02, C-03 y C-17 | C, sin 450002 de dos SO en las semillas y `nombre_del_zip` sin `so` | US-313 |
| C-02 | Carpetas del curso dentro del .zip | F en C-01 | F en C-01 y C-03 | C, `ruta_de_entrada` solo admite `NNN/archivo` | Escenario de US-313, con FR-238 y FR-239 |
| C-03 | Las carpetas sin documento llevan un aviso | C, la letra pide «solo la carpeta» y Staging exige un archivo | F en C-01 | S | Escenario de US-313 y D-120 |
| C-04 | El R-18 del SO en el .zip, o un aviso con la razón | P, R-18 sí (S) y aviso no (R) | C, el análisis es del curso | C, siete motivos y no tres | US-315 sin el aviso en la carpeta (choque 2) |
| C-05 | La rúbrica general del SO en el .zip | C, contenido sin confirmar con Claudia | S como P2 | C, el hecho de 2.3 y 7.3 era falso | US-316, en P1 (choque 3) |
| C-06 | Un botón por SO en P7 | S, absorbe C-09 | C y F, con C-07 y C-09 | C, partir el campo del Back y el botón del Front | US-317 (Back) y US-318 (Front) |
| C-07 | La ayuda de P7 y la guía dicen dónde va cada .zip | C, solo lo que se vuelve falso | F en C-06 | S, con la nota de 4001.7 | Escenario de US-318 y FR-256, FR-260 |
| C-08 | El R-18 por SO en P12 | M | P, ruta 22 (P1) y P12 (P2) | C, guardias del curso | US-314 para la ruta 22; P12 queda para después (choque 1) |
| C-09 | Un curso de un solo SO no cambia de forma | F en C-06 | F en C-06 y C-01 | C, decidir si el nombre lleva «(SO 6)» | Escenarios de US-313 y US-318, con J-194 |
| C-10 | El R-17 suelto por SO | M condicional | P, Back (P1) y Front (P2) | C, la ruta 7 no tiene parámetros hoy | US-312 (Back) y US-319 (Front, P2) (choque 1) |
| C-11 | El nombre del R-17 dice su SO | M, sigue a C-10 | F en C-10 | S | FR-235 y J-194 |
| C-12 | El R-17 de un SO es fiel a la carga | S | F en C-10 | C, `_ANALISIS` y la Constancia mezclan SO | US-312, con J-195 |
| C-13 | El R-18 de un SO es fiel al análisis declarado | S | F en C-08 | C, guardias por curso | US-314 |
| C-14 | Un SO que el curso no mide no da archivo | C, solo rutas que cambian | F con C-15 | C, forma sin base y SO no medido aparte | US-311, con AD-394 y AD-395 |
| C-15 | Sin `so` las rutas siguen como hoy | C | F con C-14 | S | US-311 y FR-230 |
| C-16 | Sin datos de personas nuevos | C, escenario y enmienda de FR-008 | F en US-312 a US-316 | C, limitado a lo nuevo, porque los R-17 ya traen profesores en D10 | Escenarios de US-313 y US-316, y SC-152 |
| C-17 | El tope del .zip por SO | R, FR-006 de la 012 ya lo cubre | F en C-01 | S, con el texto del 413 revisado | Escenario de US-313 y FR-242 |
| C-18 | Humo con un curso de dos SO | C, tarea | M, tarea de US-318 | C, hace falta una siembra nueva | Escenario `@playwright` de US-318, T560 y FR-261 |
| C-19 | Contrato y tipos | S, tarea | M, tarea | S | T500 y FR-259 |
| C-20 | Prueba en Staging con el .zip por SO | C, tarea | M, tarea | C, 4001.7 sin verificar | T580 y SC-151 |
| C-21 | Cierre de D-116 y D-117 | S, tarea | M, sección de la spec | S | «Decisiones que esta spec cierra» y T590 |

## Choques entre lentes y cómo se deciden

1. **El R-17 suelto por SO y el R-18 por SO en P12 (C-08 y C-10).** La lente de necesidad los manda a después, porque el pedido se cumple con el .zip y nada verificado dice que el profesor suba su R-17 por su cuenta. La lente de tamaño los parte en Back P1 y Front P2. El líder decide que la ruta 7 y la ruta 22 aceptan `so` en el Back, porque son la vía directa para probar que el libro del .zip es fiel (US-312 y US-314), y que P4 ofrece un enlace por SO (US-319, P2), porque D-65 de la spec 012 dice que «cada profesor ya sube ese R-17 a la misma carpeta», y un R-17 completo en la carpeta del SO 4 contradice el pedido. P12 queda para después, porque quien sube el R-18 al Portafolio es la coordinación, que lo recibe en el .zip. Que el profesor siga subiendo su R-17 pasa a D-121.
2. **La carpeta del R-18 cuando no hay R-18 (C-04).** Las lentes de tamaño y de verificabilidad proponen un `LEAME.txt` con la razón y la lente de necesidad lo refuta. El crítico muestra que ese aviso quedaría en Blackboard junto al R-18 de la subida siguiente, porque Blackboard reemplaza solo los archivos de igual nombre. Decide el crítico: el .zip sale sin esa carpeta y el motivo viaja en la cabecera `X-ABET-R18` (J-196 y AD-399).
3. **La prioridad de la rúbrica (C-05).** La lente de tamaño la pone en P2, porque la carpeta ya existiría con su aviso. El líder la deja en P1, porque el encargo de la sesión líder nombra «archivo de rúbricas por SO» en la implementación y `abet.rubrica_nivel` ya tiene las filas de Ambiental. Su contenido sigue provisional (D-119).
4. **El SO que el curso no mide (C-14).** La lente de verificabilidad propone el 409 de siempre para no revelar el plan de un curso, y las otras dos un 422. Decide el crítico: sin secciones visibles el 409 de hoy, y con secciones visibles un 422 propio, porque la cuenta ya ve ese curso (AD-395).
5. **La Constancia del R-17 de un SO (C-12).** Las tres lentes la dejan con la carga entera, y el crítico marca que choca con la letra del pedido. Queda con una línea que lo dice y como J-195, visible en el informe a Jefferson.

## Historias y escenarios faltantes

La auditoría encontró casos que ninguna candidata escribía, y entran como escenarios o requisitos.

- Una sección cuya carga no trae el SO pedido se omite del .zip y da 422 en la ruta 7 (FR-229 y FR-241), porque un R-17 sin filas tomaría `filas[0]` (`r17.py:334` y `:606`).
- Un estudiante con mediciones solo de otro SO no suma una fila vacía a la matriz del R-17 del SO (FR-233).
- El corte a 100 caracteres reserva el sufijo « (SO N)» (FR-236).
- El `filename` ASCII y los respaldos del Front llevan el SO, para que los dos .zip no se pisen en la carpeta de descargas (FR-237, FR-254 y FR-257).
- El R-18 dentro del .zip se arma con todas las secciones visibles del curso, aunque una quede omitida del .zip (FR-247).
- Los textos nuevos entran a `specs/020-textos-sin-ia/textos.md` (FR-258), y el 413 nombra el SO (FR-242).
- El registro dice el SO y si el R-18 entró (FR-251).
- P7 y P4 muestran los botones por SO solo frente al campo nuevo, porque un Back viejo ignora `so` y entrega el archivo completo (FR-253, FR-257 y AD-403).
- La prueba de claves cerradas de la ruta 17 y las pruebas del Front que nombran el botón de hoy cambian con la spec: `tests/spec012/zip_en_p7.test.tsx`, `guia_zip.test.ts`, `api_zip.test.ts`, `tests/spec020/export_y_botones.test.tsx` y `e2e/humo_zip.spec.ts`.

## Crítica de arquitectura

| # | Decisión | Veredicto | Destino |
| --- | --- | --- | --- |
| 1 | Parámetro `so` en las rutas 7, 19 y 22 | SE_SOSTIENE, como texto con patrón propio | AD-393 y AD-394 |
| 2 | Sin `so`, la respuesta de la 0.17.0 | SE_SOSTIENE, con el riesgo de un Front nuevo contra un Back viejo | FR-230 y AD-403 |
| 3 | «CODIGO NOMBRE (SO N).zip» y el `filename` ASCII | SE_SOSTIENE | FR-236 y FR-237 |
| 4 | `_SO{n}` siempre que se pide `so` | SE_SOSTIENE | J-194 |
| 5 | La Constancia describe la carga entera | SE_SOSTIENE, con una línea nueva | J-195 y FR-234 |
| 6 | `LEAME.txt` en la encuesta y el plan | DUDOSA, depende de Claudia | D-120 y FR-240 |
| 7 | R-18 dentro del .zip o `LEAME.txt` con la razón | CAMBIAR el aviso por una cabecera | J-196, AD-399, FR-247 y FR-248 |
| 8 | La rúbrica como libro .xlsx | DUDOSA, sin rótulos de nivel en la base | D-119, AD-398, FR-249 y FR-250 |
| 9 | La ruta 17 suma los SO | SE_SOSTIENE, por sección | AD-400 y FR-252 |
| 10 | `disponibilidad()` por carga | SE_SOSTIENE | AD-396 y FR-232 |
| 11 | Guardias del R-18 por curso y filtro después | SE_SOSTIENE | AD-396, FR-243 y FR-244 |
| 12 | Carpetas como constantes | SE_SOSTIENE | AD-397 y FR-239 |
| 13 | Un botón por SO en P7 | SE_SOSTIENE, solo con el campo nuevo y la espera por SO | J-197, FR-253 y FR-254 |
| 14 | Un enlace por SO en P4 | SE_SOSTIENE, con los SO de la ruta 13 | J-198 y FR-257 |
| 15 | Humo con 450010 | CAMBIAR por un modo `--humo-024` | AD-402 y FR-261 |
| 16 | Orden del rechazo de un SO no medido | CAMBIAR C-14 | AD-395 y FR-228 |
| 17 | R-17 filtrado sin PI | CAMBIAR, falta la guardia | FR-229 y FR-241 |
| 18 | Curso de dos carreras | DUDOSA | AD-400 y «Edge Cases» |
| 19 | `armar_zip` con entradas que no son R-17 | CAMBIAR la firma | AD-397 y FR-238 |
| 20 | Concurrencia entre los dos .zip | SE_SOSTIENE | «Edge Cases» y FR-246 |
| 21 | Tiempo en Vercel con dos SO | SE_SOSTIENE, sin medir | SC-150 |
| 22 | Tope de 4 000 000 bytes | SE_SOSTIENE, con el texto del SO | AD-405 y FR-242 |
| 23 | Registro y privacidad de los avisos | SE_SOSTIENE, con `so=` y `r18=` | AD-404 y FR-251 |
| 24 | Tildes en los nombres de carpeta | SE_SOSTIENE en Staging, sin probar en el oficial | SC-151 y «Fuera de alcance» |

## Lista que sale de la auditoría

| Id | Historia | Candidatas | Prioridad | `.feature` |
| --- | --- | --- | --- | --- |
| US-311 | El parámetro `so` en las rutas 7, 19 y 22 | C-14, C-15 | P1 | `parametro_so.feature` |
| US-312 | El R-17 de un SO trae solo sus PI y se llama con su SO | C-10 (Back), C-11, C-12 | P1 | `r17_por_so.feature` |
| US-313 | Un .zip por SO con las secciones y las carpetas del curso | C-01, C-02, C-03, C-09, C-16, C-17 | P1 | `zip_por_so.feature` |
| US-314 | El R-18 de un SO trae solo sus PI | C-08 (Back), C-13 | P1 | `r18_por_so.feature` |
| US-315 | El R-18 del SO dentro del .zip, o el motivo en la respuesta | C-04 | P1 | `zip_por_so_r18.feature` |
| US-316 | La rúbrica general del SO dentro del .zip | C-05 | P1 | `rubricas_del_so.feature` |
| US-317 | La ruta 17 dice qué SO mide cada sección | C-06 (Back) | P1 | `so_en_el_avance.feature` |
| US-318 | P7 ofrece un .zip por SO y dice dónde subirlo | C-06 (Front), C-07, C-09 (Front), C-18 | P1 | `pantalla_zip_por_so_en_p7.feature` |
| US-319 | El profesor descarga su R-17 de cada SO en P4 | C-10 (Front) | P2 | `enlace_r17_por_so.feature` |

Sin verificar, y así lo dice el informe a Jefferson: «Cargar paquete ZIP» de Learn 4001.7 del Blackboard oficial, el límite de duración de la función del Back en Vercel con el R-18 dentro del .zip, si existe en 2026-2 un curso compartido por dos carreras y cómo se ve un `.txt` en la Colección.

## Enmienda del 2026-12-15 de J-196 (decisión de Jefferson)

**Entrada**: el pedido de Jefferson del 2026-12-15 («No, es necesario declarar»), ante la pregunta de si le servía que el .zip saliera solo con los R-17 mientras no hay análisis, y 8 candidatas (C-22 a C-29), escritas desde la ruta 19, las guardias del R-18, la pantalla P7 y la publicación.
**Salida**: US-315 y US-318 enmendadas en sitio con título nuevo. C-22 absorbe C-23 y la parte del Back de C-27, C-24 absorbe C-25, C-28 y la parte del Front de C-27, C-26 sale refutada, C-29 queda para después y la auditoría suma C-30 como requisito (FR-268).
**Fuentes**: `notas_spec024/enmienda_j196/candidatas.md` y `notas_spec024/revisiones/auditoria_j196_codex.md`, en la carpeta `ABET_SIS_MED`, fuera del repositorio. Las tres lentes y el crítico corrieron en Codex (gpt-6.2-sol, solo lectura), un proveedor distinto del que escribe la enmienda, sobre el Back `cd326be`, el Front `0ddacdd` y el Front 0.18.0 `05e21a1`.

### Veredictos por candidata

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Destino |
| --- | --- | --- | --- | --- |
| C-22 La ruta 19 con `so` entrega el .zip solo con el R-18 | SOBREVIVE | SOBREVIVE, absorbe la matriz de C-23 | CORREGIR, título «El .zip por SO incluye su R-18 vigente», filas con el R-17 completo explícito y el 409 o el 422 sin `Content-Disposition` | US-315 enmendada, FR-263 a FR-267 |
| C-23 Todos los códigos bloquean | SOBREVIVE | FUSIONAR con C-22 | CORREGIR, guardias de la ruta 22 después de que entra un R-17 y 422 con el R-18 vacío | FR-263, FR-265 y AD-407 |
| C-24 P7 dice por qué y lleva a declarar | SOBREVIVE | SOBREVIVE | CORREGIR, botón solo con `SIN_DECLARAR` o `DESACTUALIZADO`, cero archivos guardados y P12 con el periodo y el curso de la descarga | US-318 enmendada, FR-269 |
| C-25 La ayuda avisa antes de pulsar | MOVER_A_DESPUES | FUSIONAR con C-24 | CORREGIR, frase junto a los botones por SO | FR-271, fusionada con C-24 |
| C-26 Deshabilitar el botón según la vigencia | REFUTADA | PARTIR | CORREGIR | Fuera de alcance |
| C-27 Contrato, guía, specs vivas, MASTER y textos | SOBREVIVE | FUSIONAR, el contrato y las reglas con C-22 y la guía y los textos con C-24 | CORREGIR, cotejar BR-R17-15, `MASTER.md` y R24-011 | FR-272 |
| C-28 Retirar el aviso de FR-255 | REFUTADA como retirada aislada | FUSIONAR con C-24 | CORREGIR, guardar solo un 200 con INCLUIDO | FR-270 y AD-412 |
| C-29 Registrar los rechazos | MOVER_A_DESPUES | SOBREVIVE | CORREGIR, un evento propio si se prioriza | Fuera de alcance (para después) |

### Choques entre lentes y cómo se deciden

- C-25. La lente de necesidad la deja para después y la de tamaño la fusiona con C-24. Entra fusionada, porque es una frase de la ayuda que ya cambia con C-24 y avisa antes de un rechazo que P7 no puede anticipar (C-26 refutada).
- C-28. Retirar el aviso sin más dejaría guardar en silencio el .zip sin R-18 de un Back 0.18.x. Se fusiona con C-24 como la regla de FR-270, que muestra un error en su lugar.

### Historias y escenarios faltantes

- C-30, propuesta de la auditoría. Con un bloqueo del curso, la coordinación sigue descargando el R-17 de cada sección en P4. Entra como FR-268, con `test_fr_268_con_el_zip_rechazado_el_r17_de_cada_seccion_sigue_en_la_ruta_7` y la guía.
- Guardias combinadas. `test_fr_263_con_dos_motivos_manda_el_primero_del_orden_de_la_ruta_22` prueba reglas distintas con un R-17 pendiente, y `test_fr_264_el_413_se_mide_despues_del_rechazo_del_r18` prueba el tope con el análisis sin declarar.
- Declaración efectiva. `test_fr_263_un_borrador_guardado_sin_declarar_sigue_rechazando_el_zip` prueba que un borrador sin la ruta 31 no basta, y el humo con `HUMO_024_SIN_DECLARAR=1` recorre el rechazo en P7 y el paso a P12 (SC-155).
- Regresiones. Los 200 parciales de `zip_por_so_r18.feature` pasan a rechazos, la fila `SIN_DECLARAR` del registro sale porque un rechazo no deja línea, el caso sin `so` se prueba con el curso sin declarar (`test_fr_267_sin_so_el_zip_sale_aunque_el_analisis_no_este_declarado`), y los escenarios de `zip_por_so.feature` y `rubricas_del_so.feature` que esperan un .zip declaran antes el análisis.

### Crítica de arquitectura

| Decisión | Veredicto | Razón | Cómo queda |
| --- | --- | --- | --- |
| AD-407 Los siete códigos bloquean | DUDOSA | Los cursos con varias carreras, reglas distintas, más de 44 secciones o más de seis PI pierden el .zip por SO | Se sostiene por el pedido literal, con la alternativa del crítico como FR-268 |
| AD-408 Estado y motivo de la ruta 22 con el prefijo | SE_SOSTIENE | Las dos rutas no se contradicen y el Front ya muestra el `detail` | Sin cambios |
| AD-409 La cabecera en el error, leída en `aErrorApi` | SE_SOSTIENE | `pedir()` lanza antes de devolver la respuesta | Sin cambios |
| AD-410 El orden de FR-264 | SE_SOSTIENE | Conserva el 409 que no revela un curso ajeno | Sin cambios, con la precedencia probada |
| AD-411 El R-18 del SO vacío da el 422 del SO no medido | SE_SOSTIENE | Es la respuesta de la ruta 22 | Sin cambios |
| AD-412 Dejar el aviso de FR-255 para un Back 0.18.x | CAMBIAR | El aviso deja guardar el .zip sin R-18, en silencio si falta la cabecera | El Front nuevo guarda solo un 200 con INCLUIDO (FR-270) |
| AD-413 El botón hacia P12 | CAMBIAR | Hay que verificar el periodo, y una cuenta sin permiso llegaría a un formulario que no tiene | P7 y P12 usan el periodo de la cabecera, y P12 ya dice a esa cuenta quién escribe el análisis. Las pruebas del Front comprueban el periodo y el teclado |

### Lista que sale de la enmienda

| Id | Historia | Candidatas | Prioridad | `.feature` |
| --- | --- | --- | --- | --- |
| US-315 (título enmendado) | El .zip por SO incluye su R-18 vigente, o la respuesta dice por qué no sale | C-04, C-22, C-23, C-27 (Back), C-30 | P1 | `zip_por_so_r18.feature` y `zip_por_so.feature` |
| US-318 (título enmendado) | P7 ofrece un .zip por SO, dice dónde subirlo y qué falta si no sale | C-06 (Front), C-07, C-09 (Front), C-18, C-24, C-25, C-27 (Front), C-28 | P1 | `pantalla_zip_por_so_en_p7.feature` |
