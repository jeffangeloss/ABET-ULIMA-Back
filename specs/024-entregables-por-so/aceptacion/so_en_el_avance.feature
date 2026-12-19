# language: es
#
# Escenarios de aceptación de US-317 de la spec 024-entregables-por-so (épica EP-24, propuesta). La ruta 17 (GET /api/avance) suma a
# cada sección el campo aditivo `so`, la lista ascendente de los SO del plan de su asignatura en el periodo, unidos entre carreras y
# calculada por la misma función que valida el 422 de las rutas 19 y 22 (abet_carga/avance.py, sos_del_curso(), FR-227 y FR-252,
# AD-400), como campo aditivo de BR-AVANCE-04. P7 lo lee para ofrecer un botón por SO sin pedir otra ruta por curso.
# Spec: specs/024-entregables-por-so/spec.md, FR-227 y FR-252.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a 99999999.
# - 450010 «Gestión Sostenible de Residuos» (db/datos/varias_secciones_2026_2_inventado.sql), periodo 2026-2, secciones 410 y 412,
#   PI 2.1, 2.2 y 5.1. Mide los SO 2 y 5.
# - 450002 «Principios de Ingeniería Sostenible» (db/datos/periodo_2026_2_inventado.sql:43), secciones 410, 411 y 412, PI 5.1, 5.2 y
#   5.3. Mide solo el SO 5. Ningún escenario lo usa con dos SO.
# - 450020, sin plan de medición en 2026-2 (tests/cargas_de_prueba.py:649).
# - 999001 «Curso de prueba R-18» de mundo_022(conexion, pis=("4.1", "4.2", "5.1", "5.2")), secciones 901, 902 y 903. Mide los SO 4 y 5.
# - Cuentas: coordinacion@example.invalid (COORDINADOR con fila de carrera AMB) para los cursos del periodo inventado y
#   coordinacion.curso@example.invalid (fila de asignatura 999001) para 999001.
#
# Vocabulario de los pasos.
# - Los pasos sin marca existen en tests/aceptacion/pasos/ (test_r17_listo_en_el_avance_feature.py y test_descarga_del_zip_feature.py)
#   y se reutilizan con el mismo texto. «(paso nuevo)» marca el que no existe en develop y «(paso ampliado)» el que existe y admite
#   ahora so o los datos nuevos.
# - Cada sección de la respuesta trae seccion_id, asignatura (codigo y nombre), numero, etapa, carga_id, r17 y, desde esta spec, so
#   (abet_carga/avance.py y app/rutas/avance.py:62-80). El campo conteo es de la respuesta y no de la sección.
# - verificar: los PI 5.1 y 5.2 en 999001 necesitan que mundo_022() acepte pis con SO 5 (tests/cargas_de_prueba.py:784-788).

