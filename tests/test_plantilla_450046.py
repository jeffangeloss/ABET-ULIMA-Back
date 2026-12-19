"""Pruebas del guion de la plantilla de Cálculo III (450046) en 2026-2 (spec 027, AD-475, T932 y BR-TRABAJOS-03).

db/datos/plantilla_trabajos_450046_2026_2.sql crea la versión 1 de la plantilla del par (450046, 2026-2) con la sola pieza
«Paper», en Word o PDF, obligatoria y por alumno. La plantilla vigente se lee con abet_carga.trabajos.plantilla_vigente sobre la
sección, como la ruta 32 (app/rutas/trabajos.py), así que lo que debe pasar es «Paper» en una sección de 450046 en 2026-2, y lo que
no debe pasar es «Paper» en otro periodo de 450046 o en otra asignatura, que siguen con la general. El guion se corre dos veces con
el mismo resultado, y no escribe nada si la vigente no queda como se espera. Las bases son desechables (tests/base_desechable.py)
en el clúster de tests/cluster_desechable.py, nunca en localhost:5432. Todos los números de sección son inventados.
"""

from __future__ import annotations

from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

from abet_carga import trabajos

RAIZ = Path(__file__).resolve().parent.parent
GUION = RAIZ / "db" / "datos" / "plantilla_trabajos_450046_2026_2.sql"
PAPER = [(1, "Paper", "Paper", ["pdf", "doc", "docx"], True, "ALUMNO", None)]
GENERAL = [(1, "Trabajo", "Trabajo", ["pdf", "doc", "docx"], True, "LIBRE", None)]
PLANTILLAS_450046 = (
    "SELECT p.plantilla_id, p.version, pe.codigo, count(x.orden) FROM abet.plantilla_trabajos p"
    " JOIN abet.asignatura a ON a.asignatura_id = p.asignatura_id AND a.codigo = '450046'"
    " LEFT JOIN abet.periodo pe ON pe.periodo_id = p.periodo_id"
    " LEFT JOIN abet.pieza_plantilla x ON x.plantilla_id = p.plantilla_id"
    " GROUP BY p.plantilla_id, p.version, pe.codigo ORDER BY p.plantilla_id"
)


def _psql(base_desechable: ModuleType, base: Any) -> str:
    return base_desechable._psql(base.nombre, "-f", str(GUION))


def _seccion(conexion: psycopg.Connection, asignatura: str, periodo: str, numero: str) -> int:
    """Una sección inventada de la asignatura en el periodo, sin carga, porque la plantilla no depende de la carga."""
    fila = conexion.execute(
        "INSERT INTO abet.seccion (periodo_id, asignatura_id, numero) SELECT pe.periodo_id, a.asignatura_id, %s"
        " FROM abet.periodo pe, abet.asignatura a WHERE pe.codigo = %s AND a.codigo = %s RETURNING seccion_id",
        (numero, periodo, asignatura)).fetchone()
    assert fila is not None
    return int(fila[0])


def _piezas_de_la_seccion(conexion: psycopg.Connection, seccion_id: int) -> tuple[int, list[tuple[Any, ...]]]:
    seccion = trabajos.seccion(conexion, seccion_id)
    assert seccion is not None
    plantilla = trabajos.plantilla_vigente(conexion, seccion.asignatura_id, seccion.periodo_id)
    return plantilla.version, [(p.orden, p.pieza, p.rotulo, p.tipos, p.obligatoria, p.modo, p.tope_bytes)
                               for p in plantilla.piezas]


