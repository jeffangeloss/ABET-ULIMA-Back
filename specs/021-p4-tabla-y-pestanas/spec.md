# Feature Specification: P4 con la tabla de niveles sola, qué mide cada PI, sus cifras en una pestaña por PI y la columna centrada

**Feature Branch**: `docs/021-p4-tabla-y-pestanas` del Back (spec), con la implementación en `feat/021-p4-tabla-y-pestanas` del Back y del Front después de la aprobación
**Created**: 2026-12-10
**Status**: Propuesta. Se aprueba con el merge del PR de esta rama hacia `develop`, que Jefferson autoriza sin pedir el sí desde el 2026-12-06
**Input**: Jefferson, el 2026-12-10, primero con cuatro capturas de P4 de una sección de Ambiental con los PI 4.1 a 5.3. Sobre el bloque «4.1 · Buena práctica», «Claudia solicita detallar lo que trata el PI que se muestra». Sobre «Cómo va su sección», «quitar todo esto». Sobre la tabla de niveles, «solo dejar esta tabla». Sobre los bloques del análisis, «Cuando muestres para escribir quisiera que estos se muestren como en viñetas, esto mejoraría la experiencia del profesor para que no esté scrolleando mucho si te parece correcto por favor». A las 15:10, con una captura de P4 en Production, «colocarlo todo a la izquierda no ayuda, necesito que esté centrado, o de la forma que permita reportar mejor una escritura contrastada por los indicadores otorgados».




> **Cambio del 2026-12-11, spec 021 (J-181, US-300).** Mirando P4 en Production 0.11.0, Jefferson envía cuatro pedidos. El primero dice «sigo viendo todo el sistema al lado izquierdo, por favor, hay que centrarlo para que se vea bien», y lo cubre J-162. El tercero dice «cuando el profesor va a hacer su análisis por indicador tienes que mencionar de qué trata el indicador por favor, para que el docente recuerde», y lo cubre US-240. El cuarto dice «Se hace muy complicado scrollear hasta abajo, creo que con viñetas o algo podemos hacer más dinámico ese espacio por favor», y lo cubre J-160, una pestaña por PI.
>
> El segundo pedido dice «te dije además que esto lo cambiaras» y «cambiar por esto», con dos capturas. La primera muestra la tarjeta de cuadritos de un PI en «Cómo va su sección» de P4. La segunda muestra las tarjetas con barra de P6, «Ver los logros por SO del curso». Cada una trae el encabezado SO, la línea «4.1 · Sección 410 de 450002 · 90,9 % (10 de 11) · En la meta», la frase de los alumnos, «Instrumento: …», la barra con la marca de la meta, «Meta 80 %» y el reparto por nivel con su barra apilada.
>
> J-181, decisión de Jefferson y enmienda de J-161, responde a ese segundo pedido. «Cómo va su sección» suma, antes de la tabla «Niveles y semáforo por PI», la tarjeta del logro de P6 de cada PI (`TarjetaDelLogro` de `src/componentes/LogroDelPi.tsx` del Front), sin «Sección N de CÓDIGO» en su primera línea, porque toda la página es de una sección. La rejilla de cuadritos no vuelve. La tabla, el aviso de rechazos (antes de la lista de tarjetas), el texto provisional y la leyenda siguen. El esqueleto de carga (`EsqueletoDeComoVa`) reserva tres tarjetas del logro y la caja de la tabla. La celda «% sobre el total» de la tabla escribe «Sin dato» solo sin calificaciones o sin nivel esperado, para dar el mismo porcentaje que la tarjeta de un PI sin meta, y la primera línea de cada tarjeta escribe el estado con el texto de la celda «Estado» de su fila, así que un PI en ámbar dice «Cerca de la meta». Las dos barras llevan `forced-colors:forced-color-adjust-none`.
>
> Los cuatro pedidos del 2026-12-11 son los cambios de esta spec más J-181, así que la spec sale a Production con el Front 0.12.0 y el Back 0.11.1 sin esperar la revisión en la vista previa que pedía AD-326. El PR #103 del Front reúne todo el cambio. La historia nueva es US-300, con FR-208, SC-136, BR-MEJORA-28 y la tarea T283. Donde esta spec dice «la tabla sola» o «solo la tabla» para «Cómo va su sección», vale desde el 2026-12-11 la tarjeta del logro de cada PI antes de la tabla.

> **Cambio del 2026-12-11, por la tarde (J-182 y AD-327, US-240 y US-247).** Mirando P4 en Production 0.12.0, Jefferson escribe «me parece bien que ahora se mencione sobre qué trata, pero no queda muy claro a quien lo lee porque está clasificado por PI y eso está bien, solo que quisiera que hicieras más evidente de lo trata la 4.1, quizá un subtítulo». J-182 responde con un subtítulo en cada panel y en cada bloque de lectura. El rótulo «Qué mide el PI 4.1» va encima de la descripción, y la descripción pasa a 16 px, más grande que el hallazgo, sin otro encabezado.
>
> En la misma pantalla pregunta «por que dice : "Resultados provisionales."? hay alguna regla que hace falta aprobar?». El bloque de cifras escribía ese texto fijo sin el motivo, que la leyenda de la tabla sí escribe. AD-327 hace que el bloque de cifras diga el mismo texto que la leyenda, por ejemplo «Resultados provisionales. Las reglas de la carrera aún no están aprobadas.» con el conjunto en BORRADOR. Los dos cambios salen a Production con el Front 0.12.1 por `hotfix/0.12.1`, y el código del Back no cambia.

## Épica

> **EP-21. El análisis por indicador se escribe con el PI a la vista (propuesta).** P4 «Resultado de la carga» muestra el resultado de la sección y pide al profesor la causa y la acción de cada PI. Hoy «Cómo va su sección» repite el resultado en tarjetas con cuadritos antes de la tabla de niveles, el análisis no dice qué mide cada PI y pone sus bloques uno debajo de otro, que con seis PI miden 4472 px a 1100 px y 5708 px a 375 px (`MASTER.md` del Front), y desde la 0.10.1 la columna de lectura queda pegada al borde izquierdo de una ventana ancha. Esta épica deja «Cómo va su sección» con la tabla, dice qué mide cada PI, pone cada PI en una pestaña con sus cifras junto a los campos y centra la columna, sin cambiar las cifras, el guardado del borrador, la declaración, el R-17 ni el R-18.

