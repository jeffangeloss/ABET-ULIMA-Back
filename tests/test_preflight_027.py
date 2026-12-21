"""Regla de los documentos del preflight (spec 027, T869, FR-329), probada en un repositorio temporal como scripts/probar_preflight.sh.

scripts/preflight.sh rechaza .pdf, .doc, .docx, .zip, .jpg, .png, .mp4 y .mov fuera de tests/ y de e2e/, con la excepción de
plantillas/R017_logotipo.png en su ruta exacta, y .xlsx fuera de tests/datos_inventados/ lo sigue rechazando la regla 1. Cada prueba
agrega un archivo de cada extensión dentro y fuera de las carpetas de pruebas y mira el resultado de la revisión de lo preparado.
Los archivos de las pruebas son de unos pocos bytes y no traen ningún dato.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
EXTENSIONES = ["pdf", "doc", "docx", "zip", "jpg", "png", "mp4", "mov"]
MENSAJE = "documento fuera de tests/ y e2e/"


def _ejecutar(repo: Path, *orden: str) -> subprocess.CompletedProcess[str]:
    entorno = {k: v for k, v in os.environ.items() if k != "HUELLAS_CORREOS_PROHIBIDOS"}
    return subprocess.run(orden, cwd=repo, env=entorno, capture_output=True, text=True, check=False, timeout=180)


def _preflight(destino: Path, archivos: dict[str, bytes]) -> subprocess.CompletedProcess[str]:
    """Repositorio temporal con el preflight y los archivos dados en el índice, y el resultado de revisar lo preparado."""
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
    return _ejecutar(destino, "bash", "scripts/preflight.sh", "--staged")


@pytest.mark.parametrize("extension", EXTENSIONES)
@pytest.mark.parametrize("carpeta", ["tests/documentos", "tests", "e2e"])
def test_un_documento_dentro_de_las_carpetas_de_pruebas_pasa(tmp_path: Path, extension: str, carpeta: str) -> None:
    proceso = _preflight(tmp_path / "repo", {f"{carpeta}/documento.{extension}": b"x"})
    salida = proceso.stdout + proceso.stderr
    assert MENSAJE not in salida, salida
    # La regla de las capturas de Playwright, anterior a esta, sigue rechazando las imágenes y los videos de e2e/.
    assert proceso.returncode == 0 or (carpeta == "e2e" and "(regla de los documentos)" not in salida), salida


@pytest.mark.parametrize("extension", EXTENSIONES)
@pytest.mark.parametrize("ruta", ["documento", "docs/documento", "src/documento", "plantillas/documento", "specs/027/documento"])
def test_un_documento_fuera_de_las_carpetas_de_pruebas_falla_con_su_ruta_y_sin_su_contenido(
    tmp_path: Path, extension: str, ruta: str,
) -> None:
    archivo = f"{ruta}.{extension}"
    proceso = _preflight(tmp_path / "repo", {archivo: b"contenido que no se repite"})
    salida = proceso.stdout + proceso.stderr
    assert proceso.returncode != 0
    assert f"{archivo}: {MENSAJE}" in salida and "(regla de los documentos)" in salida, salida
    assert "contenido que no se repite" not in salida


@pytest.mark.parametrize("extension", ["PDF", "Docx", "ZIP", "PnG"])
def test_la_extension_se_reconoce_con_cualquier_mayuscula(tmp_path: Path, extension: str) -> None:
    proceso = _preflight(tmp_path / "repo", {f"docs/documento.{extension}": b"x"})
    assert proceso.returncode != 0 and f"docs/documento.{extension}: {MENSAJE}" in proceso.stdout + proceso.stderr


def test_el_logotipo_del_r17_pasa_solo_en_su_ruta_exacta(tmp_path: Path) -> None:
    proceso = _preflight(tmp_path / "exacta", {"plantillas/R017_logotipo.png": b"x"})
    assert proceso.returncode == 0 and MENSAJE not in proceso.stdout + proceso.stderr, proceso.stdout + proceso.stderr
    for indice, ruta in enumerate(["plantillas/otro_logotipo.png", "docs/R017_logotipo.png", "plantillas/r017_logotipo.png",
                                   "plantillas/R017_logotipo.jpg"]):
        proceso = _preflight(tmp_path / f"otra_{indice}", {ruta: b"x"})
        assert proceso.returncode != 0 and f"{ruta}: {MENSAJE}" in proceso.stdout + proceso.stderr, ruta


def test_un_xlsx_fuera_de_datos_inventados_lo_sigue_rechazando_la_regla_1(tmp_path: Path) -> None:
    for indice, ruta in enumerate(["docs/export.xlsx", "tests/export.xlsx", "e2e/export.xlsx"]):
        proceso = _preflight(tmp_path / f"fuera_{indice}", {ruta: b"x"})
        salida = proceso.stdout + proceso.stderr
        assert proceso.returncode != 0 and f"{ruta}: planilla, export o respaldo fuera de" in salida and "(regla 1)" in salida, salida
        assert MENSAJE not in salida


def test_un_archivo_que_no_es_un_documento_pasa(tmp_path: Path) -> None:
    proceso = _preflight(tmp_path / "repo", {"docs/notas.md": b"x", "src/pdf.py": b"x", "docs/png": b"x", "docs/archivo.pdf.md": b"x"})
    assert proceso.returncode == 0 and MENSAJE not in proceso.stdout + proceso.stderr, proceso.stdout + proceso.stderr


def test_el_repositorio_real_no_trae_ningun_documento_fuera_de_las_excepciones() -> None:
    """Los archivos versionados que la regla alcanza son solo el logotipo y los de las carpetas de pruebas."""
    versionados = subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.splitlines()
    documentos = [f for f in versionados if f.lower().rsplit(".", 1)[-1] in set(EXTENSIONES) and "." in Path(f).name]
    assert [f for f in documentos if not f.startswith(("tests/", "e2e/"))] == ["plantillas/R017_logotipo.png"]
