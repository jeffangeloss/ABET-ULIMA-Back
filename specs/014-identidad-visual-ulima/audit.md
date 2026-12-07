# Auditoría de cierre de la spec 014: identidad visual de la Universidad de Lima

Este archivo cruza cada escenario de la spec 014 con la prueba que lo comprueba y su resultado. La construcción está en `feat/014-identidad-visual-ulima` del Front (commit local 1f5b9b9 sobre `develop` b0fa302), sin push.

## Corridas del 2026-12-05

| Comando, en el worktree del Front | Resultado |
| --- | --- |
| `npm run build` | Sale 0 |
| `npx vitest run` | 29 archivos, 440 aprobadas y 1 `todo` (423 de partida en `develop`) |
| `PUERTO_VISUAL=5214 npx playwright test e2e/identidad_ulima.spec.ts e2e/visual.spec.ts` | 28 passed (16 de la spec 014 y 12 de US-82 de la spec 008) |
| `PUERTO_VISUAL=5214 npx playwright test` | 28 passed y 4 fallas de las pruebas de humo por «falta ABET_CLAVES_ARCHIVO», que piden la vista previa y las contraseñas de Jefferson, como antes del cambio |
| `bash scripts/preflight.sh` | Sin fallas |
| `python scripts/matriz_cumplimiento.py --front ../front-014 --comprobar`, en el Back | 237 escenarios de las specs 007 y 008, 10 pendientes con su razón y 0 huecos |
| `python -m pytest tests/aceptacion/pasos/test_lectura_gherkin_es.py -q`, en el Back | 203 aprobadas, 16 de la spec 014 |

Las pruebas nuevas fallan antes del cambio. En Vitest fallaron 12 de 17, y las 5 restantes comprueban invariantes que ya se cumplían, como el SVG saneado o los colores de los datos que no cambian. En Playwright fallaron 14 de 16, y las 2 restantes comprueban los 375 px y la ausencia de correos. Las dos correcciones de la revisión del líder hicieron fallar 2 pruebas más antes de su arreglo.

## Escenario, prueba y resultado

`V` es `tests/spec014/identidad_visual.test.tsx` y `P` es `e2e/identidad_ulima.spec.ts`, ambos del Front. Cada prueba lleva el título exacto de su escenario, y un esquema lleva además su ejemplo en el título.

| Historia | Escenario | Prueba | Resultado |
| --- | --- | --- | --- |
| US-119 | Los colores de la universidad cumplen el contraste AA en cada par que usan las pantallas | V | Pasa |
| US-119 | El naranja de la marca solo decora sobre blanco | V | Pasa |
| US-119 | Ningún par de color que usan las pantallas queda fuera de la lista revisada | V | Pasa |
| US-119 | La letra DIN sale de las fuentes del sistema sin descargar nada | V | Pasa |
| US-119 | El anillo de foco se ve junto al botón naranja | V | Pasa |
| US-120 | El encabezado muestra el logo oficial servido desde el mismo origen (Ingreso, P2 y P8) | V, `it.each` | Pasa en las 3 filas |
| US-120 | El logo es un SVG saneado y sin código | V | Pasa |
| US-120 | La pantalla actual se subraya en naranja sobre el encabezado blanco | P | Pasa |
| US-120 | La franja naranja decora el borde de la página sin tapar el contenido (375, 768 y 1100 px) | P | Pasa en los 3 anchos |
| US-120 | El orden del foco empieza en «Salir» y no pasa por el logo ni la franja | P | Pasa |
| US-121 | El botón principal es naranja y el secundario blanco, los dos en minúscula normal | V | Pasa |
| US-121 | Mensajes, espera y tarjetas de estado llevan un borde completo y no una barra lateral | V | Pasa |
| US-121 | Los campos conservan la etiqueta, el orden y el error de hoy | V | Pasa |
| US-122 | Las cabeceras de las tablas van en mayúsculas de 12 px y su nombre no cambia | P | Pasa |
| US-122 | Los colores de los gráficos conservan su significado | V | Pasa |
| US-122 | La línea de la meta se ve sobre cualquier tramo de la barra de P8 | V | Pasa, con una prueba adicional para P6 |
| US-123 | Cada pantalla toma la identidad de la universidad con su título intacto (Ingreso y P2 a P8) | P | Pasa en las 8 pantallas |
| US-123 | Los rótulos y los textos fijados no cambian con la identidad de la universidad | V | Pasa |
| US-123 | A 375 px ninguna pantalla se desplaza de lado y cada control mide al menos 24 px | P | Pasa |
| US-123 | La identidad de la universidad no suma movimiento | V | Pasa |
| US-123 | Ningún correo se muestra en el cuerpo de P8, ni en minúsculas ni en mayúsculas | P | Pasa |

Los 21 escenarios tienen prueba y pasan, 14 en Vitest y 7 en Playwright, sin huecos.

## Desviaciones de la construcción

- `src/pantallas/SubirExport.tsx`, `Cargas.tsx` e `Ingreso.tsx` también tenían una barra de un solo lado, que FR-006 no nombraba y el escenario de los bordes prohíbe. «Antes de subir» y el formulario de Ingreso quedan con la tarjeta simple, y la carga publicada de P5 con un borde completo verde.
- El separador blanco entre los dos tramos de la barra de P8 pasa de un borde izquierdo a una sombra interior que se ve igual.
- El `src` del logo se arma con `import.meta.env.BASE_URL`, porque el preflight del Front rechaza la ruta literal en `src/`, y da `/logo-ulima.svg`.
- Los selectores de periodo, las regiones de tabla y la etiqueta «Propuesta» pasan a esquinas de 2 px, como los campos y las tarjetas.

## Lo que no se verificó

- Las pruebas de humo contra la vista previa, que esperan las contraseñas de Jefferson.
- La letra en Windows. Las capturas salen de la Mac, con DIN Alternate en los títulos y la letra del sistema en el cuerpo.
- P7 con el botón del .zip de la rama 012, que se captura de nuevo cuando esa rama entre a `develop` (T062).
- La revisión del diff la hizo el líder (Opus) y no un agente de otro proveedor (T032).
