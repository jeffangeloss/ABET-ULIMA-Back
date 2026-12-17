"""Pasos de coordinacion_que_dicta.feature y de los escenarios del Back de subir_desde_p2.feature (spec 016, T036 a T039).

Una cuenta COORDINADOR sube el export y declara el análisis en la sección donde tiene fila en acceso.docente_seccion, siempre
que esa sección esté también en su alcance de coordinación (J-51 ligera, BR-ACCESO-17), sin un segundo rol por correo. Cada
escenario trabaja en una copia de la base «doble_rol» de conftest.py, con 450004 sección 410 y su plan, en el clúster
desechable y nunca en localhost:5432. Cada «Entonces» se comprueba con la respuesta de la API y con la base, sin dobles.

Los escenarios de la programación y de Q20 de este .feature, que corren guiones de db/, viven en
tests/aceptacion/pasos/test_coordinacion_que_dicta_base_feature.py.
"""

from __future__ import annotations

import io
import sys
from typing import Any

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
DICTA = "specs/016-r18-y-doble-rol/aceptacion/coordinacion_que_dicta.feature"
P2 = "specs/016-r18-y-doble-rol/aceptacion/subir_desde_p2.feature"
DIRECCION = C.DIRECCION
COORD_450010 = C.COORD_450010
SIN_ALCANCE = "La sección no está a su cargo."
HOJA_R17 = "Cursos de Carrera"
EXPORT_450004 = C.EXPORT_450004_410
PERIODO = "2026-2"


@pytest.fixture(autouse=True)
def _base_doble_rol(ctx: Escenario) -> None:
    ctx.crear_base("doble_rol")
    ctx.configurar_api(PERIODO, C.BORRADOR, "0")


@scenario(DICTA, "Sube en la sección que dicta y su rol sigue siendo COORDINADOR")
def test_sube_en_la_seccion_que_dicta_y_su_rol_sigue_siendo_coordinador() -> None:
    """T036."""


@scenario(DICTA, "El export de Blackboard Ultra con el idioma en español se carga igual que el de inglés")
def test_el_export_de_ultra_en_espanol_se_carga_igual() -> None:
    """BR-CARGA-07, BR-CARGA-14 y BR-CARGA-15, cambio del 2026-12-07."""


@scenario(DICTA, "Sin fila en docente_seccion no sube aunque la sección esté en su alcance")
def test_sin_fila_en_docente_seccion_no_sube() -> None:
    """T036."""


@scenario(DICTA, "Una fila en docente_seccion fuera de su alcance de coordinación no da escritura")
def test_una_fila_fuera_de_su_alcance_no_da_escritura() -> None:
    """T036."""


@scenario(DICTA, "Edita el análisis en la sección que dicta")
def test_edita_el_analisis_en_la_seccion_que_dicta() -> None:
    """T036."""


@scenario(DICTA, "Declara y obtiene el R-17 de su sección")
def test_declara_y_obtiene_el_r17_de_su_seccion() -> None:
    """T036."""


@scenario(DICTA, "Lee sin editar el análisis de la sección de otro profesor")
def test_lee_sin_editar_el_analisis_de_otro_profesor() -> None:
    """T036."""


@scenario(DICTA, "Una cuenta dada de baja recibe 401 aunque conserve su fila en docente_seccion")
def test_una_cuenta_dada_de_baja_recibe_401() -> None:
    """T036."""


@scenario(DICTA, "La lectura de la coordinación no cambia con la fila de docente_seccion")
def test_la_lectura_de_la_coordinacion_no_cambia() -> None:
    """T036."""


@scenario(DICTA, "El R-17 de la sección que dicta la coordinación lleva su nombre en D10")
def test_el_r17_de_la_seccion_que_dicta_lleva_su_nombre_en_d10() -> None:
    """T038."""


@scenario(P2, "La ruta 4 marca puede_subir en la sección que dicta la coordinación")
def test_la_ruta_4_marca_puede_subir_en_la_seccion_que_dicta() -> None:
    """T037."""


@scenario(P2, "La ruta 4 marca puede_subir en las secciones del profesor")
def test_la_ruta_4_marca_puede_subir_en_las_secciones_del_profesor() -> None:
    """T037."""


# Dados

def _con_sesion(ctx: Escenario, correo: str) -> None:
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


