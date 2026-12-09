# Implementation Plan: Activación de la cuenta por enlace personal

**Branch**: `docs/018-activacion-por-enlace` del Back, nacida de `develop`, con la implementación en `feat/018-activacion-por-enlace` del Back y del Front desde `develop` después de la aprobación | **Date**: 2026-12-09 | **Spec**: [spec.md](./spec.md)

## Summary

Cada profesor autorizado activa su cuenta y escribe su propia contraseña desde un enlace personal de un solo uso que Jefferson le envía por correo, y quien ya tiene una contraseña asignada la reemplaza con el mismo enlace. El Back suma la migración V1_18 con la tabla `acceso.enlace_activacion`, que guarda solo el SHA-256 del token, y dos funciones `SECURITY DEFINER`, `acceso.consultar_enlace` y `acceso.activar_cuenta`, que `abet_app` ejecuta sin leer la tabla ni escribir las credenciales. Las rutas públicas 26 y 27 consultan y gastan el enlace, la segunda en una sola transacción que guarda la credencial Argon2id, cierra la sesión previa y abre la nueva. El Front suma la pantalla P11 «Activar cuenta», que lee el token del fragmento de la dirección, lo guarda solo en memoria y lo borra de la dirección antes de cualquier petición, y `vercel.json` suma dos cabeceras de seguridad. Una herramienta nueva, `generar_enlaces.py`, que corre en la Mac de Jefferson y escribe en Neon desde el Windows, genera los enlaces con una corrida en seco previa y deja en archivos fuera de git el enlace y el mensaje de cada profesor, sin enviar ningún correo. `asignar_claves.py` queda solo para cuentas `@example.invalid`, y los controles Q24 y Q25 vigilan los enlaces y el avance del lanzamiento. La generación de enlaces por la coordinación queda diferida.

## Technical Context

