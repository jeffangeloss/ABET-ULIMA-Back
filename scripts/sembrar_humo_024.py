"""Siembra del humo de la spec 024 (T550, scripts/api_local.sh --humo-024) con datos inventados, solo en la base desechable.

Deja el curso 999001 «Curso de prueba R-18» de Ambiental en 2026-2 con dos SO (el 4 con los PI 4.1 y 4.2 y el 5 con los PI 5.1 y 5.2),
sus tres secciones 901, 902 y 903 con la carga PUBLICADA y el R-17 declarado, el análisis del curso declarado y vigente, y las cuentas
de example.invalid, entre ellas coordinacion.curso@, que coordina el curso con una fila de asignatura. Con eso el Front baja desde P7 el
.zip del SO 4 y el del SO 5, cada uno con su R-18, su rúbrica y sus avisos.

Usa las mismas ayudas que las pruebas, tests/cargas_de_prueba.py (mundo_999001_024 y declarar_curso_024), porque la declaración del
R-17 y la del análisis se calculan con la misma lógica que las rutas y escribirlas a mano en SQL las desviaría de ella. Las
cifras y los estudiantes (99200000 en adelante) son inventados. Corre con la conexión del dueño de una base desechable y se niega a
correr con otra cosa que un socket local. No asigna contraseñas, que api_local.sh guarda aparte como hash.

    DATABASE_URL="host=... dbname=abet_local user=postgres" python3 -I scripts/sembrar_humo_024.py

Con HUMO_024_SIN_DECLARAR=1 deja el análisis del curso sin declarar, para el humo del rechazo del .zip por SO de la enmienda del
2026-12-15 (SC-155, T604): P7 muestra el motivo y «Ver el R-18 del curso» abre P12.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import psycopg

RAIZ = Path(__file__).resolve().parent.parent


def _modulo(nombre: str) -> object:
    especificacion = importlib.util.spec_from_file_location(nombre, RAIZ / "tests" / f"{nombre}.py")
    assert especificacion is not None and especificacion.loader is not None
    modulo = importlib.util.module_from_spec(especificacion)
    sys.modules[nombre] = modulo
    especificacion.loader.exec_module(modulo)
    return modulo


def main() -> int:
    conninfo = os.environ.get("DATABASE_URL", "")
    if "host=/" not in conninfo and "host=localhost" not in conninfo and "host=127.0.0.1" not in conninfo:
        print("La siembra del humo 024 corre solo en una base local desechable.", file=sys.stderr)
        return 2
    sys.path.insert(0, str(RAIZ))
    C = _modulo("cargas_de_prueba")
    sin_declarar = os.environ.get("HUMO_024_SIN_DECLARAR") == "1"
    with psycopg.connect(conninfo, autocommit=True) as conexion:
        with conexion.transaction():
            mundo = C.mundo_999001_024(conexion)  # type: ignore[attr-defined]
            if not sin_declarar:
                C.declarar_curso_024(conexion, mundo)  # type: ignore[attr-defined]
    analisis = "sin declarar" if sin_declarar else "declarado"
    print(f"ok humo 024 (999001 con los SO 4 y 5, tres secciones con R-17 declarado y el análisis del curso {analisis})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
