# language: es
#
# Escenarios de aceptación de US-145 y US-147 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). Las rutas
# 14 y 15 guardan y devuelven las categorías de la causa y de la acción de cada PI del borrador, con 422 y nunca 500
# ante un valor ajeno, y la carga que reemplaza hereda las categorías junto con el texto que clasifican.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cuentas y las cargas son las de specs/005-oportunidades-de-mejora/aceptacion/declaracion.feature. La
#   410 de 450002 da con R-2026-BORRADOR 63,6 %, 63,6 % y 72,7 % en 5.1, 5.2 y 5.3, los tres OPORTUNIDAD_MEJORA, y la
#   412 da 81,8 %, 54,5 % y 90,9 %, con 5.1 y 5.3 BUENA_PRACTICA y 5.2 OPORTUNIDAD_MEJORA.
# - Los textos son los inventados de esa spec. La causa de 5.1 de la 410 es «La entrega coincidió con la semana de
#   parciales.» y su acción es «Mover la entrega a la semana 10 y revisar el avance en clase.».
# - «el catálogo» es el de base_y_catalogo.feature. Una lista se escribe como arreglo JSON de códigos.
# - La ruta 15 es PUT /api/cargas/{carga_id}/mejora/borrador y la 14 es GET /api/cargas/{carga_id}/mejora.
# - Los mensajes nuevos son «La categoría no pertenece al catálogo.» y «Cada categoría va una sola vez en cada lista.»
#   (propuesta). Ninguno repite el valor recibido.

