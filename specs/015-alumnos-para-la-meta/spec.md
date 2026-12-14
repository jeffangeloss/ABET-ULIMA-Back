# Feature Specification: Cuántos alumnos le faltaron a la sección para la meta

**Feature Branch**: `docs/015-alumnos-para-la-meta` del Back (spec, sin push), con la implementación en `feat/015-alumnos-para-la-meta` del Back y del Front después de la aprobación
**Created**: 2026-12-05
**Status**: Aprobada por Jefferson en el chat el 2026-12-05 («Apruebo la spec 015»), con J-95 a J-100 en el valor de la tabla de decisiones. `develop` sigue congelada hasta el 12-12-2026 (J-56 y J-81), así que nada de esta spec se fusiona antes sin su permiso
**Input**: Jefferson, el 2026-12-05, después de ver el tablero de Power BI de Stefanny Montaño. «los diagramas si permiten entender mejor los repores, ayudan mucho, el pbi de stefanny es valioso» y «quizá era buscar la forma de cómo mostrarle al profesor algo que el propiamente debería ver para que le ayude a entender cómo son los resultados de su sección que ha subido, por eso entender el PBI que hizo Stefanny». A la pregunta de qué quiere saber primero el profesor, responde «si llegó a la meta y cuántos alumnos le faltaron». Ante las filas rechazadas pide «que vea un aviso de que faltan esos alumnos», elige «la segunda, también en mis logros por SO» y, sobre el dibujo de un cuadrito por alumno, «Entra ahora»

## Épica

> **EP-15. La respuesta de la meta para el profesor (propuesta).** El profesor que sube su export ve hoy su resultado al final de P4 «Resultado de la carga», en una tabla de niveles con porcentajes, después de los rechazos y de la constancia. Esta épica le responde arriba, en una frase por indicador de desempeño (performance indicator, PI), si su sección llegó a la meta y cuántos alumnos le faltaron o por cuántos la pasó, con un cuadrito por alumno, un aviso de los alumnos que no entran en el resultado y la misma frase en P6 «Mis logros por SO». Las cifras salen del Back con la regla del R-17, sin comparar al profesor con otros ni mostrarle el curso.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999. Las cifras de la 412 y de la 410 de 450002 salen de los exports de `tests/datos_inventados/` y de los escenarios vigentes de las specs 004 y 005, y las de la 701 de 5643 de `e2e/api_simulada.ts` del Front. `revision-historias.md` recalcula cada una.

Prefijos e identificadores. La épica continúa la numeración (EP-15). Las historias siguen desde US-124, porque la spec 014 llega a US-123. Las decisiones de Jefferson siguen desde J-95, porque `develop` llega a J-94, y las del crítico son AD-159 a AD-169. La spec no abre decisiones de la carrera ni rutas, pantallas o migraciones nuevas. Las reglas nuevas de las specs vivas serán BR-RESULTADOS-20 y siguientes y BR-MEJORA-15 y siguientes, porque la rama de la spec 011 reserva BR-RESULTADOS-16 a BR-RESULTADOS-19.

Siglas y términos. Las de las specs 001 a 014 valen aquí. Calificado es el alumno con nivel en el PI, y sin evidencia el que tiene la celda del PI vacía. La meta es META_LOGRO del conjunto de reglas en porcentaje, y llegar a la meta es `en_meta` verdadero, la misma regla del R-17 (BR-RESULTADOS-06). Las pautas de accesibilidad para el contenido web (Web Content Accessibility Guidelines, WCAG) 2.2 fijan el contraste.

