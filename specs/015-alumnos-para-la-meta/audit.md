# Auditoría de cierre de la spec 015: alumnos para la meta

Este archivo cruza cada escenario de la spec 015 con la prueba que lo comprueba y su resultado. La construcción está en `feat/015-alumnos-para-la-meta` del Back (commits locales 2539a31 y 7fad3fd sobre `develop` 24e1abb) y del Front (commits locales dfef6d2, 4262fd6 y 61d7cb7 sobre `develop` 00eec7d), sin push. `develop` sigue congelada hasta el 12-12-2026 (J-56 y J-81).

## Corridas del 2026-12-06

| Comando, en el worktree de cada repo | Resultado |
| --- | --- |
| Back, `ABET_FRONT_RAIZ=<wt/front-015> uv run --frozen --no-build python -m pytest -q -p no:cacheprovider` | 3026 aprobadas y 15 omitidas en 8 min 20 s (2956 y 15 de partida en `develop`, 70 nuevas) |
| Back, `bash db/pruebas/correr_pruebas.sh` | «RESULTADO: todo pasó», salida 0, en su clúster desechable |
| Back, `bash scripts/preflight.sh` | Sin fallas |
| Back, `python scripts/matriz_cumplimiento.py --front <wt/front-015> --comprobar` | 32 historias, 237 escenarios, 93 reglas, 10 pendientes con su razón y 0 huecos |
| Back, `pytest tests/aceptacion/pasos/test_lectura_gherkin_es.py -q` | 224 aprobadas, con los 41 escenarios y 61 casos de la spec 015 |
| Back, el R-17 de la 412 y de la 410 de 450002, generado con `develop` y con la rama en un clúster desechable y comparado celda por celda | 516 celdas en 4 hojas, iguales salvo B15 y B16 de «Constancia», que son el inicio y el fin de cada corrida |
| Front, `npm run build` | Sale 0 |
| Front, `npx vitest run` | 33 archivos, 506 aprobadas y 1 `todo` (29 archivos y 441 de partida en `develop`) |
| Front, `npx playwright test` | 31 aprobadas (29 de partida y las 2 de la spec 015), 4 fallas de las pruebas de humo por «falta ABET_CLAVES_ARCHIVO» y 16 sin correr, como antes del cambio |
| Front, `bash scripts/preflight.sh` | Sin fallas |
| Front, capturas de P4 y P6 a 1100 y 375 px con la API simulada (701), antes y después | 8 capturas fuera del repositorio, en `notas_spec015/capturas/` de la carpeta del proyecto |

Las pruebas nuevas fallan antes del cambio. En el Back, las de la función fallaron con `AttributeError` y las de las rutas con `KeyError`; la comparación con PostgreSQL falla si la función usa `float` (16 calificados con 81,3), y quitar el `DISTINCT` del conteo hace fallar una prueba. En el Front fallaron 30 pruebas de `tests/spec015` y `meta.test.ts` antes del código, y las dos de Playwright, que pasaron a la primera, se probaron con mutaciones (sin el borde de 8 px con colores forzados, con 24 columnas, sin `CanvasText`, con la barra corrida, sin su alto y con `bg-linea`). La corrección de la marca de la meta hizo fallar 4 pruebas de Vitest antes del componente nuevo.

## Escenario, prueba y resultado

