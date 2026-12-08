"""Escenarios de la ruta 24 (US-102)."""

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from abet_carga.carga import Resultado

from .escenarios_011 import (
    COORDINACION, QUIMICA, api_011, asignar, base, comprobar_claves, comprobar_privacidad, oraculo, plantilla_011,
    publicar, seccion,
)

pytestmark = pytest.mark.base
FEATURE = "specs/011-historico-y-competencias/aceptacion/competencias_por_estadio.feature"
RUTA = "/api/resumen-carrera/competencias"
PROFESOR = "Profesor Inventado Uno"
ETAPAS = ["INICIAL", "REFUERZO", "LOGRADO"]

scenarios(FEATURE)


@pytest.fixture
def caso(api_011):
    return {"api": api_011, "correo": COORDINACION}


@given("una base desechable de la spec 011 con periodo_2026_2_inventado.sql, varias_secciones_2026_2_inventado.sql y la semilla de Ambiental en 2024-2 y 2026-2")
def base_ambiental(caso):
    for periodo, numero in (("2024-2", "413"), ("2026-2", "410"), ("2026-2", "412"), ("2026-2", "413")):
        assert seccion(caso["api"], periodo, "450002", numero)


@given("la base no carga db/pruebas/datos_sinteticos.sql")
def sin_datos_ajenos(caso):
    assert caso["api"].uno("SELECT count(*) FROM abet.carga") == 0
    assert caso["api"].uno("""
        SELECT count(*) FROM abet.seccion s JOIN abet.periodo p USING (periodo_id)
        JOIN abet.asignatura a USING (asignatura_id)
        WHERE p.codigo = '2026-2' AND a.codigo IN ('450002', '450010')
    """) == 6


@given("las cargas del oráculo de Ambiental en 2026-2")
@given("las cargas del oráculo publicadas con R-2026-BORRADOR de Ambiental, que tiene parámetros PENDIENTE")
def oraculo_ambiental(caso):
    for asignatura in ("450002", "5674", "6511"):
        oraculo(caso["api"], "2026-2", asignatura)


@given("la 413 de 450002 en 2026-2 con 5 estudiantes medidos en 5.1, 5.2 y 5.3")
def oraculo_refuerzo(caso):
    oraculo(caso["api"], "2026-2", "450002")


@given("el plan de 450002 en 2026-2 con los PI 5.1, 5.2 y 5.3 del SO 5 y sin PI del SO 4")
def plan_de_refuerzo(caso):
    assert caso["api"].dueno.execute("""
        SELECT pi.codigo FROM abet.plan_medicion m JOIN abet.pi USING (pi_id)
        JOIN abet.periodo p USING (periodo_id) JOIN abet.asignatura a USING (asignatura_id)
        WHERE p.codigo = '2026-2' AND a.codigo = '450002' ORDER BY pi.codigo
    """).fetchall() == [("5.1",), ("5.2",), ("5.3",)]


@given("el par de 450002 con G8 en REFUERZO en asignatura_competencia")
def mapeo_g8(caso):
    assert caso["api"].uno("""
        SELECT m.estadio FROM abet.asignatura_competencia m JOIN abet.competencia c USING (competencia_id)
        JOIN abet.asignatura a USING (asignatura_id) WHERE c.codigo = 'G8' AND a.codigo = '450002'
    """) == "REFUERZO"


@given("una carga RECHAZADA de la 410 de 450010 en 2026-2 creada en la prueba con un export inventado que el lector rechaza")
def carga_rechazada(caso):
    publicar(caso["api"], "2026-2", "450010", "410", {"99500901": {"2.1": 3}}, esperado=Resultado.RECHAZADA)


@given("la vigencia de AMB-2026 en 2026-1 creada en la prueba")
def vigencia_ambiental(caso):
    caso["api"].dueno.execute("""
        INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)
        SELECT p.periodo_id, c.carrera_id, v.catalogo_version_id
        FROM abet.catalogo_version v JOIN abet.carrera c USING (carrera_id)
        CROSS JOIN abet.periodo p WHERE v.codigo = 'AMB-2026' AND p.codigo = '2026-1'
        ON CONFLICT DO NOTHING
    """)


