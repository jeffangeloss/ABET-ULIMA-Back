"""Pasos de ruta_28_del_profesor.feature (US-343 de la spec 026, T782, T783, T781 y T787), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba contra la respuesta de la API real, con la base desechable de la spec 011, el mundo de
tests/cargas_de_prueba.mundo_026() y esperados escritos a mano desde el .feature, sin dobles del sistema bajo prueba. Todo es inventado,
con cuentas de example.invalid y alumnos de 99600000 en adelante.
"""

from __future__ import annotations

import json
import sys

import pytest
from pytest_bdd import given, scenario, then, when

from app import permisos, sesion

from .escenarios_011 import api_011, base, plantilla_011  # noqa: F401  (fixtures)

pytestmark = pytest.mark.base
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/026-tablero-por-rol/aceptacion/ruta_28_del_profesor.feature"
RUTA = "/api/tablero"
# Las rutas 17, 20 y 29 del contrato: el avance, el resumen del curso y el análisis del curso (R-18).
RUTAS_DE_LA_COORDINACION = ("/api/avance", "/api/resumen-curso", "/api/r18")
UNO, DOS, TRES = "Profesor Inventado Uno", "Profesor Inventado Dos", "Profesor Inventado Tres"


@scenario(FEATURE, "El profesor recibe solo las secciones que dicta en todos sus periodos")
def test_el_profesor_recibe_solo_sus_secciones_en_todos_sus_periodos() -> None:
    """US-343, escenario 1."""


@scenario(FEATURE, "La sección que comparte no revela el nombre del otro docente")
def test_la_seccion_que_comparte_no_revela_el_nombre_del_otro_docente() -> None:
    """US-343, escenario 2."""


@scenario(FEATURE, "Un profesor sin cargas publicadas recibe listas vacías")
def test_un_profesor_sin_cargas_publicadas_recibe_listas_vacias() -> None:
    """US-343, escenario 3."""


@scenario(FEATURE, "El profesor sigue sin entrar a las rutas de la coordinación")
def test_el_profesor_sigue_sin_entrar_a_las_rutas_de_la_coordinacion() -> None:
    """US-343, escenario 4."""


@scenario(FEATURE, "La coordinación recibe los nombres de las secciones de su alcance")
def test_la_coordinacion_recibe_los_nombres_de_las_secciones_de_su_alcance() -> None:
    """US-343, escenario 5."""


@scenario(FEATURE, "Una cuenta inactiva recibe 403 aunque dicte secciones")
def test_una_cuenta_inactiva_recibe_403_aunque_dicte_secciones() -> None:
    """US-343, escenario 6."""


@pytest.fixture
def caso(api_011):  # noqa: F811
    return {"api": api_011, "mundo": None, "respuesta": None, "respuestas": []}


def pedir_cliente(caso, correo):
    cliente = caso.setdefault("clientes", {}).get(correo)
    if cliente is None:
        cliente = caso["clientes"][correo] = caso["api"].sesion(correo)
    return cliente


def pedir(caso, correo, ruta=RUTA, **parametros):
    return pedir_cliente(caso, correo).get(ruta, params=parametros)


def cuerpo(caso):
    assert caso["respuesta"].status_code == 200, caso["respuesta"].text
    return caso["respuesta"].json()


def dicta(caso, correo):
    """Las secciones (periodo, número) que la base le asigna a la cuenta, leídas de acceso.docente_seccion."""
    return {(p, n) for p, n in caso["api"].dueno.execute(
        "SELECT pe.codigo, s.numero FROM acceso.docente_seccion d JOIN acceso.usuario_autorizado u USING (usuario_id)"
        " JOIN abet.seccion s USING (seccion_id) JOIN abet.periodo pe USING (periodo_id) WHERE u.correo = %s", (correo,))}


def nombre_de(caso, correo):
    return caso["api"].uno("SELECT nombre FROM acceso.usuario_autorizado WHERE correo = %s", correo)


# Antecedentes

@given("la asignatura 999101 «Química General» con las secciones 701, 702 y 703 de 2026-1 y la 601 de 2025-1, todas con carga PUBLICADA")
def asignatura_999101(caso):
    caso["mundo"] = C.mundo_026(caso["api"].dueno)
    publicadas = {(p, n) for p, n in caso["api"].dueno.execute(
        "SELECT pe.codigo, s.numero FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.periodo pe USING (periodo_id)"
        " JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '999101' AND c.estado = 'PUBLICADA'")}
    assert publicadas == {("2026-1", "701"), ("2026-1", "702"), ("2026-1", "703"), ("2025-1", "601")}


