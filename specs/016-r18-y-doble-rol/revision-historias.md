# Revisión por refutación de las historias del R-18 propuesto y de la coordinación que dicta

**Fecha**: 2026-12-07
**Spec**: [spec.md](./spec.md)
**Entrada**: 18 historias candidatas (C-69 a C-86), escritas desde cuatro ángulos, que son la coordinación que descarga el R-18, el Director de la carrera que coordina Ambiental y dicta 450004, el administrador que registra cuentas desde el Windows y la evidencia con la privacidad
**Salida**: 14 historias (US-129 a US-142). Doce salen de candidatas con sus fusiones y correcciones, y dos nacen de faltantes que hallan la lente de verificabilidad y el crítico (US-134 y US-138). C-79 pasa a después, C-81 queda como tarea de `tasks.md` y C-82b queda como regresión de US-20 si J-101 elige el código por correo
**Fuentes**: los cinco mapas de lectura (R-17 y resumen, permisos y acceso, Front, convenciones de spec y material del R-18), las candidatas y los informes de las tres lentes y del crítico, que recibe la sesión del 2026-12-07 sin copia en el repositorio

## Método

Cada candidata parte refutada y sobrevive solo si resiste tres lentes independientes, como en las specs 014 y 015. La lente de necesidad pregunta si la exige el pedido literal de Jefferson («Deseo que se use la cuenta real de todos, el sistema tiene que estar listo para usarse y generar el R17 y R18 por favor») o una de sus cuatro respuestas, y si cambia algo que `develop` no fija ya con prueba. La lente de solapamiento y tamaño aplica INVEST (independiente, negociable, valiosa, estimable, pequeña y comprobable) contra las demás candidatas y contra los `.feature` vigentes de las specs 001, 006, 008, 009, 012 y 013. La lente de verificabilidad coteja cada escenario con `app/permisos.py`, `app/rutas/`, `abet_carga/resultados.py`, `abet_carga/r17.py`, las migraciones V1_09, V1_14 y V1_15, la vista `abet.v_r17_por_pi`, las herramientas de `db/herramientas/`, `controles_neon.sql`, los exports de `tests/datos_inventados/` y la tabla de rutas del contrato del Front. Un crítico aparte ataca las decisiones técnicas AD-170 a AD-193.

Las lentes y el crítico solo leen y no modifican nada. Los veredictos posibles son SOBREVIVE, CORREGIR, FUSIONAR, PARTIR, MOVER_A_DESPUES y REFUTADA. Una candidata queda en el sprint si a lo sumo una lente la marca REFUTADA o MOVER_A_DESPUES, y las fusiones y particiones se aplican. Donde dos lentes chocan, la revisión decide y deja la razón en una línea.

## Veredictos por candidata

Abreviaturas. S es SOBREVIVE, C es CORREGIR, F es FUSIONAR, P es PARTIR, M es MOVER_A_DESPUES y R es REFUTADA.

