# Revisión de la spec 028 «Avisos y mensajes»

- **Fecha**: 2026-12-23
- **Entrada**: el pedido literal de Jefferson y el alcance común de ABET-17 y ABET-18 propuesto por el Gerente ABET
- **Salida**: 15 historias, US-384 a US-391 en la entrega 1 y US-392 a US-398 en la entrega 2
- **Contra qué se lee**: `develop` del Back en `2d6f67b`, `origin/develop` del Front y las specs 007, 022, 025 y 026 con sus reglas vivas

## Método y su límite

La hace el mismo autor de la spec, porque el encargo no admite subagentes. Aplica las tres lentes del repositorio (necesidad, solapamiento y tamaño, verificabilidad) y la crítica de arquitectura, pero **no es una revisión independiente**. La independiente la hace después Backend ABET, y su resultado está en la sección «Revisión de Backend ABET».

## Contradicciones con las reglas vigentes

| N.º | Lo que pide el alcance | Regla que choca | Cómo queda |
| --- | --- | --- | --- |
| 1 | Una campana con contador, con los avisos de estado y los guardados | FR-289 de la 025. El menú ya cuenta los documentos pendientes | La campana cuenta solo novedades y el panel lista todo (J-218). **Cambia el alcance** |
| 2 | Los avisos de estado salen con la misma regla de «Mi siguiente paso» | AD-415 de la 025. El Back no distingue los pasos 2 y 3 | Los calcula el Front con la función de P13 (AD-494) |
| 3 | El aviso cambia de tono con la fecha | FR-282 y SC-158 de la 025. P13 no lleva fechas ni plazos | Segunda versión. La fecha y el recordatorio van también en P13, con la enmienda fechada de las dos reglas (`spec.md`, «Decisiones que esta spec cierra o enmienda»). Lo decide el Gerente ABET |
| 4 | Recordar a las secciones con pasos pendientes | BR-MEJORA-05 y FR-274 de la 025. La coordinación no sabe que hay un borrador con cambios sin declarar | Ese caso no cuenta como pendiente y responde lo mismo que una sección lista. **Acota el alcance** |
| 5 | Lo mismo, con el paso de descargar | FR-274 y la ruta 17. `descargado` es de la cuenta de la sesión | La descarga no cuenta como pendiente |
| 6 | Un botón por aviso | FR-284 y FR-350 de la 025. Dos botones de P13 no empiezan con las mismas cuatro palabras | Los del panel son secundarios, llevan su documento en el nombre accesible y tienen una excepción escrita (FR-369) |
| 7 | El envío desde P7 | BR-AVANCE-04 y 05 y D-47 de la 007. La ruta 17 no trae nombres ni correos | La lectura va en la ruta 36, con números y sin nombres |
| 8 | «La coordinación de ese curso» | BR-ACCESO-27 de la 022. El Director tiene alcance de carrera y pasa por `puede_ver_avance()` | Las rutas nuevas usan `puede_analizar_curso()` o la función propia del chat (AD-505) |
| 9 | El nombre del profesor si el sistema ya lo muestra | BR-RESULTADOS-18 y AD-437 de la 026. Los nombres salen solo en la ruta 28, y solo a la coordinación | Cambio fechado de la regla en T981 (J-224). El docente no ve el nombre de la coordinación |
| 10 | La lista de conversaciones por docente | BR-RESULTADOS-18. Las respuestas no traen identificadores de cuenta | Excepción acotada a la coordinación, porque una sección compartida no distingue a sus docentes (AD-500) |
| 11 | Consulta periódica «porque el Back corre en funciones de Vercel» | Ninguna regla. La premisa es más amplia que el hecho, porque esas funciones admiten hoy conexiones abiertas | La consulta periódica se mantiene por otra razón, la falta de un canal común entre instancias (AD-502) |

Las reglas de la 022 sobre quién escribe el análisis del curso, y las de la 026 sobre qué ve cada cuenta en P8 a P10, no cambian con esta spec.

## Lentes por historia

