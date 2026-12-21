# Revisión de historias de la spec 027 «Trabajos de los alumnos»

- **Fecha**: 2026-12-18
- **Spec**: `specs/027-trabajos-de-los-alumnos/spec.md`
- **Entrada**: 18 candidatas (C-01 a C-18) y 14 decisiones técnicas (DA-01 a DA-14), escritas antes de la auditoría en `notas_spec027/candidatas.md` y `notas_spec027/decisiones_para_el_critico.md`, fuera del repositorio, con los hechos del código en `notas_spec027/hechos_codigo.md`
- **Salida**: 18 historias (US-362 a US-379), y US-380 con la enmienda del 2026-12-18 (sección «Enmienda del 2026-12-18»)
- **Fuentes**: los informes de las auditorías, copiados en `notas_spec027/revisiones/` (`lentes_necesidad_tamano.md`, `lente_verificabilidad.md`, `critico_arquitectura.md`, `prueba_paquete_api1.md` y `revision_prueba_paquete_opencode.md`), el código de `origin/develop` del Back (bf731ed) y del Front (f044cb9), la propuesta v4 (`notas_evidencias/propuesta.md`) y la prueba técnica `prueba_paquete_027/`

## Método

Tres revisores intentan refutar cada candidata, sin escribir en el repositorio.

- La lente de necesidad y la de solapamiento y tamaño (Claude Sonnet por la API) preguntan si el pedido literal de Claudia o de Jefferson, una decisión de la propuesta v4 o un hecho del sistema exige la candidata, y si repite a otra, mezcla dos objetivos o es demasiado chica o grande. Además agregan las historias que faltan (F-01 a F-04).
- La lente de verificabilidad (Copilot) abre cada archivo y línea citados, busca las semillas de prueba que sirven a cada escenario y marca los escenarios sin resultado comprobable o que contradicen el código sin decirlo.
- El crítico de arquitectura (Claude Opus por la API, esfuerzo alto) juzga DA-01 a DA-14 con SE_SOSTIENE, CAMBIAR o DUDOSA, propone el esquema de las tablas y ordena los riesgos.

Una prueba técnica aparte (Claude Sonnet por la API, revisada por OpenCode con DeepSeek) arma el paquete con archivos inventados y zip.js, para resolver las decisiones DUDOSA que dependían de una medida (DA-05, DA-06 y DA-08). Pasó 33 de 33 comprobaciones, y el líder la abrió en Chromium el 2026-12-18 a las 09:37 con el `.zip` inventado de Blackboard.

Una candidata queda si a lo sumo una lente la marca REFUTADA o MOVER_A_DESPUES. El líder decide los choques entre lentes y entre una lente y el crítico, y deja la razón aquí.

## Hechos que la auditoría corrigió

- `puede_subir()` deja pasar también a la cuenta COORDINADOR con fila en `acceso.docente_seccion` dentro de su alcance (`app/permisos.py:223-230`), así que el escenario «la coordinación recibe 403» de C-01 era falso para la coordinación que dicta. La spec usa una función propia con esa semántica (AD-455).
- Ninguna columna dice con qué regla se validó una carga, y antes de la regla 3 una celda vacía queda como SIN_EVIDENCIA (`abet_carga/validacion.py:310-313`). La definición de evaluado tiene que servir para las dos (F-02, AD-456).
- El R-17 lista a todo alumno con alguna medición, también si todas son SIN_EVIDENCIA (`abet_carga/r17.py:223-231`).
- La migración termina en V1_21 y la V1_22 la reserva la entrega 2 de la spec 025, así que C-11, que decía V1_22, pasa a V1_23 (`db/migration/`, comprobado en `origin/develop` y en las ramas de la 025 y de la 026).
- La cita «AD-54/Q19» de C-14 era errónea. AD-54 de la spec 005 dice que Q19 vuelve solo con una tabla unida a estudiantes, el Q19 vivo controla planes sin reglas (`db/pruebas/pruebas.sql:1479`) y la última consulta es Q26 (`:1529`). El control nuevo es Q27.
- P7 es una lista por curso y no una tabla (`src/pantallas/Avance.tsx:241` y `:328` del Front), así que la «columna Trabajos» de la propuesta pasa a una línea de texto dentro de la lista.
- La ruta 4 ya trae `estado`, `carga_id` y `puede_subir` (`app/rutas/secciones.py:91-108`), así que el botón de la tarjeta no pide un campo nuevo.
- La CI del Back clona la rama del Front con el mismo nombre y, si no existe, `develop` (`.github/workflows/ci.yml:87-97`). El orden de DA-13 se reescribe con esa premisa (AD-468).
- El Back ya versiona `plantillas/R017_logotipo.png` y varios `.xlsx` en `tests/datos_inventados/`, así que el preflight nuevo necesita excepciones (C-15).
- `rubrica.py:48` arma una rúbrica desde `abet.rubrica_nivel`, que no es un archivo que sube el profesor. La pieza «Rúbrica» es otra cosa y se nombra aparte (C-12).

