# language: es
#
# Escenarios de aceptación de US-383 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta), enmienda del 2026-12-18. En P12, la
# descarga del R-18 declarado sube antes del análisis por indicador, y el aviso tras declarar sin otro pendiente ya no manda a «Mis
# secciones», donde el R-18 no está (AD-478 y AD-479). P4 no cambia.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-348, FR-349 y la línea fechada de FR-296.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.
#
# Cuando un escenario dice que coordinacion.curso coordina uno o dos cursos, la cuenta tiene en 2026-2 una fila de asignatura por cada
# curso nombrado y ninguna otra, así que «coordina 999002» reemplaza la fila de 999001 de spec.md. La siembra de --humo-025 da a
# coordinacion.curso las filas de 999001 y 999002.
#
# «Al día» quiere decir con la declaración vigente del análisis del curso, sin cambios sin declarar y con desactualizada falsa. «En el
# orden del documento» es el orden del árbol de la página, el mismo que recorre el lector de pantalla.

Característica: El R-18 declarado se descarga arriba en P12
  Como coordinación que vuelve a su R-18 declarado, quiero el botón «Descargar el R-18» antes del análisis por indicador, y que el aviso
  tras declarar no me mande a «Mis secciones», donde el R-18 no está.

  @spec025 @corte1 @US-383 @delegado_a_vitest
  Escenario: Con el R-18 al día la descarga va antes del análisis por indicador
    Dado coordinacion.curso coordina 999001 con los tres R-17 listos y el R-18 declarado al día
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces en el orden del documento «Descargar el R-18» va después del conteo y de la línea de lo declarado
    Y «Descargar el R-18» va antes del análisis por indicador

  @spec025 @corte1 @US-383 @delegado_a_vitest
  Esquema del escenario: Sin el R-18 al día P12 no trae la descarga y su región no se mueve
    Dado coordinacion.curso coordina 999001 con <estado>
    Cuando coordinacion.curso abre P12 del curso 999001
    Entonces P12 no trae el botón «Descargar el R-18»
    Y la región de estado de la descarga existe desde el primer dibujo, antes del análisis por indicador
    Y esa región no se remonta al llegar la respuesta de la ruta 29

    Ejemplos:
      | estado                                                        |
      | 2 de 3 secciones con R-17 listo                               |
      | los tres R-17 listos y el análisis del curso vacío            |
      | los tres R-17 listos y el análisis del curso completo sin declarar |

  @spec025 @corte1 @US-383 @delegado_a_vitest
  Escenario: Sin otro pendiente el aviso del R-18 declarado trae la descarga y no manda a Mis secciones
    Dado coordinacion.curso coordina 999001 con el análisis del curso completo sin declarar y sin otro pendiente
    Cuando coordinacion.curso pulsa «Guardar declaración» en P12 con respuesta 201
    Entonces el aviso dice «Declaró el R-18 del curso 999001. Ya puede descargarlo.» con la descarga del R-18 al lado
    Y el aviso no trae «Puede volver a descargarlo desde Mis secciones.»
    Y el aviso no trae «Ir a Mi siguiente paso»

  @spec025 @corte1 @US-383 @delegado_a_vitest
  Escenario: Con otro pendiente el aviso del R-18 declarado sigue llevando a Mi siguiente paso
    Dado coordinacion.curso dicta la 999001/902 sin export y coordina 999002 con el análisis del curso completo sin declarar
    Cuando coordinacion.curso pulsa «Guardar declaración» en P12 de 999002 con respuesta 201
    Entonces el aviso dice «Declaró el R-18 del curso 999002. Ya puede descargarlo.» con la descarga del R-18 al lado
    Y el aviso trae el botón secundario «Ir a Mi siguiente paso»

  @spec025 @corte1 @US-383 @playwright
  Esquema del escenario: Llegando desde Mi siguiente paso se mide dónde queda la descarga del R-18
    Dado el clúster desechable de scripts/api_local.sh --humo-025 con coordinacion.curso y el R-18 de 999001 declarado al día, en una ventana de <ventana>
    Cuando coordinacion.curso ingresa y pulsa «Ver el R-18 del curso 999001» en P13
    Entonces P12 trae «Descargar el R-18» antes del análisis por indicador
    Y la prueba anota en su salida la posición vertical de «Descargar el R-18» y si se ve sin desplazar, sin fijar un límite

    Ejemplos:
      | ventana  |
      | 375x812  |
      | 1100x900 |
