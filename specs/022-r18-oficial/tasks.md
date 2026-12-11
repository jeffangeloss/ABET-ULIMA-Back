# Tasks: R-18 oficial del curso con el análisis de la coordinación

**Input**: spec.md, plan.md y `notas_spec022/decisiones_lider.md` · **Estado al 2026-12-10**: `.feature` y plan escritos en `docs/022-r18-oficial` del Back desde `develop` en `52eb9b5`, con la spec pendiente de aprobación y los puntos abiertos de los redactores resueltos por el líder el 2026-12-10.

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es la migración, los permisos y las consultas de control, que se escriben en el Back y se aplican en Neon solo desde el Windows de la casa (`ssh windows-worker`, con las claves por `en_windows.py` y un respaldo previo con `bd/herramientas/respaldar_neon.sh`), y `[Jefferson]` marca lo que solo él decide. Cada tarea de código escribe primero la prueba de sus escenarios y la ve fallar antes del código. La historia va entre corchetes y la estimación en horas al final.

## Fase 0 · Contexto

- [x] T300 Lectores del R-17, del R-18 propuesto, de la plantilla, del acceso, del Front, de Claudia y de las reservas, `contexto.md` y `diseno.md` en `notas_spec022/` · 2026-12-10
- [x] T301 Candidatas de cuatro ángulos, auditoría con tres lentes y el crítico, `revision-historias.md`, `decisiones_lider.md` con los cambios de diseño 1 a 13 y 12 `.feature` con 228 escenarios y 344 casos · 2026-12-10
- [x] T302 Este plan y estas tareas, con AD-340 a AD-357 y la sección 22 del contrato · 2026-12-10
- [x] T303 [Back] `spec.md` con US-260 a US-287, FR-140 en adelante y SC-100 en adelante, con Why this priority e Independent Test en las P1 [US-260..US-287] · 2026-12-10
- [x] T304 [Back] Revisión del 2026-12-11. Los 12 `.feature` pasan a 231 escenarios con 347 casos (172 de pytest-bdd, 53 de Vitest y 6 de Playwright): tres escenarios nuevos (impresión y vista de las hojas, plan de otra carrera, D13 con varios profesores), dos reescritos (el 422 de siete PI y el 409 de siete PI) y dos títulos renombrados · 2026-12-11
- [ ] T304 [Jefferson] Aprobar la spec con el merge del PR de `docs/022-r18-oficial` hacia `develop` · 0,1 h

## Fase 1 · Contrato

