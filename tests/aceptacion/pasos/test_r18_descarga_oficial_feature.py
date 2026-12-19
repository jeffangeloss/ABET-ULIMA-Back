"""Pasos de r18_descarga_oficial.feature (US-267 de la spec 022, T343), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta 22 (GET /api/resumen-curso/r18.xlsx), con el libro que
entrega, con el registro de abet.api o con una consulta a la base de la copia del escenario, y los esperados están escritos a mano desde
el .feature. El mundo es el de tests/cargas_de_prueba.mundo_022() (cursos 999001 y 999002, cargas 501 a 503 y 601, declaraciones del
R-17 701 a 703 y 801, cuentas de example.invalid), el mismo de r18_curso_listo.feature, y sus rótulos se traducen a los identificadores
reales con mundo["carga"] y mundo["r17"]. Un paso que repite uno del conftest lo reemplaza solo para este módulo, porque la base de
esta spec se crea con el primer paso del escenario.

Un «estado» del Esquema que dice «las tres tienen R-17 completo» y no dice que el análisis está declarado se lee como «sin declarar»,
salvo los que hablan de un cambio posterior a la declaración (la 902 reemplazó su carga, la meta cambió): esos se declaran primero y
cambian después, porque «desactualizado» solo existe sobre una declaración vigente.
"""

from __future__ import annotations

import io
import logging
import re
import sys
from typing import Any

import openpyxl
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/r18_descarga_oficial.feature"
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
COORD = "coordinacion.curso@example.invalid"
DIRECCION = "direccion.amb@example.invalid"
RUTA_22 = "/api/resumen-curso/r18.xlsx"
TABLAS_DEL_ANALISIS = ("r18_borrador", "r18_borrador_pi", "r18_declaracion", "r18_declaracion_pi", "r18_declaracion_seccion")
FOTO_TRES = [("901", 501, 701), ("902", 502, 702), ("903", 503, 703)]
TIPO_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
ROTULOS = {"OPORTUNIDAD_MEJORA": "Oportunidad de mejora", "BUENA_PRACTICA": "Buena práctica"}
# Los 409 de la ruta 22 (orden de la spec), con el texto de cada uno, para el escenario que los recorre.
CORREO = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "La coordinación del curso descarga el R-18 de un curso completo con el análisis vigente")
def test_la_coordinacion_del_curso_descarga_el_r_18_de_un_curso_completo_con_el_analisis() -> None:
    """US-267."""


@scenario(FEATURE, "La coordinación de la carrera descarga el mismo R-18 con su fila de carrera")
def test_la_coordinacion_de_la_carrera_descarga_el_mismo_r_18_con_su_fila_de_carrera() -> None:
    """US-267."""


@scenario(FEATURE, "Un curso de una sección requiere la declaración del curso para descargar")
def test_un_curso_de_una_seccion_se_descarga_con_su_r_17_completo_y_sin_declaracion_del_c() -> None:
    """US-267."""


@scenario(FEATURE, "La ruta 22 no entrega ningún libro mientras el curso no esté listo")
def test_la_ruta_22_no_entrega_ningun_libro_mientras_el_curso_no_este_listo() -> None:
    """US-267."""


@scenario(FEATURE, "Con ninguna sección completa el aviso dice cero de las tres")
def test_con_ninguna_seccion_completa_el_aviso_dice_cero_de_las_tres() -> None:
    """US-267."""


@scenario(FEATURE, "Un R-17 pendiente manda en la descarga sobre el análisis desactualizado")
def test_un_r_17_pendiente_manda_sobre_el_analisis_desactualizado() -> None:
    """US-267."""


@scenario(FEATURE, "Un curso de una sección con la declaración pendiente responde 409 con la cuenta de una sola sección")
def test_un_curso_de_una_seccion_con_la_declaracion_pendiente_responde_409_con_la_cuenta() -> None:
    """US-267."""


@scenario(FEATURE, "La ruta 22 solo entrega el libro cuando la ruta 29 dice que el curso está listo y vigente")
def test_la_ruta_22_solo_entrega_el_libro_cuando_la_ruta_29_dice_que_el_curso_esta_listo() -> None:
    """US-267."""


@scenario(FEATURE, "Un curso ajeno y uno sin secciones reciben el mismo texto sin cifras")
def test_un_curso_ajeno_y_uno_sin_secciones_reciben_el_mismo_texto_sin_cifras() -> None:
    """US-267."""


