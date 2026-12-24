"""Pruebas del humo de la spec 022 (T356 de specs/022-r18-oficial/tasks.md, humo_r18_oficial.feature).

scripts/api_local.sh --humo-022 deja una API local con una base desechable que tiene lo que pide el .feature. Aquí se
prueban sus tres piezas sin levantar la API. La siembra db/datos/humo_022_inventado.sql sobre el clúster desechable de
tests/conftest.py (secciones, cuentas, plan y conjunto de reglas), los tres exports humo_022_*.xlsx contra el validador
real de abet_carga y la exclusión entre --humo-022 y --quimica. Cada prueba cubre lo que debe pasar y lo que no debe
pasar (AGENTS.md, regla 8). Los mensajes de falla nombran archivos y rótulos, nunca el valor de un nombre ni de un correo.
Las cifras esperadas están escritas a mano, de los comentarios del .feature, y no salen del generador.
"""

from __future__ import annotations

import importlib.util
import os
import re
import signal
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from psycopg import sql

from abet_carga.carga import Configuracion, Resultado, cargar
from abet_carga.lector import leer
from abet_carga.modelos import ContextoSeccion, Motivo, PiDelPlan
from abet_carga.validacion import validar

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "tests" / "datos_inventados"
DATOS = RAIZ / "db" / "datos"
SEMILLA = DATOS / "humo_022_inventado.sql"
VARIAS = DATOS / "varias_secciones_2026_2_inventado.sql"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
API_LOCAL = RAIZ / "scripts" / "api_local.sh"
FEATURE = RAIZ / "specs" / "022-r18-oficial" / "aceptacion" / "humo_r18_oficial.feature"
CONJUNTO = "R-HUMO-022"

# Los tres exports del .feature, por sección: (curso, sección, calificados, en los niveles 3 y 4). Son los comentarios de
# «De los R-17 pendientes al análisis del curso declarado» y de «El curso de una sección descarga el R-18».
EXPORTS = {
    "humo_022_999001_901.xlsx": ("999001", "901", 10, 8),
    "humo_022_999001_902.xlsx": ("999001", "902", 10, 6),
    "humo_022_999002_901.xlsx": ("999002", "901", 12, 10),
}
PLAN_5_1 = (PiDelPlan(51, "5.1"),)

# Los rótulos del .feature. Cada correo con su rol y su nombre, que es nulo en las cuentas sin nombre.
CUENTAS = {
    "profesor.901@example.invalid": ("PROFESOR", None),
    "profesor.902@example.invalid": ("PROFESOR", None),
    "profesor.999002@example.invalid": ("PROFESOR", "Ana Prueba Uno"),
    "coordinacion.curso@example.invalid": ("COORDINADOR", "Luis Prueba Dos"),
    "direccion.amb@example.invalid": ("COORDINADOR", None),
}
SECCIONES = {("999001", "901"): "profesor.901@example.invalid", ("999001", "902"): "profesor.902@example.invalid",
             ("999002", "901"): "profesor.999002@example.invalid"}
NOMBRES_DEL_HUMO = {"Ana Prueba Uno", "Luis Prueba Dos"}


def _modulo(nombre: str, ruta: Path) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, ruta)
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


def _validacion(nombre: str, curso: str | None = None, seccion: str | None = None, contenido: bytes | None = None) -> Any:
    """El export validado por el validador real para su sección, o para la que se pide."""
    asignatura, numero, _, _ = EXPORTS[nombre]
    libro = leer((CARPETA / nombre).read_bytes() if contenido is None else contenido, nombre_archivo=nombre)
    contexto = ContextoSeccion("2026-2", curso or asignatura, seccion or numero, PLAN_5_1)
    return validar(libro, contexto)


