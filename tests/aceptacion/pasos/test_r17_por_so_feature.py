"""Pasos de r17_por_so.feature (US-312 de la spec 024, T521 y T534), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta 7 (GET /api/cargas/{id}/r17.xlsx?so=N), con el libro
que entrega, abierto con openpyxl, o con una consulta a la base desechable del escenario, y los esperados están escritos a mano desde
el .feature, nunca calculados con abet_carga/r17.py. El mundo es el de tests/cargas_de_prueba.mundo_450010_024() (450010 con las
secciones 410 y 412 de docente.varias@example.invalid, cifras de CIFRAS_450010_024 y la declaración de TEXTOS_410_024) sobre la
base «varias» del conftest, que trae los datos inventados de db/datos/varias_secciones_2026_2_inventado.sql, y el de
mundo_999001_024() para el nombre del R-17 definitivo. Todo corre en el clúster desechable de tests/cluster_desechable.py y nunca en
localhost:5432. Un paso que repite uno del conftest lo reemplaza solo para este módulo.

Dos precisiones de lo que el .feature dice con otras palabras. El rótulo de las columnas de la matriz sale de una corrida real del
libro, y la celda M24:M26 del R-17 con so es un agregado de todos los PI del libro, así que se compara con su valor escrito a mano y
no celda por celda contra el R-17 sin so (corrección del 2026-12-15 en el .feature).
"""

from __future__ import annotations

import io
import re
import sys
from typing import Any

import openpyxl
import pytest
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import r17

Escenario = Any
C = sys.modules["cargas_de_prueba"]
FEATURE = "specs/024-entregables-por-so/aceptacion/r17_por_so.feature"
HOJA = "Cursos de Carrera"
DOCENTE = "docente.varias@example.invalid"
COORD_450010 = "coord.450010@example.invalid"
ASIGNATURA_DE = {"410": "450010", "412": "450010", "901": "999001"}
LINEA_DE_CONSTANCIA = "Este R-17 muestra solo los PI del SO {so}. La constancia describe la carga completa."
# Códigos de la ruta 7 por motivo, escritos a mano desde el vocabulario de BR-R17-16 (409 y 422).
CODIGO_DEL_MOTIVO = {"DECLARACION_PENDIENTE": 409, "SUPERA_PLANTILLA": 422}


@scenario(FEATURE, "El R-17 del SO 2 trae solo 2.1 y 2.2 con las cifras del R-17 completo")
def test_el_r17_del_so_2_trae_solo_2_1_y_2_2_con_las_cifras_del_r17_completo() -> None:
    """US-312, FR-233."""


@scenario(FEATURE, "El R-17 del SO 5 trae solo 5.1 y oculta las filas sobrantes del bloque I")
def test_el_r17_del_so_5_trae_solo_5_1_y_oculta_las_filas_sobrantes_del_bloque_i() -> None:
    """US-312, FR-233."""


@scenario(FEATURE, "Los recuadros A y B nombran solo los PI del SO")
def test_los_recuadros_a_y_b_nombran_solo_los_pi_del_so() -> None:
    """US-312, FR-233, una vez por fila de Ejemplos."""


@scenario(FEATURE, "Un estudiante sin mediciones del SO no suma una fila vacía a la matriz")
def test_un_estudiante_sin_mediciones_del_so_no_suma_una_fila_vacia_a_la_matriz() -> None:
    """US-312, FR-233."""


@scenario(FEATURE, "La Constancia del R-17 de un SO describe la carga completa y lo dice en su primera línea")
def test_la_constancia_del_r17_de_un_so_describe_la_carga_completa_y_lo_dice_en_su_primera_linea() -> None:
    """US-312, FR-234."""


@scenario(FEATURE, "El nombre del R-17 provisional lleva _SO{n} antes de _PROVISIONAL")
def test_el_nombre_del_r17_provisional_lleva_so_n_antes_de_provisional() -> None:
    """US-312, FR-235, una vez por fila de Ejemplos."""


