# Historias candidatas y auditoría de P4 con la tabla sola, la descripción del PI y una pestaña por PI

Esta revisión guarda el pedido, la numeración, las candidatas C-240 a C-251 y el resultado de la auditoría de la spec 021. Las candidatas se escriben desde el profesor que llena el análisis, la coordinación que lo revisa, el contrato de la API con un Back anterior y la accesibilidad. Las auditan tres lentes (necesidad, solapamiento y tamaño, verificabilidad) y un crítico de arquitectura, que corren en paralelo con la herramienta Workflow el 2026-12-10 y leen el código real del Back y del Front. Las candidatas del contexto de los auditores (`notas_spec021/contexto.md`, fuera de git) usan los números C-01 a C-12, que esta revisión renumera de C-240 a C-251 en el mismo orden.

## Input (pedido literal de Jefferson, 2026-12-10)

Jefferson envía cuatro capturas de P4 «Resultado de la carga» de una sección de Ambiental con los PI 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3.

1. Sobre el bloque «4.1 · Buena práctica» de «Análisis por indicador», «Claudia solicita detallar lo que trata el PI que se muestra».
2. Sobre «Cómo va su sección», con la franja provisional, la leyenda de la rejilla y una tarjeta de la meta por PI con sus cuadritos, «quitar todo esto».
3. Sobre la tabla de niveles por PI con la leyenda del semáforo debajo, «solo dejar esta tabla».
4. Sobre los bloques 4.1 y 4.2 de «Análisis por indicador», uno debajo de otro, «Cuando muestres para escribir quisiera que estos se muestren como en viñetas, esto mejoraría la experiencia del profesor para que no esté scrolleando mucho si te parece correcto por favor».

Claudia pertenece a la coordinación. «viñetas» se lee como pestañas (J-160), porque el objetivo declarado es que el profesor no desplace tanto la página, y una lista con viñetas no reduce el desplazamiento.

## Objetivo del sprint

P4 muestra en «Cómo va su sección» solo la tabla de niveles por PI, dice qué mide cada PI junto a su análisis y presenta el análisis de cada PI en una pestaña propia, sin cambiar las cifras, el guardado del borrador, la declaración ni el R-17.

## Numeración reservada

| Serie | Último en `develop` | Primero de la 021 |
| --- | --- | --- |
| Épica | EP-20 (spec 020) | EP-21 |
| Candidatas `C-` | C-232 (spec 020) | C-240 |
| Historias `US-` | US-233 (spec 020) | US-240 |
| Decisiones del cliente `D-` | D-100 (spec 020) | D-101 |
| Decisiones técnicas `J-` | J-158 (spec 020) | J-160 |
| Decisiones de arquitectura `AD-` | AD-305 (spec 020) | AD-310 |
| Requisitos `FR-` | FR-108 (spec 020) | FR-110 |
| Criterios `SC-` | SC-084 (spec 020) | SC-090 |
| Tareas `T` | T212 (spec 020) | T220 |
| Reglas de `mejora` | BR-MEJORA-25 (spec 017) | BR-MEJORA-26 |

## Candidatas de la primera ronda

| Candidata | Contexto | Título | Rol | Prioridad propuesta |
| --- | --- | --- | --- | --- |
| C-240 | C-01 | Qué mide cada PI en el análisis | Profesor | P1 |
| C-241 | C-02 | La ruta 13 envía la descripción del PI | Back | P1 |
| C-242 | C-03 | La coordinación lee qué mide cada PI | Coordinación | P2 |
| C-243 | C-04 | «Cómo va su sección» solo con la tabla | Profesor y coordinación | P1 |
| C-244 | C-05 | Pestañas por PI en el análisis | Profesor | P1 |
| C-245 | C-06 | Cada pestaña dice si falta algo | Profesor | P1 |
| C-246 | C-07 | Pasar al PI siguiente desde el pie del panel | Profesor | P2 |
| C-247 | C-08 | Pestañas accesibles con teclado y lector de pantalla | Profesor | P1 |
| C-248 | C-09 | Cambiar de pestaña no pierde ni duplica el guardado | Profesor | P1 |
| C-249 | C-10 | La coordinación también lee por pestañas | Coordinación | P3 |
| C-250 | C-11 | Pestaña inicial en la primera «Pendiente» | Profesor | P3 |
| C-251 | C-12 | Humo de P4 con la tabla sola y las pestañas | Equipo | P1 |

