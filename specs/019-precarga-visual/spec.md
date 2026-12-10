# Feature Specification: Precarga visual de las pantallas de lista

**Feature Branch**: `docs/019-precarga-visual` del Back (spec), nacida de `develop`, y `feat/019-precarga-visual` del Front (implementación), nacida de `develop`
**Created**: 2026-12-10
**Status**: Aprobada por Jefferson en el chat el 2026-12-10 ("hazlo, implementa los tres primeros"), con la implementación en `feat/019-precarga-visual` del Front
**Input**: Jefferson, el 2026-12-10. «es incomodo ver como carga, deseo que ya todo lo visual esté precargado por favor. averigua como lograr eso». Tras la investigación elige las tres primeras opciones, que son pedir todo a la vez, no volver a cargar lo que ya se vio mientras la pestaña sigue abierta y un esqueleto con la forma de las tarjetas en lugar del aviso «Cargando secciones». «hazlo, implementa los tres primeros»

## Épica

> **EP-19. Precarga visual de las pantallas de lista (propuesta).** El profesor y la coordinación ven sus datos en una sola espera de red al abrir la aplicación o al ingresar, una pantalla de lista ya vista en la pestaña aparece al instante al volver y, mientras una pantalla espera su primera respuesta, ocupa su lugar un esqueleto con la forma de sus tarjetas en lugar del aviso naranja. La memoria de lo visto vive solo en una variable de JavaScript de la pestaña, se vacía con cada escritura, cada 401, la salida, el ingreso y la activación, y nunca llega al almacenamiento del navegador. La API (interfaz de programación de aplicaciones), la base y el contrato de las rutas no cambian, y la cuarta opción, que la base de Neon no se duerma, queda fuera porque pide un plan de pago.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` (`docente410`, `docente411`, `coordinacion` y `coordinacion.curso`) y secciones inventadas (410 y 411). Los periodos de los escenarios son 2026-2 (vigente) y 2026-1. Los escenarios los prueba Vitest en el Front con `simularApi` de `tests/ayudas.ts` y promesas con compuerta, y todos llevan `@delegado_a_vitest`. Las mediciones de alto y de ancho, que el entorno de pruebas jsdom no calcula, van al humo con Playwright de las tareas. Los números de ruta son los del contrato del Front (`docs/03-api/contrato.md`). La ruta 2 es `GET /api/sesion`, la 4 `GET /api/secciones`, la 7 la constancia de una carga, la 8 `GET /api/cargas` sin `seccion_id`, la 12 `GET /api/resultados`, la 17 `GET /api/avance`, la 18 `GET /api/periodos` y la 28 la del tablero de P8 a P10. Las pantallas son P1 «Ingreso», P2 «Mis secciones», P4 «Resultado de la carga», P5 «Cargas», P6 «Mis logros por SO», P7 «Avance», P8 a P10 los tableros de la coordinación y P11 «Activar cuenta». SO es el resultado del estudiante (student outcome) que mide ABET.

Prefijos e identificadores. La épica continúa la numeración (EP-19). Las candidatas son C-185 a C-198, porque la spec 011 llega a C-184, y las historias siguen desde US-190, porque la 011 reserva hasta US-189. Las decisiones de producto siguen desde D-88, las técnicas de Jefferson desde J-133 y las del crítico y del líder desde AD-253. Los requisitos funcionales (FR) siguen desde FR-082, los criterios de éxito (SC) desde SC-054 y las tareas desde T100. Esta spec no crea rutas, migraciones, controles, reglas BR nuevas ni pantallas, y las pruebas del Front viven en `tests/spec019/`, con un archivo por historia, un `describe` «US-19N · título de la historia» y un `test` con el título exacto de cada escenario.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `src/servicios/api.ts` del Front | La época de los datos (`epocaDeLosDatos()`), `alInvalidar(oyente)`, las opciones `{ avisar, invalida }` de `pedir`, la subida de la época en el `finally` de toda petición no GET y con todo 401, `avisar` opcional en `listarSecciones`, `listarCargas`, `obtenerResultados` y `obtenerAvance`, y `avisarVencimiento(detail, generacion)` | Las rutas, sus parámetros, sus cuerpos, `ErrorApi` y la generación de sesión, que sigue gobernando el aviso del 401 |
| `src/servicios/precarga.ts` del Front (nuevo) | La memoria de la pestaña con sus entradas en curso, las respuestas, el alias del vigente, la regla de frescura y los recursos del fragmento, de la llegada y del menú | Nada que exista |
| Servicio de la cookie compañera del Front (nuevo) | `haySesionMarcada()` se mueve a un servicio y `src/App.tsx` la reexporta, porque `tests/App.test.tsx:4` la importa desde App | La lectura de `abet_hay_sesion` y el ADR-004 |
| `src/App.tsx` del Front | La precarga del arranque, `fijarVigente` en el efecto de la ruta 18, la precarga de la llegada en `alIngresar` y `alActivar`, la precarga del menú y `olvidarPrecarga()` en `salir()` y en el oyente del 401 | `main` vacío mientras responden la ruta 2 y la 18, `vistaDe`, el menú y la clave `key={llave}` de cada pantalla |
| `src/servicios/secciones_del_profesor.ts` del Front | La ruta 4 y la 8 salen a la vez para el profesor | La falla callada de la ruta 8 de FR-002 de la spec 007 |
| `src/pantallas/MisSecciones.tsx`, `Cargas.tsx`, `MisLogros.tsx` y `Avance.tsx` del Front | El estado inicial desde la memoria con un gancho común, la política de error de la actualización y el esqueleto en lugar de `Espera` | Sus rótulos, sus textos de espera para el lector de pantalla, sus botones y su orden de foco |
| `src/componentes/Esqueleto.tsx` del Front (nuevo) | Una forma por pantalla (P2 del profesor, P2 de la coordinación, P5, P6 y P7) | `Espera.tsx`, que sigue en P4, P8 a P10 y P11, y `EsqueletoDeLaMeta` de P4 |
| `tests/preparar.ts` y las pruebas del Front que cuentan llamadas o esperan `Espera` | `olvidarPrecarga()` en el `afterEach` y las enmiendas fechadas que lista FR-096 | Los títulos de las pruebas existentes |
| `e2e/api_simulada.ts` y un humo nuevo del Front | Un retraso por ruta en las opciones de la API simulada y el humo de la precarga a 375 y 1100 px. Enmienda del 2026-12-10. Es una compuerta o retraso por ruta (`retener` y `soltar`) | Los humos existentes |
| `docs/01-arquitectura/frontend.md`, `docs/00-vision/adr/ADR-004-sesion-propia-mismo-origen.md`, `docs/03-api/contrato.md`, `docs/specs/feature-index.md` y `design-system/abet-ulima/MASTER.md` del Front | Las notas fechadas de la precarga, de la memoria de la pestaña y de la pieza Esqueleto generalizada | El contrato de las rutas |
| Specs 007 y 008, `specs/features/periodo/periodo.spec.md` y `specs/README.md` del Back | Enmiendas fechadas del 2026-12-10, sin cambiar títulos de escenarios | `cumplimiento.md` y `cumplimiento_razones.toml` de la 008, que siguen ciertos con los títulos sin cambio. Enmienda del 2026-12-10 (revisión de la spec 019). No es así para una fila, la del escenario «Sin secciones asignadas, P2 dice a quién acudir y no pide la ruta 8» de la spec 007, cuyo paso «Y P2 no pide la ruta 8» deja de valer para el profesor y cuya prueba ligada comprueba ahora que la ruta 8 sale y se ignora. `cumplimiento_razones.toml` lleva la razón fechada de esa fila, y `cumplimiento.md` no cambia porque la matriz liga por título |
| Código, base y migraciones del Back | Nada | Las rutas 1 a 28, la base y los controles Q01 a Q25 |

## Clarifications

### Session 2026-12-10

- Q: ¿Qué historias sobreviven a la auditoría? → A: Siete, US-190 a US-196. La lente de tamaño fusiona C-185 con C-187 y C-193, parte C-188 y une C-191 con C-192, la de necesidad fusiona C-190 en C-188, y la de verificabilidad corrige todas. P1 son US-190, US-191, US-192, US-193 y US-195, y P2 son US-194 y US-196.
- Q: ¿Por qué la precarga del menú (C-189) entra si la lente de necesidad la mueve a después? → A: Porque las lentes de tamaño y de verificabilidad la corrigen y el crítico de arquitectura la sostiene, tres de cuatro la mantienen y «todo lo visual precargado» la habilita. Entra como P2, con sus negativos (US-194).
- Q: ¿Por qué C-196, el armazón de la cabecera y de `main` durante la ruta 2 y la 18, queda fuera? → A: Porque choca con la enmienda del 2026-12-07 del registro de decisión de arquitectura ADR-004, que deja `main` vacío para que la cookie vencida no salte de «Cargando» a P1 (`docs/01-arquitectura/frontend.md:475`), y porque el título y el menú dependen del rol, que todavía no se conoce. El crítico la califica DUDOSA y con la precarga del arranque la pantalla llega completa en la misma espera de la ruta 2 y la 18. Queda como D-88.
- Q: ¿Por qué C-197, el esqueleto de P4 y de P8 a P10, queda fuera? → A: Porque ninguna de esas pantallas es una lista de tarjetas, que es lo que pidió Jefferson, P4 tiene su propia cadena de la ruta 7, la 13 y la 14 cuyo orden fijan la spec 005 y J-97, y el tablero pide la ruta 28 cada vez sin memoria de datos. Quedan como D-89 y D-90.
- Q: ¿Cuánto costaría la cuarta opción, que Neon no se duerma? → A: El plan Launch de Neon cuesta unos US$19,35 al mes por 0,25 CU (unidades de cómputo) todo el mes, más US$0,35 por GB-mes de almacenamiento. Jefferson elige las tres primeras opciones y esta no se contrata (J-133).
- Q: ¿Cómo sabe la memoria que dejó de ser fiel? → A: Con una época de los datos propia de `api.ts`, que sube al terminar toda petición no GET salga como salga, con todo 401 de cualquier ruta y al confirmar el ingreso o la activación. La generación de sesión no basta, porque solo sube con el ingreso (AD-255 y AD-256).
- Q: ¿Guardar el borrador de P4 vacía la memoria? → A: No. `guardarBorrador` y `consultarEnlace` pasan `invalida: false`, porque el borrador no cambia lo que muestran P2, P5, P6 ni P7. `declarar` sí invalida, porque cambia el motivo del R-17 en la ruta 17.
- Q: ¿Qué pasa si una pantalla monta con una respuesta precargada? → A: La regla de frescura entrega sin volver a pedir una respuesta que ninguna pantalla consumió todavía. Una vez consumida, el montaje siguiente la dibuja y la vuelve a pedir.
- Q: ¿Qué hace la pantalla si su actualización falla con algo ya dibujado? → A: Con el status 0, el 429 o un 5xx mantiene lo dibujado sin mensaje. Con otro 4xx borra lo dibujado y muestra el detail como hoy, y el 401 sigue su camino a P1 (AD-261).
- Q: ¿La ruta 8 del arranque rompe FR-002 de la spec 007 para la coordinación? → A: No. La ruta 8 de `#/secciones` sale antes de conocer el rol porque P5 de la coordinación la usa, y P2 de la coordinación nunca la lee de la memoria ni pinta líneas del profesor. FR-002 se enmienda con fecha solo en «ni con la lista vacía» (US-191).
- Q: ¿Qué rutas precarga el arranque con cada fragmento? → A: `#/secciones` y `#/cargas` dan la ruta 4 y la 8, `#/logros` da la 12, `#/avance` da la 17 y cualquier otro fragmento, incluida la raíz, no precarga nada (J-134).
- Q: ¿Cómo espera la pantalla su primera respuesta? → A: Con el componente Esqueleto, cajas `papel` sobre la `superficie` de la tarjeta, `aria-hidden`, `motion-safe:animate-pulse` y, en una región con `role="status"` y `aria-busy="true"`, su texto de espera de hoy en `sr-only`.