@given("la 701 de 5643 en 2026-1 publicada con el plan de IND-2026 y los niveles [0, 0, 3, 2] del oráculo")
def carga_de_industrial(caso):
    oraculo(caso["api"], "2026-1", "5643", secciones={"701"})


@given("R-2026-BORRADOR de Ambiental con NIVEL_ESPERADO 3")
def regla_ambiental(caso):
    assert caso["api"].uno("""
        SELECT v.valor_numero FROM abet.parametro_valor v JOIN abet.conjunto_reglas r USING (conjunto_reglas_id)
        JOIN abet.carrera c USING (carrera_id)
        WHERE c.codigo = 'AMB' AND r.version = 'R-2026-BORRADOR' AND v.clave = 'NIVEL_ESPERADO'
    """) == 3


@given("coordinador.quimica@example.invalid con alcance solo de la asignatura 5643")
def alcance_quimica(caso):
    caso["correo"] = QUIMICA


@given("una cuenta COORDINADOR creada en la prueba con la fila de la carrera IND")
def alcance_industrial(caso):
    caso["correo"] = "coordinador.industrial@example.invalid"
    usuario = caso["api"].uno("""
        INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR') RETURNING usuario_id
    """, caso["correo"])
    caso["api"].dueno.execute("""
        INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)
        SELECT %s, carrera_id FROM abet.carrera WHERE codigo = 'IND'
    """, (usuario,))


@given("el catálogo IND-2026 vigente en 2026-1, con 0 filas en asignatura_competencia")
def industrial_sin_mapeo(caso):
    assert caso["api"].uno("""
        SELECT count(*) FROM abet.asignatura_competencia m JOIN abet.catalogo_version v USING (catalogo_version_id)
        WHERE v.codigo = 'IND-2026'
    """) == 0


@given("docente413@example.invalid con sesión")
def alcance_profesor(caso):
    caso["correo"] = "docente413@example.invalid"


@given("coordinacion@example.invalid con la fila de la carrera AMB y sin la de IND")
def alcance_amb(caso):
    assert caso["api"].dueno.execute("""
        SELECT c.codigo FROM acceso.coordinacion_alcance ca JOIN abet.carrera c USING (carrera_id)
        JOIN acceso.usuario_autorizado u USING (usuario_id) WHERE u.correo = %s
    """, (COORDINACION,)).fetchall() == [("AMB",)]


@given("las cargas del oráculo de Ambiental en 2026-2 y «Profesor Inventado Uno» asignado solo a 450002-413")
def oraculo_con_profesor(caso):
    oraculo_ambiental(caso)
    asignar_profesor(caso)


def asignar_profesor(caso):
    identificador, _ = seccion(caso["api"], "2026-2", "450002", "413")
    asignar(caso["api"], identificador, "profesor.uno@example.invalid", PROFESOR)
    asignar(caso["api"], identificador, "profesor.homonimo@example.invalid", PROFESOR, activo=False)


def cliente(caso):
    if "cliente" not in caso:
        caso["cliente"] = caso["api"].sesion(caso["correo"])
    return caso["cliente"]


def pedir(caso, ruta=RUTA, **parametros):
    caso["respuesta"] = cliente(caso).get(ruta, params=parametros)
    return caso["respuesta"]


@when("coordinacion@example.invalid pide GET /api/resumen-carrera/competencias?periodo=2026-2 (propuesta)")
@when("coordinacion@example.invalid pide las competencias de 2026-2")
@when("pide GET /api/resumen-carrera/competencias?periodo=2026-2")
def pedir_2026_2(caso):
    pedir(caso, periodo="2026-2")


@when("coordinacion@example.invalid pide las competencias de 2026-1")
@when("pide GET /api/resumen-carrera/competencias?periodo=2026-1")
def pedir_2026_1(caso):
    pedir(caso, periodo="2026-1")


@when("coordinacion@example.invalid pide GET /api/resumen-carrera/competencias?periodo=2026/2")
def periodo_invalido(caso, monkeypatch):
    from app import permisos

    def no_leer(*args):
        pytest.fail("La validación consultó el alcance")

    monkeypatch.setattr(permisos, "alcance_de", no_leer)
    pedir(caso, periodo="2026/2")


