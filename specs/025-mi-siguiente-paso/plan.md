# Implementation Plan: Mi siguiente paso

**Branch**: `docs/025-mi-siguiente-paso` (spec) y `feat/025-mi-siguiente-paso` (Back y Front) · **Date**: 2026-12-17 · **Spec**: [spec.md](./spec.md)

## Summary

La entrega 1 lleva al profesor y a la coordinación que dicta a P13 «Mi siguiente paso» (`#/siguiente`), una pantalla con una sola tarjeta «Ahora», hasta dos ítems de «Después le toca», el estado de espera o el de fin. El menú suma «Mi siguiente paso» primera, con su conteo, sin quitar ninguna entrada. P2 dibuja el Camino de 4 pasos, y P3, P4 y P12 muestran la línea del documento con su paso. El Back suma `r17` y `cambios_sin_declarar` a la ruta 4 y `coordina_en_periodo_vigente` a la ruta 2, sin migración. La entrega 2 suma el registro de descargas (V1_22), el paso 4 pendiente hasta descargar y las llegadas de la coordinación del curso, de la carrera y del Director.

Enmienda del 2026-12-18 (acceso al R-18). P13 suma un botón al R-18 por cada curso que la cuenta coordina en el periodo vigente y que no tiene control en pantalla (US-381), P7 suma un botón fijo al R-18 en la cabecera de cada tarjeta de curso y retira el que salía bajo el error del .zip por SO (US-382), y P12 sube la descarga del R-18 antes del análisis por indicador y quita del aviso la vuelta a «Mis secciones» (US-383). Es trabajo solo del Front, que sale como 0.21.1, y el Back recibe solo documentos (T950 a T960).

## Technical Context

- **Back**: Python 3.12, FastAPI, psycopg 3, pytest y pytest-bdd, con el clúster desechable de PostgreSQL de las pruebas. La entrega 1 no toca la base, y la entrega 2 suma V1_22. Cambio del 2026-12-19. La migración es V1_24, porque V1_23 ya existe y Flyway corre con `outOfOrder = false`.
- **Front**: React con Vite y TypeScript, Tailwind v4, Vitest y Playwright.
- **Archivos del Back, entrega 1**: `app/rutas/secciones.py` (ruta 4), `app/rutas/sesion.py` (ruta 2), `app/permisos.py` (cursos que la cuenta coordina en un periodo), `abet_carga/avance.py` (`disponibilidades()` y `cargas_provisionales()`, que la ruta 4 reusa), `scripts/api_local.sh` (modo `--humo-025`), `db/datos/humo_025_inventado.sql` (nuevo), `tests/test_api_secciones.py`, `tests/test_api_sesion.py`, los pasos de `ruta_4_con_r17.feature` y `ruta_2_cursos_que_coordina.feature` y `tests/test_humo_022.py` si cambia la lista de cuentas.
- **Archivos del Front, entrega 1**: `src/pantallas/MiSiguientePaso.tsx` (P13, nuevo), `src/servicios/siguiente_paso.ts` (pasos, orden, textos y conteo, nuevo y puro), `src/servicios/lo_completo.ts` (la regla de lo completo de P4, nuevo y puro, AD-415), `src/componentes/CaminoDePasos.tsx` (nuevo), `src/App.tsx` (fragmento, menú, conteo y llegada), `src/servicios/precarga.ts` (`pantallaInicial`, `recursosDeLlegada`, `recursosDelMenu` y el olvido de la ruta 4), `src/servicios/api.ts`, `src/servicios/r18.ts`, `src/servicios/tipos.ts`, `src/servicios/mejora.ts`, `src/pantallas/MisSecciones.tsx` (P2), `src/pantallas/SubirExport.tsx` (P3), `src/pantallas/ResultadoCarga.tsx` y `src/componentes/AnalisisPorIndicador.tsx` (P4), `src/pantallas/AnalisisDelCurso.tsx` y `src/componentes/AnalisisDelCursoPorIndicador.tsx` (P12), `design-system/abet-ulima/MASTER.md`, `docs/03-api/contrato.md`, `docs/specs/api-contracts.md`, `docs/01-arquitectura/frontend.md`, `tests/spec025/`, las pruebas de FR-301 y `e2e/humo_025.spec.ts` (nuevo).
- **Archivos de la entrega 2**: `db/migraciones/V1_22__descargas.sql` (propuesta), `db/pruebas/pruebas.sql` (consulta de control nueva), `app/rutas/cargas.py` (ruta 7), `app/rutas/resumen_curso.py` (ruta 22), `app/rutas/avance.py` (ruta 17), `app/rutas/analisis_curso.py` (ruta 29), `herramientas_neon/migrar_022.sh` (nuevo, fuera del repo) y, en el Front, P13 con las llegadas de la coordinación del curso, de la carrera y del Director. Cambio del 2026-12-19. La migración es `db/migration/V1_24__registro_de_descargas.sql`, la carpeta es `db/migration/` y suman `db/plataforma/neon/crear_rol_app.sql`, `db/plataforma/neon/controles_neon.sql` (Q28), `app/rutas/secciones.py`, `app/rutas/avance.py`, `abet_carga/avance.py` y `herramientas_neon/migrar_024.sh`.
- **Rendimiento**: la ruta 4 suma una consulta para `cambios_sin_declarar` y reusa las de la ruta 17 sobre las secciones donde la cuenta sube. P13 pide las rutas 13 y 14 solo de las cargas en paso 2 o 3. El humo mide la llegada a 375x812 (SC-158).

