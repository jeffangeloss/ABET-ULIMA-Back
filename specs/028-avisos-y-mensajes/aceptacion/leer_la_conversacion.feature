# language: es
#
# Escenarios de aceptación de US-392 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 2.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: Solo sus dos partes leen una conversación
  Como profesor, quiero que lo que converso con la coordinación de mi curso lo leamos solo nosotros, para escribir con confianza.

  Antecedentes:
    Dado el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso
    Y una conversación del curso con profesor.902 que tiene dos mensajes inventados

  @spec028 @corte2 @US-392
  Esquema del escenario: Cada parte lee los mismos mensajes en orden
    Cuando <cuenta> pide la ruta 40 de la conversación con profesor.902
    Entonces la respuesta trae los dos mensajes en orden y dice de qué lado es cada uno

    Ejemplos:
      | cuenta             |
      | profesor.902       |
      | coordinacion.curso |

  @spec028 @corte2 @US-392
  Esquema del escenario: Nadie más lee la conversación
    Cuando <cuenta> pide la ruta 40 de la conversación con profesor.902
    Entonces la ruta 40 responde <estado>
    Y la respuesta no dice si la conversación existe

    Ejemplos:
      | cuenta                    | estado |
      | nadie con sesión          | 401    |
      | profesor.901              | 403    |
      | profesor.903              | 403    |
      | direccion.amb             | 403    |
      | la coordinación de 999002 | 403    |

  @spec028 @corte2 @US-392
  Esquema del escenario: Una conversación ajena y una que no existe responden lo mismo
    Cuando profesor.901 pide la conversación de <parte>
    Entonces la ruta 40 responde 403 con «La conversación no está a su cargo.»

    Ejemplos:
      | parte                            |
      | profesor.902                     |
      | una cuenta que no existe         |
      | una cuenta que no dicta el curso |
      | una cuenta retirada sin mensajes |

  @spec028 @corte2 @US-392
  Escenario: El Director que dicta una sección lee solo su propia conversación
    Dado direccion.amb como docente de la 903
    Cuando direccion.amb pide la ruta 39
    Entonces la lista trae solo su conversación, del lado del profesor
    Y la ruta 40 de la conversación con profesor.902 le responde 403

  @spec028 @corte2 @US-392
  Escenario: La coordinación que dicta en su curso no conversa consigo misma
    Dado coordinacion.curso como docente de la 902
    Cuando pide la ruta 39
    Entonces la lista no trae una conversación consigo misma

  @spec028 @corte2 @US-392
  Escenario: La lista de la coordinación trae a cada docente de su curso una vez
    Dado profesor.903 como docente también de la 901
    Cuando coordinacion.curso pide la ruta 39
    Entonces profesor.903 sale una sola vez con sus secciones 901 y 903
    Y la lista trae también a quien todavía no tiene mensajes

  @spec028 @corte2 @US-392
  Escenario: La lista nombra al docente solo ante la coordinación y nunca con su correo
    Dado profesor.902 con nombre y profesor.903 sin nombre
    Cuando coordinacion.curso pide la ruta 39
    Entonces trae el nombre inventado de profesor.902 y null en el de profesor.903
    Y ninguna respuesta trae correos, y al profesor no se le da el nombre de la coordinación

  @spec028 @corte2 @US-392
  Esquema del escenario: Una pareja sin mensajes abre una conversación vacía
    Dado profesor.901 sin mensajes con la coordinación
    Cuando <cuenta> pide la ruta 40 de esa conversación
    Entonces la ruta 40 responde 200 sin mensajes y la base no crea ninguna conversación

    Ejemplos:
      | cuenta             |
      | profesor.901       |
      | coordinacion.curso |

  @spec028 @corte2 @US-392
  Escenario: Los mensajes llegan de 50 en 50
    Dado una conversación con 120 mensajes inventados
    Cuando profesor.902 pide la ruta 40 y después dos veces los anteriores
    Entonces recibe 50, 50 y 20 mensajes, sin repetir ni saltar ninguno
    Y solo la última respuesta dice que no hay más

  @spec028 @corte2 @US-392
  Escenario: Una fila docente fuera del alcance de la coordinación no abre conversaciones
    Dado una cuenta COORDINADOR de otro curso con una fila de docente en la 902
    Cuando esa cuenta pide las rutas 39 y 40 del curso 999001
    Entonces la lista no trae el curso y la ruta 40 responde 403

  @spec028 @corte2 @US-392
  Esquema del escenario: Ninguna ruta del chat dice al docente quién es la coordinación
    Dado coordinacion.curso con un nombre inventado y un mensaje suyo sin leer
    Cuando profesor.902 pide la ruta <ruta>
    Entonces la respuesta no trae el nombre, el correo ni el identificador de cuenta de la coordinación

    Ejemplos:
      | ruta |
      | 34   |
      | 39   |
      | 40   |
      | 41   |
