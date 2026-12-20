# Auditoría de las historias de la spec 025, «Mi siguiente paso» (entrega 1)

Este archivo cruza cada escenario de la entrega 1 de la spec 025 (US-320 a US-334) con su prueba y su resultado. Los 15 archivos `.feature` de la entrega 1 contienen 101 escenarios, que con las filas de sus 5 esquemas suman 114 casos. Los otros 8 archivos (US-335 a US-342) pertenecen a la entrega 2 y se cuentan al final, sin filas. El código del Back está en `develop` (9308132, con los PR #180, #181 y #182) y el del Front en la rama `feat/025-mi-siguiente-paso` (8f28e44, ya en `develop`, 891d496), sobre el contrato del PR #165 del Front. La tabla sale de un guion que lee los `.feature` y toma cada resultado de una corrida real, el informe `--cucumberjson` de pytest-bdd para el Back, el JSON de Vitest para el Front y el registro del humo de Playwright. La entrega 1 no toma migración.

## Corridas del 2026-12-17

| Comando | Resultado |
| --- | --- |
| `ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_ruta_2_cursos_que_coordina_feature.py tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py --cucumberjson=<informe>` en el Back de `develop` (9308132) | 16 aprobadas en 5,83 s, una por escenario de los dos `.feature` del Back, 6 de `ruta_2_cursos_que_coordina` y 10 de `ruta_4_con_r17`. |
| Suite entera del Back, sobre la rama del PR #180 (09f553c) | 5526 aprobadas y 20 omitidas en 881,52 s. |
| `npx vitest run tests/spec025 --reporter=json --outputFile=<informe>` del Front (8f28e44) | 160 aprobadas en 14 archivos, 0 fallidas y 0 pendientes. |
| `npx vitest run` y `npm run build` del Front (8f28e44) | 129 archivos, 1768 aprobadas y 1 pendiente, y la compilación sin errores. |
| `npx playwright test e2e/humo_025.spec.ts` contra la API local de `--humo-025` (corrida 5) | 13 aprobadas en 14,7 s. Cinco de ellas llevan el título literal de un escenario `@playwright` de la entrega 1, y las otras ocho miden anchos, el alto de la cabecera de `direccion.doble` y la guarda contra una dirección que no es localhost. |
| Humos del Front con la API local, cada uno en base nueva | `humo` 6, `humo_csv` 1, `humo_tablero` 8, `humo_activacion` 8 de 8, `humo_quimica` 11 de 11, `humo_zip` 5 de 5, `humo_zip_por_so` 1 de 1, `humo_zip_sin_declarar` 1 de 1 y `humo_r18` 6 con 2 omitidas, que piden la cuenta real del Director. |
| Los 14 humos con la API simulada | 153 aprobadas. |
| `uv run --frozen --no-build python scripts/matriz_cumplimiento.py --front <Front> --comprobar` | 32 historias, 242 escenarios, 171 reglas, 10 escenarios pendientes con su razón y 0 huecos. |
| Revisión de Codex del Back, solo lectura (informe de las 07:03 en `notas_spec025/revisiones/`, fuera de git) | Sin hallazgos graves y dos menores, ambos atendidos. La siembra repetida de `db/datos/humo_025_inventado.sql` con una carga publicada previa en 999003/901, y la comparación de `tests/test_api_secciones.py` que omitía `provisional` y medía el aislamiento solo durante la consulta de disponibilidad. |
| Revisión de opencode del Front, solo lectura (`notas_spec025/revisiones/opencode_front_entrega1_2026-12-17.md`) | Cuatro hallazgos. Uno se arregla en 8f28e44, la segunda descarga por SO del estado de fin suma «también» por FR-284, con su prueba vista fallar antes del arreglo. Los otros tres quedan anotados, el conteo del menú con una sección SUPERA_PLANTILLA declarada sin cambios (AD-434, entrega 2), el texto de FR-295 en «Guardar declaración» con un texto sobre el tope y las respuestas de `hayOtroPendiente` sin guarda de orden. La entrada del 2026-12-17 09:00 del `MEMORIA.md` del Front tiene el detalle. |

## Escenario, prueba y resultado

Los 16 escenarios automáticos del Back quedan enlazados en dos módulos de pytest-bdd de `tests/aceptacion/pasos/`. Los 80 escenarios con `@delegado_a_vitest` se cotejan de forma literal con el título de un `it` de `tests/spec025/` del Front, y los 5 con `@playwright`, con el de un `test` de `e2e/humo_025.spec.ts`. Cuando un título no calza, la fila dice «sin prueba con ese título».

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-320 | `ruta_4_con_r17.feature` · Una sección declarada trae su R-17 listo y sin cambios | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · Un borrador guardado después de declarar enciende los cambios sin declarar | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · Un borrador sin ninguna declaración trae la declaración pendiente | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · Una carga publicada sin borrador ni declaración no trae cambios sin declarar | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · Una sección sin carga publicada no trae R-17 ni cambios sin declarar | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · Una carga con más PI que la plantilla trae SUPERA_PLANTILLA en la ruta 4 | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · En la sección que dicta la coordinación, la ruta 4 y la ruta 17 dicen lo mismo del R-17 | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · Las secciones donde la cuenta no sube traen los dos campos nulos | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · Sin sesión la ruta 4 con los campos nuevos responde 401 | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-320 | `ruta_4_con_r17.feature` · La ruta 4 no trae textos del análisis ni datos de personas | `tests/aceptacion/pasos/test_ruta_4_con_r17_feature.py` (pytest-bdd) | pasa |
| US-321 | `ruta_2_cursos_que_coordina.feature` · La coordinación del curso trae su curso del periodo vigente al ingresar y al pedir la sesión | `tests/aceptacion/pasos/test_ruta_2_cursos_que_coordina_feature.py` (pytest-bdd) | pasa |
| US-321 | `ruta_2_cursos_que_coordina.feature` · Una fila de asignatura de otro periodo no cuenta como curso que coordina | `tests/aceptacion/pasos/test_ruta_2_cursos_que_coordina_feature.py` (pytest-bdd) | pasa |
| US-321 | `ruta_2_cursos_que_coordina.feature` · Una fila de carrera no cuenta como curso que coordina | `tests/aceptacion/pasos/test_ruta_2_cursos_que_coordina_feature.py` (pytest-bdd) | pasa |
| US-321 | `ruta_2_cursos_que_coordina.feature` · El profesor trae una lista vacía de cursos que coordina | `tests/aceptacion/pasos/test_ruta_2_cursos_que_coordina_feature.py` (pytest-bdd) | pasa |
| US-321 | `ruta_2_cursos_que_coordina.feature` · Los cursos que coordina salen ordenados y sin repetidos | `tests/aceptacion/pasos/test_ruta_2_cursos_que_coordina_feature.py` (pytest-bdd) | pasa |
| US-321 | `ruta_2_cursos_que_coordina.feature` · La activación de la cuenta trae los cursos que coordina | `tests/aceptacion/pasos/test_ruta_2_cursos_que_coordina_feature.py` (pytest-bdd) | pasa |
| US-322 | `tarjeta_ahora.feature` · Sin export la tarjeta pide subir el export de la sección | `ABET-ULIMA-Front/tests/spec025/tarjeta_ahora.test.tsx` (Vitest) | pasa |
| US-322 | `tarjeta_ahora.feature` · Con la última carga rechazada la tarjeta pide el export corregido | `ABET-ULIMA-Front/tests/spec025/tarjeta_ahora.test.tsx` (Vitest) | pasa |
| US-322 | `tarjeta_ahora.feature` · Con PI sin completar la tarjeta pide escribir el análisis | `ABET-ULIMA-Front/tests/spec025/tarjeta_ahora.test.tsx` (Vitest) | pasa |
| US-322 | `tarjeta_ahora.feature` · Con todo escrito y sin declarar la tarjeta pide declarar el R-17 | `ABET-ULIMA-Front/tests/spec025/tarjeta_ahora.test.tsx` (Vitest) | pasa |
| US-322 | `tarjeta_ahora.feature` · Con cambios sin declarar sobre una declaración anterior la tarjeta pide declarar de nuevo | `ABET-ULIMA-Front/tests/spec025/tarjeta_ahora.test.tsx` (Vitest) | pasa |
| US-322 | `tarjeta_ahora.feature` · El botón de la tarjeta abre la pantalla con la acción a la vista en el celular | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |
| US-322 | `tarjeta_ahora.feature` · La llegada tiene una sola marca «Ahora» y un solo botón principal | `ABET-ULIMA-Front/tests/spec025/tarjeta_ahora.test.tsx` (Vitest) | pasa |
| US-322 | `tarjeta_ahora.feature` · Ningún texto de la llegada trae una fecha o un plazo | `ABET-ULIMA-Front/tests/spec025/tarjeta_ahora.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · Una sección con cambios sin declarar va antes que una sección sin export | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · Las secciones sin cambios siguen el orden de la ruta 4 | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · La sección propia va antes que el R-18 del curso que coordina | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · Un R-18 que espera R-17 no es un pendiente | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · Un R-18 con cambios sin declarar va antes que un R-18 por escribir | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · La razón del paso 2 del R-18 de un curso de una sola sección va en singular | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · Una sección de otra persona nunca entra en los pasos | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · Un curso que la ruta 29 rechaza con 409 queda fuera sin mensaje | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-323 | `orden_de_los_pasos.feature` · Una sección sin plan de medición no es un pendiente | `ABET-ULIMA-Front/tests/spec025/orden_de_los_pasos.test.tsx` (Vitest) | pasa |
| US-324 | `despues_le_toca.feature` · Con tres pendientes «Después le toca» trae dos ítems sin la marca «Ahora» | `ABET-ULIMA-Front/tests/spec025/despues_le_toca.test.tsx` (Vitest) | pasa |
| US-324 | `despues_le_toca.feature` · Con cuatro pendientes «Después le toca» sigue con dos ítems | `ABET-ULIMA-Front/tests/spec025/despues_le_toca.test.tsx` (Vitest) | pasa |
| US-324 | `despues_le_toca.feature` · Con un solo pendiente no aparece «Después le toca» | `ABET-ULIMA-Front/tests/spec025/despues_le_toca.test.tsx` (Vitest) | pasa |
| US-324 | `despues_le_toca.feature` · Dos botones con el mismo verbo no empiezan con las mismas palabras | `ABET-ULIMA-Front/tests/spec025/despues_le_toca.test.tsx` (Vitest) | pasa |
| US-324 | `despues_le_toca.feature` · El enlace del pie abre Mis secciones | `ABET-ULIMA-Front/tests/spec025/despues_le_toca.test.tsx` (Vitest) | pasa |
| US-325 | `estado_de_espera.feature` · La coordinación que ya declaró espera el export de otra sección | `ABET-ULIMA-Front/tests/spec025/estado_de_espera.test.tsx` (Vitest) | pasa |
| US-325 | `estado_de_espera.feature` · La espera de un curso de una sola sección dice «sección» en singular | `ABET-ULIMA-Front/tests/spec025/estado_de_espera.test.tsx` (Vitest) | pasa |
| US-325 | `estado_de_espera.feature` · La espera nombra cada causa con su verbo (4 filas) | `ABET-ULIMA-Front/tests/spec025/estado_de_espera.test.tsx` (Vitest) | pasa |
| US-325 | `estado_de_espera.feature` · Un profesor con su única sección sin plan lee qué falta | `ABET-ULIMA-Front/tests/spec025/estado_de_espera.test.tsx` (Vitest) | pasa |
| US-325 | `estado_de_espera.feature` · En el celular el texto de qué falta va antes del botón | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |
| US-325 | `estado_de_espera.feature` · La espera no nombra a ninguna persona | `ABET-ULIMA-Front/tests/spec025/estado_de_espera.test.tsx` (Vitest) | pasa |
| US-326 | `estado_de_fin.feature` · Con dos secciones declaradas la llegada ofrece descargar cada R-17 | `ABET-ULIMA-Front/tests/spec025/estado_de_fin.test.tsx` (Vitest) | pasa |
| US-326 | `estado_de_fin.feature` · Con una sola sección declarada el fin habla en singular | `ABET-ULIMA-Front/tests/spec025/estado_de_fin.test.tsx` (Vitest) | pasa |
| US-326 | `estado_de_fin.feature` · Una carga de dos SO trae un enlace por SO en el fin | `ABET-ULIMA-Front/tests/spec025/estado_de_fin.test.tsx` (Vitest) | pasa |
| US-326 | `estado_de_fin.feature` · Una sección con cambios sin declarar no deja llegar al fin | `ABET-ULIMA-Front/tests/spec025/estado_de_fin.test.tsx` (Vitest) | pasa |
| US-326 | `estado_de_fin.feature` · Una sección que supera la plantilla no ofrece descarga en el fin | `ABET-ULIMA-Front/tests/spec025/estado_de_fin.test.tsx` (Vitest) | pasa |
| US-326 | `estado_de_fin.feature` · El fin no afirma que no falta nada y no suma al conteo | `ABET-ULIMA-Front/tests/spec025/estado_de_fin.test.tsx` (Vitest) | pasa |
| US-327 | `menu_con_mi_siguiente_paso.feature` · El menú del profesor empieza con «Mi siguiente paso» | `ABET-ULIMA-Front/tests/spec025/menu_con_mi_siguiente_paso.test.tsx` (Vitest) | pasa |
| US-327 | `menu_con_mi_siguiente_paso.feature` · Cada perfil conserva sus entradas de hoy en el mismo orden (5 filas) | `ABET-ULIMA-Front/tests/spec025/menu_con_mi_siguiente_paso.test.tsx` (Vitest) | pasa |
| US-327 | `menu_con_mi_siguiente_paso.feature` · La entrada se marca como la página actual en P13 | `ABET-ULIMA-Front/tests/spec025/menu_con_mi_siguiente_paso.test.tsx` (Vitest) | pasa |
| US-327 | `menu_con_mi_siguiente_paso.feature` · La coordinación que no dicta no ve la entrada en la entrega 1 | `ABET-ULIMA-Front/tests/spec025/menu_con_mi_siguiente_paso.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · Dos secciones pendientes dan un conteo de 2 | `ABET-ULIMA-Front/tests/spec025/conteo_del_menu.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · Con un pendiente el nombre accesible va en singular | `ABET-ULIMA-Front/tests/spec025/conteo_del_menu.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · Un R-17 declarado sin cambios y un R-18 que espera no suman | `ABET-ULIMA-Front/tests/spec025/conteo_del_menu.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · Declarar en P4 baja el conteo sin recargar | `ABET-ULIMA-Front/tests/spec025/conteo_del_menu.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · El primer guardado que deja cambios sin declarar sube el conteo | `ABET-ULIMA-Front/tests/spec025/conteo_del_menu.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · El conteo no es una región viva propia | `ABET-ULIMA-Front/tests/spec025/conteo_del_menu.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · El número del conteo no cambia el ancho del botón | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |
| US-329 | `llegada_por_cuenta.feature` · El profesor llega a «Mi siguiente paso» al ingresar | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · La coordinación que dicta llega a «Mi siguiente paso» | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · La coordinación que no dicta sigue llegando al avance del registro | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · Activar la cuenta lleva a la llegada del profesor | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · Un fragmento desconocido con sesión cae en la llegada de la cuenta | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · Sin secciones en el periodo vigente la llegada lo dice | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · Un 500 de la ruta 4 muestra el error de siempre con su reintento | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · Un 401 en la llegada vuelve al ingreso | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · La llegada precarga los recursos de «Mi siguiente paso» | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · Una sección con el análisis por escribir marca el paso 2 «Ahora» | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · Una carga rechazada marca el paso 1 «Corregir» | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · Un R-17 declarado marca tres pasos hechos y ofrece la descarga sin marca de color | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · La sección que dicta la coordinación trae el camino y las demás del curso no | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · Una sección sin plan no trae camino | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · P2 tiene como mucho una marca «Ahora» | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · El lector oye el número del paso y su marca | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-330 | `camino_de_4_pasos.feature` · El esqueleto de P2 reserva el alto de los cuatro pasos | `ABET-ULIMA-Front/tests/spec025/camino_de_4_pasos.test.tsx` (Vitest) | pasa |
| US-331 | `linea_del_paso.feature` · P3 dice el paso 1 de la sección | `ABET-ULIMA-Front/tests/spec025/linea_del_paso.test.tsx` (Vitest) | pasa |
| US-331 | `linea_del_paso.feature` · P3 en modo reemplazo también dice el paso 1 | `ABET-ULIMA-Front/tests/spec025/linea_del_paso.test.tsx` (Vitest) | pasa |
| US-331 | `linea_del_paso.feature` · P4 de la carga vigente dice su paso (3 filas) | `ABET-ULIMA-Front/tests/spec025/linea_del_paso.test.tsx` (Vitest) | pasa |
| US-331 | `linea_del_paso.feature` · P4 de una carga que no es la vigente no muestra la línea (3 filas) | `ABET-ULIMA-Front/tests/spec025/linea_del_paso.test.tsx` (Vitest) | pasa |
| US-331 | `linea_del_paso.feature` · El botón de declarar de la llegada abre P4 con «Guardar declaración» a la vista | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |
| US-332 | `antes_de_declarar.feature` · P4 explica qué pasa al declarar el R-17 | `ABET-ULIMA-Front/tests/spec025/antes_de_declarar.test.tsx` (Vitest) | pasa |
| US-332 | `antes_de_declarar.feature` · P12 explica qué pasa al declarar el R-18 | `ABET-ULIMA-Front/tests/spec025/antes_de_declarar.test.tsx` (Vitest) | pasa |
| US-332 | `antes_de_declarar.feature` · La línea va antes del botón en el orden de lectura | `ABET-ULIMA-Front/tests/spec025/antes_de_declarar.test.tsx` (Vitest) | pasa |
| US-332 | `antes_de_declarar.feature` · La coordinación de la carrera no ve la línea de declarar | `ABET-ULIMA-Front/tests/spec025/antes_de_declarar.test.tsx` (Vitest) | pasa |
| US-333 | `aviso_tras_declarar.feature` · Tras declarar se lee el aviso con la descarga al lado | `ABET-ULIMA-Front/tests/spec025/aviso_tras_declarar.test.tsx` (Vitest) | pasa |
| US-333 | `aviso_tras_declarar.feature` · Con dos SO el aviso trae un enlace por SO | `ABET-ULIMA-Front/tests/spec025/aviso_tras_declarar.test.tsx` (Vitest) | pasa |
| US-333 | `aviso_tras_declarar.feature` · Con otro pendiente el aviso lleva de vuelta a la llegada | `ABET-ULIMA-Front/tests/spec025/aviso_tras_declarar.test.tsx` (Vitest) | pasa |
| US-333 | `aviso_tras_declarar.feature` · Sin otro pendiente el aviso dice dónde volver a descargar | `ABET-ULIMA-Front/tests/spec025/aviso_tras_declarar.test.tsx` (Vitest) | pasa |
| US-333 | `aviso_tras_declarar.feature` · Un 422 al declarar no muestra el aviso | `ABET-ULIMA-Front/tests/spec025/aviso_tras_declarar.test.tsx` (Vitest) | pasa |
| US-333 | `aviso_tras_declarar.feature` · El aviso y la descarga quedan a la vista en el celular sin mover el foco | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |
| US-334 | `r18_paso_a_paso.feature` · Con un R-17 de otro profesor pendiente el paso 1 va sin «Ahora» | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |
| US-334 | `r18_paso_a_paso.feature` · Con su propia sección pendiente el paso 1 lleva «Ahora» | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |
| US-334 | `r18_paso_a_paso.feature` · Con todos los R-17 listos y el análisis vacío el paso es escribir | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |
| US-334 | `r18_paso_a_paso.feature` · Un análisis desactualizado vuelve al paso 3 con su aviso de siempre | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |
| US-334 | `r18_paso_a_paso.feature` · Tras declarar el R-18 el aviso deja la descarga a la vista | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |
| US-334 | `r18_paso_a_paso.feature` · La coordinación de la carrera ve los pasos sin «Ahora» y sin campos | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |
| US-334 | `r18_paso_a_paso.feature` · Un curso con bloqueo queda en el paso 1 sin «Ahora» (3 filas) | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |
| US-334 | `r18_paso_a_paso.feature` · El sombrero no se repite en P12 | `ABET-ULIMA-Front/tests/spec025/r18_paso_a_paso.test.tsx` (Vitest) | pasa |

## Escenarios sin prueba hallada

Ninguno. El guion encontró prueba y resultado para los 101 escenarios de la entrega 1.

## Entrega 2, sin prueba todavía

Los 8 archivos `.feature` de US-335 a US-342 contienen 31 escenarios, que con las filas de sus esquemas suman 34 casos. Quedan sin fila porque su código (V1_22, las rutas 7, 22, 4, 17 y 29, y la pantalla de la carrera, T720 a T759) no está escrito. Son `falta_descargarlo.feature`, `la_carrera.feature`, `llegada_coordinacion_del_curso.feature`, `llegada_del_director.feature`, `lo_descargado.feature`, `registro_de_descargas_r17.feature`, `registro_de_descargas_r18.feature`, `tarjeta_de_la_carrera.feature`.

Cambio del 2026-12-19. Los 8 archivos tienen prueba y resultado en la sección «Entrega 2 (2026-12-19)», junto con los escenarios `@corte2` que la enmienda suma a otros cuatro archivos.

## Verificación de las specs vivas

BR-ACCESO-29 en `specs/features/acceso/acceso.spec.md` y BR-PERIODO-09 en `specs/features/periodo/periodo.spec.md` reciben su línea de Verification del 2026-12-17, con la suite entera sobre 09f553c y el check `pruebas` del PR #180, y su «Estado al 2026-12-17».

## Lo que queda abierto

- Los valores provisionales J-207 y J-208 esperan a Jefferson. El segundo deja el control del archivo de P3 cerca de y=1290 px a 375x812, y el humo anota su posición.
- La regla de FR-284 con tres descargas o más y el campo del Back para SUPERA_PLANTILLA declarada pasan a la entrega 2.

## Cambio del 2026-12-17 (J-207 y J-208 cerradas por Jefferson)

- Jefferson confirma en el chat los dos valores provisionales («Confirmo»). J-207 deja la razón del paso 2 del R-18 en singular con una sola sección, y J-208 deja P3 como está, con «Antes de subir» de US-60 antes del control del archivo.
- El último paso del escenario «El botón de la tarjeta abre la pantalla con la acción a la vista en el celular» (`tarjeta_ahora.feature`) pasa a exigir a la vista la línea del paso de P3, que es lo que `e2e/humo_025.spec.ts` ya comprobaba. Su fila de la matriz no cambia, y el título tampoco.

## Enmienda del 2026-12-18 (acceso al R-18)

La enmienda suma US-381 a US-383 (FR-346 a FR-349, SC-175 y SC-176) y sale en el Front 0.21.1. Sus 21 escenarios están en `r18_desde_p13.feature`, `r18_desde_p7.feature` y `r18_declarado_en_p12.feature`. Los de `@delegado_a_vitest` se cotejan de forma literal con el título de un `it` del Front, y una fila de un esquema lleva el título del esquema con un sufijo entre paréntesis. Los de `@playwright` se cotejan con el título de un `test` de `e2e/`.

Corridas del 2026-12-18 en la Mac, con las copias de trabajo `feat/025-acceso-al-r18` del Front y `docs/025-acceso-al-r18` del Back.

- `npm test` da 135 archivos y 2156 pruebas que pasan, con 1 todo. `npx tsc --noEmit` y `npm run build` terminan sin errores, y `bash scripts/preflight.sh` dice «Revisión previa sin fallas (todo)».
- `bash scripts/api_local.sh --sin-https --humo-025` recién armada y `HUMO_025=1 npx playwright test e2e/humo_025.spec.ts --grep "SC-158"` dan 15 de 16. La que falla es «La cabecera de direccion.doble a 375 px no se desplaza a lo ancho y deja anotado su alto», porque el Primary button de P13 termina en 812,3 px contra una ventana de 812. La misma prueba falla igual sobre `origin/develop` (0e239e7, Front 0.21.0), con la cabecera en 465 px frente a los 457 px de la medición de esta spec, así que no la causa la enmienda y queda como seguimiento.
- `npx playwright test e2e/ancho_estable.spec.ts --grep "tres botones"` da 3 de 3, y los humos del .zip dan 5 de 5 (`humo_zip.spec.ts`), 1 de 1 (`humo_zip_por_so.spec.ts`) y 1 de 1 (`humo_zip_sin_declarar.spec.ts`), anotados en `specs/024-entregables-por-so/audit.md`.
- Los mutantes de las pruebas nuevas (el segundo botón sin «también», los dos botones hacia el primer curso, el orden por código, el 403 fuera de `fueraDelCurso`, la ruta 29 pedida para el profesor y un botón de P7 fuera del orden de Tab) dejan al menos una prueba en rojo.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-381 | `r18_desde_p13.feature` · Con el R-17 y el R-18 declarados el fin suma un solo botón al R-18 del curso | `ABET-ULIMA-Front/tests/spec025/r18_desde_p13.test.tsx` (Vitest) | pasa |
| US-381 | `r18_desde_p13.feature` · El botón al R-18 declarado no trae marca ni botón principal y no suma al conteo | `ABET-ULIMA-Front/tests/spec025/r18_desde_p13.test.tsx` (Vitest) | pasa |
| US-381 | `r18_desde_p13.feature` · Con el R-17 propio pendiente y el R-18 en el paso 1 el botón al R-18 va fuera de la tarjeta | `ABET-ULIMA-Front/tests/spec025/r18_desde_p13.test.tsx` (Vitest) | pasa |
| US-381 | `r18_desde_p13.feature` · Un R-18 que ya tiene control en P13 no repite su botón (3 filas) | `ABET-ULIMA-Front/tests/spec025/r18_desde_p13.test.tsx` (Vitest) | pasa |
| US-381 | `r18_desde_p13.feature` · Con dos cursos sin control el segundo botón al R-18 dice también | `ABET-ULIMA-Front/tests/spec025/r18_desde_p13.test.tsx` (Vitest) | pasa |
| US-381 | `r18_desde_p13.feature` · Tras declarar el R-18 en P12 y volver a P13 el R-18 pasa de la tarjeta a su botón | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |
| US-381 | `r18_desde_p13.feature` · Un profesor no ve ningún botón que nombre el R-18 en Mi siguiente paso | `ABET-ULIMA-Front/tests/spec025/r18_desde_p13.test.tsx` (Vitest) | pasa |
| US-381 | `r18_desde_p13.feature` · En el celular la tarjeta sigue a la vista con el botón al R-18 presente | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |
| US-382 | `r18_desde_p7.feature` · La cabecera de cada tarjeta de P7 trae un solo botón al R-18 en cualquier estado del curso (3 filas) | `ABET-ULIMA-Front/tests/spec025/r18_desde_p7.test.tsx` (Vitest) | pasa |
| US-382 | `r18_desde_p7.feature` · El botón fijo de P7 no pide la ruta 29 hasta que se pulsa y abre P12 del curso | `ABET-ULIMA-Front/tests/spec025/r18_desde_p7.test.tsx` (Vitest) | pasa |
| US-382 | `r18_desde_p7.feature` · El botón fijo de P7 se alcanza con Tab y se pulsa con Enter | `ABET-ULIMA-Front/tests/spec025/r18_desde_p7.test.tsx` (Vitest) | pasa |
| US-382 | `r18_desde_p7.feature` · Un rechazo del R-18 del .zip deja un solo botón al R-18 en la tarjeta (2 filas) | `ABET-ULIMA-Front/tests/spec025/r18_desde_p7.test.tsx` (Vitest) | pasa |
| US-382 | `r18_desde_p7.feature` · Un 413 o un .zip con INCLUIDO conservan el botón fijo de la cabecera sin duplicarlo (2 filas) | `ABET-ULIMA-Front/tests/spec024/zip_exige_r18_en_p7.test.tsx` (Vitest) | pasa |
| US-382 | `r18_desde_p7.feature` · La coordinación de la carrera ve el botón fijo y abre P12 en lectura | `ABET-ULIMA-Front/tests/spec025/r18_desde_p7.test.tsx` (Vitest) | pasa |
| US-382 | `r18_desde_p7.feature` · Avance del registro no muestra ninguna marca Ahora con el botón fijo | `ABET-ULIMA-Front/tests/spec025/r18_desde_p7.test.tsx` (Vitest) | pasa |
| US-382 | `r18_desde_p7.feature` · La cabecera de la tarjeta con tres botones se parte en líneas sin desplazar a lo ancho (3 filas) | `ABET-ULIMA-Front/e2e/ancho_estable.spec.ts` (Playwright) | pasa |
| US-383 | `r18_declarado_en_p12.feature` · Con el R-18 al día la descarga va antes del análisis por indicador | `ABET-ULIMA-Front/tests/spec025/r18_declarado_en_p12.test.tsx` (Vitest) | pasa |
| US-383 | `r18_declarado_en_p12.feature` · Sin el R-18 al día P12 no trae la descarga y su región no se mueve (3 filas) | `ABET-ULIMA-Front/tests/spec025/r18_declarado_en_p12.test.tsx` (Vitest) | pasa |
| US-383 | `r18_declarado_en_p12.feature` · Sin otro pendiente el aviso del R-18 declarado trae la descarga y no manda a Mis secciones | `ABET-ULIMA-Front/tests/spec025/r18_declarado_en_p12.test.tsx` (Vitest) | pasa |
| US-383 | `r18_declarado_en_p12.feature` · Con otro pendiente el aviso del R-18 declarado sigue llevando a Mi siguiente paso | `ABET-ULIMA-Front/tests/spec025/r18_declarado_en_p12.test.tsx` (Vitest) | pasa |
| US-383 | `r18_declarado_en_p12.feature` · Llegando desde Mi siguiente paso se mide dónde queda la descarga del R-18 (2 filas) | `ABET-ULIMA-Front/e2e/humo_025.spec.ts` (Playwright) | pasa |

SC-175 y SC-176 se midieron con capturas fuera de git. Ninguna pantalla de los cinco perfiles pasa de una marca «Ahora» ni de un Primary button. P13 de la cuenta que dicta y coordina, con todo declarado, trae «Ver el R-18 del curso 999001» y «Ver también el R-18 del curso 999002», y P7 trae un botón por tarjeta. «Descargar el R-18» queda 24 px antes del análisis por indicador, en y 574 a 1100x900 y en y 818 a 375x812, donde pide desplazar.

La revisión de solo lectura de Codex (T958) dejó dos cambios, el test del celular de `humo_025.spec.ts` y la precisión de FR-347 sobre el conteo del menú, y tres pruebas más (el 403, la ruta 29 del profesor y el orden de Tab en P7). Su hallazgo de que P12 ofrece la descarga con un borrador cambiado sobre una declaración previa se sostiene sin cambio, porque por AD-341 un borrador no desactualiza el R-18 declarado y la ruta 22 entrega la declaración vigente. El juez a ciegas de siete capturas encontró los botones al R-18 sin buscar, y sus tres problemas principales (las tablas del R-18 a 375 px, la altura del menú en el celular y los textos repetidos de P7 y P12) vienen de antes de la enmienda.

## Publicación del 2026-12-18 (0.21.1)

La enmienda entra a `develop` con el PR #179 del Front (c8f2649), fusionado a las 18:14, y el PR #194 del Back (0c7da9e), fusionado a las 18:29, en ese orden y con `pruebas` en verde, por `herramientas_neon/publicar_0211.sh develop`. La fase `main` del mismo guion fusiona el PR #180 del Front a las 18:33 (0f966fb, tag y Release `v0.21.1` de las 18:33), y el alias de Production del Front sirve ese commit desde las 18:33. El Back sigue en la 0.21.0 (79f1ee6), porque la enmienda no cambia la API. `herramientas_neon/comprobar_produccion_sin_claves.sh "Ver también el R-18 del curso"` no deja nada faltante. Los dos alias sirven `main`, `/api/cargas` responde 401 sin cookie, directo y por el Front, y el JavaScript publicado del Front trae el texto de R25-055 escrito entero (T960). La comprobación no entra con ninguna cuenta, porque Production no tiene las cuentas inventadas del humo, así que los botones al R-18 con datos se probaron solo con el humo de la 025 en la Mac.

## Entrega 2 (2026-12-19)

La entrega 2 cubre US-335 a US-342 y los escenarios `@corte2` que la enmienda del 2026-12-19 suma a archivos de la entrega 1. Son 48 escenarios en 12 archivos `.feature`, que con las filas de sus 2 esquemas suman 51 casos. De ellos, 17 corren en el Back con pytest-bdd y 31 llevan `@delegado_a_vitest` y se cotejan de forma literal con el título de un `it` de `tests/spec025/` del Front. Ninguno lleva `@playwright`, así que el humo T740 cubre el texto de su tarea y SC-177. Un guion fuera de git cruza cada escenario con su prueba, con el informe JSON de Vitest y el JUnit de pytest, y no deja ningún escenario sin prueba ni sin resultado.

### Corridas del 2026-12-19

| Comando | Resultado |
| --- | --- |
| `ABET_FRONT_RAIZ=<Front> .venv/bin/python -m pytest -q -p no:cacheprovider`, suite entera del Back sobre e8042ca con los pasos de 012 y 024 y la matriz al día, y el Front en 57aa93e | 6119 aprobadas y 20 omitidas en 1894,32 s, sin fallas. |
| `.venv/bin/python -m pytest -q -p no:cacheprovider --junitxml=<informe>` de `test_lo_descargado_feature.py`, `test_registro_de_descargas_r17_feature.py` y `test_registro_de_descargas_r18_feature.py` (e8042ca) | 19 aprobadas en 13,72 s, una por escenario y tres por las filas del esquema de la descarga rechazada. |
| `bash db/pruebas/correr_pruebas.sh` (e8042ca) | «RESULTADO: todo pasó», con Q28 en las bases de prueba y `controles_neon.sql` igual a `pruebas.sql`. |
| `npx vitest run tests/spec025 --reporter=json --outputFile=<informe>` del Front (5ab12e8) | 264 aprobadas en 22 archivos, 0 fallidas y 0 pendientes. |
| `npx vitest run`, `npx tsc --noEmit` y `npm run build` del Front (57aa93e) | 157 archivos y 2354 aprobadas, y la compilación sin errores. |
| `npx playwright test --project=otros` del Front con la API simulada (57aa93e) | 154 aprobadas. Las 12 fallas también ocurren en `develop` (f95c4ea), seis humos que piden la API local y 7 pruebas de `precarga.spec.ts`. |
| `scripts/matriz_cumplimiento.py --front <Front> --comprobar` (Front en 57aa93e) | 32 historias, 242 escenarios, 185 reglas, 10 escenarios pendientes con su razón y 0 huecos. |
| CI del PR #186 del Front (5ab12e8) | `pruebas`, SonarCloud y GitGuardian en verde. El PR se fusiona en `develop` a las 11:40 (11a40c3). |
| `herramientas_neon/migrar_024.sh develop e8042ca`, desde el Windows de Jefferson | Respaldo cifrado previo, V1_24 a las 11:36, `abet_app` con SELECT e INSERT solo en las cinco columnas, las siete restricciones, 0 descargas y Q01 a Q14, Q16 a Q24 y Q26 a Q28 en 0 filas. La primera corrida se detiene en su paso 4 con V1_24 ya aplicada, porque PostgreSQL 18 guarda los NOT NULL en `pg_constraint` y la lista esperada no los trae. El ayudante pasa a excluirlos y `DESDE_PASO=3` termina sin volver a migrar. |
| `HUMO_025=1 npx playwright test --project=otros e2e/humo_025.spec.ts` contra `scripts/api_local.sh --sin-https --humo-025` del Back en e8042ca, dos corridas completas, cada una en base nueva (T740) | 22 aprobadas en cada corrida. Las descargas desde P13 del profesor, desde P4 y desde P13 de la carrera suman una fila cada una a `abet.descarga` (R17 de 0 a 1 y de 1 a 2, R18 de 0 a 1), y leer P13, P4 y P12 no suma ninguna. El humo entra en `develop` con el PR #187 del Front. |
| Revisión de Codex `gpt-6.3-astra`, solo lectura, de los diffs de código del Back y del Front (informe en `notas_spec025/revisiones/entrega2_revision_codex-1.md`, fuera de git) | Sin defectos en las transacciones, las consultas ni los permisos del Back. De tres hallazgos del Front, dos se arreglan en el PR #187 con pruebas vistas fallar antes, P13 que abría P12 con el periodo de la cabecera y no con el vigente (de la entrega 1, con caminos nuevos en la 2) y la declaración nueva del R-18 que conservaba `descargado`. El tercero queda abierto, abajo. |

### Escenario, prueba y resultado de la entrega 2

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-324 | `despues_le_toca.feature` · Con tres botones del mismo verbo el tercero suma «además» | `ABET-ULIMA-Front/tests/spec025/despues_le_toca.test.tsx` (Vitest) | pasa |
| US-327 | `menu_con_mi_siguiente_paso.feature` · La coordinación que no dicta ve la entrada desde la entrega 2 | `ABET-ULIMA-Front/tests/spec025/menu_con_mi_siguiente_paso.test.tsx` (Vitest) | pasa |
| US-328 | `conteo_del_menu.feature` · Un R-18 que la carrera solo ve y descarga no suma al conteo | `ABET-ULIMA-Front/tests/spec025/conteo_del_menu.test.tsx` (Vitest) | pasa |
| US-329 | `llegada_por_cuenta.feature` · La coordinación que no dicta llega a Mi siguiente paso desde la entrega 2 | `ABET-ULIMA-Front/tests/spec025/llegada_por_cuenta.test.tsx` (Vitest) | pasa |
| US-335 | `registro_de_descargas_r17.feature` · Una descarga entregada del R-17 deja una fila con la declaración vigente | `tests/aceptacion/pasos/test_registro_de_descargas_r17_feature.py` (pytest-bdd) | pasa |
| US-335 | `registro_de_descargas_r17.feature` · Una descarga por SO deja el SO en la fila | `tests/aceptacion/pasos/test_registro_de_descargas_r17_feature.py` (pytest-bdd) | pasa |
| US-335 | `registro_de_descargas_r17.feature` · Una descarga rechazada no deja fila (3 filas) | `tests/aceptacion/pasos/test_registro_de_descargas_r17_feature.py` (pytest-bdd) | pasa |
| US-335 | `registro_de_descargas_r17.feature` · Si la fila no se puede escribir la descarga responde 500 sin archivo | `tests/aceptacion/pasos/test_registro_de_descargas_r17_feature.py` (pytest-bdd) | pasa |
| US-335 | `registro_de_descargas_r17.feature` · El registro no guarda datos de estudiantes ni el archivo | `tests/aceptacion/pasos/test_registro_de_descargas_r17_feature.py` (pytest-bdd) | pasa |
| US-335 | `registro_de_descargas_r17.feature` · El rol de la aplicación solo inserta y lee descargas | `tests/aceptacion/pasos/test_registro_de_descargas_r17_feature.py` (pytest-bdd) | pasa |
| US-336 | `registro_de_descargas_r18.feature` · Una descarga entregada del R-18 deja una fila con la declaración vigente del análisis | `tests/aceptacion/pasos/test_registro_de_descargas_r18_feature.py` (pytest-bdd) | pasa |
| US-336 | `registro_de_descargas_r18.feature` · Un R-18 rechazado no deja fila | `tests/aceptacion/pasos/test_registro_de_descargas_r18_feature.py` (pytest-bdd) | pasa |
| US-336 | `registro_de_descargas_r18.feature` · El .zip de la ruta 19 no deja fila | `tests/aceptacion/pasos/test_registro_de_descargas_r18_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · Descargar la declaración vigente enciende descargado | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · Declarar otra vez apaga descargado | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · La descarga de otra cuenta no cuenta | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · La ruta 29 dice si la cuenta descargó el R-18 vigente | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · Un R-17 sin declarar no está descargado | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · La ruta 4 dice si una carga con más PI que la plantilla está declarada | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · Una carga con más PI que la plantilla y sin declarar trae declarada falso | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-337 | `lo_descargado.feature` · La ruta 17 dice lo descargado por la cuenta de la sesión | `tests/aceptacion/pasos/test_lo_descargado_feature.py` (pytest-bdd) | pasa |
| US-338 | `falta_descargarlo.feature` · Un R-17 declarado y sin descargar es el paso 4 de la llegada | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · El paso 4 va después de los pasos 1 a 3 | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Con dos SO el paso 4 trae un enlace por SO | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Tras descargar la sección dice «Hecho» y el conteo baja | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Una descarga que falla no deja «Hecho» (2 filas) | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Con todo declarado y descargado el fin dice que no falta nada | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Con tres SO el tercer enlace suma «además» | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Un paso 4 de «Después le toca» lleva a la descarga de su pantalla | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Una carga con más PI que la plantilla y declarada no es un pendiente | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Una sección que supera la plantilla no entra en la cuenta del fin y conserva el mensaje de P4 | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-338 | `falta_descargarlo.feature` · Con su R-17 y el R-18 de su curso descargados el fin habla del R-17 y suma el botón al R-18 | `ABET-ULIMA-Front/tests/spec025/falta_descargarlo.test.tsx` (Vitest) | pasa |
| US-339 | `llegada_coordinacion_del_curso.feature` · Con todos los R-17 listos la tarjeta es el R-18 del curso | `ABET-ULIMA-Front/tests/spec025/llegada_coordinacion_del_curso.test.tsx` (Vitest) | pasa |
| US-339 | `llegada_coordinacion_del_curso.feature` · Mientras falten R-17 la coordinación del curso ve la espera | `ABET-ULIMA-Front/tests/spec025/llegada_coordinacion_del_curso.test.tsx` (Vitest) | pasa |
| US-339 | `llegada_coordinacion_del_curso.feature` · El avance del registro sigue en el menú de la coordinación del curso | `ABET-ULIMA-Front/tests/spec025/llegada_coordinacion_del_curso.test.tsx` (Vitest) | pasa |
| US-339 | `llegada_coordinacion_del_curso.feature` · Con el R-18 declarado y sin descargar la tarjeta es su descarga | `ABET-ULIMA-Front/tests/spec025/llegada_coordinacion_del_curso.test.tsx` (Vitest) | pasa |
| US-339 | `llegada_coordinacion_del_curso.feature` · Sin R-17 propios y con el R-18 declarado | `ABET-ULIMA-Front/tests/spec025/llegada_coordinacion_del_curso.test.tsx` (Vitest) | pasa |
| US-339 | `llegada_coordinacion_del_curso.feature` · Con dos cursos declarados y descargados el fin habla en plural | `ABET-ULIMA-Front/tests/spec025/llegada_coordinacion_del_curso.test.tsx` (Vitest) | pasa |
| US-340 | `tarjeta_de_la_carrera.feature` · Un R-18 declarado y no descargado es la tarjeta de la carrera | `ABET-ULIMA-Front/tests/spec025/tarjeta_de_la_carrera.test.tsx` (Vitest) | pasa |
| US-340 | `tarjeta_de_la_carrera.feature` · La carrera nunca lee una orden de escribir o declarar un R-18 | `ABET-ULIMA-Front/tests/spec025/tarjeta_de_la_carrera.test.tsx` (Vitest) | pasa |
| US-340 | `tarjeta_de_la_carrera.feature` · Sin R-18 listos la carrera ve la espera | `ABET-ULIMA-Front/tests/spec025/tarjeta_de_la_carrera.test.tsx` (Vitest) | pasa |
| US-340 | `tarjeta_de_la_carrera.feature` · Un curso de otra carrera no aparece en la llegada de la carrera | `ABET-ULIMA-Front/tests/spec025/tarjeta_de_la_carrera.test.tsx` (Vitest) | pasa |
| US-340 | `tarjeta_de_la_carrera.feature` · Con todos los R-18 descargados y ningún R-17 que falte la carrera no lee la frase del vacío | `ABET-ULIMA-Front/tests/spec025/tarjeta_de_la_carrera.test.tsx` (Vitest) | pasa |
| US-341 | `la_carrera.feature` · Un curso sin un export trae su motivo y su botón | `ABET-ULIMA-Front/tests/spec025/la_carrera.test.tsx` (Vitest) | pasa |
| US-341 | `la_carrera.feature` · Una sección sin profesor se dice como tal | `ABET-ULIMA-Front/tests/spec025/la_carrera.test.tsx` (Vitest) | pasa |
| US-341 | `la_carrera.feature` · Un curso con sus R-17 listos y el R-18 sin declarar no aparece en «La carrera» | `ABET-ULIMA-Front/tests/spec025/la_carrera.test.tsx` (Vitest) | pasa |
| US-342 | `llegada_del_director.feature` · La sección propia va primero y la carrera al final | `ABET-ULIMA-Front/tests/spec025/llegada_del_director.test.tsx` (Vitest) | pasa |
| US-342 | `llegada_del_director.feature` · Tener la carrera nunca reemplaza los pasos propios | `ABET-ULIMA-Front/tests/spec025/llegada_del_director.test.tsx` (Vitest) | pasa |

### Lo que queda abierto en la entrega 2

- D-122 sigue en su valor provisional «Declarado. Falta descargarlo.» y espera a Jefferson.
- V1_24 en la rama principal de Neon y T750 esperan a T941 de la spec 027, porque el Back 0.23.0 responde 500 a toda descarga sin la tabla (AD-493).
- «La carrera» dice «sin declarar» también cuando falta el análisis y para una sección SUPERA_PLANTILLA ya declarada, porque la ruta 17 da DECLARACION_PENDIENTE en los dos casos.
- La llegada de la coordinación pide las rutas 4 y 8 dos veces, sin periodo y con periodo, y P4 y P12 no se refrescan tras descargar. Ningún escenario lo exige.
- P2 y P4 dibujan «Puede descargarlo» en el paso 4 de una carga que supera la plantilla, y P4 muestra su mensaje solo tras el 422 (`ResultadoCarga.tsx:253` y `EnlaceR17.tsx:83` del Front, desde la entrega 1). Es el tercer hallazgo de Codex, y el texto del paso para ese caso espera a Jefferson.
- El humo anota, sin escenario que lo exija, el botón principal de la carrera 14 px bajo el pliegue a 375x812 y P4 con «Guardar declaración» y «Descargar R-17» como botones principales desde antes de esta entrega.

## Cambio del 2026-12-20 (D-122 cerrada y el paso 4 de P2)

Jefferson delega el 2026-12-20 las dos decisiones que la entrega 2 deja abiertas («decide tú, usa el texto que recomiendas y sigue con el trabajo»), sin pasar a `main` ni a Production. D-122 se cierra con su mismo texto, «Declarado. Falta descargarlo.», porque el sistema conoce las descargas solo por `abet.descarga` y distinguir lo declarado antes de V1_24 pediría fechas en el Back y un segundo texto para un caso que una sola descarga borra (AD-425). El hallazgo 3 de la revisión de T745 se arregla en P2, porque FR-351 manda repetir el mensaje de P4. En P4 el paso sigue diciendo «Puede descargarlo», ya que la pantalla no lee la ruta 4 y recibe el 422 solo al descargar, y FR-351 lo deja como límite escrito.

### Corridas del 2026-12-20

| Comando | Resultado |
| --- | --- |
| `.venv/bin/python -m pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_lectura_gherkin_es.py` (rama `fix/025-p2-supera-plantilla`) | 953 aprobadas, con el esquema nuevo de `falta_descargarlo.feature` y sus dos filas. |
| `npx vitest run tests/spec025/p2_supera_plantilla.test.tsx` del Front, antes del cambio de `src/` | 4 de 6 fallan. |
| La misma prueba con el cambio, y con dos mutantes (el texto con fondo de color y sin `aria-hidden`, y la tarjeta del profesor sin el mensaje de P4) | 6 aprobadas con el cambio, y 2 de 6 fallan con cada mutante. |
| `npm run build` y `npx vitest run` del Front (788a309) | 159 archivos, 2366 aprobadas y 1 pendiente, y la compilación sin errores. |
| `npx vitest run tests/spec025` y `npx tsc --noEmit` del Front | 24 archivos y 276 aprobadas, y la compilación sin errores. |
| Revisión de Codex `gpt-6.2-sol`, solo lectura, del diff del Front (informe en `notas_spec025/revisiones/p2_supera_revision_codex-1.md`, fuera de git) | Sin defectos de lógica. Dos hallazgos P3 de cobertura, el estilo y el `aria-hidden` del texto sin comprobar y la prueba sin `declarada` sin el mensaje, que se cierran en el mismo PR con las aserciones que los mutantes hacen fallar. |
| CI del PR #189 del Front (788a309) | `pruebas`, SonarCloud, GitGuardian y `secretos` en verde. El PR se fusiona en `develop` a las 14:16 (732658e). |

### Escenario, prueba y resultado del cambio

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-338 | `falta_descargarlo.feature` · En P2 una carga con más PI que la plantilla y declarada no ofrece la descarga (2 filas) | `ABET-ULIMA-Front/tests/spec025/p2_supera_plantilla.test.tsx` (Vitest) | pasa |

### Lo que queda abierto tras el cambio

- De lo abierto en la entrega 2, D-122 queda cerrada y el paso 4 de P2 queda arreglado. P4 sigue con «Puede descargarlo» en una carga que supera la plantilla hasta el primer 422 (`ResultadoCarga.tsx:253` y `EnlaceR17.tsx:83` del Front).
- V1_24 en la rama principal de Neon y T750 siguen esperando a T941 de la spec 027.