Los escenarios viven en `specs/015-alumnos-para-la-meta/aceptacion/`, en español (`# language: es`), en cuatro archivos. `alumnos_para_la_meta.feature` contiene US-124, `respuesta_de_la_meta.feature` US-125 y US-128, `alumnos_que_no_cuentan.feature` US-126 y `meta_en_mis_logros.feature` US-127. Suman 41 escenarios, 13 en pytest-bdd, 26 delegados a Vitest y 2 a Playwright. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `abet_carga/resultados.py` | Una función pura nueva junto a `en_meta()` que da los alumnos que pide la meta | `en_meta()`, `semaforo()`, `redactar_hallazgo()` y `cifra()` |
| `_indicador()` de `app/rutas/resultados.py` (rutas 12 y 13) | Tres claves enteras por indicador, `alumnos_para_la_meta`, `faltan_para_la_meta` y `pasa_la_meta_por` | Las claves vigentes, el alcance, la instantánea y el orden |
| Cabecera de la ruta 13 | Dos claves enteras por carga, `alumnos_rechazados_por_nota` y `filas_rechazadas_por_codigo`, leídas de `abet.rechazo_fila` | La ruta 7 de la carga y sus rechazos |
| P4 «Resultado de la carga» | «Cómo va su sección» sube antes de «Rechazos», abre con la leyenda, el aviso y una tarjeta por PI, y depende solo de la ruta 13 | La tabla de niveles, su semáforo, su leyenda, los rechazos, la constancia, el análisis por indicador y el R-17 |
| P6 «Mis logros por SO» | Una frase de alumnos por PI en un elemento propio | La línea de cada PI, su barra, sus niveles y «Ver la carga de la sección N de A» |
| Base, vista, migraciones, R-17, P2, P5, P7 y P8 | Nada | `abet.v_r17_por_pi` y el libro del R-17 dan lo mismo |

## Clarifications

### Session 2026-12-05

- Q: ¿Qué quiere saber primero el profesor al subir su export? → A: «si llegó a la meta y cuántos alumnos le faltaron» (Jefferson). La tarjeta responde las dos cosas por PI y, cuando la sección llega, dice por cuántos alumnos pasó la meta o que llegó justo.

> **Cambio del 2026-12-10, spec 020 (primera pregunta de Clarifications, J-154).** La tarjeta responde las dos cosas, y la frase de alumnos solo dice cuántos alumnos le faltaron a la sección que no llega. Ya no dice por cuántos alumnos pasó la meta ni que llegó justo, porque «Llegó a la meta de M %» ya dice que llegó.
- Q: ¿Qué ve el profesor cuando hay filas rechazadas? → A: «que vea un aviso de que faltan esos alumnos» (Jefferson). El aviso va una sola vez, antes de las tarjetas. La propuesta de sumar al mismo aviso a los alumnos sin evidencia no recibe objeción, y su texto va en la tarjeta de su PI.
- Q: ¿La frase va solo en P4 o también en P6? → A: «la segunda, también en mis logros por SO» (Jefferson), entre «Solo en «Resultado de la carga»» y «También en «Mis logros por SO»».
- Q: ¿El dibujo de un cuadrito por alumno entra ahora o después? → A: «Entra ahora» (Jefferson), aunque dos lentes lo mueven a después. La lente de necesidad no pesa la primera frase del pedido, que pide diagramas, y el boceto que Jefferson ve ya trae el dibujo.
- Q: ¿Por qué no entran el promedio de calificación y el histórico del tablero de Stefanny? → A: Jefferson pide la meta y los alumnos que faltaron, y el histórico de una sección no tiene datos de dos periodos. Quedan para después (C-15 y C-16), el histórico junto con la spec 011.
- Q: ¿Por qué una fila rechazada por el código no es un alumno que falta? → A: Una fila vacía entre datos también da CODIGO_VACIO, y un código repetido es la segunda aparición de un alumno que ya entró. Las filas rechazadas por la nota sí tienen un código válido y único, así que el aviso las cuenta como alumnos y nombra las otras como filas (J-95).

## User Scenarios & Testing *(mandatory)*

### US-124: Cuántos alumnos pide la meta en cada indicador (Priority: P1)

Como profesor que acaba de subir su export, quiero que el sistema diga cuántos alumnos pedía la meta, cuántos le faltaron a mi sección y por cuántos la pasó, calculados como el R-17, para entender la distancia a la meta en personas y no solo en un porcentaje.

**Why this priority**: Sin estas cifras ni la tarjeta ni P6 tienen qué escribir, y calcularlas en el Front repetiría la regla de la meta con otro redondeo. Es la única historia del Back y las demás la usan.

**Independent Test**: con la 412 de 450002 publicada, la ruta 13 da para 5.1, 5.2 y 5.3 `alumnos_para_la_meta` 9, con `faltan_para_la_meta` 0, 3 y 0 y `pasa_la_meta_por` 0, 0 y 1, y la ruta 12 da lo mismo.

