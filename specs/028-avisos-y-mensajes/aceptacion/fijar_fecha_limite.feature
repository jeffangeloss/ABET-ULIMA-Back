# language: es
#
# Escenarios de aceptación de US-389 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados. Los cursos 999001 y 999002 están en el plan de
# estudios vigente de la carrera AMB, y direccion.amb tiene la fila de esa carrera. Un curso está además en IND solo donde se dice.

Característica: La coordinación de la carrera fija la fecha límite
  Como coordinación de la carrera, quiero fijar una sola fecha límite del registro para toda mi carrera, para que cada profesor vea la misma fecha.

  @spec028 @corte1 @US-389
  Escenario: La coordinación fija, cambia y quita la fecha de su carrera
    Dado hoy 2026-12-23 en Lima
    Cuando direccion.amb fija 2026-12-30, la cambia a 2026-12-31 y después la quita
    Entonces la ruta 38 responde 200 las tres veces
    Y al quitarla las rutas 36 y 38 traen fecha_limite en null y la 34 no lista ningún curso de AMB
    Y la base conserva una sola fila de la carrera en el periodo, sin fecha

  @spec028 @corte1 @US-389
  Esquema del escenario: Una fecha que no sirve se rechaza sin guardar nada
    Dado hoy 2026-12-23 en Lima
    Cuando direccion.amb pide la fecha <fecha>
    Entonces la ruta 38 responde 422 con «Elija una fecha desde hoy hasta dentro de 180 días.»
    Y la fecha vigente de la carrera no cambia

    Ejemplos:
      | fecha      |
      | 2026-12-22 |
      | 2027-06-22 |
      | 2026-02-30 |
      | mañana     |

  @spec028 @corte1 @US-389
  Escenario: Hoy es el día de Lima y no el del servidor
    Dado un servidor en UTC con la hora 2026-12-24 02:00
    Cuando direccion.amb pide la fecha 2026-12-23
    Entonces la ruta 38 responde 200

  @spec028 @corte1 @US-389
  Esquema del escenario: Solo la coordinación de la carrera fija y lee su fecha
    Dado la carrera AMB con la fecha límite 2026-12-30
    Cuando <cuenta> pide leer la fecha de AMB y después cambiarla
    Entonces la ruta 38 responde <estado> con «<detalle>» las dos veces, sin decir la fecha
    Y la base conserva 2026-12-30

    Ejemplos:
      | cuenta                                             | estado | detalle                             |
      | nadie con sesión                                   | 401    | La sesión venció. Ingrese otra vez. |
      | profesor.902                                       | 403    | Esta página es de la Coordinación.  |
      | coordinacion.curso                                 | 403    | La carrera no está a su cargo.      |
      | la coordinación de la carrera IND                  | 403    | La carrera no está a su cargo.      |
      | una cuenta COORDINADOR sin ninguna fila de alcance | 403    | La carrera no está a su cargo.      |
      | direccion.amb, que acaba de perder su fila de AMB  | 403    | La carrera no está a su cargo.      |

  @spec028 @corte1 @US-389
  Esquema del escenario: Una carrera ausente o mal formada se rechaza al leer y al fijar
    Cuando direccion.amb pide leer y después fijar la fecha con <carrera>
    Entonces la ruta 38 responde 422 las dos veces con «La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas.»
    Y la base no guarda ninguna fecha

    Ejemplos:
      | carrera                       |
      | la consulta sin carrera       |
      | la carrera amb en minúsculas  |
      | la carrera A de una letra     |
      | la carrera AMB1 con una cifra |

  @spec028 @corte1 @US-389
  Escenario: Leer la fecha responde lo mismo que fijarla
    Dado hoy 2026-12-23 en Lima
    Cuando direccion.amb fija 2026-12-30 y después la lee
    Entonces las dos respuestas son iguales, con la única clave fecha_limite y dentro fecha, estado y dias

  @spec028 @corte1 @US-389
  Escenario: Una carrera ajena y una que no existe responden lo mismo
    Cuando direccion.amb pide fijar la fecha de IND y la de una carrera que no existe
    Entonces la ruta 38 responde 403 las dos veces con «La carrera no está a su cargo.»
    Y la base no guarda ninguna fecha

  @spec028 @corte1 @US-389
  Escenario: La fecha vale para todos los cursos de la carrera en ese periodo
    Dado la carrera AMB con fecha límite en 2026-2 y ninguna en 2026-1
    Cuando profesor.902 y profesor.999002 piden la ruta 34
    Entonces cada uno recibe la misma fecha en su curso
    Y la ruta 36 del curso 999001 en 2026-1 trae fecha_limite en null

  @spec028 @corte1 @US-389
  Esquema del escenario: Un curso de dos carreras toma la fecha más próxima
    Dado hoy 2026-12-23 en Lima
    Y el curso 999001 en los planes vigentes de AMB, con <fecha_amb>, y de IND, con <fecha_ind>
    Cuando profesor.902 pide la ruta 34 y coordinacion.curso la 36
    Entonces las dos dan la fecha <resuelta> para el curso 999001

    Ejemplos:
      | fecha_amb        | fecha_ind        | resuelta   |
      | fecha 2026-12-30 | fecha 2027-01-05 | 2026-12-30 |
      | fecha 2027-01-05 | fecha 2026-12-30 | 2026-12-30 |
      | fecha 2026-12-30 | ninguna fecha    | 2026-12-30 |
      | ninguna fecha    | fecha 2027-01-05 | 2027-01-05 |
      | fecha 2026-12-20 | fecha 2027-01-05 | 2026-12-20 |

  @spec028 @corte1 @US-389
  Escenario: Un curso fuera del plan vigente de la carrera no toma su fecha
    Dado la carrera AMB con fecha límite y el curso 999003, que ningún plan de estudios vigente trae
    Cuando la coordinación de 999003 pide la ruta 36
    Entonces la respuesta trae fecha_limite en null

  @spec028 @corte1 @US-389
  Escenario: Una cuenta con dos carreras fija la fecha de cada una por separado
    Dado direccion.amb también con la fila de la carrera IND y las dos carreras con la fecha 2026-12-30
    Cuando cambia la de IND a 2027-01-05
    Entonces la ruta 38 da 2027-01-05 para IND y 2026-12-30 para AMB

  @spec028 @corte1 @US-389
  Escenario: Un periodo que no es el vigente no admite fecha
    Cuando direccion.amb pide fijar la fecha de 2026-1
    Entonces la ruta 38 responde 409 con «Solo se fija la fecha del periodo vigente.»

  @spec028 @corte1 @US-389
  Escenario: La fecha vencida no bloquea ninguna carga ni declaración
    Dado la fecha límite de la carrera vencida ayer
    Cuando profesor.902 sube el export de la 902 y después declara su R-17
    Entonces la carga se publica y la declaración se guarda como sin fecha límite

  @spec028 @corte1 @US-389
  Escenario: El último día permitido se acepta
    Dado hoy 2026-12-23 en Lima
    Cuando direccion.amb pide la fecha 2027-06-21
    Entonces la ruta 38 responde 200

  @spec028 @corte1 @US-389
  Escenario: Dos cambios a la vez dejan el último confirmado
    Cuando llegan a la vez dos fechas de direccion.amb para la carrera AMB
    Entonces las dos responden 200 y la base conserva una sola fila
    Y la ruta 34 y la ruta 36 dan la fecha del último cambio confirmado

  @spec028 @corte1 @US-389 @delegado_a_vitest
  Esquema del escenario: P7 ofrece fijar la fecha o cambiarla
    Dado P7 de direccion.amb con la carrera <situacion>
    Cuando carga la tarjeta de la fecha
    Entonces la tarjeta trae «<boton>»
    Y dice «La fecha límite solo recuerda. No bloquea ninguna carga ni declaración.»

    Ejemplos:
      | situacion        | boton                |
      | sin fecha límite | Fijar fecha límite   |
      | con fecha límite | Cambiar fecha límite |

  @spec028 @corte1 @US-389 @delegado_a_vitest
  Escenario: P7 trae una tarjeta de la fecha por cada carrera de la cuenta
    Dado una cuenta con las filas de las carreras AMB e IND
    Cuando abre P7
    Entonces ve dos tarjetas de la fecha, cada una con su carrera y su formulario
    Y guardar la de IND no cambia la tarjeta de AMB

  @spec028 @corte1 @US-389 @delegado_a_vitest
  Escenario: P7 del curso muestra la fecha sin poder cambiarla
    Dado P7 de coordinacion.curso y la fecha límite 2026-12-30 en la ruta 36
    Cuando carga la tarjeta del curso
    Entonces la tarjeta dice «Fecha límite del registro» y 30/12/2026
    Y no trae «Fijar fecha límite», «Cambiar fecha límite» ni «Quitar fecha»
    Y no sale ninguna petición a la ruta 38

  @spec028 @corte1 @US-389 @delegado_a_vitest
  Escenario: Una coordinación sin filas de alcance no ve la tarjeta de la fecha
    Dado una cuenta COORDINADOR cuyo alcance es de tipo CARRERA y no trae ninguna carrera
    Cuando abre P7
    Entonces la página no trae la tarjeta de la fecha
    Y no sale ninguna petición a la ruta 38

  @spec028 @corte1 @US-389 @delegado_a_vitest
  Esquema del escenario: P7 le habla a la coordinación de la fecha vencida
    Dado la fecha límite del registro vencida
    Cuando <cuenta> abre P7
    Entonces la tarjeta dice «La fecha límite del registro venció. Los docentes todavía pueden registrar.» junto a la fecha
    Y no dice «Todavía puede registrar.»
    Y la fecha vencida no va en negrita

    Ejemplos:
      | cuenta             |
      | direccion.amb      |
      | coordinacion.curso |
