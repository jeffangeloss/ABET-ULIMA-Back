# Feature Specification: Textos con las palabras de la Universidad de Lima, sin señales de redacción generada

**Feature Branch**: `docs/020-textos-sin-ia` del Back (spec), con la implementación en `feat/020-textos-sin-ia` del Back y del Front después de la aprobación
**Created**: 2026-12-10
**Status**: Propuesta. Se aprueba con el merge del PR de esta rama hacia `develop`, que Jefferson autoriza sin pedir el sí desde el 2026-12-06
**Input**: Jefferson, el 2026-12-10, con una captura de P4 «Cómo va su sección». «ese cuadro amarillo saldrá en el sistema? Insisto, borremos toda señal de IA. Creo que tengo skill que tienen redacción alineada a maestros y ya no son palabras generadas que hacen que se pierda la idea.»

## Épica

> **EP-20. Textos con las palabras de la Universidad de Lima (propuesta).** Los textos que el profesor y la coordinación leen en el sistema, en el R-17 y en el R-18 dicen lo correcto, pero varios lo dicen con construcciones de redacción generada, como la explicación con dos puntos, el sujeto inanimado que pide, el rótulo que describe la forma del dibujo, el código interno a la vista o la orden seca de un descargo. Esta épica reescribe esos textos con las construcciones de los documentos de la universidad, citadas con su lugar, o con una edición mínima del texto actual, sin cambiar lo que dicen, las cifras ni las condiciones que los muestran.

Convenciones de esta spec. Los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999. Los textos exactos de cada escenario salen de `textos.md`, la tabla única de la spec (AD-301), y los identificadores G1 a G4 y N-01 son los de esa tabla. `revision-historias.md` guarda el diagnóstico, los maestros, los resultados de las fases 1 y 2 y la auditoría.

Prefijos e identificadores. La épica es EP-20. Las historias empiezan en US-220, las decisiones de Jefferson en J-150, las del crítico en AD-300, los requisitos en FR-100, los criterios en SC-080 y las tareas en T150, porque la spec 019 corre en paralelo desde US-190, J-133, AD-253, FR-082, SC-054 y T100 sin un final conocido. La spec no abre rutas, pantallas, tablas ni migraciones, y no crea reglas en las specs vivas; las reglas que citan un texto que cambia reciben un cambio fechado.

Siglas y términos. Las de las specs 001 a 019 valen aquí. Un maestro es un texto escrito por una persona de la Universidad de Lima o un formato oficial de la universidad, y una edición mínima quita palabras, parte una oración con las mismas palabras, reordena, cambia un término por el del glosario o reutiliza las palabras de otro texto del sistema. Una señal es una construcción de la lista siguiente, que la revisión usa para decidir qué texto se reescribe.

