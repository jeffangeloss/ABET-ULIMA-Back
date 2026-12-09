# Implementation Plan: Clasificación de causas y acciones y síntesis por PI del R-18

**Branch**: `docs/017-clasificacion-y-sintesis` del Back, nacida de `develop`, con la implementación en `feat/017-clasificacion-y-sintesis` del Back y del Front desde `develop` después de la aprobación | **Date**: 2026-12-08 | **Spec**: [spec.md](./spec.md)

## Summary

El profesor que declara el análisis de su sección clasifica la causa y la acción de cada PI con las cuatro categorías de Claudia. El Back suma la migración V1_17 con dos listas por PI en el borrador y en la declaración y una regla canónica en la base, el catálogo con su ayuda en la ruta 14, las categorías en las rutas 14 a 16 y una exigencia de clasificar que se enciende con la variable `EXIGIR_CLASIFICACION` en dos pasos. La herencia del reemplazo sigue al texto. El R-18 propuesto suma dos columnas a «Acciones de mejora» y una hoja nueva, «Síntesis por PI», con el bloque oficial de cada PI, los conteos por categoría, la cobertura, los totales del curso, los textos y los cuadros A y B vacíos. El R-17 no cambia. El Front suma las casillas con ayuda y las insignias en P4, las guías de capacitación y un humo con Playwright. La síntesis firmada del coordinador se escribe en su Excel y no se guarda en la app (C-97, D-80).

## Technical Context

- **Back.** Python 3.12, FastAPI, psycopg 3, openpyxl 3.1.5 y pytest-bdd 9. Cambian `app/rutas/mejora.py` (rutas 14 a 16, `_violacion()` y la rama de carga no publicada de `_borrador()`), `app/configuracion.py` (`EXIGIR_CLASIFICACION`), `app/main.py` (su docstring de variables) y `tests/test_env_example.py` (la tupla `VARIABLES`), `abet_carga/r18.py` (dos columnas y la hoja nueva), `abet_carga/celdas.py` (sin cambio de código, lo usa la hoja) y `tests/cargas_de_prueba.py` (`declarar()` con categorías). Nace `abet_carga/categorias.py`. `abet_carga/r17.py` no cambia.
- **Base.** Migración nueva `V1_17__clasificacion_de_causas_y_acciones.sql` con la función `abet.categorias_canonicas(text[])` (IMMUTABLE), las columnas `categorias_causa` y `categorias_accion` (`text[] NOT NULL DEFAULT '{}'`) en `abet.mejora_borrador_pi` y `abet.mejora_declaracion_pi`, `ck_mejora_borrador_pi_categorias`, `ck_mejora_declaracion_pi_categorias` y `ck_mejora_declaracion_pi_clasificacion`, y un bloque DO final que da EXECUTE de la función a `abet_app` solo si el rol existe. Cambian `db/plataforma/neon/crear_rol_app.sql` (con el GRANT EXECUTE condicionado a la función), `db/plataforma/neon/controles_neon.sql` y `db/pruebas/pruebas.sql` (Q23) y `db/pruebas/correr_pruebas.sh`. Toda corrida en Neon va desde el Windows con `ssh windows-worker` y `en_windows.py`, con un respaldo previo con `respaldar_neon.sh`.
- **Front.** React 19, Vite 8, Tailwind 4 con los tokens de ADR-013, Vitest y Playwright. Cambian `src/componentes/AnalisisPorIndicador.tsx`, `src/servicios/api.ts` (`guardarBorrador` copia las dos listas), `src/servicios/mejora.ts`, `src/servicios/tipos.ts` (con las claves nuevas opcionales y `Textos` ampliado), `src/App.tsx` y `src/pantallas/ResultadoCarga.tsx` (que pasan `textosTraidos`), `e2e/comun.ts`, `e2e/humo.spec.ts`, `e2e/humo_ambiental.spec.ts`, `e2e/humo_zip.spec.ts`, `e2e/humo_csv.spec.ts`, `e2e/humo_quimica.spec.ts`, `e2e/api_simulada.ts`, `tests/servicios/api_mejora.test.ts`, `tests/spec005/declaracion.test.tsx`, el cotejo de `tests/spec013` y `tests/spec008`, `docs/capacitacion/guia_ambiental.md` y `guia_quimica.md`, y nace `tests/spec017/`.
- **Pruebas.** 106 escenarios con 118 casos, 82 en pytest-bdd, 18 en Vitest y 6 en Playwright.
- **Datos.** Solo datos inventados en git. Los textos de los escenarios son los de la spec 005 (`declaracion.feature`). Las notas de origen, con datos reales de Industrial, viven fuera de git y a la spec solo pasan los nombres de las categorías, su alcance, ejemplos genéricos y conteos.
- **Variables.** `EXIGIR_CLASIFICACION` vale 0 si falta, si dice 0 o si queda vacía o en blanco, y 1 si dice 1. Cualquier otro valor impide el arranque, porque `Ajustes.desde_entorno()` la lee una sola vez al construir los ajustes. Vive en `.env.example` sin valor real y en las variables de Vercel de Production, que Jefferson enciende en T084 y que rigen solo después de un despliegue nuevo.
- **Skills.** `ui-con-nombre` y `ui-ux-pro-max` revisan antes el MASTER.md del Front para las casillas, las insignias y el aviso, y `superpowers:test-driven-development` guía cada tarea de código.

