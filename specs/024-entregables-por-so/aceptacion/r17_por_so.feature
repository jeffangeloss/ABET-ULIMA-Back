# language: es
#
# Escenarios de aceptación de US-312 de la spec 024-entregables-por-so (épica EP-24, propuesta). La ruta 7 con `so` entrega el
# R-17 de una sección con solo los PI de ese SO y con el SO en el nombre del archivo. r17.generar(…, so=…) pasa `so` a
# _generar() y suma AND so = %s a _VISTA y _MEDICIONES y AND p.so_numero = %s a _ANALISIS (FR-231). _PLAN se lee por código y no
# cambia. La disponibilidad, TOPE_DE_PI y la exigencia de la declaración siguen por carga (FR-232).
# Spec: specs/024-entregables-por-so/spec.md, FR-231 a FR-235 y FR-232.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes de 99000001 a 99000010.
# - 450010 «Gestión Sostenible de Residuos» (db/datos/varias_secciones_2026_2_inventado.sql), periodo 2026-2, carrera AMB.
#   Plan: PI 2.1 y 2.2 del SO 2 y PI 5.1 del SO 5. Secciones 410 y 412 de docente.varias@example.invalid.
# - Cifras de la 410, con 10 estudiantes calificados en cada PI: 2.1 logra 8 de 10 (80,0 %), 2.2 logra 6 de 10 (60,0 %) y 5.1
#   logra 7 de 10 (70,0 %). Declaración vigente de la 410, causa y acción por PI:
#     2.1 · «Las prácticas se concentraron al final del ciclo.» · «Distribuir las prácticas desde la semana 3.»
#     2.2 · «El informe no tenía una rúbrica previa.» · «Entregar la rúbrica en la primera semana.»
#     5.1 · «El muestreo se explicó una sola vez.» · «Repetir el muestreo en el laboratorio.»
#   Las cifras de la 412 son 2.1 de 4 de 8 (50,0 %), 2.2 de 6 de 8 (75,0 %) y 5.1 de 6 de 8 (75,0 %).
# - 999001 «Curso de prueba R-18» de mundo_022() con los PI 4.1, 4.2, 5.1 y 5.2 y las secciones 901, 902 y 903, solo para el
#   nombre del R-17 definitivo.
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ y se reutilizan con el mismo texto. «(paso nuevo)» marca el que no
#   existe en develop y «(paso ampliado)» el que existe y admite ahora so o los datos nuevos.
# - «Con su R-17 listo» es una carga PUBLICADA del arnés con su declaración vigente completa, en 450010 con los datos de este
#   archivo. El conjunto de reglas del arnés está en BORRADOR, así que sus R-17 son provisionales (como las cargas de las
#   specs 008 y 012 con R-2026-BORRADOR) y el nombre lleva _PROVISIONAL. 999001 usa R-PRUEBA-022, aprobado y completo, así que
#   sus R-17 son definitivos.
# - «El R-17 sin so» es el que entrega la ruta 7 de la misma carga sin el parámetro. Los escenarios que comparan celdas abren los
#   dos libros con openpyxl. La hoja del R-17 es «Cursos de Carrera». Los bloques I y II usan las filas 17 a 19 y 24 a 26
#   (abet_carga/r17.py:124-125), las frecuencias las filas 29 a 31 con las columnas K a Q y los recuadros A y B las celdas B29:I31
#   y B34:I36.
# - Con menos de tres PI las filas de PI sin uso del bloque I quedan ocultas (BR-R17-02) y las del bloque II se ven vacías
#   (abet_carga/r17.py:716-719).
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: El R-17 de un SO trae solo sus PI
  Como profesor o coordinación, quiero el R-17 de una sección con solo los PI de un SO y el SO en su nombre, para subirlo a la
  carpeta de ese SO sin PI de otro.

  # ---------------------------------------------------------------------------------------------------------------
  # El contenido del libro (FR-233)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-312
  Escenario: El R-17 del SO 2 trae solo 2.1 y 2.2 con las cifras del R-17 completo
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    Cuando docente.varias@example.invalid pide GET /api/cargas/{carga de la 410}/r17.xlsx?so=2
    # (paso nuevo)
    Entonces la respuesta es 200 y su nombre es «R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx»
    # (paso nuevo)
    Y B15 de «Cursos de Carrera» dice «Student Outcome (SO) 2»
    # (paso nuevo)
    Y las celdas B17 y B18 de «Cursos de Carrera» dicen 2.1 y 2.2, y las celdas B24 y B25 dicen 2.1 y 2.2
    # (paso nuevo)
    Y la fila 19 de «Cursos de Carrera» queda oculta y las filas 17 y 18 se ven
    # (paso nuevo)
    Y E24 y E25 de «Cursos de Carrera» guardan 0.8 y 0.6 con formato «0.0%»
    # (paso nuevo)
    Y la matriz de estudiantes trae las columnas «PI 2.1» y «PI 2.2», y no trae la columna «PI 5.1»
    # Corregido el 2026-12-15 en la implementación: M24:M26 es un agregado de todos los PI del libro y se recalcula (con so=2 da 6, 14 y 0,7 y sin so
    # da 9, 21 y 0,7), así que se compara con su valor aparte y las demás celdas de los bloques I y II y las frecuencias van iguales celda por celda.
    # (paso nuevo)
    Y los bloques I y II y las frecuencias de los PI 2.1 y 2.2 son iguales celda por celda a los del R-17 sin so de la misma carga
    # verificar: el rótulo exacto de las columnas de la matriz sale de _matriz() (abet_carga/r17.py:515) y el escenario lo copia
    # de una corrida, no de memoria.

  @spec024 @corte1 @US-312
  Escenario: El R-17 del SO 5 trae solo 5.1 y oculta las filas sobrantes del bloque I
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    Cuando docente.varias@example.invalid pide GET /api/cargas/{carga de la 410}/r17.xlsx?so=5
    # (paso nuevo)
    Entonces la respuesta es 200 y su nombre es «R017_450010_410_2026-2_SO5_PROVISIONAL.xlsx»
    # (paso nuevo)
    Y B15 de «Cursos de Carrera» dice «Student Outcome (SO) 5»
    # (paso nuevo)
    Y B17 y B24 de «Cursos de Carrera» dicen 5.1, y las filas 18 y 19 quedan ocultas
    # (paso nuevo)
    Y E24 de «Cursos de Carrera» guarda 0.7 con formato «0.0%»
    # (paso nuevo)
    Y B25 y B26 de «Cursos de Carrera» están vacías y las filas 25 y 26 se ven, porque las del bloque II no se ocultan
    # (paso nuevo)
    Y K29 a Q29 de las frecuencias son iguales a K31 a Q31 del R-17 sin so, que son las de 5.1
    # (paso nuevo)
    Y la matriz de estudiantes trae la columna «PI 5.1» y no trae «PI 2.1» ni «PI 2.2»

  # Cada recuadro del R-17 arma un bloque por PI («PI 2.1 · …», abet_carga/r17.py:628-650).
  @spec024 @corte1 @US-312
  Esquema del escenario: Los recuadros A y B nombran solo los PI del SO
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    # (paso nuevo)
    Y la 410 declara en su R-17 para el PI 2.1 la causa "Las prácticas se concentraron al final del ciclo." y la acción "Distribuir las prácticas desde la semana 3."
    # (paso nuevo)
    Y la 410 declara en su R-17 para el PI 2.2 la causa "El informe no tenía una rúbrica previa." y la acción "Entregar la rúbrica en la primera semana."
    # (paso nuevo)
    Y la 410 declara en su R-17 para el PI 5.1 la causa "El muestreo se explicó una sola vez." y la acción "Repetir el muestreo en el laboratorio."
    Cuando docente.varias@example.invalid pide GET /api/cargas/{carga de la 410}/r17.xlsx?so=<so>
    # (paso nuevo)
    Entonces el recuadro A de «Cursos de Carrera» trae los bloques de los PI <presentes> con su causa
    # (paso nuevo)
    Y el recuadro B de «Cursos de Carrera» trae los bloques de los PI <presentes> con su acción
    # (paso nuevo)
    Y ningún recuadro trae el texto «PI <ausente>» ni la causa o la acción de ese PI

    Ejemplos:
      | so | presentes | ausente |
      | 2  | 2.1 y 2.2 | 5.1     |
      | 5  | 5.1       | 2.1     |
      | 5  | 5.1       | 2.2     |

  # La 410 tiene 10 estudiantes. El 99000010 solo tiene mediciones del PI 5.1, y los otros nueve tienen las de 2.1, 2.2 y 5.1.
  @spec024 @corte1 @US-312
  Escenario: Un estudiante sin mediciones del SO no suma una fila vacía a la matriz
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo y el estudiante 99000010 con mediciones solo del PI 5.1
    Cuando docente.varias@example.invalid pide el R-17 de la carga de la 410 con so=2, con so=5 y sin so
    # (paso nuevo)
    Entonces la matriz del R-17 con so=2 trae 9 filas de estudiante, de 99000001 a 99000009, y ninguna con 99000010
    # (paso nuevo)
    Y la matriz del R-17 con so=5 trae 10 filas de estudiante, de 99000001 a 99000010
    # (paso nuevo)
    Y la matriz del R-17 sin so trae 10 filas de estudiante
    # verificar: el arnés debe publicar la 410 con las mediciones del 99000010 solo en el PI 5.1. Hoy la carga PUBLICADA del
    # arnés trae a todos los estudiantes en todos los PI de la carga (tests/cargas_de_prueba.py, publicar_seccion_022).

  # ---------------------------------------------------------------------------------------------------------------
  # La hoja «Constancia» describe la carga entera (FR-234, J-195)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-312
  Escenario: La Constancia del R-17 de un SO describe la carga completa y lo dice en su primera línea
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con su R-17 listo
    Cuando docente.varias@example.invalid pide el R-17 de la carga de la 410 con so=2 y sin so
    # (paso nuevo)
    Entonces la hoja «Constancia» del R-17 con so=2 empieza con «Este R-17 muestra solo los PI del SO 2. La constancia describe la carga completa.»
    # (paso nuevo)
    Y las demás filas de la hoja «Constancia» del R-17 con so=2 son las mismas filas de la del R-17 sin so, con la misma huella SHA-256 y la misma cantidad de filas y de columnas del archivo subido
    # (paso nuevo)
    Y la hoja «Constancia» del R-17 sin so no trae la línea «Este R-17 muestra solo los PI del SO»

  # ---------------------------------------------------------------------------------------------------------------
  # El nombre (FR-235, J-194)
  # ---------------------------------------------------------------------------------------------------------------

  @spec024 @corte1 @US-312
  Esquema del escenario: El nombre del R-17 provisional lleva _SO{n} antes de _PROVISIONAL
    # (paso nuevo)
    Dado la 410 y la 412 de 450010 en 2026-2 con su R-17 listo
    Cuando docente.varias@example.invalid pide GET /api/cargas/{carga de la <seccion>}/r17.xlsx?so=<so>
    # (paso nuevo)
    Entonces la respuesta es 200 y su nombre es «<nombre>»
    Y la cabecera Content-Disposition trae attachment y el nombre <nombre>

    Ejemplos:
      | seccion | so | nombre                                       |
      | 410     | 2  | R017_450010_410_2026-2_SO2_PROVISIONAL.xlsx  |
      | 410     | 5  | R017_450010_410_2026-2_SO5_PROVISIONAL.xlsx  |
      | 412     | 2  | R017_450010_412_2026-2_SO2_PROVISIONAL.xlsx  |
      | 412     | 5  | R017_450010_412_2026-2_SO5_PROVISIONAL.xlsx  |

  @spec024 @corte1 @US-312
  Esquema del escenario: El nombre del R-17 definitivo lleva _SO{n} y no lleva _PROVISIONAL
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Cuando profesor.901@example.invalid pide GET /api/cargas/{carga de la 901}/r17.xlsx?so=<so>
    # (paso nuevo)
    Entonces la respuesta es 200 y su nombre es «<nombre>»
    Y la hoja «Constancia» dice «OFICIAL» en el carácter del R-17

    Ejemplos:
      | so | nombre                          |
      | 4  | R017_999001_901_2026-2_SO4.xlsx |
      | 5  | R017_999001_901_2026-2_SO5.xlsx |
    # verificar: R-PRUEBA-022 de mundo_022() es APROBADO y completo (tests/cargas_de_prueba.py:790), así que el R-17 de 999001 es
    # definitivo. Si el arnés de la 024 usa otro conjunto, el nombre vuelve a llevar _PROVISIONAL y estos nombres cambian a
    # R017_999001_901_2026-2_SO4_PROVISIONAL.xlsx y R017_999001_901_2026-2_SO5_PROVISIONAL.xlsx.

  # ---------------------------------------------------------------------------------------------------------------
  # La disponibilidad sigue siendo de la carga (FR-232, AD-396)
  # ---------------------------------------------------------------------------------------------------------------

  # Con el tope de PI bajado a 2, la carga de 3 PI supera la plantilla aunque el SO 2 tenga solo 2 PI. Con so la respuesta es la misma
  # que sin so, y la ruta 17 dice el mismo motivo, para que P7, la ruta 7 y la ruta 19 coincidan.
  @spec024 @corte1 @US-312
  Esquema del escenario: La disponibilidad del R-17 no cambia con so
    # (paso nuevo)
    Dado la 410 de 450010 en 2026-2 con <situacion>
    Cuando docente.varias@example.invalid pide la ruta 7 de la carga de la 410 sin so y con so=2
    # (paso nuevo)
    Entonces la respuesta con so=2 tiene el mismo código y el mismo detail que la respuesta sin so
    Y la respuesta con so=2 no trae un libro
    Cuando coord.450010@example.invalid pide GET /api/avance?periodo=2026-2
    # (paso ampliado) el paso de la 012 está escrito para 5643 y 2026-1
    Entonces la 410 de 450010 trae r17 con listo falso y motivo <motivo>

    Ejemplos:
      | situacion                                                             | motivo                  |
      | una carga PUBLICADA y sin declaración vigente                         | DECLARACION_PENDIENTE   |
      | su R-17 listo y el tope de PI bajado a 2 en la prueba                 | SUPERA_PLANTILLA        |
    # verificar: el código y el detail de cada motivo salen de R17NoDisponible (abet_carga/r17.py:239-259) y el paso los compara
    # con la respuesta sin so, sin escribir su texto.