@scenario(FEATURE, "Ningún texto de la ruta 22 habla de carga publicada ni de propuesta")
def test_ningun_texto_de_la_ruta_22_habla_de_carga_publicada_ni_de_propuesta() -> None:
    """US-267."""


@scenario(FEATURE, "El profesor recibe 403 y la ruta no arma ningún libro")
def test_el_profesor_recibe_403_y_la_ruta_no_arma_ningun_libro() -> None:
    """US-267."""


@scenario(FEATURE, "Sin sesión la ruta 22 responde 401 y no entrega ningún libro")
def test_sin_sesion_la_ruta_22_responde_401_y_no_entrega_ningun_libro() -> None:
    """US-267."""


@scenario(FEATURE, "La descarga no cambia el análisis del curso y deja una línea de registro sin textos ni personas")
def test_la_descarga_no_cambia_el_analisis_y_deja_una_linea_de_registro_sin_textos_ni_personas() -> None:
    """US-267."""


@scenario(FEATURE, "Un curso de una sección deja en la línea de registro que su análisis es el del curso")
def test_un_curso_de_una_seccion_deja_en_la_linea_de_registro_que_su_analisis_es_el_de_la() -> None:
    """US-267."""


@scenario(FEATURE, "Un 409 no deja la línea de descarga")
def test_un_409_no_deja_la_linea_de_descarga() -> None:
    """US-267."""




# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def mundo(ctx: Escenario) -> dict[str, Any]:
    return C.mundo_de(ctx)


def declarar_el_analisis(ctx: Escenario, correo: str = COORD) -> None:
    """Borrador completo y declaración del curso 999001 con la foto de las tres secciones, y la cuenta queda con la sesión."""
    m = mundo(ctx)
    C.guardar_borrador_022(ctx.api.dueno, m, 1, correo=correo)
    C.declarar_curso_022(ctx.api.dueno, m, FOTO_TRES, version=1, correo=correo)
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


def reemplazar_la_902(ctx: Escenario, con_r17: bool) -> None:
    m = mundo(ctx)
    C.publicar_seccion_022(ctx.api.dueno, m, "999001", "902", 512, 712 if con_r17 else None, C.CIFRAS_022[("999001", "902")],
                           reemplaza=m["carga"][502])


def cambiar_la_meta(ctx: Escenario, de: float, a: float) -> None:
    cambiadas = ctx.api.dueno.execute(
        "UPDATE abet.parametro_valor SET valor_numero = %s WHERE clave = 'META_LOGRO' AND valor_numero = %s"
        " AND conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = %s)",
        (a, de, C.CONJUNTO_022)).rowcount
    assert cambiadas == 1


def filas_del_analisis(ctx: Escenario) -> dict[str, list[str]]:
    """Cada fila de las cinco tablas de V1_19 y de abet.mejora_declaracion como texto, para comparar su contenido y no solo su número."""
    return {t: sorted(f[0] for f in ctx.filas(f"SELECT x::text FROM abet.{t} x")) for t in (*TABLAS_DEL_ANALISIS, "mejora_declaracion")}


def pedir_22(ctx: Escenario, correo: str | None, periodo: Any, asignatura: Any, caplog: Any = None) -> Any:
    """GET de la ruta 22 con la sesión de correo, o la de quien inició sesión al último, y guarda la respuesta y los conteos de antes."""
    correo = correo or ctx.extras["con_sesion"]
    ctx.extras["con_sesion"] = correo
    cliente = ctx.sesion(correo)
    ctx.extras["pedido"] = (periodo, asignatura)
    ctx.extras["filas_antes"] = filas_del_analisis(ctx)
    if caplog is not None:
        caplog.set_level(logging.INFO, logger="abet.api")
        ctx.extras["caplog"] = caplog
    ctx.respuesta = A.pedir_r18(cliente, "GET", RUTA_22, periodo=periodo, asignatura=asignatura)
    return ctx.respuesta


def libro(ctx: Escenario) -> openpyxl.Workbook:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    return openpyxl.load_workbook(io.BytesIO(ctx.respuesta.content))


