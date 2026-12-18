"""Escenarios de la ruta 28 GET /api/tablero (US-187, US-188 y US-189 de la spec 011).

El .feature manda. Cada «Entonces» se comprueba contra la respuesta de la API real, con la base desechable de la spec 011
(tests/aceptacion/pasos/escenarios_011.py) y las cargas del oráculo de tests/datos_inventados/oraculo_011.md, sin dobles
del sistema bajo prueba. Salvo el escenario de los vectores, que lee tests/tablero/vectores_redondeo.json del Front con
ABET_FRONT_RAIZ, y el de la carrera mal formada, que cambia las lecturas por funciones que fallan para probar que un 422
no lee nada.
"""

from __future__ import annotations

import json
import os
from decimal import Decimal
from pathlib import Path

import pytest
from pytest_bdd import given, scenarios, then, when

from abet_carga import resultados
from app import permisos
from app.rutas import tablero

from .escenarios_011 import (
    COORDINACION, QUIMICA, api_011, base, comprobar_claves, comprobar_privacidad, oraculo, plantilla_011, seccion,
)

pytestmark = pytest.mark.base
scenarios("specs/011-historico-y-competencias/aceptacion/tablero_de_la_coordinacion.feature")

RUTA = "/api/tablero"
NO_COORDINACION = "Esta página es de la Coordinación."
CARRERA_MAL_FORMADA = "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."
TOPE_DEL_CONTRATO = 4_000_000  # 4,0 MB del cuerpo serializado, sección 17.5 del contrato del Front (AD-439)
DEMASIADAS = "El tablero supera el tamaño que el servidor puede entregar."
CLAVES = {
    # Cambio del 2026-12-17 (spec 026, sección 17.5 del contrato). La respuesta suma `indicadores` y cada fila suma `indicador`.
    "": "carrera carreras secciones indicadores filas",
    "indicadores": "carrera so pi so_descripcion pi_descripcion",
    "carrera": "codigo nombre",
    "carreras": "codigo nombre",
    "secciones": "periodo asignatura asignatura_nombre numero profesores",
    "filas": "seccion indicador carrera so pi estudiantes_por_nivel logrados calificados sin_evidencia nivel_esperado meta_pct "
             "provisional competencias so_descripcion",
    # Cambio del 2026-12-10 (spec 011, US-235). Cada fila suma so_descripcion y cada competencia suma nombre y so.
    "competencias": "codigo estadio nombre so",
}
PERIODOS_DE_QUIMICA = ("2025-1", "2025-2", "2026-1")
SECCIONES_DE_QUIMICA = [("2025-1", "701"), ("2025-1", "702"), ("2025-2", "701"), ("2025-2", "702"), ("2025-2", "703"),
                        ("2026-1", "701"), ("2026-1", "702"), ("2026-1", "703")]


@pytest.fixture
def caso(api_011):
    return {"api": api_011, "correo": QUIMICA, "respuestas": []}


def cargar_la_semilla(caso):
    """Las cargas del oráculo de Química y de Ambiental, para que ningún alcance acierte por no haber datos ajenos."""
    api = caso["api"]
    for periodo in PERIODOS_DE_QUIMICA:
        oraculo(api, periodo, "5643")
    for asignatura in ("450002", "5674", "6511"):
        oraculo(api, "2026-2", asignatura)
    oraculo(api, "2024-2", "450002")


_DEL_CASO = object()


def pedir(caso, correo=_DEL_CASO, **parametros):
    """GET /api/tablero con la cuenta dada (la del escenario si no, y sin sesión con None), respuesta en el caso."""
    correo = caso["correo"] if correo is _DEL_CASO else correo
    cliente = caso.setdefault("clientes", {}).get(correo)
    if cliente is None:
        cliente = caso["clientes"][correo] = caso["api"].sesion(correo) if correo else caso["api"].cliente()
    caso["respuesta"] = cliente.get(RUTA, params=parametros)
    return caso["respuesta"]


