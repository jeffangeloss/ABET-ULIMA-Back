"""Pasos de r17_tabla_ampliada.feature (BR-R17-08, cambio del 2026-12-06, US-15 de la spec 001), con pytest-bdd.

El .feature manda. Cada «Entonces» se comprueba con el libro que descarga la ruta 7, sin dobles del sistema bajo prueba,
en el clúster desechable de tests/cluster_desechable.py y nunca en localhost:5432. Los Antecedentes arman la base de la
spec 008 con el plan de 5643 en 2026-1. Las cargas de la 701 (un PI, el 6.1) se suben por la ruta 5 con el export de
Química, y las de la 410 de 450002 (cinco o seis PI de los SO 4 y 5, o siete con el SO 1 agregado al catálogo de la base desechable) se suben como texto con el plan que el paso registra,
como en tests/test_api_cargas.py. Los estudiantes y sus niveles salen de una fórmula del paso, así que cada «Entonces»
compara el libro con lo que subió el escenario y no con lo que lee la base.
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


@scenario(FEATURE, "Más de 142 mediciones amplían la tabla hacia abajo")
def test_mas_de_142_mediciones_amplian_la_tabla() -> None:
    """BR-R17-08, con sus dos Ejemplos."""


@scenario(FEATURE, "142 mediciones dejan la tabla en su rango original")
def test_142_mediciones_dejan_la_tabla_en_su_rango() -> None:
    """BR-R17-08."""


@scenario(FEATURE, "Cinco PI con 40 estudiantes llenan 200 filas con la tabla corrida por los bloques ampliados")
def test_cinco_pi_con_40_estudiantes_llenan_200_filas() -> None:
    """BR-R17-08."""


@scenario(FEATURE, "Seis PI con 40 estudiantes llenan 240 filas con la tabla corrida por los bloques ampliados")
def test_seis_pi_con_40_estudiantes_llenan_240_filas() -> None:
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


def _estilo(celda: Any) -> tuple[str, ...]:
    """Formato de una celda como texto, porque los estilos de openpyxl no se comparan entre sí con ==."""
    return tuple(repr(parte) for parte in (celda.number_format, celda.font, celda.fill, celda.border, celda.alignment,
                                           celda.protection))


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
    ctx.extras["esperada"] = [(6, "6.1", str(99170100 + i), nivel) for i, nivel in enumerate(niveles, start=1)]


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
    ctx.extras["esperada"] = [(int(pi[0]), pi, str(99000101 + i), niveles[i][j])
                              for j, pi in enumerate(pis) for i in range(estudiantes)]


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


@then(parsers.re(r'Tabla26 y su filtro cubren (?P<rango>B[0-9]+:F[0-9]+)'))
def _rango_de_la_tabla(ctx: Escenario, rango: str) -> None:
    tabla = _hoja(ctx).tables["Tabla26"]
    assert (tabla.ref, tabla.autoFilter.ref) == (rango, rango)


@then(parsers.re(r'las filas (?P<desde>[0-9]+) a (?P<hasta>[0-9]+) traen en B, C, E y F el SO (?P<so>[0-9]+), el PI '
                 r'(?P<pi>[0-9.]+), el código y el nivel de cada estudiante, en el orden de la carga'))
def _tabla_de_la_701(ctx: Escenario, desde: str, hasta: str, so: str, pi: str) -> None:
    hoja = _hoja(ctx)
    filas = range(int(desde), int(hasta) + 1)
    esperada = ctx.extras["esperada"]
    assert len(esperada) == len(filas)
    assert all(fila[:2] == (int(so), pi) for fila in esperada)
    leidas = [(hoja[f"B{n}"].value, hoja[f"C{n}"].value, hoja[f"E{n}"].value, hoja[f"F{n}"].value) for n in filas]
    assert leidas == esperada
    assert all(hoja[f"D{n}"].value is None for n in filas)


@then(parsers.re(r'la tabla trae (?P<n>[0-9]+) filas, (?P<por_pi>[0-9]+) por cada PI, en el orden de los PI y de la carga'))
def _tabla_de_la_410(ctx: Escenario, n: str, por_pi: str) -> None:
    hoja = _hoja(ctx)
    esperada = ctx.extras["esperada"]
    primera = hoja.tables["Tabla26"].ref.split(":")[0][1:]
    filas = range(int(primera) + 1, int(primera) + 1 + int(n))
    assert len(esperada) == len(filas) and len(esperada) == int(por_pi) * len(ctx.extras["pis"])
    leidas = [(hoja[f"B{f}"].value, hoja[f"C{f}"].value, hoja[f"E{f}"].value, hoja[f"F{f}"].value) for f in filas]
    assert leidas == esperada
    assert all(hoja[f"D{f}"].value is None for f in filas)


@then(parsers.re(r'las filas (?P<desde>[0-9]+) a (?P<hasta>[0-9]+) tienen el formato de la fila (?P<modelo>[0-9]+)'))
def _formato_de_las_filas_nuevas(ctx: Escenario, desde: str, hasta: str, modelo: str) -> None:
    hoja = _hoja(ctx)
    de_la_plantilla = [_estilo(hoja.cell(int(modelo), columna)) for columna in range(2, 7)]
    # La última fila de la plantilla no tiene borde inferior, y la anterior sí, así que copiar la equivocada se nota.
    anterior = [_estilo(hoja.cell(int(modelo) - 1, columna)) for columna in range(2, 7)]
    assert de_la_plantilla != anterior
    for fila in range(int(desde), int(hasta) + 1):
        assert [_estilo(hoja.cell(fila, columna)) for columna in range(2, 7)] == de_la_plantilla, fila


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
