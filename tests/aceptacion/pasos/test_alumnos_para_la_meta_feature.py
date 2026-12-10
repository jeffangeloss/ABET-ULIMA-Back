"""Pasos de US-124 en alumnos_para_la_meta.feature (spec 015, BR-RESULTADOS-20), ejecutables con pytest-bdd en español.

El .feature manda. Ningún paso cambia una cifra ni un texto para que el escenario pase, y cada «Entonces» se comprueba
contra la respuesta de la ruta 12 o de la ruta 13, contra la función de abet_carga/resultados.py o contra PostgreSQL, sin
dobles del sistema bajo prueba. Este módulo enlaza con @scenario los nueve escenarios del archivo, todos del Back.

El archivo no trae Antecedentes (spec 015, SIN_ANTECEDENTES de test_lectura_gherkin_es.py), así que la fixture
autouse de este módulo arma lo que ellos armarían en las demás specs: una base desechable con los datos de 2026-2 y los de
varias secciones, y la API con PERIODO_VIGENTE «2026-2» y R-2026-BORRADOR. Cada escenario trabaja en una copia propia
del clúster de tests/cluster_desechable.py, que se borra al terminar, y nunca toca otra base.

La comparación con PostgreSQL de T022 manda una sola consulta con generate_series. Para cada calificados de 1 a 60 y
cada meta de 50,0 a 100,0 en pasos de 0,1, la base devuelve la lista de logrados con ROUND(100.0 × logrados /
calificados, 1) >= meta, y el paso la compara con los logrados que la función de abet_carga/resultados.py da por
llegados, que son los mayores o iguales que alumnos_para_la_meta().

La lista cerrada de claves se compara con los ejemplos de las secciones 12.2 y 13.2 de docs/03-api/contrato.md del Front
cuando ABET_FRONT_RAIZ lo señala, y siempre con la lista que este módulo escribe a mano.
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import resultados

C = sys.modules["cargas_de_prueba"]
Escenario = Any
FEATURE = "specs/015-alumnos-para-la-meta/aceptacion/alumnos_para_la_meta.feature"
VALORES = {"verdadero": True, "falso": False, "nulo": None}
TRES = ("alumnos_para_la_meta", "faltan_para_la_meta", "pasa_la_meta_por")
CLAVES_RUTA_12 = ["so", "pi", "instrumento", "nivel_esperado", "estudiantes_por_nivel", "logrados", "calificados",
                  "sin_evidencia", "total", "pct_sobre_calificados", "pct_sobre_total", "meta_pct", "en_meta", *TRES]
# Cambio del 2026-12-10 (spec 021, BR-MEJORA-26). La ruta 13 suma descripcion_pi y llega a 20 claves; la ruta 12 sigue con 16.
CLAVES_RUTA_13 = [*CLAVES_RUTA_12, "semaforo", "hallazgo", "tipo_registro", "descripcion_pi"]
OCHO_CIFRAS = re.compile(r"(?<![0-9A-Za-z])[0-9]{8}(?![0-9A-Za-z])")


@scenario(FEATURE, "La 412 de 450002 trae cuántos alumnos pide la meta, cuántos faltan y por cuántos la pasa")
def test_la_412_trae_las_tres_cifras() -> None:
    """US-124, con sus tres Ejemplos."""


@scenario(FEATURE, "Las rutas 12 y 13 dan las mismas tres cifras de la meta")
def test_las_rutas_12_y_13_dan_lo_mismo() -> None:
    """US-124, BR-RESULTADOS-20."""


@scenario(FEATURE, "Con otro nivel esperado y otra meta la cifra sale del conjunto de reglas")
def test_con_otro_nivel_y_otra_meta() -> None:
    """US-124, R-PRUEBA-APROBADO con nivel 2 y meta 70 %."""


@scenario(FEATURE, "El número que pide la meta usa el redondeo del R-17")
def test_el_redondeo_es_el_del_r17() -> None:
    """US-124, con sus seis Ejemplos."""


@scenario(FEATURE, "Con una meta de 0 % la meta pide 0 alumnos y nadie le falta")
def test_con_meta_de_cero() -> None:
    """US-124, la meta de 0 %."""


@scenario(FEATURE, "La cifra coincide con la meta que decide PostgreSQL en todas las combinaciones")
def test_la_cifra_coincide_con_postgresql() -> None:
    """US-124, SC-002 (T022)."""


@scenario(FEATURE, "Un indicador sin calificaciones trae las tres cifras nulas y no un fracaso inventado")
def test_un_indicador_sin_calificaciones_trae_nulos() -> None:
    """US-124, la 410 con la columna 5.3 vacía."""


@scenario(FEATURE, "Con la meta sin definir ningún indicador trae cifras de la meta")
def test_con_la_meta_sin_definir_trae_nulos() -> None:
    """US-124, R-PRUEBA-SIN-META."""


@scenario(FEATURE, "Las rutas 12 y 13 traen solo su lista cerrada de claves con las tres nuevas")
def test_las_rutas_12_y_13_traen_su_lista_cerrada() -> None:
    """US-124, BR-RESULTADOS-09."""


@pytest.fixture(autouse=True)
def _base_de_la_spec_015(ctx: Escenario) -> None:
    ctx.crear_base("varias")
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "0")
    ctx.api.cliente()


# Ayudas

def _cuerpo(ctx: Escenario) -> dict[str, Any]:
    assert ctx.respuesta is not None and ctx.respuesta.status_code == 200, ctx.respuesta.text
    return ctx.respuesta.json()


def _indicador(ctx: Escenario, pi: str) -> dict[str, Any]:
    [indicador] = [i for i in _cuerpo(ctx)["indicadores"] if i["pi"] == pi]
    return indicador


def _valor(texto: str) -> Any:
    if texto in VALORES:
        return VALORES[texto]
    return float(texto) if "." in texto else int(texto)


def _campos(texto: str) -> dict[str, Any]:
    """Cada «clave valor» de una frase como «logrados 9, calificados 11, meta_pct 80.0 y en_meta verdadero»."""
    pares = re.findall(r"([a-z_]+) (nulo|verdadero|falso|-?[0-9]+(?:\.[0-9]+)?)", texto)
    assert pares, f"la frase {texto!r} no trae ningún campo"
    return {clave: _valor(valor) for clave, valor in pares}


def _comprobar(indicador: dict[str, Any], campos: dict[str, Any], enteros: bool = False) -> None:
    for clave, valor in campos.items():
        assert indicador[clave] == valor, (indicador["pi"], clave, indicador[clave])
        if enteros:
            assert type(indicador[clave]) is int, (indicador["pi"], clave, indicador[clave])


def _con_otro_conjunto(ctx: Escenario, version: str) -> None:
    ctx.reiniciar_api(carga=replace(ctx.api.ajustes.carga, conjunto_reglas=version))
    assert ctx.api.ajustes.carga.conjunto_reglas == version


def _indicadores_de_la_412(cuerpo: dict[str, Any]) -> list[dict[str, Any]]:
    [seccion] = [s for s in cuerpo["secciones"] if (s["asignatura"]["codigo"], s["numero"]) == ("450002", "412")]
    return seccion["indicadores"]


def _ejemplo_del_contrato(seccion: str) -> dict[str, Any] | None:
    """Respuesta de ejemplo de la sección 12.2 o 13.2 del contrato del Front, o None sin ABET_FRONT_RAIZ."""
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    contrato = Path(raiz) / "docs" / "03-api" / "contrato.md" if raiz else None
    if contrato is None or not contrato.is_file():
        return None
    texto = contrato.read_text(encoding="utf-8")
    bloque = texto.split(f"### {seccion}", 1)[1].split("```jsonc", 1)[1].split("```", 1)[0]
    return json.loads("\n".join(linea for linea in bloque.splitlines() if not linea.lstrip().startswith("//")))


# Dado, los conjuntos de reglas de prueba

@given(parsers.re(r'que la base tiene el conjunto "(?P<version>[^"]+)" de Ambiental en estado "APROBADO" con META_LOGRO 0,70, '
                  r'NIVEL_ESPERADO 2, CORTE_ROJO 0,50, TRATO_SIN_EVIDENCIA "SE_EXCLUYE_DEL_DENOMINADOR" y la conversión '
                  r'de sus 4 niveles, como en el caso A03 de pruebas\.sql'))
def _conjunto_aprobado(ctx: Escenario, version: str) -> None:
    assert version == C.APROBADO
    C.conjunto_aprobado(ctx.api.dueno, version)
    assert ctx.filas("SELECT estado FROM abet.conjunto_reglas WHERE version = %s", version) == [("APROBADO",)]


@given(parsers.re(r'la API configurada con CONJUNTO_REGLAS "(?P<version>[^"]+)"'))
def _api_con_otro_conjunto(ctx: Escenario, version: str) -> None:
    _con_otro_conjunto(ctx, version)


@given(parsers.re(r'que la base tiene el conjunto "(?P<version>[^"]+)" de Ambiental en estado "BORRADOR" con NIVEL_ESPERADO 3 '
                  r'en DEFINIDO y META_LOGRO en PENDIENTE, y la API configurada con ese CONJUNTO_REGLAS'))
def _conjunto_sin_meta(ctx: Escenario, version: str) -> None:
    assert version == C.SIN_META
    C.conjunto_sin_meta(ctx.api.dueno, version)
    estados = dict(ctx.filas("SELECT pv.clave, pv.estado FROM abet.parametro_valor pv"
                             " JOIN abet.conjunto_reglas cr USING (conjunto_reglas_id) WHERE cr.version = %s", version))
    assert (estados["META_LOGRO"], estados["NIVEL_ESPERADO"]) == ("PENDIENTE", "DEFINIDO"), estados
    assert ctx.filas("SELECT estado FROM abet.conjunto_reglas WHERE version = %s", version) == [("BORRADOR",)]
    _con_otro_conjunto(ctx, version)


# Cuando, las peticiones de este .feature

@when("se envían GET /api/cargas/{carga_id}/indicadores y GET /api/resultados?periodo=2026-2")
def _pide_las_dos_rutas(ctx: Escenario) -> None:
    cliente = ctx.sesion(ctx.extras["con_sesion"])
    ctx.respuesta = cliente.get(f"/api/cargas/{ctx.carga_id}/indicadores")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    ctx.extras["ruta_13"] = ctx.respuesta.json()
    ctx.extras["ruta_12"] = cliente.get("/api/resultados", params={"periodo": "2026-2"})
    assert ctx.extras["ruta_12"].status_code == 200, ctx.extras["ruta_12"].text


@when(parsers.re(r'se calcula alumnos_para_la_meta con la función del Back'))
def _calcula_la_funcion(ctx: Escenario) -> None:
    calificados, meta = ctx.extras["calificados"], ctx.extras["meta"]
    ctx.extras["pide"] = resultados.alumnos_para_la_meta(calificados, meta)


@when(parsers.re(r'se compara, para calificados de 1 a 60, logrados de 0 a calificados y metas de 50,0 a 100,0 en pasos de '
                 r'0,1, la cifra de la función con ROUND\(100\.0 × logrados / calificados, 1\) >= meta calculado en '
                 r'PostgreSQL'))
def _compara_con_postgresql(ctx: Escenario) -> None:
    # Una sola consulta. generate_series arma las 60 × 501 parejas y, por cada una, la lista de logrados que PostgreSQL
    # da por llegados con la meta como numeric, que es lo que lee la vista de ROUND(100.0 × meta_logro, 1).
    filas = ctx.filas(
        "SELECT c, m, pg_typeof(m)::text, count(*), "
        "       coalesce(array_agg(l ORDER BY l) FILTER (WHERE ROUND(100.0 * l / c, 1) >= m), '{}') "
        "FROM generate_series(1, 60) AS c, "
        "     LATERAL (SELECT CAST(g AS numeric) / 10 AS m FROM generate_series(500, 1000) AS g) AS metas, "
        "     LATERAL generate_series(0, c) AS l "
        "GROUP BY c, m ORDER BY c, m")
    diferencias, combinaciones = [], 0
    for calificados, meta, tipo, logrados, llegan in filas:
        assert tipo == "numeric" and isinstance(meta, Decimal), (tipo, type(meta))
        pide = resultados.alumnos_para_la_meta(calificados, meta)
        combinaciones += logrados
        if llegan != list(range(pide, calificados + 1)):
            diferencias.append((calificados, meta, pide, llegan[:1]))
    ctx.extras["comparacion"] = {"filas": len(filas), "combinaciones": combinaciones, "diferencias": diferencias,
                                 "tipos": {tipo for _, _, tipo, _, _ in filas}}


# Dado y Entonces de las cifras de la función

@given(parsers.re(r'un indicador con (?P<calificados>[0-9]+) calificados(?:, (?P<logrados>[0-9]+) logrados)? y una meta de '
                  r'(?P<meta>[0-9]+\.[0-9]) %'))
def _indicador_con(ctx: Escenario, calificados: str, logrados: str | None, meta: str) -> None:
    ctx.extras.update(calificados=int(calificados), logrados=int(logrados or 0), meta=Decimal(meta))


@given(parsers.re(r'la base de prueba con abet\.v_r17_por_pi'))
def _base_con_la_vista(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM pg_views WHERE schemaname = 'abet' AND viewname = 'v_r17_por_pi'") == 1


def _logro(calificados: int, logrados: int) -> Decimal:
    """ROUND(100.0 × logrados / calificados, 1) con la mitad hacia arriba, el redondeo de numeric de la vista."""
    return (Decimal(100) * logrados / calificados).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


@then(parsers.re(r'la función pide (?P<pide>[0-9]+) alumnos$'))
def _la_funcion_pide(ctx: Escenario, pide: str) -> None:
    assert ctx.extras["pide"] == int(pide)


@then(parsers.re(r'en_meta con (?P<pide>[0-9]+) logrados es verdadero y con (?P<menos>[0-9]+) logrados es falso'))
def _en_meta_en_la_frontera(ctx: Escenario, pide: str, menos: str) -> None:
    calificados, meta = ctx.extras["calificados"], ctx.extras["meta"]
    assert resultados.en_meta(_logro(calificados, int(pide)), meta) is True
    assert resultados.en_meta(_logro(calificados, int(menos)), meta) is False


@then(parsers.re(r'la función pide (?P<pide>[0-9]+) alumnos, faltan_para_la_meta es (?P<faltan>[0-9]+) y pasa_la_meta_por '
                 r'es (?P<pasa>[0-9]+)'))
def _pide_faltan_y_pasa(ctx: Escenario, pide: str, faltan: str, pasa: str) -> None:
    calificados, logrados, meta = ctx.extras["calificados"], ctx.extras["logrados"], ctx.extras["meta"]
    assert ctx.extras["pide"] == int(pide)
    cifras = resultados.cifras_de_la_meta(logrados, calificados, _logro(calificados, logrados), meta)
    assert cifras == (int(pide), int(faltan), int(pasa))


@then("ninguna combinación difiere")
def _ninguna_difiere(ctx: Escenario) -> None:
    comparacion = ctx.extras["comparacion"]
    assert comparacion["filas"] == 60 * 501, comparacion["filas"]
    assert comparacion["combinaciones"] == sum(c + 1 for c in range(1, 61)) * 501, comparacion["combinaciones"]
    assert comparacion["diferencias"] == [], comparacion["diferencias"][:5]


@then("la comparación usa la meta como numeric y no como número de punto flotante")
def _meta_como_numeric(ctx: Escenario) -> None:
    assert ctx.extras["comparacion"]["tipos"] == {"numeric"}


# Entonces, las rutas 12 y 13

@then(parsers.re(r'el indicador (?P<pi>[0-9]\.[0-9]+) trae (?P<campos>logrados .+)'))
def _indicador_trae(ctx: Escenario, pi: str, campos: str) -> None:
    ctx.extras["indicador"] = _indicador(ctx, pi)
    _comprobar(ctx.extras["indicador"], _campos(campos))


@then(parsers.re(r'trae (?P<campos>alumnos_para_la_meta .+) como enteros'))
def _trae_como_enteros(ctx: Escenario, campos: str) -> None:
    _comprobar(ctx.extras["indicador"], _campos(campos), enteros=True)


@then("cada indicador de la sección 412 trae en las dos respuestas los mismos alumnos_para_la_meta, faltan_para_la_meta y "
      "pasa_la_meta_por")
def _mismas_tres_cifras(ctx: Escenario) -> None:
    de_la_12 = _indicadores_de_la_412(ctx.extras["ruta_12"].json())
    de_la_13 = ctx.extras["ruta_13"]["indicadores"]
    assert [i["pi"] for i in de_la_12] == [i["pi"] for i in de_la_13] == ["5.1", "5.2", "5.3"]
    for en_12, en_13 in zip(de_la_12, de_la_13, strict=True):
        assert [en_12[c] for c in TRES] == [en_13[c] for c in TRES]
        assert all(type(en_13[c]) is int for c in TRES), en_13


@then(parsers.re(r'5\.1, 5\.2 y 5\.3 de la sección 410 traen nivel_esperado (?P<nivel>[0-9]+), logrados (?P<logrados>[0-9]+), '
                 r'calificados (?P<calificados>[0-9]+) y meta_pct (?P<meta>[0-9.]+)'))
def _tres_de_la_410(ctx: Escenario, nivel: str, logrados: str, calificados: str, meta: str) -> None:
    indicadores = _seccion_410(ctx)
    assert [i["pi"] for i in indicadores] == ["5.1", "5.2", "5.3"]
    esperado = {"nivel_esperado": int(nivel), "logrados": int(logrados), "calificados": int(calificados),
                "meta_pct": float(meta)}
    for indicador in indicadores:
        _comprobar(indicador, esperado)


@then(parsers.re(r'traen alumnos_para_la_meta (?P<pide>[0-9]+), faltan_para_la_meta (?P<faltan>[0-9]+) y pasa_la_meta_por '
                 r'(?P<pasa>[0-9]+)'))
def _tres_cifras_de_la_410(ctx: Escenario, pide: str, faltan: str, pasa: str) -> None:
    for indicador in _seccion_410(ctx):
        _comprobar(indicador, dict(zip(TRES, (int(pide), int(faltan), int(pasa)), strict=True)), enteros=True)


def _seccion_410(ctx: Escenario) -> list[dict[str, Any]]:
    [seccion] = [s for s in _cuerpo(ctx)["secciones"] if (s["asignatura"]["codigo"], s["numero"]) == ("450002", "410")]
    return seccion["indicadores"]


@then(parsers.re(r'el indicador 5\.3 trae calificados 0, en_meta nulo, alumnos_para_la_meta nulo, faltan_para_la_meta nulo '
                 r'y pasa_la_meta_por nulo'))
def _cinco_tres_sin_calificados(ctx: Escenario) -> None:
    indicador = _indicador(ctx, "5.3")
    _comprobar(indicador, {"calificados": 0, "en_meta": None, **dict.fromkeys(TRES)})
    # Un nulo nunca viaja como 0 ni como el fracaso inventado de «le faltan todos los alumnos».
    assert all(indicador[c] is None for c in TRES)


@then("los indicadores 5.1 y 5.2 traen sus tres cifras enteras")
def _cinco_uno_y_dos_enteras(ctx: Escenario) -> None:
    for pi in ("5.1", "5.2"):
        indicador = _indicador(ctx, pi)
        assert all(type(indicador[c]) is int for c in TRES), indicador


@then("cada indicador trae en_meta nulo y alumnos_para_la_meta, faltan_para_la_meta y pasa_la_meta_por nulos")
def _cada_indicador_sin_meta(ctx: Escenario) -> None:
    indicadores = _cuerpo(ctx)["indicadores"]
    assert [i["pi"] for i in indicadores] == ["5.1", "5.2", "5.3"]
    for indicador in indicadores:
        _comprobar(indicador, {"en_meta": None, "meta_pct": None, **dict.fromkeys(TRES)})


@then("la API responde 200 y no 500")
def _responde_200(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


@then("cada indicador de la ruta 12 trae solo las claves de BR-RESULTADOS-09 más alumnos_para_la_meta, faltan_para_la_meta y "
      "pasa_la_meta_por")
def _lista_de_la_ruta_12(ctx: Escenario) -> None:
    indicadores = _indicadores_de_la_412(ctx.extras["ruta_12"].json())
    assert len(indicadores) == 3
    assert all(set(i) == set(CLAVES_RUTA_12) and len(i) == 16 for i in indicadores), [list(i) for i in indicadores]
    ejemplo = _ejemplo_del_contrato("12.2")
    if ejemplo is None:
        ctx.request.node.user_properties.append(("criterio_relajado", "sin ABET_FRONT_RAIZ no se compara con el contrato"))
    else:
        assert set(ejemplo["secciones"][0]["indicadores"][0]) == set(CLAVES_RUTA_12), "las claves no son las de la sección 12.2"


@then("cada indicador de la ruta 13 trae esas mismas claves más semaforo, hallazgo, tipo_registro y descripcion_pi")
def _lista_de_la_ruta_13(ctx: Escenario) -> None:
    indicadores = ctx.extras["ruta_13"]["indicadores"]
    assert len(indicadores) == 3
    assert all(set(i) == set(CLAVES_RUTA_13) and len(i) == 20 for i in indicadores), [list(i) for i in indicadores]
    ejemplo = _ejemplo_del_contrato("13.2")
    if ejemplo is None:
        ctx.request.node.user_properties.append(("criterio_relajado", "sin ABET_FRONT_RAIZ no se compara con el contrato"))
    else:
        assert set(ejemplo["indicadores"][0]) == set(CLAVES_RUTA_13), "las claves no son las de la sección 13.2"


@then("ningún valor de las tres claves nuevas es un texto, un código, un nombre o un correo")
def _tres_claves_sin_texto(ctx: Escenario) -> None:
    for indicador in (*_indicadores_de_la_412(ctx.extras["ruta_12"].json()), *ctx.extras["ruta_13"]["indicadores"]):
        for clave in TRES:
            assert type(indicador[clave]) is int and 0 <= indicador[clave] <= 11, (clave, indicador[clave])
    for respuesta in (ctx.extras["ruta_12"].text, json.dumps(ctx.extras["ruta_13"])):
        assert not OCHO_CIFRAS.search(respuesta) and "@" not in respuesta
