---
name: Periodo y secciones
description: Periodo vigente y conjunto de reglas de una carga nueva desde la configuración de la API, datos inventados del periodo 2026-2 y lista de secciones al alcance del usuario.
targets:
  - ../../../app/main.py
  - ../../../app/rutas/secciones.py
  - ../../../app/rutas/resultados.py
  - ../../../db/datos/periodo_2026_2_inventado.sql
  - ../../../app/rutas/periodos.py
  - ../../../app/configuracion.py
  - ../../../db/migration/V1_13__cargar_reglas_industrial.sql
  - ../../../db/datos/plan_quimica_2026_1.sql
  - ../../../db/datos/retirar_demo_2026_2.sql
  - ../../../db/datos/plan_ambiental_2026_2.sql
  - ../../../db/plataforma/neon/cursos_listos_prueba.sql
---

# Periodo y secciones

> **Estado al 2026-12-19.** BR-PERIODO-09 suma el cambio fechado de la entrega 2 de la spec 025 (T722), escrito antes de su código. **Estado al 2026-12-17.** BR-PERIODO-09 llega con la spec 025 (T624), escrita antes de su código, y su línea de Verification con T710. **Estado al 2026-12-03.** BR-PERIODO-07 y BR-PERIODO-08 llegan con la fase 1 de la spec 013 (T010), escritas antes de su código. **Estado al 2026-11-23.** BR-PERIODO-05 y BR-PERIODO-06 llegan con la fase 1 de la spec 008 (T010), escritas antes de su código, y BR-PERIODO-02 suma su cambio fechado. Los archivos nuevos de `targets` nacen con T021, T022 y T033 de esa spec. **Estado al 2026-11-18.** BR-PERIODO-01 y BR-PERIODO-04 suman los cambios fechados de la spec 004 (T010), escritos antes de su código. **Estado al 2026-10-30.** Reglas de la fase 1 de contrato (T014), escritas antes del código. Los archivos de `targets` nacen en las fases 2 y 3, y la sección Verification se llenó el 2026-10-30 con la corrida del corte 1 (T061); las reglas del corte 2 la reciben con T088.

Esta spec viva fija de dónde toma la interfaz de programación de aplicaciones (application programming interface, API) el periodo vigente y el conjunto de reglas de una carga nueva, qué datos del periodo 2026-2 siembra el script de datos y qué devuelve la lista de secciones. Cada regla de negocio (business rule, BR) nombra su fuente en `specs/001-mvp-carga-r17/spec.md`, sean historias de usuario (user stories, US), requisitos funcionales (functional requirements, FR) o decisiones abiertas (D). Cada regla nombra también la restricción o la consulta de control de la base que la respalda y el escenario que la prueba, citado por su título. Los textos entre «» son literales, y lo marcado «(propuesta)» no está fijado en las decisiones de la spec, como en los `.feature`, aunque algún escenario ya lo compruebe. Los ejemplos usan solo datos inventados.

## User Stories

| ID | Descripción | Corte |
| --- | --- | --- |
| US-03 | Preparar el periodo 2026-2 con datos inventados | 1 |
| US-06 | Ver solo las secciones propias del periodo (la lista de secciones) | 1 |
| US-68 | Reglas de Industrial y comprobación de arranque por carrera (spec 008) | spec 008 |
| US-73 | Cada cuenta elige el periodo que trabaja (spec 008) | spec 008 |
| US-113 | Retiro de la demo de 2026-2 en develop de Neon (spec 013) | spec 013 |
| US-114 | Plan de medición de los cursos de Ambiental en 2026-2 (spec 013) | spec 013 |
| US-115 | Siembra ordenada de la prueba con controles (spec 013) | spec 013 |
| US-117 | Consulta de los cursos listos para la prueba (spec 013) | spec 013 |

## Business Rules

