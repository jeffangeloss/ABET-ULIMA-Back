# Revisión por refutación de las historias de la respuesta de la meta

**Fecha**: 2026-12-05
**Spec**: [spec.md](./spec.md)
**Entrada**: 18 historias candidatas (C-01 a C-18), escritas desde cinco ángulos, que son el profesor que acaba de subir su export, los alumnos que no entran en el resultado, P6 que dice lo mismo, la evidencia con la coordinación y la privacidad, y lo que el tablero de Stefanny trae sin que Jefferson lo pida
**Salida**: 5 historias (US-124 a US-128). Cuatro salen de la regla de la auditoría y US-128 entra por decisión de Jefferson, aunque dos lentes la mueven a después. C-08, C-15, C-16 y C-17 pasan a después y C-18 queda como tarea
**Fuentes**: `candidatas.md`, `auditoria_necesidad_y_tamano.md`, `auditoria_verificabilidad.md`, `critica_arquitectura.md`, `sintesis.md` y `CONVERSACION.md`, en la carpeta `notas_spec015/` de `ABET_SIS_MED`, fuera del repositorio

## Método

Cada candidata parte refutada y sobrevive solo si resiste tres lentes independientes, como en las specs 004 y 014. La lente de necesidad pregunta si la exige el objetivo del sprint, el pedido literal de Jefferson o un requisito del lanzamiento, y si cambia algo que `develop` no fija ya con prueba. La lente de solapamiento y tamaño aplica INVEST (independiente, negociable, valiosa, estimable, pequeña y comprobable) contra las demás candidatas y contra US-37 a US-44 de la spec 004, la tabla de niveles de P4 de la spec 005, US-91 a US-94 de la spec 009 y la spec 014. La lente de verificabilidad coteja cada escenario con `app/rutas/resultados.py`, `abet_carga/resultados.py`, `abet_carga/validacion.py`, las migraciones de `abet.rechazo_fila` y de la vista, los exports de `tests/datos_inventados/`, los pasos de `tests/aceptacion/`, el contrato del Front y `e2e/api_simulada.ts`, y recalcula cada cifra. Un crítico aparte ataca las once decisiones técnicas AD-159 a AD-169.

Las lentes de necesidad y de solapamiento corren en un solo subagente (Sonnet, esfuerzo medio), en dos pasadas separadas con dos tablas, para no leer dos veces el mismo código. La verificabilidad corre con Sonnet y esfuerzo alto, porque recalcula cifras, y el crítico con Opus y esfuerzo medio. Los tres solo leen.

Los veredictos posibles son SOBREVIVE, CORREGIR, FUSIONAR, PARTIR, MOVER_A_DESPUES y REFUTADA. Una candidata queda en el sprint si a lo sumo una lente la marca REFUTADA o MOVER_A_DESPUES, y las fusiones y particiones se aplican. Una candidata marcada «SOBREVIVE (con CORREGIR)» cuenta como S.

## Veredictos por candidata

Abreviaturas. S es SOBREVIVE, C es CORREGIR, F es FUSIONAR, P es PARTIR, M es MOVER_A_DESPUES y R es REFUTADA.

