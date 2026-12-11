# Feature Specification: Clasificación de causas y acciones y síntesis por PI del R-18

**Feature Branch**: `docs/017-clasificacion-y-sintesis` del Back (spec, fusionada en `develop` con el PR #92 del 2026-12-08), nacida de `develop`, con la implementación en `feat/017-clasificacion-y-sintesis` del Back y del Front
**Created**: 2026-12-08
**Status**: Aprobada con el merge del PR #92 del 2026-12-08, con las historias P1 implementadas en `feat/017-clasificacion-y-sintesis`. Jefferson sigue decidiendo D-77 a D-82 y J-115 a J-120, que se le informan en T003
**Input**: Jefferson, el 2026-12-08. «también se quiere que se clasifique según lo que quiere claudia las oportunidades de mejora y las buenas prácticas en la sección donde el docente ya carga su export, le sale los indicadores por lo que el docente tiene que justificar escribiendo. y detallando su clasificación justo como lo conversaron claudia, stef y mechelle. Eso tiene que permitir que el R18 hacia el coodinador (busca su correo si hace falta en gmail como estudiante y outlook como practicante) tiene que aparecer lo que se espera y la capacidad de sintetizar (con ayuda por la clasificación) a las oportunidades y a las buenas prácticas. Debes tener ejemplos de industrial de ambos, compáralos. Ya estás logeado en gmail por cierto»

## Épica

> **EP-17. Clasificación de causas y acciones y síntesis por PI del R-18 (propuesta).** El profesor que declara el análisis de su sección clasifica la causa y la acción de cada indicador de desempeño (performance indicator, PI), sea oportunidad de mejora o buena práctica, con las cuatro categorías que Claudia propone (Contenido, Metodología, Alumnos y Articulación curricular). La coordinación recibe en el R-18 propuesto las categorías de cada acción declarada y una hoja nueva, «Síntesis por PI», que sigue la sección III del R-18 oficial de Industrial. Esa hoja trae por PI el instrumento, el porcentaje que cumple, la meta y el «Plan de acción», los conteos por categoría de causas y de acciones separados en oportunidades de mejora y buenas prácticas, la cobertura de secciones, los textos agrupados con su sección y los cuadros A y B vacíos para que el coordinador escriba su síntesis en el Excel. El R-17 no cambia.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid`, el dominio reservado `ejemplo.test` para el papel de un correo real y códigos de estudiante de 99000001 a 99000099. Los textos de causa y acción de los escenarios son los de la spec 005 (`declaracion.feature`). Las notas de origen del pedido, que traen datos reales de Industrial, viven fuera de git, y a esta spec pasan solo los nombres de las categorías, su alcance, ejemplos genéricos y conteos. Toda escritura en Neon corre desde el Windows de Jefferson.

Prefijos e identificadores. La épica continúa la numeración (EP-17). Las historias siguen desde US-143, porque la spec 016 llega a US-142, y las candidatas son C-87 a C-108. Las decisiones de la carrera siguen desde D-77, las de Jefferson desde J-115 (J-114 es de la rama `feat/011`) y las del crítico son AD-194 a AD-203. Los requisitos siguen desde FR-033 y los criterios desde SC-013. Las reglas nuevas de las specs vivas serán BR-MEJORA-17 a BR-MEJORA-25 en `specs/features/mejora/mejora.spec.md` y BR-R18-08 a BR-R18-15 en `specs/features/r18/r18.spec.md`. No nace ninguna ruta. Las rutas 14 a 16 suman claves aditivas, y su sección del contrato del Front es la 20, porque la rama de la spec 011 reserva la 17. La migración es V1_17 y la consulta de control es Q23.

Siglas y términos. Las de las specs 001 a 016 valen aquí. La clasificación es el conjunto de categorías que el profesor marca en la causa y en la acción de cada PI. «Sin clasificar» es un indicador cuyas dos listas de categorías están vacías, sea porque la declaración es anterior a V1_17 o porque se declara con la exigencia apagada. `EXIGIR_CLASIFICACION` es la variable de entorno del Back que enciende la exigencia de clasificar para declarar. La síntesis es el texto que la coordinación escribe en los cuadros A y B de «Síntesis por PI», y no se guarda en la app (D-80).

Los escenarios viven en `specs/017-clasificacion-y-sintesis/aceptacion/`, en español (`# language: es`), en diez archivos. `base_y_catalogo.feature` contiene US-143 y US-144, `borrador_clasificado.feature` US-145 y US-147, `declarar_clasificado.feature` US-146, `p4_clasifica.feature` US-148 y US-149, `guias_docentes.feature` US-150, `r18_acciones_con_categorias.feature` US-151, `r18_sintesis_bloque.feature` US-152, `r18_sintesis_conteos.feature` US-153 y US-154, `controles_y_privacidad.feature` US-155 y la privacidad de toda la spec, y `humo_clasificacion.feature` US-156. Suman 106 escenarios con 118 casos, 82 en pytest-bdd, 18 delegados a Vitest y 6 a Playwright. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `db/migration/V1_17__clasificacion_de_causas_y_acciones.sql` (nuevo) | La función `abet.categorias_canonicas`, las columnas `categorias_causa` y `categorias_accion` de `abet.mejora_borrador_pi` y `abet.mejora_declaracion_pi`, y sus tres CHECK | V1_15 y las demás columnas de las dos tablas |
| `db/plataforma/neon/crear_rol_app.sql` | Los permisos por columna de `abet_app` sobre las dos columnas nuevas del borrador, el EXECUTE de `abet.categorias_canonicas` y sus cadenas de comprobación | El INSERT de tabla completa y la ausencia de UPDATE en la declaración |
| `abet_carga/categorias.py` (nuevo) | El catálogo ordenado con código, nombre y ayuda | Ninguno |
| `app/rutas/mejora.py` | Las rutas 14 a 16 con las categorías, la exigencia de clasificar, la herencia y `_violacion()` | El alcance, el orden de los demás errores y el solo INSERT de la declaración |
| `app/configuracion.py`, `app/main.py` (docstring) y `tests/test_env_example.py` (tupla `VARIABLES`) | La variable `EXIGIR_CLASIFICACION`, su documentación y su valor vacío en la prueba de `.env.example` | Las demás variables |
| `abet_carga/r18.py` | Dos columnas en «Acciones de mejora» y la hoja «Síntesis por PI», con seis hojas en el libro | Las hojas «Curso», «Indicadores del curso», «Por sección» y «Constancia» |
| `abet_carga/r17.py` y la ruta 7 | Nada | El R-17, sus recuadros A y B y la constante `NO_LOGRADO` |
| `db/pruebas/pruebas.sql` y `controles_neon.sql` | La consulta Q23 | Q01 a Q22 |
| P4 del Front (`AnalisisPorIndicador.tsx`) | Las casillas con ayuda, la condición para declarar, las insignias y el aviso de la declaración sin clasificar | El semáforo, las tarjetas de la spec 015 y el guardado automático |
| Guías de capacitación del Front | El párrafo de Ambiental y el paso nuevo de Química | El resto de las guías |
| `specs/016-r18-y-doble-rol/` (`spec.md`, `r18_descarga.feature` y `r18_hojas.feature`) | Una enmienda fechada que pasa el libro a seis hojas (FR-003, US-129, US-130, D-72) y «Acciones de mejora» a trece columnas (FR-008), con su paso de `tests/aceptacion/pasos/test_r18_feature.py` (T012, T036 y T037). La enmienda no va en el PR de esta spec. Llega con T012, antes del primer código, y mientras tanto `specs/features/r18/r18.spec.md` lleva una nota que lo dice | Sus otras reglas y el conteo de sus escenarios |
| Rutas 1 a 13 y 17 a 22 | Nada | Sus claves y sus errores |

## Clarifications

### Session 2026-12-08

- Q: ¿Cuáles son las categorías? → A: Las cuatro de Claudia, que responde el 2026-12-02 a las 18:31 en el hilo «R18 - Análisis» con «Para simplificar, propongo que las categorías sean» Contenido, Metodología, Alumnos y Articulación curricular, y queda atenta a comentarios. Stefanny propone ese mismo día ocho áreas para las causas y para las acciones. Claudia las reduce a cuatro, y en el hilo no hay más respuestas (D-77).
- Q: ¿Cómo pasan las ocho áreas de Stefanny a las cuatro categorías? → A: Estructura y contenido del curso pasa a Contenido. Metodología de enseñanza pasa a Metodología. Articulación curricular pasa a Articulación curricular. Compromiso y participación estudiantil y Desarrollo de competencias estudiantiles pasan a Alumnos. Los otros tres pasos, Sistema e instrumentos de evaluación a Metodología, Infraestructura y recursos educativos a Metodología y Gestión y coordinación académica a Articulación curricular, no salen del correo y quedan como decisión abierta (D-78). La evaluación en Metodología sí tiene un respaldo parcial, porque Stefanny clasifica cinco acciones de evaluación en Metodología (9 de 12 acciones de las notas de origen), y lo que no tiene respaldo son la infraestructura y la gestión. La ayuda de cada categoría usa el alcance que respaldan el correo de Claudia y las clasificaciones de Stefanny, y deja fuera la infraestructura y la gestión.
- Q: ¿Qué muestran los ejemplos de Industrial al compararlos? → A: Con los conteos de las notas de origen, 13 causas ya clasificadas por Stefanny caen 8 en Alumnos, 2 en Contenido, 2 en Articulación curricular y 1 en Metodología, y 12 acciones caen 9 en Metodología, 2 en Contenido, 1 en Articulación curricular y ninguna en Alumnos. Las causas miran a los alumnos y las acciones a la metodología, y la síntesis por categoría deja ver ese desfase al coordinador. En las oportunidades de mejora la causa casi siempre está escrita, y en las buenas prácticas suele faltar o decir que no hay comentarios. Una sección que llega a la meta también escribe acciones que no son solo mantener. A git pasan solo estos conteos y esa observación.
- Q: ¿Qué es el «Plan de acción» y qué trae el R-18 oficial de Industrial? → A: La sección III del R-18 oficial trae por PI el instrumento, su descripción, el porcentaje que cumple, la meta y un «Plan de acción» automático, y después los cuadros «A. Identifique las causas principales…» y «B. Proponga acciones concretas…» con la instrucción de llenar ambos cuando el indicador sale menor a la meta y solo el segundo cuando se supera. Esos cuadros los escribe el coordinador del curso a partir de los R-17 de sus secciones. La hoja nueva copia ese esquema como propuesta (D-79).
- Q: ¿La clasificación entra al R-17? → A: No. La plantilla oficial del R-17 no tiene dónde ponerla, y el R-17 sale igual celda por celda con o sin categorías.
- Q: ¿Se guarda en la app la síntesis que escribe la coordinación? → A: No en este sprint. La auditoría la mueve a después por las cuatro lentes, y los cuadros A y B salen vacíos en el Excel (D-80).
- Q: ¿Cuándo debe estar lista la clasificación? → A: Los profesores declaran del 7 al 14 de diciembre de 2026, y la sección 410 de 450002 puede declarar en cualquier momento. El coordinador arma el R-18 después del 14. Las historias P1 entran a `develop` y a `main` antes del 14, y las P2 llegan a Production a más tardar el 15 (J-119).
- Q: ¿Por qué la exigencia de clasificar se enciende en dos pasos? → A: El cuerpo de la ruta 15 es cerrado, así que el Back debe publicarse antes que el Front, y un Front anterior que declare con la exigencia encendida recibe un 422 que no puede resolver. El Back sale primero con `EXIGIR_CLASIFICACION` en 0, después sale el Front con las casillas y recién entonces la variable pasa a 1 en Production (AD-195).

### Session 2026-12-08 (enmienda tras implementar las P1)

- Q: ¿Qué cambia en dos escenarios de `p4_clasifica.feature` después de implementar P4? → A: En «Las categorías heredadas llegan marcadas», el último paso ya no nombra «el aviso de herencia de la spec 005», porque P4 no muestra un aviso de herencia (la ruta 14 trae `heredado_de` y ninguna pantalla lo usa), y dice que las casillas vienen marcadas como las trae el borrador heredado. En «Llevar el texto a la carga N conserva las categorías marcadas», «sin consultar la ruta 14» pasa a «sin tomar las categorías de la ruta 14», porque P4 de la carga N sí consulta la ruta 14 y lo marcado sale de los textos que lleva. Los títulos de los dos escenarios no cambian.
- Q: ¿Dónde corren las pruebas con base de T020, T022, T060 y T065? → A: En la Mac, con el clúster desechable propio de `tests/cluster_desechable.py` y `db/pruebas/cluster_desechable.sh` (socket propio, sin TCP y nunca en localhost:5432), como en las specs anteriores, y en la CI con el servicio postgres:18. El Windows no tiene `uv` y su instalación pide el permiso de Jefferson. Las escrituras en Neon (T081 y T082) sí salen del Windows.
- Q: ¿Cómo prueba T021 el caso sin la concesión? → A: Con un `REVOKE EXECUTE` de PUBLIC sobre `abet.categorias_canonicas(text[])`. `ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC` no basta, porque los privilegios por omisión de un esquema solo se suman a los globales y no quitan el EXECUTE que PUBLIC recibe de ellos. La concesión de V1_17 y de `crear_rol_app.sql` no cambia.

### Session 2026-12-08 (enmienda tras la revisión adversarial)

- Q: ¿Qué encontró la revisión adversarial sobre el EXECUTE de `abet_app`, y qué cambia? → A: FR-036, el plan y BR-MEJORA-24 afirmaban que `crear_roles_lectura.sql` deja la función sin EXECUTE para PUBLIC y que el Back 0.4.x se rompería sin la concesión. Es falso. Esa orden (`ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC`) no quita el EXECUTE que PUBLIC recibe por defecto sobre una función nueva, porque los privilegios por omisión de un esquema solo se suman a los globales. El hecho se comprobó el 2026-12-08 en las dos ramas de Neon con consultas de solo lectura. `pg_default_acl` solo tiene entradas de `cloud_admin` para el esquema `public` y ninguna del esquema `abet`, el esquema `abet` todavía no tiene ninguna función y la última migración aplicada es V1_16. Por eso PUBLIC conserva el EXECUTE sobre `abet.categorias_canonicas` cuando V1_17 la crea, y `abet_app` la ejecuta sin la concesión. La concesión explícita de `crear_rol_app.sql` y la del bloque DO de V1_17 se conservan como defensa por si alguien revoca ese EXECUTE a PUBLIC, y dejan de ser lo que evita que el Back 0.4.x se rompa. FR-036, el paso 1 del orden de despliegue y el riesgo «Permisos de `abet_app`» del plan, BR-MEJORA-24, el texto de T021 y los comentarios de V1_17 y `crear_rol_app.sql` se corrigen con esta fecha. FR-040 no cambia, porque el código ahora lo cumple, y `db/README.md` ya decía lo correcto.
- Q: ¿Qué paso Gherkin cambia con esa enmienda? → A: En `base_y_catalogo.feature`, el escenario «abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto» no armaba el caso, porque su paso Dado solo aplicaba `ALTER DEFAULT PRIVILEGES`, que no quita el EXECUTE de PUBLIC, y los Entonces positivos pasaban por PUBLIC. Antes decía «Dado que la base desechable ejecuta ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC y después migra hasta V1_17» y ahora dice «Dado que la base desechable ejecuta ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC y después migra hasta V1_17 y revoca a PUBLIC el EXECUTE de abet.categorias_canonicas(text[])». El título del escenario no cambia, y el paso comprueba además que `has_function_privilege('public', ...)` es falso, para que el escenario no corra en falso.

## User Scenarios & Testing *(mandatory)*

### US-143: La migración V1_17 guarda las categorías con CHECK canónico y amplía los permisos de abet_app (Priority: P1)

Como administrador de la base, quiero que cada borrador y cada declaración guarden las categorías de su causa y de su acción con restricciones propias, y que `abet_app` pueda escribir las del borrador y no corregir una declaración, para que ningún valor ajeno entre por la API ni por un script.

**Why this priority**: Todas las demás historias guardan o leen estas listas. Sin la migración aplicada antes de publicar el Back, las rutas 14 a 16 fallan en Production, y sin la ampliación de `crear_rol_app.sql` el archivo aborta o `abet_app` no puede escribir las columnas nuevas.

**Independent Test**: sobre una base en V1_16 con un borrador y una declaración, aplicar V1_17 deja las dos listas vacías en cada fila sin cambiar su texto. Un INSERT con `categorias_causa` igual a `{INFRAESTRUCTURA}` viola `ck_mejora_borrador_pi_categorias`, uno con `{ALUMNOS,ALUMNOS}` también, y una fila de declaración con una sola lista llena viola `ck_mejora_declaracion_pi_clasificacion`. `abet_app` tiene INSERT y UPDATE de las dos columnas del borrador y ningún UPDATE de columna en la declaración.

**Base**: `abet.mejora_borrador_pi` y `abet.mejora_declaracion_pi` (V1_15), con la función nueva `abet.categorias_canonicas` y los CHECK `ck_mejora_borrador_pi_categorias`, `ck_mejora_declaracion_pi_categorias` y `ck_mejora_declaracion_pi_clasificacion`. `db/migration/V1_17__clasificacion_de_causas_y_acciones.sql`, `db/plataforma/neon/crear_rol_app.sql`, `tests/test_mejora_base.py`, AD-196, J-115, J-116 y J-117, BR-MEJORA-18 y BR-MEJORA-24.

**Pantalla**: ninguna. Una migración y un archivo de roles.

**Acceptance Scenarios** (`base_y_catalogo.feature`): V1_17 agrega las dos listas con valor vacío y no cambia las filas anteriores; la base rechaza una lista que no es canónica en las dos tablas (siete casos); la lista vacía y la de las cuatro categorías en su orden son canónicas; una declaración trae las dos listas llenas juntas o vacías juntas; el borrador admite una sola lista llena y texto sin categoría; `abet_app` escribe las listas del borrador y no corrige una declaración; `crear_rol_app.sql` se detiene si sobra o falta un permiso; en una base anterior a V1_17 el archivo de roles no da permisos sobre las listas; abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto.

---

### US-144: El catálogo de cuatro categorías con su ayuda sale del Back en la ruta 14 (Priority: P1)

Como profesor, quiero leer junto a cada casilla qué incluye la categoría, con las palabras de Stefanny, para elegir sin dudar entre Contenido, Metodología, Alumnos y Articulación curricular.

**Why this priority**: Una sola constante del Back alimenta la validación, el R-18 y la pantalla, y la ayuda es el único aviso que el profesor lee contra los nombres propios. Sin el catálogo servido por la ruta 14, el Front debe repetir la lista y dos listas pueden divergir.

**Independent Test**: `docente410@example.invalid` pide la ruta 14 de la 410 de 450002 y recibe `categorias` con cuatro elementos, `CONTENIDO`, `METODOLOGIA`, `ALUMNOS` y `ARTICULACION_CURRICULAR` en ese orden, cada uno con `codigo`, `nombre` y una ayuda no vacía que dice «Describa el grupo, sin nombres, códigos ni correos de estudiantes.». Una prueba compara los códigos de `abet_carga/categorias.py` con los que acepta `abet.categorias_canonicas`, y son idénticos.

**Base**: ninguna tabla nueva. `abet_carga/categorias.py`, la ruta 14 de `app/rutas/mejora.py`, `tests/test_api_mejora.py` (prueba de forma exacta de la ruta 14), AD-194, D-77, D-78, BR-MEJORA-17.

**Pantalla**: ninguna en esta historia. La ayuda se pinta en US-148.

**Acceptance Scenarios** (`base_y_catalogo.feature`): la ruta 14 entrega el catálogo con su ayuda en un orden fijo; el catálogo es el mismo para el profesor, la coordinación y una carga sin texto; el catálogo del Back y el CHECK de la base dicen lo mismo; la ayuda usa solo el alcance con respaldo y avisa que no se escriban personas.

---

### US-145: El borrador guarda y devuelve las categorías de causa y acción en las rutas 14 y 15 (Priority: P1)

Como profesor de una sección con carga publicada, quiero marcar una o más categorías en la causa y en la acción de cada PI, sea oportunidad de mejora o buena práctica, y que el borrador las guarde con mi texto, para que la coordinación sintetice sin leer cada texto.

**Why this priority**: Es la historia central del pedido («que se clasifique… en la sección donde el docente ya carga su export»). Sin ella no hay nada que declarar ni que sintetizar.

**Independent Test**: el profesor asignado a la 410 de 450002 envía a la ruta 15 la versión 0 con 5.1, su causa, su acción, `categorias_causa` igual a `["ALUMNOS"]` y `categorias_accion` igual a `["METODOLOGIA", "CONTENIDO"]`, y recibe 200 con la versión 1. La ruta 14 devuelve `["ALUMNOS"]` y `["CONTENIDO", "METODOLOGIA"]`, en el orden del catálogo. Con `categorias_causa` igual a `["INFRAESTRUCTURA"]` recibe 422 con «La categoría no pertenece al catálogo.» y el borrador no cambia. Con `["ALUMNOS", "ALUMNOS"]` recibe 422 con «Cada categoría va una sola vez en cada lista.».

**Base**: `abet.mejora_borrador_pi` con `categorias_causa` y `categorias_accion` y `ck_mejora_borrador_pi_categorias`. `_CLAVES_DEL_INDICADOR`, `_pedido_de_borrador`, `_REGISTROS_DEL_BORRADOR`, las dos ramas de `_borrador()`, `_GUARDAR_REGISTRO`, `_VACIAR_LOS_DEMAS`, `_CUERPO_DEL_BORRADOR` y `_violacion()` de `app/rutas/mejora.py`. BR-MEJORA-07, BR-MEJORA-10, BR-MEJORA-19, BR-MEJORA-05, J-117.

**Pantalla**: ninguna en esta historia. P4 la usa en US-148.

**Acceptance Scenarios** (`borrador_clasificado.feature`): el profesor guarda categorías y la ruta 14 las devuelve en el orden del catálogo; una clave ausente deja la lista vacía; el borrador admite un PI con texto y sin categoría; un PI ausente del cuerpo queda con sus categorías vacías; una lista inválida se rechaza con 422, sin repetir el valor y sin cambiar nada (siete casos); la forma de las categorías se revisa antes del 409 de una carga no publicada; un CHECK que la API deja pasar sale como 422 y no como 500; dos pestañas con la misma versión no se pisan las categorías; la coordinación que no dicta la sección no recibe las categorías del borrador; el borrador de una carga que ya no está PUBLICADA devuelve las categorías sueltas.

---

### US-146: Declarar exige la clasificación cuando la bandera está encendida, y el R-17 sale igual (Priority: P1)

Como coordinación que sintetiza, quiero que ninguna declaración nueva llegue sin categorías una vez encendida la exigencia, y como profesor quiero que mi R-17 no cambie, para que los conteos del R-18 cubran todos los PI declarados sin tocar la plantilla oficial.

**Why this priority**: La exigencia hace útil la síntesis, porque sin ella el R-18 se llena de «Sin clasificar». Es la historia que el crítico cambia (AD-195), de una exigencia inmediata a una bandera en dos pasos, y la que fija que reclasificar es declarar otra vez.

**Independent Test**: con `EXIGIR_CLASIFICACION` igual a 1 y un borrador de la 410 con causa y acción en 5.1, 5.2 y 5.3 y categorías solo en 5.1 y 5.2, la ruta 16 responde 422 con «Clasifique la causa y la acción de cada indicador con al menos una categoría.» y no inserta ninguna fila. Con las tres clasificadas responde 201 con las categorías en cada indicador. Con la variable en 0 y sin categorías responde 201 con las listas vacías, y el R-17 de una declaración clasificada y el de una sin clasificar son iguales parte por parte menos `docProps/core.xml`.

**Base**: `abet.mejora_declaracion_pi` con las dos listas y `ck_mejora_declaracion_pi_clasificacion`, y `abet.mejora_declaracion`, de solo INSERT. `_declarar()` y `_DECLARAR_PI` de `app/rutas/mejora.py`, `app/configuracion.py` (`EXIGIR_CLASIFICACION`), `abet_carga/r17.py` sin cambio, `tests/test_api_mejora.py`, `test_api_cargas.py`, `test_rutas_protegidas.py` y los pasos de `test_declaracion_feature`, `test_r17_desde_la_base_feature`, `test_coordinacion_que_dicta_feature` y `test_privacidad_del_nombre_feature`. AD-195, AD-199, BR-MEJORA-09, BR-MEJORA-20, BR-MEJORA-23, J-119.

**Pantalla**: ninguna en esta historia. P4 la usa en US-148.

**Acceptance Scenarios** (`declarar_clasificado.feature`): con la exigencia encendida, declarar con un PI sin clasificar responde 422; una sola lista vacía en un PI también; el 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida; la declaración guarda las categorías de cada PI, también en una buena práctica; con la exigencia apagada se admite declarar sin categorías y se rechaza un PI con una sola lista llena; un CHECK que la API deja pasar sale como 422 y no como 500; reclasificar es declarar otra vez y la declaración anterior sigue guardada; una declaración anterior a V1_17 se lee con las listas vacías; un valor ajeno de `EXIGIR_CLASIFICACION` impide el arranque; el R-17 sale igual celda por celda con o sin categorías; `NO_LOGRADO` del R-17 no cambia; un Front anterior declara con la exigencia apagada y recibe el 422 con la encendida; el 422 y el registro no repiten el texto ni las categorías; una EXIGIR_CLASIFICACION vacía o en blanco equivale a 0.

---

### US-147: La carga que reemplaza hereda las categorías junto con su texto (Priority: P1)

Como profesor que sube un export corregido, quiero que la clasificación acompañe al texto heredado, para no volver a marcarla en cada PI.

**Why this priority**: BR-MEJORA-13 ya hereda el texto por PI. Sin heredar las categorías, el profesor que corrige su export pierde la clasificación y, con la exigencia encendida, no puede declarar sin volver a marcarla.

**Independent Test**: la carga A de la 410 tiene una declaración vigente con `categorias_causa` igual a `["ALUMNOS"]` en 5.1, y la carga B la reemplaza sin borrador. La ruta 14 de B trae para 5.1 la causa, la acción y las dos listas de A, con `version` 0 y `heredado_de` igual a A. Una categoría sin su texto no se hereda, y el cambio de tipo entre las cargas no impide heredarla.

**Base**: `abet.mejora_declaracion_pi` y `abet.mejora_borrador_pi`, sin tablas nuevas. `_herencia`, `_TEXTOS_DECLARADOS_POR_PI` y `_TEXTOS_DEL_BORRADOR_POR_PI` de `app/rutas/mejora.py`. BR-MEJORA-13, BR-MEJORA-21, J-117 y J-120.

**Pantalla**: ninguna en esta historia. P4 muestra las casillas marcadas en US-148.

**Acceptance Scenarios** (`borrador_clasificado.feature`): la carga que reemplaza hereda el texto y las categorías con el tipo de su semáforo; la herencia desde una declaración sin clasificar trae las listas vacías; una categoría sin su texto no se hereda; si el tipo del PI cambia las categorías se heredan igual que el texto; sin declaración se heredan las categorías del borrador de la carga anterior; la coordinación que reemplaza no ve el texto ni las categorías heredadas.

---

### US-148: P4 muestra las casillas de categoría con su ayuda y exige clasificar para declarar (Priority: P1)

Como profesor, quiero marcar las categorías de la causa y de la acción de cada PI junto a su texto, con la ayuda de cada una, y que el botón de declarar me diga qué falta clasificar, para declarar bien desde el primer intento.

**Why this priority**: Es la mitad visible del pedido, porque el profesor clasifica «en la sección donde el docente ya carga su export». Sin la pantalla, la exigencia de la ruta 16 no se puede cumplir, y los humos que declaran se rompen en cuanto se enciende.

**Independent Test**: Vitest abre P4 de la 410 con la ruta 14 simulada y encuentra, por cada campo de 5.1, un grupo con su leyenda y cuatro casillas en el orden del catálogo, cada una con su ayuda enlazada. Al marcar «Alumnos» en la causa y «Metodología» y «Contenido» en la acción, el cuerpo de la ruta 15 trae las dos listas. Con una acción de 5.3 sin categoría, «Guardar declaración» queda deshabilitado con un texto que dice qué falta, y al marcarla se habilita.

**Base**: ninguna tabla. `src/componentes/AnalisisPorIndicador.tsx`, `src/servicios/api.ts`, `src/servicios/mejora.ts`, `src/servicios/tipos.ts`, `src/App.tsx`, `src/pantallas/ResultadoCarga.tsx`, `tests/servicios/api_mejora.test.ts`, `e2e/comun.ts` (`clasificarTodo()` y `declararSiHaceFalta`), `e2e/api_simulada.ts`, los humos que declaran (`humo.spec.ts`, `humo_ambiental.spec.ts`, `humo_zip.spec.ts`, `humo_csv.spec.ts` y `humo_quimica.spec.ts`) y `tests/spec005/declaracion.test.tsx`. `design-system/abet-ulima/MASTER.md`, AD-198, BR-MEJORA-22.

**Pantalla**: P4 «Análisis por indicador», a 1100 y 375 px.

**Acceptance Scenarios** (`p4_clasifica.feature`): P4 muestra por campo un grupo de casillas con la ayuda de cada categoría; marcar casillas guarda las categorías con el texto en el mismo PUT; declarar queda deshabilitado hasta que cada PI tenga una categoría en la causa y en la acción; el 422 de la ruta 16 muestra su detail; las categorías heredadas llegan marcadas; el 409 de otra pestaña conserva las categorías al elegir el texto guardado o el de la pantalla; «Llevar el texto a la carga N» conserva las categorías; quien no edita la sección no ve casillas; a 375 px los grupos no desplazan la página; con un Back anterior sin categorías P4 queda como hoy; los humos que declaran marcan una categoría en cada campo y pasan con la exigencia encendida; con un Back anterior el PUT no trae claves de categorías.

---

### US-149: La declaración vigente muestra sus categorías y avisa si está sin clasificar (Priority: P1)

Como profesor o coordinación, quiero ver la categoría de cada causa y de cada acción junto al texto declarado, y saber si mi declaración no está clasificada, para reconocer de un vistazo qué se repite entre secciones y para corregirla a tiempo.

**Why this priority**: Los profesores con una declaración anterior a V1_17, dentro de la ventana del 7 al 14 de diciembre, no saben que deben declarar otra vez, y sus PI saldrían «Sin clasificar» en el R-18.

**Independent Test**: Vitest abre P4 de la 410 con una declaración con `categorias_causa` igual a `["ALUMNOS"]` en 5.1 y ve la insignia «Alumnos» con su nombre escrito. Con una declaración de listas vacías ve «Su declaración no tiene clasificación. Clasifique y declare de nuevo.» y «Sin clasificar» en cada PI, y la coordinación ve «Sin clasificar» sin ese aviso y sin ninguna casilla.

**Base**: ninguna tabla. `AnalisisPorIndicador.tsx` (`BloqueDeLectura` y el componente de insignia), `src/servicios/tipos.ts`, `MASTER.md`, BR-MEJORA-22, BR-MEJORA-23.

**Pantalla**: P4 «Análisis por indicador», en lectura y en edición.

**Acceptance Scenarios** (`p4_clasifica.feature`): la declaración vigente muestra las categorías con su nombre escrito; la coordinación ve las insignias y ninguna casilla es editable; P4 avisa que la declaración vigente no está clasificada; la coordinación ve «Sin clasificar» sin el aviso dirigido al profesor.

---

### US-150: Las guías de Ambiental y Química explican la clasificación y la reclasificación (Priority: P1)

Como profesor que se capacita, quiero que la guía diga cómo clasificar una causa y una acción, con la ayuda de cada categoría, para declarar bien desde el primer export.

**Why this priority**: La guía actual dice que se escribe un texto en los dos campos, y queda falsa frente al 422 nuevo. Un profesor que sigue la guía y recibe el 422 sin saber por qué deja de declarar.

**Independent Test**: la prueba de documentación del Front lee `guia_ambiental.md` y `guia_quimica.md` y encuentra en cada una los nombres Contenido, Metodología, Alumnos y Articulación curricular, la regla de que declarar exige al menos una categoría en la causa y en la acción de cada indicador, y la explicación de que una declaración anterior queda «Sin clasificar». El cotejo de `tests/spec013` y `tests/spec008` confirma que cada texto citado existe en `src/` o en el contrato.

**Base**: ninguna tabla. `docs/capacitacion/guia_ambiental.md` (párrafo ampliado de «Análisis por indicador») y `guia_quimica.md` (paso nuevo y fila del 422 en su tabla de errores), `tests/spec013` y `tests/spec008` del Front.

**Pantalla**: la guía describe P4.

**Acceptance Scenarios** (`guias_docentes.feature`): las dos guías nombran las cuatro categorías y la regla de declarar; explican la reclasificación y piden no escribir personas; la de Química trae el paso nuevo y el 422 en su tabla de errores; cada texto de pantalla que citan existe en el Front o en el contrato.

---

### US-151: «Acciones de mejora» suma las categorías de la causa y de la acción (Priority: P2)

> **Cambio del 2026-12-10, spec 022 (US-151, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-275 (hoja «Resumen por categorías») de la spec 022.

Como coordinación, quiero que cada fila declarada del R-18 traiga las categorías de su causa y de su acción, para filtrar y agrupar en Excel.

**Why this priority**: Es lo mínimo para que la clasificación aparezca en el R-18, y su entrega es del 15 de diciembre, cuando el coordinador arma el reporte.

**Base**: `abet.mejora_declaracion_pi` (columnas nuevas). `abet_carga/r18.py` (`ENCABEZADOS_DE_ACCIONES`, `_ANALISIS`, `_hoja_acciones`, `_fila`, `_anchos`), `tests/cargas_de_prueba.py` (`declarar()` con categorías opcionales). BR-R18-04, BR-R18-08, AD-200.

**Pantalla**: ninguna. La hoja «Acciones de mejora».

**Acceptance Scenarios** (`r18_acciones_con_categorias.feature`): la fila trae las categorías con sus nombres, unidas por «; » y en el orden del catálogo; una declaración anterior dice «Sin clasificar»; una sección pendiente deja vacías las dos columnas; las columnas nuevas van al final y las anteriores no se mueven; la hoja sigue sin nombrar a quien declara.

---

### US-152: «Síntesis por PI» trae el bloque oficial de cada PI con su «Plan de acción» y los cuadros A y B (Priority: P2)

> **Cambio del 2026-12-10, spec 022 (US-152, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-270 a US-272, US-274 y US-275 (bloque de cada PI en «III_y_IV» y conteos en «Resumen por categorías») de la spec 022.

Como coordinación, quiero una hoja por curso con el esquema de la sección III del R-18 oficial de Industrial, para escribir la síntesis sin armar la tabla a mano.

**Why this priority**: «Tiene que aparecer lo que se espera» es literal en el pedido, y el modelo oficial es un bloque por PI con el instrumento, la meta, el «Plan de acción» y los cuadros A y B.

**Base**: `abet.v_r17_por_pi` por `cifras_del_curso()` de `abet_carga/resultados.py` (AD-177), `abet.plan_medicion.descripcion_instrumento`, `abet.instrumento.nombre` y `abet.pi.descripcion`. `abet_carga/r18.py` (`HOJAS`, `_hoja_sintesis`, `R18_LOGRADO`, `R18_NO_LOGRADO`). BR-R18-02, BR-R18-09, BR-R18-10, BR-R18-11, D-72, D-79 y AD-201.

**Pantalla**: ninguna. La hoja «Síntesis por PI».

**Acceptance Scenarios** (`r18_sintesis_bloque.feature`): la hoja nueva sigue a «Acciones de mejora» y precede a «Constancia»; cada PI del plan tiene su bloque en el orden de SO y PI; el porcentaje y la meta son los de la ruta 20; un PI debajo de la meta trae el texto de mejora y uno en la meta trae la felicitación; el R-18 usa sus propias constantes y el R-17 conserva las suyas; un instrumento sin registrar lo dice; el bloque indica qué cuadros llenar; un PI sin cifra de curso pide llenar los dos cuadros; un conjunto de reglas provisional marca la hoja; cada PI trae sus dos cuadros vacíos con la instrucción oficial; ninguna celda de los cuadros lleva fórmula; un PI sin cifra de curso dice su causa, que puede ser metas distintas, ninguna carga que lo mida, o ningún calificado o niveles esperados distintos.

---

### US-153: «Síntesis por PI» cuenta por categoría con su cobertura y los totales del curso (Priority: P2)

> **Cambio del 2026-12-10, spec 022 (US-153, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-275 (conteos por categoría en «Resumen por categorías») de la spec 022.

Como coordinación, quiero ver por PI cuántas causas y cuántas acciones caen en cada categoría, separadas en oportunidades de mejora y buenas prácticas, con cuántas secciones declararon, para sintetizar sin releer toda la declaración y sin confundir un conteo bajo con un resultado.

**Why this priority**: Es el núcleo de «la capacidad de sintetizar (con ayuda por la clasificación)», y los totales del curso son la única forma de ver el desfase de causas en Alumnos y de acciones en Metodología sin sumar bloques a mano.

**Base**: `abet.mejora_declaracion_pi` leída con `unnest` de las dos listas sobre la declaración vigente de cada carga (`_VIGENTE`) (cambio del 2026-12-09: el conteo se hace en `_bloques()` de `abet_carga/r18.py` sobre las filas de la declaración vigente que ya lee `_ANALISIS`, con sus dos listas, sin una consulta aparte con `unnest`, y da el mismo resultado). `abet_carga/r18.py` (`_hoja_sintesis`). BR-R18-12, BR-R18-13, BR-R18-15, J-118, D-40.

**Pantalla**: ninguna. La hoja «Síntesis por PI».

**Acceptance Scenarios** (`r18_sintesis_conteos.feature`): el conteo separa oportunidades y buenas prácticas, causas y acciones; un texto con varias categorías cuenta una vez en cada una y «Textos» lo cuenta una vez; una declaración sin clasificar cuenta en «Sin clasificar»; las columnas siguen el orden del catálogo; cada bloque dice cuántas secciones tienen carga y cuántas declararon; un PI sin calificados no cuenta como pendiente; los totales del curso suman los cuadros de los bloques; la descarga deja una línea de registro sin textos ni categorías; las secciones con carga se reparten en declaradas, pendientes y sin calificados.

---

### US-154: «Síntesis por PI» lista los textos de cada PI con su sección y sus categorías (Priority: P2)

> **Cambio del 2026-12-10, spec 022 (US-154, J-171).** La spec 022 retira el R-18 propuesto, así que esta historia queda sin escenario. La reemplaza US-275 (textos de cada PI en «Resumen por categorías») de la spec 022.

Como coordinación, quiero leer los textos de cada PI con su sección y sus categorías, una fila por texto, para escribir mi síntesis con las palabras de los profesores a la vista.

**Why this priority**: Los conteos dicen cuánto, y los textos dicen qué. Sin ellos la coordinación vuelve a abrir cada R-17.

**Base**: `abet.mejora_declaracion_pi`. `abet_carga/r18.py`, `abet_carga/celdas.py`. BR-R18-14, BR-R18-15, BR-R18-05, J-118.

**Pantalla**: ninguna. La hoja «Síntesis por PI».

**Acceptance Scenarios** (`r18_sintesis_conteos.feature`): los textos aparecen una fila por texto con su sección y sus categorías; un texto con dos categorías aparece una sola vez; un texto sin clasificar dice «Sin clasificar» y uno con signo de fórmula sale como texto; los textos van ordenados por tipo, campo y sección; la hoja no lleva nombres, correos ni códigos de estudiante.

---

### US-155: Q23 vigila la forma canónica y la clasificación en las dos tablas y en Neon (Priority: P2)

Como administrador, quiero una consulta de control que corra con las demás y avise de cualquier categoría fuera del catálogo o de una clasificación a medias, para detectar un cambio hecho sin pasar por la API.

**Why this priority**: Los CHECK impiden el valor ajeno, pero una consulta que no corre contra Neon no vigila Production, y BR-MEJORA-11 obliga a repetir cada control en `controles_neon.sql`.

**Base**: `abet.mejora_borrador_pi` y `abet.mejora_declaracion_pi`. `db/pruebas/pruebas.sql` (Q23, `control_cero` y la lista del bloque DO), `db/plataforma/neon/controles_neon.sql`, `db/pruebas/correr_pruebas.sh` y `tests/test_mejora_base.py`. BR-MEJORA-11, BR-MEJORA-25.

**Pantalla**: ninguna. Un control de la base.

**Acceptance Scenarios** (`controles_y_privacidad.feature`): Q23 da cero filas con la base sembrada; detecta una categoría fuera del catálogo sin mostrar el texto; detecta una declaración con una sola lista llena; detecta listas repetidas o fuera de orden; Neon corre los mismos controles solo si V1_17 está aplicada.

---

### US-156: El humo local declara con clasificación y lee «Síntesis por PI» (Priority: P2)

Como Jefferson, quiero un humo de punta a punta que marque categorías, declare y descargue el R-18 con su síntesis, con la exigencia apagada y encendida, para comprobar el flujo con la pantalla real y el desfase de despliegue.

**Why this priority**: Es la única prueba que une las casillas, la ruta 16 y la hoja nueva, y la que ve el desfase de AD-195. La corrida depende de las historias P1 y de la hoja.

**Base**: ninguna tabla. `e2e/humo.spec.ts` ampliado, `e2e/humo_r18.spec.ts` (ingreso), `celdasDelLibro` y `scripts/api_local.sh` con la base desechable, AD-203.

**Pantalla**: P4 y P8.

**Acceptance Scenarios** (`humo_clasificacion.feature`): del borrador clasificado al R-18 con síntesis, con la exigencia apagada; igual con la exigencia encendida; con la exigencia encendida un PI sin clasificar no se declara desde la pantalla; el humo no corre contra Preview ni Production.

---

### Edge Cases

- Una declaración hecha antes de V1_17. Se lee con las dos listas vacías, el R-18 la cuenta como «Sin clasificar» y P4 avisa al profesor. Se corrige declarando otra vez, porque la declaración es de solo INSERT (BR-MEJORA-09).
- Una buena práctica con causa que el profesor no sabe explicar. BR-MEJORA-09 sigue igual, y toda PI con calificados exige causa y acción con al menos una categoría cada una. Una opción «Sin causa que declarar» o una causa opcional la decide Claudia (D-82).
- Un PI con una sola lista llena en un borrador. El borrador lo admite, y la ruta 16 lo rechaza con 422 también con la exigencia apagada, porque la base exige las dos listas llenas juntas o vacías juntas.
- Un texto con tres categorías. Cuenta una vez en cada una en el cuadro de conteos y una vez en «Textos», y la hoja lo dice en una nota (J-118).
- Un código de categoría que se retira del catálogo. La declaración vieja se conserva, porque es de solo INSERT, y el borrador y la API solo admiten los vigentes. Retirarlo exige una migración nueva que amplíe el CHECK de la declaración (J-116).
- Un PI con metas distintas entre secciones. La hoja dice «Metas distintas entre secciones», pide llenar los dos cuadros y no afirma si se logró (D-73).
- Un PI sin calificados en una sección. No lleva registro y no cuenta como pendiente (D-40).
- Un instrumento sin descripción en `abet.plan_medicion`. El bloque dice «Sin instrumento registrado».
- Un curso con seis PI y varias secciones. La hoja puede pasar de 200 filas y no pagina.
- Un nombre propio escrito en una causa o una acción. No se detecta (J-36). La ayuda, la guía y el 422 lo avisan.
- Un Front anterior con la exigencia encendida. Recibe el 422 de la clasificación sin poder resolverlo, y el orden de despliegue lo evita (AD-195).
- La cuenta COORDINADOR que dicta una sección. Clasifica y declara en ella como un profesor, con la regla de la spec 016.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-033** `abet_carga/categorias.py` define el catálogo como una tupla ordenada de código, nombre y ayuda, con `CONTENIDO` «Contenido», `METODOLOGIA` «Metodología», `ALUMNOS` «Alumnos» y `ARTICULACION_CURRICULAR` «Articulación curricular». Es la única fuente de la validación de las rutas 15 y 16, del orden de las listas, de los nombres del R-18 y de la clave `categorias` de la ruta 14. Cada ayuda lleva «Describa el grupo, sin nombres, códigos ni correos de estudiantes.», la de Metodología nombra la evaluación, cuyo respaldo es la clasificación de Stefanny y no el correo de Claudia, y no nombra la infraestructura, y la de Articulación curricular no nombra la gestión ni la coordinación (AD-194, D-78).
- **FR-034** V1_17 agrega a `abet.mejora_borrador_pi` y a `abet.mejora_declaracion_pi` las columnas `categorias_causa` y `categorias_accion` de tipo `text[] NOT NULL DEFAULT '{}'`. No agrega una columna `clasificada`, porque «Sin clasificar» se deriva de las listas vacías (AD-196). Las filas anteriores quedan con las dos listas vacías y sin otro cambio.
- **FR-035** V1_17 crea la función `abet.categorias_canonicas(text[])`, IMMUTABLE, que devuelve verdadero si la lista no trae nulos, trae solo códigos del catálogo, no repite ninguno, va en el orden del catálogo y tiene a lo sumo cuatro elementos, y la lista vacía es canónica. `ck_mejora_borrador_pi_categorias` y `ck_mejora_declaracion_pi_categorias` la aplican a las dos listas de su tabla, y `ck_mejora_declaracion_pi_clasificacion` exige que las dos listas de una declaración estén vacías juntas o llenas juntas. El borrador admite una sola lista llena (J-115 y J-117).
- **FR-036** V1_17 no otorga permisos de tabla ni de columna, porque el rol `abet_app` no existe en las bases locales de las pruebas y un GRANT incondicional dentro de la migración fallaría allí, como en V1_15. Solo `db/plataforma/neon/crear_rol_app.sql` da a `abet_app` el INSERT y el UPDATE de `categorias_causa` y `categorias_accion` de `abet.mejora_borrador_pi`, por nombre de columna, y mantiene el INSERT de tabla completa de `abet.mejora_declaracion_pi` sin UPDATE. En la misma orden, y condicionado a que exista la función (`to_regprocedure('abet.categorias_canonicas(text[])') IS NOT NULL`), da `GRANT EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) TO :"rol_app"`. Esa concesión es una defensa y no lo que evita que el Back 0.4.x se rompa (enmienda del 2026-12-08 tras la revisión adversarial). `db/plataforma/neon/crear_roles_lectura.sql` ejecuta `ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC`, pero esa orden no quita el EXECUTE que PUBLIC recibe por defecto sobre una función nueva, porque los privilegios por omisión de un esquema solo se suman a los globales. V1_17 crea la primera función del esquema `abet`, así que PUBLIC conserva el EXECUTE y `abet_app` ejecuta la función aunque no tenga la concesión. PostgreSQL revisa EXECUTE contra el rol que ejecuta cada INSERT y UPDATE al evaluar los tres CHECK, también si la sentencia no toca las columnas nuevas. Si un administrador revoca ese EXECUTE a PUBLIC y `abet_app` no tiene la concesión, `abet_app` recibe «permission denied for function categorias_canonicas» (SQLSTATE 42501), que `_violacion()` no atrapa y sale como 500, y el Back 0.4.x ya publicado deja de insertar en el borrador y en la declaración. Como complemento, V1_17 cierra con un bloque DO que da ese mismo EXECUTE a `abet_app` solo si el rol existe en `pg_roles`, para que no haya una ventana entre la migración y el archivo de roles si ese EXECUTE se revocó a PUBLIC y para no romper las bases locales donde el rol no existe. La comprobación final del bloque DO de `crear_rol_app.sql` exige `has_function_privilege(v_rol, 'abet.categorias_canonicas(text[])', 'EXECUTE')` cuando V1_17 está aplicada y se detiene sin dejar cambios si falta, además de detenerse si sobra o falta un permiso de columna. En una base anterior a V1_17 el archivo no da ningún permiso nuevo y sus listas quedan como antes (BR-MEJORA-12).
- **FR-037** La ruta 14 suma la clave `categorias`, con los cuatro elementos del catálogo, `codigo`, `nombre` y `ayuda`, en su orden fijo, y suma `categorias_causa` y `categorias_accion`, arreglos de códigos en el orden del catálogo y nunca nulos, a cada elemento de `borrador.indicadores` y de `declaracion.indicadores`. La clave `categorias` va también cuando `declaracion` y `borrador` son nulos y para la coordinación, que sigue sin recibir el texto ni las categorías del borrador (BR-MEJORA-05).
- **FR-038** La ruta 15 admite en cada elemento de `indicadores` las claves opcionales `categorias_causa` y `categorias_accion`, y una clave ausente deja la lista vacía. Rechaza con 422 «La petición no tiene la forma esperada.» una clave presente que no sea un arreglo de textos, con 422 «La categoría no pertenece al catálogo.» un código fuera del catálogo y con 422 «Cada categoría va una sola vez en cada lista.» una lista con un código repetido, lo que incluye toda lista de más de cuatro elementos. Estos 422 forman parte del grupo de forma del cuerpo y van antes del 409 de una carga no publicada. Ninguno repite el valor recibido (BR-MEJORA-19).
- **FR-039** La ruta 15 guarda las listas con el texto en `_GUARDAR_REGISTRO`, en el orden del catálogo, bajo la misma versión del borrador y en la misma transacción. `_VACIAR_LOS_DEMAS` deja vacías las dos listas de los PI ausentes del cuerpo. El 409 de otra pestaña devuelve el borrador guardado con sus categorías. Las listas llegan a `_borrador()` en sus dos ramas, la de una carga publicada y la de una que ya no lo está. La condición de la rama de una carga que ya no está PUBLICADA, que hoy devuelve una fila si `causa` o `accion` no son nulas, suma «o alguna de las dos listas no vacía», para que una categoría sin texto no se pierda en el 409 de otra pestaña. `_TEXTOS_DEL_BORRADOR_POR_PI` de la herencia mantiene su filtro actual, porque una categoría sin texto no se hereda (J-117).
- **FR-040** `_violacion()` mapea `ck_mejora_borrador_pi_categorias` a 422 «La categoría no pertenece al catálogo.» y `ck_mejora_declaracion_pi_categorias` y `ck_mejora_declaracion_pi_clasificacion` a 422 «Clasifique la causa y la acción de cada indicador con al menos una categoría.». Ningún CHECK nuevo sale como 500, y el registro del servidor guarda solo el SQLSTATE y la restricción, sin el valor ni el texto.
- **FR-041** `Ajustes` de `app/configuracion.py` suma `exigir_clasificacion: bool`, con `False` por defecto. `Ajustes.desde_entorno()` lee y valida la variable `EXIGIR_CLASIFICACION` una sola vez, al construir los ajustes en el arranque. La variable vale 0 si falta, si dice 0 o si queda vacía o en blanco tras `strip()`, y 1 si dice 1, y cualquier otro valor impide el arranque con un mensaje que nombra la variable y sus dos valores. Las rutas leen `ajustes_de(request).exigir_clasificacion`, y las pruebas cambian la exigencia construyendo `Ajustes` con otro entorno, no con una lectura de `os.environ` por petición. En Vercel un cambio de la variable rige solo después de un despliegue nuevo. `.env.example` la lista sin valor, y la copia literal de ese archivo arranca con la exigencia en 0. La variable se documenta también en el docstring de `app/main.py`, junto a las demás, y entra a la tupla `VARIABLES` de `tests/test_env_example.py` con valor vacío (AD-195).
- **FR-042** La ruta 16 copia las dos listas del borrador de la versión declarada a `abet.mejora_declaracion_pi` y a la respuesta 201. Responde 422 «Clasifique la causa y la acción de cada indicador con al menos una categoría.» si con `EXIGIR_CLASIFICACION` en 1 algún indicador con calificados trae una de las dos listas vacías, y si con la variable en 0 algún indicador trae una lista llena y la otra vacía. El 422 va después de los dos 422 «Complete la causa y la acción de cada indicador.» y antes de los 422 de `normalizar()` (800 caracteres, caracteres de control, códigos o correos) y del 422 de cabida, y no inserta ninguna fila (BR-MEJORA-20).
- **FR-043** El R-17 y la ruta 7 no cambian. El libro de una declaración clasificada y el de una sin clasificar son iguales parte por parte menos `docProps/core.xml`, que lleva la hora de creación, y los recuadros A y B no traen los nombres de las categorías. `NO_LOGRADO` y `LOGRADO` de `abet_carga/r17.py` no cambian (AD-199).
- **FR-044** `_herencia` copia las dos listas de un PI junto con su texto, por `pi_id`, desde la declaración vigente de la carga que reemplaza o, sin ella, desde su borrador, y copia las de un campo solo si copia el texto de ese campo. Las copia aunque el tipo del PI cambie entre las cargas. El borrador heredado llega con `version` 0 y `heredado_de` y no escribe nada en la base (BR-MEJORA-21, J-117 y J-120).
- **FR-045** P4 pinta, por cada campo de cada PI con registro, un `fieldset` con su `legend` y cuatro casillas en el orden de la clave `categorias`, cada una con su nombre escrito y su ayuda enlazada con `aria-describedby`. Sin la clave `categorias`, P4 no pinta casillas y decide como en la spec 016. A quien no edita la sección no se le ofrece ninguna casilla (AD-198). En `src/servicios/tipos.ts`, `categorias` en `Mejora` y las listas `categorias_causa` y `categorias_accion` en `RegistroBorrador` y `RegistroDeclarado` son opcionales, y lo son también en `Textos`, porque este requisito admite un Back sin la clave y, si fueran obligatorias, `npm run build` (`tsc --noEmit`, con `tests` incluido en `tsconfig`) rompería las fixtures de `tests/respuestas_mejora.ts`, `textosDelBorrador()` y el `Record<string, { causa; accion }>` que `tests/spec005/declaracion.test.tsx` pasa a `textosTraidos` de `ResultadoCarga`. La leyenda y el nombre accesible de cada grupo de casillas no contienen «Causa probable» ni «Acción de mejora», porque `getByLabel` busca por subcadena y los humos usan `.last()`.
- **FR-046** El guardado automático de P4 envía las listas en el mismo PUT que el texto, y `guardarBorrador()` de `src/servicios/api.ts`, que reconstruye el cuerpo con las claves del contrato, copia `categorias_causa` y `categorias_accion` solo si vienen y sigue descartando cualquier otra clave, como `plazo` y `estado` (`tests/servicios/api_mejora.test.ts`). El tipo `Textos` pasa a `{ causa, accion, categorias_causa?, categorias_accion? }`, de modo que «Llevar el texto a la carga N» (`alVerCarga` y `textosTraidos` de `App.tsx` y `ResultadoCarga.tsx`), «Usar el texto guardado» (`usarGuardado`) y «Conservar el texto de esta pantalla» (`conservarPantalla`) conservan las categorías marcadas. `armar()` de `Edicion` incluye `categorias_causa` y `categorias_accion` en el cuerpo del PUT, y la condición `completo` exige al menos una categoría en la causa y en la acción de cada PI con registro, solo cuando `mejora.categorias` existe. Con un Back anterior sin esa clave, el PUT no trae ninguna clave de categorías, ni siquiera vacía, porque esa ruta rechaza con 422 «El cuerpo trae claves que esta ruta no admite.» (`_CLAVES_DEL_INDICADOR`), y la condición `completo` queda como en la spec 016. Mientras falte alguna categoría con la clave presente, «Guardar declaración» queda deshabilitado con un texto que dice qué indicador y qué campo falta clasificar. El 422 de la ruta 16 se muestra con su `detail` y las casillas conservan lo marcado. A 375 px nada desplaza la página a lo ancho, y los textos llegan a 4,5 a 1 y los bordes a 3 a 1, también con colores forzados.
- **FR-047** La declaración vigente se pinta con una insignia por categoría con su nombre escrito y no solo con color, para el profesor y para la coordinación. Una declaración con las dos listas vacías muestra «Sin clasificar» en cada PI, y al profesor que puede editar le suma el aviso «Su declaración no tiene clasificación. Clasifique y declare de nuevo.». El diseño pasa antes por `ui-con-nombre`, `ui-ux-pro-max` y el MASTER.md del Front.
- **FR-048** `e2e/comun.ts` suma el ayudante `clasificarTodo()`, que marca una categoría en la causa y otra en la acción de cada PI, y `declararSiHaceFalta` lo llama antes de declarar. `e2e/humo.spec.ts`, `e2e/humo_ambiental.spec.ts` y `e2e/humo_zip.spec.ts` llenan la causa y la acción y pulsan «Guardar declaración» por su cuenta, sin `declararSiHaceFalta`, y llaman también a `clasificarTodo()` antes de pulsarlo. `e2e/humo_csv.spec.ts` y `e2e/humo_quimica.spec.ts` ya usan `declararSiHaceFalta`. Se adapta `tests/spec005/declaracion.test.tsx`, que tipifica `Textos` con `Record<string, { causa; accion }>` y por eso exige las listas opcionales en `Textos` (FR-046), y los cinco humos pasan también con `EXIGIR_CLASIFICACION` igual a 1 en la API local. El ayudante `declarar()` de `tests/cargas_de_prueba.py` recibe categorías opcionales, y las pruebas del Back que declaran por la ruta 16 se migran a la clasificación.
- **FR-049** `docs/capacitacion/guia_ambiental.md` amplía su párrafo del análisis por indicador, y `guia_quimica.md` suma un paso y la fila del 422 en su tabla de errores. Las dos nombran las cuatro categorías, la regla de declarar, la reclasificación y el aviso de no escribir personas, con los textos inventados de la spec 005 y sin textos de las notas de origen. El cotejo de `tests/spec013` y `tests/spec008` sigue en verde.
- **FR-050** «Acciones de mejora» suma las columnas «Categorías de la causa» y «Categorías de la acción» al final, después de «Estado de la declaración». Cada una escribe los nombres de las categorías, unidos por «; » y en el orden del catálogo, y «Sin clasificar» si la lista está vacía en una fila declarada. Una fila «Pendiente» deja las dos vacías (BR-R18-08, AD-200).
- **FR-051** El libro del R-18 pasa a seis hojas, «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora», «Síntesis por PI» y «Constancia», en ese orden. La celda A1 de «Síntesis por PI» lleva la marca de propuesta de las demás hojas. La hoja abre con los totales del curso y sigue con un bloque por PI en el orden de SO y PI, y no nombra a los profesores (BR-R18-09, AD-201).
- **FR-052** Cada bloque trae el instrumento (`abet.plan_medicion.descripcion_instrumento` y `abet.instrumento.nombre`, o «Sin instrumento registrado»), la descripción del PI, el porcentaje que cumple, que es el logro sobre calificados de `cifras_del_curso()` y coincide con la ruta 20, y la meta del conjunto de reglas del sistema en lugar del 80 % del libro oficial, o, cuando el curso no tiene cifra de porcentaje, el texto de su causa. Con `meta_pct` nulo y cargas que miden el PI, «Metas distintas entre secciones». Con `meta_pct` nulo y ninguna carga publicada que mida el PI, «Sin cargas publicadas que midan este indicador». Con la meta definida y el porcentaje nulo, es decir con cero calificados o con niveles esperados distintos, la meta del sistema y «Sin calificados o con niveles esperados distintos» en el lugar del porcentaje. El «Plan de acción» es `R18_LOGRADO` si el PI llega a la meta y `R18_NO_LOGRADO` si no llega. Ambas constantes viven en `abet_carga/r18.py`. `R18_LOGRADO` copia el texto oficial de logro y `R18_NO_LOGRADO` copia el oficial hasta «inicie el proceso de mejora», sin la lista de talleres de Industrial, y quedan marcadas como propuesta (D-79).
- **FR-053** Cada bloque dice «Llene los cuadros A y B» si el PI no llega a la meta o no tiene cifra de curso, y «Llene solo el cuadro B» si llega, con la nota «Hay secciones con oportunidad de mejora en este indicador» cuando llega y alguna sección declarada lo trae como oportunidad. Trae la instrucción «Llene ambos cuadros (A y B) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo (B)» con la meta del sistema, o sin meta numérica cuando no hay una (con «Metas distintas entre secciones» o sin cargas que midan el PI), y entonces el texto es exactamente «Llene ambos cuadros (A y B) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo (B)», y los cuadros A y B como rangos combinados con borde, de celda superior izquierda vacía y sin fórmula. Sus títulos son «A. Identifique las causas principales…» y «B. Proponga acciones concretas…», cuya redacción completa se copia del R-18 oficial (T016) (BR-R18-11).
- **FR-054** Cada bloque trae un cuadro de conteos con cuatro filas, «Oportunidad de mejora · Causas», «Oportunidad de mejora · Acciones», «Buena práctica · Causas» y «Buena práctica · Acciones», y las columnas Contenido, Metodología, Alumnos, Articulación curricular, «Sin clasificar» y «Textos». Cuenta sobre la declaración vigente de cada carga, un texto con varias categorías cuenta una vez en cada una y una vez en «Textos», y una nota junto al cuadro lo explica (BR-R18-12, J-118).
- **FR-055** Cada bloque dice cuántas secciones tienen carga publicada que mide el PI, cuántas tienen declaración vigente, cuántas están pendientes y cuántas están «sin calificados en este indicador», nombradas por su número de sección. «Pendiente» es el de `r18._acciones`, por sección completa, y la identidad es carga publicada igual a declaradas más pendientes más sin calificados. Una carga que no mide el PI no tiene fila en `abet.carga_columna` para ese PI y no cuenta en «Secciones con carga publicada» de ese bloque, y una sección con el PI sin calificados, como la 412 en 4.3, cuenta como «sin calificados» y no como pendiente (D-40). La hoja abre con «Totales del curso», una fila por tipo y campo que suma los cuadros de todos los bloques, columna por columna (BR-R18-13).
- **FR-056** Cada bloque lista los textos declarados, una fila por texto, con las columnas Sección, Tipo, Campo, Categorías y Texto, ordenadas por tipo, campo y sección. Un texto con varias categorías aparece una vez, con los nombres unidos por «; », y «Sin clasificar» si no tiene. Todo texto pasa por el escritor de celdas común y sale como texto (BR-R18-14).
- **FR-057** Q23 de `db/pruebas/pruebas.sql` lista cada fila de `abet.mejora_borrador_pi` y de `abet.mejora_declaracion_pi` cuyas listas no son canónicas y cada fila de declaración con una sola lista llena, con la carga o la declaración y el PI, sin la causa ni la acción. Tiene su caso en la transacción que se deshace, entra en `control_cero` y en la lista del bloque DO, y se repite igual en `db/plataforma/neon/controles_neon.sql` con una guardia que la omite si V1_17 no está aplicada (BR-MEJORA-25). El bloque DO de `pruebas.sql` que compara `controles_neon.sql` exige exactamente sus órdenes de psql, así que Q23 sigue el patrón de Q16 y Q17. Suma su `\set q23 0` en el `\else` de la guardia, ese `\set` en la lista `esperado`, un segundo `\gset` y el cambio de «veintiuna» a «veintidós» en los mensajes y en el cierre. `controles_neon.sql` cambia sus líneas de RESULTADO y su cabecera, y `db/pruebas/correr_pruebas.sh` y `db/README.md`, que repiten la línea y describen Q16 y Q17 de la misma forma, cambian con ellos. La comparación reconoce también el caso de una base en V1_16, que corre sin Q23.
- **FR-058** El humo con Playwright amplía `e2e/humo.spec.ts` con un escenario que clasifica los tres PI de la 410, declara, y con la coordinación inventada descarga el R-18 y lee «Síntesis por PI» con `celdasDelLibro`. Corre dos veces, con `EXIGIR_CLASIFICACION` en 0 y en 1, solo contra `scripts/api_local.sh` con la base desechable, y termina antes de abrir el navegador si la dirección no es localhost.
- **FR-059** Ningún código de estudiante, correo real, nombre real ni texto de un profesor entra a git, a un registro o a una salida. La ruta 16 y la descarga del R-18 no registran causas, acciones ni categorías. Un barrido de `specs/017-clasificacion-y-sintesis` y de las pruebas de la 017 busca códigos de 8 dígitos fuera de 99000001 a 99000099 y correos fuera de `example.invalid` y `ejemplo.test`, y no lleva una lista de nombres reales.
- **FR-060** El contrato del Front suma la sección 20, con el texto de la sección «Contrato de la API» de `plan.md`, los cambios fechados de las secciones 13.3, 13.4 y 13.5 y la fila de las rutas 14 a 16 en `docs/specs/api-contracts.md`, antes del código (T013).
- **FR-061** V1_17 y `crear_rol_app.sql` se aplican en develop y en la rama principal de Neon desde el Windows, con respaldo previo, antes de publicar el Back. El Back sale con `EXIGIR_CLASIFICACION` en 0, después el Front, y la variable pasa a 1 en Production solo con el Front publicado y con el humo existente adaptado (T054, `clasificarTodo()` en los cinco humos que declaran) pasado en local con la exigencia encendida, y Production se despliega de nuevo para que el 1 rija, porque Vercel lee la variable al arrancar (AD-195, J-115, J-119). Los escenarios del humo que leen «Síntesis por PI» (US-156) son de P2 y no son puerta de esa decisión.

### Reglas de las specs vivas (propuestas)

- **BR-MEJORA-17**: El catálogo de cuatro categorías sale del Back en la ruta 14 (US-144, AD-194, D-77, D-78).
- **BR-MEJORA-18**: Las listas de categorías viven en arreglos con una regla canónica en la base (US-143, AD-196, J-115, J-116, J-117).
- **BR-MEJORA-19**: La ruta 15 guarda las categorías con el texto, con 422 y nunca 500 ante un valor ajeno, con el cambio fechado de BR-MEJORA-07 (US-145).
- **BR-MEJORA-20**: La ruta 16 copia las categorías y exige la clasificación con `EXIGIR_CLASIFICACION`, con el cambio fechado de BR-MEJORA-09 y el orden de sus errores (US-146, AD-195).
- **BR-MEJORA-21**: La herencia del reemplazo copia las categorías con el texto que clasifican, con el cambio fechado de BR-MEJORA-13 (US-147, J-117, J-120).
- **BR-MEJORA-22**: P4 muestra las casillas, exige clasificar para declarar y pinta la declaración con sus categorías (US-148, US-149, AD-198).
- **BR-MEJORA-23**: Una declaración anterior queda «Sin clasificar» y se corrige declarando otra vez (US-146, US-149, J-116).
- **BR-MEJORA-24**: `abet_app` escribe las listas del borrador por columna y no corrige una declaración, con el cambio fechado de BR-MEJORA-12 (US-143, J-115).
- **BR-MEJORA-25**: Q23 vigila las listas y la clasificación en la suite y en Neon, con el cambio fechado de BR-MEJORA-11 (US-155).
- **Sin regla viva propia.** US-150 (guías de capacitación) y US-156 (humo local) no llevan una BR en las specs vivas. Las guías son documentación del Front que FR-049 y SC-023 fijan y que el cotejo de `tests/spec013` y `tests/spec008` vigila, y el humo es una herramienta de prueba que FR-058, SC-032 y AD-203 fijan y que no cambia el comportamiento del sistema. Las doce historias restantes sí tienen regla.
- **BR-R18-08**: «Acciones de mejora» suma las categorías de la causa y de la acción, con el cambio fechado de BR-R18-04 (US-151).
- **BR-R18-09**: El libro tiene seis hojas y «Síntesis por PI» va entre «Acciones de mejora» y «Constancia», con el cambio fechado de BR-R18-02 (US-152).
- **BR-R18-10**: Cada bloque trae las cifras del curso y el «Plan de acción» con constantes propias (US-152, D-79).
- **BR-R18-11**: Cada bloque indica qué cuadros llenar y trae los cuadros A y B vacíos (US-152, D-72).
- **BR-R18-12**: Los conteos por categoría separan tipo y campo y cuentan un texto una vez en cada categoría (US-153, J-118).
- **BR-R18-13**: Cada bloque dice su cobertura y la hoja suma los totales del curso (US-153).
- **BR-R18-14**: Los textos van una fila por texto con su sección y sus categorías (US-154).
- **BR-R18-15**: La hoja y el registro de la descarga no llevan personas ni textos fuera de la hoja, con la extensión de BR-R18-05 (US-153, US-154).

### Key Entities

Ninguna nueva. La spec agrega dos columnas a `abet.mejora_borrador_pi` y a `abet.mejora_declaracion_pi`, una función y tres CHECK, y lee `abet.v_r17_por_pi`, `abet.mejora_declaracion`, `abet.plan_medicion`, `abet.instrumento`, `abet.pi` y `abet.carga` como ya existen.

## Success Criteria *(mandatory)*

- **SC-013** La base con V1_17 guarda las listas con valor vacío, deja intactas las filas anteriores y rechaza con el CHECK que corresponde toda lista con un código ajeno, repetido, desordenado, nulo o de más de cuatro elementos, y una declaración con una sola lista llena (US-143).
- **SC-014** `abet_app` tiene INSERT y UPDATE de las dos listas del borrador, ningún UPDATE de columna en la declaración y EXECUTE de `abet.categorias_canonicas` también cuando la base revoca EXECUTE a PUBLIC por defecto, `crear_rol_app.sql` se detiene si sobra o falta un permiso y en una base anterior a V1_17 conserva los permisos de la 016 (US-143).
- **SC-015** La ruta 14 entrega siempre el catálogo de cuatro categorías en su orden fijo, con una ayuda que avisa de no escribir personas, y el catálogo del Back y el CHECK de la base son el mismo conjunto (US-144).
- **SC-016** La ruta 15 guarda y devuelve las categorías en el orden del catálogo, rechaza con 422 y sin repetir el valor un código ajeno, una lista repetida y un valor que no es lista, antes del 409 de una carga no publicada, y un CHECK que la API deja pasar sale como 422 y no como 500 (US-145).
- **SC-017** Con `EXIGIR_CLASIFICACION` en 1 la ruta 16 rechaza con 422 todo indicador sin clasificar y sin insertar filas, con la variable en 0 declara sin categorías, rechaza una lista a medias, reclasificar es declarar otra vez y una declaración anterior se lee con las listas vacías (US-146).
- **SC-018** El R-17 de una declaración clasificada sale igual celda por celda que el de una sin clasificar, y `NO_LOGRADO` no cambia (US-146).
- **SC-019** La carga que reemplaza hereda las categorías de cada campo junto con su texto, también desde una declaración sin clasificar, desde un borrador y con un cambio de tipo, y la coordinación que reemplaza no las ve (US-147).
- **SC-020** P4 pinta por campo las cuatro casillas con su ayuda enlazada, envía las listas en el mismo PUT, deshabilita «Guardar declaración» mientras falte clasificar, muestra el detail del 422 y no desplaza la página a 375 px (US-148).
- **SC-021** Con un Back anterior sin `categorias` P4 queda como hoy, y los cinco humos que declaran marcan una categoría en cada campo y siguen pasando, también con `EXIGIR_CLASIFICACION` igual a 1 en la API local, lo que es la puerta de T084 (US-148).
- **SC-022** La declaración vigente muestra las categorías con su nombre escrito para el profesor y la coordinación, y una declaración sin clasificar muestra «Sin clasificar» y, al profesor que edita, el aviso de declarar de nuevo (US-149).
- **SC-023** Las guías de Ambiental y Química nombran las cuatro categorías, la regla de declarar, la reclasificación y el aviso de no escribir personas, y el cotejo de las guías sigue en verde (US-150).
- **SC-024** «Acciones de mejora» trae las dos columnas nuevas al final con los nombres de las categorías, «Sin clasificar» en una declaración anterior y vacías en una fila pendiente, sin mover las columnas anteriores (US-151).
- **SC-025** El libro trae seis hojas con «Síntesis por PI» entre «Acciones de mejora» y «Constancia», con un bloque por PI en el orden de SO y PI, con el porcentaje de la ruta 20, la meta del sistema y el «Plan de acción» de las constantes propias, y el R-17 conserva las suyas (US-152).
- **SC-026** Cada bloque indica qué cuadros llenar según el resultado del curso, con la nota de las secciones con oportunidad de mejora y con «Metas distintas entre secciones» cuando no hay cifra (US-152).
- **SC-027** Cada bloque trae los cuadros A y B como rangos combinados vacíos, sin fórmula y sin texto de los profesores, con la instrucción oficial (US-152).
- **SC-028** El cuadro de conteos separa oportunidad de mejora y buena práctica, causas y acciones, cuenta un texto con varias categorías una vez en cada una y una vez en «Textos», cuenta lo anterior a V1_17 en «Sin clasificar» y sigue el orden del catálogo (US-153).
- **SC-029** Cada bloque dice cuántas secciones tienen carga y cuántas declararon y cuántas no tienen calificados en el PI, sin contar como pendiente ni como carga una sección que no mide el PI, y los totales del curso son la suma de los cuadros de los bloques (US-153).
- **SC-030** La lista de textos trae una fila por texto con sección, tipo, campo y categorías, sin repetir un texto por categoría, ordenada por tipo, campo y sección, con el texto escrito como texto (US-154).
- **SC-031** Q23 da cero filas con la base sembrada, detecta una categoría ajena, una lista repetida o desordenada y una clasificación a medias sin mostrar el texto, y corre en Neon solo con V1_17 aplicada (US-155).
- **SC-032** El humo local clasifica, declara y lee «Síntesis por PI» con la exigencia apagada y encendida, no declara con un PI sin clasificar y no corre contra Preview ni Production (US-156).
- **SC-033** Ninguna celda de «Síntesis por PI» ni línea del registro lleva nombres, correos, códigos de estudiante, causas, acciones ni categorías fuera de la hoja, el 422 de la clasificación no repite el texto y los archivos de la 017 usan solo datos inventados (US-146, US-153, US-154).
- **SC-034** Un cliente que no envía categorías declara con la exigencia apagada y recibe el 422 de la clasificación con la encendida, lo que fija el orden de despliegue (US-146).

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| D-77 | Las cuatro categorías de la clasificación (correo del 2026-12-02 18:31) | Contenido, Metodología, Alumnos y Articulación curricular, con la ayuda de cada una desde el alcance de Stefanny | Claudia, que se confirma en la reunión de capacitación |
| D-78 | Los tres «supuesto» de la tabla de áreas, que no salen del correo | La ayuda de Metodología nombra la evaluación y no la infraestructura, y la de Articulación curricular no nombra la gestión ni la coordinación. La ayuda usa el alcance que respaldan el correo de Claudia y las clasificaciones de Stefanny, con la evaluación en Metodología como supuesto parcial, y el cambio no pide migración porque vive en el Back | Claudia, con Stefanny |
| D-79 | Si el libro con «Síntesis por PI» calza con la plantilla oficial del R-18 de la carrera (relacionada con D-72), en particular el orden de los bloques y el texto del «Plan de acción» | El R-17 conserva `NO_LOGRADO`. `R18_LOGRADO` copia el texto oficial y `R18_NO_LOGRADO` copia el oficial hasta «inicie el proceso de mejora», sin la lista de talleres de Industrial. La hoja lo marca como propuesta en cada bloque y T016 prepara un libro de ejemplo inventado | Claudia y Mechelle |
| D-80 | Si la síntesis del coordinador se guarda en la app (C-97) | No en este sprint. Los cuadros A y B salen vacíos en el Excel. Se vuelve a preguntar tras D-79 y el primer R-18 real | Claudia |
| D-81 | Si basta un texto de causa y uno de acción por PI con una o más categorías, o se pide un detalle escrito por categoría | Basta un texto por campo, con las categorías encima | Claudia, con Stefanny |
| D-82 | Si una buena práctica admite una causa sin categoría o una opción «Sin causa que declarar», y si se filtran textos de relleno | BR-MEJORA-09 sigue igual. Toda PI con calificados exige causa y acción con al menos una categoría cada una, también en la buena práctica, y no se filtran textos de relleno | Claudia |
| D-72 | Plantilla oficial del R-18 de la carrera (abierta desde la spec 016) | La hoja es una propuesta marcada y sigue la sección III del R-18 oficial de Industrial | Carrera |
| J-115 | Arreglo con CHECK o tabla hija con catálogo para guardar las categorías | Arreglo `text[] NOT NULL DEFAULT '{}'` con CHECK canónico. V1_17 da INSERT y UPDATE de las dos columnas del borrador a `abet_app` y amplía las cadenas de `crear_rol_app.sql` y las pruebas de permisos. Se aplica desde el Windows antes de publicar el Back. Un quinto valor exige una migración | Jefferson |
| J-116 | Si una declaración con una categoría retirada del catálogo se reescribe o se conserva | Se conserva, porque la declaración es de solo INSERT. Retirar un código exige una migración que amplíe el CHECK de la declaración | Jefferson |
| J-117 | Si una categoría sin texto es válida en el borrador | Sí, y la declaración exige texto y categoría. La herencia sigue al texto | Jefferson |
| J-118 | Si los conteos de la síntesis cuentan un texto con varias categorías una vez en cada una | Sí, con una nota en la hoja y la columna «Textos» con el conteo sin repetir | Jefferson |
| J-119 | Cuándo entra cada prioridad dado el congelamiento de `develop` hasta el 12 de diciembre | Las P1 entran a `develop` y a `main` antes del 14 como excepción informada, porque cada declaración anterior queda «Sin clasificar». Las P2 llegan a Production a más tardar el 15 | Jefferson |
| J-120 | Qué pasa con las categorías si el tipo del PI cambia entre la carga anterior y la que la reemplaza | Se heredan igual que el texto, sin un campo nuevo en la ruta 14, porque la ruta 16 exige guardar el borrador antes de declarar y el profesor lo revisa | Jefferson |

### Decisiones de arquitectura de la auditoría

| ID | Decisión | Veredicto del crítico |
| --- | --- | --- |
| AD-194 | Catálogo único de cuatro categorías en `abet_carga/categorias.py`, servido por la ruta 14 | SE_SOSTIENE |
| AD-195 | La ruta 16 exige clasificar solo con `EXIGIR_CLASIFICACION` igual a 1, con el Back primero, el Front después y la variable en 1 al final | CAMBIAR, resuelta |
| AD-196 | `text[] NOT NULL DEFAULT '{}'` sin columna `clasificada`, con la función IMMUTABLE `abet.categorias_canonicas` y `ck_mejora_declaracion_pi_clasificacion` | CAMBIAR, resuelta |
| AD-197 | Claves aditivas en las rutas 14 a 16 y 422 nuevos en el grupo de forma | SE_SOSTIENE |
| AD-198 | Casillas por campo con ayuda e insignias con nombre escrito | SE_SOSTIENE |
| AD-199 | El R-17 no cambia | SE_SOSTIENE |
| AD-200 | Dos columnas en «Acciones de mejora» | SE_SOSTIENE |
| AD-201 | Una hoja de bloques entre «Acciones de mejora» y «Constancia», con constantes propias, cobertura, columna «Textos», una fila por texto, cuadros como rangos combinados y totales del curso | CAMBIAR, resuelta |
| AD-202 | La síntesis del coordinador no se guarda en este sprint | SE_SOSTIENE |
| AD-203 | Humo con Playwright local, con la exigencia apagada y encendida | SE_SOSTIENE |

## Fuera de alcance

- Guardar la síntesis del coordinador en la app (C-97, D-80). Su ausencia en la base queda como riesgo declarado.
- Una demostración con declaraciones clasificadas en `sembrar_demostracion.py` (C-103b), que espera a la fusión del PR #89 de la spec 011.
- Un detalle escrito por categoría (D-81), el rechazo de textos de relleno y una causa opcional en la buena práctica (D-82).
- Ejemplos por tipo dentro de P4, porque un ejemplo en pantalla se copia como relleno y la ayuda y la guía ya orientan.
- Una categoría «Otro» con texto libre y una categoría de infraestructura o de gestión (D-78).
- Cambios en el R-17, en el .zip de la ruta 19 y en las cifras de la ruta 20.
- Responsable, plazo y estados Revisado y Aprobado de las acciones (D-42) y la plantilla oficial del R-18 (D-72).
- La detección de nombres propios en una causa o una acción (J-36).
