# Historias candidatas y plan previo a la auditoría de los textos sin señales de IA

**Fecha**: 2026-12-10
**Spec**: `spec.md` de esta carpeta, que nace de la auditoría de esta revisión
**Estado**: auditoría hecha el 2026-12-10 y sintetizada por el líder en la sección «Auditoría (2026-12-10)». De las trece candidatas salen catorce historias, US-220 a US-233, y C-230 sale. Los textos nuevos, con su maestro o su edición mínima, viven en `textos.md`, agrupados por historia
**Fuentes**: el pedido de Jefferson del 2026-12-10, el código de `develop` del Front en 099b769 y del Back en 912563f, la rama principal de Neon en solo lectura y los documentos de la Universidad de Lima que la sección «Maestros» nombra

Privacidad de este archivo. Ningún correo, nombre de persona real ni código de estudiante entra a git. Los documentos de la universidad que sirven de maestro se citan por su tipo, su archivo y su lugar, y de ellos se copian solo rótulos y frases sin datos personales.

## Input (pedido literal de Jefferson, 2026-12-10)

> ese cuadro amarillo saldrá en el sistema? Insisto, borremos toda señal de IA. Creo que tengo skill que tienen redacción alineada a maestros y ya no son palabras generadas que hacen que se pierda la idea.

El pedido llega con una captura de P4, «Cómo va su sección», que muestra la franja provisional, la leyenda de la rejilla y las tarjetas de la meta de los PI 4.1, 4.2 y 4.3.

## Diagnóstico medido el 2026-12-10

- La franja amarilla de P4 sale cuando la ruta 13 manda `provisional` en verdadero. El Back lo calcula con la expresión de `abet.v_r17_por_pi` (`db/migration/R__vista_r17_por_pi.sql`), que marca provisional toda carga cuyo conjunto de reglas no está `APROBADO` o que tiene menos de tres de `NIVEL_ESPERADO`, `META_LOGRO` y `TRATO_SIN_EVIDENCIA` en `DEFINIDO`. El texto lo arma `franjaProvisional()` en `src/servicios/formato.ts` del Front.
- En la rama principal de Neon, que sirve a Production, los dos conjuntos de reglas son `R-2026-BORRADOR` en estado `BORRADOR`. `META_LOGRO` y `NIVEL_ESPERADO` están `DEFINIDO`, y `TRATO_SIN_EVIDENCIA`, `CORTE_ROJO` y `CONVERSION_NIVEL_0_1` siguen `PENDIENTE`. `abet.carga` no tiene filas, así que la franja todavía no se ve en Production, y con la primera carga sale en toda sección hasta que la coordinación apruebe las reglas.
- La franja nombra el código interno del conjunto («conjunto R-2026-BORRADOR») y cierra con una orden seca («No usar como evidencia oficial.»). La leyenda describe la forma de cada cuadrito antes que su significado («Lleno, llegó al nivel esperado», «Borde grueso, ahí se cumple la meta»), y la frase de alumnos explica con dos puntos y pone a la meta como sujeto que pide («Pasó la meta por 2 alumnos: la meta pedía 20.»).
- Esos textos salen de la spec 015 (FR-008 y FR-015, J-98), que los escribió como propuestos. De ellos, solo «Llegó» y «No llegó» son palabras de Jefferson.

## Objetivo del sprint

Cada texto que el profesor y la coordinación leen en el sistema dice lo mismo que hoy, con las palabras que usan los documentos de la Universidad de Lima. Ningún texto conserva una señal de redacción generada, como la explicación con dos puntos, el sujeto inanimado que pide o entiende, el rótulo que describe la forma del dibujo, el código interno a la vista o la orden seca de un descargo. El significado, las cifras, las condiciones y las reglas no cambian, y la API, la base y el contrato de las rutas siguen iguales.

## Numeración reservada

La spec 019 corre en paralelo en otra sesión y empieza en US-190, J-133, AD-253, FR-082, SC-054, T100, C-185 y D-88, sin un final conocido. Para no chocar, la 020 toma desde números más altos, acordados con esa sesión el 2026-12-10.

| Serie | Último en `develop` | Primero de la 020 |
| --- | --- | --- |
| Épica | EP-18 | EP-20 |
| Candidatas `C-` | C-184 (spec 011) | C-220 |
| Historias `US-` | US-189 (spec 011) | US-220 |
| Decisiones del cliente `D-` | D-87 (spec 018) | D-100 |
| Decisiones técnicas `J-` | J-132 (spec 011) | J-150 |
| Decisiones de arquitectura `AD-` | AD-252 (spec 011) | AD-300 |
| Requisitos `FR-` | FR-081 (spec 011) | FR-100 |
| Criterios `SC-` | SC-053 (spec 011) | SC-080 |
| Tareas `T` | T099 (spec 011) | T150 |

## Maestros

Un maestro es un texto que escribió una persona de la Universidad de Lima o que la universidad usa como formato oficial. Toda construcción nueva de un texto de interfaz sale de un maestro, citado literal con su archivo y su lugar, o de las palabras de Jefferson citadas en una spec. La precedencia, de mayor a menor, pone primero el formato R-17 oficial y los R-17 que llenan los profesores, después los R-18 de Industrial y el tablero de Power BI de la coordinación, después las rúbricas, la presentación ABET para estudiantes, la tabla maestra de PI, los sílabos y las descripciones del plan, y al final las palabras de Jefferson. Las specs, `MEMORIA.md`, los comentarios del código y los documentos que redactó un asistente no son maestros.

Un texto sin señales se queda igual. Quitar palabras, partir una oración con las mismas palabras, reordenar o cambiar un término por el del glosario no pide maestro, porque no agrega una construcción. Los títulos y rótulos copiados del tablero de Power BI en P8, P9 y P10 y las celdas de la plantilla oficial del R-17 y del R-18 no se reescriben.

## Método previsto

Un inventario lista cada texto visible del Front y cada mensaje del Back que llega a una persona, con su archivo, su línea, la condición que lo muestra y las pruebas que lo afirman. En paralelo, cuatro extractores arman el banco de construcciones de los maestros por concepto. Un sintetizador fija un término por concepto y decide qué textos se reescriben. Después, un proponente escribe cada texto nuevo con su cita, y dos lentes intentan refutarlo, una contra el código y el maestro citado y otra contra el catálogo de señales y la claridad para el profesor. Las candidatas `C-` salen de esa tabla, desde el profesor que lee su sección, la coordinación y la accesibilidad con la consistencia del sistema de diseño, y pasan por las tres lentes de la auditoría y el crítico de arquitectura.

