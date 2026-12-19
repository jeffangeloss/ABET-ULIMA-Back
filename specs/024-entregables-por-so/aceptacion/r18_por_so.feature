# language: es
#
# Escenarios de aceptación de US-314 de la spec 024-entregables-por-so (épica EP-24, propuesta). La ruta 22 con `so` entrega el R-18
# del curso con solo los PI de ese SO, con las mismas cifras, causas y acciones que el R-18 sin `so` (FR-245). Las guardias de la
# ruta (varias carreras, reglas distintas, R-17 pendientes, 44 secciones, seis PI, sin declarar, desactualizado) siguen siendo del
# curso entero y se evalúan en el orden de hoy; el filtro por SO va al final, con analisis_curso.del_so(estado, analisis, so)
# (FR-243, FR-244, AD-396). Un cambio en un PI de otro SO deja desactualizado también el R-18 de este SO.
# Spec: specs/024-entregables-por-so/spec.md, FR-243 a FR-246 y FR-251. Enmienda con fecha a
# specs/022-r18-oficial/aceptacion/r18_descarga_oficial.feature y r18_resumen_por_categorias.feature, que sin so no cambian (FR-230).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes de 99200000 en adelante
# (tests/cargas_de_prueba.py:769-817).
# - 999001 «Curso de prueba R-18» de mundo_022(conexion, pis=("4.1", "4.2", "5.1", "5.2")), periodo 2026-2, carrera AMB, nivel
#   esperado 3, meta de 70,0 %, secciones 901, 902 y 903 con su R-17 completo. Mide los SO 4 y 5.
# - Cifras de cada PI (mundo_022 copia las del PI 1.1 a todo PI que no está en CIFRAS_022): la 901 logra 15 de 20 (75,0 %), la 902
#   logra 6 de 10 (60,0 %) y la 903 logra 9 de 10 (90,0 %). El curso logra 30 de 40 (75,0 %) en cada uno de los cuatro PI.
#   En la fila de cada sección, F cuenta los que no llegan al nivel esperado, G los que llegan y H la suma: la 901 trae 5, 15 y
#   20, la 902 trae 4, 6 y 10 y la 903 trae 1, 9 y 10.
# - Análisis del curso declarado por coordinacion.curso@example.invalid, causa y acción por PI:
#     4.1 · «La rúbrica llegó tarde.» · «Publicar la rúbrica en la primera semana.»
#     4.2 · «Faltó práctica guiada.» · «Agregar dos sesiones de práctica.»
#     5.1 · «El muestreo se vio tarde.» · «Adelantar el muestreo dos semanas.»
#     5.2 · «El informe no tenía formato.» · «Entregar una plantilla de informe.»
# - Cuentas: coordinacion.curso@example.invalid (COORDINADOR con fila de asignatura 999001).
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ (test_r18_descarga_oficial_feature.py y pasos_r18_oficial.py) y se
#   reutilizan con el mismo texto. «(paso nuevo)» marca el que no existe en develop y «(paso ampliado)» el que existe y admite
#   ahora so o los datos nuevos.
# - La ruta 22 es GET /api/resumen-curso/r18.xlsx. «El R-18 sin so» es el que entrega la misma ruta, en el mismo estado, sin el
#   parámetro. Los escenarios que comparan celdas abren los dos libros con openpyxl.
# - Las hojas del R-18 son «I_y_II», «III_y_IV», «Resumen por categorías» y «Constancia». El cuadro de conteo de cada PI se llama
#   «Conteo por categoría del PI {pi}» (abet_carga/r18.py:524). Este archivo no escribe coordenadas de celda, porque la geometría
#   de la plantilla depende de cuántos PI trae el libro (specs/022-r18-oficial/aceptacion/r18_hojas_oficiales.feature).
# - verificar: los PI 5.1 y 5.2 en 999001 necesitan que mundo_022() acepte pis con SO 5, y asignatura_so de 999001 solo trae los SO
#   1 a 4 (tests/cargas_de_prueba.py:784-788).
# - Los 409 son {"detail": mensaje} sin código y son los de la 022 (r18_descarga_oficial.feature).

