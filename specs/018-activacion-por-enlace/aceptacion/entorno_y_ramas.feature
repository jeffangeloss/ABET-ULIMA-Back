# language: es
#
# Escenarios de aceptación de US-169 de la spec 018-activacion-por-enlace (épica EP-18). generar_enlaces.py usa la
# dirección del Front que corresponde a la rama, comprueba la marca de entorno de la base y exige --confirmo-principal en
# la rama principal. La herramienta nueva no tiene la bandera de correos reales de la 016 ni una regla de dominio: la
# marca de entorno es la única guardia de la rama, y un correo de persona real viaja solo hacia la rama que le toca.
#
# Este archivo usa solo datos inventados.
#
# Vocabulario de los pasos.
# - La dirección de develop es "https://abet-ulima-front-git-develop-jeffangeloss-projects.vercel.app" y la de la rama
#   principal es "https://abet-ulima-front.vercel.app". El enlace es <dirección>/#/activar/<token>.
# - "El doble de subprocess.run" reemplaza a subprocess.run en la prueba, rechaza todo programa distinto de ssh y
#   guarda los argumentos y la entrada estándar. Ninguna corrida de esta feature toca Neon ni el Windows de Jefferson.
# - La marca es el comentario de la base que lee shobj_description, "abet.entorno=preview" en develop y
#   "abet.entorno=production" en la rama principal.
# - "Una persona real" se escribe "profesor.real@ejemplo.test", dominio reservado que no es example.invalid.

Característica: La herramienta respeta la marca de entorno, la dirección de cada rama y la confirmación de la principal
  Como administrador técnico, quiero que cada enlace use la dirección del Front de su rama y que la rama principal exija
  una confirmación, para que un enlace de develop nunca llegue a un profesor real como si fuera de Production y una
  corrida en Production no ocurra por descuido.

  Antecedentes:
    Dado la copia desechable de la base con V1_18 aplicada
    Y la cuenta activa "profesor.real@ejemplo.test" con rol PROFESOR y sin fila en acceso.credencial

  @spec018 @corte1 @US-169 @SC-047
  Escenario: develop usa la dirección de la vista previa
    Dado la marca "abet.entorno=preview" en la base
    Cuando se prueba la herramienta con --rama develop y el doble de subprocess.run que simula la base
    Entonces la dirección del archivo empieza con "https://abet-ulima-front-git-develop-jeffangeloss-projects.vercel.app/#/activar/"

  @spec018 @corte1 @US-169 @SC-047
  Escenario: La rama principal usa la dirección de Production
    Dado la marca "abet.entorno=production" en la base
    Cuando se prueba la herramienta con --rama principal --confirmo-principal y el doble de subprocess.run que simula la base
    Entonces la dirección del archivo empieza con "https://abet-ulima-front.vercel.app/#/activar/"

  @spec018 @corte1 @US-169 @SC-047
  Escenario: Con --local la dirección es la del Vite local salvo que se pase --url-front
    Cuando Jefferson corre "generar_enlaces.py --local --correos profesor.real@ejemplo.test --aplicar --salida RAIZ_DE_SALIDA"
    Entonces la dirección del archivo empieza con "http://localhost:5173/#/activar/"
    Y con "--url-front http://127.0.0.1:5173" empieza con "http://127.0.0.1:5173/#/activar/"

  @spec018 @corte1 @US-169 @SC-047
  Esquema del escenario: --url-front solo acepta https o un servidor local y solo con --local
    Cuando Jefferson corre "generar_enlaces.py <argumentos>"
    Entonces la salida termina con el código 2
    Y el error comienza con "ENLACES_ARGUMENTOS"
    Y no se abre ninguna conexión a la base

    Ejemplos:
      | argumentos                                                                                                 |
      | --local --correos profesor.real@ejemplo.test --url-front http://ejemplo.invalid                            |
      | --local --correos profesor.real@ejemplo.test --url-front ftp://localhost                                   |
      | --rama develop --correos profesor.real@ejemplo.test --url-front https://ejemplo.invalid                    |
      | --rama principal --confirmo-principal --correos profesor.real@ejemplo.test --url-front https://ejemplo.invalid |

  @spec018 @corte1 @US-169 @SC-047
  Escenario: La rama principal exige --confirmo-principal
    Cuando Jefferson corre "generar_enlaces.py --rama principal --correos profesor.real@ejemplo.test"
    Entonces la salida termina con el código 2
    Y el error comienza con "ENLACES_ARGUMENTOS" y dice que la rama principal exige "--confirmo-principal"
    Y no se abre ninguna conexión

  @spec018 @corte1 @US-169 @SC-047
  Esquema del escenario: La marca de la base debe corresponder a la rama
    Dado la base con la marca "<marca>"
    Cuando se prueba la herramienta con "<rama>" y el doble de subprocess.run que simula esa base
    Entonces la salida termina con el código 1
    Y el error comienza con "ENLACES_ENTORNO"
    Y acceso.enlace_activacion de esa base sigue sin filas nuevas
    Y no se crea ningún archivo

    Ejemplos:
      | rama                                  | marca                      |
      | --rama develop                        | abet.entorno=production    |
      | --rama develop                        | sin marca                  |
      | --rama principal --confirmo-principal | abet.entorno=preview       |
      | --rama principal --confirmo-principal | sin marca                  |

  @spec018 @corte1 @US-169 @SC-047
  Escenario: Un correo de persona real corre en la rama principal con la marca production sin más banderas
    Dado la marca "abet.entorno=production" en la base
    Cuando se prueba la herramienta con --rama principal --confirmo-principal --correos profesor.real@ejemplo.test --aplicar y el doble de subprocess.run que simula la base
    Entonces la corrida termina con el código 0
    Y la base recibe una fila nueva de acceso.enlace_activacion de esa cuenta

  @spec018 @corte1 @US-169 @SC-047
  Escenario: El camino por el Windows lleva las claves por la entrada estándar y nunca el token
    Dado la marca "abet.entorno=preview" en la base
    Cuando se prueba la herramienta con --rama develop --aplicar y el doble de subprocess.run, que solo admite el programa ssh hacia "windows-worker"
    Entonces ningún argumento ni variable de entorno del proceso hijo contiene una clave de Neon
    Y la entrada estándar que recibe ssh lleva los correos y los SHA-256 en hexadecimal
    Y ni los argumentos ni la entrada estándar contienen el token de ningún enlace
    Y la salida de la herramienta no repite ninguna clave

  @spec018 @corte1 @US-169 @SC-047
  Escenario: Con --local la herramienta usa DATABASE_URL o --base y no pasa por el Windows
    Cuando Jefferson corre "generar_enlaces.py --local --correos profesor.real@ejemplo.test" con DATABASE_URL de la copia desechable
    Entonces la corrida termina con el código 0
    Y el doble de subprocess.run no registra ninguna llamada a ssh

  @spec018 @corte1 @US-169 @SC-047
  Escenario: Ninguna rama se elige por omisión
    Cuando Jefferson corre "generar_enlaces.py --correos profesor.real@ejemplo.test"
    Entonces la salida termina con el código 2
    Y no se abre ninguna conexión
