# Revisión por refutación de las historias de la prueba de Ambiental 2026-2

**Fecha**: 2026-12-03
**Spec**: [spec.md](./spec.md)
**Entrada**: 13 candidatas escritas desde tres ángulos, el de la carrera y la coordinación (C-01 a C-04), el del profesor y el export (C-10 a C-13) y el de la privacidad, la evidencia y la operación (C-20 a C-24), cada una con su base en el código y su Gherkin en español
**Salida**: 6 historias (US-113 a US-118) en 6 archivos `.feature` con 23 escenarios
**Fuentes**: los informes de las tres lentes y del crítico de arquitectura de la sesión del 2026-12-03, cotejados con `develop` (5d9c107) del Back, `herramientas_neon/` y la lectura de develop de Neon del mismo día. Ninguna candidata ni esta revisión copia un correo, un nombre ni una descripción real

## Pedido

Jefferson pide el 2026-12-02 «se hará una prueba en ambiental, se puede crear todo el proceso para que exista el R17 para dichas carreras por cada curso cuando se pueda generar el export?» y el 2026-12-03 «La base de datos debe tener esos datos por favor tiene que estar todo preparado para probarlo en dichos cursos». Ante la pregunta de dónde, responde «Sí, en develop».

## Objetivo

Develop de Neon queda lista para que cada curso propio de Ambiental con SO en 2026-2 (450001 sección 304 y 450002, 450003, 450004 y 450046 sección 410) genere su R-17 desde el export de Blackboard de su profesor, sin tocar la rama principal ni Química de 2026-1.

## Método

Cada candidata parte refutada y sobrevive solo si resiste tres lentes independientes, como en las specs 001 y 003 a 012. La lente de necesidad pregunta si la exige el pedido, el R-17 o una regla vigente. La lente de solapamiento y tamaño aplica INVEST (independiente, negociable, valiosa, estimable, pequeña y verificable) y busca choques con las historias y herramientas que ya existen. La lente de verificabilidad comprueba que cada escenario se pruebe en el clúster desechable contra el código y la base. Un crítico de arquitectura juzga aparte las decisiones técnicas con SE_SOSTIENE, CAMBIAR o DUDOSA.

Los veredictos de las lentes son SOBREVIVE (S), CORREGIR (C), FUSIONAR (F), PARTIR (P), MOVER_A_DESPUES (M) y REFUTADA (R). Una candidata sale cuando dos lentes o más la marcan R o M.

## Veredictos de las lentes

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Destino |
| --- | --- | --- | --- | --- |
| C-01 Plan de varios cursos desde una tabla | S, develop solo tiene el plan de 450002 | C, basta un guion de datos con VALUES, como `plan_quimica_2026_1.sql` | C, un INSERT con JOIN a `asignatura_so` descarta en silencio un par ajeno | US-114, guion con el par SO comprobado. Absorbe C-11, C-23 y C-24 |
| C-02 Secciones y profesores de los cursos | S, develop solo tiene la 410 y la 411 de 450002 | F, usa `cargar_programacion.py` sin cambios | C, la 410 con `SINTETICO_` rechaza el archivo con OTRO_CURSO | US-115, fusionada con C-21 |
| C-03 Coordinación de cada curso | M, el profesor sube y declara, y J-51 sigue abierta | R, repite `alcance_coordinacion.feature` | S | Sale con J-51 |
| C-04 Coordinación de carrera para la Secretaría | M, sin persona ni correo real | F con C-03 | C, ninguna herramienta crea la cuenta de carrera | Sale con C-03 |
| C-10 Guía del profesor | S, en Ambiental el profesor arma su columna | S | C, la columna no lleva guiones y falta el paso de declarar | US-118 |
| C-11 Ensayo en clúster desechable | C | F, `ensayar_capacitacion.py` supone un PI y una tabla maestra | R, el ensayo no exige la declaración | Último escenario de US-114 |
| C-12 Contraseñas de profesores | S, sin contraseña nadie ingresa | C, deja de ser tarea si la herramienta cambia | R, `asignar_claves.py` termina con 2 fuera de `example.invalid` | US-116 |
| C-13 Química General para Ambiental | R, el pedido nombra los cursos propios | M, secciones mixtas de tres carreras | C | Sale |
| C-20 Retiro de la demo | S, la 410 real heredaría carga, profesor y descripción inventados | C, primer guion que borra | C, faltaban tablas en el orden de borrado y la huella sí cambia | US-113 |
| C-21 Respaldo y controles | C | F, respaldo, huella y controles existen | C, la huella se compara por partes | Criterios de US-113 y US-115 |
| C-22 Cursos listos | S | C, no toca las consultas existentes | C, `profesores_sin_nombre.sql` da 0 antes del primer export | US-117 |
| C-23 Datos reales fuera de git | R, la regla ya rige | F | S | FR-012 |
| C-24 Decisiones sobre los PI | R, es una decisión | F | C, un PI equivocado rechaza todo export con PI_DEL_PLAN_AUSENTE | D-66, puerta de US-114 |

