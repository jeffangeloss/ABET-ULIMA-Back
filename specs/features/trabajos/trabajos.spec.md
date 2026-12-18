---
name: Trabajos de los alumnos
description: Evaluados de una sección con su nivel por PI y la plantilla del curso para el profesor (ruta 32), avance de los trabajos guardado como cuentas (ruta 33) y estado de los trabajos de cada sección en la ruta 17, sin que los archivos lleguen al servidor.
targets:
  - ../../../app/rutas/trabajos.py
  - ../../../abet_carga/trabajos.py
  - ../../../app/permisos.py
  - ../../../app/rutas/avance.py
  - ../../../db/roles/crear_rol_app.sql
  - ../../../db/pruebas/pruebas.sql
---

# Trabajos de los alumnos

> **Estado al 2026-12-18.** Las reglas llegan con la fase 1 de la spec 027 (T874), escritas antes de su código y sin Verification todavía. Todas son propuestas hasta que la spec se apruebe y su código pase las pruebas.

Esta spec viva fija qué entregan la ruta 32 `GET /api/secciones/{seccion_id}/trabajos` y la ruta 33 `POST /api/secciones/{seccion_id}/trabajos/revision` de `docs/03-api/contrato.md` del Front (sección 25), y qué suma la ruta 17 a cada sección. La pantalla P14 «Trabajos de los alumnos» lee la ruta 32, arma en el navegador el paquete de los trabajos con su índice y manda a la ruta 33 solo cuentas (ADR-016 del Front). Un evaluado es un alumno aceptado en la carga PUBLICADA de la sección con al menos una medición CALIFICADO en sus PI.

## User Stories

| ID | Descripción | Spec |
| --- | --- | --- |
| US-362 | La ruta 32 entrega al profesor sus evaluados con su nivel por PI | spec 027 |
| US-363 | Quién cuenta como evaluado | spec 027 |
| US-364 | La pantalla dice qué piezas pide el curso | spec 027 |
| US-365 | Guardar el avance como cuentas | spec 027 |
| US-366 | La ruta 17 dice el estado de los trabajos de cada sección | spec 027 |
| US-367 | La coordinación ve los trabajos en su avance | spec 027 |

## Business Rules

### BR-TRABAJOS-01: Quién recibe los evaluados de una sección (propuesta)
- Las rutas 32 y 33 exigen la sesión y admiten solo a la cuenta que pasa `puede_ver_evaluados()` de `app/permisos.py`, con la semántica de `puede_subir()`, es decir el profesor asignado a la sección y la cuenta COORDINADOR con fila en `acceso.docente_seccion` para esa sección dentro de su alcance (AD-455).
- Sin sesión responden 401, y fuera de ese alcance, también para una sección que no existe, responden 403 con «La sección no está a su cargo.». La coordinación de la carrera o del curso sin fila en la sección recibe 403, aunque la ruta 17 le muestre la sección.
- **Fuente**: US-362, US-365, FR-326, FR-327 y AD-455 de la spec 027.
- **Prueba** (`ruta_32_de_los_evaluados.feature` y `ruta_33_guardar_el_avance.feature`): «La coordinación que dicta la sección recibe la lista», «Sin la sección a su cargo la ruta 32 responde 403» y «La coordinación sin fila en la sección recibe 403».

### BR-TRABAJOS-02: Quién es evaluado (propuesta)
- Un evaluado es un alumno aceptado en la carga con al menos una medición CALIFICADO en los PI de la carga. El alumno con nivel en 2 de 3 PI es evaluado y su tercer nivel va en `null`, y el que no tiene ningún CALIFICADO no lo es, aunque el R-17 lo liste (AD-456).
- La consulta vive una sola vez en `abet_carga/trabajos.py`, con el SO como filtro opcional, y la usan las rutas 32, 33 y 17. La consulta de control Q27 de `db/pruebas/pruebas.sql` repite la cuenta en SQL, y una prueba compara las dos.
- **Fuente**: US-363, FR-325 y AD-456 de la spec 027.
- **Prueba** (`quien_cuenta_como_evaluado.feature`): «Un alumno con nivel en 2 de 3 PI es evaluado y su tercer nivel va vacío», «Un alumno sin ningún CALIFICADO no es evaluado», «Con la regla 3 los evaluados son todos los aceptados», «Una carga sin evaluados responde 200 con la lista vacía» y «La cuenta de la función de evaluados es la de Q27».

