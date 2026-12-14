# Feature Specification: Prueba real de Ambiental 2026-2 en la rama develop de Neon

**Feature Branch**: `docs/013-prueba-ambiental-2026-2` del Back (PR a `develop`), con la implementación en `feat/013-prueba-ambiental-2026-2` después de la aprobación
**Created**: 2026-12-03
**Status**: Aprobada por Jefferson en el chat el 2026-12-03 («Sí, apruebo»)
**Input**: «se hará una prueba en ambiental, se puede crear todo el proceso para que exista el R17 para dichas carreras por cada curso cuando se pueda generar el export? luego te paso los sílabos con sus coordinadores» (2026-12-02), «La base de datos debe tener esos datos por favor tiene que estar todo preparado para probarlo en dichos cursos» y «Sí, en develop» (2026-12-03)

## Épica

> **EP-13. Prueba real de Ambiental 2026-2 (propuesta).** La carrera de Ingeniería Ambiental prueba el sistema con los profesores reales de sus cursos propios de 2026-2. Cada profesor sube el export de Blackboard de su sección y obtiene su R-17. Hoy la rama develop de Neon tiene 2026-2 con el catálogo AMB-2026 y el plan de un solo curso, 450002, pero sus únicas secciones de 2026-2 son la 410 y la 411 inventadas de la demo, con cargas publicadas y la descripción «Texto de prueba.» en el plan. La épica retira esa demo, registra el plan de medición de los cursos de la prueba, carga sus secciones y sus profesores reales, permite asignarles contraseñas y comprueba curso por curso que todo está listo antes de avisarles, sin tocar la capacitación de Química de 2026-1 ni la rama principal.

Convenciones de esta spec. Todos los datos de los escenarios son inventados. Los estudiantes son del rango 99000001 a 99000055 de las pruebas y los correos son del dominio reservado `example.invalid`. Los correos, los nombres y las descripciones reales viven solo en `ABET_SIS_MED/datos_reales/ambiental_2026_2/`, fuera de todo repositorio, y en la rama develop de Neon.

Cursos de la prueba. Son los cinco cursos propios de Ambiental del horario 2026-2 («CIA Horarios 2026-2 v0 (sin aula)», del 03/08/2026), cada uno con una sola sección, que son 450001 Sistemas de Información Geográfica (304), 450002 Principios de Ingeniería Sostenible (410), 450003 Biología Ambiental (410), 450004 Química Ambiental (410) y 450046 Cálculo III (410). Los sílabos 2026-2 de los cuatro primeros nombran a su coordinador, que es también su único docente. El de 450046 todavía no llega (D-70). Los cursos de ciencias básicas con secciones mixtas de varias carreras, como Química General, quedan fuera (C-13).

Prefijos e identificadores. La épica continúa la numeración (EP-13). Las historias siguen desde US-113, porque la spec 012 termina en US-112. Las decisiones de la carrera van desde D-66 y las de Jefferson desde J-82, porque la spec 012 llega a D-65 y a J-81. Las decisiones del crítico van de AD-133 a AD-144. Las reglas nuevas son BR-PERIODO-07 y BR-PERIODO-08 de la spec viva `periodo` y BR-ACCESO-16 de la spec viva `acceso` (propuestas). Esta spec no tiene migraciones ni cambia rutas, así que el contrato del Front no cambia.

Siglas y términos. Las de las specs 001 a 012 valen aquí. «Develop de Neon» es la rama `develop` de la base en Neon, la de la vista previa de Vercel, distinta de la rama `develop` de git. «La demo de 2026-2» es lo que siembra `db/datos/periodo_2026_2_inventado.sql` en 2026-2 (las secciones 410 y 411 de 450002 con `curso_blackboard` que empieza en `SINTETICO_`, sus cargas y las cuentas `docente410` y `docente411@example.invalid`) y lo que los humos de `herramientas_neon/` publicaron sobre ellas. Un curso «listo para la prueba» es el que tiene sección, profesor activo con nombre y contraseña, y plan de medición con descripción del instrumento en 2026-2.

