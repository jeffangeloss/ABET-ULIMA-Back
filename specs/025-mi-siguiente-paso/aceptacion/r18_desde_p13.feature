# language: es
#
# Escenarios de aceptación de US-381 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta), enmienda del 2026-12-18. P13 suma, debajo
# del estado y encima de «Ver todas mis secciones», un botón al R-18 de cada curso que la cuenta coordina en el periodo vigente y que no
# tiene control en pantalla, sin marca «Ahora», sin Primary button y sin sumar al conteo del menú (AD-475).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-346 y la línea fechada de FR-284.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.
#
# Además de la convención de spec.md, cuando un escenario dice que coordinacion.curso dicta la 999002/901, esa sección tiene su fila en
# acceso.docente_seccion en lugar de la de profesor.999002. Cuando dice que coordina uno o dos cursos, la cuenta tiene en 2026-2 una fila
# de asignatura por cada curso nombrado y ninguna otra, así que «coordina 999002» reemplaza la fila de 999001 de spec.md y «coordina
# 999001 y 999002» suma la de 999002. La siembra de --humo-025 da a coordinacion.curso las filas de 999001 y 999002, y por eso los
# escenarios con @playwright dicen que coordina los dos. «Abre P12 de ese curso» quiere decir que la dirección termina en
# «#/r18?asignatura=NNNNNN». Los casos sin escenario (el cuarto pendiente, el paso 1 por bloqueo, el estado vacío, el 409 o 403 de la ruta
# 29 y la coordinación de la carrera con la fila de un curso) son pruebas de unidad de cursosSinControl en el Front.

Característica: El R-18 de cada curso que coordina, desde Mi siguiente paso
  Como coordinación del curso que dicta, quiero que P13 me deje abrir el R-18 de cada curso que coordino en cualquier estado, para no
  buscarlo en «Resumen de la carrera».

  # Cambio del 2026-12-19 (AD-492). Este escenario y el siguiente rigen cuando la ruta 4 no trae r17.descargado ni la ruta 29
  # trae descargado, como un Back anterior a la 0.23.0. Con esas claves rigen falta_descargarlo.feature y llegada_coordinacion_del_curso.feature.
  @spec025 @corte1 @US-381 @delegado_a_vitest
  Escenario: Con el R-17 y el R-18 declarados el fin suma un solo botón al R-18 del curso
    Dado coordinacion.curso dicta la 999002/901 y coordina 999002
    Y el R-17 de la 999002/901 y el R-18 de 999002 están declarados sin cambios
    Cuando coordinacion.curso ingresa
    Entonces P13 dice «Ya declaró el R-17 de su sección. Puede descargarlo aquí o en Mis secciones.» con la descarga de ese R-17
    Y debajo del fin P13 trae un solo botón secundario «Ver el R-18 del curso 999002»
    Y al pulsarlo se abre P12 de 999002 con el periodo de la cabecera

  @spec025 @corte1 @US-381 @delegado_a_vitest
  Escenario: El botón al R-18 declarado no trae marca ni botón principal y no suma al conteo
    Dado coordinacion.curso dicta la 999002/901 y coordina 999002
    Y el R-17 de la 999002/901 y el R-18 de 999002 están declarados sin cambios
    Cuando coordinacion.curso ingresa
    Entonces P13 no trae la marca «Ahora» ni un botón principal
    Y ningún texto de P13 dice «No le falta nada» ni «Todo listo»
    Y el conteo del menú no muestra número

  @spec025 @corte1 @US-381 @delegado_a_vitest
  Escenario: Con el R-17 propio pendiente y el R-18 en el paso 1 el botón al R-18 va fuera de la tarjeta
    Dado coordinacion.curso dicta la 999002/901 sin export y coordina 999002
    Cuando coordinacion.curso ingresa
    Entonces la tarjeta «Ahora» es la del R-17 de la sección 901 en el paso 1
    Y debajo de la tarjeta, fuera de ella, P13 trae el botón secundario «Ver el R-18 del curso 999002»
    Y P13 trae una sola marca «Ahora»

  @spec025 @corte1 @US-381 @delegado_a_vitest
  Esquema del escenario: Un R-18 que ya tiene control en P13 no repite su botón
    Dado coordinacion.curso coordina 999001 y <estado>
    Cuando coordinacion.curso ingresa
    Entonces P13 trae <control>
    Y P13 no trae el botón «Ver el R-18 del curso 999001»

    Ejemplos:
      | estado                                                                                                  | control                                                    |
      | dicta la 999001/902 declarada sin cambios, con los tres R-17 listos y el análisis del curso vacío        | la tarjeta «Ahora» del R-18 de 999001 en el paso 2         |
      | dicta la 999001/902 con cambios sin declarar, con los tres R-17 listos y el análisis del curso completo   | el R-18 de 999001 en «Después le toca»                     |
      | dicta la 999001/902 declarada sin cambios y la 999001/901 sin export                                    | el botón de la espera «Ir a 999001 para ver qué falta»     |

  @spec025 @corte1 @US-381 @delegado_a_vitest
  Escenario: Con dos cursos sin control el segundo botón al R-18 dice también
    Dado coordinacion.curso dicta la 999001/902 y coordina 999001 y 999002
    Y la 999001/902 está declarada sin cambios y los R-18 de 999001 y de 999002 están declarados sin cambios
    Cuando coordinacion.curso ingresa
    Entonces debajo del estado P13 trae, en este orden, «Ver el R-18 del curso 999001» y «Ver también el R-18 del curso 999002»
    Y ningún par de botones visibles de P13 empieza con las mismas cuatro palabras

  @spec025 @corte1 @US-381 @playwright
  Escenario: Tras declarar el R-18 en P12 y volver a P13 el R-18 pasa de la tarjeta a su botón
    Dado el clúster desechable de scripts/api_local.sh --humo-025 con coordinacion.curso, que dicta la 999001/902 declarada sin cambios y coordina 999001 y 999002, con los tres R-17 de 999001 listos y el análisis de 999001 completo sin declarar
    Cuando coordinacion.curso ingresa, pulsa el botón de la tarjeta, declara el R-18 en P12 con respuesta 201 y vuelve a «Mi siguiente paso»
    Entonces la tarjeta ya no es la del R-18 de 999001
    Y P13 trae el botón secundario «Ver el R-18 del curso 999001»
    Y P13 trae como máximo una marca «Ahora» y un botón principal

  @spec025 @corte1 @US-381 @delegado_a_vitest
  Escenario: Un profesor no ve ningún botón que nombre el R-18 en Mi siguiente paso
    Dado profesor.901 con la 999001/901 y la 999002/901 declaradas sin cambios
    Cuando profesor.901 ingresa
    Entonces ningún botón de P13 nombra el R-18
    Y P13 no pide la ruta 29

  @spec025 @corte1 @US-381 @playwright
  Escenario: En el celular la tarjeta sigue a la vista con el botón al R-18 presente
    Dado el clúster desechable de scripts/api_local.sh --humo-025 con coordinacion.curso, que dicta la 999001/902 sin export y coordina 999001 y 999002, en una ventana de 375x812
    Cuando coordinacion.curso ingresa
    Entonces la tarjeta «Ahora» y su botón principal se ven sin desplazar
    Y P13 trae el botón secundario «Ver el R-18 del curso 999001» debajo de la tarjeta
    Y la página no se desplaza a lo ancho
