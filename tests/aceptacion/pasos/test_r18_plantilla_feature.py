"""Pasos de r18_plantilla.feature (spec 022, US-269 y US-273), ejecutables con pytest-bdd en español (T340 y T344).

El .feature manda. Ningún paso cambia un texto, una celda ni un nombre para que el escenario pase, y los esperados están escritos
a mano en tests/test_plantilla_r18.py, que este módulo carga por su ruta, porque tests/ no es un paquete.

- Corren aquí, sin base de datos, los escenarios de la plantilla (hojas, zip, celdas), el de la copia alterada (corre
  tests/test_plantilla_r18.py en un proceso aparte con la variable ABET_COPIA_DE_PLANTILLA_R18), los tres del preflight y de
  .gitignore (en un repositorio temporal, como scripts/probar_preflight.sh) y el del fragmento de la forma.
- Corren también los cuatro escenarios que descargan el libro que arma abet_carga/r18.py (el del logotipo y tres de la forma).
  Sus «Entonces» leen la respuesta que guarda ctx.respuesta, y el «Dado» y el «Cuando» son los de pasos_r18_oficial.py.
- Los tres @manual_local no corren en la integración continua. Los dos del vaciado necesitan el adjunto real, que no vive en el
  repositorio (ABET_ADJUNTO_R18, la ruta de una copia) y el guion de vaciado (ABET_GUION_VACIAR_R18, o notas_spec022/ junto a
  wt/), y saltan sin ellos. El de Microsoft Excel lo hace Jefferson con T345.
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Any

import openpyxl
import pytest
from pytest_bdd import given, parsers, scenario, then, when

from .pasos_r18_oficial import *  # noqa: F403  (los pasos de la descarga del libro, que comparten los .feature del R-18 oficial)

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/r18_plantilla.feature"
RAIZ = Path(__file__).resolve().parents[3]
README = RAIZ / "plantillas" / "README.md"
PLANTILLA = RAIZ / "plantillas" / "R018_oficial.xlsx"
OTRA_PLANTILLA = RAIZ / "plantillas" / "R017_ambiental_general.xlsx"
FRAGMENTO = RAIZ / "plantillas" / "R018_forma.xml"
GUION_POR_OMISION = RAIZ.parent.parent / "notas_spec022" / "vaciar_r18.py"
SIN_EXCEL = "manual_local: lo hace Jefferson con Microsoft Excel de la Mac (T345)"


def _unidad() -> ModuleType:
    """tests/test_plantilla_r18.py cargado por su ruta, sin enlazar ninguna de sus pruebas."""
    if "plantilla_r18_de_la_unidad" not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(
            "plantilla_r18_de_la_unidad", RAIZ / "tests" / "test_plantilla_r18.py")
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["plantilla_r18_de_la_unidad"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["plantilla_r18_de_la_unidad"]


def _guion_y_adjunto() -> tuple[Path, Path]:
    """Guion de vaciado y copia del adjunto, o se omite el escenario manual, que no corre en la integración continua."""
    copia = os.environ.get("ABET_ADJUNTO_R18")
    guion = Path(os.environ.get("ABET_GUION_VACIAR_R18", GUION_POR_OMISION))
    if not copia or not Path(copia).is_file() or not guion.is_file():
        pytest.skip("manual_local: sin el adjunto original (ABET_ADJUNTO_R18) o sin el guion de vaciado")
    return guion, Path(copia)


# Escenarios

@scenario(FEATURE, "La plantilla trae solo las dos hojas oficiales")
def test_la_plantilla_trae_solo_las_dos_hojas_oficiales() -> None:
    """US-269."""


@scenario(FEATURE, "El zip no trae piezas ajenas ni rastros de personas")
def test_el_zip_no_trae_piezas_ajenas_ni_rastros_de_personas() -> None:
    """US-269."""


@scenario(FEATURE, "Las celdas de dato quedan vacías, sin fórmulas y con sus rótulos y combinaciones")
def test_las_celdas_de_dato_quedan_vacias_sin_formulas_y_con_sus_rotulos() -> None:
    """US-269."""


@scenario(FEATURE, "Una copia alterada de la plantilla hace fallar la prueba y nombra la celda")
def test_una_copia_alterada_de_la_plantilla_hace_fallar_la_prueba_y_nombra_la_celda() -> None:
    """US-269, con sus cuatro Ejemplos."""


@scenario(FEATURE, "El libro entregado lleva un solo logotipo, anclado como en el adjunto")
def test_el_libro_entregado_lleva_un_solo_logotipo() -> None:
    """US-269."""


@scenario(FEATURE, "El vaciado se detiene sin escribir si la huella de la copia no coincide")
def test_el_vaciado_se_detiene_sin_escribir_si_la_huella_no_coincide() -> None:
    """US-269, @manual_local."""


@scenario(FEATURE, "Dos vaciados de la misma copia dan los mismos bytes")
def test_dos_vaciados_de_la_misma_copia_dan_los_mismos_bytes() -> None:
    """US-269, @manual_local."""


@scenario(FEATURE, "El preflight admite las dos plantillas en su ruta exacta y rechaza cualquier otra planilla")
def test_el_preflight_admite_las_dos_plantillas_en_su_ruta_exacta() -> None:
    """US-269, con sus cinco Ejemplos."""


@scenario(FEATURE, "La regla 2 del preflight revisa la plantilla del R-18 y falla con un código real o un correo")
def test_la_regla_2_del_preflight_revisa_la_plantilla_del_r18() -> None:
    """US-269."""


@scenario(FEATURE, "Git no ignora la plantilla del R-18 pero sí cualquier otra planilla de plantillas")
def test_git_no_ignora_la_plantilla_del_r18_pero_si_cualquier_otra() -> None:
    """US-269."""


@scenario(FEATURE, "El libro entregado trae la forma de identificación con sus tres renglones de la versión 3")
def test_el_libro_entregado_trae_la_forma_de_identificacion() -> None:
    """US-273."""


@scenario(FEATURE, "La errata de la fecha del formato ya no se copia y la fecha del recuadro es la de la versión 3")
def test_la_errata_de_la_fecha_del_formato_ya_no_se_copia() -> None:
    """US-273, J-185."""


@scenario(FEATURE, "El dibujo no queda vacío, duplicado ni con partes repetidas")
def test_el_dibujo_no_queda_vacio_duplicado_ni_con_partes_repetidas() -> None:
    """US-273."""


@scenario(FEATURE, "La forma sale solo en la hoja I_y_II")
def test_la_forma_sale_solo_en_la_hoja_i_y_ii() -> None:
    """US-273."""


@scenario(FEATURE, "Microsoft Excel de la Mac abre el libro sin pedir reparación y muestra la forma junto al logotipo")
def test_excel_de_la_mac_abre_el_libro_sin_pedir_reparacion() -> None:
    """US-273, @manual_local (T345)."""


# La plantilla abierta

@given(parsers.re(r'la plantilla plantillas/R018_oficial\.xlsx abierta con openpyxl'))
def _plantilla_abierta(ctx: Escenario) -> None:
    assert PLANTILLA.is_file()
    ctx.extras["libro"] = openpyxl.load_workbook(PLANTILLA)


@then(parsers.re(r'sus hojas son exactamente "(?P<primera>[^"]+)" y "(?P<segunda>[^"]+)", en ese orden y las dos visibles'))
def _hojas(ctx: Escenario, primera: str, segunda: str) -> None:
    libro = ctx.extras["libro"]
    assert libro.sheetnames == [primera, segunda] == ["I_y_II", "III_y_IV"]
    assert [h.sheet_state for h in libro.worksheets] == ["visible", "visible"]


@then(parsers.re(r'no trae la hoja "(?P<ajena>[^"]+)" ni la hoja oculta "(?P<oculta>[^"]+)"'))
def _sin_hojas_ajenas(ctx: Escenario, ajena: str, oculta: str) -> None:
    assert ajena == "Información por asignatura " and oculta == "Indicadores por curso"
    assert {ajena, oculta}.isdisjoint(ctx.extras["libro"].sheetnames)


@then(parsers.re(r'no trae tablas, porque la tabla del adjunto vivía en la hoja oculta'))
def _sin_tablas(ctx: Escenario) -> None:
    assert [h.title for h in ctx.extras["libro"].worksheets if h.tables] == []
    assert not [n for n in zipfile.ZipFile(PLANTILLA).namelist() if "table" in n.lower()]


@then(parsers.re(r'no trae el nombre definido "Asignatura", que apunta a un libro ajeno'))
def _sin_nombre_ajeno(ctx: Escenario) -> None:
    assert "Asignatura" not in ctx.extras["libro"].defined_names
    assert b"Asignatura" not in zipfile.ZipFile(PLANTILLA).read("xl/workbook.xml")


@then(parsers.re(r'los únicos nombres definidos son las áreas de impresión de las dos hojas'))
def _solo_areas(ctx: Escenario) -> None:
    assert _unidad().problemas_de_nombres_definidos(PLANTILLA) == []
    assert [h.print_area for h in ctx.extras["libro"].worksheets] == ["'I_y_II'!$A$1:$J$119", "'III_y_IV'!$B$1:$J$20"]


# El zip

@given(parsers.re(r'las partes del zip de plantillas/R018_oficial\.xlsx'))
def _partes(ctx: Escenario) -> None:
    ctx.extras["partes"] = _unidad().partes_del_zip(PLANTILLA)


@then(parsers.re(r'ninguna parte está bajo xl/externalLinks/, xl/persons/ ni xl/printerSettings/, y ninguna se llama como un comentario'))
def _sin_partes_ajenas(ctx: Escenario) -> None:
    for parte in ctx.extras["partes"]:
        assert not parte.startswith(("xl/externalLinks/", "xl/persons/", "xl/printerSettings/")), parte
        assert "comment" not in parte.lower(), parte


@then(parsers.re(r'no hay xl/calcChain\.xml, ni vmlDrawing, ni xl/media/, ni xl/drawings/'))
def _sin_cadena_ni_dibujos(ctx: Escenario) -> None:
    for parte in ctx.extras["partes"]:
        assert parte != "xl/calcChain.xml" and "vmlDrawing" not in parte, parte
        assert not parte.startswith(("xl/media/", "xl/drawings/")), parte


@then(parsers.re(r'ninguna relación del zip tiene TargetMode "External"'))
def _sin_vinculos(ctx: Escenario) -> None:
    assert [p for p, d in ctx.extras["partes"].items() if p.endswith(".rels") and b"TargetMode" in d] == []


@then(parsers.re(r'xl/workbook\.xml no trae absPath ni revisionPtr'))
def _sin_rastros_del_libro(ctx: Escenario) -> None:
    libro = ctx.extras["partes"]["xl/workbook.xml"]
    assert b"absPath" not in libro and b"revisionPtr" not in libro


@then(parsers.re(r'docProps/core\.xml dice "ABET_SIS_MED" como creador y como último autor, sin lastPrinted'))
def _autor(ctx: Escenario) -> None:
    nucleo = ctx.extras["partes"]["docProps/core.xml"].decode("utf-8")
    assert "<dc:creator>ABET_SIS_MED</dc:creator>" in nucleo
    assert "<cp:lastModifiedBy>ABET_SIS_MED</cp:lastModifiedBy>" in nucleo
    assert "lastPrinted" not in nucleo


@then(parsers.re(r'la creación y la modificación de docProps/core\.xml son la fecha fija del vaciado que anota plantillas/README\.md'))
def _fecha_fija(ctx: Escenario) -> None:
    nucleo = ctx.extras["partes"]["docProps/core.xml"].decode("utf-8")
    assert re.search(r"<dcterms:created[^>]*>2026-12-10T00:00:00Z</dcterms:created>", nucleo)
    assert re.search(r"<dcterms:modified[^>]*>2026-12-10T00:00:00Z</dcterms:modified>", nucleo)
    assert "2026-12-10T00:00:00Z" in README.read_text(encoding="utf-8")


@then(parsers.re(r'docProps/app\.xml no trae Company'))
def _sin_empresa(ctx: Escenario) -> None:
    assert b"Company" not in ctx.extras["partes"]["docProps/app.xml"]


@then(parsers.re(r'todas las partes del zip llevan la fecha 1980-01-01'))
def _fecha_del_zip(ctx: Escenario) -> None:
    with zipfile.ZipFile(PLANTILLA) as libro:
        assert {info.date_time for info in libro.infolist()} == {(1980, 1, 1, 0, 0, 0)}


@then(parsers.re(r'la lista de partes es la lista cerrada que fija plantillas/README\.md'))
def _lista_cerrada(ctx: Escenario) -> None:
    anotadas = set(re.findall(r"`((?:xl|docProps|_rels)/[\w./]+|\[Content_Types\]\.xml)`", README.read_text(encoding="utf-8")))
    assert set(ctx.extras["partes"]) == _unidad().PARTES_PERMITIDAS
    assert set(ctx.extras["partes"]) <= anotadas, sorted(set(ctx.extras["partes"]) - anotadas)
    assert _unidad().partes_fuera_de_la_lista(PLANTILLA) == []


# Las celdas

@given(parsers.re(r'la hoja "I_y_II" de la plantilla'))
def _hoja_i_y_ii(ctx: Escenario) -> None:
    ctx.extras["libro"] = openpyxl.load_workbook(PLANTILLA)
    ctx.extras["hoja"] = ctx.extras["libro"]["I_y_II"]


def _vacias(hoja: Any, referencias: list[str]) -> None:
    assert [r for r in referencias if hoja[r].value is not None] == []


def _rango(inicio: str, fin: str) -> list[str]:
    (c1, f1), (c2, f2) = ((re.sub(r"\d", "", x), int(re.sub(r"\D", "", x))) for x in (inicio, fin))
    return [f"{openpyxl.utils.get_column_letter(c)}{f}" for f in range(f1, f2 + 1)
            for c in range(openpyxl.utils.column_index_from_string(c1), openpyxl.utils.column_index_from_string(c2) + 1)]


@then(parsers.re(r'B7, D11, D12, D13, D14 y H14 están vacías, porque el generador escribe la carrera, el código, la asignatura, el coordinador, la fecha y el periodo'))
def _cabecera_vacia(ctx: Escenario) -> None:
    _vacias(ctx.extras["hoja"], ["B7", "D11", "D12", "D13", "D14", "H14"])


@then(parsers.re(r'B19, C19, E19, G19, B20, C20, E20 y G20 están vacías, con C19:D19, E19:F19 y G19:I19 combinadas'))
def _seccion_i_vacia(ctx: Escenario) -> None:
    hoja = ctx.extras["hoja"]
    _vacias(hoja, ["B19", "C19", "E19", "G19", "B20", "C20", "E20", "G20"])
    assert {"C19:D19", "E19:F19", "G19:I19"} <= {str(r) for r in hoja.merged_cells.ranges}


@then(parsers.re(r'F24, B26 a B69, F26 a I69 y F70 están vacías, y también F73, B75 a B118, F75 a I118 y F119'))
def _seccion_ii_vacia(ctx: Escenario) -> None:
    hoja = ctx.extras["hoja"]
    referencias = ["F24", "F70", "F73", "F119", *_rango("B26", "B69"), *_rango("F26", "I69"),
                   *_rango("B75", "B118"), *_rango("F75", "I118")]
    assert len(referencias) == 4 + 44 + 176 + 44 + 176
    _vacias(hoja, referencias)


@then(parsers.re(r'B26:E26, F24:I24, F70:I70 y F119:I119 siguen combinadas'))
def _combinadas(ctx: Escenario) -> None:
    assert {"B26:E26", "F24:I24", "F70:I70", "F119:I119"} <= {str(r) for r in ctx.extras["hoja"].merged_cells.ranges}


@then(parsers.re(r'I26 conserva el formato "0\.0%", F70 y F119 conservan "0\.00%" y D14 no trae el formato "mm-dd-yy" del adjunto'))
def _formatos(ctx: Escenario) -> None:
    hoja = ctx.extras["hoja"]
    assert (hoja["I26"].number_format, hoja["F70"].number_format, hoja["F119"].number_format) == ("0.0%", "0.00%", "0.00%")
    assert hoja["D14"].number_format != "mm-dd-yy"


@then(parsers.re(r'E3, F4 y G6 no traen el espacio suelto del adjunto'))
def _sin_espacios_sueltos(ctx: Escenario) -> None:
    _vacias(ctx.extras["hoja"], ["E3", "F4", "G6"])


@then(parsers.re(r'en la hoja "III_y_IV" las celdas B7 a H8, B13 y B16 están vacías, con B13:J13 y B16:J16 combinadas'))
def _hoja_iii_vacia(ctx: Escenario) -> None:
    hoja = ctx.extras["libro"]["III_y_IV"]
    _vacias(hoja, [*_rango("B7", "H8"), "B13", "B16"])
    assert {"B13:J13", "B16:J16"} <= {str(r) for r in hoja.merged_cells.ranges}


@then(parsers.re(r'ninguna celda de las dos hojas es de tipo fórmula'))
def _sin_formulas(ctx: Escenario) -> None:
    assert [(h.title, c.coordinate) for h in ctx.extras["libro"].worksheets for f in h.iter_rows() for c in f
            if c.data_type == "f"] == []


@then(parsers.re(r'los rótulos que quedan son los de la lista cerrada del README, entre ellos "Coordinador:" en B13 de "I_y_II", la instrucción de B10 y "Firma del Coordinador de Asignatura" en F19 de "III_y_IV"'))
def _rotulos(ctx: Escenario) -> None:
    unidad = _unidad()
    assert unidad.problemas_de_los_rotulos(PLANTILLA) == [] and unidad.problemas_de_las_celdas(PLANTILLA) == []
    libro = ctx.extras["libro"]
    assert libro["I_y_II"]["B13"].value == "Coordinador:"
    assert libro["III_y_IV"]["B10"].value == ("Llene ambos cuadros (A y B) cuando el indicador sale menor a 80%; "
                                              "de superarse, llene solo el segundo (B).")
    assert libro["III_y_IV"]["F19"].value == "Firma del Coordinador de Asignatura"


# La copia alterada

@given(parsers.re(r'una copia de la plantilla con (?P<alteracion>.+) escrito en (?P<celda>[A-Z]+\d+) de "(?P<hoja>[^"]+)"'))
def _copia_alterada(ctx: Escenario, alteracion: str, celda: str, hoja: str, tmp_path: Path) -> None:
    formula = re.fullmatch(r'la fórmula "(=.+)"', alteracion)
    texto = re.fullmatch(r'"(.+)"', alteracion)
    valor: Any = formula.group(1) if formula else texto.group(1) if texto else int(alteracion)
    libro = openpyxl.load_workbook(PLANTILLA)
    libro[hoja][celda] = valor
    destino = tmp_path / "copia_alterada.xlsx"
    libro.save(destino)
    ctx.extras["copia"] = destino


@when(parsers.re(r'corre tests/test_plantilla_r18\.py sobre esa copia'))
def _corre_la_prueba(ctx: Escenario) -> None:
    entorno = {**os.environ, "ABET_COPIA_DE_PLANTILLA_R18": str(ctx.extras["copia"])}
    ctx.extras["proceso"] = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header",
         "tests/test_plantilla_r18.py::test_us_269_la_copia_indicada_no_trae_datos_en_las_celdas"],
        cwd=RAIZ, env=entorno, capture_output=True, text=True, check=False, timeout=180)


@then(parsers.re(r'la prueba falla y nombra la celda "(?P<celda>[A-Z]+\d+)" de "(?P<hoja>[^"]+)"'))
def _falla_y_nombra(ctx: Escenario, celda: str, hoja: str) -> None:
    proceso = ctx.extras["proceso"]
    assert proceso.returncode == 1, proceso.stdout[-2000:]
    # La prueba nombra la celda alterada y ninguna otra.
    assert set(re.findall(r"\w+!\w+(?= trae)", proceso.stdout)) == {f"{hoja}!{celda}"}, proceso.stdout[-2000:]


# El preflight y .gitignore, en un repositorio temporal

def _ejecutar(repo: Path, *orden: str) -> subprocess.CompletedProcess[str]:
    entorno = {k: v for k, v in os.environ.items() if k != "HUELLAS_CORREOS_PROHIBIDOS"}
    return subprocess.run(orden, cwd=repo, env=entorno, capture_output=True, text=True, check=False, timeout=180)


def _repositorio(destino: Path, archivos: dict[str, bytes]) -> Path:
    """Repositorio temporal con el preflight y los archivos dados en el índice, como scripts/probar_preflight.sh."""
    destino.mkdir()
    for orden in (("git", "init", "-q"), ("git", "config", "user.name", "prueba"),
                  ("git", "config", "user.email", "prueba@example.invalid")):
        assert _ejecutar(destino, *orden).returncode == 0
    (destino / "scripts").mkdir()
    for nombre in ("preflight.sh", "recordar_memoria.sh"):
        shutil.copy(RAIZ / "scripts" / nombre, destino / "scripts" / nombre)
    (destino / "MEMORIA.md").write_text("# memoria\n", encoding="utf-8")
    (destino / "README.md").write_text("x\n", encoding="utf-8")
    assert _ejecutar(destino, "git", "add", "-A").returncode == 0
    assert _ejecutar(destino, "git", "commit", "-qm", "base", "--no-verify").returncode == 0
    for ruta, datos in archivos.items():
        (destino / ruta).parent.mkdir(parents=True, exist_ok=True)
        (destino / ruta).write_bytes(datos)
    with (destino / "MEMORIA.md").open("a", encoding="utf-8") as memoria:
        memoria.write("e\n")
    assert _ejecutar(destino, "git", "add", "-f", "-A").returncode == 0
    return destino


def _libro_con(valor: str) -> bytes:
    libro = openpyxl.load_workbook(PLANTILLA)
    libro["I_y_II"]["D11"] = valor
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


@given(parsers.re(r'un repositorio temporal con (?P<ruta>plantillas/\S+) agregada al índice'))
def _repositorio_con_ruta(ctx: Escenario, ruta: str, tmp_path: Path) -> None:
    origen = OTRA_PLANTILLA if "R017" in ruta else PLANTILLA
    ctx.extras["ruta"] = ruta
    ctx.extras["repo"] = _repositorio(tmp_path / "repo", {ruta: origen.read_bytes()})


@when(parsers.re(r'corre scripts/preflight\.sh'))
def _corre_el_preflight(ctx: Escenario) -> None:
    ctx.extras["proceso"] = _ejecutar(ctx.extras["repo"], "bash", "scripts/preflight.sh", "--staged")


@then(parsers.re(r'el resultado es que (?P<resultado>pasa|falla) la regla 1'))
def _resultado_regla_1(ctx: Escenario, resultado: str) -> None:
    proceso, ruta = ctx.extras["proceso"], ctx.extras["ruta"]
    salida = proceso.stdout + proceso.stderr
    if resultado == "pasa":
        assert proceso.returncode == 0 and "(regla 1)" not in salida, salida
    else:
        assert proceso.returncode != 0, salida
        assert f"{ruta}: planilla, export o respaldo fuera de" in salida and "(regla 1)" in salida, salida
        assert "(regla 2)" not in salida, salida


@given(parsers.re(r'un repositorio temporal con una copia de plantillas/R018_oficial\.xlsx que trae en una celda un número de 8 dígitos que no empieza con 99'))
def _repositorio_con_codigo(ctx: Escenario, tmp_path: Path) -> None:
    ctx.extras["tmp"] = tmp_path
    ctx.extras["repo"] = _repositorio(tmp_path / "con_codigo", {"plantillas/R018_oficial.xlsx": _libro_con("10000004")})


@then(parsers.re(r'falla por la regla 2 y nombra la plantilla'))
def _falla_regla_2(ctx: Escenario) -> None:
    proceso = ctx.extras["proceso"]
    salida = proceso.stdout + proceso.stderr
    assert proceso.returncode != 0
    assert "plantillas/R018_oficial.xlsx: trae 1 números de 8 dígitos que no empiezan con 99 (regla 2)" in salida, salida


@then(parsers.re(r'con la copia sin ese número la regla 2 pasa'))
def _sin_numero_pasa(ctx: Escenario) -> None:
    repo = _repositorio(ctx.extras["tmp"] / "sin_codigo", {"plantillas/R018_oficial.xlsx": _libro_con("99000001")})
    proceso = _ejecutar(repo, "bash", "scripts/preflight.sh", "--staged")
    assert proceso.returncode == 0 and "(regla 2)" not in proceso.stdout + proceso.stderr, proceso.stdout + proceso.stderr


@then(parsers.re(r'con una celda que trae un correo de la forma usuario@example\.invalid la regla 2 falla'))
def _correo_falla(ctx: Escenario) -> None:
    repo = _repositorio(ctx.extras["tmp"] / "con_correo", {"plantillas/R018_oficial.xlsx": _libro_con("usuario@example.invalid")})
    proceso = _ejecutar(repo, "bash", "scripts/preflight.sh", "--staged")
    salida = proceso.stdout + proceso.stderr
    assert proceso.returncode != 0 and "plantillas/R018_oficial.xlsx: trae 1 correos (regla 2)" in salida, salida


@given(parsers.re(r'el repositorio con el \.gitignore que exceptúa la plantilla del R-18 en su ruta exacta'))
def _repositorio_con_gitignore(ctx: Escenario, tmp_path: Path) -> None:
    repo = tmp_path / "ignorados"
    repo.mkdir()
    assert _ejecutar(repo, "git", "init", "-q").returncode == 0
    shutil.copy(RAIZ / ".gitignore", repo / ".gitignore")
    ctx.extras["repo"] = repo


@when(parsers.re(r'se consulta git check-ignore sobre plantillas/R018_oficial\.xlsx y sobre plantillas/R018_otra\.xlsx'))
def _consulta_check_ignore(ctx: Escenario) -> None:
    repo = ctx.extras["repo"]
    ctx.extras["ignorada"] = {ruta: _ejecutar(repo, "git", "check-ignore", "-q", ruta).returncode
                              for ruta in ("plantillas/R018_oficial.xlsx", "plantillas/R018_otra.xlsx")}


@then(parsers.re(r'plantillas/R018_oficial\.xlsx no está ignorada'))
def _oficial_no_ignorada(ctx: Escenario) -> None:
    assert ctx.extras["ignorada"]["plantillas/R018_oficial.xlsx"] == 1  # 1 es «no ignorada» en git check-ignore


@then(parsers.re(r'plantillas/R018_otra\.xlsx está ignorada'))
def _otra_ignorada(ctx: Escenario) -> None:
    assert ctx.extras["ignorada"]["plantillas/R018_otra.xlsx"] == 0


# El fragmento de la forma

@given(parsers.re(r'el fragmento XML versionado de la forma de identificación'))
def _fragmento(ctx: Escenario) -> None:
    ctx.extras["fragmento"] = FRAGMENTO.read_text(encoding="utf-8")
    ctx.extras["renglones"] = [t for forma in _unidad().renglones_de_las_formas(FRAGMENTO.read_bytes()) for t in forma]


@then(parsers.re(r'su texto de fecha es exactamente "Fecha: 11/12/2026"'))
def _fecha_de_la_version_3(ctx: Escenario) -> None:
    assert [r for r in ctx.extras["renglones"] if r.startswith("Fecha:")] == ["Fecha: 11/12/2026"]
    assert "<a:t>Fecha: 11/12/2026</a:t>" in ctx.extras["fragmento"]


@then(parsers.re(r'no es "Fecha: 10/062025" ni "Fecha: 10/06/2025"'))
def _sin_la_errata_ni_su_correccion(ctx: Escenario) -> None:
    assert "10/062025" not in ctx.extras["fragmento"]
    assert "10/06/2025" not in ctx.extras["fragmento"]


# El libro entregado. Cada paso lee los bytes de ctx.respuesta, la descarga del R-18.

def _bytes_del_libro(ctx: Escenario) -> bytes:
    assert ctx.respuesta is not None, "el escenario todavía no descargó ningún libro"
    return ctx.respuesta.content


@when(parsers.re(r'la prueba relee el zip del libro'))
def _relee_el_zip(ctx: Escenario) -> None:
    ctx.extras["zip"] = zipfile.ZipFile(io.BytesIO(_bytes_del_libro(ctx)))


def _dibujo_de(ctx: Escenario) -> bytes:
    return ctx.extras["zip"].read("xl/drawings/drawing1.xml")


@then(parsers.re(r'"I_y_II" tiene exactamente una imagen, con los píxeles de plantillas/R017_logotipo\.png'))
def _un_logotipo(ctx: Escenario) -> None:
    from PIL import Image

    libro = openpyxl.load_workbook(io.BytesIO(_bytes_del_libro(ctx)))
    imagenes = libro["I_y_II"]._images
    assert len(imagenes) == 1
    with Image.open(RAIZ / "plantillas" / "R017_logotipo.png") as esperado, Image.open(io.BytesIO(imagenes[0]._data())) as dado:
        assert dado.size == esperado.size and dado.convert("RGBA").tobytes() == esperado.convert("RGBA").tobytes()


@then(parsers.re(r'su ancla empieza en la columna B, fila 1, y termina en la columna C, fila 5'))
def _ancla_del_logotipo(ctx: Escenario) -> None:
    ancla = openpyxl.load_workbook(io.BytesIO(_bytes_del_libro(ctx)))["I_y_II"]._images[0].anchor
    assert (ancla._from.col, ancla._from.row, ancla.to.col, ancla.to.row) == (1, 0, 2, 4)


@then(parsers.re(r'"III_y_IV", "Resumen por categorías" y "Constancia" no tienen imágenes'))
def _sin_imagenes_en_las_otras(ctx: Escenario) -> None:
    libro = openpyxl.load_workbook(io.BytesIO(_bytes_del_libro(ctx)))
    assert [libro[h]._images for h in ("III_y_IV", "Resumen por categorías", "Constancia")] == [[], [], []]


@then(parsers.re(r'xl/drawings/drawing1\.xml trae exactamente un xdr:sp'))
def _una_forma(ctx: Escenario) -> None:
    assert _dibujo_de(ctx).count(b"<xdr:sp ") == 1


@then(parsers.re(r'esa forma dice, en tres renglones, "(?P<uno>[^"]+)", "(?P<dos>[^"]+)" y "(?P<tres>[^"]+)"'))
def _tres_renglones(ctx: Escenario, uno: str, dos: str, tres: str) -> None:
    assert [t for forma in _unidad().renglones_de_las_formas(_dibujo_de(ctx)) for t in forma] == [uno, dos, tres]


@then(parsers.re(r'su ancla va de la columna F, fila 2, a la columna J, fila 6, de la hoja "I_y_II"'))
def _ancla_de_la_forma(ctx: Escenario) -> None:
    assert _unidad().ancla_de_la_forma(_dibujo_de(ctx)) == ((5, 1), (9, 5))
    ruta = [n for n in ctx.extras["zip"].namelist() if n.startswith("xl/worksheets/_rels/") and b"drawing1.xml" in ctx.extras["zip"].read(n)]
    assert ruta == ["xl/worksheets/_rels/sheet1.xml.rels"]


@then(parsers.re(r'ninguna parte del zip trae "10/062025" ni "Versión: N° 2"'))
def _ninguna_parte_con_la_version_vieja(ctx: Escenario) -> None:
    partes = ctx.extras["zip"]
    viejas = [n for n in partes.namelist()
              if any(texto in partes.read(n) for texto in ("10/062025".encode(), "Versión: N° 2".encode()))]
    assert viejas == []


@then(parsers.re(r'openpyxl vuelve a abrir el libro sin error y conserva el logotipo'))
def _reabre(ctx: Escenario) -> None:
    assert len(openpyxl.load_workbook(io.BytesIO(_bytes_del_libro(ctx)))["I_y_II"]._images) == 1


@then(parsers.re(r'el zip no repite ningún nombre de parte'))
def _sin_repetidas(ctx: Escenario) -> None:
    nombres = ctx.extras["zip"].namelist()
    assert len(nombres) == len(set(nombres))


@then(parsers.re(r'\[Content_Types\]\.xml declara una sola vez la parte xl/drawings/drawing1\.xml'))
def _una_declaracion(ctx: Escenario) -> None:
    assert ctx.extras["zip"].read("[Content_Types].xml").count(b"/xl/drawings/drawing1.xml") == 1


@then(parsers.re(r'ninguna forma del dibujo está sin texto'))
def _formas_con_texto(ctx: Escenario) -> None:
    formas = _unidad().renglones_de_las_formas(_dibujo_de(ctx))
    assert formas and all(any(t.strip() for t in forma) for forma in formas)


@then(parsers.re(r'el dibujo trae una sola imagen y una sola forma, no dos de cada una'))
def _una_de_cada(ctx: Escenario) -> None:
    dibujo = _dibujo_de(ctx)
    assert dibujo.count(b"<pic>") + dibujo.count(b"<xdr:pic>") == 1 and dibujo.count(b"<xdr:sp ") == 1


@then(parsers.re(r'solo la hoja "I_y_II" tiene un dibujo asociado'))
def _solo_i_y_ii(ctx: Escenario) -> None:
    zip_ = ctx.extras["zip"]
    asociados = [n for n in zip_.namelist() if n.startswith("xl/worksheets/_rels/") and b"/drawing" in zip_.read(n)]
    assert asociados == ["xl/worksheets/_rels/sheet1.xml.rels"]
    assert sorted(n for n in zip_.namelist() if n.startswith("xl/drawings/") and n.endswith(".xml")) == ["xl/drawings/drawing1.xml"]


@then(parsers.re(r'"III_y_IV", "Resumen por categorías" y "Constancia" no traen ninguna forma'))
def _sin_formas_en_las_otras(ctx: Escenario) -> None:
    zip_ = ctx.extras["zip"]
    otras = [n for n in zip_.namelist() if n.startswith("xl/worksheets/_rels/") and n != "xl/worksheets/_rels/sheet1.xml.rels"]
    assert [n for n in otras if b"drawing" in zip_.read(n)] == []
    assert sum(zip_.read(n).count(b"<xdr:sp ") for n in zip_.namelist() if n.startswith("xl/drawings/")) == 1


# Los escenarios @manual_local. No corren en la integración continua.

def _huella(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def _huella_del_readme(rotulo: str) -> str:
    coincidencia = re.search(rf"huella SHA-256 de {re.escape(rotulo)} es `([0-9a-f]{{64}})`", README.read_text(encoding="utf-8"))
    assert coincidencia, f"plantillas/README.md no anota la huella SHA-256 de {rotulo}"
    return coincidencia.group(1)


@given(parsers.re(r'una copia del adjunto con un byte cambiado'))
def _copia_con_un_byte_cambiado(ctx: Escenario, tmp_path: Path) -> None:
    guion, copia = _guion_y_adjunto()
    datos = bytearray(copia.read_bytes())
    datos[len(datos) // 2] ^= 0xFF
    alterada = tmp_path / "alterada.xlsx"
    alterada.write_bytes(bytes(datos))
    ctx.extras.update(guion=guion, alterada=alterada, salida=tmp_path / "salida" / "R018_oficial.xlsx")
    (tmp_path / "salida").mkdir()


@when(parsers.re(r'Jefferson corre el guion de vaciado, que no se versiona, sobre esa copia'))
def _corre_el_guion_sobre_la_alterada(ctx: Escenario) -> None:
    ctx.extras["proceso"] = subprocess.run(
        [sys.executable, "-I", str(ctx.extras["guion"]), str(ctx.extras["alterada"]), str(ctx.extras["salida"])],
        cwd=RAIZ, capture_output=True, text=True, check=False, timeout=180)


@then(parsers.re(r'el guion termina con error y no escribe plantillas/R018_oficial\.xlsx'))
def _guion_con_error(ctx: Escenario) -> None:
    assert ctx.extras["proceso"].returncode != 0
    assert not ctx.extras["salida"].exists() and not ctx.extras["salida"].with_name("R018_forma.xml").exists()


@then(parsers.re(r'el mensaje dice que la huella SHA-256 de la copia no coincide con la que anota plantillas/README\.md'))
def _mensaje_de_la_huella(ctx: Escenario) -> None:
    assert "la huella SHA-256 de la copia no coincide con la que anota plantillas/README.md" in ctx.extras["proceso"].stderr
    assert re.fullmatch(r"[0-9a-f]{64}", _huella_del_readme("la copia del adjunto"))


@given(parsers.re(r'una copia del adjunto cuya huella SHA-256 coincide con la que anota plantillas/README\.md'))
def _copia_con_la_huella(ctx: Escenario) -> None:
    guion, copia = _guion_y_adjunto()
    assert _huella(copia.read_bytes()) == _huella_del_readme("la copia del adjunto")
    ctx.extras.update(guion=guion, copia=copia)


@when(parsers.re(r'Jefferson corre el guion de vaciado dos veces, sobre dos copias nuevas'))
def _corre_el_guion_dos_veces(ctx: Escenario, tmp_path: Path) -> None:
    huellas = []
    for numero in (1, 2):
        carpeta = tmp_path / f"corrida{numero}"
        carpeta.mkdir()
        copia = carpeta / "copia.xlsx"
        shutil.copy(ctx.extras["copia"], copia)
        proceso = subprocess.run([sys.executable, "-I", str(ctx.extras["guion"]), str(copia), str(carpeta / "R018_oficial.xlsx")],
                                 cwd=RAIZ, capture_output=True, text=True, check=False, timeout=180)
        assert proceso.returncode == 0, proceso.stderr
        huellas.append(_huella((carpeta / "R018_oficial.xlsx").read_bytes()))
    ctx.extras["huellas"] = huellas


@then(parsers.re(r'las dos plantillas tienen la misma huella SHA-256, que es la que anota plantillas/README\.md'))
def _misma_huella(ctx: Escenario) -> None:
    assert ctx.extras["huellas"][0] == ctx.extras["huellas"][1] == _huella_del_readme("`R018_oficial.xlsx`")


@then(parsers.re(r'la huella del adjunto es la única que el README copia de él, sin nombres, fechas ni conteos'))
def _readme_sin_datos_del_adjunto(ctx: Escenario) -> None:
    texto = README.read_text(encoding="utf-8")
    plantilla = openpyxl.load_workbook(PLANTILLA)
    # Lo que la plantilla vació en las dos hojas que conserva: los textos de 4 letras o más y los números de 3 cifras o más.
    vaciado = {str(c.value).strip() for h in openpyxl.load_workbook(ctx.extras["copia"]).worksheets if h.title in plantilla.sheetnames
               for f in h.iter_rows() for c in f if c.value is not None and plantilla[h.title][c.coordinate].value is None
               and not (isinstance(c.value, str) and c.value.startswith("="))
               and (len(str(c.value).strip()) >= 4 or (isinstance(c.value, (int, float)) and abs(c.value) >= 100))}
    assert vaciado, "el adjunto no trae datos que vaciar"
    assert [c for c in vaciado if c in texto] == []


@given(parsers.re(r'un R-18 de 999001 descargado con la cuenta "coordinacion\.curso@example\.invalid"'))
def _r18_descargado(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)


@when(parsers.re(r'Jefferson abre el archivo en Microsoft Excel de la Mac'))
def _abre_en_excel(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)


@then(parsers.re(r'Excel lo abre sin ofrecer reparar el libro'))
def _sin_reparacion(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)


@then(parsers.re(r'se ve el logotipo en la esquina superior izquierda de "I_y_II" y, a su derecha, el recuadro con "Código: SIG-01-3-FI-R-18"'))
def _se_ve_la_forma(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)


@then(parsers.re(r'las demás hojas se abren sin avisos'))
def _sin_avisos(ctx: Escenario) -> None:
    pytest.skip(SIN_EXCEL)
