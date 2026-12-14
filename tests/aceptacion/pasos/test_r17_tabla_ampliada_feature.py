"""Pasos de r17_tabla_ampliada.feature (BR-R17-08, cambio del 2026-12-06 y matriz del 2026-12-14, US-15 de la spec 001), con pytest-bdd.

El .feature manda. Cada «Entonces» se comprueba con el libro que descarga la ruta 7, sin dobles del sistema bajo prueba,
en el clúster desechable de tests/cluster_desechable.py y nunca en localhost:5432. Los Antecedentes arman la base de la
spec 008 con el plan de 5643 en 2026-1. Las cargas de la 701 (un PI, el 6.1) se suben por la ruta 5 con el export de
Química, y las de la 410 de 450002 (cinco o seis PI de los SO 4 y 5, o siete con el SO 1 agregado al catálogo de la base desechable) se suben como texto con el plan que el paso registra,
como en tests/test_api_cargas.py. Los estudiantes y sus niveles salen de una fórmula del paso, así que cada «Entonces»
compara el libro con lo que subió el escenario y no con lo que lee la base. La tabla es una matriz: el código en B una
sola vez y una columna «PI x.y» por PI, de la C en adelante.
"""

from __future__ import annotations

import io
import sys
from typing import Any

from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
A = sys.modules["api_de_prueba"]
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/001-mvp-carga-r17/aceptacion/r17_tabla_ampliada.feature"
HOJA = "Cursos de Carrera"
PIS_410 = {5: ("4.1", "4.2", "5.1", "5.2", "5.3"), 6: ("4.1", "4.2", "4.3", "5.1", "5.2", "5.3"),
           7: ("1.1", "4.1", "4.2", "4.3", "5.1", "5.2", "5.3")}
CSV_410 = "gc_SINTETICO_20262_450002_410_fullgc_2026-12-03.csv"
DETALLE_422 = "La sección supera las filas de la plantilla del R-17."


@scenario(FEATURE, "Un PI con muchos estudiantes da una fila por estudiante")
def test_un_pi_con_muchos_estudiantes_da_una_fila_por_estudiante() -> None:
    """BR-R17-08, con sus tres Ejemplos."""


@scenario(FEATURE, "Cinco PI con 40 estudiantes dan 40 filas y cinco columnas de PI")
def test_cinco_pi_con_40_estudiantes_dan_40_filas() -> None:
    """BR-R17-08."""


@scenario(FEATURE, "Seis PI con 40 estudiantes dan 40 filas y seis columnas de PI")
def test_seis_pi_con_40_estudiantes_dan_40_filas() -> None:
    """BR-R17-08, cambio del 2026-12-07."""


@scenario(FEATURE, "Más de seis PI siguen sin R-17")
def test_mas_de_seis_pi_siguen_sin_r17() -> None:
    """BR-R17-08, cambio del 2026-12-07."""


# Ayudas

def _hoja(ctx: Escenario) -> Any:
    if "hoja" not in ctx.extras:
        assert ctx.respuesta.status_code == 200, ctx.respuesta.text[:300]
        ctx.extras["hoja"] = load_workbook(io.BytesIO(ctx.respuesta.content))[HOJA]
    return ctx.extras["hoja"]


def _publicar(ctx: Escenario, quien: str, seccion: int, contenido: bytes, nombre: str) -> int:
    respuesta = A.subir(ctx.sesion(quien), seccion, contenido, nombre)
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    carga_id = int(respuesta.json()["carga_id"])
    ctx.declarada_antes_del_r17(carga_id)
    ctx.extras["carga"] = (quien, carga_id)
    return carga_id


# Dado

@given(parsers.re(r'la carga PUBLICADA inventada de la 701 con (?P<n>[0-9]+) estudiantes y su análisis declarado'))
def _carga_de_la_701(ctx: Escenario, n: str) -> None:
    niveles = tuple(1 + i % 4 for i in range(int(n)))
    contenido, nombre = ctx.export_de_quimica("701", niveles)
    _publicar(ctx, "docente701@example.invalid", ctx.seccion_de("701"), contenido, nombre)
    # export_de_quimica() numera los códigos desde 99100000 + 701 * 100 + 1.
    ctx.extras["pis"] = ("6.1",)
    ctx.extras["esperada"] = [(str(99170100 + i), nivel) for i, nivel in enumerate(niveles, start=1)]


@given(parsers.re(r'la carga PUBLICADA inventada de la 410 de 450002 con (?P<k>[567]) PI y (?P<n>[0-9]+) estudiantes '
                  r'y su análisis declarado'))
def _carga_de_la_410(ctx: Escenario, k: str, n: str) -> None:
    pis = PIS_410[int(k)]
    if int(k) == 7:
        # El catálogo da a 450002 los SO 4 y 5. El SO 1 se le suma solo en la base desechable de este escenario.
        ctx.api.dueno.execute(
            "INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id, instrumento_id) "
            "SELECT o.catalogo_version_id, o.asignatura_id, s.so_id, o.instrumento_id FROM abet.asignatura_so o "
            "JOIN abet.asignatura a ON a.asignatura_id = o.asignatura_id AND a.codigo = '450002' "
            "JOIN abet.so t ON t.so_id = o.so_id AND t.numero = 4 "
            "JOIN abet.so s ON s.catalogo_version_id = o.catalogo_version_id AND s.numero = 1 ON CONFLICT DO NOTHING")
    C.plan(ctx.api.dueno, "450002", pis)
    estudiantes = int(n)
    niveles = [tuple(1 + (i + j) % 4 for j in range(len(pis))) for i in range(estudiantes)]
    encabezado = ",".join(("Username", *(f"ABET SO{pi} [Total Pts: 4 Score]" for pi in pis)))
    filas = [",".join((str(99000101 + i), *map(str, niveles[i]))) for i in range(estudiantes)]
    _publicar(ctx, "docente410@example.invalid", ctx.seccion_de("410"), "\n".join((encabezado, *filas)).encode(), CSV_410)
    ctx.extras["pis"] = pis
    ctx.extras["esperada"] = [(str(99000101 + i), *niveles[i]) for i in range(estudiantes)]