Los escenarios viven en `specs/013-prueba-ambiental-2026-2/aceptacion/`, en español (`# language: es`), en seis archivos. `retiro_de_la_demo.feature` contiene US-113, `plan_ambiental.feature` US-114, `siembra_ordenada.feature` US-115, `claves_de_correos_reales.feature` US-116, `cursos_listos.feature` US-117 y `guia_del_profesor_ambiental.feature` US-118. La revisión por refutación está en `revision-historias.md`.

## Lo comprobado en develop de Neon

La lectura del 2026-12-03, en solo lectura desde el Windows con el rol dueño, muestra V1_16, los periodos 2025-1 a 2026-2, las vigencias IND-2026 en 2026-1 y AMB-2026 en 2026-2, el instrumento de los cinco cursos en `abet.asignatura_so` (Trabajo Integrador, salvo Portafolio en 450004), el plan de 2026-2 solo en 450002 con 5.1, 5.2 y 5.3, y en 2026-2 solo la 410 y la 411 de 450002, con una carga PUBLICADA y una REEMPLAZADA en la 410, una PUBLICADA en la 411 y profesores de `example.invalid`. La rama principal está en V1_11 y también tiene la demo.

## Clarifications

### Session 2026-12-03

- Q: ¿Dónde se hace la prueba? → A: En develop de Neon (J-82), con la vista previa de Vercel. La rama principal y Production no cambian.
- Q: ¿Qué pasa con el coordinador que es también el único profesor de su curso? → A: Entra como PROFESOR, porque un correo tiene un solo rol (`uq_usuario_autorizado_correo` y `ck_usuario_autorizado_rol`) y la cuenta COORDINADOR no sube ni declara (`puede_subir()` y `puede_declarar()` de `app/permisos.py`). Con una sola sección, su P2 y su R-17 ya muestran lo que P7 y P8 resumirían (AD-134).
- Q: ¿Qué PI mide cada curso? → A: Ningún sílabo lo dice, así que rige el valor provisional de D-66, que cada profesor confirma antes de armar su columna en Blackboard.

### Session 2026-12-14

- Q: ¿Con qué evaluación mide cada curso sus PI y cómo se llama en el R-17? → A: Claudia León la nombra el 2026-12-14 y la tabla de evaluación del sílabo 2026-2 de cada curso la trae con ese nombre: Proyecto 3 en 450001, Proyecto en 450002, Trabajo de investigación en 450003, Trabajo de experimentación en 450004 y Proyecto en 450046. Ningún sílabo nombra «Trabajo Integrador» como evaluación, y el Portafolio de 450004 es otra evaluación, de la semana 11. El plan de 2026-2 lleva el nombre del sílabo (FR-013) y el catálogo AMB-2026 de la tabla maestra no cambia. 450002 sigue con el del catálogo mientras su plan tenga cargas (FR-005).
- Q: ¿Cómo cambia el plan de 450002, cuya sección 410 ya tiene una carga PUBLICADA con columna en sus seis PI? → A: Jefferson aprueba el 2026-12-14 el texto final de Claudia León para los seis PI de 450002 (4.1, 4.2, 4.3, 5.1, 5.2 y 5.3) y pide «subelo así», sin corregirlo. Los dos guiones aceptan el permiso explícito `-v con_cargas`, con los cursos cuyas filas con cargas pueden cambiar (FR-014), y el guion del instrumento declara también Proyecto en 450002. Sin el permiso, una fila con cargas sigue sin cambiar. El R-17 y el R-18 leen `abet.plan_medicion` al descargarse (`abet_carga/r17.py` y `abet_carga/r18.py`) y `abet.carga_columna` solo apunta al plan, sin copia del instrumento ni de su descripción, así que la carga PUBLICADA de la 410 sale después con el instrumento y la descripción nuevos.

