# Plantilla del R-17

Esta carpeta guarda la plantilla del R-17, el reporte de medición de los indicadores de desempeño (performance indicators, PI) de una sección, y el logotipo que `abet_carga/r17.py` le vuelve a insertar (T034 y T035 de `specs/001-mvp-carga-r17/tasks.md`). `R017_ambiental_general.xlsx` es la hoja «Cursos de Carrera» de la plantilla oficial de Ingeniería Ambiental, vaciada de todo dato, y `R017_logotipo.png` es su logotipo en formato de gráficos de red portátiles (Portable Network Graphics, PNG). Las reglas de negocio (business rules, BR) que la plantilla sirve están en `specs/features/r17/r17.spec.md`, de BR-R17-02 a BR-R17-08.

## Origen

La fuente es «Plantilla Base - Final.xlsx», el libro de la carrera que vive en la carpeta `infodata/` del proyecto, fuera de este repositorio, y que nunca se versiona. El vaciado trabaja sobre una copia hecha con `cp`, cuya huella SHA-256 (Secure Hash Algorithm de 256 bits) es `a46e9353ff1ba1c6f022f1e7e4f376b0cb72f6bd61c6484222f0cb4cbafef4d0`, y la fuente queda sin cambios. Lo hace el 2026-10-28 un guion de un solo uso con openpyxl 3.1.5 y Pillow 12.3.0, que no se versiona porque lee el archivo real. Sus pasos son estos, en orden.

1. Comprueba la huella de la copia y no escribe nada si no coincide.
2. Reguarda con Pillow el logotipo de `xl/media/image1.png` desde sus píxeles, sin los trozos `sRGB`, `gAMA` ni `pHYs`, como `R017_logotipo.png`.
3. Abre la copia con `openpyxl.load_workbook(keep_links=False)`, borra las otras cuatro hojas y retira de «Cursos de Carrera» la imagen, los comentarios y las validaciones de datos.
4. Vacía las 15 celdas con datos o fórmulas que lista la tabla de abajo y deja la selección en A1. Si queda un valor fuera de los 32 rótulos, se detiene sin escribir la plantilla.
5. Fija el creador y el último autor en «ABET_SIS_MED» y la creación y la modificación en `2026-10-28T00:00:00Z`, guarda y reescribe el zip con la fecha fija 1980-01-01 en cada parte, así que dos corridas dan los mismos bytes.

Una segunda corrida del mismo día, sobre una copia nueva con la misma huella, da los mismos bytes, con la huella `2ff9e4ade2c3c3a5f0f03d81dadc23527095ebe87565576a61e2fc8ca2ed6a95` para la plantilla y `cf6e379b3b750eede86aacecfff5b63023766bc1e0e7cb4829decd81831611e3` para el logotipo.

El libro resultante tiene 11 partes, que son `[Content_Types].xml`, `_rels/.rels`, `docProps/app.xml`, `docProps/core.xml`, `xl/workbook.xml` con su `.rels`, `xl/styles.xml`, `xl/theme/theme1.xml`, `xl/worksheets/sheet1.xml` con su `.rels` y `xl/tables/table1.xml`. Los 32 rótulos van como texto dentro de la hoja, porque openpyxl 3.1.5 escribe las cadenas en línea y no crea `xl/sharedStrings.xml`. Fuera de los rótulos, las partes traen solo textos de estructura, que son las dos propiedades fijas, el nombre y la versión de openpyxl, los tres umbrales de los formatos condicionales y los nombres de la hoja, de la tabla, de sus columnas y de su estilo, de dos estilos de celda y del tema de Office.

## Lo que se retiró

La tabla cuenta lo retirado por categoría, sin copiar ningún valor. La tabla de estudiantes y las celdas de la cabecera ya vienen vacías en la fuente, y el libro entero no trae correos, firmas, fechas en sus celdas ni números de 8 dígitos.

| Categoría | Cantidad | Dónde estaba |
| --- | --- | --- |
| Hojas | 4 | La hoja de cursos Capstone, la base de asignaturas con sus resultados del estudiante (student outcomes, SO), la matriz de asignaturas con competencias e instrumentos y la hoja de PI con su rúbrica, con 535 textos, 306 números, 208 fórmulas, 3 tablas, 2 comentarios, 1 imagen, 4 validaciones y 6 formatos condicionales en total |
| Fórmulas de «Cursos de Carrera» | 8 | Dos búsquedas con `#REF!` (D8 y C17), tres mensajes del plan de acción (H24 a H26) y tres conteos (M24 a M26) |
| Textos del instrumento de un curso | 3 | E17, G17 y C24 |
| Metas escritas como número | 3 | G24 a G26 |
| Texto suelto fuera del reporte | 1 | J41, un texto que forma parte de un encabezado de la tabla de la hoja de Capstone |
| Validaciones de datos con `#REF!` | 2 | Listas de D9:I9 y de F43:F184 |
| Comentarios | 2 | D8 y B15, de 1 autor, con su dibujo en lenguaje de marcado vectorial (Vector Markup Language, VML) |
| Imágenes | 1 | El logotipo, que pasa a `R017_logotipo.png` |
| Propiedades con personas | 3 | El creador y el último autor de `docProps/core.xml` y la empresa de `docProps/app.xml` |
| Fechas | 2 | La creación y la modificación del libro, reemplazadas por la fecha fija |
| Rastros del archivo | 2 | La ruta absoluta (`absPath`) y el identificador de coautoría (`revisionPtr`) de `xl/workbook.xml` |
| Identificadores de revisión | 56 | Los atributos `xr:uid`, `xr2:uid` y `xr3:uid` de la vista del libro, las 5 hojas, las 6 validaciones, las 4 tablas con sus 4 filtros, sus 32 columnas y los 4 comentarios |
| Partes del zip | 24 de 35 | Las hojas retiradas con sus relaciones y tablas, los dos dibujos con su VML y la imagen, los comentarios, tres configuraciones de impresora (`printerSettings`), la cadena de cálculo (`calcChain.xml`) y las 297 cadenas compartidas del libro entero (`xl/sharedStrings.xml`) |

