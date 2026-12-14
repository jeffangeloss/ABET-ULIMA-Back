# language: es

# Escenarios de aceptación de US-310 de la spec 023-notas-completas (enmienda del 2026-12-14, J-190). La Dirección de la
# carrera aprueba las reglas de Ambiental desde el 2026-12-14, con el rojo desde 60 % para abajo. Un guion de db/datos/
# define CORTE_ROJO y aprueba la misma fila del R-2026-BORRADOR de AMB, así que las cargas que ya apuntan a él dejan de
# ser provisionales sin volver a subirse.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y códigos de 99000000 a
# 99999999.
#
# Vocabulario de los pasos.
# - Todos los pasos son nuevos y viven en tests/aceptacion/pasos/test_aprobar_reglas_feature.py.
# - La base es el PostgreSQL 18 desechable de la suite, nunca Neon ni el clúster compartido de localhost:5432, con el doble
#   de flyway_schema_history de regla_y_base.feature.
# - El guion db/datos/aprobar_reglas_ambiental.sql corre en seco salvo con -v aplicar=1 y sigue la marca de entorno de
#   BR-PERIODO-08, como db/datos/regla_3_notas_completas.sql. Sus avisos son propuesta.
# - El corte que lee la ruta de resultados es ROUND(100 * CORTE_ROJO, 1) de app/rutas/resultados.py, y el color sale de
#   semaforo() de abet_carga/resultados.py, sin cambios (AD-380).

Característica: Las reglas de Ambiental aprobadas por la Dirección de la carrera

  Como coordinación de Ambiental, quiero que el R-17 y el R-18 dejen de ser provisionales desde que la Dirección de la
  carrera aprobó las reglas, para subir a Blackboard los reportes definitivos.

  @spec023 @corte1 @US-310
  Escenario: El guion de la aprobación en seco informa y no escribe
    Dado una base desechable en V1_20 con la marca "preview" y el R-2026-BORRADOR de AMB con la regla 3 en NO_SE_ADMITE
    Cuando se corre el guion de la aprobación sin -v aplicar=1
    Entonces el guion de la aprobación termina sin error y avisa «Conjuntos que cambian: 1.» y «En seco: no se escribió nada.»
    Y el R-2026-BORRADOR de AMB sigue en BORRADOR con CORTE_ROJO en PENDIENTE

  @spec023 @corte1 @US-310
  Escenario: El guion aplicado aprueba la misma fila de AMB y no toca la de IND
    Dado una base desechable en V1_20 con la marca "preview" y el R-2026-BORRADOR de AMB con la regla 3 en NO_SE_ADMITE
    Cuando se corre el guion de la aprobación con -v aplicar=1
    Entonces el R-2026-BORRADOR de AMB queda APROBADO por "Dirección de la carrera" el 2026-12-14 con el mismo conjunto_reglas_id
    Y CORTE_ROJO del R-2026-BORRADOR de AMB queda DEFINIDO en 0,601
    Y los demás parámetros de AMB y el conjunto de IND con sus parámetros no cambian
    Y la consulta de control Q11 devuelve 0 filas aunque CONVERSION_NIVEL_0_1 de AMB siga en PENDIENTE

  @spec023 @corte1 @US-310
  Escenario: Con las reglas aprobadas la carga publicada de AMB deja de ser provisional sin volver a subirse
    Dado una base desechable en V1_20 con la marca "preview" y el R-2026-BORRADOR de AMB con la regla 3 en NO_SE_ADMITE
    Y que "sintetico_20262_450002_410.xlsx" está publicado en la sección 410 de "450002" con el R-2026-BORRADOR
    Cuando se corre el guion de la aprobación con -v aplicar=1
    Entonces el guion de la aprobación avisa «Cargas publicadas que dejan de ser provisionales: 1.»
    Y abet.v_r17_por_pi devuelve las filas de esa carga con provisional falso
    Y el R-17 de esa carga se descarga sin _PROVISIONAL en el nombre y sin la franja «PROVISIONAL»

  @spec023 @corte1 @US-310
  Esquema del escenario: Con el corte guardado el 60,0 % sale en rojo y el 60,1 % en ámbar
    Dado una base desechable en V1_20 con la marca "preview" y el R-2026-BORRADOR de AMB con la regla 3 en NO_SE_ADMITE
    Y que el guion de la aprobación ya corrió con -v aplicar=1
    Cuando el semáforo se calcula con la meta y el corte que lee la ruta de resultados para un logro de <logro> %
    Entonces el semáforo es <color>

    Ejemplos:
      | logro | color |
      | 59,9  | ROJO  |
      | 60,0  | ROJO  |
      | 60,1  | AMBAR |
      | 79,9  | AMBAR |
      | 80,0  | VERDE |

  @spec023 @corte1 @US-310
  Esquema del escenario: El guion de la aprobación se detiene sin escribir cuando el conjunto no está como lo confirmó la carrera
    Dado una base desechable <estado>
    Cuando se corre el guion de la aprobación con -v aplicar=1
    Entonces el guion de la aprobación termina con error y el aviso «<aviso>»
    Y abet.conjunto_reglas y abet.parametro_valor quedan igual que antes de la corrida

    Ejemplos:
      | estado                                                                                   | aviso                                                                                                      |
      | en V1_18 con la marca "preview"                                                          | Falta la migración V1_20. No se escribió nada.                                                             |
      | en V1_20 con la marca "production" y la regla 3 de AMB en NO_SE_ADMITE                   | La rama principal pide -v principal=1. No se escribió nada.                                                |
      | en V1_20 con la marca "preview" y el R-2026-BORRADOR de AMB ya APROBADO                  | El conjunto R-2026-BORRADOR de AMB ya no está en BORRADOR. No se escribió nada.                            |
      | en V1_20 con la marca "preview" y la regla 3 de AMB en PENDIENTE                         | TRATO_SIN_EVIDENCIA del R-2026-BORRADOR de AMB no es el que confirmó la carrera. No se escribió nada.      |
      | en V1_20 con la marca "preview", la regla 3 de AMB en NO_SE_ADMITE y NIVEL_ESPERADO en 2 | NIVEL_ESPERADO del R-2026-BORRADOR de AMB no es el que confirmó la carrera. No se escribió nada.           |
      | en V1_20 con la marca "preview", la regla 3 de AMB en NO_SE_ADMITE y META_LOGRO en 0,70  | META_LOGRO del R-2026-BORRADOR de AMB no es el que confirmó la carrera. No se escribió nada.               |
      | en V1_20 con la marca "preview", la regla 3 de AMB en NO_SE_ADMITE y CORTE_ROJO en 0,50  | CORTE_ROJO del R-2026-BORRADOR de AMB ya está definido con otro valor o no existe. No se escribió nada.    |