@when("pide GET /api/resumen-carrera/competencias?periodo=2026-1&carrera=IND")
def pedir_ind(caso):
    pedir(caso, periodo="2026-1", carrera="IND")


@when("la coordinación pide las competencias de 2026-2 con profesor igual a «Profesor Inventado Uno»")
def pedir_filtrada(caso):
    pedir(caso, periodo="2026-2", profesor=PROFESOR)


def cuerpo(caso):
    resp = caso["respuesta"]
    assert resp.status_code == 200, resp.text
    return resp.json()


def competencia(caso, codigo):
    [fila] = [c for c in cuerpo(caso)["competencias"] if c["codigo"] == codigo]
    return fila


def celda(caso, codigo, estadio):
    [fila] = [e for e in competencia(caso, codigo)["estadios"] if e["estadio"] == estadio]
    return fila


@then("la respuesta es 200 con la carrera AMB")
def carrera_amb(caso):
    assert cuerpo(caso)["carrera"]["codigo"] == "AMB"


@then(parsers.parse("G4 trae en {estadio} logrados {logrados:d}, calificados {calificados:d}, pct_sobre_calificados {pct:f} y en_meta {meta}"))
def cifras_g4(caso, estadio, logrados, calificados, pct, meta):
    fila = celda(caso, "G4", estadio)
    assert (fila["logrados"], fila["calificados"], fila["pct_sobre_calificados"], fila["en_meta"]) == (
        logrados, calificados, pct, meta == "verdadero")


@then("G4 trae so 5 y pis 5.1, 5.2 y 5.3")
def pis_de_g4(caso):
    fila = competencia(caso, "G4")
    assert (fila["so"], fila["pis"]) == (5, ["5.1", "5.2", "5.3"])


@then("G4 en REFUERZO trae asignaturas 450002 y 450010 en ese orden")
def asignaturas_ordenadas(caso):
    assert [a["codigo"] for a in celda(caso, "G4", "REFUERZO")["asignaturas"]] == ["450002", "450010"]


@then("450002 trae las secciones 413, 410, 411 y 412 en ese orden, con la 413 en estado PUBLICADA, logrados 12, calificados 15, promedio_nivel 3.07 y pct_sobre_calificados 80.0")
def secciones_ordenadas(caso):
    secciones = celda(caso, "G4", "REFUERZO")["asignaturas"][0]["secciones"]
    assert [s["numero"] for s in secciones] == ["413", "410", "411", "412"]
    assert secciones[0] == {"numero": "413", "estado": "PUBLICADA", "logrados": 12, "calificados": 15,
                            "profesores": ["Profesor Inventado Cuatrocientos Trece"], "promedio_nivel": 3.07,
                            "pct_sobre_calificados": 80.0, "en_meta": True}


@then("la 410, la 411 y la 412 de 450002 y la 410 y la 412 de 450010 traen estado SIN_CARGA con logrados, calificados, promedio_nivel, pct_sobre_calificados y en_meta en null")
def secciones_sin_carga(caso):
    primera, segunda = celda(caso, "G4", "REFUERZO")["asignaturas"]
    sin_carga = primera["secciones"][1:] + segunda["secciones"]
    assert [s["numero"] for s in sin_carga] == ["410", "411", "412", "410", "412"]
    for s in sin_carga:
        assert s["estado"] == "SIN_CARGA"
        assert all(s[k] is None for k in ("logrados", "calificados", "promedio_nivel", "pct_sobre_calificados", "en_meta"))


@then("G4 en REFUERZO trae pis 5.1, 5.2 y 5.3 con 4 de 5 y pct_sobre_calificados 80.0 cada uno")
def desglose_por_pi(caso):
    assert celda(caso, "G4", "REFUERZO")["pis"] == [
        {"pi": pi, "logrados": 4, "calificados": 5, "pct_sobre_calificados": 80.0} for pi in ("5.1", "5.2", "5.3")
    ]


@then("G4 en REFUERZO trae conteo_secciones con total 6, publicadas 1, en_meta 1, debajo_de_la_meta 0 y sin_dato 5")
def conteo_de_refuerzo(caso):
    assert celda(caso, "G4", "REFUERZO")["conteo_secciones"] == {
        "total": 6, "publicadas": 1, "en_meta": 1, "debajo_de_la_meta": 0, "sin_dato": 5,
    }


