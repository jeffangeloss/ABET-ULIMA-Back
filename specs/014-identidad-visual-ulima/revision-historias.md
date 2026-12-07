# Revisión por refutación de las historias de la identidad visual de la Universidad de Lima

Este archivo registra la auditoría adversarial de las candidatas de la spec 014 (paso 3 del flujo de la skill `specs-back-front`). Tres lentes intentan refutar cada candidata y un crítico de arquitectura juzga las decisiones técnicas del boceto. La lista del sprint sale de sus veredictos y no de la propuesta inicial.

Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999.

## Pedido

La sesión que coordina el proyecto pide, por encargo de Jefferson, «Mejora la UX/UI de todo el Front de Medición ABET con la identidad visual de la Universidad de Lima (https://www.ulima.edu.pe/): colores, tipografía, encabezado, botones, tablas, formularios y mensajes, en todas las pantallas (P1 a P8 y las demás).» Las condiciones son el contraste del nivel AA de las pautas de accesibilidad para el contenido web (Web Content Accessibility Guidelines, WCAG) 2.2, ningún flujo ni texto funcional cambiado sin que la spec lo diga, Vitest y Playwright en verde (473 aprobadas y 1 pendiente en 31 archivos), la matriz de cumplimiento del Back si cambian textos que revisa y el permiso antes de usar el logo oficial.

El 2026-12-05 Jefferson aprueba la dirección visual del boceto desechable («con el logo tambiém»), autoriza descargar `logo.svg` de ulima.edu.pe y pide usar las guías de la skill pública UI UX Pro Max sin instalarla. Pide además sumar tres skills de diseño, que ya están instaladas como `emil-design-eng`, `impeccable` y `design-taste-frontend`.

## Objetivo

Las pantallas P1 (Ingreso) a P8 del Front toman la identidad visual de la Universidad de Lima, con el logo oficial en el encabezado, sin cambiar ningún flujo, rótulo, ruta ni texto funcional, con contraste AA y sin recursos de otro dominio.

## Método

- Las candidatas salen de tres ángulos, la persona que usa el sistema (profesor y coordinación, C-01 a C-07), el dueño técnico (C-10 a C-15) y la evidencia, la accesibilidad, la privacidad y la marca (C-20 a C-25). El texto completo de cada una, con sus escenarios, queda en la carpeta de trabajo de la sesión y su resumen está abajo.
- Tres subagentes Sonnet aplican las lentes de necesidad, de solapamiento y tamaño y de verificabilidad contra el código real del Front en `develop` (b0fa302). La lente de verificabilidad recalcula cada contraste con la fórmula de `src/servicios/contraste.ts`.
- Un subagente Opus hace de crítico de arquitectura sobre AD-145 a AD-158.
- La skill `impeccable` revisa la jerarquía y el layout de las capturas del boceto en el modo Operate (herramienta de trabajo), con sus guías `layout.md`, `craft-floor.md` y `critique-rubric.md`. Su lanzador no corre, porque descargaría un binario, así que la revisión sigue sus guías a mano.
- Ningún subagente corre pruebas. Las cifras de contraste son cálculos. Cambio del 2026-12-05. La cuenta de 473 pruebas del pedido no corresponde a `develop`, donde la corrida de partida da 423 aprobadas y 1 pendiente.

## Candidatas por ángulo

| ID | Título | Rol | Prioridad propuesta |
| --- | --- | --- | --- |
| C-01 | Encabezado institucional con el logo oficial | profesor y coordinación | P1 |
| C-02 | Menú con la pantalla actual marcada a la manera de la universidad | profesor y coordinación | P1 |
| C-03 | Botones principal y secundario con la identidad de la universidad | profesor y coordinación | P1 |
| C-04 | Tablas legibles con la cabecera de la universidad | profesor y coordinación | P2 |
| C-05 | Formularios con la identidad de la universidad | profesor y coordinación | P1 |
| C-06 | Mensajes y espera con la nueva paleta | profesor y coordinación | P2 |
| C-07 | Gráficos de P6 y P8 con tonos neutros | profesor y coordinación | P2 |
| C-10 | Tokens de la universidad en `@theme` con contraste AA calculado | dueño técnico | P1 |
| C-11 | Tipografía DIN del sistema sin descargar fuentes | dueño técnico | P1 |
| C-12 | Logo servido desde el mismo origen y saneado | dueño técnico | P1 |
| C-13 | Encabezado de ancho completo y franja naranja decorativa | dueño técnico | P2 |
| C-14 | Favicon con la estrella de la universidad | dueño técnico | P3 |
| C-15 | Capturas de antes y después de cada pantalla | dueño técnico | P2 |
| C-20 | Ningún texto ni flujo cambia | evidencia | P1 |
| C-21 | Uso a 375 px y con teclado con la nueva identidad | accesibilidad | P1 |
| C-22 | Mayúsculas solo por CSS | accesibilidad | P1 |
| C-23 | Capturas solo con datos inventados | privacidad | P1 |
| C-24 | Permiso de uso de la marca | marca | P2 |
| C-25 | Movimiento reducido sin animaciones nuevas | accesibilidad | P2 |

## Veredictos por candidata

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Decisión |
| --- | --- | --- | --- | --- |
| C-01 | SOBREVIVE | FUSIONAR (encabezado) | CORREGIR | US-120 |
| C-02 | FUSIONAR con C-03 | CORREGIR y FUSIONAR (encabezado) | CORREGIR | US-120 |
| C-03 | SOBREVIVE, absorbe C-02 | CORREGIR y FUSIONAR (botones) | SOBREVIVE | US-121 |
| C-04 | CORREGIR | CORREGIR y FUSIONAR (tablas y gráficos) | CORREGIR | US-122 |
| C-05 | CORREGIR | FUSIONAR (botones) | FUSIONAR en C-10 | US-119 y US-121 |
| C-06 | CORREGIR | FUSIONAR (botones) | CORREGIR | US-121 |
| C-07 | SOBREVIVE | FUSIONAR (tablas y gráficos) | CORREGIR | US-122 |
| C-10 | SOBREVIVE | SOBREVIVE (paleta) | SOBREVIVE, absorbe C-05 | US-119 |
| C-11 | FUSIONAR con C-10 | FUSIONAR (paleta) | CORREGIR | US-119 |
| C-12 | FUSIONAR con C-01 | FUSIONAR (encabezado) | CORREGIR | US-120 |
| C-13 | FUSIONAR con C-01 | CORREGIR y FUSIONAR (encabezado) | CORREGIR | US-120 |
| C-14 | REFUTADA | MOVER_A_DESPUES | MOVER_A_DESPUES | Fuera de alcance |
| C-15 | MOVER_A_DESPUES como tarea | FUSIONAR (capturas) | CORREGIR | T060 a T062 y SC-004 |
| C-20 | CORREGIR a requisito no funcional | FUSIONAR (sin regresión) | CORREGIR | US-123 y FR-010 |
| C-21 | REFUTADA | FUSIONAR (sin regresión) | CORREGIR | US-123 |
| C-22 | FUSIONAR con C-20 | FUSIONAR (sin regresión) | CORREGIR | US-123 y J-91 |
| C-23 | REFUTADA | FUSIONAR (capturas) | FUSIONAR en C-15 | Regla de T060 |
| C-24 | MOVER_A_DESPUES | MOVER_A_DESPUES | MOVER_A_DESPUES | D-71 |
| C-25 | REFUTADA | REFUTADA | FUSIONAR en C-20 | FR-011 |

## Discrepancias entre las lentes y cómo se deciden

- **C-02 (menú).** La lente de necesidad lo junta con los botones porque `botonDelMenu` es un botón, y la de tamaño lo deja en el encabezado. Se decide el encabezado (US-120), porque el menú vive en `<header>` y su marca de pantalla actual cambia de color junto con la franja.
- **C-21 (375 px y teclado).** La lente de necesidad lo refuta porque repite US-82, y la de tamaño lo deja como regresión. Se decide la regresión dentro de US-123, sin escenarios nuevos de foco salvo el del logo, porque el encabezado nuevo suma un elemento antes de «Salir».
- **C-25 (movimiento reducido).** Las lentes de necesidad y de tamaño lo refutan, y la de verificabilidad lo funde en C-20. Queda como requisito (FR-011) con un escenario de US-123 que prueba que ninguna clase nueva agrega movimiento.
- **Historia por pantalla.** La lente de necesidad pide un esquema de P1 a P8 y la de tamaño ve en «sin regresión» una condición de terminado. Se decide US-123 con un esquema de una fila por pantalla, porque AGENTS.md del Front exige que cada pantalla nombre la historia que la justifica.

## Veredicto del crítico de arquitectura

| ID | Decisión | Veredicto | Razón | Alternativa | Resolución |
| --- | --- | --- | --- | --- | --- |
| AD-145 | Cambiar el valor de los tokens sin cambiar su nombre | SE_SOSTIENE | «institucional» nombra la función y no el tono, y el cambio queda en `index.css` sin chocar con la rama 012 | Corregir el comentario de `index.css` que dice «azul institucional» | Se adopta, con el comentario corregido (T021) |
| AD-146 | El token `ocre` pasa a #D9400B | CAMBIAR | Queda casi igual que el botón #C93C0C, y en P2 y P7 «aquí está» se confunde con «actúe» | Un tono que se distinga del botón | `ocre` se queda en #B26A00 y el paso «Ahora» conserva su ámbar (J-93) |
| AD-147 | #FF5117 solo como adorno y #C93C0C en el botón | SE_SOSTIENE | El texto blanco sobre #FF5117 da 3,26 a 1 y no llega a 4,5 | Ninguna | Se adopta (J-89) |
| AD-148 | Fuentes del sistema sin `@font-face` | SE_SOSTIENE | Respeta J-59 y la prueba de recursos de terceros | Alojar D-DIN (licencia OFL) en otra spec después del 12-12 | Se adopta (J-88) |
| AD-149 | Logo saneado en `public/` como `<img>` | SE_SOSTIENE | Un SVG dentro de `<img>` no ejecuta código y no engorda el JavaScript | Fijar `width` y `height`, quitar los metadatos de Inkscape y probar el archivo | Se adopta con las tres mejoras (J-90) |
| AD-150 | Mayúsculas por CSS en títulos, menú y botones | CAMBIAR | `innerText` de Chromium aplica las mayúsculas, un botón largo en mayúsculas se lee peor y se parte en dos líneas a 375 px | Mayúsculas solo en el menú, el nombre del sistema y las cabeceras de tabla | Se adopta en parte, el título de cada pantalla también va en mayúsculas porque es corto y es el rasgo más visible del sitio de la universidad, y los botones van en minúscula normal con negrita (J-91) |
| AD-151 | Una regla `thead th` en `index.css` | SE_SOSTIENE | Son tres tablas y la regla no toca los `th` de fila de P8 | Escribirla dentro de `@layer base` | Se adopta dentro de `@layer base` |
| AD-152 | Franja con `position: absolute` y `md:pl-2` | CAMBIAR | A 768 px el contenedor llena la pantalla y la franja tapa el contenido, y suma un nodo | Un borde del contenedor de la página | Se adopta, `border-t-4` en el celular y `md:border-l-8` desde 768 px, sin nodo nuevo |
| AD-153 | El verde y el ámbar de la meta no cambian | SE_SOSTIENE | Su significado viene de las specs 004 y 009 | Ninguna | Se adopta |
| AD-154 | Los azules de P6 y P8 pasan a grises | DUDOSA | #5C5C5C y #404040 apenas se distinguen y el gris ya significa «pendiente» o «desactivado» | Dejar un azul solo para los datos | Los azules de los datos no cambian (J-92) |
| AD-155 | No tocar `Avance.tsx` en esta spec | SE_SOSTIENE | P7 hereda los colores y la 012 no toca `index.css` | Rehacer la captura de P7 cuando la 012 entre a `develop` | Se adopta (T062) |
| AD-156 | Una rama `feat/014` con PR en borrador | SE_SOSTIENE | Respeta la congelación de `develop` (J-56 y J-81) | Fusionar 012, 013 y 014 en ese orden, con rebase | Se adopta (J-94) |
| AD-157 | Mayúsculas y colores calculados en Playwright, no en jsdom | SE_SOSTIENE | jsdom no procesa Tailwind | El contraste sigue en Vitest con los valores literales | Se adopta |
| AD-158 | Favicon con la estrella | CAMBIAR | Ninguna historia lo pide y suma otro uso de la marca | Sacarlo de la spec | Se adopta, C-14 queda fuera de alcance |

### Riesgos que nombra el crítico

1. El anillo de foco #1A5FD0 contra el botón #C93C0C da cerca de 1,1 a 1, así que el anillo conserva su separación de 2 px y se mide contra el papel y la superficie (FR-004).
2. Una guardia de privacidad que compara `innerText` con `/example\.invalid/` deja pasar un correo mostrado en mayúsculas, así que las guardias negativas del humo pasan a la bandera `i` (FR-012).
3. En la Mac los títulos salen en DIN Alternate y el cuerpo en San Francisco, en Windows todo sale en Bahnschrift y en el Linux de la integración continua no hay ninguna DIN. Las capturas dicen en qué equipo se tomaron (SC-004).
4. El logo entra a un repositorio público, y quitarlo después no lo borra del historial de git. El PR queda en borrador y el logo se publica con el permiso de Jefferson para empujar la rama (D-71).
5. El cambio de letra altera la altura y el ancho de los títulos, así que las pruebas de 24 px y de desborde lateral corren de nuevo en P2, P6 y P8 (US-123).

## Revisión de jerarquía y layout con `impeccable`

La skill revisa P2, P6 y P8 del boceto a 1100 y 375 px en el modo Operate, donde la marca vive en los detalles y la estructura conocida es parte del uso.

- **Orden de lectura.** La prueba de entrecerrar los ojos encuentra en orden el título, la tarjeta o la tabla y la acción principal naranja. La jerarquía se sostiene.
- **Botón y paso actual.** En P2 el anillo del paso «Ahora» y el botón «Ver resultado» quedan en el mismo naranja, y la vista no separa «aquí está» de «actúe». Coincide con AD-146 y se resuelve con J-93.
- **Barras laterales.** Los mensajes, la espera, la franja de P6 y las tarjetas de estado de P4 y P5 usan una barra en un solo lado de una caja redondeada (`border-l-4`), que la guía `craft-floor.md` lista como recurso por defecto de la categoría. Se adopta un borde completo del color del tono (FR-006).
- **Botón largo en mayúsculas.** «Ver la carga de la sección 701 de 5643» se parte en dos líneas a 375 px. Coincide con AD-150 y se resuelve con J-91.
- **Línea de la meta.** La línea #0F172A sobre el tramo oscuro de P8 se pierde cuando el porcentaje supera la meta. La lente de verificabilidad mide 1,72 a 1 sobre el azul actual y 1,26 a 1 sobre el gris del boceto. Se agrega un contorno blanco de 1 px (FR-008).
- **Menú de la coordinación.** A 1100 px los cinco botones del menú de la coordinación ocupan dos filas y el periodo una tercera. Ya pasa en `develop` y no lo causa la identidad, así que queda fuera de alcance (MOVER_A_DESPUES).
- **Fuente del sistema como voz de títulos.** La guía prefiere una fuente propia alojada, pero J-59 la prohíbe. La decisión de Jefferson manda sobre la guía.

## Hechos del código que corrigen supuestos de las candidatas

- `public/` no existe en el Front, y la prueba de recursos de terceros revisa `dist/` con un `glob` que no incluye los `.svg` (`tests/spec008/sistema_visual.test.tsx`). El logo necesita su propia prueba.
- `tests/pantallas/Cargas.test.tsx` exige que todo enlace apunte a `/api/`, así que el logo no puede ser un enlace.
- Ningún comentario de `src/index.css` puede escribir la cadena de la regla de fuentes, porque la prueba de recursos la busca en todo el texto.
- `e2e/humo_resumen.spec.ts` usa `innerText`, que aplica `text-transform`. Sus filas no quedan en mayúsculas, pero la guardia de correos sí debe ignorar mayúsculas.
- `e2e/visual.spec.ts` hace un clic en (1, 1) para soltar el foco. Con la franja como borde del contenedor, ese punto cae en la página y no en un control.
- `thead` usa el fondo `pendiente-fondo`, y el texto institucional sobre ese fondo da 4,34 a 1. Ningún elemento lo usa hoy, y la prueba de pares en uso lo impide.
- La línea de la meta de P8 ya da 1,72 a 1 sobre el azul del tramo esperado en `develop`.

## Faltantes que la spec cubre

- Un esquema de P1 a P8 en el que cada pantalla nombra su historia (US-123).
- La línea de la meta visible sobre cualquier tramo (FR-008 y su escenario).
- El alcance exacto de las mayúsculas (J-91 y FR-007).
- Una prueba del archivo del logo y de su etiqueta (US-120).

## Lista final del sprint

| Historia | Título | Prioridad | Candidatas |
| --- | --- | --- | --- |
| US-119 | Paleta y tipografía de la universidad con contraste AA | P1 | C-10, C-11 y la parte de pares de C-05 |
| US-120 | Encabezado con el logo oficial, el menú y la franja naranja | P1 | C-01, C-02, C-12 y C-13 |
| US-121 | Botones, campos y mensajes con la identidad de la universidad | P1 | C-03, el campo de C-05 y C-06 |
| US-122 | Tablas y gráficos que conservan su significado | P2 | C-04 y C-07 |
| US-123 | Cada pantalla de P1 a P8 toma la identidad sin cambiar textos ni uso | P1 | C-20, C-21, C-22 y C-25 |

Las capturas (C-15 y C-23) son las tareas T060 a T062 y el criterio SC-004. El favicon (C-14) y el menú de la coordinación en una sola fila quedan para después.

## Decisiones que salen de la revisión

| ID | Tema | Valor propuesto | Decide |
| --- | --- | --- | --- |
| D-71 | Uso del logo oficial en el sistema | Jefferson autoriza el logo el 2026-12-05 y confirma con la oficina de imagen institucional de la universidad antes de fusionar en `develop` | Universidad de Lima, a través de Jefferson |
| J-88 | Pila tipográfica | «DIN Next LT Pro», Bahnschrift y, solo en títulos, «DIN Alternate», seguidas de las fuentes del sistema, sin `@font-face` | Jefferson |
| J-89 | Dos naranjas | #FF5117 solo decora sobre blanco (franja y subrayado del menú) y #C93C0C lleva la acción con texto blanco | Jefferson |
| J-90 | Logo en el repositorio público | Copia saneada en `public/logo-ulima.svg`, mostrada como `<img>` con el nombre «Universidad de Lima», sin enlace y sin foco | Jefferson |
| J-91 | Mayúsculas | Por CSS en el nombre del sistema, el menú, el título de cada pantalla y las cabeceras de tabla; los botones van en minúscula normal con negrita | Jefferson |
| J-92 | Colores de los datos | El verde y el ámbar de la meta y los azules de P6 y P8 no cambian; el fondo de las barras pasa a #E6E6E6 | Jefferson |
| J-93 | Marca del paso actual y de SIN_CARGA | `ocre` se queda en #B26A00 y el paso «Ahora» conserva su ámbar | Jefferson |
| J-94 | Fusión | PR en borrador, sin fusionar antes del 12-12-2026, en el orden 012, 013 y 014 con rebase | Jefferson |