Convenciones de esta spec. Los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999. La 410 y la 412 de 450002 son las de las specs 005 y 015, y la 701 de 5643 es la de la spec 008. «La respuesta simulada de seis PI» es un dato inventado nuevo del Front, una carga de Ambiental con los PI 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3, con sus descripciones de `V1_03__cargar_referencia_ambiental.sql`, que comparten las pruebas de Vitest y la API simulada de Playwright. `revision-historias.md` guarda las candidatas, las dos rondas de auditoría y el crítico de arquitectura.

Prefijos e identificadores. La épica es EP-21. Las historias empiezan en US-240, las decisiones de Jefferson en J-160, las del crítico en AD-310, los requisitos en FR-110, los criterios en SC-090, las tareas en T220 y las reglas nuevas de `mejora` en BR-MEJORA-26. La spec no abre rutas, pantallas, tablas ni migraciones. Suma una clave a la ruta 13, crea dos reglas en la spec viva `mejora` y da un cambio fechado a las reglas, historias y escenarios que cambian.

Siglas y términos. Las de las specs 001 a 020 valen aquí. Una pestaña es un control de la lista «Indicadores de Desempeño (PI) del análisis» que muestra el panel de un PI y oculta los demás, según el patrón de pestañas de WAI-ARIA Authoring Practices Guide (APG), la guía de patrones accesibles del W3C. Una pantalla de lista es P1 a P7 o P11, y un tablero es P8, P9 o P10.

> **Cambio del 2026-12-11 (J-181).** Donde esta épica dice que «Cómo va su sección» queda con la tabla, queda con la tarjeta del logro de cada PI y la tabla (US-300).

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| Ruta 13 | Cada indicador suma `descripcion_pi`, el texto de `abet.pi.descripcion` del catálogo de su carrera (US-241) | Las otras 19 claves de cada indicador, la cabecera, la ruta 12, la ruta 14 y el cálculo de cada cifra |
| «Cómo va su sección» | Salen las tarjetas de la meta, la rejilla de cuadritos, su leyenda y el recuadro de la franja provisional; el texto de la franja pasa a la leyenda de la tabla (J-161); el esqueleto pasa a una caja (US-242) | La tabla «Niveles y semáforo por PI», sus columnas, la leyenda del semáforo, el aviso de rechazos y la dependencia de la ruta 13 |
| «Análisis por indicador» | Cada PI va en su pestaña con su estado escrito, su descripción y sus cifras junto a los campos; con un solo PI no hay pestañas (US-240, US-243, US-244 y US-247) | Los rótulos, el hallazgo, las casillas de categorías, el tope por campo, el guardado del borrador, la declaración, el 409, el reemplazo y la lectura de la coordinación bloque por bloque |
| Columna de lectura | Va centrada en las pantallas de lista, P4 incluida, y las tarjetas de P1 y P11 también (US-246) | La cabecera y el menú, que siguen fijos en todas las pantallas, el ancho de 768 px de la columna y los tableros con todo el ancho |
| P6 «Mis logros» | Nada | La frase de los alumnos que faltaron y todo lo demás |
| Documentos | Cambio fechado de BR-MEJORA-01, BR-MEJORA-14 y BR-MEJORA-16, de la Clarification del ancho estable y FR-027 de la spec 011, de los escenarios de la spec 015 que hablan de tarjetas y del contrato 13.2, `frontend.md`, las dos guías y el `MASTER.md` del Front (US-245) | Las decisiones vigentes que esta spec no enmienda |
| Base, vistas, migraciones, R-17 y R-18 | Nada | Todo |

> **Cambio del 2026-12-11 (J-181).** En la fila de «Cómo va su sección», salen la rejilla de cuadritos, su leyenda, el recuadro de la franja y las tarjetas de la meta de la spec 015, y el texto de la franja sigue en la leyenda de la tabla (J-161). Entra antes de la tabla la tarjeta del logro de P6 de cada PI, y el esqueleto reserva tres tarjetas del logro y la caja de la tabla en lugar de una caja (US-300). La tabla conserva sus columnas, salvo la celda «% sobre el total». La fila de P6 «Mis logros» sigue en «Nada», porque P6 conserva «Sección N de CÓDIGO».

## Clarifications

### Session 2026-12-10

- Q: ¿Qué son las «viñetas»? → A: Una pestaña por PI (J-160). Jefferson pide que el profesor «no esté scrolleando mucho», y una lista con viñetas no reduce el desplazamiento. Un acordeón también lo reduce, pero con varios bloques abiertos la página vuelve a crecer, y las pestañas dejan un solo panel a la vista.
- Q: ¿La franja provisional sale con «quitar todo esto»? → A: Sale el recuadro, y su mismo texto pasa a la leyenda de la tabla, encima de la del semáforo (J-161). La captura del pedido 2 la incluye, y el Principio IV de la constitución del Back dice que lo provisional se ve. J-152 de la spec 020 la había dejado sin la orden «No usar como evidencia oficial.», así que hoy solo informa, y en la leyenda sigue informando sin un recuadro aparte.
- Q: ¿El aviso de rechazos sale? → A: No. Sale solo cuando hay filas rechazadas, la tabla no dice cuántos alumnos quedaron fuera de sus cifras, y la revisión no pudo comprobar que estuviera dentro del recuadro de «quitar todo esto».
- Q: ¿Qué pasa con las dos frases de la tarjeta que la tabla no tiene? → A: «Le faltaron N alumnos para llegar a la meta.» y la nota de los alumnos sin evidencia pasan al panel de su PI, junto a los campos (US-247). La primera responde a un pedido de Jefferson del mismo día en la spec 020 (J-154), y la segunda explica por qué el logro y el porcentaje sobre el total difieren (J-156).
- Q: ¿«Centrado» vale para todas las pantallas o solo para P4? → A: Para todas las pantallas de lista (J-162). «Colocarlo todo a la izquierda» nombra el cambio de la 0.10.1, que alineó a la izquierda P1 a P7 y P11 a la vez, y centrar solo P4 haría saltar el título entre Subir, Cargas y el resultado. La cabecera y el menú siguen fijos en todas las pantallas, como pidió el ancho estable de la mañana, y el título solo se mueve al entrar a un tablero, que usa todo el ancho.
- Q: ¿Por qué no hay split screen en P4? → A: Porque necesita un `main` más ancho, y con 1152 px centrados el título de P4 queda 192 px a la izquierda del de Subir y Cargas desde unos 1200 px de ventana, cada vez que el profesor sube un export o abre un resultado. El pedido acepta el centrado («centrado, o de la forma…»), y las cifras de cada PI van en su pestaña, encima de los campos. El split screen queda para después, si Jefferson lo pide al ver P4 centrada.
- Q: ¿La coordinación lee por pestañas? → A: No en esta spec. El pedido 4 habla de escribir y del profesor, y la lectura no tiene campos. La coordinación sí recibe la descripción y las cifras de cada PI en su bloque de lectura (US-240 y US-247).

