# Implementation Plan: Avisos y mensajes

**Branch**: `docs/028-ABET-17-avisos-y-mensajes` (spec), `feat/028-avisos` (entrega 1) y `feat/028-mensajes` (entrega 2), con el mismo nombre en el Back y en el Front · **Date**: 2026-12-23 · **Spec**: [spec.md](./spec.md)

## Summary

La entrega 1 pone una campana en la cabecera. Su panel junta los pasos que ya calcula «Mi siguiente paso» con los recordatorios que la coordinación del curso envía desde P7 y con la fecha límite que ella fija. La entrega 2 suma P15 «Mensajes», una conversación de solo texto entre la coordinación de un curso y cada docente, que se pone al día por consulta periódica y avisa en la misma campana. Este plan describe las tablas, los permisos y las rutas, y no trae ninguna migración escrita.

## Technical Context

- **Back**: Python 3.12, FastAPI, psycopg 3, pytest y pytest-bdd, con el clúster desechable de las pruebas y Flyway con `outOfOrder = false`. Sin dependencias nuevas.
- **Front**: React 19 con Vite y TypeScript, Vitest y Playwright. Sin dependencias nuevas.
- **Archivos del Back, entrega 1**: `db/migration/V1_25__avisos.sql`, `db/plataforma/neon/crear_rol_app.sql`, `db/pruebas/pruebas.sql` (Q29), `abet_carga/avisos.py` y `app/rutas/avisos.py` (nuevos), `app/main.py`, `tests/rutas_registradas.py`, `tests/test_base_desechable.py`, `tests/cargas_de_prueba.py` y los pasos de `tests/aceptacion/pasos/`.
- **Archivos del Back, entrega 2**: `db/migration/V1_26__mensajes.sql`, `crear_rol_app.sql`, `pruebas.sql` (Q30), `db/herramientas/respaldar_neon.sh` (`ACCESO_SIN_DATOS`, línea 61), `app/permisos.py`, `app/rutas/mensajes.py` (nuevo), `app/rutas/avisos.py` y sus pruebas.
- **Archivos del Front**: la cabecera, el panel nuevo, `src/servicios/api.ts` y `tipos.ts`, `src/pantallas/Avance.tsx`, y en la entrega 2 `src/pantallas/Mensajes.tsx`, `src/App.tsx` y el menú. `src/servicios/pendientes.ts` se usa sin cambiar su regla.

## Constitution Check

- Del estudiante no entra ningún dato nuevo. V1_25 no tiene texto libre. V1_26 guarda texto escrito por personas, con el aviso fijo, el rechazo de códigos y correos en la API y en la base, y su límite declarado.
- Todo lo que se escribe en una base va por migración, desde el Windows de Jefferson y con su permiso.
- Pruebas primero, con el caso negativo de cada permiso.
- `MEMORIA.md` en cada commit de los dos repos, y commits solo a nombre de Jefferson.

## Tablas nuevas

Descripción para la aprobación. Los nombres de restricciones se fijan al escribir la migración. Las columnas evitan las palabras «nombre» y «correo», que Q15 reserva en `acceso`.

### V1_25, entrega 1, esquema `abet`

| Tabla | Columnas | Reglas |
| --- | --- | --- |
| `recordatorio` | `recordatorio_id`, `seccion_id`, `enviado_por` (cuenta), `motivo`, `dia_lima`, `enviado_en` | Única por `seccion_id` y `dia_lima`. `motivo` es SIN_CARGA, CON_RECHAZO o DECLARACION_PENDIENTE. `dia_lima` coincide con `enviado_en` en hora de Lima |
| `recordatorio_destinatario` | `recordatorio_id`, `usuario_id`, `leido_en` | Clave por las dos primeras. `leido_en` nace vacío |
| `fecha_limite_curso` | `fecha_limite_curso_id`, `periodo_id`, `asignatura_id`, `fecha`, `fijada_por`, `fijada_en` | `fecha` vacía quita la fecha. Manda la fila de mayor identificador del curso y periodo |

### V1_26, entrega 2, esquema `acceso`

