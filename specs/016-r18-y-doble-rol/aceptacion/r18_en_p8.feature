# language: es
#
# Escenarios de aceptación de US-132 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta). P8 «Resumen del curso»
# ofrece a la coordinación un botón que descarga el R-18 propuesto del curso que tiene a la vista, con la ruta 22.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Todos los escenarios llevan @delegado_a_vitest. Los prueba Vitest en el Front con la respuesta simulada de las rutas
#   20, 21 y 22, en tests/spec016/.
# - El servicio descargarR18DelCurso de src/servicios/api.ts sigue el patrón de descargarZipDelCurso y guarda el archivo
#   con guardarArchivo. El nombre por defecto es R018_{asignatura}_{periodo}_PROPUESTA.xlsx.
# - Los textos del botón, de la espera y del aviso son propuestas, y antes de construir pasan por ui-con-nombre,
#   ui-ux-pro-max y design-system/abet-ulima/MASTER.md del Front.
# - Que un PROFESOR no llega a P8 ya lo prueba tests/spec009/resumen_del_curso.test.tsx, que queda como regresión.

Característica: Descarga del R-18 desde P8
  Como coordinación, quiero descargar el R-18 propuesto desde P8, para no salir de la pantalla del resumen del curso.

  @spec016 @corte1 @US-132 @delegado_a_vitest
  Escenario: La coordinación ve en P8 el botón del R-18 con su aviso de propuesta
    Dado que "direccion.amb@example.invalid" abre P8 de 450002 del 2026-2 con la respuesta simulada de la ruta 20
    Entonces ve el botón secundario «Descargar el R-18 del curso (propuesta)»
    Y ve un aviso que dice que el formato no es la plantilla oficial del R-18 de la carrera

  @spec016 @corte1 @US-132 @delegado_a_vitest
  Escenario: El botón se deshabilita mientras se arma el archivo
    Dado que la ruta 22 todavía no responde
    Cuando la coordinación pulsa «Descargar el R-18 del curso (propuesta)» en P8
    Entonces el botón dice «Preparando el R-18…» y está deshabilitado
    Y una región role="status" lo anuncia

  @spec016 @corte1 @US-132 @delegado_a_vitest
  Esquema del escenario: Un error de la ruta 22 muestra el detail de la API
    Dado que la ruta 22 responde <estado> con el detail «<detail>»
    Cuando la coordinación pulsa el botón del R-18 en P8
    Entonces ve un mensaje de error con «<detail>»
    Y el botón vuelve a estar habilitado

    Ejemplos:
      | estado | detail                                                           |
      | 409    | Ninguna sección del curso tiene una carga publicada para el R-18. |
      | 403    | Esta página es de la Coordinación.                               |

  @spec016 @corte1 @US-132 @delegado_a_vitest
  Escenario: Sin respuesta del servicio P8 lo dice sin inventar un archivo
    Dado que la ruta 22 falla por la red
    Cuando la coordinación pulsa el botón del R-18 en P8
    Entonces ve un mensaje de error con «El servicio no respondió. Intente de nuevo.»
    Y no se guarda ningún archivo

  @spec016 @corte1 @US-132 @delegado_a_vitest
  Escenario: Un nombre de archivo que no cumple el patrón se reemplaza por el nombre por defecto
    Dado que la ruta 22 responde 200 con un libro y un Content-Disposition con el nombre «../R018 raro.xlsx»
    Cuando la coordinación pulsa el botón del R-18 en P8 de 450002 del 2026-2
    Entonces el archivo se guarda como «R018_450002_2026-2_PROPUESTA.xlsx»
