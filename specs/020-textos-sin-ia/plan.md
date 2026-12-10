# Implementation Plan: Textos con las palabras de la Universidad de Lima, sin señales de redacción generada

**Branch**: `docs/020-textos-sin-ia` del Back, con la implementación en `feat/020-textos-sin-ia` del Back y del Front desde `develop` después de la fusión de la spec 019 (AD-303) | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

## Summary

El Back cambia 16 textos del R-17, del R-18, del aviso de puntaje, del hallazgo de la ruta 13, del 409 de la declaración, del 409 del R-18 propuesto y del 410 del enlace que ya no sirve. Dos de ellos eligen el singular o el plural, los motivos de la hoja Constancia del R-18 toman su texto de un mapa y el encabezado de la tabla ampliada del R-17 se ajusta en varias líneas, sin migraciones ni cambios de la API. El Front cambia 45 textos y quita 2 en P2 a P11, con el singular de cinco textos, la frase de alumnos solo cuando a la sección le faltan y la rejilla que depende solo de los cuadritos. Antes del código, las reglas, los 24 `.feature` cerrados, el contrato, las guías, el ADR-008 y el MASTER.md reciben su cambio fechado, y una prueba en cada repositorio impide que vuelva una frase retirada.

## Technical Context

- **Back.** Python 3.12, FastAPI, openpyxl, psycopg 3 y pytest-bdd 9. Cambian `abet_carga/constancia.py` (`_aviso_de_puntaje()`), `abet_carga/r17.py` (la franja, `ENCABEZADOS_DE_FRECUENCIAS`, `_frecuencias()`, la hoja Constancia, `_columna()` y `FRASE_FINAL`), `abet_carga/r18.py` (`ORIGEN`, el mapa de los motivos y `_hoja_constancia()`), `abet_carga/resultados.py` (el hallazgo), `app/activacion.py`, `app/rutas/mejora.py` (`REGLA_SIN_DEFINIR`) y `app/rutas/resumen_curso.py` (`CURSO_DE_VARIAS_CARRERAS`). Nacen `tests/test_frases_retiradas.py` y los pasos de los nueve `.feature` en `tests/aceptacion/pasos/`.
- **Front.** React 19.3.1, Vite 8.3.5, Tailwind 4.3.3, Vitest 5.0.5 y Playwright 1.64.1. Cambian `src/componentes/ComoVaSuSeccion.tsx`, `Franja.tsx` y `TarjetaDeLaMeta.tsx`, `src/pantallas/ActivarCuenta.tsx`, `Avance.tsx`, `Cargas.tsx`, `MisLogros.tsx`, `MisSecciones.tsx` y `ResultadoCarga.tsx`, y `src/servicios/ayudas.ts`, `formato.ts`, `mejora.ts`, `meta.ts`, `rotulos.ts` y `tablero.ts`. Nacen `tests/spec020/`, con la prueba de frases retiradas sobre `piezasDeFuentes()` de `tests/spec008/cotejo_guia.ts`.
- **Pruebas.** 62 escenarios, 15 en pytest-bdd con 26 casos, 46 con `@delegado_a_vitest` con 67 casos y 1 con `@playwright` con 2 casos. Cada texto que cambia tiene una prueba sobre su salida que falla primero con el texto actual (FR-107), y las pruebas que hoy afirman un texto viejo cambian su literal en la misma tarea que el código.
- **Datos.** Solo los exports de `tests/datos_inventados/` y sus copias con otro Total Pts, los conjuntos R-2026-BORRADOR, R-PRUEBA-INCOMPLETO, R-PRUEBA-SIN-META, R-PRUEBA-SIN-META_LOGRO y R-PRUEBA-SIN-NIVEL_ESPERADO, y la API simulada del Front.
- **Skills.** `redaccion-ieee-q1` para la prosa de los documentos, `ui-con-nombre` y `ui-ux-pro-max` para el MASTER.md, y `superpowers:test-driven-development` para cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | Las cifras no cambian. Los textos nuevos usan las mismas claves de las rutas 12 y 13 y las mismas celdas de la vista, y el R-17 y el R-18 salen iguales celda por celda salvo los textos de `textos.md` (SC-082) |
| II · Privacidad por diseño y solo datos inventados | Ningún texto nuevo lleva un nombre, un correo ni un código de estudiante (FR-106), y los escenarios usan cuentas `@example.invalid` y códigos de 99000000 a 99999999 |
| III · Toda carga es atómica y trazable | La Constancia de P4 y la hoja Constancia del R-17 conservan la huella, el código del conjunto y los códigos de BR-R17-09 (J-153) |
| IV · Las reglas son datos versionados y lo provisional se ve | La franja provisional sale en las mismas condiciones y con la misma bandera, y solo pierde el código del conjunto y la orden de no usar (J-152) |
| V · Contrato, historias auditadas y prueba antes de desplegar | 13 candidatas auditadas por tres lentes y el crítico, los cambios fechados de reglas, `.feature` y documentos antes del código, y una prueba que falla primero por cada texto |
| VI · Capas y privilegio mínimo | No hay dependencias nuevas. La guarda del Back usa `ast` de la biblioteca estándar y la del Front reutiliza su analizador |

