# language: es
#
# Escenarios de aceptación de US-279, US-280, US-281 y US-286 de la spec 022-r18-oficial (épica EP-22, propuesta). La
# coordinación del curso entra a P12 «R-18 del curso» desde P8 «Resumen del curso», ve cuántos R-17 faltan o lee el análisis de
# un curso de una sola sección, y descarga el R-18 oficial. Los escenarios de escribir, declarar y avisar del análisis del
# curso están en p12_ayuda_y_analisis.feature, y el recorrido de punta a punta, en humo_r18_oficial.feature.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid, el periodo 2026-2, la carrera AMB
# (Ingeniería Ambiental) y dos cursos.
# - 999001 «Curso de prueba de varias secciones», con las secciones 901, 902 y 903 y el PI 5.1 con meta de 80,0 %.
# - 999002 «Curso de prueba de una sección», con la sección 901 (carga 2001) y el PI 5.1 con meta de 80,0 %. Su profesora es
#   «Ana Prueba Uno» (profesor.999002@example.invalid). Declara su R-17 el 2026-12-05 a las 10:15 hora de Lima.
# - Cuentas. coordinacion.curso@example.invalid (COORDINADOR con fila de asignatura 999001), direccion.amb@example.invalid
#   (COORDINADOR con fila de carrera AMB), coordinacion.otra@example.invalid (COORDINADOR con fila de asignatura 999003) y
#   profesor.901@example.invalid (PROFESOR de la sección 901 de 999001).
#
# Vocabulario de los pasos.
# - El R-17 y el R-18 son los reportes de medición de los indicadores de desempeño (performance indicators, PI) de una sección
#   y de una asignatura. «R-18 oficial» es el libro de Excel con la plantilla que mandó la Coordinación. «Análisis del curso» es
#   la causa y la acción de cada PI que escribe la coordinación del curso. «Coordinación del curso» es toda cuenta COORDINADOR
#   que puede escribir ese análisis (decisiones J-170 y J-174). «Curso de una sección» es el que tiene una sola sección.
# - «R-17 listo» es la forma que P7 y P12 escriben en pantalla para el R-17 completo de BR-R17-12, y es el campo `listo` de la
#   ruta 29. P12 reutiliza de P7 el conteo «N de M secciones con R-17 listo.» (src/pantallas/Avance.tsx:77-79) y los tres
#   motivos de la sección (src/pantallas/Avance.tsx:53-57).
# - La ruta 22 es GET /api/resumen-curso/r18.xlsx. La ruta 29 es GET /api/r18?periodo=&asignatura= y trae las secciones con su
#   estado, `una_seccion`, `listo`, `puede_editar` y `desactualizada`. Ninguna de las rutas 29 a 31 ni P12 existen todavía en el
#   código del Back ni del Front, y su forma sale de notas_spec022/decisiones_lider.md.
# - Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada (tests/spec022/). Los de
#   @playwright corren en un navegador real.
# - P12 no muestra el nombre de ninguna persona, solo «Declarado el …» con la fecha y la hora de Lima (J-174). Ningún escenario
#   de este archivo exige ni acepta un nombre en pantalla.
# - Textos nuevos de P12, sin maestro en el repo, que pasan por specs/020-textos-sin-ia/textos.md antes de construirse. «Curso
#   de una sección. El R-18 toma el análisis que declaró el profesor en su R-17.», «Cargando el R-18 del curso», el motivo
#   REGLAS_DISTINTAS, el del bloqueo MAS_DE_44_SECCIONES y los detail del Back marcados como fixture. Los demás salen del código vigente con su archivo y su línea.
#
# Reglas de design-system/abet-ulima/MASTER.md que estos escenarios respetan.
# - La espera de P12 es el componente Espera, con role="status" (MASTER.md, sección «Piezas por su nombre»; src/componentes/Espera.tsx:7-18).
# - Una región role="status" existe desde el primer dibujo y no depende de que un botón deshabilitado conserve el foco
#   (src/componentes/BotonDelR18.tsx:44).
# - Ningún estado depende solo del color. El tipo del registro, el motivo de cada sección y los avisos se leen como texto.
# - P12 es una columna de max-w-3xl centrada, como P1 a P7 y P11 desde la 021 (enmienda del 2026-12-11, J-162; antes decía «pegada a
#   la izquierda»), y no se desplaza a lo ancho a 375 px (MASTER.md, sección «Cambio del 2026-12-10, el ancho estable de la página»).
# - Lo que MASTER.md prohíbe y este archivo no escribe. Un tooltip como única ayuda, un icono, un color nuevo y la palabra
#   «propuesta» como marca del R-18. La regla vigente que permite esa palabra (MASTER.md:96, :98 y :205) cambia con la tarea
#   de diseño de P8, y la guarda de frases retiradas vigila las frases completas del R-18 propuesto, no la palabra suelta.
# - El botón principal es uno por pantalla (src/componentes/estilos.ts:7). Cuál de los botones de P12 lo es lo fija MASTER.md y
#   estos escenarios solo comprueban textos y estados.
#
# Conflictos y supuestos que ningún maestro del repo resuelve.
# - La entrada a P12 desde P7 queda fuera del sprint (MOVER_A_DESPUES). P7 sigue llevando a P8 con ?asignatura.
# - Una sección sin profesor asignado bloquea el R-18 (D-110). P7 la rotula «Sin profesor asignado» con el motivo «Sin carga
#   publicada.» (src/pantallas/Avance.tsx:31 y :251). No verificado si P12 repite también el rótulo de la etapa.
# - No verificado el detail que el Back da al curso fuera del alcance en la ruta 29. J-106 pide el mismo para un curso ajeno y
#   para uno sin secciones, y hoy la ruta 22 usa SIN_R18_LISTO (app/rutas/resumen_curso.py:84).