En el Back, `A` es `tests/aceptacion/pasos/test_alumnos_para_la_meta_feature.py` y `B` es `tests/aceptacion/pasos/test_alumnos_que_no_cuentan_feature.py`, que enlazan cada escenario con `@scenario`. En el Front, `R` es `tests/spec015/respuesta_de_la_meta.test.tsx`, `N` es `tests/spec015/alumnos_que_no_cuentan.test.tsx`, `L` es `tests/spec015/meta_en_mis_logros.test.tsx` y `P` es `e2e/meta_de_la_seccion.spec.ts`. Cada prueba del Front lleva el título exacto de su escenario, y un esquema lleva sus ejemplos con `it.each`.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-124 | La 412 de 450002 trae cuántos alumnos pide la meta, cuántos faltan y por cuántos la pasa (5.1, 5.2 y 5.3) | A | Pasa en los 3 ejemplos |
| US-124 | Las rutas 12 y 13 dan las mismas tres cifras de la meta | A | Pasa |
| US-124 | Con otro nivel esperado y otra meta la cifra sale del conjunto de reglas | A | Pasa |
| US-124 | El número que pide la meta usa el redondeo del R-17 (3, 16, 21, 22, 11 y 10 calificados) | A | Pasa en los 6 ejemplos |
| US-124 | Con una meta de 0 % la meta pide 0 alumnos y nadie le falta | A | Pasa |
| US-124 | La cifra coincide con la meta que decide PostgreSQL en todas las combinaciones | A | Pasa, con 60 × 501 combinaciones y 0 diferencias |
| US-124 | Un indicador sin calificaciones trae las tres cifras nulas y no un fracaso inventado | A | Pasa |
| US-124 | Con la meta sin definir ningún indicador trae cifras de la meta | A | Pasa, con R-PRUEBA-SIN-META |
| US-124 | Las rutas 12 y 13 traen solo su lista cerrada de claves con las tres nuevas | A | Pasa |
| US-126 | La cabecera de la ruta 13 cuenta los alumnos rechazados por la nota y las filas rechazadas por el código (cuatro exports) | B | Pasa en los 4 ejemplos |
| US-126 | El duplicado de un alumno rechazado por la nota cuenta un alumno y una fila | B | Pasa |
| US-126 | La cabecera de la ruta 13 trae solo su lista cerrada de claves con las dos nuevas | B | Pasa |
| US-126 | La carga que reemplaza a la del error ya no trae alumnos rechazados | B | Pasa |
| US-126 | La 701 avisa una sola vez que faltan 12 alumnos rechazados por la nota | N | Pasa |
| US-126 | Con un solo alumno rechazado el aviso va en singular | N | Pasa |
| US-126 | Una fila rechazada por el código se avisa como fila y no como alumno | N | Pasa |
| US-126 | Sin filas rechazadas no hay aviso de rechazos | N | Pasa |
| US-126 | Los alumnos sin evidencia se avisan en la tarjeta de su PI | N | Pasa |
| US-126 | La coordinación lee el aviso sin una orden dirigida al profesor | N | Pasa |
| US-125 | «Cómo va su sección» va antes de los rechazos y abre con una tarjeta por PI | R | Pasa |
| US-125 | Cada tarjeta de la 412 dice si llegó a la meta y cuántos alumnos le faltaron o le sobraron (5.1, 5.2 y 5.3) | R, `it.each` | Pasa en los 3 ejemplos |
| US-125 | Con un solo alumno la frase va en singular | R | Pasa |
| US-125 | Con otro nivel esperado y otra meta la tarjeta los toma del conjunto de reglas | R | Pasa |
| US-125 | Un PI en ámbar no llegó a la meta y la tabla conserva su semáforo | R | Pasa |
| US-125 | Un PI sin calificaciones no inventa alumnos que faltan | R | Pasa |
| US-125 | Un Back anterior sin las cifras de la meta deja la tabla sin tarjetas rotas | R | Pasa |
| US-125 | Las tarjetas dependen solo de la ruta 13 y reservan su lugar mientras cargan | R | Pasa |
| US-125 | Una carga que no está publicada no muestra tarjetas (RECHAZADA y REEMPLAZADA) | R, `it.each` | Pasa en los 2 ejemplos |
| US-125 | Las tarjetas hablan solo de la sección y van en orden de SO y PI | R | Pasa |
| US-125 | La coordinación ve las mismas tarjetas con el mismo texto | R | Pasa |
| US-125 | A 375 px la respuesta de la meta cabe sin desplazar la página a lo ancho | P | Pasa |
| US-128 | Cada tarjeta de la 412 dibuja un cuadrito por alumno calificado con la meta marcada (5.1, 5.2 y 5.3) | R, `it.each` | Pasa en los 3 ejemplos |
| US-128 | La 701 dibuja 22 cuadritos en tres filas con la meta en el 18 | R | Pasa |
| US-128 | La leyenda dice con texto qué significa cada cuadrito | R | Pasa |
| US-128 | Sin cifras de la meta o con más de 60 calificados no hay dibujo y la frase sigue (61 calificados, sin calificaciones y sin la clave) | R, `it.each` | Pasa en los 3 ejemplos, con dos pruebas adicionales (60 calificados y un conjunto sin meta) |
| US-128 | El dibujo se distingue con colores forzados y sus marcas llegan a 3 a 1 | P | Pasa, con la 6.1 de la 701 y la meta sobre un faltante, un lleno y un lleno al final de la fila |
| US-127 | Cada PI de la 412 lleva su frase de alumnos debajo de su línea vigente (5.1, 5.2 y 5.3) | L, `it.each` | Pasa en los 3 ejemplos |
| US-127 | P4 y P6 escriben la misma frase con las mismas cifras | L | Pasa |
| US-127 | Un Back anterior sin las cifras de la meta deja P6 como antes | L | Pasa |
| US-127 | Lo que no se mide no lleva frase de alumnos (una sección SIN_CARGA y un PI sin calificaciones) | L, `it.each` | Pasa en los 2 ejemplos |
| US-127 | La coordinación ve la frase en P6 sin un orden por resultado | L | Pasa |