@scenario(FEATURE, "El nombre del R-17 definitivo lleva _SO{n} y no lleva _PROVISIONAL")
def test_el_nombre_del_r17_definitivo_lleva_so_n_y_no_lleva_provisional() -> None:
    """US-312, FR-235, una vez por fila de Ejemplos."""


@scenario(FEATURE, "La disponibilidad del R-17 no cambia con so")
def test_la_disponibilidad_del_r17_no_cambia_con_so() -> None:
    """US-312, FR-232, una vez por fila de Ejemplos."""


# Ayudas

def _base_de_450010(ctx: Escenario, **opciones: Any) -> dict[str, Any]:
    """La base «varias» y el mundo de 450010 de la 024, o el que ya armó un paso anterior del escenario."""
    if "mundo" not in ctx.extras:
        ctx.crear_base("varias")
        ctx.extras["mundo"] = C.mundo_450010_024(ctx.api.dueno, **opciones)
    return ctx.extras["mundo"]


def _carga(ctx: Escenario, seccion: str) -> int:
    """La carga PUBLICADA de la sección, leída de la base y no del mundo."""
    return int(ctx.uno(
        "SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.asignatura a USING (asignatura_id)"
        " JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id WHERE a.codigo = %s AND s.numero = %s AND pe.codigo = '2026-2'"
        " AND c.estado = 'PUBLICADA'", ASIGNATURA_DE[seccion], seccion))


def _pedir(ctx: Escenario, correo: str, seccion: str, so: str | None) -> Any:
    ruta = f"/api/cargas/{_carga(ctx, seccion)}/r17.xlsx" + ("" if so is None else f"?so={so}")
    return ctx.sesion(correo).get(ruta)


def _guardar(ctx: Escenario, so: str | None, respuesta: Any) -> Any:
    ctx.extras.setdefault("respuestas", {})[so] = respuesta
    return respuesta


def _respuesta(ctx: Escenario, so: str | None) -> Any:
    return ctx.extras["respuestas"][so]


def _libro(ctx: Escenario, so: str | None) -> openpyxl.Workbook:
    respuesta = _respuesta(ctx, so)
    assert respuesta.status_code == 200, respuesta.text
    return openpyxl.load_workbook(io.BytesIO(respuesta.content))


def _hoja(ctx: Escenario, so: str | None, nombre: str = HOJA) -> Any:
    return _libro(ctx, so)[nombre]


def _sin_so(ctx: Escenario, correo: str = DOCENTE, seccion: str = "410") -> None:
    """El R-17 de la misma carga sin el parámetro, con el que los escenarios comparan celdas."""
    if None not in ctx.extras.get("respuestas", {}):
        _guardar(ctx, None, _pedir(ctx, correo, seccion, None))


def _celdas(hoja: Any, rango: str) -> list[list[Any]]:
    return [[celda.value for celda in fila] for fila in hoja[rango]]


def _texto_de(hoja: Any) -> str:
    return "\n".join(str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None)


def _encabezado_de_la_matriz(hoja: Any) -> int:
    """Fila del encabezado de la matriz de estudiantes, la que trae «CÓDIGO DEL ESTUDIANTE» en la columna B."""
    filas = [c.row for c in hoja["B"] if c.value == "CÓDIGO DEL ESTUDIANTE"]
    assert len(filas) == 1, "el libro no trae una sola matriz de estudiantes"
    return filas[0]


def _rotulos_de_la_matriz(hoja: Any) -> list[Any]:
    fila = _encabezado_de_la_matriz(hoja)
    return [hoja.cell(fila, columna).value for columna in range(3, hoja.max_column + 1) if hoja.cell(fila, columna).value is not None]


def _estudiantes_de_la_matriz(hoja: Any) -> list[str]:
    fila = _encabezado_de_la_matriz(hoja)
    codigos = [hoja.cell(f, 2).value for f in range(fila + 1, fila + 14)]
    return [str(c) for c in codigos if c is not None and re.fullmatch(r"99[0-9]{6}", str(c))]


