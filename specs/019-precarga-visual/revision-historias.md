# Historias candidatas y plan previo a la auditoría de la precarga visual

**Fecha**: 2026-12-10
**Spec**: `spec.md` de esta carpeta, que nace de la auditoría de esta revisión
**Estado**: fase 2, auditoría cerrada con tres lentes, el crítico de arquitectura y el crítico de completitud. Las candidatas y el plan previo de la fase 1 quedan como estaban
**Entrada**: 14 historias candidatas (C-185 a C-198) escritas desde cuatro ángulos, que son el profesor que abre P2, la coordinación que recorre P7 y el menú, la sesión y la privacidad de lo que se recuerda, y la accesibilidad y el sistema de diseño
**Fuentes**: el pedido de Jefferson del 2026-12-10, la medición del mismo día y el código de `develop` del Front en 099b769 (`src/App.tsx`, `src/servicios/api.ts`, `src/servicios/secciones_del_profesor.ts`, `src/pantallas/MisSecciones.tsx`, `Cargas.tsx`, `MisLogros.tsx`, `Avance.tsx`, `ResultadoCarga.tsx`, `src/componentes/Espera.tsx` y `src/componentes/tablero/PantallaDelTablero.tsx`), `design-system/abet-ulima/MASTER.md` y, en el Back, `app/rutas/periodos.py`, `app/rutas/secciones.py` y `app/configuracion.py` en 912563f

Privacidad de este archivo. Ningún correo ni nombre de persona real entra a git. Los ejemplos usan `docente410@example.invalid` y `coordinacion@example.invalid`, y las secciones de los escenarios son inventadas.

## Input (pedido literal de Jefferson, 2026-12-10)

> es incomodo ver como carga, deseo que ya todo lo visual esté precargado por favor
> averigua como lograr eso

Tras la investigación, Jefferson elige las tres primeras opciones propuestas.

> hazlo, implementa los tres primeros

Las tres opciones son pedir todo a la vez, no volver a cargar lo que ya se vio mientras la pestaña sigue abierta y un esqueleto con la forma de las tarjetas en lugar del aviso «Cargando secciones». La cuarta, que la base de Neon no se duerma, queda fuera porque pide un plan de pago.

## Diagnóstico medido el 2026-12-10

La medición usa `curl` desde Lima contra Production y la API de Neon en modo de lectura.

- El borde de Vercel atiende en gru1 y las funciones del Front y del Back corren en iad1. La base de Neon (`floral-term-99322123`) está en aws-us-east-1, junto a iad1, con 0,25 CU y el sueño de 5 minutos del plan Free.
- Cada petición a `/api` tarda de 0,25 a 0,55 s desde Lima, medida como tiempo hasta el primer byte menos el apretón de manos de TLS, y cada una abre una conexión nueva a la base (`app/configuracion.py`, `conexion`).
- Al abrir `#/secciones` con sesión, App pide la ruta 2 y la 18 juntas y no dibuja nada en `main` hasta que vuelven las dos. Después P2 pide la ruta 4 y, solo cuando esta vuelve con secciones, la ruta 8. Son tres esperas en serie, de 0,8 a 1,6 s en caliente, más el despertar de la base y el arranque en frío de la función, que esta medición no separa.
- P5 pide otra vez la ruta 4 y la 8 con el mismo periodo, y P6 y P7 piden la 12 y la 17 al montarse. Volver a una pantalla ya vista repite su espera completa.

## Objetivo del sprint

El profesor y la coordinación ven el armazón de la pantalla desde el primer dibujo y sus datos en una sola espera de red al abrir la aplicación. Una pantalla ya vista en la pestaña aparece al instante al volver, y ningún dato recordado sobrevive a la sesión ni sale de la memoria de la pestaña. La API, la base y el contrato de las rutas no cambian.

## Numeración calculada

La épica continúa la numeración (EP-19). Las candidatas siguen desde C-185, porque la spec 011 llega a C-184, y las historias desde US-190, porque la 011 reserva hasta US-189. Las decisiones de la carrera siguen desde D-88, las de Jefferson desde J-133 y las del crítico y del líder desde AD-253. Los requisitos siguen desde FR-082, los criterios desde SC-054 y las tareas desde T100. Esta spec no crea rutas, migraciones, controles ni pantallas.

## Método previsto

Tres lentes intentan refutar cada candidata (necesidad, solapamiento y tamaño, verificabilidad contra el código real del Front), y un crítico de arquitectura juzga las decisiones técnicas del plan previo. Las lentes trabajan por separado y sin ver los veredictos de las otras. La lista final sale de sus votos.

## Candidatas desde el profesor que abre P2

### C-185. Al abrir la aplicación con sesión, los datos de la pantalla de la dirección salen junto con la ruta 2 y la 18

Con la cookie compañera `abet_hay_sesion`, App pide en el mismo instante la ruta 2, la ruta 18 y las rutas de la pantalla que nombra el fragmento, sin periodo, que es el vigente de la API (`app/rutas/secciones.py` usa `PERIODO_VIGENTE` sin periodo). Para `#/secciones` y `#/cargas` son la ruta 4 y la 8, para `#/logros` la 12 y para `#/avance` la 17. Si la ruta 18 elige el vigente, la pantalla toma esas respuestas y no vuelve a pedirlas. Si elige otro periodo, o el fragmento no nombra una pantalla de datos, la pantalla pide lo suyo como hoy. Ninguna de estas peticiones anticipadas avisa el vencimiento de la sesión, igual que la ruta 18 del arranque.

```gherkin
# language: es
Escenario: P2 recargada sale con una sola espera de red
  Dado la cookie abet_hay_sesion y el fragmento "#/secciones"
  Y la ruta 18 que responde vigente "2026-2" y periodos ["2026-2"]
  Cuando la aplicación arranca
  Entonces las rutas 2, 18, 4 y 8 salen antes de que vuelva cualquiera de ellas
  Y P2 dibuja sus tarjetas sin pedir otra vez la ruta 4 ni la 8

Escenario: con otro periodo elegido, P2 pide el suyo
  Dado la ruta 18 que responde vigente "2026-2" y periodos ["2026-1"]
  Cuando la aplicación arranca en "#/secciones"
  Entonces P2 pide la ruta 4 y la 8 con periodo "2026-1"
  Y no muestra lo que trajo la ruta 4 sin periodo
```

Toca `src/App.tsx` (efecto de arranque y `periodosRef`), `src/servicios/api.ts` (pedidos sin aviso) y un servicio nuevo de memoria de la pestaña. Pantallas P2, P5, P6 y P7.

### C-186. P2 del profesor pide la ruta 4 y la ruta 8 al mismo tiempo

Hoy `seccionesDelProfesor` espera la ruta 4 y recién con alguna sección pide la 8. La candidata las pide juntas y, con la ruta 4 vacía, ignora la respuesta de la 8. El escenario 5 de US-59 de la spec 007, «no pide la ruta 8», cambia con fecha. Una falla de la ruta 8 sigue sin mensaje, como pide FR-002 de la spec 007.

```gherkin
Escenario: P2 pide las dos rutas juntas
  Dado el profesor "docente410@example.invalid" en P2
  Cuando P2 pide sus datos
  Entonces la ruta 8 sale antes de que vuelva la ruta 4

Escenario: sin secciones, la respuesta de la ruta 8 no cambia P2
  Dado la ruta 4 vacía y la ruta 8 con una carga RECHAZADA
  Entonces P2 dice «No tiene secciones asignadas en este periodo.» y ninguna tarjeta
```

