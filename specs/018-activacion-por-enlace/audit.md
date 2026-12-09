# Auditoría de las historias P1 y P2 de la spec 018, activación de la cuenta por enlace personal

Este archivo cruza cada escenario de la spec 018 (US-157 a US-174, 197 escenarios y 265 casos en quince `.feature`) con la prueba que lo comprueba y su resultado. La construcción está en `feat/018-activacion-por-enlace` del Back, sobre `develop` `f8ae207`, con la spec aprobada por el merge del PR #100 el 2026-12-09 a las 14:28 (Lima), y en la rama del mismo nombre del Front (`84697c2`), sobre `develop` `31dae70`, que trae la documentación del PR #81. Las P1 y las P2 se construyeron juntas, así que la parte P2 (T071, con US-166, US-171 y US-172) va en las mismas tablas.

## Corridas del 2026-12-09

| Comando | Resultado |
| --- | --- |
| `uv run --frozen --no-build pytest -q -p no:cacheprovider` en el Back, sobre `develop` antes del cambio | 3651 aprobadas, 15 omitidas y 0 fallas en 540 s |
| `ABET_FRONT_RAIZ=<Front de la 018> uv run --frozen --no-build pytest -q -p no:cacheprovider`, en el worktree del Back | 4041 aprobadas, 15 omitidas y 0 fallas en 596 s (390 pruebas más que la partida) |
| `bash db/pruebas/correr_pruebas.sh`, en la Mac con su clúster desechable propio | «RESULTADO: todo pasó», con V1_18 en sus cuatro bases desechables, Q24 y Q25 en sus casos y las comprobaciones N12 y N13 del rol de la aplicación |
| `uv run --frozen --no-build pytest -q -p no:cacheprovider` con los trece archivos de pasos de la 018, `test_lectura_gherkin_es.py`, `test_matriz_cumplimiento_feature.py` y `tests/test_barrido_018.py`, solos (`--junit-xml` para la columna Resultado) | 663 aprobadas en 113 s |
| `uv run --frozen --no-build python scripts/matriz_cumplimiento.py --front <Front de la 018> --comprobar` | 32 historias, 237 escenarios, 133 reglas, 10 escenarios pendientes con su razón y 0 huecos |
| `bash scripts/preflight.sh` | «Revisión previa sin fallas (todo)», con el aviso de que sin `HUELLAS_CORREOS_PROHIBIDOS` la regla del correo real no se revisó |
| `CI=1 npx vitest run`, en el worktree del Front (`84697c2`) | 812 aprobadas y 1 pendiente, sin fallas |
| `npx playwright test --project=activacion`, en el Front, contra `scripts/api_local.sh --sin-https` del Back y Vite en el 5173 | 8 aprobadas |
| `npx playwright test --project=humo --project=csv`, sobre una API local recién arrancada | 7 aprobadas y 5 omitidas |
| `npx playwright test --project=otros` | 54 aprobadas, 3 omitidas y las 3 fallas de los humos de Química, que piden `EXPORTS_QUIMICA`, las mismas de la 017 |
| Capturas de P11 con Playwright a 1100 y 375 px, contra la API local | enlace vigente, enlace que no sirve y sin token, con el ancho del documento igual al de la ventana y la barra en `#/activar`, sin el token |

Cada prueba nueva del Back se vio fallar antes del código, según los informes de los dos implementadores. El agente A vio 24 fallas y 12 errores en `tests/test_api_activacion.py` y `tests/test_rutas_protegidas.py` antes de las rutas 26 y 27, y el agente B vio 7 fallas en `tests/test_textos_de_contrasena_018.py` antes de cambiar los textos. Los cuatro escenarios del Back de `ingreso_orienta.feature` describen una conducta anterior a la 018, así que pasan sin código nuevo; sus tres pasos propios se comprobaron con mutantes, que hacen fallar los tres escenarios que los usan.

## Escenario, prueba y resultado

