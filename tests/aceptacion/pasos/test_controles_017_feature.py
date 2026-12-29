"""Pasos de controles_y_privacidad.feature (spec 017, T022 y T041, US-155, SC-031 y SC-033).

Los seis escenarios corren con pytest-bdd. Los cinco de Q23 arman una base desechable propia del clúster de
tests/cluster_desechable.py, nunca localhost:5432 ni Neon, con la carga PUBLICADA de la 410 de 450002. Los de la
detección escriben en una transacción que se deshace, como el caso de db/pruebas/pruebas.sql, y ejecutan la consulta Q23
tal como la guarda db/pruebas/pruebas.sql, que además se compara con la copia de controles_neon.sql. Ningún mensaje de
falla repite una causa o una acción, y los datos son inventados.
"""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import psycopg
from abet_carga.carga import Configuracion, Resultado, cargar
from pytest_bdd import given, scenario, then, when

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/017-clasificacion-y-sintesis/aceptacion/controles_y_privacidad.feature"
PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
D410 = "docente410@example.invalid"
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
COLUMNAS_DE_Q23 = ["tabla", "carga_id", "pi_id"]
CHECK_BORRADOR = "ck_mejora_borrador_pi_categorias"
CHECK_DECLARACION = "ck_mejora_declaracion_pi_categorias"
CHECK_CLASIFICACION = "ck_mejora_declaracion_pi_clasificacion"


@scenario(FEATURE, "Q23 da cero filas con la base sembrada")
def test_q23_da_cero_filas() -> None:
    """US-155, SC-031."""


@scenario(FEATURE, "Q23 detecta una categoría fuera del catálogo sin mostrar el texto")
def test_q23_categoria_ajena() -> None:
    """US-155, SC-031."""


@scenario(FEATURE, "Q23 detecta una declaración con una sola lista llena")
def test_q23_una_sola_lista() -> None:
    """US-155, SC-031."""


@scenario(FEATURE, "Q23 detecta listas repetidas o fuera de orden en las dos tablas")
def test_q23_repetidas_o_desordenadas() -> None:
    """US-155, SC-031."""


@scenario(FEATURE, "Neon corre los mismos controles solo si V1_17 está aplicada")
def test_neon_con_guardia_de_v1_17() -> None:
    """US-155, SC-031."""


@scenario(FEATURE, "Los archivos de la 017 usan solo datos inventados")
def test_datos_inventados() -> None:
    """SC-033."""


# Ayudas

def _q23_de_pruebas_sql() -> str:
    """La consulta Q23 de la lista control_cero de db/pruebas/pruebas.sql."""
    coincidencia = re.search(r"\('Q23', '[^']*', \$q\$(.*?)\$q\$\)", PRUEBAS_SQL.read_text(encoding="utf-8"), flags=re.S)
    assert coincidencia is not None, "db/pruebas/pruebas.sql no trae Q23 en control_cero"
    return coincidencia.group(1).strip()


def _q23_de_neon() -> str:
    coincidencia = re.search(r"\\echo 'Q23\.[^\n]*\n(.*?);\n\\set q23 :ROW_COUNT", CONTROLES.read_text(encoding="utf-8"),
                             flags=re.S)
    assert coincidencia is not None, "db/plataforma/neon/controles_neon.sql no trae Q23"
    return coincidencia.group(1).strip()


def _normal(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip().rstrip(";")


def _con_carga(ctx: Escenario) -> None:
    """Base desechable con la carga PUBLICADA de la 410 de 450002, hecha con el rol de la aplicación."""
    ctx.crear_base("periodo")
    base = ctx.api.base
    archivo = A.CORRECTO
    with psycopg.connect(base.conexion, autocommit=True) as conexion:
        conexion.execute(f'SET ROLE "{base.rol_app}"')
        seccion_id = conexion.execute(
            "SELECT s.seccion_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
            " WHERE a.codigo = '450002' AND s.numero = '410'").fetchone()[0]
        usuario_id = conexion.execute("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s",
                                      (D410,)).fetchone()[0]
        resultado = cargar(conexion, ctx.de_inventados(archivo), nombre_archivo=archivo, seccion_id=seccion_id,
                           usuario_id=usuario_id, configuracion=Configuracion(conjunto_reglas="R-2026-BORRADOR"))
    assert resultado.resultado == Resultado.PUBLICADA
    ctx.carga_id = int(resultado.carga_id)


def _transaccion(ctx: Escenario) -> psycopg.Connection:
    """Conexión del dueño con una transacción abierta que se deshace al terminar el escenario."""
    conexion = psycopg.connect(ctx.api.base.conexion)
    ctx.pila.callback(conexion.close)
    ctx.pila.callback(conexion.rollback)
    ctx.extras["tx"] = conexion
    return conexion


def _pi_id(conexion: psycopg.Connection, carga_id: int, pi: str) -> int:
    return int(conexion.execute("SELECT pi_id FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = %s",
                                (carga_id, pi)).fetchone()[0])


def _quitar(conexion: psycopg.Connection, tabla: str, *restricciones: str) -> None:
    for restriccion in restricciones:
        conexion.execute(f"ALTER TABLE abet.{tabla} DROP CONSTRAINT {restriccion}")


def _cabeceras(conexion: psycopg.Connection, carga_id: int) -> int:
    """Cabecera de borrador y de declaración de la carga. Devuelve el declaracion_id."""
    usuario_id = conexion.execute("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", (D410,)).fetchone()[0]
    conexion.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)",
                     (carga_id, usuario_id))
    return int(conexion.execute("INSERT INTO abet.mejora_declaracion (carga_id, version_borrador, declarada_por)"
                                " VALUES (%s, 1, %s) RETURNING declaracion_id", (carga_id, usuario_id)).fetchone()[0])