| Candidata | Título de la candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- | --- |
| C-01 | Ver arriba de P4 si cada PI llegó a la meta | S, lo nuevo es la frase y el lugar | F en la tarjeta de P4 | C, `TablaRechazos` no dibuja nada sin rechazos, así que el orden se prueba con la 410 con error | US-125, escenario del orden con la 410 con error |
| C-02 | Ver cuántos alumnos le faltaron | S | S, historia del Back, absorbe C-09, C-11 y los nulos de C-10 | C, «nivel 3 o 4» fijo debe salir de `nivel_esperado`; suma 21 con meta 81 y 16 con meta 81,3 | US-124 |
| C-03 | Ver por cuántos alumnos pasó la meta | S | F en la tarjeta y C, ninguna clave da el margen | C, exige restar en el Front | US-125, con la clave `pasa_la_meta_por` de US-124 |
| C-04 | Un cuadrito por alumno | M, el objetivo habla de una frase | C, falta la leyenda, y cuenta a favor de la salida | C, falta la regla general y no hay datos de 45 calificados | US-128 por decisión de Jefferson («Entra ahora»), con las correcciones de las tres lentes y del crítico |
| C-05 | Aviso de alumnos que faltan por filas rechazadas | S | S con C, el aviso se repetiría igual en cada tarjeta | C, CODIGO_VACIO también llega por una fila vacía y el duplicado no es un alumno que falta | US-126, con J-95 y el aviso una sola vez |
| C-06 | Aviso de alumnos sin evidencia | S | S con C, P6 ya los dice | C, «no cuentan» contradice TRATO_SIN_EVIDENCIA pendiente y el dato de 22 y 20 no existe | Escenario de US-126 con la 410 de las filas 2 y 6 |
| C-07 | La misma frase en P6 | S | S | C, la frase va en un elemento propio y falta comparar P4 con P6 | US-127 |
| C-08 | El aviso de rechazos también en P6 | M, choca con AD-167 | R | R, rompe la lista cerrada de la ruta 12 | Después |
| C-09 | Las cifras son las del R-17 | S | F en C-02 | C, con metas enteras no distingue `float` de `Decimal`, y es circular sin PostgreSQL | Escenarios del redondeo y de PostgreSQL en US-124 |
| C-10 | Un PI sin dato no inventa alumnos | S | P, los nulos al Back y el texto a la tarjeta | C, «Sin dato» choca con «Sin calificaciones (11 sin evidencia)» vigente | Escenarios de nulos en US-124 y de texto en US-125 |
| C-11 | Lista cerrada de claves sin datos de estudiantes | R, `develop` ya la fija | F en C-02 | F en C-02 | Escenario de la lista cerrada en US-124 y US-126 |
| C-12 | Sin comparación ni agregado del curso | R, heredado | F en la tarjeta | C, las semillas no tienen 17 secciones más y la 701 tiene un solo PI | Escenario de US-125 con la 412 |
| C-13 | La tarjeta lleva la marca provisional | S, Principio IV | F en la tarjeta | F en C-01, una sola franja | Escenario de US-125 |
| C-14 | Se lee sin color y con lector de pantalla | R, heredado | F en la tarjeta | F en C-04 | Escenarios de US-125 y de US-128 |
| C-15 | Promedio de calificación de la sección | M | M | M | Después |
| C-16 | Cómo cambió la sección entre periodos | M | M, con la spec 011 | M, sin datos de dos periodos | Después |
| C-17 | La meta en P2 «Mis secciones» | M | R | M, la ruta 5 no trae cifras de la meta | Después |
| C-18 | Humo de Playwright en la vista previa | R, es tarea | R | R | Tarea [Front] de `tasks.md` |

Cuentas por lente, tomadas de las tablas de cada informe.

| Lente | S | C | F | P | M | R |
| --- | --- | --- | --- | --- | --- | --- |
| Necesidad | 9 | 0 | 0 | 0 | 5 | 4 |
| Solapamiento y tamaño | 4 | 1 | 7 | 1 | 2 | 3 |
| Verificabilidad | 0 | 10 | 3 | 0 | 3 | 2 |

Un desacuerdo se resuelve fuera de la regla. C-04 sale por necesidad y por solapamiento, y Jefferson la vuelve a meter el 2026-12-05 con «Entra ahora», después de leer que la revisión la deja para después. La lente de necesidad no pesa la primera frase del pedido («los diagramas si permiten entender mejor los repores, ayudan mucho»), y el boceto que Jefferson ve sin objetar ya trae el dibujo. La historia entra con la leyenda que pide el solapamiento, la regla general y los datos reales que pide la verificabilidad, y la rejilla de AD-164.

Un hallazgo de la lente de necesidad no se sostiene. Lee ambigua la respuesta «la segunda, también en mis logros por SO», porque `candidatas.md` escribía la pregunta con las opciones en otro orden. En el chat la segunda opción era «También en «Mis logros por SO»», así que no hay ambigüedad, y la nota se corrige.

## Historias y escenarios faltantes