| Historia | Necesidad | Solapamiento y tamaño | Verificabilidad | Resultado |
| --- | --- | --- | --- | --- |
| US-384 | Alcance, entrega 1 | No repite el conteo del menú | Ruta 34 simulada y humo | SOBREVIVE |
| US-385 | Alcance, entrega 1 | Reusa P13 sin regla nueva | Comparación con los casos de `tests/spec025` | SOBREVIVE |
| US-386 | Pedido de Jefferson y US-66 de la 007 | Separada de P7 | Mundo de `mundo_022` con tres estados | CORREGIR, sin los cambios sin declarar ni la opción «todas» del pedido |
| US-387 | Alcance, «si se leyó» | Mitad del docente de US-386 | Rutas 34 y 35 | SOBREVIVE |
| US-388 | Alcance, «desde P7» | Mitad de la coordinación | Vitest y ruta 36 | SOBREVIVE |
| US-389 | Alcance, entrega 1 | Solo fijar | Reloj de Lima fijado en la prueba | SOBREVIVE, P2 |
| US-390 | Alcance, entrega 1 | Solo mostrar | Cuatro días de borde | SOBREVIVE, P2 |
| US-391 | AGENTS.md, regla 6 | Transversal | Claves cerradas, 42501 y Q29 | SOBREVIVE |
| US-392 | Alcance, entrega 2 | Solo leer | Todos los 403 | SOBREVIVE |
| US-393 | Pedido de Jefferson | Solo enviar | Texto con código inventado | SOBREVIVE |
| US-394 | Alcance, entrega 2 | Una pantalla | Vitest y humo | SOBREVIVE |
| US-395 | Alcance, «fija el intervalo» | PARTIR de US-394 por su costo | Reloj simulado | SOBREVIVE, P2 |
| US-396 | Alcance, «suman en la misma campana» | Une las dos entregas | Rutas 34 y 42 | SOBREVIVE |
| US-397 | Alcance, «qué pasa si cambia» | Solo cambios de persona | Filas de alcance y de docente cambiadas en la prueba | SOBREVIVE |
| US-398 | Alcance, conservación | No decide el plazo | Respaldo de una base inventada y Q30 | SOBREVIVE |

Pasan a después el correo (entrega 3), el borrado por antigüedad (D-131) y la lectura de periodos anteriores desde P15.

## Decisiones más dudosas

| Decisión | Veredicto | Razón y alternativa |
| --- | --- | --- |
| J-218, la campana cuenta solo novedades | DUDOSA | Un profesor con pasos pendientes y sin recordatorios ve la campana sin número. La alternativa es la suma, con dos cifras distintas en la cabecera |
| J-223, la coordinación nueva hereda el hilo | DUDOSA | Da continuidad al curso y expone lo escrito a otra persona. La alternativa es empezar de cero con cada coordinación |
| AD-500, el identificador de cuenta en la ruta 39 | DUDOSA | Es la salida más corta. La alternativa es un identificador al azar por conversación, que pide crearlas todas antes |
| AD-499, mensajes en `acceso` | SE_SOSTIENE | El guion de respaldo ya sabe dejar sin datos las tablas de ese esquema |
| AD-502, consulta periódica | SE_SOSTIENE | El costo es estimado y T989 lo mide antes de publicar |

## Lo que no se comprobó

- El plan de Neon y el consumo real de las dos cuentas.
- La maqueta de UX/UI ABET con un lector de pantalla y con docentes. Jefferson la aprueba el 2026-12-24.
- El comportamiento de `pg_dump` con las tablas nuevas, que prueba T986.

## Revisión de Backend ABET

- **Fecha**: 2026-12-23, sobre el commit `9abc30e`. 8 bloqueos, 16 correcciones y 3 menores.
- **Cómo se atiende**: cada hallazgo se comprueba contra el código antes de aceptarlo. Las decisiones del Gerente ABET se citan como tales. «En parte» quiere decir que una porción se rechaza, con su razón más abajo.