**Base**: `abet.v_r17_por_pi` (`pct_logro_sobre_calificados`, `meta_logro_pct`, `n_esperado_o_superior`, `n_total`, `n_sin_evidencia`), sin cambios. `abet_carga/resultados.py` (`en_meta()` y la función nueva), `_indicador()` de `app/rutas/resultados.py`, BR-RESULTADOS-06 y BR-RESULTADOS-09.

**Pantalla**: ninguna. Las rutas 12 y 13.

**Acceptance Scenarios** (`alumnos_para_la_meta.feature`): la 412 trae cuántos pide la meta, cuántos faltan y por cuántos la pasa; las rutas 12 y 13 dan lo mismo; otro nivel esperado y otra meta salen del conjunto de reglas; el redondeo es el del R-17 (66,7 % de 3 pide 2, 81,3 % de 16 pide 13); la meta de 0 % pide 0; la cifra coincide con la meta que decide PostgreSQL en todas las combinaciones; un PI sin calificaciones trae nulos; la meta sin definir trae nulos; la lista cerrada de claves suma solo las tres nuevas.

---

### US-125: La respuesta de la meta arriba del resultado de la carga (Priority: P1)

Como profesor que acaba de subir su export, quiero leer arriba del resultado, en una tarjeta por PI, si mi sección llegó a la meta y cuántos alumnos le faltaron o por cuántos la pasó, para entender mi resultado sin bajar hasta el final de la página.

**Why this priority**: Es la respuesta literal de Jefferson a qué quiere saber primero el profesor, en la página a la que llega después de subir el export.

**Independent Test**: Vitest abre P4 con la respuesta simulada de la 412 y encuentra en la tarjeta de 5.2 «No llegó a la meta de 80 %», «6 de 11 alumnos en nivel 3 o más (54,5 %).» y «Le faltaron 3 alumnos: la meta pedía 9.», antes de «Rechazos».

**Base**: ninguna tabla. La ruta 13, `src/pantallas/ResultadoCarga.tsx`, `src/componentes/ComoVaSuSeccion.tsx` y una función pura de `src/servicios/` del Front.

**Pantalla**: P4 «Resultado de la carga», a 1100 y 375 px.

**Acceptance Scenarios** (`respuesta_de_la_meta.feature`): «Cómo va su sección» va antes de los rechazos y abre con una tarjeta por PI; cada tarjeta de la 412 dice si llegó y cuántos alumnos le faltaron o le sobraron; el singular; otro nivel esperado y otra meta; un PI en ámbar; un PI sin calificaciones; un Back anterior sin las claves; las tarjetas dependen solo de la ruta 13 y reservan su lugar; una carga no publicada no muestra tarjetas; las tarjetas hablan solo de la sección y en orden de SO y PI, con una sola franja provisional; la coordinación ve lo mismo; a 375 px cabe sin desplazar la página a lo ancho.

> **Cambio del 2026-12-10, spec 021 (US-242, J-161).** Las tarjetas de la meta salen de P4, y «Cómo va su sección» queda con el aviso de rechazos, la tabla de niveles, el texto provisional y la leyenda del semáforo. De esta historia sigue vigente solo el orden de la sección antes de «Rechazos» y de la constancia, con el escenario ««Cómo va su sección» va antes de los rechazos y abre con la tabla de niveles». La frase de alumnos pasa al panel de cada PI del análisis (US-247 de la spec 021).

> **Cambio del 2026-12-11, spec 021 (J-181, US-300).** P4 vuelve a dibujar una tarjeta por PI en «Cómo va su sección», pero es la tarjeta del logro de P6, con su barra y sin «Sección N de CÓDIGO». Las tarjetas de la meta y su rejilla de cuadritos siguen retiradas. El escenario del orden de la sección pasa a llamarse ««Cómo va su sección» va antes de los rechazos y abre con la barra del logro de cada PI», y la nota anterior lo nombra con su título de entonces, «… abre con la tabla de niveles».

---

### US-126: El aviso de los alumnos que no entran en el resultado (Priority: P1)

Como profesor cuya carga tuvo filas rechazadas o alumnos sin nota, quiero un aviso que diga cuántos alumnos no entran en el resultado, para no leer «le faltaron 3 alumnos» como definitivo.