## Veredictos de la primera ronda (Workflow `wf_ee4e3b1d-c1c`, 2026-12-10 15:00 a 15:10)

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Resultado |
| --- | --- | --- | --- | --- |
| C-240 | SOBREVIVE | CORREGIR | CORREGIR | Entra corregida como US-240 y absorbe C-242 |
| C-241 | SOBREVIVE | CORREGIR | CORREGIR | Entra corregida como US-241 |
| C-242 | FUSIONAR | FUSIONAR | FUSIONAR | Escenario de US-240 |
| C-243 | CORREGIR | CORREGIR | CORREGIR | Entra corregida como US-242 |
| C-244 | CORREGIR | CORREGIR | CORREGIR | Entra corregida como US-243 y absorbe C-247, C-248 y parte de C-251 |
| C-245 | SOBREVIVE | SOBREVIVE | CORREGIR | Entra corregida como US-244 |
| C-246 | MOVER_A_DESPUES | FUSIONAR | SOBREVIVE | Queda para después |
| C-247 | SOBREVIVE | FUSIONAR | CORREGIR | Escenarios de US-243 |
| C-248 | FUSIONAR | FUSIONAR | CORREGIR | Escenarios de US-243 |
| C-249 | MOVER_A_DESPUES | SOBREVIVE | MOVER_A_DESPUES | Queda para después |
| C-250 | REFUTADA | REFUTADA | REFUTADA | Refutada |
| C-251 | CORREGIR | PARTIR | CORREGIR | Se parte en escenarios de US-240, US-242 y US-243 y en tareas `[Front]` |

### Correcciones que entran a cada historia