| Señal | Qué es | Ejemplo vigente |
| --- | --- | --- |
| T01 | Dos puntos que explican o revelan dentro de una oración | «Pasó la meta por 2 alumnos: la meta pedía 20.» |
| T02 | Sujeto inanimado con verbo de persona | «la meta pedía 20», «La declaración espera a la Coordinación.» |
| T03 | Rótulo que describe la forma del dibujo y no su significado | «Lleno, llegó al nivel esperado» |
| T04 | Fragmento telegráfico, sin verbo o con una coma en lugar del verbo | «Vacío, no llegó» |
| T05 | Jerga o código interno a la vista | «conjunto R-2026-BORRADOR», `abet.v_r17_por_pi`, `SIN_CARGA_PUBLICADA` |
| T06 | Descargo en imperativo seco | «No usar como evidencia oficial.» |
| T07 | Calco o giro poco natural en el español de Lima | «Llegó justo», «Pasó la meta por» |
| T08 | Redundancia o «este» repetido en una oración | «1 alumno sin evidencia en este PI no entra en este porcentaje.» |
| T09 | Metadiscurso o relleno | «Tenga en cuenta que…» |
| T10 | Varios nombres para lo mismo | «archivo» y «export», «periodo» y «ciclo» en una misma ayuda |
| T11 | Sigla o anglicismo sin glosa en su primera aparición | «PI» sin «Indicador de Desempeño» |
| T12 | Tríada o negación en cola por efecto | «rápido, simple y seguro» |
| T13 | Tono de asistente, exclamación o celebración | «¡Listo!» |
| T14 | Guion largo, negrita en la prosa o mayúscula de título | «Subir Export De Blackboard» |
| T15 | Nominalización que esconde la acción | «la realización de la carga» |
| T16 | Frase que no se entiende sin leer el código o que pierde la idea | «Nivel 1: 3» sin decir qué se cuenta |

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| Textos del Front | 45 textos se reescriben y 2 se quitan, en P2 a P11, según `textos.md` | Los 10 textos del Front que `textos.md` marca «Se queda», los que la fase 1 deja igual y la franja de P7 (G2-143) |
| Mensajes y documentos del Back | 16 textos del R-17, del R-18, del aviso de puntaje, del hallazgo de la ruta 13, del 409 de la declaración, del 409 del R-18 propuesto y del 410 del enlace que ya no sirve | Los códigos de estado, las claves de las respuestas, `SIN_CARGA_PUBLICADA` y `DECLARACION_PENDIENTE` como claves, G4-122 y la línea de órdenes de `abet_carga` |
| Lógica del Front | El singular y el plural de cinco textos (FR-102), la frase de alumnos, que sale solo cuando a la sección le faltan alumnos, y la rejilla con su leyenda, que dependen solo de que haya cuadritos (AD-300) | La bandera `provisional`, `franjaProvisional()` como función, las cifras de la ruta 13, `pasa_la_meta_por` en el contrato y el orden de P4 |
| Lógica del Back | El singular y el plural de G4-161 y G4-065, el texto de los dos motivos de la hoja Constancia del R-18, que sale de un mapa desde su clave, y el encabezado de las columnas M a Q del R-17, que se ajusta en varias líneas con el ancho de hoy (FR-108) | `ESCALA` de `abet_carga/resultados.py` y el cálculo de cada cifra |
| R-17 y R-18 | Los textos de la franja, de la tabla ampliada, de la hoja Constancia y del origen de las cifras | Las celdas de la plantilla oficial, los textos «¡Felicidades!…» que copian su fórmula, las cifras, el sufijo `_PROVISIONAL`, el código del conjunto y los demás códigos que BR-R17-09 fija en la hoja Constancia (J-153) |
| Documentos | Cambio fechado, antes del código, de las reglas y los documentos que citan un texto que cambia (FR-105), y una sección de textos nueva en el `MASTER.md` (US-232) | Las decisiones vigentes de las specs 001 a 019 que esta spec no enmienda |
| Base, vistas, migraciones, rutas y contrato de claves | Nada | Todo |

## Clarifications

### Session 2026-12-10

- Q: ¿El cuadro amarillo saldrá en el sistema? → A: Sí. En la rama principal de Neon, que sirve a Production, los dos conjuntos de reglas son `R-2026-BORRADOR` en `BORRADOR` y `TRATO_SIN_EVIDENCIA` sigue `PENDIENTE`, así que la franja sale con la primera carga de cualquier sección y se va sola cuando la coordinación apruebe las reglas, sin cambiar código. La franja se queda, porque evita que un resultado con reglas en borrador se use como oficial, y su texto pierde el código del conjunto y la orden de no usar (J-152 y J-153).
- Q: ¿Qué texto se reescribe? → A: El que tiene una señal de la lista. Jefferson pide «redacción alineada a maestros» y que no queden «palabras generadas que hacen que se pierda la idea», así que la construcción nueva sale de un maestro citado con su lugar o es una edición mínima del texto actual, y un texto sin señales se queda igual aunque otro lo diría distinto.
- Q: ¿Se reescriben los títulos del tablero de Power BI de la coordinación y las celdas de las plantillas del R-17 y del R-18? → A: No. Son maestros, y P8 a P10 los copian a propósito (spec 011).
- Q: ¿Por qué la frase de la sección que pasó la meta se quita en lugar de reescribirse? → A: Jefferson pidió saber «si llegó a la meta y cuántos alumnos le faltaron», ningún maestro dice el excedente sin calco, y el estado «Llegó a la meta de M %» ya dice que la sección llegó. La cifra que pedía la meta sale también de la frase de los faltantes, porque la cifra de la tarjeta y los alumnos que faltaron ya la dan (J-154).
- Q: ¿Dónde se explican las siglas PI y SO? → A: Una vez por pantalla, con la forma de la plantilla del R-17. En P3 va en la primera línea de «Antes de subir», en P4 en el encabezado de la tabla de niveles y en el nombre accesible de la lista de tarjetas, y en P6 en su título y en su párrafo de entrada. El menú, los botones que repiten su rótulo, los títulos de las tarjetas, los consejos y P2 no la llevan (J-158).
- Q: ¿Cambia la franja de P7? → A: No. «Estos R-17 son provisionales. Cuando se publique el definitivo, borre en Blackboard el archivo que termina en _PROVISIONAL.» (G2-143) da una instrucción con su razón, y «_PROVISIONAL» es el sufijo literal del archivo que la coordinación busca en Blackboard (J-152).
- Q: ¿Cambia la línea de órdenes de `abet_carga`? → A: No. Es la herramienta del equipo de la spec 001 (T039), que no usan el profesor ni la coordinación, e imprime la huella y cada aviso y rechazo con su motivo como código (`abet_carga/__main__.py`). La prueba de US-233 la deja en su lista de excepciones.
- Q: ¿Por qué la hoja Constancia del R-17 conserva códigos como TRATO_SIN_EVIDENCIA o PUNTAJE_MAXIMO_DISTINTO? → A: BR-R17-09 los fija como datos de trazabilidad de la carga, igual que el código del conjunto (J-153), y cada aviso y rechazo lleva al lado su mensaje en palabras. La fase 1 los había mantenido sin comprobarlo (G4-156, G4-162 y G4-163), y la revisión de esta spec lo comprobó en `abet_carga/r17.py`.