## User Scenarios & Testing *(mandatory)*

### US-190: Al abrir la aplicación o al ingresar, los datos de la primera pantalla salen junto con la ruta 18 (Priority: P1)

Como profesor o coordinación que abre la aplicación con su sesión, recarga la página o ingresa, quiero que los datos de mi primera pantalla salgan en el mismo instante que la sesión y el periodo, para ver mi pantalla en una sola espera de red y no en tres seguidas.

**Why this priority**: Es la opción 1, «pedir todo a la vez». Hoy el arranque pide la ruta 2 y la 18, y P2 recién monta con el periodo listo y pide la 4 y después la 8, tres esperas en serie de 0,8 a 1,6 s en caliente que Jefferson ve como incomodidad.

**Independent Test**: Vitest pone `#/secciones` con `history.replaceState`, la cookie compañera y compuertas en las rutas 2, 18, 4 y 8, y comprueba que las cuatro están en `llamadas` antes de liberar cualquiera. Al liberarlas, P2 dibuja la 410 sin una segunda petición de la 4 ni de la 8. Con `#/avance` y un PROFESOR, P2 aparece sin mensaje del 403 de la ruta 17, y con la cookie vencida ninguna respuesta precargada queda en la memoria.

**Base o pantallas**: Ninguna tabla. `src/App.tsx` (efecto de arranque, efecto de la ruta 18, `alIngresar` y `alActivar`), `src/servicios/precarga.ts` (`precargar`, `fijarVigente`, `recursosDelFragmento` y `recursosDeLlegada`), `src/servicios/api.ts` (`avisar` opcional y `avisarVencimiento`), AD-253, AD-254, AD-257, AD-258, AD-271, J-134 y J-136. Pantallas P1, P2, P5, P6, P7 y P11.

**Acceptance Scenarios** (`arranque_y_llegada.feature`, 15 escenarios):

1. **Dado** la cookie compañera y `#/secciones`, **Cuando** la aplicación arranca, **Entonces** las rutas 2, 18, 4 y 8 salen antes de que vuelva cualquiera de ellas.
2. **Dado** la ruta 18 con vigente 2026-2 entre sus periodos, **Cuando** vuelven las cuatro rutas, **Entonces** P2 dibuja la 410 sin pedir otra vez la ruta 4 ni la 8.
3. **Dado** la ruta 18 con vigente 2026-2 y periodos ["2026-1"], **Entonces** P2 pide la 4 y la 8 con periodo 2026-1 y no dibuja lo precargado sin periodo.
4. **Dado** la ruta 18 que responde 500, **Entonces** P2 dibuja lo precargado sin periodo sin pedirlo otra vez.
5. **Dado** cada fragmento, **Entonces** el arranque precarga solo sus rutas (Esquema con `#/cargas`, `#/logros`, `#/avance`, `#/resumen` y `#/`).
6. **Dado** un PROFESOR con `#/avance`, **Entonces** llega a P2 sin mensaje del 403 de la ruta 17.
7. **Dado** una COORDINACIÓN con `#/secciones`, **Entonces** P2 no muestra líneas del profesor aunque la ruta 8 esté precargada.
8. **Dado** la cookie vencida, **Entonces** P1 aparece y, tras ingresar, el primer render de P2 no usa nada de lo precargado antes.
9. **Dado** la ruta 2 en 200 y la ruta 4 precargada en 401, **Entonces** P2 lleva a P1 con «La sesión venció. Ingrese otra vez.».
10. **Dado** la ruta 4 precargada en 500, **Entonces** la respuesta no queda en la memoria y el montaje siguiente pide la suya.
11. **Dado** App en StrictMode, **Entonces** la ruta 4 y la 8 salen una sola vez.
12. **Dado** P1, **Cuando** el profesor ingresa, **Entonces** la ruta 18, la 4 y la 8 salen antes de que vuelva cualquiera, con la ruta 18 una sola vez.
13. **Dado** P1, **Cuando** la coordinación ingresa, **Entonces** la ruta 18 y la 17 salen antes de que vuelva cualquiera.
14. **Dado** P11 con un enlace vigente, **Cuando** la cuenta se activa, **Entonces** la ruta 18 y las rutas de su llegada salen juntas.
15. **Dado** P4 retenida bajo el ingreso por AD-22, **Cuando** el mismo profesor ingresa, **Entonces** no sale ninguna precarga.