Los quince `.feature` reúnen 197 escenarios. Los 160 de pytest-bdd quedan enlazados con `@scenario` en trece módulos de `tests/aceptacion/pasos/`, y `test_cada_escenario_de_pytest_bdd_de_los_quince_archivos_de_la_spec_018_tiene_su_paso` falla si uno pierde su enlace. Los 25 con `@delegado_a_vitest` corren en el Front con el mismo título, a veces con el caso entre paréntesis, los 8 con `@playwright` en `e2e/humo_activacion.spec.ts` y los 4 con `@manual_windows` quedan para la migración en Neon. La columna Resultado sale del JUnit de la corrida aislada, del JSON de Vitest y de la salida de Playwright de la tabla anterior.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-163 | `activar_y_entrar.feature` · La activación correcta guarda la credencial, gasta el enlace y abre la sesión | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_la_activacion_correcta_guarda_la_credencial_gasta_el_enlace_y_abre_la` | pasa |
| US-163 | `activar_y_entrar.feature` · La contraseña no queda en claro en ningún lugar | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_la_contrasena_no_queda_en_claro_en_ningun_lugar` | pasa |
| US-163 | `activar_y_entrar.feature` · Una contraseña de largo inválido se rechaza sin gastar el enlace | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_una_contrasena_de_largo_invalido_se_rechaza_sin_gastar_el_enlace` | pasa en los 3 casos |
| US-163 | `activar_y_entrar.feature` · Una contraseña de más de 1024 caracteres no entra a la ruta | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_una_contrasena_de_mas_de_1024_caracteres_no_entra_a_la_ruta` | pasa |
| US-163 | `activar_y_entrar.feature` · Una contraseña de 15 o de 128 caracteres se acepta | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_una_contrasena_de_15_o_de_128_caracteres_se_acepta` | pasa en los 2 casos |
| US-163 | `activar_y_entrar.feature` · Una contraseña igual al correo se rechaza sin distinguir mayúsculas ni espacios de los bordes | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_una_contrasena_igual_al_correo_se_rechaza_sin_distinguir_mayusculas_ni` | pasa en los 3 casos |
| US-163 | `activar_y_entrar.feature` · Tras un rechazo por las reglas el mismo enlace activa con una contraseña válida | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_tras_un_rechazo_por_las_reglas_el_mismo_enlace_activa_con_una_contrase` | pasa |
| US-163 | `activar_y_entrar.feature` · Un enlace que no sirve se responde antes de validar la contraseña | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_un_enlace_que_no_sirve_se_responde_antes_de_validar_la_contrasena` | pasa |
| US-163 | `activar_y_entrar.feature` · Doble envío con el mismo enlace, gana uno | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_doble_envio_con_el_mismo_enlace_gana_uno` | pasa |
| US-163 | `activar_y_entrar.feature` · La sesión que el navegador traía se cierra y queda la de la cuenta del enlace | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_la_sesion_que_el_navegador_traia_se_cierra_y_queda_la_de_la_cuenta_del` | pasa |
| US-163 | `activar_y_entrar.feature` · Una cookie de sesión inválida no impide activar | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_una_cookie_de_sesion_invalida_no_impide_activar` | pasa |
| US-163 | `activar_y_entrar.feature` · La credencial, el uso del enlace y la sesión van en una sola transacción | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_la_credencial_el_uso_del_enlace_y_la_sesion_van_en_una_sola_transaccio` | pasa |
| US-163 | `activar_y_entrar.feature` · La cuenta COORDINADOR activa y recibe su rol | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_la_cuenta_coordinador_activa_y_recibe_su_rol` | pasa |
| US-163 | `activar_y_entrar.feature` · Después de activar, la contraseña nueva ingresa | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_despues_de_activar_la_contrasena_nueva_ingresa` | pasa |
| US-163 | `activar_y_entrar.feature` · Una contraseña equivocada recibe el 401 único del ingreso | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_una_contrasena_equivocada_recibe_el_401_unico_del_ingreso` | pasa |
| US-163 | `activar_y_entrar.feature` · Cinco fallos del ingreso dan el 429 como siempre | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_cinco_fallos_del_ingreso_dan_el_429_como_siempre` | pasa |
| US-163 | `activar_y_entrar.feature` · La sesión que abre la activación reinicia la serie de fallos del ingreso | `tests/aceptacion/pasos/test_activar_y_entrar_feature.py::test_la_sesion_que_abre_la_activacion_reinicia_la_serie_de_fallos_del_ingre` | pasa |
| US-163 | `activar_y_entrar.feature` · Las dos contraseñas deben coincidir antes de enviar | Front `tests/spec018/activar_y_entrar.test.tsx` (Vitest) | pasa |
| US-163 | `activar_y_entrar.feature` · Tras un 422 la pantalla conserva el correo, vacía los campos y muestra el detalle junto a ellos | Front `tests/spec018/activar_y_entrar.test.tsx` (Vitest) | pasa |
| US-163 | `activar_y_entrar.feature` · Mientras activa, el botón se deshabilita y un segundo clic no envía otra petición | Front `tests/spec018/activar_y_entrar.test.tsx` (Vitest) | pasa |
| US-163 | `activar_y_entrar.feature` · Un fallo de red o un 500 al activar permite reintentar | Front `tests/spec018/activar_y_entrar.test.tsx` (Vitest) | pasa en los 2 casos |
| US-163 | `activar_y_entrar.feature` · Al activar el Front pide la ruta 2 como P1 y navega a la pantalla de llegada del rol | Front `tests/spec018/activar_y_entrar.test.tsx` (Vitest) | pasa en los 2 casos |
| US-163 | `activar_y_entrar.feature` · Si la ruta 2 falla después de activar, el Front usa el usuario de la ruta 27 | Front `tests/spec018/activar_y_entrar.test.tsx` (Vitest) | pasa |
| US-168 | `archivos_de_enlaces.feature` · Un archivo por cuenta con permisos 600 en una carpeta 700 | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_un_archivo_por_cuenta_con_permisos_600_en_una_carpeta_700` | pasa |
| US-168 | `archivos_de_enlaces.feature` · El archivo trae para, asunto, saludo, enlace, vencimiento y la instrucción de responder | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_el_archivo_trae_el_mensaje_completo` | pasa |
| US-168 | `archivos_de_enlaces.feature` · Una cuenta sin nombre se saluda con una fórmula general | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_una_cuenta_sin_nombre_se_saluda_con_una_formula_general` | pasa |
| US-168 | `archivos_de_enlaces.feature` · El token viaja en el fragmento y no en la ruta ni en la consulta | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_el_token_viaja_en_el_fragmento` | pasa |
| US-168 | `archivos_de_enlaces.feature` · La hora del archivo es la de la base en hora de Lima | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_la_hora_del_archivo_es_la_de_la_base_en_hora_de_lima` | pasa |
| US-168 | `archivos_de_enlaces.feature` · La salida en pantalla nunca muestra un token ni una dirección | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_la_salida_en_pantalla_nunca_muestra_un_token` | pasa |
| US-168 | `archivos_de_enlaces.feature` · Una salida que no cumple se rechaza antes de abrir la conexión | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_una_salida_que_no_cumple_se_rechaza_antes_de_abrir_la_conexion` | pasa en los 3 casos |
| US-168 | `archivos_de_enlaces.feature` · Una carpeta sin permiso de escritura se rechaza antes de conectarse | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_una_carpeta_sin_permiso_de_escritura_se_rechaza` | pasa |
| US-168 | `archivos_de_enlaces.feature` · Si la escritura falla después de guardar en la base la herramienta lo dice y se repite la corrida | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_si_la_escritura_falla_la_herramienta_lo_dice` | pasa |
| US-168 | `archivos_de_enlaces.feature` · Repetir la corrida tras la falla deja un solo enlace pendiente y un archivo completo | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_repetir_la_corrida_tras_la_falla_deja_un_solo_pendiente` | pasa |
| US-168 | `archivos_de_enlaces.feature` · La herramienta no envía ningún correo | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_la_herramienta_no_envia_ningun_correo` | pasa |
| US-168 | `archivos_de_enlaces.feature` · Limpiar borra las carpetas cuyos enlaces ya vencieron | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_limpiar_borra_las_carpetas_vencidas` | pasa |
| US-168 | `archivos_de_enlaces.feature` · Limpiar toca solo dentro de la carpeta de salida y no anula enlaces | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_limpiar_toca_solo_dentro_de_la_salida_y_no_anula_enlaces` | pasa |
| US-168 | `archivos_de_enlaces.feature` · Limpiar sin carpeta de salida o con una dentro de git se rechaza | `tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py::test_limpiar_sin_salida_o_dentro_de_git_se_rechaza` | pasa |
| US-171 | `asignar_claves_de_prueba.feature` · Un correo de persona real se rechaza con cualquier marca de entorno | `tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py::test_un_correo_de_persona_real_se_rechaza_con_cualquier_marca` | pasa en los 3 casos |
| US-171 | `asignar_claves_de_prueba.feature` · Una lista con una persona real y una cuenta de prueba no escribe ninguna | `tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py::test_una_lista_con_una_persona_real_no_escribe_ninguna` | pasa |
| US-171 | `asignar_claves_de_prueba.feature` · Una cuenta de prueba sigue funcionando con --archivo-claves | `tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py::test_una_cuenta_de_prueba_sigue_funcionando_con_archivo_claves` | pasa |
| US-171 | `asignar_claves_de_prueba.feature` · La bandera retirada ya no existe | `tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py::test_la_bandera_retirada_ya_no_existe` | pasa |
| US-171 | `asignar_claves_de_prueba.feature` · Con --rama principal se sigue exigiendo --confirmo-principal | `tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py::test_con_rama_principal_se_sigue_exigiendo_confirmo_principal` | pasa |
| US-171 | `asignar_claves_de_prueba.feature` · El camino por el Windows sigue llevando las claves por la entrada estándar | `tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py::test_el_camino_por_el_windows_sigue_llevando_las_claves_por_la_entrada_estandar` | pasa |
| US-171 | `asignar_claves_de_prueba.feature` · Los textos de la spec 013 y 016 que citaban la bandera quedan alineados | `tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py::test_los_textos_que_citaban_la_bandera_quedan_alineados` | pasa |
| US-157 | `base_enlace.feature` · Un enlace con hash de 64 caracteres hexadecimales entra con vigencia de 7 días por omisión | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_hash_valido_con_vigencia_por_omision` | pasa |
| US-157 | `base_enlace.feature` · Un token en claro no entra como hash | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_un_token_en_claro_no_entra` | pasa |
| US-157 | `base_enlace.feature` · Un hash que no tiene 64 minúsculas hexadecimales no entra | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_hash_mal_formado` | pasa en los 5 casos |
| US-157 | `base_enlace.feature` · El mismo hash no se repite ni entre cuentas distintas | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_hash_unico` | pasa |
| US-157 | `base_enlace.feature` · Una cuenta no tiene dos enlaces pendientes | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_un_solo_pendiente` | pasa |
| US-157 | `base_enlace.feature` · Un enlace usado o anulado deja lugar a uno nuevo | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_usado_o_anulado_deja_lugar` | pasa |
| US-157 | `base_enlace.feature` · La vigencia tiene un tope de 14 días y no se invierte | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_tope_de_vigencia` | pasa en los 4 casos |
| US-157 | `base_enlace.feature` · Un enlace no se marca como usado fuera de su vigencia | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_uso_dentro_de_la_vigencia` | pasa en los 3 casos |
| US-157 | `base_enlace.feature` · Un enlace no se marca como usado y anulado a la vez | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_no_usado_y_anulado` | pasa |
| US-157 | `base_enlace.feature` · Un enlace no se anula antes de crearse | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_no_anulado_antes_de_crearse` | pasa |
| US-157 | `base_enlace.feature` · Un enlace de una cuenta que no existe no entra | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_cuenta_inexistente` | pasa |
| US-157 | `base_enlace.feature` · La tabla no tiene columna de token ni de contacto y sus comentarios lo dicen | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_columnas_y_comentarios` | pasa |
| US-157 | `base_enlace.feature` · El SHA-256 de Python y el de PostgreSQL coinciden | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_sha256_coincide` | pasa |
| US-158 | `base_enlace.feature` · Un enlace vigente devuelve el correo de su cuenta | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_consulta_vigente` | pasa |
| US-158 | `base_enlace.feature` · Abrir el enlace no lo gasta | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_consultar_no_gasta` | pasa |
| US-158 | `base_enlace.feature` · Un enlace que no sirve devuelve NULL sin revelar por qué | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_consulta_que_no_sirve` | pasa en los 5 casos |
| US-158 | `base_enlace.feature` · Un token fuera de 1 a 128 caracteres devuelve NULL | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_consulta_fuera_de_largo` | pasa en los 3 casos |
| US-158 | `base_enlace.feature` · Un token de 128 caracteres sí se consulta | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_consulta_de_128` | pasa |
| US-158 | `base_enlace.feature` · La consulta no deja leer la tabla | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_consulta_devuelve_un_texto` | pasa |
| US-159 | `base_enlace.feature` · El primer uso escribe la credencial, gasta el enlace y devuelve la cuenta | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_primer_uso` | pasa |
| US-159 | `base_enlace.feature` · La credencial, el uso y el cierre de sesiones llevan la misma hora | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_una_sola_hora` | pasa |
| US-159 | `base_enlace.feature` · El segundo uso del mismo enlace no hace nada | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_segundo_uso` | pasa |
| US-159 | `base_enlace.feature` · Dos usos simultáneos, gana uno | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_dos_usos_simultaneos` | pasa |
| US-159 | `base_enlace.feature` · El segundo uso espera el bloqueo de la fila y no se adelanta | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_el_segundo_espera_el_bloqueo` | pasa |
| US-159 | `base_enlace.feature` · Un enlace que vence mientras el segundo uso espera no sirve | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_vence_mientras_espera` | pasa |
| US-159 | `base_enlace.feature` · Un enlace que no sirve no cambia nada | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_activar_con_enlace_que_no_sirve` | pasa en los 4 casos |
| US-159 | `base_enlace.feature` · Un token fuera de 1 a 128 caracteres no activa nada | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_activar_fuera_de_largo` | pasa |
| US-159 | `base_enlace.feature` · Un hash que no es Argon2id deshace todo | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_hash_que_no_es_argon2id` | pasa |
| US-159 | `base_enlace.feature` · La activación cierra las sesiones de la cuenta y no las de otra | `tests/aceptacion/pasos/test_base_enlace_feature.py::test_cierra_solo_las_sesiones_de_la_cuenta` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · Cada ruta responde 410 con el mismo mensaje ante un enlace que no sirve | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_cada_ruta_responde_410_con_el_mismo_mensaje_ante_un_enlace_que_no_sirv` | pasa en los 11 casos |
| US-164 | `enlace_que_no_sirve.feature` · Las respuestas de los cinco estados son idénticas byte a byte | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_las_respuestas_de_los_cinco_estados_son_identicas_byte_a_byte` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · La consulta de un enlace vigente solo devuelve el correo de su dueño | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_la_consulta_de_un_enlace_vigente_solo_devuelve_el_correo_de_su_dueno` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · Un token de más de 128 caracteres es un cuerpo mal formado y no un enlace desconocido | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_un_token_de_mas_de_128_caracteres_es_un_cuerpo_mal_formado_y_no_un_enl` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · El Argon2id no se calcula con un enlace que no sirve | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_el_argon2id_no_se_calcula_con_un_enlace_que_no_sirve` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · Con un enlace vigente el Argon2id se calcula una sola vez | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_con_un_enlace_vigente_el_argon2id_se_calcula_una_sola_vez` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · Ni la consulta ni la activación suman intentos fallidos | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_ni_la_consulta_ni_la_activacion_suman_intentos_fallidos` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · Las rutas de activación no aceptan un correo y no sirven de oráculo de cuentas | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_las_rutas_de_activacion_no_aceptan_un_correo_y_no_sirven_de_oraculo_de` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · Una cuenta dada de baja no activa y su enlace queda pendiente para Q24 | `tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py::test_una_cuenta_dada_de_baja_no_activa_y_su_enlace_queda_pendiente_para_q24` | pasa |
| US-164 | `enlace_que_no_sirve.feature` · La pantalla muestra el mensaje, sin campos, y lleva al ingreso | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-164 | `enlace_que_no_sirve.feature` · Un 410 al activar lleva al mismo estado de la pantalla | Front `tests/spec018/activar_y_entrar.test.tsx` (Vitest) | pasa |
| US-164 | `enlace_que_no_sirve.feature` · El estado de enlace que no sirve se lee a 375 px | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-169 | `entorno_y_ramas.feature` · develop usa la dirección de la vista previa | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_develop_usa_la_direccion_de_la_vista_previa` | pasa |
| US-169 | `entorno_y_ramas.feature` · La rama principal usa la dirección de Production | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_la_rama_principal_usa_la_direccion_de_production` | pasa |
| US-169 | `entorno_y_ramas.feature` · Con --local la dirección es la del Vite local salvo que se pase --url-front | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_con_local_la_direccion_es_la_del_vite_local` | pasa |
| US-169 | `entorno_y_ramas.feature` · --url-front solo acepta https o un servidor local y solo con --local | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_url_front_solo_acepta_https_o_un_servidor_local_y_solo_con_local` | pasa en los 4 casos |
| US-169 | `entorno_y_ramas.feature` · La rama principal exige --confirmo-principal | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_la_rama_principal_exige_confirmo_principal` | pasa |
| US-169 | `entorno_y_ramas.feature` · La marca de la base debe corresponder a la rama | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_la_marca_de_la_base_debe_corresponder_a_la_rama` | pasa en los 4 casos |
| US-169 | `entorno_y_ramas.feature` · Un correo de persona real corre en la rama principal con la marca production sin más banderas | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_un_correo_de_persona_real_corre_en_la_rama_principal` | pasa |
| US-169 | `entorno_y_ramas.feature` · El camino por el Windows lleva las claves por la entrada estándar y nunca el token | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_el_camino_por_el_windows_lleva_las_claves_por_la_entrada_estandar` | pasa |
| US-169 | `entorno_y_ramas.feature` · Con --local la herramienta usa DATABASE_URL o --base y no pasa por el Windows | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_con_local_usa_database_url_y_no_pasa_por_el_windows` | pasa |
| US-169 | `entorno_y_ramas.feature` · Ninguna rama se elige por omisión | `tests/aceptacion/pasos/test_entorno_y_ramas_feature.py::test_ninguna_rama_se_elige_por_omision` | pasa |
| US-167 | `generar_enlaces.feature` · Sin --aplicar la herramienta no escribe nada | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_sin_aplicar_no_escribe_nada` | pasa |
| US-167 | `generar_enlaces.feature` · La corrida en seco dice el estado de cada cuenta | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_la_corrida_en_seco_dice_el_estado_de_cada_cuenta` | pasa en los 6 casos |
| US-167 | `generar_enlaces.feature` · La corrida en seco no se detiene por una cuenta que --aplicar rechazaría | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_la_corrida_en_seco_no_se_detiene_por_una_cuenta_rechazable` | pasa |
| US-167 | `generar_enlaces.feature` · Con --aplicar cada cuenta sin contraseña recibe su enlace | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_con_aplicar_cada_cuenta_sin_contrasena_recibe_su_enlace` | pasa |
| US-167 | `generar_enlaces.feature` · Una cuenta COORDINADOR recibe enlace como una cuenta PROFESOR | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_una_cuenta_coordinador_recibe_enlace` | pasa |
| US-167 | `generar_enlaces.feature` · Una cuenta dada de baja o inexistente rechaza toda la corrida sin escribir | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_una_cuenta_de_baja_rechaza_toda_la_corrida` | pasa |
| US-167 | `generar_enlaces.feature` · Un correo que no existe se rechaza igual y no crea la cuenta | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_un_correo_que_no_existe_se_rechaza_y_no_crea_la_cuenta` | pasa |
| US-167 | `generar_enlaces.feature` · Una cuenta con contraseña se rechaza sin la bandera --incluir-con-clave | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_una_cuenta_con_contrasena_se_rechaza_sin_incluir_con_clave` | pasa |
| US-167 | `generar_enlaces.feature` · Con --incluir-con-clave la cuenta recibe enlace y conserva su contraseña y su sesión hasta usarlo | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_con_incluir_con_clave_conserva_la_contrasena_y_la_sesion` | pasa |
| US-167 | `generar_enlaces.feature` · Un argumento inválido se rechaza antes de abrir ninguna conexión | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_un_argumento_invalido_se_rechaza_antes_de_abrir_ninguna_conexion` | pasa en los 7 casos |
| US-167 | `generar_enlaces.feature` · La herramienta exige una sola fuente de conexión y una lista de correos | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_la_herramienta_exige_una_sola_fuente_y_una_lista` | pasa |
| US-167 | `generar_enlaces.feature` · La herramienta no ofrece fuentes de cuentas distintas de la lista | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_la_herramienta_no_ofrece_otras_fuentes_de_cuentas` | pasa en los 2 casos |
| US-167 | `generar_enlaces.feature` · --dias fija la vigencia entre 1 y 14 días | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_dias_fija_la_vigencia_entre_1_y_14` | pasa en los 2 casos |
| US-167 | `generar_enlaces.feature` · La herramienta no crea cuentas ni reactiva las dadas de baja | `tests/aceptacion/pasos/test_generar_enlaces_feature.py::test_la_herramienta_no_crea_cuentas_ni_reactiva_las_dadas_de_baja` | pasa |
| US-174 | `humo_activacion.feature` · El profesor abre su enlace, activa, entra y vuelve a ingresar | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · El mismo enlace no sirve una segunda vez | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · La cuenta COORDINADOR llega a su pantalla | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · Quien ya tenía contraseña la reemplaza y la vieja deja de servir | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · Con la sesión de otra cuenta abierta el enlace activa la cuenta que corresponde | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · Ninguna petición lleva el token en su dirección y la barra lo pierde | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · Con un Back sin la ruta 26 el humo ve el error de red y no rompe el ingreso | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · El humo se niega a correr contra una dirección que no es local | Front `e2e/humo_activacion.spec.ts` (Playwright) | pasa |
| US-174 | `humo_activacion.feature` · La comprobación sin claves de Production confirma las rutas y las cabeceras | `herramientas_neon/comprobar_produccion_sin_claves.sh`, a mano | pendiente (T087), después de publicar la 0.7.0 en Production |
| US-166 | `ingreso_orienta.feature` · P1 menciona el enlace y a la coordinación | Front `tests/spec018/ingreso_orienta.test.tsx` (Vitest) | pasa |
| US-166 | `ingreso_orienta.feature` · El párrafo nuevo no cambia los rótulos ni el orden de foco de P1 | Front `tests/spec018/ingreso_orienta.test.tsx` (Vitest) | pasa |
| US-166 | `ingreso_orienta.feature` · Una cuenta sin contraseña no se distingue de una desconocida | `tests/aceptacion/pasos/test_ingreso_orienta_feature.py::test_una_cuenta_sin_contrasena_no_se_distingue_de_una_desconocida` | pasa |
| US-166 | `ingreso_orienta.feature` · Un enlace pendiente no abre sesión ni cambia el mensaje | `tests/aceptacion/pasos/test_ingreso_orienta_feature.py::test_un_enlace_pendiente_no_abre_sesion_ni_cambia_el_mensaje` | pasa |
| US-166 | `ingreso_orienta.feature` · Un token ya usado tampoco entra por el ingreso | `tests/aceptacion/pasos/test_ingreso_orienta_feature.py::test_un_token_ya_usado_tampoco_entra_por_el_ingreso` | pasa |
| US-166 | `ingreso_orienta.feature` · El límite de cinco fallos del ingreso no cambia | `tests/aceptacion/pasos/test_ingreso_orienta_feature.py::test_el_limite_de_cinco_fallos_del_ingreso_no_cambia` | pasa |
| US-173 | `migracion_y_publicacion.feature` · El clúster desechable aplica V1_18 y las pruebas pasan | `tests/aceptacion/pasos/test_migracion_y_publicacion_feature.py::test_el_cluster_desechable_aplica_v1_18_y_las_pruebas_pasan` | pasa |
| US-173 | `migracion_y_publicacion.feature` · V1_18 no cambia ninguna fila existente | `tests/aceptacion/pasos/test_migracion_y_publicacion_feature.py::test_v1_18_no_cambia_ninguna_fila_existente` | pasa |
| US-173 | `migracion_y_publicacion.feature` · V1_18 migra una base sin el rol de la aplicación y le da EXECUTE si el rol existe | `tests/aceptacion/pasos/test_migracion_y_publicacion_feature.py::test_v1_18_migra_una_base_sin_el_rol_de_la_aplicacion_y_le_da_execute_si_el` | pasa |
| US-173 | `migracion_y_publicacion.feature` · V1_18 revoca el EXECUTE de PUBLIC y Flyway valida las migraciones anteriores | `tests/aceptacion/pasos/test_migracion_y_publicacion_feature.py::test_v1_18_revoca_el_execute_de_public_y_flyway_valida_las_migraciones_ante` | pasa |
| US-173 | `migracion_y_publicacion.feature` · El plan fija el orden de publicación | `tests/aceptacion/pasos/test_migracion_y_publicacion_feature.py::test_el_plan_fija_el_orden_de_publicacion` | pasa |
| US-173 | `migracion_y_publicacion.feature` · Un Front con un Back que todavía no tiene la ruta 26 no rompe el ingreso | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-173 | `migracion_y_publicacion.feature` · develop se migra desde el Windows con respaldo previo | `herramientas_neon/migrar_018.sh develop`, a mano en el Windows | pendiente (T082) |
| US-173 | `migracion_y_publicacion.feature` · La rama principal termina con salida 3 por Q22 y sigue con DESDE_PASO | `herramientas_neon/migrar_018.sh principal` con `DESDE_PASO=3`, a mano en el Windows | pendiente (T085) |
| US-173 | `migracion_y_publicacion.feature` · Generar los enlaces reales va al final y solo en la rama principal ya publicada | `db/herramientas/generar_enlaces.py --rama principal`, a mano | pendiente (T090), al final y solo en la rama principal |
| US-162 | `pantalla_activar.feature` · El Front lee el token del fragmento y lo quita de la dirección antes de pedir nada | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · La consulta lleva el token solo en el cuerpo | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · Mientras comprueba el enlace la pantalla lo dice y no muestra campos | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · Con un enlace vigente la pantalla muestra el correo y los dos campos | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · P11 se muestra aunque el navegador tenga la sesión de otra cuenta | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · La dirección sin token dice cómo seguir | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · Recargar la página después de leer el token no lo recupera | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · El botón Atrás no vuelve a una dirección con el token | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · Si no se puede comprobar el enlace la pantalla no dice que el enlace no sirve | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa en los 3 casos |
| US-162 | `pantalla_activar.feature` · Intentar de nuevo repite la consulta con el token en memoria | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · Los campos se leen y se alcanzan con el teclado a 375 px | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-162 | `pantalla_activar.feature` · Las cabeceras de seguridad cubren toda ruta del Front | Front `tests/spec018/cabeceras.test.ts` (Vitest) | pasa |
| US-160 | `privilegios_y_controles.feature` · Los privilegios del rol son los de la lista y nada más | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_privilegios_del_rol` | pasa |
| US-160 | `privilegios_y_controles.feature` · El rol no lee la tabla de enlaces | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_el_rol_no_lee_los_enlaces` | pasa |
| US-160 | `privilegios_y_controles.feature` · El rol no reescribe la credencial ni el enlace por su cuenta | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_el_rol_no_reescribe` | pasa |
| US-160 | `privilegios_y_controles.feature` · Las funciones tienen la definición que las hace seguras | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_definicion_de_las_funciones` | pasa |
| US-160 | `privilegios_y_controles.feature` · Un objeto temporal con el nombre de una tabla no desvía la función | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_tabla_temporal` | pasa |
| US-160 | `privilegios_y_controles.feature` · El rol activa con la función y la activación cambia la credencial y cierra las sesiones | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_el_rol_activa` | pasa |
| US-160 | `privilegios_y_controles.feature` · La comprobación de crear_rol_app.sql detecta una concesión de más | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_comprobacion_detecta_concesion` | pasa en los 6 casos |
| US-160 | `privilegios_y_controles.feature` · La comprobación exige el EXECUTE que la aplicación necesita | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_comprobacion_exige_execute` | pasa |
| US-160 | `privilegios_y_controles.feature` · PUBLIC no ejecuta ninguna función SECURITY DEFINER de abet ni de acceso | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_public_no_ejecuta` | pasa |
| US-160 | `privilegios_y_controles.feature` · Los roles de lectura no ejecutan funciones SECURITY DEFINER | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_roles_de_lectura` | pasa en los 3 casos |
| US-160 | `privilegios_y_controles.feature` · Una base anterior a V1_18 sigue sirviendo al script | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_base_anterior_sirve_al_script` | pasa |
| US-172 | `privilegios_y_controles.feature` · Con la base sana Q24 devuelve 0 filas | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q24_base_sana` | pasa |
| US-172 | `privilegios_y_controles.feature` · Un enlace pendiente y vigente de una cuenta dada de baja aparece sin mostrar el correo | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q24_pendiente_de_baja` | pasa |
| US-172 | `privilegios_y_controles.feature` · Un enlace vencido o anulado de una cuenta dada de baja no es falla de Q24 | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q24_vencido_o_anulado_de_baja` | pasa en los 2 casos |
| US-172 | `privilegios_y_controles.feature` · Un enlace usado sin credencial aparece | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q24_usado_sin_credencial` | pasa |
| US-172 | `privilegios_y_controles.feature` · Un segundo enlace pendiente no llega a Q24 porque la base lo impide | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q24_segundo_pendiente` | pasa |
| US-172 | `privilegios_y_controles.feature` · controles_neon.sql suma Q24 y el mensaje final nombra Q01 a Q14 y Q16 a Q24 | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_controles_suman_q24` | pasa |
| US-172 | `privilegios_y_controles.feature` · Con un enlace de una cuenta dada de baja controles_neon.sql termina con error | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_controles_con_error` | pasa |
| US-172 | `privilegios_y_controles.feature` · En una base anterior a V1_18 Q24 se omite sin error | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q24_se_omite_sin_v1_18` | pasa |
| US-172 | `privilegios_y_controles.feature` · pruebas.sql avisa que Q24 y Q25 pasaron | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_pruebas_sql_avisa` | pasa |
| US-172 | `privilegios_y_controles.feature` · Q25 cuenta las contraseñas de personas reales que ningún enlace reemplazó | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q25_cuenta` | pasa |
| US-172 | `privilegios_y_controles.feature` · Después de activar con un enlace, la cuenta real deja de contar en Q25 | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q25_baja_tras_activar` | pasa |
| US-172 | `privilegios_y_controles.feature` · Q25 no cuenta cuentas de prueba, dadas de baja ni sin contraseña | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_q25_no_cuenta` | pasa |
| US-172 | `privilegios_y_controles.feature` · El respaldo de Neon no lleva los hashes de los enlaces | `tests/aceptacion/pasos/test_privilegios_y_controles_feature.py::test_respaldo_sin_hashes` | pasa |
| US-165 | `reemplazo.feature` · El enlace reemplaza la contraseña y cierra las sesiones anteriores | `tests/aceptacion/pasos/test_reemplazo_feature.py::test_el_enlace_reemplaza_la_contrasena_y_cierra_las_sesiones_anteriores` | pasa |
| US-165 | `reemplazo.feature` · La contraseña vieja deja de servir y la nueva sirve | `tests/aceptacion/pasos/test_reemplazo_feature.py::test_la_contrasena_vieja_deja_de_servir_y_la_nueva_sirve` | pasa |
| US-165 | `reemplazo.feature` · Mientras nadie use el enlace la contraseña vieja sigue sirviendo | `tests/aceptacion/pasos/test_reemplazo_feature.py::test_mientras_nadie_use_el_enlace_la_contrasena_vieja_sigue_sirviendo` | pasa |
| US-165 | `reemplazo.feature` · Un enlace vencido no cambia la contraseña vieja | `tests/aceptacion/pasos/test_reemplazo_feature.py::test_un_enlace_vencido_no_cambia_la_contrasena_vieja` | pasa |
| US-165 | `reemplazo.feature` · Un enlace no toca la contraseña ni las sesiones de otra cuenta | `tests/aceptacion/pasos/test_reemplazo_feature.py::test_un_enlace_no_toca_la_contrasena_ni_las_sesiones_de_otra_cuenta` | pasa |
| US-165 | `reemplazo.feature` · La respuesta no revela si la cuenta ya tenía contraseña | `tests/aceptacion/pasos/test_reemplazo_feature.py::test_la_respuesta_no_revela_si_la_cuenta_ya_tenia_contrasena` | pasa |
| US-165 | `reemplazo.feature` · La cuenta COORDINADOR con contraseña asignada también la reemplaza | `tests/aceptacion/pasos/test_reemplazo_feature.py::test_la_cuenta_coordinador_con_contrasena_asignada_tambien_la_reemplaza` | pasa |
| US-165 | `reemplazo.feature` · La pantalla es la misma con o sin contraseña anterior | Front `tests/spec018/pantalla_activar.test.tsx` (Vitest) | pasa |
| US-170 | `reenvio.feature` · Reenviar un enlace vencido anula el anterior y deja uno solo pendiente | `tests/aceptacion/pasos/test_reenvio_feature.py::test_reenviar_un_enlace_vencido_anula_el_anterior` | pasa |
| US-170 | `reenvio.feature` · Reenviar un enlace vigente que se perdió también anula el anterior | `tests/aceptacion/pasos/test_reenvio_feature.py::test_reenviar_un_enlace_vigente_tambien_anula_el_anterior` | pasa |
| US-170 | `reenvio.feature` · El enlace anterior deja de servir y el nuevo sirve | `tests/aceptacion/pasos/test_reenvio_feature.py::test_el_enlace_anterior_deja_de_servir_y_el_nuevo_sirve` | pasa |
| US-170 | `reenvio.feature` · Anular el enlace anterior no toca la credencial ni las sesiones | `tests/aceptacion/pasos/test_reenvio_feature.py::test_anular_el_anterior_no_toca_la_credencial_ni_las_sesiones` | pasa |
| US-170 | `reenvio.feature` · Dos corridas seguidas dejan un solo enlace pendiente | `tests/aceptacion/pasos/test_reenvio_feature.py::test_dos_corridas_seguidas_dejan_un_solo_pendiente` | pasa |
| US-170 | `reenvio.feature` · Quien ya activó no recibe un enlace de reenvío sin --incluir-con-clave | `tests/aceptacion/pasos/test_reenvio_feature.py::test_quien_ya_activo_no_recibe_un_enlace_sin_incluir_con_clave` | pasa |
| US-170 | `reenvio.feature` · Si un correo de la lista se rechaza ningún enlace anterior se anula | `tests/aceptacion/pasos/test_reenvio_feature.py::test_si_un_correo_se_rechaza_ningun_enlace_anterior_se_anula` | pasa |
| US-170 | `reenvio.feature` · La corrida en seco no anula el enlace pendiente | `tests/aceptacion/pasos/test_reenvio_feature.py::test_la_corrida_en_seco_no_anula_el_pendiente` | pasa |
| US-170 | `reenvio.feature` · Un error a medias deshace la anulación y el enlace anterior sigue pendiente | `tests/aceptacion/pasos/test_reenvio_feature.py::test_un_error_a_medias_deshace_la_anulacion` | pasa |
| US-161 | `rutas_publicas.feature` · La lista pública tiene exactamente seis rutas | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_la_lista_publica_tiene_exactamente_seis_rutas` | pasa |
| US-161 | `rutas_publicas.feature` · Las rutas públicas de activación no piden sesión | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_las_rutas_publicas_de_activacion_no_piden_sesion` | pasa |
| US-161 | `rutas_publicas.feature` · Una ruta fuera de la lista exige sesión | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_una_ruta_fuera_de_la_lista_exige_sesion` | pasa |
| US-161 | `rutas_publicas.feature` · Una ruta de activación que no está en la lista y no pide sesión hace fallar la prueba | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_una_ruta_de_activacion_que_no_esta_en_la_lista_y_no_pide_sesion_hace_f` | pasa |
| US-161 | `rutas_publicas.feature` · Ninguna ruta de activación declara parámetros de camino ni de consulta | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_ninguna_ruta_de_activacion_declara_parametros_de_camino_ni_de_consulta` | pasa |
| US-161 | `rutas_publicas.feature` · Un token en la consulta de la dirección no se lee | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_un_token_en_la_consulta_de_la_direccion_no_se_lee` | pasa |
| US-161 | `rutas_publicas.feature` · Un campo de más en el cuerpo se rechaza sin repetirlo | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_un_campo_de_mas_en_el_cuerpo_se_rechaza_sin_repetirlo` | pasa |
| US-161 | `rutas_publicas.feature` · La consulta tampoco acepta un correo ni campos de más | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_la_consulta_tampoco_acepta_un_correo_ni_campos_de_mas` | pasa |
| US-161 | `rutas_publicas.feature` · Toda respuesta de las rutas 26 y 27 lleva Cache-Control no-store | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_toda_respuesta_de_las_rutas_26_y_27_lleva_cache_control_no_store` | pasa |
| US-161 | `rutas_publicas.feature` · Ante un token desconocido ninguna ruta fija una cookie | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_ante_un_token_desconocido_ninguna_ruta_fija_una_cookie` | pasa |
| US-161 | `rutas_publicas.feature` · El registro de la aplicación no guarda el token, el hash ni la contraseña | `tests/aceptacion/pasos/test_rutas_publicas_feature.py::test_el_registro_de_la_aplicacion_no_guarda_el_token_el_hash_ni_la_contrase` | pasa |

