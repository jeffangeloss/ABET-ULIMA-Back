# language: es
#
# Escenarios de aceptación de US-315 de la spec 024-entregables-por-so (épica EP-24, propuesta). Con `so`, la ruta 19 calcula en la
# misma transacción el estado del curso con todas sus secciones visibles y, si la ruta 22 entregaría el R-18, suma la carpeta
# «Reporte de Nivel de Cumplimiento del SO (R18)» con el libro de la ruta 22 con `so` y responde X-ABET-R18: INCLUIDO (FR-247, AD-399).
# Spec: specs/024-entregables-por-so/spec.md, FR-247, FR-251 y FR-263 a FR-266.
#
# Enmienda del 2026-12-15 (J-196 enmendada por Jefferson, «No, es necesario declarar»). Antes, sin R-18 posible, el .zip salía con los
# R-17, sin la carpeta del R-18 y con el código del rechazo en X-ABET-R18 (FR-248, retirada). Ahora el .zip del SO no sale sin su
# R-18. La respuesta lleva el estado HTTP de la ruta 22 para ese motivo y su texto después de «El .zip del SO {n} necesita el R-18
# del curso. », trae el código en X-ABET-R18 y no deja la línea evento=descarga_r17 (FR-263 y FR-266, AD-407 a AD-410). Los
# escenarios «Sin R-18 posible…», «Una sección omitida por su R-17 pendiente…» y el del registro se enmiendan en sitio, con su título
# nuevo, como la enmienda J-191 del PR #162.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes de 99200000 en adelante.
# - 999001 «Curso de prueba R-18» de mundo_022(conexion, pis=("4.1", "4.2", "5.1", "5.2")), periodo 2026-2, carrera AMB, secciones
#   901, 902 y 903 con su R-17 completo, cuenta coordinacion.curso@example.invalid (fila de asignatura 999001). Mide los SO 4 y 5.
#   Sus R-17 y su R-18 son definitivos (R-PRUEBA-022 es aprobado y completo), así que los nombres no llevan _PROVISIONAL.
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ y se reutilizan con el mismo texto. «(paso nuevo)» marca el que no existe
#   en develop y «(paso ampliado)» el que existe y admite ahora so o los datos nuevos.
# - X-ABET-R18 vale INCLUIDO o uno de los códigos R17_PENDIENTES, SIN_DECLARAR, DESACTUALIZADO, VARIAS_CARRERAS, REGLAS_DISTINTAS,
#   MAS_DE_44 o MAS_DE_SEIS_PI. Desde la enmienda, solo un .zip entregado trae INCLUIDO, y los siete códigos van en la respuesta del
#   rechazo (FR-263). Este archivo cubre R17_PENDIENTES, SIN_DECLARAR, DESACTUALIZADO y REGLAS_DISTINTAS con la base.
#   VARIAS_CARRERAS sale con la base en zip_por_so.feature, y MAS_DE_44 y MAS_DE_SEIS_PI piden una base que la prueba no arma, así
#   que tests/test_api_so_024.py simula el rechazo de _codigo_de_rechazo() y prueba lo que la ruta 19 hace con él.
# - verificar: los PI 5.1 y 5.2 en 999001 necesitan que mundo_022() acepte pis con SO 5 (tests/cargas_de_prueba.py:784-788).

