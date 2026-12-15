# Implementation Plan: R-18 oficial del curso con el análisis de la coordinación

**Branch**: `docs/022-r18-oficial` del Back, desde `develop` en `52eb9b5`, con la implementación en `feat/022-r18-oficial` del Back y del Front desde `develop` después de la fusión de la spec 021 y de `feat/so-y-competencias` en el Front (AD-354) | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

## Enmienda del 2026-12-14 (J-170 y J-172)

El flujo de las rutas 22 y 29 a 31 aplica con cualquier número de secciones. El Back usa las tablas vigentes de la spec 022, con una fila en la foto por cada sección, y Q26 acepta una foto de una sola sección. P12 usa las pestañas, los campos, los grupos de categorías y las acciones que ya existen. La ruta 29 conserva `una_seccion` como dato.

## Summary

El R-18 oficial es el reporte de medición de los indicadores de desempeño (performance indicators, PI) de un curso en un periodo, con la plantilla SIG-01-3-FI-R-18 de la carrera. Reemplaza al R-18 propuesto de las specs 016 y 017, que sale de la ruta 22 con cinco o seis hojas propias y la marca «PROPUESTA» (`abet_carga/r18.py:55`). La coordinación del curso escribe y declara el análisis del curso en la pantalla P12, con un borrador que se guarda solo y una declaración que guarda la foto de las cifras y de las secciones, y la ruta 22 entrega el libro con la plantilla oficial cuando el análisis del curso está declarado y al día.

La spec trae 28 historias, US-260 a US-287, 26 de prioridad P1 y 2 de prioridad P2 (US-268 y US-273), y 12 `.feature` con 228 escenarios y 344 casos. La base suma la migración V1_19 con cinco tablas sin categorías y la consulta de control Q26. El Back suma las rutas 29 a 31, reescribe `abet_carga/r18.py` y cambia la ruta 22. El Front suma P12, retira el botón del R-18 propuesto de P8 y extrae del análisis de la sección las piezas que P12 reutiliza. Nota del 2026-12-11. La revisión de T304 deja 231 escenarios con 347 casos, 172 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (corrección del PR 129, rutas 29 a 31). Siete escenarios nuevos, uno de D1 con dos casos, dos de D3 con cinco casos, y uno cada uno de D6, D7, D8 y D9, dejan 238 escenarios con 358 casos, 179 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (corrección del PR 129, libro). Cinco escenarios nuevos, uno de D2, dos de D4 con cinco casos, uno de D5 y uno de D10, dejan 243 escenarios con 366 casos, 184 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (enmienda de J-173, categorías del análisis del curso). Seis escenarios nuevos en `analisis_base.feature`, quince en `analisis_borrador_y_declaracion.feature`, tres netos en `r18_resumen_por_categorias.feature` y tres delegados a Vitest en `p12_ayuda_y_analisis.feature` dejan 270 escenarios con 412 casos, 208 en pytest-bdd, 56 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-14 (enmienda J-170, J-172 y J-174). Los 12 `.feature` propios de la 022 quedan en 263 escenarios con 399 casos (54 esquemas con 190 filas y 209 simples; 202 en pytest-bdd, 3 de ellos `@manual_local`, 55 delegados a Vitest y 6 a Playwright); con `r17_recuadro_sig.feature` (US-301, J-185) son 13 archivos, 266 escenarios con 402 casos, 205 en pytest-bdd (4 `@manual_local`), y esas son las cifras vigentes.

El contrato que manda es `notas_spec022/decisiones_lider.md` (cambios de diseño 1 a 13). Donde `notas_spec022/diseno.md` difiere, manda decisiones_lider.md, y este plan fija los nombres que los `.feature` dejan como propuesta.

## Technical Context

- **Back.** Python 3.12, FastAPI, psycopg 3, openpyxl 3.1.5 y pytest-bdd. Se crean `abet_carga/analisis_curso.py` (estado del curso, foto y vigencia) y `app/rutas/analisis_curso.py` (rutas 29 a 31), registrada en la tupla de `app/main.py:121`. Se reescribe `abet_carga/r18.py` sobre la plantilla `plantillas/R018_oficial.xlsx`. Cambian `app/rutas/resumen_curso.py` (ruta 22, `:186-219`, y los textos de `:84-85`), `app/permisos.py` (función nueva junto a `puede_declarar`, `:213`), `app/rutas/mejora.py` (`_violacion`, `:436-449`, si se comparte) y `abet_carga/r17.py` (constantes que el R-18 reutiliza).
- **Base.** PostgreSQL 18 en local y Neon en las ramas develop y principal. Flyway aplica `db/migration/V1_19__analisis_del_curso.sql`. Cambian `db/plataforma/neon/crear_rol_app.sql`, `db/plataforma/neon/controles_neon.sql` (Q26) y `db/pruebas/pruebas.sql`. Toda escritura en Neon corre desde el Windows de la casa por `ssh windows-worker`, con las claves por `en_windows.py` y un respaldo previo con `bd/herramientas/respaldar_neon.sh`.
- **Front.** React 19, Vite, Tailwind 4, Vitest y Playwright, sin biblioteca de componentes. Se crean `src/pantallas/AnalisisDelCurso.tsx` (P12), `src/servicios/r18.ts` y `src/componentes/analisis/`. Cambian `src/App.tsx` (fragmento `#/r18?asignatura=`), `src/pantallas/ResumenCurso.tsx` (`:82` y `:100`), `src/servicios/api.ts` (`:562-580`), `src/componentes/AnalisisPorIndicador.tsx`, `design-system/abet-ulima/MASTER.md` y `docs/03-api/contrato.md` (sección 22). Se retira `src/componentes/BotonDelR18.tsx`.
- **Pruebas.** 228 escenarios. 169 corren en pytest-bdd, 3 de ellos con `@manual_local`, que saltan sin el adjunto original de la plantilla. 53 llevan `@delegado_a_vitest` y corren en `tests/spec022/` del Front con la API simulada. 6 llevan `@playwright`, 5 del humo y 1 de P12. Cada tarea escribe primero la prueba de sus escenarios y la ve fallar. Nota del 2026-12-11. La revisión de T304 deja 231 escenarios con 347 casos, 172 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (corrección del PR 129, rutas 29 a 31). Siete escenarios nuevos, uno de D1 con dos casos, dos de D3 con cinco casos, y uno cada uno de D6, D7, D8 y D9, dejan 238 escenarios con 358 casos, 179 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (corrección del PR 129, libro). Cinco escenarios nuevos, uno de D2, dos de D4 con cinco casos, uno de D5 y uno de D10, dejan 243 escenarios con 366 casos, 184 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (enmienda de J-173, categorías del análisis del curso). Seis escenarios nuevos en `analisis_base.feature`, quince en `analisis_borrador_y_declaracion.feature`, tres netos en `r18_resumen_por_categorias.feature` y tres delegados a Vitest en `p12_ayuda_y_analisis.feature` dejan 270 escenarios con 412 casos, 208 en pytest-bdd, 56 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-14 (enmienda J-170, J-172 y J-174). Los 12 `.feature` propios de la 022 quedan en 263 escenarios con 399 casos (54 esquemas con 190 filas y 209 simples; 202 en pytest-bdd, 3 de ellos `@manual_local`, 55 delegados a Vitest y 6 a Playwright); con `r17_recuadro_sig.feature` (US-301, J-185) son 13 archivos, 266 escenarios con 402 casos, 205 en pytest-bdd (4 `@manual_local`), y esas son las cifras vigentes.
- **Datos.** Solo inventados. Cuentas `@example.invalid`, códigos de estudiante de 99000000 a 99999999, curso 999001 con las secciones 901, 902 y 903, curso 999002 con la sección 901, periodo 2026-2 y carrera AMB. La plantilla vaciada no lleva datos del adjunto, y el guion de vaciado no se versiona.
- **Variables.** Ninguna nueva. `VERSION` alimenta la versión de la API que escribe la Constancia.
- **Skills.** `redaccion-ieee-q1` para la prosa de los documentos, `ui-con-nombre` y `ui-ux-pro-max` con el MASTER.md antes de P12, y `superpowers:test-driven-development` en cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | Las cifras salen de `cifras_del_curso()` (`abet_carga/resultados.py:227`) y de `_CIFRAS_POR_SECCION` (`:135`), no de fórmulas del libro, y la declaración guarda su foto en V1_19 para decidir la vigencia |
| II · Privacidad por diseño y solo datos inventados | La ruta 29 no devuelve nombres ni correos, las tablas nuevas rechazan códigos y correos con CHECK, y el libro lleva solo el nombre de la coordinación en D13 por la enmienda de BR-ACCESO-15 (AD-350) |
| III · Toda carga es atómica y trazable | La declaración es solo INSERT, con su cabecera, sus PI y sus secciones en la misma transacción, y la Constancia nombra la carga, la carrera, el conjunto de reglas y la declaración del R-17 de cada sección |
| IV · Las reglas son datos versionados y lo provisional se ve | Un curso con reglas provisionales sale con la franja PROVISIONAL, el título y el nombre del archivo con `_PROVISIONAL`, y la Constancia dice OFICIAL o PROVISIONAL |
| V · Contrato, historias auditadas y prueba antes de desplegar | Candidatas de cuatro ángulos auditadas por tres lentes y el crítico (`revision-historias.md`), reglas BR, sección 22 del contrato y enmiendas de los `.feature` cerrados antes del código |
| VI · Capas y privilegio mínimo | `abet_app` recibe INSERT y UPDATE por columna en el borrador y solo INSERT en la declaración, sin DELETE ni TRUNCATE, y no entra ninguna dependencia nueva |

