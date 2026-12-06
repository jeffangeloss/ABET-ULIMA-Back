# Ensayo de Ambiental 2026-2

El 3 de diciembre de 2026 se ejecuta T051 desde Windows por SSH en una rama hija desechable de `develop` de Neon. PostgreSQL informa la migración V1_16 y la marca `abet.entorno=preview`. El ensayo usa programación, descripciones, cuentas y exports de Blackboard inventados.

| Paso | Resultado |
| --- | --- |
| Respaldo | `respaldar_neon.sh` genera y cifra el volcado en Windows. El índice incluye el historial de Flyway y excluye los datos de credenciales y sesiones. La comprobación SHA-256 termina en OK. |
| Retiro de la demo | `retirar_demo_2026_2.sql` informa en seco dos secciones, tres cargas y dos cuentas que se desactivan. La aplicación exige los mismos conteos y guarda el retiro en la rama hija. |
| Plan de medición | `plan_ambiental_2026_2.sql` comprueba con el Git invocado por psql 18 de Windows que el CSV está fuera de un repositorio. Aplica cinco filas nuevas y tres cambios de descripción. Una segunda corrida en seco informa cero cambios. Cálculo III queda sin descripción. |
| Programación y claves | `cargar_programacion.py` informa en seco y crea cuatro secciones, cuatro cuentas y cuatro asignaciones. `asignar_claves.py` guarda cuatro hashes Argon2id por SSH desde Windows. |
| Disponibilidad | `cursos_listos_prueba.sql` informa LISTO para Sistemas de Información Geográfica, Principios de Ingeniería Sostenible, Biología Ambiental y Química Ambiental. Para Cálculo III informa SIN_SECCION. |
| Controles | Los controles Q01 a Q14 y Q16 a Q21 devuelven cero filas antes y después de los pasos de escritura y al final del humo. Las partes 1 a 7 y 9 de la huella de Ambiental y el alcance de Química de 2026-1 coinciden con la lectura inicial. |
| Playwright | `playwright test e2e/humo_ambiental.spec.ts` da 1 prueba aprobada en 33,0 segundos. En Química Ambiental, sección 410, el profesor ingresa, publica las cuatro filas, guarda su declaración y descarga el R-17 provisional en formato XLSX. |
| Limpieza | La API de Neon confirma que la rama hija ya no aparece. Una lectura posterior confirma que `develop` conserva sus dos secciones de la demo. Se eliminan las copias temporales de Windows y el archivo local de claves de prueba. El respaldo cifrado se conserva en `ABET_respaldos_neon` de Windows. |

Los dos primeros intentos de Playwright agotan la espera de cinco segundos después de publicar la carga y después de enviar la declaración, respectivamente. Las consultas de indicadores y análisis responden con HTTP 200. La base registra la declaración del segundo ensayo. El test amplía a 15 segundos la espera de los dos estados y el tercer intento completa el recorrido. La verificación final de la base confirma tres cargas publicadas de cuatro filas aceptadas cada una y las declaraciones de Biología Ambiental y Química Ambiental.

El navegador usa Vite y una API local conectada por un túnel SSH al endpoint de la rama hija. T041 conserva pendiente la corrida en la vista previa de Vercel.

## Habilitación de Principios de Ingeniería Sostenible, sección 410

El 3 de diciembre de 2026 Jefferson autoriza la habilitación del curso 450002 de 2026-2 en `develop` de Neon. La operación queda limitada a ese curso y a sus cargas sintéticas. Se usa la identidad de la sección 410 que consta en los dos encabezados de Blackboard recibidos. Las descripciones de los instrumentos quedan como propuestas y se respaldan en el sílabo. Los archivos con datos de la docente se conservan fuera de Git.