Característica: El .zip por SO incluye su R-18 vigente, o la respuesta dice por qué no sale
  Como coordinación, quiero que el .zip del SO salga solo con su R-18 y, si el R-18 no se puede armar, que la descarga se detenga y
  me diga el motivo, para no subir al Portafolio un .zip incompleto.

  @spec024 @corte1 @US-315
  Esquema del escenario: Con el análisis vigente el .zip del SO trae el R-18 del SO
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=<so>
    Entonces la respuesta es 200 con el tipo application/zip
    # (paso nuevo)
    Y la cabecera X-ABET-R18 es INCLUIDO
    # (paso nuevo)
    Y las entradas del .zip son, en este orden, «901/R017_999001_901_2026-2_SO<so>.xlsx», «902/R017_999001_902_2026-2_SO<so>.xlsx», «903/R017_999001_903_2026-2_SO<so>.xlsx», «Reporte de Nivel de Cumplimiento del SO (R18)/R018_999001_2026-2_SO<so>.xlsx», «Rúbricas/RUBRICA_999001_2026-2_SO<so>.xlsx», «Encuesta de Percepción del SO de la Asignatura/LEAME.txt» y «Plan de Mejora (si se requiere)/LEAME.txt»
    # (paso nuevo)
    Y la entrada del R-18 abre con openpyxl y trae en sus celdas los mismos valores que el R-18 de la ruta 22 con so=<so> del mismo curso
    # (paso nuevo)
    Y la hoja «I_y_II» de esa entrada trae solo los bloques de los PI <pis>

    Ejemplos:
      | so | pis       |
      | 4  | 4.1 y 4.2 |
      | 5  | 5.1 y 5.2 |

  # Enmienda del 2026-12-15 (FR-263, FR-266). Antes «Sin R-18 posible el .zip sale con los R-17 y la cabecera dice el motivo». Cada
  # motivo de la ruta 22 sale en el detail después del prefijo del .zip, con el código en la cabecera, y la respuesta no trae ningún
  # .zip. En las cuatro filas al menos un R-17 entra al .zip, así que el 409 de ninguna sección lista no aplica (FR-264).
  @spec024 @corte1 @US-315
  Esquema del escenario: Sin R-18 posible el .zip del SO no sale y la respuesta dice el motivo y el código
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que <situacion>
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    # (paso ampliado) el paso admite el prefijo del .zip
    Entonces la respuesta es 409 con el detail «El .zip del SO 4 necesita el R-18 del curso. <motivo>»
    # (paso ampliado) el paso ya no exige un 200
    Y la cabecera X-ABET-R18 es <codigo>
    Y la respuesta no trae Content-Disposition
    # (paso nuevo)
    Y el registro abet.api no trae ninguna línea con evento=descarga_r17

    Ejemplos:
      | situacion                                                                                                  | codigo           | motivo                                                                                                                 |
      | la 901 y la 902 tienen el R-17 completo y la 903 tiene su carga 503 sin declaración vigente del R-17      | R17_PENDIENTES   | Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.                  |
      | las tres tienen R-17 completo y no hay ni borrador ni declaración del análisis                             | SIN_DECLARAR     | Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar.                              |
      | las tres tienen R-17 completo y el análisis está declarado y la meta del curso cambió de 70,0 % a 45,0 %   | DESACTUALIZADO   | El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.                             |
      | las tres tienen R-17 completo y la carga 502 usa una meta de 75,0 %                                        | REGLAS_DISTINTAS | Las secciones del curso usan reglas distintas de meta o de nivel esperado. El R-18 espera a que todas usen las mismas. |

  # El R-18 se arma con todas las secciones visibles del curso, no solo con las que entran al .zip (FR-247). La 903 sube un export con
  # solo los PI 5.1 y 5.2: su R-17 está listo y no tiene ningún PI del SO 4, así que queda fuera del .zip del SO 4 y el curso sigue
  # completo, con el análisis vigente.
  @spec024 @corte1 @US-315
  Escenario: El R-18 se arma con todas las secciones del curso aunque una quede omitida del .zip
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    # (paso nuevo)
    Y que la carga de la 903 mide solo los PI 5.1 y 5.2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    Entonces la respuesta es 200 con el tipo application/zip
    # (paso nuevo)
    Y las entradas de R-17 del .zip son «901/R017_999001_901_2026-2_SO4.xlsx» y «902/R017_999001_902_2026-2_SO4.xlsx», en ese orden
    # (paso nuevo)
    Y la cabecera X-ABET-R18 es INCLUIDO
    # (paso nuevo)
    Y la hoja «Constancia» de la entrada del R-18 lista las secciones 901, 902 y 903
    # verificar: las cifras de la 903 en los PI 4.x dependen de que mundo_022() permita una carga sin PI del SO 4. Con otra
    # siembra, el escenario conserva la omisión y cambia solo las cifras de la Constancia.

  # La sección 903 sin declaración vigente deja el curso incompleto, y el R-18 se calcularía mal si el estado se leyera solo con las
  # secciones que entran al .zip, que son la 901 y la 902. Enmienda del 2026-12-15 (FR-263). Antes «Una sección omitida por su R-17
  # pendiente impide el R-18 aunque las incluidas estén completas», con un 200 sin la carpeta del R-18.
  @spec024 @corte1 @US-315
  Escenario: Una sección omitida por su R-17 pendiente detiene el .zip aunque las incluidas estén completas
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que la 903 tiene su carga 503 sin declaración vigente del R-17, y la 901 y la 902 tienen R-17 completo
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    Entonces la respuesta es 409 con el detail «El .zip del SO 4 necesita el R-18 del curso. Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.»
    Y la cabecera X-ABET-R18 es R17_PENDIENTES
    Cuando "coordinacion.curso@example.invalid" pide la ruta 22 con periodo "2026-2", asignatura "999001" y so "4"
    Entonces la respuesta es 409 con el detail «Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos.»

  # ---------------------------------------------------------------------------------------------------------------
  # Registro y lectura (FR-247, FR-251)
  # ---------------------------------------------------------------------------------------------------------------

  # Enmienda del 2026-12-15 (FR-266). Antes «El registro del .zip dice r18= con INCLUIDO o con el código», con una fila SIN_DECLARAR
  # que ya no deja línea, porque un rechazo no es una descarga (el escenario «Sin R-18 posible…» lo comprueba en cada código).
  @spec024 @corte1 @US-315
  Escenario: El registro de un .zip entregado dice r18=INCLUIDO
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las tres tienen R-17 completo y "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    Entonces el registro abet.api trae una línea con evento=descarga_r17, periodo 2026-2, asignatura 999001, so 4 y r18=INCLUIDO
    Y esa línea no trae correos, nombres de personas ni números de ocho cifras

  @spec024 @corte1 @US-315
  Escenario: El .zip con R-18 se arma en una sola transacción de solo lectura
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando coordinacion.curso@example.invalid pide GET /api/resumen-curso/r17.zip?periodo=2026-2&asignatura=999001&so=4
    Entonces la transacción de la ruta es READ ONLY con REPEATABLE READ y la base no gana ninguna fila
    Y las cinco tablas de V1_19 y abet.mejora_declaracion conservan las mismas filas con el mismo contenido