- [x] T310 [Back] Registro de los 12 `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`, con 228 escenarios y 344 casos, 169 en pytest-bdd (3 con `@manual_local`), 53 con `@delegado_a_vitest` y 6 con `@playwright` [US-260..US-287] · 0,5 h Nota del 2026-12-11. Las cifras vigentes son 231 escenarios con 347 casos, 172 en pytest-bdd, 53 con `@delegado_a_vitest` y 6 con `@playwright` (T304). Nota del 2026-12-11 (corrección del PR 129). Con T336 son 238 escenarios con 358 casos y 179 en pytest-bdd. Con T337 son 243 escenarios con 366 casos y 184 en pytest-bdd. · 2026-12-11
- [x] T311 [Back] Reglas BR-R18-16 en adelante en `specs/features/r18/r18.spec.md`, con un cambio fechado en BR-R18-01 a BR-R18-11, BR-R18-13 y BR-R18-15, BR-R18-12 y BR-R18-14 vivas, y sus líneas **Prueba** apuntando a los módulos nuevos. Enmienda de BR-ACCESO-15 y BR-ACCESO-27 en adelante en `specs/features/acceso/acceso.spec.md` por el nombre en D13 (AD-350) [US-260..US-278] · 2,0 h · 2026-12-11
- [ ] T312 [Front] Sección 22 de `docs/03-api/contrato.md` con el texto de plan.md, nota fechada de retiro en la sección 19 (`:1309`) e índice en `docs/specs/api-contracts.md` [US-260..US-267] · 1,0 h
- [x] T313 [Back] Enmiendas fechadas de los `.feature` cerrados de la 016 (`r18_descarga`, `r18_hojas`, `r18_en_p8` y `humo_con_la_cuenta_del_director`), de la 017 (`r18_acciones_con_categorias`, `r18_sintesis_bloque`, `r18_sintesis_conteos` y los escenarios 1 y 2 de `humo_clasificacion`) y de la 020 (`coordinacion.feature`, `:29`, `:36` y `:43`), con la nota en sus `spec.md` y en `specs/README.md` [US-267, US-269..US-278] · 2,0 h · 2026-12-11
- [x] T314 [Back] Conteos de la 016 (`:1173` en la base, `:1224` en `develop`, 42 escenarios y 46 casos) y de la 017 (`:1219` en la base, `:1270` en `develop`, 74 y 86) en `test_lectura_gherkin_es.py`, revisión del de la 020 (`:1397` en la base 52eb9b5, `:1448` con 54 escenarios en `origin/develop`) y nueva corrida de `scripts/matriz_cumplimiento.py` sin reglas sin prueba [US-267] · 1,0 h · 2026-12-11
- [x] T315 [Back] Comprobación de `p12_entrada_y_estados.feature:164-185`, ya enmendado por AD-355 el 2026-12-10, con el bloqueo MAS_DE_44_SECCIONES en un 200, sin la fila de siete PI, y el texto del 409 del Back, más su conteo en T310 [US-280, US-286] · 0,5 h · 2026-12-11
- [x] T316 [Back] Textos marcados como propuesta en los `.feature` en `specs/020-textos-sin-ia/textos.md` antes de su código (FR-183), con los dos 422 de la ruta 22, las franjas, la nota del nivel esperado, los campos nuevos de la Constancia, los avisos de P12 y el de una coordinación que ve el curso sin poder escribirlo, «Solo la coordinación de la asignatura o la de la carrera del curso escribe este análisis.», que el líder fijó el 2026-12-10 [US-267, US-274..US-286] · 1,0 h · 2026-12-11

## Fase 2 · Base

- [x] T320 [Base] Pasos de `analisis_base.feature` en `tests/aceptacion/pasos/test_analisis_base_feature.py`, sobre `tests/cluster_desechable.py` y `tests/base_desechable.py`, que fallan sin V1_19 [US-262, US-268] · 2,0 h · 2026-12-11
- [x] T321 [Base] `db/migration/V1_19__analisis_del_curso.sql` con las cinco tablas de AD-340, sus PK, FK y CHECK, sin columnas `categorias_*`, y el COMMENT ON COLUMN nuevo de `acceso.usuario_autorizado.nombre` (AD-350) [US-262] · 2,5 h · 2026-12-11
- [x] T322 [Base] Permisos de `abet_app` en `db/plataforma/neon/crear_rol_app.sql`, condicionados con `to_regclass` como `:127-139`, con SELECT en las cinco tablas, INSERT y UPDATE por columna en el borrador y solo INSERT en la declaración, y las cadenas esperadas de `:197-240` ampliadas [US-262] · 1,0 h · 2026-12-11
- [x] T323 [Base] Q26 en `db/plataforma/neon/controles_neon.sql`, después de Q25 (`:208`), con los motivos R18_DECLARACION_SIN_FOTO, R18_DECLARACION_DE_UNA_SECCION y R18_TEXTO_CON_CODIGO, el RESULTADO «Q01 a Q14, Q16 a Q24 y Q26 devuelven 0 filas.» o «Q26 espera a V1_19», y el mismo bloque en `db/pruebas/pruebas.sql` con su aviso «ok Q26» junto a la comparación de `:1792-1802` [US-268] · 1,5 h · 2026-12-11
- [ ] T324 [Base] V1_19 en la rama develop de Neon desde el Windows, con `respaldar_neon.sh` antes, Flyway 13.9, `crear_rol_app.sql` sin `APP_DB_CLAVE` enseguida (AD-357) con `has_table_privilege('abet_app', 'abet.r18_declaracion', 'SELECT')` verdadero, y Q26 en 0 filas, y la salida resumida en MEMORIA [US-262, US-268] · 1,0 h