## User Scenarios & Testing *(mandatory)*

Las historias salen de la auditoría de `revision-historias.md`. De las trece candidatas, C-225 y C-227 se parten, C-228 y C-229 se unen y C-230 sale, y un faltante de la lente de verificabilidad agrega las guías del profesor (US-231), así que quedan catorce. Cada historia nombra las filas de `textos.md` que cambia, y los escenarios citan los textos de esas filas.

### US-220: La franja y los hallazgos dicen «reglas de la carrera» sin el código del conjunto (Priority: P1)

Como profesor que abre el resultado de su carga mientras las reglas de la carrera siguen en borrador, quiero que la franja amarilla diga solo que los resultados son provisionales y por qué, sin el código interno del conjunto ni una orden seca, para entenderla con una sola lectura.

**Why this priority**: Es el «cuadro amarillo» de la pregunta de Jefferson. En la rama principal de Neon las reglas siguen en `BORRADOR`, así que la franja sale con la primera carga de cualquier sección, en P4, P6, P8 a P10 y la celda B7 del R-17.

**Independent Test**: Vitest abre P4 con la respuesta simulada de la 412 de 450002 y reglas en borrador, y encuentra la franja «Resultados provisionales. Las reglas de la carrera aún no están aprobadas.», sin «R-2026-BORRADOR» ni «No usar como evidencia oficial».

**Base**: `abet.v_r17_por_pi` (columna `provisional`) y `abet.conjunto_reglas` (`estado`), sin cambios. `franjaProvisional()` de `src/servicios/formato.ts` y `src/componentes/Franja.tsx` del Front, y la franja de `abet_carga/r17.py`, `redactar_hallazgo()` de `abet_carga/resultados.py` y el 409 de `app/rutas/mejora.py` del Back. Filas G1-140, G1-141, G3-001, G4-133, G4-134, G4-027, G4-086 y G4-088.

**Pantalla**: P4 «Resultado de la carga», P6, P8 a P10 y la hoja del R-17.

**Acceptance Scenarios** (`franja_y_hallazgos.feature`): la franja de P4 y P6 con reglas en borrador; la franja con reglas aprobadas que no definen todos los parámetros; la celda B7 del R-17 en los dos casos, con la Constancia que conserva el código; la franja de P8 a P10; el 409 de la declaración con reglas sin meta; el hallazgo de un PI sin meta y el de un PI con cifras.

---

### US-221: La respuesta de la meta en P4 dice si la sección llegó y cuántos alumnos le faltaron (Priority: P1)

Como profesor que lee «Cómo va su sección», quiero que cada tarjeta diga si mi sección llegó a la meta y, si no llegó, cuántos alumnos le faltaron, sin dos puntos ni una meta que «pide», para entender la respuesta sin releerla.

**Why this priority**: Es la frase de la captura («Pasó la meta por 2 alumnos: la meta pedía 20.») y la respuesta que Jefferson pidió en la spec 015, «si llegó a la meta y cuántos alumnos le faltaron».