Característica: El R-18 de un SO trae solo sus PI
  Como coordinación de un curso que mide dos SO, quiero el R-18 de un SO con solo sus PI, las cifras del curso y el análisis
  declarado, para subirlo en la carpeta de ese SO.

  Antecedentes:
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que el análisis del curso declara para el PI 4.1 la causa "La rúbrica llegó tarde." y la acción "Publicar la rúbrica en la primera semana."
    Y que el análisis del curso declara para el PI 4.2 la causa "Faltó práctica guiada." y la acción "Agregar dos sesiones de práctica."
    Y que el análisis del curso declara para el PI 5.1 la causa "El muestreo se vio tarde." y la acción "Adelantar el muestreo dos semanas."
    Y que el análisis del curso declara para el PI 5.2 la causa "El informe no tenía formato." y la acción "Entregar una plantilla de informe."
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después

  # ---------------------------------------------------------------------------------------------------------------
  # El contenido del libro (FR-245)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-314
  Escenario: El R-18 del SO 4 trae solo los PI 4.1 y 4.2 con las cifras y el análisis del R-18 completo
    # (paso nuevo)
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2", asignatura "999001" y so "4"
    # (paso ampliado) la expresión del nombre admite _SO{n}
    Entonces la respuesta es 200 con el tipo de un libro de Excel y el nombre R018_999001_2026-2_SO4.xlsx
    Y las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff
    # (paso nuevo)
    Y la hoja «I_y_II» trae los bloques de los PI 4.1 y 4.2 y ningún bloque de los PI 5.1 ni 5.2
    # (paso nuevo)
    Y en cada bloque la 901 dice 5 en F, 15 en G, 20 en H y 0.75 en I, la 902 dice 4, 6, 10 y 0.6, y la 903 dice 1, 9, 10 y 0.9
    # (paso nuevo)
    Y el total de cada bloque guarda 0.75 con formato «0.00%», porque 30 de los 40 calificados logran
    # (paso nuevo)
    Y la hoja «III_y_IV» trae la causa «La rúbrica llegó tarde.» y la acción «Publicar la rúbrica en la primera semana.» del PI 4.1 y la causa «Faltó práctica guiada.» y la acción «Agregar dos sesiones de práctica.» del PI 4.2
    # (paso nuevo)
    Y ninguna celda del libro dice «El muestreo se vio tarde.» ni «El informe no tenía formato.»
    # (paso nuevo)
    Y las filas de los PI 4.1 y 4.2 son iguales celda por celda a las del R-18 sin so, en «I_y_II» y en «III_y_IV»
    # (paso nuevo)
    Y la causa y la acción de cada PI del libro son las de abet.r18_declaracion_pi de la declaración vigente

  @spec024 @corte1 @US-314
  Esquema del escenario: El R-18 de cada SO trae solo los PI de su SO
    # (paso nuevo)
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2", asignatura "999001" y so "<so>"
    Entonces la respuesta es 200 con el tipo de un libro de Excel y el nombre R018_999001_2026-2_SO<so>.xlsx
    # (paso nuevo)
    Y la hoja «I_y_II» trae los bloques de los PI <presentes> y ningún bloque de los PI <ausentes>
    # (paso nuevo)
    Y el libro trae 2 cuadros de conteo, uno por PI del SO, y ninguno de los PI <ausentes>

    Ejemplos:
      | so | presentes | ausentes  |
      | 4  | 4.1 y 4.2 | 5.1 y 5.2 |
      | 5  | 5.1 y 5.2 | 4.1 y 4.2 |

  # ---------------------------------------------------------------------------------------------------------------
  # «Resumen por categorías» (FR-245)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-314
  Escenario: La hoja «Resumen por categorías» cuenta solo los PI del SO
    # (paso nuevo)
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2", asignatura "999001" y so "4"
    Entonces las hojas son "I_y_II", "III_y_IV", "Resumen por categorías" y "Constancia", en ese orden
    # (paso nuevo)
    Y «Resumen por categorías» trae los cuadros «Conteo por categoría del PI 4.1» y «Conteo por categoría del PI 4.2», y ningún cuadro de los PI 5.1 ni 5.2
    # (paso nuevo)
    Y el conteo de cada PI del libro es igual, fila por fila y columna por columna, al conteo del mismo PI en el R-18 sin so
    # (paso nuevo)
    Y la lista de textos de cada bloque trae solo las secciones y las filas «Curso» de su PI, igual que el R-18 sin so
    # «Resumen por categorías» se recalcula solo, porque recorre estado.cifras.plan, que del_so() ya filtró (FR-245).

  # ---------------------------------------------------------------------------------------------------------------
  # Las guardias son del curso (FR-244, AD-396, J-198)
  # ---------------------------------------------------------------------------------------------------------------

  # La ruta evalúa sus guardias sobre el curso entero y después aplica del_so(), así que el 409 es el mismo con cualquier so y sin so.
  # Un cambio de cifras en el PI 5.1 deja desactualizado el análisis también para el SO 4.
  @spec024 @corte1 @US-314
  Esquema del escenario: Un cambio en el SO 5 deja desactualizado también el R-18 del SO 4
    # (paso nuevo)
    Dado que la 902 reemplazó su carga por la 512 con la declaración 712 completa y otras cifras solo en el PI 5.1, y el análisis no se declaró de nuevo
    Cuando "coordinacion.curso@example.invalid" pide GET /api/resumen-curso/r18.xlsx?periodo=2026-2&asignatura=999001<consulta>
    Entonces la respuesta es 409 con el detail «El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.»
    Y la respuesta no trae Content-Disposition
    Y la ruta no arma ningún libro, ni siquiera con una fila «Pendiente»

    Ejemplos:
      | consulta |
      | &so=4    |
      | &so=5    |
      |          |

  @spec024 @corte1 @US-314
  Esquema del escenario: La ruta 22 con so responde el mismo 409 que sin so cuando el curso no está listo
    Dado que <estado>
    Cuando "coordinacion.curso@example.invalid" pide GET /api/resumen-curso/r18.xlsx?periodo=2026-2&asignatura=999001<consulta>
    Entonces la respuesta es 409 con el detail «<detail>»
    Y la respuesta no trae Content-Disposition

    Ejemplos:
      | estado                                                                                             | consulta | detail                                                                                              |
      | la 903 tiene su carga 503 sin declaración vigente del R-17, y la 901 y la 902 tienen R-17 completo | &so=4    | Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos. |
      | la 903 tiene su carga 503 sin declaración vigente del R-17, y la 901 y la 902 tienen R-17 completo |          | Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos. |
      | las tres tienen R-17 completo y no hay ni borrador ni declaración del análisis                      | &so=4    | Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.           |
      | las tres tienen R-17 completo y no hay ni borrador ni declaración del análisis                      | &so=5    | Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.           |
      | las tres tienen R-17 completo y no hay ni borrador ni declaración del análisis                      |          | Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.           |

  # ---------------------------------------------------------------------------------------------------------------
  # El nombre y la Constancia (FR-246, J-194)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-314
  Esquema del escenario: El nombre del R-18 lleva _SO{n} antes de _PROVISIONAL
    # (paso nuevo)
    Dado que el conjunto de reglas de las tres secciones <estado_del_conjunto>
    Cuando "coordinacion.curso@example.invalid" pide GET /api/resumen-curso/r18.xlsx?periodo=2026-2&asignatura=999001<consulta>
    Entonces la respuesta es 200 con el tipo de un libro de Excel y el nombre <nombre>
    Y la cabecera Content-Disposition trae attachment y el nombre <nombre>

    Ejemplos:
      | estado_del_conjunto  | consulta | nombre                                      |
      | está aprobado        | &so=4    | R018_999001_2026-2_SO4.xlsx                 |
      | está aprobado        | &so=5    | R018_999001_2026-2_SO5.xlsx                 |
      | está aprobado        |          | R018_999001_2026-2.xlsx                     |
      | está en BORRADOR     | &so=4    | R018_999001_2026-2_SO4_PROVISIONAL.xlsx     |
      | está en BORRADOR     | &so=5    | R018_999001_2026-2_SO5_PROVISIONAL.xlsx     |
      | está en BORRADOR     |          | R018_999001_2026-2_PROVISIONAL.xlsx         |
    # verificar: el sufijo _PROVISIONAL del R-18 sale de r18.nombre_del_archivo() (abet_carga/r18.py:164-166) y el escenario lo
    # copia de una corrida con el conjunto R-PRUEBA-022 pasado a BORRADOR. Con el conjunto aprobado de mundo_022() el nombre
    # no lleva sufijo, como los escenarios vigentes de la 022.

  @spec024 @corte1 @US-314
  Escenario: La Constancia del R-18 dice el SO y lista los niveles esperados solo de sus PI
    # (paso nuevo)
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2", asignatura "999001" y so "4"
    # (paso nuevo)
    Entonces la hoja «Constancia» trae la fila «Student Outcome (SO)» con el valor 4
    # (paso nuevo)
    # Corregido el 2026-12-15 en la implementación: la Constancia lista «Nivel esperado del PI x» solo cuando el nivel es distinto de 3
    # (abet_carga/r18.py, _hoja_constancia), y en 999001 todos los PI tienen nivel esperado 3, así que no trae ninguna de esas filas.
    Y la hoja «Constancia» lista las secciones 901, 902 y 903 y ningún «Nivel esperado del PI», porque el nivel esperado de los PI 4.1 y 4.2 es 3, y no nombra los PI 5.1 ni 5.2
    # (paso nuevo)
    Y la hoja «Constancia» del R-18 sin so no trae la fila «Student Outcome (SO)»

  # ---------------------------------------------------------------------------------------------------------------
  # Registro (FR-251, AD-404)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-314
  Escenario: La descarga con so deja una línea de registro con el SO y sin textos ni personas
    # (paso nuevo)
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2", asignatura "999001" y so "4"
    # (paso ampliado) el paso de la 022 admite so=N
    Entonces el registro de abet.api trae una línea WARNING con evento=descarga_r18, el usuario_id de la cuenta, periodo=2026-2, asignatura=999001, so=4, incluidas=901,902,903, omitidas=- y analisis=curso
    Y la línea no trae correos, nombres ni el texto de ninguna causa o acción

  @spec024 @corte1 @US-314
  Escenario: La descarga sin so deja la línea de registro de hoy, sin la clave so
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2" y asignatura "999001"
    Entonces el registro de abet.api trae una línea WARNING con evento=descarga_r18, el usuario_id de la cuenta, periodo=2026-2, asignatura=999001, incluidas=901,902,903, omitidas=- y analisis=curso
    # (paso nuevo)
    Y la línea no trae la clave so

  # Cambio del 2026-12-19 (spec 025, AD-483). La descarga anota su fila en abet.descarga dentro de la misma transacción, que deja de
  # ser READ ONLY. Título enmendado; el anterior decía «La ruta 22 con so es de solo lectura».
  @spec024 @corte1 @US-314
  Escenario: La ruta 22 con so no cambia el análisis del curso
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2", asignatura "999001" y so "4"
    Entonces la ruta lee el estado del curso, la vigencia del análisis y el libro en una sola transacción REPEATABLE READ de lectura y escritura
    Y las cinco tablas de V1_19 y abet.mejora_declaracion conservan las mismas filas con el mismo contenido
