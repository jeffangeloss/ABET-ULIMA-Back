"""Regla de la meta y conversión de cifras de la ruta 12 (T031 de la spec 004, BR-RESULTADOS-05 y BR-RESULTADOS-06).

abet_carga/resultados.py decide en una función pura si un indicador de desempeño (performance indicator, PI) está en
la meta y convierte las cifras de abet.v_r17_por_pi en números de JavaScript Object Notation (JSON). La ruta
GET /api/resultados y el plan de acción del bloque II del R-17 (_plan_de_accion de abet_carga/r17.py) usan la misma
función, así que la pantalla y la constancia nunca discrepan en la meta.

Cambio del 2026-12-06 (spec 015, T021). Suma las pruebas de las tres cifras de la meta de BR-RESULTADOS-20,
alumnos_para_la_meta, faltan_para_la_meta y pasa_la_meta_por, que abet_carga/resultados.py calcula con Decimal y el
redondeo de numeric de PostgreSQL, y que T022 compara con la base.
"""

from __future__ import annotations

import decimal
import json
from decimal import Decimal

import pytest

from abet_carga import r17, resultados

D = Decimal


@pytest.mark.parametrize(
    ("logro", "meta", "esperado"),
    [
        (D("80.0"), D("80.0"), True),     # el 80,0 % justo llega a la meta (escenario «El 80,0 % justo queda en la meta»)
        (D("81.8"), D("80.0"), True),
        (D("79.9"), D("80.0"), False),
        (D("63.6"), D("80.0"), False),
        (D("0.0"), D("80.0"), False),     # un logro de 0,0 % es una cifra y no la falta de una
        (D("90.9"), D("70.0"), True),
        (None, D("80.0"), None),          # PI sin calificaciones o sin nivel esperado definido
        (D("63.6"), None, None),          # conjunto de reglas sin META_LOGRO definida
        (None, None, None),
    ],
)
def test_br_resultados_06_en_meta_es_llegar_a_la_meta_o_superarla(logro: Decimal | None, meta: Decimal | None,
                                                                   esperado: bool | None) -> None:
    assert resultados.en_meta(logro, meta) is esperado


@pytest.mark.parametrize(
    ("valor", "json_esperado"),
    [(D("63.6"), "63.6"), (D("80.0"), "80.0"), (D("0.0"), "0.0"), (D("100.0"), "100.0"), (D("54.5"), "54.5"),
     (None, "null")],
)
def test_br_resultados_05_cada_cifra_viaja_como_numero_json_y_el_nulo_como_null(valor: Decimal | None,
                                                                                json_esperado: str) -> None:
    convertida = resultados.cifra(valor)
    assert json.dumps(convertida) == json_esperado
    assert convertida is None or isinstance(convertida, float)


@pytest.mark.parametrize("logro", [None, D("0.0"), D("54.5"), D("69.9"), D("70.0"), D("79.9"), D("80.0"), D("90.9")])
@pytest.mark.parametrize("meta", [None, D("70.0"), D("80.0")])
def test_br_resultados_06_el_plan_de_accion_del_r17_sigue_la_misma_regla(logro: Decimal | None,
                                                                        meta: Decimal | None) -> None:
    texto = r17._plan_de_accion({"pct_logro_sobre_calificados": logro, "meta_logro_pct": meta})
    if logro is None or meta is None:
        assert texto is None
    else:
        assert texto == (r17.LOGRADO if logro >= meta else r17.NO_LOGRADO)
    assert (texto == r17.LOGRADO) is (resultados.en_meta(logro, meta) is True)


@pytest.mark.parametrize(
    ("logro", "meta", "corte", "esperado"),
    [
        (D("80.0"), D("80.0"), D("75.0"), "VERDE"),
        (D("81.8"), D("80.0"), D("75.0"), "VERDE"),
        (D("77.8"), D("80.0"), D("75.0"), "AMBAR"),
        (D("75.0"), D("80.0"), D("75.0"), "AMBAR"),
        (D("74.9"), D("80.0"), D("75.0"), "ROJO"),
        (D("72.7"), D("80.0"), D("75.0"), "ROJO"),
        (D("77.8"), D("80.0"), None, "ROJO"),
        (D("75.0"), D("80.0"), None, "ROJO"),
        (D("80.0"), D("80.0"), None, "VERDE"),
        (D("0.0"), D("80.0"), D("0.0"), "AMBAR"),
        (None, D("80.0"), D("75.0"), "SIN_DATO"),
        (D("77.8"), None, D("75.0"), "SIN_DATO"),
        (None, None, None, "SIN_DATO"),
    ],
)
def test_br_mejora_02_semaforo_por_meta_y_corte_rojo(logro, meta, corte, esperado):
    assert resultados.semaforo(logro, meta, corte) == esperado


@pytest.mark.parametrize(
    ("semaforo", "esperado"),
    [
        ("VERDE", "BUENA_PRACTICA"),
        ("AMBAR", "OPORTUNIDAD_MEJORA"),
        ("ROJO", "OPORTUNIDAD_MEJORA"),
        ("SIN_DATO", None),
    ],
)
def test_br_mejora_03_tipo_de_registro_por_semaforo(semaforo, esperado):
    assert resultados.tipo_de_registro(semaforo) == esperado


