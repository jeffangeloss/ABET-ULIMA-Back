"""Escenarios de la ruta 23 (US-100)."""

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from .escenarios_011 import (
    COORDINACION, QUIMICA, api_011, asignar, base, comprobar_claves, comprobar_privacidad, oraculo, plantilla_011,
    publicar, seccion,
)

pytestmark = pytest.mark.base
scenarios("specs/011-historico-y-competencias/aceptacion/evolucion_del_curso.feature")

RUTA = "/api/resumen-curso/evolucion"
NOMBRE = "Profesor Inventado Setecientos Uno"


@pytest.fixture
def caso(api_011):
    return {"api": api_011, "correo": QUIMICA}


@given("una base desechable de la spec 011 con la siembra de Química de 2026-1 y la semilla histórica de 2025-1 y 2025-2")
def base_historica(caso):
    for periodo in ("2025-1", "2025-2", "2026-1"):
        assert seccion(caso["api"], periodo, "5643", "701")


@given(parsers.re(r"las cargas del oráculo de 5643 en (?P<periodos>[0-9, y-]+)(?: y ninguna carga publicada en 2025-1)?"))
def cargar_periodos(caso, periodos):
    for periodo in periodos.replace(" y ", ", ").split(", "):
        oraculo(caso["api"], periodo, "5643")


@given("en 2025-2 la 701 con los niveles [0, 1, 2, 1], la 702 con [0, 1, 3, 1] y la 703 con [1, 1, 1, 0] y un alumno sin evidencia")
def solo_2025_2(caso):
    oraculo(caso["api"], "2025-2", "5643")


@given("las cargas del oráculo publicadas con R-2026-BORRADOR de Industrial, que tiene parámetros PENDIENTE")
@given("las cargas del oráculo de 5643 con «Profesor Inventado Setecientos Uno» en la 701 de cada periodo")
def cargar_oraculo(caso):
    cargar_periodos(caso, "2025-1, 2025-2 y 2026-1")


@given("la 701 de 2025-1 publicada con R-2026-BORRADOR de Industrial, con META_LOGRO 0,80")
def cargar_701(caso):
    oraculo(caso["api"], "2025-1", "5643", secciones={"701"})


@given("la 702 de 2025-1 publicada con R-2025-INVENTADO, un conjunto de Industrial creado en la prueba con META_LOGRO 0,70 DEFINIDO")
def cargar_702_otra_meta(caso):
    dueno = caso["api"].dueno
    regla = caso["api"].uno("""
        INSERT INTO abet.conjunto_reglas (carrera_id, version, estado)
        SELECT carrera_id, 'R-2025-INVENTADO', 'BORRADOR' FROM abet.carrera WHERE codigo = 'IND'
        RETURNING conjunto_reglas_id
    """)
    dueno.execute("""
        INSERT INTO abet.parametro_valor (conjunto_reglas_id, clave, estado, valor_numero, valor_texto)
        SELECT %s, p.clave, p.estado, CASE WHEN p.clave = 'META_LOGRO' THEN 0.70 ELSE p.valor_numero END, p.valor_texto
        FROM abet.parametro_valor p JOIN abet.conjunto_reglas r USING (conjunto_reglas_id)
        JOIN abet.carrera c USING (carrera_id) WHERE c.codigo = 'IND' AND r.version = 'R-2026-BORRADOR'
    """, (regla,))
    oraculo(caso["api"], "2025-1", "5643", secciones={"702"}, reglas_por_seccion={"702": "R-2025-INVENTADO"})