| Candidata | Título de la candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- | --- |
| C-69 | Descargar el R-18 propuesto de un curso | S, sale del pedido y de «Solo coordinación» | C, los dos 409 son un solo esquema y recibe la privacidad de C-84 | C, el tipo del libro es la constante XLSX y la ruta 22 se registra en las pruebas de rutas | US-129, con el esquema del 409, el tipo XLSX y dos escenarios de C-84 |
| C-70 | Indicadores del curso con la suma de alumnos y las cifras de la meta | C, nada pide los alumnos que faltan para la meta | C, el cotejo con la ruta 20 reemplaza tres escenarios repetidos y absorbe C-71 | C, «provisional» mide el conjunto de reglas y no los PI de D-66 | US-130, sin las columnas de alumnos para la meta y con C-71 |
| C-71 | Desglose por sección y por nivel | S, «el desglose por sección» es literal | F en C-70 | C, «Entonces,» con coma no se lee como paso | Escenarios de US-130 |
| C-72 | Acciones de mejora declaradas en el R-18 | S | C, la línea de la Constancia es de C-85 y absorbe el escenario de C-84 sin declarada_por | S, falta citar BR-MEJORA-04 | US-131, con el escenario de las fórmulas del crítico |
| C-73 | Botón del R-18 en P8 | C, el escenario del PROFESOR ya existe en la spec 009 | C, mismo hallazgo | C, «Mientras» no es palabra de Gherkin | US-132 |
| C-74 | Una cuenta COORDINADOR sube el export en la sección que dicta | S, sin ella no hay export de 450004 | C, absorbe C-75 y reescribe el escenario «La coordinación del curso no sube una carga nueva» de la spec 008 | C, falta el export inventado de 450004 y la baja da 401 | US-133, con la regla de escritura de AD-171 |
| C-75 | Una cuenta COORDINADOR declara las mejoras de la sección que dicta | S, sin ella no hay R-17 de 450004 | F en C-74 | C, el R-17 saldría con D10 vacía | Escenarios de US-133, y US-134 para D10 |
| C-76 | P2 ofrece «Subir export» en las secciones que dicta la coordinación | S | C, el escenario del PROFESOR repite la spec 006 y el escenario «P2 rotula el curso y no ofrece subir» de la spec 008 se reescribe | S | US-135, con el campo `puede_subir` de AD-174 |
| C-77 | Q20, el aviso de cargar_programacion y BR-ACCESO-13 aceptan al coordinador que dicta | F en C-74 | C, se reescriben los escenarios 186 de la spec 008 y 108 de la spec 006 | C, el texto del aviso está en `cargar_programacion.py:312` | US-136, con la Q20 de AD-175 |
| C-78 | registrar_coordinacion.py registra el alcance de una carrera | S | S | S, la salida 1 de `--carrera XYZ` supone la variable puesta | US-137 |
| C-79 | Una cuenta PROFESOR existente pasa a COORDINADOR solo con un pedido explícito | M, nada lo exige y nadie comprobó la cuenta | M, depende de J-104 | C, «en la misma transacción» no se observa | Después, con la lectura de solo lectura de T080 |
| C-80 | Baja de la cuenta de prueba coordinacion@example.invalid | S, es la respuesta «Darla de baja» | C, absorbe el control de C-86 y quita el escenario del ingreso | C, el primer escenario necesita la salida 1 y el ingreso es BR-ACCESO-04 | US-140, con Q22 |
| C-81 | Programación de las cuatro secciones nuevas de Ambiental en la rama principal | R, es una corrida de una herramienta probada | R, sus cuatro escenarios repiten las specs 006, 009 y 013 | C, `cargar_programacion` no escribe planes y el plan de D-66 exige la marca preview | Tarea T082 de `tasks.md`, y US-138 para el plan |
| C-82 | Ingreso de las cuentas reales en la rama principal | C, el primer escenario describe lo vigente | P, la clave en production y el código por correo son vías excluyentes | C, la ruta 10 no existe y el Dado depende de J-101 | US-139 con el valor provisional de J-101; la vía del código queda como regresión de US-20 |
| C-83 | El humo de Production con la cuenta del Director | S, es la respuesta «el humo pasa a usar la cuenta del Director» | S | C, la traza de Playwright guarda lo que escribe `fill()` | US-141, de solo lectura y con la traza apagada en el ingreso |
| C-84 | El R-18 y su registro sin datos personales | F en C-69 y C-72 | F en C-69 y C-72 | C, el export inventado de 450004 no existe | Escenarios de US-129 y US-131 |
| C-85 | La constancia del R-18 deja rastro de lo que entra | M, nadie la pide | S, es la dueña de la Constancia | C, el motivo es SIN_CARGA_PUBLICADA y SUPERA_PLANTILLA no aplica | US-142 |
| C-86 | El repositorio y la rama principal sin cuentas indebidas | M, ninguna respuesta pide un control nuevo | F en C-80, sin el escenario del preflight | C, la marca es el comentario de la base y el número libre es Q22 | Escenarios de US-140 |

Cuentas por lente, tomadas de las tablas de cada informe.

