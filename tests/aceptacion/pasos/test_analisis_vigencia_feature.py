"""Pasos de analisis_vigencia.feature (US-266 de la spec 022, T333 y T331), con pytest-bdd en español.

El .feature manda. La vigencia compara el estado de hoy con la foto de la última declaración del análisis del curso (AD-341), y
cada escenario cambia una sola cosa de lo que esa foto tenía delante: una carga, una declaración del R-17, las cifras, la meta, una
sección nueva o un PI sin calificados. Los esperados están escritos a mano desde el .feature, nunca calculados con
abet_carga/analisis_curso.py, y los cambios los hace la conexión del dueño de la base, que es quien los puede hacer. Los datos son
inventados (cursos 999001 y 999002, estudiantes desde 99200000 y cuentas de example.invalid) y los arma
tests/cargas_de_prueba.mundo_022().

Los pasos que repiten los otros dos .feature de la 022 (la ruta 29 y los campos de su respuesta) viven en
tests/aceptacion/pasos/conftest.py.
"""

from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from typing import Any

import psycopg
from psycopg.conninfo import make_conninfo
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/analisis_vigencia.feature"
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
COORD = "coordinacion.curso@example.invalid"
APLICACION = "abet_prueba_022_vigencia"


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "Sin cambios en las secciones ni en las cifras el análisis sigue vigente")
def test_sin_cambios_el_analisis_sigue_vigente() -> None:
    """US-266, escenario 1."""


@scenario(FEATURE, "Un reemplazo de carga con su R-17 declarado deja el análisis desactualizado")
def test_un_reemplazo_de_carga_deja_el_analisis_desactualizado() -> None:
    """US-266, escenario 2."""


@scenario(FEATURE, "Una declaración nueva del R-17 de una sección deja el análisis desactualizado")
def test_una_declaracion_nueva_del_r17_deja_el_analisis_desactualizado() -> None:
    """US-266, escenario 3."""


@scenario(FEATURE, "Guardar un borrador del R-17 sin declararlo no cambia la vigencia")
def test_guardar_un_borrador_del_r17_no_cambia_la_vigencia() -> None:
    """US-266, escenario 4."""


@scenario(FEATURE, "Una declaración nueva del curso vuelve a dejar el análisis vigente")
def test_una_declaracion_nueva_del_curso_deja_el_analisis_vigente() -> None:
    """US-266, escenario 5."""


@scenario(FEATURE, "Una meta aprobada con las cargas intactas deja el análisis desactualizado")
def test_una_meta_aprobada_deja_el_analisis_desactualizado() -> None:
    """US-266, escenario 6."""


@scenario(FEATURE, "Una meta corregida que no cambia ningún tipo también deja el análisis desactualizado")
def test_una_meta_corregida_sin_cambio_de_tipo_deja_el_analisis_desactualizado() -> None:
    """US-266, escenario 7."""


@scenario(FEATURE, "Un logro de la foto que ya no es el del curso deja el análisis desactualizado, aunque la meta y el semáforo sigan iguales")
def test_un_logro_distinto_deja_el_analisis_desactualizado() -> None:
    """US-266, corrección D6 del PR 129."""


@scenario(FEATURE, "Una declaración a la que le falta la fila de un PI con calificados queda desactualizada")
def test_una_declaracion_sin_la_fila_de_un_pi_queda_desactualizada() -> None:
    """US-266, escenario 8."""


@scenario(FEATURE, "Una sección que aparece después de declarar deja el análisis desactualizado")
def test_una_seccion_nueva_deja_el_analisis_desactualizado() -> None:
    """US-266, escenario 9."""


@scenario(FEATURE, "Un R-17 pendiente manda sobre el análisis desactualizado")
def test_un_r17_pendiente_manda_sobre_la_vigencia() -> None:
    """US-266, escenario 10."""


@scenario(FEATURE, "La foto de la declaración nueva es la de los R-17 vigentes al declarar y no los del último borrador")
def test_la_foto_es_la_de_los_r17_vigentes_al_declarar() -> None:
    """US-266, escenario 11."""