### Session 2026-12-11

- Q: ¿Vuelven las tarjetas con cuadritos que US-242 quitó? → A: No. J-181 trae a P4 la tarjeta del logro de P6, con su barra, la marca de la meta y el reparto por nivel, y la rejilla de cuadritos no vuelve. Jefferson la pide con dos capturas y las palabras «te dije además que esto lo cambiaras» y «cambiar por esto».
- Q: ¿La tarjeta de P4 lleva «Sección N de CÓDIGO»? → A: No. Toda la página de P4 es de una sección, así que la primera línea queda «5.2 · 54,5 % (6 de 11) · Debajo de la meta». P6 conserva la sección en su primera línea.
- Q: ¿La frase de los alumnos que faltaron queda repetida con el panel de cada PI? → A: La tarjeta y el panel de US-247 usan la misma función `fraseDeAlumnos` del Front, y J-181 no cambia el panel.
- Q: ¿Por qué cambia la celda «% sobre el total» de la tabla? → A: Un PI sin meta pero con calificados sale con el semáforo SIN_DATO, la celda escribía «Sin dato» y la tarjeta ya escribía el porcentaje real. La celda escribe «Sin dato» solo sin calificaciones o sin nivel esperado, los dos casos en que la tarjeta tampoco escribe una cifra, y los dos lugares dan el mismo porcentaje.
- Q: ¿Qué alto reserva el esqueleto? → A: Tres cajas con la forma de la tarjeta del logro y una caja de la tabla. El alto de cada caja de tarjeta no se aleja en 24 px o más del de la tarjeta real de 4.2, la que lleva la frase de los alumnos, a 375 y a 1100 px.
- Q: ¿Qué estado escribe en P4 la tarjeta de un PI en ámbar? → A: «Cerca de la meta», el texto de la celda «Estado» de su fila y de la leyenda del semáforo. La tarjeta de P6 decide el estado con `en_meta`, y en P4 escribía «Debajo de la meta», las palabras que la tabla reserva para el rojo. Lo encontró la revisión externa del mismo día. P6 no tiene semáforo y no cambia.
- Q: ¿El rótulo «Qué mide el PI 4.1» es un encabezado? → A: No. Va en un párrafo, como la descripción, porque el panel conserva un solo encabezado (FR-112) y un encabezado no se usa para dar estilo. Lo distinguen su texto, su gris y la descripción en 16 px debajo (J-182).
- Q: ¿Qué falta aprobar para que los resultados dejen de ser provisionales? → A: La vista `v_r17_por_pi` marca provisional mientras el conjunto de reglas no esté APROBADO o le falte DEFINIR NIVEL_ESPERADO, META_LOGRO o TRATO_SIN_EVIDENCIA. Una consulta de solo lectura en Production del 2026-12-11 da para Ambiental y para Industrial el conjunto «R-2026-BORRADOR» en BORRADOR, con META_LOGRO 0,80 y NIVEL_ESPERADO 3 DEFINIDOS y TRATO_SIN_EVIDENCIA, CORTE_ROJO y CONVERSION_NIVEL_0_1 PENDIENTES. Faltan dos decisiones de la carrera, el trato de los alumnos sin evidencia y la aprobación del conjunto con la instancia que lo aprueba y su fecha. La spec 001 deja escrito que en Neon ningún conjunto se aprueba dentro del MVP, y AD-327 hace que el panel diga el motivo.

## User Scenarios & Testing *(mandatory)*

Las historias salen de las dos rondas de `revision-historias.md`. De las catorce candidatas, C-242, C-247 y C-248 se unen a otras, C-251 se parte en escenarios y tareas, C-253 se parte y su split screen sale, C-246 y C-249 quedan para después y C-250 se refuta, y un faltante agrega las guías y los documentos (US-245), así que quedan ocho.

### US-240: Cada PI dice qué mide junto a su análisis (Priority: P1)

Como profesor que escribe la causa y la acción de un PI, o como coordinadora que las lee, quiero ver qué mide ese PI bajo su título, para que el análisis responda al indicador sin buscar la rúbrica aparte.

**Why this priority**: Es el pedido 1 de Claudia, sobre el bloque «4.1 · Buena práctica». Hoy el bloque muestra solo el código, el tipo y el hallazgo.

**Independent Test**: Vitest abre P4 con la respuesta simulada de la 410 de 450002 con `descripcion_pi` y lee «Contribuye al cumplimiento de tareas y metas del equipo» en un párrafo entre «5.1 · Oportunidad de mejora» y el hallazgo.

**Base**: `abet.pi.descripcion` por `abet.plan_medicion.pi_id`, enviada por la ruta 13 (US-241). `Encabezado` y `BloqueDeLectura` de `src/componentes/AnalisisPorIndicador.tsx` y `IndicadorDeCarga` de `src/servicios/tipos.ts` del Front.

