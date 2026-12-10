# language: es
#
# Escenarios de aceptación de US-130, US-131 y US-142 de la spec 016-r18-y-doble-rol (épica EP-16, propuesta). Las hojas
# del R-18 propuesto copian las cifras del curso y de cada sección que calcula abet_carga/resultados.py, las acciones
# de la declaración vigente de cada carga y la constancia de lo que entra y lo que se omite.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cargas y «direccion.amb@example.invalid» son los de r18_descarga.feature. «La coordinación descarga el
#   R-18» es GET /api/resumen-curso/r18.xlsx de esa cuenta con periodo 2026-2, y las hojas se leen con openpyxl.
# - «filas_por_nivel» arma un export inventado con los conteos por nivel de cada PI (tests/cargas_de_prueba.py).
# - Las cifras de la hoja «Indicadores del curso» salen de cifras_del_curso(), la función interna que comparten la ruta 20
#   y el R-18 (AD-177), así que la ruta 20 es la referencia del cotejo. Una celda numérica guarda el número, y la coma
#   decimal es solo el formato de la celda.
# - Enmienda del 2026-12-09 (spec 017, T012). El libro trae seis hojas y «Acciones de mejora» trece columnas, con
#   «Categorías de la causa» y «Categorías de la acción» al final, después de «Estado de la declaración». Los escenarios de
#   esas dos columnas viven en specs/017-clasificacion-y-sintesis/aceptacion/r18_acciones_con_categorias.feature.
# - Un conjunto de reglas provisional es uno que no está APROBADO con NIVEL_ESPERADO, META_LOGRO y TRATO_SIN_EVIDENCIA
#   DEFINIDOS, la columna provisional de abet.v_r17_por_pi. No tiene relación con los PI provisionales de D-66.
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: Hojas del R-18 propuesto
  Como coordinación, quiero las cifras del curso y de cada sección, las acciones declaradas y la constancia en el R-18,
  para preparar la reunión de mejora y respaldar cada número ante ABET.

  @spec016 @corte1 @US-130
  Escenario: La hoja de indicadores del curso trae las mismas cifras que la ruta 20
    Dado que 450002 tiene en 2026-2 las secciones 410 y 411 con carga PUBLICADA
    Cuando la coordinación descarga el R-18 de 450002 y pide GET /api/resumen-curso de 450002 en el mismo periodo
    Entonces cada fila de «Indicadores del curso» trae, para su SO y su PI, los niveles 1 a 4, sin evidencia, total, calificados, logrados, logro sobre calificados, en la meta y los tres conteos de secciones de la ruta 20
    Y el orden de las filas es el de la ruta 20, por SO y por PI

  @spec016 @corte1 @US-130
  Escenario: Un curso con seis PI trae sus seis PI en las hojas de indicadores, por sección y de acciones
    # Cambio del 2026-12-07 (BR-R18-04). Stefanny decidió que cada curso de Ambiental mide todos los PI de cada SO, y el
    # 450002 queda con 4.1, 4.2, 4.3, 5.1, 5.2 y 5.3. El R-18 no tiene tope de PI ni plantilla.
    Dado que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y declaración vigente en sus seis PI, del 4.1 al 5.3
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Indicadores del curso», «Por sección» y «Acciones de mejora» traen una fila por cada uno de los seis PI, en el orden de SO y PI

  @spec016 @corte1 @US-130
  Escenario: Los niveles de las secciones suman los del curso en cada PI
    Dado que 450002 tiene en 2026-2 la sección 410 con los niveles 1, 2, 4 y 4 en el PI 5.1 y la 411 con 2, 2, 1 y 1
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la fila del PI 5.1 de «Indicadores del curso» trae los niveles 3, 4, 5 y 5, con 10 logrados de 17 calificados y logro 58.8
    Y la suma de los niveles 1 a 4 de las dos secciones en «Por sección» es igual a la del curso en cada PI

  @spec016 @corte1 @US-130
  Escenario: Una sección sin carga aparece con el estado Sin carga y las cifras vacías
    Dado que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y la 411 sin carga
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Por sección» trae en cada PI la fila de la sección 411 con el estado «Sin carga» y las cifras vacías
    Y la columna «Secciones sin dato» de «Indicadores del curso» vale 1 en cada PI

  @spec016 @corte1 @US-130
  Escenario: Un PI con distinto nivel esperado entre secciones deja vacío el logro del curso y lo conserva por sección
    Dado que la carga de la sección 410 de 450002 usa un conjunto con nivel esperado 3 y la de la 411 uno con nivel esperado 2
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la fila de cada PI de «Indicadores del curso» deja vacías «Logrados», «Logro sobre calificados (%)» y «En la meta»
    Y «Por sección» trae el logro y la meta de cada sección por separado

  @spec016 @corte1 @US-130
  Escenario: Un conjunto de reglas provisional marca los indicadores y la hoja del curso
    Dado que la carga de la sección 410 de 450002 usa un conjunto de reglas que no está APROBADO con sus tres parámetros DEFINIDOS
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la columna «Provisional» de «Indicadores del curso» dice «Sí» en cada PI
    Y la hoja «Curso» dice «Sí» en «Indicadores provisionales»

  @spec016 @corte1 @US-131
  Escenario: Entra solo la declaración vigente de cada carga
    Dado que la carga de la sección 410 de 450002 tiene dos declaraciones y la segunda cambia la acción del PI 5.1
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Acciones de mejora» trae en el PI 5.1 de la sección 410 solo la causa y la acción de la segunda declaración, con su tipo, su logro, su meta y su semáforo

  @spec016 @corte1 @US-131
  Escenario: Una sección sin declaración aparece como pendiente y su borrador no entra
    Dado que la carga de la sección 411 de 450002 está PUBLICADA con un borrador guardado y sin declaración
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Acciones de mejora» trae una fila de la sección 411 con «Estado de la declaración» igual a «Pendiente», sin causa ni acción
    Y ninguna celda del libro trae el texto del borrador

  @spec016 @corte1 @US-131
  Escenario: Un PI sin calificados no lleva acción
    Dado que la carga de la sección 410 de 450002 tiene la columna del PI 5.3 vacía en todas las filas y su declaración vigente
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Acciones de mejora» no trae fila del PI 5.3 de la sección 410, como pide BR-MEJORA-04

  @spec016 @corte1 @US-131
  Escenario: El R-18 no inventa responsable, plazo ni estado, ni nombra a quien declara
    Dado que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y su declaración vigente
    Cuando la coordinación descarga el R-18 de 450002
    Entonces ninguna hoja tiene las columnas «Responsable», «Plazo», «Revisado», «Aprobado» ni «declarada_por»

  @spec016 @corte1 @US-131
  Esquema del escenario: Una acción que empieza por un signo de fórmula sale como texto
    Dado que la declaración vigente de la sección 410 de 450002 trae en el PI 5.1 la acción «<signo>SUMA(A1:A9) revisar la rúbrica»
    Cuando la coordinación descarga el R-18 de 450002
    Entonces la celda de esa acción en «Acciones de mejora» tiene el tipo de dato texto y el mismo texto
    Y openpyxl no la lee como fórmula

    Ejemplos:
      | signo |
      | =     |
      | +     |
      | -     |
      | @     |

  # Cambio del 2026-12-10 (spec 020, G4-177). El origen de las cifras se dice con palabras y no con el nombre de la vista. El título del escenario no cambia. 
  # Su paso decía, hasta el 2026-12-09, «Y dice que las cifras salen de abet.v_r17_por_pi».
  @spec016 @corte1 @US-142
  Escenario: La constancia lista la carga, la carrera y el conjunto de reglas de cada sección incluida
    Dado que 450002 tiene en 2026-2 las secciones 410 y 411 con carga PUBLICADA y su declaración vigente
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Constancia» trae una fila por sección con su carga_id, la carrera de la carga y el código del conjunto de reglas
    Y dice que las cifras salen de «R-17 de la carga publicada de cada sección» y la versión de la API del archivo VERSION

  # Cambio del 2026-12-10 (spec 020, G4-224 y G4-225). La hoja escribe el texto de cada motivo y no su clave. El título del escenario no cambia. Su paso decía,
  # hasta el 2026-12-09, «anota la 411 con SIN_CARGA_PUBLICADA y la 412 con DECLARACION_PENDIENTE».
  @spec016 @corte1 @US-142
  Escenario: La constancia explica cada omisión con el motivo propio del R-18
    Dado que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y declaración, la 411 sin carga y la 412 con carga PUBLICADA sin declaración
    Cuando la coordinación descarga el R-18 de 450002
    Entonces «Constancia» anota la 411 con «Sin carga publicada.» y la 412 con «Declaración pendiente.»
    Y ninguna fila de «Constancia» dice SUPERA_PLANTILLA

  @spec016 @corte1 @US-142
  Escenario: Dos descargas sin cambios dan las mismas celdas salvo la hora de generación
    Dado que 450002 tiene en 2026-2 las secciones 410 y 411 con carga PUBLICADA y su declaración vigente
    Cuando la coordinación descarga dos veces el R-18 de 450002 sin subir ni declarar entre las dos
    Entonces las hojas de los dos libros son iguales celda por celda, salvo «Generado en» de la hoja «Curso»
