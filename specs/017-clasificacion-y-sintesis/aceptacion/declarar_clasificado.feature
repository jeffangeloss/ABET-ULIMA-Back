# language: es
#
# Escenarios de aceptación de US-146 de la spec 017-clasificacion-y-sintesis (épica EP-17, propuesta). La ruta 16 copia
# las categorías del borrador a la declaración, exige la clasificación cuando la variable EXIGIR_CLASIFICACION vale 1, y
# el R-17 sale igual con o sin categorías. La exigencia se enciende en dos pasos (AD-195) para que un Front anterior no
# reciba un 422 que no puede resolver.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000099.
#
# Vocabulario de los pasos.
# - La base, las cuentas y las cargas son las de borrador_clasificado.feature.
# - EXIGIR_CLASIFICACION es una variable de entorno del Back. Vale 0 si falta o dice 0, y 1 si dice 1. Cualquier otro
#   valor impide el arranque con un mensaje que nombra la variable. Ajustes.desde_entorno() la lee y la valida una sola vez
#   y la ruta lee ajustes_de(request).exigir_clasificacion, así que la prueba la cambia construyendo Ajustes con otro
#   entorno y no con monkeypatch de os.environ.
# - «Sin clasificar» es una declaración con las dos listas vacías en un PI, sea de antes de V1_17 o de la bandera apagada.
# - El mensaje nuevo es «Clasifique la causa y la acción de cada indicador con al menos una categoría.» (propuesta).
# - «Las partes del zip» del R-17 son las partes del libro .xlsx menos docProps/core.xml, que lleva la hora de creación.