def _cifras(validacion: Any) -> tuple[int, int, int]:
    """Calificados, en los niveles 3 y 4 y en los niveles 1 y 2 de las filas aceptadas."""
    niveles = [medicion.nivel for fila in validacion.filas_aceptadas for medicion in fila.mediciones
               if medicion.nivel is not None]
    return len(niveles), sum(1 for nivel in niveles if nivel >= 3), sum(1 for nivel in niveles if nivel <= 2)


# Los exports contra el validador real

@pytest.mark.parametrize("nombre", sorted(EXPORTS))
def test_cada_export_pasa_por_el_validador_real_de_su_seccion_con_sus_cifras(nombre: str) -> None:
    _, _, calificados, altos = EXPORTS[nombre]
    resultado = _validacion(nombre)
    assert resultado.rechazo_de_carga is None
    assert resultado.filas_de_datos == calificados
    assert resultado.rechazos_de_fila == () and resultado.avisos == ()
    assert len(resultado.filas_aceptadas) == calificados
    assert _cifras(resultado) == (calificados, altos, calificados - altos)
    assert [columna.pi_codigo for columna in resultado.columnas] == ["5.1"]


def test_las_cifras_del_feature_son_las_de_los_tres_exports() -> None:
    texto = FEATURE.read_text(encoding="utf-8")
    assert "la 901 con 10 calificados y 8 en los niveles 3 y 4, y la 902 con 10 calificados y 6" in texto
    assert "con 12 calificados y 10 en los niveles 3 y 4" in texto
    assert [(c, a) for _, _, c, a in EXPORTS.values()] == [(10, 8), (10, 6), (12, 10)]


@pytest.mark.parametrize("nombre", sorted(EXPORTS))
def test_un_export_no_entra_en_otra_seccion_ni_en_otro_curso(nombre: str) -> None:
    curso, seccion, _, _ = EXPORTS[nombre]
    otra_seccion = "902" if seccion == "901" else "901"
    for contexto in ((curso, otra_seccion), ("999003" if curso == "999001" else "999001", seccion)):
        rechazo = _validacion(nombre, *contexto).rechazo_de_carga
        assert rechazo is not None and rechazo.motivo == Motivo.SECCION_NO_COINCIDE, nombre


@pytest.mark.parametrize("nombre", sorted(EXPORTS))
def test_cambiar_un_nivel_cambia_las_cifras_y_la_prueba_lo_ve(nombre: str, generador: ModuleType) -> None:
    """El mutante de la prueba. Un nivel 4 pasa a 1 y un nivel 1 o 2 pasa a 4, y las cifras dejan de ser las del feature."""
    _, _, calificados, altos = EXPORTS[nombre]
    export = generador.leer_export((CARPETA / nombre).read_bytes())
    columna = export.indice("5.1")
    filas = [fila[columna] for fila in export.filas]
    alto = next(i for i, nivel in enumerate(filas) if nivel >= 3) + 2
    bajo = next(i for i, nivel in enumerate(filas) if nivel <= 2) + 2
    for cambio, esperado in ((generador.con_celda(export, alto, "5.1", 1), altos - 1),
                             (generador.con_celda(export, bajo, "5.1", 4), altos + 1)):
        cifras = _cifras(_validacion(nombre, contenido=generador.a_bytes(cambio)))
        assert cifras[0] == calificados and cifras[1] == esperado and cifras[1] != altos


def test_los_estudiantes_son_inventados_y_distintos_por_seccion() -> None:
    codigos = {}
    for nombre in EXPORTS:
        validacion = _validacion(nombre)
        codigos[nombre] = [fila.codigo for fila in validacion.filas_aceptadas]
        assert len(set(codigos[nombre])) == len(codigos[nombre])
        assert all(re.fullmatch(r"99[0-9]{6}", str(codigo)) and 99000001 <= int(codigo) <= 99000099
                   for codigo in codigos[nombre]), nombre
    todos = Counter(codigo for lista in codigos.values() for codigo in lista)
    assert max(todos.values()) == 1


