# Feature Specification: Notas completas, la celda de PI vacía rechaza la fila

**Feature Branch**: `docs/023-notas-completas` del Back (spec, desde `origin/develop` 593d7f7), con la implementación en `feat/023-notas-completas` del Back y del Front después de la aprobación (AD-370)
**Created**: 2026-12-10
**Status**: Borrador para aprobación. Se aprueba con la fusión del PR de esta spec hacia `develop`, con la autorización global de Jefferson para subir, fusionar y publicar sin pedirle el sí. `develop` sigue congelada hasta el 2026-12-12 por J-56, y el informe del PR dice qué cambia para Química (J-180)
**Input**: Jefferson, el 2026-12-10, después de leer por qué el R-17 sale con «R-17 PROVISIONAL. Las reglas de la carrera aún no están aprobadas.» y qué es la regla 3, que decide cómo cuenta en el porcentaje una celda de PI vacía, sin evidencia. «Por lo que entiendo, siempre deben estar calificados, así que esa regla debe estar por favor.»

## Épica

> **EP-23. Notas completas (propuesta).** Hoy una celda de indicador de desempeño (performance indicator, PI) vacía en el export de Blackboard no rechaza la fila, y el estudiante entra al R-17 como SIN_EVIDENCIA, mientras la regla 3 (TRATO_SIN_EVIDENCIA) sigue PENDIENTE en los dos conjuntos R-2026-BORRADOR. Esta épica suma a la regla 3 un tercer valor, NO_SE_ADMITE. Con ese valor DEFINIDO en el conjunto de la carga, una celda vacía rechaza la fila del estudiante con el motivo NIVEL_VACIO, igual que «Needs Grading», y la regla 3 deja de estar pendiente. El conjunto sigue en BORRADOR, así que el R-17 sigue PROVISIONAL hasta que la carrera lo apruebe.

Convenciones de esta spec. Todos los datos de los escenarios son inventados, con correos del dominio reservado `example.invalid` y códigos de 99000000 a 99999999. Las cifras salen del export `sintetico_20262_450002_410.xlsx` de `tests/datos_inventados/` y de los escenarios vigentes de `specs/001-mvp-carga-r17/aceptacion/carga.feature`, y `revision-historias.md` dice de dónde viene cada una. Ninguna cifra de un export real entra a esta carpeta.

Prefijos e identificadores. La épica continúa la numeración (EP-23). Las historias siguen desde US-289, porque `develop` llega a US-288 (US-999 es una etiqueta de prueba de la spec 008). Las decisiones de Jefferson siguen desde J-178, porque `develop` llega a J-177, y las del líder son AD-358 a AD-371, porque la spec 022 llega a AD-357. Los requisitos son FR-188 a FR-207 y los criterios de éxito SC-130 a SC-135, después de FR-187 y SC-129 de la 022. Las tareas empiezan en T390, porque la rama de la 022 llega a T380. La regla nueva de la spec viva es BR-CARGA-21, después de BR-CARGA-20. La migración es V1_20, porque la 022 reserva V1_19, y la spec no toma ninguna consulta de control Q.

Siglas y términos. Las de las specs 001 a 022 valen aquí. Una celda vacía es la celda de una columna de PI del plan sin ningún valor. Un nivel es el entero de 1 a 4 de la rúbrica (DL-1 de la spec 020). La regla 3 es el parámetro TRATO_SIN_EVIDENCIA del conjunto de reglas, y sus valores DEFINIDOS son CUENTA_COMO_NO_LOGRADO, SE_EXCLUYE_DEL_DENOMINADOR y, desde esta spec, NO_SE_ADMITE.

Los escenarios viven en `specs/023-notas-completas/aceptacion/`, en español (`# language: es`), en cuatro archivos. `casilla_vacia.feature` contiene US-289, US-290, US-298 y una parte de US-299, `sin_la_regla.feature` US-293, US-295 y la otra parte de US-299, `consejo_y_antes_de_subir.feature` US-291 y US-292, y `regla_y_base.feature` US-294, US-296 y US-297. Suman 27 escenarios y 40 casos, 22 escenarios en pytest-bdd y 5 delegados a Vitest. **Cambio del 2026-12-14 (enmienda, US-310).** Un quinto archivo, `aprobar_reglas.feature`, contiene US-310, con 5 escenarios y 15 casos en pytest-bdd, así que la spec suma 32 escenarios y 55 casos, 27 en pytest-bdd y 5 en Vitest. La enmienda toma US-310, FR-220 a FR-223, SC-145, J-190, AD-380 a AD-383 y T490 a T494, con un hueco para no chocar con las enmiendas que corren en paralelo. El humo con Playwright es la tarea T464. La revisión por refutación está en `revision-historias.md`.

## Qué cambia y qué no

| Objeto | Cambia | No cambia |
| --- | --- | --- |
| `abet_carga/modelos.py` | `Motivo.NIVEL_VACIO` y un campo booleano de `ContextoSeccion` con valor por defecto falso | `MedicionAceptada.estado_evidencia` |
| `abet_carga/carga.py` | `_seccion()` lee el estado y el valor de TRATO_SIN_EVIDENCIA del conjunto de la carga | La elección del conjunto por `CONJUNTO_REGLAS` y la carrera |
| `abet_carga/validacion.py` | `_nivel` da NIVEL_VACIO a la celda vacía cuando el contexto lo pide, y el paso 4 del docstring lo dice | El paso 5, `_MOTIVOS_DE_NIVEL`, el orden de la primera celda inválida y la validación sin base |
| `abet_carga/constancia.py` | La entrada NIVEL_VACIO de `_DE_FILA` | `_FIJOS`, `PARAMETROS_EN_ORDEN` y los demás mensajes |
| `app/rutas/resultados.py` | NIVEL_VACIO en el primer filtro de `_RECHAZOS` (ruta 13) | Las claves de la cabecera, la ruta 12 y `_indicador()` |
| Base | V1_20 amplía `ck_rechazo_fila_motivo` y `ck_parametro_valor_trato`, y la vista suma la rama NO_SE_ADMITE de `pct_logro_segun_regla` | Las tablas, los datos, las demás restricciones y las columnas de la vista |
| `db/datos/` | El guion `regla_3_notas_completas.sql`, en seco por defecto | Las migraciones de las pruebas, que dejan TRATO_SIN_EVIDENCIA en PENDIENTE |
| Front | La clave NIVEL_VACIO de `QUE_CORREGIR_FILA` y la tercera línea de «Antes de subir» | `MOTIVOS_DE_NIVEL`, `CORREGIR_SIN_FILAS_ACEPTADAS`, los tipos y las rutas |
| R-17, P2, P5, P6, P8 y el R-18 | Nada | La franja PROVISIONAL sigue mientras el conjunto esté en BORRADOR |