### BR-PERIODO-01: Periodo vigente desde la configuración
- La base no marca un periodo como vigente, así que la API lo toma de la variable `PERIODO_VIGENTE`, que en el piloto vale `2026-2`.
- Al arrancar, la API comprueba que `abet.periodo` tenga ese `codigo` (`uq_periodo_codigo`). Si no lo tiene, el arranque se detiene con «PERIODO_VIGENTE 2027-1 no existe en abet.periodo» (propuesta), con el valor configurado, y `abet.carga` no gana filas.
- `GET /api/secciones` sin el parámetro `periodo` usa `PERIODO_VIGENTE`.
- **Fuente**: FR-007, US-03 (escenario 4), Principio I de la constitución y `uq_periodo_codigo`.
- **Prueba**: «La API no arranca con un periodo o un conjunto de reglas que la base no conoce» (`base_neon.feature`).
- **Cambio del 2026-11-18 (spec 004, US-37).** `GET /api/resultados` sin el parámetro `periodo` usa también `PERIODO_VIGENTE` (BR-RESULTADOS-01). **Prueba**: ningún escenario pide la ruta 12 sin `periodo`, así que lo comprueba `tests/test_api_resultados.py`.

### BR-PERIODO-02: Conjunto de reglas de una carga nueva
- La base tampoco marca un conjunto de reglas como vigente, así que cada carga nueva toma el de la variable `CONJUNTO_REGLAS`, que en el piloto vale `R-2026-BORRADOR`, y lo guarda en `carga.conjunto_reglas_id`. La clave foránea `fk_carga_reglas` exige que el conjunto sea de la carrera de la carga.
- Al arrancar, la API comprueba que `abet.conjunto_reglas` tenga esa `version` para Ambiental (`uq_conjunto_reglas`). Si no la tiene, el arranque se detiene con «CONJUNTO_REGLAS R-NO-EXISTE no existe para Ambiental» (propuesta), con el valor configurado.
- `carga.conjunto_reglas_id` no se edita en una carga publicada, porque `abet_app` no tiene UPDATE sobre esa columna (US-02). Un cambio de reglas entra por una carga nueva que reemplaza a la anterior en el corte 2 (BR-CARGA-19).
- Los parámetros de la medición viven en `abet.conjunto_reglas` y `abet.parametro_valor`, nunca en constantes del código. R-2026-BORRADOR define META_LOGRO en 0,80 y NIVEL_ESPERADO en 3 y deja CORTE_ROJO, CONVERSION_NIVEL_0_1 y TRATO_SIN_EVIDENCIA en PENDIENTE (V1_06).
- **Fuente**: FR-007, US-03 (escenario 4), Principios I y IV de la constitución, `fk_carga_reglas`, `uq_conjunto_reglas` y V1_06.
- **Prueba**: «La API no arranca con un periodo o un conjunto de reglas que la base no conoce» y «abet_app solo actualiza el estado y los conteos de una carga» (`base_neon.feature`), «El export correcto queda publicado entero» (`carga.feature`) y «Con reglas aprobadas el R-17 sale sin franja» (`r17_constancia.feature`).
- **Cambio del 2026-11-23 (spec 008, US-68).** La comprobación de arranque deja de mirar solo Ambiental y revisa el conjunto de cada carrera con plan de medición (BR-PERIODO-06). Cada carga sigue tomando el conjunto de la carrera de su plan, así que una carga de 5643 en 2026-1 guarda el R-2026-BORRADOR de IND que siembra V1_13. **Prueba**: «Una carga de 5643 toma las reglas de Industrial y la vista da la regla de la meta» y «Una carga de 450002 sigue con las reglas de Ambiental» (`specs/008-ciclo-quimica-industrial/aceptacion/catalogo_industrial.feature`).