## Decisiones de arquitectura tras la auditoría

| ID | Decisión | Razón | Alternativa descartada |
| --- | --- | --- | --- |
| AD-340 | (Enmienda del 2026-12-11, AD-340 bis: las columnas `categorias_*` las suma V1_19_1.) V1_19 crea `abet.r18_borrador`, `abet.r18_borrador_pi`, `abet.r18_declaracion`, `abet.r18_declaracion_pi` y `abet.r18_declaracion_seccion`, sin columnas `categorias_*` (cambio de diseño 1). El borrador lleva `version` con `ck_r18_borrador_version` (versión de 1 en adelante) y los textos de a lo sumo 800 caracteres, nulos mientras se escriben. La declaración es solo INSERT, con `uq_r18_declaracion_curso` y `ck_r18_declaracion_version`. Sus PI llevan tipo, causa y acción obligatorias y la foto `logro_pct`, `meta_pct` y `semaforo`, con `ck_r18_declaracion_pi_coherencia` como `V1_15:79` y `ck_r18_declaracion_pi_texto` con los 29 blancos de `V1_15:80-83`. Las secciones apuntan a `uq_seccion_extendida` (`V1_01:63`), a `uq_carga_seccion` (`V1_07:48`) y a `uq_mejora_declaracion_carga` (`V1_15:57`), y los PI a `uq_plan_medicion` (`V1_04:17`) | Las mismas formas de V1_15 dan las mismas garantías que la declaración de la sección, y las FK compuestas impiden una foto que mezcle cursos, periodos o carreras | Reutilizar `abet.mejora_borrador` con una columna de curso, que rompe las FK por carga de V1_15 y mezcla dos reglas de vigencia en una tabla |
| AD-340 bis | V1_19_1 (`db/migration/V1_19_1__categorias_del_analisis_del_curso.sql`, enmienda del 2026-12-11) suma `categorias_causa` y `categorias_accion` (`text[] NOT NULL DEFAULT '{}'`) a `abet.r18_borrador_pi` y a `abet.r18_declaracion_pi`, con `ck_r18_borrador_pi_categorias`, `ck_r18_declaracion_pi_categorias` y `ck_r18_declaracion_pi_clasificacion` copiadas de `V1_17:47-62` y un comentario por columna, y no toca V1_19, que ya está aplicada en la rama develop de Neon. `crear_rol_app.sql` da INSERT y UPDATE por columna de las dos listas del borrador solo si la columna existe, y suma las dos columnas a sus cadenas exactas, así que el archivo sigue sirviendo en una base con V1_19 y sin V1_19_1. Los `sort -t_ -k1,1V -k2,2n` de `scripts/api_local.sh`, `scripts/demo_corte1.sh` y `db/pruebas/correr_pruebas.sh` suman `-k3,3n`, porque sin él V1_19_1 se ordena antes de V1_19 | Copiar V1_17 da las mismas garantías que el R-17, y una migración nueva evita reescribir una versión aplicada | Editar V1_19, que Flyway rechazaría por su suma de verificación en toda base que ya la aplicó |
| AD-341 | `abet_carga/analisis_curso.py` tiene una sola función de vigencia que usan la ruta 29 y la ruta 22. La declaración queda desactualizada cuando cambia, para alguna sección, la carga vigente, la declaración vigente del R-17, el conjunto de PI con calificados o, para algún PI, el logro, la meta o el semáforo del curso frente a la foto (cambio de diseño 2) | Una sola función impide que P12 diga «al día» y la ruta 22 responda 409 con el mismo estado | Una marca `desactualizada` escrita por un disparador en cada carga, que pide escribir en tablas del R-17 y no ve los cambios de reglas |
| AD-342 | Las rutas 29 a 31 llevan la clave del curso en la consulta, `GET /api/r18?periodo=&asignatura=`, `PUT /api/r18/borrador?…` y `POST /api/r18/declaracion?…`, con el periodo obligatorio y sin periodo por omisión. El guardián de sesión, rol y consulta corre antes de leer el cuerpo, como AD-23 en `app/rutas/mejora.py:8-14`. La ruta 31 toma la foto con `SELECT … FOR UPDATE` sobre `abet.r18_borrador`, como `_BORRADOR_PARA_DECLARAR` (`mejora.py:145`), en REPEATABLE READ (`ESCRITURA`, `mejora.py:90`), y repite una vez ante el SQLSTATE 40001 como `_una_vez_mas` (`mejora.py:476`) | El curso no tiene un identificador propio, y el bloqueo del borrador serializa dos pestañas que declaran a la vez | Una ruta con `{curso_id}` en el camino, que pide inventar un identificador que la base no tiene |
| AD-343 | Escribe solo una cuenta COORDINADOR activa con fila de asignatura del curso y periodo (enmienda del 2026-12-15, J-191; antes también la fila de carrera igual a la carrera de las cargas, única por BR-R18-07). La función nueva `puede_analizar_curso()` va en `app/permisos.py` junto a `puede_declarar` (`:213`) y reutiliza `_alcanza` (`:224`). Otra coordinación recibe 403 «El curso no está a su cargo.» y el profesor 403 con `SOLO_COORDINACION` (`app/permisos.py:48`) (cambio de diseño 7) | El alcance por carrera decide la ruta 22 y la ruta 29 para leer, y la firma es de quien tiene el curso a su cargo (J-191) | Dejar escribir a toda cuenta que ve el curso por `secciones_visibles` (`app/permisos.py:134`), que incluye al profesor que dicta una sección |
| AD-344 | El tipo de cada PI del curso sale de `resultados.en_meta(logro, meta)` (`abet_carga/resultados.py:57-61`). Verdadero da BUENA_PRACTICA con VERDE y falso da OPORTUNIDAD_MEJORA con ROJO, sin el corte rojo. Un PI sin calificados no lleva fila. Una meta nula por cargas que no coinciden en `_CIFRAS_DEL_CURSO` (`resultados.py:148-171`) da el bloqueo REGLAS_DISTINTAS (D-115) (cambio de diseño 4) | `cifras_del_curso()` no trae el corte rojo, y el plan de acción del R-18 oficial solo distingue logrado de no logrado | Calcular el semáforo de tres colores con `semaforo()` (`resultados.py:90`), que pide un corte que el curso no tiene |
| AD-345 | La ruta 22 deja de armar el R-18 propuesto. Responde 409 sin análisis declarado y 409 con el análisis desactualizado, después de los 409 de secciones, carreras, reglas y R-17 pendientes. El nombre es `R018_{codigo}_{periodo}[_PROVISIONAL].xlsx` con `Cache-Control: no-store` y `nosniff`, la lectura sigue en REPEATABLE READ READ ONLY (`_SOLO_LECTURA`, `resumen_curso.py:75`) y la línea `evento=descarga_r18` incluye siempre `analisis=curso` (enmienda del 2026-12-14, J-172). La ruta 22 conserva el resto de la consulta de la sección 19 del contrato | El libro oficial solo vale con un análisis firme, y el orden de los 409 es el mismo que ve P12 | Entregar el libro con los cuadros vacíos y una marca, que es el R-18 propuesto con otro formato |
| AD-346 | `abet_carga/r18.py` se reescribe sobre `plantillas/R018_oficial.xlsx` con cuatro hojas, I_y_II, III_y_IV, «Resumen por categorías» y «Constancia». Se retiran «Curso», «Por sección», «Acciones de mejora» y «Síntesis por PI» (`HOJAS`, `r18.py:60`), y la hoja «Información por asignatura» del adjunto no entra (D-111). Las piezas que sirven a los dos reportes se importan de `abet_carga/r17.py` (`LOGOTIPO`, `:115`, `_logotipo`, `:560`, `_franja`, `:639`, `_propiedades`, `:807`, y los textos de `:131-132`). La plantilla vaciada quita los ocho formatos condicionales de F7:F8 de `III_y_IV`, cuyos umbrales fijos de 0,75, 0,8 y 0,87 se pisan entre sí y no siguen una meta distinta de 0,80, así que el libro no colorea el logro del curso y H dice si llegó a la meta | La plantilla oficial fija la geometría y el texto, y el código solo escribe valores | Conservar el libro propuesto y sumar dos hojas, que deja dos formatos del mismo reporte |
| AD-347 | La sección II escribe las cifras del sistema. F es calificados menos logrados, G logrados y H calificados, I es `pct_logro_sobre_calificados` de la sección con formato 0.0 %, y la fila del PI lleva `pct_sobre_calificados` del curso con formato 0.00 %. La sección III usa 0.0 % para el logro y 0 % para la meta entera, y 0.0 % para una meta con decimales, para que 72,5 % no se lea 73 % (enmienda del 2026-12-11, corrección del PR 129, D10). H suma los calificados, F más G, y no el total de alumnos de la sección, así que una sección con calificados y SIN_EVIDENCIA a la vez da 18 en H y no 20 (D5). Una prueba compara I con E24 del R-17 de cada carga, y la Constancia anota el nivel esperado cuando no es 3 (cambio de diseño 5) | Las cifras del R-18 y las del R-17 de cada sección deben coincidir celda por celda | Copiar las fórmulas del adjunto, que recalculan con el nivel 3 fijo |
| AD-348 | Los cuadros A y B llevan un renglón combinado B:J por PI, con «PI 5.1 · Oportunidad de mejora» y el análisis debajo, como `componer_recuadros()` (`r17.py:591`). El alto se calcula a mano a 15 puntos por línea con unos 132 caracteres por línea, el 90 % de 147,5. Un campo de 800 da 7 líneas más el rótulo, 8 líneas y 120 puntos, lejos del tope de 409. `alto_de_fila_final()` (`r17.py:624-626`) no se usa, porque resta 30 puntos para el recuadro del R-17 (cambio de diseño 6). La sección I de `I_y_II` sigue la misma regla con los anchos de C:D (28,8), E:F (27,0) y G:I (34,0), toma el mayor número de líneas de las tres celdas y queda entre 15 y 409 puntos. El líder confirma este cálculo el 2026-12-10 frente al punto 6 de `decisiones_lider.md` | Un renglón por PI se lee y se imprime sin cortar el texto | Un solo recuadro con todos los PI, que con seis PI de 800 caracteres pasa el tope de alto de Excel |
| AD-349 | La forma SIG-01-3-FI-R-18 se reinyecta en el dibujo de la hoja I_y_II, la única que la trae en el adjunto (`r18_plantilla.feature:160-162`), desde un fragmento XML versionado, `plantillas/R018_forma.xml`, porque openpyxl no conserva las formas al guardar. Una prueba relee el zip y busca el `xdr:sp`, y una tarea manual abre el libro en Microsoft Excel de la Mac. Si Excel pide reparación, la forma pasa a texto en F2:J6 con borde. La errata «Fecha: 10/062025» se copia literal (D-114) (cambio de diseño 9) | La forma es parte de la plantilla controlada del sistema de gestión, y la prueba de `notas_spec022/prueba_forma.md` muestra que openpyxl vuelve a abrir el libro con la forma reinyectada y que LibreOffice la dibuja junto al logotipo | Dibujar la forma con openpyxl, que no la soporta, o dejarla fuera, que cambia el formato controlado |
| AD-350 | D13 lleva el nombre de la cuenta que declara el análisis del curso y D14 el día de esa declaración en hora de Lima, con formato `dd/mm/yyyy` | La plantilla pide al coordinador en D13, y el nombre ya vive en la base desde la spec 010 | Escribir el correo de la cuenta, que BR-R18-05 prohíbe |
| AD-351 | Más de 44 secciones da 422 «El curso tiene 45 secciones y el R-18 admite hasta 44.» en la ruta 22 y el bloqueo MAS_DE_44_SECCIONES en la ruta 29 (J-175). Más de seis PI da 422 «El curso mide 7 PI y el R-18 admite hasta 6.» solo en la ruta 22, como guarda, porque una carga de siete PI ya tiene el motivo SUPERA_PLANTILLA en su sección (`TOPE_DE_PI`, `r17.py:125`) y la ruta 29 lo muestra así. La ruta 29 no suma un bloqueo MAS_DE_SEIS_PI (cambio de diseño 10). Nota del 2026-12-11. La guarda de la ruta 22 no se alcanza con datos, porque cada carga cuenta como PI suyos todos los del plan de su carrera (`abet_carga/r17.py:215` y `R__vista_r17_por_pi.sql:53-56`) y el estado del curso ya lee solo el plan de la carrera de las cargas (`abet_carga/analisis_curso.py`, `estado_del_curso`), así que un plan de siete PI da 409 «Faltan R-17» y no 422. Se conserva como defensa, y su escenario fuerza la lectura del plan sin tocar `r17.py` | Con el plan de medición por asignatura y periodo todas las secciones miden los mismos PI, así que un curso de siete PI no llega a «listo» | Un bloqueo MAS_DE_SEIS_PI en la ruta 29, que no tiene caso alcanzable y obliga a un escenario sin datos posibles |
| AD-352 | La ruta 29 no devuelve el plan de acción, que solo escribe el libro. Devuelve por PI lo declarado por cada sección, con su logro, tipo, causa, acción y categorías, y sus conteos, para la ayuda de P12, y el catálogo de categorías, que el Front tolera ausente | Ninguna historia de pantalla muestra el plan de acción, y la ayuda de J-173 sí muestra lo que declaró cada sección | Devolver el plan de acción y dejarlo sin uso en el Front |
| AD-353 | `_violacion` (`mejora.py:436-449`) mapea `*_sin_codigos` y deja el resto en `raise`. La ruta 31 suma un mapa propio para `ck_r18_declaracion_pi_texto`, `ck_r18_declaracion_pi_coherencia`, `ck_r18_borrador_pi_sin_codigos` y `ck_r18_declaracion_pi_sin_codigos`, con los textos de `mejora.py:68-75` | Sin el mapa, una violación de CHECK que escapa a la validación previa sale como 500 | Validar solo en Python, que deja la base como única defensa sin mensaje |
| AD-354 | El Front de la 022 sale de `develop` después de la fusión de la spec 021 y de `feat/so-y-competencias` (J-176). Extrae `Campo` (`AnalisisPorIndicador.tsx:268`), `Insignia` (`:119`) y el guardado con versión a `src/componentes/analisis/`, adopta las pestañas por PI de la 021 y guarda lo pendiente antes de cambiar de periodo | La 021 reescribe `AnalisisPorIndicador.tsx` y `feat/so-y-competencias` cambia `ResumenCurso.tsx`, `MASTER.md` y el contrato, así que trabajar en paralelo deja conflictos en los mismos archivos | Copiar los componentes en P12, que duplica el guardado con versión y sus siete rondas de revisión de la spec 011 |
| AD-355 | P12 copia los textos del Back. El bloqueo MAS_DE_44_SECCIONES llega en un 200 y P12 escribe «El curso tiene más de 44 secciones y el R-18 admite hasta 44.» (`p12_entrada_y_estados.feature:172`, propuesta que pasa por `specs/020-textos-sin-ia/textos.md`), y el 409 sin secciones copia «Ninguna sección del curso está a su cargo en el periodo.». Los escenarios de `p12_entrada_y_estados.feature:164-185` ya traen esas enmiendas, y la tarea T315 las comprueba antes del código | El Back responde 200 con bloqueo y no 422, y el texto del 409 es uno solo en la API | Simular en el Front un 422 que el Back no envía |
| AD-356 | La guarda del R-18 propuesto es una tupla propia, `FRASES_DEL_PROPUESTO`, en `tests/test_frases_retiradas.py`, con su tabla en este plan. La tupla de la spec 020 (`:31-43`) y su comparación con la tabla de `020/plan.md` (`:184-188`) no cambian. El estado PROPUESTA de `mejora.py:371` queda como excepción, porque nombra otra cosa | Mezclar las dos listas rompe la igualdad que la guarda de la 020 exige con su tabla | Borrar las frases sin guarda, que deja volver el texto del propuesto en un cambio futuro |
| AD-357 | V1_19 llega primero a la rama develop y a la principal de Neon desde el Windows, con un respaldo previo y Q26 en 0 filas. Enseguida, en la misma ventana y antes del Back, corre `db/plataforma/neon/crear_rol_app.sql` sin `APP_DB_CLAVE`, como `herramientas_neon/migrar_018.sh`, porque el callback `afterMigrate__permisos_lectura.sql` no da permisos a `abet_app` sobre las tablas nuevas (los de V1_19 viven solo en `crear_rol_app.sql:155-168`), y se comprueba `has_table_privilege('abet_app', 'abet.r18_declaracion', 'SELECT')` en cada base antes de publicar el Back (enmienda del 2026-12-11; sin ese paso la ruta 22 responde 500 con el SQLSTATE 42501 en todo curso de varias secciones). El guion `migrar_019.sh` repite los dos pasos. Después sale el Back y al final el Front, en la versión siguiente a la 0.11.0 de `feat/so-y-competencias`, en principio la 0.12.0 | Las rutas nuevas fallan sin las tablas, y el Front sin las rutas | Desplegar el Back y aplicar V1_19 después, que deja la ruta 22 respondiendo 500 entre los dos pasos |
| AD-372 | (Enmienda J-185 del 2026-12-11.) `forma_r18.reinyectar_forma(contenido, *, fragmento=FRAGMENTO, hoja=HOJA)` recibe el fragmento y la hoja, con los valores del R-18 por omisión y el nombre de la hoja en sus mensajes. `r17._generar` guarda el libro en `io.BytesIO`, reinyecta `plantillas/R017_forma.xml` en «Cursos de Carrera» y recién entonces escribe el archivo, como `abet_carga/r18.py`. El ancla va de H1 a I4 y termina en el borde derecho de la columna I | Un solo código de reinyección para los dos reportes, y un libro sin recuadro nunca queda en la carpeta de `db/herramientas/ensayar_capacitacion.py` ni en la de `db/herramientas/sembrar_demostracion.py`, que no se borran | Un módulo `forma_sig.py` o una copia de la función para el R-17, y reinyectar después de `libro.save(ruta)` |
| AD-384 | (Enmienda J-192 del 2026-12-15.) V1_21 crea `uq_coordinacion_alcance_curso`, un índice único parcial sobre `acceso.coordinacion_alcance (asignatura_id, periodo_id) WHERE asignatura_id IS NOT NULL`, después de un bloque DO que detiene la migración y nombra el `asignatura_id` y el `periodo_id` si la base ya tiene un curso con dos coordinaciones. El índice cuenta las cuentas dadas de baja y deja fuera las filas de carrera. `registrar_coordinacion.py` revisa el curso en la lectura y otra vez dentro de la transacción de escritura, y el INSERT del alcance pasa a `ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance`, para que un choque con el índice detenga la escritura en vez de dejar una cuenta sin su curso. Si otra escritura gana la carrera entre la revisión y el INSERT, el guion reconoce el nombre del índice en el error y sale con 1 y el aviso del curso ocupado, y las semillas y los ayudantes de prueba que dan un curso usan el mismo destino | Desde J-191 firma el R-18 una sola coordinación por curso, y la base es el único lugar que lo garantiza frente al guion, a un INSERT a mano y a dos corridas a la vez | Una restricción UNIQUE con NULLS DISTINCT sobre las mismas columnas, que daría el mismo efecto pero dejaría implícito que las filas de carrera quedan fuera porque sus columnas son nulas, y una consulta de control Q27, que solo avisa después del hecho |

