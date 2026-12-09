"""Catálogo de las cuatro categorías de la causa y de la acción de cada PI (spec 017, US-144, FR-031 a FR-034).

Las cuatro son las de la Dra. Claudia León en su correo del 2026-12-02, en este orden fijo, y las sirve la ruta 14 para que
el Front no escriba la lista ni la ayuda. Los códigos son los mismos que acepta la función abet.categorias_canonicas de
V1_17, y una prueba de tests/aceptacion/pasos compara las dos listas. Los textos de ayuda son una propuesta que Claudia
confirma (D-78). Viven aquí y no en la base, así que corregirlos no pide una migración.

La ayuda describe solo el alcance que respaldan el correo de Claudia y las clasificaciones de Stefanny. Deja fuera la
infraestructura y la gestión, y cada una cierra con el aviso de no escribir personas (J-36).
"""

from __future__ import annotations

from dataclasses import dataclass

AVISO = "Describa el grupo, sin nombres, códigos ni correos de estudiantes."


@dataclass(frozen=True)
class Categoria:
    """Una categoría con su código estable, su nombre para la pantalla y su texto de ayuda."""

    codigo: str
    nombre: str
    ayuda: str


CATALOGO = (
    Categoria("CONTENIDO", "Contenido",
              "Secuencia, distribución, alcance y pertinencia de los contenidos del curso. Por ejemplo, un tema que se "
              f"desarrolla tarde o un trabajo final demasiado amplio. {AVISO}"),
    Categoria("METODOLOGIA", "Metodología",
              "Estrategias pedagógicas, actividades prácticas y dinámicas de aprendizaje, y criterios, rúbricas e "
              "instrumentos de evaluación. Por ejemplo, talleres, exposiciones, coevaluación o la mejora de una "
              f"rúbrica. {AVISO}"),
    Categoria("ALUMNOS", "Alumnos",
              "Asistencia, motivación, involucramiento y responsabilidad, y dificultades para aplicar conocimientos y "
              "habilidades cognitivas, técnicas y comunicativas. Por ejemplo, inasistencia, baja motivación, comprensión "
              f"lectora o capacidad de análisis. {AVISO}"),
    Categoria("ARTICULACION_CURRICULAR", "Articulación curricular",
              "Alineamiento entre asignaturas y dominio de las competencias que el curso supone aprendidas antes. Por "
              f"ejemplo, el manejo de un software o de una técnica que el curso da por sabida. {AVISO}"),
)
CODIGOS = tuple(categoria.codigo for categoria in CATALOGO)


def como_json() -> list[dict[str, str]]:
    """Catálogo con la forma de la clave categorias de la ruta 14, en el orden fijo."""
    return [{"codigo": c.codigo, "nombre": c.nombre, "ayuda": c.ayuda} for c in CATALOGO]