| Lente | S | C | F | P | M | R |
| --- | --- | --- | --- | --- | --- | --- |
| Necesidad | 9 | 3 | 2 | 0 | 3 | 1 |
| Solapamiento y tamaño | 3 | 8 | 4 | 1 | 1 | 1 |
| Verificabilidad | 3 | 15 | 0 | 0 | 0 | 0 |

Desacuerdos entre lentes y cómo se resuelven, uno por línea.

- C-70 y las columnas de alumnos para la meta. La necesidad las quita y el solapamiento las conserva. Salen, porque la necesidad es la lente que decide qué exige el pedido y Jefferson pide el porcentaje que llega a la meta, no los alumnos que faltan.
- C-70 y la columna «Promedio de nivel». La necesidad la deja opcional y el solapamiento no la nombra. Sale, porque ninguna respuesta la pide, y los tres conteos de secciones quedan porque resumen el desglose por sección que sí pide.
- C-77. La necesidad la fusiona en C-74 y el solapamiento la deja como reescritura de escenarios vigentes. Queda como US-136, porque Q20 y el aviso viven en SQL y en una herramienta con pruebas propias, y US-133 ya absorbe C-75.
- C-85. La necesidad la mueve a después y el solapamiento la sostiene. Queda como US-142 con prioridad P3, porque una sola lente la mueve y la regla del método la conserva.
- C-86. La necesidad la mueve a después y el solapamiento la fusiona en C-80. Se fusiona, porque una sola lente la mueve y el control solo tiene sentido como verificación de la baja.
- C-82. La necesidad la corrige, el solapamiento la parte y la verificabilidad no la deja entrar con un Dado abierto. Entra la parte de la clave como US-139, con el valor provisional de J-101 que cierra el Dado, porque sin una vía de ingreso el pedido «cuenta real de todos» no se cumple.
- El escenario de la cuenta dada de baja de C-74. El solapamiento lo quita por repetido y la necesidad y la verificabilidad lo conservan. Queda con el 401, porque la rama nueva de escritura también debe exigir una cuenta activa.
- C-81. Dos lentes la refutan como historia, y la verificabilidad halla que ninguna herramienta escribe el plan de D-66 en la rama principal. La programación queda como tarea T082 y el plan nace como US-138.

## Historias y escenarios faltantes

| Faltante | La proponen | Historia o requisito final |
| --- | --- | --- |
| El R-17 de la sección que dicta el Director saldría con D10 vacía, porque `_PROFESORES` filtra el rol PROFESOR y una cuenta COORDINADOR nunca recibe nombre | Verificabilidad, crítico (AD-173) | US-134 y J-113 |
| Ninguna herramienta escribe el plan de D-66 en la rama principal, porque `plan_ambiental_2026_2.sql` exige la marca preview | Verificabilidad | US-138 y el cambio fechado de BR-PERIODO-08 |
| La escritura del COORDINADOR debe quedar dentro de lo que lee | Crítico (AD-171) | US-133, «Una fila en docente_seccion fuera de su alcance de coordinación no da escritura», y BR-ACCESO-17 |
| El Front no debe deducir el permiso de subir a partir de la fila de docente | Crítico (AD-174) | US-135 con `puede_subir` |
| Q20 pierde una alarma si deja de mirar `acceso.docente_seccion` | Crítico (AD-175) | US-136 con la condición de fuera de alcance |
| La causa y la acción son texto libre y openpyxl toma como fórmula un texto que empieza por «=» | Crítico (AD-180) | US-131, esquema de las fórmulas, y FR-008 |
| Un curso compartido mezclaría estudiantes de dos carreras | Crítico (AD-178) | US-129, «Un curso con cargas de dos carreras en el periodo no mezcla sus cifras», y J-112 |
| La marca de propuesta también en las propiedades del libro | Crítico (AD-181) | US-129, escenario de la marca |
| El export inventado de 450004 sección 410 | Verificabilidad | T020 de `tasks.md` |
| La ruta 22 en `tests/rutas_registradas.py` y `tests/test_rutas_protegidas.py` | Verificabilidad, crítico | FR-001 y T030 |
| El orden del alta del Director, antes de la programación | Crítico (AD-188) | J-104 y T080 a T083 |
| Q18 de solo lectura en la rama principal para los cinco cursos | Crítico (AD-178) | T081 |
| Los textos de P4 que dependen del rol, cuando el Director abre su propia sección | Crítico (AD-192) | T045 |