**Why this priority**: Es el pedido literal de Jefferson para las filas rechazadas. En la 701 de la demostración, 12 de 34 filas quedan fuera, y sin el aviso la tarjeta diría «Le faltó 1 alumno» sobre 22 de 34.

**Independent Test**: con `export_inventado_410_sin_nivel.xlsx` publicado (hasta el 2026-12-13, `export_inventado_410_con_error.xlsx`, que desde el 2026-12-14 deja la carga RECHAZADA), la ruta 13 trae `alumnos_rechazados_por_nota` 1 y `filas_rechazadas_por_codigo` 0, y Vitest encuentra en P4 «Falta 1 alumno en este resultado, porque su fila se rechazó por la nota. Está en «Rechazos».» una sola vez.

**Base**: `abet.rechazo_fila` (`carga_id`, `fila_origen`, `motivo`, `efecto`) y `sin_evidencia` de `abet.v_r17_por_pi`. La cabecera de la ruta 13 y P4.

**Pantalla**: P4 «Resultado de la carga».

**Acceptance Scenarios** (`alumnos_que_no_cuentan.feature`): la cabecera cuenta los alumnos rechazados por la nota y las filas rechazadas por el código en cuatro exports; el duplicado de un alumno rechazado por la nota cuenta uno y uno; la cabecera trae solo su lista cerrada de claves; la carga que reemplaza a la del error ya no trae rechazados; la 701 avisa una sola vez 12 alumnos; el singular; una fila rechazada por el código se avisa como fila; sin rechazos no hay aviso; los sin evidencia se avisan en la tarjeta de su PI; la coordinación lee el aviso sin una orden dirigida al profesor.

> **Cambio del 2026-12-10, spec 021 (US-242 y US-247).** El aviso de rechazos va antes de la tabla de niveles, y la nota de los alumnos sin evidencia pasa de la tarjeta al panel de su PI en «Análisis por indicador». El escenario «Los alumnos sin evidencia se avisan en la tarjeta de su PI» se retira, y lo reemplaza «Los alumnos sin evidencia se avisan en el panel de su PI» de la spec 021.

---

### US-127: La misma frase de la meta en Mis logros por SO (Priority: P2)

Como profesor que vuelve a ver sus resultados en «Mis logros por SO», quiero leer ahí la misma frase de alumnos que en el resultado de la carga, para que ninguna página contradiga a la otra.

**Why this priority**: Jefferson la pide de forma expresa, pero el profesor la ve primero en P4, que la trae con US-125.

**Independent Test**: Vitest abre P6 con la respuesta simulada de la 412 y encuentra, debajo de «5.2 · Sección 412 de 450002 · 54,5 % (6 de 11) · Debajo de la meta», el texto «Le faltaron 3 alumnos: la meta pedía 9.» en un elemento propio.

**Base**: ninguna tabla. La ruta 12, `src/pantallas/MisLogros.tsx` y la misma función de US-125.

**Pantalla**: P6 «Mis logros por SO».

**Acceptance Scenarios** (`meta_en_mis_logros.feature`): cada PI de la 412 lleva su frase debajo de su línea vigente; P4 y P6 escriben la misma frase; un Back anterior deja P6 como antes; lo que no se mide no lleva frase; la coordinación ve la frase sin un orden por resultado.

> **Cambio del 2026-12-10, spec 021 (US-247).** La frase de alumnos de P4 pasa de la tarjeta al panel de cada PI del análisis, con la misma función, así que P4 y P6 siguen escribiendo la misma frase.

---

### US-128: Un cuadrito por alumno con la meta marcada (Priority: P2)

Como profesor, quiero ver en cada tarjeta un cuadrito por alumno calificado, lleno si llegó al nivel esperado, con borde doble si le faltó para la meta y vacío si no llegó, con la meta marcada, para contar a simple vista cuántos alumnos le faltaron.

**Why this priority**: Jefferson lo decide el 2026-12-05 («Entra ahora»), porque los diagramas del tablero le ayudan a entender, aunque la frase de US-125 ya responde la pregunta.

**Independent Test**: Vitest abre P4 con la 412 y cuenta en la tarjeta de 5.2 11 cuadritos, 6 llenos, 3 con borde doble y 2 vacíos, con el borde grueso de la meta en el noveno y `aria-hidden` en el dibujo.

