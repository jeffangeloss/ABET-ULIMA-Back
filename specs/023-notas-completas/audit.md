# Auditoría de cierre de la spec 023: notas completas

Este archivo cruza cada escenario de la spec 023 con la prueba que lo comprueba y su resultado. La construcción se hizo en `feat/023-notas-completas` del Back y del Front sobre `develop` 258fb42, y entró a `develop` el 2026-12-11 con el PR #110 del Front (3fa6eff, 14:11) y el PR #128 del Back (7ac0582, 14:48), y llegó a Production el mismo día con el Back 0.13.0 a las 15:41 y el Front 0.14.0 a las 15:55. Todos los datos son inventados y las pruebas con base corrieron en el clúster desechable del proyecto.

## Corridas del 2026-12-11

| Comando, en el worktree de cada repo | Resultado |
| --- | --- |
| Back, `ABET_FRONT_RAIZ=<wt/front-casilla-vacia> uv run --frozen --no-build pytest -q -p no:cacheprovider` | 4445 recogidas (4375 de partida en `develop`, 70 nuevas): 4419 aprobadas, 15 omitidas y 11 fallas en 830 s. Las 11 se corrigieron y se volvieron a correr (abajo) |
| Back, las 11 que fallaron (`test_matriz_cumplimiento_feature.py` y `test_migracion_y_publicacion_feature.py`) más `test_regla_y_base_feature.py` y `test_lectura_gherkin_es.py` | 594 aprobadas |
| Back, `tests/test_r17.py` | 114 aprobadas, con `test_la_tabla_ampliada_conserva_sus_cifras_celda_por_celda` (T442) |
| Back, `bash db/pruebas/correr_pruebas.sh` | «RESULTADO: todo pasó», con A12, R66, R67 y R68 |
| Back, CI `pruebas` del PR #128 en 3a649b3, con `develop` 55ead09 fusionado | «RESULTADO: todo pasó» en la base, y 4847 aprobadas y 21 omitidas en Python en 1081 s |
| Back, CI `pruebas` del PR #142 de `develop` a `main`, en 8c38e6c, en dos corridas | «RESULTADO: todo pasó» y 4847 aprobadas y 21 omitidas en las dos, en 959 s y en 1136 s |
| Back, `python scripts/matriz_cumplimiento.py --front <wt/front-casilla-vacia> --comprobar` | 32 historias, 237 escenarios, 141 reglas, 10 pendientes con su razón y 0 huecos, después de corregir BR-CARGA-21 y regenerar `cumplimiento.md` |
| Front, `npm run build` | Sale 0 |
| Front, `npm test` | 89 archivos, 1197 aprobadas y 1 `todo` |
| Front, CI `pruebas` del PR #110 en 9a24e64, con `develop` c2889dd fusionado | 109 archivos, 1458 aprobadas y 1 `todo` |
| Front, CI `pruebas` del PR #129 de `develop` a `main`, en 5724889 | 109 archivos, 1458 aprobadas y 1 `todo` |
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

## T427 · Revisión del Back por otros modelos

El 2026-12-11 revisaron el diff del Back OpenCode (`opencode/deepseek-v4.1-flash-free`) y un workflow de Claude con cuatro frentes (código, SQL, pruebas y textos), cada uno con un verificador que intentó refutar sus hallazgos. Ninguno halló fallas altas. Los informes quedan fuera de git, en `notas_spec023/revisiones/back_opencode_2026-12-11.md` y `back_flujo_claude_2026-12-11.json`.