Toca `src/servicios/secciones_del_profesor.ts` y sus pruebas de la spec 007.

### C-187. Al ingresar en P1 o activar en P11, la pantalla de llegada pide sus datos junto con la ruta 18

Tras el 200 de la ruta 1 o de la 27, el rol ya se conoce, así que App pide la ruta 18 y los datos de la pantalla de llegada (P2 para el PROFESOR, P7 para el COORDINADOR) en el mismo instante, sin periodo, con la misma regla de C-185 para usar o descartar esas respuestas.

```gherkin
Escenario: el profesor ingresa y P2 llega con una sola espera más
  Dado P1 sin sesión
  Cuando "docente410@example.invalid" ingresa con su contraseña
  Entonces la ruta 18, la 4 y la 8 salen antes de que vuelva cualquiera de ellas
```

Toca `src/App.tsx` (`abrirSesion`, `alIngresar` y `alActivar`).

## Candidatas desde la coordinación que recorre P7 y el menú

### C-188. Una pantalla ya vista en la pestaña aparece al instante al volver y se actualiza sin aviso

P2, P5, P6 y P7 guardan en la memoria de la pestaña la última respuesta de sus rutas por periodo. Al volver a una de ellas, la pantalla dibuja esa respuesta en el primer render, sin esqueleto, y pide otra vez sus rutas. Si la respuesta nueva difiere, reemplaza lo dibujado sin aviso, sin mover el foco y sin desplazar la página. La memoria vive solo en una variable del módulo, nunca en `localStorage`, `sessionStorage`, IndexedDB ni `history.state`, y se pierde al recargar.

```gherkin
Escenario: volver a P2 desde P5 no muestra espera
  Dado P2 ya dibujada con la sección 410
  Cuando el profesor abre «Cargas» y vuelve a «Mis secciones»
  Entonces la tarjeta de la 410 está en el primer render de P2
  Y P2 pide otra vez la ruta 4 y la 8

Escenario: la memoria no sale del módulo
  Dado P2, P5, P6 y P7 ya vistas
  Entonces localStorage, sessionStorage e IndexedDB no tienen claves de la aplicación
```

Toca un servicio nuevo de memoria de la pestaña y las cuatro pantallas.

### C-189. Tras dibujar la pantalla de llegada, las otras pantallas de lista del menú se precargan en segundo plano

Cuando la pantalla de llegada termina de dibujar sus datos, App pide en segundo plano las rutas de las otras pantallas de lista del menú del rol que todavía no están en la memoria, una vez por sesión y periodo. Para el PROFESOR son la ruta 12 (P6), porque la 4 y la 8 de P5 ya están. Para la COORDINACIÓN son la 4, la 8 y la 12. Las pantallas del tablero (P8 a P10) no se precargan.

```gherkin
Escenario: «Ver mis logros por SO» abre sin espera
  Dado el profesor con P2 ya dibujada
  Cuando pasa un momento sin que pulse nada
  Entonces la ruta 12 se pidió una vez
  Y al abrir P6 sus logros están en el primer render
```

Toca `src/App.tsx` y el servicio de memoria.

### C-190. Una actualización que falla deja lo que ya se ve, y sin nada que mostrar el error sale como hoy

Si la pantalla dibuja una respuesta de la memoria y su pedido nuevo falla con un error distinto del 401, lo dibujado queda sin mensaje. Si no había nada en la memoria, el error se muestra como hoy. El 401 sigue su camino de siempre, que vacía la memoria y lleva a P1.

```gherkin
Escenario: la ruta 4 falla al volver a P2
  Dado P2 con la 410 en la memoria
  Y la ruta 4 que responde 500
  Cuando el profesor vuelve a P2
  Entonces la tarjeta de la 410 sigue y no hay mensaje de error
```

## Candidatas desde la sesión y la privacidad de lo que se recuerda

### C-191. La memoria se vacía al salir, al ingresar, al activar, con el 401 y al cambiar de generación de sesión

Las entradas de la memoria llevan la generación de sesión de `api.ts` con que se pidieron, y una entrada de otra generación no se lee. «Salir», un ingreso nuevo, la activación de P11 y el aviso de sesión vencida vacían la memoria completa, igual que `olvidarTodo` vacía la memoria del tablero (AD-242 de la spec 011).

```gherkin
Escenario: otra cuenta no ve lo que vio la anterior
  Dado P2 de "docente410@example.invalid" ya vista
  Cuando sale y entra "coordinacion@example.invalid"
  Entonces el primer render de su pantalla no tiene ninguna sección de la cuenta anterior
```

### C-192. Toda escritura confirmada vacía la memoria

Una petición que no es GET y que responde con éxito (subir o reemplazar un export, guardar un borrador, declarar, activar, cerrar la sesión) vacía la memoria antes de devolver su respuesta, para que ninguna pantalla muestre un estado anterior a esa escritura.

```gherkin
Escenario: tras subir, P2 no muestra «Sin carga»
  Dado P2 con la 410 «Sin carga» en la memoria
  Cuando el profesor sube un export de la 410 y vuelve a P2
  Entonces P2 no dibuja «Sin carga» en ningún render
```

Toca `src/servicios/api.ts` (`pedir`).

### C-193. La precarga no amplía lo que el Front pide ni lo que muestra a cada rol

Las peticiones anticipadas usan solo rutas que la pantalla de llegada o el menú del rol ya pedirían, con el mismo alcance de la API. La coordinación no recibe las líneas del profesor en P2 aunque la ruta 8 esté en la memoria (FR-002 de la spec 007).

## Candidatas desde la accesibilidad y el sistema de diseño

### C-194. P2 muestra un skeleton loader con la forma de sus tarjetas en lugar del aviso «Cargando secciones»

Mientras P2 no tiene datos, ocupa su lugar un skeleton loader de dos tarjetas con el alto, el borde y el relleno de la tarjeta de sección, con cajas `papel` sobre `superficie`, como el esqueleto de la meta de P4 (US-125 de la spec 015). El texto «Cargando secciones» queda para el lector de pantalla en una región con `role="status"` y `aria-busy`, y las cajas van con `aria-hidden`. Las cajas laten solo con `motion-safe`.

```gherkin
Escenario: P2 espera sin el aviso naranja
  Dado la ruta 4 que todavía no responde
  Entonces P2 muestra dos cajas con la forma de la tarjeta de sección
  Y el lector de pantalla oye «Cargando secciones»
  Y no se ve el recuadro con borde institucional
```

Toca `src/pantallas/MisSecciones.tsx` y un componente nuevo de esqueleto.

### C-195. P5, P6 y P7 muestran su propio skeleton loader

Cada una con la forma de su contenido, que son las tarjetas de carga de P5, las tarjetas de SO de P6 y la tarjeta del resumen más las secciones por curso de P7, con su texto de espera de hoy para el lector de pantalla.

### C-196. El armazón aparece desde el primer dibujo mientras responden la ruta 2 y la 18

Con la cookie compañera, la cabecera reserva la fila del menú con cajas del esqueleto y `main` muestra el título y el esqueleto de la pantalla del fragmento, para que nada salte cuando llega la sesión. El texto «Cargando» sigue para el lector de pantalla.

### C-197. P4 (constancia) y P8 a P10 muestran un skeleton loader en lugar del aviso

### C-198. Un humo con Playwright comprueba la espera única y las capturas a 375 y 1100 px

Con la API simulada de `e2e/api_simulada.ts` y un retraso fijo por ruta, el humo comprueba que las rutas 2, 18, 4 y 8 salen juntas al recargar `#/secciones`, que ningún render muestra el aviso naranja, que volver a P2 desde P5 no muestra esqueleto y que el esqueleto se ve igual a 375 y a 1100 px.