## User Scenarios & Testing *(mandatory)*

### US-113: Retiro de la demo de 2026-2 en develop de Neon (Priority: P1)

Como Jefferson, quiero retirar de develop de Neon la demo de 2026-2 de 450002, para que la 410 real de Principios de Ingeniería Sostenible no herede cargas, profesores ni descripciones inventadas.

**Why this priority**: sin el retiro, la 410 real aparece «Publicada» en P7 antes de que su profesora suba, su primer export entra como reemplazo de la carga inventada (`uq_carga_publicada_por_seccion`), D10 del R-17 suma a `docente410` y G17 a G19 imprimen «Texto de prueba.». Además, `cargar_programacion.sql` rechaza el archivo entero con OTRO_CURSO si la 410 conserva `SINTETICO_20262_450002_410` y el CSV trae su curso real.

**Independent Test**: en una base desechable con la demo de 2026-2, una carga PUBLICADA que reemplaza a otra en la 410, otra en la 411, sus borradores y declaraciones y la siembra de Química de 2026-1, el guion en seco informa los conteos y no cambia nada, y con `--aplicar` deja 2026-2 sin la 410 ni la 411 de la demo, con Química de 2026-1 igual y con los controles Q01 a Q21 en 0.

**Acceptance Scenarios**: `aceptacion/retiro_de_la_demo.feature`.

1. **Dado** la demo de 2026-2 y la siembra de Química de 2026-1, **Cuando** el guion corre sin `--aplicar`, **Entonces** informa por tabla cuántas filas retiraría y la base no cambia.
2. **Dado** lo mismo, **Cuando** corre con `--aplicar`, **Entonces** retira las secciones de la demo, sus cargas en el orden de las claves foráneas y sus asignaciones, desactiva `docente410` y `docente411` sin borrarlas, y Química de 2026-1 queda igual.
3. **Dado** una sección de 2026-2 cuyo `curso_blackboard` no empieza en `SINTETICO_`, **Cuando** el guion corre, **Entonces** no la toca.
4. **Dado** la marca de entorno de la rama principal o ninguna marca, **Cuando** el guion corre, **Entonces** termina sin escribir.
5. **Dado** un conteo distinto del esperado en alguna tabla, **Cuando** el guion corre con `--aplicar`, **Entonces** deshace toda la transacción.

---

### US-114: Plan de medición de los cursos de Ambiental en 2026-2 (Priority: P1)

Como Jefferson, quiero registrar el plan de medición de 2026-2 de los cursos de la prueba con su PI y la descripción de su instrumento, para que el export de cada profesor tenga contra qué leerse.

**Why this priority**: sin plan, la carga de un curso no tiene PI y su R-17 no existe. Develop de Neon solo tiene el plan de 450002.

**Independent Test**: en una base desechable con la vigencia AMB-2026 en 2026-2, el guion en seco informa las filas nuevas y las descripciones que cambiaría, con `--aplicar` las registra, una segunda corrida informa 0 filas nuevas, y un PI que no es del SO del curso detiene todo nombrando la fila. Después, una carga inventada de cada curso da su R-17 con la carrera de Ambiental y sus PI.

**Acceptance Scenarios**: `aceptacion/plan_ambiental.feature`.

