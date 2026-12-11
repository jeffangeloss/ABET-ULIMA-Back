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
#
# Retirada del 2026-12-10, spec 022 (US-279 y US-286). El botón de P8 pasa a «Ver el R-18 del curso» y abre P12, y la descarga
# con sus estados y errores vive en P12. Los cinco escenarios de este archivo se retiran, y cada uno deja su comentario con el
# escenario que lo reemplaza en specs/022-r18-oficial/aceptacion/p12_entrada_y_estados.feature. El texto anterior de cada
# escenario está en el historial de git.

Característica: Descarga del R-18 desde P8
  Como coordinación, quiero descargar el R-18 propuesto desde P8, para no salir de la pantalla del resumen del curso.

  # El escenario «La coordinación ve en P8 el botón del R-18 con su aviso de propuesta» se retira el 2026-12-10 con la spec 022
  # (US-132), porque el botón «Descargar el R-18 del curso (propuesta)» y su aviso salen de P8. Lo reemplaza «P8 con un curso y
  # un periodo ofrece la entrada a P12 y no la descarga propuesta».

  # El escenario «El botón se deshabilita mientras se arma el archivo» se retira el 2026-12-10 con la spec 022 (US-132), porque
  # la descarga pasa a P12. La reemplaza «La descarga prepara el libro y lo guarda con el nombre oficial».

  # El escenario «Un error de la ruta 22 muestra el detail de la API» se retira el 2026-12-10 con la spec 022 (US-132), porque
  # los errores de la descarga pasan a P12 con los textos nuevos de la ruta 22. Lo reemplaza «Un error de la ruta 22 se escribe
  # debajo del botón con el detail de la API».

  # El escenario «Sin respuesta del servicio P8 lo dice sin inventar un archivo» se retira el 2026-12-10 con la spec 022
  # (US-132), porque la descarga pasa a P12. La reemplaza «Una respuesta que no es un libro de Excel no se entrega como
  # archivo».

  # El escenario «Un nombre de archivo que no cumple el patrón se reemplaza por el nombre por defecto» se retira el 2026-12-10
  # con la spec 022 (US-132), porque el nombre por defecto pierde el sufijo _PROPUESTA y la descarga pasa a P12. Lo reemplaza
  # «Un nombre que no cumple el patrón se reemplaza por el nombre por defecto sin la marca de propuesta».