## Project Structure

```text
ABET-ULIMA-Back
├── abet_carga/
│   ├── analisis_curso.py          nuevo, estado del curso, foto y vigencia (AD-341)
│   ├── r18.py                     reescrito sobre la plantilla oficial (AD-346)
│   └── r17.py                     piezas compartidas, sin cambio de salida
├── app/
│   ├── main.py                    registra analisis_curso
│   ├── permisos.py                puede_analizar_curso() (AD-343)
│   └── rutas/
│       ├── analisis_curso.py      nuevo, rutas 29 a 31
│       └── resumen_curso.py       ruta 22 oficial (AD-345)
├── db/
│   ├── migration/V1_19__analisis_del_curso.sql
│   ├── plataforma/neon/crear_rol_app.sql y controles_neon.sql (Q26)
│   └── pruebas/pruebas.sql
├── plantillas/
│   ├── R018_oficial.xlsx          dos hojas, sin fórmulas ni datos
│   ├── R018_forma.xml             forma SIG-01-3-FI-R-18 (AD-349)
│   └── README.md                  secciones del R-18
├── scripts/preflight.sh           PLANTILLA_R18 en las reglas 1 y 2
├── specs/022-r18-oficial/         spec.md, plan.md, tasks.md, aceptacion/, audit.md
├── specs/features/r18/r18.spec.md y acceso/acceso.spec.md
└── tests/
    ├── aceptacion/pasos/test_analisis_*_feature.py y test_r18_*_feature.py
    ├── test_plantilla_r18.py
    └── test_frases_retiradas.py

ABET-ULIMA-Front
├── docs/03-api/contrato.md        sección 22
├── design-system/abet-ulima/MASTER.md
├── src/
│   ├── App.tsx                    fragmento #/r18?asignatura=
│   ├── componentes/analisis/      Campo, Insignia y guardado con versión (AD-354)
│   ├── pantallas/AnalisisDelCurso.tsx   P12
│   ├── pantallas/ResumenCurso.tsx      botón «Ver el R-18 del curso»
│   └── servicios/r18.ts y api.ts
├── tests/spec022/
└── e2e/humo_r18.spec.ts, humo.spec.ts y api_simulada.ts
```