## Clarifications

### Session 2026-12-10

- Q: ¿Qué pide Jefferson con «esa regla debe estar»? → A: «Por lo que entiendo, siempre deben estar calificados, así que esa regla debe estar por favor.» (Jefferson). El líder lo lee como dos cosas a la vez. El sistema exige un nivel de 1 a 4 en cada PI de cada estudiante, y la regla 3 queda DEFINIDA en los dos conjuntos. Aprobar el conjunto sigue siendo de la carrera, así que el aviso PROVISIONAL sigue (J-178).
- Q: ¿Por qué un tercer valor de la regla 3 y no una regla fija para todos? → A: La regla fija (diseño A) rompe los escenarios de siete specs que suben celdas vacías para probar cifras y cambia la carga de Química durante el congelamiento J-56. El tercer valor (diseño B) deja esos escenarios con el conjunto de las pruebas en PENDIENTE y define la regla 3, que es lo literal del pedido (AD-358).
- Q: ¿El rechazo es por fila o de la carga entera? → A: Por fila, como «Needs Grading» (D-01). Una carga sin ninguna fila aceptada ya queda sin publicar por BR-CARGA-16, así que no hace falta un motivo de carga (AD-361).
- Q: ¿Qué ve el profesor antes de subir? → A: Un solo texto, verdadero con la regla y sin ella, que ya no aconseja dejar la celda vacía (AD-364 y J-179).
- Q: ¿Cambia algo para Química? → A: Sí. Química es de Industrial, y el guion de US-297 fija el valor en el R-2026-BORRADOR de Industrial. Desde que el guion corre en la rama develop de Neon, una celda vacía de un export de 5643 en la vista previa rechaza su fila (J-180). V1_20 espera a V1_19, así que eso ocurre después del 2026-12-12.

### Session 2026-12-14 (enmienda, las reglas de Ambiental aprobadas)

- Q: ¿Quién aprueba las reglas de Ambiental y desde cuándo? → A: Jefferson, el 2026-12-14, «Reglas aprobadas por la dirección de la carrera» y «desde hoy 14/12/2026». El R-2026-BORRADOR de AMB pasa a APROBADO con `aprobado_por` «Dirección de la carrera», que es un cargo y no un nombre (comentario de la columna en V1_05), y `aprobado_en` 2026-12-14 (J-190). La decisión enmienda la línea de la spec 001 que dice «En Neon ningún conjunto se aprueba dentro del MVP» (escenario 8 de US-15) y la nota de BR-R17-05 en `specs/features/r17/r17.spec.md`.
- Q: ¿Desde qué logro es rojo el semáforo? → A: Jefferson, el 2026-12-14, «60% para abajo en rojo». El 60,0 % es rojo, desde 60,1 % hasta debajo de la meta es ámbar y desde la meta de 80 % es verde. CORTE_ROJO se guarda en 0,601, porque la ruta de resultados lo muestra como 60,1 % y `semaforo()` da ámbar con un logro mayor o igual que el corte, sobre el logro redondeado a un decimal, así que el código no cambia (AD-380).
- Q: ¿El conjunto cambia de nombre a «R-2026»? → A: No. La API busca la versión de `CONJUNTO_REGLAS` en cada carrera con plan (`app/configuracion.py:162-173`), e Industrial sigue en R-2026-BORRADOR, así que con otro nombre la API de Production no arranca (AD-381).
- Q: ¿Qué pasa con CONVERSION_NIVEL_0_1? → A: Sigue PENDIENTE, porque la carrera no la decidió y ningún código la lee. Q11 deja de contarla, para que el conjunto aprobado no detenga `controles_neon.sql`, que corren las migraciones y los humos de Neon (AD-383).

## User Scenarios & Testing *(mandatory)*

### US-289: La celda de PI vacía rechaza la fila con NIVEL_VACIO (Priority: P1)

Como profesor que sube el export de su sección, quiero que una celda de PI vacía rechace la fila de ese estudiante con un motivo claro mientras el conjunto de reglas de la carrera exija un nivel en cada PI, para corregir el export antes de que el estudiante quede sin evidencia en el R-17.

**Why this priority**: Es el pedido literal de Jefferson. Sin este rechazo, una celda vacía sigue entrando como SIN_EVIDENCIA aunque la regla 3 esté definida.

**Independent Test**: con R-PRUEBA-NOTAS-COMPLETAS en NO_SE_ADMITE, la copia de `sintetico_20262_450002_410.xlsx` con la columna 5.2 vacía en la fila 3 da 201, PUBLICADA, 11 leídas, 10 aceptadas, 1 rechazo NIVEL_VACIO con efecto RECHAZA_FILA y el PI 5.2, 30 mediciones y ninguna SIN_EVIDENCIA.

**Base**: `abet.rechazo_fila` (`motivo`, `efecto`, `fila_origen`, `carga_columna_id`), `ck_rechazo_fila_motivo`, `abet.medicion`, `abet.parametro_valor` (TRATO_SIN_EVIDENCIA), `Motivo`, `_nivel` y `_revisar_fila`.

