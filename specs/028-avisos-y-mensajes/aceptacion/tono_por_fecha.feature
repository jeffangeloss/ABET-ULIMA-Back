# language: es
#
# Escenarios de aceptación de US-390 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: El aviso cambia de tono cuando la fecha se acerca y cuando vence
  Como profesor, quiero que el aviso me diga cuánto falta para la fecha del curso, para ordenar mi semana.

  @spec028 @corte1 @US-390
  Esquema del escenario: La ruta 34 dice el estado de la fecha con el día de Lima
    Dado el curso 999001 con la fecha límite 2026-12-30
    Cuando profesor.902 pide la ruta 34 el <hoy> en Lima
    Entonces la fecha del curso trae el estado <estado>

    Ejemplos:
      | hoy        | estado   |
      | 2026-12-26 | EN_PLAZO |
      | 2026-12-27 | CERCA    |
      | 2026-12-30 | CERCA    |
      | 2026-12-31 | VENCIDA  |

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Esquema del escenario: El aviso escribe la fecha según su estado
    Dado el paso 1 de la 902 pendiente y la fecha 2026-12-30 con el estado <estado> y <dias> días
    Cuando profesor.902 abre el panel
    Entonces el aviso de la 902 dice «<texto>»

    Ejemplos:
      | estado   | dias | texto                                                                    |
      | EN_PLAZO | 7    | La fecha límite del curso es el 30/12/2026.                              |
      | CERCA    | 2    | Faltan 2 días para la fecha límite del curso, el 30/12/2026.             |
      | CERCA    | 1    | Falta 1 día para la fecha límite del curso, el 30/12/2026.               |
      | CERCA    | 0    | La fecha límite del curso es hoy.                                        |
      | VENCIDA  | -1   | La fecha límite del curso venció el 30/12/2026. Todavía puede registrar. |

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: El tono no depende solo del color
    Dado un aviso con la fecha vencida
    Cuando se dibuja el panel
    Entonces el estado se lee en el texto del aviso
    Y su contraste cumple el mínimo del sistema de diseño

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: Sin pendientes no hay aviso de fecha
    Dado la 901 declarada y descargada y la fecha del curso vencida
    Cuando profesor.901 abre el panel
    Entonces el panel no menciona la fecha límite

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: La fecha acompaña al R-17 y no al R-18
    Dado coordinacion.curso con su R-18 en el paso 3 y la fecha del curso vencida
    Cuando abre el panel
    Entonces el aviso del R-18 no menciona la fecha límite

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: Un curso sin fecha deja el aviso como estaba
    Dado el paso 1 de la 902 pendiente y el curso sin fecha límite
    Cuando profesor.902 abre el panel
    Entonces el aviso de la 902 no menciona ninguna fecha
