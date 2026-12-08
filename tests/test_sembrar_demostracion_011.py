"""Escenarios de US-108 de la spec 011."""

from __future__ import annotations

import shutil
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psycopg
import pytest
from psycopg import sql as consultas

from abet_carga.carga import Configuracion, Resultado, cargar

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "db" / "datos"
PLATAFORMA = RAIZ / "db" / "plataforma" / "neon"
MAESTRAS = RAIZ / "tests" / "datos_inventados" / "maestras_011"
REGLAS = "R-2026-BORRADOR"
LIBRE = "Rango de códigos de la demostración libre."
APLICAR = ["--aplicar"]


@pytest.fixture
def siembra():
    from db.herramientas import sembrar_demostracion

    return sembrar_demostracion


@pytest.fixture
def destino(base_desechable, siembra, monkeypatch, tmp_path):
    def sql(base, *opciones):
        return base_desechable._psql(base.nombre, "-At", *opciones)

    with base_desechable.abierta(despues=(DATOS / "varias_secciones_2026_2_inventado.sql",)) as base:
        sql(base, "-v", "aplicar=1", "-f", str(DATOS / "alcance_coordinacion_ambiental.sql"))
        sql(base, "-f", str(DATOS / "quimica_2026_1_inventado.sql"))
        monkeypatch.setenv("DESCRIPCION_INSTRUMENTO", "Portafolio inventado de Química General.")
        sql(base, "-v", "aplicar=1", "-f", str(DATOS / "plan_quimica_2026_1.sql"))
        with psycopg.connect(base.conexion, autocommit=True) as conexion:
            info = conexion.info
            for clave, valor in (("PGHOST", info.host), ("PGPORT", str(info.port)),
                                  ("PGUSER", info.user), ("PGDATABASE", info.dbname)):
                monkeypatch.setenv(clave, valor)
            if not info.host.startswith("/"):
                # El servicio de CI es desechable y usa TCP. La fixture ya comprobó el destino.
                monkeypatch.setattr(siembra, "_es_desechable", lambda _: True)
            argumentos = ["--rama", "demo", "--base-del-ensayo", f"{info.host}/{info.dbname}",
                          "--respaldo-en", str(tmp_path / "respaldos"), "--rol-lectura", info.user]
            yield conexion, argumentos, lambda *opciones: sql(base, *opciones)


def _estado(conexion):
    tablas = ("periodo", "catalogo_vigencia", "plan_medicion", "seccion", "estudiante",
              "archivo_origen", "carga", "carga_columna", "carga_fila", "medicion", "rechazo_fila")
    nombres = [f"abet.{tabla}" for tabla in tablas]
    nombres += ["acceso.usuario_autorizado", "acceso.docente_seccion", "acceso.coordinacion_alcance"]
    filas = [conexion.execute(f"SELECT to_jsonb(t) FROM {tabla} t ORDER BY to_jsonb(t)").fetchall()
             for tabla in nombres]
    secuencias = conexion.execute("""
        SELECT schemaname, sequencename, last_value FROM pg_sequences
        WHERE schemaname IN ('abet', 'acceso') ORDER BY 1, 2
    """).fetchall()
    return filas, secuencias


def _cargas(conexion):
    return conexion.execute("""
        SELECT pe.codigo, a.codigo, s.numero, c.estado
        FROM abet.carga c JOIN abet.seccion s USING (seccion_id)
        JOIN abet.periodo pe USING (periodo_id) JOIN abet.asignatura a USING (asignatura_id)
        ORDER BY 1, 2, 3
    """).fetchall()