## Resultado de la fase 1 (2026-12-10)

El inventario reúne 711 textos visibles, 416 del Front y 295 del Back. Por cada uno anota el archivo, la línea, la condición que lo muestra, el público, el origen y las pruebas que lo afirman. Los cuatro extractores reúnen 274 construcciones de maestros, con 52 de las plantillas oficiales del R-17, 28 frases de profesores en R-17 llenados, 40 de los R-18 de Industrial, 19 del tablero de Power BI de la coordinación, 80 de otros documentos de la coordinación y de la universidad, y 55 citas literales de Jefferson. El sintetizador fija un término por concepto (34 conceptos) y decide texto por texto. 556 textos se quedan porque no tienen una señal real, 88 quedan fuera porque copian el tablero de Power BI o la plantilla oficial, o porque ninguna persona los ve, y 67 se reescriben. G1-105 y G1-106 se suman por consistencia con G1-101 a G1-104. Los conceptos sin maestro son 16. Entre ellos están los resultados provisionales, la aprobación de las reglas, la evidencia oficial, el denominador de los calificados, el excedente sobre la meta, la huella del archivo y el significado de cada muestra de las leyendas.

Los identificadores G1 a G4 de esta revisión son los del inventario de trabajo, que vive fuera del repositorio con el banco de maestros, porque el banco cita documentos con datos personales. `textos.md` copia de ese inventario lo que la spec necesita, que es el archivo, la línea, el texto actual, el texto nuevo, el maestro con su lugar o la operación de la edición mínima, y las pruebas que cambian.

## Resultado de la fase 2 (2026-12-10)

Un redactor por grupo de textos propone el texto nuevo de cada uno de los 69 textos, con la cita literal del maestro o la operación de la edición mínima. Un verificador por grupo contrasta cada propuesta con el código y con el catálogo de señales, y objeta 11. Un revisor responde cada objeción, y el líder cierra las que siguen abiertas. Un guion comprueba que cada cita esté literal en el banco con la misma fuente, que el texto nuevo no tenga dos puntos dentro de una oración, guion largo ni exclamaciones, y que conserve las variables del texto actual, salvo las que una decisión quita (el código del conjunto, la cifra que pedía la meta y las frases del excedente). Los dos puntos que quedan separan un rótulo de su valor, en la leyenda del semáforo y en el PI que encabeza el hallazgo, y el léxico de la Universidad de Lima no marca ningún término de los textos nuevos.

`textos.md` lista 71 textos, de los que 20 llevan la construcción de un maestro, 40 son ediciones mínimas, 2 se quitan y 9 se quedan. G1-039 y N-01 se suman por J-158. Las decisiones del líder sobre las propuestas son estas.

- G1-050, la muestra del alumno que le faltó a la sección, dice «Alumno que a la sección le faltó para llegar a la meta». El redactor juntaba «faltó a la sección», que se lee como inasistencia (J-155), y el revisor dejaba una oración que, leída antes de las tarjetas, parece un dato de la sección y no lo que significa la muestra (J-157).
- G1-045 y G4-132 dicen «% de los alumnos en la sección», con el rótulo del total de la sección del R-18 de prueba de Industrial («Cantidad de alumnos en la sección», hoja I_y_II, H25), en lugar de «% del total, con los alumnos sin evidencia», que no tiene maestro.
- G2-098 no se quita y dice «Huella del archivo {sha256_corto}», con el término de la Constancia, porque ninguna regla pide quitar la huella de la lista de cargas y el dato distingue dos archivos con el mismo nombre.
- G2-046 se queda, porque la línea sale también con la declaración hecha y «lo que falte» es la forma que sigue siendo cierta en los dos casos.
- G1-033 y G2-059 se quedan por J-158, y G1-039 y N-01 llevan la glosa de la plantilla del R-17.
- G2-142 se parte en una oración por paso. Solo «Cargar paquete ZIP» va entre comillas, porque es el rótulo verificado de Blackboard en español, y la casilla de sobrescribir va sin comillas.
- G2-105, G2-114 y G4-161 llevan singular y plural, porque su cifra puede valer 1, y G4-225 dice «Declaración pendiente.», porque la condición del código cubre la declaración que falta y la incompleta.

## Decisiones propuestas por el líder

Las propone el líder con la evidencia del banco. El crítico de arquitectura las ataca junto con el plan, y la aprobación de la spec las cierra.