## Constitution Check

- Datos inventados en git, con códigos de 99000000 a 99999999 y correos `@example.invalid` (Principio II). La medición de los cinco perfiles corre en el clúster desechable con datos inventados (AD-426).
- Ninguna escritura de base desde la Mac. La entrega 1 no escribe ninguna base, y V1_22 corre en Neon solo desde el Windows de Jefferson con `migrar_022.sh`. Cambio del 2026-12-19. V1_24 corre con `migrar_024.sh`, primero en la rama develop de Neon y en la principal después de T941 de la spec 027.
- Pruebas primero, con un escenario por cada ítem de la spec y el caso que no debe pasar.
- MEMORIA.md en cada commit, en los dos repos.
- Commits solo a nombre de Jefferson, sin firmas de herramientas.

## Project Structure

```text
ABET-ULIMA-Back/
├── specs/025-mi-siguiente-paso/
│   ├── spec.md · plan.md · tasks.md · revision-historias.md · audit.md (al cierre)
│   └── aceptacion/ (23 .feature, 15 de la entrega 1 y 8 de la entrega 2)
├── app/{permisos.py, rutas/{secciones.py, sesion.py}}            (entrega 1)
├── app/rutas/{cargas.py, resumen_curso.py, avance.py, analisis_curso.py} · db/migraciones/V1_22 (entrega 2)
├── db/datos/humo_025_inventado.sql · scripts/api_local.sh
└── tests/ (unidad, API y tests/aceptacion/pasos/)
ABET-ULIMA-Front/
├── src/{pantallas/MiSiguientePaso.tsx, servicios/{siguiente_paso.ts, lo_completo.ts}, componentes/CaminoDePasos.tsx}
├── src/{App.tsx, servicios/{precarga.ts, api.ts, r18.ts, tipos.ts, mejora.ts}, pantallas/{MisSecciones, SubirExport, ResultadoCarga, AnalisisDelCurso}.tsx}
├── design-system/abet-ulima/MASTER.md · docs/{03-api/contrato.md, specs/api-contracts.md, 01-arquitectura/frontend.md}
└── tests/spec025/ · e2e/humo_025.spec.ts
```

## Phases

| Fase | Qué | Dónde |
| --- | --- | --- |
| 0 | Descubrimiento, auditoría y aprobación de la spec | `notas_spec025/`, `docs/025-mi-siguiente-paso` |
| 1 | Contrato: BR-ACCESO-29 y BR-PERIODO-09, enmiendas fechadas de J-46 (spec 007), del Camino (spec 008) y de BR-ACCESO-17, textos de la spec 020, contrato del Front y MASTER.md, registro de los `.feature` | Back y Front |
| 2 | Back de la entrega 1: ruta 4 con `r17` y `cambios_sin_declarar`, ruta 2 con `coordina_en_periodo_vigente`, modo `--humo-025` | Back |
| 3 | Front de la entrega 1: módulo de lo completo, módulo de los pasos, P13, menú y conteo, llegada, Camino de 4 pasos, línea del documento, avisos de antes y después de declarar, pruebas de FR-301 | Front |
| 4 | Humo `--humo-025` con Playwright y medición de los cinco perfiles en el clúster desechable | Back y Front |
| 5 | Cierre de la entrega 1: `audit.md`, Verification de las specs vivas, MEMORIA y CHANGELOG | Back y Front |
| 6 | Publicación de la entrega 1: contrato del Front, Back, código del Front, comprobación en Production | Back, Front y Vercel |
| 7 | Entrega 2: V1_24 y `migrar_024.sh` desde el Windows (cambio del 2026-12-19, antes V1_22 y `migrar_022.sh`), `descargado` en las rutas 4, 17 y 29, registro en las rutas 7 y 22, llegadas de la coordinación del curso, de la carrera y del Director, su humo, su cierre y su publicación | Back, Front, Base y Vercel |