**Base**: ninguna tabla. Las cifras de US-124 y el componente de la tarjeta de US-125.

**Pantalla**: P4 «Resultado de la carga».

**Acceptance Scenarios** (`respuesta_de_la_meta.feature`): cada tarjeta de la 412 dibuja un cuadrito por alumno con la meta marcada; la 701 dibuja 22 cuadritos en tres filas; la leyenda dice con texto qué significa cada cuadrito; sin cifras o con más de 60 calificados no hay dibujo y la frase sigue; con colores forzados los cuadritos se distinguen y sus marcas llegan a 3 a 1.

> **Cambio del 2026-12-10, spec 021 (US-242).** La rejilla de cuadritos y su leyenda salen de P4 con las tarjetas, y la historia queda retirada con sus escenarios.

---

### Edge Cases

- Una meta con decimales, como 66,7 % o 81,3 %. La función usa el redondeo de `numeric` de la vista, y la prueba de US-124 compara con PostgreSQL.
- Un indicador que llega justo a la meta. `faltan_para_la_meta` y `pasa_la_meta_por` valen 0 y la tarjeta dice «Llegó justo».

> **Cambio del 2026-12-10, spec 020 (borde «llega justo», J-154).** Un indicador que llega justo a la meta es un indicador que llega, y la tarjeta dice «Llegó a la meta de M %» sin frase de alumnos. Antes `faltan_para_la_meta` y `pasa_la_meta_por` valían 0 y la tarjeta decía «Llegó justo».
- Un PI sin calificaciones o un conjunto sin META_LOGRO o sin NIVEL_ESPERADO definidos. Las tres cifras son nulas y la tarjeta escribe el texto vigente de ese caso, sin frase ni dibujo.
- Un Back anterior a esta spec. La tarjeta y P6 no escriben la frase, y P4 muestra la tabla como antes.
- Más de 60 calificados en un PI. La tarjeta escribe la frase y no dibuja cuadritos (J-100).
- Una carga con filas rechazadas por la nota y por el código a la vez. El aviso dice primero los alumnos y después las filas.
- TRATO_SIN_EVIDENCIA sigue PENDIENTE. El texto de los sin evidencia dice que no entran en el porcentaje de la tarjeta, cierto con cualquier trato, y nunca que «no cuentan».
- La ruta 14 del análisis falla. Las tarjetas y la tabla se ven igual, porque dependen solo de la ruta 13.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** Una función pura de `abet_carga/resultados.py` da `alumnos_para_la_meta` como el menor entero n entre 0 y los calificados cuyo `ROUND(100 × n / calificados, 1)` llega a la meta, con `Decimal` y el redondeo de la mitad hacia arriba, igual que `numeric` en PostgreSQL. La meta entra como el `Decimal` de la vista, nunca como el `float` de `cifra()` (J-96).
- **FR-002** `faltan_para_la_meta` es el mayor entre 0 y `alumnos_para_la_meta − logrados`, y `pasa_la_meta_por` el mayor entre 0 y `logrados − alumnos_para_la_meta`. Las tres claves son nulas si y solo si `en_meta` es nulo (J-96).
- **FR-003** `_indicador()` suma las tres claves, así que llegan a la vez a la ruta 12 y a la ruta 13, como enteros JSON. La lista cerrada de BR-RESULTADOS-09 y las secciones 12.2 y 13.2 del contrato del Front reciben un cambio fechado.
- **FR-004** La cabecera de la ruta 13 suma `alumnos_rechazados_por_nota` y `filas_rechazadas_por_codigo`, contadas con `COUNT(DISTINCT fila_origen)` sobre `abet.rechazo_fila` de la carga con efecto RECHAZA_FILA, la primera con motivo NIVEL_FUERA_DE_ESCALA o NIVEL_NO_NUMERICO y la segunda con CODIGO_VACIO, CODIGO_INVALIDO o CODIGO_DUPLICADO, en la misma instantánea READ ONLY y REPEATABLE READ de la ruta (J-95).
- **FR-005** Ninguna clave nueva lleva un número de fila, un código, un nombre o un correo, y la ruta 13 sigue sin leer `abet.estudiante` ni `abet.archivo_origen` (Principio II y BR-CARGA-17).
- **FR-006** En P4, «Cómo va su sección» va antes de «Rechazos» y de la constancia, y dentro de ella van la franja provisional, la leyenda del dibujo, el aviso de rechazos, las tarjetas en el orden de la ruta 13 y la tabla de niveles con su leyenda (J-97).
- **FR-007** «Cómo va su sección» depende solo de la ruta 13, con su propio estado de carga y de error, y mientras espera reserva el alto de las tarjetas con un esqueleto que anuncia «Cargando cómo va su sección». El análisis por indicador conserva su espera y su error de la ruta 14 (J-97).
- **FR-008** Cada tarjeta escribe el estado, «Llegó a la meta de M %» si `en_meta` es verdadero o «No llegó a la meta de M %» si es falso, la cifra «L de C alumnos en nivel N o más (P).», con N tomado de `nivel_esperado`, y la frase de alumnos, «Le faltó 1 alumno: la meta pedía A.», «Le faltaron F alumnos: la meta pedía A.», «Pasó la meta por S alumno(s): la meta pedía A.» o «Llegó justo: la meta pedía A y llegaron L.», todos propuestos (J-98).

