# language: es
#
# Escenarios de aceptación de US-111 de la spec 012-zip-r17-coordinacion (épica EP-12, propuesta). La ruta 17 suma a
# cada sección el objeto r17 con listo y motivo, como campo aditivo de BR-AVANCE-04, calculado por la misma función que
# usa la generación del R-17 (propuesta, r17.disponibilidad()), así que P7, la ruta 7 y la ruta 19 dicen lo mismo.
#
# Este archivo usa solo datos inventados, con correos del dominio reservado example.invalid y estudiantes del rango
# 99000001 a 99000055.
#
# Vocabulario de los pasos.
# - La base y «con su R-17 listo» son los de descarga_del_zip.feature.
# - «Supera la plantilla» es una carga PUBLICADA del arnés con más PI que los bloques que la plantilla admite, cinco
#   (BR-R17-08), con el tope de PI bajado en la prueba. Desde el 2026-12-06 (propuesta) más de 142 mediciones ya no la
#   superan, porque el R-17 amplía la tabla de estudiantes hacia abajo (r17_tabla_ampliada.feature de la spec 001).
# - Lo marcado «(propuesta)» no está fijado en las decisiones y lo decide la revisión de la spec.

Característica: El avance del registro dice si el R-17 de cada sección está listo
  Como coordinación, quiero ver qué secciones tienen su R-17 listo y por qué las demás no, para saber qué falta antes
  de descargar el .zip.

  Antecedentes:
    Dado una base desechable con la siembra de Química de 2026-1

  # (enmendado) Enmendado el 2026-12-15 por la spec 024 (T512, J-197): cada sección trae además el campo `so` (BR-AVANCE-07); lo prueba so_en_el_avance.feature. El título no cambia.
  @spec012 @US-111
  Escenario: Cada sección trae listo y motivo
    Dado la 701 de 5643 en 2026-1 con su R-17 listo
    Y la 702 con carga PUBLICADA y sin declaración vigente
    Y la 703 con una carga RECHAZADA y ninguna PUBLICADA
    Y la 704 sin carga
    Cuando coordinador.quimica@example.invalid pide GET /api/avance?periodo=2026-1
    Entonces la 701 trae r17 con listo verdadero y motivo null
    Y la 702 trae r17 con listo falso y motivo DECLARACION_PENDIENTE
    Y la 703 trae r17 con listo falso y motivo SIN_CARGA_PUBLICADA
    Y la 704 trae r17 con listo falso y motivo SIN_CARGA_PUBLICADA

  @spec012 @US-111
  Escenario: Una carga que no cabe en la plantilla trae SUPERA_PLANTILLA
    Dado la 701 de 5643 en 2026-1 con una carga PUBLICADA y declarada que supera la plantilla
    Cuando coordinador.quimica@example.invalid pide el avance de 2026-1
    Entonces la 701 trae r17 con listo falso y motivo SUPERA_PLANTILLA

  @spec012 @US-111
  Escenario: La ruta 17, la ruta 7 y la ruta 19 coinciden
    Dado la 701 de 5643 en 2026-1 con su R-17 listo, la 702 sin declaración vigente y la 704 sin carga
    Cuando coordinador.quimica@example.invalid pide el avance, el R-17 de cada carga PUBLICADA y el .zip de 5643 en 2026-1
    Entonces las secciones con listo verdadero son exactamente las del .zip
    Y cada sección con listo falso y una carga PUBLICADA recibe de la ruta 7 el 409 o el 422 de su motivo

  @spec012 @US-111
  Escenario: La comprobación no arma libros ni suma datos de personas
    Dado la 701 de 5643 en 2026-1 con su R-17 listo
    Cuando coordinador.quimica@example.invalid pide el avance de 2026-1
    Entonces la ruta no carga la plantilla del R-17 ni escribe ningún archivo
    # Cambio del 2026-12-19 (spec 025, FR-304 y FR-351). r17 suma declarada y descargado al final. El paso decía «y r17 trae solo listo, motivo y provisional».
    Y cada sección trae solo las claves de BR-AVANCE-04 más r17, y r17 trae solo listo, motivo, provisional, declarada y descargado
    Y la respuesta no trae porcentajes, niveles, correos, nombres de personas ni números de ocho cifras