def _carga_ajena(conexion, periodo, asignatura, seccion, pis, codigo="99000001"):
    seccion_id, usuario = conexion.execute("""
        SELECT s.seccion_id, d.usuario_id
        FROM abet.seccion s JOIN abet.periodo pe USING (periodo_id)
        JOIN abet.asignatura a USING (asignatura_id)
        JOIN acceso.docente_seccion d USING (seccion_id)
        JOIN acceso.usuario_autorizado u USING (usuario_id)
        WHERE pe.codigo = %s AND a.codigo = %s AND s.numero = %s AND u.rol = 'PROFESOR'
    """, (periodo, asignatura, seccion)).fetchone()
    nombre = f"gc_SINTETICO_{periodo.replace('-', '')}_{asignatura}_{seccion}_fullgc_2026-06-01-00-00-00.csv"
    pis = (pis,) if isinstance(pis, str) else tuple(pis)
    # Una columna por PI del plan; una carga con menos PI queda RECHAZADA por PI_DEL_PLAN_AUSENTE.
    columnas = ",".join(f"ABET SO{pi} [Total Pts: 4 Score] |900005{numero}" for numero, pi in enumerate(pis, 1))
    export = f"Username,{columnas}\n{codigo},{','.join('3' for _ in pis)}\n".encode()
    resultado = cargar(conexion, export, nombre_archivo=nombre, seccion_id=seccion_id, usuario_id=usuario,
                       configuracion=Configuracion(REGLAS, guardia_datos_inventados=True))
    assert resultado.resultado is Resultado.PUBLICADA
    return seccion_id


def _sin_conexion(*args, **kwargs):
    pytest.fail("La siembra intentó conectarse antes de la negativa")


def _exito(siembra, argumentos):
    codigo, lineas = siembra.principal([*argumentos, *APLICAR])
    assert codigo == 0, "\n".join(lineas)
    return lineas


@pytest.mark.base
def test_en_seco_no_escribe_ni_ensaya_2026_1(siembra, destino):
    """Sin --aplicar la siembra de la demostración no escribe y no toca 5643 en 2026-1."""
    conexion, argumentos, _ = destino
    antes = _estado(conexion)
    codigo, lineas = siembra.principal(argumentos)
    assert codigo == 0, lineas
    informe = "\n".join(lineas)
    assert "Respaldo" in informe and "HUELLA DE AMBIENTAL" in informe and LIBRE in lineas
    assert "Histórico de Química en 2025-1 y 2025-2 en seco. Escribiría 16 filas nuevas" in informe
    assert "Semilla de Ambiental en 2024-2 y 2026-2 en seco. Escribiría" in informe
    assert [linea.split(".")[0] for linea in lineas if linea.startswith("Ensayo de ")] == [
        "Ensayo de 450002 en 2024-2", "Ensayo de 5643 en 2025-1", "Ensayo de 5643 en 2025-2",
        "Ensayo de 450002 en 2026-2", "Ensayo de 6511 en 2026-2", "Ensayo de 5674 en 2026-2",
    ]
    assert lineas[-1] == "Siembra terminada en seco. No se guardó nada."
    assert _estado(conexion) == antes


def test_principal_exige_confirmacion_antes_de_conectar(siembra, monkeypatch, tmp_path):
    """La rama principal pide --confirmo-principal y termina antes de conectarse."""
    monkeypatch.setattr(psycopg, "connect", _sin_conexion)
    codigo, lineas = siembra.principal(["--rama", "principal", *APLICAR, "--respaldo-en", str(tmp_path / "respaldo")])
    assert codigo == 2
    assert lineas == ["La rama principal pide también --confirmo-principal. No se conectó ni escribió nada."]
    assert not list(tmp_path.iterdir())


def test_principal_no_acepta_la_confirmacion_abreviada(siembra, monkeypatch):
    """Una abreviatura de --confirmo-principal no confirma la rama principal."""
    monkeypatch.setattr(psycopg, "connect", _sin_conexion)
    with pytest.raises(SystemExit) as salida:
        siembra.principal(["--rama", "principal", "--confirmo", *APLICAR])
    assert salida.value.code == 2


