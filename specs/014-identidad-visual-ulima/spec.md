# Feature Specification: Identidad visual de la Universidad de Lima en el Front

**Feature Branch**: `docs/014-identidad-visual-ulima` del Back (spec, sin push), con la implementación en `feat/014-identidad-visual-ulima` del Front después de la aprobación
**Created**: 2026-12-05
**Status**: Aprobada por Jefferson en el chat el 2026-12-05 («Apruebo la spec 014»), con los cuatro cambios al boceto que propone la auditoría (botones en minúscula normal, ámbar del paso actual, azules de los datos y sin favicon) y D-71 y J-88 a J-94 en sus valores provisionales. `develop` sigue congelada hasta el 12-12-2026 (J-56 y J-81), así que nada de esta spec se fusiona antes
**Input**: «Mejora la UX/UI de todo el Front de Medición ABET con la identidad visual de la Universidad de Lima (https://www.ulima.edu.pe/): colores, tipografía, encabezado, botones, tablas, formularios y mensajes, en todas las pantallas (P1 a P8 y las demás).» Jefferson aprueba la dirección visual del boceto el 2026-12-05 («con el logo tambiém») y autoriza descargar el logo oficial

## Épica

> **EP-14. Identidad visual de la Universidad de Lima (propuesta).** El sistema visual de la spec 008 (US-81, US-82 y FR-017) usa un azul institucional, una letra con serifa en los títulos y fuentes del sistema en el cuerpo. Esta épica cambia sus valores por los de la Universidad de Lima, medidos en su sitio el 2026-12-05 (naranja #FF5117, texto #1D1D1B, grises #F4F4F4 y #DEDEDE, letra DIN, títulos en mayúsculas y en negrita, encabezado blanco con el logo y una franja naranja en el borde), sin cambiar ningún texto, flujo, ruta ni atajo de teclado, con contraste AA y sin recursos de otro dominio.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999. La spec no toca el Back, la base ni Neon, y sus escenarios los prueban Vitest y Playwright en el Front.

Prefijos e identificadores. La épica continúa la numeración (EP-14). Las historias siguen desde US-119, porque la spec 013 llega a US-118 en su rama. Las decisiones de la carrera siguen desde D-71 y las de Jefferson desde J-88. Las decisiones del crítico son AD-145 a AD-158. El registro de decisión de arquitectura del Front es ADR-013 (propuesto), porque ADR-011 y ADR-012 viven en ramas.

Siglas y términos. Las de las specs 001 a 010 valen aquí. AA es el nivel de conformidad de las pautas de accesibilidad para el contenido web (Web Content Accessibility Guidelines, WCAG) 2.2 que pide 4,5 a 1 en el texto normal y 3 a 1 en los componentes y gráficos. Un token es un valor literal del bloque `@theme` de `src/index.css` (FR-017 de la spec 008). El gráfico vectorial escalable (Scalable Vector Graphics, SVG) es el formato del logo. DIN es la familia tipográfica de la norma alemana que usa la universidad, en su versión comercial DIN Next LT Pro.

Los escenarios viven en `specs/014-identidad-visual-ulima/aceptacion/`, en español (`# language: es`), en cuatro archivos. `identidad_visual.feature` contiene US-119, US-121 y US-122, `encabezado_ulima.feature` US-120, `pantallas_ulima.feature` US-123 y `tarjeta_de_ingreso.feature` US-288, de la enmienda del 2026-12-10. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| Tokens de `src/index.css` | papel, tinta, tinta-suave, línea, borde-campo, institucional, institucional-hondo, pendiente-texto, pendiente-fondo, espera-fondo, `--font-sans`, `--font-titulo`, `--radius-tarjeta` y el token nuevo `marca` | Los nombres de los tokens, superficie, sobre-institucional, foco, ocre, ahora, hecho, corregir, error, aviso y confirmación |
| `src/componentes/estilos.ts` | `boton`, `botonSecundario`, `campo` y `paresDeComponente` | `tarjeta`, la lista de `paresDeTexto` y el nombre de cada clase |
| Encabezado de `src/App.tsx` | Fondo blanco de ancho completo, logo, nombre en mayúsculas, menú en mayúsculas con subrayado naranja y franja como borde de la página | El orden del foco, los rótulos del menú, el selector de periodo y `aria-current` |
| `public/logo-ulima.svg` | Archivo nuevo, copia saneada del logo oficial | Ningún otro archivo de `public/`, salvo el ícono de la pestaña que suma la enmienda J-184 |
| `public/icono-abet.svg` e `index.html` | Desde la enmienda del 2026-12-11 (J-184), el ícono de la pestaña y su único enlace `rel="icon"` | El logo oficial, que no se recorta para la pestaña |
| `Titulo.tsx` | Mayúsculas por CSS y negrita | El texto, el nivel 1 y el foco al montar |
| Mensajes, espera y tarjetas de estado | Borde completo del color del tono en vez de la barra lateral | Sus roles `alert` y `status`, sus textos y sus colores de tono |
| Tablas | Cabecera en mayúsculas de 12 px | Las columnas, su `scope` y la región que se desplaza |
| Gráficos de P6 y P8 | Fondo de las barras #E6E6E6 y contorno blanco de la línea de la meta | El verde y el ámbar de la meta, los azules de los niveles y de los tramos |
| `src/pantallas/Avance.tsx` (P7) | Nada, porque lo cambia `feat/012-zip-r17-coordinacion` | Toma los colores por los tokens |
| Textos, rutas, flujos y el Back | Nada | La matriz de cumplimiento de la spec 008 no cambia |

## Clarifications

### Enmienda del 2026-12-10, P1 como el ingreso de IQBF

Pedido de Jefferson del 2026-12-10, con una captura del ingreso del sistema de IQBF de la universidad: «cambia el login, por algo así». La captura muestra una tarjeta blanca centrada sobre un fondo claro, con el logo de la Universidad de Lima, una línea vertical y la sigla «IQBF» en grande, la frase del sistema en negrita, una franja naranja de lado a lado, los campos «Correo institucional» y «Contraseña» con su rótulo encima, un botón «Mostrar» junto a la contraseña, un botón naranja ancho «Ingresar» y el enlace «¿Olvidó su contraseña?» centrado debajo.

- Q: ¿Qué cambia en P1? → A: P1 deja el encabezado común y el borde naranja de la página, y muestra una tarjeta centrada en la ventana. La cabecera de la tarjeta lleva el logo, una línea vertical, la sigla «ABET» en grande y la frase «Carga del R-17» en negrita, y debajo va la franja `marca` de lado a lado. El formulario conserva el correo, la contraseña e «Ingresar», con el rótulo «Correo institucional» y un botón «Mostrar» que deja ver la contraseña escrita (US-288, J-177).
- Q: ¿De dónde salen la sigla y la frase? → A: Del nombre del sistema que muestran hoy la cabecera y el título del documento, «ABET ULIMA, carga del R-17» (`MarcaDelSistema` de `src/App.tsx` e `index.html` del Front). «ABET» ocupa el lugar de «IQBF», la frase toma el resto del nombre y «ULIMA» queda dicho por el logo. Las pantallas con sesión y P11 conservaban el nombre completo en su encabezado hasta la enmienda del 2026-12-11 (J-183), que lo deja en «ABET ULIMA».
- Q: ¿Por qué no aparece «¿Olvidó su contraseña?»? → A: Ninguna historia lo respalda. La recuperación por correo con código (US-20 de la spec 001) espera el dominio y la cuenta de Resend de Jefferson, la spec 018 la deja fuera de su alcance y las cuentas se activan por enlace. En su lugar queda, dentro de la tarjeta y bajo el formulario, el párrafo de D-85 (US-166 de la spec 018), que manda a la coordinación de la carrera a quien olvidó su contraseña.
- Q: ¿Qué pasa con el título «Ingreso»? → A: Sigue como el `h1` de P1 que recibe el foco al montarse, para que el lector de pantalla anuncie la pantalla, pero va oculto a la vista (`sr-only`), porque la captura no lo muestra y la cabecera de la tarjeta ya dice qué sistema es.
- Q: ¿Qué no cambia? → A: La ruta del ingreso, los mensajes de la API, el correo que se conserva y la contraseña que se vacía tras un fallo (US-81 de la spec 008), el aviso de la sesión vencida, P4 oculta bajo el ingreso con su texto sin guardar (AD-22), los tokens, P11 y las pantallas con sesión. «Ingresar» sigue en `institucional` con texto blanco, porque el texto blanco sobre `marca` no llega a 4,5 a 1 (J-89).

### Enmienda del 2026-12-11, el nombre del sistema sin «carga del R-17»

Pedido de Jefferson del 2026-12-11, con una captura de la cabecera de P2 a P10 donde marca «, CARGA DEL R-17» junto a «ABET ULIMA»: «quita del título».

- Q: ¿Qué cambia? → A: El nombre del sistema en la cabecera de las pantallas con sesión y de P11 (`MarcaDelSistema` de `src/App.tsx` del Front) y el título del documento (`index.html`) pasan de «ABET ULIMA, carga del R-17» a «ABET ULIMA» (J-183). Las mayúsculas siguen siendo de CSS (FR-007).
- Q: ¿Qué no cambia? → A: La tarjeta de P1 conserva la sigla «ABET» y la frase «Carga del R-17» (FR-014 y J-177), que el pedido no nombra. El logo, el menú, la cuenta, «Salir» y el ancho de la cabecera quedan igual, y el asunto del correo de activación ya decía «ABET ULIMA».

### Enmienda del 2026-12-11, el ícono de la pestaña

Pedido de Jefferson del 2026-12-11, con una captura de la pestaña del navegador, que muestra el globo genérico junto al título: «qué logo sería bueno para el sistema? y qué título?». De las tres opciones dibujadas (la estrella de la universidad, barras con la meta y un monograma «A»), eligió la segunda: «aplica la opción 2».

- Q: ¿Qué cambia? → A: La pestaña muestra el ícono `public/icono-abet.svg`, enlazado una sola vez desde `index.html` con `rel="icon"` y `type="image/svg+xml"` (J-184, FR-015). Es un cuadrado `institucional` (#C93C0C) con tres barras blancas que suben y una línea de la meta en `tinta` (#1D1D1B) que la tercera barra pasa y la segunda no, que es lo que el sistema muestra: el logro de cada sección frente a la meta.
- Q: ¿Por qué no la estrella de la universidad? → A: La revisión de las historias la dejó fuera (C-14 y AD-158), porque ninguna historia la pedía y sumaba otro uso de la marca, cuyo permiso sigue en D-71. El ícono nuevo no usa la estrella ni el naranja `marca`, y la pestaña se distingue de las otras páginas de la universidad que el profesor tenga abiertas.
- Q: ¿Qué no cambia? → A: El título del documento sigue siendo «ABET ULIMA» (J-183), el logo de la cabecera y de la tarjeta de P1 sigue siendo `public/logo-ulima.svg`, y no se suman tokens, archivos PNG ni ICO, ni recursos de otro dominio (FR-013).

### Session 2026-12-05

- Q: ¿Por qué no se usa el naranja #FF5117 en los botones, como en el sitio de la universidad? → A: El texto blanco sobre #FF5117 da 3,26 a 1 y no llega a 4,5. El botón usa #C93C0C, que da 5,08 a 1 con el texto blanco y se lee como el mismo naranja más hondo. #FF5117 queda en la franja y en el subrayado del menú, sobre blanco (J-89).
- Q: ¿Por qué no se descarga la letra DIN Next LT Pro? → A: Es comercial y J-59 prohíbe los servicios de fuentes de terceros. La pila nombra DIN Next LT Pro por si el equipo la tiene, sigue con Bahnschrift, la DIN de Windows 10 y 11, y en los títulos con DIN Alternate, que en macOS trae solo negrita (J-88).
- Q: ¿Por qué cambian las mayúsculas respecto del boceto? → A: El crítico de arquitectura muestra que un botón largo en mayúsculas, como «Ver la carga de la sección 701 de 5643», se parte en dos líneas a 375 px y se lee peor. Las mayúsculas quedan en el nombre del sistema, el menú, el título de cada pantalla y las cabeceras de tabla, y los botones van en minúscula normal con negrita (J-91).
- Q: ¿Por qué el paso «Ahora» de P2 y SIN_CARGA de P7 conservan el ámbar? → A: Con el naranja del boceto, el anillo del paso actual se confunde con el botón de la acción, y en P7 SIN_CARGA queda cerca del rojo de CON_RECHAZO (J-93).
- Q: ¿Por qué los gráficos conservan sus azules? → A: El gris ya significa «pendiente» o «desactivado» en el sistema, y dos de los grises del boceto apenas se distinguen entre sí. El fondo de las barras sí pasa al gris de la universidad (J-92).
- Q: ¿El logo puede ir al repositorio público? → A: Jefferson autoriza descargarlo y usarlo el 2026-12-05. El logo está publicado en el sitio de la universidad, y su uso en `develop` espera a que Jefferson confirme con la oficina de imagen institucional (D-71). Empujar la rama lo publica en GitHub, así que el push también espera su permiso.

## User Scenarios & Testing *(mandatory)*

### US-119: Paleta y tipografía de la universidad con contraste AA (Priority: P1)

Como profesor o coordinación, quiero los colores y la letra de la Universidad de Lima con buen contraste, para reconocer el sistema como de la universidad y leer cada pantalla sin esfuerzo.

**Why this priority**: Es la base de las demás historias y la condición de contraste AA del pedido. Sin los tokens nuevos ninguna pantalla cambia.

**Independent Test**: `tests/spec008/sistema_visual.test.tsx` y su nueva sección de la spec 014 calculan la razón de cada par con los tokens de `src/index.css`, sin navegador.

**Base**: ninguna tabla. `src/index.css` (`@theme`), `src/componentes/estilos.ts` (`paresDeTexto` y `paresDeComponente`) y `src/servicios/contraste.ts`.

**Pantalla**: todas, de P1 a P8.

**Acceptance Scenarios** (`identidad_visual.feature`): los colores cumplen AA en cada par que usan las pantallas; el naranja de la marca solo decora sobre blanco; ningún par queda fuera de la lista revisada; la letra DIN sale de las fuentes del sistema sin descargar nada; el anillo de foco se ve junto al botón naranja.

---

### US-120: Encabezado con el logo oficial, el menú y la franja naranja (Priority: P1)

Como profesor o coordinación, quiero ver el logo de la Universidad de Lima y la pantalla en la que estoy en un encabezado como el del sitio de la universidad, para saber que uso el sistema oficial y no perderme en el menú.

**Why this priority**: El encabezado es lo primero que se ve en cada pantalla, y el logo es la parte del pedido que Jefferson aprueba de forma expresa («con el logo tambiém»).

**Independent Test**: Vitest abre Ingreso, P2 y P8 y busca la imagen con el nombre «Universidad de Lima», y una prueba lee `public/logo-ulima.svg` como texto. Playwright mide el subrayado, la franja y el orden del foco.

**Base**: ninguna tabla. `src/App.tsx` (encabezado y `botonDelMenu`), `public/logo-ulima.svg` (nuevo), `e2e/visual.spec.ts` y `tests/pantallas/Cargas.test.tsx`, que exige que todo enlace apunte a `/api/`.

**Pantalla**: el encabezado común de Ingreso y de P2 a P8.

> **Cambio del 2026-12-10 (US-288).** Ingreso deja el encabezado común y el borde naranja de la página, y su logo va en la cabecera de su tarjeta. El primer escenario de `encabezado_ulima.feature` ya no lleva la fila de Ingreso, que pasa a `tarjeta_de_ingreso.feature`. El encabezado común sigue igual en P2 a P8, mientras la sesión se resuelve y en P11.

**Acceptance Scenarios** (`encabezado_ulima.feature`): el encabezado muestra el logo servido desde el mismo origen en Ingreso, P2 y P8; el logo es un SVG saneado y sin código; la pantalla actual se subraya en naranja sobre el encabezado blanco; la franja decora el borde sin tapar el contenido a 375, 768 y 1100 px; el foco empieza en «Salir» y no pasa por el logo ni la franja.

---

### US-121: Botones, campos y mensajes con la identidad de la universidad (Priority: P1)

Como profesor o coordinación, quiero botones, campos y mensajes con la forma y los colores de la universidad, para reconocer la acción principal y entender cada aviso como antes.

**Why this priority**: El pedido nombra botones, formularios y mensajes, y el botón principal es la acción que cada pantalla propone.

**Independent Test**: Vitest lee las clases de `estilos.ts`, de `Mensaje.tsx`, de `Espera.tsx`, de `ComoVaSuSeccion.tsx` y de las tarjetas de estado de `ResultadoCarga.tsx`, y abre P3 con un archivo que no es .xls.

**Base**: ninguna tabla. `src/componentes/estilos.ts`, `Mensaje.tsx`, `Espera.tsx`, `ComoVaSuSeccion.tsx` y `src/pantallas/ResultadoCarga.tsx`.

**Pantalla**: P2 a P8, con los campos de Ingreso y P3.

**Acceptance Scenarios** (`identidad_visual.feature`): el botón principal es naranja y el secundario blanco, los dos en minúscula normal; mensajes, espera y tarjetas de estado llevan un borde completo y no una barra lateral; los campos conservan la etiqueta, el orden y el error de hoy.

---

### US-122: Tablas y gráficos que conservan su significado (Priority: P2)

> **Cambio del 2026-12-09, spec 011.** P8 pasa a replicar «Resumen Curso» del tablero con el estilo de Power BI, sin la barra de dos tramos ni `TRAMOS`. Queda retirado el escenario «La línea de la meta se ve sobre cualquier tramo de la barra de P8». «Las cabeceras de las tablas van en mayúsculas de 12 px y su nombre no cambia» se comprueba en la tabla de P4 (cabecera «Estado»), porque la tabla del tablero lleva el estilo de Power BI (`design-system/abet-ulima/pages/tableros.md` del Front), y «Los colores de los gráficos conservan su significado» lee solo `COLORES` de P6. El resto de esta historia es el texto vigente hasta esa fecha y se conserva como registro.

Como coordinación que revisa P8 o profesor que revisa P6, quiero tablas con la cabecera de la universidad y gráficos que conserven sus colores de meta, para leer los resultados igual que antes y ver la meta en cualquier barra.

**Why this priority**: El pedido nombra las tablas, pero sus columnas y sus datos ya funcionan, así que el cambio es de lectura y no de uso.

**Independent Test**: Playwright lee el estilo calculado de las cabeceras de P8. Vitest lee `COLORES` y `TRAMOS` y la clase de la línea de la meta.

**Base**: ninguna tabla de la base. `src/index.css` (regla de `thead th` en `@layer base`), `TablaRechazos.tsx`, `ComoVaSuSeccion.tsx`, `src/pantallas/MisLogros.tsx` (`COLORES`) y `src/pantallas/ResumenCurso.tsx` (`TRAMOS`).

**Pantalla**: P4, P6 y P8.

**Acceptance Scenarios** (`identidad_visual.feature`): las cabeceras van en mayúsculas de 12 px y su nombre no cambia; los colores de los gráficos conservan su significado; la línea de la meta se ve sobre cualquier tramo de la barra de P8 (*retirado el 2026-12-09, porque P8 ya no dibuja esa barra*).

---

### US-123: Cada pantalla de P1 a P8 toma la identidad sin cambiar textos ni uso (Priority: P1)

Como profesor o coordinación que ya conoce el sistema, quiero que cada pantalla se vea como la universidad sin que cambie ningún texto, paso ni atajo de teclado, para seguir registrando como antes.

**Why this priority**: El pedido exige que ningún flujo ni texto cambie y que las pruebas sigan en verde, y AGENTS.md del Front exige que cada pantalla nombre la historia que la justifica.

**Independent Test**: Playwright abre las ocho pantallas y busca su título con `exact`. Corren sin cambios las pruebas de rótulos de la spec 008 y las de US-82 de `e2e/visual.spec.ts`.

**Base**: ninguna tabla. `src/componentes/Titulo.tsx`, `e2e/visual.spec.ts`, `e2e/humo_resumen.spec.ts` y `tests/spec008/sistema_visual.test.tsx`.

**Pantalla**: Ingreso y P2 a P8, con P7 por los tokens.

**Acceptance Scenarios** (`pantallas_ulima.feature`): cada pantalla toma la identidad con su título intacto; los rótulos y textos fijados no cambian; a 375 px ninguna pantalla se desplaza de lado y cada control mide al menos 24 px; la identidad no suma movimiento; ningún correo se muestra en el cuerpo de P8, en minúsculas ni en mayúsculas.

> **Cambio del 2026-12-10 (US-288).** El título «Ingreso» de P1 sigue siendo su `h1` y recibe el foco, pero va oculto a la vista, y el rótulo del correo pasa a «Correo institucional».

---

### US-288: P1 en una tarjeta centrada, como el ingreso de IQBF (Priority: P2)

Como profesor o coordinación que entra al sistema, quiero un ingreso en una sola tarjeta con el logo de la universidad, el nombre del sistema y el formulario, como el de IQBF, para reconocer el sistema oficial y entrar sin distracciones.

**Why this priority**: Es un pedido de Jefferson del 2026-12-10 sobre la primera pantalla que ven todos los usuarios, y no cambia ningún comportamiento de la API.

**Independent Test**: Vitest muestra P1 sin sesión y encuentra la tarjeta con el logo, la sigla, la frase, la franja, los dos campos con su rótulo, «Mostrar», «Ingresar» y el párrafo de D-85, y no encuentra el encabezado común ni «¿Olvidó su contraseña?». Playwright mide la tarjeta centrada, sin desborde y con controles de al menos 44 px a 375 y a 1280 px.

**Base**: ninguna tabla. `src/pantallas/Ingreso.tsx` y la rama sin sesión de `src/App.tsx`, `design-system/abet-ulima/MASTER.md` y las pruebas de P1 de `tests/` y `e2e/` del Front.

**Pantalla**: P1 Ingreso.

**Acceptance Scenarios** (`tarjeta_de_ingreso.feature`, 8 escenarios): la tarjeta muestra el logo, la sigla, la frase y la franja; P1 no muestra el encabezado común ni el borde de la página; los campos llevan su rótulo y el foco sigue el orden visual; «Mostrar» deja ver la contraseña y «Ocultar» la vuelve a esconder; un ingreso fallido esconde otra vez la contraseña y conserva el correo; el aviso de la sesión vencida va dentro de la tarjeta; P1 no ofrece «¿Olvidó su contraseña?» ni ningún enlace; la tarjeta queda centrada y sin desborde a 375 y a 1280 px.

---

### Edge Cases

- Un equipo sin ninguna DIN muestra la letra del sistema, como en el Linux de la integración continua. Las pruebas no dependen de la fuente instalada.
- Un título largo en mayúsculas, como «Avance del registro del curso», no desborda a 375 px, porque la prueba de desborde lateral corre en P7.
- La rama 012 cambia `Avance.tsx`. Si entra antes que la 014, su botón del .zip toma el estilo nuevo por `botonSecundario`, y la captura de P7 se rehace.
- Un navegador que no carga el SVG muestra el texto alternativo «Universidad de Lima», y el nombre del sistema sigue visible a su lado.
- Con una cookie compañera y la sesión vencida, la página muestra el encabezado común sin la cuenta mientras responde la ruta 2, y con el 401 pasa a la tarjeta de P1 sin encabezado (US-288).

## Requirements *(mandatory)*

- **FR-001** Los tokens de `src/index.css` toman los valores de la tabla de Key Entities, conservan sus nombres y suman `marca`. El comentario del bloque deja de nombrar el azul y no escribe la cadena de la regla de fuentes que prohíbe la prueba de recursos.
- **FR-002** `--font-sans` es `"DIN Next LT Pro", Bahnschrift, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif` y `--font-titulo` es `"DIN Next LT Pro", Bahnschrift, "DIN Alternate", system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`, sin declarar fuentes ni sumar archivos de fuentes (J-59 y J-88).
- **FR-003** `marca` solo aparece como borde de la página, subrayado del menú y, desde la enmienda del 2026-12-10, franja de la tarjeta de P1, sobre la superficie blanca, y nunca como color de texto (J-89).
- **FR-004** El anillo de foco conserva #1A5FD0 y su separación de 2 px, y `paresDeComponente` suma el foco contra la superficie.
- **FR-005** El encabezado es blanco y de ancho completo, con `public/logo-ulima.svg` como `<img>` de ancho y alto declarados y nombre «Universidad de Lima», sin enlace y sin foco, seguido del nombre del sistema, la cuenta y «Salir». La página lleva un borde superior #FF5117 de 4 px por debajo de 768 px y un borde izquierdo de 8 px desde 768 px, sin nodos nuevos (AD-152). Desde la enmienda del 2026-12-10, P1 no lleva este encabezado ni este borde (FR-014).
- **FR-006** `boton` usa el fondo institucional con texto blanco en negrita, `botonSecundario` el fondo blanco con borde y texto tinta, y los dos llevan un radio de 4 px. `campo` y `tarjeta` llevan un radio de 2 px. Mensajes, espera, la franja de ComoVaSuSeccion y las tarjetas de estado de P4 y P5 llevan un borde completo de 1 px del color de su tono y ninguna barra lateral.
- **FR-007** Las mayúsculas son de CSS y solo van en el nombre del sistema, los botones del menú, el título de nivel 1 de cada pantalla y las cabeceras `thead th` (J-91). Los botones y los títulos de nivel 2 y 3 no van en mayúsculas.
- **FR-008** El fondo de las barras de P6 y P8 es #E6E6E6, el verde #047857, el ámbar #B45309, los niveles de P6 y los tramos de P8 no cambian, y la línea de la meta lleva un contorno blanco de 1 px (J-92).
- **FR-009** `src/pantallas/Avance.tsx` no cambia (AD-155).
- **FR-010** Ningún texto que muestra una pantalla cambia, salvo el rótulo «Correo institucional» y el botón «Mostrar» de P1 que suma la enmienda del 2026-12-10 (FR-014), y las pruebas de Vitest y de Playwright vigentes pasan sin cambiar sus textos esperados. Si cambia un texto que revisa el Back, se corre `python scripts/matriz_cumplimiento.py --front <ruta del Front> --comprobar` en el Back.
- **FR-011** La spec no suma transiciones ni animaciones, y el bloque de `prefers-reduced-motion` se conserva.
- **FR-012** Las guardias negativas de correos de `e2e/humo_resumen.spec.ts` ignoran mayúsculas (bandera `i`).
- **FR-013** El Front no suma dependencias ni recursos de otro dominio, y la prueba de recursos de la spec 008 sigue en verde.
- **FR-014** Enmienda del 2026-12-10 (US-288, J-177). Sin sesión, P1 es una tarjeta `tarjeta` sin relleno propio, de hasta 480 px de ancho, centrada en la ventana en horizontal y en vertical sobre el papel, sin el encabezado común ni el borde `marca` de la página. Su cabecera lleva `public/logo-ulima.svg` como `<img>` de 36 px de alto por debajo de 360 px, de 40 px desde 360 px y de 48 px desde 640 px, sin enlace y sin foco, una línea vertical `linea` y la sigla «ABET» en `font-titulo` negrita, y debajo la frase «Carga del R-17» en negrita. Sigue una franja `marca` de 4 px de lado a lado, oculta para el lector de pantalla. El cuerpo lleva el `h1` «Ingreso» oculto a la vista con el foco al montarse, el aviso de la sesión vencida, los campos «Correo institucional» y «Contraseña» con su rótulo encima, el botón secundario «Mostrar» junto a la contraseña, el mensaje de error, «Ingresar» a todo el ancho y el párrafo de D-85. «Mostrar» cambia el campo a texto y su texto a «Ocultar», con el nombre accesible «Mostrar contraseña» u «Ocultar contraseña» y `aria-controls` hacia el campo, y cada envío vuelve el campo a contraseña. Los campos y los botones de P1 miden al menos 44 px de alto. P1 no muestra «¿Olvidó su contraseña?» ni ningún enlace mientras US-20 siga pendiente.
- **FR-015** Enmienda del 2026-12-11 (J-184). `index.html` enlaza un solo ícono, `<link rel="icon" type="image/svg+xml" href="/icono-abet.svg">`, servido desde el mismo origen. `public/icono-abet.svg` es un SVG de 16 por 16 unidades, de menos de 1 KB, con un cuadrado `institucional` de esquinas de 2 unidades, tres barras blancas de 2 unidades de ancho que suben desde la misma base y una línea de la meta en `tinta` de 1 unidad de alto, que la tercera barra cruza y sobre la que la segunda no llega. Solo usa #C93C0C, #FFFFFF y #1D1D1B; las barras y la línea llegan a 3 a 1 contra el cuadrado. No trae `<script>`, atributos `on…=`, `href`, `url(` ni `<image>`, ni la estrella ni el naranja `marca`.

## Key Entities

Los tokens del bloque `@theme` de `src/index.css`. Las razones las calcula la fórmula de `src/servicios/contraste.ts`.

| Token | Hoy | Spec 014 | Uso y razón de contraste |
| --- | --- | --- | --- |
| papel | #F2F3F5 | #F4F4F4 | Fondo de la página |
| superficie | #FFFFFF | #FFFFFF | Tarjetas, encabezado y campos |
| tinta | #172231 | #1D1D1B | Texto, 16,9 a 1 sobre superficie |
| tinta-suave | #4A5462 | #595959 | Texto secundario, 6,37 a 1 sobre papel |
| linea | #D4D8DE | #DEDEDE | Separadores |
| borde-campo | #6B7482 | #767676 | Borde de los campos, 4,54 a 1 sobre superficie |
| institucional | #1F3B5C | #C93C0C | Botón principal, 5,08 a 1 con texto blanco |
| institucional-hondo | #152B45 | #A8350A | Botón principal al pasar el puntero, 6,61 a 1 |
| marca | no existe | #FF5117 | Franja y subrayado del menú, 3,26 a 1 sobre superficie |
| ocre | #B26A00 | #B26A00 | Paso actual de P2 y SIN_CARGA de P7, 3,85 a 1 sobre papel (J-93) |
| pendiente-texto | #4A5462 | #595959 | Estado pendiente |
| pendiente-fondo | #ECEEF1 | #EDEDED | Estado pendiente y cabecera de tabla |
| espera-fondo | #EEF2F7 | #F4F4F4 | Espera, con borde completo |
| foco | #1A5FD0 | #1A5FD0 | Anillo de foco, 5,32 a 1 sobre papel y 5,85 sobre superficie |
| `--radius-tarjeta` | 0,5 rem | 0,125 rem | Tarjetas y campos |

## Success Criteria *(mandatory)*

- **SC-001** Los 21 escenarios de los tres `.feature` tienen su prueba en el Front, 14 en Vitest y 7 en Playwright, y pasan.
- **SC-002** `npm run build`, `npm test` y `npx playwright test` del Front pasan con al menos las 423 pruebas aprobadas y 1 pendiente que da `develop` (b0fa302) más las nuevas, sin cambiar ningún texto esperado. Cambio del 2026-12-05. La cifra de 473 del pedido no corresponde a `develop`, y la corrida de partida del worktree de la spec 014 da 423.
- **SC-003** Ningún par de color en uso queda bajo 4,5 a 1 en el texto ni bajo 3 a 1 en los componentes.
- **SC-004** Hay capturas de antes (de b0fa302) y después de Ingreso, Ingreso con error y P2 a P8 a 1100 y 375 px, solo con datos inventados, con una nota que dice que salieron de la Mac, donde los títulos usan DIN Alternate y el cuerpo la letra del sistema.
- **SC-005** El PR del Front queda en borrador y no se fusiona antes del 12-12-2026.

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| D-71 | Uso del logo oficial en el sistema | Jefferson autoriza el logo el 2026-12-05; su uso en `develop` espera su confirmación con la oficina de imagen institucional | Universidad de Lima, a través de Jefferson |
| J-88 | Pila tipográfica | La de FR-002, sin descargar fuentes | Jefferson |
| J-89 | Dos naranjas | #FF5117 solo decora sobre blanco y #C93C0C lleva la acción | Jefferson |
| J-90 | Logo en el repositorio público | Copia saneada en `public/logo-ulima.svg`, sin enlace ni foco | Jefferson |
| J-91 | Mayúsculas | Las de FR-007; los botones en minúscula normal | Jefferson |
| J-92 | Colores de los datos | Verde, ámbar y azules sin cambio, fondo de las barras #E6E6E6 | Jefferson |
| J-93 | Paso actual y SIN_CARGA | `ocre` y el paso «Ahora» conservan su ámbar | Jefferson |
| J-94 | Fusión | PR en borrador; después del 12-12, en el orden 012, 013 y 014 con rebase | Jefferson |
| J-177 | P1 como el ingreso de IQBF (2026-12-10) | Tarjeta centrada con el logo, «ABET», «Carga del R-17», la franja, «Correo institucional» y «Mostrar», sin «¿Olvidó su contraseña?» (FR-014) | Jefferson |
| J-183 | Nombre del sistema sin «carga del R-17» (2026-12-11) | La cabecera de la sesión, P11 y la pestaña del navegador dicen «ABET ULIMA»; la tarjeta de P1 no cambia | Jefferson |
| J-184 | Ícono de la pestaña (2026-12-11) | Barras con la meta sobre el naranja `institucional`, sin la estrella ni el naranja `marca` (FR-015) | Jefferson |

## Fuera de alcance

- El favicon con la estrella de la universidad (C-14 y AD-158), que ninguna historia pide. Desde la enmienda del 2026-12-11 (J-184) la pestaña lleva un ícono propio del sistema, sin la estrella ni el naranja `marca` (FR-015).
- El menú de la coordinación en una sola fila a 1100 px, que ya ocupa dos filas en `develop`.
- Alojar una DIN libre, como D-DIN, que exige cambiar J-59.
- Cualquier cambio del Back, de la base, de Neon, de las rutas o de los textos.
- `src/pantallas/Avance.tsx`, que cambia la rama 012.
