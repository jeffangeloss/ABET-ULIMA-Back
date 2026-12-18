"""Casos de la ruta 28 GET /api/tablero y de secciones_visibles_en_periodos() que los escenarios no cubren (spec 011).

Corren contra la API real y la base desechable de la spec 011, con las cargas del oráculo. Cada prueba dice lo que debe
pasar y lo que no debe pasar (AGENTS.md, regla 8): los valores de las filas con sin evidencia y con reglas sin meta o sin
nivel esperado, el orden de las filas, los profesores, el alcance y los periodos, la transacción de solo lectura, la
línea del registro y la retirada de las rutas 23 a 25.
"""

from __future__ import annotations

import logging

import psycopg
import pytest
from psycopg import sql

from abet_carga import resultados
from abet_carga.carga import Resultado
from app import evolucion, permisos

from .escenarios_011 import (
    COORDINACION, QUIMICA, api_011, asignar, base, oraculo, plantilla_011, publicar,
)
from .escenarios_011 import seccion as buscar_seccion

pytestmark = pytest.mark.base
RUTA = "/api/tablero"


@pytest.fixture
def quimica(api_011):
    for periodo in ("2025-1", "2025-2", "2026-1"):
        oraculo(api_011, periodo, "5643")
    return api_011


def pedir(api, correo=QUIMICA, **parametros):
    cliente = api.sesion(correo) if correo else api.cliente()
    return cliente.get(RUTA, params=parametros)


def fila_de(datos, periodo, numero, pi="6.1", asignatura="5643"):
    [posicion] = [i for i, s in enumerate(datos["secciones"])
                  if (s["periodo"], s["asignatura"], s["numero"]) == (periodo, asignatura, numero)]
    [fila] = [f for f in datos["filas"] if f["seccion"] == posicion and f["pi"] == pi]
    return datos["secciones"][posicion], fila


def regla_sin(api, version, clave):
    """Un conjunto de Industrial copiado de R-2026-BORRADOR con el parámetro dado en PENDIENTE."""
    conjunto = api.uno("""
        INSERT INTO abet.conjunto_reglas (carrera_id, version, estado)
        SELECT carrera_id, %s, 'BORRADOR' FROM abet.carrera WHERE codigo = 'IND' RETURNING conjunto_reglas_id
    """, version)
    api.dueno.execute("""
        INSERT INTO abet.parametro_valor (conjunto_reglas_id, clave, estado, valor_numero, valor_texto)
        SELECT %(c)s, p.clave, CASE WHEN p.clave = %(k)s THEN 'PENDIENTE' ELSE p.estado END,
               CASE WHEN p.clave = %(k)s THEN NULL ELSE p.valor_numero END,
               CASE WHEN p.clave = %(k)s THEN NULL ELSE p.valor_texto END
        FROM abet.parametro_valor p JOIN abet.conjunto_reglas r USING (conjunto_reglas_id)
        JOIN abet.carrera c USING (carrera_id) WHERE c.codigo = 'IND' AND r.version = 'R-2026-BORRADOR'
    """, {"c": conjunto, "k": clave})


def test_una_seccion_con_un_alumno_sin_evidencia_trae_calificados_y_sin_evidencia_aparte(quimica):
    datos = pedir(quimica).json()
    _, fila = fila_de(datos, "2025-2", "703")
    assert fila["estudiantes_por_nivel"] == [1, 1, 1, 0]
    assert (fila["logrados"], fila["calificados"], fila["sin_evidencia"]) == (1, 3, 1)
    # no mezcla el sin evidencia con el nivel 1 ni lo cuenta como calificado
    assert sum(fila["estudiantes_por_nivel"]) == fila["calificados"] != fila["calificados"] + fila["sin_evidencia"]


def test_las_filas_salen_por_posicion_de_seccion_y_el_orden_de_las_secciones_no_depende_del_alta(quimica):
    datos = pedir(quimica).json()
    posiciones = [f["seccion"] for f in datos["filas"]]
    assert posiciones == sorted(posiciones)
    claves = [(s["periodo"], s["asignatura"], int(s["numero"])) for s in datos["secciones"]]
    assert claves == sorted(claves)


