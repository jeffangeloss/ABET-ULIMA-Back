"""Pasos de aprobar_reglas.feature (spec 023, enmienda del 2026-12-14, US-310, FR-220 a FR-223, J-190).

El .feature manda. Los 5 escenarios corren aquí con pytest-bdd, con 15 casos, y las pruebas de pytest de abajo cubren la rama
principal con su huella. Ninguna prueba toca Neon: la base es una copia desechable del clúster de tests/cluster_desechable.py,
y db/datos/aprobar_reglas_ambiental.sql corre con psql como proceso aparte, con las variables de libpq de la copia. Las ayudas
de la base, la marca y el doble de flyway_schema_history son las de test_regla_y_base_feature.py.
"""

from __future__ import annotations

import io
import re
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from openpyxl import load_workbook
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga.resultados import semaforo
from app.rutas import resultados as ruta_de_resultados
from .test_regla_y_base_feature import _historial_de_flyway, _marcar, _psql

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
FEATURE = "specs/023-notas-completas/aceptacion/aprobar_reglas.feature"
GUION = RAIZ / "db" / "datos" / "aprobar_reglas_ambiental.sql"
EXPORT_410 = "sintetico_20262_450002_410.xlsx"
PROFESOR_410 = "docente410@example.invalid"
HOJA = "Cursos de Carrera"
DE_AMB = ("SELECT cr.conjunto_reglas_id FROM abet.conjunto_reglas cr JOIN abet.carrera c USING (carrera_id)"
          " WHERE c.codigo = 'AMB' AND cr.version = 'R-2026-BORRADOR'")


# Escenarios

@scenario(FEATURE, "El guion de la aprobación en seco informa y no escribe")
def test_el_guion_de_la_aprobacion_en_seco_informa_y_no_escribe() -> None:
    """US-310."""


@scenario(FEATURE, "El guion aplicado aprueba la misma fila de AMB y no toca la de IND")
def test_el_guion_aplicado_aprueba_la_misma_fila_de_amb() -> None:
    """US-310, AD-381 a AD-383."""


@scenario(FEATURE, "Con las reglas aprobadas la carga publicada de AMB deja de ser provisional sin volver a subirse")
def test_la_carga_publicada_deja_de_ser_provisional() -> None:
    """US-310, AD-382."""


@scenario(FEATURE, "Con el corte guardado el 60,0 % sale en rojo y el 60,1 % en ámbar")
def test_el_corte_guardado_pinta_rojo_el_60_y_ambar_el_60_1() -> None:
    """US-310, AD-380."""


@scenario(FEATURE, "El guion de la aprobación se detiene sin escribir cuando el conjunto no está como lo confirmó la carrera")
def test_el_guion_de_la_aprobacion_se_detiene_sin_escribir() -> None:
    """US-310."""


# Ayudas

def _reglas(ctx: Escenario) -> list[tuple[Any, ...]]:
    """Conjuntos y parámetros de todas las carreras, para comparar antes y después de una corrida."""
    return ctx.filas("SELECT cr.conjunto_reglas_id, cr.version, cr.estado, cr.aprobado_por, cr.aprobado_en, pv.clave, pv.estado,"
                     " pv.valor_numero, pv.valor_texto FROM abet.conjunto_reglas cr"
                     " LEFT JOIN abet.parametro_valor pv USING (conjunto_reglas_id) ORDER BY 1, 6")


def _parametro(ctx: Escenario, clave: str, valor: str) -> None:
    ctx.api.dueno.execute(f"UPDATE abet.parametro_valor SET estado = 'DEFINIDO', valor_numero = %s WHERE clave = %s"
                          f" AND conjunto_reglas_id = ({DE_AMB})", (Decimal(valor.replace(",", ".")), clave))


def _corrida(ctx: Escenario) -> Any:
    [corrida] = ctx.extras["corridas"]
    return corrida


# Dado

