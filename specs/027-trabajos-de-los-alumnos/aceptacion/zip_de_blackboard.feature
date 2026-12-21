# language: es
#
# Escenarios de aceptación de US-370 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). P14 lee en el navegador el
# .zip que baja Blackboard con zip.js 2.25.1 y rechaza con su motivo lo que no puede leer (AD-461).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-332.
#
# Este archivo usa solo datos inventados, con los .zip inventados de prueba_paquete_027/fixtures/zips/ armados en memoria, con
# archivos de relleno y la ruta 32 simulada de la sección 450002/410 de 2026-2.
# Los escenarios con @delegado_a_vitest los prueba Vitest en el Front con la API simulada.

Característica: Traer el zip de Descargar todo de Blackboard
  Como profesor, quiero soltar el .zip que baja Blackboard con Descargar todo, para no descomprimirlo a mano.

  @spec027 @corte1 @US-370 @delegado_a_vitest
  Escenario: Un zip con carpetas se lista archivo por archivo
    Dado un .zip de Blackboard con carpetas de dos niveles y 5 archivos
    Cuando el profesor lo suelta en P14
    Entonces la lista trae los 5 archivos, uno por cada entrada
    Y ninguna carpeta aparece como archivo

  @spec027 @corte1 @US-370 @delegado_a_vitest
  Escenario: Los nombres en UTF-8 y en cp437 se leen
    Dado un .zip con el nombre «Diseño_final.pdf» en UTF-8 y otro con el mismo nombre en cp437
    Cuando el profesor suelta los dos en P14
    Entonces cada lista trae un archivo con el nombre abreviado «Diseño….pdf», con la ñ bien leída
    Y ninguna lista muestra entero el nombre «Diseño_final.pdf»

  @spec027 @corte1 @US-370 @delegado_a_vitest
  Escenario: Un ZIP64 se lee
    Dado un .zip en formato ZIP64 con 2 archivos
    Cuando el profesor lo suelta en P14
    Entonces la lista trae los 2 archivos

  @spec027 @corte1 @US-370 @delegado_a_vitest
  Esquema del escenario: Una entrada que no se puede leer se rechaza con su motivo
    Dado un .zip con <entrada>
    Cuando el profesor lo suelta en P14
    Entonces P14 escribe «<motivo>» con role="alert"
    Y la entrada no entra a la lista

    Ejemplos:
      | entrada                                  | motivo                                    |
      | una entrada cifrada                      | Está cifrado.                             |
      | una entrada con un método desconocido    | Usa una compresión que el sistema no lee. |
      | una entrada con la ruta ../fuera.pdf     | Su ruta sale de la carpeta.               |
      | una entrada con la ruta /raiz/fuera.pdf  | Su ruta sale de la carpeta.               |

  @spec027 @corte1 @US-370 @delegado_a_vitest
  Escenario: Un zip dentro de un zip se lista como un archivo
    Dado un .zip que trae adentro otro .zip y un PDF
    Cuando el profesor lo suelta en P14
    Entonces la lista trae 2 archivos, el PDF y el .zip interior como un solo archivo

  @spec027 @corte1 @US-370 @delegado_a_vitest
  Escenario: Un zip dañado se anuncia como alerta
    Dado un .zip con el final del archivo cortado
    Cuando el profesor lo suelta en P14
    Entonces P14 escribe «No se pudo leer. Puede estar dañado.» con role="alert"
    Y la lista queda como estaba