## Lo que trae la hoja original y lo que openpyxl pierde

La tabla resume el inventario de «Cursos de Carrera» parte por parte del zip y lo que hace openpyxl 3.1.5 al guardar, comprobado el 2026-10-28 con una ida y vuelta de la copia. Con Pillow instalado, openpyxl conserva las imágenes y los gráficos que sabe leer, y pierde siempre las formas, así que lo único que pierde de esta hoja son rastros sin efecto visible.

| Pieza de la hoja original | Cantidad | Qué hace openpyxl al guardar | Qué queda en la plantilla |
| --- | --- | --- | --- |
| Imagen del logotipo, en `xl/drawings/drawing2.xml`, que comparte `xl/media/image1.png` con la hoja de Capstone | 1 | La conserva con los mismos bytes y la misma ancla, sin sus extensiones de Office 2010 (`a16:creationId`, `a14:useLocalDpi` y `a14:hiddenFill`). Sin Pillow la descarta sin aviso | Nada, porque `r17.py` inserta `R017_logotipo.png` y la salida tiene un solo logotipo |
| Gráficos | 0 | Conserva los que sabe leer | Nada |
| Formas de dibujo | 0 | Las pierde siempre | Nada |
| Comentarios, con 2 formas de nota en su VML | 2 | Los conserva y rehace su VML | Nada |
| Validaciones de datos, las dos con `#REF!` | 2 | Las conserva | Nada |
| Formatos condicionales, en E24:F26 y M26 | 7 reglas | Las conserva. La regla de prioridad 4 de E24:F26 pasa del estilo diferencial 43 al 13, que es idéntico, y tres estilos pierden `patternType="none"` y dos `<i val="0"/>`, sin cambio visible porque E24:F26 no tiene relleno ni cursiva | Las 7 reglas |
| Tabla `Tabla26` | 1 | La conserva | La tabla |
| Configuración de impresora (`printerSettings1.bin`) | 1 | La pierde, junto con el `r:id` de `pageSetup` | La página A4 vertical de `pageSetup` |
| Atributos `xr:uid`, `x14ac:dyDescent` y `spans` | Varios | Los pierde, sin cambio visible | Nada |

La plantilla conserva además los 32 rótulos, las 45 celdas combinadas, los anchos de las columnas A a L, los altos de las filas, el estilo de cada celda, la vista sin cuadrícula al 90 % y el color de la pestaña. Una comparación celda por celda de la fuente y la plantilla, del 2026-10-28, no encuentra ningún estilo distinto.

## Logotipo

`R017_logotipo.png` mide 176 × 173 píxeles en modo RGBA (rojo, verde, azul y transparencia) y trae solo los trozos `IHDR`, `IDAT` e `IEND`, con los mismos píxeles de la fuente. En la fuente se ancla con `twoCellAnchor` y `editAs="oneCell"`. Las medidas van en unidades métricas inglesas (English Metric Units, EMU), con 9525 por píxel a 96 puntos por pulgada.

| Dato | Valor |
| --- | --- |
| Desde | Columna B (`col` 1) con `colOff` 19 050 y fila 1 (`row` 0) con `rowOff` 0 |
| Hasta | Columna B (`col` 1) con `colOff` 744 818 y fila 4 (`row` 3) con `rowOff` 140 297 |
| Tamaño visible | 725 768 × 711 797 EMU, unos 76 × 75 píxeles o 2,02 × 1,98 cm |

`r17.py` repite esa ancla, o una de una celda en B1 con el mismo desplazamiento y la misma extensión, como en este ejemplo (propuesta). El ejemplo, probado el 2026-10-28 sobre esta plantilla, deja un solo dibujo con esa ancla y los mismos bytes del PNG, y openpyxl lo vuelve a leer como una imagen.

```python
from openpyxl.drawing.image import Image
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, TwoCellAnchor

logotipo = Image("plantillas/R017_logotipo.png")
logotipo.anchor = TwoCellAnchor(editAs="oneCell", _from=AnchorMarker(col=1, colOff=19050, row=0, rowOff=0),
                                to=AnchorMarker(col=1, colOff=744818, row=3, rowOff=140297))
hoja.add_image(logotipo)
```

## Mapa de celdas que usa r17.py