@then("las 15 mediciones de la 413 suman a G4 en REFUERZO")
@then("G4 en REFUERZO trae calificados 15 y no 5")
def mediciones(caso):
    assert celda(caso, "G4", "REFUERZO")["calificados"] == 15


@then(parsers.parse("{codigo} en {estadio} trae calificados 0 y conteo_secciones con total 0"))
def sin_secciones(caso, codigo, estadio):
    fila = celda(caso, codigo, estadio)
    assert fila["calificados"] == fila["conteo_secciones"]["total"] == 0


@then("G8 en REFUERZO trae calificados 0, conteo_secciones con total 0 y asignaturas vacía")
def g8_vacio(caso):
    sin_secciones(caso, "G8", "REFUERZO")
    assert celda(caso, "G8", "REFUERZO")["asignaturas"] == []


@then("la respuesta no trae una clave que cuente estudiantes distintos")
def sin_estudiantes_distintos(caso):
    assert "estudiante" not in caso["respuesta"].text


@then("G3 trae en INICIAL logrados 2, calificados 5, pct_sobre_calificados 40.0 y conteo_secciones con total 1 y debajo_de_la_meta 1")
def g3_inicial(caso):
    fila = celda(caso, "G3", "INICIAL")
    assert (fila["logrados"], fila["calificados"], fila["pct_sobre_calificados"]) == (2, 5, 40.0)
    assert fila["conteo_secciones"]["total"] == fila["conteo_secciones"]["debajo_de_la_meta"] == 1


def sin_cifras(fila):
    assert fila["calificados"] == 0
    assert all(fila[k] is None for k in ("pct_sobre_calificados", "promedio_nivel", "en_meta"))


@then("G3 trae en REFUERZO y en LOGRADO calificados 0, conteo_secciones con total 0 y pct_sobre_calificados, promedio_nivel y en_meta en null")
def g3_vacias(caso):
    for estadio in ("REFUERZO", "LOGRADO"):
        sin_secciones(caso, "G3", estadio)
        sin_cifras(celda(caso, "G3", estadio))


@then("E2 trae so 2 y pis 2.1 y 2.2")
def pis_de_e2(caso):
    fila = competencia(caso, "E2")
    assert (fila["so"], fila["pis"]) == (2, ["2.1", "2.2"])


@then("E2 en REFUERZO trae calificados 0, conteo_secciones con total 2, publicadas 0 y sin_dato 2, y pct_sobre_calificados, promedio_nivel y en_meta en null")
def e2_refuerzo(caso):
    fila = celda(caso, "E2", "REFUERZO")
    sin_cifras(fila)
    assert fila["conteo_secciones"] == {
        "total": 2, "publicadas": 0, "en_meta": 0, "debajo_de_la_meta": 0, "sin_dato": 2,
    }


@then("E2 en REFUERZO trae la 410 y la 412 de 450010 con estado SIN_CARGA")
def e2_estado(caso):
    [asignatura] = celda(caso, "E2", "REFUERZO")["asignaturas"]
    assert asignatura["codigo"] == "450010"
    assert [(s["numero"], s["estado"]) for s in asignatura["secciones"]] == [
        ("410", "SIN_CARGA"), ("412", "SIN_CARGA"),
    ]


@then("G4 en REFUERZO sigue con logrados 12, calificados 15 y conteo_secciones con sin_dato 5")
def g4_refuerzo_intacto(caso):
    fila = celda(caso, "G4", "REFUERZO")
    assert (fila["logrados"], fila["calificados"], fila["conteo_secciones"]["sin_dato"]) == (12, 15, 5)


@then("G1, G2, G5 y G7 traen so en null y estadios vacío")
def sin_so(caso):
    for codigo in ("G1", "G2", "G5", "G7"):
        fila = competencia(caso, codigo)
        assert (fila["so"], fila["estadios"]) == (None, [])


@then("ninguna celda suma una medición ni una sección de 5643")
def excluir_carrera_ajena(caso):
    for c in cuerpo(caso)["competencias"]:
        for e in c["estadios"]:
            assert e["calificados"] == 0
            assert "5643" not in [a["codigo"] for a in e["asignaturas"]]