- **Back.** Python 3.12, FastAPI, psycopg 3, argon2-cffi y pytest-bdd 9. Nacen `app/activacion.py` (validación, mensajes y llamadas a las funciones) y `app/rutas/activacion.py` (rutas 26 y 27), registradas en `app/main.py`. `app/sesion.py` se reutiliza sin cambio de código (`fijar_cookie`, `fijar_aviso` y `cerrar`). Cambian `tests/rutas_registradas.py` (`PUBLICAS`, de cuatro a seis rutas), `tests/test_rutas_protegidas.py` y `tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py` (se reescribe para la regla nueva). No nace ninguna variable de entorno.
- **Base.** Migración nueva `V1_18__enlace_de_activacion.sql` con `acceso.enlace_activacion` (`pk_enlace_activacion`, `uq_enlace_activacion_token`, `ck_enlace_activacion_token`, `ck_enlace_activacion_vigencia`, `ck_enlace_activacion_uso`, `ck_enlace_activacion_anulado`, `ck_enlace_activacion_cierre`, `fk_enlace_activacion_usuario` y el índice único parcial `uq_enlace_activacion_pendiente`), las funciones `acceso.consultar_enlace(p_token text) RETURNS text` y `acceso.activar_cuenta(p_token text, p_hash_clave text) RETURNS integer`, el `REVOKE … FROM PUBLIC` y un bloque DO final que concede EXECUTE a `abet_app` solo si el rol existe. Cambian `db/plataforma/neon/crear_rol_app.sql`, `crear_roles_lectura.sql`, `controles_neon.sql` (Q24 y Q25), `db/pruebas/pruebas.sql`, `db/pruebas/probar_rol_app.sql` (casos nuevos a continuación de N08, cuyo último caso es P49) y `db/herramientas/respaldar_neon.sh` (`ACCESO_SIN_DATOS`). El dueño de las funciones es el dueño de `acceso.credencial`, y V1_18 se aplica con el dueño de la base desde el Windows.
- **Herramientas.** Nacen `db/herramientas/generar_enlaces.py` y `generar_enlaces.sql`, que siguen el camino de `asignar_claves.py` (corrida en seco por omisión, marca de entorno con `shobj_description`, claves por la entrada estándar de SSH con `~/.claude/scripts/en_windows.py` y `\getenv`). Cambian `db/herramientas/asignar_claves.py` y `asignar_claves.sql` (`CLAVES_DOMINIO`). Fuera de git cambian `herramientas_neon/asignar_claves.py` (se retira), `comprobar_version.sh`, `comprobar_guardia.sh` y `comprobar_produccion_sin_claves.sh`, y nace `migrar_018.sh`.
- **Front.** React 19, Vite 8, Tailwind 4 con los tokens de ADR-013, Vitest y Playwright. Nacen `src/pantallas/ActivarCuenta.tsx`, `e2e/humo_activacion.spec.ts` y `tests/spec018/`. Cambian `src/App.tsx` (lectura del fragmento y `pantallaDeLlegada`, línea 101), `src/servicios/api.ts` (`consultarEnlace` y `activarCuenta`), `src/pantallas/Ingreso.tsx` (línea 62), `vercel.json`, `e2e/comun.ts`, `tests/spec013/arreglos_de_pantalla.test.tsx` (línea 318), `docs/03-api/contrato.md`, `docs/specs/api-contracts.md` y `design-system/abet-ulima/MASTER.md`.
- **Pruebas.** 198 escenarios con 266 casos, 161 escenarios en pytest-bdd (225 casos), 25 en Vitest (29 casos), 8 en Playwright y 4 manuales con `@manual_windows`, con el escenario que `reenvio.feature` suma el 2026-12-09 tras la revisión de otro proveedor (antes, 197 con 265 casos y 160 en pytest-bdd con 224). La suite de partida de `develop` (0ecca1c) da 3651 pruebas aprobadas y 15 omitidas en el Back, y Vitest del Front 738 aprobadas y 1 pendiente en 47 archivos.
- **Datos.** Solo datos inventados en git, con correos de `example.invalid` y `ejemplo.test`. Los tokens de las pruebas son cadenas de 43 caracteres generadas en la prueba, nunca literales de un enlace real. Las cuentas reales de Production aparecen solo como conteo, 5 activas (4 PROFESOR y 1 COORDINADOR), y la lista de sus correos vive fuera de git.
- **Variables.** Ninguna nueva. La herramienta usa `DATABASE_URL` solo con `--local`, y por el Windows las claves salen del `.env` de la Mac con `en_windows.py`.
- **Skills.** `ui-con-nombre` y `ui-ux-pro-max` revisan antes el MASTER.md del Front para P11 (T013), y `superpowers:test-driven-development` guía cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | La vigencia, el uso y la anulación del enlace viven en `acceso.enlace_activacion` con restricciones de la base, y las funciones comprueban todo con la hora de la base (`clock_timestamp()` tomada una sola vez después del bloqueo). El Front no decide si un enlace sirve, lo pregunta a la ruta 26, y la contraseña se guarda solo como Argon2id en `acceso.credencial` |
| II · Privacidad por diseño y solo datos inventados | La base guarda del token solo su hash, y la herramienta nunca lo imprime. El token no entra a la dirección de ninguna petición, al registro de la aplicación ni a un archivo de git, y los archivos de enlaces con datos reales viven fuera de git con modo 600. El barrido de T039 vigila la spec y las pruebas |
| III · Toda carga es atómica y trazable | No hay carga de datos en esta spec. La activación es atómica por la misma regla, porque la credencial, el uso del enlace, el cierre de sesiones y la sesión nueva ocurren en una transacción o no ocurre nada, y el enlace se usa una sola vez con la fila bloqueada |
| IV · Las reglas de la carrera son datos versionados y lo provisional se ve | La spec no toca reglas de la carrera. El largo mínimo de la contraseña (D-86) y los textos de P1 y del 410 (D-85) llevan su identificador de decisión abierta y se pueden cambiar sin tocar la base, y los provisionales se nombran en la spec |
| V · Contrato, historias auditadas y prueba antes de desplegar | 27 candidatas y 2 de completitud auditadas por tres lentes, una lente de la carga en nombre del profesor y el crítico, la sección 21 del contrato antes del código, pruebas que se ven fallar antes del cambio y un humo con Playwright como puerta de la publicación |
| VI · Capas y privilegio mínimo | `abet_app` recibe EXECUTE de dos funciones del dueño y ningún permiso sobre la tabla ni sobre las credenciales. PUBLIC y los roles de lectura no ejecutan ninguna función `SECURITY DEFINER` de `abet` ni de `acceso`, los bloques DO de `crear_rol_app.sql` y `crear_roles_lectura.sql` lo comprueban, la tabla queda fuera del respaldo y toda escritura en Neon sale del Windows |

## Principio I. La base de datos es la única fuente de verdad

- `acceso.enlace_activacion` es la única fuente de si un enlace sirve. Un enlace sirve si no tiene `usado_en` ni `anulado_en`, su `expira_en` es posterior a la hora de la base y la cuenta está activa, y la ruta 26 lo pregunta a `acceso.consultar_enlace`, que no escribe.
- El Front no guarda el estado del enlace ni de la contraseña fuera de la memoria de la pantalla P11. Todo lo que muestra llega por `src/servicios/api.ts`, y el estado local solo refleja lo que la API confirma.
- El esquema vive como código en `db/migration/`, con `V1_18__enlace_de_activacion.sql` a continuación de `V1_17`. Una migración aplicada no se edita.
- La hora de la activación la toma la función con `clock_timestamp()` una sola vez, después del bloqueo `FOR UPDATE` de la fila del enlace, y la usa para la vigencia, para `usado_en`, para `actualizado_en` de la credencial y para vencer las sesiones, de modo que un enlace no vence entre su comprobación y su uso.

## Principio II. Privacidad por diseño con datos reales autorizados