### BR-PERIODO-03: Datos del periodo por script y solo inventados
- La vigencia del catálogo, las secciones y el plan de medición son datos operativos de `db/datos/periodo_2026_2_inventado.sql` y nunca entran en una migración.
- El script registra AMB-2026 como catálogo vigente de Ambiental en 2026-2 (`pk_catalogo_vigencia`) y las secciones 410 y 411 de 450002 con `curso_blackboard` «SINTETICO_20262_450002_410» y «SINTETICO_20262_450002_411» (`uq_seccion` y `uq_seccion_curso_bb`).
- Registra también el plan con los indicadores de desempeño (performance indicators, PI) 5.1, 5.2 y 5.3 del resultado del estudiante (student outcome, SO) 5 (`uq_plan_medicion` y `fk_plan_medicion_vigencia`) y los usuarios de BR-ACCESO-01, y la consulta de control Q05 devuelve 0 filas.
- El script se puede repetir sin duplicar filas (propuesta, con `ON CONFLICT DO NOTHING`).
- Todo número de 8 dígitos del script empieza con 99 y todo correo termina en «@example.invalid». El número de sección no admite ceros a la izquierda, y `ck_seccion_numero` rechaza «0410».
- El plan de 2026-2 es el valor provisional de D-09, y `abet_app` no escribe en `seccion`, `plan_medicion`, `catalogo_*` ni en las reglas (US-02).
- **Fuente**: US-03, FR-006, D-09, Principio IV de la constitución, `ck_seccion_numero` y la consulta de control Q05.
- **Prueba** (`base_neon.feature`): «Sembrar la vigencia, las secciones 410 y 411 y el plan de 450002», «Repetir el script de datos no duplica filas», «El número de sección no admite ceros a la izquierda» y «El script de datos solo trae datos inventados».

### BR-PERIODO-04: Lista de secciones del periodo
- `GET /api/secciones?periodo=2026-2` devuelve las secciones del periodo al alcance del usuario (BR-ACCESO-07), cada una con `seccion_id`, la asignatura con su `codigo` y su `nombre`, `numero`, `periodo`, los PI de su plan (`pi`), `tiene_plan` y el estado de su carga.
- `estado` vale «PUBLICADA» cuando la sección tiene una carga en ese estado, con su `carga_id`, `filas_leidas` y `filas_aceptadas`, y «SIN_CARGA» en otro caso, con esos tres campos nulos (propuesta, el valor «SIN_CARGA»). Una sección cuyas cargas están todas RECHAZADA o REEMPLAZADA sale «SIN_CARGA» (propuesta). `uq_carga_publicada_por_seccion` garantiza una sola carga PUBLICADA por sección.
- `tiene_plan` es falso cuando `abet.plan_medicion` no tiene filas de esa asignatura y ese periodo. Entonces `pi` viene vacío, la pantalla P2 desactiva «Subir export» y la subida responde 422 (BR-CARGA-01).
- La respuesta del profesor no trae datos de secciones ajenas, y sin sesión la ruta responde 401 sin secciones (BR-ACCESO-06).
- Un `periodo` con otra forma que `AAAA-C`, la de `ck_periodo_codigo`, responde 422 (propuesta).
- Con la conexión por el pooler de Neon, su agrupador de conexiones, y psycopg 3 con `prepare_threshold=None`, 20 peticiones seguidas del coordinador responden 200 con la 410 y la 411 (US-17).
- **Fuente**: FR-011, US-06 (escenarios 1, 2, 3, 5 y 6), `uq_carga_publicada_por_seccion` y `ck_periodo_codigo`.
- **Prueba** (`acceso.feature`): «El profesor ve únicamente su sección», «El coordinador ve todas las secciones de la carrera», «El estado refleja la carga publicada», «Sin sesión no hay lista» y «Sección de una asignatura sin plan de medición»; en el piloto, «La API se conecta a Neon por el pooler con el rol abet_app» (`despliegue.feature`).
- **Cambio del 2026-11-18 (spec 004, US-38 y US-39).** `GET /api/resultados` valida el periodo con esta misma forma y responde 422 con «El periodo no tiene la forma AAAA-C.» (propuesta) a otra forma que `AAAA-C`, y 200 con `so` y `secciones` vacíos a un periodo sin secciones del usuario. Su `estado` «SIN_CARGA» y su lista `pi` siguen la regla de esta lista de secciones (BR-RESULTADOS-07). **Prueba**: «Un periodo mal formado responde 422» (`specs/004-reportes-docente/aceptacion/alcance_y_privacidad.feature`), y «Sin secciones en el periodo, la respuesta es una lista vacía y no un error» y «Una sección sin carga publicada no trae cifras» (`specs/004-reportes-docente/aceptacion/resultados.feature`).

