# Auditoría de cierre de la spec 016, R-18 propuesto y coordinación que dicta

Este archivo cruza cada escenario de la spec 016 con la prueba que lo comprueba y su resultado. La construcción está en `feat/016-r18-y-doble-rol` del Back (commits locales `982ee33`, `1c8deb5`, `3e55576`, `5a0b10e` y `3f3f9bc` sobre `develop` `054ef76`) y del Front (commits locales hasta `71beab0` sobre `develop` `5033ebd`), sin push.

## Corridas del 2026-12-07

| Comando, en el worktree de cada repo | Resultado |
| --- | --- |
| Back, `uv run pytest -q` (commit `3f3f9bc`, ~15:28) | 3422 aprobadas, 18 omitidas y 0 fallas |
| Back, `bash scripts/preflight.sh` (commit `3f3f9bc`) | Sin fallas |
| Back, con `ABET_FRONT_RAIZ` en `wt/front-016`, `test_guia_y_privacidad_feature.py` y `test_matriz_cumplimiento_feature.py` | 55 aprobadas y 1 falla (`cumplimiento.md` atrasado), y 56 aprobadas tras regenerarlo con `scripts/matriz_cumplimiento.py --front`, cambio que entra en el commit de este cierre y no en `3f3f9bc` |
| Front, `npx vitest run` (rama `feat/016-r18-y-doble-rol`, commit `71beab0`) | 688 aprobadas |

Las pruebas nuevas de cada historia fallan antes del cambio y quedan en verde tras la construcción y la corrección de hallazgos en `3f3f9bc` (Back) y `71beab0` (Front).

## Escenario, prueba y resultado

