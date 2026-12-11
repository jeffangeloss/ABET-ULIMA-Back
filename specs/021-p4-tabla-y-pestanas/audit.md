# Auditoría de las historias de la spec 021, P4 con la tabla sola, qué mide cada PI y una pestaña por PI

Este archivo cruza cada escenario de la spec 021 (US-240 a US-247, 47 escenarios en seis `.feature`) con la prueba que lo comprueba y su resultado. El código del Back está en `feat/021-p4-tabla-y-pestanas` (`a2d23bd` y el commit de este cierre, PR #121) y el del Front en la rama del mismo nombre (`8a47955`, PR #103 del Front). El Front no se fusiona a `develop` ni sale a Production sin la revisión de Jefferson con Claudia en la vista previa (AD-326), y el Back puede salir antes porque el Front trata `descripcion_pi` como opcional (AD-324).

> **Cambio del 2026-12-11, por la tarde (J-182 y AD-327).** AD-327 reemplaza «Con resultados provisionales el bloque de cifras lo dice» por el esquema «El bloque de cifras dice si los resultados son provisionales y por qué», con tres casos, y J-182 enmienda los pasos de cuatro escenarios de `descripcion_del_pi.feature` y de dos de `documentos.feature`, que conservan su título. La spec sigue con 55 escenarios y pasa de 66 a 68 casos. La fila de abajo con el título de entonces se lee con la sección «Enmienda J-182 y AD-327 del 2026-12-11».

> **Cambio del 2026-12-11 (J-181, US-300).** La enmienda J-181 renombra cuatro escenarios de `tabla_sola.feature`, uno de `documentos.feature` y uno de `respuesta_de_la_meta.feature` de la spec 015, y suma `barra_del_logro.feature` con 6 escenarios y un escenario en `documentos.feature`. La spec pasa de 47 a 54 escenarios. Las filas de abajo con el título de entonces se leen con los títulos de la sección «Enmienda J-181 del 2026-12-11», que trae los títulos vigentes con su prueba. Las pruebas del Front están en el PR #103 del Front. La spec sale a Production con el Front 0.12.0 y el Back 0.11.1 sin esperar la revisión en la vista previa que pedía AD-326, así que el primer párrafo de este archivo y el último punto de «Lo que queda abierto» describen la situación del 2026-12-10.

## Corridas del 2026-12-10

| Comando | Resultado |
| --- | --- |
| Check `pruebas` de la CI del PR #121 sobre `a2d23bd`, con la revisión previa, las pruebas de la base y pytest contra la rama del Front (`8fc982d`) | pasa en 16 min 33 s, con «Revisión previa sin fallas (pr)», «RESULTADO: todo pasó» y 4348 aprobadas y 17 omitidas en 867 s |
| `ABET_FRONT_RAIZ=../front-021 uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_descripcion_del_pi_feature.py tests/test_api_indicadores.py`, con el arreglo de la revisión | 35 aprobadas; con `ABET_FRONT_RAIZ=/nada`, el escenario del contrato falla con «ABET_FRONT_RAIZ no tiene /nada/docs/03-api/contrato.md» |
| `uv run --frozen --no-build python scripts/matriz_cumplimiento.py --front ../front-021 --comprobar` | 32 historias, 237 escenarios, 139 reglas, 10 escenarios pendientes con su razón y 0 huecos |
| `ABET_FRONT_RAIZ=../front-021 uv run --frozen --no-build pytest -q -p no:cacheprovider tests/aceptacion/pasos/test_lectura_gherkin_es.py` | 506 aprobadas |
| `npm run build`, en el Front (`8a47955`) | sin errores |
| `npx vitest run`, en el Front (`8a47955`) | 90 archivos, 1173 aprobadas y 1 pendiente, frente a 85 archivos y 1168 aprobadas de la spec 020 |
| `PUERTO_VISUAL=5231 npx playwright test`, en el Front, antes de los arreglos de la integración | 115 aprobadas, 10 omitidas y 14 fallas; 3 de `e2e/r18_en_p8_y_p2.spec.ts`, corregidas después, y 11 de los humos que piden la API local y `ABET_CLAVES_ARCHIVO` |
| `PUERTO_VISUAL=5233 npx playwright test e2e/r18_en_p8_y_p2.spec.ts e2e/ancho_estable.spec.ts e2e/p4_pestanas.spec.ts --project=otros`, en el Front (`8a47955`) | 23 aprobadas |
| SC-093 · `e2e/clasificacion_p4.spec.ts` con la respuesta de seis PI y un panel visible | la región «Análisis por indicador» mide 1216 px a 1100 px, frente al tope de 2236, y 1640 px a 375 px, frente al tope de 2854 |
| SC-094 · capturas de P2 y de P4 a 375, 1100 y 1920 px con la API simulada y datos inventados | nueve capturas de página completa en `notas_spec021/capturas/`, fuera de git |
| Guion que busca en `tests/` y `e2e/` del Front el título de cada escenario delegado | los 34 `@delegado_a_vitest` y los 9 `@playwright` tienen su prueba con el título exacto |

SC-092 se comprueba leyendo el código y no con una comparación celda por celda. El diff del Back toca solo `_PLAN` y `armar()` de `app/rutas/resultados.py`, y `abet_carga/r17.py`, `abet_carga/r17_zip.py` y `abet_carga/r18.py` no importan ese módulo; `app/rutas/mejora.py` lee de la ruta 13 el semáforo y el tipo, que no cambian. Las pruebas del R-17 y del R-18 de la suite pasan en la CI sin cambios.

## Escenario, prueba y resultado

Los 4 escenarios de pytest-bdd quedan enlazados con `@scenario` en `tests/aceptacion/pasos/test_descripcion_del_pi_feature.py`. Los 34 con `@delegado_a_vitest` y los 9 con `@playwright` se prueban en el Front con un `it` o un `test` cuyo título es el del escenario.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-247 | `cifras_junto_a_la_escritura.feature` · Cada panel muestra las cifras de su PI con el mismo texto que su fila de la tabla | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-247 | `cifras_junto_a_la_escritura.feature` · El estado del panel sale del semáforo de la ruta 13 | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-247 | `cifras_junto_a_la_escritura.feature` · La sección a la que le faltaron alumnos lo dice en el panel del PI | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-247 | `cifras_junto_a_la_escritura.feature` · Los alumnos sin evidencia se avisan en el panel de su PI | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-247 | `cifras_junto_a_la_escritura.feature` · Un PI sin dato no inventa cifras en su panel | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-247 | `cifras_junto_a_la_escritura.feature` · Con resultados provisionales el bloque de cifras lo dice | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-247 | `cifras_junto_a_la_escritura.feature` · La coordinación lee lo declarado junto a las cifras del PI | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-247 | `cifras_junto_a_la_escritura.feature` · A 375 px las cifras van sobre los campos sin desplazar la página a lo ancho | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa |
| US-246 | `columna_centrada.feature` · La columna de las pantallas de lista va centrada y la cabecera no se mueve | Front `e2e/ancho_estable.spec.ts` (Playwright) | pasa |
| US-246 | `columna_centrada.feature` · Los tableros siguen con todo el ancho | Front `e2e/ancho_estable.spec.ts` (Playwright) | pasa |
| US-246 | `columna_centrada.feature` · P4 queda en la misma columna que Cargas | Front `e2e/ancho_estable.spec.ts` (Playwright) | pasa |
| US-246 | `columna_centrada.feature` · A 375 px nada cambia | Front `e2e/ancho_estable.spec.ts` (Playwright) | pasa |
| US-246 | `columna_centrada.feature` · El main de las pantallas de lista lleva el centrado y el de los tableros no | Front `tests/spec021/columna_centrada.test.tsx` (Vitest) | pasa |
| US-246 | `columna_centrada.feature` · Las tarjetas de ingreso y de activar la cuenta van centradas | Front `tests/spec021/columna_centrada.test.tsx` (Vitest) | pasa |
| US-241 | `descripcion_del_pi.feature` · La ruta 13 trae la descripción de cada PI de su catálogo | `tests/aceptacion/pasos/test_descripcion_del_pi_feature.py` (pytest-bdd) | pasa |
| US-241 | `descripcion_del_pi.feature` · La 701 de 5643 trae la descripción de Industrial y no la de Ambiental | `tests/aceptacion/pasos/test_descripcion_del_pi_feature.py` (pytest-bdd) | pasa |
| US-241 | `descripcion_del_pi.feature` · La ruta 12 no suma la descripción del PI | `tests/aceptacion/pasos/test_descripcion_del_pi_feature.py` (pytest-bdd) | pasa |
| US-241 | `descripcion_del_pi.feature` · La ruta 13 trae solo su lista cerrada de claves con la descripción del PI | `tests/aceptacion/pasos/test_descripcion_del_pi_feature.py` (pytest-bdd) | pasa |
| US-240 | `descripcion_del_pi.feature` · Bajo el título de cada PI se lee qué mide, antes del hallazgo | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-240 | `descripcion_del_pi.feature` · Un PI sin dato también dice qué mide | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-240 | `descripcion_del_pi.feature` · La coordinación lee qué mide cada PI en lo declarado | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-240 | `descripcion_del_pi.feature` · Con un Back anterior sin la descripción, el panel queda como hoy | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-240 | `descripcion_del_pi.feature` · La descripción más larga cabe a 375 px sin desplazar la página a lo ancho | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa |
| US-245 | `documentos.feature` · La guía de Ambiental describe P4 con la tabla sola, la descripción, las cifras y las pestañas | Front `tests/spec021/documentos.test.ts` (Vitest) | pasa |
| US-245 | `documentos.feature` · La guía de Química sigue cierta con un solo PI | Front `tests/spec021/documentos.test.ts` (Vitest) | pasa |
| US-245 | `documentos.feature` · Los documentos del Front ya no describen las tarjetas de la meta ni la columna a la izquierda | Front `tests/spec021/documentos.test.ts` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Con seis PI el análisis abre en la pestaña del primero | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Elegir otra pestaña muestra su panel y conserva lo escrito en la anterior | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Con un solo PI el análisis no muestra pestañas | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Las flechas, Inicio y Fin recorren las pestañas y solo la elegida entra en el orden del tabulador | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · El panel de un PI sin registro recibe el foco con el tabulador | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Elegir otra pestaña guarda lo escrito sin esperar la pausa | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Sin cambios pendientes, elegir otra pestaña no envía nada | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Los avisos, lo que falta y «Guardar declaración» se ven con cualquier pestaña | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · Un campo sobre el tope no corre las pestañas al elegir otra | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-243 | `pestanas_por_pi.feature` · A 375 px las pestañas bajan de renglón sin desplazar la página y miden 44 px de alto | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa |
| US-243 | `pestanas_por_pi.feature` · Los humos que declaran eligen la pestaña de cada PI | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa |
| US-244 | `pestanas_por_pi.feature` · Cada pestaña dice el estado de su PI | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-244 | `pestanas_por_pi.feature` · Sin catálogo de categorías basta el texto dentro del tope | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-244 | `pestanas_por_pi.feature` · Las pestañas dicen «Completo» si y solo si «Guardar declaración» está habilitado | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-244 | `pestanas_por_pi.feature` · El estado se lee en el nombre de la pestaña y no solo en un color | Front `tests/spec021/pestanas_por_pi.test.tsx` (Vitest) | pasa |
| US-242 | `tabla_sola.feature` · «Cómo va su sección» muestra solo la tabla y sus leyendas | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-242 | `tabla_sola.feature` · Lo provisional se dice en la leyenda de la tabla y no en un recuadro aparte | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-242 | `tabla_sola.feature` · El aviso de rechazos va antes de la tabla de niveles | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-242 | `tabla_sola.feature` · Mientras la ruta 13 responde, el esqueleto es una sola caja | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-242 | `tabla_sola.feature` · Quitar las tarjetas de P4 no cambia Mis logros | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa |
| US-242 | `tabla_sola.feature` · A 375 y 1100 px «Cómo va su sección» no tiene tarjetas y la página no se desplaza a lo ancho | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa |

## Enmienda J-181 del 2026-12-11

Cada escenario de esta sección se prueba en el Front con un `it` o un `test` cuyo título es el del escenario. Los de `@delegado_a_vitest` están en `tests/spec021/` y `tests/spec015/`, y los de `@playwright` en `e2e/p4_pestanas.spec.ts`.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-242 | `tabla_sola.feature` · «Cómo va su sección» muestra la barra del logro de cada PI y la tabla con sus leyendas (antes «… muestra solo la tabla y sus leyendas») | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-242 | `tabla_sola.feature` · Mientras la ruta 13 responde, el esqueleto reserva tres tarjetas del logro y la tabla (antes «… el esqueleto es una sola caja») | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-242 | `tabla_sola.feature` · La barra del logro de P4 no cambia Mis logros (antes «Quitar las tarjetas de P4 no cambia Mis logros») | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-242 | `tabla_sola.feature` · A 375 y 1100 px «Cómo va su sección» dibuja la barra del logro y la página no se desplaza a lo ancho (antes «… no tiene tarjetas y …») | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa (PR #103 del Front) |
| US-245 | `documentos.feature` · La guía de Ambiental describe P4 con la barra del logro, la tabla, la descripción, las cifras y las pestañas (antes «… con la tabla sola, …») | Front `tests/spec021/documentos.test.ts` (Vitest) | pasa (PR #103 del Front) |
| US-125 | spec 015 `respuesta_de_la_meta.feature` · «Cómo va su sección» va antes de los rechazos y abre con la barra del logro de cada PI (antes «… abre con la tabla de niveles») | Front `tests/spec015/respuesta_de_la_meta.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-300 | `barra_del_logro.feature` · Un PI debajo de la meta dibuja la frase de los alumnos que faltaron, la barra con su meta y una línea sin «Sección» | Front `tests/spec021/barra_del_logro.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-300 | `barra_del_logro.feature` · Un PI <caso> escribe su texto y no dibuja ninguna barra de 0 % (casos «sin calificaciones» y «sin meta») | Front `tests/spec021/barra_del_logro.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-300 | `barra_del_logro.feature` · Un PI sin meta y con alumnos sin evidencia escribe el mismo porcentaje sobre el total en su tarjeta y en la tabla | Front `tests/spec021/barra_del_logro.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-300 | `barra_del_logro.feature` · Las dos barras llevan forced-colors:forced-color-adjust-none para que el alto contraste no las borre | Front `tests/spec021/barra_del_logro.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-300 | `barra_del_logro.feature` · P6 conserva «Sección N de CÓDIGO» en la primera línea de cada PI con los mismos datos | Front `tests/spec021/barra_del_logro.test.tsx` (Vitest) | pasa (PR #103 del Front) |
| US-300 | `barra_del_logro.feature` · A <ancho> px el esqueleto de «Cómo va su sección» reserva el alto de una tarjeta del logro (casos 375 y 1100) | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa (PR #103 del Front) |
| US-300 | `documentos.feature` · Los documentos del Front describen la tarjeta del logro de cada PI en P4 | Front `tests/spec021/documentos.test.ts` (Vitest) | pasa (PR #103 del Front) |

## Enmienda J-182 y AD-327 del 2026-12-11

Las pruebas del Front están en `hotfix/0.12.1` del Front, que sale como la 0.12.1. `npx vitest run` da 1198 aprobadas y 1 todo en 93 archivos, y `PUERTO_VISUAL=5235 npx playwright test e2e/p4_pestanas.spec.ts --project=otros` da 7 de 7. Cinco mutantes del Front, cada uno restaurado, hacen fallar al menos una prueba (sin el rótulo, la descripción en `text-sm`, el rótulo sin descripción y el texto fijo en la edición o en la lectura).

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-240 | `descripcion_del_pi.feature` · Bajo el título de cada PI se lee qué mide, antes del hallazgo (pasos con el rótulo) | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (hotfix 0.12.1 del Front) |
| US-240 | `descripcion_del_pi.feature` · Un PI sin dato también dice qué mide (pasos con el rótulo) | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (hotfix 0.12.1 del Front) |
| US-240 | `descripcion_del_pi.feature` · La coordinación lee qué mide cada PI en lo declarado (pasos con el rótulo) | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (hotfix 0.12.1 del Front) |
| US-240 | `descripcion_del_pi.feature` · Con un Back anterior sin la descripción, el panel queda como hoy (sin rótulo) | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (hotfix 0.12.1 del Front) |
| US-240 | `descripcion_del_pi.feature` · La descripción más larga cabe a 375 px sin desplazar la página a lo ancho (sin cambios, corrida con el rótulo) | Front `e2e/p4_pestanas.spec.ts` (Playwright) | pasa (hotfix 0.12.1 del Front) |
| US-245 | `documentos.feature` · La guía de Ambiental describe P4 con la barra del logro, la tabla, la descripción, las cifras y las pestañas (pasos del subtítulo y de lo provisional) | Front `tests/spec021/documentos.test.ts` (Vitest) | pasa (hotfix 0.12.1 del Front) |
| US-245 | `documentos.feature` · La guía de Química sigue cierta con un solo PI (paso del subtítulo) | Front `tests/spec021/documentos.test.ts` (Vitest) | pasa (hotfix 0.12.1 del Front) |
| US-247 | `cifras_junto_a_la_escritura.feature` · El bloque de cifras dice si los resultados son provisionales y por qué (casos «borrador», «parámetro pendiente» y «aprobadas»; antes «Con resultados provisionales el bloque de cifras lo dice») | Front `tests/spec021/resultado_carga.test.tsx` (Vitest) | pasa (hotfix 0.12.1 del Front) |

## Pruebas retiradas con su escenario

- «A 375 px la respuesta de la meta cabe sin desplazar la página a lo ancho», «Las tarjetas dependen solo de la ruta 13 y reservan su lugar mientras cargan», «Las tarjetas hablan solo de la sección y van en orden de SO y PI», «La coordinación ve las mismas tarjetas con el mismo texto», «La 701 dibuja 22 cuadritos en tres filas con la meta en el 18», «La rejilla llega hasta 60 calificados y desde 61 no se dibuja», «Un conjunto sin meta definida no dibuja ni dice 0,0 %», «Con otro nivel esperado y otra meta la tarjeta los toma del conjunto de reglas», «Un PI en ámbar no llegó a la meta y la tabla conserva su semáforo», «Un PI sin calificaciones no inventa alumnos que faltan», «Un Back anterior sin las cifras de la meta deja la tabla sin tarjetas rotas», ««Cómo va su sección» va antes de los rechazos y abre con una tarjeta por PI», «La leyenda dice con texto qué significa cada cuadrito» y «El dibujo se distingue con colores forzados y sus marcas llegan a 3 a 1», de `respuesta_de_la_meta.feature` de la spec 015, retirados con su comentario fechado (US-242, J-161).
- «Los alumnos sin evidencia se avisan en la tarjeta de su PI», de `alumnos_que_no_cuentan.feature` de la spec 015, que pasa al panel de cada PI con «Los alumnos sin evidencia se avisan en el panel de su PI» (US-247).
- «La leyenda de los cuadritos dice qué significa cada muestra, en orden y como lista» y «Ningún rótulo de la leyenda describe cómo se dibuja la muestra», de `leyendas.feature` de la spec 020, y «A <ancho> px la tarjeta que llega y la que no llega se leen sin desplazar la página a lo ancho», «Ninguna tarjeta dice el excedente ni la cifra que pedía la meta», «Si todos los PI llegan a la meta, las tarjetas conservan su rejilla y la leyenda», «Un Back anterior sin las cifras de la meta no dibuja rejilla ni leyenda» y «P4 explica el PI en el encabezado de la tabla y en el nombre de la lista de tarjetas», de `respuesta_de_la_meta_sin_excedente.feature` y `siglas_y_export.feature` de la spec 020, con su retiro parcial fechado (US-242 y US-247).
- «La guía de Ambiental describe la tarjeta de la meta con la leyenda nueva y sin el excedente», de `documentos_y_guardas.feature` de la spec 020, que reemplaza «La guía de Ambiental describe P4 con la tabla sola, la descripción, las cifras y las pestañas» (US-245).
- Las pruebas unitarias de `tests/spec015/meta.test.ts` que cubrían el estado, la cifra y el reparto de la rejilla, cuyas funciones salen de `src/servicios/meta.ts` con la rejilla, sin escenario propio.

## Revisiones de otro modelo

- **Front, Copilot gpt-6-luna sobre el trabajo de Codex gpt-6.2-sol.** Build y Vitest en verde; el selector de `e2e/p4_pestanas.spec.ts:70` tomaba también los `<details>` de las ayudas, que tienen el rol de grupo, y ahora busca solo los grupos «Categorías de …». La integración encontró además que la carga simulada de `director_ambiental` sumaba una tercera sección y rompía `e2e/r18_en_p8_y_p2.spec.ts`, y la carga pasó a colgar de la 410 de 450002.
- **Back, Codex gpt-6.2-sol sobre el trabajo de Claude.** Sin hallazgos bloqueantes. El paso del contrato pasaba con una copia del Front sin contrato y miraba solo el primer indicador; ahora exige el archivo cuando `ABET_FRONT_RAIZ` está definida y compara los tres. El Dado «el export de 34 filas de la 701 de 5643 publicado» arma la carga con la ayuda de las specs 009 y 015 sin pasar por el lector, y se conserva con un comentario, porque el escenario prueba qué descripción lee la ruta 13 y no la lectura del export.
- Los informes completos están en `notas_spec021/revisiones/`, fuera de git.

## Lo que queda abierto

- Los humos de Playwright que piden la API local (`humo`, `activacion`, `humo_quimica`, `humo_tablero` y `humo_zip`) no corrieron, así que los cambios de `humo.spec.ts`, `humo_ambiental.spec.ts`, `humo_zip.spec.ts` y `clasificacion_p4.spec.ts` para elegir la pestaña de cada PI siguen sin probar contra la API. Corren en la publicación (T266).
- T266, T281 y T282 esperan la revisión de Jefferson con Claudia en la vista previa del PR #103 del Front.