### BR-PERIODO-05: Periodo elegido por cada cuenta (spec 008) (propuesta)
- `GET /api/periodos`, la ruta 18 del contrato, exige la sesión y responde `vigente`, con el valor de `PERIODO_VIGENTE`, y `periodos`, con los códigos de los periodos que tienen al menos una sección al alcance del usuario según `app/permisos.secciones_visibles()` (BR-ACCESO-07 y BR-ACCESO-13), del más reciente al más antiguo. Lleva `Cache-Control: no-store`, como toda `/api`, y figura en `tests/rutas_registradas.py`. Sin sesión responde 401 con «La sesión venció. Ingrese otra vez.» y sin datos (BR-ACCESO-10).
- Un profesor con secciones solo en 2026-1 recibe `periodos` ["2026-1"] aunque `PERIODO_VIGENTE` sea 2026-2. La coordinación de una carrera recibe los periodos en que su carrera tiene catálogo vigente con secciones, y la de un curso, los periodos de sus filas de alcance con secciones de esa asignatura.
- Las rutas que aceptan `periodo` (4, 8, 12 y 17) validan la forma `AAAA-C` de `ck_periodo_codigo` con el mismo 422 «El periodo no tiene la forma AAAA-C.», y un periodo sin secciones del usuario da una lista vacía y no un 403. Pedir otro periodo nunca agrega secciones fuera del alcance.
- La subida no exige el periodo vigente. Una sección de 2026-1 recibe su export aunque `PERIODO_VIGENTE` sea 2026-2, y el periodo que declara el export sigue BR-CARGA-12, con PERIODO_NO_COINCIDE ante otro periodo.
- El Front guarda el periodo elegido solo en el estado de `App.tsx`, sin almacenamiento del navegador, lo pasa a las rutas 4, 8, 12 y 17, ofrece el selector solo con dos periodos o más y, si la ruta 18 falla, sigue con el periodo vigente sin mostrar un error (sección 12 de `docs/01-arquitectura/frontend.md` del Front).
- **Cambio del 2026-12-10 (spec 019, US-190 y US-192).** Al arrancar con la cookie compañera y al ingresar, el Front pide la ruta 4, la 8, la 12 o la 17 sin periodo junto con la ruta 18, antes de conocer el periodo elegido, y guarda esas respuestas solo en la memoria de JavaScript de la pestaña. Cuando la ruta 18 responde, el vigente que devuelve queda como alias de la petición sin periodo, porque el Back usa el mismo `PERIODO_VIGENTE` en las dos, así que la pantalla del periodo vigente usa lo pedido sin periodo y la de otro periodo pide el suyo. En la ruta 12 y la 17, una respuesta cuyo `periodo` no es el pedido no se guarda. El periodo elegido sigue solo en el estado de `App.tsx` y las rutas no cambian.
- **Fuente**: US-73 y FR-011 de la spec 008, y el veredicto del crítico que sostiene el selector frente a cambiar `PERIODO_VIGENTE` en develop, que escondería 450002 de 2026-2 (`specs/008-ciclo-quimica-industrial/revision-historias.md`).
- **Prueba** (`specs/008-ciclo-quimica-industrial/aceptacion/periodo_elegido.feature`): «La ruta 18 lista solo los periodos con secciones al alcance de cada cuenta», «Con secciones en los dos periodos los recibe del más reciente al más antiguo», «Sin sesión la ruta 18 responde 401 y figura en la prueba de rutas registradas», «Un periodo mal formado responde 422 en las rutas que lo aceptan», «Un periodo sin secciones del usuario da una lista vacía y no un 403», «Pedir otro periodo no agrega secciones ajenas», «La subida en una sección de 2026-1 no exige el periodo vigente» y «Un export de otro periodo se rechaza con el texto de la API». Los escenarios de pantalla los prueba Vitest en el Front.