> **Cambio del 2026-12-10, spec 020 (FR-008, J-98 y J-154).** La frase de alumnos es «Le faltó 1 alumno para llegar a la meta.» o «Le faltaron F alumnos para llegar a la meta.», y solo la escribe la tarjeta de una sección que no llega. Antes eran «Le faltó 1 alumno: la meta pedía A.», «Le faltaron F alumnos: la meta pedía A.», «Pasó la meta por S alumno(s): la meta pedía A.» y «Llegó justo: la meta pedía A y llegaron L.».
- **FR-009** La frase sale de una función pura del Front que recibe las cifras del Back sin compararlas ni redondearlas, con singular y plural, y la usan P4 y P6. Si falta una de las tres claves, la función no devuelve frase (J-98).

> **Cambio del 2026-12-10, spec 020 (FR-009, J-154).** La función devuelve una frase solo cuando a la sección le faltan alumnos, y no devuelve frase cuando la sección llega a la meta ni cuando falta una de las tres claves. Escribe el singular y el plural con la unidad «alumno» o «alumnos».
- **FR-010** Un PI sin calificaciones o con la meta o el nivel esperado sin definir escribe en la tarjeta el texto vigente de la tabla de niveles para ese caso, sin frase ni dibujo, y nunca un 0,0 %.
- **FR-011** El aviso de rechazos va una sola vez, antes de las tarjetas. Dice «Faltan R alumnos en este resultado, porque sus filas se rechazaron por la nota. Están en «Rechazos».» o su singular, y «K filas se rechazaron por el código del alumno y no entran en este resultado. Están en «Rechazos».» o su singular, sin una orden dirigida al profesor y sin repetir «Reemplazar carga» (J-99).

> **Cambio del 2026-12-10, spec 020 (FR-011, J-150).** El aviso dice «Faltan R alumnos en este resultado, porque sus filas se rechazaron por el nivel. Están en «Rechazos».» o «Falta 1 alumno en este resultado, porque su fila se rechazó por el nivel. Está en «Rechazos».». El aviso de las filas rechazadas por el código no cambia. Antes decía «por la nota».
- **FR-012** La tarjeta de un PI con alumnos sin evidencia dice «E alumnos sin evidencia en este PI no entran en este porcentaje.» o su singular (J-99).

> **Cambio del 2026-12-10, spec 020 (FR-012, J-156).** La tarjeta dice «E alumnos sin evidencia en este PI no han sido considerados en este porcentaje.» o «1 alumno sin evidencia en este PI no ha sido considerado en este porcentaje.». Antes decía «E alumnos sin evidencia en este PI no entran en este porcentaje.» o su singular.
- **FR-013** En P6, cada PI con las tres cifras suma la frase de FR-009 en un elemento propio, después de su línea vigente, que no cambia. P6 no trae el aviso de rechazos.