## Enmiendas de la construcción

- **FR-062 y `acceso.spec.md`.** `hash_token` es `text` con `ck_enlace_activacion_token` y no `char(64)`, porque un `char(64)` rechaza un valor de 65 caracteres con el SQLSTATE 22001 y el escenario «Un hash que no tiene 64 minúsculas hexadecimales no entra» pide el 23514 de la restricción.
- **FR-067.** `src/App.tsx` lee el token también con cada `hashchange`, porque pegar el enlace en una pestaña que ya tiene la aplicación abierta solo cambia el fragmento y no vuelve a cargar el módulo.
- **FR-072.** `generar_enlaces.py` sale con código 3 si el Windows o la base no responden, como `asignar_claves.py`, y con código 4 si los archivos fallan después de guardar los enlaces en la base.
- **FR-073.** `--aplicar` sin `--salida` es un `ENLACES_ARGUMENTOS` y sale de la lista de salidas rechazadas, como en el último ejemplo del esquema de argumentos inválidos de `generar_enlaces.feature`.
- **`reemplazo.feature`.** La sesión de los Antecedentes se abre hace 1 hora y no hace 1 día, porque `ck_sesion_vigencia` limita la vida de una sesión a 12 horas y la base rechaza una sesión vigente de un día.

## Revisión de otro proveedor

La revisión de otro proveedor (T070) corre sobre el commit de esta rama con dos lectores de solo lectura, Copilot sobre el código y OpenCode sobre las pruebas, y esta sección registra sus hallazgos y su resolución.

## Lo que no se verificó

- `flyway validate` y la migración de V1_18 en las dos ramas de Neon (T082 y T085), que corren desde el Windows, porque Flyway no llega al clúster desechable de la Mac, que solo tiene socket Unix.
- Los cuatro escenarios `@manual_windows` de la tabla (T082, T085, T087 y T090).
- `e2e/humo_quimica.spec.ts`, `e2e/humo_resumen.spec.ts` y `e2e/humo_zip.spec.ts`, que fallan en 0 ms porque piden `EXPORTS_QUIMICA`, igual que en la 017. La 018 no toca esas pantallas.
- La CI de las dos ramas, que corre recién con el PR.
- El aviso «fixture 'ctx' not found» que el agente B informó en una corrida suya, que no aparece en la suite completa ni en la corrida aislada.
- `ruff` y `mypy`, que el entorno local no instala.
- Una lectura de P11 con un lector de pantalla real.
