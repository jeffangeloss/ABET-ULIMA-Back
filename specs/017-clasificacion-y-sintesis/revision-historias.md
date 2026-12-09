# Historias candidatas y plan previo a la auditoría de la clasificación de causas y acciones y la síntesis del R-18

**Fecha**: 2026-12-08
**Spec**: sin `spec.md` todavía, porque nace de la auditoría de esta revisión
**Estado**: fase 2, auditoría cerrada con cuatro lentes, el crítico y la completitud. Las candidatas y el plan previo de la fase 1 quedan como estaban
**Entrada**: 18 historias candidatas (C-87 a C-104), escritas desde cuatro ángulos, que son el profesor que declara, la coordinación que sintetiza con el R-18, la base con la evidencia y la privacidad, y la capacitación con el humo
**Salida**: 14 historias, US-143 a US-156 (8 en P1 y 6 en P2), las candidatas nuevas C-105 a C-108 y las decisiones resueltas en «Decisiones resueltas por la auditoría»
**Fuentes**: el pedido de Jefferson del 2026-12-08, el correo «R18 - Análisis» del 2026-12-02 (Stefanny y Claudia), la hoja «Clasificación» de «Clasificación - KPIs.xlsx», la sección III del R-18 oficial de Industrial 2025-2, y el código y las specs de `develop` (rutas 14 a 16 en `app/rutas/mejora.py`, `abet_carga/r18.py`, `db/migration/V1_15__mejora_borrador_y_declaracion.sql`, `specs/features/mejora/mejora.spec.md`, `specs/features/r18/r18.spec.md`, `AnalisisPorIndicador.tsx`, `mejora.ts` y `tipos.ts` del Front)

Privacidad de este archivo. Las notas de origen contienen datos reales y viven fuera de git. Aquí entran solo los nombres de las categorías, el alcance y los «Ejemplos identificados» genéricos de Stefanny, y conteos. Ningún curso aparece unido a su causa o a su acción, y ningún texto de la hoja «Detalle» se copia. Los ejemplos de los escenarios son los textos inventados de la spec 005 (`declaracion.feature`).

## Input (pedido literal de Jefferson, 2026-12-08)

> también se quiere que se clasifique según lo que quiere claudia las oportunidades de mejora y las buenas prácticas en la sección donde el docente ya carga su export, le sale los indicadores por lo que el docente tiene que justificar escribiendo. y detallando su clasificación justo como lo conversaron claudia, stef y mechelle
>
> Eso tiene que permitir que el R18 hacia el coodinador (busca su correo si hace falta en gmail como estudiante y outlook como practicante) tiene que aparecer lo que se espera y la capacidad de sintetizar (con ayuda por la clasificación) a las oportunidades y a las buenas prácticas. Debes tener ejemplos de industrial de ambos, compáralos. Ya estás logeado en gmail por cierto

## Objetivo del sprint

El profesor que declara el análisis de su sección clasifica la causa y la acción de cada PI, sea oportunidad de mejora o buena práctica, con las cuatro categorías de Claudia (Contenido, Metodología, Alumnos y Articulación curricular). La coordinación recibe en el R-18 esas categorías en cada acción declarada y una hoja nueva, «Síntesis por PI», que sigue la sección III del R-18 oficial de Industrial. Esa hoja trae por PI el instrumento, el porcentaje que cumple, la meta y el «Plan de acción», los conteos por categoría de causas y de acciones separados en oportunidades y buenas prácticas, los textos agrupados por categoría con su sección y los cuadros A y B vacíos para que el coordinador escriba su síntesis en el Excel. El R-17 no cambia.

## Numeración calculada

