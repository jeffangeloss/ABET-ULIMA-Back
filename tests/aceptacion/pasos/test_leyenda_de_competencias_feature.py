"""Escenarios de US-235 en leyenda_de_competencias.feature (spec 011, cambio del 2026-12-10): `nombre` y `so` de cada
competencia y `so_descripcion` de cada fila de la ruta 28.

El .feature manda. Cada «Entonces» se comprueba contra la respuesta de la API real, con la base desechable de la spec 011
y las cargas del oráculo, sin dobles del sistema bajo prueba. Los nombres y las descripciones están escritos a mano desde
los catálogos AMB-2026 (V1_03) e IND-2026 (V1_12). Los escenarios que cambian el catálogo lo hacen con la conexión del
dueño de la copia propia de la base, que se borra al terminar. El escenario con @delegado_a_vitest lo prueba Vitest.
"""

from __future__ import annotations

import pytest
from pytest_bdd import given, scenario, then, when

from .escenarios_011 import COORDINACION, QUIMICA, api_011, base, oraculo, plantilla_011, seccion
from .test_tablero_de_la_coordinacion_feature import RUTA, cuerpo, la_fila, pedir

pytestmark = pytest.mark.base
FEATURE = "specs/011-historico-y-competencias/aceptacion/leyenda_de_competencias.feature"

# Descripciones escritas a mano desde V1_03 y V1_12.
AMB_SO_3 = "Habilidad para comunicarse efectivamente con una variedad de audiencias."
AMB_SO_5 = ("Habilidad para trabajar efectivamente en un equipo cuyos miembros provean liderazgo, la creación de un ambiente "
            "colaborativo e inclusivo, de modo que se establezcan metas, planifiquen tareas y tracen objetivos.")
AMB_SO_6 = ("Habilidad para desarrollar y realizar experimentos apropiados, analizar e interpretar la data y usar juicios "
            "ingenieriles para obtener conclusiones.")
IND_SO_6 = ("Habilidad para desarrollar y realizar experimentos apropiados, analizar e interpretar los datos y usar juicios "
            "de ingeniería para obtener conclusiones.")


@scenario(FEATURE, "Cada competencia de una fila trae su nombre y el SO al que aporta")
def test_nombre_y_so() -> None: ...


@scenario(FEATURE, "Una competencia que aporta a dos SO trae los dos en orden ascendente")
def test_dos_so() -> None: ...


@scenario(FEATURE, "Una competencia sin SO no sale en ninguna fila y ninguna lista de SO sale vacía")
def test_sin_so() -> None: ...


@scenario(FEATURE, "Cada fila trae la descripción del SO de su catálogo")
def test_descripcion_del_so() -> None: ...


@scenario(FEATURE, "La descripción del SO es la de la versión de catálogo de la carrera de la carga")
def test_descripcion_de_su_version() -> None: ...


@pytest.fixture
def caso(api_011):
    return {"api": api_011}


def _ambiental(caso):
    caso["correo"] = COORDINACION
    for asignatura in ("450002", "5674", "6511"):
        oraculo(caso["api"], "2026-2", asignatura)


def _aporte(api, competencia, so):
    """Suma al catálogo AMB-2026 una fila de abet.competencia_so, como lo haría una versión nueva del catálogo."""
    api.dueno.execute("""
        INSERT INTO abet.competencia_so (catalogo_version_id, competencia_id, so_id)
        SELECT k.catalogo_version_id, k.competencia_id, s.so_id
        FROM abet.competencia k JOIN abet.so s ON s.catalogo_version_id = k.catalogo_version_id AND s.numero = %s
        JOIN abet.catalogo_version v ON v.catalogo_version_id = k.catalogo_version_id AND v.codigo = 'AMB-2026'
        WHERE k.codigo = %s""", (so, competencia))


@given("una base desechable de la spec 011 con las cargas de Ambiental y de Química de 2026")
def base_011(caso):
    assert seccion(caso["api"], "2026-2", "6511", "401") and seccion(caso["api"], "2026-1", "5643", "701")
    assert caso["api"].uno("SELECT count(*) FROM abet.carga") == 0


@given("coordinacion@example.invalid con las cargas de Ambiental de 2026-2")
def ambiental(caso):
    _ambiental(caso)


@given("coordinacion@example.invalid con las cargas de Ambiental de 2026-2 y G4 aportando también al SO 3")
def ambiental_con_g4_en_so_3(caso):
    _aporte(caso["api"], "G4", 3)
    _ambiental(caso)


@given("coordinacion@example.invalid con las cargas de Ambiental de 2026-2 y G2, que no aporta a ningún SO, asignada a 6511")
def ambiental_con_g2_asignada(caso):
    api = caso["api"]
    assert api.uno("SELECT count(*) FROM abet.competencia_so cs JOIN abet.competencia k USING (competencia_id) "
                   "WHERE k.codigo = 'G2' AND k.catalogo_version_id = (SELECT catalogo_version_id FROM abet.catalogo_version "
                   "WHERE codigo = 'AMB-2026')") == 0
    api.dueno.execute("""
        INSERT INTO abet.asignatura_competencia (catalogo_version_id, asignatura_id, competencia_id, estadio)
        SELECT k.catalogo_version_id, a.asignatura_id, k.competencia_id, 'INICIAL'
        FROM abet.competencia k JOIN abet.catalogo_version v ON v.catalogo_version_id = k.catalogo_version_id
        JOIN abet.asignatura a ON a.codigo = '6511'
        WHERE v.codigo = 'AMB-2026' AND k.codigo = 'G2'""")
    _ambiental(caso)


