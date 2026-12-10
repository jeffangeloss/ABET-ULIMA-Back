# language: es
#
# Escenarios de aceptación de US-243 y US-244 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta). «Análisis
# por indicador» muestra en edición una pestaña por PI, con el patrón de pestañas de WAI-ARIA APG, y cada pestaña dice
# si a su PI le falta algo con la misma regla que habilita «Guardar declaración».
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas 13, 14 y
#   15, y los que llevan @playwright los prueba Playwright en e2e/ del Front con la API simulada.
# - La respuesta simulada de seis PI es la de tabla_sola.feature, con 4.1 a 4.3 y 5.1 a 5.3 en ese orden, el catálogo
#   de categorías de la ruta 14 y el tope por campo de la ruta 14 para seis PI.
# - El nombre de una pestaña empieza con el código del PI y sigue con su estado, por ejemplo «4.2 Pendiente».
# - «Elegir una pestaña sin mover el foco» se prueba con fireEvent.click, que no saca el foco del campo, porque Safari y
#   Firefox de macOS no enfocan un botón con el clic.

Característica: El análisis muestra una pestaña por PI que dice si le falta algo
  Como profesor, quiero escribir el análisis de un PI a la vez, en una pestaña por PI que dice si le falta algo, para no
  desplazar la página entre seis bloques largos y saber qué me falta antes de declarar.

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Con seis PI el análisis abre en la pestaña del primero
    Dado la respuesta simulada de seis PI publicada, sin borrador
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces «Análisis por indicador» tiene la lista de pestañas «Indicadores de Desempeño (PI) del análisis» con seis pestañas, de 4.1 a 5.3, en ese orden
    Y la pestaña de 4.1 está elegida, su panel se ve y los otros cinco paneles están ocultos
    Y cada pestaña controla su panel, y cada panel se nombra con el código de su PI, sin el estado

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Elegir otra pestaña muestra su panel y conserva lo escrito en la anterior
    Dado la respuesta simulada de seis PI publicada, sin borrador
    Cuando el profesor escribe «Texto de prueba de 4.1» en la causa de 4.1, elige la pestaña de 4.3 y vuelve a la de 4.1
    Entonces al elegir 4.3 se ve su panel y se oculta el de 4.1
    Y al volver, la causa de 4.1 dice «Texto de prueba de 4.1» y sus casillas siguen como estaban

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Con un solo PI el análisis no muestra pestañas
    Dado el docente701@example.invalid con la 701 de 5643 publicada en la API simulada, que mide solo 6.1
    Cuando abre «Resultado de la carga» de esa carga
    Entonces «Análisis por indicador» no tiene lista de pestañas
    Y el panel de 6.1 se ve con su título, su descripción, sus cifras y sus campos

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Las flechas, Inicio y Fin recorren las pestañas y solo la elegida entra en el orden del tabulador
    Dado la respuesta simulada de seis PI publicada, con el foco en la pestaña de 4.1
    Cuando el profesor pulsa la flecha derecha, después Fin, después Inicio y después la flecha izquierda
    Entonces la pestaña elegida y enfocada pasa a 4.2, a 5.3, a 4.1 y a 5.3, en ese orden
    Y en cada momento solo la pestaña elegida tiene tabIndex 0 y las demás tienen tabIndex -1

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: El panel de un PI sin registro recibe el foco con el tabulador
    Dado la respuesta simulada de seis PI con 4.3 sin calificaciones
    Cuando el profesor elige la pestaña de 4.3 y pulsa el tabulador
    Entonces el foco pasa al panel de 4.3, que no tiene campos

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Elegir otra pestaña guarda lo escrito sin esperar la pausa
    Dado la respuesta simulada de seis PI publicada, sin borrador
    Cuando el profesor escribe «Causa de 4.1» en la causa de 4.1 y elige la pestaña de 4.2 sin mover el foco, antes de 2,5 s
    Entonces sale un solo PUT a /api/cargas/{carga_id}/mejora/borrador con «Causa de 4.1» en la causa de 4.1

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Sin cambios pendientes, elegir otra pestaña no envía nada
    Dado la respuesta simulada de seis PI publicada, con un borrador guardado y sin cambios en la pantalla
    Cuando el profesor elige las pestañas de 4.2, 4.3 y 4.1
    Entonces no sale ningún PUT a /api/cargas/{carga_id}/mejora/borrador

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Los avisos, lo que falta y «Guardar declaración» se ven con cualquier pestaña
    Dado la respuesta simulada de seis PI publicada, con la pestaña de 5.2 elegida
    Cuando el PUT del borrador responde 409 porque otra pestaña del navegador guardó una versión nueva
    Entonces el aviso del conflicto y «Usar el texto guardado» se ven sobre la lista de pestañas
    Y al pulsar «Usar el texto guardado» cambia también la causa del panel oculto de 4.1
    Y el texto de lo que falta clasificar y «Guardar declaración» se ven debajo de los paneles, con cualquier pestaña elegida

  @spec021 @corte1 @US-243 @delegado_a_vitest
  Escenario: Un campo sobre el tope no corre las pestañas al elegir otra
    Dado la respuesta simulada de seis PI publicada, con la causa de 4.1 un carácter sobre el tope
    Cuando el profesor pulsa la pestaña de 4.2 con el mouse
    Entonces la pestaña de 4.2 queda elegida
    Y no aparece ningún aviso nuevo encima de la lista de pestañas, y la pestaña de 4.1 dice «4.1 Muy largo»

  @spec021 @corte1 @US-243 @playwright
  Escenario: A 375 px las pestañas bajan de renglón sin desplazar la página y miden 44 px de alto
    Dado la API simulada con la respuesta de seis PI
    Cuando el profesor abre «Resultado de la carga» de esa carga a 375 px de ancho y escribe en la causa y la acción de 4.1 hasta completar el PI
    Entonces la página no se desplaza a lo ancho
    Y cada pestaña mide 44 px de alto o más
    Y ninguna pestaña cambia de posición cuando el estado de 4.1 pasa de «Pendiente» a «Completo»

  @spec021 @corte1 @US-243 @playwright
  Escenario: Los humos que declaran eligen la pestaña de cada PI
    Dado los humos humo.spec.ts, humo_ambiental.spec.ts y humo_zip.spec.ts, que declaran una carga con varios PI
    Cuando eligen la pestaña de cada PI antes de marcar sus casillas y escribir su causa y su acción
    Entonces cada pestaña dice «Completo» antes de pulsar «Guardar declaración»
    Y la declaración sale con todos los PI de la carga

  @spec021 @corte1 @US-244 @delegado_a_vitest
  Esquema del escenario: Cada pestaña dice el estado de su PI
    Dado la respuesta simulada de seis PI publicada, con el catálogo de categorías de la ruta 14
    Cuando el profesor deja 4.2 con <condicion>
    Entonces la pestaña de 4.2 se llama «4.2 <estado>»

    Ejemplos:
      | condicion                                                                      | estado    |
      | la causa y la acción escritas, dentro del tope, y una categoría en cada lista  | Completo  |
      | la causa escrita, una categoría en cada lista y la acción vacía                | Pendiente |
      | la causa y la acción escritas, dentro del tope, y la causa sin categoría       | Pendiente |
      | la causa con un carácter más que el tope                                       | Muy largo |
      | sin calificaciones, sin registro                                               | Sin dato  |

  @spec021 @corte1 @US-244 @delegado_a_vitest
  Escenario: Sin catálogo de categorías basta el texto dentro del tope
    Dado la respuesta simulada de seis PI publicada, con la ruta 14 de un Back anterior sin categorías
    Cuando el profesor escribe la causa y la acción de 4.1 dentro del tope
    Entonces la pestaña de 4.1 se llama «4.1 Completo»

  @spec021 @corte1 @US-244 @delegado_a_vitest
  Escenario: Las pestañas dicen «Completo» si y solo si «Guardar declaración» está habilitado
    Dado la respuesta simulada de seis PI publicada, sin borrador
    Cuando el profesor completa los seis PI, deja después la acción de 5.1 vacía y la vuelve a escribir con un carácter más que el tope
    Entonces con los seis PI completos las seis pestañas dicen «Completo» y «Guardar declaración» está habilitado
    Y con la acción de 5.1 vacía la pestaña dice «5.1 Pendiente» y «Guardar declaración» está deshabilitado
    Y con la acción de 5.1 sobre el tope la pestaña dice «5.1 Muy largo» y «Guardar declaración» está deshabilitado

  @spec021 @corte1 @US-244 @delegado_a_vitest
  Escenario: El estado se lee en el nombre de la pestaña y no solo en un color
    Dado la respuesta simulada de seis PI publicada, sin borrador
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces el nombre accesible de cada pestaña con registro termina en «Pendiente»
    Y la pestaña elegida se distingue por su subrayado, también con colores forzados, y no solo por su color
