# Auditoría de cierre de la spec 023: notas completas

Este archivo cruza cada escenario de la spec 023 con la prueba que lo comprueba y su resultado. La construcción está en `feat/023-notas-completas` del Back y del Front, sin commit al 2026-12-11, sobre `develop` 258fb42. Todos los datos son inventados y las pruebas con base corrieron en el clúster desechable del proyecto.

## Corridas del 2026-12-11

| Comando, en el worktree de cada repo | Resultado |
| --- | --- |
| Back, `ABET_FRONT_RAIZ=<wt/front-casilla-vacia> uv run --frozen --no-build pytest -q -p no:cacheprovider` | 4445 recogidas (4375 de partida en `develop`, 70 nuevas): 4419 aprobadas, 15 omitidas y 11 fallas en 830 s. Las 11 se corrigieron y se volvieron a correr (abajo) |
| Back, las 11 que fallaron (`test_matriz_cumplimiento_feature.py` y `test_migracion_y_publicacion_feature.py`) más `test_regla_y_base_feature.py` y `test_lectura_gherkin_es.py` | 594 aprobadas |
| Back, `tests/test_r17.py` | 114 aprobadas, con `test_la_tabla_ampliada_conserva_sus_cifras_celda_por_celda` (T442) |
| Back, `bash db/pruebas/correr_pruebas.sh` | «RESULTADO: todo pasó», con A12, R66, R67 y R68 |
| Back, `python scripts/matriz_cumplimiento.py --front <wt/front-casilla-vacia> --comprobar` | 32 historias, 237 escenarios, 141 reglas, 10 pendientes con su razón y 0 huecos, después de corregir BR-CARGA-21 y regenerar `cumplimiento.md` |
| Front, `npm run build` | Sale 0 |
| Front, `npm test` | 89 archivos, 1197 aprobadas y 1 `todo` |
| Front, `npx playwright test` | 124 aprobadas, 11 fallas y 28 sin correr, todas de los humos (`humo`, `humo_activacion`, `humo_quimica`, `humo_tablero`, `humo_zip`) que piden la API local y claves; los 11 specs que usan `api_simulada` dan 122 aprobadas |

## Fallas de la corrida completa y su arreglo

- Diez de `test_matriz_cumplimiento_feature.py`: BR-CARGA-21 no traía en su línea **Prueba** ningún escenario nombrado. Se nombraron seis escenarios en `specs/features/carga-export/carga-export.spec.md` y se regeneró `specs/008-ciclo-quimica-industrial/cumplimiento.md`. La matriz da 0 huecos.
- Una de `test_migracion_y_publicacion_feature.py` («flyway valida las migraciones»): la prueba rechazaba cualquier archivo modificado de `db/migration`, y la 023 cambia la repetible `R__vista_r17_por_pi.sql` (T411). Una repetible se vuelve a aplicar y no rompe la validación de Flyway, así que el paso la deja pasar y sigue rechazando una versionada modificada. Mutación: agregar una línea a `V1_17*.sql` hace fallar el escenario, y se restauró el archivo.

## Escenario, prueba y resultado

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-289 | Una celda de PI vacía rechaza la fila completa con NIVEL_VACIO | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-289 | La primera celda inválida de la fila decide el motivo | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-289 | Una columna de PI vacía en todas las filas deja la carga sin publicar | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-289 | Una celda vacía no quita el aviso del puntaje máximo de su PI | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-289 | El rechazo NIVEL_VACIO no guarda ni devuelve el código del estudiante | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-290 | El mensaje del rechazo nombra la fila y el primer PI vacío | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-290 | La constancia de la carga guarda el mismo mensaje | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-298 | La cabecera de la ruta 13 cuenta la fila rechazada por la celda vacía como un alumno que falta | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-298 | La celda vacía y el nivel inválido de dos estudiantes suman en la misma clave | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-299 | El reemplazo con una celda vacía publica sin esa fila | `tests/aceptacion/pasos/test_casilla_vacia_feature.py` | Pasa |
| US-293 | Una celda vacía se carga como SIN_EVIDENCIA con cualquier otro trato | `tests/aceptacion/pasos/test_sin_la_regla_feature.py` | Pasa |
| US-295 | Con NO_SE_ADMITE la vista usa el porcentaje sobre el total | `tests/aceptacion/pasos/test_sin_la_regla_feature.py` | Pasa |
| US-295 | Con NO_SE_ADMITE y sin estudiantes sin evidencia las dos fórmulas coinciden | `tests/aceptacion/pasos/test_sin_la_regla_feature.py` | Pasa |
| US-299 | El mismo archivo ya publicado no se revalida con la regla nueva | `tests/aceptacion/pasos/test_sin_la_regla_feature.py` | Pasa |
| US-294 | Con la regla 3 definida y el conjunto en borrador el R-17 sigue provisional | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa |
| US-294 | Las rutas de resultados dejan de listar la regla 3 entre los parámetros pendientes | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa |
| US-296 | La base V1_20 admite el motivo y el valor nuevos | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa en los ejemplos y, con `db/pruebas/pruebas.sql`, en A12 y R66 a R68 |
| US-296 | La base V1_20 sigue rechazando lo que no está en sus listas | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa |
| US-296 | V1_20 no reescribe las cargas publicadas | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa, con 33 mediciones CALIFICADO intactas |
| US-297 | El guion en seco informa y no escribe | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa |
| US-297 | El guion aplicado define la regla 3 en los dos conjuntos y repetirlo no cambia nada | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa |
| US-297 | El guion se detiene sin escribir cuando la base no está lista | `tests/aceptacion/pasos/test_regla_y_base_feature.py` | Pasa |
| US-291 | Una carga publicada con una fila rechazada por la celda vacía muestra su consejo | `tests/spec023/consejo_y_antes_de_subir.test.tsx` (Front, Vitest) | Pasa |
| US-291 | Los consejos de la celda vacía y del nivel no numérico van en el orden en que aparece cada motivo | `tests/spec023/consejo_y_antes_de_subir.test.tsx` (Front, Vitest) | Pasa |
| US-291 | Una carga sin filas aceptadas por celdas vacías muestra el consejo de la tabla de rechazos | `tests/spec023/consejo_y_antes_de_subir.test.tsx` (Front, Vitest) | Pasa |
| US-292 | «Antes de subir» pide un nivel en cada PI y no aconseja dejar una celda vacía | `tests/spec023/consejo_y_antes_de_subir.test.tsx` (Front, Vitest) | Pasa |
| US-292 | Ningún texto del Front ni prueba copia el consejo viejo de la celda vacía | `tests/spec023/consejo_y_antes_de_subir.test.tsx` (Front, Vitest) | Pasa |