def _publicar_450004(ctx: Escenario, autor: str | None = DIRECCION) -> int:
    """Carga PUBLICADA inventada de 450004 sección 410 con el PI 6.2, con los niveles del export inventado."""
    filas = [C.Fila(2 + i, str(99600000 + i), (nivel,)) for i, nivel in enumerate((1, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4))]
    carga = C.publicar(ctx.api.dueno, asignatura="450004", numero="410", pis=C.PLAN_450004, filas=filas,
                       nombre_archivo="dicta_450004_410.xlsx", subida_por=autor)
    ctx.extras["carga"] = carga
    return carga


@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene la sesión iniciada con rol "COORDINADOR" y una fila de acceso\.docente_seccion en 450004 sección 410'))
def _sesion_con_fila_de_docente(ctx: Escenario, correo: str) -> None:
    assert ctx.filas("SELECT count(*) FROM acceso.coordinacion_alcance WHERE usuario_id = %s AND asignatura_id IS NOT NULL",
                     ctx.usuario_id(correo)) == [(1,)]
    # La fila de docente cae fuera de su alcance, que es solo 450010, así que la prueba es lo que no le da.
    C.cuenta_coordinador(ctx.api.dueno, correo, dicta=("450004", "410"))
    _con_sesion(ctx, correo)


@given(parsers.re(r'que el plan de 450004 en 2026-2 trae los PI 6\.1 y 6\.2'))
def _plan_de_450004_con_dos_pi(ctx: Escenario) -> None:
    C.plan(ctx.api.dueno, "450004", ("6.1", "6.2"))


@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene la sesión iniciada y 450004 sección 410 tiene su carga PUBLICADA'))
def _sesion_y_su_carga(ctx: Escenario, correo: str) -> None:
    _publicar_450004(ctx, correo)
    _con_sesion(ctx, correo)


@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene la sesión iniciada y guarda un borrador completo de 450004 sección 410 por la ruta 15'))
def _sesion_y_borrador(ctx: Escenario, correo: str) -> None:
    carga = _publicar_450004(ctx, correo)
    _con_sesion(ctx, correo)
    indicadores = ctx.sesion(correo).get(f"/api/cargas/{carga}/indicadores").json()["indicadores"]
    cuerpo = {"version": 0, "indicadores": C.clasificar([
        {"pi": i["pi"], "tipo": i["tipo_registro"], "causa": f"Causa de prueba del PI {i['pi']}.",
         "accion": f"Acción de prueba del PI {i['pi']}."} for i in indicadores if i["tipo_registro"] is not None])}
    respuesta = ctx.sesion(correo).put(f"/api/cargas/{carga}/mejora/borrador", json=cuerpo)
    assert respuesta.status_code == 200, respuesta.text
    ctx.extras["version"] = respuesta.json()["version"]


@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene la sesión iniciada y 450002 sección 410 tiene la carga PUBLICADA de "(?P<autor>[^"]+)"'))
def _sesion_y_carga_de_otro(ctx: Escenario, correo: str, autor: str) -> None:
    filas = [C.Fila(2 + i, str(99610000 + i), (nivel, nivel, nivel)) for i, nivel in enumerate((1, 2, 3, 4, 4))]
    ctx.extras["carga"] = C.publicar(ctx.api.dueno, asignatura="450002", numero="410", pis=("5.1", "5.2", "5.3"), filas=filas,
                                     nombre_archivo="dicta_450002_410.xlsx", subida_por=autor)
    _con_sesion(ctx, correo)


@given(parsers.re(r'que "(?P<correo>[^"]+)" tenía la sesión iniciada y su cuenta pasa a activo falso'))
def _sesion_y_baja(ctx: Escenario, correo: str) -> None:
    _con_sesion(ctx, correo)
    ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s", (correo,))


@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene el nombre «(?P<nombre>[^»]+)» y 450004 sección 410 su carga PUBLICADA con su declaración vigente'))
def _con_nombre_y_declaracion(ctx: Escenario, correo: str, nombre: str) -> None:
    assert nombre.startswith("Profesor Inventado")
    ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET nombre = %s WHERE correo = %s", (nombre, correo))
    carga = _publicar_450004(ctx, correo)
    C.declarar(ctx.api.dueno, carga, correo=correo)
    _con_sesion(ctx, correo)


# Cuando

@when(parsers.re(r'sube "(?P<nombre>[^"]+)" a (?P<asignatura>[0-9]{6}) sección (?P<numero>[0-9]+) por la ruta 5(?P<sin>, sin el parámetro reemplaza)?'))
def _sube(ctx: Escenario, nombre: str, asignatura: str, numero: str, sin: str | None) -> None:
    ctx.subir(ctx.extras["con_sesion"], ctx.de_inventados(nombre), nombre, numero, asignatura)
    ctx.extras["subida"] = (asignatura, numero)