Característica: Declarar con la clasificación de cada PI
  Como coordinación que sintetiza, quiero que ninguna declaración nueva llegue sin categorías cuando se enciende la
  exigencia, y como profesor quiero que mi R-17 no cambie, para que los conteos del R-18 cubran todos los PI declarados
  sin tocar la plantilla oficial.

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Con la exigencia encendida, declarar con un PI sin clasificar responde 422
    Dado que EXIGIR_CLASIFICACION vale 1 y el borrador de la 410 trae causa y acción en 5.1, 5.2 y 5.3 y categorías solo en 5.1 y 5.2
    Cuando "docente410@example.invalid" declara la versión vigente del borrador
    Entonces la ruta 16 responde 422 con "Clasifique la causa y la acción de cada indicador con al menos una categoría."
    Y no se inserta ninguna fila en abet.mejora_declaracion ni en abet.mejora_declaracion_pi

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Con la exigencia encendida, una sola lista vacía en un PI también responde 422
    Dado que EXIGIR_CLASIFICACION vale 1 y el borrador de la 410 trae en 5.3 categorias_causa ["CONTENIDO"] y categorias_accion vacía
    Cuando "docente410@example.invalid" declara la versión vigente del borrador
    Entonces la ruta 16 responde 422 con "Clasifique la causa y la acción de cada indicador con al menos una categoría."

  @spec017 @corte1 @US-146 @SC-017
  Escenario: El 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida
    Dado que EXIGIR_CLASIFICACION vale 1
    Cuando "docente410@example.invalid" declara un borrador sin la acción de 5.2 y sin categorías, y después otro completo y sin categorías cuyo texto no cabe en el R-17
    Entonces la primera declaración responde 422 con "Complete la causa y la acción de cada indicador."
    Y la segunda responde 422 con el mensaje de la clasificación y no con el de la cabida

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Con la exigencia encendida, la declaración guarda las categorías de cada PI, también en una buena práctica
    Dado que EXIGIR_CLASIFICACION vale 1 y la 412 de 450002 tiene 5.1 y 5.3 BUENA_PRACTICA y 5.2 OPORTUNIDAD_MEJORA
    Y que el borrador de la 412 clasifica la causa y la acción de los tres PI
    Cuando "docente.varias@example.invalid" declara
    Entonces la ruta 16 responde 201
    Y cada indicador de la respuesta trae categorias_causa y categorias_accion en el orden del catálogo
    Y la ruta 14 devuelve en declaracion las categorías de los tres PI, con su tipo

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Con la exigencia apagada, declarar sin categorías se admite y deja las listas vacías
    Dado que EXIGIR_CLASIFICACION vale 0 y el borrador de la 410 trae causa y acción en los tres PI y ninguna categoría
    Cuando "docente410@example.invalid" declara
    Entonces la ruta 16 responde 201
    Y la ruta 14 devuelve en declaracion las dos listas vacías en cada PI

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Con la exigencia apagada, un PI con una sola lista llena responde el mismo 422
    Dado que EXIGIR_CLASIFICACION vale 0 y el borrador de la 410 trae en 5.1 categorias_causa ["ALUMNOS"] y categorias_accion vacía
    Cuando "docente410@example.invalid" declara
    Entonces la ruta 16 responde 422 con "Clasifique la causa y la acción de cada indicador con al menos una categoría."
    Y no se inserta ninguna declaración

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Una declaración a medias que la API deja pasar y el CHECK rechaza sale como 422 y no como 500
    Dado que la revisión de la API de la clasificación está desactivada en la prueba y el borrador trae una sola lista llena
    Cuando "docente410@example.invalid" declara
    Entonces la ruta 16 responde 422 con el mensaje de la clasificación
    Y el registro del servidor guarda el SQLSTATE y la restricción ck_mejora_declaracion_pi_clasificacion y no el texto

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Reclasificar es declarar otra vez y la declaración anterior sigue guardada
    Dado que la 410 tiene una declaración sin clasificar y "docente410@example.invalid" guarda un borrador con categorías en los tres PI
    Cuando declara la versión del borrador
    Entonces la ruta 16 responde 201 y la declaración vigente es la nueva
    Y la declaración anterior sigue en la base con sus filas sin cambios

  @spec017 @corte1 @US-146 @SC-017
  Escenario: Una declaración anterior a V1_17 se lee con las listas vacías y sin otro cambio de forma
    Dado que la 410 tiene una declaración hecha antes de V1_17
    Cuando "docente410@example.invalid" pide la ruta 14
    Entonces declaracion trae categorias_causa y categorias_accion vacías en cada PI
    Y las demás claves de la respuesta son las de la spec 016 más categorias

  @spec017 @corte1 @US-146 @SC-017
  Escenario: EXIGIR_CLASIFICACION con un valor ajeno impide el arranque
    Dado que EXIGIR_CLASIFICACION vale "si"
    Cuando la aplicación arranca
    Entonces el arranque falla con un mensaje que nombra EXIGIR_CLASIFICACION y sus valores 0 y 1

  @spec017 @corte1 @US-146 @SC-017
  Escenario: EXIGIR_CLASIFICACION vacía o en blanco equivale a 0
    Dado que EXIGIR_CLASIFICACION vale "" o "   "
    Cuando la aplicación arranca
    Entonces el arranque no falla y la exigencia de clasificar vale 0
    Y la copia literal de .env.example arranca con la exigencia en 0

  @spec017 @corte1 @US-146 @SC-018
  Escenario: El R-17 de una declaración clasificada sale igual celda por celda que el de una sin clasificar
    Dado que dos cargas inventadas idénticas de la 410 declaran el mismo texto, una con categorías en sus tres PI y otra sin ellas
    Cuando "docente410@example.invalid" descarga el R-17 de cada una
    Entonces las partes de los dos libros, menos docProps/core.xml, son iguales byte por byte
    Y los recuadros A y B traen solo la causa y la acción de cada PI, sin los nombres de las categorías

  @spec017 @corte1 @US-146 @SC-018
  Escenario: El texto oficial NO_LOGRADO del R-17 no cambia
    Dado que abet_carga/r17.py define LOGRADO y NO_LOGRADO
    Cuando la prueba compara NO_LOGRADO con el texto de la spec 016
    Entonces NO_LOGRADO termina en «una buena oportunidad para mejorar» y no trae «inicie el proceso de mejora»

  @spec017 @corte1 @US-146 @SC-034
  Escenario: Un Front anterior, sin categorías, declara con la exigencia apagada y recibe el 422 con la encendida
    Dado que un cliente que no envía categorías guarda un borrador completo en la 410
    Cuando declara con EXIGIR_CLASIFICACION igual a 0 y después con EXIGIR_CLASIFICACION igual a 1
    Entonces la primera declaración responde 201 con las listas vacías
    Y la segunda responde 422 con el mensaje de la clasificación

  @spec017 @corte1 @US-146 @SC-033
  Escenario: El 422 de la clasificación y el registro no repiten el texto ni las categorías
    Dado que EXIGIR_CLASIFICACION vale 1 y el borrador de la 410 tiene un PI sin categorías
    Cuando "docente410@example.invalid" declara y la ruta 16 responde 422
    Entonces la respuesta trae solo el detail del contrato
    Y las líneas del registro de abet.api de esa petición no contienen la causa, la acción ni los códigos de categoría