| ID | Decisión | Por qué |
| --- | --- | --- |
| J-150 | «nivel» se queda como el término del valor de 1 a 4 de cada estudiante. Los textos que mezclan «nota» o «valor» para ese dato pasan a «nivel», y «nota» queda para la nota sobre 20 y la nota del instrumento | P4, P6, el R-17 y el R-18 propios ya dicen «nivel» en 30 textos sin señales, y los documentos de la coordinación lo respaldan («Nivel -1 \| Nivel 1 \| … \| Nivel 5» y «Dimensiones / Niveles», Base SO, hoja SO, F10:K10 y E10). La plantilla del R-17 dice «CALIFICACIÓN» (F42), pero cambiar 30 textos sin señales excede el objetivo |
| J-151 | La sección «llega» o «no llega» a la meta en P4 y P6, también en el semáforo. «alcanzar» queda en las frases que copian el R-17 o el R-18 | Jefferson eligió «Llegó» y «No llegó» (spec 015, J-98) y pidió saber «si llegó a la meta y cuántos alumnos le faltaron» (Input de la spec 015). El semáforo dice hoy «alcanza», así que P4 rota dos verbos para lo mismo |
| J-152 | La franja provisional se mantiene en P4, P6, P8 a P10 y el R-17, sin el código del conjunto de reglas y sin «No usar como evidencia oficial.» | La franja evita que un resultado con reglas en borrador se use como oficial, y el R-17 ya lleva el sufijo `_PROVISIONAL`. Ningún maestro trae «provisional», así que el texto nuevo es una edición mínima del actual |
| J-153 | El código del conjunto y la expresión «conjunto de reglas» no se muestran al profesor, que lee «las reglas de la carrera» | El código («R-2026-BORRADOR») es jerga interna y su «BORRADOR» choca con el borrador del texto del profesor en la misma pantalla |
| J-154 | La frase del excedente sobre la meta puede quitarse si ningún maestro la dice sin calco | Jefferson pidió el déficit («cuántos alumnos le faltaron») y no el excedente, y el estado «Llegó a la meta de {meta}» ya dice que la sección llegó |
| J-155 | «faltar» se usa con la sección como la que no tiene los alumnos («le faltaron {n} alumnos») o con los alumnos como lo que falta, nunca con un alumno como sujeto de «faltó» | En Lima «el alumno faltó» se lee como inasistencia, y Jefferson usa las dos formas permitidas («cuántos alumnos le faltaron», «faltan esos alumnos») |
| J-156 | «sin evidencia» se queda como el término del estudiante sin nivel en un PI, y la frase toma el verbo de los profesores («no han sido considerados», R-17 de PIA II, hoja I_y_II, B80) | P4, P6 y el R-18 propio lo usan, y ningún maestro trae otro rótulo; lo que falla hoy es la construcción, no el término |
| J-157 | Una leyenda dice qué significa cada muestra, no cómo se dibuja, sirve para cualquier nivel esperado y cualquier meta, y se entiende sola con un lector de pantalla | La muestra ya enseña la forma o el color, y el rótulo que la describe es la señal T03 |
| J-158 | PI y SO se glosan con la forma de la plantilla del R-17, «Indicador de Desempeño (PI)» y «Student Outcome (SO)», una vez por pantalla y en el primer título, prosa o encabezado de tabla donde aparecen. La glosa no va en el menú, en los botones que repiten su rótulo ni en las tarjetas que se repiten. En P6, el SO se glosa en el título y el PI en la primera prosa. En P4, el PI se glosa en el encabezado de la tabla de niveles y en el nombre accesible de la lista de tarjetas, y en «Antes de subir», en su primera línea. P2 no tiene título ni prosa con PI, así que sus tarjetas siguen con «PI del plan» | La plantilla del R-17 glosa cada sigla una sola vez, en el encabezado de su tabla (hoja Cursos de Carrera, B15 y B23). Una glosa repetida en cada tarjeta es la señal T08, y una glosa en el menú alarga el rótulo que la spec 004 separa de «Ver resultado» (AD-11) |

## Candidatas desde el profesor que lee su sección

### C-220. La franja de resultados provisionales sin el código del conjunto ni la orden de no usar

Rol Profesor y Coordinación · Prioridad P1 · Fase sprint

**Historia.** Como profesor que abre el resultado de su carga, quiero que la franja amarilla diga que los resultados son provisionales porque las reglas de la carrera aún no están aprobadas, para entender por qué la veo sin leer un código interno ni una orden seca.

**Traza.** Input, «ese cuadro amarillo saldrá en el sistema? Insisto, borremos toda señal de IA». Fase 1, G1-019, G1-140, G1-141, G4-133 y G4-134 (señales T05, T06 y T16) y los mensajes del Back que nombran el conjunto de reglas, G4-027 y G4-086 (T05). Decisiones J-152 y J-153.

**Base.** Ninguna tabla, restricción ni consulta de control cambia. La bandera `provisional` sigue saliendo de `abet.v_r17_por_pi` y de `_CABECERA` en `app/rutas/resultados.py`. Cambian `franjaProvisional()` en `src/servicios/formato.ts` y el rótulo de reglas de `src/pantallas/ResultadoCarga.tsx` del Front, y la franja de `abet_carga/r17.py` y los mensajes de `app/rutas/mejora.py` y `abet_carga/resultados.py` del Back.

**Pantalla.** P4, «Cómo va su sección» y la cabecera de la carga, P6 «Mis logros» y el R-17 descargable.

**Escenarios (solo los títulos, el Gherkin final está en `aceptacion/`).**

- Reglas en borrador muestran la franja sin el código del conjunto
- Reglas aprobadas con parámetros pendientes muestran la otra variante, también sin el código
- La franja no aparece con reglas aprobadas y completas
- El R-17 provisional lleva la misma frase que la pantalla
- El aviso de la declaración sin meta definida no nombra el conjunto de reglas

### C-221. La tarjeta de la meta dice si la sección llegó y cuántos alumnos le faltaron

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor, quiero que la tarjeta de cada PI diga con palabras simples si mi sección llegó a la meta y cuántos alumnos le faltaron, cuántos no se consideraron por no tener evidencia y cuántos faltan por filas rechazadas, para entender el resultado sin descifrar una frase armada.

**Traza.** Input, la captura muestra «Pasó la meta por 2 alumnos: la meta pedía 20.». Input de la spec 015, «si llegó a la meta y cuántos alumnos le faltaron» y «que vea un aviso de que faltan esos alumnos». Fase 1, G1-097 a G1-102 (T01, T02, T07 y T08), G1-103 y G1-104 (T10), G1-105 y G1-106 por consistencia, y G4-088 (T04). Decisiones J-150, J-151, J-154, J-155 y J-156.

**Base.** Ninguna tabla ni consulta cambia; las cifras siguen saliendo de la ruta 13 (`logrados`, `calificados`, `alumnos_para_la_meta`, `faltan_para_la_meta`, `sin_evidencia`). Cambian `fraseDeLaMeta`, `alumnosSinEvidencia` y `avisosDeRechazos` en `src/servicios/meta.ts` y el resumen por PI de `abet_carga/resultados.py`. Como las frases del excedente se quitan, la condición que dibuja la rejilla y su leyenda (`hayRejilla` en `src/componentes/ComoVaSuSeccion.tsx` y la de `src/componentes/TarjetaDeLaMeta.tsx`) deja de depender de que haya frase, y depende solo de que haya cuadritos.

**Pantalla.** P4, tarjetas de la meta, y P6 «Mis logros», que repite la frase.

**Escenarios (solo los títulos).**

- Una sección que no llegó dice cuántos alumnos le faltaron, en singular y en plural
- Una sección que llegó a la meta no muestra una frase de excedente y conserva su rejilla
- Los alumnos sin evidencia se dicen con el verbo de los profesores
- Las filas rechazadas por el nivel se dicen con «nivel» y no con «nota»

### C-222. La leyenda de la rejilla y el semáforo dicen qué significa cada muestra

Rol Profesor · Prioridad P1 · Fase sprint

