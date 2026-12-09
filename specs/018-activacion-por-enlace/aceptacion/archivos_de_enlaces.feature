# language: es
#
# Escenarios de aceptación de US-168 de la spec 018-activacion-por-enlace (épica EP-18). La herramienta deja por cuenta
# un archivo con el enlace y el mensaje, fuera de git, con permisos 700 en la carpeta y 600 en cada archivo, y los borra
# cuando vencen. Nunca envía correos.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - Las corridas usan --local contra el clúster desechable y escriben en una carpeta temporal fuera de cualquier repositorio,
#   a la que los pasos llaman RAIZ_DE_SALIDA.
# - La carpeta de cada corrida es <RAIZ_DE_SALIDA>/<rama>_<AAAAMMDD-HHMM>/, con la hora de Lima de la corrida. Con --local
#   la rama se escribe "local".
# - El archivo de cada cuenta se llama <correo>.txt. La carpeta trae también resumen.csv con las columnas correo, expira_en
#   y archivo, donde expira_en está en hora de Lima y ninguna celda lleva un token ni una dirección.
# - Las horas del archivo salen de expira_en, que devuelve la base tras el INSERT, y no del reloj de la Mac.

Característica: Los enlaces quedan en archivos fuera de git con su mensaje y se limpian
  Como administrador técnico, quiero que la herramienta deje un archivo por profesor con su enlace y el texto del
  mensaje, fuera de git y con permisos cerrados, y que los borre al vencer, para copiar y enviar cada correo yo mismo sin
  que el sistema envíe nada ni quede un enlace vivo en mi disco.

  Antecedentes:
    Dado la copia desechable de la base con V1_18 aplicada
    Y la cuenta activa "docente410@example.invalid" con nombre "Profesor Inventado Uno" y sin fila en acceso.credencial
    Y la cuenta activa "docente411@example.invalid" sin nombre y sin fila en acceso.credencial

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Un archivo por cuenta con permisos 600 en una carpeta 700
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid,docente411@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la salida termina con el código 0
    Y la carpeta de la corrida tiene el modo 700
    Y existen los archivos de "docente410@example.invalid" y de "docente411@example.invalid" con la extensión ".txt" y el modo 600
    Y existe "resumen.csv" con el modo 600 y las columnas "correo,expira_en,archivo" sin ningún token ni ninguna dirección
    Y la herramienta comprobó esos modos antes de terminar

  @spec018 @corte1 @US-168 @SC-046
  Escenario: El archivo trae para, asunto, saludo, enlace, vencimiento y la instrucción de responder
    Dado la corrida con --aplicar de las dos cuentas hecha hacia RAIZ_DE_SALIDA
    Cuando se lee el archivo ".txt" de "docente410@example.invalid"
    Entonces la primera línea es "Para: docente410@example.invalid"
    Y la segunda línea es "Asunto: Active su cuenta de ABET ULIMA"
    Y el cuerpo saluda a "Profesor Inventado Uno"
    Y el cuerpo contiene una dirección con "/#/activar/"
    Y el cuerpo contiene la línea "El enlace vence el" seguida de la hora de Lima de expira_en y "y sirve una sola vez."
    Y el cuerpo contiene la línea "Si el enlace vence, responda a este correo para pedir uno nuevo."
    Y el cuerpo no contiene ninguna contraseña

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Una cuenta sin nombre se saluda con una fórmula general
    Dado la corrida con --aplicar de las dos cuentas hecha hacia RAIZ_DE_SALIDA
    Cuando se lee el archivo ".txt" de "docente411@example.invalid"
    Entonces el cuerpo saluda con "Estimado(a) docente"
    Y no contiene la palabra "None" ni "null"

  @spec018 @corte1 @US-168 @SC-046
  Escenario: El token viaja en el fragmento y no en la ruta ni en la consulta
    Dado la corrida con --aplicar de las dos cuentas hecha hacia RAIZ_DE_SALIDA
    Cuando se analiza la dirección del archivo de "docente410@example.invalid"
    Entonces la ruta es "/" y la consulta está vacía
    Y el fragmento empieza con "#/activar/" seguido de 43 caracteres de la familia URL-safe

  @spec018 @corte1 @US-168 @SC-046
  Escenario: La hora del archivo es la de la base en hora de Lima
    Dado la corrida con --aplicar de las dos cuentas hecha hacia RAIZ_DE_SALIDA
    Cuando se compara el vencimiento del archivo con expira_en de la fila de "docente410@example.invalid" convertido a America/Lima
    Entonces las dos horas coinciden hasta el minuto
    Y la línea del archivo y la columna expira_en de resumen.csv dicen lo mismo

  @spec018 @corte1 @US-168 @SC-046
  Escenario: La salida en pantalla nunca muestra un token ni una dirección
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA" y se captura la salida estándar y la de errores
    Entonces ninguna de las dos contiene el token de su archivo ni "#/activar"

  @spec018 @corte1 @US-168 @SC-046
  Esquema del escenario: Una salida que no cumple se rechaza antes de abrir la conexión
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida <salida>"
    Entonces la salida termina con el código 2
    Y el error comienza con "ENLACES_SALIDA"
    Y acceso.enlace_activacion sigue con 0 filas
    Y no se abre ninguna conexión a la base

    Ejemplos:
      | salida                                                  |
      | datos/enlaces                                           |
      | una carpeta con un directorio .git en un ancestro       |
      | una ruta cuya carpeta de corrida ya existe              |

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Una carpeta sin permiso de escritura se rechaza antes de conectarse
    Dado una carpeta de salida sin permiso de escritura
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RUTA_SIN_PERMISO"
    Entonces la salida termina con el código 2
    Y el error comienza con "ENLACES_SALIDA"
    Y acceso.enlace_activacion sigue con 0 filas

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Si la escritura falla después de guardar en la base la herramienta lo dice y se repite la corrida
    Dado que la escritura del archivo de "docente410@example.invalid" falla después del INSERT
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la salida termina con un código distinto de 0
    Y el error dice que los enlaces se guardaron en la base y que los archivos no se escribieron completos
    Y el error dice que repita la corrida con "--aplicar", que anula el enlace pendiente y genera otro
    Y el error no contiene ningún token

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Repetir la corrida tras la falla deja un solo enlace pendiente y un archivo completo
    Dado que una corrida anterior dejó un enlace pendiente de "docente410@example.invalid" sin archivo
    Cuando Jefferson repite "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces el enlace anterior queda con anulado_en distinto de nulo
    Y la cuenta tiene 1 enlace pendiente
    Y el archivo de la cuenta trae el enlace del pendiente nuevo

  @spec018 @corte1 @US-168 @SC-046
  Escenario: La herramienta no envía ningún correo
    Dado una prueba que hace fallar todo socket.socket.connect hacia una dirección de red
    Cuando Jefferson corre "generar_enlaces.py --local --correos docente410@example.invalid --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la corrida termina con el código 0
    Y no se intentó ninguna conexión a un servidor de correo ni a un proveedor de correo

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Limpiar borra las carpetas cuyos enlaces ya vencieron
    Dado dos carpetas de corrida bajo RAIZ_DE_SALIDA, la primera con todos los enlaces de su resumen.csv vencidos hace 1 día y la segunda con un enlace que vence en 2 días
    Cuando Jefferson corre "generar_enlaces.py --limpiar --salida RAIZ_DE_SALIDA"
    Entonces la salida termina con el código 0
    Y la primera carpeta ya no existe
    Y la segunda carpeta y sus archivos siguen con sus modos
    Y la salida dice cuántas carpetas borró sin nombrar correos

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Limpiar toca solo dentro de la carpeta de salida y no anula enlaces
    Dado un archivo ajeno "notas.txt" y una carpeta "otra" dentro de RAIZ_DE_SALIDA, y un enlace vencido pendiente en la base
    Cuando Jefferson corre "generar_enlaces.py --limpiar --salida RAIZ_DE_SALIDA"
    Entonces "notas.txt" y "otra" siguen en su lugar
    Y no se borra nada fuera de RAIZ_DE_SALIDA
    Y no se abre ninguna conexión a la base
    Y el enlace de la base conserva anulado_en nulo

  @spec018 @corte1 @US-168 @SC-046
  Escenario: Limpiar sin carpeta de salida o con una dentro de git se rechaza
    Cuando Jefferson corre "generar_enlaces.py --limpiar"
    Y Jefferson corre "generar_enlaces.py --limpiar --salida una carpeta con un directorio .git en un ancestro"
    Entonces las dos salidas terminan con el código 2 y el error comienza con "ENLACES_SALIDA"
