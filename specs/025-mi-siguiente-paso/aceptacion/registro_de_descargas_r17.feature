# language: es
#
# Escenarios de aceptación de US-335 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. La ruta 7 deja una fila en el registro de descargas,
# en la misma transacción, antes de responder (AD-425).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-302 y FR-303.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El registro de las descargas del R-17 de una sección
  Como profesor, quiero que el sistema recuerde que descargué el R-17 vigente de mi sección, para que mi llegada no me pida
  descargarlo otra vez.

  @spec025 @corte2 @US-335
  Escenario: Una descarga entregada del R-17 deja una fila con la declaración vigente
    Dado la carga 501 PUBLICADA de la 999001/901 con la declaración vigente 701
    Cuando profesor.901 descarga el R-17 de la carga 501 con respuesta 200
    Entonces el registro de descargas suma una fila con su cuenta, el documento R17 y la declaración 701

  @spec025 @corte2 @US-335
  Escenario: Una descarga por SO deja el SO en la fila
    Dado la carga 501 PUBLICADA de la 999001/901 con la declaración vigente 701 y los indicadores 1.1 y 2.1
    Cuando profesor.901 descarga el R-17 de la carga 501 con so 2 y respuesta 200
    Entonces la fila nueva trae el SO 2

  # Cambio del 2026-12-19 (AD-483). La cuenta y el pedido pasan a los ejemplos, porque profesor.903 no recibe un 403 de su propia
  # sección ni un 422 sin un so mal formado (app/rutas/cargas.py:248-252). El título no cambia.
  @spec025 @corte2 @US-335
  Esquema del escenario: Una descarga rechazada no deja fila
    Dado la carga 503 PUBLICADA de la 999001/903 sin declaración
    Cuando <cuenta> pide el R-17 de la carga 503 <pedido> y la respuesta es <codigo>
    Entonces el registro de descargas no suma filas

    Ejemplos:
      | cuenta | pedido | codigo |
      | profesor.901 | sin so | 403 |
      | profesor.903 | sin so | 409 |
      | profesor.903 | con so 0 | 422 |

  @spec025 @corte2 @US-335
  Escenario: Si la fila no se puede escribir la descarga responde 500 sin archivo
    Dado la carga 501 PUBLICADA de la 999001/901 con la declaración vigente 701
    Y el INSERT en el registro de descargas falla
    Cuando profesor.901 descarga el R-17 de la carga 501
    Entonces la respuesta es 500 sin archivo

  @spec025 @corte2 @US-335
  Escenario: El registro no guarda datos de estudiantes ni el archivo
    Cuando se leen las columnas de la tabla de descargas
    Entonces ninguna columna guarda el archivo, un código, un nombre ni una nota de estudiante

  @spec025 @corte2 @US-335
  Escenario: El rol de la aplicación solo inserta y lee descargas
    Cuando se leen los permisos del rol de la aplicación sobre la tabla de descargas
    Entonces el rol tiene INSERT y SELECT
    Pero el rol no tiene UPDATE, DELETE ni TRUNCATE