**Historia.** Como profesor, quiero que la leyenda de los cuadritos y la del semáforo digan qué significa cada muestra, para leer la figura sin traducir formas y colores a ideas.

**Traza.** Input, la captura muestra la leyenda («Lleno, llegó al nivel esperado», «Borde grueso, ahí se cumple la meta»). Fase 1, G1-049 a G1-052 (T03 y T04), G1-133 y G1-134 (T04). Decisiones J-151 y J-157.

**Base.** Ninguna. Cambian `MUESTRAS` en `src/componentes/TarjetaDeLaMeta.tsx`, el texto del semáforo en `src/servicios/mejora.ts` y la lista de la leyenda en la sección 3 del `MASTER.md` del sistema de diseño.

**Pantalla.** P4, leyenda de la rejilla y leyenda del semáforo de «Cómo va su sección».

**Escenarios (solo los títulos).**

- Cada muestra de la rejilla se rotula con lo que significa y no con su forma
- La leyenda sirve igual con un nivel esperado distinto de 3
- El semáforo de dos colores y el de tres colores dicen «llegar»
- La leyenda se entiende sola con un lector de pantalla

### C-223. Los encabezados de las cifras de P4, P6 y el R-17 con la forma del R-17

Rol Profesor y Coordinación · Prioridad P2 · Fase sprint

**Historia.** Como profesor, quiero que los encabezados de las cifras de la tabla de niveles, de «Mis logros» y del R-17 digan qué cuentan y sobre qué total, con las palabras de la plantilla del R-17, para no confundir los alumnos calificados con el total de la sección.

**Traza.** Fase 1, G1-044 y G4-131 (T04, «Logran / calificados»), G1-045 y G4-132 (T16, «% sobre el total»), G2-105 (T04 y T16) y G2-114 (T16). Maestros del glosario, «Número de alumnos que obtuvieron 3 y 4» y «Porcentaje de alumnos que cumplen con el PI» (plantilla del R-17, hoja Cursos de Carrera, K25 y E23). Hueco sin maestro, el denominador de los calificados.

**Base.** Ninguna. Cambian la tabla de `src/componentes/ComoVaSuSeccion.tsx`, la fila del PI de `src/pantallas/MisLogros.tsx` y la tabla ampliada de `abet_carga/r17.py`.

**Pantalla.** P4, tabla de niveles por PI, P6 «Mis logros» y el R-17 descargable.

**Escenarios (solo los títulos).**

- La tabla de P4 y la del R-17 llevan los mismos encabezados
- Cada porcentaje dice sobre qué total se calcula
- «Mis logros» dice que la cifra de cada nivel cuenta alumnos

### C-224. Un solo término para el nivel de 1 a 4 en las ayudas de Blackboard, los avisos y la Constancia

Rol Profesor · Prioridad P2 · Fase sprint

**Historia.** Como profesor que prepara su export, quiero que las ayudas, los avisos de filas y la Constancia llamen siempre «nivel» al valor de 1 a 4 de cada estudiante, para no dudar si «nota», «valor» y «nivel» son tres datos distintos.

**Traza.** Fase 1, G1-145 (T16), G1-146, G1-147 y G1-159 (T10), G1-165 (T08 y T10) y G4-065 (T10). Decisión J-150.

**Base.** Ninguna. Cambian `src/servicios/ayudas.ts` del Front y el aviso de columna de `abet_carga/constancia.py` del Back.

**Pantalla.** P3 «Subir export», ayuda de las columnas, P4 avisos de filas y «Qué corregir», y la Constancia.

**Escenarios (solo los títulos).**

- Las ayudas de P3 dicen «nivel» para el valor de 1 a 4
- El aviso de la nota sobre 20 distingue la nota del nivel
- El aviso de la Constancia dice «nivel»

### C-225. PI, SO y export se explican en su primera aparición de cada pantalla

Rol Profesor · Prioridad P2 · Fase sprint

**Historia.** Como profesor que entra por primera vez, quiero que cada pantalla diga una vez qué es un PI, un SO y el export de Blackboard, con las palabras del R-17 y de Jefferson, para entender las siglas sin buscar fuera del sistema.

**Traza.** Fase 1, G1-033, G1-036, G1-150, G2-051, G2-059, G2-126, G2-129, G2-146 y G2-147 (T11). Fase 2, G1-039 (encabezado «PI» de la tabla de P4) y N-01 (título de P6), que J-158 suma, y G1-033 y G2-059, que J-158 deja igual. Maestros, «Indicador de Desempeño (PI)» y «Student Outcome (SO)» (plantilla del R-17, hoja Cursos de Carrera, B23 y B15) y «export de Blackboard» (Jefferson, Input de la spec 001).

**Base.** Ninguna. Cambian `src/componentes/ComoVaSuSeccion.tsx`, `src/servicios/ayudas.ts`, `src/servicios/rotulos.ts`, `src/pantallas/MisSecciones.tsx`, `src/pantallas/MisLogros.tsx` y `src/pantallas/Avance.tsx`, sin tocar las líneas de carga de datos que cambia la spec 019.

**Pantalla.** P2, P3, P4, P6 y P7.

**Escenarios (solo los títulos).**

- PI se glosa una vez en P4, en «Antes de subir» y en P6, y las tarjetas que se repiten no llevan glosa
- SO se glosa en el título de P6 y el menú conserva su rótulo corto
- El export se nombra con Blackboard en P2 y en P7

### C-226. Sin jerga técnica a la vista en P4, P5 y el R-17

Rol Profesor · Prioridad P2 · Fase sprint

**Historia.** Como profesor, quiero que la cabecera de mi carga, la lista de cargas y el R-17 no muestren términos de programación, para entender cada dato sin conocer cómo funciona el sistema.

**Traza.** Fase 1, G1-016 y G4-122 (T16, «Sin hoja (export de texto)»), G1-017, G2-098 y G4-152 (T05, la huella SHA-256), G4-123 (T05, «en la base») y G4-161 (T05, «Total Pts»). Hueco sin maestro, la huella del archivo.

**Base.** Ninguna. Cambian `src/pantallas/ResultadoCarga.tsx` y `src/pantallas/Cargas.tsx` del Front y la hoja Constancia de `abet_carga/r17.py` del Back.

**Pantalla.** P4, cabecera de la carga, P5 «Cargas» y el R-17 descargable.