## Veredictos por candidata

| Candidata | Título | Necesidad, solapamiento y tamaño | Verificabilidad | Historia final |
| --- | --- | --- | --- | --- |
| C-01 | Lista de evaluados con su nivel por PI | SOBREVIVE, CORREGIR (guardián, carga anterior a la regla 3, revisión y enmiendas fuera) | CORREGIR, permiso explícito y carga en BORRADOR | US-362, con el guardián de AD-455. La revisión va a US-365 y las enmiendas del contrato a T875 |
| C-02 | Traer archivos sueltos o en un .zip | Sueltos SOBREVIVE, .zip débil, PARTIR | CORREGIR, rechazo seguro y nombre recortado | US-369 (sueltos) y US-370 (.zip). La lente mandaba el .zip a después salvo que se leyera sin zip.js. El líder lo deja, porque zip.js ya entra para el paquete y la prueba técnica lee los .zip de Blackboard, cp437 y ZIP64 |
| C-03 | Indicar de quién es cada archivo | SOBREVIVE, PARTIR | CORREGIR, reglas de códigos múltiples y duplicados | US-371 (asignar) y US-374 (avisos de coherencia), lo primero que se recorta |
| C-04 | Aviso y cuenta de quién falta | SOBREVIVE, SOBREVIVE | SOBREVIVE | US-373, con «nunca dice revisado» y la sección sin evaluados de F-02 |
| C-05 | Descargar el paquete con su índice | SOBREVIVE, PARTIR | CORREGIR, la excepción de códigos del índice y la dependencia | US-375 (índice, con la sección y la carga en cada fila) y US-376 (paquete). «Ningún archivo viaja» queda en US-369 y US-376 |
| C-06 | Recuperar con el índice | SOBREVIVE con reservas, CORREGIR (índice de otra carga) | SOBREVIVE | US-377, último ítem de la semana |
| C-07 | Guardar el avance solo como cuentas | SOBREVIVE débil, CORREGIR (evaluados del cuerpo) | CORREGIR, campos, límites y transacción | US-365. El servidor calcula los evaluados y no los recibe (AD-459) |
| C-08 | Marcar «Subido al Portafolio» | MOVER_A_DESPUES, MOVER_A_DESPUES | CORREGIR, sin escenarios | Fuera. Espera a D-126 |
| C-09 | Avance de la coordinación | SOBREVIVE, CORREGIR (lista y no tabla, estado «Revisar de nuevo») | CORREGIR, claves cerradas sin códigos | US-366 (la ruta 17) y US-367 (P7). El líder parte la ruta de la pantalla, como en la 025 y la 026 |
| C-10 | «Revisar de nuevo» por huella de códigos | CORREGIR, CORREGIR | REFUTADA, la huella no ve niveles cambiados | Sale. Todo reemplazo deja REVISAR_DE_NUEVO (AD-458), dentro de US-366 |
| C-11 | Plantillas en la base | SOBREVIVE el mecanismo, MOVER_A_DESPUES los datos reales, CORREGIR (V1_23, tipos, periodo nuevo) | CORREGIR, esquema y catálogo de tipos | US-364, con la plantilla general y cursos inventados |
| C-12 | La rúbrica como pieza | FUSIONAR en C-11, FUSIONAR en C-11 | CORREGIR, nombrarla aparte de `rubrica.py` | Fila «Rubrica» no obligatoria de la plantilla general (AD-457), hasta D-123 |
| C-13 | Aviso del cierre de Blackboard | MOVER_A_DESPUES | MOVER_A_DESPUES | Fuera. Espera a D-125 |
| C-14 | Ninguna tabla guarda algo por alumno | REFUTADA como historia, FUSIONAR | CORREGIR, Q27 | Q27 de `pruebas.sql`, tarea T866 |
| C-15 | Preflight que rechaza documentos | REFUTADA como historia | CORREGIR, ampliar la lista con excepciones | Tarea T869 (FR-329) |
| C-16 | Archivos grandes | FUSIONAR en C-05b | MOVER_A_DESPUES sin cifra | Escenario de US-369 con el tope de J-212, que la prueba técnica midió |
| C-17 | Del alumno a su trabajo | FUSIONAR en C-05a | CORREGIR, unificar con C-05 | Escenario de US-375 |
| C-18 | La tarjeta lleva a la pantalla | SOBREVIVE, CORREGIR (espera, 409 y error) | SOBREVIVE | US-368, primera historia del Front |