| Tabla | Columnas | Reglas |
| --- | --- | --- |
| `conversacion` | `conversacion_id`, `periodo_id`, `asignatura_id`, `profesor_id`, `creada_en` | Única por periodo, asignatura y profesor |
| `mensaje` | `mensaje_id`, `conversacion_id`, `autor_id`, `lado`, `texto`, `clave_envio`, `enviado_en` | `lado` es PROFESOR o COORDINACION. `texto` de 1 a 1000 caracteres, no solo espacios, sin 8 cifras seguidas ni forma de correo. Única por `autor_id` y `clave_envio` |
| `conversacion_lectura` | `conversacion_id`, `usuario_id`, `hasta_mensaje_id` | Clave por las dos primeras. El mensaje es de la misma conversación |

### Permisos

| Rol | V1_25 | V1_26 |
| --- | --- | --- |
| `abet_app` | SELECT, INSERT por columnas, UPDATE solo de `recordatorio_destinatario.leido_en` | SELECT, INSERT por columnas, UPDATE solo de `conversacion_lectura.hasta_mensaje_id` |
| `abet_lectura` y `powerbi_lectura` | Ninguno | Ninguno |
| `abet_respaldo` | SELECT, por el callback de hoy | Las definiciones sin filas, por `ACCESO_SIN_DATOS` |

Ningún rol de la aplicación recibe DELETE ni TRUNCATE. Restaurar un respaldo devuelve una base sin mensajes, y eso se escribe en la guía de restauración (T986).

**Q29** busca destinatarios que son quien envía, `dia_lima` que no corresponde a su hora y columnas de texto libre o de estudiante en V1_25. **Q30** busca mensajes con 8 cifras seguidas o forma de correo, autores cuyo `lado` no puede ser el suyo y lecturas de otra conversación, y devuelve identificadores sin el texto.

## Rutas y errores

Todas exigen sesión (401 «La sesión venció. Ingrese otra vez.»), responden en el orden 401, 403, 422, 409 y 429, llevan `Cache-Control: no-store` y no ponen textos en la dirección.

| Ruta | Quién | Pedido | Respuesta | Errores propios |
| --- | --- | --- | --- | --- |
| 34 `GET /api/avisos` | Toda cuenta, solo lo suyo | Nada | 200 `periodo`, `sin_leer`, `fechas_limite[]` (`asignatura`, `fecha`, `estado`, `dias`), `recordatorios[]` (`recordatorio_id`, `seccion_id`, `enviado_en`, `leido`) y, en la entrega 2, `mensajes[]` (`asignatura`, `lado`, `profesor`, `sin_leer`) | Ninguno |
| 35 `POST /api/avisos/lectura` | Destinatario | `recordatorios[]`, de 1 a 50 | 204 | 403 «El aviso no está a su cargo.» |
| 36 `GET /api/recordatorios` | Coordinación del curso | `periodo`, `asignatura` | 200 `fecha_limite` y `secciones[]` (`seccion_id`, `numero`, `recordable`, `recordada_hoy`, `ultimo` con `enviado_en`, `destinatarios` y `leidos`) | 403 |
| 37 `POST /api/recordatorios` | Coordinación del curso | `periodo`, `asignatura`, `secciones[]` o `todas` | 201 `enviados[]` y `omitidas[]` con su motivo | 403, 409 |
| 38 `PUT /api/fecha-limite` | Coordinación del curso | `periodo`, `asignatura`, `fecha` o `null` | 200 con la fecha y su estado | 403, 422, 409 |
| 39 `GET /api/conversaciones` | Toda cuenta, solo las suyas | `periodo` opcional | 200 `conversaciones[]` (`asignatura`, `lado`, `secciones[]`, `sin_leer`, `ultimo_en`, `puede_escribir` y, solo del lado COORDINACION, `profesor` y `docente`) | Ninguno |
| 40 `GET /api/conversaciones/mensajes` | Las dos partes | `periodo`, `asignatura`, `profesor` solo de la coordinación, `desde` opcional | 200 `mensajes[]` (`mensaje_id`, `lado`, `texto`, `enviado_en`) y `puede_escribir` | 403 |
| 41 `POST /api/conversaciones/mensajes` | Las dos partes | Los mismos campos en el cuerpo, `texto` y `clave_envio` | 201 con el mensaje, 200 si la clave ya existe | 403, 422, 409, 429 |
| 42 `POST /api/conversaciones/lectura` | Las dos partes | Los mismos campos y `hasta` | 204 | 403 |