- **US-240 (C-240 y C-242).** El rol pasa a «Profesor y coordinación», porque el pedido 1 no limita el rol y Claudia, que lo pide, es de la coordinación. `Encabezado` dibuja el título en la edición (`AnalisisPorIndicador.tsx:625`) y en la lectura (`:253`), así que la descripción sale en los dos modos con un solo cambio. La descripción va en un `<p>`, nunca en un encabezado, porque `tests/spec005/declaracion.test.tsx:91` espera un solo encabezado por bloque. Se suman el escenario de la lectura de la coordinación, el de un Back sin la clave (el bloque no contiene «undefined» ni «null») y el de la descripción más larga de Industrial (2.3, 240 caracteres) a 375 px sin desplazamiento horizontal, medido con Playwright.
- **US-241 (C-241).** La clave se suma en `armar` de `indicadores_de_la_carga` (`app/rutas/resultados.py:261-267`) y nunca en `_indicador` (`:166-187`), que comparten la ruta 12 y la 13. La lista cerrada de cada indicador de la ruta 13 pasa de 19 a 20 claves en `tests/test_api_indicadores.py:53` y en `tests/aceptacion/pasos/test_alumnos_para_la_meta_feature.py:44` y `:368`, y el ejemplo 13.2 de `docs/03-api/contrato.md` del Front cambia en el mismo lanzamiento, porque `:373` compara ese ejemplo con la lista del Back cuando existe `ABET_FRONT_RAIZ`. El escenario del catálogo usa datos reales del repositorio: la Química 5643 (IND-2026) mide 6.1 (`db/datos/plan_quimica_2026_1.sql:28`), que en Industrial es «Desarrolla y realiza experimentos en el entorno de la ingeniería industrial.» (`V1_12`) y en Ambiental «Desarrollo de experimentos» (`V1_03:162`). La regla nueva es BR-MEJORA-26 y BR-MEJORA-01 recibe un cambio fechado. Los ejemplos del contrato van en JSON con comillas rectas, porque la comprobación de la sección 10 del contrato toma como mensaje sin escenario todo texto entre «» terminado en punto.
- **US-242 (C-243).** El texto «sin las tarjetas de cuadritos que repiten las cifras de la tabla» era falso. La tarjeta trae dos textos que la tabla no tiene: «Le faltaron N alumnos para llegar a la meta.» (`src/servicios/meta.ts:26-32`) y la nota de los alumnos sin evidencia (`meta.ts:49-55`). La historia dice qué retira y adónde van esos dos textos (ver la segunda ronda). Retira US-125, US-128 y US-222 y la parte de P4 de US-221; enmienda US-126 (la nota de los sin evidencia deja la tarjeta), US-127 (sale «P4 y P6 escriben la misma frase») y US-225 (sale la glosa de la lista de tarjetas y queda la de la tabla); y enmienda BR-MEJORA-16 y el cambio del 2026-12-06 de BR-MEJORA-14. Los escenarios usan los encabezados reales de la tabla (`ComoVaSuSeccion.tsx:105-116`), un dato inventado de seis PI y textos literales. La franja provisional se resuelve con J-161 (abajo). El escenario de P6 se reemplaza por «los casos de P6 de `tests/spec015/meta_en_mis_logros.test.tsx` y `e2e/meta_de_la_seccion.spec.ts:323` siguen pasando».
- **US-243 (C-244, C-247, C-248 y parte de C-251).** Lleva la decisión J-160 con la alternativa descartada. Suma el escenario de un solo PI (Química, 6.1): sin lista de pestañas y con el bloque como hoy, para que `e2e/clasificacion_p4.spec.ts` siga pasando sin cambios. Absorbe los escenarios de accesibilidad de C-247 con el nombre literal de la lista, los de guardado de C-248 corregidos por la verificabilidad y la adaptación de los humos y de las pruebas de Vitest que llenan varios PI. Al elegir otra pestaña, P4 llama al guardado pendiente (`salir`) sin esperar la pausa, porque Safari y Firefox de macOS no enfocan un botón con el clic y la salida de foco del campo no siempre ocurre (`AnalisisPorIndicador.tsx:510-511`); sin cambios pendientes no sale ningún PUT. Enmienda la pantalla de US-47 («un bloque por cada PI») y los escenarios de US-148 sobre 375 px, el teclado y los humos.
- **US-244 (C-245).** El estado sale de una función pura que también decide «Guardar declaración» (AD-313 corregida), con cuatro valores, y se suman los escenarios del texto sobre el tope y de la equivalencia entre las pestañas y el botón.

### Faltantes que entran

- **US-245. La guía del profesor y los documentos vivos describen P4 como queda** (lentes de tamaño y de verificabilidad). `docs/capacitacion/guia_ambiental.md:81` describe «una tarjeta por cada PI» con los cuadritos y cita rótulos de `TarjetaDeLaMeta.tsx:68`, y `tests/spec013/guia_del_profesor_ambiental.test.ts:72` coteja esas citas con el código, así que falla al borrar la tarjeta. Precedentes: US-150 de la spec 017 y US-231 de la spec 020.
- **Un solo PI sin pestañas** (verificabilidad) entra como escenario de US-243.
- **El contrato 13.2 y la lista cerrada cambian juntos** (verificabilidad) entra como escenario de US-241.
- **La nota de los alumnos sin evidencia no desaparece de P4** (verificabilidad) depende de C-253 (segunda ronda).

### Lo que queda fuera

- **C-246, «Ir al PI siguiente».** Las pestañas ya cumplen el pedido 4, el botón agrega un manejo de foco propio y conviene decidirlo después de que Claudia o los profesores usen las pestañas.
- **C-249, la lectura de la coordinación por pestañas.** El pedido 4 habla de escribir y del profesor, y la lectura no tiene campos. Entra si Claudia lo pide al ver las pestañas del profesor.
- **C-250, la pestaña inicial en la primera «Pendiente».** Contradice AD-318 y el estado escrito de cada pestaña ya dice dónde falta algo.

## Crítico de arquitectura de la primera ronda