@then("G4 en INICIAL, en REFUERZO y en LOGRADO trae nivel_esperado 3")
def nivel_esperado(caso):
    assert [e["nivel_esperado"] for e in competencia(caso, "G4")["estadios"]] == [3, 3, 3]


@then("cada celda cuenta como logradas solo las mediciones con nivel 3 o 4")
def niveles_logrados(caso):
    for e in competencia(caso, "G4")["estadios"]:
        assert e["logrados"] == sum(e["mediciones_por_nivel"][2:])


@then("competencias trae G1 a G8 y después E1 a E3, cada grupo en orden de número")
def orden_de_competencias(caso):
    assert [c["codigo"] for c in cuerpo(caso)["competencias"]] == [f"G{i}" for i in range(1, 9)] + [
        "E1", "E2", "E3",
    ]


@then("cada competencia con SO trae los estadios INICIAL, REFUERZO y LOGRADO en ese orden")
def orden_de_estadios(caso):
    for fila in cuerpo(caso)["competencias"]:
        if fila["so"] is not None:
            assert [e["estadio"] for e in fila["estadios"]] == ETAPAS


@then("las asignaturas de cada celda van en orden de código y sus secciones por porcentaje descendente, con nulos al final")
def orden_del_detalle(caso):
    for c in cuerpo(caso)["competencias"]:
        for e in c["estadios"]:
            assert [a["codigo"] for a in e["asignaturas"]] == sorted(a["codigo"] for a in e["asignaturas"])
            for a in e["asignaturas"]:
                claves = [(s["pct_sobre_calificados"] is None, -(s["pct_sobre_calificados"] or 0), int(s["numero"]))
                          for s in a["secciones"]]
                assert claves == sorted(claves)


@then(parsers.parse("{codigo} en {estadio} trae mediciones_por_nivel [{niveles}] y promedio_nivel {promedio:f}"))
def cifras_por_nivel(caso, codigo, estadio, niveles, promedio):
    fila = celda(caso, codigo, estadio)
    assert fila["mediciones_por_nivel"] == [int(n) for n in niveles.split(", ")]
    assert fila["promedio_nivel"] == promedio


@then("cada celda de G4 trae provisional verdadero")
def g4_provisional(caso):
    assert all(e["provisional"] is True for e in competencia(caso, "G4")["estadios"])


def comprobar_estadio(fila, detalle):
    claves = ("estadio nivel_esperado meta_pct provisional mediciones_por_nivel logrados desaprobados calificados "
              "sin_evidencia pct_sobre_calificados promedio_nivel en_meta conteo_secciones pis")
    comprobar_claves(fila, claves + (" asignaturas" if detalle else ""))
    comprobar_claves(fila["conteo_secciones"], "total publicadas en_meta debajo_de_la_meta sin_dato")
    for pi in fila["pis"]:
        comprobar_claves(pi, "pi logrados calificados pct_sobre_calificados")


@then("la respuesta trae solo las claves de la lista cerrada de la ruta 24 del contrato")
def lista_cerrada(caso):
    datos = cuerpo(caso)
    comprobar_claves(datos, "periodo carrera profesores competencias")
    comprobar_claves(datos["carrera"], "codigo nombre")
    for c in datos["competencias"]:
        comprobar_claves(c, "codigo nombre so pis estadios")
        for e in c["estadios"]:
            comprobar_estadio(e, detalle=True)
            for a in e["asignaturas"]:
                comprobar_claves(a, "codigo nombre secciones")
                for s in a["secciones"]:
                    comprobar_claves(s, "numero estado profesores logrados calificados promedio_nivel pct_sobre_calificados en_meta")


@then("los nombres de los docentes inventados aparecen solo en profesores de la raíz y de sus secciones")
@then("no trae correos, datos de estudiantes, usuario_id, subida_por, nombre_archivo ni sha256")
def privacidad(caso):
    comprobar_privacidad(cuerpo(caso))


@then("la respuesta es 200 con competencias vacía")
def lista_vacia(caso):
    assert cuerpo(caso)["competencias"] == cuerpo(caso)["profesores"] == []


@then("la respuesta es 200 con la carrera IND y competencias vacía")
def sin_mapeo(caso):
    lista_vacia(caso)
    assert cuerpo(caso)["carrera"]["codigo"] == "IND"
    assert cuerpo(caso)["carrera"]["nombre"]