## Fase 3 · Back

- [x] T330 [Back] Pasos de `r18_curso_listo.feature` y de `analisis_vigencia.feature`, que fallan sin el módulo nuevo [US-260, US-261, US-266] · 2,5 h · 2026-12-11
- [x] T331 [Back] `abet_carga/analisis_curso.py` con el estado del curso sobre `r17.disponibilidad()` (`abet_carga/r17.py:277-297`) y `cifras_del_curso()` (`abet_carga/resultados.py:227`), los bloqueos de AD-351, el tipo de AD-344, la foto y la función única de vigencia de AD-341 [US-260, US-261, US-266] · 4,0 h · 2026-12-11
- [x] T332 [Back] `puede_analizar_curso()` en `app/permisos.py` junto a `puede_declarar` (`:213`), con `_alcanza` (`:224`), y sus escenarios de 403 [US-263] · 1,0 h · 2026-12-11
- [x] T333 [Back] Pasos de `analisis_borrador_y_declaracion.feature`, con el orden completo de errores de 22.3 y 22.4 [US-263, US-264, US-265] · 3,0 h · 2026-12-11
- [x] T334 [Back] `app/rutas/analisis_curso.py` con las rutas 29 a 31, registrada en `app/main.py:121`, el guardián antes del cuerpo, `normalizar` (`app/rutas/mejora.py:183`) y el tope de 800, el bloqueo del borrador con REPEATABLE READ, la repetición ante 40001, el mapa de restricciones de AD-353 y las líneas de registro de rechazo, con `periodo` y `asignatura` declarados `str | None = None` como en `app/rutas/resumen_curso.py:188-189`, más `tests/test_rutas_protegidas.py` (`:49-61` y `:102-105`) [US-260, US-263..US-265] · 4,0 h · 2026-12-11
- [x] T335 [Back] Pasos de `r18_descarga_oficial.feature` y cambios de la ruta 22 en `app/rutas/resumen_curso.py` (`:186-219`), con los 409 del análisis, los 422 de 44 secciones y de seis PI, el nombre sin `_PROPUESTA`, la clave `analisis` del registro y la misma función de vigencia [US-267] · 2,5 h · 2026-12-11
- [x] T336 [Back] Correcciones del PR 129 de las rutas 29 a 31. D1 repite `puede_analizar_curso()` dentro de las transacciones de `_guardar` y `_declarar`. D3 mide el renglón de cada PI con `cabe_en_el_renglon()` de `abet_carga/r18.py`, la misma medida del alto del libro, y responde 422 si no cabe (fila R22-046 de `specs/020-textos-sin-ia/textos.md`). D7 filtra el plan de la ruta 30 por la carrera de las cargas. D6, D8 y D9 son pruebas nuevas que fallan con su mutante. Siete escenarios nuevos en `analisis_borrador_y_declaracion.feature` y `analisis_vigencia.feature` [US-263, US-264, US-265, US-266] · 3,0 h · 2026-12-11
- [x] T337 [Back] Correcciones del PR 129 del libro de la ruta 22. D2 ajusta «Constancia» a una página A4 de ancho. D4 parte en filas seguidas de 27 líneas o menos el texto largo de «Resumen por categorías» con `_partes_del_texto()`. D10 da a G el formato «0.0%» con una meta con decimales. D5 es una prueba nueva de H con calificados y SIN_EVIDENCIA a la vez. D11 lee los escenarios de D14 y de la hora de la Constancia con la API en UTC. D12 vigila las tres lecturas de la ruta 22 en una transacción y compara el contenido de las tablas. Cinco escenarios nuevos en `r18_hojas_oficiales.feature`, `r18_marcas_y_constancia.feature` y `r18_resumen_por_categorias.feature` [US-270, US-272, US-275, US-276] · 2,5 h · 2026-12-11

## Fase 4 · Libro