def cuerpo_pedido(caso):
    """La respuesta 200 de GET /api/tablero con la cuenta del caso, sin dejarla como la respuesta del escenario."""
    respuesta = caso["api"].sesion(caso["correo"]).get(RUTA)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta


def cuerpo(respuesta):
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def la_fila(datos, periodo, asignatura, numero, pi):
    """La única fila de la sección y el PI, con su sección ya resuelta."""
    posiciones = [i for i, s in enumerate(datos["secciones"])
                  if (s["periodo"], s["asignatura"], s["numero"]) == (periodo, asignatura, numero)]
    assert len(posiciones) == 1, f"la sección {asignatura}-{numero} de {periodo} sale {len(posiciones)} veces"
    filas = [f for f in datos["filas"] if f["seccion"] == posiciones[0] and f["pi"] == pi]
    assert len(filas) == 1, f"la sección {asignatura}-{numero} de {periodo} trae {len(filas)} filas del PI {pi}"
    return datos["secciones"][posiciones[0]], filas[0]


# Antecedentes y Dado

@given("una base desechable de la spec 011 con la siembra de Química de 2026-1, la semilla histórica de 2025-1 y 2025-2 y la semilla de Ambiental")
def base_011(caso):
    for periodo, asignatura, numero in (("2025-1", "5643", "701"), ("2025-2", "5643", "703"), ("2026-1", "5643", "704"),
                                        ("2024-2", "450002", "413"), ("2026-2", "5674", "401"), ("2026-2", "6511", "401")):
        assert seccion(caso["api"], periodo, asignatura, numero)
    assert caso["api"].uno("SELECT count(*) FROM abet.carga") == 0


@given("coordinador.quimica@example.invalid con la semilla")
def semilla_de_quimica(caso):
    caso["correo"] = QUIMICA
    cargar_la_semilla(caso)


@given("coordinacion@example.invalid con la semilla")
@given("coordinacion@example.invalid con la semilla de Ambiental")
def semilla_de_ambiental(caso):
    caso["correo"] = COORDINACION
    cargar_la_semilla(caso)


@given("docente701@example.invalid con sesión y la semilla")
def semilla_del_profesor(caso):
    caso["correo"] = "docente701@example.invalid"
    cargar_la_semilla(caso)


@given("coordinador.quimica@example.invalid con la semilla y el tope bajado a la mitad del tamaño de su respuesta en la prueba")
def tope_bajado(caso, monkeypatch):
    semilla_de_quimica(caso)
    tamano = len(cuerpo_pedido(caso).content)
    assert tamano > 2
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", tamano // 2)


# Cuando

@when("pide GET /api/tablero")
def pedir_tablero(caso):
    pedir(caso)


@when("pide GET /api/tablero?carrera=amb, GET /api/tablero?carrera=A y GET /api/tablero?carrera=ABCDEFGHIJK")
def pedir_mal_formadas(caso, monkeypatch):
    def no_leer(*args, **kwargs):
        pytest.fail("Una carrera mal formada no debe leer el alcance, las secciones ni las cifras")

    with monkeypatch.context() as nada:
        for nombre in ("alcance_de", "periodos_visibles", "secciones_visibles_en_periodos"):
            nada.setattr(permisos, nombre, no_leer)
        nada.setattr(resultados, "filas_del_tablero", no_leer)
        caso["respuestas"] = [pedir(caso, carrera=carrera) for carrera in ("amb", "A", "ABCDEFGHIJK")]


# Entonces, US-187

@then("recibe 200 con filas de la 701, 702 y 703 de 2026-1 y ninguna de la 704")
def filas_de_2026_1(caso):
    datos = cuerpo(caso["respuesta"])
    for numero in ("701", "702", "703"):
        la_fila(datos, "2026-1", "5643", numero, "6.1")
    assert not [s for s in datos["secciones"] if (s["periodo"], s["numero"]) == ("2026-1", "704")]
    assert all(datos["secciones"][f["seccion"]]["numero"] != "704" for f in datos["filas"])


