"""Pasos de documentos_y_guardas.feature (spec 020, US-233), ejecutables con pytest-bdd en español.

El .feature manda. Los tres escenarios del Back, con sus Ejemplos, corren aquí con la guarda de tests/test_frases_retiradas.py,
que este módulo carga por su ruta, porque tests/ no es un paquete. Los demás, los de las guías, el MASTER.md y las cadenas
del Front, los prueba Vitest en el Front.

Los mutantes escriben una copia en tmp_path y corren la guarda sobre ella, sin tocar el repositorio. La fila del Front del
esquema de documentos lee los documentos desde ABET_FRONT_RAIZ con la lista «Fila del Front» de plan.md, escrita en la
guarda, y sin esa variable registra el criterio relajado, como test_alumnos_para_la_meta_feature.py.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/020-textos-sin-ia/aceptacion/documentos_y_guardas.feature"
RAIZ = Path(__file__).resolve().parents[3]
UBICACIONES = {
    "dentro de una cadena": '\nFRASE_DE_PRUEBA = "Huella SHA-256"\n',
    "dentro de un comentario": "\n# Huella SHA-256\n",
    "dentro de una docstring": '\n\ndef _de_prueba() -> None:\n    """Huella SHA-256"""\n',
}


def _guarda() -> ModuleType:
    """tests/test_frases_retiradas.py cargado por su ruta, sin enlazar ninguna de sus pruebas."""
    if "guarda_de_la_spec_020" not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(
            "guarda_de_la_spec_020", RAIZ / "tests" / "test_frases_retiradas.py")
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["guarda_de_la_spec_020"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["guarda_de_la_spec_020"]


@scenario(FEATURE, "Ninguna cadena del código del Back trae una frase retirada")
def test_ninguna_cadena_del_codigo_del_back_trae_una_frase_retirada() -> None:
    """US-233, AD-304."""


@scenario(FEATURE, "Una frase retirada hace fallar la prueba del Back en una cadena y no en un comentario ni en la línea "
                   "de órdenes")
def test_una_frase_retirada_hace_fallar_la_prueba_del_back_solo_en_una_cadena() -> None:
    """US-233, SC-084, con sus cuatro Ejemplos."""


@scenario(FEATURE, "Ningún documento del sistema trae una frase retirada fuera de sus líneas fechadas")
def test_ningun_documento_trae_una_frase_retirada_fuera_de_sus_lineas_fechadas() -> None:
    """US-233, con sus dos Ejemplos, el del Back y el del Front."""


# Escenario 1

@given(parsers.re(r'la lista cerrada de frases retiradas del Back, entre ellas «(?P<uno>[^»]+)», «(?P<dos>[^»]+)» y «(?P<tres>[^»]+)»'))
def _la_lista_del_back(ctx: Escenario, uno: str, dos: str, tres: str) -> None:
    lista = _guarda().FRASES_DEL_BACK
    for citada in (uno, dos, tres):
        assert any(citada in frase for frase in lista), citada
    ctx.extras["frases"] = lista


@when(parsers.re(r'la prueba recorre con ast las cadenas de abet_carga/ y app/, sin los comentarios ni las docstrings'))
def _recorre_el_codigo(ctx: Escenario) -> None:
    ctx.extras["hallazgos"] = _guarda().frases_en_codigo(RAIZ, ctx.extras["frases"])


@then(parsers.re(r'ninguna cadena trae una frase de la lista, salvo las de abet_carga/__main__\.py'))
def _ninguna_cadena(ctx: Escenario) -> None:
    assert ctx.extras["hallazgos"] == []
    assert "abet_carga/__main__.py" in _guarda().EXCEPTUADOS


# Escenario 2

@given(parsers.re(r'una copia de (?P<archivo>abet_carga/[a-z0-9_]+\.py) con «Huella SHA-256» (?P<ubicacion>dentro de una (?:cadena|docstring)|dentro de un comentario)'))
def _una_copia_con_la_frase(ctx: Escenario, archivo: str, ubicacion: str, tmp_path: Path) -> None:
    destino = tmp_path / archivo
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text((RAIZ / archivo).read_text(encoding="utf-8") + UBICACIONES[ubicacion], encoding="utf-8")
    ctx.extras["copia"] = (tmp_path, archivo)


@when(parsers.re(r'corre la prueba de las frases retiradas sobre esa copia'))
def _corre_sobre_la_copia(ctx: Escenario) -> None:
    raiz, _ = ctx.extras["copia"]
    ctx.extras["hallazgos"] = _guarda().frases_en_codigo(raiz)


@then(parsers.re(r'la prueba falla y nombra el archivo y la frase'))
def _falla(ctx: Escenario) -> None:
    _, archivo = ctx.extras["copia"]
    assert ctx.extras["hallazgos"] == [(archivo, "Huella SHA-256")]


@then(parsers.re(r'la prueba pasa'))
def _pasa(ctx: Escenario) -> None:
    assert ctx.extras["hallazgos"] == []


# Escenario 3

@given(parsers.re(r'(?P<documentos>las specs vivas .+|docs/03-api/contrato\.md, .+) del (?P<repositorio>Back|Front)'))
def _documentos(ctx: Escenario, documentos: str, repositorio: str) -> None:
    guarda = _guarda()
    ctx.extras["repositorio"] = repositorio
    if repositorio == "Back":
        ctx.extras["raiz"] = RAIZ
        ctx.extras["documentos"] = guarda.documentos_del_back(RAIZ)
        ctx.extras["frases"] = guarda.FRASES_DEL_BACK
        assert len(ctx.extras["documentos"]) >= 7 and all(d.is_file() for d in ctx.extras["documentos"])
    else:
        ctx.extras["raiz"] = guarda.raiz_del_front()
        ctx.extras["frases"] = guarda.FRASES_DEL_FRONT
        ctx.extras["documentos"] = ([ctx.extras["raiz"] / ruta for ruta in guarda.DOCUMENTOS_DEL_FRONT]
                                    if ctx.extras["raiz"] else [])


@when(parsers.re(r'la prueba de las frases retiradas de ese repositorio los lee'))
def _lee_los_documentos(ctx: Escenario) -> None:
    if ctx.extras["raiz"] is None:
        ctx.request.node.user_properties.append(("criterio_relajado", "sin ABET_FRONT_RAIZ no se leen los documentos del Front"))
        ctx.extras["hallazgos"] = []
        return
    ctx.extras["hallazgos"] = _guarda().frases_en_documentos(ctx.extras["raiz"], ctx.extras["documentos"],
                                                             ctx.extras["frases"])


@then(parsers.re(r'ninguna línea trae una frase de la lista cerrada de ese repositorio, salvo las líneas de un cambio o de un '
                 r'estado fechados'))
def _ninguna_linea(ctx: Escenario) -> None:
    assert ctx.extras["hallazgos"] == [], ctx.extras["hallazgos"]
