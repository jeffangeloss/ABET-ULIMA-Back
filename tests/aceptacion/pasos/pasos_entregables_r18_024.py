"""Pasos y ayudas compartidos de zip_por_so_r18.feature y r18_por_so.feature (US-314 y US-315 de la spec 024), con pytest-bdd en español.

Los dos módulos de escenarios (test_zip_por_so_r18_feature.py y test_r18_por_so_feature.py) los traen con
«from .pasos_entregables_r18_024 import *», porque un paso se registra en el módulo que lo define y pytest-bdd lo busca en el módulo del
escenario.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la API (rutas 19 y 22), con el libro de Excel o el .zip entregados
(openpyxl y zipfile), con el registro de abet.api o con una consulta a la base desechable del escenario, y los esperados están escritos a
mano desde el .feature. El mundo es el de tests/cargas_de_prueba.mundo_999001_024() (999001 con los PI 4.1, 4.2, 5.1 y 5.2, cargas 501
a 503, declaraciones del R-17 701 a 703 y cuentas de example.invalid) y lo crea el primer paso del escenario.

La declaración del análisis del curso es perezosa. Los Antecedentes de r18_por_so.feature la dan por hecha antes de los «Dado» que
quitan una declaración del R-17 o piden «ni borrador ni declaración», y esos «Dado» no pueden correr con una foto ya escrita (la foto
referencia las declaraciones del R-17). Por eso el paso «declaró el análisis» solo la anota: se escribe al primer «Cuando» o antes, si un
«Dado» de después necesita cambiar algo sobre una declaración vigente (el reemplazo de la 902 y el cambio de meta).
"""

from __future__ import annotations

import io
import logging
import re
import sys
import zipfile
from typing import Any

import openpyxl
from pytest_bdd import given, parsers, then, when

Escenario = Any
C = sys.modules["cargas_de_prueba"]
RUTA_19 = "/api/resumen-curso/r17.zip"
RUTA_22 = "/api/resumen-curso/r18.xlsx"
CARPETA_R18 = "Reporte de Nivel de Cumplimiento del SO (R18)"
TIPO_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
TABLAS_DEL_ANALISIS = ("r18_borrador", "r18_borrador_pi", "r18_declaracion", "r18_declaracion_pi", "r18_declaracion_seccion")
HOJA_I, HOJA_III, HOJA_RESUMEN, HOJA_CONSTANCIA = "I_y_II", "III_y_IV", "Resumen por categorías", "Constancia"
CORREO = re.compile(r"[^@\s]+@[^@\s]+")
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
PI = re.compile(r"[0-9]+\.[0-9]+")
SECCIONES = ("901", "902", "903")
TITULO_DE_CONTEO = "Conteo por categoría del PI "


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas del mundo
# ---------------------------------------------------------------------------------------------------------------------

def mundo(ctx: Escenario) -> dict[str, Any]:
    """El mundo de 999001, que se crea la primera vez que alguien lo pide, con la base de las migraciones completas."""
    if "mundo_024" not in ctx.extras:
        ctx.crear_base("periodo")
        assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NOT NULL") is True
        ctx.extras["mundo_024"] = C.mundo_999001_024(ctx.api.dueno)
        ctx.extras["declaracion"] = "sin_pedir"
    return ctx.extras["mundo_024"]


def anotar_la_declaracion(ctx: Escenario, correo: str) -> None:
    mundo(ctx)
    ctx.extras["declaracion"] = "pendiente"
    ctx.extras["declara_correo"] = correo


def asegurar_la_declaracion(ctx: Escenario) -> None:
    """Escribe la declaración anotada, con la foto del estado de hoy y los textos de los Antecedentes (o los del .feature)."""
    if ctx.extras.get("declaracion") == "pendiente":
        textos = ctx.extras.get("textos_declarados") or C.TEXTOS_999001_024
        C.declarar_curso_024(ctx.api.dueno, mundo(ctx), textos, correo=ctx.extras["declara_correo"])
        ctx.extras["declaracion"] = "hecha"


def sin_declaracion(ctx: Escenario) -> None:
    """El estado pide que no haya declaración (ni borrador) del análisis: se cancela la anotada y se comprueba la base."""
    mundo(ctx)
    assert ctx.extras["declaracion"] != "hecha"
    ctx.extras["declaracion"] = "cancelada"
    assert ctx.uno("SELECT count(*) FROM abet.r18_borrador") == 0 and ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 0