| Hallazgo | Estado | Dónde queda |
| --- | --- | --- |
| B01, fecha y recordatorio en P13 | Corregido, decisión del Gerente | FR-367 a FR-370, SC-180, SC-182, AD-508, enmiendas de FR-282 y SC-158, `panel_con_los_pasos`, `recibir_recordatorio`, `tono_por_fecha`, T962, T971 y T974 |
| B02, una sola política de papeles | Corregido, decisión del Gerente | «Quién puede qué» de `plan.md`, AD-505, y un escenario con la fila docente fuera del alcance en cada entrega |
| B03, conversación nueva, histórica y ajena | Corregido | FR-374, FR-375, `leer_la_conversacion` y `cambio_de_personas` |
| B04, cambio de asignación simultáneo | En parte, decisión del Gerente | AD-507, FR-362 y «Cómo se escribe sin choques». Se rechaza coordinar bloqueos |
| B05, clave de envío y cupo | Corregido, decisión del Gerente | FR-376, FR-378, AD-501 y `enviar_mensaje` |
| B06, promesa de privacidad | Corregido, decisión del Gerente | FR-377, SC-181, D-131, «Qué texto se acepta» y Riesgos de `plan.md` |
| B07, respaldo anterior | En parte, decisión del Gerente | FR-384, T978, T986, un escenario en `privacidad_de_los_avisos` y el punto 4 de la publicación. Se rechaza el control en el flujo |
| B08, guardas de construcción | Corregido | «Permisos» y «Controles» de `plan.md`, T964 y T983 |
| C01, pendiente, destinatario y enviable | Corregido | AD-496, FR-355, FR-358, FR-371, `enviar_recordatorio` y `recordar_desde_p7` |
| C02, envío único y completo | Corregido quitando | Sin las columnas de día y de motivo y sin la opción «todas». FR-359, FR-360, AD-497 y `enviar_recordatorio` |
| C03, acuerdo entre las rutas 34 y 35 | Corregido | FR-356, FR-357 y `recibir_recordatorio` |
| C04, alcance y orden de las fechas | Corregido quitando | Una fila por carrera y periodo, sin historial, desde la respuesta a D-132 del 2026-12-24. FR-356, FR-361, AD-498 y `fijar_fecha_limite` |
| C05, orden de los errores | En parte | FR-364, SC-179 y «Rutas y errores». Se rechaza lo del arnés |
| C06, claves e índices | Corregido | «Tablas nuevas» de `plan.md` |
| C07, primera escritura, cursor e historial | Corregido, decisión del Gerente | FR-375, FR-381, AD-501, «Cómo se escribe sin choques», `leer_la_conversacion`, `enviar_mensaje` y `pantalla_mensajes` |
| C08, lectura que no retrocede y herencia | Corregido, decisión del Gerente | FR-379, J-223, la clave foránea compuesta, `mensajes_sin_leer` y `cambio_de_personas`. La herencia usa `asignado_en` de V1_14, sin escribir nada al cambiar la coordinación |
| C09, identificadores en la campana | Corregido quitando | La ruta 34 da solo `conversaciones_sin_leer`. FR-379 y AD-500 |
| C10, conteos y registros | En parte | FR-358, FR-377, R28-004 y Riesgos. Se rechaza la contradicción señalada |
| C11, paridad del filtro | Corregido | «Qué texto se acepta» de `plan.md`, FR-376 y `enviar_mensaje` |
| C12, controles e historia | En parte, decisión del Gerente | FR-365, «Controles» de `plan.md`, `privacidad_de_los_avisos` y `conservacion_de_mensajes`. Se rechaza guardar pertenencias pasadas |
| C13, presupuesto de la consulta | Corregido, decisión del Gerente | J-222, FR-382, SC-184, «Costo» de `plan.md` y T989 |
| C14, campana y revocación en P15 | Corregido | FR-367, FR-381, `consulta_periodica`, `pantalla_mensajes`, `mensajes_sin_leer` y `campana_en_la_cabecera` |
| C15, publicación y restauración | Corregido | «Restricciones y orden de publicación», Riesgos y T986 |
| C16, orden del panel y de P13 | Corregido quitando | El panel ya no sube los recordados. FR-368, SC-180 y `panel_con_los_pasos` |
| M01, textos de lectura | Corregido | R28-008 a R28-010 y `recordar_desde_p7` |
| M02, docente sin nombre | Corregido | R28-016 y `pantalla_mensajes` |
| M03, ejemplos que faltan | En parte | `campana_en_la_cabecera` y `enviar_recordatorio`. Se rechaza el 409 que falta |

### Lo que se rechaza y su prueba