`r17.py` escribe valores, nunca fórmulas, en estas celdas de «Cursos de Carrera» (BR-R17-04). Todas están vacías en la plantilla (los recuadros B29 y B34 los llena r17.componer_recuadros()), y `tests/test_plantilla_r17.py` comprueba sus rótulos, sus celdas combinadas, sus formatos y que no traen valor. Lo marcado «(propuesta)» no lo fija la spec, y la primera celda de cada rango combinado es la que recibe el valor. El mapa vale para cualquier asignatura del plan de medición, y el apartado «Cualquier asignatura del plan» fija lo que cambia con el número de PI y de SO.

### Cabecera y franja PROVISIONAL

| Celda | Rótulo vecino | Contenido | Fuente |
| --- | --- | --- | --- |
| D8 (D8:I8) | «Código:» en B8:C8 | Código de la asignatura, como «450002» | `v_r17_por_pi.codigo_asignatura` |
| D9 (D9:I9) | «Asignatura:» en B9:C9 | Nombre de la asignatura | `v_r17_por_pi.asignatura` |
| D10 (D10:I10) | «Profesor:» en B10:C10 | Los nombres de los profesores asignados a la sección, en orden alfabético sin tildes ni mayúsculas y separados por «, ». Queda vacía si ningún profesor tiene nombre. **Cambio del 2026-11-25 (spec 010, BR-R17-14, propuesta).** Antes quedaba vacía (D-12 y BR-R17-07) | `acceso.usuario_autorizado.nombre` por `acceso.docente_seccion` |
| D11 (D11:G11) | «Sección:» en B11 | Sección, como «410» | `v_r17_por_pi.seccion` |
| I11 | «Período:» en H11 | Periodo, como «2026-2» | `v_r17_por_pi.periodo` |
| B7:I7 | Bajo el título de E6 | Fila libre y sin combinar. `r17.py` la combina y escribe la franja solo si `v_r17_por_pi.provisional` es verdadero (BR-R17-05) | `v_r17_por_pi.provisional` y `conjunto_reglas` |

### Bloque I, filas fijas de PI 17 a 19

Una fila por PI del plan, ordenados por SO y por número de PI (`abet.pi.so_numero` y `abet.pi.numero`). B15:I15 conserva el rótulo «Student Outcome (SO)», y `r17.py` le agrega el número del SO, como «Student Outcome (SO) 5» (propuesta), desde `v_r17_por_pi.so`.

| Celdas | Contenido | Fuente |
| --- | --- | --- |
| B17, B18 y B19 | Código del PI, como «5.1» | `v_r17_por_pi.pi` |
| C17:D17, C18:D18 y C19:D19 | Descripción del PI (propuesta) | `abet.pi.descripcion` |
| E17:F17, E18:F18 y E19:F19 | Instrumento de medición (propuesta) | `abet.instrumento.nombre` del plan de medición |
| G17:I17, G18:I18 y G19:I19 | Descripción del instrumento, desde la base, y vacía si el PI no la tiene (BR-R17-11) | `abet.plan_medicion.descripcion_instrumento` del plan de medición (V1_11) |

### Bloque II, filas fijas de PI 24 a 26

Las filas siguen el orden del bloque I.

| Celdas | Contenido | Fuente | Formato |
| --- | --- | --- | --- |
| B24, B25 y B26 | Código del PI | `v_r17_por_pi.pi` | General |
| C24:D24, C25:D25 y C26:D26 | Instrumento de medición (propuesta) | El mismo del bloque I | General |
| E24:F24, E25:F25 y E26:F26 | Porcentaje de logro sobre calificados, como fracción | `pct_logro_sobre_calificados` / 100 | `0%` en la plantilla. `r17.py` aplica `0.0%` para mostrar 63,6 % (BR-R17-02) |
| G24, G25 y G26 | Meta, como fracción | `meta_logro_pct` / 100 | `0.00%` |
| H24:I24, H25:I25 y H26:I26 | Plan de acción | La fórmula de la fuente elige entre dos textos fijos con el umbral de 0,8 que usan también los formatos condicionales, «¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas.» si E lo alcanza y «El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar» si no. `r17.py` escribe el texto que corresponde con `meta_logro_pct` de la carga (propuesta) | General |
| M24 | Estudiantes con nivel 1 o 2, sumados sobre todos los PI | Suma de `n_nivel_1` y `n_nivel_2` | `0` |
| M25 | Estudiantes con nivel 3 o 4, sumados sobre todos los PI | Suma de `n_nivel_3` y `n_nivel_4` | `0` |
| M26 | M25 / (M24 + M25) | Calculado por `r17.py` | `0%` |

M24 a M26 repiten lo que calculaban las fórmulas de la fuente sobre F43:F184, que cuentan las mediciones de todos los PI juntas. E24:F26 trae seis reglas de formato condicional con umbrales fijos de 0,75, 0,79 y 0,8, con fuente roja por debajo de 0,8, y M26 trae una regla verde por encima de 0,8. Esos umbrales no siguen `META_LOGRO`, así que con una meta de 70 % los colores quedan en 80 %.