## Cifras recalculadas

Las cifras de los escenarios salen de los conteos por nivel que fija cada paso, con la regla de `abet.v_r17_por_pi` (logrados son los niveles 3 y 4 con el nivel esperado 3) y el redondeo a un decimal de PostgreSQL.

| Caso | Niveles 1 a 4 | Logrados de calificados | Logro |
| --- | --- | --- | --- |
| 450002, sección 410, PI 5.1 | 1, 2, 4 y 4 | 8 de 11 | 72,7 |
| 450002, sección 411, PI 5.1 | 2, 2, 1 y 1 | 2 de 6 | 33,3 |
| 450002, curso, PI 5.1 | 3, 4, 5 y 5 | 10 de 17 | 58,8 |

El logro del curso suma alumnos y no promedia porcentajes (BR-RESULTADOS-13). El promedio de 72,7 y 33,3 daría 53,0, y la suma da 58,8.

## Crítica de arquitectura

| Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- |
| AD-170. J-51 ligera, en la que una cuenta COORDINADOR escribe donde tiene fila en `acceso.docente_seccion`, frente a dos roles por correo o una segunda cuenta | SE_SOSTIENE | V1_09 fija un rol por correo, y migrar a dos roles toca la sesión, `alcance_de`, el tipo Rol del Front y todas las pruebas de acceso. Una segunda cuenta parte el rastro de `declarada_por` y `subida_por` | Dejar la migración de dos roles para cuando una coordinación de curso dicte fuera de su alcance |
| AD-171. Quitar el filtro `u.rol = 'PROFESOR'` de la rama de docente en `_ALCANCE` | CAMBIAR | `_ALCANCE` es la condición de seis funciones, así que la rama de docente ampliaría también la lectura, los periodos y el reemplazo de toda cuenta COORDINADOR | Un parámetro `docente_alcanza` que usan solo `puede_subir`, `puede_declarar` y `abet_carga/__main__.py`, y que exige al COORDINADOR la fila de docente y el alcance de coordinación (BR-ACCESO-17) |
| AD-172. Reemplazo de la carga publicada por cualquier COORDINADOR dentro de su alcance (D-11 y D-52), que la 016 conserva | DUDOSA | Con la cuenta real del Director, el reemplazo del export de una sección ajena deja de ser teórico | J-111 pide a Jefferson confirmar D-11 para las cuentas reales antes de Production |
| AD-173. El R-17 de la sección del Director, con D10 y el nombre de una cuenta COORDINADOR | CAMBIAR | `_PROFESORES` filtra el rol PROFESOR y `cargar_programacion` nunca da nombre a una cuenta COORDINADOR, así que D10 saldría vacía en contra de BR-R17-14 | US-134, con `_PROFESORES` sobre toda cuenta con fila en docente y el nombre completado por la programación (J-113) |
| AD-174. Campo aditivo `dicta` en la ruta 4 | CAMBIAR | El Front deduciría un permiso a partir de un hecho de la base, y `app/permisos.py` es el dueño de la regla | Campo `puede_subir` por sección, calculado con la consulta de permisos, que vale siempre true en las secciones de un PROFESOR |
| AD-175. Q20 deja de listar al COORDINADOR que dicta | CAMBIAR | Quitar la rama de docente borra una alarma útil, porque una fila de docente fuera del alcance sería una asignación sin efecto | Q20 lista la cuenta COORDINADOR activa sin alcance o con una fila de docente en una sección que su alcance no cubre |
| AD-176. El aviso de tipo COORDINADOR de `cargar_programacion` | SE_SOSTIENE | Con J-51 ligera, «no podrá subir ni declarar» deja de ser cierto dentro del alcance | El aviso cambia según la sección quede dentro o fuera del alcance de la cuenta, con la condición de Q20 |
| AD-177. Una función propia de `r18.py` que exponga los niveles por sección | CAMBIAR | Copiar el SQL de `abet_carga/resultados.py` abre una segunda fuente de verdad para BR-RESULTADOS-13 y BR-RESULTADOS-14 | `cifras_del_curso(conexion, secciones)` en `resultados.py`, con filas crudas en `Decimal` y los niveles por sección, sobre la que `resumen_del_curso` arma la ruta 20 sin cambiar claves |
| AD-178. Riesgo de mezclar carreras en un curso compartido | DUDOSA | `_PI_DEL_CURSO` y `_CIFRAS_DEL_CURSO` no filtran por carrera, y el alcance de carrera toma todas las secciones de una asignatura del plan (J-50) | 409 CURSO_DE_VARIAS_CARRERAS cuando las cargas publicadas del curso son de más de una carrera (J-112), la carrera de cada carga en la Constancia y Q18 de solo lectura antes de construir |
| AD-179. Ruta 22 con el guardián `puede_ver_avance`, las secciones visibles por asignatura y el orden 401, 403, 422 y 409 | SE_SOSTIENE | Repite el patrón probado de la ruta 19, con una transacción REPEATABLE READ y READ ONLY y el mismo 409 que no revela secciones | Reutilizar `_SOLO_LECTURA`, los validadores y un registro `evento=descarga_r18` con nivel WARNING |
| AD-180. Libro sin plantilla con openpyxl 3.1.5 | SE_SOSTIENE | No hay plantilla del R-18 y openpyxl y Pillow ya están fijados | Llevar el escritor de celdas de `abet_carga/r17.py` y su lista de signos de fórmula a un módulo común que usan el R-17 y el R-18 |
| AD-181. Sufijo `_PROPUESTA` en el nombre y una franja en la fila 1 de cada hoja | SE_SOSTIENE | La marca se ve en el archivo y en la descarga, como el sufijo `_PROVISIONAL` del R-17 | La marca también en el título y el asunto de las propiedades del libro, y las cabeceras desde la fila 2 |
| AD-182. Hoja de acciones con la declaración vigente, sin borrador, sin `declarada_por` y sin responsable, plazo ni estado | SE_SOSTIENE | Repite `_VIGENTE` y `_ANALISIS` del R-17. Los CHECK de V1_15 frenan ocho cifras y correos, no nombres | El escenario de privacidad dice que el sistema no agrega nombres, y el texto libre sigue bajo BR-MEJORA-10 |
| AD-183. El R-18 no nombra a los profesores | SE_SOSTIENE | Así lo hace P8 (BR-RESULTADOS-15), y el archivo se comparte en la reunión | J-105 decide si la carrera pide los nombres |
| AD-184. Una sección con la declaración pendiente entra con sus cifras | SE_SOSTIENE | Excluirla escondería estudiantes del curso | Valor provisional de D-74, con el motivo en la Constancia |
| AD-185. Regla viva nueva `r18` desde BR-R18-01 | SE_SOSTIENE | El R-18 tiene otro alcance, otra ruta y otro módulo, y la matriz toma por glob cualquier spec viva | Ninguna |
| AD-186. Botón del R-18 solo en P8 | SE_SOSTIENE | P8 ya muestra el resumen del curso y el patrón de `descargarZipDelCurso` sirve tal cual | Un enlace a P8 desde P7 si el Director no lo encuentra (J-107) |
| AD-187. `registrar_coordinacion.py --carrera` | SE_SOSTIENE | El patrón de la fila de carrera con periodo nulo ya existe y respeta las dos restricciones de V1_14 | `--carrera` y `--asignatura` excluyentes con la salida 2, la carrera inexistente con la salida 1, y el retiro de `alcance_coordinacion_ambiental.sql` del procedimiento |
| AD-188. `registrar_coordinacion.py --promover` | DUDOSA | Va contra el principio de que las herramientas nunca cambian el rol y deja una puerta de escalada permanente | El orden del alta antes de la programación, con una lectura previa de solo lectura (J-104) |
| AD-189. Baja de coordinacion@example.invalid con activo falso y cierre de sesiones, solo en la rama principal | SE_SOSTIENE | Sigue el patrón de `cerrar_capacitacion.py`, y las cargas y declaraciones conservan su rastro | Exigir otra cuenta COORDINADOR activa con alcance AMB y credencial antes de aplicar |
| AD-190. Ingreso de las cuentas reales en la rama principal | DUDOSA | BR-ACCESO-16 rechaza un correo real con la marca production, US-20 espera a Resend y no hay ruta para cambiar la contraseña | J-101, con la clave temporal y una bandera explícita como valor provisional y la historia de cambio de contraseña como opción abierta |
| AD-191. Humo de Production con la cuenta del Director | DUDOSA | Una prueba automática con la clave de una persona real exige que Jefferson la conozca y la guarde | Humo de solo lectura, con la clave en una variable de la corrida y los humos que escriben en Preview con cuentas inventadas |
| AD-192. El Director llega a P7 por su rol | SE_SOSTIENE | Su tarea principal es la coordinación y llega a P2 desde el menú | Revisar los textos de P4 que dependen del rol cuando abre su propia sección |
| AD-193. Control nuevo de cuentas de `example.invalid` activas con la marca production | SE_SOSTIENE | Protege la puesta en marcha y no lleva correos en la salida | Q22 después de Q21, sumada a la condición de controles en cero y aplicada solo con la marca production |

