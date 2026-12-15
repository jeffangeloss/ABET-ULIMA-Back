# language: es
#
# Escenarios de aceptación de US-282, US-283, US-284 y US-285 de la spec 022-r18-oficial (épica EP-22, propuesta). En un curso de
# varias secciones con todos los R-17 listos, P12 «R-18 del curso» muestra lo que declaró cada sección con sus categorías y sus
# conteos, deja a la coordinación del curso escribir la causa y la acción de cada PI con guardado automático, declarar el
# análisis del curso y enterarse de que quedó desactualizado. Los estados de pendientes, el curso de una sección y la descarga
# están en p12_entrada_y_estados.feature, y el recorrido de punta a punta, en humo_r18_oficial.feature.
#
# Enmienda del 2026-12-11 (J-173, K6). Este archivo decía que el análisis del curso «no se clasifica» y que el formulario «no lleva
# grupos de casillas». Jefferson pidió el 2026-12-11: «la petición era que se genere en base a la nueva plantilla que nos pasó la
# profesora claudia, nos faltaba además poder escribir y ver en base a los comentarios de los profesores del curso, y cómo coordinador
# del curso, este ya podría simplemente comentar de forma más macro, pero con la misma especificación que lo hizo el profesor.» Por
# eso el formulario de P12 trae, por PI, las casillas «Categorías de la causa» y «Categorías de la acción» de P4
# (src/componentes/AnalisisPorIndicador.tsx:186-250, extraídas a src/componentes/analisis/ para que P4 y P12 usen el mismo
# componente), el PUT de la ruta 30 lleva categorias_causa y categorias_accion, y la pestaña de un PI queda «Pendiente» mientras falte
# una categoría, con la misma regla de P4. La ruta 29 trae las listas del borrador y de la declaración (K4). Los escenarios que
# decían «sin categorías» se enmiendan y los tres últimos de este bloque son nuevos. La historia no se borra.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, el periodo 2026-2, la carrera AMB
# (Ingeniería Ambiental), el curso 999001 «Curso de prueba de varias secciones» y el PI 5.1 con meta de 80,0 %. La ruta 29 trae
# los datos de este curso con estas cifras.
# - Sección 901. Niveles 1 y 2 = 7, niveles 3 y 4 = 36, calificados 43, 36 de 43 = 83,7 %.
# - Sección 902. Niveles 1 y 2 = 5, niveles 3 y 4 = 25, calificados 30, 25 de 30 = 83,3 %.
# - Sección 903. Niveles 1 y 2 = 10, niveles 3 y 4 = 17, calificados 27, 17 de 27 = 63,0 %.
# - Curso. 36 + 25 + 17 = 78 logrados de 43 + 30 + 27 = 100 calificados, 78 de 100 = 78,0 %, debajo de la meta, así que el PI 5.1 del
#   curso es «Oportunidad de mejora» (la meta se compara con resultados.en_meta, abet_carga/resultados.py:57-61).
# - Declaraciones de los R-17, con las categorías en el orden del catálogo (abet_carga/categorias.py:28-49, que da Contenido,
#   Metodología, Alumnos y Articulación curricular). 901 declara Buena práctica con causa «Las prácticas guiadas se hicieron
#   cada semana.» en [Metodología] y acción «Mantener las prácticas guiadas.» en [Contenido, Metodología]. 902 declara Buena
#   práctica con causa «Los alumnos asistieron a casi todas las clases.» en [Alumnos] y acción «Compartir la rúbrica con las otras
#   secciones.» en [Metodología]. 903 declara Oportunidad de mejora con causa «El tema se dictó con dos semanas de retraso y
#   varios alumnos llegaron sin la base previa.» en [Contenido, Alumnos] y acción «Adelantar el tema y repasar la base en la
#   primera semana.» en [Contenido].
# - Cuentas. coordinacion.curso@example.invalid (COORDINADOR con fila de asignatura 999001) y direccion.amb@example.invalid
#   (COORDINADOR con fila de carrera AMB, la carrera de las cargas del curso, que desde J-191 del 2026-12-15 lo ve y no lo escribe). direccion.ind@example.invalid es COORDINADOR
#   con fila de carrera IND, cuyo plan de estudios también trae 999001 aunque las cargas son de AMB,
#   y ve el curso solo en lectura. Las horas de Lima son las de UTC menos cinco horas.
#
# Vocabulario de los pasos.
# - El R-17 y el R-18 son los reportes de medición de los indicadores de desempeño (performance indicators, PI) de una sección y
#   de una asignatura. «Análisis del curso» es la causa y la acción de cada PI que escribe la coordinación del curso, con las mismas
#   cuatro categorías que el R-17 (enmienda del 2026-12-11, J-173). La ayuda muestra las categorías y los conteos de lo que declaró cada sección (pedido del 2026-12-08,
#   «la capacidad de sintetizar (con ayuda por la clasificación)»). «R-17 listo» es la forma de pantalla del R-17 completo.
# - La ruta 29 es GET /api/r18?periodo=&asignatura= y trae el estado del curso, las cifras por PI, lo declarado por cada
#   sección, el borrador, la declaración vigente, `puede_editar` y `desactualizada`. La ruta 30 es PUT /api/r18/borrador y la 31
#   es POST /api/r18/declaracion, las dos con ?periodo=&asignatura= y periodo obligatorio (decisión 3). Ninguna de las tres ni
#   P12 existen todavía, y su forma sale de notas_spec022/decisiones_lider.md.
# - Todos los escenarios llevan @delegado_a_vitest. Los prueba Vitest en el Front con la API simulada (tests/spec022/). Los cuerpos
#   de las rutas 30 y 31 se comprueban en la lista de llamadas de la API simulada, y las filas de la base las prueban los
#   escenarios del Back.
# - Se reutilizan los textos de P4 con su archivo y su línea. «Guardando…», «Borrador guardado a las …», «No se pudo guardar el
#   borrador. Su texto sigue en pantalla.», «Cada campo admite hasta 800 caracteres.», «Tiene cambios sin declarar…» y «No escriba
#   nombres, códigos ni correos de estudiantes.» salen de src/servicios/mejora.ts:12-20. Los rótulos «Causa probable»,
#   «Acción de mejora», «Causa del logro» y «Buena práctica que conviene mantener o compartir» salen de src/servicios/mejora.ts:60-63.
#   «Guardar declaración» sale de src/componentes/AnalisisPorIndicador.tsx:683, y los textos del 409 de otra pestaña, de
#   :595-600. Los detail del Back salen de app/rutas/mejora.py:64-75.
# - Textos nuevos de P12, sin maestro en el repo, que pasan por specs/020-textos-sin-ia/textos.md antes de construirse. El aviso
#   de análisis desactualizado, la versión «R-18» del aviso de cambios sin declarar, los rótulos del conteo («Total» y los
#   encabezados) y los títulos de la ayuda. Aquí se escriben como propuesta.
# - P12 no muestra el nombre de ninguna persona. «Declarado el …» lleva solo la fecha y la hora de Lima con el formato de
#   horaDeLima (src/servicios/formato.ts:14-19) y no dice quién declaró (J-174). La fecha de P12 es «dd/mm/aaaa hh:mm».
#
# Reglas de design-system/abet-ulima/MASTER.md que estos escenarios respetan.
# - El formulario del curso lleva los grupos de casillas y la ayuda desplegable de categorías de P4 (enmienda del 2026-12-11; antes
#   decía que no, porque el análisis del curso no se clasificaba). Las categorías de la ayuda son insignias de texto con su nombre escrito y nunca un color solo (MASTER.md,
#   «Insignia de categoría»; src/componentes/AnalisisPorIndicador.tsx:116-120).
# - La región de guardado existe desde el primer dibujo con el alto de una línea (min-h-5, src/componentes/AnalisisPorIndicador.tsx:585)
#   y el texto de lo que se está haciendo va en una región role="status" o aria-live.
# - Lo que falta para declarar no se pinta como error antes de que la persona lo intente (MASTER.md, sección «Lo que no se hace»).
# - Los avisos son Mensaje, con role="status" y su texto, y los errores con role="alert" (src/componentes/Mensaje.tsx:12-22).
# - Se conserva la lista de chequeo del MASTER.md para toda pantalla nueva, con 375 px sin desplazamiento horizontal y contraste.
#   El recorrido de ancho de P12 está en humo_r18_oficial.feature.
#
# Conflictos y supuestos que ningún maestro del repo resuelve.
# - La ruta 29 trae el «Plan de acción» de cada PI, pero decisiones_lider.md no lo asigna a una historia de pantalla. Su texto
#   literal de la plantilla trae dos puntos (D-112) y MASTER.md marca los dos puntos que explican (T01). P12 no lo muestra
#   (AD-352) y solo lo lleva el libro.
# - La pantalla de una coordinación que ve el curso sin poder escribirlo (puede_editar falso) lo dice con el texto que fijó el líder
#   el 2026-12-10 (propuesta), y no tiene campos ni botones de escritura.
# - El aviso de análisis desactualizado no nombra la causa (una sección, la meta, un PI nuevo), porque la ruta 29 trae un solo
#   campo `desactualizada`.
# - Con la 021 y so-y-competencias ya en develop, P12 adopta las pestañas por PI de la 021 (J-176). Los escenarios hablan del
#   bloque del PI 5.1 y valen con o sin pestañas.