## Plan previo a la auditoría

1. Un servicio nuevo, `src/servicios/precarga.ts`, guarda por clave de ruta y periodo la promesa en curso y la última respuesta, con la generación de sesión. Normaliza el periodo, de modo que «sin periodo» y el vigente que devuelve la ruta 18 son la misma clave.
2. `api.ts` vacía la memoria en toda respuesta exitosa que no es GET y en el cambio de generación.
3. `App.tsx` lanza la precarga de la pantalla del fragmento junto con la ruta 2 y la 18, y la de la pantalla de llegada al ingresar o activar. Tras dibujar la de llegada, precarga en segundo plano las demás pantallas de lista del menú.
4. P2, P5, P6 y P7 leen la memoria en su estado inicial y piden siempre sus rutas a través de ella.
5. Un componente `Esqueleto` reemplaza a `Espera` en las pantallas de lista. `Espera` sigue en P11, donde el MASTER.md pide no reservar el alto del formulario.
6. El MASTER.md, `docs/01-arquitectura/frontend.md` y `docs/03-api/contrato.md` del Front registran el cambio, y las rutas de la API no cambian.

Riesgo conocido. La generación de sesión de `api.ts` sube solo con un ingreso confirmado, así que el arranque con la cookie y la sesión vencida comparten generación 0. La precarga del arranque no debe avisar el 401 ni dejar entradas que sobrevivan al 401 de la ruta 2.

## Auditoría de las candidatas

Cada lente califica cada candidata con SOBREVIVE, CORREGIR, FUSIONAR, PARTIR, REFUTADA o MOVER_A_DESPUES y da su razón. Las tablas resumen la razón con la evidencia por archivo y línea del Front en 099b769 (rutas relativas a la raíz del Front, salvo que digan otra cosa). El detalle completo vive en las notas de trabajo fuera del repositorio. Ninguna lente refuta una candidata.

### Lente de necesidad

| ID | Veredicto | Razón corta | Corrección |
| --- | --- | --- | --- |
| C-185 | CORREGIR | La exige la opción 1. Hoy App pide la ruta 2 y la 18 juntas (`src/App.tsx:247` y `:259`), pero P2 monta solo con `periodoListo` (`App.tsx:426` y `:585`) y pide la 4 y después la 8 (`src/servicios/secciones_del_profesor.ts:18-22`). La candidata es ciega al rol, porque la ruta 17 da 403 al profesor (`tests/spec008/sistema_visual.test.tsx:172`) y `vistaDe` lo manda a P2 (`App.tsx:90`) | Absorber C-193 como escenarios propios, descartar sin mensaje lo que el rol no pide y deduplicar por promesa, porque el modo estricto de React (StrictMode) lanza dos efectos (`src/servicios/api.ts:74-75`). El escenario del otro periodo se queda, porque `periodoInicial` puede dar `periodos[0]` (`App.tsx:168-170`) |
| C-186 | SOBREVIVE | Es la otra mitad de «pedir todo a la vez». La espera de la 4 y luego la 8 ocurre en cada entrada a P2 por el menú (`secciones_del_profesor.ts:18-22`), así que C-185 no la cubre, y la falla de la 8 sigue callada (`:22`) | Ninguna. El cambio del escenario 5 de US-59 de la spec 007 queda fechado |
| C-187 | CORREGIR | Tras el ingreso la ruta 18 sale con el efecto de correo (`App.tsx:335-343`) y P2 monta recién con el periodo listo, así que el profesor espera la 18, la 4 y la 8 en serie. El diagnóstico solo midió la apertura con sesión | Dejar el ingreso por P1 (`alIngresar`, `App.tsx:368-379`) como segunda llegada de la misma precarga, con la regla de rol de C-185 |
| C-188 | SOBREVIVE | Es la opción 2 literal. P2, P5, P6 y P7 piden en cada montaje (`src/pantallas/MisSecciones.tsx:127-139`, `Cargas.tsx:14-22`, `MisLogros.tsx:196-204`, `Avance.tsx:126-134`), y el precedente de memoria de la pestaña existe (`src/servicios/memoria_tablero.ts:1-5`, AD-242) | Absorber C-190, elegir entre una variable del módulo y un `ref` de App, y poner en la clave la ruta, el periodo y el rol |
| C-189 | MOVER_A_DESPUES | Precargar pantallas que nunca se abrieron es una cuarta cosa, fuera de las tres opciones elegidas, y suma peticiones a una base Free que duerme a los 5 minutos | Moverla a una spec posterior, condicionada a medir la primera visita tras las tres opciones |
| C-190 | FUSIONAR | Sin ella C-188 empeora el producto, porque una revalidación fallida pondría un error sobre lo que ya se veía (`MisSecciones.tsx:135`) | Fusionar con C-188 como sus escenarios de falla |
| C-191 | SOBREVIVE | Guardar datos de una cuenta sin vaciarlos al salir o al cambiar de cuenta rompe las reglas 6 y 7 de `AGENTS.md` y el precedente AD-242 (`App.tsx:235`, `:278` y `:356`) | Quitar la generación de sesión de la historia, porque solo sube en `iniciarSesion` (`api.ts:264`) y no con `activarCuenta` (`api.ts:281-292`), y vaciar en los mismos puntos de App, incluida la activación (`App.tsx:382`) |
| C-192 | SOBREVIVE | Sin ella P2 volvería con «Sin carga» tras una subida. La subida pasa por `pedir` (`api.ts:322`), y un rechazo de estructura responde 201 (`docs/03-api/contrato.md:87`) | Ninguna |
| C-193 | FUSIONAR | Es una restricción sin Gherkin, y FR-002 de la spec 007 ya existe | Repartirla como escenarios «no amplía» de C-185 y C-187, y sumar a C-188 que la ruta 8 recordada no se muestra a la coordinación en P2 |
| C-194 | SOBREVIVE | Es la opción 3 textual. El patrón ya existe (`EsqueletoDeLaMeta`, `src/pantallas/ResultadoCarga.tsx:77-92`) y el MASTER.md lo admite (`design-system/abet-ulima/MASTER.md:65` y `:77`) | Ninguna |
| C-195 | CORREGIR | «Todo lo visual» abarca P5, P6 y P7, que siguen con el aviso naranja (`Cargas.tsx:31`, `MisLogros.tsx:213`, `Avance.tsx:158`), pero la candidata no trae Gherkin y cambia pruebas (`tests/spec008/sistema_visual.test.tsx:343`) | Un escenario por pantalla, el texto de espera de hoy en `sr-only` y el componente de C-194 |
| C-196 | MOVER_A_DESPUES | Choca con la enmienda del 2026-12-07 del registro de decisión de arquitectura ADR-004, que deja `main` vacío mientras responden la 2 y la 18 (`docs/01-arquitectura/frontend.md:475`, `tests/App.test.tsx:371-383`), y la forma del menú depende del rol (`App.tsx:472-529`) | Fuera del sprint. Si el vacío sigue tras medir, una enmienda del ADR-004 con su decisión sobre la cookie vencida |
| C-197 | MOVER_A_DESPUES | No tiene cuerpo ni Gherkin. P8 a P10 son un lienzo de 16 por 9 sin tarjetas (`App.tsx:430-432`, `src/componentes/tablero/PantallaDelTablero.tsx:114`) y P4 espera solo cuando se entra sin constancia | Una historia por pantalla cuando se haga, empezando por P4 |
| C-198 | CORREGIR | Es verificación y no una historia, pero hace falta. Los escenarios visuales a 375 y 1100 px son práctica del repo (`frontend.md:528`, `e2e/visual.spec.ts`) | Bajarla a tarea y criterio, con la simultaneidad en Vitest y solo el esqueleto y la ausencia del aviso naranja en Playwright |