Los conteos de M24 y M25 tampoco siguen `NIVEL_ESPERADO`, porque sus rótulos de K24 y K25 nombran los niveles 1 y 2 y los niveles 3 y 4. M26 coincide con la proporción conjunta de los PI del bloque II cuando el nivel esperado es 3, como en R-2026-BORRADOR. El cambio del 2026-11-18 de BR-R17-02 muestra que con R-PRUEBA-APROBADO, de nivel esperado 2, deja de coincidir.

### Recuadros y tabla de estudiantes

| Celdas | Contenido | Fuente |
| --- | --- | --- |
| B29:I31 | Recuadro de causas, bajo el rótulo A. de B28: desde la base, un párrafo por PI con su prefijo sin cifras (BR-R17-04, US-50); ajuste de texto, alineación arriba y alto calculado de la fila 31 | Ninguna |
| B34:I36 | Recuadro de acciones, bajo el rótulo B. de B33:H33: desde la base, un párrafo por PI con su prefijo sin cifras (BR-R17-04, US-50); ajuste de texto, alineación arriba y alto calculado de la fila 36 | Ninguna |
| B42 en adelante | Desde el 2026-12-14, `Tabla26` como matriz (BR-R17-08, pedido de Jefferson): encabezados en la fila 42, «CÓDIGO DEL ESTUDIANTE» en B y una columna «PI x.y» por PI de la carga desde la C; una fila por estudiante desde la 43, con su nivel en cada PI, y sin las columnas SO ni PROFESOR. `r17.py` borra la tabla de la plantilla, vacía de valor y de formato sus celdas que quedan fuera, y crea `Tabla26` a la medida con el mismo estilo `TableStyleLight10` y su filtro | `abet.estudiante.codigo`, `abet.pi.codigo` y `abet.medicion.nivel_original` |
| B42:F184 (hasta el 2026-12-13) | Tabla `Tabla26` de la plantilla, con estilo `TableStyleLight10`, filtro y encabezados en la fila 42. Las filas de abajo describen esa tabla larga, que ya no sale en el R-17 | Ninguna |
| B43 a B184 | SO | `abet.pi.so_numero` |
| C43 a C184 | PI | `abet.pi.codigo` |
| D43 a D184 | Profesor, vacía (D-12) | Ninguna |
| E43 a E184 | Código del estudiante | `abet.estudiante.codigo` |
| F43 a F184 | Calificación, vacía en una medición SIN_EVIDENCIA (propuesta) | `abet.medicion.nivel_original` |

Hasta el 2026-12-13, la plantilla traía la tabla con 142 filas, de la 43 a la 184, una por medición de la carga, ordenadas por PI y por fila de origen, así que con 3 PI caben 47 estudiantes sin ampliarla (BR-R17-08). Una carga con más de 142 mediciones amplía la tabla hacia abajo (propuesta del 2026-12-06) y no recibe la respuesta 422. `r17.ampliar_tabla()` (retirada el 2026-12-14 con la matriz) agregaba una fila por medición, que copia el estilo de las celdas con estilo de la última fila de la plantilla, la 184 (la 186 con cuatro PI, la 188 con cinco PI y la 190 con seis PI), y su alto de fila, y `Tabla26.ref` y su filtro cubren todas las mediciones. La tabla es el último bloque de la hoja, y revisada la plantilla el 2026-12-06 no hay nada más que apunte a sus filas: los dos formatos condicionales son E24:F26 y M26, y no trae validaciones de datos, área de impresión, títulos por imprimir, saltos de página, nombres definidos ni fórmulas, así que no hay nada más que extender (`tests/test_plantilla_r17.py` falla si eso cambia). La plantilla en `plantillas/` no se modifica.

### Cualquier asignatura del plan

Ninguna celda del mapa depende de 450002. La cabecera sale de `v_r17_por_pi` para el `carga_id`, y los bloques y la tabla salen de los PI que `abet.plan_medicion` fija para la asignatura y el periodo de la sección. En el catálogo AMB-2026 (`V1_03__cargar_referencia_ambiental.sql`), cada SO tiene 2 o 3 PI, así que el plan de un solo SO cabe siempre en las tres filas fijas. En `abet.asignatura_so`, en cambio, 27 de las 37 asignaturas tributan a un SO, 9 a dos y 1 a tres, y el plan de esas 10 puede pasar de 3 PI.

