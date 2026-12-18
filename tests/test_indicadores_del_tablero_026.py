"""armar_indicadores() de abet_carga/resultados.py, la lista cerrada de indicadores de la ruta 28 (spec 026, T784, AD-438).

Es una función pura: recibe las filas que lee filas_del_tablero() con su versión de catálogo y la descripción del PI, y devuelve las
entradas de `indicadores` y las filas con su posición. Cada prueba dice lo que debe pasar y lo que no debe pasar (AGENTS.md, regla 8),
con esperados escritos a mano y datos inventados.
"""

from __future__ import annotations

from abet_carga import resultados


def fila(carrera: str, version: int | None, so: int, pi: str, *, pi_descripcion: str | None = "PI", so_descripcion: str | None = "SO"):
    return {"seccion_id": 1, "carrera": carrera, "catalogo_version_id": version, "so": so, "pi": pi, "logrados": 1,
            "so_descripcion": so_descripcion, "pi_descripcion": pi_descripcion}


def test_un_mismo_indicador_en_varias_filas_es_una_sola_entrada_y_las_filas_apuntan_a_ella() -> None:
    filas = [fila("AMB", 1, 4, "4.1"), fila("AMB", 1, 4, "4.1"), fila("AMB", 1, 4, "4.2")]
    indicadores = resultados.armar_indicadores(filas)
    assert indicadores == [
        {"carrera": "AMB", "so": 4, "pi": "4.1", "so_descripcion": "SO", "pi_descripcion": "PI"},
        {"carrera": "AMB", "so": 4, "pi": "4.2", "so_descripcion": "SO", "pi_descripcion": "PI"}]
    assert [f["indicador"] for f in filas] == [0, 0, 1]


def test_el_mismo_codigo_de_pi_en_dos_carreras_da_dos_entradas_con_su_descripcion() -> None:
    filas = [fila("IND", 2, 4, "4.1", pi_descripcion="de Industrial"), fila("AMB", 1, 4, "4.1", pi_descripcion="de Ambiental")]
    indicadores = resultados.armar_indicadores(filas)
    assert [(i["carrera"], i["pi_descripcion"]) for i in indicadores] == [("AMB", "de Ambiental"), ("IND", "de Industrial")]
    assert [f["indicador"] for f in filas] == [1, 0]


def test_la_version_de_catalogo_separa_entradas_de_la_misma_carrera_so_y_pi() -> None:
    # AD-438. Una carrera con dos versiones de catálogo en dos periodos puede describir distinto el mismo PI.
    filas = [fila("AMB", 7, 4, "4.1", pi_descripcion="versión nueva"), fila("AMB", 3, 4, "4.1", pi_descripcion="versión vieja"),
             fila("AMB", 7, 4, "4.1", pi_descripcion="versión nueva")]
    indicadores = resultados.armar_indicadores(filas)
    assert [i["pi_descripcion"] for i in indicadores] == ["versión vieja", "versión nueva"]
    assert [f["indicador"] for f in filas] == [1, 0, 1]
    # lo que no debe pasar: la entrada no lleva la versión, que es parte de la clave y no de la respuesta
    assert all(set(i) == {"carrera", "so", "pi", "so_descripcion", "pi_descripcion"} for i in indicadores)
    assert all("catalogo_version_id" not in f and "pi_descripcion" not in f for f in filas)
    # Cambio del 2026-12-18 (spec 026, T805). La fila tampoco lleva so_descripcion, que queda solo en su entrada.
    assert all("so_descripcion" not in f for f in filas)


def test_la_descripcion_del_so_viaja_en_la_entrada_y_no_en_la_fila() -> None:
    filas = [fila("AMB", 1, 4, "4.1", so_descripcion="descripción del SO 4"), fila("AMB", 1, 5, "5.1", so_descripcion="descripción del SO 5")]
    indicadores = resultados.armar_indicadores(filas)
    assert [(i["so"], i["so_descripcion"]) for i in indicadores] == [(4, "descripción del SO 4"), (5, "descripción del SO 5")]
    assert all("so_descripcion" not in f for f in filas)


def test_el_orden_es_estable_por_carrera_so_y_pi_numerico_sin_depender_del_orden_de_las_filas() -> None:
    codigos = [("IND", 1, "1.1"), ("AMB", 4, "4.10"), ("AMB", 4, "4.2"), ("AMB", 3, "3.1"), ("AMB", 4, "4.1")]
    esperado = [("AMB", 3, "3.1"), ("AMB", 4, "4.1"), ("AMB", 4, "4.2"), ("AMB", 4, "4.10"), ("IND", 1, "1.1")]
    for filas in ([fila(c, 1, so, pi) for c, so, pi in codigos], [fila(c, 1, so, pi) for c, so, pi in reversed(codigos)]):
        indicadores = resultados.armar_indicadores(filas)
        assert [(i["carrera"], i["so"], i["pi"]) for i in indicadores] == esperado
        # cada fila apunta a la entrada de su propio código
        assert all((indicadores[f["indicador"]]["carrera"], indicadores[f["indicador"]]["pi"]) == (f["carrera"], f["pi"])
                   for f in filas)


def test_un_pi_sin_descripcion_conserva_su_entrada_con_null() -> None:
    filas = [fila("AMB", None, 4, "4.1", pi_descripcion=None, so_descripcion=None)]
    assert resultados.armar_indicadores(filas) == [
        {"carrera": "AMB", "so": 4, "pi": "4.1", "so_descripcion": None, "pi_descripcion": None}]
    assert filas[0]["indicador"] == 0


def test_sin_filas_no_hay_indicadores() -> None:
    assert resultados.armar_indicadores([]) == []
