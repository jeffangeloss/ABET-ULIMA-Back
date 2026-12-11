"""Guarda de las frases retiradas por la spec 020 (US-233, AD-304 y SC-084).

La spec 020 reescribe los textos que el sistema muestra, y esta prueba impide que una frase retirada vuelva en el código o
en los documentos vivos. La lista es cerrada y sale de la tabla «Fila del Back» de specs/020-textos-sin-ia/plan.md, con
frases completas. Sus textos nuevos los prueban las historias, sobre la salida.

Dos pasadas.
1. Las cadenas de abet_carga/ y app/ con ast. Python une en el árbol las cadenas contiguas, y de un f-string se miran sus
   partes constantes. Los comentarios no llegan al árbol, y las docstrings se saltan. abet_carga/__main__.py queda fuera,
   porque la línea de órdenes imprime «Huella SHA-256» con otro sentido (db/README.md y la docstring de
   scripts/generar_exports_inventados.py están fuera del código que se recorre).
2. Las specs vivas r17, r18, resultados, mejora, carga-export y avance, y plantillas/README.md, donde una frase retirada solo
   puede ir en una línea que empieza con «Cambio del» o «Estado al» y su fecha, con o sin negrita. Las specs cerradas, como la
   004 y la 015, guardan su historia y quedan fuera.

Los mutantes escriben una copia en tmp_path y corren la guarda sobre ella, sin tocar el repositorio.
"""

from __future__ import annotations

import ast
import os
import re
from collections.abc import Iterable
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
# Cada frase es completa y sale de la columna del texto actual de textos.md.
FRASES_DEL_BACK = (
    "No usar como evidencia oficial.",
    "está aprobado, pero no define todos los parámetros que usa el R-17",
    "conjunto de reglas no define la meta o el nivel esperado",
    "La declaración espera a la Coordinación",
    "y sus notas están entre 1 y 4",
    "Huella SHA-256",
    "desde la carga registrada en la base",
    "Logran / calificados",
    "sin Total Pts en la base",
    "y el R-18 propuesto no las mezcla",
    "responda al correo que lo trajo",
)
# La lista «Fila del Front» de plan.md, que la pasada de documentos del Front lee con ABET_FRONT_RAIZ (AD-304).
FRASES_DEL_FRONT = (
    "No usar como evidencia oficial.",
    "está aprobado, pero no define todos los parámetros que usan estos resultados",
    "(PROVISIONAL)",
    "Lleno, llegó al nivel esperado",
    "Con borde doble, le faltó para la meta",
    "Vacío, no llegó",
    "Borde grueso, ahí se cumple la meta",
    "la meta pedía",
    "Pasó la meta por",
    "Llegó justo",
    "no entra en este porcentaje",
    "no entran en este porcentaje",
    "se rechazó por la nota",
    "se rechazaron por la nota",
    "Verde, el logro alcanza la meta de",
    "Rojo, todavía no la alcanza",
    "Verde, desde la meta de",
    "Logran / calificados",
    "cada estudiante lleva una nota entera de 1 a 4",
    "Si un estudiante no tiene nota",
    "Un 0 o una nota fuera de 1 a 4",
    "Algunas filas traen un valor fuera de 1 a 4",
    "Huella SHA-256",
    "no tiene cargas en las carreras de su alcance",
    "La meta de cada PI",
    "En Blackboard, una columna por PI,",
    "Cada fila compara un PI de una sección",
    "Subir otro archivo",
    "Corrija el archivo en cada fila de la tabla de rechazos",
    "responda al correo que lo trajo",
    "Elija otro periodo en la cabecera",
    "Ver constancia",
    "Ver la carga",
    "elija Cargar paquete ZIP y marque sobrescribir",
    "Mis logros por SO",
    "Logros por SO de la carrera",
    "Logros por SO del curso",
    "Falta la declaración del análisis",
)
# Cambio del 2026-12-10 (spec 022, AD-356, T347). Las frases del R-18 propuesto que la spec 022 retira, en una tupla propia para no
# romper la igualdad de FRASES_DEL_BACK con la tabla de la 020. Salen de la tabla «Frases retiradas del R-18 propuesto» de
# specs/022-r18-oficial/plan.md, con las cinco del Back y las dos del Front, y la pasada de las cadenas del código las busca en abet_carga/
# y app/. El estado PROPUESTA de app/rutas/mejora.py (lo deriva la ruta 14 para un indicador declarado) queda como excepción, porque
# nombra otra cosa y ninguna frase de la tupla lo contiene.
FRASES_DEL_PROPUESTO = (
    "PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera.",
    "R-18 por asignatura (propuesta)",
    "Constancia del R-18 propuesto",
    "en un R-18 propuesto",
    "Ninguna sección del curso tiene una carga publicada para el R-18.",
    "Descargar el R-18 del curso (propuesta)",
    "Este formato es una propuesta y no es la plantilla oficial del R-18 de la carrera.",
)
CARPETAS_DEL_CODIGO = ("abet_carga", "app")
EXCEPTUADOS = ("abet_carga/__main__.py",)
SPECS_VIVAS = ("r17", "r18", "resultados", "mejora", "carga-export", "avance")
DOCUMENTOS_DEL_FRONT = (
    "docs/03-api/contrato.md", "docs/01-arquitectura/frontend.md", "docs/specs/feature-index.md",
    "docs/capacitacion/guia_ambiental.md", "docs/capacitacion/guia_quimica.md",
    "docs/00-vision/adr/ADR-008-logros-por-pi-en-el-sistema.md", "design-system/abet-ulima/MASTER.md",
)
# La fecha tiene un mes de 01 a 12 y un día de 01 a 31, y no sigue con otra letra o cifra (revisión de Codex).
LINEA_FECHADA = re.compile(
    r"^\s*(?:[-*>]\s*)*(?:\*\*)?(?:Cambio del|Estado al) \d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b")