def test_una_carga_de_la_demostracion_sin_publicar_detiene_la_siembra(siembra):
    """Una carga con la huella de un manifiesto que no quedó PUBLICADA detiene la siembra y no pasa por ajena."""
    huella = "a" * 64
    preparado = SimpleNamespace(manifiesto=SimpleNamespace(periodo="2026-2", asignatura="450002"),
                                huellas={"413": huella})
    fila = ("2026-2", "450002", "413", "SINTETICO_20262_450002_413", huella, "RECHAZADA", "BLACKBOARD_EXPORT", 7)
    conexion = SimpleNamespace(execute=lambda *argumentos: [fila])
    lineas: list[str] = []
    with pytest.raises(siembra.ensayo.Rechazo) as rechazo:
        siembra._comprobar_cargas(conexion, [preparado], lineas)
    assert rechazo.value.lineas == [
        "La carga de la demostración de 450002 en 2026-2, sección 413, quedó RECHAZADA con fuente BLACKBOARD_EXPORT."
        " Se detiene la siembra para revisarla."]
    assert not any("no son de la demostración" in linea for linea in lineas)

@pytest.mark.base
def test_la_marca_de_produccion_impide_aplicar_como_demo(siembra, destino, tmp_path):
    """La marca de producción impide saltarse la confirmación con --rama demo."""
    conexion, argumentos, _ = destino
    conexion.execute(consultas.SQL("COMMENT ON DATABASE {} IS 'abet.entorno=production'").format(
        consultas.Identifier(conexion.info.dbname),
    ))
    antes = _estado(conexion)
    codigo, lineas = siembra.principal([*argumentos, *APLICAR])
    assert codigo == 2
    assert any("marcada como producción" in linea for linea in lineas)
    assert _estado(conexion) == antes
    assert not (tmp_path / "respaldos").exists()


@pytest.mark.base
def test_una_base_sin_marca_que_no_es_desechable_detiene_la_siembra(siembra, destino, monkeypatch, tmp_path):
    """Sin la marca abet.entorno, solo el clúster desechable recibe la siembra."""
    conexion, argumentos, _ = destino
    monkeypatch.setattr(siembra, "_es_desechable", lambda conexion: False)
    antes = _estado(conexion)
    codigo, lineas = siembra.principal([*argumentos, *APLICAR])
    assert codigo == 2
    assert any("no lleva la marca abet.entorno" in linea for linea in lineas)
    assert _estado(conexion) == antes
    assert not (tmp_path / "respaldos").exists()


@pytest.mark.base
def test_la_marca_preview_permite_la_siembra_fuera_del_cluster_desechable(siembra, destino, monkeypatch):
    """Con la marca abet.entorno=preview, la siembra en seco sigue aunque la base no sea el clúster desechable."""
    conexion, argumentos, _ = destino
    conexion.execute(consultas.SQL("COMMENT ON DATABASE {} IS 'abet.entorno=preview'").format(
        consultas.Identifier(conexion.info.dbname),
    ))
    monkeypatch.setattr(siembra, "_es_desechable", lambda conexion: False)
    codigo, lineas = siembra.principal(argumentos)
    assert codigo == 0, lineas
    assert lineas[-1] == "Siembra terminada en seco. No se guardó nada."

@pytest.mark.base
def test_comprueba_una_vez_el_rango_de_todos_los_manifiestos(siembra, destino):
    """La siembra comprueba el rango de códigos una sola vez antes de la primera carga."""
    conexion, argumentos, _ = destino
    lineas = _exito(siembra, argumentos)
    assert lineas[0] == "Respaldo previo comprobado."
    assert any("HUELLA DE AMBIENTAL|" in linea for linea in lineas[1:lineas.index(LIBRE)])
    assert lineas.count(LIBRE) == 1
    assert lineas.index(LIBRE) < next(i for i, linea in enumerate(lineas) if "Histórico de Química" in linea)
    assert conexion.execute("""
        SELECT count(DISTINCT m.estudiante_id), count(DISTINCT s.periodo_id)
        FROM abet.estudiante e JOIN abet.medicion m USING (estudiante_id)
        JOIN abet.carga c USING (carga_id) JOIN abet.seccion s USING (seccion_id)
        WHERE e.codigo = '99500010' AND c.estado = 'PUBLICADA'
    """).fetchone() == (1, 2)
    assert not any(periodo == "2026-1" for periodo, *_ in _cargas(conexion))