## Mapa de celdas del libro

### Libro entero

| Elemento | Valor |
| --- | --- |
| Título | «R-18 999001 2026-2», con « PROVISIONAL» al final cuando corresponde |
| Propiedades | Creador ABET_SIS_MED, sin Company, como `_propiedades()` (`r17.py:807`) |
| Logotipo | `plantillas/R017_logotipo.png` (el mismo archivo que usa el R-17, `abet_carga/r17.py:115`) con el ancla del adjunto, de B1 a C5, solo en I_y_II (`r18_plantilla.feature:94-99`) |
| Plantilla | `plantillas/R018_oficial.xlsx` con las dos hojas del adjunto, sin fórmulas y con fechas fijas |
| Forma | SIG-01-3-FI-R-18 desde `plantillas/R018_forma.xml`, con la errata «Fecha: 10/062025» (D-114). Desde el 2026-12-11 (J-185) dice «Fecha: 11/12/2026» y «Versión: N° 3», y el R-17 lleva la forma SIG-01-3-FI-R-17 desde `plantillas/R017_forma.xml`, de H1 a I4 de «Cursos de Carrera» (AD-372) |
| Versionado | `scripts/preflight.sh:71` suma PLANTILLA_R18 junto a PLANTILLA_R17, y las reglas de `:250-256` y `:317-321` la revisan. `.gitignore:7` y `:21` suman `!plantillas/R018_oficial.xlsx` |

