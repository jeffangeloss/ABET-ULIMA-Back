"""Pasos de casilla_vacia.feature (spec 023, T420 a T425, US-289, US-290, US-298 y US-299), ejecutables con pytest-bdd.

El .feature manda. Los 10 escenarios corren aquí con 16 casos contra la API real y una base desechable del clúster de
tests/cluster_desechable.py, con las migraciones hasta V1_20 y el conjunto R-PRUEBA-NOTAS-COMPLETAS de los Antecedentes, que
deja TRATO_SIN_EVIDENCIA DEFINIDO en NO_SE_ADMITE. Ninguna cifra ni texto cambia para que un escenario pase, y cada «Entonces»
se comprueba contra la respuesta o contra la base, nunca contra un doble. Los pasos que repiten los de las specs 001, 004 y 015
llevan el mismo texto, porque un paso de un módulo no se ve desde otro.
"""

from __future__ import annotations

import json
import re
from decimal import Decimal
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

from .test_carga_feature import _condiciones_de_rechazo, _filas_de_rechazo

Escenario = Any
FEATURE = "specs/023-notas-completas/aceptacion/casilla_vacia.feature"
NOTA = ("NIVEL_FUERA_DE_ESCALA", "NIVEL_NO_NUMERICO", "NIVEL_VACIO")
CODIGO = ("CODIGO_VACIO", "CODIGO_INVALIDO", "CODIGO_DUPLICADO")
CABECERA = {"carga_id", "estado", "provisional", "conjunto_reglas", "conjunto_reglas_estado", "parametros_pendientes",
            "meta_pct", "corte_rojo_pct", "alumnos_rechazados_por_nota", "filas_rechazadas_por_codigo", "indicadores"}


# Escenarios

@scenario(FEATURE, "Una celda de PI vacía rechaza la fila completa con NIVEL_VACIO")
def test_una_celda_vacia_rechaza_la_fila_completa() -> None:
    """US-289."""


@scenario(FEATURE, "La primera celda inválida de la fila decide el motivo")
def test_la_primera_celda_invalida_decide_el_motivo() -> None:
    """US-289, con sus cuatro Ejemplos."""


@scenario(FEATURE, "Una columna de PI vacía en todas las filas deja la carga sin publicar")
def test_una_columna_vacia_en_todas_las_filas_deja_la_carga_sin_publicar() -> None:
    """US-289, BR-CARGA-16."""


@scenario(FEATURE, "Una celda vacía no quita el aviso del puntaje máximo de su PI")
def test_una_celda_vacia_no_quita_el_aviso_del_puntaje() -> None:
    """US-289, AD-363."""


@scenario(FEATURE, "El rechazo NIVEL_VACIO no guarda ni devuelve el código del estudiante")
def test_el_rechazo_no_guarda_ni_devuelve_el_codigo() -> None:
    """US-289, BR-CARGA-17."""


@scenario(FEATURE, "El mensaje del rechazo nombra la fila y el primer PI vacío")
def test_el_mensaje_nombra_la_fila_y_el_primer_pi_vacio() -> None:
    """US-290, con sus dos Ejemplos."""


@scenario(FEATURE, "La constancia de la carga guarda el mismo mensaje")
def test_la_constancia_guarda_el_mismo_mensaje() -> None:
    """US-290."""


@scenario(FEATURE, "La cabecera de la ruta 13 cuenta la fila rechazada por la celda vacía como un alumno que falta")
def test_la_cabecera_cuenta_la_fila_como_un_alumno_que_falta() -> None:
    """US-298, con sus tres Ejemplos."""


@scenario(FEATURE, "La celda vacía y el nivel inválido de dos estudiantes suman en la misma clave")
def test_la_celda_vacia_y_el_nivel_invalido_suman_en_la_misma_clave() -> None:
    """US-298."""


@scenario(FEATURE, "El reemplazo con una celda vacía publica sin esa fila")
def test_el_reemplazo_con_una_celda_vacia_publica_sin_esa_fila() -> None:
    """US-299."""


# Ayudas

def _cuerpo(ctx: Escenario) -> dict[str, Any]:
    assert ctx.respuesta is not None and ctx.respuesta.status_code in (200, 201), ctx.respuesta.text
    return ctx.respuesta.json()