1. **Dado** la vigencia AMB-2026 en 2026-2 y los PI provisionales de D-66, **Cuando** el guion corre sin `--aplicar` y después con `--aplicar`, **Entonces** la primera corrida no cambia la base y la segunda registra una fila por curso y PI.
2. **Dado** el plan de 450002 con «Texto de prueba.», **Cuando** el archivo de descripciones trae otra para 450002, **Entonces** el guion la actualiza y lo informa.
3. **Dado** un PI que no es de un SO del curso en `abet.asignatura_so`, **Cuando** el guion corre, **Entonces** termina con error, nombra el curso y el PI y no escribe nada.
4. **Dado** una fila de plan con cargas, **Cuando** el guion intentaría cambiarla, **Entonces** se niega y lo informa (AD-140).
5. **Dado** el archivo de descripciones dentro de un repositorio de git, **Cuando** el guion corre, **Entonces** se niega a leerlo.
6. **Dado** el plan registrado, **Cuando** una carga inventada de cada curso se publica y se declara, **Entonces** cada curso da un R-17 PROVISIONAL de Ambiental con sus PI.
7. **Dado** el plan registrado, **Cuando** el guion del instrumento corre sin `aplicar` y después con `aplicar`, **Entonces** la primera corrida no cambia la base y la segunda deja en los cinco cursos la evaluación de su sílabo, con el catálogo como estaba (FR-013 y FR-014).
8. **Dado** una carga de un curso declarado, **Cuando** su instrumento cambiaría, **Entonces** el guion del instrumento se niega, nombra el curso y no escribe nada.
9. **Dado** la marca de la rama principal, **Cuando** el guion del instrumento corre con `aplicar`, **Entonces** escribe solo con `-v principal=1` y la huella de la corrida en seco.
10. **Dado** el instrumento del sílabo registrado, **Cuando** cada curso publica y declara una carga inventada, **Entonces** su R-17 nombra en la columna del instrumento la evaluación de su sílabo.
11. **Dado** una carga PUBLICADA de 450002 y otra descripción suya en el CSV, **Cuando** el plan corre con el permiso de otro curso, **Entonces** se niega y nombra 450002, y con el permiso de 450002 escribe la descripción e informa la fila con cargas que cambió (FR-014).
12. **Dado** una carga PUBLICADA de 450002, **Cuando** el guion del instrumento corre sin permiso, **Entonces** se niega y nombra 450002, y con el permiso de 450002 deja la evaluación del sílabo en los cinco cursos e informa la fila con cargas que cambió (FR-014).

---

### US-115: Siembra ordenada de la prueba con controles (Priority: P1)

Como Jefferson, quiero cargar la programación real de 2026-2 y correr los pasos en un orden fijo, con un respaldo y los controles al cierre de cada uno, para que un error se detecte en el paso que lo causa y Química de 2026-1 nunca cambie.

**Why this priority**: el orden cambia el resultado. La 410 solo se recrea con su curso real después del retiro, una cuenta registrada como COORDINADOR antes que la programación no puede subir, y un plan con un PI que luego cambia queda atado a las cargas (AD-143).

**Independent Test**: en una base desechable con la demo y la siembra de Química, la secuencia retiro, plan y programación con datos inventados deja las cuatro secciones de los cursos con sílabo, cada una con su profesor, con las partes 1 a 7 y 9 de la huella de Ambiental iguales, con `alcance_capacitacion.sql` igual para 5643 en 2026-1 y con Q01 a Q21 en 0.

**Acceptance Scenarios**: `aceptacion/siembra_ordenada.feature`.

1. **Dado** develop después del retiro y el plan, **Cuando** `cargar_programacion.py` corre con las secciones de los cursos, **Entonces** crea cada sección con su profesor activo y con nombre.
2. **Dado** la siembra terminada, **Cuando** corren la huella por partes, `alcance_capacitacion.sql` y los controles, **Entonces** las partes 1 a 7 y 9 no cambian, Química de 2026-1 conserva sus 18 secciones, 18 profesores y 1 alcance, y Q01 a Q21 dan 0.
3. **Dado** un paso que falla, **Cuando** la secuencia se detiene, **Entonces** los pasos siguientes no corren y el respaldo previo permite restaurar.

---

### US-116: Contraseñas para los correos reales de develop (Priority: P1)

Como Jefferson, quiero asignar desde mi terminal la contraseña de cada profesor real de la prueba, para que ingrese a la vista previa sin que la clave quede en ningún archivo ni registro.

