# language: es
#
# Escenarios de aceptación de US-112 de la spec 012-zip-r17-coordinacion (épica EP-12, propuesta). P7 «Avance del
# registro» ofrece en el bloque de cada curso el .zip de la ruta 19 y dice dónde y cómo subirlo al Portafolio de
# Medición, porque «Cargar paquete ZIP» descomprime el .zip en la carpeta donde el usuario está parado.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid.
#
# Vocabulario de los pasos.
# - Los escenarios de pantalla los prueba Vitest en el Front con respuestas simuladas de las rutas 17 y 19 y llevan
#   @delegado_a_vitest, y el de Playwright lleva @playwright y corre en el clúster desechable de scripts/api_local.sh.
# - P7 escribe las cifras de la ruta 17 y no las recalcula.
# - Los textos marcados «(propuesta)» los fija la revisión de la spec y viven en docs/01-arquitectura/frontend.md.

Característica: P7 ofrece el .zip de los R-17 del curso
  Como coordinación, quiero descargar el .zip desde el avance del registro y saber dónde subirlo, para no crear copias
  en la carpeta equivocada de la Colección.

  # (enmendado) Enmendado el 2026-12-15 por la spec 024 (T512, J-197): el bloque ofrece un botón por SO y no el del curso entero; lo prueba pantalla_zip_por_so_en_p7.feature. El título de este escenario no cambia.
  @spec012 @US-112 @delegado_a_vitest
  Escenario: El bloque del curso cuenta los R-17 listos y ofrece el botón
    Dado la respuesta de la ruta 17 con la 701 y la 702 de 5643 con r17 listo y la 703 y la 704 sin él
    Cuando la coordinación abre P7 en 2026-1
    Entonces el bloque de 5643 dice «2 de 4 secciones con R-17 listo.» (propuesta)
    Y trae el botón «Descargar los R-17 del curso (.zip)» (propuesta)

  # Cambio del 2026-12-10 (spec 020, G2-139, G4-225). El motivo de la declaración dice «Declaración pendiente.», como la hoja
  # «Constancia» del R-18. El título del escenario no cambia. Su paso decía, hasta el 2026-12-09, «Falta la declaración del análisis.».
  @spec012 @US-112 @delegado_a_vitest
  Escenario: Cada sección sin R-17 listo dice por qué
    Dado la misma respuesta de la ruta 17 con la 703 en DECLARACION_PENDIENTE y la 704 en SIN_CARGA_PUBLICADA
    Cuando la coordinación abre P7 en 2026-1
    Entonces la 703 dice «Declaración pendiente.» y la 704 dice «Sin carga publicada.» (propuesta)

  # (enmendado) Enmendado el 2026-12-15 por la spec 024 (T512, J-197): el botón de cada SO pide la ruta 19 con so y el nombre del .zip lleva «(SO N)»; el escenario de la 024 lo prueba. El título no cambia.
  @spec012 @US-112 @delegado_a_vitest
  Escenario: El botón descarga el .zip con su nombre y se deshabilita mientras espera
    Dado la respuesta de la ruta 19 con un .zip, filename R017_5643_2026-1.zip y filename* con «5643 QUÍMICA GENERAL.zip», demorada en la prueba
    Cuando la coordinación pulsa «Descargar los R-17 del curso (.zip)»
    Entonces el botón queda deshabilitado con «Preparando el .zip…» (propuesta)
    Y al llegar la respuesta P7 guarda el archivo «5643 QUÍMICA GENERAL.zip» y vuelve a habilitar el botón
  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). La respuesta traía solo el nombre R017_5643_2026-1.zip y P7 guardaba ese
  # archivo.

  @spec012 @US-112 @delegado_a_vitest
  Esquema del escenario: Un nombre de la cabecera que no cumple la lista cerrada no se usa
    Dado la respuesta de la ruta 19 de 5643 en 2026-1 con la cabecera <cabecera>
    Cuando la coordinación pulsa «Descargar los R-17 del curso (.zip)»
    Entonces P7 guarda el archivo <guardado>

    Ejemplos:
      | cabecera                                                                  | guardado                 |
      | attachment; filename="R017_5643_2026-1.zip"                               | R017_5643_2026-1.zip     |
      | attachment; filename="R017_5643_2026-1.zip"; filename*=UTF-8''..%2F..%2Fx.zip | R017_5643_2026-1.zip |
      | attachment; filename*=UTF-8''5643%20QU%C3%8DMICA%20GENERAL.exe            | R017_5643_2026-1.zip     |
      | attachment; filename*=UTF-8''5643%20QU%E0%A4%A                            | R017_5643_2026-1.zip     |
      | attachment; filename*=UTF-8''5643%5CQU%C3%8DMICA.zip                      | R017_5643_2026-1.zip     |

  @spec012 @US-112 @delegado_a_vitest
  Escenario: Un 409 o un 413 de la ruta 19 se muestra con su detalle
    Dado la respuesta 409 de la ruta 19 con «Ninguna sección del curso tiene R-17 listo en el periodo.»
    Cuando la coordinación pulsa el botón
    Entonces P7 muestra ese detalle junto al botón y no guarda ningún archivo

  # Cambio del 2026-12-10 (spec 020, G2-142). La indicación separa los dos pasos de Blackboard. El título del escenario no cambia. Su
  # paso decía, hasta el 2026-12-09, «Entre primero a esa carpeta, elija Cargar paquete ZIP y marque sobrescribir el archivo existente
  # con el mismo nombre.».
  @spec012 @US-112 @delegado_a_vitest
  Escenario: P7 dice dónde y cómo subir el .zip
    Dado la respuesta de la ruta 17 con la 701 de 5643 con r17 listo
    Cuando la coordinación abre P7 en 2026-1
    Entonces junto al botón dice «Suba el .zip en el Portafolio de Medición, dentro de la carpeta del curso de este periodo, que lleva el mismo nombre del .zip. Entre primero a esa carpeta y elija «Cargar paquete ZIP» o, en la versión nueva de Blackboard, «Cargar» y luego «Cargar y descomprimir». Después marque la casilla para sobrescribir el archivo existente con el mismo nombre. Cada sección queda en su propia carpeta. Si lo sube en otra carpeta, Blackboard crea ahí las carpetas de las secciones.» (propuesta)
  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). El texto decía «Suba el .zip en el Portafolio de Medición del curso de
  # coordinación de su carrera. Entre primero a esa carpeta y elija «Cargar paquete ZIP». Después marque la casilla para
  # sobrescribir el archivo existente con el mismo nombre. Si lo sube en otra carpeta, Blackboard crea ahí una copia.».
  # Cambio del 2026-12-15 tras T080 en Staging, con Learn 4001.9. El paso suma «Cargar» y luego «Cargar y descomprimir», el
  # nombre de la opción en esa versión. Decía «Entre primero a esa carpeta y elija «Cargar paquete ZIP».».
    Y no trae ningún enlace mientras D-63 siga abierta

  @spec012 @US-112 @delegado_a_vitest
  Escenario: Con R-17 provisionales P7 avisa que el provisional se borra a mano
    Dado la respuesta de la ruta 17 con la 701 de 5643 con r17.listo verdadero y r17.provisional verdadero
    Cuando la coordinación abre P7 en 2026-1
    Entonces P7 trae la franja «Estos R-17 son provisionales. Cuando se publique el definitivo, borre en Blackboard el archivo que termina en _PROVISIONAL.» (propuesta)

  @US-112 @spec012 @delegado_a_vitest
  Escenario: Con los R-17 listos definitivos P7 omite el aviso de provisionales
    Dado la respuesta de la ruta 17 con la 701 de 5643 con r17.listo verdadero y r17.provisional falso
    Y la 702 con r17.listo falso y r17.provisional null
    Cuando la coordinación abre P7
    Entonces P7 ofrece la descarga del .zip de 5643
    Y el bloque de 5643 no muestra el aviso de provisionales

  @spec012 @US-112 @delegado_a_vitest
  Escenario: Un curso sin R-17 listo no ofrece el botón
    Dado la respuesta de la ruta 17 con las cuatro secciones de 5643 sin r17 listo
    Cuando la coordinación abre P7 en 2026-1
    Entonces el bloque de 5643 dice «Ninguna sección del curso tiene R-17 listo.» (propuesta) y no trae el botón

  @spec012 @US-112 @delegado_a_vitest
  Escenario: El profesor no ve el botón
    Dado docente701@example.invalid con sesión
    Cuando abre sus pantallas
    Entonces ninguna trae el botón del .zip y P7 no está en su menú

  # (enmendado) Enmendado el 2026-12-15 por la spec 024 (T512, J-197): el humo baja los dos .zip de un curso de dos SO; lo prueba pantalla_zip_por_so_en_p7.feature. El título no cambia.
  @spec012 @US-112 @playwright
  Escenario: El humo descarga el .zip desde P7
    Dado el clúster desechable de scripts/api_local.sh con la siembra de Química y la 701 y la 702 con su R-17 listo
    Cuando coordinador.quimica@example.invalid entra, abre P7 en 2026-1 y pulsa «Descargar los R-17 del curso (.zip)»
    Entonces el navegador guarda «5643 QUÍMICA GENERAL.zip» en una carpeta temporal fuera del repositorio
    Y sus entradas son las de la 701 y la 702 en las carpetas «701/» y «702/» de su raíz
  # Enmienda del 2026-12-15 (pedido de Claudia León, D-62 cerrada). El navegador guardaba R017_5643_2026-1.zip y las entradas iban dentro de
  # «2026-1/5643 Química General/».
