"""Escenarios de US-235 en leyenda_de_competencias.feature (spec 011, cambio del 2026-12-10): `nombre` y `so` de cada
competencia y `so_descripcion` de cada indicador de la ruta 28 (de cada fila hasta el 2026-12-18, T805 de la spec 026).

El .feature manda. Cada «Entonces» se comprueba contra la respuesta de la API real, con la base desechable de la spec 011
y las cargas del oráculo, sin dobles del sistema bajo prueba. Los nombres y las descripciones están escritos a mano desde
los catálogos AMB-2026 (V1_03) e IND-2026 (V1_12). Los escenarios que cambian el catálogo lo hacen con la conexión del
dueño de la copia propia de la base, que se borra al terminar. El escenario con @delegado_a_vitest lo prueba Vitest, y aquí
se exige, con ABET_FRONT_RAIZ y el mismo molde de test_pantallas_del_tablero_feature.py, que el Front tenga una prueba viva con
su título exacto (cambio del 2026-12-18, spec 026, T805).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, scenario, then, when
from pytest_bdd.scenario import scenario_wrapper_template_registry

from .escenarios_011 import COORDINACION, QUIMICA, api_011, base, oraculo, plantilla_011, seccion
from .test_pantallas_del_tablero_feature import _generador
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


@scenario(FEATURE, "Cada indicador trae la descripción del SO de su catálogo")
def test_descripcion_del_so() -> None: ...


@scenario(FEATURE, "La descripción del SO es la de la versión de catálogo de la carrera de la carga")
def test_descripcion_de_su_version() -> None: ...


@scenario(FEATURE, "escribe una definición por competencia del segmentador, con su SO y su descripción")
def test_definicion_por_competencia_en_vitest() -> None: ...


def exigir_prueba_de_vitest(titulo: str, pruebas: list[Any]) -> str:
    """El archivo de la prueba viva de Vitest, en tests/, con el título exacto. Falla con el título que falta."""
    del_titulo = [p for p in pruebas if p.tipo == "Vitest" and p.titulo == titulo]
    assert del_titulo, f"el Front no tiene una prueba de Vitest con el título exacto «{titulo}»"
    vivas = [p for p in del_titulo if not p.pendiente]
    assert vivas, f"la prueba del Front «{titulo}» es un it.todo o un skip ({', '.join(p.archivo for p in del_titulo)})"
    ajenas = [p.archivo for p in vivas if not p.archivo.startswith("tests/")]
    assert not ajenas, f"«{titulo}» está en {', '.join(ajenas)} y debería estar en tests/"
    return "; ".join(sorted({p.archivo for p in vivas}))


@pytest.fixture(autouse=True)
def prueba_delegada_a_vitest(request: pytest.FixtureRequest) -> None:
    """Para el escenario @delegado_a_vitest, exige la prueba del Front y deja su archivo en la propiedad del escenario."""
    plantilla = scenario_wrapper_template_registry.get(request.node.function)
    if plantilla is None or "delegado_a_vitest" not in plantilla.tags:
        return
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    if not raiz:
        pytest.skip("Sin ABET_FRONT_RAIZ no se busca la prueba de pantalla en el Front; la CI del Back la pasa.")
    assert Path(raiz).is_dir(), f"ABET_FRONT_RAIZ no es una carpeta: {raiz}"
    archivo = exigir_prueba_de_vitest(plantilla.name, _generador().pruebas_del_front(Path(raiz)))
    request.node.user_properties.append(("delegado_a_vitest", f"{plantilla.name} → {archivo}"))


@given("coordinacion@example.invalid en P8 con la respuesta simulada de la ruta 28 de Ambiental")
def _p8_simulada() -> None:
    """El paso lo comprueba el Front. Aquí solo cuenta la prueba que lo liga."""


# Cambio del 2026-12-18 (spec 026, juez a ciegas T821, AD-453). El paso decía «abre «Resumen del curso»», y el botón de la coordinación de la
# carrera dice ahora «Resumen de la carrera».
@when("abre «Resumen de la carrera»")
def _abre_resumen() -> None:
    """El paso lo comprueba el Front."""


@then("debajo del lienzo hay una leyenda con «G4 · Trabajo colaborativo» y su «SO 5», y «G8 · Comportamiento ético» y su «SO 4», cada SO con su descripción")
def _leyenda_debajo() -> None:
    """El paso lo comprueba el Front."""


def test_una_prueba_ausente_o_saltada_del_front_hace_fallar_la_ligadura() -> None:
    """Lo que no debe pasar. Un título que no existe, un it.skip y una prueba fuera de tests/ no cuentan como cobertura."""
    class Prueba:
        def __init__(self, titulo: str, archivo: str, pendiente: bool = False, tipo: str = "Vitest") -> None:
            self.titulo, self.archivo, self.pendiente, self.tipo = titulo, archivo, pendiente, tipo

    titulo = "escribe una definición por competencia del segmentador, con su SO y su descripción"
    assert exigir_prueba_de_vitest(titulo, [Prueba(titulo, "tests/tablero/a.test.tsx")]) == "tests/tablero/a.test.tsx"
    with pytest.raises(AssertionError, match="título exacto"):
        exigir_prueba_de_vitest(titulo, [Prueba("otro título", "tests/tablero/a.test.tsx")])
    with pytest.raises(AssertionError, match="título exacto"):
        exigir_prueba_de_vitest(titulo, [Prueba(titulo, "e2e/a.spec.ts", tipo="Playwright")])
    with pytest.raises(AssertionError, match="it.todo o un skip"):
        exigir_prueba_de_vitest(titulo, [Prueba(titulo, "tests/tablero/a.test.tsx", pendiente=True)])
    with pytest.raises(AssertionError, match="debería estar en tests/"):
        exigir_prueba_de_vitest(titulo, [Prueba(titulo, "src/a.test.tsx")])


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


def _indicador(caso, asignatura, numero, pi, periodo="2026-2"):
    """La entrada de `indicadores` a la que apunta la fila de la sección y el PI (spec 026, T805: la fila ya no trae so_descripcion)."""
    return caso["datos"]["indicadores"][la_fila(caso["datos"], periodo, asignatura, numero, pi)[1]["indicador"]]


@then("el indicador de la fila de 6511-401 en el PI 3.1 trae la descripción del SO 3 de AMB-2026 y el del PI 5.1 trae la del SO 5")
def descripciones_de_6511(caso):
    assert _indicador(caso, "6511", "401", "3.1")["so_descripcion"] == AMB_SO_3
    assert _indicador(caso, "6511", "401", "5.1")["so_descripcion"] == AMB_SO_5


@then("el indicador de la fila de 450002-413 en el PI 5.1 trae la misma descripción del SO 5 que el de 6511-401")
def descripcion_de_450002(caso):
    assert _indicador(caso, "450002", "413", "5.1")["so_descripcion"] == AMB_SO_5


@then("ninguna fila trae `so_descripcion`")
def ninguna_fila_con_so_descripcion(caso):
    assert caso["datos"]["filas"]
    assert all("so_descripcion" not in f for f in caso["datos"]["filas"])


@then("el indicador de cada fila de 5643, del SO 6, trae la descripción del SO 6 de IND-2026")
def descripcion_industrial(caso):
    filas = caso["datos"]["filas"]
    assert len(filas) == 3 and {f["so"] for f in filas} == {6}
    assert {caso["datos"]["indicadores"][f["indicador"]]["so_descripcion"] for f in filas} == {IND_SO_6}
    assert all("so_descripcion" not in f for f in filas)


@then("esa descripción no es la del SO 6 de AMB-2026")
def no_es_la_de_ambiental(caso):
    assert IND_SO_6 != AMB_SO_6
    assert all(i["so_descripcion"] != AMB_SO_6 for i in caso["datos"]["indicadores"])