# Cuando

@when("el profesor descarga el R-17 de esa carga")
def _descarga_el_r17(ctx: Escenario) -> None:
    quien, carga_id = ctx.extras["carga"]
    ctx.respuesta = ctx.sesion(quien).get(f"/api/cargas/{carga_id}/r17.xlsx")


# Entonces

@then("la descarga responde 200 con el libro")
def _responde_200(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text[:300]
    assert ctx.respuesta.headers["content-type"] == (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@then(parsers.re(r'Tabla26 y su filtro cubren (?P<rango>B[0-9]+:[C-H][0-9]+)'))
def _rango_de_la_tabla(ctx: Escenario, rango: str) -> None:
    tabla = _hoja(ctx).tables["Tabla26"]
    assert (tabla.ref, tabla.autoFilter.ref) == (rango, rango)
    assert list(_hoja(ctx).tables) == ["Tabla26"]


@then(parsers.re(r'los encabezados de Tabla26 son «CÓDIGO DEL ESTUDIANTE» y «PI (?P<pi>[0-9.]+)»'))
def _encabezados_de_la_701(ctx: Escenario, pi: str) -> None:
    hoja = _hoja(ctx)
    tabla = hoja.tables["Tabla26"]
    encabezado = int(tabla.ref.split(":")[0][1:])
    esperados = ["CÓDIGO DEL ESTUDIANTE", f"PI {pi}"]
    assert [hoja.cell(encabezado, columna).value for columna in (2, 3)] == esperados
    assert [columna.name for columna in tabla.tableColumns] == esperados
    _sin_so_ni_profesor(hoja)


@then(parsers.re(r'las filas (?P<desde>[0-9]+) a (?P<hasta>[0-9]+) traen en B el código y en C el nivel de cada '
                 r'estudiante, en el orden de la carga'))
def _tabla_de_la_701(ctx: Escenario, desde: str, hasta: str) -> None:
    hoja = _hoja(ctx)
    filas = range(int(desde), int(hasta) + 1)
    esperada = ctx.extras["esperada"]
    assert len(esperada) == len(filas)
    assert [(hoja[f"B{n}"].value, hoja[f"C{n}"].value) for n in filas] == esperada
    assert len({hoja[f"B{n}"].value for n in filas}) == len(filas)


@then(parsers.re(r'la tabla trae (?P<n>[0-9]+) filas, una por estudiante sin repetir el código, con el nivel de cada PI '
                 r'en su columna, en el orden de los PI y de la carga'))
def _tabla_de_la_410(ctx: Escenario, n: str) -> None:
    hoja = _hoja(ctx)
    esperada, pis = ctx.extras["esperada"], ctx.extras["pis"]
    primera = int(hoja.tables["Tabla26"].ref.split(":")[0][1:])
    assert [hoja.cell(primera, columna).value for columna in range(2, 3 + len(pis))] == [
        "CÓDIGO DEL ESTUDIANTE", *(f"PI {pi}" for pi in pis)]
    filas = range(primera + 1, primera + 1 + int(n))
    assert len(esperada) == len(filas) == int(n)
    leidas = [tuple(hoja.cell(f, columna).value for columna in range(2, 3 + len(pis))) for f in filas]
    assert leidas == esperada
    assert len({fila[0] for fila in leidas}) == len(leidas)
    _sin_so_ni_profesor(hoja)


def _sin_so_ni_profesor(hoja: Any) -> None:
    """La matriz no trae las columnas SO ni PROFESOR: ninguna celda de la hoja las nombra."""
    assert [celda.coordinate for fila in hoja.iter_rows() for celda in fila
            if str(celda.value).strip().upper() in ("SO", "PROFESOR")] == []


@then(parsers.re(r'la fila (?P<fila>[0-9]+) no tiene valores ni formato'))
def _fila_sin_nada(ctx: Escenario, fila: str) -> None:
    hoja = _hoja(ctx)
    assert all(hoja.cell(int(fila), columna).value is None and not hoja.cell(int(fila), columna).has_style
               for columna in range(1, 15))


@then("el libro se vuelve a abrir y a guardar sin error")
def _se_vuelve_a_abrir(ctx: Escenario) -> None:
    libro = load_workbook(io.BytesIO(ctx.respuesta.content))
    guardado = io.BytesIO()
    libro.save(guardado)
    otra_vez = load_workbook(io.BytesIO(guardado.getvalue()))
    assert otra_vez[HOJA].tables["Tabla26"].ref == libro[HOJA].tables["Tabla26"].ref
    assert otra_vez.sheetnames[-1] == "Constancia"


@then("la respuesta no trae ningún archivo adjunto")
def _sin_adjunto(ctx: Escenario) -> None:
    assert "content-disposition" not in ctx.respuesta.headers
    assert ctx.respuesta.json() == {"detail": DETALLE_422}