def _pis(texto: str) -> list[str]:
    return re.findall(r"[0-9]\.[0-9]", texto)


# Dado

@given("la 410 de 450010 en 2026-2 con su R-17 listo")
def _410_lista(ctx: Escenario) -> None:
    mundo = _base_de_450010(ctx)
    assert sorted(mundo["carga"]) == [410, 412]
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", _carga(ctx, "410")) == "PUBLICADA"
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", _carga(ctx, "410")) == 1
    # Las cifras del .feature: 10 estudiantes calificados en cada PI de la 410.
    assert ctx.uno("SELECT count(DISTINCT estudiante_id) FROM abet.medicion WHERE carga_id = %s", _carga(ctx, "410")) == 10


@given("la 410 y la 412 de 450010 en 2026-2 con su R-17 listo")
def _410_y_412_listas(ctx: Escenario) -> None:
    _410_lista(ctx)
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", _carga(ctx, "412")) == 1


@given("la 410 de 450010 en 2026-2 con su R-17 listo y el estudiante 99000010 con mediciones solo del PI 5.1")
def _410_lista_con_un_estudiante_solo_del_5_1(ctx: Escenario) -> None:
    _base_de_450010(ctx, solo_5_1=("99000010",))
    pis = ctx.filas(
        "SELECT DISTINCT p.codigo FROM abet.medicion m JOIN abet.pi p USING (pi_id) JOIN abet.estudiante e USING (estudiante_id)"
        " WHERE m.carga_id = %s AND e.codigo = '99000010' ORDER BY 1", _carga(ctx, "410"))
    assert pis == [("5.1",)]
    assert ctx.uno("SELECT count(DISTINCT estudiante_id) FROM abet.medicion WHERE carga_id = %s", _carga(ctx, "410")) == 10


@given("la 410 de 450010 en 2026-2 con una carga PUBLICADA y sin declaración vigente")
def _410_sin_declaracion(ctx: Escenario) -> None:
    _base_de_450010(ctx, declarar_r17=False)
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", _carga(ctx, "410")) == "PUBLICADA"
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", _carga(ctx, "410")) == 0


