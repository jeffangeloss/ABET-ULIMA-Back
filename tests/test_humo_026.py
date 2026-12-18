"""Pruebas del humo del tablero por rol de la spec 026 (T815 de specs/026-tablero-por-rol/tasks.md).

scripts/api_local.sh --humo-026 prepara la base del humo del tablero de hoy (la demostración 011, Química General en 2026-1 y los
datos de 2026-2 con las cargas de Ambiental) y corre al final db/datos/humo_026_inventado.sql, que suma las cuentas de las cuatro
vistas de la ruta 28. Aquí se prueba la siembra sobre una base desechable de tests/conftest.py que no es la del guion: en lugar de la
demostración 011 publica con tests/cargas_de_prueba.py solo las cargas de 5643 en 2026-1 y las de 2026-2 (450002/413 solo con el PI 5.1),
sin las de 2024-2, 2025-1 y 2025-2 que el guion también publica, así que lo que recibe cada cuenta de GET /api/tablero con la API real se
comprueba en 2026-1 y 2026-2. Se prueba también el
modo de api_local.sh, sin levantar la API. Cada prueba cubre lo que debe pasar y lo que no debe pasar (AGENTS.md, regla 8). Lo esperado
está escrito a mano desde la cabecera de la siembra, y no sale de la siembra ni de la ruta.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import psycopg.conninfo
import psycopg.sql
import pytest

from app import permisos

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "db" / "datos"
SEMILLA = DATOS / "humo_026_inventado.sql"
API_LOCAL = RAIZ / "scripts" / "api_local.sh"
RUTA = "/api/tablero"


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")

PROFESOR = "profesor.tablero026@example.invalid"
VARIOS = "coordinador.quimica@example.invalid"
UNO = "coordinacion.uno026@example.invalid"
CARRERA = "coordinacion.carrera026@example.invalid"
CUENTAS_NUEVAS = [PROFESOR, UNO, CARRERA]
USUARIOS_SIEMPRE = ["docente410@example.invalid", "docente.varias@example.invalid", "coordinacion@example.invalid",
                    "docente701@example.invalid", "docente702@example.invalid", "docente703@example.invalid", VARIOS]
SETECIENTOS = {"701": "Profesor Inventado Setecientos Uno", "702": "Profesor Inventado Setecientos Dos",
               "703": "Profesor Inventado Setecientos Tres"}
LENGUAJE = "Profesor Inventado Lenguaje Cuatrocientos Uno"
PROYECTOS = "Profesor Inventado Proyectos Cuatrocientos Uno"
TRECE = "Profesor Inventado Cuatrocientos Trece"
# Alumnos inventados de 99700000 en adelante y sus niveles por sección de 5643 en 2026-1, del PI 6.1: de 5 alumnos logran el nivel 3 o 4 tres en
# la 701, cuatro en la 702 y uno de los cuatro calificados en la 703.
NIVELES_5643 = {"701": (4, 3, 2, 1, 3), "702": (4, 4, 3, 3, 2), "703": (2, 2, 2, 3, None)}


@pytest.fixture(scope="module")
def base(base_desechable: ModuleType) -> Iterator[Any]:
    """Base de la demostración 011 con las cargas PUBLICADA del humo del tablero y la siembra 026."""
    with base_desechable.abierta(despues=(A.VARIAS,)) as plantilla:
        with pytest.MonkeyPatch.context() as entorno:
            entorno.setenv("DESCRIPCION_INSTRUMENTO", "Portafolio inventado de Química General.")
            for nombre, opciones in (("quimica_2026_1_inventado.sql", ()), ("plan_quimica_2026_1.sql", ("-v", "aplicar=1")),
                                     ("historico_quimica_inventado.sql", ("-v", "aplicar=1")),
                                     ("competencias_ambiental_inventado.sql", ("-v", "aplicar=1"))):
                base_desechable._psql(plantilla.nombre, *opciones, "-f", str(DATOS / nombre))
        desde = 99700000
        with psycopg.connect(plantilla.conexion, autocommit=True) as dueno:
            for numero, niveles in NIVELES_5643.items():
                filas = [C.Fila(2 + i, str(desde + i), (nivel,)) for i, nivel in enumerate(niveles)]
                desde += len(filas)
                C.publicar(dueno, asignatura="5643", numero=numero, pis=("6.1",), filas=filas, periodo="2026-1", carrera="IND",
                           nombre_archivo=f"humo_026_5643_{numero}.xlsx", subida_por=f"docente{numero}@example.invalid")
            for asignatura, numero, pis, correo in (("450002", "413", ("5.1",), "docente413@example.invalid"),
                                                    ("5674", "401", ("5.1", "5.2"), "docente.proyectos401@example.invalid"),
                                                    ("6511", "401", ("3.1", "5.1"), "docente.lenguaje401@example.invalid")):
                filas = [C.Fila(2 + i, str(desde + i), tuple(3 for _ in pis)) for i in range(2)]
                desde += 2
                C.publicar(dueno, asignatura=asignatura, numero=numero, pis=pis, filas=filas,
                           nombre_archivo=f"humo_026_{asignatura}_{numero}.xlsx", subida_por=correo)
        base_desechable._psql(plantilla.nombre, "-f", str(SEMILLA))
        yield plantilla


@pytest.fixture(scope="module")
def api(base: Any) -> Iterator[Any]:
    with ExitStack() as pila, psycopg.connect(base.conexion, autocommit=True) as dueno:
        yield A.Api(base=base, dueno=dueno, ajustes=A.ajustes_de(base), pila=pila)


def _consulta(base: Any, texto: str, *parametros: object) -> list[tuple[Any, ...]]:
    with psycopg.connect(base.conexion, autocommit=True) as conexion:
        return conexion.execute(texto, parametros).fetchall()


def _secciones(cuerpo: dict[str, Any]) -> list[tuple[str, str, str, list[str]]]:
    return [(s["periodo"], s["asignatura"], s["numero"], s["profesores"]) for s in cuerpo["secciones"]]


def _pedir(api: Any, correo: str) -> dict[str, Any]:
    respuesta = api.sesion(correo).get(RUTA)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


# La siembra sobre la base desechable

@pytest.mark.parametrize(("correo", "rol", "tipo", "carreras", "asignaturas"), [
    (PROFESOR, "PROFESOR", "SECCIONES", (), ()),
    (VARIOS, "COORDINADOR", "CURSO", (), ("5643",)),
    (UNO, "COORDINADOR", "CURSO", (), ("6511",)),
    (CARRERA, "COORDINADOR", "CARRERA", ("AMB",), ()),
])
def test_cada_cuenta_de_las_cuatro_vistas_tiene_su_rol_y_su_alcance(
        base: Any, correo: str, rol: str, tipo: str, carreras: tuple[str, ...], asignaturas: tuple[str, ...]) -> None:
    [(usuario_id, rol_real, activo)] = _consulta(base, "SELECT usuario_id, rol, activo FROM acceso.usuario_autorizado"
                                                       " WHERE correo = %s", correo)
    assert (rol_real, activo) == (rol, True)
    with psycopg.connect(base.conexion) as conexion:
        assert permisos.alcance_de(conexion, usuario_id) == permisos.Alcance(tipo, carreras, asignaturas)


def test_la_coordinacion_del_curso_de_uno_y_la_de_varios_no_chocan_con_la_unica_coordinacion_por_curso(base: Any) -> None:
    # uq_coordinacion_alcance_curso deja una sola coordinación por curso y periodo: la de 5643 en 2026-1 sigue siendo de la cuenta de siempre.
    filas = _consulta(base, "SELECT u.correo FROM acceso.coordinacion_alcance ca JOIN acceso.usuario_autorizado u USING (usuario_id)"
                            " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe USING (periodo_id)"
                            " WHERE a.codigo = '5643' AND pe.codigo = '2026-1'")
    assert filas == [(VARIOS,)]
    filas = _consulta(base, "SELECT u.correo FROM acceso.coordinacion_alcance ca JOIN acceso.usuario_autorizado u USING (usuario_id)"
                            " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe USING (periodo_id)"
                            " WHERE a.codigo = '6511' AND pe.codigo = '2026-2'")
    assert filas == [(UNO,)]


def test_las_cuentas_nuevas_no_traen_nombre_y_el_archivo_solo_nombra_cuentas_de_example_invalid(base: Any) -> None:
    filas = _consulta(base, "SELECT correo, nombre FROM acceso.usuario_autorizado WHERE correo = ANY(%s) ORDER BY 1", CUENTAS_NUEVAS)
    assert filas == [(correo, None) for correo in sorted(CUENTAS_NUEVAS)]
    texto = SEMILLA.read_text(encoding="utf-8")
    correos = set(re.findall(r"[\w.]+@[\w.]*\w", texto))
    assert correos and all(correo.endswith("@example.invalid") for correo in correos)
    assert "INSERT INTO acceso.usuario_autorizado (correo, rol, nombre)" not in texto
    # Ningún número de ocho cifras con forma de fecha ni código de estudiante en la siembra.
    assert not re.search(r"\b\d{8}\b", texto)


def test_la_siembra_no_agrega_cursos_secciones_ni_cargas(base_desechable: ModuleType, base: Any) -> None:
    conteo = ("SELECT (SELECT count(*) FROM abet.asignatura), (SELECT count(*) FROM abet.seccion), (SELECT count(*) FROM abet.carga),"
              " (SELECT count(*) FROM abet.plan_medicion), (SELECT count(*) FROM abet.medicion)")
    antes = _consulta(base, conteo)
    base_desechable._psql(base.nombre, "-f", str(SEMILLA))
    assert _consulta(base, conteo) == antes
    assert _consulta(base, "SELECT count(*) FROM acceso.usuario_autorizado WHERE correo = ANY(%s)", CUENTAS_NUEVAS) == [(3,)]


def test_las_consultas_de_control_siguen_en_cero_con_la_siembra(base_desechable: ModuleType, base: Any) -> None:
    salida = base_desechable._psql(base.nombre, "-f", str(RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"))
    assert "RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 devuelven 0 filas." in salida.splitlines()


@pytest.mark.parametrize(("cambio", "mensaje"), [
    ("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = 'coordinacion.uno026@example.invalid'", "cuentas nuevas"),
    ("UPDATE acceso.usuario_autorizado SET nombre = 'Profesor Inventado Otro' WHERE correo = 'profesor.tablero026@example.invalid'",
     "cuentas nuevas"),
    ("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) SELECT u.usuario_id, s.seccion_id"
     " FROM acceso.usuario_autorizado u, abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
     " WHERE u.correo = 'profesor.tablero026@example.invalid' AND a.codigo = '5643' AND s.numero = '703'", "profesores"),
    ("DELETE FROM acceso.docente_seccion d USING acceso.usuario_autorizado u WHERE d.usuario_id = u.usuario_id"
     " AND u.correo = 'docente703@example.invalid'", "profesores"),
    ("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id) SELECT u.usuario_id, c.carrera_id"
     " FROM acceso.usuario_autorizado u, abet.carrera c WHERE u.correo = 'coordinacion.uno026@example.invalid' AND c.codigo = 'AMB'",
     "alcance"),
    ("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id) SELECT u.usuario_id, a.asignatura_id, pe.periodo_id"
     " FROM acceso.usuario_autorizado u, abet.asignatura a, abet.periodo pe WHERE u.correo = 'coordinacion.carrera026@example.invalid'"
     " AND a.codigo = '450002' AND pe.codigo = '2026-2'", "alcance"),
])
def test_la_comprobacion_final_detiene_la_siembra_si_una_fila_no_es_la_que_espera(
        base_desechable: ModuleType, base: Any, cambio: str, mensaje: str) -> None:
    nombre = f"{base.nombre}_{abs(hash(cambio)) % 10**6}"
    with psycopg.connect(psycopg.conninfo.make_conninfo(base.conexion, dbname="postgres"), autocommit=True) as servidor:
        servidor.execute(psycopg.sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(psycopg.sql.Identifier(nombre),
                                                                                  psycopg.sql.Identifier(base.nombre)))
    copia = base_desechable.BaseDesechable(nombre, psycopg.conninfo.make_conninfo(base.conexion, dbname=nombre), None, None)
    try:
        base_desechable._psql(copia.nombre, "-c", cambio)
        with pytest.raises(base_desechable.ErrorDeBase, match=mensaje):
            base_desechable._psql(copia.nombre, "-f", str(SEMILLA))
    finally:
        base_desechable.borrar(copia)


def test_la_siembra_exige_las_cargas_de_la_demostracion(base_desechable: ModuleType, crear_base_demo: Any) -> None:
    sin_cargas = crear_base_demo(guardia=True, despues=[A.VARIAS])
    with pytest.raises(base_desechable.ErrorDeBase, match="Faltan las cargas publicadas"):
        base_desechable._psql(sin_cargas.nombre, "-f", str(SEMILLA))


# Lo que recibe cada cuenta de la ruta 28

def test_el_profesor_recibe_sus_dos_secciones_de_5643_sin_nombres_y_ninguna_ajena(api: Any) -> None:
    cuerpo = _pedir(api, PROFESOR)
    assert _secciones(cuerpo) == [("2026-1", "5643", "701", []), ("2026-1", "5643", "702", [])]
    assert cuerpo["carrera"] == {"codigo": None, "nombre": None}
    assert [(f["seccion"], f["pi"], f["estudiantes_por_nivel"], f["logrados"], f["calificados"]) for f in cuerpo["filas"]] == [
        (0, "6.1", [1, 1, 2, 1], 3, 5), (1, "6.1", [0, 1, 2, 2], 4, 5)]
    texto = json.dumps(cuerpo, ensure_ascii=False)
    # Ni el nombre de docente701@ y docente702@, con quienes comparte, ni el de docente703@, ni sus correos, ni la sección 703.
    assert "Inventado" not in texto and "@" not in texto
    assert "703" not in {s["numero"] for s in cuerpo["secciones"]}
    assert {s["asignatura"] for s in cuerpo["secciones"]} == {"5643"}


def test_la_coordinacion_del_curso_de_varios_profesores_recibe_la_701_la_702_y_la_703_con_sus_tres_nombres(api: Any) -> None:
    cuerpo = _pedir(api, VARIOS)
    assert [s for s in _secciones(cuerpo) if s[0] == "2026-1"] == [
        ("2026-1", "5643", numero, [nombre]) for numero, nombre in SETECIENTOS.items()]
    assert [(f["seccion"], f["estudiantes_por_nivel"], f["logrados"], f["calificados"]) for f in cuerpo["filas"]] == [
        (0, [1, 1, 2, 1], 3, 5), (1, [0, 1, 2, 2], 4, 5), (2, [0, 3, 1, 0], 1, 4)]


def test_la_coordinacion_del_curso_de_un_profesor_recibe_solo_la_401_de_6511_con_su_nombre(api: Any) -> None:
    cuerpo = _pedir(api, UNO)
    assert _secciones(cuerpo) == [("2026-2", "6511", "401", [LENGUAJE])]
    assert sorted(f["pi"] for f in cuerpo["filas"]) == ["3.1", "5.1"]
    # Ninguna sección de otro curso: ni 5643, ni 5674, ni 450002.
    assert not {"5643", "5674", "450002"} & {s["asignatura"] for s in cuerpo["secciones"]}


def test_la_coordinacion_de_la_carrera_recibe_los_tres_cursos_de_ambiental_y_ninguno_de_industrial(api: Any) -> None:
    cuerpo = _pedir(api, CARRERA)
    assert cuerpo["carrera"]["codigo"] == "AMB"
    assert [s for s in _secciones(cuerpo) if s[0] == "2026-2"] == [
        ("2026-2", "450002", "413", [TRECE]), ("2026-2", "5674", "401", [PROYECTOS]), ("2026-2", "6511", "401", [LENGUAJE])]
    assert "5643" not in {s["asignatura"] for s in cuerpo["secciones"]}


@pytest.mark.parametrize("correo", [VARIOS, UNO, CARRERA])
def test_las_tres_coordinaciones_entran_a_la_ruta_20_y_el_profesor_no(api: Any, correo: str) -> None:
    # La ruta 20 es el resumen del curso, con el que el humo del Front cruza el porcentaje de nivel 3 o 4 de cada vista.
    assert api.sesion(correo).get("/api/resumen-curso").status_code != 403
    assert api.sesion(PROFESOR).get("/api/resumen-curso").status_code == 403


def test_una_cuenta_nueva_desactivada_recibe_403_en_la_ruta_28(api: Any) -> None:
    api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (PROFESOR,))
    try:
        cliente = api.sesion(PROFESOR)
    except AssertionError:
        cliente = None
    else:
        assert cliente.get(RUTA).status_code in (401, 403)
    finally:
        api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = true WHERE correo = %s", (PROFESOR,))


# api_local.sh

def _correr(*argumentos: str, seco: bool = False) -> tuple[int, str, str]:
    entorno = {**os.environ, **({"ABET_API_LOCAL_SECO": "1"} if seco else {})}
    # Grupo propio: si el modo seco faltara, el guion armaría un clúster y una API, y el grupo entero se mata al vencer el plazo.
    proceso = subprocess.Popen(["bash", str(API_LOCAL), *argumentos], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               cwd=RAIZ, env=entorno, start_new_session=True)
    try:
        salida, error = proceso.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        os.killpg(proceso.pid, signal.SIGTERM)
        proceso.communicate()
        pytest.fail("api_local.sh no salió: armó un clúster")
    return proceso.returncode, salida, error


def _impreso(salida: str) -> dict[str, str]:
    return dict(linea.split("=", 1) for linea in salida.splitlines() if linea.startswith(("CONJUNTO=", "USUARIOS=", "SIEMBRAS=")))


@pytest.mark.parametrize("argumentos", [("--humo-026",), ("--humo-026", "--sin-https", "--puerto", "8026")])
def test_el_modo_seco_de_humo_026_da_las_cuentas_de_siempre_mas_las_tres_nuevas_y_su_siembra(argumentos: tuple[str, ...]) -> None:
    codigo, salida, error = _correr(*argumentos, seco=True)
    assert codigo == 0, error
    impreso = _impreso(salida)
    assert impreso["CONJUNTO"] == "R-2026-BORRADOR"
    assert impreso["USUARIOS"].split() == [*USUARIOS_SIEMPRE, *CUENTAS_NUEVAS]
    assert impreso["SIEMBRAS"] == "humo_026_inventado.sql"
    assert "ok migraciones" not in salida


@pytest.mark.parametrize("argumentos", [(), ("--quimica",), ("--humo-022",), ("--humo-024",), ("--humo-025",)])
def test_sin_humo_026_el_modo_seco_no_trae_las_cuentas_nuevas_ni_su_siembra(argumentos: tuple[str, ...]) -> None:
    codigo, salida, _ = _correr(*argumentos, seco=True)
    assert codigo == 0
    impreso = _impreso(salida)
    assert not set(CUENTAS_NUEVAS) & set(impreso["USUARIOS"].split())
    assert "humo_026" not in impreso["SIEMBRAS"]


@pytest.mark.parametrize("otro", ["--quimica", "--humo-022", "--humo-024", "--humo-025"])
def test_humo_026_se_excluye_con_los_otros_modos_con_salida_2_y_sin_armar_nada(otro: str) -> None:
    for orden in ((otro, "--humo-026"), ("--humo-026", otro)):
        codigo, salida, error = _correr(*orden)
        assert codigo == 2 and "--humo-026" in error and "excluyen" in error
        assert "API en http" not in salida and "ok migraciones" not in salida


def test_la_cabecera_nombra_el_modo_y_los_correos_de_las_cuatro_cuentas_sin_contrasenas() -> None:
    cabecera = API_LOCAL.read_text(encoding="utf-8").split("set -euo pipefail", 1)[0]
    assert "--humo-026" in cabecera
    for correo in (PROFESOR, VARIOS, UNO, CARRERA):
        assert correo in cabecera
    assert not re.search(r"(?i)(contrase[ñn]a|clave)\s*[:=]\s*\S{8,}", cabecera)