## Historias que faltaban

| ID | Historia | Historia final |
| --- | --- | --- |
| F-01 | Un grupo se reconoce por sus integrantes y da el nombre de los archivos | US-372, con los grupos ordenados por el menor código (AD-462) |
| F-02 | Quién cuenta como evaluado en una carga anterior a la regla 3 | US-363. El escenario de la lente decía que el alumno con nivel en 2 de 3 PI no era evaluado. El líder lo invierte con AD-456, porque su trabajo respalda los dos niveles que tiene, y el índice deja vacío el tercero |
| F-03 | La asignación con el teclado y los avisos leídos | US-378 |
| F-04 | El aviso antes de perder lo asignado | US-379 |

## Veredictos del crítico de arquitectura

| Decisión | Veredicto | Qué tomó la spec |
| --- | --- | --- |
| DA-01 Los archivos nunca salen del navegador | SE_SOSTIENE | Sin cambios. FR-333 y SC-170 |
| DA-02 Ruta de lectura con códigos solo para el profesor asignado | SE_SOSTIENE con cambios | AD-455, la línea del registro sin códigos y la excepción del contrato de AD-467. El no-store ya lo pone el middleware (`app/main.py:104`) |
| DA-03 Revisión con huella del conjunto de evaluados | CAMBIAR | El crítico pedía una huella del vector de códigos y niveles. El líder la quita del todo y ata la revisión a la carga y a la plantilla (AD-458), porque solo ahorraba un clic en un caso raro. La huella con niveles queda fuera de alcance |
| DA-04 Migración con dos tablas | CAMBIAR | AD-457, cuatro tablas inmutables con el esquema del crítico, sin `marca_portafolio` ni `huella_vector`, en V1_23 |
| DA-05 zip.js como dependencia | DUDOSA | Resuelta por la prueba técnica. AD-461, versión 2.25.1 exacta, con `import()` solo en P14 y ADR-016 |
| DA-06 `indice.csv` en UTF-8 con BOM | DUDOSA | AD-463, formato para la máquina con recuperación tolerante, sin `sep=`. El separador queda en J-213 hasta la prueba en Excel |
| DA-07 Nombres fijos del paquete | CAMBIAR | AD-462, grupos por el menor código, sufijo `_2` y extensión en minúsculas |
| DA-08 Recuperar por la huella de cada archivo | DUDOSA | AD-464, SHA-256 sin streaming con el tope de J-212. Nada en `localStorage` |
| DA-09 La escritura recibe solo cuentas | SE_SOSTIENE con cambios | AD-459, el servidor calcula los evaluados y si está completa, y ningún entero pasa de 5000 |
| DA-10 Quién es evaluado | DUDOSA | AD-456. El crítico proponía `evaluados(carga, so)` por SO. El líder deja el SO como filtro opcional y cubre la carga entera, porque el paquete por SO depende de D-126 y una cuenta por SO pediría cuentas por SO en la ruta 33 |
| DA-11 Pantalla aparte desde la tarjeta | SE_SOSTIENE | AD-466. Antes de tocar la tarjeta se mira si la entrega 2 de la 025 o el PR #172 la cambian (T890) |
| DA-12 Rúbrica obligatoria | DUDOSA | `obligatoria` falsa hasta D-123 (AD-457) |
| DA-13 Orden de publicación | CAMBIAR la premisa | AD-468, mismo nombre de rama, merge de `develop` antes de cada PR y el Front con el contrato primero |
| DA-14 Campo de la ruta 17 | SE_SOSTIENE con cambios | AD-465, sin `subido` porque C-08 queda fuera, y con SIN_REVISAR para distinguir «nadie empezó» |

