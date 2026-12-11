# language: es
#
# Escenarios de aceptación de US-240 y US-241 de la spec 021-p4-tabla-y-pestanas (épica EP-21, propuesta). La ruta 13
# envía qué mide cada PI, con el texto de abet.pi.descripcion del catálogo de su carrera, y P4 lo muestra bajo el título
# de cada PI, en la edición y en la lectura.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999.
#
# Vocabulario de los pasos.
# - Los escenarios sin etiqueta de herramienta los prueba pytest-bdd en el Back con una base desechable, los que llevan
#   @delegado_a_vitest los prueba Vitest en el Front con la respuesta simulada de las rutas 13 y 14, y los que llevan
#   @playwright los prueba Playwright en e2e/ del Front con la API simulada (e2e/api_simulada.ts).
# - Las descripciones son las de V1_03__cargar_referencia_ambiental.sql (AMB-2026) y V1_12__cargar_referencia_industrial.sql
#   (IND-2026). abet.pi es único por versión del catálogo y código, así que 6.1 tiene un texto en cada carrera.
# - Cambio del 2026-12-11 (J-182). Lo que mide el PI va como subtítulo, con el rótulo «Qué mide el PI <código>» en
#   un párrafo y la descripción debajo, en 16 px. Los escenarios de Vitest suman el rótulo y conservan su título.

Característica: Cada PI dice qué mide junto a su análisis
  Como profesor que escribe la causa y la acción de un PI, o como coordinadora que las lee, quiero ver qué mide ese PI
  bajo su título, para que el análisis responda al indicador sin buscar la rúbrica aparte.

  @spec021 @corte1 @US-241
  Escenario: La ruta 13 trae la descripción de cada PI de su catálogo
    Dado que "docente.varias@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_412.xlsx" está subido a la sección 412 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces cada indicador trae descripcion_pi igual a abet.pi.descripcion de su PI en AMB-2026
    Y el indicador 5.1 trae descripcion_pi "Contribuye al cumplimiento de tareas y metas del equipo"

  @spec021 @corte1 @US-241
  Escenario: La 701 de 5643 trae la descripción de Industrial y no la de Ambiental
    Dado una base desechable de la spec 008 con el plan de 5643 en 2026-1 y los datos de quimica_2026_1_inventado.sql
    Y "docente701@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y el export de 34 filas de la 701 de 5643 publicado
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces el indicador 6.1 trae descripcion_pi "Desarrolla y realiza experimentos en el entorno de la ingeniería industrial."
    Y no trae "Desarrollo de experimentos", que es el texto de 6.1 en AMB-2026

  @spec021 @corte1 @US-241
  Escenario: La ruta 12 no suma la descripción del PI
    Dado que "docente.varias@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_412.xlsx" está subido a la sección 412 con respuesta 201 y su carga_id
    Cuando se envía GET /api/resultados?periodo=2026-2
    Entonces ningún indicador de la ruta 12 trae descripcion_pi
    Y cada indicador de la ruta 12 conserva su lista cerrada de claves

  @spec021 @corte1 @US-241
  Escenario: La ruta 13 trae solo su lista cerrada de claves con la descripción del PI
    Dado que "docente.varias@example.invalid" tiene la sesión iniciada con rol "PROFESOR"
    Y que "sintetico_20262_450002_412.xlsx" está subido a la sección 412 con respuesta 201 y su carga_id
    Cuando se envía GET /api/cargas/{carga_id}/indicadores
    Entonces cada indicador trae 20 claves, las 19 anteriores más descripcion_pi
    Y descripcion_pi es un texto del catálogo y no un nombre, un código ni un correo de estudiante
    Y con ABET_FRONT_RAIZ, el ejemplo 13.2 de docs/03-api/contrato.md del Front trae las mismas 20 claves

  @spec021 @corte1 @US-240 @delegado_a_vitest
  Escenario: Bajo el título de cada PI se lee qué mide, antes del hallazgo
    Dado el docente410@example.invalid con la 410 de 450002 publicada y la ruta 13 con descripcion_pi
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el panel de 5.1 lleva, entre «5.1 · Oportunidad de mejora» y su hallazgo, el rótulo «Qué mide el PI 5.1» y debajo «Contribuye al cumplimiento de tareas y metas del equipo»
    Y la descripción va en 16 px y el hallazgo en 14 px, y el rótulo va en el gris de las notas
    Y el rótulo y la descripción van en párrafos, y el panel conserva un solo encabezado

  @spec021 @corte1 @US-240 @delegado_a_vitest
  Escenario: Un PI sin dato también dice qué mide
    Dado el docente410@example.invalid con la 410 de 450002 publicada con la columna 5.3 vacía en todas las filas
    Cuando abre «Resultado de la carga» de esa carga y elige la pestaña de 5.3
    Entonces el panel de 5.3 dice «Qué mide el PI 5.3» y debajo «Favorece un entorno colaborativo e inclusivo y ejerce liderazgo compartido cuando corresponde»

  @spec021 @corte1 @US-240 @delegado_a_vitest
  Escenario: La coordinación lee qué mide cada PI en lo declarado
    Dado una cuenta COORDINADOR de Ambiental sin puede_editar y la 410 de 450002 con una declaración vigente
    Cuando abre «Resultado de la carga» de esa carga
    Entonces el bloque de lectura de 5.1 dice «Qué mide el PI 5.1» y debajo «Contribuye al cumplimiento de tareas y metas del equipo», entre su título y su hallazgo

  @spec021 @corte1 @US-240 @delegado_a_vitest
  Esquema del escenario: Con un Back anterior sin la descripción, el panel queda como hoy
    Dado la respuesta simulada de la ruta 13 de la 410 <caso>
    Cuando el profesor abre «Resultado de la carga» de esa carga
    Entonces el panel de 5.1 lleva su título y, a continuación, su hallazgo
    Y ningún panel dice «Qué mide el PI»
    Y ninguna parte del análisis dice «undefined» ni «null»

    Ejemplos:
      | caso                          |
      | sin la clave descripcion_pi   |
      | con descripcion_pi nulo       |

  @spec021 @corte1 @US-240 @playwright
  Escenario: La descripción más larga cabe a 375 px sin desplazar la página a lo ancho
    Dado la API simulada con una carga de Industrial que mide el PI 2.3, cuya descripción tiene 240 caracteres
    Cuando el profesor abre «Resultado de la carga» de esa carga a 375 px de ancho
    Entonces la descripción de 2.3 se lee entera bajo su título
    Y la página no se desplaza a lo ancho