Los siete `.feature` de `specs/016-r18-y-doble-rol/aceptacion/` reúnen 69 escenarios y 80 casos. En el Back, 59 escenarios quedan enlazados con `@scenario` en `tests/aceptacion/pasos/test_r18_feature.py`, `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py` y `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py`. En el Front, 7 escenarios delegados a Vitest están en `tests/spec016/r18_en_p8.test.tsx` y `tests/spec016/subir_desde_p2.test.tsx`, y 3 escenarios `@playwright` están en `e2e/humo_r18.spec.ts`.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-129 | `r18_descarga.feature` · La coordinación de la carrera descarga el R-18 de un curso con dos secciones publicadas | `tests/aceptacion/pasos/test_r18_feature.py::test_la_coordinacion_descarga_el_r18_de_un_curso_con_dos_secciones` | pasa |
| US-129 | `r18_descarga.feature` · Un PROFESOR pide el R-18 y recibe 403 sin que la API lea ninguna sección | `tests/aceptacion/pasos/test_r18_feature.py::test_un_profesor_pide_el_r18_y_recibe_403` | pasa |
| US-129 | `r18_descarga.feature` · Un curso fuera del alcance o sin cargas publicadas responde 409 con el mismo detail | `tests/aceptacion/pasos/test_r18_feature.py::test_un_curso_fuera_del_alcance_o_sin_cargas_responde_409` | pasa en los 2 ejemplos |
| US-129 | `r18_descarga.feature` · Un pedido mal formado de la coordinación responde 422 después del 403 | `tests/aceptacion/pasos/test_r18_feature.py::test_un_pedido_mal_formado_responde_422_despues_del_403` | pasa en los 3 ejemplos |
| US-129 | `r18_descarga.feature` · La marca de propuesta se ve en cada hoja y en las propiedades del libro | `tests/aceptacion/pasos/test_r18_feature.py::test_la_marca_de_propuesta_se_ve_en_cada_hoja` | pasa |
| US-129 | `r18_descarga.feature` · El sistema no agrega al libro códigos de estudiante, correos ni nombres de personas | `tests/aceptacion/pasos/test_r18_feature.py::test_el_libro_no_lleva_codigos_ni_correos_ni_nombres` | pasa |
| US-129 | `r18_descarga.feature` · La descarga es de solo lectura y deja una línea de registro sin correos | `tests/aceptacion/pasos/test_r18_feature.py::test_la_descarga_es_de_solo_lectura_y_deja_una_linea_de_registro` | pasa |
| US-129 | `r18_descarga.feature` · Un curso con cargas de dos carreras en el periodo no mezcla sus cifras | `tests/aceptacion/pasos/test_r18_feature.py::test_un_curso_con_cargas_de_dos_carreras_no_mezcla_sus_cifras` | pasa |
| US-130 | `r18_hojas.feature` · La hoja de indicadores del curso trae las mismas cifras que la ruta 20 | `tests/aceptacion/pasos/test_r18_feature.py::test_la_hoja_de_indicadores_trae_las_cifras_de_la_ruta_20` | pasa |
| US-130 | `r18_hojas.feature` · Un curso con seis PI trae sus seis PI en las hojas de indicadores, por sección y de acciones | `tests/aceptacion/pasos/test_r18_feature.py::test_un_curso_con_seis_pi_trae_sus_seis_pi_en_las_hojas` | pasa |
| US-130 | `r18_hojas.feature` · Los niveles de las secciones suman los del curso en cada PI | `tests/aceptacion/pasos/test_r18_feature.py::test_los_niveles_de_las_secciones_suman_los_del_curso` | pasa |
| US-130 | `r18_hojas.feature` · Una sección sin carga aparece con el estado Sin carga y las cifras vacías | `tests/aceptacion/pasos/test_r18_feature.py::test_una_seccion_sin_carga_aparece_con_las_cifras_vacias` | pasa |
| US-130 | `r18_hojas.feature` · Un PI con distinto nivel esperado entre secciones deja vacío el logro del curso y lo conserva por sección | `tests/aceptacion/pasos/test_r18_feature.py::test_un_pi_con_distinto_nivel_esperado_deja_vacio_el_logro_del_curso` | pasa |
| US-130 | `r18_hojas.feature` · Un conjunto de reglas provisional marca los indicadores y la hoja del curso | `tests/aceptacion/pasos/test_r18_feature.py::test_un_conjunto_provisional_marca_los_indicadores` | pasa |
| US-131 | `r18_hojas.feature` · Entra solo la declaración vigente de cada carga | `tests/aceptacion/pasos/test_r18_feature.py::test_entra_solo_la_declaracion_vigente` | pasa |
| US-131 | `r18_hojas.feature` · Una sección sin declaración aparece como pendiente y su borrador no entra | `tests/aceptacion/pasos/test_r18_feature.py::test_una_seccion_sin_declaracion_aparece_como_pendiente` | pasa |
| US-131 | `r18_hojas.feature` · Un PI sin calificados no lleva acción | `tests/aceptacion/pasos/test_r18_feature.py::test_un_pi_sin_calificados_no_lleva_accion` | pasa |
| US-131 | `r18_hojas.feature` · El R-18 no inventa responsable, plazo ni estado, ni nombra a quien declara | `tests/aceptacion/pasos/test_r18_feature.py::test_el_r18_no_inventa_responsable_plazo_ni_estado` | pasa |
| US-131 | `r18_hojas.feature` · Una acción que empieza por un signo de fórmula sale como texto | `tests/aceptacion/pasos/test_r18_feature.py::test_una_accion_con_signo_de_formula_sale_como_texto` | pasa en los 4 ejemplos |
| US-132 | `r18_en_p8.feature` · La coordinación ve en P8 el botón del R-18 con su aviso de propuesta | `tests/spec016/r18_en_p8.test.tsx::La coordinación ve en P8 el botón del R-18 con su aviso de propuesta` | pasa |
| US-132 | `r18_en_p8.feature` · El botón se deshabilita mientras se arma el archivo | `tests/spec016/r18_en_p8.test.tsx::El botón se deshabilita mientras se arma el archivo` | pasa |
| US-132 | `r18_en_p8.feature` · Un error de la ruta 22 muestra el detail de la API | `tests/spec016/r18_en_p8.test.tsx::Un error de la ruta 22 muestra el detail de la API ($estado)` | pasa en los 2 ejemplos (`it.each`) |
| US-132 | `r18_en_p8.feature` · Sin respuesta del servicio P8 lo dice sin inventar un archivo | `tests/spec016/r18_en_p8.test.tsx::Sin respuesta del servicio P8 lo dice sin inventar un archivo` | pasa |
| US-132 | `r18_en_p8.feature` · Un nombre de archivo que no cumple el patrón se reemplaza por el nombre por defecto | `tests/spec016/r18_en_p8.test.tsx::Un nombre de archivo que no cumple el patrón se reemplaza por el nombre por defecto` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · Sube en la sección que dicta y su rol sigue siendo COORDINADOR | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_sube_en_la_seccion_que_dicta_y_su_rol_sigue_siendo_coordinador` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · El export de Blackboard Ultra con el idioma en español se carga igual que el de inglés | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_el_export_de_ultra_en_espanol_se_carga_igual` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · Sin fila en docente_seccion no sube aunque la sección esté en su alcance | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_sin_fila_en_docente_seccion_no_sube` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · Una fila en docente_seccion fuera de su alcance de coordinación no da escritura | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_una_fila_fuera_de_su_alcance_no_da_escritura` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · Edita el análisis en la sección que dicta | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_edita_el_analisis_en_la_seccion_que_dicta` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · Declara y obtiene el R-17 de su sección | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_declara_y_obtiene_el_r17_de_su_seccion` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · Lee sin editar el análisis de la sección de otro profesor | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_lee_sin_editar_el_analisis_de_otro_profesor` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · Una cuenta dada de baja recibe 401 aunque conserve su fila en docente_seccion | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_una_cuenta_dada_de_baja_recibe_401` | pasa |
| US-133 | `coordinacion_que_dicta.feature` · La lectura de la coordinación no cambia con la fila de docente_seccion | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_la_lectura_de_la_coordinacion_no_cambia` | pasa |
| US-134 | `coordinacion_que_dicta.feature` · El R-17 de la sección que dicta la coordinación lleva su nombre en D10 | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_el_r17_de_la_seccion_que_dicta_lleva_su_nombre_en_d10` | pasa |
| US-134 | `coordinacion_que_dicta.feature` · La programación completa el nombre nulo de la cuenta COORDINADOR que dicta sin cambiar su rol | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_programacion_completa_el_nombre_del_coordinador` | pasa |
| US-134 | `coordinacion_que_dicta.feature` · Una cuenta COORDINADOR que no dicta en el archivo no recibe nombre | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_programacion_no_da_nombre_al_que_no_dicta` | pasa |
| US-135 | `subir_desde_p2.feature` · La ruta 4 marca puede_subir en la sección que dicta la coordinación | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_la_ruta_4_marca_puede_subir_en_la_seccion_que_dicta` | pasa |
| US-135 | `subir_desde_p2.feature` · La ruta 4 marca puede_subir en las secciones del profesor | `tests/aceptacion/pasos/test_coordinacion_que_dicta_feature.py::test_la_ruta_4_marca_puede_subir_en_las_secciones_del_profesor` | pasa |
| US-135 | `subir_desde_p2.feature` · P2 pinta «Subir export» solo donde puede_subir es verdadero | `tests/spec016/subir_desde_p2.test.tsx::P2 pinta «Subir export» solo donde puede_subir es verdadero` y `tests/spec016/subir_desde_p2.test.tsx::«Subir export» abre SubirExport de 450004 sección 410` | pasan |
| US-135 | `subir_desde_p2.feature` · Un Back anterior sin el campo deja P2 como hoy | `tests/spec016/subir_desde_p2.test.tsx::Un Back anterior sin el campo deja P2 como hoy` | pasa |
| US-136 | `coordinacion_que_dicta.feature` · Q20 no lista a una coordinación que dicta dentro de su alcance | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_q20_no_lista_a_la_que_dicta_dentro` | pasa |
| US-136 | `coordinacion_que_dicta.feature` · Q20 lista a una coordinación con una fila de docente_seccion fuera de su alcance | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_q20_lista_a_la_que_dicta_fuera` | pasa |
| US-136 | `coordinacion_que_dicta.feature` · La programación avisa según el alcance de la cuenta COORDINADOR que asigna | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_aviso_segun_el_alcance` | pasa en los 2 ejemplos |
| US-136 | `coordinacion_que_dicta.feature` · La programación avisa que una cuenta COORDINADOR dada de baja no podrá subir ni declarar aunque su alcance cubra la sección | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_aviso_de_la_cuenta_de_baja` | pasa |
| US-137 | `puesta_en_marcha_ambiental.feature` · El registro de la coordinación de una carrera corre en seco sin escribir y sin repetir el correo | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_registro_de_carrera_en_seco` | pasa |
| US-137 | `puesta_en_marcha_ambiental.feature` · Con --aplicar el registro crea la fila de carrera con la asignatura y el periodo nulos | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_registro_de_carrera_aplicado` | pasa |
| US-137 | `puesta_en_marcha_ambiental.feature` · Una segunda corrida del registro no suma filas | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_registro_de_carrera_repetido` | pasa |
| US-137 | `puesta_en_marcha_ambiental.feature` · Un correo que ya es PROFESOR se rechaza sin cambiar el rol | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_registro_de_carrera_de_un_profesor` | pasa |
| US-137 | `puesta_en_marcha_ambiental.feature` · El registro rechaza los argumentos que no acepta antes de escribir | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_registro_de_carrera_con_argumentos_invalidos` | pasa en los 2 ejemplos |
| US-138 | `puesta_en_marcha_ambiental.feature` · Con la marca production y sin el permiso explícito el plan no escribe | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_plan_en_production_sin_permiso` | pasa |
| US-138 | `puesta_en_marcha_ambiental.feature` · Con la marca production, el permiso y la huella de la corrida en seco el plan escribe los PI confirmados | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_plan_en_production_con_huella` | pasa |
| US-138 | `puesta_en_marcha_ambiental.feature` · Una huella distinta deshace el plan entero | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_plan_con_huella_distinta` | pasa |
| US-138 | `puesta_en_marcha_ambiental.feature` · La sección con su plan nuevo queda lista para recibir exports | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_seccion_con_plan_nuevo` | pasa |
| US-139 | `puesta_en_marcha_ambiental.feature` · Con la marca production y --produccion se guarda la clave de un correo real autorizado | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_clave_con_produccion` | pasa |
| US-139 | `puesta_en_marcha_ambiental.feature` · Sin --produccion un correo real sigue rechazado en la rama principal | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_clave_sin_produccion` | pasa |
| US-139 | `puesta_en_marcha_ambiental.feature` · --produccion no admite el archivo de claves | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_produccion_sin_archivo_de_claves` | pasa |
| US-139 | `puesta_en_marcha_ambiental.feature` · --produccion no crea ni reactiva cuentas | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_produccion_no_crea_cuentas` | pasa |
| US-140 | `puesta_en_marcha_ambiental.feature` · Sin otra coordinación de AMB activa con credencial la baja no se aplica | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_baja_sin_otra_coordinacion` | pasa en los 3 ejemplos |
| US-140 | `puesta_en_marcha_ambiental.feature` · La baja en seco informa lo que haría sin escribir | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_baja_en_seco` | pasa |
| US-140 | `puesta_en_marcha_ambiental.feature` · La baja pone activo falso, conserva las filas y cierra las sesiones | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_baja_aplicada` | pasa |
| US-140 | `puesta_en_marcha_ambiental.feature` · Una segunda corrida de la baja informa 0 | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_baja_repetida` | pasa |
| US-140 | `puesta_en_marcha_ambiental.feature` · Q22 lista una cuenta de prueba activa en una base de la rama principal | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_q22_en_production` | pasa |
| US-140 | `puesta_en_marcha_ambiental.feature` · Q22 no avisa en una base de develop | `tests/aceptacion/pasos/test_puesta_en_marcha_ambiental_feature.py::test_q22_en_develop` | pasa |
| US-141 | `humo_con_la_cuenta_del_director.feature` · El humo descarga el R-18 y no deja la clave en el informe ni en las trazas | `e2e/humo_r18.spec.ts::El humo descarga el R-18 y no deja la clave en el informe ni en las trazas` | pasa con API simulada (omitida sin variables, pendiente en Production) |
| US-141 | `humo_con_la_cuenta_del_director.feature` · Sin las variables el humo no abre el navegador | `e2e/humo_r18.spec.ts::Sin las variables el humo no abre el navegador` | pasa |
| US-141 | `humo_con_la_cuenta_del_director.feature` · El humo con la cuenta real no sube ni declara | `e2e/humo_r18.spec.ts::El humo con la cuenta real no sube ni declara` | pasa con API simulada (omitida sin variables, pendiente en Production) |
| US-142 | `r18_hojas.feature` · La constancia lista la carga, la carrera y el conjunto de reglas de cada sección incluida | `tests/aceptacion/pasos/test_r18_feature.py::test_la_constancia_lista_la_carga_la_carrera_y_el_conjunto` | pasa |
| US-142 | `r18_hojas.feature` · La constancia explica cada omisión con el motivo propio del R-18 | `tests/aceptacion/pasos/test_r18_feature.py::test_la_constancia_explica_cada_omision` | pasa |
| US-142 | `r18_hojas.feature` · Dos descargas sin cambios dan las mismas celdas salvo la hora de generación | `tests/aceptacion/pasos/test_r18_feature.py::test_dos_descargas_dan_las_mismas_celdas` | pasa |

Además de los escenarios, en el Back `tests/test_permisos.py`, `tests/test_api_secciones.py`, `tests/test_cifras_del_curso.py`, `tests/test_celdas.py`, `tests/test_r17.py`, `tests/test_r17_disponibilidad.py`, `tests/test_lector.py`, `tests/test_carga.py`, `tests/test_constancia.py`, `tests/test_api_cargas.py`, `tests/test_api_avance.py`, `tests/test_cargar_programacion.py`, `tests/test_rutas_protegidas.py`, `tests/test_generador_exports.py`, `tests/test_profesores_sin_nombre.py` y los módulos `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, `tests/aceptacion/pasos/test_cursos_listos_feature.py`, `tests/aceptacion/pasos/test_secciones_sin_docente_feature.py`, `tests/aceptacion/pasos/test_alcance_coordinacion_feature.py` y `tests/aceptacion/pasos/test_plan_ambiental_feature.py` prueban reglas BR-R18, BR-ACCESO-17, D10, encabezados en español y tope de seis PI. En el Front, `tests/spec016/api_r18.test.ts`, `tests/spec016/p4_coordinacion_que_dicta.test.tsx`, `tests/spec016/humo_variables.test.ts`, `e2e/r18_en_p8_y_p2.spec.ts` y `e2e/visual.spec.ts` prueban la ruta 22, P4 de la coordinación que dicta, las variables del humo y la vista a 375 y 1100 px con la API simulada.