**Why this priority**: sin contraseña nadie ingresa, y la herramienta actual (`herramientas_neon/asignar_claves.py`) termina con 2 ante un correo que no es de `example.invalid`.

**Independent Test**: en una base desechable con la marca `preview`, la herramienta asigna con getpass la clave de un correo de prueba que no es de `example.invalid`, guarda solo el hash Argon2id y no escribe la clave en la salida, y con la marca de la rama principal o sin marca se niega.

**Acceptance Scenarios**: `aceptacion/claves_de_correos_reales.feature`.

1. **Dado** la marca `preview`, **Cuando** la herramienta recibe un correo activo de cualquier dominio, **Entonces** pide la clave con getpass y guarda solo su hash.
2. **Dado** la marca de la rama principal o ninguna, **Cuando** la herramienta recibe un correo que no es de `example.invalid`, **Entonces** termina sin escribir.
3. **Dado** un correo que no existe en `acceso.usuario_autorizado` o está inactivo, **Cuando** la herramienta corre, **Entonces** termina sin crear la cuenta.

---

### US-117: Consulta de los cursos listos para la prueba (Priority: P1)

Como Jefferson, quiero una consulta de solo lectura que diga curso por curso si está listo para la prueba y qué le falta, para avisar a cada profesor solo cuando su curso puede recibir el export.

**Why this priority**: un aviso antes de tiempo deja al profesor con un export rechazado o sin poder ingresar, y las consultas que existen miran una cosa cada una y `profesores_sin_nombre.sql` cuenta solo secciones con carga publicada.

**Independent Test**: en una base desechable con un curso completo, uno sin plan, uno sin contraseña y uno sin sección, la consulta da LISTO en el primero y el motivo en los demás, sin correos, nombres ni códigos de estudiante en la salida.

**Acceptance Scenarios**: `aceptacion/cursos_listos.feature`.

1. **Dado** los cursos de la prueba, **Cuando** corre la consulta con el periodo 2026-2, **Entonces** da una fila por curso y sección con LISTO o con el primer faltante (SIN_SECCION, SIN_PROFESOR, SIN_NOMBRE, SIN_CONTRASENA, SIN_PLAN o SIN_DESCRIPCION).
2. **Dado** la salida de la consulta, **Cuando** se busca un correo, un nombre o un número de ocho cifras, **Entonces** no aparece ninguno.
3. **Dado** la consulta, **Cuando** corre con el rol de solo lectura, **Entonces** no escribe nada.

---

### US-118: Guía del profesor de Ambiental (Priority: P2)

Como profesor de un curso de Ambiental, quiero una guía corta que diga cómo crear en Blackboard la columna de cada PI de mi curso, con qué escala calificarla, cómo descargar el export, subirlo, declarar el análisis y descargar mi R-17, para que la carga salga bien a la primera.

**Why this priority**: en Ambiental el profesor arma su columna, a diferencia de Química, donde la preparó la Oficina de Calidad, y una columna mal nombrada o un PI del plan sin columna rechaza el export entero (PI_DEL_PLAN_AUSENTE).

**Independent Test**: Vitest compara cada nombre de columna y cada mensaje que la guía cita con el lector del Back y con los textos de P2 a P6, como hace la guía de Química, y la guía no trae datos reales.

**Acceptance Scenarios**: `aceptacion/guia_del_profesor_ambiental.feature`.

1. **Dado** la guía, **Cuando** se compara el ejemplo de columna con el patrón del lector, **Entonces** el lector lo acepta y la guía avisa que no se usan guiones.
2. **Dado** la guía, **Cuando** se leen sus pasos, **Entonces** incluye declarar el análisis antes de descargar el R-17 y avisa que el R-17 sale provisional.
3. **Dado** la guía, **Cuando** la revisa el preflight, **Entonces** no trae correos fuera de `example.invalid`, nombres reales ni números de ocho cifras fuera del rango 99.

---

### Edge Cases

