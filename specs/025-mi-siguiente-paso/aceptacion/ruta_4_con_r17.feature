# language: es
#
# Escenarios de aceptación de US-320 de la spec 025-mi-siguiente-paso (épica EP-25, propuesta). La ruta 4 suma r17 y cambios_sin_declarar en las secciones
# donde la cuenta sube, con null en las demás (AD-416).
# Spec: specs/025-mi-siguiente-paso/spec.md, FR-273 a FR-275.
#
# Este archivo usa solo datos inventados, con el mundo de mundo_022() de tests/cargas_de_prueba.py, correos del dominio reservado
# example.invalid y el periodo vigente 2026-2. Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API
# simulada, y los que llevan @playwright los prueba el humo de --humo-025 en un clúster desechable.

Característica: La ruta 4 dice el estado del R-17 de cada sección propia
  Como profesor, quiero que la lista de mis secciones diga si el R-17 de cada una está listo y si tengo cambios sin declarar,
  para que mi llegada me diga el paso que me toca sin abrir cada sección.

  @spec025 @corte1 @US-320
  Escenario: Una sección declarada trae su R-17 listo y sin cambios
    Dado la carga 501 PUBLICADA de la 999001/901 con su declaración vigente
    Cuando profesor.901 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/901 trae r17 con listo verdadero y motivo nulo
    Y la 999001/901 trae cambios_sin_declarar falso

  @spec025 @corte1 @US-320
  Escenario: Un borrador guardado después de declarar enciende los cambios sin declarar
    Dado la carga 501 PUBLICADA de la 999001/901 con su declaración vigente
    Y profesor.901 guarda un borrador nuevo de la carga 501 con la ruta 15
    Cuando profesor.901 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/901 trae cambios_sin_declarar verdadero
    Y la 999001/901 trae r17 con listo verdadero y motivo nulo

  @spec025 @corte1 @US-320
  Escenario: Un borrador sin ninguna declaración trae la declaración pendiente
    Dado la carga 502 PUBLICADA de la 999001/902 con un borrador y sin declaración
    Cuando profesor.902 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/902 trae r17 con listo falso y motivo «DECLARACION_PENDIENTE»
    Y la 999001/902 trae cambios_sin_declarar verdadero

  @spec025 @corte1 @US-320
  Escenario: Una carga publicada sin borrador ni declaración no trae cambios sin declarar
    Dado la carga 503 PUBLICADA de la 999001/903 sin borrador ni declaración
    Cuando profesor.903 pide la ruta 4 del periodo 2026-2
    Entonces la 999001/903 trae r17 con listo falso y motivo «DECLARACION_PENDIENTE»
    Y la 999001/903 trae cambios_sin_declarar falso

  @spec025 @corte1 @US-320
  Escenario: Una sección sin carga publicada no trae R-17 ni cambios sin declarar
    Dado la 999002/901 sin ninguna carga
    Cuando profesor.999002 pide la ruta 4 del periodo 2026-2
    Entonces la 999002/901 trae r17 con listo falso y motivo «SIN_CARGA_PUBLICADA»
    Y la 999002/901 trae cambios_sin_declarar falso

  @spec025 @corte1 @US-320
  Escenario: Una carga con más PI que la plantilla trae SUPERA_PLANTILLA en la ruta 4
    Dado la carga 601 PUBLICADA de la 999002/901 con 7 PI en su plan de medición
    Cuando profesor.999002 pide la ruta 4 del periodo 2026-2
    Entonces la 999002/901 trae r17 con listo falso y motivo «SUPERA_PLANTILLA»

  @spec025 @corte1 @US-320
  Escenario: En la sección que dicta la coordinación, la ruta 4 y la ruta 17 dicen lo mismo del R-17
    Dado coordinacion.curso dicta la 999001/902
    Y la carga 502 PUBLICADA de la 999001/902 con su declaración vigente
    Cuando coordinacion.curso pide la ruta 4 y la ruta 17 del periodo 2026-2
    Entonces el r17 de la 999001/902 es igual en las dos respuestas
    Y la 999001/902 trae puede_subir verdadero en la ruta 4

  @spec025 @corte1 @US-320
  Escenario: Las secciones donde la cuenta no sube traen los dos campos nulos
    Dado las cargas 501, 502 y 503 PUBLICADAS con su declaración vigente
    Cuando direccion.amb pide la ruta 4 del periodo 2026-2
    Entonces cada sección de la respuesta trae r17 nulo y cambios_sin_declarar nulo

  @spec025 @corte1 @US-320
  Escenario: Sin sesión la ruta 4 con los campos nuevos responde 401
    Cuando una petición sin cookie de sesión pide la ruta 4 del periodo 2026-2
    Entonces la respuesta es 401 sin lista de secciones

  @spec025 @corte1 @US-320
  Escenario: La ruta 4 no trae textos del análisis ni datos de personas
    Dado la carga 501 PUBLICADA de la 999001/901 con su declaración vigente y un borrador nuevo
    Cuando profesor.901 pide la ruta 4 del periodo 2026-2
    Entonces cada sección trae solo las claves de la sección 5 del contrato y las de la sección 24.2
    Y la respuesta no trae causa, acción, nombre, correo ni código de estudiante