---

### US-191: P2 del profesor pide la ruta 4 y la ruta 8 a la vez (Priority: P1)

Como profesor que abre P2 por el menú, quiero que la lista de mis secciones y la de mis cargas se pidan juntas, para no esperar una y después la otra cada vez que vuelvo a P2.

**Why this priority**: Es la segunda espera en serie de la opción 1 y ocurre en cada entrada a P2 por el menú, no solo al arrancar. Sin ella, la precarga de US-190 repetiría la serie de la 4 y la 8 dentro de P2.

**Independent Test**: Vitest abre P2 del profesor con una compuerta en la ruta 4 y comprueba que la 8 ya está en `llamadas`. Con la 4 vacía, P2 dice «No tiene secciones asignadas en este periodo.» aunque la 8 traiga una carga RECHAZADA. Con la 4 y la 8 en 500, P2 muestra solo el error de la 4 y Vitest no reporta ningún rechazo sin manejar. La coordinación sigue sin pedir la 8 en P2.

**Base o pantallas**: Ninguna tabla. `src/servicios/secciones_del_profesor.ts`, `src/pantallas/MisSecciones.tsx`, FR-002 de la spec 007 (enmendado con fecha), AD-262. Pantalla P2.

**Acceptance Scenarios** (`p2_en_paralelo.feature`, 5 escenarios):

1. **Dado** el profesor en P2, **Entonces** la ruta 8 sale antes de que vuelva la ruta 4.
2. **Dado** la ruta 4 vacía y la 8 con una carga RECHAZADA, **Entonces** P2 dice «No tiene secciones asignadas en este periodo.» y ninguna tarjeta.
3. **Dado** la ruta 8 en 500, **Entonces** P2 dibuja la 410 sin mensaje y sin «Ver por qué se rechazó».
4. **Dado** la ruta 4 y la 8 en 500, **Entonces** P2 muestra solo el error de la ruta 4.
5. **Dado** la coordinación en P2, **Entonces** P2 pide la ruta 4 y no pide la 8.

---

### US-192: Una pantalla ya vista aparece al instante y se actualiza en silencio (Priority: P1)

Como profesor o coordinación que va y vuelve entre las pantallas del menú, quiero que una pantalla que ya vi en esta pestaña aparezca con sus datos en el primer dibujo y se ponga al día sola, para no ver otra vez la espera de algo que ya tenía en pantalla.

**Why this priority**: Es la opción 2, «no volver a cargar lo que ya se vio mientras la pestaña sigue abierta». Hoy P2, P5, P6 y P7 piden sus rutas y muestran su espera en cada montaje.

**Independent Test**: Vitest abre P2, va a P5 y vuelve a P2 con la ruta 4 sostenida en una compuerta, y encuentra la tarjeta de la 410 con `getByText` sin esperar. Después comprueba que la ruta 4 se pidió otra vez. Con la actualización en 500 la tarjeta sigue y no hay `role="alert"`, y con la actualización en 403 la tarjeta desaparece y se ve el detail.

**Base o pantallas**: Ninguna tabla. `src/servicios/precarga.ts` (`leer`, `obtener` y la regla de frescura), el gancho `useDatosRecordados`, las cuatro pantallas, AD-253, AD-260, AD-261, AD-266 y J-137. Pantallas P2, P5, P6 y P7.

**Acceptance Scenarios** (`memoria_de_la_pestana.feature`, 11 escenarios):

1. **Dado** P2 ya vista, **Cuando** el profesor abre P5 y vuelve a P2, **Entonces** la tarjeta de la 410 está en el primer render y P2 pide otra vez la 4 y la 8.
2. **Dado** P5, P6 o P7 ya vistas, **Entonces** volver a ellas no muestra el esqueleto (Esquema).
3. **Dado** una actualización con otra respuesta, **Entonces** reemplaza lo dibujado sin mover el foco del título.
4. **Dado** P6 vista en 2026-2, **Cuando** se elige 2026-1, **Entonces** P6 no dibuja lo de 2026-2.
5. **Dado** la ruta 4 precargada sin periodo y vigente 2026-2, **Entonces** P2 en 2026-2 la dibuja sin esqueleto.
6. **Dado** la coordinación con solo la ruta 4 en la memoria, **Entonces** P5 muestra el esqueleto y no «Sin cargas».
7. **Dado** la ruta 8 en la memoria con una carga RECHAZADA, **Entonces** P2 de la coordinación no muestra líneas del profesor.
8. **Dado** algo dibujado, **Entonces** una falla pasajera (0, 429, 500 o 503) lo deja sin mensaje (Esquema).
9. **Dado** algo dibujado, **Entonces** un 403 o un 422 lo borra y muestra el detail (Esquema).
10. **Dado** nada en la memoria, **Entonces** la falla de la ruta 4 sale como hoy.
11. **Dado** algo dibujado, **Entonces** un 401 en la actualización lleva a P1 y vacía la memoria.

---

### US-193: La memoria de la pestaña se vacía cuando algo la contradice (Priority: P1)

Como profesor o coordinación que comparte un equipo o vuelve tras subir un archivo, quiero que lo recordado se olvide al salir, al cambiar de cuenta y después de cada escritura, para que nadie vea datos de otra cuenta ni un estado anterior a lo que acabo de hacer.

**Why this priority**: Es la condición de US-192. Una memoria sin vaciado entre cuentas filtra datos de una sesión a la siguiente, contra las reglas 6 y 7 de `AGENTS.md` y la Ley 29733, y una memoria que sobrevive a una subida mostraría «Sin carga» sobre una carga ya enviada. US-192 no se publica sin esta historia.

**Independent Test**: Vitest abre P2 de `docente410@example.invalid`, sale, ingresa `docente411@example.invalid` con la ruta 4 sostenida y no encuentra la 410 en el primer render. Una lectura de la ruta 4 que sale antes de una subida y vuelve después no repone «Sin carga». Un PUT del borrador no vacía la memoria y `declarar` sí. Al terminar, `localStorage`, `sessionStorage` y `history.state` no guardan datos de las rutas.

**Base o pantallas**: Ninguna tabla. `src/servicios/api.ts` (época, `alInvalidar` e `invalida`), `src/servicios/precarga.ts` (`olvidarPrecarga` y `leer` con `haySesionMarcada`), `src/App.tsx` (`salir` y el oyente del 401), `scripts/preflight.sh:292-308` del Front, AD-255, AD-256, AD-265, AD-267, AD-268 y J-135. Pantallas P1, P2, P4, P11 y la subida de P3.

**Acceptance Scenarios** (`memoria_que_se_vacia.feature`, 11 escenarios):

1. **Dado** P2 de la 410 vista, **Cuando** sale y entra otra cuenta, **Entonces** el primer render no tiene la 410.
2. **Dado** P2 vista, **Cuando** otra cuenta se activa en P11, **Entonces** su primer render no tiene lo visto antes.
3. **Dado** una lectura de la cuenta anterior en vuelo, **Cuando** vuelve tras la activación de otra, **Entonces** no entra a la memoria.
4. **Dado** P2 con la 410 «Sin carga» recordada, **Cuando** el profesor sube y vuelve, **Entonces** P2 no dibuja «Sin carga» en el primer render.
5. **Dado** una lectura de la ruta 4 en vuelo, **Cuando** termina una subida y la lectura vuelve, **Entonces** no repone la memoria.
6. **Dado** una escritura, **Entonces** vacía la memoria salga como salga (Esquema con 201, 422, 500 y sin respuesta).
7. **Dado** la ruta 17 recordada, **Cuando** el profesor declara en P4, **Entonces** la memoria queda vacía.
8. **Dado** la memoria con P2, **Cuando** P4 guarda el borrador o P11 consulta un enlace, **Entonces** la memoria sigue.
9. **Dado** la memoria con P2, **Cuando** una petición callada recibe 401, **Entonces** la memoria queda vacía.
10. **Dado** la cookie compañera borrada por otra pestaña, **Entonces** la memoria no se lee.
11. **Dado** las cuatro pantallas vistas, **Entonces** ninguna clave de la aplicación queda en el almacenamiento del navegador.

