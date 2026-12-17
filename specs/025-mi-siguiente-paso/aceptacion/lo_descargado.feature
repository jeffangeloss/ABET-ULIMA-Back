# language: es
#
# Escenarios de aceptación de US-337 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). Entrega 2. Las rutas 4, 17 y 29 dicen si la cuenta de la sesión
# descargó la declaración vigente (J-205).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-304.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: Lo descargado en las rutas 4, 17 y 29
  Como persona que descarga, quiero que mis rutas digan si ya descargué el documento vigente, para que la pantalla diga
  «Declarado. Falta descargarlo.» o «Hecho».

  @spec025 @corte2 @US-337
  Escenario: Descargar la declaración vigente enciende descargado
    Dado la carga 501 declarada con la declaración vigente 701
    Y profesor.901 descargó el R-17 de la carga 501 con so 1
    Cuando profesor.901 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/901 trae r17.descargado verdadero

  @spec025 @corte2 @US-337
  Escenario: Declarar otra vez apaga descargado
    Dado profesor.901 descargó el R-17 de la carga 501 con la declaración 701
    Y profesor.901 declara de nuevo la carga 501
    Cuando profesor.901 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/901 trae r17.descargado falso

  @spec025 @corte2 @US-337
  Escenario: La descarga de otra cuenta no cuenta
    Dado coordinacion.curso descargó el R-17 de la carga 501 con la declaración vigente
    Cuando profesor.901 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/901 trae r17.descargado falso

  @spec025 @corte2 @US-337
  Escenario: La ruta 29 dice si la cuenta descargó el R-18 vigente
    Dado el R-18 de 999001 declarado y descargado por coordinacion.curso
    Cuando coordinacion.curso pide la ruta 29 de 999001 del periodo 2026-2
    Entonces la respuesta trae descargado verdadero

  @spec025 @corte2 @US-337
  Escenario: Un R-17 sin declarar no está descargado
    Dado la carga 503 PUBLICADA sin declaración
    Cuando profesor.903 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/903 trae r17.descargado falso