def test_la_hoja_de_cada_export_cabe_en_los_31_caracteres_de_excel(generador: ModuleType) -> None:
    for nombre, (curso, seccion, _, _) in EXPORTS.items():
        hoja = generador.leer_export((CARPETA / nombre).read_bytes()).hoja
        assert hoja == f"gc_SINTETICO_20262_{curso}_{seccion}_f" and len(hoja) <= 31


# La siembra sobre el clúster desechable

@pytest.fixture(scope="module")
def base(base_desechable: ModuleType) -> Iterator[Any]:
    """Base desechable con la guardia, los datos de 2026-2, los del profesor con varias secciones y la siembra del humo."""
    with base_desechable.abierta(guardia=True, despues=[VARIAS, SEMILLA]) as abierta:
        yield abierta


def _consulta(base: Any, texto: str, *parametros: object) -> list[tuple[Any, ...]]:
    with psycopg.connect(base.conexion, autocommit=True) as conexion:
        return conexion.execute(texto, parametros).fetchall()


def test_la_siembra_deja_las_dos_asignaturas_y_las_tres_secciones_con_su_curso_de_blackboard(base: Any) -> None:
    asignaturas = _consulta(base, "SELECT codigo, nombre FROM abet.asignatura WHERE codigo IN ('999001', '999002') ORDER BY 1")
    assert asignaturas == [("999001", "Curso de prueba de varias secciones"), ("999002", "Curso de prueba de una sección")]
    secciones = _consulta(base, "SELECT a.codigo, s.numero, s.curso_blackboard FROM abet.seccion s"
                                " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo p USING (periodo_id)"
                                " WHERE p.codigo = '2026-2' AND a.codigo IN ('999001', '999002') ORDER BY 1, 2")
    assert secciones == [("999001", "901", "SINTETICO_20262_999001_901"), ("999001", "902", "SINTETICO_20262_999001_902"),
                         ("999002", "901", "SINTETICO_20262_999002_901")]
    assert _consulta(base, "SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                           " WHERE a.codigo = '999001'") == [(2,)]


def test_el_plan_de_ambiental_mide_el_pi_5_1_en_los_dos_cursos_y_solo_ese(base: Any) -> None:
    plan = _consulta(base, "SELECT a.codigo, c.codigo, p.codigo FROM abet.plan_medicion pm"
                           " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.carrera c USING (carrera_id)"
                           " JOIN abet.pi p USING (pi_id) JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id"
                           " WHERE pe.codigo = '2026-2' AND a.codigo IN ('999001', '999002') ORDER BY 1, 3")
    assert plan == [("999001", "AMB", "5.1"), ("999002", "AMB", "5.1")]


def test_las_cinco_cuentas_traen_rol_nombre_y_correo_inventado(base: Any) -> None:
    filas = _consulta(base, "SELECT correo, rol, nombre, activo FROM acceso.usuario_autorizado"
                            " WHERE correo = ANY(%s) ORDER BY correo", sorted(CUENTAS))
    assert [(c, r, n) for c, r, n, _ in filas] == [(c, *CUENTAS[c]) for c in sorted(CUENTAS)]
    assert all(activo for *_, activo in filas)
    assert all(correo.endswith("@example.invalid") for correo in CUENTAS)


def test_cada_profesor_dicta_su_seccion_y_ningun_coordinador_dicta(base: Any) -> None:
    filas = _consulta(base, "SELECT u.correo, a.codigo, s.numero FROM acceso.docente_seccion d"
                            " JOIN acceso.usuario_autorizado u USING (usuario_id) JOIN abet.seccion s USING (seccion_id)"
                            " JOIN abet.asignatura a USING (asignatura_id) WHERE u.correo = ANY(%s) ORDER BY 1",
                      sorted(CUENTAS))
    assert filas == sorted((correo, curso, seccion) for (curso, seccion), correo in SECCIONES.items())


def test_el_alcance_de_cada_coordinacion_es_el_del_feature(base: Any) -> None:
    alcance = _consulta(base, "SELECT u.correo, c.codigo, a.codigo, p.codigo FROM acceso.coordinacion_alcance ca"
                              " JOIN acceso.usuario_autorizado u USING (usuario_id)"
                              " LEFT JOIN abet.carrera c ON c.carrera_id = ca.carrera_id"
                              " LEFT JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id"
                              " LEFT JOIN abet.periodo p ON p.periodo_id = ca.periodo_id"
                              " WHERE u.correo = ANY(%s) ORDER BY 1, 3", sorted(CUENTAS))
    # J-191 (2026-12-15). La coordinación de los dos cursos escribe su R-18, y la de la carrera solo lo ve.
    assert alcance == [("coordinacion.curso@example.invalid", None, "999001", "2026-2"),
                       ("coordinacion.curso@example.invalid", None, "999002", "2026-2"),
                       ("direccion.amb@example.invalid", "AMB", None, None)]


def test_el_conjunto_de_reglas_esta_aprobado_con_meta_0_80_y_todo_definido(base: Any) -> None:
    [(estado, aprobado_por)] = _consulta(base, "SELECT cr.estado, cr.aprobado_por FROM abet.conjunto_reglas cr"
                                               " JOIN abet.carrera c USING (carrera_id) WHERE cr.version = %s AND c.codigo = 'AMB'",
                                         CONJUNTO)
    assert estado == "APROBADO" and aprobado_por
    parametros = _consulta(base, "SELECT pv.clave, pv.estado, pv.valor_numero, pv.valor_texto FROM abet.parametro_valor pv"
                                 " JOIN abet.conjunto_reglas cr USING (conjunto_reglas_id) WHERE cr.version = %s ORDER BY 1",
                           CONJUNTO)
    assert [(c, e) for c, e, *_ in parametros] == [(c, "DEFINIDO") for c in (
        "CONVERSION_NIVEL_0_1", "CORTE_ROJO", "META_LOGRO", "NIVEL_ESPERADO", "TRATO_SIN_EVIDENCIA")]
    valores = {c: (n, t) for c, _, n, t in parametros}
    assert float(valores["META_LOGRO"][0]) == 0.80 and int(valores["NIVEL_ESPERADO"][0]) == 3
    assert valores["TRATO_SIN_EVIDENCIA"][1] == "SE_EXCLUYE_DEL_DENOMINADOR"
    # Solo AMB tiene el conjunto, porque la siembra del humo no trae Química ni otro plan de medición.
    assert _consulta(base, "SELECT count(*) FROM abet.conjunto_reglas WHERE version = %s", CONJUNTO) == [(1,)]
    assert _consulta(base, "SELECT DISTINCT c.codigo FROM abet.plan_medicion pm JOIN abet.carrera c USING (carrera_id)") == [("AMB",)]


def test_las_consultas_de_control_siguen_en_cero_con_la_siembra(base_desechable: ModuleType, base: Any) -> None:
    salida = base_desechable._psql(base.nombre, "-f", str(CONTROLES))
    assert "RESULTADO: Q01 a Q14, Q16 a Q24 y Q26 a Q29 devuelven 0 filas." in salida.splitlines()


def test_la_siembra_se_puede_repetir_sin_duplicar_nada(base_desechable: ModuleType, base: Any) -> None:
    antes = _consulta(base, "SELECT (SELECT count(*) FROM abet.seccion), (SELECT count(*) FROM acceso.usuario_autorizado),"
                            " (SELECT count(*) FROM abet.plan_medicion), (SELECT count(*) FROM abet.parametro_valor),"
                            " (SELECT count(*) FROM acceso.docente_seccion), (SELECT count(*) FROM acceso.coordinacion_alcance)")
    base_desechable._psql(base.nombre, "-f", str(SEMILLA))
    assert _consulta(base, "SELECT (SELECT count(*) FROM abet.seccion), (SELECT count(*) FROM acceso.usuario_autorizado),"
                           " (SELECT count(*) FROM abet.plan_medicion), (SELECT count(*) FROM abet.parametro_valor),"
                           " (SELECT count(*) FROM acceso.docente_seccion), (SELECT count(*) FROM acceso.coordinacion_alcance)"
                     ) == antes


@pytest.mark.parametrize(("cambio", "mensaje"), [
    ("UPDATE abet.seccion SET curso_blackboard = 'SINTETICO_20262_999001_903' WHERE curso_blackboard = 'SINTETICO_20262_999001_901'",
     "curso de Blackboard"),
    ("UPDATE acceso.usuario_autorizado SET nombre = 'Otra Persona' WHERE correo = 'profesor.999002@example.invalid'",
     "nombre"),
    ("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) SELECT u.usuario_id, s.seccion_id"
     " FROM acceso.usuario_autorizado u, abet.seccion s WHERE u.correo = 'profesor.902@example.invalid'"
     " AND s.curso_blackboard = 'SINTETICO_20262_999001_901'", "profesores"),
    ("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id) SELECT u.usuario_id, c.carrera_id"
     " FROM acceso.usuario_autorizado u, abet.carrera c WHERE u.correo = 'coordinacion.curso@example.invalid'"
     " AND c.codigo = 'AMB'", "alcance"),
    ("UPDATE abet.parametro_valor SET valor_numero = 0.70 WHERE clave = 'META_LOGRO' AND conjunto_reglas_id ="
     " (SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = 'R-HUMO-022')", "R-HUMO-022"),
])
def test_la_comprobacion_final_detiene_la_siembra_si_una_fila_no_es_la_que_espera(
        base_desechable: ModuleType, crear_base_demo: Any, cambio: str, mensaje: str) -> None:
    otra = crear_base_demo(guardia=True, despues=[VARIAS, SEMILLA])
    base_desechable._psql(otra.nombre, "-c", cambio)
    with pytest.raises(base_desechable.ErrorDeBase, match=mensaje):
        base_desechable._psql(otra.nombre, "-f", str(SEMILLA))


def test_la_siembra_exige_los_datos_de_2026_2(base_desechable: ModuleType, crear_base_demo: Any) -> None:
    sin_datos = crear_base_demo(datos_2026_2=False)
    with pytest.raises(base_desechable.ErrorDeBase, match="periodo_2026_2_inventado"):
        base_desechable._psql(sin_datos.nombre, "-f", str(SEMILLA))


def test_los_rotulos_repetidos_son_los_de_mundo_022() -> None:
    cargas = _modulo("cargas_de_prueba", RAIZ / "tests" / "cargas_de_prueba.py")
    assert cargas.COORD_CURSO_022 == "coordinacion.curso@example.invalid"
    assert cargas.DIRECCION == "direccion.amb@example.invalid"
    assert cargas.CURSO_022 == "999001" and cargas.CURSO_DE_UNA_SECCION_022 == "999002"
    assert {clave: correo for clave, correo in cargas.PROFESORES_022.items() if clave in SECCIONES} == SECCIONES


# La carga real de los tres exports en la base sembrada

def test_los_tres_exports_se_publican_en_su_seccion_con_el_conjunto_oficial(
        base_desechable: ModuleType, crear_base_demo: Any) -> None:
    otra = crear_base_demo(guardia=True, despues=[VARIAS, SEMILLA])
    with psycopg.connect(otra.conexion, autocommit=True) as conexion:
        conexion.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(otra.rol_app)))
        for nombre, (curso, seccion, calificados, altos) in EXPORTS.items():
            seccion_id, usuario_id = conexion.execute(
                "SELECT s.seccion_id, u.usuario_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id),"
                " acceso.usuario_autorizado u WHERE a.codigo = %s AND s.numero = %s AND u.correo = %s",
                (curso, seccion, SECCIONES[(curso, seccion)])).fetchone()
            resultado = cargar(conexion, (CARPETA / nombre).read_bytes(), nombre_archivo=nombre, seccion_id=seccion_id,
                               usuario_id=usuario_id, configuracion=Configuracion(conjunto_reglas=CONJUNTO))
            assert (resultado.resultado, resultado.codigo_http) == (Resultado.PUBLICADA, 201), nombre
            fila = conexion.execute("SELECT n_total, n_esperado_o_superior, provisional FROM abet.v_r17_por_pi"
                                    " WHERE carga_id = %s", (resultado.carga_id,)).fetchone()
            assert fila == (calificados, altos, False), nombre
    assert "devuelven 0 filas" in base_desechable._psql(otra.nombre, "-f", str(CONTROLES))