Notas.

- Los 403 de las rutas 36 a 38 son los de la ruta 29, «Esta página es de la Coordinación.» para el rol y «El curso no está a su cargo.» para el curso. Una sección que no es del curso responde «La sección no está a su cargo.» y no se envía nada.
- El 403 de las rutas 40 a 42 es uno solo, «La conversación no está a su cargo.», también si el docente no existe, para no revelar cuentas ni conversaciones.
- Un cuerpo de otra forma responde el 422 genérico de `app/main.py`, sin repetir la entrada.
- Una cuenta que es docente y coordinación en cursos distintos elige el lado por el campo `profesor`. Sin él actúa como docente y con él como coordinación.
- Líneas del registro: `recordatorio_enviado`, `aviso_leido`, `fecha_limite_fijada`, `mensaje_enviado`, `mensaje_rechazado` y `conversacion_leida`, con `usuario_id`, curso, cuentas o motivo, y sin textos.

## Pantallas que tocan

| Pantalla | Entrega 1 | Entrega 2 |
| --- | --- | --- |
| Cabecera de P2 a P10 y de P12 a P14 | Campana, contador y panel | El contador suma conversaciones y el panel las lista |
| P7 | Recordatorio por sección y a todas, lectura y fecha límite, solo para la coordinación del curso | Nada |
| P13 | Nada, salvo la cabecera | Nada |
| P15 «Mensajes» | No existe | Nueva, con su entrada en el menú |
| P1 y P11 | Nada | Nada |

Antes de construir, el diseño pasa por `ui-con-nombre` y `ui-ux-pro-max` y por el `MASTER.md` del Front, y se concilia con el prototipo de UX/UI ABET (T963).

## Textos

Propuestos. Entran a `specs/020-textos-sin-ia/textos.md` con T962 y se concilian con el prototipo.

| ID | Dónde | Texto |
| --- | --- | --- |
| R28-001 | Campana | «Avisos» y «Avisos, {n} sin leer» |
| R28-002 | Panel sin avisos | «No tiene avisos.» |
| R28-003 | Aviso recordado | «La coordinación del curso le recordó este paso el {fecha}.» |
| R28-004 | Lectura del recordatorio | «La coordinación del curso ve si abrió este recordatorio.» |
| R28-005 | Fecha en plazo | «La fecha límite del curso es el {fecha}.» |
| R28-006 | Fecha cerca | «Faltan {n} días para la fecha límite del curso, el {fecha}.», «Falta 1 día para la fecha límite del curso, el {fecha}.» y «La fecha límite del curso es hoy.» |
| R28-007 | Fecha vencida | «La fecha límite del curso venció el {fecha}. Todavía puede registrar.» |
| R28-008 | P7, envío | «Enviar recordatorio», «Enviar recordatorio a las {n} secciones con pasos pendientes» y, con una, «Enviar recordatorio a la sección con pasos pendientes» |
| R28-009 | P7, confirmación | «Se envía un recordatorio a los docentes de {n} secciones.» |
| R28-010 | P7, lectura | «Recordatorio enviado el {fecha}. Sin leer.», «Recordatorio enviado el {fecha}. Leído.» y «Recordatorio enviado el {fecha}. Lo leyó 1 de {n} docentes.» |
| R28-011 | P7, espera | «Ya envió un recordatorio a esta sección hoy. Puede enviar otro mañana.» |
| R28-012 | 409 de la ruta 37 | «La sección no tiene pasos pendientes que recordar.», «La sección no tiene otro docente a quien recordar.» y «Solo se envían recordatorios del periodo vigente.» |
| R28-013 | Fecha límite en P7 | «Fecha límite del curso», «Guardar fecha» y «Quitar fecha» |
| R28-014 | Errores de la ruta 38 | «Elija una fecha desde hoy hasta dentro de 180 días.» y «Solo se fija la fecha del periodo vigente.» |
| R28-015 | P15 y menú | «Mensajes» |
| R28-016 | Contraparte | «Coordinación del curso {codigo}» y «Docente de la sección {numero}» |
| R28-017 | Aviso fijo del campo | «No escriba nombres, códigos ni notas de estudiantes.» |
| R28-018 | Cabecera de la conversación | «La lee la coordinación del curso, también si cambia la persona.» |
| R28-019 | 422 de la ruta 41 | «El mensaje no puede llevar códigos ni correos. Escríbalo sin datos de estudiantes.» y «Escriba un mensaje de 1 a 1000 caracteres.» |
| R28-020 | 409 de la ruta 41 | «El docente ya no dicta este curso en el periodo.», «El curso no tiene coordinación en este periodo.» y «La conversación es de un periodo anterior y solo se puede leer.» |
| R28-021 | 429 de la ruta 41 | «Envió muchos mensajes seguidos. Espere un minuto.» |
| R28-022 | Pausa | «La conversación dejó de actualizarse.» y «Actualizar» |
| R28-023 | Aviso de mensajes | «{n} mensajes sin leer» y «1 mensaje sin leer» |

