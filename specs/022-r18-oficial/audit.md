# Auditoría de las historias de la spec 022, R-18 oficial por curso, con el análisis de la coordinación

Este archivo cruza cada escenario de la spec 022 (US-260 a US-287), incluida la enmienda del 2026-12-11 de J-173 sobre las categorías del análisis del curso, con su prueba y su resultado. Los doce archivos `.feature` contienen 270 escenarios, la misma cifra que T360 en `tasks.md`. Los 56 esquemas suman 198 filas de ejemplos y los 214 escenarios simples completan 412 casos. El código del Back está en `feat/022-categorias-del-curso` (PR #137), sobre el PR #129 ya integrado en `develop`, y el del Front está en `develop` desde el merge del PR #122 (`bac711d`), con la versión 0.13.0 del PR #124 (`1bf4e5c`) y los títulos de escenario del PR #126 (`ca6bb9e`).

> **Nota del 2026-12-14 (enmienda J-170, J-172 y J-174).** Esta matriz conserva los títulos y resultados de las corridas del 2026-12-11 como registro histórico. Los escenarios vigentes están en `aceptacion/`.

## Corridas del 2026-12-11

| Comando | Resultado |
| --- | --- |
| Check `pruebas` de la CI del PR #137 sobre `a831ed5` | pasa en 20 min 4 s, con «Revisión previa sin fallas (pr)» y «RESULTADO: todo pasó» en las pruebas de la base. Pytest da 4769 aprobadas y 21 omitidas. La matriz de cumplimiento da 32 historias, 237 escenarios, 165 reglas, 10 pendientes con su razón y 0 huecos. |
| Pytest de aceptación de la 022 en local (agente implementador, `60c52f1`), resto de la suite y mutantes | 2309 aprobadas, 17 omitidas y 0 fallas en aceptación. El resto de la suite da 2457 aprobadas y 2 omitidas. Caen 10 mutantes. |
| `ABET_FRONT_RAIZ=../front-022 uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_lectura_gherkin_es.py` | 553 aprobadas. |
| T345, pytest de `test_r18_hojas_oficiales_feature.py`, `test_r18_marcas_y_constancia_feature.py` y `test_r18_resumen_por_categorias_feature.py`, con un plugin que guarda cada libro descargado | 95 aprobadas y 74 libros. En Microsoft Excel de la Mac abren sin pedir reparación cinco libros, el de 1 PI, el de 6 PI, el de 6 PI con 800 caracteres, el PROVISIONAL y el de filas «Curso». En este último, «Resumen por categorías» trae las dos filas «Curso» después de las secciones y el conteo las excluye. Los libros quedan en `notas_spec022/t345/final/`, fuera de git. |
| `npx tsc --noEmit`, `npx vitest run` y check `pruebas` del PR #122 del Front | TypeScript sin errores, Vitest con 108 archivos, 1444 aprobadas y 1 pendiente, y el check `pruebas` en verde. |
| `npx tsc --noEmit`, `npx vitest run` y check `pruebas` del PR #126 del Front, con tres mutantes de `src/componentes/AnalisisDelCursoPorIndicador.tsx` | TypeScript sin errores, Vitest con 108 archivos, 1449 aprobadas y 1 pendiente, y el check `pruebas` en verde. Caen los tres mutantes, el que quita el orden del catálogo al marcar una casilla (falla 1 prueba), el que ignora las listas del borrador (falla 1) y el que deja de exigir las categorías en el estado del PI (fallan 3). |
| `e2e/humo_r18.spec.ts` contra `scripts/api_local.sh --humo-022 --sin-https` del Back `a831ed5`, con base nueva | 6 pasan y 2 se omiten, las del Director que piden la clave real. El libro de 999001 trae «Causa · Alumnos» y «Acción · Metodología» en las filas «Curso». El de 999002 trae cero filas «Curso». |
| Revisiones de Copilot de P12 y del PR #137 | P12 queda sin hallazgos. En el PR #137 se refuta el hallazgo bajo sobre el 409 de la ruta 30, cuya prueba carece de una aserción de las listas. El 409 y la ruta 29 usan `_borrador()` de `app/rutas/analisis_curso.py:180`, que cubre el escenario de la ruta 29 con categorías. |

## Escenario, prueba y resultado

Los 205 escenarios automáticos del Back quedan enlazados con `@scenario` en los módulos de pytest-bdd. Tres escenarios llevan `@manual_local`. El título de cada escenario con `@delegado_a_vitest` o `@playwright` se coteja de forma literal con el de un `it` o `test` del Front.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-262 | `analisis_base.feature` · V1_19 crea las cinco tablas sin tocar las de V1_15 ni guardar categorías | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · La base rechaza un registro del análisis del curso que la ruta nunca escribiría | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · La declaración exige el tipo coherente con la foto del semáforo | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · La base rechaza un PI ajeno al plan del curso y una fila sin su cabecera | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · La declaración de un curso de tres secciones guarda la foto de sus tres R-17 | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · La base rechaza una foto incoherente con el curso, la carga o el R-17 de la sección | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · V1_19 actualiza el comentario del nombre de la cuenta para decir que sale en D13 del R-18 oficial | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · El rol de la aplicación escribe el análisis del curso sin DELETE | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · El rol de la aplicación no borra ni corrige lo que ya declaró | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · crear_rol_app.sql se detiene si sobra un permiso de las tablas nuevas | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · crear_rol_app.sql sigue sirviendo en una base anterior a V1_19 | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · Q26 da 0 filas con un análisis del curso correcto | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · Q26 avisa de un dato que la aplicación nunca deja y devuelve solo identificadores | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · controles_neon.sql trae Q26 igual a la de pruebas.sql y la suma de ceros la incluye | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · controles_neon.sql sigue sirviendo en una base sin V1_19 | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · V1_19_1 suma las listas de categorías al borrador y a la declaración del curso sin cambiar las filas anteriores | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · La base rechaza una lista de categorías que no es canónica en el borrador y en la declaración del curso | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · La declaración del curso trae las dos listas llenas o las dos vacías | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-262 | `analisis_base.feature` · El borrador del curso admite una sola lista llena | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · crear_rol_app.sql se detiene si sobra un permiso de las listas del curso | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-268 | `analisis_base.feature` · crear_rol_app.sql sigue sirviendo en una base con V1_19 y sin V1_19_1 | `tests/aceptacion/pasos/test_analisis_base_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · La coordinación guarda el primer borrador con la versión 0 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · El guardado siguiente sube la versión y vacía el PI que ya no viaja | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Otra cuenta de la coordinación del curso lee el mismo borrador | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Un guardado con una versión vieja responde 409 con el borrador vigente | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Dos guardados simultáneos con la misma versión terminan en un 200 y un 409 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Un código de estudiante o un correo en el texto se rechaza con 422 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · El tope de 800 caracteres vale por campo y se mide después de normalizar | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · El texto se guarda en NFC y con saltos de línea \n | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · El tipo del cuerpo tiene que ser el que fija la meta del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Un indicador ajeno al plan o sin calificados no entra al borrador | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Un indicador que solo mide otra carrera no pertenece a este curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Un cuerpo con claves que la ruta no admite o un PI repetido responde 422 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Con un R-17 pendiente, reglas distintas o cargas de varias carreras la coordinación no guarda borrador | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Un pedido sin periodo o con una consulta mal formada no escribe en ningún periodo | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Una restricción de la base que la ruta deja pasar sale como 422 y no como 500 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · La coordinación declara el análisis completo del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Declarar guarda la foto de las tres secciones y de sus R-17 vigentes | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Un indicador sin causa o sin acción no se declara | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Una versión distinta de la del borrador responde 409 con el borrador vigente | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Una versión vieja manda sobre un campo en blanco del borrador | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Un guardado que confirma mientras la declaración espera deja un 409 y no un 500 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Una declaración nueva reemplaza a la anterior y no la borra | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · La ruta 31 responde 409 mientras el curso no esté listo | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Con seis PI y 800 caracteres por campo la declaración cabe en el R-18 oficial | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Un análisis que no cabe en su renglón del R-18 no se declara | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Un análisis de 27 líneas con el rótulo cabe en su renglón y el libro lo muestra entero | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Un PI sin calificados en el curso no lleva fila en la declaración | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · La respuesta no trae el nombre ni el correo de quien declaró | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Una declaración que la API deja pasar y el CHECK rechaza sale como 422 con un registro sin datos | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-265 | `analisis_borrador_y_declaracion.feature` · La coordinación con el curso en su alcance guarda el borrador y declara | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-265 | `analisis_borrador_y_declaracion.feature` · El profesor recibe 403 aunque su cuerpo no sea JSON | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-265 | `analisis_borrador_y_declaracion.feature` · Una coordinación sin el curso en su alcance recibe 403 antes de leer el cuerpo | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-265 | `analisis_borrador_y_declaracion.feature` · La coordinación que pierde el curso mientras la ruta lee el cuerpo recibe 403 y no escribe nada | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-265 | `analisis_borrador_y_declaracion.feature` · La coordinación de otra carrera que alcanza el curso por su plan de estudios no lo firma | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-265 | `analisis_borrador_y_declaracion.feature` · La coordinación de otra carrera ve el curso en la ruta 29 y no lo edita | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-265 | `analisis_borrador_y_declaracion.feature` · Sin sesión las rutas del análisis del curso responden 401 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · La coordinación guarda las categorías de la causa y de la acción y la ruta 29 las devuelve | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Las categorías se guardan en el orden del catálogo aunque lleguen desordenadas | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · El borrador del curso admite una sola lista llena y un PI sin categorías | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · El guardado siguiente vacía las categorías del PI que ya no viaja y las de un PI sin la clave | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Una lista inválida se rechaza con 422, sin repetir el valor y sin cambiar nada en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · La validación de las categorías va antes del 409 de un R-17 pendiente | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-263 | `analisis_borrador_y_declaracion.feature` · Una categoría que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Con la exigencia encendida, declarar con un PI sin clasificar responde 422 en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Con la exigencia encendida, la declaración guarda las categorías de cada PI, también en una buena práctica en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Con la exigencia apagada, declarar sin categorías se admite y deja las listas vacías en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Con la exigencia apagada, un PI con una sola lista llena responde el mismo 422 en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · El 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · Una declaración a medias que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 en el análisis del curso | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · La ruta 29 trae las categorías del borrador y de la declaración, y reclasificar el borrador no desactualiza la declaración | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-264 | `analisis_borrador_y_declaracion.feature` · En un curso de una sección la ruta 29 trae las categorías que el profesor declaró en su R-17 | `tests/aceptacion/pasos/test_analisis_borrador_y_declaracion_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Sin cambios en las secciones ni en las cifras el análisis sigue vigente | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Un reemplazo de carga con su R-17 declarado deja el análisis desactualizado | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Una declaración nueva del R-17 de una sección deja el análisis desactualizado | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Guardar un borrador del R-17 sin declararlo no cambia la vigencia | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Una declaración nueva del curso vuelve a dejar el análisis vigente | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Una meta aprobada con las cargas intactas deja el análisis desactualizado | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Una meta corregida que no cambia ningún tipo también deja el análisis desactualizado | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Un logro de la foto que ya no es el del curso deja el análisis desactualizado, aunque la meta y el semáforo sigan iguales | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Una declaración a la que le falta la fila de un PI con calificados queda desactualizada | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Una sección que aparece después de declarar deja el análisis desactualizado | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Un R-17 pendiente manda sobre el análisis desactualizado | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · La foto de la declaración nueva es la de los R-17 vigentes al declarar y no los del último borrador | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Una declaración del R-17 que llega mientras se declara el curso nunca deja un análisis vigente con una foto vieja | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-266 | `analisis_vigencia.feature` · Un curso de una sección no tiene análisis del curso que pueda quedar desactualizado | `tests/aceptacion/pasos/test_analisis_vigencia_feature.py` (pytest-bdd) | pasa |
| US-287 | `humo_r18_oficial.feature` · De los R-17 pendientes al análisis del curso declarado | Front `e2e/humo_r18.spec.ts` (Playwright) | pasa |
| US-287 | `humo_r18_oficial.feature` · El R-18 oficial de dos secciones trae las cifras y el análisis declarados | Front `e2e/humo_r18.spec.ts` (Playwright) | pasa |
| US-287 | `humo_r18_oficial.feature` · El curso de una sección descarga el R-18 con lo que declaró la profesora y sin análisis de la coordinación | Front `e2e/humo_r18.spec.ts` (Playwright) | pasa |
| US-287 | `humo_r18_oficial.feature` · P12 no desplaza la página a lo ancho ni mueve la cabecera en 375, 1100 y 1920 px | Front `e2e/humo_r18.spec.ts` (Playwright) | pasa |
| US-287 | `humo_r18_oficial.feature` · El humo no corre contra una dirección que no es localhost y no declara nada | Front `e2e/humo_r18.spec.ts` (Playwright) | pasa |
| US-282 | `p12_ayuda_y_analisis.feature` · Cada sección aparece con su logro, su tipo, sus textos y sus categorías en el PI 5.1 | Front `tests/spec022/ayuda_por_seccion.test.tsx` (Vitest) | pasa |
| US-282 | `p12_ayuda_y_analisis.feature` · Los conteos separan causas y acciones, y buenas prácticas y oportunidades de mejora | Front `tests/spec022/ayuda_por_seccion.test.tsx` (Vitest) | pasa |
| US-282 | `p12_ayuda_y_analisis.feature` · Una sección sin calificados en el PI no aparece en su ayuda ni suma en sus conteos | Front `tests/spec022/ayuda_por_seccion.test.tsx` (Vitest) | pasa |
| US-282 | `p12_ayuda_y_analisis.feature` · Una declaración sin categorías se lee con «Sin clasificar» y cuenta aparte | Front `tests/spec022/ayuda_por_seccion.test.tsx` (Vitest) | pasa |
| US-282 | `p12_ayuda_y_analisis.feature` · Sin el catálogo de categorías la ayuda muestra los textos sin insignias ni conteos | Front `tests/spec022/ayuda_por_seccion.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Con todos los R-17 listos aparece el formulario del PI 5.1 con sus casillas de categoría | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · El tipo y los rótulos de cada PI salen del logro del curso contra su meta | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Un PI sin calificados en el curso no lleva bloque | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · El borrador se guarda solo tras la pausa y la pantalla lo dice | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Al salir del campo el borrador se guarda sin esperar la pausa | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · La región de guardado existe desde el primer dibujo y está vacía | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Otra cuenta de la coordinación ve el mismo borrador y puede seguir escribiendo | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Dos pestañas escriben a la vez y la persona elige qué texto queda | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Un código de estudiante se rechaza y el texto sigue en pantalla | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Un texto que pasa el tope se marca sin depender del color y no se envía | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Si la ruta 30 no responde el texto sigue en pantalla | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Cambiar el periodo guarda antes el texto pendiente en el periodo y el curso de origen | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Una cuenta sin permiso de escritura ve el curso sin campos ni botones de escritura | Front `tests/spec022/formulario_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · Marcar categorías en la causa y en la acción las manda en el PUT, en el orden del catálogo | Front `tests/spec022/categorias_del_curso.test.tsx` (Vitest) | pasa |
| US-283 | `p12_ayuda_y_analisis.feature` · El formulario muestra marcadas las categorías que trae la ruta 29 en el borrador | Front `tests/spec022/categorias_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · La pestaña de un PI queda «Pendiente» mientras falte una categoría y el botón de declarar sigue deshabilitado | Front `tests/spec022/categorias_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · Sin causa o sin acción el botón de declarar no se habilita | Front `tests/spec022/declaracion_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · Declarar guarda lo pendiente, envía la versión y muestra la hora sin nombres | Front `tests/spec022/declaracion_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · Corregir un texto después de declarar avisa que el R-18 sale con la declaración anterior | Front `tests/spec022/declaracion_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · Una declaración nueva reemplaza en pantalla la hora de la anterior | Front `tests/spec022/declaracion_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · Un 422 por texto incompleto se muestra tal cual y no marca la declaración | Front `tests/spec022/declaracion_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · Un 409 por versión al declarar ofrece las dos opciones y no declara | Front `tests/spec022/declaracion_del_curso.test.tsx` (Vitest) | pasa |
| US-284 | `p12_ayuda_y_analisis.feature` · Si la ruta 31 no responde la pantalla lo dice y no declara | Front `tests/spec022/declaracion_del_curso.test.tsx` (Vitest) | pasa |
| US-285 | `p12_ayuda_y_analisis.feature` · Un análisis desactualizado se avisa, conserva los textos y quita la descarga | Front `tests/spec022/vigencia_del_analisis.test.tsx` (Vitest) | pasa |
| US-285 | `p12_ayuda_y_analisis.feature` · Declarar de nuevo quita el aviso y vuelve a ofrecer la descarga | Front `tests/spec022/vigencia_del_analisis.test.tsx` (Vitest) | pasa |
| US-285 | `p12_ayuda_y_analisis.feature` · Un R-17 que deja de estar listo vuelve a P12 al estado de pendientes | Front `tests/spec022/vigencia_del_analisis.test.tsx` (Vitest) | pasa |
| US-285 | `p12_ayuda_y_analisis.feature` · Con el análisis al día o sin declarar P12 no muestra el aviso | Front `tests/spec022/vigencia_del_analisis.test.tsx` (Vitest) | pasa |
| US-279 | `p12_entrada_y_estados.feature` · P8 con un curso y un periodo ofrece la entrada a P12 y no la descarga propuesta | Front `tests/spec022/entrada_p8.test.tsx` (Vitest) | pasa |
| US-279 | `p12_entrada_y_estados.feature` · La entrada no aparece cuando lo que está a la vista no es un solo curso en un solo periodo | Front `tests/spec022/entrada_p8.test.tsx` (Vitest) | pasa |
| US-279 | `p12_entrada_y_estados.feature` · El botón abre P12 con el periodo de la cabecera y la clave del curso | Front `tests/spec022/entrada_p8.test.tsx` (Vitest) | pasa |
| US-279 | `p12_entrada_y_estados.feature` · Un profesor que escribe la dirección de P12 llega a su pantalla de llegada | Front `tests/spec022/entrada_p8.test.tsx` (Vitest) | pasa |
| US-279 | `p12_entrada_y_estados.feature` · La entrada de P8 se alcanza con el teclado y no desplaza la página en 375, 1100 y 1920 px | Front `e2e/p12_entrada.spec.ts` (Playwright) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Con un R-17 pendiente P12 dice cuántos están listos y cuál falta | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Cada motivo de la sección que falta se escribe con palabras | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Con ninguna sección lista P12 lo dice y nombra cada sección | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Una sección sin profesor asignado bloquea el R-18 y lo dice con el motivo de P7 | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Un curso con reglas distintas entre sus secciones no ofrece formulario ni descarga | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Un curso con más de 44 secciones no ofrece formulario ni descarga y dice el motivo | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Un curso fuera del alcance de la cuenta no muestra cifras ni secciones | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Mientras la ruta 29 no responde P12 espera con su texto y sin datos | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-280 | `p12_entrada_y_estados.feature` · Al cambiar el periodo de la cabecera P12 pide el periodo nuevo y no muestra el anterior | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-281 | `p12_entrada_y_estados.feature` · El R-17 listo deja completo el R-18 y P12 lee lo que declaró el profesor sin nombres | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-281 | `p12_entrada_y_estados.feature` · Una declaración del profesor sin categorías se lee con la insignia «Sin clasificar» | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-281 | `p12_entrada_y_estados.feature` · Sin la declaración del profesor el curso de una sección no está completo | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-281 | `p12_entrada_y_estados.feature` · P12 de un curso de una sección no pide ni envía borrador ni declaración | Front `tests/spec022/estados_del_curso.test.tsx` (Vitest) | pasa |
| US-286 | `p12_entrada_y_estados.feature` · La descarga prepara el libro y lo guarda con el nombre oficial | Front `tests/spec022/descarga.test.tsx` (Vitest) | pasa |
| US-286 | `p12_entrada_y_estados.feature` · Un nombre que no cumple el patrón se reemplaza por el nombre por defecto sin la marca de propuesta | Front `tests/spec022/descarga.test.tsx` (Vitest) | pasa |
| US-286 | `p12_entrada_y_estados.feature` · El nombre con el sufijo provisional del Back se guarda tal cual | Front `tests/spec022/descarga.test.tsx` (Vitest) | pasa |
| US-286 | `p12_entrada_y_estados.feature` · Un error de la ruta 22 se escribe debajo del botón con el detail de la API | Front `tests/spec022/descarga.test.tsx` (Vitest) | pasa |
| US-286 | `p12_entrada_y_estados.feature` · Una respuesta que no es un libro de Excel no se entrega como archivo | Front `tests/spec022/descarga.test.tsx` (Vitest) | pasa |
| US-286 | `p12_entrada_y_estados.feature` · P12 no ofrece la descarga cuando la ruta 22 no respondería 200 | Front `tests/spec022/descarga.test.tsx` (Vitest) | pasa |
| US-286 | `p12_entrada_y_estados.feature` · El error de una descarga no pasa al periodo siguiente | Front `tests/spec022/descarga.test.tsx` (Vitest) | pasa |
| US-260 | `r18_curso_listo.feature` · Un curso con sus tres R-17 completos queda listo | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Una sección sin R-17 completo deja el curso pendiente y dice el motivo | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Una sección sin profesor suma al total y cuenta como faltante | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Ninguna sección completa deja el curso en cero de tres | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Un plan de siete PI deja todas las secciones sin R-17 completo | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · La ruta 29 trae por PI el logro del curso, la meta y el tipo que fija la meta | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Un PI sin calificados en el curso no lleva fila | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Reglas distintas entre las cargas dejan el curso sin cifras del curso | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Cargas de más de una carrera dejan el curso bloqueado | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Un curso con 45 secciones queda bloqueado porque el libro admite 44 por indicador | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Un curso fuera del alcance y uno sin secciones responden 409 con el mismo detail | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · El profesor recibe 403 en la ruta 29 | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Un pedido mal formado responde 422 con el mismo texto de la ruta 22 | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-260 | `r18_curso_listo.feature` · Sin sesión la ruta 29 responde 401 y no lee nada | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-261 | `r18_curso_listo.feature` · El curso de una sección queda completo con su R-17 | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-261 | `r18_curso_listo.feature` · La ruta 29 trae la declaración vigente del R-17 como análisis del curso de una sección | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-261 | `r18_curso_listo.feature` · Sin la declaración del profesor la sección única del curso no está completa | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-261 | `r18_curso_listo.feature` · Una declaración nueva del profesor reemplaza al análisis anterior del curso de una sección | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-261 | `r18_curso_listo.feature` · La coordinación no escribe un análisis del curso en un curso de una sección | `tests/aceptacion/pasos/test_r18_curso_listo_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · La coordinación del curso descarga el R-18 de un curso completo con el análisis vigente | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · La coordinación de la carrera descarga el mismo R-18 con su fila de carrera | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Un curso de una sección se descarga con su R-17 completo y sin declaración del curso | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · La ruta 22 no entrega ningún libro mientras el curso no esté listo | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Con ninguna sección completa el aviso dice cero de las tres | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Un R-17 pendiente manda en la descarga sobre el análisis desactualizado | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Un curso de una sección con la declaración pendiente responde 409 con la cuenta de una sola sección | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · La ruta 22 solo entrega el libro cuando la ruta 29 dice que el curso está listo y vigente | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Un curso ajeno y uno sin secciones reciben el mismo texto sin cifras | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Ningún texto de la ruta 22 habla de carga publicada ni de propuesta | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · El profesor recibe 403 y la ruta no arma ningún libro | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Sin sesión la ruta 22 responde 401 y no entrega ningún libro | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · La descarga es de solo lectura y deja una línea de registro sin textos ni personas | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Un curso de una sección deja en la línea de registro que su análisis es el de la sección (título enmendado el 2026-12-14, J-172) | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-267 | `r18_descarga_oficial.feature` · Un 409 no deja la línea de descarga | `tests/aceptacion/pasos/test_r18_descarga_oficial_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · La cabecera lleva la carrera del curso, el código como texto, la asignatura y el periodo | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Cada sección ocupa una fila del bloque de su PI y el total suma los alumnos del curso | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · El porcentaje de cada sección es el mismo que su R-17 escribe en E24 | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Ninguna celda de las dos hojas es una fórmula y los encabezados de bloque son valores | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Con un nivel esperado distinto de 3, F cuenta los que no llegan y G los que llegan | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Una sección sin calificados deja vacíos el total y el porcentaje, no un cero | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Una sección con calificados y con alumnos SIN_EVIDENCIA suma solo a los calificados en H | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Un PI que ningún alumno califica en todo el curso deja vacío el total de su bloque | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · La sección I trae el PI, su descripción, su instrumento y la descripción del instrumento | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Un PI sin descripción del instrumento deja vacía la celda de la descripción | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Una descripción que empieza por un signo de fórmula sale como texto | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Un curso de 44 secciones llena las filas del bloque sin insertar ninguna | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-270 | `r18_hojas_oficiales.feature` · Un curso de 45 secciones no recibe un libro truncado | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-271 | `r18_hojas_oficiales.feature` · Un curso de seis PI ocupa seis filas en I y en III y seis bloques en II | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-271 | `r18_hojas_oficiales.feature` · Un curso de un PI oculta la segunda fila de cada hoja y el segundo bloque | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-271 | `r18_hojas_oficiales.feature` · Un curso de dos PI conserva la geometría de la plantilla | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-271 | `r18_hojas_oficiales.feature` · Las dos hojas se imprimen a todo el ancho de la página en las hojas que haga falta y abren en la primera celda | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-271 | `r18_hojas_oficiales.feature` · El plan de otra carrera no suma PI sin descripción al libro | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-271 | `r18_hojas_oficiales.feature` · Si el plan que lee el sistema trae siete PI la ruta 22 responde 422 y no entrega un libro truncado | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-271 | `r18_hojas_oficiales.feature` · Un plan de siete PI deja el R-17 de cada sección pendiente y no se entrega el libro | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Con una meta de 70 % el plan de acción felicita y los valores no son fórmulas | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Con una meta de 80 % el PI que no la alcanza trae el texto completo de la plantilla | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Un logro igual a la meta felicita | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Una meta con decimales se muestra con su decimal y no se redondea junto a un logro que la alcanza | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · La instrucción de los cuadros se copia literal aunque la meta sea 70 % | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Los cuadros A y B llevan un renglón por PI, con su tipo y su texto debajo | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Seis PI con 800 caracteres por campo caben en sus renglones sin pasar de 409 puntos | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Un PI sin calificados no recibe renglón en los cuadros ni cifra en el plan de acción | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Un curso de una sección copia en los cuadros lo que declaró el profesor en su R-17 | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · Los cuadros llevan el análisis del curso y no los textos de las secciones | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-272 | `r18_hojas_oficiales.feature` · El tipo del renglón sale del logro del curso y no del tipo que declaró una sección | `tests/aceptacion/pasos/test_r18_hojas_oficiales_feature.py` (pytest-bdd) | pasa |
| US-274 | `r18_marcas_y_constancia.feature` · Un curso con reglas aprobadas da el R-18 sin franja, con nombre y título definitivos | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-274 | `r18_marcas_y_constancia.feature` · Una sección con reglas sin aprobar marca todo el R-18 como provisional | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-274 | `r18_marcas_y_constancia.feature` · Un conjunto aprobado que no define todos los parámetros también es provisional, con su propio texto | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-274 | `r18_marcas_y_constancia.feature` · El nombre del archivo lleva solo el código, el periodo y la marca, sin personas ni la palabra propuesta | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-276 | `r18_marcas_y_constancia.feature` · Un curso de tres secciones nombra cada R-17 que cubre y el análisis del curso | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-276 | `r18_marcas_y_constancia.feature` · Un curso de una sección dice que el análisis es la declaración de su R-17 y no nombra ninguna del R-18 | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-276 | `r18_marcas_y_constancia.feature` · Un PI con nivel esperado distinto de 3 queda anotado en la Constancia | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-276 | `r18_marcas_y_constancia.feature` · Con nivel esperado 3 la Constancia no agrega la nota de los niveles | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-276 | `r18_marcas_y_constancia.feature` · La Constancia se imprime en una página A4 de ancho para que los rótulos y sus valores no se separen | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-276 | `r18_marcas_y_constancia.feature` · La Constancia repite el carácter del R-18 que dicen la franja y el nombre del archivo | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-276 | `r18_marcas_y_constancia.feature` · La Constancia nombra a quien declaró solo como la coordinación del curso | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · En un curso de una sección van los profesores y el día de la declaración vigente del R-17 | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · En un curso de varias secciones D14 es el día de la declaración del curso en hora de Lima y D13 el nombre de la cuenta | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · Una cuenta sin nombre deja D13 vacía y nunca escribe su correo | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · D13 de un curso de una sección une los nombres de sus profesores en orden alfabético | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · D13 de un curso de una sección con varios profesores ajusta el texto y alza la fila | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · Un nombre que empieza por un signo de fórmula sale como texto en D13 | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · Los profesores de las secciones no salen en D13 de un curso de varias secciones | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-277 | `r18_marcas_y_constancia.feature` · Una cuenta de coordinación que dicta la única sección del curso aparece en D13 con su nombre | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-278 | `r18_marcas_y_constancia.feature` · Ninguna parte del libro trae un código de estudiante ni un correo | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-278 | `r18_marcas_y_constancia.feature` · Las propiedades del libro entregado no llevan personas ni rastros del archivo | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-278 | `r18_marcas_y_constancia.feature` · El único nombre de persona del libro está en D13 de I_y_II | `tests/aceptacion/pasos/test_r18_marcas_y_constancia_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · La plantilla trae solo las dos hojas oficiales | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · El zip no trae piezas ajenas ni rastros de personas | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · Las celdas de dato quedan vacías, sin fórmulas y con sus rótulos y combinaciones | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · Una copia alterada de la plantilla hace fallar la prueba y nombra la celda | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · El libro entregado lleva un solo logotipo, anclado como en el adjunto | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · El vaciado se detiene sin escribir si la huella de la copia no coincide | manual, `@manual_local` | omitida en la CI, requiere una copia del adjunto oficial fuera de git |
| US-269 | `r18_plantilla.feature` · Dos vaciados de la misma copia dan los mismos bytes | manual, `@manual_local` | omitida en la CI, requiere una copia del adjunto oficial fuera de git |
| US-269 | `r18_plantilla.feature` · El preflight admite las dos plantillas en su ruta exacta y rechaza cualquier otra planilla | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · La regla 2 del preflight revisa la plantilla del R-18 y falla con un código real o un correo | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-269 | `r18_plantilla.feature` · Git no ignora la plantilla del R-18 pero sí cualquier otra planilla de plantillas | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-273 | `r18_plantilla.feature` · El libro entregado trae la forma de identificación con sus tres renglones tal como la del adjunto | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-273 | `r18_plantilla.feature` · La errata de la fecha del formato se copia literal y no se corrige por cuenta propia | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-273 | `r18_plantilla.feature` · El dibujo no queda vacío, duplicado ni con partes repetidas | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-273 | `r18_plantilla.feature` · La forma sale solo en la hoja I_y_II | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-273 | `r18_plantilla.feature` · Microsoft Excel de la Mac abre el libro sin pedir reparación y muestra la forma junto al logotipo | manual, `@manual_local`, T345 en Excel de la Mac | omitida en la CI y pasa a mano el 2026-12-11, con cinco libros que abren sin pedir reparación y la forma del código visible junto al logotipo |
| US-275 | `r18_resumen_por_categorias.feature` · La hoja va tercera, después de las dos hojas oficiales, y el libro no trae las hojas del R-18 propuesto | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · El conteo separa oportunidades y buenas prácticas, causas y acciones | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un texto con varias categorías cuenta una vez en cada una y una vez en «Textos» | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Las columnas de categorías siguen el orden del catálogo | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Cada texto ocupa una fila con su sección, su tipo, su campo y sus categorías | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un texto de muchas líneas ocupa filas seguidas de 27 líneas o menos y no pierde ninguna | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un párrafo largo no se parte por la mitad y pasa entero a la fila siguiente | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Los textos van ordenados por tipo, campo y sección | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Una declaración anterior a V1_17 cuenta en «Sin clasificar» de su tipo y de sus dos campos | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Cada PI con calificados tiene su bloque, en el orden de SO y PI | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un PI que ninguna sección califica no trae textos declarados | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Entra solo la declaración vigente de cada sección | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un borrador sin declarar no entra en la hoja | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · El análisis del curso no entra en los conteos de las secciones | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · El análisis del curso va en dos filas «Curso» después de las filas de las secciones, con su tipo y sus categorías | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un análisis del curso sin categorías sale como «Sin clasificar» en sus filas «Curso» | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un curso de una sección cuenta lo que declaró esa sección | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un curso de una sección no trae filas «Curso» | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · Un texto que empieza por un signo de fórmula sale como texto | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |
| US-275 | `r18_resumen_por_categorias.feature` · La hoja nombra a cada sección por su número, sin su profesor, sin quien declaró y sin datos de estudiantes | `tests/aceptacion/pasos/test_r18_resumen_por_categorias_feature.py` (pytest-bdd) | pasa |

La memoria del Front registra la corrida local de `e2e/p12_entrada.spec.ts` con la API simulada.

## Enmienda J-185 del 2026-12-11

Los dos escenarios de US-273 que fijaban la errata cambian de título con J-185, así que sus filas de la tabla anterior quedan como historia de la corrida del 2026-12-11 de la mañana y las reemplazan las de esta tabla. US-301 suma tres escenarios, dos de pytest-bdd y uno `@manual_local`. La suite completa del Back en `fix/cabecera-sig`, con `.venv/bin/python -m pytest -q`, da 4834 pasadas, 47 omitidas y 1 falla, la de `tests/test_esqueleto.py::test_la_version_sigue_a_version`, porque el paquete instalado en `.venv` seguía en 0.13.0. Con `uv sync --frozen` esa prueba pasa (6 pasadas en `tests/test_esqueleto.py`).

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-273 | `r18_plantilla.feature` · El libro entregado trae la forma de identificación con sus tres renglones de la versión 3 | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-273 | `r18_plantilla.feature` · La errata de la fecha del formato ya no se copia y la fecha del recuadro es la de la versión 3 | `tests/aceptacion/pasos/test_r18_plantilla_feature.py` (pytest-bdd) | pasa |
| US-301 | `r17_recuadro_sig.feature` · El R-17 de la sección 901 de 999002 trae el recuadro de la versión 3 junto a la cabecera | `tests/aceptacion/pasos/test_r17_recuadro_sig_feature.py` (pytest-bdd) | pasa |
| US-301 | `r17_recuadro_sig.feature` · Cada R-17 del .zip del curso trae el recuadro de la versión 3 | `tests/aceptacion/pasos/test_r17_recuadro_sig_feature.py` (pytest-bdd) | pasa |
| US-301 | `r17_recuadro_sig.feature` · Microsoft Excel de la Mac abre el R-17 sin pedir reparación y muestra el recuadro sin tapar la cabecera | manual, `@manual_local`, T471 en Excel de la Mac | omitida en la CI y pasa a mano el 2026-12-11 a las 15:54, con tres R-17 de 1, 3 y 6 PI y la franja PROVISIONAL que abren sin pedir reparación |

Fuera de los `.feature`, `tests/test_r17.py` comprueba que un fragmento sin `xdr:cNvPr` hace fallar la generación sin dejar el libro y que el R-17 generado trae el logotipo y una sola forma, y `tests/test_plantilla_r18.py` que los dos fragmentos dicen la misma fecha y la misma versión, sus huellas en `plantillas/README.md` y el ancla de H1 a I4. LibreOffice dibuja el recuadro del R-17 arriba a la derecha, hasta el borde derecho de la tabla y sin tapar el título, la franja ni la tabla (`notas_spec022/enmienda_cabecera/r17_cabecera_version3.png`, fuera de git).

## Lo que queda abierto

- T370 se hace el 2026-12-11 a las 12:29 y la versión sale a Production el mismo día, el Back 0.12.0 a las 13:32 y el Front 0.13.0 a las 13:33. El cupo de Vercel, agotado a las 11:50, se libera de a poco y `herramientas_neon/publicar_022.sh` publica el Back antes de fusionar el Front.
- De T373 queda la parte con sesión, la ruta 29 de un curso y la ruta 22 con 409 o 200, que pide la contraseña de una cuenta real. La parte sin claves pasa.

## Escenarios sin prueba hallada

Ninguno. La primera pasada del cotejo encuentra trece escenarios con `@delegado_a_vitest` sin una coincidencia literal. En nueve, la prueba usa `it.each` y su título lleva el sufijo de parametrización «($…)» después del título del escenario. En los otros cuatro faltan el título exacto o un paso, y el PR #126 del Front los agrega en `tests/spec022/categorias_del_curso.test.tsx` y `tests/spec022/formulario_del_curso.test.tsx`. La tabla de arriba enlaza los trece con su archivo.