---

### US-194: Tras la llegada, las otras pantallas de lista del menú se precargan (Priority: P2)

Como profesor o coordinación que abre la aplicación, quiero que las otras pantallas de lista de mi menú se pidan en segundo plano después de mi pantalla de llegada, para que la primera vez que las abro ya estén listas.

**Why this priority**: Completa «todo lo visual precargado» para la primera visita a P5 y P6 (y a P2 y P5 de la coordinación), pero las historias P1 quedan enteras sin ella y suma peticiones contra una base Free que duerme a los 5 minutos.

**Independent Test**: Vitest ingresa al profesor, libera la ruta 4 y la 8 y, con `waitFor`, ve que la ruta 12 se pidió una vez. Al abrir P6, sus logros están en el primer render. Para la coordinación salen la 4, la 8 y la 12 tras la 17. Ninguna ruta de P8 a P10 sale, y la 12 no sale antes de que vuelva la llegada.

**Base o pantallas**: Ninguna tabla. `src/App.tsx` (efecto nuevo y la ref `${epoca}|${periodo}`), `src/servicios/precarga.ts` (`recursosDelMenu`), AD-259. Pantallas P2, P5, P6 y P7.

**Acceptance Scenarios** (`precarga_del_menu.feature`, 7 escenarios):

1. **Dado** P2 del profesor ya dibujada, **Entonces** la ruta 12 se pidió una vez y P6 abre con sus logros en el primer render.
2. **Dado** P7 de la coordinación ya dibujada, **Entonces** la 4, la 8 y la 12 se pidieron una vez cada una.
3. **Dado** la llegada sostenida, **Entonces** la precarga del menú no sale hasta que la llegada responde.
4. **Dado** la precarga del menú, **Entonces** no pide la ruta 28 ni otra ruta de P8 a P10.
5. **Dado** la precarga hecha en 2026-2, **Cuando** se elige 2026-1, **Entonces** sale una sola vez para 2026-1.
6. **Dado** la ruta 12 en 500, **Entonces** la precarga del menú no muestra mensaje ni reintenta.
7. **Dado** la ruta 12 en 401, **Entonces** la aplicación lleva a P1 con «La sesión venció. Ingrese otra vez.».

---

### US-195: P2 espera con un esqueleto de sus tarjetas (Priority: P1)

Como profesor o coordinación que abre P2, quiero ver la forma de las tarjetas de mis secciones mientras llegan los datos, en lugar del recuadro naranja «Cargando secciones», para que la pantalla no salte cuando llegan.

**Why this priority**: Es la opción 3, textual, y fija el contrato del componente Esqueleto que US-196 reutiliza.

**Independent Test**: Vitest abre P2 del profesor con la ruta 4 sostenida y encuentra `[data-componente="esqueleto"]` con `role="status"`, `aria-busy="true"` y el texto «Cargando secciones» en `sr-only`, sus cajas dentro de un contenedor `aria-hidden`, la única clase de animación `motion-safe:animate-pulse` y ningún `[data-componente="espera"]`. Al liberar la ruta 4 no queda ninguna región de espera. El alto reservado y la ausencia de desborde a 375 y 1100 px los mide el humo con Playwright.

**Base o pantallas**: Ninguna tabla. `src/componentes/Esqueleto.tsx` (nuevo), `src/pantallas/MisSecciones.tsx`, `design-system/abet-ulima/MASTER.md:65` y `:77`, `tests/spec014/identidad_visual.test.tsx:376`, AD-263 y AD-269. Pantalla P2, y P4, P8 a P10 y P11 como negativos.

**Acceptance Scenarios** (`esqueleto_p2.feature`, 7 escenarios):

1. **Dado** el profesor y la ruta 4 sostenida, **Entonces** P2 muestra dos tarjetas de esqueleto que reservan el camino de la sección.
2. **Dado** la coordinación y la ruta 4 sostenida, **Entonces** P2 muestra dos tarjetas de esqueleto sin camino.
3. **Dado** P2 en espera, **Entonces** el lector de pantalla oye «Cargando secciones» en una región `status` ocupada.
4. **Dado** `prefers-reduced-motion`, **Entonces** ninguna caja del esqueleto anima.
5. **Dado** P2 en espera, **Entonces** el esqueleto usa solo las clases y los colores del sistema visual.
6. **Dado** P2 en espera, **Cuando** llega la ruta 4, **Entonces** no queda ningún esqueleto ni región `status` de espera.
7. **Dado** P4, P8 y P11 en espera, **Entonces** siguen con `Espera` (Esquema).

---

### US-196: P5, P6 y P7 esperan con su propio esqueleto (Priority: P2)

Como profesor o coordinación que abre P5, P6 o P7 por primera vez, quiero ver la forma de su contenido mientras llega, para que todas las pantallas de lista esperen igual que P2.

**Why this priority**: «Todo lo visual» abarca las otras pantallas de lista, pero tras US-190, US-192 y US-194 su espera aparece pocas veces, y reutiliza el contrato de US-195.

**Independent Test**: Vitest abre cada pantalla con su ruta sostenida y encuentra el esqueleto de su forma (`data-forma` `p5`, `p6` o `p7`) con su texto de espera de hoy en `sr-only` y sin `[data-componente="espera"]`. En P6 el texto cambia con el rol. Al cargar P7 el esqueleto se retira y solo queda el `role="status"` del conteo.

**Base o pantallas**: Ninguna tabla. `src/componentes/Esqueleto.tsx`, `src/pantallas/Cargas.tsx`, `MisLogros.tsx` y `Avance.tsx`, `esperaDeLogros` de `src/servicios/rotulos.ts:77-82`, AD-263 y AD-269. Pantallas P5, P6 y P7.

**Acceptance Scenarios** (`esqueleto_p5_p6_p7.feature`, 5 escenarios):

1. **Dado** P5 con la 4 y la 8 sostenidas, **Entonces** espera con tarjetas de carga por sección y «Cargando las cargas» (Esquema por rol).
2. **Dado** P6 con la 12 sostenida, **Entonces** espera con tarjetas de SO y el texto de su rol (Esquema con PROFESOR, CARRERA y CURSO).
3. **Dado** P7 con la 17 sostenida, **Entonces** espera con la tarjeta del resumen, las secciones por curso y «Cargando el avance del registro» (Esquema por alcance).
4. **Dado** P7 en espera, **Cuando** llega la 17, **Entonces** queda solo el `role="status"` del conteo.
5. **Dado** `prefers-reduced-motion`, **Entonces** ningún esqueleto de P5, P6 ni P7 anima (Esquema).

---

### Edge Cases

