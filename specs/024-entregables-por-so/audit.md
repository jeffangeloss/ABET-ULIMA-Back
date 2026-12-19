# Auditoría de las historias de la spec 024, entregables por SO para el Portafolio de Medición

> **Cambio del 2026-12-15, por la noche (enmienda de J-196).** Seis filas de la matriz llevan la marca «título enmendado», porque su escenario cambió de título y de resultado esperado con la decisión de Jefferson «No, es necesario declarar». Sus filas quedan como registro de la corrida de entonces, y lo vigente está en la sección «Enmienda del 2026-12-15 de J-196».

> Cambio del 2026-12-18 (spec 025, AD-476 y J-215). Tres filas de la matriz de la enmienda de J-196 llevan la marca «título enmendado el 2026-12-18», porque sus escenarios de `pantalla_zip_por_so_en_p7.feature` cambian de título y de resultado esperado al retirarse el botón bajo el error del .zip por SO. Sus filas quedan como registro de la corrida de entonces, y lo vigente está en la sección «Enmienda del 2026-12-18 de la spec 025».

Este archivo cruza cada escenario de la spec 024 (US-311 a US-319) con su prueba y su resultado. Los nueve archivos `.feature` contienen 87 escenarios, que con las filas de sus esquemas suman 185 casos. El código del Back está en `feat/024-entregables-por-so` (de d096984 a acafa66, con `develop` integrado en 5f25f7e) y el del Front en la rama del mismo nombre (de 6a35b14 a 323f740), sobre el contrato del PR #155 del Front y la spec del PR #171 del Back. La tabla sale de un guion que lee los `.feature` y toma cada resultado de una corrida real, el informe `--cucumberjson` de pytest-bdd para el Back y el JSON de Vitest para el Front.

## Corridas del 2026-12-15

| Comando | Resultado |
| --- | --- |
| `ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider` con los siete módulos de pasos de la 024 y `--cucumberjson`, sobre 5f25f7e | 150 aprobadas en 52,59 s, una por caso de los siete `.feature` del Back. `parametro_so` da 46, `zip_por_so` 33, `r18_por_so` 22, `so_en_el_avance` 17, `r17_por_so` 15, `zip_por_so_r18` 11 y `rubricas_del_so` 6. |
| Suite entera del Back en local (agente implementador, sobre c7913b7 y 720caeb) | La línea base de 26c2bcd da 4955 aprobadas y 20 omitidas. La primera corrida con el código da 5324 aprobadas, 20 omitidas y 11 fallas, diez por la lista cerrada de claves de la ruta 17 en `test_avance_feature.py` y una porque `test_r18_de_una_seccion.py` llama a la ruta 22 por posición. Las dos causas se corrigen en 4292a47, y los archivos afectados dan 14 y 232 aprobadas. La suite entera la vuelve a correr el check `pruebas` de la CI del PR. |
| Pruebas de los arreglos de la revisión de Codex (acafa66) | `tests/test_rubrica_024.py`, `tests/test_api_so_024.py`, `tests/test_api_resumen_curso.py` y `tests/test_r18_de_una_seccion.py` dan 159 aprobadas, y cinco módulos de pasos de la 024 dan 118. Las pruebas de la ruta 22 con un SO de otra carrera y de la rúbrica con dos carreras se vieron fallar antes del arreglo. |
| `scripts/matriz_cumplimiento.py --comprobar` | 0 huecos, y `specs/008-ciclo-quimica-industrial/cumplimiento.md` no cambia. |
| `npx vitest run tests/spec024 --reporter=json` del Front | 84 aprobadas en tres archivos, `api_por_so.test.ts` con 38, `zip_por_so_en_p7.test.tsx` con 33 y `enlace_r17_por_so.test.tsx` con 13. |
| `npx vitest run` y `npm run build` del Front (agente implementador, 5c749c5) | 114 archivos, 1598 aprobadas y 1 pendiente, y la compilación sin errores. Nueve mutantes de `src/` hacen fallar la prueba esperada, entre ellos quitar `focus()`, no comparar con INCLUIDO, deshabilitar todos los botones a la vez y no pasar `so`. |
| `npx playwright test e2e/humo_zip.spec.ts` contra `scripts/api_local.sh --sin-https --quimica` | 5 aprobadas en 3,7 s. 5643 mide solo el SO 6, así que P7 muestra «Descargar el .zip del SO 6», el .zip se llama `5643 QUÍMICA GENERAL (SO 6).zip`, trae los R-17 de la 701 y la 702 con `_SO6_PROVISIONAL` y los tres `LEAME.txt`, y `X-ABET-R18` dice `R17_PENDIENTES`, con el aviso del R-18 junto al botón. |
| `npx playwright test e2e/humo_zip_por_so.spec.ts` contra `scripts/api_local.sh --sin-https --humo-024` | 1 aprobada en 2,5 s. Cada .zip de 999001 trae las secciones 901 a 903 con el R-17 de su SO, el R-18, la rúbrica y los dos `LEAME.txt`, con `X-ABET-R18: INCLUIDO`. Las descargas tardan de 263 a 271 ms en el SO 4 y de 234 a 243 ms en el SO 5. Las capturas de P7 a 1100 y a 375 px quedan en `notas_spec024/humo/`, fuera de git. |
| Revisión de Codex del Front, solo lectura | Dos hallazgos. El foco de P7 con dos descargas a la vez se corrige en 5c749c5. El de P4 frente a un Back 0.17.0 se acepta como AD-406. |
| Revisión de Codex del Back, solo lectura | Dos hallazgos confirmados en el código, la ruta 22 con un SO que solo aporta otra carrera, que terminaba en 500, y la rúbrica que descartaba filas por el código del PI y no por `pi_id`. Los dos se corrigen en acafa66 con pruebas escritas antes. |