**Pantalla**: ninguna. La ruta de subida de la sección.

**Acceptance Scenarios** (`casilla_vacia.feature`): una celda vacía rechaza la fila completa con NIVEL_VACIO; la primera celda inválida decide el motivo entre la celda vacía y «Needs Grading»; una columna vacía en todas las filas deja la carga RECHAZADA sin SIN_CALIFICACIONES; la celda vacía no quita el aviso del puntaje máximo de su PI; el rechazo no guarda ni devuelve el código.

---

### US-290: El mensaje del rechazo nombra la fila y el PI (Priority: P1)

Como profesor, quiero un mensaje con la fila y el PI que diga que la celda no tiene nivel y que la fila queda fuera, para encontrar la celda en el export.

**Why this priority**: Sin una entrada propia, la constancia no tiene mensaje para el motivo nuevo, y `_mensaje` de `abet_carga/constancia.py` cae en `_FIJOS[motivo]` y lanza `KeyError`.

**Independent Test**: la misma copia de US-289 trae en la respuesta el rechazo de la fila 3, PI «5.2», con el mensaje «Fila 3, PI 5.2, celda sin nivel. La fila completa queda fuera, también de 5.1 y 5.3.».

**Base**: `_DE_FILA` y `_mensaje` de `abet_carga/constancia.py`.

**Pantalla**: ninguna. La respuesta de la subida y la constancia de la carga.

**Acceptance Scenarios** (`casilla_vacia.feature`): el mensaje nombra la fila y el primer PI vacío en el orden de las columnas del archivo, con «también de» los otros PI del plan; la constancia de la carga guarda el mismo mensaje y ningún mensaje nombra Blackboard.

---

### US-291: P4 da el consejo de la celda vacía (Priority: P1)

Como profesor, quiero que P4 me diga qué hacer con las filas rechazadas por una celda vacía, para completar el nivel antes de volver a subir.

**Why this priority**: `QUE_CORREGIR_FILA` es un mapa por motivo y un motivo sin clave no muestra consejo, así que el profesor vería el rechazo sin saber qué corregir.

**Independent Test**: Vitest abre P4 con una carga PUBLICADA simulada con 1 rechazo NIVEL_VACIO y encuentra tras «Qué corregir.» el texto «Algunas filas traen una celda de PI sin nivel. Escriba el nivel de 1 a 4 de cada estudiante en cada PI.».

**Base**: ninguna tabla. `src/servicios/ayudas.ts` del Front (`QUE_CORREGIR_FILA` y `queCorregir()`).

**Pantalla**: P4 «Resultado de la carga».

**Acceptance Scenarios** (`consejo_y_antes_de_subir.feature`): una carga publicada con una fila rechazada por la celda vacía muestra su consejo; los consejos van en el orden de aparición de cada motivo; una carga sin filas aceptadas muestra el consejo de la tabla de rechazos y ningún texto nombra Blackboard.

---

### US-292: «Antes de subir» deja de aconsejar la celda vacía (Priority: P1)

Como profesor, quiero que «Antes de subir» me pida un nivel en cada PI y no me aconseje dejar una celda vacía, para no dejar fuera a un estudiante sin saberlo.

**Why this priority**: La línea vigente («Si un estudiante no tiene nivel, deje su celda vacía y no escriba 0.», G1-147 de la spec 020) deja fuera al estudiante con la regla nueva.

**Independent Test**: Vitest abre P3 de la sección 410 y encuentra «Cada estudiante lleva un nivel de 1 a 4 en cada PI. No escriba 0. Una celda vacía, un 0 o un nivel fuera de 1 a 4 puede dejar fuera la fila completa de ese estudiante.» y ninguna línea con «deje su celda vacía». Desde el 2026-12-14 la línea es la de FR-196 con su cambio de ese día.

**Base**: ninguna tabla. `LINEAS_FIJAS_ANTES_DE_SUBIR` de `src/servicios/ayudas.ts` del Front.

**Pantalla**: P3 «Subir export».

**Acceptance Scenarios** (`consejo_y_antes_de_subir.feature`): «Antes de subir» pide un nivel en cada PI y no aconseja dejar la celda vacía; ningún archivo de `src/` ni de `tests/` del Front copia el consejo viejo.

---

### US-293: Sin NO_SE_ADMITE la carga sigue como hoy (Priority: P1)

Como profesor de una carrera cuyo conjunto de reglas no exige un nivel en cada PI, quiero seguir subiendo con celdas vacías como hoy, para no quedar bloqueado por una regla que la carrera no adoptó.

**Why this priority**: El diseño B se sostiene solo si los escenarios de las specs 003, 004, 005, 015, 017, 020 y 021, que suben celdas vacías con R-2026-BORRADOR en PENDIENTE, no cambian de resultado.

**Independent Test**: con R-PRUEBA-TRATO en PENDIENTE, CUENTA_COMO_NO_LOGRADO y SE_EXCLUYE_DEL_DENOMINADOR, la copia con la columna 5.2 vacía en la fila 3 da 11 aceptadas, 33 mediciones, la medición de 99000002 en 5.2 con SIN_EVIDENCIA y `pct_logro_segun_regla` nulo, 54,5 y 60,0.

**Base**: `abet.parametro_valor`, `abet.medicion` (`estado_evidencia`, `nivel_original`) y `abet.v_r17_por_pi`.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`sin_la_regla.feature`): una celda vacía se carga como SIN_EVIDENCIA con cualquier otro trato.

---

### US-294: La regla 3 definida con el conjunto en BORRADOR (Priority: P1)

Como coordinación de Ambiental e Industrial, quiero que la regla 3 figure como definida en el conjunto de mi carrera, para ver que el sistema ya exige el nivel y que lo único pendiente es aprobar el conjunto.