@then("la fila de la 701 trae [0, 0, 3, 2], 5 logrados, 5 calificados, 0 sin evidencia, el nivel esperado 3, la meta 80.0 y provisional verdadero")
def fila_de_la_701(caso):
    _, fila = la_fila(cuerpo(caso["respuesta"]), "2026-1", "5643", "701", "6.1")
    assert fila["estudiantes_por_nivel"] == [0, 0, 3, 2]
    assert (fila["logrados"], fila["calificados"], fila["sin_evidencia"]) == (5, 5, 0)
    assert (fila["nivel_esperado"], fila["meta_pct"], fila["provisional"]) == (3, 80.0, True)
    assert (fila["carrera"], fila["so"], fila["pi"], fila["competencias"]) == ("IND", 6, "6.1", [])
    # lo que no debe pasar: ni el porcentaje ni los valores de otra sección
    otra = la_fila(cuerpo(caso["respuesta"]), "2026-1", "5643", "702", "6.1")[1]
    assert otra["estudiantes_por_nivel"] == [0, 1, 2, 2] and otra["logrados"] == 4


@then("su sección trae «Profesor Inventado Setecientos Uno»")
def profesor_de_la_701(caso):
    datos = cuerpo(caso["respuesta"])
    assert la_fila(datos, "2026-1", "5643", "701", "6.1")[0]["profesores"] == ["Profesor Inventado Setecientos Uno"]
    assert la_fila(datos, "2026-1", "5643", "702", "6.1")[0]["profesores"] == ["Profesor Inventado Setecientos Dos"]


@then("la respuesta trae 8 filas, todas de 5643 y de la carrera IND")
def ocho_filas(caso):
    datos = cuerpo(caso["respuesta"])
    assert len(datos["filas"]) == 8
    assert {f["carrera"] for f in datos["filas"]} == {"IND"}
    assert {s["asignatura"] for s in datos["secciones"]} == {"5643"}
    assert datos["carrera"] == {"codigo": None, "nombre": None}
    assert datos["carreras"] == [{"codigo": "IND", "nombre": caso["api"].uno(
        "SELECT nombre FROM abet.carrera WHERE codigo = 'IND'")}]


@then("`secciones` trae 2025-1, 2025-2 y 2026-1")
def periodos_de_secciones(caso):
    periodos = []
    for s in cuerpo(caso["respuesta"])["secciones"]:
        if s["periodo"] not in periodos:
            periodos.append(s["periodo"])
    assert periodos == list(PERIODOS_DE_QUIMICA)


@then("`secciones` trae la 701 y la 702 de 2025-1, la 701, la 702 y la 703 de 2025-2 y la 701, la 702 y la 703 de 2026-1, en ese orden")
def orden_de_secciones(caso):
    assert [(s["periodo"], s["numero"]) for s in cuerpo(caso["respuesta"])["secciones"]] == SECCIONES_DE_QUIMICA


@then("`secciones` no trae la 704 de 2026-1, que no tiene carga publicada")
def sin_la_704(caso):
    datos = cuerpo(caso["respuesta"])
    assert "704" not in {s["numero"] for s in datos["secciones"]}
    # cada sección listada tiene al menos una fila y cada fila nombra una sección que existe
    assert {f["seccion"] for f in datos["filas"]} == set(range(len(datos["secciones"])))


@then("recibe 200 solo con la 701 de 2025-1, de 2025-2 y de 2026-1, sin 403 y sin nombres de profesores")
def profesor_200(caso):
    # Cambio del 2026-12-17 (spec 026, US-343). El profesor dictaba una sola sección, la 701, en cada periodo de la semilla.
    respuesta = caso["respuesta"]
    assert respuesta.status_code != 403 and NO_COORDINACION not in respuesta.text
    datos = cuerpo(respuesta)
    assert [(s["periodo"], s["asignatura"], s["numero"]) for s in datos["secciones"]] == [
        ("2025-1", "5643", "701"), ("2025-2", "5643", "701"), ("2026-1", "5643", "701")]
    assert all(s["profesores"] == [] for s in datos["secciones"])
    assert datos["filas"] and {f["seccion"] for f in datos["filas"]} == {0, 1, 2}
    assert "Profesor Inventado" not in respuesta.text