- La base guarda del token solo su SHA-256 en hexadecimal (`ck_enlace_activacion_token`), y las funciones reciben el token y calculan el hash adentro, porque un hash expuesto sería una credencial para quien lea una copia de la base. La tabla no tiene columna de token, enlace, URL, correo ni clave.
- El token nace en la Mac de Jefferson con `secrets.token_urlsafe(32)`. Al Windows y a la base viajan solo los correos y los hashes, por la entrada estándar de SSH, y la herramienta no imprime ningún token ni lo deja en argumentos, historial ni registro.
- El token viaja en el fragmento de la dirección del Front, que el navegador no envía al servidor, y en el cuerpo de las dos rutas. Ninguna ruta declara parámetros de camino ni de consulta, `Cache-Control: no-store` evita cachés, y el registro de la aplicación no guarda el token, su hash ni la contraseña.
- Los archivos de enlaces son el único lugar donde existe el token. Se crean fuera de git, con modo 700 la carpeta y 600 cada archivo, y `--limpiar` los borra al vencer. El riesgo de Time Machine queda escrito.
- La respuesta de las rutas 26 y 27 no distingue un enlace vencido, usado, anulado, desconocido ni de una cuenta dada de baja, para no revelar qué cuentas existen ni qué tokens existieron.
- Ningún correo real, nombre real, token ni contraseña real entra a la spec, a las pruebas ni al repositorio, y el barrido de T039 lo vigila como el de la 017.

## Principio III. Toda carga es atómica y trazable

- Esta spec no carga datos de estudiantes y no toca las tablas de la carga. La activación escribe `acceso.credencial`, marca `acceso.enlace_activacion` y vence `acceso.sesion` en una sola función, y la ruta 27 abre la sesión nueva en la misma transacción, todo o nada.
- Nada se borra. El enlace usado queda con su `usado_en`, el anulado con su `anulado_en`, y `ck_enlace_activacion_cierre` impide que un enlace figure usado y anulado a la vez. La corrida de `generar_enlaces.py` con `--aplicar` anula los pendientes e inserta el enlace nuevo en una sola transacción.
- La traza queda en `acceso.enlace_activacion` (`creado_en`, `expira_en`, `usado_en`, `anulado_en`) y en `acceso.credencial.actualizado_en`. La tabla no guarda quién generó el enlace, que es `generado_por` de la épica diferida de la coordinación.

## Principio IV. Las reglas de la carrera son datos versionados y lo provisional se ve

- La spec no cambia ningún parámetro de medición ni el catálogo, y `abet_app` sigue sin escribir en `conjunto_reglas`, `parametro_valor`, `catalogo_*`, `plan_medicion` ni `seccion`.
- Lo provisional se nombra con su decisión. El largo de 15 caracteres es D-86, el texto de P1 y el del 410 son D-85, la vigencia de 7 días con tope de 14 es J-121 y la carga en nombre del profesor es D-87, con sus alternativas en la spec.

## Principio V. Contrato, historias auditadas y prueba antes de desplegar

- La spec avanza con las P1 antes de que Jefferson responda las decisiones y se fusiona con el PR de la spec en `develop`, como exige `AGENTS.md`.
- Antes de la spec, las candidatas pasaron por tres lentes (necesidad, tamaño y verificabilidad), una lente de la carga en nombre del profesor y el crítico de las decisiones técnicas, con el resultado en `revision-historias.md`.
- Los escenarios viven en `specs/018-activacion-por-enlace/aceptacion/*.feature` en Gherkin en español, y T010 los registra en `tests/aceptacion/pasos/test_lectura_gherkin_es.py`. Las rutas 26 y 27 se documentan en `docs/03-api/contrato.md` del Front (sección 21) y en `specs/features/acceso/acceso.spec.md` (BR-ACCESO-21 a BR-ACCESO-26) antes de escribir código.
- Cada prueba cubre lo que debe pasar y lo que no debe pasar, y las pruebas con base corren en un PostgreSQL desechable en la Mac con `tests/cluster_desechable.py`, con socket propio y sin usar el puerto 5432. La prueba de dos usos simultáneos usa dos conexiones de psycopg (AD-234), y el humo usa el puerto 8000 y el 5173 (AD-235).
- Cada cambio actualiza `MEMORIA.md` en el mismo commit, y el hook `pre-commit` y el check `pruebas` lo exigen.

## Principio VI. Capas y privilegio mínimo

- La lógica de la activación vive en `app/activacion.py` y las rutas en `app/rutas/activacion.py` (AD-233), que reutilizan `app/sesion.py` sin cambiar el ingreso. `abet_carga/` no cambia.
- `abet_app` recibe EXECUTE de `acceso.consultar_enlace(text)` y `acceso.activar_cuenta(text, text)` y ningún permiso de SELECT, INSERT ni UPDATE sobre `acceso.enlace_activacion`, y sigue sin escribir `acceso.credencial` fuera de la función del dueño. El bloque DO de `crear_rol_app.sql` exige que el conjunto de funciones de `acceso` que el rol ejecuta sea exactamente esas dos.
- Las dos funciones son `SECURITY DEFINER` con `SET search_path = pg_catalog, pg_temp`, nombres con esquema, sin SQL dinámico y VOLATILE. V1_18 hace `REVOKE ALL … FROM PUBLIC`, y `crear_roles_lectura.sql` exige que `abet_lectura`, `powerbi_lectura` y `abet_respaldo` no ejecuten ninguna función `SECURITY DEFINER` de `abet` ni de `acceso`.
- La herramienta `generar_enlaces.py` no usa `abet_app`. Escribe con la conexión de mantenimiento del Windows, como `asignar_claves.py`, y la aplicación nunca genera enlaces.
- La sesión sigue en la cookie `abet_sesion` (HttpOnly, Secure, SameSite=Lax, 12 horas) y en `acceso.sesion` solo con el hash del token. La cookie `abet_hay_sesion=1` conserva el aviso de la 0.4.3.