## Revisión

| Tarea | Revisor | Resultado |
| --- | --- | --- |
| Revisión independiente del diff del Back (`982ee33` y `1c8deb5`) y hallazgos previos | Revisores previos (`Opus` y revisión de 016) | Los hallazgos en `--produccion`, Q20, etapa `SIN_PROFESOR`, consultas SQL y consejo de `SECCION_NO_COINCIDE` quedan corregidos en `1c8deb5`, `3e55576` (Back) y `e111361` (Front) |
| Revisión adversarial del 2026-12-07 sobre Back y Front | Revisión adversarial | Detecta 12 hallazgos confirmados (un mensaje en código para `COLUMNA_CODIGO_AUSENTE` y once en documentos), todos corregidos en `3f3f9bc` (Back) y `71beab0` (Front) |
| Revisión de `71beab0` en el Front (solo documentos) | Gemini | Cinco afirmaciones comprobadas y cero defectos reales |

## Evidencia en staging

En Blackboard Ultra staging (2026-12-07 15:26), las actividades de rúbrica de una fila por PI «ABET SO6.1» y «ABET SO6.2» se exportan como columnas propias con «3,00» y «2,00». El lector y la validación de `feat/016-r18-y-doble-rol` aceptan ese export con encabezados en español y la carga resulta publicable con un código sintético `99000001`.