- El coordinador que es también el único profesor de su curso entra como PROFESOR (AD-134). Una cuenta COORDINADOR con secciones rompe Q20, y `registrar_coordinacion.py` no cambia el rol de una cuenta existente.
- 450046 no tiene sílabo ni docente conocido, así que la prueba cubre cuatro cursos hasta que llegue su dato (D-70). La consulta de US-117 lo muestra como SIN_SECCION.
- Un export con la columna del PI calificada sobre 20 o sobre 100 da NIVEL_FUERA_DE_ESCALA por fila. La guía pide calificar de 1 a 4 (D-69).
- Un PI del plan sin columna en el export rechaza la carga entera, y un PI con cargas ya no cambia sin borrar evidencia real (AD-140), por eso cada profesor confirma su PI antes de armar la columna.
- Todo R-17 de la prueba sale PROVISIONAL, porque las reglas de AMB siguen en BORRADOR (AD-139).
- La ventana de registro de Química (30-11 al 12-12) está abierta, así que develop de Neon puede tener cargas reales de 5643 en 2026-1. Ningún guion de esta spec escribe fuera de 2026-2.
- Restablecer develop de Neon desde la rama principal borra las cargas reales de la prueba y devuelve la demo, por eso J-84 extiende el congelamiento.
- Mientras dure la prueba, `herramientas_neon/humo_preview_con_error.sh` y `e2e_version/vista_previa_coordinacion.spec.ts` no sirven en develop, porque esperan la 410 de la demo.

## Requirements *(mandatory)*

