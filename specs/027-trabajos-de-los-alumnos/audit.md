# Auditoría de las historias de la spec 027, «Trabajos de los alumnos»

Este archivo cruza cada escenario de la spec 027 (US-362 a US-380) con su prueba y su resultado. Los 19 archivos `.feature` contienen 131 escenarios, que con las filas de sus esquemas suman 153 casos. El código está en `develop` desde el 2026-12-18 a las 20:38, con el Back en e2ee6bf (PR #192 de la spec y PR #193 del código) y el Front en 9fc0010 (PR #176 del contrato y PR #177 del código), fusionados en el orden de AD-468 con `--match-head-commit` y el check `pruebas` en verde sobre la cabeza de cada PR. El árbol de e2ee6bf es el de 24caf55, la cabeza del PR #193, y el de 9fc0010 es el de 70114b2, la del PR #177, así que las corridas de esas dos cabezas valen para `develop`. Nada de la spec 027 está en `main` ni en Production, y la base principal de Neon sigue en Flyway 1.21.

## Corridas del 2026-12-18

| Comando | Resultado |
| --- | --- |
| `ABET_FRONT_RAIZ=<Front 70114b2> uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_trabajos_027_feature.py --cucumberjson=<informe>` en el Back de 24caf55 | 44 aprobadas en 21,93 s, que son los 38 escenarios de los cinco `.feature` del Back con las filas de sus esquemas. |
| Check `pruebas` de la CI en el PR #193 del Back (24caf55) y en el PR #177 del Front (70114b2) | Los dos en verde antes de fusionar, con GitGuardian, SonarCloud y Vercel también en verde. La CI del Front corre `npm run build`, `npm test` y `bash scripts/probar_preflight.sh`, y su corrida sobre `develop` (9fc0010) termina en verde a las 20:40. |
| `npx vitest run --reporter=json --outputFile=<informe>` del Front (70114b2) | 2299 aprobadas y 1 pendiente en 152 archivos, sin fallidas. |
| `URL_FRONT=http://localhost:5199 ABET_CLAVES_ARCHIVO=<archivo> npx playwright test e2e/humo_027.spec.ts --project=otros` contra `bash scripts/api_local.sh --sin-https --humo-024` del Back (T915) | 1 aprobada en 4,7 s. El profesor de la 901 llega a P14 desde P2, suelta un .pdf, un .docx, un .txt y un .zip armados en memoria, asigna con el teclado, guarda el avance y descarga el paquete, y la coordinación ve la línea de trabajos en P7. |
| El paquete del humo abierto en LibreOffice y en Excel para Mac (T916) | El paquete trae 8 entradas, `indice.csv` con BOM, punto y coma y 20 filas LIGADO, tres rúbricas de medición y una general. LibreOffice convierte las cuatro rúbricas sin error y Excel abre la de grupo. |
| El índice abierto en el Excel para Mac de Jefferson, región `es_PE`, a las 11:08 (J-213) | Con punto y coma, 8 columnas y 12 filas. Con coma, cada línea queda entera en la columna A. |
| `uv run --frozen --no-build python -I scripts/matriz_cumplimiento.py --front <Front> --comprobar` | 32 historias, 242 escenarios, 183 reglas, 10 escenarios pendientes con su razón y 0 huecos. |
| `bash herramientas_neon/migrar_023.sh develop 24caf55`, fuera del repo, desde `ssh windows-worker` (T931), de las 20:34 a las 20:36 | Respaldo cifrado de la rama develop antes de V1_23, Flyway 1.23, `abet_app` con permiso de lectura e inserción solo en lo que le corresponde, la plantilla general `Trabajo:true:LIBRE`, 0 revisiones y «RESULTADO: Q01 a Q14, Q16 a Q24, Q26 y Q27 devuelven 0 filas.». |
| `bash herramientas_neon/comprobar_preview_027.sh`, fuera del repo, contra el Preview de `develop`, a las 20:40 (registro `notas_spec027/humo/preview_develop_2040.log`) | Los dos alias sirven `develop` (e2ee6bf y 9fc0010). Sin cookie, las rutas 32, 33 y 17 responden 401 directo al Back y a través del Front, y el JS publicado trae «Trabajos de los alumnos», «Descargar los trabajos ordenados» y «Guardar el avance». No entra con ninguna cuenta ni escribe en Neon (DA-12 de la spec 025). |
| Revisiones de código de Codex (gpt-6.2-sol, informes `codex-1` a `codex-3`) y de OpenCode (`opencode-1`), en solo lectura, en `notas_spec027/revisiones/`, fuera de git | Sus hallazgos se arreglan en las entradas de `MEMORIA.md` del 2026-12-18 a las 11:28 (Back) y a las 11:30 y 11:34 (Front), con pruebas nuevas y mutantes que fallan donde deben. |

## Escenario, prueba y resultado

Los 38 escenarios del Back quedan enlazados en `tests/aceptacion/pasos/test_trabajos_027_feature.py`, y su resultado sale del informe de Cucumber de esa corrida. Cada uno de los 93 escenarios con `@delegado_a_vitest` tiene en `tests/spec027/` del Front una prueba con su título exacto, 87 con una sola prueba y 6 esquemas con una prueba por fila, cuyo título suma entre paréntesis el valor de la fila. El resultado sale del informe JSON de Vitest. La tabla la arma `notas_spec027/herramientas/audit_027.py`, fuera de git, que exige que cada prueba enlazada exista en la corrida y da «pasa» solo si todas pasan.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-362 | `ruta_32_de_los_evaluados.feature` · El profesor recibe sus 11 evaluados en el orden del R-17 y sin los 2 rechazados | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · El nivel de cada evaluado es el de su R-17 | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · La coordinación que dicta la sección recibe la lista | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · Sin la sección a su cargo la ruta 32 responde 403 (2 filas) | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · La sección sin carga publicada responde 409 | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · La respuesta trae solo las claves de su lista cerrada y la plantilla vigente | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · El registro anota la lectura sin ningún código | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · Cada PI trae su descripción, su instrumento y sus descriptores de la rúbrica general | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-362 | `ruta_32_de_los_evaluados.feature` · Un PI sin estadío en la malla trae estadio null | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-363 | `quien_cuenta_como_evaluado.feature` · Un alumno con nivel en 2 de 3 PI es evaluado y su tercer nivel va vacío | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-363 | `quien_cuenta_como_evaluado.feature` · Un alumno sin ningún CALIFICADO no es evaluado | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-363 | `quien_cuenta_como_evaluado.feature` · Con la regla 3 los evaluados son todos los aceptados | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-363 | `quien_cuenta_como_evaluado.feature` · Una carga sin evaluados responde 200 con la lista vacía | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-363 | `quien_cuenta_como_evaluado.feature` · La cuenta de la función de evaluados es la de Q27 | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · Un curso sin plantilla usa la general | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · Un curso con plantilla propia en el periodo usa la suya en su orden | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · La plantilla del curso sin periodo vale para todos sus periodos | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · La versión más alta de la plantilla manda | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · Una pieza con un tipo fuera de la lista se rechaza al cargarla | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · Una pieza con un nombre de ocho cifras se rechaza | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · Una pieza cuyo nombre empieza con Rubrica se rechaza | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-364 | `plantilla_del_curso.feature` · El rol de la aplicación no escribe plantillas | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · Guardar 11 de 11 deja la revisión con su fecha, sus cuentas y su usuario | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · El servidor calcula los evaluados y si la revisión está completa | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · Una pieza obligatoria sin cubrir a todos deja la revisión incompleta | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · Un cuerpo fuera de la lista cerrada da 422 y no guarda nada (6 filas) | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · Una carga que dejó de ser la publicada da 409 con reemplazada_por | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · Una plantilla cambiada da 409 | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · Una sección sin evaluados da 409 | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · La coordinación sin fila en la sección recibe 403 | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-365 | `ruta_33_guardar_el_avance.feature` · La respuesta y el registro no traen ningún código | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-366 | `trabajos_en_la_ruta_17.feature` · Una sección sin carga publicada lleva trabajos nulo | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-366 | `trabajos_en_la_ruta_17.feature` · Una sección publicada sin revisión dice SIN_REVISAR con sus evaluados | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-366 | `trabajos_en_la_ruta_17.feature` · La última revisión manda | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-366 | `trabajos_en_la_ruta_17.feature` · Un reemplazo de la carga deja REVISAR_DE_NUEVO | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-366 | `trabajos_en_la_ruta_17.feature` · Una plantilla nueva deja REVISAR_DE_NUEVO | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-366 | `trabajos_en_la_ruta_17.feature` · Las claves de cada sección son las de hoy más trabajos | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-366 | `trabajos_en_la_ruta_17.feature` · La respuesta de la ruta 17 no trae códigos | `tests/aceptacion/pasos/test_trabajos_027_feature.py` (pytest-bdd) | pasa |
| US-367 | `trabajos_en_el_avance.feature` · Cada estado de los trabajos tiene su texto en P7 (4 filas) | `ABET-ULIMA-Front/tests/spec027/trabajos_en_el_avance.test.tsx` (Vitest, una prueba por fila, 4) | pasa |
| US-367 | `trabajos_en_el_avance.feature` · La sección sin carga publicada no lleva línea de trabajos | `ABET-ULIMA-Front/tests/spec027/trabajos_en_el_avance.test.tsx` (Vitest) | pasa |
| US-367 | `trabajos_en_el_avance.feature` · Un Back sin el campo trabajos no rompe la lista | `ABET-ULIMA-Front/tests/spec027/trabajos_en_el_avance.test.tsx` (Vitest) | pasa |
| US-367 | `trabajos_en_el_avance.feature` · El texto de los trabajos no depende solo del color | `ABET-ULIMA-Front/tests/spec027/trabajos_en_el_avance.test.tsx` (Vitest) | pasa |
| US-368 | `entrada_a_trabajos.feature` · El botón aparece solo con carga publicada y puede_subir (3 filas) | `ABET-ULIMA-Front/tests/spec027/entrada_a_trabajos.test.tsx` (Vitest, una prueba por fila, 3) | pasa |
| US-368 | `entrada_a_trabajos.feature` · La dirección abre P14 de esa sección | `ABET-ULIMA-Front/tests/spec027/entrada_a_trabajos.test.tsx` (Vitest) | pasa |
| US-368 | `entrada_a_trabajos.feature` · La espera se anuncia mientras la ruta 32 no responde | `ABET-ULIMA-Front/tests/spec027/entrada_a_trabajos.test.tsx` (Vitest) | pasa |
| US-368 | `entrada_a_trabajos.feature` · El 409 dice que falta publicar el export | `ABET-ULIMA-Front/tests/spec027/entrada_a_trabajos.test.tsx` (Vitest) | pasa |
| US-368 | `entrada_a_trabajos.feature` · Un 403 dice que la sección no está a su cargo | `ABET-ULIMA-Front/tests/spec027/entrada_a_trabajos.test.tsx` (Vitest) | pasa |
| US-368 | `entrada_a_trabajos.feature` · Un error de red se anuncia como alerta | `ABET-ULIMA-Front/tests/spec027/entrada_a_trabajos.test.tsx` (Vitest) | pasa |
| US-368 | `entrada_a_trabajos.feature` · El Camino de 4 pasos sigue con 4 pasos | `ABET-ULIMA-Front/tests/spec027/entrada_a_trabajos.test.tsx` (Vitest) | pasa |
| US-369 | `archivos_sueltos.feature` · Los archivos elegidos se listan con su huella abreviada | `ABET-ULIMA-Front/tests/spec027/archivos_sueltos.test.tsx` (Vitest) | pasa |
| US-369 | `archivos_sueltos.feature` · El nombre original nunca se muestra entero | `ABET-ULIMA-Front/tests/spec027/archivos_sueltos.test.tsx` (Vitest) | pasa |
| US-369 | `archivos_sueltos.feature` · El mismo archivo elegido dos veces se lista una vez | `ABET-ULIMA-Front/tests/spec027/archivos_sueltos.test.tsx` (Vitest) | pasa |
| US-369 | `archivos_sueltos.feature` · Un archivo de más de 100 MB se rechaza antes de leerlo | `ABET-ULIMA-Front/tests/spec027/archivos_sueltos.test.tsx` (Vitest) | pasa |
| US-369 | `archivos_sueltos.feature` · Un archivo que no se puede leer se anuncia y los demás siguen | `ABET-ULIMA-Front/tests/spec027/archivos_sueltos.test.tsx` (Vitest) | pasa |
| US-369 | `archivos_sueltos.feature` · Un navegador sin crypto.subtle lo dice como alerta | `ABET-ULIMA-Front/tests/spec027/archivos_sueltos.test.tsx` (Vitest) | pasa |
| US-369 | `archivos_sueltos.feature` · Ninguna petición lleva bytes de un archivo | `ABET-ULIMA-Front/tests/spec027/archivos_sueltos.test.tsx` (Vitest) | pasa |
| US-370 | `zip_de_blackboard.feature` · Un zip con carpetas se lista archivo por archivo | `ABET-ULIMA-Front/tests/spec027/zip_de_blackboard.test.tsx` (Vitest) | pasa |
| US-370 | `zip_de_blackboard.feature` · Los nombres en UTF-8 y en cp437 se leen | `ABET-ULIMA-Front/tests/spec027/zip_de_blackboard.test.tsx` (Vitest) | pasa |
| US-370 | `zip_de_blackboard.feature` · Un ZIP64 se lee | `ABET-ULIMA-Front/tests/spec027/zip_de_blackboard.test.tsx` (Vitest) | pasa |
| US-370 | `zip_de_blackboard.feature` · Una entrada que no se puede leer se rechaza con su motivo (4 filas) | `ABET-ULIMA-Front/tests/spec027/zip_de_blackboard.test.tsx` (Vitest, una prueba por fila, 4) | pasa |
| US-370 | `zip_de_blackboard.feature` · Un zip dentro de un zip se lista como un archivo | `ABET-ULIMA-Front/tests/spec027/zip_de_blackboard.test.tsx` (Vitest) | pasa |
| US-370 | `zip_de_blackboard.feature` · Un zip dañado se anuncia como alerta | `ABET-ULIMA-Front/tests/spec027/zip_de_blackboard.test.tsx` (Vitest) | pasa |
| US-371 | `de_quien_es_cada_archivo.feature` · Un archivo queda ligado a los 5 integrantes de su grupo | `ABET-ULIMA-Front/tests/spec027/de_quien_es_cada_archivo.test.tsx` (Vitest) | pasa |
| US-371 | `de_quien_es_cada_archivo.feature` · Un archivo queda ligado a un solo alumno | `ABET-ULIMA-Front/tests/spec027/de_quien_es_cada_archivo.test.tsx` (Vitest) | pasa |
| US-371 | `de_quien_es_cada_archivo.feature` · Cada archivo elige una pieza de la plantilla | `ABET-ULIMA-Front/tests/spec027/de_quien_es_cada_archivo.test.tsx` (Vitest) | pasa |
| US-371 | `de_quien_es_cada_archivo.feature` · Un no evaluado no aparece para elegir | `ABET-ULIMA-Front/tests/spec027/de_quien_es_cada_archivo.test.tsx` (Vitest) | pasa |
| US-371 | `de_quien_es_cada_archivo.feature` · Quitar un código lo deja sin trabajo | `ABET-ULIMA-Front/tests/spec027/de_quien_es_cada_archivo.test.tsx` (Vitest) | pasa |
| US-371 | `de_quien_es_cada_archivo.feature` · La asignación no se guarda en el navegador ni en el servidor | `ABET-ULIMA-Front/tests/spec027/de_quien_es_cada_archivo.test.tsx` (Vitest) | pasa |
| US-372 | `numero_de_grupo.feature` · Los grupos se numeran por su menor código | `ABET-ULIMA-Front/tests/spec027/numero_de_grupo.test.tsx` (Vitest) | pasa |
| US-372 | `numero_de_grupo.feature` · El informe y la bitácora del mismo grupo comparten número | `ABET-ULIMA-Front/tests/spec027/numero_de_grupo.test.tsx` (Vitest) | pasa |
| US-372 | `numero_de_grupo.feature` · Un archivo de un solo alumno se nombra por su código y su grupo queda vacío | `ABET-ULIMA-Front/tests/spec027/numero_de_grupo.test.tsx` (Vitest) | pasa |
| US-372 | `numero_de_grupo.feature` · Dos archivos de la misma pieza y el mismo grupo llevan el sufijo _2 | `ABET-ULIMA-Front/tests/spec027/numero_de_grupo.test.tsx` (Vitest) | pasa |
| US-372 | `numero_de_grupo.feature` · La extensión va en minúsculas | `ABET-ULIMA-Front/tests/spec027/numero_de_grupo.test.tsx` (Vitest) | pasa |
| US-373 | `quien_falta.feature` · La cuenta dice cuántos evaluados tienen su trabajo | `ABET-ULIMA-Front/tests/spec027/quien_falta.test.tsx` (Vitest) | pasa |
| US-373 | `quien_falta.feature` · El aviso nombra a quien falta (2 filas) | `ABET-ULIMA-Front/tests/spec027/quien_falta.test.tsx` (Vitest, una prueba por fila, 2) | pasa |
| US-373 | `quien_falta.feature` · Con todos y las piezas obligatorias el estado es Completo | `ABET-ULIMA-Front/tests/spec027/quien_falta.test.tsx` (Vitest) | pasa |
| US-373 | `quien_falta.feature` · Una pieza obligatoria sin cubrir deja Incompleto aunque todos estén ligados | `ABET-ULIMA-Front/tests/spec027/quien_falta.test.tsx` (Vitest) | pasa |
| US-373 | `quien_falta.feature` · La pieza no obligatoria no cambia el estado | `ABET-ULIMA-Front/tests/spec027/quien_falta.test.tsx` (Vitest) | pasa |
| US-373 | `quien_falta.feature` · La pantalla nunca dice revisado | `ABET-ULIMA-Front/tests/spec027/quien_falta.test.tsx` (Vitest) | pasa |
| US-373 | `quien_falta.feature` · Una sección sin evaluados no ofrece descargar ni guardar | `ABET-ULIMA-Front/tests/spec027/quien_falta.test.tsx` (Vitest) | pasa |
| US-374 | `avisos_de_coherencia.feature` · Una pieza por alumno con varios códigos avisa | `ABET-ULIMA-Front/tests/spec027/avisos_de_coherencia.test.tsx` (Vitest) | pasa |
| US-374 | `avisos_de_coherencia.feature` · Una pieza por grupo con un solo código se acepta | `ABET-ULIMA-Front/tests/spec027/avisos_de_coherencia.test.tsx` (Vitest) | pasa |
| US-374 | `avisos_de_coherencia.feature` · Un código en dos archivos de la misma pieza avisa | `ABET-ULIMA-Front/tests/spec027/avisos_de_coherencia.test.tsx` (Vitest) | pasa |
| US-374 | `avisos_de_coherencia.feature` · Un tipo que la pieza no pide avisa | `ABET-ULIMA-Front/tests/spec027/avisos_de_coherencia.test.tsx` (Vitest) | pasa |
| US-374 | `avisos_de_coherencia.feature` · Integrantes distintos entre piezas avisan | `ABET-ULIMA-Front/tests/spec027/avisos_de_coherencia.test.tsx` (Vitest) | pasa |
| US-374 | `avisos_de_coherencia.feature` · Ningún aviso impide descargar | `ABET-ULIMA-Front/tests/spec027/avisos_de_coherencia.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · El índice empieza con el BOM de UTF-8 | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · Trae una fila por evaluado con sus columnas en orden | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · El nivel de cada alumno es el de la ruta 32 y un nivel sin CALIFICADO va vacío | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · El evaluado sin archivo va como SIN_TRABAJO | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · Cada fila lleva la sección y la carga | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · Del código se llega al archivo y al nivel | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · Después del BOM el índice trae solo caracteres ASCII | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-375 | `indice_csv.feature` · Cada fila nombra la rúbrica de medición de su trabajo, sin huella | `ABET-ULIMA-Front/tests/spec027/indice_csv.test.tsx` (Vitest) | pasa |
| US-376 | `paquete_ordenado.feature` · El paquete trae un archivo por pieza y trabajo con su nombre fijo y el índice | `ABET-ULIMA-Front/tests/spec027/paquete_ordenado.test.tsx` (Vitest) | pasa |
| US-376 | `paquete_ordenado.feature` · Un archivo que vino de un zip conserva su método y su CRC | `ABET-ULIMA-Front/tests/spec027/paquete_ordenado.test.tsx` (Vitest) | pasa |
| US-376 | `paquete_ordenado.feature` · Un archivo suelto va sin comprimir | `ABET-ULIMA-Front/tests/spec027/paquete_ordenado.test.tsx` (Vitest) | pasa |
| US-376 | `paquete_ordenado.feature` · Ningún nombre lleva el nombre original, una persona ni una nota | `ABET-ULIMA-Front/tests/spec027/paquete_ordenado.test.tsx` (Vitest) | pasa |
| US-376 | `paquete_ordenado.feature` · El paquete se arma sin ninguna petición | `ABET-ULIMA-Front/tests/spec027/paquete_ordenado.test.tsx` (Vitest) | pasa |
| US-376 | `paquete_ordenado.feature` · El evaluado sin trabajo no impide descargar | `ABET-ULIMA-Front/tests/spec027/paquete_ordenado.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Con los mismos archivos y el índice la asignación vuelve | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Un archivo cambiado queda sin asignar | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Un índice de otra sección se rechaza | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Un índice de una carga anterior avisa y no recupera | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Un índice vuelto a guardar por Excel se lee | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Un código que ya no es evaluado no vuelve | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Un código que Excel dejó en siete cifras se completa con ceros | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-377 | `recuperar_con_el_indice.feature` · Una rúbrica que arma el sistema no se recupera ni se cuenta | `ABET-ULIMA-Front/tests/spec027/recuperar_con_el_indice.test.tsx` (Vitest) | pasa |
| US-378 | `teclado_y_avisos.feature` · Los códigos se marcan con Tab y la barra espaciadora | `ABET-ULIMA-Front/tests/spec027/teclado_y_avisos.test.tsx` (Vitest) | pasa |
| US-378 | `teclado_y_avisos.feature` · La cuenta se anuncia como estado | `ABET-ULIMA-Front/tests/spec027/teclado_y_avisos.test.tsx` (Vitest) | pasa |
| US-378 | `teclado_y_avisos.feature` · Los rechazos y los errores se anuncian como alerta | `ABET-ULIMA-Front/tests/spec027/teclado_y_avisos.test.tsx` (Vitest) | pasa |
| US-378 | `teclado_y_avisos.feature` · Cada casilla nombra el código y el archivo abreviado | `ABET-ULIMA-Front/tests/spec027/teclado_y_avisos.test.tsx` (Vitest) | pasa |
| US-378 | `teclado_y_avisos.feature` · El foco se ve en cada control | `ABET-ULIMA-Front/tests/spec027/teclado_y_avisos.test.tsx` (Vitest) | pasa |
| US-379 | `aviso_antes_de_salir.feature` · Con asignaciones sin descargar el navegador pide confirmar | `ABET-ULIMA-Front/tests/spec027/aviso_antes_de_salir.test.tsx` (Vitest) | pasa |
| US-379 | `aviso_antes_de_salir.feature` · Después de descargar no pide nada | `ABET-ULIMA-Front/tests/spec027/aviso_antes_de_salir.test.tsx` (Vitest) | pasa |
| US-379 | `aviso_antes_de_salir.feature` · Un cambio después de descargar vuelve a pedir | `ABET-ULIMA-Front/tests/spec027/aviso_antes_de_salir.test.tsx` (Vitest) | pasa |
| US-379 | `aviso_antes_de_salir.feature` · Sin archivos no pide nada | `ABET-ULIMA-Front/tests/spec027/aviso_antes_de_salir.test.tsx` (Vitest) | pasa |
| US-379 | `aviso_antes_de_salir.feature` · La pantalla dice antes que lo asignado se pierde si no se descarga | `ABET-ULIMA-Front/tests/spec027/aviso_antes_de_salir.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Cada trabajo de grupo trae su rúbrica con el nivel del export | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Un trabajo de un solo alumno lleva su código en el nombre de la rúbrica | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Un nivel sin CALIFICADO va vacío en la rúbrica | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · La rúbrica de medición trae su cabecera y su tabla, sin nombres ni tipo | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Cada nivel va con el descriptor de su estadío (6 filas) | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest, una prueba por fila, 6) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Un PI sin estadío o sin descriptor de ese nivel deja vacío el descriptor | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · El paquete trae una sola rúbrica general con los descriptores aparte | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · La rúbrica general trae los cuatro niveles del estadío de cada PI (3 filas) | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest, una prueba por fila, 3) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Un PI sin estadío trae en la rúbrica general los niveles de la Base | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Un curso sin rúbrica general lo dice en todos sus PI | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Un dato del plan que falta deja su celda vacía | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Cada libro trae las partes y relaciones de un .xlsx y sus códigos como texto | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |
| US-380 | `rubrica_de_medicion.feature` · Un evaluado sin trabajo no aparece en ninguna rúbrica de medición | `ABET-ULIMA-Front/tests/spec027/rubrica_de_medicion.test.tsx` (Vitest) | pasa |

## Escenarios sin prueba hallada

Ninguno. El guion encuentra prueba y resultado para los 131 escenarios, y ninguno falla.

## Verificación de las specs vivas

BR-TRABAJOS-01 a BR-TRABAJOS-09 en `specs/features/trabajos/trabajos.spec.md` y el cambio del 2026-12-18 de BR-AVANCE-04 en `specs/features/avance/avance.spec.md` reciben su línea de Verification del 2026-12-18, con la corrida de pytest-bdd sobre 24caf55, el check `pruebas` de los PR #193 y #177, Vitest del Front sobre 70114b2, el humo de T915 y la migración de la rama develop de Neon. Las nueve reglas siguen marcadas como propuestas, porque D-123 a D-129 esperan la respuesta de Claudia León (T940).

## Lo que queda abierto

- D-123 a D-129 y J-211 a J-213 esperan a Claudia León y a Jefferson (T940). Si alguna cambia, su texto, su plantilla o su prueba cambian antes de T941.
- `develop` lleva la spec 027 sin la aprobación de Production, así que ninguna versión sale de `develop` a `main` hasta que Claudia León responda D-129. La versión 0.22.0 queda en `develop` sin tag ni Release.
- La base principal de Neon sigue en Flyway 1.21. V1_23 entra allí con T941, desde el Windows y solo con el pedido de Jefferson (SC-173).
- La entrega 2 de la spec 025 toma V1_24, porque `db/flyway.toml` tiene `outOfOrder = false` y `develop` ya tiene V1_23. Su V1_22 existe solo en sus documentos.
- La subida del paquete con «Cargar y descomprimir» en la Colección de contenido de Staging no se hizo, porque la sesión del navegador integrado venció a las 10:55. Los dos .zip de prueba esperan en `Entregables/prueba_zip_staging/trabajos_027/`.
- El humo del Preview es de solo lectura y no recorre P14 con una cuenta. Ese recorrido corre en local, contra el clúster desechable (T915).

## Nota del 2026-12-18 23:37: Staging, WebKit y la plantilla de Cálculo III

Esta sección no cambia las filas anteriores y actualiza lo que quedó abierto.

- La subida a Staging que la lista anterior daba por pendiente se hizo a las 21:15 del mismo día, cuando Jefferson volvió a iniciar la sesión del navegador integrado. «Cargar y descomprimir» armó en la Colección de contenido de Staging (Learn 4001.9) las subcarpetas de los dos .zip de prueba, el D de un nivel y el E de dos niveles con tildes y paréntesis, con nombres y tamaños iguales a los del .zip (`notas_evidencias/prueba_excel_y_staging_2026-12-18.md`, fuera de git). El servidor oficial de la universidad (Learn 4001.7), con su «Cargar paquete ZIP», no se probó.
- El humo de P14 pasa también con el WebKit de Playwright 1.64.1 en el Windows, y la memoria de la pestaña con un archivo de 99 MiB queda anotada en `plan.md`, en los riesgos. Safari de macOS sigue sin probarse.
- AD-475 carga la plantilla de Cálculo III (450046) en 2026-2, que Claudia León confirmó a las 09:49. Su guion y su prueba (T932) y su carga en la rama develop de Neon (T933) quedan pendientes en esta nota, y sus resultados entran en una nota posterior con la Verification de BR-TRABAJOS-03. D-124 queda abierta para PINS, Química Ambiental y los exámenes escaneados de Industrial, y cerrada para Cálculo III de Ambiental en 2026-2.

## Nota del 2026-12-19 00:43: la plantilla de Cálculo III en `develop` y en la rama develop de Neon

Esta sección no cambia las filas anteriores y registra los resultados de AD-475 que la nota del 2026-12-18 23:37 dejaba pendientes.

- T932 entra en `develop` con el PR #198, fusionado el 2026-12-19 a las 00:42 (847112e). `tests/test_plantilla_450046.py` da 4 aprobadas sobre 54c5079, después de fallar con un guion vacío y con un guion sin su bloque de control, y la CI del PR corre la suite completa con 6074 aprobadas y 22 omitidas. La Verification de BR-TRABAJOS-03 lo registra.
- T933 corre el guion de 847112e en la rama develop de Neon el 2026-12-19 a las 00:43, desde el Windows, con `herramientas_neon/cargar_plantilla_450046_develop.sh` (fuera de git). La lectura previa da la marca `abet.entorno=preview`, V1_23, una sola plantilla, la general, y 0 revisiones de las secciones de 450046 en 2026-2. La lectura posterior da dos plantillas, una de ellas de 450046, sigue en 0 revisiones y da como vigente de 450046 en 2026-2 la versión 1 del par con la sola pieza «Paper» (pdf, doc y docx, obligatoria, ALUMNO y sin tope). El guion informa 0 secciones que pasan a «Revisar de nuevo». La evidencia queda en `notas_spec027/neon/evidencia_t933_develop.jsonl`, fuera de git.
- La base principal de Neon sigue sin V1_23 y sin esta plantilla, que entran con T941, con la misma condición de 0 revisiones.

## Nota del 2026-12-19 09:26: la revisión de Codex del guion de la plantilla

Esta sección no cambia las filas anteriores y registra la revisión de solo lectura que Codex (gpt-6.3-astra) hizo del guion de T932, de su prueba y del ayudante de T933.

- El guion bloquea `abet.plantilla_trabajos` y `abet.pieza_plantilla` en SHARE ROW EXCLUSIVE hasta el COMMIT, porque antes otra sesión podía confirmar una versión 2 entre el bloque de control y el COMMIT, y el guion confirmaba una versión 1 que ya no mandaba. La prueba nueva deja a otra sesión con una versión 2 sin confirmar y exige que el guion la espere y termine sin escribir nada.
- El bloque compara los tipos con `tipos::text`, que conserva las dimensiones, porque `ck_pieza_plantilla_tipos` acepta `ARRAY[['pdf', 'doc', 'docx']]` y `array_to_string` lo aplanaba. La prueba nueva siembra esa pieza y exige que el guion se detenga sin escribir nada.
- La prueba de la versión mayor siembra una versión 2 con la misma pieza que el guion, así que solo `v_version <> 1` la detiene, y la primera corrida compara cada campo de la pieza y el xmin de cada fila, así que una segunda corrida que reescribe algo deja de pasar.
- Una lectura de la rama develop de Neon a las 09:26 da la pieza «Paper» con `array_ndims` 1 y cardinalidad 3, ninguna pieza con otra cantidad de dimensiones y 0 revisiones de 450046, así que la carga de T933 no necesita repetirse.
- Los dos riesgos del ayudante, una revisión que entra entre el control previo y la carga y un `NEON_HOST_DEVELOP` que apunte a otra rama con la misma marca, quedan para el ayudante de T941, que corre en la principal. Una revisión guardada con la plantilla general en ese momento pasa a «Revisar de nuevo», como prevé AD-458, y el guion la cuenta.