**Independent Test**: Vitest abre P4 con la 412 de 450002 y encuentra en la tarjeta de 5.2 «Le faltaron 3 alumnos para llegar a la meta.», y en las de 5.1 y 5.3, que llegan, la rejilla sin frase de alumnos, con la leyenda antes de las tarjetas.

**Base**: ninguna tabla. Las cifras de la ruta 13 (`alumnos_para_la_meta`, `faltan_para_la_meta` y `pasa_la_meta_por`), sin cambios en el contrato. `fraseDeAlumnos()`, `alumnosSinEvidencia()` y `avisosDeRechazos()` de `src/servicios/meta.ts`, `hayRejilla` de `ComoVaSuSeccion.tsx`, el dibujo de `TarjetaDeLaMeta.tsx` y la fila de P6 de `MisLogros.tsx`. Filas G1-097 a G1-106. La spec 015 recibe su enmienda fechada antes del código en FR-008, FR-009, FR-011, FR-012, FR-013, J-98, J-99, la primera pregunta de Clarifications y los escenarios de `respuesta_de_la_meta.feature`, `meta_en_mis_logros.feature` y `alumnos_que_no_cuentan.feature`.

**Pantalla**: P4 «Resultado de la carga» y P6, a 375 y 1100 px.

**Acceptance Scenarios** (`respuesta_de_la_meta_sin_excedente.feature`): la sección que no llega dice cuántos alumnos le faltaron; el singular; la sección que llega no lleva frase y conserva su rejilla y su leyenda; P6 dice lo mismo; los alumnos sin evidencia; los alumnos rechazados por el nivel; desde 61 calificados la tarjeta dice lo mismo sin rejilla; el humo a 375 y 1100 px.

> **Cambio del 2026-12-10, spec 021 (US-242 y US-247).** Las tarjetas salen de P4. Se retiran los escenarios de la tarjeta, de su rejilla y del excedente, y los de la frase en singular, de los alumnos sin evidencia y del aviso de rechazos pasan al panel de cada PI y a la tabla de niveles. «P6 dice lo mismo que la tarjeta en cada PI» pasa a llamarse «P6 dice lo mismo que el panel de P4 en cada PI».

---

### US-222: La leyenda de la rejilla y la del semáforo dicen qué significa cada muestra (Priority: P1)

Como profesor que mira los cuadritos y los colores de P4, quiero que cada muestra de la leyenda diga qué significa y no cómo se dibuja, para leer la rejilla y el semáforo sin adivinar.

**Why this priority**: La leyenda sale en la captura de Jefferson («Lleno, llegó al nivel esperado», «Borde grueso, ahí se cumple la meta») y describe la forma del dibujo, la señal T03.

**Independent Test**: Vitest abre P4 con la 412 y encuentra la lista «Leyenda de los cuadritos» con cuatro elementos, «Alumno que llegó al nivel esperado», «Alumno que a la sección le faltó para llegar a la meta», «Otro alumno que no llegó al nivel esperado» y «Alumno con el que la sección llega a la meta», en ese orden.

**Base**: ninguna tabla. `MUESTRAS` y `LeyendaDeLaRejilla` de `TarjetaDeLaMeta.tsx`, `leyendaDelSemaforo()` de `src/servicios/mejora.ts`, la fila «Leyenda de la rejilla» del `MASTER.md`, la guía de Ambiental y el escenario de la leyenda de `respuesta_de_la_meta.feature` de la spec 015, con su enmienda fechada. Filas G1-049 a G1-052, G1-133 y G1-134.

**Pantalla**: P4 «Resultado de la carga».

**Acceptance Scenarios** (`leyendas.feature`): la leyenda de la rejilla, leída como lista; ningún rótulo describe un borde ni un relleno; la leyenda del semáforo de dos colores; la de tres colores.

> **Cambio del 2026-12-10, spec 021 (US-242).** La leyenda de los cuadritos sale de P4 con la rejilla, y de esta historia sigue vigente la leyenda del semáforo.

---

### US-223: Las cifras de P4, P6 y el R-17 dicen de qué alumnos hablan (Priority: P2)

Como profesor que lee la tabla de niveles de P4, P6 o el R-17, quiero que cada encabezado y cada cifra digan qué alumnos cuentan, para no confundir el porcentaje sobre los calificados con el porcentaje sobre el total.