Característica: El borrador guarda las categorías de cada PI
  Como profesor de una sección con carga publicada, quiero marcar una o más categorías en la causa y en la acción de
  cada PI, y quiero que la carga que reemplaza a la mía las herede con su texto, para que la coordinación sintetice sin
  leer cada texto y yo no clasifique dos veces.

  @spec017 @corte1 @US-145 @SC-016
  Escenario: El profesor guarda categorías en la causa y en la acción y la ruta 14 las devuelve en el orden del catálogo
    Dado que "docente410@example.invalid" tiene la sesión iniciada y la 410 de 450002 tiene una carga PUBLICADA
    Cuando guarda el borrador con version 0, el PI 5.1 con su causa, su acción, categorias_causa ["ALUMNOS"] y categorias_accion ["METODOLOGIA", "CONTENIDO"]
    Entonces la ruta 15 responde 200 con la versión 1
    Y la ruta 14 devuelve para 5.1 categorias_causa ["ALUMNOS"] y categorias_accion ["CONTENIDO", "METODOLOGIA"]

  @spec017 @corte1 @US-145 @SC-016
  Escenario: Una clave de categorías ausente deja la lista vacía
    Dado que el borrador de la 410 trae para 5.1 las dos listas llenas
    Cuando "docente410@example.invalid" guarda la versión 1 con el PI 5.1 sin las claves de categorías
    Entonces la ruta 15 responde 200
    Y la ruta 14 devuelve para 5.1 las dos listas vacías y el mismo texto

  @spec017 @corte1 @US-145 @SC-016
  Escenario: El borrador admite un PI con texto y sin categoría
    Dado que la 410 de 450002 tiene una carga PUBLICADA
    Cuando "docente410@example.invalid" guarda el borrador con causa y acción en 5.2 y las dos listas vacías
    Entonces la ruta 15 responde 200

  @spec017 @corte1 @US-145 @SC-016
  Escenario: Un PI ausente del cuerpo queda con sus categorías vacías
    Dado que el borrador de la 410 trae las dos listas llenas en 5.1 y en 5.2
    Cuando "docente410@example.invalid" guarda la versión 1 con solo el PI 5.1
    Entonces la ruta 14 devuelve para 5.2 la causa, la acción y las dos listas vacías

  @spec017 @corte1 @US-145 @SC-016
  Esquema del escenario: Una lista inválida se rechaza con 422, sin repetir el valor y sin cambiar nada
    Dado que "docente410@example.invalid" tiene la sesión iniciada y el borrador de la 410 está en la versión 1
    Cuando guarda la versión 1 con categorias_causa igual a <lista>
    Entonces la ruta 15 responde 422 con el detail <mensaje>
    Y el borrador de la carga no cambia y su versión sigue en 1
    Y el detail no contiene el valor recibido

    Ejemplos:
      | lista                                                       | mensaje                                         |
      | ["INFRAESTRUCTURA"]                                         | La categoría no pertenece al catálogo.          |
      | ["alumnos"]                                                 | La categoría no pertenece al catálogo.          |
      | ["ALUMNOS", "ALUMNOS"]                                      | Cada categoría va una sola vez en cada lista.   |
      | ["ALUMNOS", "CONTENIDO", "METODOLOGIA", "ARTICULACION_CURRICULAR", "ALUMNOS"] | Cada categoría va una sola vez en cada lista. |
      | "ALUMNOS"                                                   | La petición no tiene la forma esperada.         |
      | [1]                                                         | La petición no tiene la forma esperada.         |
      | null                                                        | La petición no tiene la forma esperada.         |

  @spec017 @corte1 @US-145 @SC-016
  Escenario: La forma de las categorías se revisa antes del 409 de una carga no publicada
    Dado que la carga de la 411 está RECHAZADA y "docente411@example.invalid" es su profesor
    Cuando guarda el borrador con categorias_causa ["INFRAESTRUCTURA"]
    Entonces la ruta 15 responde 422 con "La categoría no pertenece al catálogo."
    Y no responde el 409 de la carga no publicada

  @spec017 @corte1 @US-145 @SC-016
  Escenario: Una categoría que la API deja pasar y el CHECK rechaza sale como 422 y no como 500
    Dado que la validación de la API de las categorías está desactivada en la prueba
    Cuando "docente410@example.invalid" guarda el borrador con categorias_causa ["INFRAESTRUCTURA"]
    Entonces la ruta 15 responde 422 con "La categoría no pertenece al catálogo."
    Y el registro del servidor guarda el SQLSTATE y la restricción y no el valor

  @spec017 @corte1 @US-145 @SC-016
  Escenario: El borrador de una carga que ya no está PUBLICADA devuelve las categorías sueltas
    Dado que el borrador de la 410 trae para 5.2 categorias_causa ["ALUMNOS"] y ninguna causa ni acción
    Y la carga de la 410 ya no está PUBLICADA porque otra la reemplaza
    Cuando "docente410@example.invalid" pide GET /api/cargas/{carga_id}/mejora de la carga reemplazada
    Entonces el borrador trae 5.2 con categorias_causa ["ALUMNOS"] y causa y acción nulas
    Y la carga que reemplaza no hereda esa categoría, porque no tiene su texto (J-117)

  @spec017 @corte1 @US-145 @SC-016
  Escenario: Dos pestañas con la misma versión no se pisan las categorías
    Dado que el borrador de la 410 está en la versión 2 con categorias_causa ["ALUMNOS"] en 5.1
    Cuando una pestaña guarda la versión 2 con categorias_causa ["CONTENIDO"] y otra guarda la versión 2 con categorias_causa ["METODOLOGIA"]
    Entonces una responde 200 y la otra responde 409 con «Otra pestaña guardó un texto más reciente.»
    Y el 409 trae el borrador guardado con sus categorías

  @spec017 @corte1 @US-145 @SC-016
  Escenario: La coordinación que no dicta la sección no recibe las categorías del borrador
    Dado que el borrador de la 410 tiene categorías y "direccion.amb@example.invalid" no dicta esa sección
    Cuando la coordinación pide la ruta 14 de la 410
    Entonces borrador es nulo y puede_editar es falso
    Y declaracion, si existe, trae las categorías declaradas

  @spec017 @corte1 @US-147 @SC-019
  Escenario: La carga que reemplaza hereda el texto y las categorías con el tipo de su semáforo
    Dado que la carga A de la 410 tiene una declaración vigente con categorias_causa ["ALUMNOS"] y categorias_accion ["METODOLOGIA"] en 5.1
    Y que la carga B de la 410 reemplaza a A y no tiene borrador ni declaración
    Cuando "docente410@example.invalid" pide la ruta 14 de la carga B
    Entonces borrador trae para 5.1 el texto y las dos listas de la declaración de A, con version 0 y heredado_de igual a A
    Y la herencia no escribe nada en la base

  @spec017 @corte1 @US-147 @SC-019
  Escenario: La herencia desde una declaración sin clasificar trae las listas vacías
    Dado que la carga A de la 410 tiene una declaración hecha antes de V1_17
    Y que la carga B de la 410 la reemplaza sin borrador
    Cuando "docente410@example.invalid" pide la ruta 14 de la carga B
    Entonces borrador trae el texto heredado y categorias_causa y categorias_accion vacías en cada PI

  @spec017 @corte1 @US-147 @SC-019
  Escenario: Una categoría sin su texto no se hereda
    Dado que el borrador de la carga A trae para 5.1 categorias_causa ["ALUMNOS"] con la causa nula y acción con texto y categorias_accion ["CONTENIDO"]
    Y que la carga B la reemplaza sin borrador ni declaración
    Cuando "docente410@example.invalid" pide la ruta 14 de la carga B
    Entonces borrador trae para 5.1 categorias_causa vacía, la acción heredada y categorias_accion ["CONTENIDO"]

  @spec017 @corte1 @US-147 @SC-019
  Escenario: Si el tipo del PI cambia las categorías se heredan igual que el texto
    Dado que la carga A declara 5.3 como OPORTUNIDAD_MEJORA con categorias_causa ["CONTENIDO"]
    Y que la carga B, con otras cifras, deja 5.3 como BUENA_PRACTICA
    Cuando "docente410@example.invalid" pide la ruta 14 de la carga B
    Entonces borrador trae 5.3 con tipo BUENA_PRACTICA, el texto de A y categorias_causa ["CONTENIDO"] (J-120)

  @spec017 @corte1 @US-147 @SC-019
  Escenario: Sin declaración se heredan las categorías del borrador de la carga anterior
    Dado que la carga A no tiene declaración y su borrador trae texto y categorías en 5.1
    Y que la carga B la reemplaza
    Cuando "docente410@example.invalid" pide la ruta 14 de la carga B
    Entonces borrador trae el texto y las categorías del borrador de A

  @spec017 @corte1 @US-147 @SC-019
  Escenario: La coordinación que reemplaza no ve el texto ni las categorías heredadas
    Dado que "direccion.amb@example.invalid" reemplaza la carga de la 410 y la carga anterior tiene declaración con categorías
    Cuando la coordinación pide la ruta 14 de la carga nueva
    Entonces borrador es nulo y la respuesta no trae las categorías del texto heredado