def nombre_del_archivo(ctx: Escenario) -> str:
    return re.fullmatch(r'attachment; filename="([^"]+)"', ctx.respuesta.headers["content-disposition"])[1]


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene la sesión iniciada con rol "(?P<rol>[A-Z_]+)"'))
def _sesion_con_rol(ctx: Escenario, correo: str, rol: str) -> None:
    """Reemplaza el paso del conftest: crea el mundo de la 022 antes de iniciar la sesión, porque este .feature la pide primero."""
    mundo(ctx)
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [(rol, True)]
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given(parsers.re(r'que "profesor\.901@example\.invalid" tiene la sesión iniciada con rol "PROFESOR" y dicta la 901 de 999001'))
def _profesor_con_espia(ctx: Escenario) -> None:
    """El profesor inicia sesión y secciones_visibles() queda vigilada, para comprobar que la ruta 22 no la llama (403 antes)."""
    from app import permisos

    m = mundo(ctx)
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE usuario_id = %s AND seccion_id = %s",
                   m["usuario"]["profesor.901@example.invalid"], m["seccion"][("999001", "901")]) == 1
    original, llamadas = permisos.secciones_visibles, []

    def espia(*argumentos: Any, **opciones: Any) -> Any:
        llamadas.append(argumentos)
        return original(*argumentos, **opciones)

    ctx.request.getfixturevalue("monkeypatch").setattr(permisos, "secciones_visibles", espia)
    ctx.extras["llamadas_a_secciones_visibles"] = llamadas
    ctx.sesion("profesor.901@example.invalid")
    ctx.extras["con_sesion"] = "profesor.901@example.invalid"


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2")
def _tres_completas(ctx: Escenario) -> None:
    m = mundo(ctx)
    assert sorted(m["carga"]) == [501, 502, 503, 601] and sorted(m["r17"]) == [701, 702, 703, 801]
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 0


@given(parsers.re(r'que "(?P<correo>[^"]+)" declaró el análisis del curso y no cambió nada después'))
def _declaro_el_analisis(ctx: Escenario, correo: str) -> None:
    declarar_el_analisis(ctx, correo)


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo y el análisis del curso está vigente")
def _tres_completas_y_vigente(ctx: Escenario) -> None:
    _tres_completas(ctx)
    declarar_el_analisis(ctx)


@given("que 999002 tiene solo la sección 901 con su R-17 completo y ninguna fila en abet.r18_declaracion")
def _una_seccion_sin_filas(ctx: Escenario) -> None:
    m = mundo(ctx)
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", m["carga"][601]) == "PUBLICADA"
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion WHERE asignatura_id = %s", m["asignatura"]["999002"]) == 0


@given("que 999002 tiene solo la sección 901 con su R-17 completo y el análisis del curso vigente")
def _una_seccion_con_r17(ctx: Escenario) -> None:
    _una_seccion_sin_filas(ctx)
    C.declarar_curso_022(ctx.api.dueno, mundo(ctx), [("901", 601, 801)], asignatura="999002", correo=DIRECCION,
                         pis={**C.FOTO_PI_022, "1.1": ("BUENA_PRACTICA", 83.3, 70.0, "VERDE")})


ESTADOS = {
    "la 903 tiene su carga 503 sin declaración vigente del R-17, y la 901 y la 902 tienen R-17 completo": "pendiente",
    "las tres tienen R-17 completo y el curso tiene solo un borrador del análisis": "borrador",
    "las tres tienen R-17 completo y no hay ni borrador ni declaración del análisis": "nada",
    "las tres tienen R-17 completo y la 902 reemplazó su carga por la 512 con la declaración 712 completa": "reemplazo",
    "las tres tienen R-17 completo, el análisis está declarado y la meta del curso cambió de 70,0 % a 45,0 %": "meta",
    "las tres tienen R-17 completo y la 902 tiene una carga PUBLICADA de la carrera IND": "carrera",
    "las tres tienen R-17 completo y la carga 502 usa una meta de 75,0 %": "reglas",
}