**Base**: `abet.v_r17_por_pi` (`n_esperado_o_superior`, `n_total` y `n_sin_evidencia`), sin cambios. El arreglo de encabezados de `ComoVaSuSeccion.tsx`, `cifraDelLogro()`, `RepartoPorNivel` y `textoDeLaFila()` de `MisLogros.tsx`, `textoDelEstado()` de `src/servicios/mejora.ts`, el ayudante `alumnos()` de `formato.ts`, y `ENCABEZADOS_DE_FRECUENCIAS` con `_frecuencias()` de `abet_carga/r17.py`. Filas G1-039, G1-044, G4-131, G1-045, G4-132, G2-105, G2-114, G2-107 y G1-131.

**Pantalla**: P4, P6 y la tabla ampliada del R-17.

**Acceptance Scenarios** (`cifras_con_su_unidad.feature`): los encabezados de la tabla de P4; los encabezados de la tabla ampliada del R-17, sin ensanchar sus columnas; los dos porcentajes de P6 con uno y con varios alumnos sin evidencia; los conteos por nivel de P6 con su unidad; un PI sin calificaciones en P4 y en P6.

---

### US-224: P3 y la Constancia llaman «nivel» al dato de 1 a 4 (Priority: P2)

Como profesor que prepara su columna en Blackboard, quiero que las ayudas de P3, la ayuda de rechazos y el aviso de la Constancia llamen «nivel» al valor de 1 a 4, como P4, P6 y el R-17, para no pensar que «nota», «valor» y «nivel» son tres datos distintos.

**Base**: `LINEAS_FIJAS_ANTES_DE_SUBIR` y el consejo de `NIVEL_FUERA_DE_ESCALA` en `QUE_CORREGIR_FILA`, de `src/servicios/ayudas.ts` del Front, y `_aviso_de_puntaje()` de `abet_carga/constancia.py` del Back. Filas G1-146, G1-147, G1-159 y G4-065, y G1-145, que se queda.

**Pantalla**: P3 «Subir export», P4 y la hoja Constancia del R-17.

**Acceptance Scenarios** (`nivel_en_p3_y_constancia.feature`): «Antes de subir» dice «nivel» y conserva la línea del nombre de la columna; el consejo de las filas con un nivel fuera de 1 a 4; el aviso de puntaje con 4,5 puntos, con 1 punto y con un puntaje que el sistema no admite.

---

### US-225: PI y SO llevan su nombre completo una vez por pantalla (Priority: P2)

Como profesor nuevo en la medición ABET, quiero leer una vez en cada pantalla qué son un PI y un SO, con los nombres de la plantilla del R-17, para no depender de que alguien me lo explique.

**Base**: ninguna tabla. `tituloDeLogros()` de `src/servicios/rotulos.ts`, `lineasAntesDeSubir()` de `ayudas.ts`, la lista de tarjetas de `ComoVaSuSeccion.tsx` y el párrafo de entrada de `MisLogros.tsx`. Filas G1-036, G1-150, G2-126 y N-01, y G1-033, G2-059 y G2-129, que se quedan (J-158).

**Pantalla**: P2, P3, P4 y P6.

**Acceptance Scenarios** (`siglas_y_export.feature`): la primera línea de «Antes de subir» con uno y con varios PI; P4 glosa el PI en el encabezado de la tabla y en el nombre de la lista; P6 glosa el SO en su título y el PI en su párrafo de entrada, con G1-039 de US-223 como la glosa visible de P4; el menú, el botón de P4 y las tarjetas de P2 siguen sin glosa.

> **Cambio del 2026-12-10, spec 021 (US-242).** La lista de tarjetas sale de P4, así que su nombre accesible desaparece y queda la glosa del encabezado de la tabla de niveles. El escenario «P4 explica el PI en el encabezado de la tabla y en el nombre de la lista de tarjetas» pasa a llamarse «P4 explica el PI en el encabezado de la tabla de niveles».

> **Cambio del 2026-12-11, spec 021 (J-181, US-300).** La sección de P4 vuelve a tener una lista, la de la tarjeta del logro de cada PI, con el nombre accesible «El logro de cada Indicador de Desempeño (PI) frente a la meta». La glosa del encabezado de la tabla sigue siendo la única que explica el PI en esa sección, y el escenario «P4 explica el PI en el encabezado de la tabla de niveles» suma el paso de la única lista.

---

### US-226: El export lleva «de Blackboard» en su primera aparición y un solo nombre después (Priority: P2)

