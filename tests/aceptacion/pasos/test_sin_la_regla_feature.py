"""Pasos de sin_la_regla.feature (spec 023, T420, US-293, US-295 y US-299), ejecutables con pytest-bdd en español.

El .feature manda. Los 4 escenarios corren aquí con 6 casos, y una prueba de pytest suma el 7.º contra la API real y una base desechable del clúster de
tests/cluster_desechable.py. El conjunto R-PRUEBA-TRATO y su cambio de trato salen de los pasos compartidos de conftest.py.
Ningún paso cambia una cifra ni un texto para que el escenario pase.
"""

from __future__ import annotations

import re
from decimal import Decimal
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/023-notas-completas/aceptacion/sin_la_regla.feature"


@scenario(FEATURE, "Una celda vacía se carga como SIN_EVIDENCIA con cualquier otro trato")
def test_una_celda_vacia_se_carga_como_sin_evidencia_con_otro_trato() -> None:
    """US-293, con sus tres Ejemplos."""


@scenario(FEATURE, "Con NO_SE_ADMITE la vista usa el porcentaje sobre el total")
def test_con_no_se_admite_la_vista_usa_el_porcentaje_sobre_el_total() -> None:
    """US-295."""


@scenario(FEATURE, "Con NO_SE_ADMITE y sin estudiantes sin evidencia las dos fórmulas coinciden")
def test_con_no_se_admite_y_sin_sin_evidencia_las_formulas_coinciden() -> None:
    """US-295."""


@scenario(FEATURE, "El mismo archivo ya publicado no se revalida con la regla nueva")
def test_el_mismo_archivo_ya_publicado_no_se_revalida() -> None:
    """US-299, BR-CARGA-19."""


def _numero(texto: str) -> Decimal | None:
    return None if texto == "nulo" else Decimal(texto.replace(",", "."))


@then(parsers.re(r'abet\.v_r17_por_pi del PI (?P<pi>[0-9]\.[0-9])(?: de esa carga)? da pct_logro_segun_regla (?P<valor>nulo|[0-9,]+)$'))
def _segun_regla_del_pi(ctx: Escenario, pi: str, valor: str) -> None:
    assert ctx.uno("SELECT pct_logro_segun_regla FROM abet.v_r17_por_pi WHERE carga_id = %s AND pi = %s",
                   ctx.carga_id, pi) == _numero(valor)


@then(parsers.re(r'abet\.v_r17_por_pi del PI (?P<pi>[0-9]\.[0-9]) da (?P<pares>n_\w+ [0-9]+(?:, \w+ [0-9,]+)*(?: y \w+ [0-9,]+)?)'))
def _cifras_del_pi(ctx: Escenario, pi: str, pares: str) -> None:
    for columna, valor in re.findall(r"(\w+) ([0-9,]+)", pares):
        assert columna in {"n_sin_evidencia", "n_total", "n_esperado_o_superior", "pct_logro_sobre_calificados",
                           "pct_logro_sobre_total_con_sin_evidencia"}, columna
        dato = ctx.uno(f"SELECT {columna} FROM abet.v_r17_por_pi WHERE carga_id = %s AND pi = %s", ctx.carga_id, pi)
        assert dato == _numero(valor), f"{columna} del PI {pi}"


@then(parsers.re(r'abet\.v_r17_por_pi de esa carga da pct_logro_segun_regla (?P<pares>[0-9,]+ en [0-9]\.[0-9]'
                 r'(?:(?:, | y )[0-9,]+ en [0-9]\.[0-9])*)'))
def _segun_regla_de_la_carga(ctx: Escenario, pares: str) -> None:
    for valor, pi in re.findall(r"([0-9,]+) en ([0-9]\.[0-9])", pares):
        assert ctx.uno("SELECT pct_logro_segun_regla FROM abet.v_r17_por_pi WHERE carga_id = %s AND pi = %s",
                       ctx.carga_id, pi) == _numero(valor), pi


@then("abet.v_r17_por_pi de esa carga da pct_logro_segun_regla igual a pct_logro_sobre_calificados en los 3 PI")
def _segun_regla_igual_a_calificados(ctx: Escenario) -> None:
    filas = ctx.filas("SELECT pi, pct_logro_segun_regla, pct_logro_sobre_calificados FROM abet.v_r17_por_pi"
                      " WHERE carga_id = %s ORDER BY pi", ctx.carga_id)
    assert [f[0] for f in filas] == ["5.1", "5.2", "5.3"]
    assert all(segun is not None and segun == calificados for _, segun, calificados in filas), filas


@then(parsers.re(r'abet\.medicion tiene (?P<n>[0-9]+) filas de esa carga$'))
def _mediciones(ctx: Escenario, n: str) -> None:
    assert ctx.cuenta("medicion", "carga_id = %s", ctx.carga_id) == int(n)


@then(parsers.re(r'la medición de (?P<codigo>[0-9]+) en el PI (?P<pi>[0-9]\.[0-9]) tiene estado_evidencia '
                 r'"(?P<estado>[A-Z_]+)" y nivel_original nulo'))
def _medicion_sin_evidencia(ctx: Escenario, codigo: str, pi: str, estado: str) -> None:
    carga = ctx.extras["cargas"]["A"] if "cargas" in ctx.extras else ctx.carga_id
    assert ctx.filas("SELECT m.estado_evidencia, m.nivel_original FROM abet.medicion m JOIN abet.estudiante e"
                     " USING (estudiante_id) JOIN abet.carga_columna cc USING (carga_columna_id)"
                     " WHERE m.carga_id = %s AND e.codigo = %s AND cc.pi_codigo = %s", carga, codigo, pi) == [(estado, None)]