| Caso | Qué hace `r17.py` con la plantilla |
| --- | --- |
| Plan de k PI, con k de 1 a 3 | Llena las filas 17 a 16 + k del bloque I y 24 a 23 + k del bloque II, y deja vacías las demás, con su formato |
| PI sin instrumento en el plan (`plan_medicion.instrumento_id` nulo) | Deja vacías en su fila E:F del bloque I y C:D del bloque II |
| PI sin mediciones calificadas | Escribe el PI y sus conteos y deja vacío el porcentaje, porque la vista lo da nulo y nunca como logrado (H80 de `R__vista_r17_por_pi.sql`) |
| Plan con PI de varios SO | El rótulo de B15 lleva los números de los SO, como «Student Outcome (SO) 2 y 7» (propuesta), y la columna B de la tabla, el SO de cada PI |
| Plan de 4 a 6 PI | El generador agrega de una a tres filas en cada bloque y en las frecuencias. Con cinco PI, los bloques van de 17 a 21 y de 26 a 30, las frecuencias de 31 a 35 y la tabla de mediciones de 47 a 188. Con seis PI (450002 de Ambiental, desde el 2026-12-07), los bloques van de 17 a 22 y de 27 a 32, las frecuencias de 32 a 37 y la tabla de mediciones de 49 a 190. El libro conserva los recuadros y los rangos del reporte. |
| Plan de más de 6 PI | La API devuelve 422 para evitar un reporte truncado (BR-R17-08). Es el único caso que queda con 422 por el tamaño de la sección. |
| Tabla de estudiantes con k PI | Desde el 2026-12-14, una fila por estudiante y k columnas de PI, de la C a la columna 2 + k, a la medida de la carga. Hasta el 2026-12-13: caben 142 / k estudiantes, redondeado hacia abajo, sin ampliar la tabla: con uno, dos, tres, cuatro, cinco y seis PI, 142, 71, 47, 35, 28 y 23 estudiantes, respectivamente. |
| Más de 142 mediciones (por ejemplo, cinco PI con 40 estudiantes, 200 mediciones, o un PI con 300) | El generador amplía `Tabla26` hacia abajo, una fila por medición, con el formato de la última fila de la plantilla. Con cinco PI y 200 mediciones la tabla va de la 46 a la 246, y con un PI y 300 mediciones, de la 42 a la 342 (BR-R17-08, propuesta del 2026-12-06). |

### Lo que la hoja no trae

Estas piezas de la spec no tienen celda en la hoja original, y `r17.py` las agrega con sus propios rótulos.

| Pieza | Regla | Propuesta |
| --- | --- | --- |
| Conteo por nivel de cada PI (`n_nivel_1` a `n_nivel_4`), la cifra «(7 de 11)» y el porcentaje sobre el total con SIN_EVIDENCIA | BR-R17-02, BR-R17-03 y D-05 | Una tabla en K28:Q31, con «PI», «Nivel 1» a «Nivel 4», «Alumnos que obtuvieron el nivel esperado o más, de los calificados» y «% sobre el total de alumnos» en la fila 28 y una fila por PI de la 29 a la 31, en la zona libre a la derecha de los recuadros (propuesta) |
| Recuadro de comentario | BR-R17-04 | Cerrado: la hoja trae solo los recuadros de causas y de acciones, y la spec 005 los llena desde la base (D-41) |
| Un cuarto PI | BR-R17-02 | Los bloques I y II tienen tres filas fijas, y un plan con más PI no cabe sin un cambio de la plantilla (apartado «Cualquier asignatura del plan») |
| Hoja «Constancia» y título con «PROVISIONAL» | BR-R17-05 y BR-R17-09 | `r17.py` agrega la hoja al final del libro y fija el título de las propiedades |

Cambio del 2026-12-10 (spec 020, G4-131 y G4-132, FR-108). Los encabezados de la tabla de K28 a Q31 en las columnas P y Q eran «Logran / calificados» y «% sobre el total». Los nuevos se ajustan en varias líneas con un alto de fila explícito, y los anchos no cambian. Los textos «¡Felicidades!…» del Plan de acción no cambian.

## Cómo se prueba

Los comandos corren desde la raíz del repositorio.

```bash
uv run --frozen pytest -q tests/test_plantilla_r17.py
bash scripts/preflight.sh
bash scripts/probar_preflight.sh
```

`tests/test_plantilla_r17.py` abre la plantilla con openpyxl y revisa la hoja, los 32 rótulos de la lista cerrada, el mapa, la estructura, las propiedades sin personas y con fechas fijas, las 11 partes de la lista cerrada del zip, cada texto de cada parte y el logotipo, y cada revisión corre también sobre una copia alterada que debe fallar. La lista cerrada de textos abarca el texto de los nodos y los atributos de texto libre, como el nombre de una hoja, de una tabla o de una columna, así que una cadena compartida huérfana, un encabezado de página, un nombre definido o un título en las propiedades también hacen fallar la prueba.

La regla 1 de `scripts/preflight.sh` admite la plantilla solo en `plantillas/R017_ambiental_general.xlsx`, con esas mismas mayúsculas, y `.gitignore` la exceptúa en esa misma ruta. La regla 2 lee el texto y los atributos de texto libre de todas sus partes en lenguaje de marcado extensible (Extensible Markup Language, XML), sin los demás atributos, donde van anchos de columna como `33.42578125` y colores como `00808080`, y falla con un número de 8 dígitos que no empieza con 99 o con un correo en cualquier parte. `scripts/probar_preflight.sh` prueba en un repositorio temporal los casos que deben pasar y los que deben fallar.

## Cómo se actualiza

Si la coordinación de la carrera cambia la plantilla oficial (D-08), el vaciado se repite con los pasos de «Origen» sobre una copia nueva, y la lista cerrada de rótulos, las listas cerradas de partes y de textos, el mapa y la estructura de `tests/test_plantilla_r17.py` cambian en el mismo commit que la plantilla.

# Plantilla del R-18 oficial

