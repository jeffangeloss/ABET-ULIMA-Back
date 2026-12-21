# language: es
#
# Escenarios de aceptación de US-328 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). El conteo del menú dice cuántos documentos tienen un paso 1, 2 o
# 3 pendiente, con ancho fijo y sin región viva propia (AD-421).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-289 y FR-290.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: El conteo del menú
  Como profesor, quiero ver cuántos documentos tengo pendientes junto a «Mi siguiente paso», para saber cuánto me falta sin abrir
  la pantalla.

  @spec025 @corte1 @US-328 @delegado_a_vitest
  Escenario: Dos secciones pendientes dan un conteo de 2
    Dado profesor.901 con la 999001/901 sin export y la 999002/901 sin declarar
    Cuando profesor.901 ingresa
    Entonces el botón «Mi siguiente paso» muestra «2»
    Y su nombre accesible es «Mi siguiente paso, 2 pendientes»

  @spec025 @corte1 @US-328 @delegado_a_vitest
  Escenario: Con un pendiente el nombre accesible va en singular
    Dado profesor.999002 con la 999002/901 sin ninguna carga
    Cuando profesor.999002 ingresa
    Entonces su nombre accesible es «Mi siguiente paso, 1 pendiente»

  # Cambio del 2026-12-19 (AD-492). Este escenario rige cuando la ruta 4 no trae r17.descargado, como un Back anterior a la 0.23.0. Con esa
  # clave, un R-17 declarado y sin descargar es un paso 4 pendiente que suma (FR-289 y FR-305).
  @spec025 @corte1 @US-328 @delegado_a_vitest
  Escenario: Un R-17 declarado sin cambios y un R-18 que espera no suman
    Dado coordinacion.curso dicta la 999001/902 declarada sin cambios y coordina 999001
    Y la 999001/901 sin export
    Cuando coordinacion.curso ingresa
    Entonces el botón «Mi siguiente paso» no muestra número
    Y su nombre accesible es «Mi siguiente paso»

  @spec025 @corte1 @US-328 @delegado_a_vitest
  Escenario: Declarar en P4 baja el conteo sin recargar
    Dado profesor.901 con la 999001/901 sin export y la 999002/901 completa sin declarar
    Cuando profesor.901 abre P4 de la carga de la 999002/901 y pulsa «Guardar declaración» con respuesta 201
    Entonces el botón «Mi siguiente paso» muestra «1»

  @spec025 @corte1 @US-328 @delegado_a_vitest
  Escenario: El primer guardado que deja cambios sin declarar sube el conteo
    Dado profesor.999002 con la 999002/901 declarada sin cambios
    Cuando profesor.999002 cambia la causa del PI 1.1 en P4 y el borrador se guarda
    Entonces el botón «Mi siguiente paso» muestra «1»

  @spec025 @corte1 @US-328 @delegado_a_vitest
  Escenario: El conteo no es una región viva propia
    Dado profesor.901 con la 999001/901 sin export
    Cuando profesor.901 ingresa
    Entonces el número del conteo lleva aria-hidden
    Y ni el botón ni el número llevan role «status» ni aria-live

  @spec025 @corte1 @US-328 @playwright
  Escenario: El número del conteo no cambia el ancho del botón
    Dado profesor.901 con 1 pendiente y después con 12 pendientes, en una ventana de 375x812
    Cuando profesor.901 ingresa cada vez
    Entonces el ancho del botón «Mi siguiente paso» es el mismo en las dos

  # Cambio del 2026-12-19 (AD-488). Escenario nuevo. Los R-18 que la carrera solo ve y descarga no son órdenes (AD-429) y no suman.
  @spec025 @corte2 @US-328 @delegado_a_vitest
  Escenario: Un R-18 que la carrera solo ve y descarga no suma al conteo
    Dado el R-18 de 999001 declarado y no descargado por direccion.amb
    Cuando direccion.amb ingresa
    Entonces el botón «Mi siguiente paso» no muestra número
    Y su nombre accesible es «Mi siguiente paso»