Riesgos de la lente. La generación de sesión no basta como sello (`api.ts:264`). Con la cookie vencida, las precargas del arranque reciben 401 y no deben quedar ni avisar (`api.ts:244`). StrictMode dobla cada petición sin deduplicar. Las pruebas que fijan el texto de espera y la ruta 8 de la lista vacía cambian con fecha. No se verifica cuánto gana cada cambio, porque la medición no separa el despertar de Neon ni el arranque en frío. Candidata nueva propuesta, que la activación vacíe la memoria aunque la generación no cambie, que pasa a US-193.

### Lente de tamaño

| ID | Veredicto | Razón corta | Corrección |
| --- | --- | --- | --- |
| C-185 | FUSIONAR (con C-187 y C-193) | Comparte con C-187 el mecanismo y solo cambia el disparador. Los pedidos de datos no aceptan `avisar=false`, que solo tiene `listarPeriodos` (`api.ts:349`), y la cookie `abet_hay_sesion` no trae el rol (`App.tsx:165-166`) | Una sola historia que absorbe C-187 (`App.tsx:232`, `:368` y `:382`) y la regla de alcance de C-193, con escenarios del fragmento ajeno al rol, de la ruta 18 que falla, del 401 de la ruta 2 y del 401 de una precarga con la ruta 2 en 200 |
| C-186 | SOBREVIVE | Es pequeña y se prueba sola. P5 ya pide la 4 y la 8 con `Promise.all` (`Cargas.tsx:45`) | Primera de la lista, solo para el PROFESOR (`MisSecciones.tsx:130-132`), con el negativo de la coordinación y la enmienda de FR-002 y del escenario 5 de US-59 |
| C-187 | FUSIONAR en C-185 | Dice textualmente que sigue la regla de C-185 | Pasa a C-185 como el ingreso y la activación, sin precargar en el camino de `retenido` (`App.tsx:372-376`) |
| C-188 | PARTIR | Mezcla dibujar desde la memoria, revalidar en silencio y la prohibición de almacenamiento, y contradice a C-185 sin una regla de frescura (`MisSecciones.tsx:127-139`, `Cargas.tsx:41-50`, `MisLogros.tsx:196-204`, `Avance.tsx:126-134`) | 188a «lo ya visto aparece al instante» con frescura y cambio de periodo (`App.tsx:434`), y 188b «la actualización es silenciosa» con C-190. La prohibición de almacenamiento pasa a C-191 |
| C-189 | CORREGIR | Tiene entidad propia, pero C-193 es su criterio negativo y no dice qué pasa al cambiar de periodo. No se verifica el tamaño de la ruta 8 de una coordinación | Absorber C-193, fijar el periodo, la falla sin mensaje y el 401, y probar con un contador de pedidos por ruta |
| C-190 | FUSIONAR | Es la rama de error de 188b (`MisSecciones.tsx:135`, `Avance.tsx:130`) | En 188b, con la falla parcial de P2, donde la ruta 4 vuelve y la 8 falla |
| C-191 | FUSIONAR (con C-192) | Las dos responden «cuándo la memoria deja de ser fiel». La generación solo sube con un ingreso (`api.ts:78` y `:264`), y el 401 de la ruta 2 del arranque no llega al oyente (`App.tsx:253-256` y `:274`) | Una historia con una época propia, nueve escenarios y respuestas tardías escalonadas como `tests/spec018/respuestas_tardias.test.tsx` |
| C-192 | FUSIONAR en C-191 | Es otra invalidación. `subirExport` responde 201 también con una carga RECHAZADA (`docs/03-api/contrato.md:87` y `:267`) | Pasa a C-191, con el negativo de una escritura que falla y la decisión sobre el PUT del borrador (`api.ts:430-457`) |
| C-193 | FUSIONAR | No tiene comportamiento propio | Escenarios negativos de C-185 y C-189 y un requisito transversal, «la precarga no pide ninguna ruta que el menú del rol no ofrezca» |
| C-194 | CORREGIR | «Con el alto de la tarjeta» no se mide en el entorno de pruebas jsdom, y las tarjetas de P2 cambian con el rol (`MisSecciones.tsx:161` y `:199-204`). Cambiar `Espera` rompe `tests/spec008/sistema_visual.test.tsx:339-343` y `tests/spec014/identidad_visual.test.tsx:187` | Contrato del componente Esqueleto con P2 como primer uso, forma por rol, alto en Playwright y clases en Vitest |
| C-195 | CORREGIR | Tres pantallas con formas distintas (`Cargas.tsx:60-117`, `MisLogros.tsx:213-270`, `Avance.tsx:158-175`) y sin Gherkin | Una historia con un Esquema por pantalla que remite al contrato de C-194 y conserva `esperaDeLogros` (`src/servicios/rotulos.ts:77-82`) |
| C-196 | PARTIR | Mezcla la cabecera y `main`, y las dos dependen del rol (`rotulos.ts:19-21`, `App.tsx:480-535`). `Titulo` toma el foco al montarse (`src/componentes/Titulo.tsx:5-8`) | 196a `main` con esqueleto y sin título, y 196b la fila del menú, con enmienda del ADR-004 |
| C-197 | PARTIR | P4 (`ResultadoCarga.tsx:168`) y el tablero (`PantallaDelTablero.tsx:114`) no tienen relación y ninguno es una lista de tarjetas | 197a P4 y 197b P8 a P10, candidatas a MOVER_A_DESPUES |
| C-198 | FUSIONAR | Sus cuatro comprobaciones pertenecen a otras historias, «se ve igual» no se verifica y `e2e/api_simulada.ts` no tiene retraso por ruta | Disolver en escenarios de Playwright y sumar la extensión del simulador como tarea, con `ANCHOS = [375, 1100]` de `e2e/visual.spec.ts:9` |

Riesgos de la lente. Propone 10 historias en orden de construcción, con C-186 antes de C-185 y la memoria que se vacía antes de la que dibuja, porque una memoria sin vaciado entre cuentas filtra datos de una sesión a la siguiente (Ley 29733, reglas 6 y 7 de `AGENTS.md`). Deja sin resolver FR-002 de la spec 007 frente a la ruta 8 del arranque sin rol conocido. No verifica el costo de cuatro pedidos simultáneos en frío. Nombra las pruebas que cambian (`tests/spec008/sistema_visual.test.tsx:339-343`, `tests/spec014/identidad_visual.test.tsx:187` y `:376`) y el riesgo del foco de `Titulo`. Candidatas nuevas propuestas, que pasan como escenarios y no como historias, el pedido en curso compartido entre pantallas, el fragmento ajeno al rol, la falla parcial de la ruta 8, el cambio de periodo y el 401 de una precarga con la ruta 2 en 200.

### Lente de verificabilidad