@pytest.mark.base
@pytest.mark.parametrize("con_medicion", [False, True], ids=["sin-mediciones", "con-huella-ajena"])
def test_rango_ocupado_deja_la_base_igual(siembra, destino, con_medicion):
    """Un estudiante del rango en la base detiene la siembra antes de escribir."""
    conexion, argumentos, _ = destino
    if con_medicion:
        _carga_ajena(conexion, "2026-2", "450002", "410", ("5.1", "5.2", "5.3"), codigo="99500001")
    else:
        conexion.execute("INSERT INTO abet.estudiante (codigo) VALUES ('99500001')")
    antes = _estado(conexion)
    codigo, lineas = siembra.principal([*argumentos, *APLICAR])
    assert codigo == 1
    assert "El rango de códigos de la demostración ya está en uso." in lineas
    assert "99500001" not in "\n".join(lineas)
    assert _estado(conexion) == antes


@pytest.mark.base
def test_export_fuera_del_rango_se_rechaza_antes_de_conectar(siembra, destino, monkeypatch, tmp_path):
    """Un export con un código fuera del rango detiene la siembra antes de conectarse."""
    conexion, argumentos, _ = destino
    maestras = tmp_path / "maestras"
    shutil.copytree(MAESTRAS, maestras)
    ruta = maestras / "2025-1_5643.csv"
    ruta.write_text(ruta.read_text(encoding="utf-8").replace("99500001", "99000001"), encoding="utf-8")
    antes = _estado(conexion)
    monkeypatch.setattr(psycopg, "connect", _sin_conexion)
    codigo, lineas = siembra.principal([*argumentos, *APLICAR, "--maestras", str(maestras)])
    assert codigo == 1
    informe = "\n".join(lineas)
    assert "Un export de la demostración trae códigos fuera del rango 99500000 a 99599999." in informe
    assert "2025-1" in informe and "5643" in informe and "701" in informe and "99000001" not in informe
    assert _estado(conexion) == antes
    assert not (tmp_path / "respaldos").exists()


@pytest.mark.base
def test_carga_en_seccion_sin_prefijo_detiene_la_siembra(siembra, destino):
    """La siembra se detiene ante cargas de secciones sin el prefijo SINTETICO_."""
    conexion, argumentos, sql = destino
    sql("-v", "aplicar=1", "-f", str(DATOS / "historico_quimica_inventado.sql"))
    seccion = _carga_ajena(conexion, "2025-1", "5643", "701", "6.1")
    conexion.execute("UPDATE abet.seccion SET curso_blackboard = 'PRUEBA_20251_5643_701' WHERE seccion_id = %s",
                     (seccion,))
    antes = _estado(conexion)
    codigo, lineas = siembra.principal([*argumentos, *APLICAR])
    assert codigo == 1
    assert any("2025-1" in linea and "5643" in linea and "SINTETICO_" in linea for linea in lineas)
    assert _estado(conexion) == antes


