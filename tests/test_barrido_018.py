"""Barrido de datos inventados y de secretos de la spec 018 (T039, SC-053, FR-081).

Los archivos de specs/018-activacion-por-enlace, las herramientas de enlaces y de claves y las pruebas de la 018 escriben
solo códigos de 99000001 a 99000099 y correos de example.invalid o ejemplo.test, y ninguno trae un token, una contraseña ni
una cadena de conexión con valor. La prueba marca un código de 8 dígitos fuera de ese rango, un correo de otro dominio y los
siete patrones de secreto de la regla 4 de scripts/preflight.sh, sin lista de nombres ni de cuentas reales en git, y se
prueba a sí misma con un texto que trae los tres hallazgos, para que un barrido que no ve nada no pase por limpio. Las
pruebas de la 018 que todavía no existen se saltan por su nombre, y las del agente de la base y la API entran apenas aparecen.
"""

from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CODIGO = re.compile(r"(?<![0-9])[0-9]{8}(?![0-9])")
CORREO = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
DOMINIOS = {"example.invalid", "ejemplo.test"}
# Los patrones de la regla 4 de scripts/preflight.sh, que git grep -E corre en la CI sobre todo el repositorio.
SECRETOS = [re.compile(patron) for patron in (
    r"postgres(ql)?://[^:/@\s]+:[^@\s]+@",
    r"npg_[A-Za-z0-9]{12,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"gh[pousr]_[A-Za-z0-9]{36}",
    r"github_pat_[A-Za-z0-9_]{40,}",
    r"AKIA[0-9A-Z]{16}",
    r"(SECRET|TOKEN|PASSWORD|PASSWD|CLAVE|API_KEY)[A-Z_]*\s*[:=]\s*[\"']?[A-Za-z0-9+/_-]{16,}",
)]
# Las herramientas y las pruebas de la 018. Los .feature, spec, plan, tasks y el resto de la carpeta de la spec se recorren
# completos. Las pruebas de otras specs tienen su propio barrido.
PRUEBAS = (
    "db/herramientas/generar_enlaces.py", "db/herramientas/generar_enlaces.sql", "db/herramientas/asignar_claves.py",
    "db/herramientas/asignar_claves.sql", "tests/test_barrido_018.py", "tests/test_generar_enlaces.py",
    "tests/enlaces_de_prueba.py", "tests/activacion_de_prueba.py",
    "tests/aceptacion/pasos/test_generar_enlaces_feature.py", "tests/aceptacion/pasos/test_archivos_de_enlaces_feature.py",
    "tests/aceptacion/pasos/test_entorno_y_ramas_feature.py", "tests/aceptacion/pasos/test_reenvio_feature.py",
    "tests/aceptacion/pasos/test_asignar_claves_de_prueba_feature.py",
    "tests/aceptacion/pasos/test_claves_de_correos_reales_feature.py",
    # Los de la base y la API, que llegan con sus tareas (T020 a T033).
    "tests/aceptacion/pasos/test_base_enlace_feature.py", "tests/aceptacion/pasos/test_privilegios_y_controles_feature.py",
    "tests/aceptacion/pasos/test_rutas_publicas_feature.py", "tests/aceptacion/pasos/test_activar_y_entrar_feature.py",
    "tests/aceptacion/pasos/test_enlace_que_no_sirve_feature.py", "tests/aceptacion/pasos/test_reemplazo_feature.py",
)
OBLIGATORIAS = PRUEBAS[:14]


def hallazgos(texto: str) -> list[str]:
    """Descripción de cada código, correo y secreto que no es inventado, sin repetir el valor hallado."""
    fuera = [f"código fuera del rango (posición {m.start()})" for m in CODIGO.finditer(texto)
             if not 99000001 <= int(m.group()) <= 99000099]
    fuera += [f"correo de otro dominio (posición {m.start()})" for m in CORREO.finditer(texto)
              if m.group(1).lower() not in DOMINIOS]
    fuera += [f"posible secreto con valor (posición {m.start()})" for patron in SECRETOS for m in patron.finditer(texto)]
    return fuera


def _archivos() -> list[Path]:
    carpeta = RAIZ / "specs" / "018-activacion-por-enlace"
    return sorted(p for p in carpeta.rglob("*") if p.is_file() and p.suffix in {".md", ".feature"}) + [
        RAIZ / ruta for ruta in PRUEBAS if (RAIZ / ruta).exists()]


def test_us_sc053_el_barrido_ve_un_codigo_un_correo_y_un_secreto_ajenos() -> None:
    # Los valores se arman por partes, porque las reglas de ocho cifras y de secretos del preflight revisan también esta línea.
    ajeno, fuera, dentro = "1234" + "5678", "9900" + "0100", "9900" + "0001"
    cadena = "postgresql://usuario:" + "clave_inventada" + "@servidor/base"
    secreto = "API_KEY" + "=" + "abcdefghij" + "klmnopqrstu"
    texto = f"código {ajeno} y {fuera}, correo real@universidad.edu.pe y otro@example.invalid y {dentro}, {cadena} y {secreto}"
    assert len(hallazgos(texto)) == 5


def test_us_sc053_un_token_de_43_caracteres_en_una_clave_se_detecta() -> None:
    token = "A" * 43
    assert hallazgos("TOKEN" + "=" + token) and not hallazgos("hash_token = %s")


def test_us_sc053_los_archivos_de_la_018_usan_solo_datos_inventados() -> None:
    archivos = _archivos()
    existentes = {str(p.relative_to(RAIZ)) for p in archivos}
    assert set(OBLIGATORIAS) <= existentes, f"faltan pruebas de la 018: {sorted(set(OBLIGATORIAS) - existentes)}"
    assert len(archivos) > 20
    sucios = {str(p.relative_to(RAIZ)): hallazgos(p.read_text(encoding="utf-8")) for p in archivos}
    # La prueba que lleva el texto de control arriba es la única que puede traer un hallazgo, y ya lo trae a propósito.
    sucios.pop("tests/test_barrido_018.py")
    assert {ruta: h for ruta, h in sucios.items() if h} == {}