def test_br_trabajos_03_el_guion_da_paper_en_450046_2026_2_la_general_en_lo_demas_y_se_puede_repetir(
    base_desechable: ModuleType, crear_base_demo: Any,
) -> None:
    base = crear_base_demo()
    with psycopg.connect(base.conexion) as conexion:
        del_periodo = _seccion(conexion, "450046", "2026-2", "901")
        otro_periodo = _seccion(conexion, "450046", "2026-1", "902")
        otra_asignatura = _seccion(conexion, "450002", "2026-2", "903")
        conexion.commit()
        # Antes del guion, Cálculo III usa la general, como todo curso sin plantilla propia.
        assert _piezas_de_la_seccion(conexion, del_periodo) == (1, GENERAL)

    _psql(base_desechable, base)
    with psycopg.connect(base.conexion) as conexion:
        primera = conexion.execute(PLANTILLAS_450046).fetchall()
    _psql(base_desechable, base)

    with psycopg.connect(base.conexion_app) as app:
        assert _piezas_de_la_seccion(app, del_periodo) == (1, PAPER)
        # Lo que no debe pasar: la plantilla del par no vale para otro periodo de 450046 ni para otra asignatura.
        assert _piezas_de_la_seccion(app, otro_periodo) == (1, GENERAL)
        assert _piezas_de_la_seccion(app, otra_asignatura) == (1, GENERAL)
    with psycopg.connect(base.conexion) as conexion:
        # La segunda corrida deja la misma plantilla, con el mismo id, y una sola pieza.
        assert conexion.execute(PLANTILLAS_450046).fetchall() == primera
        assert [fila[1:] for fila in primera] == [(1, "2026-2", 1)]
        assert conexion.execute("SELECT count(*) FROM abet.plantilla_trabajos").fetchone() == (2,)


def test_br_trabajos_03_el_guion_no_mezcla_paper_con_una_version_1_que_ya_tenia_otra_pieza(
    base_desechable: ModuleType, crear_base_demo: Any,
) -> None:
    base = crear_base_demo()
    with psycopg.connect(base.conexion) as conexion:
        plantilla_id = conexion.execute(
            "INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)"
            " SELECT a.asignatura_id, pe.periodo_id, 1 FROM abet.asignatura a, abet.periodo pe"
            " WHERE a.codigo = '450046' AND pe.codigo = '2026-2' RETURNING plantilla_id").fetchone()[0]
        conexion.execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                         " VALUES (%s, 1, 'Informe', 'Informe', ARRAY['pdf'], true, 'GRUPO')", (plantilla_id,))
        conexion.commit()
    with pytest.raises(base_desechable.ErrorDeBase, match=r"no es la versión 1 del par con la sola pieza «Paper»"):
        _psql(base_desechable, base)
    with psycopg.connect(base.conexion) as conexion:
        assert conexion.execute(PLANTILLAS_450046).fetchall() == [(plantilla_id, 1, "2026-2", 1)]
        assert conexion.execute("SELECT count(*) FROM abet.pieza_plantilla WHERE pieza = 'Paper'").fetchone() == (0,)


def test_br_trabajos_03_el_guion_no_escribe_nada_si_una_version_mayor_del_par_ya_manda(
    base_desechable: ModuleType, crear_base_demo: Any,
) -> None:
    base = crear_base_demo()
    with psycopg.connect(base.conexion) as conexion:
        plantilla_id = conexion.execute(
            "INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)"
            " SELECT a.asignatura_id, pe.periodo_id, 2 FROM abet.asignatura a, abet.periodo pe"
            " WHERE a.codigo = '450046' AND pe.codigo = '2026-2' RETURNING plantilla_id").fetchone()[0]
        conexion.execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                         " VALUES (%s, 1, 'Paper', 'Paper', ARRAY['pdf'], true, 'ALUMNO')", (plantilla_id,))
        conexion.commit()
    with pytest.raises(base_desechable.ErrorDeBase, match=r"\(del par true, versión 2, piezas 1\|Paper\|Paper\|pdf\|"):
        _psql(base_desechable, base)
    with psycopg.connect(base.conexion) as conexion:
        # La versión 1 que el guion alcanzó a insertar se deshizo con el resto.
        assert conexion.execute(PLANTILLAS_450046).fetchall() == [(plantilla_id, 2, "2026-2", 1)]


def test_br_trabajos_03_el_guion_se_detiene_si_falta_la_asignatura(
    base_desechable: ModuleType, crear_base_demo: Any,
) -> None:
    base = crear_base_demo()
    with psycopg.connect(base.conexion) as conexion:
        conexion.execute("UPDATE abet.asignatura SET codigo = '459999' WHERE codigo = '450046'")
        conexion.commit()
    with pytest.raises(base_desechable.ErrorDeBase, match="Falta la asignatura 450046 o el periodo 2026-2"):
        _psql(base_desechable, base)
    with psycopg.connect(base.conexion) as conexion:
        assert conexion.execute("SELECT count(*) FROM abet.plantilla_trabajos").fetchone() == (1,)