def _por_fila(ctx: Escenario, carga_id: int) -> dict[int, set[str]]:
    """Motivos RECHAZA_FILA de la carga por fila, leídos de abet.rechazo_fila."""
    por_fila: dict[int, set[str]] = {}
    for fila, motivo in ctx.filas("SELECT fila_origen, motivo FROM abet.rechazo_fila"
                                  " WHERE carga_id = %s AND efecto = 'RECHAZA_FILA'", carga_id):
        por_fila.setdefault(fila, set()).add(motivo)
    return por_fila


def _numero(texto: str) -> Decimal:
    return Decimal(texto.replace(",", "."))


# Entonces, lo que queda en la base

@then(parsers.re(r'abet\.rechazo_fila tiene (?P<n>[0-9]+) filas? de esa carga(?P<resto>.*)'))
def _rechazos_de_la_carga(ctx: Escenario, n: str, resto: str) -> None:
    condiciones = _condiciones_de_rechazo(resto)
    coinciden = _filas_de_rechazo(ctx, condiciones)
    assert len(coinciden) == int(n), f"{len(coinciden)} filas de rechazo cumplen {condiciones} y no {n}"


@then(parsers.re(r'abet\.rechazo_fila no tiene ninguna fila de esa carga con motivo "(?P<motivo>[A-Z_]+)"'))
def _sin_rechazos_con_el_motivo(ctx: Escenario, motivo: str) -> None:
    assert ctx.cuenta("rechazo_fila", "carga_id = %s AND motivo = %s", ctx.carga_id, motivo) == 0


@then(parsers.re(r'abet\.medicion tiene (?P<n>[0-9]+) filas de esa carga(?: y ninguna de la fila_origen (?P<fila>[0-9]+))?'))
def _mediciones_de_la_carga(ctx: Escenario, n: str, fila: str | None) -> None:
    assert ctx.cuenta("medicion", "carga_id = %s", ctx.carga_id) == int(n)
    if fila is not None:
        assert ctx.cuenta("medicion", "carga_id = %s AND fila_origen = %s", ctx.carga_id, int(fila)) == 0


@then(parsers.re(r'ninguna medición de esa carga tiene estado_evidencia "(?P<estado>[A-Z_]+)"'))
def _ninguna_medicion_con_estado(ctx: Escenario, estado: str) -> None:
    assert ctx.cuenta("medicion", "carga_id = %s", ctx.carga_id) > 0, "la carga no tiene mediciones, la prueba no miraría nada"
    assert ctx.cuenta("medicion", "carga_id = %s AND estado_evidencia = %s", ctx.carga_id, estado) == 0


@then(parsers.re(r'abet\.v_r17_por_pi de esa carga da pct_logro_sobre_calificados (?P<pares>[0-9,]+ en [0-9]\.[0-9]'
                 r'(?:(?:, | y )[0-9,]+ en [0-9]\.[0-9])*)'))
def _porcentajes(ctx: Escenario, pares: str) -> None:
    for valor, pi in re.findall(r"([0-9,]+) en ([0-9]\.[0-9])", pares):
        assert ctx.uno("SELECT pct_logro_sobre_calificados FROM abet.v_r17_por_pi WHERE carga_id = %s AND pi = %s",
                       ctx.carga_id, pi) == _numero(valor), pi


# Entonces, la respuesta de la subida

@then(parsers.re(r'el cuerpo trae conjunto_reglas "(?P<reglas>[^"]+)", provisional verdadero y 1 aviso con motivo '
                 r'"(?P<motivo>[A-Z_]+)" y PI "(?P<pi>[0-9]\.[0-9])"'))
def _cuerpo_con_aviso(ctx: Escenario, reglas: str, motivo: str, pi: str) -> None:
    cuerpo = _cuerpo(ctx)
    assert cuerpo["conjunto_reglas"] == reglas and cuerpo["provisional"] is True
    assert [(a["motivo"], a["pi"]) for a in cuerpo["avisos"]] == [(motivo, pi)]
    assert ctx.cuenta("rechazo_fila", "carga_id = %s AND efecto = 'AVISO' AND motivo = %s", ctx.carga_id, motivo) == 1


@then(parsers.re(r'ni el cuerpo de la respuesta ni las filas de abet\.rechazo_fila de esa carga contienen el texto '
                 r'"(?P<texto>[^"]+)"'))
