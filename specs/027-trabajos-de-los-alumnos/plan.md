# Implementation Plan: Trabajos de los alumnos

**Branch**: `docs/027-trabajos-de-los-alumnos` (spec) y `feat/027-trabajos-de-los-alumnos` (Back y Front, con el mismo nombre) · **Date**: 2026-12-18 · **Spec**: [spec.md](./spec.md)

## Summary

El profesor abre «Trabajos de los alumnos» desde la tarjeta de su sección, suelta los trabajos que bajó de Blackboard, sueltos o en un .zip, indica la pieza y los códigos de cada archivo, ve cuántos evaluados tienen su trabajo y quién falta, guarda el avance como cuentas y descarga un paquete con nombres fijos y un índice con el nivel del export publicado. Los archivos nunca salen de su navegador. El Back suma V1_23 con la plantilla de cada curso y la revisión de solo cuentas, la ruta 32 que entrega los evaluados con su nivel por PI al profesor de la sección, la ruta 33 que guarda la revisión, y el campo `trabajos` de la ruta 17 para la coordinación.

## Technical Context

- **Back**: Python 3.12, FastAPI, psycopg 3, pytest y pytest-bdd, con el clúster desechable de PostgreSQL de las pruebas y Flyway con `outOfOrder = false`.
- **Front**: React 19 con Vite y TypeScript, Tailwind v4, Vitest y Playwright. Suma `@zip.js/zip.js` 2.25.1 exacta, su primera dependencia fuera de `react` y `react-dom` (`package.json:12-15`), cargada con `import()` solo en P14 (AD-461).
- **Archivos del Back**: `db/migration/V1_23__trabajos_de_los_alumnos.sql`, `db/roles/crear_rol_app.sql` (listas exactas de `:226-262`), `db/pruebas/pruebas.sql` (Q27), `abet_carga/trabajos.py` (nuevo), `app/permisos.py` (`puede_ver_evaluados()`), `app/rutas/trabajos.py` (nuevo, rutas 32 y 33), `app/main.py` (registro del router), `app/rutas/avance.py` (`trabajos`, `:72-82`), `scripts/preflight.sh`, `tests/test_base_desechable.py` (lista de migraciones de `:280`), `tests/cargas_de_prueba.py` (semillas), `tests/rutas_registradas.py`, `tests/aceptacion/pasos/` (pasos de los cinco `.feature` del Back y el registro de `test_lectura_gherkin_es.py`) y `specs/features/trabajos/trabajos.spec.md` (nuevo).
- **Archivos del Front**: `src/pantallas/TrabajosDeLosAlumnos.tsx` (P14, nuevo), `src/servicios/paquete_trabajos.ts` (lectura, huella, nombres, índice, paquete y recuperación, portados de `prueba_paquete_027/paquete.js`), `src/servicios/cuentas_trabajos.ts` (cuentas y avisos), `src/servicios/api.ts` y `src/servicios/tipos.ts` (rutas 32 y 33 y `trabajos` de la ruta 17), `src/App.tsx` (ruta `#/secciones/{id}/trabajos`), `src/pantallas/MisSecciones.tsx` (botón de `:173-196`), `src/pantallas/Avance.tsx` (línea de trabajos), `scripts/preflight.sh`, `tests/spec027/` (nueva), `e2e/humo_027.spec.ts` (nuevo), `docs/03-api/contrato.md`, `docs/specs/api-contracts.md`, `docs/00-vision/adr/ADR-016-paquete-de-trabajos-en-el-navegador.md` (nuevo), `design-system/abet-ulima/pages/trabajos.md` (nuevo) y `design-system/abet-ulima/MASTER.md`.
- **Rendimiento**: la ruta 32 pesa menos de 10 KB con 60 alumnos y 6 PI, y unos 160 KB con 5000 filas, según el crítico, así que no lleva tope propio. En el navegador, la huella de un archivo de 100 MB sube la memoria a unos 500 MB, y el tope de J-212 la acota.

## Constitution Check

- Del estudiante, la base sigue guardando solo su código (constitución, línea 19). Las cuatro tablas nuevas no tienen columnas de alumno, de grupo ni de texto libre, y Q27 lo comprueba.
- Datos inventados en git, con códigos de 99000000 a 99999999, asignaturas inventadas que empiezan en 999 donde no se usa la semilla de 450002, y archivos armados en memoria. El preflight rechaza documentos fuera de las carpetas de pruebas (FR-329).
- Escrituras de base solo con migración, y V1_23 corre en Neon solo desde el Windows de Jefferson, en la rama develop de Neon y después de la spec 026.
- Pruebas primero, con un escenario por cada historia y el caso que no debe pasar, en especial lo que la coordinación sin fila no debe ver y lo que nunca sale del navegador.
- MEMORIA.md en cada commit, en los dos repos, y commits solo a nombre de Jefferson, sin firmas de herramientas.