def filas_del_analisis(ctx: Escenario) -> dict[str, list[str]]:
    """Cada fila de las cinco tablas de V1_19 y de abet.mejora_declaracion como texto, para comparar su contenido y no solo su número."""
    return {t: sorted(f[0] for f in ctx.filas(f"SELECT x::text FROM abet.{t} x")) for t in (*TABLAS_DEL_ANALISIS, "mejora_declaracion")}


def omitir_el_so_en_la_903(ctx: Escenario, so_ausente: int) -> None:
    """r17.generar() dice SoNoMedido para la carga 503 cuando se pide ese SO: el R-17 de la 903 queda fuera del .zip (FR-241).

    Una carga solo pierde un SO si su carrera no lo tiene en el plan de medición, y eso pide una segunda carrera en el curso, que
    haría VARIAS_CARRERAS. Es la misma simulación de tests/test_api_so_024.py::_sin_so().
    """
    from abet_carga import r17

    carga = mundo(ctx)["carga"][503]
    real = r17.generar

    def generar(conexion: Any, carga_id: int, carpeta: Any, *args: Any, **kwargs: Any) -> Any:
        if kwargs.get("so") == so_ausente and carga_id == carga:
            raise r17.SoNoMedido(kwargs["so"])
        return real(conexion, carga_id, carpeta, *args, **kwargs)

    ctx.request.getfixturevalue("monkeypatch").setattr(r17, "generar", generar)


def cambiar_la_meta(ctx: Escenario, de: float, a: float) -> None:
    cambiadas = ctx.api.dueno.execute(
        "UPDATE abet.parametro_valor SET valor_numero = %s WHERE clave = 'META_LOGRO' AND valor_numero = %s"
        " AND conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = %s)",
        (a, de, C.CONJUNTO_022)).rowcount
    assert cambiadas == 1


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given("que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2")
def dado_999001_mide(ctx: Escenario) -> None:
    mundo(ctx)
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 0
    planeados = [f[0] for f in ctx.filas(
        "SELECT p.codigo FROM abet.plan_medicion pm JOIN abet.pi p USING (pi_id) JOIN abet.asignatura a USING (asignatura_id)"
        " WHERE a.codigo = '999001' ORDER BY p.codigo")]
    assert planeados == ["4.1", "4.2", "5.1", "5.2"], planeados


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2")
def dado_tres_completas(ctx: Escenario) -> None:
    m = mundo(ctx)
    assert sorted(m["carga"]) == [501, 502, 503, 601] and sorted(m["r17"]) == [701, 702, 703, 801]
    for carga in (501, 502, 503):
        assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", m["carga"][carga]) == "PUBLICADA"
        assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", m["carga"][carga]) == 1


@given(parsers.re(r'que el análisis del curso declara para el PI (?P<pi>[0-9.]+) la causa "(?P<causa>[^"]+)" y la acción "(?P<accion>[^"]+)"'))
def dado_el_analisis_declara(ctx: Escenario, pi: str, causa: str, accion: str) -> None:
    mundo(ctx)
    ctx.extras.setdefault("textos_declarados", {})[pi] = (causa, accion)


@given(parsers.re(r'que "(?P<correo>[^"]+)" declaró el análisis del curso y no cambió nada después'))
def dado_declaro_el_analisis(ctx: Escenario, correo: str) -> None:
    anotar_la_declaracion(ctx, correo)


@given("que la carga de la 903 mide solo los PI 5.1 y 5.2")
def dado_903_mide_solo_el_so_5(ctx: Escenario) -> None:
    omitir_el_so_en_la_903(ctx, 4)


@given("que la 902 reemplazó su carga por la 512 con la declaración 712 completa y otras cifras solo en el PI 5.1, y el análisis no se declaró de nuevo")
def dado_902_reemplazada(ctx: Escenario) -> None:
    m = mundo(ctx)
    asegurar_la_declaracion(ctx)
    assert ctx.extras["declaracion"] == "hecha"
    cifras = {pi: C.CIFRAS_022[("999001", "902")]["1.1"] for pi in C.PIS_999001_024}
    cifras["5.1"] = (3, 10)
    C.publicar_seccion_022(ctx.api.dueno, m, "999001", "902", 512, 712, cifras, reemplaza=m["carga"][502])