- Abrir la aplicación desde la raíz, con el fragmento vacío o desconocido, no precarga nada y sigue con la ruta 2 y la 18, porque la llegada depende del rol (J-134).
- El profesor que recarga `#/avance` cuesta un 403 de la ruta 17 que nadie muestra, porque `vistaDe` lo lleva a P2.
- La coordinación que recarga `#/secciones` recibe la ruta 8, que P2 no lee y P5 sí usa.
- Una cookie compañera vieja cuesta, además del 401 de la ruta 2, el 401 de cada ruta precargada. Ninguno avisa y todos suben la época.
- Un 401 tardío de una precarga del arranque, con la cookie vencida, que llega después de un ingreso nuevo, vacía la memoria de la sesión nueva y descarta sus lecturas en curso. Solo obliga a volver a pedir (J-135).
- StrictMode lanza dos veces el efecto de arranque. La ruta 2 y la 18 salen dos veces como hoy, y la 4 y la 8 una sola vez porque el segundo efecto se une a la entrada en curso.
- La ruta 18 elige `periodos[0]` cuando el vigente no está entre los periodos, y entonces lo precargado sin periodo no sirve y la pantalla pide el suyo.
- En la ruta 12 y la 17, una respuesta cuyo `periodo` no es el pedido, o el vigente cuando salió sin periodo, no se guarda.
- Una revalidación de P7 que cambia el conteo lo reanuncia por el `<p role="status">` de `Avance.tsx:167` (AD-266).
- La actualización de P2 del profesor que recibe la ruta 4 y una falla de la ruta 8 deja las filas sin «Ver por qué se rechazó» hasta la visita siguiente, como FR-002 de la spec 007 (J-137).
- El DELETE de la sesión que se aborta a los 8 s sube la época igual, porque la subida vive en el `finally` de `pedir`.
- La sesión cerrada en otra pestaña borra la cookie compañera, y `leer()` deja de devolver datos aunque la memoria y la época de esta pestaña sigan.
- Enmienda del 2026-12-10 (revisión de la spec 019, AD-273). Otra pestaña que sale e ingresa con otra cuenta deja la cookie compañera igual, porque vale «1» para cualquiera, así que esta pestaña no ve el cambio por la cookie. Pasaba antes de la spec 019 con lo que la pantalla tiene dibujado, y la memoria lo alargaba a las otras pantallas. Al volver a verse después de estar oculta, la pestaña vacía su memoria, y lo que quede sin ese aviso, como dos ventanas a la vista, queda acotado a 30 s sin volver a pedir y a 10 minutos de dibujo (AD-272). Lo prueban «Volver a la pestaña tras tenerla oculta vacía la memoria» y «La cookie quitada y repuesta por otra cuenta no revive lo precargado».
- Enmienda del 2026-12-10 (revisión de la spec 019, AD-274). La coordinación que recarga `#/secciones` recibe además la ruta 17 con el periodo, porque la precarga del menú espera la llegada del rol y esa llegada todavía no salió. El profesor que recarga `#/logros` recibe del mismo modo la ruta 4 y la 8 con el periodo.
- Cuatro peticiones simultáneas en frío podrían despertar varias instancias de Vercel. La verificación en Production lo mide (T164).
- P4 recargada en `#/cargas/N` conserva su `Espera` y su convivencia con el «Cargando» oculto de App, que no cambian en esta spec.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-082** `src/servicios/api.ts` suma `let epocaDeDatos = 0` con `export function epocaDeLosDatos(): number` y `export function alInvalidar(oyente: () => void): () => void`, con el mismo patrón que `alSesionVencida`. `pedir(ruta, init, opciones)` admite `{ avisar?: boolean; invalida?: boolean }` y mantiene la compatibilidad con las llamadas que pasan `avisar` posicional, o las migra todas. Toda petición cuyo método no es GET sube la época y avisa a los oyentes en un `finally`, salga como salga (éxito, error HTTP, red o aborto), salvo `invalida: false`. Todo 401 de cualquier ruta, aunque esté callado, también sube la época. `iniciarSesion` y `activarCuenta` la suben al confirmar. `guardarBorrador` y `consultarEnlace` pasan `invalida: false` y `declarar` invalida. `listarSecciones`, `listarCargas`, `obtenerResultados` y `obtenerAvance` aceptan `avisar` opcional, como `listarPeriodos(avisar)`. `export function avisarVencimiento(detail, generacion)` aplica la condición actual de `pedir` (misma generación y ruta distinta de `/api/sesion`). Las rutas, sus parámetros y el contrato no cambian (US-190, US-193).
- **FR-083** `src/servicios/precarga.ts` (nuevo) maneja los recursos cerrados `secciones` (ruta 4), `cargas` (ruta 8 sin `seccion_id`), `resultados` (ruta 12) y `avance` (ruta 17), con la clave `${recurso}|${periodo ?? ''}`. `fijarVigente(v)` registra el vigente de la ruta 18, y al leer o unirse un periodo igual al vigente busca también la clave sin periodo. Cada entrada en curso lleva su época y si salió silenciosa. Quien llega con la misma época se une a ella y quien llega con otra lanza otra. Al resolver guarda solo si la época no cambió desde que salió y, en la 12 y la 17, solo si el `periodo` del cuerpo es el pedido (o el vigente cuando salió sin periodo). Al rechazar borra la entrada en curso y no guarda el error. Si un consumidor con `avisar=true` recibe el 401 de una promesa silenciosa, llama a `avisarVencimiento` (US-190, US-192).
- **FR-084** La regla de frescura entrega sin volver a pedir una respuesta guardada que ninguna pantalla consumió todavía, y una vez consumida, el montaje siguiente la dibuja y la vuelve a pedir. `leer(recurso, periodo)` devuelve el valor solo si `haySesionMarcada()` es verdadero y la época coincide. `haySesionMarcada` se mueve a un servicio y `src/App.tsx` la reexporta. `alInvalidar(() => vaciar ambos mapas)` vacía las entradas en curso y las respuestas, y `olvidarPrecarga()` exportada se llama en `salir()`, en el oyente del 401 de App y en el `afterEach` de `tests/preparar.ts` (US-192, US-193). Enmienda del 2026-12-10 (revisión de la spec 019, AD-272). La regla de frescura tiene dos límites de antigüedad, con la hora de llegada guardada en cada respuesta. Una respuesta sin consumir se entrega sin volver a pedir solo si llegó hace 30 s o menos (`FRESCURA_SIN_PEDIR_MS = 30_000`), y más vieja se trata como consumida, así que se dibuja y se vuelve a pedir. `leer()` no devuelve una respuesta que llegó hace más de 10 minutos (`VIGENCIA_DEL_DIBUJO_MS = 600_000`), y la pantalla muestra su esqueleto y pide. La memoria se vacía además cuando la pestaña vuelve a verse después de estar oculta (AD-273). Lo prueban «Una precarga sin consumir se entrega sin volver a pedir solo si llegó hace 30 s o menos» y «La memoria no dibuja lo que llegó hace más de 10 minutos», con el reloj falso de Vitest.
- **FR-085** `recursosDelFragmento(hash)` da `secciones` y `cargas` para `#/secciones` y `#/cargas`, `resultados` para `#/logros`, `avance` para `#/avance` y nada para cualquier otro fragmento, incluida la raíz. `recursosDeLlegada(u)` da `secciones` y `cargas` al PROFESOR y `avance` al COORDINADOR. `recursosDelMenu(u)` da `resultados` al PROFESOR y `secciones`, `cargas` y `resultados` al COORDINADOR, y nunca rutas de P8 a P10 (US-190, US-194).
- **FR-086** En el arranque con cookie, junto a `sesionActual()` y `listarPeriodos(false)`, App llama a `precargar(recursosDelFragmento(location.hash), undefined, { avisar: false })`, y la limpieza del efecto no la cancela. El efecto de la ruta 18 llama a `fijarVigente(p.vigente)` antes de `setEstadoPeriodo`. `alIngresar` (después del `if` de `retenido`, que no precarga) y `alActivar` llaman a `precargar(recursosDeLlegada(u), undefined, { avisar: true })` en el mismo instante en que sale la ruta 18, que sigue saliendo una sola vez por sesión. `main` sigue vacío mientras responden la ruta 2 y la 18 (US-190).
- **FR-087** P2 del profesor pide la ruta 4 y la 8 a la vez, con la 8 en `.catch(() => [])` adjunto al crearla e ignorada si la 4 viene vacía, y para dibujar desde la memoria exige las dos. P2 de la coordinación pide solo la 4 y nunca lee la 8 de la memoria ni pinta líneas del profesor. FR-002 de la spec 007 se enmienda con fecha en «ni con la lista vacía» (US-191).
- **FR-088** P2, P5, P6 y P7 usan un gancho común (`useDatosRecordados` o equivalente) que en el estado inicial combina lo que dé `leer` de todas las claves que la pantalla necesita en la misma época y, si falta alguna, empieza en `null` con el esqueleto. P5 exige la 4 y la 8, P6 la 12 y P7 la 17. En el efecto pide cada clave con `avisar: true`, con su bandera de vigencia como hoy. La clave de la pantalla sigue siendo `key={llave}` (US-192).
- **FR-089** Con algo dibujado, una actualización que falla con el status 0, el 429 o un 5xx mantiene lo dibujado sin mensaje. Cualquier otro 4xx borra lo dibujado y muestra el detail como hoy, y el 401 sigue su camino, en el que App vacía la memoria y lleva a P1. Sin nada dibujado, el error sale como hoy. La respuesta nueva reemplaza lo dibujado sin mover el foco ni desplazar la página, y `Titulo` no se remonta (US-192).
- **FR-090** Cuando la llegada del rol resolvió sus recursos con el periodo listo, App llama a `setTimeout(() => precargar(recursosDelMenu(u), periodo, { avisar: true }), 0)`, una sola vez por `${epoca}|${periodo}` guardado en una ref. Una falla distinta del 401 no muestra mensaje ni reintenta, y un 401 avisa el vencimiento (US-194). Enmienda del 2026-12-10 (revisión de la spec 019, AD-259 enmendado y AD-274). App anota la época de los datos antes de precargar, y el temporizador precarga el menú solo si la sesión sigue con llegada (`conLlegada`), la época es la anotada y el correo es el mismo. La llegada se espera con `precargar(recursosDeLlegada(u), periodo)`, que se une a la lectura en curso o a lo guardado y no repite la petición, y que la pide si la sesión se abrió desde un fragmento y la llegada todavía no salió. Enmienda del 2026-12-10 (segunda revisión de la spec 019, AD-259). La sesión se reconoce por su marca de ingreso y no por el correo, así que salir e ingresar con la misma cuenta la cambia. Si una escritura de esa misma sesión sube la época mientras se espera la llegada, App vuelve a pedir la llegada y el menú con la época nueva, una sola vez por `${epoca}|${periodo}`, y nada sale si App ya no está montada o el periodo cambió.
- **FR-091** `src/componentes/Esqueleto.tsx` (nuevo) tiene una forma por pantalla, P2 del profesor (tarjeta de sección con el camino y la línea de lo que falta), P2 de la coordinación (tarjeta simple), P5 (tarjetas de carga por sección), P6 (tarjetas de SO) y P7 (tarjeta del resumen más secciones por curso). Sus cajas son `papel` sobre `superficie`, van dentro de un contenedor `aria-hidden` y laten solo con `motion-safe:animate-pulse`, la única clase de animación que admite `tests/spec014/identidad_visual.test.tsx:376`, sin colores, sombras ni tokens nuevos. En P2, P5, P6 y P7 la raíz lleva `role="status"`, `aria-busy="true"`, `data-componente="esqueleto"` y su texto de hoy en `sr-only`, que son «Cargando secciones», «Cargando las cargas», `esperaDeLogros(usuario)` y «Cargando el avance del registro» (US-195, US-196). Enmienda del 2026-12-10 (revisión de la spec 019, AD-269 enmendado y AD-275). `aria-busy="true"` va en el contenedor `aria-hidden` de las cajas y no en la raíz con `role="status"`. Las cajas que van fuera de una tarjeta, sobre el `papel` de la página, son `linea`, y con `forced-colors: active` toda caja toma el color del sistema `GrayText` con `forced-color-adjust: none`. Las formas de P5 y P6 reservan además la línea «Subida por», la marca «Vigente» de la primera carga, la franja provisional, la frase, el instrumento y las líneas que la tarjeta real parte por debajo de 640 px, y P7 reserva los dos botones del curso y «Ver la carga» en la primera fila.
- **FR-092** P2 reemplaza `Espera` por el Esqueleto de su rol (US-195), y P5, P6 y P7 por el suyo (US-196). `Espera` sigue en P4 («Cargando la constancia»), en P8 a P10 y en P11. Ningún render de P2, P5, P6 ni P7 muestra `[data-componente="espera"]`.
- **FR-093** La precarga no muestra a ningún rol lo que su pantalla no le mostraría hoy. Lo precargado que el rol no usa (la ruta 17 de un PROFESOR con `#/avance`, la ruta 8 de una coordinación en P2) se descarta sin mensaje. Fuera del arranque, la precarga no pide ninguna ruta que la llegada o el menú del rol no ofrezcan (US-190, US-192, US-194).
- **FR-094** `src/servicios/precarga.ts` y todo `src/` respetan el preflight del Front (`scripts/preflight.sh:292-308`), que prohíbe nombrar el almacenamiento del navegador en `src/`, incluso en comentarios, `fetch` fuera de `api.ts` y las cadenas que empiezan con «/» sin «/api». La memoria vive solo en variables del módulo y se pierde al recargar (US-193).
- **FR-095** Las pruebas nuevas del Front viven en `tests/spec019/`, un archivo por historia (`arranque_y_llegada`, `p2_en_paralelo`, `memoria_de_la_pestana`, `memoria_que_se_vacia`, `precarga_del_menu`, `esqueleto_p2` y `esqueleto_p5_p6_p7`, con la extensión `.test.tsx`), con el `describe` «US-19N · título de la historia» y un `test` por escenario con su título exacto. Cada prueba de un caso que no debe pasar lleva un mutante que debe fallar, como el sello de época quitado, el mapa de entradas en curso sin vaciar o la opción `invalida` ignorada. Las pruebas de memoria tras un ingreso ponen la cookie compañera, porque `simularApi` no la pone (US-190 a US-196). Enmienda del 2026-12-10 (revisión de la spec 019). El sello de época al guardar y el vaciado del mapa de entradas en curso son defensas redundantes, porque `guardadaVigente` y `enCursoVigente` repiten el control de la época al leer y al unirse. Por eso el mutante que solo quita el sello y el que solo deja el mapa sin vaciar sobreviven, con las 94 pruebas de `tests/spec019/` aprobadas. Los mutantes que aplican, y que deben fallar, son el sello quitado junto con el control de la época de `guardadaVigente` (fallan «Una respuesta tardía de la cuenta anterior no entra a la memoria» y «Una lectura que salió antes de la subida no repone la memoria»), el mapa sin vaciar junto con la unión sin control de época en `enCursoVigente` (fallan, entre otras, «Una precarga con 401 lleva a P1 al consumirla» y «La precarga del menú de la sesión anterior no sale tras salir e ingresar con la misma cuenta») y la opción `invalida` ignorada (falla «Guardar el borrador y consultar un enlace no vacían la memoria»).
- **FR-096** Cambian con enmienda fechada del 2026-12-10, sin cambiar sus títulos, `tests/spec008/sistema_visual.test.tsx:151-178` (filas «esperando» de P2, P5 y P7), el escenario de movimiento reducido de `sistema_visual.feature:130`, `tests/pantallas/MisSecciones.test.tsx:96-104` y `:231`, `tests/pantallas/Avance.test.tsx:131-132`, `tests/spec008/avance_del_curso.test.tsx:36-60`, `tests/spec008/periodo_elegido.test.tsx:89-93`, `tests/spec005/navegacion.test.tsx:82`, `tests/spec011/revision_app.test.tsx:15-42`, `tests/App.test.tsx:379-386` y `:419` y `tests/spec018/respuestas_tardias.test.tsx:37-58`. Las listas exactas de llamadas que la precarga del menú vuelve inestables se reescriben. La matriz de cumplimiento del Back (`scripts/matriz_cumplimiento.py --comprobar`) liga por título exacto los escenarios `@delegado_a_vitest` de las specs 007 y 008 con estas pruebas, así que ningún título de escenario ni de prueba cambia. Enmienda del 2026-12-10 (revisión de la spec 019). La lista que cambia de verdad, según `git diff --stat` del Front, es `tests/spec008/sistema_visual.test.tsx`, `tests/pantallas/MisSecciones.test.tsx`, `tests/pantallas/Avance.test.tsx`, `tests/spec008/avance_del_curso.test.tsx`, `tests/spec009/resumen_del_curso.test.tsx` y `tests/pantallas/MisLogros.test.tsx`, más `tests/preparar.ts` y la ayuda `respuestaAnotada` de `tests/ayudas.ts`. Los otros cinco archivos nombrados arriba pasan sin cambio. `tests/spec008/periodo_elegido.test.tsx:89-93` cuenta la ruta 4 y la 8 de 2026-1, que la precarga del menú del profesor no pide, porque solo pide la 12, y mira la 12 con `toContain`. `tests/spec005/navegacion.test.tsx:82` cuenta la ruta 8 con «al menos 2». `tests/spec011/revision_app.test.tsx:15-42` sostiene la ruta 4 hasta su 401, así que la llegada no resuelve y el menú no se precarga. `tests/App.test.tsx:379-386` y `:419` comparan la lista antes de que responda la ruta 2, cuando el fragmento raíz no precarga nada. `tests/spec018/respuestas_tardias.test.tsx:37-58` filtra solo la ruta 18 y su orden frente a la activación.
- **FR-097** `e2e/api_simulada.ts` del Front suma un retraso por ruta en sus opciones, y un humo con Playwright recarga `#/secciones` con la cookie compañera y retraso en las rutas 2, 18, 4 y 8, afirma sobre el conjunto de `pedidas` sin duplicados que las cuatro salieron antes de la primera respuesta, cuenta con un observador de mutaciones que ningún render muestra `[data-componente="espera"]`, vuelve a P2 desde P5 sin esqueleto, y a 375 y 1100 px mide que no hay desborde horizontal y que el esqueleto reserva el alto de la tarjeta, con capturas fuera de git. Enmienda del 2026-12-10 (revisión de la spec 019). Donde dice «retraso por ruta» se lee «compuerta o retraso por ruta». `e2e/api_simulada.ts` suma la opción `retener`, una compuerta por ruta que la prueba abre con `soltar`. El humo mide además P5, P6 y P7 a 375 y 1100 px con la misma tolerancia de 2 px (la posición y el alto de las tarjetas de P5 y P6, y en P7 el resumen, la posición del curso, su encabezado y el alto de la primera fila) y emula `forced-colors: active` en P2.
- **FR-098** En el Front, `docs/01-arquitectura/frontend.md` (la línea 475 y la frase de la ruta 18 «una vez por sesión y antes de P2»), el ADR-004 (líneas 88 a 90, el arranque también precarga y una cookie vieja cuesta además el 401 de esas rutas), `docs/03-api/contrato.md` (nota de que las rutas no cambian, del orden de los pedidos y de que la memoria de JavaScript no es una caché HTTP), `docs/specs/feature-index.md` y `design-system/abet-ulima/MASTER.md` (líneas 65 y 77, la pieza Esqueleto generalizada) reciben su nota fechada. En el Back, las specs 007 y 008, `specs/features/periodo/periodo.spec.md` y `specs/README.md` reciben su enmienda fechada.
- **FR-099** El Back no cambia código, base, migraciones ni controles. Ningún correo real, nombre real ni credencial entra a git, y los escenarios y las pruebas usan solo `example.invalid`.