@then("alguien sin sesión que pide GET /api/tablero recibe 401 y sin secciones ni filas")
def sin_sesion_401(caso):
    respuesta = pedir(caso, correo=None)
    assert respuesta.status_code == 401
    assert "secciones" not in respuesta.json() and "filas" not in respuesta.json()


@then("las claves son las de la sección 17.2 del contrato, sin correos, códigos ni nombres de estudiantes, seccion_id, carga_id ni sha256, y la cabecera `Cache-Control` vale `no-store`")
def claves_cerradas(caso):
    respuesta = caso["respuesta"]
    datos = cuerpo(respuesta)
    comprobar_claves(datos, CLAVES[""])
    comprobar_claves(datos["carrera"], CLAVES["carrera"])
    assert datos["carreras"] and datos["secciones"] and datos["filas"]
    assert datos["indicadores"]
    for clave in ("carreras", "secciones", "indicadores", "filas"):
        for elemento in datos[clave]:
            comprobar_claves(elemento, CLAVES[clave])
    for fila in datos["filas"]:
        for competencia in fila["competencias"]:
            comprobar_claves(competencia, CLAVES["competencias"])
    comprobar_privacidad(datos)
    assert respuesta.headers["Cache-Control"] == "no-store"


@then("los nombres de los profesores viajan solo en `profesores`")
def nombres_solo_en_profesores(caso):
    datos = cuerpo(caso["respuesta"])
    assert any(s["profesores"] for s in datos["secciones"])
    resto = {"carrera": datos["carrera"], "carreras": datos["carreras"], "filas": datos["filas"],
             "indicadores": datos["indicadores"],
             "secciones": [{k: v for k, v in s.items() if k != "profesores"} for s in datos["secciones"]]}
    assert "Profesor Inventado" not in json.dumps(resto, ensure_ascii=False)


@then(f"cada una recibe 422 con «{CARRERA_MAL_FORMADA}» sin leer secciones ni cifras")
def mal_formadas(caso):
    assert len(caso["respuestas"]) == 3
    for respuesta in caso["respuestas"]:
        assert respuesta.status_code == 422
        assert respuesta.json() == {"detail": CARRERA_MAL_FORMADA}


@then("GET /api/tablero?carrera=IND recibe 200 con `carrera` en null, `carreras` con AMB, `secciones` vacía y `filas` vacía")
def fuera_del_alcance(caso):
    datos = cuerpo(pedir(caso, carrera="IND"))
    assert datos["carrera"] == {"codigo": None, "nombre": None}
    assert [c["codigo"] for c in datos["carreras"]] == ["AMB"]
    assert datos["secciones"] == [] and datos["filas"] == []
    # lo que no debe pasar: no revela si la carrera existe, y es lo mismo que una carrera que no existe
    assert cuerpo(pedir(caso, carrera="ZZ")) == datos


@then("GET /api/tablero sin carrera recibe las filas de AMB, la primera carrera de su alcance")
def primera_carrera(caso):
    datos = cuerpo(pedir(caso))
    assert datos["carrera"]["codigo"] == "AMB" and datos["carrera"]["nombre"]
    assert datos["filas"] and {f["carrera"] for f in datos["filas"]} == {"AMB"}
    assert {s["asignatura"] for s in datos["secciones"]} <= {"450002", "450010", "5674", "6511"}
    assert cuerpo(pedir(caso, carrera="AMB")) == datos


@then("coordinador.quimica@example.invalid con GET /api/tablero?carrera=AMB recibe 200 con `carreras` con IND, `secciones` vacía y `filas` vacía")
def curso_con_otra_carrera(caso):
    datos = cuerpo(pedir(caso, correo=QUIMICA, carrera="AMB"))
    assert datos["carrera"] == {"codigo": None, "nombre": None}
    assert [c["codigo"] for c in datos["carreras"]] == ["IND"]
    assert datos["secciones"] == [] and datos["filas"] == []
    # con su carrera sí recibe las filas
    assert len(cuerpo(pedir(caso, correo=QUIMICA, carrera="IND"))["filas"]) == 8