def _sin_el_codigo(ctx: Escenario, texto: str) -> None:
    assert ctx.cuerpo()["rechazos"], "la respuesta no trae rechazos, la prueba no miraría nada"
    assert texto not in ctx.respuesta.text
    filas = ctx.filas("SELECT r.*::text FROM abet.rechazo_fila r WHERE r.carga_id = %s", ctx.carga_id)
    assert filas, "la carga no guardó ningún rechazo, la prueba no miraría nada"
    assert all(texto not in guardada for [guardada] in filas), filas


@then("ningún rechazo del cuerpo trae un campo valor ni valor_leido")
def _sin_valor_leido(ctx: Escenario) -> None:
    rechazos = ctx.cuerpo()["rechazos"]
    assert rechazos, "la respuesta no trae rechazos, la prueba no miraría nada"
    for rechazo in rechazos:
        assert not {"valor", "valor_leido"} & set(rechazo), rechazo
    assert "valor_leido" not in ctx.respuesta.text


@then(parsers.re(r'el cuerpo de la respuesta trae el rechazo con fila (?P<fila>[0-9]+), PI "(?P<pi>[0-9.]*)", motivo '
                 r'"(?P<motivo>[A-Z_]+)" y el mensaje "(?P<mensaje>[^"]+)"'))
def _cuerpo_trae_el_rechazo(ctx: Escenario, fila: str, pi: str, motivo: str, mensaje: str) -> None:
    rechazos = ctx.cuerpo()["rechazos"]
    assert any(r["fila"] == int(fila) and r["pi"] == (pi or None) and r["motivo"] == motivo and r["mensaje"] == mensaje
               for r in rechazos), rechazos


# Cuando y Entonces, la constancia

@when("se pide la constancia de esa carga")
def _pide_la_constancia(ctx: Escenario) -> None:
    assert ctx.carga_id is not None, "el escenario no tiene carga_id"
    ctx.respuesta = ctx.sesion(ctx.profesor).get(f"/api/cargas/{ctx.carga_id}")