Como profesor que sube su export, quiero que el sistema lo llame «export de Blackboard» la primera vez y «export» después, nunca «archivo» en la misma ayuda, para saber que todos los textos hablan del mismo archivo.

**Base**: `PASOS` de `MisSecciones.tsx`, `lineaSinPlan()` de `Avance.tsx`, el botón de la carga rechazada de `ResultadoCarga.tsx` y `CORREGIR_SIN_FILAS_ACEPTADAS` de `ayudas.ts`. Filas G2-051, G2-146, G2-147, G1-031 y G1-165.

**Pantalla**: P2, P4 y P7.

**Acceptance Scenarios** (`siglas_y_export.feature`): el primer paso de P2; el aviso de P7 con una y con varias secciones sin plan; el botón de la carga rechazada en P4 y su consejo cuando no tiene filas aceptadas.

---

### US-227: La Constancia y el R-17 dicen de dónde salen sus datos sin jerga técnica (Priority: P2)

Como profesor que guarda la Constancia de su carga, quiero que la huella, la frase de origen y las columnas de PI se lean sin términos de la base ni del export, para entender qué dice cada fila.

**Base**: la Constancia de `ResultadoCarga.tsx` y la lista de `Cargas.tsx` del Front, y la hoja Constancia de `abet_carga/r17.py` (`_columna()` y la frase final) del Back. Filas G1-017, G2-098, G4-152, G4-123, G4-161 y G1-019, y G1-016 y G4-122, que se quedan.

**Pantalla**: P4, P5 «Cargas» y la hoja Constancia del R-17.

**Acceptance Scenarios** (`constancia_y_enlaces.feature`): la Constancia de P4 con la huella y con «(provisional)» en minúsculas junto al código del conjunto; la huella en P5; la hoja Constancia del R-17 con la huella, la frase de origen y las columnas de PI en singular, en plural y sin puntaje.

---

### US-228: Los botones que abren P4 dicen «resultado» (Priority: P3)

Como profesor que vuelve a una carga desde otra pantalla, quiero que el botón que abre P4 hable del resultado, como el título de P4, para saber a dónde me lleva.

**Base**: los botones de `Cargas.tsx`, `MisLogros.tsx` y `Avance.tsx`. Filas G2-100, G2-118 y G2-160, y G1-078, que se queda.

**Pantalla**: P5, P6 y P7.

**Acceptance Scenarios** (`constancia_y_enlaces.feature`): P5 y P7 abren P4 con «Ver resultado»; P6 abre P4 con un nombre único por sección.

---

### US-229: Los avisos del enlace vencido, del periodo y del .zip dicen la acción con sus pasos (Priority: P3)

Como profesor o coordinación que sigue una indicación del sistema, quiero que cada aviso diga la condición y la acción en su orden, un paso por oración, para seguirla sin releer.

**Base**: el 410 de `app/activacion.py` del Back, y `ActivarCuenta.tsx`, el aviso de periodo de `MisSecciones.tsx` y las instrucciones del .zip de `Avance.tsx` del Front. Filas G2-030, G4-017, G2-042 y G2-142, y G2-046, que se queda.

**Pantalla**: P11 «Activar cuenta», P2 y P7.

**Acceptance Scenarios** (`constancia_y_enlaces.feature`): el enlace vencido en la API y en P11; el aviso de otro periodo en P2; las instrucciones del .zip en P7.

---

### US-230: El tablero, P7 y el R-18 dicen cada condición con palabras y no con códigos (Priority: P2)

Como coordinación que lee el tablero, el avance y el R-18 propuesto, quiero que cada motivo y cada aviso digan la condición con palabras, sin códigos internos ni el nombre de una vista de la base, para entenderlos sin el equipo técnico.

**Base**: `abet.v_r17_por_pi` y `abet.mejora_declaracion`, sin cambios. `CursoSinCargas` de `src/servicios/tablero.ts` y `MOTIVO` de `Avance.tsx` del Front, y el 409 de `app/rutas/resumen_curso.py`, `ORIGEN` y los motivos `SIN_CARGA_PUBLICADA` y `DECLARACION_PENDIENTE` de `abet_carga/r18.py` del Back. Los motivos siguen como claves internas y un mapa da su texto (AD-300). Filas G3-008, G4-015, G4-177, G4-224, G4-225 y G2-139, y G3-042, que se queda.

**Pantalla**: P7 «Avance del registro», P8 «Resumen del curso», P9, P10 y la hoja Constancia del R-18.