**Why this priority**: «Esa regla debe estar» pide la regla 3 definida, y la coordinación lo comprueba en la lista de parámetros pendientes de la constancia y de las rutas de resultados.

**Independent Test**: con R-PRUEBA-NOTAS-COMPLETAS en BORRADOR y NO_SE_ADMITE, `GET /api/resultados?periodo=2026-2` da para la sección 410 `provisional` verdadero, `conjunto_reglas_estado` «BORRADOR» y `parametros_pendientes` con CONVERSION_NIVEL_0_1 y CORTE_ROJO, sin TRATO_SIN_EVIDENCIA.

**Base**: `abet.conjunto_reglas`, `abet.parametro_valor` y la columna `provisional` de `abet.v_r17_por_pi`.

**Pantalla**: ninguna nueva. La franja del R-17 y la hoja «Constancia».

**Acceptance Scenarios** (`regla_y_base.feature`): con la regla 3 definida y el conjunto en borrador el R-17 sigue provisional y su hoja «Constancia» no nombra la regla entre los pendientes; las rutas de resultados dejan de listar la regla 3 entre los parámetros pendientes.

---

### US-295: La vista calcula el porcentaje con NO_SE_ADMITE (Priority: P1)

Como coordinación que lee el R-17, quiero que `pct_logro_segun_regla` tenga valor con NO_SE_ADMITE, para no ver una columna vacía una vez definida la regla.

**Why this priority**: El CASE de `db/migration/R__vista_r17_por_pi.sql` no tiene rama ELSE, así que con el valor nuevo la columna quedaría nula con la regla definida.

**Independent Test**: una carga publicada con la columna 5.2 vacía en la fila 3, con el conjunto que pasa de PENDIENTE a NO_SE_ADMITE, da `pct_logro_segun_regla` 63,6 en 5.1, 54,5 en 5.2 y 72,7 en 5.3, el porcentaje sobre el total.

**Base**: `abet.v_r17_por_pi` (`pct_logro_segun_regla`, `pct_logro_sobre_total_con_sin_evidencia`, `trato_sin_evidencia`).

**Pantalla**: ninguna.

**Acceptance Scenarios** (`sin_la_regla.feature`): con NO_SE_ADMITE la vista usa el porcentaje sobre el total; sin estudiantes sin evidencia las dos fórmulas coinciden.

---

### US-296: V1_20 amplía las dos listas cerradas (Priority: P1)

Como quien mantiene la base, quiero que una migración V1_20 admita el motivo NIVEL_VACIO y el valor NO_SE_ADMITE, para que el programa guarde el rechazo y la regla sin violar una restricción.

**Why this priority**: Sin ella, el INSERT del rechazo viola `ck_rechazo_fila_motivo` (lista de V1_10) y el guion viola `ck_parametro_valor_trato` (lista de V1_05).

**Independent Test**: en la base desechable en V1_20, un INSERT en `abet.rechazo_fila` con NIVEL_VACIO y otro en `abet.parametro_valor` con NO_SE_ADMITE DEFINIDO se aceptan, y OTRO_MOTIVO y OTRO siguen rechazados por sus restricciones.

**Base**: `abet.rechazo_fila`, `abet.parametro_valor`, `ck_rechazo_fila_motivo`, `ck_parametro_valor_trato`, `ck_parametro_valor_pendiente` y `db/pruebas/pruebas.sql`.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`regla_y_base.feature`): la base V1_20 admite el motivo y el valor nuevos; sigue rechazando un motivo y un valor inventados y NO_SE_ADMITE en PENDIENTE; V1_20 no reescribe las cargas publicadas.

---

### US-297: Guion que define la regla 3 en Neon (Priority: P1)

Como quien mantiene la base, quiero un guion de `db/datos/` que defina TRATO_SIN_EVIDENCIA en NO_SE_ADMITE en los dos R-2026-BORRADOR y que no escriba nada sin `-v aplicar=1`, para fijar la regla en Neon desde el Windows sin tocar las migraciones de las pruebas.

**Why this priority**: Es el único camino para dejar definida la regla 3 en Neon, porque las migraciones dejan el conjunto de las pruebas en PENDIENTE (AD-369).

**Independent Test**: en la base desechable en V1_20 con la marca «preview», la corrida en seco avisa «Conjuntos que cambian: 2.» y no escribe, y dos corridas con `-v aplicar=1` dejan NO_SE_ADMITE DEFINIDO en AMB y en IND y la segunda avisa «Conjuntos que cambian: 0.».

**Base**: `abet.conjunto_reglas`, `abet.parametro_valor`, `abet.carrera` (AMB e IND), `flyway_schema_history` y la marca `abet.entorno`.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`regla_y_base.feature`): en seco informa y no escribe; aplicado define la regla en los dos conjuntos y repetirlo no cambia nada; se detiene sin escribir sin V1_20, con un conjunto APROBADO o en la rama principal sin `-v principal=1`.

---

### US-298: El aviso de alumnos que faltan cuenta la celda vacía (Priority: P1)

Como profesor que mira P4, quiero que el aviso de los alumnos que faltan cuente las filas rechazadas por una celda vacía, para no leer el resultado como definitivo cuando faltan más estudiantes.

**Why this priority**: `_RECHAZOS` de `app/rutas/resultados.py` filtra solo NIVEL_FUERA_DE_ESCALA y NIVEL_NO_NUMERICO, así que `alumnos_rechazados_por_nota` (J-95 y BR-MEJORA-15) se quedaría corto.

**Independent Test**: con la copia con la columna 5.2 vacía en la fila 3 publicada, la cabecera de la ruta 13 trae `alumnos_rechazados_por_nota` 1 y `filas_rechazadas_por_codigo` 0.

**Base**: `abet.rechazo_fila` (`fila_origen`, `motivo`, `efecto`) y la cabecera de la ruta 13.

**Pantalla**: ninguna nueva. El aviso de «Cómo va su sección» en P4 ya lee la clave.