@then(f"recibe 413 con «{DEMASIADAS}» y sin filas")
def tope_413(caso):
    assert caso["respuesta"].status_code == 413
    assert caso["respuesta"].json() == {"detail": DEMASIADAS}


@then("con el tope en el tamaño exacto de su respuesta recibe 200, y con un byte menos recibe 413")
def tope_justo(caso, monkeypatch):
    # El cuerpo de 200 es el mismo en cada pedido, así que su tamaño es el del tope justo. Sin el tope bajado, mide el tamaño real.
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", TOPE_DEL_CONTRATO)
    tamano = len(cuerpo_pedido(caso).content)
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", tamano)
    justo = pedir(caso)
    assert justo.status_code == 200 and len(justo.content) == tamano and len(cuerpo(justo)["filas"]) == 8
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", tamano - 1)
    assert pedir(caso).status_code == 413


# US-188, vectores de redondeo

# Cambio del 2026-12-17 (spec 026, T786 y FR-312). El archivo del Front exige porcentaje, en_meta y faltan_para_la_meta. Promedio y
# porcentaje_de_secciones salen del Front en el tercer PR de AD-447, así que el Back los corre si el archivo los trae y no los exige.
CLAVES_EXIGIDAS = {"porcentaje", "en_meta", "faltan_para_la_meta"}
CLAVES_OPCIONALES = ("promedio", "porcentaje_de_secciones")


@given("`tests/tablero/vectores_redondeo.json` del Front")
def vectores_del_front(caso):
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    if not raiz:
        pytest.skip("Sin ABET_FRONT_RAIZ no se leen los vectores del Front; la CI del Back lo clona y pasa la variable.")
    ruta = Path(raiz) / "tests" / "tablero" / "vectores_redondeo.json"
    assert ruta.is_file(), f"el Front no trae {ruta}"
    caso["vectores"] = json.loads(ruta.read_text(encoding="utf-8"))
    assert CLAVES_EXIGIDAS <= caso["vectores"].keys()


def _texto(valor):
    return None if valor is None else str(valor)


def faltan_del_back(vector):
    """Lo que el Back espera para un vector de faltan_para_la_meta, calculado con la regla de BR-RESULTADOS-20 y sin el esperado."""
    meta = None if vector["meta"] is None else Decimal(vector["meta"])
    if vector["calificados"] == 0 or meta is None:
        return None
    return max(0, resultados.alumnos_para_la_meta(vector["calificados"], meta) - vector["logrados"])


def calcular_vectores(dueno, vectores):
    """Cada vector del archivo calculado por el Back, con ROUND(numeric) en PostgreSQL. Solo corre las claves que el archivo trae."""
    calculado = {}
    for v in vectores.get("promedio", ()):
        n1, n2, n3, n4 = v["estudiantes_por_nivel"]
        # La misma expresión de _CIFRAS_POR_SECCION de abet_carga/resultados.py, la de la ruta 20.
        [valor] = dueno.execute(
            "SELECT ROUND(CAST(%(a)s + 2 * %(b)s + 3 * %(c)s + 4 * %(d)s AS numeric)"
            " / NULLIF(CAST(%(a)s AS integer) + %(b)s + %(c)s + %(d)s, 0), 2)",
            {"a": n1, "b": n2, "c": n3, "d": n4}).fetchone()
        calculado.setdefault("promedio", []).append(_texto(valor))
    for v in vectores["porcentaje"]:
        [valor] = dueno.execute("SELECT ROUND(100.0 * CAST(%s AS integer) / NULLIF(CAST(%s AS integer), 0), 1)",
                                (v["logrados"], v["calificados"])).fetchone()
        calculado.setdefault("porcentaje", []).append(_texto(valor))
    for v in vectores.get("porcentaje_de_secciones", ()):
        [valor] = dueno.execute("SELECT ROUND(100.0 * CAST(%s AS integer) / NULLIF(CAST(%s AS integer), 0), 2)",
                                (v["aprobadas"], v["con_veredicto"])).fetchone()
        calculado.setdefault("porcentaje_de_secciones", []).append(_texto(valor))
    for v in vectores["en_meta"]:
        porcentaje = None if v["porcentaje"] is None else Decimal(v["porcentaje"])
        meta = None if v["meta"] is None else Decimal(v["meta"])
        calculado.setdefault("en_meta", []).append(resultados.en_meta(porcentaje, meta))
    calculado["faltan_para_la_meta"] = [faltan_del_back(v) for v in vectores["faltan_para_la_meta"]]
    return calculado