## Success Criteria *(mandatory)*

- **SC-054** La recarga de `#/secciones` hace una sola espera de red. Las rutas 2, 18, 4 y 8 salen antes de que vuelva cualquiera, P2 no repite la 4 ni la 8 y no hay una segunda espera antes de dibujar la 410 (US-190).
- **SC-055** Al ingresar o activar, las rutas de la llegada salen junto con la ruta 18, que sale una sola vez, y el camino retenido de AD-22 no precarga nada (US-190).
- **SC-056** P2 del profesor pide la 4 y la 8 a la vez, con la 4 vacía ignora la 8, con la 8 caída no muestra error y la coordinación no pide la 8 en P2 (US-191).
- **SC-057** Volver a P2, P5, P6 o P7 ya vistas dibuja sus datos en el primer render, sin esqueleto, y las vuelve a pedir. Una falla pasajera deja lo dibujado sin mensaje, otro 4xx lo borra con su detail y el 401 lleva a P1 (US-192).
- **SC-058** Ninguna clave de la aplicación queda en el almacenamiento del navegador. `localStorage`, `sessionStorage` y `history.state` no guardan datos de las rutas en Vitest, y el preflight rechaza cualquier mención de IndexedDB en `src/` (US-193).
- **SC-059** Otra cuenta nunca ve en su primer render datos de la anterior, una respuesta que vuelve tras un cambio de época no entra a la memoria, toda escritura vacía la memoria salga como salga, y guardar el borrador o consultar un enlace no la vacían (US-193).
- **SC-060** Tras la llegada, P6 del profesor y P2, P5 y P6 de la coordinación abren con sus datos en el primer render, y la precarga del menú no pide ninguna ruta de P8 a P10 (US-194).
- **SC-061** Ningún render de P2, P5, P6 ni P7 muestra `[data-componente="espera"]`, el esqueleto lleva el texto de espera de hoy para el lector de pantalla y no anima con movimiento reducido, y a 375 y 1100 px no hay desborde horizontal (US-195, US-196).
- **SC-062** La suite de Vitest del Front pasa con la de partida (998 aprobadas y 1 pendiente) más las pruebas de `tests/spec019/`, y la matriz de cumplimiento del Back pasa con `--comprobar` sin cambiar títulos de escenarios ni de pruebas (FR-095, FR-096).
- **SC-063** En Preview y en Production, la recarga de `#/secciones` muestra las rutas 2, 18, 4 y 8 en paralelo en las herramientas de red y P2 sin el aviso naranja, con la verificación anotada en `audit.md` (FR-097).

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| D-88 | ¿La cabecera y `main` muestran un armazón mientras responden la ruta 2 y la 18 (C-196)? | No. `main` sigue vacío, como fija la enmienda del 2026-12-07 del ADR-004. Alternativa, reservar la fila del menú y un esqueleto sin título, con enmienda del ADR-004 y una decisión sobre la cookie vencida | Jefferson |
| D-89 | ¿P4 desde «Ver resultado» pide la ruta 13 y la 14 junto con la 7 (C-197a)? | No. La cadena 7, 13 y 14 sigue en serie, con el orden de la spec 005 y de J-97. Alternativa, pedirlas juntas con enmienda fechada de las specs 005 y 015 | Jefferson |
| D-90 | ¿Se recuerdan en la pestaña los datos de la ruta 28 del tablero (P8 a P10) y llevan esqueleto (C-197b)? | No. El tablero guarda solo la carrera y la selección. Alternativa, recordarlos con la misma época y un esqueleto debajo del selector de carrera | Jefferson |
| J-133 | ¿Se contrata que Neon no se duerma (opción 4)? | No. El plan Launch cuesta unos US$19,35 al mes por 0,25 CU todo el mes más US$0,35 por GB-mes. Alternativa, contratarlo si la medición posterior lo justifica | Jefferson |
| J-134 | ¿El arranque desde la raíz o con un fragmento desconocido precarga algo? | No, solo la ruta 2 y la 18. Alternativa, pedir la 4, la 8 y la 17, con el 403 de la 17 para el profesor | Jefferson |
| J-135 | ¿Todo 401 sube la época de los datos? | Sí, de cualquier ruta y aunque esté callado. Alternativa del crítico de completitud, subirla solo si la generación con que salió la petición es la actual | Jefferson |
| J-136 | ¿Desde dónde sale la precarga de la llegada al ingresar o activar? | Desde `alIngresar` y `alActivar` de App. Alternativa de la lente de verificabilidad, desde `Ingreso.tsx` y `ActivarCuenta.tsx` apenas vuelve el 200 de la ruta 1 o la 27, que ahorra una ida y vuelta más | Jefferson |
| J-137 | ¿Qué hace la actualización de P2 del profesor si vuelve la 4 y falla la 8? | Lo de FR-002 de la spec 007, la 8 se perdona como lista vacía y las filas quedan sin «Ver por qué se rechazó» hasta la visita siguiente. Alternativa, conservar la ruta 8 dibujada antes | Jefferson |