**Pantalla**: P4, «Análisis por indicador», en edición y en lectura.

**Acceptance Scenarios** (`descripcion_del_pi.feature`): bajo el título de cada PI se lee qué mide, antes del hallazgo; un PI sin dato también lo dice; la coordinación lo lee en lo declarado; con un Back anterior el bloque queda como hoy; la descripción más larga cabe a 375 px.

> **Cambio del 2026-12-11 (J-182).** Lo que mide el PI va como subtítulo, en la edición y en la lectura. Encima de la descripción va el rótulo «Qué mide el PI 5.1» en `text-sm`, `font-medium` y `tinta-suave`, como los rótulos de lo declarado, y la descripción pasa a `text-base` (16 px) en `tinta`, más grande que el hallazgo en `text-sm`. El rótulo y la descripción van en párrafos, así que el panel conserva un solo encabezado, y sin descripción no se dibuja el rótulo. Los cuatro escenarios de `descripcion_del_pi.feature` que leen P4 en Vitest suman el rótulo a sus pasos y conservan su título.

---

### US-241: La ruta 13 envía qué mide cada PI (Priority: P1)

Como Front, quiero recibir en cada indicador de la ruta 13 la descripción del PI de su catálogo, para mostrarla sin otra petición.

**Why this priority**: Sin ella US-240 no se puede hacer, porque ninguna ruta envía hoy la descripción.

**Independent Test**: pytest sube la 412 de 450002 y comprueba que el indicador 5.1 de la ruta 13 trae `descripcion_pi` igual a `abet.pi.descripcion` de 5.1 en AMB-2026.

**Base**: `_PLAN` de `app/rutas/resultados.py` suma `p.descripcion AS descripcion_pi`, y solo `armar` de `indicadores_de_la_carga` la pone en el indicador, nunca `_indicador`, que comparten las rutas 12 y 13. `abet.pi.descripcion varchar(300) NOT NULL` y `uq_pi_codigo UNIQUE (catalogo_version_id, codigo)` de `V1_02__crear_catalogo_curricular.sql`. Lista cerrada de `tests/test_api_indicadores.py` y `tests/aceptacion/pasos/test_alumnos_para_la_meta_feature.py`. Regla BR-MEJORA-26.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`descripcion_del_pi.feature`): la ruta 13 trae la descripción de cada PI de su catálogo; la 701 de 5643 trae la de Industrial y no la de Ambiental; la ruta 12 no la suma; la ruta 13 trae solo su lista cerrada de 20 claves, la misma del ejemplo 13.2 del contrato del Front.

---

### US-242: «Cómo va su sección» muestra solo la tabla de niveles (Priority: P1)

Como profesor, quiero que «Cómo va su sección» muestre la tabla de niveles por PI sin las tarjetas de la meta ni sus cuadritos, para leer el resultado de mi sección en un solo lugar.

**Why this priority**: Son los pedidos 2 y 3 («quitar todo esto» y «solo dejar esta tabla»).

**Independent Test**: Vitest abre P4 con la respuesta simulada de seis PI y encuentra la tabla «Niveles y semáforo por PI» con seis filas y ninguna tarjeta, rejilla ni leyenda de los cuadritos.

**Base**: ruta 13, sin cambios. `ComoVaSuSeccion.tsx`, `TarjetaDeLaMeta.tsx` (se borra), `src/servicios/meta.ts` (pierde las funciones que solo usaba la tarjeta) y `EsqueletoDeLaMeta` de `src/pantallas/ResultadoCarga.tsx`. Retira US-125, US-128 y US-222 y la parte de P4 de US-221; enmienda US-126 y US-225 y la ubicación de la frase de P4 en US-127; enmienda BR-MEJORA-14 y BR-MEJORA-16.

**Pantalla**: P4, «Cómo va su sección».

**Acceptance Scenarios** (`tabla_sola.feature`): «Cómo va su sección» muestra solo la tabla y sus leyendas; lo provisional se dice en la leyenda de la tabla; el aviso de rechazos va antes de la tabla; el esqueleto es una sola caja; Mis logros conserva su frase; a 375 y 1100 px la sección no tiene tarjetas y la página no se desplaza a lo ancho.

> **Cambio del 2026-12-11 (J-181, US-300).** «Cómo va su sección» ya no muestra solo la tabla. Suma antes de ella la tarjeta del logro de cada PI, y la rejilla de cuadritos no vuelve. Los escenarios de `tabla_sola.feature` se enmiendan con fecha, y el archivo conserva su nombre. «Cómo va su sección» muestra la barra del logro de cada PI y la tabla con sus leyendas. El esqueleto reserva tres tarjetas del logro y la tabla. La barra del logro de P4 no cambia Mis logros. A 375 y 1100 px dibuja la barra del logro y la página no se desplaza a lo ancho. Los otros dos escenarios siguen como estaban.

---

### US-243: El análisis muestra una pestaña por PI (Priority: P1)

Como profesor, quiero escribir el análisis de un PI a la vez, en una pestaña por PI, para no desplazar la página entre seis bloques largos.

**Why this priority**: Es el pedido 4 («para que no esté scrolleando mucho»).

**Independent Test**: Vitest abre P4 con la respuesta simulada de seis PI y encuentra la lista «Indicadores de Desempeño (PI) del análisis» con seis pestañas, 4.1 elegida y solo su panel visible.

**Base**: ruta 13 (orden de los PI) y ruta 14, sin cambios. `Edicion` de `AnalisisPorIndicador.tsx`, `e2e/comun.ts` y los humos que declaran. Enmienda la pantalla de US-47 de la spec 005 y los escenarios de US-148 de la spec 017 sobre los humos y las 375 px.

**Pantalla**: P4, «Análisis por indicador», en edición.

