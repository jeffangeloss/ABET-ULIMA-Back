# language: es
#
# Escenarios de aceptación de US-402 de la spec 028-avisos-y-mensajes (épica EP-28), enmienda del 2026-12-29 (ABET-23), entrega 4.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados. El curso 999001 está en el plan
# vigente de la carrera AMB, que coordina direccion.amb. Ningún paso se ejecuta antes de su tarea (T1007 a T1012).

Característica: La pantalla «Mensajes» abre el hilo con la carrera
  Como coordinación del curso o de la carrera, quiero encontrar este hilo en «Mensajes», para usar la misma pantalla que ya conozco.

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Esquema del escenario: La lista dice con qué coordinación es cada hilo
    Dado la sesión de <cuenta> con un hilo del curso 999001 y la carrera inventada «Ingeniería Inventada»
    Cuando abre «Mensajes»
    Entonces la fila del hilo dice «<contraparte>»
    Y no se lee ningún nombre de persona ni correo

    Ejemplos:
      | cuenta             | contraparte                                     |
      | coordinacion.curso | Coordinación de la carrera Ingeniería Inventada |
      | direccion.amb      | Coordinación del curso 999001                   |

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Esquema del escenario: Un aviso dice quién lee el hilo con la carrera antes de escribir
    Dado la sesión de <cuenta> con el hilo abierto y sin mensajes
    Cuando se dibuja la conversación
    Entonces dice «Leen y escriben aquí todas las cuentas que coordinan el curso 999001 o la carrera Ingeniería Inventada, también si cambian las personas.» antes del campo
    Y el aviso «No escriba nombres, códigos ni notas de estudiantes.» sigue junto al campo

    Ejemplos:
      | cuenta             |
      | coordinacion.curso |
      | direccion.amb      |

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Escenario: El mensaje de otra cuenta de la misma carrera no dice «Usted»
    Dado un hilo con mensajes de dos cuentas de la carrera
    Cuando direccion.amb lo abre
    Entonces los mensajes de los dos se leen como «Coordinación de la carrera Ingeniería Inventada» y ninguno dice «Usted»

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Escenario: La cuenta que solo coordina la carrera ve «Mensajes» en el menú
    Dado la sesión de direccion.amb sin secciones propias ni cursos que coordine y la ruta 34 con sin_leer_con_la_carrera
    Cuando carga el menú
    Entonces trae «Mensajes» y abre P15

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Esquema del escenario: Sin el hilo con la carrera en el Back la cuenta de la carrera no ve la entrada
    Dado la sesión de direccion.amb sin secciones propias ni cursos que coordine
    Y la ruta 34 simulada que <respuesta>
    Cuando carga el menú
    Entonces no trae «Mensajes»

    Ejemplos:
      | respuesta                                |
      | responde 200 sin sin_leer_con_la_carrera |
      | responde 404                             |

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Esquema del escenario: La lista vacía explica a cada cuenta quién aparece
    Dado la sesión de <cuenta> sin ninguna conversación en el periodo
    Cuando abre «Mensajes»
    Entonces se lee «No tiene conversaciones en este periodo.» y el texto de ayuda <ayuda>

    Ejemplos:
      | cuenta             | ayuda                                   |
      | coordinacion.curso | de la coordinación del curso            |
      | direccion.amb      | de la coordinación de la carrera        |
      | profesor.902       | del docente, que no menciona la carrera |

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Esquema del escenario: El hilo con la carrera se abre solo desde «Mensajes»
    Cuando <cuenta> abre <lugar>
    Entonces la pantalla se dibuja como antes y no trae ningún botón para escribir a la otra coordinación

    Ejemplos:
      | cuenta             | lugar                            |
      | coordinacion.curso | P7                               |
      | direccion.amb      | P7                               |
      | coordinacion.curso | Subir export de una sección suya |
      | direccion.amb      | el resultado de una carga        |

  @spec028 @corte4 @US-402 @delegado_a_vitest
  Escenario: Quien dicta un curso y coordina su carrera distingue sus dos hilos
    Dado direccion.amb como docente de la 903 y con el hilo de la carrera del mismo curso
    Cuando abre «Mensajes»
    Entonces la fila de su conversación de docente dice la sección 903 y la del hilo dice «Carrera Ingeniería Inventada»
    Y abrir una no muestra los mensajes de la otra

  @spec028 @corte4 @US-402 @playwright
  Esquema del escenario: Las dos coordinaciones conversan en teléfono y en computadora
    Dado la API local con datos inventados a <ancho> px
    Cuando la coordinación de la carrera escribe, la del curso lo lee y responde
    Entonces cada una ve los dos mensajes y la página no se desplaza a lo ancho

    Ejemplos:
      | ancho |
      | 375   |
      | 1100  |