@pytest.mark.parametrize(
    ("pi", "logro", "meta", "nivel_esperado", "texto"),
    [
        ("5.1", D("63.6"), D("80.0"), 3, "5.1: 63,6 % de alumnos en nivel Satisfactorio o más. Meta 80,0 %."),
        ("5.3", D("80.0"), D("80.0"), 3, "5.3: 80,0 % de alumnos en nivel Satisfactorio o más. Meta 80,0 %."),
        ("5.1", D("90.9"), D("70.0"), 2, "5.1: 90,9 % de alumnos en nivel En proceso o más. Meta 70,0 %."),
        ("5.2", D("0"), D("80"), 1, "5.2: 0,0 % de alumnos en nivel No satisfactorio o más. Meta 80,0 %."),
        ("5.2", D("100"), D("80"), 4, "5.2: 100,0 % de alumnos en nivel Sobresaliente o más. Meta 80,0 %."),
        ("5.3", None, D("80.0"), 3, "5.3: sin calificaciones en esta carga."),
        ("5.1", D("63.6"), None, 3, "5.1: las reglas de la carrera aún no definen la meta o el nivel esperado."),
        ("5.1", D("63.6"), D("80.0"), None, "5.1: las reglas de la carrera aún no definen la meta o el nivel esperado."),
        ("5.1", None, D("80.0"), None, "5.1: las reglas de la carrera aún no definen la meta o el nivel esperado."),
    ],
)
def test_br_mejora_01_redactar_hallazgo_con_cifras_y_casos_sin_cifra(pi, logro, meta, nivel_esperado, texto):
    assert resultados.redactar_hallazgo(pi, logro, meta, nivel_esperado) == texto


# Spec 015, T021. BR-RESULTADOS-20, las tres cifras de la meta con el redondeo del R-17.

@pytest.mark.parametrize(
    ("calificados", "meta", "pide"),
    [
        (3, D("66.7"), 2),      # 2 de 3 da 66,666… y ROUND lo deja en 66,7, así que no pide 3
        (16, D("81.3"), 13),    # 13 de 16 da 81,25 y ROUND de numeric lo sube a 81,3, que un float deja en 81,2
        (21, D("81.0"), 17),    # 17 de 21 da 80,95… y ROUND lo deja en 81,0
        (22, D("80.0"), 18),
        (11, D("80.0"), 9),
        (10, D("100.0"), 10),
        (10, D("0.0"), 0),      # con una meta de 0 % basta con 0 alumnos
        (1, D("50.0"), 1),
    ],
)
def test_br_resultados_20_el_numero_que_pide_la_meta_usa_el_redondeo_del_r17(calificados: int, meta: Decimal,
                                                                            pide: int) -> None:
    assert resultados.alumnos_para_la_meta(calificados, meta) == pide
    porcentaje = lambda n: (D(100) * n / calificados).quantize(D("0.1"), rounding=decimal.ROUND_HALF_UP)  # noqa: E731
    assert porcentaje(pide) >= meta
    assert pide == 0 or porcentaje(pide - 1) < meta


def test_br_resultados_20_la_meta_entra_como_decimal_y_un_float_cambia_el_redondeo() -> None:
    # 13 de 16 es 81,25. Con ROUND_HALF_UP llega a 81,3, y el float 81.25 que da round() queda en 81.2 y pediría 14.
    assert round(100 * 13 / 16, 1) == 81.2
    assert resultados.alumnos_para_la_meta(16, D("81.3")) == 13


@pytest.mark.parametrize(
    ("logrados", "calificados", "logro", "meta", "esperado"),
    [
        (9, 11, D("81.8"), D("80.0"), (9, 0, 0)),      # llega justo: 9 de 11 pide 9
        (10, 11, D("90.9"), D("80.0"), (9, 0, 1)),     # la pasa por uno
        (6, 11, D("54.5"), D("80.0"), (9, 3, 0)),      # le faltan tres
        (8, 11, D("72.7"), D("70.0"), (8, 0, 0)),      # con R-PRUEBA-APROBADO, 8 de 11 llega justo
        (10, 11, D("90.9"), D("70.0"), (8, 0, 2)),
        (0, 10, D("0.0"), D("0.0"), (0, 0, 0)),        # la meta de 0 % pide 0 y nadie le falta
        (0, 10, D("0.0"), D("80.0"), (8, 8, 0)),       # un logro de 0,0 % es una cifra y no un nulo
    ],
)
def test_br_resultados_20_faltan_y_pasa_salen_de_los_logrados_y_de_lo_que_pide_la_meta(
        logrados: int, calificados: int, logro: Decimal, meta: Decimal, esperado: tuple[int, int, int]) -> None:
    assert resultados.cifras_de_la_meta(logrados, calificados, logro, meta) == esperado
    pide, faltan, pasa = esperado
    assert (faltan == 0) is (resultados.en_meta(logro, meta) is True)
    assert min(faltan, pasa) == 0 and logrados + faltan - pasa == pide


@pytest.mark.parametrize(
    ("logrados", "calificados", "logro", "meta"),
    [
        (None, 0, None, D("80.0")),     # PI sin calificaciones
        (None, 11, None, D("80.0")),    # NIVEL_ESPERADO sin definir
        (6, 11, D("54.5"), None),       # META_LOGRO sin definir
        (None, 0, None, None),
    ],
)
def test_br_resultados_20_las_tres_cifras_son_nulas_si_y_solo_si_en_meta_es_nulo(
        logrados: int | None, calificados: int, logro: Decimal | None, meta: Decimal | None) -> None:
    assert resultados.en_meta(logro, meta) is None
    assert resultados.cifras_de_la_meta(logrados, calificados, logro, meta) == (None, None, None)


def test_br_resultados_20_las_cifras_son_enteros_de_python_y_nunca_decimales() -> None:
    cifras = resultados.cifras_de_la_meta(6, 11, D("54.5"), D("80.0"))
    assert all(type(cifra) is int for cifra in cifras)
    assert json.dumps(cifras) == "[9, 3, 0]"