@given(parsers.re(r"que el conjunto de reglas de las tres secciones (?P<estado>está aprobado|está en BORRADOR)"))
def dado_conjunto_de_reglas(ctx: Escenario, estado: str) -> None:
    mundo(ctx)
    if estado == "está en BORRADOR":
        cambiadas = ctx.api.dueno.execute(
            "UPDATE abet.conjunto_reglas SET estado = 'BORRADOR', aprobado_por = NULL, aprobado_en = NULL WHERE version = %s",
            (C.CONJUNTO_022,)).rowcount
        assert cambiadas == 1
    assert ctx.uno("SELECT estado FROM abet.conjunto_reglas WHERE version = %s", C.CONJUNTO_022) == (
        "BORRADOR" if estado == "está en BORRADOR" else "APROBADO")


ESTADOS = (
    (r"la 903 tiene su carga 503 sin declaración vigente del R-17, y la 901 y la 902 tienen R-17 completo", "pendiente"),
    (r"la 901 y la 902 tienen el R-17 completo y la 903 tiene su carga 503 sin declaración vigente del R-17", "pendiente"),
    (r"las tres tienen R-17 completo y no hay ni borrador ni declaración del análisis", "nada"),
    (r'las tres tienen R-17 completo y "[^"]+" declaró el análisis del curso y no cambió nada después', "declarado"),
    (r"las tres tienen R-17 completo y el análisis está declarado y la meta del curso cambió de 70,0 % a 45,0 %", "meta"),
    (r"las tres tienen R-17 completo y la carga 502 usa una meta de 75,0 %", "reglas"),
)


@given(parsers.re("que (?P<estado>" + "|".join(f"(?:{texto})" for texto, _ in ESTADOS) + ")"))
def dado_estado_del_curso(ctx: Escenario, estado: str) -> None:
    m, d = mundo(ctx), ctx.api.dueno
    clave = next(clave for texto, clave in ESTADOS if re.fullmatch(texto, estado))
    if clave == "pendiente":
        # Un R-17 pendiente manda sobre el análisis, y la foto de una declaración referencia la declaración del R-17: sin foto.
        sin_declaracion(ctx)
        C.quitar_declaracion_r17_022(d, m, 703)
        assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", m["carga"][503]) == 0
    elif clave == "nada":
        sin_declaracion(ctx)
    elif clave == "declarado":
        anotar_la_declaracion(ctx, re.search(r'"([^"]+)"', estado)[1])
    elif clave == "meta":
        # «Desactualizado» solo existe sobre una declaración vigente: se declara primero y la meta cambia después.
        anotar_la_declaracion(ctx, C.COORD_CURSO_022)
        asegurar_la_declaracion(ctx)
        cambiar_la_meta(ctx, 0.70, 0.45)
    else:
        C.conjunto_con_022(d, "R-PRUEBA-022-DISTINTO", meta=0.75, nivel=3)
        d.execute("UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas"
                  " WHERE version = 'R-PRUEBA-022-DISTINTO') WHERE carga_id = %s", (m["carga"][502],))


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

def pedir(ctx: Escenario, caplog: Any, correo: str, ruta: str, periodo: str, asignatura: str, so: str | None) -> Any:
    """GET de la ruta con la sesión de correo. Guarda lo pedido, los conteos y las filas del análisis de antes y la respuesta."""
    mundo(ctx)
    asegurar_la_declaracion(ctx)
    cliente = ctx.sesion(correo)  # el inicio de sesión escribe en acceso, y los conteos de antes ya lo traen
    parametros = {"periodo": periodo, "asignatura": asignatura, **({} if so is None else {"so": so})}
    ctx.extras.update(pedido=(ruta, parametros), con_sesion=correo, filas_antes=filas_del_analisis(ctx), conteos_antes=ctx.conteos())
    caplog.set_level(logging.INFO, logger="abet.api")
    caplog.clear()
    ctx.extras["caplog"] = caplog
    ctx.respuesta = cliente.get(ruta, params=parametros)
    return ctx.respuesta


@when(parsers.re(r'"?(?P<correo>[^"\s]+)"? pide GET /api/resumen-curso/r17\.zip\?periodo=(?P<periodo>[0-9-]+)&asignatura=(?P<asignatura>[0-9]+)'
                 r'&so=(?P<so>[0-9]+)'))