# Pasada 1. Las cadenas del código

def _docstrings(arbol: ast.AST) -> set[int]:
    """Los nodos Constant que son la docstring de un módulo, una clase o una función."""
    ids: set[int] = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef) and nodo.body:
            primero = nodo.body[0]
            if isinstance(primero, ast.Expr) and isinstance(primero.value, ast.Constant) \
                    and isinstance(primero.value.value, str):
                ids.add(id(primero.value))
    return ids


def _sumada(nodo: ast.AST) -> str | None:
    """El texto de una suma de cadenas literales, como "Huella " + "SHA-256", o None si una parte no es literal."""
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
        return nodo.value
    if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Add):
        izquierda, derecha = _sumada(nodo.left), _sumada(nodo.right)
        if izquierda is not None and derecha is not None:
            return izquierda + derecha
    return None


def cadenas_de(codigo: str) -> list[str]:
    """Cada cadena del código, con las contiguas ya unidas, las partes constantes de cada f-string y sin docstrings.

    También el texto de cada suma de cadenas literales con «+», que Python no une en el árbol (revisión de Codex).
    """
    arbol = ast.parse(codigo)
    saltadas = _docstrings(arbol)
    cadenas = [nodo.value for nodo in ast.walk(arbol)
               if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str) and id(nodo) not in saltadas]
    sumas = [_sumada(nodo) for nodo in ast.walk(arbol) if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Add)]
    return cadenas + [suma for suma in sumas if suma is not None]


def frases_en_codigo(raiz: Path, frases: Iterable[str] = FRASES_DEL_BACK) -> list[tuple[str, str]]:
    """Pares (archivo, frase) de cada frase retirada en una cadena de abet_carga/ y app/ bajo la raíz dada."""
    hallazgos = []
    for carpeta in CARPETAS_DEL_CODIGO:
        for archivo in sorted((raiz / carpeta).rglob("*.py")):
            relativo = archivo.relative_to(raiz).as_posix()
            if relativo in EXCEPTUADOS:
                continue
            textos = cadenas_de(archivo.read_text(encoding="utf-8"))
            hallazgos += [(relativo, frase) for frase in frases if any(frase in texto for texto in textos)]
    return hallazgos


# Pasada 2. Los documentos

def documentos_del_back(raiz: Path) -> list[Path]:
    especificaciones = [archivo for carpeta in SPECS_VIVAS for archivo in sorted((raiz / "specs" / "features" / carpeta).glob("*.spec.md"))]
    return [*especificaciones, raiz / "plantillas" / "README.md"]


def frases_en_documentos(raiz: Path, documentos: Iterable[Path], frases: Iterable[str]) -> list[tuple[str, int, str]]:
    """Ternas (archivo, línea, frase) de las líneas con una frase retirada que no empiezan con un cambio o un estado fechados."""
    frases = tuple(frases)
    hallazgos = []
    for documento in documentos:
        for numero, linea in enumerate(documento.read_text(encoding="utf-8").splitlines(), start=1):
            if LINEA_FECHADA.match(linea):
                continue
            hallazgos += [(documento.relative_to(raiz).as_posix(), numero, frase) for frase in frases if frase in linea]
    return hallazgos


