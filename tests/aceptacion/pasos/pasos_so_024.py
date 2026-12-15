"""Pasos compartidos de parametro_so.feature y so_en_el_avance.feature (spec 024, US-311 y US-317), con pytest-bdd en español.

Los usan test_parametro_so_feature.py y test_so_en_el_avance_feature.py. Cada módulo los trae con «from .pasos_so_024 import *»,
porque un paso se registra en el módulo que lo define y pytest-bdd lo busca en el módulo del escenario. Por eso los pasos de este
archivo no llevan guion bajo al comienzo: el «import *» no trae los nombres que lo llevan.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la API, con el libro o el .zip que entrega, o con consultas a la
base desechable del escenario, y los esperados están escritos a mano desde el .feature. El mundo de 999001 es el de
tests/cargas_de_prueba.mundo_022() con los PI 4.1, 4.2, 5.1 y 5.2 y los SO 1 a 5 (AD-402), y el de 450010 es mundo_450010_024(), los dos
sobre la variante «varias» de conftest.py (450010 con dos SO, docente.varias y las secciones de 450002). Los datos son inventados
(estudiantes desde 99000001 y 99200000, cuentas de example.invalid) y la base es la copia del clúster desechable, nunca localhost:5432.

Los espías de la ruta (permisos.secciones_visibles, avance.etapas, analisis_curso.estado_del_curso, r17.generar, r18.armar y
rubrica.armar) llaman a la función real y solo anotan que la ruta la usó. «La ruta no abrió ninguna consulta a la base» se comprueba con
ellos, porque el guardián de la coordinación sí lee el rol de la cuenta antes de responder 403 o 422 (como en la 012), y lo que ningún
401, 403 ni 422 de forma debe leer son las secciones, las etapas, el estado del curso ni los libros.
"""

from __future__ import annotations

import io
import re
import sys
import zipfile
from typing import Any
from urllib.parse import unquote

import openpyxl
import pytest
from pytest_bdd import given, parsers, then, when

from abet_carga import analisis_curso, avance, r17, r18
from app import permisos
from app.configuracion import ERROR_INTERNO
from app.rutas import resumen_curso

Escenario = Any
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
COORD = "coordinacion.curso@example.invalid"
DOCENTE_VARIAS = "docente.varias@example.invalid"
CORREO = r"[a-z0-9.]+@example\.invalid"
PERIODO = "2026-2"
PIS_999001 = ("4.1", "4.2", "5.1", "5.2")
TIPO_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
LECTURAS_DEL_LIBRO = ("generar", "armar", "rubrica")


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def numeros_de(texto: str) -> list[str]:
    """Los números de sección de una enumeración como «901, 902 y 903»."""
    return re.findall(r"[0-9]{3}", texto)


def pis_de(texto: str) -> list[str]:
    """Los PI de una enumeración como «5.2, 4.1, 5.1 y 4.2», en el orden en que la escribe el .feature."""
    return re.findall(r"[0-9]\.[0-9]", texto)


def mundo_999001(ctx: Escenario, pis: tuple[str, ...] | list[str] = PIS_999001) -> dict[str, Any]:
    """El mundo de 999001 de la 024, que se crea la primera vez que alguien lo pide, con el plan de 2026-2 en el orden dado."""
    if "mundo_024" not in ctx.extras:
        ctx.crear_base("varias")
        ctx.extras["mundo_024"] = C.mundo_022(ctx.api.dueno, pis=tuple(pis), sos=C.SOS_999001_024)
    return ctx.extras["mundo_024"]


def mundo_450010(ctx: Escenario) -> dict[str, Any]:
    """La 410 y la 412 de 450010 con su carga PUBLICADA y el R-17 declarado de la 410 y la 412, sobre la variante «varias»."""
    if "mundo_450010" not in ctx.extras:
        if ctx.api is None:
            ctx.crear_base("varias")
        ctx.extras["mundo_450010"] = C.mundo_450010_024(ctx.api.dueno)
    return ctx.extras["mundo_450010"]


def plan_de(ctx: Escenario, asignatura: str) -> list[str]:
    """Los PI del plan de medición de la asignatura en 2026-2, ordenados, leídos de la base."""
    return [f[0] for f in ctx.filas(
        "SELECT p.codigo FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe"
        " ON pe.periodo_id = pm.periodo_id JOIN abet.pi p ON p.pi_id = pm.pi_id WHERE a.codigo = %s AND pe.codigo = %s"
        " ORDER BY p.codigo", asignatura, PERIODO)]