### Hoja I_y_II

| Celdas | Contenido |
| --- | --- |
| B7 | «Carrera de {carrera}» |
| D11, D12 | Código del curso como texto y nombre |
| D13, D14 | Coordinador y fecha dd/mm/yyyy (AD-350) |
| H14 | Periodo |
| B8:I8 | Franja PROVISIONAL combinada, con el estilo de `_franja()` (`r17.py:639-650`), solo en un curso provisional |
| Filas 19 y 20 | Sección I. B el PI, C:D su descripción, E:F el instrumento y G:I la descripción del instrumento, con el alto de AD-348 |
| B22 | Título de la sección II |
| F24 | PI del primer bloque de 49 filas |
| Filas 26 a 69 | Hasta 44 secciones, con B:E combinadas, F no logrados, G logrados, H calificados e I logro de la sección en 0.0 % |
| Fila 70 | «Porcentaje de cumplimiento del indicador de desempeño (PI)» y F70 con el logro del curso en 0.00 % |
| F73, filas 75 a 118, F119 | Segundo bloque |

Con 1 PI se ocultan la fila 20 y las filas 73 a 119, y el área de impresión llega a la fila 70. Con 2 PI la geometría es la de la plantilla y el área llega a la fila 119. Con n PI mayor que 2 se insertan n − 2 filas en la sección I y se copian bloques. Con 6 PI la sección I va de la fila 19 a la 24, el título de la sección II pasa a B26, los bloques empiezan en las filas 28, 77, 126, 175, 224 y 273, las secciones en la fila 30 de cada bloque, los totales en las filas 74, 123, 172, 221, 270 y 319, y el área llega a la fila 319. Una sección sin calificados deja H e I vacías, y un PI sin calificados en el curso deja el total vacío.

### Hoja III_y_IV

| Celdas | Contenido |
| --- | --- |
| Filas 7 y 8 | B el PI, C su descripción, D el instrumento, E su descripción, F el logro en 0.0 %, G la meta en 0 % y H el plan de acción |
| H, logrado | «¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas.» |
| H, no logrado | «El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar, inicie el proceso de mejora: Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura» (D-112) |
| B10 | «Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; de superarse, llene solo el segundo (B).», literal (D-112) |
| Cuadro A | Un renglón B:J por PI con calificados, con «PI 5.1 · Oportunidad de mejora» o «PI 5.2 · Buena práctica» y la causa debajo (AD-348) |
| Cuadro B | Un renglón B:J por PI con calificados, con el mismo rótulo y la acción debajo |
| Firma | «Firma del Coordinador de Asignatura» |

| PI | Filas de PI | Cuadro A | Rótulo B | Cuadro B | Firma | Área |
| --- | --- | --- | --- | --- | --- | --- |
| Plantilla | 7 y 8 | B13:J13 | B15 | B16:J16 | F19 | hasta la fila 20 |
| 2 | 7 y 8 | 13 y 14 | B16 | 17 y 18 | F21 | hasta la fila 22 |
| 6 | 7 a 12 | 17 a 22 | B24 | 25 a 30 | F33 | hasta la fila 34 |

Un PI sin calificados deja F y H vacías y no lleva renglón.

### Hoja «Resumen por categorías»

Cada PI lleva el cuadro «Conteo por categoría del PI {pi}», con las filas OM·Causas, OM·Acciones, BP·Causas y BP·Acciones y las columnas Contenido, Metodología, Alumnos, Articulación curricular, Sin clasificar y Textos, más la nota NOTA_CONTEO (`r18.py:93`). Debajo van los textos con las columnas Sección, Tipo, Campo, Categorías, unidas con «; », y Texto, ordenados por tipo, campo y sección, o «Sin textos declarados en este indicador.». El conteo toma las declaraciones vigentes del R-17. Enmienda del 2026-12-11 (K5). Después de las filas de las secciones de cada PI van dos filas con «Curso» en la columna Sección, la causa y luego la acción de la declaración vigente del curso, con su tipo, sus categorías (nombres unidos con «; » o «Sin clasificar») y su texto, partido como los demás con `_partes_del_texto()`. Los conteos solo incluyen textos de los R-17. Desde la enmienda del 2026-12-14 (J-172), las filas «Curso» también aparecen cuando el curso tiene una sola sección. La hoja no lleva nombres y conserva BR-R18-12 y BR-R18-14. Tampoco lleva «Totales del curso», porque sumar los conteos de PI distintos mezcla indicadores, y cada bloque trae los suyos. Enmienda del 2026-12-11 (corrección del PR 129, D4). Un texto de un R-17 ya declarado que pasa de 27 líneas a 63 caracteres por línea sigue en filas seguidas, partido solo en sus saltos de línea y con 27 líneas o menos en cada una (`_partes_del_texto()` de `abet_carga/r18.py`), para que ninguna fila pase de los 409 puntos de Excel. Las filas de continuación repiten Sección, Tipo, Campo y Categorías, y el conteo sigue contando textos.

### Hoja «Constancia»

| Rótulo | Valor |
| --- | --- |
| Documento | «Constancia del R-18» |
| Periodo, Asignatura | Los del curso |
| Origen | «R-17 de la carga publicada de cada sección» |
| Versión de la API | El contenido de `VERSION` |
| Análisis del curso | «Declaración N del R-18» |
| Declarado por | «Coordinación del curso» |
| Declarado el (hora de Lima) | Fecha y hora de la declaración |
| Carácter del R-18 | OFICIAL o PROVISIONAL |
| Filas por sección | Sección, Carga, Carrera, Conjunto de reglas y Declaración del R-17 |
| Nivel esperado del PI X | Solo cuando no es 3 |
| Frase final | «Los números de este R-18 los calcula el sistema desde las cargas registradas, no desde fórmulas.» |