**Acceptance Scenarios** (`casilla_vacia.feature`): la cabecera de la ruta 13 cuenta la fila rechazada por la celda vacía, una sola vez por fila; la celda vacía y el nivel inválido suman en la misma clave, con la lista cerrada de claves sin cambios.

---

### US-299: Un reemplazo sigue la regla vigente (Priority: P2)

Como profesor que reemplaza su carga, quiero que el export de reemplazo se valide con la regla vigente y que el mismo archivo ya publicado no se revalide, para saber qué estudiantes entran en la carga nueva.

**Why this priority**: El crítico lo halla sin que ninguna lente lo evalúe, y el reemplazo ya sigue las reglas de BR-CARGA-19, así que cuida un borde y no el pedido.

**Base**: `abet.carga` (`reemplaza_carga_id`, `estado`), `abet.archivo_origen` y `abet.medicion`.

**Pantalla**: ninguna.

**Acceptance Scenarios** (`casilla_vacia.feature` y `sin_la_regla.feature`): el reemplazo con una celda vacía publica sin esa fila y la ruta 13 la cuenta; el mismo archivo ya publicado responde 200 con el aviso de BR-CARGA-19 y la carga vigente conserva su medición SIN_EVIDENCIA.

---

### US-310: Guion que aprueba las reglas de Ambiental (Priority: P1)

Como coordinación de Ambiental, quiero que el R-2026-BORRADOR de mi carrera quede aprobado por la Dirección de la carrera con el corte del rojo que ella fijó, para que el R-17 y el R-18 de las cargas ya publicadas dejen de ser provisionales sin volver a subirlas.

**Why this priority**: Es lo único que quita la franja PROVISIONAL, el sufijo `_PROVISIONAL` y los avisos de resultados provisionales que salen de la vista, y la carrera ya aprobó las reglas (J-190).

**Independent Test**: en la base desechable en V1_20 con la marca «preview» y la regla 3 en NO_SE_ADMITE, la corrida en seco avisa «Conjuntos que cambian: 1.» y no escribe, y la corrida con `-v aplicar=1` deja el R-2026-BORRADOR de AMB en APROBADO con CORTE_ROJO en 0,601 y la carga publicada de la 410 sin `_PROVISIONAL`.

**Base**: `abet.conjunto_reglas` (`estado`, `aprobado_por`, `aprobado_en` y `ck_conjunto_reglas_aprobado`), `abet.parametro_valor` (CORTE_ROJO y `ck_parametro_valor_corte_rojo`), `abet.v_r17_por_pi` (`provisional`), `flyway_schema_history`, la marca `abet.entorno` y la consulta de control Q11.

**Pantalla**: ninguna nueva. El R-17, el R-18 y las pantallas que leen `provisional` de la vista dejan de mostrarlo, y la leyenda del semáforo de «Cómo va su sección» pasa a «Ámbar desde 60,1 %». El aviso de P7 sobre los R-17 provisionales no cambia con esta historia, porque hoy sale siempre (`Avance.tsx:82-88` del Front).

**Acceptance Scenarios** (`aprobar_reglas.feature`): en seco informa y no escribe; aplicado aprueba la misma fila de AMB y no toca la de IND, con Q11 en 0; la carga publicada deja de ser provisional y su R-17 sale sin `_PROVISIONAL`; el 60,0 % sale en rojo y el 60,1 % en ámbar; se detiene sin escribir sin V1_20, en la rama principal sin `-v principal=1`, con el conjunto ya APROBADO o con un parámetro distinto del confirmado.

---

### Edge Cases