### BR-PERIODO-06: Comprobación de arranque por carrera (spec 008) (propuesta)
- Al arrancar, `app/configuracion.py` exige en `abet.conjunto_reglas` la versión de `CONJUNTO_REGLAS` para cada carrera con plan de medición en un periodo con secciones, y no solo para Ambiental (`uq_conjunto_reglas`). Si una carrera no la tiene, el arranque se detiene con un mensaje que nombra la carrera, como «CONJUNTO_REGLAS R-2026-BORRADOR no existe para la carrera IND.» (propuesta), sin la palabra «Ambiental».
- V1_13 siembra, solo con datos, R-2026-BORRADOR para IND con los parámetros de Ambiental, META_LOGRO en 0,80 y NIVEL_ESPERADO en 3 definidos y CORTE_ROJO, CONVERSION_NIVEL_0_1 y TRATO_SIN_EVIDENCIA en PENDIENTE.
- Sin el conjunto de la carrera del plan, `cargar()` lanza ConfiguracionInvalida sin escribir en `archivo_origen` ni en `carga`, y la ruta 5 responde el 500 de ERROR_INTERNO, «Ocurrió un error interno. Intente de nuevo.», sin nombrar la variable, porque la falta es un defecto del despliegue y no del archivo.
- La consulta de control Q19 lista cada carrera con plan de medición sin conjunto de reglas, con su carrera y su periodo, y devuelve 0 filas con V1_13 aplicada. Vive en `db/pruebas/pruebas.sql` con su caso que falla y, como copia literal, en `db/plataforma/neon/controles_neon.sql`.
- **Fuente**: US-68, FR-005, FR-007 y FR-021 de la spec 008, `uq_conjunto_reglas` y `fk_carga_reglas`.
- **Prueba** (`specs/008-ciclo-quimica-industrial/aceptacion/catalogo_industrial.feature`): «La migración V1_13 siembra el conjunto de reglas de Industrial», «Una carga de 5643 toma las reglas de Industrial y la vista da la regla de la meta», «Una carga de 450002 sigue con las reglas de Ambiental», «Sin el conjunto de Industrial la biblioteca no guarda nada y la ruta responde el error interno», «El arranque de la API revisa el conjunto de reglas de cada carrera con plan» y «Q19 lista una carrera con plan de medición sin conjunto de reglas».
- **Cambio del 2026-11-23 (T033).** La comprobación revisa cada carrera con plan de medición en cualquier periodo, como Q19, porque el escenario del arranque no tiene secciones en 2026-1. Sin ningún plan en la base, la versión debe existir para alguna carrera, con «CONJUNTO_REGLAS R-NO-EXISTE no existe en abet.conjunto_reglas.» (propuesta), y con dos carreras sin ella el mensaje las nombra a las dos. El mensaje de BR-PERIODO-02 pasa a «CONJUNTO_REGLAS R-NO-EXISTE no existe para la carrera AMB.». **Prueba**: «El arranque de la API revisa el conjunto de reglas de cada carrera con plan» (`catalogo_industrial.feature`) y «La API no arranca con un periodo o un conjunto de reglas que la base no conoce» (`base_neon.feature`).

### BR-PERIODO-07: Retiro de la demo de 2026-2 en develop de Neon (spec 013) (propuesta)
- `db/datos/retirar_demo_2026_2.sql` (propuesta) corre con el dueño de la base y solo con la marca `abet.entorno=preview` de `marcar_entorno.sql`. Con la marca `production` o sin marca termina con error antes de escribir.
- La demo es toda sección de 2026-2 cuyo `curso_blackboard` empieza en `SINTETICO_`. El guion nunca la identifica solo por el número de sección y nunca toca otro periodo.
- Sin `-v aplicar=1` el guion corre en seco, informa por tabla las filas que retiraría y una huella de conteos en una sola línea, y deshace la transacción. Con `-v aplicar=1` exige `-v esperado` con esa huella, la recalcula dentro de la transacción y la deshace entera si difiere.
- El borrado sigue el orden de las claves foráneas, de `mejora_declaracion_pi` a `seccion`, con la carga que reemplaza antes que la reemplazada, y quita los `archivo_origen` y los `estudiante` que quedan sin filas. Las cuentas `example.invalid` de la demo pasan a `activo = false` sin borrarse, y las cuentas COORDINADOR inventadas con alcance AMB también pasan a inactivas y conservan su alcance, porque una cuenta COORDINADOR activa sin alcance rompe Q20, salvo `coordinacion@example.invalid` (J-86).
- **Fuente**: US-113, FR-001 a FR-003, AD-135, AD-141 y AD-144 de la spec 013.
- **Prueba** (`specs/013-prueba-ambiental-2026-2/aceptacion/retiro_de_la_demo.feature`): «En seco el retiro informa y no cambia nada», «El retiro quita la demo y deja Química igual», «Una sección de 2026-2 que no es de la demo no se toca», «Fuera de develop el retiro no escribe» y «Un conteo inesperado deshace todo».