## Constitution Check

| Principio | Cumplimiento |
| --- | --- |
| I · La base es la única fuente de verdad | El catálogo vive en una constante del Back que una prueba compara con el CHECK de la base, y los conteos del R-18 salen de la declaración vigente de la base con `unnest` (cambio del 2026-12-09: salen de las filas de la declaración vigente que lee `_ANALISIS`, sin `unnest`) |
| II · Privacidad por diseño y solo datos inventados | La ayuda de cada categoría pide no escribir personas, el 422 y el registro no repiten texto ni categorías, la hoja no nombra profesores y el barrido de T041 vigila el repositorio |
| III · Toda carga es atómica y trazable | Las categorías viajan en el mismo PUT y la misma transacción que el texto, bajo la misma versión del borrador, y la declaración sigue siendo de solo INSERT |
| IV · Las reglas son datos versionados y lo provisional se ve | La hoja nueva lleva la marca de propuesta, las constantes `R18_LOGRADO` y `R18_NO_LOGRADO` se marcan como propuesta (D-79) y la ayuda de cada categoría queda a confirmar por Claudia (D-78) |
| V · Contrato, historias auditadas y prueba antes de desplegar | 18 candidatas y 4 de completitud auditadas por cuatro lentes y el crítico, la sección 20 del contrato antes del código y pruebas que se ven fallar antes del cambio |
| VI · Capas y privilegio mínimo | `abet_app` recibe INSERT y UPDATE solo de las dos columnas nuevas del borrador y EXECUTE de `abet.categorias_canonicas`, y sigue sin corregir una declaración, y V1_17 se aplica con el dueño de la base desde el Windows |

## Project Structure

```text
ABET-ULIMA-Back/specs/017-clasificacion-y-sintesis/
  revision-historias.md  spec.md  plan.md  tasks.md
  aceptacion/base_y_catalogo.feature  borrador_clasificado.feature  declarar_clasificado.feature
  aceptacion/p4_clasifica.feature  guias_docentes.feature  r18_acciones_con_categorias.feature
  aceptacion/r18_sintesis_bloque.feature  r18_sintesis_conteos.feature
  aceptacion/controles_y_privacidad.feature  humo_clasificacion.feature
ABET-ULIMA-Back/
  db/migration/V1_17__clasificacion_de_causas_y_acciones.sql (nuevo)
  db/plataforma/neon/crear_rol_app.sql  controles_neon.sql  db/pruebas/pruebas.sql  correr_pruebas.sh
  abet_carga/categorias.py (nuevo)  abet_carga/r18.py  app/rutas/mejora.py  app/configuracion.py
  tests/test_api_mejora.py  tests/test_mejora_base.py  tests/cargas_de_prueba.py  tests/rutas_registradas.py
  tests/aceptacion/pasos/test_*_feature.py  tests/test_env_example.py  app/main.py  .env.example
  specs/features/mejora/mejora.spec.md  specs/features/r18/r18.spec.md  specs/README.md
ABET-ULIMA-Front/
  src/componentes/AnalisisPorIndicador.tsx  src/servicios/api.ts  src/servicios/mejora.ts  src/servicios/tipos.ts
  src/App.tsx  src/pantallas/ResultadoCarga.tsx  tests/servicios/api_mejora.test.ts
  e2e/comun.ts  e2e/humo.spec.ts  e2e/humo_ambiental.spec.ts  e2e/humo_zip.spec.ts  e2e/humo_csv.spec.ts  e2e/humo_quimica.spec.ts  e2e/api_simulada.ts
  tests/spec017/ (nuevo)  tests/spec005/declaracion.test.tsx  tests/spec013  tests/spec008
  docs/capacitacion/guia_ambiental.md  guia_quimica.md
  docs/03-api/contrato.md  docs/specs/api-contracts.md  design-system/abet-ulima/MASTER.md
```