def aplicar_estado(ctx: Escenario, estado: str) -> None:
    m = mundo(ctx)
    d = ctx.api.dueno
    if estado == "pendiente":
        C.quitar_declaracion_r17_022(d, m, 703)
    elif estado == "retirada":
        # Con el análisis ya declarado la foto referencia la declaración del R-17, que no se borra: la 903 pierde su carga PUBLICADA.
        C.retirar_carga_022(d, m, 503)
    elif estado == "borrador":
        C.guardar_borrador_022(d, m, 1)
        assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 0
    elif estado == "nada":
        assert ctx.uno("SELECT count(*) FROM abet.r18_borrador") == 0 and ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 0
    elif estado == "reemplazo":
        declarar_el_analisis(ctx)
        reemplazar_la_902(ctx, con_r17=True)
    elif estado == "meta":
        declarar_el_analisis(ctx)
        cambiar_la_meta(ctx, 0.70, 0.45)
    elif estado == "carrera":
        C.sembrar_industrial_022(d, m)
        C.pasar_seccion_a_industrial_022(d, m, "902", 582, 782)
    elif estado == "reglas":
        C.conjunto_con_022(d, "R-PRUEBA-022-DISTINTO", meta=0.75, nivel=3)
        d.execute("UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas"
                  " WHERE version = 'R-PRUEBA-022-DISTINTO') WHERE carga_id = %s", (m["carga"][502],))
    else:
        raise AssertionError(estado)


@given(parsers.re(r"que (?P<estado>(?:la 903 tiene su carga 503 sin declaración vigente del R-17, y la 901 y la 902 tienen R-17 completo"
                  r"|las tres tienen R-17 completo(?: y| ,|,).*))"))
def _estado_del_curso(ctx: Escenario, estado: str) -> None:
    aplicar_estado(ctx, ESTADOS[estado])


@given("que la 903 de 999001 tiene su carga 503 sin declaración vigente del R-17")
def _903_sin_declaracion(ctx: Escenario) -> None:
    aplicar_estado(ctx, "pendiente")
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", mundo(ctx)["carga"][503]) == 0


@given("que la 901 no tiene carga, la 902 tiene su carga 502 RECHAZADA y la 903 tiene la carga 503 sin declaración vigente")
def _ninguna_completa(ctx: Escenario) -> None:
    m, d = mundo(ctx), ctx.api.dueno
    C.retirar_carga_022(d, m, 501)
    C.retirar_carga_022(d, m, 502)
    C.quitar_declaracion_r17_022(d, m, 703)
    assert ctx.uno("SELECT count(*) FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.asignatura a USING (asignatura_id)"
                   " WHERE a.codigo = '999001' AND c.estado = 'PUBLICADA'") == 1


@given("que el análisis de 999001 está declarado y la 902 reemplaza su carga por la 512, que todavía no tiene declaración")
def _declarado_y_512_sin_r17(ctx: Escenario) -> None:
    declarar_el_analisis(ctx)
    reemplazar_la_902(ctx, con_r17=False)
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", mundo(ctx)["carga"][512]) == 0


@given("que la sección 901 de 999002 tiene la carga 601 PUBLICADA y ninguna declaración")
def _una_seccion_sin_declaracion(ctx: Escenario) -> None:
    m = mundo(ctx)
    C.quitar_declaracion_r17_022(ctx.api.dueno, m, 801)
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", m["carga"][601]) == 0


@given(parsers.re(r"que 999001 está en el estado (?P<estado>las tres con R-17 completo y el análisis al día"
                  r"|las tres con R-17 completo y el análisis desactualizado|dos con R-17 completo y una pendiente) en 2026-2"))
def _estado_con_la_ruta_29(ctx: Escenario, estado: str) -> None:
    mundo(ctx)
    if estado == "las tres con R-17 completo y el análisis al día":
        declarar_el_analisis(ctx)
    elif estado == "las tres con R-17 completo y el análisis desactualizado":
        declarar_el_analisis(ctx)
        reemplazar_la_902(ctx, con_r17=True)
    else:
        C.quitar_declaracion_r17_022(ctx.api.dueno, mundo(ctx), 703)
        ctx.sesion(COORD)
        ctx.extras["con_sesion"] = COORD


@given("que 999001 tiene tres secciones en 2026-2 con el R-17 completo y 999009 no tiene ninguna")
def _tres_y_ninguna(ctx: Escenario) -> None:
    _tres_completas(ctx)
    assert [ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = %s", c)
            for c in ("999001", "999009")] == [3, 0]


@given("que 999001 está en cada uno de los estados de los 409 de la ruta 22 en 2026-2")
def _en_cada_estado(ctx: Escenario) -> None:
    _tres_completas(ctx)
    ctx.extras["estados_409"] = ["nada", "borrador", "meta", "retirada", "reglas", "carrera"]


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r'(?:"(?P<correo>[^"]+)" )?pide la ruta 22 con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def _pide_la_ruta_22(ctx: Escenario, caplog: Any, correo: str | None, periodo: str, asignatura: str) -> None:
    pedir_22(ctx, correo, periodo, asignatura, caplog)