@given("el periodo 2025-0 creado en la prueba con la vigencia de IND-2026, la 701 de 5643, su fila de alcance y una carga con los niveles [0, 1, 4, 0]")
def verano(caso):
    api = caso["api"]
    nuevo = api.uno("INSERT INTO abet.periodo (anio, ciclo, codigo) VALUES (2025, 0, '2025-0') RETURNING periodo_id")
    anterior = api.uno("SELECT periodo_id FROM abet.periodo WHERE codigo = '2025-1'")
    api.dueno.execute("""
        INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)
        SELECT %s, carrera_id, catalogo_version_id FROM abet.catalogo_vigencia WHERE periodo_id = %s
    """, (nuevo, anterior))
    api.dueno.execute("""
        INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id, instrumento_id)
        SELECT %s, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id, instrumento_id
        FROM abet.plan_medicion WHERE periodo_id = %s
    """, (nuevo, anterior))
    nueva = api.uno("""
        INSERT INTO abet.seccion (periodo_id, asignatura_id, numero, curso_blackboard)
        SELECT %s, asignatura_id, '701', 'SINTETICO_20250_5643_701' FROM abet.asignatura WHERE codigo = '5643'
        RETURNING seccion_id
    """, nuevo)
    api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)"
                      " SELECT usuario_id, %s FROM acceso.usuario_autorizado WHERE correo = %s",
                      (nueva, "docente701@example.invalid"))
    api.dueno.execute("""
        INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
        SELECT usuario_id, asignatura_id, %s FROM acceso.coordinacion_alcance WHERE periodo_id = %s
    """, (nuevo, anterior))
    publicar(api, "2025-0", "5643", "701", {f"9950090{i}": {"6.1": nivel} for i, nivel in enumerate([2, 3, 3, 3, 3])})


@given("en 2025-2 solo una carga de cinco alumnos, cuatro en el nivel esperado")
def una_carga(caso):
    oraculo(caso["api"], "2025-2", "5643", secciones={"702"})


@given("coordinador.quimica@example.invalid sin la fila de alcance de 5643 en 2025-1")
def quitar_alcance(caso):
    caso["api"].dueno.execute("""
        DELETE FROM acceso.coordinacion_alcance ca USING abet.periodo p, acceso.usuario_autorizado u
        WHERE ca.periodo_id = p.periodo_id AND ca.usuario_id = u.usuario_id AND p.codigo = '2025-1' AND u.correo = %s
    """, (QUIMICA,))


@given("docente701@example.invalid con sesión")
def profesor(caso):
    caso["correo"] = "docente701@example.invalid"


@given("coordinacion@example.invalid con alcance de la carrera AMB")
def ambiental(caso):
    caso["correo"] = COORDINACION


@given("la 701 de 2025-2 tiene un segundo profesor inventado")
def segundo_profesor(caso):
    asignar(caso["api"], seccion(caso["api"], "2025-2", "5643", "701")[0],
            "equipo.quimica@example.invalid", "Profesor Inventado Equipo", rol="COORDINADOR", activo=False)


@given("«Profesor Inventado Fuera» asignado solo a secciones fuera del alcance de la coordinación")
def profesor_no_visible(caso):
    asignar(caso["api"], seccion(caso["api"], "2026-2", "450002", "410")[0],
            "fuera.quimica@example.invalid", "Profesor Inventado Fuera")


def pedir(caso, **parametros):
    if "cliente" not in caso:
        caso["cliente"] = caso["api"].sesion(caso["correo"]) if caso["correo"] else caso["api"].cliente()
    caso["respuesta"] = caso["cliente"].get(RUTA, params=parametros)
    return caso["respuesta"]


@when("coordinador.quimica@example.invalid pide GET /api/resumen-curso/evolucion?asignatura=5643 (propuesta)")
@when("coordinador.quimica@example.invalid pide la evolución de 5643")
@when("pide la evolución de 5643")
@when("pide GET /api/resumen-curso/evolucion?asignatura=5643")
def pedir_evolucion(caso):
    pedir(caso, asignatura="5643")


@when("la coordinación pide la evolución de 5643 con profesor igual a «Profesor Inventado Setecientos Uno»")
def pedir_filtrada(caso):
    pedir(caso, asignatura="5643", profesor=NOMBRE)


@when("la coordinación pide la evolución de 5643 con ese nombre y con «Profesor Inventado Inexistente»")
def pedir_dos_nombres(caso):
    caso["fuera"] = pedir(caso, asignatura="5643", profesor="Profesor Inventado Fuera")
    pedir(caso, asignatura="5643", profesor="Profesor Inventado Inexistente")


@when("coordinador.quimica@example.invalid pide la evolución de 5643 y GET /api/resumen-curso?periodo=2025-2&asignatura=5643")
def pedir_ambas(caso):
    pedir_evolucion(caso)
    caso["ruta20"] = caso["cliente"].get("/api/resumen-curso", params={"periodo": "2025-2", "asignatura": "5643"})
    assert caso["ruta20"].status_code == 200


@when("alguien sin sesión pide GET /api/resumen-curso/evolucion?asignatura=5643")
def sin_sesion(caso):
    caso["correo"] = None
    pedir_evolucion(caso)