## Riesgos del crítico y cómo quedaron

| Riesgo | Dónde queda |
| --- | --- |
| Guardar el avance mientras se reemplaza la carga | AD-460, con `FOR SHARE`, un reintento y 409 |
| Guardián ambiguo para la coordinación que dicta | AD-455 |
| Huella sin niveles | Sin huella, AD-458 |
| Evaluado por SO y en cargas anteriores a la regla 3 | AD-456 y US-363 |
| Memoria del SHA-256 de un video | J-212 y AD-464 |
| Grupos con otro número entre sesiones | AD-462 y US-372 |
| Choque con la V1_22 de la entrega 2 de la 025 y las listas exactas de permisos | V1_23, y T863 toca `crear_rol_app.sql:226-262` y `tests/test_base_desechable.py:280` |
| Choques con el PR #172 y la entrega 2 en la ruta 17 y el contrato | AD-468 y `notas_evidencias/pendiente_al_fusionar_026.md`, fuera de los repos |
| CSV vuelto a guardar por Excel | AD-463 y US-377 |
| Rúbrica obligatoria | D-123 con `obligatoria` falsa |
| zip.js sin resultado | Resuelto por la prueba técnica (AD-461) |

## Requisitos que la revisión de la prueba técnica deja para el Front

OpenCode revisó la prueba técnica y la dio por correcta, sin bloqueos, con dos observaciones que pasan a tareas del Front.

- `prueba_paquete_027/pagina.js:25-42` no captura los errores de lectura ni de huella, y un DEFLATE dañado o la falta de `crypto.subtle` dejan la página en «Calculando huellas…». P14 los escribe con `Mensaje` y `role="alert"` (US-369 y US-370), y una prueba lo cubre.
- `prueba_paquete_027/prueba_node.mjs:102-144` comprueba el CRC y el tamaño solo en parte, con una condición vacía en la línea 127. Las pruebas de Vitest del Front comprueban el CRC y el tamaño de cada entrada en todos los casos (T896).

## Enmienda del 2026-12-18: la rúbrica que arma el sistema

Claudia León escribió el 2026-12-18 09:46 «A pesar de esta duda, me inclino por la opción (b)», que es la rúbrica de medición armada por el sistema desde el export (D-123). La candidata C-19 y las decisiones DA-15 a DA-18 se escribieron antes de la auditoría en `notas_spec027/candidata_c19_rubrica.md`, fuera del repositorio, y Codex las auditó en solo lectura con las tres lentes y el crítico, con su informe copiado en `notas_spec027/revisiones/`.

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Resultado |
| --- | --- | --- | --- | --- |
| C-19 | SOBREVIVE, porque el índice ya une el código con su trabajo y su nivel y la rúbrica suma la constancia por trabajo sin transcribir la nota | PARTIR, porque la API va a US-362, la plantilla a US-364 y la integración con el índice, el paquete y la recuperación a US-375 a US-377 | CORREGIR, porque el instrumento y su descripción admiten `null` y los pesos, el tipo y la equivalencia de escalas no están en la base | US-380, con las partes en US-362, US-364 y US-375 a US-377, y las celdas vacías en lugar de `null` |

| Decisión | Veredicto | Razón | Cómo quedó |
| --- | --- | --- | --- |
| DA-15 | CAMBIAR | Rompía la lista cerrada de `pi` y podía traer descriptores de un PI homónimo de otra carrera | AD-469, con la lista cerrada de seis claves, los descriptores solo del `pi_id` de la carga y el escenario «Cada PI trae su descripción, su instrumento y sus descriptores de la rúbrica general» |
| DA-16 | CAMBIAR | La lista de partes del .xlsx omitía las relaciones, y zip.js solo escribe el ZIP | AD-470, con las cinco partes y sus relaciones, una sola rúbrica general por paquete y el escenario «Cada libro trae las partes y relaciones de un .xlsx y sus códigos como texto» |
| DA-17 | CAMBIAR | Retirar la pieza «Rubrica» anticipaba el cierre de D-123 | AD-472. Claudia eligió la opción (b) como valor provisional y V1_23 no está aplicada en ninguna base, así que la siembra cambia sin dejar revisiones viejas. Si D-123 vuelve a la opción del profesor, la pieza vuelve como una versión 2 de la plantilla general |
| DA-18 | CAMBIAR | Mezclar las rúbricas derivadas con los originales hacía que la recuperación intentara asignarlas, inflaba las cuentas y podía chocar con una pieza llamada «Rubrica» | AD-471, con la columna `rubricas`, el nombre reservado, el `CHECK` de V1_23 y el rechazo «La arma el sistema al descargar.». La alternativa de Codex emparejaba además la ruta con su SHA-256 en el índice. Se dejó sin huella, porque la recuperación rechaza la rúbrica por su nombre reservado y cada descarga la vuelve a armar desde la ruta 32 y la asignación, así que en el índice ninguna lectura compararía esa huella |