## Costo de la consulta periódica

- Una conversación abierta hace 180 consultas por hora. Con 20 personas que la dejan abierta una hora activa cada día hábil (22 al mes), son unas 79 200 consultas al mes. El uso real no se conoce, y ese supuesto se corrige con lo medido.
- Vercel Hobby incluye 1 millón de invocaciones y 4 horas de CPU activa al mes ([plan Hobby](https://vercel.com/docs/plans/hobby)). El supuesto usa cerca del 8 % de las invocaciones. Las 4 horas repartidas entre esas consultas dan 0,18 segundos de CPU para cada una, sin contar las demás rutas, así que la CPU se mide antes de publicar (T989).
- Neon Free incluye 100 horas de cómputo (CU-h) por proyecto al mes y suspende la base tras 5 minutos sin uso ([planes](https://neon.com/docs/introduction/plans)). Una consulta cada 20 segundos impide esa suspensión. Con 0,25 CU, 8 horas seguidas por 22 días usan 44 CU-h. La pausa de los 10 minutos existe por esto.
- Las cifras de los planes salen de una búsqueda del 2026-12-23 y no de la cuenta del proyecto. El plan de Neon del proyecto está sin confirmar, y T989 lo comprueba.

## Phases

| Fase | Qué | Dónde |
| --- | --- | --- |
| 0 | Spec, revisión y aprobación | Back, rama `docs/` |
| 1 | Contrato de la entrega 1, con BR-AVISOS, textos y diseño conciliado | Back y Front |
| 2 | Base y Back de la entrega 1 | Back |
| 3 | Front de la entrega 1 | Front |
| 4 | Humo, cierre y publicación de la entrega 1 | Back, Front, Neon y Vercel |
| 5 | Contrato, base y Back de la entrega 2 | Back y Front |
| 6 | Front de la entrega 2 | Front |
| 7 | Humo, medida del costo, cierre y publicación de la entrega 2 | Back, Front, Neon y Vercel |

## Restricciones y orden de publicación

1. En cada entrega entra primero la migración con sus permisos, después el Back y al final el Front. El Front tolera un Back sin la ruta 34.
2. V1_25 y V1_26 corren solo desde `ssh windows-worker`, primero en la rama develop de Neon y en la principal con el permiso de Jefferson.
3. Si otra spec toma V1_25 antes, estas migraciones pasan a los números siguientes, porque Flyway corre sin `outOfOrder`.
4. La entrega 2 espera además a SC-186.

## Riesgos

- **Texto libre.** Una persona puede escribir el nombre o la nota de un estudiante y ningún patrón lo ve. Quedan el aviso fijo, el límite declarado y D-131.
- **Acceso de administración.** Quien administra la base puede leer los mensajes. La spec no los cifra, y la carrera debe saberlo al decidir D-131.
- **Herencia.** La coordinación nueva lee lo que se escribió a la anterior. La pantalla lo avisa siempre (J-223).
- **Copias.** El respaldo deja fuera los mensajes, pero el historial de restauración propio de Neon los conserva por el plazo de su plan.
- **Registro de lectura.** El recordatorio dice cuándo lo abrió una persona. La coordinación ve la cuenta y no el nombre, aunque en una sección con un solo docente es lo mismo (J-227).
- **Alcance del aviso.** Quien no entra al sistema no ve nada hasta la entrega 3.