def _borrador_pi(conexion: psycopg.Connection, carga_id: int, pi: str, causa: str, accion: str) -> None:
    conexion.execute("INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion, categorias_causa,"
                     " categorias_accion) VALUES (%s, %s, 'Causa de prueba.', 'Acción de prueba.',"
                     " CAST(%s AS text[]), CAST(%s AS text[]))", (carga_id, _pi_id(conexion, carga_id, pi), causa, accion))


def _declaracion_pi(conexion: psycopg.Connection, declaracion_id: int, carga_id: int, pi: str, causa: str,
                    accion: str) -> None:
    conexion.execute(
        "INSERT INTO abet.mejora_declaracion_pi (declaracion_id, pi_id, carga_id, tipo, causa, accion, logro_pct,"
        " meta_pct, semaforo, categorias_causa, categorias_accion) VALUES (%s, %s, %s, 'OPORTUNIDAD_MEJORA',"
        " 'Causa de prueba.', 'Acción de prueba.', 63.6, 80.0, 'ROJO', CAST(%s AS text[]), CAST(%s AS text[]))",
        (declaracion_id, _pi_id(conexion, carga_id, pi), carga_id, causa, accion))


def _correr_q23(conexion: psycopg.Connection) -> tuple[list[str], list[tuple[Any, ...]]]:
    cursor = conexion.execute(_q23_de_pruebas_sql())
    return [columna.name for columna in cursor.description], cursor.fetchall()


# Escenario 1

@given("que la base sembrada de pruebas tiene declaraciones clasificadas, declaraciones anteriores y borradores con una "
       "sola lista llena")
def _base_sembrada(ctx: Escenario) -> None:
    _con_carga(ctx)
    dueno = ctx.api.dueno
    C.declarar(dueno, ctx.carga_id, correo=D410)  # anterior, sin clasificar
    C.declarar(dueno, ctx.carga_id, correo=D410,  # vigente, clasificada
               categorias={"5.1": (["ALUMNOS"], ["CONTENIDO"]), "5.2": (["METODOLOGIA", "ALUMNOS"], ["ARTICULACION_CURRICULAR"]),
                           "5.3": (["CONTENIDO"], ["METODOLOGIA"])})
    # Borrador con una sola lista llena en el 5.2, un trabajo a medias que el borrador permite.
    dueno.execute("UPDATE abet.mejora_borrador_pi SET categorias_accion = '{}' WHERE pi_id = %s",
                  (_pi_id(dueno, ctx.carga_id, "5.2"),))
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion_pi WHERE categorias_causa = '{}'") > 0
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion_pi WHERE categorias_causa <> '{}'") > 0
    assert ctx.uno("SELECT count(*) FROM abet.mejora_borrador_pi WHERE categorias_causa <> '{}'"
                   " AND categorias_accion = '{}'") == 1