Enmienda del 2026-12-11 (corrección del PR 129, D2). La hoja se ajusta a una página A4 de ancho y a las de alto que hagan falta (`fitToWidth` 1, `fitToHeight` 0 y `fitToPage`), como `_hoja_constancia()` del R-17 (`abet_carga/r17.py:762-766`), para que los rótulos de la columna A y sus valores de la columna B no queden en páginas distintas.

## Los `.feature` cerrados que se enmiendan

Cada archivo recibe una nota fechada «Cambio del 2026-12-10 (spec 022)» en su encabezado y en cada escenario que cambia, sin borrar el texto anterior, como hizo la spec 020 con sus 24 archivos.

| Spec | Archivo | Escenarios | Cambio |
| --- | --- | --- | --- |
| 016 | `r18_descarga.feature` | 8 | La ruta 22 entrega el R-18 oficial, el nombre pierde `_PROPUESTA` y suma los 409 del análisis |
| 016 | `r18_hojas.feature` | 14 | Las hojas «Curso» y «Por sección» se retiran, y sus cifras pasan a la sección II |
| 016 | `r18_en_p8.feature` | 5 | El botón de P8 pasa a «Ver el R-18 del curso» y abre P12 |
| 016 | `humo_con_la_cuenta_del_director.feature` | 3 | El humo de solo lectura deja de descargar el R-18 propuesto |
| 017 | `r18_acciones_con_categorias.feature` | 5 | «Acciones de mejora» se retira, y los conteos pasan a «Resumen por categorías» |
| 017 | `r18_sintesis_bloque.feature` | 13 | «Síntesis por PI» se retira, y su bloque pasa a III_y_IV |
| 017 | `r18_sintesis_conteos.feature` | 14 | Los conteos pasan a «Resumen por categorías» con BR-R18-12 viva |
| 017 | `humo_clasificacion.feature` | 4 | Los escenarios 1 y 2 leen «Resumen por categorías» en lugar de «Síntesis por PI» |
| 020 | `coordinacion.feature` | 5 | Los escenarios de `:29` y `:36` pierden «R-18 propuesto» en el texto del 409, y el de `:43` cambia sus filas de «Constancia» por las de la hoja oficial, que ya no trae «Origen de las cifras» (US-276) |

`tests/aceptacion/pasos/test_lectura_gherkin_es.py` cambia los conteos de la 016 (`:1173`, de 69 escenarios y 80 casos a 42 y 46) y de la 017 (`:1219`, de 106 escenarios y 118 casos a 74 y 86), y revisa los de la 020 (`:1397`, 62 escenarios). Las líneas son las de la base 52eb9b5. En `origin/develop` (28fb62d) la prueba de la 016 está en `:1224`, la de la 017 en `:1270` y la de la 020 en `:1448`, y esta última ya cuenta 54 escenarios con 83 casos, así que la tarea T314 se rehace sobre `develop` y no sobre los números de esta base. Las líneas **Prueba** de BR-R18-01 a BR-R18-15 se actualizan, y `scripts/matriz_cumplimiento.py` vuelve a ligar cada regla con su prueba.

## Pruebas que se reemplazan o cambian

| Archivo | Cambio |
| --- | --- |
| `tests/aceptacion/pasos/test_r18_feature.py` | Se reemplaza por `test_r18_descarga_oficial_feature.py`, `test_r18_hojas_oficiales_feature.py` y `test_r18_marcas_feature.py`. Su `MARCA` (`:47`) sale con el propuesto |
| `tests/aceptacion/pasos/test_sintesis_por_pi_feature.py` | Se reemplaza por `test_r18_resumen_categorias_feature.py` |
| `tests/aceptacion/pasos/test_coordinacion_feature.py` | `DETAIL_409` (`:27`) pierde «R-18 propuesto», y la carga de `test_r18_feature.py` (`:30-32`) pasa al módulo nuevo |
| `tests/test_cifras_del_curso.py` | El caso de BR-R18-03 compara con la sección II |
| `tests/test_rutas_protegidas.py` y `tests/rutas_registradas.py` | Las rutas 29 a 31 entran solas al recorrido, y la prueba suma sus tres pares a la lista de `:49-61` (como la ruta 22 en `:58`) y a la de rutas sin identificador (`:102-105`). `rutas_registradas.py:51` falla ante un parámetro de consulta obligatorio que no sabe armar, así que `periodo` y `asignatura` se declaran `str \| None = None` como en la ruta 22 (`app/rutas/resumen_curso.py:188-189`) y su 422 se responde a mano |
| `tests/test_barrido_017.py` | Deja de nombrar los archivos de la 017 que se retiran |
| `tests/test_frases_retiradas.py` | Suma `FRASES_DEL_PROPUESTO` (AD-356) |
| `tests/test_plantilla_r18.py` | Nuevo, relee la plantilla, la forma y el zip |
| Front `tests/spec016/api_r18.test.ts`, `comun.tsx` y `r18_en_p8.test.tsx` | Pierden `_PROPUESTA` y el botón del propuesto |
| Front `tests/spec020/export_y_botones.test.tsx` y `tests/tablero/resumen_del_curso.test.tsx` | Leen el botón «Ver el R-18 del curso» |
| Front `e2e/humo_r18.spec.ts`, `e2e/humo.spec.ts:277` y `e2e/r18_en_p8_y_p2.spec.ts` | Leen el libro oficial y P12 |

## Frases retiradas del R-18 propuesto (AD-356)

| Repositorio | Frase | Lugar actual |
| --- | --- | --- |
| Back | «PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera.» | `abet_carga/r18.py:55` |
| Back | «R-18 por asignatura (propuesta)» | `abet_carga/r18.py:259` |
| Back | «Constancia del R-18 propuesto» | `abet_carga/r18.py:567` |
| Back | «en un R-18 propuesto» | `app/rutas/resumen_curso.py:85` |
| Back | «Ninguna sección del curso tiene una carga publicada para el R-18.» | `app/rutas/resumen_curso.py:84` |
| Front | «Descargar el R-18 del curso (propuesta)» | `src/componentes/BotonDelR18.tsx:10` |
| Front | «Este formato es una propuesta y no es la plantilla oficial del R-18 de la carrera.» | `src/componentes/BotonDelR18.tsx:12` |

El MASTER.md retira la palabra «propuesta» de `:96`, `:98` y `:205` y suma la sección de P12.

## Phases

| Fase | Contenido | Lugar |
| --- | --- | --- |
| 0 · Contexto | Lectores, candidatas, auditoría, decisiones del líder, `.feature`, spec y este plan | Back |
| 1 · Contrato | BR-R18-16 en adelante y enmiendas de BR-R18-01 a BR-R18-15, BR-ACCESO-15 y BR-ACCESO-27, sección 22 del contrato, enmiendas de los `.feature` cerrados y de los conteos | Back y Front |
| 2 · Base | V1_19, permisos de `abet_app`, Q26 y pruebas en un clúster desechable, y V1_19 en la rama develop de Neon desde el Windows con respaldo | Base |
| 3 · Back | Estado del curso, vigencia, rutas 29 a 31 y ruta 22 | Back |
| 4 · Libro | Plantilla, cuatro hojas, forma, retiro del propuesto y apertura en Excel de la Mac | Back |
| 5 · Front | Skills de interfaz y MASTER.md, extracción de componentes, P12, P8 y humo con Playwright | Front |
| 6 · Cierre | `audit.md`, Verification fechada de las specs vivas, revisión de otro proveedor, MEMORIA y CHANGELOG | Back y Front |
| 7 · Despliegue | Respaldo y V1_19 en la principal desde el Windows, Back y Front en la versión siguiente a la 0.11.0 | Base, Back y Front |

## Estimación y fecha