## Phases

| Fase | Qué | Tareas |
| --- | --- | --- |
| 0 · Descubrimiento | Pedido y fuentes de Jefferson, candidatas, auditoría, spec y `.feature` | T001 a T003 |
| 1 · Contrato | Registro de los `.feature`, reglas de las specs vivas, contrato del Front, MASTER.md, la variable y el libro de ejemplo para Claudia | T010 a T016 |
| 2 · Base | Pruebas primero y después V1_17, los permisos de `abet_app` y Q23 | T020 a T022 |
| 3 · Back | Catálogo, rutas 14 a 16, migración de las pruebas que declaran, herencia, columnas, hoja de síntesis y barrido de privacidad | T030 a T042 |
| 4 · Front | Casillas, insignias, humos existentes, guías y el humo nuevo con Playwright | T050 a T057 |
| 5 · Pruebas | Suites, R-17 y ruta 20 sin cambios, matriz y capturas, con una parte P1 y otra P2 | T060 a T066 |
| 6 · Auditoría | `audit.md` con historia, escenario, prueba y resultado, con una parte P1 y otra P2 | T070 y T071 |
| 7 · Despliegue | V1_17 en Neon desde el Windows, PR de las P1 antes del 14 de diciembre, exigencia encendida, PR de las P2 a más tardar el 15 | T080 a T087 |

## Estimación y fecha

Unas 61 horas de trabajo en total, sumadas en `tasks.md`, de las cuales 19,25 son de las historias P2 y de su despliegue, más el tiempo de Jefferson en las decisiones, en la excepción de J-119 y en encender la exigencia. Con esa estimación las historias P1 caben en tres o cuatro sesiones de trabajo después de informar a Jefferson, y las P2 en dos sesiones más. La fecha del 14 de diciembre para las P1 y la del 15 para las P2 son las de la ventana de los profesores y de la coordinación, y la estimación las sostiene solo si la respuesta de Jefferson sobre las decisiones de negocio llega esta semana y V1_17 se aplica desde el Windows antes de publicar el Back (T081 y T082). Esa respuesta no se promete, porque es de Jefferson.

## Orden de despliegue (AD-195, J-115 y J-119)

1. V1_17 y `crear_rol_app.sql` en develop y después en la rama principal de Neon, desde el Windows (T081 y T082). Las columnas nuevas tienen valor por defecto vacío, pero la función `abet.categorias_canonicas` conserva el EXECUTE de PUBLIC al nacer, porque el `ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC` de `crear_roles_lectura.sql` no quita el que PUBLIC recibe por defecto (enmienda del 2026-12-08 tras la revisión adversarial, con la comprobación de solo lectura en las dos ramas de Neon). Con eso el Back 0.4.x ya publicado no se rompe aunque falte la concesión. V1_17 cierra igual con un bloque DO que da EXECUTE a `abet_app` si el rol existe, y `crear_rol_app.sql` lo da y lo comprueba con `has_function_privilege`, en la misma ventana y antes de publicar el Back, como defensa por si un administrador revocó ese EXECUTE a PUBLIC. En esa base, sin la concesión, el Back 0.4.x recibiría «permission denied for function categorias_canonicas» en cada INSERT y UPDATE de las dos tablas. Con ella, el Back y el Front actuales no se rompen en ninguno de los dos casos.
2. El Back con `EXIGIR_CLASIFICACION` en 0 a `develop` y a `main` (T083). Guarda y devuelve categorías, y declara sin exigirlas.
3. El Front con las casillas y la condición `completo` a `develop` y a `main` (T083). Un profesor ya clasifica, y el Back nuevo acepta también un Front viejo.
4. Con el Front publicado y el humo existente adaptado (T054, con `clasificarTodo()`) pasado en local con la exigencia encendida, `EXIGIR_CLASIFICACION` pasa a 1 en Production (T084) y Production se despliega de nuevo, porque Vercel lee la variable al arrancar. Desde ahí un cliente sin categorías recibe el 422 de la clasificación. Los escenarios del humo de T056 que leen «Síntesis por PI» son de P2 y no son puerta de este paso.
5. Las historias P2 (T085) no cambian el contrato de las rutas 14 a 16. El libro de la ruta 22 pasa a seis hojas y a trece columnas en «Acciones de mejora».