- **FR-001** El guion de retiro (propuesta, `db/datos/retirar_demo_2026_2.sql`) corre en seco salvo con `-v aplicar=1`, exige la marca de entorno `preview` de `marcar_entorno.sql`, identifica la demo por periodo 2026-2, `curso_blackboard LIKE 'SINTETICO_%'` y profesores de `example.invalid`, nunca solo por el número de sección, y no toca 2026-1.
- **FR-002** El retiro borra en una transacción y en el orden de las claves foráneas `mejora_declaracion_pi`, `mejora_declaracion`, `mejora_borrador_pi`, `mejora_borrador`, `medicion`, `rechazo_fila`, `carga_fila`, `carga_columna`, las cargas (primero la que reemplaza), los `archivo_origen` y los `estudiante` que quedan sin filas, `docente_seccion` y `seccion`, compara cada conteo con el esperado y deshace todo si alguno difiere.
- **FR-003** El retiro pasa a `activo = false` las cuentas `example.invalid` asignadas a la demo y pasa también a `activo = false` las cuentas COORDINADOR inventadas con alcance AMB, salvo la de seguimiento de J-86, que conservan su alcance porque una cuenta COORDINADOR activa sin alcance rompe Q20, sin borrar ninguna cuenta.
- **FR-004** El plan de la prueba (propuesta, `db/datos/plan_ambiental_2026_2.sql`) declara en VALUES el curso y el PI de cada fila de D-66, lee las descripciones de un CSV fuera de todo repositorio con `\copy` del archivo `descripciones_plan_2026_2.csv` de la carpeta de `-v carpeta`, exige la marca de entorno `preview`, comprueba antes de escribir que cada PI es de un SO del curso en `abet.asignatura_so` de AMB-2026 y nombra la fila que falla, corre en seco salvo con `-v aplicar=1` y repite sin duplicar.
- **FR-005** Una fila de plan existente con otra descripción se actualiza y se informa. Una fila con cargas no cambia sin el permiso explícito de su curso (FR-014), y una fila de la base que el guion no declara para los cursos de la prueba se informa y no se borra.
- **FR-006** La programación de la prueba usa `db/herramientas/cargar_programacion.py` sin cambios, con un CSV fuera de todo repositorio que trae periodo, asignatura, sección, correo, curso de Blackboard y nombre.
- **FR-007** La siembra sigue el orden respaldo cifrado, controles y huella por partes, retiro, plan, programación, contraseñas y consulta de US-117, con los controles al cierre de cada paso. Corre desde el Windows con `en_windows.py`, nunca desde la Mac.
- **FR-008** La huella de Ambiental se compara parte por parte, con las partes 1 a 7 y 9 iguales antes y después, y Química de 2026-1 se vigila con `alcance_capacitacion.sql` (18 secciones, 18 profesores y 1 alcance).
- **FR-009** La herramienta de contraseñas (propuesta, `db/herramientas/asignar_claves.py`, versionada desde `herramientas_neon/`) acepta un correo de cualquier dominio solo con la marca `preview`, pide la clave con getpass, guarda solo el hash Argon2id, nunca crea cuentas y nunca escribe la clave en la salida ni en un archivo.
- **FR-010** La consulta de la prueba (propuesta, `db/plataforma/neon/cursos_listos_prueba.sql`) recibe `-v periodo` y la lista de asignaturas, da una fila por curso y sección con LISTO o con el primer faltante en el orden de US-117, lee `acceso.credencial` solo con EXISTS y no muestra correos, nombres ni códigos.
- **FR-011** La guía del profesor (propuesta, `docs/capacitacion/guia_ambiental.md` del Front) cita solo columnas y mensajes que el lector y las pantallas dan hoy, sin datos reales.
- **FR-012** Toda herramienta de esta spec que lee un archivo real se niega a leerlo dentro de un repositorio de git (FR-009 de la spec 006), y ningún correo, nombre ni descripción real entra a git (preflight).
- **FR-013** El guion del instrumento (`db/datos/instrumento_plan_ambiental_2026_2.sql`) declara en VALUES la evaluación de la tabla de evaluación del sílabo 2026-2 de 450001, 450002, 450003, 450004 y 450046 (D-67), agrega a `abet.instrumento` de AMB-2026 los nombres que falten y cambia solo `abet.plan_medicion.instrumento_id` de las filas de 2026-2 de esos cursos, que leen el R-17, el R-18 y P6. No toca `abet.asignatura_so`. Se niega sin escribir si un curso declarado no tiene plan en 2026-2 o si una fila con cargas cambiaría de instrumento (FR-005), corre en seco salvo con `-v aplicar=1` y sigue la marca de entorno y la huella de `plan_ambiental_2026_2.sql` en la rama principal.
- **FR-014** Los dos guiones del plan aceptan el permiso explícito `-v con_cargas`, una lista de códigos de curso separados por comas. Una fila con cargas de un curso del permiso cambia su descripción (`plan_ambiental_2026_2.sql`) o su instrumento (`instrumento_plan_ambiental_2026_2.sql`), y la de un curso fuera del permiso sigue deteniendo todo sin escribir (FR-005). Un curso del permiso que el guion no declara termina con error sin escribir. Los dos guiones bloquean con `FOR UPDATE` las filas del plan de los cursos declarados antes de mirar sus cargas, la huella cuenta en `con_cargas` las filas con cargas que cambian y la salida las nombra por curso y PI. El permiso va en la corrida en seco y en la que escribe, y en la rama principal la escritura exige además la huella de la corrida en seco.

## Success Criteria *(mandatory)*

- **SC-001** Los escenarios de los seis `.feature` tienen su prueba en pytest-bdd o en Vitest, y pasan.
- **SC-002** Después de la siembra en develop de Neon, la consulta de US-117 da LISTO en 450001, 450002, 450003 y 450004 y el faltante de 450046.
- **SC-003** Antes y después de cada escritura en develop de Neon, las partes 1 a 7 y 9 de la huella de Ambiental y la salida de `alcance_capacitacion.sql` son iguales y Q01 a Q21 dan 0.
- **SC-004** El export real de cada curso listo, subido por su profesor en la vista previa, se publica y da su R-17 PROVISIONAL, registrado sin datos personales en `audit.md`.
- **SC-005** Ningún archivo del repositorio trae un correo fuera de `example.invalid`, un nombre real ni una descripción real, como revisa el preflight.