def test_los_profesores_de_una_seccion_van_ordenados_sin_repetir_y_una_sin_profesor_va_vacia(quimica):
    asignar(quimica, buscar_seccion(quimica, "2025-2", "5643", "701")[0],
            "equipo.quimica@example.invalid", "Profesor Inventado Equipo", rol="COORDINADOR", activo=False)
    quimica.dueno.execute("DELETE FROM acceso.docente_seccion WHERE seccion_id = %s",
                          (buscar_seccion(quimica, "2026-1", "5643", "702")[0],))
    datos = pedir(quimica).json()
    assert fila_de(datos, "2025-2", "701")[0]["profesores"] == [
        "Profesor Inventado Equipo", "Profesor Inventado Setecientos Uno"]
    assert fila_de(datos, "2026-1", "702")[0]["profesores"] == []
    assert fila_de(datos, "2026-1", "701")[0]["profesores"] == ["Profesor Inventado Setecientos Uno"]


def test_un_profesor_de_una_seccion_fuera_del_alcance_no_aparece(quimica):
    # La 410 de 450002 en 2026-2 no trae carga en la base de la spec, así que se publica una antes de preguntar. Sin ella
    # la sección no tendría filas y la prueba pasaría sin probar el alcance.
    seccion_id = buscar_seccion(quimica, "2026-2", "450002", "410")[0]
    asignar(quimica, seccion_id, "fuera.quimica@example.invalid", "Profesor Inventado Fuera")
    publicar(quimica, "2026-2", "450002", "410", {"99500043": {"5.1": 3, "5.2": 3, "5.3": 3}, "99500044": {"5.1": 4, "5.2": 4, "5.3": 4}})
    de_ambiental = pedir(quimica, COORDINACION).json()
    seccion, fila = fila_de(de_ambiental, "2026-2", "410", pi="5.1", asignatura="450002")
    assert "Profesor Inventado Fuera" in seccion["profesores"]
    assert fila["estudiantes_por_nivel"] == [0, 0, 1, 1]
    de_quimica = pedir(quimica)
    assert de_quimica.status_code == 200
    assert "Profesor Inventado Fuera" not in de_quimica.text
    assert "450002" not in {s["asignatura"] for s in de_quimica.json()["secciones"]}


def test_una_meta_pendiente_deja_meta_nula_y_un_nivel_esperado_pendiente_deja_logrados_nulos(quimica):
    regla_sin(quimica, "R-2025-SIN-META", "META_LOGRO")
    regla_sin(quimica, "R-2025-SIN-NIVEL", "NIVEL_ESPERADO")
    quimica.dueno.execute("""
        UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = %s)
        WHERE seccion_id = %s
    """, ("R-2025-SIN-META", buscar_seccion(quimica, "2025-1", "5643", "702")[0]))
    quimica.dueno.execute("""
        UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = %s)
        WHERE seccion_id = %s
    """, ("R-2025-SIN-NIVEL", buscar_seccion(quimica, "2025-1", "5643", "701")[0]))
    datos = pedir(quimica).json()
    sin_meta = fila_de(datos, "2025-1", "702")[1]
    assert (sin_meta["meta_pct"], sin_meta["nivel_esperado"], sin_meta["logrados"]) == (None, 3, 2)
    sin_nivel = fila_de(datos, "2025-1", "701")[1]
    assert (sin_nivel["nivel_esperado"], sin_nivel["logrados"]) == (None, None)
    assert sin_nivel["meta_pct"] == 80.0
    # lo que no debe pasar: las demás filas conservan su meta y su nivel esperado
    assert fila_de(datos, "2026-1", "701")[1]["meta_pct"] == 80.0