**Acceptance Scenarios** (`pestanas_por_pi.feature`): con seis PI el análisis abre en la pestaña del primero; elegir otra pestaña muestra su panel y conserva lo escrito; con un solo PI no hay pestañas; las flechas, Inicio y Fin recorren las pestañas; el panel de un PI sin registro recibe el foco; elegir otra pestaña guarda lo escrito sin esperar la pausa; sin cambios no se envía nada; los avisos y «Guardar declaración» se ven con cualquier pestaña; un campo sobre el tope no corre las pestañas; a 375 px las pestañas no desplazan la página; los humos que declaran eligen la pestaña de cada PI.

---

### US-244: Cada pestaña dice si a su PI le falta algo (Priority: P1)

Como profesor, quiero leer en cada pestaña si su PI está completo, para saber qué me falta antes de declarar sin abrir cada pestaña.

**Why this priority**: Con los paneles ocultos, «Guardar declaración» quedaría deshabilitado sin decir en qué PI falta el texto o pasa el tope, porque la región de lo que falta nombra solo las categorías.

**Independent Test**: Vitest deja la acción de 4.2 vacía y lee «4.2 Pendiente» en el nombre de su pestaña, y con la causa de 4.3 un carácter sobre el tope lee «4.3 Muy largo».

**Base**: sin base. `estadoDelPi` de `src/servicios/mejora.ts`, función pura que decide el estado de la pestaña y la habilitación de «Guardar declaración» (AD-313).

**Pantalla**: P4, la lista de pestañas.

**Acceptance Scenarios** (`pestanas_por_pi.feature`): cada pestaña dice el estado de su PI; sin catálogo basta el texto dentro del tope; las pestañas dicen «Completo» si y solo si «Guardar declaración» está habilitado; el estado se lee en el nombre de la pestaña.

---

### US-245: Las guías y los documentos describen P4 como queda (Priority: P2)

Como profesor que se capacita con la guía de su carrera, quiero que la guía describa P4 con la tabla sola, la descripción, las cifras y las pestañas, para no buscar tarjetas y cuadritos que ya no existen.

**Why this priority**: `docs/capacitacion/guia_ambiental.md` describe «una tarjeta por cada PI» con sus cuadritos, y su prueba coteja esas citas con el código, así que falla al borrar la tarjeta. Precedentes: US-150 de la spec 017 y US-231 de la spec 020.

**Independent Test**: Vitest corre el cotejo de la guía de Ambiental contra `src/` y devuelve una lista vacía.

**Base**: `docs/capacitacion/guia_ambiental.md` y `guia_quimica.md`, `docs/01-arquitectura/frontend.md`, `docs/03-api/contrato.md` y `design-system/abet-ulima/MASTER.md` del Front. `tests/spec013/guia_del_profesor_ambiental.test.ts`, `tests/spec017/guias_docentes.test.ts` y `tests/spec020/documentos.test.ts`.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`documentos.feature`): la guía de Ambiental describe P4 como queda; la de Química sigue cierta con un solo PI; los documentos del Front ya no describen las tarjetas de la meta ni la columna a la izquierda.

> **Cambio del 2026-12-11 (J-182 y AD-327).** La guía de Ambiental nombra el subtítulo «Qué mide el PI 4.1» y dice que las cifras de cada pestaña empiezan con el mismo texto provisional que la tabla, y la de Química nombra el subtítulo «Qué mide el PI 6.1». Los dos escenarios de las guías suman esos pasos y conservan su título.

> **Cambio del 2026-12-11 (J-181, US-300).** La guía de Ambiental describe P4 con la barra del logro de cada PI, la tabla, la descripción, las cifras y las pestañas, y sigue sin las palabras «tarjeta» ni «cuadrito» en su apartado de resultado. Se suma el escenario «Los documentos del Front describen la tarjeta del logro de cada PI en P4», con la pieza «Tarjeta del logro» del `MASTER.md`, la fila «Barra» con colores forzados, la fila «Esqueleto» de tres tarjetas y una caja, y la sección 20.2 de `frontend.md`.

---

### US-246: La columna de lectura va centrada (Priority: P1)

Como profesor o coordinadora en una pantalla ancha, quiero el contenido de las pantallas de lista centrado, para no leer pegado al borde izquierdo con media pantalla vacía.

**Why this priority**: Es el pedido 5, sobre P4 en Production 0.10.1, con la columna de 768 px pegada al borde izquierdo de un marco de 1920 px.

**Independent Test**: Playwright abre P2 a 1920 px con la cuenta de la coordinación y mide márgenes iguales, con 1 px de tolerancia, entre el `main` y la caja de contenido del marco.

**Base**: los dos `main` de `src/App.tsx` (P11 y el resto), `Ingreso.tsx` y `ActivarCuenta.tsx` del Front. Enmienda la Clarification del ancho estable y FR-027 de la spec 011, `e2e/ancho_estable.spec.ts` y `tests/ancho_estable.test.tsx` (J-162).

**Pantalla**: P1 a P7 y P11. P8 a P10 no cambian.

**Acceptance Scenarios** (`columna_centrada.feature`): la columna de las pantallas de lista va centrada y la cabecera no se mueve; los tableros siguen con todo el ancho; P4 queda en la misma columna que Cargas; a 375 px nada cambia; el `main` de las pantallas de lista lleva el centrado y el de los tableros no; las tarjetas de ingreso y de activar la cuenta van centradas.

---

### US-247: Cada PI se escribe con sus cifras a la vista (Priority: P1)

Como profesor que escribe la causa y la acción de un PI, o como coordinadora que las lee, quiero ver en el mismo panel los niveles de ese PI, cuántos alumnos llegaron, su estado y cuántos le faltaron a la sección, para contrastar el análisis con lo que el PI obtuvo.

**Why this priority**: Es la segunda parte del pedido 5 («reportar mejor una escritura contrastada por los indicadores otorgados»), y conserva en P4 las dos frases de la tarjeta que la tabla no tiene (J-154 y J-156).

**Independent Test**: Vitest abre P4 con la respuesta simulada de la 412 de 450002, elige la pestaña 5.2 y lee bajo el hallazgo «Le faltaron 3 alumnos para llegar a la meta.» y las mismas cifras que la fila 5.2 de la tabla.