- **B04, coordinar el orden con la operación administrativa.** El Gerente ABET decide que un cambio confirmado después cuenta como posterior. El rol de la aplicación no escribe asignaciones (`crear_rol_app.sql`), así que ese orden pide bloqueos en guiones ajenos a esta spec.
- **B07, retirar en el flujo la ejecución contra ramas viejas.** `respaldo_neon.yml` corre con `workflow_dispatch`, y GitHub usa el archivo del flujo de la rama elegida. Un control nuevo en `main` no está en la rama vieja, así que no la detiene. Queda como regla de publicación.
- **C05, el arnés falla con las consultas nuevas.** `tests/rutas_registradas.py` falla solo con un parámetro obligatorio que no conoce. Las rutas 29 a 31 declaran `periodo` y `asignatura` opcionales (`app/rutas/analisis_curso.py`), y las nuevas hacen lo mismo. El arnés no cambia. Sí es cierto que no prueba el recurso ajeno, que va en los pasos.
- **C10, el plan contradice a la ruta 36.** «La coordinación ve la cuenta» quería decir el número de lecturas y no la cuenta de la persona. No hay dos contratos, y la frase se reescribe porque se presta a confusión.
- **C12, conservar evidencia de quién pertenecía a cada curso.** Nadie la pide y suma datos de personas. Q29 y Q30 miran solo lo que no cambia con el tiempo.
- **M03, falta el 409 por recordatorio reciente.** El texto está en R28-011 y su escenario, en `enviar_recordatorio.feature`, desde la primera versión. Se corrige el rótulo de R28-011, que solo nombraba P7.

### Lo que se quita en la segunda versión

El historial de fechas límite, el día y el motivo guardados en el recordatorio, la opción «todas» de la ruta 37, el orden propio del panel y la lista de conversaciones dentro de la ruta 34. Ninguna historia se suma ni se retira.

## Conciliación con la maqueta final de UX/UI ABET

El 2026-12-23 el Gerente ABET pide pasar a la spec la sección 9 de la especificación visual y los textos propuestos de su sección 5 que quedan en pantalla. Las historias siguen siendo 15.

| Punto de la maqueta | Cómo queda |
| --- | --- |
| Confirmación para varias secciones, un clic para una y resultado en pasado | Entra. FR-371, R28-009, R28-024 y `recordar_desde_p7`. Se suma el plural para una sección con dos docentes, que la maqueta no trae |
| Fecha vencida con un texto por persona | Entra. R28-007 para el docente y R28-025 para la coordinación |
| R28-004 una sola vez | Entra. FR-369 y `recibir_recordatorio` |
| Consulta de 30 segundos, pausa de 5 minutos y hora de la última revisión | Entra. FR-382 y R28-022 |
| «Fijar fecha límite» y «Cambiar fecha límite» | Entra. R28-013 |
| Línea de lo vencido | Entra. FR-385 y R28-026, con una coma en lugar de los dos puntos, que la regla T01 de la spec 020 no admite |
| Filtro de secciones | Entra. FR-371 y R28-027, con «Todas» en lugar de «Todos», porque cuenta secciones |
| Menú con «{n} pendientes» | Ya existe como R25-038 y no cambia |
| Botones de dos líneas | Entra en «Pantallas que tocan» de `plan.md` |
| Aviso de mensajes con su contraparte | Entra en la tercera versión, decisión del Gerente ABET. La ruta 34 no cambia y C09 sigue cerrado, porque la contraparte sale de la ruta 39. FR-387 y R28-028, que empieza por la contraparte para que cada línea se distinga |
| Tarjeta «Mensajes nuevos» en P13 | Entra en la tercera versión, al final y sin mover los pasos ni el botón principal. FR-387, R28-029 y la segunda enmienda de FR-282. Lleva a P15 y no abre la conversación dentro |
| «Otros {n} pasos sin fecha cercana» | No entra. P13 conserva su lista y su orden |
| La fecha y el recordatorio sobre el botón de P13 | No entra. Van debajo, porque el botón ya termina en 812,3 px (SC-182) |
| Fechas como «11 de enero» | No entra. El contrato del Front las escribe 30/12/2026 |
| La conversación en la sección y en la fila de P7 | Entra en la tercera versión, con el componente y las rutas de P15 y una sola abierta a la vez. FR-386 y R28-030 |
| La conversación dentro del panel | No entra. El panel lleva a P15 |

## Verificación de Backend ABET y cierre del contrato

Backend ABET verifica la tercera versión en `bce1be9` y deja cerrados B01, B02 y B04 a B08. El Gerente ABET decide el 2026-12-23 los nueve puntos que quedan.

