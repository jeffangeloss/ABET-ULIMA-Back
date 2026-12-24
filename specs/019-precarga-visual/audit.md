# Auditoría de la spec 019, precarga visual

Este archivo cruza cada escenario de la spec 019 (US-190 a US-196, 61 escenarios en siete `.feature`, 51 escenarios y 10 esquemas) con la prueba del Front que lleva su mismo título y su resultado. La spec nace del pedido de Jefferson del 2026-12-10, que la espera de P2 «Mis secciones» deje de verse, y de su elección de las tres primeras opciones. El código está en la rama `feat/019-precarga-visual` del Front (PR #91, commit `4f4c543`) y la spec en `docs/019-precarga-visual` del Back (PR #110). La versión 0.9.0 está en Production desde el 2026-12-10, el Front a las 12:22 (Lima) con `f60079b` en `main` y el Back a las 13:06 con `b2d9b3f`, los dos con el tag `v0.9.0`.

## Corridas del 2026-12-10

| Comando | Resultado |
| --- | --- |
| `npm run build`, en el Front (`4f4c543`) | Sin errores |
| `npx vitest run --reporter=junit`, en el Front | 77 archivos, 1094 aprobadas y 1 pendiente, sin fallas |
| `npx playwright test e2e/precarga.spec.ts --project=otros --reporter=junit`, con la API simulada | 11 aprobadas |
| `npx playwright test`, todos los humos con la API simulada | 102 aprobadas, 10 omitidas y 11 fallidas. Las 11 son de `humo`, `humo_activacion`, `humo_quimica`, `humo_tablero` y `humo_zip`, que piden `ABET_CLAVES_ARCHIVO` de `scripts/api_local.sh` del Back y no corrieron con la API real |
| `uv run python scripts/matriz_cumplimiento.py --front ../front-019 --comprobar`, en el Back | 32 historias, 237 escenarios, 137 reglas, 10 escenarios pendientes con su razón y 0 huecos |
| `uv run pytest -q tests/aceptacion/pasos/test_lectura_gherkin_es.py`, en el Back | 392 aprobadas antes del cierre y 428 con T110, que registra los siete `.feature` y suma `test_la_spec_019_trae_61_escenarios_con_84_casos_y_todos_van_a_vitest` (61 escenarios, 84 casos con las filas de Ejemplos). Con la historia de `p2_en_paralelo` cambiada en una copia, esa prueba falla |
| `bash scripts/preflight.sh`, en los dos repos, y el hook `pre-commit` de cada commit | Sin fallas |
| CI del PR #91 del Front, del PR #92 de su versión y del PR #112 de la versión del Back | `pruebas` en verde en los tres |
| CI del PR #110 del Back | La primera corrida falló en `test_esqueleto.py` y en `test_r18_feature.py`, porque la versión 0.9.0 estaba solo en `VERSION`; el commit `1f14020` la llevó al paquete, a `pyproject.toml` y a `uv.lock` |
| `esperar_production.sh` del Front | READY a las 12:22 con `f60079b` |
| JS publicado del Front en Production | Trae la forma `p2-coordinacion` del esqueleto, y «Cargando secciones» queda solo como texto de espera del lector de pantalla |
| `comprobar_produccion_sin_claves.sh "p2-coordinacion"`, fuera de los repositorios, con los dos alias en `main` | Salida 0. Los dos alias sirven `main` en READY, `/api/cargas` sin cookie da 401 directo y por el Front, el JS trae el esqueleto, las rutas 26 y 27 siguen en 410 y el Front lleva sus cabeceras. La primera corrida dio un falso «FALTA» del texto, porque `grep -q` con `pipefail` cortaba la descarga, y el ayudante pasó a `grep -F … >/dev/null` |
| Production abierta en el navegador integrado en `#/secciones` sin sesión | P1 sin errores de consola y sin ninguna petición a `/api/`, porque sin la cookie compañera no sale la precarga |

## Escenario, prueba y resultado

Los siete `.feature` llevan `@delegado_a_vitest`, y el Back no tiene una guarda general que exija en el Front una prueba con el título de cada escenario delegado (la de `test_pantallas_del_tablero_feature.py` es solo de la spec 011). Cada escenario tiene en el Front una prueba con su mismo título, o con el título más un sufijo entre paréntesis en los esquemas, y un guion cruzó los 61 títulos con el JUnit de Vitest sin encontrar uno sin prueba. La columna Resultado sale de ese JUnit.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-190 | La recarga de #/secciones pide las rutas 2, 18, 4 y 8 a la vez | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | P2 dibuja lo precargado sin pedirlo otra vez | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | Con otro periodo elegido, P2 pide el suyo | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | Si la ruta 18 falla, P2 usa lo precargado sin periodo | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | Cada fragmento precarga solo sus rutas | `tests/spec019/arranque_y_llegada.test.tsx` (6 casos) | aprobada |
| US-190 | El profesor con #/avance llega a P2 sin mensaje del 403 | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | La coordinación con #/secciones no recibe las líneas del profesor | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | Con la cookie vencida, nada precargado queda en la memoria | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | Una precarga con 401 lleva a P1 al consumirla | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | Una precarga que falla no queda en la memoria | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | Con StrictMode, la ruta 4 y la 8 salen una sola vez | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | El profesor que ingresa pide la 4 y la 8 junto con la ruta 18 | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | La coordinación que ingresa pide la ruta 17 junto con la ruta 18 | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | La cuenta que se activa pide su llegada junto con la ruta 18 | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-190 | El mismo profesor que recupera P4 no precarga nada | `tests/spec019/arranque_y_llegada.test.tsx` (1 caso) | aprobada |
| US-195 | P2 del profesor espera con tarjetas que reservan el camino | `tests/spec019/esqueleto_p2.test.tsx` (1 caso) | aprobada |
| US-195 | P2 de la coordinación espera con tarjetas simples | `tests/spec019/esqueleto_p2.test.tsx` (1 caso) | aprobada |
| US-195 | El lector de pantalla oye «Cargando secciones» | `tests/spec019/esqueleto_p2.test.tsx` (1 caso) | aprobada |
| US-195 | Con movimiento reducido el esqueleto no late | `tests/spec019/esqueleto_p2.test.tsx` (1 caso) | aprobada |
| US-195 | El esqueleto usa solo las clases y los colores del sistema visual | `tests/spec019/esqueleto_p2.test.tsx` (1 caso) | aprobada |
| US-195 | Al llegar los datos no queda ninguna región de espera | `tests/spec019/esqueleto_p2.test.tsx` (1 caso) | aprobada |
| US-195 | Las pantallas que no son listas siguen con Espera | `tests/spec019/esqueleto_p2.test.tsx` (3 casos) | aprobada |
| US-196 | P5 espera con tarjetas de carga por sección | `tests/spec019/esqueleto_p5_p6_p7.test.tsx` (2 casos) | aprobada |
| US-196 | P6 espera con tarjetas de SO y el texto de su rol | `tests/spec019/esqueleto_p5_p6_p7.test.tsx` (3 casos) | aprobada |
| US-196 | P7 espera con el resumen y las secciones por curso | `tests/spec019/esqueleto_p5_p6_p7.test.tsx` (2 casos) | aprobada |
| US-196 | Al cargar P7 queda solo el status del conteo | `tests/spec019/esqueleto_p5_p6_p7.test.tsx` (1 caso) | aprobada |
| US-196 | Con movimiento reducido ningún esqueleto late | `tests/spec019/esqueleto_p5_p6_p7.test.tsx` (3 casos) | aprobada |
| US-192 | Volver a P2 desde P5 dibuja la tarjeta en el primer render | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-192 | Volver a P5, P6 o P7 no muestra el esqueleto | `tests/spec019/memoria_de_la_pestana.test.tsx` (3 casos) | aprobada |
| US-192 | La respuesta nueva reemplaza lo dibujado sin mover el foco | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-192 | Con otro periodo no se dibuja lo del periodo anterior | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-192 | Lo pedido sin periodo sirve para el periodo vigente | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-192 | P5 espera si en la memoria falta la ruta 8 | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-192 | P2 de la coordinación no lee la ruta 8 de la memoria | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-192 | Una falla pasajera deja lo dibujado sin mensaje | `tests/spec019/memoria_de_la_pestana.test.tsx` (4 casos) | aprobada |
| US-192 | Otro error 4xx borra lo dibujado y muestra su detail | `tests/spec019/memoria_de_la_pestana.test.tsx` (2 casos) | aprobada |
| US-192 | Sin nada dibujado, el error sale como hoy | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-192 | Un 401 en la actualización lleva a P1 y vacía la memoria | `tests/spec019/memoria_de_la_pestana.test.tsx` (1 caso) | aprobada |
| US-193 | Otra cuenta no ve lo que vio la anterior | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | La activación de otra cuenta vacía la memoria | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Una respuesta tardía de la cuenta anterior no entra a la memoria | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Tras subir un export, P2 no dibuja «Sin carga» | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Una lectura que salió antes de la subida no repone la memoria | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Una escritura vacía la memoria salga como salga | `tests/spec019/memoria_que_se_vacia.test.tsx` (5 casos) | aprobada |
| US-193 | Declarar vacía la memoria | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Guardar el borrador y consultar un enlace no vacían la memoria | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Un 401 callado también vacía la memoria | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Sin la cookie compañera, la memoria no se lee | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-193 | Ninguna clave de la aplicación queda en el almacenamiento del navegador | `tests/spec019/memoria_que_se_vacia.test.tsx` (1 caso) | aprobada |
| US-191 | La ruta 8 sale antes de que vuelva la ruta 4 | `tests/spec019/p2_en_paralelo.test.tsx` (1 caso) | aprobada |
| US-191 | Sin secciones, P2 ignora la respuesta de la ruta 8 | `tests/spec019/p2_en_paralelo.test.tsx` (1 caso) | aprobada |
| US-191 | Si la ruta 8 falla, P2 dibuja la ruta 4 sin mensaje | `tests/spec019/p2_en_paralelo.test.tsx` (1 caso) | aprobada |
| US-191 | Si fallan la 4 y la 8, P2 muestra solo el error de la 4 | `tests/spec019/p2_en_paralelo.test.tsx` (1 caso) | aprobada |
| US-191 | La coordinación sigue sin pedir la ruta 8 en P2 | `tests/spec019/p2_en_paralelo.test.tsx` (1 caso) | aprobada |
| US-194 | El profesor abre P6 sin espera tras la llegada | `tests/spec019/precarga_del_menu.test.tsx` (1 caso) | aprobada |
| US-194 | La coordinación precarga P2, P5 y P6 tras su llegada a P7 | `tests/spec019/precarga_del_menu.test.tsx` (1 caso) | aprobada |
| US-194 | La precarga del menú espera a que responda la llegada | `tests/spec019/precarga_del_menu.test.tsx` (1 caso) | aprobada |
| US-194 | La precarga del menú no pide las rutas del tablero | `tests/spec019/precarga_del_menu.test.tsx` (1 caso) | aprobada |
| US-194 | La precarga del menú sale una vez por periodo | `tests/spec019/precarga_del_menu.test.tsx` (1 caso) | aprobada |
| US-194 | Una falla de la precarga del menú no muestra mensaje | `tests/spec019/precarga_del_menu.test.tsx` (1 caso) | aprobada |
| US-194 | Un 401 de la precarga del menú lleva a P1 | `tests/spec019/precarga_del_menu.test.tsx` (1 caso) | aprobada |

## Mutantes

| Mutante | Prueba que lo detecta | Resultado |
| --- | --- | --- |
| `estuvoOculta` arranca en falso, sin leer la pestaña abierta en segundo plano | `tests/spec019/memoria_que_se_vacia.test.tsx` › «Una pestaña abierta en segundo plano vacía la memoria al verse por primera vez» | falla con el mutante y pasa sin él |
| La precarga del menú se abandona cuando la época cambia durante la llegada, en lugar de reintentar | `tests/spec019/precarga_del_menu.test.tsx` › «Una escritura durante la llegada no pierde la precarga del menú» | falla con el mutante y pasa sin él |
| El reintento sin la guarda de App montada | `tests/pantallas/Avance.test.tsx` › «Cada cuenta entra a su página (COORDINADOR)», porque el reintento de un caso anterior pedía rutas en el siguiente | falló antes de la guarda y pasa con ella |

## Segunda revisión de FR-095 y T153 · 2026-12-23

Codex realizó la revisión independiente para Gerente ABET sobre Front `eb395219405081b67d0221d2d88b4c678de7681a` y el contrato de Back `2d6f67be794c8adea9871ed8ca3c457b4fd5a6b7`. La primera revisión, del 2026-12-10, correspondió a Claude. El informe de Codex, `revision-mutantes-front.md`, registra 98 aprobadas en 7 archivos con `npm test -- tests/spec019/` como línea base.

| Mutante | Aspecto revisado | Resultado sobre las 98 pruebas originales |
| --- | --- | --- |
| M1 | Vigencia al guardar una respuesta | Vivo, 98 aprobadas. La prueba añadida detecta el mutante con 1 falla y 98 aprobadas. |
| M2 | Vaciado de lecturas en curso | Vivo, 98 aprobadas. Sigue operando el control redundante de vigencia. |
| M3 | Vigencia al guardar y consultar la memoria | Detectado, 2 fallas y 96 aprobadas. |
| M4 | Vaciado y vigencia de lecturas en curso | Detectado, 1 falla y 97 aprobadas. |
| M5 | Opción de invalidar la memoria tras una escritura | Detectado, 1 falla y 97 aprobadas. |
| P1 | Separación de respuestas tras vaciar la memoria | Vivo, 98 aprobadas. Un control temporal lo detecta. |
| P2 | Correspondencia entre respuesta y periodo | Vivo, 98 aprobadas. Un control temporal lo detecta. |
| P3 | Seguimiento de lecturas concurrentes | Vivo, 98 aprobadas. Un control temporal lo detecta. |

El [PR Front #203](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/203) añade «Una lectura anterior a la subida no reemplaza una respuesta nueva ya guardada» en `tests/spec019/memoria_que_se_vacia.test.tsx`. El 2026-12-23, la repetición de `npm test -- tests/spec019/` sobre Front `d76693c4e195efb71a77a9962a46993c5aee8f01` da 99 aprobadas en 7 archivos. El cierre de T153 registra los resultados de la segunda revisión y la prueba incorporada.

### Fallas de producto de ABET-20, corregidas el 2026-12-23

El [PR Front #204](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/204) corrige las tres fallas de producto de la revisión independiente y se fusiona en `eeb9855`, con su commit de corrección `88fcc30`, sobre `develop` `d76693c`. El PR las nombra F1, F2 y F3. Esta tabla las cruza con las filas que traía la auditoría y con las pruebas que las cubren, todas en `tests/spec019/` del Front.

| Pantalla o alcance | Falla | Corrección | Pruebas | Estado |
| --- | --- | --- | --- | --- |
| P2 (F1) | El aviso de sesión vencida puede quedar ausente. | La precarga conserva el rechazo 401 del arranque hasta que lo consume la sesión activa, que muestra el aviso existente una sola vez (US-190, escenario 9). | `arranque_y_llegada.test.tsx` › «F1 avisa una sola vez si el 401 llega antes de montar P2» y «F1 no lleva a otra cuenta el 401 del arranque» | Cerrada en `eeb9855` |
| P6 (F2) | La pantalla puede mostrar resultados de un periodo distinto del elegido. | El servicio compartido coteja las rutas 12 y 17 con el periodo pedido antes de entregar sus datos, reintenta una vez con el periodo explícito y rechaza un segundo desajuste (FR-083 y FR-088). | `memoria_de_la_pestana.test.tsx` › «F2 mantiene el esqueleto hasta recibir los logros del periodo elegido» y «F2 comparte el reintento de avance y descarta también un segundo periodo incorrecto» | Cerrada en `eeb9855` |
| Sesión y periodo (F3) | Una respuesta tardía de la sesión anterior puede alterar la asociación de periodo de la sesión vigente. | El efecto de la ruta 18 comprueba la instancia de usuario y la generación de sesión antes de actualizar el alias y el estado de la pantalla, y depende del objeto de usuario y no del correo, porque activar la misma cuenta abre otra sesión (FR-083 y FR-086). | `arranque_y_llegada.test.tsx` › «F3 los periodos tardíos no cambian el alias tras activar $correo» (dos cuentas) y `memoria_de_la_pestana.test.tsx` › «F3 conserva lo dibujado al cambiar de periodo con una respuesta en vuelo» | Cerrada en `eeb9855` |

Antes de la corrección, `npm test -- tests/spec019/ -t 'F[123] ' --reporter=verbose` da 5 fallas y 2 controles aprobados. Después, `npm test -- tests/spec019/ --reporter=verbose` da 109 aprobadas, y `npm run build && npm test` compila y aprueba 2395 pruebas en 160 archivos (cifras del PR #204). El 2026-12-24, `npx vitest run tests/spec019/` sobre `eeb9855` repite las 109 aprobadas en 7 archivos. La suite entera y el preflight no se repitieron aquí.

#### Controles P1, P2 y P3 permanentes

Los mutantes P1, P2 y P3 de la segunda revisión seguían vivos sobre las 98 pruebas originales y solo un control temporal los detectaba. Ese control pasa a pruebas permanentes en el mismo PR. Con cada mutante aplicado por separado, cada prueba falla, y las tres corridas terminan con las guardas restauradas.

| Mutante | Prueba permanente | Qué falla con el mutante |
| --- | --- | --- |
| P1 | `memoria_que_se_vacia.test.tsx` › «P1 descarta lo que llega tras recuperar la visibilidad» | Admite una respuesta llegada tras recuperar la visibilidad |
| P2 | `memoria_de_la_pestana.test.tsx` › «P2 rechaza un periodo distinto al leer por alias» | Admite 2026-1 bajo el alias 2026-2 |
| P3 | `memoria_que_se_vacia.test.tsx` › «P3 conserva la lectura nueva en curso al acabar la antigua» | Emite 3 lecturas donde corresponden 2 |

La fila de «Atrás de P4 a P7» del PR #203 y el mutante M2, que seguía vivo por el control redundante de vigencia, no cambian.

## Lo que no se verificó

- T162 y la parte de T164 con sesión, la recarga de `#/secciones` con una cuenta en la vista previa y en Production, que piden la contraseña de una cuenta de prueba y Jefferson la escribe.
- Los humos con la API real de `scripts/api_local.sh`.

## Cambio del 2026-12-19 (entrega 2 de la spec 025, FR-353 y AD-491)

Desde la entrega 2 de la spec 025, la llegada de toda cuenta COORDINADOR es P13 «Mi siguiente paso», que pide la ruta 4 y la 8 sin esperar a la ruta 17. El escenario de US-194 que decía la llegada a P7 cambia de título y de pasos, y el de US-190 cambia su último paso sin cambiar su título. Las dos filas de la matriz quedan como historia de su corrida, y las reemplaza esta tabla. La cabecera de `precarga_del_menu.feature` suma una nota con la llegada de cada rol.

| Título anterior | Título vigente | Prueba | Resultado |
| --- | --- | --- | --- |
| La coordinación precarga P2, P5 y P6 tras su llegada a P7 | La coordinación precarga P2, P5 y P6 tras su llegada a P13 | Front `tests/spec019/precarga_del_menu.test.tsx` (Vitest) | pasa |
| La coordinación que ingresa pide la ruta 17 junto con la ruta 18 | Sin cambio | Front `tests/spec019/arranque_y_llegada.test.tsx` (Vitest) | pasa |

Corrida del 2026-12-19. El resultado sale de `npx vitest run` del Front (157 archivos y 2354 aprobadas, 57aa93e de `feat/025-entrega2`) y la suite entera del Back con `ABET_FRONT_RAIZ=<Front>` (6119 aprobadas y 20 omitidas en 1894,32 s, sobre e8042ca de `feat/025-entrega2` con este cambio), las dos sin fallas.