@when("coordinador.quimica@example.invalid pide GET /api/resumen-curso/evolucion?asignatura=56A3")
def asignatura_mal(caso, monkeypatch):
    from app import permisos

    def no_leer(*args):
        pytest.fail("La ruta consultó el alcance con parámetros inválidos")

    monkeypatch.setattr(permisos, "periodos_visibles", no_leer)
    pedir(caso, asignatura="56A3")


def cuerpo(caso):
    respuesta = caso["respuesta"]
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def periodos(caso):
    [indicador] = cuerpo(caso)["indicadores"]
    assert (indicador["so"], indicador["pi"]) == (6, "6.1")
    return {p["periodo"]: p for p in indicador["periodos"]}


@then("la respuesta es 200")
def respuesta_200(caso):
    cuerpo(caso)


@then(parsers.re(r"el PI 6\.1 trae (?:solo los )?periodos (?P<orden>[0-9, y-]+) en ese orden"))
def comprobar_periodos(caso, orden):
    assert list(periodos(caso)) == orden.replace(" y ", ", ").split(", ")


@then("en curso trae logrados 12, 8 y 6, desaprobados 3, 4 y 4 y calificados 15, 12 y 10 en ese orden")
def logrados(caso):
    assert [(p["curso"]["logrados"], p["curso"]["desaprobados"], p["curso"]["calificados"])
            for p in periodos(caso).values()] == [(12, 3, 15), (8, 4, 12), (6, 4, 10)]


@then("en curso trae pct_sobre_calificados 80.0, 66.7 y 60.0 y en_meta verdadero, falso y falso en ese orden")
def porcentajes(caso):
    assert [(p["curso"]["pct_sobre_calificados"], p["curso"]["en_meta"])
            for p in periodos(caso).values()] == [(80.0, True), (66.7, False), (60.0, False)]


@then("el periodo 2025-2 trae en curso pct_sobre_calificados 66.7")
def ponderado(caso):
    curso = periodos(caso)["2025-2"]["curso"]
    assert (curso["logrados"], curso["calificados"], curso["pct_sobre_calificados"]) == (8, 12, 66.7)


@then("no trae 62.8, que es el promedio de 75.0, 80.0 y 33.3")
def no_promediar(caso):
    assert periodos(caso)["2025-2"]["curso"]["pct_sobre_calificados"] != 62.8


@then("el periodo 2025-1 trae en curso estudiantes_por_nivel [1, 3, 4, 2] y promedio_nivel 2.7")
def niveles(caso):
    curso = periodos(caso)["2025-1"]["curso"]
    assert (curso["estudiantes_por_nivel"], curso["promedio_nivel"]) == ([1, 3, 4, 2], 2.7)


@then("el periodo 2025-2 trae en curso calificados 12, sin_evidencia 1, total 13 y promedio_nivel 2.75")
def evidencia(caso):
    curso = periodos(caso)["2025-2"]["curso"]
    assert [curso[k] for k in ("calificados", "sin_evidencia", "total", "promedio_nivel")] == [12, 1, 13, 2.75]


@then("el periodo 2026-1 trae en curso promedio_nivel 3.07")
def promedio(caso):
    assert periodos(caso)["2026-1"]["curso"]["promedio_nivel"] == 3.07


@then(parsers.parse("conteo_secciones de {periodo} trae total {total:d}, publicadas {publicadas:d}, en_meta {meta:d}, debajo_de_la_meta {debajo:d} y sin_dato {sin_dato:d}"))
def conteo(caso, periodo, total, publicadas, meta, debajo, sin_dato):
    assert periodos(caso)[periodo]["conteo_secciones"] == {
        "total": total, "publicadas": publicadas, "en_meta": meta, "debajo_de_la_meta": debajo, "sin_dato": sin_dato,
    }


@then("secciones de 2025-2 trae la 702, la 701 y la 703 en ese orden, con sus profesores inventados")
def secciones_ordenadas(caso):
    filas = periodos(caso)["2025-2"]["secciones"]
    assert [s["numero"] for s in filas] == ["702", "701", "703"]
    assert [s["profesores"] for s in filas] == [
        ["Profesor Inventado Setecientos Dos"], [NOMBRE], ["Profesor Inventado Setecientos Tres"],
    ]


@then("secciones de 2026-1 deja al final la 704 con profesores vacío y porcentaje nulo")
def seccion_nula(caso):
    ultima = periodos(caso)["2026-1"]["secciones"][-1]
    assert (ultima["numero"], ultima["profesores"], ultima["pct_sobre_calificados"]) == ("704", [], None)