def espiar(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    """Espías que llaman a la función real y solo anotan que la ruta la usó."""
    lecturas: list[str] = []
    ctx.extras["lecturas"] = lecturas
    originales = {
        "secciones_visibles": (permisos, "secciones_visibles"), "etapas": (avance, "etapas"),
        "estado_del_curso": (analisis_curso, "estado_del_curso"), "generar": (r17, "generar"), "armar": (r18, "armar"),
        "rubrica": (resumen_curso.rubrica, "armar")}
    for nombre, (modulo, atributo) in originales.items():
        real = getattr(modulo, atributo)

        def espia(*argumentos: Any, _real: Any = real, _nombre: str = nombre, **opciones: Any) -> Any:
            lecturas.append(_nombre)
            return _real(*argumentos, **opciones)

        monkeypatch.setattr(modulo, atributo, espia)


def pedir(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str | None, ruta: str) -> Any:
    """GET de la ruta con la sesión de correo (o sin sesión si es None), con los espías puestos antes de iniciarla."""
    espiar(ctx, monkeypatch)
    cliente = ctx.sesion(correo) if correo is not None else ctx.api.cliente()
    ctx.extras["con_sesion"] = correo
    ctx.extras["conteos_antes"] = ctx.conteos()
    ctx.respuesta = cliente.get(ruta)
    return ctx.respuesta


def libro(contenido: bytes) -> openpyxl.Workbook:
    return openpyxl.load_workbook(io.BytesIO(contenido))


def valores(contenido: bytes) -> dict[str, list[list[Any]]]:
    return {h.title: [[c.value for c in fila] for fila in h.iter_rows()] for h in libro(contenido).worksheets}


def nombre_en_filename(ctx: Escenario) -> str:
    """El nombre de la cabecera Content-Disposition (filename), para un libro."""
    return re.fullmatch(r'attachment; filename="([^"]+)"', ctx.respuesta.headers["content-disposition"])[1]


def nombre_en_filename_estrella(ctx: Escenario) -> str:
    """El nombre que la cabecera entrega en filename*, decodificado de UTF-8 según RFC 5987."""
    cabecera = ctx.respuesta.headers["content-disposition"]
    coincidencia = re.fullmatch(r'attachment; filename="[^"]+"; filename\*=UTF-8\'\'(?P<n>[A-Za-z0-9%._-]+)', cabecera)
    assert coincidencia is not None, cabecera
    return unquote(coincidencia["n"], errors="strict")


def el_zip(ctx: Escenario) -> zipfile.ZipFile:
    assert ctx.respuesta is not None, "el escenario todavía no pidió nada"
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    return zipfile.ZipFile(io.BytesIO(ctx.respuesta.content))


def cuerpo_del_avance(ctx: Escenario) -> dict[str, Any]:
    assert ctx.respuesta is not None, "el escenario todavía no pidió nada"
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["cache-control"] == "no-store"
    return ctx.respuesta.json()


def seccion_del_avance(ctx: Escenario, asignatura: str, numero: str) -> dict[str, Any]:
    encontradas = [s for s in cuerpo_del_avance(ctx)["secciones"] if s["asignatura"]["codigo"] == asignatura and s["numero"] == numero]
    assert len(encontradas) == 1, f"la respuesta no trae una sola sección {numero} de {asignatura}"
    return encontradas[0]


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r"que 999001 mide los PI (?P<pis>[0-9.]+(?:, [0-9.]+)*(?: y [0-9.]+)?) en 2026-2"))
def dado_999001_mide(ctx: Escenario, pis: str) -> None:
    """Crea la base con el plan de 999001 en el orden del .feature, y comprueba el plan y los SO en la base."""
    pedidos = pis_de(pis)
    mundo_999001(ctx, pedidos)
    assert plan_de(ctx, "999001") == sorted(pedidos), "la base de prueba no trae el plan que dice el escenario"
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '999001'") == 3


@given(parsers.re(r"que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2"))
def dado_tres_secciones_completas(ctx: Escenario) -> None:
    m = mundo_999001(ctx)
    assert sorted(m["carga"]) == [501, 502, 503, 601] and sorted(m["r17"]) == [701, 702, 703, 801]
    # Tres cargas PUBLICADAS de 999001, cada una con la declaración vigente de su R-17, y el análisis del curso sin declarar todavía.
    assert ctx.uno("SELECT count(*) FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.asignatura a USING"
                   " (asignatura_id) WHERE a.codigo = '999001' AND c.estado = 'PUBLICADA'") == 3
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion d JOIN abet.carga c USING (carga_id) JOIN abet.seccion s USING"
                   " (seccion_id) JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '999001'") == 3
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 0


@given(parsers.re(r'que "(?P<correo>[^"]+)" declaró el análisis del curso y no cambió nada después'))
def dado_declaro_el_analisis(ctx: Escenario, correo: str) -> None:
    C.declarar_curso_024(ctx.api.dueno, mundo_999001(ctx), correo=correo)
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion") == 1
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given(parsers.re(r"que 999001 tiene tres secciones en 2026-2 con el R-17 completo y 999009 no tiene ninguna"))
def dado_tres_y_ninguna(ctx: Escenario) -> None:
    dado_tres_secciones_completas(ctx)
    assert [ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = %s", c)
            for c in ("999001", "999009")] == [3, 0]