Los cuatro escenarios de `consejo_y_antes_de_subir.feature` llevan `@delegado_a_vitest`, y su título figura exacto en la prueba del Front. Además, `regla_y_base` suma tres casos de pytest de la rama principal (FR-204: sin `esperado`, con una huella distinta y con la huella correcta), y `test_lectura_gherkin_es.py` comprueba que la spec trae 27 escenarios y 40 casos, 22 en pytest-bdd y 5 en Vitest.

## T442 · El R-17 de la 410 no cambia

Con R-2026-BORRADOR, `tests/test_r17.py::test_la_tabla_ampliada_conserva_sus_cifras_celda_por_celda` compara las cifras de la tabla del R-17 de la 410 contra `CIFRAS_410` y M24 a M26, y pasa. `test_r17.py` entero da 114 aprobadas. La vista cambia solo con NO_SE_ADMITE, y el escenario de `regla_y_base` con el conjunto en BORRADOR conserva la franja PROVISIONAL.

## T443 · V1_19 y V1_20 con Flyway 13.9

En el Windows, con un clúster propio de PostgreSQL 18.1 y `outOfOrder=false`: una base en V1_20 que recibe después una V1_19 hace fallar `migrate` con «Validate failed ... Detected resolved migration not applied to database: 1.19», y `info` la marca Ignored. Una base en V1_19 que pasa a V1_20 aplica 1.20, y `validate` da 23 migraciones validadas sin nada ignorado ni pendiente. La V1_19 era un archivo falso que solo vivió en el Windows, y el clúster y la carpeta se borraron.

## Mutaciones

- Back, validación: `_nivel` que ignora la celda vacía, la bandera siempre falsa, siempre verdadera o con cualquier trato, `_MOTIVOS_DE_NIVEL` con NIVEL_VACIO, un texto distinto del mensaje y la ruta 13 sin NIVEL_VACIO. Las siete las detecta una prueba.
- Base: V1_20 sin NIVEL_VACIO o sin NO_SE_ADMITE, V1_20 que acepta OTRO, la vista con porcentaje sobre calificados, y diez variantes del guion (sin comprobar V1_20 o BORRADOR, sin `-v principal=1`, que siempre deshace, que en seco confirma, que toca más filas, con la huella comparada contra `true` y sin el aviso de `esperado`). Todas fallan. Sobrevive quitar `OR estado = 'PENDIENTE'` de `ck_parametro_valor_trato`, porque `ck_parametro_valor_pendiente` ya rechaza ese caso, y cambiar el RAISE EXCEPTION de «Falta -v esperado» por RAISE NOTICE, porque psql se detiene igual. Ninguna es un hueco real.
- Front: quitar `NIVEL_VACIO` del mapa, dejar la línea vieja de P3, sumarlo a `MOTIVOS_DE_NIVEL`, quitar el atajo de «sin filas aceptadas» y ordenar los consejos por el mapa. Las cinco las detecta una prueba.
- Esta etapa: una migración versionada modificada hace fallar el escenario de Flyway.

## Pendiente y riesgo

- T392 (aprobación de Jefferson), T427 y T433 (revisión de un modelo distinto), T460 a T466 (PR, V1_19 como puerta, migrar Neon, humo `e2e/humo_notas_completas.spec.ts` y cierre). T462 y T465 necesitan un guion `migrar_020.sh` como `migrar_018.sh`, que hoy no existe.
- `ruff` y `scripts/preflight.sh` no corrieron: `ruff` no está en el entorno.
- `docs/capacitacion/guia_ambiental.md` línea 22 del Front dice que la celda sin nivel va vacía, y su prueba de `spec013` exige ese texto. Contradice la línea nueva de «Antes de subir».
- Corregido el 2026-12-11. `matriz_cumplimiento.py` solo cubre las specs 007 y 008 (`SPECS_DE_LA_MATRIZ`), así que la cabecera de `consejo_y_antes_de_subir.feature` y la línea «Front antes que Back» de `plan.md` dejan de afirmar que el script lee los títulos de Vitest de la 023. Los cinco títulos de `tests/spec023/consejo_y_antes_de_subir.test.tsx` coinciden con los escenarios, comprobado por el revisor del Front con un guion.
- `ok A12` en `pruebas.sql` puede chocar de texto con la spec 022 al fusionar, igual que `VARIANTES` en `conftest.py` de los pasos.
- Una corrida de pytest que mezcla `tests/test_*.py` con los módulos de pasos da «fixture ctx not found» en los de pasos; por directorio y en la suite completa pasan.