- [x] T340 [Back] `plantillas/R018_oficial.xlsx` vaciada con un guion que no se versiona, `tests/test_plantilla_r18.py` y los pasos de `r18_plantilla.feature`, con PLANTILLA_R18 en `scripts/preflight.sh` (`:71`, `:250-256` y `:317-321`), la excepción en `.gitignore` (`:7` y `:21`), la prueba de `scripts/probar_preflight.sh` y las secciones del R-18 en `plantillas/README.md`. El vaciado quita los formatos condicionales de F7:F8 de `III_y_IV` (AD-346) y la prueba comprueba que no queda ninguno [US-269] · 3,0 h · 2026-12-11
- [x] T341 [Back] Pasos de `r18_hojas_oficiales.feature` y hojas I_y_II y III_y_IV en `abet_carga/r18.py`, con el mapa de celdas de plan.md, la inserción de filas y bloques para 1 a 6 PI, el alto de AD-348 en los cuadros A y B y en la sección I y la comparación de I con E24 del R-17 de cada carga [US-270, US-271, US-272] · 6,0 h · 2026-12-11
- [x] T342 [Back] Pasos de `r18_marcas_y_constancia.feature`, con la franja, el título, el nombre PROVISIONAL, la cabecera de AD-350 y la hoja Constancia [US-274, US-276, US-277, US-278] · 3,0 h · 2026-12-11
- [x] T343 [Back] Pasos de `r18_resumen_por_categorias.feature` y la hoja «Resumen por categorías», que conserva `_tabla_de_conteo` (`abet_carga/r18.py:446`) y la nota NOTA_CONTEO [US-275] · 2,0 h · 2026-12-11
- [x] T344 [Back] `plantillas/R018_forma.xml` y su reinyección en el zip con una prueba que busca el `xdr:sp`, con la errata «Fecha: 10/062025» literal [US-273] · 1,5 h · 2026-12-11
- [ ] T345 [Back] Abrir en Microsoft Excel de la Mac un libro de 1 PI, uno de 6 PI y uno PROVISIONAL generados con datos inventados, comprobar que no pide reparación y anotar el resultado en MEMORIA. Si repara, la forma pasa a texto en F2:J6 con borde y se reescribe el escenario de `r18_plantilla.feature:193` [US-273] · 0,5 h
- [x] T346 [Back] Retiro del R-18 propuesto, con el código viejo de `abet_carga/r18.py` y los textos de `app/rutas/resumen_curso.py:84-85`, el reemplazo de `test_r18_feature.py` y `test_sintesis_por_pi_feature.py`, `DETAIL_409` de `test_coordinacion_feature.py` (`:27`), `tests/test_cifras_del_curso.py` y `tests/test_barrido_017.py` [US-267, US-270..US-275] · 2,0 h · 2026-12-11
- [x] T347 [Back] `FRASES_DEL_PROPUESTO` en `tests/test_frases_retiradas.py`, igual a la tabla de plan.md, que se prueba a sí misma con un texto que trae una frase, sin tocar la tupla de la 020 (`:31-43`) ni su comparación (`:184-188`) [US-267] · 1,0 h · 2026-12-11

## Fase 5 · Front

