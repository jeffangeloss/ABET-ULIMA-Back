# language: es
#
# Escenarios de aceptación de US-329 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Enmienda de J-46 de la spec 007 (J-201). El profesor y la
# coordinación que dicta llegan a P13; la coordinación que no dicta sigue en P7.
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-291 y FR-292.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La llegada por cuenta
  Como profesor, o coordinación que dicta en el periodo vigente, quiero que al ingresar se abra «Mi siguiente paso», para empezar
  por lo que me toca.

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: El profesor llega a «Mi siguiente paso» al ingresar
    Cuando profesor.901 ingresa
    Entonces la dirección termina en «#/siguiente»
    Y P13 trae el título «Mi siguiente paso»

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: La coordinación que dicta llega a «Mi siguiente paso»
    Dado coordinacion.curso dicta la 999001/902
    Cuando coordinacion.curso ingresa
    Entonces la dirección termina en «#/siguiente»

  # Cambio del 2026-12-19 (J-201, entrega 2, y AD-491). Toda cuenta COORDINADOR llega a P13. Título enmendado; el anterior decía «La
  # coordinación que no dicta sigue llegando al avance del registro», con la dirección en «#/avance».
  @spec025 @corte2 @US-329 @delegado_a_vitest
  Escenario: La coordinación que no dicta llega a Mi siguiente paso desde la entrega 2
    Cuando direccion.amb ingresa
    Entonces la dirección termina en «#/siguiente»

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: Activar la cuenta lleva a la llegada del profesor
    Cuando profesor.999002 activa su cuenta con un enlace vigente
    Entonces la dirección termina en «#/siguiente»

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: Un fragmento desconocido con sesión cae en la llegada de la cuenta
    Dado profesor.901 con sesión
    Cuando abre «#/no-existe»
    Entonces la dirección termina en «#/siguiente»

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: Sin secciones en el periodo vigente la llegada lo dice
    Dado profesor.902 sin secciones en el periodo 2026-2
    Cuando profesor.902 ingresa
    Entonces P13 dice «No tiene secciones asignadas en el periodo 2026-2.»
    Y P13 trae el enlace «Ver todas mis secciones»

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: Un 500 de la ruta 4 muestra el error de siempre con su reintento
    Dado la ruta 4 responde 500
    Cuando profesor.901 ingresa
    Entonces P13 muestra el mensaje de error de siempre con «Reintentar»
    Y P13 no muestra una tarjeta ni el estado de fin

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: Un 401 en la llegada vuelve al ingreso
    Dado la ruta 4 responde 401
    Cuando profesor.901 ingresa
    Entonces se muestra P1 con el aviso de sesión vencida

  @spec025 @corte1 @US-329 @delegado_a_vitest
  Escenario: La llegada precarga los recursos de «Mi siguiente paso»
    Cuando profesor.901 ingresa
    Entonces la ruta 4 y la ruta 8 del periodo 2026-2 salen antes de que P13 se dibuje