**Base**: claves de la ruta 13, sin cambios salvo `descripcion_pi`. Las celdas de `Fila` de `ComoVaSuSeccion.tsx` salen a funciones puras que comparten la tabla y el panel (AD-322), y el panel usa `fraseDeAlumnos` y `alumnosSinEvidencia` de `src/servicios/meta.ts`.

**Pantalla**: P4, el panel de cada PI en edición y el bloque de cada PI en lectura.

**Acceptance Scenarios** (`cifras_junto_a_la_escritura.feature`): cada panel muestra las cifras de su PI con el mismo texto que su fila; el estado del panel sale del semáforo de la ruta 13; la sección a la que le faltaron alumnos lo dice en el panel; los alumnos sin evidencia se avisan en el panel de su PI; un PI sin dato no inventa cifras; con resultados provisionales el bloque lo dice; la coordinación lee lo declarado junto a las cifras; a 375 px las cifras van sobre los campos sin desplazar la página.

> **Cambio del 2026-12-11 (AD-327).** Con `provisional` verdadero, el bloque de cifras ya no empieza con el texto fijo «Resultados provisionales.», que no decía el motivo. Empieza con el texto de la franja provisional que la leyenda de la tabla ya escribe, `franjaProvisional` de `src/servicios/formato.ts` del Front, en la edición y en la lectura, y con `provisional` falso no escribe nada de lo provisional. El escenario «Con resultados provisionales el bloque de cifras lo dice» pasa a ser el esquema «El bloque de cifras dice si los resultados son provisionales y por qué», con un caso por estado de las reglas.

---

### US-300: «Cómo va su sección» suma la tarjeta del logro de cada PI (Priority: P1)

Como profesor, quiero ver en «Cómo va su sección» la tarjeta del logro de cada PI, la misma de «Mis logros», para leer en una barra con su meta si mi sección llegó y cuántos alumnos le faltaron, sin buscarlo en la tabla.

**Why this priority**: Es el segundo pedido de Jefferson del 2026-12-11, «te dije además que esto lo cambiaras» y «cambiar por esto», con la tarjeta de P6 como modelo. La rejilla de cuadritos salió con US-242 y la tabla sola no dice cuántos alumnos le faltaron a la sección.

**Independent Test**: Vitest abre P4 con la respuesta de la 412 de 450002 con su meta y lee en la tarjeta de 5.2 «5.2 · 54,5 % (6 de 11) · Debajo de la meta», «Le faltaron 3 alumnos para llegar a la meta.» y «Meta 80 %», sin la palabra «Sección». La barra lleva el nombre «Logro 54,5 %, meta 80 %, debajo de la meta».

**Base**: ruta 13, sin cambios. `TarjetaDelLogro` de `src/componentes/LogroDelPi.tsx` (nuevo, la tarjeta que comparten P6 y P4), `ComoVaSuSeccion.tsx`, `MisLogros.tsx` y `EsqueletoDeComoVa` de `src/pantallas/ResultadoCarga.tsx` del Front. Enmienda J-161, US-242, FR-113 y BR-MEJORA-27. Regla BR-MEJORA-28.

**Pantalla**: P4, «Cómo va su sección» y su esqueleto de carga. P6 conserva su línea con «Sección N de CÓDIGO».

**Acceptance Scenarios** (`barra_del_logro.feature`): un PI debajo de la meta dibuja la frase de los alumnos que faltaron, la barra con su meta y una línea sin «Sección». Un PI sin calificaciones o sin meta escribe su texto y no dibuja ninguna barra de 0 %. Un PI sin meta y con alumnos sin evidencia escribe el mismo porcentaje sobre el total en su tarjeta y en la tabla. Las dos barras llevan `forced-colors:forced-color-adjust-none`. P6 conserva «Sección N de CÓDIGO» en la primera línea de cada PI. Un PI en ámbar dice «Cerca de la meta» en su tarjeta, en su barra y en su fila, y P6 sigue diciendo «Debajo de la meta». A 375 y 1100 px el esqueleto reserva el alto de una tarjeta del logro.

---

### Edge Cases