**Escenarios (solo los títulos).**

- El archivo de texto se nombra por su formato
- La huella dice que es del archivo, en la Constancia y en la lista de cargas
- El R-17 dice de dónde salen sus números sin nombrar la base

### C-227. Un solo nombre para cada pantalla y cada acción en los enlaces y las ayudas del profesor

Rol Profesor · Prioridad P2 · Fase sprint

**Historia.** Como profesor, quiero que cada enlace llame igual a la pantalla a la que lleva y que cada ayuda diga qué hacer sin suponer, para no creer que «constancia», «carga» y «resultado» son pantallas distintas.

**Traza.** Fase 1, G1-031, G2-100, G2-118 y G2-160 (T10), G1-078 y G2-046 (T16), G2-030 y G4-017 (T02 y T07, «el correo que lo trajo»), G2-042 (T10, «periodo» y «ciclo») y G2-142 (T16). En la fase 2, G2-046 se queda igual, porque «lo que falte» sigue siendo cierto con la declaración hecha.

**Base.** Ninguna. Cambian `src/pantallas/ResultadoCarga.tsx`, `src/componentes/AnalisisPorIndicador.tsx`, `src/pantallas/ActivarCuenta.tsx`, `src/pantallas/MisSecciones.tsx`, `src/pantallas/Cargas.tsx`, `src/pantallas/MisLogros.tsx` y `src/pantallas/Avance.tsx` del Front, y `app/rutas/activacion.py` del Back.

**Pantalla.** P2, P4, P5, P6, P7 y P11 «Activar cuenta».

**Escenarios (solo los títulos).**

- Todo enlace a P4 usa el nombre de P4
- El enlace que ya no sirve dice a quién responder sin dar al correo un verbo de persona
- La ayuda del periodo dice «periodo» en toda la oración

## Candidatas desde la coordinación

### C-228. P8 a P10 sin jerga en lo que agrega el sistema al tablero

Rol Coordinación · Prioridad P2 · Fase sprint

**Historia.** Como coordinación, quiero que la franja de cifras provisionales, la escala de color de las tablas y el aviso de cursos sin cargas de P8 a P10 se lean sin términos internos, para mostrar el tablero sin explicar el sistema.

**Traza.** Fase 1, G3-001 (T06 y T16), G3-008 (T05, «de su alcance») y G3-042 (T05, «Tramo alto del rango»). Decisión J-152. Los títulos y rótulos que copian el tablero de Power BI de la coordinación quedan fuera.

**Base.** Ninguna. Cambian `src/componentes/Franja.tsx`, `src/servicios/tablero.ts` y `src/componentes/tablero/TablaDelTablero.tsx`. `Franja.tsx` cambia después de la fusión de la rama `fix/superposicion-tablero`, que también lo toca.

**Pantalla.** P8 «Resumen del curso», P9 «Histórico por profesor» y P10 «Competencias por nivel».

**Escenarios (solo los títulos).**

- La franja de P8 a P10 dice lo mismo que la de P4, con «cifras»
- La escala de color de la tabla se rotula sin «rango»
- El curso sin cargas no nombra el alcance del rol

### C-229. El R-18 propuesto y el resumen del curso sin códigos internos

Rol Coordinación · Prioridad P2 · Fase sprint

**Historia.** Como coordinación, quiero que el R-18 propuesto y el aviso del resumen del curso no muestren nombres de vistas ni estados en mayúsculas con guion bajo, para entregar el documento sin corregirlo a mano.

**Traza.** Fase 1, G4-015 (T02, «el R-18 propuesto no las mezcla»), G4-177 (T05, `abet.v_r17_por_pi`), G4-224 y G4-225 (T05, `SIN_CARGA_PUBLICADA` y `DECLARACION_PENDIENTE`).

**Base.** Ninguna tabla ni vista cambia. Cambian `abet_carga/r18.py` y `app/rutas/resumen_curso.py`. Los estados internos siguen igual en el código; cambia solo el texto que llega al documento.

**Pantalla.** P8, aviso del resumen del curso, y el R-18 descargable.

**Escenarios (solo los títulos).**

- El R-18 nombra el origen de las cifras sin el nombre de la vista
- Los estados de una sección se escriben en palabras
- El aviso de varias carreras dice qué hace el sistema

## Candidatas desde la accesibilidad y la consistencia del sistema

### C-230. Los textos para lector de pantalla siguen las mismas reglas

Rol Profesor con lector de pantalla · Prioridad P3 · Fase sprint

**Historia.** Como profesor que usa un lector de pantalla, quiero que los `aria-label` y los textos ocultos digan lo mismo que la pantalla con las mismas palabras, para no oír una versión distinta de mi resultado.

**Traza.** Lista de chequeo del `MASTER.md` (sección 5). La fase 1 inventaría los `aria-label` y ninguno queda marcado para reescribir por sí mismo; los que acompañan a un texto que cambia cambian con él.

**Base.** Ninguna. Toca los `aria-label` de las piezas de C-220 a C-229.

**Pantalla.** P2 a P11.

**Escenarios (solo los títulos).**

- El `aria-label` de la leyenda usa los rótulos nuevos
- Ningún `aria-label` conserva un texto retirado

### C-231. El MASTER.md fija el glosario y las reglas de los textos de interfaz

Rol Equipo que escribe una spec nueva · Prioridad P2 · Fase sprint

**Historia.** Como quien escribe la próxima spec, quiero que el sistema de diseño diga qué término usar para cada concepto y qué construcciones evitar, para no volver a meter las señales que esta spec quita.

**Traza.** Input, «redacción alineada a maestros». Regla global de Jefferson que pide el sistema de diseño en el `MASTER.md` antes de cada pantalla.

**Base.** Ninguna. Cambia `design-system/abet-ulima/MASTER.md` del Front con una sección de textos (glosario por concepto con su maestro y las reglas J-150 a J-157) y un punto más en la lista de chequeo.

**Pantalla.** Ninguna; documento del sistema de diseño.

**Escenarios (solo los títulos).**

- El MASTER.md lista el término de cada concepto con su maestro
- La lista de chequeo pide revisar las señales T01 a T16

### C-232. Una prueba impide que vuelvan los textos retirados

Rol Equipo · Prioridad P2 · Fase sprint

**Historia.** Como equipo, quiero una prueba que falle si una frase retirada vuelve al código del Front o del Back, para que un cambio futuro no repita la señal sin que nadie lo note.

