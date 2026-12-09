# language: es
#
# Escenarios de aceptación de US-167 de la spec 018-activacion-por-enlace (épica EP-18). Jefferson genera los enlaces de
# activación con db/herramientas/generar_enlaces.py a partir de una lista de correos. Sin --aplicar la herramienta es una
# corrida en seco que informa el estado de cada cuenta sin escribir nada y sin ningún token.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - Las corridas automáticas de la herramienta usan --local, contra la copia del escenario del clúster desechable de
#   tests/cluster_desechable.py con DATABASE_URL, y nunca contra Neon ni el Windows de Jefferson. El camino por el Windows
#   se prueba en entorno_y_ramas.feature con un doble de subprocess.run.
# - Cada correo en la salida va seguido de su estado. Los estados son SIN_CONTRASENA, CON_CONTRASENA, ENLACE_PENDIENTE
#   (con la hora de Lima de expira_en en el formato AAAA-MM-DD HH:MM), ENLACE_USADO, DADA_DE_BAJA y SIN_CUENTA.
# - La salida termina con «Corrida en seco. No se guardó nada.» sin --aplicar.
# - Las marcas de rechazo son ENLACES_ENTORNO, ENLACES_SIN_CUENTA, ENLACES_CON_CLAVE, ENLACES_ARGUMENTOS y
#   ENLACES_SALIDA, al comienzo del mensaje. Un rechazo de la base sale con el código 1. Un rechazo antes de abrir
#   la conexión (argumentos y salida) sale con el código 2.
# - Un correo en un rechazo se nombra por su posición en la lista y nunca se repite.
# - "El dueño" ve acceso.enlace_activacion con el usuario de Flyway de la copia desechable.
# - Horas relativas a la hora de la base. Cada fila que fija usado_en fija también creado_en.