@when("db/pruebas/correr_pruebas.sh ejecuta Q23")
def _ejecutar_q23_de_pruebas(ctx: Escenario) -> None:
    # correr_pruebas.sh arma control_cero con esta consulta y exige 0 filas. Aquí se corre la misma sobre esta base.
    # El caso de Q23 en pruebas.sql, con sus cuatro escrituras malas, debe seguir ahí: el escenario de la CI de
    # test_base_neon_feature.py corre correr_pruebas.sh entero (revisión del 2026-12-09, OpenCode).
    pruebas = PRUEBAS_SQL.read_text(encoding="utf-8")
    assert "('Q23'," in pruebas
    assert "ok Q23 en 0 filas con la 410 clasificada" in pruebas, "pruebas.sql perdió el caso de Q23"
    assert _normal(_q23_de_pruebas_sql()) == _normal(_q23_de_neon()), "Q23 de pruebas.sql y de controles_neon.sql difieren"
    ctx.extras["columnas"], ctx.extras["filas"] = _correr_q23(ctx.api.dueno)


@then("Q23 devuelve cero filas")
def _cero_filas(ctx: Escenario) -> None:
    assert ctx.extras["filas"] == []


# Escenarios 2 a 4

@given("que un superusuario quita ck_mejora_borrador_pi_categorias dentro de la transacción y escribe categorias_causa "
       "{OTRA} en una fila de prueba")
def _borrador_con_categoria_ajena(ctx: Escenario) -> None:
    _con_carga(ctx)
    conexion = _transaccion(ctx)
    _quitar(conexion, "mejora_borrador_pi", CHECK_BORRADOR)
    conexion.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por)"
                     " SELECT %s, 1, usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", (ctx.carga_id, D410))
    _borrador_pi(conexion, ctx.carga_id, "5.1", "{OTRA}", "{}")
    ctx.extras["esperado"] = [("mejora_borrador_pi", ctx.carga_id, _pi_id(conexion, ctx.carga_id, "5.1"))]


@given("que un superusuario quita ck_mejora_declaracion_pi_clasificacion dentro de la transacción y escribe una fila con "
       "categorias_causa {ALUMNOS} y categorias_accion vacía")
def _declaracion_con_una_lista(ctx: Escenario) -> None:
    _con_carga(ctx)
    conexion = _transaccion(ctx)
    _quitar(conexion, "mejora_declaracion_pi", CHECK_CLASIFICACION)
    declaracion_id = _cabeceras(conexion, ctx.carga_id)
    _declaracion_pi(conexion, declaracion_id, ctx.carga_id, "5.1", "{ALUMNOS}", "{}")
    ctx.extras["esperado"] = [("mejora_declaracion_pi", declaracion_id, _pi_id(conexion, ctx.carga_id, "5.1"))]


@given("que un superusuario quita los CHECK de categorías dentro de la transacción y escribe {ALUMNOS,ALUMNOS} en el "
       "borrador y {METODOLOGIA,CONTENIDO} en la declaración")
def _listas_repetidas_o_desordenadas(ctx: Escenario) -> None:
    _con_carga(ctx)
    conexion = _transaccion(ctx)
    _quitar(conexion, "mejora_borrador_pi", CHECK_BORRADOR)
    _quitar(conexion, "mejora_declaracion_pi", CHECK_DECLARACION, CHECK_CLASIFICACION)
    declaracion_id = _cabeceras(conexion, ctx.carga_id)
    pi = _pi_id(conexion, ctx.carga_id, "5.1")
    _borrador_pi(conexion, ctx.carga_id, "5.1", "{ALUMNOS,ALUMNOS}", "{}")
    _declaracion_pi(conexion, declaracion_id, ctx.carga_id, "5.1", "{METODOLOGIA,CONTENIDO}", "{ALUMNOS}")
    ctx.extras["esperado"] = [("mejora_borrador_pi", ctx.carga_id, pi), ("mejora_declaracion_pi", declaracion_id, pi)]


@when("se ejecuta Q23")
def _ejecutar_q23(ctx: Escenario) -> None:
    ctx.extras["columnas"], ctx.extras["filas"] = _correr_q23(ctx.extras["tx"])


@then("devuelve la carga y el PI de esa fila")
def _devuelve_carga_y_pi(ctx: Escenario) -> None:
    assert ctx.extras["filas"] == ctx.extras["esperado"]


@then("no devuelve la causa ni la acción")
def _sin_texto(ctx: Escenario) -> None:
    assert ctx.extras["columnas"] == COLUMNAS_DE_Q23
    assert not any("Causa de prueba" in str(valor) or "Acción de prueba" in str(valor)
                   for fila in ctx.extras["filas"] for valor in fila)


@then("devuelve la declaración y el PI de esa fila sin el texto")
def _devuelve_declaracion_y_pi(ctx: Escenario) -> None:
    assert ctx.extras["filas"] == ctx.extras["esperado"]
    _sin_texto(ctx)