## Decisiones de arquitectura tras la auditoría

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-300 | Cambian las cadenas y las pruebas que las afirman, más cuatro cambios de lógica que los textos exigen. (1) El singular y el plural de FR-102, con `alumnos(n)` en el Front. (2) `fraseDeAlumnos()` devuelve `null` cuando la sección llega a la meta, la tarjeta no pinta una frase nula, `hayRejilla` depende solo de `cuadritosDe()` y P6 escribe la frase solo en los PI que no llegan (FR-103). (3) La hoja Constancia del R-18 escribe el texto de cada motivo desde un mapa por su clave, y `SIN_CARGA_PUBLICADA` y `DECLARACION_PENDIENTE` siguen como claves internas. (4) El encabezado de M a Q de la tabla ampliada del R-17 se ajusta en varias líneas con los anchos de hoy, y su fila crece lo necesario (FR-108). Nada más cambia (FR-101) | El crítico pidió listar cada cambio de lógica. Sin el segundo, una sección que llega a la meta perdería su rejilla, y sin el tercero el motivo seguiría siendo su clave |
| AD-301 | `textos.md` es la tabla única de cada texto, ubicado por su literal y su repositorio, con el texto actual, el nuevo, el maestro con su lugar o la operación de la edición mínima y las pruebas que cambian. Los 24 `.feature` cerrados que citan un texto que cambia van en la lista de este plan, y el código no lee ninguna de las dos | La revisión se hace sobre una tabla y no sobre el diff, y la spec 019 corre las líneas mientras se construye esta |
| AD-302 | El Back y el Front salen en la misma versión y en la misma ventana, después de la versión de la spec 019. El cupo de Vercel, que IQBF comparte, se comprueba antes, y el Back sale primero en Production y el Front enseguida, el mismo día | El R-17 y la pantalla deben decir lo mismo, y un cupo agotado podía dejar más de un día el R-17 nuevo junto a la pantalla vieja |
| AD-303 | `feat/020-textos-sin-ia` sale de `develop` después de la fusión de la spec 019, sin esperar `fix/superposicion-tablero`, que no tiene commits. `RESERVA_DE_LA_BARRA` de `src/componentes/Franja.tsx` se mide de nuevo con `e2e/tablero_segmentadores.spec.ts` | La 019 cambia `App.tsx`, `api.ts`, el MASTER.md, `e2e/api_simulada.ts` y pruebas que esta spec también cambia, y la franja de P8 a P10 pierde una oración, así que su alto puede bajar |
| AD-304 | La guarda de US-233 busca las frases de una lista cerrada en las cadenas del código. En el Front las lee `piezasDeFuentes()`, que ya quita los comentarios y une las cadenas sumadas, las plantillas y el texto de JSX. En el Back las lee `ast` sobre `abet_carga/` y `app/`, con las cadenas contiguas ya unidas, sin comentarios ni docstrings y con la excepción de `abet_carga/__main__.py`. Una pasada de texto revisa además las specs vivas y `plantillas/README.md` del Back, y el contrato, `frontend.md`, el índice `docs/specs/feature-index.md`, las dos guías, el ADR-008 y el MASTER.md del Front, donde una frase retirada solo puede ir en una línea que empieza con «Cambio del» o «Estado al» y su fecha, con o sin negrita. Las specs cerradas, como la 004 y la 015, quedan fuera, porque guardan la historia con sus enmiendas | El texto plano daba falsos positivos en comentarios, docstrings y consultas. Las pruebas de cada historia sobre la salida siguen siendo la prueba principal, porque una frase partida en dos cadenas escapa al analizador |
| AD-305 | El humo amplía `e2e/meta_de_la_seccion.spec.ts` con P4 de una sección que llega y otra que no, la franja y la leyenda nuevas a 375 y 1100 px, y P6 con la frase solo en el PI que no llega. `e2e/visual.spec.ts` y `e2e/tablero_segmentadores.spec.ts` siguen iguales salvo los literales de la franja | El crítico pidió ampliar las pruebas que existen y mirar la sección que llega, cuya lógica cambia |

## Project Structure

