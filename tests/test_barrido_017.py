"""Barrido de datos inventados de la spec 017 (T041, SC-033).

Los archivos de specs/017-clasificacion-y-sintesis y las pruebas de la 017 escriben solo códigos de 99000001 a 99000099 y
correos de example.invalid o ejemplo.test. La prueba marca un código de 8 dígitos fuera de ese rango y un correo de otro
dominio, sin lista de nombres reales en git, y se prueba a sí misma con un texto que sí trae los dos hallazgos, para que un
barrido que no ve nada no pase por limpio.
"""

from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CODIGO = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
CORREO = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
DOMINIOS = {"example.invalid", "ejemplo.test"}
# Las pruebas de la 017 y sus archivos de apoyo. Los .feature, spec, plan, tasks y el resto de la carpeta de la spec se
# recorren completos. Las demás pruebas del repositorio tienen su propio barrido. Los dos módulos de pasos de las P2 entran
# con T041 repetido en T085 (2026-12-09). test_r18_feature.py es de la spec 016 y queda con su barrido. Cambio del 2026-12-10 (spec 022,
# T346): test_sintesis_por_pi_feature.py se retira con la hoja «Síntesis por PI» y sale de la lista.
PRUEBAS = ("tests/test_categorias.py", "tests/test_barrido_017.py", "tests/aceptacion/pasos/test_clasificacion_feature.py",
           "tests/aceptacion/pasos/test_controles_017_feature.py")


def hallazgos(texto: str) -> list[str]:
    """Descripción de cada código y correo que no es inventado, sin repetir el valor hallado."""
    fuera = [f"código fuera del rango (posición {m.start()})" for m in CODIGO.finditer(texto)
             if not 99000001 <= int(m.group()) <= 99000099]
    fuera += [f"correo de otro dominio (posición {m.start()})" for m in CORREO.finditer(texto)
              if m.group(1).lower() not in DOMINIOS]
    return fuera


def _archivos() -> list[Path]:
    carpeta = RAIZ / "specs" / "017-clasificacion-y-sintesis"
    return sorted(p for p in carpeta.rglob("*") if p.is_file() and p.suffix in {".md", ".feature"}) + [
        RAIZ / ruta for ruta in PRUEBAS]


def test_us_sc033_el_barrido_ve_un_codigo_y_un_correo_ajenos() -> None:
    # Los números se arman por partes, porque la regla de ocho cifras del preflight revisa también esta línea.
    ajeno, fuera, dentro = "1234" + "5678", "9900" + "0100", "9900" + "0001"
    texto = f"código {ajeno} y {fuera}, correo real@universidad.edu.pe y otro@example.invalid y {dentro}"
    assert len(hallazgos(texto)) == 3


def test_us_sc033_los_archivos_de_la_017_usan_solo_datos_inventados() -> None:
    archivos = _archivos()
    assert len(archivos) > 10 and all(p.exists() for p in archivos)
    sucios = {str(p.relative_to(RAIZ)): hallazgos(p.read_text(encoding="utf-8")) for p in archivos}
    # La prueba que lleva el texto de control arriba es la única que puede traer un hallazgo, y ya lo trae a propósito.
    sucios.pop("tests/test_barrido_017.py")
    assert {ruta: h for ruta, h in sucios.items() if h} == {}