@given(parsers.re(r'(?P<que>una copia de "[^"]+" .+)'))
def _copia(ctx: Escenario, que: str) -> None:
    ctx.archivo = ctx.copia_de(que)


@given(parsers.re(r'que (?P<que>una copia de "[^"]+" .+?) está subid[oa] a la sección (?P<numero>[0-9]+) con respuesta 201 '
                  r'y su carga_id'))
def _copia_subida(ctx: Escenario, que: str, numero: str) -> None:
    contenido, nombre = ctx.copia_de(que)
    assert ctx.subir(ctx.profesor, contenido, nombre, numero).status_code == 201, ctx.respuesta.text


@given(parsers.re(r'que "(?P<nombre>[^"]+)" está subido a la sección (?P<numero>[0-9]+) con respuesta 201 y su carga_id'))
def _archivo_subido(ctx: Escenario, nombre: str, numero: str) -> None:
    assert ctx.subir(ctx.profesor, ctx.de_inventados(nombre), nombre, numero).status_code == 201, ctx.respuesta.text


@when("el profesor descarga el R-17 de esa carga")
def _descarga_el_r17(ctx: Escenario) -> None:
    ctx.declarada_antes_del_r17(ctx.carga_id)
    ctx.respuesta = ctx.sesion(ctx.profesor).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text


@given(parsers.re(r'la carga A PUBLICADA de (?P<que>una copia de "[^"]+" .+) en la sección 410'))
def _carga_a(ctx: Escenario, que: str) -> None:
    ctx.archivo = ctx.copia_de(que)
    contenido, nombre = ctx.archivo
    respuesta = ctx.subir(ctx.profesor, contenido, nombre, "410")
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    ctx.extras["cargas"] = {"A": ctx.carga_id}
    ctx.antes = ctx.conteos()


@when(parsers.re(r'se envía POST /api/secciones/\{sección 410\}/cargas\?reemplaza=\{A\} con la misma copia'))
def _reemplaza_con_la_misma_copia(ctx: Escenario) -> None:
    contenido, nombre = ctx.archivo
    ctx.subir(ctx.profesor, contenido, nombre, "410", params={"reemplaza": str(ctx.extras["cargas"]["A"])})


@then(parsers.re(r'la API responde 200 con la constancia de la carga A'))
def _responde_200(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.cuerpo()["carga_id"] == ctx.extras["cargas"]["A"]


@then(parsers.re(r'el cuerpo trae el aviso "(?P<aviso>[^"]+)"'))
def _cuerpo_con_aviso(ctx: Escenario, aviso: str) -> None:
    assert ctx.cuerpo()["aviso"] == aviso


@then(parsers.re(r'abet\.archivo_origen y abet\.carga no ganan ninguna fila'))
def _no_ganan(ctx: Escenario) -> None:
    ahora = ctx.conteos()
    assert ahora["archivo_origen"] == ctx.antes["archivo_origen"] and ahora["carga"] == ctx.antes["carga"], (ctx.antes, ahora)


@then(parsers.re(r'la carga A sigue en estado "(?P<estado>[A-Z]+)"'))
def _a_sigue(ctx: Escenario, estado: str) -> None:
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", ctx.extras["cargas"]["A"]) == estado


def _arnes(ctx: Escenario) -> Any:
    for plugin in ctx.request.config.pluginmanager.get_plugins():
        if (getattr(plugin, "__file__", "") or "").endswith("aceptacion/pasos/conftest.py"):
            return plugin
    raise AssertionError("no se encontró el conftest.py del arnés de aceptación")


def test_el_trato_de_otro_conjunto_de_la_carrera_no_cambia_la_regla_de_la_carga(ctx: Escenario) -> None:
    """US-293, FR-190. El conjunto de la carga tiene TRATO_SIN_EVIDENCIA PENDIENTE y otro conjunto de las mismas carreras lo
    tiene en NO_SE_ADMITE: la celda vacía se guarda SIN_EVIDENCIA, porque la regla sale del conjunto de la carga y no de otro."""
    ctx.crear_base("periodo")
    arnes = _arnes(ctx)
    arnes.crear_conjunto_de_prueba(ctx, "R-PRUEBA-TRATO", "PENDIENTE", None)
    arnes.crear_conjunto_de_prueba(ctx, "R-PRUEBA-OTRO", "DEFINIDO", "NO_SE_ADMITE")
    assert ctx.uno("SELECT count(*) FROM abet.parametro_valor pv JOIN abet.conjunto_reglas cr USING (conjunto_reglas_id)"
                   " WHERE pv.clave = 'TRATO_SIN_EVIDENCIA' AND pv.valor_texto = 'NO_SE_ADMITE'") == 2
    ctx.configurar_api("2026-2", "R-PRUEBA-TRATO", "1")
    ctx.api.cliente()
    correo = "docente410@example.invalid"
    ctx.sesion(correo)
    ctx.profesor = correo
    contenido, nombre = ctx.copia_de('una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.2 vacía en la fila 3')
    assert ctx.subir(correo, contenido, nombre, "410").status_code == 201, ctx.respuesta.text
    assert ctx.cuerpo()["estado"] == "PUBLICADA"
    assert ctx.cuenta("rechazo_fila", "carga_id = %s AND motivo = 'NIVEL_VACIO'", ctx.carga_id) == 0
    assert ctx.cuenta("medicion", "carga_id = %s AND estado_evidencia = 'SIN_EVIDENCIA'", ctx.carga_id) == 1