@when('una petición sin cookie de sesión pide la ruta 22 con periodo "2026-2" y asignatura "999001"')
def _pide_sin_cookie(ctx: Escenario) -> None:
    mundo(ctx)
    ctx.respuesta = A.pedir_r18(ctx.api.cliente(), "GET", RUTA_22, periodo="2026-2", asignatura="999001")


@when(parsers.re(r'"(?P<correo>[^"]+)" pide la ruta 29 y después la ruta 22 de 999001'))
def _pide_la_29_y_la_22(ctx: Escenario, correo: str) -> None:
    ctx.extras["con_sesion"] = correo
    ctx.extras["ruta_29"] = C.pedir_29(ctx, correo, "2026-2", "999001")
    ctx.extras["ruta_22"] = A.pedir_r18(ctx.sesion(correo), "GET", RUTA_22, periodo="2026-2", asignatura="999001")
    ctx.respuesta = ctx.extras["ruta_22"]


@when("\"coordinacion.curso@example.invalid\" pide la ruta 22 en cada estado")
def _pide_en_cada_estado(ctx: Escenario) -> None:
    respuestas = []
    for estado in ctx.extras["estados_409"]:
        aplicar_estado(ctx, estado)
        respuestas.append(A.pedir_r18(ctx.sesion(COORD), "GET", RUTA_22, periodo="2026-2", asignatura="999001"))
    # El último estado es el de una cuenta sin el curso en su alcance, que recibe el mismo 409 sin cifras.
    respuestas.append(A.pedir_r18(ctx.sesion("coordinacion.otra@example.invalid"), "GET", RUTA_22, periodo="2026-2", asignatura="999001"))
    ctx.extras["respuestas_409"] = respuestas


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: la respuesta
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"la respuesta es 200 con (?:el tipo de un libro de Excel(?: y el nombre (?P<uno>R018_[0-9]+_[0-9-]+\.xlsx))?"
                 r"|el nombre (?P<otro>R018_[0-9]+_[0-9-]+\.xlsx))"))
def _respuesta_200(ctx: Escenario, uno: str | None, otro: str | None) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    if otro is None:
        assert ctx.respuesta.headers["content-type"] == TIPO_XLSX
    if uno or otro:
        assert nombre_del_archivo(ctx) == (uno or otro)
    assert ctx.respuesta.content[:2] == b"PK"