@then("la respuesta es 403 con «Esta página es de la Coordinación.»")
def solo_coordinacion(caso):
    assert caso["respuesta"].status_code == 403
    assert caso["respuesta"].json() == {"detail": "Esta página es de la Coordinación."}


@then("la misma petición sin sesión responde 401")
def sin_sesion(caso):
    assert caso["api"].cliente().get(RUTA, params={"periodo": "2026-2"}).status_code == 401


@then("la respuesta es 422 con «El periodo no tiene la forma AAAA-C.»")
def mensaje_de_periodo(caso):
    assert caso["respuesta"].status_code == 422
    assert caso["respuesta"].json() == {"detail": "El periodo no tiene la forma AAAA-C."}


@then("con periodo=2026-2&carrera=amb la respuesta es 422 con «La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas.» (propuesta)")
def carrera_mal_formada(caso):
    respuesta = pedir(caso, periodo="2026-2", carrera="amb")
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."}


@then("la respuesta no dice si IND tiene secciones en 2026-1")
def respuesta_indistinguible(caso):
    ind = cuerpo(caso)
    pedir(caso, periodo="2026-1", carrera="ZZ")
    assert cuerpo(caso) == ind


@then("G4 en REFUERZO trae 12 de 15, 3 desaprobadas y solo 450002-413 con su profesor")
def refuerzo_filtrado(caso):
    fila = celda(caso, "G4", "REFUERZO")
    assert (fila["logrados"], fila["calificados"], fila["desaprobados"]) == (12, 15, 3)
    [asignatura] = fila["asignaturas"]
    [seccion_filtrada] = asignatura["secciones"]
    assert (asignatura["codigo"], seccion_filtrada["numero"]) == ("450002", "413")
    assert seccion_filtrada["profesores"] == ["Profesor Inventado Cuatrocientos Trece", PROFESOR]
    assert "Profesor Inventado Cuatrocientos Diez" in cuerpo(caso)["profesores"]


@then("G4 en INICIAL y LOGRADO trae cero calificados y porcentaje nulo")
def otros_estadios_vacios(caso):
    for estadio in ("INICIAL", "LOGRADO"):
        sin_cifras(celda(caso, "G4", estadio))


@then("un nombre válido sin coincidencias visibles deja las celdas sin mediciones y sin secciones")
def profesor_inexistente(caso):
    opciones = cuerpo(caso)["profesores"]
    pedir(caso, periodo="2026-2", profesor="Profesor Inventado Inexistente")
    for c in cuerpo(caso)["competencias"]:
        for e in c["estadios"]:
            sin_cifras(e)
            assert e["conteo_secciones"]["total"] == 0 and e["asignaturas"] == []
    assert cuerpo(caso)["profesores"] == opciones


def test_ninguna_medicion_de_la_demostracion_queda_sin_estadio(caso):
    oraculo_ambiental(caso)
    pedir_2026_2(caso)
    total_base = caso["api"].uno("""
        SELECT sum(v.n_total) FROM abet.v_r17_por_pi v JOIN abet.carga c USING (carga_id)
        JOIN abet.carrera ca USING (carrera_id) WHERE ca.codigo = 'AMB' AND v.periodo = '2026-2'
    """)
    celdas = [e for c in cuerpo(caso)["competencias"] for e in c["estadios"]]
    assert sum(e["calificados"] + e["sin_evidencia"] for e in celdas) == total_base == 35


# Ruta 25 (US-104).
EVOLUCION = RUTA + "/evolucion"


@given("las cargas del oráculo de Ambiental en 2024-2 y 2026-2")
def oraculo_historico(caso):
    oraculo(caso["api"], "2024-2", "450002")
    oraculo_ambiental(caso)


