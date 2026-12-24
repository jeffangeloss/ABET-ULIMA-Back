# language: es
#
# Escenarios de aceptación de US-390 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: El aviso cambia de tono cuando la fecha se acerca y cuando vence
  Como profesor, quiero que el aviso me diga cuánto falta para la fecha límite, para ordenar mi semana.

  @spec028 @corte1 @US-390
  Esquema del escenario: La ruta 34 dice el estado de la fecha con el día de Lima
    Dado la carrera del curso 999001 con la fecha límite 2026-12-30
    Cuando profesor.902 pide la ruta 34 el <hoy> en Lima
    Entonces la fecha del curso 999001 trae el estado <estado>

    Ejemplos:
      | hoy        | estado   |
      | 2026-12-26 | EN_PLAZO |
      | 2026-12-27 | CERCA    |
      | 2026-12-30 | CERCA    |
      | 2026-12-31 | VENCIDA  |

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Esquema del escenario: El aviso escribe la fecha según su estado
    Dado el paso 1 de la 902 pendiente y la fecha 2026-12-30 con el estado <estado> y <dias> días
    Cuando profesor.902 abre «Mi siguiente paso» y después el panel
    Entonces los dos dicen «<texto>» en el R-17 de la 902

    Ejemplos:
      | estado   | dias | texto                                                                       |
      | EN_PLAZO | 7    | La fecha límite del registro es el 30/12/2026.                              |
      | CERCA    | 2    | Faltan 2 días para la fecha límite del registro, el 30/12/2026.             |
      | CERCA    | 1    | Falta 1 día para la fecha límite del registro, el 30/12/2026.               |
      | CERCA    | 0    | La fecha límite del registro es hoy.                                        |
      | VENCIDA  | -1   | La fecha límite del registro venció el 30/12/2026. Todavía puede registrar. |

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: El tono no depende solo del color
    Dado un aviso con la fecha vencida
    Cuando se dibuja el panel
    Entonces el estado se lee en el texto del aviso
    Y su contraste cumple el mínimo del sistema de diseño

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: Sin pendientes no hay aviso de fecha
    Dado la 901 declarada y descargada y la fecha límite vencida
    Cuando profesor.901 abre el panel
    Entonces el panel no menciona la fecha límite

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: La fecha acompaña al R-17 y no al R-18
    Dado coordinacion.curso con su R-18 en el paso 3 y la fecha límite vencida
    Cuando abre el panel
    Entonces el aviso del R-18 no menciona la fecha límite

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Escenario: Un curso sin fecha deja el aviso como estaba
    Dado el paso 1 de la 902 pendiente y el curso sin fecha límite
    Cuando profesor.902 abre el panel
    Entonces el aviso de la 902 no menciona ninguna fecha

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Esquema del escenario: La fecha sale solo mientras el R-17 espera al docente
    Dado la fecha límite vencida y «Mi siguiente paso» en <situacion>
    Cuando se dibujan la página y el panel
    Entonces ninguno de los dos menciona la fecha límite

    Ejemplos:
      | situacion                      |
      | el paso 4 del R-17             |
      | la espera de los R-17 de otros |
      | el fin con todo descargado     |
      | el R-18 de un curso            |

  @spec028 @corte1 @US-390 @playwright
  Esquema del escenario: El botón principal sigue a la vista con la fecha y el recordatorio
    Dado profesor.902 con la fecha cerca y un recordatorio sobre la API local con datos inventados
    Cuando abre «Mi siguiente paso» a <ancho> px de ancho y 812 de alto
    Entonces el botón principal se ve entero sin desplazar la página
    Y la fecha y el recordatorio van debajo de ese botón

    Ejemplos:
      | ancho |
      | 375   |
      | 1100  |

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Esquema del escenario: La línea de lo vencido lleva al paso desde otra pantalla
    Dado una cuenta con <pasos>
    Cuando abre «Mis secciones»
    Entonces bajo la cabecera se lee «<texto>» con «<control>»

    Ejemplos:
      | pasos                                                                    | texto                                                                                                                                               | control                              |
      | la 902 vencida                                                           | Tiene 1 paso vencido, el R-17 de la sección 902. La fecha límite del registro venció el 30/12/2026.                                                 | Ir al paso vencido de la sección 902 |
      | la 902 vencida y la 911, de un curso de otra carrera, con la fecha cerca | Tiene 1 paso vencido, el R-17 de la sección 902. La fecha límite del registro venció el 30/12/2026. Otro vence el 02/01/2027, el de la sección 911. | Ir al paso vencido de la sección 902 |
      | la 902 y la 903 vencidas                                                 | Tiene 2 pasos vencidos.                                                                                                                             | Ver los 2 pasos vencidos             |

  @spec028 @corte1 @US-390 @delegado_a_vitest
  Esquema del escenario: La línea de lo vencido no sale donde no hace falta
    Dado <situacion>
    Cuando se dibuja la pantalla
    Entonces no trae la línea de lo vencido y la pantalla se dibuja completa

    Ejemplos:
      | situacion                                                   |
      | la 902 vencida y la cuenta en «Mi siguiente paso»           |
      | la 902 vencida y la cuenta en la pantalla de ese mismo paso |
      | la 902 con la fecha cerca y ningún paso vencido             |
      | la 902 ya declarada y la fecha límite vencida               |
      | la ruta 34 que responde 500                                 |