@then(parsers.re(r"la cabecera Content-Disposition trae attachment y el nombre (?P<nombre>R018_[0-9]+_[0-9-]+\.xlsx)"))
def _content_disposition(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.headers["content-disposition"] == f'attachment; filename="{nombre}"'


@then("las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff")
def _cabeceras(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store" and ctx.respuesta.headers["x-content-type-options"] == "nosniff"


@then("el nombre del archivo no termina en _PROPUESTA")
def _sin_propuesta(ctx: Escenario) -> None:
    assert not nombre_del_archivo(ctx).removesuffix(".xlsx").endswith("_PROPUESTA")


@then("la respuesta no trae Content-Disposition")
def _sin_content_disposition(ctx: Escenario) -> None:
    assert "content-disposition" not in {k.lower() for k in ctx.respuesta.headers}


@then("la ruta no arma ningún libro, ni siquiera con una fila «Pendiente»")
def _ningun_libro(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 409
    assert ctx.respuesta.content[:2] != b"PK" and not ctx.respuesta.headers.get("content-type", "").startswith("application/vnd.openxml")
    assert "Pendiente" not in ctx.respuesta.text and set(ctx.respuesta.json()) == {"detail"}


@then(parsers.re(r"la respuesta es 401 con el detail «(?P<detail>[^»]+)» y el tipo JSON"))
def _401(ctx: Escenario, detail: str) -> None:
    assert ctx.respuesta.status_code == 401 and ctx.respuesta.json() == {"detail": detail}
    assert ctx.respuesta.headers["content-type"].startswith("application/json")


@then("el detail no trae un número de secciones ni la palabra «completos»")
def _detail_sin_numeros(ctx: Escenario) -> None:
    detail = ctx.respuesta.json()["detail"]
    assert "completos" not in detail and not re.search(r"[0-9]", detail), detail


@then("la API no llama a permisos.secciones_visibles")
def _no_llama_a_secciones_visibles(ctx: Escenario) -> None:
    assert ctx.extras["llamadas_a_secciones_visibles"] == []


@then(parsers.re(r"la ruta 29 trae listo (?P<listo>verdadero|falso) y desactualizada (?P<desactualizada>verdadero|falso)"))
def _ruta_29_dice(ctx: Escenario, listo: str, desactualizada: str) -> None:
    r29 = ctx.extras["ruta_29"]
    assert r29.status_code == 200, r29.text
    assert (r29.json()["listo"], r29.json()["desactualizada"]) == (listo == "verdadero", desactualizada == "verdadero")


@then(parsers.re(r"la ruta 22 responde (?P<codigo>[0-9]+)"))
def _ruta_22_responde(ctx: Escenario, codigo: str) -> None:
    assert ctx.extras["ruta_22"].status_code == int(codigo), ctx.extras["ruta_22"].text


@then(parsers.re(r"ningún detail contiene las frases «carga publicada», «propuesto» ni «PROPUESTA»"))
def _sin_frases(ctx: Escenario) -> None:
    respuestas = ctx.extras["respuestas_409"]
    assert [r.status_code for r in respuestas] == [409] * len(respuestas), [(r.status_code, r.text) for r in respuestas]
    detalles = [r.json()["detail"] for r in respuestas]
    # Siete respuestas con seis textos: sin nada y con solo un borrador el texto es el mismo («Falta declarar...»), y los otros cinco
    # son desactualizado, R-17 pendiente, reglas distintas, varias carreras y el curso ajeno.
    assert len(detalles) == 7 and detalles[0] == detalles[1] and len(set(detalles)) == 6, detalles
    assert any("Faltan R-17 del curso" in d for d in detalles) and any("desactualizado" in d for d in detalles)
    for detail in detalles:
        assert "carga publicada" not in detail and "propuesto" not in detail.lower() and "PROPUESTA" not in detail.upper(), detail


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: el libro y la base
# ---------------------------------------------------------------------------------------------------------------------

@then("los cuadros A y B traen la causa y la acción de la declaración vigente 801 de la carga 601")
def _cuadros_de_la_801(ctx: Escenario) -> None:
    m = mundo(ctx)
    filas = ctx.filas("SELECT p.codigo, d.tipo, d.causa, d.accion FROM abet.mejora_declaracion_pi d JOIN abet.pi p USING (pi_id)"
                      " WHERE d.declaracion_id = %s ORDER BY p.codigo", m["r17"][801])
    assert [f[0] for f in filas] == ["1.1", "2.1"]
    hoja = libro(ctx)["III_y_IV"]
    # Con dos PI la hoja es la de la plantilla: el cuadro A trae sus renglones en B13 y B14 y el B en B17 y B18.
    assert hoja["B16"].value.startswith("B. Proponga acciones concretas")
    for fila_causa, fila_accion, (pi, tipo, causa, accion) in zip((13, 14), (17, 18), filas, strict=True):
        assert hoja[f"B{fila_causa}"].value == f"PI {pi} · {ROTULOS[tipo]}\n{causa}"
        assert hoja[f"B{fila_accion}"].value == f"PI {pi} · {ROTULOS[tipo]}\n{accion}"


@then("abet.r18_declaracion sigue sin filas de 999002")
def _sin_filas_de_999002(ctx: Escenario) -> None:
    asignatura = mundo(ctx)["asignatura"]["999002"]
    assert [ctx.uno(f"SELECT count(*) FROM abet.{t} WHERE asignatura_id = %s", asignatura) for t in TABLAS_DEL_ANALISIS] == [0] * 5


@then("la ruta lee el estado del curso, la vigencia del análisis y el libro en una sola transacción REPEATABLE READ de lectura y escritura")
def _una_sola_transaccion(ctx: Escenario, monkeypatch: Any) -> None:
    """D12. Las tres lecturas de la ruta comparten conexión e inicio de transacción, y cada una la ve REPEATABLE READ y de lectura y escritura (spec 025, AD-483: la ruta anota su fila en abet.descarga en la misma transacción).

    now() es la hora de inicio de la transacción, igual en todas sus sentencias, y en una conexión sin transacción abierta cada
    sentencia es la suya. Dos transacciones seguidas, aunque usen la misma conexión, no comparten ese instante.
    """
    from abet_carga import analisis_curso, r18

    visto: list[tuple[str, tuple[Any, ...]]] = []

    def vigilar(modulo: Any, nombre: str) -> None:
        real = getattr(modulo, nombre)

        def espia(conexion: Any, *argumentos: Any, **opciones: Any) -> Any:
            visto.append((nombre, conexion.execute("SELECT now(), pg_backend_pid(), current_setting('transaction_read_only'),"
                                                   " current_setting('transaction_isolation')").fetchone()))
            return real(conexion, *argumentos, **opciones)

        monkeypatch.setattr(modulo, nombre, espia)

    vigilar(analisis_curso, "estado_del_curso")
    vigilar(analisis_curso, "analisis_vigente")
    vigilar(r18, "armar")
    # La descarga del «Cuando» ya dejó su línea, y la que se pide ahora es la única que los pasos siguientes revisan.
    ctx.extras["caplog"].clear()
    periodo, asignatura = ctx.extras["pedido"]
    assert A.pedir_r18(ctx.sesion(ctx.extras["con_sesion"]), "GET", RUTA_22, periodo=periodo, asignatura=asignatura).status_code == 200
    assert [nombre for nombre, _ in visto] == ["estado_del_curso", "analisis_vigente", "armar"], visto
    assert len({(ahora, pid) for _, (ahora, pid, _, _) in visto}) == 1, visto
    assert {(solo_lectura, aislamiento) for _, (_, _, solo_lectura, aislamiento) in visto} == {("off", "repeatable read")}, visto


@then("las cinco tablas de V1_19 y abet.mejora_declaracion conservan las mismas filas con el mismo contenido")
def _mismas_filas(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    antes = ctx.extras["filas_antes"]
    assert antes["r18_declaracion"] and antes["r18_declaracion_pi"] and antes["mejora_declaracion"], antes
    assert filas_del_analisis(ctx) == antes


def lineas_de_descarga(ctx: Escenario) -> list[Any]:
    return [r for r in ctx.extras["caplog"].records if r.name == "abet.api" and "evento=descarga_r18" in r.getMessage()]


@then(parsers.re(r"el registro de abet\.api trae una línea WARNING con evento=descarga_r18, el usuario_id de la cuenta, periodo=2026-2, "
                 r"asignatura=999001, incluidas=901,902,903, omitidas=- y analisis=curso"))
def _linea_del_curso(ctx: Escenario) -> None:
    registros = lineas_de_descarga(ctx)
    assert len(registros) == 1 and registros[0].levelno == logging.WARNING, [r.getMessage() for r in registros]
    linea = registros[0].getMessage()
    usuario_id = ctx.usuario_id(ctx.extras["con_sesion"])
    for fragmento in (f"usuario_id={usuario_id}", "periodo=2026-2", "asignatura=999001", "incluidas=901,902,903", "omitidas=-", "analisis=curso"):
        assert re.search(rf"(?:^| ){re.escape(fragmento)}(?: |$)", linea), (fragmento, linea)
    ctx.extras["linea"] = linea


@then("la línea no trae correos, nombres ni el texto de ninguna causa o acción")
def _linea_sin_personas(ctx: Escenario) -> None:
    linea = ctx.extras["linea"]
    assert not CORREO.search(linea) and "example.invalid" not in linea
    textos = [t for fila in ctx.filas("SELECT causa FROM abet.r18_declaracion_pi UNION SELECT accion FROM abet.r18_declaracion_pi"
                                      " UNION SELECT causa FROM abet.mejora_declaracion_pi UNION SELECT accion FROM abet.mejora_declaracion_pi")
              for t in fila]
    assert textos and not [t for t in textos if t in linea]
    nombres = [n for (n,) in ctx.filas("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    assert not [n for n in nombres if n in linea]


@then("el registro de abet.api trae una línea WARNING con evento=descarga_r18, incluidas=901, omitidas=- y analisis=curso")
def _linea_de_una_seccion(ctx: Escenario) -> None:
    registros = lineas_de_descarga(ctx)
    assert len(registros) == 1 and registros[0].levelno == logging.WARNING, [r.getMessage() for r in registros]
    linea = registros[0].getMessage()
    for fragmento in ("asignatura=999002", "incluidas=901", "omitidas=-", "analisis=curso"):
        assert re.search(rf"(?:^| ){re.escape(fragmento)}(?: |$)", linea), (fragmento, linea)


@then("el registro de abet.api no trae ninguna línea con evento=descarga_r18 de esa petición")
def _sin_linea_de_descarga(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 409
    assert lineas_de_descarga(ctx) == []