@given("la 410 de 450010 en 2026-2 con su R-17 listo y el tope de PI bajado a 2 en la prueba")
def _410_con_el_tope_bajado(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    _410_lista(ctx)
    pis = ctx.cuenta("carga_columna", "carga_id = %s", _carga(ctx, "410"))
    assert pis == 3 and r17.TOPE_DE_PI >= 3, "la carga de 3 PI debe caber en la plantilla antes de bajar el tope"
    monkeypatch.setattr(r17, "TOPE_DE_PI", 2)


@given(parsers.re(r'la 410 declara en su R-17 para el PI (?P<pi>[0-9]\.[0-9]) la causa "(?P<causa>[^"]+)" y la acción "(?P<accion>[^"]+)"'))
def _410_declara(ctx: Escenario, pi: str, causa: str, accion: str) -> None:
    """La declaración vigente de la 410 ya la dejó el mundo. El paso la lee de la base y exige que diga lo mismo que el .feature."""
    declarado = ctx.filas(
        "SELECT d.causa, d.accion FROM abet.mejora_declaracion_pi d JOIN abet.pi p USING (pi_id) WHERE d.carga_id = %s AND p.codigo = %s"
        " AND d.declaracion_id = (SELECT max(declaracion_id) FROM abet.mejora_declaracion WHERE carga_id = %s)",
        _carga(ctx, "410"), pi, _carga(ctx, "410"))
    assert declarado == [(causa, accion)], declarado
    ctx.extras.setdefault("declarado", {})[pi] = (causa, accion)


@given("que 999001 mide los PI 4.1, 4.2, 5.1 y 5.2 en 2026-2")
def _999001_mide(ctx: Escenario) -> None:
    ctx.crear_base("varias")
    ctx.extras["mundo"] = C.mundo_999001_024(ctx.api.dueno)
    assert ctx.filas(
        "SELECT p.codigo FROM abet.carga_columna cc JOIN abet.pi p ON p.pi_id = cc.pi_id JOIN abet.carga c ON c.carga_id = cc.carga_id"
        " JOIN abet.seccion s ON s.seccion_id = c.seccion_id JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id"
        " WHERE a.codigo = '999001' AND s.numero = '901' ORDER BY p.so_numero, p.numero") == [("4.1",), ("4.2",), ("5.1",), ("5.2",)]


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2")
def _tres_completas(ctx: Escenario) -> None:
    for numero in ("901", "902", "903"):
        carga = int(ctx.uno(
            "SELECT c.carga_id FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.asignatura a USING (asignatura_id)"
            " WHERE a.codigo = '999001' AND s.numero = %s AND c.estado = 'PUBLICADA'", numero))
        assert ctx.cuenta("mejora_declaracion", "carga_id = %s", carga) == 1, numero


# Cuando

@when(parsers.re(r"(?P<correo>[a-z0-9.]+@example\.invalid) pide GET /api/cargas/\{carga de la (?P<seccion>[0-9]{3})\}/r17\.xlsx\?so=(?P<so>[0-9]+)"))
def _pide_con_so(ctx: Escenario, correo: str, seccion: str, so: str) -> None:
    ctx.extras["so_ultimo"] = so
    _guardar(ctx, so, _pedir(ctx, correo, seccion, so))
    ctx.respuesta = _respuesta(ctx, so)


@when("docente.varias@example.invalid pide el R-17 de la carga de la 410 con so=2, con so=5 y sin so")
def _pide_tres(ctx: Escenario) -> None:
    for so in ("2", "5", None):
        _guardar(ctx, so, _pedir(ctx, DOCENTE, "410", so))


@when("docente.varias@example.invalid pide el R-17 de la carga de la 410 con so=2 y sin so")
def _pide_dos(ctx: Escenario) -> None:
    for so in ("2", None):
        _guardar(ctx, so, _pedir(ctx, DOCENTE, "410", so))


@when("docente.varias@example.invalid pide la ruta 7 de la carga de la 410 sin so y con so=2")
def _pide_la_ruta_7_sin_so_y_con_so(ctx: Escenario) -> None:
    for so in (None, "2"):
        _guardar(ctx, so, _pedir(ctx, DOCENTE, "410", so))


@when("coord.450010@example.invalid pide GET /api/avance?periodo=2026-2")
def _pide_el_avance(ctx: Escenario) -> None:
    """La cuenta de coordinación de 450010 es inventada, de example.invalid, y nace aquí con el alcance solo de ese curso."""
    C.cuenta_coordinador(ctx.api.dueno, COORD_450010, asignatura="450010")
    ctx.respuesta = ctx.sesion(COORD_450010).get("/api/avance?periodo=2026-2")


# Entonces: el nombre

@then(parsers.re(r"la respuesta es 200 y su nombre es «(?P<nombre>[^»]+)»"))
def _respuesta_200_con_nombre(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-disposition"] == f'attachment; filename="{nombre}"'


@then(parsers.re(r"la cabecera Content-Disposition trae attachment y el nombre (?P<nombre>\S+)"))
def _cabecera(ctx: Escenario, nombre: str) -> None:
    cabecera = ctx.respuesta.headers["content-disposition"]
    assert cabecera.startswith("attachment;") and f'filename="{nombre}"' in cabecera, cabecera


# Entonces: el libro del SO 2 y del SO 5

@then(parsers.re(r"B15 de «Cursos de Carrera» dice «(?P<texto>[^»]+)»"))
def _b15(ctx: Escenario, texto: str) -> None:
    assert _hoja(ctx, _so_de(texto))["B15"].value == texto


def _so_de(texto: str) -> str:
    return re.fullmatch(r"Student Outcome \(SO\) ([0-9]+)", texto)[1]


@then("las celdas B17 y B18 de «Cursos de Carrera» dicen 2.1 y 2.2, y las celdas B24 y B25 dicen 2.1 y 2.2")
def _b17_b18_b24_b25(ctx: Escenario) -> None:
    hoja = _hoja(ctx, "2")
    assert [hoja[c].value for c in ("B17", "B18", "B24", "B25")] == ["2.1", "2.2", "2.1", "2.2"]


@then("la fila 19 de «Cursos de Carrera» queda oculta y las filas 17 y 18 se ven")
def _fila_19_oculta(ctx: Escenario) -> None:
    hoja = _hoja(ctx, "2")
    assert hoja.row_dimensions[19].hidden is True
    assert hoja.row_dimensions[17].hidden is not True and hoja.row_dimensions[18].hidden is not True


@then(parsers.re(r"E24 y E25 de «Cursos de Carrera» guardan 0\.8 y 0\.6 con formato «0\.0%»"))
def _e24_e25(ctx: Escenario) -> None:
    hoja = _hoja(ctx, "2")
    assert (hoja["E24"].value, hoja["E25"].value) == (0.8, 0.6)
    assert hoja["E24"].number_format == hoja["E25"].number_format == "0.0%"


@then("la matriz de estudiantes trae las columnas «PI 2.1» y «PI 2.2», y no trae la columna «PI 5.1»")
def _matriz_del_so_2(ctx: Escenario) -> None:
    rotulos = _rotulos_de_la_matriz(_hoja(ctx, "2"))
    assert rotulos == ["PI 2.1", "PI 2.2"], rotulos


@then("los bloques I y II y las frecuencias de los PI 2.1 y 2.2 son iguales celda por celda a los del R-17 sin so de la misma carga")
def _iguales_al_completo(ctx: Escenario) -> None:
    _sin_so(ctx)
    hoja, completo = _hoja(ctx, "2"), _hoja(ctx, None)
    # El SO 2 son los PI 2.1 y 2.2: filas 17, 18, 24 y 25 de los bloques I y II y 29 y 30 de las frecuencias.
    for fila in (17, 18, 24, 25):
        assert _celdas(hoja, f"B{fila}:L{fila}") == _celdas(completo, f"B{fila}:L{fila}"), fila
        assert _celdas(hoja, f"N{fila}:Q{fila}") == _celdas(completo, f"N{fila}:Q{fila}"), fila
    for fila in (29, 30):
        assert _celdas(hoja, f"K{fila}:Q{fila}") == _celdas(completo, f"K{fila}:Q{fila}"), fila
    # M24:M26 es un agregado de todos los PI del libro y se recalcula, con los valores escritos a mano desde las cifras del .feature:
    # con so=2 son 2.1 y 2.2 (2 + 4 bajos, 8 + 6 altos, 14 de 20) y sin so son 6 bajos, 21 altos y 0,7 con los tres PI (9, 21).
    assert [hoja[f"M{fila}"].value for fila in (24, 25, 26)] == [6, 14, 0.7]
    assert [completo[f"M{fila}"].value for fila in (24, 25, 26)] == [9, 21, 0.7]


@then("B17 y B24 de «Cursos de Carrera» dicen 5.1, y las filas 18 y 19 quedan ocultas")
def _b17_b24_del_5_1(ctx: Escenario) -> None:
    hoja = _hoja(ctx, "5")
    assert (hoja["B17"].value, hoja["B24"].value) == ("5.1", "5.1")
    assert hoja.row_dimensions[18].hidden is True and hoja.row_dimensions[19].hidden is True
    assert hoja.row_dimensions[17].hidden is not True


@then(parsers.re(r"E24 de «Cursos de Carrera» guarda 0\.7 con formato «0\.0%»"))
def _e24_del_5_1(ctx: Escenario) -> None:
    hoja = _hoja(ctx, "5")
    assert hoja["E24"].value == 0.7 and hoja["E24"].number_format == "0.0%"


@then("B25 y B26 de «Cursos de Carrera» están vacías y las filas 25 y 26 se ven, porque las del bloque II no se ocultan")
def _b25_b26_vacias(ctx: Escenario) -> None:
    hoja = _hoja(ctx, "5")
    assert hoja["B25"].value is None and hoja["B26"].value is None
    assert hoja.row_dimensions[25].hidden is not True and hoja.row_dimensions[26].hidden is not True


@then("K29 a Q29 de las frecuencias son iguales a K31 a Q31 del R-17 sin so, que son las de 5.1")
def _frecuencias_del_5_1(ctx: Escenario) -> None:
    _sin_so(ctx)
    hoja, completo = _hoja(ctx, "5"), _hoja(ctx, None)
    assert _celdas(completo, "B31:B31") == [["5.1"]] or completo["B19"].value == "5.1"
    esperado = _celdas(completo, "K31:Q31")
    assert any(v is not None for v in esperado[0]), "la fila de frecuencias de 5.1 del R-17 completo no puede estar vacía"
    assert _celdas(hoja, "K29:Q29") == esperado


@then("la matriz de estudiantes trae la columna «PI 5.1» y no trae «PI 2.1» ni «PI 2.2»")
def _matriz_del_so_5(ctx: Escenario) -> None:
    assert _rotulos_de_la_matriz(_hoja(ctx, "5")) == ["PI 5.1"]


# Entonces: los recuadros A y B

def _recuadros(ctx: Escenario) -> tuple[str, str]:
    hoja = _hoja(ctx, ctx.extras["so_ultimo"])
    return str(hoja["B29"].value), str(hoja["B34"].value)


@then(parsers.re(r"el recuadro A de «Cursos de Carrera» trae los bloques de los PI (?P<presentes>[0-9. y]+) con su causa"))
def _recuadro_a(ctx: Escenario, presentes: str) -> None:
    a, _ = _recuadros(ctx)
    for pi in _pis(presentes):
        causa, _accion = ctx.extras["declarado"][pi]
        assert f"PI {pi}: " in a and causa in a, (pi, a)


@then(parsers.re(r"el recuadro B de «Cursos de Carrera» trae los bloques de los PI (?P<presentes>[0-9. y]+) con su acción"))
def _recuadro_b(ctx: Escenario, presentes: str) -> None:
    _, b = _recuadros(ctx)
    for pi in _pis(presentes):
        _causa, accion = ctx.extras["declarado"][pi]
        assert f"PI {pi}: " in b and accion in b, (pi, b)


@then(parsers.re(r"ningún recuadro trae el texto «PI (?P<ausente>[0-9]\.[0-9])» ni la causa o la acción de ese PI"))
def _ningun_recuadro(ctx: Escenario, ausente: str) -> None:
    causa, accion = ctx.extras["declarado"][ausente]
    for recuadro in _recuadros(ctx):
        assert f"PI {ausente}" not in recuadro and causa not in recuadro and accion not in recuadro, recuadro


# Entonces: la matriz de estudiantes

@then("la matriz del R-17 con so=2 trae 9 filas de estudiante, de 99000001 a 99000009, y ninguna con 99000010")
def _matriz_so_2(ctx: Escenario) -> None:
    assert _estudiantes_de_la_matriz(_hoja(ctx, "2")) == [str(99000001 + i) for i in range(9)]


@then("la matriz del R-17 con so=5 trae 10 filas de estudiante, de 99000001 a 99000010")
def _matriz_so_5(ctx: Escenario) -> None:
    assert _estudiantes_de_la_matriz(_hoja(ctx, "5")) == [str(99000001 + i) for i in range(10)]


@then("la matriz del R-17 sin so trae 10 filas de estudiante")
def _matriz_sin_so(ctx: Escenario) -> None:
    assert _estudiantes_de_la_matriz(_hoja(ctx, None)) == [str(99000001 + i) for i in range(10)]


# Entonces: la Constancia

@then(parsers.re(r"la hoja «Constancia» del R-17 con so=2 empieza con «(?P<linea>[^»]+)»"))
def _constancia_empieza(ctx: Escenario, linea: str) -> None:
    assert linea == LINEA_DE_CONSTANCIA.format(so=2)
    assert _hoja(ctx, "2", "Constancia")["A1"].value == linea


@then("las demás filas de la hoja «Constancia» del R-17 con so=2 son las mismas filas de la del R-17 sin so, con la misma huella SHA-256 y la misma cantidad de filas y de columnas del archivo subido")
def _constancia_igual(ctx: Escenario) -> None:
    con, sin = _hoja(ctx, "2", "Constancia"), _hoja(ctx, None, "Constancia")
    filas_con = [[c.value for c in fila] for fila in con.iter_rows(min_row=2)]
    filas_sin = [[c.value for c in fila] for fila in sin.iter_rows()]
    assert filas_con == filas_sin
    # La huella, las filas y las columnas del archivo subido están entre esas filas, y el esperado sale de la base y no del libro.
    rotulos = {fila[0]: fila[1] for fila in filas_con if fila and fila[0] is not None}
    huella = ctx.uno("SELECT ao.sha256 FROM abet.archivo_origen ao JOIN abet.carga c USING (archivo_id) WHERE c.carga_id = %s",
                     _carga(ctx, "410"))
    assert re.fullmatch(r"[0-9a-f]{64}", huella)
    assert rotulos["Huella del archivo (SHA-256)"] == huella
    cuentas = rotulos["Filas de datos / leídas / aceptadas / rechazadas"]
    assert re.fullmatch(r"[0-9]+ / [0-9]+ / [0-9]+ / [0-9]+", cuentas)
    assert rotulos["Columnas de PI"] == {fila[0]: fila[1] for fila in filas_sin if fila[0]}["Columnas de PI"]
    assert all(pi in rotulos["Columnas de PI"] for pi in ("2.1", "2.2", "5.1")), "la constancia describe los tres PI de la carga"


@then("la hoja «Constancia» del R-17 sin so no trae la línea «Este R-17 muestra solo los PI del SO»")
def _constancia_sin_la_linea(ctx: Escenario) -> None:
    hoja = _hoja(ctx, None, "Constancia")
    assert all("Este R-17 muestra solo" not in str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None)


@then("la hoja «Constancia» dice «OFICIAL» en el carácter del R-17")
def _constancia_oficial(ctx: Escenario) -> None:
    hoja = _hoja(ctx, ctx.extras["so_ultimo"], "Constancia")
    filas = [[c.value for c in fila] for fila in hoja.iter_rows()]
    caracter = [fila for fila in filas if fila and isinstance(fila[0], str) and fila[0].lower().startswith("carácter")]
    assert len(caracter) == 1 and caracter[0][1] == "OFICIAL", caracter


# Entonces: la disponibilidad

@then("la respuesta con so=2 tiene el mismo código y el mismo detail que la respuesta sin so")
def _mismo_codigo_y_detail(ctx: Escenario) -> None:
    sin, con = _respuesta(ctx, None), _respuesta(ctx, "2")
    assert sin.status_code == con.status_code and sin.status_code in (409, 422), (sin.status_code, con.status_code)
    assert sin.json() == con.json() and set(sin.json()) == {"detail"}


@then("la respuesta con so=2 no trae un libro")
def _no_trae_libro(ctx: Escenario) -> None:
    con = _respuesta(ctx, "2")
    assert con.headers["content-type"].startswith("application/json")
    assert "content-disposition" not in con.headers


@then(parsers.re(r"la 410 de 450010 trae r17 con listo falso y motivo (?P<motivo>[A-Z_]+)"))
def _410_trae_r17(ctx: Escenario, motivo: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    secciones = [s for s in ctx.respuesta.json()["secciones"] if s["asignatura"]["codigo"] == "450010" and s["numero"] == "410"]
    assert len(secciones) == 1
    assert secciones[0]["r17"]["listo"] is False and secciones[0]["r17"]["motivo"] == motivo
    # El motivo es el mismo de la ruta 7 sin so, con el código escrito a mano, y con so=2 dice lo mismo (FR-232).
    assert _respuesta(ctx, None).status_code == _respuesta(ctx, "2").status_code == CODIGO_DEL_MOTIVO[motivo]
