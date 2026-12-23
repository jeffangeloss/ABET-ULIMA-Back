# Tasks: Trabajos de los alumnos

**Input**: spec.md, plan.md · **Estado al 2026-12-18**: spec escrita en `docs/027-trabajos-de-los-alumnos`, sin PR hasta que entren los PR de la spec 026. El código avanza en `feat/027-trabajos-de-los-alumnos` por el pedido de Jefferson del 2026-12-18 09:26.

Cada tarea lleva al comienzo el lugar donde ocurre. `[Back]` es ABET-ULIMA-Back, `[Front]` es ABET-ULIMA-Front, `[Base]` es una migración o una consulta de control y `[Jefferson]` marca lo que solo él decide o hace. Cada tarea de código empieza con su prueba, vista fallar, y termina con la prueba que debe pasar y la que no debe pasar. Las tareas empiezan en T860.

## Fase 0 · Descubrimiento

- [x] T860 Contexto con la propuesta v4 y la lectura del código de `develop` (Back bf731ed, Front f044cb9); 18 candidatas desde seis ángulos (C-01 a C-18), catorce decisiones técnicas (DA-01 a DA-14), tres lentes, la crítica de arquitectura y la prueba técnica del paquete, fuera de git en `notas_spec027/` y `prueba_paquete_027/` · 2026-12-18
- [x] T861 `revision-historias.md`, `spec.md`, `plan.md`, este archivo y los 18 `.feature` [US-362..US-379] · 2026-12-18
- [x] T862 [Back] Registro de los 18 `.feature` en `tests/aceptacion/pasos/test_lectura_gherkin_es.py` y la prueba `test_la_spec_027_trae_sus_escenarios_con_su_historia` · 0,3 h · en el commit de la spec
- [x] T864 [Jefferson] Aprobación por la fusión del PR de la spec, después de los PR de la spec 026, con D-123 a D-129 y J-211 a J-213 en su valor provisional · 0,1 h · **Hecha**. Los [PR Back #192](https://github.com/jeffangeloss/ABET-ULIMA-Back/pull/192) y #193 registran la aprobación por fusión después de la spec 026.

## Fase 1 · Contrato

- [x] T874 [Back] `specs/features/trabajos/trabajos.spec.md` con las reglas BR-TRABAJOS, el cambio fechado de BR-AVANCE-04 en `specs/features/avance/avance.spec.md`, las filas R27-001 a R27-033 en `specs/020-textos-sin-ia/textos.md` y `specs/008-ciclo-quimica-industrial/cumplimiento.md` regenerado con `scripts/matriz_cumplimiento.py` [US-362..US-367] · 0,5 h
- [x] T875 [Front] Sección de las rutas 32 y 33 en `docs/03-api/contrato.md`, con la excepción fechada a `:618` y `:91` (AD-467), el campo `trabajos` de la ruta 17, las filas 32 y 33 de la tabla de rutas y su índice en `docs/specs/api-contracts.md` [US-362] [US-365] [US-366] · 0,5 h
- [x] T876 [Front] `docs/00-vision/adr/ADR-016-paquete-de-trabajos-en-el-navegador.md`, `design-system/abet-ulima/pages/trabajos.md` con los componentes de P14 por su nombre y la línea de `design-system/abet-ulima/MASTER.md`, pasados por `ui-con-nombre` y `ui-ux-pro-max` [US-368..US-379] · 0,5 h

## Fase 2 · Base y Back

- [x] T863 [Base] `db/migration/V1_23__trabajos_de_los_alumnos.sql` con las cuatro tablas de AD-457 y la plantilla general de una sola pieza «Trabajo» (AD-472), las listas exactas de `db/roles/crear_rol_app.sql:226-262` (SELECT en las cuatro, INSERT por columnas en las dos de revisión, sin UPDATE, DELETE ni TRUNCATE) y la lista de migraciones de `tests/test_base_desechable.py:280`. Pruebas de cada `CHECK`, de la inmutabilidad para el rol de la aplicación y de la siembra [US-364] [US-365] · 0,5 d
- [x] T865 [Back] `abet_carga/trabajos.py` con la consulta de evaluados (SO opcional), la plantilla vigente, la última revisión y el estado de la ruta 17, y la prueba que compara los niveles con la matriz del R-17 de la misma carga (SC-171) [US-362] [US-363] [US-364] · 0,4 d
- [x] T866 [Base] Q27 en `db/pruebas/pruebas.sql` con su aviso «ok Q27», que da 0 filas en la base de pruebas y falla con una revisión imposible y con una columna de alumno sembradas a propósito [US-363] [SC-172] · 0,2 d
- [x] T867 [Back] `permisos.puede_ver_evaluados()` y la ruta 32 en `app/rutas/trabajos.py`, con 401, 403, 409, la lista cerrada de claves, la transacción de solo lectura y la línea del registro sin códigos [US-362] · 0,3 d
- [x] T868 [Back] La ruta 33, con el cuerpo cerrado, los 422, los 409 de AD-460, `FOR SHARE`, el reintento del 40001 y la línea del registro sin códigos, con una prueba de la carrera entre guardar y reemplazar [US-365] · 0,4 d
- [x] T870 [Back] El campo `trabajos` de la ruta 17 con sus cuatro estados y la prueba de claves cerradas [US-366] · 0,2 d
- [x] T872 [Back] Enmienda del 2026-12-18 por US-380. Las claves `descripcion`, `instrumento`, `descripcion_instrumento`, `estadio` y `descriptores` de cada `pi` de la ruta 32, con los descriptores solo del `pi_id` de la carga (AD-469), el `CHECK` que rechaza una pieza que empieza con «Rubrica» y la siembra de una sola pieza (AD-471 y AD-472), con sus pruebas [US-362] [US-364] [US-380] · 0,2 d
- [x] T869 [Back] [Front] El preflight de los dos repos rechaza documentos fuera de las carpetas de pruebas, con sus excepciones (FR-329), probado con un archivo de cada extensión dentro y fuera · 0,1 d
- [x] T871 [Back] Semillas de `tests/cargas_de_prueba.py` (la 410 con 13 filas y 11 aceptadas, la 412 anterior a la regla 3 y la coordinación que dicta), pasos de pytest-bdd de los cinco `.feature` del Back, su enlace en `test_la_spec_027_…` y la suite entera, con las cifras de partida de `develop` más las nuevas · 0,4 d

## Fase 3 · Front

- [x] T890 [Front] Ruta `#/secciones/{id}/trabajos` en `src/App.tsx`, botón secundario de `src/pantallas/MisSecciones.tsx:173-196` y cascarón de P14 con la espera, el 403, el 409 y el error de red. Antes se comprueba que ni el PR #172 ni la entrega 2 de la spec 025 cambian la tarjeta [US-368] · 0,3 d
- [x] T891 [Front] `@zip.js/zip.js` 2.25.1 con `npm install --save-exact --ignore-scripts`, cargada con `import()` solo desde P14, y la prueba de que el paquete de entrada no la trae [US-370] [US-376] · 0,1 d
- [x] T892 [Front] `src/servicios/paquete_trabajos.ts`, portado de `prueba_paquete_027/paquete.js`, con la lectura de archivos y .zip, la huella, los rechazos, los nombres de AD-462, el índice de AD-463, el paquete con `passThrough` y la recuperación tolerante a Excel [US-369] [US-370] [US-372] [US-375] [US-376] [US-377] · 0,8 d
- [x] T893 [Front] `src/servicios/cuentas_trabajos.ts` con los ligados, los trabajos, la cuenta por pieza, «completa» con la regla de AD-459, quién falta y los avisos de coherencia [US-373] [US-374] · 0,3 d
- [x] T894 [Front] P14 con la zona de archivos, la lista con el nombre abreviado, la asignación por pieza y códigos con el teclado, la cuenta con `role="status"` y los avisos [US-369] [US-371] [US-373] [US-374] [US-378] · 0,6 d
- [x] T895 [Front] «Guardar el avance» con la ruta 33, «Descargar los trabajos ordenados» por URL de Blob, «Recuperar con el índice» y el aviso de salida con `beforeunload` [US-365] [US-376] [US-377] [US-379] · 0,4 d
- [x] T896 [Front] Pruebas de Vitest del CRC, el tamaño y el método de cada entrada del paquete en todos los casos de los `.zip` inventados, y de los errores de lectura y de `crypto.subtle` escritos con `role="alert"` (revisión de OpenCode de la prueba técnica) [US-369] [US-370] [US-376] · 0,2 d
- [x] T897 [Front] La línea de trabajos de P7 en `src/pantallas/Avance.tsx` con R27-018 a R27-021 y tolerante a un Back sin el campo [US-367] · 0,2 d
- [x] T899 [Front] Enmienda del 2026-12-18 por US-380. `src/servicios/rubricas_trabajos.ts` escribe con zip.js la rúbrica de medición de cada trabajo y la rúbrica general del paquete como .xlsx mínimos (AD-470), con el descriptor de cada nivel según el estadío y su función de equivalencia (AD-473), `indice.csv` suma la columna `rubricas` y la lectura rechaza un archivo con el nombre de una rúbrica del sistema con R27-031 (AD-471) [US-375] [US-376] [US-377] [US-380] · 0,5 d
- [x] T898 [Front] Las pruebas de los escenarios delegados a Vitest en `tests/spec027/`, con el mismo título del escenario, y `docs/01-arquitectura/frontend.md` con P14 · 0,3 d

## Fase 4 · Humo

- [x] T910 [Back] El humo de P14 usa el modo `--humo-024` de `scripts/api_local.sh`, que corre `scripts/sembrar_humo_024.py` y deja a profesor.901@ con la sección 901 de 999001 publicada y a coordinacion.curso@ con su fila de asignatura, las dos con contraseña. V1_23 entra con las demás migraciones del clúster desechable. Enmienda del 2026-12-18: sin modo `--humo-027` ni `db/datos/humo_027_inventado.sql`, porque esa siembra ya trae lo que pide el humo · 0 d
- [x] T915 [Front] Humo con Playwright `e2e/humo_027.spec.ts` sobre `--humo-024` (T910), que entra desde la tarjeta, suelta archivos inventados y un .zip, asigna con el teclado, guarda el avance, descarga el paquete y lo abre para comprobar sus nombres y su índice, comprueba que ninguna petición lleva un archivo (SC-170) y que la coordinación ve la línea en P7 [US-365] [US-368] [US-369] [US-375] [US-376] [US-367] · 0,5 d
- [x] T916 [Front] Las rúbricas del paquete del humo, con datos inventados, se abren sin aviso de reparación en LibreOffice Calc (conversión sin interfaz a CSV) y en Microsoft Excel de la Mac, con la captura de cada una fuera de git (SC-174) [US-380] · 0,1 d

## Fase 5 · Cierre

- [x] T920 [Back] `audit.md` con historia, escenario, prueba y resultado, y la Verification fechada de BR-TRABAJOS y BR-AVANCE-04 · 0,5 h
- [x] T921 [Back] [Front] Revisión del código por otro proveedor, solo lectura, con sus hallazgos corregidos o anotados · 0,5 h
- [x] T922 [Back] [Front] MEMORIA.md, CHANGELOG y la versión siguiente en los dos repos, notas en `notas_spec027/` y el mensaje simple a Jefferson · 0,3 h

## Fase 6 · Integración a develop

- [x] T930 [Back] [Front] Después de los PR de la spec 026, merge de `develop` en cada rama sin cambiar nada del tablero, suites completas y PR en el orden de AD-468 · 0,5 d
- [x] T931 [Base] V1_23 en la rama develop de Neon desde `ssh windows-worker`, con `herramientas_neon/migrar_023.sh` fuera del repo, y Q27 en 0 · 0,2 d
- [x] T932 [Back] Guion `db/datos/plantilla_trabajos_450046_2026_2.sql` de AD-475 y su prueba en el clúster desechable, vista fallar antes del guion. La plantilla vigente de una sección de 450046 en 2026-2 trae solo «Paper», la de 450046 en otro periodo sigue siendo la general, y el guion corrido dos veces deja una sola plantilla con una sola pieza. Otras dos corridas parten de una versión 1 del par con otra pieza y de una versión 2 que ya manda, y exigen el error y ningún cambio. Suma la Verification fechada de BR-TRABAJOS-03 · 0,2 d · 2026-12-19 00:11
- [x] T933 [Base] El guion de T932 en la rama develop de Neon desde `ssh windows-worker`, con la marca `abet.entorno=preview` comprobada antes y después, 0 secciones de 450046 en 2026-2 con una revisión en la lectura previa (AD-475) y la lectura de la plantilla vigente de 450046 en 2026-2 · 0,1 d · 2026-12-19 00:43

## Fase 7 · Publicación

- [ ] T940 [Jefferson] Las respuestas de Claudia a D-123 a D-129 y las decisiones J-211 a J-213. Si alguna cambia, su texto, su plantilla o su prueba cambian antes de T941 · 0,1 h · **Vigente**. D-129 sigue con la responsable de la carrera. El responsable del proyecto tiene J-211 a J-213 y autorizó publicar mientras se espera la respuesta.
- [x] T942 [Front] La guía del profesor de Ambiental (`docs/capacitacion/guia_ambiental.md`, versión 0.4.4) suma P14 «Trabajos de los alumnos» y la parte de la coordinación del curso, con cada texto entre comillas latinas cotejado con `src/` por la prueba de la guía, después de T940 y antes de T941, porque la guía describe Production y D-123 a D-129 pueden cambiar los textos · 0,3 d · **Hecha**. El [PR Front #191](https://github.com/jeffangeloss/ABET-ULIMA-Front/pull/191) incorpora la guía de P14 antes de T941 y el Release v0.23.1 la incluye. D-129 sigue pendiente.
- [x] T941 [Back] [Front] Release a `main` con su tag tras el merge verificado, V1_23 y el guion de AD-475 (T932), con la misma condición de T933, en la principal de Neon desde el Windows y Production comprobada sin claves, solo con el pedido de Jefferson (SC-173) · 0,5 d · **Hecha**. El informe de QA ABET al Gerente del 2026-12-21 registra V1_23, la plantilla de AD-475 y V1_24 desde Windows en Neon principal, con Flyway 1.24, dos plantillas, dos piezas y los controles aplicables hasta Q28 en 0 filas. El Gerente confirma la comprobación de Production sin claves tras los Releases v0.23.1.

## Estimación

Back, 2,3 días entre T863 y T872. Front, 3,7 días entre T890 y T899. Humo, 0,8 días entre T910 y T916. Contrato y cierre, unas 2,5 h. La suma de las tareas da 6,8 días sin la integración ni la publicación. La enmienda del 2026-12-18 (US-380) suma 0,8 días a los 6 a 6,5 días del plan, dentro del medio día a un día que se le anunció a Claudia. Con la enmienda de T910 del 2026-12-18, el humo baja a 0,6 días y la suma a 6,6 días. La enmienda del 2026-12-18 23:37 (AD-475) suma 0,3 días con T932 y T933.
