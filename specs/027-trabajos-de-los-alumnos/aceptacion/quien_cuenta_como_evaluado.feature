# language: es
#
# Escenarios de aceptación de US-363 de la spec 027-trabajos-de-los-alumnos (épica EP-27, propuesta). Un evaluado es el alumno de
# la carga con al menos una medición CALIFICADO, tenga o no la carga la regla 3 (AD-456).
# Spec en specs/027-trabajos-de-los-alumnos/spec.md, FR-325.
#
# Este archivo usa solo datos inventados, con la sección 450002/410 de 11 aceptadas, que cumple la regla 3, y la 412, de una carga
# anterior a esa regla, donde 99000006 está CALIFICADO en 2 de 3 PI y 99000007 está SIN_EVIDENCIA en los 3. Lo prueba pytest-bdd
# con el cliente de prueba de FastAPI, y la cuenta se compara con la de la consulta Q27 de db/pruebas/pruebas.sql.

Característica: Quién cuenta como evaluado
  Como profesor, quiero que mi lista de evaluados sea la de mi R-17 aunque mi carga sea anterior a la regla 3, para no cubrir a
  quien no se midió ni dejar fuera a quien tiene nivel.

  Antecedentes:
    Dado la asignatura 450002 con la sección 410 de 2026-2 y su carga PUBLICADA, con 13 filas en el export y 11 aceptadas
    Y las aceptadas son 99000001 a 99000011, cada una con nivel en los PI 5.1, 5.2 y 5.3, y 99000012 y 99000013 fueron rechazadas
    Y 99000001 tiene los niveles 4, 3 y 3 y 99000004 tiene los niveles 2, 3 y 4
    Y profesor.410@example.invalid dicta la 410
    Y la 412 de 450002 en 2026-2 con carga PUBLICADA anterior a la regla 3, dictada por profesor.412@example.invalid, con los PI 5.1, 5.2 y 5.3
    Y en la 412 las filas 99000001 a 99000005 traen nivel en los tres PI, 99000006 está CALIFICADO en 5.1 y 5.2 con niveles 3 y 2 y SIN_EVIDENCIA en 5.3, y 99000007 está SIN_EVIDENCIA en los tres
    Y la 414 de 450002 en 2026-2 con carga PUBLICADA, dictada por profesor.414@example.invalid, con 4 filas aceptadas y todas SIN_EVIDENCIA

  @spec027 @corte1 @US-363
  Escenario: Un alumno con nivel en 2 de 3 PI es evaluado y su tercer nivel va vacío
    Cuando profesor.412@example.invalid pide la ruta 32 de la 412
    Entonces la respuesta es 200
    Y «evaluados» trae a 99000006 con los «niveles» 3, 2 y null

  @spec027 @corte1 @US-363
  Escenario: Un alumno sin ningún CALIFICADO no es evaluado
    Cuando profesor.412@example.invalid pide la ruta 32 de la 412
    Entonces «evaluados» trae 6 elementos, de 99000001 a 99000006
    Y no trae a 99000007

  @spec027 @corte1 @US-363
  Escenario: Con la regla 3 los evaluados son todos los aceptados
    Cuando profesor.410@example.invalid pide la ruta 32 de la 410
    Entonces «evaluados» trae los 11 aceptados, de 99000001 a 99000011
    Y ningún «niveles» trae null

  @spec027 @corte1 @US-363
  Escenario: Una carga sin evaluados responde 200 con la lista vacía
    Cuando profesor.414@example.invalid pide la ruta 32 de la 414
    Entonces la respuesta es 200
    Y «evaluados» va vacía y «carga_id» es el de la carga publicada

  @spec027 @corte1 @US-363
  Escenario: La cuenta de la función de evaluados es la de Q27
    Cuando se cuentan los evaluados de la 410 y de la 412 con la función de abet_carga/trabajos.py
    Entonces la cuenta de la 410 es 11 y la de la 412 es 6
    Y son las mismas cuentas que da la consulta en SQL que repite Q27 para cada carga