@given("coordinador.quimica@example.invalid con las cargas de Química de 2026-1")
def quimica(caso):
    caso["correo"] = QUIMICA
    oraculo(caso["api"], "2026-1", "5643")


@when("pide GET /api/tablero")
def pedir_tablero(caso):
    pedir(caso)
    assert RUTA == "/api/tablero"
    caso["datos"] = cuerpo(caso["respuesta"])


def _competencias(caso, asignatura, numero, pi):
    return la_fila(caso["datos"], "2026-2", asignatura, numero, pi)[1]["competencias"]


@then("la fila de 6511-401 en el PI 3.1 trae `G3` con el nombre «Comunicación efectiva» y `so` [3]")
def g3_de_6511(caso):
    assert _competencias(caso, "6511", "401", "3.1") == [
        {"codigo": "G3", "estadio": "INICIAL", "nombre": "Comunicación efectiva", "so": [3]}]


@then("la fila de 6511-401 en el PI 5.1 trae `G4` con el nombre «Trabajo colaborativo» y `so` [5]")
def g4_de_6511(caso):
    assert _competencias(caso, "6511", "401", "5.1") == [
        {"codigo": "G4", "estadio": "INICIAL", "nombre": "Trabajo colaborativo", "so": [5]}]


@then("la fila de 450002-413 en el PI 5.1 trae `G4` con el nombre «Trabajo colaborativo» y `so` [5]")
def g4_de_450002(caso):
    # lo que no debe pasar: G8, que también tiene 450002 pero aporta al SO 4, no entra a una fila del SO 5
    assert _competencias(caso, "450002", "413", "5.1") == [
        {"codigo": "G4", "estadio": "REFUERZO", "nombre": "Trabajo colaborativo", "so": [5]}]


@then("la fila de 6511-401 en el PI 3.1 trae `G3` con `so` [3] y `G4` con `so` [3, 5], en ese orden")
def g3_y_g4_en_so_3(caso):
    assert [(c["codigo"], c["so"]) for c in _competencias(caso, "6511", "401", "3.1")] == [("G3", [3]), ("G4", [3, 5])]


@then("la fila de 6511-401 en el PI 5.1 trae `G4` con `so` [3, 5]")
def g4_de_6511_con_dos_so(caso):
    assert [(c["codigo"], c["so"]) for c in _competencias(caso, "6511", "401", "5.1")] == [("G4", [3, 5])]


@then("la fila de 450002-413 en el PI 5.1 trae `G4` con `so` [3, 5]")
def g4_de_450002_con_dos_so(caso):
    assert [(c["codigo"], c["so"]) for c in _competencias(caso, "450002", "413", "5.1")] == [("G4", [3, 5])]


@then("ninguna fila trae `G2`")
def sin_g2(caso):
    assert caso["datos"]["filas"]
    assert "G2" not in {c["codigo"] for f in caso["datos"]["filas"] for c in f["competencias"]}


@then("toda competencia de toda fila trae su `so` con el SO de su fila")
def so_no_vacio(caso):
    competencias = [(f["so"], c) for f in caso["datos"]["filas"] for c in f["competencias"]]
    assert competencias
    for so_de_la_fila, competencia in competencias:
        assert competencia["so"] != [] and so_de_la_fila in competencia["so"], competencia


@then("la fila de 6511-401 en el PI 3.1 trae la descripción del SO 3 de AMB-2026 y la del PI 5.1 trae la del SO 5")
def descripciones_de_6511(caso):
    assert la_fila(caso["datos"], "2026-2", "6511", "401", "3.1")[1]["so_descripcion"] == AMB_SO_3
    assert la_fila(caso["datos"], "2026-2", "6511", "401", "5.1")[1]["so_descripcion"] == AMB_SO_5


@then("la fila de 450002-413 en el PI 5.1 trae la misma descripción del SO 5 que la de 6511-401")
def descripcion_de_450002(caso):
    assert la_fila(caso["datos"], "2026-2", "450002", "413", "5.1")[1]["so_descripcion"] == AMB_SO_5


@then("cada fila de 5643, del SO 6, trae la descripción del SO 6 de IND-2026")
def descripcion_industrial(caso):
    filas = caso["datos"]["filas"]
    assert len(filas) == 3 and {f["so"] for f in filas} == {6}
    assert {f["so_descripcion"] for f in filas} == {IND_SO_6}


@then("esa descripción no es la del SO 6 de AMB-2026")
def no_es_la_de_ambiental(caso):
    assert IND_SO_6 != AMB_SO_6
    assert all(f["so_descripcion"] != AMB_SO_6 for f in caso["datos"]["filas"])
