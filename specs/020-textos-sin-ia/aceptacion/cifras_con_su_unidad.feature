# language: es
#
# Escenarios de aceptación de US-223 de la spec 020-textos-sin-ia (épica EP-20, propuesta). Los encabezados y las
# cifras de P4, P6 y la tabla ampliada del R-17 dicen de qué alumnos hablan, y cada conteo lleva su unidad.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas 12 y 13,
#   y los que no llevan esa etiqueta los prueba pytest-bdd en el Back con la base de pruebas.
# - «Calificados» son los alumnos con un nivel de 1 a 4 en el PI, y «el total de alumnos» suma a los calificados y a los
#   que no tienen evidencia de la carga aceptada (n_total de abet.v_r17_por_pi).
# - Antes del cambio, las columnas M a O de la tabla ampliada del R-17 miden 10 caracteres, P mide 23 y Q mide 19.

Característica: Las cifras dicen de qué alumnos hablan
  Como profesor que lee la tabla de niveles de P4, P6 o el R-17, quiero que cada encabezado y cada cifra digan qué
  alumnos cuentan, para no confundir el porcentaje sobre los calificados con el porcentaje sobre el total.

  @spec020 @corte1 @US-223 @delegado_a_vitest
  Escenario: La tabla de niveles de P4 dice de qué alumnos habla cada columna
    Dado el docente.varias@example.invalid con la 412 de 450002 publicada desde "sintetico_20262_450002_412.xlsx"
    Cuando abre «Resultado de la carga» de esa carga
    Entonces la tabla de niveles tiene los encabezados «Indicador de Desempeño (PI)», «Nivel 1», «Nivel 2», «Nivel 3», «Nivel 4», «Alumnos que obtuvieron el nivel esperado o más, de los calificados», «% sobre el total de alumnos», «Logro», «Meta» y «Estado», en ese orden

  @spec020 @corte1 @US-223
  Escenario: La tabla ampliada del R-17 lleva los encabezados nuevos sin ensanchar sus columnas
    Dado la 410 de 450002 publicada desde "sintetico_20262_450002_410.xlsx" con su declaración completa
    Cuando se genera su R-17
    Entonces la tabla ampliada lleva en P el encabezado «Alumnos que obtuvieron el nivel esperado o más, de los calificados» y en Q «% sobre el total de alumnos»
    Y las columnas M a O miden 10 caracteres de ancho, P mide 23 y Q mide 19
    Y los encabezados de M a Q se ajustan en varias líneas y su fila tiene el alto para mostrarlos enteros
    Y las cifras de la tabla son las mismas que antes del cambio, celda por celda

  @spec020 @corte1 @US-223 @delegado_a_vitest
  Esquema del escenario: Los dos porcentajes de P6 dicen cuántos alumnos quedaron sin evidencia
    Dado la respuesta simulada de la ruta 12 con un PI de 11 alumnos, <calificados> calificados, 6 logrados y <sin> sin evidencia
    Cuando el profesor abre «Mis logros por Student Outcome (SO)»
    Entonces la fila de ese PI dice «<cifra>»

    Ejemplos:
      | calificados | sin | cifra                                                                                                   |
      | 10          | 1   | 60,0 % de los calificados (6 de 10) y 54,5 % del total (6 de 11), con 1 alumno sin evidencia           |
      | 8           | 3   | 75,0 % de los calificados (6 de 8) y 54,5 % del total (6 de 11), con 3 alumnos sin evidencia           |

  @spec020 @corte1 @US-223 @delegado_a_vitest
  Escenario: El reparto por nivel de P6 dice la unidad de cada conteo
    Dado la respuesta simulada de la ruta 12 con un PI que tiene 1 alumno en nivel 1, 3 en nivel 2, 5 en nivel 3 y 2 en nivel 4
    Cuando el profesor abre «Mis logros por Student Outcome (SO)»
    Entonces el reparto de ese PI dice «1 alumno en nivel 1, 3 alumnos en nivel 2, 5 alumnos en nivel 3, 2 alumnos en nivel 4»

  @spec020 @corte1 @US-223 @delegado_a_vitest
  Esquema del escenario: Un PI sin calificaciones dice cuántos alumnos quedaron sin evidencia
    Dado la respuesta simulada de <ruta> con un PI sin calificaciones y <sin> sin evidencia
    Cuando el profesor abre <pantalla>
    Entonces ese PI dice «<texto>»

    Ejemplos:
      | ruta       | sin | pantalla                               | texto                                          |
      | la ruta 13 | 11  | «Resultado de la carga» de esa carga   | Sin calificaciones (11 alumnos sin evidencia)  |
      | la ruta 12 | 11  | «Mis logros por Student Outcome (SO)»  | Sin calificaciones (11 alumnos sin evidencia)  |
      | la ruta 13 | 1   | «Resultado de la carga» de esa carga   | Sin calificaciones (1 alumno sin evidencia)    |