@then("la 703 de 2025-2 trae pct_sobre_calificados 33.3 y en_meta falso")
def seccion_debajo(caso):
    [fila] = [s for s in periodos(caso)["2025-2"]["secciones"] if s["numero"] == "703"]
    assert (fila["pct_sobre_calificados"], fila["en_meta"]) == (33.3, False)


@then("la 701 de 2025-1 y la 701 de 2025-2 traen seccion_id distintos y cada una aparece solo dentro de su periodo")
def seccion_de_su_periodo(caso):
    por_periodo = periodos(caso)
    for periodo in ("2025-1", "2025-2"):
        identificador, _ = seccion(caso["api"], periodo, "5643", "701")
        assert [p for p, datos in por_periodo.items()
                for fila in datos["secciones"] if fila["seccion_id"] == identificador] == [periodo]


@then("el periodo 2025-1 trae en curso calificados 0 y pct_sobre_calificados, promedio_nivel y en_meta en null")
def periodo_nulo(caso):
    assert [periodos(caso)["2025-1"]["curso"][k]
            for k in ("calificados", "pct_sobre_calificados", "promedio_nivel", "en_meta")] == [0, None, None, None]


@then("conteo_secciones de 2025-1 trae publicadas 0 y sin_dato 2")
def sin_dato(caso):
    conteo_del_periodo = periodos(caso)["2025-1"]["conteo_secciones"]
    assert (conteo_del_periodo["publicadas"], conteo_del_periodo["sin_dato"]) == (0, 2)


@then("el periodo 2025-1 trae meta_pct en null y en curso en_meta en null")
def metas_distintas(caso):
    datos = periodos(caso)["2025-1"]
    assert datos["meta_pct"] is None and datos["curso"]["en_meta"] is None


@then("los periodos 2025-2 y 2026-1 traen meta_pct 80.0")
def metas_compatibles(caso):
    assert [periodos(caso)[p]["meta_pct"] for p in ("2025-2", "2026-1")] == [80.0, 80.0]


@then("2025-0, 2025-2 y 2026-1 empatan con 80.0")
def empate(caso):
    assert [periodos(caso)[p]["curso"]["pct_sobre_calificados"] for p in ("2025-0", "2025-2", "2026-1")] == [80.0] * 3


@then("las claves compartidas de curso y de cada sección de 2025-2 tienen las mismas cifras por seccion_id que el PI 6.1 de la ruta 20")
def comparar_ruta20(caso):
    [original] = caso["ruta20"].json()["indicadores"]
    nuevo = periodos(caso)["2025-2"]
    assert {k: nuevo["curso"][k] for k in original["curso"]} == original["curso"]
    nuevas = {s["seccion_id"]: s for s in nuevo["secciones"]}
    assert nuevas.keys() == {s["seccion_id"] for s in original["secciones"]}
    for fila in original["secciones"]:
        assert {k: nuevas[fila["seccion_id"]][k] for k in fila} == fila


@then("conteo_secciones coincide")
def comparar_conteo(caso):
    [original] = caso["ruta20"].json()["indicadores"]
    assert periodos(caso)["2025-2"]["conteo_secciones"] == original["conteo_secciones"]


@then("la ruta 20 conserva su orden por número y no trae profesores")
def comparar_orden(caso):
    ruta20 = caso["ruta20"]
    assert "profesores" not in ruta20.text
    assert [s["numero"] for s in ruta20.json()["indicadores"][0]["secciones"]] == ["701", "702", "703"]


@then("cada periodo del PI 6.1 trae provisional verdadero")
def provisional(caso):
    assert all(p["provisional"] is True for p in periodos(caso).values())


@then("la respuesta trae solo las claves de la lista cerrada de la ruta 23 del contrato")
def lista_cerrada(caso):
    datos = cuerpo(caso)
    comprobar_claves(datos, "asignatura profesores indicadores")
    comprobar_claves(datos["asignatura"], "codigo nombre")
    comprobar_claves(datos["indicadores"][0], "so pi periodos")
    for p in periodos(caso).values():
        comprobar_claves(p, "periodo nivel_esperado meta_pct provisional curso conteo_secciones secciones")
        comprobar_claves(p["curso"], "estudiantes_por_nivel logrados desaprobados calificados sin_evidencia total "
                                      "pct_sobre_calificados promedio_nivel en_meta")
        comprobar_claves(p["conteo_secciones"], "total publicadas en_meta debajo_de_la_meta sin_dato")
        for s in p["secciones"]:
            comprobar_claves(s, "seccion_id numero estado carga_id logrados calificados sin_evidencia "
                                 "pct_sobre_calificados promedio_nivel en_meta profesores")


