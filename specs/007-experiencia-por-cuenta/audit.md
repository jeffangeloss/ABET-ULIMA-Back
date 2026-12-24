# Auditoría de la spec 007 · Experiencia por cuenta

Corridas del 2026-12-23 (Lima) para ABET-16. La primera responde al handoff `msg_96dd3b3158eb` y el cierre al handoff `msg_b3e59da13eb6`, ambos de Gerente ABET.

| Repositorio | SHA de `origin/develop` usado como evidencia |
| --- | --- |
| Back | [`2d6f67be794c8adea9871ed8ca3c457b4fd5a6b7`](https://github.com/jeffangeloss/ABET-ULIMA-Back/tree/2d6f67be794c8adea9871ed8ca3c457b4fd5a6b7) |
| Front, corrida inicial | [`eb395219405081b67d0221d2d88b4c678de7681a`](https://github.com/jeffangeloss/ABET-ULIMA-Front/tree/eb395219405081b67d0221d2d88b4c678de7681a) |
| Front, cierre tras el PR #203 | [`d76693c4e195efb71a77a9962a46993c5aee8f01`](https://github.com/jeffangeloss/ABET-ULIMA-Front/tree/d76693c4e195efb71a77a9962a46993c5aee8f01) |

La auditoría sigue las ocho historias de la [spec 007](spec.md), desde el siguiente paso del profesor en P2 hasta el seguimiento de la coordinación en P7. Usa los cinco archivos de aceptación, la [matriz de cumplimiento](../008-ciclo-quimica-industrial/cumplimiento.md#escenarios) y las aserciones de las pruebas en los commits de la tabla.

## Resultado por historia

| Historia | Alcance | Cubiertos | Sin prueba | Con prueba, no verificados |
| --- | --- | ---: | ---: | ---: |
| US-59 | Siguiente paso en P2 | 6 | 0 | 0 |
| US-60 | Preparación del export en P3 y encabezados del lector | 5 | 0 | 0 |
| US-61 | Qué corregir en P4 | 4 | 0 | 0 |
| US-62 | R-17 y reemplazos en P3 y P4 | 4 | 0 | 0 |
| US-63 | Rótulos y menú por cuenta | 4 | 0 | 0 |
| US-64 | Etapas y acceso en la ruta 17 | 4 | 0 | 0 |
| US-65 | Avance del registro en P7 | 5 | 0 | 0 |
| US-66 | Correos de los profesores en P7 | 0 | 3 | 0 |
| **Total** | | **32** | **3** | **0** |

Cada escenario de Gherkin ocupa una fila, aun si tiene varios ejemplos o pruebas. **Cubierto** exige que las pruebas citadas hayan pasado para el comportamiento vigente. **Sin prueba** incluye las declaraciones vacías como `it.todo`. **Con prueba, no verificado** se reserva para una prueba ejecutable sin resultado aprobatorio en esta corrida. Los tres escenarios sin prueba quedan no verificados y se cuentan solo en «Sin prueba».

El analizador leyó 35 escenarios y 72 casos de Gherkin, con 50 en la etapa A y 22 en la B. Los 72 casos cuentan cada fila de ejemplos por separado. La cifra histórica de 70 de `spec.md` y T013 antecede al esquema vigente de llegada de US-65. Las cifras de pytest y Vitest abarcan también pruebas complementarias de sus módulos.

## Escenarios

Las filas citan las funciones de pytest-bdd y los títulos declarados en Vitest. Los marcadores como `$rol` y `%s` identifican pruebas parametrizadas.

| Historia | Archivo Gherkin | Escenario | Prueba exacta | Resultado |
| --- | --- | --- | --- | --- |
| US-59 | [`siguiente_paso.feature`](aceptacion/siguiente_paso.feature) | La línea de lo que falta sale del estado de la sección | `Vitest tests/pantallas/MisSecciones.test.tsx` › la sección $caso conserva su texto y dice debajo lo que falta | Cubierto. |
| US-59 | [`siguiente_paso.feature`](aceptacion/siguiente_paso.feature) | El botón de la fila anuncia lo que falta y, desactivado, su motivo | `Vitest tests/pantallas/MisSecciones.test.tsx` › el botón anuncia el siguiente paso de su propia sección o el motivo de su desactivación | Cubierto. |
| US-59 | [`siguiente_paso.feature`](aceptacion/siguiente_paso.feature) | «Ver por qué se rechazó» abre P4 de la carga rechazada más reciente | `Vitest tests/pantallas/MisSecciones.test.tsx` › abre P4 de la primera rechazada de esa sección en el orden de la ruta 8 | Cubierto. |
| US-59 | [`siguiente_paso.feature`](aceptacion/siguiente_paso.feature) | Si la ruta 8 falla, P2 sigue con la ruta 4 y no muestra error | `Vitest tests/pantallas/MisSecciones.test.tsx` › conserva las secciones y permite subir si la ruta 8 da 500 | Cubierto. |
| US-59 | [`siguiente_paso.feature`](aceptacion/siguiente_paso.feature) | Sin secciones asignadas, P2 dice a quién acudir y no pide la ruta 8 | `Vitest tests/pantallas/MisSecciones.test.tsx` › sin secciones muestra un texto y no una lista vacía | Cubierto con la enmienda de la 019. La prueba espera ambas peticiones y ninguna lista. |
| US-59 | [`siguiente_paso.feature`](aceptacion/siguiente_paso.feature) | La coordinación no recibe las líneas del profesor | `Vitest tests/pantallas/MisSecciones.test.tsx` › el coordinador no ve Subir export, ve Ver resultado y P2 ya no ofrece Descargar R-17 | Cubierto. |
| US-60 | [`antes_de_subir.feature`](aceptacion/antes_de_subir.feature) | P3 lista antes del campo de archivo lo que el profesor debe tener listo | `Vitest tests/pantallas/SubirExport.test.tsx` › US-60: en $modo, Antes de subir presenta las seis líneas en orden antes del campo de archivo | Cubierto con el texto actualizado de P3. |
| US-60 | [`antes_de_subir.feature`](aceptacion/antes_de_subir.feature) | La primera línea nombra los PI de la sección elegida | `Vitest tests/pantallas/SubirExport.test.tsx` › US-60: la primera línea usa los PI de la sección y dice $nombres | Cubierto. |
| US-60 | [`antes_de_subir.feature`](aceptacion/antes_de_subir.feature) | El apartado sale solo del plan y no lee el archivo | `Vitest tests/pantallas/SubirExport.test.tsx` › US-60: elegir un archivo conserva el apartado del plan y no envía peticiones hasta Subir | Cubierto. |
| US-60 | [`antes_de_subir.feature`](aceptacion/antes_de_subir.feature) | El modo reemplazo muestra el mismo apartado | `Vitest tests/pantallas/SubirExport.test.tsx` › US-60: en $modo, Antes de subir presenta las seis líneas en orden antes del campo de archivo | Cubierto con el texto actualizado de P3. |
| US-60 | [`antes_de_subir.feature`](aceptacion/antes_de_subir.feature) | El lector de exports reconoce el nombre que propone P3 y no el que lleva guiones | `pytest-bdd tests/aceptacion/pasos/test_experiencia_por_cuenta_feature.py::test_el_lector_reconoce_el_nombre_que_propone_p3` | Cubierto. |
| US-61 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | Cada motivo de rechazo de toda la carga trae su forma de corregir | `Vitest tests/pantallas/ResultadoCarga.test.tsx` › la tabla de J-43 tiene un consejo para cada uno de los siete motivos RECHAZA_CARGA del contrato<br>`Vitest tests/pantallas/ResultadoCarga.test.tsx` › %s con %s conserva el mensaje de la API, muestra debajo qué corregir y los conteos | Cubierto en sus ocho ejemplos, con el rótulo de Username de la spec 016. |
| US-61 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | Si ninguna fila se acepta, P4 remite a la tabla de rechazos y conserva los conteos | `Vitest tests/pantallas/ResultadoCarga.test.tsx` › sin filas aceptadas muestra el mensaje de la API junto con la tabla de rechazos | Cubierto con el texto neutro vigente. |
| US-61 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | Un motivo que el Front no conoce muestra solo el mensaje de la API | `Vitest tests/pantallas/ResultadoCarga.test.tsx` › un motivo que el Front no conoce muestra solo el mensaje de la API, también con PI | Cubierto. |
| US-61 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | Una carga publicada sin rechazos ni avisos no muestra «Qué corregir» | `Vitest tests/pantallas/ResultadoCarga.test.tsx` › una carga publicada sin rechazos ni avisos no muestra «Qué corregir» | Cubierto. |
| US-62 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | Una carga sin R-17 lo dice sin afirmar nada sobre la sección | `Vitest tests/pantallas/ResultadoCarga.test.tsx` › la carga 12 %s sin sucesora lo dice sin afirmar nada sobre la sección | Cubierto. |
| US-62 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | Un reemplazo rechazado no dice que la sección quedó sin carga publicada | `Vitest tests/App.test.tsx` › US-62 muestra el resultado del reemplazo rechazado de la carga 7 sin afirmar que la sección perdió su publicación | Cubierto. |
| US-62 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | Una carga reemplazada con sucesora conocida conserva su texto de hoy | `Vitest tests/pantallas/ResultadoCarga.test.tsx` › una carga REEMPLAZADA nombra a su sucesora como la publicada y no ofrece el R-17 | Cubierto. |
| US-62 | [`que_corregir.feature`](aceptacion/que_corregir.feature) | P3 en modo reemplazo dice que la carga publicada no se pierde | `Vitest tests/pantallas/SubirExport.test.tsx` › en modo reemplazo dice qué carga reemplaza y envía reemplaza desde la primera subida<br>`Vitest tests/App.test.tsx` › «Reemplazar carga» de P5 abre P3 en modo reemplazo y la primera subida manda reemplaza | Cubierto. |
| US-63 | [`rotulos_por_cuenta.feature`](aceptacion/rotulos_por_cuenta.feature) | La cabecera nombra lo que ve cada cuenta | `Vitest tests/App.test.tsx` › con el rol $usuario.rol la cabecera dice «$secciones», «Cargas» y «$logros», y P2 lleva el título de su botón | Cubierto. |
| US-63 | [`rotulos_por_cuenta.feature`](aceptacion/rotulos_por_cuenta.feature) | Una lista vacía se explica según la cuenta | `Vitest tests/pantallas/MisSecciones.test.tsx` › sin secciones muestra un texto y no una lista vacía<br>`Vitest tests/pantallas/MisSecciones.test.tsx` › al coordinador sin secciones le habla de la carrera, sin la línea del profesor ni la ruta 8<br>`Vitest tests/pantallas/Cargas.test.tsx` › sin secciones dice que no tiene secciones asignadas<br>`Vitest tests/pantallas/Cargas.test.tsx` › al coordinador sin secciones le dice que la carrera no tiene secciones<br>`Vitest tests/pantallas/MisLogros.test.tsx` › con el rol $usuario.rol espera con «$espera» y sin secciones dice «$vacia» | Cubierto. |
| US-63 | [`rotulos_por_cuenta.feature`](aceptacion/rotulos_por_cuenta.feature) | El aviso de espera de P6 habla de la cuenta que lo lee | `Vitest tests/pantallas/MisLogros.test.tsx` › con el rol $usuario.rol espera con «$espera» y sin secciones dice «$vacia» | Cubierto. |
| US-63 | [`rotulos_por_cuenta.feature`](aceptacion/rotulos_por_cuenta.feature) | El menú marca la pantalla actual | `Vitest tests/App.test.tsx` › US-63 marca solo la pantalla abierta en el menú del profesor, incluso al entrar y salir de P3 y P4<br>`Vitest tests/pantallas/Avance.test.tsx` › El menú marca la pantalla actual (P7 «Avance del registro») | Cubierto. |
| US-64 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | La ruta 17 da la etapa de cada sección en el orden de asignatura y número | `pytest-bdd tests/aceptacion/pasos/test_avance_feature.py::test_la_ruta_17_da_la_etapa_de_cada_seccion` | Cubierto. |
| US-64 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | La precedencia de J-48 decide la etapa de cada sección | `pytest-bdd tests/aceptacion/pasos/test_avance_feature.py::test_la_precedencia_de_j_48_decide_la_etapa` | Cubierto en sus siete ejemplos, incluido el cambio de la spec 016. |
| US-64 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | Solo la coordinación lee el avance, en el orden 401, 403 y 422 | `pytest-bdd tests/aceptacion/pasos/test_avance_feature.py::test_solo_la_coordinacion_lee_el_avance` | Cubierto. |
| US-64 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | Sin periodo, la ruta 17 usa el periodo vigente | `pytest-bdd tests/aceptacion/pasos/test_avance_feature.py::test_sin_periodo_la_ruta_17_usa_el_vigente` | Cubierto. |
| US-65 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | P7 muestra el avance con texto, agrupado por asignatura | `Vitest tests/pantallas/Avance.test.tsx` › P7 muestra el avance con texto, agrupado por asignatura<br>`Vitest tests/spec008/avance_del_curso.test.tsx` › Desde P7 la coordinación abre la carga publicada de una sección | Cubierto con el texto vigente de la spec 020. |
| US-65 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | El filtro deja solo las secciones que faltan | `Vitest tests/pantallas/Avance.test.tsx` › El filtro deja solo las secciones que faltan | Cubierto. |
| US-65 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | Cada cuenta entra a su página | `Vitest tests/pantallas/Avance.test.tsx` › Cada cuenta entra a su página ($rol)<br>`Vitest tests/spec025/llegada_por_cuenta.test.tsx` › La coordinación que no dicta llega a Mi siguiente paso desde la entrega 2 | Cubierto con el destino vigente de la spec 025, P13 para los cuatro ejemplos. |
| US-65 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | Atrás desde P4 abierta con «Ver resultado» vuelve a P7 | `Vitest tests/pantallas/Avance.test.tsx` › Atrás desde P4 abierta con «Ver resultado» vuelve a P7 | Cubierto. Comprueba el retorno a P7, una nueva lectura de la ruta 17 y la recarga de P7. |
| US-65 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | P7 sin secciones lo dice con el texto de la carrera | `Vitest tests/pantallas/Avance.test.tsx` › P7 sin secciones lo dice con el texto de la carrera | Cubierto. |
| US-66 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | La ruta 17 trae solo los correos de los profesores activos de las secciones que faltan | Ninguna | Sin prueba. No verificado. Pendiente de D-47 y D-51. |
| US-66 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | P7 muestra los correos en las filas que faltan y los copia sin repetirlos | Ninguna | Sin prueba. No verificado. Pendiente de D-47 y D-51. |
| US-66 | [`avance_del_registro.feature`](aceptacion/avance_del_registro.feature) | Sin portapapeles, los correos quedan seleccionables y no se guardan | Ninguna | Sin prueba. No verificado. Pendiente de D-47 y D-51. |

## Cambios de contrato aplicados en la auditoría

- **US-59.** La spec 019 (US-191) hace que P2 del profesor pida juntas las rutas 4 y 8. Si la ruta 4 devuelve una lista vacía, P2 conserva los dos textos e ignora la respuesta de la 8. El título de Gherkin sigue siendo el histórico y su nota retira el paso que prohibía la petición. Esta referencia procede de la enmienda ya incorporada en la 007. [Escenario de US-59](aceptacion/siguiente_paso.feature#L75-L92).
- **US-60.** La spec 013 (US-118) amplía las instrucciones de P3 con la sintaxis exacta, el tipo puntos y la regla de la celda vacía. La spec 020 (G1-146, G1-147 y G1-150) ajusta el texto y glosa el PI. La spec 023 (FR-196 y J-179) incorpora la regla de la celda sin nivel. Después, D-06 de la spec 001, resuelta el 2026-12-14, impide publicar cualquier export con un nivel fuera de escala, incluido 0. La spec 016 reconoce «Nombre de usuario» como equivalente de Username, aclaración que el Front añade a P3 y al consejo de P4 para `COLUMNA_CODIGO_AUSENTE`. [Spec 013](../013-prueba-ambiental-2026-2/spec.md#us-118-gu%C3%ADa-del-profesor-de-ambiental-priority-p2), [spec 020](../020-textos-sin-ia/textos.md), [spec 023](../023-notas-completas/spec.md), [D-06](../001-mvp-carga-r17/audit.md), [spec 016](../016-r18-y-doble-rol/spec.md), [Front d867007](https://github.com/jeffangeloss/ABET-ULIMA-Front/commit/d867007).
- **US-61.** La spec 008 (US-77, FR-012 y FR-019) retira la obligación de omitir «Qué corregir» en toda carga publicada. P4 puede aconsejar si hay rechazos de fila y el escenario de US-61 queda acotado a una carga publicada sin rechazos ni avisos. Para una carga sin filas aceptadas, la 008 retira la referencia a corregir en Blackboard. La 013 generaliza de nuevo el consejo y G1-165 de la 020 fija el texto que hoy comprueba Vitest. [Gherkin de US-61](aceptacion/que_corregir.feature), [spec 008](../008-ciclo-quimica-industrial/spec.md), [Front, sección 12.3](https://github.com/jeffangeloss/ABET-ULIMA-Front/blob/eb395219405081b67d0221d2d88b4c678de7681a/docs/01-arquitectura/frontend.md#123-qu%C3%A9-corregir-en-una-carga-con-filas-rechazadas-us-77), [G1-165](../020-textos-sin-ia/textos.md).
- **US-63.** La spec 020 (N-01 y J-158) desarrolla «Student Outcome (SO)» en el título de P6 y conserva «Ver mis logros por SO» en el menú. [Escenario del menú](aceptacion/rotulos_por_cuenta.feature#L62-L84).
- **US-64 y US-65.** La spec 008 (J-57 y US-79) construye la etapa B con alcance por carrera o curso, periodo elegido y rótulo por alcance. Con la spec 016 (J-51 ligera), la coordinación activa con asignación docente dentro de su alcance cuenta como docente para la etapa de la sección. La prueba de claves de la ruta 17 incluye las extensiones posteriores `r17` (012 y 025), `so` (024) y `trabajos` (027). [Reglas de avance](../features/avance/avance.spec.md), [spec 008](../008-ciclo-quimica-industrial/spec.md).
- **US-65.** La spec 020 (G2-146 y G2-160) añade «de Blackboard» al aviso sin plan y cambia «Ver la carga» a «Ver resultado». El cambio también alcanza el título del escenario de Atrás. La 025 (FR-291 y FR-353) sustituye los destinos iniciales de J-46 por P13 `#/siguiente`. La entrega 1 cambia la llegada del profesor y de la coordinación que dicta. La entrega 2 incluye a toda cuenta COORDINADOR. P2 y P7 siguen accesibles desde el menú según el rol. [Textos de la 020](../020-textos-sin-ia/textos.md), [spec 025](../025-mi-siguiente-paso/spec.md).
- **US-66.** La spec 008 mantiene el campo `profesores` pendiente de D-47 en Ambiental y D-51 en Industrial. La prueba de agrupación de P7 comprueba la ausencia de correos. Los tres escenarios de exposición, copia y alternativa al portapapeles quedan sin una prueba propia. [BR-AVANCE-05](../features/avance/avance.spec.md#br-avance-05-los-correos-de-los-profesores-esperan-a-d-47-y-a-d-51), [spec 008](../008-ciclo-quimica-industrial/spec.md#decisiones-abiertas).

## Corridas del 2026-12-23

Para el cierre, `FRONT` apunta a una copia aislada de solo lectura del código y las pruebas, extraída con `git archive d76693c4e195efb71a77a9962a46993c5aee8f01`. La repetición usa el mismo SHA de Back y el SHA de fusión del [PR Front #203](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/203). `PG_BIN` apunta a los binarios locales de PostgreSQL 18. La fixture de pytest levanta y retira su clúster mediante `tests/cluster_desechable.py`, con datos inventados, socket propio y puerto 54329.

```sh
# Back
env -u CI -u GITHUB_ACTIONS -u DATABASE_URL -u PGHOST -u PGPORT -u PGUSER \
  -u PGDATABASE -u PGSERVICE -u PYTEST_ADDOPTS PG_BIN="$PG_BIN" ABET_FRONT_RAIZ="$FRONT" \
  uv run --frozen --no-build pytest -q -p no:cacheprovider --junitxml="$FRONT/pytest.xml" \
  tests/test_api_avance.py \
  tests/aceptacion/pasos/test_experiencia_por_cuenta_feature.py \
  tests/aceptacion/pasos/test_avance_feature.py \
  tests/aceptacion/pasos/test_lectura_gherkin_es.py::test_la_spec_007_trae_35_escenarios_con_72_casos_y_29_van_a_vitest

# Front, dentro de $FRONT
npm ci --no-audit --no-fund
npm test -- --reporter=default --reporter=json --outputFile.json=vitest.json \
  tests/App.test.tsx \
  tests/pantallas/{MisSecciones,SubirExport,ResultadoCarga,Cargas,MisLogros,Avance}.test.tsx \
  tests/spec005/navegacion.test.tsx tests/spec008/avance_del_curso.test.tsx \
  tests/spec025/llegada_por_cuenta.test.tsx

# Back, con los resultados de las dos corridas
ABET_FRONT_RAIZ="$FRONT" uv run --frozen --no-build python scripts/matriz_cumplimiento.py \
  --front "$FRONT" --comprobar --vitest "$FRONT/vitest.json" --junit "$FRONT/pytest.xml" \
  --informe "$FRONT/informe-cierre.md"
```

| Corrida | Resultado |
| --- | --- |
| Back, lector, ruta 17 y estructura Gherkin | 38 aprobadas en 10,73 s. Incluye los tres ejemplos del lector y el ensayo de SC-005 con 60 secciones. |
| Front, suites citadas | 198 aprobadas en 10 archivos. El caso de Atrás pasa. Vitest conserva avisos de React sobre `act(...)` en `App.test.tsx` y `ResultadoCarga.test.tsx`. |
| Matriz de las specs 007 y 008 | `--comprobar` termina con código 0. Reporta 32 historias, 242 escenarios, 185 reglas, 9 escenarios pendientes con motivo y 0 huecos según su clasificación. Avisa que la razón histórica de US-65 sobra porque el escenario ya tiene prueba. Los tres casos sin prueba de esta auditoría constan como pendientes por decisión en la matriz. |

La corrida inicial da 37 aprobadas de Back más 1 del analizador, y 197 aprobadas y 1 `todo` de Front sobre `eb39521`. La matriz de esa corrida registra 10 pendientes con motivo.

## Pendientes y cierre de T060

- **US-66.** T034 y T046 quedan sujetas a D-47 y D-51. Los tres escenarios siguen sin prueba.
- **Verificaciones fuera de la tabla.** El humo de T052 y T053 y los criterios de revisión integral SC-002, SC-006 y SC-007 quedan no verificados en esta corrida. Las suites dirigidas dan evidencia de SC-003, de la ausencia de correos y del filtro sin almacenamiento persistente en SC-004 y del límite de SC-005. SC-001 conserva los tres escenarios sin prueba. Las corridas históricas de T050 y T051 constan en la [auditoría de la 008](../008-ciclo-quimica-industrial/audit.md#suites-completas-t050-y-t051).
- **Cierre de T060.** El [PR Front #203](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/203) aporta la prueba de Atrás y deja constancia de la verificación en la memoria y el registro de cambios del Front. Los dos archivos ya documentaban los cambios visibles de las etapas A y B. La repetición confirma las tres aserciones del regreso a P7 y completa el cruce documental de T060. [MEMORIA de Front](https://github.com/jeffangeloss/ABET-ULIMA-Front/blob/d76693c4e195efb71a77a9962a46993c5aee8f01/MEMORIA.md), [CHANGELOG de Front](https://github.com/jeffangeloss/ABET-ULIMA-Front/blob/d76693c4e195efb71a77a9962a46993c5aee8f01/CHANGELOG.md).