@when(parsers.re(r'pide GET /api/cargas/\{carga_id\}/mejora de esa carga'))
def _pide_la_mejora(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(ctx.extras["con_sesion"]).get(f"/api/cargas/{ctx.extras['carga']}/mejora")


@when(parsers.re(r'declara por la ruta 16'))
def _declara(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(ctx.extras["con_sesion"]).post(
        f"/api/cargas/{ctx.extras['carga']}/mejora/declaracion", json={"version": ctx.extras["version"]})


@when(parsers.re(r'pide GET /api/resumen-curso de 450002 y de 450004 con periodo "2026-2"'))
def _pide_los_resumenes(ctx: Escenario) -> None:
    cliente = ctx.sesion(ctx.extras["con_sesion"])
    ctx.extras["resumenes"] = {a: cliente.get("/api/resumen-curso", params={"periodo": PERIODO, "asignatura": a})
                               for a in ("450002", "450004")}


@when(parsers.re(r'pide la ruta 7 de esa carga'))
def _pide_la_ruta_7(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(ctx.extras["con_sesion"]).get(f"/api/cargas/{ctx.extras['carga']}/r17.xlsx")


@when(parsers.re(r'pide GET /api/secciones con periodo "2026-2"'))
def _pide_secciones(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(ctx.extras["con_sesion"]).get("/api/secciones", params={"periodo": PERIODO})
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


# Entonces

@then(parsers.re(r'la respuesta es 201 con la constancia de la carga'))
def _es_201(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    cuerpo = ctx.respuesta.json()
    assert cuerpo["estado"] == "PUBLICADA" and isinstance(cuerpo["carga_id"], int)
    leida = ctx.sesion(ctx.extras["con_sesion"]).get(f"/api/cargas/{cuerpo['carga_id']}")
    assert leida.status_code == 200 and leida.json() == cuerpo
    assert ctx.cuenta("carga", "carga_id = %s AND subida_por = %s", cuerpo["carga_id"],
                      ctx.usuario_id(ctx.extras["con_sesion"])) == 1


@then(parsers.re(r'la constancia dice 4 filas leídas y aceptadas, ningún rechazo ni aviso, y los PI 6\.1 y 6\.2 con puntaje 4'))
def _constancia_del_export_en_espanol(ctx: Escenario) -> None:
    cuerpo = ctx.respuesta.json()
    assert (cuerpo["filas_leidas"], cuerpo["filas_aceptadas"], cuerpo["filas_rechazadas"]) == (4, 4, 0)
    assert cuerpo["avisos"] == [] and cuerpo["rechazos"] == []
    assert cuerpo["columnas"] == [{"pi": "6.1", "puntaje_maximo_declarado": 4}, {"pi": "6.2", "puntaje_maximo_declarado": 4}]


@then(parsers.re(r'su rol sigue siendo COORDINADOR en acceso\.usuario_autorizado'))
def _rol_sigue(ctx: Escenario) -> None:
    assert ctx.filas("SELECT rol FROM acceso.usuario_autorizado WHERE correo = %s", ctx.extras["con_sesion"]) == [("COORDINADOR",)]


@then(parsers.re(r'la respuesta es 403 con el código SIN_ALCANCE(?: y el detail «(?P<detail>[^»]+)»)?'))
def _es_403(ctx: Escenario, detail: str | None) -> None:
    assert ctx.respuesta.status_code == 403 and ctx.respuesta.json() == {"detail": SIN_ALCANCE}
    assert detail is None or detail == SIN_ALCANCE


@then(parsers.re(r'no nace ninguna fila en abet\.carga'))
def _sin_cargas_nuevas(ctx: Escenario) -> None:
    assert ctx.conteos() == ctx.antes


@then(parsers.re(r'GET /api/secciones con periodo "2026-2" no trae la sección 410 de 450004'))
def _sin_la_seccion(ctx: Escenario) -> None:
    respuesta = ctx.sesion(ctx.extras["con_sesion"]).get("/api/secciones", params={"periodo": PERIODO})
    assert respuesta.status_code == 200
    assert ("450004", "410") not in {(s["asignatura"]["codigo"], s["numero"]) for s in respuesta.json()}


@then(parsers.re(r'la respuesta es 200 con puede_editar igual a true y su borrador'))
def _puede_editar(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    cuerpo = ctx.respuesta.json()
    assert cuerpo["puede_editar"] is True and "borrador" in cuerpo


@then(parsers.re(r'la respuesta es 200 con puede_editar igual a false y sin borrador'))
def _no_puede_editar(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    cuerpo = ctx.respuesta.json()
    assert cuerpo["puede_editar"] is False and cuerpo["borrador"] is None


@then(parsers.re(r'PUT /api/cargas/\{carga_id\}/mejora/borrador de esa carga responde 403 con SIN_ALCANCE'))
def _put_403(ctx: Escenario) -> None:
    antes = ctx.conteos()
    respuesta = ctx.sesion(ctx.extras["con_sesion"]).put(
        f"/api/cargas/{ctx.extras['carga']}/mejora/borrador", json={"version": 0, "indicadores": []})
    assert respuesta.status_code == 403 and respuesta.json() == {"detail": SIN_ALCANCE}
    assert ctx.conteos() == antes


@then(parsers.re(r'la respuesta es 201 con la declaración vigente'))
def _declaracion_vigente(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    vigente = ctx.sesion(ctx.extras["con_sesion"]).get(f"/api/cargas/{ctx.extras['carga']}/mejora").json()["declaracion"]
    assert vigente is not None and vigente["declarada_en"] == ctx.respuesta.json()["declarada_en"]


@then(parsers.re(r'la ruta 7 de esa carga responde 200 con el R-17'))
def _r17(ctx: Escenario) -> None:
    respuesta = ctx.sesion(ctx.extras["con_sesion"]).get(f"/api/cargas/{ctx.extras['carga']}/r17.xlsx")
    assert respuesta.status_code == 200 and respuesta.headers["content-type"].startswith(A.XLSX)


@then(parsers.re(r'la respuesta es 401, como toda petición de una cuenta dada de baja \(BR-ACCESO-06\)'))
def _es_401(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 401, ctx.respuesta.text


@then(parsers.re(r'cada respuesta trae las secciones que da su alcance de la carrera AMB, ni más ni menos que antes de este cambio'))
def _lectura_igual(ctx: Escenario) -> None:
    referencia = ctx.sesion(A.COORDINACION)
    for asignatura, respuesta in ctx.extras["resumenes"].items():
        assert respuesta.status_code == 200, respuesta.text
        numeros = [s["numero"] for s in respuesta.json()["indicadores"][0]["secciones"]]
        existentes = sorted(n for (n,) in ctx.filas(
            "SELECT s.numero FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
            " JOIN abet.periodo p USING (periodo_id) WHERE a.codigo = %s AND p.codigo = %s", asignatura, PERIODO))
        assert numeros == existentes and numeros
        # La coordinación de la carrera sin fila de docente recibe exactamente lo mismo.
        igual = referencia.get("/api/resumen-curso", params={"periodo": PERIODO, "asignatura": asignatura})
        assert igual.json() == respuesta.json()


@then(parsers.re(r'la celda D10 del R-17 dice «(?P<nombre>[^»]+)»'))
def _d10(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    hoja = load_workbook(io.BytesIO(ctx.respuesta.content))[HOJA_R17]
    assert hoja["D10"].value == nombre


@then(parsers.re(r'la sección 410 de 450004 trae puede_subir igual a true'))
def _puede_subir_la_450004(ctx: Escenario) -> None:
    secciones = {(s["asignatura"]["codigo"], s["numero"]): s for s in ctx.respuesta.json()}
    assert secciones[("450004", "410")]["puede_subir"] is True


@then(parsers.re(r'las secciones 410 y 411 de 450002 traen puede_subir igual a false'))
def _no_puede_subir_la_450002(ctx: Escenario) -> None:
    secciones = {(s["asignatura"]["codigo"], s["numero"]): s for s in ctx.respuesta.json()}
    assert [secciones[("450002", n)]["puede_subir"] for n in ("410", "411")] == [False, False]


@then(parsers.re(r'cada sección de la respuesta trae puede_subir igual a true'))
def _todas_pueden_subir(ctx: Escenario) -> None:
    secciones = ctx.respuesta.json()
    assert secciones and all(s["puede_subir"] is True for s in secciones)


@then(parsers.re(r'ninguna sección trae una clave que no esté en la lista cerrada de la ruta 4 más puede_subir, r17 y '
                 r'cambios_sin_declarar$'))
def _lista_cerrada(ctx: Escenario) -> None:
    # Cambio del 2026-12-17 (spec 025, BR-PERIODO-09): r17 y cambios_sin_declarar entran a la lista cerrada.
    cerrada = {"seccion_id", "asignatura", "numero", "periodo", "pi", "tiene_plan", "estado", "carga_id", "filas_leidas",
               "filas_aceptadas", "puede_subir", "r17", "cambios_sin_declarar"}
    assert all(set(s) == cerrada for s in ctx.respuesta.json())