| Punto | Estado | Dónde queda |
| --- | --- | --- |
| 1, qué manda P7 al enviar a varias | Cerrado | FR-371, R28-008, `enviar_recordatorio` y `recordar_desde_p7` |
| 2, respuesta de la ruta 37 y motivo del 409 | Cerrado | FR-359, ruta 37 y notas de `plan.md`, R28-024 y T967 |
| 3, forma de `fecha_limite` | Cerrado | FR-356, FR-358, FR-361, notas de `plan.md` y `fijar_fecha_limite` |
| 4, pruebas nombradas | Cerrado en la spec. Las pruebas se escriben con el código | T966, T968 y T969 |
| 5, V1_25 libre | Comprobado el 2026-12-23. `develop` (`2d6f67b`) llega a V1_24 | T964 lo vuelve a mirar al empezar |
| 6, B03 | Cerrado | FR-374, FR-375, «Quién puede qué» de `plan.md`, dos escenarios de `cambio_de_personas` y T984. El 403 vale también en las rutas 41 y 42, para no revelar al docente por otra ruta |
| 7, consulta pendiente al cambiar | Cerrado | FR-386, `pantalla_mensajes` y T991. Se cancela la consulta de la ruta 40 y no un envío que ya salió |
| 8, conteo viejo | Cerrado | FR-387, `mensajes_sin_leer` y T992 |
| 9, falla de la ruta 39 en P3, P4 o P7 | Cerrado | FR-386, `pantalla_mensajes` y T990 |

## Puntos de contrato del 2026-12-24

El Gerente ABET decide los puntos que faltaban al comparar la maqueta y el contrato del Front con la spec.

| Punto | Estado | Dónde queda |
| --- | --- | --- |
| 1, cuerpo de la ruta 35 | Cerrado | FR-357, ruta 35 de `plan.md` y `recibir_recordatorio` |
| 2, `ultimo` en `null` | Cerrado | FR-358, notas de `plan.md` y `recordar_desde_p7` |
| 3, 409 de la ruta 37 solo con `detail` | Cerrado | FR-359, notas de `plan.md` y `enviar_recordatorio` |
| 4, orden de errores de la ruta 37 | Cerrado | FR-359, notas de `plan.md` y `enviar_recordatorio` |
| 5, respuestas y errores de la ruta 38 | Cerrado | FR-361, FR-362, notas de `plan.md` y `fijar_fecha_limite` |
| 6, carreras de la cuenta | Cerrado | FR-371, notas de `plan.md` y `fijar_fecha_limite` |
| 7, curso de dos carreras | Cerrado. Vale la menor, aunque esté vencida | FR-361, Edge Cases y `fijar_fecha_limite` |
| 8, textos de la maqueta | Cerrado | R28-031 a R28-035, `panel_con_los_pasos`, `recordar_desde_p7` y `fijar_fecha_limite` |
| 9, filas de P7 y fecha sin negrita | Cerrado | FR-371, «Pantallas que tocan», `recordar_desde_p7` y `fijar_fecha_limite` |

Tres textos del punto 8 no reciben identificador, porque P7 ya dice el mismo estado y manda el de hoy (`Avance.tsx` y `rotulos.ts` del Front).

| Texto de la maqueta | Texto de hoy, que se conserva |
| --- | --- |
| «Sin export» | «Sin carga» |
| «Falta declarar el R-17» | «Declaración pendiente.» |
| «El curso {curso} no tiene secciones este periodo.» | «El curso no tiene secciones en este periodo.» |

«No pudimos cargar el avance del curso {curso}.» vale para una falla de la ruta 36, que hoy no existe. Una falla de la ruta 17 conserva su `detail`.

## Aprobación