## Restricciones y orden de publicación

1. El PR del Front con el contrato y el MASTER.md entra a `develop` antes que el del Back, porque la CI del Back lee el contrato del Front (AD-430, FR-300).
2. El Back sale a Production antes que el código del Front. Las claves nuevas son aditivas, así que el Front publicado sigue funcionando con el Back nuevo.
3. El código del Front tolera la ausencia de las claves nuevas: sin `r17` en la ruta 4 pide la ruta 14 de cada sección publicada (FR-278), y sin `coordina_en_periodo_vigente` no arma pasos de R-18. Una vuelta atrás del Back deja P13 funcionando con menos datos.
4. Antes de publicar corren el humo `humo_025.spec.ts` y los humos de hoy que tocan la llegada (`e2e/comun.ts` cambia por FR-301), según la memoria «Humo antes de publicar».
5. La entrega 2 publica la migración en Neon develop y en la principal antes del Back que escribe en la tabla nueva, y el Back antes que el Front que lee `descargado`.

## Textos de P13

Cada texto sale de la V7 (`prototipos_navegacion/v7_siguiente_paso.html` y `prototipos_navegacion/comun/piezas.js`), del Front de hoy o de una decisión de la spec, y la columna Fuente lo dice. Las llaves marcan lo que cambia por sección o por curso. Los textos van sin dos puntos, sin fechas ni plazos, sin nombres de personas y de usted, y entran a `specs/020-textos-sin-ia/textos.md` con T624.