# Los nombres de la siembra del humo no entran en la revisión de las semillas con nombre

def test_la_revision_de_las_semillas_sigue_marcando_los_dos_nombres_del_humo_y_su_lista_es_cerrada(
        base_desechable: ModuleType, crear_base_demo: Any) -> None:
    semillas = _modulo("semillas_inventadas", RAIZ / "tests" / "semillas_inventadas.py")
    assert SEMILLA not in semillas.SEMILLAS
    otra = crear_base_demo(guardia=True, despues=[VARIAS])
    problemas, nombres = semillas.cargar_y_revisar(otra, [SEMILLA])
    # La forma «Profesor Inventado …» sigue exigida: la revisión no se debilitó y marca los dos nombres del humo.
    assert problemas == ["humo_022_inventado.sql: 2 nombres fuera de la forma inventada"]
    # La lista de nombres del humo es cerrada. Un nombre nuevo, aunque no tenga la forma inventada, no pasa sin cambiar esta prueba.
    del_humo = {nombre for correo, nombre in nombres.items() if correo in CUENTAS}
    assert del_humo == NOMBRES_DEL_HUMO
    assert not any(semillas.es_de_la_forma_inventada(nombre) for nombre in NOMBRES_DEL_HUMO)


def test_ninguna_otra_semilla_de_db_datos_trae_un_nombre_que_no_sea_de_la_forma_inventada() -> None:
    """Las demás semillas con nombres son las de SEMILLAS, que la prueba de la spec 010 revisa. Esta no entra en ninguna lista."""
    semillas = _modulo("semillas_inventadas", RAIZ / "tests" / "semillas_inventadas.py")
    con_nombres = {ruta.name for ruta in DATOS.glob("*.sql")
                   if re.search(r"INSERT INTO acceso\.usuario_autorizado \(correo, rol, nombre\)", ruta.read_text(encoding="utf-8"))}
    revisadas = {ruta.name for ruta in semillas.SEMILLAS}
    assert con_nombres - revisadas == {SEMILLA.name}