## Riesgos

- **Congelamiento de `develop`.** `develop` está congelada hasta el 12 de diciembre y los profesores declaran del 7 al 14. J-119 pide una excepción informada para las P1, porque cada declaración anterior a V1_17 queda «Sin clasificar» y se corrige declarando otra vez.
- **Desfase de despliegue.** Un Front anterior con la exigencia encendida recibe un 422 que no puede resolver. El orden de arriba y la bandera lo evitan, y SC-034 lo prueba.
- **Declaraciones anteriores.** Las declaraciones hechas antes de encender la exigencia quedan «Sin clasificar» y pueden dominar el R-18 de este ciclo. La hoja las cuenta aparte y P4 avisa al profesor (US-149).
- **Herencia.** Una categoría heredada puede no corresponder a una causa que el profesor reescribe. La herencia es una lectura que el profesor revisa antes de declarar, porque la ruta 16 exige guardar el borrador (J-120).
- **Permisos de `abet_app`.** `crear_rol_app.sql` aborta si V1_17 da permisos a columnas nuevas sin ampliar sus cadenas. La ampliación va en el mismo cambio (T021). Además, la función de V1_17 conserva el EXECUTE de PUBLIC al nacer, porque `ALTER DEFAULT PRIVILEGES` por esquema no lo quita (enmienda del 2026-12-08 tras la revisión adversarial). Solo si un administrador lo revoca a PUBLIC, y sin la concesión a `abet_app`, cada INSERT y UPDATE falla con el SQLSTATE 42501, que `_violacion()` no mapea. T020 y T021 prueban ese caso con un `REVOKE EXECUTE` explícito de PUBLIC sobre la función después de migrar, y T081 y T082 comprueban en Neon, antes de publicar el Back, que `abet_app` ejecuta la función.
- **Texto oficial.** Los títulos de los cuadros A y B y el «Plan de acción» salen del R-18 oficial de Industrial, que la plantilla de la carrera todavía no confirma (D-72, D-79). La hoja se marca como propuesta y T016 pide la confirmación con un libro de ejemplo inventado.
- **Alcance de la ayuda.** Los tres «supuesto» de Stefanny no salen del correo de Claudia (D-78). La evaluación en Metodología tiene un respaldo parcial, porque Stefanny clasifica cinco acciones de evaluación en Metodología (9 de 12 acciones de las notas de origen), y la infraestructura y la gestión no tienen respaldo. La ayuda usa el alcance que respaldan el correo de Claudia y las clasificaciones de Stefanny, y deja fuera la infraestructura y la gestión. Vive en el Back, así que corregirla no pide migración.
- **Tamaño de la hoja.** Seis PI por curso y varias secciones dan un bloque largo por PI. Un libro de más de 200 filas es válido y la hoja no pagina.
- **Nombres propios.** Un nombre propio en una causa o una acción no se detecta (J-36). La ayuda, la guía y el 422 lo avisan, y la hoja copia el texto tal como se declara.
- **Síntesis del coordinador.** Vive solo en su Excel hasta que Claudia decida D-80. Su ausencia en la base queda como riesgo declarado.

## Contrato de la API que copia el Front