| ID | Dónde | Texto | Fuente |
| --- | --- | --- | --- |
| R25-001 | Título de P13 y entrada del menú | «Mi siguiente paso» | V7 `:1210` y `:944` |
| R25-002 | Sombrero de una sección propia | «Profesor» | `piezas.js:46` |
| R25-003 | Sombrero de un R-18 del curso | «Coordinación del curso» | `piezas.js:46` |
| R25-004 | Sombrero de un R-18 de la carrera (entrega 2) | «Coordinación de la carrera» | `piezas.js:46` |
| R25-005 | Marca de la tarjeta | «Ahora» | V7 `:1085` |
| R25-006 | Línea del documento del R-17 | «R-17 de la sección {n} · Paso {i} de 4» | V7 `:487-489` |
| R25-007 | Línea del documento del R-18 | «R-18 del curso {curso} · Paso {i} de 4» | V7 `:487-489` |
| R25-008 | Línea y botón con dos secciones del mismo número | Suman «del curso {curso}» después del número, como «R-17 de la sección 901 del curso 999002 · Paso 1 de 4» | AD-422 |
| R25-009 | Título del paso 1 | «Subir el export de la sección {n}» | V7 `:466` |
| R25-010 | Título del paso 1 con la última carga rechazada | «Subir el export corregido de la sección {n}» | V7 `:467` |
| R25-011 | Título del paso 2 | «Escribir el análisis de la sección {n}» | V7 `:468` |
| R25-012 | Título del paso 3 | «Declarar el R-17 de la sección {n}» | V7 `:469` |
| R25-013 | Título del paso 2 del R-18 | «Escribir el análisis del curso {curso}» | V7 `:474` |
| R25-014 | Título del paso 3 del R-18 | «Declarar el R-18 del curso {curso}» | V7 `:475` |
| R25-015 | Botón de la tarjeta y de «Después le toca» | «Ir a» y el título con su primera letra en minúscula, como «Ir a subir el export de la sección {n}» | V7 `:480-483` (`rotuloDeIr`) |
| R25-016 | Segundo botón con el mismo verbo | Suma «también» después del verbo, como «Ir a subir también el export de la sección {n}» | V7 `:1066-1076` (FR-284) |
| R25-017 | Razón del paso 1 | «Sin el export de Blackboard no hay resultados que analizar.» | V7 `:506` |
| R25-018 | Razón del paso 1 con la carga rechazada | «La última carga se rechazó y no se publicó. Sin un export corregido no hay resultados que analizar.» | V7 `:505`, con «La última carga» de P2 (`sistema_visual.feature` de la spec 008) |
| R25-019 | Razón del paso 2 | «El export ya está publicado. Falta escribir el análisis de {f} de {t} PI.» | V7 `:507` |
| R25-020 | Razón del paso 3 | «El análisis está escrito. Al declararlo, la sección queda lista para descargar.» y, si la cuenta coordina ese curso, «El análisis está escrito. Al declararlo, la sección queda lista para descargar y suma al R-18 del curso {curso}.» | V7 `:508-512` |
| R25-021 | Razón del paso 3 con cambios sin declarar | «Tiene cambios sin declarar. El R-17 sale con la declaración anterior hasta que pulse Guardar declaración.» | Front `src/servicios/mejora.ts:16` (la V7 `:378-381` dice «Declarar el R-17», AD-419) |
| R25-022 | Razón del paso 2 del R-18 | «Las {t} secciones tienen su R-17 listo. Ya puede escribir el análisis del curso.», y con una sola sección «La sección {n} tiene su R-17 listo. Ya puede escribir el análisis del curso.» (cambio del 2026-12-17, J-207, valor provisional) | V7 `:516` |
| R25-023 | Razón del paso 3 del R-18 | «El análisis del curso está escrito. Falta declararlo.» | V7 `:517` |
| R25-024 | Razón del paso 3 del R-18 desactualizado | «El análisis del curso quedó desactualizado. Revise los textos y declárelo de nuevo.» | Front `AnalisisDelCursoPorIndicador.tsx:70` y V7 `:372` |
| R25-025 | Razón del paso 3 del R-18 con cambios sin declarar | «Tiene cambios sin declarar. El R-18 sale con la declaración anterior hasta que pulse Guardar declaración.» | Front `src/servicios/mejora.ts:18` |
| R25-026 | Título de la sección que sigue | «Después le toca» | V7 `:1216` |
| R25-027 | Título del estado de espera | «Por ahora no le toca nada.» | V7 `:1109` |
| R25-028 | Espera de un R-18 por un R-17 | «El R-18 de {curso} espera el R-17 de la sección {n}, que {verbo} su profesor. {l} de {t} secciones con R-17 listo.», con «sube» en SIN_CARGA, «corrige» en CON_RECHAZO y «termina» en PUBLICADA, y con «sección» cuando {t} es 1, «0 de 1 sección con R-17 listo.», como `conteoR17()` de P7 y P12 (cambio del 2026-12-17, J-206; antes decía siempre «secciones») | V7 `:525-548`, `:600` y `:1180-1189` |
| R25-029 | Espera con varias secciones | «El R-18 de {curso} espera los R-17 de las secciones {a} y {b}, que suben sus profesores. {l} de {t} secciones con R-17 listo.», con «corrigen» o «terminan» cuando todas comparten la causa y «terminan» si no | V7 `:539-548` |
| R25-030 | Espera por una sección sin profesor | «…de la sección {n}, que todavía no tiene profesor asignado.» | Nuevo. La V7 no tiene la etapa SIN_PROFESOR de la ruta 17 (`abet_carga/avance.py:36-47`) |
| R25-031 | Espera por una sección sin plan | «La sección {n} espera el plan de medición, que registra la Coordinación de la carrera.» | Front `MisSecciones.tsx:37-41`, en forma de espera |
| R25-032 | Botón de la espera | «Ir a {curso} para ver qué falta» | V7 `:1166`. La espera de la V7 dice «Ver qué falta» (`:1113`), y P13 usa la forma con «Ir a» porque el botón lleva a otra pantalla (FR-281) |
| R25-033 | Estado de fin con varias secciones | Título «Ya declaró el R-17 de sus {n} secciones.» y párrafo «Puede descargarlos aquí o en Mis secciones.» | AD-418 y J-202, en lugar de «Todo listo.» y «No le falta nada» de la V7 (`:1129` y `:639`) |
| R25-034 | Estado de fin con una sección | Título «Ya declaró el R-17 de su sección.» y párrafo «Puede descargarlo aquí o en Mis secciones.» | AD-418 y J-202 |
| R25-035 | Descarga en el estado de fin | La de `EnlaceR17` de hoy, una por sección, o una por SO con «Descargar el R-17 del SO {so}» | Front `src/componentes/EnlaceR17.tsx` (spec 024) |
| R25-036 | Pie de P13 | «Ver todas mis secciones» | FR-287 |
| R25-037 | P13 sin secciones ni cursos | «No tiene secciones asignadas en el periodo {periodo}.» | Front `src/servicios/rotulos.ts:70`, con el periodo vigente de FR-277 |
| R25-038 | Nombre accesible del menú | «Mi siguiente paso, 1 pendiente», «Mi siguiente paso, {n} pendientes» o «Mi siguiente paso» con 0 | FR-289 |
| R25-039 | Camino de 4 pasos del R-17 | «Subir el export», «Escribir el análisis», «Declarar el R-17» y «Descargar el R-17» | `piezas.js:238` y V7 `:862-867` |
| R25-040 | Camino de 4 pasos del R-18 | «Reunir los R-17», «Escribir el análisis del curso», «Declarar el R-18» y «Descargar el R-18» | V7 `:336` |
| R25-041 | Marcas del Camino | «Hecho», «Ahora», «Corregir» y «Pendiente» | FR-293 y `sistema_visual.feature` de la spec 008 |
| R25-042 | Paso 4 de un documento declarado (entrega 1) | «Puede descargarlo», sin marca de color | AD-418 y J-202 |
| R25-043 | Lo que oye el lector en cada paso | «Paso {i} de 4, {marca}. {nombre}» | FR-293 |
| R25-044 | Línea del paso en P3 y P4 | «R-17 de la sección {n} · Paso {i} de 4, {nombre en minúscula}» | V7 `:492-496` (FR-294) |
| R25-045 | Línea del paso en P12 | «R-18 del curso {curso} · Paso {i} de 4, {nombre en minúscula}» | V7 `:492-496` (FR-297) |
| R25-046 | Sobre «Guardar declaración» de P4 | «Al declarar, el R-17 queda listo para descargar. Si después cambia un texto, declare de nuevo.» | V7 `:346`, con «declare de nuevo» de R25-024 (FR-295) |
| R25-047 | Sobre «Guardar declaración» de P12 | «Al declarar, el R-18 queda listo para descargar. Si después cambia un texto, declare de nuevo.» | V7 `:347` (FR-295) |
| R25-048 | Aviso tras declarar el R-17 | «Declaró el R-17 de la sección {n}. Ya puede descargarlo.» y, sin otro pendiente, «Puede volver a descargarlo desde Mis secciones.» | FR-296 |
| R25-049 | Aviso tras declarar el R-18 | «Declaró el R-18 del curso {curso}. Ya puede descargarlo.» | FR-296 |
| R25-050 | Botón del aviso con otro pendiente | «Ir a Mi siguiente paso» | FR-296 |
| R25-051 | Paso 4 pendiente (entrega 2) | Razón «Declarado. Falta descargarlo.» y botón «Descargar el R-17 de la sección {n}» o «Descargar el R-18 del curso {curso}» | V7 `:470`, `:476`, `:513` y `:520`, con D-122, cerrada el 2026-12-20 con este texto |
| R25-052 | Motivo de un curso en «La carrera» (entrega 2) | «{curso} no puede cerrar su R-18. Falta el R-17 de la sección {n}, {causa}.», con «sin export», «con la carga rechazada», «sin el análisis», «sin declarar» o «sin profesor asignado» | V7 `:525` y `:552-569` |
| R25-053 | Marca de la tarjeta de la carrera (entrega 2) | «Ver y descargar» | V7 `:392` |
| R25-054 | Botón al R-18 de un curso sin control en P13 (enmienda del 2026-12-18) | «Ver el R-18 del curso {curso}» | «Ver el R-18 del curso» de P8 (`src/pantallas/ResumenCurso.tsx:66`) con el código del curso (FR-346, J-214) |
| R25-055 | Segundo botón al R-18 en P13 (enmienda del 2026-12-18) | «Ver también el R-18 del curso {curso}» | R25-054 con «también» después del verbo, como R25-016 (FR-284 y FR-346) |
| R25-056 | Fin de la entrega 2 con R-17 propios (enmienda del 2026-12-19) | «Ya declaró y descargó sus {n} R-17. No le falta nada.» y, con uno, «Ya declaró y descargó su R-17. No le falta nada.» | R25-035 y US-338, con «No le falta nada.» que AD-418 reservaba para cuando el sistema supiera si se descargó (FR-352) |
| R25-057 | Fin de la entrega 2 sin R-17 propios (enmienda del 2026-12-19) | «Ya declaró y descargó el R-18 de su curso. No le falta nada.» y, con varios, «Ya declaró y descargó el R-18 de sus {n} cursos. No le falta nada.» | R25-056 con el R-18 y «curso» (FR-352 y la nota de US-339) |
| R25-058 | Paso 4 en «Después le toca» (enmienda del 2026-12-19) | «Ir a descargar el R-17 de la sección {n}» e «Ir a descargar el R-18 del curso {curso}», y con «también» desde el segundo | Los botones «Ir a» de R25-016 con el verbo de R25-051 (FR-350) |
| R25-059 | Tercer control del mismo verbo (enmienda del 2026-12-19) | «además» después del verbo, como «Ir a subir además el export de la sección {n}», «Descargar además el R-17 del SO {so}» o «Ver además el R-18 del curso {curso}» | La regla de «también» de FR-284 con un tercer adverbio (FR-350) |
| R25-060 | Paso 4 de P2 de una carga con más PI que la plantilla, declarada y sin cambios (enmienda del 2026-12-20) | «No disponible», sin etiqueta de color, y el mensaje de P4, «El R-17 de esta sección no cabe en la plantilla.», que al profesor suma «Escriba a la coordinación de su carrera.» | FR-351 y `R17_SUPERA_PLANTILLA` de `src/servicios/ayudas.ts:148-149` del Front, el mismo texto de P13 y de P4 |