**Traza.** Objetivo del sprint y regla 8 de `AGENTS.md`.

**Base.** Ninguna tabla. Pruebas nuevas en el Front (`tests/spec020/`) y en el Back (`tests/`), que leen el código fuente como texto y buscan la lista de frases retiradas de `textos.md`.

**Pantalla.** Ninguna.

**Escenarios (solo los títulos).**

- Ninguna frase retirada aparece en el código fuente
- Un mutante que devuelve una frase retirada hace fallar la prueba

## Plan previo a la auditoría

Lo propone el líder antes de la auditoría. El crítico de arquitectura ataca cada decisión con SE_SOSTIENE, CAMBIAR o DUDOSA, y ninguna está aprobada en esta fase.

| ID | Decisión propuesta | Por qué |
| --- | --- | --- |
| AD-300 | Cambian solo cadenas de texto y las pruebas que las afirman, más dos cambios mínimos que los textos exigen. Uno elige el singular o el plural donde la cifra puede valer 1 (G1-150, G2-105, G2-114 y G4-161), y el otro hace que la rejilla y su leyenda dependan solo de los cuadritos y no de la frase del excedente, que se quita. La API, la base, las vistas, las consultas de control y el contrato de rutas siguen iguales, y la bandera `provisional` se calcula como hoy | El objetivo es redacción, y un cambio de datos pediría su propia spec. Sin el segundo cambio, una sección que llega a la meta perdería su rejilla |
| AD-301 | `textos.md` de esta spec es la tabla única de cada texto, con el texto actual, el nuevo, el maestro con su lugar o la operación de la edición mínima, el archivo, la línea y las pruebas que cambian. El código no lo lee | La revisión de Jefferson y del auditor se hace sobre una tabla, no sobre el diff |
| AD-302 | El Front y el Back salen en la misma versión, después de la versión de la spec 019; el Back sale primero en Production y el Front después | Regla de publicación del proyecto; el R-17 y la pantalla deben decir lo mismo el mismo día |
| AD-303 | `feat/020-textos-sin-ia` sale de `develop` después de la fusión de la spec 019 y de `fix/superposicion-tablero`, o se pone al día con `develop` antes de su PR | La 019 cambia `App.tsx`, `api.ts`, `secciones_del_profesor.ts` y las líneas de carga de P2, P5, P6 y P7, y la otra rama cambia `Franja.tsx` |
| AD-304 | La prueba de C-232 es una lista cerrada de frases retiradas que se buscan como texto en `src/` del Front y en `app/` y `abet_carga/` del Back, sin un analizador de cadenas | Una lista cerrada no da falsos positivos y se prueba con un mutante |
| AD-305 | El humo de Playwright abre P4 con reglas en borrador y una sección que no llega a la meta, a 375 y a 1100 px, y comprueba la franja, la tarjeta y la leyenda nuevas | Tarea `[Front]` del método y lista de chequeo del `MASTER.md` |

## Auditoría (2026-12-10)

La auditoría corre en un flujo de cuatro agentes. Tres lentes en Sonnet con esfuerzo medio intentan refutar cada candidata, y un crítico en Opus con esfuerzo medio ataca J-150 a J-158 y AD-300 a AD-305. Los cuatro leen esta revisión, `textos.md`, el brief de la fase 2 y el código de `develop` (Back 912563f, Front 099b769), y ninguno escribe en los repositorios. Una candidata queda si al menos dos lentes no la sacan del sprint, y REFUTADA, MOVER_A_DESPUES y FUSIONAR la sacan.

### Veredictos de las lentes

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Resultado |
| --- | --- | --- | --- | --- |
| C-220 | SOBREVIVE. La franja es el pedido literal; acotar J-153 a la franja y los avisos, y G4-027 agrega una orden que el código no da | CORREGIR. G1-019 pasa a C-226 y G3-001 llega desde C-228 | CORREGIR. Faltan pruebas del Back que afirman el código en la franja, el escenario del R-17 «igual a la pantalla» es falso por el arranque, y J-153 choca con la Constancia | Queda como US-220, con G3-001 y el hallazgo (G4-088) |
| C-221 | CORREGIR. Enmendar la spec 015 antes del código y probar el desacople de `hayRejilla` con un mutante | CORREGIR. G4-088 va con G4-086 y G4-027 | CORREGIR. G4-088 no tiene escenario, faltan los pasos de `semaforo.feature` y «el porcentaje» queda ambiguo con dos porcentajes en P4 | Queda como US-221, con la enmienda de la 015 y sin G4-088 |
| C-222 | SOBREVIVE. Sumar la fila de la leyenda del `MASTER.md` | SOBREVIVE. Depende del desacople de `hayRejilla` | CORREGIR. G1-051 describe también a los que faltaron, el escenario 3 es falso para la leyenda de tres colores y faltan las guías | Queda como US-222 |
| C-223 | SOBREVIVE. G2-114 es la más débil | CORREGIR. Sumar G1-039, del mismo arreglo de encabezados, y un escenario de singular y plural | CORREGIR. P4 y el R-17 no llevan los mismos encabezados, «alumnos en la sección» es falso con filas rechazadas y ninguna prueba afirma hoy los encabezados del R-17 | Queda como US-223, con G1-039, G2-107 y G1-131 |
| C-224 | CORREGIR. G1-145 no tiene una señal real | CORREGIR. Quedan G1-146, G1-147, G1-159 y G4-065 | CORREGIR. «después del código» contradice el encabezado real de Blackboard, y G1-165 y G4-065 no tienen escenario | Queda como US-224, con G1-145 «Se queda» y G1-165 en US-226 |
| C-225 | SOBREVIVE | PARTIR. Glosas de PI y SO por un lado y el término «export» por otro | CORREGIR. Las pruebas de N-01 son otras, `ayudas.test.ts:35` queda vacía, la guía de Ambiental cita G1-150 y P4 glosa dos veces | Se parte en US-225 (glosas) y US-226 (export, con G1-031 y G1-165) |
| C-226 | CORREGIR. Quitar G1-016, G4-122 y el escenario del archivo de texto | CORREGIR. Sumar G1-019 | CORREGIR. El escenario 1 contradice `textos.md`, G4-161 no tiene prueba y la línea de órdenes imprime otra huella | Queda como US-227, con G1-019 y sin el escenario del archivo de texto |
| C-227 | SOBREVIVE. Quitar G2-046 de la traza | PARTIR. Enlaces a P4 por un lado y avisos y ayudas por otro | CORREGIR. «Todo enlace a P4 usa el nombre de P4» no es comprobable, G1-078 no tiene escenario y tres guías citan los textos | Se parte en US-228 (enlaces) y US-229 (avisos), con G1-078 y G2-046 «Se queda» |
| C-228 | CORREGIR. Quitar G3-042 y el escenario de «rango» | CORREGIR. G3-001 pasa a C-220 | CORREGIR. El escenario 2 contradice G3-042, y ninguna prueba fija hoy la orden que se quita | Se une a C-229 en US-230 |
| C-229 | SOBREVIVE | SOBREVIVE | SOBREVIVE. Editar `r18_hojas.feature` con sus pasos y afirmar el 409 con su literal | Queda dentro de US-230, con G2-139 |
| C-230 | REFUTADA. Ningún `aria-label` conserva un texto retirado fuera de G1-036 | FUSIONAR | CORREGIR. La premisa del primer escenario es falsa y el segundo es C-232 | Sale. La leyenda leída como lista pasa a US-222 y G1-036 está en US-225 |
| C-231 | CORREGIR. Un punto de la lista de chequeo y la leyenda; el glosario completo va después | CORREGIR. Al final del sprint | CORREGIR. Una lista cerrada de conceptos, la fila de la leyenda y la lista de chequeo con T01 a T16 | Queda como US-232, con una fila por decisión J-150 a J-158 |
| C-232 | MOVER_A_DESPUES | CORREGIR. La lista sale de las filas que cambian y va al final | CORREGIR. Buscar literales con un analizador y no texto plano, y sumar los documentos | Queda como US-233, con el analizador de literales (AD-304) |