# api_local.sh

def _api_local(*argumentos: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["bash", str(API_LOCAL), *argumentos], capture_output=True, text=True, check=False, timeout=60,
                          cwd=RAIZ)


@pytest.mark.parametrize("argumentos", [("--humo-022", "--quimica"), ("--quimica", "--humo-022"),
                                        ("--humo-022", "--sin-https", "--puerto", "8011", "--quimica")])
def test_humo_022_y_quimica_se_excluyen_con_salida_2_y_sin_armar_un_cluster(argumentos: tuple[str, ...]) -> None:
    corrida = _api_local(*argumentos)
    assert corrida.returncode == 2
    assert "--humo-022" in corrida.stderr and "--quimica" in corrida.stderr and "excluyen" in corrida.stderr
    assert "API en http" not in corrida.stdout and "Clúster desechable apagado" not in corrida.stdout


def test_una_opcion_desconocida_sigue_saliendo_con_2_y_el_uso_nombra_humo_022() -> None:
    corrida = _api_local("--humo-023")
    assert corrida.returncode == 2
    assert "Opción desconocida --humo-023" in corrida.stderr and "[--humo-022]" in corrida.stderr


def _modo_seco(*argumentos: str) -> tuple[subprocess.CompletedProcess[str], dict[str, str]]:
    """Corre api_local.sh con ABET_API_LOCAL_SECO=1, que imprime CONJUNTO y USUARIOS y sale con 0 antes de armar el clúster."""
    entorno = {**os.environ, "ABET_API_LOCAL_SECO": "1"}
    # Grupo propio: si el modo seco faltara, el guion armaría un clúster y una API, y el grupo entero se mata al vencer el plazo.
    proceso = subprocess.Popen(["bash", str(API_LOCAL), *argumentos], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               cwd=RAIZ, env=entorno, start_new_session=True)
    try:
        salida, error = proceso.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        os.killpg(proceso.pid, signal.SIGTERM)
        proceso.communicate()
        pytest.fail("api_local.sh no salió en modo seco: arma un clúster")
    corrida = subprocess.CompletedProcess(proceso.args, proceso.returncode, salida, error)
    impreso = dict(linea.split("=", 1) for linea in corrida.stdout.splitlines() if linea.startswith(("CONJUNTO=", "USUARIOS=")))
    return corrida, impreso