@then("«Profesor Inventado Setecientos Uno» aparece solo en profesores de la raíz y de su sección")
def nombre_docente(caso):
    assert NOMBRE in cuerpo(caso)["profesores"]
    for p in periodos(caso).values():
        for s in p["secciones"]:
            assert (NOMBRE in s["profesores"]) == (s["numero"] == "701")


@then("no aparecen correos, datos de estudiantes, usuario_id, subida_por, nombre_archivo ni sha256")
def privacidad(caso):
    comprobar_privacidad(cuerpo(caso))


@then("la respuesta es 403 con «Esta página es de la Coordinación.»")
def solo_coordinacion(caso):
    assert caso["respuesta"].status_code == 403
    assert caso["respuesta"].json() == {"detail": "Esta página es de la Coordinación."}


@then("la respuesta es 401")
def sin_cookie(caso):
    assert caso["respuesta"].status_code == 401


@then("la respuesta es 422 con «La asignatura no tiene la forma de un código de 4 o 6 cifras.»")
def codigo_invalido(caso):
    assert caso["respuesta"].status_code == 422
    assert caso["respuesta"].json() == {"detail": "La asignatura no tiene la forma de un código de 4 o 6 cifras."}


@then("sin asignatura la respuesta también es 422")
def sin_asignatura(caso):
    assert pedir(caso).status_code == 422


@then("con asignatura=5643 y profesor vacío la respuesta es 422 sin leer resultados")
def profesor_vacio(caso):
    assert pedir(caso, asignatura="5643", profesor="").status_code == 422


@then("con un correo inventado como filtro también responde 422 sin repetirlo en el mensaje ni en el registro")
def profesor_invalido(caso, caplog):
    correo = "filtro@example.invalid"
    respuesta = pedir(caso, asignatura="5643", profesor=correo)
    assert respuesta.status_code == 422
    assert correo not in respuesta.text
    assert not any(correo in r.getMessage() for r in caplog.records if r.name == "abet.api")


@then("la respuesta es 200 con indicadores vacío y el nombre de la asignatura en null")
def alcance_ajeno(caso):
    assert cuerpo(caso) == {"asignatura": {"codigo": "5643", "nombre": None}, "profesores": [], "indicadores": []}


@then("2026-1, 2025-1 y 2025-2 traen 5 de 5, 4 de 5 y 3 de 4 en ese orden")
def cifras_filtradas(caso):
    p = periodos(caso)
    assert list(p) == ["2026-1", "2025-1", "2025-2"]
    assert [(v["curso"]["logrados"], v["curso"]["calificados"]) for v in p.values()] == [(5, 5), (4, 5), (3, 4)]


@then("cada periodo tiene solo la 701 y cuenta sus alumnos una sola vez")
def seccion_filtrada(caso):
    for p in periodos(caso).values():
        [fila] = p["secciones"]
        assert fila["numero"] == "701"
        assert fila["calificados"] == p["curso"]["calificados"]


@then("la 701 de 2025-2 trae sus dos profesores y las opciones del selector conservan los demás nombres visibles")
def equipo_y_opciones(caso):
    [fila] = periodos(caso)["2025-2"]["secciones"]
    assert fila["profesores"] == ["Profesor Inventado Equipo", NOMBRE]
    assert cuerpo(caso)["profesores"] == [
        "Profesor Inventado Equipo", "Profesor Inventado Setecientos Dos", "Profesor Inventado Setecientos Tres", NOMBRE,
    ]


@then("ambas respuestas son 200 con indicadores vacío y las mismas opciones de profesores visibles")
def filtros_equivalentes(caso):
    assert caso["fuera"].status_code == 200
    assert cuerpo(caso) == caso["fuera"].json()
    assert cuerpo(caso)["indicadores"] == []
    assert NOMBRE in cuerpo(caso)["profesores"]


@then("ningún nombre fuera del alcance aparece en la respuesta")
def fuera_del_alcance(caso):
    assert "Profesor Inventado Fuera" not in caso["respuesta"].text