@given("la semilla histórica de Química con secciones de 5643 en 2025-1 y 2025-2 y sin vigencia de AMB en esos periodos")
def quimica_sin_ambiental(caso):
    for periodo in ("2025-1", "2025-2"):
        assert seccion(caso["api"], periodo, "5643", "701")
    assert caso["api"].uno("""
        SELECT count(*) FROM abet.catalogo_vigencia v JOIN abet.carrera c USING (carrera_id)
        JOIN abet.periodo p USING (periodo_id)
        WHERE c.codigo = 'AMB' AND p.codigo IN ('2025-1', '2025-2')
    """) == 0
    caso["api"].dueno.execute("""
        INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
        SELECT u.usuario_id, a.asignatura_id, p.periodo_id
        FROM acceso.usuario_autorizado u CROSS JOIN abet.asignatura a CROSS JOIN abet.periodo p
        WHERE u.correo = %s AND a.codigo = '5643' AND p.codigo IN ('2025-1', '2025-2')
    """, (COORDINACION,))


@given("las cargas del oráculo de Ambiental en 2024-2 y 2026-2 y «Profesor Inventado Uno» asignado solo a 450002-413 en 2026-2")
def oraculo_historico_con_profesor(caso):
    oraculo_historico(caso)
    asignar_profesor(caso)


@when("coordinacion@example.invalid pide GET /api/resumen-carrera/competencias/evolucion?competencia=G4 (propuesta)")
@when("coordinacion@example.invalid pide la evolución de G4")
def pedir_g4(caso):
    pedir(caso, EVOLUCION, competencia="G4")


@when("coordinacion@example.invalid pide GET /api/resumen-carrera/competencias/evolucion?competencia=X4")
def pedir_competencia_invalida(caso):
    pedir(caso, EVOLUCION, competencia="X4")


@when("coordinador.quimica@example.invalid, con alcance solo de la asignatura 5643, pide GET /api/resumen-carrera/competencias/evolucion?competencia=G4")
def pedir_con_alcance_de_curso(caso):
    caso["correo"] = QUIMICA
    pedir_g4(caso)


@when("la coordinación pide la evolución de G4 con profesor igual a «Profesor Inventado Uno»")
def pedir_g4_filtrada(caso):
    pedir(caso, EVOLUCION, competencia="G4", profesor=PROFESOR)


def evoluciones(caso):
    return {p["periodo"]: {e["estadio"]: e for e in p["estadios"]} for p in cuerpo(caso)["periodos"]}


@then("la respuesta trae los periodos 2024-2 y 2026-2 en ese orden")
def orden_cronologico(caso):
    assert list(evoluciones(caso)) == ["2024-2", "2026-2"]


@then("2024-2 trae REFUERZO con logrados 9, calificados 15, pct_sobre_calificados 60.0, promedio_nivel 2.73 y conteo_secciones con total 1, e INICIAL y LOGRADO con calificados 0 y conteo_secciones con total 0")
def refuerzo_2024(caso):
    primero = evoluciones(caso)["2024-2"]
    assert list(primero) == ETAPAS
    fila = primero["REFUERZO"]
    assert (fila["logrados"], fila["calificados"], fila["pct_sobre_calificados"], fila["promedio_nivel"]) == (
        9, 15, 60.0, 2.73,
    )
    assert fila["conteo_secciones"]["total"] == 1
    for estadio in ("INICIAL", "LOGRADO"):
        sin_cifras(primero[estadio])
        assert primero[estadio]["conteo_secciones"]["total"] == 0


@then("2026-2 trae INICIAL con 60.0, REFUERZO con 80.0 y conteo_secciones con total 6 y sin_dato 5, y LOGRADO con 90.0")
def estadios_2026(caso):
    filas = evoluciones(caso)["2026-2"]
    assert list(filas) == ETAPAS
    assert [e["pct_sobre_calificados"] for e in filas.values()] == [60.0, 80.0, 90.0]
    conteos = filas["REFUERZO"]["conteo_secciones"]
    assert (conteos["total"], conteos["sin_dato"]) == (6, 5)


@then("ningún periodo trae la clave asignaturas ni datos de cuenta")
def lista_cerrada_evolucion(caso):
    datos = cuerpo(caso)
    comprobar_claves(datos, "carrera profesores competencia periodos")
    comprobar_claves(datos["carrera"], "codigo nombre")
    comprobar_claves(datos["competencia"], "codigo nombre so")
    assert (datos["competencia"]["codigo"], datos["competencia"]["so"]) == ("G4", 5)
    for p in datos["periodos"]:
        comprobar_claves(p, "periodo estadios")
        for fila in p["estadios"]:
            comprobar_estadio(fila, detalle=False)
    comprobar_privacidad(datos)