Se calcula con `grep` en `specs/`, `docs/` y `MEMORIA.md` de `develop` del Back y del Front al 2026-12-08, y en la rama `feat/011-historico-y-competencias` (`wt/back-011`, PR #89), que ya reserva identificadores.

| Serie | Último en `develop` | Primero libre para la 017 | Nota |
| --- | --- | --- | --- |
| Candidatas `C-` | C-86 (spec 016) | C-87 | Esta revisión usa C-87 a C-104 |
| Historias `US-` | US-142 (spec 016) | US-143 | US-999 de las specs 008 y 010 es un dato de prueba |
| Decisiones del cliente `D-` | D-76 | D-77 | D-72 (plantilla oficial del R-18) sigue abierta |
| Decisiones técnicas `J-` | J-113 | J-115 | `wt/back-011` ya toma J-114 en la rama `feat/011` |
| Decisiones de arquitectura `AD-` | AD-193 | AD-194 | |
| Reglas `BR-MEJORA-` | BR-MEJORA-16 | BR-MEJORA-17 | `specs/features/mejora/mejora.spec.md` |
| Reglas `BR-R18-` | BR-R18-07 | BR-R18-08 | `specs/features/r18/r18.spec.md` |
| Requisitos `FR-` | FR-032 | FR-033 | También `SC-013` y las tareas `T001` desde cero en la carpeta de la 017 |
| Rutas | 22 (`GET /api/resumen-curso/r18.xlsx`) | ninguna nueva en el plan | La spec 011 reserva las rutas 23 a 25. Si el crítico pide un catálogo propio, sería la ruta 26 |
| Sección del contrato (`docs/03-api/contrato.md` del Front) | 19 (la 17 está en la rama de la 011) | 20 | Las rutas 14 a 16 se enmiendan en la sección 13 |
| Migración | V1_16 | V1_17 | |
| Consulta de control | Q22 | Q23 | `db/pruebas/pruebas.sql` |

## Método previsto

Cada candidata parte refutada y sobrevive solo si resiste las tres lentes de `references/auditoria-historias.md` de la skill (necesidad, solapamiento y tamaño, y verificabilidad contra la base real). El crítico de arquitectura califica el plan con SE_SOSTIENE, CAMBIAR o DUDOSA. Nadie anticipa veredictos en este archivo.

## Candidatas desde el profesor que declara

### C-87. Clasificar la causa y la acción de cada PI en el borrador

**Historia.** Como profesor de una sección con carga PUBLICADA, quiero marcar una o más categorías en la causa y en la acción de cada PI, sea oportunidad de mejora o buena práctica, para que la coordinación sintetice sin leer cada texto.

**Toca.** Tablas `abet.mejora_borrador_pi` (columnas nuevas `categorias_causa` y `categorias_accion`, ver C-99) y `abet.mejora_borrador`. Ruta 14 `GET /api/cargas/{carga_id}/mejora` (cada elemento de `borrador` y de `declaracion` suma las dos listas) y ruta 15 `PUT /api/cargas/{carga_id}/mejora/borrador` (el cuerpo cerrado de BR-MEJORA-07 admite `categorias_causa` y `categorias_accion` por indicador, y una clave ausente deja la lista vacía). Función `_pedido_de_borrador` y la consulta `_GUARDAR_REGISTRO` de `app/rutas/mejora.py`. Pantalla P4, componente `AnalisisPorIndicador.tsx`, con `src/servicios/mejora.ts` y `src/servicios/tipos.ts`.

```gherkin
# language: es
  @C-87
  Escenario: El profesor guarda categorías en la causa y en la acción de un PI
    Dado que la sección 410 de 450002 tiene una carga PUBLICADA y el profesor asignado abre la sesión
    Cuando guarda el borrador con el PI 5.1, la causa "La entrega coincidió con la semana de parciales.", la acción "Mover la entrega a la semana 10 y revisar el avance en clase.", categorias_causa ["ALUMNOS"] y categorias_accion ["METODOLOGIA", "CONTENIDO"]
    Entonces la ruta 15 responde 200 con la versión 1
    Y la ruta 14 devuelve para 5.1 las dos listas en el orden de las cuatro categorías

  @C-87
  Escenario: Una categoría fuera del catálogo se rechaza con 422
    Dado que la sección 410 tiene una carga PUBLICADA y el profesor asignado abre la sesión
    Cuando guarda el borrador con categorias_causa ["INFRAESTRUCTURA"]
    Entonces la ruta 15 responde 422 con "La categoría no pertenece al catálogo."
    Y el borrador de la carga no cambia

  @C-87
  Escenario: El borrador admite un PI con texto y sin categoría
    Dado que el borrador de 5.2 trae causa y acción y categorias_causa y categorias_accion vacías
    Cuando el profesor guarda el borrador
    Entonces la ruta 15 responde 200
```

### C-88. El catálogo de categorías y su texto de ayuda salen del Back

**Historia.** Como profesor, quiero leer junto a cada casilla qué incluye la categoría, con las palabras de Stefanny, para elegir sin dudar entre Contenido, Metodología, Alumnos y Articulación curricular.

**Toca.** Ruta 14 (campo aditivo `categorias`, lista de `{codigo, nombre, ayuda}` en un orden fijo, igual para toda carga). Constante del catálogo en un módulo nuevo del Back, referida por `app/rutas/mejora.py`, `abet_carga/r18.py` y la prueba de coherencia con el CHECK de V1_17. Pantalla P4, `AnalisisPorIndicador.tsx` (texto de ayuda de cada casilla). Texto de ayuda por categoría, tomado del alcance y los ejemplos de Stefanny.

| Código | Nombre | Ayuda propuesta (alcance de Stefanny) |
| --- | --- | --- |
| CONTENIDO | Contenido | Secuencia, distribución, alcance y pertinencia de los contenidos académicos. Ejemplos, desarrollo tardío de un tema y trabajo final demasiado amplio |
| METODOLOGIA | Metodología | Estrategias pedagógicas, actividades prácticas y dinámicas de aprendizaje, y criterios, rúbricas e instrumentos de evaluación (D-78). Ejemplos, talleres, exposiciones, coevaluación y mejora de rúbricas |
| ALUMNOS | Alumnos | Asistencia, motivación, involucramiento y responsabilidad, y dificultades en la aplicación de conocimientos y habilidades cognitivas, técnicas y comunicativas. Ejemplos, inasistencia, baja motivación, comprensión lectora y capacidad de análisis |
| ARTICULACION_CURRICULAR | Articulación curricular | Alineamiento entre asignaturas y dominio de las competencias requeridas previamente, y coordinación entre asignaturas y secciones (D-78). Ejemplos, manejo de software o de técnicas de dibujo que el curso supone |

```gherkin
# language: es
  @C-88
  Escenario: La ruta 14 entrega el catálogo con su ayuda en un orden fijo
    Dado que la sección 410 tiene una carga PUBLICADA
    Cuando el profesor asignado pide GET /api/cargas/{carga_id}/mejora
    Entonces la respuesta trae categorias con CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR, en ese orden
    Y cada elemento trae codigo, nombre y una ayuda no vacía

  @C-88
  Escenario: El catálogo del Back y el CHECK de la base dicen lo mismo
    Dado que V1_17 está aplicada en la base desechable
    Cuando la prueba compara los códigos del catálogo con los del CHECK de abet.mejora_borrador_pi
    Entonces los dos conjuntos son idénticos
```

### C-89. Declarar exige la clasificación de causa y de acción en cada PI

**Historia.** Como coordinación que sintetiza, quiero que ninguna declaración nueva llegue sin categorías, para que los conteos del R-18 cubran todos los PI declarados.

**Toca.** Ruta 16 `POST /api/cargas/{carga_id}/mejora/declaracion` (función `_declarar`: copia las categorías del borrador a `abet.mejora_declaracion_pi.categorias_causa` y `categorias_accion`, y responde 422 con un texto nuevo, «Clasifique la causa y la acción de cada indicador con al menos una categoría.», después del 422 `INCOMPLETA`). Tabla `abet.mejora_declaracion_pi` con su CHECK de clasificación (C-99). Pantalla P4, `AnalisisPorIndicador.tsx` (el botón de declarar sigue deshabilitado hasta que `completo` incluya las categorías) y la constante `INCOMPLETA` de los mensajes.

```gherkin
# language: es
  @C-89
  Escenario: Declarar sin clasificar un PI responde 422
    Dado que el borrador de la 410 trae causa y acción en 5.1, 5.2 y 5.3 y categorías solo en 5.1 y 5.2
    Cuando el profesor asignado declara la versión vigente del borrador
    Entonces la ruta 16 responde 422 con "Clasifique la causa y la acción de cada indicador con al menos una categoría."
    Y no se inserta ninguna fila en abet.mejora_declaracion

  @C-89
  Escenario: La declaración guarda las categorías de cada PI, también en una buena práctica
    Dado que la 412 de 450002 tiene 5.1 y 5.3 BUENA_PRACTICA y 5.2 OPORTUNIDAD_MEJORA, y el borrador clasifica los tres PI
    Cuando el profesor asignado declara
    Entonces la ruta 16 responde 201
    Y la ruta 14 devuelve en declaracion las categorías de causa y de acción de los tres PI, con su tipo
```

### C-90. La carga que reemplaza hereda la clasificación

**Historia.** Como profesor que sube un export corregido, quiero que la clasificación acompañe al texto heredado, para no volver a marcarla en cada PI.

**Toca.** Función `_herencia`, `_TEXTOS_DECLARADOS_POR_PI` y `_TEXTOS_DEL_BORRADOR_POR_PI` de `app/rutas/mejora.py` (BR-MEJORA-13 hereda por `pi_id`). Ruta 14 con `heredado_de`. Pantalla P4, que muestra las casillas marcadas desde la herencia.

```gherkin
# language: es
  @C-90
  Escenario: La carga nueva hereda texto y categorías con el tipo de su semáforo
    Dado que la carga A de la 410 tiene una declaración vigente con categorías en 5.1 y la carga B la reemplaza sin borrador
    Cuando el profesor asignado pide la ruta 14 de la carga B
    Entonces borrador de 5.1 trae la causa, la acción y las categorías de la declaración de A, con version 0 y heredado_de igual a A
    Y el R-17 de B responde 409 hasta declarar
```

### C-91. La declaración anterior a la 017 queda «Sin clasificar» y se lee sin error

**Historia.** Como profesor o coordinación, quiero que las declaraciones ya hechas sigan visibles y que el sistema las rotule «Sin clasificar», para no perder trabajo y para saber qué falta.

**Toca.** Tabla `abet.mejora_declaracion_pi` (filas anteriores a V1_17 con listas vacías y `clasificada` falso, J-115). Rutas 14 y 22. Hoja «Acciones de mejora» y hoja «Constancia» del R-18. Pantalla P4. El profesor reclasifica con una declaración nueva, porque la declaración es de solo INSERT (BR-MEJORA-09).

```gherkin
# language: es
  @C-91
  Escenario: Una declaración anterior se lee con las listas vacías
    Dado que la 410 tiene una declaración hecha antes de V1_17
    Cuando el profesor asignado pide la ruta 14
    Entonces declaracion trae categorias_causa y categorias_accion vacías en cada PI
    Y la respuesta no cambia en ninguna otra clave

  @C-91
  Escenario: Reclasificar es declarar otra vez
    Dado que la 410 tiene una declaración sin clasificar y el profesor guarda un borrador con categorías
    Cuando declara la versión del borrador
    Entonces la ruta 16 responde 201 y la declaración vigente es la nueva
    Y la anterior sigue en la base sin cambios
```

## Candidatas desde la coordinación que sintetiza con el R-18

### C-92. Insignias de categoría en la vista de solo lectura de la coordinación

**Historia.** Como coordinación, quiero ver la categoría de cada causa y de cada acción junto al texto declarado, para reconocer de un vistazo qué se repite entre secciones.

**Toca.** Ruta 14 con el rol COORDINADOR (lee la declaración con sus categorías y nunca el texto del borrador heredado, BR-MEJORA-13). Pantalla P4 en solo lectura, `AnalisisPorIndicador.tsx` (componente de insignia por categoría, con texto y no solo color) y `src/servicios/tipos.ts`.

```gherkin
# language: es
  @C-92
  Escenario: La coordinación ve las insignias de la declaración vigente
    Dado que la 410 tiene una declaración con categorias_causa ["ALUMNOS"] en 5.1
    Cuando la coordinación abre P4 de la 410 en solo lectura
    Entonces la causa de 5.1 muestra la insignia "Alumnos" con su nombre escrito
    Y ninguna casilla es editable
```

### C-93. La hoja «Acciones de mejora» suma las categorías de la causa y de la acción

**Historia.** Como coordinación, quiero que cada fila declarada del R-18 traiga las categorías de su causa y de su acción, para filtrar y agrupar en Excel.

**Toca.** `abet_carga/r18.py` (`ENCABEZADOS_DE_ACCIONES`, `_ANALISIS`, `_hoja_acciones`) sobre `abet.mejora_declaracion_pi`. Ruta 22 `GET /api/resumen-curso/r18.xlsx`. Dos columnas nuevas, «Categorías de la causa» y «Categorías de la acción», con los nombres separados por «; » y «Sin clasificar» en una declaración anterior (C-91). Regla `specs/features/r18/r18.spec.md` (BR-R18-04 y BR-R18-05).

```gherkin
# language: es
  @C-93
  Escenario: La fila de acción trae las categorías con sus nombres
    Dado que la 410 de 450002 declara 5.1 con categorias_causa ["ALUMNOS"] y categorias_accion ["METODOLOGIA", "CONTENIDO"]
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Acciones de mejora» trae en la fila de 5.1 "Alumnos" en «Categorías de la causa» y "Contenido; Metodología" en «Categorías de la acción»

  @C-93
  Escenario: Una declaración anterior dice «Sin clasificar»
    Dado que la 411 tiene una declaración anterior a V1_17
    Cuando la coordinación descarga el R-18
    Entonces las dos columnas de sus filas dicen "Sin clasificar"
```

### C-94. Hoja «Síntesis por PI» con las cifras y el «Plan de acción» oficial

**Historia.** Como coordinación, quiero una hoja por curso con el esquema de la sección III del R-18 oficial de Industrial, para escribir la síntesis sin armar la tabla a mano.

**Toca.** `abet_carga/r18.py` (constante `HOJAS`, función nueva `_hoja_sintesis`), con las cifras de `cifras_del_curso()` de `abet_carga/resultados.py` (AD-177) y `abet.plan_medicion.descripcion_instrumento`, `abet.instrumento.nombre` y `abet.pi.descripcion`. Ruta 22. Por PI, la hoja trae instrumento, descripción, porcentaje que cumple (logro sobre calificados del curso), la meta del conjunto de reglas en lugar del 80 % del libro oficial y el «Plan de acción» con los dos textos oficiales. Cuando el PI no llega a la meta, el texto es «El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar, inicie el proceso de mejora: Taller Alumnos, Taller Docentes, Plan de Mejora de la Asignatura». Cuando llega, es «¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas.». La constante `NO_LOGRADO` de `r17.py` omite la cola «inicie el proceso…», así que la hoja usa un texto propio y el R-17 no se toca.

```gherkin
# language: es
  @C-94
  Escenario: La hoja nueva existe y sigue a «Acciones de mejora»
    Dado que 450002 tiene secciones con carga PUBLICADA
    Cuando la coordinación descarga el R-18
    Entonces el libro trae seis hojas, con «Síntesis por PI» después de «Acciones de mejora» y antes de «Constancia»
    Y la celda A1 de la hoja dice la marca de propuesta

  @C-94
  Escenario: Un PI debajo de la meta trae el texto oficial de mejora y uno en la meta trae la felicitación
    Dado que 5.1 queda debajo de la meta del conjunto de reglas y 5.3 la alcanza
    Cuando la coordinación descarga el R-18
    Entonces el «Plan de acción» de 5.1 es el texto de mejora con los tres talleres
    Y el de 5.3 es la felicitación oficial
    Y la columna de meta de cada PI trae la meta del sistema y no 80

  @C-94
  Escenario: Las cifras de la síntesis coinciden con la ruta 20
    Dado que 450002 tiene dos secciones con carga PUBLICADA
    Cuando la coordinación descarga el R-18 y pide GET /api/resumen-curso
    Entonces el porcentaje que cumple de cada PI de «Síntesis por PI» es el logro sobre calificados de la ruta 20
```

### C-95. Conteos por categoría y textos agrupados con su sección

**Historia.** Como coordinación, quiero ver por PI cuántas causas y cuántas acciones cae en cada categoría, separadas en oportunidades de mejora y buenas prácticas, y leer los textos agrupados por categoría con su sección, para sintetizar sin releer toda la declaración.

**Toca.** `abet_carga/r18.py` (`_hoja_sintesis`, consulta nueva sobre `abet.mejora_declaracion_pi` con `unnest` de las dos listas, la declaración vigente de cada carga como en `_VIGENTE`). Ruta 22. Por PI, un cuadro de conteo con una fila por tipo y campo (oportunidad de mejora o buena práctica, causas o acciones) y una columna por categoría más «Sin clasificar», y debajo los textos con la categoría, la sección y el texto. Un texto con varias categorías aparece una vez por categoría y el cuadro lo dice. El orden de las categorías es el del catálogo (C-88). La hoja no nombra a los profesores (BR-R18-06).

```gherkin
# language: es
  @C-95
  Escenario: El conteo separa oportunidades y buenas prácticas, causas y acciones
    Dado que 5.1 tiene dos secciones declaradas, la 410 como OPORTUNIDAD_MEJORA con causa ["ALUMNOS"] y acción ["METODOLOGIA"] y la 412 como BUENA_PRACTICA con causa ["ALUMNOS", "CONTENIDO"] y acción ["METODOLOGIA"]
    Cuando la coordinación descarga el R-18
    Entonces el cuadro de 5.1 trae Alumnos 1 en causas de oportunidad y Alumnos 1 y Contenido 1 en causas de buena práctica
    Y Metodología 1 en acciones de oportunidad y Metodología 1 en acciones de buena práctica

  @C-95
  Escenario: Los textos aparecen agrupados por categoría con su sección y sin nombres
    Dado que la causa de la 410 en 5.1 es "La entrega coincidió con la semana de parciales." con categoría ["ALUMNOS"]
    Cuando la coordinación descarga el R-18
    Entonces la hoja trae bajo «Alumnos» una fila con la sección 410 y ese texto
    Y ninguna celda de la hoja trae un nombre, un correo ni un código de estudiante

  @C-95
  Escenario: Una declaración sin clasificar cuenta en «Sin clasificar»
    Dado que la 411 declara 5.1 antes de V1_17
    Cuando la coordinación descarga el R-18
    Entonces el cuadro de 5.1 trae 1 en «Sin clasificar» de su tipo y la Constancia lo menciona
```

### C-96. Cuadros A y B vacíos con la instrucción oficial

**Historia.** Como coordinación, quiero que cada PI traiga los cuadros «A. Identifique las causas principales…» y «B. Proponga acciones concretas…» vacíos y con la instrucción oficial, para escribir mi síntesis en el Excel con el mismo esquema del R-18 de Industrial.

**Toca.** `abet_carga/r18.py` (`_hoja_sintesis`). Texto de la instrucción tomado del R-18 oficial, con la meta del sistema en lugar de 80 %, «Llene ambos cuadros (A y B) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo (B)». Las celdas A y B quedan vacías, sin fórmulas, y la hoja no las rellena con texto de los profesores (la síntesis es del coordinador). La conformidad con la plantilla oficial sigue pendiente de D-72.

```gherkin
# language: es
  @C-96
  Escenario: Cada PI trae sus dos cuadros vacíos y la instrucción
    Dado que la hoja «Síntesis por PI» tiene un bloque para 5.1
    Cuando la coordinación abre el bloque
    Entonces la celda del cuadro A y la del cuadro B existen y están vacías
    Y la instrucción dice que se llenen ambos cuadros cuando el indicador sale menor a la meta y solo el B cuando se supera

  @C-96
  Escenario: Ninguna celda de los cuadros lleva fórmula
    Cuando la prueba lee las celdas de los cuadros A y B con openpyxl
    Entonces su valor es nulo y su tipo de dato no es fórmula
```

### C-97. Guardar la síntesis del coordinador en la app

**Historia.** Como coordinación, quiero escribir y guardar en la app la síntesis de los cuadros A y B por PI, para no depender del Excel.

**Toca.** Tablas nuevas (por ejemplo `abet.sintesis_curso_pi`, de solo INSERT con versión), una ruta nueva, una pantalla nueva en P8 y su permiso en `app/permisos.py`. Es candidata aparte por pedido del plan del líder, no entra en esta spec salvo que la auditoría diga lo contrario, y queda como propuesta para MOVER_A_DESPUES.

```gherkin
# language: es
  @C-97
  Escenario: La coordinación guarda la síntesis de un PI y la ve después
    Dado que la coordinación abre la síntesis del curso 450002 en P8
    Cuando escribe el cuadro A y el cuadro B de 5.1 y guarda
    Entonces la síntesis queda en la base con su versión
    Y el R-18 siguiente trae esos textos en los cuadros de 5.1
```

### C-98. El R-17 queda igual

**Historia.** Como profesor, quiero que mi R-17 no cambie de forma ni de texto con la clasificación, porque la plantilla oficial no tiene dónde ponerla.

**Toca.** `abet_carga/r17.py` (`componer_recuadros`, `_hoja_analisis`), `abet.v_r17_por_pi` y las pruebas `test_plantilla_r17.py` y `test_r17_recuadro.py`. Sin cambios de código en el R-17. La candidata existe para fijar el límite con una prueba.

```gherkin
# language: es
  @C-98
  Escenario: Los recuadros A y B del R-17 no traen categorías
    Dado que la 410 declara con categorías en sus tres PI
    Cuando el profesor descarga su R-17
    Entonces los recuadros A y B traen solo la causa y la acción de cada PI, como antes
    Y el R-17 no cambia de bytes respecto de una declaración sin categorías
```

## Candidatas desde la base, la evidencia y la privacidad

### C-99. La migración V1_17 guarda las categorías

**Historia.** Como administrador de la base, quiero que cada declaración y cada borrador guarden sus categorías con restricciones propias, para que ningún valor ajeno entre por la API ni por un script.

**Toca.** `db/migration/V1_17__clasificacion_de_causas_y_acciones.sql` (propuesta, J-115). Tablas `abet.mejora_borrador_pi` y `abet.mejora_declaracion_pi`, con las columnas `categorias_causa` y `categorias_accion` (arreglo de texto, no nulo, valor por defecto vacío), los CHECK `ck_mejora_borrador_pi_categorias` y `ck_mejora_declaracion_pi_categorias` (cada valor del catálogo y a lo sumo cuatro elementos) y, en la declaración, la columna `clasificada` con `ck_mejora_declaracion_pi_clasificacion` (si `clasificada`, las dos listas tienen al menos un elemento). `db/plataforma/neon/crear_rol_app.sql` da a `abet_app` el INSERT y el UPDATE de las columnas nuevas de `mejora_borrador_pi` por nombre y mantiene el INSERT de tabla completa de `mejora_declaracion_pi` (BR-MEJORA-12). La alternativa de tabla hija se discute en J-115.

```gherkin
# language: es
  @C-99
  Escenario: La base rechaza una categoría ajena y una lista de más de cuatro elementos
    Dado que V1_17 está aplicada en la base desechable
    Cuando un INSERT en abet.mejora_borrador_pi trae categorias_causa {"INFRAESTRUCTURA"}
    Entonces la base responde con la violación de ck_mejora_borrador_pi_categorias
    Y un INSERT con cinco elementos recibe la misma violación

  @C-99
  Escenario: Una declaración clasificada sin categorías se rechaza y una anterior se admite
    Dado que V1_17 está aplicada
    Cuando se inserta una fila de abet.mejora_declaracion_pi con clasificada verdadera y categorias_accion vacía
    Entonces la base rechaza la fila con ck_mejora_declaracion_pi_clasificacion
    Y una fila con clasificada falsa y las dos listas vacías se admite

  @C-99
  Escenario: abet_app escribe las columnas nuevas y no corrige una declaración
    Dado que crear_rol_app.sql se aplica después de V1_17
    Cuando la prueba lista los permisos con has_column_privilege
    Entonces abet_app tiene INSERT y UPDATE de categorias_causa y categorias_accion en mejora_borrador_pi
    Y no tiene UPDATE de ninguna columna de mejora_declaracion_pi
```

### C-100. Q23 vigila el catálogo y la clasificación en las dos tablas

**Historia.** Como administrador, quiero una consulta de control que corra con las demás y avise de cualquier categoría fuera del catálogo o de una declaración clasificada sin categorías, para detectar un cambio hecho sin pasar por la API.

**Toca.** `db/pruebas/pruebas.sql` (consulta `Q23` y su entrada en la lista de `control_cero`), `tests/test_mejora_base.py` y `db/pruebas/correr_pruebas.sh`. Q23 repite el CHECK, como Q16 repite el patrón de códigos. Q23 no devuelve el texto de causa ni de acción.

```gherkin
# language: es
  @C-100
  Escenario: Q23 da cero filas con la base sembrada
    Dado que la base sembrada de pruebas tiene declaraciones clasificadas y anteriores
    Cuando correr_pruebas.sh ejecuta Q23
    Entonces Q23 devuelve cero filas

  @C-100
  Escenario: Q23 detecta una categoría fuera del catálogo sin mostrar el texto
    Dado que un superusuario deshabilita el CHECK y escribe categorias_causa {"OTRA"} en una fila de prueba
    Cuando se ejecuta Q23
    Entonces devuelve la carga y el PI de esa fila
    Y no devuelve la causa ni la acción
```

### C-101. El repositorio y el R-18 no llevan datos reales ni nombres

**Historia.** Como Jefferson, quiero que la clasificación y la síntesis no abran una vía para nombres, códigos de estudiante ni datos reales de cursos en git ni en el archivo compartido, para cumplir BR-MEJORA-10, BR-R18-06 y el acuerdo de datos reales.

**Toca.** Las pruebas `tests/test_api_mejora.py`, `tests/test_mejora_base.py` y las de `abet_carga/r18.py`, con `tests/datos_inventados/` como única fuente. El registro `evento=descarga_r18` de `app/rutas/resumen_curso.py` no suma textos ni categorías. La hoja «Síntesis por PI» no nombra profesores. Los textos de causa y acción siguen bajo los CHECK de V1_15 (ocho dígitos y correos) y no pasan por la clasificación.

```gherkin
# language: es
  @C-101
  Escenario: Ni la respuesta ni el registro repiten el texto al fallar la clasificación
    Dado que el profesor asignado declara con un PI sin categorías
    Cuando la ruta 16 responde 422
    Entonces el registro del servidor no contiene la causa ni la acción
    Y la respuesta trae solo el mensaje del contrato

  @C-101
  Escenario: Los archivos de la 017 usan solo datos inventados
    Dado que la carpeta specs/017-clasificacion-y-sintesis y sus pruebas existen
    Cuando la prueba busca códigos de 8 dígitos fuera del rango 99000001 a 99000099, correos fuera de example.invalid y los nombres de los cursos de las notas de origen
    Entonces no encuentra ninguno
```

## Candidatas desde la capacitación y el humo

### C-102. Las guías docentes explican la clasificación

**Historia.** Como profesor que se capacita, quiero que la guía diga cómo clasificar una causa y una acción, con la ayuda de cada categoría, para declarar bien desde el primer export.

**Toca.** `docs/capacitacion/guia_ambiental.md` y `docs/capacitacion/guia_quimica.md` del Front (sección «Análisis por indicador», que hoy dice que se escribe un texto en los dos campos). Pantalla P4. La guía usa los textos inventados de la spec 005 y no los de las notas de origen.

```gherkin
# language: es
  @C-102
  Escenario: Las dos guías nombran las cuatro categorías y la regla de declarar
    Cuando la prueba lee guia_ambiental.md y guia_quimica.md
    Entonces cada una nombra Contenido, Metodología, Alumnos y Articulación curricular
    Y dice que declarar exige al menos una categoría en la causa y en la acción de cada PI
```

### C-103. Las semillas inventadas y el ensayo de capacitación declaran con clasificación

**Historia.** Como Jefferson, quiero que el ensayo de capacitación y las semillas inventadas declaren con categorías, para que el R-18 de capacitación muestre una síntesis con datos y no una hoja vacía.

**Toca.** `tests/semillas_inventadas.py`, `db/herramientas/ensayar_capacitacion.py` (hoy llama a `r17.generar(..., exigir_declaracion=False)`), `db/herramientas/sembrar_quimica.py`, `db/pruebas/datos_sinteticos.sql` y `db/herramientas/cerrar_capacitacion.py`. Sin datos reales. El cierre de la capacitación conserva su rastro.

```gherkin
# language: es
  @C-103
  Escenario: El ensayo de capacitación deja declaraciones clasificadas
    Dado que ensayar_capacitacion.py corre con la base desechable
    Cuando termina
    Entonces la declaración vigente de cada carga ensayada trae categorías de causa y de acción en cada PI
    Y el R-18 del curso ensayado trae conteos distintos de cero en «Síntesis por PI»
```

### C-104. Humo con Playwright que declara con clasificación

**Historia.** Como Jefferson, quiero un humo de punta a punta que marque categorías, declare y descargue el R-18 con su síntesis, para comprobar el flujo con la pantalla real.

**Toca.** `[Front]` `e2e/humo_clasificacion.spec.ts` (archivo nuevo, junto a `humo_r18.spec.ts`) con cuentas inventadas en Preview o en el servidor local. Pantallas P4 y P8. El humo marca una categoría en la causa y dos en la acción de un PI, declara, y con la cuenta de coordinación descarga el R-18 y lee «Síntesis por PI» con la prueba del Back. No toca Production ni cuentas reales.

```gherkin
# language: es
  @C-104
  Escenario: Del borrador clasificado al R-18 con síntesis
    Dado que el profesor inventado abre P4 de la 410 con su carga PUBLICADA
    Cuando marca "Alumnos" en la causa de 5.1 y "Metodología" y "Contenido" en su acción, escribe los textos y declara
    Entonces la pantalla muestra la declaración con sus insignias
    Y la coordinación inventada descarga el R-18 y «Síntesis por PI» cuenta Alumnos 1 en causas de oportunidad de 5.1
```

## Plan previo a la auditoría

El líder propone lo siguiente para que el crítico de arquitectura lo califique con SE_SOSTIENE, CAMBIAR o DUDOSA. La columna «Veredicto» queda vacía a propósito. Los AD- son números reservados y la auditoría los confirma.

| Decisión | Propuesta del líder | Alternativa que el crítico debe pesar | Veredicto |
| --- | --- | --- | --- |
| AD-194. Catálogo de cuatro categorías (D-77 de Claudia, 2026-12-02) con código, nombre y ayuda, desde el alcance de Stefanny | CONTENIDO «Contenido», METODOLOGIA «Metodología», ALUMNOS «Alumnos» y ARTICULACION_CURRICULAR «Articulación curricular», definidas una vez en el Back y servidas en la ruta 14 | Constante solo en el Front, o tabla `abet.mejora_categoria` con FK | |
| AD-195. Quién clasifica y cuándo | El profesor clasifica la causa y la acción de cada PI, sea oportunidad de mejora o buena práctica, con una o más categorías en cada campo. Es obligatorio para declarar (422 nuevo) y opcional en el borrador | Un solo campo de categoría por PI, o clasificación a cargo de la coordinación | |
| AD-196. Forma en la base | V1_17 agrega `categorias_causa` y `categorias_accion` a `mejora_borrador_pi` y `mejora_declaracion_pi` (arreglo con CHECK de valores y valor por defecto vacío) y `clasificada` en la declaración. Las declaraciones viejas quedan «Sin clasificar» | Tabla hija `abet.mejora_categoria_pi` con carga o declaración, `pi_id`, campo y categoría, con FK a un catálogo, sin pérdida de integridad referencial pero con más consultas y más permisos | |
| AD-197. API | Las rutas 14 a 16 extienden cuerpo y respuesta (claves aditivas y cuerpo cerrado). 422 para categoría inválida o repetida (en el grupo de forma del cuerpo, antes de los 409) y 422 para clasificación faltante (solo ruta 16, después de `INCOMPLETA`) | Ruta nueva para guardar la clasificación aparte del texto | |
| AD-198. Front | Grupo de casillas por campo en `AnalisisPorIndicador.tsx`, con la ayuda de cada categoría, e insignias con nombre escrito en la vista de solo lectura de la coordinación | Lista desplegable múltiple | |
| AD-199. R-17 | Sin cambios, porque la plantilla oficial no tiene dónde ponerlas (C-98) | Agregar las categorías al texto de los recuadros A y B | |
| AD-200. R-18, hoja «Acciones de mejora» | Suma dos columnas, «Categorías de la causa» y «Categorías de la acción» | Una columna única | |
| AD-201. R-18, hoja nueva «Síntesis por PI» | Un bloque por PI como en la sección III del R-18 oficial de Industrial (instrumento, descripción, porcentaje que cumple, meta del sistema en vez de 80 %, «Plan de acción» con los dos textos oficiales, conteos por categoría de causas y de acciones separados en oportunidades y buenas prácticas, textos agrupados por categoría con su sección, y cuadros A y B vacíos con la instrucción oficial) | Dos hojas, una de conteos y otra de textos, para facilitar filtros | |
| AD-202. Síntesis guardada en la app | Candidata aparte (C-97), propuesta para MOVER_A_DESPUES | Incluirla en este sprint | |
| AD-203. Humo | `[Front]` Playwright que declara con clasificación y descarga el R-18 (C-104) | Solo pruebas del Back | |

### Decisiones abiertas

| ID | Tipo | Pregunta | Valor provisional |
| --- | --- | --- | --- |
| D-77 | Cliente (Claudia) | Las cuatro categorías de la clasificación (correo del 2026-12-02 18:31) | Contenido, Metodología, Alumnos y Articulación curricular, con la ayuda de cada una desde el alcance de Stefanny |
| D-78 | Cliente (Claudia) | Los tres «supuesto» de la tabla de áreas, que no salen del correo del 2026-12-02. ¿«Sistema e instrumentos de evaluación» y «Infraestructura y recursos educativos» pasan a Metodología, y «Gestión y coordinación académica» a Articulación curricular? | Sí, como supuesto, con la ayuda de cada categoría que lo dice. Claudia confirma o corrige |
| D-79 | Cliente (Claudia, Mechelle) | ¿El libro con «Síntesis por PI» calza con la plantilla oficial del R-18 de la carrera (relacionada con D-72), en particular el orden de los bloques y el texto del «Plan de acción» con la cola «inicie el proceso de mejora…»? | Propuesta armada desde la sección III del R-18 oficial de Industrial, marcada como propuesta en cada hoja |
| D-80 | Cliente (Claudia) | ¿La síntesis del coordinador se guarda en la app? (C-97) | No en este sprint |
| J-115 | Técnica | Arreglo con CHECK y `clasificada`, o tabla hija con catálogo, para guardar las categorías (AD-196) | Arreglo con CHECK, por su menor número de consultas. Un quinto valor exige una migración |
| J-116 | Técnica | Si el catálogo cambia, ¿una declaración vieja con una categoría retirada se reescribe o se conserva? | Se conserva, porque la declaración es de solo INSERT |
| J-117 | Técnica | ¿Una categoría sin texto es válida en el borrador? | Sí, y la declaración exige texto y categoría |
| J-118 | Técnica | ¿Los conteos de la síntesis cuentan una vez por categoría cuando un texto trae varias? | Sí, con una nota en la hoja |

### Riesgos que el crítico y las lentes deben atacar

- La herencia de BR-MEJORA-13 copia por `pi_id` y con el tipo del semáforo nuevo, así que una categoría heredada puede no corresponder a una causa que el profesor reescribe (C-90).
- Una declaración vieja con `clasificada` falso mezclada con nuevas en un mismo curso hace que los conteos de la síntesis cuenten «Sin clasificar» y oculten el desfase de causas y acciones que Stefanny quiere ver (13 causas, 8 de Alumnos, y 12 acciones, 9 de Metodología, en el ejemplo de Industrial).
- El texto oficial de «Plan de acción» contradice la constante `NO_LOGRADO` de `r17.py`, que omite la cola de los talleres. La hoja usa su propio texto y no cambia el R-17.
- La clasificación obligatoria endurece la declaración en una sección de Production con profesores que ya tienen una declaración vigente. Una declaración nueva exige reclasificar, y el R-17 de ese profesor no cambia.
- El tamaño de la hoja de síntesis crece con seis PI por curso (D-66) y varias secciones. Un libro con bloques por PI puede pasar de 200 filas en Ambiental.
- La hoja «Síntesis por PI» copia textos libres de los profesores, igual que «Acciones de mejora», y los CHECK de V1_15 frenan códigos y correos, no nombres propios.
- El pedido pide «ejemplos de Industrial de ambos, compáralos». La comparación vive en las notas de origen fuera de git. A git pasan solo los conteos (causas 8, 2, 2 y 1 en Alumnos, Contenido, Articulación y Metodología, y acciones 9, 2, 1 y 0 en Metodología, Contenido, Articulación y Alumnos) y la observación de que las causas de una buena práctica suelen faltar. La auditoría decide si esa observación exige que la causa de una buena práctica sea opcional (hoy la declaración exige causa y acción en cada PI con calificados, BR-MEJORA-09).

## Auditoría de las candidatas

La auditoría corre el 2026-12-08 con cuatro lentes y un crítico de arquitectura, cada uno en un subagente que parte de refutar. Las lentes son necesidad, solapamiento y tamaño, verificabilidad contra la base real (`wt/back-017` y `wt/front-017`) y privacidad con evidencia para la acreditación. Una pasada de completitud busca lo que ninguna candidata cubre. El líder junta los veredictos con la regla de `references/auditoria-historias.md`. Una candidata queda en el sprint si al menos dos lentes no la sacan, y sacarla significa REFUTADA o MOVER_A_DESPUES. Un FUSIONAR o un PARTIR se aplica aunque las demás lentes la dejen en pie, y cada CORREGIR entra al texto de la historia que resulta. Las cifras de los escenarios se recalculan contra los datos de prueba antes de pasar a los `.feature`.

Hechos comprobados en el código que cambian varias candidatas a la vez.

- `_violacion()` de `app/rutas/mejora.py` relanza cualquier CHECK que no sea `*_sin_codigos` ni `ck_mejora_declaracion_pi_texto`, así que un CHECK nuevo de V1_17 saldría como 500 y no como 422, contra BR-MEJORA-10.
- `_VACIAR_LOS_DEMAS` pone en NULL la causa y la acción de los PI ausentes del cuerpo y dejaría sus categorías viejas.
- `db/plataforma/neon/crear_rol_app.sql` compara con cadenas exactas las columnas que `abet_app` inserta y actualiza, y aborta con RAISE si V1_17 da permisos a columnas nuevas sin ampliar esas cadenas.
- Exigir la clasificación en la ruta 16 rompe todo lo que hoy declara sin categorías, que son `tests/test_api_mejora.py`, `test_api_cargas.py`, `test_rutas_protegidas.py`, los pasos de `test_declaracion_feature`, `test_r17_desde_la_base_feature`, `test_coordinacion_que_dicta_feature` y `test_privacidad_del_nombre_feature`, y en el Front `declararSiHaceFalta` de `e2e/comun.ts`, los humos que lo usan y `tests/spec005/declaracion.test.tsx`. El ayudante `declarar()` de `tests/cargas_de_prueba.py` inserta por SQL y no se rompe.
- Un CHECK con `<@ ARRAY[...]` y `cardinality <= 4` admite `{ALUMNOS,ALUMNOS}`, y un CHECK no admite subconsulta.
- `r17.py` fija la hora de creación en cada libro, así que el R-17 solo se compara celda por celda, como ya dice BR-R18-05.
- La regla del R-18 que prohíbe nombres de profesores es BR-R18-05. BR-R18-06 es la Constancia. C-95 y C-101 citaban mal.
- Con la 410 y la 412 de 450002 publicadas con R-2026-BORRADOR (meta 0,80), el curso da 5.1 en 72,7 % (16 de 22), 5.2 en 59,1 % (13 de 22) y 5.3 en 81,8 % (18 de 22). Con solo la 410 los tres PI quedan debajo de la meta.

### Veredictos por candidata

#### C-87. Clasificar la causa y la acción de cada PI en el borrador

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es la historia central del pedido («que se clasifique… en la sección donde el docente ya carga su export») |
| Solapamiento y tamaño | PARTIR | Mezcla el Back (rutas 14 y 15) y la pantalla P4, y juntos pasan de un día |
| Verificabilidad | CORREGIR | Faltan en «Toca» `_CLAVES_DEL_INDICADOR`, `_REGISTROS_DEL_BORRADOR`, las dos ramas de `_borrador()`, `_VACIAR_LOS_DEMAS`, `_CUERPO_DEL_BORRADOR` y `_violacion()`. Nada ordena la lista que el escenario 1 espera ordenada |
| Privacidad y evidencia | CORREGIR | El 422 de categoría no repite el valor recibido y ningún CHECK nuevo sale como 500 |

**Veredicto final.** PARTIR en C-87a (Back, rutas 14 y 15) y C-87b (Front, P4), con las correcciones. Regla aplicada, ninguna lente la saca y el PARTIR se aplica. Los escenarios nuevos cubren la categoría repetida, más de cuatro, un valor que no es lista, el 422 de forma antes del 409 `NO_PUBLICADA`, la clave ausente que deja la lista vacía y la respuesta en el orden del catálogo.

#### C-88. El catálogo de categorías y su texto de ayuda salen del Back

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | Las cuatro categorías las exige el correo de Claudia. La ayuda no debe llevar los supuestos sin respaldo de D-78 |
| Solapamiento y tamaño | CORREGIR | La ayuda por casilla es pantalla de C-87b y el escenario del CHECK es de C-99. Queda el catálogo servido por la ruta 14 |
| Verificabilidad | CORREGIR | La prueba de forma exacta de la ruta 14 en `tests/test_api_mejora.py` se rompe con la clave nueva. El texto servido no lleva «(D-78)». El catálogo vive en `abet_carga/categorias.py` |
| Privacidad y evidencia | CORREGIR | La ayuda es el único aviso que el profesor lee contra los nombres propios, así que cada categoría, y con más peso Alumnos, lleva «Describa el grupo, sin nombres, códigos ni correos de estudiantes» |

**Veredicto final.** SOBREVIVE CORREGIDA, reducida al catálogo del Back con su ayuda y la clave aditiva `categorias` en la ruta 14. Regla aplicada, ninguna lente la saca. Sin «Otro» con texto libre.

#### C-89. Declarar exige la clasificación de causa y de acción en cada PI

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | «justificar escribiendo. y detallando su clasificación». Sin exigirla, la síntesis se llena de «Sin clasificar» |
| Solapamiento y tamaño | CORREGIR | Su tamaño real incluye migrar todas las pruebas que declaran por la ruta 16. Absorbe C-91, C-98 y el escenario 1 de C-101 |
| Verificabilidad | CORREGIR | El 422 nuevo va después de los dos 422 `INCOMPLETA` y antes del bucle `normalizar`. `_DECLARAR_PI` inserta las dos listas y `_violacion()` mapea el CHECK nuevo a 422 |
| Privacidad y evidencia | CORREGIR | El 422 no repite texto ni categorías. Queda abierto si una buena práctica admite una causa sin categoría (D-82) |

**Veredicto final.** SOBREVIVE CORREGIDA y absorbe C-91 (reclasificar es declarar otra vez), C-98 (el R-17 sale igual celda por celda) y el escenario 1 de C-101 (el 422 no repite el texto y el registro no lo contiene). Regla aplicada, ninguna lente la saca. El crítico cambia AD-195, así que la exigencia se enciende con una bandera en dos pasos.

#### C-90. La carga que reemplaza hereda la clasificación

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | REFUTADA | Nada exige heredar categorías y la herencia vacía cumple BR-MEJORA-13 |
| Solapamiento y tamaño | CORREGIR | Su escenario repite el 409 del R-17 y falta heredar de una declaración sin clasificar y el cambio de tipo de OM a BP |
| Verificabilidad | SOBREVIVE | `_herencia`, `_TEXTOS_DECLARADOS_POR_PI` y `_TEXTOS_DEL_BORRADOR_POR_PI` existen y el escenario calza con el código |
| Privacidad y evidencia | CORREGIR | Una categoría se hereda solo si su texto se hereda |

**Veredicto final.** SOBREVIVE CORREGIDA. Regla aplicada, tres lentes no la sacan, y el crítico sostiene que las categorías siguen al texto que clasifican (decisión HERENCIA). Se quita la línea del 409 y entran tres escenarios, la herencia de listas vacías desde una declaración sin clasificar, la categoría sola que no se hereda (J-117) y el cambio de tipo (J-120).

#### C-91. La declaración anterior a la 017 queda «Sin clasificar» y se lee sin error

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Desde el 7 de diciembre puede haber declaraciones en Production (no verificado con una consulta) y la ruta 14 y la 22 no pueden fallar con ellas |
| Solapamiento y tamaño | FUSIONAR | No tiene código propio. Reclasificar va a C-89 y la lectura de una fila anterior va a C-99 |
| Verificabilidad | SOBREVIVE | La fila anterior se construye con un INSERT, como `_fila_declarada`, y la migración con datos con `base_desechable.abierta(hasta=(1, 16))` |
| Privacidad y evidencia | SOBREVIVE | Respeta el solo INSERT y no inventa categorías |

**Veredicto final.** FUSIONAR en C-89 y en C-99. Regla aplicada, ninguna lente la saca y la fusión se aplica.

#### C-92. Insignias de categoría en la vista de solo lectura de la coordinación

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | REFUTADA | El pedido habla del R-18, no de insignias en P4 |
| Solapamiento y tamaño | CORREGIR | La misma insignia la ve el profesor tras declarar, así que es un componente para los dos |
| Verificabilidad | SOBREVIVE | `BloqueDeLectura` existe y el patrón de Vitest de la spec 005 sirve. El coordinador de prueba no dicta la sección |
| Privacidad y evidencia | CORREGIR | El coordinador que no edita no recibe categorías del borrador (BR-MEJORA-05) |

**Veredicto final.** SOBREVIVE CORREGIDA y se une a C-108. Regla aplicada, tres lentes no la sacan. La historia pasa a ser «la declaración vigente muestra sus categorías con nombre escrito», para el profesor y la coordinación, con «Sin clasificar» en una declaración anterior.

#### C-93. La hoja «Acciones de mejora» suma las categorías de la causa y de la acción

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es lo mínimo para que la clasificación aparezca en el R-18 |
| Solapamiento y tamaño | CORREGIR | Falta la fila «Pendiente» y la enmienda de BR-R18-04 y FR-008 |
| Verificabilidad | SOBREVIVE | Falta fijar la posición de las dos columnas, porque `_fila`, `_anchos` y las pruebas dependen del índice |
| Privacidad y evidencia | CORREGIR | La fila «Pendiente» deja vacías las dos columnas nuevas y no escribe «Sin clasificar» |

**Veredicto final.** SOBREVIVE CORREGIDA y absorbe C-103a (el ayudante `declarar()` de `tests/cargas_de_prueba.py` recibe categorías opcionales). Regla aplicada, ninguna lente la saca. Las dos columnas van al final de la hoja, con varias categorías unidas por «; » en el orden del catálogo.

#### C-94. Hoja «Síntesis por PI» con las cifras y el «Plan de acción» oficial

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | «tiene que aparecer lo que se espera». La cola de los talleres es de Industrial y no se impone a otras carreras. Las cifras salen de `cifras_del_curso()` |
| Solapamiento y tamaño | CORREGIR | Absorbe C-96. No recalcula lo de «Indicadores del curso» y enmienda BR-R18-02 de cinco a seis hojas |
| Verificabilidad | CORREGIR | El Dado del escenario 2 se escribe con la 410 y la 412 publicadas. Faltan el PI sin cifra de curso por metas o niveles distintos (D-73) y el instrumento NULL |
| Privacidad y evidencia | CORREGIR | Cada bloque dice sobre cuántas secciones se calcula, sin `declarada_por` ni nombres |

**Veredicto final.** SOBREVIVE CORREGIDA y absorbe C-96 y C-105. Regla aplicada, ninguna lente la saca. El crítico cambia AD-201 y la hoja sigue su alternativa.

#### C-95. Conteos por categoría y textos agrupados con su sección

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Es el núcleo de «la capacidad de sintetizar (con ayuda por la clasificación)» |
| Solapamiento y tamaño | PARTIR | Los conteos y los textos se prueban por separado. La Constancia no admite hoy un motivo «Sin clasificar» |
| Verificabilidad | CORREGIR | Cita BR-R18-06 por BR-R18-05 y no fija el tipo de 5.1 en la 411 |
| Privacidad y evidencia | CORREGIR | Repetir un texto por categoría multiplica las copias de un nombre propio. La prueba busca los nombres y correos inventados de la semilla y los patrones, no «un nombre» |

**Veredicto final.** PARTIR en C-95a (conteos) y C-95b (textos), con las correcciones. Regla aplicada, ninguna lente la saca. C-95a absorbe C-106 y C-107 y la parte de C-101 que prueba la hoja. C-95b pone una fila por texto con sus categorías en una columna, sin repetir el texto. La Constancia no cambia, porque el conteo de «Sin clasificar» vive en la hoja nueva.

#### C-96. Cuadros A y B vacíos con la instrucción oficial

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | SOBREVIVE | Son el lugar de la síntesis del coordinador en el modelo oficial |
| Solapamiento y tamaño | FUSIONAR | Son dos celdas del bloque de C-94 |
| Verificabilidad | CORREGIR | Una celda vacía sin estilo no existe en el XML, así que el cuadro es un rango combinado con borde y la prueba lee `ws.merged_cells` |
| Privacidad y evidencia | SOBREVIVE | No toca datos personales |

**Veredicto final.** FUSIONAR en C-94 con el escenario del rango combinado. Regla aplicada.

#### C-97. Guardar la síntesis del coordinador en la app

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | MOVER_A_DESPUES | El pedido no lo pide y el modelo oficial es un Excel |
| Solapamiento y tamaño | MOVER_A_DESPUES | Tabla, ruta, pantalla en P8 y permiso pasan de un día y pisan la spec 011 |
| Verificabilidad | MOVER_A_DESPUES | No nombra tabla, ruta ni pantalla y contradice los cuadros vacíos de C-96 |
| Privacidad y evidencia | MOVER_A_DESPUES | Exige la misma normalización y Q16 ampliada. Su ausencia queda como riesgo declarado |

**Veredicto final.** MOVER_A_DESPUES. Regla aplicada, cuatro lentes la sacan.

#### C-98. El R-17 queda igual

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | REFUTADA | Es una restricción negativa y va como no-objetivo de la spec |
| Solapamiento y tamaño | FUSIONAR | Es un escenario de C-89 |
| Verificabilidad | CORREGIR | `_hoja_analisis` no existe y «mismos bytes» no se cumple. Las piezas son `_analisis_vigente` y `_recuadros` |
| Privacidad y evidencia | CORREGIR | El criterio es celda por celda |

**Veredicto final.** FUSIONAR en C-89 como «el R-17 sale igual celda por celda, con o sin categorías», con las partes del zip menos `docProps/core.xml`. Regla aplicada.

#### C-99. La migración V1_17 guarda las categorías

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | La persistencia la exigen C-87 y C-89. La columna `clasificada` no la exige nada |
| Solapamiento y tamaño | CORREGIR | `clasificada` es derivable de las dos listas. Absorbe el escenario del catálogo de C-88 y la lectura anterior de C-91 |
| Verificabilidad | CORREGIR | Faltan el bloque DO de `crear_rol_app.sql`, las pruebas de permisos por columna de `test_mejora_base.py` y `_violacion()`. El CHECK admite duplicados |
| Privacidad y evidencia | CORREGIR | CHECK de unicidad, sin nulos y aditivo en la declaración. V1_17 y `crear_rol_app.sql` se aplican desde el Windows antes de publicar el Back |

**Veredicto final.** SOBREVIVE CORREGIDA según AD-196 y J-115 cambiadas. Regla aplicada, ninguna lente la saca.

#### C-100. Q23 vigila el catálogo y la clasificación en las dos tablas

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | MOVER_A_DESPUES | El CHECK ya impide valores ajenos |
| Solapamiento y tamaño | CORREGIR | Olvida `db/plataforma/neon/controles_neon.sql`, que BR-MEJORA-11 obliga a repetir |
| Verificabilidad | CORREGIR | El escenario 1 está invertido respecto de `pruebas.sql`, donde cada consulta debe detectar su caso. Un CHECK se quita con DROP CONSTRAINT dentro de la transacción |
| Privacidad y evidencia | CORREGIR | Una consulta que no corre contra Neon no vigila Production. Q23 devuelve solo identificadores |

**Veredicto final.** SOBREVIVE CORREGIDA. Regla aplicada, tres lentes no la sacan. Toca `pruebas.sql` (caso que la dispara, `control_cero` y la lista del bloque DO), `controles_neon.sql` con su guardia de V1_17, `correr_pruebas.sh` y la lista esperada de `test_mejora_base.py`.

#### C-101. El repositorio y el R-18 no llevan datos reales ni nombres

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | FUSIONAR | Es una restricción vigente (BR-MEJORA-10, BR-R18-05, regla 6 de AGENTS.md) y no una historia |
| Solapamiento y tamaño | FUSIONAR | El escenario 1 va a C-89 y la hoja a C-95. El barrido de la carpeta es una tarea |
| Verificabilidad | CORREGIR | Buscar «los nombres de los cursos de las notas de origen» obliga a escribirlos en git |
| Privacidad y evidencia | CORREGIR | El rango de datos inventados de AGENTS.md y correos fuera de `@example.invalid`. Un CHECK violado no sale como 500 ni deja «Failing row» en el registro |

**Veredicto final.** FUSIONAR. El escenario 1 y el del CHECK sin 500 van a C-87a y C-89, la prueba de la hoja a C-95a y C-95b, y el barrido queda como tarea de `tasks.md` sin historia, solo con patrones y sin lista de nombres reales en git. Regla aplicada.

#### C-102. Las guías docentes explican la clasificación

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | CORREGIR | La guía actual quedaría falsa frente al 422 nuevo |
| Solapamiento y tamaño | CORREGIR | `guia_quimica.md` no tiene la sección que la candidata supone |
| Verificabilidad | CORREGIR | El cotejo de `tests/spec013` y `tests/spec008` exige que cada texto citado exista en `src/` o en el contrato |
| Privacidad y evidencia | CORREGIR | La guía repite el aviso de no escribir nombres y explica que una declaración anterior queda «Sin clasificar» |

**Veredicto final.** SOBREVIVE CORREGIDA. Regla aplicada, ninguna lente la saca. `guia_ambiental.md` amplía su párrafo del análisis y `guia_quimica.md` recibe un paso nuevo y la fila del 422 en su tabla de errores.

#### C-103. Las semillas inventadas y el ensayo de capacitación declaran con clasificación

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | REFUTADA | Ninguna semilla ni herramienta nombrada declara |
| Solapamiento y tamaño | CORREGIR | Choca con la spec 011 (PR #89) y revierte el diseño de `ensayar_capacitacion.py` |
| Verificabilidad | CORREGIR | La premisa es falsa. Quien declara en las pruebas es `declarar()` de `tests/cargas_de_prueba.py` |
| Privacidad y evidencia | CORREGIR | El ensayo corre con exports reales y declarar ahí pondría texto inventado junto a cifras reales |

**Veredicto final.** PARTIR. C-103a (el ayudante `declarar()` con categorías opcionales) se fusiona en C-93, que es la primera historia que lo necesita. C-103b (demostración con datos clasificados en `sembrar_demostracion.py`) queda fuera hasta fusionar el PR #89. Regla aplicada, tres lentes no la sacan y la partición deja solo la pieza real.

#### C-104. Humo con Playwright que declara con clasificación

| Lente | Veredicto | Razón |
| --- | --- | --- |
| Necesidad | REFUTADA | Vitest y pytest cubren cada pieza |
| Solapamiento y tamaño | CORREGIR | Extiende `humo.spec.ts` en lugar de un archivo nuevo, y el R-18 se lee con el ingreso de `humo_r18.spec.ts` |
| Verificabilidad | CORREGIR | Debe clasificar 5.1, 5.2 y 5.3 o el botón queda deshabilitado. El R-18 se lee con `celdasDelLibro` |
| Privacidad y evidencia | CORREGIR | Una declaración es de solo INSERT, así que el humo corre solo en local con la base desechable, nunca en Preview ni Production |

**Veredicto final.** SOBREVIVE CORREGIDA. Regla aplicada, tres lentes no la sacan, y el crítico sostiene AD-203 porque es la única prueba que ve el desfase de despliegue de AD-195. Corre dos veces, con la bandera apagada y encendida. La adaptación de `declararSiHaceFalta` y de los humos que ya declaran pasa a C-87b, porque se rompen con C-89.

### Tabla del crítico de arquitectura

| Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- |
| AD-194. Catálogo único en el Back servido en la ruta 14 | SE_SOSTIENE | Una sola constante alimenta la validación, el R-18 y la prueba contra el CHECK, y servirla es aditivo | Tupla ordenada en `abet_carga/categorias.py`. Tabla con FK solo si la coordinación edita el catálogo |
| AD-195. Clasificación obligatoria para declarar desde el primer despliegue | CAMBIAR | El cuerpo cerrado obliga a publicar el Back antes que el Front, y un Front viejo recibiría un 422 que no puede resolver | Exigencia en dos pasos con una bandera del Back |
| AD-196. Arreglos con CHECK y columna `clasificada` | CAMBIAR | El CHECK admite duplicados y desorden, y `clasificada` puede contradecir las listas | Sin `clasificada`, CHECK canónico por función IMMUTABLE y CHECK de listas vacías juntas o llenas juntas |
| AD-197. Claves aditivas en las rutas 14 a 16 y 422 nuevos | SE_SOSTIENE | Un solo PUT mantiene texto y categorías bajo la misma versión y el mismo 409 | Igual, con `_VACIAR_LOS_DEMAS`, `_violacion()` y el 409 que devuelve el borrador con sus categorías |
| AD-198. Casillas por campo con ayuda e insignias con nombre | SE_SOSTIENE | Cuatro opciones múltiples se ven mejor y son accesibles con casillas | `fieldset` con `legend` por campo, por ui-con-nombre, ui-ux-pro-max y el MASTER.md |
| AD-199. El R-17 no cambia | SE_SOSTIENE | La plantilla no tiene dónde ponerlas | La prueba compara celdas, no bytes |
| AD-200. Dos columnas en «Acciones de mejora» | SE_SOSTIENE | Separar causa y acción muestra el desfase que Stefanny quiere ver | Igual. Columnas booleanas por categoría solo si la coordinación las pide |
| AD-201. Hoja «Síntesis por PI» por bloques | CAMBIAR | Faltan el texto para metas distintas, las constantes propias del R-18, la cuenta de textos junto a las menciones y su lugar en `HOJAS` | Una hoja después de «Acciones de mejora», con constantes propias y columna «Textos» |
| AD-202. La síntesis del coordinador no se guarda en este sprint | SE_SOSTIENE | Tablas, ruta, pantalla y permisos no caben y la plantilla oficial sigue abierta | Cuadros vacíos ahora y tabla de solo INSERT después de D-79 |
| AD-203. Humo con Playwright | SE_SOSTIENE | Es la única prueba que une las casillas, la ruta 16 y la hoja nueva | Local con cuentas inventadas, con la bandera apagada y encendida |
| D-77. Las cuatro categorías de Claudia | SE_SOSTIENE | Salen del correo del cliente y nadie responde en contra en el hilo | Se confirma en la reunión de capacitación |
| D-78. Los tres «supuesto» del alcance | DUDOSA | La evaluación mueve el conteo principal de Metodología, la infraestructura no es estrategia pedagógica y ninguno sale del correo | La ayuda nombra solo el alcance con respaldo y Claudia confirma |
| D-79. «Síntesis por PI» frente a la plantilla oficial del R-18 | DUDOSA | D-72 sigue abierta y la cola de los talleres es propia del R-18 de Industrial, no una omisión del R-17 | Constantes propias en `r18.py`, el R-17 intacto y la pregunta a Claudia y Mechelle con un libro de ejemplo |
| D-80. La síntesis no se guarda en la app | SE_SOSTIENE | Igual que AD-202 | Volver a preguntar tras D-79 y el primer R-18 real |
| J-115. Arreglo o tabla hija | CAMBIAR | El arreglo se sostiene, pero sin regla canónica y con `clasificada` sobrante. `crear_rol_app.sql` aborta si no se amplían sus cadenas | Arreglo `text[] NOT NULL DEFAULT '{}'` con CHECK canónico y la comprobación del rol ampliada |
| J-116. Una categoría retirada se conserva en la declaración | SE_SOSTIENE | Es la consecuencia del solo INSERT, y un CHECK que se achica invalida filas viejas | El CHECK de la declaración admite todo código que figura o figuró en el catálogo y el del borrador y la API solo los vigentes |
| J-117. Categoría sin texto válida en el borrador | SE_SOSTIENE | Permite marcar antes de escribir y la declaración exige ambas cosas | Escribir en BR-MEJORA-13 que la herencia sigue al texto, con su escenario |
| J-118. Una mención por categoría | SE_SOSTIENE | Refleja lo que marca el profesor | Columna «Textos» con el conteo sin repetir y una nota |
| HERENCIA. Las categorías se heredan con el texto | SE_SOSTIENE | Las categorías siguen al texto que clasifican y el profesor guarda antes de declarar | Heredar las dos listas en las dos consultas de herencia |
| VIEJAS. Declaraciones anteriores «Sin clasificar» | SE_SOSTIENE | No inventa categorías y respeta el solo INSERT | Aviso al profesor y conteo de «Sin clasificar» en la hoja |
| CONCURRENCIA. Versión del borrador | SE_SOSTIENE | Las categorías viajan en el mismo `_GUARDAR_REGISTRO` y la misma transacción | Una función del Back valida, rechaza repetidas y ordena antes de escribir |

### Candidatas nuevas de completitud

La pasada de completitud propone ocho faltantes (N-1 a N-8). Entran cuatro como C-105 a C-108 y salen cuatro con su razón.

| Faltante | Decisión | Razón |
| --- | --- | --- |
| N-4. La hoja dice qué cuadros llenar | Entra como C-105 | La instrucción oficial depende del resultado del curso y el coordinador necesita verlo por PI |
| N-5. Cobertura de secciones por PI | Entra como C-106 | La lente de privacidad y evidencia pide lo mismo, porque sin cobertura un conteo bajo parece un resultado |
| N-6. Totales del curso por tipo y campo | Entra como C-107 | Es la única forma de ver el desfase de causas en Alumnos y acciones en Metodología sin sumar bloques a mano, y es una suma de lo que ya calcula C-95a |
| N-8. Aviso de declaración vigente sin clasificar | Entra como C-108 | Los profesores con una declaración anterior a V1_17 no saben que deben declarar otra vez |
| N-1. Un detalle escrito por cada categoría | Fuera, con D-81 | Cambia el modelo de un texto por campo a un texto por categoría y ningún correo del cliente lo pide. Claudia decide |
| N-2. Rechazar textos de relleno | Fuera, con D-82 | Una lista de frases prohibidas da falsos positivos y negativos, y el pedido no la exige. La ayuda y la guía piden explicar |
| N-3. Causa opcional en la buena práctica | Fuera, con D-82 | Contradice BR-MEJORA-09 y el CHECK de listas llenas juntas. Es una decisión del cliente, no del sprint |
| N-7. Ejemplos por tipo en P4 | Fuera | Un ejemplo inventado en pantalla se copia como relleno, y la ayuda por categoría y la guía ya orientan |

#### C-105. «Síntesis por PI» dice qué cuadros llenar según el resultado del curso

Auditoría corta. Necesidad SOBREVIVE, porque la instrucción oficial «Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; de superarse, llene solo el segundo (B)» depende del resultado. Tamaño FUSIONAR en C-94, porque es una celda del mismo bloque. Verificabilidad CORREGIR, porque el escenario de tipos mezclados de N-4 usaba 5.2, que el curso no alcanza. Con la 410 y la 412 publicadas, 5.3 alcanza la meta (81,8 %) y la 410 la tiene en OPORTUNIDAD_MEJORA, así que la nota «Hay secciones con oportunidad de mejora en este indicador» se prueba en 5.3. Privacidad SOBREVIVE. Veredicto final FUSIONAR en C-94.

```gherkin
# language: es
  @C-105
  Escenario: El bloque indica qué cuadros llenar según el resultado del curso
    Dado que 450002 tiene la 410 y la 412 publicadas con R-2026-BORRADOR y meta 0,80
    Cuando la coordinación descarga el R-18
    Entonces el bloque de 5.1 dice "Llene los cuadros A y B"
    Y el bloque de 5.3 dice "Llene solo el cuadro B"
    Y el bloque de 5.3 trae la nota "Hay secciones con oportunidad de mejora en este indicador"

  @C-105
  Escenario: Un PI sin cifra de curso pide llenar los dos cuadros
    Dado que dos secciones de un curso inventado tienen metas distintas en 5.1
    Cuando la coordinación descarga el R-18
    Entonces el bloque de 5.1 dice "Metas distintas entre secciones" en lugar de la meta
    Y dice "Llene los cuadros A y B"
```

#### C-106. Cada bloque dice cuántas secciones declararon

Auditoría corta. Necesidad SOBREVIVE, por la lente de privacidad y evidencia. Tamaño FUSIONAR en C-95a, como fila de cobertura del cuadro de conteos. Verificabilidad CORREGIR, porque el número de secciones con carga de 450002 en la base de pruebas se recalcula antes del `.feature`, y un PI sin calificados en una sección no cuenta como pendiente (D-40). Privacidad SOBREVIVE, porque nombra la sección por su código de sección y nunca por su profesor. Veredicto final FUSIONAR en C-95a.

#### C-107. Totales del curso por tipo y campo

Auditoría corta. Necesidad SOBREVIVE, por «compáralos» del pedido. Tamaño FUSIONAR en C-95a, porque suma los mismos conteos. Verificabilidad SOBREVIVE, porque la prueba suma los bloques y compara con el cuadro. La prueba usa datos inventados y no reproduce las proporciones de Industrial. Privacidad SOBREVIVE. Veredicto final FUSIONAR en C-95a.

#### C-108. P4 avisa que la declaración vigente no está clasificada

Auditoría corta. Necesidad SOBREVIVE, porque V1_17 llega dentro de la ventana del 7 al 14 de diciembre. Tamaño FUSIONAR con C-92, porque los dos leen la declaración vigente. Verificabilidad SOBREVIVE con `@delegado_a_vitest`, a partir de una declaración con listas vacías. Privacidad SOBREVIVE. Veredicto final FUSIONAR con C-92. El texto del aviso pasa por ui-con-nombre, ui-ux-pro-max y el MASTER.md del Front.

```gherkin
# language: es
  @C-108 @delegado_a_vitest
  Escenario: P4 avisa que la declaración vigente no está clasificada
    Dado que la 410 tiene una declaración vigente con categorias_causa y categorias_accion vacías
    Cuando el profesor asignado abre P4
    Entonces ve el aviso "Su declaración no tiene clasificación. Clasifique y declare de nuevo."
    Y cada PI de la declaración vigente muestra "Sin clasificar"
```

## Decisiones resueltas por la auditoría

Cada decisión con CAMBIAR o DUDOSA queda con un valor provisional. Los valores son revisables, y los del cliente se confirman con Claudia, Stefanny y Mechelle.

| ID | Tipo | Valor provisional |
| --- | --- | --- |
| AD-195 | Crítico (cambia) | La ruta 16 exige la clasificación cuando la variable de entorno del Back `EXIGIR_CLASIFICACION` vale 1. Vale 0 por defecto. El Back sale primero con la bandera en 0 y guarda categorías, después sale el Front con las casillas y su condición `completo`, y recién entonces la bandera pasa a 1 en Production. El borrador sigue sin exigirla |
| AD-196 | Crítico (cambia) | V1_17 agrega `categorias_causa` y `categorias_accion` como `text[] NOT NULL DEFAULT '{}'` a `mejora_borrador_pi` y `mejora_declaracion_pi`, sin columna `clasificada`. Una función IMMUTABLE `abet.categorias_canonicas(text[])` exige elementos del catálogo, sin nulos, sin repetir, en el orden del catálogo y a lo sumo cuatro. La declaración suma `ck_mejora_declaracion_pi_clasificacion`, que exige las dos listas vacías juntas o llenas juntas. «Sin clasificar» se deriva de las listas vacías |
| AD-201 | Crítico (cambia) | «Síntesis por PI» es una hoja de bloques entre «Acciones de mejora» y «Constancia». Cada bloque trae instrumento, descripción, logro del curso y meta desde `cifras_del_curso()`, o «Metas distintas entre secciones», el «Plan de acción» con las constantes `R18_LOGRADO` y `R18_NO_LOGRADO` de `r18.py`, la indicación de qué cuadros llenar (C-105), la cobertura de secciones (C-106), los conteos con una columna «Textos» y la nota de J-118, los textos con una fila por texto (C-95b) y los cuadros A y B como rangos combinados vacíos. La hoja abre con los totales del curso (C-107) y lleva la marca de propuesta de D-72 y D-79 |
| J-115 | Técnica (cambia) | El arreglo de AD-196. V1_17 da INSERT y UPDATE de las dos columnas de `mejora_borrador_pi` a `abet_app` y amplía en el mismo cambio las cadenas de comprobación de `crear_rol_app.sql` y las pruebas de permisos por columna. La declaración sigue con INSERT de tabla completa y sin UPDATE. V1_17 y `crear_rol_app.sql` se aplican desde el Windows antes de publicar el Back |
| D-78 | Cliente (dudosa) | La ayuda de Metodología nombra la evaluación y no la infraestructura, y la de Articulación curricular no nombra la gestión ni la coordinación. La ayuda usa el alcance que respaldan el correo de Claudia y las clasificaciones de Stefanny, con la evaluación en Metodología como supuesto parcial, porque Stefanny clasifica cinco acciones de evaluación en Metodología, y sin la infraestructura ni la gestión. Claudia confirma o corrige, y el cambio no pide migración porque la ayuda vive en el Back |
| D-79 | Cliente (dudosa) | El R-17 conserva `NO_LOGRADO` sin cambios, porque es fiel a su plantilla. `R18_LOGRADO` copia el texto oficial de logro y `R18_NO_LOGRADO` copia el texto oficial hasta «inicie el proceso de mejora», sin la lista de talleres de Industrial. La hoja lo marca como propuesta y Claudia y Mechelle confirman con un libro de ejemplo |
| D-81 | Cliente (nueva) | Basta un texto de causa y uno de acción por PI, con una o más categorías encima. No se pide un detalle por categoría. Claudia o Stefanny deciden si lo quieren |
| D-82 | Cliente (nueva) | BR-MEJORA-09 sigue igual. Toda PI con calificados exige causa y acción con al menos una categoría cada una, también en la buena práctica, y no se filtran textos de relleno. Claudia decide si una buena práctica admite una causa sin categoría o una opción «Sin causa que declarar» |
| J-119 | Jefferson (nueva) | Las historias P1 entran a `develop` y a `main` antes del 14 de diciembre como excepción informada al congelamiento de `develop` hasta el 12, porque cada declaración anterior queda «Sin clasificar». Las P2 llegan a Production a más tardar el 15 |
| J-120 | Jefferson (nueva) | Si el tipo del PI cambia entre la carga anterior y la que la reemplaza, las categorías se heredan igual que el texto. La ruta 14 no agrega un campo nuevo, porque la ruta 16 exige guardar el borrador antes de declarar y el profesor lo revisa |

Las demás decisiones del plan previo (AD-194, AD-197 a AD-200, AD-202, AD-203, D-77, D-80, J-116 a J-118) quedan con su valor, más los ajustes de la columna «Alternativa» del crítico.

## Sprint que sale de la auditoría

P1 agrupa lo que la declaración de los profesores necesita antes del 14 de diciembre. P2 agrupa lo que el R-18 del coordinador necesita el 15. El orden de la tabla es el orden de dependencia.

| Historia | Título | Prioridad | Candidatas |
| --- | --- | --- | --- |
| US-143 | La migración V1_17 guarda las categorías con CHECK canónico y amplía los permisos de `abet_app` | P1 | C-99, con la lectura anterior de C-91 y el escenario del catálogo de C-88 |
| US-144 | El catálogo de cuatro categorías con su ayuda sale del Back en la ruta 14 | P1 | C-88 |
| US-145 | El borrador guarda y devuelve las categorías de causa y acción en las rutas 14 y 15 | P1 | C-87a, con el CHECK sin 500 de C-101 |
| US-146 | Declarar exige la clasificación cuando la bandera está encendida, y el R-17 sale igual | P1 | C-89, con C-91, C-98 y el escenario 1 de C-101 |
| US-147 | La carga que reemplaza hereda las categorías junto con su texto | P1 | C-90 |
| US-148 | P4 muestra las casillas de categoría con su ayuda y exige clasificar para declarar | P1 | C-87b, con la adaptación de `declararSiHaceFalta` y de los humos que ya declaran |
| US-149 | La declaración vigente muestra sus categorías y avisa si está sin clasificar | P1 | C-92 y C-108 |
| US-150 | Las guías de Ambiental y Química explican la clasificación y la reclasificación | P1 | C-102 |
| US-151 | «Acciones de mejora» suma las categorías de la causa y de la acción | P2 | C-93, con C-103a |
| US-152 | «Síntesis por PI» trae el bloque oficial de cada PI con su «Plan de acción» y los cuadros A y B | P2 | C-94, C-96 y C-105 |
| US-153 | «Síntesis por PI» cuenta por categoría con su cobertura y los totales del curso | P2 | C-95a, C-106, C-107 y la prueba de la hoja de C-101 |
| US-154 | «Síntesis por PI» lista los textos de cada PI con su sección y sus categorías | P2 | C-95b |
| US-155 | Q23 vigila la forma canónica y la clasificación en las dos tablas y en Neon | P2 | C-100 |
| US-156 | El humo local declara con clasificación y lee «Síntesis por PI» | P2 | C-104 |

Enmiendas que van antes del código. BR-MEJORA-07 (cuerpo de la ruta 15), BR-MEJORA-09 (422 nuevo y su orden), BR-MEJORA-11 (Q23 y `controles_neon.sql`), BR-MEJORA-12 (permisos por columna), BR-MEJORA-13 (la herencia sigue al texto), BR-R18-02 (seis hojas), BR-R18-04 y FR-008 (columnas de «Acciones de mejora»), la enmienda fechada de `specs/016-r18-y-doble-rol/spec.md` (FR-003, FR-008, US-129, US-130 y D-72, con seis hojas y trece columnas) y de sus `r18_descarga.feature` y `r18_hojas.feature`, y la sección 13.3 del contrato del Front. La enmienda de la spec 016 no va en el PR de la spec, llega con T012 antes del primer código, y `r18.spec.md` lleva una nota que lo dice. El permiso de EXECUTE de `abet_app` sobre `abet.categorias_canonicas` entra a FR-036, a BR-MEJORA-24 y a T020, T021, T081 y T082. Tarea sin historia, el barrido de la carpeta de la 017 con patrones de códigos y correos, sin lista de nombres reales en git.

### Fuera del sprint

| Candidata | Razón |
| --- | --- |
| C-97. Guardar la síntesis del coordinador en la app | MOVER_A_DESPUES por las cuatro lentes y D-80. Su ausencia en la base queda como riesgo declarado en la spec |
| C-103b. Demostración con declaraciones clasificadas | Va en `sembrar_demostracion.py` después de fusionar el PR #89 de la spec 011 |
| C-98 como historia propia | Queda como no-objetivo de la spec («el R-17 no cambia») y como escenario de US-146 |
| N-1. Detalle por categoría | D-81 |
| N-2. Rechazo de textos de relleno | D-82 |
| N-3. Causa opcional en la buena práctica | D-82 |
| N-7. Ejemplos por tipo en P4 | Un ejemplo en pantalla se copia como relleno, y la ayuda y la guía ya orientan |

Riesgos que quedan declarados. Un nombre propio en una causa o una acción no se detecta (J-36), y la ayuda, la guía y el 422 lo avisan. Las declaraciones hechas antes de encender la bandera quedan «Sin clasificar» y pueden dominar el R-18 de este ciclo. La síntesis firmada del coordinador vive solo en su Excel.