## Escenario, prueba y resultado

Los 67 escenarios automáticos del Back quedan enlazados en los siete módulos de pytest-bdd de `tests/aceptacion/pasos/`. Los 19 escenarios con `@delegado_a_vitest` se cotejan de forma literal con el título de un `it` del Front, y el escenario con `@playwright`, con el de un `test` de `e2e/`.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-311 | `parametro_so.feature` · El so mal formado se evalúa después de la sesión, el rol, el periodo y la asignatura (7 filas) | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · La ruta 7 con un SO que la carga no mide responde 422 sin armar el libro (3 filas) | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · La ruta 7 con un so mal formado responde 422 en una sección propia (5 filas) | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · La ruta 7 con una sección ajena responde el 403 de hoy con cualquier so (3 filas) | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · Sin so la ruta 19 entrega el .zip de la 0.17.0, sin carpetas nuevas ni cabecera del R-18 | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · Sin so la ruta 22 entrega el R-18 de la 0.17.0 con todos los PI del curso | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · Sin so la ruta 7 entrega el R-17 de la 0.17.0 con los tres PI de la carga | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · Un SO que el curso no mide responde 422 en las rutas 19 y 22 sin armar ningún libro (6 filas) | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · Un curso fuera del alcance responde el 409 de hoy con cualquier so (6 filas) | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · Un profesor con un so mal formado recibe 403 en la ruta 19 | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-311 | `parametro_so.feature` · Un so con otra forma responde 422 sin leer la base (12 filas) | `tests/aceptacion/pasos/test_parametro_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · El R-17 del SO 2 trae solo 2.1 y 2.2 con las cifras del R-17 completo | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · El R-17 del SO 5 trae solo 5.1 y oculta las filas sobrantes del bloque I | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · El nombre del R-17 definitivo lleva _SO{n} y no lleva _PROVISIONAL (2 filas) | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · El nombre del R-17 provisional lleva _SO{n} antes de _PROVISIONAL (4 filas) | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · La Constancia del R-17 de un SO describe la carga completa y lo dice en su primera línea | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · La disponibilidad del R-17 no cambia con so (2 filas) | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · Los recuadros A y B nombran solo los PI del SO (3 filas) | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-312 | `r17_por_so.feature` · Un estudiante sin mediciones del SO no suma una fila vacía a la matriz | `tests/aceptacion/pasos/test_r17_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Con la lista CARPETAS_CON_AVISO vacía el .zip sale sin esas dos carpetas y el resto igual | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Dos descargas del mismo SO traen las mismas entradas en el mismo orden | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · El .zip de cada SO de 450010 trae la 410 y la 412 con los PI de su SO (2 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · El .zip del SO trae sus secciones y se llama con el SO (2 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · El corte que cae en un espacio lo quita antes de sumar el SO | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · El nombre con so se limpia como el de hoy (3 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · El tope se mide con la rúbrica y los avisos dentro y no se quitan para caber | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · La descarga es de solo lectura y el registro lleva el SO sin datos de personas | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · La encuesta y el plan de mejora traen un LEAME.txt breve con BOM (2 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Las secciones van primero en orden de número y después el R-18, la rúbrica y los avisos | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Los nombres de las carpetas son constantes y pasan por _parte_segura (4 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Ninguna carpeta del .zip queda sin un archivo | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Ningún nombre ni aviso trae datos de personas | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Sin ninguna sección en el .zip la respuesta es el 409 de hoy (2 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Un .zip más grande que el tope responde 413 con un texto que nombra el SO (3 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Un curso de un solo SO tiene la misma forma con so y lleva el SO en el nombre | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Un nombre largo se corta sin perder el código ni « (SO N)» (3 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Una ruta repetida rechaza el armado | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-313 | `zip_por_so.feature` · Una sección cuya carga no trae el SO pedido queda omitida del .zip y se anota en el registro (2 filas) | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa · título enmendado el 2026-12-15, ver «Enmienda del 2026-12-15 de J-196» |
| US-314 | `r18_por_so.feature` · El R-18 de cada SO trae solo los PI de su SO (2 filas) | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · El R-18 del SO 4 trae solo los PI 4.1 y 4.2 con las cifras y el análisis del R-18 completo | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · El nombre del R-18 lleva _SO{n} antes de _PROVISIONAL (6 filas) | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · La Constancia del R-18 dice el SO y lista los niveles esperados solo de sus PI | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · La descarga con so deja una línea de registro con el SO y sin textos ni personas | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · La descarga sin so deja la línea de registro de hoy, sin la clave so | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · La hoja «Resumen por categorías» cuenta solo los PI del SO | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · La ruta 22 con so es de solo lectura | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · La ruta 22 con so responde el mismo 409 que sin so cuando el curso no está listo (5 filas) | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-314 | `r18_por_so.feature` · Un cambio en el SO 5 deja desactualizado también el R-18 del SO 4 (3 filas) | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |
| US-315 | `zip_por_so_r18.feature` · Con el análisis vigente el .zip del SO trae el R-18 del SO (2 filas) | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa |
| US-315 | `zip_por_so_r18.feature` · El .zip con R-18 se arma en una sola transacción de solo lectura | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa |
| US-315 | `zip_por_so_r18.feature` · El R-18 se arma con todas las secciones del curso aunque una quede omitida del .zip | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa |
| US-315 | `zip_por_so_r18.feature` · El registro del .zip dice r18= con INCLUIDO o con el código (2 filas) | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa · título enmendado el 2026-12-15, ver «Enmienda del 2026-12-15 de J-196» |
| US-315 | `zip_por_so_r18.feature` · Sin R-18 posible el .zip sale con los R-17 y la cabecera dice el motivo (4 filas) | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa · título enmendado el 2026-12-15, ver «Enmienda del 2026-12-15 de J-196» |
| US-315 | `zip_por_so_r18.feature` · Una sección omitida por su R-17 pendiente impide el R-18 aunque las incluidas estén completas | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa · título enmendado el 2026-12-15, ver «Enmienda del 2026-12-15 de J-196» |
| US-316 | `rubricas_del_so.feature` · Ambiental trae el libro con los seis niveles de cada PI del SO (2 filas) | `tests/aceptacion/pasos/test_rubricas_del_so_feature.py` (pytest-bdd) | pasa |
| US-316 | `rubricas_del_so.feature` · El libro de la rúbrica no trae nombres, correos ni códigos | `tests/aceptacion/pasos/test_rubricas_del_so_feature.py` (pytest-bdd) | pasa |
| US-316 | `rubricas_del_so.feature` · El nombre del libro de la rúbrica lleva el SO y la entrada está en NFC | `tests/aceptacion/pasos/test_rubricas_del_so_feature.py` (pytest-bdd) | pasa |
| US-316 | `rubricas_del_so.feature` · Si ningún PI del SO tiene filas la carpeta trae un LEAME.txt y no un libro | `tests/aceptacion/pasos/test_rubricas_del_so_feature.py` (pytest-bdd) | pasa |
| US-316 | `rubricas_del_so.feature` · Un PI del SO sin filas en la rúbrica lleva «Sin rúbrica en el sistema» | `tests/aceptacion/pasos/test_rubricas_del_so_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · Cada sección trae los SO del plan de su asignatura en orden ascendente (5 filas) | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · La lista coincide con los SO que las rutas 19 y 22 aceptan (6 filas) | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · La lista sale en orden ascendente aunque el plan se haya cargado en desorden | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · La lista une los SO de todas las carreras del plan | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · La ruta 17 sigue sin armar libros ni escribir archivos | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · Las claves de cada sección son las de hoy más so | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · Una asignatura sin plan trae una lista vacía | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-317 | `so_en_el_avance.feature` · Una sección sin carga trae los SO de su asignatura | `tests/aceptacion/pasos/test_so_en_el_avance_feature.py` (pytest-bdd) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Con R-17 provisionales P7 sigue avisando que el provisional se borra a mano | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Con la cabecera X-ABET-R18 en INCLUIDO P7 no muestra el aviso del R-18 | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa · título enmendado el 2026-12-15, ver «Enmienda del 2026-12-15 de J-196» |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · El botón del SO descarga su .zip con su nombre y solo él queda en espera | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · El humo descarga desde P7 los dos .zip de un curso de dos SO | `ABET-ULIMA-Front/e2e/humo_zip_por_so.spec.ts` (Playwright) | pasa en el humo local |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · El nombre de la cabecera que no cumple la lista cerrada no se usa y el respaldo lleva el SO (7 filas) | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · El profesor no ve los botones por SO | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · La ayuda nueva no dice que la carpeta lleva el nombre del .zip | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · P7 dice en qué carpeta se sube cada .zip | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Sin el campo so o con una lista vacía queda el botón de hoy (2 filas) | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Un 409, un 413 o un 422 de la ruta 19 se muestra con su detalle y no guarda ningún archivo (3 filas) | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Un curso de dos SO trae un botón por SO y no el botón del curso | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Un curso de un solo SO trae un solo botón por SO | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Un curso sin R-17 listo no ofrece ningún botón | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Una cabecera X-ABET-R18 distinta de INCLUIDO muestra el aviso del R-18 junto al botón (3 filas) | `ABET-ULIMA-Front/tests/spec024/zip_por_so_en_p7.test.tsx` (Vitest) | pasa · título enmendado el 2026-12-15, ver «Enmienda del 2026-12-15 de J-196» |
| US-319 | `enlace_r17_por_so.feature` · El clic en el enlace de un SO pide la ruta 7 con ese so | `ABET-ULIMA-Front/tests/spec024/enlace_r17_por_so.test.tsx` (Vitest) | pasa |
| US-319 | `enlace_r17_por_so.feature` · El respaldo del nombre del R-17 lleva el SO (4 filas) | `ABET-ULIMA-Front/tests/spec024/enlace_r17_por_so.test.tsx` (Vitest) | pasa |
| US-319 | `enlace_r17_por_so.feature` · Sin indicadores queda el enlace de hoy (2 filas) | `ABET-ULIMA-Front/tests/spec024/enlace_r17_por_so.test.tsx` (Vitest) | pasa |
| US-319 | `enlace_r17_por_so.feature` · Sin la declaración vigente no hay enlaces por SO | `ABET-ULIMA-Front/tests/spec024/enlace_r17_por_so.test.tsx` (Vitest) | pasa |
| US-319 | `enlace_r17_por_so.feature` · Una carga de dos SO muestra un enlace por SO | `ABET-ULIMA-Front/tests/spec024/enlace_r17_por_so.test.tsx` (Vitest) | pasa |
| US-319 | `enlace_r17_por_so.feature` · Una carga de un SO muestra el enlace de hoy | `ABET-ULIMA-Front/tests/spec024/enlace_r17_por_so.test.tsx` (Vitest) | pasa |

## Escenarios corregidos durante la implementación

Tres escenarios cambian con la nota «Corregido el 2026-12-15 en la implementación», porque decían algo que el código anterior a la 024 ya no cumplía.

- En `r17_por_so.feature`, M24:M26 resume todos los PI del libro, así que el R-17 de un SO no es igual celda por celda al completo. Con `so=2` da 6, 14 y 0,7, y sin `so` da 9, 21 y 0,7.
- En `r18_por_so.feature`, la Constancia lista «Nivel esperado del PI x» solo cuando el nivel es distinto de 3, como hoy.
- En `parametro_so.feature`, 9990 es un código de asignatura válido de cuatro cifras, así que el ejemplo de la asignatura mal formada pasa a 99900.

Los 87 escenarios llevan además `@corte1`, que exige `test_lectura_gherkin_es.py`, y cuatro escenarios de la spec 012 suman el comentario «(enmendado)» de T512.

## Decisiones del cierre

- AD-406. La ruta 13 ya traía `so` en cada indicador antes de la 024, así que P4 no distingue un Back 0.17.0 de uno nuevo. Si solo el Back volviera a la 0.17.0, P4 mostraría un enlace por SO que descarga el R-17 completo. Se acepta sin código nuevo, porque la publicación saca primero el Back, las Preview del Front leen el `develop` del Back y una vuelta atrás del Back a la 0.17.x se hace junto con la del Front a la 0.17.1. P7 no tiene el riesgo, porque el campo `so` de la ruta 17 es nuevo.
- La siembra de `--humo-024` es `scripts/sembrar_humo_024.py` y no un `.sql`, como decía FR-261. Las declaraciones del R-17 y del análisis se calculan con las ayudas de `tests/cargas_de_prueba.py`, que siguen la lógica de las rutas, y un `.sql` a mano se desviaría de ella.
- FR-241 se cumple con la regla del R-17, que lista los PI del plan de la carrera de la sección. Una sección queda fuera del .zip de un SO solo si el plan de su carrera no mide ese SO. Un export con solo 5.1 en una carrera que mide el SO 2 no se omite y lleva `SIN_EVIDENCIA`, como el R-17 completo.
- Un SO que solo aporta otra carrera del plan aparece en la ruta 17 por AD-400. La ruta 22 responde 422 «El curso no mide el SO {n} en el periodo.», y la ruta 19 responde el 409 de hoy, porque ninguna sección entra al .zip.
- Si el R-18 de un SO quedara vacío, la ruta 19 entrega el .zip sin la carpeta del R-18 y sin la cabecera `X-ABET-R18`, y el registro dice `r18=-`. El caso no se alcanza con datos reales, porque una sección que entra al .zip siempre trae PI del SO, y ningún código de FR-248 lo nombra.

## Prueba en Staging (T580)

El 2026-12-15 a las 14:41, en Blackboard Staging (Learn 4001.9, Colección de contenido de Pro_ABET_C01), los dos .zip que
el humo `humo_zip_por_so` descarga desde P7, «999001 CURSO DE PRUEBA R-18 (SO 4).zip» (117356 bytes) y «… (SO 5).zip»
(117091 bytes), se suben con «Cargar y descomprimir» (UTF-8) en `Prueba D por SO/SO4/999001 CURSO DE PRUEBA R-18` y en
`…/SO5/…`. Blackboard responde «Correcto: Elemento añadido.» y PROPFIND muestra en cada SO las siete carpetas con su
archivo (tres R-17, el R-18, la rúbrica y los dos `LEAME.txt`), con el mismo tamaño en bytes que su entrada del .zip, de
los 14 archivos. El SHA-256 queda sin comparar, porque la descarga desde la página de Blackboard falla con «Failed to
fetch». El detalle y las capturas están fuera de git, en `Entregables/prueba_zip_staging/por_so/resultado_por_so.md`.

## Lo que queda abierto

- D-120 para Claudia León, que son los `LEAME.txt` de la encuesta y del plan de mejora.
- D-118, D-119 y D-121 quedaron cerradas el 2026-12-15 por decisión de Jefferson, con los nombres de carpeta que ya usa el código, la rúbrica general del sistema en «Rúbricas» y la coordinación del curso como quien sube el R-17 de cada sección. US-319 sigue como descarga en P4 (sección «Cierre del 2026-12-15 de D-118, D-119 y D-121» de `spec.md`).

## Escenarios sin prueba hallada

Ninguno. El guion encontró prueba y resultado para los 87 escenarios.

## Enmienda del 2026-12-15 de J-196

Ante la pregunta de si le servía un .zip por SO solo con los R-17 mientras no hay análisis, Jefferson respondió el 2026-12-15 «No, es necesario declarar». La enmienda cambia US-315 y US-318 en sitio (FR-263 a FR-272, SC-155, AD-407 a AD-413). El Back está en `feat/024-zip-exige-r18` desde `develop` cd326be, y el Front en la rama del mismo nombre, con el contrato del PR #161 (fusionado a las 22:40) y el código del PR #162.

### Corridas de la enmienda

| Comando | Resultado |
| --- | --- |
| `uv run --frozen --no-build pytest -q -p no:cacheprovider tests/test_api_so_024.py` | 84 aprobadas. Las de FR-263 a FR-268 se vieron fallar contra cd326be antes del código. |
| Los pasos de `zip_por_so_r18` y `r18_por_so` | 32 aprobadas. |
| Los pasos de `zip_por_so` y `rubricas_del_so` con `tests/test_lectura_gherkin_es.py` (subagente implementador) | 669 aprobadas. Los escenarios que esperan un .zip fallan si se quita la línea que declara el análisis. |
| `ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider` (suite entera del Back) | 5348 aprobadas y 20 omitidas en 947 s, con el Front de la rama. La corrida anterior dio 1 fallo en `test_cumplimiento_md_esta_al_dia_con_el_front_real`, que se explica en las decisiones de la implementación. |
| `tests/test_frases_retiradas.py` con `ABET_FRONT_RAIZ` en la rama del Front | 29 aprobadas. |
| `npx vitest run` y `npm run build` del Front (422fc91, con los dos arreglos de la revisión) | 115 archivos, 1608 aprobadas y 1 pendiente, y la compilación sin errores. `tests/spec024` da 94 aprobadas. |
| Humos con Playwright | Con la API local de la rama (`scripts/api_local.sh --sin-https`) y el Front 422fc91, `humo_zip_sin_declarar.spec.ts` con `HUMO_024_SIN_DECLARAR=1` y `--humo-024` da 1 aprobada, `humo_zip_por_so.spec.ts` con `--humo-024` da 1 aprobada y `humo_zip.spec.ts` con `--quimica` da 5 aprobadas. Las capturas quedan en `notas_spec024/humo/`, fuera de git. |
| Revisión de Codex del código, solo lectura | Sin hallazgos en el Back. Dos casos menores en el Front, corregidos en 422fc91 con su prueba vista fallar antes del arreglo: un 413 con `SIN_DECLARAR` mostraba el botón hacia P12, contra FR-269, y un 200 sin INCLUIDO con el cuerpo cortado perdía el texto de FR-270. |

### Escenario, prueba y resultado de la enmienda

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-313 | `zip_por_so.feature` · Con cargas de dos carreras el .zip del SO no sale y la cabecera dice VARIAS_CARRERAS | `tests/aceptacion/pasos/test_zip_por_so_feature.py` (pytest-bdd) | pasa |
| US-315 | `zip_por_so_r18.feature` · Sin R-18 posible el .zip del SO no sale y la respuesta dice el motivo y el código (4 filas) | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa |
| US-315 | `zip_por_so_r18.feature` · Una sección omitida por su R-17 pendiente detiene el .zip aunque las incluidas estén completas | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa |
| US-315 | `zip_por_so_r18.feature` · El registro de un .zip entregado dice r18=INCLUIDO | `tests/aceptacion/pasos/test_zip_por_so_r18_feature.py` (pytest-bdd) | pasa |
| US-315 | FR-263 con `MAS_DE_44`, `MAS_DE_SEIS_PI` y `VARIAS_CARRERAS` simulados, la precedencia de dos motivos y el borrador sin declarar, FR-264 a FR-268 | `tests/test_api_so_024.py` (`test_fr_263_*` a `test_fr_268_*`) | pasa |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Un rechazo del R-18 muestra su motivo y, si falta declarar, ofrece ver el R-18 del curso (4 filas) | `ABET-ULIMA-Front/tests/spec024/zip_exige_r18_en_p7.test.tsx` (Vitest) | pasa · título enmendado el 2026-12-18, ver «Enmienda del 2026-12-18 de la spec 025» |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · «Ver el R-18 del curso» abre P12 del curso con el periodo de P7 y se usa con el teclado | `ABET-ULIMA-Front/tests/spec024/zip_exige_r18_en_p7.test.tsx` (Vitest) | pasa · título enmendado el 2026-12-18, ver «Enmienda del 2026-12-18 de la spec 025» |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · Con so P7 guarda solo un 200 con la cabecera X-ABET-R18 en INCLUIDO (3 filas) | `ABET-ULIMA-Front/tests/spec024/zip_exige_r18_en_p7.test.tsx` (Vitest), la fila INCLUIDO en «Un 200 con X-ABET-R18 en INCLUIDO se guarda sin error ni botón» | pasa · título enmendado el 2026-12-18, ver «Enmienda del 2026-12-18 de la spec 025» |
| US-318 | `pantalla_zip_por_so_en_p7.feature` · El humo con el análisis sin declarar muestra el rechazo y lleva a P12 | `ABET-ULIMA-Front/e2e/humo_zip_sin_declarar.spec.ts` (Playwright) | pasa |

Los escenarios de `zip_por_so.feature` y `rubricas_del_so.feature` que esperan un .zip conservan su título y suman el paso «que "<correo>" declaró el análisis de <asignatura> en <periodo>», y 5643 publica la 701 a la 704 para que su R-18 se pueda armar.

### Decisiones de la implementación

- El humo de Química, `e2e/humo_zip.spec.ts`, no estaba en la enmienda. Deja a la 703 y la 704 sin carga, así que con la regla nueva el .zip del SO 6 se rechaza con `R17_PENDIENTES`. Desde la 0.19.0 comprueba en P7 ese rechazo, sin archivo guardado y sin el botón hacia P12, y que la ruta 7 entrega el R-17 de la 701 y la 702 con el SO 6 (FR-268). Las entradas del .zip de 5643 con sus cuatro secciones las prueba `zip_por_so.feature`, y las de un .zip con R-18, `e2e/humo_zip_por_so.spec.ts`.
- La guía de Química no cita entre comillas latinas el prefijo «El .zip del SO N necesita el R-18 del curso.», porque el cotejo de citas del Front no lo halla con un número en `src/` ni en el contrato. Lo describe, y cita los dos motivos de la ruta 22 que el contrato trae.
- Las líneas **Prueba** de BR-R17-15 y BR-R18-37 citaban cinco títulos de escenario que la enmienda cambió, y `test_cumplimiento_md_esta_al_dia_con_el_front_real` falló en la suite. Se pusieron los títulos nuevos y se regeneró `specs/008-ciclo-quimica-industrial/cumplimiento.md`, donde BR-R18-37 vuelve a 9 escenarios y BR-R17-15 pasa de 47 a 48.
- La última decisión del cierre, que entregaba el .zip sin la carpeta del R-18 y sin cabecera cuando el R-18 del SO quedaba vacío, cambia con FR-265, que responde el 422 «El curso no mide el SO {n} en el periodo.» sin cabecera.

### Publicación de la 0.19.0

El Back entró a `develop` con el PR #176 (fccaabf, fusionado a las 23:39) y el Front con el PR #162 (e4821e7, a las 23:39), después del contrato del PR #161, como pide AD-403. `herramientas_neon/publicar_0190.sh main` fusionó el PR #177 del Back de `develop` a `main` a las 23:57 (eee119e, tag y Release `v0.19.0` a las 23:58) y el PR #163 del Front a las 23:58 (2908d0d, Release `v0.19.0`), y los dos quedaron en Production a las 23:58, sin migración.

| Comprobación en Production | Resultado |
| --- | --- |
| `herramientas_neon/comprobar_produccion_sin_claves.sh "debe estar declarado antes de descargarlo"` | Sale con 0. Los alias del Back y del Front sirven `main` (eee119e y 2908d0d), el JS publicado trae la frase de FR-271, las rutas 26 y 27 dan 410 sin cookies y con no-store, y las cabeceras del Front siguen. |
| `GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4` sin cookie | 401. El rechazo con una sesión real no se comprobó en Production, porque pide una contraseña que escribe Jefferson. Lo cubren el humo de SC-155 y `tests/test_api_so_024.py`. |

## Enmienda del 2026-12-18 de la spec 025

La enmienda del 2026-12-18 de la spec 025 (US-382, FR-347, AD-476 y J-215) suma un botón fijo «Ver el R-18 del curso» en la cabecera de cada tarjeta de curso de P7 y retira el que salía bajo el error del .zip por SO con `SIN_DECLARAR` o `DESACTUALIZADO`, para que la tarjeta no traiga dos botones al mismo destino. La salida del error es el botón de la cabecera de la misma tarjeta, y el `detail` del Back no cambia. La spec 024 recibe líneas fechadas en US-318, FR-269, FR-270 y SC-155, y AD-413 queda sustituida por AD-476 sin reescribir su fila.

| Título anterior | Título vigente | Prueba | Resultado |
| --- | --- | --- | --- |
| Un rechazo del R-18 muestra su motivo y, si falta declarar, ofrece ver el R-18 del curso (4 filas) | Con so el rechazo del R-18 muestra su motivo y la tarjeta conserva un solo botón al R-18 del curso | `ABET-ULIMA-Front/tests/spec024/zip_exige_r18_en_p7.test.tsx` (Vitest) | pasa el 2026-12-18 (13 de 13 del archivo) |
| «Ver el R-18 del curso» abre P12 del curso con el periodo de P7 y se usa con el teclado | Tras un rechazo sin declarar la salida al R-18 es el botón de la cabecera de la tarjeta y se usa con el teclado | `ABET-ULIMA-Front/tests/spec024/zip_exige_r18_en_p7.test.tsx` (Vitest) | pasa el 2026-12-18 (13 de 13 del archivo) |
| Con so P7 guarda solo un 200 con la cabecera X-ABET-R18 en INCLUIDO (3 filas) | Con so P7 guarda solo un 200 con INCLUIDO y no suma un segundo botón al R-18 del curso | `ABET-ULIMA-Front/tests/spec024/zip_exige_r18_en_p7.test.tsx` (Vitest) | pasa el 2026-12-18 (13 de 13 del archivo) |

El escenario de los errores de la ruta 22 y el humo «El humo con el análisis sin declarar muestra el rechazo y lleva a P12» conservan su título y cambian solo sus pasos. Sus resultados de la corrida de entonces siguen en la matriz, y la corrida de la enmienda la anota T959 de la spec 025 en esta sección.

Corrida de la enmienda, el 2026-12-18 en la Mac, con las copias de trabajo `feat/025-acceso-al-r18` del Front y `docs/025-acceso-al-r18` del Back.

- `npx vitest run tests/spec024/zip_exige_r18_en_p7.test.tsx` da 13 de 13, y `npm test` da 135 archivos y 2155 pruebas que pasan, con 1 todo.
- `HUMO_024_SIN_DECLARAR=1 bash scripts/api_local.sh --sin-https --humo-024` y `npx playwright test e2e/humo_zip_sin_declarar.spec.ts --project=otros` dan 1 de 1. La tarjeta trae un solo «Ver el R-18 del curso», el de su cabecera, con la descripción del curso.
- `bash scripts/api_local.sh --sin-https --humo-024` y `npx playwright test e2e/humo_zip_por_so.spec.ts --project=otros` dan 1 de 1, con los dos .zip de 7 entradas y la cabecera `X-ABET-R18` en `INCLUIDO`.
- `bash scripts/api_local.sh --sin-https --quimica` y `npx playwright test e2e/humo_zip.spec.ts --project=otros` dan 5 de 5, con los exports de `scripts/generar_exports_desde_maestra.py` sobre una tabla inventada en una carpeta temporal fuera de git.

## Enmienda del 2026-12-19 de la spec 025

La entrega 2 de la spec 025 (FR-302, AD-483 y la tabla `abet.descarga` de V1_24) anota cada descarga del R-18 en la misma transacción de la ruta 22, que pasa de REPEATABLE READ y READ ONLY a REPEATABLE READ de lectura y escritura. El estado del curso, la vigencia del análisis y el libro siguen saliendo de una sola instantánea, y las cinco tablas de V1_19 y `abet.mejora_declaracion` siguen sin cambios. El escenario de US-314 que exigía solo lectura cambia de título y de paso, así que su fila de la matriz queda como historia de su corrida y la reemplaza la de esta tabla. El .zip de la ruta 19 no anota descargas y sigue de solo lectura.

| Título anterior | Título vigente | Prueba | Resultado |
| --- | --- | --- | --- |
| La ruta 22 con so es de solo lectura | La ruta 22 con so no cambia el análisis del curso | `tests/aceptacion/pasos/test_r18_por_so_feature.py` (pytest-bdd) | pasa |

En la misma entrega, `r17` de la ruta 4 suma `declarada` y `descargado` al final (FR-304 y FR-351), así que el paso «Entonces cada sección trae solo las claves seccion_id, asignatura, numero, etapa, carga_id, r17 y so…» de «Las claves de cada sección son las de hoy más so» (US-317) cierra ahora con «y r17 trae solo listo, motivo, provisional, declarada y descargado». El título no cambia, la fila de US-317 de la matriz sigue con su prueba, `tests/aceptacion/pasos/test_so_en_el_avance_feature.py`, y el resultado con el paso nuevo es «pasa».

Corrida del 2026-12-19. El resultado sale de la suite entera del Back con `ABET_FRONT_RAIZ=<Front>` (6119 aprobadas y 20 omitidas en 1894,32 s, sobre e8042ca de `feat/025-entrega2` con este cambio), las dos sin fallas.