@then("la lista de profesores de la raíz se limita a los docentes visibles de G4")
def profesores_de_g4(caso):
    datos = cuerpo(caso)
    nombres = set()
    for periodo in evoluciones(caso):
        pedir(caso, periodo=periodo)
        for fila in competencia(caso, "G4")["estadios"]:
            for a in fila["asignaturas"]:
                for s in a["secciones"]:
                    nombres.update(s["profesores"])
    assert datos["profesores"] == sorted(nombres)
    assert "Profesor Inventado Cuatrocientos Trece" in nombres


@then("la respuesta no trae 2025-1, 2025-2 ni 2026-1")
def excluir_periodos_sin_vigencia(caso):
    assert {"2025-1", "2025-2", "2026-1"}.isdisjoint(evoluciones(caso))


@then("la respuesta es 422 con «La competencia no tiene la forma de una letra G o E seguida de su número.» (propuesta)")
def mensaje_competencia(caso):
    assert caso["respuesta"].status_code == 422
    assert caso["respuesta"].json() == {"detail": "La competencia no tiene la forma de una letra G o E seguida de su número."}


@then("docente413@example.invalid recibe 403 con «Esta página es de la Coordinación.» en la misma ruta")
def ruta_25_proteccion(caso):
    respuesta = caso["api"].sesion("docente413@example.invalid").get(EVOLUCION, params={"competencia": "X4"})
    assert respuesta.status_code == 403
    assert respuesta.json() == {"detail": "Esta página es de la Coordinación."}
    assert caso["api"].cliente().get(EVOLUCION, params={"competencia": "G4"}).status_code == 401


@then("la respuesta es 200 con periodos vacía")
def alcance_por_curso(caso):
    assert cuerpo(caso)["periodos"] == cuerpo(caso)["profesores"] == []


@then("coordinacion@example.invalid con competencia=G4&carrera=IND recibe 200 con periodos vacía")
def carrera_ajena(caso):
    caso["cliente"] = caso["api"].sesion(COORDINACION)
    pedir(caso, EVOLUCION, competencia="G4", carrera="IND")
    alcance_por_curso(caso)
    ind = cuerpo(caso)
    pedir(caso, EVOLUCION, competencia="G4", carrera="ZZ")
    assert cuerpo(caso) == ind


@then("coordinacion@example.invalid con competencia=G4&carrera=AMB recibe los periodos 2024-2 y 2026-2")
def carrera_explicita(caso):
    pedir(caso, EVOLUCION, competencia="G4", carrera="AMB")
    orden_cronologico(caso)


@then("con competencia=G4&carrera=amb la respuesta es 422 con «La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas.» (propuesta)")
def carrera_invalida_evolucion(caso):
    respuesta = pedir(caso, EVOLUCION, competencia="G4", carrera="amb")
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."}


@then("2026-2 trae 12 logradas y 3 desaprobadas en REFUERZO, igual que la ruta 24 con el mismo filtro")
def comparar_matriz(caso):
    historico = evoluciones(caso)
    assert historico["2026-2"]["REFUERZO"]["logrados"] == 12
    assert historico["2026-2"]["REFUERZO"]["desaprobados"] == 3
    for periodo, actual in historico.items():
        pedir(caso, periodo=periodo, profesor=PROFESOR)
        for e in competencia(caso, "G4")["estadios"]:
            assert actual[e["estadio"]] == {k: v for k, v in e.items() if k != "asignaturas"}
    pedir_g4_filtrada(caso)


@then("2024-2 queda sin mediciones para el profesor elegido")
def periodo_sin_coincidencias(caso):
    assert list(evoluciones(caso)) == ["2024-2", "2026-2"]
    for fila in evoluciones(caso)["2024-2"].values():
        sin_cifras(fila)
        assert fila["conteo_secciones"]["total"] == 0


@then("un filtro de profesor vacío responde 422 sin leer la base")
def profesor_invalido_evolucion(caso, monkeypatch):
    from app import permisos

    def no_leer(*args):
        pytest.fail("La validación consultó el alcance")

    monkeypatch.setattr(permisos, "alcance_de", no_leer)
    assert pedir(caso, EVOLUCION, competencia="G4", profesor="").status_code == 422