@then("devuelve una fila por cada una de las dos escrituras")
def _una_fila_por_escritura(ctx: Escenario) -> None:
    assert len(ctx.extras["filas"]) == 2
    assert sorted(ctx.extras["filas"]) == sorted(ctx.extras["esperado"])
    _sin_texto(ctx)


# Escenario 5

@given("que db/plataforma/neon/controles_neon.sql trae Q23 con su guardia de V1_17")
def _neon_trae_q23_con_guardia(ctx: Escenario) -> None:
    texto = CONTROLES.read_text(encoding="utf-8")
    assert _normal(_q23_de_neon()) == _normal(_q23_de_pruebas_sql())
    guardia = re.search(r"to_regproc\w*\('abet\.categorias_canonicas[^\n]*\\gset\n\\if :con_v1_17\n(.*?)\\else\n(.*?)\\endif",
                        texto, flags=re.S)
    assert guardia is not None, "Q23 no está dentro de la guardia de V1_17"
    assert "Q23." in guardia.group(1) and "\\set q23 :ROW_COUNT" in guardia.group(1)
    assert "\\set q23 0" in guardia.group(2) and "Q23." not in guardia.group(2)


@when("se ejecuta en una base con V1_17 y en una base de V1_16")
def _ejecutar_neon(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    psql = ctx.plantillas.base_desechable._psql
    ctx.extras["con_v1_17"] = psql(ctx.api.base.nombre, "-f", str(CONTROLES)).splitlines()
    anterior = ctx.pila.enter_context(ctx.plantillas.base_desechable.abierta(hasta=(1, 16)))
    ctx.extras["con_v1_16"] = psql(anterior.nombre, "-f", str(CONTROLES)).splitlines()


@then("en la primera Q23 entra en la condición de controles en cero y en la segunda se omite sin error")
def _neon_con_y_sin_q23(ctx: Escenario) -> None:
    con, sin = ctx.extras["con_v1_17"], ctx.extras["con_v1_16"]
    assert any(linea.startswith("Q23.") for linea in con)
    # La base de «con V1_17» trae también V1_18 desde la spec 018, así que su cierre nombra hasta Q24.
    assert "RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q30 devuelven 0 filas." in con
    # La segunda corrida llegó a su RESULTADO sin error de psql, con el aviso en lugar de la consulta.
    assert not any(linea.startswith("Q23.") for linea in sin)
    assert "Q23 espera a V1_17 (spec 017), que esta base todavía no tiene." in sin
    assert "RESULTADO: Q01 a Q14 y Q16 a Q21 devuelven 0 filas." in sin


# Escenario 6

@given("que la carpeta specs/017-clasificacion-y-sintesis y los archivos de prueba de la 017 existen")
def _archivos_de_la_017(ctx: Escenario) -> None:
    barrido = _barrido()
    archivos = barrido._archivos() + [Path(__file__).resolve()]
    assert len(archivos) > 10 and all(archivo.exists() for archivo in archivos)
    ctx.extras["archivos"] = archivos


def _barrido() -> Any:
    ruta = RAIZ / "tests" / "test_barrido_017.py"
    especificacion = importlib.util.spec_from_file_location("barrido_017_de_los_pasos", ruta)
    assert especificacion is not None and especificacion.loader is not None
    modulo = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(modulo)
    return modulo


@when("la prueba busca códigos de 8 dígitos fuera del rango 99000001 a 99000099, correos fuera de example.invalid y "
      "ejemplo.test, y los textos de la hoja de las notas de origen que el preflight vigila con HUELLAS_CORREOS_PROHIBIDOS")
def _barrer(ctx: Escenario) -> None:
    barrido = _barrido()
    ctx.extras["hallazgos"] = {archivo.name: barrido.hallazgos(archivo.read_text(encoding="utf-8"))
                               for archivo in ctx.extras["archivos"] if archivo.name != "test_barrido_017.py"}
    # Con huellas puestas, preflight.sh compara el SHA-256 de cada correo con ellas; sin ellas avisa y no falla.
    entorno = {**os.environ}
    ctx.extras["preflight"] = subprocess.run(["bash", "scripts/preflight.sh"], cwd=RAIZ, env=entorno, check=False,
                                             capture_output=True, text=True, timeout=300)


@then("no encuentra ninguno")
def _ninguno(ctx: Escenario) -> None:
    assert {nombre: h for nombre, h in ctx.extras["hallazgos"].items() if h} == {}


@then("bash scripts/preflight.sh pasa")
def _preflight_pasa(ctx: Escenario) -> None:
    corrida = ctx.extras["preflight"]
    assert corrida.returncode == 0, corrida.stdout[-1500:] + corrida.stderr[-500:]