| Decisión | Veredicto | Razón | Alternativa adoptada |
| --- | --- | --- | --- |
| AD-310. `descripcion_pi` solo en la ruta 13, desde `_PLAN` | SE_SOSTIENE | `_PLAN` ya une `abet.pi` y `uq_pi_codigo` es único por versión del catálogo, así que cada carrera recibe su texto | Va en `armar` de la ruta 13 y nunca en `_indicador`; cambio fechado de BR-MEJORA-01 y del contrato 13.2; lista cerrada de 19 a 20 claves; `descripcion_pi?: string \| null` en `IndicadorDeCarga` |
| AD-311. Pestañas propias con el patrón de WAI-ARIA APG y activación automática | SE_SOSTIENE | El Front no tiene pestañas, el MASTER.md prohíbe bibliotecas y con los paneles montados la activación automática no tiene demora | Sin lista de pestañas con un solo PI; `tabIndex=0` en el panel cuyo primer elemento no es enfocable (PI sin registro); `aria-labelledby` del panel hacia el código de la pestaña, sin el estado; el clic llama a `focus()` en la pestaña; la lista se llama «Indicadores de Desempeño (PI) del análisis» |
| AD-312. Paneles ocultos montados con `hidden` | SE_SOSTIENE | El texto vive en el estado de `Edicion`, pero desmontar perdería los `<details>` abiertos, los `id` de `aria-describedby` y la salida de foco del campo; la base de Tailwind 4 trae `[hidden]{display:none !important}` | Toda prueba que escribe en un PI elige antes su pestaña y comprueba `toBeVisible` del panel, porque `getByLabelText` y `fireEvent` actúan sobre un panel oculto y darían un verde falso |
| AD-313. Estado de la pestaña con las condiciones del botón | CAMBIAR | Dos estados no alcanzan: un campo sobre el tope deshabilita el botón para toda la carga y la única señal (el contador en rojo) queda en un panel oculto | `estadoDelPi` en `src/servicios/mejora.ts`, función pura con «Sin dato», «Muy largo», «Pendiente» y «Completo»; el botón se habilita solo si todos los PI con registro están en «Completo», con la misma función; el estado ocupa un ancho fijo para que las pestañas no cambien de renglón al escribir |
| AD-314. Avisos y «Guardar declaración» fuera de los paneles | SE_SOSTIENE | Son de la carga: un borrador, un PUT con versión, un 409 y un reemplazo para todas las pestañas | El rechazo del tope que aparece en la salida de foco no agrega un aviso encima de las pestañas, porque correría la lista entre el `mousedown` y el `mouseup` y el clic se perdería; queda en el estado «Muy largo» y en el contador, con una prueba que pulsa otra pestaña con un campo sobre el tope |
| AD-315. La tarjeta y la leyenda de la rejilla se borran; P6 conserva `meta.ts` | SE_SOSTIENE | Solo `ComoVaSuSeccion.tsx` importa `TarjetaDeLaMeta`; `MisLogros.tsx:7` importa solo `fraseDeAlumnos` | Se borran `TarjetaDeLaMeta.tsx` y las funciones de `meta.ts` que queden sin uso después de la segunda ronda, con sus pruebas; las claves de la meta siguen en el Back porque P6 las usa por la ruta 12 |
| AD-316. Esqueleto de una sola caja | SE_SOSTIENE | Las tres cajas imitaban tres tarjetas que desaparecen | Una caja con el alto de la cabecera y tres filas, con `data-componente="esqueleto-meta"`, `aria-busy` y «Cargando cómo va su sección» sin cambio |
| AD-317. La franja provisional y el aviso de rechazos se quedan | DUDOSA | El aviso de rechazos se sostiene, porque la tabla no dice cuántos alumnos quedaron fuera. La franja choca con «quitar todo esto», y J-152 de la spec 020 ya le quitó la orden «No usar como evidencia oficial.», así que hoy solo informa | J-161: la franja deja de ser un recuadro aparte y su mismo texto pasa a la leyenda de la tabla, sobre la leyenda del semáforo; así «Cómo va su sección» queda con la tabla, sus dos leyendas y el aviso de rechazos cuando lo hay, y lo provisional se sigue viendo (Principio IV de la constitución) |
| AD-318. La pestaña inicial es la primera | SE_SOSTIENE | Es lo previsible y lo que espera la APG | La pestaña elegida vive solo en el estado de React; con `key=carga_id`, llevar el texto a otra carga vuelve a la primera |
| AD-319. La descripción en el panel, bajo el título | SE_SOSTIENE | Las descripciones llegan a 300 caracteres y en la pestaña anularían el ahorro de desplazamiento | Se dibuja solo si la clave trae texto, en un `<p>` |

