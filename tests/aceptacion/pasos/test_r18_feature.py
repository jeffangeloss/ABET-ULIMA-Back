"""Pasos de r18_descarga.feature, r18_hojas.feature y r18_acciones_con_categorias.feature, la ruta 22 GET /api/resumen-curso/r18.xlsx
(spec 016, T033 a T035 y T039, y spec 017, T036, US-151).

El .feature manda. Cada escenario trabaja en una copia de la base desechable de la spec 016 (variante «doble_rol» de
conftest.py: los datos de 2026-2, 450004 sección 410 con su plan, direccion.amb con alcance de la carrera AMB y
coord.450010 con alcance de 450010), en el clúster desechable de tests/cluster_desechable.py y nunca en localhost:5432. Las
cargas PUBLICADA se arman con C.publicar() y las declaraciones con C.declarar(), o se suben por la ruta 5 cuando el
escenario nombra el export. Cada «Entonces» se comprueba con la respuesta de la API, con el libro que abre openpyxl y con la
base, sin dobles del sistema bajo prueba salvo los espías de lectura que no cambian lo que la ruta hace.

La ruta 20 es la referencia de las cifras de «Indicadores del curso», porque las dos salen de cifras_del_curso() (AD-177).
"""

from __future__ import annotations

import io
import json
import logging
import re
import sys
from pathlib import Path
from typing import Any

import pytest
from openpyxl import load_workbook
from openpyxl.workbook import Workbook
from pytest_bdd import given, parsers, scenario, then, when

import abet_carga
from abet_carga import categorias, r18
from app import permisos
from app.configuracion import ASIGNATURA_MAL_FORMADA, PERIODO_MAL_FORMADO
from app.rutas import resumen_curso

Escenario = Any
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
RAIZ = Path(__file__).resolve().parents[3]
DESCARGA = "specs/016-r18-y-doble-rol/aceptacion/r18_descarga.feature"
HOJAS = "specs/016-r18-y-doble-rol/aceptacion/r18_hojas.feature"
CATEGORIAS = "specs/017-clasificacion-y-sintesis/aceptacion/r18_acciones_con_categorias.feature"
RUTA = "/api/resumen-curso/r18.xlsx"
RUTA_20 = "/api/resumen-curso"
PERIODO = "2026-2"
PIS = ("5.1", "5.2", "5.3")
PIS_6 = ("4.1", "4.2", "4.3", "5.1", "5.2", "5.3")
MARCA = "PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera."
HOJAS_DEL_LIBRO = ["Curso", "Indicadores del curso", "Por sección", "Acciones de mejora", "Síntesis por PI", "Constancia"]
OCHO_CIFRAS = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
CORREO = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
DIRECCION = C.DIRECCION
COORD_450010 = C.COORD_450010
PALABRAS_DE_PERSONAS = ("Profesor Inventado", "declarada_por", "Responsable", "Plazo", "Revisado", "Aprobado")


