# language: es
#
# Escenarios de aceptación de US-343 de la spec 026-tablero-por-rol (épica EP-26, propuesta). La ruta 28 atiende al profesor con sus
# secciones en todos sus periodos y sin el nombre de nadie (AD-436 y AD-437).
# Spec: specs/026-tablero-por-rol/spec.md, FR-308 y FR-309.
#
# Este archivo usa solo datos inventados, con los mundos de la spec 011 y de tests/cargas_de_prueba.py más un profesor nuevo, correos
# del dominio reservado example.invalid y periodos de 2025-1 a 2026-1. Lo prueba pytest-bdd con el cliente de prueba de FastAPI.

Característica: La ruta 28 atiende al profesor
  Como profesor, quiero que el tablero me traiga los resultados de mis secciones en todos mis periodos, sin los de otras secciones ni
  el nombre de nadie, para revisar mi avance sin pedírselo a la coordinación.

  Antecedentes:
    Dado la asignatura 999101 «Química General» con las secciones 701, 702 y 703 de 2026-1 y la 601 de 2025-1, todas con carga PUBLICADA
    Y profesor.701@example.invalid, «Profesor Inventado Uno», dicta la 701 y la 702 de 2026-1 y la 601 de 2025-1
    Y profesor.702@example.invalid, «Profesor Inventado Dos», dicta también la 702
    Y profesor.703@example.invalid, «Profesor Inventado Tres», dicta la 703

  @spec026 @corte1 @US-343
  Escenario: El profesor recibe solo las secciones que dicta en todos sus periodos
    Cuando profesor.701@example.invalid pide GET /api/tablero
    Entonces la respuesta es 200
    Y «secciones» trae la 601, la 701 y la 702 y no la 703
    Y «filas» trae filas de la 601, de la 701 y de la 702 y ninguna de la 703
    Y «carrera» va en null y «carreras» trae solo la carrera de sus cargas

  @spec026 @corte1 @US-343
  Escenario: La sección que comparte no revela el nombre del otro docente
    Cuando profesor.701@example.invalid pide GET /api/tablero
    Entonces toda lista «profesores» de «secciones» va vacía
    Y el cuerpo serializado no contiene «Profesor Inventado Dos» ni «Profesor Inventado Tres»

  @spec026 @corte1 @US-343
  Escenario: Un profesor sin cargas publicadas recibe listas vacías
    Dado profesor.704@example.invalid, «Profesor Inventado Cuatro», con la 704 de 2026-1 en BORRADOR
    Cuando profesor.704@example.invalid pide GET /api/tablero
    Entonces la respuesta es 200
    Y «secciones» y «filas» van vacías

  @spec026 @corte1 @US-343
  Escenario: El profesor sigue sin entrar a las rutas de la coordinación
    Cuando profesor.701@example.invalid pide las rutas 17, 20 y 29
    Entonces cada una responde 403

  @spec026 @corte1 @US-343
  Escenario: La coordinación recibe los nombres de las secciones de su alcance
    Dado coordinacion.quimica@example.invalid coordina 999101 en 2026-1
    Cuando coordinacion.quimica@example.invalid pide GET /api/tablero
    Entonces la respuesta es 200
    Y la lista «profesores» de la 702 trae «Profesor Inventado Uno» y «Profesor Inventado Dos»
    Y «secciones» trae también la 703

  # Cambio del 2026-12-18 (T787). Por HTTP, la capa de sesión (app/sesion.py, `_SESION_VIGENTE` con `u.activo`) responde 401 a una
  # cuenta dada de baja antes de llegar al guardián, y el paso lo exige. El 403 SOLO_COORDINACION es del guardián, que protege la
  # petición cuya sesión pasó esa capa un instante antes de la baja, y el paso lo prueba con la identidad ya resuelta.
  @spec026 @corte1 @US-343
  Escenario: Una cuenta inactiva recibe 403 aunque dicte secciones
    Dado profesor.701@example.invalid con su cuenta inactiva
    Cuando profesor.701@example.invalid pide GET /api/tablero
    Entonces la respuesta es 403 con el código SOLO_COORDINACION