`tasks.md` suma 80,1 horas en 42 tareas pendientes, de 46 en total. La fecha se promete solo después de la aprobación de la spec y de la fusión de la 021 y de `feat/so-y-competencias`, que ya están en `develop` (PR #119 y #120), porque el Front depende de las dos (AD-354). El Back y la base pueden avanzar antes, en `feat/022-r18-oficial` del Back, sin tocar archivos de esas ramas salvo `test_lectura_gherkin_es.py`, que se rebasa al final.

## Orden de despliegue y sesiones en curso

1. La spec 021 (`feat/021-p4-tabla-y-pestanas`) y `feat/so-y-competencias`, que planea la 0.11.0, se fusionan primero. Las dos cambian `tests/aceptacion/pasos/test_lectura_gherkin_es.py` en el Back, y en el Front tocan `MASTER.md`, `docs/03-api/contrato.md`, `ResumenCurso.tsx` y `AnalisisPorIndicador.tsx`.
2. La 022 del Back se construye en paralelo sobre `develop`, con V1_19, que ninguna de las dos usa, y se rebasa sobre la 0.11.0 antes de su PR.
3. El Front de la 022 sale de `develop` después de la 0.11.0 (J-176).
4. V1_19 se aplica en la rama develop de Neon en la fase 2 y en la principal en la fase 7, las dos desde el Windows y con `bd/herramientas/respaldar_neon.sh` antes.
5. El Back sale en Production y el Front enseguida, el mismo día, con el cupo de Vercel comprobado antes, porque IQBF lo comparte.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Excel de la Mac pide reparación por la forma reinyectada | Tarea manual antes del cierre, y la forma pasa a texto en F2:J6 si repara (AD-349) |
| La plantilla vaciada arrastra datos o fórmulas del adjunto | `tests/test_plantilla_r18.py` busca fórmulas, formatos condicionales, nombres definidos, comentarios y propiedades, y el preflight la revisa como a la del R-17 |
| Conflictos con la 021 y con `feat/so-y-competencias` en el Front | El Front espera su fusión (AD-354), y el Back solo comparte `test_lectura_gherkin_es.py` |
| La vigencia marca desactualizada una declaración que no cambió | La foto guarda el valor redondeado igual que `cifras_del_curso()`, y `analisis_vigencia.feature` prueba cada condición por separado |
| Un 500 por un CHECK sin mapa | El mapa de AD-353 y una prueba por restricción en `analisis_base.feature` |
| Una coordinación de carrera escribe un curso ajeno o el de su carrera | `puede_analizar_curso()` exige la fila de asignatura del curso y el periodo (J-191), con escenarios de 403 para la carrera de las cargas y para otra carrera |
| V1_19 aplicada en Neon desde la Mac | La tarea fija el Windows, el respaldo previo y Q26 en 0 filas, y ninguna tarea de la Mac escribe en una base |
| La ruta 29 y P12 difieren en los textos de error | AD-355 y la enmienda de `p12_entrada_y_estados.feature` antes del código |
| El texto de una coordinación que ve el curso sin poder escribirlo | El líder lo fija el 2026-12-10 y J-191 lo acorta el 2026-12-15 a «Solo la coordinación del curso escribe este análisis.», el escenario de `p12_ayuda_y_analisis.feature` lo espera y T316 lo registra en `textos.md` antes de P12 |

## Contrato de la API que copia el Front

La sección 22 de `docs/03-api/contrato.md` del Front copia el texto que sigue. La sección 19 recibe una nota fechada que la retira y apunta a la 22.

## 22. R-18 oficial y análisis del curso (spec 022)

### 22.1 Resumen

| Ruta | Método y camino | Quién | Respuesta correcta |
| --- | --- | --- | --- |
| 29 | `GET /api/r18?periodo=AAAA-C&asignatura=NNNNNN` | COORDINADOR con el curso en su alcance | 200 con el estado del curso y del análisis |
| 30 | `PUT /api/r18/borrador?periodo=…&asignatura=…` | COORDINADOR que puede escribir el curso | 200 con `{version, actualizado_en}` |
| 31 | `POST /api/r18/declaracion?periodo=…&asignatura=…` | COORDINADOR que puede escribir el curso | 201 con `{declarada_en, indicadores}` |
| 22 | `GET /api/resumen-curso/r18.xlsx` | Como en la sección 19 | El R-18 oficial |

Las cuatro rutas responden 401 «La sesión venció. Ingrese otra vez.» sin sesión, y 422 «El periodo no tiene la forma AAAA-C.» o «La asignatura no tiene la forma de un código de 4 o 6 cifras.» con una consulta mal formada (`app/configuracion.py:27-30`). Toda respuesta de error trae solo `detail` (`app/configuracion.py:187-189`).

### 22.2 `GET /api/r18`

Errores en orden. 401, 403 con `SOLO_COORDINACION` al profesor sin llamar a `secciones_visibles`, 422 de la consulta y 409 «Ninguna sección del curso está a su cargo en el periodo.» para un curso ajeno o vacío (J-106).

```json
{
  "periodo": "2026-2",
  "asignatura": "999001",
  "listo": true,
  "faltan": 0,
  "total": 3,
  "una_seccion": false,
  "bloqueo": null,
  "secciones": [
    {"numero": "901", "listo": true, "motivo": null}
  ],
  "indicadores": [
    {
      "pi": "1.1", "tipo": "BUENA_PRACTICA", "calificados": 40, "logrados": 30,
      "logro_pct": 75.0, "meta_pct": 70.0, "semaforo": "VERDE",
      "secciones": [
        {"numero": "901", "logro_pct": 75.0, "tipo": "BUENA_PRACTICA", "causa": "…", "accion": "…",
         "categorias_causa": ["METODOLOGIA"], "categorias_accion": []}
      ],
      "conteos": {"OPORTUNIDAD_MEJORA": {"causa": {}, "accion": {}}, "BUENA_PRACTICA": {"causa": {}, "accion": {}}}
    }
  ],
  "categorias": [{"codigo": "CONTENIDO", "nombre": "Contenido", "ayuda": "…"}],
  "borrador": {"version": 3, "actualizado_en": "2026-12-10T19:32:00Z",
               "indicadores": [{"pi": "1.1", "tipo": "BUENA_PRACTICA", "causa": "…", "accion": null,
                                "categorias_causa": ["CONTENIDO"], "categorias_accion": []}]},
  "declaracion": {"declarada_en": "2026-12-10T20:05:00Z",
                  "indicadores": [{"pi": "1.1", "tipo": "BUENA_PRACTICA", "causa": "…", "accion": "…",
                                "categorias_causa": ["CONTENIDO"], "categorias_accion": ["METODOLOGIA"]}]},
  "desactualizada": false,
  "puede_editar": true,
  "tope_por_campo": 800
}
```

| Clave | Regla |
| --- | --- |
| `listo`, `faltan`, `total` | El curso está listo cuando todas sus secciones tienen el R-17 completo de `r17.disponibilidad()` (`abet_carga/r17.py:277-297`) y `bloqueo` es nulo |
| `bloqueo` | Nulo, CURSO_DE_VARIAS_CARRERAS, REGLAS_DISTINTAS o MAS_DE_44_SECCIONES (AD-351) |
| `secciones[].motivo` | Nulo, SIN_CARGA_PUBLICADA, SUPERA_PLANTILLA o DECLARACION_PENDIENTE. Una sección sin profesor cuenta como SIN_CARGA_PUBLICADA (D-110) |
| `indicadores` | Solo los PI con calificados en el curso, con el tipo de AD-344. Sin plan de acción (AD-352) |
| `indicadores[].secciones` | Lo declarado en la declaración vigente del R-17 de cada sección, con sus categorías, para la ayuda (J-173) |
| `categorias` | El catálogo de la ruta 14. El Front lo tolera ausente |
| `borrador` | Nulo sin borrador. Cada elemento trae el `tipo` del PI de AD-344, como la ruta 14 (`app/rutas/mejora.py:350`), y el borrador del 409 de las rutas 30 y 31 también (enmienda del 2026-12-11). Desde la enmienda del 2026-12-11 (K4) cada elemento trae también `categorias_causa` y `categorias_accion`, listas vacías si no hay |
| `declaracion` | Nula sin declaración. Cada elemento trae `categorias_causa` y `categorias_accion` (enmienda del 2026-12-11), las del curso. Nunca trae nombre ni correo |
| `desactualizada` | Resultado de la función de vigencia de AD-341, falso sin declaración |
| `puede_editar` | Verdadero solo con `puede_analizar_curso()` (AD-343), con `listo` verdadero y sin bloqueo |

### 22.3 `PUT /api/r18/borrador`

Cuerpo `{"version": 3, "indicadores": [{"pi": "1.1", "tipo": "BUENA_PRACTICA", "causa": "…", "accion": "…", "categorias_causa": ["CONTENIDO"], "categorias_accion": ["METODOLOGIA"]}]}`, con `version` 0 para el primer guardado. Las dos listas son opcionales (enmienda del 2026-12-11, K2): un PI que viaja sin ellas las guarda vacías, y cada una se valida con `mejora._es_lista_de_textos()` (la forma) y `mejora._revisar_categorias()` (el catálogo y los repetidos, en el 422 del cuerpo, antes de los 409), y se guarda con `mejora._en_orden()`.

Nota del 2026-12-11 (FR-148). El primer guardado lleva `version` 0 y no nula, porque `_version()` (`app/rutas/mejora.py:247-251`) rechaza todo lo que no sea un entero con el 422 «La petición no tiene la forma esperada.». Cada indicador del cuerpo lleva `tipo`, y debe coincidir con el que fija la meta del curso (AD-344), o la ruta responde 422 «El tipo de registro de cada indicador lo fija su semáforo.» (`mejora.py:71`). El campo es opcional en el esquema, pero un valor distinto del que fija la meta se rechaza.

Errores en orden.

1. 401.
2. 403 con `SOLO_COORDINACION` si la cuenta no es COORDINADOR.
3. 422 de la consulta.
4. 403 «El curso no está a su cargo.». Enmienda del 2026-12-11 (D1). Las rutas 30 y 31 repiten este 403 dentro de la transacción que escribe, después de `ESCRITURA` y antes de leer el estado del curso, porque la cuenta puede perder el curso mientras la petición lee el cuerpo y todavía verlo por el plan de estudios de otra carrera.
5. 422 del cuerpo, «El cuerpo trae claves que esta ruta no admite.» (`mejora.py:61`), también ante `carga_id` (las claves `categorias_causa` y `categorias_accion` las admite desde la enmienda del 2026-12-11), «Cada indicador va una sola vez en el cuerpo.» (`:62`) y «La petición no tiene la forma esperada.».
6. 409 «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.».
7. 409 «Las secciones del curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas.».
8. 409 «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.».
9. 422 del contenido, «El indicador 3.1 no pertenece a este curso.» (enmienda del 2026-12-11, D7, porque el plan que se revisa es el de la carrera de las cargas y un PI que solo mide otra carrera recibe este texto), «El indicador 2.1 no lleva registro porque su semáforo no tiene dato.», «El tipo de registro de cada indicador lo fija su semáforo.» (`:71`) y los textos de tope, de caracteres de control y de códigos (`:72-75`).
10. 409 de versión, «Otra pestaña guardó un texto más reciente.» (`:64`), con el borrador vigente.

La línea de registro de un rechazo es `evento=borrador_r18_rechazado`, como `mejora.py:520`.

### 22.4 `POST /api/r18/declaracion`

Cuerpo `{"version": 3}`. Los errores siguen el orden de 22.3 con tres cambios. El primero es que en la ruta 31 el 409 de versión va entre los dos 422 de «Complete la causa y la acción de cada indicador.», como en la ruta 16 (`app/rutas/mejora.py:565-572`): un borrador que no existe da 422, una versión vieja da 409 y un borrador con campos en blanco da 422 (enmienda del 2026-12-11; el orden de 22.3, con el 422 del contenido antes del 409, vale para la ruta 30). El segundo es que el 422 de contenido suma «Complete la causa y la acción de cada indicador.» (`mejora.py:68`), y el tercero es que el 409 de versión es «El borrador cambió después de este guardado…» (`:65`). La foto se toma con el borrador bloqueado (AD-342) y la respuesta es 201 con `{declarada_en, indicadores}`. La línea de registro de un rechazo es `evento=declaracion_r18_rechazada`, como `mejora.py:595`.

Enmienda del 2026-12-11 (corrección del PR 129, D3). El 422 del contenido de la ruta 31 suma el de un análisis que no cabe en el renglón del R-18. Después de «Complete la causa y la acción de cada indicador.» y de normalizar los textos, la ruta compone el recuadro de cada PI con calificados con `r17.componer_recuadros()`, como lo escribe el libro, y lo mide con `cabe_en_el_renglon()` de `abet_carga/r18.py`, la misma medida con la que el libro da el alto de la fila (27 líneas a 15 puntos, con el rótulo incluido, caben en 405 puntos, y 28 no). Si no cabe responde 422 «El análisis del PI {pi} no cabe en su renglón del R-18, porque cada salto de línea ocupa un renglón. Acorte su causa o su acción.», con `{pi}` el primer PI que no cabe en el orden del plan, y no guarda ninguna fila. La ruta 30 no cambia, como la ruta 15. El contrato del Front (sección 22.4) lo lleva su propio PR.

Enmienda del 2026-12-11 (K3). La ruta 31 copia las listas del borrador a la declaración y, después de los dos 422 «Complete la causa y la acción de cada indicador.» y antes de los 422 de texto y de cabida, llama a `mejora._revisar_clasificacion()` con `ajustes_de(request).exigir_clasificacion`. Con la exigencia en 1, un PI declarado sin al menos una categoría en cada lista responde 422 «Clasifique la causa y la acción de cada indicador con al menos una categoría.» (`SIN_CLASIFICAR`), y con 0 se admiten las dos listas llenas o las dos vacías y la mitad llena responde el mismo 422. El 201 trae las listas de cada indicador. Los CHECK `ck_r18_declaracion_pi_categorias` y `ck_r18_declaracion_pi_clasificacion` salen como `SIN_CLASIFICAR` y `ck_r18_borrador_pi_categorias` como `CATEGORIA_AJENA`, nunca como 500.

### 22.5 Cambios de `GET /api/resumen-curso/r18.xlsx`

Errores en orden. 401, 403, 422 del periodo, 422 de la asignatura, 409 «Ninguna sección del curso está a su cargo en el periodo.», 409 de varias carreras, 409 de reglas distintas, 409 de R-17 pendientes, 409 «Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.» y 409 «El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.». Un curso de más de 44 secciones responde 422 «El curso tiene 45 secciones y el R-18 admite hasta 44.», y uno de más de seis PI 422 «El curso mide 7 PI y el R-18 admite hasta 6.».

El 200 trae `R018_{codigo}_{periodo}.xlsx` o `R018_{codigo}_{periodo}_PROVISIONAL.xlsx`, con `Cache-Control: no-store` y `X-Content-Type-Options: nosniff`. La línea `evento=descarga_r18` incluye siempre `analisis=curso` (enmienda del 2026-12-14, J-172) y conserva las claves de BR-R18-01.

### 22.6 Lo que esta sección no cubre

La entrada a P12 desde P7, un registro `declaracion_r18` aparte (C-287) y la clasificación del análisis del curso quedan para después (cambio de diseño 13). C-295 queda refutada.