Característica: Entrada a P12, estados del curso y descarga del R-18 oficial
  Como coordinación del curso, quiero abrir P12 desde el resumen del curso, ver cuántos R-17 faltan o leer el análisis del
  curso de una sección, y descargar el R-18 oficial cuando está listo, para entregar a la Coordinación un solo libro.

  # US-279. El botón «Ver el R-18 del curso» reemplaza al botón «Descargar el R-18 del curso (propuesta)». Hoy P8 monta el
  # botón del R-18 cuando lo que está a la vista es un curso y un periodo (src/pantallas/ResumenCurso.tsx:82 y :98-100), con el
  # texto y el aviso de propuesta de src/componentes/BotonDelR18.tsx:10-12.
  @spec022 @corte1 @US-279 @delegado_a_vitest
  Escenario: P8 con un curso y un periodo ofrece la entrada a P12 y no la descarga propuesta
    Dado que "direccion.amb@example.invalid" abre P8 con el curso 999001 y el periodo 2026-2 a la vista
    Cuando busca el R-18 sobre el lienzo
    Entonces ve un solo botón secundario «Ver el R-18 del curso» que lleva a "#/r18?asignatura=999001"
    Y no ve el texto «Descargar el R-18 del curso (propuesta)»
    Y no ve el texto «Este formato es una propuesta y no es la plantilla oficial del R-18 de la carrera.»
    Y P8 no llama a la ruta 22 ni a la ruta 29 mientras no pulsa el botón

  @spec022 @corte1 @US-279 @delegado_a_vitest
  Esquema del escenario: La entrada no aparece cuando lo que está a la vista no es un solo curso en un solo periodo
    Dado que "direccion.amb@example.invalid" abre P8 con <a_la_vista>
    Entonces no ve el botón «Ver el R-18 del curso»
    Y P8 no llama a la ruta 22 ni a la ruta 29

    Ejemplos:
      | a_la_vista                                       |
      | los cursos 999001 y 999002 y el periodo 2026-2   |
      | el curso 999001 y los periodos 2026-1 y 2026-2   |

  @spec022 @corte1 @US-279 @delegado_a_vitest
  Escenario: El botón abre P12 con el periodo de la cabecera y la clave del curso
    Dado que "coordinacion.curso@example.invalid" abre P8 con el curso 999001 y el periodo 2026-2 a la vista
    Cuando pulsa «Ver el R-18 del curso»
    Entonces la dirección pasa a "#/r18?asignatura=999001"
    Y P12 pide la ruta 29 con el periodo "2026-2" y la asignatura "999001"
    Y ve el título «R-18 del curso»

  # Un profesor no es coordinación. La función vistaDe devuelve null para una dirección de coordinación con otro rol
  # (src/App.tsx:90-93) y la aplicación lleva entonces a la pantalla de llegada (src/App.tsx:305-311 y :139-141).
  @spec022 @corte1 @US-279 @delegado_a_vitest
  Escenario: Un profesor que escribe la dirección de P12 llega a su pantalla de llegada
    Dado que "profesor.901@example.invalid" tiene la sesión abierta
    Cuando escribe "#/r18?asignatura=999001" en la barra del navegador
    Entonces la aplicación lo lleva a «Mis secciones»
    Y no pide la ruta 29

  @spec022 @corte1 @US-279 @playwright
  Escenario: La entrada de P8 se alcanza con el teclado y no desplaza la página en 375, 1100 y 1920 px
    Dado la API simulada de e2e/api_simulada.ts con 999001 del 2026-2 a la vista en P8
    Cuando la coordinación recorre P8 con la tecla Tab en cada ancho
    Entonces el foco llega al botón «Ver el R-18 del curso» y el anillo de foco se ve
    Y el ancho desplazable de la página no supera su ancho visible
    Y con la tecla Enter el botón abre "#/r18?asignatura=999001"

  # US-280. El curso queda listo cuando todas sus secciones tienen el R-17 listo. Los textos del conteo y de los motivos son
  # los de P7 (src/pantallas/Avance.tsx:53-57 y :77-79).
  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Con un R-17 pendiente P12 dice cuántos están listos y cuál falta
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae las secciones 901 y 902 con el R-17 listo
    Y la sección 903 con la carga publicada y el motivo DECLARACION_PENDIENTE
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve «2 de 3 secciones con R-17 listo.»
    Y ve la sección 903 con «Declaración pendiente.»
    Y no ve campos de causa ni de acción
    Y no ve el botón «Guardar declaración» ni el botón «Descargar el R-18»

  @spec022 @corte1 @US-280 @delegado_a_vitest
  Esquema del escenario: Cada motivo de la sección que falta se escribe con palabras
    Dado que la ruta 29 simulada de 999001 trae las secciones 901 y 902 con el R-17 listo
    Y la sección 903 sin R-17 listo por <motivo>
    Cuando la coordinación abre P12 de 999001 del 2026-2
    Entonces ve «2 de 3 secciones con R-17 listo.»
    Y ve la sección 903 con «<texto>»

    Ejemplos:
      | motivo                | texto                                                 |
      | SIN_CARGA_PUBLICADA   | Sin carga publicada.                                  |
      | SUPERA_PLANTILLA      | La sección supera las filas de la plantilla del R-17. |
      | DECLARACION_PENDIENTE | Declaración pendiente.                                |

  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Con ninguna sección lista P12 lo dice y nombra cada sección
    Dado que la ruta 29 simulada de 999001 trae las secciones 901, 902 y 903 con el motivo SIN_CARGA_PUBLICADA
    Cuando la coordinación abre P12 de 999001 del 2026-2
    Entonces ve «Ninguna sección del curso tiene R-17 listo.»
    Y ve las secciones 901, 902 y 903, cada una con «Sin carga publicada.»
    Y no ve «0 de 3 secciones con R-17 listo.»

  # D-110. Una sección sin profesor nunca llega a su R-17 y bloquea el R-18. La ruta 29 la cuenta como P7 y su motivo es el de
  # una sección sin carga publicada.
  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Una sección sin profesor asignado bloquea el R-18 y lo dice con el motivo de P7
    Dado que la ruta 29 simulada de 999001 trae las secciones 901 y 902 con el R-17 listo
    Y la sección 903 sin profesor asignado y con el motivo SIN_CARGA_PUBLICADA
    Cuando la coordinación abre P12 de 999001 del 2026-2
    Entonces ve «2 de 3 secciones con R-17 listo.»
    Y ve la sección 903 con «Sin carga publicada.»
    Y no ve el botón «Descargar el R-18»

  # D-115. Un curso con secciones de metas o de niveles esperados distintos no admite análisis ni R-18. El texto del motivo es
  # nuevo, pasa por specs/020-textos-sin-ia/textos.md y aquí se escribe como propuesta.
  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Un curso con reglas distintas entre sus secciones no ofrece formulario ni descarga
    Dado que la ruta 29 simulada de 999001 trae las tres secciones con el R-17 listo, listo falso y bloqueo REGLAS_DISTINTAS
    Cuando la coordinación abre P12 de 999001 del 2026-2
    Entonces ve «Las secciones del curso tienen reglas distintas de meta o de nivel esperado. Iguálelas para armar el R-18.»
    Y ve «3 de 3 secciones con R-17 listo.»
    Y no ve campos de causa ni de acción
    Y no ve el botón «Guardar declaración» ni el botón «Descargar el R-18»

  # J-175 y decisión 10. Un curso de más de 44 secciones por bloque llega a P12 con listo falso y bloqueo MAS_DE_44_SECCIONES en
  # la ruta 29, como en r18_curso_listo.feature. El texto del bloqueo es nuevo, pasa por specs/020-textos-sin-ia/textos.md y aquí
  # se escribe como propuesta. El 422 de la ruta 22 por más de seis PI en el curso lo cubre el escenario de los errores de la
  # descarga de US-286, porque la ruta 29 no lo anticipa.
  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Un curso con más de 44 secciones no ofrece formulario ni descarga y dice el motivo
    Dado que la ruta 29 simulada de 999001 del 2026-2 trae 45 secciones con el R-17 listo, listo falso, faltan 0 y bloqueo MAS_DE_44_SECCIONES
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve «El curso tiene más de 44 secciones y el R-18 admite hasta 44.» en un aviso con role="status"
    Y ve «45 de 45 secciones con R-17 listo.»
    Y no ve campos de causa ni de acción ni botones de declarar o de descargar

  # J-106. Un curso fuera del alcance y uno sin secciones reciben el mismo 409, así que P12 no distingue ni cuenta secciones.
  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Un curso fuera del alcance de la cuenta no muestra cifras ni secciones
    Dado que la ruta 29 simulada de 999001 del 2026-2 responde 409 con el detail «Ninguna sección del curso está a su cargo en el periodo.»
    Cuando "coordinacion.otra@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve ese detail en un mensaje de error con role="alert"
    Y no ve ninguna sección, ninguna cifra ni la palabra «listo»

  # La espera usa el componente Espera, con role="status" (MASTER.md, sección «Piezas por su nombre»).
  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Mientras la ruta 29 no responde P12 espera con su texto y sin datos
    Dado que la ruta 29 simulada de 999001 del 2026-2 no responde todavía
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001 del 2026-2
    Entonces ve «Cargando el R-18 del curso» en una región con role="status"
    Y no ve ninguna sección, ningún formulario ni botón de descargar
    Y cuando la ruta responde con la sección 903 pendiente, el texto de espera desaparece y ve «2 de 3 secciones con R-17 listo.»

  @spec022 @corte1 @US-280 @delegado_a_vitest
  Escenario: Al cambiar el periodo de la cabecera P12 pide el periodo nuevo y no muestra el anterior
    Dado que P12 de 999001 del 2026-2 muestra «2 de 3 secciones con R-17 listo.»
    Cuando "coordinacion.curso@example.invalid" elige el periodo 2026-1 en la cabecera
    Entonces P12 pide la ruta 29 con el periodo "2026-1" y la asignatura "999001"
    Y no muestra «2 de 3 secciones con R-17 listo.» mientras la respuesta no llega

  # US-281. El curso de una sección queda completo con su R-17. P12 lee la declaración vigente del profesor, como el bloque de
  # lectura de P4 (src/componentes/AnalisisPorIndicador.tsx:240-266 y :315-333), sin campos y sin nombres.
  # 10 de 12 = 83,3 %
  @spec022 @corte1 @US-281 @delegado_a_vitest
  Escenario: El R-17 listo deja completo el R-18 y P12 lee lo que declaró el profesor sin nombres
    Dado que la ruta 29 simulada de 999002 del 2026-2 trae una_seccion verdadero, puede_editar falso y la sección 901 con el R-17 listo
    Y que la declaración vigente es del 2026-12-05 a las 10:15 hora de Lima
    Y que declara el PI 5.1 como Buena práctica con 10 de 12 calificados en los niveles 3 y 4, 83,3 %
    Y que la causa es «Las prácticas guiadas se hicieron cada semana.» con la categoría Metodología
    Y que la acción es «Mantener las prácticas guiadas y compartir la guía.» con las categorías Contenido y Metodología
    Cuando "direccion.amb@example.invalid" abre P12 de 999002 del 2026-2
    Entonces ve «Curso de una sección. El R-18 toma el análisis que declaró el profesor en su R-17.»
    Y ve «1 de 1 sección con R-17 listo.»
    Y ve el PI 5.1 con «Buena práctica», «Causa del logro» y «Buena práctica que conviene mantener o compartir» en lectura
    Y ve los textos de la causa y de la acción y las insignias «Metodología», «Contenido» y «Metodología» escritas con su nombre
    Y ve «Declarado el 05/12/2026 10:15»
    Y ve el botón «Descargar el R-18»
    Y no ve campos de texto, casillas de categoría ni el botón «Guardar declaración»
    Y no ve «Coordinador:», «Ana Prueba Uno» ni «profesor.999002@example.invalid»

  # La declaración anterior a V1_17 o hecha con la exigencia apagada trae las dos listas vacías y la insignia «Sin clasificar»
  # (src/componentes/AnalisisPorIndicador.tsx:124-125 y :154-168, src/servicios/mejora.ts:24).
  @spec022 @corte1 @US-281 @delegado_a_vitest
  Escenario: Una declaración del profesor sin categorías se lee con la insignia «Sin clasificar»
    Dado que la ruta 29 simulada de 999002 trae el R-17 listo con el PI 5.1 declarado con las dos listas de categorías vacías
    Cuando "direccion.amb@example.invalid" abre P12 de 999002 del 2026-2
    Entonces ve una sola insignia «Sin clasificar» en el PI 5.1
    Y ve el botón «Descargar el R-18»
    Y no ve el aviso «Su declaración no tiene clasificación. Clasifique y declare de nuevo.»

  @spec022 @corte1 @US-281 @delegado_a_vitest
  Escenario: Sin la declaración del profesor el curso de una sección no está completo
    Dado que la ruta 29 simulada de 999002 del 2026-2 trae una_seccion verdadero y la sección 901 con la carga publicada y el motivo DECLARACION_PENDIENTE
    Cuando "direccion.amb@example.invalid" abre P12 de 999002 del 2026-2
    Entonces ve «Ninguna sección del curso tiene R-17 listo.»
    Y ve la sección 901 con «Declaración pendiente.»
    Y no ve el botón «Descargar el R-18»
    Y no ve «Curso de una sección. El R-18 toma el análisis que declaró el profesor en su R-17.»

  # J-172. Las rutas 30 y 31 responden 409 para un curso de una sección, así que P12 no las llama ni ofrece cómo hacerlo.
  @spec022 @corte1 @US-281 @delegado_a_vitest
  Escenario: P12 de un curso de una sección no pide ni envía borrador ni declaración
    Dado que la ruta 29 simulada de 999002 del 2026-2 trae una_seccion verdadero y el R-17 listo
    Cuando "coordinacion.curso@example.invalid", con fila de asignatura 999002, abre P12 de 999002 y espera 5 segundos
    Entonces la lista de llamadas de la API simulada no trae ninguna llamada a la ruta 30 ni a la ruta 31
    Y la pantalla no tiene ningún campo de texto

  # US-286. La descarga conserva la dirección de la ruta 22 y el patrón del botón actual (src/componentes/BotonDelR18.tsx:22-52 y
  # src/servicios/api.ts:564-580). El nombre por defecto deja de terminar en _PROPUESTA.
  @spec022 @corte1 @US-286 @delegado_a_vitest
  Escenario: La descarga prepara el libro y lo guarda con el nombre oficial
    Dado que P12 de 999001 del 2026-2 muestra el análisis declarado al día y la ruta 22 simulada tarda en responder
    Cuando "coordinacion.curso@example.invalid" pulsa «Descargar el R-18»
    Entonces el botón dice «Preparando el R-18…» y queda deshabilitado
    Y una región role="status" que existía vacía desde el primer dibujo dice «Preparando el R-18…»
    Y un segundo clic no envía otra petición
    Y cuando la ruta 22 responde 200 con un libro de Excel, la API simulada recibe una sola llamada con el periodo "2026-2" y la asignatura "999001"
    Y el archivo se guarda como "R018_999001_2026-2.xlsx" y el botón vuelve a decir «Descargar el R-18» y a estar habilitado

  @spec022 @corte1 @US-286 @delegado_a_vitest
  Escenario: Un nombre que no cumple el patrón se reemplaza por el nombre por defecto sin la marca de propuesta
    Dado que la ruta 22 simulada responde 200 con un libro de Excel y un Content-Disposition con el nombre «../R018 raro.xlsx»
    Cuando la coordinación pulsa «Descargar el R-18» en P12 de 999001 del 2026-2
    Entonces el archivo se guarda como "R018_999001_2026-2.xlsx"
    Y el nombre no termina en "_PROPUESTA.xlsx"

  @spec022 @corte1 @US-286 @delegado_a_vitest
  Escenario: El nombre con el sufijo provisional del Back se guarda tal cual
    Dado que la ruta 22 simulada responde 200 con un libro de Excel y el nombre «R018_999001_2026-2_PROVISIONAL.xlsx»
    Cuando la coordinación pulsa «Descargar el R-18» en P12 de 999001 del 2026-2
    Entonces el archivo se guarda como "R018_999001_2026-2_PROVISIONAL.xlsx"

  # Los detail son los del Back. El 403 es SOLO_COORDINACION (app/permisos.py:48). El del 409 es la propuesta de la ruta 22
  # para R-17 pendientes y queda como fixture hasta que la fije specs/020-textos-sin-ia/textos.md.
  @spec022 @corte1 @US-286 @delegado_a_vitest
  Esquema del escenario: Un error de la ruta 22 se escribe debajo del botón con el detail de la API
    Dado que la ruta 22 simulada responde <estado> con el detail «<detail>»
    Cuando la coordinación pulsa «Descargar el R-18» en P12 de 999001 del 2026-2
    Entonces ve «<detail>» en un mensaje de error con role="alert" debajo del botón
    Y el botón vuelve a estar habilitado
    Y no se guarda ningún archivo

    Ejemplos:
      | estado | detail                                                                                                |
      | 409    | Faltan R-17 del curso en el periodo (completos 2 de 3). El R-18 se arma cuando todos están completos. |
      | 422    | El curso mide 7 PI y el R-18 admite hasta 6.                                                          |
      | 403    | Esta página es de la Coordinación.                                                                    |

  @spec022 @corte1 @US-286 @delegado_a_vitest
  Escenario: Una respuesta que no es un libro de Excel no se entrega como archivo
    Dado que la ruta 22 simulada responde 200 con el tipo "text/html"
    Cuando la coordinación pulsa «Descargar el R-18» en P12 de 999001 del 2026-2
    Entonces ve «El servicio no respondió. Intente de nuevo.» en un mensaje de error con role="alert"
    Y no se guarda ningún archivo
    Y no ve «undefined», «NaN» ni «null»

  # El botón solo existe cuando la ruta 22 daría 200. Cada fila cambia una sola condición de la ruta 29.
  @spec022 @corte1 @US-286 @delegado_a_vitest
  Esquema del escenario: P12 no ofrece la descarga cuando la ruta 22 no respondería 200
    Dado que la ruta 29 simulada de 999001 del 2026-2 responde <estado_de_la_ruta_29>
    Cuando "coordinacion.curso@example.invalid" abre P12 de 999001
    Entonces no ve el botón «Descargar el R-18»
    Y la región role="status" de la descarga existe y está vacía

    Ejemplos:
      | estado_de_la_ruta_29                                                                          |
      | listo falso, con la sección 903 en DECLARACION_PENDIENTE                                      |
      | listo verdadero, sin declaración vigente y con solo un borrador del análisis del curso        |
      | listo verdadero, con declaración vigente y desactualizada verdadero                           |
      | listo falso, con bloqueo REGLAS_DISTINTAS y las tres secciones con el R-17 listo              |
      | listo falso, con bloqueo MAS_DE_44_SECCIONES y las 45 secciones con el R-17 listo             |

  @spec022 @corte1 @US-286 @delegado_a_vitest
  Escenario: El error de una descarga no pasa al periodo siguiente
    Dado que la descarga de P12 de 999001 del 2026-2 mostró un error de la ruta 22
    Cuando "coordinacion.curso@example.invalid" elige el periodo 2026-1 en la cabecera y P12 muestra el análisis declarado al día
    Entonces P12 no muestra el mensaje de error anterior
    Y el botón «Descargar el R-18» está habilitado