## Project Structure

```text
ABET-ULIMA-Back/specs/018-activacion-por-enlace/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/base_enlace.feature  privilegios_y_controles.feature  rutas_publicas.feature  pantalla_activar.feature
  aceptacion/activar_y_entrar.feature  enlace_que_no_sirve.feature  reemplazo.feature  ingreso_orienta.feature
  aceptacion/generar_enlaces.feature  archivos_de_enlaces.feature  entorno_y_ramas.feature  reenvio.feature
  aceptacion/asignar_claves_de_prueba.feature  migracion_y_publicacion.feature  humo_activacion.feature
ABET-ULIMA-Back/
  db/migration/V1_18__enlace_de_activacion.sql (nuevo)
  db/plataforma/neon/crear_rol_app.sql  crear_roles_lectura.sql  controles_neon.sql
  db/pruebas/pruebas.sql  probar_rol_app.sql  correr_pruebas.sh
  db/herramientas/generar_enlaces.py (nuevo)  generar_enlaces.sql (nuevo)  asignar_claves.py  asignar_claves.sql  respaldar_neon.sh
  app/activacion.py (nuevo)  app/rutas/activacion.py (nuevo)  app/main.py
  tests/rutas_registradas.py  tests/test_rutas_protegidas.py  tests/test_barrido_018.py (nuevo)
  tests/aceptacion/pasos/test_lectura_gherkin_es.py  test_claves_de_correos_reales_feature.py  test_*_feature.py de la 018 (nuevos)
  specs/features/acceso/acceso.spec.md  specs/README.md
ABET-ULIMA-Front/
  src/pantallas/ActivarCuenta.tsx (nuevo)  src/pantallas/Ingreso.tsx  src/App.tsx  src/servicios/api.ts
  vercel.json  e2e/humo_activacion.spec.ts (nuevo)  e2e/comun.ts
  tests/spec018/ (nuevo)  tests/spec013/arreglos_de_pantalla.test.tsx
  docs/03-api/contrato.md  docs/specs/api-contracts.md  design-system/abet-ulima/MASTER.md
fuera de git (Windows y Mac de Jefferson)
  herramientas_neon/migrar_018.sh (nuevo)  asignar_claves.py (se retira)  comprobar_version.sh  comprobar_guardia.sh  comprobar_produccion_sin_claves.sh
```

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Pedido y contexto de Jefferson, candidatas, auditoría, spec y `.feature` | T001 a T003 |
| 1 · Contrato | Registro de los `.feature`, reglas de las specs vivas, contrato del Front y MASTER.md | T010 a T014 |
| 2 · Base | Pruebas primero y después V1_18, los permisos de `abet_app` y Q24 y Q25 | T020 a T023 |
| 3 · Back | Rutas 26 y 27, garantías de privacidad, `asignar_claves.py`, `generar_enlaces.py` y barrido | T030 a T039 |
| 4 · Front | Cliente de la API, lectura del fragmento, P11, cabeceras, texto de P1 y el humo con Playwright | T050 a T055 |
| 5 · Pruebas | Suites del Back y del Front, humos existentes y capturas | T060 a T062 |
| 6 · Auditoría | `audit.md` con una parte P1 y otra P2 | T070 y T071 |
| 7 · Publicación | PR, `migrar_018.sh`, V1_18 en las dos ramas de Neon, humo local, 0.7.0, controles en Production y los enlaces reales al final | T080 a T091 |

## Estimación y fecha

Unas 62,95 horas de trabajo en total, sumadas en `tasks.md`, de las cuales 6,25 son de las historias P2, más el tiempo de Jefferson en las decisiones, en la migración de la rama principal y en el envío de los correos. Con esa estimación las historias P1 caben en cuatro sesiones de trabajo después de informar a Jefferson, y las P2 en una más. `develop` está congelada hasta el 2026-12-12 (J-56 y J-81), así que las P1 se escriben y prueban en sus ramas y se informan antes de fusionarlas, y el texto nuevo de P1 (US-166) viaja con las P2. La fecha de los enlaces reales la fija Jefferson al cerrar T090.

## Orden de publicación

El orden es de AD-219 y el Back sale siempre antes que el Front, porque un Front con la pantalla P11 llama a las rutas 26 y 27, que no existen en un Back anterior. El Front no sale a Production antes que el Back.