def comparar_vectores(vectores, calculado, claves):
    """Compara cada clave pedida que el archivo trae con lo calculado, y nombra el vector que no coincide."""
    for clave in claves:
        if clave not in vectores:
            continue
        assert len(calculado[clave]) == len(vectores[clave]) > 0, clave
        for v, obtenido in zip(vectores[clave], calculado[clave], strict=True):
            assert obtenido == v["esperado"], f"{clave} {v}: el Back da {obtenido}"


@when("el Back calcula cada vector con ROUND(numeric) en PostgreSQL")
def calcular(caso):
    caso["calculado"] = calcular_vectores(caso["api"].dueno, caso["vectores"])


@then("cada promedio y cada porcentaje coinciden con el esperado del archivo")
def promedios_y_porcentajes(caso):
    comparar_vectores(caso["vectores"], caso["calculado"], ("promedio", "porcentaje"))


@then("cada porcentaje de secciones y cada veredicto de la meta coinciden con el esperado del archivo")
def secciones_y_meta(caso):
    comparar_vectores(caso["vectores"], caso["calculado"], ("porcentaje_de_secciones", "en_meta"))


@then("cada faltante para la meta coincide con el que da el Back con alumnos_para_la_meta")
def faltantes_de_la_meta(caso):
    comparar_vectores(caso["vectores"], caso["calculado"], ("faltan_para_la_meta",))


# US-189, competencias y estadío

@then('la fila de 450002-413 de 2026-2 en el PI 5.1 trae `[{"codigo": "G4", "estadio": "REFUERZO", "nombre": "Trabajo colaborativo", "so": [5]}]`, y la de 6511-401 en el PI 3.1 trae `[{"codigo": "G3", "estadio": "INICIAL", "nombre": "Comunicación efectiva", "so": [3]}]`')
def competencias_de_ambiental(caso):
    datos = cuerpo(caso["respuesta"])
    assert la_fila(datos, "2026-2", "450002", "413", "5.1")[1]["competencias"] == [{"codigo": "G4", "estadio": "REFUERZO", "nombre": "Trabajo colaborativo", "so": [5]}]
    assert la_fila(datos, "2026-2", "6511", "401", "3.1")[1]["competencias"] == [{"codigo": "G3", "estadio": "INICIAL", "nombre": "Comunicación efectiva", "so": [3]}]
    assert la_fila(datos, "2026-2", "5674", "401", "5.1")[1]["competencias"] == [{"codigo": "G4", "estadio": "LOGRADO", "nombre": "Trabajo colaborativo", "so": [5]}]


@then("la fila de 6511-401 en el PI 5.1 trae `G4` en INICIAL y ninguna fila trae la competencia de otro SO")
def competencias_de_otro_so(caso):
    datos = cuerpo(caso["respuesta"])
    assert la_fila(datos, "2026-2", "6511", "401", "5.1")[1]["competencias"] == [{"codigo": "G4", "estadio": "INICIAL", "nombre": "Trabajo colaborativo", "so": [5]}]
    de_cada_so = {3: ["G3"], 5: ["G4"]}
    assert {f["so"] for f in datos["filas"]} == set(de_cada_so)
    for fila in datos["filas"]:
        assert [c["codigo"] for c in fila["competencias"]] == de_cada_so[fila["so"]], fila


@then("cada fila de 5643 trae `competencias` vacía")
def competencias_vacias(caso):
    datos = cuerpo(caso["respuesta"])
    assert len(datos["filas"]) == 8
    assert all("competencias" in f and f["competencias"] == [] for f in datos["filas"])
