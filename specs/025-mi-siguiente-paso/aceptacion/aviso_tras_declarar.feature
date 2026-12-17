# language: es
#
# Escenarios de aceptación de US-333 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Tras declarar, P4 muestra junto al botón un aviso con la descarga
# a la vista y, si hay otro pendiente, el camino de vuelta a la llegada.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-296.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El aviso tras declarar con la descarga a la vista
  Como profesor, quiero descargar el R-17 desde donde declaré y saber qué sigue, para cerrar la sección sin buscar el botón al pie.

  @spec025 @corte1 @US-333 @delegado_a_vitest
  Escenario: Tras declarar se lee el aviso con la descarga al lado
    Dado profesor.999002 con la carga 601 completa sin declarar y un solo SO
    Cuando profesor.999002 pulsa «Guardar declaración» en P4 con respuesta 201
    Entonces junto al botón se lee «Declaró el R-17 de la sección 901. Ya puede descargarlo.»
    Y al lado del aviso va el enlace «Descargar R-17»

  @spec025 @corte1 @US-333 @delegado_a_vitest
  Escenario: Con dos SO el aviso trae un enlace por SO
    Dado profesor.901 con la carga 501 completa sin declarar y los indicadores 1.1 y 2.1
    Cuando profesor.901 pulsa «Guardar declaración» en P4 con respuesta 201
    Entonces el aviso trae «Descargar el R-17 del SO 1» y «Descargar el R-17 del SO 2»

  @spec025 @corte1 @US-333 @delegado_a_vitest
  Escenario: Con otro pendiente el aviso lleva de vuelta a la llegada
    Dado profesor.901 con la 999001/901 sin export y la 999002/901 completa sin declarar
    Cuando profesor.901 pulsa «Guardar declaración» en P4 de la 999002/901 con respuesta 201
    Entonces el aviso trae el botón secundario «Ir a Mi siguiente paso»

  @spec025 @corte1 @US-333 @delegado_a_vitest
  Escenario: Sin otro pendiente el aviso dice dónde volver a descargar
    Dado profesor.999002 con la carga 601 completa sin declarar
    Cuando profesor.999002 pulsa «Guardar declaración» en P4 con respuesta 201
    Entonces el aviso dice «Puede volver a descargarlo desde Mis secciones.»
    Y el aviso no trae «Ir a Mi siguiente paso»

  @spec025 @corte1 @US-333 @delegado_a_vitest
  Escenario: Un 422 al declarar no muestra el aviso
    Dado profesor.999002 con la carga 601 sin declarar
    Cuando profesor.999002 pulsa «Guardar declaración» en P4 con respuesta 422
    Entonces P4 no trae «Declaró el R-17 de la sección 901.»

  @spec025 @corte1 @US-333 @playwright
  Escenario: El aviso y la descarga quedan a la vista en el celular sin mover el foco
    Dado profesor.999002 con la carga 601 completa sin declarar, en una ventana de 375x812
    Cuando profesor.999002 pulsa «Guardar declaración» en P4 con respuesta 201
    Entonces el aviso y su enlace de descarga se ven sin desplazar
    Y el foco sigue en «Guardar declaración»