| Faltante | La proponen | Historia o requisito final |
| --- | --- | --- |
| La tarjeta aparece solo con una carga PUBLICADA | Necesidad (N-1), verificabilidad | US-125, «Una carga que no está publicada no muestra tarjetas» |
| Un Back anterior responde sin las claves nuevas | Necesidad (N-1), verificabilidad, crítico | US-125 y US-127, escenarios del Back anterior, y FR-009 |
| La coordinación también abre P4 | Necesidad (N-2), verificabilidad, crítico | US-125 y US-126, escenarios de la coordinación, y FR-011 sin orden al profesor |
| El reemplazo quita el aviso | Necesidad (N-3), verificabilidad | US-126, «La carga que reemplaza a la del error ya no trae alumnos rechazados» |
| Singular y plural | Solapamiento (T-1), verificabilidad | US-125 y US-126, escenarios del singular |
| Fronteras de la meta de 0 % y de 100 % | Solapamiento (T-2) | US-124, escenario de la meta de 0 % y fila de 100 % del redondeo |
| De dónde sale el conteo de rechazos | Solapamiento (T-3), crítico | FR-004 y J-95 |
| Documentos del contrato | Solapamiento (T-4) | Fase 1 de `tasks.md` |
| Regla de CODIGO_VACIO, CODIGO_INVALIDO y CODIGO_DUPLICADO | Verificabilidad, crítico | J-95, FR-004 y el esquema de la cabecera de US-126 |
| Duplicado de una fila rechazada por la nota | Verificabilidad | US-126, escenario del duplicado |
| La ruta 14 falla y hoy oculta «Cómo va su sección» | Verificabilidad, crítico (AD-163) | US-125, escenario de la ruta 13 sola, y FR-007 |
| Tope de cuadritos | Solapamiento, verificabilidad | US-128 y J-100, sin dibujo desde 61 calificados |
| Estado ámbar | Verificabilidad | US-125, escenario del ámbar con R-PRUEBA-SEMAFORO |
| Otro `nivel_esperado` y otra meta | Verificabilidad | US-124 y US-125, escenarios de R-PRUEBA-APROBADO |
| Un solo vocabulario con la tabla y con `hallazgo` | Verificabilidad, crítico (AD-169) | FR-010 reusa el texto vigente del PI sin dato, y FR-008 toma el nivel de `nivel_esperado` |

## Cifras recalculadas

Las calculó la lente de verificabilidad con los niveles de los exports inventados y un guion corto, y se revisan aquí contra la regla de FR-001.

| Caso | Niveles | Logrados de calificados | Logro | Pide | Faltan | Pasa por |
| --- | --- | --- | --- | --- | --- | --- |
| 412, 5.1 | [1, 1, 5, 4] | 9 de 11 | 81,8 | 9 | 0 | 0 |
| 412, 5.2 | [2, 3, 4, 2] | 6 de 11 | 54,5 | 9 | 3 | 0 |
| 412, 5.3 | [0, 1, 4, 6] | 10 de 11 | 90,9 | 9 | 0 | 1 |
| 410 correcta, 5.1, 5.2 y 5.3 | | 7, 7 y 8 de 11 | 63,6, 63,6 y 72,7 | 9 | 2, 2 y 1 | 0 |
| 410 con error (fila 3 fuera), 5.1, 5.2 y 5.3 | [1, 3, 4, 2] en 5.1 | 6, 6 y 7 de 10 | 60,0, 60,0 y 70,0 | 8 | 2, 2 y 1 | 0 |
| 410, 5.3 vacía en las filas 2 y 6 | [1, 1, 4, 3] | 7 de 9 | 77,8 | 8 | 1 | 0 |
| 410 con R-PRUEBA-APROBADO (nivel 2, meta 70) | | 10 de 11 | 90,9 | 8 | 0 | 2 |
| 701 de la API simulada, 6.1 | [2, 3, 10, 7] | 17 de 22 | 77,3 | 18 | 1 | 0 |
| 3 calificados, meta 66,7 | | | | 2 | | |
| 16 calificados, meta 81,3 | | | 13 de 16 da 81,25, que sube a 81,3 | 13 | | |
| 21 calificados, meta 81 | | | 17 de 21 da 80,95, que sube a 81,0 | 17 | | |
| 61 calificados, meta 80 | | 50 de 61 | 82,0 | 49 | 0 | 1 |

La propiedad «`en_meta` es verdadero si y solo si logrados ≥ `alumnos_para_la_meta`» se cumple en 946 890 casos con metas enteras, que no distinguen `float` de `Decimal`. Por eso US-124 suma metas con un decimal y la comparación con PostgreSQL, que la lente no corrió y queda para la construcción.

