# Auditoría de las historias P1 y P2 de la spec 017, clasificación de causas y acciones y síntesis por PI

Este archivo cruza cada escenario P1 de la spec 017 (US-143 a US-150, 64 escenarios y 76 casos) con la prueba que lo comprueba y su resultado. La construcción está en `feat/017-clasificacion-y-sintesis` del Back, sobre `develop` `d8fb36a`, con la spec aprobada por el merge del PR #92 el 2026-12-08 a las 20:33 (Lima). La parte del Front de las P1 (US-148 a US-150) entra en este archivo con su rama `feat/017-clasificacion-y-sintesis` del Front (`ead12a9`). Las historias P2 (US-151 a US-156) tienen su parte al final, «Parte P2, síntesis por PI del R-18», y con ella el archivo cubre los 106 escenarios y 118 casos de la spec.

## Corridas del 2026-12-08

| Comando, en el worktree del Back | Resultado |
| --- | --- |
| `uv run --frozen --no-build pytest -q -p no:cacheprovider` antes del cambio (`develop` `d8fb36a`) | 3440 aprobadas, 18 omitidas y 0 fallas |
| La misma corrida al cierre de las P1 | 3571 aprobadas, 18 omitidas y 0 fallas (131 pruebas más que antes) |
| `ABET_FRONT_RAIZ=<Front de la 017> uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_lectura_gherkin_es.py tests/aceptacion/pasos/test_matriz_cumplimiento_feature.py` | 354 aprobadas y 0 fallas |
| `bash scripts/preflight.sh` | Sin fallas |
| `bash db/pruebas/correr_pruebas.sh`, en la Mac con su clúster desechable propio (enmienda del 2026-12-08) | «RESULTADO: todo pasó», con V1_17 aplicada en sus cuatro bases desechables (entrada de `MEMORIA.md` del 2026-12-08 21:29, antes de las correcciones de la revisión) |
| Los cinco humos del Front (`humo`, `humo_csv`, `humo_ambiental`, `humo_zip` y `humo_quimica`) contra `scripts/api_local.sh --sin-https` del Back, con `EXIGIR_CLASIFICACION` en 0 y en 1 | `humo` y `humo_csv` 6 aprobadas y 1 omitida, `humo_ambiental` 1, `humo_zip` 5 y `humo_quimica` 11, iguales con los dos valores (misma entrada de `MEMORIA.md`) |
| `uv run --frozen --no-build python scripts/matriz_cumplimiento.py --front <Front de la 017> --comprobar` | 32 historias, 237 escenarios, 127 reglas y 0 huecos, sin regenerar `cumplimiento.md` |

Corridas de las correcciones de la revisión adversarial, también del 2026-12-08.

| Comando, en el worktree del Back | Resultado |
| --- | --- |
| `tests/aceptacion/pasos/test_clasificacion_feature.py` | 56 aprobadas, sin escenarios nuevos |
| `tests/test_api_mejora.py` | 116 aprobadas (101 de partida y 15 nuevas) |
| `tests/test_mejora_base.py` | 137 aprobadas (135 de partida y 2 nuevas) |
| `tests/aceptacion/pasos/test_lectura_gherkin_es.py` | 313 aprobadas, con el paso cambiado de `base_y_catalogo.feature` |
| Los seis archivos de T034 (`test_api_cargas.py`, `test_rutas_protegidas.py` y los cuatro de pasos migrados con `C.clasificar`) | 165 aprobadas |
| Suite completa con `exigir_clasificacion` forzado en 1 por omisión y con la variable ausente o vacía, antes de migrar | 16 fallas, 3572 aprobadas y 18 omitidas en 481 s. Cinco fallas esperadas (las pruebas que fijan el 0 por omisión) y 11 de pruebas que declaran sin categorías, que se migraron. Tras migrarlas, `tests/test_api_mejora.py` pasa 116 con la exigencia forzada y 116 con los ajustes normales |

La corrida final cubre el árbol de trabajo que entra en el commit de las correcciones, del 2026-12-08 (T060). La suite con `ABET_FRONT_RAIZ` corrió después de cerrar este archivo, `tasks.md`, `mejora.spec.md` y `MEMORIA.md`.