### BR-PERIODO-08: Plan de medición de la prueba de Ambiental (spec 013) (propuesta)
- `db/datos/plan_ambiental_2026_2.sql` (propuesta) declara en VALUES las filas de plan de 2026-2 con los PI de D-66 en la vigencia AMB-2026 y lee las descripciones del instrumento de un CSV fuera de todo repositorio, con `\copy` desde la carpeta de `-v carpeta`. Si la carpeta está dentro de un repositorio de git, termina con error sin leerlo, y sin la marca `abet.entorno=preview` termina con error sin escribir.
- Antes de escribir comprueba que cada PI es de un SO del curso en `abet.asignatura_so`. Si uno no lo es, termina con error, nombra el curso y el PI y no escribe nada.
- Sin `-v aplicar=1` corre en seco. Una fila nueva se inserta, una fila con otra descripción se actualiza y se informa, y una segunda corrida informa 0 filas nuevas. Una fila con cargas no cambia, y una fila de la base que el guion no declara se informa y no se borra (AD-140).
- `db/plataforma/neon/cursos_listos_prueba.sql` (propuesta) recibe `-v periodo` y `-v asignaturas`, corre en solo lectura y da una fila por curso y sección con LISTO o con el primer faltante, en el orden SIN_SECCION, SIN_PROFESOR, SIN_NOMBRE, SIN_CONTRASENA, SIN_PLAN y SIN_DESCRIPCION, sin correos, nombres ni códigos.
- **Fuente**: US-114, US-115, US-117, FR-004 a FR-008, FR-010, D-66 y AD-133, AD-138 y AD-140 de la spec 013.
- **Prueba** (`specs/013-prueba-ambiental-2026-2/aceptacion/plan_ambiental.feature`): «En seco informa y con aplicar registra sin duplicar», «Una descripción distinta se actualiza y se informa», «Un PI ajeno a los SO del curso detiene todo», «Una fila con cargas no cambia», «El CSV dentro de un repositorio no se lee» y «Cada curso da su R-17 de Ambiental con sus PI»; en `siembra_ordenada.feature`, «La programación crea cada sección con su profesor», «La siembra deja iguales las partes que no le tocan» y «Un paso que falla detiene los siguientes»; y en `cursos_listos.feature`, «Cada curso trae LISTO o su primer faltante», «La salida no trae datos de personas» y «La consulta corre en solo lectura».
- **Cambio del 2026-12-07 (spec 016, US-138, propuesta).** `plan_ambiental_2026_2.sql` admite la marca `abet.entorno=production` solo con `-v principal=1`, y sin ese permiso termina con error antes de leer el CSV. Con esa marca y `-v aplicar=1` exige `-v esperado` con la huella de la corrida en seco, la recalcula dentro de la transacción y la deshace si difiere (D-76). La marca `preview` de develop no cambia. **Prueba** (`specs/016-r18-y-doble-rol/aceptacion/puesta_en_marcha_ambiental.feature`): «Con la marca production y sin el permiso explícito el plan no escribe», «Con la marca production, el permiso y la huella de la corrida en seco el plan escribe los PI confirmados», «Una huella distinta deshace el plan entero» y «La sección con su plan nuevo queda lista para recibir exports».
- **Cambio del 2026-12-14 (spec 013, US-114, FR-014, propuesta).** `plan_ambiental_2026_2.sql` y `instrumento_plan_ambiental_2026_2.sql` aceptan el permiso explícito `-v con_cargas` con los cursos cuyas filas con cargas pueden cambiar. Sin el permiso, una fila con cargas sigue sin cambiar, y un curso del permiso que el guion no declara termina con error sin escribir. Los dos bloquean con `FOR UPDATE` las filas del plan de los cursos declarados antes de mirar sus cargas, y la huella cuenta en `con_cargas` las filas con cargas que cambian. **Prueba** (`specs/013-prueba-ambiental-2026-2/aceptacion/plan_ambiental.feature`): «Una descripción con cargas cambia solo con el permiso explícito de su curso» y «El instrumento de un curso con cargas cambia solo con el permiso explícito de su curso».