**Acceptance Scenarios** (`coordinacion.feature`): el curso sin cargas publicadas en el tablero; el 409 del R-18 propuesto de un curso de varias carreras, en P8; la hoja Constancia del R-18 con el origen y los motivos en palabras; P7 dice «Declaración pendiente.» con la declaración que falta y con la incompleta.

---

### US-231: Las guías del profesor citan los textos nuevos (Priority: P2)

Como profesor que aprende el sistema con la guía de su carrera, quiero que la guía cite las mismas frases que veo en pantalla, para no buscar un texto que ya no existe.

**Base**: `docs/capacitacion/guia_ambiental.md` y `guia_quimica.md` del Front, con el cotejo de `tests/spec013/guia_del_profesor_ambiental.test.ts` y `tests/spec008/guia_y_privacidad.test.ts`.

**Pantalla**: ninguna. Las dos guías.

**Acceptance Scenarios** (`documentos_y_guardas.feature`): cada cita entre comillas de las dos guías existe en el código o en el contrato; ninguna guía cita una frase retirada.

---

### US-232: El MASTER.md fija los términos y la lista de chequeo de los textos (Priority: P3)

Como persona que escribe la próxima pantalla, quiero que el `MASTER.md` diga qué término usar para cada concepto y qué señales revisar, para que los textos nuevos no vuelvan a las construcciones que esta spec quita.

**Base**: `design-system/abet-ulima/MASTER.md` del Front (filas de la rejilla y de la leyenda, una sección de textos nueva y la lista de chequeo de la sección 5), con `ui-con-nombre` y `ui-ux-pro-max`.

**Pantalla**: ninguna. El sistema de diseño.

**Acceptance Scenarios** (`documentos_y_guardas.feature`): la sección de textos trae una fila por decisión J-150 a J-158 con su maestro o «sin maestro»; la lista de chequeo nombra T01 a T16; las filas de la rejilla y de la leyenda dicen los textos nuevos.

---

### US-233: Una prueba impide que vuelva una frase retirada (Priority: P3)

Como equipo, quiero una prueba que falle si una frase retirada por esta spec vuelve a una cadena del código o a un documento del sistema, para que el cambio no se pierda en la próxima spec.

**Base**: una lista cerrada de frases completas en cada repositorio, el analizador de `tests/spec008/cotejo_guia.ts` en el Front y `ast` de Python en el Back (AD-304).

**Pantalla**: ninguna.

**Acceptance Scenarios** (`documentos_y_guardas.feature`): ninguna cadena del código trae una frase retirada; una cadena con una frase retirada hace fallar la prueba y un comentario no; ningún documento del sistema trae una frase retirada.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-100** Cada texto de `textos.md` con texto nuevo pasa a ese texto en el archivo y la función que nombra su fila, con las mismas variables entre llaves, salvo las que la fila quita, y cada texto marcado «Se queda» no cambia.
- **FR-101** Fuera de los textos que se quitan y de la lógica de AD-300, ningún texto cambia lo que dice, sus cifras, las condiciones que lo muestran ni a quién se muestra. La API, la base, las vistas, las consultas de control y el contrato de claves siguen iguales, y la bandera `provisional` se calcula como hoy.
- **FR-102** Donde la cifra de un texto puede valer 1 (G1-150, G2-105, G2-114, G2-107 y G1-131 en el Front, y G4-161 y G4-065 en el Back), el código elige el singular o el plural. En el Front, los conteos de alumnos usan el ayudante `alumnos(n)` de `src/servicios/formato.ts`.
- **FR-103** Las frases de la sección que llega a la meta (G1-099 y G1-100) y la cifra que pedía la meta (G1-097 y G1-098) salen. `fraseDeAlumnos()` devuelve una frase solo cuando a la sección le faltan alumnos, la rejilla de cuadritos y su leyenda dependen solo de que haya cuadritos, y P6 escribe la frase solo en los PI que no llegan (J-154).
- **FR-104** La franja del R-17 dice lo mismo que la de P4 y P6, con «R-17 PROVISIONAL» en lugar de «Resultados provisionales», y P8 a P10 dicen lo mismo con «Cifras provisionales». La franja de P7 (G2-143) no cambia (J-152).
- **FR-105** Antes del código reciben un cambio fechado con el texto nuevo las reglas de las specs vivas `r17`, `r18`, `resultados`, `mejora`, `carga-export` y `avance` del Back, los 24 `.feature` de las specs 001 a 018 que citan un texto que cambia (lista en `plan.md`), la spec 015 en sus requisitos y decisiones, la spec 004 en su historia de la franja (US-41), `plantillas/README.md` del Back y, en el Front, `docs/03-api/contrato.md`, `docs/01-arquitectura/frontend.md`, las dos guías de `docs/capacitacion/`, el ADR-008 y el `MASTER.md`, y `docs/specs/feature-index.md` recibe el título nuevo de P6. El cotejo de las guías sigue en verde.
- **FR-106** Ningún texto nuevo trae un nombre de persona, un correo ni un código de estudiante, y ningún documento de la spec cita un maestro con datos personales (AGENTS.md, regla 6).
- **FR-107** Cada texto que cambia tiene una prueba sobre su salida (el texto de la pantalla, el nombre accesible, la celda del R-17 o del R-18, o el JSON de la API) que falla primero con el texto actual y pasa después con el nuevo. Un texto que hoy ninguna prueba afirma, marcado «(prueba nueva)» en `textos.md`, recibe la suya antes del cambio.
- **FR-108** El encabezado de la tabla ampliada del R-17 se ajusta en varias líneas dentro del ancho que sus columnas tienen hoy, 10 caracteres de M a O, 23 en P y 19 en Q, y su fila crece lo necesario para mostrarlo entero.