def raiz_del_front() -> Path | None:
    """La carpeta de ABET_FRONT_RAIZ, o None sin la variable. Una variable que no nombra una carpeta es una falla y no
    omite la prueba, porque una ruta mal escrita dejaría sin revisar los documentos del Front (revisión de Codex)."""
    raiz = os.environ.get("ABET_FRONT_RAIZ")
    if not raiz:
        return None
    assert Path(raiz).is_dir(), f"ABET_FRONT_RAIZ no nombra una carpeta: {raiz}"
    return Path(raiz)


# Las pruebas

def test_ninguna_cadena_del_codigo_del_back_trae_una_frase_retirada() -> None:
    assert frases_en_codigo(RAIZ) == []


def test_la_lista_cerrada_trae_las_frases_completas_de_plan_md() -> None:
    plan = (RAIZ / "specs" / "020-textos-sin-ia" / "plan.md").read_text(encoding="utf-8")
    tabla_del_back = plan.split("| Fila del Back | Frase |", 1)[1].split("| Fila del Front | Frase |", 1)[0]
    de_plan = re.findall(r"«([^»]+)»", tabla_del_back)
    assert sorted(de_plan) == sorted(FRASES_DEL_BACK)


def test_ningun_documento_del_back_trae_una_frase_retirada_fuera_de_sus_lineas_fechadas() -> None:
    assert frases_en_documentos(RAIZ, documentos_del_back(RAIZ), FRASES_DEL_BACK) == []


def test_ningun_documento_del_front_trae_una_frase_retirada_fuera_de_sus_lineas_fechadas() -> None:
    raiz = raiz_del_front()
    if raiz is None:
        pytest.skip("sin ABET_FRONT_RAIZ no se lee ningún documento del Front")
    documentos = [raiz / ruta for ruta in DOCUMENTOS_DEL_FRONT]
    assert [d for d in documentos if not d.is_file()] == []
    assert frases_en_documentos(raiz, documentos, FRASES_DEL_FRONT) == []


# Los mutantes de SC-084, sobre una copia en tmp_path

def _copia(tmp_path: Path, archivo: str, agregado: str) -> Path:
    destino = tmp_path / archivo
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text((RAIZ / archivo).read_text(encoding="utf-8") + agregado, encoding="utf-8")
    return tmp_path


UBICACIONES = {
    "cadena": '\nFRASE_DE_PRUEBA = "Huella SHA-256"\n',
    "comentario": "\n# Huella SHA-256\n",
    "docstring": '\n\ndef _de_prueba() -> None:\n    """Huella SHA-256"""\n',
}


def test_una_frase_retirada_en_una_cadena_de_r17_falla_y_nombra_el_archivo_y_la_frase(tmp_path: Path) -> None:
    raiz = _copia(tmp_path, "abet_carga/r17.py", UBICACIONES["cadena"])
    assert frases_en_codigo(raiz) == [("abet_carga/r17.py", "Huella SHA-256")]


@pytest.mark.parametrize("ubicacion", ["comentario", "docstring"])
def test_una_frase_retirada_en_un_comentario_o_una_docstring_pasa(tmp_path: Path, ubicacion: str) -> None:
    raiz = _copia(tmp_path, "abet_carga/r17.py", UBICACIONES[ubicacion])
    assert frases_en_codigo(raiz) == []


def test_una_frase_retirada_en_la_linea_de_ordenes_pasa(tmp_path: Path) -> None:
    raiz = _copia(tmp_path, "abet_carga/__main__.py", UBICACIONES["cadena"])
    assert frases_en_codigo(raiz) == []


def test_una_frase_partida_en_cadenas_contiguas_sumadas_o_en_un_f_string_falla(tmp_path: Path) -> None:
    for agregado in ('\nUNIDA = ("Huella "\n         "SHA-256")\n', '\nPARTE = f"Huella SHA-256 {1 + 1}"\n',
                     '\nSUMADA = "Huella " + "SHA-256"\n', '\nSUMADA = ("Hue" + "lla ") + "SHA-256"\n'):
        raiz = _copia(tmp_path, "abet_carga/r17.py", agregado)
        assert frases_en_codigo(raiz) == [("abet_carga/r17.py", "Huella SHA-256")], agregado


def test_una_suma_con_una_parte_que_no_es_literal_no_se_une(tmp_path: Path) -> None:
    raiz = _copia(tmp_path, "abet_carga/r17.py", '\nVACIO = ""\nSUMADA = "Huella " + VACIO + "SHA-256"\n')
    assert frases_en_codigo(raiz) == []