## Estimación y fecha

Entrega 1. Back, unas 3 h de un agente con pruebas primero; Front, unas 12 h, de las que P13 con su módulo de pasos lleva la mitad; humo y medición, 2 h; cierre y publicación, 1,5 h. Entrega 2. Migración y Back, unas 5 h; Front, unas 6 h; humo, cierre y publicación, 2,5 h. Se promete la spec con su plan el 2026-12-17 y cada publicación cuando pasen su humo y su medición, sin fecha fija mientras la suite del Back (unos 16 min por PR) y el cupo de Vercel no se midan para esta versión.

## Riesgos

- El módulo de lo completo sale de P4, que hoy guarda la regla en el componente (`AnalisisPorIndicador.tsx:91` y `:212`). Si el módulo y P4 discrepan, la llegada mandaría a un paso que P4 no muestra. Las pruebas de P4 de las specs 017 y 022 corren sin cambios contra el módulo antes de que P13 lo use.
- El cambio de la llegada mueve pruebas de cinco specs (FR-301) y `ingresar` de `e2e/comun.ts`, que usan todos los humos. Un humo de hoy que espere P2 tras ingresar fallaría en la CI del Front, así que FR-301 se cierra antes de abrir el PR del código.
- El conteo del menú depende de la memoria de la precarga (spec 019). Si el olvido de la ruta 4 tras el primer guardado no ocurre, el conteo quedaría viejo hasta la siguiente época. El escenario «El conteo baja al declarar» y su par del guardado lo cubren.
- PERIODO_VIGENTE de Production no se leyó para esta spec. La medición usa el del clúster desechable, y la comprobación de Production de SC-160 lo lee sin claves.
- Production tiene cinco cuentas COORDINADOR que dictan dentro de su alcance y ninguna PROFESOR (lectura del 2026-12-17). La prueba con profesores reales de J-203 la coordina Jefferson.
- Cambio del 2026-12-18 (acceso al R-18). El retiro del botón bajo el error del .zip por SO (AD-476) mueve las pruebas de `tests/spec024/zip_exige_r18_en_p7.test.tsx` y los humos `e2e/humo_zip.spec.ts`, `e2e/humo_zip_por_so.spec.ts` y `e2e/humo_zip_sin_declarar.spec.ts` del Front, y la guía `docs/capacitacion/guia_quimica.md:173` lo describe. `tests/spec020/documentos.test.ts` solo coteja que cada cita de la guía exista en el código, y «Ver el R-18 del curso» sigue existiendo en la cabecera, así que una guía vieja pasaría en verde y T950 la revisa a mano. P13 calcula con el periodo vigente y P12 abre con el de la cabecera (AD-481). La comprobación de Production de T960 busca con `grep -F` un literal propio de la 0.21.1 en el JS del Front, y «Ver el R-18 del curso» ya está en el de la 0.21.0, así que «Ver también el R-18 del curso» tiene que quedar escrito entero en el código y no armado con un reemplazo. En la entrega 2, FR-305 vuelve el paso 4 del R-18 un control en pantalla, así que `cursosSinControl` lo deja fuera mientras falte descargarlo y lo devuelve tras «Hecho»; US-340 trae tarjetas de cursos de la carrera que `coordina_en_periodo_vigente` no lista y que no reciben el botón; y el fin de US-338 con «No le falta nada» convive con el bloque de FR-346 solo si el R-18 ya se descargó (nota de US-339).