Además de los escenarios, `tests/spec015/meta.test.ts` del Front prueba la función pura de la frase, el estado, la cifra, el aviso y los cuadritos con 27 casos, y `tests/test_resultados.py`, `tests/test_api_indicadores.py` y `tests/test_api_resultados.py` del Back prueban la función de la meta, los conteos de BR-MEJORA-15 con cinco casos de la API y las listas cerradas de claves.

## Revisión

| Tarea | Revisor | Resultado |
| --- | --- | --- |
| T027, Back | Opus, esfuerzo alto, sobre 7fad3fd | Sin errores importantes. Dos detalles menores: el nombre de una prueba de BR-MEJORA-15 decía «una fila» con dos filas, y el líder lo corrigió; ninguna prueba de ruta usa una meta con decimal como 66,7, aunque la función recibe el Decimal de la vista y la comparación con PostgreSQL cubre las 501 metas |
| T039, Front, primera pasada | Opus, esfuerzo alto, sobre 4262fd6 | Un hallazgo importante, la marca de la meta no se veía sobre un cuadrito lleno, y dos menores en las pruebas. Los tres se corrigieron en 61d7cb7 |
| T039, Front, segunda pasada | Opus, esfuerzo alto, sobre 61d7cb7 | Sin errores. La barra cae siempre en el hueco, da 16,9 a 1 contra el blanco y se ve con colores forzados |
| T038, Front | El líder, con `craft-floor.md` y `layout.md` de `impeccable` sobre las capturas | El estado es el texto más fuerte, el orden de lectura es estado, cifra, frase y dibujo, y la tarjeta cabe a 375 px. La marca sobre un lleno era el problema que T039 confirmó |

## Desviaciones de la construcción

- **Marca de la meta.** FR-014 pide «el borde derecho grueso de la meta». Un borde de `tinta` sobre el cuadrito da 1,63 a 1 contra el relleno `dato` y desaparecía con colores forzados, así que la marca es una barra de 4 px en `tinta` en el hueco de 10 px a la derecha del cuadrito, 3 px más alta que él. La leyenda conserva el texto de la spec, «Borde grueso, ahí se cumple la meta», y `MASTER.md` y la sección 15 de `frontend.md` registran el cambio.
- **Colores forzados con la 701.** El escenario nombra la 5.2 de la 412, que no está en la API simulada; la prueba usa la 6.1 de la 701, con un faltante y cuatro vacíos, y sustituye la ruta 13 con `page.route` para medir la marca sobre un lleno.
- **Esqueleto.** Se anuncia con `aria-live="polite"` y `aria-busy`, sin `role="status"`, porque P4 ya usa ese rol para sus avisos y dos pruebas de la spec 008 lo cuentan.
- **Antecedentes.** Los `.feature` de la 015 no tienen Antecedentes, así que cada módulo de pytest-bdd arma la base y la API con una fixture propia en el clúster desechable.
- **Singular con un calificado.** La cifra escribe «1 de 1 alumno», que la spec no fija.

## Lo que no se verificó

- El humo de P4 y P6 en la vista previa de `develop` (T045), que espera la fusión, y la fusión (T071), que pide el permiso de Jefferson.
- Las pruebas de humo de Playwright que piden `ABET_CLAVES_ARCHIVO` y las contraseñas de Jefferson fallan como antes del cambio.
- La lectura con un lector de pantalla real; el orden se comprobó con el árbol de accesibilidad de Playwright.
- Ninguna prueba de ruta del Back usa una meta con decimal; la función y la comparación con PostgreSQL sí lo cubren.
