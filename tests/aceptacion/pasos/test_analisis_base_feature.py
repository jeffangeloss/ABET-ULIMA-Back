"""Pasos de analisis_base.feature (US-262 y US-268 de la spec 022, T320 a T323), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con una consulta a la base de la copia del escenario, con el SQLSTATE y el
nombre de la restricción que informa la base, o con la salida de psql sobre controles_neon.sql, nunca con un doble del
sistema bajo prueba. Las bases son las del clúster desechable de tests/cluster_desechable.py, así que ninguna prueba alcanza
localhost:5432 ni Neon, y los datos son inventados (cursos 999001 y 999002, estudiantes de 99001000 en adelante y cuentas de
example.invalid).

La siembra de los dos cursos, con sus cargas PUBLICADA y sus declaraciones del R-17, es completa (columnas, filas,
mediciones y una fila declarada por PI), así que Q01 a Q24 dan 0 filas con ella y el RESULTADO de controles_neon.sql solo
depende de Q26. Los números de las cargas (501 a 503 y 601) y de las declaraciones del R-17 (701 a 703 y 801) son rótulos
del .feature y se resuelven a su identificador en ctx.extras["ids"].

Las permisos de abet_app se comparan con listas escritas a mano desde el .feature, y la base anterior a V1_19 compara los
permisos antes y después de volver a correr crear_rol_app.sql.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import psycopg
from psycopg.conninfo import make_conninfo
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/022-r18-oficial/aceptacion/analisis_base.feature"
V1_19 = RAIZ / "db" / "migration" / "V1_19__analisis_del_curso.sql"
V1_19_1 = RAIZ / "db" / "migration" / "V1_19_1__categorias_del_analisis_del_curso.sql"
V1_16 = RAIZ / "db" / "migration" / "V1_16__nombre_del_usuario.sql"
ROL_APP = RAIZ / "db" / "plataforma" / "neon" / "crear_rol_app.sql"
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
ROLES_DE_LECTURA = RAIZ / "db" / "plataforma" / "neon" / "crear_roles_lectura.sql"
PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"
C = sys.modules["cargas_de_prueba"]

TABLAS = ("r18_borrador", "r18_borrador_pi", "r18_declaracion", "r18_declaracion_pi", "r18_declaracion_seccion")
CURSOS = {"999001": ("Curso de prueba de varias secciones", ("901", "902", "903")),
          "999002": ("Curso de prueba de una sección", ("901",))}
# Rótulos del .feature: la carga de cada sección y la declaración vigente de su R-17.
CARGAS = {("999001", "901"): 501, ("999001", "902"): 502, ("999001", "903"): 503, ("999002", "901"): 601}
R17 = {501: 701, 502: 702, 503: 703, 601: 801}
PIS_DEL_PLAN = ("1.1", "2.1")
SIN_PERMISO, VIOLACION_DE_NULO, VIOLACION_DE_CHECK = "42501", "23502", "23514"
SQLSTATE_POR_PREFIJO = {"ck_": "23514", "fk_": "23503", "pk_": "23505", "uq_": "23505"}


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "V1_19 crea las cinco tablas sin tocar las de V1_15 ni guardar categorías")
def test_v1_19_crea_las_cinco_tablas() -> None:
    """US-262, escenario 1."""


@scenario(FEATURE, "La base rechaza un registro del análisis del curso que la ruta nunca escribiría")
def test_la_base_rechaza_un_registro_que_la_ruta_no_escribiria() -> None:
    """US-262, escenario 2, con diez casos."""


@scenario(FEATURE, "La declaración exige el tipo coherente con la foto del semáforo")
def test_la_declaracion_exige_el_tipo_coherente() -> None:
    """US-262, escenario 3, con cinco casos."""


@scenario(FEATURE, "La base rechaza un PI ajeno al plan del curso y una fila sin su cabecera")
def test_la_base_rechaza_un_pi_ajeno_y_una_fila_sin_cabecera() -> None:
    """US-262, escenario 4, con cuatro casos."""


@scenario(FEATURE, "La declaración de un curso de tres secciones guarda la foto de sus tres R-17")
def test_la_declaracion_guarda_la_foto_de_tres_secciones() -> None:
    """US-262, escenario 5."""


@scenario(FEATURE, "La base rechaza una foto incoherente con el curso, la carga o el R-17 de la sección")
def test_la_base_rechaza_una_foto_incoherente() -> None:
    """US-262, escenario 6, con seis casos."""


@scenario(FEATURE, "V1_19 actualiza el comentario del nombre de la cuenta para decir que sale en D13 del R-18 oficial")
def test_v1_19_actualiza_el_comentario_del_nombre() -> None:
    """US-262, escenario 7, enmienda de BR-ACCESO-15 (AD-350)."""


@scenario(FEATURE, "El rol de la aplicación escribe el análisis del curso sin DELETE")
def test_el_rol_escribe_sin_delete() -> None:
    """US-268, escenario 8."""


@scenario(FEATURE, "El rol de la aplicación no borra ni corrige lo que ya declaró")
def test_el_rol_no_borra_ni_corrige() -> None:
    """US-268, escenario 9, con ocho casos."""


@scenario(FEATURE, "crear_rol_app.sql se detiene si sobra un permiso de las tablas nuevas")
def test_crear_rol_app_se_detiene_si_sobra_un_permiso() -> None:
    """US-268, escenario 10."""


@scenario(FEATURE, "crear_rol_app.sql sigue sirviendo en una base anterior a V1_19")
def test_crear_rol_app_sirve_antes_de_v1_19() -> None:
    """US-268, escenario 11."""


@scenario(FEATURE, "V1_19_1 suma las listas de categorías al borrador y a la declaración del curso sin cambiar las filas anteriores")
def test_v1_19_1_suma_las_listas() -> None:
    """US-262, enmienda del 2026-12-11 (K1)."""


@scenario(FEATURE, "La base rechaza una lista de categorías que no es canónica en el borrador y en la declaración del curso")
def test_la_base_rechaza_una_lista_no_canonica() -> None:
    """US-262, enmienda del 2026-12-11, con seis casos."""


@scenario(FEATURE, "La declaración del curso trae las dos listas llenas o las dos vacías")
def test_la_declaracion_trae_las_dos_listas_llenas_o_vacias() -> None:
    """US-262, enmienda del 2026-12-11, con cuatro casos."""


@scenario(FEATURE, "El borrador del curso admite una sola lista llena")
def test_el_borrador_admite_una_sola_lista_llena() -> None:
    """US-262, enmienda del 2026-12-11."""


@scenario(FEATURE, "crear_rol_app.sql se detiene si sobra un permiso de las listas del curso")
def test_crear_rol_app_se_detiene_si_sobra_un_permiso_de_las_listas() -> None:
    """US-268, enmienda del 2026-12-11."""


@scenario(FEATURE, "crear_rol_app.sql sigue sirviendo en una base con V1_19 y sin V1_19_1")
def test_crear_rol_app_sirve_con_v1_19_y_sin_v1_19_1() -> None:
    """US-268, enmienda del 2026-12-11."""


@scenario(FEATURE, "Q26 da 0 filas con un análisis del curso correcto")
def test_q26_da_cero_filas() -> None:
    """US-268, escenario 12."""


@scenario(FEATURE, "Q26 avisa de un dato que la aplicación nunca deja y devuelve solo identificadores")
def test_q26_avisa_de_un_dato_fuera_de_regla() -> None:
    """US-268, escenario 13, con tres casos."""


@scenario(FEATURE, "controles_neon.sql trae Q26 igual a la de pruebas.sql y la suma de ceros la incluye")
def test_controles_trae_q26_igual_a_pruebas() -> None:
    """US-268, escenario 14."""


@scenario(FEATURE, "controles_neon.sql sigue sirviendo en una base sin V1_19")
def test_controles_sirve_sin_v1_19() -> None:
    """US-268, escenario 15."""


# ---------------------------------------------------------------------------------------------------------------------
# Siembra de los dos cursos inventados
# ---------------------------------------------------------------------------------------------------------------------

def _ids(ctx: Escenario) -> dict[str, Any]:
    return ctx.extras["ids"]


def _sembrar_cursos(ctx: Escenario) -> None:
    """999001 con las secciones 901 a 903 y 999002 con la 901 en 2026-2 de AMB, con el plan 1.1 y 2.1, una carga PUBLICADA por
    sección y la declaración vigente de su R-17 con una fila por PI. Todo cuadra con Q01 a Q24."""
    d = ctx.api.dueno
    d.execute("INSERT INTO abet.asignatura (codigo, nombre) VALUES ('999001', %s), ('999002', %s)",
              (CURSOS["999001"][0], CURSOS["999002"][0]))
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
              " WHERE cv.codigo = 'AMB-2026' AND a.codigo IN ('999001', '999002')")
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero IN (1, 2),"
              " abet.asignatura a WHERE cv.codigo = 'AMB-2026' AND a.codigo IN ('999001', '999002')")
    for asignatura in CURSOS:
        C.plan(d, asignatura, PIS_DEL_PLAN)
    ids: dict[str, Any] = {"periodo": ctx.uno("SELECT periodo_id FROM abet.periodo WHERE codigo = '2026-2'"),
                           "asignatura": {}, "seccion": {}, "carga": {}, "r17": {}, "decl": {},
                           "usuario": C.usuario(d, "coordinacion@example.invalid"),
                           "carrera": ctx.uno("SELECT carrera_id FROM abet.carrera WHERE codigo = 'AMB'"),
                           "pi": {codigo: ctx.uno("SELECT p.pi_id FROM abet.pi p JOIN abet.catalogo_version cv USING"
                                                  " (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo = %s",
                                                  codigo) for codigo in ("1.1", "2.1", "3.1")}}
    for asignatura in CURSOS:
        ids["asignatura"][asignatura] = ctx.uno("SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s", asignatura)
    docente = C.usuario(d, "docente410@example.invalid")
    estudiante = 99001000
    for (asignatura, numero), carga in CARGAS.items():
        seccion_id = C.seccion(d, asignatura, numero)
        ids["seccion"][(asignatura, numero)] = seccion_id
        huella = hashlib.sha256(f"archivo inventado {asignatura} {numero}".encode()).hexdigest()
        archivo_id = d.execute("INSERT INTO abet.archivo_origen (sha256, nombre_archivo, filas_de_datos)"
                               " VALUES (%s, %s, 1) RETURNING archivo_id",
                               (huella, f"sintetico_20262_{asignatura}_{numero}.xlsx")).fetchone()[0]
        carga_id = d.execute(
            "INSERT INTO abet.carga (seccion_id, archivo_id, filas_de_datos, carrera_id, conjunto_reglas_id,"
            " programa_version, estado, filas_leidas, filas_aceptadas, terminada_en, subida_por)"
            " SELECT %s, %s, 1, cr.carrera_id, cr.conjunto_reglas_id, 'v0.0.0-prueba', 'PUBLICADA', 1, 1, now(), %s"
            " FROM abet.conjunto_reglas cr WHERE cr.version = 'R-2026-BORRADOR' AND cr.carrera_id = %s RETURNING carga_id",
            (seccion_id, archivo_id, docente, ids["carrera"])).fetchone()[0]
        ids["carga"][carga] = carga_id
        estudiante += 10
        estudiante_id = d.execute("INSERT INTO abet.estudiante (codigo) VALUES (%s) RETURNING estudiante_id",
                                  (str(estudiante),)).fetchone()[0]
        d.execute("INSERT INTO abet.carga_fila (carga_id, fila_origen, estudiante_id) VALUES (%s, 2, %s)",
                  (carga_id, estudiante_id))
        for posicion, codigo in enumerate(PIS_DEL_PLAN, start=1):
            d.execute(
                "INSERT INTO abet.carga_columna (carga_id, seccion_id, carrera_id, periodo_id, asignatura_id,"
                " plan_medicion_id, pi_id, pi_codigo, posicion, encabezado)"
                " SELECT %s, %s, %s, pm.periodo_id, pm.asignatura_id, pm.plan_medicion_id, pm.pi_id, %s, %s, %s"
                " FROM abet.plan_medicion pm WHERE pm.periodo_id = %s AND pm.asignatura_id = %s AND pm.pi_id = %s",
                (carga_id, seccion_id, ids["carrera"], codigo, posicion, f"{codigo} [Total Pts: 4 Score] |9{carga}{posicion}",
                 ids["periodo"], ids["asignatura"][asignatura], ids["pi"][codigo]))
            d.execute("INSERT INTO abet.medicion (carga_id, carga_columna_id, pi_id, estudiante_id, estado_evidencia,"
                      " nivel_original, fila_origen) SELECT carga_id, carga_columna_id, pi_id, %s, 'CALIFICADO', 3, 2"
                      " FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = %s", (estudiante_id, carga_id, codigo))
        r17 = d.execute("INSERT INTO abet.mejora_declaracion (carga_id, version_borrador, declarada_por)"
                        " VALUES (%s, 1, %s) RETURNING declaracion_id", (carga_id, docente)).fetchone()[0]
        ids["r17"][R17[carga]] = r17
        for codigo in PIS_DEL_PLAN:
            d.execute("INSERT INTO abet.mejora_declaracion_pi (declaracion_id, pi_id, carga_id, tipo, causa, accion,"
                      " logro_pct, meta_pct, semaforo) VALUES (%s, %s, %s, 'OPORTUNIDAD_MEJORA', %s, %s, 50.0, 70.0, 'ROJO')",
                      (r17, ids["pi"][codigo], carga_id, f"Causa de la sección {numero} en el PI {codigo}",
                       f"Acción de la sección {numero} en el PI {codigo}"))
    ctx.extras["ids"] = ids


def _borrador(ctx: Escenario, con_pi: bool = False) -> None:
    ids = _ids(ctx)
    ctx.api.dueno.execute("INSERT INTO abet.r18_borrador (periodo_id, asignatura_id, version, actualizado_por)"
                          " VALUES (%s, %s, 1, %s)", (ids["periodo"], ids["asignatura"]["999001"], ids["usuario"]))
    if con_pi:
        ctx.api.dueno.execute(
            "INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, causa, accion) VALUES (%s, %s, %s, %s, %s)",
            (ids["periodo"], ids["asignatura"]["999001"], ids["pi"]["1.1"], "Causa del borrador del curso",
             "Acción del borrador del curso"))


def _declaracion(ctx: Escenario, rotulo: int, asignatura: str, con_pi: bool = False) -> None:
    ids = _ids(ctx)
    ids["decl"][rotulo] = ctx.api.dueno.execute(
        "INSERT INTO abet.r18_declaracion (periodo_id, asignatura_id, version_borrador, declarada_por)"
        " VALUES (%s, %s, 1, %s) RETURNING declaracion_id",
        (ids["periodo"], ids["asignatura"][asignatura], ids["usuario"])).fetchone()[0]
    if con_pi:
        for codigo in PIS_DEL_PLAN:
            ctx.api.dueno.execute(
                "INSERT INTO abet.r18_declaracion_pi (declaracion_id, pi_id, periodo_id, asignatura_id, tipo, causa, accion,"
                " logro_pct, meta_pct, semaforo) VALUES (%s, %s, %s, %s, 'OPORTUNIDAD_MEJORA', %s, %s, 55.0, 70.0, 'ROJO')",
                (ids["decl"][rotulo], ids["pi"][codigo], ids["periodo"], ids["asignatura"][asignatura],
                 f"Causa del curso en el PI {codigo}", f"Acción del curso en el PI {codigo}"))


def _foto(ctx: Escenario, rotulo: int = 1) -> None:
    for numero in CURSOS["999001"][1]:
        _insertar_seccion(ctx, rotulo, "999001", ("999001", numero), CARGAS[("999001", numero)])


def _insertar_seccion(ctx: Escenario, rotulo: int, asignatura: str, seccion: tuple[str, str], carga: int,
                      mejora: int | None = None, mejora_nula: bool = False) -> None:
    """INSERT en abet.r18_declaracion_seccion con la carrera de la carga, que es AMB en toda la siembra."""
    ids = _ids(ctx)
    ctx.api.dueno.execute(
        "INSERT INTO abet.r18_declaracion_seccion (declaracion_id, periodo_id, asignatura_id, seccion_id, carga_id,"
        " carrera_id, mejora_declaracion_id) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (ids["decl"][rotulo], ids["periodo"], ids["asignatura"][asignatura], ids["seccion"][seccion], ids["carga"][carga],
         ids["carrera"], None if mejora_nula else ids["r17"][mejora if mejora is not None else R17[carga]]))


def _intentar(ctx: Escenario, consulta: str, parametros: tuple[Any, ...] | None = None) -> None:
    """Ejecuta la sentencia con la conexión del dueño y guarda el error de la base, si la rechaza."""
    ctx.error_directo = None
    ctx.extras["filas_antes"] = {tabla: ctx.uno(f"SELECT count(*) FROM abet.{tabla}") for tabla in TABLAS}
    try:
        ctx.api.dueno.execute(consulta, parametros)
    except psycopg.Error as falla:
        ctx.error_directo = falla


def _conexion_del_rol(ctx: Escenario, rol: str) -> psycopg.Connection:
    return ctx.pila.enter_context(psycopg.connect(make_conninfo(ctx.api.base.conexion, user=rol), autocommit=True))


def _sqlstate(conexion: psycopg.Connection, consulta: str) -> str | None:
    """SQLSTATE con el que la base responde a la sentencia, o None si la acepta. Una sentencia aceptada se deshace."""
    conexion.autocommit = False
    try:
        conexion.execute(consulta)
    except psycopg.Error as falla:
        return falla.sqlstate
    finally:
        conexion.rollback()
        conexion.autocommit = True
    return None


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given("que la base V1_18 tiene la carga 501 con su declaración 701 del R-17 en 999001")
def _base_v1_18_con_la_carga_501(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_19")
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NULL") is True
    _sembrar_cursos(ctx)
    ids = _ids(ctx)
    assert ids["carga"][501] and ids["r17"][701]
    ctx.extras["fila_701"] = ctx.uno("SELECT d::text FROM abet.mejora_declaracion d WHERE declaracion_id = %s", ids["r17"][701])


@given("que la base V1_18 trae el comentario de acceso.usuario_autorizado.nombre de V1_16, que dice que solo sale en D10 del R-17")
def _base_v1_18_con_el_comentario_de_v1_16(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_19")
    comentario = _comentario_del_nombre(ctx)
    assert "solo sale en D10 de la hoja «Cursos de Carrera» del R-17" in comentario
    ctx.extras["comentario_antes"] = comentario


@given("que la base V1_19 sin V1_19_1 tiene el borrador versión 1 y la declaración 1 con su foto de 999001 en 2026-2")
def _base_v1_19_sin_v1_19_1(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_19_1")
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NOT NULL") is True
    assert ctx.filas("SELECT column_name FROM information_schema.columns WHERE table_schema = 'abet'"
                     " AND table_name LIKE 'r18\\_%' AND column_name LIKE 'categorias%'") == []
    _sembrar_cursos(ctx)
    _borrador(ctx, con_pi=True)
    _declaracion(ctx, 1, "999001", con_pi=True)
    _foto(ctx)


@given(parsers.re(r"que la base V1_19_1 tiene (?P<resto>.+)"))
def _base_v1_19_1_con(ctx: Escenario, resto: str) -> None:
    """Base con todas las migraciones, la siembra y lo que el texto pide, sin filas de PI, que cada escenario escribe a su modo."""
    ctx.crear_base("periodo")
    assert ctx.filas("SELECT column_name FROM information_schema.columns WHERE table_schema = 'abet'"
                     " AND table_name LIKE 'r18\\_%' AND column_name LIKE 'categorias%' ORDER BY table_name, column_name") == [
        ("categorias_accion",), ("categorias_causa",), ("categorias_accion",), ("categorias_causa",)]
    _sembrar_cursos(ctx)
    if "borrador versión 1" in resto:
        _borrador(ctx)
    if "declaración 1" in resto:
        _declaracion(ctx, 1, "999001")


@given("que la base está en V1_19 sin V1_19_1")
def _base_esta_en_v1_19_sin_v1_19_1(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_19_1")
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador_pi') IS NOT NULL") is True
    assert ctx.filas("SELECT column_name FROM information_schema.columns WHERE table_schema = 'abet'"
                     " AND table_name = 'r18_borrador_pi' AND column_name LIKE 'categorias%'") == []


@given("que la base está en V1_18")
def _base_esta_en_v1_18(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_19")
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NULL") is True
    ctx.extras["en_v1_18"] = True


@given(parsers.re(r"que la base V1_19 tiene (?P<resto>.+)"))
def _base_v1_19_con(ctx: Escenario, resto: str) -> None:
    """Base completa con la siembra y, según el texto, el borrador, las declaraciones, la foto y lo que el dueño prepara."""
    ctx.crear_base("periodo")
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NOT NULL") is True
    _sembrar_cursos(ctx)
    cuerpo, _, preparacion = resto.partition(", y el dueño de la base ")
    con_foto = "foto" in cuerpo
    if "borrador versión 1" in cuerpo:
        _borrador(ctx, con_pi=con_foto)
    if "declaración 1" in cuerpo:
        _declaracion(ctx, 1, "999001", con_pi=con_foto)
    if "declaración 2 de 999002" in cuerpo:
        _declaracion(ctx, 2, "999002")
    if con_foto:
        _foto(ctx)
    if "ningún borrador de 999002" in cuerpo:
        assert ctx.uno("SELECT count(*) FROM abet.r18_borrador WHERE asignatura_id = %s", _ids(ctx)["asignatura"]["999002"]) == 0
    if "cargas 501, 502 y 503 con las declaraciones 701, 702 y 703" in cuerpo:
        assert sorted(_ids(ctx)["r17"]) == [701, 702, 703, 801]
    if preparacion:
        _preparar(ctx, preparacion)


def _preparar(ctx: Escenario, preparacion: str) -> None:
    d, ids = ctx.api.dueno, _ids(ctx)
    if preparacion == "borra las tres filas de abet.r18_declaracion_seccion de la declaración 1":
        d.execute("DELETE FROM abet.r18_declaracion_seccion WHERE declaracion_id = %s", (ids["decl"][1],))
    elif preparacion == "suelta ck_r18_declaracion_pi_sin_codigos y escribe «Falta del alumno 99000003»":
        d.execute("ALTER TABLE abet.r18_declaracion_pi DROP CONSTRAINT ck_r18_declaracion_pi_sin_codigos")
        d.execute("UPDATE abet.r18_declaracion_pi SET causa = 'Falta del alumno 99000003' WHERE declaracion_id = %s AND pi_id = %s",
                  (ids["decl"][1], ids["pi"]["1.1"]))
    else:
        raise AssertionError(f"preparación no prevista: {preparacion}")


@given("que la base V1_19 y db/plataforma/neon/crear_rol_app.sql corrido para el rol abet_app")
def _base_v1_19_con_el_rol(ctx: Escenario) -> None:
    # tests/base_desechable.py corre crear_rol_app.sql con un rol desechable en cada base, porque abet_app sería un rol
    # del clúster y chocaría entre bases; el archivo es el mismo y el rol hace de abet_app.
    ctx.crear_base("periodo")
    assert ctx.api.base.rol_app is not None
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NOT NULL") is True


@given("que abet_app tiene además UPDATE de categorias_causa en abet.r18_declaracion_pi")
def _permiso_de_mas_en_las_listas(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    ctx.extras["variante"] = f"GRANT UPDATE (categorias_causa) ON abet.r18_declaracion_pi TO {ctx.api.base.rol_app};\n"


@given("que abet_app tiene además UPDATE de causa en abet.r18_declaracion_pi")
def _permiso_de_mas(ctx: Escenario) -> None:
    ctx.crear_base("periodo")
    # El archivo empieza por revocar todo, así que un permiso anterior no sobreviviría: se agrega a una copia, antes de su
    # comprobación final.
    ctx.extras["variante"] = f"GRANT UPDATE (causa) ON abet.r18_declaracion_pi TO {ctx.api.base.rol_app};\n"


@given("que db/pruebas/pruebas.sql define Q26 en su lista de consultas de ceros")
def _pruebas_define_q26(ctx: Escenario) -> None:
    pruebas = PRUEBAS_SQL.read_text(encoding="utf-8")
    lista = pruebas.split("CREATE TEMP TABLE control_cero", 1)[1].split("CREATE TEMP TABLE control_informativo", 1)[0]
    ids = re.findall(r"^\('(Q[0-9]{2})', '", lista, flags=re.M)
    assert ids == [f"Q{n:02d}" for n in (*range(1, 15), *range(16, 25), 26, 27, 28, 29, 30)], ids
    ctx.extras["pruebas"] = pruebas


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

def _psql(ctx: Escenario, archivo: Path, *variables: str, usuario: str | None = None, transaccion: bool = False,
          formato: tuple[str, ...] = ()) -> subprocess.CompletedProcess[str]:
    entorno = ctx.plantillas.base_desechable._entorno()
    if usuario is not None:
        entorno["PGUSER"] = usuario
    argumentos = [parte for variable in variables for parte in ("-v", variable)]
    return subprocess.run([entorno.get("PSQL", "psql"), "-X", "-q", "-v", "ON_ERROR_STOP=1", *(["-1"] if transaccion else []),
                           *formato, *argumentos, "-d", ctx.api.base.nombre, "-f", str(archivo)],
                          env=entorno, capture_output=True, text=True, check=False, timeout=300)


@when("se aplica la migración V1_19")
def _se_aplica_v1_19(ctx: Escenario) -> None:
    ctx.extras["migracion"] = _psql(ctx, V1_19, transaccion=True)


@when("se aplica la migración V1_19_1")
def _se_aplica_v1_19_1(ctx: Escenario) -> None:
    ctx.extras["migracion"] = _psql(ctx, V1_19_1, transaccion=True)


def _fila_del_borrador_pi(ctx: Escenario, causa: str | None, accion: str | None) -> None:
    ids = _ids(ctx)
    _intentar(ctx, "INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, causa, accion) VALUES (%s, %s, %s, %s, %s)",
              (ids["periodo"], ids["asignatura"]["999001"], ids["pi"]["1.1"], causa, accion))


def _fila_de_la_declaracion_pi(ctx: Escenario, pi: str, tipo: str, semaforo: str | None, causa: str = "Causa válida del curso",
                               accion: str = "Acción válida del curso", declaracion: int = 1, asignatura: str = "999001",
                               literal: dict[str, str] | None = None) -> None:
    """INSERT en abet.r18_declaracion_pi. Un valor de `literal` se escribe como SQL tal cual, que es como lo trae el .feature."""
    ids = _ids(ctx)
    columnas = {"declaracion_id": "%s", "pi_id": "%s", "periodo_id": "%s", "asignatura_id": "%s", "tipo": "%s", "causa": "%s",
                "accion": "%s", "logro_pct": "50.0", "meta_pct": "70.0", "semaforo": "%s"}
    valores: dict[str, Any] = {"declaracion_id": ids["decl"][declaracion], "pi_id": ids["pi"][pi], "periodo_id": ids["periodo"],
                               "asignatura_id": ids["asignatura"][asignatura], "tipo": tipo, "causa": causa, "accion": accion,
                               "semaforo": semaforo}
    parametros: list[Any] = []
    for columna, valor in (literal or {}).items():
        columnas.setdefault(columna, valor)
    for columna in columnas:
        if literal and columna in literal:
            columnas[columna] = literal[columna]
        elif columna in valores:
            parametros.append(valores[columna])
    _intentar(ctx, f"INSERT INTO abet.r18_declaracion_pi ({', '.join(columnas)}) VALUES ({', '.join(columnas.values())})",
              tuple(parametros))


def _por_campo(ctx: Escenario, tabla: str, campo: str, valor: str) -> None:
    """INSERT con un campo igual a un literal SQL del .feature (entre comillas simples, con o sin U&, o un número)."""
    ids = _ids(ctx)
    if tabla == "abet.r18_borrador_pi":
        assert campo in ("causa", "accion", "categorias_causa", "categorias_accion"), campo
        _intentar(ctx, f"INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, {campo}) VALUES (%s, %s, %s, {valor})",
                  (ids["periodo"], ids["asignatura"]["999001"], ids["pi"]["1.1"]))
    elif tabla == "abet.r18_declaracion_pi":
        _fila_de_la_declaracion_pi(ctx, "1.1", "OPORTUNIDAD_MEJORA", "ROJO", literal={campo: valor})
    elif tabla == "abet.r18_borrador":
        assert campo == "version", campo
        # Se escribe en 999002, que no tiene borrador, así que ninguna otra restricción se adelanta a la de la versión.
        _intentar(ctx, f"INSERT INTO abet.r18_borrador (periodo_id, asignatura_id, version, actualizado_por) VALUES (%s, %s, {valor}, %s)",
                  (ids["periodo"], ids["asignatura"]["999002"], ids["usuario"]))
    elif tabla == "abet.r18_declaracion":
        assert campo == "version_borrador", campo
        _intentar(ctx, f"INSERT INTO abet.r18_declaracion (periodo_id, asignatura_id, version_borrador, declarada_por) VALUES (%s, %s, {valor}, %s)",
                  (ids["periodo"], ids["asignatura"]["999002"], ids["usuario"]))
    else:
        raise AssertionError(f"tabla no prevista: {tabla}")


def _por_las_dos_listas(ctx: Escenario, tabla: str, causa: str, accion: str) -> None:
    """INSERT con las dos listas de categorías como literales SQL del .feature, en el PI 1.1 de 999001."""
    ids = _ids(ctx)
    if tabla == "abet.r18_borrador_pi":
        _intentar(ctx, "INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, categorias_causa, categorias_accion)"
                       f" VALUES (%s, %s, %s, {causa}, {accion})",
                  (ids["periodo"], ids["asignatura"]["999001"], ids["pi"]["1.1"]))
    else:
        assert tabla == "abet.r18_declaracion_pi", tabla
        _fila_de_la_declaracion_pi(ctx, "1.1", "OPORTUNIDAD_MEJORA", "ROJO",
                                   literal={"categorias_causa": causa, "categorias_accion": accion})


def _la_fila(ctx: Escenario, tabla: str, fila: str) -> None:
    """Las filas de lenguaje natural de los escenarios 3, 4 y 6, cada una con la única restricción que debe fallar."""
    ids = _ids(ctx)
    if (m := re.fullmatch(r"el PI 2\.1 con tipo (\w+), semáforo (\w+), logro 50,0 y meta 70,0", fila)):
        _fila_de_la_declaracion_pi(ctx, "2.1", m[1], None if m[2] == "nulo" else m[2])
    elif fila == "el PI 3.1 en el borrador de 999001":
        _fila_del_borrador_pi_de(ctx, "3.1", "999001")
    elif fila == "el PI 3.1 en la declaración 1 de 999001":
        _fila_de_la_declaracion_pi(ctx, "3.1", "OPORTUNIDAD_MEJORA", "ROJO")
    elif fila == "el PI 1.1 de 999002, que no tiene borrador":
        _fila_del_borrador_pi_de(ctx, "1.1", "999002")
    elif fila == "el PI 1.1 de la declaración 1 de 999001 con la asignatura 999002":
        _fila_de_la_declaracion_pi(ctx, "1.1", "OPORTUNIDAD_MEJORA", "ROJO", asignatura="999002")
    elif fila == "la declaración 1, la sección 901 de 999002, su carga 601 y su declaración 801":
        # La asignatura de la fila es la de la declaración, así que solo la sección (901 de 999002) está fuera de ella.
        _intentar_seccion(ctx, 1, "999001", ("999002", "901"), 601, 801)
    elif fila == "la declaración 1, la sección 902, la carga 501 de la 901 y la declaración 701":
        _intentar_seccion(ctx, 1, "999001", ("999001", "902"), 501, 701)
    elif fila == "la declaración 1, la sección 902, su carga 502 y la declaración 701 de la carga 501":
        _intentar_seccion(ctx, 1, "999001", ("999001", "902"), 502, 701)
    elif fila == "la declaración 2 de 999002, la sección 901 de 999001, su carga 501 y su declaración 701":
        # La asignatura de la fila es la de la sección 901 de 999001, así que solo la declaración 2 es de otro curso.
        _intentar_seccion(ctx, 2, "999001", ("999001", "901"), 501, 701)
    elif fila == "la declaración 1 con la sección 901 por segunda vez":
        _insertar_seccion(ctx, 1, "999001", ("999001", "901"), 501)
        _intentar_seccion(ctx, 1, "999001", ("999001", "901"), 501, 701)
    elif fila == "la declaración 1, la sección 901, su carga 501 y mejora_declaracion_id nulo":
        _intentar_seccion(ctx, 1, "999001", ("999001", "901"), 501, mejora_nula=True)
    else:
        raise AssertionError(f"fila no prevista en {tabla}: {fila}")


def _fila_del_borrador_pi_de(ctx: Escenario, pi: str, asignatura: str) -> None:
    ids = _ids(ctx)
    _intentar(ctx, "INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, causa, accion) VALUES (%s, %s, %s, %s, %s)",
              (ids["periodo"], ids["asignatura"][asignatura], ids["pi"][pi], "Causa válida del curso", "Acción válida del curso"))


def _intentar_seccion(ctx: Escenario, rotulo: int, asignatura: str, seccion: tuple[str, str], carga: int,
                      mejora: int | None = None, mejora_nula: bool = False) -> None:
    ctx.error_directo = None
    ctx.extras["filas_antes"] = {tabla: ctx.uno(f"SELECT count(*) FROM abet.{tabla}") for tabla in TABLAS}
    try:
        _insertar_seccion(ctx, rotulo, asignatura, seccion, carga, mejora, mejora_nula)
    except psycopg.Error as falla:
        ctx.error_directo = falla


@when(parsers.re(r"un INSERT en (?P<tabla>abet\.r18_[a-z_]+) trae (?P<resto>.+)"))
def _insert_que_trae(ctx: Escenario, tabla: str, resto: str) -> None:
    if (m := re.fullmatch(r"(causa|accion|tipo|semaforo|version|version_borrador|categorias_causa|categorias_accion) igual a (.+)", resto)):
        _por_campo(ctx, tabla, m[1], m[2])
    elif (m := re.fullmatch(r"categorias_causa ('[^']*') y categorias_accion ('[^']*')", resto)):
        _por_las_dos_listas(ctx, tabla, m[1], m[2])
    else:
        _la_fila(ctx, tabla, resto)


@when("se insertan en abet.r18_declaracion_seccion las filas 901 con 501 y 701, 902 con 502 y 702, y 903 con 503 y 703")
def _se_insertan_las_tres_filas(ctx: Escenario) -> None:
    ctx.error_directo = None
    ctx.extras["filas_antes"] = {tabla: ctx.uno(f"SELECT count(*) FROM abet.{tabla}") for tabla in TABLAS}
    try:
        for numero, carga, mejora in (("901", 501, 701), ("902", 502, 702), ("903", 503, 703)):
            _insertar_seccion(ctx, 1, "999001", ("999001", numero), carga, mejora)
    except psycopg.Error as falla:
        ctx.error_directo = falla


@when(parsers.re(r"abet_app ejecuta (?P<sentencia>.+)"))
def _abet_app_ejecuta(ctx: Escenario, sentencia: str) -> None:
    ctx.extras["filas_antes"] = {tabla: ctx.uno(f"SELECT count(*) FROM abet.{tabla}") for tabla in TABLAS}
    ctx.extras["causas_antes"] = ctx.filas("SELECT causa FROM abet.r18_declaracion_pi ORDER BY declaracion_id, pi_id")
    ctx.extras["sqlstate"] = _sqlstate(_conexion_del_rol(ctx, ctx.api.base.rol_app), sentencia)


def _foto_de_permisos(ctx: Escenario) -> list[tuple[Any, ...]]:
    """Permisos del rol sobre cada columna de abet y acceso, con SELECT, INSERT, UPDATE, DELETE y TRUNCATE de su tabla."""
    rol = ctx.api.base.rol_app
    return ctx.filas(
        "SELECT n.nspname, c.relname, a.attname, has_column_privilege(%s, c.oid, a.attnum, 'SELECT'),"
        " has_column_privilege(%s, c.oid, a.attnum, 'INSERT'), has_column_privilege(%s, c.oid, a.attnum, 'UPDATE'),"
        " has_table_privilege(%s, c.oid, 'DELETE'), has_table_privilege(%s, c.oid, 'TRUNCATE')"
        " FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p') AND a.attnum > 0 AND NOT a.attisdropped"
        " ORDER BY 1, 2, 3", rol, rol, rol, rol, rol)


@when("se aplica db/plataforma/neon/crear_rol_app.sql")
def _se_aplica_crear_rol_app(ctx: Escenario) -> None:
    rol = ctx.api.base.rol_app
    ctx.extras["permisos_antes"] = _foto_de_permisos(ctx)
    archivo = ROL_APP
    if "variante" in ctx.extras:
        texto = ROL_APP.read_text(encoding="utf-8")
        ancla = "-- Comprobación final."
        assert texto.count(ancla) == 1
        archivo = ctx.request.getfixturevalue("tmp_path") / "crear_rol_app_con_un_permiso_de_mas.sql"
        archivo.write_text(texto.replace(ancla, ctx.extras["variante"] + ancla), encoding="utf-8")
    ctx.extras["corrida"] = _psql(ctx, archivo, f"rol_app={rol}")
    ctx.extras["permisos_despues"] = _foto_de_permisos(ctx)


def _correr_controles(ctx: Escenario) -> None:
    # crear_roles_lectura.sql se repite sin riesgo y deja a abet_respaldo con SELECT sobre las tablas que la copia ya tiene.
    for plugin in ctx.request.config.pluginmanager.get_plugins():
        if (getattr(plugin, "__file__", "") or "").endswith("aceptacion/pasos/conftest.py"):
            plugin.correr_guion(ctx.api.dueno, ROLES_DE_LECTURA, {})
            break
    else:
        raise AssertionError("no se encuentra tests/aceptacion/pasos/conftest.py")
    ctx.extras["corrida"] = _psql(ctx, CONTROLES, usuario="abet_respaldo", formato=("-A",))


@when("abet_respaldo corre db/plataforma/neon/controles_neon.sql")
def _abet_respaldo_corre_controles(ctx: Escenario) -> None:
    _correr_controles(ctx)


def _bloque_de(salida: str, control: str) -> tuple[list[str], list[list[str]]]:
    """Columnas y filas que imprime psql -A para el control, entre su «\\echo» y la línea «(N rows)»."""
    lineas = salida.splitlines()
    inicio = next(i for i, linea in enumerate(lineas) if linea.startswith(f"{control}."))
    fin = next(i for i in range(inicio + 1, len(lineas)) if re.fullmatch(r"\([0-9]+ (?:rows?|filas?)\)", lineas[i]))
    cuerpo = lineas[inicio + 1:fin]
    return cuerpo[0].split("|"), [linea.split("|") for linea in cuerpo[1:]]


@when("la prueba compara el bloque de Q26 de db/plataforma/neon/controles_neon.sql con el de pruebas.sql")
def _compara_los_bloques(ctx: Escenario) -> None:
    controles = CONTROLES.read_text(encoding="utf-8")
    pruebas = ctx.extras["pruebas"]
    de_controles = re.search(r"\\echo 'Q26\.[^\n]*\n(.*?)\n\\set q26 :ROW_COUNT\n", controles, flags=re.S)
    de_pruebas = re.search(r"^\('Q26', '[^\n]*', \$q\$\n(.*?)\n\$q\$\)", pruebas, flags=re.S | re.M)
    assert de_controles is not None and de_pruebas is not None, "falta el bloque de Q26 en uno de los dos archivos"
    ctx.extras["controles"] = controles
    ctx.extras["bloque_de_controles"] = re.sub(r"\s+", " ", de_controles[1]).strip()
    ctx.extras["bloque_de_pruebas"] = re.sub(r"\s+", " ", de_pruebas[1]).strip() + ";"


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, escenarios 1 a 7
# ---------------------------------------------------------------------------------------------------------------------

@then("existen abet.r18_borrador, abet.r18_borrador_pi, abet.r18_declaracion, abet.r18_declaracion_pi y abet.r18_declaracion_seccion")
def _existen_las_cinco(ctx: Escenario) -> None:
    corrida = ctx.extras["migracion"]
    assert corrida.returncode == 0, corrida.stderr
    assert [tabla for tabla in TABLAS if ctx.uno("SELECT to_regclass(%s) IS NOT NULL", f"abet.{tabla}")] == list(TABLAS)


@then("abet.mejora_declaracion conserva su fila 701 con la misma versión y la misma fecha")
def _conserva_la_fila_701(ctx: Escenario) -> None:
    ahora = ctx.uno("SELECT d::text FROM abet.mejora_declaracion d WHERE declaracion_id = %s", _ids(ctx)["r17"][701])
    assert ahora == ctx.extras["fila_701"]
    assert ctx.uno("SELECT version_borrador FROM abet.mejora_declaracion WHERE declaracion_id = %s", _ids(ctx)["r17"][701]) == 1


@then("solo abet.r18_declaracion_seccion trae una columna carga_id")
def _solo_la_foto_trae_carga_id(ctx: Escenario) -> None:
    assert ctx.filas("SELECT table_name FROM information_schema.columns WHERE table_schema = 'abet' AND column_name = 'carga_id'"
                     " AND table_name LIKE 'r18\\_%' ORDER BY 1") == [("r18_declaracion_seccion",)]


@then("ninguna de las cinco tablas trae una columna cuyo nombre empiece por categorias")
def _sin_columnas_de_categorias(ctx: Escenario) -> None:
    assert ctx.filas("SELECT table_name, column_name FROM information_schema.columns WHERE table_schema = 'abet'"
                     " AND table_name LIKE 'r18\\_%' AND column_name LIKE 'categorias%'") == []
    # La comparación vale algo solo si las tablas traen columnas.
    assert ctx.uno("SELECT count(*) FROM information_schema.columns WHERE table_schema = 'abet' AND table_name LIKE 'r18\\_%'") > 15


@then("abet.r18_borrador_pi y abet.r18_declaracion_pi traen las columnas categorias_causa y categorias_accion, de tipo text[], no nulas y con "
      "valor por defecto vacío")
def _traen_las_dos_listas(ctx: Escenario) -> None:
    corrida = ctx.extras["migracion"]
    assert corrida.returncode == 0, corrida.stderr
    filas = ctx.filas("SELECT table_name, column_name, udt_name, is_nullable, column_default FROM information_schema.columns"
                      " WHERE table_schema = 'abet' AND table_name IN ('r18_borrador_pi', 'r18_declaracion_pi')"
                      " AND column_name LIKE 'categorias%' ORDER BY table_name, column_name")
    assert filas == [(tabla, columna, "_text", "NO", "'{}'::text[]")
                     for tabla in ("r18_borrador_pi", "r18_declaracion_pi") for columna in ("categorias_accion", "categorias_causa")], filas


@then("las filas anteriores de las dos tablas conservan su causa y su acción y traen las dos listas vacías")
def _las_filas_anteriores_siguen(ctx: Escenario) -> None:
    assert ctx.filas("SELECT causa, accion, categorias_causa, categorias_accion FROM abet.r18_borrador_pi") == [
        ("Causa del borrador del curso", "Acción del borrador del curso", [], [])]
    assert ctx.filas("SELECT causa, accion, categorias_causa, categorias_accion FROM abet.r18_declaracion_pi ORDER BY pi_id") == [
        ("Causa del curso en el PI 1.1", "Acción del curso en el PI 1.1", [], []),
        ("Causa del curso en el PI 2.1", "Acción del curso en el PI 2.1", [], [])]


@then("las otras tres tablas de V1_19 no traen ninguna columna cuyo nombre empiece por categorias")
def _las_otras_tres_sin_listas(ctx: Escenario) -> None:
    assert ctx.filas("SELECT DISTINCT table_name FROM information_schema.columns WHERE table_schema = 'abet'"
                     " AND table_name LIKE 'r18\\_%' AND column_name LIKE 'categorias%' ORDER BY 1") == [
        ("r18_borrador_pi",), ("r18_declaracion_pi",)]
    assert ctx.uno("SELECT count(DISTINCT table_name) FROM information_schema.columns WHERE table_schema = 'abet'"
                   " AND table_name LIKE 'r18\\_%'") == 5


@then("el comentario de cada columna nueva dice que la lista queda vacía mientras la coordinación del curso no clasifica")
def _el_comentario_de_las_listas(ctx: Escenario) -> None:
    comentarios = ctx.filas(
        "SELECT c.relname, a.attname, col_description(c.oid, a.attnum) FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid"
        " WHERE c.relname IN ('r18_borrador_pi', 'r18_declaracion_pi') AND a.attname LIKE 'categorias%' AND NOT a.attisdropped"
        " ORDER BY 1, 2")
    assert len(comentarios) == 4, comentarios
    for _, columna, comentario in comentarios:
        assert comentario and "vacía mientras la coordinación del curso no clasifica" in comentario, (columna, comentario)


@then(parsers.re(r"la base admite la fila del borrador con categorias_causa \{ALUMNOS\} y categorias_accion vacía"))
def _admite_la_fila_del_borrador(ctx: Escenario) -> None:
    assert ctx.error_directo is None, str(ctx.error_directo)
    assert ctx.filas("SELECT categorias_causa, categorias_accion FROM abet.r18_borrador_pi") == [(["ALUMNOS"], [])]


@then(parsers.re(r"la base responde con la violación de (?P<restriccion>.+)"))
def _violacion_de(ctx: Escenario, restriccion: str) -> None:
    falla = ctx.error_directo
    assert falla is not None, "la base admitió una fila que debía rechazar"
    if restriccion == "not null de mejora_declaracion_id":
        assert falla.sqlstate == VIOLACION_DE_NULO and falla.diag.column_name == "mejora_declaracion_id", falla
    else:
        assert falla.diag.constraint_name == restriccion, f"{falla.diag.constraint_name}: {falla}"
        assert falla.sqlstate == SQLSTATE_POR_PREFIJO[restriccion[:3]], falla.sqlstate
    # Una fila rechazada no deja nada en las cinco tablas.
    assert {tabla: ctx.uno(f"SELECT count(*) FROM abet.{tabla}") for tabla in TABLAS} == ctx.extras["filas_antes"]


@then("la base admite la fila")
def _admite_la_fila(ctx: Escenario) -> None:
    assert ctx.error_directo is None, str(ctx.error_directo)
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion_pi") == ctx.extras["filas_antes"]["r18_declaracion_pi"] + 1


@then("la base admite las tres filas")
def _admite_las_tres_filas(ctx: Escenario) -> None:
    assert ctx.error_directo is None, str(ctx.error_directo)
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion_seccion WHERE declaracion_id = %s", _ids(ctx)["decl"][1]) == 3
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion_seccion") == ctx.extras["filas_antes"]["r18_declaracion_seccion"] + 3


@then("cada fila trae la carrera AMB de su carga")
def _cada_fila_trae_la_carrera_amb(ctx: Escenario) -> None:
    filas = ctx.filas("SELECT s.carrera_id, c.carrera_id, k.codigo FROM abet.r18_declaracion_seccion s"
                      " JOIN abet.carga c ON c.carga_id = s.carga_id JOIN abet.carrera k ON k.carrera_id = s.carrera_id")
    assert len(filas) == 3 and all(fila[0] == fila[1] and fila[2] == "AMB" for fila in filas), filas


def _comentario_del_nombre(ctx: Escenario) -> str:
    return ctx.uno("SELECT col_description('acceso.usuario_autorizado'::regclass, a.attnum) FROM pg_attribute a"
                   " WHERE a.attrelid = 'acceso.usuario_autorizado'::regclass AND a.attname = 'nombre'")


@then("el comentario de la columna dice que el nombre sale en D10 de «Cursos de Carrera» del R-17 y en D13 de «I_y_II» del R-18 oficial")
def _comentario_dice_d10_y_d13(ctx: Escenario) -> None:
    assert ctx.extras["migracion"].returncode == 0, ctx.extras["migracion"].stderr
    comentario = _comentario_del_nombre(ctx)
    assert comentario != ctx.extras["comentario_antes"]
    assert re.search(r"D10 de (?:la hoja )?«Cursos de Carrera» del R-17", comentario), comentario
    assert re.search(r"D13 de (?:la hoja )?«I_y_II» del R-18 oficial", comentario), comentario
    # El comentario de V1_16 sigue como estaba en su archivo, y el nuevo ya no dice que el nombre salga solo en D10.
    assert "solo sale en D10" in V1_16.read_text(encoding="utf-8")
    assert "solo sale en D10" not in comentario


@then("el comentario sigue diciendo que el nombre es un dato personal y que la aplicación solo lo lee")
def _comentario_sigue_diciendo_dato_personal(ctx: Escenario) -> None:
    comentario = _comentario_del_nombre(ctx)
    assert "Es un dato personal" in comentario
    assert "la aplicación solo lo lee" in comentario


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, permisos de abet_app (escenarios 8 a 11)
# ---------------------------------------------------------------------------------------------------------------------

def _columnas_con(ctx: Escenario, tabla: str, permiso: str) -> list[str]:
    rol = ctx.api.base.rol_app
    return [fila[0] for fila in ctx.filas(
        "SELECT a.attname FROM pg_attribute a WHERE a.attrelid = %s::regclass AND a.attnum > 0 AND NOT a.attisdropped"
        " AND has_column_privilege(%s, a.attrelid, a.attnum, %s) ORDER BY a.attnum", f"abet.{tabla}", rol, permiso)]


@then("abet_app tiene SELECT en las cinco tablas de V1_19")
def _app_lee_las_cinco(ctx: Escenario) -> None:
    rol = ctx.api.base.rol_app
    assert [tabla for tabla in TABLAS if ctx.uno("SELECT has_table_privilege(%s, %s, 'SELECT')", rol, f"abet.{tabla}")] == list(TABLAS)


@then("abet_app tiene INSERT de periodo_id, asignatura_id, version y actualizado_por, y UPDATE de version, actualizado_en y "
      "actualizado_por, en abet.r18_borrador")
def _app_escribe_el_borrador(ctx: Escenario) -> None:
    assert ctx.uno("SELECT has_table_privilege(%s, 'abet.r18_borrador', 'INSERT')", ctx.api.base.rol_app) is False
    assert _columnas_con(ctx, "r18_borrador", "INSERT") == ["periodo_id", "asignatura_id", "version", "actualizado_por"]
    assert _columnas_con(ctx, "r18_borrador", "UPDATE") == ["version", "actualizado_en", "actualizado_por"]


@then("abet_app tiene INSERT de periodo_id, asignatura_id, pi_id, causa, accion, categorias_causa y categorias_accion, y UPDATE de "
      "causa, accion, categorias_causa y categorias_accion, en abet.r18_borrador_pi")
def _app_escribe_el_borrador_pi(ctx: Escenario) -> None:
    # Enmienda del 2026-12-11 (K1). Antes eran cinco columnas de INSERT y dos de UPDATE, sin las listas.
    assert ctx.uno("SELECT has_table_privilege(%s, 'abet.r18_borrador_pi', 'INSERT')", ctx.api.base.rol_app) is False
    assert _columnas_con(ctx, "r18_borrador_pi", "INSERT") == ["periodo_id", "asignatura_id", "pi_id", "causa", "accion",
                                                               "categorias_causa", "categorias_accion"]
    assert _columnas_con(ctx, "r18_borrador_pi", "UPDATE") == ["causa", "accion", "categorias_causa", "categorias_accion"]


@then("abet_app tiene INSERT de tabla completa en abet.r18_declaracion, abet.r18_declaracion_pi y abet.r18_declaracion_seccion")
def _app_inserta_la_declaracion(ctx: Escenario) -> None:
    rol = ctx.api.base.rol_app
    for tabla in ("r18_declaracion", "r18_declaracion_pi", "r18_declaracion_seccion"):
        assert ctx.uno("SELECT has_table_privilege(%s, %s, 'INSERT')", rol, f"abet.{tabla}") is True, tabla


@then("abet_app no tiene UPDATE, DELETE ni TRUNCATE en esas tres tablas de la declaración")
def _app_no_corrige_la_declaracion(ctx: Escenario) -> None:
    rol = ctx.api.base.rol_app
    for tabla in ("r18_declaracion", "r18_declaracion_pi", "r18_declaracion_seccion"):
        assert ctx.uno("SELECT has_any_column_privilege(%s, %s, 'UPDATE')", rol, f"abet.{tabla}") is False, tabla
        assert ctx.uno("SELECT has_table_privilege(%s, %s, 'DELETE')", rol, f"abet.{tabla}") is False, tabla
        assert ctx.uno("SELECT has_table_privilege(%s, %s, 'TRUNCATE')", rol, f"abet.{tabla}") is False, tabla
    # Y tampoco en las dos del borrador, que se corrigen por columnas y nunca se borran.
    for tabla in ("r18_borrador", "r18_borrador_pi"):
        assert ctx.uno("SELECT has_table_privilege(%s, %s, 'DELETE')", rol, f"abet.{tabla}") is False, tabla
        assert ctx.uno("SELECT has_table_privilege(%s, %s, 'TRUNCATE')", rol, f"abet.{tabla}") is False, tabla


@then("la comprobación final de crear_rol_app.sql termina sin excepción")
def _comprobacion_final_sin_excepcion(ctx: Escenario) -> None:
    corrida = _psql(ctx, ROL_APP, f"rol_app={ctx.api.base.rol_app}")
    assert corrida.returncode == 0, corrida.stderr
    assert "con los permisos de la aplicación" in corrida.stderr


@then("la base responde con permiso denegado y el SQLSTATE 42501")
def _permiso_denegado(ctx: Escenario) -> None:
    assert ctx.extras["sqlstate"] == SIN_PERMISO, ctx.extras["sqlstate"]
    # Lo denegado no cambia nada: las cinco tablas conservan sus filas y la declaración su texto.
    assert {tabla: ctx.uno(f"SELECT count(*) FROM abet.{tabla}") for tabla in TABLAS} == ctx.extras["filas_antes"]
    assert all(ctx.extras["filas_antes"][tabla] > 0 for tabla in TABLAS), ctx.extras["filas_antes"]
    assert ctx.filas("SELECT causa FROM abet.r18_declaracion_pi ORDER BY declaracion_id, pi_id") == ctx.extras["causas_antes"]


@then("el archivo se detiene con un aviso que nombra la columna y no deja ningún cambio")
def _se_detiene_con_un_aviso(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "actualiza otras columnas" in corrida.stderr and "abet.r18_declaracion_pi.causa" in corrida.stderr, corrida.stderr
    assert ctx.extras["permisos_despues"] == ctx.extras["permisos_antes"]
    assert ctx.uno("SELECT has_column_privilege(%s, 'abet.r18_declaracion_pi', 'causa', 'UPDATE')", ctx.api.base.rol_app) is False


@then("el archivo se detiene con un aviso que nombra la columna abet.r18_declaracion_pi.categorias_causa y no deja ningún cambio")
def _se_detiene_por_las_listas(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode != 0
    assert "actualiza otras columnas" in corrida.stderr and "abet.r18_declaracion_pi.categorias_causa" in corrida.stderr, corrida.stderr
    assert ctx.extras["permisos_despues"] == ctx.extras["permisos_antes"]
    assert ctx.uno("SELECT has_column_privilege(%s, 'abet.r18_declaracion_pi', 'categorias_causa', 'UPDATE')",
                   ctx.api.base.rol_app) is False


@then("el archivo termina sin error y abet_app conserva exactamente los permisos de V1_19")
def _termina_sin_error_con_los_permisos_de_v1_19(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr
    assert "con los permisos de la aplicación" in corrida.stderr
    assert ctx.extras["permisos_despues"] == ctx.extras["permisos_antes"]
    assert _columnas_con(ctx, "r18_borrador_pi", "INSERT") == ["periodo_id", "asignatura_id", "pi_id", "causa", "accion"]
    assert _columnas_con(ctx, "r18_borrador_pi", "UPDATE") == ["causa", "accion"]


@then("el archivo no intenta ninguna concesión sobre las listas de categorías del curso, que no existen")
def _no_intenta_concesiones_sobre_las_listas(ctx: Escenario) -> None:
    # Una orden GRANT de una columna que no existe habría detenido el archivo, que corre con ON_ERROR_STOP.
    assert ctx.filas("SELECT 1 FROM information_schema.columns WHERE table_schema = 'abet' AND table_name = 'r18_borrador_pi'"
                     " AND column_name LIKE 'categorias%'") == []
    assert ctx.extras["corrida"].returncode == 0
    texto = ROL_APP.read_text(encoding="utf-8")
    concesion = [pedazo for pedazo in texto.split("\\gexec") if "ON abet.r18_borrador_pi" in pedazo and "categorias_causa" in pedazo]
    assert len(concesion) == 1, concesion
    assert "attname = 'categorias_causa'" in concesion[0] and "to_regclass('abet.r18_borrador_pi')" in concesion[0]


@then("el archivo termina sin error y abet_app conserva exactamente los permisos de la spec 018")
def _termina_sin_error_y_conserva_los_permisos(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr
    assert "con los permisos de la aplicación" in corrida.stderr
    assert ctx.extras["permisos_despues"] == ctx.extras["permisos_antes"]
    rol = ctx.api.base.rol_app
    # Lo que la 018 promete sigue en pie, y ninguna tabla de V1_19 existe ni recibió permiso.
    assert ctx.uno("SELECT has_table_privilege(%s, 'abet.mejora_borrador', 'SELECT')", rol) is True
    assert ctx.uno("SELECT has_function_privilege(%s, 'acceso.activar_cuenta(text, text)', 'EXECUTE')", rol) is True
    assert ctx.uno("SELECT count(*) FROM pg_class WHERE relname LIKE 'r18\\_%'") == 0
    assert not any("r18" in str(fila[1]) for fila in ctx.extras["permisos_despues"])


@then("el archivo no intenta ninguna concesión sobre abet.r18_borrador, que no existe")
def _no_intenta_concesiones(ctx: Escenario) -> None:
    # Una orden GRANT sobre una tabla que no existe habría detenido el archivo, que corre con ON_ERROR_STOP.
    assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NULL") is True
    assert ctx.extras["corrida"].returncode == 0
    # Y toda concesión de V1_19 del archivo va tras la guardia que mira si la tabla existe.
    texto = ROL_APP.read_text(encoding="utf-8")
    concesiones = [linea for linea in texto.splitlines() if "r18_" in linea and "GRANT" in linea]
    assert concesiones, "crear_rol_app.sql no concede nada sobre las tablas de V1_19"
    assert "WHERE to_regclass('abet.r18_borrador') IS NOT NULL \\gexec" in texto


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, Q26 y los controles (escenarios 12 a 15)
# ---------------------------------------------------------------------------------------------------------------------

@then("Q26 devuelve 0 filas")
def _q26_devuelve_cero(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr[-800:] + corrida.stdout[-800:]
    columnas, filas = _bloque_de(corrida.stdout, "Q26")
    assert columnas == ["tabla", "periodo_id", "asignatura_id", "motivo"] and filas == [], (columnas, filas)


@then(parsers.re(r"el RESULTADO dice «(?P<texto>[^»]+)»"))
def _el_resultado_dice(ctx: Escenario, texto: str) -> None:
    salida = ctx.extras["corrida"].stdout.splitlines()
    resultados = [linea for linea in salida if linea.startswith("RESULTADO:")]
    # Desde V1_23 (spec 027, T866) una base que la trae corre también Q27 y su cierre la nombra después de Q26.
    if any(linea.startswith("Q27.") for linea in salida):
        texto = texto.replace("Q16 a Q24 y Q26", "Q16 a Q24, Q26 y Q27")
    # Desde V1_24 (spec 025, T720) una base que la trae corre también Q28 y su cierre nombra «Q26 a Q28».
    if any(linea.startswith("Q28.") for linea in salida):
        texto = texto.replace("Q16 a Q24, Q26 y Q27", "Q16 a Q24 y Q26 a Q28")
    # Desde V1_25 (spec 028, T964) una base que la trae corre también Q29 y su cierre nombra «Q26 a Q29».
    if any(linea.startswith("Q29.") for linea in salida):
        texto = texto.replace("Q26 a Q28", "Q26 a Q29")
    # Desde V1_26 (spec 028, T983) una base que la trae corre también Q30 y su cierre nombra «Q26 a Q30».
    if any(linea.startswith("Q30.") for linea in salida):
        texto = texto.replace("Q26 a Q29", "Q26 a Q30")
    assert resultados == [f"RESULTADO: {texto}"], (resultados, ctx.extras["corrida"].stderr[-500:])


@then("Q25 sigue como informativa y no entra en la suma")
def _q25_informativa(ctx: Escenario) -> None:
    columnas, filas = _bloque_de(ctx.extras["corrida"].stdout, "Q25")
    assert columnas == ["contrasenas_reales_sin_enlace"] and filas == [["0"]], (columnas, filas)
    suma = re.search(r"SELECT \((:q01 [^)]*)\) = 0", CONTROLES.read_text(encoding="utf-8"))
    assert suma is not None and ":q25" not in suma[1] and ":q26" in suma[1] and ":q24" in suma[1]


@then(parsers.re(r"Q26 devuelve 1 fila con el periodo_id y el asignatura_id de 999001 en 2026-2 y el motivo (?P<motivo>[A-Z0-9_]+)"))
def _q26_devuelve_una_fila(ctx: Escenario, motivo: str) -> None:
    columnas, filas = _bloque_de(ctx.extras["corrida"].stdout, "Q26")
    ids = _ids(ctx)
    assert columnas == ["tabla", "periodo_id", "asignatura_id", "motivo"], columnas
    assert len(filas) == 1, filas
    assert filas[0][1:] == [str(ids["periodo"]), str(ids["asignatura"]["999001"]), motivo], filas


@then("la fila no trae la causa ni la acción")
def _la_fila_sin_textos(ctx: Escenario) -> None:
    _, filas = _bloque_de(ctx.extras["corrida"].stdout, "Q26")
    assert len(filas) == 1 and len(filas[0]) == 4
    # Ni la fila de Q26 ni el resto de la salida repiten el texto de una causa o de una acción, ni el código que trae.
    salida = ctx.extras["corrida"].stdout + ctx.extras["corrida"].stderr
    for texto in ("Falta del alumno", "99000003", "Causa del curso", "Acción del curso", "Causa del borrador", "Acción del borrador"):
        assert texto not in salida, texto


@then("el archivo termina con error")
def _el_archivo_termina_con_error(ctx: Escenario) -> None:
    assert ctx.extras["corrida"].returncode != 0


@then("los dos bloques son iguales, y el archivo trae un único \\set q26 :ROW_COUNT")
def _los_bloques_son_iguales(ctx: Escenario) -> None:
    assert ctx.extras["bloque_de_controles"] == ctx.extras["bloque_de_pruebas"]
    assert ctx.extras["controles"].count("\\set q26 :ROW_COUNT") == 1
    assert re.search(r"RAISE NOTICE 'ok Q26 ", ctx.extras["pruebas"]), "pruebas.sql no trae su aviso «ok Q26»"
    # Los textos que Q26 nombra están en la consulta, y ninguna columna es la causa ni la acción.
    for motivo in ("R18_DECLARACION_SIN_FOTO", "R18_TEXTO_CON_CODIGO"):
        assert motivo in ctx.extras["bloque_de_controles"], motivo


@then("la suma de ceros del archivo trae :q26 junto a las demás")
def _la_suma_trae_q26(ctx: Escenario) -> None:
    plano = re.sub(r"\s+", " ", ctx.extras["controles"])
    suma = ("SELECT (:q01 + :q02 + :q03 + :q04 + :q05 + :q06 + :q07 + :q08 + :q09 + :q10 + :q11 + :q12 + :q13 + :q14 + :q16"
            " + :q17 + :q18 + :q19 + :q20 + :q21 + :q22 + :q23 + :q24 + :q26 + :q27 + :q28 + :q29 + :q30) = 0 AS controles_en_cero \\gset")
    assert suma in plano


@then("el archivo dice que Q26 espera a V1_19 y termina sin error")
def _q26_espera_a_v1_19(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.returncode == 0, corrida.stderr[-800:] + corrida.stdout[-800:]
    assert "Q26 espera a V1_19 (spec 022), que esta base todavía no tiene." in corrida.stdout.splitlines()
    assert not any(linea.startswith("Q26.") for linea in corrida.stdout.splitlines())