### BR-TRABAJOS-03: La plantilla vigente de una sección (propuesta)
- `abet.plantilla_trabajos` y `abet.pieza_plantilla` (V1_23) guardan las piezas que pide cada curso. La plantilla vigente de una sección es, por orden, la del curso en el periodo, la del curso sin periodo y la general, y dentro de cada una la de versión más alta.
- V1_23 siembra la plantilla general, versión 1, con «Trabajo» (pdf, doc y docx, obligatoria, LIBRE) y «Rubrica» con el rótulo «Rúbrica» (pdf, doc, docx y xlsx, no obligatoria, LIBRE). Las plantillas de cada curso entran después como datos, desde el Windows.
- Las restricciones `CHECK` rechazan un tipo fuera de la lista cerrada de diez extensiones, un modo distinto de ALUMNO, GRUPO o LIBRE y un nombre de pieza con ocho cifras seguidas. El rol `abet_app` solo lee las plantillas.
- **Fuente**: US-364, FR-324 y AD-457 de la spec 027.
- **Prueba** (`plantilla_del_curso.feature`): «Un curso sin plantilla usa la general», «Un curso con plantilla propia en el periodo usa la suya en su orden», «La plantilla del curso sin periodo vale para todos sus periodos», «La versión más alta de la plantilla manda», «Una pieza con un tipo fuera de la lista se rechaza al cargarla», «Una pieza con un nombre de ocho cifras se rechaza» y «El rol de la aplicación no escribe plantillas».

### BR-TRABAJOS-04: Respuesta de la ruta 32 (propuesta)
- La ruta responde 409 con «La sección todavía no tiene un export publicado.» y `"codigo": "SIN_CARGA_PUBLICADA"` a una sección sin carga PUBLICADA.
- El 200 trae la lista cerrada de la sección 25.2 del contrato, con `pi` en el orden del R-17, `evaluados` en el orden de las filas del R-17 con un nivel por PI de `pi`, la plantilla vigente y la última revisión de la carga o `null`. Los niveles son los del R-17 de la misma carga, y la respuesta no trae nombres, correos ni `guardada_por`.
- La ruta lee en una transacción `REPEATABLE READ, READ ONLY` y anota una línea `evento=lectura_evaluados` con `usuario_id`, `seccion_id`, `carga_id` y la cuenta de evaluados.
- **Fuente**: US-362, FR-326, AD-459 y AD-467 de la spec 027.
- **Prueba** (`ruta_32_de_los_evaluados.feature`): «El profesor recibe sus 11 evaluados en el orden del R-17 y sin los 2 rechazados», «El nivel de cada evaluado es el de su R-17», «La sección sin carga publicada responde 409» y «La respuesta trae solo las claves de su lista cerrada y la plantilla vigente».

### BR-TRABAJOS-05: Cuerpo de la ruta 33 y revisión completa (propuesta)
- El cuerpo trae solo `carga_id`, `plantilla_id`, `ligados`, `trabajos` y `piezas`, con una cuenta por cada pieza de la plantilla, y cada entero entre 0 y 5000. Una clave de más o de menos, un entero fuera de rango, `ligados` mayor que los evaluados que cuenta el servidor, `trabajos` mayor que `ligados` o mayor que 0 con `ligados` en 0, una cuenta mayor que `ligados` o una pieza que no es de la plantilla responden 422 con «La petición no tiene la forma esperada.» y no guardan nada.
- El servidor no recibe los evaluados. Los cuenta con la consulta de BR-TRABAJOS-02 y guarda la cifra. La cuenta de una pieza es cuántos evaluados cubre un archivo de esa pieza, y la revisión queda `completa` cuando cada pieza obligatoria cubre a todos los evaluados (AD-459).
- Cada guardado es una fila nueva de `abet.revision_trabajos` con sus filas de `abet.revision_trabajos_pieza`. El rol `abet_app` tiene INSERT por columnas en las dos y ningún UPDATE, DELETE ni TRUNCATE, y la respuesta 201 es la revisión guardada.
- **Fuente**: US-365, FR-324, FR-327, AD-458 y AD-459 de la spec 027.
- **Prueba** (`ruta_33_guardar_el_avance.feature`): «Guardar 11 de 11 deja la revisión con su fecha, sus cuentas y su usuario», «El servidor calcula los evaluados y si la revisión está completa», «Una pieza obligatoria sin cubrir a todos deja la revisión incompleta» y «Un cuerpo fuera de la lista cerrada da 422 y no guarda nada».