### Riesgos que la spec convierte en tareas

1. `clasificarTodo` de `e2e/comun.ts:173-193` usa `getByRole("group")`, que excluye lo oculto: en un panel oculto el conteo da 0, la función pasa en silencio y después «Guardar declaración» agota el tiempo. El arreglo va en los ayudantes de `e2e/comun.ts`, que eligen la pestaña de cada PI antes de marcar y escribir, y `data-pi` queda solo en los paneles.
2. `getAllByRole("textbox")` por bloque falla en `tests/spec005/declaracion.test.tsx` para todo PI fuera de la primera pestaña, y `bloque()` y `grupo()` de `tests/spec017/comun.tsx:51-61` necesitan elegir la pestaña.
3. Las capturas de documentación `P4_analisis_por_indicador.png` y `P4_ambiental_provisional.png` muestran solo el primer panel. Se acepta por escrito y la guía lo dice.
4. El 422 de la declaración cuenta los saltos de línea como renglones y el Front no lo predice, así que «Completo» dice solo que los campos están llenos dentro del tope.
5. Solo Chromium corre en Playwright (`playwright.config.ts:41`). El guardado al cambiar de pestaña se prueba con `fireEvent.click`, que no mueve el foco, para cubrir el caso de Safari.

### Errores del contexto que la auditoría encontró

El contexto de los auditores (`notas_spec021/contexto.md`) tenía cuatro afirmaciones falsas, ya corregidas allí. (1) Decía que P6 usa `meta.ts` «que también usa `TarjetaDeLaMeta`», y la relación es al revés: `TarjetaDeLaMeta.tsx:2` importa `meta.ts` y `MisLogros.tsx:7` importa solo `fraseDeAlumnos`. (2) Decía que el R-17 escribe `descripcion_pi`, y `abet_carga/r17.py:165` lee `p.descripcion`; `descripcion_pi` es solo el nombre de un parámetro (`:371`). (3) AD-317 citaba J-152 sin decir que esa decisión le quitó a la franja «No usar como evidencia oficial.». (4) C-04 decía que las tarjetas repiten las cifras de la tabla, y traen dos textos que la tabla no tiene.

## Pedido 5 y segunda ronda

### Input (pedido literal de Jefferson, 2026-12-10, a las 15:10)