1. V1_18 y `crear_rol_app.sql` en develop de Neon, desde el Windows, con respaldo previo (T082). Una base en V1_17 no cambia ninguna fila, y las funciones nacen con el EXECUTE de PUBLIC revocado.
2. El Back en develop (T083). Las rutas 26 y 27 responden 410 mientras no exista ningún enlace.
3. El Front en develop (T083). Un enlace de prueba abre P11, y un Front con un Back sin la ruta 26 muestra «No se pudo comprobar el enlace. Intente de nuevo.» sin romper el ingreso.
4. El humo local, con el Back y el Front publicados en develop y `generar_enlaces.py --local` contra el clúster desechable (T084). Sin él no se toca la rama principal.
5. V1_18 y `crear_rol_app.sql` en la rama principal de Neon, desde el Windows, con respaldo previo (T085). La migración termina con la salida 3 en Q22 mientras la T086 de la spec 016 no esté hecha, y se reanuda con `DESDE_PASO=3` sin repetir el respaldo ni V1_18.
6. El Back en Production con la versión 0.7.0 (T086).
7. El Front en Production con la versión 0.7.0 (T086), solo con el Back ya publicado.
8. `herramientas_neon/comprobar_produccion_sin_claves.sh` con las rutas nuevas (T087), sin credenciales.
9. Al final, `generar_enlaces.py --rama principal --confirmo-principal` en corrida en seco y después con `--aplicar --salida` (T090). Ningún enlace real se genera antes de que el Front de Production lea el fragmento `#/activar/`.

Las historias P2 (T034, T054, T088 y T089) no cambian el contrato de las rutas 26 y 27. El texto de P1 llega a `develop` con el Front de la P2, y `asignar_claves.py` de `herramientas_neon` se retira cuando el de la copia del Back ya rechaza los correos reales.

## Decisiones de arquitectura de la auditoría

La tabla copia el veredicto del crítico, con lo que se aplica. AD-233 a AD-235 son del líder.

| ID | Decisión | Veredicto |
| --- | --- | --- |
| AD-204 | Jefferson genera los enlaces con `db/herramientas/generar_enlaces.py` y `generar_enlaces.sql`, que corren en su Mac y escriben en Neon desde el Windows. La coordinación no genera enlaces en este sprint | SE_SOSTIENE |
| AD-205 | Tabla `acceso.enlace_activacion` con `expira_en`, tope de 14 días, `ck_enlace_activacion_uso` y `uq_enlace_activacion_pendiente`, sin reutilizar `acceso.codigo_acceso` | SE_SOSTIENE con ajustes |
| AD-206 | El token es `secrets.token_urlsafe(32)` en la Mac y la base guarda su SHA-256 en hexadecimal, con una prueba de que el de Python y el de PostgreSQL coinciden | SE_SOSTIENE |
| AD-207 | Vigencia de 7 días por omisión, un solo uso y un solo pendiente por cuenta. El enlace nuevo anula los pendientes en la misma transacción | SE_SOSTIENE |
| AD-208 | La aplicación escribe la credencial solo con una función `SECURITY DEFINER` del dueño. Se aplica como AD-220, AD-221 y AD-223 | CAMBIAR, resuelta |
| AD-209 | `acceso.consultar_enlace(p_token text)` devuelve el correo o NULL y no escribe | SE_SOSTIENE con la firma por token |
| AD-210 | El token viaja en el fragmento de la dirección del Front y en el cuerpo de los POST. Se aplica como AD-225 y el riesgo del historial global queda escrito | DUDOSA, resuelta |
| AD-211 | Rutas 26 y 27 públicas con la raíz `/api/activacion`, en la lista cerrada de BR-ACCESO-10 y con `Cache-Control: no-store` | SE_SOSTIENE |
| AD-212 | La ruta 27 abre la sesión en una sola transacción y cierra la sesión previa que el navegador traiga | SE_SOSTIENE con la sesión previa |
| AD-213 | Contraseña de 15 a 128 caracteres y distinta del correo, con 422 de detalle propio en la ruta (D-86) | CAMBIAR, resuelta |
| AD-214 | Una cuenta con contraseña recibe enlace solo con `--incluir-con-clave`, y el enlace usado la reemplaza y cierra sus sesiones | SE_SOSTIENE |
| AD-215 | `asignar_claves.py` queda solo para cuentas `@example.invalid`. Se aplica con AD-232 | SE_SOSTIENE |
| AD-216 | Salida en una carpeta nueva por corrida, fuera de git, con archivos por cuenta y un `resumen.csv` sin tokens. Se aplica con AD-230 | SE_SOSTIENE con ajustes |
| AD-217 | Q24 en `pruebas.sql` y `controles_neon.sql`, ampliada a dos motivos y sin correos | SE_SOSTIENE ampliada |
| AD-218 | V1_18 y `crear_rol_app.sql` en develop y en la rama principal desde el Windows, con respaldo previo y `herramientas_neon/migrar_018.sh` | SE_SOSTIENE |
| AD-219 | Orden de publicación completo, V1_18 en develop, Back en develop, Front en develop, humo local, V1_18 en la principal, Back en Production, Front en Production y `generar_enlaces.py` en la principal | CAMBIAR, resuelta |
| AD-220 | `acceso.activar_cuenta(p_token text, p_hash_clave text)` recibe el token y calcula el hash adentro, porque un hash expuesto sería una credencial | Del crítico, se aplica |
| AD-221 | V1_18 hace `REVOKE ALL … FROM PUBLIC` sobre las dos funciones y concede EXECUTE solo a `abet_app`. Los bloques DO de `crear_rol_app.sql` y `crear_roles_lectura.sql` lo comprueban | Del crítico, se aplica |
| AD-222 | `crear_rol_app.sql` exige que el conjunto de funciones de `acceso` que el rol ejecuta sea exactamente las dos nuevas | Del crítico, se aplica |
| AD-223 | Higiene de la función, `search_path = pg_catalog, pg_temp`, nombres con esquema, sin SQL dinámico, VOLATILE y una sola hora `clock_timestamp()` después del bloqueo | Del crítico, se aplica |
| AD-224 | El Argon2id se calcula solo con un enlace vigente. La ruta 27 consulta primero y responde 410 sin hash si el enlace no sirve | Del crítico, se aplica |
| AD-225 | El Front lee `#/activar/<token>` al cargar el módulo, guarda el token solo en memoria, reemplaza el fragmento antes de cualquier petición y muestra P11 fuera del árbol de la sesión | Del crítico, se aplica |
| AD-226 | `vercel.json` suma `Referrer-Policy: no-referrer` y `Content-Security-Policy: frame-ancestors 'none'` para toda ruta | Del crítico, se aplica |
| AD-227 | Respuestas distintas por estado, 404 para desconocido y 410 con un texto para vencido y otro para usado | Descartada, queda como alternativa de J-125. Se aplica el 410 único |
| AD-228 | Nombres únicos, `expira_en`, `/api/activacion`, `--incluir-con-clave`, marcas `ENLACES_*` y P11 «Activar cuenta» | Del crítico, se aplica |
| AD-229 | Q25 informativa, fuera de la suma de ceros, que cuenta las contraseñas de personas reales que ningún enlace reemplazó | Del crítico, se aplica |
| AD-230 | La herramienta crea la carpeta con 700 y los archivos con 600, los verifica, rechaza un destino con `.git` en un ancestro y trae `--limpiar` | Del crítico, se aplica |
| AD-231 | `generar_enlaces.py` admite cuentas COORDINADOR además de PROFESOR | Del crítico, se aplica |
| AD-232 | Se retira `herramientas_neon/asignar_claves.py` y queda solo la versionada | Del crítico, se aplica |
| AD-233 | Las rutas viven en `app/rutas/activacion.py` y su lógica en `app/activacion.py`, que reutiliza `app/sesion.py` sin cambiar el ingreso | Del líder |
| AD-234 | La prueba de dos usos simultáneos usa dos conexiones de psycopg, la primera con la fila bloqueada en una transacción abierta y la segunda en un hilo | Del líder |
| AD-235 | El humo local usa `scripts/api_local.sh --sin-https` en el puerto 8000 y Vite en el 5173, nunca el 8765 ni el 5183 | Del líder |