### BR-TRABAJOS-06: La revisión queda atada a la carga y a la plantilla de hoy (propuesta)
- La ruta 33 abre la transacción en REPEATABLE READ y bloquea la carga con `SELECT estado FROM abet.carga WHERE carga_id = %s FOR SHARE` antes de insertar. Un conflicto de serialización se repite una vez con `_una_vez_mas`.
- Un `carga_id` que ya no es la carga PUBLICADA de la sección responde 409 con «El export de la sección cambió. Vuelva a abrir la pantalla.», `"codigo": "CARGA_REEMPLAZADA"` y `reemplazada_por`. Un `plantilla_id` que ya no es el vigente responde 409 con «La plantilla del curso cambió. Vuelva a abrir la pantalla.» y `"codigo": "PLANTILLA_CAMBIADA"`, y una carga sin evaluados responde 409 con «La sección no tiene alumnos evaluados.» y `"codigo": "SIN_EVALUADOS"`.
- **Fuente**: US-365, AD-458 y AD-460 de la spec 027.
- **Prueba** (`ruta_33_guardar_el_avance.feature`): «Una carga que dejó de ser la publicada da 409 con reemplazada_por», «Una plantilla cambiada da 409» y «Una sección sin evaluados da 409».

### BR-TRABAJOS-07: Estado de los trabajos en la ruta 17 (propuesta)
- Cada sección de la ruta 17 suma `trabajos`, que vale `null` sin carga PUBLICADA y, con ella, `{estado, evaluados, ligados}`. El estado es SIN_REVISAR sin ninguna revisión de ninguna carga de la sección, COMPLETO o INCOMPLETO según `completa` de la última revisión sobre la carga PUBLICADA y la plantilla vigente, y REVISAR_DE_NUEVO con revisiones solo de cargas anteriores o de otra plantilla. `ligados` vale `null` en SIN_REVISAR y en REVISAR_DE_NUEVO, y `evaluados` es siempre la cuenta de la carga PUBLICADA (AD-465).
- P7 escribe el estado como texto dentro de su lista, con R27-018 a R27-021 de `specs/020-textos-sin-ia/textos.md`, y omite la línea cuando el campo vale `null` o no llega.
- **Fuente**: US-366, US-367, FR-328, FR-342 y AD-465 de la spec 027.
- **Prueba** (`trabajos_en_la_ruta_17.feature` y `trabajos_en_el_avance.feature`): «Una sección sin carga publicada lleva trabajos nulo», «Una sección publicada sin revisión dice SIN_REVISAR con sus evaluados», «La última revisión manda», «Un reemplazo de la carga deja REVISAR_DE_NUEVO», «Una plantilla nueva deja REVISAR_DE_NUEVO», «Cada estado de los trabajos tiene su texto en P7» y «Un Back sin el campo trabajos no rompe la lista».

### BR-TRABAJOS-08: Solo la ruta 32 trae códigos de estudiante (propuesta)
- El cuerpo 200 de la ruta 32 es la única respuesta JSON con códigos de estudiante, y solo para la cuenta de BR-TRABAJOS-01 (AD-467). Sus errores, la ruta 33, el campo `trabajos` de la ruta 17 y las líneas de registro de las dos rutas traen solo cuentas y estados.
- Las cuatro tablas de V1_23 no tienen ninguna columna de estudiante, código ni grupo, y Q27 lo comprueba. Las demás prohibiciones de códigos (BR-AVANCE-04, BR-CARGA-07, BR-CARGA-08, BR-RESULTADOS-18, BR-MEJORA-10 y BR-MEJORA-26) no cambian.
- **Fuente**: US-362, US-365, US-366, FR-326 a FR-328 y AD-467 de la spec 027.
- **Prueba** (`ruta_32_de_los_evaluados.feature`, `ruta_33_guardar_el_avance.feature` y `trabajos_en_la_ruta_17.feature`): «El registro anota la lectura sin ningún código», «La respuesta y el registro no traen ningún código» y «La respuesta de la ruta 17 no trae códigos».