- Una carga con un solo PI (las secciones de 5643 miden solo 6.1) no tiene pestañas, y su bloque lleva la descripción y las cifras como cualquier panel.
- Un PI sin calificaciones o con la meta o el nivel esperado sin definir tiene la pestaña «Sin dato», su panel con el texto vigente de la tabla para ese caso y sin frase de alumnos, y su panel recibe el foco con el tabulador porque no tiene campos.
- Con un Back anterior sin `descripcion_pi`, el panel no muestra el renglón de la descripción. Con un Back anterior sin las cifras de la meta, el panel no escribe la frase de los alumnos que faltaron.
- Una carga RECHAZADA o EN_CURSO no muestra análisis ni pestañas, como hoy.
- «Llevar el texto a la carga N» monta el análisis de la carga nueva, que vuelve a la primera pestaña.
- El 422 de la declaración por renglones del R-17 no se predice en el Front; «Completo» dice solo que los campos están llenos dentro del tope.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-110** Cada indicador de la ruta 13 trae `descripcion_pi`, el texto de `abet.pi.descripcion` del PI de su `abet.plan_medicion`, leído en la misma consulta `_PLAN` y la misma instantánea que las demás cifras. La ruta 12 y la 14 no cambian, y la lista cerrada de cada indicador de la ruta 13 pasa de 19 a 20 claves.
- **FR-111** En el Front, `descripcion_pi` es opcional. Sin la clave, o con un valor nulo o vacío, P4 no dibuja la descripción ni un renglón vacío, y nunca escribe «undefined» ni «null».
- **FR-112** La descripción va en un párrafo entre el título del PI y su hallazgo, en la edición y en la lectura, y el bloque conserva un solo encabezado. Cambio del 2026-12-11 (J-182). La descripción va como subtítulo, con el párrafo del rótulo «Qué mide el PI <código>» encima, el rótulo en `text-sm`, `font-medium` y `tinta-suave` y la descripción en `text-base` y `tinta`. Sin descripción no hay rótulo.
- **FR-113** «Cómo va su sección» contiene, en este orden, el aviso de rechazos cuando lo hay, la tabla «Niveles y semáforo por PI», el texto de la franja provisional cuando `provisional` es verdadero y la leyenda del semáforo. Mientras la ruta 13 responde, un esqueleto de una caja con el alto de la cabecera de la tabla y tres filas anuncia «Cargando cómo va su sección». Cambio del 2026-12-11 (J-181, FR-208). Entre el aviso de rechazos y la tabla va la lista de tarjetas del logro, y el esqueleto reserva tres tarjetas del logro y la caja de la tabla en lugar de una sola caja.
- **FR-114** Con dos PI o más, «Análisis por indicador» en edición es una lista de pestañas con el patrón de WAI-ARIA APG y activación automática. La lista se llama «Indicadores de Desempeño (PI) del análisis», cada pestaña lleva el código del PI y su estado escrito, cada panel se nombra con el código y su pestaña controla su panel. Las flechas, Inicio y Fin mueven la selección y el foco, solo la pestaña elegida entra en el orden del tabulador, la pestaña inicial es la primera y la elegida vive solo en el estado de la pantalla. Con un PI no hay lista y el bloque se dibuja como un panel.
- **FR-115** Los paneles ocultos quedan montados con el atributo `hidden`, con su texto, sus casillas y sus ayudas abiertas. Al elegir otra pestaña, P4 envía el guardado pendiente sin esperar la pausa de 2,5 s, y sin cambios pendientes no envía nada. Un panel cuyo primer elemento no se enfoca recibe `tabIndex=0`.
- **FR-116** Los avisos de error, de rechazo, de conflicto y de reemplazo, la región «Guardando…», el texto de lo que falta clasificar y «Guardar declaración» quedan fuera de los paneles. El rechazo de un campo sobre el tope no agrega un aviso encima de las pestañas; se lee en el estado de la pestaña y en el contador del campo.
- **FR-117** El estado de cada pestaña sale de `estadoDelPi`, función pura que devuelve «Sin dato» si el PI no lleva registro, «Muy largo» si la causa o la acción pasan el tope, «Pendiente» si falta texto o, con catálogo, una categoría en la causa o en la acción, y «Completo» en otro caso. «Guardar declaración» se habilita solo si todos los PI con registro están en «Completo», con la misma función, y el estado ocupa un ancho fijo dentro de la pestaña.
- **FR-118** Bajo el hallazgo, cada panel y cada bloque de lectura muestran una lista de términos y valores con los niveles 1 a 4, los alumnos que obtuvieron el nivel esperado o más de los calificados y el estado escrito, con el mismo texto que las celdas de su fila en la tabla, salidas de las mismas funciones. Después van la frase de los alumnos que le faltaron a la sección (`fraseDeAlumnos`) y la nota de los alumnos sin evidencia (`alumnosSinEvidencia`) cuando corresponden, y con `provisional` verdadero el bloque empieza con «Resultados provisionales.». El panel no repite el logro ni la meta, que ya dice el hallazgo, y no calcula ninguna cifra.
- **FR-119** En P1 a P7 y P11 el `main` lleva `mx-auto max-w-3xl`, y las tarjetas `max-w-sm` de P1 y P11 llevan `mx-auto`. P8 a P10 usan todo el ancho del marco. La cabecera y el contenedor siguen en `mx-auto max-w-[1920px] px-pagina` en todas las pantallas.
- **FR-120** Antes del código reciben un cambio fechado BR-MEJORA-01, BR-MEJORA-14 y BR-MEJORA-16 de la spec viva `mejora`; la Clarification del ancho estable y FR-027 de la spec 011; los escenarios que nombran las tarjetas, la rejilla o la franja como recuadro, en `respuesta_de_la_meta.feature`, `alumnos_que_no_cuentan.feature` y `meta_en_mis_logros.feature` de la spec 015, `respuesta_de_la_meta_sin_excedente.feature`, `leyendas.feature`, `siglas_y_export.feature`, `documentos_y_guardas.feature` y `franja_y_hallazgos.feature` de la spec 020, `semaforo.feature` de la spec 005 e `identidad_visual.feature` de la spec 014, con una nota fechada en US-125 a US-128 de la spec 015 y en US-221, US-222 y US-225 de la spec 020; BR-RESULTADOS-21; y, en el Front, la sección 13.2 de `docs/03-api/contrato.md`, `docs/01-arquitectura/frontend.md`, las dos guías de `docs/capacitacion/` y el `MASTER.md`, con la pieza «Pestañas» y sin la regla que prohíbe centrar la columna.
- **FR-121** Ningún texto nuevo trae un nombre, un correo ni un código de estudiante, y los textos nuevos siguen las señales T01 a T16 de la spec 020.
- **FR-208** «Cómo va su sección» contiene, en este orden, el aviso de rechazos cuando lo hay, la lista «El logro de cada Indicador de Desempeño (PI) frente a la meta», la tabla «Niveles y semáforo por PI», el texto de la franja provisional cuando `provisional` es verdadero y la leyenda del semáforo (J-181). La lista trae una tarjeta del logro por PI en el orden de la ruta 13, y la rejilla de cuadritos y su leyenda no vuelven. Cada tarjeta es `TarjetaDelLogro` sin `seccion`, así que su primera línea no lleva «Sección N de CÓDIGO», y con el `estado` de la celda «Estado» de su fila (`textoDelEstado`), así que su primera línea y el nombre de su barra dicen «Cerca de la meta» en un PI en ámbar. P6 no tiene semáforo y decide el estado con `en_meta`. Trae la frase de `fraseDeAlumnos` cuando corresponde, «Instrumento: …» cuando el PI lo tiene, la barra del logro con su línea de meta y el rótulo «Meta M %», y el reparto por nivel con su barra apilada. Un PI sin calificaciones o con la meta o el nivel esperado sin definir escribe su texto y no dibuja la barra del logro, la línea de la meta ni «0,0 %». La celda «% sobre el total» de la tabla escribe «Sin dato» solo sin calificaciones o sin nivel esperado y, en otro caso, el mismo porcentaje que la tarjeta. La barra del logro y la barra de niveles llevan `forced-colors:forced-color-adjust-none`, y la mini barra de la columna Logro de la tabla no cambia. El esqueleto de carga (`EsqueletoDeComoVa`) reserva tres tarjetas del logro y la caja de la tabla, ocultas al lector de pantalla salvo el aviso «Cargando cómo va su sección». P6 conserva «Sección N de CÓDIGO» con los mismos datos.
- **FR-209** Con `provisional` verdadero, el bloque de cifras de cada PI empieza, en la edición y en la lectura, con el texto de `franjaProvisional` del Front, el mismo de la leyenda de la tabla. Con `provisional` falso no escribe nada de lo provisional (AD-327).

