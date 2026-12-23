# language: es
#
# Escenarios de aceptación de US-389 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La coordinación del curso fija la fecha límite
  Como coordinación del curso, quiero fijar hasta cuándo espero el registro de mi curso, para que cada profesor vea la misma fecha.

  @spec028 @corte1 @US-389
  Escenario: La coordinación fija, cambia y quita la fecha de su curso
    Dado hoy 2026-12-23 en Lima
    Cuando coordinacion.curso fija 2026-12-30, la cambia a 2026-12-31 y después la quita
    Entonces la ruta 38 responde 200 las tres veces
    Y al quitarla las rutas 36 y 38 traen fecha_limite en null y la 34 no lista el curso
    Y la base conserva una sola fila del curso, sin fecha

  @spec028 @corte1 @US-389
  Esquema del escenario: Una fecha que no sirve se rechaza sin guardar nada
    Dado hoy 2026-12-23 en Lima
    Cuando coordinacion.curso pide la fecha <fecha>
    Entonces la ruta 38 responde 422 con «Elija una fecha desde hoy hasta dentro de 180 días.»
    Y la fecha vigente del curso no cambia

    Ejemplos:
      | fecha      |
      | 2026-12-22 |
      | 2027-06-22 |
      | 2026-02-30 |
      | mañana     |

  @spec028 @corte1 @US-389
  Escenario: Hoy es el día de Lima y no el del servidor
    Dado un servidor en UTC con la hora 2026-12-24 02:00
    Cuando coordinacion.curso pide la fecha 2026-12-23
    Entonces la ruta 38 responde 200

  @spec028 @corte1 @US-389
  Esquema del escenario: Solo la coordinación del curso fija su fecha
    Cuando <cuenta> pide fijar la fecha del curso 999001
    Entonces la ruta 38 responde <estado>
    Y la base no guarda ninguna fecha

    Ejemplos:
      | cuenta                    | estado |
      | nadie con sesión          | 401    |
      | profesor.902              | 403    |
      | direccion.amb             | 403    |
      | la coordinación de 999002 | 403    |

  @spec028 @corte1 @US-389
  Escenario: La fecha es de un curso y de un periodo
    Dado el curso 999001 con fecha límite en 2026-2
    Cuando profesor.999002 pide la ruta 34
    Entonces la respuesta no trae ninguna fecha límite

  @spec028 @corte1 @US-389
  Escenario: Un periodo que no es el vigente no admite fecha
    Dado coordinacion.curso con la fila del curso 999001 también en 2026-1
    Cuando pide fijar la fecha de 2026-1
    Entonces la ruta 38 responde 409 con «Solo se fija la fecha del periodo vigente.»

  @spec028 @corte1 @US-389
  Escenario: La fecha vencida no bloquea ninguna carga ni declaración
    Dado la fecha límite del curso vencida ayer
    Cuando profesor.902 sube el export de la 902 y después declara su R-17
    Entonces la carga se publica y la declaración se guarda como sin fecha límite

  @spec028 @corte1 @US-389
  Escenario: El último día permitido se acepta
    Dado hoy 2026-12-23 en Lima
    Cuando coordinacion.curso pide la fecha 2027-06-21
    Entonces la ruta 38 responde 200

  @spec028 @corte1 @US-389
  Escenario: Dos cambios a la vez dejan el último confirmado
    Cuando llegan a la vez dos fechas de coordinacion.curso para el curso 999001
    Entonces las dos responden 200 y la base conserva una sola fila
    Y la ruta 34 y la ruta 36 dan la fecha del último cambio confirmado

  @spec028 @corte1 @US-389 @delegado_a_vitest
  Esquema del escenario: P7 ofrece fijar la fecha o cambiarla
    Dado P7 de coordinacion.curso con el curso <situacion>
    Cuando carga la tarjeta del curso
    Entonces la tarjeta trae «<boton>»

    Ejemplos:
      | situacion        | boton                |
      | sin fecha límite | Fijar fecha límite   |
      | con fecha límite | Cambiar fecha límite |

  @spec028 @corte1 @US-389 @delegado_a_vitest
  Escenario: P7 le habla a la coordinación de la fecha vencida
    Dado la fecha límite del curso vencida
    Cuando coordinacion.curso abre P7
    Entonces la tarjeta dice «La fecha límite del curso venció. Los docentes todavía pueden registrar.» junto a la fecha
    Y no dice «Todavía puede registrar.»