def test_abet_front_raiz_que_no_nombra_una_carpeta_falla_y_sin_la_variable_se_omite(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ABET_FRONT_RAIZ", str(tmp_path / "no_existe"))
    with pytest.raises(AssertionError, match="ABET_FRONT_RAIZ no nombra una carpeta"):
        raiz_del_front()
    monkeypatch.setenv("ABET_FRONT_RAIZ", str(tmp_path))
    assert raiz_del_front() == tmp_path
    monkeypatch.delenv("ABET_FRONT_RAIZ")
    assert raiz_del_front() is None


def test_una_frase_retirada_en_un_documento_solo_pasa_en_una_linea_de_cambio_o_estado_fechados(tmp_path: Path) -> None:
    documento = tmp_path / "README.md"
    documento.write_text(
        "- **Cambio del 2026-12-10 (spec 020).** Antes decía «Huella SHA-256».\n"
        "> **Estado al 2026-12-10.** Antes decía «Huella SHA-256».\n"
        "Cambio del 2026-12-10. Antes decía «Huella SHA-256».\n"
        "La fila dice Huella SHA-256 en la hoja.\n"
        "Cambio de la hoja, antes «Huella SHA-256».\n"
        "Cambio del 2026-99-99. Antes decía «Huella SHA-256».\n"
        "Cambio del 2026-12-10x. Antes decía «Huella SHA-256».\n", encoding="utf-8")
    assert frases_en_documentos(tmp_path, [documento], FRASES_DEL_BACK) == [
        ("README.md", 4, "Huella SHA-256"), ("README.md", 5, "Huella SHA-256"), ("README.md", 6, "Huella SHA-256"),
        ("README.md", 7, "Huella SHA-256")]


# Cambio del 2026-12-10 (spec 022, AD-356, T347). La guarda del R-18 propuesto

def test_ninguna_cadena_del_codigo_del_back_trae_una_frase_del_r18_propuesto() -> None:
    assert frases_en_codigo(RAIZ, FRASES_DEL_PROPUESTO) == []


def test_la_tupla_del_propuesto_es_la_tabla_de_la_spec_022() -> None:
    plan = (RAIZ / "specs" / "022-r18-oficial" / "plan.md").read_text(encoding="utf-8")
    tabla = plan.split("## Frases retiradas del R-18 propuesto (AD-356)", 1)[1].split("\n## ", 1)[0]
    filas = [fila for fila in tabla.splitlines() if fila.startswith("| Back |") or fila.startswith("| Front |")]
    de_plan = [re.findall(r"«([^»]+)»", fila)[0] for fila in filas]
    assert len(filas) == 7 and sorted(de_plan) == sorted(FRASES_DEL_PROPUESTO)
    # La excepción de AD-356: el estado PROPUESTA de la ruta 14 no entra a la lista ni como palabra suelta.
    assert "PROPUESTA" not in FRASES_DEL_PROPUESTO and 'PROPUESTA"' in (RAIZ / "app" / "rutas" / "mejora.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("frase", FRASES_DEL_PROPUESTO)
def test_una_frase_del_propuesto_en_una_cadena_de_r18_falla_y_nombra_el_archivo_y_la_frase(tmp_path: Path, frase: str) -> None:
    raiz = _copia(tmp_path, "abet_carga/r18.py", f"\nFRASE_DE_PRUEBA = {frase!r}\n")
    assert frases_en_codigo(raiz, FRASES_DEL_PROPUESTO) == [("abet_carga/r18.py", frase)]


@pytest.mark.parametrize("frase", FRASES_DEL_PROPUESTO)
def test_una_frase_del_propuesto_partida_en_cadenas_contiguas_falla_y_en_un_comentario_o_una_docstring_pasa(
        tmp_path: Path, frase: str) -> None:
    mitad = len(frase) // 2
    partida = f"\nUNIDA = ({frase[:mitad]!r}\n         {frase[mitad:]!r})\n"
    assert frases_en_codigo(_copia(tmp_path / "a", "app/rutas/resumen_curso.py", partida), FRASES_DEL_PROPUESTO) == [
        ("app/rutas/resumen_curso.py", frase)]
    for agregado in (f"\n# {frase}\n", f'\n\ndef _de_prueba() -> None:\n    """{frase}"""\n'):
        assert frases_en_codigo(_copia(tmp_path / "b", "app/rutas/resumen_curso.py", agregado), FRASES_DEL_PROPUESTO) == []


def test_el_estado_propuesta_de_la_ruta_14_no_es_una_frase_del_propuesto() -> None:
    assert frases_en_codigo(RAIZ, FRASES_DEL_PROPUESTO) == []
    texto = (RAIZ / "app" / "rutas" / "mejora.py").read_text(encoding="utf-8")
    assert '"estado": "PROPUESTA"' in texto
