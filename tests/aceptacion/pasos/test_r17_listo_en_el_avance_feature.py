"""Pasos de r17_listo_en_el_avance.feature, con pytest-bdd en español (US-111 de la spec 012, T020 y T021).

El .feature manda. La ruta 17 suma a cada sección el objeto r17 con listo y motivo, calculado por r17.disponibilidad()
(BR-R17-16 y BR-AVANCE-06), y cada «Entonces» se comprueba con la respuesta de la API y con la base desechable del
escenario, sin dobles del sistema bajo prueba, en el clúster desechable de tests/cluster_desechable.py y nunca en
localhost:5432.

- Los Antecedentes arman la siembra de Química en 2026-1 con el plan de 5643 (variante «quimica_plan» de conftest.py).
  Las cargas son las de publicar_seccion_de_quimica(), y la declaración, la de tests/cargas_de_prueba.declarar().
- El tope de PI de la plantilla se baja en la prueba con monkeypatch, como pide el vocabulario del .feature, para no
  armar un plan de siete PI. Desde BR-R17-08 (2026-12-06) las mediciones ya no cuentan, porque la tabla se amplía.
- El tercer escenario compara la ruta 17 con la ruta 7 y con la ruta 19, que llegó con T023 de la spec 012. Una respuesta
  distinta del 200 de la ruta 19 hace fallar el escenario, y ya no se omite la mitad del .zip.
- Desde la enmienda del 2026-12-15 cada entrada del .zip es «NNN/R017_….xlsx», con la sección en la raíz, y el
  número se lee del comienzo de la entrada.
"""

from __future__ import annotations

import io
import re
import sys
import zipfile
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import r17

Escenario = Any
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/012-zip-r17-coordinacion/aceptacion/r17_listo_en_el_avance.feature"
COORDINACION = "coordinador.quimica@example.invalid"
PERIODO = "2026-1"
RUTA_17 = f"/api/avance?periodo={PERIODO}"
RUTA_19 = f"/api/resumen-curso/r17.zip?periodo={PERIODO}&asignatura=5643"
# Claves cerradas de cada sección (BR-AVANCE-04) más el campo aditivo de BR-AVANCE-06.
CLAVES_DE_SECCION = {"seccion_id", "asignatura", "numero", "etapa", "carga_id", "r17"}
NIVELES = (1, 2, 4, 3)


@scenario(FEATURE, "Cada sección trae listo y motivo")
def test_cada_seccion_trae_listo_y_motivo() -> None:
    """T021, BR-AVANCE-06."""


@scenario(FEATURE, "Una carga que no cabe en la plantilla trae SUPERA_PLANTILLA")
def test_una_carga_que_no_cabe_trae_supera_plantilla() -> None:
    """T020 y T021, BR-R17-16."""


@scenario(FEATURE, "La ruta 17, la ruta 7 y la ruta 19 coinciden")
def test_la_ruta_17_la_ruta_7_y_la_ruta_19_coinciden() -> None:
    """T020, T021 y T023, con la ruta 7 y la ruta 19."""


@scenario(FEATURE, "La comprobación no arma libros ni suma datos de personas")
def test_la_comprobacion_no_arma_libros_ni_suma_datos_de_personas() -> None:
    """T021, BR-AVANCE-06."""


# Ayudas

def _publicar(ctx: Escenario, numero: str, *, declarada: bool, niveles: tuple[int, int, int, int] = NIVELES,
              estado: str = "PUBLICADA") -> int:
    carga = ctx.publicar_seccion_de_quimica(numero, niveles, estado=estado)
    if declarada:
        C.declarar(ctx.api.dueno, carga)
    ctx.extras.setdefault("declaradas", {})[numero] = declarada
    return carga


def _cuerpo(ctx: Escenario) -> dict[str, Any]:
    assert ctx.respuesta is not None, "el escenario todavía no pidió nada"
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["cache-control"] == "no-store"
    return ctx.respuesta.json()