Riesgos que el crítico deja anotados.

- La J-51 ligera mal implementada amplía la lectura de toda cuenta COORDINADOR. La prueba de US-133 que exige la misma lectura antes y después del cambio lo vigila.
- El reemplazo por la coordinación en secciones ajenas ya existe (D-11) y con cuentas reales deja de ser teórico. J-111 lo deja a Jefferson.
- Un curso compartido puede mezclar carreras. La ruta 22 responde 409 en ese caso y T081 corre Q18 antes de construir.
- Un profesor puede escribir un nombre en la causa o la acción, y los CHECK de V1_15 no lo frenan. El R-18 copia ese texto tal cual, como el R-17.
- No existe una ruta para cambiar la contraseña, así que con el valor provisional de J-101 Jefferson conoce la clave temporal de cada persona.

## Sprint que sale de la auditoría

| Historia | Título | Prioridad | Candidatas |
| --- | --- | --- | --- |
| US-129 | Descargar el R-18 propuesto de un curso | P1 | C-69 y C-84 |
| US-130 | Cifras del curso y por sección en el R-18 | P1 | C-70 y C-71 |
| US-131 | Acciones de mejora declaradas en el R-18 | P1 | C-72 y C-84 |
| US-132 | Botón del R-18 en P8 | P1 | C-73 |
| US-133 | Una cuenta COORDINADOR sube y declara en la sección que dicta | P1 | C-74 y C-75 |
| US-134 | El R-17 de la sección que dicta la coordinación lleva su nombre en D10 | P1 | Faltante de la verificabilidad y del crítico |
| US-135 | P2 ofrece «Subir export» donde la cuenta puede subir | P1 | C-76 |
| US-136 | Q20 y el aviso de la programación aceptan a la coordinación que dicta | P1 | C-77 |
| US-137 | registrar_coordinacion.py registra el alcance de una carrera | P1 | C-78 |
| US-138 | El plan confirmado de los cursos de Ambiental llega a la rama principal | P1 | Faltante de la verificabilidad sobre C-81 |
| US-139 | La clave de una cuenta real en la rama principal | P1 | C-82 |
| US-140 | Baja de la cuenta de prueba de la coordinación y su control | P1 | C-80 y C-86 |
| US-141 | Humo de solo lectura con la cuenta del Director | P2 | C-83 |
| US-142 | Constancia del R-18 | P3 | C-85 |

Quedan fuera del sprint C-79, que espera la lectura de T080 y a J-104, C-81, que es la tarea T082, y la vía del código por correo de C-82, que es US-20 de la spec 001 y espera a Resend.