### BR-PERIODO-09: La ruta 4 dice el R-17 y los cambios sin declarar donde la cuenta sube (spec 025) (propuesta)
- `GET /api/secciones` suma en cada sección con `puede_subir` verdadero el campo `r17`, con la forma y el valor del campo `r17` de la ruta 17 (`listo`, `motivo` y `provisional`), calculado con `avance.disponibilidades()` y `avance.cargas_provisionales()`, y el campo `cambios_sin_declarar`, verdadero cuando su carga PUBLICADA tiene una cabecera de borrador sin declaración o con una versión mayor que la de su declaración vigente, con la regla de `borrador_pendiente` de la ruta 14. Sin carga PUBLICADA, `r17` trae `listo` falso con el motivo de la ruta 17 y `cambios_sin_declarar` vale falso.
- En las secciones donde la cuenta no sube, los dos campos valen `null`, para no delatar un borrador que BR-MEJORA-05 oculta. La ruta lee en una transacción `REPEATABLE READ, READ ONLY`, como la 17, y calcula `cambios_sin_declarar` en una sola consulta para todas las secciones.
- La respuesta sigue sin cifras, textos del análisis, nombres, correos ni códigos de estudiante, y la prueba de claves cerradas de la ruta suma las dos claves.
- **Cambio del 2026-12-19 (spec 025, BR-R17-19).** El campo `r17` suma `declarada` y `descargado`, con la regla de BR-R17-19, y la prueba de claves cerradas de la ruta suma las dos claves. La transacción sigue en `REPEATABLE READ, READ ONLY`. **Prueba** (`specs/025-mi-siguiente-paso/aceptacion/lo_descargado.feature`): «La ruta 4 dice si una carga con más PI que la plantilla está declarada» y «Descargar la declaración vigente enciende descargado».
- **Fuente**: US-320, FR-273, FR-274, FR-275 y AD-416 de la spec 025.
- **Prueba** (`ruta_4_con_r17.feature`): «Una sección declarada trae su R-17 listo y sin cambios», «Un borrador guardado después de declarar enciende los cambios sin declarar», «Un borrador sin ninguna declaración trae la declaración pendiente», «Una carga publicada sin borrador ni declaración no trae cambios sin declarar», «Una sección sin carga publicada no trae R-17 ni cambios sin declarar», «Una carga con más PI que la plantilla trae SUPERA_PLANTILLA en la ruta 4», «En la sección que dicta la coordinación, la ruta 4 y la ruta 17 dicen lo mismo del R-17», «Las secciones donde la cuenta no sube traen los dos campos nulos», «Sin sesión la ruta 4 con los campos nuevos responde 401» y «La ruta 4 no trae textos del análisis ni datos de personas».

## Verification

Corrida del 2026-10-30 en el Back, rama `feat/001-mvp-carga-r17`, sobre un PostgreSQL 16 desechable que arma la propia suite. La más reciente va primero y cada línea lleva la fecha, el comando, el archivo de prueba y las reglas que cubre.