## Riesgos

- **Safe Links de Microsoft.** Microsoft reescribe la dirección de un enlace de un correo de la ULima con su fragmento y la abre para analizarla, y por eso ve el token. Abrir el enlace no lo gasta, porque la consulta no escribe (escenario «Abrir el enlace no lo gasta»), y el enlace de un solo uso acota el daño.
- **Rutas públicas sin límite de peticiones.** Las rutas 26 y 27 no tienen límite. La consulta cuesta un acceso por índice, el Argon2id solo corre con un enlace vigente (AD-224) y adivinar un token de 256 bits es inviable. El límite queda diferido.
- **Registro de sentencias de Neon.** Un registro de sentencias de Neon guardaría el token como parámetro de la consulta si alguien lo activa. Nadie lo activa para esta aplicación, y las funciones reciben el token y no su hash por AD-220, así que la protección es que el registro permanezca apagado.
- **Copiar develop desde la principal.** Una copia de develop desde la principal trae a la vista previa los enlaces pendientes de Production. Quien copie develop anula esos enlaces en la copia antes de usarla.
- **Reactivar una cuenta dada de baja.** Reactivar una cuenta dada de baja revive su enlace vigente. Q24 muestra el enlace pendiente de una cuenta de baja, y deja de mostrarlo cuando la cuenta se reactiva.
- **Archivos de enlaces y Time Machine.** Los archivos de enlaces entran a Time Machine mientras existan. `--limpiar` los borra al vencer, y Jefferson excluye de Time Machine la carpeta de salida.
- **Historial del navegador.** `history.replaceState` quita el token de la dirección pero no borra la visita del historial global, que puede guardar la dirección con el fragmento. El enlace de un solo uso lo acota.
- **Texto de P1 en la vista previa.** El texto nuevo de P1 cambia lo que ven los profesores de Química en la vista previa mientras `develop` esté congelada hasta el 2026-12-12. Viaja con las P2 y se informa a Jefferson antes de fusionarlo (T003 y T080).
- **Cuentas reales con contraseña asignada.** Las 5 cuentas reales de Production siguen con la contraseña que Jefferson asignó hasta que cada una use su enlace (D-84, J-123). Q25 cuenta cuántas quedan.
- **Migración de la rama principal.** `migrar_neon.sh` se detiene en Q22 con 1 fila en la rama principal hasta la T086 de la spec 016, así que `migrar_018.sh` termina con la salida 3 y se reanuda con `DESDE_PASO=3`.
- **Falla al escribir los archivos.** Si la escritura falla después de guardar en la base, la herramienta lo dice, y la corrida se repite con `--aplicar`, que anula el pendiente y genera otro.
- **Coordinación diferida.** Hasta que exista la épica de la coordinación, solo Jefferson genera enlaces y la coordinación pide uno nuevo a Jefferson (D-83).