### Decisiones de arquitectura de la auditoría

| ID | Decisión | Veredicto |
| --- | --- | --- |
| AD-253 | `src/servicios/precarga.ts` con clave de recurso y periodo, y «sin periodo» igual al vigente de la ruta 18, con el alias fijado antes de `setEstadoPeriodo`, resuelto al leer y con la 12 y la 17 descartadas si su `periodo` no es el pedido | SE_SOSTIENE con tres condiciones |
| AD-254 | Entrada en curso compartida por clave y época, vaciada al invalidar y borrada al rechazar, con `avisarVencimiento` para el 401 de una promesa silenciosa que consume una pantalla | SE_SOSTIENE con sus tres fallas cerradas |
| AD-255 | Una época de los datos propia en `api.ts` sella cada lectura con la época con que salió, en lugar de la generación de sesión, que solo sube con el ingreso | CAMBIAR, se aplica |
| AD-256 | Toda no GET sube la época en un `finally` salga como salga, todo 401 la sube, e `invalida: false` solo en `guardarBorrador` y `consultarEnlace` | CAMBIAR, se aplica |
| AD-257 | El arranque precarga el fragmento antes de conocer el rol con un mapa cerrado y en silencio | SE_SOSTIENE |
| AD-258 | La llegada se precarga en `alIngresar`, después del `if` de `retenido`, y en `alActivar`, con `avisar=true` | SE_SOSTIENE |
| AD-259 | La precarga del menú sale desde App al resolver la llegada, con `setTimeout(…, 0)`, una vez por `${epoca}|${periodo}` y sin P8 a P10. Enmienda del 2026-12-10 (revisión de la spec 019). El temporizador exige además `conLlegada` y la época anotada antes de precargar, así que no sale en la sesión recuperada por AD-22 ni tras salir e ingresar con la misma cuenta. Segunda enmienda del 2026-12-10. Una escritura de la misma sesión durante la llegada no la pierde, porque App reintenta con la época nueva | SE_SOSTIENE con el disparador del crítico |
| AD-260 | Las pantallas leen la memoria en su estado inicial con un gancho que exige todas sus claves en la misma época | SE_SOSTIENE con el gancho único |
| AD-261 | Con algo dibujado, el status 0, el 429 y los 5xx lo mantienen sin mensaje, otro 4xx lo borra con su detail y el 401 sigue su camino | CAMBIAR, se aplica |
| AD-262 | P2 del profesor pide la ruta 4 y la 8 a la vez, con la 8 perdonada e ignorada si la 4 viene vacía | SE_SOSTIENE |
| AD-263 | Un Esqueleto reemplaza a `Espera` en P2, P5, P6 y P7, y `Espera` sigue en P4, P8 a P10 y P11 | SE_SOSTIENE. P4 y P8 a P10 quedan como D-89 y D-90 |
| AD-264 | El armazón de la cabecera y de `main` desde el primer dibujo (C-196) | DUDOSA. No se hace y queda como D-88 |
| AD-265 | La memoria vive en una variable del módulo, se vacía en `salir()`, en el oyente del 401 y en el `afterEach` de las pruebas, y `leer()` exige `haySesionMarcada()` | SE_SOSTIENE con sus dos huecos cerrados |
| AD-266 | El `<p role="status">` del conteo de P7 (`Avance.tsx:167`) puede reanunciar el conteo cuando una actualización lo cambia, y se acepta | Del líder |
| AD-267 | `haySesionMarcada` se mueve a un servicio y `src/App.tsx` la reexporta para `tests/App.test.tsx:4` | Del líder |
| AD-268 | El preflight del Front rige `precarga.ts`, sin nombrar el almacenamiento del navegador, sin `fetch` y sin cadenas que empiecen con «/» sin «/api» | Del líder |
| AD-269 | En P2, P5, P6 y P7 el Esqueleto es la región de espera, con `role="status"`, `aria-busy="true"` y el texto de hoy en `sr-only`, y sus cajas van `aria-hidden`. Enmienda del 2026-12-10 (revisión de la spec 019). `aria-busy="true"` pasa al contenedor `aria-hidden` de las cajas, porque en la región que anuncia la espera un lector que lo respeta podría no anunciarla nunca. `EsqueletoDeLaMeta` de P4 (spec 015) no cambia | Del líder, entre las dos formas que propone la lente de verificabilidad |
| AD-270 | C-198 se disuelve en tareas y criterios, con el retraso por ruta de `e2e/api_simulada.ts` y las mediciones a 375 y 1100 px. Enmienda del 2026-12-10. El retraso por ruta es una compuerta por ruta (`retener` y `soltar`) | Del líder |
| AD-271 | La limpieza del efecto de arranque no cancela la precarga, y el segundo efecto de StrictMode se une a la entrada en curso | Del líder |
| AD-272 | Enmienda del 2026-12-10 (revisión de la spec 019). Cada respuesta guardada lleva su hora de llegada. Una sin consumir se entrega sin volver a pedir solo si llegó hace 30 s o menos, y `leer()` no devuelve una que llegó hace más de 10 minutos, para que una precarga de la mañana no se muestre por la tarde sin ponerse al día | Del líder, sobre el hallazgo 0 de la revisión |
| AD-273 | Enmienda del 2026-12-10 (revisión de la spec 019). La memoria se vacía cuando la pestaña vuelve a verse después de estar oculta (`visibilitychange` a `visible`), con un oyente registrado una vez en `precarga.ts`, porque la cookie compañera no distingue cuentas. Se conserva el vigente de la ruta 18 y se descartan las lecturas en curso | Del líder, sobre los hallazgos 2 y 24 de la revisión |
| AD-274 | Enmienda del 2026-12-10 (revisión de la spec 019). La precarga del menú espera la llegada del rol con `precargar(recursosDeLlegada(u), periodo)`, que se une a la lectura en curso o a lo guardado y no repite la petición. Si la sesión se abrió desde un fragmento, la llegada no salió todavía y esa llamada la pide, y se acepta | Del líder, sobre el hallazgo 17 de la revisión |
| AD-275 | Enmienda del 2026-12-10 (revisión de la spec 019). Las cajas del esqueleto fuera de una tarjeta son `linea`, todas toman `GrayText` con colores forzados, y las formas de P5, P6 y P7 se miden en el humo como la de P2 | Del líder, sobre los hallazgos 9 a 11 de la revisión |

