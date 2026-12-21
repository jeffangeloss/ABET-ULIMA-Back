# language: es
#
# Escenarios de aceptación de US-364 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). Cada curso pide piezas
# distintas y, sin plantilla propia, usa la general sembrada por V1_23 (AD-457).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-324 y FR-325.
#
# Este archivo usa solo datos inventados, con la plantilla general de la migración V1_23, el curso 450002 sin plantilla propia, el
# curso inventado 999201 con la sección 801 de 2026-2 y plantillas propias, correos del dominio reservado example.invalid y un
# clúster desechable. Lo prueba pytest-bdd con el cliente de prueba de FastAPI y con la conexión del dueño y la del rol de la
# aplicación.

Característica: La plantilla del curso
  Como profesor, quiero que la pantalla me diga qué piezas pide mi curso en el periodo, con sus tipos de archivo y si son
  obligatorias, para juntar lo que corresponde sin preguntar.

  Antecedentes:
    Dado la asignatura 450002 con la sección 410 de 2026-2 y su carga PUBLICADA, con 13 filas en el export y 11 aceptadas
    Y las aceptadas son 99000001 a 99000011, cada una con nivel en los PI 5.1, 5.2 y 5.3, y 99000012 y 99000013 fueron rechazadas
    Y 99000001 tiene los niveles 4, 3 y 3 y 99000004 tiene los niveles 2, 3 y 4
    Y profesor.410@example.invalid dicta la 410
    Y el curso 999201 «Curso Inventado de Plantillas» con la sección 801 de 2026-2, carga PUBLICADA y 4 alumnos evaluados, dictada por profesor.801@example.invalid
    Y ninguna plantilla propia para 450002 ni para 999201

  @spec027 @corte1 @US-364
  Escenario: Un curso sin plantilla usa la general
    Cuando profesor.410@example.invalid pide la ruta 32 de la 410
    Entonces «plantilla» trae la versión 1 con 1 pieza
    Y la pieza 1 es «Trabajo», obligatoria, de modo LIBRE y con los tipos pdf, doc y docx
    Y ninguna pieza se llama «Rubrica», porque la rúbrica de medición la arma el sistema

  @spec027 @corte1 @US-364
  Escenario: Un curso con plantilla propia en el periodo usa la suya en su orden
    Dado una plantilla de 999201 en 2026-2, versión 1, con «Informe» en el orden 1 (obligatoria, modo GRUPO, tipos pdf y docx), «Modelo» en el 2 (obligatoria, modo GRUPO, tipo zip) y «Bitácora» en el 3 (no obligatoria, modo ALUMNO, tipo pdf)
    Cuando profesor.801@example.invalid pide la ruta 32 de la 801
    Entonces «plantilla» trae el plantilla_id de esa plantilla con 3 piezas, en el orden 1, 2 y 3
    Y los rótulos son «Informe», «Modelo» y «Bitácora»

  @spec027 @corte1 @US-364
  Escenario: La plantilla del curso sin periodo vale para todos sus periodos
    Dado una plantilla de 999201 sin periodo, versión 1, con la pieza «Informe» obligatoria
    Y la sección 701 de 999201 en 2026-1 con carga PUBLICADA, dictada por profesor.701@example.invalid
    Cuando profesor.801@example.invalid pide la ruta 32 de la 801 y profesor.701@example.invalid pide la de la 701
    Entonces las dos respuestas traen el mismo plantilla_id y la pieza «Informe»

  @spec027 @corte1 @US-364
  Escenario: La versión más alta de la plantilla manda
    Dado dos plantillas de 999201 en 2026-2, la versión 1 con la pieza «Informe» y la versión 2 con las piezas «Informe» y «Modelo»
    Cuando profesor.801@example.invalid pide la ruta 32 de la 801
    Entonces «plantilla» trae «version» 2 con 2 piezas

  @spec027 @corte1 @US-364
  Escenario: Una pieza con un tipo fuera de la lista se rechaza al cargarla
    Cuando el dueño inserta una pieza de plantilla con el tipo «exe»
    Entonces la base rechaza la fila por la restricción CHECK de tipos
    Y la plantilla no queda con esa pieza

  @spec027 @corte1 @US-364
  Escenario: Una pieza con un nombre de ocho cifras se rechaza
    Cuando el dueño inserta una pieza de plantilla con el nombre «99000001»
    Entonces la base rechaza la fila por la restricción CHECK del nombre
    Y la plantilla no queda con esa pieza

  @spec027 @corte1 @US-364
  Escenario: Una pieza cuyo nombre empieza con Rubrica se rechaza
    Cuando el dueño inserta una pieza de plantilla con el nombre «Rubrica» y otra con el nombre «Rubrica_general»
    Entonces la base rechaza las dos filas por la restricción CHECK del nombre
    Y la plantilla no queda con esas piezas

  @spec027 @corte1 @US-364
  Escenario: El rol de la aplicación no escribe plantillas
    Cuando el rol abet_app intenta un INSERT, un UPDATE y un DELETE en abet.plantilla_trabajos y en abet.pieza_plantilla
    Entonces cada intento falla con permiso denegado
    Y el rol abet_app sí puede leer las dos tablas con SELECT