def _seccion(ctx: Escenario, numero: str) -> dict[str, Any]:
    secciones = [s for s in _cuerpo(ctx)["secciones"] if s["asignatura"]["codigo"] == "5643" and s["numero"] == numero]
    assert len(secciones) == 1, f"la respuesta no trae una sola sección {numero} de 5643"
    return secciones[0]


def _pide_el_avance(ctx: Escenario) -> None:
    ctx.extras["con_sesion"] = COORDINACION
    ctx.respuesta = ctx.sesion(COORDINACION).get(RUTA_17)


# Dado

@given("una base desechable con la siembra de Química de 2026-1")
def _base_de_quimica(ctx: Escenario) -> None:
    ctx.crear_base("quimica_plan")
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"
    assert [fila[0] for fila in ctx.filas(
        "SELECT s.numero FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe"
        " ON pe.periodo_id = s.periodo_id WHERE a.codigo = '5643' AND pe.codigo = %s ORDER BY s.numero",
        PERIODO)] == ["701", "702", "703", "704"]
    assert ctx.cuenta("carga") == 0, "la siembra de Química no trae cargas"


@given("la 701 de 5643 en 2026-1 con su R-17 listo")
def _701_lista(ctx: Escenario) -> None:
    _publicar(ctx, "701", declarada=True)


@given("la 702 con carga PUBLICADA y sin declaración vigente")
def _702_sin_declaracion(ctx: Escenario) -> None:
    _publicar(ctx, "702", declarada=False)
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", ctx.extras["cargas"]["702"]) == 0


@given("la 703 con una carga RECHAZADA y ninguna PUBLICADA")
def _703_rechazada(ctx: Escenario) -> None:
    _publicar(ctx, "703", declarada=False, estado="RECHAZADA")
    assert ctx.filas("SELECT estado FROM abet.carga WHERE seccion_id = %s", ctx.seccion_de("703")) == [("RECHAZADA",)]


@given("la 704 sin carga")
def _704_sin_carga(ctx: Escenario) -> None:
    assert ctx.cuenta("carga", "seccion_id = %s", ctx.seccion_de("704")) == 0