El texto de esta sección entra a `docs/03-api/contrato.md` del Front como sección 20, con los cambios fechados de las secciones 13.3, 13.4 y 13.5, y a `docs/specs/api-contracts.md` como una fila por ruta (T013). No hay rutas nuevas. Las rutas 14, 15 y 16 suman claves aditivas, y los errores nuevos llevan solo `detail`, sin código, como los de la sección 13.

---

## 20. Rutas de la spec 017, clasificación de causas y acciones

### 20.1 Resumen

Las rutas 14, 15 y 16 de la sección 13 suman las categorías de la causa y de la acción de cada indicador. No nace ninguna ruta. Todas las claves nuevas son aditivas, y un cliente que no las conoce sigue funcionando mientras la variable `EXIGIR_CLASIFICACION` del Back valga 0.

| Ruta | Cambio |
| --- | --- |
| 14 `GET /api/cargas/{carga_id}/mejora` | Clave `categorias` con el catálogo, y `categorias_causa` y `categorias_accion` en cada elemento de `borrador.indicadores` y de `declaracion.indicadores` |
| 15 `PUT /api/cargas/{carga_id}/mejora/borrador` | Las claves opcionales `categorias_causa` y `categorias_accion` en cada elemento de `indicadores`, y dos 422 nuevos |
| 16 `POST /api/cargas/{carga_id}/mejora/declaracion` | Las dos listas en cada elemento de la respuesta 201, y un 422 nuevo que depende de `EXIGIR_CLASIFICACION` |

### 20.2 El catálogo

Cuatro categorías, en este orden fijo, iguales para toda carga y para todo rol. El Front no escribe la lista ni la ayuda, las lee de la ruta 14. Los textos de ayuda son una propuesta que Claudia confirma (D-78).

| `codigo` | `nombre` | `ayuda` |
| --- | --- | --- |
| `CONTENIDO` | Contenido | Secuencia, distribución, alcance y pertinencia de los contenidos del curso. Por ejemplo, un tema que se desarrolla tarde o un trabajo final demasiado amplio. Describa el grupo, sin nombres, códigos ni correos de estudiantes. |
| `METODOLOGIA` | Metodología | Estrategias pedagógicas, actividades prácticas y dinámicas de aprendizaje, y criterios, rúbricas e instrumentos de evaluación. Por ejemplo, talleres, exposiciones, coevaluación o la mejora de una rúbrica. Describa el grupo, sin nombres, códigos ni correos de estudiantes. |
| `ALUMNOS` | Alumnos | Asistencia, motivación, involucramiento y responsabilidad, y dificultades para aplicar conocimientos y habilidades cognitivas, técnicas y comunicativas. Por ejemplo, inasistencia, baja motivación, comprensión lectora o capacidad de análisis. Describa el grupo, sin nombres, códigos ni correos de estudiantes. |
| `ARTICULACION_CURRICULAR` | Articulación curricular | Alineamiento entre asignaturas y dominio de las competencias que el curso supone aprendidas antes. Por ejemplo, el manejo de un software o de una técnica que el curso da por sabida. Describa el grupo, sin nombres, códigos ni correos de estudiantes. |

### 20.3 `GET /api/cargas/{carga_id}/mejora`

Sin cuerpo y con el mismo alcance de la sección 13.3. La respuesta suma `categorias` al nivel superior y las dos listas a cada indicador.

```jsonc
// Respuesta 200 para docente410@example.invalid con la 410 de 450002 declarada y clasificada. Los textos son inventados.
{
  "categorias": [
    { "codigo": "CONTENIDO", "nombre": "Contenido", "ayuda": "..." },
    { "codigo": "METODOLOGIA", "nombre": "Metodología", "ayuda": "..." },
    { "codigo": "ALUMNOS", "nombre": "Alumnos", "ayuda": "..." },
    { "codigo": "ARTICULACION_CURRICULAR", "nombre": "Articulación curricular", "ayuda": "..." }
  ],
  "declaracion": {
    "declarada_en": "2026-12-09T15:10:00-05:00",
    "indicadores": [
      {
        "pi": "5.1", "tipo": "OPORTUNIDAD_MEJORA", "estado": "PROPUESTA",
        "causa": "La entrega coincidió con la semana de parciales.",
        "accion": "Mover la entrega a la semana 10 y revisar el avance en clase.",
        "categorias_causa": ["ALUMNOS"],
        "categorias_accion": ["CONTENIDO", "METODOLOGIA"]
      }
    ]
  },
  "borrador": {
    "version": 3,
    "actualizado_en": "2026-12-09T15:09:00-05:00",
    "indicadores": [
      {
        "pi": "5.1", "tipo": "OPORTUNIDAD_MEJORA",
        "causa": "La entrega coincidió con la semana de parciales.",
        "accion": "Mover la entrega a la semana 10 y revisar el avance en clase.",
        "categorias_causa": ["ALUMNOS"],
        "categorias_accion": ["CONTENIDO", "METODOLOGIA"]
      }
    ]
  },
  "borrador_pendiente": false,
  "heredado_de": null,
  "puede_editar": true
}
```