@given("profesor.701@example.invalid, «Profesor Inventado Uno», dicta la 701 y la 702 de 2026-1 y la 601 de 2025-1")
def profesor_uno(caso):
    correo = "profesor.701@example.invalid"
    assert nombre_de(caso, correo) == UNO
    assert dicta(caso, correo) == {("2026-1", "701"), ("2026-1", "702"), ("2025-1", "601")}


@given("profesor.702@example.invalid, «Profesor Inventado Dos», dicta también la 702")
def profesor_dos(caso):
    correo = "profesor.702@example.invalid"
    assert nombre_de(caso, correo) == DOS
    assert dicta(caso, correo) == {("2026-1", "702")}


@given("profesor.703@example.invalid, «Profesor Inventado Tres», dicta la 703")
def profesor_tres(caso):
    correo = "profesor.703@example.invalid"
    assert nombre_de(caso, correo) == TRES
    assert dicta(caso, correo) == {("2026-1", "703")}


@given("profesor.704@example.invalid, «Profesor Inventado Cuatro», con la 704 de 2026-1 en BORRADOR")
def profesor_cuatro(caso):
    # Una carga que no está PUBLICADA: la base no tiene un estado BORRADOR para la carga, y EN_CURSO es la que no llegó a publicarse.
    correo = "profesor.704@example.invalid"
    assert nombre_de(caso, correo) == "Profesor Inventado Cuatro"
    assert dicta(caso, correo) == {("2026-1", "704")}
    estados = {e for (e,) in caso["api"].dueno.execute(
        "SELECT c.estado FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.periodo pe USING (periodo_id)"
        " JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '999101' AND s.numero = '704' AND pe.codigo = '2026-1'")}
    assert estados == {"EN_CURSO"}


@given("coordinacion.quimica@example.invalid coordina 999101 en 2026-1")
def coordinacion_quimica(caso):
    C.coordinar_en_026(caso["api"].dueno, "coordinacion.quimica@example.invalid", "999101")


@given("profesor.701@example.invalid con su cuenta inactiva")
def cuenta_inactiva(caso):
    correo = "profesor.701@example.invalid"
    assert dicta(caso, correo)
    # La sesión se abre antes de la baja, como la de quien ya había entrado.
    cliente = pedir_cliente(caso, correo)
    usuario_id = caso["mundo"]["usuario"][correo]
    caso["api"].dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE usuario_id = %s", (usuario_id,))
    caso["baja"] = (cliente, sesion.Usuario(usuario_id, correo, "PROFESOR"))


# Cuando

@when("profesor.701@example.invalid pide GET /api/tablero")
def profesor_uno_pide(caso):
    correo = "profesor.701@example.invalid"
    if "baja" in caso:
        # La capa de sesión (app/sesion.py, WHERE u.activo) ya responde 401 a una cuenta dada de baja. El 403 SOLO_COORDINACION es del
        # guardián, que protege la petición que ya pasó esa capa un instante antes de la baja, y se prueba con la identidad ya resuelta.
        cliente, usuario = caso["baja"]
        caso["real"] = cliente.get(RUTA)
        cliente.app.dependency_overrides[sesion.usuario_actual] = lambda: usuario
        caso["respuesta"] = cliente.get(RUTA)
        return
    caso["respuesta"] = pedir(caso, correo)


@when("profesor.704@example.invalid pide GET /api/tablero")
def profesor_cuatro_pide(caso):
    caso["respuesta"] = pedir(caso, "profesor.704@example.invalid")


@when("coordinacion.quimica@example.invalid pide GET /api/tablero")
def coordinacion_pide(caso):
    caso["respuesta"] = pedir(caso, "coordinacion.quimica@example.invalid")


@when("profesor.701@example.invalid pide las rutas 17, 20 y 29")
def profesor_pide_la_coordinacion(caso):
    caso["respuestas"] = [pedir(caso, "profesor.701@example.invalid", ruta) for ruta in RUTAS_DE_LA_COORDINACION]


# Entonces

@then("la respuesta es 200")
def respuesta_200(caso):
    assert caso["respuesta"].status_code == 200, caso["respuesta"].text


@then("«secciones» trae la 601, la 701 y la 702 y no la 703")
def secciones_del_profesor(caso):
    secciones = cuerpo(caso)["secciones"]
    assert [(s["periodo"], s["asignatura"], s["asignatura_nombre"], s["numero"]) for s in secciones] == [
        ("2025-1", "999101", "Química General", "601"), ("2026-1", "999101", "Química General", "701"),
        ("2026-1", "999101", "Química General", "702")]


