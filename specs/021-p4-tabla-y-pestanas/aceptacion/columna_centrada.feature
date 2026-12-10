# language: es
#
# Escenarios de aceptación de US-246 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta). Las pantallas de
# lista ponen su columna de lectura en el centro del marco, la cabecera y el menú siguen fijos en todas las pantallas y
# los tableros siguen con todo el ancho (J-162, enmienda del ancho estable de la spec 011).
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @playwright los prueba e2e/ancho_estable.spec.ts del Front con la API simulada y la cuenta de la
#   coordinación de Ambiental, y los que llevan @delegado_a_vitest los prueba tests/ancho_estable.test.tsx.
# - La caja de contenido del marco es el contenedor de App.tsx sin su borde izquierdo de 8 px ni su px-pagina de 16 px
#   por lado. A 1100 px mide 1060 px, y la columna de 768 px deja 146 px a cada lado; a 1920 px mide 1880 px y deja 556 px.
# - Las pantallas de lista del menú de la coordinación son Avance, Secciones, Cargas y Logros, y los tableros son
#   Resumen, Histórico y Competencias.

Característica: La columna de lectura va centrada
  Como profesor o coordinadora en una pantalla ancha, quiero el contenido de las pantallas de lista centrado, para no
  leer pegado al borde izquierdo con media pantalla vacía.

  @spec021 @corte1 @US-246 @playwright
  Esquema del escenario: La columna de las pantallas de lista va centrada y la cabecera no se mueve
    Dado la cuenta de la coordinación de Ambiental en la API simulada, a <ancho> px de ancho
    Cuando recorre los siete botones del menú principal
    Entonces la cabecera y el menú quedan en la misma posición y con el mismo ancho en las siete pantallas, con 1 px de tolerancia
    Y en Avance, Secciones, Cargas y Logros el main deja <margen> px a cada lado dentro de la caja de contenido del marco, con 1 px de tolerancia
    Y el título de esas cuatro pantallas queda en la misma posición, con 1 px de tolerancia

    Ejemplos:
      | ancho | margen |
      | 1100  | 146    |
      | 1920  | 556    |

  @spec021 @corte1 @US-246 @playwright
  Escenario: Los tableros siguen con todo el ancho
    Dado la cuenta de la coordinación de Ambiental en la API simulada, a 1920 px de ancho
    Cuando abre Resumen, Histórico y Competencias
    Entonces el main de cada tablero mide lo mismo que la caja de contenido del marco
    Y el título de los tres tableros queda en la misma posición, con 1 px de tolerancia

  @spec021 @corte1 @US-246 @playwright
  Esquema del escenario: P4 queda en la misma columna que Cargas
    Dado la cuenta de la coordinación de Ambiental en la API simulada, a <ancho> px de ancho
    Cuando abre Cargas y después el resultado de una carga publicada desde su lista
    Entonces el main y el título de P4 quedan en la misma posición que los de Cargas, con 1 px de tolerancia

    Ejemplos:
      | ancho |
      | 1100  |
      | 1920  |

  @spec021 @corte1 @US-246 @playwright
  Escenario: A 375 px nada cambia
    Dado la cuenta de la coordinación de Ambiental en la API simulada, a 375 px de ancho
    Cuando recorre los siete botones del menú principal
    Entonces el main ocupa la caja de contenido del marco en las siete pantallas
    Y la página no se desplaza a lo ancho

  @spec021 @corte1 @US-246 @delegado_a_vitest
  Escenario: El main de las pantallas de lista lleva el centrado y el de los tableros no
    Dado la aplicación con la sesión de la coordinación
    Cuando abre una pantalla de lista, un tablero y la activación de la cuenta
    Entonces el main de la pantalla de lista y el de la activación llevan mx-auto y max-w-3xl
    Y el main del tablero no lleva max-w-3xl

  @spec021 @corte1 @US-246 @delegado_a_vitest
  Escenario: Las tarjetas de ingreso y de activar la cuenta van centradas
    Dado la aplicación sin sesión
    Cuando abre el ingreso y después la activación de la cuenta con un enlace
    Entonces la tarjeta de cada una lleva mx-auto y max-w-sm