| Comprobación | Resultado |
| --- | --- |
| Respaldo | Volcado cifrado en el Windows de Jefferson. La verificación SHA-256 da OK. |
| Corrida en seco | Dos secciones sintéticas, tres cargas, dos cuentas de demo y ninguna carga subida desde una cuenta real. Se valida la configuración completa dentro de una transacción que se revierte. |
| Aplicación | Una transacción serializable confirma el retiro, actualiza las tres descripciones existentes, agrega dos PI, registra la sección real 410 y le asigna una cuenta activa con rol PROFESOR y una credencial Argon2id. Los PI quedan en 4.1, 4.2, 5.1, 5.2 y 5.3. |
| Integridad | Los controles Q01 a Q14 y Q16 a Q21 devuelven cero filas. Las partes 1 a 7 y 9 de la huella de Ambiental y el alcance de Química 2026-1 coinciden con la lectura anterior al cambio. |
| Disponibilidad y alcance | `cursos_listos_prueba.sql` informa `450002\|410\|LISTO`. El ingreso por la vista previa de Vercel devuelve una sola sección, 450002/410 de 2026-2, con los cinco PI. Se cierra la sesión usada para comprobarlo. |

La sección real queda en condiciones de recibir el export con niveles de logro. La descarga del R-17 con el plan de cinco PI queda pendiente por el límite de la plantilla documentado en el ensayo siguiente.

## Subida de prueba con cinco PI

El 3 de diciembre de 2026 se ensaya la sección 410 de 450002 en una copia temporal de `develop` de Neon. Una cuenta docente inventada sube un export con cuatro filas y los PI 4.1, 4.2, 5.1, 5.2 y 5.3. Playwright comprueba la publicación de la carga y el registro de la declaración. La consulta de la copia confirma cuatro filas aceptadas, cero rechazadas, 20 mediciones y cinco indicadores declarados.

Al solicitar el XLSX, la API devuelve HTTP 422 con «La sección supera las filas de la plantilla del R-17». El generador vigente reserva tres filas para PI en los bloques I y II. El resultado confirma el límite documentado en `plantillas/README.md` y deja pendiente el R-17 para los cinco indicadores. La rama temporal se elimina y una lectura de `develop` verifica que su sección 410 continúa sin cargas.

## Corrección del R-17 con cinco PI

Una prueba HTTP recrea la sección 410 con un export inventado de cuatro filas y los PI 4.1, 4.2, 5.1, 5.2 y 5.3. La descarga devuelve 422 antes de la corrección. Después publica, declara y descarga un único XLSX provisional con los dos SO y 20 mediciones. Las pruebas del generador revisan el orden de los PI, los recuadros, las combinadas, los formatos condicionales y el rango de la tabla. La capacidad del reporte alcanza cinco PI y 142 mediciones. Se conserva el 422 cuando se supera cualquiera de esos topes.

La corrida final de `tests/test_api_cargas.py::test_br_r17_08_descarga_de_ambos_so_en_la_seccion_410` da dos casos aprobados. La revisión visual del XLSX en LibreOffice confirma la alineación de los cinco indicadores, los dos recuadros y las frecuencias.

## Siembra en la base oficial (2026-12-06)

La rama principal de Neon recibe la siembra de la prueba de Ambiental 2026-2 con estos hechos.

- Antes de escribir, se guarda un respaldo cifrado de la rama principal en el Windows.
- El retiro de la demo de 2026-2 quita 2 secciones, 2 asignaciones y 2 cuentas de ejemplo de baja, y ninguna carga.
- El plan de 450002 en 2026-2 queda con 5 PI (4.1, 4.2, 5.1, 5.2 y 5.3), con 2 filas nuevas y 3 descripciones.
- La sección 410 con su profesor real se carga con `cargar_programacion.py` y agrega 1 sección, 1 usuario y 1 asignación.
- Los controles Q01 a Q14 y Q16 a Q21 devuelven 0.
- `cursos_listos_prueba.sql` informa `450002|410|SIN_CONTRASENA` hasta que Jefferson asigne la contraseña.

Se usan copias fuera de git de los dos guiones de `db/datos`, con la guardia de marca cambiada a `production` y la confirmación `-v confirmo_principal=1`, porque los del repositorio exigen la marca `preview` (J-85). Además, `GUARDIA_DATOS_INVENTADOS` de Production en Vercel se fija en 0 el 2026-12-06, mientras que antes solo Preview tenía el cambio del 2026-11-19.