| ID | Veredicto | Razón corta | Corrección |
| --- | --- | --- | --- |
| C-185 | CORREGIR | Lo dicho del código es cierto (`App.tsx:247-261` y `:555-561`, y en el Back `app/rutas/secciones.py:54`, `resultados.py:118`, `avance.py:49`), pero no se construye como está. El rol es desconocido al arrancar, el fragmento vacío no se cubre (`App.tsx:137-139`), choca con C-188, no dice qué pasa con un 401 silencioso que una pantalla consume y el alias del vigente depende de `periodoInicial` (`App.tsx:168-170`) | Anticipar solo rutas válidas para los dos roles o enmendar FR-002, una regla de frescura, el aviso del 401 al consumirlo, no guardar fallas, deduplicar por clave y época, y escenarios de la ruta 18 que falla, de `periodos[0]`, del profesor con `#/avance` y de la coordinación con `#/secciones`. Solo cambia `tests/spec018/respuestas_tardias.test.tsx:37-58` |
| C-186 | CORREGIR | El cambio se construye y se prueba (`tests/ayudas.ts:40-44`), pero rompe el escenario «ni con la lista vacía» (`specs/007-experiencia-por-cuenta/spec.md:221`, `siguiente_paso.feature:74-79`, `tests/pantallas/MisSecciones.test.tsx:96-104`, `cumplimiento.md:212` de la 008), y una 8 lanzada sin `await` puede quedar con un rechazo sin manejar | La 8 solo para el PROFESOR, con `.catch` adjunto al crearla, la enmienda fechada de FR-002 y del escenario, y el caso «la 4 y la 8 fallan y P2 muestra solo el error de la 4» |
| C-187 | CORREGIR | Sostiene que el lugar es erróneo, porque `Ingreso.tsx:28-31` y `ActivarCuenta.tsx:105-109` esperan la ruta 2 antes de llamar a App. La ruta 18 se pide una vez por sesión y las pruebas lo cuentan (`tests/App.test.tsx:441-470`) | Disparar desde `Ingreso.tsx` y `ActivarCuenta.tsx` con un aviso opcional, reutilizar `periodosRef` (`App.tsx:338-339`), saltar el camino retenido y sumar el escenario de la coordinación (ruta 17) |
| C-188 | CORREGIR | Se construye, porque las pantallas remontan con `key={llave}` (`App.tsx:434`), pero una memoria de módulo contamina las pruebas de un mismo archivo (`tests/pantallas/MisLogros.test.tsx:200-232`, `tests/preparar.ts:16-25`), guardar el resultado combinado de P2 escondería la falla de la 8 y IndexedDB no existe en jsdom | `olvidarPrecarga()` en el `afterEach` de `tests/preparar.ts`, respuestas crudas por ruta y periodo, revalidar cada montaje (`tests/spec008/periodo_elegido.test.tsx:84-90`, `tests/spec005/navegacion.test.tsx:82`) e IndexedDB fuera de Vitest |
| C-189 | CORREGIR | Choca con pruebas vigentes que exigen listas exactas de llamadas (`tests/pantallas/Avance.test.tsx:131-132`, `tests/spec008/avance_del_curso.test.tsx:58-60`, `tests/pantallas/MisSecciones.test.tsx:231`), y «cuando pasa un momento» no es determinista | Un efecto de App con un disparador probado con `waitFor`, precarga por periodo elegido, el 401 en segundo plano sin aviso y la enmienda fechada de las pruebas citadas |
| C-190 | CORREGIR | El comportamiento actual es el descrito (`MisSecciones.tsx:134-135`), pero la cláusula del 401 depende del oyente de App (`App.tsx:270-286`, `api.ts:244`) | Escenarios del 401 y del 500 que conserva la memoria, y «sin mensaje» probado con `queryByRole("alert")` nulo |
| C-191 | CORREGIR | La generación no alcanza. Una activación con un pedido en vuelo de otra cuenta repondría la memoria, y vaciar en `abrirSesion` (`App.tsx:232-238`) borraría lo precargado del arranque | Época propia que sube en cada vaciado, vaciado desde el ingreso, la activación, la salida y el oyente del 401, y escenarios de respuestas tardías (`tests/App.test.tsx:472-490` como análogo) |
| C-192 | CORREGIR | `pedir` es la única puerta (`api.ts:233-246`), pero «toda no GET con éxito» incluye POST que no escriben (`api.ts:269-278`), no cubre una lectura que vuelve después y no ve las escrituras que fallan con efecto en el servidor | Vaciar y subir la época en `pedir`, con los negativos de una GET, de un POST con 422 y de la revalidación que sale antes de la subida |
| C-193 | CORREGIR | Es una restricción sin escenario. El código ya cumple la parte de P2 (`MisSecciones.tsx:130-132`, `:161` y `:200`) | Criterios con escenarios propios, repartidos en C-185 y C-189 |
| C-194 | CORREGIR | Contradice `tests/spec008/sistema_visual.test.tsx:151-178` y `:340-352`. El precedente `EsqueletoDeLaMeta` no usa `role="status"` a propósito (`ResultadoCarga.tsx:79`, `tests/spec015/respuesta_de_la_meta.test.tsx:136-139`) y el alto no se mide en jsdom | Elegir entre un esqueleto sin `role="status"` o `Espera` como región con el esqueleto dentro, una sola región de espera, y el alto en Playwright |
| C-195 | CORREGIR | Sin escenarios. Las pruebas fijan los textos de espera (`tests/pantallas/MisLogros.test.tsx:200-232`, `tests/spec014/identidad_visual.test.tsx:358`, `tests/spec008/periodo_elegido.test.tsx:93`) y P7 tiene un `role="status"` propio del conteo (`tests/pantallas/Avance.test.tsx:150` y `:175`) | PARTIR en tres historias con su escenario, los tres textos literales y el esqueleto ausente al cargar |
| C-196 | CORREGIR | El armazón no es alcanzable sin el rol (`rotulos.ts:19-66`, `App.tsx:475-528` y `:431-432`), y las pruebas fijan `main` vacío (`tests/App.test.tsx:379-386`, `:407-427` y `:452-470`) | Limitarla a lo que no depende del rol y reescribir esas pruebas con una sola región de espera |
| C-197 | MOVER_A_DESPUES | Es solo un título. P8 a P10 viven en `PantallaDelTablero` con su espera (`tests/tablero/carrera_y_memoria.test.tsx:82-104`) y P4 conserva el flujo de AD-22 (`App.tsx:614-636`) | Fuera del sprint, con una historia por pantalla si se retoma |
| C-198 | CORREGIR | El retraso por ruta no existe (`e2e/api_simulada.ts:232-257`), la clave ignora la consulta (`:236-237`), las pruebas e2e no comparan capturas (`e2e/comun.ts:46-50`) y Vite en desarrollo duplica los pedidos por StrictMode (`playwright.config.ts:30-35`) | Un retraso o compuerta por ruta en `OpcionesDeLaApi`, afirmaciones sobre el conjunto de `pedidas`, mediciones de desborde y de ancho a 375 y 1100 px, y un observador de mutaciones que cuente `data-componente="espera"` |

Riesgos de la lente. Lista las pruebas que cambian por candidata y pide el reinicio de la memoria en `tests/preparar.ts`, porque solo `tests/spec018/comun.tsx` reimporta los módulos. Toma `tests/spec011/revision_app.test.tsx:15-42` como modelo de StrictMode. Pide que `docs/03-api/contrato.md:80` aclare que la memoria de JavaScript no es una caché HTTP y recuerda que `tests/spec011/documentacion_frontend.test.ts` falla si `frontend.md` nombra un archivo que no existe. Candidatas nuevas propuestas, que pasan a escenarios, requisitos y tareas, la función de reinicio con época propia, la regla de frescura, el aviso del 401 de una precarga consumida, la decisión sobre el fragmento vacío y la API simulada con retraso por ruta.

### Crítico de arquitectura

El crítico juzga las seis decisiones del plan previo y las de las candidatas, con la evidencia del Front en 099b769 y del Back en 912563f.