@scenario(FEATURE, "Una declaración del R-17 que llega mientras se declara el curso nunca deja un análisis vigente con una foto vieja")
def test_una_declaracion_del_r17_durante_la_declaracion_del_curso() -> None:
    """US-266, escenario 12."""


@scenario(FEATURE, "Una declaración nueva del único R-17 desactualiza el análisis del curso")
def test_un_curso_de_una_seccion_no_queda_desactualizado() -> None:
    """US-266, escenario 13."""


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def _mundo(ctx: Escenario) -> dict[str, Any]:
    return C.mundo_de(ctx)


def _declaraciones(ctx: Escenario) -> list[int]:
    """Los declaracion_id del análisis de 999001, del más viejo al más nuevo."""
    return [fila[0] for fila in ctx.filas("SELECT declaracion_id FROM abet.r18_declaracion WHERE asignatura_id = %s"
                                          " ORDER BY declaracion_id", _mundo(ctx)["asignatura"]["999001"])]


def _fotos(ctx: Escenario, declaracion: int) -> list[tuple[str, int, int]]:
    """(sección, carga, declaración del R-17) de cada fila de la foto, con los números reales de la base."""
    return ctx.filas("SELECT s.numero, d.carga_id, d.mejora_declaracion_id FROM abet.r18_declaracion_seccion d"
                     " JOIN abet.seccion s USING (seccion_id) WHERE d.declaracion_id = %s ORDER BY s.numero", declaracion)


def _declarar_curso(ctx: Escenario, correo: str, version: int | None = None) -> Any:
    """POST /api/r18/declaracion con la versión dada o, sin ella, la del borrador guardado."""
    if version is None:
        version = ctx.uno("SELECT version FROM abet.r18_borrador WHERE asignatura_id = %s",
                          _mundo(ctx)["asignatura"]["999001"])
    ctx.extras["con_sesion"] = correo
    ctx.respuesta = A.pedir_r18(ctx.sesion(correo), "POST", A.RUTA_31, asignatura="999001", cuerpo={"version": version})
    return ctx.respuesta


def _cambiar_meta(ctx: Escenario, de: str, a: str) -> None:
    """Cambia META_LOGRO del conjunto de AMB que usan las tres cargas, con la conexión del dueño, que es quien puede."""
    antes, despues = float(de.replace(",", ".")) / 100, float(a.replace(",", ".")) / 100
    cambiadas = ctx.api.dueno.execute(
        "UPDATE abet.parametro_valor SET valor_numero = %s WHERE clave = 'META_LOGRO' AND valor_numero = %s"
        " AND conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = %s)",
        (despues, antes, C.CONJUNTO_022)).rowcount
    assert cambiadas == 1


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r'que "(?P<correo>[^"]+)" declaró el análisis del curso con la foto 901 con 501 y 701, 902 con 502 y 702, '
                  r'y 903 con 503 y 703'))
def _declaro_el_analisis(ctx: Escenario, correo: str) -> None:
    mundo = _mundo(ctx)
    C.guardar_borrador_022(ctx.api.dueno, mundo, 1)
    C.declarar_curso_022(ctx.api.dueno, mundo, [("901", 501, 701), ("902", 502, 702), ("903", 503, 703)], version=1, correo=correo)
    ctx.extras["con_sesion"] = correo
    assert _declaraciones(ctx) == [ctx.uno("SELECT max(declaracion_id) FROM abet.r18_declaracion")]


@given(parsers.re(r"que la declaración trae el PI 1\.1 con logro 75,0 % y meta 70,0 %, y el PI 2\.1 con logro 50,0 % y meta 70,0 %"))
def _la_declaracion_trae_las_cifras(ctx: Escenario) -> None:
    assert ctx.filas("SELECT p.codigo, d.tipo, d.logro_pct, d.meta_pct, d.semaforo FROM abet.r18_declaracion_pi d"
                     " JOIN abet.pi p USING (pi_id) ORDER BY p.codigo") == [
        ("1.1", "BUENA_PRACTICA", 75.0, 70.0, "VERDE"), ("2.1", "OPORTUNIDAD_MEJORA", 50.0, 70.0, "ROJO")]