Esta carpeta guarda también la plantilla del R-18 oficial, el reporte de medición de los indicadores de desempeño (performance indicators, PI) de una asignatura que la coordinación del curso entrega cuando todos los R-17 de sus secciones están completos, y la forma de identificación del formato (T340 y T344 de `specs/022-r18-oficial/tasks.md`, US-269 y US-273). `R018_oficial.xlsx` son las hojas `I_y_II` y `III_y_IV` del adjunto de la Coordinación, vaciadas de todo dato. `R018_forma.xml` es el fragmento XML de la forma «Código: SIG-01-3-FI-R-18». El logotipo del R-18 es el mismo `R017_logotipo.png`, así que la plantilla no lleva imagen. Los escenarios que fijan este contenido están en `specs/022-r18-oficial/aceptacion/r18_plantilla.feature`, y el mapa de celdas que llena `abet_carga/r18.py` está en `specs/022-r18-oficial/plan.md`, sección «Mapa de celdas del libro».

## Origen del R-18

La fuente es el libro oficial que mandó la Coordinación, que trae nombres de personas, el código y el nombre de un curso, secciones y cifras reales. Vive fuera de este repositorio y nunca se versiona, y este README no copia nada de su contenido variable. El vaciado trabaja sobre una copia hecha con `cp`, y la fuente queda sin cambios.

La huella SHA-256 de la copia del adjunto es `f65ee62036db6276e97a32237041d5a4a4788d521dbe0797e36cfe6b85a090cb`.

Lo hace el 2026-12-10 un guion de un solo uso con openpyxl 3.1.5 y Pillow, que no se versiona porque lee el adjunto real y vive en `notas_spec022/vaciar_r18.py`, fuera del repositorio. Sus pasos son estos, en orden.

1. Comprueba la huella de la copia y no escribe nada si no coincide, con el mensaje «la huella SHA-256 de la copia no coincide con la que anota plantillas/README.md».
2. Comprueba que el logotipo del adjunto tiene los mismos píxeles, 176 por 173, que `R017_logotipo.png`. Los bytes de los dos archivos difieren, y los píxeles no.
3. Extrae de `xl/drawings/drawing1.xml` el `xdr:twoCellAnchor` de la forma a `R018_forma.xml`, sin su extensión `a16:creationId`, cambia «Fecha: 10/062025» y «Versión: N° 2» por «Fecha: 11/12/2026» y «Versión: N° 3» (J-185, desde el 2026-12-11) y se detiene si trae un correo o un número de 8 dígitos.
4. Abre la copia con `openpyxl.load_workbook(keep_links=False)` y borra las hojas «Información por asignatura » y la oculta «Indicadores por curso». Quita las imágenes, los comentarios, los formatos condicionales, las validaciones de datos, los nombres definidos y los estilos diferenciales que ya nadie usa. Vacía las celdas de dato y de fórmula de la lista cerrada de la tabla «Mapa de celdas que llena r18.py». Si queda un valor fuera de esa lista y de los 37 rótulos, se detiene sin escribir.
5. Fija el área de impresión de `I_y_II` en `A1:J119`, el formato de D14 en `dd/mm/yyyy` (D-113) y el de F8 de `III_y_IV` en `0.0%`.
6. Fija el creador y el último autor en «ABET_SIS_MED» y la creación y la modificación en `2026-12-10T00:00:00Z`, guarda y reescribe el zip con la fecha fija 1980-01-01 en cada parte, así que dos corridas dan los mismos bytes.

Dos corridas sobre dos copias nuevas con la misma huella dan los mismos bytes. Las huellas de los dos archivos que escribe son estas.

La huella SHA-256 de `R018_oficial.xlsx` es `c107305e867e17b26f01009df8ed797ad9f2ec8a7912d8d842087373afc7cef5`.

La huella SHA-256 de `R018_forma.xml` es `2aefa4f0eebb3c4eeead38c0c7256d793e3dac2ed34ccc34f19d80097fb9ecb2`.

El libro resultante tiene 10 partes, que son `[Content_Types].xml`, `_rels/.rels`, `docProps/app.xml`, `docProps/core.xml`, `xl/workbook.xml` con su `xl/_rels/workbook.xml.rels`, `xl/styles.xml`, `xl/theme/theme1.xml`, `xl/worksheets/sheet1.xml` y `xl/worksheets/sheet2.xml`. No trae `xl/sharedStrings.xml`, porque openpyxl 3.1.5 escribe las cadenas en línea, ni dibujos, ni imágenes, ni tablas. Los 37 rótulos van como texto dentro de las hojas, 26 en `I_y_II` y 11 en `III_y_IV`. Fuera de los rótulos, las partes traen solo textos de estructura, que son las dos propiedades fijas, el nombre y la versión de openpyxl, los nombres de las dos hojas, el nombre y las dos áreas de impresión, los nombres de dos estilos de celda y los del tema de Office.

## Lo que se retiró del adjunto

La tabla cuenta lo retirado por categoría, sin copiar ningún valor.