# Las cuentas que reciben clave, escritas a mano. Las tres primeras son las de siempre en 2026-2.
USUARIOS_DE_SIEMPRE = ["docente410@example.invalid", "docente.varias@example.invalid", "coordinacion@example.invalid"]
USUARIOS_DEL_HUMO = [*USUARIOS_DE_SIEMPRE, *CUENTAS]
USUARIOS_SIN_HUMO = [*USUARIOS_DE_SIEMPRE, "docente701@example.invalid", "docente702@example.invalid",
                     "docente703@example.invalid", "coordinador.quimica@example.invalid"]


@pytest.mark.parametrize("argumentos", [("--humo-022",), ("--humo-022", "--sin-https", "--puerto", "8011")])
def test_con_humo_022_solo_el_conjunto_es_el_aprobado_y_las_cuentas_son_las_del_feature(argumentos: tuple[str, ...]) -> None:
    corrida, impreso = _modo_seco(*argumentos)
    # La exclusión con --quimica no corta a --humo-022 solo: sale con 0, no con 2.
    assert corrida.returncode == 0, corrida.stderr
    assert impreso["CONJUNTO"] == CONJUNTO
    assert impreso["USUARIOS"].split() == USUARIOS_DEL_HUMO
    assert set(CUENTAS) <= set(impreso["USUARIOS"].split())