@pytest.fixture(autouse=True)
def _base_r18(ctx: Escenario, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    """La base y la API de cada escenario, el espía de secciones_visibles y la captura del registro abet.api."""
    ctx.crear_base("doble_rol")
    ctx.configurar_api(PERIODO, C.BORRADOR, "0")
    ctx.extras["secciones_visibles"] = 0
    real = permisos.secciones_visibles

    def espia(*argumentos: Any, **opciones: Any) -> Any:
        ctx.extras["secciones_visibles"] += 1
        return real(*argumentos, **opciones)

    monkeypatch.setattr(permisos, "secciones_visibles", espia)
    caplog.set_level(logging.INFO, logger="abet.api")
    ctx.extras["caplog"] = caplog


# Escenarios de r18_descarga.feature

@scenario(DESCARGA, "La coordinación de la carrera descarga el R-18 de un curso con dos secciones publicadas")
def test_la_coordinacion_descarga_el_r18_de_un_curso_con_dos_secciones() -> None:
    """T033."""


@scenario(DESCARGA, "Un PROFESOR pide el R-18 y recibe 403 sin que la API lea ninguna sección")
def test_un_profesor_pide_el_r18_y_recibe_403() -> None:
    """T033."""


@scenario(DESCARGA, "Un curso fuera del alcance o sin cargas publicadas responde 409 con el mismo detail")
def test_un_curso_fuera_del_alcance_o_sin_cargas_responde_409() -> None:
    """T033."""


@scenario(DESCARGA, "Un pedido mal formado de la coordinación responde 422 después del 403")
def test_un_pedido_mal_formado_responde_422_despues_del_403() -> None:
    """T033."""


@scenario(DESCARGA, "La marca de propuesta se ve en cada hoja y en las propiedades del libro")
def test_la_marca_de_propuesta_se_ve_en_cada_hoja() -> None:
    """T034."""


@scenario(DESCARGA, "El sistema no agrega al libro códigos de estudiante, correos ni nombres de personas")
def test_el_libro_no_lleva_codigos_ni_correos_ni_nombres() -> None:
    """T034."""


@scenario(DESCARGA, "La descarga es de solo lectura y deja una línea de registro sin correos")
def test_la_descarga_es_de_solo_lectura_y_deja_una_linea_de_registro() -> None:
    """T033."""


@scenario(DESCARGA, "Un curso con cargas de dos carreras en el periodo no mezcla sus cifras")
def test_un_curso_con_cargas_de_dos_carreras_no_mezcla_sus_cifras() -> None:
    """T033."""


# Escenarios de r18_hojas.feature

@scenario(HOJAS, "La hoja de indicadores del curso trae las mismas cifras que la ruta 20")
def test_la_hoja_de_indicadores_trae_las_cifras_de_la_ruta_20() -> None:
    """T034."""


@scenario(HOJAS, "Un curso con seis PI trae sus seis PI en las hojas de indicadores, por sección y de acciones")
def test_un_curso_con_seis_pi_trae_sus_seis_pi_en_las_hojas() -> None:
    """BR-R18-04, cambio del 2026-12-07."""


@scenario(HOJAS, "Los niveles de las secciones suman los del curso en cada PI")
def test_los_niveles_de_las_secciones_suman_los_del_curso() -> None:
    """T034."""


@scenario(HOJAS, "Una sección sin carga aparece con el estado Sin carga y las cifras vacías")
def test_una_seccion_sin_carga_aparece_con_las_cifras_vacias() -> None:
    """T034."""


@scenario(HOJAS, "Un PI con distinto nivel esperado entre secciones deja vacío el logro del curso y lo conserva por sección")
def test_un_pi_con_distinto_nivel_esperado_deja_vacio_el_logro_del_curso() -> None:
    """T034."""


@scenario(HOJAS, "Un conjunto de reglas provisional marca los indicadores y la hoja del curso")
def test_un_conjunto_provisional_marca_los_indicadores() -> None:
    """T034."""


@scenario(HOJAS, "Entra solo la declaración vigente de cada carga")
def test_entra_solo_la_declaracion_vigente() -> None:
    """T035."""


@scenario(HOJAS, "Una sección sin declaración aparece como pendiente y su borrador no entra")
def test_una_seccion_sin_declaracion_aparece_como_pendiente() -> None:
    """T035."""


@scenario(HOJAS, "Un PI sin calificados no lleva acción")
def test_un_pi_sin_calificados_no_lleva_accion() -> None:
    """T035."""


@scenario(HOJAS, "El R-18 no inventa responsable, plazo ni estado, ni nombra a quien declara")
def test_el_r18_no_inventa_responsable_plazo_ni_estado() -> None:
    """T035."""


@scenario(HOJAS, "Una acción que empieza por un signo de fórmula sale como texto")
def test_una_accion_con_signo_de_formula_sale_como_texto() -> None:
    """T035."""


@scenario(HOJAS, "La constancia lista la carga, la carrera y el conjunto de reglas de cada sección incluida")
def test_la_constancia_lista_la_carga_la_carrera_y_el_conjunto() -> None:
    """T035."""


@scenario(HOJAS, "La constancia explica cada omisión con el motivo propio del R-18")
def test_la_constancia_explica_cada_omision() -> None:
    """T035."""


@scenario(HOJAS, "Dos descargas sin cambios dan las mismas celdas salvo la hora de generación")
def test_dos_descargas_dan_las_mismas_celdas() -> None:
    """T035."""


# Escenarios de r18_acciones_con_categorias.feature (spec 017, T036, US-151)

@scenario(CATEGORIAS, "La fila de acción trae las categorías con sus nombres")
def test_la_fila_de_accion_trae_las_categorias_con_sus_nombres() -> None:
    """T036, US-151."""


@scenario(CATEGORIAS, "Una declaración anterior a V1_17 dice «Sin clasificar»")
def test_una_declaracion_anterior_a_v1_17_dice_sin_clasificar() -> None:
    """T036, US-151."""


@scenario(CATEGORIAS, "Una sección pendiente deja vacías las dos columnas")
def test_una_seccion_pendiente_deja_vacias_las_dos_columnas() -> None:
    """T036, US-151."""


@scenario(CATEGORIAS, "Las columnas nuevas van al final y las anteriores no se mueven")
def test_las_columnas_nuevas_van_al_final() -> None:
    """T036, US-151."""


@scenario(CATEGORIAS, "La hoja sigue sin nombrar a quien declara")
def test_la_hoja_de_acciones_sigue_sin_nombrar_a_quien_declara() -> None:
    """T036, US-151."""


# Armado de la base de cada escenario

def _niveles(conteos: tuple[int, int, int, int]) -> list[int]:
    return [nivel for nivel, cantidad in enumerate(conteos, start=1) for _ in range(cantidad)]


def publicar(ctx: Escenario, numero: str, conteos: tuple[int, int, int, int] = (2, 3, 4, 2), *, asignatura: str = "450002",
             conjunto: str = C.BORRADOR, carrera: str = "AMB", declarar: bool = False, sin_53: bool = False,
             pis: tuple[str, ...] = PIS, categorias: dict[str, tuple[list[str], list[str]]] | None = None) -> int:
    """Carga PUBLICADA inventada de la sección con los mismos conteos por nivel en cada PI, y su declaración si se pide.

    sin_53 deja la columna del PI 5.3 sin evidencia en todas las filas. Los códigos son del rango 99 y distintos en cada
    sección, y el autor es el profesor de la sección si lo hay, o nadie.
    """
    desde = 99400000 + int(numero) * 100
    filas = [C.Fila(2 + i, str(desde + i), tuple(None if (sin_53 and pi == "5.3") else nivel for pi in pis))
             for i, nivel in enumerate(_niveles(conteos))]
    carga = C.publicar(ctx.api.dueno, asignatura=asignatura, numero=numero, pis=pis, filas=filas, conjunto=conjunto,
                       carrera=carrera, nombre_archivo=f"r18_{asignatura}_{numero}.xlsx", subida_por=None)
    ctx.extras.setdefault("cargas", {})[numero] = carga
    if declarar:
        C.declarar(ctx.api.dueno, carga, correo=A.DOCENTE_410, categorias=categorias)
    return carga


def _cuenta(ctx: Escenario, correo: str) -> None:
    """Inicia la sesión de la cuenta, que la base de la spec 016 ya trae, y la deja como la de «la coordinación»."""
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


def pedir(ctx: Escenario, periodo: str | None, asignatura: str | None, correo: str | None = None) -> Any:
    """GET de la ruta 22 con la sesión de la cuenta actual, y el libro abierto si la respuesta es un libro."""
    correo = correo or ctx.extras["con_sesion"]
    parametros = {clave: valor for clave, valor in (("periodo", periodo), ("asignatura", asignatura)) if valor is not None}
    ctx.respuesta = ctx.sesion(correo).get(RUTA, params=parametros)
    ctx.extras["libro"] = None
    if ctx.respuesta.status_code == 200 and ctx.respuesta.headers["content-type"].startswith(A.XLSX):
        ctx.extras["libro"] = load_workbook(io.BytesIO(ctx.respuesta.content))
    return ctx.respuesta


def libro(ctx: Escenario) -> Workbook:
    assert ctx.extras.get("libro") is not None, f"la respuesta no es un libro: {ctx.respuesta.status_code} {ctx.respuesta.text[:200]}"
    return ctx.extras["libro"]


def tabla(libro_: Workbook, hoja: str) -> list[dict[str, Any]]:
    """Filas de una hoja con tabla, cada una como dict de su encabezado de la fila 2."""
    filas = list(libro_[hoja].iter_rows(values_only=True))
    encabezado = filas[1]
    return [dict(zip(encabezado, fila, strict=False)) for fila in filas[2:] if any(c is not None for c in fila)]


def valores(libro_: Workbook) -> list[tuple[str, Any]]:
    """Cada valor no vacío de cada hoja, con el nombre de la hoja."""
    return [(hoja.title, celda.value) for hoja in libro_.worksheets for fila in hoja.iter_rows() for celda in fila
            if celda.value is not None]


def todas_las_celdas(libro_: Workbook) -> dict[tuple[str, str], Any]:
    return {(hoja.title, celda.coordinate): celda.value for hoja in libro_.worksheets for fila in hoja.iter_rows()
            for celda in fila if celda.value is not None}


# Dados de r18_descarga.feature

@given(parsers.re(r'que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y su declaración vigente'))
def _una_publicada_con_declaracion(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True)


@given(parsers.re(r'que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y declaración vigente en sus seis PI, del 4\.1 al 5\.3'))
def _seis_pi_con_declaracion(ctx: Escenario) -> None:
    C.plan(ctx.api.dueno, "450002", PIS_6)
    publicar(ctx, "410", declarar=True, pis=PIS_6)


@given(parsers.re(r'que 450002 tiene en 2026-2 las secciones 410 y 411 con carga PUBLICADA y su declaración vigente'))
def _dos_publicadas_con_declaracion(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True)
    publicar(ctx, "411", (1, 4, 3, 3), declarar=True)


@given(parsers.re(r'que 450002 tiene en 2026-2 las secciones 410 y 411 con carga PUBLICADA'))
def _dos_publicadas(ctx: Escenario) -> None:
    publicar(ctx, "410")
    publicar(ctx, "411", (1, 4, 3, 3))


@given(parsers.re(r'que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y 450003 tiene la sección 410 sin carga PUBLICADA'))
def _una_publicada_y_otro_curso_sin_carga(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True)
    C.seccion(ctx.api.dueno, "450003", "410")


@given(parsers.re(r'que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y la 411 sin carga'))
def _una_publicada_y_una_sin_carga(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True)
    C.seccion(ctx.api.dueno, "450002", "411")


@given(parsers.re(r'que 450002 tiene en 2026-2 una carga PUBLICADA de AMB y otra de una segunda carrera inventada'))
def _dos_carreras(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True)
    # La segunda carrera es Ingeniería Industrial, con su borrador de reglas. Su carga de la 411 no tiene columnas, porque el plan
    # de 450002 existe solo para AMB, y pasa a PUBLICADA con una fila aceptada, que es lo único que el 409 mira.
    carga = C.publicar(ctx.api.dueno, asignatura="450002", numero="411", pis=(), filas=[], carrera="IND", estado="RECHAZADA",
                       rechazos_de_fila=[(2, None, "NIVEL_FUERA_DE_ESCALA")], nombre_archivo="r18_450002_411_segunda_carrera.xlsx", subida_por=None)
    ctx.api.dueno.execute("UPDATE abet.carga SET estado = 'PUBLICADA', filas_aceptadas = 1, filas_rechazadas = 0"
                          " WHERE carga_id = %s", (carga,))
    assert ctx.uno("SELECT c.codigo FROM abet.carga g JOIN abet.carrera c USING (carrera_id)"
                   " WHERE g.carga_id = %s", carga) == "IND"


@given(parsers.re(r'un R-18 de 450002 del 2026-2 descargado por "(?P<correo>[^"]+)"'))
def _r18_descargado(ctx: Escenario, correo: str) -> None:
    publicar(ctx, "410", declarar=True)
    publicar(ctx, "411", (1, 4, 3, 3), declarar=True)
    ctx.extras["con_sesion"] = correo
    assert pedir(ctx, PERIODO, "450002", correo).status_code == 200, ctx.respuesta.text


@given(parsers.re(r'un R-18 de 450002 del 2026-2 armado con "(?P<uno>[^"]+)" y "(?P<otro>[^"]+)"'))
def _r18_con_dos_exports(ctx: Escenario, uno: str, otro: str) -> None:
    for correo, nombre, numero in ((A.DOCENTE_410, uno, "410"), ("docente411@example.invalid", otro, "411")):
        respuesta = ctx.subir(correo, ctx.de_inventados(nombre), nombre, numero)
        assert respuesta.status_code == 201, respuesta.text
        assert ctx.cuerpo()["estado"] == "PUBLICADA", ctx.cuerpo()
        C.declarar(ctx.api.dueno, ctx.cuerpo()["carga_id"], correo=correo)
    ctx.extras["con_sesion"] = DIRECCION
    assert pedir(ctx, PERIODO, "450002", DIRECCION).status_code == 200, ctx.respuesta.text


# Cuando de r18_descarga.feature

@when(parsers.re(r'pide GET /api/resumen-curso/r18\.xlsx con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def _pide_el_r18(ctx: Escenario, periodo: str, asignatura: str) -> None:
    ctx.extras["pedido"] = (periodo, asignatura)
    pedir(ctx, periodo, asignatura)


# Entonces de r18_descarga.feature

@then(parsers.re(r'la respuesta es 200 con el tipo de un libro de Excel'))
def _es_un_libro(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert ctx.respuesta.headers["content-type"].startswith(A.XLSX)
    assert ctx.respuesta.content[:2] == b"PK"


@then(parsers.re(r'la cabecera Content-Disposition trae attachment y el nombre (?P<nombre>R018_[0-9]+_[0-9]{4}-[12]_PROPUESTA\.xlsx)'))
def _content_disposition(ctx: Escenario, nombre: str) -> None:
    assert ctx.respuesta.headers["content-disposition"] == f'attachment; filename="{nombre}"'


@then(parsers.re(r'las cabeceras traen Cache-Control no-store y X-Content-Type-Options nosniff'))
def _cabeceras(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store"
    assert ctx.respuesta.headers["x-content-type-options"] == "nosniff"


@then(parsers.re(r'el libro trae las hojas «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora», «Síntesis por PI» y «Constancia», en ese orden'))
def _las_hojas(ctx: Escenario) -> None:
    assert libro(ctx).sheetnames == HOJAS_DEL_LIBRO


@then(parsers.re(r'la respuesta es 403 con el código SOLO_COORDINACION y el detail «(?P<detail>[^»]+)»'))
def _es_403(ctx: Escenario, detail: str) -> None:
    assert ctx.respuesta.status_code == 403 and ctx.respuesta.json() == {"detail": detail}
    assert detail == permisos.SOLO_COORDINACION
    assert ctx.respuesta.headers["cache-control"] == "no-store" and "content-disposition" not in ctx.respuesta.headers


@then(parsers.re(r'la API no llama a permisos\.secciones_visibles'))
def _no_llama_a_secciones_visibles(ctx: Escenario) -> None:
    assert ctx.extras["secciones_visibles"] == 0
    assert "evento=descarga_r18" not in ctx.extras["caplog"].text


CODIGOS_409 = {"SIN_R18_LISTO": resumen_curso.SIN_R18_LISTO, "CURSO_DE_VARIAS_CARRERAS": resumen_curso.CURSO_DE_VARIAS_CARRERAS}


@then(parsers.re(r'la respuesta es 409 con el código (?P<codigo>SIN_R18_LISTO|CURSO_DE_VARIAS_CARRERAS) y el detail «(?P<detail>[^»]+)»(?: \(propuesta\))?'))
def _es_409(ctx: Escenario, codigo: str, detail: str) -> None:
    assert ctx.respuesta.status_code == 409, ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": detail} and CODIGOS_409[codigo] == detail
    assert "content-disposition" not in ctx.respuesta.headers


@then(parsers.re(r'la respuesta no dice si el curso tiene secciones'))
def _no_dice_si_hay_secciones(ctx: Escenario) -> None:
    # Todo el cuerpo es el detail único, igual para un curso sin alcance y para uno con secciones sin carga publicada.
    cuerpo = ctx.respuesta.json()
    assert list(cuerpo) == ["detail"] and not re.search(r"[0-9]", cuerpo["detail"].replace("R-18", ""))
    assert cuerpo == {"detail": resumen_curso.SIN_R18_LISTO}


@then(parsers.re(r'la respuesta es 422 con el código (?P<codigo>PERIODO_MAL_FORMADO|ASIGNATURA_MAL_FORMADA)'))
def _es_422(ctx: Escenario, codigo: str) -> None:
    esperado = {"PERIODO_MAL_FORMADO": PERIODO_MAL_FORMADO, "ASIGNATURA_MAL_FORMADA": ASIGNATURA_MAL_FORMADA}[codigo]
    assert ctx.respuesta.status_code == 422 and ctx.respuesta.json() == {"detail": esperado}


@when(parsers.re(r'openpyxl abre el libro'))
def _abre_el_libro(ctx: Escenario) -> None:
    libro(ctx)


@then(parsers.re(r'la celda A1 de cada hoja dice «(?P<marca>[^»]+)»'))
def _a1_de_cada_hoja(ctx: Escenario, marca: str) -> None:
    assert marca == MARCA
    assert [hoja["A1"].value for hoja in libro(ctx).worksheets] == [MARCA] * 6


@then(parsers.re(r'las cabeceras de cada tabla empiezan en la fila 2 o más abajo'))
def _cabeceras_desde_la_fila_2(ctx: Escenario) -> None:
    for hoja in libro(ctx).worksheets:
        assert hoja["A1"].value == MARCA
        assert [c.value for c in hoja[2]][0] is not None, f"«{hoja.title}» no tiene su cabecera en la fila 2"
        assert all(c.value is None for c in hoja[1][1:]), f"«{hoja.title}» trae algo más en la fila 1"


@then(parsers.re(r'el título y el asunto de las propiedades del libro dicen «(?P<texto>[^»]+)»'))
def _propiedades(ctx: Escenario, texto: str) -> None:
    propiedades = libro(ctx).properties
    assert propiedades.title == texto and propiedades.subject == texto


@when(parsers.re(r'se leen todas las celdas de todas las hojas'))
def _se_leen_las_celdas(ctx: Escenario) -> None:
    ctx.extras["celdas"] = valores(libro(ctx))
    assert ctx.extras["celdas"]


@then(parsers.re(r'ninguna celda que escribe el sistema tiene un número de ocho cifras seguidas ni un correo'))
def _sin_ocho_cifras_ni_correos(ctx: Escenario) -> None:
    for hoja, valor in ctx.extras["celdas"]:
        texto = str(valor)
        assert not OCHO_CIFRAS.search(texto), f"{hoja}: una celda trae ocho cifras seguidas"
        assert not CORREO.search(texto), f"{hoja}: una celda trae un correo"


@then(parsers.re(r'ninguna celda tiene un nombre de profesor ni una columna declarada_por'))
def _sin_nombres(ctx: Escenario) -> None:
    nombres = [n for (n,) in ctx.filas("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    assert nombres
    for hoja, valor in ctx.extras["celdas"]:
        texto = str(valor)
        assert not any(nombre in texto for nombre in nombres), f"{hoja}: una celda trae un nombre de persona"
        assert "declarada_por" not in texto and "Profesor Inventado" not in texto


@then(parsers.re(r'la ruta lee en una sola transacción REPEATABLE READ y READ ONLY'))
def _una_sola_transaccion(ctx: Escenario, monkeypatch: pytest.MonkeyPatch) -> None:
    visto: dict[str, str] = {}
    real = r18.armar

    def espia(conexion: Any, *argumentos: Any, **opciones: Any) -> Any:
        visto["solo_lectura"] = conexion.execute("SHOW transaction_read_only").fetchone()[0]
        visto["aislamiento"] = conexion.execute("SHOW transaction_isolation").fetchone()[0]
        return real(conexion, *argumentos, **opciones)

    monkeypatch.setattr(r18, "armar", espia)
    # La descarga del «Cuando» ya dejó su línea, y la nueva pedida es la única que el paso siguiente revisa.
    ctx.extras["caplog"].clear()
    periodo, asignatura = ctx.extras["pedido"]
    assert pedir(ctx, periodo, asignatura).status_code == 200
    assert visto == {"solo_lectura": "on", "aislamiento": "repeatable read"}


@then(parsers.re(r'el registro abet\.api tiene una línea WARNING con evento=descarga_r18, su usuario_id, el periodo, la '
                 r'asignatura y las secciones incluidas y omitidas'))
def _linea_de_registro(ctx: Escenario) -> None:
    registros = [r for r in ctx.extras["caplog"].records if "evento=descarga_r18" in r.getMessage()]
    assert len(registros) == 1 and registros[0].levelno == logging.WARNING and registros[0].name == "abet.api"
    linea = registros[0].getMessage()
    usuario_id = ctx.usuario_id(ctx.extras["con_sesion"])
    for fragmento in (f"usuario_id={usuario_id}", f"periodo={PERIODO}", "asignatura=450002", "incluidas=410", "omitidas=411"):
        assert fragmento in linea, linea
    ctx.extras["linea"] = linea


@then(parsers.re(r'la línea no tiene correos ni nombres'))
def _linea_sin_personas(ctx: Escenario) -> None:
    linea = ctx.extras["linea"]
    assert not CORREO.search(linea) and "Profesor Inventado" not in linea and "direccion" not in linea


# Dados, cuando y entonces de r18_hojas.feature

@given(parsers.re(r'que 450002 tiene en 2026-2 la sección 410 con los niveles 1, 2, 4 y 4 en el PI 5\.1 y la 411 con 2, 2, 1 y 1'))
def _niveles_del_pi_5_1(ctx: Escenario) -> None:
    # NIVEL_ESPERADO 3 es lo que da 10 logrados de 17 calificados (niveles 3 y 4: 8 de la 410 y 2 de la 411).
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-N3", nivel_esperado=3, meta_logro=0.70)
    publicar(ctx, "410", (1, 2, 4, 4), conjunto="R-PRUEBA-N3")
    publicar(ctx, "411", (2, 2, 1, 1), conjunto="R-PRUEBA-N3")


@given(parsers.re(r'que la carga de la sección 410 de 450002 usa un conjunto con nivel esperado 3 y la de la 411 uno con nivel esperado 2'))
def _niveles_esperados_distintos(ctx: Escenario) -> None:
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-N3", nivel_esperado=3, meta_logro=0.70)
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-N2", nivel_esperado=2, meta_logro=0.70)
    publicar(ctx, "410", (1, 2, 4, 4), conjunto="R-PRUEBA-N3")
    publicar(ctx, "411", (2, 2, 1, 1), conjunto="R-PRUEBA-N2")


@given(parsers.re(r'que la carga de la sección 410 de 450002 usa un conjunto de reglas que no está APROBADO con sus tres parámetros DEFINIDOS'))
def _conjunto_provisional(ctx: Escenario) -> None:
    C.conjunto_aprobado(ctx.api.dueno, "R-PRUEBA-NO-APROBADO", aprobado=False)
    publicar(ctx, "410", conjunto="R-PRUEBA-NO-APROBADO")
    assert ctx.uno("SELECT bool_or(provisional) FROM abet.v_r17_por_pi WHERE carga_id = %s", ctx.extras["cargas"]["410"])


@given(parsers.re(r'que la carga de la sección 410 de 450002 tiene dos declaraciones y la segunda cambia la acción del PI 5\.1'))
def _dos_declaraciones(ctx: Escenario) -> None:
    carga = publicar(ctx, "410", declarar=True)
    textos = {"5.1": ("Causa de la segunda declaración del PI 5.1.", "Acción de la segunda declaración del PI 5.1.")}
    ctx.extras["segunda"] = (C.declarar(ctx.api.dueno, carga, textos, correo=A.DOCENTE_410), textos["5.1"])


@given(parsers.re(r'que la carga de la sección 411 de 450002 está PUBLICADA con un borrador guardado y sin declaración'))
def _con_borrador_sin_declaracion(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True)
    carga = publicar(ctx, "411", (1, 4, 3, 3))
    autor = C.usuario(ctx.api.dueno, "docente411@example.invalid")
    ctx.api.dueno.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)", (carga, autor))
    ctx.api.dueno.execute(
        "INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion)"
        " SELECT %s, pi_id, 'Texto reservado del borrador de prueba.', 'Acción reservada del borrador de prueba.'"
        " FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = '5.1'", (carga, carga))
    assert ctx.cuenta("mejora_borrador_pi", "carga_id = %s", carga) == 1


@given(parsers.re(r'que la carga de la sección 410 de 450002 tiene la columna del PI 5\.3 vacía en todas las filas y su declaración vigente'))
def _pi_sin_calificados(ctx: Escenario) -> None:
    publicar(ctx, "410", sin_53=True, declarar=True)


@given(parsers.re(r'que la declaración vigente de la sección 410 de 450002 trae en el PI 5\.1 la acción «(?P<signo>[=+@-])SUMA\(A1:A9\) revisar la rúbrica»'))
def _accion_con_signo(ctx: Escenario, signo: str) -> None:
    carga = publicar(ctx, "410")
    accion = f"{signo}SUMA(A1:A9) revisar la rúbrica"
    C.declarar(ctx.api.dueno, carga, {"5.1": ("Causa de prueba del PI 5.1.", accion)}, correo=A.DOCENTE_410)
    ctx.extras["accion"] = accion


@given(parsers.re(r'que 450002 tiene en 2026-2 la sección 410 con carga PUBLICADA y declaración, la 411 sin carga y la 412 con carga PUBLICADA sin declaración'))
def _con_omisiones(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True)
    C.seccion(ctx.api.dueno, "450002", "411")
    publicar(ctx, "412", (1, 4, 3, 3))


@when(parsers.re(r'la coordinación descarga el R-18 de 450002 y pide GET /api/resumen-curso de 450002 en el mismo periodo'))
def _descarga_y_pide_la_ruta_20(ctx: Escenario) -> None:
    _cuenta(ctx, DIRECCION)
    assert pedir(ctx, PERIODO, "450002").status_code == 200, ctx.respuesta.text
    ruta_20 = ctx.sesion(DIRECCION).get(RUTA_20, params={"periodo": PERIODO, "asignatura": "450002"})
    assert ruta_20.status_code == 200
    ctx.extras["ruta_20"] = ruta_20.json()


@when(parsers.re(r'la coordinación descarga el R-18 de 450002'))
def _descarga(ctx: Escenario) -> None:
    _cuenta(ctx, DIRECCION)
    assert pedir(ctx, PERIODO, "450002").status_code == 200, ctx.respuesta.text


@when(parsers.re(r'la coordinación descarga dos veces el R-18 de 450002 sin subir ni declarar entre las dos'))
def _descarga_dos_veces(ctx: Escenario) -> None:
    _cuenta(ctx, DIRECCION)
    assert pedir(ctx, PERIODO, "450002").status_code == 200
    ctx.extras["primero"] = libro(ctx)
    assert pedir(ctx, PERIODO, "450002").status_code == 200
    ctx.extras["segundo"] = libro(ctx)


def si_no(valor: bool | None) -> str | None:
    return None if valor is None else ("Sí" if valor else "No")


@then(parsers.re(r'cada fila de «Indicadores del curso» trae, para su SO y su PI, los niveles 1 a 4, sin evidencia, total, calificados, '
                 r'logrados, logro sobre calificados, en la meta y los tres conteos de secciones de la ruta 20'))
def _indicadores_como_la_ruta_20(ctx: Escenario) -> None:
    filas = tabla(libro(ctx), "Indicadores del curso")
    indicadores = ctx.extras["ruta_20"]["indicadores"]
    assert len(filas) == len(indicadores) == 3
    for fila, i in zip(filas, indicadores, strict=True):
        curso, conteo = i["curso"], i["conteo_secciones"]
        esperado = {
            "SO": i["so"], "PI": i["pi"], "Nivel esperado": i["nivel_esperado"], "Meta (%)": i["meta_pct"],
            "Nivel 1": curso["estudiantes_por_nivel"][0], "Nivel 2": curso["estudiantes_por_nivel"][1],
            "Nivel 3": curso["estudiantes_por_nivel"][2], "Nivel 4": curso["estudiantes_por_nivel"][3],
            "Sin evidencia": curso["sin_evidencia"], "Total": curso["total"], "Calificados": curso["calificados"],
            "Logrados": curso["logrados"], "Logro sobre calificados (%)": curso["pct_sobre_calificados"],
            "En la meta": si_no(curso["en_meta"]), "Secciones en la meta": conteo["en_meta"],
            "Secciones debajo de la meta": conteo["debajo_de_la_meta"], "Secciones sin dato": conteo["sin_dato"],
            "Provisional": si_no(i["provisional"]),
        }
        assert {k: fila[k] for k in esperado} == esperado, (i["pi"], fila)


@then(parsers.re(r'«Indicadores del curso», «Por sección» y «Acciones de mejora» traen una fila por cada uno de los seis PI, '
                 r'en el orden de SO y PI'))
def _seis_pi_en_tres_hojas(ctx: Escenario) -> None:
    for hoja in ("Indicadores del curso", "Por sección", "Acciones de mejora"):
        # «Por sección» y «Acciones de mejora» traen además la 411 sin carga, que esta prueba no mira.
        filas = [f for f in tabla(libro(ctx), hoja) if f.get("Sección", "410") == "410"]
        assert [(f["SO"], f["PI"]) for f in filas] == [(int(pi[0]), pi) for pi in PIS_6], hoja


@then(parsers.re(r'el orden de las filas es el de la ruta 20, por SO y por PI'))
def _orden_de_la_ruta_20(ctx: Escenario) -> None:
    filas = tabla(libro(ctx), "Indicadores del curso")
    assert [(f["SO"], f["PI"]) for f in filas] == [(i["so"], i["pi"]) for i in ctx.extras["ruta_20"]["indicadores"]]
    assert [(f["SO"], f["PI"]) for f in filas] == sorted((f["SO"], f["PI"]) for f in filas)


@then(parsers.re(r'la fila del PI 5\.1 de «Indicadores del curso» trae los niveles 3, 4, 5 y 5, con 10 logrados de 17 calificados y logro 58\.8'))
def _fila_del_5_1(ctx: Escenario) -> None:
    [fila] = [f for f in tabla(libro(ctx), "Indicadores del curso") if f["PI"] == "5.1"]
    assert [fila[f"Nivel {n}"] for n in (1, 2, 3, 4)] == [3, 4, 5, 5]
    assert (fila["Logrados"], fila["Calificados"], fila["Logro sobre calificados (%)"]) == (10, 17, 58.8)


@then(parsers.re(r'la suma de los niveles 1 a 4 de las dos secciones en «Por sección» es igual a la del curso en cada PI'))
def _suma_de_secciones(ctx: Escenario) -> None:
    curso = {f["PI"]: [f[f"Nivel {n}"] for n in (1, 2, 3, 4)] for f in tabla(libro(ctx), "Indicadores del curso")}
    secciones = tabla(libro(ctx), "Por sección")
    assert len(secciones) == 6
    for pi, niveles in curso.items():
        suma = [sum(f[f"Nivel {n}"] for f in secciones if f["PI"] == pi) for n in (1, 2, 3, 4)]
        assert suma == niveles, pi


@then(parsers.re(r'«Por sección» trae en cada PI la fila de la sección 411 con el estado «Sin carga» y las cifras vacías'))
def _seccion_sin_carga(ctx: Escenario) -> None:
    filas = [f for f in tabla(libro(ctx), "Por sección") if f["Sección"] == "411"]
    assert [f["PI"] for f in filas] == list(PIS)
    for fila in filas:
        assert fila["Estado"] == "Sin carga"
        cifras = [v for k, v in fila.items() if k not in ("SO", "PI", "Sección", "Estado")]
        assert cifras and all(v is None for v in cifras), fila


@then(parsers.re(r'la columna «Secciones sin dato» de «Indicadores del curso» vale 1 en cada PI'))
def _sin_dato_vale_1(ctx: Escenario) -> None:
    assert [f["Secciones sin dato"] for f in tabla(libro(ctx), "Indicadores del curso")] == [1, 1, 1]


@then(parsers.re(r'la fila de cada PI de «Indicadores del curso» deja vacías «Logrados», «Logro sobre calificados \(%\)» y «En la meta»'))
def _curso_sin_logro(ctx: Escenario) -> None:
    filas = tabla(libro(ctx), "Indicadores del curso")
    assert len(filas) == 3
    for fila in filas:
        assert (fila["Logrados"], fila["Logro sobre calificados (%)"], fila["En la meta"]) == (None, None, None)
        assert fila["Calificados"] == 17 and fila["Nivel esperado"] is None


@then(parsers.re(r'«Por sección» trae el logro y la meta de cada sección por separado'))
def _logro_por_seccion(ctx: Escenario) -> None:
    filas = tabla(libro(ctx), "Por sección")
    assert len(filas) == 6
    for fila in filas:
        assert fila["Logro sobre calificados (%)"] is not None and fila["Meta (%)"] == 70.0 and fila["En la meta"] in ("Sí", "No")
    assert {f["Sección"]: f["Nivel esperado"] for f in filas} == {"410": 3, "411": 2}


@then(parsers.re(r'la columna «Provisional» de «Indicadores del curso» dice «Sí» en cada PI'))
def _provisional_en_cada_pi(ctx: Escenario) -> None:
    assert [f["Provisional"] for f in tabla(libro(ctx), "Indicadores del curso")] == ["Sí"] * 3


@then(parsers.re(r'la hoja «Curso» dice «Sí» en «Indicadores provisionales»'))
def _curso_provisional(ctx: Escenario) -> None:
    assert {f["Campo"]: f["Valor"] for f in tabla(libro(ctx), "Curso")}["Indicadores provisionales"] == "Sí"


@then(parsers.re(r'«Acciones de mejora» trae en el PI 5\.1 de la sección 410 solo la causa y la acción de la segunda declaración, con su tipo, su logro, su meta y su semáforo'))
def _solo_la_vigente(ctx: Escenario) -> None:
    declaracion_id, (causa, accion) = ctx.extras["segunda"]
    filas = [f for f in tabla(libro(ctx), "Acciones de mejora") if f["PI"] == "5.1" and f["Sección"] == "410"]
    assert len(filas) == 1
    fila = filas[0]
    assert (fila["Causa"], fila["Acción"]) == (causa, accion) and fila["Estado de la declaración"] == "Vigente"
    [(tipo, logro, meta, semaforo)] = ctx.filas(
        "SELECT d.tipo, d.logro_pct, d.meta_pct, d.semaforo FROM abet.mejora_declaracion_pi d JOIN abet.pi p USING (pi_id)"
        " WHERE d.declaracion_id = %s AND p.codigo = '5.1'", declaracion_id)
    assert fila["Tipo"] == {"OPORTUNIDAD_MEJORA": "Oportunidad de mejora", "BUENA_PRACTICA": "Buena práctica"}[tipo]
    assert (fila["Logro declarado (%)"], fila["Meta declarada (%)"], fila["Semáforo"]) == (
        float(logro) if logro is not None else None, float(meta) if meta is not None else None, semaforo)
    assert not any("Causa de prueba del PI 5.1" == f["Causa"] for f in tabla(libro(ctx), "Acciones de mejora")
                   if f["Sección"] == "410" and f["PI"] == "5.1")


@then(parsers.re(r'«Acciones de mejora» trae una fila de la sección 411 con «Estado de la declaración» igual a «Pendiente», sin causa ni acción'))
def _pendiente(ctx: Escenario) -> None:
    filas = [f for f in tabla(libro(ctx), "Acciones de mejora") if f["Sección"] == "411"]
    assert len(filas) == 1
    assert filas[0]["Estado de la declaración"] == "Pendiente" and filas[0]["Causa"] is None and filas[0]["Acción"] is None


@then(parsers.re(r'ninguna celda del libro trae el texto del borrador'))
def _sin_el_borrador(ctx: Escenario) -> None:
    assert not any("reservad" in str(valor) for _, valor in valores(libro(ctx)))


@then(parsers.re(r'«Acciones de mejora» no trae fila del PI 5\.3 de la sección 410, como pide BR-MEJORA-04'))
def _sin_fila_del_5_3(ctx: Escenario) -> None:
    filas = [f for f in tabla(libro(ctx), "Acciones de mejora") if f["Sección"] == "410"]
    assert filas and {f["PI"] for f in filas} == {"5.1", "5.2"}


@then(parsers.re(r'ninguna hoja tiene las columnas «Responsable», «Plazo», «Revisado», «Aprobado» ni «declarada_por»'))
def _sin_columnas_inventadas(ctx: Escenario) -> None:
    for hoja in libro(ctx).worksheets:
        for fila in hoja.iter_rows(values_only=True):
            for valor in fila:
                assert valor not in PALABRAS_DE_PERSONAS[1:], (hoja.title, valor)
    encabezados = list(next(libro(ctx)["Acciones de mejora"].iter_rows(min_row=2, max_row=2, values_only=True)))
    assert "Estado de la declaración" in encabezados and "Estado" not in encabezados


@then(parsers.re(r'la celda de esa acción en «Acciones de mejora» tiene el tipo de dato texto y el mismo texto'))
def _celda_de_texto(ctx: Escenario) -> None:
    hoja = libro(ctx)["Acciones de mejora"]
    encabezado = [c.value for c in hoja[2]]
    columna = encabezado.index("Acción") + 1
    celdas = [hoja.cell(row=n, column=columna) for n in range(3, hoja.max_row + 1)
              if hoja.cell(row=n, column=columna).value == ctx.extras["accion"]]
    assert len(celdas) == 1
    assert celdas[0].data_type == "s" and celdas[0].value == ctx.extras["accion"]


@then(parsers.re(r'openpyxl no la lee como fórmula'))
def _no_es_formula(ctx: Escenario) -> None:
    hoja = libro(ctx)["Acciones de mejora"]
    for fila in hoja.iter_rows():
        for celda in fila:
            assert celda.data_type != "f", celda.coordinate


def filas_de_constancia(libro_: Workbook) -> list[dict[str, Any]]:
    """La tabla de secciones de «Constancia», que empieza en la fila cuya columna A dice «Sección»."""
    filas = list(libro_["Constancia"].iter_rows(values_only=True))
    [inicio] = [n for n, fila in enumerate(filas) if fila[0] == "Sección"]
    encabezado = filas[inicio]
    return [dict(zip(encabezado, fila, strict=False)) for fila in filas[inicio + 1:] if fila[0] is not None]


@then(parsers.re(r'«Constancia» trae una fila por sección con su carga_id, la carrera de la carga y el código del conjunto de reglas'))
def _constancia_por_seccion(ctx: Escenario) -> None:
    filas = {f["Sección"]: f for f in filas_de_constancia(libro(ctx))}
    assert set(filas) == {"410", "411"}
    for numero, fila in filas.items():
        assert fila["Carga"] == ctx.extras["cargas"][numero]
        assert fila["Carrera"] == "AMB" and fila["Conjunto de reglas"] == C.BORRADOR and fila["Motivo"] is None


@then(parsers.re(r'dice que las cifras salen de «R-17 de la carga publicada de cada sección» y la versión de la API del archivo VERSION'))
def _origen_y_version(ctx: Escenario) -> None:
    # Cambio del 2026-12-10 (T162 de la spec 020). El origen se dice con palabras y el nombre de la vista ya no sale.
    textos = [str(v) for h, v in valores(libro(ctx)) if h == "Constancia"]
    assert "R-17 de la carga publicada de cada sección" in textos
    assert not any("abet.v_r17_por_pi" in t for t in textos)
    version = (RAIZ / "VERSION").read_text(encoding="utf-8").strip()
    assert version == abet_carga.__version__ and version in textos


@then(parsers.re(r'«Constancia» anota la 411 con «Sin carga publicada\.» y la 412 con «Declaración pendiente\.»'))
def _omisiones(ctx: Escenario) -> None:
    # Cambio del 2026-12-10 (T162 de la spec 020). La hoja escribe el texto de cada motivo y no su clave interna.
    filas = {f["Sección"]: f for f in filas_de_constancia(libro(ctx))}
    assert filas["410"]["Motivo"] is None
    assert filas["411"]["Motivo"] == "Sin carga publicada." and filas["411"]["Carga"] is None
    assert filas["412"]["Motivo"] == "Declaración pendiente." and filas["412"]["Carga"] == ctx.extras["cargas"]["412"]
    assert {"SIN_CARGA_PUBLICADA", "DECLARACION_PENDIENTE"}.isdisjoint(f["Motivo"] for f in filas.values())


@then(parsers.re(r'ninguna fila de «Constancia» dice SUPERA_PLANTILLA'))
def _sin_supera_plantilla(ctx: Escenario) -> None:
    assert not any("SUPERA_PLANTILLA" in str(v) for h, v in valores(libro(ctx)) if h == "Constancia")


@then(parsers.re(r'las hojas de los dos libros son iguales celda por celda, salvo «Generado en» de la hoja «Curso»'))
def _iguales(ctx: Escenario) -> None:
    primero, segundo = (todas_las_celdas(ctx.extras[k]) for k in ("primero", "segundo"))
    [generado] = [clave for clave, valor in primero.items() if valor == "Generado en"]
    celda_de_la_hora = ("Curso", f"B{generado[1][1:]}")
    assert celda_de_la_hora in primero and primero[celda_de_la_hora] and segundo[celda_de_la_hora]
    primero.pop(celda_de_la_hora)
    segundo.pop(celda_de_la_hora)
    assert primero == segundo


# Dados, cuando y entonces de r18_acciones_con_categorias.feature (spec 017, T036, US-151)

ENCABEZADOS_016 = ["SO", "PI", "Sección", "Tipo", "Causa", "Acción", "Logro declarado (%)", "Meta declarada (%)", "Semáforo",
                   "Declarada en", "Estado de la declaración"]
CATEGORIAS_NUEVAS = ["Categorías de la causa", "Categorías de la acción"]
SIN_CLASIFICAR = "Sin clasificar"


@given(parsers.re(r'que la 410 de 450002 declara 5\.1 con categorias_causa (?P<causa>\[[^\]]*\]) y categorias_accion (?P<accion>\[[^\]]*\])'))
def _declara_5_1_con_categorias(ctx: Escenario, causa: str, accion: str) -> None:
    # El CHECK de la base (V1_17) exige cada lista en el orden del catálogo, así que ["METODOLOGIA", "CONTENIDO"] del escenario
    # entra como ["CONTENIDO", "METODOLOGIA"] y la hoja debe decir «Contenido; Metodología» de todos modos.
    en_orden = lambda lista: sorted(json.loads(lista), key=categorias.CODIGOS.index)  # noqa: E731
    publicar(ctx, "410", declarar=True, categorias={"5.1": (en_orden(causa), en_orden(accion))})


@given(parsers.re(r'que la 411 de 450002 tiene una declaración hecha antes de V1_17'))
def _declaracion_anterior_a_v1_17(ctx: Escenario) -> None:
    # Las filas que migra V1_17 quedan con las dos listas vacías, y declarar() sin categorías deja exactamente eso.
    carga = publicar(ctx, "411", (1, 4, 3, 3), declarar=True)
    assert ctx.filas("SELECT categorias_causa, categorias_accion FROM abet.mejora_declaracion_pi WHERE carga_id = %s", carga) == [([], [])] * 3


@given(parsers.re(r'que la 411 de 450002 tiene carga PUBLICADA y solo un borrador clasificado'))
def _borrador_clasificado(ctx: Escenario) -> None:
    carga = publicar(ctx, "411", (1, 4, 3, 3))
    autor = C.usuario(ctx.api.dueno, "docente411@example.invalid")
    ctx.api.dueno.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)", (carga, autor))
    ctx.api.dueno.execute(
        "INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion, categorias_causa, categorias_accion)"
        " SELECT %s, pi_id, 'Texto reservado del borrador de prueba.', 'Acción reservada del borrador de prueba.',"
        " ARRAY['ALUMNOS'], ARRAY['METODOLOGIA'] FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = '5.1'", (carga, carga))
    assert ctx.cuenta("mejora_borrador_pi", "carga_id = %s AND categorias_causa = ARRAY['ALUMNOS']", carga) == 1
    assert ctx.cuenta("mejora_declaracion", "carga_id = %s", carga) == 0


@given(parsers.re(r'que la hoja «Acciones de mejora» de la spec 016 tiene sus once columnas en un orden fijo'))
def _once_columnas(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True, categorias={"5.1": (["ALUMNOS"], ["CONTENIDO"])})
    assert len(ENCABEZADOS_016) == 11 and ENCABEZADOS_016 == list(r18.ENCABEZADOS_DE_ACCIONES[:11])


@given(parsers.re(r'que la 410 declara con categorías'))
def _declara_con_categorias(ctx: Escenario) -> None:
    publicar(ctx, "410", declarar=True, categorias={pi: (["ALUMNOS", "ARTICULACION_CURRICULAR"], ["CONTENIDO"]) for pi in PIS})
    publicar(ctx, "411", (1, 4, 3, 3), declarar=True, categorias={"5.1": (["ALUMNOS"], ["METODOLOGIA"])})


@then(parsers.re(r'«Acciones de mejora» trae en la fila de 5\.1 de la 410 «(?P<causa>[^»]+)» en «Categorías de la causa» y «(?P<accion>[^»]+)» en «Categorías de la acción»'))
def _fila_con_categorias(ctx: Escenario, causa: str, accion: str) -> None:
    [fila] = [f for f in tabla(libro(ctx), "Acciones de mejora") if f["Sección"] == "410" and f["PI"] == "5.1"]
    assert (fila["Categorías de la causa"], fila["Categorías de la acción"]) == (causa, accion)
    # Una fila de la misma carga sin categorías no hereda las de 5.1.
    for otra in (f for f in tabla(libro(ctx), "Acciones de mejora") if f["Sección"] == "410" and f["PI"] != "5.1"):
        assert (otra["Categorías de la causa"], otra["Categorías de la acción"]) == (SIN_CLASIFICAR, SIN_CLASIFICAR)


@then(parsers.re(r'las dos columnas de las filas de la 411 dicen «Sin clasificar»'))
def _411_sin_clasificar(ctx: Escenario) -> None:
    filas = [f for f in tabla(libro(ctx), "Acciones de mejora") if f["Sección"] == "411"]
    assert [f["PI"] for f in filas] == list(PIS)
    for fila in filas:
        assert fila["Estado de la declaración"] == "Vigente"
        assert (fila["Categorías de la causa"], fila["Categorías de la acción"]) == (SIN_CLASIFICAR, SIN_CLASIFICAR)


@then(parsers.re(r'la fila de la 411 dice «Pendiente» y las dos columnas de categorías están vacías'))
def _411_pendiente_sin_categorias(ctx: Escenario) -> None:
    [fila] = [f for f in tabla(libro(ctx), "Acciones de mejora") if f["Sección"] == "411"]
    assert fila["Estado de la declaración"] == "Pendiente"
    assert (fila["Categorías de la causa"], fila["Categorías de la acción"]) == (None, None)


@then(parsers.re(r'el borrador clasificado no entra al libro'))
def _borrador_clasificado_fuera(ctx: Escenario) -> None:
    assert not any("reservad" in str(valor) for _, valor in valores(libro(ctx)))
    # Las categorías del borrador tampoco: la única fila de Acciones de mejora de la 411 es la pendiente.
    assert [f["Sección"] for f in tabla(libro(ctx), "Acciones de mejora")] == ["411"]


@then(parsers.re(r'las once primeras columnas conservan su orden y su texto de cabecera'))
def _once_primeras(ctx: Escenario) -> None:
    encabezado = [c.value for c in libro(ctx)["Acciones de mejora"][2]]
    assert encabezado[:11] == ENCABEZADOS_016


@then(parsers.re(r'las columnas doce y trece son «Categorías de la causa» y «Categorías de la acción»'))
def _doce_y_trece(ctx: Escenario) -> None:
    encabezado = [c.value for c in libro(ctx)["Acciones de mejora"][2]]
    assert encabezado[11:] == CATEGORIAS_NUEVAS and len(encabezado) == 13
    # Los valores de cada fila caen en la columna de su cabecera.
    [fila] = [f for f in tabla(libro(ctx), "Acciones de mejora") if f["Sección"] == "410" and f["PI"] == "5.1"]
    assert fila["Estado de la declaración"] == "Vigente" and fila["Categorías de la acción"] == "Contenido"


@then(parsers.re(r'la hoja no trae declarada_por, correos, nombres de profesores ni códigos de estudiante'))
def _acciones_sin_personas(ctx: Escenario) -> None:
    nombres = [n for (n,) in ctx.filas("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    correos = [c for (c,) in ctx.filas("SELECT correo FROM acceso.usuario_autorizado")]
    assert nombres and correos
    celdas_ = [str(c.value) for fila in libro(ctx)["Acciones de mejora"].iter_rows() for c in fila if c.value is not None]
    assert any("Alumnos" in c for c in celdas_)
    for texto in celdas_:
        assert not OCHO_CIFRAS.search(texto) and not CORREO.search(texto) and "declarada_por" not in texto
        assert not any(n in texto for n in nombres) and not any(c in texto for c in correos)
