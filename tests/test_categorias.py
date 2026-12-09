"""Catálogo de categorías de la spec 017 (T030, US-144, FR-031 a FR-034 y D-78).

Lo que debe pasar: el catálogo trae los cuatro códigos de Claudia en su orden fijo, con su nombre y una ayuda de a lo sumo
400 caracteres que pide describir el grupo sin nombres, códigos ni correos de estudiantes. Lo que no debe pasar: una
ayuda que nombre la infraestructura en Metodología, la gestión o la coordinación en Articulación curricular, o un dato de
un curso, un profesor o un estudiante.
"""

from __future__ import annotations

import re

from abet_carga import categorias

AVISO = "Describa el grupo, sin nombres, códigos ni correos de estudiantes."


def test_us144_el_catalogo_trae_los_cuatro_codigos_en_su_orden_con_su_nombre() -> None:
    assert categorias.CODIGOS == ("CONTENIDO", "METODOLOGIA", "ALUMNOS", "ARTICULACION_CURRICULAR")
    assert [c.nombre for c in categorias.CATALOGO] == ["Contenido", "Metodología", "Alumnos", "Articulación curricular"]
    assert len(set(categorias.CODIGOS)) == 4


def test_us144_el_catalogo_sale_como_json_con_codigo_nombre_y_ayuda() -> None:
    salida = categorias.como_json()
    assert [elemento["codigo"] for elemento in salida] == list(categorias.CODIGOS)
    assert all(set(elemento) == {"codigo", "nombre", "ayuda"} for elemento in salida)


def test_us144_cada_ayuda_cabe_en_400_caracteres_y_avisa_que_no_se_escriban_personas() -> None:
    for categoria in categorias.CATALOGO:
        assert 0 < len(categoria.ayuda) <= 400, categoria.codigo
        assert categoria.ayuda.endswith(AVISO), categoria.codigo


def test_us144_la_ayuda_usa_solo_el_alcance_con_respaldo() -> None:
    ayuda = {c.codigo: c.ayuda.lower() for c in categorias.CATALOGO}
    assert "evaluación" in ayuda["METODOLOGIA"] and "infraestructura" not in ayuda["METODOLOGIA"]
    assert "gestión" not in ayuda["ARTICULACION_CURRICULAR"] and "coordinación" not in ayuda["ARTICULACION_CURRICULAR"]
    assert all("infraestructura" not in texto for texto in ayuda.values())


def test_us144_ninguna_ayuda_lleva_codigos_correos_ni_cifras_de_un_curso() -> None:
    for categoria in categorias.CATALOGO:
        assert not re.search(r"[0-9]{4,}|@", categoria.ayuda), categoria.codigo