@given(parsers.re(r'una base desechable (?P<estado>en V1_(?:18|20) con la marca "(?P<marca>[a-z]+)"(?P<resto>.*))'))
def _base(ctx: Escenario, estado: str, marca: str, resto: str) -> None:
    v1_18 = estado.startswith("en V1_18")
    ctx.crear_base("antes_de_v1_20" if v1_18 else "periodo")
    _historial_de_flyway(ctx, (1, 18) if v1_18 else (1, 20))
    _marcar(ctx, marca)
    if "la regla 3 de AMB en NO_SE_ADMITE" in resto or "con la regla 3 en NO_SE_ADMITE" in resto or "ya APROBADO" in resto:
        # Como la dejó db/datos/regla_3_notas_completas.sql en las dos ramas de Neon el 2026-12-11 (T463 y T465).
        ctx.api.dueno.execute("UPDATE abet.parametro_valor SET estado = 'DEFINIDO', valor_texto = 'NO_SE_ADMITE'"
                              f" WHERE clave = 'TRATO_SIN_EVIDENCIA' AND conjunto_reglas_id = ({DE_AMB})")
    if "ya APROBADO" in resto:
        ctx.api.dueno.execute("UPDATE abet.conjunto_reglas SET estado = 'APROBADO', aprobado_por = 'Comité de prueba',"
                              f" aprobado_en = DATE '2026-10-01' WHERE conjunto_reglas_id = ({DE_AMB})")
    for clave, valor in re.findall(r"(NIVEL_ESPERADO|META_LOGRO|CORTE_ROJO) en ([0-9]+(?:,[0-9]+)?)", resto):
        _parametro(ctx, clave, valor)
    ctx.extras["conjunto_amb"] = ctx.uno(DE_AMB)
    ctx.extras["antes"] = _reglas(ctx)


@given(parsers.re(r'que "(?P<export>[^"]+)" está publicado en la sección 410 de "450002" con el R-2026-BORRADOR'))
def _publicada(ctx: Escenario, export: str) -> None:
    ctx.configurar_api("2026-2", "R-2026-BORRADOR", "1")
    ctx.api.cliente()
    respuesta = ctx.subir(PROFESOR_410, ctx.de_inventados(export), export, "410")
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    assert ctx.uno("SELECT conjunto_reglas_id FROM abet.carga WHERE carga_id = %s", ctx.carga_id) == ctx.extras["conjunto_amb"]
    assert {f[0] for f in ctx.filas("SELECT provisional FROM abet.v_r17_por_pi WHERE carga_id = %s", ctx.carga_id)} == {True}


@given("que el guion de la aprobación ya corrió con -v aplicar=1")
def _ya_corrio(ctx: Escenario) -> None:
    corrida = _psql(ctx, GUION, "aplicar=1")
    assert corrida.returncode == 0, corrida.stderr


# Cuando

@when(parsers.re(r"se corre el guion de la aprobación (?P<como>sin|con) -v aplicar=1"))
def _corre(ctx: Escenario, como: str) -> None:
    ctx.extras["corridas"] = [_psql(ctx, GUION, *(["aplicar=1"] if como == "con" else []))]


@when(parsers.re(r"el semáforo se calcula con la meta y el corte que lee la ruta de resultados para un logro de "
                 r"(?P<logro>[0-9]+,[0-9]) %"))
def _semaforo(ctx: Escenario, logro: str) -> None:
    # Las dos expresiones de la cabecera de la ruta 13, copiadas del código y no reescritas en la prueba.
    expresiones = re.findall(r"(ROUND\(100\.0 \* MAX\(pv\.valor_numero\) FILTER \(WHERE pv\.clave = '(?:META_LOGRO|CORTE_ROJO)'"
                             r" AND pv\.estado = 'DEFINIDO'\), 1\))", ruta_de_resultados._CABECERA)
    assert len(expresiones) == 2, ruta_de_resultados._CABECERA
    meta, corte = ctx.filas(f"SELECT {expresiones[0]}, {expresiones[1]} FROM abet.parametro_valor pv"
                            " WHERE pv.conjunto_reglas_id = %s", ctx.extras["conjunto_amb"])[0]
    assert (meta, corte) == (Decimal("80.0"), Decimal("60.1")), (meta, corte)
    ctx.extras["color"] = semaforo(Decimal(logro.replace(",", ".")), meta, corte)


# Entonces

@then(parsers.re(r"el guion de la aprobación termina sin error y avisa «(?P<a>[^»]+)» y «(?P<b>[^»]+)»"))
def _termina_bien(ctx: Escenario, a: str, b: str) -> None:
    corrida = _corrida(ctx)
    assert corrida.returncode == 0, corrida.stderr
    assert a in corrida.stdout and b in corrida.stdout, corrida.stdout
    assert "0,601" not in corrida.stdout and "0.601" not in corrida.stdout, "los avisos no muestran el valor de una regla"


@then(parsers.re(r"el guion de la aprobación termina con error y el aviso «(?P<aviso>[^»]+)»"))
def _termina_mal(ctx: Escenario, aviso: str) -> None:
    corrida = _corrida(ctx)
    assert corrida.returncode == 3, (corrida.returncode, corrida.stderr)
    assert aviso in corrida.stderr, corrida.stderr


