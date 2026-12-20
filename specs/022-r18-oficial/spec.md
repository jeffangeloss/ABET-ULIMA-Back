# Feature Specification: R-18 oficial por curso, con el análisis de la coordinación

**Feature Branch**: `docs/022-r18-oficial` del Back (spec), nacida de `develop` en 52eb9b5, con su par `docs/022-r18-oficial` del Front desde d591e32 y la implementación en `feat/022-r18-oficial` de los dos repositorios después de la aprobación
**Created**: 2026-12-10
**Status**: Aprobada el 2026-12-10 con la fusión del [PR #123](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/123) hacia `develop`.
**Input**: Jefferson, el 2026-12-10. «a claudia le gusta el trabajo hecho para el R17, ahora tenemos que hacerlo para el R18 que es el análisis respectivo luego de que se han completado todos los R17 de un curso. Si en caso es uno solo, pues prácticamente queda en ese curso como completado» (el pedido cierra con un emoji de sonrisa que no se copia). Adjunta el R-18 oficial de Industrial «REPORTE DE MEDICIÓN DE LOS INDICADORES DE DESEMPEÑO (PI) DE LA ASIGNATURA ÉTICA Y GESTIÓN HUMANA (R18).xlsx», que vive fuera de git. Ante las preguntas responde «Coordinación del curso» para quién escribe el análisis y firma como «Coordinador» en un curso de varias secciones, y «Reemplazarlo (Recomendado)» para el R-18 propuesto de las specs 016 y 017

## Épica

> **EP-22. R-18 oficial por curso, con el análisis de la coordinación (propuesta).** La coordinación del curso obtiene el R-18 oficial, con la plantilla que mandó la Coordinación (hojas `I_y_II` y `III_y_IV`), recién cuando todos los R-17 del curso en el periodo están completos. En todos los cursos, incluida una sola sección, la coordinación del curso escribe en la pantalla nueva P12 «R-18 del curso» la causa (cuadro A) y la acción (cuadro B) de cada indicador de desempeño (performance indicator, PI), con la ayuda de lo que declaró cada sección y de sus categorías, que clasifica con las mismas cuatro categorías y reglas que el profesor (enmienda del 2026-12-11), guarda un borrador, declara el análisis del curso y descarga el libro. El libro suma después de las dos hojas oficiales la hoja «Resumen por categorías» y la hoja «Constancia». El R-18 propuesto de las specs 016 y 017 se retira, y el R-17 no cambia.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con cuentas del dominio reservado `example.invalid`, códigos de estudiante de 99000000 a 99999999, el periodo 2026-2, la carrera AMB, el curso 999001 (varias secciones, 901 a 903) y el curso 999002 (una sección, 901). El adjunto de Industrial trae nombres de personas reales en la cabecera y en las propiedades del libro, y ninguno entra a git, a un registro ni a una salida. Las rutas de archivo del Back son relativas a `wt/back-022` y las del Front a `wt/front-022`, y cada afirmación sobre el código existente lleva su archivo y su línea, comprobados el 2026-12-10. Toda escritura en Neon corre desde el Windows de Jefferson (`ssh windows-worker`).

Prefijos e identificadores. La épica continúa la numeración (EP-22). La numeración salta a propósito para dejar libres los números de la spec 021 y de so-y-competencias, que el 2026-12-10 ya están en `origin/develop` (PR #119 y #120), cuyos máximos son US-247, C-253, AD-326, FR-130, SC-094, T282, J-163, D-101 y BR-MEJORA-27, y de las copias que sigan abiertas. Las historias son US-260 a US-287 y las candidatas C-260 a C-296. Las decisiones de la carrera son D-110 a D-115, las de Jefferson J-170 a J-176 y las de arquitectura siguen desde AD-340 en `plan.md`. Los requisitos siguen desde FR-140, los criterios desde SC-100 y las tareas desde T300. Las reglas nuevas de las specs vivas serán BR-R18-16 a BR-R18-36 en `specs/features/r18/r18.spec.md` y BR-ACCESO-27 y BR-ACCESO-28 en `specs/features/acceso/acceso.spec.md`. Las rutas nuevas son la 29, la 30 y la 31, porque la tabla del contrato del Front llega a la 28 (`docs/03-api/contrato.md:64` del Front), y su sección del contrato es la 22, porque la más alta es la 21 (`docs/03-api/contrato.md:1587` del Front). La pantalla nueva es P12, la migración es V1_19, porque la más alta es `db/migration/V1_18__enlace_de_activacion.sql`, y la consulta de control es Q26, porque Q25 es la última (`db/plataforma/neon/controles_neon.sql:208`).

Siglas y términos. Las de las specs 001 a 021 valen aquí. El R-17 es el reporte de medición de los PI de una sección y el R-18 el de un curso. «R-18 oficial» es el libro de Excel con la plantilla de la Coordinación y las hojas «I_y_II», «III_y_IV», «Resumen por categorías» y «Constancia». «Análisis del curso» es la causa y la acción de cada PI que escribe la coordinación del curso, con las cuatro categorías del R-17 y sus reglas (enmienda del 2026-12-11 de J-173, que antes lo definía sin categorías). «Coordinación del curso» es la cuenta COORDINADOR activa que puede escribir ese análisis según BR-ACCESO-27. «Curso de una sección» es el curso que tiene una sola sección en el periodo. «R-17 completo» es el «listo» de `r17.disponibilidad()` (`abet_carga/r17.py:277-297`, BR-R17-12), que P7 y P12 escriben en pantalla como «R-17 listo». La foto es el conjunto de filas de `abet.r18_declaracion_seccion` y de cifras de `abet.r18_declaracion_pi` que guarda cada declaración del análisis del curso. CHECK es una restricción de comprobación de PostgreSQL y FK una clave foránea.

Los escenarios viven en `specs/022-r18-oficial/aceptacion/`, en español (`# language: es`), en doce archivos. `r18_curso_listo.feature` contiene US-260 y US-261, `analisis_base.feature` US-262 y US-268, `analisis_borrador_y_declaracion.feature` US-263, US-264 y US-265, `analisis_vigencia.feature` US-266, `r18_descarga_oficial.feature` US-267, `r18_plantilla.feature` US-269 y US-273, `r18_hojas_oficiales.feature` US-270, US-271 y US-272, `r18_marcas_y_constancia.feature` US-274, US-276, US-277 y US-278, `r18_resumen_por_categorias.feature` US-275, `p12_entrada_y_estados.feature` US-279, US-280, US-281 y US-286, `p12_ayuda_y_analisis.feature` US-282 a US-285 y `humo_r18_oficial.feature` US-287. Suman 228 escenarios con 344 casos, 169 en pytest-bdd (tres de ellos con `@manual_local`, porque leen el adjunto o piden abrir el libro en Microsoft Excel), 53 delegados a Vitest y 6 a Playwright. 215 llevan `@corte1` y 13 llevan `@corte2` (US-268 y US-273). La revisión por refutación está en `revision-historias.md`. Nota del 2026-12-11. La revisión de T304 deja 231 escenarios con 347 casos, 172 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (corrección del PR 129, rutas 29 a 31). Siete escenarios nuevos, uno de D1 con dos casos, dos de D3 con cinco casos, y uno cada uno de D6, D7, D8 y D9, dejan 238 escenarios con 358 casos, 179 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (corrección del PR 129, libro). Cinco escenarios nuevos, uno de D2, dos de D4 con cinco casos, uno de D5 y uno de D10, dejan 243 escenarios con 366 casos, 184 en pytest-bdd, 53 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. Nota del 2026-12-11 (enmienda de J-173, categorías del análisis del curso). Seis escenarios nuevos en `analisis_base.feature`, quince en `analisis_borrador_y_declaracion.feature` (los que le faltan a las rutas 29, 30 y 31, ocho de ellos con título propio porque la 017 ya usa el mismo enunciado), tres en `r18_resumen_por_categorias.feature` (uno reemplaza al que decía que la hoja no trae el análisis del curso) y tres delegados a Vitest en `p12_ayuda_y_analisis.feature` dejan 270 escenarios con 412 casos, 208 en pytest-bdd, 56 delegados a Vitest y 6 a Playwright. 255 llevan `@corte1` y 15 llevan `@corte2` (US-268 y US-273). Nota del 2026-12-15 (enmienda J-191, solo la coordinación del curso escribe el análisis). Contados con un guion sobre los 13 archivos, incluido `r17_recuadro_sig.feature` (US-301), quedan 267 escenarios con 403 casos, 206 en pytest-bdd, 55 delegados a Vitest y 6 a Playwright, y esas son las cifras vigentes. 249 llevan `@corte1` y 18 llevan `@corte2`, y `test_lectura_gherkin_es.py` exige esas cifras.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `db/migration/V1_19__…sql` (nuevo, nombre en `plan.md`) | Las cinco tablas del análisis del curso, `abet.r18_borrador`, `abet.r18_borrador_pi`, `abet.r18_declaracion`, `abet.r18_declaracion_pi` y `abet.r18_declaracion_seccion`, con sus CHECK y FK, y el `COMMENT ON COLUMN` de `acceso.usuario_autorizado.nombre` | V1_01 a V1_18, `abet.mejora_*` y la vista `abet.v_r17_por_pi` |
| `db/migration/V1_19_1__categorias_del_analisis_del_curso.sql` (nuevo, enmienda del 2026-12-11) | Las columnas `categorias_causa` y `categorias_accion` de `abet.r18_borrador_pi` y `abet.r18_declaracion_pi` con sus tres restricciones y sus comentarios | V1_19 (no se edita), las filas anteriores y las tablas de V1_15 y V1_17 |
| `scripts/api_local.sh`, `scripts/demo_corte1.sh` y `db/pruebas/correr_pruebas.sh` | El `sort` de las migraciones suma `-k3,3n`, para que V1_19_1 vaya después de V1_19 | El resto de cada guion |
| `db/plataforma/neon/crear_rol_app.sql` | Los permisos de `abet_app` sobre las cinco tablas nuevas y sus cadenas de comprobación exactas (`:204-240`), y desde la enmienda del 2026-12-11 el INSERT y el UPDATE por columna de las dos listas del borrador, si V1_19_1 está aplicada | La ausencia de DELETE y TRUNCATE y los permisos de V1_15 y V1_17 |
| `db/pruebas/pruebas.sql` y `db/plataforma/neon/controles_neon.sql` | La consulta Q26 | Q01 a Q25 |
| `app/permisos.py` | Una función nueva que dice si una cuenta escribe el análisis del curso (BR-ACCESO-27), que ocupa el lugar que el docstring de `:216-219` reserva para el R-18 | `secciones_visibles()` (`:134`), `puede_ver_avance()` (`:172-175`), `puede_reemplazar()` (`:199-205`) y los demás guardianes |
| Rutas 29 a 31 (módulo nuevo, nombre en `plan.md`) y `app/main.py` | `GET /api/r18`, `PUT /api/r18/borrador` y `POST /api/r18/declaracion`, con la clave del curso en la consulta | Las rutas 13 a 16 del análisis por indicador de una carga |
| `app/rutas/mejora.py` | Lo que el plan decida compartir con las rutas 30 y 31 (`normalizar()` de `:183-199`, el mapeo de `_violacion()` de `:436-449`), sin cambiar su conducta | Las rutas 14 a 16, sus claves, sus errores y sus textos |
| `app/rutas/resumen_curso.py` | La ruta 22 entrega el R-18 oficial, con los 409 nuevos que reemplazan a `SIN_R18_LISTO` (`:84`) y al texto de `:85`, el nombre sin `_PROPUESTA` (`:215`) y el campo `analisis` en `_registrar_r18()` (`:222-226`) | Su dirección (`:186`), su guardián (`:194-195`), su transacción de solo lectura (`:75`) y las rutas 19 a 21 |
| `abet_carga/r18.py` | Se reescribe sobre la plantilla oficial. Se retiran `HOJAS` (`:60`), las constantes del plan de acción del propuesto (`:80` en adelante) y las hojas del propuesto | Reutiliza `cifras_del_curso()` (`abet_carga/resultados.py:227`), `resumen_sobre()` (`:254`), `celdas.escribir()` (`abet_carga/celdas.py:27`) y la regla de conteo de BR-R18-12 y BR-R18-14 |
| `abet_carga/r17.py` | Nada en su conducta. El R-18 reutiliza `profesores_de_d10()` (`:354`), `componer_recuadros()` (`:591`), `lineas_del_recuadro()` (`:615`), `_logotipo()` (`:560`) y `disponibilidad()` (`:277`) | El R-17 sale igual celda por celda, con `TOPE_DE_PI` (`:125`) y su plantilla |
| `plantillas/R018_oficial.xlsx`, el fragmento XML de la forma y `plantillas/README.md` | La plantilla vaciada del adjunto, el fragmento versionado de la forma «Código: SIG-01-3-FI-R-18» y su apartado de origen, prueba y actualización | `plantillas/R017_ambiental_general.xlsx` y `plantillas/R017_logotipo.png` |
| `scripts/preflight.sh`, `scripts/probar_preflight.sh` y `.gitignore` | Una segunda ruta exacta de plantilla en la regla 1 (`scripts/preflight.sh:71` y `:252`), la regla 2 sobre ella y la excepción de `.gitignore` (`:21`) | Las demás reglas del preflight y el `*.xlsx` ignorado de `.gitignore:7` |
| P8 del Front (`src/pantallas/ResumenCurso.tsx` y `src/componentes/BotonDelR18.tsx`) | El botón «Descargar el R-18 del curso (propuesta)» (`BotonDelR18.tsx:10`) y su aviso (`:12`) pasan a «Ver el R-18 del curso», que lleva a P12 | La condición de un curso y un periodo a la vista (`ResumenCurso.tsx:82` y `:100`) |
| P12 del Front (pantalla nueva) y `src/componentes/analisis/` | La pantalla «R-18 del curso» en `#/r18?asignatura=N` y las piezas comunes extraídas de P4 (Campo, Insignia y el guardado con versión) | P4 y su conducta, salvo la extracción de piezas |
| `src/servicios/api.ts` del Front | Las llamadas a las rutas 29 a 31 y el nombre por defecto `R018_{codigo}_{periodo}.xlsx` en lugar del de `:576` | El patrón `NOMBRE_DEL_XLSX` (`:448`) |
| `design-system/abet-ulima/MASTER.md` y `docs/03-api/contrato.md` del Front | La regla de la palabra «propuesta» (`MASTER.md:96`, `:98` y `:205`) cambia, nacen las piezas de P12 y la sección 22 del contrato con las filas 29 a 31 | Las demás piezas y secciones |
| `e2e/humo.spec.ts` y `e2e/humo_r18.spec.ts` del Front | El humo `HUMO_022` nuevo y los humos del propuesto reapuntados al R-18 oficial | Los demás humos |
| `specs/016-r18-y-doble-rol/`, `specs/017-clasificacion-y-sintesis/`, `specs/020-textos-sin-ia/`, `specs/features/r18/r18.spec.md`, `specs/features/acceso/acceso.spec.md` y `tests/aceptacion/pasos/test_lectura_gherkin_es.py` | Enmiendas fechadas y conteos nuevos, como tareas antes del código (FR-185) | Su historia, que no se borra |
| R-17, ruta 7 y rutas 1 a 21, 23 a 28 | Nada | Sus claves y sus errores |

**Cambio del 2026-12-11 (J-185).** La enmienda del recuadro «Código / Fecha / Versión» cambia tres filas de esta tabla. `abet_carga/r17.py` guarda el libro en memoria y reinyecta la forma «Código: SIG-01-3-FI-R-17» antes de escribirlo, con `abet_carga/forma_r18.py`, que pasa a recibir el fragmento y la hoja. El R-17 de la ruta 7 y el del .zip de la ruta 19 suman así el recuadro, sin cambiar sus claves, sus errores ni sus celdas. `plantillas/R018_forma.xml` pasa a «Fecha: 11/12/2026» y «Versión: N° 3», y nace `plantillas/R017_forma.xml` con los mismos renglones y el código del R-17 (US-301).

**Cambio del 2026-12-15 (J-192).** La regla de un solo coordinador por curso suma tres objetos a esta tabla. `db/migration/V1_21__un_coordinador_por_curso.sql` crea el índice único parcial `uq_coordinacion_alcance_curso` y no toca V1_14 ni los datos. `db/herramientas/registrar_coordinacion.py` rechaza un curso que ya tiene la coordinación de otra cuenta, también cuando otra escritura gana la carrera. Tres semillas de `db/datos/` ponen destino a su `ON CONFLICT` en la fila del curso. `db/pruebas/pruebas.sql` suma A13 y cambia el curso de la cuenta de Q20 que repetía 450002 en 2026-2. Los escenarios viven en `specs/008-ciclo-quimica-industrial/aceptacion/alcance_coordinacion.feature`, junto a la tabla y al guion, así que las cifras de esta spec no cambian. `app/permisos.py`, las rutas y el Front no cambian, y `controles_neon.sql` tampoco, porque el índice ya impide el caso que una consulta de control listaría.

## Clarifications

### Session 2026-12-14 (enmienda J-170 y J-172)

La carrera precisa «el R-17 es un análisis por alumno, se tiene que incluir para el R-18 otro análisis del mismo tipo, pero este será por todo el curso, por eso es el cargo de coordinador del curso.» La coordinación declara el análisis de todo el curso con cualquier número de secciones. Una cuenta que dicta una sección y coordina el curso declara el R-17 y el R-18 por sus respectivos flujos.

### Session 2026-12-10

Las respuestas sobre cursos de una sección y la cabecera se enmiendan el 2026-12-14 (J-170, J-172 y J-174).

- Q: ¿Quién escribe el análisis (cuadros A y B) y firma como «Coordinador» en un curso? → A (enmendada el 2026-12-14, J-170 y J-172): «Coordinación del curso» (Jefferson), es decir, una cuenta COORDINADOR que tiene el curso en su alcance por fila de carrera o de asignatura en `acceso.coordinacion_alcance`. La coordinación escribe el análisis propio del curso con cualquier número de secciones. La auditoría precisa la fila de carrera, porque `_EN_EL_ALCANCE` alcanza un curso por el plan de estudios sin mirar la carrera de las cargas (`app/permisos.py:66-72`). Escribe la cuenta con fila de asignatura del curso en el periodo o con fila de carrera cuya carrera es la de las cargas del curso, y una coordinación de otra carrera lee el curso y no lo firma. Enmienda del 2026-12-15 (J-191, Jefferson): «no tiene sentido que dos personas declaren por un R-18». Desde entonces escribe solo la cuenta con fila de asignatura del curso en el periodo, y una fila de carrera, también la de la carrera de las cargas, lee el curso y no lo firma.
- Q: ¿Qué pasa con el «R-18 propuesto» de P8 (specs 016 y 017)? → A: «Reemplazarlo (Recomendado)» (Jefferson). Queda un solo botón con el R-18 oficial y, al final del libro, una hoja con el resumen por las categorías de Claudia y la constancia, como en el R-17 (J-171).
- Q: ¿Cuándo está listo el R-18 y qué pasa con un curso de una sección? → A (enmendada el 2026-12-14, J-172): La descarga del R-18 exige todos los R-17 del curso completos (carga PUBLICADA y declaración vigente completa, BR-R17-12) y la declaración vigente del curso. Las rutas 30 y 31 admiten guardar el borrador y declarar el análisis del curso también con una sola sección (FR-145 y FR-149).
- Q: ¿El análisis del curso se clasifica con las cuatro categorías? → A (superada el 2026-12-11, véase la sesión del 2026-12-11 más abajo): No. La coordinación escribe causa y acción por PI sin clasificarlas, y V1_19 no lleva `categorias_causa` ni `categorias_accion`. La ayuda para sintetizar sí muestra las categorías y los conteos de lo que declaró cada sección, porque el pedido del 2026-12-08 pide «la capacidad de sintetizar (con ayuda por la clasificación)». Clasificar el análisis del curso queda para después (J-173).
- Q: ¿Cuándo queda desactualizado el análisis del curso? → A: Cuando cambia cualquiera de cuatro cosas respecto de su foto, que son la carga vigente de una sección, la declaración vigente del R-17 de una sección, el conjunto de PI con calificados del curso, o el logro y la meta del curso de un PI. La meta cambia sin tocar ninguna carga cuando la carrera aprueba o corrige reglas, porque sale de `parametro_valor` en estado DEFINIDO (`db/migration/R__vista_r17_por_pi.sql:25`). La ruta 31 toma la foto con `SELECT … FOR UPDATE` sobre `abet.r18_borrador`, como `_BORRADOR_PARA_DECLARAR` de la ruta 16 (`app/rutas/mejora.py:145`).
- Q: ¿Dónde va la clave del curso en las rutas que escriben? → A: En la consulta, con `periodo` y `asignatura` obligatorios en las rutas 29, 30 y 31 y sin periodo por omisión en una escritura. Así el guardián de permisos responde 403 antes de leer el cuerpo (AD-23, docstring de `app/rutas/mejora.py:11-13`).
- Q: ¿Qué tipo lleva cada PI del análisis del curso? → A: BUENA_PRACTICA si `resultados.en_meta()` (`abet_carga/resultados.py:57`) es verdadero sobre el logro y la meta del curso, con la foto del semáforo en VERDE, y OPORTUNIDAD_MEJORA si es falso, con la foto en ROJO. No usa el corte rojo, que `cifras_del_curso()` no trae. Si la meta o el logro del curso quedan nulos porque las secciones usan reglas distintas (`abet_carga/resultados.py:152` y `:164`), el curso no admite análisis ni R-18 y la ruta 29 lo dice con `bloqueo` REGLAS_DISTINTAS (D-115). Un PI sin calificados en el curso no lleva fila.
- Q: ¿Qué cifras lleva la sección II del libro? → A: Las del sistema. F son los calificados que no llegan al nivel esperado, G los que llegan, H los calificados e I el logro sobre calificados de la sección, y la fila del porcentaje del PI es el logro sobre calificados del curso. Con nivel esperado 3, F y G son exactamente los niveles «1 y 2» y «3 y 4» de los rótulos de la plantilla, y con otro nivel la Constancia lo anota. Así el R-18 coincide con la E24 del R-17 de cada carga.
- Q: ¿Cómo caben seis PI en los cuadros A y B? → A: Con un renglón combinado de B a J por PI en cada cuadro, con el rótulo «PI 5.1 · Oportunidad de mejora» y el texto debajo. El tope por campo es 800, el de `app/rutas/mejora.py:79`, y seis PI con 800 caracteres por campo no pasan de 409 puntos por fila (`abet_carga/r17.py:147`).
- Q: ¿Qué dicen «Coordinador:» y «Fecha:»? → A (enmendada el 2026-12-14, J-174): Con cualquier número de secciones, D13 lleva el nombre de la cuenta que declara el análisis del curso o queda vacía para firmar a mano si la cuenta carece de nombre. D14 lleva el día de esa declaración en hora de Lima con el formato `dd/mm/yyyy` (AD-350, D-113). La pantalla no muestra nombres, solo «Declarado el …», y BR-ACCESO-15 se enmienda solo para D13 del R-18 (J-174).
- Q: ¿Qué pasa con la forma «Código: SIG-01-3-FI-R-18» que openpyxl pierde? → A: Se reinyecta desde un fragmento XML versionado junto a la plantilla, con una prueba que relee el zip y encuentra un `xdr:sp`, y una tarea manual que abre el libro en Microsoft Excel de la Mac. Si Excel ofrece reparar el libro, la forma pasa a texto en las celdas F2:J6 con borde. La errata «Fecha: 10/062025» se copia literal (D-114). La enmienda J-185 del 2026-12-11 deja sin efecto esa copia, porque la forma pasa a «Fecha: 11/12/2026» y «Versión: N° 3».
- Q: ¿Qué pasa con un curso de más de 44 secciones o de más de seis PI? → A: La ruta 22 responde 422 y no entrega un libro truncado. Ampliar los bloques de 44 secciones queda para después (J-175). Una carga de siete PI ya deja su R-17 pendiente por SUPERA_PLANTILLA (`abet_carga/r17.py:293`), así que el 422 de más de seis PI solo se alcanza con la unión de cargas de seis PI o menos.
- Q: ¿Cuándo se construye el Front? → A: Después de que la spec 021 y so-y-competencias lleguen a `develop`, porque la 021 reescribe `AnalisisPorIndicador.tsx` y `mejora.ts` con pestañas por PI y so-y-competencias cambia `ResumenCurso.tsx`, `MASTER.md` y `contrato.md`. El Front de la 022 extrae Campo, Insignia y el guardado con versión a `src/componentes/analisis/`, adopta las pestañas por PI si ya están en `develop` y guarda lo pendiente antes de un cambio de periodo en la cabecera (J-176).
- Q: ¿Qué encargos de las candidatas pasan a tareas y no a historias? → A: La enmienda de las specs 016, 017 y 020 con los conteos de `test_lectura_gherkin_es.py` (C-292), la guarda de frases retiradas del propuesto (C-294) y la aplicación de V1_19 en Neon desde el Windows (C-288). La entrada a P12 desde P7, el registro `declaracion_r18` (C-287) y la clasificación del análisis del curso quedan para después, y C-295 queda refutada. Cambio del 2026-12-18 (spec 025, US-382 y FR-347). La entrada a P12 desde P7 queda hecha con el botón fijo «Ver el R-18 del curso» en la cabecera de cada tarjeta de curso, en todos los estados del curso.
- Q: ¿Qué queda de la plantilla de la carrera, abierta como D-72 desde la spec 016? → A: El adjunto de Industrial es la plantilla que mandó la Coordinación y el R-18 oficial la sigue. La hoja «Información por asignatura» se retira (D-111), el «Plan de acción» se copia literal con la lista de talleres (D-112, que enmienda D-79 de la spec 017) y la carrera confirma que la identificación del formato vale para Ambiental (D-114).

### Session 2026-12-11 (enmienda de J-173)

- Q: ¿La coordinación del curso clasifica el análisis con las cuatro categorías? → A: Sí (Jefferson, 2026-12-11, que pide el análisis del curso con la misma especificación del profesor): «la petición era que se genere en base a la nueva plantilla que nos pasó la profesora claudia, nos faltaba además poder escribir y ver en base a los comentarios de los profesores del curso, y cómo coordinador del curso, este ya podría simplemente comentar de forma más macro, pero con la misma especificación que lo hizo el profesor.» Queda sin efecto el «No» del 2026-12-10, que se conserva arriba como historia. La coordinación clasifica la causa y la acción de cada PI con las cuatro categorías y las reglas de la spec 017 (orden del catálogo, sin repetir, `EXIGIR_CLASIFICACION`, D-77 y J-117).
- Q: ¿Dónde se guardan las categorías del curso? → A: V1_19_1, una migración nueva que suma `categorias_causa` y `categorias_accion` (`text[] NOT NULL DEFAULT '{}'`) a `abet.r18_borrador_pi` y `abet.r18_declaracion_pi`, con `ck_r18_borrador_pi_categorias`, `ck_r18_declaracion_pi_categorias` y `ck_r18_declaracion_pi_clasificacion` copiadas de V1_17. V1_19 no se edita, porque ya está aplicada en la rama develop de Neon, y el rol de la aplicación recibe INSERT y UPDATE por columna de las dos listas del borrador desde `crear_rol_app.sql`.
- Q: ¿Qué cambia en las rutas 29, 30 y 31 y en el libro? → A (enmendada el 2026-12-14, J-170, J-172 y J-174): La ruta 30 acepta `categorias_causa` y `categorias_accion` por indicador y las valida con la misma función que la ruta 15 (`CATEGORIA_AJENA` y `CATEGORIA_REPETIDA`, antes de los 409). La ruta 31 copia las listas del borrador a la declaración y, con `EXIGIR_CLASIFICACION` en 1, exige al menos una categoría en cada lista de cada PI (en 0, las dos listas llenas o las dos vacías) con el mismo 422 «Clasifique la causa y la acción de cada indicador con al menos una categoría.», después de los dos «Complete…» y antes de los 422 de cabida. La ruta 29 devuelve las listas del borrador y de la declaración, del curso con cualquier número de secciones. También devuelve las categorías de los R-17 como ayuda por sección. Las categorías no entran en la foto ni desactualizan la declaración. En «Resumen por categorías» el análisis del curso va en dos filas «Curso» (causa y acción) al final de cada PI con análisis del curso, también con una sola sección. Los conteos se calculan con los R-17. En «I_y_II», D13 y D14 corresponden a la declaración del curso (AD-350). En «III_y_IV», los cuadros A y B llevan, respectivamente, la causa y la acción que declara la coordinación del curso. El Front (casillas de categoría en P12) y las versiones 0.12.0 y 0.13.0 son de otros cambios.

### Session 2026-12-11 (enmienda J-185)

- Q: ¿Qué fecha lleva el recuadro «Código / Fecha / Versión»? → A: La de la versión del formato, no la del reporte. Los 22 libros de Industrial 2025-2 y los 8 R-17 de PIA 2025-1, hechos a mano, llevan el mismo recuadro aunque su fecha propia va del 2025-07-08 al 2025-12-10 (`notas_spec022/r18_pruebas_industrial.md`, fuera de git), y la fecha propia del R-18 sigue en D14 (D-113). Jefferson fija la versión del sistema nuevo (2026-12-11) con «ok. Ya que ahora todo vive en un sistema nuevo, pásalo todo por favor a una fecha nueva 11/12/2026» y «versión 3 ponle». La forma del R-18 pasa a «Fecha: 11/12/2026» y «Versión: N° 3», y la errata «10/062025» deja de copiarse (J-185 cierra D-114).
- Q: ¿El R-17 lleva el recuadro? → A: Sí. Jefferson pide (2026-12-11) que la cabecera del R-18 «tmb debería actualizarse, si ocurre para el R17 aplicarlo porque tiene que tener sentido por favor» (el pedido cierra con un emoji que no se copia). El R-17 que genera la app nunca trajo recuadro, porque la plantilla de Ambiental no lo tiene, así que US-301 lo agrega con el código «SIG-01-3-FI-R-17» de los R-17 manuales de Industrial, que traen «Fecha: 10/0962025» y «Versión: N° 2», y con la fecha y la versión nuevas. Que se agregue y no solo se actualice es una lectura de la sesión, revisable por Jefferson, y que Ambiental use ese mismo código no está verificado.
- Q: ¿«Todo» alcanza también la fecha D14 del cuerpo del R-18? → A: No. D14 sigue con el día de la declaración que cierra el R-18 (D-113), porque es la fecha del reporte y no la del formato, y ninguna celda del R-17 cambia. Es una lectura de la sesión, revisable por Jefferson.

## User Scenarios & Testing *(mandatory)*

### US-260: La ruta 29 dice si el curso está listo para el R-18 (Priority: P1)

Como coordinación del curso, quiero que el Back diga cuántas secciones del curso tienen el R-17 completo y, de las que faltan, cuál es y por qué, para pedir la declaración pendiente antes de escribir o descargar el R-18 oficial.

**Why this priority**: Es el pedido literal hecho regla («luego de que se han completado todos los R17 de un curso»). Hoy ningún campo dice que un curso está completo y la ruta 22 arma el libro aunque falten R-17, porque solo falla sin ninguna carga publicada (`abet_carga/r18.py:179`). P12, la ruta 22 y la vigencia leen este mismo estado.

**Independent Test**: con 999001 en 2026-2 y las secciones 901 y 902 con el R-17 completo, `coordinacion.curso@example.invalid` pide la ruta 29 y recibe 200 con `listo` falso, `faltan` 1, `total` 3 y la 903 con `motivo` DECLARACION_PENDIENTE. Con las tres completas recibe `listo` verdadero, `bloqueo` nulo, `puede_editar` verdadero y el PI 1.1 con 30 de 40 calificados, `logro_pct` 75.0, `meta_pct` 70.0, tipo BUENA_PRACTICA y semáforo VERDE. Un profesor recibe 403 sin que la API llame a `permisos.secciones_visibles`.

**Base**: ninguna tabla nueva. `permisos.secciones_visibles()` filtradas por asignatura (`app/permisos.py:134`, como `app/rutas/resumen_curso.py:204`), `r17.disponibilidad()` (`abet_carga/r17.py:277-297`), `cifras_del_curso()` (`abet_carga/resultados.py:227`), `en_meta()` (`:57`) y `tipo_de_registro()` (`:101`). BR-R18-16, BR-ACCESO-28, D-110, D-115, J-106 y J-175.

**Pantalla**: ninguna en esta historia. P12 la usa en US-280.

**Acceptance Scenarios** (`r18_curso_listo.feature`, 14 escenarios con 19 casos): un curso con sus tres R-17 completos queda listo; una sección sin R-17 completo deja el curso pendiente y dice el motivo; una sección sin profesor suma al total y cuenta como faltante; ninguna sección completa deja el curso en cero de tres; un plan de siete PI deja todas las secciones sin R-17 completo; la ruta 29 trae por PI el logro del curso, la meta y el tipo que fija la meta; un PI sin calificados en el curso no lleva fila; reglas distintas entre las cargas dejan el curso sin cifras del curso; cargas de más de una carrera dejan el curso bloqueado; un curso con 45 secciones queda bloqueado porque el libro admite 44 por indicador; un curso fuera del alcance y uno sin secciones responden 409 con el mismo detail; el profesor recibe 403 en la ruta 29; un pedido mal formado responde 422 con el mismo texto de la ruta 22; sin sesión la ruta 29 responde 401 y no lee nada.

---

### US-261: La coordinación declara el análisis de un curso de una sección (Priority: P1)

Como coordinación de un curso de una sección, quiero escribir y declarar su análisis, para que el R-18 lleve mi análisis de todo el curso.

**Why this priority**: La carrera exige el análisis del curso también cuando este tiene una sola sección (2026-12-14, J-170 y J-172).

**Independent Test**: con el R-17 de 999002 completo, la ruta 29 responde `listo` y `puede_editar` verdaderos y `declaracion` nula. Las rutas 30 y 31 guardan y declaran el análisis del curso. La ruta 22 exige esta declaración y la usa para los cuadros A y B.

**Base**: las tablas `abet.r18_*` y la foto de la sección (BR-R18-17).

**Pantalla**: P12 (US-281).

**Acceptance Scenarios** (`r18_curso_listo.feature`, `r18_descarga_oficial.feature`): el único R-17 completo habilita el análisis, su ausencia impide editar, la ruta 22 exige el análisis del curso y una cuenta que dicta y coordina declara cada análisis por separado.

### US-262: V1_19 guarda el borrador, la declaración del análisis del curso y la foto de las secciones (Priority: P1)

Como administrador de la base, quiero que V1_19 cree el borrador y la declaración del análisis del curso con las restricciones del análisis por indicador de una carga, y la foto de las secciones que cubre cada declaración, para que ningún texto con códigos o correos, ningún tipo incoherente con el semáforo y ninguna foto ajena al curso entren por la API ni por un guion.

**Why this priority**: Hoy no existe dónde guardar el análisis del curso, porque la escritura de la coordinación de curso quedó reservada para el R-18 (`app/permisos.py:216-219`). Sin la foto no hay vigencia ni Constancia.

**Independent Test**: sobre una base en V1_18, aplicar V1_19 crea las cinco tablas sin tocar las de V1_15 y sin columnas de categorías, y aplicar después V1_19_1 (enmienda del 2026-12-11) suma `categorias_causa` y `categorias_accion` a `abet.r18_borrador_pi` y a `abet.r18_declaracion_pi`, vacías en las filas anteriores, con una lista no canónica rechazada por `ck_r18_borrador_pi_categorias` o `ck_r18_declaracion_pi_categorias` y una declaración con una sola lista llena rechazada por `ck_r18_declaracion_pi_clasificacion`. Un registro de borrador con un número de 8 dígitos viola `ck_r18_borrador_pi_sin_codigos`, una declaración BUENA_PRACTICA con semáforo ROJO viola `ck_r18_declaracion_pi_coherencia`, un PI 3.1 fuera del plan de 999001 viola `fk_r18_borrador_pi_plan`, y una fila de foto con la carga de otra sección viola su FK compuesta. La declaración de 999001 con sus tres secciones guarda tres filas de foto con la carga y la declaración del R-17 de cada una.

**Base**: nuevas en V1_19, `abet.r18_borrador`, `abet.r18_borrador_pi`, `abet.r18_declaracion`, `abet.r18_declaracion_pi` y `abet.r18_declaracion_seccion`, con la clave del curso (`periodo_id`, `asignatura_id`), las restricciones de V1_15 (`ck_mejora_declaracion_pi_coherencia` en `db/migration/V1_15__mejora_borrador_y_declaracion.sql:79`), la FK de cada PI a `uq_plan_medicion` (`db/migration/V1_04__crear_plan_medicion.sql:17`) y las cuatro FK compuestas de la foto. BR-R18-18, J-173.

**Pantalla**: ninguna. Una migración.

**Acceptance Scenarios** (`analisis_base.feature`, 11 escenarios con 40 casos, con los cuatro de la enmienda del 2026-12-11 al final de la lista): V1_19 crea las cinco tablas sin tocar las de V1_15 ni guardar categorías; la base rechaza un registro del análisis del curso que la ruta nunca escribiría (diez casos); la declaración exige el tipo coherente con la foto del semáforo; la base rechaza un PI ajeno al plan del curso y una fila sin su cabecera; la declaración de un curso de tres secciones guarda la foto de sus tres R-17; la base rechaza una foto incoherente con el curso, la carga o el R-17 de la sección; V1_19 actualiza el comentario del nombre de la cuenta para decir que sale en D13 del R-18 oficial. Enmienda del 2026-12-11. V1_19_1 suma las listas al borrador y a la declaración sin cambiar las filas anteriores; la base rechaza una lista no canónica en las dos tablas (seis casos); la declaración trae las dos listas llenas o las dos vacías (cuatro casos); el borrador admite una sola lista llena.

---

### US-263: Guardar el borrador del análisis del curso (ruta 30) (Priority: P1)

Como coordinación de un curso con todos los R-17 completos, quiero guardar por PI la causa y la acción del curso en un borrador con versión, para escribir el análisis en varias sesiones sin perder lo escrito ni pisar a otra cuenta de la coordinación.

**Why this priority**: Es la respuesta 1 de Jefferson en forma de ruta. Sin borrador, el formulario de P12 no tiene dónde guardar y el análisis se escribiría de una vez.

**Independent Test**: `coordinacion.curso@example.invalid` envía a `PUT /api/r18/borrador?periodo=2026-2&asignatura=999001` la versión 0 con el PI 1.1 como BUENA_PRACTICA y el PI 2.1 como OPORTUNIDAD_MEJORA, cada uno con su causa y su acción, y recibe 200 con la versión 1 y `actualizado_en` en hora de Lima. Otro guardado con la versión 0 responde 409 con «Otra pestaña guardó un texto más reciente.» y el borrador vigente. Una acción con «99000123» responde 422 con el texto de códigos y correos de `app/rutas/mejora.py:74-75`, y el PI 1.1 enviado como OPORTUNIDAD_MEJORA responde 422 con «El tipo de registro de cada indicador lo fija su semáforo.».

**Base**: `abet.r18_borrador` y `abet.r18_borrador_pi`. La ruta 30 copia a la ruta 15 (`app/rutas/mejora.py:460`), con `normalizar()` (`:183-199`), el patrón `CODIGO_O_CORREO` (`:82`), el tope de 800 (`:79`) y la transacción REPEATABLE READ (`:90`). BR-R18-19.

**Pantalla**: ninguna en esta historia. P12 la usa en US-283.

**Acceptance Scenarios** (`analisis_borrador_y_declaracion.feature`, 22 escenarios con 37 casos, con los de la enmienda del 2026-12-11 al final de la lista): la coordinación guarda el primer borrador con la versión 0; el guardado siguiente sube la versión y vacía el PI que ya no viaja; otra cuenta de la coordinación del curso lee el mismo borrador; un guardado con una versión vieja responde 409 con el borrador vigente; dos guardados simultáneos con la misma versión terminan en un 200 y un 409; un código de estudiante o un correo en el texto se rechaza con 422; el tope de 800 caracteres vale por campo y se mide después de normalizar; el texto se guarda en NFC y con saltos de línea `\n`; el tipo del cuerpo tiene que ser el que fija la meta del curso; un indicador ajeno al plan o sin calificados no entra al borrador; un cuerpo con claves que la ruta no admite o un PI repetido responde 422; con un R-17 pendiente, reglas distintas o cargas de varias carreras la coordinación no guarda borrador; un pedido sin periodo o con una consulta mal formada no escribe en ningún periodo; una restricción de la base que la ruta deja pasar sale como 422 y no como 500. Enmienda del 2026-12-11. La coordinación guarda las categorías de la causa y de la acción y la ruta 29 las devuelve; se guardan en el orden del catálogo aunque lleguen desordenadas; el borrador admite una sola lista llena; el guardado siguiente vacía las categorías de un PI que ya no viaja; una lista inválida se rechaza con 422 sin repetir el valor (seis casos) y antes del 409 de un R-17 pendiente; una categoría que la API deja pasar y el CHECK rechaza sale como 422 y no como 500.

---

### US-264: Declarar el análisis del curso (ruta 31) (Priority: P1)

Como coordinación de un curso, quiero declarar el análisis del curso cuando cada PI tiene causa y acción, para que el R-18 oficial lleve un análisis cerrado, con fecha y con la foto de los R-17 que tenía delante.

**Why this priority**: De la declaración salen los cuadros A y B, «Fecha:», la Constancia y la vigencia. Sin ella el R-18 del curso no se puede descargar.

**Independent Test**: con el borrador completo de 999001 en la versión 3, la ruta 31 con `{"version": 3}` responde 201 con `declarada_en` e `indicadores`, inserta una fila en `abet.r18_declaracion`, dos en `abet.r18_declaracion_pi` con `logro_pct`, `meta_pct` y `semaforo` del curso, y tres en `abet.r18_declaracion_seccion` con la carga y la declaración vigente del R-17 de la 901, la 902 y la 903. Con la causa del PI 2.1 vacía responde 422 con «Complete la causa y la acción de cada indicador.» y no inserta nada. Una segunda declaración agrega filas y conserva las de la primera.

**Base**: `abet.r18_declaracion`, `abet.r18_declaracion_pi` y `abet.r18_declaracion_seccion`, de solo INSERT. La ruta 31 copia a la ruta 16 (`app/rutas/mejora.py:525`) y toma la foto con `SELECT … FOR UPDATE` sobre `abet.r18_borrador` (como `:145`). BR-R18-20, AD-23.

**Pantalla**: ninguna en esta historia. P12 la usa en US-284.

**Acceptance Scenarios** (`analisis_borrador_y_declaracion.feature`, 22 escenarios con 35 casos, contados con un guion el 2026-12-15, con los de la enmienda del 2026-12-11 al final de la lista): la coordinación declara el análisis completo del curso; declarar guarda la foto de las tres secciones y de sus R-17 vigentes; un indicador sin causa o sin acción no se declara; una versión distinta de la del borrador responde 409 con el borrador vigente; una declaración nueva reemplaza a la anterior y no la borra; la ruta 31 responde 409 mientras el curso no esté listo; con seis PI y 800 caracteres por campo la declaración cabe en el R-18 oficial; un PI sin calificados en el curso no lleva fila en la declaración; la respuesta no trae el nombre ni el correo de quien declaró; una declaración que la API deja pasar y el CHECK rechaza sale como 422 con un registro sin datos. Enmienda del 2026-12-11. Con la exigencia encendida, declarar con un PI sin clasificar responde 422 (dos casos) y la declaración guarda las categorías de cada PI, también en una buena práctica; con la exigencia apagada, declarar sin categorías se admite y deja las listas vacías, y un PI con una sola lista llena responde el mismo 422; el 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida (tres casos); una declaración a medias que el CHECK rechaza sale como 422 y no como 500; la ruta 29 trae las categorías del borrador y de la declaración, y reclasificar el borrador no desactualiza la declaración; en un curso de una sección trae las que el profesor declaró (dos casos).

---

### US-265: Solo la coordinación del curso escribe el análisis (Priority: P1)

Como coordinación del curso, quiero ser la única que guarda el borrador y declara el análisis del curso, con el consolidado de todas sus secciones, para que la firma de «Coordinador» corresponda a quien tiene el curso a su cargo y un profesor o una coordinación de carrera no escriban sobre ese curso.

Enmienda del 2026-12-15 (J-191). Antes la historia decía «de asignatura o de la carrera de sus cargas». Jefferson: «no tiene sentido que dos personas declaren por un R-18. Cada coordinador de curso hace su R18 pero es en función al consolidado de todas sus secciones. El coordinador de carrera solo lo visualiza para efectos diferentes».

**Why this priority**: Es la respuesta 1 en forma de permiso, con la precisión de la auditoría. Sin ella una coordinación que alcanza el curso solo por plan de estudios firmaría el R-18 de otra carrera (`app/permisos.py:66-72`).

**Independent Test**: `coordinacion.curso@example.invalid`, con fila de asignatura 999001, guarda el borrador y declara. `direccion.amb@example.invalid`, con fila de carrera AMB, la de las cargas, y `direccion.ind@example.invalid`, con fila de carrera IND cuyo plan trae 999001, reciben 403 con «El curso no está a su cargo.» en las rutas 30 y 31, y la ruta 29 le da `puede_editar` falso. `profesor.901@example.invalid` recibe 403 con «Esta página es de la Coordinación.» aunque su cuerpo no sea JSON.

**Base**: `acceso.coordinacion_alcance` y las cargas PUBLICADA del curso, sin tablas nuevas. La función nueva de `app/permisos.py`, `SOLO_COORDINACION` (`app/permisos.py:48`) y un texto nuevo con la forma de `SIN_ALCANCE` (`:46`). BR-ACCESO-27, BR-R18-07, J-170.

**Pantalla**: ninguna en esta historia. P12 la usa con `puede_editar` en US-283.

**Acceptance Scenarios** (`analisis_borrador_y_declaracion.feature`, 8 escenarios con 17 casos desde J-191, contados con un guion sobre las etiquetas @US-265 el 2026-12-15): la coordinación del curso guarda el borrador y declara; la coordinación de la carrera de las cargas no recibe el borrador del curso; el profesor recibe 403 aunque su cuerpo no sea JSON; una coordinación sin el curso en su alcance recibe 403 antes de leer el cuerpo; la coordinación que pierde el curso mientras la ruta lee el cuerpo recibe 403 y no escribe nada; la coordinación de una carrera no firma el análisis del curso, aunque sea la carrera de sus cargas; la coordinación de una carrera ve el curso en la ruta 29 y no lo edita; sin sesión las rutas del análisis del curso responden 401.

---

### US-266: El análisis queda desactualizado cuando cambian los R-17 o las cifras (Priority: P1)

Como coordinación del curso, quiero que el sistema marque el análisis como desactualizado cuando cambia algo de lo que tenía delante al declararse, para no entregar un R-18 cuyo análisis habla de cifras o textos que ya no son los vigentes.

**Why this priority**: Un reemplazo de carga, una declaración nueva de una sección o una meta aprobada cambian las cifras y el tipo de un PI sin tocar el análisis del curso. Sin vigencia, la ruta 22 entregaría un libro con un tipo viejo y sin la franja PROVISIONAL que corresponde.

**Independent Test**: con el análisis de 999001 declarado y sin cambios, la ruta 29 trae `desactualizada` falso. Después de que la carga 512 reemplaza a la 502 con su declaración 712 completa, trae `desactualizada` verdadero. Con las cargas intactas y la meta de AMB aprobada en otro valor, también trae verdadero. Un borrador del R-17 guardado sin declarar no cambia la vigencia, y una declaración nueva del curso vuelve a dejar `desactualizada` falso.

**Base**: sin escritura. La foto de `abet.r18_declaracion_seccion` contra la carga vigente de cada sección (`reemplaza_carga_id`, `db/migration/V1_07__crear_registro_cargas.sql:39`) y contra su declaración vigente (`abet_carga/r17.py:210`), y las filas de `abet.r18_declaracion_pi` contra `cifras_del_curso()`. BR-R18-21.

**Pantalla**: ninguna en esta historia. P12 avisa en US-285.

**Acceptance Scenarios** (`analisis_vigencia.feature`, 14 escenarios con 14 casos, contados con un guion el 2026-12-15): sin cambios en las secciones ni en las cifras el análisis sigue vigente; un reemplazo de carga con su R-17 declarado deja el análisis desactualizado; una declaración nueva del R-17 de una sección deja el análisis desactualizado; guardar un borrador del R-17 sin declararlo no cambia la vigencia; una declaración nueva del curso vuelve a dejar el análisis vigente; una meta aprobada con las cargas intactas deja el análisis desactualizado; una meta corregida que no cambia ningún tipo también deja el análisis desactualizado; una declaración a la que le falta la fila de un PI con calificados queda desactualizada; una sección que aparece después de declarar deja el análisis desactualizado; un R-17 pendiente manda sobre el análisis desactualizado; la foto de la declaración nueva es la de los R-17 vigentes al declarar y no los del último borrador; una declaración del R-17 que llega mientras se declara el curso nunca deja un análisis vigente con una foto vieja; una declaración nueva del único R-17 desactualiza el análisis del curso.

---

### US-267: La ruta 22 entrega el R-18 oficial solo con todo listo (Priority: P1)

Como coordinación del curso o de la carrera, quiero que la descarga del R-18 entregue el libro oficial solo cuando todos los R-17 están completos y el análisis está declarado y vigente, y que diga qué falta en otro caso, para no recibir nunca un R-18 incompleto con apariencia de oficial.

**Why this priority**: Es la mitad de la respuesta 2 y del pedido. Hoy la ruta 22 entrega el propuesto con secciones «Pendiente», su 409 habla de «carga publicada» (`app/rutas/resumen_curso.py:84`) y el de varias carreras de un R-18 «propuesto» (`:85`).

**Independent Test**: con las tres secciones de 999001 completas y el análisis vigente, la ruta 22 responde 200 con `R018_999001_2026-2.xlsx`, `Cache-Control: no-store` y `X-Content-Type-Options: nosniff`, y deja una línea WARNING con `evento=descarga_r18`, `incluidas=901,902,903`, `omitidas=-` y `analisis=curso`. Con la 903 sin declaración responde 409 con «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.», sin Content-Disposition ni línea de descarga. Con solo un borrador responde 409 con «Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.».

**Base**: sin escritura, en una transacción REPEATABLE READ y READ ONLY (`app/rutas/resumen_curso.py:75`). `app/rutas/resumen_curso.py` (`:186-226`) y `abet_carga/r18.py`. BR-R18-01 enmendada, BR-R18-07 enmendada, BR-R18-22, J-106 y J-171.

**Pantalla**: ninguna en esta historia. P12 descarga en US-286.

**Acceptance Scenarios** (`r18_descarga_oficial.feature`, 15 escenarios con 24 casos): la coordinación del curso descarga el R-18 de un curso completo con el análisis vigente; la coordinación de la carrera descarga el mismo R-18 con su fila de carrera; un curso de una sección requiere la declaración del curso para descargar; la ruta 22 no entrega ningún libro mientras el curso no esté listo (siete casos); con ninguna sección completa el aviso dice cero de las tres; un R-17 pendiente manda en la descarga sobre el análisis desactualizado; un curso de una sección con la declaración pendiente responde 409 con la cuenta de una sola sección; la ruta 22 solo entrega el libro cuando la ruta 29 dice que el curso está listo y vigente; un curso ajeno y uno sin secciones reciben el mismo texto sin cifras; ningún texto de la ruta 22 habla de carga publicada ni de propuesta; el profesor recibe 403 y la ruta no arma ningún libro; sin sesión la ruta 22 responde 401 y no entrega ningún libro; la descarga es de solo lectura y deja una línea de registro sin textos ni personas; un curso de una sección deja en la línea de registro que su análisis es el del curso; un 409 no deja la línea de descarga.

---

### US-268: Permisos del rol de la aplicación y la consulta de control Q26 (Priority: P2)

Como administrador de la base, quiero que `abet_app` escriba el análisis del curso solo con los permisos que necesita, sin DELETE, y que Q26 avise de cualquier fila que la aplicación nunca debería dejar, para detectar en cada rama de Neon un dato fuera de regla antes de que llegue a un R-18.

**Why this priority**: `crear_rol_app.sql` compara con cadenas exactas las tablas y columnas que escribe `abet_app` (`db/plataforma/neon/crear_rol_app.sql:204-240`), así que V1_19 obliga a ampliarlas antes de publicar el Back. Q26 es control y entra con el corte 2.

**Base**: `db/plataforma/neon/crear_rol_app.sql`, `db/pruebas/pruebas.sql` y `db/plataforma/neon/controles_neon.sql`, con el clúster desechable de `tests/cluster_desechable.py`. BR-R18-23.

**Pantalla**: ninguna. Un archivo de roles y un control.

**Acceptance Scenarios** (`analisis_base.feature`, 10 escenarios con 18 casos, con los dos de la enmienda del 2026-12-11 al final de la lista): el rol de la aplicación escribe el análisis del curso sin DELETE; el rol de la aplicación no borra ni corrige lo que ya declaró (ocho casos); `crear_rol_app.sql` se detiene si sobra un permiso de las tablas nuevas; `crear_rol_app.sql` sigue sirviendo en una base anterior a V1_19; Q26 da 0 filas con un análisis del curso correcto; Q26 avisa de un dato que la aplicación nunca deja y devuelve solo identificadores; `controles_neon.sql` trae Q26 igual a la de `pruebas.sql` y la suma de ceros la incluye; `controles_neon.sql` sigue sirviendo en una base sin V1_19. Enmienda del 2026-12-11. El rol de la aplicación suma INSERT y UPDATE por columna de las dos listas del borrador; `crear_rol_app.sql` se detiene si sobra un permiso de las listas del curso y sigue sirviendo en una base con V1_19 y sin V1_19_1.

---

### US-269: Plantilla oficial vaciada con su origen y el preflight (Priority: P1)

Como equipo que mantiene el sistema, quiero la plantilla oficial del R-18 vaciada en `plantillas/R018_oficial.xlsx`, con su origen escrito en `plantillas/README.md`, el logotipo del R-17 y una regla del preflight que la admita en su ruta exacta, para que el generador parta del formato de la Coordinación sin datos de personas ni piezas ajenas.

**Why this priority**: Es la condición del pedido y de la respuesta 2. Hoy el preflight rechaza toda planilla fuera de `plantillas/R017_ambiental_general.xlsx` (`scripts/preflight.sh:71` y `:252`) y `.gitignore` exceptúa solo esa (`.gitignore:21`), así que sin este cambio la plantilla no se puede versionar.

**Independent Test**: `tests/test_plantilla_r18.py` abre la plantilla y encuentra solo las hojas «I_y_II» y «III_y_IV», ninguna fórmula, las celdas de dato vacías (B7, D11 a D14, H14, las filas de PI y de sección) y ninguna parte bajo `xl/externalLinks/`, `xl/persons/` ni `xl/drawings/`. Una copia con «Persona Inventada» en D13 hace fallar la prueba y nombra la celda. El preflight admite `plantillas/R018_oficial.xlsx` y rechaza `plantillas/R018_otra.xlsx` y `plantillas/r018_oficial.xlsx`. El libro entregado trae en «I_y_II» una sola imagen con los píxeles de `plantillas/R017_logotipo.png`, anclada de B1 a C5.

**Base**: ninguna tabla. `plantillas/R018_oficial.xlsx`, `plantillas/README.md`, `tests/test_plantilla_r18.py`, `scripts/preflight.sh`, `scripts/probar_preflight.sh` y `.gitignore`. El precedente es el vaciado del R-17 y su prueba (`tests/test_plantilla_r17.py`). BR-R18-24, D-111.

**Pantalla**: ninguna. Una plantilla y su prueba.

**Acceptance Scenarios** (`r18_plantilla.feature`, 10 escenarios con 17 casos): la plantilla trae solo las dos hojas oficiales; el zip no trae piezas ajenas ni rastros de personas; las celdas de dato quedan vacías, sin fórmulas y con sus rótulos y combinaciones; una copia alterada de la plantilla hace fallar la prueba y nombra la celda; el libro entregado lleva un solo logotipo, anclado como en el adjunto; el vaciado se detiene sin escribir si la huella de la copia no coincide (`@manual_local`); dos vaciados de la misma copia dan los mismos bytes (`@manual_local`); el preflight admite las dos plantillas en su ruta exacta y rechaza cualquier otra planilla; la regla 2 del preflight revisa la plantilla del R-18 y falla con un código real o un correo; Git no ignora la plantilla del R-18 pero sí cualquier otra planilla de plantillas.

---

### US-270: Cabecera y secciones I y II con valores (Priority: P1)

Como coordinación del curso, quiero que el R-18 llene la cabecera y las secciones I y II de «I_y_II» con las cifras del sistema, escritas como valores, una fila por sección dentro del bloque de cada PI, para que el libro se lea igual en cualquier visor y cada cifra cuadre con la ruta 20 y con el R-17 de cada sección.

**Why this priority**: Es el núcleo del libro oficial. La plantilla calcula H e I con fórmulas y su caché es inconsistente, y un I calculado como G entre H dejaría de ser el logro con un nivel esperado distinto de 3.

**Independent Test**: 999001 mide el PI 5.1 con la 901 en 4 y 16, la 902 en 6 y 14 y la 903 en 12 y 28. El libro trae B7 «Carrera de Ingeniería Ambiental», D11 «999001» como texto, D12 «Curso de Prueba Uno», H14 «2026-2», la fila 26 con 901, 4, 16, 20 y 0.8 en formato «0.0%», y F70 con 0.725 en formato «0.00%», igual al porcentaje de la ruta 20. I26 a I28 son iguales a la E24 del R-17 de cada sección, y ninguna celda es una fórmula. Un curso de 45 secciones responde 422 y no recibe un libro truncado.

**Base**: `abet.asignatura`, `abet.carrera`, `abet.pi`, `abet.plan_medicion`, `cifras_del_curso()` (`abet_carga/resultados.py:227`) y `celdas.escribir()` (`abet_carga/celdas.py:27`). BR-R18-25, BR-R17-04, D-73 y J-175.

**Pantalla**: ninguna. Las hojas del libro.

**Acceptance Scenarios** (`r18_hojas_oficiales.feature`, 13 escenarios con 16 casos, contados con un guion el 2026-12-15): la cabecera lleva la carrera del curso, el código como texto, la asignatura y el periodo; cada sección ocupa una fila del bloque de su PI y el total suma los alumnos del curso; el porcentaje de cada sección es el mismo que su R-17 escribe en E24; ninguna celda de las dos hojas es una fórmula y los encabezados de bloque son valores; con un nivel esperado distinto de 3, F cuenta los que no llegan y G los que llegan; una sección sin calificados deja vacíos el total y el porcentaje, no un cero; un PI que ningún alumno califica en todo el curso deja vacío el total de su bloque; la sección I trae el PI, su descripción, su instrumento y la descripción del instrumento; un PI sin descripción del instrumento deja vacía la celda de la descripción; una descripción que empieza por un signo de fórmula sale como texto; un curso de 44 secciones llena las filas del bloque sin insertar ninguna; un curso de 45 secciones no recibe un libro truncado.

---

### US-271: Hasta seis PI en el libro (Priority: P1)

Como coordinación de un curso que mide hasta seis PI, quiero que el libro amplíe las filas de la plantilla en vez de truncar el reporte, para que todo PI del curso aparezca con el formato oficial.

**Why this priority**: La plantilla trae dos filas de PI y dos bloques, y el R-17 admite seis PI (`abet_carga/r17.py:125`). Sin la ampliación, un curso de Ambiental de tres a seis PI no tendría R-18.

**Independent Test**: 999001 mide seis PI con la 901 y la 902. La sección I ocupa las filas 19 a 24, el título II pasa a B26, los bloques empiezan en las filas 28, 77, 126, 175, 224 y 273, las filas del porcentaje son la 74, la 123, la 172, la 221, la 270 y la 319, y «III_y_IV» lleva los seis PI en las filas 7 a 12. Con un PI, la fila 20 y las filas 73 a 119 de «I_y_II» y la fila 8 de «III_y_IV» quedan ocultas y vacías. La unión de dos cargas que da siete PI responde 422 con «El curso mide 7 PI y el R-18 admite hasta 6.».

**Base**: `abet.plan_medicion` y el precedente de `_ampliar_plantilla()` (`abet_carga/r17.py:453`). BR-R18-26.

**Pantalla**: ninguna. Las hojas del libro.

**Acceptance Scenarios** (`r18_hojas_oficiales.feature`, 7 escenarios con 7 casos, contados con un guion el 2026-12-15): un curso de seis PI ocupa seis filas en I y en III y seis bloques en II; un curso de un PI oculta la segunda fila de cada hoja y el segundo bloque; un curso de dos PI conserva la geometría de la plantilla; un curso que mide siete PI en total responde 422 y no recibe un libro truncado; una carga de siete PI deja el R-17 de su sección pendiente y no se entrega el libro.

---

### US-272: Sección III con la meta, el plan de acción literal y un renglón por PI en los cuadros A y B (Priority: P1)

Como coordinación del curso, quiero que «III_y_IV» traiga por PI el logro del curso, la meta de su conjunto de reglas, el «Plan de acción» con el texto de la plantilla y los cuadros A y B con un renglón por PI, para entregar el análisis en el formato que pide la Coordinación.

**Why this priority**: La sección III es lo que el R-18 oficial pide además de las cifras. El umbral del plan de acción tiene que ser el mismo predicado que el tipo de cada PI, o el libro contradice al análisis.

**Independent Test**: con META_LOGRO 80 y el PI 5.1 en 58 de 80, F7 guarda 0.725 en «0.0%», G7 guarda 0.8 en «0%» y H7 dice el texto literal de no logrado con «Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura». Con META_LOGRO 70 el mismo PI felicita. B10 copia literal «Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; de superarse, llene solo el segundo (B).». B13, combinada de B a J, dice «PI 5.1 · Oportunidad de mejora» y debajo la causa del análisis del curso, y seis PI con 800 caracteres por campo dan doce renglones de 120 puntos.

**Base**: `cifras_del_curso()`, `en_meta()` (`abet_carga/resultados.py:57`), `abet.r18_declaracion_pi`, y el precedente de `_plan_de_accion()` (`abet_carga/r17.py:685`) y de `lineas_del_recuadro()` (`:615`). BR-R18-27, D-112 y J-172.

**Pantalla**: ninguna. Las hojas del libro.

**Acceptance Scenarios** (`r18_hojas_oficiales.feature`, 11 escenarios con 11 casos, contados con un guion el 2026-12-15): con una meta de 70 % el plan de acción felicita y los valores no son fórmulas; con una meta de 80 % el PI que no la alcanza trae el texto completo de la plantilla; un logro igual a la meta felicita; la instrucción de los cuadros se copia literal aunque la meta sea 70 %; los cuadros A y B llevan un renglón por PI, con su tipo y su texto debajo; seis PI con 800 caracteres por campo caben en sus renglones sin pasar de 409 puntos; un PI sin calificados no recibe renglón en los cuadros ni cifra en el plan de acción; los cuadros de un curso de una sección llevan el análisis del curso; los cuadros llevan el análisis del curso y no los textos de las secciones; el tipo del renglón sale del logro del curso y no del tipo que declaró una sección.

---

### US-273: Identificación SIG-01-3-FI-R-18 reinyectada (Priority: P2)

Como coordinación del curso, quiero que el R-18 muestre junto al logotipo la identificación «Código: SIG-01-3-FI-R-18 / Fecha / Versión» de la plantilla, para que el documento se reconozca como el formato del sistema de gestión de la Facultad.

**Why this priority**: openpyxl guarda el dibujo con el logotipo y pierde la forma, y la reinyección se probó con openpyxl y LibreOffice pero no con Microsoft Excel, que ante un dibujo mal formado ofrece reparar el libro y puede descartar el logotipo (`notas_spec022/prueba_forma.md`). Por ese riesgo entra con el corte 2.

**Base**: ninguna tabla. El fragmento XML versionado junto a la plantilla y `abet_carga/r18.py`. BR-R18-28, D-114 (cerrada por J-185).

**Pantalla**: ninguna. El dibujo del libro.

**Acceptance Scenarios** (`r18_plantilla.feature`, 5 escenarios con 5 casos): el libro entregado trae la forma de identificación con sus tres renglones de la versión 3; la errata de la fecha del formato ya no se copia y la fecha del recuadro es la de la versión 3; el dibujo no queda vacío, duplicado ni con partes repetidas; la forma sale solo en la hoja I_y_II; Microsoft Excel de la Mac abre el libro sin pedir reparación y muestra la forma junto al logotipo (`@manual_local`).

**Cambio del 2026-12-11 (J-185).** Los dos primeros escenarios cambian de título y de texto. La forma dice «Fecha: 11/12/2026» y «Versión: N° 3», el primero suma que ninguna parte del zip trae «10/062025» ni «Versión: N° 2», y el segundo exige la fecha nueva en lugar de la errata. La estructura del dibujo no cambia, así que la apertura en Excel de T345 sigue valiendo para el R-18.

---

### US-274: Franja PROVISIONAL, nombre del archivo y título (Priority: P1)

Como coordinación del curso, quiero que el R-18 diga PROVISIONAL en la hoja, en el nombre y en el título cuando alguna sección tiene reglas sin aprobar o sin definir, y que el archivo se llame con el código y el periodo, para no confundir un borrador con el reporte oficial al archivarlo.

**Why this priority**: En el piloto ningún conjunto de reglas está aprobado, así que sin franja ni sufijo el libro pasaría por definitivo, contra BR-R17-05 y BR-R17-06. El sufijo `_PROPUESTA` de hoy (`app/rutas/resumen_curso.py:215`) se retira.

**Independent Test**: con las tres secciones en reglas APROBADO y sus tres parámetros DEFINIDOS, el archivo se llama `R018_999001_2026-2.xlsx`, la fila 8 de «I_y_II» queda vacía y el título del libro es «R-18 999001 2026-2». Con la 902 en BORRADOR, el archivo se llama `R018_999001_2026-2_PROVISIONAL.xlsx`, B8:I8 está combinada con «R-18 PROVISIONAL. Las reglas de la carrera aún no están aprobadas.» y el título termina en «PROVISIONAL».

**Base**: la columna `provisional` de `abet.v_r17_por_pi` (`db/migration/R__vista_r17_por_pi.sql:25`) por `cifras_del_curso()`, y el precedente de `_franja()` (`abet_carga/r17.py:639`) y de `_nombre()` (`:415`). BR-R18-29.

**Pantalla**: ninguna. El libro y su nombre.

**Acceptance Scenarios** (`r18_marcas_y_constancia.feature`, 4 escenarios con 6 casos): un curso con reglas aprobadas da el R-18 sin franja, con nombre y título definitivos; una sección con reglas sin aprobar marca todo el R-18 como provisional; un conjunto aprobado que no define todos los parámetros también es provisional, con su propio texto; el nombre del archivo lleva solo el código, el periodo y la marca, sin personas ni la palabra propuesta.

---

### US-275: Hoja «Resumen por categorías» (Priority: P1)

Como coordinación del curso, quiero una hoja «Resumen por categorías» después de las dos hojas oficiales, con los conteos por las categorías de Claudia y los textos que declaró cada sección por PI, para sustentar el análisis del curso sin abrir cada R-17.

**Why this priority**: Lo pide la respuesta 2 palabra por palabra («una hoja con el resumen por las categorías de Claudia»), y reemplaza a «Síntesis por PI» del R-18 propuesto con las reglas vivas BR-R18-12 y BR-R18-14.

**Independent Test**: con las declaraciones del PI 5.1 de la 901 (Buena práctica), la 902 y la 903 (Oportunidad de mejora), el libro trae las hojas «I_y_II», «III_y_IV», «Resumen por categorías» y «Constancia», y el cuadro «Conteo por categoría del PI 5.1» trae «Oportunidad de mejora · Causas» con 1, 0, 2, 0, 0 y 2 en Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos». El bloque trae seis filas de texto, y la causa de la 903 dice «Contenido; Alumnos». La causa del análisis del curso no aparece en la hoja.

**Base**: `abet.mejora_declaracion` y `abet.mejora_declaracion_pi` de la declaración vigente de cada carga, con `abet.categorias_canonicas` (`db/migration/V1_17__clasificacion_de_causas_y_acciones.sql:27`) y el catálogo de `abet_carga/categorias.py:28`. BR-R18-12, BR-R18-14 y BR-R18-30, J-118 y J-173.

**Pantalla**: ninguna. La hoja del libro.

**Acceptance Scenarios** (`r18_resumen_por_categorias.feature`, 19 escenarios con 25 casos, con los de la enmienda del 2026-12-11 en la lista): la hoja va tercera, después de las dos hojas oficiales, y el libro no trae las hojas del R-18 propuesto; el conteo separa oportunidades y buenas prácticas, causas y acciones; un texto con varias categorías cuenta una vez en cada una y una vez en «Textos»; las columnas de categorías siguen el orden del catálogo; cada texto ocupa una fila con su sección, su tipo, su campo y sus categorías; un texto de muchas líneas ocupa filas seguidas de 27 líneas o menos y no pierde ninguna; un párrafo largo no se parte por la mitad y pasa entero a la fila siguiente; los textos van ordenados por tipo, campo y sección; una declaración anterior a V1_17 cuenta en «Sin clasificar» de su tipo y de sus dos campos; cada PI con calificados tiene su bloque, en el orden de SO y PI; un PI que ninguna sección califica no trae textos declarados; entra solo la declaración vigente de cada sección; un borrador sin declarar no entra en la hoja; el análisis del curso no entra en los conteos de las secciones (enmienda del 2026-12-11, que reemplaza a «la hoja no trae el análisis del curso ni le asigna categorías»); el análisis del curso va en dos filas «Curso» después de las filas de las secciones, con su tipo y sus categorías; un análisis del curso sin categorías sale como «Sin clasificar» en sus filas «Curso»; un curso de una sección cuenta lo que declaró esa sección; un texto que empieza por un signo de fórmula sale como texto; la hoja nombra a cada sección por su número, sin su profesor, sin quien declaró y sin datos de estudiantes.

---

### US-276: Hoja «Constancia» del R-18 (Priority: P1)

Como coordinación del curso, quiero una hoja «Constancia» al final del libro que diga de dónde sale cada cifra y qué R-17 y qué análisis cubre el reporte, para respaldar el R-18 ante una auditoría de ABET.

**Why this priority**: Lo pide la respuesta 2 («y la constancia, como en el R-17»). La Constancia del propuesto lista omisiones que ya no existen, porque el R-18 oficial exige todos los R-17.

**Independent Test**: con las cargas 9001, 9002 y 9003 y las declaraciones del R-17 501, 502 y 503, y el análisis declarado como declaración 31 del R-18 el 2026-12-10 a las 15:00 hora de Lima, la última hoja es «Constancia» con «Documento» igual a «Constancia del R-18», el origen «R-17 de la carga publicada de cada sección», la versión del archivo `VERSION`, «Declarado por» igual a «Coordinación del curso» y tres filas de sección con su carga, su carrera, su conjunto de reglas y su declaración del R-17. Con una sección identifica el R-17 en la fila de esa sección y la declaración del curso en «Análisis del curso».

**Base**: `abet.carga`, `abet.mejora_declaracion`, el conjunto de reglas de cada carga y `abet.r18_declaracion` y `abet.r18_declaracion_seccion`. El modelo es `_hoja_constancia()` del R-17 (`abet_carga/r17.py:740`). BR-R18-31, que reemplaza a BR-R18-06.

**Pantalla**: ninguna. La hoja del libro.

**Acceptance Scenarios** (`r18_marcas_y_constancia.feature`, 7 escenarios con 8 casos, contados con un guion el 2026-12-15): un curso de tres secciones nombra cada R-17 que cubre y el análisis del curso; la Constancia de un curso de una sección identifica sus dos declaraciones; un PI con nivel esperado distinto de 3 queda anotado en la Constancia; con nivel esperado 3 la Constancia no agrega la nota de los niveles; la Constancia repite el carácter del R-18 que dicen la franja y el nombre del archivo; la Constancia nombra a quien declaró solo como la coordinación del curso.

---

### US-277: «Coordinador:» y «Fecha:» (Priority: P1)

Como coordinación del curso, quiero que la cabecera del R-18 identifique a quien declara el análisis del curso y la fecha de esa declaración.

**Why this priority**: La cabecera documenta al responsable del análisis del curso.

**Independent Test**: en 999002, con el análisis declarado por «Coordinación Prueba» el 2026-12-11 a las 04:30 UTC, D13 dice «Coordinación Prueba» y D14 guarda el 2026-12-10. Si la cuenta carece de nombre, D13 queda vacía.

**Base**: `declarada_por` y `declarada_en` de `abet.r18_declaracion` (BR-R18-32, BR-ACCESO-15, D-113 y J-174).

**Pantalla**: cabecera del libro.

**Acceptance Scenarios** (`r18_marcas_y_constancia.feature`): D13 y D14 corresponden al análisis del curso con una o varias secciones. Se comprueban también el nombre ausente, el ajuste de texto y la protección de una celda que empieza con un signo de fórmula.

### US-278: Privacidad del R-18 oficial (Priority: P1)

Como equipo que mantiene el sistema, quiero que el R-18 no lleve códigos ni correos de estudiantes en ninguna parte del zip, ni más nombre de persona que el de D13, para que el libro circule entre la coordinación y la carrera sin exponer a nadie.

**Why this priority**: El adjunto trae nombres reales en la cabecera y en las propiedades, y el libro se sube a Blackboard. La regla vigente de no llevar personas (BR-R18-05) se enmienda solo para D13.

**Independent Test**: con 80 estudiantes del 99000001 al 99000080, ningún nodo de texto ni atributo de texto libre del zip contiene un número de 8 dígitos seguidos ni algo con forma de correo. `docProps/core.xml` dice «ABET_SIS_MED» como creador y último autor, `docProps/app.xml` no trae Company y `xl/workbook.xml` no trae absPath. «Ana Prueba» aparece solo en D13 de «I_y_II».

**Base**: ninguna tabla. `abet_carga/r18.py` y el método de detección de `tests/test_plantilla_r17.py`. BR-R18-05 enmendada y BR-R18-33.

**Pantalla**: ninguna. El zip del libro.

**Acceptance Scenarios** (`r18_marcas_y_constancia.feature`, 3 escenarios con 4 casos): ninguna parte del libro trae un código de estudiante ni un correo; las propiedades del libro entregado no llevan personas ni rastros del archivo; el único nombre de persona del libro está en D13 de I_y_II.

---

### US-279: P8 lleva a P12 «R-18 del curso» (Priority: P1)

Como coordinación del curso, quiero que P8 lleve al R-18 oficial del curso que está a la vista, sin el aviso de que el formato es una propuesta, para no dudar de cuál es el libro que se entrega a la Coordinación.

**Why this priority**: Es el botón único de la respuesta 2. Hoy P8 ofrece «Descargar el R-18 del curso (propuesta)» (`src/componentes/BotonDelR18.tsx:10`) con el aviso de `:12`, y el MASTER.md fija esa palabra (`design-system/abet-ulima/MASTER.md:96`, `:98` y `:205`).

**Independent Test**: Vitest abre P8 con 999001 y 2026-2 a la vista y encuentra un solo botón secundario «Ver el R-18 del curso» que lleva a `#/r18?asignatura=999001`, sin el texto del propuesto y sin llamar a las rutas 22 ni 29. Con dos cursos o dos periodos a la vista no hay botón. Al pulsarlo, P12 pide la ruta 29 con 2026-2 y 999001 y muestra «R-18 del curso». Un profesor que escribe esa dirección llega a «Mis secciones».

**Base**: ninguna tabla. `src/pantallas/ResumenCurso.tsx` (`:82` y `:100`), `src/componentes/BotonDelR18.tsx`, `src/App.tsx` y `design-system/abet-ulima/MASTER.md`. BR-R18-34.

**Pantalla**: P8 «Resumen del curso» y la llegada a P12, a 375, 1100 y 1920 px.

**Acceptance Scenarios** (`p12_entrada_y_estados.feature`, 5 escenarios con 6 casos): P8 con un curso y un periodo ofrece la entrada a P12 y no la descarga propuesta; la entrada no aparece cuando lo que está a la vista no es un solo curso en un solo periodo; el botón abre P12 con el periodo de la cabecera y la clave del curso; un profesor que escribe la dirección de P12 llega a su pantalla de llegada; la entrada de P8 se alcanza con el teclado y no desplaza la página en 375, 1100 y 1920 px (`@playwright`).

---

### US-280: P12 dice cuántos R-17 faltan y cuáles (Priority: P1)

Como coordinación del curso, quiero ver en P12 cuántas secciones tienen el R-17 listo y, de las que faltan, cuál es y por qué, para saber a quién pedirle qué antes de que el R-18 esté listo.

**Why this priority**: Mostrar lo que falta es la condición del pedido vista desde la pantalla. Sin ella P12 solo diría que no hay R-18.

**Independent Test**: Vitest abre P12 de 999001 con la ruta 29 simulada, las secciones 901 y 902 listas y la 903 con DECLARACION_PENDIENTE, y ve «2 de 3 secciones con R-17 listo.» y la 903 con «Declaración pendiente.», sin campos ni botones de declarar o descargar. Con ninguna lista ve «Ninguna sección del curso tiene R-17 listo.». Mientras la ruta no responde ve «Cargando el R-18 del curso» en una región `role="status"`.

**Base**: ninguna tabla. P12, la función de conteo de P7 (`src/pantallas/Avance.tsx:77-78`) y su mapa de motivos (`:53-57`). Los textos nuevos de REGLAS_DISTINTAS y de la espera pasan por `specs/020-textos-sin-ia/textos.md`. BR-R18-34, D-110 y D-115.

**Pantalla**: P12 «R-18 del curso», en el estado de pendientes.

**Acceptance Scenarios** (`p12_entrada_y_estados.feature`, 9 escenarios con 11 casos, contados con un guion el 2026-12-15): con un R-17 pendiente P12 dice cuántos están listos y cuál falta; cada motivo de la sección que falta se escribe con palabras; con ninguna sección lista P12 lo dice y nombra cada sección; una sección sin profesor asignado bloquea el R-18 y lo dice con el motivo de P7; un curso con reglas distintas entre sus secciones no ofrece formulario ni descarga; un curso que la plantilla no admite muestra el detail de la API sin formulario; un curso fuera del alcance de la cuenta no muestra cifras ni secciones; mientras la ruta 29 no responde P12 espera con su texto y sin datos; al cambiar el periodo de la cabecera P12 pide el periodo nuevo y no muestra el anterior.

---

### US-281: P12 con un curso de una sección (Priority: P1)

Como coordinación de un curso de una sección, quiero escribir y declarar su análisis en P12 cuando el R-17 esté listo, para descargar el R-18 con el análisis del curso.

**Why this priority**: J-172 aplica el mismo flujo de P12 con cualquier número de secciones.

**Independent Test**: P12 de 999002 muestra «1 de 1 sección con R-17 listo.» y permite escribir el análisis si la cuenta tiene permiso. La descarga aparece tras declarar el análisis del curso.

**Base**: ruta 29 y componentes de P12 (BR-R18-34).

**Pantalla**: P12 «R-18 del curso».

**Acceptance Scenarios** (`p12_entrada_y_estados.feature`): edición y declaración en P12, lectura sin permiso, R-17 pendiente y descarga solo tras declarar el análisis del curso.

### US-282: P12 muestra lo que declaró cada sección con sus categorías y conteos (Priority: P1)

Como coordinación de un curso, quiero ver por PI lo que declaró cada sección, con su logro, su tipo, sus textos y sus categorías, y los conteos por categoría, para escribir la síntesis del curso sin abrir cada R-17.

**Why this priority**: El pedido del 2026-12-08 exige «la capacidad de sintetizar (con ayuda por la clasificación)». La lente de necesidad pidió mover los conteos a después y el líder los conserva por ese pedido.

**Independent Test**: Vitest abre P12 de 999001 y en el PI 5.1 ve la 901 con «83,7 %» y «Buena práctica», la causa con «Metodología» y la acción con «Contenido» y «Metodología», y la 903 con «63,0 %» y «Oportunidad de mejora». La fila «Alumnos» del conteo de causas dice 1 bajo «Buena práctica», 1 bajo «Oportunidad de mejora» y 2 bajo «Total». Sin el catálogo en la respuesta, la ayuda muestra los textos sin insignias ni conteos.

**Base**: ninguna tabla. P12, la insignia de categoría del MASTER.md y lo que la ruta 29 trae de cada sección. BR-R18-35 y J-173.

**Pantalla**: P12 «R-18 del curso», bloque de ayuda de cada PI.

**Acceptance Scenarios** (`p12_ayuda_y_analisis.feature`, 5 escenarios con 12 casos): cada sección aparece con su logro, su tipo, sus textos y sus categorías en el PI 5.1; los conteos separan causas y acciones, y buenas prácticas y oportunidades de mejora (ocho casos); una sección sin calificados en el PI no aparece en su ayuda ni suma en sus conteos; una declaración sin categorías se lee con «Sin clasificar» y cuenta aparte; sin el catálogo de categorías la ayuda muestra los textos sin insignias ni conteos.

---

### US-283: P12 escribe el análisis por PI con guardado automático (Priority: P1)

Como coordinación de un curso con todos los R-17 listos, quiero escribir por PI la causa y la acción del curso con un borrador que se guarda solo, para armar el análisis del curso sin perder lo escrito.

**Why this priority**: Es la mitad visible de la respuesta 1. Sin el formulario, la ruta 30 no tiene quién la use.

**Independent Test**: Vitest abre P12 de 999001 y ve el PI 5.1 con «78,0 %», la meta «80,0 %», «Oportunidad de mejora» y los campos «Causa probable» y «Acción de mejora» con «0 de 800 caracteres» y, desde la enmienda del 2026-12-11, con las casillas de categoría de la causa y de la acción. Tras escribir una causa y esperar la pausa, la API simulada recibe un PUT a la ruta 30 y la pantalla dice «Guardando…» y después «Borrador guardado a las 14:32». Un 409 de otra pestaña ofrece «Usar el texto guardado» y «Conservar el texto de esta pantalla», y con `puede_editar` falso no hay campos ni botones de escritura.

**Base**: ninguna tabla. P12, las piezas comunes extraídas a `src/componentes/analisis/` desde `src/componentes/AnalisisPorIndicador.tsx` (Campo en `:268`, la pausa de 2500 ms en `:46` y el tope de 15 s en `:47`) y los textos de `src/servicios/mejora.ts` (`:12` y `:60`). BR-R18-35 y J-176.

**Pantalla**: P12 «R-18 del curso», formulario de cada PI, a 375 y 1100 px.

**Acceptance Scenarios** (`p12_ayuda_y_analisis.feature`, 15 escenarios con 18 casos, con los de la enmienda del 2026-12-11 en la lista): con todos los R-17 listos aparece el formulario del PI 5.1 con sus casillas de categoría (enmienda del 2026-12-11, antes «sin categorías»); marcar categorías en la causa y en la acción las manda en el PUT en el orden del catálogo; el formulario muestra marcadas las categorías que trae la ruta 29 en el borrador; la pestaña de un PI queda «Pendiente» mientras falte una categoría y el botón de declarar sigue deshabilitado (tres casos); el tipo y los rótulos de cada PI salen del logro del curso contra su meta; un PI sin calificados en el curso no lleva bloque; el borrador se guarda solo tras la pausa y la pantalla lo dice; al salir del campo el borrador se guarda sin esperar la pausa; la región de guardado existe desde el primer dibujo y está vacía; otra cuenta de la coordinación ve el mismo borrador y puede seguir escribiendo; dos pestañas escriben a la vez y la persona elige qué texto queda; un código de estudiante se rechaza y el texto sigue en pantalla; un texto que pasa el tope se marca sin depender del color y no se envía; si la ruta 30 no responde el texto sigue en pantalla; cambiar el periodo guarda antes el texto pendiente en el periodo y el curso de origen; una cuenta sin permiso de escritura ve el curso sin campos ni botones de escritura.

---

### US-284: P12 declara y muestra lo declarado (Priority: P1)

Como coordinación de un curso, quiero declarar el análisis del curso desde P12 y ver cuándo se declaró, sin nombres, para cerrar el análisis y saber si el R-18 sale con lo último que escribí.

**Why this priority**: Sin el botón la ruta 31 no se alcanza desde la pantalla y el R-18 del curso no se puede descargar.

**Independent Test**: Vitest abre P12 con el PI 5.1 completo y un guardado pendiente, pulsa «Guardar declaración» y la API simulada recibe primero el PUT pendiente y después la ruta 31 con la versión. Con la respuesta 201 de las 20:30 UTC la pantalla dice «Declarado el 10/12/2026 15:30», sin «por» ni un nombre. Al cambiar una acción después ve «Tiene cambios sin declarar. El R-18 sale con la declaración anterior hasta que pulse Guardar declaración.». Con la causa vacía el botón queda deshabilitado.

**Base**: ninguna tabla. P12, `horaDeLima()` (`src/servicios/formato.ts:14`) y el botón de P4 (`src/componentes/AnalisisPorIndicador.tsx:683`). BR-R18-35 y J-174.

**Pantalla**: P12 «R-18 del curso», botón de declarar y lectura de lo declarado.

**Acceptance Scenarios** (`p12_ayuda_y_analisis.feature`, 8 escenarios con 12 casos, contados con un guion el 2026-12-15): sin causa o sin acción el botón de declarar no se habilita; declarar guarda lo pendiente, envía la versión y muestra la hora sin nombres; corregir un texto después de declarar avisa que el R-18 sale con la declaración anterior; una declaración nueva reemplaza en pantalla la hora de la anterior; un 422 por texto incompleto se muestra tal cual y no marca la declaración; un 409 por versión al declarar ofrece las dos opciones y no declara; si la ruta 31 no responde la pantalla lo dice y no declara.

---

### US-285: P12 avisa que el análisis está desactualizado (Priority: P1)

Como coordinación de un curso, quiero que P12 avise cuando el análisis declarado quedó desactualizado y conserve los textos en el borrador, para revisarlo y declararlo de nuevo sin entregar un R-18 viejo.

**Why this priority**: La ruta 22 responde 409 con un análisis desactualizado (US-267), y sin el aviso la coordinación no sabe por qué la descarga desapareció.

**Independent Test**: Vitest abre P12 con `desactualizada` verdadero y ve «El análisis del curso quedó desactualizado. Revise los textos y declárelo de nuevo.» en un aviso `role="status"`, los textos del borrador en sus campos, «Guardar declaración» habilitado y ningún botón de descarga. Tras declarar y recibir `desactualizada` falso, el aviso desaparece y vuelve «Descargar el R-18». Con una sección pendiente manda el estado de pendientes.

**Base**: ninguna tabla. P12 y el campo `desactualizada` de la ruta 29. BR-R18-35.

**Pantalla**: P12 «R-18 del curso», aviso de desactualizado.

**Acceptance Scenarios** (`p12_ayuda_y_analisis.feature`, 4 escenarios con 5 casos): un análisis desactualizado se avisa, conserva los textos y quita la descarga; declarar de nuevo quita el aviso y vuelve a ofrecer la descarga; un R-17 que deja de estar listo vuelve a P12 al estado de pendientes; con el análisis al día o sin declarar P12 no muestra el aviso.

---

### US-286: Descargar el R-18 oficial desde P12 (Priority: P1)

Como coordinación del curso, quiero descargar el R-18 oficial desde P12 cuando el curso está completo, y entender por qué no puedo cuando falta algo, para subir a Blackboard el reporte que pide la carrera.

**Why this priority**: Es el único botón con el R-18 oficial de la respuesta 2, en el lugar donde el curso queda listo. El nombre por defecto de hoy termina en `_PROPUESTA` (`src/servicios/api.ts:576`).

**Independent Test**: Vitest abre P12 de 999001 con el análisis al día, pulsa «Descargar el R-18» y el botón dice «Preparando el R-18…» y queda deshabilitado, un segundo clic no envía otra petición y el archivo se guarda como `R018_999001_2026-2.xlsx`. Un Content-Disposition con «../R018 raro.xlsx» se reemplaza por el nombre por defecto, y `R018_999001_2026-2_PROVISIONAL.xlsx` se guarda tal cual. Con `desactualizada` verdadero no hay botón de descarga.

**Base**: ninguna tabla. `descargarR18DelCurso()` (`src/servicios/api.ts:564`), el patrón `NOMBRE_DEL_XLSX` (`:448`) y el botón con espera de `BotonDelR18`. BR-R18-36.

**Pantalla**: P12 «R-18 del curso», botón de descarga.

**Acceptance Scenarios** (`p12_entrada_y_estados.feature`, 7 escenarios con 13 casos, contados con un guion el 2026-12-15): la descarga prepara el libro y lo guarda con el nombre oficial; un nombre que no cumple el patrón se reemplaza por el nombre por defecto sin la marca de propuesta; el nombre con el sufijo provisional del Back se guarda tal cual; un error de la ruta 22 se escribe debajo del botón con el detail de la API; una respuesta que no es un libro de Excel no se entrega como archivo; P12 no ofrece la descarga cuando la ruta 22 no respondería 200; el error de una descarga no pasa al periodo siguiente.

---

### US-287: Humo con Playwright del R-18 oficial (Priority: P1)

Como Jefferson, quiero un humo de punta a punta que declare los R-17 de un curso de dos secciones, escriba y declare el análisis del curso y descargue el R-18 oficial, y que repita el flujo para un curso de una sección, para comprobar el flujo con la pantalla real antes de publicar.

**Why this priority**: Los humos actuales rompen con el cambio, porque `HUMO_017` recorre el botón del propuesto (`e2e/humo.spec.ts:266`) y `e2e/humo_r18.spec.ts:22` busca «Descargar el R-18 del curso (propuesta)». Es la única prueba que une P8, P12, las rutas 29 a 31 y el libro.

**Independent Test**: con `HUMO_022=1` sobre `scripts/api_local.sh` y la base desechable, la 901 de 999001 declara, P12 dice «1 de 2 secciones con R-17 listo.», la 902 declara, la coordinación escribe y declara el análisis del PI 5.1 y descarga `R018_999001_2026-2.xlsx` con la 901 en 2, 8, 10 y 0.8, la 902 en 4, 6, 10 y 0.6, el PI en 0.7 y D13 con «Luis Prueba Dos». Con una URL_FRONT que no es localhost, la guarda detiene el archivo antes de abrir el navegador.

**Base**: las tablas de V1_19, `abet.mejora_declaracion` y `abet.mejora_declaracion_pi`, sobre un clúster desechable con la API local y nunca en `localhost:5432`. `e2e/humo.spec.ts`, `e2e/humo_r18.spec.ts` y los ayudantes de `e2e/comun.ts`.

**Pantalla**: P8 y P12, a 375, 1100 y 1920 px.

**Acceptance Scenarios** (`humo_r18_oficial.feature`, 5 escenarios con 5 casos, todos `@playwright`): de los R-17 pendientes al análisis del curso declarado; el R-18 oficial de dos secciones trae las cifras y el análisis declarados; el curso de una sección descarga el R-18 con el análisis que declara la coordinación; P12 no desplaza la página a lo ancho ni mueve la cabecera en 375, 1100 y 1920 px; el humo no corre contra una dirección que no es localhost y no declara nada.

---

### US-301: Recuadro SIG-01-3-FI-R-17 en el R-17 (Priority: P2)

Como profesor o coordinación, quiero que el R-17 lleve junto al logotipo el mismo recuadro «Código / Fecha / Versión» que el R-18, con el código SIG-01-3-FI-R-17, para que los dos reportes del sistema se reconozcan como formatos del sistema de gestión de la Facultad en la misma versión.

**Why this priority**: Es un cambio de forma, sin datos ni permisos nuevos, pedido junto con la fecha nueva del R-18 (J-185). Su riesgo es el de US-273, porque Microsoft Excel ofrece reparar un dibujo mal formado y puede descartar el logotipo, y por eso entra con el corte 2 y una comprobación manual en Excel.

**Base**: ninguna tabla. `plantillas/R017_forma.xml` (nuevo), `abet_carga/forma_r18.py` y `abet_carga/r17.py`. BR-R17-17, J-185.

**Pantalla**: ninguna. El dibujo de la hoja «Cursos de Carrera» del R-17 de la ruta 7 y del .zip de la ruta 19.

**Acceptance Scenarios** (`r17_recuadro_sig.feature`, 3 escenarios con 3 casos): el R-17 de la sección 901 de 999002 trae el recuadro de la versión 3 junto a la cabecera; cada R-17 del .zip del curso trae el recuadro de la versión 3; Microsoft Excel de la Mac abre el R-17 sin pedir reparación y muestra el recuadro sin tapar la cabecera (`@manual_local`). Fuera del `.feature`, `tests/test_r17.py` comprueba que un fragmento sin `xdr:cNvPr` hace fallar la generación sin dejar el libro en la carpeta, y `tests/test_plantilla_r18.py` que los fragmentos del R-17 y del R-18 dicen la misma fecha y la misma versión.

---

### Edge Cases

- Una sección sin profesor asignado. Cuenta en el total con el motivo SIN_CARGA_PUBLICADA y bloquea el R-18, porque `secciones_visibles()` no exige fila de docente a la coordinación y la sección no se puede cargar. La carrera decide si una sección así se excluye con un motivo escrito (D-110).
- Una carga de siete PI. Su R-17 queda pendiente por SUPERA_PLANTILLA (`abet_carga/r17.py:293`), así que la ruta 22 responde el 409 de R-17 pendientes y nunca el 422 de más de seis PI.
- Dos cargas de seis PI o menos cuya unión mide siete PI. La ruta 22 responde 422 con «El curso mide 7 PI y el R-18 admite hasta 6.».
- Un curso de 45 secciones o más. La ruta 29 trae `bloqueo` MAS_DE_44_SECCIONES y la ruta 22 responde 422, sin libro truncado (J-175).
- Secciones con metas o niveles esperados distintos. El curso queda sin meta o sin logro del curso, la ruta 29 trae `bloqueo` REGLAS_DISTINTAS con el tipo nulo en cada PI y las rutas 22, 30 y 31 responden 409 hasta que la carrera iguale las reglas o se reemplace la carga (D-115).
- Cargas de dos carreras en el curso. La ruta 29 trae `bloqueo` CURSO_DE_VARIAS_CARRERAS y las rutas 22, 30 y 31 responden 409 con «El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18.» (BR-R18-07).
- Un PI sin calificados en el curso. No lleva fila en la ruta 29, en el borrador, en la declaración ni en los cuadros A y B, sus celdas F y H de «III_y_IV» quedan vacías y su bloque de la sección II deja vacío el total.
- Una sección sin calificados en un PI. Su fila del bloque dice 0 en F y en G, deja vacías H e I y no aparece en la ayuda de ese PI en P12.
- La meta del conjunto de reglas cambia después de declarar, aunque ningún tipo cambie. El análisis queda desactualizado, porque la foto guarda `meta_pct` y el libro mostraría otra meta.
- Una declaración del R-17 que llega mientras la coordinación declara el curso. El `SELECT … FOR UPDATE` sobre `abet.r18_borrador` y la lectura de la foto dentro de la misma transacción impiden un análisis vigente con una foto vieja.
- Un nivel esperado distinto de 3. F y G dejan de coincidir con los rótulos «1 y 2» y «3 y 4», y la Constancia anota el nivel esperado de ese PI.
- Una cuenta COORDINADOR sin nombre que declara. D13 queda vacía para firmar a mano en la firma de «III_y_IV», y el correo nunca reemplaza al nombre.
- Una coordinación de otra carrera que alcanza el curso por plan de estudios. Lee el curso en la ruta 29 con `puede_editar` falso y descarga el R-18 en la ruta 22, y recibe 403 en las rutas 30 y 31 (BR-ACCESO-27 y BR-ACCESO-28).
- Un texto de causa o de acción de 800 caracteres en seis PI. Cabe en su renglón de 120 puntos, debajo del tope de 409 de Excel.
- Un nombre propio escrito en el análisis del curso. No se detecta, como en el análisis por indicador (J-36), y P12 repite el aviso «No escriba nombres, códigos ni correos de estudiantes.».
- Microsoft Excel ofrece reparar el libro con la forma reinyectada. La forma pasa a texto en F2:J6 con borde y el escenario de US-273 se reescribe con fecha.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-140** La ruta 29 es `GET /api/r18?periodo=AAAA-C&asignatura=CODIGO` y responde en este orden 401 sin sesión, 403 con «Esta página es de la Coordinación.» (`app/permisos.py:48`) a quien no es una cuenta COORDINADOR activa, sin llamar a `permisos.secciones_visibles`, 422 con «El periodo no tiene la forma AAAA-C.» (`app/configuracion.py:27`) si el periodo falta o está mal formado, 422 con «La asignatura no tiene la forma de un código de 4 o 6 cifras.» (`app/configuracion.py:30`) y 409 con «Ninguna sección del curso está a su cargo en el periodo.» para un curso fuera del alcance y para uno sin secciones, con el mismo texto y sin cifras (J-106). No toma un periodo por omisión, y lee en una sola transacción REPEATABLE READ y READ ONLY.
- **FR-141** La respuesta 200 de la ruta 29 trae `periodo`, `asignatura`, `listo`, `faltan`, `total`, `una_seccion`, `bloqueo`, `secciones` (con `numero`, `listo` y `motivo` de cada una), `indicadores` (con `pi`, `tipo`, `calificados`, `logrados`, `logro_pct`, `meta_pct` y `semaforo`), `borrador`, `declaracion`, `desactualizada`, `puede_editar` y `tope_por_campo`. Trae además, por PI, lo que declaró cada sección en su declaración vigente, con su logro, su tipo, su causa, su acción y sus dos listas de categorías, y el catálogo de categorías de `abet_carga/categorias.py:28`. Los nombres de esas claves los fija `plan.md`, y ninguna clave lleva el nombre ni el correo de una persona.
- **FR-142** Las secciones del curso son las de `permisos.secciones_visibles()` (`app/permisos.py:134`) filtradas por la asignatura, como en la ruta 22. Cada sección lleva el `listo` y el `motivo` de `r17.disponibilidad()` (`abet_carga/r17.py:277-297`), con SIN_CARGA_PUBLICADA, SUPERA_PLANTILLA o DECLARACION_PENDIENTE. Una sección sin profesor ni carga cuenta en `total` como faltante (D-110). El curso está listo cuando `faltan` es 0 y `bloqueo` es nulo.
- **FR-143** `bloqueo` es nulo o uno de CURSO_DE_VARIAS_CARRERAS (cargas PUBLICADA de más de una carrera), REGLAS_DISTINTAS (la meta o el logro del curso quedan nulos por reglas distintas, `abet_carga/resultados.py:152` y `:164`) y MAS_DE_44_SECCIONES (más de 44 secciones). El tipo de cada PI es BUENA_PRACTICA con semáforo VERDE si `en_meta()` (`abet_carga/resultados.py:57`) es verdadero sobre el logro y la meta del curso, OPORTUNIDAD_MEJORA con ROJO si es falso, y nulo con REGLAS_DISTINTAS. No usa el corte rojo. Un PI sin calificados en el curso no lleva elemento en `indicadores`.
- **FR-144** `puede_editar` es verdadero solo si la cuenta escribe el análisis del curso según BR-ACCESO-27, el curso está listo.
- **FR-141 bis** (enmienda del 2026-12-11, K4) En la ruta 29, cada elemento de `borrador.indicadores` y de `declaracion.indicadores` trae `categorias_causa` y `categorias_accion` (listas, vacías si no hay) en todos los cursos. Las categorías no entran en la foto y no desactualizan la declaración (BR-R18-21).
- **FR-145** Enmienda del 2026-12-14 (J-172). Con una o más secciones, `declaracion` trae la declaración vigente del curso y es nula hasta que la coordinación declara por la ruta 31. `borrador`, `puede_editar` y `desactualizada` siguen las mismas reglas para todos los cursos. `una_seccion` indica si `total` es uno. El R-17 vigente de cada sección aporta su análisis a `indicadores[].secciones` y su referencia a la foto del curso.
- **FR-146** V1_19 crea `abet.r18_borrador` (una fila por curso y periodo, con `version` mayor o igual que 1, la hora y la cuenta del último guardado), `abet.r18_borrador_pi` (PI, tipo, causa y acción nulas de hasta 800 caracteres), `abet.r18_declaracion` (identidad, solo INSERT, `version_borrador`, `declarada_en` y `declarada_por`, con `uq_r18_declaracion_curso`) y `abet.r18_declaracion_pi` (tipo, causa y acción obligatorias y no en blanco, con la foto `logro_pct`, `meta_pct` y `semaforo`). Las tablas por PI copian los CHECK de V1_15, entre ellos el de texto sin los 29 blancos de `str.isspace()`, el de códigos y correos y la coherencia de tipo y semáforo de `db/migration/V1_15__mejora_borrador_y_declaracion.sql:79`, y llevan una FK de cada PI a `uq_plan_medicion` (`db/migration/V1_04__crear_plan_medicion.sql:17`). Ninguna tabla lleva estado, responsable ni plazo, y V1_19 no lleva categorías, que suma V1_19_1 (FR-146 bis). Los nombres de las restricciones son propuesta de `plan.md`.
- **FR-146 bis** (enmienda del 2026-12-11, J-173) V1_19_1 suma a `abet.r18_borrador_pi` y a `abet.r18_declaracion_pi` las columnas `categorias_causa` y `categorias_accion` (`text[] NOT NULL DEFAULT '{}'`, vacías en toda fila anterior) y tres restricciones copiadas de V1_17, `ck_r18_borrador_pi_categorias`, `ck_r18_declaracion_pi_categorias` (las dos listas pasan `abet.categorias_canonicas`) y `ck_r18_declaracion_pi_clasificacion` (las dos listas llenas o las dos vacías), con un comentario por columna. El borrador admite una sola lista llena. V1_19 no se edita, `abet_app` recibe INSERT y UPDATE por columna de las dos listas del borrador desde `crear_rol_app.sql` y los scripts que ordenan las migraciones con `sort` suman `-k3,3n` para que V1_19_1 vaya después de V1_19.
- **FR-147** V1_19 crea `abet.r18_declaracion_seccion` con `declaracion_id`, `periodo_id`, `asignatura_id`, `seccion_id`, `carga_id`, `carrera_id` y `mejora_declaracion_id` no nulo, clave primaria sobre la declaración y la sección, y cuatro FK compuestas hacia `uq_r18_declaracion_curso`, `uq_seccion_extendida` (`db/migration/V1_01__crear_organizacion.sql:63`), `uq_carga_seccion` (`db/migration/V1_07__crear_registro_cargas.sql:48`) y `uq_mejora_declaracion_carga` (`db/migration/V1_15__mejora_borrador_y_declaracion.sql:57`). Reescribe el `COMMENT ON COLUMN` de `acceso.usuario_autorizado.nombre` (`db/migration/V1_16__nombre_del_usuario.sql:31`) para decir que el nombre sale en D10 del R-17 y en D13 del R-18 oficial.
- **FR-148** La ruta 30 es `PUT /api/r18/borrador?periodo=&asignatura=`, con el cuerpo `{"version": n, "indicadores": [{"pi", "tipo", "causa", "accion", "categorias_causa", "categorias_accion"}]}` (las dos listas son opcionales desde la enmienda del 2026-12-11) y la versión 0 para el primer guardado. Responde 200 con la versión nueva y `actualizado_en` en hora de Lima, guarda los PI del cuerpo y vacía los que no viajan bajo la misma versión, y responde 409 con «Otra pestaña guardó un texto más reciente.» (`app/rutas/mejora.py:64`) y el borrador vigente ante una versión vieja, de modo que dos guardados simultáneos con la misma versión terminan en un 200 y un 409. Normaliza el texto con la regla de `app/rutas/mejora.py:183-199` (NFC, `\r\n` a `\n`, 800 caracteres medidos después de normalizar, sin caracteres de control salvo `\n` y `\t`, sin un número de 8 dígitos ni un correo). Rechaza con 422 un tipo distinto del que fija la meta del curso («El tipo de registro de cada indicador lo fija su semáforo.»), un PI fuera del plan («El indicador 3.1 no pertenece a este curso.»), un PI sin calificados, claves que la ruta no admite y un PI repetido, con los textos de `app/rutas/mejora.py:61-75`. Desde la enmienda del 2026-12-11 valida las listas como la ruta 15 (una lista que no es de textos responde la forma inesperada, una categoría fuera del catálogo `CATEGORIA_AJENA` y una repetida `CATEGORIA_REPETIDA`, sin repetir el valor), antes de los 409, y las guarda en el orden del catálogo. Un PI que viaja sin las claves queda con las listas vacías y los que no viajan se vacían con sus textos.
- **FR-149** Desde la enmienda del 2026-12-14 (J-172), las rutas 30 y 31 responden en este orden (enmienda del 2026-12-11, D1 y D7, porque la escritura repite el 403 de «El curso no está a su cargo.» dentro de su transacción, antes de leer el estado del curso, y la ruta 30 revisa el plan con los PI de la carrera de las cargas) 401 sin sesión, 403 si la cuenta no es COORDINADOR, 422 de la consulta (periodo ausente o mal formado y asignatura), 403 con «El curso no está a su cargo.» si la cuenta no escribe en el curso, 422 del cuerpo, 409 de R-17 pendientes, de reglas distintas o de varias carreras, 422 del contenido y 409 de la versión. En la ruta 30 el 422 de las categorías es parte del 422 del cuerpo y va antes de los 409. En la ruta 31 el 422 «Clasifique la causa y la acción de cada indicador con al menos una categoría.» (enmienda del 2026-12-11) va después de los dos 422 «Complete…», que el 409 de la versión separa, y antes de los 422 de texto y de cabida. El guardián va antes de leer el cuerpo (AD-23), así que un profesor recibe 403 aunque su cuerpo no sea JSON, y ninguna respuesta de error escribe en ningún periodo.
- **FR-150** La ruta 31 es `POST /api/r18/declaracion?periodo=&asignatura=` con el cuerpo `{"version": n}`. Dentro de una transacción REPEATABLE READ (`app/rutas/mejora.py:90`) bloquea `abet.r18_borrador` con `SELECT … FOR UPDATE`, como `_BORRADOR_PARA_DECLARAR` (`:145`), responde 409 con «El borrador cambió después de este guardado. Guarde otra vez antes de declarar.» (`:65`) si la versión no es la del borrador y 422 con «Complete la causa y la acción de cada indicador.» (`:68`) si un PI con calificados no tiene causa o acción. Con `EXIGIR_CLASIFICACION` en 1 exige al menos una categoría en cada lista de cada PI y en 0 las dos listas llenas o las dos vacías (`_revisar_clasificacion` de `app/rutas/mejora.py`, enmienda del 2026-12-11). Con todo en orden inserta una fila en `abet.r18_declaracion`, una por PI con calificados en `abet.r18_declaracion_pi` con las cifras del curso de ese momento, y una por sección en `abet.r18_declaracion_seccion` con la carga y la declaración vigente del R-17 leídas en la misma transacción. Responde 201 con `declarada_en` e `indicadores` (con `categorias_causa` y `categorias_accion`), sin el nombre ni el correo de quien declaró, y una declaración nueva no borra ni corrige las anteriores. Repite la transacción ante el SQLSTATE 40001 como las rutas 15 y 16.
  Enmienda del 2026-12-11 (corrección del PR 129, D3). Después de revisar los campos en blanco y de normalizar los textos, la ruta compone con `r17.componer_recuadros()` el recuadro de cada PI con calificados, el mismo que escribe el libro, y lo mide con `cabe_en_el_renglon()` de `abet_carga/r18.py`. Un recuadro cabe si sus líneas, a 15 puntos cada una y con la del rótulo del PI, no pasan de 409 puntos, esto es, hasta 27 líneas. Si el de algún PI no cabe, responde 422 con «El análisis del PI {pi} no cabe en su renglón del R-18, porque cada salto de línea ocupa un renglón. Acorte su causa o su acción.», con el primer PI que no cabe en el orden del plan, y no guarda ninguna fila. La ruta 30 no mide, como la ruta 15.
- **FR-151** Toda violación de un CHECK `ck_r18_*` que la API deja pasar sale como 422 y nunca como 500, con la extensión del mapeo que hoy hace `_violacion()` (`app/rutas/mejora.py:436-449`), que relanza toda restricción que no conoce, y con `ck_r18_borrador_pi_categorias` como `CATEGORIA_AJENA` y `ck_r18_declaracion_pi_categorias` y `ck_r18_declaracion_pi_clasificacion` como `SIN_CLASIFICAR` (enmienda del 2026-12-11). La línea de falla de `abet.api` usa `registrar_falla()` (`app/configuracion.py:192-197`) con los eventos `borrador_r18_rechazado` y `declaracion_r18_rechazada` y lleva solo el tipo de la falla, el SQLSTATE y la restricción, sin el texto.
- **FR-152** Escribe el análisis del curso solo una cuenta COORDINADOR activa con una fila de asignatura del curso en el periodo en `acceso.coordinacion_alcance`. Una fila de carrera, sea la de la carrera de las cargas o la de otra carrera que alcanza el curso por plan de estudios (`app/permisos.py:66-72`), lee el curso y no lo firma. La función vive en `app/permisos.py` (nombre en `plan.md`) y la usan las rutas 29, 30 y 31 (BR-ACCESO-27, J-170, J-191).
  Enmienda del 2026-12-15 (J-191). Antes también escribía una fila de carrera cuya carrera era la de las cargas PUBLICADA del curso. Cada coordinación de curso hace su R-18 con el consolidado de sus secciones, y la coordinación de la carrera lo ve para otros fines.
- **FR-153** Una sola función de vigencia alimenta `desactualizada` de la ruta 29 y el 409 de la ruta 22. La declaración vigente del curso (la de mayor id) queda desactualizada si una sección tiene otra carga vigente, si la declaración vigente del R-17 de una sección es otra, si aparece una sección sin fila en la foto, si el conjunto de PI con calificados del curso difiere de las filas de `abet.r18_declaracion_pi`, o si el logro, la meta o el semáforo del curso de un PI difieren de su foto (un logro distinto basta aunque la meta y el semáforo sigan iguales, escenario del 2026-12-11, D6). Un borrador del R-17 guardado sin declarar no cambia la vigencia, una declaración nueva del curso la restablece, y una sección con el R-17 incompleto manda sobre ella, porque el curso deja de estar listo.
- **FR-154** La ruta 22 conserva `GET /api/resumen-curso/r18.xlsx` (`app/rutas/resumen_curso.py:186`) y responde en este orden 401, 403, 422 del periodo, 422 de la asignatura, 409 «Ninguna sección del curso está a su cargo en el periodo.», 409 de varias carreras, 409 «Las secciones del curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas.», 409 «Faltan R-17 del curso en el periodo (completos N de M). El R-18 se arma cuando todos están completos.», 409 «Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.» y 409 «El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.», y después los 422 de más de 44 secciones (FR-164) y de más de seis PI (FR-165). Responde 200 solo cuando la ruta 29 diría `listo` verdadero, con `declaracion` y `desactualizada` falso, con el tipo XLSX, `Content-Disposition: attachment; filename="R018_{asignatura}_{periodo}[_PROVISIONAL].xlsx"`, `Cache-Control: no-store` y `X-Content-Type-Options: nosniff`. Un 409 o un 422 no trae Content-Disposition y la ruta no escribe nada.
- **FR-155** Cada descarga entregada deja una línea WARNING en `abet.api` con `evento=descarga_r18`, la hora de Lima, `usuario_id`, periodo, asignatura, `incluidas`, `omitidas` y el campo nuevo `analisis`, igual a `curso`. La línea no lleva correos, nombres ni textos, y un 409 no la deja.
- **FR-156** El R-18 propuesto se retira. `abet_carga/r18.py` deja las hojas «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora» y «Síntesis por PI», la marca de propuesta y sus constantes, y la ruta 22 reemplaza `SIN_R18_LISTO` (`app/rutas/resumen_curso.py:84`) y el texto de `:85`. Ningún detail de la ruta 22 contiene «carga publicada», «propuesto» ni «PROPUESTA», y el libro no trae esas hojas ni la hoja «Información por asignatura ».
- **FR-157** `db/plataforma/neon/crear_rol_app.sql` da a `abet_app` SELECT de las cinco tablas nuevas, INSERT y UPDATE por nombre de columna de `abet.r18_borrador` y `abet.r18_borrador_pi`, INSERT de `abet.r18_declaracion`, `abet.r18_declaracion_pi` y `abet.r18_declaracion_seccion`, el uso de la secuencia de identidad y ningún UPDATE, DELETE ni TRUNCATE sobre las tablas de declaración. Amplía sus cadenas exactas de comprobación (`:204-240`), se detiene sin dejar cambios si sobra o falta un permiso, y en una base anterior a V1_19 conserva los permisos de hoy.
- **FR-158** Q26 de `db/pruebas/pruebas.sql` lista toda fila de las tablas de V1_19 que la aplicación nunca deja, con la tabla, el `periodo_id`, el `asignatura_id` y un motivo, nunca un texto de la causa ni de la acción. Tiene su caso en la transacción que se deshace, entra en la suma de ceros y se repite igual en `db/plataforma/neon/controles_neon.sql` con una guardia que la omite si V1_19 no está aplicada, como Q23 con V1_17. `controles_neon.sql` lo corre `abet_respaldo`. La forma exacta de sus columnas la fija `plan.md`.
- **FR-159** `plantillas/R018_oficial.xlsx` trae solo las hojas «I_y_II» y «III_y_IV», visibles y en ese orden, sin la hoja «Información por asignatura » ni la oculta «Indicadores por curso», sin tablas, sin el nombre definido «Asignatura», con las áreas de impresión como únicos nombres definidos y sin partes bajo `xl/externalLinks/`, `xl/persons/`, `xl/printerSettings/`, `xl/media/` ni `xl/drawings/`, sin comentarios, `vmlDrawing` ni `xl/calcChain.xml`. Las celdas de dato quedan vacías y sin fórmulas, D14 pierde el formato `mm-dd-yy`, `docProps/core.xml` dice «ABET_SIS_MED» como creador y último autor con la fecha fija del vaciado, `docProps/app.xml` no trae Company, `xl/workbook.xml` no trae absPath ni revisionPtr y todas las partes llevan la fecha 1980-01-01. El vaciado corre una vez fuera del repositorio con un guion que no se versiona y se detiene si la huella SHA-256 de la copia del adjunto no es la que anota `plantillas/README.md`, que fija además la lista cerrada de partes y de rótulos. `tests/test_plantilla_r18.py` falla y nombra la celda ante cualquier alteración.
- **FR-160** `scripts/preflight.sh` suma una segunda constante de plantilla para `plantillas/R018_oficial.xlsx` junto a `PLANTILLA_R17` (`:71`), su regla 1 admite las dos rutas exactas y rechaza cualquier otra planilla (`:252`), su regla 2 revisa la plantilla del R-18 y falla con un número de 8 dígitos que no empieza con 99 o con un correo, y `scripts/probar_preflight.sh` prueba cada caso. `.gitignore` suma la excepción de la ruta exacta junto a la de `:21`.
- **FR-161** El libro entregado lleva en «I_y_II» una sola imagen, la de `plantillas/R017_logotipo.png` (los mismos 176 por 173 píxeles que el adjunto), anclada de la columna B, fila 1, a la columna C, fila 5, con el precedente de `_logotipo()` (`abet_carga/r17.py:560`). Las demás hojas no llevan imágenes.
- **FR-162** Las cuatro hojas del libro llevan valores y nunca fórmulas (BR-R17-04), todo texto pasa por `celdas.escribir()` (`abet_carga/celdas.py:27`) y sale como texto aunque empiece por «=», «+», «-» o «@», y una cifra nula queda como celda vacía y nunca como 0 (D-73). La cabecera de «I_y_II» lleva B7 «Carrera de {nombre de la carrera}», D11 el código como texto, D12 el nombre de la asignatura y H14 el periodo, y ninguna celda dice «Industrial».
- **FR-163** La sección I lleva una fila por PI con calificados en el orden de SO y PI, con el número del PI en B, su descripción en C, el instrumento en E y la descripción del instrumento en G, y G queda vacía si el plan no la registra. El alto de cada fila sigue AD-348 con el ancho de C:D, E:F y G:I y toma el mayor.
- **FR-164** La sección II lleva un bloque por PI con una fila por sección, ordenadas por número de sección, con el número en B, los calificados menos los logrados en F, los logrados en G, los calificados en H y el logro sobre calificados de la sección en I (`pct_logro_sobre_calificados`), con formato «0.0%». La fila del porcentaje del PI lleva en F el logro sobre calificados del curso, con formato «0.00%», que coincide con la ruta 20, y cada I coincide con la E24 del R-17 de esa carga. Todo sale de `cifras_del_curso()`. Una sección sin calificados deja H e I vacías. Un bloque admite 44 secciones sin insertar filas, y un curso de 45 o más responde 422 en la ruta 22 con «El curso tiene 45 secciones y el R-18 admite hasta 44.» (texto propuesto) sin entregar un libro truncado (J-175).
- **FR-165** El libro amplía la plantilla hasta seis PI. Con seis, la sección I ocupa las filas 19 a 24, el título II pasa a B26, el bloque k empieza en la fila 28 más 49 por k, las filas del porcentaje son la 74, la 123, la 172, la 221, la 270 y la 319, «III_y_IV» lleva los PI en las filas 7 a 12 y cada fila de sección conserva B:E combinadas. Con un PI, la fila 20 y las filas 73 a 119 de «I_y_II» y la fila 8 de «III_y_IV» quedan ocultas, vacías y con el formato de la plantilla. Con dos, la geometría es la del adjunto. El área de impresión se recalcula para incluir el último total y la firma. Un curso cuya unión de PI pasa de seis responde 422 con «El curso mide 7 PI y el R-18 admite hasta 6.» (texto propuesto).
- **FR-166** «III_y_IV» lleva por PI su número en B, su descripción en C, el instrumento en D, la descripción del instrumento en E, el logro del curso en F con formato «0.0%», la meta del conjunto de reglas en G con formato «0%» y el «Plan de acción» en H. H dice «¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas.» si `en_meta()` es verdadero, con «mayor o igual», y el texto literal de la plantilla con «Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura» si es falso (D-112). Un PI sin calificados deja F y H vacías. B10 copia literal la instrucción de la plantilla con «menor a 80%», y los rótulos de los cuadros A y B copian los de la plantilla.
- **FR-167** El cuadro A y el cuadro B llevan un renglón por PI con fila en el análisis, cada uno una fila combinada de B a J con ajuste de texto y alineación arriba, que dice «PI {pi} · {Oportunidad de mejora o Buena práctica}» y debajo la causa (cuadro A) o la acción (cuadro B). El tipo sale del logro del curso y no del que declaró una sección. Los textos son los de `abet.r18_declaracion_pi` para todos los cursos. El alto de cada fila es 15 puntos por línea (`abet_carga/r17.py:146`), con unos 132 caracteres por línea (el 90 % de un ancho de unos 147,5) más la línea del rótulo, sin el descuento de 30 puntos de `alto_de_fila_final()` (`abet_carga/r17.py:624`), y ninguna fila pasa de 409 puntos (`:147`). La firma «Firma del Coordinador de Asignatura» se desplaza debajo del cuadro B, sin firma ni imagen.
- **FR-168** (P2) `abet_carga/r18.py` reinyecta al final, en `xl/drawings/drawing1.xml`, el `xdr:twoCellAnchor` de la forma desde un fragmento XML versionado junto a la plantilla, que trae solo «Código: SIG-01-3-FI-R-18», «Fecha: 10/062025» y «Versión: N° 2», anclado de F2 a J6 de «I_y_II». La errata se copia literal (D-114). El zip no repite partes, `[Content_Types].xml` declara el dibujo una vez, el dibujo trae una imagen y una forma y openpyxl vuelve a abrir el libro. Una tarea manual comprueba que Microsoft Excel de la Mac lo abre sin ofrecer reparación, y si la ofrece, la forma pasa a texto en F2:J6 con borde. Desde el 2026-12-11 (J-185) los renglones son «Código: SIG-01-3-FI-R-18», «Fecha: 11/12/2026» y «Versión: N° 3», y ninguna parte del libro trae la errata ni la versión 2.
- **FR-169** Si la columna `provisional` del curso es verdadera (algún conjunto de reglas sin aprobar o con menos de tres parámetros DEFINIDOS), B8:I8 de «I_y_II» se combina con la franja del estilo del R-17 (`abet_carga/r17.py:639`) y dice «R-18 PROVISIONAL. Las reglas de la carrera aún no están aprobadas.» o «R-18 PROVISIONAL. Las reglas de la carrera están aprobadas, pero no definen todos los parámetros que usa el R-18.» (textos propuestos), el nombre termina en `_PROVISIONAL` y el título del libro es «R-18 {codigo} {periodo} PROVISIONAL». Sin provisional, la fila 8 queda vacía y sin combinar y el título es «R-18 {codigo} {periodo}». El nombre solo lleva cifras, guiones, guiones bajos, «R018», «_PROVISIONAL» y «.xlsx».
- **FR-170** La tercera hoja es «Resumen por categorías». Trae por PI con calificados, en el orden de SO y PI, el cuadro «Conteo por categoría del PI {pi}» con las filas «Oportunidad de mejora · Causas», «Oportunidad de mejora · Acciones», «Buena práctica · Causas» y «Buena práctica · Acciones» y las columnas Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos», con la nota de que un texto con varias categorías cuenta una vez en cada una y una sola vez en «Textos». Después lista los textos, una fila por texto, con Sección, Tipo, Campo, Categorías unidas por «; » o «Sin clasificar» y Texto, ordenados por tipo, campo y sección. Los conteos leen solo la declaración vigente del R-17 de cada sección, nunca un borrador. Desde la enmienda del 2026-12-11, cada PI trae después de las filas de las secciones dos filas con «Curso» en la columna Sección (causa y luego acción), con el tipo, las categorías (o «Sin clasificar») y el texto de la declaración vigente del curso, que no entran en los conteos. Un PI sin textos dice «Sin textos declarados en este indicador.». La hoja nombra a cada sección por su número, sin profesor ni quien declaró.
- **FR-171** La última hoja es «Constancia». Trae «Documento» con «Constancia del R-18», el periodo, la asignatura con su código y su nombre, el origen «R-17 de la carga publicada de cada sección», la versión de la API del archivo `VERSION`, «Carácter del R-18» con OFICIAL o PROVISIONAL, y una fila por sección con Sección, Carga, Carrera, Conjunto de reglas con su estado y Declaración del R-17. Trae «Análisis del curso» con el número de la declaración del R-18, «Declarado por» con «Coordinación del curso» y «Declarado el (hora de Lima)». Anota el nivel esperado de cada PI que no usa el 3 y explica que F y G no son entonces los niveles 1 y 2 ni 3 y 4. Cierra con «Los números de este R-18 los calcula el sistema desde las cargas registradas, no desde fórmulas.». Los textos marcados como propuesta en los `.feature` pasan por `specs/020-textos-sin-ia/textos.md`.
- **FR-172** D13 de «I_y_II» lleva el nombre de la cuenta que declara el análisis del curso o queda vacía. D14 guarda el día de esa declaración en hora de Lima con formato `dd/mm/yyyy` (D-113, J-174, enmienda del 2026-12-14).
- **FR-173** Ningún nodo de texto ni atributo de texto libre de ninguna parte del zip contiene un número de 8 dígitos seguidos ni algo con forma de correo, con el método de `tests/test_plantilla_r17.py` que deja fuera los colores y los anchos. `docProps/core.xml` dice «ABET_SIS_MED» como creador y último autor y lleva la hora de la generación en UTC, `docProps/app.xml` no trae Company, `xl/workbook.xml` no trae absPath ni revisionPtr, y el libro no trae relaciones externas, el nombre «Asignatura», hojas ocultas ni comentarios. El único nombre de persona del libro está en D13 de «I_y_II».
- **FR-174** P8 cambia el botón «Descargar el R-18 del curso (propuesta)» y su aviso por un solo botón secundario «Ver el R-18 del curso», que aparece con un solo curso y un solo periodo a la vista (`src/pantallas/ResumenCurso.tsx:82`), lleva a `#/r18?asignatura={codigo}` con el periodo de la cabecera y no llama a las rutas 22 ni 29 mientras no se pulsa. Se alcanza con la tecla Tab, con el foco visible, y abre P12 con Enter. Un profesor que escribe la dirección de P12 llega a «Mis secciones» sin pedir la ruta 29. El MASTER.md retira la regla que fija la palabra «propuesta» (`design-system/abet-ulima/MASTER.md:96`, `:98` y `:205`) y suma las piezas de P12 antes del código.
- **FR-175** P12 «R-18 del curso» es una columna de `max-w-3xl` centrada, como P1 a P7 y P11 desde la 021 (enmienda del 2026-12-11, J-162; antes decía «pegada a la izquierda», `design-system/abet-ulima/MASTER.md:193`), sin desplazamiento horizontal a 375 px y sin mover el logo, el menú ni el título al llegar desde otra pantalla. Mientras la ruta 29 no responde muestra «Cargando el R-18 del curso» con el componente Espera (`role="status"`). Con R-17 pendientes muestra «N de M secciones con R-17 listo.» con la función de P7 (`src/pantallas/Avance.tsx:77-78`), o «Ninguna sección del curso tiene R-17 listo.» si ninguna lo está, y cada sección que falta con el texto de su motivo del mapa de P7 (`:53-57`), sin campos ni botones de declarar o descargar. Con `bloqueo` REGLAS_DISTINTAS muestra «Las secciones del curso tienen reglas distintas de meta o de nivel esperado. Iguálelas para armar el R-18.» (texto propuesto). Un 409 o un 422 de la ruta 29 se muestra con su detail en un mensaje `role="alert"`, sin secciones ni cifras. Un cambio de periodo en la cabecera pide la ruta 29 del periodo nuevo y no muestra el anterior mientras espera.
- **FR-176** P12 de un curso de una sección reutiliza los estados de edición, lectura y vigencia del análisis del curso. Muestra «1 de 1 sección con R-17 listo.» cuando corresponde y habilita la descarga según FR-181 (enmienda del 2026-12-14).
- **FR-177** Con todos los R-17 listos, cada PI de P12 muestra su logro del curso, su meta y su tipo, y un bloque de ayuda con una fila por sección con calificados en ese PI, con su logro, su tipo, su causa y su acción con insignias de categoría de nombre escrito, y dos conteos (causas y acciones) con una fila por categoría y «Sin clasificar», y las columnas «Buena práctica», «Oportunidad de mejora» y «Total». Sin el catálogo en la respuesta, la ayuda muestra los textos sin insignias ni conteos.
- **FR-178** Con `puede_editar` verdadero, cada PI de P12 lleva los campos de causa y acción con los rótulos de su tipo (`src/servicios/mejora.ts:60`), el contador «N de 800 caracteres», el aviso «No escriba nombres, códigos ni correos de estudiantes.» y, desde la enmienda del 2026-12-11, las casillas de las cuatro categorías de la causa y de la acción como en P4 (el detalle es del Front). El borrador se guarda solo tras la pausa de 2500 ms, a lo sumo a los 15 s y al salir del campo, con la región de guardado presente y vacía desde el primer dibujo, «Guardando…» y «Borrador guardado a las hh:mm». Un 409 de otra pestaña ofrece «Usar el texto guardado» y «Conservar el texto de esta pantalla», un 422 se muestra con su detail y conserva el texto, un texto de más de 800 caracteres se marca con `aria-invalid` y en negrita sin depender del color y no se envía, y una falta de respuesta dice «No se pudo guardar el borrador. Su texto sigue en pantalla.». Un cambio de periodo guarda antes lo pendiente en el periodo y el curso de origen. Con `puede_editar` falso no hay campos ni botones de escritura, y en un curso listo de varias secciones P12 lo dice con «Solo la coordinación del curso escribe este análisis.» (texto propuesto; antes del 2026-12-15, J-191, decía «Solo la coordinación de la asignatura o la de la carrera del curso escribe este análisis.»). Campo, Insignia y el guardado con versión se extraen de `src/componentes/AnalisisPorIndicador.tsx` a `src/componentes/analisis/` y P4 sigue igual (J-176).
- **FR-179** «Guardar declaración» queda deshabilitado mientras un PI no tenga causa y acción con texto distinto de blancos, sin pintar error antes de que la persona lo intente. Al pulsarlo, P12 envía primero el guardado pendiente y después la ruta 31 con la versión, y con el 201 muestra «Declarado el dd/mm/aaaa hh:mm» en hora de Lima, sin decir quién declaró. Un cambio guardado después de declarar muestra «Tiene cambios sin declarar. El R-18 sale con la declaración anterior hasta que pulse Guardar declaración.» (texto propuesto), y una declaración nueva reemplaza la hora en pantalla. Un 422 se muestra tal cual, un 409 de versión ofrece las dos opciones y no declara, y una falta de respuesta dice «El servicio no respondió. Intente de nuevo.».
- **FR-180** Con `desactualizada` verdadero y el curso listo, P12 muestra «El análisis del curso quedó desactualizado. Revise los textos y declárelo de nuevo.» (texto propuesto) en un aviso `role="status"`, los textos del borrador en sus campos, la ayuda con lo que declara hoy cada sección y «Guardar declaración» habilitado, sin el botón de descarga. El aviso no nombra la causa. Con una sección pendiente manda el estado de pendientes.
- **FR-181** «Descargar el R-18» aparece solo cuando la ruta 22 respondería 200, es decir, con el curso listo, sin `bloqueo`, con la declaración del curso vigente. Al pulsarlo dice «Preparando el R-18…», queda deshabilitado, escribe ese texto en una región `role="status"` presente desde el primer dibujo y no envía una segunda petición. Guarda el archivo con el nombre de Content-Disposition si cumple `NOMBRE_DEL_XLSX` (`src/servicios/api.ts:448`) y si no con `R018_{codigo}_{periodo}.xlsx`, en lugar del nombre de `:576`. Un 409 o un 403 se escribe debajo del botón con su detail en `role="alert"`, una respuesta que no es un libro de Excel dice «El servicio no respondió. Intente de nuevo.», y el error no pasa al periodo siguiente.
- **FR-182** El humo con Playwright corre solo con `HUMO_022=1` sobre `scripts/api_local.sh` con la base desechable, nunca contra Preview, Production ni `localhost:5432`, y la guarda de localhost lo detiene antes de abrir el navegador sin repetir el valor de URL_FRONT. Recorre un curso de dos secciones desde los R-17 pendientes hasta la descarga y un curso de una sección hasta la descarga, lee el libro por sus rótulos con los ayudantes de `e2e/comun.ts` y mide el ancho estable de P12 a 375, 1100 y 1920 px. La base local con 999001, 999002, sus cuentas y sus exports inventados es una tarea, y `HUMO_017` y `e2e/humo_r18.spec.ts` se reapuntan al R-18 oficial.
- **FR-183** Cada texto nuevo del Back y del Front que los `.feature` marcan como propuesta entra a `specs/020-textos-sin-ia/textos.md` antes de su código, y los textos que ya existen se reutilizan con su archivo y su línea.
- **FR-184** El contrato del Front suma la sección 22 con las rutas 29 a 31, sus claves, sus errores y el cambio de la ruta 22, y las filas 29 a 31 de su tabla, antes del código.
- **FR-185** Las specs 016, 017 y 020, `specs/features/r18/r18.spec.md` y `specs/features/acceso/acceso.spec.md` reciben su enmienda fechada antes del código, con los pasos retirados de sus `.feature` en comentarios fechados y sus pruebas reemplazadas. `tests/aceptacion/pasos/test_lectura_gherkin_es.py` cambia sus conteos de la 016 (hoy 69 y 80, `:1198`) y de la 017 (hoy 106 y 118, `:1249`) a las cifras que dejen las enmiendas, y la matriz de cumplimiento sigue en verde. La guarda de frases retiradas de `tests/test_frases_retiradas.py` suma las frases completas del R-18 propuesto si la tabla de la spec 020 lo admite.
- **FR-186** V1_19 y `crear_rol_app.sql` se aplican en develop y en la rama principal de Neon desde el Windows, con respaldo previo y controles después, antes de publicar el Back. Después sale el Back, con los humos del R-18 adaptados, y al final el Front, con una versión que sigue a la de so-y-competencias. El Front se construye con `develop` al día después de las fusiones de la 021 y de so-y-competencias (J-176).
- **FR-187** Ningún código de estudiante fuera de 99000000 a 99999999, correo fuera de `example.invalid`, nombre real ni texto de un profesor entra a git, a un registro o a una salida. Un barrido de `specs/022-r18-oficial` y de las pruebas de la 022 lo comprueba, sin una lista de nombres reales, y el adjunto vive fuera del repositorio.
- **FR-224** V1_21 (`db/migration/V1_21__un_coordinador_por_curso.sql`) crea el índice único parcial `uq_coordinacion_alcance_curso` sobre `acceso.coordinacion_alcance (asignatura_id, periodo_id)` para las filas de asignatura, no toca datos y, si la base ya tiene un curso con dos coordinaciones en un periodo, se detiene sin crearlo y nombra el `asignatura_id` y el `periodo_id` sin correos. `db/herramientas/registrar_coordinacion.py` sale con 1 sin escribir, en seco y con `--aplicar`, cuando otra cuenta ya tiene el curso en el periodo, y la escritura lo revisa otra vez en su transacción. Si otra escritura confirma el curso después de esa revisión, el 23505 del índice deshace la transacción entera y el guion sale también con 1 y el mismo aviso. Los rechazos de forma de `--asignatura`, `--periodo` y `--carrera` nombran el valor recibido solo si tiene forma de código, así que un correo escrito por error no se repite. Las semillas `humo_022_inventado.sql`, `historico_quimica_inventado.sql` y `quimica_2026_1_inventado.sql` y los ayudantes de prueba que dan un curso usan `ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance`, así que el choque con otra cuenta falla en vez de pasar en silencio. V1_21 se aplica en develop y en la rama principal de Neon desde el Windows, con respaldo previo, antes de publicar el Back 0.16.0 (J-192, US-70 y US-72 de la spec 008).
- **FR-210** (P2) `abet_carga/r17.py` guarda el R-17 en memoria y reinyecta, con `abet_carga/forma_r18.py`, la forma de `plantillas/R017_forma.xml` en el dibujo de «Cursos de Carrera», con «Código: SIG-01-3-FI-R-17», «Fecha: 11/12/2026» y «Versión: N° 3», anclada de H1 a I4. El archivo se escribe solo si la reinyección termina bien, la hoja «Constancia» sigue sin dibujo y los fragmentos del R-17 y del R-18 dicen la misma fecha y la misma versión (US-301, J-185).

### Reglas de las specs vivas (propuestas)

- **BR-R18-16**: La ruta 29 dice si el curso está listo, con sus secciones, sus motivos, su bloqueo y el tipo de cada PI por la meta del curso (US-260, D-110, D-115, J-175).
- **BR-R18-17**: Todo curso requiere su propia declaración de R-18, con una foto de sus R-17 vigentes (US-261, J-172).
- **BR-R18-18**: V1_19 guarda el borrador, la declaración y la foto del análisis del curso con la clave del curso, las restricciones de V1_15 y, desde V1_19_1 (enmienda del 2026-12-11), con las dos listas de categorías y sus tres restricciones copiadas de V1_17 (US-262, J-173).
- **BR-R18-19**: La ruta 30 guarda el borrador del análisis del curso con versión, normalización y 422 en lugar de 500 (US-263).
- **BR-R18-20**: La ruta 31 declara el análisis del curso de solo INSERT y toma la foto dentro de su transacción con `SELECT … FOR UPDATE` (US-264).
- **BR-R18-21**: El análisis del curso queda desactualizado cuando cambian la carga o la declaración vigente de una sección, el conjunto de PI con calificados, o el logro o la meta del curso (US-266).
- **BR-R18-22**: La ruta 22 entrega el R-18 oficial solo con todos los R-17 completos y el análisis vigente, con sus 409 y 422 y la línea de registro con `analisis` (US-267, J-171).
- **BR-R18-23**: `abet_app` escribe el análisis del curso sin DELETE ni corrección de lo declarado, y Q26 vigila las tablas de V1_19 en la suite y en Neon (US-268).
- **BR-R18-24**: La plantilla oficial vaciada vive en una ruta exacta que el preflight y `.gitignore` admiten, con su origen en `plantillas/README.md` y el logotipo del R-17 (US-269, D-111).
- **BR-R18-25**: La cabecera y las secciones I y II llevan las cifras del sistema como valores, y un curso de más de 44 secciones responde 422 (US-270, J-175).
- **BR-R18-26**: El libro amplía la plantilla hasta seis PI, y más de seis PI en el curso responde 422 (US-271).
- **BR-R18-27**: La sección III lleva la meta del conjunto de reglas, el «Plan de acción» literal con el umbral de `en_meta()` y un renglón por PI en los cuadros A y B (US-272, D-112).
- **BR-R18-28**: La forma «Código: SIG-01-3-FI-R-18» se reinyecta desde un fragmento versionado y se copia con su errata (US-273, D-114). Desde el 2026-12-11 dice «Fecha: 11/12/2026» y «Versión: N° 3», sin la errata (J-185 cierra D-114).
- **BR-R17-17**: El R-17 lleva el recuadro «Código: SIG-01-3-FI-R-17» con la fecha y la versión del R-18, reinyectado desde un fragmento versionado de H1 a I4 de «Cursos de Carrera» (US-301, J-185).
- **BR-R18-29**: La franja PROVISIONAL, el nombre `R018_{codigo}_{periodo}[_PROVISIONAL].xlsx` y el título dicen el carácter del R-18 (US-274).
- **BR-R18-30**: «Resumen por categorías» va tercera, cuenta y lista lo que declaró cada sección con BR-R18-12 y BR-R18-14 y, desde la enmienda del 2026-12-11, lista el análisis del curso en dos filas «Curso» sin contarlo (US-275, J-118, J-173).
- **BR-R18-31**: La Constancia del R-18 oficial dice el origen, el carácter, el R-17 que cubre cada sección y el análisis del curso, y reemplaza a BR-R18-06 (US-276).
- **BR-R18-32**: «Coordinador:» y «Fecha:» corresponden a la declaración del curso, con fecha `dd/mm/yyyy` en hora de Lima (US-277, D-113, J-174).
- **BR-R18-33**: El libro no lleva códigos ni correos en ninguna parte del zip, y el único nombre de persona está en D13 (US-278).
- **BR-R18-34**: P8 lleva a P12, y P12 dice cuántos R-17 faltan y muestra el análisis del curso sin nombres (US-279, US-280, US-281).
- **BR-R18-35**: P12 muestra la ayuda por sección con categorías y conteos, escribe y clasifica el análisis por PI con guardado automático, declara sin nombres y avisa del análisis desactualizado (US-282 a US-285, J-176).
- **BR-R18-36**: P12 descarga el R-18 oficial solo cuando la ruta 22 lo entregaría, con el nombre por defecto sin `_PROPUESTA` (US-286).
- **Sin regla viva propia.** US-287 (humo local) no lleva una BR, porque es una herramienta de prueba que FR-182 y SC-127 fijan y que no cambia el comportamiento del sistema.
- **BR-ACCESO-27**: Escribe el análisis del curso solo la cuenta COORDINADOR activa con fila de asignatura del curso en el periodo, y una coordinación de carrera, también la de sus cargas, lo lee sin firmarlo (US-265, J-170, J-191).
- **BR-ACCESO-28**: Las rutas 29 y 22 atienden a toda cuenta COORDINADOR activa con secciones del curso a la vista, con el mismo 409 para un curso ajeno y uno sin secciones, y el profesor recibe 403 sin que la API lea secciones (US-260, US-267, J-106).
- **Cambio del 2026-12-10 de BR-ACCESO-15 (spec 022, J-174)**. El nombre del usuario sale en D10 del R-17 y además en D13 de «I_y_II» del R-18 oficial, y en ningún otro lugar del libro, de la pantalla ni del registro. El `COMMENT ON COLUMN` de V1_19 lo repite.

Enmiendas fechadas de las reglas del R-18 propuesto (cambio del 2026-12-10, spec 022, J-171). Cada una conserva su texto y suma la marca fechada.

| Regla | Destino | Qué queda |
| --- | --- | --- |
| BR-R18-01 | Se enmienda | La ruta 22 sigue solo para la coordinación, con el orden de FR-154, los 409 nuevos, el nombre sin `_PROPUESTA` y el campo `analisis` del registro (BR-R18-22) |
| BR-R18-02 | Se retira | Las hojas del propuesto y su marca dejan el libro (BR-R18-24 y BR-R18-30) |
| BR-R18-03 | Se enmienda | Las cifras siguen saliendo de `cifras_del_curso()` y coinciden con la ruta 20, en las hojas oficiales (BR-R18-25) y no en «Indicadores del curso» ni «Por sección» |
| BR-R18-04 | Se retira | «Acciones de mejora» deja el libro, y la regla de leer solo la declaración vigente pasa a BR-R18-30 |
| BR-R18-05 | Se enmienda | El libro sigue sin personas y con todo texto como texto, salvo el nombre de D13 (BR-R18-32 y BR-R18-33) |
| BR-R18-06 | Se retira | La reemplaza BR-R18-31, sin motivos de omisión |
| BR-R18-07 | Se enmienda | Sigue el 409 de varias carreras, con el texto «…, y el sistema no las mezcla en un R-18.» y el mismo bloqueo en la ruta 29 y en las rutas 30 y 31 |
| BR-R18-08 | Se retira | «Acciones de mejora» deja el libro |
| BR-R18-09 | Se retira | «Síntesis por PI» deja el libro |
| BR-R18-10 | Se retira | La reemplaza BR-R18-27, con el texto literal de la plantilla (D-112, que enmienda D-79) |
| BR-R18-11 | Se retira | Los cuadros A y B llevan el análisis declarado (BR-R18-27) |
| BR-R18-12 | Sigue viva | Rige los conteos de «Resumen por categorías» |
| BR-R18-13 | Se retira | La hoja nueva no trae cobertura ni totales del curso |
| BR-R18-14 | Sigue viva | Rige los textos de «Resumen por categorías» |
| BR-R18-15 | Se enmienda | «Resumen por categorías» y la línea `evento=descarga_r18` siguen sin personas ni textos fuera de la hoja |

### Key Entities

V1_19 agrega cinco tablas con la clave del curso (`periodo_id`, `asignatura_id`) en lugar de `carga_id`. Sus nombres de columnas y de restricciones los fija `plan.md`.

- **abet.r18_borrador**. Una fila por curso y periodo con el borrador del análisis del curso, su `version` (mayor o igual que 1), la hora del último guardado y la cuenta que lo guardó. La ruta 30 la escribe y la ruta 31 la bloquea con `SELECT … FOR UPDATE`. Una declaración no la borra.
- **abet.r18_borrador_pi**. Una fila por PI del borrador, con el tipo, la causa y la acción, nulas y de hasta 800 caracteres, sin códigos de 8 dígitos ni correos, con FK a su borrador y al plan de medición del curso.
- **abet.r18_declaracion**. Una fila por declaración del análisis del curso, de solo INSERT, con identidad, `version_borrador`, `declarada_en` y `declarada_por`. La vigente es la de mayor id.
- **abet.r18_declaracion_pi**. Una fila por PI con calificados de cada declaración, con tipo, causa y acción obligatorias y no en blanco, y la foto `logro_pct`, `meta_pct` y `semaforo`, con la coherencia de tipo y semáforo de V1_15 y FK a su cabecera y al plan.
- **abet.r18_declaracion_seccion**. La foto de las secciones que cubre cada declaración, con la sección, la carga, la carrera y la declaración vigente del R-17 de cada una, con cuatro FK compuestas.

Lee además `abet.v_r17_por_pi` por `cifras_del_curso()`, `abet.mejora_declaracion`, `abet.mejora_declaracion_pi`, `abet.carga`, `abet.plan_medicion`, `abet.pi`, `abet.instrumento`, `acceso.coordinacion_alcance`, `acceso.docente_seccion` y `acceso.usuario_autorizado` como ya existen. No toca ninguna tabla de V1_01 a V1_18, salvo el comentario de `acceso.usuario_autorizado.nombre`.

## Success Criteria *(mandatory)*

- **SC-100** La ruta 29 dice `listo`, `faltan`, `total` y el motivo de cada sección con la regla de `r17.disponibilidad()`, cuenta la sección sin profesor como faltante y trae por PI el tipo que fija `en_meta()` sobre el logro y la meta del curso (US-260).
- **SC-101** La ruta 29 trae `bloqueo` REGLAS_DISTINTAS, CURSO_DE_VARIAS_CARRERAS o MAS_DE_44_SECCIONES cuando corresponde, responde el mismo 409 a un curso ajeno y a uno sin secciones, y da 401, 403 y 422 antes de leer secciones (US-260).
- **SC-102** El R-17 completo de una sección permite guardar y declarar el análisis del curso por las rutas 30 y 31. El R-18 exige esta declaración (US-261).
- **SC-103** V1_19 crea las cinco tablas sin cambios en V1_15, V1_19_1 les suma las listas de categorías con sus tres restricciones, y la base rechaza con su restricción todo texto con códigos o correos, todo tipo incoherente con el semáforo, todo PI ajeno al plan y toda foto incoherente con el curso, la carga o el R-17 (US-262).
- **SC-104** La ruta 30 guarda con versión, responde 409 con el borrador vigente ante una versión vieja, normaliza y rechaza con 422 un texto fuera de regla, un tipo distinto del de la meta, un PI ajeno y claves de más, y ninguna restricción sale como 500 (US-263).
- **SC-105** La ruta 31 declara solo con causa y acción en cada PI con calificados, guarda la foto de los R-17 vigentes al declarar, no borra declaraciones anteriores y no devuelve nombres ni correos (US-264).
- **SC-106** Solo la coordinación del curso, con fila de asignatura, escribe el análisis, la coordinación de una carrera, también la de las cargas, lo lee con `puede_editar` falso (J-191) y el profesor recibe 403 antes de que la API lea su cuerpo (US-265).
- **SC-107** La ruta 29 marca `desactualizada` ante cada una de las cuatro condiciones, también con una meta cambiada que no cambia ningún tipo, no lo marca ante un borrador del R-17 sin declarar y nunca deja un análisis vigente con una foto vieja (US-266).
- **SC-108** La ruta 22 entrega el libro solo cuando la ruta 29 dice `listo` verdadero y `desactualizada` falso, responde cada 409 con un texto que dice qué falta y nunca con «carga publicada» ni «propuesto», y deja la línea de registro con `analisis` solo en la descarga entregada (US-267).
- **SC-109** `abet_app` escribe el análisis del curso sin DELETE ni corrección de lo declarado, `crear_rol_app.sql` se detiene ante un permiso de más y sirve en una base anterior a V1_19 (US-268).
- **SC-110** Q26 da 0 filas con la base sembrada, avisa de cada dato fuera de regla con solo identificadores y corre en Neon solo con V1_19 aplicada (US-268).
- **SC-111** La plantilla oficial trae solo las dos hojas, ninguna pieza ajena ni rastro de personas, sus celdas de dato vacías y sin fórmulas, y su prueba nombra la celda alterada (US-269).
- **SC-112** El preflight admite la plantilla del R-18 solo en su ruta exacta, la revisa con la regla 2, Git no la ignora y el libro entregado lleva un solo logotipo anclado de B1 a C5 (US-269).
- **SC-113** La cabecera y las secciones I y II llevan las cifras del sistema como valores, cada I coincide con la E24 del R-17 de su sección, el total suma alumnos y coincide con la ruta 20, y un curso de 45 secciones recibe 422 y no un libro truncado (US-270).
- **SC-114** Un curso de seis PI ocupa seis filas en I y en III y seis bloques en II con la geometría fijada, uno de un PI oculta las filas que no usa y un curso de siete PI en total recibe 422 (US-271).
- **SC-115** «III_y_IV» lleva la meta del conjunto de reglas, el «Plan de acción» literal con el umbral de `en_meta()`, la instrucción de B10 literal y un renglón por PI en cada cuadro con el análisis del curso, y seis PI con 800 caracteres por campo no pasan de 409 puntos por fila (US-272).
- **SC-116** El libro trae una sola forma con los tres renglones del formato y su errata, anclada de F2 a J6 de «I_y_II», sin partes repetidas, y Microsoft Excel de la Mac lo abre sin ofrecer reparación (US-273). Desde el 2026-12-11 los renglones son los de la versión 3, sin la errata (J-185).
- **SC-117** Un curso con reglas sin aprobar o sin definir lleva la franja, el sufijo `_PROVISIONAL` y el título con PROVISIONAL, uno con reglas aprobadas y definidas no los lleva, y el nombre no lleva personas ni «PROPUESTA» (US-274).
- **SC-118** «Resumen por categorías» va tercera, cuenta por tipo y campo con un texto contado una vez en cada categoría y una vez en «Textos», lista los textos de la declaración vigente de cada sección en el orden fijado, y el análisis del curso va en dos filas «Curso» sin entrar en los conteos (US-275, enmienda del 2026-12-11).
- **SC-119** La Constancia nombra cada R-17 que cubre, el análisis del curso o la declaración del R-17 que hace de análisis, el carácter del R-18 y el nivel esperado distinto de 3, y nombra a quien declaró solo como «Coordinación del curso» (US-276).
- **SC-120** D13 y D14 corresponden a la declaración del curso, D14 es el día en hora de Lima con formato `dd/mm/yyyy`, y una cuenta sin nombre deja D13 vacía sin escribir su correo (US-277).
- **SC-121** Ninguna parte del libro trae un código de estudiante ni un correo, sus propiedades no llevan personas ni rastros del archivo, y el único nombre de persona está en D13 (US-278).
- **SC-122** P8 ofrece «Ver el R-18 del curso» solo con un curso y un periodo a la vista, sin el texto del propuesto, lleva a P12 con el teclado y un profesor no llega a P12 (US-279).
- **SC-123** P12 dice cuántos R-17 faltan con los textos de P7, nombra cada sección que falta con su motivo, muestra el detail de un 409 o un 422 sin cifras y espera con su texto (US-280).
- **SC-124** P12 permite editar y declarar el análisis de un curso de una sección con el R-17 listo y el permiso de edición. Ofrece la descarga con la declaración vigente (US-281).
- **SC-125** P12 muestra por PI lo que declaró cada sección con su logro, su tipo y sus categorías, y los conteos por categoría que cuadran con esas declaraciones (US-282).
- **SC-126** P12 escribe y clasifica la causa y la acción por PI con las cuatro categorías, guarda solo tras la pausa o al salir del campo, conserva el texto ante un 409, un 422 o una falta de respuesta, y guarda lo pendiente antes de cambiar de periodo (US-283).
- **SC-127** El humo local recorre un curso de dos secciones y uno de una sección hasta la descarga, lee las cifras y el análisis en el libro, mide el ancho estable de P12 y no corre fuera de localhost (US-287).
- **SC-128** P12 declara solo con cada PI completo, muestra la hora sin nombres, avisa de los cambios sin declarar y del análisis desactualizado, y quita la descarga mientras el análisis no está vigente (US-284, US-285).
- **SC-129** P12 descarga con el nombre oficial o con el provisional del Back, nunca con `_PROPUESTA`, escribe el detail de un error debajo del botón y no ofrece la descarga cuando la ruta 22 respondería 409 (US-286).
- **SC-146** Una segunda cuenta no recibe la fila de un curso que ya tiene coordinación en el periodo, ni por SQL directo, que responde 23505 en `uq_coordinacion_alcance_curso` también con la primera cuenta dada de baja, ni por `registrar_coordinacion.py`, que sale con 1 sin filas nuevas, también cuando pierde la carrera con otra escritura. Otro periodo, una fila de carrera y el relevo que quita antes la fila anterior siguen entrando, y V1_21 no se aplica sobre una base con dos coordinaciones del mismo curso (J-192).
- **SC-138** El R-17 de la ruta 7 y cada R-17 del .zip de la ruta 19 traen una sola forma con «Código: SIG-01-3-FI-R-17», «Fecha: 11/12/2026» y «Versión: N° 3», anclada de H1 a I4 de «Cursos de Carrera», el R-18 la trae con su código y la misma fecha y versión, ninguna parte trae la errata y Microsoft Excel de la Mac abre el R-17 sin ofrecer reparación (US-301, US-273).

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| D-110 | Una sección del curso que nunca llega a su R-17 completo, entre ellas una sin profesor | Bloquea el R-18, y la coordinación la ve en P12 y en P7 | Claudia o la Coordinación |
| D-111 | La hoja «Información por asignatura » del adjunto, que es el mapa de Industrial | Se retira, como la plantilla del R-17 retiró sus otras hojas | Claudia o la Coordinación |
| D-112 | El «Plan de acción» y la instrucción de B10 | Texto literal de la plantilla con la lista de talleres (enmienda D-79), con el umbral en la meta del conjunto de reglas. B10 se copia literal con «menor a 80%», y se avisa a la carrera que no sigue una meta distinta de 0,80 | Claudia o la Coordinación |
| D-113 | Qué fecha lleva «Fecha:» y con qué formato | El día de la declaración que cierra el R-18, con formato día, mes y año | Claudia o la Coordinación |
| D-114 | La errata «Fecha: 10/062025» de la identificación del formato | Se copia literal hasta que la carrera la corrija. Cerrada el 2026-12-11 por J-185, que fija «Fecha: 11/12/2026» y «Versión: N° 3» | Claudia o la Coordinación, cerrada por Jefferson |
| D-115 | Un curso cuyas secciones usan reglas distintas de meta o de nivel esperado | No admite análisis ni R-18 hasta igualarlas | Claudia o la Coordinación |
| J-170 | Quién escribe el análisis del curso | La coordinación del curso, con fila de asignatura, incluso si el curso tiene una sola sección. Hasta el 2026-12-15 también la de la carrera de las cargas (J-191) | Carrera, enmienda del 2026-12-14 y J-191 |
| J-171 | Qué pasa con el R-18 propuesto | El R-18 oficial lo reemplaza (respuesta del 2026-12-10, «Reemplazarlo (Recomendado)») | Jefferson, respondida |
| J-172 | El curso de una sección | Requiere su propio análisis y usa las rutas 30 y 31. El R-17 completo habilita la edición del curso | Carrera, enmienda del 2026-12-14 |
| J-173 | Si el análisis del curso se clasifica | Sí desde el 2026-12-11, con las cuatro categorías y las reglas del R-17 (V1_19_1). El 2026-12-10 era «No», y la ayuda muestra las categorías de las secciones | Jefferson, enmendada |
| J-174 | El nombre en D13 y en pantalla | D13 con el nombre de la cuenta que declaró el análisis del curso o vacía. P12 solo muestra la fecha y la hora | Jefferson, alcance enmendado el 2026-12-14 |
| J-175 | Un curso con más de 44 secciones por bloque | Responde 422, y la ampliación queda para después | Jefferson |
| J-176 | Cuándo se construye el Front | Después de la 021 y de so-y-competencias, con las piezas comunes extraídas a `src/componentes/analisis/` | Jefferson |
| J-191 | Si la coordinación de la carrera de las cargas también escribe el análisis del curso | No. Solo la coordinación del curso, con su fila de asignatura y periodo, hace su R-18 con el consolidado de todas sus secciones, y la coordinación de la carrera lo ve para otros fines (2026-12-15). Enmienda J-170, AD-343, FR-152, SC-106 y BR-ACCESO-27 | Jefferson, respondida |
| J-192 | Si un curso puede tener más de una coordinación en un periodo | No. La base admite una sola fila de asignatura por curso y periodo, de una cuenta activa o dada de baja, con el índice único parcial `uq_coordinacion_alcance_curso` de V1_21, y `registrar_coordinacion.py` rechaza una segunda cuenta con salida 1 sin escribir. Las filas de carrera no cambian, y cambiar la coordinación de un curso es quitar antes la fila de la cuenta anterior (2026-12-15). Enmienda BR-ACCESO-13 y BR-ACCESO-14, US-70 y US-72 de la spec 008, AD-384, FR-224 y SC-146 | Jefferson, respondida |
| J-185 | La fecha y la versión del recuadro «Código / Fecha / Versión» del R-17 y del R-18 | «Fecha: 11/12/2026» y «Versión: N° 3» en los dos reportes, como versión del formato en el sistema nuevo, y el R-17 suma el recuadro con el código SIG-01-3-FI-R-17 (pedido del 2026-12-11) | Jefferson, respondida |

Las decisiones de arquitectura de la auditoría las numera `plan.md` desde AD-340. Son las tablas de V1_19 con clave por curso, la foto con vigencia completa, las rutas 29 a 31 con la clave en la consulta, la ruta 22 con la misma dirección y el libro nuevo, `abet_carga/r18.py` reescrito sobre la plantilla, el mapa de la sección II, los cuadros por PI, la forma reinyectada, el retiro del propuesto y el orden de despliegue.

### Diferencias entre los `.feature` que se igualaron antes del código

Los archivos de `aceptacion/` coinciden en tres puntos que sus primeras versiones tenían distintos, y el cuarto lo cierra el plan.

- Un curso con más de 44 secciones. `r18_curso_listo.feature` y `p12_entrada_y_estados.feature` hacen que la ruta 29 responda 200 con `bloqueo` MAS_DE_44_SECCIONES (FR-143), y la ruta 22 responde el 422 «El curso tiene 45 secciones y el R-18 admite hasta 44.» de `r18_hojas_oficiales.feature`. P12 no ofrece formulario ni descarga con ese bloqueo.
- Un curso de más de seis PI. La ruta 29 no lo anticipa, ningún valor de `bloqueo` lo cubre, y P12 lo conoce solo por el 422 de la ruta 22, «El curso mide 7 PI y el R-18 admite hasta 6.», en el escenario de errores de la descarga de US-286.
- El 409 de un curso fuera del alcance. P12 y el Back dicen «Ninguna sección del curso está a su cargo en el periodo.».
- El «Plan de acción» no sale en P12 (AD-352). Ninguna historia de pantalla lo muestra y su texto literal trae dos puntos (D-112), que el MASTER.md marca en pantalla, así que solo lo lleva el libro.

## Fuera de alcance

- La entrada a P12 desde P7 (parte de C-260), porque P7 ya lleva a P8 (`src/pantallas/Avance.tsx`) y cuenta los R-17 listos.
- El registro `evento=declaracion_r18` del éxito de una declaración (C-287), porque las rutas 15 y 16 solo registran fallas.
- (Retirada el 2026-12-11 por la enmienda de J-173: el análisis del curso sí se clasifica con las cuatro categorías.)
- La ampliación de los bloques de la sección II a más de 44 secciones (parte de C-272, J-175).
- La convivencia del Front y el Back en cualquier orden de despliegue (C-295, REFUTADA). El orden Back antes que Front queda en el plan.
- Una clave del curso en la ruta 17 y cambios en P7, en P4 (salvo la extracción de piezas), en el R-17, en la ruta 7, en el .zip de la ruta 19 y en las cifras de la ruta 20.
- La firma como imagen, el responsable, el plazo y los estados de las acciones (D-42).
- La detección de nombres propios en la causa o la acción del análisis del curso (J-36).
- Las decisiones D-81 y D-82 de la spec 017 sobre el detalle por categoría y la causa de una buena práctica, que siguen abiertas.