## Success Criteria *(mandatory)*

- **SC-080** Cada escenario de los `.feature` de esta spec tiene su prueba y pasa.
- **SC-081** La suite del Back, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida que den sus corridas de `develop` antes del cambio, más las pruebas nuevas y menos ninguna.
- **SC-082** El R-17 y el R-18 de las cargas de prueba salen con las mismas cifras que antes, celda por celda, y solo cambian los textos de `textos.md`.
- **SC-083** Hay capturas de antes y después de P4 a 375 y a 1100 px con la API simulada y datos inventados, fuera de git.
- **SC-084** La prueba de US-233 falla con su mutante, una cadena del código que trae una frase retirada, y no falla con la misma frase en un comentario ni en `abet_carga/__main__.py`, su excepción.

## Decisiones abiertas

| ID | Tema | Valor tras la auditoría | Decide |
| --- | --- | --- | --- |
| J-150 | Término del valor de 1 a 4 | «nivel» en P3, P4, P6, los avisos y la Constancia; «nota» queda para la nota sobre 20 y la del instrumento | Jefferson |
| J-151 | Verbo de la meta | «llega» o «no llega» a la meta, con la sección como sujeto en P4 y P6 y con el logro como sujeto en el semáforo | Jefferson |
| J-152 | Franja provisional | La de P4, P6, P8 a P10 y el R-17 se queda sin el código del conjunto y sin «No usar como evidencia oficial.», la de P7 (G2-143) no cambia, y las reglas y los escenarios que exigen el código o la orden reciben su enmienda fechada | Jefferson |
| J-153 | Conjunto de reglas a la vista | El código sale de la franja y de los avisos y queda en la Constancia de P4 (G1-018 y G1-019) y en la hoja Constancia del R-17, con los demás códigos que fija BR-R17-09, como datos de trazabilidad | Jefferson |
| J-154 | Frase del excedente | Salen G1-099, G1-100 y la cifra que pedía la meta de G1-097 y G1-098. El equivalente de texto de la rejilla es el estado, la cifra y, si la sección no llega, cuántos alumnos le faltaron | Jefferson |
| J-155 | «faltar» | Con la sección como la que no tiene los alumnos o con los alumnos como lo que falta, nunca con un alumno como sujeto de «faltó» | Jefferson |
| J-156 | Alumnos sin evidencia | «sin evidencia», con «no ha sido considerado» o «no han sido considerados», y la unidad «alumno» o «alumnos» junto a cada conteo | Jefferson |
| J-157 | Leyendas | Dicen qué significa cada muestra, sirven para cualquier meta y se entienden solas | Jefferson |
| J-158 | Glosas de PI y SO | Una vez por pantalla, con la forma de la plantilla del R-17. En P3, la primera línea de «Antes de subir»; en P4, el encabezado de la tabla de niveles y el nombre accesible de la lista de tarjetas; en P6, el título y el párrafo de entrada. P2, el menú, los botones, los títulos de las tarjetas y los consejos no la llevan | Jefferson |
