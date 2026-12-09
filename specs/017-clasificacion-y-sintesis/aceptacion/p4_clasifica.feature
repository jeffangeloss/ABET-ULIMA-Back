# language: es
#
# Escenarios de aceptación de US-148 y US-149 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). La
# pantalla P4 «Análisis por indicador» ofrece por campo un grupo de cuatro casillas con la ayuda de cada categoría, exige
# clasificar para declarar y muestra la declaración vigente con sus categorías y el aviso de una declaración sin
# clasificar.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - Todos los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas 13 a
#   16 de e2e/api_simulada.ts y tests/spec017/. Los de @playwright corren en el navegador contra la API local del Back
#   con la base desechable, nunca contra Preview ni Production.
# - Cada campo (causa y acción) de cada PI es un fieldset con un legend, y cada categoría es una casilla con su nombre
#   escrito y su ayuda enlazada con aria-describedby. Las insignias de la declaración llevan el nombre de la categoría
#   escrito, no solo un color.
# - Los textos entre «» son los de la pantalla y siguen marcados como propuesta hasta que pasen por ui-con-nombre,
#   ui-ux-pro-max y el MASTER.md del Front (T014).
# - «Guardar declaración» es el botón que llama a la ruta 16, y «completo» es la condición que lo habilita, que desde
#   esta spec exige al menos una categoría en la causa y en la acción de cada PI con registro.
# - El tipo Textos lleva también las listas de categorías, así que «Llevar el texto a la carga N», «Usar el texto guardado»
#   y «Conservar el texto de esta pantalla» las conservan con el texto.

