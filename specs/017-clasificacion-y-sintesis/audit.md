# Auditoría de las historias P1 de la spec 017 en el Back, clasificación de causas y acciones

Este archivo cruza cada escenario P1 del Back de la spec 017 (US-143 a US-147) con la prueba que lo comprueba y su resultado. La construcción está en `feat/017-clasificacion-y-sintesis` del Back, sobre `develop` `d8fb36a`, con la spec aprobada por el merge del PR #92 el 2026-12-08 a las 20:33 (Lima). La parte del Front (US-148 a US-150) y las historias P2 (US-151 a US-156) quedan fuera de este archivo y se cierran en sus propias tareas (T042, T071 y T083 a T085).

## Corridas del 2026-12-08

| Comando, en el worktree del Back | Resultado |
| --- | --- |
| `uv run --frozen --no-build pytest -q -p no:cacheprovider` antes del cambio (`develop` `d8fb36a`) | 3440 aprobadas, 18 omitidas y 0 fallas |
| La misma corrida al cierre de las P1 | 3571 aprobadas, 18 omitidas y 0 fallas (131 pruebas más que antes) |
| `ABET_FRONT_RAIZ=<Front de la 017> uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_lectura_gherkin_es.py tests/aceptacion/pasos/test_matriz_cumplimiento_feature.py` | 354 aprobadas y 0 fallas |
| `bash scripts/preflight.sh` | Sin fallas |
| `uv run --frozen --no-build python scripts/matriz_cumplimiento.py --front <Front de la 017> --comprobar` | 32 historias, 237 escenarios, 127 reglas y 0 huecos, sin regenerar `cumplimiento.md` |

Cada prueba nueva se vio fallar antes del código. Los 44 escenarios fallaban con la migración V1_17 ausente, y las pruebas de la variable `EXIGIR_CLASIFICACION`, del catálogo y del ayudante `declarar()` fallaban por falta de la función o del argumento. Nueve pruebas anteriores de forma exacta (rutas 14 y 16, columnas de V1_15 y paso de la 412) se ajustan a las claves nuevas sin cambiar lo que comprueban.

## Escenario, prueba y resultado

Los tres `.feature` P1 del Back reúnen 44 escenarios y 56 casos, y los 44 quedan enlazados con `@scenario` en `tests/aceptacion/pasos/test_clasificacion_feature.py`. Una prueba de `test_lectura_gherkin_es.py` falla si un escenario P1 del Back pierde su enlace. Los diez `.feature` de la 017 quedan registrados con 106 escenarios y 118 casos, 82 en pytest-bdd, 18 en Vitest y 6 en Playwright.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-143 | `base_y_catalogo.feature` · V1_17 agrega las dos listas con valor vacío y no cambia las filas anteriores | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_v1_17_agrega_las_listas` | pasa |
| US-143 | `base_y_catalogo.feature` · La base rechaza una lista que no es canónica en las dos tablas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_la_base_rechaza_una_lista_ajena` | pasa en los 7 ejemplos |
| US-143 | `base_y_catalogo.feature` · La lista vacía y la lista de las cuatro categorías en su orden son canónicas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_vacia_y_completa_son_canonicas` | pasa |
| US-143 | `base_y_catalogo.feature` · Una declaración trae las dos listas llenas juntas o vacías juntas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_la_declaracion_clasifica_las_dos_o_ninguna` | pasa |
| US-143 | `base_y_catalogo.feature` · El borrador admite una sola lista llena y texto sin categoría | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_el_borrador_admite_una_sola_lista` | pasa |
| US-143 | `base_y_catalogo.feature` · abet_app escribe las listas del borrador y no corrige una declaración | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_permisos_de_abet_app` | pasa |
| US-143 | `base_y_catalogo.feature` · crear_rol_app.sql se detiene si sobra o falta un permiso de las columnas nuevas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_crear_rol_app_se_detiene` | pasa |
| US-143 | `base_y_catalogo.feature` · En una base anterior a V1_17 el archivo de roles no da permisos sobre las listas | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_crear_rol_app_antes_de_v1_17` | pasa |
| US-143 | `base_y_catalogo.feature` · abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_execute_de_la_funcion` | pasa |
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
| US-146 | `declarar_clasificado.feature` · El 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_orden_de_los_422` | pasa |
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
| US-146 | `declarar_clasificado.feature` · Un Front anterior, sin categorías, declara con la exigencia apagada y recibe el 422 con la encendida | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_front_anterior` | pasa |
| US-146 | `declarar_clasificado.feature` · El 422 de la clasificación y el registro no repiten el texto ni las categorías | `tests/aceptacion/pasos/test_clasificacion_feature.py::test_422_sin_repetir_texto` | pasa |

## Pruebas de apoyo

| Tarea | Prueba | Resultado |
| --- | --- | --- |
| T015 | `tests/test_api_sesion.py` (valores de `EXIGIR_CLASIFICACION`) y `tests/test_env_example.py` | pasan |
| T030 | `tests/test_categorias.py` (orden, forma de `como_json()`, ayuda y aviso) | pasa |
| T034 | `tests/test_mejora_base.py::test_us146_declarar_guarda_las_categorias_que_se_le_dan_y_vacias_las_demas` | pasa |
| T041 | `tests/test_barrido_017.py` (con un texto de control que prueba que el barrido ve un código y un correo ajenos) | pasa |

## Hallazgo de la spec

El texto de T021 prevé que `ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC` basta para que el INSERT falle con el SQLSTATE 42501 sin la concesión. En PostgreSQL 18 esa orden no quita el EXECUTE que PUBLIC recibe por defecto sobre una función nueva, porque un permiso por defecto de un esquema solo suma a los globales. El escenario «abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto» arma el peor caso con un `REVOKE EXECUTE ... FROM PUBLIC` explícito sobre la función, y con él el INSERT falla con 42501 sin la concesión y pasa con ella. La concesión de V1_17 y de `crear_rol_app.sql` queda como pedía la spec.

## Lo que no se verificó

- La revisión de un modelo distinto del autor sobre el diff de las P1 (T040) queda para el líder.
- La corrida de `db/pruebas/correr_pruebas.sh` en el Windows (T060) y el despliegue en Neon, que ninguna tarea del Back toca.
- La matriz de cumplimiento con las pruebas del Front de la 017, que escribe otro agente. `--comprobar` pasa sin regenerar, y el líder la regenera en la integración si cambia una línea «Prueba».
- `ruff` y `mypy`, que el entorno local no instala.
