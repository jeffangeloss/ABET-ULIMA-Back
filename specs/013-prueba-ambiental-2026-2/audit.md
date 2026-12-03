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