## Pruebas y especificaciones existentes que cambian

La lista sale de la sección 7 de la síntesis y de los hallazgos del grep en la copia `wt/back-018`.

| Qué | Cambio |
| --- | --- |
| `tests/rutas_registradas.py` | `PUBLICAS` pasa de cuatro a seis rutas, y `tests/test_rutas_protegidas.py` sigue recorriendo las demás con sesión |
| `db/pruebas/pruebas.sql` y `db/plataforma/neon/controles_neon.sql` | Q24 y Q25 y el mensaje final «Q01 a Q14 y Q16 a Q24 devuelven 0 filas.», con la lista de controles que compara el bloque DO |
| `db/pruebas/probar_rol_app.sql` | El último caso es P49 (P44 a P47 son de `coordinacion_alcance` y P48 y P49 de `usuario_autorizado`) y el último bloque es N08, así que no existen casos P50 en adelante. Los casos de la 018 toman el N libre siguiente, N09 en adelante |
| `tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py` | Se reescribe, porque la bandera de correos reales de la 016 deja de existir (US-171) |
| `tests/spec013/arreglos_de_pantalla.test.tsx` línea 318 | Cambia con el texto de P1 (D-85) |
| `tests/aceptacion/pasos/test_lectura_gherkin_es.py` | Tiene una lista fija `_POR_ARCHIVO` de `.feature` registrados y una prueba por spec. Los `.feature` de la 018 no la rompen mientras no se registren, y T010 los registra con su conteo |
| `db/herramientas/cargar_programacion.py` líneas 72 y 398, `tests/test_cargar_programacion.py` línea 51 y `specs/006-programacion-docente/aceptacion/programacion_docente.feature` línea 96 | Dicen «Los usuarios nuevos no tienen contraseña. Asígnela con asignar_claves.py o con el código por correo.». Cambiarlo para mencionar el enlace es opcional y lo decide Jefferson en T039, porque el texto se prueba en tres archivos |
| `specs/features/acceso/acceso.spec.md` | BR-ACCESO-21 a BR-ACCESO-26 y los cambios fechados de BR-ACCESO-10, BR-ACCESO-16 y BR-ACCESO-19 |
| `src/App.tsx` línea 101 | `pantallaDeLlegada` no cambia de comportamiento, y P11 la usa con el rol de la respuesta de la ruta 27 |

## Nota de procedimiento de D-87

Cuando los profesores escriben su propia contraseña, Jefferson ya no puede subir con la cuenta de cada uno. La carga que sube con el export que le pasa la coordinación sigue este orden, sin código nuevo.

1. El profesor sube su archivo tras activar su cuenta, que es la opción preferida.
2. Si el enlace todavía no se envió, Jefferson sube con la cuenta del profesor antes de enviárselo, que es la opción transitoria.
3. Si el profesor ya activó y no puede subir, Jefferson usa `python -m abet_carga cargar … --correo <profesor>` desde el Windows, que hoy pide instalar las dependencias con su permiso.

En los casos 2 y 3 Jefferson anota fuera de git el `carga_id`, la fecha y el correo, porque `abet.carga.subida_por` y la hoja «Constancia» del R-17 dirán el profesor y no quien subió. La columna `abet.carga.subida_con` queda diferida. Las alternativas de D-87, una cuenta COORDINADOR de Jefferson con filas en `acceso.docente_seccion` o que el Director suba sin fila, cambian D-11, BR-ACCESO-08 y BR-ACCESO-17 y quedan fuera de esta spec.

## Contrato de la API que copia el Front

El texto de esta sección entra a `docs/03-api/contrato.md` del Front como sección 21 y a `docs/specs/api-contracts.md` como una fila por ruta (T012). Nacen dos rutas públicas, la 26 y la 27, y no cambia ninguna de las rutas 1 a 22. La spec 011 reserva las rutas 23 a 25 y la sección 17. Todo error responde `{ "detail": "mensaje" }`, sin código, como en las secciones anteriores.

---

## 21. Rutas de la spec 018, activación de la cuenta por enlace

### 21.1 Resumen