```text
ABET-ULIMA-Back/specs/020-textos-sin-ia/
  revision-historias.md  spec.md  textos.md  plan.md  tasks.md
  aceptacion/franja_y_hallazgos.feature  respuesta_de_la_meta_sin_excedente.feature  leyendas.feature
  aceptacion/cifras_con_su_unidad.feature  nivel_en_p3_y_constancia.feature  siglas_y_export.feature
  aceptacion/constancia_y_enlaces.feature  coordinacion.feature  documentos_y_guardas.feature
ABET-ULIMA-Back/
  abet_carga/constancia.py  r17.py  r18.py  resultados.py
  app/activacion.py  app/rutas/mejora.py  app/rutas/resumen_curso.py
  tests/test_frases_retiradas.py (nuevo)  tests/aceptacion/pasos/  tests/test_*.py de textos.md
  specs/features/{r17,r18,resultados,mejora,carga-export,avance}/*.spec.md  plantillas/README.md
  specs/001 a 018/aceptacion/ (24 .feature de la lista)  specs/004 y specs/015 (enmiendas fechadas)
ABET-ULIMA-Front/
  src/componentes/ComoVaSuSeccion.tsx  Franja.tsx  TarjetaDeLaMeta.tsx
  src/pantallas/ActivarCuenta.tsx  Avance.tsx  Cargas.tsx  MisLogros.tsx  MisSecciones.tsx  ResultadoCarga.tsx
  src/servicios/ayudas.ts  formato.ts  mejora.ts  meta.ts  rotulos.ts  tablero.ts
  tests/spec020/ (nuevo)  tests/ de textos.md  e2e/meta_de_la_seccion.spec.ts  e2e/api_simulada.ts
  docs/03-api/contrato.md  docs/01-arquitectura/frontend.md  docs/capacitacion/guia_ambiental.md  guia_quimica.md
  docs/00-vision/adr/ADR-008-logros-por-pi-en-el-sistema.md  docs/specs/feature-index.md  design-system/abet-ulima/MASTER.md
```

## Los 24 `.feature` cerrados que se enmiendan

Cada uno recibe el paso con el texto nuevo y, en un comentario fechado, el texto anterior, como el de la spec 004 en `resultados.feature`. `r17_listo_en_el_avance.feature` de la spec 012 no entra, porque cita las claves de la ruta 17, que no cambian.

| Spec | `.feature` |
| --- | --- |
| 001 | `r17_constancia` |
| 004 | `resultados` |
| 005 | `declaracion`, `navegacion` y `semaforo` |
| 007 | `antes_de_subir`, `avance_del_registro` y `rotulos_por_cuenta` |
| 008 | `avance_del_curso`, `capacitacion_en_develop`, `carga_quimica`, `guia_y_privacidad`, `periodo_elegido`, `r17_industrial` y `sistema_visual` |
| 012 | `pantalla_zip_en_p7` |
| 014 | `pantallas_ulima` |
| 015 | `alumnos_que_no_cuentan`, `meta_en_mis_logros` y `respuesta_de_la_meta` |
| 016 | `r18_descarga` y `r18_hojas` |
| 018 | `enlace_que_no_sirve` y `humo_activacion` |

## Frases retiradas (AD-304)

Cada frase es completa y sale de la columna del texto actual de `textos.md`. Ninguna está en un texto nuevo ni en un texto que se queda, y en el código de `develop` (Back 912563f, Front 099b769) cada una aparece solo en el archivo de su fila, en un comentario, en una docstring o en `abet_carga/__main__.py`. Las claves `SIN_CARGA_PUBLICADA` y `DECLARACION_PENDIENTE`, el nombre `abet.v_r17_por_pi`, que las consultas usan, y los fragmentos cortos como «Total Pts» o «Huella» quedan fuera, y sus textos los prueban las historias sobre la salida.

| Fila del Back | Frase |
| --- | --- |
| G4-133 y G4-134 | «No usar como evidencia oficial.» |
| G4-133 | «está aprobado, pero no define todos los parámetros que usa el R-17» |
| G4-027 y G4-086 | «conjunto de reglas no define la meta o el nivel esperado» |
| G4-027 | «La declaración espera a la Coordinación» |
| G4-065 | «y sus notas están entre 1 y 4» |
| G4-152 | «Huella SHA-256» |
| G4-123 | «desde la carga registrada en la base» |
| G4-131 | «Logran / calificados» |
| G4-161 | «sin Total Pts en la base» |
| G4-015 | «y el R-18 propuesto no las mezcla» |
| G4-017 | «responda al correo que lo trajo» |