## Project Structure

```text
ABET-ULIMA-Back/
├── specs/027-trabajos-de-los-alumnos/
│   ├── spec.md · plan.md · tasks.md · revision-historias.md · audit.md (al cierre)
│   └── aceptacion/ (18 .feature, cinco del Back y trece delegados a Vitest)
├── specs/features/trabajos/trabajos.spec.md
├── db/{migration/V1_23__trabajos_de_los_alumnos.sql, roles/crear_rol_app.sql, pruebas/pruebas.sql}
├── abet_carga/trabajos.py · app/{permisos.py, rutas/trabajos.py, rutas/avance.py}
└── tests/ (unidad, API, base y tests/aceptacion/pasos/)
ABET-ULIMA-Front/
├── src/pantallas/{TrabajosDeLosAlumnos.tsx, MisSecciones.tsx, Avance.tsx} · src/App.tsx
├── src/servicios/{paquete_trabajos.ts, cuentas_trabajos.ts, api.ts, tipos.ts}
├── docs/{03-api/contrato.md, specs/api-contracts.md, 00-vision/adr/ADR-016-paquete-de-trabajos-en-el-navegador.md}
├── design-system/abet-ulima/{MASTER.md, pages/trabajos.md}
└── tests/spec027/ · e2e/humo_027.spec.ts
```

## Phases

| Fase | Qué | Dónde |
| --- | --- | --- |
| 0 | Descubrimiento, auditoría, prueba técnica del paquete y spec | `notas_spec027/`, `prueba_paquete_027/`, `docs/027-trabajos-de-los-alumnos` |
| 1 | Contrato: BR-TRABAJOS, cambio fechado de BR-AVANCE-04, textos R27 en la spec 020, sección de las rutas 32 y 33 del contrato con su excepción, ADR-016 y `pages/trabajos.md` | Back y Front, ramas `docs/` |
| 2 | Base y Back: V1_23, permisos, Q27, `abet_carga/trabajos.py`, rutas 32 y 33, campo de la ruta 17 y preflight | Back, rama `feat/` |
| 3 | Front: botón, P14, lectura de archivos y .zip, asignación, cuentas, avisos, índice, paquete, recuperación, aviso de salida, P7 y preflight | Front, rama `feat/` |
| 4 | Humo con Playwright sobre la API local con datos inventados | Back y Front |
| 5 | Cierre: revisión del código por otro proveedor, `audit.md`, Verification de las reglas, MEMORIA, CHANGELOG y versión | Back y Front |
| 6 | Integración a `develop` después de la spec 026, con merge de `develop`, suites completas y V1_23 en la rama develop de Neon desde el Windows | Back, Front y Neon develop |
| 7 | Publicación en Production, solo después de las respuestas de Claudia y el pedido de Jefferson | Back, Front, Neon principal y Vercel |

## Restricciones y orden de publicación

1. Ningún PR a `develop` se abre antes de que entren los PR de la spec 026. Las ramas se suben a GitHub para no perder el trabajo, y la CI corre recién con el PR (`.github/workflows/ci.yml`, `on.pull_request`).
2. Antes de cada PR, la rama trae `develop` con un merge, se resuelven los choques sin cambiar nada del tablero y corre la suite completa en los dos repos. Lo que hay que mirar al fusionar queda en `notas_evidencias/pendiente_al_fusionar_026.md`, fuera de los repos.
3. El orden es el Front con el contrato, después el Back con las rutas y la ruta 17, y al final el Front con P14 y P7. La CI del Back lee el contrato del Front de la rama con el mismo nombre o de `develop` (AD-468), así que un Back con claves nuevas entra después de un Front que solo trae el contrato, y el Front con la pantalla entra cuando el Back ya responde.
4. V1_23 corre en la rama develop de Neon solo desde `ssh windows-worker`, con un ayudante `herramientas_neon/migrar_023.sh` fuera del repo, después de fusionar. La base principal no se toca hasta la fase 7.
5. Antes de publicar corren `humo_027.spec.ts` y los humos de hoy, según la memoria «Humo antes de publicar».

## Textos de la pantalla

Cada texto sale del Front de hoy, de la propuesta v4 o de una decisión de la spec, y la columna Fuente lo dice. Las llaves marcan lo que cambia con los datos. Los textos van sin dos puntos, sin fechas y de usted, y entran a `specs/020-textos-sin-ia/textos.md` con T874.

