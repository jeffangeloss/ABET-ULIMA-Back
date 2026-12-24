# language: es
#
# Escenarios de aceptación de US-385 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: El panel dice los mismos pasos que «Mi siguiente paso»
  Como profesor, quiero abrir mis avisos desde cualquier pantalla y llegar con un botón a donde se resuelve cada uno, para no perder tiempo buscando.

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Escenario: El panel y «Mi siguiente paso» nombran los mismos documentos en el mismo orden
    Dado una cuenta con el paso 1 de la 902 y el paso 3 de la 903 pendientes
    Cuando abre el panel de avisos
    Entonces el panel trae la 902 y la 903 en el orden de «Mi siguiente paso»
    Y cada aviso dice la línea del documento, qué falta y su curso con su sección

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Esquema del escenario: Cada aviso lleva a la pantalla donde se resuelve
    Dado un aviso del <paso>
    Cuando la cuenta pulsa su botón
    Entonces se abre <pantalla> y el panel se cierra

    Ejemplos:
      | paso                           | pantalla                                               |
      | paso 1 del R-17 de una sección | Subir export de la sección                             |
      | paso 2 del R-17 de una sección | Resultado de la carga en el primer indicador que falta |
      | paso 3 del R-17 de una sección | Resultado de la carga en «Guardar declaración»         |
      | paso 4 del R-17 de una sección | Resultado de la carga con la descarga a la vista       |
      | paso 3 del R-18 de un curso    | R-18 del curso                                         |

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Escenario: El aviso desaparece al resolverse
    Dado el aviso del paso 3 de la 903 en el panel
    Cuando el profesor declara el R-17 y vuelve a abrir el panel
    Entonces el panel ya no pide declarar la 903

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Esquema del escenario: El panel no trae lo que le toca a otra persona
    Dado la cuenta <cuenta> con <documento>
    Cuando abre el panel de avisos
    Entonces el panel no trae ese documento

    Ejemplos:
      | cuenta             | documento                                                |
      | coordinacion.curso | su R-18 en espera de los R-17 de otros profesores        |
      | direccion.amb      | el R-18 de un curso que no coordina listo para descargar |
      | profesor.902       | una sección sin plan de medición                         |

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Escenario: Sin pendientes el panel lo dice
    Dado una cuenta sin pendientes ni recordatorios
    Cuando abre el panel de avisos
    Entonces el panel dice «No tiene avisos.»

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Escenario: Una falla al leer los pasos se dice y se puede reintentar
    Dado la ruta 4 simulada que responde 500
    Cuando la cuenta abre el panel de avisos
    Entonces el panel dice «No pudimos cargar sus avisos.» con «Volver a cargar los avisos»
    Y no dice «No tiene avisos.»

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Escenario: El panel se maneja con el teclado
    Dado la campana con el foco
    Cuando la cuenta pulsa Intro y después Escape
    Entonces el panel se abre con el foco en su título y después se cierra
    Y el foco vuelve a la campana

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Escenario: La fecha y el recordatorio no cambian el orden, la marca ni el conteo de «Mi siguiente paso»
    Dado dos documentos pendientes, con un recordatorio del segundo y la fecha límite del registro
    Cuando la cuenta abre «Mi siguiente paso»
    Entonces los documentos salen en el mismo orden que sin la ruta 34
    Y la página trae una sola marca «Ahora», un solo botón principal y el mismo conteo en el menú

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Escenario: El cuarto pendiente recordado sale en el panel y no en «Mi siguiente paso»
    Dado cuatro documentos pendientes y un recordatorio sin leer del cuarto
    Cuando la cuenta abre «Mi siguiente paso» y después el panel
    Entonces la página trae los tres primeros y no anota la lectura del recordatorio
    Y el panel trae los cuatro en el mismo orden, con el recordatorio en el cuarto, y anota su lectura

  @spec028 @corte1 @US-385 @delegado_a_vitest
  Esquema del escenario: «Mi siguiente paso» se dibuja completa sin la ruta 34
    Dado la ruta 34 simulada que responde <estado>
    Cuando la cuenta abre «Mi siguiente paso»
    Entonces la página trae sus pasos sin fecha ni recordatorio y sin un mensaje de error

    Ejemplos:
      | estado |
      | 404    |
      | 500    |