Característica: P4 clasifica la causa y la acción
  Como profesor, quiero marcar las categorías junto a cada texto y leer qué incluye cada una, y como coordinación quiero
  ver las categorías de la declaración, para clasificar sin dudar y reconocer de un vistazo qué se repite entre secciones.

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: P4 muestra por campo un grupo de casillas con la ayuda de cada categoría
    Dado que la ruta 14 trae categorias con las cuatro categorías y el profesor abre P4 de la 410
    Cuando la pantalla pinta el PI 5.1
    Entonces la causa y la acción tienen cada una un grupo con su leyenda y cuatro casillas en el orden del catálogo
    Y cada casilla trae su nombre escrito y su ayuda enlazada con aria-describedby
    Y ninguna casilla viene marcada si la respuesta trae las listas vacías

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: Marcar casillas guarda las categorías con el texto en el mismo PUT
    Dado que el profesor marca «Alumnos» en la causa de 5.1 y «Metodología» y «Contenido» en su acción, y escribe los dos textos
    Cuando el guardado automático envía el borrador
    Entonces el cuerpo de la ruta 15 trae para 5.1 categorias_causa ["ALUMNOS"] y categorias_accion ["CONTENIDO", "METODOLOGIA"]
    Y el cuerpo no trae claves fuera del contrato

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: «Guardar declaración» queda deshabilitado hasta que cada PI tenga una categoría en la causa y en la acción
    Dado que el borrador trae causa y acción en 5.1, 5.2 y 5.3 y categorías en todos menos en la acción de 5.3
    Cuando el profesor mira el botón «Guardar declaración»
    Entonces el botón está deshabilitado y un texto dice qué indicador y qué campo falta clasificar
    Y al marcar una categoría en la acción de 5.3 el botón se habilita

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: El 422 de la ruta 16 muestra su detail
    Dado que el botón «Guardar declaración» está habilitado y la ruta 16 responde 422 con el mensaje de la clasificación
    Cuando el profesor pulsa «Guardar declaración»
    Entonces la pantalla muestra ese detail en un mensaje de error y conserva las casillas marcadas

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: Las categorías heredadas llegan marcadas
    Dado que la ruta 14 trae un borrador heredado con version 0, heredado_de y categorías en 5.1
    Cuando el profesor abre P4
    Entonces las casillas de 5.1 vienen marcadas y el aviso de herencia de la spec 005 sigue igual

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: Quien no edita la sección no ve casillas
    Dado que la ruta 14 responde puede_editar falso para la coordinación
    Cuando abre P4 de la 410
    Entonces ninguna casilla es editable y la pantalla muestra solo la declaración vigente

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: El 409 de otra pestaña conserva las categorías al elegir el texto guardado o el de la pantalla
    Dado que el borrador de 5.1 trae categorias_causa ["ALUMNOS"] en la pantalla y la ruta 15 responde 409 con un borrador guardado que trae categorias_causa ["CONTENIDO"]
    Cuando el profesor elige «Usar el texto guardado» y, en otra corrida, «Conservar el texto de esta pantalla»
    Entonces la primera elección deja marcada «Contenido» y la segunda deja marcada «Alumnos», cada una con su texto
    Y el siguiente guardado envía esas listas en el mismo PUT

  @spec017 @corte1 @US-148 @SC-020 @delegado_a_vitest
  Escenario: Llevar el texto a la carga N conserva las categorías marcadas
    Dado que el profesor marca «Alumnos» en la causa de 5.1 y la ruta 15 responde 409 porque otra pestaña publicó la carga N
    Cuando pulsa «Llevar el texto a la carga N»
    Entonces P4 de la carga N abre con el texto y con «Alumnos» marcada en la causa de 5.1, sin consultar la ruta 14

  @spec017 @corte1 @US-148 @SC-020 @playwright
  Escenario: A 375 px los grupos de casillas no desplazan la página a lo ancho
    Dado que el profesor abre P4 de la 410 en una ventana de 375 px con las cuatro categorías
    Cuando recorre las casillas con el teclado
    Entonces cada casilla recibe el foco en orden, con su nombre y su ayuda, y la página no se desplaza a lo ancho
    Y el contraste de cada texto llega a 4,5 a 1 y el de los bordes a 3 a 1, también con colores forzados

  @spec017 @corte1 @US-148 @SC-021 @delegado_a_vitest
  Escenario: Con un Back anterior sin categorías P4 queda como hoy
    Dado que la ruta 14 no trae la clave categorias
    Cuando el profesor abre P4
    Entonces no hay casillas y declarar se habilita con la condición de la spec 016

  @spec017 @corte1 @US-148 @SC-021 @delegado_a_vitest
  Escenario: Con un Back anterior el PUT no trae claves de categorías
    Dado que la ruta 14 no trae la clave categorias
    Cuando el profesor edita la causa de 5.1 y P4 guarda el borrador
    Entonces el cuerpo del PUT no trae categorias_causa ni categorias_accion, ni siquiera como arreglos vacíos
    Y la ruta 15 de ese Back no responde el 422 «El cuerpo trae claves que esta ruta no admite.»

  @spec017 @corte1 @US-148 @SC-021 @playwright
  Escenario: Los humos que declaran marcan una categoría en cada campo
    Dado que e2e/comun.ts define declararSiHaceFalta
    Cuando un humo existente declara la 410
    Entonces marca una categoría en la causa y en la acción de cada PI antes de declarar
    Y los humos de la spec 016 y de las specs anteriores siguen pasando, también con EXIGIR_CLASIFICACION igual a 1 en la API local

  @spec017 @corte1 @US-149 @SC-022 @delegado_a_vitest
  Escenario: La declaración vigente muestra las categorías con su nombre escrito
    Dado que la 410 tiene una declaración con categorias_causa ["ALUMNOS"] y categorias_accion ["CONTENIDO", "METODOLOGIA"] en 5.1
    Cuando el profesor asignado abre P4
    Entonces la causa de 5.1 muestra la insignia «Alumnos» y la acción muestra «Contenido» y «Metodología», con el nombre escrito

  @spec017 @corte1 @US-149 @SC-022 @delegado_a_vitest
  Escenario: La coordinación ve las insignias y ninguna casilla es editable
    Dado que la 410 tiene una declaración con categorias_causa ["ALUMNOS"] en 5.1
    Cuando "direccion.amb@example.invalid" abre P4 de la 410 en solo lectura
    Entonces la causa de 5.1 muestra la insignia «Alumnos» y no hay casillas ni botón «Guardar declaración»

  @spec017 @corte1 @US-149 @SC-022 @delegado_a_vitest
  Escenario: P4 avisa que la declaración vigente no está clasificada
    Dado que la 410 tiene una declaración vigente con categorias_causa y categorias_accion vacías
    Cuando el profesor asignado abre P4
    Entonces ve el aviso «Su declaración no tiene clasificación. Clasifique y declare de nuevo.»
    Y cada PI de la declaración vigente muestra «Sin clasificar»

  @spec017 @corte1 @US-149 @SC-022 @delegado_a_vitest
  Escenario: La coordinación ve «Sin clasificar» sin el aviso dirigido al profesor
    Dado que la 410 tiene una declaración vigente sin clasificar
    Cuando "direccion.amb@example.invalid" abre P4 de la 410
    Entonces cada PI muestra «Sin clasificar» y la pantalla no trae el aviso «Clasifique y declare de nuevo.»