| Categoría | Cantidad | Dónde estaba |
| --- | --- | --- |
| Hojas | 2 | La base de asignaturas con sus resultados del estudiante (student outcomes, SO), que es el mapa de otra carrera (D-111), y la hoja oculta con la lista de SO y su tabla |
| Tablas | 1 | `Tabla1`, de la hoja oculta |
| Fórmulas | 192 | 180 en `I_y_II` (los PI de los bloques, los totales por sección, el porcentaje por sección y el del PI) y 12 en `III_y_IV` (los siete vínculos a `I_y_II` por fila, el plan de acción de cada fila y el porcentaje del PI). Las llena el código como valores (BR-R17-04) |
| Valores de dato | 33 | Números, textos y la fecha de la cabecera, de la sección I y de las filas de sección, y las metas escritas como número en G7 y G8 de `III_y_IV` |
| Espacios sueltos | 3 | E3, F4 y G6 de `I_y_II`, cada una con un solo espacio |
| Formatos condicionales | 8 | Las reglas de F7 y de F7:F8 de `III_y_IV`, cuyos umbrales fijos de 0,75, 0,8 y 0,87 se pisaban y no seguían una meta distinta de 0,80 (AD-346). El libro entregado no colorea el logro, y la columna H dice si llegó a la meta |
| Estilos diferenciales | 17 | Los de esas reglas y los de la tabla, que quedaron sin uso |
| Comentarios | 4 | Tres en `I_y_II` y uno en `III_y_IV`, con su VML (Vector Markup Language) |
| Nombres definidos | 2 | `Asignatura`, que apuntaba a un libro ajeno, y el filtro oculto de la hoja retirada. Quedan las dos áreas de impresión |
| Vínculos externos | 1 | `xl/externalLinks/externalLink1.xml` y su relación, hacia un libro de otra carpeta |
| Imágenes | 1 | El logotipo, que pasa a `R017_logotipo.png` |
| Formas | 1 | La de la identificación del formato, que pasa a `R018_forma.xml` |
| Propiedades con personas | 3 | El creador y el último autor de `docProps/core.xml` y la empresa de `docProps/app.xml` |
| Rastros del archivo | 2 | La ruta absoluta (`absPath`), que traía una carpeta de usuario, y el identificador de coautoría (`revisionPtr`) de `xl/workbook.xml` |
| Partes del zip | 20 de 30 | Las dos hojas retiradas, la tabla, los comentarios con su VML, el dibujo con su imagen, el vínculo externo, la persona (`xl/persons/person.xml`), las dos configuraciones de impresora, la cadena de cálculo (`calcChain.xml`) y las cadenas compartidas |

## Lo que la plantilla cambia respecto del adjunto

Son cuatro diferencias, todas con una razón en las decisiones de la spec.

| Qué | Adjunto | Plantilla | Razón |
| --- | --- | --- | --- |
| Área de impresión de `I_y_II` | `A1:J59`, que deja fuera el total del primer bloque y todo el segundo | `A1:J119` | Con dos PI el libro imprime los dos bloques. `r18.py` la recalcula para uno y para seis PI |
| Formato de D14 | `mm-dd-yy`, que en Lima se lee al revés | `dd/mm/yyyy` | D-113 |
| Formato de F8 de `III_y_IV` | `0%` | `0.0%`, como F7 | La segunda fila del cuadro se lee igual que la primera (AD-347) |
| Formatos condicionales de `III_y_IV` | Ocho reglas | Ninguna | AD-346 |

## Mapa de celdas que llena r18.py

`r18.py` escribe valores, nunca fórmulas, en estas celdas, que están vacías en la plantilla y conservan su estilo, su formato y sus combinaciones. `tests/test_plantilla_r18.py` comprueba una por una que no traen valor. Los números de fila son los de la plantilla de dos PI, y `plan.md` fija cómo cambian con uno y con seis PI.

| Hoja | Celdas vacías | Las llena |
| --- | --- | --- |
| `I_y_II` | B7, que es la carrera | «Carrera de …» |
| `I_y_II` | D11, D12 y D13 (D11:I11, D12:I12 y D13:I13), D14 y H14 | Código, asignatura, coordinador, fecha en `dd/mm/yyyy` y periodo |
| `I_y_II` | B19, C19:D19, E19:F19 y G19:I19, y las mismas de la fila 20 | PI, descripción, instrumento y descripción del instrumento de la sección I |
| `I_y_II` | F24 y F73 (F24:I24 y F73:I73) | El PI de cada bloque |
| `I_y_II` | B26:E26 a B69:E69, y F, G, H e I de las mismas filas, y lo mismo en las filas 75 a 118 | Una sección por fila: número de sección, no logrados, logrados, calificados y logro de la sección en `0.0%` |
| `I_y_II` | F70 y F119 (F70:I70 y F119:I119) | Logro del PI en el curso, en `0.00%` |
| `III_y_IV` | B7 a H8 (H7:I7 y H8:I8) | PI, descripción, instrumento, descripción del instrumento, logro en `0.0%`, meta en `0%` y plan de acción |
| `III_y_IV` | B13:J13 y B16:J16 | Los cuadros A y B |

B24 y B73 («PI medido →»), B25 y B74 («SECCIÓN»), las cabeceras de las filas 25 y 74, B70 y B119 siguen siendo rótulos. La instrucción de B10 de `III_y_IV` («Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; de superarse, llene solo el segundo (B).») se conserva literal (D-112), y «Firma del Coordinador de Asignatura» sigue en F19.

