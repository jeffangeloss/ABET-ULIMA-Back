"""Qué pruebas del Front cuenta como vivas scripts/matriz_cumplimiento.py (FR-026 de la spec 008, hallazgo de la spec 011).

pruebas_del_front() lee el código fuente de Vitest y de Playwright sin correrlo. Una prueba solo cubre su escenario si está
viva. Está pendiente la que cae dentro de un describe.skip, describe.todo o describe.fixme, la de it.skip.each y
test.skip.each, y no existe como prueba la que está en una línea comentada con // o dentro de /* */. Cada caso lleva el
título que debe salir pendiente, el que debe salir vivo y el que no debe salir, escritos a mano.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

GENERADOR = Path(__file__).resolve().parents[1] / "scripts" / "matriz_cumplimiento.py"
_especificacion = importlib.util.spec_from_file_location("matriz_cumplimiento_bajo_prueba", GENERADOR)
assert _especificacion is not None and _especificacion.loader is not None
matriz = importlib.util.module_from_spec(_especificacion)
sys.modules[_especificacion.name] = matriz
_especificacion.loader.exec_module(matriz)


def leer(tmp_path: Path, fuente: str, archivo: str = "tests/ejemplo.test.tsx") -> dict[str, bool]:
    """Título y estado de pendiente de cada prueba que el generador ve en el archivo dado de un Front de mentira."""
    ruta = tmp_path / archivo
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(fuente, encoding="utf-8")
    pruebas = matriz.pruebas_del_front(tmp_path)
    assert len({p.titulo for p in pruebas}) == len(pruebas), "un título sale dos veces"
    return {p.titulo: p.pendiente for p in pruebas}


def test_una_prueba_viva_sale_viva_y_it_skip_e_it_todo_salen_pendientes(tmp_path: Path) -> None:
    fuente = '''
    it("vive", () => {});
    it.skip("saltada", () => {});
    it.todo("por hacer");
    test.fixme("arreglar", async () => {});
    it.each([[1], [2]])("viva con tabla %s", () => {});
    it.skipIf(entorno)("condicional, que no es pendiente", () => {});
    '''
    assert leer(tmp_path, fuente) == {
        "vive": False, "saltada": True, "por hacer": True, "arreglar": True, "viva con tabla %s": False,
        "condicional, que no es pendiente": False}


@pytest.mark.parametrize("cabecera", [
    "describe.skip", "describe.todo", "describe.fixme", "test.describe.skip", "test.describe.fixme",
    "describe.skip.each([[1], [2]])", "describe.skip.each([['a)', 'b(']])"])
def test_una_prueba_dentro_de_un_describe_pendiente_sale_pendiente(tmp_path: Path, cabecera: str) -> None:
    # Las llaves, los paréntesis y las comillas dentro de los títulos no deben cortar el bloque antes de tiempo, y la
    # prueba que sigue al bloque sigue viva.
    fuente = f'''
    it("antes", () => {{}});
    {cabecera}("grupo (de pruebas)", () => {{
      it("dentro uno {{con llaves}} y (paréntesis)", () => {{ expect(f({{ a: ")" }})).toBe("}}"); }});
      describe("anidado", () => {{
        test("dentro anidado", () => {{}});
      }});
    }});
    it("después", () => {{}});
    '''
    assert leer(tmp_path, fuente, "e2e/ejemplo.spec.ts") == {
        "antes": False, "dentro uno {con llaves} y (paréntesis)": True, "dentro anidado": True, "después": False}


def test_un_describe_vivo_con_una_prueba_saltada_solo_pendiente_la_saltada(tmp_path: Path) -> None:
    fuente = '''
    describe("grupo", () => {
      it("viva", () => {});
      it.skip("saltada", () => {});
    });
    describe.only("solo este", () => { it("también viva", () => {}); });
    '''
    assert leer(tmp_path, fuente) == {"viva": False, "saltada": True, "también viva": False}


@pytest.mark.parametrize("cabecera", ["it.skip.each", "test.skip.each", "it.todo.each", "test.fixme.each"])
def test_un_skip_each_deja_pendiente_su_titulo(tmp_path: Path, cabecera: str) -> None:
    fuente = f'''
    {cabecera}([["a)"], ["b("]])("con tabla $0", () => {{}});
    it.each([["x"], ["y"]])("viva con tabla $0", () => {{}});
    test("normal", () => {{}});
    '''
    assert leer(tmp_path, fuente) == {"con tabla $0": True, "viva con tabla $0": False, "normal": False}


def test_una_prueba_en_una_linea_comentada_no_cuenta(tmp_path: Path) -> None:
    fuente = '''
    // it("línea comentada", () => {});
    it("viva", () => {}); // it("cola comentada", () => {});
    /* it("bloque en una línea", () => {}); */
    /*
      it("bloque en varias líneas", () => {});
      test("otro dentro del bloque", () => {});
    */
    it("con // dentro del título", () => {});
    it("y con /* esto */ también", () => {});
    '''
    assert leer(tmp_path, fuente) == {"viva": False, "con // dentro del título": False, "y con /* esto */ también": False}


def test_un_describe_skip_comentado_no_deja_pendiente_lo_que_sigue(tmp_path: Path) -> None:
    fuente = '''
    // describe.skip("grupo comentado", () => {
    it("viva tras el comentario", () => {});
    // });
    '''
    assert leer(tmp_path, fuente) == {"viva tras el comentario": False}


def test_una_comilla_suelta_en_un_texto_no_rompe_el_resto_del_archivo(tmp_path: Path) -> None:
    # Un apóstrofo en el texto de un JSX no debe abrir una cadena que se coma el resto del archivo.
    fuente = '''
    const Caja = () => <p>It's a box</p>;
    describe.skip("grupo", () => {
      it("saltada", () => {});
    });
    it("viva", () => {});
    '''
    assert leer(tmp_path, fuente) == {"saltada": True, "viva": False}


def test_un_titulo_con_comillas_adentro_cuenta_como_escenario_de_su_regla(tmp_path: Path) -> None:
    # Un título como «una fila sin competencias es una entrada con nivel «(En blanco)»» lleva » adentro: cortarlo en el primer »
    # lo deja fuera de los títulos conocidos y la regla pierde ese escenario sin avisar.
    titulos = {"una fila sin nivel es una entrada con nivel «(En blanco)»", "un escenario sencillo"}
    spec = tmp_path / "features" / "demo" / "demo.spec.md"
    spec.parent.mkdir(parents=True)
    spec.write_text(
        "### BR-DEMO-01: Regla de prueba\n\n"
        "- **Prueba**: «una fila sin nivel es una entrada con nivel «(En blanco)»» y «un escenario sencillo».\n",
        encoding="utf-8")
    reglas, errores = matriz.reglas_de(tmp_path, titulos, tmp_path, tmp_path)
    assert errores == []
    assert [(r.clave, r.escenarios) for r in reglas] == [("BR-DEMO-01", 2)]