Jefferson envía una captura de Production (0.10.1, P4 de la carga 2 con la cuenta de la coordinación) con P4 en la columna de `max-w-3xl` alineada a la izquierda del marco de 1920 px, que dejó el ancho estable de la mañana (PR #96 del Front y PR #117 del Back, fusionado en `develop` a las 15:07 como 52eb9b5), y escribe «colocarlo todo a la izquierda no ayuda, necesito que esté centrado, o de la forma que permita reportar mejor una escritura contrastada por los indicadores otorgados».

El pedido del ancho estable, del mismo día y anterior, decía «veo que cuando entro a cada uno de los paneles el ancho de la página cambia, repáralo por favor» (MEMORIA.md del Front, entrada de d97aa92).

### Candidatas

| Candidata | Contexto | Título | Rol | Prioridad propuesta |
| --- | --- | --- | --- | --- |
| C-252 | C-13 | La columna de lectura va centrada | Profesor y coordinación | P1 |
| C-253 | C-14 | En P4, cada PI se escribe junto a sus cifras, en un split screen desde 1024 px y con un `main` más ancho | Profesor | P1 |

Decisiones para el crítico: AD-320 (columna centrada con `mx-auto` en P1 a P7 y P11), AD-321 (P4 con un `main` más ancho y centrado para el split screen) y AD-322 (las cifras del panel repiten la fila de la tabla, copiadas de la ruta 13).

### Veredictos (Workflow `wf_c46f57f6-d56`, 2026-12-10 15:12 a 15:18)

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Resultado |
| --- | --- | --- | --- | --- |
| C-252 | CORREGIR | PARTIR | CORREGIR | Entra corregida como US-246, con P4 en la misma columna |
| C-253 | PARTIR | PARTIR | CORREGIR | Se parte; las cifras junto a la escritura entran como US-247 y el split screen con un `main` más ancho queda para después |

- **US-246 (C-252).** La necesidad la sostiene para todas las pantallas que no son tableros, porque «colocarlo todo a la izquierda» nombra el cambio global de la mañana y centrar solo P4 haría saltar el título entre P2, P3, P5 y P4, el recorrido principal del profesor. La lente de tamaño pide separar el centrado global y dejarlo a una decisión de Jefferson, porque choca con su pedido del ancho estable. La spec lo resuelve con J-162 (abajo) y se lo informa en el cierre. Correcciones que entran. La traza cita los dos pedidos. El PR #117 ya está en `develop`, y la rama de la 021 lo incorpora antes de enmendar la Clarification del ancho estable y FR-027 de la spec 011. Se enmiendan también las líneas 3, 166, 191, 193, 214 y 220 del `MASTER.md` del Front y `pages/tableros.md:59`. Las tarjetas `max-w-sm` de P1 (`Ingreso.tsx:45`) y P11 (`ActivarCuenta.tsx:33`) se centran con `mx-auto`, porque sin eso la prueba pasaría con la tarjeta pegada al borde izquierdo de la columna centrada. Los márgenes se miden contra la caja de contenido del marco, sin el `md:border-l-8` ni el `px-pagina`, porque medidos contra la ventana difieren en 4 px. El humo `e2e/ancho_estable.spec.ts` compara la cabecera y el menú en las siete pantallas, el título y el `main` dentro de cada grupo (pantallas de lista y tableros) y el centrado de las de lista, y `tests/ancho_estable.test.tsx` exige `mx-auto`.
- **US-247 (parte de C-253).** Las tres lentes coinciden en que copiar la fila entera de la tabla en cada panel vuelve a repetir lo que el pedido 2 quitó, y en que la lista de C-253 no era la fila, porque traía los alumnos sin evidencia y omitía el porcentaje sobre el total. El hallazgo del Back ya escribe el logro y la meta en cada bloque (`AnalisisPorIndicador.tsx:626`). La historia que entra pone bajo la descripción y el hallazgo de cada PI un bloque corto con los niveles 1 a 4, los alumnos que llegan de los calificados, el estado escrito, la frase de los alumnos que le faltaron a la sección y la nota de los alumnos sin evidencia, con las mismas funciones de formato que la fila de la tabla. Así P4 conserva las dos frases de la tarjeta que la tabla no tiene, J-154 («si llegó a la meta y cuántos alumnos le faltaron», pedido de Jefferson del mismo día en la spec 020) y J-156. El rol pasa a «Profesor y coordinación», porque la captura del pedido 5 es de la cuenta de la coordinación y la lectura (`BloqueDeLectura`) recibe el mismo bloque.
- **Lo que queda para después.** El split screen desde 1024 px con un `main` más ancho para P4. Con un `main` de 1152 px centrado, el título de P4 queda 192 px a la izquierda del de P3 y P5 desde unos 1200 px de ventana, cada vez que el profesor sube un export o abre un resultado, y con P4 alineada a la izquierda vuelve la queja del pedido 5. El «o» del pedido acepta el centrado. Vuelve si Jefferson lo pide después de ver P4 centrada con las cifras en cada pestaña. También quedan fuera mover «Análisis por indicador» justo debajo de «Cómo va su sección» y marcar en la tabla la fila del PI elegido, que la lente de necesidad y la de tamaño proponían como alternativas al panel y que el bloque de cifras de US-247 vuelve innecesarias por ahora.

### Faltantes

- **La coordinación lee lo declarado junto a las cifras** (las tres lentes) entra como escenario de US-247.
- **La enmienda escrita del ancho y del centrado** (tamaño y necesidad) entra como escenarios de US-246.
- **El análisis va junto a la tabla** y **la tabla marca el PI que se escribe** quedan fuera (ver arriba).

### Crítico de arquitectura de la segunda ronda

| Decisión | Veredicto | Razón | Alternativa adoptada |
| --- | --- | --- | --- |
| AD-320. Columna centrada con `mx-auto` en P1 a P7 y P11 | CAMBIAR | Deshace el arreglo de la mañana; con `px-pagina` de 16 px y el borde de 8 px, la columna centrada queda a 146 px del borde del contenido a 1100 px y a 556 px a 1920 px, y el título de P8 a P10 sigue en 0. Choca con `MASTER.md:214` y `:220` y con `e2e/ancho_estable.spec.ts:51-55`. Propone centrar el marco entero bajando la cabecera y el contenedor a 1440 px en todas las pantallas | Se mantiene `mx-auto` en la columna (J-162). La alternativa del marco de 1440 px deja el contenido en la izquierda del marco, a 264 px del borde de una ventana de 1920 px con unos 650 px vacíos a su derecha, que es lo que el pedido 5 rechaza, y achica los tableros, que la spec 011 hizo idénticos a Power BI. La cabecera y el menú quedan fijos en todas las pantallas; el título solo se mueve entre una pantalla de lista y un tablero, y la enmienda lo deja escrito con los dos pedidos citados |
| AD-321. P4 con un `main` más ancho y centrado para el split screen | CAMBIAR | Dentro de 768 px no caben dos columnas, pero un `main` más ancho centrado agrega un tercer borde izquierdo y hace saltar el título de P5 a P4 en el recorrido principal; propone un `main` más ancho alineado a la izquierda | Queda para después junto con el split screen. P4 usa la misma columna centrada que las demás pantallas de lista |
| AD-322. Las cifras del panel repiten la fila de la tabla | CAMBIAR | La fila no trae los alumnos sin evidencia; copiar la fila repite el logro y la meta por tercera vez y, si el panel vuelve a escribir el formato, se aparta de la tabla en los casos sin dato; las cifras lejos de la franja provisional se leerían como oficiales | Las celdas de la fila salen a funciones puras compartidas por la tabla y el panel, con una prueba que compara el panel con su fila en los cuatro semáforos y en «Sin dato». El panel muestra los niveles 1 a 4, los que llegan de los calificados y el estado, sin repetir el logro ni la meta del hallazgo, más la frase de los que faltaron y la nota de los sin evidencia, y con `provisional` verdadero empieza con «Resultados provisionales.» |

### Riesgos que la spec convierte en tareas

1. `e2e/ancho_estable.spec.ts` recorre solo los siete botones del menú, así que un salto de P3 o P5 a P4 pasaría. Se suma el recorrido de P5 a P4 a 1100 y 1920 px.
2. `e2e/visual.spec.ts` y `e2e/precarga.spec.ts` toman capturas y miden posiciones de P4 y de las listas, que cambian con el centrado.
3. El panel de cifras a 375 px suma alto a cada pestaña. La lista va en dos columnas cortas de términos y valores y no repite el logro ni la meta.
4. El ancho de la columna depende de `vista.pantalla` en `App.tsx:447`; P4 queda en el mismo grupo que P3 y P5 en todos los estados de la carga.

### Error del contexto que la segunda ronda encontró

El contexto decía que el PR #117 del Back seguía abierto y que el `develop` del Front era 2d9295c. El PR se fusionó a las 15:07 (52eb9b5) y el `develop` del Front es d0d5ed8. La rama `docs/021-p4-tabla-y-pestanas` ya avanzó a 52eb9b5 antes de escribir la spec.

## Decisiones de Jefferson que la spec toma y le informa

| ID | Tema | Valor | Por qué |
| --- | --- | --- | --- |
| J-160 | «viñetas» | Una pestaña por PI | El objetivo declarado es desplazar menos; un acordeón con varios bloques abiertos vuelve a alargar la página |
| J-161 | Franja provisional | Su texto pasa a la leyenda de la tabla, sobre la del semáforo, y deja de ser un recuadro aparte | Respeta «quitar todo esto» y el Principio IV de la constitución («lo provisional se ve») |
| J-162 | Centrado frente al ancho estable | La columna de lectura va centrada en todas las pantallas que no son tableros; la cabecera y el menú quedan fijos | El pedido 5 es posterior; el título solo se mueve al entrar a un tablero, que usa todo el ancho |