Característica: Jefferson genera los enlaces de una lista con una corrida en seco
  Como administrador técnico, quiero ver en seco el estado de cada cuenta de una lista y después generar sus enlaces
  personales, para revisar el lote antes de que la base cambie y para dejar de conocer las contraseñas de las personas.

  Antecedentes:
    Dado la copia desechable de la base con V1_18 aplicada
    Y la cuenta activa "docente410@example.invalid" con rol PROFESOR y sin fila en acceso.credencial
    Y la cuenta activa "docente411@example.invalid" con rol PROFESOR y una credencial
    Y la cuenta activa "coordinacion@example.invalid" con rol COORDINADOR y sin fila en acceso.credencial

  @spec018 @corte1 @US-167 @SC-045
  Escenario: Sin --aplicar la herramienta no escribe nada
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid,docente411@example.invalid"
    Entonces la salida termina con el código 0
    Y la salida contiene la línea "docente410@example.invalid SIN_CONTRASENA"
    Y la salida contiene la línea "docente411@example.invalid CON_CONTRASENA"
    Y la última línea es "Corrida en seco. No se guardó nada."
    Y acceso.enlace_activacion sigue con 0 filas
    Y no se crea ningún archivo ni carpeta
    Y la salida no contiene ningún token ni ninguna dirección con "#/activar"

  @spec018 @corte1 @US-167 @SC-045
  Esquema del escenario: La corrida en seco dice el estado de cada cuenta
    Dado la cuenta "docente410@example.invalid" en el estado "<estado>"
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid"
    Entonces la salida contiene la línea "<linea>"
    Y la salida termina con el código 0

    Ejemplos:
      | estado                                                          | linea                                                                  |
      | activa sin credencial ni enlace                                 | docente410@example.invalid SIN_CONTRASENA                              |
      | activa con credencial                                           | docente410@example.invalid CON_CONTRASENA                              |
      | activa con un enlace pendiente que vence en 2 días              | docente410@example.invalid ENLACE_PENDIENTE hasta la hora de Lima de expira_en |
      | activa con un enlace usado hace 1 día y su credencial           | docente410@example.invalid ENLACE_USADO                                |
      | dada de baja con activo igual a false                           | docente410@example.invalid DADA_DE_BAJA                                |
      | que no existe                                                   | docente410@example.invalid SIN_CUENTA                                  |

  @spec018 @corte1 @US-167 @SC-045
  Escenario: La corrida en seco no se detiene por una cuenta que --aplicar rechazaría
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid,desconocido@example.invalid,docente411@example.invalid"
    Entonces la salida termina con el código 0
    Y la salida contiene la línea "desconocido@example.invalid SIN_CUENTA"
    Y la última línea es "Corrida en seco. No se guardó nada."

  @spec018 @corte1 @US-167 @SC-045
  Escenario: Con --aplicar cada cuenta sin contraseña recibe su enlace
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid,coordinacion@example.invalid --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces la salida termina con el código 0
    Y acceso.enlace_activacion tiene 2 filas, una por cuenta, con usado_en nulo, anulado_en nulo y expira_en igual a creado_en más 7 días
    Y el hash_token de cada fila es el SHA-256 del token de su archivo
    Y ninguna fila de acceso.credencial ni de acceso.sesion cambia

  @spec018 @corte1 @US-167 @SC-045
  Escenario: Una cuenta COORDINADOR recibe enlace como una cuenta PROFESOR
    Cuando Jefferson corre "generar_enlaces.py --local --correos coordinacion@example.invalid --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces acceso.enlace_activacion tiene 1 fila de "coordinacion@example.invalid"
    Y el enlace activa la cuenta con el rol COORDINADOR

  @spec018 @corte1 @US-167 @SC-045
  Escenario: Una cuenta dada de baja o inexistente rechaza toda la corrida sin escribir
    Dado "docente411@example.invalid" con activo igual a false
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid,docente411@example.invalid --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces la salida termina con el código 1
    Y el error comienza con "ENLACES_SIN_CUENTA" y nombra el correo número 2 por su posición, sin repetirlo
    Y acceso.enlace_activacion tiene 0 filas, también la de "docente410@example.invalid"
    Y no se crea ningún archivo

  @spec018 @corte1 @US-167 @SC-045
  Escenario: Un correo que no existe se rechaza igual y no crea la cuenta
    Cuando Jefferson corre "generar_enlaces.py --local --correos desconocido@example.invalid --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces la salida termina con el código 1
    Y el error comienza con "ENLACES_SIN_CUENTA"
    Y acceso.usuario_autorizado no cambia de conteo

  @spec018 @corte1 @US-167 @SC-045
  Escenario: Una cuenta con contraseña se rechaza sin la bandera --incluir-con-clave
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid,docente411@example.invalid --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces la salida termina con el código 1
    Y el error comienza con "ENLACES_CON_CLAVE", nombra el correo número 2 por su posición y dice que use "--incluir-con-clave"
    Y acceso.enlace_activacion tiene 0 filas
    Y la credencial de "docente411@example.invalid" no cambia

  @spec018 @corte1 @US-167 @SC-045
  Escenario: Con --incluir-con-clave la cuenta recibe enlace y conserva su contraseña y su sesión hasta usarlo
    Dado "docente411@example.invalid" con una sesión vigente
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente411@example.invalid --incluir-con-clave --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces acceso.enlace_activacion tiene 1 fila pendiente de esa cuenta
    Y la credencial conserva su hash y su actualizado_en
    Y la sesión vigente sigue abierta hasta que el enlace se use

  @spec018 @corte1 @US-167 @SC-045
  Esquema del escenario: Un argumento inválido se rechaza antes de abrir ninguna conexión
    Cuando Jefferson corre "generar_enlaces.py <argumentos>"
    Entonces la salida termina con el código 2
    Y el error comienza con "ENLACES_ARGUMENTOS"
    Y no se abre ninguna conexión a la base

    Ejemplos:
      | argumentos                                                                               |
      | --local --correos ""                                                                     |
      | --local --correos docente410@example.invalid,docente410@example.invalid                  |
      | --local --correos docente410.example.invalid                                             |
      | --local --correos docente410@example.invalid --dias 0                                    |
      | --local --correos docente410@example.invalid --dias 15                                   |
      | --local --correos docente410@example.invalid --dias siete                                |
      | --local --correos docente410@example.invalid --aplicar                                   |

  @spec018 @corte1 @US-167 @SC-045
  Escenario: La herramienta exige una sola fuente de conexión y una lista de correos
    Cuando Jefferson corre "generar_enlaces.py --correos docente410@example.invalid"
    Y Jefferson corre "generar_enlaces.py --local --rama develop --correos docente410@example.invalid"
    Entonces las dos salidas terminan con el código 2
    Y ninguna abre una conexión a la base

  @spec018 @corte1 @US-167 @SC-045
  Esquema del escenario: La herramienta no ofrece fuentes de cuentas distintas de la lista
    Cuando Jefferson corre "generar_enlaces.py --local <opcion>"
    Entonces la salida termina con el código 2
    Y el error dice "unrecognized arguments"

    Ejemplos:
      | opcion                                    |
      | --programacion /ruta/programacion.csv     |
      | --periodo 2026-2                          |

  @spec018 @corte1 @US-167 @SC-045
  Esquema del escenario: --dias fija la vigencia entre 1 y 14 días
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --dias <dias> --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces la salida termina con el código 0
    Y expira_en de la fila es creado_en más <dias> días

    Ejemplos:
      | dias |
      | 1    |
      | 14   |

  @spec018 @corte1 @US-167 @SC-045
  Escenario: La herramienta no crea cuentas ni reactiva las dadas de baja
    Dado "docente411@example.invalid" con activo igual a false
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente411@example.invalid --aplicar --salida RUTA_ABSOLUTA_FUERA_DE_GIT"
    Entonces la salida termina con el código 1
    Y "docente411@example.invalid" sigue con activo igual a false