- Una fila con varias celdas vacías. Deja un solo rechazo, el de la primera celda en el orden de las columnas del archivo (BR-CARGA-15).
- Una fila con una celda vacía y otra que no es un nivel. Manda la primera en el orden de las columnas del archivo.
- Todas las filas con alguna celda vacía. La carga queda RECHAZADA por BR-CARGA-16, con «Ninguna fila se pudo aceptar. La carga no se publicó.», y P4 muestra CORREGIR_SIN_FILAS_ACEPTADAS.
- Una columna de PI del plan ausente del archivo. Sigue en PI_DEL_PLAN_AUSENTE, que rechaza la carga antes de mirar celdas.
- Un PI con Total Pts distinto de 4 y una celda vacía. El aviso PUNTAJE_MAXIMO_DISTINTO sigue, porque la celda vacía no pone niveles fuera de 1 a 4.
- Un conjunto con TRATO_SIN_EVIDENCIA PENDIENTE, CUENTA_COMO_NO_LOGRADO o SE_EXCLUYE_DEL_DENOMINADOR. La celda vacía sigue en SIN_EVIDENCIA.
- Una carga publicada antes del guion con una medición SIN_EVIDENCIA. Conserva su medición, y la vista la lee con el porcentaje sobre el total. Hoy ninguna base tiene una medición así.
- Un Back anterior a esta spec con el Front nuevo. El consejo de NIVEL_VACIO no aparece porque ese Back nunca da el motivo, y la línea nueva de «Antes de subir» es cierta con ese Back.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-188** `Motivo` suma NIVEL_VACIO, con efecto RECHAZA_FILA y la `carga_columna_id` de su PI, como los otros motivos de nivel (AD-359).
- **FR-189** Con TRATO_SIN_EVIDENCIA DEFINIDO en NO_SE_ADMITE en el conjunto de la carga, `_nivel` da NIVEL_VACIO a una celda de PI vacía y la fila se rechaza entera (D-01 y AD-361). La primera celda inválida en el orden código y columnas de PI del plan decide el motivo en ausencia de un nivel fuera de escala (BR-CARGA-15 y D-06, decisión del 2026-12-14).
- **FR-190** `_seccion()` de `abet_carga/carga.py` lee el estado y el valor de TRATO_SIN_EVIDENCIA del conjunto que fija para la carga, en la misma transacción, y los lleva a `ContextoSeccion` como un booleano con valor por defecto falso. `validar()` sigue sin abrir la base, y todo llamador que construye `ContextoSeccion` sin el campo conserva la conducta de hoy (AD-362).
- **FR-191** Con TRATO_SIN_EVIDENCIA PENDIENTE, CUENTA_COMO_NO_LOGRADO o SE_EXCLUYE_DEL_DENOMINADOR, una celda vacía no rechaza la fila y se guarda como SIN_EVIDENCIA con `nivel_original` nulo, como hoy.
- **FR-192** El paso 5 (SIN_CALIFICACIONES) y `_MOTIVOS_DE_NIVEL` de `validacion.py` no cambian, así que una celda vacía no quita el aviso PUNTAJE_MAXIMO_DISTINTO de su PI (AD-363).
- **FR-193** Una carga sin filas aceptadas por celdas vacías queda RECHAZADA por BR-CARGA-16, con 201, sus rechazos de fila y ninguna medición, sin un motivo de carga nuevo.
- **FR-194** `_DE_FILA["NIVEL_VACIO"]` es «Fila {fila}, PI {pi}, celda sin nivel. La fila completa queda fuera{tambien}.», con el mismo `{tambien}` de NIVEL_NO_NUMERICO (propuesta, J-179). Ningún mensaje lleva el código ni el valor leído (BR-CARGA-17).
- **FR-195** `QUE_CORREGIR_FILA` del Front suma la clave NIVEL_VACIO con «Algunas filas traen una celda de PI sin nivel. Escriba el nivel de 1 a 4 de cada estudiante en cada PI.» (propuesta, J-179), que no remite a Blackboard. `MOTIVOS_DE_NIVEL` y CORREGIR_SIN_FILAS_ACEPTADAS no cambian.
- **FR-196** La tercera línea de `LINEAS_FIJAS_ANTES_DE_SUBIR` pasa a «Cada estudiante lleva un nivel de 1 a 4 en cada PI. No escriba 0. Una celda vacía, un 0 o un nivel fuera de 1 a 4 puede dejar fuera la fila completa de ese estudiante.» (propuesta, J-179), sin clave nueva en el contrato (AD-364). Cambio del 2026-12-14 (decisión de Jefferson). Desde ese día un 0 o un nivel fuera de 1 a 4 rechaza la carga entera, así que la línea pasa a «Cada estudiante lleva un nivel de 1 a 4 en cada PI. Una celda vacía puede dejar fuera la fila completa de ese estudiante. Un 0 o un nivel fuera de 1 a 4 rechaza el archivo completo.».
- **FR-197** El mensaje, el consejo y la línea nueva entran a `specs/020-textos-sin-ia/textos.md` con un cambio fechado de G1-147, y las copias del texto viejo cambian con ellos, que son `docs/01-arquitectura/frontend.md` del Front, sus pruebas y las dos filas de los `.feature` del Back que lo copian, `specs/007-experiencia-por-cuenta/aceptacion/antes_de_subir.feature` y `specs/020-textos-sin-ia/aceptacion/nivel_en_p3_y_constancia.feature`, cada una con un cambio fechado que conserva el texto anterior. Cambio del 2026-12-11 (T433 y T427). La guía del profesor de Ambiental del Front, `docs/capacitacion/guia_ambiental.md`, y su prueba `tests/spec013/guia_del_profesor_ambiental.test.ts` también pedían dejar vacía la celda sin nivel, así que cambian con la línea nueva y dicen que cada estudiante lleva un nivel de 1 a 4 en cada PI, sin celdas vacías y nunca con 0, y que una celda vacía, un 0 o un nivel fuera de 1 a 4 puede dejar fuera la fila completa del estudiante.
- **FR-198** `db/migration/V1_20__notas_completas.sql` reescribe `ck_rechazo_fila_motivo` con la lista de V1_10 más NIVEL_VACIO y su `COMMENT ON COLUMN`, y `ck_parametro_valor_trato` con los tres valores, sin INSERT, UPDATE ni DELETE de datos (AD-368).
- **FR-199** `R__vista_r17_por_pi.sql` suma `WHEN 'NO_SE_ADMITE' THEN k.pct_sobre_total` al CASE de `pct_logro_segun_regla` y pone al día su `COMMENT ON VIEW` (AD-365).
- **FR-200** `db/pruebas/pruebas.sql` suma los casos de las dos restricciones con avisos «ok A» siguientes libres, sin consumir Q27 ni tocar `correr_pruebas.sh`.
- **FR-201** Con la regla 3 DEFINIDA, TRATO_SIN_EVIDENCIA sale de `parametros_pendientes` de la constancia y de las rutas de resultados, y el R-17 sigue PROVISIONAL mientras el conjunto esté en BORRADOR (BR-R17-05). Ningún texto muestra el valor de la regla (AD-367).
- **FR-202** El primer filtro de `_RECHAZOS` de `app/rutas/resultados.py` suma NIVEL_VACIO, así que `alumnos_rechazados_por_nota` cuenta esas filas por `fila_origen` distinta. La lista cerrada de claves de la ruta 13 y la ruta 12 no cambian (AD-366).
- **FR-203** `db/datos/regla_3_notas_completas.sql` comprueba que `flyway_schema_history` trae la versión 1.20 con éxito y que cada R-2026-BORRADOR de AMB e IND está en BORRADOR, y después pasa su TRATO_SIN_EVIDENCIA de PENDIENTE a DEFINIDO con `valor_texto` NO_SE_ADMITE, sin tocar los otros parámetros. Avisa «Conjuntos que cambian: N.», corre en seco salvo con `-v aplicar=1` y repetirlo no cambia nada (AD-369).
- **FR-204** El guion sigue la marca de entorno de BR-PERIODO-08, como `db/datos/plan_ambiental_2026_2.sql`. Con «preview» corre como siempre y con «production» pide `-v principal=1` y, para escribir, `-v esperado` con la huella de la corrida en seco. En Neon lo corre Jefferson o la sesión desde el Windows con `en_windows.py`, nunca desde la Mac.
- **FR-205** Un reemplazo se valida con el conjunto vigente de la sección, y el mismo archivo de la carga publicada responde 200 con su constancia y el aviso de BR-CARGA-19, antes de validar (AD-371).
- **FR-206** `abet.rechazo_fila` sigue sin una columna para el código o el valor leído, y ni la respuesta ni la constancia de un rechazo NIVEL_VACIO traen el código del estudiante (BR-CARGA-17 y Principio II).
- **FR-207** El PR del Front con el contrato entra antes que el del Back, en ramas de igual nombre (`feat/023-notas-completas`), y el PR del Back con V1_20 entra a `develop` solo después de que V1_19 esté en `develop`. V1_20 se aplica en una rama de Neon solo si esa rama ya tiene V1_19, y en la principal va con la 0.12.0 de la spec 022 o después (AD-368 y AD-370).
- **FR-220** `db/datos/aprobar_reglas_ambiental.sql` bloquea con `FOR UPDATE` el R-2026-BORRADOR de AMB y sus parámetros, y comprueba que `flyway_schema_history` trae la versión 1.20 con éxito, que el conjunto existe y está en BORRADOR, que NIVEL_ESPERADO es 3, META_LOGRO 0,80 y TRATO_SIN_EVIDENCIA NO_SE_ADMITE, los tres DEFINIDOS, y que CORTE_ROJO está PENDIENTE o ya en 0,601. Después define CORTE_ROJO en 0,601 y pasa la misma fila a APROBADO con `aprobado_por` «Dirección de la carrera» y `aprobado_en` 2026-12-14, sin tocar la versión, los otros parámetros ni el conjunto de IND (J-190 y AD-380 a AD-382).
- **FR-221** El guion corre en seco salvo con `-v aplicar=1` y sigue la marca de entorno de BR-PERIODO-08. En la rama principal pide `-v principal=1` y, para escribir, `-v esperado` con la huella de la corrida en seco, que dice si el conjunto cambia y cuántas cargas PUBLICADAS apuntan a él. Avisa «Conjuntos que cambian: N. Cargas publicadas que dejan de ser provisionales: M.», y ningún aviso muestra el valor de una regla. Una segunda corrida se detiene, porque el conjunto ya no está en BORRADOR.
- **FR-222** Q11 de `db/pruebas/pruebas.sql` y de `db/plataforma/neon/controles_neon.sql` deja de contar CONVERSION_NIVEL_0_1 y sigue contando cualquier otro parámetro sin DEFINIR de un conjunto APROBADO (AD-383).
- **FR-223** El código del Back y del Front no cambia. El corte 0,601 llega como 60,1 a `corte_rojo_pct` de la ruta de resultados (`app/rutas/resultados.py:231`), y `semaforo()` da ROJO al 60,0 % y ÁMBAR al 60,1 % (BR-MEJORA-02).