def test_una_carga_rechazada_no_trae_fila_ni_seccion(api_011):
    oraculo(api_011, "2026-2", "450002")
    publicar(api_011, "2026-2", "450010", "410", {"99500901": {"2.1": 3}}, esperado=Resultado.RECHAZADA)
    datos = pedir(api_011, COORDINACION).json()
    assert {s["asignatura"] for s in datos["secciones"]} == {"450002"}
    assert {s["numero"] for s in datos["secciones"]} == {"413"}


@pytest.mark.parametrize("carrera", ["", "AM1", "A", "amb", "AMB ", "ÁMB", "ABCDEFGHIJK", "AMB-IND"])
def test_una_carrera_mal_formada_es_422_aunque_exista_alcance(api_011, carrera):
    respuesta = pedir(api_011, COORDINACION, carrera=carrera)
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."}


def test_una_cuenta_inactiva_recibe_403_antes_que_el_422(quimica):
    # Cambio del 2026-12-17 (spec 026, AD-436). El profesor activo ya entra a la ruta 28 y recibe el 422 de la carrera mal formada. El 403
    # es del guardián, y la capa de sesión responde 401 a quien ya está dado de baja, así que el 403 se prueba con la identidad resuelta.
    from app import sesion
    usuario = quimica.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = 'docente701@example.invalid'")
    cliente = quimica.sesion("docente701@example.invalid")
    assert cliente.get(RUTA, params={"carrera": "amb"}).status_code == 422
    quimica.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id = %s", (usuario,))
    cliente.app.dependency_overrides[sesion.usuario_actual] = lambda: sesion.Usuario(usuario, "docente701@example.invalid", "PROFESOR")
    respuesta = cliente.get(RUTA, params={"carrera": "amb"})
    assert (respuesta.status_code, respuesta.json()) == (403, {"detail": "Esta página es de la Coordinación."})


def test_una_cuenta_sin_filas_de_alcance_recibe_listas_vacias(api_011):
    api_011.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES ('sin.alcance@example.invalid', 'COORDINADOR')")
    datos = pedir(api_011, "sin.alcance@example.invalid").json()
    assert datos == {"carrera": {"codigo": None, "nombre": None}, "carreras": [], "secciones": [], "indicadores": [], "filas": []}


LECTURAS_DE_LA_RUTA = (
    (permisos, "alcance_de"), (permisos, "periodos_visibles"),
    (permisos, "secciones_visibles_en_periodos"), (resultados, "filas_del_tablero"),
    (evolucion, "profesores_por_seccion"), (resultados, "carreras_por_codigo"), (resultados, "carreras_de_las_cargas"),
)


def test_la_consulta_corre_en_una_transaccion_de_solo_lectura_repeatable_read_y_no_escribe(quimica, monkeypatch):
    vistos = []

    def espiar(modulo, nombre):
        original = getattr(modulo, nombre)

        def espia(conexion, *args, **kwargs):
            vistos.append((nombre, *conexion.execute(
                "SELECT now(), current_setting('transaction_isolation'), current_setting('transaction_read_only')"
            ).fetchone()))
            return original(conexion, *args, **kwargs)
        monkeypatch.setattr(modulo, nombre, espia)

    for modulo, nombre in LECTURAS_DE_LA_RUTA:
        espiar(modulo, nombre)
    antes = quimica.conteos()
    # Una cuenta con alcance de curso llama a carreras_de_las_cargas y una de carrera, a carreras_por_codigo.
    por_cuenta = {}
    for correo in (QUIMICA, COORDINACION):
        vistos.clear()
        assert pedir(quimica, correo).status_code == 200
        por_cuenta[correo] = list(vistos)
    assert [v[0] for v in por_cuenta[QUIMICA]] == [
        "alcance_de", "periodos_visibles", "secciones_visibles_en_periodos",
        "carreras_de_las_cargas", "filas_del_tablero", "profesores_por_seccion"]
    assert [v[0] for v in por_cuenta[COORDINACION]] == [
        "alcance_de", "carreras_por_codigo", "periodos_visibles", "secciones_visibles_en_periodos",
        "filas_del_tablero", "profesores_por_seccion"]
    for lecturas in por_cuenta.values():
        # un solo now() en toda la consulta, o sea una sola transacción, y en ella REPEATABLE READ y solo lectura
        assert len({v[1] for v in lecturas}) == 1
        assert {(v[2], v[3]) for v in lecturas} == {("repeatable read", "on")}
    assert {nombre for lecturas in por_cuenta.values() for nombre, *_ in lecturas} == {n for _, n in LECTURAS_DE_LA_RUTA}
    assert quimica.conteos() == antes