Las decisiones que la base no sostiene quedan abiertas para Claudia como D-128 (criterios con peso) y D-129 (tipo del instrumento), y la rúbrica no las anticipa. D-130 (equivalencia del nivel 1 a 4 con los niveles -1 y 1 a 5) se abrió con la enmienda y se cerró el mismo día a las 10:42, sin preguntarle a Claudia, porque las rúbricas oficiales por estadío SO1 a SO7 y la guía de Ambiental de `main` la fijan. AD-473 une cada nivel con su descriptor, y la auditoría externa del código la coteja con esas fuentes.

D-128 se cerró el mismo 2026-12-18. Claudia León respondió que bastan las rúbricas de cada SO según el estadío asignado, sin criterios ni pesos, así que la rúbrica general del paquete pasa a mostrar la hoja del estadío de cada PI, con sus cuatro niveles, y la Base solo para el PI sin estadío (AD-474). D-129 sigue abierta.

## Enmienda del 2026-12-18 23:37: la plantilla de Cálculo III

Claudia León escribió el 2026-12-18 a las 09:49 «En Cálculo III de Ambiental la evidencia es un paper, y es individual». D-124 ya traía ese dato y «Fuera de alcance» seguía esperando a la coordinación, así que la enmienda no suma historias y resuelve la contradicción con AD-475, una plantilla propia de 450046 en 2026-2 que entra como dato. Codex criticó AD-475 en solo lectura, con su informe copiado en `notas_spec027/revisiones/critico_ad475_codex_2026-12-18.md`.

| Decisión | Veredicto | Razón | Cómo quedó |
| --- | --- | --- | --- |
| AD-475 | SE_SOSTIENE | La pieza cumple los `CHECK` de V1_23 y la ruta 32 ya devuelve la plantilla vigente | AD-475, con la versión 1 y la sola pieza «Paper» |
| Por periodo | SE_SOSTIENE | La respuesta cubre 2026-2, y el par más específico manda sobre la versión (`abet_carga/trabajos.py`, `_ORDEN_DE_LA_PLANTILLA`) | Otro periodo de 450046 vuelve a la general mientras no tenga plantilla propia |
| Guion de datos y no migración | SE_SOSTIENE | V1_23 siembra solo la general, BR-TRABAJOS-03 prevé las propias como datos y `abet_app` solo lee las plantillas | `db/datos/plantilla_trabajos_450046_2026_2.sql`, que corre el dueño desde el Windows |
| Idempotencia | CAMBIAR | Las claves únicas evitan duplicados, pero una versión 1 con otra pieza o una versión 2 frustran el resultado sin aviso | El guion comprueba en la misma transacción la versión, el par y todos los atributos de la única pieza, y lo deshace todo ante cualquier diferencia (T932) |
| Efecto sobre las revisiones (AD-458) | CAMBIAR | La razón dependía de la lectura de las 23:40, y una revisión guardada después con la general pasaría a «Revisar de nuevo» | El guion informa la cuenta, y T933 y T941 exigen 0 en la lectura previa de cada base |
| Modo `ALUMNO`, ruta 33 y «completa» | SE_SOSTIENE | P14 avisa si un archivo individual se liga a varios alumnos, y la ruta 33 deriva «completa» de la cobertura de la pieza obligatoria | Sin cambio |

Codex señaló además tres textos que se contradecían, D-124 con «para todos los cursos», `plan.md` con V1_22 para la entrega 2 de la spec 025 y `plan.md` con Safari sin medir. Los tres quedan con su precisión fechada.