## Desviaciones de la construcción

- **Tope de PI en el R-17 y plan de Ambiental.** Con la decisión D-66 vigente desde el 2026-12-07, cada curso de Ambiental mide todos los PI de cada SO, así que `TOPE_DE_PI` en `abet_carga/r17.py` pasa de 5 a 6 (BR-R17-08) y `db/datos/plan_ambiental_2026_2.sql` declara 18 pares en lugar de los 8 provisionales.
- **Encabezados de Blackboard Ultra en español.** `abet_carga/lector.py` reconoce «Nombre de usuario», «ID de estudiante» y `[Puntos totales: 4 Puntuación]` (BR-CARGA-07, BR-CARGA-14 y BR-CARGA-15), y `COLUMNA_CODIGO_AUSENTE` nombra los encabezados en inglés y español.
- **Avance y consultas SQL para la coordinación que dicta.** `abet_carga/avance.py` (`SIN_PROFESOR`), `cursos_listos_prueba.sql`, `secciones_sin_docente.sql` y `profesores_sin_nombre.sql` cuentan como docente a la cuenta COORDINADOR activa dentro de su alcance, aunque la propuesta inicial mantenía `SIN_PROFESOR` sin cambio.
- **Resumen de controles y pantalla del Front.** `controles_neon.sql` conserva la cadena «Q01 a Q14 y Q16 a Q21» en la línea final aunque Q22 entra en el conteo en cero. En el Front, el botón del R-18 en P8 aparece solo cuando el curso tiene PI, y en P4 el texto del R-17 cambia para COORDINADOR solo cuando `puede_editar` es verdadero.

## Pruebas omitidas

Las 18 omitidas de la corrida completa son 9 escenarios de US-20 pendientes de Resend, 5 que se comprueban en Neon, 1 que nunca corre en la Mac y 3 que solo corren con `ABET_FRONT_RAIZ`. El total no cambia (3425 más 15 antes, 3422 más 18 ahora, 3440 en ambos casos), así que son 3 pruebas que pasaron de aprobadas a omitidas, y las únicas que dependen de una variable de entorno de la corrida son esas 3. Con la variable, la comparación con el Front mostró `specs/008-ciclo-quimica-industrial/cumplimiento.md` atrasado en BR-ACCESO-11 y BR-CARGA-13, que se regeneró en el mismo cambio.

## Lo que no se verificó

- El despliegue en Production y el humo manual con la cuenta real de la dirección (`e2e/humo_r18.spec.ts`, T087), que esperan la fusión y publicación de la spec 016.
- La carga en la rama principal de Neon del PI 4.3 de 450002 en el plan de medición, pendiente hasta que la spec 016 esté en Production.
- La operación «Importar» en Blackboard Ultra de los paquetes de rúbricas divididos sin `.bb-package-sig`.
