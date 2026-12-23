# language: es
#
# Escenarios de aceptación de US-384 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: La campana con su contador en la cabecera
  Como cuenta con sesión, quiero ver en la cabecera cuántas novedades tengo, para enterarme sin buscar en cada pantalla.

  @spec028 @corte1 @US-384 @delegado_a_vitest
  Esquema del escenario: La campana está en cada pantalla con sesión
    Dado la sesión de <cuenta> con la API simulada
    Cuando abre <pantalla>
    Entonces la cabecera trae un solo botón de nombre accesible que empieza con «Avisos»

    Ejemplos:
      | cuenta             | pantalla              |
      | profesor.902       | Mi siguiente paso     |
      | profesor.902       | Mis secciones         |
      | coordinacion.curso | Avance del registro   |
      | direccion.amb      | Resumen de la carrera |

  @spec028 @corte1 @US-384 @delegado_a_vitest
  Esquema del escenario: Sin sesión no hay campana ni se pide la ruta 34
    Dado un navegador sin sesión
    Cuando abre <pantalla>
    Entonces la pantalla no trae la campana
    Y no sale ninguna petición a la ruta 34

    Ejemplos:
      | pantalla                   |
      | el ingreso                 |
      | la activación de la cuenta |

  @spec028 @corte1 @US-384 @delegado_a_vitest
  Escenario: El contador cuenta los recordatorios sin leer y no repite el conteo del menú
    Dado una cuenta con 3 documentos pendientes y 1 recordatorio sin leer
    Cuando carga la cabecera
    Entonces la campana dice 1 y su nombre accesible es «Avisos, 1 sin leer»
    Y «Mi siguiente paso» del menú sigue diciendo 3

  @spec028 @corte1 @US-384 @delegado_a_vitest
  Escenario: Sin novedades la campana no lleva número
    Dado una cuenta con 3 documentos pendientes y ningún recordatorio sin leer
    Cuando carga la cabecera
    Entonces la campana no muestra número y su nombre accesible es «Avisos»

  @spec028 @corte1 @US-384 @delegado_a_vitest
  Esquema del escenario: Una falla de la ruta 34 no tapa la pantalla ni inventa un cero
    Dado la ruta 34 simulada que responde <estado>
    Cuando la cuenta abre «Mis secciones»
    Entonces la campana no muestra número y la pantalla se dibuja completa
    Y la cabecera no muestra un mensaje de error

    Ejemplos:
      | estado |
      | 404    |
      | 500    |

  @spec028 @corte1 @US-384 @delegado_a_vitest
  Escenario: La ruta 34 se pide al llegar, al volver a la pestaña y al abrir el panel, y no por reloj
    Dado la cabecera ya cargada con el reloj simulado
    Cuando pasan 30 minutos sin actividad
    Entonces la ruta 34 se pidió 1 vez
    Y se pide otra vez al volver a ver la pestaña, al abrir el panel y después de declarar un R-17

  @spec028 @corte1 @US-384 @playwright
  Esquema del escenario: La cabecera con la campana no se desborda
    Dado la cuenta con más entradas en el menú sobre la API local con datos inventados
    Cuando abre «Mi siguiente paso» a <ancho> px
    Entonces la página no se desplaza a lo ancho
    Y la campana mide al menos 44 px por lado y se alcanza con el teclado

    Ejemplos:
      | ancho |
      | 375   |
      | 1100  |

  @spec028 @corte1 @US-384 @delegado_a_vitest
  Escenario: La respuesta tardía de otra sesión se descarta
    Dado una petición a la ruta 34 de profesor.902 que todavía no responde
    Cuando profesor.902 cierra la sesión, ingresa profesor.901 y después llega esa respuesta
    Entonces la campana de profesor.901 no cuenta los recordatorios de profesor.902