Característica: Ayuda, escritura, declaración y vigencia del análisis del curso en P12
  Como coordinación de un curso de varias secciones, quiero ver lo que declaró cada sección, escribir y declarar el análisis del
  curso y saber cuándo quedó viejo, para entregar un R-18 oficial con un análisis cerrado.

  # US-282. La ayuda reemplaza a «Síntesis por PI» del R-18 propuesto. Los conteos siguen BR-R18-12 (specs/features/r18/r18.spec.md,
  # sección BR-R18-12). Un texto cuenta una vez en cada categoría que marca, y los conteos separan el tipo que declaró cada
  # sección y no el tipo del curso.
  # 36 de 43 = 83,7 %, 25 de 30 = 83,3 %, 17 de 27 = 63,0 %
  @spec022 @corte1 @US-282 @delegado_a_vitest
  Escenario: Cada sección aparece con su logro, su tipo, sus textos y sus categorías en el PI 5.1
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae las secciones 901, 902 y 903 con el R-17 listo y las declaraciones de los datos compartidos
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve en el PI 5.1 tres filas, una por sección, en el orden 901, 902 y 903
    Y la fila de 901 dice «83,7 %» y «Buena práctica», la causa con la insignia «Metodología» y la acción con las insignias «Contenido» y «Metodología»
    Y la fila de 902 dice «83,3 %» y «Buena práctica», la causa con la insignia «Alumnos» y la acción con «Metodología»
    Y la fila de 903 dice «63,0 %» y «Oportunidad de mejora», la causa con «Contenido» y «Alumnos» y la acción con «Contenido»
    Y cada fila trae el texto de la causa y de la acción que declaró la sección
    Y no ve nombres ni correos de profesores

  # Conteo de causas. Contenido, 903 en oportunidades. Metodología, 901 en buenas prácticas. Alumnos, 902 en buenas prácticas y 903 en
  # oportunidades. Conteo de acciones. Contenido, 901 en buenas prácticas y 903 en oportunidades. Metodología, 901 y 902 en buenas
  # prácticas. 1 + 1 = 2 de Contenido y 2 de Metodología en las acciones, que suman 4 sobre 3 textos, porque un texto con dos
  # categorías cuenta una vez en cada una (J-118).
  @spec022 @corte1 @US-282 @delegado_a_vitest
  Esquema del escenario: Los conteos separan causas y acciones, y buenas prácticas y oportunidades de mejora
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae las secciones 901, 902 y 903 con el R-17 listo y las declaraciones de los datos compartidos
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces la fila «<categoria>» del conteo de <campo> del PI 5.1 dice <buenas> bajo «Buena práctica», <oportunidades> bajo «Oportunidad de mejora» y <total> bajo «Total»

    Ejemplos:
      | campo    | categoria               | buenas | oportunidades | total |
      | causas   | Contenido               | 0      | 1             | 1     |
      | causas   | Metodología             | 1      | 0             | 1     |
      | causas   | Alumnos                 | 1      | 1             | 2     |
      | causas   | Articulación curricular | 0      | 0             | 0     |
      | acciones | Contenido               | 1      | 1             | 2     |
      | acciones | Metodología             | 2      | 0             | 2     |
      | acciones | Alumnos                 | 0      | 0             | 0     |
      | acciones | Articulación curricular | 0      | 0             | 0     |

  # Sin la medición de 902 el curso queda en 36 + 17 = 53 logrados de 43 + 27 = 70 calificados, 53 de 70 = 75,7 %. El escenario no
  # afirma el 78,0 %, porque cambia el dato (BR-MEJORA-04, un PI sin calificados no lleva fila).
  @spec022 @corte1 @US-282 @delegado_a_vitest
  Escenario: Una sección sin calificados en el PI no aparece en su ayuda ni suma en sus conteos
    Dado que la ruta 29 simulada de 999001 trae la sección 902 sin ninguna medición CALIFICADO del PI 5.1
    Y que las secciones 901 y 903 conservan sus declaraciones de los datos compartidos
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve en el PI 5.1 dos filas, de 901 y de 903
    Y no ve la sección 902 en la ayuda del PI 5.1
    Y la fila «Alumnos» del conteo de causas dice 0 bajo «Buena práctica», 1 bajo «Oportunidad de mejora» y 1 bajo «Total»

  # BR-R18-12. Una declaración con las dos listas vacías (anterior a V1_17 o hecha con la exigencia apagada) cuenta en «Sin
  # clasificar» de su tipo y campo y no en las cuatro categorías.
  @spec022 @corte1 @US-282 @delegado_a_vitest
  Escenario: Una declaración sin categorías se lee con «Sin clasificar» y cuenta aparte
    Dado que la ruta 29 simulada de 999001 trae la declaración de 903 con las dos listas de categorías vacías
    Y que 901 y 902 conservan sus declaraciones de los datos compartidos
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces la fila de 903 dice «Sin clasificar» como única insignia
    Y la fila «Sin clasificar» del conteo de causas dice 0 bajo «Buena práctica», 1 bajo «Oportunidad de mejora» y 1 bajo «Total»
    Y la fila «Contenido» del conteo de causas dice 0 bajo «Oportunidad de mejora»

  # Precedente de tolerancia a un Back anterior, que no manda una clave que el Front conoce (src/componentes/AnalisisPorIndicador.tsx:94-95).
  @spec022 @corte1 @US-282 @delegado_a_vitest
  Escenario: Sin el catálogo de categorías la ayuda muestra los textos sin insignias ni conteos
    Dado que la ruta 29 simulada de 999001 del 2026-2 responde 200 sin la clave "categorias" y con las tres secciones con el R-17 listo
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve las tres filas con su logro, su tipo y sus textos
    Y no ve insignias de categoría ni el cuadro de conteos
    Y no ve «undefined», «NaN» ni «null»

  # US-283. El formulario del curso copia el patrón de P4, con sus casillas de categoría (enmienda del 2026-12-11). El tipo del PI sale del logro del curso contra su meta
  # y la ruta 29 lo manda decidido (decisión 4). Con todos los R-17 listos y la cuenta con permiso de escritura (J-170), la ruta
  # 29 responde puede_editar verdadero.
  # 78 de 100 = 78,0 %
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Con todos los R-17 listos aparece el formulario del PI 5.1 con sus casillas de categoría
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae las tres secciones con el R-17 listo, puede_editar verdadero y el borrador vacío
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve el PI 5.1 con «78,0 %» del curso, la meta «80,0 %» y el tipo «Oportunidad de mejora»
    Y ve los campos «Causa probable» y «Acción de mejora» vacíos, cada uno con «0 de 800 caracteres»
    Y ve «No escriba nombres, códigos ni correos de estudiantes.»
    Y ve las casillas «Categorías de la causa de 5.1» y «Categorías de la acción de 5.1», cada una con Contenido, Metodología, Alumnos y Articulación curricular sin marcar
    Y ve «Ver qué cubre cada categoría» dentro del formulario
    Y ve el botón «Guardar declaración» deshabilitado

  # Con meta de 80,0 %, el logro del curso 17 de 20 = 85,0 % y el de 16 de 20 = 80,0 % llegan a la meta, porque en_meta usa
  # logro mayor o igual que meta (abet_carga/resultados.py:57-61). 78 de 100 = 78,0 % no llega.
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Esquema del escenario: El tipo y los rótulos de cada PI salen del logro del curso contra su meta
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae el PI <pi> con <logrados> de <calificados> calificados logrados, <logro> del curso, y la meta «80,0 %»
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces el PI <pi> dice «<tipo>»
    Y sus campos se llaman «<causa>» y «<accion>»

    Ejemplos:
      | pi  | logrados | calificados | logro  | tipo                  | causa           | accion                                            |
      | 5.1 | 78       | 100         | 78,0 % | Oportunidad de mejora | Causa probable  | Acción de mejora                                  |
      | 5.2 | 17       | 20          | 85,0 % | Buena práctica        | Causa del logro | Buena práctica que conviene mantener o compartir  |
      | 5.3 | 16       | 20          | 80,0 % | Buena práctica        | Causa del logro | Buena práctica que conviene mantener o compartir  |

  # BR-MEJORA-04. Un PI sin calificados en el curso no lleva fila ni campos.
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Un PI sin calificados en el curso no lleva bloque
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae el PI 5.1 con calificados y el PI 5.2 sin ningún calificado en el curso
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve el bloque del PI 5.1 con sus dos campos
    Y no ve ningún bloque ni campo del PI 5.2

  # La pausa es de 2,5 s y el máximo de 15 s (src/componentes/AnalisisPorIndicador.tsx:46-47). actualizado_en 2026-12-10 19:32 UTC
  # son las 14:32 en Lima (src/servicios/formato.ts:66-68).
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: El borrador se guarda solo tras la pausa y la pantalla lo dice
    Dado que P12 de 999001 del 2026-2 muestra el formulario con el borrador en la versión 0
    Cuando "coordinacion.curso@example.invalid" escribe en «Causa probable» del PI 5.1 «La sección 903 recibió el tema con dos semanas de retraso.»
    Y pasan 2,5 segundos sin teclear
    Entonces la ruta 30 simulada recibe un PUT con periodo "2026-2", asignatura "999001", versión 0 y la causa escrita en el PI 5.1 con el tipo OPORTUNIDAD_MEJORA
    Y el cuerpo del PUT trae categorias_causa [] y categorias_accion [] en el PI 5.1
    Y la pantalla dice «Guardando…» mientras la ruta no responde
    Y cuando la ruta 30 responde 200 con la versión 1 y actualizado_en 2026-12-10 19:32 UTC, dice «Borrador guardado a las 14:32»

  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Al salir del campo el borrador se guarda sin esperar la pausa
    Dado que P12 de 999001 del 2026-2 muestra el formulario con el borrador en la versión 1
    Cuando la coordinación escribe en «Acción de mejora» del PI 5.1 «Adelantar el tema y repasar la base en la primera semana.»
    Y pasa el foco a otro control antes de 2,5 segundos
    Entonces la ruta 30 simulada recibe un PUT con la versión 1 y la acción escrita
    Y la pantalla dice «Guardando…» y después «Borrador guardado a las»

  # MASTER.md pide una región de estado desde el primer dibujo. La de P4 reserva el alto de una línea para que «Guardando…» no
  # empuje los controles de abajo entre el mousedown y el mouseup de un clic.
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: La región de guardado existe desde el primer dibujo y está vacía
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae el formulario con el borrador vacío
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces existe una región con aria-live "polite" para el guardado
    Y la región no tiene texto antes de que escriba nada

  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Otra pestaña de la coordinación del curso ve el mismo borrador y puede seguir escribiendo
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae el borrador en la versión 1 con la causa «La sección 903 recibió el tema con dos semanas de retraso.» en el PI 5.1
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2 en otra pestaña
    Entonces ve esa causa en «Causa probable» del PI 5.1
    Y puede seguir escribiendo
    Y el siguiente PUT de la ruta 30 lleva la versión 1

  # El 409 por versión sigue el patrón de P4 (src/componentes/AnalisisPorIndicador.tsx:595-600). El detail es OTRA_PESTANA
  # (app/rutas/mejora.py:64).
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Esquema del escenario: Dos pestañas escriben a la vez y la persona elige qué texto queda
    Dado que el borrador de 999001 está en la versión 2 y P12 de otra pestaña envía la ruta 30 con la versión 1
    Cuando la ruta 30 simulada responde 409 con el detail «Otra pestaña guardó un texto más reciente.» y el borrador vigente
    Y la coordinación pulsa «<opcion>»
    Entonces <resultado>

    Ejemplos:
      | opcion                               | resultado                                                                                       |
      | Conservar el texto de esta pantalla  | los campos conservan el texto de la pantalla y el siguiente PUT lleva la versión 2              |
      | Usar el texto guardado               | los campos muestran el texto del borrador vigente y el siguiente PUT lleva la versión 2         |

  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Un código de estudiante se rechaza y el texto sigue en pantalla
    Dado que P12 de 999001 del 2026-2 muestra el formulario
    Cuando la coordinación escribe en «Acción de mejora» del PI 5.1 «Reforzar con el alumno 99000123.» y sale del campo
    Y la ruta 30 simulada responde 422 con el detail «La declaración no puede llevar códigos ni correos. Describa las causas y las acciones sin datos de estudiantes.»
    Entonces ve ese detail en un mensaje de error con role="alert"
    Y el campo conserva «Reforzar con el alumno 99000123.»
    Y la pantalla no repite el PUT mientras el texto no cambie

  # El tope del análisis del curso es 800 por campo (decisión 6). Un texto de 801 caracteres pasa el tope por 1.
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Un texto que pasa el tope se marca sin depender del color y no se envía
    Dado que P12 de 999001 del 2026-2 muestra el formulario con el tope por campo 800
    Cuando la coordinación escribe en «Causa probable» del PI 5.1 un texto de 801 caracteres
    Entonces el contador dice «801 de 800 caracteres» en negrita y el campo queda con aria-invalid verdadero
    Y al salir del campo la pantalla dice «Cada campo admite hasta 800 caracteres.»
    Y la ruta 30 no recibe ningún PUT con ese texto

  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Si la ruta 30 no responde el texto sigue en pantalla
    Dado que P12 de 999001 del 2026-2 muestra el formulario y la ruta 30 simulada falla por la red
    Cuando la coordinación escribe en «Causa probable» del PI 5.1 «Falta práctica guiada en clase.» y sale del campo
    Entonces ve «No se pudo guardar el borrador. Su texto sigue en pantalla.» en un mensaje de error con role="alert"
    Y el campo conserva «Falta práctica guiada en clase.»

  # J-176. Un cambio de periodo en la cabecera guarda antes lo pendiente, con la clave del curso que tenía la pantalla, y no manda
  # el PUT al curso ni al periodo nuevos.
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Cambiar el periodo guarda antes el texto pendiente en el periodo y el curso de origen
    Dado que P12 de 999001 del 2026-2 muestra el formulario con el borrador en la versión 1
    Y que la coordinación escribió en «Causa probable» del PI 5.1 «Falta práctica guiada en clase.» hace 1 segundo
    Cuando elige el periodo 2026-1 en la cabecera
    Entonces la ruta 30 simulada recibe antes un PUT con periodo "2026-2", asignatura "999001" y la versión 1
    Y después P12 pide la ruta 29 con periodo "2026-1" y asignatura "999001"
    Y ningún PUT lleva el periodo "2026-1"

  # J-170 y J-191 (2026-12-15). Una coordinación sin fila de asignatura del curso, sea la de la carrera de las cargas o la de otra
  # carrera que lo ve por su plan de estudios, no firma el análisis, y la ruta 29 responde puede_editar falso.
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Una cuenta sin permiso de escritura ve el curso sin campos ni botones de escritura
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae las tres secciones con el R-17 listo y puede_editar falso
    Cuando "direccion.ind@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve la ayuda del PI 5.1 con lo que declaró cada sección
    Y ve el aviso «Solo la coordinación del curso escribe este análisis.» (propuesta)
    Y no ve campos de causa ni de acción ni el botón «Guardar declaración»
    Y la ruta 30 y la ruta 31 no reciben ninguna llamada

  # Enmienda del 2026-12-11 (K6). Las categorías se marcan con casillas y viajan en el PUT en el orden del catálogo (CONTENIDO,
  # METODOLOGIA, ALUMNOS, ARTICULACION_CURRICULAR), aunque la persona las marque en otro orden.
  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: Marcar categorías en la causa y en la acción las manda en el PUT, en el orden del catálogo
    Dado que P12 de 999001 del 2026-2 muestra el formulario con el borrador en la versión 1
    Cuando la coordinación marca en «Categorías de la causa de 5.1» Alumnos y luego Contenido, y en «Categorías de la acción de 5.1» Metodología
    Y sale del campo
    Entonces la ruta 30 simulada recibe un PUT con la versión 1 y, en el PI 5.1, categorias_causa ["CONTENIDO", "ALUMNOS"] y categorias_accion ["METODOLOGIA"]
    Y las casillas marcadas siguen marcadas en pantalla

  @spec022 @corte1 @US-283 @delegado_a_vitest
  Escenario: El formulario muestra marcadas las categorías que trae la ruta 29 en el borrador
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae el borrador en la versión 2 con el PI 5.1 en categorias_causa ["CONTENIDO", "ALUMNOS"] y categorias_accion ["METODOLOGIA"]
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve marcadas Contenido y Alumnos en «Categorías de la causa de 5.1» y Metodología en «Categorías de la acción de 5.1»
    Y ve sin marcar las otras cinco casillas de ese PI

  # La regla de P4 (src/componentes/AnalisisPorIndicador.tsx), con EXIGIR_CLASIFICACION en 1 en el Back. La pestaña de un PI queda
  # «Pendiente» mientras le falte texto o categoría, sin pintarse como error antes de que la persona lo intente.
  @spec022 @corte1 @US-284 @delegado_a_vitest
  Esquema del escenario: La pestaña de un PI queda «Pendiente» mientras falte una categoría y el botón de declarar sigue deshabilitado
    Dado que P12 de 999001 del 2026-2 muestra el PI 5.1 con la causa «Falta práctica guiada en clase.» y la acción «Agregar dos talleres de práctica.», con <marcadas>
    Entonces la pestaña del PI 5.1 dice «Pendiente»
    Y el botón «Guardar declaración» está deshabilitado
    Y la pantalla no muestra ningún mensaje de error
    Y la ruta 31 no recibe ninguna llamada

    Ejemplos:
      | marcadas                                                    |
      | ninguna categoría marcada                                   |
      | solo Contenido marcado en la causa                          |
      | solo Metodología marcada en la acción                       |

  # US-284. La declaración sigue el patrón de P4 (src/componentes/AnalisisPorIndicador.tsx:536-561). Antes de declarar guarda el
  # borrador pendiente, y el cuerpo de la ruta 31 es solo {version}.
  @spec022 @corte1 @US-284 @delegado_a_vitest
  Esquema del escenario: Sin causa o sin acción el botón de declarar no se habilita
    Dado que P12 de 999001 del 2026-2 muestra el PI 5.1 con la causa <causa> y la acción <accion>
    Entonces el botón «Guardar declaración» está deshabilitado
    Y la pantalla no muestra ningún mensaje de error
    Y la ruta 31 no recibe ninguna llamada

    Ejemplos:
      | causa                                  | accion                                   |
      | «Falta práctica guiada en clase.»      | vacía                                    |
      | vacía                                  | «Agregar dos talleres de práctica.»      |
      | «   » con solo espacios                | «Agregar dos talleres de práctica.»      |

  # declarada_en 2026-12-10 20:30 UTC son las 15:30 en Lima.
  @spec022 @corte1 @US-284 @delegado_a_vitest
  Escenario: Declarar guarda lo pendiente, envía la versión y muestra la hora sin nombres
    Dado que P12 de 999001 del 2026-2 muestra el PI 5.1 con la causa «Falta práctica guiada en clase.» y la acción «Agregar dos talleres de práctica.», con el borrador en la versión 1 y un guardado pendiente
    Cuando "coordinacion.curso@example.invalid" pulsa «Guardar declaración»
    Entonces el botón queda deshabilitado mientras la ruta 31 no responde y un segundo clic no envía nada
    Y la ruta 30 simulada recibe primero el PUT pendiente y después la ruta 31 recibe un POST con periodo "2026-2", asignatura "999001" y el cuerpo {"version": 2}
    Y cuando la ruta 31 responde 201 con declarada_en 2026-12-10 20:30 UTC, la pantalla dice «Declarado el 10/12/2026 15:30»
    Y la pantalla no dice quién declaró ni muestra un nombre, un correo ni «por»
    Y los campos conservan la causa y la acción declaradas

  @spec022 @corte1 @US-284 @delegado_a_vitest
  Escenario: Corregir un texto después de declarar avisa que el R-18 sale con la declaración anterior
    Dado que P12 de 999001 del 2026-2 muestra «Declarado el 10/12/2026 15:30» y el borrador igual a lo declarado
    Cuando la coordinación cambia la acción del PI 5.1 por «Agregar tres talleres de práctica.» y el borrador se guarda
    Entonces ve «Tiene cambios sin declarar. El R-18 sale con la declaración anterior hasta que pulse Guardar declaración.» en un aviso
    Y «Declarado el 10/12/2026 15:30» sigue en pantalla

  # declarada_en 2026-12-10 21:00 UTC son las 16:00 en Lima. Una declaración nueva no borra la anterior en la base, y la pantalla
  # muestra la vigente, que es la de mayor id.
  @spec022 @corte1 @US-284 @delegado_a_vitest
  Escenario: Una declaración nueva reemplaza en pantalla la hora de la anterior
    Dado que P12 de 999001 del 2026-2 muestra «Declarado el 10/12/2026 15:30» y un cambio sin declarar
    Cuando la coordinación pulsa «Guardar declaración» y la ruta 31 responde 201 con declarada_en 2026-12-10 21:00 UTC
    Entonces la pantalla dice «Declarado el 10/12/2026 16:00»
    Y no dice «Declarado el 10/12/2026 15:30»
    Y no ve «Tiene cambios sin declarar.»

  @spec022 @corte1 @US-284 @delegado_a_vitest
  Escenario: Un 422 por texto incompleto se muestra tal cual y no marca la declaración
    Dado que P12 de 999001 del 2026-2 muestra el formulario completo y la ruta 31 simulada responde 422 con el detail «Complete la causa y la acción de cada indicador.»
    Cuando la coordinación pulsa «Guardar declaración»
    Entonces ve «Complete la causa y la acción de cada indicador.» en un mensaje de error con role="alert"
    Y no ve «Declarado el»
    Y el botón vuelve a estar habilitado

  @spec022 @corte1 @US-284 @delegado_a_vitest
  Escenario: Un 409 por versión al declarar ofrece las dos opciones y no declara
    Dado que la ruta 31 simulada responde 409 con el detail «El borrador cambió después de este guardado. Guarde otra vez antes de declarar.» y el borrador vigente
    Cuando la coordinación pulsa «Guardar declaración» en P12 de 999001
    Entonces ve ese detail con los botones «Conservar el texto de esta pantalla» y «Usar el texto guardado»
    Y no ve «Declarado el»

  @spec022 @corte1 @US-284 @delegado_a_vitest
  Escenario: Si la ruta 31 no responde la pantalla lo dice y no declara
    Dado que la ruta 31 simulada falla por la red
    Cuando la coordinación pulsa «Guardar declaración» en P12 de 999001
    Entonces ve «El servicio no respondió. Intente de nuevo.» en un mensaje de error con role="alert"
    Y no ve «Declarado el»
    Y el botón vuelve a estar habilitado

  # US-285. La ruta 29 responde desactualizada verdadero cuando cambia cualquiera de las cuatro cosas de la decisión 2 (carga de
  # una sección, declaración vigente del R-17, conjunto de PI con calificados, logro o meta del curso). P12 no distingue la causa.
  @spec022 @corte1 @US-285 @delegado_a_vitest
  Escenario: Un análisis desactualizado se avisa, conserva los textos y quita la descarga
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae el análisis declarado, desactualizada verdadero y el borrador con la causa y la acción del PI 5.1
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve «El análisis del curso quedó desactualizado. Revise los textos y declárelo de nuevo.» en un aviso con role="status"
    Y ve en «Causa probable» y en «Acción de mejora» del PI 5.1 los textos del borrador
    Y la ayuda del PI 5.1 muestra lo que declara hoy cada sección
    Y no ve el botón «Descargar el R-18»
    Y el botón «Guardar declaración» está habilitado

  @spec022 @corte1 @US-285 @delegado_a_vitest
  Escenario: Declarar de nuevo quita el aviso y vuelve a ofrecer la descarga
    Dado que P12 de 999001 del 2026-2 muestra el aviso de análisis desactualizado
    Cuando la coordinación pulsa «Guardar declaración» y la ruta 31 responde 201
    # 2026-12-11 (T353). Se quita «Y la ruta 29 simulada responde después con desactualizada falso»: P12 no vuelve a pedir la ruta 29
    # después del 201 de la ruta 31, porque la respuesta trae lo declarado y la pantalla se apoya en ella.
    Entonces P12 deja de mostrar «El análisis del curso quedó desactualizado. Revise los textos y declárelo de nuevo.»
    Y ve el botón «Descargar el R-18»

  # Un cambio que deja un R-17 sin listo vuelve al estado de pendientes, que manda sobre el aviso de desactualizado.
  @spec022 @corte1 @US-285 @delegado_a_vitest
  Escenario: Un R-17 que deja de estar listo vuelve a P12 al estado de pendientes
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae una declaración del análisis, desactualizada verdadero y la sección 903 con el motivo DECLARACION_PENDIENTE
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve «2 de 3 secciones con R-17 listo.» y la sección 903 con «Declaración pendiente.»
    Y no ve el botón «Guardar declaración» ni el botón «Descargar el R-18»

  @spec022 @corte1 @US-285 @delegado_a_vitest
  Esquema del escenario: Con el análisis al día o sin declarar P12 no muestra el aviso
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae <estado> y desactualizada falso
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces no ve «El análisis del curso quedó desactualizado. Revise los textos y declárelo de nuevo.»

    Ejemplos:
      | estado                                                |
      | el análisis declarado el 2026-12-10 a las 15:30       |
      | el borrador del análisis y ninguna declaración        |