Característica: La ruta 17 dice qué SO mide cada sección
  Como pantalla P7, quiero saber qué SO mide cada curso, para ofrecer un botón por SO sin pedir otra ruta por curso.

  @spec024 @corte1 @US-317
  Esquema del escenario: Cada sección trae los SO del plan de su asignatura en orden ascendente
    # (paso nuevo)
    Dado el plan de 2026-2 de 450002, 450010 y 450020 con las secciones del periodo inventado
    Cuando coordinacion@example.invalid pide GET /api/avance?periodo=2026-2
    # (paso nuevo)
    Entonces la sección <seccion> de <asignatura> trae so <so>

    Ejemplos:
      | asignatura | seccion | so     |
      | 450010     | 410     | [2, 5] |
      | 450010     | 412     | [2, 5] |
      | 450002     | 410     | [5]    |
      | 450002     | 411     | [5]    |
      | 450002     | 412     | [5]    |

  # La lista es del plan de la asignatura, no de las cargas, así que una sección sin carga también la trae.
  @spec024 @corte1 @US-317
  Escenario: Una sección sin carga trae los SO de su asignatura
    # (paso nuevo)
    Dado el plan de 2026-2 de 450002, 450010 y 450020 con las secciones del periodo inventado
    Y la 412 de 450010 sin carga
    Cuando coordinacion@example.invalid pide GET /api/avance?periodo=2026-2
    Entonces la sección 412 de 450010 trae etapa SIN_CARGA y so [2, 5]
    # verificar: el nombre de la etapa de una sección sin carga sale de abet_carga/avance.py y el escenario lo copia de una corrida.

  @spec024 @corte1 @US-317
  Escenario: Una asignatura sin plan trae una lista vacía
    # (paso nuevo)
    Dado el plan de 2026-2 de 450002, 450010 y 450020 con las secciones del periodo inventado
    Y una sección de 450020 en 2026-2
    Cuando coordinacion@example.invalid pide GET /api/avance?periodo=2026-2
    # (paso nuevo)
    Entonces la sección de 450020 trae so []
    # verificar: tests/cargas_de_prueba.py:649 deja 450020 sin plan, pero la siembra no le crea sección. El paso agrega una sección
    # inventada a 450020 en 2026-2.

  # El plan se inserta en desorden y la lista sale ascendente.
  @spec024 @corte1 @US-317
  Escenario: La lista sale en orden ascendente aunque el plan se haya cargado en desorden
    Dado que 999001 mide los PI 5.2, 4.1, 5.1 y 4.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Cuando coordinacion.curso@example.invalid pide GET /api/avance?periodo=2026-2
    # (paso nuevo)
    Entonces las secciones 901, 902 y 903 de 999001 traen so [4, 5]

  # La unión es entre carreras, como SIN_PLAN (abet_carga/avance.py:54-55): con el plan de IND de 999001 suma los SO 1 y 2.
  @spec024 @corte1 @US-317
  Escenario: La lista une los SO de todas las carreras del plan
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que el plan de 999001 en 2026-2 trae además los PI 1.1 y 2.1 de la carrera IND, sin cargas de esa carrera
    Cuando coordinacion.curso@example.invalid pide GET /api/avance?periodo=2026-2
    # (paso nuevo)
    Entonces las secciones 901, 902 y 903 de 999001 traen so [1, 2, 4, 5]

  # Un botón nunca debe pedir un SO que la ruta rechaza (AD-400): los SO de la lista son los que las rutas 19 y 22 aceptan.
  @spec024 @corte1 @US-317
  Esquema del escenario: La lista coincide con los SO que las rutas 19 y 22 aceptan
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Y que "coordinacion.curso@example.invalid" declaró el análisis del curso y no cambió nada después
    Cuando coordinacion.curso@example.invalid pide el avance de 2026-2 y GET /api/resumen-curso/<ruta>?periodo=2026-2&asignatura=999001&so=<so>
    # (paso nuevo)
    Entonces <resultado>

    Ejemplos:
      | ruta     | so | resultado                                                                                       |
      | r17.zip  | 4  | la lista so de la 901 incluye 4 y la respuesta es 200                                           |
      | r17.zip  | 5  | la lista so de la 901 incluye 5 y la respuesta es 200                                           |
      | r17.zip  | 6  | la lista so de la 901 no incluye 6 y la respuesta es 422 con «El curso no mide el SO 6 en el periodo.» |
      | r18.xlsx | 4  | la lista so de la 901 incluye 4 y la respuesta es 200                                           |
      | r18.xlsx | 5  | la lista so de la 901 incluye 5 y la respuesta es 200                                           |
      | r18.xlsx | 1  | la lista so de la 901 no incluye 1 y la respuesta es 422 con «El curso no mide el SO 1 en el periodo.» |

  # BR-AVANCE-04 con la clave nueva. La prueba de claves cerradas suma `so` (FR-252).
  @spec024 @corte1 @US-317
  Escenario: Las claves de cada sección son las de hoy más so
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Cuando coordinacion.curso@example.invalid pide el avance de 2026-2
    # (paso ampliado) el paso de la 012 comprueba las claves de BR-AVANCE-04, r17 y ahora so
    # Cambio del 2026-12-19 (spec 025, FR-304 y FR-351). r17 suma declarada y descargado al final. El paso decía «y r17 trae solo listo, motivo y provisional».
    Entonces cada sección trae solo las claves seccion_id, asignatura, numero, etapa, carga_id, r17 y so, y r17 trae solo listo, motivo, provisional, declarada y descargado
    # (paso nuevo)
    Y so es una lista de números enteros y no de textos
    Y la respuesta no trae porcentajes, niveles, correos, nombres de personas ni números de ocho cifras
    # verificar: la lista de claves sale de app/rutas/avance.py:62-80 y de BR-AVANCE-04; una corrida del paso de la 012 la confirma.

  @spec024 @corte1 @US-317
  Escenario: La ruta 17 sigue sin armar libros ni escribir archivos
    Dado que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2
    Y que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2
    Cuando coordinacion.curso@example.invalid pide el avance de 2026-2
    Entonces la ruta no carga la plantilla del R-17 ni escribe ningún archivo