| Decisión | Veredicto | Razón | Alternativa |
| --- | --- | --- | --- |
| Plan 1. `src/servicios/precarga.ts` con clave de ruta y periodo, y «sin periodo» igual al vigente de la ruta 18 | SE_SOSTIENE | La ruta 18 y las rutas 4, 8, 12 y 17 sin periodo leen el mismo ajuste en el Back (`app/rutas/periodos.py:32`, `secciones.py:54`, `cargas.py:213`, `resultados.py:118`, `avance.py:49`), y App pasa a las pantallas `periodoInicial(p)` con su valor explícito (`App.tsx:168-170` y `:341`) | Registrar el alias en el mismo `.then` de la ruta 18 antes de `setEstadoPeriodo` (`App.tsx:340-343`), resolverlo al leer y descartar en la 12 y la 17 una respuesta cuyo `periodo` no es el pedido |
| Plan 1. Promesa en curso compartida por clave | SE_SOSTIENE | Vuelve inofensivo el doble efecto de StrictMode (`src/main.tsx:7`, `App.tsx:242-268`), pero no vacía las promesas al invalidar, no borra una promesa rechazada y no avisa el 401 de una promesa silenciosa | Cada entrada lleva su época, se vacía con las respuestas, se borra al rechazar, y `avisarVencimiento(detail, generacion)` avisa al consumidor con la regla de `api.ts:244` |
| Usar la generación de sesión como sello de las entradas | CAMBIAR | La generación sube solo con `iniciarSesion` (`api.ts:264`), no con `activarCuenta` (`api.ts:281-292`), `cerrarSesion` ni un 401. Una precarga de A que vuelve tras la activación de B queda en memoria y P2 de B la dibuja (`App.tsx:382-388` y `:436-452`) | Una época de datos propia en `api.ts` que sube al terminar toda no GET, con todo 401 y al confirmar el ingreso o la activación, y `alInvalidar(oyente)` como `alSesionVencida` (`api.ts:144-149`) |
| Plan 2 y C-192. Vaciar en toda respuesta exitosa que no sea GET | CAMBIAR | Se queda corta, porque una subida sin respuesta (`api.ts:238-240`) o una lectura que vuelve después de la escritura dejan el estado viejo, y se pasa, porque el PUT del borrador (`src/componentes/AnalisisPorIndicador.tsx:406-422` y `:503-516`) vaciaría la memoria en cada guardado sin cambiar las rutas 4, 8, 12 ni 17 (`abet_carga/r17.py:207` y `:292-293` del Back) | Subir la época en un `finally` de toda no GET y con todo 401, con `{ invalida: false }` solo en `guardarBorrador` (`api.ts:447`) y `consultarEnlace` (`api.ts:270`), y `declarar` invalida |
| Plan 3 y C-185. Precargar el fragmento antes de conocer el rol | SE_SOSTIENE | Es seguro para `#/secciones`, `#/cargas` y `#/logros` con los dos roles, porque P5 de la coordinación pide la 8 (`Cargas.tsx:45`). Para `#/avance` el profesor pierde una petición (`app/rutas/avance.py:48`). Un 401 de otras rutas no trae Set-Cookie (`app/rutas/sesion.py:75-77`) | Un mapa cerrado `recursosDelFragmento`, todo silencioso como `listarPeriodos(false)`. La raíz no precarga, y cubrirla lo decide Jefferson |
| Plan 3 y C-187. Precargar la llegada al ingresar o activar | SE_SOSTIENE | El rol ya se conoce y la ruta 18 sale en el render siguiente (`App.tsx:335-347`), así que la 4 y la 8, o la 17, salen casi en el mismo instante | Llamar a `precargar(recursosDeLlegada(u))` en `alIngresar` después del `if` de `retenido` y en `alActivar`, con `avisar=true` |
| Plan 3 y C-189. Precargar el menú tras la llegada | SE_SOSTIENE | Hace que P5 y P6 abran al instante. Suma peticiones contra Neon de 0,25 CU (unidades de cómputo) y no se mide el tamaño de la 8 y la 12 de una carrera | Dispararla desde App al resolver la llegada con `setTimeout(…, 0)`, una vez por `${epoca}|${periodo}` y con `avisar=true`, sin P8 a P10 |
| Plan 4 y C-188. Las pantallas leen la memoria en su estado inicial | SE_SOSTIENE | Remontan con `key={llave}` (`App.tsx:433-434`), pero P5 pintaría «Sin cargas» con solo la 4 (`Cargas.tsx:76-77`) y P2 del profesor saltaría sin la 8 | Un gancho `useDatosRecordados` que dibuja solo si están todas las claves de la pantalla en la misma época |
| C-190. Mantener lo dibujado sin mensaje si falla la actualización | CAMBIAR | Un 403 o un 422 no son transitorios, y seguir mostrando lo que la API negó es incorrecto | Mantener solo con status 0, 429 o 5xx. Con otro 4xx se borra lo dibujado y se muestra el detail (`MisSecciones.tsx:135` y `:146`). El 401 sigue su camino (`App.tsx:270-286`) |
| C-186. P2 del profesor pide la 4 y la 8 a la vez | SE_SOSTIENE | Quita una de las tres esperas en serie (`secciones_del_profesor.ts:18-22`) y cuesta una petición de más solo al profesor sin secciones | `Promise.all` con la 8 en `.catch(() => [])` e ignorada si la 4 viene vacía |
| Plan 5, C-194, C-195 y C-197. Esqueleto en las pantallas de lista y `Espera` en P11 | SE_SOSTIENE | Coincide con `MASTER.md:65` y `:77`, y P11 conserva `Espera` por `MASTER.md:133`. En P4 no cabe `role="status"` (`ResultadoCarga.tsx:79-80`) y en P8 a P10 empujaría el selector de carrera (`PantallaDelTablero.tsx:62` y `:114-115`) | Un componente con una forma por pantalla, cajas `aria-hidden` y `motion-safe:animate-pulse`, con `role="status"` y `aria-busy` en P2, P5, P6 y P7. P4 y P8 a P10 quedan aparte |
| C-196. Armazón desde el primer dibujo | DUDOSA | Revierte la decisión del 2026-12-07 (`frontend.md:475`, comentario de `App.tsx:554`) y no puede ser fiel, porque el título y el menú dependen del rol (`rotulos.ts:19-20`, `App.tsx:475-528`) | Dejarlo fuera, o reservar solo el alto de la fila del menú y un esqueleto genérico sin título, con enmienda previa de `frontend.md:475` y del ADR-004 |
| C-188 y C-191. Memoria en una variable del módulo, vaciada al salir, ingresar, activar y con el 401 | SE_SOSTIENE | Cumple el preflight (`frontend.md:55`). Quedan dos huecos, la contaminación entre pruebas de un archivo (`tests/preparar.ts:14-17`) y la sesión cerrada en otra pestaña | `olvidarPrecarga()` en el `afterEach` de `tests/preparar.ts`, en `salir()` (`App.tsx:349-366`) y en el oyente del 401 (`App.tsx:271-286`), y `leer()` sin valor si `haySesionMarcada()` es falso (`App.tsx:176-178`, `app/rutas/sesion.py:4` y `:89`) |