| Comando | Resultado |
| --- | --- |
| `uv run --frozen --no-build pytest -q -p no:cacheprovider tests`, en el worktree del Back | 3588 aprobadas, 18 omitidas y 0 fallas en 502 s (17 más que al cierre de las P1) |
| `ABET_FRONT_RAIZ=<Front de la 017> uv run --frozen --no-build pytest -q -p no:cacheprovider`, en el worktree del Back | 3591 aprobadas, 15 omitidas y 0 fallas en 515 s. Las 3 omitidas menos que en la fila anterior son las que piden `ABET_FRONT_RAIZ` |
| `bash db/pruebas/correr_pruebas.sh`, en la Mac con su clúster desechable propio | «RESULTADO: todo pasó» |
| `uv run --frozen --no-build python scripts/matriz_cumplimiento.py --front <Front de la 017> --comprobar` | 32 historias, 237 escenarios, 127 reglas, 10 escenarios pendientes con su razón y 0 huecos |
| `bash scripts/preflight.sh` | «Revisión previa sin fallas (todo)», con el aviso de que sin `HUELLAS_CORREOS_PROHIBIDOS` la regla del correo real no se revisó |
| `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, `tests/test_barrido_017.py` y `tests/test_categorias.py` | 320 aprobadas |
| `npm run build` y `CI=1 npx vitest run`, en el worktree del Front (`ead12a9`) | 47 archivos, 738 aprobadas y 1 pendiente, sin fallas |

Cada prueba nueva se vio fallar antes del código. Los 44 escenarios fallaban con la migración V1_17 ausente, y las pruebas de la variable `EXIGIR_CLASIFICACION`, del catálogo y del ayudante `declarar()` fallaban por falta de la función o del argumento. Nueve pruebas anteriores de forma exacta (rutas 14 y 16, columnas de V1_15 y paso de la 412) se ajustan a las claves nuevas sin cambiar lo que comprueban.

## Escenario, prueba y resultado

Los tres `.feature` P1 del Back reúnen 44 escenarios y 56 casos, y los 44 quedan enlazados con `@scenario` en `tests/aceptacion/pasos/test_clasificacion_feature.py`. Una prueba de `test_lectura_gherkin_es.py` falla si un escenario P1 del Back pierde su enlace. Los diez `.feature` de la 017 quedan registrados con 106 escenarios y 118 casos, 82 en pytest-bdd, 18 en Vitest y 6 en Playwright. Los dos `.feature` P1 del Front (`p4_clasifica.feature` con 16 escenarios y `guias_docentes.feature` con 4) suman 20 escenarios y 20 casos, que con los 44 escenarios y 56 casos del Back dan los 64 escenarios y 76 casos de las P1. Las filas del Front citan las pruebas del repositorio del Front, y su resultado sale de las entradas de `MEMORIA.md` del Front del 2026-12-08 (20:45, 20:48, 20:49, 20:54 y 21:08), que dan 27 de 27 en `tests/spec017` y 738 pruebas de Vitest en verde. Antes del código, 16 de 21 pruebas de `tests/spec017` estaban en rojo.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-143 | `base_y_catalogo.feature` · V1_17 agrega las dos listas con valor vacío y no cambia las filas anteriores | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_v1_17_agrega_las_listas` | pasa |
| US-143 | `base_y_catalogo.feature` · La base rechaza una lista que no es canónica en las dos tablas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_la_base_rechaza_una_lista_ajena` | pasa en los 7 ejemplos. El ejemplo {NULL} manda un elemento nulo y no la cadena «NULL» (revisión del 2026-12-08)  |
| US-143 | `base_y_catalogo.feature` · La lista vacía y la lista de las cuatro categorías en su orden son canónicas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_vacia_y_completa_son_canonicas` | pasa |
| US-143 | `base_y_catalogo.feature` · Una declaración trae las dos listas llenas juntas o vacías juntas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_la_declaracion_clasifica_las_dos_o_ninguna` | pasa |
| US-143 | `base_y_catalogo.feature` · El borrador admite una sola lista llena y texto sin categoría | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_el_borrador_admite_una_sola_lista` | pasa |
| US-143 | `base_y_catalogo.feature` · abet_app escribe las listas del borrador y no corrige una declaración | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_permisos_de_abet_app` | pasa |
| US-143 | `base_y_catalogo.feature` · crear_rol_app.sql se detiene si sobra o falta un permiso de las columnas nuevas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_crear_rol_app_se_detiene` | pasa |
| US-143 | `base_y_catalogo.feature` · En una base anterior a V1_17 el archivo de roles no da permisos sobre las listas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_crear_rol_app_antes_de_v1_17` | pasa. Compara con la foto fija `PERMISOS_DE_LA_016` (59 entradas), tomada de `crear_rol_app.sql` de `develop` aplicado a una base en V1_16 (revisión del 2026-12-08)  |
| US-143 | `base_y_catalogo.feature` · abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_execute_de_la_funcion` | pasa. El Dado revoca a PUBLIC el EXECUTE de la función y comprueba que `has_function_privilege('public', ...)` es falso, así que los Entonces positivos dependen de la concesión de `crear_rol_app.sql` (revisión del 2026-12-08)  |
| US-144 | `base_y_catalogo.feature` · La ruta 14 entrega el catálogo con su ayuda en un orden fijo | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_la_ruta_14_entrega_el_catalogo` | pasa |
| US-144 | `base_y_catalogo.feature` · El catálogo es el mismo para el profesor, la coordinación y una carga sin texto | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_el_catalogo_es_el_mismo_para_todos` | pasa |
| US-144 | `base_y_catalogo.feature` · El catálogo del Back y el CHECK de la base dicen lo mismo | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_catalogo_y_check_coinciden` | pasa |
| US-144 | `base_y_catalogo.feature` · La ayuda usa solo el alcance con respaldo y avisa que no se escriban personas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_la_ayuda_usa_el_alcance_con_respaldo` | pasa |
| US-145 | `borrador_clasificado.feature` · El profesor guarda categorías en la causa y en la acción y la ruta 14 las devuelve en el orden del catálogo | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_guarda_y_devuelve_en_orden` | pasa |
| US-145 | `borrador_clasificado.feature` · Una clave de categorías ausente deja la lista vacía | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_clave_ausente` | pasa |
| US-145 | `borrador_clasificado.feature` · El borrador admite un PI con texto y sin categoría | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_texto_sin_categoria` | pasa |
| US-145 | `borrador_clasificado.feature` · Un PI ausente del cuerpo queda con sus categorías vacías | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_pi_ausente` | pasa |
| US-145 | `borrador_clasificado.feature` · Una lista inválida se rechaza con 422, sin repetir el valor y sin cambiar nada | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_lista_invalida` | pasa en los 7 ejemplos |
| US-145 | `borrador_clasificado.feature` · La forma de las categorías se revisa antes del 409 de una carga no publicada | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_forma_antes_del_409` | pasa |
| US-145 | `borrador_clasificado.feature` · Una categoría que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_check_del_borrador_sale_como_422` | pasa |
| US-145 | `borrador_clasificado.feature` · El borrador de una carga que ya no está PUBLICADA devuelve las categorías sueltas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_categorias_sueltas` | pasa |
| US-145 | `borrador_clasificado.feature` · Dos pestañas con la misma versión no se pisan las categorías | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_dos_pestanas` | pasa |
| US-145 | `borrador_clasificado.feature` · La coordinación que no dicta la sección no recibe las categorías del borrador | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_coordinacion_sin_borrador` | pasa |
| US-147 | `borrador_clasificado.feature` · La carga que reemplaza hereda el texto y las categorías con el tipo de su semáforo | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_hereda_texto_y_categorias` | pasa |
| US-147 | `borrador_clasificado.feature` · La herencia desde una declaración sin clasificar trae las listas vacías | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_hereda_sin_clasificar` | pasa |
| US-147 | `borrador_clasificado.feature` · Una categoría sin su texto no se hereda | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_categoria_sin_texto_no_se_hereda` | pasa |
| US-147 | `borrador_clasificado.feature` · Si el tipo del PI cambia las categorías se heredan igual que el texto | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_hereda_con_otro_tipo` | pasa |
| US-147 | `borrador_clasificado.feature` · Sin declaración se heredan las categorías del borrador de la carga anterior | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_hereda_del_borrador` | pasa |
| US-147 | `borrador_clasificado.feature` · La coordinación que reemplaza no ve el texto ni las categorías heredadas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_coordinacion_no_ve_lo_heredado` | pasa |
| US-146 | `declarar_clasificado.feature` · Con la exigencia encendida, declarar con un PI sin clasificar responde 422 | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_exigencia_un_pi_sin_clasificar` | pasa |
| US-146 | `declarar_clasificado.feature` · Con la exigencia encendida, una sola lista vacía en un PI también responde 422 | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_exigencia_una_lista_vacia` | pasa |
| US-146 | `declarar_clasificado.feature` · El 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_orden_de_los_422` | pasa. La segunda declaración llega al 422 de la clasificación y la tercera al de cabida, con un control positivo con categorías (revisión del 2026-12-08)  |
| US-146 | `declarar_clasificado.feature` · Con la exigencia encendida, la declaración guarda las categorías de cada PI, también en una buena práctica | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_declara_con_categorias` | pasa |
| US-146 | `declarar_clasificado.feature` · Con la exigencia apagada, declarar sin categorías se admite y deja las listas vacías | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_apagada_declara_sin_categorias` | pasa |
| US-146 | `declarar_clasificado.feature` · Con la exigencia apagada, un PI con una sola lista llena responde el mismo 422 | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_apagada_una_lista_llena` | pasa |
| US-146 | `declarar_clasificado.feature` · Una declaración a medias que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_check_de_la_declaracion_sale_como_422` | pasa |
| US-146 | `declarar_clasificado.feature` · Reclasificar es declarar otra vez y la declaración anterior sigue guardada | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_reclasificar` | pasa |
| US-146 | `declarar_clasificado.feature` · Una declaración anterior a V1_17 se lee con las listas vacías y sin otro cambio de forma | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_declaracion_anterior` | pasa |
| US-146 | `declarar_clasificado.feature` · EXIGIR_CLASIFICACION con un valor ajeno impide el arranque | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_valor_ajeno_impide_el_arranque` | pasa |
| US-146 | `declarar_clasificado.feature` · EXIGIR_CLASIFICACION vacía o en blanco equivale a 0 | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_vacia_equivale_a_0` | pasa |
| US-146 | `declarar_clasificado.feature` · El R-17 de una declaración clasificada sale igual celda por celda que el de una sin clasificar | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_r17_igual` | pasa |
| US-146 | `declarar_clasificado.feature` · El texto oficial NO_LOGRADO del R-17 no cambia | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_no_logrado_no_cambia` | pasa |
| US-146 | `declarar_clasificado.feature` · Un Front anterior, sin categorías, declara con la exigencia apagada y recibe el 422 con la encendida | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_front_anterior` | pasa. El Entonces «a secas» tiene su paso propio (revisión del 2026-12-08)  |
| US-146 | `declarar_clasificado.feature` · El 422 de la clasificación y el registro no repiten el texto ni las categorías | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_422_sin_repetir_texto` | pasa |
| US-148 | `p4_clasifica.feature` · P4 muestra por campo un grupo de casillas con la ayuda de cada categoría | `tests/spec017/p4_clasifica.test.tsx` (mismo título) y, como complementaria, «El teclado recorre cada grupo en el orden leyenda, resumen y cuatro casillas», más `e2e/clasificacion_p4.spec.ts` para la descripción accesible real | pasa |
| US-148 | `p4_clasifica.feature` · Marcar casillas guarda las categorías con el texto en el mismo PUT | `tests/spec017/p4_clasifica.test.tsx` (mismo título) y `tests/spec017/p4_revision.test.tsx` para salir de P4 antes de 2,5 s en Safari y Firefox de macOS | pasa. La de salir de P4 sin foco estaba en rojo antes de `ead12a9` |
| US-148 | `p4_clasifica.feature` · «Guardar declaración» queda deshabilitado hasta que cada PI tenga una categoría en la causa y en la acción | `tests/spec017/p4_clasifica.test.tsx` (mismo título) y, para el texto de lo que falta, `p4_revision.test.tsx` con 1, 3, 4 y 12 campos y con seis PI | pasa. Las pruebas de 4 y 12 campos y de seis PI estaban en rojo antes de `ead12a9` |
| US-148 | `p4_clasifica.feature` · El 422 de la ruta 16 muestra su detail | `tests/spec017/p4_clasifica.test.tsx` (mismo título), `p4_revision.test.tsx` para que el rechazo siga hasta que el PUT responde y `e2e/clasificacion_p4.spec.ts` a 375 y 1100 px | pasa. El rechazo que persiste estaba en rojo antes de `ead12a9` |
| US-148 | `p4_clasifica.feature` · Las categorías heredadas llegan marcadas | `tests/spec017/p4_clasifica.test.tsx` (mismo título) | pasa |
| US-148 | `p4_clasifica.feature` · Quien no edita la sección no ve casillas | `tests/spec017/p4_clasifica.test.tsx` (mismo título) | pasa |
| US-148 | `p4_clasifica.feature` · El 409 de otra pestaña conserva las categorías al elegir el texto guardado o el de la pantalla | `tests/spec017/p4_clasifica.test.tsx` (mismo título, dos casos) | pasa en los 2 casos |
| US-148 | `p4_clasifica.feature` · Llevar el texto a la carga N conserva las categorías marcadas | `tests/spec017/p4_clasifica.test.tsx` (mismo título) | pasa |
| US-148 | `p4_clasifica.feature` · A 375 px los grupos de casillas no desplazan la página a lo ancho | `e2e/clasificacion_p4.spec.ts`, «A ${ancho} px los grupos de casillas no desplazan la página a lo ancho y se recorren con el teclado» (375 y 1100 px) | pasa con la API simulada, con objetivos de 44 px, orden del foco, foco visible y colores forzados. No consta una corrida de esta prueba contra la API local con base desechable |
| US-148 | `p4_clasifica.feature` · Con un Back anterior sin categorías P4 queda como hoy | `tests/spec017/p4_clasifica.test.tsx` (mismo título) | pasa |
| US-148 | `p4_clasifica.feature` · Con un Back anterior el PUT no trae claves de categorías | `tests/spec017/p4_clasifica.test.tsx` (mismo título) y `e2e/clasificacion_p4.spec.ts`, «con un Back anterior a la 017 clasificarTodo no hace nada y el PUT no trae categorías» | pasa. La aserción de que hubo al menos un guardado (`guardados > 0`) se agrega por un hallazgo de OpenCode |
| US-148 | `p4_clasifica.feature` · Los humos que declaran marcan una categoría en cada campo | `e2e/clasificacion_p4.spec.ts`, «clasificarTodo marca una categoría en la causa y otra en la acción de cada PI, y declararSiHaceFalta declara», y los cinco humos del Front que llaman a `clasificarTodo()` | pasa. Los cinco humos corrieron contra la API local con la exigencia en 0 y en 1 (tabla de corridas) |
| US-149 | `p4_clasifica.feature` · La declaración vigente muestra las categorías con su nombre escrito | `tests/spec017/p4_clasifica.test.tsx` (mismo título) y `e2e/clasificacion_p4.spec.ts` a 375 y 1100 px | pasa |
| US-149 | `p4_clasifica.feature` · La coordinación ve las insignias y ninguna casilla es editable | `tests/spec017/p4_clasifica.test.tsx` (mismo título) | pasa |
| US-149 | `p4_clasifica.feature` · P4 avisa que la declaración vigente no está clasificada | `tests/spec017/p4_clasifica.test.tsx` (mismo título) | pasa |
| US-149 | `p4_clasifica.feature` · La coordinación ve «Sin clasificar» sin el aviso dirigido al profesor | `tests/spec017/p4_clasifica.test.tsx` (mismo título) | pasa |
| US-150 | `guias_docentes.feature` · Las dos guías nombran las cuatro categorías y la regla de declarar | `tests/spec017/guias_docentes.test.ts` (mismo título) | pasa. Falló 3 de 4 con las guías anteriores y pasa 4 de 4 |
| US-150 | `guias_docentes.feature` · Las guías explican la reclasificación y piden no escribir personas | `tests/spec017/guias_docentes.test.ts` (mismo título) | pasa |
| US-150 | `guias_docentes.feature` · La guía de Química trae el paso nuevo y el 422 en su tabla de errores | `tests/spec017/guias_docentes.test.ts` (mismo título) | pasa |
| US-150 | `guias_docentes.feature` · Cada texto de pantalla que citan las guías existe en el Front o en el contrato | `tests/spec017/guias_docentes.test.ts` (mismo título), con `cotejar` de `tests/spec008/cotejo_guia.ts`, y el cotejo de `tests/spec008`, `spec012` y `spec013` (144 pruebas) | pasa |

## Pruebas de apoyo

| Tarea | Prueba | Resultado |
| --- | --- | --- |
| T015 | `tests/test_api_sesion.py` (valores de `EXIGIR_CLASIFICACION`) y `tests/test_env_example.py` | pasan |
| T030 | `tests/test_categorias.py` (orden, forma de `como_json()`, ayuda y aviso) | pasa |
| T034 | `tests/test_mejora_base.py::test_us146_declarar_guarda_las_categorias_que_se_le_dan_y_vacias_las_demas` | pasa |
| T041 | `tests/test_barrido_017.py` (con un texto de control que prueba que el barrido ve un código y un correo ajenos) | pasa |
| T020 | `tests/test_mejora_base.py::test_us143_el_bloque_do_final_de_v1_17_da_execute_al_rol_que_existe` y `::test_us143_el_bloque_do_final_de_v1_17_no_falla_ni_concede_si_el_rol_no_existe`, que corren el único bloque DO de V1_17 con el rol de la base desechable | pasan |
| T032 | `tests/test_api_mejora.py::test_br_mejora_19_y_20_violacion_lleva_cada_check_de_las_listas_a_su_422` (3 casos), `::test_br_mejora_19_y_20_violacion_no_traga_un_check_ajeno` y `::test_br_mejora_20_el_check_de_las_categorias_de_la_declaracion_sale_como_422_y_el_registro_no_repite_nada` (FR-040) | pasan |
| T032 | `tests/test_api_mejora.py::test_br_mejora_19_un_pi_repetido_manda_sobre_una_categoria_ajena` y `::test_br_mejora_19_una_categoria_ajena_manda_sobre_una_repetida_en_otra_lista` (4 casos), el orden de 20.4 | pasan |
| T032 | `tests/test_api_mejora.py::test_br_mejora_19_el_esquema_openapi_de_la_ruta_15_nombra_las_dos_listas_de_categorias` | pasa |
| T033 | `tests/test_api_mejora.py::test_br_mejora_20_con_la_exigencia_una_version_vieja_sin_categorias_responde_el_409_y_no_el_422_de_clasificar` y `::test_br_mejora_20_con_la_exigencia_un_texto_que_normalizar_rechaza_responde_clasifique`, el orden de 20.5 | pasan |
| T033 | `tests/test_api_mejora.py::test_br_mejora_20_con_la_exigencia_un_pi_sin_calificados_queda_exento_de_clasificar` (FR-042) | pasa |
| T034 | `tests/cargas_de_prueba.py::clasificar` en `tests/test_api_cargas.py`, `tests/test_api_mejora.py` y los pasos de `test_declaracion_feature.py`, `test_r17_desde_la_base_feature.py`, `test_coordinacion_que_dicta_feature.py` y `test_privacidad_del_nombre_feature.py` | pasan |
| T062 | `tests/test_api_mejora.py::test_br_mejora_20_la_ruta_20_sale_igual_con_una_carga_declarada_con_categorias_y_otra_sin_ellas` y, para el R-17, `tests/aceptacion/pasos/test_clasificacion_feature.py::test_r17_igual` | pasan |

## Hallazgo de la spec y hecho de Neon

El texto de T021 preveía que `ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC` basta para que el INSERT falle con el SQLSTATE 42501 sin la concesión. En PostgreSQL 18 esa orden no quita el EXECUTE que PUBLIC recibe por defecto sobre una función nueva, porque un permiso por defecto de un esquema solo suma a los globales. El escenario «abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto» arma el peor caso con un `REVOKE EXECUTE ... FROM PUBLIC` explícito sobre la función, y con él el INSERT falla con 42501 sin la concesión y pasa con ella. La concesión de V1_17 y de `crear_rol_app.sql` queda como pedía la spec.

La revisión adversarial encontró además que FR-036, el plan y BR-MEJORA-24 afirmaban que la función nace sin EXECUTE para PUBLIC y que el Back 0.4.x se rompe sin la concesión. El 2026-12-08 se comprobó en las dos ramas de Neon, con consultas de solo lectura, que `pg_default_acl` solo tiene entradas de `cloud_admin` para el esquema `public` y ninguna del esquema `abet`, que el esquema `abet` todavía no tiene ninguna función y que la última migración aplicada es V1_16. Por eso PUBLIC conserva el EXECUTE sobre `abet.categorias_canonicas` cuando V1_17 la crea, y la concesión explícita de `crear_rol_app.sql` y del bloque DO de V1_17 es una defensa por si alguien revoca ese EXECUTE a PUBLIC. No es lo que evita que el Back 0.4.x se rompa. La enmienda fechada del 2026-12-08 está en `spec.md` (Clarifications y FR-036), `plan.md` (paso 1 del orden de despliegue y riesgo «Permisos de `abet_app`»), `mejora.spec.md` (BR-MEJORA-24), `tasks.md` (T021) y los comentarios de V1_17 y `crear_rol_app.sql`, y `db/README.md` ya decía lo correcto.

## Revisión adversarial del 2026-12-08

La revisión de un modelo distinto del autor (T040 y T057) fue un flujo adversarial de diez agentes Claude Opus sobre el diff de un autor Claude Sonnet, que intentaron refutar cada hallazgo antes de confirmarlo, más Copilot gpt-6-luna, que no encontró defectos. Sus resultados salieron de `/private/tmp/claude-501/s/596377546454/scratchpad/revision_back_017/resultado.json`, con 17 hallazgos confirmados, ninguno descartado y 10 brechas. Cada hallazgo se resolvió en la rama, y la tabla dice cómo y con qué protección. «Mutación» es un cambio temporal del código que protege la prueba, que se deshizo y que hace fallar la prueba.

| Código | Hallazgo o brecha | Resolución | Prueba | Mutación y resultado |
| --- | --- | --- | --- | --- |
| C0 y C13 | Los comentarios de V1_17 y de `crear_rol_app.sql` decían que sin la concesión cada INSERT y UPDATE falla con 42501 (falso sin la revocación a PUBLIC) | Comentarios corregidos con el hecho de Neon, sin cambiar SQL ejecutable. Enmienda fechada en `spec.md`, `plan.md`, `mejora.spec.md` y `tasks.md` | Ninguna, son comentarios | No aplica |
| C1, C4 y B1 | El escenario «abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC» no corría `crear_rol_app.sql` sin el EXECUTE de PUBLIC, y sus Entonces positivos pasaban por PUBLIC | El Dado revoca a PUBLIC el EXECUTE de la función y comprueba que `has_function_privilege('public', ...)` es falso. El paso Gherkin cambia y se registra en `spec.md` | `test_clasificacion_feature.py::test_execute_de_la_funcion` | Copia de `crear_rol_app.sql` sin la concesión ni la comprobación final. Falla el Entonces positivo (`has_function_privilege` da falso). Con la comprobación intacta, el archivo mismo se detiene |
| C2 | Tres comentarios de `app/rutas/mejora.py` citaban una BR-MEJORA equivocada | Corregidos en las líneas 282, 396 y 541, a BR-MEJORA-19, 20 y 21 según la función | Ninguna, son comentarios | No aplica |
| C3 | El escenario del orden de los 422 nunca llegaba al 422 de cabida, porque 800 caracteres sin saltos caben | El Cuando arma el 5.1 con causa y acción de 800 caracteres con saltos de línea y suma el control positivo con categorías, que responde el 422 de cabida | `test_clasificacion_feature.py::test_orden_de_los_422` | `_revisar_clasificacion` después de la cabida. Falla porque responde el 422 de cabida |
| C5 | Ninguna prueba fijaba el 409 de la versión y los 422 de `normalizar()` frente a «Clasifique…» con la exigencia en 1 | Dos pruebas, una con una versión vieja sin categorías y otra con un carácter de control sembrado por el dueño | `test_api_mejora.py::test_br_mejora_20_con_la_exigencia_una_version_vieja_sin_categorias_responde_el_409_y_no_el_422_de_clasificar` y `::test_br_mejora_20_con_la_exigencia_un_texto_que_normalizar_rechaza_responde_clasifique` | Revisión de la clasificación antes del 409, y después de `normalizar()`. Responden 422 donde se espera 409, y el texto de `normalizar()` donde se espera «Clasifique…». Las dos fallan |
| C6 | El ejemplo {NULL} del esquema mandaba la cadena «NULL» y no un elemento nulo | `_literal()` devuelve `None` para el elemento NULL sin comillas, y el paso asegura que `None` llega solo en ese ejemplo | `test_clasificacion_feature.py::test_la_base_rechaza_una_lista_ajena` (caso {NULL}) | `categorias_canonicas` con `array_remove(lista, NULL)`, que ignora nulos, en una copia de las migraciones. Con el `_literal` nuevo falla solo {NULL}, y con el viejo pasaban los siete casos |
| C7 y B5 | FR-040. `_violacion()` llevaba `ck_mejora_declaracion_pi_categorias` a «La categoría no pertenece al catálogo.» | `_violacion()` manda `ck_mejora_borrador_pi_categorias` a la categoría ajena y los dos CHECK de la declaración a «Clasifique…». Es el único cambio de producción de esta revisión, aparte de comentarios | `test_api_mejora.py::test_br_mejora_19_y_20_violacion_lleva_cada_check_de_las_listas_a_su_422` (3 casos), `::test_br_mejora_19_y_20_violacion_no_traga_un_check_ajeno` y `::test_br_mejora_20_el_check_de_las_categorias_de_la_declaracion_sale_como_422_y_el_registro_no_repite_nada` | Mapeo anterior. Fallan 2 pruebas |
| C8 | «abet_app conserva exactamente los permisos de la 016» comparaba el archivo de la 017 consigo mismo | `PERMISOS_DE_LA_016` es la foto fija de 59 entradas de `crear_rol_app.sql` de `develop` (blob 48709b4, del merge #86) aplicado a una base en V1_16 | `test_clasificacion_feature.py::test_crear_rol_app_antes_de_v1_17` | Copia de `crear_rol_app.sql` con un `GRANT DELETE ON abet.carga_fila` de más. Con la lista fija falla, sin ella pasaba |
| C9 | T040 marcada como hecha con la revisión de un modelo distinto del autor pendiente | La revisión ocurrió. Fue el flujo adversarial de diez agentes Claude Opus sobre el diff de un autor Claude Sonnet, más Copilot gpt-6-luna, que no encontró defectos, y T040 queda marcada con esa nota | Ninguna, es la revisión misma | No aplica |
| C10 y B3 | T070 marcada con 44 de los 64 escenarios P1 | Las 20 filas del Front de esta tabla, con su prueba y su resultado | Las filas del Front de arriba | No aplica |
| C11 y B0 | T034 y FR-048 a medias, con pruebas que declaran por la ruta 16 sin categorías | Migración con `C.clasificar` en seis archivos y una corrida con la exigencia forzada en 1, que dejó 16 fallas (5 esperadas y 11 migradas). Tras migrar, `tests/test_api_mejora.py` pasa con la exigencia forzada y con la normal | `cargas_de_prueba.py::clasificar` y los archivos de T034 | `clasificar()` sin categorías. Fallan 3 pruebas de `test_declaracion_feature.py`. Las otras migraciones solo se protegen con la exigencia forzada, que fue la mutación de esa corrida |
| C12 y B9 | `tasks.md` no reflejaba T021 ni las tareas hechas del Front, y los encabezados de estado seguían en propuesta | T021 enmendado con el archivo real de la prueba y el REVOKE explícito, tareas del Front marcadas con su commit y estado aprobado en `tasks.md`, `spec.md` y `specs/README.md` | Ninguna, son documentos | No aplica |
| C14 | `MEMORIA.md` decía que ningún archivo de `db/` ni de `abet_carga/` cambió después de las 21:24, y el mismo commit los cambia | Los únicos cambios posteriores a `718b999` en esas carpetas son de comentario y docstring. La entrada de `MEMORIA.md` de las correcciones lo corrige y cita la de las 21:29 | Ninguna | No aplica |
| C15 | `audit.md` y T060 no reflejaban la corrida de `correr_pruebas.sh` | La corrida figura en la tabla de corridas y la línea sale de «Lo que no se verificó». T060 queda marcada con la corrida final | Ninguna | No aplica |
| C16 | T062 marcada sin comprobar la ruta 20 | La ruta 20 (`GET /api/resumen-curso`, solo coordinación, armada sobre `cifras_del_curso()` y `v_r17_por_pi`) sale igual con una carga declarada con categorías y otra sin ellas | `test_api_mejora.py::test_br_mejora_20_la_ruta_20_sale_igual_con_una_carga_declarada_con_categorias_y_otra_sin_ellas` | Una clave nueva con el conteo de filas clasificadas en `app/rutas/resumen_curso.py`. Falla |
| B2 | Nadie corría el bloque DO final de V1_17 | Dos pruebas que extraen el único bloque DO de V1_17 y reemplazan el literal `abet_app` por el rol de la base desechable | `test_mejora_base.py::test_us143_el_bloque_do_final_de_v1_17_da_execute_al_rol_que_existe` y `::test_us143_el_bloque_do_final_de_v1_17_no_falla_ni_concede_si_el_rol_no_existe` | Copia de V1_17 con `GRANT` cambiado por `REVOKE`, y otra con la condición «OR true». Falla la primera en el primer caso y la segunda con `UndefinedObject` en el segundo |
| B4 | La sección Verification de `mejora.spec.md` no registraba la corrida | La línea fechada de las P1 registra las cifras de la corrida final | Ninguna | No aplica |
| B6 | Con la exigencia en 1, un PI sin calificados queda exento y no tenía prueba | Carga SIN_5_3 con categorías en el 5.1 y el 5.2. Responde 201 con dos filas | `test_api_mejora.py::test_br_mejora_20_con_la_exigencia_un_pi_sin_calificados_queda_exento_de_clasificar` | `_revisar_clasificacion` recorre todos los textos del borrador. Responde 422 y falla |
| B7 | El orden de los pasos 5 a 7 de 20.4 en la ruta 15 no tenía prueba | PI repetido junto con categoría ajena, y cuatro combinaciones de ajena en una lista y repetida en la otra | `test_api_mejora.py::test_br_mejora_19_un_pi_repetido_manda_sobre_una_categoria_ajena` y `::test_br_mejora_19_una_categoria_ajena_manda_sobre_una_repetida_en_otra_lista` (4 casos) | `_revisar_categorias` antes de la revisión del PI repetido, y repetida antes de ajena. Falla la primera prueba y el caso `ajena0-repetida0` |
| B8 | El esquema OpenAPI de la ruta 15 no tenía prueba de las dos listas | La prueba exige `categorias_causa` y `categorias_accion` como arreglos de textos opcionales y que la ruta 16 siga con la única propiedad `version` | `test_api_mejora.py::test_br_mejora_19_el_esquema_openapi_de_la_ruta_15_nombra_las_dos_listas_de_categorias` | Quitar las dos listas de `_CUERPO_DEL_BORRADOR`. Falla |

Los códigos C son los de la lista `confirmados` de `resultado.json` y los B los de la lista `brechas`, los dos contados desde 0 y con las brechas que repiten un hallazgo unidas a su fila.

### Pruebas de Playwright del Front de `ead12a9`

Las 10 pruebas de `e2e/clasificacion_p4.spec.ts` que cambia `ead12a9` pasan con el `src/` anterior (`c4a954b`) y con el nuevo, con la misma API simulada, y todo el proyecto `otros` da el mismo resultado en las dos copias (54 aprobadas, 3 fallas de los humos que piden la API real y 3 omitidas). Son guardas de regresión de lo que miden (contrastes, colores forzados, alto de la región, ausencia de desplazamiento) y no demuestran por sí solas el arreglo de `src/`. Lo protegen 7 pruebas de Vitest, y una corrida del 2026-12-08 a las 22:27 lo comprueba con dos copias del Front que comparten las pruebas de `ead12a9`, una con el `src/` de `c4a954b` y otra con el de `ead12a9` (`CI=1 npx vitest run`). Con el `src/` anterior fallan 9 de las 739 pruebas, y con el nuevo fallan 2. Las 7 que se arreglan son de la 017, una de `tests/spec017/p4_clasifica.test.tsx` (el texto de lo que falta nombra los primeros campos sin clasificar) y seis de `tests/spec017/p4_revision.test.tsx` (la casilla marcada sin foco se guarda al dejar P4, la región de estado existe desde el primer dibujo, el mensaje de error sigue mientras sale el siguiente guardado, los textos de 4 y de 12 campos y seis PI sin marcar). Las otras 2, de `tests/spec014/identidad_visual.test.tsx` y `tests/spec008/sistema_visual.test.tsx`, fallan igual en las dos copias con «falta dist/, corra npm run build antes de npm test», porque las copias no tienen `dist/`, y no dependen del cambio. La corrida confirma el conteo de la entrada del 2026-12-08 21:08 de `MEMORIA.md` del Front.

## Lo que no se verificó

- La CI de la rama, que corre recién con el PR. `db/pruebas/correr_pruebas.sh` corre en la Mac con su clúster desechable y en la CI (enmienda del 2026-12-08), no en el Windows, y el despliegue en Neon, que ninguna tarea del Back toca, sale del Windows en T081 y T082.
- El arnés local de los cinco cursos de Ambiental (fuera de git, con datos inventados, la API local y un clúster desechable) pasó con la exigencia en 0 y en 1 sobre `8912ef8` y `ead12a9`, antes de las correcciones. Después de ese arnés, el único cambio de producción es `_violacion()`, que responde cuando un CHECK de la base rechaza una lista que la API dejó pasar, y el recorrido del arnés no llega a ese caso.
- Una corrida de `e2e/clasificacion_p4.spec.ts` contra la API local del Back con base desechable. Solo corrió con la API simulada, y los cinco humos sí corrieron contra la API local.
- Una lectura con un lector de pantalla real del «+» y el «−» del disclosure y de la descripción con el disclosure cerrado, que `MEMORIA.md` del Front deja pendiente.
- La rama «otro usuario» de `descartaAlSalir` del Front, que no tiene prueba propia (`MEMORIA.md` del Front).
- `ruff` y `mypy`, que el entorno local no instala.

## Parte P2, síntesis por PI del R-18 (2026-12-09)

Esta parte cruza los 42 escenarios P2 de la spec 017 (US-151 a US-156 y el escenario de datos inventados de SC-033, 42 casos) con la prueba que los comprueba y su resultado, y con ella el archivo cubre los 106 escenarios y 118 casos de la spec. La construcción está en `feat/017-p2-sintesis` del Back, sobre `develop` `6ecaa1c`, y en la rama del mismo nombre del Front, sobre `develop` `c07f82c`, las dos con la 0.5.0. Los 38 escenarios P2 del Back quedan enlazados con `@scenario` en `tests/aceptacion/pasos/test_r18_feature.py` (US-151), `test_sintesis_por_pi_feature.py` (US-152 a US-154) y `test_controles_017_feature.py` (US-155 y SC-033), y una prueba de `test_lectura_gherkin_es.py` falla si uno pierde su enlace o si su título se repite en otro archivo. Los 4 escenarios de US-156 son del humo de Playwright del Front.

### Corridas del 2026-12-09

| Comando | Resultado |
| --- | --- |
| `ABET_FRONT_RAIZ=<Front de la P2> uv run --frozen --no-build pytest -q -p no:cacheprovider`, en el worktree del Back, antes del cambio (`develop` `6ecaa1c`) | 3591 aprobadas, 15 omitidas y 0 fallas en 634 s |
| La misma corrida con las P2, la primera vez | 82 fallas, 3567 aprobadas y 15 omitidas. Las 82 salen de seis listas fijas de consultas de control que llegaban hasta Q22 (`conftest.py` de los pasos, `test_carga.py`, `test_demo_punta_a_punta.py`, `test_resultados_feature.py`, `test_base_neon_feature.py` y `test_reemplazo_y_cargas_feature.py`), que pasan a Q23 |
| La misma corrida con las seis listas en Q23 | 3648 aprobadas, 15 omitidas y 1 falla en 549 s. La falla es `tests/test_barrido_017.py`, que tomó por códigos de estudiante los ocho dígitos de la fecha en dos nombres de respaldo escritos en T081 y T082 de `tasks.md`, y con esos nombres cambiados por la fecha y la hora el barrido pasa (2 aprobadas) |
| La misma corrida con las pruebas de la revisión de un modelo distinto del autor (CP1, OC1 y OC3), la corrida final | 3651 aprobadas, 15 omitidas y 0 fallas en 514 s |
| `bash db/pruebas/correr_pruebas.sh`, en la Mac con su clúster desechable propio | «RESULTADO: todo pasó», con el caso de Q23 y su `control_cero` |
| `bash scripts/preflight.sh` | «Revisión previa sin fallas (todo)», con el aviso de que sin `HUELLAS_CORREOS_PROHIBIDOS` la regla del correo real no se revisó |
| `uv run --frozen --no-build python scripts/matriz_cumplimiento.py --front <Front de la P2> --comprobar` | 32 historias, 237 escenarios, 127 reglas, 10 escenarios pendientes con su razón y 0 huecos |
| `bash scripts/demo_corte1.sh` | «ok Q01 a Q14 y Q16 a Q23 en cero». La demo termina con 2 fallas, las dos de las cifras del R-17 según el comando, que existen desde la spec 005 y que este cambio no toca |
| Humo de US-156 (`e2e/humo.spec.ts` con `HUMO_017=1`) contra `scripts/api_local.sh --sin-https` del Back, con `EXIGIR_CLASIFICACION` en 0 y en 1, cada valor con una API y un clúster desechable nuevos | Con 0, 4 aprobadas y 1 omitida (la que pide la exigencia en 1). Con 1, 5 aprobadas |
| Los cinco humos anteriores (`humo`, `humo_csv`, `humo_ambiental`, `humo_zip` y `humo_quimica`) con la exigencia en 0 y en 1 | Los cinco humos anteriores dan lo mismo con la exigencia en 0 y en 1, con 7 aprobadas y 5 omitidas en `humo` y `humo_csv` (las de antes, la prueba nueva de la guarda y los 4 pasos de US-156, que se omiten sin `HUMO_017=1`), 1 en `humo_ambiental`, 5 en `humo_zip` y 11 en `humo_quimica`. |
| `npm run build` y `CI=1 npx vitest run`, en el worktree del Front | 47 archivos, 738 aprobadas y 1 pendiente, sin fallas. La corrida de partida tuvo una falla intermitente en `tests/pantallas/Avance.test.tsx`, que pasa 3 de 3 sola, y este cambio no toca `src/` |

Cada prueba nueva se vio fallar antes del código. Antes de la hoja nueva, 24 escenarios de US-152 a US-154 fallaban con «Worksheet Síntesis por PI does not exist» y los 5 de US-151 por la falta de las dos columnas. La guarda del humo se probó con `URL_FRONT` de Vercel y `HUMO_017=1`, y el archivo termina con el error de la guarda antes de abrir el navegador, sin ninguna línea `pw:browser`.

### Escenario, prueba y resultado

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-151 | `r18_acciones_con_categorias.feature` · La fila de acción trae las categorías con sus nombres | `tests/aceptacion/pasos/test_r18_feature.py::test_la_fila_de_accion_trae_las_categorias_con_sus_nombres` | pasa |
| US-151 | `r18_acciones_con_categorias.feature` · Una declaración anterior a V1_17 dice «Sin clasificar» | `tests/aceptacion/pasos/test_r18_feature.py::test_una_declaracion_anterior_a_v1_17_dice_sin_clasificar` | pasa |
| US-151 | `r18_acciones_con_categorias.feature` · Una sección pendiente deja vacías las dos columnas | `tests/aceptacion/pasos/test_r18_feature.py::test_una_seccion_pendiente_deja_vacias_las_dos_columnas` | pasa |
| US-151 | `r18_acciones_con_categorias.feature` · Las columnas nuevas van al final y las anteriores no se mueven | `tests/aceptacion/pasos/test_r18_feature.py::test_las_columnas_nuevas_van_al_final` | pasa |
| US-151 | `r18_acciones_con_categorias.feature` · La hoja sigue sin nombrar a quien declara | `tests/aceptacion/pasos/test_r18_feature.py::test_la_hoja_de_acciones_sigue_sin_nombrar_a_quien_declara` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · La hoja nueva existe, sigue a «Acciones de mejora» y precede a «Constancia» | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_la_hoja_nueva_existe_y_esta_entre_acciones_y_constancia` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Cada PI del plan tiene su bloque en el orden de SO y PI | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_cada_pi_del_plan_tiene_su_bloque` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · El porcentaje y la meta de cada bloque son los de la ruta 20 | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_el_porcentaje_y_la_meta_son_los_de_la_ruta_20` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Un PI debajo de la meta trae el texto de mejora y uno en la meta trae la felicitación | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_pi_debajo_de_la_meta_trae_el_texto_de_mejora` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · El R-18 usa sus propias constantes y el R-17 conserva las suyas | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_el_r18_usa_sus_propias_constantes` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Un PI con instrumento sin registrar lo dice y no deja la celda en blanco | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_pi_con_instrumento_sin_registrar_lo_dice` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · El bloque indica qué cuadros llenar según el resultado del curso | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_el_bloque_indica_que_cuadros_llenar` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Un PI sin cifra de curso pide llenar los dos cuadros | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_pi_sin_cifra_de_curso_pide_llenar_los_dos_cuadros` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Un PI que ninguna carga publicada mide lo dice y no afirma metas distintas | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_pi_que_ninguna_carga_mide_lo_dice` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Un PI con meta definida y sin porcentaje dice por qué | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_pi_con_meta_y_sin_porcentaje_dice_por_que` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Un conjunto de reglas provisional marca la hoja | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_conjunto_provisional_marca_la_hoja` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Cada PI trae sus dos cuadros vacíos con la instrucción oficial | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_cada_pi_trae_sus_dos_cuadros_vacios` | pasa |
| US-152 | `r18_sintesis_bloque.feature` · Ninguna celda de los cuadros lleva fórmula ni texto de los profesores | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_ninguna_celda_de_los_cuadros_lleva_formula_ni_texto` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · El conteo separa oportunidades y buenas prácticas, causas y acciones | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_el_conteo_separa_oportunidades_y_buenas_practicas` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · Un texto con varias categorías cuenta una vez en cada una y «Textos» lo cuenta una vez | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_texto_con_varias_categorias_cuenta_una_vez_en_cada_una` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · Una declaración sin clasificar cuenta en «Sin clasificar» de su tipo y campo | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_una_declaracion_sin_clasificar_cuenta_en_sin_clasificar` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · Las columnas de categorías siguen el orden del catálogo | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_las_columnas_siguen_el_orden_del_catalogo` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · Cada bloque dice cuántas secciones tienen carga y cuántas declararon | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_cada_bloque_dice_cuantas_secciones_tienen_carga_y_declararon` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · Un PI sin calificados en una sección no cuenta como pendiente | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_pi_sin_calificados_no_cuenta_como_pendiente` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · Las secciones con carga se reparten en declaradas, pendientes y sin calificados | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_las_secciones_con_carga_se_reparten` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · Los totales del curso suman los cuadros de los bloques | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_los_totales_del_curso_suman_los_cuadros` | pasa |
| US-154 | `r18_sintesis_conteos.feature` · Los textos aparecen una fila por texto con su sección y sus categorías | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_los_textos_aparecen_una_fila_por_texto` | pasa |
| US-154 | `r18_sintesis_conteos.feature` · Un texto con dos categorías aparece una sola vez | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_texto_con_dos_categorias_aparece_una_sola_vez` | pasa |
| US-154 | `r18_sintesis_conteos.feature` · Un texto sin clasificar dice «Sin clasificar» y un texto con signo de fórmula sale como texto | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_un_texto_sin_clasificar_y_con_signo_de_formula` | pasa |
| US-154 | `r18_sintesis_conteos.feature` · Los textos van ordenados por tipo, campo y sección | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_los_textos_van_ordenados_por_tipo_campo_y_seccion` | pasa |
| US-154 | `r18_sintesis_conteos.feature` · La hoja no lleva nombres, correos ni códigos de estudiante | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_la_hoja_no_lleva_nombres_correos_ni_codigos` | pasa |
| US-153 | `r18_sintesis_conteos.feature` · La descarga sigue dejando una línea de registro sin textos ni categorías | `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py::test_la_descarga_deja_una_linea_de_registro_sin_textos` | pasa |
| US-155 | `controles_y_privacidad.feature` · Q23 da cero filas con la base sembrada | `tests/aceptacion/pasos/test_controles_017_feature.py::test_q23_da_cero_filas` | pasa |
| US-155 | `controles_y_privacidad.feature` · Q23 detecta una categoría fuera del catálogo sin mostrar el texto | `tests/aceptacion/pasos/test_controles_017_feature.py::test_q23_categoria_ajena` | pasa |
| US-155 | `controles_y_privacidad.feature` · Q23 detecta una declaración con una sola lista llena | `tests/aceptacion/pasos/test_controles_017_feature.py::test_q23_una_sola_lista` | pasa |
| US-155 | `controles_y_privacidad.feature` · Q23 detecta listas repetidas o fuera de orden en las dos tablas | `tests/aceptacion/pasos/test_controles_017_feature.py::test_q23_repetidas_o_desordenadas` | pasa |
| US-155 | `controles_y_privacidad.feature` · Neon corre los mismos controles solo si V1_17 está aplicada | `tests/aceptacion/pasos/test_controles_017_feature.py::test_neon_con_guardia_de_v1_17` | pasa |
| Sin historia (SC-033) | `controles_y_privacidad.feature` · Los archivos de la 017 usan solo datos inventados | `tests/aceptacion/pasos/test_controles_017_feature.py::test_datos_inventados` | pasa |
| US-156 | `humo_clasificacion.feature` · Del borrador clasificado al R-18 con síntesis, con la exigencia apagada | Front `e2e/humo.spec.ts`, bloque «US-156 · Del borrador clasificado al R-18 con síntesis» con `EXIGIR_CLASIFICACION=0` | pasa (4 aprobadas y 1 omitida, la que pide la exigencia en 1) |
| US-156 | `humo_clasificacion.feature` · Del borrador clasificado al R-18 con síntesis, con la exigencia encendida | Front `e2e/humo.spec.ts`, el mismo bloque con `EXIGIR_CLASIFICACION=1` | pasa (5 aprobadas) |
| US-156 | `humo_clasificacion.feature` · Con la exigencia encendida un PI sin clasificar no se declara desde la pantalla | Front `e2e/humo.spec.ts` › «Con la exigencia encendida un PI sin clasificar no se declara desde la pantalla» | pasa con la exigencia en 1 y se omite con 0 |
| US-156 | `humo_clasificacion.feature` · El humo no corre contra Preview ni Production | Front `e2e/humo.spec.ts`, la guarda que corre al cargar el archivo, y «La guarda acepta solo localhost, 127.0.0.1 y ::1 y no repite la dirección rechazada» | pasa. Con `URL_FRONT` de Vercel y `HUMO_017=1` termina con el error de la guarda, sin pruebas y sin ninguna línea `pw:browser` |

### Mutaciones de las P2

«Mutación» tiene aquí el mismo sentido que en la revisión de las P1, un cambio temporal del código que se deshizo después de ver fallar las pruebas.

| Mutación | Código | Pruebas que fallan |
| --- | --- | --- |
| «Textos» sin contar | `_bloques()` de `abet_carga/r18.py` | 4 |
| «Sin clasificar» sin contar | `_bloques()` | 2 |
| Una sola categoría por texto | `_bloques()` | 3 |
| Un PI sin calificados contado como pendiente | `_bloques()` | 1 |
| Cuenta también las secciones que no miden el PI | `_bloques()` | 2 |
| Textos sin ordenar | `_hoja_sintesis()` | 1 |
| Textos ordenados con la sección primero | `_hoja_sintesis()` | 1 |
| Totales del curso solo con el primer bloque | `_hoja_sintesis()` | 1 |
| Nombres de categoría fuera del orden del catálogo | `_nombres()` | 1 |
| Q23 sin la comparación de `cardinality` entre las dos listas | `controles_neon.sql` y `pruebas.sql` | 3, y `correr_pruebas.sh` también falla |
| Q23 sin `categorias_accion` del borrador | `controles_neon.sql` y `pruebas.sql` | 1 |
| Q23 sin la rama de la declaración | `controles_neon.sql` y `pruebas.sql` | 10 |
| Conteo de categorías en cero | `_bloques()` | El humo de US-156 falla con «Alumnos en las causas de 5.1» (espera 1 y recibe 0) |

### Hallazgos de la construcción

- BR-R18-09 decía que «Síntesis por PI» va en cuarto lugar, y en un libro de seis hojas va en el quinto, entre «Acciones de mejora» y «Constancia». La spec viva queda corregida con fecha.
- La nota de T038 y US-153 pedían una consulta con `unnest` de las dos listas, y el conteo sale de las filas de `_ANALISIS` en `_bloques()`, que ya trae las categorías de cada texto. La enmienda fechada del 2026-12-09 está en `spec.md`, `plan.md`, `r18.spec.md` (BR-R18-12) y `tasks.md`.
- `humo_clasificacion.feature` nombraba una cuenta de dirección que `scripts/api_local.sh` no crea. El humo usa `coordinacion@example.invalid`, que tiene alcance de carrera y llega a «Avance del registro», y la cabecera del `.feature` lo dice con fecha.
- Cuando la meta del PI es nula y hay cargas que sí miden el PI, el bloque dice «Metas distintas entre secciones», aunque la causa real puede ser un conjunto de reglas sin META_LOGRO. El código toma la meta nula como una meta que no es única, el caso que BR-R18-10 llama «metas distintas», y queda anotado para la consulta con la coordinación de D-79.
- La hoja pasada a PDF con LibreOffice da 19 páginas, y «Síntesis por PI» ocupa de la 13 a la 16 en horizontal y a un ancho de página. El título de un cuadro A puede quedar al pie de una página y su recuadro en la siguiente. No se agregan saltos manuales, porque BR-R18-09 dice que la hoja no pagina.

### Revisión de un modelo distinto del autor

La revisión de un modelo distinto del autor (T042) corre sobre el diff de las P2 de un autor Claude, con Copilot gpt-6-luna sobre el Back y OpenCode deepseek-v4.1-flash-free sobre las pruebas de los dos repos, los dos de solo lectura. Copilot encuentra un defecto condicional y ninguno en los demás puntos. OpenCode encuentra tres huecos en las pruebas del Back y ninguno en el Front. Sus informes quedan en `.orchestra/reports/` del worktree, fuera de git. La tabla dice cómo se resuelve cada hallazgo y con qué protección, y «Mutación» tiene el mismo sentido que en la revisión del 2026-12-08.

| Código | Hallazgo | Resolución | Prueba | Mutación y resultado |
| --- | --- | --- | --- | --- |
| CP1 | (Copilot, condicional) Si alguien revoca a PUBLIC el EXECUTE de `abet.categorias_canonicas`, `abet_respaldo` no puede correr Q23 en Neon, porque V1_17 no le da la concesión | Queda como riesgo conocido y no se concede EXECUTE, porque la spec no lo pide y la falla es ruidosa. El archivo se detiene con permiso denegado y la salida 3 de psql, sin llegar a un RESULTADO en cero. Nota en la cabecera de `controles_neon.sql` | `test_mejora_base.py::test_br_mejora_25_controles_neon_se_detiene_si_el_rol_que_lee_no_ejecuta_la_funcion`, que crea un rol de lectura, revoca el EXECUTE a PUBLIC, exige la salida 3 y, con la concesión, el RESULTADO en cero | Guardia de V1_17 con `has_function_privilege`, que salta Q23 sin la concesión y deja un falso cero. Falla con «DID NOT RAISE» |
| OC1 | (OpenCode) El paso «db/pruebas/correr_pruebas.sh ejecuta Q23» corre la consulta de `pruebas.sql` sobre su propia base y no el script, así que borrar el caso de Q23 de `pruebas.sql` dejaba la prueba en verde | Se acepta en parte. El paso exige ahora el aviso «ok Q23 en 0 filas con la 410 clasificada» en `pruebas.sql`, como el de Q16 y Q17 en `test_declaracion_feature.py`. Borrar solo las cuatro escrituras malas no deja un caso vacío, porque su IF exige las cuatro filas y el escenario de la CI de `test_base_neon_feature.py` corre `correr_pruebas.sh` entero | `test_controles_017_feature.py`, escenario «Q23 da cero filas con la base sembrada», y `test_base_neon_feature.py`, escenario de la CI | `pruebas.sql` sin el caso de Q23. Falla con «pruebas.sql perdió el caso de Q23» (1 failed, 5 passed). `pruebas.sql` sin las cuatro escrituras malas. `correr_pruebas.sh` sale con el código 3 y «FALLA Q23: debía devolver una fila por cada una de las cuatro escrituras malas y devolvió <NULL>» |
| OC2 | (OpenCode) El paso «la hoja no trae declarada_por, correos, nombres de profesores ni códigos de estudiante» junta los nombres y no compara ninguna celda con ellos | Se refuta. La línea 909 de `test_r18_feature.py`, en el commit revisado (a32b621), exige que ninguna celda de «Acciones de mejora» contenga un nombre ni un correo de `acceso.usuario_autorizado` | La misma, sin cambios | No aplica |
| OC3 | (OpenCode) Los escenarios de la meta usan metas enteras, así que `_meta_texto` con `f"{meta:.0f} %"` seguiría en verde y una meta de 72,5 saldría como «72 %» | Se acepta con una prueba unitaria. La meta llega como float por `resultados.cifra`, y 72,5, 65 y 80 dan «72,5 %», «65 %» y «80 %» | `test_sintesis_por_pi_feature.py::test_la_meta_con_decimales_sale_con_coma_en_la_instruccion` | `_meta_texto` con `f"{meta:.0f} %"`. Falla con «'72 %' == '72,5 %'» |

OpenCode anota además que la línea 228 de `test_r18_feature.py` usa un código de ocho cifras fuera del rango que promete la cabecera del `.feature`. Es válido para el repositorio, viene de la 016, el barrido de la 017 excluye ese archivo a propósito y queda igual.

### Lo que no se verificó en las P2

- La CI de las dos ramas, que corre con el PR.
- La hoja abierta en Excel. Se revisó con openpyxl en las pruebas y pasada a PDF con LibreOffice.
- Q23 de `controles_neon.sql` con el archivo fusionado en las dos ramas de Neon (T086), que se corre después del merge. Una lectura previa con el archivo de la rama, de solo lectura y desde el Windows, dio 0 filas en develop y en la principal.
- El humo de solo lectura del R-18 en Production con la cuenta del Director (T087) y el libro de ejemplo para la coordinación (T016), que son de Jefferson.
- `ruff` y `mypy`, que el entorno local no instala.