## La forma de identificación

El adjunto trae, en el dibujo de `I_y_II`, una forma redondeada de tres renglones anclada de F2 a J6, junto al logotipo, anclado de B1 a C5. openpyxl guarda el dibujo con el logotipo y sin la forma, así que `abet_carga/forma_r18.py` la reinyecta. `R018_forma.xml` guarda su `xdr:twoCellAnchor` completo, con sus propios `xmlns:xdr` y `xmlns:a`, sin datos de personas. El fragmento dice «Código: SIG-01-3-FI-R-18», «Fecha: 11/12/2026» y «Versión: N° 3». La fecha es la de la versión del formato en el sistema nuevo y no la del reporte, y la errata «10/062025» del adjunto ya no se copia (J-185).

`reinyectar_forma(contenido: bytes, *, fragmento: Path = FRAGMENTO, hoja: str = HOJA) -> bytes` recibe el `.xlsx` que openpyxl acaba de guardar y devuelve el mismo libro con la forma agregada antes del cierre del dibujo de la hoja pedida, `I_y_II` por omisión, que busca por el nombre de la hoja y sus relaciones. Conserva el id de la forma, 3, salvo que el dibujo ya lo use, y copia las demás partes del zip con sus bytes y su información. Falla con `ValueError`, sin escribir nada, si los bytes no son un libro, si no hay la hoja pedida, si la hoja no tiene exactamente un dibujo (el del logotipo, que `r18.py` inserta antes) o si el dibujo ya trae una forma. Se llama una sola vez, al final, después de guardar el libro.

La prueba de LibreOffice, del 2026-12-10, abre el libro y dibuja el recuadro con sus tres líneas junto al logotipo. Falta abrirlo en Microsoft Excel de la Mac (T345), porque Excel ofrece reparar un dibujo mal formado y puede descartarlo entero. Si repara, la forma pasa a texto en las celdas F2:J6 con borde, y se reescribe el escenario de `r18_plantilla.feature`.

## Cómo se prueba el R-18

```bash
uv run --frozen pytest -q tests/test_plantilla_r18.py tests/aceptacion/pasos/test_r18_plantilla_feature.py
bash scripts/probar_preflight.sh
```

`tests/test_plantilla_r18.py` abre la plantilla con openpyxl y revisa las hojas, los 37 rótulos de la lista cerrada, las celdas vacías, la estructura, el área de impresión, los nombres definidos, las propiedades, las 10 partes de la lista cerrada, cada texto de cada parte, el fragmento de la forma y `reinyectar_forma()`, y cada revisión corre también sobre una copia alterada que debe fallar. La regla 1 de `scripts/preflight.sh` admite las plantillas del R-17 y del R-18 solo en sus rutas exactas, con esas mismas mayúsculas, y `.gitignore` las exceptúa en esas rutas. La regla 2 lee el texto de todas las partes de la plantilla del R-18 como el de la del R-17. `scripts/probar_preflight.sh` prueba cada caso en un repositorio temporal.

## Cómo se actualiza el R-18

Si la coordinación de la carrera cambia el formato oficial, el vaciado se repite con los pasos de «Origen del R-18» sobre una copia nueva, con su huella nueva en este README, y la lista cerrada de rótulos, de partes y de textos, el mapa y la estructura de `tests/test_plantilla_r18.py` cambian en el mismo commit que la plantilla. Un cambio de la forma cambia `R018_forma.xml` y su huella.

## El recuadro del R-17

El R-17 que genera la app nunca tuvo recuadro, porque la plantilla de Ambiental no lo trae. `R017_forma.xml` guarda el `xdr:twoCellAnchor` de una forma redondeada de tres renglones, copia de la del R-18, con «Código: SIG-01-3-FI-R-17», «Fecha: 11/12/2026» y «Versión: N° 3». Va anclada de H1 a I4 de la hoja «Cursos de Carrera» y termina en el borde derecho de la columna I, junto al logotipo, anclado de B1 a B4, y sobre la fila 5 de «Facultad de Ingeniería». Su `a:xfrm` coincide con esa ancla, con `a:off` en x 12363450 y y 95250 y `a:ext` de 2238375 por 628650 EMU. Trae sus propios `xmlns:xdr` y `xmlns:a`, sin datos de personas ni extensión `a16:creationId`.

`abet_carga/r17.py` guarda el libro en memoria y llama a `reinyectar_forma(..., fragmento=FRAGMENTO_R17, hoja=HOJA_R17)` antes de escribir el archivo, así que un fragmento roto hace fallar la generación sin dejar un R-17 sin recuadro en la carpeta.

La huella SHA-256 de `R017_forma.xml` es `bea6a8ec2cdbcbc25ec3efe48787d35e12a37857f83ec7caf4aae75199a1814c`.

La fecha y la versión del recuadro las decide Jefferson (J-185). Cambian a la vez en `R018_forma.xml` y en `R017_forma.xml`, y la prueba `test_us_301_los_fragmentos_del_r17_y_del_r18_dicen_la_misma_fecha_y_version` exige que digan lo mismo.