def cuando_pide_el_zip(ctx: Escenario, caplog: Any, correo: str, periodo: str, asignatura: str, so: str) -> None:
    pedir(ctx, caplog, correo, RUTA_19, periodo, asignatura, so)


@when(parsers.re(r'"?(?P<correo>[^"\s]+)"? pide GET /api/resumen-curso/r18\.xlsx\?periodo=(?P<periodo>[0-9-]+)&asignatura=(?P<asignatura>[0-9]+)'
                 r'(?:&so=(?P<so>[0-9]+))?'))
def cuando_pide_la_ruta_22_por_url(ctx: Escenario, caplog: Any, correo: str, periodo: str, asignatura: str, so: str | None) -> None:
    pedir(ctx, caplog, correo, RUTA_22, periodo, asignatura, so)


@when(parsers.re(r'"(?P<correo>[^"]+)" pide la ruta 22 con periodo "(?P<periodo>[^"]*)"(?:,| y) asignatura "(?P<asignatura>[^"]*)"'
                 r'(?: y so "(?P<so>[^"]*)")?'))
def cuando_pide_la_ruta_22(ctx: Escenario, caplog: Any, correo: str, periodo: str, asignatura: str, so: str | None) -> None:
    pedir(ctx, caplog, correo, RUTA_22, periodo, asignatura, so)


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: la respuesta
# ---------------------------------------------------------------------------------------------------------------------

def nombre_del_archivo(ctx: Escenario) -> str:
    coincidencia = re.fullmatch(r'attachment; filename="([^"]+)"', ctx.respuesta.headers["content-disposition"])
    assert coincidencia is not None, ctx.respuesta.headers["content-disposition"]
    return coincidencia[1]