@then("«filas» trae filas de la 601, de la 701 y de la 702 y ninguna de la 703")
def filas_del_profesor(caso):
    datos = cuerpo(caso)
    por_seccion: dict[tuple[str, str], list[str]] = {}
    for fila in datos["filas"]:
        s = datos["secciones"][fila["seccion"]]
        por_seccion.setdefault((s["periodo"], s["numero"]), []).append(fila["pi"])
        # tres de los cuatro alumnos de cada sección logran el PI, así que las cifras son las de su propia carga
        assert (fila["logrados"], fila["calificados"], fila["estudiantes_por_nivel"]) == (3, 4, [0, 1, 3, 0])
        assert fila["carrera"] == "AMB" and fila["so"] == 4
    assert {k: sorted(v) for k, v in por_seccion.items()} == {
        ("2025-1", "601"): ["4.1"], ("2026-1", "701"): ["4.1", "4.2"], ("2026-1", "702"): ["4.1", "4.2"]}
    assert len(datos["filas"]) == 5


@then("«carrera» va en null y «carreras» trae solo la carrera de sus cargas")
def carrera_en_null(caso):
    datos = cuerpo(caso)
    assert datos["carrera"] == {"codigo": None, "nombre": None}
    assert datos["carreras"] == [{"codigo": "AMB", "nombre": caso["api"].uno(
        "SELECT nombre FROM abet.carrera WHERE codigo = 'AMB'")}]


@then("toda lista «profesores» de «secciones» va vacía")
def profesores_vacios(caso):
    secciones = cuerpo(caso)["secciones"]
    assert len(secciones) == 3
    assert [s["profesores"] for s in secciones] == [[], [], []]
    assert all("profesores" in s for s in secciones)


@then("el cuerpo serializado no contiene «Profesor Inventado Dos» ni «Profesor Inventado Tres»")
def sin_nombres(caso):
    texto = caso["respuesta"].text
    assert texto and "Profesor Inventado" not in texto
    assert DOS not in texto and TRES not in texto and UNO not in texto
    # lo que no debe pasar: el cuerpo es el de la ruta, no uno vacío
    assert json.loads(texto)["filas"]


@then("«secciones» y «filas» van vacías")
def listas_vacias(caso):
    datos = cuerpo(caso)
    assert datos["secciones"] == [] and datos["filas"] == [] and datos["indicadores"] == []
    assert datos["carrera"] == {"codigo": None, "nombre": None} and datos["carreras"] == []


@then("cada una responde 403")
def cada_una_403(caso):
    assert len(caso["respuestas"]) == 3
    for ruta, respuesta in zip(RUTAS_DE_LA_COORDINACION, caso["respuestas"], strict=True):
        assert respuesta.status_code == 403, ruta
        assert respuesta.json() == {"detail": permisos.SOLO_COORDINACION}, ruta


@then("la lista «profesores» de la 702 trae «Profesor Inventado Uno» y «Profesor Inventado Dos»")
def profesores_de_la_702(caso):
    secciones = {(s["periodo"], s["numero"]): s for s in cuerpo(caso)["secciones"]}
    assert sorted(secciones[("2026-1", "702")]["profesores"]) == [DOS, UNO]
    # cada sección sigue con sus propios nombres
    assert secciones[("2026-1", "701")]["profesores"] == [UNO]
    assert secciones[("2026-1", "703")]["profesores"] == [TRES]


@then("«secciones» trae también la 703")
def trae_la_703(caso):
    datos = cuerpo(caso)
    assert [(s["periodo"], s["numero"]) for s in datos["secciones"]] == [("2026-1", "701"), ("2026-1", "702"), ("2026-1", "703")]
    # la coordinación del curso de 2026-1 no recibe la 601 de 2025-1 ni otro curso
    assert {s["asignatura"] for s in datos["secciones"]} == {"999101"}


@then("la respuesta es 403 con el código SOLO_COORDINACION")
def respuesta_403(caso):
    assert caso["respuesta"].status_code == 403
    assert caso["respuesta"].json() == {"detail": permisos.SOLO_COORDINACION}
    # lo que no debe pasar: ni el 403 ni la capa de sesión entregan una sola sección
    assert caso["real"].status_code == 401 and "secciones" not in caso["real"].text
    assert "secciones" not in caso["respuesta"].text and "filas" not in caso["respuesta"].text
