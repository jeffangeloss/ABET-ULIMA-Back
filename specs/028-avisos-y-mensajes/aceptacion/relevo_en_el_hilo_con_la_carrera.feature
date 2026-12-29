# language: es
#
# Escenarios de aceptación de US-404 de la spec 028-avisos-y-mensajes (épica EP-28), enmienda del 2026-12-29 (ABET-23), entrega 4.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados. El curso 999001 está en el plan
# vigente de la carrera AMB, que coordina direccion.amb. Ningún paso se ejecuta antes de su tarea (T1007 a T1012).

Característica: Quién hereda el hilo con la carrera y de qué lado escribe cada cuenta
  Como coordinación nueva del curso o de la carrera, quiero encontrar lo conversado y escribir de un solo lado, para que nadie converse consigo mismo.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 en el plan vigente de la carrera AMB, con su coordinación coordinacion.curso
    Y direccion.amb con la fila de la carrera AMB y un hilo del curso con la carrera que tiene dos mensajes inventados

  @spec028 @corte4 @US-404
  Esquema del escenario: Quien recibe la asignación hereda el hilo con la carrera como leído
    Dado otra cuenta que recibe la fila <fila> en lugar de <anterior>
    Cuando la cuenta nueva pide las rutas 34 y 40 y <anterior> pide la ruta 40
    Entonces la cuenta nueva lee los dos mensajes con sin_leer_con_la_carrera en 0
    Y <anterior> recibe 403

    Ejemplos:
      | fila              | anterior           |
      | del curso 999001  | coordinacion.curso |
      | de la carrera AMB | direccion.amb      |

  @spec028 @corte4 @US-404
  Escenario: Quien coordina el curso y su carrera escribe del lado del curso en el suyo
    Dado coordinacion.curso también con la fila de la carrera AMB
    Cuando envía un mensaje al hilo del curso 999001 con carrera AMB
    Entonces la ruta 41 responde 201 con el lado COORDINACION
    Y la ruta 39 le trae ese hilo una sola vez

  @spec028 @corte4 @US-404
  Escenario: Quien coordina un curso y la carrera escribe del lado de la carrera en los demás
    Dado el curso 999002 en el plan vigente de la carrera AMB con su propia coordinación
    Y coordinacion.curso también con la fila de la carrera AMB
    Cuando coordinacion.curso envía un mensaje al hilo del curso 999002 con carrera AMB
    Entonces la ruta 41 responde 201 con el lado CARRERA

  @spec028 @corte4 @US-404
  Esquema del escenario: Sin otra cuenta activa del otro lado el hilo con la carrera no existe
    Dado el curso 999001 sin mensajes con la carrera y <situacion>
    Cuando <cuenta> pide las rutas 39, 40, 41 y 42 de ese hilo
    Entonces con_la_carrera no lo trae y las otras tres responden 403

    Ejemplos:
      | situacion                                                      | cuenta             |
      | coordinacion.curso como única cuenta con la fila de la carrera | coordinacion.curso |
      | direccion.amb dada de baja                                     | coordinacion.curso |
      | el curso sin una cuenta de coordinación activa                 | direccion.amb      |

  @spec028 @corte4 @US-404
  Esquema del escenario: Un hilo con mensajes que pierde a la otra parte queda de solo lectura
    Dado el hilo con sus dos mensajes y <situacion>
    Cuando <cuenta> lo lee y después envía un mensaje
    Entonces la ruta 40 responde 200 con puede_escribir falso y la ruta 41 responde 409 con «<detalle>»

    Ejemplos:
      | situacion                                      | cuenta             | detalle                                         |
      | direccion.amb dada de baja                     | coordinacion.curso | La carrera no tiene otra coordinación activa.   |
      | el curso sin una cuenta de coordinación activa | direccion.amb      | El curso no tiene coordinación en este periodo. |

  @spec028 @corte4 @US-404
  Escenario: Un curso que sale del plan vigente cierra su hilo con la carrera
    Dado el curso 999001 que deja de estar en el plan vigente de la carrera AMB
    Cuando coordinacion.curso y direccion.amb piden la ruta 40 de su hilo
    Entonces las dos reciben 403 y la base conserva los dos mensajes