Reglas y por qué existen.

- `categorias` está siempre, también con `declaracion` y `borrador` nulos y también para la coordinación. Tiene cuatro elementos con `codigo`, `nombre` y `ayuda`, en el orden del catálogo.
- `categorias_causa` y `categorias_accion` son arreglos de códigos, nunca nulos. Van sin repetir y en el orden del catálogo, no en el orden en que el profesor las marcó. Una lista vacía significa «sin clasificar» y es el valor de toda declaración hecha antes de V1_17.
- Una categoría pertenece al campo que clasifica. La herencia del reemplazo (`heredado_de` distinto de nulo) copia las categorías de un campo solo si copia su texto, y las copia aunque el tipo del indicador cambie.
- La coordinación que no dicta la sección recibe `borrador` nulo y, por tanto, ninguna categoría del borrador. Sí recibe las de `declaracion`.
- Un cliente que no encuentra la clave `categorias` trata el Back como anterior a la 017 y no muestra casillas.
- Errores 401 y 403 como en la sección 13.3.

### 20.4 `PUT /api/cargas/{carga_id}/mejora/borrador`

El cuerpo sigue cerrado. Cada elemento de `indicadores` admite ahora estas claves, `pi`, `tipo`, `causa`, `accion`, `categorias_causa` y `categorias_accion`. Las dos últimas son opcionales, y una clave ausente deja la lista vacía. Un indicador que falta en el cuerpo queda con su causa, su acción y sus dos listas vacías.

```jsonc
{
  "version": 3,
  "indicadores": [
    {
      "pi": "5.1", "tipo": "OPORTUNIDAD_MEJORA",
      "causa": "La entrega coincidió con la semana de parciales.",
      "accion": "Mover la entrega a la semana 10 y revisar el avance en clase.",
      "categorias_causa": ["ALUMNOS"],
      "categorias_accion": ["METODOLOGIA", "CONTENIDO"]
    }
  ]
}
```

Respuesta 200 sin cambios, `{ "version": 4, "actualizado_en": "..." }`. Las categorías se guardan con el texto bajo la misma versión.

Errores en el orden en que se evalúan. Los marcados con «nuevo» son de la 017.

1. 401 sin sesión y 403 «La sección no está a su cargo.».
2. 422 «La petición no tiene la forma esperada.» si el cuerpo no es un JSON de objeto.
3. 422 «El cuerpo trae claves que esta ruta no admite.», también para una clave ajena dentro de un indicador.
4. 422 «La petición no tiene la forma esperada.» si la versión no es un entero no negativo, si `indicadores` no es un arreglo, si un elemento está mal formado o si `categorias_causa` o `categorias_accion` está presente y no es un arreglo de textos, también con el valor nulo (nuevo para estas dos claves).
5. 422 «Cada indicador va una sola vez en el cuerpo.».
6. 422 «La categoría no pertenece al catálogo.» si algún código no es uno de los cuatro, con las mayúsculas exactas (nuevo).
7. 422 «Cada categoría va una sola vez en cada lista.» si una lista repite un código, lo que incluye toda lista de más de cuatro elementos (nuevo).
8. 409 «La carga no está publicada y no admite causas ni acciones.», con `reemplazada_por` si corresponde.
9. 422 «El indicador X no pertenece a esta carga.», 422 «El indicador X no lleva registro porque su semáforo no tiene dato.» y 422 «El tipo de registro de cada indicador lo fija su semáforo.».
10. 422 «Cada campo admite hasta 800 caracteres.», 422 «El texto trae caracteres que no se pueden guardar.» y 422 «La declaración no puede llevar códigos ni correos...» de `normalizar()`, los de la sección 13, en ese orden y antes del 409 de la versión.
11. 409 «Otra pestaña guardó un texto más reciente.», con `borrador` y sus categorías.
12. 422 «La declaración no puede llevar códigos ni correos...» y 422 «La categoría no pertenece al catálogo.» si la base rechaza el texto o una lista que la API dejó pasar. Ningún CHECK sale como 500.