```text
- 2026-12-19 · ABET_FRONT_RAIZ=<Front> .venv/bin/python -m pytest -q -p no:cacheprovider (6119 passed y 20 skipped en 1894,32 s, sobre e8042ca de feat/025-entrega2) y bash db/pruebas/correr_pruebas.sh («RESULTADO: todo pasó», con Q28) · test_lo_descargado_feature.py, test_r17_listo_en_el_avance_feature.py y test_so_en_el_avance_feature.py → el cambio del 2026-12-19 de BR-PERIODO-09 (spec 025, T723)
- 2026-12-17 · ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider sobre 09f553c (5526 passed y 20 skipped) y check `pruebas` de la CI del PR #180 · test_ruta_4_con_r17_feature.py y test_api_secciones.py → BR-PERIODO-09 (spec 025, T710)
- 2026-12-10 · npx vitest run del Front 0.9.0 (77 archivos, 1094 aprobadas y 1 pendiente) y npx playwright test e2e/precarga.spec.ts (11 aprobadas) · front/tests/spec019/arranque_y_llegada.test.tsx, front/tests/spec019/memoria_de_la_pestana.test.tsx, front/tests/spec008/periodo_elegido.test.tsx → cambio fechado de BR-PERIODO-05, la ruta 4, la 8, la 12 o la 17 sin periodo junto con la 18 y el vigente como alias (spec 019, T171)
- 2026-12-07 · ABET_FRONT_RAIZ=<Front> uv run --frozen --no-build pytest -q -p no:cacheprovider (3394 passed y 15 skipped) y bash db/pruebas/correr_pruebas.sh («RESULTADO: todo pasó») · test_puesta_en_marcha_ambiental_feature.py → cambio fechado de BR-PERIODO-08, el plan en la rama principal con -v principal=1 y la huella (spec 016, T022)
- 2026-11-23 · uv run --frozen --no-build pytest -q -p no:cacheprovider (2095 passed y 18 skipped), npm test del Front (283 aprobadas) y bash db/pruebas/correr_pruebas.sh («RESULTADO: todo pasó») · test_periodo_elegido_feature.py, test_catalogo_industrial_feature.py, front/tests/spec008/periodo_elegido.test.tsx → BR-PERIODO-05, BR-PERIODO-06 y el cambio fechado de BR-PERIODO-02 (spec 008, T060)
- 2026-11-18 · uv run --frozen --no-build pytest -q -p no:cacheprovider · test_alcance_resultados_feature.py, test_resultados_feature.py, test_api_resultados.py → cambios de la spec 004 en BR-PERIODO-01 y BR-PERIODO-04
- 2026-10-30 · uv run --frozen pytest -q tests/aceptacion -rA · test_acceso_feature.py, test_base_neon_feature.py, test_carga_feature.py, test_r17_constancia_feature.py → BR-PERIODO-01 a BR-PERIODO-04
- 2026-10-30 · uv run --frozen pytest -q tests -rA · test_api_cargas.py, test_api_secciones.py → BR-PERIODO-01, BR-PERIODO-04
```

Resultado del 2026-11-18 (spec 004, rama `feat/004-reportes-docente`, PostgreSQL 18 desechable): suite completa, 1440 passed y 15 skipped in 156.81s (0:02:36), con «Un periodo mal formado responde 422», «Sin secciones en el periodo, la respuesta es una lista vacía y no un error» y «Una sección sin carga publicada no trae cifras» aprobados y la ruta 12 sin `periodo` en `tests/test_api_resultados.py`.

Resultado: aceptación, 170 passed, 19 skipped in 116.97s (0:01:56); suite completa, 852 passed, 20 skipped in 241.50s (0:04:01). Las pantallas P1 a P4 tienen sus pruebas en el Front (`npm test`, 8 archivos y 76 pruebas aprobadas), que `audit.md` lista por grupo.

### Resultado por regla

Las columnas de escenarios cuentan los del corte 1 que la regla cita en su **Prueba**. Un escenario omitido o pendiente se nombra en `audit.md`, que lista su razón.

| Regla | Escenarios (aprobados, omitidos, pendientes) | Pruebas unitarias aprobadas | Resultado |
| --- | --- | --- | --- |
| BR-PERIODO-01 | 1, 0, 0 | 8 | Aprobada |
| BR-PERIODO-02 | 4, 0, 0 | 0 | Aprobada |
| BR-PERIODO-03 | 4, 0, 0 | 0 | Aprobada |
| BR-PERIODO-04 | 5, 0, 1 | 2 | Aprobada en local; 1 pendiente (ver audit.md) |