### Key Entities

Ninguna nueva. La spec amplía dos listas cerradas de `abet.rechazo_fila` y `abet.parametro_valor` y una columna calculada de `abet.v_r17_por_pi`.

## Success Criteria *(mandatory)*

- **SC-130** Los 27 escenarios y 40 casos de los cuatro `.feature` tienen su prueba y pasan, 22 escenarios en pytest-bdd del Back y 5 en Vitest del Front.
- **SC-131** Los escenarios de las specs 001, 003, 004, 005, 015, 017, 020 y 021 que suben una celda vacía dan el mismo resultado antes y después del cambio.
- **SC-132** `bash db/pruebas/correr_pruebas.sh` pasa con los casos nuevos de las dos restricciones, y la suite del Back, `npm run build`, `npm test` y `npx playwright test` del Front pasan con las cifras de partida de sus corridas de `develop` más las pruebas nuevas.
- **SC-133** El R-17 de la 410 con R-2026-BORRADOR sale igual que antes, celda por celda.
- **SC-134** Después del guion aplicado, una consulta de solo lectura en cada rama de Neon da TRATO_SIN_EVIDENCIA DEFINIDO en NO_SE_ADMITE en los dos R-2026-BORRADOR y los dos en BORRADOR.
- **SC-145** Después del guion aplicado en la rama principal, una consulta de solo lectura da el R-2026-BORRADOR de AMB en APROBADO con «Dirección de la carrera» y 2026-12-14, su CORTE_ROJO DEFINIDO y el de IND en BORRADOR, `provisional` falso en `abet.v_r17_por_pi` para las cargas PUBLICADAS de AMB, y `controles_neon.sql` termina con todas sus consultas en 0 filas.
- **SC-135** El humo de Playwright en la vista previa sube un export inventado con una celda vacía y ve el rechazo y su consejo en P4.

## Decisiones abiertas

| ID | Tema | Valor provisional | Decide |
| --- | --- | --- | --- |
| J-178 | La regla de notas completas | Pedido del 2026-12-10, «Por lo que entiendo, siempre deben estar calificados, así que esa regla debe estar por favor.». TRATO_SIN_EVIDENCIA DEFINIDO en NO_SE_ADMITE en los dos R-2026-BORRADOR, que siguen en BORRADOR hasta que la carrera los apruebe | Jefferson |
| J-179 | Textos para el profesor | El mensaje de FR-194, el consejo de FR-195 y la línea de FR-196, con el registro de la spec 020 | Jefferson |
| J-190 | Aprobación de las reglas de Ambiental | Pedido del 2026-12-14, «Reglas aprobadas por la dirección de la carrera», «desde hoy 14/12/2026» y «60% para abajo en rojo». El R-2026-BORRADOR de AMB pasa a APROBADO con CORTE_ROJO en 0,601, y el de IND sigue en BORRADOR | Jefferson |
| J-180 | Ramas de Neon del guion | El guion corre en la rama develop y en la principal, así que Química también rechaza la celda vacía en la vista previa desde entonces | Jefferson |