## Hallazgos de la lente de verificabilidad

1. El orden de borrado del retiro incluye `carga_columna`, `carga_fila`, `archivo_origen`, las tablas hijas de la mejora y la autorreferencia `reemplaza_carga_id`, así que la carga PUBLICADA sale antes que la REEMPLAZADA. Borrar cuentas exige tocar credenciales, sesiones y alcances, por eso las cuentas inventadas pasan a inactivas y no se borran.
2. Un PI provisional equivocado queda en `plan_medicion` y rechaza cada export que no trae su columna, así que el plan se escribe solo después de que cada profesor confirma su PI (D-66).
3. `asignar_claves.py` vive fuera de git, así que su cambio entra al repositorio antes de tocarlo (J-85).
4. Una cuenta COORDINADOR con secciones rompe Q20, así que el profesor que coordina su curso entra como PROFESOR.
5. La huella de Ambiental cubre justo lo que la prueba escribe, así que se compara por partes, con las partes 1 a 7 y 9 iguales, y Química de 2026-1 se vigila con `alcance_capacitacion.sql`.
6. El retiro y la siembra tocan Q07, Q14, Q20 y Q21, que se corren al cierre de cada paso.

## Veredicto del crítico de arquitectura

| ID | Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- | --- |
| AD-133 | Herramienta genérica de plan | SE_SOSTIENE con reparos | `plan_quimica_2026_1.sql` no escala a varias descripciones y ON CONFLICT DO NOTHING conserva «Texto de prueba.» | Guion de datos con VALUES y descripciones desde un CSV (J-83) |
| AD-134 | Coordinador con el mismo correo | Sin cuenta, SE_SOSTIENE. Segunda cuenta, DUDOSA. Migración de dos roles, CAMBIAR | Como COORDINADOR no sube ni declara (`app/permisos.py:141` y `160`) | Entra como PROFESOR |
| AD-135 | Borrar la demo frente a dejarla | Borrar, SE_SOSTIENE y se amplía a la 410. Dejarla, CAMBIAR | `uq_carga_publicada_por_seccion` haría del primer export real un reemplazo de la carga inventada | Retiro completo de la 410 y la 411 |
| AD-136 | Prueba en develop frente a Production | SE_SOSTIENE con una condición | La rama principal está en V1_11 y Production en 0.3.0 | Congelar develop de Neon hasta descargar los R-17 (J-84) |
| AD-137 | Ensayo antes de escribir | Como requisito, SE_SOSTIENE. Herramienta y lugar, CAMBIAR | `ensayar_capacitacion.py` supone un PI y una tabla maestra, y J-52 deja los datos reales en una rama hija | Clúster desechable y después rama hija de develop (J-87) |
| AD-138 | Huella de Ambiental como control | CAMBIAR | La huella cubre lo que la prueba escribe | Huella por partes y `alcance_capacitacion.sql` |
| AD-139 | R-17 con reglas en BORRADOR | SE_SOSTIENE como provisional | Las reglas de AMB nacen en BORRADOR (`V1_06`) | La guía avisa que el R-17 sale provisional |
| AD-140 | PI provisionales frente a cargas reales | CAMBIAR | `carga_columna` ata la fila del plan | Confirmar el PI antes de escribir y negarse a cambiar una fila con cargas |
| AD-141 | Cuentas inventadas con alcance AMB | CAMBIAR | Verían las secciones reales | Pasan a inactivas (J-86) |
| AD-142 | Cuenta de carrera para la Secretaría | CAMBIAR la vía | Ninguna herramienta la crea | Sale con C-04 |
| AD-143 | Orden de las escrituras | Faltaba | El orden cambia el rol y el plan | Respaldo, controles, retiro, plan, programación, contraseñas y consulta |
| AD-144 | Primera herramienta que borra | SE_SOSTIENE con forma | `abet_app` no tiene DELETE | En seco por omisión, marca preview, una transacción y conteos esperados |

## Lista del sprint

US-113 retiro de la demo, US-114 plan de Ambiental, US-115 siembra ordenada, US-116 contraseñas de correos reales y US-117 cursos listos, todas P1, y US-118 guía del profesor, P2. Salen C-03, C-04 y C-13 a «Fuera de alcance».
