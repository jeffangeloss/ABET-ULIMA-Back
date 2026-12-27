# ABET-ULIMA-Back

Backend del sistema de medición ABET de la Carrera de Ingeniería Ambiental de la Universidad de Lima. Recibe el export de Blackboard de una sección, lo valida, guarda sus datos en PostgreSQL 18 (Neon, us-east-1) en una sola transacción y genera el Excel del R-17 con la constancia de la carga, que el profesor conserva como evidencia.

## Estado del Back al 2026-12-20

- **Production (`main`)**. La versión 0.21.0 está en servicio desde el 2026-12-18. Los profesores cargan el archivo de calificaciones de Blackboard, declaran las causas y acciones de mejora por indicador de desempeño (PI) y descargan el R-17 de su sección. La coordinación descarga el R-18 oficial y el paquete de documentos por resultado de aprendizaje (SO). El tablero muestra los resultados que corresponden a cada rol. [Release v0.21.0](https://github.com/jeffangeloss/ABET-ULIMA-Back/releases/tag/v0.21.0), [cambios de Production](https://github.com/jeffangeloss/ABET-ULIMA-Back/blob/v0.21.0/CHANGELOG.md).
- **Desarrollo (`develop`)**. La versión 0.24.0 suma los avisos y los mensajes entre la coordinación y los docentes (spec 028), el ingreso con un código por correo y el filtro por curso del tablero. Está lista para publicarse cuando Jefferson lo pida. [CHANGELOG.md](CHANGELOG.md), [MEMORIA.md](MEMORIA.md#punto-actual).

## About (English)

ABET-ULIMA-Back supports ABET assessment for the Environmental Engineering program at Universidad de Lima (Peru). Professors upload Blackboard grade exports. The API validates each export, saves its data in a single PostgreSQL transaction and generates the R-17 section report in Excel. Professors record the causes and improvement actions for each performance indicator (PI). Course coordinators can download the official R-18 course report and an evidence package for each student outcome (SO).

- Stack: Python with FastAPI, PostgreSQL 18 on Neon with Flyway migrations, deployed on Vercel. The web client is [ABET-ULIMA-Front](https://github.com/jeffangeloss/ABET-ULIMA-Front) (React and TypeScript).
- Production (`main`) runs version 0.21.0 with dashboards scoped to each role. Vercel deployed this version on December 18, 2026. [Release v0.21.0](https://github.com/jeffangeloss/ABET-ULIMA-Back/releases/tag/v0.21.0).
- Development (`develop`) is at version 0.24.0, with notices and messages between coordinators and professors (spec 028), sign-in with an emailed code and the course filter on the dashboard. It is ready to publish on Jefferson's request. [CHANGELOG.md](CHANGELOG.md), [MEMORIA.md](MEMORIA.md#punto-actual).
- Method: each feature starts as a spec with user stories and Gherkin acceptance criteria in `specs/`, and every change goes through a pull request and is logged in `MEMORIA.md`.
- Privacy: the repository holds only made-up data (student codes that start with 99), and no student name is stored or shown.
- License: MIT, see `LICENSE`.
- Documentation and code comments are in Spanish.

## Antes de trabajar

1. Leer `MEMORIA.md`, que dice dónde quedó el trabajo, y `AGENTS.md`, que fija las reglas para personas y agentes.
2. Activar la revisión local una vez por clon con `git config core.hooksPath scripts/hooks`.
3. Revisar `docs/devops.md` para las ramas, las versiones y los entornos.

## Reglas que no cambian

- Desde el 2026-11-19 la universidad autoriza los datos reales en Neon y en Vercel (D-10). El repositorio sigue solo con datos inventados (códigos de estudiante que empiezan con 99).
- Ningún nombre de estudiante se guarda ni se muestra.
- Ninguna credencial entra al repositorio ni a los registros.
- Todo cambio entra por PR a `develop` y actualiza `MEMORIA.md`.

## Demo del corte 1

La demo corre en la Mac, sin Neon, con PostgreSQL 18 y uv instalados.

```bash
bash scripts/demo_corte1.sh                      # salida en ${TMPDIR:-/tmp}/abet_demo_corte1
bash scripts/demo_corte1.sh /ruta/de/salida      # salida en otra carpeta
bash scripts/demo_corte1.sh --conservar          # deja el clúster arriba y dice cómo conectarse y apagarlo
```

El guion arma con `db/pruebas/cluster_desechable.sh` un clúster desechable con su socket propio, así que nunca toca el clúster de la Mac. En él crea una base con las migraciones, las vistas del R-17, la guardia de datos inventados, el rol de la aplicación y los datos inventados de 2026-2. Con `SET ROLE` a ese rol, el comando `python -m abet_carga` muestra lo siguiente.

- `docente410@example.invalid` carga `export_inventado_410_sin_nivel.xlsx` en la 410 de 450002 y ve 11 filas leídas, 10 aceptadas y 1 rechazada (fila 3, PI 5.2, `NIVEL_NO_NUMERICO`), con la huella SHA-256 (Secure Hash Algorithm de 256 bits) del archivo y sin ningún nombre ni valor leído.
- La segunda carga del mismo archivo responde `YA_PUBLICADA` con la misma carga y no agrega filas.
- El R-17 `R017_450002_410_2026-2_PROVISIONAL.xlsx` y `constancia_<carga>.json` quedan en la carpeta de salida, con 60,0 %, 60,0 % y 70,0 % en 5.1, 5.2 y 5.3, y las consultas de control Q01 a Q14 dan 0 filas.
- Con `db/datos/varias_secciones_2026_2_inventado.sql`, `docente.varias@example.invalid` ve rechazados el export de la 410 de 450010 en su 412 y el de la 412 de 450010 en la 412 de 450002, publica cada export en su sección y recibe «La sección no está a su cargo.» en la 410 de 450002.

El guion sale con 0 solo si ve esas cifras. El comando también sirve solo, con `--base` o `DATABASE_URL` y `CONJUNTO_REGLAS` en el entorno, y `python -m abet_carga --help` lista sus subcomandos `cargar` y `r17`.

En el corte 1 todavía no existían la interfaz de programación de aplicaciones (application programming interface, API) de FastAPI (T036 a T038), las pantallas del Front ni la base en Neon, que llegaron en los cortes siguientes.

## Licencia

El código se publica con la licencia MIT. El texto está en `LICENSE`.