> **Cambio del 2026-12-10, spec 020 (FR-013, J-154).** En P6, solo el PI que no llega a la meta suma la frase de FR-009, en un elemento propio y después de su línea vigente. El PI que llega no lleva frase. Antes todo PI con las tres cifras la sumaba.
- **FR-014** El dibujo de cada tarjeta es una rejilla de HTML y Tailwind de 10 cuadritos por fila, uno por calificado, con `aria-hidden`. Los primeros `logrados` van llenos con el token `dato`, los siguientes `faltan_para_la_meta` con borde doble del mismo token y el resto vacíos con borde `borde-campo`. El cuadrito número `alumnos_para_la_meta` lleva el borde derecho grueso de la meta. Con más de 60 calificados o sin las tres cifras no hay dibujo (J-100).
- **FR-015** Una leyenda visible, una vez antes de las tarjetas, dice con texto qué significa cada cuadrito y la marca de la meta. Cada estado se distingue por su borde o su relleno, sin depender del color, también con colores forzados.
- **FR-016** Ninguna tarjeta ni frase trae cifras del curso, de otras secciones o de otros profesores, ni ordena por resultado (BR-RESULTADOS-10, D-33 y D-57). La coordinación ve las mismas tarjetas y frases que el profesor de la sección.
- **FR-017** Los textos nuevos cumplen 4,5 a 1 y los bordes y rellenos del dibujo 3 a 1 con los tokens de ADR-013, y a 375 px nada desplaza la página a lo ancho.

### Key Entities

Ninguna nueva. La spec lee `abet.v_r17_por_pi` y `abet.rechazo_fila` como ya existen.

## Success Criteria *(mandatory)*

- **SC-001** Los 41 escenarios de los cuatro `.feature` tienen su prueba y pasan, 13 en pytest-bdd del Back, 26 en Vitest y 2 en Playwright del Front.
- **SC-002** La comparación de US-124 con PostgreSQL no encuentra ninguna combinación distinta entre la función y `ROUND(numeric, 1)` con la meta.
- **SC-003** La suite del Back, `correr_pruebas.sh`, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida que den sus corridas de `develop` antes del cambio más las pruebas nuevas.
- **SC-004** El R-17 de la 412 y de la 410 sale igual que antes, celda por celda.
- **SC-005** Hay capturas de antes y después de P4 y P6 a 1100 y 375 px, solo con la API simulada y datos inventados.

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| J-95 | Qué fila rechazada es un alumno que falta | Las rechazadas por la nota son alumnos y las rechazadas por el código son filas, contadas por `fila_origen` distinta en la cabecera de la ruta 13 | Jefferson |
| J-96 | Cifras de la meta | Tres claves enteras por indicador, calculadas con el `Decimal` de la vista y nulas si y solo si `en_meta` es nulo | Jefferson |
| J-97 | Orden de P4 | «Cómo va su sección» antes de los rechazos, dependiente solo de la ruta 13 | Jefferson |
| J-98 | Textos de la tarjeta | Los de FR-008, con el estado en las palabras de Jefferson («Llegó» y «No llegó»), y la frase compartida con P6 | Jefferson |
| J-99 | Textos del aviso | Los de FR-011 y FR-012, una vez, sin orden al profesor | Jefferson |
| J-100 | Dibujo | Rejilla de 10 por fila, borde grueso de la meta, borde doble de los que faltaron y sin dibujo desde 61 calificados | Jefferson |

> **Cambio del 2026-12-10, spec 020 (J-98 y J-99, J-154 y J-156).** Los textos de J-98 son los de FR-008 enmendado y los de J-99 son los de FR-011 y FR-012 enmendados. Los valores originales quedan en las filas de arriba, y la spec 020 los cambia con J-150, J-154 y J-156.

## Fuera de alcance

- El aviso de rechazos en P6 (C-08), que exigiría sumar a la ruta 12 una lectura de `abet.rechazo_fila`. P6 remite a P4 con «Ver la carga de la sección N de A».
- El promedio de calificación de la sección (C-15) y el histórico entre periodos (C-16) del tablero de Stefanny, el segundo junto con la spec 011.
- La frase en P2 «Mis secciones» (C-17), cuya ruta 5 no trae cifras de la meta.
- Cualquier cifra del curso o de otras secciones para el profesor, mientras D-33 siga abierta, y cualquier vista por profesor, mientras siga D-57.
- Cambios de la vista, de la base, del R-17, de P8 o de las rutas 7, 14 y 20.