## Decisiones abiertas

De la carrera, de Claudia León y de los profesores (D). Mientras no se decidan, rige el valor provisional.

| ID | Decisión | Valor provisional | Quién decide |
| --- | --- | --- | --- |
| D-66 | El PI de cada curso de la prueba | 450001 2.1 y 7.1, 450002 5.1 a 5.3 (el plan que ya está), 450003 1.3, 450004 6.2 y 450046 1.2. Cada profesor lo confirma antes de armar su columna, y el plan se escribe solo después de esa confirmación (AD-140) | Claudia León con cada profesor |
| D-67 | El instrumento de Biología Ambiental, cuyo sílabo no tiene «Trabajo Integrador» | Resuelta el 2026-12-14: Claudia León nombra el Trabajo de investigación, que el sílabo trae con ese nombre, y lo mismo vale para la evaluación de los demás cursos (FR-013) | Claudia León |
| D-68 | La descripción del instrumento de cada curso | La evaluación candidata del sílabo con su semana, peso y logros, escrita por Jefferson en el CSV fuera de git | Cada profesor |
| D-69 | La escala de la columna del PI en Blackboard (aplica D-30) | Columna de 4 puntos, calificada de 1 a 4 | Claudia León con Stefanny Montaño |
| D-70 | El docente y el sílabo de 450046 Cálculo III | El curso queda fuera de la siembra hasta que lleguen | Claudia León |
| D-53 | Quién entrega los R-17 de Química General a la Oficina de Calidad (spec 008) | Sigue igual | Oficina de Calidad |

De Jefferson (J).

| ID | Decisión | Valor provisional |
| --- | --- | --- |
| J-82 | Dónde se hace la prueba | Cerrada el 2026-12-03 con «Sí, en develop». Develop de Neon con la vista previa de Vercel, sin tocar la rama principal |
| J-83 | Cómo se registra el plan | Guion de datos con los PI en VALUES y las descripciones en un CSV fuera de git, en vez de una herramienta Python nueva o un guion por curso (AD-133 y la lente de tamaño) |
| J-84 | Hasta cuándo sigue congelada develop de Neon | Hasta que los R-17 de Ambiental estén descargados y respaldados, después del 12-12 de J-56 (AD-136) |
| J-85 | La herramienta de contraseñas para correos reales | Pasa a `db/herramientas/asignar_claves.py`, versionada y probada, y acepta cualquier dominio solo con la marca `preview` |
| J-86 | Las cuentas inventadas que ven Ambiental | `docente410` y `docente411` pasan a inactivas, y `coordinacion@example.invalid` queda activa con alcance AMB como cuenta de seguimiento de Jefferson, porque ninguna cuenta real de coordinación entra en la prueba (AD-134 y AD-141) |
| J-87 | El ensayo antes de escribir en develop de Neon | Primero el clúster desechable de las pruebas. Después, una rama hija desechable de develop en Neon, desde el Windows, donde la siembra corre completa antes de repetirla en develop (AD-137) |
| J-51 | El coordinador que también dicta (spec 008) | Sigue abierta. En esta prueba entra como PROFESOR |

## Fuera de alcance

- La coordinación por curso con el mismo correo del profesor (C-03) y la cuenta de carrera de la Secretaría Académica (C-04), que vuelven con J-51.
- Química General y los demás cursos de ciencias básicas con secciones mixtas (C-13), que esperan la decisión de qué alumnos entran en el R-17 de cada carrera.
- Una migración para que un correo tenga dos roles (AD-134).
- La prueba en Production y la rama principal de Neon, que esperan la versión siguiente al 12-12.
- Las categorías de las causas y acciones del R-17 que propone Claudia León el 2026-12-02, que van en una spec aparte.