@then(parsers.re(r'la constancia trae 1 rechazo con motivo "(?P<motivo>[A-Z_]+)" y el mensaje "(?P<mensaje>[^"]+)"'))
def _constancia_con_el_mensaje(ctx: Escenario, motivo: str, mensaje: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    rechazos = ctx.respuesta.json()["rechazos"]
    assert [(r["motivo"], r["mensaje"]) for r in rechazos if r["motivo"] == motivo] == [(motivo, mensaje)], rechazos


@then("ningún mensaje de la constancia nombra Blackboard")
def _constancia_sin_blackboard(ctx: Escenario) -> None:
    cuerpo = ctx.respuesta.json()
    mensajes = [r["mensaje"] for r in cuerpo["rechazos"]] + [a["mensaje"] for a in cuerpo.get("avisos", [])]
    assert mensajes, "la constancia no trae mensajes, la prueba no miraría nada"
    assert not any("blackboard" in mensaje.lower() for mensaje in mensajes), mensajes


# Cuando y Entonces, la ruta 13

@then(parsers.re(r'la respuesta trae alumnos_rechazados_por_nota (?P<por_nota>[0-9]+) y filas_rechazadas_por_codigo '
                 r'(?P<por_codigo>[0-9]+) como enteros'))
def _trae_los_dos_conteos(ctx: Escenario, por_nota: str, por_codigo: str) -> None:
    cuerpo = _cuerpo(ctx)
    assert (cuerpo["alumnos_rechazados_por_nota"], cuerpo["filas_rechazadas_por_codigo"]) == (int(por_nota), int(por_codigo))
    assert type(cuerpo["alumnos_rechazados_por_nota"]) is int and type(cuerpo["filas_rechazadas_por_codigo"]) is int
    # Los conteos son las filas distintas de abet.rechazo_fila de la carga, por motivo, que la base confirma aparte.
    por_fila = _por_fila(ctx, ctx.carga_id)
    assert cuerpo["alumnos_rechazados_por_nota"] == sum(1 for m in por_fila.values() if m & set(NOTA))
    assert cuerpo["filas_rechazadas_por_codigo"] == sum(1 for m in por_fila.values() if m & set(CODIGO))


@then("la respuesta trae solo carga_id, estado, provisional, conjunto_reglas, conjunto_reglas_estado, parametros_pendientes, "
      "meta_pct, corte_rojo_pct, alumnos_rechazados_por_nota, filas_rechazadas_por_codigo e indicadores")
def _lista_cerrada_de_la_cabecera(ctx: Escenario) -> None:
    assert set(_cuerpo(ctx)) == CABECERA and len(_cuerpo(ctx)) == 11, sorted(_cuerpo(ctx))


# Dado y Cuando, el reemplazo

@given(parsers.re(r'la carga A PUBLICADA de "(?P<nombre>[^"]+)" en la sección 410'))
def _carga_a(ctx: Escenario, nombre: str) -> None:
    respuesta = ctx.subir(ctx.profesor, ctx.de_inventados(nombre), nombre, "410")
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    ctx.extras["cargas"] = {"A": ctx.carga_id}


@given(parsers.re(r'(?P<que>una copia de "[^"]+" .+)'))
def _copia(ctx: Escenario, que: str) -> None:
    ctx.archivo = ctx.copia_de(que)


@given(parsers.re(r'que (?P<que>una copia de "[^"]+" .+?) está subid[oa] a la sección (?P<numero>[0-9]+) con respuesta 201 '
                  r'y su carga_id'))
def _copia_subida(ctx: Escenario, que: str, numero: str) -> None:
    contenido, nombre = ctx.copia_de(que)
    respuesta = ctx.subir(ctx.profesor, contenido, nombre, numero)
    assert respuesta.status_code == 201, respuesta.text


@when(parsers.re(r'se envía POST /api/secciones/\{sección 410\}/cargas\?reemplaza=\{A\} con esa copia'))
def _reemplaza_con_esa_copia(ctx: Escenario) -> None:
    assert ctx.archivo is not None, "el escenario no armó ninguna copia"
    contenido, nombre = ctx.archivo
    anterior = ctx.extras["cargas"]["A"]
    ctx.subir(ctx.profesor, contenido, nombre, "410", params={"reemplaza": str(anterior)})
    if ctx.respuesta.status_code == 201:
        ctx.extras["cargas"]["B"] = ctx.carga_id


@then(parsers.re(r'la API responde 201 con la constancia de una carga B en estado "(?P<estado>[A-Z]+)"'))
def _responde_201_con_la_constancia(ctx: Escenario, estado: str) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    cuerpo = ctx.cuerpo()
    assert cuerpo["estado"] == estado
    leida = ctx.sesion(ctx.profesor).get(f"/api/cargas/{cuerpo['carga_id']}")
    assert leida.status_code == 200 and leida.json() == cuerpo, "la constancia leída después no es la de la respuesta"


@then(parsers.re(r'la carga B tiene filas_leidas (?P<leidas>[0-9]+), filas_aceptadas (?P<aceptadas>[0-9]+), '
                 r'filas_rechazadas (?P<rechazadas>[0-9]+), (?P<mediciones>[0-9]+) mediciones y reemplaza_carga_id '
                 r'igual a A'))
def _b_reemplaza_a(ctx: Escenario, leidas: str, aceptadas: str, rechazadas: str, mediciones: str) -> None:
    cargas = ctx.extras["cargas"]
    assert ctx.filas("SELECT filas_leidas, filas_aceptadas, filas_rechazadas, reemplaza_carga_id FROM abet.carga"
                     " WHERE carga_id = %s", cargas["B"]) == [(int(leidas), int(aceptadas), int(rechazadas), cargas["A"])]
    assert ctx.cuenta("medicion", "carga_id = %s", cargas["B"]) == int(mediciones)


@then(parsers.re(r'la carga A queda en estado "(?P<estado>[A-Z]+)"'))
def _a_queda_en_estado(ctx: Escenario, estado: str) -> None:
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", ctx.extras["cargas"]["A"]) == estado


@then(parsers.re(r'la cabecera de la ruta 13 de la carga B trae alumnos_rechazados_por_nota (?P<por_nota>[0-9]+)'))
def _cabecera_de_la_carga_b(ctx: Escenario, por_nota: str) -> None:
    carga_b = ctx.extras["cargas"]["B"]
    respuesta = ctx.sesion(ctx.profesor).get(f"/api/cargas/{carga_b}/indicadores")
    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["carga_id"] == carga_b and cuerpo["alumnos_rechazados_por_nota"] == int(por_nota)
    assert json.dumps(sorted(cuerpo)) == json.dumps(sorted(CABECERA))