| Ruta | Qué hace | Sesión |
| --- | --- | --- |
| 26 `POST /api/activacion/consulta` | Dice a qué correo pertenece un enlace vigente, sin gastarlo | No la pide |
| 27 `POST /api/activacion` | Guarda la contraseña de la cuenta del enlace, gasta el enlace y abre la sesión | No la pide |

Las dos rutas son públicas y entran a la lista cerrada de BR-ACCESO-10. Reciben el token solo en el cuerpo, nunca en el camino ni en la consulta, responden con `Cache-Control: no-store`, no leen ni escriben `acceso.intento_fallido` y no registran el token, su hash ni la contraseña. La dirección que Jefferson envía es `<dirección del Front>/#/activar/<token>`, y el Front la lee del fragmento, que el navegador no envía al servidor.

### 21.2 Mensajes

| Clave | Texto | Dónde |
| --- | --- | --- |
| `ENLACE_NO_SIRVE` | Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo que lo trajo para pedir uno nuevo. | 410 de las rutas 26 y 27 |
| `CONTRASENA_LARGO` | La contraseña debe tener entre 15 y 128 caracteres. | 422 de la ruta 27 |
| `CONTRASENA_CORREO` | La contraseña no puede ser su correo. | 422 de la ruta 27 |

Los textos «Las dos contraseñas no coinciden.», «No se pudo comprobar el enlace. Intente de nuevo.», «Para activar su cuenta, abra otra vez el enlace desde su correo.» y «No se pudo activar la cuenta. Intente de nuevo.» son solo del Front y no los devuelve la API.

### 21.3 `POST /api/activacion/consulta`

```jsonc
// Pedido. El token tiene de 1 a 128 caracteres.
{ "token": "..." }

// Respuesta 200, enlace vigente de una cuenta activa
{ "correo": "docente410@example.invalid" }

// Respuesta 410, enlace vencido, usado, anulado, desconocido o de una cuenta dada de baja
{ "detail": "Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo que lo trajo para pedir uno nuevo." }
```

| Código | Cuándo |
| --- | --- |
| 200 | El enlace sirve. La consulta no cambia ninguna fila |
| 410 | El enlace no sirve, con el mismo cuerpo en todos los casos y sin cookies |
| 422 | `{ "detail": "La petición no tiene la forma esperada." }` ante un cuerpo sin `token`, con un campo de más, o con un token vacío o de más de 128 caracteres |

### 21.4 `POST /api/activacion`

```jsonc
// Pedido. La contraseña tiene a lo sumo 1024 caracteres de forma y de 15 a 128 de regla.
{ "token": "...", "contrasena": "..." }

// Respuesta 200, con las cookies abet_sesion (HttpOnly, Secure, SameSite=Lax, 12 horas) y abet_hay_sesion=1
{ "correo": "docente410@example.invalid", "rol": "PROFESOR" }
```

El orden de la ruta es fijo. Primero consulta el enlace, y si no sirve responde 410 sin calcular ningún hash. Después valida el largo y el correo. Calcula el Argon2id solo entonces, y en una sola transacción guarda la credencial, gasta el enlace, vence las sesiones de la cuenta, vence la sesión de la cookie `abet_sesion` que traiga la petición y abre la sesión nueva. Una falla de la base deshace todo y responde el 500 genérico.

| Código | Cuándo |
| --- | --- |
| 200 | La cuenta queda activada. `rol` es `PROFESOR` o `COORDINADOR`, y el Front navega a «Mis secciones» o a Avance |
| 410 | El enlace no sirve en la consulta previa o en la función, por ejemplo si lo gastó otro dispositivo, con el mismo cuerpo que la ruta 26 |
| 422 | `{ "detail": "La contraseña debe tener entre 15 y 128 caracteres." }`, `{ "detail": "La contraseña no puede ser su correo." }` (sin distinguir mayúsculas, tras recortar espacios) o el 422 genérico de forma |

Una cuenta que ya tenía contraseña recibe 200 igual, y su contraseña vieja deja de servir. La respuesta no revela si la había.

### 21.5 La pantalla P11 «Activar cuenta»

El Front lee `#/activar/<token>` al cargar el módulo, antes de pedir la ruta 2, guarda el token solo en memoria, lo reemplaza por `#/activar` con `history.replaceState` antes de cualquier petición y muestra P11 fuera del árbol de la sesión, aunque haya una sesión abierta. P11 pide la ruta 26 al abrir. Con un enlace vigente muestra el correo de solo lectura, «Contraseña nueva» y «Repita la contraseña», y pide la ruta 27 solo si las dos coinciden. Con un 410 muestra `ENLACE_NO_SIRVE` sin campos y con el botón «Ir a ingresar». Con un error de red, un 404 o un 500 muestra «No se pudo comprobar el enlace. Intente de nuevo.» con «Intentar de nuevo». Recargar la página, que ya no trae el token, muestra «Para activar su cuenta, abra otra vez el enlace desde su correo.».

### 21.6 Cabeceras de `vercel.json`

Para toda ruta del Front, `Referrer-Policy: no-referrer` y `Content-Security-Policy: frame-ancestors 'none'`.