| Fila del Front | Frase |
| --- | --- |
| G1-140, G1-141 y G3-001 | «No usar como evidencia oficial.» |
| G1-140 | «está aprobado, pero no define todos los parámetros que usan estos resultados» |
| G1-019 | «(PROVISIONAL)» |
| G1-049 | «Lleno, llegó al nivel esperado» |
| G1-050 | «Con borde doble, le faltó para la meta» |
| G1-051 | «Vacío, no llegó» |
| G1-052 | «Borde grueso, ahí se cumple la meta» |
| G1-097 a G1-100 | «la meta pedía» |
| G1-099 | «Pasó la meta por» |
| G1-100 | «Llegó justo» |
| G1-101 | «no entra en este porcentaje» |
| G1-102 | «no entran en este porcentaje» |
| G1-103 | «se rechazó por la nota» |
| G1-104 | «se rechazaron por la nota» |
| G1-133 | «Verde, el logro alcanza la meta de» y «Rojo, todavía no la alcanza» |
| G1-134 | «Verde, desde la meta de» |
| G1-044 | «Logran / calificados» |
| G1-146 | «cada estudiante lleva una nota entera de 1 a 4» |
| G1-147 | «Si un estudiante no tiene nota» y «Un 0 o una nota fuera de 1 a 4» |
| G1-159 | «Algunas filas traen un valor fuera de 1 a 4» |
| G1-017 | «Huella SHA-256» |
| G3-008 | «no tiene cargas en las carreras de su alcance» |
| G1-036 | «La meta de cada PI» |
| G1-150 | «En Blackboard, una columna por PI,» |
| G2-126 | «Cada fila compara un PI de una sección» |
| G1-031 | «Subir otro archivo» |
| G1-165 | «Corrija el archivo en cada fila de la tabla de rechazos» |
| G2-030 | «responda al correo que lo trajo» |
| G2-042 | «Elija otro periodo en la cabecera» |
| G2-100 | «Ver constancia» |
| G2-118 y G2-160 | «Ver la carga» |
| G2-142 | «elija Cargar paquete ZIP y marque sobrescribir» |
| N-01 | «Mis logros por SO», «Logros por SO de la carrera» y «Logros por SO del curso» |
| G2-139 | «Falta la declaración del análisis» |

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Pedido, inventario, señales, maestros, fases 1 y 2, candidatas, auditoría, spec, `.feature` y plan | T150 a T153 |
| 1 · Contrato | Registro de los `.feature`, cambios fechados de reglas, `.feature` cerrados, specs 004 y 015, documentos del Front, guías y MASTER.md, como primeros commits de las ramas `feat` | T160 a T166 |
| 2 · Base | No aplica, la spec no cambia la base, las vistas ni las migraciones | |
| 3 · Back | Pruebas primero y después los textos, el singular, el mapa de motivos, el encabezado del R-17 y la guarda | T170 a T177 |
| 4 · Front | Pruebas primero y después los textos, el singular, la frase de alumnos, la rejilla y la guarda | T180 a T189 |
| 5 · Pruebas | Suites, R-17 y R-18 sin cambios de cifras, matriz, humo y capturas | T190 a T196 |
| 6 · Auditoría | `audit.md` con historia, escenario, prueba y resultado | T200 |
| 7 · Despliegue | PR, fusión, versión y Production en la misma ventana | T210 a T212 |

## Estimación y fecha

Unas 32 horas de trabajo de agente en total, sumadas en `tasks.md`. La construcción empieza después de la fusión de la spec 019, cuya fecha no se conoce, y cabe en dos o tres sesiones. El Back y el Front llegan a Production en la misma ventana (AD-302). La aprobación es el merge del PR de la spec, que Jefferson autoriza sin pedir el sí desde el 2026-12-06.

## Riesgos

- **La spec 019 en paralelo.** Cambia archivos que esta spec también cambia. AD-303 ordena empezar después de su fusión. La rama de esta spec solo agrega documentos y choca solo en `MEMORIA.md`, que se resuelve al ponerla al día con `develop`.
- **Cupo de Vercel.** IQBF comparte el cupo de despliegues, así que la versión se publica cuando el cupo alcanza para el Back y el Front el mismo día (AD-302).
- **Frase partida.** Una frase retirada escrita en dos cadenas que no se suman escapa al analizador. Las pruebas de cada historia sobre la salida la detectan (AD-304).
- **Alto de la franja.** La franja de P8 a P10 pierde una oración, y `RESERVA_DE_LA_BARRA` guarda altos medidos con el texto de hoy (AD-303).
- **Encabezado del R-17.** El ajuste en varias líneas pide `wrap_text` en las celdas de M a Q y un alto de fila explícito, porque openpyxl no calcula el alto. La prueba de FR-108 lee los dos datos del libro.
- **Contrato antes del código.** Un `.feature` cerrado o una guía con el texto nuevo falla hasta que el código cambia, porque pytest-bdd lee los `.feature` y el cotejo exige cada cita en `src/`. Por eso las tareas de contrato van en las ramas `feat` como sus primeros commits, y el PR se abre con todo en verde.
- **Pruebas que hoy afirman el texto viejo.** Unos 60 archivos de prueba cambian su literal. `tests/spec013/guia_del_profesor_ambiental.test.ts` exige hoy «No usar como evidencia oficial.» y cambia en la misma tarea que la guía (T165).
