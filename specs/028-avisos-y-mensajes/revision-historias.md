# Revisión de la spec 028 «Avisos y mensajes»

- **Fecha**: 2026-12-23
- **Entrada**: el pedido literal de Jefferson y el alcance común de ABET-17 y ABET-18 propuesto por el Gerente ABET
- **Salida**: 15 historias, US-384 a US-391 en la entrega 1 y US-392 a US-398 en la entrega 2
- **Contra qué se lee**: `develop` del Back en `2d6f67b`, `origin/develop` del Front y las specs 007, 022, 025 y 026 con sus reglas vivas

## Método y su límite

La hace el mismo autor de la spec, porque el encargo no admite subagentes. Aplica las tres lentes del repositorio (necesidad, solapamiento y tamaño, verificabilidad) y la crítica de arquitectura, pero **no es una revisión independiente**. Conviene que otro agente intente refutarla antes de aprobarla, en especial US-392, US-397 y AD-500.

## Contradicciones con las reglas vigentes

| N.º | Lo que pide el alcance | Regla que choca | Cómo queda |
| --- | --- | --- | --- |
| 1 | Una campana con contador, con los avisos de estado y los guardados | FR-289 de la 025. El menú ya cuenta los documentos pendientes | La campana cuenta solo novedades y el panel lista todo (J-218). **Cambia el alcance** |
| 2 | Los avisos de estado salen con la misma regla de «Mi siguiente paso» | AD-415 de la 025. El Back no distingue los pasos 2 y 3 | Los calcula el Front con la función de P13 (AD-494) |
| 3 | El aviso cambia de tono con la fecha | FR-282 y SC-158 de la 025. P13 no lleva fechas ni plazos | La fecha va en el panel y en P7. P13 no cambia |
| 4 | Recordar a las secciones con pasos pendientes | BR-MEJORA-05 y FR-274 de la 025. La coordinación no sabe que hay un borrador con cambios sin declarar | Ese caso no es recordable y responde lo mismo que una sección lista. **Acota el alcance** |
| 5 | Lo mismo, con el paso de descargar | FR-274 y la ruta 17. `descargado` es de la cuenta de la sesión | La descarga no es recordable |
| 6 | Un botón por aviso | FR-284 y FR-350 de la 025. Dos botones de P13 no empiezan con las mismas cuatro palabras | Los del panel son secundarios, llevan su documento en el nombre accesible y tienen una excepción escrita (FR-369) |
| 7 | El envío desde P7 | BR-AVANCE-04 y 05 y D-47 de la 007. La ruta 17 no trae nombres ni correos | La lectura va en la ruta 36, con cuentas y sin nombres |
| 8 | «La coordinación de ese curso» | BR-ACCESO-27 de la 022. El Director tiene alcance de carrera y pasa por `puede_ver_avance()` | Las rutas nuevas usan `puede_analizar_curso()` o la función propia del chat (AD-505) |
| 9 | El nombre del profesor si el sistema ya lo muestra | BR-RESULTADOS-18 y AD-437 de la 026. Los nombres salen solo en la ruta 28, y solo a la coordinación | Cambio fechado de la regla en T981 (J-224). El docente no ve el nombre de la coordinación |
| 10 | La lista de conversaciones por docente | BR-RESULTADOS-18. Las respuestas no traen identificadores de cuenta | Excepción acotada a la coordinación, porque una sección compartida no distingue a sus docentes (AD-500) |
| 11 | Consulta periódica «porque el Back corre en funciones de Vercel» | Ninguna regla. La premisa es más amplia que el hecho, porque esas funciones admiten hoy conexiones abiertas | La consulta periódica se mantiene por otra razón, la falta de un canal común entre instancias (AD-502) |

Las reglas de la 022 sobre quién escribe el análisis del curso, y las de la 026 sobre qué ve cada cuenta en P8 a P10, no cambian con esta spec.

## Lentes por historia

| Historia | Necesidad | Solapamiento y tamaño | Verificabilidad | Resultado |
| --- | --- | --- | --- | --- |
| US-384 | Alcance, entrega 1 | No repite el conteo del menú | Ruta 34 simulada y humo | SOBREVIVE |
| US-385 | Alcance, entrega 1 | Reusa P13 sin regla nueva | Comparación con los casos de `tests/spec025` | SOBREVIVE |
| US-386 | Pedido de Jefferson y US-66 de la 007 | Separada de P7 | Mundo de `mundo_022` con tres estados | CORREGIR, sin los cambios sin declarar |
| US-387 | Alcance, «si se leyó» | Mitad del docente de US-386 | Rutas 34 y 35 | SOBREVIVE |
| US-388 | Alcance, «desde P7» | Mitad de la coordinación | Vitest y ruta 36 | SOBREVIVE |
| US-389 | Alcance, entrega 1 | Solo fijar | Reloj de Lima fijado en la prueba | SOBREVIVE, P2 |
| US-390 | Alcance, entrega 1 | Solo mostrar | Cuatro días de borde | SOBREVIVE, P2 |
| US-391 | AGENTS.md, regla 6 | Transversal | Claves cerradas, 42501 y Q29 | SOBREVIVE |
| US-392 | Alcance, entrega 2 | Solo leer | Todos los 403 | SOBREVIVE |
| US-393 | Pedido de Jefferson | Solo enviar | Texto con código inventado | SOBREVIVE |
| US-394 | Alcance, entrega 2 | Una pantalla | Vitest y humo | SOBREVIVE |
| US-395 | Alcance, «fija el intervalo» | PARTIR de US-394 por su costo | Reloj simulado | SOBREVIVE, P2 |
| US-396 | Alcance, «suman en la misma campana» | Une las dos entregas | Rutas 34 y 42 | SOBREVIVE |
| US-397 | Alcance, «qué pasa si cambia» | Solo cambios de persona | Filas de alcance y de docente cambiadas en la prueba | SOBREVIVE |
| US-398 | Alcance, conservación | No decide el plazo | Respaldo de una base inventada y Q30 | SOBREVIVE |

Pasan a después el correo (entrega 3), el borrado por antigüedad (D-131) y la lectura de periodos anteriores desde P15.

## Decisiones más dudosas

| Decisión | Veredicto | Razón y alternativa |
| --- | --- | --- |
| J-218, la campana cuenta solo novedades | DUDOSA | Un profesor con pasos pendientes y sin recordatorios ve la campana sin número. La alternativa es la suma, con dos cifras distintas en la cabecera |
| J-223, la coordinación nueva hereda el hilo | DUDOSA | Da continuidad al curso y expone lo escrito a otra persona. La alternativa es empezar de cero con cada coordinación |
| AD-500, el identificador de cuenta en la ruta 39 | DUDOSA | Es la salida más corta. La alternativa es un identificador al azar por conversación, que pide crearlas todas antes |
| AD-499, mensajes en `acceso` | SE_SOSTIENE | El guion de respaldo ya sabe dejar sin datos las tablas de ese esquema |
| AD-502, consulta periódica | SE_SOSTIENE | El costo es estimado y T989 lo mide antes de publicar |

## Lo que no se comprobó

- El plan de Neon y el consumo real de las dos cuentas.
- El prototipo de UX/UI ABET, que se hace a la vez y se concilia en T963.
- El comportamiento de `pg_dump` con las tablas nuevas, que prueba T986.