Carreras y fallas que el crítico describe. La activación de B con una precarga de A en curso filtra datos sin una época que suba al terminar toda no GET. El 401 de la ruta 2 con una precarga en 200 deja una entrada viva sin la regla de que todo 401 sube la época. Una escritura con una lectura en curso repone el estado viejo si el vaciado es puntual. Una subida sin respuesta pudo confirmarse en la base. El PUT del borrador vaciaría la memoria en cada guardado. El DELETE de la sesión abortado a los 8 s (`api.ts:110-114`) deja lecturas de A sin el `finally`. StrictMode lanza dos veces el arranque y la limpieza no debe cancelar la precarga. Una pantalla unida a una precarga silenciosa con 401 mostraría el detail en lugar de ir a P1. P5 con la 4 sin la 8 pinta «Sin cargas». Un esqueleto alto en P8 a P10 mueve el selector. Una variable del módulo vive entre pruebas, y `simularApi` lanza «Ruta no simulada» (`tests/ayudas.ts:37`). No se verifica si cuatro peticiones simultáneas en frío despiertan varias instancias de Vercel.

### Crítico de completitud

El crítico de completitud no edita nada y revisa qué falta en C-185 a C-198 y qué afirmaciones de las lentes no se sostienen.

- Pantallas sin cubrir. P4 tiene su propia espera en serie de la ruta 7, la 13 y la 14 (`ResultadoCarga.tsx:124-133` y `:147-151`), y pedir la 13 y la 14 juntas cambia el orden de la spec 005 (US-46) y de la 015 (J-97). P8 a P10 piden la ruta 28 en cada apertura (`PantallaDelTablero.tsx:63-64`) y la memoria del tablero guarda solo la selección (`memoria_tablero.ts:1-3` y `:15-19`). El análisis por indicador de P4 aparece sin lugar reservado (`ResultadoCarga.tsx:222-223`). P4 recargada convive hoy con el «Cargando» oculto de App (`App.tsx:557-561` y `:614`). El `<p role="status">` del conteo de P7 (`Avance.tsx:167`) reanuncia si una revalidación cambia el conteo.
- Pruebas e infraestructura. El preflight prohíbe nombrar `localStorage`, `sessionStorage` o `indexedDB` en `src/`, incluso en comentarios (`scripts/preflight.sh:292-293` y `:303` del Front), prohíbe `fetch` fuera de `api.ts` (`:306`) y las cadenas que empiezan con «/» sin «/api» (`:308`), y ya cubre IndexedDB de forma estática. La matriz de cumplimiento del Back (`scripts/matriz_cumplimiento.py --comprobar`, `.github/workflows/ci.yml:131`) liga por título exacto los escenarios `@delegado_a_vitest` de las specs 007 y 008 (`siguiente_paso.feature:74-79`, `sistema_visual.feature:47-55` y `:130`, `cumplimiento.md:212`, `cumplimiento_razones.toml:94`). `tests/spec011/revision_app.test.tsx:15-42` monta App en StrictMode. `tests/App.test.tsx:419` exige solo la ruta 2 y la 18 sin fragmento y `:379-386` exige `main` con un solo hijo. Las listas exactas de llamadas quedan inestables con la precarga del menú y hay que reescribirlas. `tests/App.test.tsx:4` importa `haySesionMarcada` desde App. `simularApi` no pone la cookie compañera al ingresar (`tests/ayudas.ts:30-45`). La API simulada de e2e responde la ruta 17 a cualquier cuenta (`e2e/api_simulada.ts:249` y `:286-295`).
- Documentos sin nombrar. `docs/01-arquitectura/frontend.md:475`, `docs/00-vision/adr/ADR-004-sesion-propia-mismo-origen.md:88-90`, `specs/features/periodo/periodo.spec.md:82` del Back, `specs/README.md:94` del Back, `docs/specs/feature-index.md:7` del Front, `MASTER.md:65` y `:77` y `ADR-013:8`.
- Afirmaciones que no se sostienen. Precargar en `alIngresar` sí ahorra unas dos idas y vueltas frente a hoy, contra lo que dice la lente de verificabilidad. Dos `status` no conviven en P2, porque el «Cargando» de App solo existe sin `periodoListo` (`App.tsx:557` y `:585`). La línea de `periodo_elegido.test.tsx` es la 93 y probablemente no se rompe, y la frescura de N segundos sí rompería `:89-90` y `tests/spec005/navegacion.test.tsx:82`. `tests/spec014/identidad_visual.test.tsx:376` solo falla con una clase de animación nueva. La coordinación de carrera tiene 7 botones (`App.tsx:503`) y la de curso 6. La primera barrera del 401 de la ruta 2 es `api.ts:244`. Hay números de línea corridos con el contenido correcto.
- Conflicto que deja abierto. El crítico de arquitectura dice que todo 401 sube la época y la lente de verificabilidad que los 401 silenciosos no tocan la memoria. Con la primera regla, un 401 tardío de la precarga del arranque con la cookie vencida borraría la memoria de un ingreso posterior (análogo a `tests/App.test.tsx:472-490`). Propone que un 401 suba la época solo si su generación es la actual.
- Sin verificar. Las rutas del Back, el tamaño de la ruta 8 de una coordinación de carrera, las instancias frías de Vercel y la suite completa.

## Decisiones resueltas por la auditoría

### Votos y resolución

| Candidata | Necesidad | Tamaño | Verificabilidad | Resolución |
| --- | --- | --- | --- | --- |
| C-185 | CORREGIR | FUSIONAR (con C-187 y C-193) | CORREGIR | US-190, que fusiona C-185, C-187 y C-193 |
| C-186 | SOBREVIVE | SOBREVIVE | CORREGIR (solo PROFESOR) | US-191 |
| C-187 | CORREGIR | FUSIONAR en C-185 | CORREGIR | Dentro de US-190 |
| C-188 | SOBREVIVE | PARTIR | CORREGIR | US-192, memoria y actualización silenciosa, con C-190 |
| C-189 | MOVER_A_DESPUES | CORREGIR | CORREGIR | US-194 en P2, con sus negativos. El crítico la sostiene y tres de cuatro la mantienen |
| C-190 | FUSIONAR | FUSIONAR | CORREGIR | Dentro de US-192 |
| C-191 | SOBREVIVE | FUSIONAR (con C-192) | CORREGIR | US-193, que fusiona C-191 y C-192 |
| C-192 | SOBREVIVE | FUSIONAR en C-191 | CORREGIR | Dentro de US-193 |
| C-193 | FUSIONAR | FUSIONAR | CORREGIR | Escenarios negativos de US-190, US-192 y US-194 y un requisito transversal |
| C-194 | SOBREVIVE | CORREGIR | CORREGIR | US-195, contrato del componente Esqueleto y P2 |
| C-195 | CORREGIR | CORREGIR | CORREGIR (partir) | US-196, con un Esquema por pantalla P5, P6 y P7 |
| C-196 | MOVER_A_DESPUES | PARTIR | CORREGIR | MOVER_A_DESPUES, porque choca con la enmienda del 2026-12-07 del ADR-004 y depende del rol. Queda como D-88 |
| C-197 | MOVER_A_DESPUES | PARTIR | MOVER_A_DESPUES | MOVER_A_DESPUES. P4 con la cadena 7, 13 y 14 queda como D-89 y la memoria de la ruta 28 del tablero como D-90 |
| C-198 | CORREGIR | FUSIONAR | CORREGIR | Se disuelve en tareas y criterios, con el humo de Playwright con retraso por ruta |

### Lo aplicado de cada CAMBIAR y de la DUDOSA