@given(parsers.re(rf"(?P<correo>{CORREO}) con sesión"))
def dado_con_sesion(ctx: Escenario, correo: str) -> None:
    assert ctx.filas("SELECT activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [(True,)]
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given(parsers.re(rf"(?P<correo>{CORREO})"))
def dado_la_cuenta(ctx: Escenario, correo: str) -> None:
    """Una cuenta sola, como la celda «quien» de un Esquema: la cuenta inicia sesión."""
    dado_con_sesion(ctx, correo)


@given("una petición sin sesión")
def dado_sin_sesion(ctx: Escenario) -> None:
    ctx.extras["con_sesion"] = None


@given("la 410 de 450010 en 2026-2 con su R-17 listo")
def dado_410_lista(ctx: Escenario) -> None:
    m = mundo_450010(ctx)
    assert sorted(m["carga"]) == [410, 412]
    assert ctx.filas("SELECT estado FROM abet.carga WHERE carga_id = %s", m["carga"][410]) == [("PUBLICADA",)]
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", m["carga"][410]) == 1
    assert plan_de(ctx, "450010") == ["2.1", "2.2", "5.1"]


@given("que el plan de 999001 en 2026-2 trae además los PI 1.1 y 2.1 de la carrera IND, sin cargas de esa carrera")
def dado_plan_de_industrial(ctx: Escenario) -> None:
    m = mundo_999001(ctx)
    C.sembrar_industrial_022(ctx.api.dueno, m)
    assert ctx.uno("SELECT count(*) FROM abet.plan_medicion pm JOIN abet.carrera ca USING (carrera_id) JOIN abet.asignatura a"
                   " USING (asignatura_id) WHERE ca.codigo = 'IND' AND a.codigo = '999001'") == 2
    assert ctx.uno("SELECT count(*) FROM abet.carga c JOIN abet.carrera ca USING (carrera_id) WHERE ca.codigo = 'IND'") == 0


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(rf"(?P<correo>{CORREO}) pide GET (?P<ruta>/api/resumen-curso/r1[78]\.(?:zip|xlsx)\?\S*)"))
def cuando_pide_la_ruta_con_cuenta(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, correo: str, ruta: str) -> None:
    pedir(ctx, monkeypatch, correo, ruta)


@when(parsers.re(r"pide GET (?P<ruta>/api/resumen-curso/r1[78]\.(?:zip|xlsx)\?\S*)"))
def cuando_pide_la_ruta_con_la_cuenta_del_dado(ctx: Escenario, monkeypatch: pytest.MonkeyPatch, ruta: str) -> None:
    assert "con_sesion" in ctx.extras, "el escenario no dijo quién pide"
    pedir(ctx, monkeypatch, ctx.extras["con_sesion"], ruta)


# ---------------------------------------------------------------------------------------------------------------------
# Entonces: la respuesta
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"la respuesta es (?P<codigo>[0-9]{3}) con «(?P<detalle>[^»]+)»"))
def entonces_codigo_y_detalle(ctx: Escenario, codigo: str, detalle: str) -> None:
    assert ctx.respuesta.status_code == int(codigo), ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": detalle}


@then("la respuesta no trae Content-Disposition")
def entonces_sin_content_disposition(ctx: Escenario) -> None:
    assert "content-disposition" not in {k.lower() for k in ctx.respuesta.headers}


@then("la ruta no abrió ninguna consulta a la base")
def entonces_sin_consultas(ctx: Escenario) -> None:
    # El guardián lee el rol de la cuenta, y ninguna lectura de secciones, etapas, estado del curso ni libros se hizo.
    assert ctx.extras["lecturas"] == [], ctx.extras["lecturas"]
    assert ctx.conteos() == ctx.extras["conteos_antes"], "la ruta escribió en la base"


@then("la respuesta no trae un libro")
def entonces_sin_libro(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code != 200
    assert ctx.respuesta.headers["content-type"].startswith("application/json")
    assert ctx.respuesta.content[:2] != b"PK"
    assert "content-disposition" not in {k.lower() for k in ctx.respuesta.headers}


@then("las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff")
def entonces_cabeceras(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store"
    assert ctx.respuesta.headers["x-content-type-options"] == "nosniff"


@then(parsers.re(r"la respuesta es 200 con el tipo application/zip"))
def entonces_200_zip(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"] == "application/zip"
    assert zipfile.is_zipfile(io.BytesIO(ctx.respuesta.content))


@then(parsers.re(r"la respuesta es 200 con el tipo de un libro de Excel y el nombre (?P<nombre>R018_[0-9]+_[0-9-]+(?:_SO[0-9]+)?\.xlsx)"))
def entonces_200_libro(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"] == TIPO_XLSX
    assert ctx.respuesta.content[:2] == b"PK"
    assert nombre_en_filename(ctx) == nombre


@then(parsers.re(r"la respuesta es 200 y su nombre es «(?P<nombre>[^»]+)»"))
def entonces_200_y_su_nombre(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert nombre_en_filename(ctx) == nombre


@then(parsers.re(r"la respuesta es 200"))
def entonces_200(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