@given(parsers.re(r"que la 902 reemplaza la carga 502 por la 512, que queda PUBLICADA con la declaración 712 completa"))
def _reemplaza_con_r17(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    C.publicar_seccion_022(ctx.api.dueno, mundo, "999001", "902", 512, 712, C.CIFRAS_022[("999001", "902")],
                           reemplaza=mundo["carga"][502])


@given(parsers.re(r"que la 902 reemplaza la carga 502 por la 512, que queda PUBLICADA y todavía sin declaración"))
def _reemplaza_sin_r17(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    C.publicar_seccion_022(ctx.api.dueno, mundo, "999001", "902", 512, None, C.CIFRAS_022[("999001", "902")],
                           reemplaza=mundo["carga"][502])


@given(parsers.re(r"que la 902 tiene la carga 512 con la declaración 712 y el análisis está desactualizado"))
def _902_con_la_512_y_desactualizado(ctx: Escenario) -> None:
    _reemplaza_con_r17(ctx)
    C.pedir_29(ctx, COORD)
    assert ctx.respuesta.json()["desactualizada"] is True, ctx.respuesta.text


@given(parsers.re(r'que (?:después )?"(?P<correo>profesor\.[0-9]+@example\.invalid)" declara de nuevo la carga (?P<carga>[0-9]+) y su '
                  r'(?:declaración )?vigente pasa a ser la (?P<r17>[0-9]+)'))
def _profesor_declara_de_nuevo(ctx: Escenario, correo: str, carga: str, r17: str) -> None:
    mundo = _mundo(ctx)
    previa = ctx.uno("SELECT max(declaracion_id) FROM abet.mejora_declaracion WHERE carga_id = %s", mundo["carga"][int(carga)])
    nueva = C.declarar_r17_de_nuevo_022(ctx.api.dueno, mundo, int(carga), int(r17), correo)
    assert nueva > previa


@given(parsers.re(r'que "(?P<correo>profesor\.[0-9]+@example\.invalid)" guarda la versión 3 del borrador de la carga 501 sin declararla'))
def _profesor_guarda_su_borrador(ctx: Escenario, correo: str) -> None:
    mundo = _mundo(ctx)
    carga, d = mundo["carga"][501], ctx.api.dueno
    d.execute("UPDATE abet.mejora_borrador SET version = 3, actualizado_en = now() WHERE carga_id = %s", (carga,))
    d.execute("UPDATE abet.mejora_borrador_pi SET causa = 'Un texto nuevo del borrador sin declarar.' WHERE carga_id = %s AND pi_id = %s",
              (carga, mundo["pi"]["1.1"]))
    assert ctx.filas("SELECT version FROM abet.mejora_borrador WHERE carga_id = %s", carga) == [(3,)]
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", carga) == 1


@given(parsers.re(r"que el dueño de la base cambia META_LOGRO de (?P<de>[0-9,]+) a (?P<a>[0-9,]+) en el conjunto de reglas de AMB "
                  r"que usan las tres cargas"))
def _cambia_la_meta(ctx: Escenario, de: str, a: str) -> None:
    _cambiar_meta(ctx, de, a)


@given("que el dueño de la base cambia a 60,0 el logro_pct del PI 2.1 de la declaración vigente, y su meta, su tipo y su semáforo siguen iguales")
def _cambia_el_logro_de_la_foto(ctx: Escenario) -> None:
    """Solo el logro de la foto difiere del curso. La meta de 70,0 %, el tipo y el semáforo ROJO quedan como los declaró la ruta 31."""
    mundo = _mundo(ctx)
    cambiadas = ctx.api.dueno.execute("UPDATE abet.r18_declaracion_pi SET logro_pct = 60.0 WHERE declaracion_id = %s AND pi_id = %s",
                                      (_declaraciones(ctx)[-1], mundo["pi"]["2.1"])).rowcount
    assert cambiadas == 1
    assert ctx.filas("SELECT d.tipo, d.logro_pct, d.meta_pct, d.semaforo FROM abet.r18_declaracion_pi d WHERE d.declaracion_id = %s"
                     " AND d.pi_id = %s", _declaraciones(ctx)[-1], mundo["pi"]["2.1"]) == [("OPORTUNIDAD_MEJORA", 60.0, 70.0, "ROJO")]


@given("que el dueño de la base borra la fila del PI 2.1 de la declaración vigente, que la ruta 31 nunca deja sin esa fila")
def _borra_la_fila_del_pi_2_1(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    borradas = ctx.api.dueno.execute("DELETE FROM abet.r18_declaracion_pi WHERE declaracion_id = %s AND pi_id = %s",
                                     (_declaraciones(ctx)[-1], mundo["pi"]["2.1"])).rowcount
    assert borradas == 1


@given("que 999001 suma la sección 904 con su carga PUBLICADA 504 y su declaración 704 completa")
def _suma_la_904(ctx: Escenario) -> None:
    C.publicar_seccion_022(ctx.api.dueno, _mundo(ctx), "999001", "904", 504, 704, {"1.1": (1, 1), "2.1": (1, 1)})


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r'"(?P<correo>[^"]+)" declara de nuevo con la ruta 31 y la versión vigente del borrador'))
def _declara_de_nuevo(ctx: Escenario, correo: str) -> None:
    _declarar_curso(ctx, correo)


@when(parsers.re(r'"(?P<correo>[^"]+)" declara con la ruta 31 y la versión (?P<version>[0-9]+)'))
def _declara_con_la_version(ctx: Escenario, correo: str, version: str) -> None:
    _declarar_curso(ctx, correo, int(version))


@when(parsers.re(r'"(?P<profesor>profesor\.903@example\.invalid)" declara de nuevo la carga 503 al mismo tiempo que '
                 r'"(?P<correo>[^"]+)" declara con la ruta 31 y la versión 4'))
def _declaran_a_la_vez(ctx: Escenario, profesor: str, correo: str) -> None:
    """La ruta 31 espera con su transacción ya abierta mientras el profesor declara y confirma, y luego sigue (AD-342).

    Una conexión de control bloquea la fila del borrador de 999001. La ruta 31 llega a ese bloqueo, el profesor confirma su
    declaración nueva y el control suelta el bloqueo. Con la foto tomada dentro de esa transacción, la ruta 31 guarda la
    declaración 703 o la 713 de la 903 y nunca un estado que mezcle las dos.
    """
    api, mundo = ctx.api, _mundo(ctx)
    opciones = f"-c lock_timeout=30s -c application_name={APLICACION}"
    ajustes = replace(api.ajustes, database_url=make_conninfo(api.ajustes.database_url, options=opciones))
    cliente = api.cliente(ajustes)
    acceso = cliente.post("/api/sesion", json={"correo": correo, "contrasena": api.claves.get(correo) or api.asignar(correo)})
    assert acceso.status_code == 200
    asignatura = mundo["asignatura"]["999001"]
    with psycopg.connect(api.base.conexion, autocommit=False) as control, \
            psycopg.connect(api.base.conexion, autocommit=True) as docente, ThreadPoolExecutor(max_workers=1) as hilos:
        control.execute("SELECT 1 FROM abet.r18_borrador WHERE asignatura_id = %s FOR UPDATE", (asignatura,))
        futuro = hilos.submit(A.pedir_r18, cliente, "POST", A.RUTA_31, asignatura="999001", cuerpo={"version": 4})
        limite = time.monotonic() + 30
        # pg_stat_activity no deja ver las sesiones de otro rol, así que se cuentan los pid con un bloqueo sin conceder.
        while docente.execute("SELECT count(DISTINCT pid) FROM pg_locks WHERE NOT granted").fetchone()[0] < 1:
            assert time.monotonic() < limite, "la ruta 31 no llegó al bloqueo del borrador"
            time.sleep(0.05)
        C.declarar_r17_de_nuevo_022(docente, mundo, 503, 713, profesor)
        control.commit()
        ctx.respuesta = futuro.result(timeout=60)
    ctx.extras["con_sesion"] = correo


# ---------------------------------------------------------------------------------------------------------------------
# Entonces
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"declaracion trae los dos indicadores 1\.1 y 2\.1 de la declaración vigente"))
def _declaracion_con_los_dos_indicadores(ctx: Escenario) -> None:
    assert ctx.respuesta.json()["declaracion"]["indicadores"] == [
        {"pi": "1.1", "tipo": "BUENA_PRACTICA",
         "causa": "El curso alcanza la meta porque las tres secciones comparten la guía de laboratorio.",
         "accion": "Mantener la guía de laboratorio común en las tres secciones.", "categorias_causa": [], "categorias_accion": []},
        {"pi": "2.1", "tipo": "OPORTUNIDAD_MEJORA",
         "causa": "Las tres secciones llegan al informe final sin una rúbrica compartida.",
         "accion": "Entregar una rúbrica común del informe final en la primera semana del ciclo.", "categorias_causa": [], "categorias_accion": []}]