@pytest.mark.parametrize("argumentos", [(), ("--quimica",), ("--sin-https", "--puerto", "8011")])
def test_sin_humo_022_el_conjunto_y_las_cuentas_no_cambian(argumentos: tuple[str, ...]) -> None:
    corrida, impreso = _modo_seco(*argumentos)
    assert corrida.returncode == 0, corrida.stderr
    assert impreso["CONJUNTO"] == "R-2026-BORRADOR"
    assert impreso["USUARIOS"].split() == USUARIOS_SIN_HUMO
    assert not set(CUENTAS) & set(impreso["USUARIOS"].split())


def test_el_modo_seco_con_la_exclusion_sigue_saliendo_con_2() -> None:
    corrida, impreso = _modo_seco("--humo-022", "--quimica")
    assert corrida.returncode == 2 and impreso == {}


def test_el_modo_seco_no_arma_un_cluster_ni_toca_la_base() -> None:
    corrida, _ = _modo_seco("--humo-022")
    assert "ok migraciones" not in corrida.stdout and "Clúster desechable apagado" not in corrida.stdout
    assert "API en http" not in corrida.stdout


def test_con_humo_022_el_guion_usa_la_siembra_y_la_ruta_de_claves_del_humo() -> None:
    texto = API_LOCAL.read_text(encoding="utf-8")
    assert "humo_022_inventado.sql" in texto and "ABET_CLAVES_ARCHIVO=" in texto
