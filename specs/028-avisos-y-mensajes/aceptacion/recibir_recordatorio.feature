# language: es
#
# Escenarios de aceptación de US-387 de la spec 028-avisos-y-mensajes (épica EP-28, propuesta), entrega 1.
# Spec en specs/028-avisos-y-mensajes/spec.md. Todos los datos son inventados.

Característica: El profesor recibe el recordatorio y su lectura queda anotada
  Como profesor, quiero ver en mis avisos que la coordinación me recordó un paso, para atenderlo primero.

  @spec028 @corte1 @US-387
  Escenario: La ruta 34 trae solo los recordatorios de la cuenta
    Dado un recordatorio de la 902 y otro de la 903
    Cuando profesor.902 pide la ruta 34
    Entonces la respuesta trae el recordatorio de la 902 sin leer y sin_leer vale 1
    Y no nombra la 903 ni dice quién lo envió

  @spec028 @corte1 @US-387 @delegado_a_vitest
  Escenario: El recordatorio se une al aviso del mismo documento
    Dado la 902 en el paso 1 y un recordatorio de la 902
    Cuando profesor.902 abre el panel de avisos
    Entonces el panel trae un solo aviso de la 902, en primer lugar
    Y ese aviso dice que la coordinación del curso lo recordó y cuándo

  @spec028 @corte1 @US-387 @delegado_a_vitest
  Escenario: Abrir el panel anota la lectura y baja el contador
    Dado un recordatorio de la 902 sin leer
    Cuando profesor.902 abre el panel y el recordatorio queda dibujado
    Entonces sale una petición a la ruta 35 con ese recordatorio
    Y con el 204 la campana queda sin número y la memoria de las otras pantallas no se vacía

  @spec028 @corte1 @US-387 @delegado_a_vitest
  Escenario: Una lectura que falla deja el recordatorio sin leer
    Dado la ruta 35 simulada que responde 500
    Cuando profesor.902 abre el panel
    Entonces la campana conserva su número y el panel sigue a la vista

  @spec028 @corte1 @US-387
  Escenario: Leer dos veces conserva la primera hora
    Dado un recordatorio de la 902 leído por profesor.902 a las 09:00
    Cuando profesor.902 lo anota otra vez con la ruta 35
    Entonces la ruta 35 responde 204
    Y la hora de lectura sigue siendo la de las 09:00

  @spec028 @corte1 @US-387
  Esquema del escenario: Nadie anota la lectura de otra persona
    Dado un recordatorio de la 902
    Cuando <cuenta> pide la ruta 35 con <recordatorio>
    Entonces la ruta 35 responde 403 con «El aviso no está a su cargo.»
    Y el recordatorio sigue sin leer

    Ejemplos:
      | cuenta             | recordatorio      |
      | profesor.901       | el de la 902      |
      | coordinacion.curso | el de la 902      |
      | direccion.amb      | el de la 902      |
      | profesor.902       | uno que no existe |

  @spec028 @corte1 @US-387
  Escenario: El recordatorio se retira cuando la sección ya no lo necesita
    Dado un recordatorio de la 903 sin leer
    Cuando profesor.903 declara el R-17 y pide la ruta 34
    Entonces la respuesta no trae el recordatorio de la 903 y sin_leer vale 0

  @spec028 @corte1 @US-387
  Escenario: Quien deja la sección deja de recibir su recordatorio
    Dado un recordatorio de la 902 sin leer
    Y profesor.902 sin su fila de docente en la 902
    Cuando profesor.902 pide la ruta 34
    Entonces la respuesta no trae ningún recordatorio

  @spec028 @corte1 @US-387
  Esquema del escenario: Sin sesión no se leen ni se anotan avisos
    Cuando nadie con sesión pide la ruta <ruta>
    Entonces la respuesta es 401

    Ejemplos:
      | ruta |
      | 34   |
      | 35   |