## Dependencias

- La versión 0.8.0 en Production (Back 1ca6dea y Front bb2847c) y `develop` del Front en 099b769, con la suite de partida de 998 pruebas aprobadas y 1 pendiente («npm run build && npx vitest run»).
- La matriz de cumplimiento del Back y su CI, que clona la rama del Front del mismo nombre, así que la rama del Front se empuja antes que la del Back.
- La spec 007 (FR-002 y US-59), la 008 (US-81 y BR-PERIODO-05), la 011 (AD-242 y la memoria del tablero), la 015 (`EsqueletoDeLaMeta`) y la 018 (P11 y `activarCuenta`).

## Supuestos

- El backend sin periodo usa el mismo vigente que devuelve la ruta 18, como comprueba el crítico en `app/rutas/periodos.py:32` y las rutas 4, 8, 12 y 17.
- Un 401 de una ruta distinta de la 2 no trae Set-Cookie, así que las precargas no necesitan esperar al cierre de sesiones en curso.
- El tamaño de la ruta 8 y de la 12 de una coordinación de carrera cabe en la memoria de la pestaña sin efecto visible. No está medido.
- Las mediciones de alto y de ancho se aceptan con una tolerancia que fija la tarea del humo, porque la tarjeta real varía con su contenido.

## Fuera de alcance

- El armazón de la cabecera y de `main` durante la ruta 2 y la 18 (C-196, D-88).
- P4 desde «Ver resultado» con la cadena 7, 13 y 14 en paralelo (C-197a, D-89), y el lugar del análisis por indicador de P4.
- La memoria de los datos de la ruta 28 y el esqueleto de P8 a P10 (C-197b, D-90).
- Que Neon no se duerma, con el plan Launch (opción 4, J-133).
- La precarga desde la raíz o con un fragmento desconocido (J-134).
- Cambios en las rutas, la base, las migraciones, los controles o el contrato de la API.