def test_el_registro_deja_una_linea_warning_sin_nombres_ni_correos(quimica, caplog):
    # No sube el nivel de abet.api: con el nivel efectivo WARNING y sin manejador, una línea INFO no se emitiría
    # y la prueba debe verla tal como la vería el registro de Vercel (AD-179 de la spec 016).
    assert logging.getLogger("abet.api").getEffectiveLevel() == logging.WARNING
    assert pedir(quimica).status_code == 200
    lineas = [r for r in caplog.records if r.name == "abet.api" and "evento=consulta_tablero" in r.getMessage()]
    assert len(lineas) == 1 and lineas[0].levelno == logging.WARNING
    usuario = quimica.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", QUIMICA)
    mensaje = lineas[0].getMessage()
    assert mensaje == f"evento=consulta_tablero usuario_id={usuario} carrera=- filas=8"
    assert "@" not in mensaje and "Profesor" not in mensaje


def test_una_respuesta_413_o_un_422_no_dejan_la_linea_de_consulta(quimica, caplog, monkeypatch):
    from app.rutas import tablero
    caplog.set_level(logging.DEBUG, logger="abet.api")  # ve cualquier línea, de cualquier nivel
    monkeypatch.setattr(tablero, "TOPE_DE_BYTES", 1)  # spec 026 (AD-439): el tope es de bytes del cuerpo
    assert pedir(quimica).status_code == 413
    assert pedir(quimica, carrera="x").status_code == 422
    assert not [r for r in caplog.records if "consulta_tablero" in r.getMessage()]


@pytest.mark.parametrize("ruta", ["/api/resumen-curso/evolucion?asignatura=5643", "/api/resumen-carrera/competencias",
                                  "/api/resumen-carrera/competencias/evolucion?competencia=G4"])
def test_las_rutas_23_a_25_ya_no_existen(quimica, ruta):
    respuesta = quimica.sesion(QUIMICA).get(ruta)
    assert (respuesta.status_code, respuesta.json()) == (404, {"detail": "La ruta no existe."})


# secciones_visibles_en_periodos() de app/permisos.py (AD-250)

def _usuario(api, correo):
    return api.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", correo)


def test_secciones_visibles_en_periodos_une_las_de_cada_periodo_en_orden(quimica):
    with psycopg.connect(quimica.base.conexion, autocommit=True) as conexion:
        usuario = _usuario(quimica, QUIMICA)
        periodos = permisos.periodos_visibles(conexion, usuario)
        esperado = [(s.periodo, s.asignatura, s.numero) for periodo in sorted(periodos)
                    for s in permisos.secciones_visibles(conexion, usuario, periodo)]
        obtenido = permisos.secciones_visibles_en_periodos(conexion, usuario, periodos)
    assert [(s.periodo, s.asignatura, s.numero) for s in obtenido] == esperado
    assert len(esperado) == 9  # incluye la 704 de 2026-1, visible aunque sin carga y sin fila en el tablero
    assert all(s.seccion_id for s in obtenido) and {s.periodo for s in obtenido} == set(periodos)