@then(parsers.re(r"el guion de la aprobación avisa «(?P<aviso>[^»]+)»"))
def _avisa(ctx: Escenario, aviso: str) -> None:
    corrida = _corrida(ctx)
    assert corrida.returncode == 0, corrida.stderr
    assert aviso in corrida.stdout, corrida.stdout


@then("el R-2026-BORRADOR de AMB sigue en BORRADOR con CORTE_ROJO en PENDIENTE")
def _sigue_en_borrador(ctx: Escenario) -> None:
    assert _reglas(ctx) == ctx.extras["antes"]
    assert ctx.filas("SELECT cr.estado, pv.estado FROM abet.conjunto_reglas cr JOIN abet.parametro_valor pv USING (conjunto_reglas_id)"
                     " WHERE cr.conjunto_reglas_id = %s AND pv.clave = 'CORTE_ROJO'", ctx.extras["conjunto_amb"]) == [
        ("BORRADOR", "PENDIENTE")]


@then(parsers.re(r'el R-2026-BORRADOR de AMB queda APROBADO por "(?P<por>[^"]+)" el (?P<dia>[0-9-]+) con el mismo '
                 r"conjunto_reglas_id"))
def _aprobado(ctx: Escenario, por: str, dia: str) -> None:
    assert _corrida(ctx).returncode == 0, _corrida(ctx).stderr
    fila = ctx.filas("SELECT conjunto_reglas_id, version, estado, aprobado_por, aprobado_en::text FROM abet.conjunto_reglas"
                     " JOIN abet.carrera c USING (carrera_id) WHERE c.codigo = 'AMB'")
    assert fila == [(ctx.extras["conjunto_amb"], "R-2026-BORRADOR", "APROBADO", por, dia)], fila


@then(parsers.re(r"CORTE_ROJO del R-2026-BORRADOR de AMB queda DEFINIDO en (?P<valor>[0-9]+,[0-9]+)"))
def _corte(ctx: Escenario, valor: str) -> None:
    assert ctx.filas("SELECT estado, valor_numero, valor_texto FROM abet.parametro_valor WHERE clave = 'CORTE_ROJO'"
                     " AND conjunto_reglas_id = %s", ctx.extras["conjunto_amb"]) == [
        ("DEFINIDO", Decimal(valor.replace(",", ".")), None)]


@then("los demás parámetros de AMB y el conjunto de IND con sus parámetros no cambian")
def _lo_demas_igual(ctx: Escenario) -> None:
    amb = ctx.extras["conjunto_amb"]
    def fuera(filas: list[tuple[Any, ...]]) -> list[tuple[Any, ...]]:
        return [f for f in filas if f[0] != amb or f[5] != "CORTE_ROJO"]
    antes = [f[:2] + f[5:] if f[0] == amb else f for f in fuera(ctx.extras["antes"])]
    despues = [f[:2] + f[5:] if f[0] == amb else f for f in fuera(_reglas(ctx))]
    assert despues == antes
    assert any(f[0] != amb for f in despues), "la base de la prueba debe traer el conjunto de IND"


@then("la consulta de control Q11 devuelve 0 filas aunque CONVERSION_NIVEL_0_1 de AMB siga en PENDIENTE")
def _q11(ctx: Escenario) -> None:
    [conftest] = [p for p in ctx.request.config.pluginmanager.get_plugins()
                  if (getattr(p, "__file__", "") or "").endswith("aceptacion/pasos/conftest.py")]
    assert ctx.uno("SELECT estado FROM abet.parametro_valor WHERE clave = 'CONVERSION_NIVEL_0_1' AND conjunto_reglas_id = %s",
                   ctx.extras["conjunto_amb"]) == "PENDIENTE"
    assert ctx.filas(conftest.consultas_de_control()["Q11"]) == []


@then("abet.v_r17_por_pi devuelve las filas de esa carga con provisional falso")
def _vista(ctx: Escenario) -> None:
    filas = ctx.filas("SELECT provisional FROM abet.v_r17_por_pi WHERE carga_id = %s", ctx.carga_id)
    assert filas and {f[0] for f in filas} == {False}, filas