@pytest.mark.base
def test_omite_el_curso_con_cargas_ajenas_y_sigue_con_los_demas(siembra, destino):
    """La siembra informa y omite una asignatura con cargas que no son de la demostración."""
    conexion, argumentos, _ = destino
    _carga_ajena(conexion, "2026-2", "450002", "410", ("5.1", "5.2", "5.3"))
    lineas = _exito(siembra, argumentos)
    assert "450002 en 2026-2 ya tiene cargas que no son de la demostración. Se omite su ensayo." in lineas
    cargas = _cargas(conexion)
    assert ("2026-2", "450002", "413", "PUBLICADA") not in cargas
    assert ("2026-2", "450002", "410", "PUBLICADA") in cargas
    assert {(periodo, curso) for periodo, curso, _, estado in cargas if estado == "PUBLICADA"} == {
        ("2024-2", "450002"), ("2025-1", "5643"), ("2025-2", "5643"),
        ("2026-2", "450002"), ("2026-2", "6511"), ("2026-2", "5674"),
    }


@pytest.mark.base
def test_segunda_corrida_informa_cada_export_ya_cargado(siembra, destino):
    """Una segunda corrida de la siembra no sube nada."""
    conexion, argumentos, _ = destino
    _exito(siembra, argumentos)
    antes = _cargas(conexion)
    lineas = _exito(siembra, argumentos)
    assert lineas.count(LIBRE) == 1
    assert sum("ya cargado por su huella" in linea for linea in lineas) == len(antes) == 9
    assert sum("0 filas nuevas" in linea for linea in lineas) == 2
    assert _cargas(conexion) == antes


@pytest.mark.base
def test_reanuda_un_ensayo_solo_con_los_exports_pendientes(siembra, destino, monkeypatch):
    """Una segunda corrida de la siembra no vuelve a subir un export ya publicado."""
    conexion, argumentos, _ = destino
    subir = siembra.ensayo.subir

    def interrumpir(conexion, manifiesto, configuracion, carpeta_r17):
        if manifiesto.periodo == "2025-1":
            subir(conexion, replace(manifiesto, exports=manifiesto.exports[:1]), configuracion, carpeta_r17)
            raise siembra.ensayo.Rechazo("Interrupción de prueba.")
        return subir(conexion, manifiesto, configuracion, carpeta_r17)

    with monkeypatch.context() as parche:
        parche.setattr(siembra.ensayo, "subir", interrumpir)
        codigo, _ = siembra.principal([*argumentos, *APLICAR])
    assert codigo == 1
    antes = _cargas(conexion)
    assert ("2025-1", "5643", "701", "PUBLICADA") in antes
    assert ("2025-1", "5643", "702", "PUBLICADA") not in antes
    lineas = _exito(siembra, argumentos)
    assert "5643 en 2025-1, sección 701. Export ya cargado por su huella." in lineas
    assert "Ensayo de 5643 en 2025-1. 1 export con 5 filas de datos." in lineas
    assert len(_cargas(conexion)) == 9


@pytest.mark.base
def test_controles_en_cero_y_catalogo_igual(siembra, destino):
    """Las consultas de control no dan filas después de la siembra."""
    _, argumentos, sql = destino
    antes = sql("-f", str(PLATAFORMA / "huella_ambiental.sql")).splitlines()[:6]
    lineas = _exito(siembra, argumentos)
    assert any("devuelven 0 filas" in linea for linea in lineas)
    assert "devuelven 0 filas" in sql("-f", str(PLATAFORMA / "controles_neon.sql"))
    assert sql("-f", str(PLATAFORMA / "huella_ambiental.sql")).splitlines()[:6] == antes


@pytest.mark.base
def test_un_respaldo_fallido_detiene_la_siembra(siembra, destino, monkeypatch):
    """Un respaldo fallido detiene la siembra antes de modificar la base."""
    conexion, argumentos, _ = destino
    antes = _estado(conexion)
    monkeypatch.setenv("PG_DUMP", "/nonexistent/abet_sin_pg_dump")
    codigo, lineas = siembra.principal([*argumentos, *APLICAR])
    assert codigo != 0
    assert any("respaldo" in linea.lower() and "detuvo" in linea for linea in lineas)
    assert not any("HUELLA DE AMBIENTAL" in linea or LIBRE == linea for linea in lineas)
    assert _estado(conexion) == antes