### Crítico de arquitectura

| Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- |
| J-150 | SE_SOSTIENE | Un solo término corrige una rotación real entre «nota», «valor» y «nivel» en P3 y en los avisos | Ninguna |
| J-151 | SE_SOSTIENE | «alcanza» es el único verbo distinto de P4, pero G1-133 deja al logro como sujeto de «llega» | Fijar en J-151 si el semáforo admite al logro como sujeto |
| J-152 | DUDOSA | Quitar el código de la franja contradice la regla viva del R-17, el escenario 3 de la spec 001 y la razón de la historia de la franja de la spec 004 | Enmendar esas reglas y escenarios en la fase de contrato |
| J-153 | CAMBIAR | El código sigue a la vista en la Constancia de P4 y en la hoja Constancia del R-17 | El código sale de la franja y de los avisos y queda en la Constancia como dato de trazabilidad |
| J-154 | CAMBIAR | Es condicional, no nombra G1-100 ni la cifra que pedía la meta, y la frase es el equivalente de texto de una rejilla con `aria-hidden` que desde 61 calificados no se dibuja | Una decisión firme que nombre lo que sale y diga qué texto queda como equivalente |
| J-155 | SE_SOSTIENE | Evita la lectura de inasistencia con las dos formas de Jefferson | Ninguna |
| J-156 | SE_SOSTIENE | Conserva el término y toma el verbo de un R-17 llenado | Ninguna |
| J-157 | SE_SOSTIENE | Quita T03, con el riesgo del equivalente de texto de J-154 | Ninguna |
| J-158 | CAMBIAR | En P4 lo primero visible con PI son los consejos, «Qué corregir» y el título de cada tarjeta, P2 nunca glosa, P3 sin PI empieza en G1-145 y la fila de G2-129 glosa en el menú | Decir dónde va la glosa en cada pantalla, también en P2 y P3 |
| AD-300 | CAMBIAR | Faltan cambios de lógica, como la frase nula en la tarjeta, en `hayRejilla` y en P6, el texto de los motivos del R-18, que hoy son también sus claves, y el ancho de la columna P del R-17 | Listar cada cambio de lógica |
| AD-301 | CAMBIAR | La tabla omite los `.feature` de specs cerradas, la spec 019 corre sus líneas y hay rutas sin el repositorio | Columna de `.feature` o lista aparte, y ubicar cada texto por su literal |
| AD-302 | DUDOSA | El cupo compartido de Vercel puede dejar más de un día el R-17 nuevo junto a la pantalla vieja | Publicar las dos en la misma ventana, con el cupo comprobado antes |
| AD-303 | CAMBIAR | La 019 también toca el `MASTER.md`, `e2e/api_simulada.ts` y pruebas que la 020 cambia, y `fix/superposicion-tablero` no tiene commits | Empezar después de la fusión de la 019, sin esperar la otra rama, y medir de nuevo `RESERVA_DE_LA_BARRA` |
| AD-304 | CAMBIAR | El texto plano da falsos positivos en comentarios, docstrings y constantes, y se burla partiendo una frase | Probar la salida o un analizador de literales |
| AD-305 | CAMBIAR | El humo no mira la sección que llega, cuya lógica cambia, ni P6 ni P8 a P10, y `e2e/meta_de_la_seccion.spec.ts` y `e2e/visual.spec.ts` ya existen | Ampliar las pruebas existentes |

### Faltantes que señalan las lentes

| Faltante | Lente | Decisión |
| --- | --- | --- |
| Los textos «¡Felicidades!…» del R-17 y del R-18 no están reescritos ni excluidos por escrito | Necesidad | Se quedan, porque copian la fórmula de la plantilla oficial (`plantillas/README.md`) y la plantilla es maestro |
| La spec 015 exige las frases del excedente | Necesidad | Su enmienda fechada es la tarea de contrato de US-221 |
| El rótulo «Conjunto de reglas» de la Constancia frente a J-153 | Solapamiento | Se queda como rótulo de trazabilidad, igual que la fila del R-17 (J-153) |
| Guías del profesor, contrato, `frontend.md` y `.feature` de specs cerradas al día con los textos nuevos | Verificabilidad | US-231 para las guías y tareas de contrato para el resto |
| Pruebas de los textos del R-17 que hoy ninguna prueba afirma | Verificabilidad | FR-107 y las pruebas nuevas de US-220, US-223 y US-227 |
| «Sin calificaciones (3 sin evidencia)» en P4 y P6 junto a «con 3 alumnos sin evidencia» | Verificabilidad | G2-107 y G1-131 en US-223 |
| G4-156, G4-162 y G4-163, que la fase 1 mantuvo sin comprobar si escribían códigos | Líder, al escribir la spec | Lo hacen. «Parámetros pendientes» lista claves como TRATO_SIN_EVIDENCIA, y los avisos y rechazos llevan el motivo y el efecto como códigos (`abet_carga/r17.py`, `_datos`, `_linea_de_aviso` y `_linea_de_rechazo`). BR-R17-09 los fija así como datos de trazabilidad de la hoja Constancia, igual que el código del conjunto, así que se quedan por J-153, y cada aviso y rechazo lleva al lado su mensaje en palabras |