## Crítica de arquitectura

| Decisión | Veredicto | Razón | Destino |
| --- | --- | --- | --- |
| AD-159. Función pura junto a `en_meta()` con `Decimal`, sin migración | SE_SOSTIENE, con condiciones | La meta debe entrar como el `Decimal` de la vista y no como el `float` de `cifra()`, o el caso de 3 calificados con 66,7 % pediría 3; el valor es nulo si y solo si `en_meta` lo es | FR-001, FR-002 y J-96 |
| AD-160. Las claves viajan en `_indicador()` a las rutas 12 y 13 | SE_SOSTIENE | Pide el cambio fechado de BR-RESULTADOS-09, de las secciones 12.2 y 13.2 y de `tipos.ts`, y las pruebas de lista cerrada de los dos repos | FR-003 y fase 1 |
| AD-161. `faltan_para_la_meta` lo calcula el Back | CAMBIAR | Falta la clave del margen para C-03, y con `logrados` nulo la resta falla | Tercera clave `pasa_la_meta_por` y regla de nulos de FR-002 |
| AD-162. Conteo de rechazos en la ruta 13 | CAMBIAR | CODIGO_VACIO también llega por una fila vacía y CODIGO_INVALIDO no prueba que haya un alumno; la clave va en la cabecera de la carga, no por PI | J-95 y FR-004 |
| AD-163. Componente en P4 arriba de «Rechazos» | CAMBIAR (menor) | Hoy los datos de la ruta 13 esperan a la ruta 14, y las tarjetas que llegan tarde empujan la página | FR-007, con su propio estado y un esqueleto |
| AD-164. Cuadritos con `flex-wrap` y línea de la meta | CAMBIAR (menor) | La línea se pierde en el salto de fila y el rayado desaparece con colores forzados | FR-014 y FR-015, rejilla de 10 por fila, borde grueso de la meta y borde doble de los que faltaron |
| AD-165. La frase la arma el Front | SE_SOSTIENE, con condiciones | La rama sale de `en_meta`, el nivel de `nivel_esperado`, y armarla en el Back sumaría texto a dos listas cerradas | FR-008 y FR-009 |
| AD-166. El aviso de sin evidencia usa `sin_evidencia` | SE_SOSTIENE, con un cambio de texto | «No cuentan» deja de ser cierto si TRATO_SIN_EVIDENCIA pasa a CUENTA_COMO_NO_LOGRADO | FR-012 |
| AD-167. P6 sin el aviso de rechazos | DUDOSA | Sumar un entero por sección a la ruta 12 cuesta poco, pero las tres lentes sacan C-08 | Después, con la nota del crítico |
| AD-168. Tarjetas en el orden de SO y PI | SE_SOSTIENE | La ruta 13 ya ordena así | FR-016 |
| AD-169. «Cómo va su sección» sigue con su tabla | SE_SOSTIENE | Quitarla rompería US-46 de la spec 005; el crítico sugiere el rótulo de P6 en la tarjeta | La tabla sigue; el estado de la tarjeta usa las palabras de Jefferson (J-98), que no contradicen a P6 |

El crítico no ve necesario un registro de decisión nuevo. Basta una enmienda fechada de ADR-008 del Front y los cambios fechados de las reglas, porque ADR-011 está reservado por la spec 011. Ningún conteo nuevo revela a un estudiante, porque todos salen de datos que el mismo alcance ya ve, siempre que sean enteros sin fila ni código.

Riesgos que el crítico deja anotados.

- `en_meta` decide sobre los calificados aunque TRATO_SIN_EVIDENCIA, todavía pendiente, pueda decir CUENTA_COMO_NO_LOGRADO. La tarjeta sigue al R-17 en eso, y FR-012 no promete más.
- El R-17 suma fijos los niveles 1-2 y 3-4 en M24 a M26 (`abet_carga/r17.py`), así que con un nivel esperado de 2 la tarjeta y esas celdas no hablan del mismo corte. La tarjeta sigue a `en_meta`, que usa `nivel_esperado`, como P6.
- D-01 es provisional. Si un rechazo pasa a ser por celda y no por fila, el conteo de J-95 tendría que ser por PI.
- Esta spec no revisa qué pasa con la declaración de mejora al reemplazar la carga, que fija BR-MEJORA-13.