@then("la respuesta es 200 con el tipo application/zip")
def entonces_200_zip(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"] == "application/zip"
    assert ctx.respuesta.content[:2] == b"PK"


@then(parsers.re(r"la respuesta es 200 con el tipo de un libro de Excel y el nombre (?P<nombre>R018_[0-9]+_[0-9-]+(?:_SO[0-9]+)?(?:_PROVISIONAL)?\.xlsx)"))
def entonces_200_libro(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"] == TIPO_XLSX
    assert ctx.respuesta.content[:2] == b"PK"
    assert nombre_del_archivo(ctx) == nombre


@then(parsers.re(r"la cabecera Content-Disposition trae attachment y el nombre (?P<nombre>R018_[0-9]+_[0-9-]+(?:_SO[0-9]+)?(?:_PROVISIONAL)?\.xlsx)"))
def entonces_content_disposition(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.headers["content-disposition"] == f'attachment; filename="{nombre}"'


@then("las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff")
def entonces_cabeceras(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store" and ctx.respuesta.headers["x-content-type-options"] == "nosniff"


@then(parsers.re(r"la respuesta es 409 con el detail «(?P<detail>[^»]+)»"))
def entonces_409(ctx: Escenario, detail: str) -> None:
    assert ctx.respuesta.status_code == 409, ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": detail}


@then("la respuesta no trae Content-Disposition")
def entonces_sin_content_disposition(ctx: Escenario) -> None:
    assert "content-disposition" not in {k.lower() for k in ctx.respuesta.headers}


@then("la ruta no arma ningún libro, ni siquiera con una fila «Pendiente»")
def entonces_ningun_libro(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 409
    assert ctx.respuesta.content[:2] != b"PK" and not ctx.respuesta.headers.get("content-type", "").startswith("application/vnd.openxml")
    assert "Pendiente" not in ctx.respuesta.text and set(ctx.respuesta.json()) == {"detail"}


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: el registro y la base
# ---------------------------------------------------------------------------------------------------------------------

def lineas_del_evento(ctx: Escenario, evento: str) -> list[Any]:
    return [r for r in ctx.extras["caplog"].records if r.name == "abet.api" and f"evento={evento} " in r.getMessage()]


def comprobar_la_linea(ctx: Escenario, evento: str, fragmentos: list[str]) -> str:
    registros = lineas_del_evento(ctx, evento)
    assert len(registros) == 1 and registros[0].levelno == logging.WARNING, [r.getMessage() for r in registros]
    linea = registros[0].getMessage()
    usuario_id = ctx.usuario_id(ctx.extras["con_sesion"])
    for fragmento in (f"usuario_id={usuario_id}", *fragmentos):
        assert re.search(rf"(?:^| ){re.escape(fragmento)}(?: |$)", linea), (fragmento, linea)
    ctx.extras["linea"] = linea
    return linea


@then(parsers.re(r"el registro de abet\.api trae una línea WARNING con evento=descarga_r18, el usuario_id de la cuenta, periodo=2026-2, "
                 r"asignatura=999001(?:, so=(?P<so>[0-9]+))?, incluidas=901,902,903, omitidas=- y analisis=curso"))
def entonces_linea_de_la_ruta_22(ctx: Escenario, so: str | None) -> None:
    comprobar_la_linea(ctx, "descarga_r18", ["periodo=2026-2", "asignatura=999001", *([] if so is None else [f"so={so}"]),
                                              "incluidas=901,902,903", "omitidas=-", "analisis=curso"])


@then("la línea no trae la clave so")
def entonces_sin_la_clave_so(ctx: Escenario) -> None:
    assert not re.search(r"(?:^| )so=", ctx.extras["linea"]), ctx.extras["linea"]


def sin_personas(ctx: Escenario, linea: str) -> None:
    assert not CORREO.search(linea.replace("usuario_id", "")) and "example.invalid" not in linea
    assert not OCHO_CIFRAS.search(linea)
    textos = [t for fila in ctx.filas("SELECT causa FROM abet.r18_declaracion_pi UNION SELECT accion FROM abet.r18_declaracion_pi"
                                      " UNION SELECT causa FROM abet.mejora_declaracion_pi UNION SELECT accion FROM abet.mejora_declaracion_pi")
              for t in fila]
    assert textos and not [t for t in textos if t in linea]
    nombres = [n for (n,) in ctx.filas("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    assert not [n for n in nombres if n in linea]


@then("la línea no trae correos, nombres ni el texto de ninguna causa o acción")
def entonces_linea_sin_personas_ni_textos(ctx: Escenario) -> None:
    sin_personas(ctx, ctx.extras["linea"])


@then(parsers.re(r"el registro abet\.api trae una línea con evento=descarga_r17, periodo 2026-2, asignatura 999001, so 4 y r18=(?P<valor>[A-Z0-9_]+)"))
def entonces_linea_del_zip(ctx: Escenario, valor: str) -> None:
    comprobar_la_linea(ctx, "descarga_r17", ["periodo=2026-2", "asignatura=999001", "so=4", f"r18={valor}"])


@then("esa línea no trae correos, nombres de personas ni números de ocho cifras")
def entonces_linea_del_zip_sin_personas(ctx: Escenario) -> None:
    sin_personas(ctx, ctx.extras["linea"])


def vigilar_la_transaccion(ctx: Escenario, funciones: list[tuple[Any, str]], solo_lectura: str = "on") -> list[tuple[str, tuple[Any, ...]]]:
    """Vuelve a pedir lo mismo con espías que anotan, en cada llamada de la ruta a la base, la hora de inicio de su transacción, la
    conexión, si es de solo lectura y su aislamiento. now() es igual en todas las sentencias de una transacción."""
    monkeypatch = ctx.request.getfixturevalue("monkeypatch")
    visto: list[tuple[str, tuple[Any, ...]]] = []

    def vigilar(modulo: Any, nombre: str) -> None:
        real = getattr(modulo, nombre)

        def espia(conexion: Any, *argumentos: Any, **opciones: Any) -> Any:
            visto.append((nombre, conexion.execute("SELECT now(), pg_backend_pid(), current_setting('transaction_read_only'),"
                                                   " current_setting('transaction_isolation')").fetchone()))
            return real(conexion, *argumentos, **opciones)

        monkeypatch.setattr(modulo, nombre, espia)

    for modulo, nombre in funciones:
        vigilar(modulo, nombre)
    ctx.extras["caplog"].clear()
    ruta, parametros = ctx.extras["pedido"]
    assert ctx.sesion(ctx.extras["con_sesion"]).get(ruta, params=parametros).status_code == 200
    assert len({(ahora, pid) for _, (ahora, pid, _, _) in visto}) == 1, visto
    assert {(solo_lectura, aislamiento) for _, (_, _, solo_lectura, aislamiento) in visto} == {(solo_lectura, "repeatable read")}, visto
    return visto


@then("la ruta lee el estado del curso, la vigencia del análisis y el libro en una sola transacción REPEATABLE READ de lectura y escritura")
def entonces_una_transaccion_de_la_ruta_22(ctx: Escenario) -> None:
    from abet_carga import analisis_curso, r18

    # La ruta 22 anota su fila en abet.descarga en la misma transacción, que es de lectura y escritura (spec 025, AD-483).
    visto = vigilar_la_transaccion(ctx, [(analisis_curso, "estado_del_curso"), (analisis_curso, "analisis_vigente"), (r18, "armar")],
                                   solo_lectura="off")
    assert [nombre for nombre, _ in visto] == ["estado_del_curso", "analisis_vigente", "armar"], visto


@then("la transacción de la ruta es READ ONLY con REPEATABLE READ y la base no gana ninguna fila")
def entonces_una_transaccion_del_zip(ctx: Escenario) -> None:
    from abet_carga import analisis_curso, r17, r18, rubrica

    antes = ctx.extras["conteos_antes"]
    assert ctx.respuesta.status_code == 200 and ctx.conteos() == antes
    visto = vigilar_la_transaccion(ctx, [(r17, "generar"), (analisis_curso, "estado_del_curso"), (analisis_curso, "analisis_vigente"),
                                         (r18, "armar"), (rubrica, "armar")])
    # Un R-17 por sección, y después el estado, la vigencia, el R-18 y la rúbrica del curso, todos en la misma transacción.
    assert [nombre for nombre, _ in visto] == ["generar"] * 3 + ["estado_del_curso", "analisis_vigente", "armar", "armar"], visto
    assert ctx.conteos() == antes


@then("las cinco tablas de V1_19 y abet.mejora_declaracion conservan las mismas filas con el mismo contenido")
def entonces_mismas_filas(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    antes = ctx.extras["filas_antes"]
    assert antes["r18_declaracion"] and antes["r18_declaracion_pi"] and antes["mejora_declaracion"], antes
    assert filas_del_analisis(ctx) == antes


# ---------------------------------------------------------------------------------------------------------------------
# Lectura de libros
# ---------------------------------------------------------------------------------------------------------------------

def libro_de(contenido: bytes) -> openpyxl.Workbook:
    return openpyxl.load_workbook(io.BytesIO(contenido))


def libro_de_la_respuesta(ctx: Escenario) -> openpyxl.Workbook:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    return libro_de(ctx.respuesta.content)


def pedir_el_r18(ctx: Escenario, so: str | None) -> bytes:
    """El R-18 de la ruta 22 de 999001 en el mismo estado, con o sin so, con la sesión de quien pidió."""
    parametros = {"periodo": "2026-2", "asignatura": "999001", **({} if so is None else {"so": so})}
    respuesta = ctx.sesion(ctx.extras["con_sesion"]).get(RUTA_22, params=parametros)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.content


def valores(libro: openpyxl.Workbook) -> dict[str, list[list[Any]]]:
    return {h.title: [[c.value for c in fila] for fila in h.iter_rows()] for h in libro.worksheets}


def textos_de(hoja: Any) -> list[str]:
    return [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None]


def pis_de(texto: str) -> list[str]:
    return PI.findall(texto)


def bloques_de_i(hoja: Any) -> dict[str, tuple[int, int]]:
    """{PI: (fila del título del bloque, fila de su total)} de la sección II de «I_y_II».

    El título de un bloque es la celda de F con el código del PI como texto. El total es la celda de F con formato «0.00%» que sigue.
    """
    inicios = [(c.row, c.value) for c in hoja["F"] if isinstance(c.value, str) and PI.fullmatch(c.value)]
    bloques: dict[str, tuple[int, int]] = {}
    for k, (fila, pi) in enumerate(inicios):
        limite = inicios[k + 1][0] if k + 1 < len(inicios) else hoja.max_row + 1
        totales = [f for f in range(fila + 1, limite) if hoja[f"F{f}"].number_format == "0.00%" and hoja[f"F{f}"].value is not None]
        assert len(totales) == 1, (pi, totales)
        bloques[pi] = (fila, totales[0])
    return bloques


def cifras_de_la_seccion(hoja: Any, inicio: int, fin: int, seccion: str) -> list[Any]:
    filas = [f for f in range(inicio + 1, fin) if hoja[f"B{f}"].value == seccion]
    assert len(filas) == 1, (seccion, filas)
    return [hoja[f"{col}{filas[0]}"].value for col in "FGHI"]


def filas_de(hoja: Any, desde: int, hasta: int) -> list[list[Any]]:
    return [[c.value for c in hoja[f][:10]] for f in range(desde, hasta + 1)]


def celdas_de_los_pi_en_i(hoja: Any, pi: str) -> list[list[Any]]:
    """La fila del PI en la sección I y las filas de su bloque en la sección II, cada una como la lista de sus celdas A a J."""
    fila_de_i = [c.row for c in hoja["B"] if c.value == pi]
    assert len(fila_de_i) == 1, (pi, fila_de_i)
    inicio, fin = bloques_de_i(hoja)[pi]
    return [*filas_de(hoja, fila_de_i[0], fila_de_i[0]), *filas_de(hoja, inicio, fin)]


def celdas_de_los_pi_en_iii(hoja: Any, pi: str) -> list[Any]:
    """Las filas de la sección III cuyo PI es el dado (columna B) y los renglones de los cuadros A y B que empiezan con «PI x · »."""
    de_iii = [[c.value for c in fila[:10]] for fila in hoja.iter_rows() if fila[1].value == pi]
    de_los_cuadros = [c.value for fila in hoja.iter_rows() for c in fila if isinstance(c.value, str) and c.value.startswith(f"PI {pi} · ")]
    assert de_iii and de_los_cuadros, (pi, de_iii, de_los_cuadros)
    return [de_iii, de_los_cuadros]


def titulos_de_conteo(libro: openpyxl.Workbook) -> list[str]:
    return [str(c.value) for h in libro.worksheets for fila in h.iter_rows() for c in fila
            if isinstance(c.value, str) and c.value.startswith(TITULO_DE_CONTEO)]


def cuadro_de_conteo(hoja: Any, pi: str) -> list[list[Any]]:
    """Las filas de «Resumen por categorías» desde el título del cuadro del PI hasta el título del siguiente (o el final)."""
    titulos = [(c.row, c.value) for c in hoja["A"] if isinstance(c.value, str) and c.value.startswith(TITULO_DE_CONTEO)]
    for k, (fila, titulo) in enumerate(titulos):
        if titulo == f"{TITULO_DE_CONTEO}{pi}":
            hasta = titulos[k + 1][0] - 1 if k + 1 < len(titulos) else hoja.max_row
            filas = [[c.value for c in hoja[f][:8]] for f in range(fila, hasta + 1)]
            while filas and not any(v is not None for v in filas[-1]):
                filas.pop()
            return filas
    raise AssertionError(f"«Resumen por categorías» no trae el cuadro del PI {pi}: {[t for _, t in titulos]}")


def constancia(libro: openpyxl.Workbook) -> dict[str, Any]:
    return {fila[0].value: fila[1].value for fila in libro[HOJA_CONSTANCIA].iter_rows() if fila[0].value}


def secciones_de_la_constancia(libro: openpyxl.Workbook) -> list[str]:
    return [fila[0].value for fila in libro[HOJA_CONSTANCIA].iter_rows() if fila[0].value in SECCIONES]


def zip_de_la_respuesta(ctx: Escenario) -> zipfile.ZipFile:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    return zipfile.ZipFile(io.BytesIO(ctx.respuesta.content))


def entradas_de(texto: str) -> list[str]:
    return re.findall(r"«([^»]+)»", texto)


def la_entrada_del_r18(ctx: Escenario) -> bytes:
    zf = zip_de_la_respuesta(ctx)
    entradas = [n for n in zf.namelist() if n.startswith(f"{CARPETA_R18}/")]
    assert len(entradas) == 1, zf.namelist()
    return zf.read(entradas[0])


def comprobar_los_bloques(libro: openpyxl.Workbook, presentes: list[str], ausentes: list[str]) -> None:
    """La hoja «I_y_II» trae un bloque por PI presente, en la sección I y en la II, y ninguna celda nombra un PI ausente."""
    hoja = libro[HOJA_I]
    assert list(bloques_de_i(hoja)) == presentes, list(bloques_de_i(hoja))
    assert not [pi for pi in ausentes if pi in {str(c.value) for fila in hoja.iter_rows() for c in fila}]
    assert [c.value for c in hoja["B"] if isinstance(c.value, str) and PI.fullmatch(c.value)] == presentes