| ID | Dónde | Texto | Fuente |
| --- | --- | --- | --- |
| R27-001 | Botón de la tarjeta de P2 y título de P14 | «Trabajos de los alumnos» | Propuesta v4, sección 5 |
| R27-002 | Línea bajo el título de P14 | «{codigo} {nombre}, sección {numero}, {periodo}.» | `etiquetaSeccion` de P2 |
| R27-003 | Aviso fijo de P14 | «Los archivos no salen de su computadora. El sistema guarda solo cuántos evaluados tienen su trabajo.» | Propuesta v4, sección 5, paso 2 |
| R27-004 | Espera de P14 | «Cargando los evaluados de la sección…» | `Espera` del MASTER.md |
| R27-005 | 409 de la ruta 32 | «La sección todavía no tiene un export publicado. Publíquelo antes de juntar los trabajos.» | FR-326 |
| R27-006 | 403 de la ruta 32 | «La sección no está a su cargo.» | `SIN_ALCANCE`, `app/permisos.py:53` |
| R27-007 | Zona de archivos | «Elegir archivos», «Ningún archivo elegido» y «También puede soltarlos aquí, sueltos o en un .zip.» | `SubirExport.tsx:107-120` y US-369 |
| R27-008 | Rechazos de un archivo | «Pasa de 100 MB.», «Ya está en la lista.», «Está cifrado.», «Usa una compresión que el sistema no lee.», «Su ruta sale de la carpeta.» y «No se pudo leer. Puede estar dañado.» | `prueba_paquete_027/paquete.js` y J-212 |
| R27-009 | Navegador sin huellas | «Este navegador no calcula la huella de los archivos. Use Chrome, Edge, Firefox o Safari actualizados.» | US-369 |
| R27-010 | Cuenta | «{l} de {e} evaluados con su trabajo» | Propuesta v4, sección 5, paso 5, sin dos puntos |
| R27-011 | Quién falta | «Falta el trabajo de 1 evaluado, {codigo}.» y «Falta el trabajo de {n} evaluados, {codigos}.» | Propuesta v4, sección 5, paso 4 |
| R27-012 | Estado | «Completo» e «Incompleto», con «Están todas las piezas obligatorias de todos los evaluados.» y «Falta la pieza {rotulo} de {n} evaluados.» | Decisión 4 de la propuesta |
| R27-013 | Avisos de coherencia | «La pieza {rotulo} va por alumno y este archivo tiene {n} alumnos.», «{codigo} está en dos archivos de la pieza {rotulo}.», «El curso no pide archivos .{ext} en la pieza {rotulo}.» y «Los integrantes no coinciden con los del mismo grupo en la pieza {rotulo}.» | US-374 |
| R27-014 | Botones | «Guardar el avance», «Descargar los trabajos ordenados» y «Recuperar con el índice» | Propuesta v4, sección 5, pasos 6 y 7 |
| R27-015 | Avance guardado | «Avance guardado. La coordinación ve {l} de {e} evaluados con su trabajo.» | US-365 |
| R27-016 | 409 de la ruta 33 | «El export de la sección cambió. Vuelva a abrir la pantalla.», «La plantilla del curso cambió. Vuelva a abrir la pantalla.» y «La sección no tiene alumnos evaluados.» | AD-460 |
| R27-017 | Recuperar | «Se recuperaron {n} archivos.» o, con uno, «Se recuperó 1 archivo.», «{m} archivos no coinciden con el índice y quedan sin asignar.» o, con uno, «1 archivo no coincide con el índice y queda sin asignar.», «El índice es de otra sección.» y «El índice es de un export anterior. Asigne los archivos de nuevo.» | US-377 |
| R27-018 | P7, COMPLETO | «Trabajos de los alumnos, {l} de {e} evaluados, completo.» | AD-465 |
| R27-019 | P7, INCOMPLETO | «Trabajos de los alumnos, {l} de {e} evaluados.» | AD-465 |
| R27-020 | P7, SIN_REVISAR | «Trabajos de los alumnos sin revisar.» | AD-465 |
| R27-021 | P7, REVISAR_DE_NUEVO | «Trabajos de los alumnos por revisar de nuevo, el export o la plantilla cambió.» | AD-465 |
| R27-022 | Aviso de salida, en la pantalla | «Lo asignado vive solo en esta pestaña. Si sale sin descargar los trabajos ordenados, se pierde.» | US-379 |
| R27-023 | Sección sin evaluados | «La sección no tiene alumnos evaluados, así que no hay trabajos que juntar.» | US-363 y US-373 |
| R27-024 | Evaluado con nivel en parte de sus PI | «{n} evaluados tienen nivel solo en algunos PI. El índice deja vacío el nivel que no tienen.» o, con uno, «1 evaluado tiene nivel solo en algunos PI. El índice deja vacío el nivel que no tiene.» | AD-456 |
| R27-025 | Lectura de archivos | «Leyendo los archivos…» | `pages/trabajos.md` del Front, pieza «Lectura» |
| R27-026 | Espera del paquete | «Preparando los trabajos ordenados…» | «Preparando el R-18…» de P8 y P12 |
| R27-027 | Espera del guardado | «Guardando el avance…» | La misma regla de la espera de un botón |
| R27-028 | Encabezados y rótulos de P14 | «Qué pide su curso», «Archivos», «Cómo va», «Pieza», «Evaluados de este archivo», «{n} marcados» o, con uno, «1 marcado», y «Quitar archivo» | `pages/trabajos.md` del Front |
| R27-029 | Piezas de la plantilla | «Obligatoria», «Opcional», «Un archivo por alumno», «Un archivo por grupo» y «Libre» | AD-457, sin los nombres internos ALUMNO, GRUPO y LIBRE |
| R27-030 | Botones de los errores | «Ir a Mis secciones» y «Volver a abrir la pantalla» | R27-005 y R27-016 |
| R27-031 | Rechazo de un archivo con el nombre de una rúbrica del sistema (enmienda del 2026-12-18) | «La arma el sistema al descargar.» | AD-471 |
| R27-032 | Hoja y rótulos de la rúbrica de medición (enmienda del 2026-12-18) | «Rúbrica de medición», «Asignatura», «Semestre», «Sección», «SO», «PI», «Descripción del PI», «Instrumento», «Descripción del instrumento», «Estadío», «Inicial», «Refuerzo», «Logrado», «Código», «Nivel PI {pi}» y «Descriptor PI {pi}» | AD-470 y la cabecera que pidió Claudia, sin «Tipo» (D-129) |
| R27-033 | Hoja y columnas de la rúbrica general del paquete (enmienda del 2026-12-18) | «Rúbrica general», «SO», «PI», «Descripción del PI», «Estadío», «Nivel», «Descriptor» y «Sin rúbrica en el sistema» | R24-008, de `abet_carga/rubrica.py` |