def test_secciones_visibles_en_periodos_respeta_los_periodos_pedidos_y_el_alcance(quimica):
    with psycopg.connect(quimica.base.conexion, autocommit=True) as conexion:
        usuario = _usuario(quimica, QUIMICA)
        assert {s.periodo for s in permisos.secciones_visibles_en_periodos(conexion, usuario, ["2025-1"])} == {"2025-1"}
        assert permisos.secciones_visibles_en_periodos(conexion, usuario, []) == []
        assert permisos.secciones_visibles_en_periodos(conexion, usuario, ["2026-2"]) == []
        # un docente solo ve la que dicta, y una cuenta inactiva o inexistente no ve nada
        docente = _usuario(quimica, "docente701@example.invalid")
        vistas = permisos.secciones_visibles_en_periodos(conexion, docente, ["2025-1", "2025-2", "2026-1"])
        assert {(s.asignatura, s.numero) for s in vistas} == {("5643", "701")}
        assert permisos.secciones_visibles_en_periodos(conexion, 0, ["2026-1"]) == []
        conexion.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id = %s", (usuario,))
        assert permisos.secciones_visibles_en_periodos(conexion, usuario, ["2026-1"]) == []


# Alcance de varias carreras (AD-247 y AD-248): el filtro ?carrera=, el orden de las carreras y la primera por defecto

def test_una_coordinacion_de_dos_carreras_ve_las_en_orden_de_codigo_y_filtra_por_la_pedida(quimica):
    # Las filas de alcance entran en el orden inverso al del código, para que el orden de la respuesta no sea el del alta.
    quimica.dueno.execute("""
        INSERT INTO acceso.usuario_autorizado (correo, nombre, rol) VALUES ('dos.carreras@example.invalid', 'Coordinación Inventada', 'COORDINADOR')
    """)
    for codigo in ("IND", "AMB"):
        quimica.dueno.execute("""
            INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)
            SELECT u.usuario_id, c.carrera_id FROM acceso.usuario_autorizado u, abet.carrera c
            WHERE u.correo = 'dos.carreras@example.invalid' AND c.codigo = %s
        """, (codigo,))
    # Reescribir la fila de AMB la deja después de la de IND en el heap, y sin índices el plan recorre el heap, así que
    # sin ORDER BY codigo saldría IND primero (con el índice único de codigo saldría en orden de código por casualidad).
    [base_actual] = quimica.dueno.execute("SELECT current_database()").fetchone()
    quimica.dueno.execute(sql.SQL("ALTER DATABASE {} SET enable_indexscan = off").format(sql.Identifier(base_actual)))
    quimica.dueno.execute(sql.SQL("ALTER DATABASE {} SET enable_bitmapscan = off").format(sql.Identifier(base_actual)))
    quimica.dueno.execute("UPDATE abet.carrera SET nombre = nombre WHERE codigo = 'AMB'")
    assert quimica.dueno.execute("SELECT codigo FROM abet.carrera WHERE codigo IN ('AMB', 'IND') ORDER BY ctid").fetchall() == [
        ("IND",), ("AMB",)]
    oraculo(quimica, "2026-2", "450002")
    CARRERAS = [{"codigo": "AMB", "nombre": "Ingeniería Ambiental"}, {"codigo": "IND", "nombre": "Ingeniería Industrial"}]

    sin_pedir = pedir(quimica, "dos.carreras@example.invalid").json()
    assert sin_pedir["carreras"] == CARRERAS
    assert sin_pedir["carrera"] == CARRERAS[0]
    assert sin_pedir["filas"] and {f["carrera"] for f in sin_pedir["filas"]} == {"AMB"}
    assert {s["asignatura"] for s in sin_pedir["secciones"]} == {"450002"}

    industrial = pedir(quimica, "dos.carreras@example.invalid", carrera="IND").json()
    assert industrial["carreras"] == CARRERAS
    assert industrial["carrera"] == CARRERAS[1]
    assert industrial["filas"] and {f["carrera"] for f in industrial["filas"]} == {"IND"}
    assert {s["asignatura"] for s in industrial["secciones"]} == {"5643"}
    assert {(s["periodo"], s["numero"]) for s in industrial["secciones"]} >= {("2025-1", "701"), ("2026-1", "702")}
    assert not [f for f in industrial["filas"] if f["carrera"] == "AMB"]