@given("la 701 de 5643 en 2026-1 con una carga PUBLICADA y declarada que supera la plantilla")
def _701_supera_la_plantilla(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    carga = _publicar(ctx, "701", declarada=True)
    medicion = ctx.cuenta("medicion", "carga_id = %s", carga)
    assert medicion == sum(NIVELES) == 10
    # Con el tope de PI de la plantilla la carga cabe, y con el tope bajado a menos PI de los que mide ya no.
    pis = ctx.cuenta("carga_columna", "carga_id = %s", carga)
    ctx.extras["tope_de_pi"] = r17.TOPE_DE_PI
    assert 1 <= pis <= r17.TOPE_DE_PI
    monkeypatch.setattr(r17, "TOPE_DE_PI", pis - 1)


@given("la 701 de 5643 en 2026-1 con su R-17 listo, la 702 sin declaración vigente y la 704 sin carga")
def _701_lista_702_sin_declaracion_704_sin_carga(ctx: Escenario) -> None:
    _publicar(ctx, "701", declarada=True)
    _publicar(ctx, "702", declarada=False)
    _704_sin_carga(ctx)
    assert ctx.cuenta("carga", "seccion_id = %s", ctx.seccion_de("703")) == 0


# Cuando

@when(parsers.re(r'(?P<correo>[^ ]+) pide GET /api/avance\?periodo=2026-1'))
def _pide_la_ruta_17(ctx: Escenario, correo: str) -> None:
    assert correo == COORDINACION
    _pide_el_avance(ctx)


@when(parsers.re(r'(?P<correo>[^ ]+) pide el avance de 2026-1'))
def _pide_el_avance_de(ctx: Escenario, correo: str) -> None:
    assert correo == COORDINACION
    _pide_el_avance(ctx)


@when("coordinador.quimica@example.invalid pide el avance, el R-17 de cada carga PUBLICADA y el .zip de 5643 en 2026-1")
def _pide_las_tres_rutas(ctx: Escenario) -> None:
    _pide_el_avance(ctx)
    sesion = ctx.sesion(COORDINACION)
    ctx.extras["ruta_17"] = ctx.respuesta
    ctx.extras["ruta_7"] = {
        numero: sesion.get(f"/api/cargas/{carga}/r17.xlsx") for numero, carga in sorted(ctx.extras["cargas"].items())}
    ctx.extras["ruta_19"] = sesion.get(RUTA_19)


# Entonces

def _con_lo_descargado(ctx: Escenario, numero: str, r17_base: dict[str, Any]) -> dict[str, Any]:
    """El r17 esperado de una sección: las tres claves de siempre más, desde la spec 025, declarada (leída de la base con su propia consulta,
    sin pasar por el código que se prueba) y descargado, que aquí es falso porque ningún escenario de este archivo descarga nada."""
    carga = ctx.extras["cargas"].get(numero)
    declarada = carga is not None and ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", carga) > 0
    return {**r17_base, "declarada": declarada, "descargado": False}


@then(parsers.re(r'la (?P<numero>70[1-4]) trae r17 con listo (?P<listo>verdadero|falso) y motivo (?P<motivo>[A-Z_]+|null)'))
def _trae_r17(ctx: Escenario, numero: str, listo: str, motivo: str) -> None:
    seccion = _seccion(ctx, numero)
    assert seccion["r17"] == _con_lo_descargado(ctx, numero, {
        "listo": listo == "verdadero", "motivo": None if motivo == "null" else motivo,
        "provisional": True if listo == "verdadero" else None})
    # Un motivo conocido nunca llega con listo verdadero, y listo falso nunca llega sin motivo.
    assert seccion["r17"]["motivo"] in {None, *r17.RAZONES}
    # Las demás secciones no cambian con la del ejemplo.
    assert len(_cuerpo(ctx)["secciones"]) == 4


@then("la 701 trae r17 con listo falso y motivo SUPERA_PLANTILLA")
def _701_supera(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    assert _seccion(ctx, "701")["r17"] == _con_lo_descargado(
        ctx, "701", {"listo": False, "motivo": "SUPERA_PLANTILLA", "provisional": None})
    # La ruta 7 dice lo mismo, con el 422 de siempre.
    carga = ctx.extras["cargas"]["701"]
    respuesta = ctx.sesion(COORDINACION).get(f"/api/cargas/{carga}/r17.xlsx")
    assert (respuesta.status_code, respuesta.json()) == (422, {"detail": r17.SeccionSuperaPlantilla.mensaje})
    # Con el tope de PI de la plantilla la misma carga está lista, así que el motivo salía del tope y de nada más.
    monkeypatch.setattr(r17, "TOPE_DE_PI", ctx.extras["tope_de_pi"])
    _pide_el_avance(ctx)
    assert _seccion(ctx, "701")["r17"] == _con_lo_descargado(ctx, "701", {"listo": True, "motivo": None, "provisional": True})


@then("las secciones con listo verdadero son exactamente las del .zip")
def _las_del_zip(ctx: Escenario) -> None:
    respuesta = ctx.extras["ruta_17"]
    listas = {s["numero"] for s in respuesta.json()["secciones"] if s["r17"]["listo"]}
    assert listas == {"701"}, listas
    zip_ = ctx.extras["ruta_19"]
    assert zip_.status_code == 200, zip_.text
    entradas = zipfile.ZipFile(io.BytesIO(zip_.content)).namelist()
    del_zip = {m["numero"] for m in (re.match(r"(?P<numero>[0-9]+)/R017_", e) for e in entradas) if m}
    assert del_zip == listas, (del_zip, listas)


@then("cada sección con listo falso y una carga PUBLICADA recibe de la ruta 7 el 409 o el 422 de su motivo")
def _la_ruta_7_dice_lo_mismo(ctx: Escenario) -> None:
    secciones = {s["numero"]: s for s in ctx.extras["ruta_17"].json()["secciones"]}
    publicadas = ctx.extras["ruta_7"]
    assert set(publicadas) == {"701", "702"}
    comprobadas = 0
    for numero, respuesta in publicadas.items():
        disponible = secciones[numero]["r17"]
        if disponible["listo"]:
            assert respuesta.status_code == 200, (numero, respuesta.text)
            continue
        razon = r17.RAZONES[disponible["motivo"]]
        assert (respuesta.status_code, respuesta.json()) == (razon.codigo_http, {"detail": razon.mensaje}), numero
        comprobadas += 1
    assert comprobadas == 1, "la 702 es la única con listo falso y una carga PUBLICADA"
    assert secciones["702"]["r17"] == _con_lo_descargado(
        ctx, "702", {"listo": False, "motivo": "DECLARACION_PENDIENTE", "provisional": None})


@then("la ruta no carga la plantilla del R-17 ni escribe ningún archivo")
def _sin_libros(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    from openpyxl import Workbook

    def prohibido(*_: Any, **__: Any) -> None:
        raise AssertionError("la ruta 17 no arma libros, no abre la plantilla ni escribe archivos")

    for nombre in ("_libro", "load_workbook", "Workbook"):
        monkeypatch.setattr(r17, nombre, prohibido)
    monkeypatch.setattr(Workbook, "save", prohibido)
    monkeypatch.setattr(r17, "PLANTILLA", tmp_path / "no_existe.xlsx")
    antes = ctx.conteos()
    _pide_el_avance(ctx)
    assert _seccion(ctx, "701")["r17"] == _con_lo_descargado(ctx, "701", {"listo": True, "motivo": None, "provisional": True})
    assert ctx.conteos() == antes, "la lectura escribió en la base"
    assert list(tmp_path.iterdir()) == []


@then("cada sección trae solo las claves de BR-AVANCE-04 más r17, y r17 trae solo listo, motivo, provisional, declarada y descargado")
def _claves_cerradas(ctx: Escenario) -> None:
    secciones = _cuerpo(ctx)["secciones"]
    assert len(secciones) == 4
    for seccion in secciones:
        # Spec 024 (BR-AVANCE-07, FR-252) suma `so` y la spec 027 (AD-465) suma `trabajos` a las de BR-AVANCE-04 y r17.
        assert set(seccion) == CLAVES_DE_SECCION | {"so", "trabajos"}, sorted(seccion)
        # Spec 025 (FR-304 y FR-351) suma declarada y descargado al final de r17.
        assert list(seccion["r17"]) == ["listo", "motivo", "provisional", "declarada", "descargado"]
        assert isinstance(seccion["r17"]["listo"], bool)
    assert set(_cuerpo(ctx)) == {"periodo", "conteo", "secciones"}


@then("la respuesta no trae porcentajes, niveles, correos, nombres de personas ni números de ocho cifras")
def _sin_datos_de_personas(ctx: Escenario) -> None:
    _cuerpo(ctx)
    assert ctx.cuenta("medicion") > 0, "la base no tiene mediciones, así que la prueba no revisaría nada"
    texto = ctx.respuesta.text
    assert not re.search(r"(?<![0-9])[0-9]{8}(?![0-9])", texto), "la respuesta trae un número de ocho cifras"
    for prohibido in ("pct", "porcentaje", "nivel", "logro", "@", "hash", "clave", "estudiante", "nombre_archivo",
                      "subida_por", "profesores", "docente", "profesor inventado", "correo", "n_total", "declaracion"):
        assert prohibido not in texto.lower(), f"la respuesta trae «{prohibido}»"