- [ ] T350 [Front] Skills `ui-con-nombre` y `ui-ux-pro-max` antes de P12, con la sección de P12 en `design-system/abet-ulima/MASTER.md`, cada pieza por su nombre y sin la palabra «propuesta» de `:96`, `:98` y `:205` [US-279..US-286] · 1,5 h
- [ ] T351 [Front] Extracción de `Campo`, `Insignia` y el guardado con versión a `src/componentes/analisis/`, sobre `AnalisisPorIndicador.tsx` ya fusionado de la 021, con las pruebas de P4 sin cambios en verde [US-283] · 2,5 h
- [ ] T352 [Front] `src/servicios/r18.ts` con las rutas 29 a 31 y `descargarR18DelCurso` sin `_PROPUESTA` por omisión (`src/servicios/api.ts:576`), más las rutas 29 a 31 en `e2e/api_simulada.ts` [US-279..US-286] · 1,5 h
- [ ] T353 [Front] Pruebas de `p12_entrada_y_estados.feature` en `tests/spec022/` y P12 en `src/pantallas/AnalisisDelCurso.tsx`, con el fragmento `#/r18?asignatura=` en `src/App.tsx`, el botón «Ver el R-18 del curso» en `ResumenCurso.tsx` (`:82` y `:100`), el retiro de `BotonDelR18.tsx`, los estados por sección y la descarga [US-279, US-280, US-281, US-286] · 5,0 h
- [ ] T354 [Front] Pruebas de `p12_ayuda_y_analisis.feature` y el análisis por PI con las pestañas de la 021, la ayuda con lo declarado por cada sección y sus categorías, el borrador que se guarda solo, la declaración, el aviso de desactualizada y lo pendiente guardado antes de cambiar de periodo [US-282..US-285] · 5,0 h
- [ ] T355 [Front] Ajuste de `tests/spec016/`, `tests/spec020/export_y_botones.test.tsx`, `tests/tablero/resumen_del_curso.test.tsx`, `e2e/humo.spec.ts:277` y `e2e/r18_en_p8_y_p2.spec.ts` al botón nuevo y al libro oficial [US-279, US-286] · 1,5 h
- [ ] T356 [Front] Humo con Playwright de `humo_r18_oficial.feature` y del escenario `@playwright` de P12, en `e2e/humo_r18.spec.ts` contra la API local (`scripts/api_local.sh` del Back) y una base desechable, con el libro leído por `celdasDelLibro` (`e2e/comun.ts:121`) a 375, 1100 y 1920 px [US-279, US-287] · 3,0 h

## Fase 6 · Cierre

- [ ] T360 [Back] `audit.md` que cruza historia, escenario, prueba y resultado de los 228 escenarios, con los comandos y su salida resumida [US-260..US-287] · 2,0 h Nota del 2026-12-11. Los escenarios son 231 (T304), 238 con T336 y 243 con T337.
- [ ] T361 [Back] Verification fechada en `specs/features/r18/r18.spec.md` y `specs/features/acceso/acceso.spec.md` [US-260..US-278] · 0,5 h
- [ ] T362 [Back] Revisión del Back y del Front por otro proveedor, con su informe copiado a `notas_spec022/revisiones/` y cada hallazgo resuelto o refutado con archivo y línea [US-260..US-287] · 2,0 h
- [ ] T363 [Back] MEMORIA.md y CHANGELOG.md de los dos repositorios, con fechas con guiones [US-260..US-287] · 0,5 h

## Fase 7 · Despliegue

- [ ] T370 [Base] Respaldo de la principal con `respaldar_neon.sh` y V1_19 en la principal desde el Windows, con `crear_rol_app.sql` sin `APP_DB_CLAVE` enseguida y `has_table_privilege('abet_app', 'abet.r18_declaracion', 'SELECT')` verdadero antes de publicar el Back (AD-357), con Q26 en 0 filas y Q01 a Q25 sin cambios [US-262, US-268] · 1,0 h
- [ ] T371 [Back] Versión siguiente a la 0.11.0, en principio la 0.12.0, en `VERSION`, `abet_carga/__init__.py`, `pyproject.toml` y `uv.lock`, PR de `develop` a `main`, tag solo tras el merge verificado y Production [US-260..US-278] · 1,0 h
- [ ] T372 [Front] Misma versión en el Front, PR a `main` y Production el mismo día, con el cupo de Vercel comprobado antes [US-279..US-287] · 0,5 h
- [ ] T373 [Front] Humo en Production de solo lectura, con la ruta 29 de un curso sin escribir nada y la ruta 22 que responde 409 o 200 según el curso [US-287] · 0,5 h

## Estimación

80,1 horas en 42 tareas pendientes, de 46 en total, sin contar T300 a T303, que están hechas. El Back suma 49,0 horas, la base 9,0, el Front 22,0 y la tarea de Jefferson 0,1.