- sql-1 (media). Las tres consultas de la versión de Flyway de `herramientas_neon/migrar_020.sh` leían la última fila de `flyway_schema_history`, que después de V1_20 es la R__ de la vista, con versión NULL, así que la comprobación posterior a la migración habría fallado con la base ya migrada. Las tres llevan ahora `AND version IS NOT NULL`, como `comprobar_version_020.sh`. El guion está fuera de git, como los otros ayudantes de Neon.
- Guardas del guion de la regla 3 (media de OpenCode, pruebas-2 y una baja de OpenCode). La marca de entorno distinta o ausente, el trato ya DEFINIDO con otro valor, el conjunto inexistente, IND aprobado y la falta de la fila del trato no tenían prueba. `test_el_guion_aplicado_se_detiene_en_cada_comprobacion_previa` cubre los seis casos y exige la salida 3, el aviso de la guarda y `abet.parametro_valor` sin cambios.
- pruebas-1 (baja). Ninguna prueba distinguía el conjunto de la carga de otro conjunto de la carrera con NO_SE_ADMITE, así que nada guardaba la correlación del EXISTS de `_REGLAS` en `abet_carga/carga.py`. `test_el_trato_de_otro_conjunto_de_la_carrera_no_cambia_la_regla_de_la_carga` deja la carga PUBLICADA, sin NIVEL_VACIO y con una medición SIN_EVIDENCIA.
- codigo-1 y pruebas-3 (bajas). La spec decía que manda la primera celda inválida «en el orden del plan», y `validacion.py` revisa las celdas en el orden de las columnas del archivo, como con los otros motivos de nivel (BR-CARGA-15). Cambia el texto y no el código: `spec.md`, el comentario de `casilla_vacia.feature` y la prueba nueva `test_fr_190_la_primera_celda_invalida_es_la_de_la_izquierda_del_archivo_y_no_la_del_plan`.
- pruebas-4 (baja). Los docstrings de los módulos de pasos traían cifras viejas, y quedan al día.
- pruebas-5 (baja). Ninguna prueba de base rechazaba NO_SE_ADMITE junto a un `valor_numero`. R69 de `pruebas.sql` lo intenta y espera 23514 en `ck_parametro_valor_trato`.
- Baja de OpenCode. La aserción de fuga de `tests/test_constancia.py` no buscaba el valor de la regla, y su expresión regular suma NO_SE_ADMITE, CUENTA_COMO_NO_LOGRADO y SE_EXCLUYE_DEL_DENOMINADOR.
- textos-1 a textos-4 (bajas). La guía de Ambiental del Front decía «deja fuera» donde P3 dice «puede dejar fuera» (1fc8e64, en el PR #110); `specs/020-textos-sin-ia/textos.md` citaba líneas viejas de `ayudas.ts`; `carga-export.spec.md` y `r17.spec.md` suman su «Estado al 2026-12-11»; y dos frases del borrador del CHANGELOG se corrigen antes de entrar a «Sin publicar».

Cada prueba nueva falla con su mutante: las líneas 56, 80, 81, 90 y 91 del guion de la regla 3, la correlación de `_REGLAS`, el orden de `validacion.py`, `valor_numero IS NULL` en V1_20 y un mensaje de `constancia.py` con el valor de la regla.

Refutado. sql-2 decía que el `DROP VIEW ... CASCADE` de la R__ deja la vista sin el SELECT de `abet_lectura`, `powerbi_lectura`, `abet_respaldo` y `abet_app`. El callback `afterMigrate__permisos_lectura.sql` los repone, porque `migrar_neon.sh` corre Flyway en `db/`, y `db/flyway.toml` declara `locations = ["filesystem:migration", "filesystem:callbacks"]`.

Sin cambio. El guion no bloquea el conjunto con `FOR UPDATE` entre sus comprobaciones y el UPDATE. En Neon ningún conjunto se aprueba dentro del MVP (`ck_conjunto_reglas_aprobado` y la consulta de control Q11, según `r17.spec.md`), el guion lo corre una sola persona desde el Windows y el UPDATE vuelve a filtrar las filas en PENDIENTE.

Para T466. El R-17 (`abet_carga/r17.py:676` y `:687`) y los resultados de la API (`_indicador` e `indicadores_de_la_carga` de `app/rutas/resultados.py`) usan `pct_logro_sobre_calificados` y no `pct_logro_segun_regla`. Con NO_SE_ADMITE una carga nueva no deja SIN_EVIDENCIA y los dos porcentajes coinciden. Solo difieren en una carga publicada antes de la regla que traiga SIN_EVIDENCIA, que según `plan.md` hoy no existe en ninguna base. T466 lo comprueba con una consulta de solo lectura en las dos ramas de Neon y, si aparece alguna, lo informa a Jefferson como decisión.

## T460 a T465 · Fusiones y ramas de Neon

- `develop`: el PR #110 del Front a las 14:11 y el PR #128 del Back a las 14:48, cada uno con `pruebas` en verde y con el check de Vercel fallido solo por el cupo diario («build-rate-limit»), que no es obligatorio. El #128 salió de borrador antes del merge.
- Rama develop de Neon: `herramientas_neon/migrar_020.sh develop` sobre 7ac0582 leyó la puerta `flyway=1.19.1`, dejó el respaldo cifrado `develop_antes_v1_20_20261211T1448`, aplicó V1_20 (14:49 según el `installed_on` de Flyway) y volvió a correr `crear_rol_app.sql` sin `APP_DB_CLAVE`. Su consulta de solo lectura dio `motivo_nivel_vacio=true`, `trato_no_se_admite=true`, `vista_rama_no_se_admite=true`, `select_app=true`, `lee_r18_app=true`, `categorias_app=true` y `flyway=1.20`, y las consultas de control Q01 a Q14, Q16 a Q24 y Q26 dieron 0 filas. La regla 3 dio en seco `cambian:2,iguales:0`, se guardó a las 14:50 y una segunda corrida en seco dio `cambian:0,iguales:2`. SC-134 dio AMB e IND en DEFINIDO con NO_SE_ADMITE y sus R-2026-BORRADOR en BORRADOR (`sc134_ok=true`).
- Rama principal de Neon: `herramientas_neon/migrar_020.sh principal` sobre 7ac0582 leyó la puerta `flyway=1.19.1` (14:52), dejó el respaldo cifrado `principal_antes_v1_20_20261211T1452` y aplicó V1_20 (14:52 según el `installed_on` de Flyway). En ese mismo `flyway migrate`, el callback `afterMigrate__permisos_lectura.sql` le repuso a `abet_app` el SELECT de las dos vistas.
- En la principal, `migrar_neon.sh` se detuvo después en sus controles por Q22, la cuenta de example.invalid que sigue activa en la principal hasta la T086 de la 016, como en la T085 de la 018. `DESDE_PASO=3` corrió `crear_rol_app.sql` sin `APP_DB_CLAVE` a las 14:54, y la consulta de solo lectura dio lo mismo que en develop, con `select_app=true` y `flyway=1.20`. Sus controles dieron filas solo en Q22 y en Q25, que es informativa. La regla 3 con `-v principal=1` dio en seco `cambian:2,iguales:0,md5:4e79f42c5e13`, se guardó con esa huella a las 14:54 y una segunda corrida en seco dio `cambian:0,iguales:2`. SC-134 dio lo mismo que en develop.
- Production siguió respondiendo después de V1_20 y antes del paso 3: los registros de Vercel del Back pedidos para las 14:50 a las 14:58 traen 46 peticiones entre las 14:53:46 y las 14:55:16, ninguna antes, todas con 200 o 204, entre ellas `/api/resultados` y `/api/cargas/2/indicadores` a las 14:53:48.
- El Back 0.12.0, que sigue en Production mientras Vercel no tenga cupo, convive con V1_20. Solo cuenta si TRATO_SIN_EVIDENCIA está DEFINIDO (`_REGLAS` de `abet_carga/constancia.py` y `_CABECERA` de `app/rutas/resultados.py`) y no lee su valor, nunca escribe NIVEL_VACIO, y una celda vacía que se cargue antes de la 0.13.0 queda como SIN_EVIDENCIA, que la vista cuenta sobre el total con NO_SE_ADMITE (AD-365). Desde las 14:54, la constancia y las rutas de resultados de Production ya no listan la regla 3 entre los pendientes, y el R-17 sigue provisional porque los dos conjuntos siguen en BORRADOR (FR-201).
- Para T466: ninguna carga de las dos ramas, publicada o no, trae una medición SIN_EVIDENCIA (consulta de solo lectura de las 14:18, `notas_spec023/revisiones/t466_sin_evidencia.md`), así que `pct_logro_sobre_calificados`, que usan el R-17 y la API, coincide hoy con `pct_logro_segun_regla`.

## T466 · Informe de cierre

- Versiones. El Back 0.13.0 entró a `main` con el PR #142 a las 15:40 (46530be, tag `v0.13.0` de release.yml a las 15:40:51), y su despliegue de Production quedó READY a las 15:41:00. El Front 0.14.0 entró a `main` con el PR #129 a las 15:41 (73d4ec5, tag `v0.14.0` a las 15:41:35), pero Git no lo desplegó. `herramientas_neon/publicar_produccion_reintento.sh` lo pidió por la API desde las 15:43:34, Vercel respondió con su límite de despliegues once veces y lo aceptó a las 15:55:23, y quedó READY a las 15:55:34.
- Humo. `herramientas_neon/comprobar_produccion_sin_claves.sh` con «Algunas filas traen una celda de PI sin nivel» terminó a las 15:57 sin faltas. Los dos alias de Production sirven `main` (46530be y 73d4ec5), `/api/cargas` da 401 sin cookie directo y por el Front, el JS publicado del Front trae el consejo nuevo, las dos rutas de activación dan 410 sin cookies y con no-store, y el Front manda `Referrer-Policy: no-referrer` y `frame-ancestors 'none'`. El registro quedó en `notas_spec023/revisiones/humo_produccion_0140.log`, fuera de git.
- Suites. En el Back, la CI `pruebas` del PR #128 en 3a649b3 dio «RESULTADO: todo pasó» en la base y 4847 aprobadas y 21 omitidas en Python, y sus dos corridas en el PR #142 a `main` dieron lo mismo. El PR #141 (58b781f) también pasó `pruebas`. En el Front, la CI `pruebas` del PR #110 en 9a24e64 y la del PR #129 a `main` en 5724889 dieron 109 archivos, 1458 aprobadas y 1 `todo`.
- Química (J-180). 5643 es de la carrera IND, y la regla 3 quedó en NO_SE_ADMITE en el R-2026-BORRADOR de Industrial de las dos ramas de Neon. Por eso una celda de PI vacía en un export de 5643 deja fuera solo la fila de ese estudiante, con NIVEL_VACIO y el mensaje de `abet_carga/constancia.py:153`, que nombra la fila y el primer PI vacío, y el resto de la sección se carga. P4 da el consejo «Algunas filas traen una celda de PI sin nivel. Escriba el nivel de 1 a 4 de cada estudiante en cada PI.», y «Antes de subir» de P3 suma la línea «Cada estudiante lleva un nivel de 1 a 4 en cada PI. No escriba 0. Una celda vacía, un 0 o un nivel fuera de 1 a 4 puede dejar fuera la fila completa de ese estudiante.». La constancia y las rutas de resultados ya no listan la regla 3 entre los pendientes, y el R-17 sigue provisional porque los dos conjuntos siguen en BORRADOR (FR-201).
- Cuándo rige. En la vista previa, desde las 14:50, cuando la regla 3 quedó guardada en la rama develop de Neon con el Back de `develop` en 7ac0582 desde las 14:48. El consejo y la línea nueva, desde las 15:01, con el Front de `develop` en 5724889. En Production, desde las 15:41, con el Back 0.13.0 y la regla 3 de la principal guardada desde las 14:54. El consejo y la línea nueva, desde las 15:55, con el Front 0.14.0. Entre las 15:41 y las 15:55 el Front de Production era el 0.13.0, cuyo `src/servicios/ayudas.ts` no trae el consejo de NIVEL_VACIO, y en esa ventana nadie subió nada (consulta de las 15:59, abajo).
- Lo que preveía la spec. Las Clarifications de `spec.md` decían que el rechazo de Química llegaría después del 2026-12-12, porque V1_20 esperaba a V1_19. V1_19 y V1_19_1 llegaron antes con la spec 022, y la puerta de `migrar_020.sh` leyó `flyway=1.19.1` en las dos ramas el 2026-12-11, así que llegó ese mismo día. `develop` seguía congelada por J-56, y con la autorización global eso se informa sin preguntar.
- Neon al cierre. Una consulta de solo lectura de las 15:59 en las dos ramas (`notas_spec023/revisiones/t466_cierre.md`, fuera de git) da Flyway en 1.20, `sc134_ok=true`, 0 mediciones SIN_EVIDENCIA, 0 rechazos NIVEL_VACIO y 0 cargas desde las 14:48. La última carga es del 2026-11-24 15:46 en la rama develop y del 2026-12-10 12:53 en la principal. Sin SIN_EVIDENCIA, `pct_logro_sobre_calificados`, que usan el R-17 y la API, coincide con `pct_logro_segun_regla`, así que no queda una decisión que pedirle a Jefferson («Para T466», en la sección de T427).

## Pendiente y riesgo

- Nada queda abierto. Las 36 tareas de `tasks.md` están cerradas, la última T466, el 2026-12-11. T462 y T465 usan `herramientas_neon/migrar_020.sh`, escrito el 2026-12-11 como `migrar_018.sh` y fuera de git.
- `ruff` no está en el entorno y `scripts/preflight.sh` no lo pide. El preflight con `--staged` pasó antes del commit de T427.
- `docs/capacitacion/guia_ambiental.md` línea 22 del Front dice que la celda sin nivel va vacía, y su prueba de `spec013` exige ese texto. Contradice la línea nueva de «Antes de subir». Corregido el 2026-12-11 en el PR #110 del Front, que cambia esa línea y su prueba con la línea nueva, y FR-197 suma la guía a las copias del texto viejo (T433). La revisión T427 halló después que la guía decía «deja fuera» donde P3 dice «puede dejar fuera», y el Front la alinea con P3 el mismo día (1fc8e64).
- Corregido el 2026-12-11. `matriz_cumplimiento.py` solo cubre las specs 007 y 008 (`SPECS_DE_LA_MATRIZ`), así que la cabecera de `consejo_y_antes_de_subir.feature` y la línea «Front antes que Back» de `plan.md` dejan de afirmar que el script lee los títulos de Vitest de la 023. Los cinco títulos de `tests/spec023/consejo_y_antes_de_subir.test.tsx` coinciden con los escenarios, comprobado por el revisor del Front con un guion.
- `pruebas.sql` trae un solo `ok A12`, el que agrega dc00940 de la 023, y `conftest.py` de los pasos una sola `VARIANTES`, así que fusionar `develop` con la 022 no dejó el choque de texto que se temía. La CI del PR #128 pasó con esa fusión.
- Una corrida de pytest que mezcla `tests/test_*.py` con los módulos de pasos da «fixture ctx not found» en los de pasos; por directorio y en la suite completa pasan.