Jefferson aprueba la spec el 2026-12-24 («Sí, tal como está»), con la maqueta final de UX/UI ABET. T977 queda hecha con la fusión del [PR #223](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/223).

| Decisiones | Estado |
| --- | --- |
| J-219, J-220, J-224, J-226 y J-227 | Aprobadas. La pregunta las nombra |
| J-218, J-221, J-222, J-223 y J-225 | Rigen con el valor propuesto y se pueden cambiar. La pregunta no las nombra |
| D-131 | Respondida. Acepta el riesgo del texto que el filtro no reconoce, con el aviso fijo junto al campo. Sin plazo, no se borra ningún mensaje. La entrega 2 se publica solo cuando Jefferson lo pida (SC-186) |
| D-132 | Cerrada, «La carrera una sola para todos». La fija la coordinación de la carrera, y la del curso la ve sin cambiarla |

Las respuestas a D-131 y D-132 son de Jefferson, del 2026-12-24, en el chat del Gerente ABET. La de D-132 cambia US-389, FR-354, FR-356, FR-358, FR-361, FR-362, FR-371 y AD-498, los textos R28-005 a R28-007, R28-013, R28-014, R28-025 y R28-026, y los escenarios que nombran la fecha. Los identificadores de la spec no chocan con los de la enmienda de ABET-15 y ABET-20, que empiezan en US-399, FR-388, AD-510 y T996.

## Enmienda del 2026-12-29 (ABET-23), el hilo con la carrera

La hace QA ABET, autor de la enmienda, sobre `develop` del Back en `d2ad708` y del Front en `740914f`. Aplica las tres lentes y la crítica de arquitectura, y **no es una revisión independiente**. El Gerente ABET pide otra antes de fusionar si la necesita.

### Candidatas

| Candidata | Necesidad | Solapamiento y tamaño | Verificabilidad | Resultado |
| --- | --- | --- | --- | --- |
| C-01, leer el hilo | Puntos 1 a 3 del alcance | Separada de US-392, que no cambia | `acceso.conversacion`, `coordinacion_alcance` y `plan_estudios` con cuentas inventadas | SOBREVIVE, US-400 |
| C-02, escribir | Punto 5 | Reusa la ruta 41 | Los mismos casos de US-393 | SOBREVIVE, US-401 |
| C-03, P15 y el menú | Puntos 3, 6, 7 y 10 | Una pantalla que ya existe | Vitest y humo | SOBREVIVE, US-402 |
| C-04, la lista vacía | Punto 10 | Tres textos de P15 | Vitest | FUSIONAR con C-03 |
| C-05, la campana | Punto 7 | Reusa la ruta 34 | Rutas 34 y 42 | SOBREVIVE, US-403 |
| C-06, herencia y dos papeles | Puntos 3 y 4 | Un solo tema, de qué lado está cada cuenta | Filas de alcance cambiadas en la prueba | SOBREVIVE, US-404 |
| C-07, el docente no deduce el hilo | Punto 9 | Transversal | Dos mundos iguales comparados | SOBREVIVE, US-405 |
| C-08, respaldo, registro y Q30 | AGENTS.md, reglas 6 y 7 | Sin tablas nuevas es una sola prueba | 42501, respaldo y siembra | FUSIONAR con C-07 |
| C-09, abrir el hilo desde P7 | Ninguna, el punto 7 lo excluye | Repite P15 | No aplica | REFUTADA |

### Crítica de arquitectura

| Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- |
| AD-513, las tablas de V1_26 con una carrera | SE_SOSTIENE | El cupo, la clave y el respaldo sin datos valen sin código nuevo | Tres tablas aparte, opción B de `plan.md` |
| Sumar el hilo a `conversaciones` y a `sin_leer` | CAMBIAR | El Front publicado rechaza un `lado` desconocido y mostraría un número sin explicación | Claves aparte, AD-515 |
| Mostrar «Usted» en el lado propio | CAMBIAR | Varias cuentas comparten el lado de la carrera | El nombre del lado, AD-518 |
| J-230, 403 a las dos si el curso sale del plan | DUDOSA | El alcance no lo dice, y las dos pierden de vista un texto propio | Lectura sin escritura para la coordinación del curso |

### Contradicciones con el texto vigente

| Texto | Cómo queda |
| --- | --- |
| AD-505, «La coordinación de la carrera no es parte» | Vale para las conversaciones con los docentes. AD-514 trae la regla del hilo |
| FR-383 y «Una cuenta sin conversaciones posibles no ve la entrada del menú», que usa a direccion.amb | El escenario pasa a una cuenta COORDINADOR sin filas y conserva su título. T1011 cambia su prueba |
| R28-042, «Usted» | No se usa en el hilo |
| R28-015 sin la ayuda de ABET-22 | La spec la escribe, con R28-051 y R28-052 |
| «El Director que dicta una sección lee solo su propia conversación» | No cambia. Habla de `conversaciones`, y el hilo va en otra clave |

### Lo que no se comprobó

- La compatibilidad de V1_27 con el Back 0.24.0 y la del Front 0.24.0 con las claves nuevas salen de leer el código. Las prueban T1006, T1012 y T1013.
- El costo de la ruta 39 para una carrera con muchos cursos (T1014).