## Success Criteria *(mandatory)*

- **SC-090** Cada escenario de los `.feature` de esta spec tiene su prueba y pasa.
- **SC-091** La suite del Back, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida que den sus corridas de `develop` antes del cambio, más las pruebas nuevas y menos las retiradas que nombra `tasks.md`.
- **SC-092** El R-17 y el R-18 de las cargas de prueba salen iguales, celda por celda.
- **SC-093** Con la respuesta simulada de seis PI, la región «Análisis por indicador» mide a 1100 px menos de la mitad que hoy (4472 px) y a 375 px menos de la mitad que hoy (5708 px).
- **SC-094** Hay capturas de P4 a 375, 1100 y 1920 px con la API simulada y datos inventados, fuera de git.
- **SC-136** Cada escenario de `barra_del_logro.feature` y cada escenario que J-181 enmienda tiene su prueba en el Front y pasa, y a 375 y 1100 px cada caja de tarjeta del esqueleto difiere en menos de 24 px del alto de la tarjeta real de 4.2 (PR #103 del Front).
- **SC-137** Cada escenario que J-182 y AD-327 enmiendan o reemplazan tiene su prueba en el Front y pasa, y cada cambio tiene un mutante que hace fallar al menos una de ellas (hotfix 0.12.1 del Front).

## Decisiones abiertas

| ID | Tema | Valor tras la auditoría | Decide |
| --- | --- | --- | --- |
| J-160 | «viñetas» | Una pestaña por PI; el acordeón se descarta porque con varios bloques abiertos la página vuelve a crecer | Jefferson |
| J-161 | Franja provisional | El recuadro sale y su texto pasa a la leyenda de la tabla, sobre la del semáforo | Jefferson |
| J-162 | Centrado frente al ancho estable | La columna va centrada en las pantallas de lista, P4 incluida; la cabecera y el menú quedan fijos, y el título se mueve solo al entrar a un tablero | Jefferson |
| J-181 | Tarjeta del logro en «Cómo va su sección» | Enmienda de J-161 del 2026-12-11. Antes de la tabla va la tarjeta del logro de P6 de cada PI, sin «Sección N de CÓDIGO» en su primera línea, y la rejilla de cuadritos no vuelve. La tabla, el aviso de rechazos, el texto provisional y la leyenda siguen. El esqueleto reserva tres tarjetas y la caja de la tabla. La celda «% sobre el total» escribe «Sin dato» solo sin calificaciones o sin nivel esperado, y la tarjeta escribe el estado de su fila, así que un PI en ámbar dice «Cerca de la meta». Las dos barras llevan `forced-colors:forced-color-adjust-none` | Jefferson |
| J-182 | Subtítulo de lo que mide el PI | Enmienda de US-240 y FR-112 del 2026-12-11. El rótulo «Qué mide el PI <código>» va encima de la descripción, y la descripción pasa a 16 px, en párrafos y con un solo encabezado | Jefferson |
| AD-310 | `descripcion_pi` | Solo en la ruta 13, desde `_PLAN` y en `armar`, nunca en `_indicador` | Equipo |
| AD-311 | Pestañas | HTML y Tailwind propios (J-24), patrón de WAI-ARIA APG con activación automática; sin lista con un solo PI; el clic llama a `focus()` en la pestaña para Safari | Equipo |
| AD-312 | Paneles ocultos | Montados con `hidden`; toda prueba que escribe en un PI elige antes su pestaña y comprueba que su panel es visible | Equipo |
| AD-313 | Estado de la pestaña | `estadoDelPi` con cuatro valores, la misma función que habilita «Guardar declaración» | Equipo |
| AD-314 | Avisos | Fuera de los paneles; el tope se lee en la pestaña y en el contador, sin un aviso nuevo encima de la lista | Equipo |
| AD-315 | Tarjeta de la meta | Se borran `TarjetaDeLaMeta.tsx` y las funciones de `meta.ts` que solo usaba; quedan `fraseDeAlumnos`, `alumnosSinEvidencia` y `avisosDeRechazos` | Equipo |
| AD-316 | Esqueleto | Una caja con el alto de la cabecera de la tabla y tres filas | Equipo |
| AD-318 | Pestaña inicial | La primera | Equipo |
| AD-319 | Descripción | En el panel, bajo el título; la pestaña lleva solo el código y el estado | Equipo |
| AD-320 | Columna centrada | `mx-auto` en el `main` de las pantallas de lista y en las tarjetas de P1 y P11 | Equipo |
| AD-322 | Cifras del panel | Funciones de celda compartidas con la tabla; sin el logro ni la meta, que dice el hallazgo | Equipo |
| AD-327 | Motivo de lo provisional en el panel | Enmienda de US-247 y AD-322 del 2026-12-11. El bloque de cifras escribe el texto de `franjaProvisional`, el de la leyenda de la tabla, en lugar de «Resultados provisionales.» solo | Equipo |

AD-317 se reemplaza por J-161 y AD-321 queda para después con el split screen. Desde el 2026-12-11, J-181 enmienda J-161 en lo de la tabla sola, y J-161 sigue vigente en el texto provisional bajo la tabla. Desde la tarde del mismo día, AD-327 enmienda AD-322 en el texto con que empieza el bloque de cifras.