Los 422 de las categorías no repiten el valor recibido, y el registro del servidor guarda solo el SQLSTATE y la restricción. Una categoría sin texto es válida en el borrador (J-117).

### 20.5 `POST /api/cargas/{carga_id}/mejora/declaracion`

El cuerpo no cambia, `{ "version": N }`. La respuesta 201 suma a cada elemento de `indicadores` las claves `categorias_causa` y `categorias_accion`, copiadas del borrador de esa versión.

```jsonc
{
  "declarada_en": "2026-12-09T15:10:00-05:00",
  "indicadores": [
    {
      "pi": "5.1", "tipo": "OPORTUNIDAD_MEJORA", "estado": "PROPUESTA",
      "causa": "La entrega coincidió con la semana de parciales.",
      "accion": "Mover la entrega a la semana 10 y revisar el avance en clase.",
      "categorias_causa": ["ALUMNOS"],
      "categorias_accion": ["CONTENIDO", "METODOLOGIA"]
    }
  ]
}
```

Errores en el orden en que se evalúan.

1. 401 y 403 «La sección no está a su cargo.».
2. 422 «La petición no tiene la forma esperada.» y 422 «El cuerpo trae claves que esta ruta no admite.».
3. 409 «La carga no está publicada y no admite causas ni acciones.».
4. 409 «El conjunto de reglas no define la meta o el nivel esperado. La declaración espera a la Coordinación.».
5. 422 «Complete la causa y la acción de cada indicador.» si el borrador no existe.
6. 409 «El borrador cambió después de este guardado. Guarde otra vez antes de declarar.».
7. 422 «Complete la causa y la acción de cada indicador.» si un indicador con calificados trae la causa o la acción ausente o en blanco.
8. 422 «Clasifique la causa y la acción de cada indicador con al menos una categoría.» (nuevo). Con `EXIGIR_CLASIFICACION` igual a 1 responde si algún indicador con calificados trae una de las dos listas vacías. Con la variable en 0 responde solo si un indicador trae una lista llena y la otra vacía, y acepta los dos campos vacíos. Va después de los dos «Complete…», que el 409 de la versión separa, y antes de los 422 del texto, así que el 422 de la clasificación es el paso 8 y nunca precede al 409 del paso 6.
9. 422 «Cada campo admite hasta 800 caracteres.», 422 «El texto trae caracteres que no se pueden guardar.» y 422 «La declaración no puede llevar códigos ni correos...» de `normalizar()`, los de la sección 13, en ese orden.
10. 422 «El análisis no cabe en el R-17. Acorte la causa o la acción de algún indicador.».
11. 422 «La declaración no puede llevar códigos ni correos...» y 422 «Clasifique la causa y la acción de cada indicador con al menos una categoría.» si la base rechaza lo que la API dejó pasar.

El 422 de la clasificación no repite textos ni categorías. Reclasificar una declaración anterior es declarar otra vez desde un borrador clasificado, y la declaración anterior sigue guardada sin cambios. El R-17 no lleva las categorías y sale igual con o sin ellas.

### 20.6 Lo que esta sección no cubre

- El libro de la ruta 22. Su forma de respuesta no cambia, pero trae seis hojas y las dos columnas nuevas de «Acciones de mejora», y su contrato de archivo vive en la spec viva `r18`.
- Un detalle escrito por categoría, el rechazo de textos de relleno y una causa opcional en la buena práctica (D-81 y D-82).
- Guardar la síntesis del coordinador en la app (D-80).