Con la autorización global de Jefferson, la fusión del PR de esta spec fija estos valores provisionales, y el informe del PR los nombra.

## Decisiones del líder

| ID | Decisión | Razón |
| --- | --- | --- |
| AD-358 | Diseño B, tercer valor NO_SE_ADMITE de TRATO_SIN_EVIDENCIA, con dos efectos documentados en BR-CARGA-21, el rechazo en la subida y el cálculo en la vista | Deja definida la regla 3, no reescribe siete specs y no cambia Química por migración (crítico, filas 1 y 2) |
| AD-359 | Motivo NIVEL_VACIO | Prefijo `NIVEL_` de los otros motivos de nivel, «nivel» de DL-1 y cabe en `varchar(30)` |
| AD-360 | Valor NO_SE_ADMITE | Se lee como CUENTA_COMO_NO_LOGRADO y SE_EXCLUYE_DEL_DENOMINADOR y cabe en `varchar(40)` |
| AD-361 | Rechazo por fila y no de la carga | Mismo efecto que «Needs Grading» (D-01), y cero filas aceptadas ya no publica por BR-CARGA-16 |
| AD-362 | La regla llega por un booleano de `ContextoSeccion` con valor por defecto falso | La validación sigue pura y las pruebas que construyen el contexto sin el campo no cambian |
| AD-363 | `_MOTIVOS_DE_NIVEL` del Back y `MOTIVOS_DE_NIVEL` del Front no cambian, y el paso 5 tampoco | Sumar el motivo borraría un aviso verdadero del puntaje (`validacion.py:159-163`), y `queCorregir()` devuelve CORREGIR_SIN_FILAS_ACEPTADAS antes de leer `MOTIVOS_DE_NIVEL` (`ayudas.ts:171` del Front) |
| AD-364 | Un solo texto de «Antes de subir», sin clave nueva en el contrato | Es verdadero con la regla y sin ella, y el tipo de la sección no trae la regla |
| AD-365 | `WHEN 'NO_SE_ADMITE' THEN k.pct_sobre_total` | El porcentaje sobre el total no esconde al estudiante sin nivel de una carga anterior al guion |
| AD-366 | NIVEL_VACIO cuenta en `alumnos_rechazados_por_nota`, sin clave nueva, y la ruta 12 no cambia | La fila tiene código válido y no repetido, la misma definición de J-95 |
| AD-367 | Ningún texto muestra el valor de la regla 3, que solo sale de la lista de pendientes | Hoy ningún valor del trato se muestra y nadie pide una frase nueva |
| AD-368 | Una sola migración V1_20 con las dos restricciones, sin datos, que espera a V1_19 en `develop` y en cada rama de Neon | `outOfOrder = false` en `db/flyway.toml`, y una base en V1_20 no admite después V1_19 |
| AD-369 | El valor se fija en Neon con un guion de `db/datos/` en seco por defecto que comprueba V1_20 y el estado BORRADOR | El comentario de V1_05 solo prohíbe editar un conjunto APROBADO (`db/migration/V1_05__crear_reglas_versionadas.sql:4-5`), así que el guion edita por dato únicamente los conjuntos en BORRADOR y se detiene ante otro estado, y las migraciones de las pruebas siguen en PENDIENTE |
| AD-370 | La implementación va en `feat/023-notas-completas` en los dos repos, con el PR del Front primero | La CI del Back clona la rama del Front con el mismo nombre o `develop` (`.github/workflows/ci.yml:93-99`), y la lección de los PR #121 y #108 |
| AD-380 | CORTE_ROJO en 0,601, sin cambiar `semaforo()` | Con 0,60 el 60,0 % saldría ámbar, porque `semaforo()` da ámbar con un logro mayor o igual que el corte (`abet_carga/resultados.py:90-98`). Con 0,601 la ruta muestra 60,1 % (`app/rutas/resultados.py:231`), la leyenda del Front dice «Ámbar desde 60,1 %» y «Rojo debajo de 60,1 %», y ningún logro redondeado a un decimal cae entre 60,0 y 60,1 |
| AD-381 | La versión conserva el nombre R-2026-BORRADOR | `CONJUNTO_REGLAS` nombra una sola versión para todas las carreras con plan (`app/configuracion.py:162-173`), e Industrial sigue en R-2026-BORRADOR. Otro nombre pide antes un conjunto de Industrial con ese nombre o una variable por carrera, y el cambio de la variable en Vercel en el mismo momento |
| AD-382 | Se aprueba la misma fila y no un conjunto nuevo | Las cargas guardan su `conjunto_reglas_id`, y el R-17 y el R-18 se arman al descargar, así que la carga publicada de 450002 deja de ser provisional sin reemplazo |
| AD-383 | Q11 no cuenta CONVERSION_NIVEL_0_1 | Ningún código lee la conversión y la carrera no la decidió. Definirla con valores propios cambiaría una regla, y dejarla en Q11 detendría `controles_neon.sql` al final de cada migración y de cada humo de Neon |
| AD-371 | Un reemplazo se valida con el conjunto vigente y el mismo archivo no se revalida | Es la conducta de BR-CARGA-19 y de `carga.py:467-473`, que la spec fija con escenarios |

## Fuera de alcance

- La regla fija para todo conjunto (diseño A, C-02).
- Mostrar el valor de la regla 3 con una frase propia en la Constancia, el R-17 o P4 (C-14).
- Cambiar el valor de la regla desde una pantalla o con un conjunto nuevo (C-15). El cambio se hace con el guion de `db/datos/`.
- Aprobar los conjuntos R-2026-BORRADOR, que es de la carrera.
- Cambios en P6, en la ruta 12, en el R-18 y en las cargas ya publicadas (C-32).