### Decisiones del líder

- **«% de los alumnos en la sección» pasa a «% sobre el total de alumnos» (G1-045 y G4-132).** El total cuenta solo las mediciones de la carga aceptada, y con filas rechazadas P4 avisa «Falta 1 alumno en este resultado», así que el rótulo del R-18 sería falso en ese caso. La edición mínima agrega «de alumnos» y usa la palabra de P6 («del total»).
- **G1-051 pasa a «Otro alumno que no llegó al nivel esperado».** La rejilla dibuja los llenos, después los que faltaron y después los vacíos, y «Otro» separa los vacíos de los que faltaron, que tampoco llegaron al nivel esperado.
- **G1-101 y G1-102 conservan «este porcentaje».** En P4 conviven la cifra de la tarjeta y la columna del total de alumnos, que sí cuenta a los sin evidencia, y «este» señala la cifra que va justo arriba. Solo cambia el verbo (DL-7).
- **G1-145 y G1-078 se quedan.** G1-145 describe el encabezado real del export, y «después del código» sería falso; G1-078 repetiría el verbo de «Usar el texto guardado», que hace lo contrario.
- **G4-027 conserva su sentido sin la orden nueva.** La segunda oración pasa a «La declaración queda pendiente hasta que la coordinación los defina.», con «pendiente», la palabra del sistema para la declaración que falta.
- **G4-088 conserva el nombre de la escala.** La regla del hallazgo de `mejora.spec.md` lo nombra con la escala de B40 de la plantilla, así que el hallazgo dice «nivel Satisfactorio o más» y la interpolación no cambia. La lente de verificabilidad proponía el número, que cambiaría esa regla sin un pedido.
- **P7 y el R-18 dicen «Declaración pendiente.» (G2-139 y G4-225).** El motivo `DECLARACION_PENDIENTE` vale para la declaración que falta y para la incompleta (`r17.py`, disponibilidad del R-17, y `r18.py`, `_Acciones`), y las dos pantallas lo muestran con las mismas palabras.
- **J-151.** «llegar a la meta» admite como sujeto a la sección y también al logro, porque «llegar a» con una cifra como sujeto es español corriente, y el semáforo rotula la columna «Logro».
- **J-152.** La franja de P7 (G2-143) se queda, porque es una instrucción con su razón y «_PROVISIONAL» es el sufijo literal del archivo. Las reglas y los escenarios que exigen el código o la orden reciben su enmienda fechada.
- **J-153.** El código sale de la franja y de los avisos, y queda en la Constancia de P4 (G1-018 y G1-019) y en la hoja Constancia del R-17 como dato de trazabilidad.
- **J-154.** Salen G1-099, G1-100 y la cifra que pedía la meta de G1-097 y G1-098. El equivalente de texto de la rejilla es el estado, la cifra y, si la sección no llega, cuántos alumnos le faltaron, y con la cifra de arriba ese dato da también cuántos pedía la meta. Cuando la sección llega, la marca de la meta queda como apoyo del dibujo, porque el Input de la spec 015 pide saber si llegó y cuántos le faltaron, no cuántos pedía. La regla de la rejilla del `MASTER.md` recibe ese cambio.
- **J-158.** En P4 la glosa visible va en el encabezado de la tabla, y el nombre accesible de la lista de tarjetas la lleva para el lector de pantalla, que lo anuncia antes de las tarjetas. Los títulos de las tarjetas, los consejos y «Qué corregir» se repiten o dependen de un rechazo, así que no la llevan. P2 nombra el PI solo en sus tarjetas y no la lleva. En P3 va en la primera línea de «Antes de subir», que existe cuando la sección tiene PI en su plan, y una sección sin plan no recibe el export (P7, G2-146).
- **AD-304 con un analizador de literales.** La prueba de US-233 recorre las cadenas con el analizador de `tests/spec008/cotejo_guia.ts` en el Front y con `ast` en el Back, sin comentarios ni docstrings, y suma una pasada de texto por las guías, el contrato, `frontend.md` y el `MASTER.md`. Las pruebas de cada historia sobre la salida (el texto de la pantalla, el nombre accesible, las celdas y el JSON) siguen siendo la prueba principal, porque una frase partida en dos cadenas escapa al analizador.
- **La línea de órdenes de `abet_carga` no cambia.** Es la herramienta del equipo de la spec 001 (T039), que no usan el profesor ni la coordinación, e imprime la huella y cada aviso y rechazo con su motivo como código (docstring de `abet_carga/__main__.py`). La prueba de US-233 la deja en su lista de excepciones.

### Historias que salen de la auditoría

| Historia | Viene de | Textos |
| --- | --- | --- |
| US-220 | C-220, con G3-001 de C-228 y G4-088 de C-221 | 8 |
| US-221 | C-221 | 10 |
| US-222 | C-222, con la leyenda leída como lista de C-230 | 6 |
| US-223 | C-223, con G1-039 y dos faltantes | 9 |
| US-224 | C-224 | 5 |
| US-225 | C-225, glosas | 7 |
| US-226 | C-225, término «export», con G1-031 y G1-165 | 5 |
| US-227 | C-226, con G1-019 | 8 |
| US-228 | C-227, enlaces a P4 | 4 |
| US-229 | C-227, avisos y ayudas | 5 |
| US-230 | C-228 y C-229, con G2-139 | 7 |
| US-231 | Faltante de la lente de verificabilidad | Guías del profesor |
| US-232 | C-231 | `MASTER.md` |
| US-233 | C-232 | Prueba de frases retiradas |

`textos.md` queda con 74 filas. 61 textos se reescriben (18 con maestro y 43 con edición mínima), 2 se quitan y 11 se quedan.