@then("el R-17 de esa carga se descarga sin _PROVISIONAL en el nombre y sin la franja «PROVISIONAL»")
def _r17(ctx: Escenario) -> None:
    assert ctx.carga_id is not None
    ctx.declarada_antes_del_r17(ctx.carga_id)
    respuesta = ctx.sesion(PROFESOR_410).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
    assert respuesta.status_code == 200, respuesta.text[:300]
    nombre = respuesta.headers["content-disposition"]
    assert "R017_450002_410_2026-2.xlsx" in nombre and "_PROVISIONAL" not in nombre, nombre
    libro = load_workbook(io.BytesIO(respuesta.content), read_only=True, data_only=True)
    textos = [str(c.value) for hoja in libro.worksheets for fila in hoja.iter_rows() for c in fila
              if isinstance(getattr(c, "value", None), str)]
    assert HOJA in libro.sheetnames
    libro.close()
    assert not [t for t in textos if "PROVISIONAL" in t], [t for t in textos if "PROVISIONAL" in t]


@then(parsers.re(r"el semáforo es (?P<color>VERDE|AMBAR|ROJO)"))
def _color(ctx: Escenario, color: str) -> None:
    assert ctx.extras["color"] == color, ctx.extras["color"]


@then("abet.conjunto_reglas y abet.parametro_valor quedan igual que antes de la corrida")
def _queda_igual(ctx: Escenario) -> None:
    assert _reglas(ctx) == ctx.extras["antes"]


# US-310, FR-221. La rama principal pide -v principal=1 y, para escribir, -v esperado con la huella de la corrida en seco. El
# Esquema del escenario solo cubre production sin principal=1, así que estos casos cubren el resto sin tocar el .feature.

def _base_de_production(ctx: Escenario) -> None:
    _base(ctx, "en V1_20 con la marca \"production\" y la regla 3 de AMB en NO_SE_ADMITE", "production",
          " y la regla 3 de AMB en NO_SE_ADMITE")


@pytest.mark.parametrize(("esperado", "aviso"), [
    (None, "Falta -v esperado"),
    ("cambia:1,cargas_publicadas:0,md5:000000000000", "La huella de hoy no coincide con -v esperado"),
], ids=["sin_esperado", "huella_distinta"])
def test_la_rama_principal_no_aprueba_sin_la_huella_correcta(ctx: Escenario, esperado: str | None, aviso: str) -> None:
    """US-310, FR-221. Con la marca production, principal=1 y aplicar=1, sin la huella o con otra el guion sale con 3."""
    _base_de_production(ctx)
    corrida = _psql(ctx, GUION, "principal=1", "aplicar=1", *([f"esperado={esperado}"] if esperado else []))
    assert corrida.returncode == 3, (corrida.returncode, corrida.stderr)
    assert aviso in corrida.stderr, corrida.stderr
    assert _reglas(ctx) == ctx.extras["antes"]


def test_la_rama_principal_aprueba_con_la_huella_de_la_corrida_en_seco(ctx: Escenario) -> None:
    """US-310, FR-221. La huella en seco no escribe, y con ella la corrida aplicada aprueba el conjunto de AMB."""
    _base_de_production(ctx)
    seco = _psql(ctx, GUION, "principal=1")
    assert seco.returncode == 0, seco.stderr
    huella = re.search(r"^esperado=(cambia:1,cargas_publicadas:0,md5:[0-9a-f]{12})$", seco.stdout, re.MULTILINE)
    assert huella is not None, seco.stdout
    assert _reglas(ctx) == ctx.extras["antes"], "la corrida en seco escribió"
    aplicada = _psql(ctx, GUION, "principal=1", "aplicar=1", f"esperado={huella[1]}")
    assert aplicada.returncode == 0, aplicada.stderr
    assert "Reglas de Ambiental aprobadas. Conjuntos que cambian: 1." in aplicada.stdout, aplicada.stdout
    assert ctx.uno("SELECT estado FROM abet.conjunto_reglas WHERE conjunto_reglas_id = %s", ctx.extras["conjunto_amb"]) == "APROBADO"


def test_el_guion_de_la_aprobacion_sin_marca_o_con_otra_no_escribe(ctx: Escenario) -> None:
    """US-310. Una marca que no es preview ni production detiene la corrida aplicada sin escribir."""
    _base(ctx, "en V1_20 con la marca \"staging\" y la regla 3 de AMB en NO_SE_ADMITE", "staging",
          " y la regla 3 de AMB en NO_SE_ADMITE")
    corrida = _psql(ctx, GUION, "aplicar=1")
    assert corrida.returncode == 3, (corrida.returncode, corrida.stderr)
    assert "La base debe estar marcada con abet.entorno=preview" in corrida.stderr, corrida.stderr
    assert _reglas(ctx) == ctx.extras["antes"]