- Sello de las entradas (CAMBIAR). Rige una época de datos propia en `api.ts` (`epocaDeDatos`, `epocaDeLosDatos()` y `alInvalidar(oyente)`). Cada entrada guarda la época con que salió y se descarta si al volver la época cambió. La generación de sesión queda solo para el aviso del 401 (AD-255).
- Vaciado de la memoria (CAMBIAR). Toda petición cuyo método no es GET sube la época en un `finally`, salga como salga (éxito, error HTTP, red o aborto), salvo `invalida: false`, que pasan solo `guardarBorrador` y `consultarEnlace`. Todo 401 de cualquier ruta, aunque esté callado, también sube la época, e `iniciarSesion` y `activarCuenta` la suben al confirmar. `declarar` invalida (AD-256).
- Falla de la actualización (CAMBIAR). Con algo dibujado, el status 0, el 429 y los 5xx lo mantienen sin mensaje. Cualquier otro 4xx borra lo dibujado y muestra el detail como hoy, y el 401 sigue su camino (AD-261).
- Armazón desde el primer dibujo (DUDOSA). No se hace. `main` sigue vacío mientras responden la ruta 2 y la 18, y la decisión queda como D-88 (AD-264).
- Las condiciones de los SE_SOSTIENE se aplican tal cual. El alias del vigente se fija antes de `setEstadoPeriodo` y se resuelve al leer, la 12 y la 17 se descartan si su `periodo` no es el pedido, la promesa rechazada se borra, el 401 silencioso consumido se avisa con `avisarVencimiento`, la precarga del menú sale desde App con `setTimeout(…, 0)` una vez por época y periodo, el gancho exige todas las claves en la misma época y `leer()` exige `haySesionMarcada()`.

### Conflictos que resuelve el líder

- FR-002 de la spec 007 frente a la ruta 8 del arranque. La ruta 8 de `#/secciones` sale antes de conocer el rol, porque P5 de la coordinación la usa, y P2 de la coordinación nunca la lee de la memoria ni pinta líneas del profesor. FR-002 se enmienda con fecha solo en «ni con la lista vacía» (US-191).
- El lugar del disparo del ingreso. Rige `alIngresar` y `alActivar` en App, como pide el crítico, que según el crítico de completitud ahorra unas dos idas y vueltas. El disparo desde `Ingreso.tsx` y `ActivarCuenta.tsx` que propone la lente de verificabilidad queda como alternativa de J-136.
- La regla de frescura. Una respuesta guardada que ninguna pantalla consumió se entrega sin volver a pedir, y una consumida se dibuja y se vuelve a pedir en el montaje siguiente. Se descarta la frescura de N segundos, que rompe `tests/spec008/periodo_elegido.test.tsx:89-90` y `tests/spec005/navegacion.test.tsx:82`.
- El 401 silencioso y la memoria. Rige la regla del crítico de arquitectura, todo 401 sube la época. La propuesta del crítico de completitud de subirla solo con la generación actual queda como alternativa de J-135.
- El fragmento vacío. La raíz no precarga nada, porque `tests/App.test.tsx:419` exige solo la ruta 2 y la 18 y la llegada depende del rol. Cubrirla queda como alternativa de J-134.
- El rol del esqueleto. En P2, P5, P6 y P7 el esqueleto lleva `role="status"`, `aria-busy="true"` y su texto de hoy en `sr-only`, con las cajas `aria-hidden`. `Espera` sigue en P4, P8 a P10 y P11.

### Decisiones abiertas con valor provisional

| ID | Tipo | Pregunta | Valor provisional | Alternativas |
| --- | --- | --- | --- | --- |
| D-88 | Producto | ¿La cabecera y `main` muestran un armazón mientras responden la ruta 2 y la 18? | No. `main` sigue vacío, como fija la enmienda del 2026-12-07 del ADR-004 | Reservar la fila del menú y un esqueleto sin título, con enmienda del ADR-004 y una decisión sobre la cookie vencida |
| D-89 | Producto | ¿P4 desde «Ver resultado» pide la ruta 13 y la 14 junto con la 7? | No. La cadena 7, 13 y 14 sigue en serie, con el orden de la spec 005 y de J-97 | Pedirlas juntas con enmienda fechada de las specs 005 y 015 |
| D-90 | Producto | ¿Se recuerdan en la pestaña los datos de la ruta 28 del tablero (P8 a P10) y llevan esqueleto? | No. El tablero guarda solo la carrera y la selección | Recordarlos con la misma época y un esqueleto bajo el selector de carrera |
| J-133 | Técnica | ¿Se contrata que Neon no se duerma (opción 4)? | No. El plan Launch cuesta unos US$19,35 al mes por 0,25 CU todo el mes más US$0,35 por GB-mes | Contratarlo si la medición posterior lo justifica |
| J-134 | Técnica | ¿El arranque desde la raíz o con un fragmento desconocido precarga algo? | No. Solo la ruta 2 y la 18 | Pedir la 4, la 8 y la 17, con el 403 de la 17 para el profesor |
| J-135 | Técnica | ¿Todo 401 sube la época de los datos? | Sí, de cualquier ruta y aunque esté callado | Subirla solo si la generación con que salió la petición es la actual |
| J-136 | Técnica | ¿Desde dónde sale la precarga de la llegada al ingresar o activar? | Desde `alIngresar` y `alActivar` de App | Desde `Ingreso.tsx` y `ActivarCuenta.tsx` apenas vuelve el 200 de la ruta 1 o la 27, que ahorra una ida y vuelta más |
| J-137 | Técnica | ¿Qué hace P2 del profesor si en la actualización vuelve la 4 y falla la 8? | Lo de FR-002 de la spec 007, la 8 se perdona como lista vacía y las filas quedan sin «Ver por qué se rechazó» hasta la visita siguiente | Conservar la ruta 8 dibujada antes |

### Riesgos que quedan escritos en el plan

El tamaño de la ruta 8 y de la 12 de una coordinación de carrera no está medido. No se sabe si cuatro peticiones simultáneas en frío despiertan varias instancias de Vercel, y la verificación en Production lo mide. El conteo de P7 puede reanunciarse con una revalidación (AD-266). Las listas exactas de llamadas de las pruebas existentes se reescriben porque quedan inestables. La API simulada de e2e no reproduce el 403 de la ruta 17, así que ese caso se prueba solo en Vitest. Una cookie compañera vieja cuesta además el 401 de las rutas precargadas.

## Lista final de historias

| US | P | Título | Candidatas absorbidas | Archivo `.feature` (en `aceptacion/`) |
| --- | --- | --- | --- | --- |
| US-190 | P1 | Al abrir la aplicación o al ingresar, los datos de la primera pantalla salen junto con la ruta 18 | C-185, C-187 y los negativos de C-193 | `arranque_y_llegada.feature` |
| US-191 | P1 | P2 del profesor pide la ruta 4 y la ruta 8 a la vez | C-186 | `p2_en_paralelo.feature` |
| US-192 | P1 | Una pantalla ya vista aparece al instante y se actualiza en silencio | C-188, C-190 y el negativo de C-193 en P2 | `memoria_de_la_pestana.feature` |
| US-193 | P1 | La memoria de la pestaña se vacía cuando algo la contradice | C-191, C-192 y la prohibición de almacenamiento de C-188 | `memoria_que_se_vacia.feature` |
| US-194 | P2 | Tras la llegada, las otras pantallas de lista del menú se precargan | C-189 y los negativos de C-193 | `precarga_del_menu.feature` |
| US-195 | P1 | P2 espera con un esqueleto de sus tarjetas | C-194 | `esqueleto_p2.feature` |
| US-196 | P2 | P5, P6 y P7 esperan con su propio esqueleto | C-195 | `esqueleto_p5_p6_p7.feature` |

Quedan diferidas (MOVER_A_DESPUES) C-196, como D-88, y C-197, como D-89 y D-90. C-198 no tiene historia y se disuelve en las tareas del humo con Playwright y en los criterios de éxito.
