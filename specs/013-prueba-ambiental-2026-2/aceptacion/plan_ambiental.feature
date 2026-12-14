# language: es
#
# Escenarios de aceptación de US-114 de la spec 013-prueba-ambiental-2026-2 (épica EP-13, propuesta). El guion de plan
# (propuesta, db/datos/plan_ambiental_2026_2.sql) registra el plan de 2026-2 de los cursos de la prueba con los PI de D-66
# en VALUES y las descripciones de un CSV fuera de todo repositorio. Los escenarios de FR-013 corren
# db/datos/instrumento_plan_ambiental_2026_2.sql, que pone en el plan de 2026-2 de los cinco cursos la evaluación que nombra
# la tabla de evaluación de su sílabo (D-67). Los de FR-014 dan a los dos guiones el permiso explícito -v con_cargas, con
# los cursos cuyas filas con cargas pueden cambiar.
#
# Este archivo usa solo datos inventados. El CSV de descripciones de las pruebas vive en una carpeta temporal fuera del
# repositorio y trae textos inventados.

Característica: Plan de medición de los cursos de Ambiental en 2026-2
  Como Jefferson, quiero registrar el plan de 2026-2 de los cursos de la prueba, para que el export de cada profesor
  tenga contra qué leerse.

  Antecedentes:
    Dado una base desechable con la vigencia AMB-2026 en 2026-2 y el plan de 450002 con «Texto de prueba.»
    Y la marca de entorno preview
    Y un CSV inventado de descripciones en una carpeta temporal fuera del repositorio

  @spec013 @corte1 @US-114
  Escenario: En seco informa y con aplicar registra sin duplicar
    Cuando corre el plan sin aplicar
    Entonces informa una fila nueva por curso y PI de D-66 y la base no cambia
    Y con aplicar registra esas filas
    Y una segunda corrida con aplicar informa 0 filas nuevas

  @spec013 @corte1 @US-114
  Escenario: Una descripción distinta se actualiza y se informa
    Dado el CSV con otra descripción para 450002
    Cuando corre el plan con aplicar
    Entonces el plan de 450002 deja «Texto de prueba.» y lleva la descripción del CSV
    Y el informe dice cuántas descripciones cambió

  @spec013 @corte1 @US-114
  Escenario: Un PI ajeno a los SO del curso detiene todo
    Dado el PI 1.1 declarado para 450004, que solo tributa al SO 6
    Cuando corre el plan con aplicar
    Entonces termina con error y nombra 450004 y 1.1
    Y la base no cambia

  @spec013 @corte1 @US-114
  Escenario: Una fila con cargas no cambia
    Dado una carga PUBLICADA de 450002 sobre el PI 5.1
    Y el CSV con otra descripción para 450002
    Cuando corre el plan con aplicar
    Entonces termina con error, nombra 450002 y la base no cambia

  @spec013 @corte1 @US-114
  Escenario: El CSV dentro de un repositorio no se lee
    Dado el CSV de descripciones dentro de un repositorio de git
    Cuando corre el plan
    Entonces termina con error sin leerlo

  @spec013 @corte1 @US-114
  Escenario: Cada curso da su R-17 de Ambiental con sus PI
    Dado el plan registrado con aplicar
    Y una sección inventada de cada curso con su profesor de example.invalid
    Cuando cada profesor sube un export inventado con las columnas de sus PI y declara su análisis
    Entonces cada curso da un R-17 PROVISIONAL con «Carrera de Ingeniería Ambiental» y sus PI

  @spec013 @corte1 @US-114
  Escenario: El instrumento del sílabo reemplaza al del catálogo en el plan de los cinco cursos
    Dado el plan registrado con aplicar
    Cuando corre el instrumento del sílabo sin aplicar
    Entonces informa los instrumentos y las filas que cambiaría y la base no cambia
    Y con aplicar cada curso declarado lleva el instrumento de su sílabo
    Y el catálogo de la carrera conserva su instrumento
    Y una segunda corrida con aplicar informa 0 filas cambiadas

  @spec013 @corte1 @US-114
  Escenario: Un curso declarado con cargas detiene el instrumento del sílabo
    Dado el plan registrado con aplicar
    Y una sección inventada de cada curso con su profesor de example.invalid
    Y una carga PUBLICADA de 450004 sobre el PI 6.1
    Cuando corre el instrumento del sílabo con aplicar
    Entonces termina con error, nombra 450004 y la base no cambia

  @spec013 @corte1 @US-114
  Escenario: En la rama principal el instrumento se escribe solo con la huella de la corrida en seco
    Dado el plan registrado con aplicar
    Y la marca de entorno production
    Cuando corre el instrumento del sílabo con aplicar
    Entonces termina con error porque falta -v principal y la base no cambia
    Y con -v principal y aplicar, sin la huella o con otra, termina con error y la base no cambia
    Y con -v principal, aplicar y la huella de la corrida en seco cada curso declarado lleva el instrumento de su sílabo

  @spec013 @corte1 @US-114
  Escenario: El R-17 nombra la evaluación del sílabo
    Dado el plan registrado con aplicar
    Y el instrumento del sílabo registrado con aplicar
    Y una sección inventada de cada curso con su profesor de example.invalid
    Cuando cada profesor sube un export inventado con las columnas de sus PI y declara su análisis
    Entonces el R-17 de cada curso nombra la evaluación de su sílabo

  @spec013 @corte1 @US-114
  Escenario: Una descripción con cargas cambia solo con el permiso explícito de su curso
    Dado una carga PUBLICADA de 450002 sobre el PI 5.1
    Y el CSV con otra descripción para 450002
    Cuando corre el plan con aplicar y el permiso de 450004
    Entonces termina con error, nombra 450002 y la base no cambia
    Y con aplicar y el permiso de 450002 el plan de 450002 lleva la descripción del CSV
    Y el informe nombra 450002 entre los cursos con cargas que cambiaron

  @spec013 @corte1 @US-114
  Escenario: El instrumento de un curso con cargas cambia solo con el permiso explícito de su curso
    Dado el plan registrado con aplicar
    Y una carga PUBLICADA de 450002 sobre el PI 5.1
    Cuando corre el instrumento del sílabo con aplicar
    Entonces termina con error, nombra 450002 y la base no cambia
    Y con aplicar y el permiso de 450002 cada curso declarado lleva el instrumento de su sílabo
    Y el informe nombra 450002 entre los cursos con cargas que cambiaron