## Estimación y fecha

Back, unos 2 días entre T863 y T871. Front, de 3 a 3,5 días entre T890 y T898, de los que la asignación y el paquete llevan unos dos. Humo y cierre, 1 día. En total, de 6 a 6,5 días de trabajo, dentro de los 7 a 9 de la propuesta v4, que contaba además la rúbrica armada por el sistema. La meta del pedido del 2026-12-18 09:26 es todo listo en `develop` en una semana, y Production espera a Claudia, así que no se promete fecha de publicación.

## Riesgos

- El PR #172 del Front y el cuarto PR del Back de la spec 026 tocan `docs/03-api/contrato.md`, `src/App.tsx`, `tests/pantallas/Avance.test.tsx` y MEMORIA. Los choques se resuelven al traer `develop`, sin cambiar nada del tablero (AD-468).
- La entrega 2 de la spec 025 suma `descargado` a la ruta 17 (`app/rutas/avance.py:72-82`) y V1_22. Si entra antes, la ruta 17 lleva las dos claves y la prueba de claves cerradas suma las dos. Si entra después, toma V1_22 antes que V1_23, como manda `outOfOrder = false`. Desde el 2026-12-18 20:38 la 027 está en `develop` con V1_23, así que la entrega 2 toma V1_24 (`audit.md`, «Lo que queda abierto»).
- Hasta el 2026-12-18 23:33, Safari y la memoria real por pestaña no se midieron, y la descarga por Blob URL se probó solo en Chromium. El humo de la CI corre en Chromium.
  Desde el 2026-12-18 23:33, el humo de P14 pasa también con el WebKit de Playwright 1.64.1, el motor de Safari, en el Windows de Jefferson, con la lectura, el paquete y su descarga. Con un archivo de 99 MiB la pestaña llega a entre 330 y 740 MiB de conjunto de trabajo y hasta 1 GiB de memoria privada, y con uno de 50 MiB a 254 MiB (`notas_spec027/prueba_webkit_windows_2026-12-18.md`, fuera de git). Safari de macOS, de iPhone y de iPad sigue sin probarse.
- El separador del índice es el punto y coma desde la prueba del 2026-12-18 en Excel para Mac con la región de Perú (J-213), que Jefferson confirma en T940. Quien use la región de Estados Unidos o de México ve una sola columna, y la recuperación tolera los dos separadores.
- Ninguna cuenta PROFESOR existe en Production (lectura del 2026-12-17 de la spec 025), y la coordinación que dicta sí. La pantalla se comprueba en Preview con cuentas inventadas.