@then("borrador conserva los textos de la última versión guardada")
def _borrador_conserva_los_textos(ctx: Escenario) -> None:
    borrador = ctx.respuesta.json()["borrador"]
    assert borrador["version"] == 1
    assert borrador["indicadores"] == [
        {"pi": "1.1", "tipo": "BUENA_PRACTICA",
         "causa": "El curso alcanza la meta porque las tres secciones comparten la guía de laboratorio.",
         "accion": "Mantener la guía de laboratorio común en las tres secciones.", "categorias_causa": [], "categorias_accion": []},
        {"pi": "2.1", "tipo": "OPORTUNIDAD_MEJORA",
         "causa": "Las tres secciones llegan al informe final sin una rúbrica compartida.",
         "accion": "Entregar una rúbrica común del informe final en la primera semana del ciclo.", "categorias_causa": [], "categorias_accion": []}]


@then("abet.r18_declaracion trae 2 filas de 999001 y la vigente es la de mayor declaracion_id")
def _dos_declaraciones(ctx: Escenario) -> None:
    ids = _declaraciones(ctx)
    assert len(ids) == 2 and ids == sorted(ids)


@then("la foto de la declaración nueva trae la 902 con la carga 512 y la declaración 712")
def _foto_nueva_con_la_512(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    foto = {numero: (carga, r17) for numero, carga, r17 in _fotos(ctx, _declaraciones(ctx)[-1])}
    assert foto["902"] == (mundo["carga"][512], mundo["r17"][712])


@then("la foto de la declaración anterior conserva la 902 con la carga 502 y la declaración 702")
def _foto_anterior_con_la_502(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    foto = {numero: (carga, r17) for numero, carga, r17 in _fotos(ctx, _declaraciones(ctx)[0])}
    assert foto == {"901": (mundo["carga"][501], mundo["r17"][701]), "902": (mundo["carga"][502], mundo["r17"][702]),
                    "903": (mundo["carga"][503], mundo["r17"][703])}


@then("la ruta 29 trae desactualizada falso")
def _la_ruta_29_trae_desactualizada_falso(ctx: Escenario) -> None:
    C.pedir_29(ctx, None)
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.json()["desactualizada"] is False


@then(parsers.re(r"indicadores trae el PI 2\.1 con logro_pct 50\.0, meta_pct (?P<meta>[0-9.]+) y tipo (?P<tipo>[A-Z_]+)"))
def _el_pi_2_1_con_la_meta_nueva(ctx: Escenario, meta: str, tipo: str) -> None:
    fila = {i["pi"]: i for i in ctx.respuesta.json()["indicadores"]}["2.1"]
    assert (fila["logro_pct"], fila["meta_pct"], fila["tipo"]) == (50.0, float(meta), tipo)


@then("la ruta 22 responde 409 con el detail «El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18.»")
def _la_ruta_22_responde_409(ctx: Escenario) -> None:
    descarga = A.pedir_r18(ctx.sesion(COORD), "GET", "/api/resumen-curso/r18.xlsx", asignatura="999001")
    assert descarga.status_code == 409, descarga.text[:200]
    assert descarga.json()["detail"] == "El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18."


@then("la declaración vigente sigue con el PI 2.1 como OPORTUNIDAD_MEJORA y meta 70,0 %")
def _la_declaracion_sigue_igual(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    assert ctx.filas("SELECT tipo, meta_pct FROM abet.r18_declaracion_pi WHERE declaracion_id = %s AND pi_id = %s",
                     _declaraciones(ctx)[-1], mundo["pi"]["2.1"]) == [("OPORTUNIDAD_MEJORA", 70.0)]
    indicadores = {i["pi"]: i for i in ctx.respuesta.json()["declaracion"]["indicadores"]}
    assert indicadores["2.1"]["tipo"] == "OPORTUNIDAD_MEJORA"


@then("indicadores trae el PI 1.1 con tipo BUENA_PRACTICA y el PI 2.1 con tipo OPORTUNIDAD_MEJORA, los mismos tipos declarados")
def _los_tipos_no_cambian(ctx: Escenario) -> None:
    indicadores = {i["pi"]: i["tipo"] for i in ctx.respuesta.json()["indicadores"]}
    assert indicadores == {"1.1": "BUENA_PRACTICA", "2.1": "OPORTUNIDAD_MEJORA"}


@then("desactualizada es verdadero, porque la foto trae solo las secciones 901, 902 y 903")
def _desactualizada_por_la_904(ctx: Escenario) -> None:
    assert ctx.respuesta.json()["desactualizada"] is True
    assert [f[0] for f in _fotos(ctx, _declaraciones(ctx)[-1])] == ["901", "902", "903"]


@then("la ruta 31 responde 201")
def _la_ruta_31_responde_201(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text


@then("la foto de la declaración nueva trae la 903 con la carga 503 y la declaración 713")
def _foto_con_la_713(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    foto = {numero: (carga, r17) for numero, carga, r17 in _fotos(ctx, _declaraciones(ctx)[-1])}
    assert foto["903"] == (mundo["carga"][503], mundo["r17"][713])


def _foto_de_la_903(ctx: Escenario) -> int:
    """La declaración del R-17 de la 903 que guardó la última declaración del curso, que solo puede ser la 703 o la 713."""
    foto = {numero: r17 for numero, _, r17 in _fotos(ctx, _declaraciones(ctx)[-1])}["903"]
    # Sin esta guarda, una foto con otro valor dejaba pasar los dos «Entonces» sin ninguna aserción (revisión del 2026-12-10).
    assert foto in {_mundo(ctx)["r17"][703], _mundo(ctx)["r17"][713]}, foto
    return foto


@then("si la foto trae la declaración 713 de la 903, la ruta 29 trae desactualizada falso")
def _si_la_foto_trae_la_713(ctx: Escenario) -> None:
    C.pedir_29(ctx, None)
    if _foto_de_la_903(ctx) == _mundo(ctx)["r17"][713]:
        assert ctx.respuesta.json()["desactualizada"] is False


@then("si la foto trae la declaración 703 de la 903, la ruta 29 trae desactualizada verdadero")
def _si_la_foto_trae_la_703(ctx: Escenario) -> None:
    C.pedir_29(ctx, None)
    if _foto_de_la_903(ctx) == _mundo(ctx)["r17"][703]:
        assert ctx.respuesta.json()["desactualizada"] is True


@given("que 999002 tiene solo la sección 901 con su R-17 completo y su análisis del curso vigente")
def _analisis_vigente_de_una_seccion(ctx: Escenario) -> None:
    C.declarar_curso_022(ctx.api.dueno, _mundo(ctx), [("901", 601, 801)], asignatura="999002", correo=C.DIRECCION,
                         pis={**C.FOTO_PI_022, "1.1": ("BUENA_PRACTICA", 83.3, 70.0, "VERDE")})
    C.pedir_29(ctx, C.DIRECCION, "2026-2", "999002")
    assert ctx.respuesta.json()["desactualizada"] is False
    ctx.extras["declaracion_antes"] = ctx.respuesta.json()["declaracion"]


@then("declaracion conserva el análisis del curso anterior")
def _conserva_la_declaracion_del_curso(ctx: Escenario) -> None:
    assert ctx.respuesta.json()["declaracion"] == ctx.extras["declaracion_antes"]
